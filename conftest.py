"""Project-wide pytest setup: one output folder per run, logging, Allure, fixtures."""

from __future__ import annotations

import logging
import platform
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections.abc import Generator, Iterator
from datetime import datetime
from importlib.metadata import version
from pathlib import Path
from typing import Any

import allure
import pytest
from playwright.sync_api import BrowserContext, Page, expect

from todomvc import config as settings
from todomvc.logger import get_logger, setup_file_logging, teardown_file_logging
from todomvc.pages import TodoPage

log = get_logger("session")

RUN_DIR_KEY = pytest.StashKey[Path]()
LOG_HANDLER_KEY = pytest.StashKey[logging.Handler]()
REPORT_DIR_KEY = pytest.StashKey[Path]()

RUN_DIR_PREFIX = "run_"
HISTORY_DIR_NAME = ".allure-history"


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register the reporting options: --reports-root, --no-allure-report, --keep-runs."""
    group = parser.getgroup("todomvc", "TodoMVC test-run reporting")
    group.addoption(
        "--reports-root",
        default="reports",
        help="Folder that holds the per-run output folders (default: reports).",
    )
    group.addoption(
        "--no-allure-report",
        action="store_true",
        default=False,
        help="Save raw Allure results only; don't build the HTML report.",
    )
    group.addoption(
        "--keep-runs",
        type=int,
        default=settings.KEEP_RUNS,
        help="How many run folders to keep under --reports-root; older ones are "
        "deleted (default: %(default)s; 0 keeps all).",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """Create the run folder and point logging, Allure and Playwright output into it.

    Runs ``tryfirst`` because allure-pytest and pytest-playwright read their
    output paths in their own ``pytest_configure``. Paths the user passes on
    the command line are left alone.
    """
    if config.option.help or config.option.collectonly:
        return

    root = Path(config.getoption("--reports-root"))
    run_dir = root / datetime.now().strftime(f"{RUN_DIR_PREFIX}%Y-%m-%d_%H-%M-%S")
    run_dir.mkdir(parents=True, exist_ok=True)
    config.stash[RUN_DIR_KEY] = run_dir

    if not config.option.allure_report_dir:
        config.option.allure_report_dir = str(run_dir / "allure-results")
    if not _passed_on_command_line(config, "--output"):
        config.option.output = str(run_dir / "playwright-artifacts")

    config.stash[LOG_HANDLER_KEY] = setup_file_logging(run_dir / "execution.log")
    _point_latest_link(root, run_dir)
    _prune_old_runs(root, keep=config.getoption("--keep-runs"))

    expect.set_options(timeout=settings.EXPECT_TIMEOUT_MS)

    log.info("=" * 80)
    log.info("Test run started; output folder: %s", run_dir.resolve())
    log.info("Settings file: %s", settings.ENV_FILE or "none (defaults and environment variables)")
    log.info("Base URL: %s", _base_url(config))
    log.info("Browser(s): %s", ", ".join(_browsers(config)))


def _passed_on_command_line(config: pytest.Config, option: str) -> bool:
    """Return whether ``option`` was given explicitly on the command line."""
    return any(arg == option or arg.startswith(f"{option}=") for arg in config.invocation_params.args)


def _base_url(config: pytest.Config) -> str:
    """Return --base-url from the command line, or ``BASE_URL`` from ``todomvc.config``."""
    return str(config.getoption("base_url") or settings.BASE_URL)


def _browsers(config: pytest.Config) -> list[str]:
    """Return the browsers selected with --browser (Chromium by default)."""
    return list(config.getoption("browser") or ["chromium"])


def _point_latest_link(root: Path, run_dir: Path) -> None:
    """Point ``<root>/latest`` at ``run_dir``; skipped quietly where symlinks aren't allowed."""
    latest = root / "latest"
    try:
        if latest.is_symlink() or latest.exists():
            latest.unlink()
        latest.symlink_to(run_dir.name, target_is_directory=True)
    except OSError:
        pass


