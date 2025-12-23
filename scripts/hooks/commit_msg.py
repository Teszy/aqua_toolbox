#!/usr/bin/env python3
import sys
import re
from pathlib import Path

# Constants
COMMIT_REGEX = r"^(chore|docs|feat|fix|test|refactor)(\([^)]+\))?!?: .+"


def main():
    # Always use the default commit message file
    msg_file = Path(".git/COMMIT_EDITMSG")

    if not msg_file.exists():
        print(f"❌ Commit message file not found: {msg_file}")
        sys.exit(1)

    first_line = msg_file.read_text(encoding="utf-8").splitlines()[0]

    # Allow Merge/Revert commits to pass
    if re.match(r"^(Merge|Revert)", first_line, re.IGNORECASE):
        print("ℹ️ Info: Merge/Revert commit detected: skipping commit-msg validation")
        sys.exit(0)

    # Enforce Conventional Commit format
    if not re.match(COMMIT_REGEX, first_line, re.IGNORECASE):
        print("❌ Commit header must follow Conventional Commits:")
        print(
            "  <type>(<scope>)?: <JIRA-ID> <description> (scope is optional, usually omitted)"
        )
        print("Examples:")
        print("  feat: ABC-123 add endpoint")
        print("  docs: update installation instructions")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
