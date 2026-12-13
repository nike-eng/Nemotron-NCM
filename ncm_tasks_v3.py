"""Wider NCM-grounded task templates (v3): 13 engine-style problems. Expected values computed in Python
from the arena, so the verifier (rustc --test) never trusts the model. Enable with env NCM_V3=1."""
from collections import deque
from ncm_tasks_v2 import _grid, _wall, _bfs, _man

N = 9
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))

def _open_nb(grid, r, c):
    return [(r + dr, c + dc) for dr, dc in DIRS
            if 0 <= r + dr < N and 0 <= c + dc < N and not _wall(grid[r + dr][c + dc])]

def _components(grid, br=None, bc=None):
    def blocked(r, c): return _wall(grid[r][c]) or r == br or c == bc
    seen, sizes = set(), []
    for r in range(N):
        for c in range(N):
            if (r, c) in seen or blocked(r, c): continue
            seen.add((r, c)); q = deque([(r, c)]); n = 0
            while q:
                a, b = q.popleft(); n += 1
                for dr, dc in DIRS:
                    x, y = a + dr, b + dc
                    if 0 <= x < N and 0 <= y < N and (x, y) not in seen and not blocked(x, y):
                        seen.add((x, y)); q.append((x, y))
            sizes.append(n)
    return sizes

def _clear_line(grid, a, b):
    if a == b: return True
    if a[0] == b[0]:
        lo, hi = sorted((a[1], b[1]))
        return all(not _wall(grid[a[0]][c]) for c in range(lo + 1, hi))
    if a[1] == b[1]:
        lo, hi = sorted((a[0], b[0]))
        return all(not _wall(grid[r][a[1]]) for r in range(lo + 1, hi))
    return False

def _knock(grid, pos, d, force):
    r, c = pos
    for _ in range(force):
        nr, nc = r + d[0], c + d[1]
        if not (0 <= nr < N and 0 <= nc < N) or _wall(grid[nr][nc]): break
        r, c = nr, nc
    return (r, c)

def _tup(p): return "(%d, %d)" % p

