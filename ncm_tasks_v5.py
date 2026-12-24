"""NCM task templates v5: ragdoll / joint-control physics. Five task families whose prompts carry seed-specific
constants and whose tests call the function on several inputs (so the model must implement the formula, not
return one number). Expected values are computed by the independent Python reference in this file; the
Rust TitanRagdoll crate is NOT used as a judge. Each task also carries a hidden `ref` Rust solution used only by
selftest5.py (the proposer ignores it). Enable with env NCM_V5=1."""
import math, random

TOL = "    let close = |a: f64, b: f64| (a - b).abs() <= 1e-9 * (1.0 + b.abs());\n"


def _rng(si, fam):
    return random.Random(si * 7919 + fam * 104729 + 12345)


def _f(x):
    s = repr(float(x))
    return s


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


# ---------------------------------------------------------------- A: clamped PD torque (rad or degrees)
def _pd(angle, vel, target, kp, kd, limit):
    return _clamp(kp * (target - angle) + kd * (0.0 - vel), -limit, limit)


def task_pd(si):
    r = _rng(si, 1)
    deg = si % 2 == 1
    kp = round(r.uniform(20, 400), 1)
    kd = round(r.uniform(1, 60), 1)
    limit = round(r.uniform(15, 150), 1)
    cases = []
    for _ in range(6):
        if deg:
            cases.append((round(r.uniform(-120, 120), 1), round(r.uniform(-300, 300), 1), round(r.uniform(-120, 120), 1)))
        else:
            cases.append((round(r.uniform(-2.5, 2.5), 3), round(r.uniform(-6, 6), 3), round(r.uniform(-2.5, 2.5), 3)))
    cases.append((0.0, 0.0, 170.0 if deg else 3.0))      # saturates high
    cases.append((0.0, 0.0, -170.0 if deg else -3.0))    # saturates low
    cases.append((0.5, 0.0, 0.5))                        # zero error
    vd = 0.5 * limit / kd                                # damping-only cases that stay below the limit
    if deg: vd = math.degrees(vd)
    cases.append((0.7, round(vd, 3), 0.7))
    cases.append((-0.7, -round(vd, 3), -0.7))
    conv = (lambda v: math.radians(v)) if deg else (lambda v: v)
    exp = [_pd(conv(a), conv(v), conv(t), kp, kd, limit) for a, v, t in cases]
    units = ("`angle` and `target` are in DEGREES and `velocity` is in degrees per second, but KP and KD are per RADIAN "
             "(convert the three inputs to radians first). " if deg else "All angles are in radians. ")
    mission = ("Write `pub fn pd_torque(angle: f64, velocity: f64, target: f64) -> f64`, a joint PD controller. Define and use "
               "exactly these constants: `const KP: f64 = %s; const KD: f64 = %s; const LIMIT: f64 = %s;`. %s"
               "The raw torque is KP*(target - angle) + KD*(0 - velocity). Return it clamped to the range [-LIMIT, LIMIT]."
               % (_f(kp), _f(kd), _f(limit), units))
    test = TOL + "".join("    assert!(close(pd_torque(%s, %s, %s), %s), \"case %d\");\n" % (_f(a), _f(v), _f(t), _f(e), i)
                         for i, ((a, v, t), e) in enumerate(zip(cases, exp)))
    conv_r = ("let (angle, velocity, target) = (angle.to_radians(), velocity.to_radians(), target.to_radians());\n    " if deg else "")
    ref = ("const KP: f64 = %s; const KD: f64 = %s; const LIMIT: f64 = %s;\n"
           "pub fn pd_torque(angle: f64, velocity: f64, target: f64) -> f64 {\n    %s"
           "(KP * (target - angle) + KD * (0.0 - velocity)).clamp(-LIMIT, LIMIT)\n}\n" % (_f(kp), _f(kd), _f(limit), conv_r))
    return dict(name="ragdoll_pd_torque", mission=mission, test=test, ref=ref)


# ---------------------------------------------------------------- B: one joint step (optional joint limits)
def _step(angle, vel, target, dt, inertia, kp, kd, tmax, lim):
    tau = _clamp(kp * (target - angle) + kd * (0.0 - vel), -tmax, tmax)
    vel = vel + tau / inertia * dt
    angle = angle + vel * dt
    if lim:
        lo, hi = lim
        if angle > hi:
            angle = hi
            if vel > 0: vel = 0.0
        elif angle < lo:
            angle = lo
            if vel < 0: vel = 0.0
    return angle, vel


