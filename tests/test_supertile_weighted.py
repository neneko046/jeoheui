import json
import unittest
from pathlib import Path
from research.supertile_weighted import certificate
from research.supertile_relaxed import bound, reference

CASES = json.loads((Path(__file__).resolve().parents[1] /
                    "research/supertile_weighted_cases.json").read_text())


class WeightedCertificateTests(unittest.TestCase):
    def test_integer_rejection(self):
        for name,case in CASES.items():
            with self.subTest(name=name):
                self.assertEqual(bound(case["n"],case["ops"]),
                                 (case["free"],case["unweighted"]))
                self.assertEqual(certificate(case),case["bound"])
                self.assertGreater(case["bound"],case["scale"]*case["n"]**2)
                zero=dict(case,prices=[0]*(case["n"]**2))
                self.assertEqual(certificate(zero),case["scale"]*case["unweighted"])

    def test_positive_control(self):
        ops,grid=reference()
        case=dict(n=18,ops=ops,scale=1000,prices=[0]*324)
        self.assertLessEqual(certificate(case),312000)

    def test_negative_prices_rejected(self):
        case=dict(CASES["102"],prices=[-1]*289)
        with self.assertRaises(ValueError):
            certificate(case)
