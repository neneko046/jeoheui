from dataclasses import dataclass
from typing import Literal

Construction = Literal['9x9', '12x12']
Horizontal = Literal['row', 'rectangular']
Vertical = Literal['column', 'rectangular']
Overshoot = Literal['edge', 'modulo']


@dataclass(frozen=True)
class Border:
    top_left: list[str]
    top: list[str]
    top_right: list[str]
    left: list[str]
    right: list[str]
    bottom_left: list[str]
    bottom: list[str]
    bottom_right: list[str]
