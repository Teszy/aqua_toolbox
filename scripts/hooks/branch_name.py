#!/usr/bin/env python3
import sys
import subprocess
import re


def get_current_branch():
    """Get current Git branch name"""
    try:
        branch = subprocess.check_output(
            ["git", "symbolic-ref", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return branch
    except subprocess.CalledProcessError:
        print("❌ Error: Could not determine Git branch.", file=sys.stderr)
        sys.exit(1)


def main():
    branch_name = sys.argv[1] if len(sys.argv) > 1 else get_current_branch()
    branch_regex = r"^(feat|fix|chore|refactor|test)/[A-Z]+-\d+(-[a-zA-Z0-9_-]+)*$"
    bypass_branches = ["precommit-sync", "main", "develop"]

    # Check bypass
    for bypass in bypass_branches:
        if branch_name.startswith(bypass):
            print(f"ℹ️ Branch validation skipped for '{branch_name}' (bypass: {bypass})")
            sys.exit(0)

    # Validate
    if not re.match(branch_regex, branch_name):
        print("❌ Branch name validation failed:")
        print(f"    Branch: {branch_name}")
        print(f"    Expected pattern: {branch_regex}")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
