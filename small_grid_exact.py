"""Fixed-terminal passive routing: independent path bounds and exact packing.

No rotations or other internal symmetry are required. An UNSAT result
applies only to the supplied terminals, the specified entry/exit interface,
and the given capacity. It is not a proof about an entire tile size.
"""
import argparse
import collections
import itertools
import json
import time
from pathlib import Path

D = ((1,0),(0,1),(-1,0),(0,-1))
M = D + tuple((2*a,2*b) for a,b in D)
popcount = getattr(int, "bit_count", lambda x: bin(x).count("1"))


def interface(data,h,w):
    p = data["ports"]
    single = data.get("single",[0]*4)
    deep = data["deep"] if "single" in data else [2-x for x in data["deep"]]
    if len(p)!=8 or len(single)!=4 or len(deep)!=4:
        raise ValueError("invalid interface dimensions")
    for d in range(4):
        if not (0<=single[d]<3 and 0<=deep[d]<3 and single[d]!=deep[d]):
            raise ValueError("invalid phase assignment")
        if p[2*d]==p[2*d+1] or not all(0<=v<(h if d%2 else w) for v in p[2*d:2*d+2]):
            raise ValueError("invalid lanes")
    def entry(d,l,z):
        return ((z,l),(l,z),(h-1-z,l),(l,w-1-z))[d]
    def lane(d,s):
        return p[2*d+int(s!=single[d])]
    return entry,lane,deep,single


def solve(data,h,w,seconds=20,capacity=None):
    deadline=time.monotonic()+seconds
    n=h*w
    capacity=n if capacity is None else min(n,capacity)
    cells=set(range(n))
    ops=data["ops"]
    if len(ops)!=8 or len({x for x,m in ops})!=8 or any(x not in cells or m not in range(4) for x,m in ops):
        raise ValueError("eight distinct unit-speed operations required")
    entry,lane,deep,single=interface(data,h,w)
    owner={x:20+i for i,(x,m) in enumerate(ops)}
    nets=[]
    def check():
        if time.monotonic()>deadline:
            raise TimeoutError
    def pos(d,l,z):
        r,c=entry(d,l,z)
        return r*w+c
    def step(x,m):
        r,c=divmod(x,w)
        a,b=M[m]
        r+=a;c+=b
        return r*w+c if 0<=r<h and 0<=c<w else -1
    for d in range(4):
        a,b=ops[2*d:2*d+2]
        z,t=ops[2*((d+2)%4):2*((d+2)%4)+2]
        roots=((step(a[0],a[1]),step(z[0],(z[1]+2)%4)),
               (pos(d,lane(d,2),int(deep[d]==2)),),
               (step(b[0],b[1]),step(t[0],(t[1]+2)%4)))
        for s,rr in enumerate(roots):
            targets={pos((d+2)%4,lane(d,s),0):d+4*int(deep[d]==s)}
            if deep[d]!=s:
                targets[pos((d+2)%4,lane(d,s),1)]=d+4
            nets.append((tuple(dict.fromkeys(rr)),targets,False))
    for d,s in itertools.product(range(4),range(2)):
        x=pos(d,lane(d,s),int(deep[d]==s))
        y=ops[2*d+s][0]
        nets.append(((x,) if x!=y else (),{y:-1},True))
    for j,(rr,ts,pre) in enumerate(nets):
        for x in rr:
            if x not in cells or (x in owner and owner[x]!=j):
                return {"status":"invalid terminals"}
            owner[x]=j
    for j,(rr,ts,pre) in enumerate(nets):
        if not rr or pre:
            continue
        ts={x:m for x,m in ts.items() if owner.get(x,j)==j}
        nets[j]=(rr,ts,pre)
        if not ts:
            return {"status":"invalid exit"}
        if len(ts)==1:
            owner[next(iter(ts))]=j

    def bfs(aa,roots):
        dist={x:0 for x in roots}
        q=collections.deque(roots)
        while q:
            x=q.popleft()
            for y,m in aa[x]:
                if y not in dist:
                    dist[y]=dist[x]+1
                    q.append(y)
        return dist
    adj=[]
    minima=[]
    for j,(rr,ts,pre) in enumerate(nets):
        aa={x:[(step(x,m),m) for m in range(8)
               if step(x,m) in cells and
               (owner.get(step(x,m),j)==j or step(x,m) in ts)]
            for x in cells if owner.get(x,j)==j or x in ts}
        adj.append(aa)
        if not rr:
            minima.append(0)
            continue
        ds=bfs(aa,ts)
        inf=10000
        if len(rr)==1:
            minima.append(ds.get(rr[0],inf)+int(not pre))
        else:
            a,b=(bfs(aa,[r]) for r in rr)
            minima.append(min(sum(ds.get(r,inf)+1 for r in rr),
                              min(a.get(x,inf)+b.get(x,inf)+ds.get(x,inf)+1 for x in aa)))
    slack=capacity-8-sum(minima)
    if slack<0:
        return {"status":"unsat capacity","minima":minima}
    pools=[]
    calls=0
    def paths(aa,root,ts,blocked,cap):
        back=bfs(aa,ts)
        def dfs(x,mask,route):
            nonlocal calls
            calls+=1
            if calls%1024==0:
                check()
            if x in ts:
                m=ts[x]
                extra=int(m>=0)
                if popcount(mask)+extra<=cap:
                    yield mask|((1<<x) if extra else 0),route+([(x,m)] if extra else [])
                return
            if blocked>>x&1 or mask>>x&1:
                return
            if popcount(mask)+back.get(x,10000)>cap:
                return
            mask|=1<<x
            for y,m in aa[x]:
                if popcount(mask)+back.get(y,10000)<=cap:
                    yield from dfs(y,mask,route+[(x,m)])
        yield from dfs(root,0,[])

    try:
        for j,(rr,ts,pre) in enumerate(nets):
            check()
            cap=minima[j]+slack
            aa=adj[j]
            pool={}
            if not rr:
                pool[0]=[]
            elif len(rr)==1:
                for mask,route in paths(aa,rr[0],ts,0,cap):
                    pool.setdefault(mask,route)
            else:
                for a,b in (rr,rr[::-1]):
                    for mask,route in paths(aa,a,ts,1<<b,cap-1):
                        check()
                        t2=dict(ts)
                        t2.update({x:-1 for x,m in route})
                        for mask2,route2 in paths(aa,b,t2,mask,cap-popcount(mask)):
                            pool.setdefault(mask|mask2,route+route2)
            pools.append(pool)
            if not pool:
                return {"status":"unsat path pool","net":j,"minima":minima}
        pm=[sorted(p,key=popcount) for p in pools]
        hit=[]
        for paths0 in pm:
            bits=[0]*n
            for i,mask in enumerate(paths0):
                m=mask
                while m:
                    x=m&-m
                    bits[x.bit_length()-1]|=1<<i
                    m-=x
            hit.append(bits)
        visits=0
        def pack(rem,avail,used,chosen):
            nonlocal visits
            visits+=1
            if visits%256==0:
                check()
            if not rem:
                return chosen
            if sum(popcount(pm[j][(avail[j]&-avail[j]).bit_length()-1]) for j in rem)>capacity-8-popcount(used):
                return None
            j=min(rem,key=lambda k:popcount(avail[k]))
            rest=rem-{j}
            opts=avail[j]
            while opts:
                i=opts&-opts
                opts-=i
                mask=pm[j][i.bit_length()-1]
                other=avail[:]
                ok=True
                for k in rest:
                    m=mask
                    b=other[k]
                    while m and b:
                        x=m&-m
                        m-=x
                        b&=~hit[k][x.bit_length()-1]
                    if not b:
                        ok=False
                        break
                    other[k]=b
                if ok:
                    ans=pack(rest,other,used|mask,chosen+[(j,mask)])
                    if ans is not None:
                        return ans
            return None
        ans=pack(set(range(20)),[(1<<len(p))-1 for p in pm],0,[])
        result={"minima":minima,"pools":[len(p) for p in pools],"visits":visits}
        if ans is None:
            return dict(result,status="unsat packing")
        routes=[[] for _ in nets]
        for j,m in ans:
            routes[j]=pools[j][m]
        result.update(status="sat",routes=routes,ops=ops,ports=data["ports"],
                      deep=deep,single=single)
        result["grid"]=verify_witness(result,h,w)
        assert sum(ch!="ㅇ" for row in result["grid"] for ch in row)<=capacity
        return result
    except TimeoutError:
        return {"status":"unknown timeout","minima":minima,
                "pools":[len(p) for p in pools]}


