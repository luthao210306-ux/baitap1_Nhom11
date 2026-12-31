import os
from pathlib import Path

import pytest
import requests
from selenium import webdriver

from certificates_page import CertificatesPage

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")
EVIDENCE = Path("evidence")


def account(key):
    return os.environ[f"USER_{key}"], os.environ[f"PASS_{key}"]


@pytest.fixture
def driver(request):
    d = webdriver.Chrome()
    d.set_window_size(1366, 900)
    yield d
    EVIDENCE.mkdir(exist_ok=True)
    name = "".join(c if c.isalnum() or c in "-_" else "_" for c in request.node.name)
    d.save_screenshot(str(EVIDENCE / f"{name}.png"))
    d.quit()


@pytest.fixture
def page(driver):
    p = CertificatesPage(driver, BASE)
    for key in ("B", "A"):          # dọn pending, kết thúc ở tài khoản A
        p.login(*account(key))
        for _ in range(10):
            if not p.pending():
                break
            p.ask_cancel()
            p.answer(True)
        assert not p.pending(), "Không dọn được yêu cầu pending"
    p.open()
    return p


def session_of(driver):
    s = requests.Session()
    for c in driver.get_cookies():
        s.cookies.set(c["name"], c["value"])
    return s
