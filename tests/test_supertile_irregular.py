import unittest
from research.supertile_irregular import load, bound, verify_variants

class IrregularSupertileTests(unittest.TestCase):
    def test_variants(self):
        r=verify_variants(load())
        self.assertEqual(r["passive_contracts"],80)
        self.assertEqual(r["region_sizes"],[78,79,80,77])
        self.assertEqual(r["expanded_sizes"],[80,80,84,80])
        self.assertEqual(r["variants"],42)
        self.assertEqual(r["variant_contracts"],760)
        self.assertEqual(r["kinds"],{"absolute":32,"nop":4,"nop_ignored_h":4,"nop_ignored_v":2})

    def test_bounds(self):
        for name,c in load()["layouts"].items():
            with self.subTest(name=name):
                self.assertEqual(bound(c),tuple(c["bound"]))
