import json
import sys

ALLOWED_TAG_KEY = "GitCommitHash"


def load_plan(file_path):
    with open(file_path, "r") as f:
        return json.load(f)


def dict_diff(before, after, path=""):

    changes = []

    before = before or {}
    after = after or {}

    keys = set(before.keys()).union(set(after.keys()))

    for key in keys:
        new_path = f"{path}.{key}" if path else key

        if key not in before:
            changes.append(new_path)
        elif key not in after:
            changes.append(new_path)
        else:
            if isinstance(before[key], dict) and isinstance(after[key], dict):
                changes.extend(dict_diff(before[key], after[key], new_path))
            elif before[key] != after[key]:
                changes.append(new_path)

    return changes


def is_only_gitcommit_tag_change(before, after):
    """
    Check if ONLY tags.GitCommitHash changed
    """
    changes = dict_diff(before, after)

    # Allowed paths
    allowed_paths = {
        "tags",
        f"tags.{ALLOWED_TAG_KEY}"
    }

    for change in changes:
        # Must be within tags.GitCommitHash only
        if not any(change.startswith(p) for p in allowed_paths):
            return False, change

        # If inside tags, ensure it's only GitCommitHash
        if change.startswith("tags.") and change != f"tags.{ALLOWED_TAG_KEY}":
            return False, change

    return True, None


def evaluate_plan(plan):
    failures = []

    for resource in plan.get("resource_changes", []):
        address = resource.get("address")
        actions = resource.get("change", {}).get("actions", [])

        # Reject deletes or replacements
        if "delete" in actions:
            failures.append(f"{address}: contains DELETE action")
            continue

        if actions == ["create"]:
            continue

        if actions == ["update"]:
            before = resource["change"].get("before", {})
            after = resource["change"].get("after", {})

            valid, invalid_path = is_only_gitcommit_tag_change(before, after)

            if not valid:
                failures.append(
                    f"{address}: invalid modification detected at '{invalid_path}'"
                )

        else:
            failures.append(f"{address}: unsupported action {actions}")

    return failures


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_tfplan.py tfplan.json")
        sys.exit(1)

    plan_file = sys.argv[1]
    plan = load_plan(plan_file)

    failures = evaluate_plan(plan)

    if failures:
        print("PLAN VALIDATION FAILED\n")
        for f in failures:
            print(f"- {f}")
        sys.exit(1)
    else:
        print("PLAN VALIDATION PASSED: Safe to apply")
        sys.exit(0)


if __name__ == "__main__":
    main()
