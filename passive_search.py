"""Role-based passive tile synthesis; emits QF_BV SMT-LIB for Z3.

Optional dependency: pip install z3-solver
"""
import argparse
import itertools
import json
from pathlib import Path

DIRECTIONS = ((1, 0), (0, -1), (-1, 0), (0, 1))
MOVES = DIRECTIONS + tuple((2*r, 2*c) for r,c in DIRECTIONS)
ROUTING = '우어오아유여요야'
OPERATIONS = '추처초차'


def rotate(n, point, turns):
    r,c=point
    for _ in range(turns):
        r,c=c,n-1-r
    return r,c


def port(n, offsets, d, phase, outgoing=False):
    return rotate(n, (n if outgoing else 0, offsets[phase]), d)


def pre(d,p): return 1+2*d+p
def op(d,p): return 9+2*d+p
def post(d,p): return 17+3*d+p


def trace(grid, offsets, d, p, reverse=False):
    """Independent concrete execution; returns exit, operation cells, path."""
    n=len(grid)
    r,c=port(n,offsets,d,p)
    visited=set(); ops=[]; path=[]
    while 0<=r<n and 0<=c<n:
        if (r,c) in visited:
            raise ValueError('routing cycle')
        visited.add((r,c)); path.append((r,c)); ch=grid[r][c]
        if ch in OPERATIONS:
            ops.append((r,c)); m=OPERATIONS.index(ch)
            if reverse: m=(m+2)%4
            dr,dc=MOVES[m]
            rr,cc=r+dr,c+dc
            if not (0<=rr<n and 0<=cc<n and grid[rr][cc] in ROUTING):
                raise ValueError('operation must lead to routing')
        elif ch in ROUTING:
            dr,dc=MOVES[ROUTING.index(ch)]
        else: raise ValueError('reachable filler')
        r,c=r+dr,c+dc
    return (r,c),ops,path


def verify(grid, offsets, reflected=()):
    """Check every entry and outcome; identify the eight operation cells."""
    offsets=tuple(offsets)
    n=len(grid)
    if any(len(row)!=n for row in grid): raise ValueError('not square')
    if len(set(offsets+tuple(n-1-x for x in offsets)))!=6 or not all(0<x<n-1 for x in offsets):
        raise ValueError('invalid ports')
    operations={}
    for d,p in itertools.product(range(4),range(3)):
        for rev in ((False,True) if p<2 else (False,)):
            dest,ops,_=trace(grid,offsets,d,p,rev)
            target_d=(d+2)%4 if rev ^ (p<2 and d in reflected) else d
            if dest!=port(n,offsets,target_d,(0,2,1)[p],True) or len(ops)!=(p<2):
                raise ValueError(('contract mismatch',d,p,rev,dest,ops))
            if ops:
                if (d,p) in operations and operations[d,p]!=ops[0]: raise ValueError('branch operation differs')
                operations[d,p]=ops[0]
    if len(set(operations.values()))!=8: raise ValueError('operation identities merged')
    return operations


def reflect(grid, offsets, directions):
    """Derive reflection templates by reversing just the relevant operations."""
    directions=tuple(directions)
    operations=verify(grid,offsets)
    rows=[list(row) for row in grid]
    for (d,p),(r,c) in operations.items():
        if d in directions:
            rows[r][c]=OPERATIONS[(OPERATIONS.index(rows[r][c])+2)%4]
    result=[''.join(row) for row in rows]
    verify(result,offsets,directions)
    return result


def bv(value,bits): return f'(_ bv{value} {bits})'
def eq(a,b): return f'(= {a} {b})'
def AND(*xs): return '(and '+ ' '.join(xs)+')' if xs else 'true'
def OR(*xs): return '(or '+ ' '.join(xs)+')' if xs else 'false'
def imp(a,b): return f'(=> {a} {b})'
def cell(prefix,r,c): return f'{prefix}_{r}_{c}'


