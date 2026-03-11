#!/usr/bin/env python3
"""DPLL SAT solver. Input: DIMACS CNF format."""
import sys
def parse_dimacs(lines):
    clauses=[]
    for l in lines:
        l=l.strip()
        if not l or l[0] in 'cp': continue
        lits=[int(x) for x in l.split() if x!='0']
        if lits: clauses.append(lits)
    return clauses
def dpll(clauses,assign={}):
    # Unit propagation
    changed=True
    while changed:
        changed=False
        for c in clauses:
            unset=[l for l in c if abs(l) not in assign]
            sat=any((l>0)==assign.get(abs(l),None) for l in c if abs(l) in assign)
            if sat: continue
            if not unset:
                if not sat: return None
            elif len(unset)==1:
                l=unset[0]; assign[abs(l)]=l>0; changed=True
    # Check
    for c in clauses:
        if all(abs(l) in assign and (l>0)!=assign[abs(l)] for l in c): return None
    if all(any((l>0)==assign.get(abs(l)) for l in c) for c in clauses): return assign
    # Branch
    unassigned=set()
    for c in clauses:
        for l in c:
            if abs(l) not in assign: unassigned.add(abs(l))
    if not unassigned: return assign
    v=next(iter(unassigned))
    for val in [True,False]:
        r=dpll(clauses,{**assign,v:val})
        if r is not None: return r
    return None
lines=open(sys.argv[1]).readlines() if len(sys.argv)>1 else sys.stdin.readlines()
clauses=parse_dimacs(lines)
result=dpll(clauses)
if result: print("SAT"); print(' '.join(f"{'' if v else '-'}{k}" for k,v in sorted(result.items())))
else: print("UNSAT")
