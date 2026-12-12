"""Structural checks, independent of compiler geometry."""
from dataclasses import dataclass
from graph import ABSOLUTE, NOP


@dataclass(frozen=True)
class Policy:
    explicit_momentum: bool = True
    no_comments: bool = True
    unreachable_filler: bool = True
    unit_computation: bool = True
    unit_wrap: bool = True
    rectangular: bool = True
    isolated_computation: bool = True
    no_reverse_edges: bool = False
    unique_operation_entry: bool = False


def validate(graph, policy=Policy(), filler_mask=None, filler_char="ㅇ",
             expected_shape=None):
    """Return (rule, state/detail) violations.

    Supply the compiler's designated filler coordinates when available.
    The character fallback is valid only when the marker is unambiguous.
    No constraints are placed on internal tile crossing speed.
    """
    errors = set()
    def report(rule, detail):
        errors.add((rule, detail))
    if policy.rectangular and any(len(r) != graph.width for r in graph.rows):
        report("rectangular", None)
    if expected_shape is not None and expected_shape != (graph.height, graph.width):
        report("shape", (graph.height, graph.width))
    transitions, entries = set(), {}
    for s, node in graph.nodes.items():
        pos = (s.row, s.col)
        ins = node.instruction
        if policy.unreachable_filler and (
            pos in filler_mask if filler_mask is not None else
            filler_char is not None and node.char == filler_char
        ):
            report("reachable filler", s)
        if ins is None:
            if policy.no_comments:
                report("executed comment", s)
            if policy.explicit_momentum:
                report("implicit momentum", s)
        else:
            initial, vowel, _ = ins
            if policy.explicit_momentum and vowel not in ABSOLUTE:
                report("implicit momentum", s)
            if initial != NOP:
                entries.setdefault(pos, set()).add((s.dr, s.dc))
                if policy.unit_computation and vowel not in (0, 4, 8, 13):
                    report("non-unit computation", s)
        for edge in node.edges.values():
            t = edge.target
            dest = (t.row, t.col)
            transitions.add((pos, dest))
            if policy.unit_wrap and edge.wrapped and sum(map(abs, edge.delta)) != 1:
                report("non-unit global wrap", s)
            if (policy.isolated_computation and node.label is not None
                    and graph.nodes[t].label is not None):
                report("adjacent computation", s)
    if policy.no_reverse_edges:
        for a, b in transitions:
            if (b, a) in transitions:
                report("reverse edge", (a, b))
    if policy.unique_operation_entry:
        for pos, vectors in entries.items():
            if len(vectors) > 1:
                report("ambiguous operation entry", pos)
    return sorted(errors, key=repr)


def verify_matrix(source, output, source_config, target_configs,
                  policy=Policy(), **validation_options):
    """Check one chosen source interpretation against every target policy."""
    from graph import Graph, compare
    original = Graph(source, source_config)
    results = {}
    for config in target_configs:
        target = Graph(output, config)
        results[config] = (compare(original, target),
                           validate(target, policy, **validation_options))
    return results
