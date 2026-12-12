"""Verify the compact construction through the existing public API and oracles."""
import io
import unittest
from itertools import product
from pathlib import Path

import compiler
import jeoheui_11x11_compact as compact
from fuzz import programs, syllable
from geometry import geometry_configs, compile_for, check_matrix, expected_shape
from graph import Config, Graph, compare
from logical import LogicalGraph, PADDING
from validate import validate


class CompactTests(unittest.TestCase):
    construction = 11

    def test_local_contracts(self):
        self.assertEqual(compact.verify(self.construction), {
            "local_tile_contracts": 288, "seams": 12,
            "border_contracts": 624, "startup_contracts": 24,
        })

    def test_existing_api_default_and_compact(self):
        for construction, shape in ((12,(13,13)), (11,(15,15)), (10,(14,15)), ("9x11",(13,15)), ("9x10",(13,14)), (9,(13,13))):
            output=compile_for("하", Config(), construction=construction)
            g=Graph(output)
            self.assertEqual((g.height,g.width),shape)
            self.assertTrue(compare(Graph("하"),g).equivalent)
        self.assertEqual(compile_for("하", Config()),
                         compile_for("하", Config(), construction=12))
        with self.assertRaises(ValueError):
            compiler.compile("하", io.StringIO(), construction=8)

    def test_geometry_matrix(self):
        fixtures = ["하", "x", "뷰\n박\nx", "\n뷰하", "유\n\n하",
                    "뱌x차\n차\nx야하아\n우x", "아차야\n하",
                    "아우\n차\n하희", "아빠\nx\n하하\nx"]
        fixtures.extend(syllable(i,v) for i,v in product((11,14,18),range(21)))
        for a,b in product("아야우유희차박x",repeat=2):
            fixtures.extend((a+b,a+"\n"+b))
        fixtures.extend(programs(20261212,100))
        fixtures.append((Path(__file__).resolve().parents[1] /
                         "hello.in.aheui").read_text(encoding="utf-8"))
        for text in fixtures:
            with self.subTest(text=text):
                self.assertIsNone(next(check_matrix(text, construction=self.construction),None))

    def test_synthetic_padding_patterns(self):
        text="뱌x차\n차\nx야하아\n우x"
        for center,top,middle,bottom in product(PADDING,repeat=4):
            pattern=(("nop","nop",top),("nop",center,middle),
                     ("nop","nop",bottom))
            for naive in (False,True):
                logical=LogicalGraph(text,pattern,naive)
                out=io.StringIO()
                compiler.compile(text,out,construction=self.construction,nop_pattern=pattern,
                                 naive_border=naive)
                for target in (Config(),Config(horizontal="rectangular",
                                               vertical="rectangular",
                                               overshoot="modulo")):
                    actual=Graph(out.getvalue(),target)
                    result=compare(logical,actual)
                    self.assertTrue(result.equivalent,(pattern,naive,result))
                    self.assertEqual(validate(actual,expected_shape=expected_shape(logical,self.construction)),[])

    def test_filler(self):
        text="뷰\n박\nx"
        for config in geometry_configs():
            default=compile_for(text,config,construction=self.construction)
            mask={(r,c) for r,row in enumerate(default.splitlines())
                  for c,ch in enumerate(row) if ch=="ㅇ"}
            self.assertTrue(mask)
            for filler in ("하","아","x"):
                actual=Graph(compile_for(text,config,filler,construction=self.construction))
                self.assertTrue(compare(Graph(text,config),actual).equivalent)
                self.assertEqual(validate(actual,filler_mask=mask,
                                           expected_shape=expected_shape(Graph(text,config),self.construction)),[])

    def test_parsing_and_serialization(self):
        for newline,text in (("universal","\r\n박하\r\n\r\n"),
                             ("lf","\n박하\n\n"),
                             ("crlf","\r\n박하\r\n\r\n")):
            for leading,trailing in product(("keep","one","all"),repeat=2):
                config=Config(horizontal="rectangular",vertical="rectangular",
                              newline=newline,leading=leading,trailing=trailing)
                source=Graph(text,config)
                output=compile_for(text,config,construction=self.construction)
                target=Graph(output,Config(trailing="keep"))
                self.assertEqual((target.height,target.width),expected_shape(source,self.construction))
                self.assertTrue(compare(source,target).equivalent)
        out=io.StringIO()
        compiler.compile("하",out,construction=self.construction,newline_out="\r\n")
        self.assertEqual(out.getvalue().count("\r\n"),expected_shape(Graph("하"),self.construction)[0])
        self.assertTrue(out.getvalue().endswith("\r\n"))

    def test_empty_input_convention(self):
        # The coordinate oracle excludes empty code spaces. The compact
        # compiler emits an inert carrier instead of claiming equivalence.
        for text in ("","\n","\n\n","\r\n\r\n"):
            output=compact.compile_text(text,construction=self.construction)
            target=Graph(output)
            self.assertIsNone(target.resolve(target.entry)[0])
            self.assertEqual(validate(target),[])


class Compact10Tests(CompactTests):
    construction = 10


class Compact9x11Tests(CompactTests):
    construction = "9x11"


class Compact9x10Tests(CompactTests):
    construction = "9x10"


class Compact9Tests(CompactTests):
    construction = 9
