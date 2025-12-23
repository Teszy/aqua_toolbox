# pyright: reportUntypedFunctionDecorator=false
# pyright: reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

from invoke.collection import Collection
from invoke.context import Context
from invoke.tasks import task  # type: ignore

ROOT_DIR = Path(__file__).resolve().parents[1]
REQUIREMENTS_FILE = ROOT_DIR / "requirements-dev.txt"
VENV_DIR = ROOT_DIR / ".venv"
PYTHON_BIN = VENV_DIR / ("Scripts" if sys.platform == "win32" else "bin") / "python"
MARKER_FILE = VENV_DIR / ".aqua-toolbox-managed"


def ensure_venv():
    if not VENV_DIR.exists():
        print(f"📦 Creating virtual environment in {VENV_DIR}...")
        venv.create(VENV_DIR, with_pip=True)
        (MARKER_FILE).touch()
        # Install dev requirements
        run_in_venv(["-m", "pip", "install", "--upgrade", "pip"])
        if REQUIREMENTS_FILE.exists():
            run_in_venv(["-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)])


def run_in_venv(args: list[str]):
    subprocess.check_call([str(PYTHON_BIN)] + args)


def remove_git_hooks():
    hooks = ["pre-commit", "commit-msg", "prepare-commit-msg", "pre-push"]
    hooks_dir = ROOT_DIR / ".git" / "hooks"
    for hook in hooks:
        hook_file = hooks_dir / hook
        if hook_file.exists():
            print(f"Removing Git hook: {hook}")
            try:
                hook_file.unlink()
            except Exception:
                pass


def remove_venv_if_managed():
    if MARKER_FILE.exists():
        print("Removing managed virtual environment...")
        try:
            shutil.rmtree(VENV_DIR)
        except Exception:
            pass
    else:
        print("Skipping .venv removal (not managed by pre-commit setup).")


def remove_file_if_exists(path: Path, description: str):
    if path.exists():
        print(f"Removing {description}...")
        try:
            path.unlink()
        except Exception:
            pass


def remove_devtools_dir():
    devtools_dir = ROOT_DIR / ".devtools"
    if devtools_dir.exists() and devtools_dir.is_dir():
        print("Removing .devtools folder and all scripts...")
        # Make sure we're not inside .devtools
        os.chdir(str(ROOT_DIR))
        try:
            shutil.rmtree(devtools_dir)
        except Exception:
            pass


@task
def install(_c: Context):
    """Install pre-commit and setup hooks"""
    print("🔧 Starting pre-commit setup...")
    print(f"Using root folder: {ROOT_DIR}")
    ensure_venv()
    run_in_venv(
        [
            "-m",
            "pre_commit",
            "install",
            "--install-hooks",
            "--hook-type",
            "pre-commit",
            "--hook-type",
            "commit-msg",
        ]
    )
    run_in_venv(["-m", "pre_commit", "autoupdate"])
    print("✅ Pre-commit setup completed!")
    print(
        "ℹ️ You can now run 'pre-commit run --all-files'. Remember to run commands from the .venv if needed."
    )
    print("✅ Commitizen is available for interactive commits and version bumping.")


@task
def update(_c: Context):
    """Update dev dependencies and pre-commit hooks"""
    ensure_venv()
    if REQUIREMENTS_FILE.exists():
        run_in_venv(["-m", "pip", "install", "--upgrade", "-r", str(REQUIREMENTS_FILE)])
    run_in_venv(["-m", "pre_commit", "autoupdate"])
    print("⬆️ Pre-commit and dev dependencies updated.")


@task
def uninstall(_c: Context):
    """Uninstall pre-commit hooks and remove related files"""
    confirm = input(
        "Are you sure you want to uninstall pre-commit and delete related files? [y/N]: "
    ).strip()
    if confirm.lower() != "y":
        print("Uninstall cancelled.")
        return

    # Uninstall pre-commit and clean cache (ignore failures)
    if VENV_DIR.exists():
        try:
            run_in_venv(["-m", "pre_commit", "uninstall"])
        except Exception:
            pass
        try:
            run_in_venv(["-m", "pre_commit", "clean"])
        except Exception:
            pass

        if REQUIREMENTS_FILE.exists():
            try:
                run_in_venv(
                    ["-m", "pip", "uninstall", "-y", "-r", str(REQUIREMENTS_FILE)]
                )
            except Exception:
                pass

        print("🗑️ Pre-commit uninstalled and cache cleaned.")
        print("🗑️ All dev dependencies are uninstalled.")
    else:
        print("⚠️ No virtual environment found. Skipping uninstall/clean.")

    remove_git_hooks()
    remove_venv_if_managed()
    remove_file_if_exists(
        ROOT_DIR / ".pre-commit-config.yaml", "pre-commit config file"
    )
    remove_file_if_exists(
        ROOT_DIR / ".github" / "workflows" / "pr-check.yaml", "pr-check workflow file"
    )
    remove_file_if_exists(ROOT_DIR / ".cz.toml", "Commitizen config file")
    remove_devtools_dir()

    print("✅ aqua-toolbox is fully uninstalled and cleanup completed!")


@task
def commit(_c: Context):
    """Run Commitizen interactive commit inside the virtual environment"""
    ensure_venv()
    run_in_venv(["cz", "commit"])


@task(
    help={
        "dry_run": "Perform a dry-run of the version bump without making changes",
        "with_changelog": "Generate changelog after version bump",
    }
)
def bump(_c: Context, dry_run: bool = False, with_changelog: bool = False):
    """
    Run Commitizen version bump inside the virtual environment.
    Can perform a dry-run or include changelog generation.
    """
    ensure_venv()
    args = ["cz", "bump"]
    if dry_run:
        args.append("--dry-run")
    if with_changelog:
        args.append("--changelog")
    run_in_venv(args)


@task
def changelog(_c: Context):
    """Generate changelog with Commitizen inside the virtual environment"""
    ensure_venv()
    run_in_venv(["cz", "changelog"])


@task(default=True)
def help(_c: Context):
    """Show available tasks and their descriptions"""
    print("\nAvailable tasks:\n")
    coll = Collection.from_module(sys.modules[__name__])
    for name, task_obj in coll.tasks.items():
        doc = task_obj.__doc__.strip() if task_obj.__doc__ else ""
        print(f"  {name:<10} {doc}")
    print()
