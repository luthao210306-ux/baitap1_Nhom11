import os
import pathlib
import re

import pytest
from selenium import webdriver

import config


def new_driver():
    opts = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        opts.add_argument("--headless=new")
    if os.getenv("CHROME_NO_SANDBOX") == "1":
        opts.add_argument("--no-sandbox")
    opts.add_argument("--window-size=1280,800")
    return webdriver.Chrome(options=opts)


@pytest.fixture
def driver():
    d = new_driver()   # mỗi test case dùng một trình duyệt sạch
    yield d
    d.quit()


@pytest.fixture(scope="session")
def account():
    if not config.SV_USERNAME or not config.SV_PASSWORD:
        pytest.skip("Chưa đặt SV_USERNAME / SV_PASSWORD")
    return config.SV_USERNAME, config.SV_PASSWORD


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Chụp màn hình khi FAIL, hoặc mọi test case nếu CAPTURE=1."""
    outcome = yield
    report = outcome.get_result()
    d = item.funcargs.get("driver")
    if report.when == "call" and d and (report.failed or config.CAPTURE):
        folder = pathlib.Path(__file__).parent / "screenshots"
        folder.mkdir(exist_ok=True)
        found = re.search(r"TC_LG_\d+", item.name)
        name = found.group(0) if found else re.sub(r"\W", "_", item.name)
        try:
            d.save_screenshot(str(folder / f"{name}_{report.outcome}.png"))
        except Exception:
            pass   # trình duyệt đã đóng trong test case
