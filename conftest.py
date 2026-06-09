import pytest
from pathlib import Path
import os
from datetime import datetime
import re

ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

import logging

LOG_DIR = Path("logs")
last_folder = None
log_file = None


def pytest_configure(config):
    
    # Set the format for captured logs in reports (replaces log_format)
    config.option.log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    config.option.log_date_format = "%Y-%m-%d %H:%M:%S"
    config.option.reportchars = "pfE"
    # config.option.tbstyle = "no"
    config.option.quiet = True

@pytest.hookimpl(tryfirst=True)
def pytest_runtest_logreport(report):

    global last_folder
    global log_file
    
    package_name = Path(report.fspath).parent.name
    current_folder = Path(report.fspath).parent

    if current_folder != last_folder:
        
        # we've switched folder
        log_folder = LOG_DIR / current_folder
        os.makedirs(log_folder, exist_ok=True)
        dt_now = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_folder / f"{package_name}_{dt_now}.log"

    last_folder = current_folder
    
    bad_sections = ["Captured log setup", "Captured log call", "Captured log teardown", "PASSES"]
    
    report.sections = [
        section for section in report.sections 
        if section[0] not in bad_sections
    ]

    if report.caplog:

        if report.when == "setup" and report.failed:

            log = report.caplog
            log += f"\nFIXTURE FAULT --> {report.longrepr.reprcrash.message}"
            l = log.encode("ascii", "ignore").decode("ascii")
            l = ANSI_ESCAPE.sub('', l)
            entry = f"--- Test: {report.nodeid} ---\n{l}\n\n\n"

            # Write this test's log straight to the file
            with open(log_file, "a", encoding="ascii") as f:
                f.write(entry)

        elif report.when == "call":

            log = report.caplog
            if report.failed:
                log += f"\nTEST FAILED --> {report.longrepr.reprcrash.message}"
            l = log.encode("ascii", "ignore").decode("ascii")
            l = ANSI_ESCAPE.sub('', l)
            entry = f"--- Test: {report.nodeid} ---\n{l}\n\n\n"

            # Write this test's log straight to the file
            with open(log_file, "a", encoding="ascii") as f:
                f.write(entry)
        
        elif report.when == "teardown" and report.failed:

            log = report.caplog
            log += f"\nFIXTURE FAULT --> {report.longrepr.reprcrash.message}"
            l = log.encode("ascii", "ignore").decode("ascii")
            l = ANSI_ESCAPE.sub('', l)
            entry = f"--- Test: {report.nodeid} ---\n{l}\n\n\n"
            
            # Write this test's log straight to the file
            with open(log_file, "a", encoding="ascii") as f:
                f.write(entry)


@pytest.fixture
def logger(request):
    """Provides a logger named after the current test function."""
    # Use the test node's name for the logger name
    
    # Optional: Set a specific level for this fixture
    logger_instance = logging.getLogger(request.node.name)
    logger_instance.setLevel(logging.DEBUG)
    logger_instance.propagate = True
    return logger_instance








@pytest.fixture
def setup_fail(logger):

    logger.info("Initialising setup_fail fixture...")
    raise RuntimeError("Setup Fail fixture failing in setup")

@pytest.fixture
def teardown_fail(logger):

    logger.info("Initialising teardown_fail fixture...")

    yield
    raise RuntimeError("Setup Fail fixture failing in teardown")