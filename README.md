# DemoOrderLens

**Measure prediction changes when demonstration order is permuted.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Compare paired predictions across controlled permutations of the same demonstrations. Compute per-query agreement and worst permutation accuracy (if labels supplied) while checking full query alignment and identical demo membership.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
demoorderlens examples/clean.json
demoorderlens examples/flagged.json --json
```

Or run without installing: `python demoorderlens.py examples/clean.json`.

## Input contract

reference and variants of {id,demo_order:[unique IDs],predictions:{queryID:label}}; optional truth map exactly covering reference query IDs; max_flip_rate in [0,1]. Variants must be distinct permutations, not changed example sets. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from demoorderlens import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
variants: 1
queries: 2
unstable_queries: 0
max_flip_rate: 0.0
worst_accuracy: 1.0
exit: 0
```
### Flagged fixture

```text
variants: 1
queries: 2
unstable_queries: 1
max_flip_rate: 0.5
worst_accuracy: 0.5
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Descriptive paired stability, not a causal guarantee. Model, sampling seed, template, evaluation set and other settings must be held fixed. No model execution.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

[Promptfoo](https://github.com/promptfoo/promptfoo) can run broad model evaluations. DemoOrderLens complements a runner with a local paired analysis of already-exported prediction records: no model calls, no evaluation-service dependency.
