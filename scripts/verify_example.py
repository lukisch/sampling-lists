"""Run the example and compare the parsed result with the versioned data."""

import json
from pathlib import Path
import sys

from sampling_lists import example


def main():
    path = Path(__file__).resolve().parents[1] / "results" / "example.json"
    expected = json.loads(path.read_text(encoding="utf-8"))
    actual = example()
    if not actual["bounds_hold"] or actual != expected:
        print("Example differs from reference data or fails an inequality.", file=sys.stderr)
        return 1
    print("All example fields match. Both finite bounds hold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
