import unittest
from collections import Counter

import template
from passive_search import trace
from passive_topology import Layout


class TopologyTests(unittest.TestCase):
    def test_reference_reconstruction(self):
        layout = Layout(12,(1,3,5),(((0,1),1),((2,3),1)))
        networks = [{} for _ in range(5)]
        for p in range(3):
            for rev in ((False,True) if p<2 else (False,)):
                d = 2 if rev else 0
                dest,ops,path = trace(template.template_default,(1,3,5),d,p,rev)
                if p<2:
                    i = path.index(ops[0])
                    if not rev:
                        networks[p].update(zip(path[:i],path[1:i+1]))
                    j = 2 if p==0 else 4
                    path = path[i+1:]
                else:
                    j = 3
                networks[j].update(zip(path,path[1:]+[dest]))
        self.assertEqual(layout.grid(networks),template.template_default)
        occupied = Counter(layout.orbits[x] for net in networks for x in net)
        self.assertEqual(sum(occupied.values())+2,33)
        self.assertEqual(max(occupied.values()),1)

    def test_small_path_pool(self):
        layout = Layout(11,(1,4,3),(((2,0),0),((2,4),1)))
        self.assertFalse(layout.pool(0,1,float("inf")))
        self.assertTrue(layout.pool(0,2,float("inf")))
        self.assertTrue(layout.pool(1,1,float("inf")))

    def test_bad_terminals(self):
        with self.assertRaises(ValueError):
            Layout(11,(1,4,3),(((2,0),0),((2,0),1)))

    def test_timeout_distinguished(self):
        layout = Layout(11,(1,4,3),(((2,0),0),((2,4),1)))
        self.assertEqual(layout.pack(seconds=1e-9)["status"],"unknown")
