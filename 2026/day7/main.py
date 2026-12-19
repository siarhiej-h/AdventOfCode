from collections import defaultdict, deque
from fractions import Fraction


def parse_instructions(lines):
    rules = defaultdict(list)
    for line in lines:
        parts = line.split()
        name = parts[0]
        if parts[2] == 'at':
            x_str, y_str = parts[3].split(',')
            rules[name].append(('at', int(x_str), int(y_str)))
        elif parts[2] == 'between':
            rules[name].append(('between', parts[3], parts[5]))
        elif len(parts) == 5 and parts[3] == 'from':
            dx_str, dy_str = parts[2].split(',')
            rules[name].append(('offset', int(dx_str), int(dy_str), parts[4]))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return rules


def rule_to_equation(name, rule):
    """Convert a rule into (coeffs_dict, rhs_x, rhs_y) for linear system."""
    kind = rule[0]
    if kind == 'at':
        _, x, y = rule
        return ({name: Fraction(1)}, Fraction(x), Fraction(y))
    if kind == 'offset':
        _, dx, dy, src = rule
        coeffs = defaultdict(Fraction)
        coeffs[name] += 1
        coeffs[src] -= 1
        return ({k: v for k, v in coeffs.items() if v != 0}, Fraction(dx), Fraction(dy))
    if kind == 'between':
        _, a, b = rule
        coeffs = defaultdict(Fraction)
        coeffs[name] += 2
        coeffs[a] -= 1
        coeffs[b] -= 1
        return ({k: v for k, v in coeffs.items() if v != 0}, Fraction(0), Fraction(0))
    raise ValueError(f"Unknown rule kind: {kind}")


def build_equations(rules):
    return [
        rule_to_equation(name, rule)
        for name, node_rules in rules.items()
        for rule in node_rules
    ]


def propagate_equations(equations):
    """Iteratively solve any linear equation with a single unknown variable."""
    resolved = {}
    eq_state = []
    var_to_eqs = defaultdict(list)
    queue = deque()

    def assign(var, x, y):
        if var in resolved:
            rx, ry = resolved[var]
            assert rx == x and ry == y, (
                f"Conflicting coordinates for {var}: {(rx, ry)} vs {(x, y)}"
            )
            return
        resolved[var] = (x, y)
        queue.append(var)

    for eq_idx, (coeffs, rhs_x, rhs_y) in enumerate(equations):
        if not coeffs:
            assert rhs_x == 0 and rhs_y == 0, f"Inconsistent empty equation: {rhs_x}, {rhs_y}"
            eq_state.append(None)
            continue
        state = [dict(coeffs), rhs_x, rhs_y]
        eq_state.append(state)
        if len(state[0]) == 1:
            var, c = next(iter(state[0].items()))
            assign(var, rhs_x / c, rhs_y / c)
        else:
            for var in state[0]:
                var_to_eqs[var].append(eq_idx)

    while queue:
        var = queue.popleft()
        vx, vy = resolved[var]
        for eq_idx in var_to_eqs[var]:
            state = eq_state[eq_idx]
            if state is None:
                continue
            coeffs, rhs_x, rhs_y = state
            if var not in coeffs:
                continue
            c = coeffs.pop(var)
            rhs_x -= c * vx
            rhs_y -= c * vy
            state[1] = rhs_x
            state[2] = rhs_y

            if not coeffs:
                assert rhs_x == 0 and rhs_y == 0, (
                    f"Inconsistent equation after substituting {var}: {rhs_x}, {rhs_y}"
                )
                eq_state[eq_idx] = None
            elif len(coeffs) == 1:
                u_var, u_c = next(iter(coeffs.items()))
                assign(u_var, rhs_x / u_c, rhs_y / u_c)
                eq_state[eq_idx] = None

    remaining = [
        (state[0], state[1], state[2])
        for state in eq_state
        if state is not None
    ]
    return resolved, remaining


