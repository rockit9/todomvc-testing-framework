# TodoMVC — testing framework

UI test automation for the [TodoMVC demo app](https://demo.playwright.dev/todomvc/#/),
covering all seven requirements from the test task on top of a small, layered framework
built on the Page Object Model with Page Elements. The requirement-to-test mapping and full
test inventory are in [docs/COVERAGE.md](docs/COVERAGE.md).

## Stack

- Python 3.12 (managed via [Poetry](https://python-poetry.org/))
- Playwright + Pytest (UI), via `pytest-playwright`
- Allure (reporting) and the standard-library `logging` module (run log)
- `python-dotenv` (optional `.env` settings file)
- Chromium, downloaded and managed by Playwright (no manual browser or driver setup)

## Setup

Requires Python 3.12 and [Poetry](https://python-poetry.org/) for dependency/virtualenv
management.

0. Install Python 3.12, if you don't have it yet. The project requires exactly 3.12
   (any 3.12.x release); Poetry refuses other versions. Check first -- if this prints
   `Python 3.12.x`, skip to step 1:

```bash
python3.12 --version
```

   Otherwise, install it for your system:

   **macOS** -- with [Homebrew](https://brew.sh/) (install Homebrew first if `brew` isn't
   found):

```bash
brew install python@3.12
```

   Or download the macOS installer from
   [python.org/downloads](https://www.python.org/downloads/) (pick the latest 3.12.x).
   Don't rely on the built-in `/usr/bin/python3`: it's Apple's Python 3.9, too old for
   this project and unable to install Poetry.

   **Linux (Ubuntu)** -- Ubuntu 24.04 includes Python 3.12; on other Ubuntu releases,
   add the [deadsnakes PPA](https://launchpad.net/~deadsnakes/+archive/ubuntu/ppa) first:

```bash
sudo add-apt-repository ppa:deadsnakes/ppa    # not needed on Ubuntu 24.04
sudo apt update
sudo apt install python3.12 python3.12-venv
```

1. Install Poetry:

```bash
brew install poetry                  # macOS
pipx install poetry                  # any OS, if you use pipx
```

(see the [Poetry install docs](https://python-poetry.org/docs/#installation) for other
options). The official `curl` installer also works, but pipe it into the Python from
step 0 -- not into plain `python3`, which on macOS is Apple's Python and fails with
*"This build of python cannot create venvs without using symlinks"*:

```bash
curl -sSL https://install.python-poetry.org | python3.12 -
```

2. Install Allure CLI (optional -- only needed to render the HTML report; without it,
   tests still run and raw results are left in `allure-results/`, see Reporting below):

Allure needs Java, since the commandline itself is Java-based. On macOS, Homebrew
installs both:

```bash
brew install allure
```

On Linux (Ubuntu/Debian), install Java and the Allure `.deb` package from its GitHub
releases:

```bash
sudo apt install default-jre
curl -LO https://github.com/allure-framework/allure2/releases/download/2.43.0/allure_2.43.0-1_all.deb
sudo dpkg -i allure_2.43.0-1_all.deb
allure --version                     # check: 2.43.0
```

(see the [Allure install docs](https://allurereport.org/docs/install/) for other options).

3. Then install the project's dependencies and the browser in the **root** folder:

```bash
poetry install
poetry run playwright install chromium
poetry run pre-commit install        # optional -- enables the git hooks, for contributors
cp .env.example .env                 # optional -- then edit the values you want to change
```

`poetry install` creates the project's virtualenv in `.venv/` inside the root folder (set
in `poetry.toml`); you never need to create or activate it yourself, since every command
here goes through `poetry run`. If `poetry install` reports that the current Python
version isn't supported, Poetry picked an older Python -- point it at the one from step 0
and install again:

```bash
poetry env use python3.12
poetry install
```

To use the virtualenv directly, select `.venv/bin/python` as the interpreter in your IDE,
or activate it in the shell with `source .venv/bin/activate` and drop the `poetry run`
prefix.

### Configuration

No `.env` file is needed: every setting has a working default in `src/todomvc/config.py`.
To change settings, create your own `.env` in the root folder (start from `.env.example`)
and set only the values you need; anything you leave out keeps its default. `.env` is
git-ignored, so local settings never get committed.

To keep several setups side by side (for example one per environment), point
`TODOMVC_ENV_FILE` at any other file; a relative path is resolved from where you run
pytest, and a missing file stops the run with a clear error:

```bash
TODOMVC_ENV_FILE=.env.staging poetry run pytest
```

When the same setting is set in more than one place, the first match wins:

1. `--base-url` on the command line (base URL only)
2. a real environment variable, e.g. `TODOMVC_EXPECT_TIMEOUT_MS=8000 poetry run pytest`
3. the `.env` file (or the file in `TODOMVC_ENV_FILE`)
4. the default in `src/todomvc/config.py`

The settings file each run used is written at the top of its `execution.log`.
Available settings:

| Variable                         | Meaning                                    | Default                                |
|----------------------------------|--------------------------------------------|----------------------------------------|
| `TODOMVC_BASE_URL`               | App under test                             | `https://demo.playwright.dev/todomvc/` |
| `TODOMVC_ACTION_TIMEOUT_MS`      | Timeout for clicks, typing, etc. (ms)      | `10000`                                |
| `TODOMVC_NAVIGATION_TIMEOUT_MS`  | Timeout for page loads (ms)                | `30000`                                |
| `TODOMVC_EXPECT_TIMEOUT_MS`      | How long `expect_*` checks retry (ms)      | `5000`                                 |
| `TODOMVC_REACHABILITY_TIMEOUT_S` | Pre-flight check of the app URL (s)        | `15`                                   |
| `TODOMVC_KEEP_RUNS`              | Run folders kept under `reports/`          | `10` (`0` keeps all)                   |

## Additional tools

- **[Poetry](https://python-poetry.org/)** — dependency and virtualenv management. Replaces
  `venv` + `requirements.txt`: it pins exact versions of every package, including indirect
  ones, in `poetry.lock` for reproducible installs, while `pyproject.toml` declares the
  project's dependencies and tool configuration in one place. Use it via `poetry install`
  (see Setup above), `poetry run <cmd>` to run anything inside the managed venv, and
  `poetry add <package>` to add a new dependency.

- **[Allure](https://allurereport.org/)** — HTML test reporting. Chosen over a plain pytest
  report because every action and check in the framework is recorded as a named step
  (`[New todo input] fill with 'Buy milk'`, `[Todo list] expect exactly [...]`), so a
  failure shows *which* step broke, with a screenshot and the page URL attached. It runs
  automatically on every `poetry run pytest` -- nothing to invoke by hand -- and builds a
  single-file `index.html` that opens without a server. Trend charts carry over between
  runs. Rendering needs the Allure commandline (`brew install allure`); without it, raw
  results are still written and can be viewed later with `allure serve <allure-results-dir>`.

- **[ruff](https://docs.astral.sh/ruff/)** — linting and formatting. One fast binary
  replacing the usual flake8 + isort + black combination; it also checks that every
  class, method, function and test has a docstring. It's a dev-only dependency
  (`poetry install` includes it by default):

  ```bash
  poetry run ruff check .             # lint
  poetry run ruff format .            # auto-format
  poetry run ruff format --check .    # see formatting diffs without applying them
  ```

- **[mypy](https://mypy.readthedocs.io/)** — static type checking in strict mode, across the
  framework, tests and `conftest.py`:

  ```bash
  poetry run mypy
  ```

- **[pre-commit](https://pre-commit.com/)** — runs ruff, mypy, `poetry check --lock` and a
  few file checks (whitespace, YAML/TOML syntax, large files, private keys) on every
  `git commit`. ruff and mypy run from the Poetry venv, so the hook uses exactly the
  versions pinned in `poetry.lock`:

  ```bash
  poetry run pre-commit run --all-files    # run every hook on demand
  ```

## Run

```bash
poetry run pytest                                   # whole suite, headless Chromium
poetry run pytest tests/test_delete_todo.py         # one module
poetry run pytest -k "non_english"                  # by test name
poetry run pytest --headed --slowmo 300             # watch the browser
poetry run pytest -o log_cli=true                   # also print the step log to the console
poetry run pytest --browser firefox                 # another engine (run `playwright install firefox` first)
poetry run pytest --base-url https://example.com/todomvc/   # another deployment
```

Exit code is pytest's: `0` if every selected test passed, `1` if any failed — suitable as
a CI pass/fail gate. Before any test runs, a pre-flight check requests the app URL once;
if the app is down or returns an HTTP error, the run stops straight away with one clear
message and exit code `3`, instead of every test timing out on its own.

Every invocation gets its own `reports/run_<date>_<time>/` folder (see Reporting below),
set up by hooks in the root `conftest.py`. Extra options: `--reports-root <dir>` to write
run folders elsewhere, `--keep-runs N` to change how many are kept, and
`--no-allure-report` to skip building the HTML report.

Tests are independent: each gets a fresh browser context, so every test starts from an
empty todo list, and the suite passes in any order. It is designed to run sequentially;
parallel execution (pytest-xdist) isn't supported.

## Reporting

Every pytest run creates its own `reports/run_<date>_<time>/`; `reports/latest` always
points to the most recent one. Open its report:

```
reports/
├── latest -> run_2026-12-16_22-42-56
├── .allure-history/                       Allure trend data, carried from run to run
└── run_2026-12-16_22-42-56/
    ├── allure-report/
    │   └── index.html                     open this -- single file, no server needed
    ├── execution.log                      step-by-step log: every page-object and element
    │                                      action and check, each test's result and duration
    ├── allure-results/                    raw Allure results consumed to build index.html
    └── playwright-artifacts/              Playwright trace.zip for each failed test
```

```bash
open reports/latest/allure-report/index.html                              # macOS
poetry run playwright show-trace reports/latest/playwright-artifacts/<test>/trace.zip
```

Older run folders are deleted automatically; the newest 10 are kept by default.

## Project structure

```
.
├── src/todomvc/
│   ├── config.py                       base URL, timeouts, viewport, locale; loads .env (single source of truth)
│   ├── logger.py                       logging setup: one log file per run
│   ├── steps.py                        writes each action to the log and as an Allure step
│   ├── elements/                       Page Elements: each UI control is an object with its own methods
│   │   ├── base_element.py             BaseElement: click/hover, auto-waiting expect_* checks
│   │   ├── simple_elements.py          Button, Label, TextInput, Checkbox, Link, TodoCounter
│   │   └── todo_item.py                TodoItem (a row built from smaller elements), TodoList
│   └── pages/                          Page Objects: pages built from page elements
│       ├── base_page.py                navigation: open, reload, back, screenshot
│       └── todo_page.py                TodoPage elements + user-level actions, Filter enum
├── tests/
│   ├── test_add_todo.py                adding todos (English, non-English, numbers)
│   ├── test_complete_todo.py           completing todos, Completed view
│   ├── test_delete_todo.py             deleting todos, absence from every view
│   ├── test_filters.py                 All / Active / Completed filters, navigation
│   └── test_edge_cases.py              input validation, XSS safety, counter, editing
├── test_data/
│   └── todos.py                        all test inputs, kept apart from test logic
├── docs/
│   └── COVERAGE.md                     requirement-to-test mapping, extra coverage, test inventory
├── conftest.py                         run folder, logging, Allure, pre-flight check, fixtures
├── pytest.ini                          default pytest options, log format
├── .env.example                        template for your own .env settings file
├── pyproject.toml                      dependencies, ruff and mypy configuration
└── .pre-commit-config.yaml             git hooks: ruff, mypy, file checks
```
