COLORS = 'roygbv'
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}


def solve_part_one(program):
    cycle = len(COLORS)
    pos = COLOR_INDEX['r']
    total = 0
    for ch in program:
        target = COLOR_INDEX[ch]
        step = (target - pos) % cycle or cycle
        total += step
        pos = target
    return total


def solve_part_two(program):
    cycle = len(COLORS)
    counts = [0] * cycle
    for ch in program:
        counts[COLOR_INDEX[ch]] += 1

    pos = COLOR_INDEX['r']
    total = 0
    remaining = len(program)
    while remaining > 0:
        # Check colors in strictly decreasing order of forward distance: cycle, cycle-1, ..., 1
        for offset in range(cycle):
            target = (pos - offset) % cycle
            if counts[target]:
                step = cycle - offset
                c = counts[target]
                total += step + (c - 1) * cycle
                counts[target] = 0
                remaining -= c
                pos = target
                break
    return total


def part_one():
    data = read_input()
    answer = solve_part_one(''.join(data))
    print(answer)


def part_two():
    data = read_input()
    answer = solve_part_two(''.join(data))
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
