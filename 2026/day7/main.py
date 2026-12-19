def part_one():
    data = read_input()


def part_two():
    data = read_input()


def read_input():
    data = []
    with open('input.txt') as f:
        for line in f.readlines():
            line = line.strip()
            data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
