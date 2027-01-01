import os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")

def wait(d):
    return WebDriverWait(d, 10)

def login(d, user, password):
    """Đăng nhập từ trạng thái sạch. Trả về True nếu vào được /dashboard."""
    d.get(BASE + "/login")
    d.delete_all_cookies()
    d.get(BASE + "/login")
    d.find_element(By.CSS_SELECTOR, "[data-testid=login-username]").send_keys(user)
    d.find_element(By.CSS_SELECTOR, "[data-testid=login-password]").send_keys(password)
    button = d.find_element(By.CSS_SELECTOR, "[data-testid=login-submit]")
    button.click()
    wait(d).until(EC.staleness_of(button))
    return "/dashboard" in d.current_url

class ProfilePage:
    FORM = "form[action$='/profile/password']"

    def __init__(self, d):
        self.d = d

    def open(self):
        self.d.get(BASE + "/profile")

    def inputs(self):
        return self.d.find_elements(By.CSS_SELECTOR, self.FORM + " label input")

    def change(self, current, new, confirm):
        """Gửi form, trả về ('success' | 'error' | 'none', nội dung thông báo)."""
        self.open()
        form = self.d.find_element(By.CSS_SELECTOR, self.FORM)
        # tắt kiểm tra của trình duyệt để máy chủ phải tự kiểm tra
        self.d.execute_script("arguments[0].noValidate = true", form)
        for name, value in (("current_password", current), ("password", new), ("password_confirmation", confirm)):
            form.find_element(By.NAME, name).send_keys(value)
        form.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
        wait(self.d).until(EC.staleness_of(form))
        for status, css in (("success", "[role=status]"), ("error", "[role=alert]")):
            found = self.d.find_elements(By.CSS_SELECTOR, css)
            if found:
                return status, found[0].text.replace("\n", " ")
        return "none", "Không có thông báo. URL: " + self.d.current_url

class SectionsPage:
    def __init__(self, d):
        self.d = d

    def open(self):
        self.d.get(BASE + "/sections")

    def search(self, keyword):
        self.open()
        box = self.d.find_element(By.NAME, "q")
        box.send_keys(keyword)
        self.d.find_element(By.CSS_SELECTOR, ".search-form button[type=submit]").click()
        wait(self.d).until(EC.staleness_of(box))

    def clear(self):
        box = self.d.find_element(By.NAME, "q")
        self.d.find_element(By.LINK_TEXT, "Xóa lọc").click()
        wait(self.d).until(EC.staleness_of(box))

    def rows(self):
        result = {}
        for tr in self.d.find_elements(By.CSS_SELECTOR, "table tbody tr"):
            cells = tr.find_elements(By.TAG_NAME, "td")
            if len(cells) < 6:
                continue
            buttons = cells[5].find_elements(By.TAG_NAME, "button")
            code = cells[0].find_element(By.CSS_SELECTOR, ".course-code").get_attribute("textContent").strip()
            result[code] = {
                "info": cells[0].text, "schedule": cells[1].text, "credits": cells[2].text.strip(),
                "size": cells[3].text.strip(), "status": cells[4].text.strip(),
                "button": None if not buttons else buttons[0].is_enabled(),
            }
        return result
