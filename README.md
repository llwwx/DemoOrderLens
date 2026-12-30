<div align="center">

<img src="assets/banner.svg" alt="DemoOrderLens · One lost answer offsets a newly correct answer" width="100%">

**See which correct answers regress when few-shot examples are reordered, even if accuracy stays flat.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/DemoOrderLens/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

Choose a prompt order by checking what changed for each query. If a previously working case must stay correct, review `lost_correct` alongside the accuracy score.

## One minute · Same accuracy, different failures

Both orders score 50%. One fixes `q2` while losing the only previously correct answer, `q1`. Set `max_regression_rate: 0` to prevent that tradeoff even when all flips are permitted.

Run from the checkout with Python 3.11+. No install needed.

```bash
python demoorderlens.py examples/swapped_errors.json --json
```

[Input](examples/swapped_errors.json) · [Full report](examples/swapped_errors.report.json) · Exit `1` · `summary`

```json
{
  "variants": 1,
  "queries": 2,
  "unstable_queries": 2,
  "max_flip_rate": 1.0,
  "worst_accuracy": 0.5,
  "reference_correct": 1,
  "max_regression_rate": 1.0
}
```

Set an inclusive limit in [0,1] with complete `truth`. Each variant divides `lost_correct` count by the number of correct **reference** answers. Zero correct reference answers makes this rate undefined and the option invalid. `gained_correct` and `wrong_to_wrong` are reported separately. The original flip-rate gate remains active.

<img src="assets/demo.svg" alt="swapped_errors.json · DemoOrderLens terminal output and exit 1" width="100%">

## Why DemoOrderLens?

- A permutation flips an answer.
- Aggregate accuracy hides different mistakes.
- The worst ordering is missed.

<img src="assets/concept.svg" alt="One lost answer offsets a newly correct answer" width="100%">

`q1` changes from A to B and `q2` changes from A to B. Only **one** query started correct, and it is lost. The regression rate is 1/1.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python demoorderlens.py examples/clean.json
python -m pip install .
demoorderlens examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
demoorderlens examples/flagged.json
```

## How it works

Compare each permutation with the reference by query ID. The flip rate is the number of changed labels divided by the query count. The report lists queries that changed at least once. With `truth`, the worst accuracy is the minimum across the reference and all variants.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from demoorderlens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["variants"][0]["predictions"]["q1"] = "B"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "variants": 1,
  "queries": 2,
  "unstable_queries": 1,
  "max_flip_rate": 0.5,
  "worst_accuracy": 0.5
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
demoorderlens examples/clean.json --json > report.json
```

## Input and output

Give `reference` and at least one entry in `variants` distinct nonempty string `id` values. Each `demo_order` must be a different permutation of the same two or more unique demo IDs. The nonempty `predictions` maps and optional `truth` map must cover identical query IDs with string labels. Set `max_flip_rate` in [0, 1].

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `reference` | object (3) | object (3) |
| `variants` | array (1) | array (1) |
| `truth` | object (2) | object (2) |
| `max_flip_rate` | `0.25` | `0.25` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `variants` | `1` | `1` |
| `queries` | `2` | `2` |
| `unstable_queries` | `0` | `1` |
| `max_flip_rate` | `0.0` | `0.5` |
| `worst_accuracy` | `1.0` | `0.5` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
demoorderlens [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Keep the model, sampling seed, template, evaluation set and other settings fixed. The checker reads exported predictions without running a model. Paired differences alone cannot establish causality.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
