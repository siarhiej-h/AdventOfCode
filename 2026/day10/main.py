import heapq
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIR_CHARS = ('D', 'U', 'R', 'L')


def parse_regions(lines):
    regions = []
    current = []
    for line in lines:
        if line:
            current.append(line)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return regions


def extract_components(grid):
    height = len(grid)
    width = len(grid[0])
    assert all(len(row) == width for row in grid)

    seen = set()
    components = []

    for sy in range(height):
        for sx in range(width):
            if grid[sy][sx] == '#' or (sy, sx) in seen:
                continue

            queue = deque([(sy, sx)])
            seen.add((sy, sx))
            cells = []
            robots = []
            shelters = []

            while queue:
                y, x = queue.popleft()
                cells.append((y, x))
                ch = grid[y][x]
                if ch == '@':
                    robots.append((y, x))
                elif ch == 'S':
                    shelters.append((y, x))
                for dy, dx in DIRS:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < height and 0 <= nx < width:
                        if grid[ny][nx] != '#' and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            queue.append((ny, nx))

            if not robots and not shelters:
                continue

            assert len(robots) == 1 and len(shelters) == 1, (
                f'Expected 1 robot and 1 shelter per component, got '
                f'{len(robots)} robots and {len(shelters)} shelters'
            )

            cell_to_id = {cell: idx for idx, cell in enumerate(cells)}
            n = len(cells)
            start = cell_to_id[robots[0]]
            goal = cell_to_id[shelters[0]]

            moves = [[0] * n for _ in range(4)]
            for idx, (y, x) in enumerate(cells):
                for d_idx, (dy, dx) in enumerate(DIRS):
                    ny, nx = y + dy, x + dx
                    nxt = cell_to_id.get((ny, nx), idx)
                    moves[d_idx][idx] = nxt

            # Reverse BFS from goal to get exact single-robot distance to shelter
            dist = [-1] * n
            dist[goal] = 0
            bfs = deque([goal])
            rev_adj = [[] for _ in range(n)]
            for idx in range(n):
                for d_idx in range(4):
                    nxt = moves[d_idx][idx]
                    if nxt != idx:
                        rev_adj[nxt].append(idx)
            while bfs:
                u = bfs.popleft()
                du = dist[u]
                for v in rev_adj[u]:
                    if dist[v] == -1:
                        dist[v] = du + 1
                        bfs.append(v)

            assert dist[start] != -1
            components.append((n, start, goal, moves, dist))

    return components


def canonical_component_key(comp):
    """Canonical BFS traversal signature for exact deduplication of identical mazes."""
    n, start, goal, moves, _ = comp
    mapping = {start: 0}
    order = [start]
    idx = 0
    sig = []
    while idx < len(order):
        u = order[idx]
        idx += 1
        row = []
        for d_idx in range(4):
            v = moves[d_idx][u]
            if v not in mapping:
                mapping[v] = len(order)
                order.append(v)
            row.append(mapping[v])
        sig.append(tuple(row))
    return (n, mapping[goal], tuple(sig))


def min_instructions_for_region(grid):
    return sum(dist[start] for _, start, _, _, dist in extract_components(grid))


def min_broadcast_for_region(grid, return_path=False):
    raw_components = extract_components(grid)

    # Deduplicate identical robot mazes: identical (start, goal, moves) components
    # stay synchronized forever under broadcast instructions.
    unique_comps = []
    seen_keys = set()
    for comp in raw_components:
        key = canonical_component_key(comp)
        if key not in seen_keys:
            seen_keys.add(key)
            unique_comps.append(comp)

    k = len(unique_comps)
    if k == 1:
        _, start, _, _, dist = unique_comps[0]
        return dist[start]

    ns = [c[0] for c in unique_comps]
    starts = tuple(c[1] for c in unique_comps)
    goals = tuple(c[2] for c in unique_comps)
    moves_list = [c[3] for c in unique_comps]
    dists_list = [c[4] for c in unique_comps]

    # Precompute pairwise shortest-path tables for admissible heuristic when k >= 3
    pair_tables = None
    if k >= 3 and max(ns) <= 200:
        pair_tables = []
        for i in range(k):
            for j in range(i + 1, k):
                ni, nj = ns[i], ns[j]
                gi, gj = goals[i], goals[j]
                mi, mj = moves_list[i], moves_list[j]

                # Build direction-specific reverse adjacency
                rev_i_d = [[[] for _ in range(ni)] for _ in range(4)]
                rev_j_d = [[[] for _ in range(nj)] for _ in range(4)]
                for d_idx in range(4):
                    mid = mi[d_idx]
                    mjd = mj[d_idx]
                    for u in range(ni):
                        rev_i_d[d_idx][mid[u]].append(u)
                    for v in range(nj):
                        rev_j_d[d_idx][mjd[v]].append(v)

                size = ni * nj
                pdist = [-1] * size
                goal_idx = gi * nj + gj
                pdist[goal_idx] = 0
                bfs = deque([goal_idx])
                while bfs:
                    cur = bfs.popleft()
                    u, v = divmod(cur, nj)
                    nd = pdist[cur] + 1
                    for d_idx in range(4):
                        pu_list = rev_i_d[d_idx][u]
                        pv_list = rev_j_d[d_idx][v]
                        if not pu_list or not pv_list:
                            continue
                        for pu in pu_list:
                            base = pu * nj
                            for pv in pv_list:
                                p_idx = base + pv
                                if pdist[p_idx] == -1:
                                    pdist[p_idx] = nd
                                    bfs.append(p_idx)
                pair_tables.append((i, j, nj, pdist))

    def heuristic(state):
        if pair_tables is not None:
            h = 0
            for i, j, nj, pdist in pair_tables:
                val = pdist[state[i] * nj + state[j]]
                if val > h:
                    h = val
            return h
        h = 0
        for i in range(k):
            d = dists_list[i][state[i]]
            if d > h:
                h = d
        return h

    start_h = heuristic(starts)
    heap = [(start_h, 0, starts)]
    best_g = {starts: 0}
    parent = {starts: None} if return_path else None

    while heap:
        f, g, state = heapq.heappop(heap)
        if state == goals:
            if return_path:
                path = []
                cur = state
                while parent[cur] is not None:
                    prev, d_idx = parent[cur]
                    path.append(DIR_CHARS[d_idx])
                    cur = prev
                return g, ''.join(reversed(path))
            return g
        if best_g.get(state, -1) != g:
            continue

        ng = g + 1
        for d_idx in range(4):
            nxt = tuple(moves_list[i][d_idx][state[i]] for i in range(k))
            if nxt == state:
                continue
            prev_g = best_g.get(nxt)
            if prev_g is None or ng < prev_g:
                best_g[nxt] = ng
                if return_path:
                    parent[nxt] = (state, d_idx)
                heapq.heappush(heap, (ng + heuristic(nxt), ng, nxt))

    raise AssertionError('No broadcast path found')


def solve_part_one(lines):
    regions = parse_regions(lines)
    product = 1
    for grid in regions:
        product *= min_instructions_for_region(grid)
    return product


def solve_part_two(lines):
    regions = parse_regions(lines)
    product = 1
    for grid in regions:
        product *= min_broadcast_for_region(grid)
    return product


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
            line = line.rstrip('\r\n')
            data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