def task_step(si):
    r = _rng(si, 2)
    inertia = round(r.uniform(0.3, 4.0), 2)
    kp = round(r.uniform(30, 500), 1)
    kd = round(r.uniform(2, 50), 1)
    tmax = round(r.uniform(20, 120), 1)
    has_lim = si % 3 != 0
    lo = round(r.uniform(-1.8, -0.6), 2)
    hi = round(r.uniform(0.6, 1.8), 2)
    lim = (lo, hi) if has_lim else None
    cases = []
    for _ in range(5):
        cases.append((round(r.uniform(-0.9, 0.9), 3), round(r.uniform(-4, 4), 3), round(r.uniform(-1.2, 1.2), 3),
                      r.choice([0.002, 0.005, 0.01, 0.0166])))
    if lim:
        cases.append((hi - 0.001, 5.0, hi, 0.01))     # runs into the upper limit
        cases.append((lo + 0.001, -5.0, lo, 0.01))    # runs into the lower limit
        cases.append((hi - 0.001, -1.0, 0.0, 0.002))  # moving away from the limit: velocity must be kept
    exp = [_step(a, v, t, dt, inertia, kp, kd, tmax, lim) for a, v, t, dt in cases]
    limtxt = ("Joint limits: define `const LO: f64 = %s; const HI: f64 = %s;`. After the two updates, if the new angle is "
              "above HI set the angle to HI and, if the new velocity is positive, set the velocity to 0; else if the new angle is "
              "below LO set the angle to LO and, if the new velocity is negative, set the velocity to 0. " % (_f(lo), _f(hi))
              if lim else "There are no joint limits. ")
    mission = ("Write `pub fn step_joint(angle: f64, velocity: f64, target: f64, dt: f64) -> (f64, f64)` advancing one hinge joint by "
               "one time step with semi-implicit Euler, returning (new_angle, new_velocity). Define and use exactly these constants: "
               "`const INERTIA: f64 = %s; const KP: f64 = %s; const KD: f64 = %s; const MAX_TORQUE: f64 = %s;`. "
               "Torque = KP*(target - angle) + KD*(0 - velocity), clamped to [-MAX_TORQUE, MAX_TORQUE]. Then FIRST update the velocity: "
               "velocity += torque / INERTIA * dt, and THEN update the angle using the NEW velocity: angle += velocity * dt. %s"
               % (_f(inertia), _f(kp), _f(kd), _f(tmax), limtxt))
    test = TOL + "".join(
        "    let (a, v) = step_joint(%s, %s, %s, %s);\n    assert!(close(a, %s) && close(v, %s), \"case %d\");\n"
        % (_f(c[0]), _f(c[1]), _f(c[2]), _f(c[3]), _f(e[0]), _f(e[1]), i) for i, (c, e) in enumerate(zip(cases, exp)))
    limref = ("    if angle > HI { angle = HI; if velocity > 0.0 { velocity = 0.0; } }\n"
              "    else if angle < LO { angle = LO; if velocity < 0.0 { velocity = 0.0; } }\n" if lim else "")
    consts = "const INERTIA: f64 = %s; const KP: f64 = %s; const KD: f64 = %s; const MAX_TORQUE: f64 = %s;\n" % (
        _f(inertia), _f(kp), _f(kd), _f(tmax))
    if lim: consts += "const LO: f64 = %s; const HI: f64 = %s;\n" % (_f(lo), _f(hi))
    ref = (consts + "pub fn step_joint(angle: f64, velocity: f64, target: f64, dt: f64) -> (f64, f64) {\n"
           "    let torque = (KP * (target - angle) + KD * (0.0 - velocity)).clamp(-MAX_TORQUE, MAX_TORQUE);\n"
           "    let mut velocity = velocity + torque / INERTIA * dt;\n    let mut angle = angle + velocity * dt;\n"
           + limref + "    (angle, velocity)\n}\n")
    return dict(name="ragdoll_step_joint", mission=mission, test=test, ref=ref)


