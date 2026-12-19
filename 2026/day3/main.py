def parse_rows(grid):
    rows = []
    max_width = 0
    for line in grid:
        if len(line) > max_width:
            max_width = len(line)
        mask = 0
        for c, ch in enumerate(line):
            if ch == '#':
                mask |= 1 << c
        rows.append(mask)
    return rows, max_width


def solve_part_one(grid):
    rows, max_width = parse_rows(grid)
    height = len(rows)
    total = 0
    for r1 in range(height):
        row1 = rows[r1]
        if not row1:
            continue
        limit = min(height, r1 + max_width)
        for r2 in range(r1 + 1, limit):
            common = row1 & rows[r2]
            if common:
                s = r2 - r1
                total += (common & (common >> s)).bit_count()
    return total


def solve_part_two(grid):
    rows, _ = parse_rows(grid)
    height = len(rows)
    points = [
        (r, c)
        for r, line in enumerate(grid)
        for c, ch in enumerate(line)
        if ch == '#'
    ]
    n = len(points)
    total = 0
    for i in range(n):
        r1, c1 = points[i]
        for j in range(i + 1, n):
            r2, c2 = points[j]
            dc = c2 - c1
            if dc <= 0:
                continue
            r_c = r2 + dc
            if r_c >= height:
                continue
            dr = r2 - r1
            c_d = c1 - dr
            if c_d < 0:
                continue
            r_d = r1 + dc
            if ((rows[r_d] >> c_d) & 1) and ((rows[r_c] >> (c2 - dr)) & 1):
                total += 1
    return total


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
        for line in f:
            line = line.rstrip('\r\n')
            if line:
                data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
