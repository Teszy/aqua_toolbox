import subprocess
import json
import re
import os
import requests
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.console import Console
from rich.table import Table
from bootstrap import CACHE_DIR, REPOS_FILE
from dotenv import load_dotenv

load_dotenv()

with open(REPOS_FILE) as f:
    REPOS = json.load(f)["repos"]

console = Console()


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)


def ensure_repo(url):
    name = url.split("/")[-1].replace(".git", "")
    repo_path = CACHE_DIR / name
    if not repo_path.exists():
        print(f"Cloning {url}...")
        run(["git", "clone", "--depth=1", url, str(repo_path)])
        return repo_path

    # Check if repo is up-to-date with origin/main
    local_head = run(["git", "rev-parse", "HEAD"], cwd=repo_path).stdout.strip()
    remote_head = (
        run(["git", "ls-remote", "origin", "refs/heads/main"], cwd=repo_path)
        .stdout.strip()
        .split("\t")[0]
    )

    if local_head != remote_head:
        print(f"Updating {name}...")
        run(["git", "fetch", "--depth=1", "origin", "main"], cwd=repo_path)
        run(["git", "reset", "--hard", "origin/main"], cwd=repo_path)
    else:
        print(f"{name} is already up-to-date.")

    return repo_path


def check_repo_wrapper(repo):
    """
    Wrapper that ensures the target repository is cloned/updated and then
    runs the repository checks. Accepts a `repo` dict with at least a 'url' key.
    Returns the `check_repo` result dictionary.
    """
    # Ensure repository is available locally (clone or update)
    repo_path = ensure_repo(repo["url"])
    # Run the existing checks and return the result
    return check_repo(repo_path)


GITHUB_API = os.getenv("GITHUB_API")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def check_pr_status_via_api(repo_full_name):
    """
    Check PRs in the given repo (e.g. 'AQUAFuture/release-manager') using GitHub API.
    Returns "OPEN", "MERGED", "CLOSED", or None.
    """
    if not GITHUB_TOKEN:
        print("GITHUB_TOKEN not set in environment; cannot check PR status via API.")
        return None

    headers = {"Authorization": f"token {GITHUB_TOKEN}"}
    url = f"{GITHUB_API}/repos/{repo_full_name}/pulls?state=all&head=precommit-sync"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Error fetching PRs for {repo_full_name}: {response.text}")
        return None

    prs = response.json()
    for pr in prs:
        if pr["head"]["ref"].startswith("precommit-sync/"):
            if pr["merged_at"]:
                return "MERGED"
            return pr["state"].upper()  # "OPEN" or "CLOSED"

    return None


def get_target_repo_version(repo_path):
    # This can be customized: e.g., reading from a version file or from pre-commit config
    version_file = repo_path / ".devtools" / "VERSION"
    if version_file.exists():
        return version_file.read_text().strip()
    return "-"


def check_repo(repo_path):
    result = {
        "repo": repo_path.name,
        "has_config": False,
        "open_pr": False,
        "installed_version": None,
        "pr_merged": False,
    }

    # config
    config_path = repo_path / ".pre-commit-config.yaml"
    has_config = config_path.exists()
    result["has_config"] = has_config

    # installed version
    result["installed_version"] = get_target_repo_version(repo_path)
    # PR status
    repo_slug = f"AQUAFuture/{repo_path.name}"
    pr_state = check_pr_status_via_api(repo_slug)
    result["open_pr"] = pr_state == "OPEN"
    result["pr_merged"] = pr_state == "MERGED" and has_config

    return result


def get_central_latest_version():
    """Fetch the latest valid semver Git tag from the current (central) repo."""
    run(["git", "fetch", "--tags"])
    result = run(["git", "tag", "-l"])
    if result.returncode != 0:
        return None

    tags = result.stdout.strip().splitlines()
    semver_tags = []
    SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
    for t in tags:
        match = SEMVER_RE.match(t)
        if match:
            major, minor, patch = map(int, match.groups())
            semver_tags.append((major, minor, patch, t))  # Keep original tag

    if not semver_tags:
        return None

    # Sort by semantic version
    latest = sorted(semver_tags, key=lambda x: (x[0], x[1], x[2]))[-1]
    return latest[3]  # Return original tag string


def display_table(report, latest_version):
    table = Table(title=f"Pre-commit Installation Report ({date.today()})")

    table.add_column("Repo", style="bold")
    table.add_column("PR Status")
    table.add_column("Installed Version")
    table.add_column("Notes")

    missing_count = 0
    open_pr_count = 0

    for r in report:
        # Refactored PR status determination
        if r["open_pr"]:
            pr_status = "⚠️ Open PR"
        elif r.get("pr_merged"):
            pr_status = "✅ Merged"
        else:
            pr_status = "-"

        installed_ver = r["installed_version"]
        if installed_ver == "-":
            notes = "❌ Not available"
            missing_count += 1
        elif installed_ver == latest_version:
            notes = "✅ Up-to-date"
        else:
            notes = f"⚠️ New version available (latest: {latest_version})"

        if r["open_pr"]:
            open_pr_count += 1

        table.add_row(r["repo"], pr_status, r["installed_version"], notes)

    # Set summary as table caption (footer)
    table.caption = f"Total repos: {len(report)} | Missing pre-commit: {missing_count} | Open PRs: {open_pr_count}"

    console.print(table)


def main():
    # Ensure cache dir exists
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # Get latest version from the central repo once
    latest_version = get_central_latest_version()

    report = []
    num_repos = len(REPOS)
    # Limit concurrency to a reasonable number
    max_workers = min(8, max(2, num_repos)) if num_repos > 0 else 4

    console.print(
        f"[blue]Checking {num_repos} repos with up to {max_workers} workers...[/blue]"
    )

    # Use ThreadPoolExecutor to check repos in parallel
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_repo = {
            executor.submit(check_repo_wrapper, repo): repo for repo in REPOS
        }

        for future in as_completed(future_to_repo):
            repo = future_to_repo[future]
            try:
                result = future.result()
                report.append(result)
            except Exception as e:
                # Don't crash the whole run for one failing repo
                console.print(f"[red]Error checking {repo.get('url')}: {e}[/red]")

    # Display consolidated report
    display_table(report, latest_version)


if __name__ == "__main__":
    main()