# ---------------------------------------------------------------- C: steps until the joint settles
def _settle(target, dt, inertia, kp, kd, tmax, tol, vtol, cap=100000):
    a = v = 0.0
    for n in range(1, cap + 1):
        a, v = _step(a, v, target, dt, inertia, kp, kd, tmax, None)
        if abs(a - target) <= tol and abs(v) <= vtol:
            return n
    return cap


def task_settle(si):
    r = _rng(si, 3)
    for _ in range(200):
        inertia = round(r.choice([r.uniform(0.4, 0.75), r.uniform(1.3, 3.0)]), 2)   # not near 1, so dividing by it matters
        kp = round(r.uniform(50, 400), 1)
        zeta = r.uniform(0.8, 1.4)
        kd = round(zeta * 2 * math.sqrt(kp * inertia), 1)
        target = round(r.uniform(0.2, 1.2), 2)
        tmax = round(r.uniform(0.5, 1.5) * kp * target, 1)
        dt = r.choice([0.002, 0.005, 0.01])
        tol = round(r.uniform(0.005, 0.02), 3)
        vtol = round(r.uniform(0.02, 0.1), 3)
        n = _settle(target, dt, inertia, kp, kd, tmax, tol, vtol)
        # reject borderline parameter sets (a different float rounding order must not change the answer)
        nb = [_settle(target, dt, inertia, kp, kd, tmax, tol * (1 + e), vtol * (1 + e)) for e in (-1e-6, 1e-6)]
        n_novt = _settle(target, dt, inertia, kp, kd, tmax, tol, 1e9)
        if all(x == n for x in nb) and 20 <= n < 50000 and (n_novt != n or _ == 199):
            break
    mission = ("Write `pub fn steps_to_settle() -> usize` simulating one hinge joint that starts at angle 0 and velocity 0 and is driven "
               "toward a target. Define and use exactly these constants: `const TARGET: f64 = %s; const DT: f64 = %s; const INERTIA: f64 = %s; "
               "const KP: f64 = %s; const KD: f64 = %s; const MAX_TORQUE: f64 = %s; const TOL: f64 = %s; const VTOL: f64 = %s;`. Each step: "
               "torque = KP*(TARGET - angle) + KD*(0 - velocity), clamped to [-MAX_TORQUE, MAX_TORQUE]; THEN velocity += torque / INERTIA * DT; "
               "THEN angle += velocity * DT (using the new velocity). After each step, count it, and if |angle - TARGET| <= TOL and "
               "|velocity| <= VTOL return the number of steps taken so far. If that never happens within 100000 steps return 100000."
               % (_f(target), _f(dt), _f(inertia), _f(kp), _f(kd), _f(tmax), _f(tol), _f(vtol)))
    test = "    assert_eq!(steps_to_settle(), %d);\n" % n
    ref = ("const TARGET: f64 = %s; const DT: f64 = %s; const INERTIA: f64 = %s; const KP: f64 = %s; const KD: f64 = %s; "
           "const MAX_TORQUE: f64 = %s; const TOL: f64 = %s; const VTOL: f64 = %s;\n"
           "pub fn steps_to_settle() -> usize {\n    let (mut a, mut v) = (0.0f64, 0.0f64);\n"
           "    for n in 1..=100000usize {\n"
           "        let t = (KP * (TARGET - a) + KD * (0.0 - v)).clamp(-MAX_TORQUE, MAX_TORQUE);\n"
           "        v += t / INERTIA * DT;\n        a += v * DT;\n"
           "        if (a - TARGET).abs() <= TOL && v.abs() <= VTOL { return n; }\n    }\n    100000\n}\n"
           % (_f(target), _f(dt), _f(inertia), _f(kp), _f(kd), _f(tmax), _f(tol), _f(vtol)))
    return dict(name="ragdoll_steps_to_settle", mission=mission, test=test, ref=ref)


# ---------------------------------------------------------------- D: centre of mass with a noise filter
def _com(masses, xs, zs, min_mass):
    if not (len(masses) == len(xs) == len(zs)): return None
    keep = [i for i, m in enumerate(masses) if m >= min_mass]
    tot = sum(masses[i] for i in keep)
    if not keep or tot <= 0: return None
    return (sum(masses[i] * xs[i] for i in keep) / tot, sum(masses[i] * zs[i] for i in keep) / tot)


