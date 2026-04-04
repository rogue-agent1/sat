#!/usr/bin/env python3
"""sat - SAT solver (DPLL algorithm with unit propagation and pure literal elimination)."""

import sys, copy

def parse_dimacs(text):
    clauses = []; num_vars = 0
    for line in text.strip().split('\n'):
        line = line.strip()
        if line.startswith('c'): continue
        if line.startswith('p'):
            parts = line.split()
            num_vars = int(parts[2])
            continue
        lits = [int(x) for x in line.split() if x != '0']
        if lits: clauses.append(lits)
    return clauses, num_vars

def unit_propagate(clauses, assignment):
    changed = True
    while changed:
        changed = False
        for clause in clauses:
            unassigned = []; satisfied = False
            for lit in clause:
                var = abs(lit)
                if var in assignment:
                    if (lit > 0) == assignment[var]:
                        satisfied = True; break
                else:
                    unassigned.append(lit)
            if satisfied: continue
            if len(unassigned) == 0: return None  # conflict
            if len(unassigned) == 1:
                lit = unassigned[0]
                assignment[abs(lit)] = lit > 0
                changed = True
    return assignment

def pure_literal_eliminate(clauses, assignment):
    lits = set()
    for clause in clauses:
        for lit in clause:
            if abs(lit) not in assignment:
                lits.add(lit)
    for lit in list(lits):
        if -lit not in lits:
            assignment[abs(lit)] = lit > 0
    return assignment

def is_satisfied(clauses, assignment):
    for clause in clauses:
        satisfied = False
        for lit in clause:
            var = abs(lit)
            if var in assignment and (lit > 0) == assignment[var]:
                satisfied = True; break
        if not satisfied: return False
    return True

def has_conflict(clauses, assignment):
    for clause in clauses:
        all_false = True
        for lit in clause:
            var = abs(lit)
            if var not in assignment:
                all_false = False; break
            if (lit > 0) == assignment[var]:
                all_false = False; break
        if all_false: return True
    return False

def dpll(clauses, num_vars, assignment=None):
    if assignment is None: assignment = {}
    assignment = dict(assignment)
    result = unit_propagate(clauses, assignment)
    if result is None: return None
    assignment = result
    pure_literal_eliminate(clauses, assignment)
    if is_satisfied(clauses, assignment): return assignment
    if has_conflict(clauses, assignment): return None
    # pick unassigned variable
    for v in range(1, num_vars + 1):
        if v not in assignment:
            for val in (True, False):
                new_a = dict(assignment)
                new_a[v] = val
                result = dpll(clauses, num_vars, new_a)
                if result is not None: return result
            return None
    return None

def cmd_solve(args):
    if args and args[0] != '-':
        with open(args[0]) as f: text = f.read()
    else:
        text = sys.stdin.read()
    clauses, num_vars = parse_dimacs(text)
    print(f"Variables: {num_vars}, Clauses: {len(clauses)}")
    result = dpll(clauses, num_vars)
    if result:
        print("SATISFIABLE")
        vals = [f"{'+' if result.get(v, False) else '-'}{v}" for v in range(1, num_vars+1)]
        print(f"  {' '.join(vals)}")
    else:
        print("UNSATISFIABLE")

def cmd_demo(args):
    examples = {
        'simple': ("Simple 3-SAT", "p cnf 3 3\n1 2 3\n-1 2\n-2 3"),
        'unsat': ("Unsatisfiable", "p cnf 2 4\n1 2\n-1 2\n1 -2\n-1 -2"),
        'pigeonhole': ("Pigeonhole (3 pigeons, 2 holes)",
            "p cnf 6 9\n1 2\n3 4\n5 6\n-1 -3\n-1 -5\n-3 -5\n-2 -4\n-2 -6\n-4 -6"),
    }
    name = args[0] if args else 'simple'
    if name not in examples:
        print(f"Available: {', '.join(examples.keys())}"); return
    desc, dimacs = examples[name]
    print(f"=== {desc} ===")
    clauses, num_vars = parse_dimacs(dimacs)
    print(f"Variables: {num_vars}, Clauses: {len(clauses)}")
    for i, c in enumerate(clauses):
        lits = ' ∨ '.join(f"{'¬' if l<0 else ''}x{abs(l)}" for l in c)
        print(f"  C{i}: ({lits})")
    result = dpll(clauses, num_vars)
    if result:
        print(f"\nSATISFIABLE: {', '.join(f'x{v}={result.get(v,False)}' for v in range(1,num_vars+1))}")
    else:
        print("\nUNSATISFIABLE")

def cmd_random(args):
    """Generate and solve random 3-SAT instance."""
    import random
    num_vars = int(args[0]) if args else 20
    ratio = float(args[1]) if len(args) > 1 else 4.2  # phase transition
    num_clauses = int(num_vars * ratio)
    clauses = []
    for _ in range(num_clauses):
        clause = []
        vars_picked = random.sample(range(1, num_vars+1), 3)
        for v in vars_picked:
            clause.append(v if random.random() > 0.5 else -v)
        clauses.append(clause)
    print(f"Random 3-SAT: {num_vars} vars, {num_clauses} clauses (ratio {ratio})")
    result = dpll(clauses, num_vars)
    print(f"Result: {'SAT' if result else 'UNSAT'}")

CMDS = {
    'solve': (cmd_solve, '[FILE] — solve DIMACS CNF'),
    'demo': (cmd_demo, '[simple|unsat|pigeonhole] — demo problems'),
    'random': (cmd_random, '[VARS] [RATIO] — random 3-SAT'),
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print("Usage: sat <command> [args...]")
        for n, (_, d) in sorted(CMDS.items()):
            print(f"  {n:8s} {d}")
        sys.exit(0)
    cmd = sys.argv[1]
    if cmd not in CMDS: print(f"Unknown: {cmd}", file=sys.stderr); sys.exit(1)
    CMDS[cmd][0](sys.argv[2:])

if __name__ == '__main__':
    main()
