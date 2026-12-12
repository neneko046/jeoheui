"""Periodic 2x2 passive supertile experiments, not a full compiler.

Generate compressed terminal layouts with --generate. The periodic seam
models translation to another macroblock, not actual Aheui grid wrapping.
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compact9_data as data

D = "DRUL"
P = ("E1","E2","B")
V = ((1,0),(0,1),(-1,0),(0,-1))
M = dict(zip("우아오어유야요여추차초처",
             V + tuple((2*a,2*b) for a,b in V) + V))
OPS = "추차초처"
N = 18
G = tuple(row*2 for row in data.TEMPLATES["DEFAULT"])*2

def ch(p):
    return G[p[0]%N][p[1]%N]

def lift(p,R,C):
    r,c=p
    return (r//N*(N-len(R))+r%N-sum(x<r%N for x in R),
            c//N*(N-len(C))+c%N-sum(x<c%N for x in C))

def contraction(R,C):
    def removed(p):
        return p[0]%N in R or p[1]%N in C
    errors=[]
    for a in product(range(N),repeat=2):
        s=ch(a)
        if s=="ㅇ":
            continue
        if removed(a):
            if s in OPS:
                errors.append(("deleted operation",a))
            continue
        steps=[]
        for k in ((1,-1) if s in OPS else (1,)):
            dr,dc=M[s]
            b=(a[0]+k*dr,a[1]+k*dc)
            seen=set()
            while removed(b):
                q=ch(b)
                if q not in M or q in OPS or (b[0]%N,b[1]%N) in seen:
                    break
                seen.add((b[0]%N,b[1]%N))
                u,v=M[q]
                b=(b[0]+u,b[1]+v)
            if removed(b) or ch(b)=="ㅇ":
                errors.append(("invalid contraction",a,k,b))
                steps.append(None)
                continue
            x,y=lift(a,R,C);u,v=lift(b,R,C)
            delta=(u-x,v-y)
            steps.append(delta)
            if delta not in M.values() or s in OPS and sum(map(abs,delta))!=1:
                errors.append(("illegal move",a,k,delta))
        if s in OPS and None not in steps and steps[0]!=tuple(-x for x in steps[1]):
            errors.append(("nonopposite operation",a,steps))
    return errors

def contraction_scan():
    rr=[r for r in range(N) if not any(s in OPS for s in G[r])]
    cc=[c for c in range(N) if not any(G[r][c] in OPS for r in range(N))]
    for size in (18,17,16):
        results=[(len(contraction(R,C)),R,C)
                 for R,C in product(combinations(rr,N-size),combinations(cc,N-size))]
        print(size,len(results),min(results))

ops={}
for (d,p),(a,v) in data.STATE_START.items():
    if p=="B":
        continue
    seen=set()
    while ch(a) not in OPS:
        assert a not in seen
        seen.add(a)
        a=tuple(x+y for x,y in zip(a,M[ch(a)]))
    ops[d,p]=a

def terminals(R,C):
    H,W=N-len(R),N-len(C)
    def pos(p):
        assert p[0]%N not in R and p[1]%N not in C
        r,c=lift(p,R,C)
        return (r%H)*W+c%W
    def step(x,m):
        r,c=divmod(x,W);dr,dc=m
        return ((r+dr)%H)*W+(c+dc)%W
    def source(t,d,p):
        r,c=data.STATE_START[d,p][0]
        return pos((9*(t//2)+r,9*(t%2)+c))
    def op(t,d,p):
        r,c=ops[d,p]
        return pos((9*(t//2)+r,9*(t%2)+c))
    def nexttile(t,d):
        r,c=divmod(t,2);a,b=V[D.index(d)]
        return ((r+a)%2)*2+(c+b)%2
    O=[(op(t,d,p),V.index(M[ch(ops[d,p])]))
       for t in range(4) for d in D for p in P[:2]]
    nets=[]
    for t,d,p in product(range(4),D,P):
        target=source(nexttile(t,d),d,p)
        if p=="E2":
            roots=[source(t,d,"B")]
        else:
            ip="E1" if p=="E1" else "E2"
            od=D[(D.index(d)+2)%4]
            a=op(t,d,ip);b=op(t,od,ip)
            m=O[8*t+2*D.index(d)+P.index(ip)][1]
            n=O[8*t+2*D.index(od)+P.index(ip)][1]
            roots=[step(a,V[m]),step(b,V[(n+2)%4])]
        nets.append((roots,target))
    for t,d,p in product(range(4),D,P[:2]):
        a,b=source(t,d,p),op(t,d,p)
        nets.append(([a] if a!=b else [],b))
    owner={x:-2 for x,m in O}
    for j,(rr,t) in enumerate(nets):
        for x in rr:
            if x==t:
                continue
            if x in owner and owner[x]!=j:
                return None
            owner[x]=j
    if len({source(t,d,p) for t,d,p in product(range(4),D,P)})!=48:
        return None
    return O,nets

def cases(size):
    occupied=set(ops.values())|{x for x,v in data.STATE_START.values()}
    rr=[r for r in range(N) if r%9 not in {a for a,b in occupied}]
    cc=[c for c in range(N) if c%9 not in {b for a,b in occupied}]
    result=[]
    for R,C in product(combinations(rr,N-size),combinations(cc,N-size)):
        ins=terminals(R,C)
        if ins:
            result.append((R,C,*ins))
    return result

def generate(size,path):
    layouts=cases(size)
    with open(path,"w") as f:
        print(len(layouts),file=f)
        for R,C,O,nets in layouts:
            print(*R,*C,file=f)
            print(*(v for p in O for v in p),file=f)
            for roots,target in nets:
                print(len(roots),*roots,target,file=f)
    print(size,len(layouts),"compatible terminal layouts")

def verify(size,path):
    a=Path(path).read_text().split()
    idx=int(a[0]);grid=list(map(int,a[1:]))
    assert len(grid)==size**2
    R,C,_,_=cases(size)[idx]
    def entry(t,d,p):
        r,c=data.STATE_START[d,p][0]
        return lift((9*t[0]+r,9*t[1]+c),R,C)
    def operation(t,d,p):
        r,c=ops[d,p]
        return lift((9*t[0]+r,9*t[1]+c),R,C)
    allentry={entry((r,c),d,p) for r,c,d,p in product(range(2),range(2),D,P)}
    failures=[];used=set()
    for r,c,d,p in product(range(2),range(2),D,P):
        t=(r,c);start=entry(t,d,p)
        for rev in ((False,) if p=="B" else (False,True)):
            e=D[(D.index(d)+2)%4] if rev else d
            dr,dc=V[D.index(e)]
            q=P[(0,2,1)[P.index(p)]]
            end=entry((r+dr,c+dc),e,q)
            a=start;seen=set();got=[];err=None
            while a!=end or not seen:
                x=(a[0]%size,a[1]%size)
                if x in seen:
                    err="cycle";break
                if seen and x in allentry:
                    err=("wrong entry",a,end);break
                seen.add(x)
                m=grid[x[0]*size+x[1]]
                if m<0:
                    err="filler";break
                if m>=8:
                    got.append(a);m-=8
                    if rev:
                        m=(m+2)%4
                dr,dc=list(M.values())[:8][m]
                a=(a[0]+dr,a[1]+dc)
            if err or got!=([operation(t,d,p)] if p!="B" else []):
                failures.append((r,c,d,p,rev,err,got))
            used.update(seen)
    print("contracts",80,"failures",len(failures),"used",len(used))
    assert not failures,failures[:4]

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--generate",type=int,choices=(16,17,18))
    p.add_argument("--verify",type=int,choices=(16,17,18))
    p.add_argument("--path",default="terminals.txt")
    a=p.parse_args()
    if a.generate:
        generate(a.generate,a.path)
    elif a.verify:
        verify(a.verify,a.path)
    else:
        contraction_scan()
