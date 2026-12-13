"""Synthetic source semantics: a direction and a three-state movement phase.

This model never reads generated templates or physical coordinates. It
describes the configurable source geometry, not a named Aheui interpreter.
"""
from dataclasses import dataclass
from enum import Enum
from graph import Node, Edge, decompose, parse, Config, REVERSIBLE, HALT


class Phase(Enum):
    E1 = 1
    E2 = 2
    S2 = 3


DIRECTIONS = ((1, 0), (0, -1), (-1, 0), (0, 1))
VOWELS = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
# Values are (count horizontal, count vertical).
PADDING = {
    "nop": (True, True),
    "nop_ignored_h": (False, True),
    "nop_ignored_v": (True, False),
    "nop_ignored": (False, False),
}
DEFAULT_PATTERN = (
    ("nop_ignored", "nop_ignored_v", "nop_ignored"),
    ("nop_ignored_h", "nop", "nop_ignored_h"),
    ("nop_ignored", "nop_ignored_v", "nop_ignored"),
)


def count(phase):
    return {Phase.E1: Phase.E1, Phase.E2: Phase.S2,
            Phase.S2: Phase.E2}[phase]


def reverse(direction):
    return tuple(-x for x in direction)


def instruction_transition(vowel, direction, phase, reversed=False):
    """Return (direction, outgoing phase, executes original instruction)."""
    if phase == Phase.S2:
        return direction, Phase.E2, False
    v = VOWELS[vowel]
    for single, double, d in (("ㅏ", "ㅑ", (0, 1)), ("ㅓ", "ㅕ", (0, -1)),
                              ("ㅗ", "ㅛ", (-1, 0)), ("ㅜ", "ㅠ", (1, 0))):
        if v in (single, double):
            direction = d
            phase = Phase.E1 if v == single else Phase.E2
            break
    else:
        dr, dc = direction
        if v in "ㅡㅢ":
            dr = -dr
        if v in "ㅣㅢ":
            dc = -dc
        direction = dr, dc
    if reversed:
        direction = reverse(direction)
    return direction, count(phase), True


def padding_transition(kind, direction, phase):
    horizontal, vertical = PADDING[kind]
    consumes = horizontal if direction[1] else vertical
    return direction, count(phase) if consumes else phase, False


def boundary_transition(phase, naive=False):
    """Edge wrapping cancels a pending skip; naive wrapping retains it."""
    return Phase.E2 if not naive and phase == Phase.S2 else phase


@dataclass(frozen=True)
class LogicalState:
    row: int
    col: int
    direction: tuple
    phase: Phase


class LogicalGraph:
    """Graph-compatible oracle for arbitrary 3x3 padding policy matrices.

    Missing positions and actual non-Hangul characters are classified by
    relative row/column extents. The rectangular logical lattice is walked
    one position at a time, with phase changes dictated by abstract rules.
    """
    def __init__(self, text, pattern=DEFAULT_PATTERN, naive=False,
                 parse_config=Config()):
        if len(pattern) != 3 or any(len(row) != 3 for row in pattern):
            raise ValueError("Padding pattern must be 3x3")
        if any(kind not in PADDING for row in pattern for kind in row):
            raise ValueError("Unknown padding kind")
        self.rows = parse(text, parse_config)
        self.height = len(self.rows)
        self.width = max(map(len, self.rows))
        self.pattern = pattern
        self.naive = naive
        self.entry = LogicalState(0, 0, (1, 0), Phase.E1)
        self.nodes = {}
        self.extents = []
        for c in range(self.width):
            present = [r for r, row in enumerate(self.rows) if c < len(row)]
            self.extents.append((min(present), max(present)))
        pending = [self.entry]
        while pending:
            s = pending.pop()
            if s in self.nodes:
                continue
            node = self.nodes[s] = self.node(s)
            pending.extend(edge.target for edge in node.edges.values())

    def region(self, r, c):
        lo, hi = self.extents[c]
        vertical = 0 if r < lo else 2 if r > hi else 1
        horizontal = 1 if c < len(self.rows[r]) else 2
        return vertical, horizontal

    def move(self, s, direction, phase):
        dr, dc = direction
        r, c = s.row + dr, s.col + dc
        wrapped = not (0 <= r < self.height and 0 <= c < self.width)
        if wrapped:
            phase = boundary_transition(phase, self.naive)
        target = LogicalState(r % self.height, c % self.width,
                              direction, phase)
        return Edge(target, direction, wrapped)

    def node(self, s):
        ch = self.rows[s.row][s.col] if s.col < len(self.rows[s.row]) else None
        ins = decompose(ch)
        if ins is None:
            r, c = self.region(s.row, s.col)
            direction, phase, _ = padding_transition(
                self.pattern[r][c], s.direction, s.phase)
            return Node(ch, None, {"normal": self.move(s, direction, phase)})
        initial, vowel, _ = ins
        if s.phase == Phase.S2:
            return Node(ch, None, {"normal": self.move(
                s, s.direction, Phase.E2)})
        if initial == HALT:
            return Node(ch, ins, {})
        edges = {}
        for outcome in ("normal", "reverse") if initial in REVERSIBLE else ("normal",):
            direction, phase, _ = instruction_transition(
                vowel, s.direction, s.phase, outcome == "reverse")
            edges[outcome] = self.move(s, direction, phase)
        return Node(ch, ins, edges)

    def resolve(self, s):
        seen, path = set(), []
        while self.nodes[s].label is None:
            if s in seen:
                return None, tuple(path + [s])
            seen.add(s)
            path.append(s)
            s = self.nodes[s].edges["normal"].target
        return s, tuple(path)
