import json
import unittest
from pathlib import Path
from research.supertile_weighted import certificate
from research.supertile_relaxed import bound
from research.supertile_alternating_bound import bounds

ROOT=Path(__file__).resolve().parents[1]/"research"


class ContinuedSupertileTests(unittest.TestCase):
    def test_saved_weighted_cases(self):
        cases=json.loads((ROOT/"supertile_weighted_round2.json").read_text())
        for name,case in cases.items():
            with self.subTest(name=name):
                self.assertEqual(bound(case["n"],case["ops"]),
                                 (case["free"],case["unweighted"]))
                self.assertEqual(certificate(case),case["bound"])
                self.assertGreater(case["bound"],289*case["scale"])

    def test_alternating_partition(self):
        case=json.loads((ROOT/"supertile_alternating_case.json").read_text())
        result=bounds(case["layout"])
        self.assertEqual(result,[74,73,72,79])
        self.assertEqual(sum(max(0,a-b) for a,b in zip(result,(64,72,72,81))),11)
