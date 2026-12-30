"""Measure prediction changes when demonstration order is permuted."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "DemoOrderLens"
TAGLINE = "Measure prediction changes when demonstration order is permuted."


def _transitions(reference, predicted, truth, changed, baseline_correct):
    """Partition flips so an improvement cannot cancel an unrelated regression."""
    lost = []
    gained = []
    still_wrong = []
    for query in changed:
        if reference[query] == truth[query]:
            lost.append(query)
        elif predicted[query] == truth[query]:
            gained.append(query)
        else:
            still_wrong.append(query)
    return {
        "lost_correct": lost,
        "gained_correct": gained,
        "wrong_to_wrong": still_wrong,
        "regression_rate": len(lost) / baseline_correct,
    }


def analyze(data, base_dir):
    def parse(r):
        k = r["id"]
        o = r["demo_order"]
        p = r["predictions"]
        if (
            not isinstance(k, str)
            or not k
            or not isinstance(o, list)
            or len(o) < 2
            or any(not isinstance(x, str) or not x for x in o)
            or len(set(o)) != len(o)
            or not isinstance(p, dict)
            or not p
            or any(not isinstance(v, str) for v in p.values())
        ):
            raise ValueError("invalid run")
        return k, tuple(o), p

    rid, order, base = parse(data["reference"])
    limit = num(data["max_flip_rate"])
    truth = data.get("truth")
    if not 0 <= limit <= 1 or (
        truth is not None
        and (
            not isinstance(truth, dict)
            or truth.keys() != base.keys()
            or any(not isinstance(v, str) for v in truth.values())
        )
    ):
        raise ValueError("invalid policy or truth")
    regression_limit = None
    if "max_regression_rate" in data:
        regression_limit = num(data["max_regression_rate"])
        if truth is None or not 0 <= regression_limit <= 1:
            raise ValueError("max_regression_rate requires truth and a limit in [0,1]")
        baseline_correct = sum(base[q] == truth[q] for q in base)
        if not baseline_correct:
            raise ValueError("regression rate undefined without a correct reference answer")
    ids = {rid}
    orders = {order}
    out = []
    unstable = set()
    bad = 0

    def acc(p):
        return sum(p[k] == truth[k] for k in base) / len(base) if truth is not None else None

    for r in rows(data, "variants"):
        k, o, p = parse(r)
        if k in ids or o in orders or set(o) != set(order) or p.keys() != base.keys():
            raise ValueError("non-permutation, duplicate run, or query mismatch")
        ids.add(k)
        orders.add(o)
        changed = sorted(q for q in base if base[q] != p[q])
        unstable.update(changed)
        rate = len(changed) / len(base)
        bad += rate > limit
        out.append(
            {
                "id": k,
                "order": list(o),
                "flip_rate": rate,
                "flipped_ids": changed,
                "accuracy": acc(p),
            }
        )
        if regression_limit is not None:
            transitions = _transitions(base, p, truth, changed, baseline_correct)
            out[-1].update(transitions)
            bad += transitions["regression_rate"] > regression_limit
    if not out:
        raise ValueError("need variants")
    result = report(
        not bad,
        {
            "variants": len(out),
            "queries": len(base),
            "unstable_queries": len(unstable),
            "max_flip_rate": max(r["flip_rate"] for r in out),
            "worst_accuracy": min([acc(base)] + [r["accuracy"] for r in out])
            if truth is not None
            else None,
        },
        {"reference_accuracy": acc(base), "variants": out, "unstable_ids": sorted(unstable)},
    )

    if regression_limit is not None:
        result["summary"].update(
            reference_correct=baseline_correct,
            max_regression_rate=max(row["regression_rate"] for row in out),
        )
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
