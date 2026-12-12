import json
import unittest
from pathlib import Path
from research.supertile_relaxed import bound, candidate_score, reference, verify


class RelaxedSupertileTests(unittest.TestCase):
    def test_reference(self):
        ops,grid=reference()
        self.assertEqual(verify(18,ops,grid),(64,312))
        self.assertEqual(bound(18,ops),(296,296))

    def test_bounds(self):
        cases=json.loads((Path(__file__).resolve().parents[1] /
                          "research/supertile_relaxed_cases.json").read_text())
        for name,case in cases.items():
            with self.subTest(name=name):
                self.assertEqual(bound(case["n"],case["ops"]),
                                 tuple(case["bounds"]))
        case=cases["route16"]
        self.assertEqual(candidate_score(case["ops"],case["routes"]),(29,278))

    def test_wrong_winding(self):
        ops,grid=reference()
        bad=grid[:]
        # Cut a reachable routing cell to verify that missing routing is
        # rejected rather than accepting only the destination residue.
        q=next(i for i,k in enumerate(bad) if 0<=k<8)
        bad[q]=-1
        with self.assertRaises(AssertionError):
            verify(18,ops,bad)
