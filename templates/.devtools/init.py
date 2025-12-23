#!/usr/bin/env python3
"""
Init script for the pre-commit tooling.
- Creates a local virtual environment (.venv) if missing.
- Installs pip and development dependencies from requirements-dev.txt.
- Ensures `invoke` is installed so tasks.py can run.
"""

import subprocess
import sys
import venv
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
VENV_DIR = ROOT_DIR / ".venv"
PYTHON_BIN = VENV_DIR / ("Scripts" if sys.platform == "win32" else "bin") / "python"


def run_in_venv(args: list[str]):
    """Run a command inside the virtual environment"""
    subprocess.check_call([str(PYTHON_BIN)] + args)


def init():
    if not VENV_DIR.exists():
        print(f"📦 Creating virtual environment in {VENV_DIR}...")
        venv.create(VENV_DIR, with_pip=True)

    # Upgrade pip
    run_in_venv(["-m", "pip", "install", "--upgrade", "pip"])

    # Install dev dependencies from requirements-dev.txt
    req_file = ROOT_DIR / ".devtools" / "requirements-dev.txt"
    if req_file.exists():
        print("📦 Installing development tools (invoke, pre-commit, commitizen)...")
        run_in_venv(["-m", "pip", "install", "-r", str(req_file)])

    # Determine initial version
    version_file = ROOT_DIR / "pyproject.toml"
    initial_version = "0.0.0"

    if version_file.exists():
        # Try to read a version from pyproject.toml [tool.poetry] or [project] section
        content = version_file.read_text()
        match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            initial_version = match.group(1)

    # Function to get the latest git tag version
    def get_latest_git_tag():
        try:
            tag = subprocess.check_output(
                ["git", "describe", "--tags", "--abbrev=0"],
                text=True,
                cwd=str(ROOT_DIR),
            ).strip()
            if tag.startswith("v"):
                tag = tag[1:]
            return tag
        except subprocess.CalledProcessError:
            return None

    # Create a standard Commitizen config if missing
    cz_config_path = ROOT_DIR / ".cz.toml"
    if not cz_config_path.exists():
        # If pyproject.toml version not found, try git tag
        if initial_version == "0.0.0":
            latest_tag_version = get_latest_git_tag()
            if latest_tag_version:
                initial_version = latest_tag_version

        print("🛠️ Creating standard Commitizen configuration (.cz.toml)...")
        cz_config_path.write_text(
            f"""[tool.commitizen]
name = "cz_conventional_commits"
version = "{initial_version}"
tag_format = "v$version"
version_files = [
    "pyproject.toml:version",
]
update_changelog_on_bump = true
changelog_file = "CHANGELOG.md"
annotated_tag = true
bump_message = "chore(release): bump version $current_version → $new_version"
"""
        )
    print(
        "✅ Environment is ready and dependencies are installed. You can now activate the .venv and use invoke commands."
    )


if __name__ == "__main__":
    init()
