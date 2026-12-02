"""Check case IDs, annotated targets and locked text after a reviewed edit."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re


TOKEN = re.compile(r"\[[0-9,;– -]+\]|(?<![\w.])[-+−]?\d+(?:[.,]\d+)*(?:[eE][-+−]?\d+|\s*[×x]\s*10(?:\^[-+−]?\d+|[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+))?(?:\s*(?:%|°\s*[CF]|mm|cm|kg|mg|µg|μg|mL|dB|K|GHz|MHz|Hz|ms)(?!\w))?")


def examine(payload):
    expected = payload["required_ids"]
    records = payload["records"]
    counts = Counter(row["id"] for row in records)
    missing = sorted(set(expected) - counts.keys())
    unexpected = sorted(counts.keys() - set(expected))
    duplicate = sorted(identity for identity, count in counts.items() if count > 1)
    repeated_targets = sorted(identity for identity, count in Counter(expected).items() if count > 1)
    locked_changes = sorted(
        row["id"] for row in payload.get("locked_pairs", []) if row["before"] != row["after"]
    )
    allowed = payload.get("allowed_labels")
    bad_labels = [row["id"] for row in records if allowed and row.get("label") not in allowed]
    token_differences = []
    for row in records:
        if "before" in row and "after" in row:
            before = Counter(TOKEN.findall(row["before"]))
            after = Counter(TOKEN.findall(row["after"]))
            if before != after:
                token_differences.append({"id": row["id"], "lost": list((before-after).elements()),
                                          "gained": list((after-before).elements())})
    return {
        "scope_ok": not (missing or unexpected or duplicate or repeated_targets or locked_changes or bad_labels),
        "missing": missing, "unexpected": unexpected, "duplicate": duplicate,
        "repeated_authorized_ids": repeated_targets,
        "locked_changes": locked_changes, "bad_labels": bad_labels,
        "token_differences_to_review": token_differences,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    report = examine(json.loads(args.input.read_bytes()))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["scope_ok"] else 2)
