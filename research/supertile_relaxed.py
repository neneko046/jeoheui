"""Anchor-free periodic passive relaxation: lifted-coordinate checks and bounds.

This is a necessary-condition model for 32 distinct operation sites in
a 2x2 all-passive block. It is not a full mixed-instruction compiler.
"""
from collections import Counter, deque
from itertools import product
from pathlib import Path
import json

D = ((1,0),(0,1),(-1,0),(0,-1))
M = D + tuple((2*a,2*b) for a,b in D)


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def residue(a,n):
    return a[0]%n*n+a[1]%n


def destination(n,ops,t,d,p):
    r,c=t//2+D[d][0]*(p+1),t%2+D[d][1]*(p+1)
    x,_=ops[8*(2*(r%2)+c%2)+2*d+p]
    u,v=divmod(x,n)
    return u+r//2*n,v+c//2*n


def terminals(n,ops):
    if len(ops)!=32 or any(not (0<=x<n*n and 0<=m<4) for x,m in ops):
        raise ValueError("32 unit-speed operation sites required")
    owner={x:-1 for x,m in ops}
    if len(owner)!=32:
        raise ValueError("duplicate operation sites")
    nets=[]
    for t,d,p in product(range(4),range(4),range(2)):
        a,m=ops[8*t+2*d+p]
        b,k=ops[8*t+2*((d+2)%4)+p]
        rr=(add(divmod(a,n),D[m]),add(divmod(b,n),D[(k+2)%4]))
        target=destination(n,ops,t,d,p)
        j=len(nets)
        for q in rr:
            z=residue(q,n)
            if z in owner and owner[z]!=j:
                raise ValueError("conflicting mandatory roots")
            owner[z]=j
        nets.append((rr,target))
    return nets,owner


def free_cost(roots,target):
    """Minimum unobstructed lifted three-terminal tree distance."""
    return sum(min(sum((abs(z-x)+1)//2
                       for z in (roots[0][i],roots[1][i],target[i]))
                   for x in range(min(roots[0][i],roots[1][i],target[i]),
                                  max(roots[0][i],roots[1][i],target[i])+1))
               for i in (0,1))


def bound(n,ops):
    """Return (unobstructed bound, obstacle-aware capped bound or None).

    Every feasible tree uses <= its free minimum + aggregate slack.
    BFS beyond that budget is unnecessary for a capacity rejection.
    Distances use lifted coordinates and periodic mandatory obstacles.
    Other optional routing cells are unconstrained; no disjoint packing
    claim follows when the bound is <= n*n.
    """
    nets,owner=terminals(n,ops)
    minima=[free_cost(r,t) for r,t in nets]
    base=32+sum(minima)
    slack=n*n-base
    if slack<0:
        return base,None
    total=32
    for j,(roots,t) in enumerate(nets):
        cap=minima[j]+slack
        def bfs(start):
            ds={start:0}
            q=deque([start])
            while q:
                a=q.popleft()
                v=ds[a]+1
                if v>cap:
                    continue
                for m in M:
                    b=add(a,m)
                    if b in ds or (b!=t and owner.get(residue(b,n),j)!=j):
                        continue
                    ds[b]=v
                    q.append(b)
            return ds
        a,b,c=[bfs(x) for x in (*roots,t)]
        k=min((a[x]+b[x]+c[x] for x in a.keys()&b.keys()&c.keys()
               if x!=t),default=cap+1)
        k=min(k,a.get(t,cap+1)+b.get(t,cap+1))
        total+=max(minima[j],min(k,cap+1))
    return base,total


def candidate_score(ops,routes):
    counts=Counter(x for x,m in ops)
    counts.update(x for path in routes for x,m in path)
    return sum(v-1 for v in counts.values()),sum(counts.values())


def verify(n,ops,grid):
    """Trace all 64 normal/reverse branches to their exact lifted operations."""
    assert len(grid)==n*n and len(ops)==32
    assert len({x for x,m in ops})==32
    assert all(grid[x]==8+m for x,m in ops)
    count=0
    used=set()
    for t,d,p in product(range(4),range(4),range(2)):
        i=8*t+2*d+p
        x,m=ops[i]
        for reverse in (False,True):
            e=(d+2*reverse)%4
            end=destination(n,ops,t,e,p)
            a=add(divmod(x,n),D[(m+2*reverse)%4])
            seen=set()
            while a!=end:
                q=residue(a,n)
                assert q not in seen,(i,reverse,"cycle")
                seen.add(q)
                k=grid[q]
                assert 0<=k<8,(i,reverse,"unexpected operation or filler",q)
                a=add(a,M[k])
            assert seen,(i,reverse,"adjacent operation")
            used.update(seen)
            used.add(x)
            count+=1
    return count,len(used)


def reference():
    """Four copies of the known 9x9 passive template."""
    import compact9_data as data
    glyphs="우아오어유야요여추차초처"
    tile=data.TEMPLATES["DEFAULT"]
    grid=[glyphs.find(ch) for row in tuple(row*2 for row in tile)*2 for ch in row]
    ops=[]
    for t,d,p in product(range(4),"DRUL",("E1","E2")):
        a,_=data.STATE_START[d,p]
        while tile[a[0]][a[1]] not in glyphs[8:]:
            a=add(a,M[glyphs.index(tile[a[0]][a[1]])])
        r,c=a
        ops.append(((9*(t//2)+r)*18+9*(t%2)+c,glyphs.index(tile[r][c])-8))
    return ops,grid


def main():
    cases=json.loads(Path(__file__).with_name("supertile_relaxed_cases.json").read_text())
    for name,case in cases.items():
        print(name, bound(case["n"],case["ops"]))
        if "routes" in case:
            print("candidate score", candidate_score(case["ops"],case["routes"]))


if __name__=="__main__":
    main()
