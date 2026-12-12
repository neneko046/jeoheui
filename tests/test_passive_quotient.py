import importlib.util
import unittest

import template
from passive_quotient import Quotient
from passive_search import trace, verify


class QuotientTests(unittest.TestCase):
    def test_orbits_and_reference_size(self):
        self.assertEqual(len(Quotient(11).reps), 30)
        self.assertEqual(len(Quotient(12).reps), 36)
        cells = set()
        for d in range(4):
            for p in range(3):
                for rev in ((False, True) if p < 2 else (False,)):
                    _, _, path = trace(template.template_default, (1,3,5),
                                       d, p, rev)
                    cells.update(path)
        self.assertEqual(len(cells), 132)

    @unittest.skipUnless(importlib.util.find_spec("z3"), "optional z3-solver")
    def test_pinned_reference_both_modes(self):
        for ranks in (False, True):
            with self.subTest(ranks=ranks):
                problem = Quotient(12, (1,3,5), ranks=ranks,
                                   fixed=template.template_default)
                status, result = problem.solve(10000)
                self.assertEqual(status, "sat", result)
                self.assertEqual(result["grid"], template.template_default)
                verify(result["grid"], result["ports"])

    def test_center_fixed_filler(self):
        q = Quotient(11)
        self.assertEqual(q.canon[5,5], (None,0))
        self.assertEqual(q.kind((5,5)), "(_ bv0 3)")

    @unittest.skipUnless(importlib.util.find_spec("z3"), "optional z3-solver")
    def test_lazy_clause_reparse(self):
        # The lazy path uses the same symbol declarations on each parser
        # invocation. Check that a new clause constrains the existing model.
        import z3
        q = Quotient(12, (1,3,5), fixed=template.template_default)
        solver = z3.SolverFor("QF_BV")
        solver.from_string(q.encoding())
        self.assertEqual(solver.check(), z3.sat)
        declarations = "\n".join(s for s in q.lines
                                 if s.startswith("(declare-fun"))
        solver.from_string(declarations + "\n(assert (= p0 (_ bv2 4)))")
        self.assertEqual(solver.check(), z3.unsat)