def encoding(n, fixed=None, fixed_ports=None, border=False, timeout=10000,
             symmetric_routing=False):
    """One symbolic problem, no external port enumeration.

    Initial compact search uses a rotationally symmetric interface.
    Optional border restriction allows direct tangential phase reset and
    direct startup from the upper-left corner of a one-cell perimeter.
    Internal rotational symmetry is optional and off by default.
    """
    if n<8: raise ValueError('at least eight cells needed for this interface')
    pb=n.bit_length(); rb=(n*n).bit_length()
    lines=['(set-logic QF_BV)',f'(set-option :timeout {timeout})']
    def decl(name,bits): lines.append(f'(declare-fun {name} () (_ BitVec {bits}))')
    def add(x): lines.append(f'(assert {x})')
    def role(r,c): return cell('r',r,c)
    def move(r,c): return cell('m',r,c)
    def rank(r,c): return cell('k',r,c)
    def R(i): return bv(i,5)
    def M(i): return bv(i,3)
    def P(i): return bv(i,pb)
    def inside(r,c): return 0<=r<n and 0<=c<n
    def lower(r,c,rr,cc): return f'(bvugt {rank(r,c)} {rank(rr,cc)})'
    for p in range(3):
        decl(f'p{p}',pb)
        add(f'(bvuge p{p} {P(1)})'); add(f'(bvule p{p} {P(n-2)})')
        if fixed_ports is not None: add(eq(f'p{p}',P(fixed_ports[p])))
    offsets=[f'p{i}' for i in range(3)]
    lanes=offsets+[f'(bvsub {P(n-1)} {x})' for x in offsets]
    add('(distinct '+' '.join(lanes)+')')
    if border:
        add(eq('p0',P(1)))
        add(OR(*(eq('p2',f'(bvadd p1 {P(x% (1<<pb))})') for x in (-2,-1,1,2))))
    for r,c in itertools.product(range(n),repeat=2):
        decl(role(r,c),5); decl(move(r,c),3); decl(rank(r,c),rb)
    for r,c in itertools.product(range(n),repeat=2):
        a=role(r,c); m=move(r,c)
        add(f'(bvule {a} {R(28)})')
        if fixed is not None:
            ch=fixed[r][c]
            if ch in ROUTING:
                add(eq(m,M(ROUTING.index(ch)))); add(OR(f'(bvule {a} {R(8)})',f'(bvuge {a} {R(17)})'))
            elif ch in OPERATIONS:
                add(eq(m,M(OPERATIONS.index(ch)))); add(AND(f'(bvuge {a} {R(9)})',f'(bvule {a} {R(16)})'))
            else: add(eq(a,R(0)))
        choices=[]
        for mi,(dr,dc) in enumerate(MOVES):
            rr,cc=r+dr,c+dc
            if inside(rr,cc):
                b=role(rr,cc)
                before=AND(f'(bvuge {a} {R(1)})',f'(bvule {a} {R(8)})',OR(eq(b,a),eq(b,f'(bvadd {a} {R(8)})')),lower(r,c,rr,cc))
                after=AND(f'(bvuge {a} {R(17)})',eq(b,a),lower(r,c,rr,cc))
                branch=[]
                if mi<4 and inside(r-dr,c-dc):
                    back=role(r-dr,c-dc)
                    for d,p in itertools.product(range(4),range(2)):
                        q=(0,2)[p]
                        branch.append(AND(eq(a,R(op(d,p))),eq(b,R(post(d,q))),eq(back,R(post((d+2)%4,q)))))
                options=OR(before,after,*branch)
            else:
                # Only land exactly on the neighboring tile's entry row/col.
                d=mi%4; exits=[]
                for p in range(3):
                    for offset in range(1,n-1):
                        if (rr,cc)==rotate(n,(n,offset),d):
                            exits.append(AND(eq(a,R(post(d,p))),eq(f'p{p}',P(offset))))
                options=OR(*exits)
            choices.append(AND(eq(m,M(mi)),options))
        add(OR(eq(a,R(0)),*choices))
    for d,p,offset in itertools.product(range(4),range(3),range(1,n-1)):
        r,c=rotate(n,(0,offset),d)
        wanted=OR(eq(role(r,c),R(pre(d,p))),eq(role(r,c),R(op(d,p)))) if p<2 else eq(role(r,c),R(post(d,1)))
        add(imp(eq(f'p{p}',P(offset)),wanted))
    if symmetric_routing:
        # Optional stronger restriction; not a proof about asymmetric tiles.
        for r,c in itertools.product(range(n),repeat=2):
            rr,cc=rotate(n,(r,c),1)
            a,b=role(r,c),role(rr,cc)
            if (r,c)==(rr,cc):
                add(eq(a,R(0)))
                continue
            add(imp(eq(a,R(0)),eq(b,R(0))))
            for d in range(4):
                for p in range(2):
                    for f in (pre,op):
                        add(imp(eq(a,R(f(d,p))),eq(b,R(f((d+1)%4,p)))))
                for p in range(3):
                    add(imp(eq(a,R(post(d,p))),eq(b,R(post((d+1)%4,p)))))
            for m in range(8):
                add(imp(AND(f'(not (= {a} {R(0)}))',eq(move(r,c),M(m))),
                        eq(move(rr,cc),M((m//4)*4+(m+1)%4))))
            add(imp(f'(not (= {a} {R(0)}))',eq(rank(r,c),rank(rr,cc))))
    return '\n'.join(lines)+'\n'


def solve(n, fixed=None, fixed_ports=None, border=False, timeout=10000,
          symmetric_routing=False):
    import z3
    s=z3.SolverFor('QF_BV'); s.set(timeout=timeout)
    s.from_string(encoding(n,fixed,fixed_ports,border,timeout,symmetric_routing))
    result=s.check()
    if result!=z3.sat: return str(result),s.reason_unknown() if result==z3.unknown else None
    model=s.model()
    def get(name,bits): return model.eval(z3.BitVec(name,bits),model_completion=True).as_long()
    offsets=tuple(get(f'p{i}',n.bit_length()) for i in range(3))
    grid=[]
    for r in range(n):
        row=''
        for c in range(n):
            a=get(cell('r',r,c),5); m=get(cell('m',r,c),3)
            row+= 'ㅇ' if a==0 else OPERATIONS[m] if 9<=a<=16 else ROUTING[m]
        grid.append(row)
    verify(grid,offsets)
    for directions in ((0,2),(1,3),(0,1,2,3)):
        reflect(grid,offsets,directions)
    return 'sat', {'ports':offsets,'grid':grid}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size',type=int,default=11)
    parser.add_argument('--timeout',type=int,default=10000,help='milliseconds; 0 means unlimited')
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--border',action='store_true')
    parser.add_argument('--symmetric-routing',action='store_true')
    parser.add_argument('--ports',type=int,nargs=3)
    parser.add_argument('--emit',type=Path)
    args=parser.parse_args()
    n=12 if args.reference else args.size
    if args.reference:
        from template import template_default
        fixed=template_default
        ports=(1,3,5)
    else:
        fixed=None
        ports=tuple(args.ports) if args.ports else None
    if args.emit:
        args.emit.write_text(encoding(n,fixed,ports,args.border,args.timeout,args.symmetric_routing),encoding='utf-8');return 0
    status,result=solve(n,fixed,ports,args.border,args.timeout,args.symmetric_routing)
    print(json.dumps({'status':status,'result':result},ensure_ascii=False,indent=2))
    return 0 if status=='sat' else 2 if status=='unknown' else 1


if __name__=='__main__': raise SystemExit(main())