def extra(bp):
    sp = [tuple(p) for p in bp["spawns"]]
    ob = [tuple(p) for p in bp["objectives"]]
    grid = _grid(bp)
    gl = "    let g: [[u8; 9]; 9] = %s;\n" % grid
    conv = ("Coordinates are (row, col) and index grid[row][col], like ARENA_SPAWNS. "
            "A cell is a wall if its value is 7 or 8; neighbours are the 4 directions (up, down, left, right); the grid is 9x9.")
    out = []

    def add(name, mission, test):
        out.append(dict(name=name, mission=mission, test=test))

    # 1. ring_count
    lines = ""
    for i in range(min(3, len(sp))):
        for rad in (2, 3):
            cnt = sum(1 for r in range(N) for c in range(N)
                      if _man((r, c), sp[i]) == rad and not _wall(grid[r][c]))
            lines += "    assert_eq!(ring_count(&g, ARENA_SPAWNS[%d], %d), %d);\n" % (i, rad, cnt)
    add("ring_count",
        "Write `pub fn ring_count(grid: &[[u8; 9]; 9], center: (usize, usize), radius: usize) -> usize` counting the in-bounds, non-wall cells whose Manhattan distance from `center` is exactly `radius`. " + conv,
        gl + lines)

    # 2. clear_line
    pairs = []
    for i in range(min(3, len(sp))):
        o = ob[i % len(ob)]
        pairs += [(sp[i], o), (sp[i], (sp[i][0], o[1])), (sp[i], (o[0], sp[i][1]))]
        walls_row = [c for c in range(N) if _wall(grid[sp[i][0]][c])]
        walls_col = [r for r in range(N) if _wall(grid[r][sp[i][1]])]
        if walls_row: pairs.append(((sp[i][0], walls_row[0]), (sp[i][0], walls_row[-1])))
        if walls_col: pairs.append(((walls_col[0], sp[i][1]), (walls_col[-1], sp[i][1])))
    lines = "".join("    assert_eq!(clear_line(&g, %s, %s), %s);\n" % (_tup(a), _tup(b), str(_clear_line(grid, a, b)).lower())
                    for a, b in pairs)
    add("clear_line",
        "Write `pub fn clear_line(grid: &[[u8; 9]; 9], a: (usize, usize), b: (usize, usize)) -> bool` that is true when `a == b`, or when `a` and `b` share a row or a column and every cell strictly between them (endpoints excluded) is not a wall; otherwise false. " + conv,
        gl + lines)

    # 3. wall_neighbors
    cells = [(0, 0), (8, 8)]
    for dr, dc in DIRS:
        have = [(r, c) for r in range(N) for c in range(N)
                if 0 <= r+dr < N and 0 <= c+dc < N and _wall(grid[r+dr][c+dc])]
        cells += have[:2]
    cells = list(dict.fromkeys(cells))
    lines = "".join("    assert_eq!(wall_neighbors(&g, %s), %d);\n" % (
        _tup(p), sum(1 for dr, dc in DIRS if 0 <= p[0]+dr < N and 0 <= p[1]+dc < N and _wall(grid[p[0]+dr][p[1]+dc])))
        for p in cells)
    add("wall_neighbors",
        "Write `pub fn wall_neighbors(grid: &[[u8; 9]; 9], cell: (usize, usize)) -> usize` returning how many of the (up to 4) in-bounds orthogonal neighbours of `cell` are walls; out-of-bounds positions are not counted. " + conv,
        gl + lines)

    # 4/5. regions after also blocking one whole row and one whole column
    si = bp["seed_idx"] if isinstance(bp["seed_idx"], int) else 0
    br, bc = (si * 2 + 3) % N, (si * 5 + 1) % N
    sizes = _components(grid, br, bc)
    blk = ("Additionally, every cell in row `blocked_row` and every cell in column `blocked_col` counts as blocked "
           "(like a wall), whatever its value.")
    add("largest_region",
        "Write `pub fn largest_region(grid: &[[u8; 9]; 9], blocked_row: usize, blocked_col: usize) -> usize` returning the size (number of cells) of the largest 4-connected group of non-blocked cells. " + blk + " " + conv,
        gl + "    assert_eq!(largest_region(&g, %d, %d), %d);\n    assert_eq!(largest_region(&g, 9, 9), %d);\n" % (br, bc, max(sizes) if sizes else 0, max(_components(grid))))
    add("region_count",
        "Write `pub fn region_count(grid: &[[u8; 9]; 9], blocked_row: usize, blocked_col: usize) -> usize` returning how many separate 4-connected groups of non-blocked cells exist. " + blk + " A blocked_row or blocked_col of 9 or more blocks nothing. " + conv,
        gl + "    assert_eq!(region_count(&g, %d, %d), %d);\n    assert_eq!(region_count(&g, 9, 9), %d);\n" % (br, bc, len(sizes), len(_components(grid))))

    # 6. spawn_centroid
    cr = sum(p[0] for p in sp) // len(sp); cc = sum(p[1] for p in sp) // len(sp)
    add("spawn_centroid",
        "Write `pub fn spawn_centroid() -> (usize, usize)` returning (sum of rows / count, sum of cols / count) over ARENA_SPAWNS, using integer (floor) division.",
        "    assert_eq!(spawn_centroid(), %s);\n" % _tup((cr, cc)))

    # 7. objective_bbox_area
    rs = [p[0] for p in ob]; cs = [p[1] for p in ob]
    add("objective_bbox_area",
        "Write `pub fn objective_bbox_area() -> usize` returning the area, (max_row - min_row + 1) * (max_col - min_col + 1), of the smallest axis-aligned rectangle containing every ARENA_OBJECTIVES entry.",
        "    assert_eq!(objective_bbox_area(), %d);\n" % ((max(rs) - min(rs) + 1) * (max(cs) - min(cs) + 1)))

    # 8. max_spawn_chebyshev
    best = max(max(abs(a[0]-b[0]), abs(a[1]-b[1])) for a in sp for b in sp)
    add("max_spawn_chebyshev",
        "Write `pub fn max_spawn_chebyshev() -> usize` returning the largest Chebyshev distance, max(|dr|, |dc|), between any two ARENA_SPAWNS entries.",
        "    assert_eq!(max_spawn_chebyshev(), %d);\n" % best)

    # 9. grid_checksum
    cs_ = sum(grid[r][c] * (r * N + c + 1) for r in range(N) for c in range(N))
    add("grid_checksum",
        "Write `pub fn grid_checksum(grid: &[[u8; 9]; 9]) -> u64` returning the sum over every cell of (cell value as u64) * ((row * 9 + col + 1) as u64). " + conv,
        gl + "    assert_eq!(grid_checksum(&g), %d);\n" % cs_)

    # 10. dead_ends
    de = sum(1 for r in range(N) for c in range(N) if not _wall(grid[r][c]) and len(_open_nb(grid, r, c)) == 1)
    add("dead_ends",
        "Write `pub fn dead_ends(grid: &[[u8; 9]; 9]) -> usize` counting non-wall cells that have exactly one non-wall orthogonal neighbour (out-of-bounds cells are not neighbours). " + conv,
        gl + "    assert_eq!(dead_ends(&g), %d);\n" % de)

    # 11. distance_sum
    lines = ""
    for i in range(min(3, len(sp))):
        tot = 0
        for r in range(N):
            for c in range(N):
                if not _wall(grid[r][c]):
                    d = _bfs(grid, sp[i], (r, c))
                    if d is not None: tot += d
        lines += "    assert_eq!(distance_sum(&g, ARENA_SPAWNS[%d]), %d);\n" % (i, tot)
    add("distance_sum",
        "Write `pub fn distance_sum(grid: &[[u8; 9]; 9], start: (usize, usize)) -> usize` returning the sum of shortest-path step counts (4-directional moves through non-wall cells) from `start` to every non-wall cell reachable from it; `start` itself contributes 0. " + conv,
        gl + lines)

    # 12. rotate_cw
    rot = [[grid[N - 1 - c][r] for c in range(N)] for r in range(N)]  # out[r][c] = grid[N-1-c][r]
    add("rotate_cw",
        "Write `pub fn rotate_cw(grid: &[[u8; 9]; 9]) -> [[u8; 9]; 9]` returning the grid rotated 90 degrees clockwise, so the old cell grid[r][c] ends up at out[c][8 - r].",
        gl + "    let want: [[u8; 9]; 9] = %s;\n    assert_eq!(rotate_cw(&g), want);\n" % rot)

    # 13. knockback
    lines = ""
    for i in range(min(3, len(sp))):
        for d in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            res = _knock(grid, sp[i], d, 5)
            lines += "    assert_eq!(knockback(&g, (%d, %d), (%d, %d), 5), (%d, %d));\n" % (sp[i][0], sp[i][1], d[0], d[1], res[0], res[1])
    add("knockback",
        "Write `pub fn knockback(grid: &[[u8; 9]; 9], pos: (i32, i32), dir: (i32, i32), force: i32) -> (i32, i32)` that pushes an entity one cell at a time, `force` times, in direction `dir` = (d_row, d_col). Before each step, if the next cell is outside the 9x9 grid or is a wall, stop there; otherwise move into it. Return the final (row, col). " + conv,
        gl + lines)
    return out
