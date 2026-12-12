import json
import unittest
from pathlib import Path
from small_grid_exact import solve, verify_witness

CASES = json.loads((Path(__file__).resolve().parents[1] /
                    "small_grid_terminals.json").read_text())


class ExactPackingTests(unittest.TestCase):
    def test_positive_control(self):
        result=solve(CASES["reference9"],9,9,seconds=45,capacity=78)
        self.assertEqual(result["status"],"sat",result)
        grid=verify_witness(result,9,9)
        self.assertEqual(sum(ch!="ㅇ" for row in grid for ch in row),78)

    def test_fixed_8x10_layouts(self):
        for name in ("first8x10","second8x10","third8x10"):
            with self.subTest(name=name):
                result=solve(CASES[name],8,10,seconds=45)
                self.assertEqual(result["status"],"unsat packing",result)

    def test_capacity_rejection(self):
        result=solve(CASES["best8x9"],8,9,seconds=45)
        self.assertEqual(result["status"],"unsat capacity",result)
