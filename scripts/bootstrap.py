#!/usr/bin/env python3
import re
import argparse
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import shutil
import json
import tomllib

# Central cache directory used for both bootstrap and monitoring
CACHE_DIR = Path.home() / ".precommit-cache/repos"
ROOT_DIR = Path(__file__).parent.resolve()
REPOS_FILE = ROOT_DIR.parent / "repos.json"
PROJECT_NAME = "aqua-toolbox"


# ---------------------------
# Helper functions
# ---------------------------
def run(cmd, cwd=None, check=True):
    print(f"Running: {' '.join(cmd)}")
    return subprocess.run(cmd, cwd=cwd, check=check)


def replace_version_placeholder(src: Path, dst: Path, version: str):
    content = src.read_text()
    content = content.replace("{{VERSION}}", f"v{version}")
    dst.write_text(content)


def git_checkout_new_branch(branch_name, cwd):
    run(["git", "checkout", "-b", branch_name], cwd=cwd)


def git_commit(files, commit_message, cwd):
    run(["git", "add", *files], cwd=cwd)
    try:
        run(["git", "commit", "-m", commit_message], cwd=cwd)
    except subprocess.CalledProcessError:
        print("No changes to commit")


def gh_create_pr(title, body, base, head, cwd):
    try:
        run(
            [
                "gh",
                "pr",
                "create",
                "--title",
                title,
                "--body",
                body,
                "--base",
                base,
                "--head",
                head,
            ],
            cwd=cwd,  # 👈 run in the target repo
        )
    except subprocess.CalledProcessError:
        print("PR creation skipped or failed")


def pr_prefix_extraction(pr_quality_yaml):
    if not pr_quality_yaml.exists():
        print(f"Error: pr-quality.yaml not found at {pr_quality_yaml}")
        sys.exit(1)

    with open(pr_quality_yaml, "r") as f:
        in_env_section = False
        for line in f:
            stripped = line.strip()
            if stripped == "env:":
                in_env_section = True
                continue
            if in_env_section:
                if stripped.startswith("BYPASS_PREFIXES:"):
                    # Extract the string after the colon, remove quotes
                    prefix = stripped.split(":", 1)[1].strip().strip('"')
                    return prefix
                # If line is not indented or empty, env section ended
                if stripped == "" or not line.startswith(" "):
                    break
    print("Error: BYPASS_PREFIXES not found in pr-quality.yaml")
    sys.exit(1)


def construct_pr_body(pr_action: str) -> str:
    """Construct the full PR body including setup/update instructions."""
    readme_note = (
        "📖 For more details or troubleshooting, check the `.devtools/README.md`."
    )

    if pr_action == "Setup":
        instructions = """
⚡️ **Setup instructions for developers:**
After merging this PR, please run the init command in your local repo:

    python .devtools/init.py
"""
    else:  # Update
        instructions = f"""
✅ {PROJECT_NAME} is already configured.

⚡️ **Optional:** To apply the latest updates locally, run the update command:

    cd .devtools
    invoke update
"""

    pr_full_body = f"{instructions}\n{readme_note}"
    return pr_full_body


def clone_or_reset_repo(repo_url: str, local_path: Path):
    if not local_path.exists():
        print(f"Cloning {repo_url} into {local_path}")
        run(["git", "clone", repo_url, str(local_path)])
    else:
        print(
            f"{local_path.name} already exists at {local_path}, pulling latest changes"
        )
        run(["git", "fetch", "origin"], cwd=local_path)
        run(["git", "reset", "--hard", "origin/main"], cwd=local_path)


def prepare_devtools_templates(devtools_src: Path, local_path: Path, version: str):
    devtools_dst = local_path / ".devtools"
    if devtools_dst.exists():
        shutil.rmtree(devtools_dst)
    shutil.copytree(devtools_src, devtools_dst)
    for sh_file in devtools_dst.rglob("*.py"):
        sh_file.chmod(sh_file.stat().st_mode | 0o111)
    # Stage deletions in git for removed files
    run(["git", "add", "-u"], cwd=local_path)

    version_src = devtools_src / "VERSION"
    version_dst = devtools_dst / "VERSION"
    if version_src.exists() and version_dst.exists():
        replace_version_placeholder(version_src, version_dst, version)


