"""Factored quarter-turn quotient, with optional lazy cycle elimination.

This deliberately searches only rotationally symmetric physical tiles.
The unrestricted passive_search.py encoding remains available.
"""
import argparse
from itertools import product, combinations
import json
import time

from passive_search import (
    MOVES, ROUTING, OPERATIONS, rotate, verify, reflect,
    bv, eq, AND, OR, imp,
)


def NOT(a):
    return "(not " + a + ")"


class Quotient:
    """One representative per quarter-turn orbit.

    Each representative has a three-bit kind (filler, pre1/2, op1/2,
    post1/2/3), two-bit logical direction and three-bit physical move.
    Rotation changes only the directions, not the kind. The fixed
    center of an odd-sized tile must be filler in this search class.
    """
    def __init__(self, n, ports=None, border=False, ranks=False,
                 predecessors=True, fixed=None, guided=0):
        if n < 8:
            raise ValueError("at least eight cells for this interface")
        self.n, self.ranks = n, ranks
        self.reps, self.canon = [], {}
        self.lines = ["(set-logic QF_BV)"]
        self.pb, self.rb = n.bit_length(), (n*n).bit_length()
        for x in product(range(n), repeat=2):
            if x in self.canon:
                continue
            orbit = [rotate(n, x, d) for d in range(4)]
            if len(set(orbit)) == 1:
                self.canon[x] = (None, 0)
                continue
            i = len(self.reps)
            self.reps.append(x)
            for d, y in enumerate(orbit):
                self.canon[y] = (i, d)

        def P(v): return bv(v, self.pb)
        def K(v): return bv(v, 3)
        def D(v): return bv(v, 2)

        for p in range(3):
            self.decl(f"p{p}", self.pb)
            self.add(f"(bvuge p{p} {P(1)})")
            self.add(f"(bvule p{p} {P(n-2)})")
            if ports is not None:
                self.add(eq(f"p{p}", P(ports[p])))
        lanes = [f"p{p}" for p in range(3)]
        lanes += [f"(bvsub {P(n-1)} p{p})" for p in range(3)]
        self.add("(distinct " + " ".join(lanes) + ")")
        if border:
            # Same sufficient heuristic as passive_search, not a full
            # border compatibility proof.
            self.add(eq("p0", P(1)))
            self.add(OR(*(eq("p2", f"(bvadd p1 {P(i % (1<<self.pb))})")
                          for i in (-2, -1, 1, 2))))

        for i, x in enumerate(self.reps):
            self.decl(f"t{i}", 3)
            self.decl(f"d{i}", 2)
            self.decl(f"m{i}", 3)
            if ranks:
                self.decl(f"k{i}", self.rb)
            if fixed is not None:
                ch = fixed[x[0]][x[1]]
                t = f"t{i}"
                if ch in OPERATIONS:
                    self.add(AND(OR(eq(t, K(3)), eq(t, K(4))),
                                 eq(f"m{i}", K(OPERATIONS.index(ch)))))
                elif ch in ROUTING:
                    self.add(AND(NOT(OR(eq(t, K(3)), eq(t, K(4)))),
                                 eq(f"m{i}", K(ROUTING.index(ch)))))
                else:
                    self.add(eq(t, K(0)))

        # One operation orbit per executing phase. Every valid passive
        # template has eight distinct reachable operations; superfluous
        # disconnected operation cells can be removed.
        for typ in (3, 4):
            literals = [eq(f"t{i}", K(typ)) for i in range(len(self.reps))]
            self.add(OR(*literals))
            for a, b in combinations(literals, 2):
                self.add(NOT(AND(a, b)))

        for x in self.reps:
            r, c = x
            t, d = self.kind(x), self.direction(x)
            choices = []
            for m, (dr, dc) in enumerate(MOVES):
                y, back = (r+dr, c+dc), (r-dr, c-dc)
                allowed = []
                if y in self.canon:
                    u, e = self.kind(y), self.direction(y)
                    allowed.append(AND(
                        OR(eq(t, K(1)), eq(t, K(2))),
                        OR(eq(u, t), eq(u, f"(bvadd {t} {K(2)})")),
                        eq(d, e), self.lower(x, y)))
                    allowed.append(AND(
                        f"(bvuge {t} {K(5)})", eq(t, u), eq(d, e),
                        self.lower(x, y)))
                    if m < 4 and back in self.canon:
                        b, f = self.kind(back), self.direction(back)
                        allowed.append(AND(
                            OR(AND(eq(t, K(3)), eq(u, K(5))),
                               AND(eq(t, K(4)), eq(u, K(7)))),
                            eq(u, b), eq(d, e),
                            eq(f, f"(bvadd {d} {D(2)})")))
                else:
                    for p, j in product(range(3), range(1, n-1)):
                        if y == rotate(n, (n, j), m % 4):
                            allowed.append(AND(eq(t, K(5+p)),
                                               eq(d, D(m%4)),
                                               eq(f"p{p}", P(j))))
                choices.append(AND(self.move(x, m), OR(*allowed)))
            self.add(OR(eq(t, K(0)), *choices))

        for d, p, j in product(range(4), range(3), range(1, n-1)):
            x = rotate(n, (0, j), d)
            t = self.kind(x)
            wanted = (OR(eq(t, K(1+p)), eq(t, K(3+p)))
                      if p < 2 else eq(t, K(6)))
            self.add(imp(eq(f"p{p}", P(j)),
                         AND(eq(self.direction(x), D(d)), wanted)))

        if predecessors:
            for x in self.reps:
                r, c = x
                incoming = []
                for d, p, j in product(range(4), range(3), range(1, n-1)):
                    if x == rotate(n, (0, j), d):
                        incoming.append(eq(f"p{p}", P(j)))
                for m, (dr, dc) in enumerate(MOVES):
                    y = r-dr, c-dc
                    if y not in self.canon:
                        continue
                    t = self.kind(y)
                    incoming.append(AND(NOT(eq(t, K(0))), self.move(y, m)))
                    if m < 4:
                        incoming.append(AND(
                            OR(eq(t, K(3)), eq(t, K(4))),
                            self.move(y, (m+2)%4)))
                self.add(imp(NOT(eq(self.kind(x), K(0))), OR(*incoming)))

        # Optional reference-guided hypotheses, not necessary contracts.
        for j in range(1, n-1):
            if guided >= 1:
                x = (0, j)
                self.add(imp(eq("p0", P(j)), AND(eq(self.kind(x), K(3)),
                         eq(self.direction(x), D(0)), self.move(x, 1))))
            if guided >= 2:
                x = (2, j)
                self.add(imp(eq("p1", P(j)), AND(eq(self.kind(x), K(4)),
                         eq(self.direction(x), D(0)), self.move(x, 1))))

    def decl(self, name, bits):
        self.lines.append(f"(declare-fun {name} () (_ BitVec {bits}))")

    def add(self, expr):
        self.lines.append("(assert " + expr + ")")

    def kind(self, x):
        i, _ = self.canon[x]
        return bv(0, 3) if i is None else f"t{i}"

    def direction(self, x):
        i, k = self.canon[x]
        return bv(0, 2) if i is None else f"(bvadd d{i} {bv(k,2)})"

    def move(self, x, m):
        i, k = self.canon[x]
        return "false" if i is None else eq(f"m{i}", bv((m//4)*4+(m-k)%4, 3))

    def lower(self, x, y):
        if not self.ranks:
            return "true"
        i, _ = self.canon[x]
        j, _ = self.canon[y]
        return "false" if j is None else f"(bvugt k{i} k{j})"

    def encoding(self):
        return "\n".join(self.lines) + "\n"

    def decode(self, values):
        grid, kinds, moves = [], {}, {}
        for r in range(self.n):
            row = ""
            for c in range(self.n):
                i, k = self.canon[r, c]
                t = 0 if i is None else values[f"t{i}"]
                m = 0 if i is None else values[f"m{i}"]
                m = (m//4)*4+(m+k)%4
                row += ("ㅇ" if not t else OPERATIONS[m] if t in (3,4)
                        else ROUTING[m])
                kinds[r,c], moves[r,c] = t, m
            grid.append(row)
        return tuple(values[f"p{p}"] for p in range(3)), grid, kinds, moves

    def cycle_clauses(self, ports, kinds, moves):
        """Block reachable cycles, not complete candidate assignments.

        Include cell kinds in the blocking clause so removing an unused
        cycle cell is not incorrectly forbidden. Noncyclic traces are
        subsequently checked by the independent concrete verifier.
        """
        clauses = set()
        for d, p in product(range(4), range(3)):
            for rev in range(2 if p < 2 else 1):
                x = rotate(self.n, (0, ports[p]), d)
                path, seen = [], {}
                while x in self.canon:
                    if x in seen:
                        cycle = path[seen[x]:]
                        clauses.add(OR(*(NOT(AND(
                            eq(self.kind(y), bv(kinds[y],3)),
                            self.move(y, moves[y]))) for y in cycle)))
                        break
                    seen[x] = len(path)
                    path.append(x)
                    t, m = kinds[x], moves[x]
                    if not t:
                        raise ValueError("model reaches filler")
                    if t in (3,4):
                        m = (m+2*rev)%4
                    dr, dc = MOVES[m]
                    x = x[0]+dr, x[1]+dc
        return clauses

    def add_cycle_constraints(self, solver, clauses):
        # Parse in a fresh parser, then add ASTs to the existing solver.
        # Solver.from_string retains declarations on some Z3 versions.
        import z3
        declarations = "\n".join(s for s in self.lines
                                 if s.startswith("(declare-fun"))
        assertions = "\n".join("(assert " + clause + ")"
                               for clause in sorted(clauses))
        solver.add(z3.parse_smt2_string(declarations + "\n" + assertions,
                                        ctx=solver.ctx))

    def solve(self, timeout=20000, seed=0):
        import z3
        solver = z3.SolverFor("QF_BV")
        solver.set(random_seed=seed)
        solver.from_string(self.encoding())
        start = time.monotonic()
        rounds = 0
        while True:
            if timeout:
                remaining = int(timeout - 1000*(time.monotonic()-start))
                if remaining <= 0:
                    return "unknown", {"reason": "timeout", "rounds": rounds}
                solver.set(timeout=remaining)
            result = solver.check()
            rounds += 1
            if result != z3.sat:
                return str(result), {
                    "reason": solver.reason_unknown() if result == z3.unknown else "",
                    "rounds": rounds}
            model = solver.model()
            def get(name, bits):
                return model.eval(z3.BitVec(name, bits),
                                  model_completion=True).as_long()
            values = {f"p{p}": get(f"p{p}", self.pb) for p in range(3)}
            for i in range(len(self.reps)):
                for v, bits in (("t",3), ("d",2), ("m",3)):
                    values[f"{v}{i}"] = get(f"{v}{i}", bits)
            ports, grid, kinds, moves = self.decode(values)
            clauses = self.cycle_clauses(ports, kinds, moves)
            if clauses:
                self.add_cycle_constraints(solver, clauses)
                continue
            verify(grid, ports)
            for directions in ((0,2), (1,3), (0,1,2,3)):
                reflect(grid, ports, directions)
            return "sat", {"ports": ports, "grid": grid, "rounds": rounds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=11)
    parser.add_argument("--timeout", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ports", type=int, nargs=3)
    parser.add_argument("--border", action="store_true")
    parser.add_argument("--ranks", action="store_true")
    parser.add_argument("--no-predecessors", action="store_true")
    parser.add_argument("--guided", type=int, choices=(0,1,2), default=0)
    parser.add_argument("--reference", action="store_true")
    parser.add_argument("--emit")
    args = parser.parse_args()
    fixed = None
    if args.reference:
        from template import template_default
        fixed = template_default
    problem = Quotient(12 if fixed else args.size,
                       (1,3,5) if fixed else args.ports,
                       args.border, args.ranks, not args.no_predecessors,
                       fixed, args.guided)
    if args.emit:
        from pathlib import Path
        Path(args.emit).write_text(problem.encoding(), encoding="utf-8")
        return 0
    status, result = problem.solve(args.timeout, args.seed)
    print(json.dumps({"status": status, "representatives": len(problem.reps),
                      "result": result}, ensure_ascii=False, indent=2))
    return 0 if status == "sat" else 1 if status == "unsat" else 2


if __name__ == "__main__":
    raise SystemExit(main())
