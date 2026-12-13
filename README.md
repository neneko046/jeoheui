# Jeoheui

Normalize Aheui source into Aheui source.

```sh
python compiler.py input.aheui output.aheui
python compiler.py --construction 9 input.aheui output.aheui
```

The default uses 12×12 tiles. The optional 9×9 layout uses two guard cells per side, giving a `(9h+4) × (9w+4)` output for a nonempty source of height `h` and width `w`.

Output must be rectangular. Reachable instructions must specify an absolute direction and never enter comments or filler. Computational instructions and global wraps use unit speed; each executed computation is separated from the next by routing instructions. Internal tile seams may use speed two.

Run tests with `python -m unittest discover -s tests`. The tests compare abstract control flow under modeled wrapping policies, not full interpreter execution.
