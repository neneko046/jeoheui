"""Route the five canonical passive networks instead of assigning cells.

Quarter-turn symmetry is mandatory in this search class. Operations and
ports can be sampled; each fixed layout can also be searched by packing
bounded path/tree masks. No third-party dependencies.
"""
import argparse
from collections import Counter, deque
from itertools import permutations, product
import heapq
import json
import random
import time

from passive_search import MOVES, OPERATIONS, ROUTING, rotate, verify, reflect


def plus(x, delta):
    return x[0]+delta[0], x[1]+delta[1]


class Layout:
    def __init__(self, n, ports, operations):
        self.n, self.ports = n, tuple(ports)
        self.operations = tuple((tuple(x), m) for x, m in operations)
        if len(self.ports) != 3 or len(self.operations) != 2:
            raise ValueError("expected three ports and two operations")
        if not all(0 < p < n-1 for p in self.ports):
            raise ValueError("corner or out-of-range port")
        if len(set(self.ports+tuple(n-1-p for p in self.ports))) != 6:
            raise ValueError("port overlap")
        self.orbits = {x: min(rotate(n, x, k) for k in range(4))
                       for x in product(range(n), repeat=2)
                       if len({rotate(n, x, k) for k in range(4)}) == 4}
        reps = sorted(set(self.orbits.values()))
        self.mask = {x: 1 << reps.index(rep) for x, rep in self.orbits.items()}
        self.capacity = len(reps)
        self.neighbors = {x: tuple(plus(x,d) for d in MOVES
                                   if plus(x,d) in self.orbits)
                          for x in self.orbits}
        if any(m not in range(4) for _, m in self.operations):
            raise ValueError("operations must use unit movement")
        (a,m), (b,k) = self.operations
        def branches(x, i):
            return (plus(x,MOVES[i]), rotate(n,plus(x,MOVES[(i+2)%4]),2))
        p,q,s = self.ports
        self.networks = (
            (((0,p),),a), (((0,q),),b),
            (branches(a,m),(n,p)), (((0,s),),(n,q)),
            (branches(b,k),(n,s)),
        )
        self.roots = [{x for x in sources if x != dest}
                      for sources,dest in self.networks]
        terminals = [a,b] + [x for sources,dest in self.networks
                             for x in sources if x != dest]
        if any(x not in self.orbits for x in terminals):
            raise ValueError("terminal out of bounds or at fixed center")
        if len({self.orbits[x] for x in terminals}) != len(terminals):
            raise ValueError("terminal orbit conflict")
        self.operation_orbits = {self.orbits[a],self.orbits[b]}
        self.fixed = [{self.orbits[x] for x in roots} for roots in self.roots]
        self.reserved = sum(self.mask[x] for x in terminals)

    def grid(self, networks):
        grid = [["ㅇ"]*self.n for _ in range(self.n)]
        def write(x,m,operation=False):
            for k in range(4):
                r,c = rotate(self.n,x,k)
                if grid[r][c] != "ㅇ":
                    raise ValueError("overlapping cell orbit")
                move = (m//4)*4+(m+k)%4
                grid[r][c] = (OPERATIONS if operation else ROUTING)[move]
        for net in networks:
            for x,y in net.items():
                write(x,MOVES.index((y[0]-x[0],y[1]-x[1])))
        for x,m in self.operations:
            write(x,m,True)
        result = ["".join(row) for row in grid]
        verify(result,self.ports)
        for dirs in ((0,2),(1,3),(0,1,2,3)):
            reflect(result,self.ports,dirs)
        return result

    def route(self, j, usage, history, penalty, rng, jitter=0.0):
        """Shortest paths to a sink/tree, penalizing occupied orbits."""
        roots,dest = self.networks[j]
        roots = list(roots)
        rng.shuffle(roots)
        blocked = self.operation_orbits | set().union(
            *(self.fixed[k] for k in range(5) if k != j))
        blocked -= self.fixed[j]
        tree,local = {},set()
        for root in roots:
            if root == dest:
                continue
            dist,parent,queue = {root:0},{},[(0,root)]
            target = None
            while queue:
                d,x = heapq.heappop(queue)
                if d != dist[x]:
                    continue
                if x == dest or x in tree:
                    target = x
                    break
                choices = self.neighbors[x]
                if dest not in self.orbits and (
                        dest[0]-x[0],dest[1]-x[1]) in MOVES:
                    choices += (dest,)
                for y in choices:
                    if y == dest or y in tree:
                        cost = 0
                    elif self.orbits[y] in blocked:
                        continue
                    else:
                        orbit = self.orbits[y]
                        cost = (1 + penalty*usage[orbit] + history[orbit]
                                + (penalty if orbit in local else 0))
                        if jitter:
                            cost += rng.random()*jitter
                    nd = d+cost
                    if nd < dist.get(y,float("inf")):
                        dist[y],parent[y] = nd,x
                        heapq.heappush(queue,(nd,y))
            if target is None:
                return None
            x = target
            while x != root:
                prev = parent[x]
                tree[prev] = x
                local.add(self.orbits[prev])
                x = prev
        return tree

    def negotiate(self, rng, iterations=50, deadline=float("inf"), jitter=0):
        """Rip up and reroute; return best score and witness, not a proof."""
        history,usage = Counter(),Counter()
        nets,counts = [{} for _ in range(5)],[Counter() for _ in range(5)]
        best = None
        for it in range(iterations):
            if time.monotonic() >= deadline:
                break
            order = list(range(5))
            rng.shuffle(order)
            for j in order:
                usage.subtract(counts[j])
                net = self.route(j,usage,history,1+it*.3,rng,jitter)
                if net is None:
                    return best
                nets[j] = net
                counts[j] = Counter(self.orbits[x] for x in net)
                usage.update(counts[j])
            conflict = sum(max(0,v-1) for v in usage.values())
            size = sum(usage.values())+2
            score = (conflict,size)
            if best is None or score < best[0]:
                best = (score,[dict(net) for net in nets])
            if not conflict:
                return best
            for x,v in usage.items():
                if v > 1:
                    history[x] += .5*(v-1)
        return best

    def paths(self, root, targets, blocked, limit, deadline):
        """Enumerate simple orbit-disjoint paths with an admissible bound."""
        def neighbors(x):
            return (plus(x,d) for d in MOVES)
        dist = {t:0 for t in targets}
        queue = deque(targets)
        while queue:
            x = queue.popleft()
            for y in neighbors(x):
                if y in self.mask and not self.mask[y]&blocked and y not in dist:
                    dist[y] = dist[x]+1
                    queue.append(y)
        def visit(x, used, path):
            if time.monotonic() >= deadline:
                raise TimeoutError
            if x in targets:
                yield used,path
                return
            if len(path)+dist.get(x,999) > limit:
                return
            if x not in self.mask or self.mask[x]&(used|blocked):
                return
            for y in neighbors(x):
                if y in dist:
                    yield from visit(y,used|self.mask[x],path+[(x,y)])
        if root in dist:
            yield from visit(root,0,[])

    def pool(self,j,limit,deadline):
        """One representative per occupancy mask suffices for packing."""
        roots,dest = self.networks[j]
        blocked = self.reserved
        for x in self.roots[j]:
            blocked ^= self.mask[x]
        out = {}
        if len(roots) == 1:
            for m,path in self.paths(roots[0],{dest},blocked,limit,deadline):
                out.setdefault(m,path)
        else:
            # Either root may be the ancestor of the other in the tree.
            for x,y in (roots,roots[::-1]):
                for m,path in self.paths(x,{dest},blocked|self.mask[y],
                                         limit,deadline):
                    targets = {dest}|{u for u,v in path}
                    for mm,tail in self.paths(y,targets,blocked|m,
                                              limit-len(path),deadline):
                        out.setdefault(m|mm,path+tail)
        return out

    def pack(self, seconds=30, extra=None, min_cap=14):
        """Exhaust fixed terminals subject to explicit path-size bounds.

        With extra=None, enumerate every network size permitted by the
        global capacity after determining individual minima. A completed
        failure is then UNSAT for these fixed terminals and symmetry.
        A capped minimum search or time limit is reported as UNKNOWN.
        """
        deadline = time.monotonic()+seconds if seconds else float("inf")
        minima = []
        try:
            for j in range(5):
                for limit in range(min_cap+1):
                    if self.pool(j,limit,deadline):
                        minima.append(limit)
                        break
                else:
                    return {"status":"unknown","reason":"minimum cap",
                            "minima":minima}
            spare = self.capacity-2-sum(minima)
            if spare < 0:
                return {"status":"unsat","minima":minima,"reason":"capacity"}
            slack = spare if extra is None else min(extra,spare)
            pools = [self.pool(j,minimum+slack,deadline)
                     for j,minimum in enumerate(minima)]
            sizes = [len(pool) for pool in pools]
            order = sorted(range(5),key=lambda j:sizes[j])
            chosen = {}
            def select(i,used):
                if time.monotonic() >= deadline:
                    raise TimeoutError
                if i == 5:
                    return True
                j = order[i]
                for mask,path in sorted(pools[j].items(),
                                        key=lambda pair:bin(pair[0]).count("1")):
                    if not used&mask:
                        chosen[j] = dict(path)
                        if select(i+1,used|mask):
                            return True
                return False
            used = sum(self.mask[x] for x,_ in self.operations)
            stats = {"minima":minima,"pools":sizes,"slack":slack,
                     "capacity_slack":spare}
            if select(0,used):
                return dict(stats,status="sat",
                            grid=self.grid([chosen[j] for j in range(5)]))
            return dict(stats,status="unsat" if slack==spare else "unknown",
                        reason="no packing within enumerated bounds")
        except TimeoutError:
            return {"status":"unknown","reason":"timeout","minima":minima}


def search(n=11, seed=0, seconds=15, attempts=None, jitter=0):
    rng = random.Random(seed)
    deadline = time.monotonic()+seconds if seconds else float("inf")
    candidates = [p for p in permutations(range(1,n-1),3)
                  if len(set(p+tuple(n-1-x for x in p)))==6
                  and p[0]==1 and abs(p[1]-p[2])<=2]
    cells = list(product(range(n),repeat=2))
    best, trials, draws = None,0,0
    while time.monotonic()<deadline and (attempts is None or draws<attempts):
        draws += 1
        p = rng.choice(candidates)
        ops = []
        for i in range(2):
            x = ((rng.randrange(4),rng.randrange(n))
                 if rng.random()<.9 else rng.choice(cells))
            ops.append((x,rng.randrange(4)))
        if rng.random()<.5:
            ops[0] = ((0,p[0]),1)
        if rng.random()<.5:
            ops[1] = ((2,p[1]),1)
        try:
            layout = Layout(n,p,ops)
        except ValueError:
            continue
        trials += 1
        result = layout.negotiate(rng,deadline=deadline,jitter=jitter)
        if result is None:
            continue
        score,nets = result
        if best is None or score<tuple(best["score"]):
            best = {"score":score,"ports":p,"operations":ops,
                    "networks":[list(net.items()) for net in nets]}
        if score[0]==0:
            return {"status":"sat","ports":p,"operations":ops,
                    "grid":layout.grid(nets),"trials":trials}
    return {"status":"unknown","trials":trials,"best":best}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size",type=int,default=11)
    parser.add_argument("--seed",type=int,default=0)
    parser.add_argument("--seconds",type=float,default=15)
    parser.add_argument("--attempts",type=int)
    parser.add_argument("--jitter",type=float,default=0)
    parser.add_argument("--ports",type=int,nargs=3)
    parser.add_argument("--ops",type=int,nargs=6,
                        metavar=("R1","C1","M1","R2","C2","M2"))
    parser.add_argument("--extra",type=int)
    args = parser.parse_args()
    if args.ports or args.ops:
        if not args.ports or not args.ops:
            parser.error("--ports and --ops must be supplied together")
        r,c,m,s,t,k = args.ops
        layout = Layout(args.size,args.ports,(((r,c),m),((s,t),k)))
        result = layout.pack(args.seconds,args.extra)
    else:
        if not args.seconds and args.attempts is None:
            parser.error("provide a time or attempt budget")
        result = search(args.size,args.seed,args.seconds,args.attempts,args.jitter)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return {"sat":0,"unsat":1,"unknown":2}[result["status"]]


if __name__=="__main__":
    raise SystemExit(main())
