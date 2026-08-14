#!/usr/bin/env python3
"""
Usage: python3 script.py <tfplan.json>
Exit codes: 0 = proceed, 1 = blocked, 2 = usage error
"""
import json
import sys


def changed_keys(before, after):
    """Return top-level keys whose values differ between before and after."""
    keys = set(before or {}) | set(after or {})
    return [k for k in keys if (before or {}).get(k) != (after or {}).get(k)]


def tag_diffs_ok(before, after):
    """For a 'tags' change, only GitCommitHash may differ."""
    before_tags = (before or {}).get("tags") or {}
    after_tags = (after or {}).get("tags") or {}
    for tag in set(before_tags) | set(after_tags):
        if before_tags.get(tag) != after_tags.get(tag) and tag != "GitCommitHash":
            return False
    return True


def check_plan(path):
    with open(path) as f:
        plan = json.load(f)

    problems = []

    for rc in plan.get("resource_changes", []):
        addr = rc.get("address", "<unknown>")
        change = rc.get("change", {})
        actions = change.get("actions", [])

        # 1. Block destructive / unexpected actions
        for action in actions:
            if action in ("delete", "destroy", "replace", "no-op"):
                problems.append(f"{addr}: action '{action}' is not allowed")

        # 2. For updates, only tags.GitCommitHash may change
        if "update" in actions or "modify" in actions:
            before = change.get("before") or {}
            after = change.get("after") or {}
            for key in changed_keys(before, after):
                if key == "tags":
                    if not tag_diffs_ok(before, after):
                        problems.append(
                            f"{addr}: modifying tags other than GitCommitHash is not allowed"
                        )
                else:
                    problems.append(
                        f"{addr}: modifying attribute '{key}' is not allowed"
                    )

    if problems:
        print("BLOCKED: plan must not proceed. Actions required:")
        for p in problems:
            print("  -", p)
        return 1

    print("OK: plan may proceed (only creates and GitCommitHash tag updates).")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: script.py <tfplan.json>")
        sys.exit(2)
    sys.exit(check_plan(sys.argv[1]))
