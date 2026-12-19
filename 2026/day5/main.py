import re

BUTTON_RE = re.compile(r'\[([^\]]+)\]')


def parse_buttons(lines):
    buttons = []
    for line in lines:
        for label in BUTTON_RE.findall(line):
            buttons.append(parse_button(label.strip()))
    return buttons


def parse_button(label):
    if label == 'oct':
        return ('oct', None, None)
    if label == 'bksp':
        return ('bksp', None, None)
    if label.startswith('*'):
        return ('mul', int(label[1:]), None)
    if label.startswith('/'):
        divisor = int(label[1:])
        assert divisor != 0, 'division by zero button'
        return ('div', divisor, None)
    if '->' in label:
        src, dst = label.split('->', 1)
        return ('replace', src, dst)
    if label.isdigit():
        return ('append', label, None)
    raise ValueError(f'Unknown button: [{label}]')


def apply_button(val, button):
    op, a, b = button
    if op == 'append':
        return int(a) if val == 0 else int(f'{val}{a}')
    if op == 'mul':
        return val * a
    if op == 'div':
        return val // a
    if op == 'replace':
        return int(str(val).replace(a, b))
    if op == 'oct':
        return int(format(val, 'o'))
    if op == 'bksp':
        return val // 10
    raise ValueError(f'Unknown op: {op}')


def solve(lines, max_presses=None, max_val=None):
    buttons = parse_buttons(lines)
    reachable = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_frontier = set()
        for val in frontier:
            for button in buttons:
                new_val = apply_button(val, button)
                if max_val is not None and new_val > max_val:
                    continue
                if new_val not in reachable:
                    reachable.add(new_val)
                    next_frontier.add(new_val)
        frontier = next_frontier
        presses += 1
    return sum(reachable)


def solve_part_one(lines, max_presses=3):
    return solve(lines, max_presses=max_presses, max_val=None)


def solve_part_two(lines, max_val=9999):
    return solve(lines, max_presses=None, max_val=max_val)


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
