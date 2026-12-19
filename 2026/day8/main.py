from math import isqrt

PART_TWO_OFFSET = 100_000_000_000_000


def parse_input(lines):
    params = {}
    for line in lines:
        key, value = line.split(':', 1)
        params[key.strip().lower()] = value.strip()
    seed = params['seed']
    start = int(params['password start'])
    length = int(params['password length'])
    return seed, start, length


def solve_part_one(seed, start, length):
    target_len = start - 1 + length
    s = bytearray(seed, 'ascii')
    n = 1
    while len(s) < target_len:
        segment = s[n - 1 : 2 * n - 1]
        assert len(segment) == n, f'string too short at step {n}'
        s.extend(reversed(segment))
        n += 1
    return s[start - 1 : target_len].decode('ascii')


def char_at(seed, index):
    seed_len = len(seed)
    i = index
    while i >= seed_len:
        d = i - seed_len
        n = (isqrt(8 * d + 1) + 1) // 2
        s_prev = seed_len + (n - 1) * n // 2
        assert s_prev <= i < s_prev + n
        k = i - s_prev
        i = (2 * n - 2) - k
    return seed[i]


def solve_part_two(seed, start, length, offset=PART_TWO_OFFSET):
    base = start + offset - 1
    return ''.join(char_at(seed, base + j) for j in range(length))


def part_one():
    seed, start, length = parse_input(read_input())
    answer = solve_part_one(seed, start, length)
    print(answer)


def part_two():
    seed, start, length = parse_input(read_input())
    answer = solve_part_two(seed, start, length)
    print(answer)


def read_input():
    data = []
    with open('input.txt') as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
