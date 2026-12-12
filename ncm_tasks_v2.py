"""Harder NCM-grounded task templates. Expected values computed in Python from the arena."""
from collections import deque

def _grid(bp):
    g = bp["raw_grid"]
    return [[int(v) for v in row.split()] for row in g.strip().splitlines()] if isinstance(g, str) else g

def _wall(v): return 7 <= v <= 8

def _bfs(grid, start, goal):
    if start == goal: return 0
    seen = {start}; q = deque([(start, 0)])
    while q:
        (r, c), d = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 9 and 0 <= nc < 9 and (nr, nc) not in seen and not _wall(grid[nr][nc]):
                if (nr, nc) == goal: return d + 1
                seen.add((nr, nc)); q.append(((nr, nc), d + 1))
    return None

def _reach(grid, start):
    seen = {start}; q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 9 and 0 <= nc < 9 and (nr, nc) not in seen and not _wall(grid[nr][nc]):
                seen.add((nr, nc)); q.append((nr, nc))
    return len(seen)

def _man(a, b): return abs(a[0]-b[0]) + abs(a[1]-b[1])

def extra(bp):
    sp, ob, grid = bp["spawns"], bp["objectives"], _grid(bp)
    gl = "    let g: [[u8; 9]; 9] = %s;\n" % grid
    conv = "Coordinates are (row, col) and index grid[row][col], like ARENA_SPAWNS. A cell is a wall if its value is 7 or 8; moves are 4-directional (up, down, left, right) inside the 9x9 grid."
    out = []
    lines = ""
    for i in range(len(sp)):
        for j in (i, (i + 3) % len(ob)):
            d = _bfs(grid, tuple(sp[i]), tuple(ob[j]))
            exp = "None" if d is None else "Some(%d)" % d
            lines += "    assert_eq!(shortest_path(&g, ARENA_SPAWNS[%d], ARENA_OBJECTIVES[%d]), %s);\n" % (i, j, exp)
    out.append(dict(name="shortest_path",
        mission="Write `pub fn shortest_path(grid: &[[u8; 9]; 9], start: (usize, usize), goal: (usize, usize)) -> Option<usize>` returning the minimum number of steps from start to goal, or None if unreachable (Some(0) if start == goal). " + conv,
        test=gl + lines))
    lines = "".join("    assert_eq!(reachable_cells(&g, ARENA_SPAWNS[%d]), %d);\n" % (i, _reach(grid, tuple(sp[i]))) for i in range(len(sp)))
    out.append(dict(name="reachable_cells",
        mission="Write `pub fn reachable_cells(grid: &[[u8; 9]; 9], start: (usize, usize)) -> usize` returning how many non-wall cells can be reached from start, counting start itself. " + conv,
        test=gl + lines))
    h = 0xcbf29ce484222325
    for (a, b) in list(sp) + list(ob):
        for byte in (a, b):
            h ^= byte; h = (h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    out.append(dict(name="arena_fingerprint",
        mission="Write `pub fn arena_fingerprint() -> u64`: the 64-bit FNV-1a hash (offset basis 0xcbf29ce484222325, prime 0x100000001b3, wrapping multiply, per byte: xor then multiply) over the bytes [row as u8, col as u8] of every ARENA_SPAWNS entry in order, followed by every ARENA_OBJECTIVES entry in order.",
        test="    assert_eq!(arena_fingerprint(), 0x%016xu64);\n" % h))
    n = len(sp)
    INF = 10**9
    dp = {0: 0}
    for i in range(n):
        nd = {}
        for mask, cost in dp.items():
            for j in range(n):
                if not mask >> j & 1:
                    c = cost + _man(sp[i], ob[j]); m = mask | 1 << j
                    if c < nd.get(m, INF): nd[m] = c
        dp = nd
    out.append(dict(name="min_assignment_cost",
        mission="Write `pub fn min_assignment_cost() -> usize`: assign each ARENA_SPAWNS entry to a distinct ARENA_OBJECTIVES entry (one-to-one) and return the minimum possible total Manhattan distance.",
        test="    assert_eq!(min_assignment_cost(), %d);\n" % dp[(1 << n) - 1]))
    return out
