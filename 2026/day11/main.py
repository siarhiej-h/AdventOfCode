import re

INSTR_RE = re.compile(
    r'^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))'
    r'(?: if acc ([<>]) (-?\d+))?$'
)


def parse_instructions(lines):
    instructions = []
    for line in lines:
        match = INSTR_RE.match(line)
        if not match:
            raise ValueError(f'Unexpected instruction: {line!r}')
        if match.group(2) is not None:
            op = 'add'
            value = int(match.group(2))
        else:
            op = 'sub_from'
            value = int(match.group(4))
        cond_op = match.group(5)
        cond_val = int(match.group(6)) if match.group(6) is not None else None
        instructions.append((op, value, cond_op, cond_val))
    return instructions


def run_program(instructions, acc=2026):
    for op, value, cond_op, cond_val in instructions:
        if cond_op == '<' and not (acc < cond_val):
            continue
        if cond_op == '>' and not (acc > cond_val):
            continue
        if op == 'add':
            acc = acc + value
        else:
            acc = value - acc
    return acc


def invert_interval(interval, op, value):
    lo, hi = interval
    if op == 'add':
        new_lo = None if lo is None else lo - value
        new_hi = None if hi is None else hi - value
    else:
        new_lo = None if hi is None else value - hi
        new_hi = None if lo is None else value - lo
    return (new_lo, new_hi)


def intersect_interval(a, b):
    a_lo, a_hi = a
    b_lo, b_hi = b
    if a_lo is None:
        lo = b_lo
    elif b_lo is None:
        lo = a_lo
    else:
        lo = max(a_lo, b_lo)

    if a_hi is None:
        hi = b_hi
    elif b_hi is None:
        hi = a_hi
    else:
        hi = min(a_hi, b_hi)

    if lo is not None and hi is not None and lo > hi:
        return None
    return (lo, hi)


def merge_intervals(intervals):
    if not intervals:
        return []
    # Sort by lo with None (-inf) first.
    intervals.sort(key=lambda iv: (iv[0] is not None, iv[0] if iv[0] is not None else 0))
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if prev_hi is None or lo is None or lo <= prev_hi + 1:
            if prev_hi is None or hi is None:
                merged[-1] = (prev_lo, None)
            else:
                merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def preimage_intervals(instructions, target=2026):
    intervals = [(target, target)]
    for op, value, cond_op, cond_val in reversed(instructions):
        next_intervals = []
        if cond_op is None:
            for iv in intervals:
                next_intervals.append(invert_interval(iv, op, value))
        else:
            if cond_op == '<':
                then_bound = (None, cond_val - 1)
                else_bound = (cond_val, None)
            else:
                then_bound = (cond_val + 1, None)
                else_bound = (None, cond_val)

            for iv in intervals:
                then_iv = intersect_interval(invert_interval(iv, op, value), then_bound)
                if then_iv is not None:
                    next_intervals.append(then_iv)
                else_iv = intersect_interval(iv, else_bound)
                if else_iv is not None:
                    next_intervals.append(else_iv)

        intervals = merge_intervals(next_intervals)
    return intervals


def solve_part_one(lines, item=2026):
    instructions = parse_instructions(lines)
    return run_program(instructions, item)


def solve_part_two(lines, target=2026):
    instructions = parse_instructions(lines)
    intervals = preimage_intervals(instructions, target)
    total = 0
    for lo, hi in intervals:
        if lo is None or hi is None:
            raise ValueError('Infinite number of matching location IDs')
        total += hi - lo + 1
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
        for line in f.readlines():
            line = line.strip()
            if line:
                data.append(line)
    return data


if __name__ == '__main__':
    part_one()
    part_two()
