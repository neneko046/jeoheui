"""Coordinate-based source dialects supported by candidate compiler options.

These eight configurations describe ordinary interval geometry; they are
not claims about real interpreter implementations. The Graph oracle does
not depend on this module, compiler templates or the logical phase model.
"""
from itertools import product
from io import StringIO

import compiler
from graph import Config, Graph, compare
from validate import validate


def geometry_configs():
    return tuple(Config(horizontal=h, vertical=v, overshoot=o)
                 for h, v, o in product(("row", "rectangular"),
                                         ("column", "rectangular"),
                                         ("edge", "modulo")))


def compiler_options(config):
    """Translate a coordinate-based source configuration to compiler flags."""
    kinds = {(True, True): "nop", (False, True): "nop_ignored_h",
             (True, False): "nop_ignored_v", (False, False): "nop_ignored"}
    pattern = tuple(tuple(kinds[
        (config.horizontal == "rectangular" or h == 1,
         config.vertical == "rectangular" or v == 1)]
                          for h in range(3)) for v in range(3))
    separators = {"universal": ("\r\n", "\n", "\r"), "lf": ("\n",),
                  "crlf": ("\r\n", "\n")}
    trim = {"keep": 0, "one": 1, "all": -1}
    return dict(nop_pattern=pattern, naive_border=config.overshoot == "modulo",
                newline_in=separators[config.newline],
                remove_trailing_newline=trim[config.trailing],
                remove_leading_newline=trim[config.leading])


def compile_for(text, config, filler="ㅇ", *, construction=12):
    out = StringIO()
    compiler.compile(text, out, nop_character=filler, construction=construction,
                     **compiler_options(config))
    # The compiler emits a final delimiter. Remove exactly that delimiter
    # so a target preserving terminal empty lines sees the same rectangle.
    return out.getvalue().removesuffix("\n")


def expected_shape(graph, construction=12):
    if construction not in (9, "9x10", "9x11", 10, 11, 12):
        raise ValueError("construction must be 9, 9x10, 9x11, 10, 11 or 12")
    th,tw,bh,bw = {9:(9,9,4,4), "9x10":(9,10,4,4), "9x11":(9,11,4,4), 10:(10,10,4,5),
                   11:(11,11,4,4), 12:(12,12,1,1)}[construction]
    return (th * graph.height + bh,
            tw * graph.width + bw)


def check_pair(text, source_config, target_config, *, construction=12):
    """Return comparison and structural violations for a specific pair."""
    expected = Graph(text, source_config)
    actual = Graph(compile_for(text, source_config, construction=construction), target_config)
    return compare(expected, actual), validate(
        actual, expected_shape=expected_shape(expected, construction))


def check_matrix(text, source_configs=None, target_configs=None, *, construction=12):
    """Yield failed pairs only; success means the iterator is exhausted."""
    if source_configs is None:
        source_configs = geometry_configs()
    if target_configs is None:
        target_configs = geometry_configs()
    target_configs = tuple(target_configs)
    for source_config in source_configs:
        expected = Graph(text, source_config)
        output = compile_for(text, source_config, construction=construction)
        for target_config in target_configs:
            actual = Graph(output, target_config)
            result = compare(expected, actual)
            violations = validate(actual, expected_shape=expected_shape(expected, construction))
            if not result.equivalent or violations:
                yield source_config, target_config, result, violations
