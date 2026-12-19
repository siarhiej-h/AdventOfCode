def min_instructions(barcode):
    n = len(barcode)
    if n == 0:
        return 0
    if n <= 64:
        for p in range(1, n + 1):
            valid = True
            for r in range(p):
                seen = None
                for i in range(r, n, p):
                    ch = barcode[i]
                    if ch == '?':
                        continue
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
                if not valid:
                    break
            if valid:
                return p
        return n

    masks_by_char = {}
    for i, ch in enumerate(barcode):
        if ch != '?':
            masks_by_char[ch] = masks_by_char.get(ch, 0) | (1 << i)
    masks = list(masks_by_char.values())
    if len(masks) <= 1:
        return 1

    # For each period p, fold every color's position bitset modulo p and reject on overlap.
    for p in range(1, n + 1):
        low = (1 << p) - 1
        used = 0
        valid = True
        for m in masks:
            folded = 0
            rem = m
            while rem:
                chunk = rem & low
                if used & chunk:
                    valid = False
                    break
                folded |= chunk
                rem >>= p
            if not valid:
                break
            used |= folded
        if valid:
            return p
    return n


def solve_part_one(barcodes):
    return sum(min_instructions(b) for b in barcodes)


def solve_part_two(barcodes):
    return min_instructions(''.join(barcodes))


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
            line = line.strip()
            if line:
                data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
