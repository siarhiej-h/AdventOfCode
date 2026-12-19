from collections import deque

# Direction bitmasks
N, S, W, E = 1, 2, 4, 8
ALL_DIRS = N | S | W | E

DIRS = (
    (N, -1, 0, S),
    (S, 1, 0, N),
    (W, 0, -1, E),
    (E, 0, 1, W),
)

SHAPE_TO_MASK = {
    '|': N | S,
    '-': W | E,
    'F': S | E,
    '7': S | W,
    'L': N | E,
    'J': N | W,
}

MASK_TO_SHAPE = {mask: ch for ch, mask in SHAPE_TO_MASK.items()}

BASE_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}


def propagate_traces(grid):
    rows = len(grid)
    cols = len(grid[0])

    req = [[0] * cols for _ in range(rows)]
    forb = [[0] * cols for _ in range(rows)]
    in_queue = [[False] * cols for _ in range(rows)]
    queue = deque()

    def enqueue(r, c):
        if not in_queue[r][c]:
            in_queue[r][c] = True
            queue.append((r, c))

    for r in range(rows):
        row = grid[r]
        for c in range(cols):
            ch = row[c]
            if ch == '#':
                continue
            if ch in SHAPE_TO_MASK:
                mask = SHAPE_TO_MASK[ch]
                req[r][c] = mask
                forb[r][c] = ALL_DIRS ^ mask
            else:
                assert ch == '.', f'Unexpected tile {ch!r} at ({r}, {c})'
                f_mask = 0
                for d, dr, dc, _ in DIRS:
                    nr, nc = r + dr, c + dc
                    if nr < 0 or nr >= rows or nc < 0 or nc >= cols or grid[nr][nc] == '#':
                        f_mask |= d
                forb[r][c] = f_mask
            enqueue(r, c)

    while queue:
        r, c = queue.popleft()
        in_queue[r][c] = False

        rv = req[r][c]
        fv = forb[r][c]
        assert (rv & fv) == 0, f'Contradiction at ({r}, {c})'

        # Degree-2 constraint on this tile
        if rv.bit_count() == 2:
            new_fv = ALL_DIRS ^ rv
            if new_fv != fv:
                fv = new_fv
                forb[r][c] = fv
        elif fv.bit_count() == 2:
            new_rv = ALL_DIRS ^ fv
            if new_rv != rv:
                rv = new_rv
                req[r][c] = rv

        # Propagate required and forbidden edges to adjacent traces
        for d, dr, dc, opp in DIRS:
            nr, nc = r + dr, c + dc
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols or grid[nr][nc] == '#':
                continue
            changed = False
            if (rv & d) and not (req[nr][nc] & opp):
                req[nr][nc] |= opp
                changed = True
            if (fv & d) and not (forb[nr][nc] & opp):
                forb[nr][nc] |= opp
                changed = True
            if changed:
                enqueue(nr, nc)

    return req, forb


