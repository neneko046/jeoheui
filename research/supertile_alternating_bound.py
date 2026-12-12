"""Fixed-interface lower bounds for the 8+9 partition of a 17x17 period.

Each region has independent two-lane ports. Phase and lane assignments
can vary across regions. Routing cannot borrow another region's cells.
Only the supplied terminal layout is ruled out by an over-capacity bound.
"""
from collections import deque

D = ((1,0),(0,1),(-1,0),(0,-1))
M = D + tuple((2*a,2*b) for a,b in D)
H, W = (8,8,9,9), (8,9,8,9)


def bounds(layout):
    out = []
    for t,(ports,sites) in enumerate(layout):
        h,w=H[t],W[t]
        def entry(d,l,z):
            return ((z,l),(l,z),(h-1-z,l),(l,w-1-z))[d]
        def start(p,s):
            return p[int(s!=p[3])],int(s==p[2])
        def step(a,m):
            return tuple(x+y for x,y in zip(a,M[m]))
        owner={}
        nets=[([],[]) for _ in range(20)]
        ops=[]
        def reserve(a,j):
            if not (0<=a[0]<h and 0<=a[1]<w) or owner.get(a,j)!=j:
                raise ValueError((t,a,j,owner.get(a)))
            owner[a]=j
        for d,p in enumerate(ports):
            for e in range(2):
                i=2*d+e
                l,z=start(p,e)
                dep,off,m=sites[i]
                a=entry(d,l,z)
                b=entry(d,l+off,z+dep)
                reserve(b,20+i)
                ops.append((b,m))
                if a!=b:
                    nets[12+i]=([a],[b])
        for d,p in enumerate(ports):
            q=layout[t^(1 if d%2 else 2)][0][d]
            opp=(d+2)%4
            for s in range(3):
                l,z=start(q,s)
                targets=[entry(opp,l,0)]
                if not z:
                    targets.append(entry(opp,l,1))
                if s==1:
                    roots=[entry(d,*start(p,2))]
                else:
                    i=s//2
                    a,m=ops[2*d+i]
                    b,k=ops[2*opp+i]
                    roots=[step(a,m),step(b,(k+2)%4)]
                nets[3*d+s]=(roots,targets)
        for j,(roots,targets) in enumerate(nets):
            for a in roots:
                reserve(a,j)
        for j in range(12):
            roots,targets=nets[j]
            targets=[x for x in targets if owner.get(x,j)==j]
            nets[j]=(roots,targets)
            if not targets:
                raise ValueError("no exit")
            if len(targets)==1:
                reserve(targets[0],j)
        total=8
        for j,(roots,targets) in enumerate(nets):
            if not roots:
                continue
            allowed={(r,c) for r in range(h) for c in range(w)
                     if owner.get((r,c),j)==j}|set(targets)
            def bfs(seeds):
                dist={a:0 for a in seeds}
                q=deque(seeds)
                while q:
                    x=q.popleft()
                    for m in range(8):
                        y=step(x,m)
                        if y in allowed and y not in dist:
                            dist[y]=dist[x]+1
                            q.append(y)
                return dist
            back=bfs(targets)
            inf=float("inf")
            if len(roots)==1:
                total+=back.get(roots[0],inf)+int(j<12)
            else:
                a,b=map(lambda x:bfs([x]),roots)
                total+=min(sum(back.get(x,inf)+1 for x in roots),
                           min(a.get(x,inf)+b.get(x,inf)+back.get(x,inf)+1
                               for x in allowed))
        out.append(total)
    return out


if __name__=="__main__":
    import json
    from pathlib import Path
    case=json.loads(Path(__file__).with_name("supertile_alternating_case.json").read_text())
    result=bounds(case["layout"])
    print(result)
    assert result==case["bounds"]