def task_com(si):
    r = _rng(si, 4)
    min_mass = round(r.uniform(0.3, 3.0), 1)
    cases = []
    for _ in range(4):
        n = r.randint(2, 7)
        cases.append(([round(r.uniform(0.1, 20), 1) for _ in range(n)], [round(r.uniform(-1, 1), 2) for _ in range(n)],
                      [round(r.uniform(-1, 1), 2) for _ in range(n)]))
    cases.append(([min_mass / 2, min_mass / 3], [0.1, 0.2], [0.3, 0.4]))          # everything ignored -> None
    cases.append(([5.0, 6.0], [0.1, 0.2], [0.3]))                                  # length mismatch -> None
    cases.append(([], [], []))                                                     # empty -> None
    cases.append(([min_mass, min_mass / 2, 4.0], [1.0, 9.0, 3.0], [2.0, 9.0, -1.0]))  # light part ignored, equal-to-min kept
    exp = [_com(m, x, z, min_mass) for m, x, z in cases]

    def arr(v): return "&[" + ", ".join(_f(q) for q in v) + "]"
    mission = ("Write `pub fn center_of_mass(masses: &[f64], xs: &[f64], zs: &[f64]) -> Option<(f64, f64)>` returning the mass-weighted "
               "centre (x, z) of a character's body parts. Define and use `const MIN_MASS: f64 = %s;`. Parts whose mass is LESS than MIN_MASS are "
               "sensor noise and must be ignored completely (a part whose mass equals MIN_MASS is kept). Return None if the three slices do not "
               "all have the same length, or if no part is left after ignoring, or if the total remaining mass is not positive. "
               "Otherwise return Some((sum(m*x)/sum(m), sum(m*z)/sum(m))) over the remaining parts." % _f(min_mass))
    lines = []
    for i, ((m, x, z), e) in enumerate(zip(cases, exp)):
        call = "center_of_mass(%s, %s, %s)" % (arr(m), arr(x), arr(z))
        if e is None:
            lines.append("    assert!(%s.is_none(), \"case %d\");\n" % (call, i))
        else:
            lines.append("    match %s {\n        Some((x, z)) => assert!(close(x, %s) && close(z, %s), \"case %d\"),\n"
                         "        None => panic!(\"case %d: expected Some\"),\n    }\n" % (call, _f(e[0]), _f(e[1]), i, i))
    test = TOL + "".join(lines)
    ref = ("const MIN_MASS: f64 = %s;\n"
           "pub fn center_of_mass(masses: &[f64], xs: &[f64], zs: &[f64]) -> Option<(f64, f64)> {\n"
           "    if masses.len() != xs.len() || masses.len() != zs.len() { return None; }\n"
           "    let (mut tot, mut sx, mut sz, mut kept) = (0.0f64, 0.0f64, 0.0f64, 0usize);\n"
           "    for i in 0..masses.len() {\n        if masses[i] < MIN_MASS { continue; }\n"
           "        tot += masses[i]; sx += masses[i] * xs[i]; sz += masses[i] * zs[i]; kept += 1;\n    }\n"
           "    if kept == 0 || tot <= 0.0 { return None; }\n    Some((sx / tot, sz / tot))\n}\n" % _f(min_mass))
    return dict(name="ragdoll_center_of_mass", mission=mission, test=test, ref=ref)


# ---------------------------------------------------------------- E: balance check on the support polygon
def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    lo = []
    for p in pts:
        while len(lo) >= 2 and _cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and _cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _balanced(com, contacts, strict):
    h = _hull([(x, z) for x, z, on in contacts if on])
    if len(h) < 3: return False
    cs = [_cross(h[i], h[(i + 1) % len(h)], com) for i in range(len(h))]
    return all(c > 0 for c in cs) if strict else all(c >= 0 for c in cs)


