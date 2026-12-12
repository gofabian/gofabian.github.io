# Provider Move and uv Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the existing provider into `provider/` as a standalone uv project and run it from that directory without moving root `data/`, `docs/`, or `notes/`.

**Architecture:** Provider Python modules, templates, README, `constituents.csv`, and `ibgateway.sh` live under `provider/`. Use `provider/pyproject.toml` and `provider/uv.lock`, with uv configured not to install the project as a package. Provider code reads/writes shared repository files via `../data` and `../docs`, while keeping logical paths like `docs/...` in generated pages and metadata unchanged. CI runs with `provider/` as its working directory.

**Tech Stack:** Python 3.12, uv, GitHub Actions.

**Spec:** `notes/superpowers/specs/2026-12-12-provider-uv-move-design.md`

## Global Constraints

- The regular provider working directory is `provider/`.
- `data/`, `docs/`, and `notes/` remain in the repository root.
- The provider is a separate uv project, not an installable Python package.
- Keep existing provider outputs and formats unchanged, including logical `docs/...` paths embedded in generated pages and metadata.
- Keep the GitHub workflow in the repository root and retain Python 3.12.
- Do not add a uv workspace, BFF/frontend work, new quality gates, or Docker/deployment changes.

## Review Focus

- Root directories remain outside the move: verify `data/`, `docs/`, and `notes/` stay at the root and are not recreated under `provider/`.
- All provider source modules move together: run Python compilation from `provider/` to catch missing local modules and syntax errors.
- Data reads/writes must reach root `data/`: verify configured paths resolve to `../data` from `provider/`.
- Generated pages and metadata must reach root `docs/`: verify filesystem output paths resolve there while logical `docs/...` paths embedded in output remain unchanged; templates remain provider-local.
- The scheduled workflow must retain its visible output and commit behavior: verify its job starts in `provider/`, uses uv, and the paths it commits remain under the checked-out repository.

---

### Task 1: Move provider files and update root-relative paths

**Files:**
- Move to `provider/`: `README.md`, `analysis.py`, `data.py`, `fileio.py`, `htmlgen.py`, `ibgateway.sh`, `indication.py`, `log.py`, `main.py`, `pjm.py`, `schedule.py`, `sector.py`, `source.py`, `website.py`, `constituents.csv`, and `templates/`
- Modify: `provider/data.py`, `provider/website.py`, `provider/schedule.py`, `provider/htmlgen.py`
- Keep in root: `data/`, `docs/`, `notes/`, `.github/workflows/cronjob.yml`

**Interfaces:**
- Consumes: Existing provider behavior and files.
- Produces: Provider scripts runnable from `provider/`; data and docs filesystem paths resolve to root `../data` and `../docs`, while generated pages/metadata retain logical `docs/...` paths.

- [ ] **Step 1: Move the listed provider files into `provider/` without editing their contents.**

- [ ] **Step 2: Update data paths.** Set the data folder in `provider/data.py` to `../data` and update `provider/website.py` data reads to use that root-relative folder.

- [ ] **Step 3: Separate docs filesystem paths from logical output paths.** In `provider/website.py`, keep `get_candle_folder()` returning `docs/...` so rendered content is unchanged, and resolve that logical path against the repository root for writes. Update `provider/schedule.py` metadata I/O and `provider/htmlgen.py` docs listing/metadata I/O to use root-relative filesystem paths (`../docs`). Keep template paths as `templates` and the constituents path as `constituents.csv`.

- [ ] **Step 4: Verify moved modules compile from the intended working directory.**

Run: `python -m compileall -q .` (from `provider/`)
Expected: Exit code 0.

- [ ] **Step 5: Verify path targets and unchanged logical docs paths without contacting IBKR.**

Run: `python -c "from pathlib import Path; assert Path('../data').resolve().name == 'data'; assert Path('../docs').resolve().name == 'docs'; assert Path('templates').is_dir(); assert Path('constituents.csv').is_file()"` (from `provider/`); verify a generated metadata object retains `docs/...` rather than `../docs/...`.
Expected: Exit code 0; filesystem targets resolve to repository-root directories and generated logical paths remain unchanged.

### Task 2: Replace Poetry configuration with the provider uv project

**Files:**
- Create: `provider/pyproject.toml`
- Create: `provider/uv.lock`
- Delete: root `pyproject.toml`, root `poetry.lock`

**Interfaces:**
- Consumes: Moved provider modules and dependency declarations from the former root `pyproject.toml`.
- Produces: A locked uv project installable/synchronizable from `provider/`, without attempting to build/install the project itself.

- [ ] **Step 1: Create `provider/pyproject.toml` with the existing project name, Python requirement `>=3.12`, and runtime dependencies and constraints carried over from the Poetry configuration.** Use PEP 621 `[project]` metadata and configure uv with `package = false`.

- [ ] **Step 2: Generate and verify the uv lockfile.**

Run: `uv lock` (from `provider/`)
Expected: `provider/uv.lock` is generated successfully.

- [ ] **Step 3: Synchronize from the lockfile and verify it is current.**

Run: `uv sync --locked` and `uv lock --check` (from `provider/`)
Expected: Both commands exit 0; uv does not attempt to build/install the provider as a package.

### Task 3: Update GitHub Actions to use the provider uv project

**Files:**
- Modify: `.github/workflows/cronjob.yml`

**Interfaces:**
- Consumes: The uv project and lockfile created in Task 2.
- Produces: The scheduled/manual workflow installs locked provider dependencies and invokes the same `main.py` entry script from `provider/`, with generated root `docs/` output still visible to the repository commit action.

- [ ] **Step 1: Replace Poetry setup/install with the official uv setup action and locked synchronization.** Retain checkout, Python 3.12, IB Gateway service, permissions, schedule, and auto-commit configuration.

- [ ] **Step 2: Set `working-directory: provider` for provider setup/run steps and invoke `uv run --locked python main.py`.**

- [ ] **Step 3: Review the workflow diff and validate YAML syntax.**

Run: `uv sync --locked` and `uv run --locked python -m compileall -q .` (from `provider/`); also run the repository's available YAML validation for `.github/workflows/cronjob.yml`.
Expected: uv commands exit 0, and YAML validation reports valid syntax. The provider's actual scheduled execution continues to be exercised by the existing workflow with its IB Gateway service.

### Task 4: Verify final repository layout and migration

**Files:**
- Verify: moved provider files, `provider/pyproject.toml`, `provider/uv.lock`, `.github/workflows/cronjob.yml`

- [ ] **Step 1: Confirm no Poetry configuration or lockfile remains at the root and the uv files exist under `provider/`.**

Run: `test ! -e pyproject.toml && test ! -e poetry.lock && test -f provider/pyproject.toml && test -f provider/uv.lock`
Expected: Exit code 0.

- [ ] **Step 2: Confirm the root data, docs, and notes directories remain and no duplicate copies were created inside `provider/`.**

Run: `test -d data && test -d docs && test -d notes && test ! -e provider/data && test ! -e provider/docs && test ! -e provider/notes`
Expected: Exit code 0.

- [ ] **Step 3: Review `git status` and the full diff for unintended changes to generated data, docs, or provider behavior.**
