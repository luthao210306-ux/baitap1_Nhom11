"""Kiểm thử hộp đen chức năng Đăng nhập (/login) - LG01..LG07, GN01, GN02."""
import pytest

import config
from conftest import new_driver
from pages.login_page import LoginPage

MSG_NO_USER = "Vui lòng nhập thông tin username"
MSG_NO_PASS = "Vui lòng nhập thông tin password"
MSG_LONG_USER = "Username có nhiều nhất 50 ký tự"
MSG_LONG_PASS = "Password có nhiều nhất 50 ký tự"
MSG_INVALID = "Thông tin đăng nhập không hợp lệ."


# ---------- Hàm hỗ trợ ----------
def login(d, user, password, remember=False, use_enter=False):
    page = LoginPage(d)
    page.login(user, password, remember=remember, use_enter=use_enter)
    return page


def assert_not_logged_in(d):
    """Kiểm tra ở tab mới để ảnh chụp cuối test vẫn giữ trang có thông báo lỗi."""
    tab_chinh = d.current_window_handle
    d.switch_to.new_window("tab")
    ket_qua = LoginPage(d).open_dashboard()
    d.close()
    d.switch_to.window(tab_chinh)
    assert ket_qua == "/login", "Không được tạo phiên đăng nhập"


def reopen_with_remember_cookie(cookies):
    """Giả lập đóng/mở trình duyệt: chỉ giữ cookie ghi nhớ, bỏ cookie phiên."""
    d = new_driver()
    d.get(config.BASE_URL + "/login")
    d.delete_all_cookies()
    for c in cookies:
        if c["name"].startswith(config.REMEMBER_PREFIX):
            c.pop("sameSite", None)
            d.add_cookie(c)
    LoginPage(d).open_dashboard()
    return d


# ---------- Test case ----------
def test_TC_LG_01_giao_dien(driver):
    page = LoginPage(driver)
    page.open()
    for locator in (page.USERNAME, page.PASSWORD, page.REMEMBER, page.SUBMIT):
        assert page.element(locator).is_displayed()
    assert page.element(page.PASSWORD).get_attribute("type") == "password"


@pytest.mark.parametrize("use_enter", [False, True], ids=["TC_LG_02_nut", "TC_LG_03_enter"])
def test_dang_nhap_hop_le(driver, account, use_enter):
    login(driver, *account, use_enter=use_enter)
    assert LoginPage(driver).path() == "/dashboard"


def test_TC_LG_04_dang_nhap_bang_email(driver, account):
    if not config.SV_EMAIL or len(config.SV_EMAIL) > 50:
        pytest.skip("Cần SV_EMAIL dài không quá 50 ký tự")
    login(driver, config.SV_EMAIL, account[1])
    if LoginPage(driver).path() != "/dashboard":
        pytest.skip("Ứng dụng không nhận email (đặc tả cho phép: 'có thể')")


@pytest.mark.parametrize("user,password,messages", [
    ("", "", [MSG_NO_USER, MSG_NO_PASS]),
    ("", "abc12345", [MSG_NO_USER]),
    ("sv_khongtontai", "", [MSG_NO_PASS]),
    ("u" * 51, "abc12345", [MSG_LONG_USER]),
    ("sv_khongtontai", "p" * 51, [MSG_LONG_PASS]),
    ("u" * 51, "p" * 51, [MSG_LONG_USER, MSG_LONG_PASS]),
], ids=["TC_LG_05", "TC_LG_06", "TC_LG_07", "TC_LG_10", "TC_LG_13", "TC_LG_19"])
def test_loi_nhap_lieu(driver, user, password, messages):
    login(driver, user, password)
    assert LoginPage(driver).path() == "/login"
    for m in messages:
        assert m in LoginPage(driver).body()
    assert_not_logged_in(driver)


@pytest.mark.parametrize("user,password", [
    ("u" * 49, "abc12345"),
    ("u" * 50, "abc12345"),
    ("sv_khongtontai", "p" * 49),
    ("sv_khongtontai", "p" * 50),
    ("u", "abc12345"),
    ("sv_khongtontai", "p"),
    ("sv_khongtontai", "SaiMatKhau1"),
], ids=["TC_LG_08", "TC_LG_09", "TC_LG_11", "TC_LG_12", "TC_LG_14", "TC_LG_15", "TC_LG_18"])
def test_sai_thong_tin_va_bien_hop_le(driver, user, password):
    login(driver, user, password)
    assert LoginPage(driver).path() == "/login"
    assert MSG_INVALID in LoginPage(driver).body()
    assert MSG_LONG_USER not in LoginPage(driver).body()
    assert MSG_LONG_PASS not in LoginPage(driver).body()
    assert_not_logged_in(driver)


def test_TC_LG_16_dung_user_sai_password(driver, account):
    login(driver, config.SV_USERNAME_SAI, account[1] + "x")
    assert MSG_INVALID in LoginPage(driver).body()
    assert_not_logged_in(driver)


def test_TC_LG_17_sai_user_dung_password(driver, account):
    login(driver, "sv_khongtontai", account[1])
    assert MSG_INVALID in LoginPage(driver).body()
    assert_not_logged_in(driver)


def test_TC_LG_20_khong_lo_mat_khau(driver):
    secret = "BiMat_9x7Q"
    login(driver, "sv_khongtontai", secret)
    assert secret not in driver.current_url
    assert secret not in LoginPage(driver).body()
    assert secret not in driver.page_source


def test_TC_LG_21_chua_dang_nhap_vao_dashboard(driver):
    assert_not_logged_in(driver)


def test_TC_LG_22_co_ghi_nho(driver, account):
    login(driver, *account, remember=True)
    assert LoginPage(driver).path() == "/dashboard"
    cookies = driver.get_cookies()
    d = reopen_with_remember_cookie(cookies)
    try:
        assert LoginPage(d).path() == "/dashboard"
    finally:
        d.quit()


def test_TC_LG_23_khong_ghi_nho(driver, account):
    login(driver, *account, remember=False)
    cookies = driver.get_cookies()
    assert not [c for c in cookies if c["name"].startswith(config.REMEMBER_PREFIX)]


def test_TC_LG_24_dang_xuat_huy_ghi_nho(driver, account):
    login(driver, *account, remember=True)
    cookies = driver.get_cookies()      # cookie cũ, lấy trước khi đăng xuất
    LoginPage(driver).logout()
    assert_not_logged_in(driver)
    d = reopen_with_remember_cookie(cookies)
    try:
        assert LoginPage(d).path() == "/login"
    finally:
        d.quit()


def test_TC_LG_25_username_toan_khoang_trang(driver, account):
    login(driver, "     ", account[1])
    assert LoginPage(driver).path() == "/login"
    assert MSG_NO_USER in LoginPage(driver).body() or MSG_INVALID in LoginPage(driver).body()
    assert_not_logged_in(driver)