def _prune_old_runs(root: Path, keep: int) -> None:
    """Delete all but the newest ``keep`` run folders; ``keep <= 0`` keeps everything."""
    if keep <= 0:
        return
    runs = sorted(p for p in root.glob(f"{RUN_DIR_PREFIX}*") if p.is_dir())
    for old in runs[:-keep]:
        shutil.rmtree(old, ignore_errors=True)


def pytest_runtest_logstart(nodeid: str, location: tuple[str, int | None, str]) -> None:
    """Log the start of each test."""
    log.info("-" * 80)
    log.info("START  %s", nodeid)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Generator[None, Any, None]:
    """Log each test's result and save the phase report on the item.

    Fixtures read the saved ``rep_call`` report to tell whether the test failed.
    """
    outcome = yield
    report: pytest.TestReport = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.when == "call" or (report.when == "setup" and not report.passed):
        level = logging.INFO if report.passed or report.skipped else logging.ERROR
        log.log(level, "%-6s %s (%.2fs)", report.outcome.upper(), item.nodeid, report.duration)
        if report.failed:
            log.error("Failure details:\n%s", report.longreprtext)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Write the Allure environment, build the HTML report and close the run log."""
    config = session.config
    run_dir = config.stash.get(RUN_DIR_KEY, None)
    if run_dir is None:
        return

    results_dir = Path(config.option.allure_report_dir)
    _write_allure_environment(config, results_dir)

    if not config.getoption("--no-allure-report"):
        history_dir = Path(config.getoption("--reports-root")) / HISTORY_DIR_NAME
        report_dir = _generate_allure_report(results_dir, run_dir / "allure-report", history_dir)
        if report_dir:
            config.stash[REPORT_DIR_KEY] = report_dir

    log.info("Test run finished with exit status %s", int(exitstatus))
    handler = config.stash.get(LOG_HANDLER_KEY, None)
    if handler:
        teardown_file_logging(handler)


def _write_allure_environment(config: pytest.Config, results_dir: Path) -> None:
    """Fill in the Environment panel of the Allure report."""
    results_dir.mkdir(parents=True, exist_ok=True)
    env = {
        "Base.URL": _base_url(config),
        "Browser": ", ".join(_browsers(config)),
        "Headed": str(config.getoption("headed")),
        "Viewport": f"{settings.VIEWPORT['width']}x{settings.VIEWPORT['height']}",
        "Python": platform.python_version(),
        "Playwright": version("playwright"),
        "OS": f"{platform.system()} {platform.release()} ({platform.machine()})",
    }
    lines = [f"{key}={value}" for key, value in env.items()]
    (results_dir / "environment.properties").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _generate_allure_report(results_dir: Path, report_dir: Path, history_dir: Path) -> Path | None:
    """Build the single-file HTML report, with trend data carried over from earlier runs.

    Allure reads trend data from ``<results>/history`` and writes the updated
    trend into the report's own ``history/`` folder. A single-file report
    doesn't produce that folder, so a second, standard build (into a temp
    folder) captures the updated history for the next run.
    """
    allure_cli = shutil.which("allure")
    if not allure_cli:
        log.warning("Allure CLI not found on PATH; skipped the HTML report. Raw results: %s", results_dir)
        return None

    if history_dir.is_dir():
        shutil.copytree(history_dir, results_dir / "history", dirs_exist_ok=True)

    cmd = [allure_cli, "generate", str(results_dir), "-o", str(report_dir), "--clean", "--single-file"]
    log.info("Generating Allure report: %s", " ".join(cmd))
    if not _run_allure(cmd):
        return None

    with tempfile.TemporaryDirectory() as tmp:
        if _run_allure([allure_cli, "generate", str(results_dir), "-o", tmp, "--clean"]):
            shutil.copytree(Path(tmp) / "history", history_dir, dirs_exist_ok=True)
    return report_dir


def _run_allure(cmd: list[str]) -> bool:
    """Run an Allure CLI command; log its output and return ``False`` if it fails."""
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        log.error("Allure command failed (%s):\n%s%s", " ".join(cmd), result.stdout, result.stderr)
    return result.returncode == 0


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter, exitstatus: int, config: pytest.Config
) -> None:
    """Print where this run's log, Allure results and report were saved."""
    run_dir = config.stash.get(RUN_DIR_KEY, None)
    if run_dir is None:
        return
    results_dir = Path(config.option.allure_report_dir).resolve()
    report_dir = config.stash.get(REPORT_DIR_KEY, None)
    write = terminalreporter.write_line
    terminalreporter.section("Run output")
    write(f"Run folder     : {run_dir.resolve()}")
    write(f"Execution log  : {(run_dir / 'execution.log').resolve()}")
    write(f"Allure results : {results_dir}")
    if report_dir:
        write(f"Allure report  : {(report_dir / 'index.html').resolve()}")
    else:
        write(f"Allure report  : not generated (view with: allure serve {results_dir})")