def propagate_single_loop(grid):
    rows = len(grid)
    cols = len(grid[0])
    total = sum(ch != '#' for row in grid for ch in row)
    req, forb = propagate_traces(grid)

    # Track endpoints and lengths of open paths formed by required edges.
    end = {}
    plen = {}
    visited = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '#' or (r, c) in visited:
                continue
            deg = req[r][c].bit_count()
            if deg == 2:
                continue
            if deg == 0:
                end[(r, c)] = (r, c)
                plen[(r, c)] = 1
                visited.add((r, c))
            else:
                cur = (r, c)
                prev = None
                length = 1
                while True:
                    visited.add(cur)
                    cr, cc = cur
                    nxt = None
                    for d, dr, dc, _ in DIRS:
                        if req[cr][cc] & d:
                            cand = (cr + dr, cc + dc)
                            if cand != prev:
                                nxt = cand
                                break
                    if nxt is None:
                        break
                    prev, cur = cur, nxt
                    length += 1
                a, b = (r, c), cur
                end[a] = b
                end[b] = a
                plen[a] = length
                plen[b] = length

    queue = deque()
    in_queue = set()

    def enqueue(r, c):
        if (r, c) not in in_queue:
            in_queue.add((r, c))
            queue.append((r, c))

    def forbid_closing(a, b):
        # Forbid adding the edge directly connecting the two ends of an open
        # path shorter than the full board (skipping single-edge paths).
        if a == b or plen[a] <= 2 or plen[a] == total:
            return
        dr = b[0] - a[0]
        dc = b[1] - a[1]
        if abs(dr) + abs(dc) == 1:
            for d, ddr, ddc, opp in DIRS:
                if ddr == dr and ddc == dc:
                    if not (forb[a[0]][a[1]] & d):
                        assert not (req[a[0]][a[1]] & d), f'Premature cycle at {a}--{b}'
                        forb[a[0]][a[1]] |= d
                        forb[b[0]][b[1]] |= opp
                        enqueue(a[0], a[1])
                        enqueue(b[0], b[1])
                    break

    for a, b in list(end.items()):
        if a < b:
            forbid_closing(a, b)

    def add_req(r, c, d, nr, nc, opp):
        if req[r][c] & d:
            return
        assert not (forb[r][c] & d), f'Contradiction requiring edge ({r},{c})->({nr},{nc})'
        u, v = (r, c), (nr, nc)
        eu, ev = end[u], end[v]
        if eu == v:
            assert plen[u] == total, f'Premature cycle closing at {u}--{v} (len={plen[u]})'
            req[r][c] |= d
            req[nr][nc] |= opp
            del end[u], end[v], plen[u], plen[v]
        else:
            new_len = plen[u] + plen[v]
            req[r][c] |= d
            req[nr][nc] |= opp
            if u != eu:
                del end[u], plen[u]
            if v != ev:
                del end[v], plen[v]
            end[eu] = ev
            end[ev] = eu
            plen[eu] = new_len
            plen[ev] = new_len
            forbid_closing(eu, ev)
        enqueue(r, c)
        enqueue(nr, nc)

    def add_forb(r, c, d, nr, nc, opp):
        if forb[r][c] & d:
            return
        assert not (req[r][c] & d), f'Contradiction forbidding edge ({r},{c})->({nr},{nc})'
        forb[r][c] |= d
        forb[nr][nc] |= opp
        enqueue(r, c)
        enqueue(nr, nc)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != '#':
                enqueue(r, c)

    while queue:
        r, c = queue.popleft()
        in_queue.remove((r, c))

        rv = req[r][c]
        fv = forb[r][c]
        assert (rv & fv) == 0, f'Contradiction at ({r}, {c})'

        if rv.bit_count() == 2 and fv.bit_count() < 2:
            rem = ALL_DIRS ^ rv ^ fv
            for d, dr, dc, opp in DIRS:
                if rem & d:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != '#':
                        add_forb(r, c, d, nr, nc, opp)
                    else:
                        forb[r][c] |= d
        elif fv.bit_count() == 2 and rv.bit_count() < 2:
            rem = ALL_DIRS ^ rv ^ fv
            for d, dr, dc, opp in DIRS:
                if rem & d:
                    nr, nc = r + dr, c + dc
                    assert 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != '#'
                    add_req(r, c, d, nr, nc, opp)

    verify_single_loop(grid, req, total)
    return req


def verify_single_loop(grid, req, total):
    rows = len(grid)
    cols = len(grid[0])
    start = None
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == '#':
                continue
            rv = req[r][c]
            assert rv.bit_count() == 2, f'Unresolved tile at ({r}, {c})'
            if ch in SHAPE_TO_MASK:
                assert rv == SHAPE_TO_MASK[ch], f'Original tile modified at ({r}, {c})'
            for d, dr, dc, opp in DIRS:
                if rv & d:
                    nr, nc = r + dr, c + dc
                    assert 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != '#'
                    assert req[nr][nc] & opp, f'Asymmetric edge at ({r},{c})->({nr},{nc})'
            if start is None:
                start = (r, c)

    # Walk the single closed loop and confirm it visits every non-'#' tile.
    cur = start
    prev = None
    steps = 0
    while True:
        steps += 1
        cr, cc = cur
        nxt = None
        for d, dr, dc, _ in DIRS:
            if req[cr][cc] & d:
                cand = (cr + dr, cc + dc)
                if cand != prev:
                    nxt = cand
                    break
        assert nxt is not None
        if nxt == start:
            break
        prev, cur = cur, nxt
    assert steps == total, f'Loop covers {steps} tiles, expected {total}'


def score_traces(grid, req):
    rows = len(grid)
    cols = len(grid[0])
    total = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '#':
                continue
            rv = req[r][c]
            if rv.bit_count() == 2:
                ch = MASK_TO_SHAPE[rv]
                total += BASE_TIME[ch] * (1 + r + 1000 * c)
    return total


def solve_part_one(grid):
    req, _ = propagate_traces(grid)
    return score_traces(grid, req)


def solve_part_two(grid):
    req = propagate_single_loop(grid)
    return score_traces(grid, req)


def part_one():
    data = read_input()
    answer = solve_part_one(data)
    print(answer)


def part_two():
    data = read_input()
    answer = solve_part_two(data)
    print(answer)


def read_input():
    data = []
    with open('input.txt') as f:
        for line in f.readlines():
            line = line.strip()
            if line:
                data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
