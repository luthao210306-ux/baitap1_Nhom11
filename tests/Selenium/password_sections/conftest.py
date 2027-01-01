import csv, os, pathlib, re, datetime
import pytest
from selenium import webdriver
from testcases import ALL

HERE = pathlib.Path(__file__).parent
OUT = HERE / "artifacts"
RESULTS = {}

def new_driver():
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    return webdriver.Chrome(options=options)

@pytest.fixture
def make_driver(request):
    created = []
    def make():
        d = new_driver()
        created.append(d)
        request.node.drivers = created
        return d
    yield make
    for d in created:
        d.quit()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    match = re.search(r"TC_(PW|CS)_\d\d", item.name)
    if not match or not (report.when == "call" or report.outcome != "passed"):
        return
    tc = match.group(0)
    OUT.mkdir(exist_ok=True)
    note = ""
    if report.failed:
        note = str(call.excinfo.value).split("\n")[0][:300]
    elif report.skipped:
        note = str(call.excinfo.value)[:300]
    for i, d in enumerate(getattr(item, "drivers", [])[:1]):
        if report.when == "call":
            d.save_screenshot(str(OUT / f"{tc}.png"))
    status = {"passed": "PASS", "failed": "FAIL", "skipped": "CHƯA CHẠY"}[report.outcome]
    if report.failed and report.when != "call":
        status = "LỖI MÔI TRƯỜNG"
    RESULTS[tc] = (status, note or "Đúng như mong đợi")

def pytest_sessionfinish(session):
    if not RESULTS:
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    with open(OUT / f"ket_qua_{stamp}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Mã TC", "Yêu cầu", "Mô tả", "Mong đợi", "Kết quả", "Thực tế / ghi chú"])
        for tc in sorted(RESULTS):
            t = ALL[tc]
            w.writerow([tc, t[1], t[3], t[4], *RESULTS[tc]])
