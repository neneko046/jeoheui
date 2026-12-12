import itertools
import unittest
import jeoheui_11x11_compact as compact
from small_grid_geometric import e1_min, speed2_pair_min, normal_min, passive_min, excluded


class GeometricBoundTests(unittest.TestCase):
    def test_eight_square(self):
        self.assertEqual(e1_min(8),5)
        self.assertEqual(speed2_pair_min(8),11)
        self.assertEqual(normal_min(8,8),64)
        self.assertEqual(passive_min(8,8),66)
        self.assertTrue(excluded(8,8))
        self.assertFalse(excluded(8,9))
        self.assertFalse(excluded(7,9))

    def test_verified_templates(self):
        for construction in (9,"9x10","9x11",10,11):
            with self.subTest(construction=construction):
                h,w,_,templates,_,starts,exits=compact._layout(construction)
                grid=templates["DEFAULT"]
                normal=set()
                all_paths=set()
                for d,p in starts:
                    start,_=starts[d,p]
                    target_phase={"E1":"E1","E2":"B","B":"E2"}[p]
                    for reverse in ((False,) if p=="B" else (False,True)):
                        end,v,ops,path=compact._walk(grid,start,reverse=reverse)
                        target=compact.REVERSE[d] if reverse else d
                        self.assertEqual(end,exits[target,target_phase][0])
                        self.assertEqual(len(ops),int(p!="B"))
                        if not reverse:
                            self.assertFalse(normal & path)
                            normal.update(path)
                        all_paths.update(path)
                self.assertGreaterEqual(len(normal),normal_min(h,w))
                self.assertGreaterEqual(len(all_paths),passive_min(h,w))
