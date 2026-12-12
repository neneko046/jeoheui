import unittest
import importlib.util

import template
from passive_search import verify, reflect, solve


class PassiveSearchTests(unittest.TestCase):
    def test_reference_and_reflections(self):
        ports=(1,3,5)
        passive=template.template_default
        self.assertEqual(len(verify(passive,ports)),8)
        for directions,expected in (((0,2),template.template_eu),
                                    ((1,3),template.template_i),
                                    ((0,1,2,3),template.template_ui)):
            self.assertEqual(reflect(passive,ports,directions),expected)

    @unittest.skipUnless(importlib.util.find_spec('z3'), 'optional z3-solver not installed')
    def test_solver_accepts_reference(self):
        status,result=solve(12,template.template_default,(1,3,5),timeout=30000)
        self.assertEqual(status,'sat',result)
        self.assertEqual(result['ports'],(1,3,5))
        verify(result['grid'],result['ports'])