def verify_witness(data,h,w):
    """Check the actual Hangul routing independently of path packing."""
    entry,lane,deep,single=interface(data,h,w)
    g=["ㅇ"]*(h*w)
    for x,m in data["ops"]:
        assert g[x]=="ㅇ"
        g[x]="추차초처"[m]
    for path in data["routes"]:
        for x,m in path:
            assert g[x]=="ㅇ"
            g[x]="우아오어유야요여"[m]
    used=set()
    for d,s in itertools.product(range(4),range(3)):
        for reverse in (False,) if s==2 else (False,True):
            r,c=entry(d,lane(d,s),int(deep[d]==s))
            seen=set()
            operations=0
            while 0<=r<h and 0<=c<w:
                assert (r,c) not in seen
                seen.add((r,c))
                ch=g[r*w+c]
                if ch in "추차초처":
                    m="추차초처".index(ch)
                    operations+=1
                    if reverse:
                        m=(m+2)%4
                else:
                    m="우아오어유야요여".index(ch)
                dr,dc=M[m]
                r+=dr;c+=dc
            target=(d+2)%4 if reverse else d
            phase=(0,2,1)[s]
            assert (r,c)==entry((target+2)%4,lane(target,phase),-1-int(deep[target]==phase))
            assert operations==int(s!=2)
            used.update(seen)
    assert used=={divmod(i,w) for i,ch in enumerate(g) if ch!="ㅇ"}
    return ["".join(g[r*w:(r+1)*w]) for r in range(h)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("height",type=int)
    parser.add_argument("width",type=int)
    parser.add_argument("--seconds",type=float,default=20)
    parser.add_argument("--capacity",type=int)
    args=parser.parse_args()
    result=solve(json.loads(args.candidate.read_text()),args.height,args.width,
                 args.seconds,args.capacity)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"]=="sat" else 2 if result["status"].startswith("unknown") else 1


if __name__=="__main__":
    raise SystemExit(main())
