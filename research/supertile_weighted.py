"""Exact integer-weight congestion lower bound for a fixed passive supertile.

Only the 32-site, anchor-free relaxation is covered. A certificate is
valid if the returned integer bound exceeds scale * period**2.
"""
import heapq
import json
from itertools import product
from pathlib import Path

D = ((1,0),(0,1),(-1,0),(0,-1))
M = D + tuple((2*r,2*c) for r,c in D)


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def certificate(case):
    n,ops,scale,prices=(case[k] for k in ('n','ops','scale','prices'))
    if type(scale) is not int or scale<=0 or len(prices)!=n*n or any(type(v) is not int or v<0 for v in prices):
        raise ValueError('nonnegative integer prices and positive integer scale required')
    if len(ops)!=32 or len({x for x,m in ops})!=32 or any(not(0<=x<n*n and 0<=m<4) for x,m in ops):
        raise ValueError('32 distinct unit-speed operation sites required')
    def residue(a):
        return a[0]%n*n+a[1]%n

    owner={x:-1 for x,m in ops}
    nets=[]
    for t,d,p in product(range(4),range(4),range(2)):
        a,m=ops[8*t+2*d+p]
        b,k=ops[8*t+2*((d+2)%4)+p]
        roots=(add(divmod(a,n),D[m]),add(divmod(b,n),D[(k+2)%4]))
        r,c=add(divmod(t,2),tuple((p+1)*v for v in D[d]))
        x,_=ops[8*(2*(r%2)+c%2)+2*d+p]
        u,v=divmod(x,n)
        target=(u+r//2*n,v+c//2*n)
        j=len(nets)
        for q in roots:
            z=residue(q)
            if z in owner and owner[z]!=j:
                raise ValueError('conflicting mandatory roots')
            owner[z]=j
        low=sum(min(sum((abs(z-x)+1)//2 for z in (roots[0][i],roots[1][i],target[i]))
                    for x in range(min(roots[0][i],roots[1][i],target[i]),
                                   max(roots[0][i],roots[1][i],target[i])+1))
                for i in (0,1))
        nets.append((roots,target,low))
    free=32+sum(low for _,_,low in nets)
    slack=n*n-free
    if slack<0:
        return free*scale
    total=32*scale-sum(prices[x] for x in range(n*n) if owner.get(x)!=-1)
    for j,(roots,t,low) in enumerate(nets):
        cap=low+slack
        def allowed(a):
            return (max(abs(a[0]-t[0]),abs(a[1]-t[1]))<=2*cap and
                    (a==t or owner.get(residue(a),j)==j))
        def distances(start,reverse=False):
            ds={start:0};q=[(0,start)]
            while q:
                v,a=heapq.heappop(q)
                if ds[a]!=v or (a==t and not reverse):
                    continue
                for m in M:
                    b=add(a,m)
                    if not allowed(b):
                        continue
                    c=v+scale+prices[residue(b if reverse else a)]
                    if b not in ds or c<ds[b]:
                        ds[b]=c;heapq.heappush(q,(c,b))
            return ds
        if not all(allowed(r) for r in roots):
            return (n*n+1)*scale
        a,b,c=distances(roots[0]),distances(roots[1]),distances(t,True)
        common=a.keys()&b.keys()&c.keys()
        if not common:
            return (n*n+1)*scale
        total+=min(a[x]+b[x]+c[x] for x in common)
    return total


if __name__=='__main__':
    cases=json.loads(Path(__file__).with_name('supertile_weighted_cases.json').read_text())
    for name,case in cases.items():
        result=certificate(case)
        print(name,result,case['scale'],result/case['scale'])
        assert result==case['bound'] and result>case['n']**2*case['scale']
