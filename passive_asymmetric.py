"""Independent physical-cell routing and exact local repair for passive tiles."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import heapq
import json
import random
import time
from pathlib import Path

from passive_search import (rotate, verify, reflect, ROUTING, OPERATIONS,
                            MOVES, pre, op, post, encoding, cell, bv)


def plus(x, delta):
    return x[0]+delta[0], x[1]+delta[1]


def expand_seed(n, seed):
    """Expand a five-network quotient witness into 20 independent nets."""
    ops, nets = [], []
    for d in range(4):
        ops.extend((rotate(n, tuple(x), d), (m+d)%4)
                   for x,m in seed["operations"])
        nets.extend({rotate(n,tuple(x),d):rotate(n,tuple(y),d)
                     for x,y in net} for net in seed["networks"])
    return ops, nets


class Layout:
    def __init__(self,n,ports,operations):
        self.n, self.ports = n, tuple(ports)
        self.operations = tuple((tuple(x),m) for x,m in operations)
        if (len(self.operations)!=8 or len(self.ports)!=3
                or not all(0<p<n-1 for p in self.ports)
                or len(set(self.ports+tuple(n-1-p for p in self.ports)))!=6):
            raise ValueError("invalid interface or operation count")
        self.cells = set(product(range(n),repeat=2))
        self.neighbors = {x:tuple(plus(x,m) for m in MOVES
                                  if plus(x,m) in self.cells)
                          for x in self.cells}
        self.networks, self.owner = [], {}
        for i,(x,m) in enumerate(self.operations):
            if x not in self.cells or x in self.owner or m not in range(4):
                raise ValueError("invalid operation")
            self.owner[x]=20+i
        for d in range(4):
            a,b=self.operations[2*d:2*d+2]
            z,w=self.operations[2*((d+2)%4):2*((d+2)%4)+2]
            e=[rotate(n,(0,p),d) for p in self.ports]
            o=[rotate(n,(n,p),d) for p in self.ports]
            self.networks.extend([
                ([e[0]],a[0]), ([e[1]],b[0]),
                ([plus(a[0],MOVES[a[1]]),plus(z[0],MOVES[(z[1]+2)%4])],o[0]),
                ([e[2]],o[1]),
                ([plus(b[0],MOVES[b[1]]),plus(w[0],MOVES[(w[1]+2)%4])],o[2])
            ])
        for j,(roots,dest) in enumerate(self.networks):
            for x in roots:
                if x==dest:
                    continue
                if x not in self.cells or x in self.owner:
                    raise ValueError("terminal conflict")
                self.owner[x]=j

    def route(self,j,usage,history,penalty,rng,jitter):
        roots,dest=self.networks[j]
        roots=roots[:]
        rng.shuffle(roots)
        tree={}
        for root in roots:
            if root==dest or root in tree:
                continue
            dist,parent,queue={root:0},{},[(0,root)]
            while queue:
                d,x=heapq.heappop(queue)
                if d!=dist[x]:
                    continue
                if x==dest or x in tree:
                    break
                choices=self.neighbors[x]
                if dest not in self.cells and (dest[0]-x[0],dest[1]-x[1]) in MOVES:
                    choices+=(dest,)
                for y in choices:
                    if y==dest or y in tree:
                        cost=0
                    elif self.owner.get(y,j)!=j:
                        continue
                    else:
                        cost=1+penalty*usage[y]+history[y]+rng.random()*jitter
                    nd=d+cost
                    if nd<dist.get(y,float("inf")):
                        dist[y],parent[y]=nd,x
                        heapq.heappush(queue,(nd,y))
            else:
                return None
            while x!=root:
                y=parent[x]
                tree[y]=x
                x=y
        return tree

    def grid(self,nets):
        g=[["ㅇ"]*self.n for _ in range(self.n)]
        for (r,c),m in self.operations:
            g[r][c]=OPERATIONS[m]
        for net in nets:
            for (r,c),(s,t) in net.items():
                if g[r][c]!="ㅇ":
                    raise ValueError("overlapping routing")
                g[r][c]=ROUTING[MOVES.index((s-r,t-c))]
        g=["".join(row) for row in g]
        verify_all(g,self.ports)
        return g

    def negotiate(self,rng,deadline,initial=None,iterations=100,jitter=.5):
        nets=[dict(x) for x in initial] if initial is not None else [{} for _ in range(20)]
        usage=Counter(x for net in nets for x in net)
        history,best=Counter(),None
        for i in range(iterations):
            if time.monotonic()>=deadline:
                break
            order=list(range(20))
            rng.shuffle(order)
            for j in order:
                usage.subtract(nets[j].keys())
                net=self.route(j,usage,history,1+i*.3,rng,jitter)
                if net is None:
                    return best
                nets[j]=net
                usage.update(net.keys())
            score=(sum(max(0,v-1) for v in usage.values()),sum(usage.values())+8)
            if best is None or score<best[0]:
                best=(score,[dict(x) for x in nets])
            if not score[0]:
                return best
            for x,v in usage.items():
                if v>1:
                    history[x]+=.5*(v-1)
        return best


def verify_all(grid,ports):
    verify(grid,ports)
    for directions in ((0,2),(1,3),(0,1,2,3)):
        reflect(grid,ports,directions)


def witness(ports,operations,score,nets):
    return {"score":score,"ports":ports,"operations":operations,
            "networks":[list(net.items()) for net in nets]}


def search(seed=0,seconds=15,ports=(1,4,3),initial=None):
    """Explore asymmetric variants of the two promising terminal layouts.

    With a quotient witness, the first trial expands its actual routes.
    Later trials independently move operations or reroute the incumbent.
    No timeout or failed heuristic run constitutes an impossibility proof.
    """
    rng=random.Random(seed)
    deadline=time.monotonic()+seconds
    n=11
    best=None
    trials=0
    if initial is not None:
        ports=tuple(initial["ports"])
        if len(initial["operations"])==2:
            initial_ops,initial_nets=expand_seed(n,initial)
        else:
            initial_ops=[(tuple(x),m) for x,m in initial["operations"]]
            initial_nets=[{tuple(x):tuple(y) for x,y in net}
                          for net in initial["networks"]]
    while time.monotonic()<deadline:
        ops=[]
        for d in range(4):
            alt=rng.randrange(2)
            ops.extend([(rotate(n,(2,0) if alt else (0,ports[0]),d),
                         (d+(0 if alt else 1))%4),
                        (rotate(n,(2,ports[1]),d),(d+1)%4)])
        routes=None
        if initial is not None and trials==0:
            ops,routes=initial_ops,initial_nets
        elif best and rng.random()<.75:
            ops=list(best[1])
            i=rng.randrange(8)
            x,m=ops[i]
            if rng.random()<.6:
                ops[i]=(plus(x,rng.choice(MOVES)),rng.randrange(4))
            else:
                routes=best[2]
        try:
            layout=Layout(n,ports,ops)
        except ValueError:
            if initial is not None and trials==0:
                raise
            continue
        trials+=1
        result=layout.negotiate(rng,deadline,initial=routes,jitter=rng.random())
        if result is None:
            continue
        score,nets=result
        if best is None or score<best[0]:
            best=(score,ops,nets)
        if not score[0]:
            return dict(witness(ports,ops,score,nets),status="sat",
                        grid=layout.grid(nets),trials=trials)
    return {"status":"unknown","trials":trials,"best":
            witness(ports,best[1],best[0],best[2]) if best else None}


def repair_encoding(data,radius,timeout):
    """Freeze roles and movement outside Manhattan balls around conflicts."""
    n=11
    ports=tuple(data["ports"])
    roles=defaultdict(list)
    for i,(x,m) in enumerate(data["operations"]):
        roles[tuple(x)].append((op(i//2,i%2),m))
    for j,net in enumerate(data["networks"]):
        d,p=divmod(j,5)
        a=pre(d,p) if p<2 else post(d,p-2)
        for x,y in net:
            roles[tuple(x)].append((a,MOVES.index((y[0]-x[0],y[1]-x[1]))))
    conflicts=sorted(x for x,v in roles.items() if len(v)>1)
    if not conflicts:
        raise ValueError("expected a conflicting witness")
    if radius<0:
        raise ValueError("radius must be nonnegative")
    text=encoding(n,fixed_ports=ports,timeout=timeout)
    fixed=0
    for x in product(range(n),repeat=2):
        if min(abs(x[0]-y[0])+abs(x[1]-y[1]) for y in conflicts)<=radius:
            continue
        a,m=roles[x][0] if roles[x] else (0,0)
        text+=f'(assert (= {cell("r",*x)} {bv(a,5)}))\n'
        if a:
            text+=f'(assert (= {cell("m",*x)} {bv(m,3)}))\n'
        fixed+=1
    return text,conflicts,fixed


def repair(data,radius=3,timeout=10000):
    import z3
    text,conflicts,fixed=repair_encoding(data,radius,timeout)
    solver=z3.SolverFor("QF_BV")
    solver.set(timeout=timeout)
    solver.from_string(text)
    status=solver.check()
    result={"status":str(status),"conflicts":conflicts,"fixed_cells":fixed,
            "radius":radius}
    if status==z3.unknown:
        result["reason"]=solver.reason_unknown()
    if status==z3.sat:
        model=solver.model()
        def get(prefix,r,c,bits):
            return model.eval(z3.BitVec(cell(prefix,r,c),bits),
                              model_completion=True).as_long()
        grid=[]
        for r in range(11):
            row=""
            for c in range(11):
                a,m=get("r",r,c,5),get("m",r,c,3)
                row+="ㅇ" if a==0 else OPERATIONS[m] if 9<=a<=16 else ROUTING[m]
            grid.append(row)
        ports=tuple(data["ports"])
        verify_all(grid,ports)
        result.update(grid=grid,ports=ports)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=0)
    parser.add_argument("--seconds",type=float,default=15)
    parser.add_argument("--initial",type=Path)
    parser.add_argument("--repair",type=Path)
    parser.add_argument("--radius",type=int,default=3)
    parser.add_argument("--timeout",type=int,default=10000)
    args=parser.parse_args()
    def read(path):
        data=json.loads(path.read_text(encoding="utf-8"))
        return data.get("best",data)
    if args.repair:
        result=repair(read(args.repair),args.radius,args.timeout)
    else:
        result=search(args.seed,args.seconds,
                      initial=read(args.initial) if args.initial else None)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return {"sat":0,"unsat":1,"unknown":2}[result["status"]]


if __name__=="__main__":
    raise SystemExit(main())
