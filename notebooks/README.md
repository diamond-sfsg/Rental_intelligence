# Notebook Usage

The original notebook has been split into importable modules under `src/rental_dashboard`.

From a notebook cell, run:

```python
import sys
sys.path.append("../src")

from rental_dashboard import run_market_analysis

result = run_market_analysis("92612")
```
