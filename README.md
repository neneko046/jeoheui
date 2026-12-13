# Jeoheui

Jeoheui spatially normalizes Aheui programs into Aheui programs. The original 12×12 construction remains the default. The optional compact 9×9 construction uses two guard cells on each side.

## Usage

```sh
python compiler.py input.aheui output.aheui
python compiler.py --construction 9 input.aheui output.aheui
```

For a nonempty source of height h and maximum row width w, the compact output has dimensions (9h+4) × (9w+4). Tile area is 81 rather than 144 cells (43.75% smaller, excluding guards). The compact backend requires Python 3.9 or newer as tested in CI. The Python API accepts `construction=9` with the existing compiler options.

## Verification

```sh
python -m unittest discover -s tests -v
python compact.py --verify
```

Tests cover local tile contracts, guards, startup, seams, source geometry, padding, filler, serialization, and bounded differential equivalence. The graph and logical models check control flow and operation labels under modeled semantics, not storage execution or every real interpreter dialect. They are evidence of correctness, not a universal proof. Empty source spaces are outside the equivalence model; the compact backend emits an inert carrier.

This branch retains the bottom-padding classification fix and the 9×9 backend from the verification research. Intermediate constructions, synthesis tools, solver dependencies and supertile experiments are not included. The original research and witnesses remain on the verification branch.
