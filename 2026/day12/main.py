from collections import deque
import heapq

NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
INF = 10**30


def parse_rooms(lines):
    blocks = []
    current = []
    for line in lines:
        if line:
            current.append(line)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)

    rooms = {}
    i = 0
    while i < len(blocks):
        header = blocks[i]
        assert len(header) == 1 and header[0].startswith('Room "') and header[0].endswith('":')
        name = header[0][len('Room "'):-len('":')]
        rec_grid = blocks[i + 1]
        mund_grid = blocks[i + 2]
        assert len(rec_grid) == len(rec_grid[0])
        assert len(mund_grid) == len(mund_grid[0])
        rooms[name] = (rec_grid, mund_grid)
        i += 3

    rec_sizes = {len(rec) for rec, _ in rooms.values()}
    mund_sizes = {len(mund) for _, mund in rooms.values()}
    assert len(rec_sizes) == 1 and len(mund_sizes) == 1
    k = next(iter(rec_sizes))
    assert k % 2 == 1, 'Expected odd recursive grid dimension for centered doorways'
    return rooms


def mundane_doorways(mund_grid):
    m = len(mund_grid)
    north = [c for c in range(m) if mund_grid[0][c] == '.']
    east = [r for r in range(m) if mund_grid[r][m - 1] == '.']
    south = [c for c in range(m) if mund_grid[m - 1][c] == '.']
    west = [r for r in range(m) if mund_grid[r][0] == '.']
    assert len(north) == 1 and len(east) == 1 and len(south) == 1 and len(west) == 1
    return (
        (0, north[0]),
        (east[0], m - 1),
        (m - 1, south[0]),
        (west[0], 0),
    )


def mundane_distances(mund_grid):
    m = len(mund_grid)
    doors = mundane_doorways(mund_grid)
    mat = [[INF] * 4 for _ in range(4)]
    for i, start in enumerate(doors):
        q = deque([(start, 0)])
        seen = {start: 0}
        while q:
            (r, c), dist = q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < m and mund_grid[nr][nc] == '.' and (nr, nc) not in seen:
                    seen[(nr, nc)] = dist + 1
                    q.append(((nr, nc), dist + 1))
        for j, target in enumerate(doors):
            if target in seen:
                mat[i][j] = seen[target]
    return mat


def step_distances(rec_grid, prev_mats):
    k = len(rec_grid)
    mid = k // 2
    outer = (
        (0, mid, NORTH),
        (mid, k - 1, EAST),
        (k - 1, mid, SOUTH),
        (mid, 0, WEST),
    )
    res = [[INF] * 4 for _ in range(4)]
    for i, src in enumerate(outer):
        dist = {src: 0}
        pq = [(0, src)]
        while pq:
            d, (r, c, port) = heapq.heappop(pq)
            if d > dist[(r, c, port)]:
                continue
            mat = prev_mats[rec_grid[r][c]]
            for next_port in range(4):
                w = mat[port][next_port]
                if w < INF and next_port != port:
                    nd = d + w
                    ns = (r, c, next_port)
                    if nd < dist.get(ns, INF):
                        dist[ns] = nd
                        heapq.heappush(pq, (nd, ns))
            if port == NORTH and r > 0:
                ns = (r - 1, c, SOUTH)
            elif port == EAST and c < k - 1:
                ns = (r, c + 1, WEST)
            elif port == SOUTH and r < k - 1:
                ns = (r + 1, c, NORTH)
            elif port == WEST and c > 0:
                ns = (r, c - 1, EAST)
            else:
                continue
            nd = d + 1
            if nd < dist.get(ns, INF):
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
        for j, dst in enumerate(outer):
            res[i][j] = dist.get(dst, INF)
    return res


def solve_part_one(rooms, root='T', expansions=8):
    door_offsets = set()
    mats = {}
    for name, (_, mund_grid) in rooms.items():
        n, e, s, w = mundane_doorways(mund_grid)
        door_offsets.add((n[1], e[0], s[1], w[0]))
        mats[name] = mundane_distances(mund_grid)
    assert len(door_offsets) == 1, f'Inconsistent doorway offsets: {door_offsets}'

    for _ in range(expansions + 1):
        mats = {name: step_distances(rec_grid, mats) for name, (rec_grid, _) in rooms.items()}

    answer = mats[root][WEST][EAST]
    assert answer < INF, f'No path across room {root!r} after {expansions} expansions'
    return answer


def part_one():
    rooms = parse_rooms(read_input())
    answer = solve_part_one(rooms)
    print(answer)


def part_two():
    pass


def read_input():
    data = []
    with open('input.txt') as f:
        for line in f.readlines():
            data.append(line.strip())
    return data


if __name__ == '__main__':
    part_one()
    part_two()