def solve_target_sparse_rref(equations, target):
    """Find the unique solution for target using sparse Gaussian elimination over Fraction."""
    # Restrict to the connected component of equations containing target.
    var_to_eqs = defaultdict(list)
    for idx, (coeffs, _, _) in enumerate(equations):
        for var in coeffs:
            var_to_eqs[var].append(idx)

    if target not in var_to_eqs:
        raise KeyError(f"Target variable not found in remaining equations: {target}")

    visited_vars = {target}
    visited_eqs = set()
    queue = deque([target])
    while queue:
        var = queue.popleft()
        for eq_idx in var_to_eqs[var]:
            if eq_idx in visited_eqs:
                continue
            visited_eqs.add(eq_idx)
            for other in equations[eq_idx][0]:
                if other not in visited_vars:
                    visited_vars.add(other)
                    queue.append(other)

    # Order variables so target is last (eliminated last for back-substitution).
    component_eqs = [equations[i] for i in visited_eqs]
    pivots = {}  # var -> (row_dict, rhs_x, rhs_y)
    col_rows = defaultdict(set)

    # Build sparse row-echelon form while tracking which rows contain each variable.
    for coeffs, rhs_x, rhs_y in component_eqs:
        row = dict(coeffs)
        rx, ry = rhs_x, rhs_y

        # Reduce against existing pivots.
        while row:
            # Prefer eliminating non-target variables first.
            pivot_var = None
            for var in row:
                if var in pivots:
                    pivot_var = var
                    break
            if pivot_var is None:
                break
            p_row, p_x, p_y = pivots[pivot_var]
            factor = row[pivot_var]
            for var, val in p_row.items():
                new_val = row.get(var, Fraction(0)) - factor * val
                if new_val == 0:
                    row.pop(var, None)
                else:
                    row[var] = new_val
            rx -= factor * p_x
            ry -= factor * p_y

        if not row:
            assert rx == 0 and ry == 0, f"Inconsistent linear system: 0 = ({rx}, {ry})"
            continue

        # Choose a new pivot variable (prefer anything other than target).
        non_target = [v for v in row if v != target]
        pivot_var = non_target[0] if non_target else target
        inv = Fraction(1, 1) / row[pivot_var]
        row = {v: val * inv for v, val in row.items()}
        rx *= inv
        ry *= inv

        # Back-eliminate pivot_var from all existing pivot rows that contain it.
        for existing_var in list(col_rows[pivot_var]):
            e_row, e_x, e_y = pivots[existing_var]
            factor = e_row.get(pivot_var)
            if factor is None:
                continue
            for var, val in row.items():
                new_val = e_row.get(var, Fraction(0)) - factor * val
                if new_val == 0:
                    e_row.pop(var, None)
                    col_rows[var].discard(existing_var)
                else:
                    e_row[var] = new_val
                    col_rows[var].add(existing_var)
            pivots[existing_var] = (e_row, e_x - factor * rx, e_y - factor * ry)

        pivots[pivot_var] = (row, rx, ry)
        for var in row:
            col_rows[var].add(pivot_var)

    if target not in pivots:
        raise ValueError(f"Target variable {target} is not determined by the system")
    t_row, t_x, t_y = pivots[target]
    if set(t_row.keys()) != {target}:
        raise ValueError(f"Target variable {target} is underdetermined: {t_row}")
    return (t_x, t_y)


def resolve_target(rules, target):
    equations = build_equations(rules)
    resolved, remaining = propagate_equations(equations)
    if target in resolved:
        return resolved[target]
    return solve_target_sparse_rref(remaining, target)


def format_point(point):
    x, y = point
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinates: {x}, {y}"
    return f"{int(x)},{int(y)}"


def solve_part_one(lines, target='SHOVEL'):
    rules = parse_instructions(lines)
    return format_point(resolve_target(rules, target))


def solve_part_two(lines, target='X'):
    rules = parse_instructions(lines)
    return format_point(resolve_target(rules, target))


def part_one():
    data = read_input()
    print(solve_part_one(data))


def part_two():
    data = read_input()
    print(solve_part_two(data))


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
