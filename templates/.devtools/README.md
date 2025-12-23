# Developer Tooling

This directory contains scripts and utilities to simplify repository setup and enforce coding standards.

## Quick Start Cheat Sheet

To quickly set up your development environment, follow these steps:

1. **Initialize the environment**

   ```bash
   python .devtools/init.py
   ```

2. **Install pre-commit hooks and dependencies**

   ```bash
   invoke install
   ```

✅ Your environment is now ready to use and fully configured!

## Pre-commit Installation

> ⚠️ Prerequisite: Python must be installed on your computer.

To initialize the pre-commit environment in this repository, run the init script which:

- Installs all dependencies from `requirements-dev.txt`.
- Creates a Python virtual environment (`.venv`) in the project root if it does not exist, or uses the existing one.

```bash
python .devtools/init.py
```

### Activating the Virtual Environment

- On Unix/macOS:
  
  ```bash
  source .venv/bin/activate
  ```

- On Windows (PowerShell):

  ```powershell
  .venv\Scripts\Activate.ps1
  ```

- Once activated, you can run invoke commands directly without prepending `.venv/bin/python -m`.

## Using Invoke Tasks

You can manage the pre-commit tooling using `invoke` tasks defined in the `tasks.py` file within this directory. Common tasks include:

- `invoke install` – set up the pre-commit environment.
- `invoke update` – update pre-commit hooks to their latest versions.
- `invoke uninstall` – remove pre-commit hooks and clean up.
- `invoke help` – list all available tasks with descriptions.

This approach providing a consistent interface across platforms.

## Notes

- All tooling is contained within the `.devtools/` directory to avoid cluttering the repository root.
- The virtual environment `.venv` isolates dependencies from the system Python.
- For more information on how the hooks work and what you are installing, see the [AQUA/aqua-toolbox repository](https://git.i.mercedes-benz.com/AQUAFuture/aqua-toolbox/blob/main/README.md).
