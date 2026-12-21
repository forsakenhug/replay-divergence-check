"""Find the first mismatch in two finite numeric replay traces."""
import argparse
import json
import math
from pathlib import Path


def load(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("trace requires a nonempty JSON array of observations")
    if not isinstance(rows[0], list) or not rows[0]:
        raise ValueError("each observation needs at least one numeric coordinate")
    width = len(rows[0])
    for row in rows:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError("all observation vectors in a trace must have the same width")
        if not all(type(v) in (int, float) and math.isfinite(v) for v in row):
            raise ValueError("observations must contain only finite numbers")
    return rows


def compare(left, right, atol):
    if len(left[0]) != len(right[0]):
        return {"status": "different_width", "left": len(left[0]), "right": len(right[0])}
    for step, (a, b) in enumerate(zip(left, right), start=1):
        for coordinate, (x, y) in enumerate(zip(a, b)):
            equal = x == y if atol == 0 else abs(x - y) <= atol
            if not equal:
                return {"status": "different_value", "step": step, "coordinate": coordinate,
                        "left": x, "right": y}
    if len(left) != len(right):
        return {"status": "different_length", "step": min(len(left), len(right)) + 1,
                "left": len(left), "right": len(right)}
    return {"status": "match", "steps": len(left)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("replay")
    parser.add_argument("--atol", type=float, default=0, help="absolute tolerance; default exact")
    args = parser.parse_args()
    if not math.isfinite(args.atol) or args.atol < 0:
        parser.error("atol must be finite and nonnegative")
    try:
        result = compare(load(args.baseline), load(args.replay), args.atol)
    except (OSError, ValueError, OverflowError) as exc:
        parser.exit(2, f"Invalid trace: {exc}\n")
    print(json.dumps(result, allow_nan=False))
    return int(result["status"] != "match")


if __name__ == "__main__":
    raise SystemExit(main())
