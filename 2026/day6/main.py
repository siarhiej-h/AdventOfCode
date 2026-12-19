from collections import defaultdict, deque
from fractions import Fraction
import math

DEFAULT_ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
DEFAULT_TARGET = 2026


def parse_graph(lines):
    adj = defaultdict(set)
    for line in lines:
        node, neighbors = line.split('-', 1)
        u = int(node.strip())
        adj[u]  # ensure node exists even if isolated
        if neighbors.strip():
            for part in neighbors.split(','):
                v = int(part.strip())
                adj[u].add(v)
                adj[v].add(u)
    return adj


def bfs_distances(adj, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        next_d = dist[u] + 1
        for v in adj[u]:
            if v not in dist:
                dist[v] = next_d
                queue.append(v)
    return dist


def build_grid_coords(lines):
    adj = parse_graph(lines)
    n_nodes = len(adj)
    side = math.isqrt(n_nodes)
    assert side * side == n_nodes, f'Expected square grid, got {n_nodes} nodes'
    assert side >= 3 and side % 2 == 1, f'Expected odd side >= 3, got {side}'

    corners = [node for node, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f'Expected 4 corners, got {len(corners)}'

    c0 = corners[0]
    d0 = bfs_distances(adj, c0)
    assert len(d0) == n_nodes, 'Graph is not connected'

    adj_corners = [c for c in corners[1:] if d0[c] == side - 1]
    assert len(adj_corners) == 2, f'Expected 2 adjacent corners, got {len(adj_corners)}'

    d1 = bfs_distances(adj, adj_corners[0])
    coords = {}
    used = set()
    for node in adj:
        r2 = d0[node] - d1[node] + side - 1
        c2 = d0[node] + d1[node] - (side - 1)
        assert r2 % 2 == 0 and c2 % 2 == 0
        r, c = r2 // 2, c2 // 2
        assert 0 <= r < side and 0 <= c < side
        assert (r, c) not in used
        used.add((r, c))
        coords[node] = (r, c)

    return coords, side


def solve_part_one(lines):
    coords, side = build_grid_coords(lines)
    mid = (side - 1) // 2
    center_nodes = [node for node, (r, c) in coords.items() if r == mid and c == mid]
    assert len(center_nodes) == 1, f'Expected unique center node, got {center_nodes}'
    return center_nodes[0]


def solve_part_two(lines, anchors=None, target=DEFAULT_TARGET):
    if anchors is None:
        anchors = DEFAULT_ANCHORS
    coords, _ = build_grid_coords(lines)

    ids = list(anchors.keys())
    assert len(ids) == 3, f'Expected 3 anchors, got {len(ids)}'
    a, b, c = ids

    ra, ca = coords[a]
    rb, cb = coords[b]
    rc, cc = coords[c]
    xa, ya = anchors[a]
    xb, yb = anchors[b]
    xc, yc = anchors[c]

    dr1, dc1 = rb - ra, cb - ca
    dr2, dc2 = rc - ra, cc - ca
    dx1, dy1 = xb - xa, yb - ya
    dx2, dy2 = xc - xa, yc - ya

    det = dr1 * dc2 - dr2 * dc1
    assert det != 0, 'Anchor grid points are collinear'

    ux = Fraction(dx1 * dc2 - dx2 * dc1, det)
    vx = Fraction(dr1 * dx2 - dr2 * dx1, det)
    uy = Fraction(dy1 * dc2 - dy2 * dc1, det)
    vy = Fraction(dr1 * dy2 - dr2 * dy1, det)

    # Verify the transformation is a rigid motion (with optional reflection and uniform scale)
    assert ux * vx + uy * vy == 0, 'Basis vectors are not orthogonal'
    assert ux * ux + uy * uy == vx * vx + vy * vy, 'Basis vectors do not have equal length'

    # Sanity-check all anchors map exactly
    for node_id, (exp_x, exp_y) in anchors.items():
        rn, cn = coords[node_id]
        px = xa + (rn - ra) * ux + (cn - ca) * vx
        py = ya + (rn - ra) * uy + (cn - ca) * vy
        assert (px, py) == (exp_x, exp_y), f'Anchor mismatch for {node_id}'

    rt, ct = coords[target]
    tx = xa + (rt - ra) * ux + (ct - ca) * vx
    ty = ya + (rt - ra) * uy + (ct - ca) * vy
    assert tx.denominator == 1 and ty.denominator == 1, f'Non-integer coords: {tx},{ty}'
    return f'{tx.numerator},{ty.numerator}'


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
