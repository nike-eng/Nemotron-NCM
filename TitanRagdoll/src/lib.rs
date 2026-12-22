//! TitanRagdoll: first building blocks for active-ragdoll control.
//! Std-only and deterministic so every function can be judged by unit tests.

pub mod chain;

/// Joint parameters (1-DoF hinge). All SI units.
#[derive(Clone, Copy, Debug)]
pub struct JointParams {
    pub inertia: f64,    // kg*m^2, must be > 0
    pub kp: f64,         // stiffness, N*m/rad
    pub kd: f64,         // damping, N*m*s/rad
    pub max_torque: f64, // N*m, torque is clamped to +/- this
    pub min_angle: f64,  // rad
    pub max_angle: f64,  // rad
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct JointState {
    pub angle: f64,
    pub velocity: f64,
}

/// PD controller torque: kp*(target - angle) + kd*(target_vel - velocity).
pub fn pd_torque(kp: f64, kd: f64, angle: f64, velocity: f64, target: f64, target_vel: f64) -> f64 {
    kp * (target - angle) + kd * (target_vel - velocity)
}

/// Damping that makes a PD-driven joint critically damped: 2*sqrt(kp*inertia).
pub fn critical_damping(kp: f64, inertia: f64) -> f64 {
    2.0 * (kp * inertia).sqrt()
}

/// Clamp a torque to +/- limit.
pub fn clamp_torque(torque: f64, limit: f64) -> f64 {
    torque.max(-limit).min(limit)
}

/// One semi-implicit Euler step toward `target` (velocity first, then angle).
/// Torque is clamped; hitting a joint limit clamps the angle and zeroes the
/// velocity if it was pushing into the limit.
pub fn step_joint(s: JointState, p: &JointParams, target: f64, dt: f64) -> JointState {
    let tau = clamp_torque(pd_torque(p.kp, p.kd, s.angle, s.velocity, target, 0.0), p.max_torque);
    let mut velocity = s.velocity + (tau / p.inertia) * dt;
    let mut angle = s.angle + velocity * dt;
    if angle > p.max_angle {
        angle = p.max_angle;
        if velocity > 0.0 { velocity = 0.0; }
    } else if angle < p.min_angle {
        angle = p.min_angle;
        if velocity < 0.0 { velocity = 0.0; }
    }
    JointState { angle, velocity }
}

/// Mass-weighted centre of mass of points on the ground plane (x, z).
/// Returns None for empty input or non-positive total mass.
pub fn center_of_mass(masses: &[f64], points: &[(f64, f64)]) -> Option<(f64, f64)> {
    if masses.len() != points.len() || masses.is_empty() { return None; }
    let total: f64 = masses.iter().sum();
    if total <= 0.0 { return None; }
    let x = masses.iter().zip(points).map(|(m, p)| m * p.0).sum::<f64>() / total;
    let z = masses.iter().zip(points).map(|(m, p)| m * p.1).sum::<f64>() / total;
    Some((x, z))
}

fn cross(o: (f64, f64), a: (f64, f64), b: (f64, f64)) -> f64 {
    (a.0 - o.0) * (b.1 - o.1) - (a.1 - o.1) * (b.0 - o.0)
}

/// Convex hull (Andrew's monotone chain), counter-clockwise, no repeated end point.
pub fn convex_hull(points: &[(f64, f64)]) -> Vec<(f64, f64)> {
    let mut pts: Vec<(f64, f64)> = points.to_vec();
    pts.sort_by(|a, b| a.partial_cmp(b).unwrap());
    pts.dedup();
    if pts.len() < 3 { return pts; }
    let mut hull: Vec<(f64, f64)> = Vec::new();
    for &p in &pts {
        while hull.len() >= 2 && cross(hull[hull.len() - 2], hull[hull.len() - 1], p) <= 0.0 { hull.pop(); }
        hull.push(p);
    }
    let lower = hull.len() + 1;
    for &p in pts.iter().rev().skip(1) {
        while hull.len() >= lower && cross(hull[hull.len() - 2], hull[hull.len() - 1], p) <= 0.0 { hull.pop(); }
        hull.push(p);
    }
    hull.pop();
    hull
}

/// A character is statically balanced if its centre of mass (projected on the
/// ground) lies inside or on the convex hull of its ground contacts.
pub fn is_balanced(com: (f64, f64), contacts: &[(f64, f64)]) -> bool {
    let h = convex_hull(contacts);
    match h.len() {
        0 => false,
        1 => com == h[0],
        2 => cross(h[0], h[1], com).abs() < 1e-12
            && com.0 >= h[0].0.min(h[1].0) - 1e-12 && com.0 <= h[0].0.max(h[1].0) + 1e-12
            && com.1 >= h[0].1.min(h[1].1) - 1e-12 && com.1 <= h[0].1.max(h[1].1) + 1e-12,
        n => (0..n).all(|i| cross(h[i], h[(i + 1) % n], com) >= -1e-12),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn params(kp: f64, kd: f64) -> JointParams {
        JointParams { inertia: 1.0, kp, kd, max_torque: 1.0e6, min_angle: -10.0, max_angle: 10.0 }
    }
    fn simulate(p: &JointParams, target: f64, seconds: f64, dt: f64) -> (JointState, f64) {
        let mut s = JointState { angle: 0.0, velocity: 0.0 };
        let mut peak = f64::MIN;
        for _ in 0..(seconds / dt) as usize { s = step_joint(s, p, target, dt); peak = peak.max(s.angle); }
        (s, peak)
    }

    #[test]
    fn zero_error_gives_zero_torque() {
        assert_eq!(pd_torque(100.0, 5.0, 0.3, 0.0, 0.3, 0.0), 0.0);
    }
    #[test]
    fn torque_pushes_toward_target() {
        assert!(pd_torque(100.0, 5.0, 0.0, 0.0, 1.0, 0.0) > 0.0);
        assert!(pd_torque(100.0, 5.0, 1.0, 0.0, 0.0, 0.0) < 0.0);
    }
    #[test]
    fn torque_exact_value() {
        // 100*(0.5-0.2) + 4*(0-1.5) = 30 - 6 = 24
        assert!((pd_torque(100.0, 4.0, 0.2, 1.5, 0.5, 0.0) - 24.0).abs() < 1e-12);
    }
    #[test]
    fn damping_opposes_velocity() {
        assert!(pd_torque(0.0, 5.0, 0.0, 2.0, 0.0, 0.0) < 0.0);
    }
    #[test]
    fn critical_damping_formula() {
        assert!((critical_damping(100.0, 1.0) - 20.0).abs() < 1e-12);
        assert!((critical_damping(400.0, 4.0) - 80.0).abs() < 1e-12);
    }
    #[test]
    fn critically_damped_settles_without_overshoot() {
        let p = params(100.0, critical_damping(100.0, 1.0));
        let (s, peak) = simulate(&p, 0.5, 2.0, 1.0 / 240.0);
        assert!(peak <= 0.5 + 1e-3, "overshoot: {}", peak);
        assert!((s.angle - 0.5).abs() < 1e-3);
        assert!(s.velocity.abs() < 1e-2);
    }
    #[test]
    fn underdamped_overshoots() {
        let p = params(100.0, 2.0);
        let (_s, peak) = simulate(&p, 0.5, 2.0, 1.0 / 240.0);
        assert!(peak > 0.5 * 1.2, "peak {}", peak);
    }
    #[test]
    fn overdamped_never_overshoots_but_is_slower() {
        let crit = params(100.0, critical_damping(100.0, 1.0));
        let over = params(100.0, 80.0);
        let (sc, _) = simulate(&crit, 0.5, 0.5, 1.0 / 240.0);
        let (so, peak) = simulate(&over, 0.5, 0.5, 1.0 / 240.0);
        assert!(peak <= 0.5);
        assert!(so.angle < sc.angle);
    }
    #[test]
    fn stable_at_60hz() {
        let p = params(100.0, critical_damping(100.0, 1.0));
        let (s, _) = simulate(&p, 0.5, 3.0, 1.0 / 60.0);
        assert!(s.angle.is_finite() && (s.angle - 0.5).abs() < 1e-3);
    }
    #[test]
    fn torque_is_clamped() {
        assert_eq!(clamp_torque(500.0, 50.0), 50.0);
        assert_eq!(clamp_torque(-500.0, 50.0), -50.0);
        assert_eq!(clamp_torque(10.0, 50.0), 10.0);
    }
    #[test]
    fn clamped_motor_limits_acceleration() {
        let mut p = params(1.0e6, 0.0);
        p.max_torque = 10.0; // inertia 1 -> accel 10 rad/s^2
        let s = step_joint(JointState { angle: 0.0, velocity: 0.0 }, &p, 1.0, 0.1);
        assert!((s.velocity - 1.0).abs() < 1e-12);
    }
    #[test]
    fn heavier_joint_accelerates_slower() {
        let mut light = params(10.0, 0.0);
        let mut heavy = params(10.0, 0.0);
        light.inertia = 1.0;
        heavy.inertia = 4.0;
        let s0 = JointState { angle: 0.0, velocity: 0.0 };
        let a = step_joint(s0, &light, 1.0, 0.1); // tau 10 -> v = 10/1*0.1 = 1.0
        let b = step_joint(s0, &heavy, 1.0, 0.1); // v = 10/4*0.1 = 0.25
        assert!((a.velocity - 1.0).abs() < 1e-12);
        assert!((b.velocity - 0.25).abs() < 1e-12);
    }
    #[test]
    fn critical_damping_scales_with_inertia() {
        let p = JointParams { inertia: 4.0, kp: 100.0, kd: critical_damping(100.0, 4.0), max_torque: 1e6, min_angle: -10.0, max_angle: 10.0 };
        let mut s = JointState { angle: 0.0, velocity: 0.0 };
        let mut peak = f64::MIN;
        for _ in 0..960 { s = step_joint(s, &p, 0.5, 1.0 / 240.0); peak = peak.max(s.angle); }
        assert!(peak <= 0.5 + 1e-3 && (s.angle - 0.5).abs() < 1e-2);
    }
    #[test]
    fn joint_limit_stops_motion() {
        let mut p = params(100.0, 10.0);
        p.max_angle = 0.3;
        let (s, peak) = simulate(&p, 2.0, 2.0, 1.0 / 240.0);
        assert!(peak <= 0.3 + 1e-12);
        assert!((s.angle - 0.3).abs() < 1e-9);
        assert!(s.velocity >= 0.0 && s.velocity.abs() < 1e-9);
    }
    #[test]
    fn deterministic() {
        let p = params(100.0, 20.0);
        let a = simulate(&p, 0.5, 1.0, 1.0 / 60.0).0;
        let b = simulate(&p, 0.5, 1.0, 1.0 / 60.0).0;
        assert_eq!(a, b);
    }
    #[test]
    fn com_weighted_average() {
        let c = center_of_mass(&[1.0, 3.0], &[(0.0, 0.0), (4.0, 8.0)]).unwrap();
        assert!((c.0 - 3.0).abs() < 1e-12 && (c.1 - 6.0).abs() < 1e-12);
    }
    #[test]
    fn com_rejects_bad_input() {
        assert_eq!(center_of_mass(&[], &[]), None);
        assert_eq!(center_of_mass(&[1.0], &[(0.0, 0.0), (1.0, 1.0)]), None);
        assert_eq!(center_of_mass(&[0.0], &[(1.0, 1.0)]), None);
    }
    #[test]
    fn hull_drops_interior_points() {
        let h = convex_hull(&[(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0), (1.0, 1.0)]);
        assert_eq!(h.len(), 4);
        assert!(!h.contains(&(1.0, 1.0)));
    }
    #[test]
    fn balanced_inside_support_polygon() {
        let feet = [(-0.2, 0.0), (0.2, 0.0), (-0.2, 0.3), (0.2, 0.3)];
        assert!(is_balanced((0.0, 0.15), &feet));
        assert!(is_balanced((0.2, 0.3), &feet)); // on the edge counts
    }
    #[test]
    fn falls_when_com_outside_support() {
        let feet = [(-0.2, 0.0), (0.2, 0.0), (-0.2, 0.3), (0.2, 0.3)];
        assert!(!is_balanced((0.5, 0.15), &feet));
        assert!(!is_balanced((0.0, -0.1), &feet));
    }
    #[test]
    fn no_contacts_means_not_balanced() {
        assert!(!is_balanced((0.0, 0.0), &[]));
    }
    #[test]
    fn single_foot_line_support() {
        assert!(is_balanced((0.1, 0.0), &[(0.0, 0.0), (0.2, 0.0)]));
        assert!(!is_balanced((0.1, 0.05), &[(0.0, 0.0), (0.2, 0.0)]));
    }
}
