"""NCM task templates v4: ONE task family, many distinct prompts. assignment_variant is the min_assignment_cost
problem (bitmask DP over a one-to-one assignment) with a different subset size, distance rule and min/max per
arena, so the model must learn the algorithm instead of memorising ~9 prompts. Expected values computed in
Python. Enable with env NCM_V4=1."""

METRICS = ["Manhattan", "Chebyshev", "squared Euclidean"]
MODES = ["minimum", "maximum"]

def _dist(metric, a, b):
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    if metric == "Manhattan": return dr + dc
    if metric == "Chebyshev": return max(dr, dc)
    return dr * dr + dc * dc

def _solve(sp, ob, metric, mode):
    n = len(sp)
    dp = {0: 0}
    for i in range(n):
        nd = {}
        for mask, cost in dp.items():
            for j in range(n):
                if mask >> j & 1: continue
                c = cost + _dist(metric, sp[i], ob[j]); m = mask | 1 << j
                if m not in nd or (c < nd[m] if mode == "minimum" else c > nd[m]): nd[m] = c
        dp = nd
    return dp[(1 << n) - 1]

def params(si):
    idx = si % 42
    return 3 + idx % 7, METRICS[(idx // 7) % 3], MODES[idx // 21]

def extra(bp):
    si = bp["seed_idx"] if isinstance(bp.get("seed_idx"), int) else 0
    k, metric, mode = params(si)
    sp, ob = bp["spawns"][:k], bp["objectives"][:k]
    val = _solve(sp, ob, metric, mode)
    dist_txt = {"Manhattan": "Manhattan distance |dr| + |dc|",
                "Chebyshev": "Chebyshev distance max(|dr|, |dc|)",
                "squared Euclidean": "squared Euclidean distance dr*dr + dc*dc"}[metric]
    mission = ("Write `pub fn assignment_variant() -> usize`: use only the FIRST %d entries of ARENA_SPAWNS and the "
               "FIRST %d entries of ARENA_OBJECTIVES. Assign each of those spawns to a distinct one of those "
               "objectives (one-to-one). The cost of pairing a spawn with an objective is the %s. Return the %s "
               "possible total cost over all %d pairs." % (k, k, dist_txt, mode, k))
    return [dict(name="assignment_variant", mission=mission,
                 test="    assert_eq!(assignment_variant(), %d);\n" % val)]
