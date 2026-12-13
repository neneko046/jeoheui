from typing import Literal

TileSize = Literal[9, 12]
Horizontal = Literal["row", "rectangular"]
Vertical = Literal["column", "rectangular"]
Overshoot = Literal["edge", "modulo"]
