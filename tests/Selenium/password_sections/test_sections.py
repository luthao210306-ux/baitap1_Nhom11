import os
import pytest
from selenium.webdriver.common.by import By
from pages import SectionsPage, login

USER = os.getenv("CS_USER", "sv001")
PASSWORD = os.getenv("CS_PASSWORD", "Lab@12345")
TERM = "Học kỳ 1 năm học 2026–2027"
SIZES = {"BG101-01": "5/99", "BG102-01": "4/99", "BG103-01": "2/99", "BG104-01": "1/99",
         "BG105-01": "1/99", "HP101": "1/2", "HP102": "2/2", "HP201": "1/2", "HP301": "1/2"}
needs_setup = pytest.mark.skipif(os.getenv("CS_SETUP") != "1",
                                 reason="Cần import setup_data.sql rồi đặt CS_SETUP=1")

@pytest.fixture
def page(make_driver):
    d = make_driver()
    assert login(d, USER, PASSWORD)
    p = SectionsPage(d)
    p.open()
    return p

def test_TC_CS_01(page):
    body = page.d.find_element(By.TAG_NAME, "body").get_attribute("innerText")
    headings = " ".join(h.get_attribute("textContent") for h in page.d.find_elements(By.CSS_SELECTOR, "h1"))
    assert TERM in headings, "Tiêu đề không có tên học kỳ"
    assert body.count(TERM) == 1, f"Tên học kỳ xuất hiện {body.count(TERM)} lần"

def test_TC_CS_02(page):
    rows = page.rows()
    assert rows, "Không có lớp nào"
    for code, r in rows.items():
        assert len(r["info"].split("\n")) >= 3, f"{code}: thiếu mã lớp, tên hoặc mã môn"
        assert "Thứ" in r["schedule"] and ":" in r["schedule"], f"{code}: thiếu lịch"
        assert r["credits"].isdigit() and "/" in r["size"], f"{code}: thiếu tín chỉ hoặc sĩ số"
        assert r["status"] in ("Còn chỗ", "Đã đầy"), f"{code}: trạng thái '{r['status']}'"

def test_TC_CS_03(page):
    actual = {c: r["size"] for c, r in page.rows().items() if c in SIZES}
    assert actual == SIZES, f"Sĩ số khác CSDL mẫu: {actual}"

@needs_setup
def test_TC_CS_04(page):
    assert page.rows()["HP301"]["size"] == "1/2", f"HP301: {page.rows()['HP301']['size']}"

@needs_setup
def test_TC_CS_05(page):
    page.search("TEST-DRAFT")
    assert not page.rows(), "Lớp chưa công bố vẫn hiển thị"

@needs_setup
def test_TC_CS_06(page):
    page.search("TEST-OLDTERM")
    assert not page.rows(), "Lớp của học kỳ không hoạt động vẫn hiển thị"

SEARCH = {
    "TC_CS_07": ("BG101-01", {"BG101-01"}),
    "TC_CS_08": ("HP201", {"HP201"}),
    "TC_CS_09": ("Kiểm thử phần mềm", {"HP101"}),
    "TC_CS_10": ("Kiểm thử", {"HP101", "HP201", "HP301"}),
    "TC_CS_11": ("XYZ999", set()),
    "TC_CS_13": ("%", set()),
}

@pytest.mark.parametrize("keyword,expected", SEARCH.values(), ids=SEARCH.keys())
def test_search(page, keyword, expected):
    page.search(keyword)
    actual = set(page.rows())
    assert actual == expected, f"Tìm '{keyword}' ra: {sorted(actual)}"

def test_TC_CS_12(page):
    before = set(page.rows())
    page.search("HP201")
    page.clear()
    assert set(page.rows()) == before, f"Sau khi xóa lọc: {sorted(page.rows())}"
    assert page.d.find_element(By.NAME, "q").get_attribute("value") == ""

def test_TC_CS_14(page):
    r = page.rows()["HP102"]
    assert (r["size"], r["status"], r["button"]) == ("2/2", "Đã đầy", False), f"HP102: {r['size']}, {r['status']}, nút bật={r['button']}"

def test_TC_CS_15(page):
    r = page.rows()["HP101"]
    assert (r["size"], r["status"], r["button"]) == ("1/2", "Còn chỗ", True), f"HP101: {r['size']}, {r['status']}, nút bật={r['button']}"
