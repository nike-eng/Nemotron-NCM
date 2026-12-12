"""NCM-grounded task proposer + verifier. Tests assert TRUE facts computed from the arena."""
import json, os, re, subprocess, tempfile, shutil
from phase2_fusion import LiveNCMCoprocessor

SYSTEM = ("You are a Rust engineer for the TITANRAGE cyberdeck engine. Use only the Rust "
          "standard library. Output one complete ```rust block with no explanation.")

def _man(a, b): return abs(a[0]-b[0]) + abs(a[1]-b[1])

def make_tasks(bp):
    sp, ob = bp["spawns"], bp["objectives"]
    g = bp["raw_grid"]
    grid = [[int(v) for v in row.split()] for row in g.strip().splitlines()] if isinstance(g, str) else g
    tasks = []
    # 1. nearest objective distance per spawn
    exp = [min(_man(s, o) for o in ob) for s in sp]
    tasks.append(dict(
        name="nearest_objective",
        mission="Write `pub fn nearest_objective_dist(spawn: (usize, usize)) -> usize` returning the Manhattan distance from `spawn` to the closest entry of ARENA_OBJECTIVES.",
        test="".join("    assert_eq!(nearest_objective_dist(ARENA_SPAWNS[%d]), %d);\n" % (i, e) for i, e in enumerate(exp))))
    # 2. min pairwise spawn distance
    pairs = [_man(a, b) for i, a in enumerate(sp) for b in sp[i+1:]]
    tasks.append(dict(
        name="min_spawn_gap",
        mission="Write `pub fn min_spawn_gap() -> usize` returning the smallest Manhattan distance between any two distinct ARENA_SPAWNS.",
        test="    assert_eq!(min_spawn_gap(), %d);\n" % min(pairs)))
    # 3. cover cells in a rectangular region
    x0, y0, x1, y1 = 1, 1, 6, 6
    cnt = sum(1 for y in range(y0, y1+1) for x in range(x0, x1+1) if 7 <= grid[y][x] <= 8)
    tasks.append(dict(
        name="cover_in_region",
        mission="Write `pub fn cover_in_region(grid: &[[u8; 9]; 9], x0: usize, y0: usize, x1: usize, y1: usize) -> usize` counting cover cells (value 7 or 8) inside the inclusive rectangle (x0,y0)-(x1,y1); grid is indexed grid[y][x].",
        test="    let g: [[u8; 9]; 9] = %s;\n    assert_eq!(cover_in_region(&g, %d, %d, %d, %d), %d);\n    assert_eq!(cover_in_region(&g, 0, 0, 8, 8), COVER_PILLAR_COUNT);\n" % (
            json.dumps(grid), x0, y0, x1, y1, cnt)))
    # 4. spawns inside a rectangle (region varies by seed)
    r = bp["seed_idx"] if isinstance(bp["seed_idx"], int) else 0
    rx0, ry0 = r % 4, (r // 4) % 4
    rx1, ry1 = rx0 + 3 + r % 3, ry0 + 3 + (r // 3) % 3
    n = sum(1 for (a, b) in sp if rx0 <= a <= rx1 and ry0 <= b <= ry1)
    tasks.append(dict(
        name="spawns_in_region",
        mission="Write `pub fn spawns_in_region(x0: usize, y0: usize, x1: usize, y1: usize) -> usize` counting ARENA_SPAWNS entries (a, b) with x0 <= a <= x1 and y0 <= b <= y1.",
        test="    assert_eq!(spawns_in_region(%d, %d, %d, %d), %d);\n    assert_eq!(spawns_in_region(0, 0, 8, 8), ARENA_SPAWNS.len());\n" % (rx0, ry0, rx1, ry1, n)))
    from ncm_tasks_v2 import extra
    return tasks + extra(bp)

def build_prompt(bp, t):
    return ("MISSION: %s\n\nNCM ARENA CONSTANTS (already defined above your code; do NOT redefine them):\n```rust\n%s```\n"
            "Do not write tests or main." % (t["mission"], bp["rust_const"]))

def extract_code(text):
    if not text: return None
    m = re.search(r"```[a-zA-Z]*\n(.*?)```", text, re.DOTALL)
    if m: return m.group(1).strip()
    return None if "```" in text else text.strip()

def verify(bp, t, code, timeout=120):
    # strip any redefinition of arena constants / stray tests
    if re.search(r"\b(const|static)\s+(ARENA_SPAWNS|ARENA_OBJECTIVES|COVER_PILLAR_COUNT)\b", code): return False, "redefined const"
    if "#[cfg(test)]" in code or "fn main" in code: return False, "has tests/main"
    src = bp["rust_const"] + "\n" + code + "\n\n#[cfg(test)]\nmod tests {\n    use super::*;\n    #[test]\n    fn arena_truth() {\n" + t["test"] + "    }\n}\n"
    d = tempfile.mkdtemp()
    try:
        open(os.path.join(d, "lib.rs"), "w").write("#![allow(dead_code)]\n" + src)
        r = subprocess.run(["rustc", "--edition", "2021", "--test", "lib.rs", "-o", "t"], cwd=d, capture_output=True, text=True, timeout=timeout)
        if r.returncode: return False, r.stderr[-300:]
        r = subprocess.run(["./t"], cwd=d, capture_output=True, text=True, timeout=30)
        return r.returncode == 0, (r.stdout + r.stderr)[-300:]
    except subprocess.TimeoutExpired:
        return False, "timeout"
    finally:
        shutil.rmtree(d, ignore_errors=True)

def log_entry(bp, t, code, path="ncm_verified.jsonl"):
    rec = {"messages": [{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": build_prompt(bp, t)},
                        {"role": "assistant", "content": "```rust\n" + code + "\n```"}]}
    with open(path, "a") as f: f.write(json.dumps(rec) + "\n")

def run(solve, seeds, out="ncm_verified.jsonl"):
    """solve(system, user) -> raw text. Plug in your Nemotron call from distill.py."""
    ncm = LiveNCMCoprocessor(); ok = tot = 0
    for s in seeds:
        bp = ncm.generate_arena_blueprint(s)
        for t in make_tasks(bp):
            tot += 1
            code = extract_code(solve(SYSTEM, build_prompt(bp, t)))
            if not code: continue
            good, msg = verify(bp, t, code)
            print(s, t["name"], "PASS" if good else "FAIL " + msg[:80])
            if good: log_entry(bp, t, code, out); ok += 1
    print("verified %d/%d" % (ok, tot))


def nemotron_solve(system, user):
    import requests
    key = os.environ["NVIDIA_API_KEY"]
    try:
        r = requests.post("https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": "Bearer " + key},
            json={"model": "nvidia/nemotron-3-ultra-550b-a55b", "temperature": 0.2, "max_tokens": 8000,
                  "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
            timeout=300)
        j = r.json()
        if "choices" not in j:
            print("API error:", str(j)[:200])
            return None
        c = j["choices"][0]
        if not c["message"].get("content"):
            print("empty content, finish_reason:", c.get("finish_reason"))
            return None
        return c["message"]["content"]
    except Exception as e:
        print("API error:", e)
        return None


if __name__ == "__main__":
    import sys
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    run(nemotron_solve, range(a, b))
