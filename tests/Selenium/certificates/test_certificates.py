import os
import threading
from urllib.parse import urlparse

import pytest
import requests
from selenium.webdriver.common.by import By

from conftest import BASE, account, session_of

VALID = dict(type="enrollment", purpose="student_loan", quantity="1",
             email="sv@example.com", delivery="office", confirm=True)


def send(page, **changes):
    page.open()
    page.fill(**{**VALID, **changes})
    page.submit()


def expect_ok(page, before):
    assert "CERT_REQUEST_CREATED" in page.codes()
    assert len(page.rows()) == before + 1


def expect_error(page, code, before):
    assert code in page.codes()
    page.open()
    assert len(page.rows()) == before


def test_TC01_chua_dang_nhap(driver):
    driver.get(BASE + "/certificates")
    assert "/login" in driver.current_url


def test_TC02_student_id_gia(page):
    before = len(page.rows())
    page.fill(**VALID)
    page.d.execute_script(
        "const i=document.createElement('input'); i.type='hidden'; i.name='student_id';"
        "i.value='999999'; arguments[0].form.appendChild(i);", page.el("type"))
    page.submit()
    expect_ok(page, before)


def test_TC03_hop_le(page):
    before = len(page.rows())
    send(page)
    expect_ok(page, before)
    assert "Chờ xử lý" in page.rows()[0]


def test_TC04_form_trong(page):
    before = len(page.rows())
    page.fill(type="", purpose="", quantity="", email="", delivery="", confirm=False)
    page.submit()
    codes = page.codes()
    for name in ("TYPE", "PURPOSE", "QUANTITY", "EMAIL", "DELIVERY", "CONFIRM"):
        assert f"CERT_{name}_REQUIRED" in codes
    page.open()
    assert len(page.rows()) == before


@pytest.mark.parametrize("field,value,code", [
    ("type", "", "CERT_TYPE_REQUIRED"), ("purpose", "", "CERT_PURPOSE_REQUIRED"),
    ("quantity", "", "CERT_QUANTITY_REQUIRED"), ("email", "", "CERT_EMAIL_REQUIRED"),
    ("delivery", "", "CERT_DELIVERY_REQUIRED"), ("confirm", False, "CERT_CONFIRM_REQUIRED"),
], ids=list("abcdef"))
def test_TC05_thieu(page, field, value, code):
    before = len(page.rows())
    send(page, **{field: value})
    expect_error(page, code, before)


@pytest.mark.parametrize("field,code", [
    ("type", "CERT_TYPE_INVALID"), ("purpose", "CERT_PURPOSE_INVALID"),
    ("delivery", "CERT_DELIVERY_INVALID")])
def test_TC06_gia_tri_la(page, field, code):
    before = len(page.rows())
    send(page, **{field: "xxx"})
    expect_error(page, code, before)


@pytest.mark.parametrize("value", ["", "     "], ids=["trong", "khoang_trang"])
def test_TC07_muc_dich_khac_trong(page, value):
    before = len(page.rows())
    send(page, purpose="other", other=value)
    expect_error(page, "CERT_OTHER_PURPOSE_REQUIRED", before)


@pytest.mark.parametrize("value", ["a" * 9, "a" * 501, "   " + "a" * 9 + "   "],
                         ids=["9", "501", "9_trim"])
def test_TC08_do_dai_sai(page, value):
    before = len(page.rows())
    send(page, purpose="other", other=value)
    expect_error(page, "CERT_OTHER_PURPOSE_LENGTH", before)


@pytest.mark.parametrize("value", ["ă" * 10, "a" * 11, "a" * 499, "a" * 500,
                                   "😀" * 500, "   " + "a" * 10 + "   "],
                         ids=["10", "11", "499", "500", "500_emoji", "10_trim"])
def test_TC09_do_dai_dung(page, value):
    before = len(page.rows())
    send(page, purpose="other", other=value)
    expect_ok(page, before)


@pytest.mark.parametrize("qty", ["1", "2", "4", "5"])
def test_TC10_so_luong_dung(page, qty):
    before = len(page.rows())
    send(page, quantity=qty)
    expect_ok(page, before)


