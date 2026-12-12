import unittest
from collections import Counter

import template
from passive_search import trace
from passive_asymmetric import Layout, expand_seed, repair_encoding


class AsymmetricTests(unittest.TestCase):
    def test_expand_reference(self):
        canonical=[{} for _ in range(5)]
        for p in range(3):
            for rev in ((False,True) if p<2 else (False,)):
                dest,ops,path=trace(template.template_default,(1,3,5),
                                    2 if rev else 0,p,rev)
                if p<2:
                    i=path.index(ops[0])
                    if not rev:
                        canonical[p].update(zip(path[:i],path[1:i+1]))
                    j=2 if p==0 else 4
                    path=path[i+1:]
                else:
                    j=3
                canonical[j].update(zip(path,path[1:]+[dest]))
        seed={"operations":[((0,1),1),((2,3),1)],
              "networks":[list(net.items()) for net in canonical]}
        ops,nets=expand_seed(12,seed)
        layout=Layout(12,(1,3,5),ops)
        self.assertEqual(layout.grid(nets),template.template_default)
        self.assertEqual(len(set(x for net in nets for x in net))+8,132)

    def test_center_and_terminal_layout(self):
        ops,_=expand_seed(11,{"operations":[((0,1),1),((2,4),1)],
                              "networks":[[] for _ in range(5)]})
        layout=Layout(11,(1,4,3),ops)
        self.assertIn((5,5),layout.cells)
        self.assertEqual(len(layout.networks),20)
        self.assertEqual(len(layout.cells),121)

    def test_repair_freezes_outside_conflict(self):
        data={"ports":[1,4,3],"operations":[],"networks":[
            [[[5,5],[5,6]]], [[[5,5],[5,4]]]]}
        text,conflicts,fixed=repair_encoding(data,1,1000)
        self.assertEqual(conflicts,[(5,5)])
        self.assertEqual(fixed,116)
        self.assertIn("(assert (= r_0_0 (_ bv0 5)))",text)
