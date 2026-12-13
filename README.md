# Jeoheui

Jeoheui translates Aheui programs into Aheui programs with explicit control flow, avoiding differences in how interpreters handle grid boundaries.

```sh
pip install .
jeoheui input.aheui output.aheui
```

```python
from jeoheui import normalize

output = normalize(source)
```