@pytest.mark.parametrize("qty", ["0", "6", "-1", "1.5"])
def test_TC11_so_luong_sai(page, qty):
    before = len(page.rows())
    send(page, quantity=qty)
    expect_error(page, "CERT_QUANTITY_INVALID", before)


@pytest.mark.parametrize("email", ["abc", "a@", "@b.com", "a b@c.com"])
def test_TC12_email_sai(page, email):
    before = len(page.rows())
    send(page, email=email)
    expect_error(page, "CERT_EMAIL_INVALID", before)


def test_TC13_giu_gia_tri(page):
    send(page, quantity="6")
    assert page.el("email").get_attribute("value") == VALID["email"]
    assert page.el("purpose").get_attribute("value") == VALID["purpose"] or \
        page.d.find_element(By.CSS_SELECTOR, "[value='student_loan']").is_selected()


def test_TC14_nhap_lai(page):
    before = page.rows()
    page.fill(**VALID)
    page.click("reset-form")
    assert page.el("email").get_attribute("value") != VALID["email"]
    assert not page.el("confirm").is_selected()
    assert page.rows() == before


def test_TC15_trung(page):
    send(page)
    before = len(page.rows())
    send(page)
    expect_error(page, "CERT_REQUEST_DUPLICATE", before)


def test_TC16_khac_loai(page):
    send(page)
    before = len(page.rows())
    send(page, type="transcript")
    expect_ok(page, before)


@pytest.mark.skipif(not os.getenv("BASE_URL_2"), reason="cần server thứ hai")
def test_TC17_dong_thoi(page):
    token = page.token()
    path = page.el("type").find_element(By.XPATH, "./ancestor::form").get_attribute("action")
    path = urlparse(path).path
    data = {"_token": token, "certificate_type": "enrollment", "purpose": "student_loan",
            "quantity": "1", "contact_email": "sv@example.com",
            "delivery_method": "office", "confirm_information": "1"}
    barrier, codes = threading.Barrier(2), []

    def post(base, session):
        barrier.wait()
        codes.append(session.post(base + path, data=data, timeout=30).status_code)

    threads = [threading.Thread(target=post, args=(b, session_of(page.d)))
               for b in (BASE, os.environ["BASE_URL_2"])]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    page.open()
    print("HTTP:", codes)
    assert len(codes) == 2 and all(c < 400 for c in codes)
    assert len(page.pending()) == 1


def test_TC18_thu_tu_va_cot(page):
    send(page, email="first@example.com")
    send(page, type="transcript", email="second@example.com", quantity="2")
    rows = page.rows()
    assert "second@example.com" in rows[0] and "first@example.com" in rows[1]
    assert len(page.d.find_elements(By.CSS_SELECTOR, "table thead th")) >= 8


def test_TC19_huy_va_dang_ky_lai(page):
    send(page)
    before = len(page.rows())
    page.ask_cancel()
    page.answer(True)
    assert "CERT_REQUEST_CANCELLED" in page.codes()
    assert len(page.rows()) == before and "Đã hủy" in page.rows()[0]
    send(page)
    expect_ok(page, before)


def test_TC20_chon_khong(page):
    send(page)
    before = page.rows()
    page.ask_cancel()
    page.answer(False)
    page.open()
    assert page.rows() == before


def test_TC21_huy_lai(page):
    send(page)
    url, data = page.cancel_request()
    page.ask_cancel()
    page.answer(True)
    res = session_of(page.d).post(url, data=data, timeout=30)
    assert "CERT_CANCEL_NOT_ALLOWED" in res.text


def test_TC22_huy_cua_nguoi_khac(page):
    send(page)
    url, data = page.cancel_request()
    page.login(*account("B"))
    data["_token"] = page.token()
    res = session_of(page.d).post(url, data=data, timeout=30)
    assert res.status_code == 404
    page.login(*account("A"))
    assert len(page.pending()) == 1


def test_TC23_khong_thay_lich_su(page):
    send(page, email="only-a@example.com")
    assert "only-a@example.com" in page.text()
    page.login(*account("B"))
    assert "only-a@example.com" not in page.text()
