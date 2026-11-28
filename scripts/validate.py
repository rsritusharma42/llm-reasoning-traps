"""Validate a problem set: required fields, unique ids, known check types.

Usage: python scripts/validate.py data/problems.jsonl
"""

import json
import sys
from collections import Counter

REQUIRED = ("id", "category", "prompt", "answer", "checks", "failure_mode", "explanation")
CHECK_FIELDS = {
    "numeric": (),
    "exact": (),
    "exact_raw": ("value",),
    "contains": ("values",),
    "regex": ("pattern",),
    "not_regex": ("pattern",),
    "max_words": ("value",),
    "line_count": ("value",),
}
ANSWER_CHECKS = {"numeric", "exact"}


def validate(path: str) -> list[str]:
    errors, ids = [], Counter()
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            where = f"line {line_no}"
            try:
                problem = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"{where}: invalid JSON ({exc})")
                continue
            where = f"line {line_no} ({problem.get('id', '?')})"
            ids[problem.get("id")] += 1
            for field in REQUIRED:
                if not problem.get(field):
                    errors.append(f"{where}: missing or empty '{field}'")
            for check in problem.get("checks", []):
                kind = check.get("type")
                if kind not in CHECK_FIELDS:
                    errors.append(f"{where}: unknown check type {kind!r}")
                    continue
                for field in CHECK_FIELDS[kind]:
                    if field not in check:
                        errors.append(f"{where}: check '{kind}' needs '{field}'")
                if kind in ANSWER_CHECKS and problem.get("final_answer") is False:
                    errors.append(f"{where}: '{kind}' reads the final answer, but final_answer is false")
    errors += [f"duplicate id {i!r} ({n} times)" for i, n in ids.items() if n > 1]
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    problems = validate(sys.argv[1])
    for error in problems:
        print("ERROR", error)
    if problems:
        sys.exit(1)
    print("OK: no problems found")