def task_balance(si):
    r = _rng(si, 5)
    strict = (si // 2) % 2 == 1
    cases = []
    for _ in range(3):
        n = r.randint(4, 7)
        pts = [(float(r.randint(0, 8)), float(r.randint(0, 8)), r.random() < 0.85) for _ in range(n)]
        h = _hull([(x, z) for x, z, on in pts if on])
        coms = [(float(r.randint(-2, 10)), float(r.randint(-2, 10))), (r.randint(0, 16) / 2.0, r.randint(0, 16) / 2.0)]
        if len(h) >= 3:
            coms.append(h[0])                                                        # exactly on a vertex
            coms.append(((h[0][0] + h[1][0]) / 2.0, (h[0][1] + h[1][1]) / 2.0))     # exactly on an edge
            coms.append((sum(p[0] for p in h) / len(h), sum(p[1] for p in h) / len(h)))
        cases.append((pts, coms))
    cases.append(([(0.0, 0.0, True), (4.0, 0.0, True), (8.0, 0.0, True), (2.0, 5.0, False)], [(4.0, 0.0), (4.0, 1.0)]))   # collinear
    cases.append(([(0.0, 0.0, True), (6.0, 0.0, True), (0.0, 6.0, True)], [(1.0, 1.0), (3.0, 3.0), (7.0, 7.0)]))
    cases.append(([(0.0, 0.0, False), (6.0, 0.0, False), (0.0, 6.0, False)], [(1.0, 1.0)]))                                  # nothing touching
    lines = []
    for pts, coms in cases:
        arr = "&[" + ", ".join("(%s, %s, %s)" % (_f(x), _f(z), "true" if on else "false") for x, z, on in pts) + "]"
        for c in coms:
            lines.append("    assert_eq!(is_balanced((%s, %s), %s), %s);\n" % (_f(c[0]), _f(c[1]), arr,
                                                                                "true" if _balanced(c, pts, strict) else "false"))
    edge = ("STRICTLY inside the polygon: a centre of mass exactly on an edge or vertex is NOT balanced"
            if strict else "inside the polygon OR exactly on its boundary (edge or vertex)")
    mission = ("Write `pub fn is_balanced(com: (f64, f64), contacts: &[(f64, f64, bool)]) -> bool` deciding whether a character is statically "
               "balanced. `com` is the centre of mass projected on the ground (x, z). Each contact is (x, z, touching); only contacts with "
               "touching == true count. The support polygon is the convex hull of the touching points. If the touching points do not enclose a "
               "positive area (fewer than 3 distinct points, or all on one line) return false. Otherwise return true exactly when `com` is %s. "
               "Coordinates are small whole or half numbers, so exact comparisons with cross products are safe." % edge)
    cmp = ">" if strict else ">="
    ref = ("fn cross(o: (f64, f64), a: (f64, f64), b: (f64, f64)) -> f64 { (a.0 - o.0) * (b.1 - o.1) - (a.1 - o.1) * (b.0 - o.0) }\n"
           "pub fn is_balanced(com: (f64, f64), contacts: &[(f64, f64, bool)]) -> bool {\n"
           "    let mut p: Vec<(f64, f64)> = contacts.iter().filter(|c| c.2).map(|c| (c.0, c.1)).collect();\n"
           "    p.sort_by(|a, b| a.partial_cmp(b).unwrap());\n    p.dedup();\n    if p.len() < 3 { return false; }\n"
           "    let mut lo: Vec<(f64, f64)> = Vec::new();\n"
           "    for &q in &p { while lo.len() >= 2 && cross(lo[lo.len() - 2], lo[lo.len() - 1], q) <= 0.0 { lo.pop(); } lo.push(q); }\n"
           "    let mut up: Vec<(f64, f64)> = Vec::new();\n"
           "    for &q in p.iter().rev() { while up.len() >= 2 && cross(up[up.len() - 2], up[up.len() - 1], q) <= 0.0 { up.pop(); } up.push(q); }\n"
           "    lo.pop(); up.pop(); lo.extend(up);\n    let h = lo;\n    if h.len() < 3 { return false; }\n"
           "    (0..h.len()).all(|i| cross(h[i], h[(i + 1) %% h.len()], com) %s 0.0)\n}\n" % cmp)
    return dict(name="ragdoll_is_balanced", mission=mission, test=test_join(lines), ref=ref)


def test_join(lines):
    return "".join(lines)


def extra(bp):
    si = bp["seed_idx"] if isinstance(bp.get("seed_idx"), int) else 0
    return [task_pd(si), task_step(si), task_settle(si), task_com(si), task_balance(si)]