@pytest.fixture(scope="session")
def base_url(pytestconfig: pytest.Config) -> str:
    """Provide the application URL to Playwright: --base-url, else ``todomvc.config.BASE_URL``."""
    return _base_url(pytestconfig)


@pytest.fixture(scope="session", autouse=True)
def app_is_reachable(base_url: str) -> None:
    """Stop the run with exit code 3 if the app is down, instead of letting every test time out."""
    try:
        with urllib.request.urlopen(base_url, timeout=settings.REACHABILITY_TIMEOUT_S) as response:
            status = response.status
    except urllib.error.HTTPError as exc:
        log.error("Application under test returned HTTP %s: %s", exc.code, base_url)
        pytest.exit(f"Application under test returned HTTP {exc.code}: {base_url}", returncode=3)
    except (urllib.error.URLError, TimeoutError) as exc:
        log.error("Application under test is unreachable: %s (%s)", base_url, exc)
        pytest.exit(f"Application under test is unreachable: {base_url} ({exc})", returncode=3)
    log.info("Pre-flight check passed: %s returned HTTP %s", base_url, status)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    """Fix the viewport, locale and timezone, so runs behave the same on any machine."""
    return {
        **browser_context_args,
        "viewport": settings.VIEWPORT,
        "locale": settings.LOCALE,
        "timezone_id": settings.TIMEZONE_ID,
    }


@pytest.fixture(autouse=True)
def _default_timeouts(context: BrowserContext) -> None:
    """Apply the action and navigation timeouts from ``todomvc.config`` to every test."""
    context.set_default_timeout(settings.ACTION_TIMEOUT_MS)
    context.set_default_navigation_timeout(settings.NAVIGATION_TIMEOUT_MS)


@pytest.fixture
def todo_page(page: Page, request: pytest.FixtureRequest) -> Iterator[TodoPage]:
    """Provide an opened, empty TodoMVC page; attach failure evidence if the test fails.

    pytest-playwright gives each test a new browser context, so every test
    starts with an empty list and tests don't affect each other. The list is
    checked to be empty before the test runs, so broken isolation fails in
    setup instead of causing confusing failures later.
    """
    todo = TodoPage(page)
    todo.open()
    todo.todo_list.expect_empty()
    yield todo

    call_report = getattr(request.node, "rep_call", None)
    if call_report is not None and call_report.failed:
        _attach_failure_evidence(todo)


def _attach_failure_evidence(todo: TodoPage) -> None:
    """Attach a screenshot and the URL to the Allure report.

    Best effort: a problem here is logged, never raised, so it can't hide the
    real test failure.
    """
    log.info("Attaching failure evidence to the Allure report")
    kinds = allure.attachment_type
    try:
        allure.attach(todo.screenshot(), name="screenshot-on-failure", attachment_type=kinds.PNG)
        allure.attach(todo.url, name="url-on-failure", attachment_type=kinds.URI_LIST)
    except Exception as exc:
        log.warning("Could not attach failure evidence: %s", exc)