def apply_version_to_workflow_and_config_templates(
    template_dir: Path, local_path: Path, version: str
):
    # .pre-commit-config.yaml
    config_file_name = ".pre-commit-config.yaml"
    pre_commit_config_yaml = template_dir / config_file_name
    remote_pre_commit_yaml = local_path / config_file_name
    remote_pre_commit_yaml.parent.mkdir(parents=True, exist_ok=True)
    replace_version_placeholder(pre_commit_config_yaml, remote_pre_commit_yaml, version)

    # workflow YAML
    workflow_file = ".github/workflows/pr-check.yaml"
    pr_check_yaml = template_dir / workflow_file
    remote_pr_check_yaml = local_path / workflow_file
    remote_pr_check_yaml.parent.mkdir(parents=True, exist_ok=True)
    replace_version_placeholder(pr_check_yaml, remote_pr_check_yaml, version)


def commit_push_and_pr(
    local_path: Path,
    repo_name: str,
    files: list,
    pr_action: str,
    version: str,
    pr_prefix: str,
):
    commit_message = (
        f"chore: {pr_action} AQUA/{PROJECT_NAME} config & PR workflow (v{version})"
    )
    git_commit(files, commit_message, cwd=local_path)
    branch_name = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=local_path,
        capture_output=True,
        text=True,
    ).stdout.strip()
    run(["git", "push", "-u", "origin", branch_name], cwd=local_path)

    revlist_proc = subprocess.run(
        ["git", "rev-list", "origin/main..HEAD", "--count"],
        cwd=local_path,
        capture_output=True,
        text=True,
    )
    try:
        commit_count = int(revlist_proc.stdout.strip())
    except Exception:
        commit_count = 0
    if commit_count > 0:
        pr_full_body = construct_pr_body(pr_action)
        gh_create_pr(
            f"{pr_prefix} {PROJECT_NAME} configuration (v{version})",
            pr_full_body,
            "main",
            branch_name,
            cwd=local_path,
        )
    else:
        print(
            f"⚠️ WARNING: Skipping PR creation: the target repository {repo_name} already has the latest version: {version}"
        )


# ---------------------------
# Main logic
# ---------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--local-dir",
        required=False,
        help=f"Base directory for cloning repos default is {CACHE_DIR}",
    )
    parser.add_argument(
        "--version",
        required=False,
        help="Version to apply to templates. Has to be a valid tag.",
    )
    args = parser.parse_args()

    clone_base_dir = Path(args.local_dir).expanduser() if args.local_dir else CACHE_DIR

    if args.version:
        version = args.version
    else:
        pyproject_path = ROOT_DIR.parent / "pyproject.toml"
        if not pyproject_path.exists():
            print(f"Error: pyproject.toml not found at {pyproject_path}")
            sys.exit(1)
        with pyproject_path.open("rb") as f:
            pyproject_data = tomllib.load(f)
        try:
            version = pyproject_data["tool"]["poetry"]["version"]
        except KeyError:
            print("Error: version not found under [tool.poetry] in pyproject.toml")
            sys.exit(1)

    # Strict SemVer regex (major.minor.patch)
    semver_pattern = r"^\d+\.\d+\.\d+$"

    if not re.match(semver_pattern, version):
        print(f"Error: Version '{version}' is not a valid semver (format: X.Y.Z)")
        sys.exit(1)

    template_dir = ROOT_DIR.parent / "templates"
    pr_title_prefix = pr_prefix_extraction(
        ROOT_DIR.parent / ".github" / "workflows" / "pr-quality.yaml"
    )
    branch_prefix = f"{PROJECT_NAME}-sync"

    with open(REPOS_FILE) as f:
        target_repos = json.load(f)["repos"]

    for repo in target_repos:
        repo_url = repo["url"]
        if not repo.get("run_bootstrap", True):
            print(f"Skipping bootstrap for {repo_url}")
            continue

        repo_name = Path(repo_url).stem
        local_path = clone_base_dir / repo_name

        clone_or_reset_repo(repo_url, local_path)

        branch_name = f"{branch_prefix}/{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}"
        git_checkout_new_branch(branch_name, cwd=local_path)

        pre_commit_config_file_name = ".pre-commit-config.yaml"
        # This has to be checked before adding it into the target repo
        is_first_setup = not (local_path / pre_commit_config_file_name).exists()

        devtools_folder_name = ".devtools"

        prepare_devtools_templates(
            template_dir / devtools_folder_name,
            local_path,
            version,
        )

        apply_version_to_workflow_and_config_templates(
            template_dir, local_path, version
        )

        files_to_commit = [
            str(local_path / pre_commit_config_file_name),
            str(local_path / ".github/workflows/pr-check.yaml"),
            str(local_path / devtools_folder_name),
        ]
        commit_push_and_pr(
            local_path,
            repo_name,
            files_to_commit,
            "Setup" if is_first_setup else "Update",
            version,
            pr_title_prefix,
        )

    print("===============================")
    print("All target repos have been bootstrapped.")


if __name__ == "__main__":
    main()
