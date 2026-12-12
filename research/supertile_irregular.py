"""Independent checks for irregular anchored supertiles (not a compiler)."""
from collections import Counter, deque
from itertools import product
from pathlib import Path
import json

D = ((1,0),(0,1),(-1,0),(0,-1))
M = D + tuple((2*r,2*c) for r,c in D)

def add(a,b):
    return a[0]+b[0],a[1]+b[1]

def residue(a,n):
    return a[0]%n*n+a[1]%n

def ax(t,d,p):
    return 12*t+3*d+p

def ox(t,d,p):
    return 8*t+2*d+p

def target(case,t,d,p):
    n=case["n"]
    r,c=add(divmod(t,2),D[d])
    u,v=case["entries"][ax(2*(r%2)+c%2,d,p)]
    return u+(r//2)*n,v+(c//2)*n

def trace(case,t,kind,grid):
    n=case["n"]
    entries=[tuple(a) for a in case["entries"]]
    entry_res={residue(a,n) for a in entries}
    all_seen=set()
    contracts=0
    for d,p in product(range(4),range(3)):
        for rev in (False,) if p==2 or kind.startswith("nop") else (False,True):
            a=entries[ax(t,d,p)]
            if kind.startswith("nop"):
                toggle=(kind=="nop" or kind=="nop_ignored_h" and d%2==0
                        or kind=="nop_ignored_v" and d%2==1)
                e,q=d,(0,2,1)[p] if toggle else p
            elif kind=="DEFAULT":
                e,q=(d+2*rev)%4,(0,2,1)[p]
            elif p==2:
                e,q=d,1
            else:
                e,q=("DRUL".index(kind[0])+2*rev)%4,0 if kind[1]=="1" else 2
            end=target(case,t,e,q)
            seen=set()
            got=[]
            while a!=end or not seen:
                assert a not in seen and a in grid,(t,kind,d,p,rev,a)
                assert not seen or residue(a,n) not in entry_res
                seen.add(a)
                m=grid[a]
                assert 0<=m<12
                if m>=8:
                    got.append(a)
                    m=(m-8+2*rev)%4
                a=add(a,M[m])
            expected=[] if kind.startswith("nop") or p==2 else [tuple(case["ops"][ox(t,d,p)][:2])]
            assert got==expected,(t,kind,d,p,rev,got,expected)
            all_seen.update(seen)
            contracts+=1
    return all_seen,contracts

def control_regions(case):
    class OwnedGrid:
        def __init__(self,t):
            self.t=t
        def __contains__(self,a):
            return case["owner"][residue(a,case["n"])]==str(self.t)
        def __getitem__(self,a):
            assert a in self
            return int(case["grid"][residue(a,case["n"])],36)
    regions=[]
    count=0
    for t in range(4):
        cells,k=trace(case,t,"DEFAULT",OwnedGrid(t))
        assert len(cells)==len({residue(a,case["n"]) for a in cells})
        regions.append(cells)
        count+=k
    assert sum(map(len,regions))==sum(x!="." for x in case["grid"])
    return regions,count

def verify_variants(data):
    c=data["layouts"]["control"]
    regions,count=control_regions(c)
    expanded=[sorted(r|{tuple(a) for a in extra}) for r,extra in zip(regions,data["extra"])]
    all_cells=[residue(a,c["n"]) for r in expanded for a in r]
    assert len(all_cells)==len(set(all_cells))==c["n"]**2
    contracts=0
    kinds=Counter()
    seen=set()
    for v in data["variants"]:
        t,kind,code=v["t"],v["kind"],v["grid"]
        assert (t,kind) not in seen and len(code)==len(expanded[t])
        seen.add((t,kind))
        grid={a:int(m,36) for a,m in zip(expanded[t],code) if m!="."}
        _,k=trace(c,t,kind,grid)
        contracts+=k
        kinds[kind if kind.startswith("nop") else "absolute"]+=1
    return dict(passive_contracts=count,variant_contracts=contracts,
                variants=len(seen),region_sizes=list(map(len,regions)),
                expanded_sizes=list(map(len,expanded)),kinds=dict(kinds))

def networks(case):
    n=case["n"]
    entries=[tuple(x) for x in case["entries"]]
    ops=case["ops"]
    assert len(set(entries))==48 and len({tuple(a[:2]) for a in ops})==32
    own={residue((r,c),n):80+i for i,(r,c,m) in enumerate(ops)}
    nets=[]
    for t,d,p in product(range(4),range(4),range(3)):
        if p==1:
            roots=[entries[ax(t,d,2)]]
        else:
            r,c,m=ops[ox(t,d,p//2)]
            u,v,k=ops[ox(t,(d+2)%4,p//2)]
            roots=[add((r,c),D[m]),add((u,v),D[(k+2)%4])]
        nets.append((roots,target(case,t,d,p)))
    for t,d,p in product(range(4),range(4),range(2)):
        a=entries[ax(t,d,p)]
        b=tuple(ops[ox(t,d,p)][:2])
        nets.append(([] if a==b else [a],b))
    for j,(roots,dst) in enumerate(nets):
        for a in roots:
            q=residue(a,n)
            assert own.get(q,j)==j
            own[q]=j
    return nets,own

def bound(case):
    """Independent tree bound with a capacity-derived distance cap."""
    n=case["n"]
    nets,own=networks(case)
    free=[sum(min(sum((abs(a[i]-x)+1)//2 for a in roots+[dst])
                  for x in range(min(a[i] for a in roots+[dst]),
                                 max(a[i] for a in roots+[dst])+1))
              for i in (0,1)) if roots else 0 for roots,dst in nets]
    total=32+sum(free)
    slack=n*n-total
    if slack<0:
        return total,None
    obs=32
    for j,(roots,dst) in enumerate(nets):
        if not roots:
            continue
        cap=free[j]+slack
        def bfs(a):
            q=deque([a])
            ds={a:0}
            while q:
                x=q.popleft()
                v=ds[x]+1
                if v>cap:
                    continue
                for m in M:
                    y=add(x,m)
                    if y not in ds and (y==dst or own.get(residue(y,n),j)==j):
                        ds[y]=v
                        q.append(y)
            return ds
        back=bfs(dst)
        if len(roots)==1:
            k=back.get(roots[0],cap+1)
        else:
            a,b=map(bfs,roots)
            k=min((a[x]+b[x]+back[x] for x in a.keys()&b.keys()&back.keys()),default=cap+1)
        obs+=max(free[j],min(cap+1,k))
    return total,obs

def load():
    return json.loads(Path(__file__).with_name("supertile_irregular_cases.json").read_text())

if __name__=="__main__":
    data=load()
    print(verify_variants(data))
    for name,c in data["layouts"].items():
        print(name,bound(c))
        assert bound(c)==tuple(c["bound"])
