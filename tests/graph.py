"""Independent finite control graph for Aheui (Python 3.9+).

The graph abstracts storage values, not instruction identities. It explores
both possible outcomes of every potentially reversing instruction.
"""

from __future__ import annotations

import re
from collections import deque
from dataclasses import dataclass
from typing import Literal

ABSOLUTE = {
    0: (0, 1),
    2: (0, 2),
    4: (0, -1),
    6: (0, -2),
    8: (-1, 0),
    12: (-2, 0),
    13: (1, 0),
    17: (2, 0),
}
REVERSIBLE = frozenset((2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 17))
NOP, HALT = 11, 18


@dataclass(frozen=True)
class Config:
    # Experimental geometry policies, not named interpreter emulations.
    horizontal: Literal["row", "rectangular"] = "row"
    vertical: Literal["column", "rectangular"] = "column"
    overshoot: Literal["edge", "modulo"] = "edge"
    newline: Literal["universal", "lf", "crlf"] = "universal"
    trailing: Literal["keep", "one", "all"] = "one"
    leading: Literal["keep", "one", "all"] = "keep"

    def __post_init__(self) -> None:
        for value, choices in (
            (self.horizontal, ("row", "rectangular")),
            (self.vertical, ("column", "rectangular")),
            (self.overshoot, ("edge", "modulo")),
            (self.newline, ("universal", "lf", "crlf")),
            (self.trailing, ("keep", "one", "all")),
            (self.leading, ("keep", "one", "all")),
        ):
            if value not in choices:
                raise ValueError("Invalid policy: " + value)


def parse(text: str, config: Config = Config()) -> tuple[str, ...]:
    patterns = {"universal": r"\r\n|\n|\r", "lf": r"\n", "crlf": r"\r?\n"}
    rows = re.split(patterns[config.newline], text)
    for end, mode in ((-1, config.trailing), (0, config.leading)):
        while rows and rows[end] == "" and mode != "keep":
            rows.pop(end)
            if mode == "one":
                break
    if not rows or not any(rows):
        raise ValueError("Empty code space has no defined entry in this model")
    return tuple(rows)


def decompose(ch: str | None) -> tuple[int, int, int] | None:
    if ch is None or not 0xAC00 <= ord(ch) <= 0xD7A3:
        return None
    n = ord(ch) - 0xAC00
    return n // 588, n // 28 % 21, n % 28


@dataclass(frozen=True)
class State:
    row: int
    col: int
    dr: int
    dc: int


@dataclass(frozen=True)
class Edge:
    target: State
    delta: tuple[int, int]
    wrapped: bool


@dataclass
class Node:
    char: str | None
    instruction: tuple[int, int, int] | None
    edges: dict[str, Edge]

    @property
    def label(self) -> tuple[int, int] | None:
        if self.instruction is None or self.instruction[0] == NOP:
            return None
        initial, _, final = self.instruction
        # Deliberately preserve even unused final consonants and reserved
        # initials: stricter than behavioral equivalence, useful for Jeoheui.
        return initial, final


class Graph:
    def __init__(self, text: str, config: Config = Config()) -> None:
        self.config = config
        self.rows = parse(text, config)
        self.height = len(self.rows)
        self.width = max(map(len, self.rows))
        self.entry = State(0, 0, 1, 0)
        self.nodes: dict[State, Node] = {}
        self._columns: list[tuple[int, int]] = []
        for c in range(self.width):
            existing = [r for r, row in enumerate(self.rows) if c < len(row)]
            self._columns.append((existing[0], existing[-1]))
        self._build()

    def char_at(self, s: State) -> str | None:
        row = self.rows[s.row]
        return row[s.col] if s.col < len(row) else None

    def move(self, s: State, dr: int, dc: int) -> Edge:
        # Missing cells within an extent are virtual comments. Empty rows
        # have a rectangular fallback; this is an explicit model convention.
        if dc:
            lo = 0
            hi = (len(self.rows[s.row]) or self.width) - 1
            if self.config.horizontal == "rectangular":
                hi = self.width - 1
            value = s.col + dc
        else:
            lo, hi = self._columns[s.col]
            if self.config.vertical == "rectangular":
                lo, hi = 0, self.height - 1
            value = s.row + dr
        wrapped = not lo <= value <= hi
        if wrapped:
            if self.config.overshoot == "modulo":
                value = lo + (value - lo) % (hi - lo + 1)
            else:
                value = hi if value < lo else lo
        t = State(s.row, value, dr, dc) if dc else State(value, s.col, dr, dc)
        return Edge(t, (dr, dc), wrapped)

    def node(self, s: State) -> Node:
        ch = self.char_at(s)
        ins = decompose(ch)
        dr, dc = s.dr, s.dc
        if ins:
            initial, vowel, _ = ins
            if initial == HALT:
                return Node(ch, ins, {})
            if vowel in ABSOLUTE:
                dr, dc = ABSOLUTE[vowel]
            elif vowel == 18:
                dr = -dr
            elif vowel == 19:
                dr, dc = -dr, -dc
            elif vowel == 20:
                dc = -dc
        edges = {"normal": self.move(s, dr, dc)}
        if ins and ins[0] in REVERSIBLE:
            edges["reverse"] = self.move(s, -dr, -dc)
        return Node(ch, ins, edges)

    def _build(self) -> None:
        pending = [self.entry]
        while pending:
            s = pending.pop()
            if s in self.nodes:
                continue
            node = self.nodes[s] = self.node(s)
            pending.extend(e.target for e in node.edges.values())

    def resolve(self, s: State) -> tuple[State | None, tuple[State, ...]]:
        """Return (observable state or None for divergence, silent path)."""
        seen: set[State] = set()
        path: list[State] = []
        while self.nodes[s].label is None:
            if s in seen:
                return None, tuple(path + [s])
            seen.add(s)
            path.append(s)
            s = self.nodes[s].edges["normal"].target
        return s, tuple(path)


@dataclass
class Comparison:
    equivalent: bool
    reason: str = ""
    outcomes: tuple[str, ...] = ()
    source_state: State | None = None
    target_state: State | None = None
    source_path: tuple[State, ...] = ()
    target_path: tuple[State, ...] = ()


def compare(source: Graph, target: Graph) -> Comparison:
    """Divergence-sensitive comparison after contracting inert paths.

    BFS returns a shortest abstract distinguishing branch sequence.
    Abstract outcomes need not be feasible for concrete storage contents.
    A pass is sufficient under shared computational semantics; a failure
    is not necessarily a concrete behavioral counterexample.
    """
    pending: deque[tuple[State, State, tuple[str, ...]]] = deque(
        [(source.entry, target.entry, ())]
    )
    seen: set[tuple[State | None, State | None]] = set()
    while pending:
        source_entry, target_entry, history = pending.popleft()
        s, sp = source.resolve(source_entry)
        t, tp = target.resolve(target_entry)
        if (s, t) in seen:
            continue
        seen.add((s, t))

        if s is None or t is None:
            if s != t:
                return Comparison(
                    False, "silent divergence mismatch", history, s, t, sp, tp
                )
            continue
        a, b = source.nodes[s], target.nodes[t]
        if a.label != b.label:
            return Comparison(
                False,
                f"instruction mismatch: {a.label!r} != {b.label!r}",
                history,
                s,
                t,
                sp,
                tp,
            )
        if a.edges.keys() != b.edges.keys():
            return Comparison(False, "branch outcome mismatch", history, s, t, sp, tp)
        for outcome in a.edges:
            pending.append(
                (a.edges[outcome].target, b.edges[outcome].target, history + (outcome,))
            )
    return Comparison(True)
