import os
os.environ["NCM_V5"]="1"; os.environ["ONLY"]="ragdoll_pd_torque,ragdoll_step_joint,ragdoll_steps_to_settle,ragdoll_center_of_mass,ragdoll_is_balanced"
import ncm_proposer as P
MUT = {
 "ragdoll_pd_torque": [(".clamp(-LIMIT, LIMIT)", ""), ("KD * (0.0 - velocity)", "KD * (velocity - 0.0)"), ("(target - angle)", "(angle - target)")],
 "ragdoll_step_joint": [("let mut angle = angle + velocity * dt;", "let mut angle = angle + (velocity - torque / INERTIA * dt) * dt;"),
                        ("velocity + torque / INERTIA * dt", "velocity + torque * dt"), (".clamp(-MAX_TORQUE, MAX_TORQUE)", "")],
 "ragdoll_steps_to_settle": [("a += v * DT;", "a += (v - t / INERTIA * DT) * DT;"), ("v += t / INERTIA * DT;", "v += t * DT;"), ("v.abs() <= VTOL", "true")],
 "ragdoll_center_of_mass": [("if masses[i] < MIN_MASS { continue; }", ""), ("masses[i] < MIN_MASS", "masses[i] <= MIN_MASS"),
                            ("if masses.len() != xs.len() || masses.len() != zs.len() { return None; }", "")],
 "ragdoll_is_balanced": [("<= 0.0 { lo.pop(); }", "< 0.0 { lo.pop(); }"), (".filter(|c| c.2)", ""), (" >= 0.0)", " > 0.0)"), (" > 0.0)", " >= 0.0)")],
}
ref_fail = {}; mut_total = {}; mut_rej = {}; unique = {}
seeds = list(range(0, 60)) + [900, 901]
for seed in seeds:
    bp = P.LiveNCMCoprocessor().generate_arena_blueprint(seed)
    for t in P.make_tasks(bp):
        n = t["name"]; unique.setdefault(n, set()).add(P.build_prompt(bp, t))
        ok, msg = P.verify(bp, t, t["ref"])
        if not ok:
            ref_fail[n] = ref_fail.get(n, 0) + 1
            if ref_fail[n] <= 2: print("REF FAIL", seed, n, msg[-250:].replace("\n", " "))
        if seed % 6 == 0:
            for a, b in MUT[n]:
                if a not in t["ref"]: continue          # this mutation does not apply to this variant
                mut_total[(n, a)] = mut_total.get((n, a), 0) + 1
                if not P.verify(bp, t, t["ref"].replace(a, b, 1))[0]: mut_rej[(n, a)] = mut_rej.get((n, a), 0) + 1
print("reference failures:", ref_fail or "none")
for k in sorted(mut_total): print("%-26s mutant rejected %d/%d  <- %s" % (k[0], mut_rej.get(k, 0), mut_total[k], k[1][:44]))
print("unique prompts over %d seeds:" % len(seeds), {k: len(v) for k, v in unique.items()})
