import os
import pytest
from pages import BASE, ProfilePage, login

USER = os.getenv("PW_USER", "sv006")
OLD = os.getenv("PW_PASSWORD", "Lab@12345")
NEW = "Moi@12345"

def of_length(n):
    return ("Ab1" + "x" * n)[:n]

@pytest.fixture
def page(make_driver):
    d = make_driver()
    assert login(d, USER, OLD), f"Không đăng nhập được {USER}. Hãy import lại CSDL mẫu."
    return ProfilePage(d)

def restore(page, current):
    """Đổi về mật khẩu mẫu ngay trong phiên đang mở."""
    status, message = page.change(current, OLD, OLD)
    if status != "success":
        pytest.exit(f"Không khôi phục được mật khẩu ({message}). Import lại CSDL rồi chạy tiếp.")

@pytest.mark.parametrize("new", [NEW, of_length(8), of_length(64)],
                         ids=["TC_PW_01", "TC_PW_05", "TC_PW_06"])
def test_valid(page, make_driver, new):
    status, message = page.change(OLD, new, new)
    assert status == "success", f"Mong đợi đổi thành công, thực tế: {status} - {message}"
    try:
        # ô đăng nhập giới hạn 50 ký tự (LG02) nên không đăng nhập thử mật khẩu dài hơn
        if len(new) <= 50:
            probe = make_driver()
            assert not login(probe, USER, OLD), "Mật khẩu cũ vẫn đăng nhập được"
            assert login(probe, USER, new), "Mật khẩu mới không đăng nhập được"
    finally:
        restore(page, new)

INVALID = {
    "TC_PW_02": ("Sai@12345", NEW, NEW),
    "TC_PW_03": ("", NEW, NEW),
    "TC_PW_04": (OLD, of_length(7), of_length(7)),
    "TC_PW_07": (OLD, of_length(65), of_length(65)),
    "TC_PW_08": (OLD, "abcdefgh", "abcdefgh"),
    "TC_PW_09": (OLD, "12345678", "12345678"),
    "TC_PW_10": (OLD, NEW, "Khac@12345"),
    "TC_PW_11": (OLD, NEW, NEW.lower()),
    "TC_PW_12": (OLD, OLD, OLD),
    "TC_PW_13": (OLD, "", ""),
    "TC_PW_14": (OLD, NEW, ""),
}

@pytest.mark.parametrize("current,new,confirm", INVALID.values(), ids=INVALID.keys())
def test_invalid(page, make_driver, current, new, confirm):
    status, message = page.change(current, new, confirm)
    if status == "success" and new != OLD:
        restore(page, new)
        pytest.fail(f"Mong đợi báo lỗi, thực tế đổi thành công: {message}")
    assert status == "error", f"Mong đợi báo lỗi, thực tế: {status} - {message}"
    assert login(make_driver(), USER, OLD), "Mật khẩu đang dùng đã bị thay đổi"

def test_TC_PW_15(page):
    page.open()
    types = [i.get_attribute("type") for i in page.inputs()]
    assert types == ["password"] * 3, f"Kiểu các ô: {types}"

def test_TC_PW_16(page):
    status, message = page.change(OLD, NEW, NEW)
    assert status == "success", message
    try:
        page.open()
        assert "/profile" in page.d.current_url, "Phiên hiện tại bị kết thúc"
    finally:
        restore(page, NEW)

def test_TC_PW_17(page, make_driver):
    other = make_driver()
    assert login(other, USER, OLD)
    status, message = page.change(OLD, NEW, NEW)
    assert status == "success", message
    try:
        other.get(BASE + "/profile")
        assert "/login" in other.current_url, "Phiên khác vẫn còn hiệu lực"
    finally:
        restore(page, NEW)
