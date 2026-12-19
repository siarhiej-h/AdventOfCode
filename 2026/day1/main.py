from collections import Counter
from math import prod


def part_one():
    data = read_input()
    counts = Counter(data).most_common()
    assert len(counts) >= 3
    assert len(counts) == 3 or counts[2][1] > counts[3][1], 'Tie at 3rd most common ID'
    print(prod(item_id for item_id, _ in counts[:3]))


def part_two():
    data = read_input()
    counts = Counter(data).most_common()
    assert len(counts) >= 3
    assert len(counts) == 3 or counts[-3][1] < counts[-4][1], 'Tie at 3rd least common ID'
    print(prod(item_id for item_id, _ in counts[-3:]))


def read_input():
    data = []
    with open('input.txt') as f:
        for line in f.readlines():
            line = line.strip()
            if line:
                data.append(int(line))
    return data


if __name__ == '__main__':
    part_one()
    part_two()
