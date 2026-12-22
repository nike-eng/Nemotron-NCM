//! Planar serial chain standing on the ground (ankle pinned at the origin), e.g. shank-thigh-torso.
//!
//! Coordinates: `theta[i]` is the ABSOLUTE angle of link i from vertical (positive = leaning forward, +x).
//! Joint i sits at the base of link i. Relative joint angles: ankle = theta[0], knee = theta[1]-theta[0], ...
//! Equation of motion: M(theta) * accel + bias(theta, omega) = Q, where bias = Coriolis/centripetal + gravity
//! and Q is the generalized force from the joint torques (tau[i] acts on link i, -tau[i] on link i-1).

use crate::clamp_torque;

pub const GRAVITY: f64 = 9.81;

#[derive(Clone, Copy, Debug)]
pub struct Link {
    pub length: f64,  // m, joint to next joint
    pub com: f64,     // m, joint to link centre of mass along the link
    pub mass: f64,    // kg
    pub inertia: f64, // kg*m^2 about the link's own centre of mass
}

impl Link {
    /// Uniform rod: centre of mass at the middle, I = m*l^2/12.
    pub fn rod(length: f64, mass: f64) -> Link {
        Link { length, com: length / 2.0, mass, inertia: mass * length * length / 12.0 }
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ChainState<const N: usize> {
    pub theta: [f64; N],
    pub omega: [f64; N],
}

impl<const N: usize> ChainState<N> {
    pub fn upright() -> Self {
        ChainState { theta: [0.0; N], omega: [0.0; N] }
    }
}

#[derive(Clone, Debug)]
pub struct Chain<const N: usize> {
    pub links: [Link; N],
}

/// Solve A x = b by Gaussian elimination with partial pivoting. None if singular.
pub fn solve<const N: usize>(mut a: [[f64; N]; N], mut b: [f64; N]) -> Option<[f64; N]> {
    for c in 0..N {
        let mut p = c;
        for r in (c + 1)..N {
            if a[r][c].abs() > a[p][c].abs() { p = r; }
        }
        if a[p][c].abs() < 1e-12 { return None; }
        a.swap(c, p);
        b.swap(c, p);
        for r in (c + 1)..N {
            let f = a[r][c] / a[c][c];
            for k in c..N { a[r][k] -= f * a[c][k]; }
            b[r] -= f * b[c];
        }
    }
    let mut x = [0.0; N];
    for r in (0..N).rev() {
        let mut sum = b[r];
        for k in (r + 1)..N { sum -= a[r][k] * x[k]; }
        x[r] = sum / a[r][r];
    }
    Some(x)
}

impl Chain<3> {
    /// Rough adult leg: shank, thigh, then torso+head.
    pub fn human() -> Self {
        Chain {
            links: [
                Link::rod(0.45, 7.0),                                              // both shanks+feet
                Link::rod(0.45, 16.0),                                             // both thighs
                Link { length: 0.55, com: 0.30, mass: 45.0, inertia: 45.0 * 0.55 * 0.55 / 12.0 }, // torso+head+arms
            ],
        }
    }
}

impl<const N: usize> Chain<N> {
    /// World position (x forward, y up) of the centre of mass of link k.
    pub fn link_com(&self, k: usize, theta: &[f64; N]) -> (f64, f64) {
        let (mut x, mut y) = (0.0, 0.0);
        for j in 0..k {
            x += self.links[j].length * theta[j].sin();
            y += self.links[j].length * theta[j].cos();
        }
        x += self.links[k].com * theta[k].sin();
        y += self.links[k].com * theta[k].cos();
        (x, y)
    }

    /// Whole-body centre of mass.
    pub fn center_of_mass(&self, theta: &[f64; N]) -> (f64, f64) {
        let (mut x, mut y, mut m) = (0.0, 0.0, 0.0);
        for k in 0..N {
            let (cx, cy) = self.link_com(k, theta);
            x += self.links[k].mass * cx;
            y += self.links[k].mass * cy;
            m += self.links[k].mass;
        }
        (x / m, y / m)
    }

    /// 2xN Jacobian of the centre of mass of link k (row 0 = x, row 1 = y).
    fn jacobian(&self, k: usize, theta: &[f64; N]) -> [[f64; N]; 2] {
        let mut j = [[0.0; N]; 2];
        for i in 0..=k {
            let r = if i < k { self.links[i].length } else { self.links[k].com };
            j[0][i] = r * theta[i].cos();
            j[1][i] = -r * theta[i].sin();
        }
        j
    }

    /// Centripetal acceleration of the centre of mass of link k (the J-dot * omega term).
    fn centripetal(&self, k: usize, theta: &[f64; N], omega: &[f64; N]) -> (f64, f64) {
        let (mut ax, mut ay) = (0.0, 0.0);
        for i in 0..=k {
            let r = if i < k { self.links[i].length } else { self.links[k].com };
            ax += -r * theta[i].sin() * omega[i] * omega[i];
            ay += -r * theta[i].cos() * omega[i] * omega[i];
        }
        (ax, ay)
    }

    pub fn mass_matrix(&self, theta: &[f64; N]) -> [[f64; N]; N] {
        let mut m = [[0.0; N]; N];
        for k in 0..N {
            let j = self.jacobian(k, theta);
            let mk = self.links[k].mass;
            for a in 0..N {
                for b in 0..N {
                    m[a][b] += mk * (j[0][a] * j[0][b] + j[1][a] * j[1][b]);
                }
            }
            m[k][k] += self.links[k].inertia;
        }
        m
    }

    /// Coriolis/centripetal + gravity generalized forces.
    pub fn bias(&self, theta: &[f64; N], omega: &[f64; N]) -> [f64; N] {
        let mut h = [0.0; N];
        for k in 0..N {
            let j = self.jacobian(k, theta);
            let (ax, ay) = self.centripetal(k, theta, omega);
            let mk = self.links[k].mass;
            for a in 0..N {
                h[a] += mk * (j[0][a] * ax + j[1][a] * ay); // Coriolis/centripetal
                h[a] += mk * GRAVITY * j[1][a];             // dV/dtheta
            }
        }
        h
    }

    /// Angular accelerations for joint torques `tau` (tau[i] acts at joint i).
    pub fn accel(&self, s: &ChainState<N>, tau: &[f64; N]) -> [f64; N] {
        let mut q = [0.0; N];
        for i in 0..N {
            q[i] = tau[i] - if i + 1 < N { tau[i + 1] } else { 0.0 };
        }
        let h = self.bias(&s.theta, &s.omega);
        let mut rhs = [0.0; N];
        for i in 0..N { rhs[i] = q[i] - h[i]; }
        solve(self.mass_matrix(&s.theta), rhs).expect("mass matrix must be invertible")
    }

    /// Semi-implicit Euler step.
    pub fn step(&self, s: ChainState<N>, tau: &[f64; N], dt: f64) -> ChainState<N> {
        let a = self.accel(&s, tau);
        let mut n = s;
        for i in 0..N {
            n.omega[i] += a[i] * dt;
            n.theta[i] += n.omega[i] * dt;
        }
        n
    }

    pub fn energy(&self, s: &ChainState<N>) -> f64 {
        let m = self.mass_matrix(&s.theta);
        let mut kinetic = 0.0;
        for a in 0..N { for b in 0..N { kinetic += 0.5 * s.omega[a] * m[a][b] * s.omega[b]; } }
        let mut potential = 0.0;
        for k in 0..N { potential += self.links[k].mass * GRAVITY * self.link_com(k, &s.theta).1; }
        kinetic + potential
    }

    /// Instant horizontal impulse (N*s) applied at the centre of mass of link k.
    pub fn apply_impulse(&self, mut s: ChainState<N>, k: usize, impulse_x: f64) -> ChainState<N> {
        let j = self.jacobian(k, &s.theta);
        let mut f = [0.0; N];
        for i in 0..N { f[i] = impulse_x * j[0][i]; }
        let d = solve(self.mass_matrix(&s.theta), f).expect("mass matrix must be invertible");
        for i in 0..N { s.omega[i] += d[i]; }
        s
    }
}

/// Relative joint angles: ankle = theta[0], then each joint = theta[i] - theta[i-1].
pub fn joint_angles<const N: usize>(theta: &[f64; N]) -> [f64; N] {
    let mut r = [0.0; N];
    for i in 0..N { r[i] = theta[i] - if i > 0 { theta[i - 1] } else { 0.0 }; }
    r
}

pub fn joint_velocities<const N: usize>(omega: &[f64; N]) -> [f64; N] {
    joint_angles(omega)
}

/// Per-joint PD controller on relative joint angles with torque limits.
#[derive(Clone, Debug)]
pub struct JointPd<const N: usize> {
    pub kp: [f64; N],
    pub kd: [f64; N],
    pub max_torque: [f64; N],
    pub target: [f64; N], // target relative joint angles (all zero = stand straight)
}

impl<const N: usize> JointPd<N> {
    pub fn torques(&self, s: &ChainState<N>) -> [f64; N] {
        let phi = joint_angles(&s.theta);
        let dphi = joint_velocities(&s.omega);
        let mut t = [0.0; N];
        for i in 0..N {
            let raw = crate::pd_torque(self.kp[i], self.kd[i], phi[i], dphi[i], self.target[i], 0.0);
            t[i] = clamp_torque(raw, self.max_torque[i]);
        }
        t
    }
}

/// Simulate with the controller; returns (final state, fell, peak |theta|) where fell = any |theta| > fall_angle.
pub fn simulate_push<const N: usize>(
    chain: &Chain<N>,
    pd: &JointPd<N>,
    start: ChainState<N>,
    push_link: usize,
    impulse_x: f64,
    seconds: f64,
    dt: f64,
    fall_angle: f64,
) -> (ChainState<N>, bool, f64) {
    let mut s = chain.apply_impulse(start, push_link, impulse_x);
    let mut peak: f64 = 0.0;
    for _ in 0..(seconds / dt) as usize {
        let tau = pd.torques(&s);
        s = chain.step(s, &tau, dt);
        for i in 0..N { peak = peak.max(s.theta[i].abs()); }
        if peak > fall_angle { return (s, true, peak); }
    }
    (s, false, peak)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn pose() -> [f64; 3] { [0.3, -0.2, 0.5] }

    fn pd(kp: [f64; 3], kd: [f64; 3], max: [f64; 3]) -> JointPd<3> {
        JointPd { kp, kd, max_torque: max, target: [0.0; 3] }
    }
    fn stiff() -> JointPd<3> { pd([1500.0, 2500.0, 2500.0], [150.0, 2500.0 / 15.0, 2500.0 / 15.0], [250.0, 250.0, 250.0]) }

    #[test]
    fn joint_angles_are_relative() {
        let r = joint_angles(&[0.3, 0.5, 0.4]);
        assert!((r[0] - 0.3).abs() < 1e-12 && (r[1] - 0.2).abs() < 1e-12 && (r[2] + 0.1).abs() < 1e-12);
        let v = joint_velocities(&[1.0, 1.5, 1.0]);
        assert!((v[0] - 1.0).abs() < 1e-12 && (v[1] - 0.5).abs() < 1e-12 && (v[2] + 0.5).abs() < 1e-12);
    }
    #[test]
    fn controller_uses_relative_angles() {
        // Whole body leaning rigidly by 0.1 rad: knee and hip are straight, only the ankle is deflected.
        let s = ChainState { theta: [0.1, 0.1, 0.1], omega: [0.0; 3] };
        let t = pd([1000.0, 500.0, 500.0], [0.0; 3], [1e9; 3]).torques(&s);
        assert!((t[0] + 100.0).abs() < 1e-9);
        assert!(t[1].abs() < 1e-9 && t[2].abs() < 1e-9);
    }
    #[test]
    fn internal_joint_torques_exert_no_net_torque_about_the_ankle() {
        // At the upright pose with zero velocity, gravity and Coriolis vanish, so the net torque about the
        // ankle must equal the ankle motor torque only: knee and hip torques are internal action/reaction pairs.
        let c = Chain::human();
        let s = ChainState::<3>::upright();
        let net = |tau: [f64; 3]| {
            let a = c.accel(&s, &tau);
            let mut h = 0.0;
            for k in 0..3 {
                let j = c.jacobian(k, &s.theta);
                let ax: f64 = (0..3).map(|i| j[0][i] * a[i]).sum();
                let (_, y) = c.link_com(k, &s.theta);
                h += c.links[k].mass * y * ax + c.links[k].inertia * a[k];
            }
            h
        };
        assert!((net([10.0, 0.0, 0.0]) - 10.0).abs() < 1e-9);
        assert!(net([0.0, 10.0, 0.0]).abs() < 1e-9);
        assert!(net([0.0, 0.0, 10.0]).abs() < 1e-9);
    }
    #[test]
    fn single_link_mass_matrix_is_analytic() {
        let c = Chain { links: [Link { length: 1.0, com: 0.4, mass: 2.0, inertia: 0.3 }] };
        let m = c.mass_matrix(&[0.7]);
        assert!((m[0][0] - (0.3 + 2.0 * 0.4 * 0.4)).abs() < 1e-12);
    }
    #[test]
    fn mass_matrix_symmetric_positive_definite() {
        let c = Chain::human();
        for th in [[0.0, 0.0, 0.0], pose(), [-0.4, 0.6, 1.0]] {
            let m = c.mass_matrix(&th);
            for a in 0..3 { for b in 0..3 { assert!((m[a][b] - m[b][a]).abs() < 1e-9); } }
            let det = m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
            assert!(m[0][0] > 0.0 && m[0][0] * m[1][1] - m[0][1] * m[1][0] > 0.0 && det > 0.0);
        }
    }
    #[test]
    fn jacobian_matches_finite_difference() {
        let c = Chain::human();
        let th = pose();
        for k in 0..3 {
            let j = c.jacobian(k, &th);
            for i in 0..3 {
                let mut hi = th; let mut lo = th;
                hi[i] += 1e-6; lo[i] -= 1e-6;
                let (xh, yh) = c.link_com(k, &hi);
                let (xl, yl) = c.link_com(k, &lo);
                assert!((j[0][i] - (xh - xl) / 2e-6).abs() < 1e-6);
                assert!((j[1][i] - (yh - yl) / 2e-6).abs() < 1e-6);
            }
        }
    }
    #[test]
    fn solver_matches_known_system() {
        let x = solve([[2.0, 1.0], [1.0, 3.0]], [5.0, 10.0]).unwrap();
        assert!((x[0] - 1.0).abs() < 1e-12 && (x[1] - 3.0).abs() < 1e-12);
        assert!(solve([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0]).is_none());
    }
    #[test]
    fn pendulum_period_matches_analytic() {
        // Hanging pendulum (theta near pi), small swing. T = 2*pi*sqrt((I+m*lc^2)/(m*g*lc)).
        let l = Link { length: 1.0, com: 0.5, mass: 2.0, inertia: 0.2 };
        let c = Chain { links: [l] };
        let expect = 2.0 * std::f64::consts::PI * ((l.inertia + l.mass * l.com * l.com) / (l.mass * GRAVITY * l.com)).sqrt();
        let dt = 1e-4;
        let mut s = ChainState { theta: [std::f64::consts::PI + 0.05], omega: [0.0] };
        let mut crossings = Vec::new();
        let mut prev = s.theta[0] - std::f64::consts::PI;
        for n in 0..200_000 {
            s = c.step(s, &[0.0], dt);
            let cur = s.theta[0] - std::f64::consts::PI;
            if prev > 0.0 && cur <= 0.0 { crossings.push(n as f64 * dt); }
            prev = cur;
            if crossings.len() == 3 { break; }
        }
        assert!(crossings.len() == 3);
        let period = crossings[2] - crossings[1];
        assert!((period - expect).abs() / expect < 0.005, "period {} vs {}", period, expect);
    }
    #[test]
    fn energy_is_conserved_without_torque() {
        // Semi-implicit Euler drifts in proportion to dt: the drift must be small and shrink ~10x per 10x smaller step.
        let c = Chain::human();
        let drift = |dt: f64| {
            let mut s = ChainState { theta: pose(), omega: [0.5, -0.3, 0.2] };
            let e0 = c.energy(&s);
            let mut worst: f64 = 0.0;
            for _ in 0..(1.0 / dt) as usize {
                s = c.step(s, &[0.0; 3], dt);
                worst = worst.max((c.energy(&s) - e0).abs());
            }
            worst
        };
        let coarse = drift(1e-4);
        let fine = drift(1e-5);
        assert!(fine < 3.0, "energy drift {} J of ~620 J", fine);
        assert!(fine < coarse / 5.0, "drift should shrink with dt: {} vs {}", fine, coarse);
    }
    #[test]
    fn upright_with_no_torque_falls() {
        let c = Chain::human();
        let mut s = ChainState { theta: [0.01, 0.0, 0.0], omega: [0.0; 3] };
        for _ in 0..1000 { s = c.step(s, &[0.0; 3], 1e-3); }
        assert!(s.theta[0].abs() > 0.5, "should topple, got {}", s.theta[0]);
    }
    #[test]
    fn perfectly_upright_stays_upright_with_controller() {
        let c = Chain::human();
        let (s, fell, peak) = simulate_push(&c, &stiff(), ChainState::upright(), 2, 0.0, 3.0, 1e-3, 1.0);
        assert!(!fell && peak < 1e-9 && s.omega.iter().all(|w| w.abs() < 1e-9));
    }
    #[test]
    fn impulse_matches_single_link_analytic() {
        let l = Link { length: 1.0, com: 0.4, mass: 2.0, inertia: 0.3 };
        let c = Chain { links: [l] };
        let s = c.apply_impulse(ChainState { theta: [0.2], omega: [0.0] }, 0, 5.0);
        let expect = 5.0 * l.com * 0.2f64.cos() / (l.inertia + l.mass * l.com * l.com);
        assert!((s.omega[0] - expect).abs() < 1e-12);
    }
    #[test]
    fn forward_push_leans_forward() {
        let c = Chain::human();
        let s = c.apply_impulse(ChainState::upright(), 2, 10.0);
        assert!(s.omega[2] > 0.0 || s.omega[0] > 0.0);
        assert!(c.center_of_mass(&[0.0; 3]).0.abs() < 1e-12);
    }
    #[test]
    fn small_push_is_recovered() {
        let c = Chain::human();
        let (s, fell, _) = simulate_push(&c, &stiff(), ChainState::upright(), 2, 20.0, 5.0, 1e-3, 1.0);
        assert!(!fell);
        assert!(s.theta.iter().all(|t| t.abs() < 0.01) && s.omega.iter().all(|w| w.abs() < 0.01), "{:?}", s);
    }
    #[test]
    fn huge_push_topples_despite_controller() {
        let c = Chain::human();
        let (_, fell, _) = simulate_push(&c, &stiff(), ChainState::upright(), 2, 200.0, 5.0, 1e-3, 1.0);
        assert!(fell);
    }
    #[test]
    fn weak_ankle_cannot_hold_the_body() {
        // Ankle stiffness below the gravity "anti-spring" (~ m*g*h) cannot stand even with tiny push.
        let c = Chain::human();
        let weak = pd([150.0, 2500.0, 2500.0], [15.0, 2500.0 / 15.0, 2500.0 / 15.0], [250.0; 3]);
        let (_, fell, _) = simulate_push(&c, &weak, ChainState::upright(), 2, 2.0, 5.0, 1e-3, 1.0);
        assert!(fell);
    }
    #[test]
    fn torque_limits_reduce_what_can_be_survived() {
        let c = Chain::human();
        let push = 55.0;
        let g = stiff();
        let strong = JointPd { max_torque: [400.0; 3], ..g.clone() };
        let weak = JointPd { max_torque: [40.0; 3], ..g };
        let (_, f1, _) = simulate_push(&c, &strong, ChainState::upright(), 2, push, 5.0, 1e-3, 1.0);
        let (_, f2, _) = simulate_push(&c, &weak, ChainState::upright(), 2, push, 5.0, 1e-3, 1.0);
        assert!(!f1, "strong motors should survive");
        assert!(f2, "weak motors should fall");
    }
    #[test]
    fn simulation_is_deterministic() {
        let c = Chain::human();
        let a = simulate_push(&c, &stiff(), ChainState::upright(), 2, 30.0, 2.0, 1e-3, 1.0);
        let b = simulate_push(&c, &stiff(), ChainState::upright(), 2, 30.0, 2.0, 1e-3, 1.0);
        assert_eq!(a.0, b.0);
    }
}
