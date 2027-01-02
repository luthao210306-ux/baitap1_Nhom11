"""Page Object của trang /login và thao tác đăng xuất."""
from urllib.parse import urlparse

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config


class LoginPage:
    USERNAME = (By.CSS_SELECTOR, "[data-testid=login-username]")
    PASSWORD = (By.CSS_SELECTOR, "[data-testid=login-password]")
    REMEMBER = (By.NAME, "remember")
    SUBMIT = (By.CSS_SELECTOR, "[data-testid=login-submit]")
    ERROR = (By.CSS_SELECTOR, "[data-testid=login-error]")
    LOGOUT = (By.CSS_SELECTOR, "button.logout")

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(config.BASE_URL + "/login")
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self.PASSWORD))

    def element(self, locator):
        return self.driver.find_element(*locator)

    def path(self):
        return urlparse(self.driver.current_url).path.rstrip("/")

    def body(self):
        return self.element((By.TAG_NAME, "body")).text

    def error_text(self):
        found = self.driver.find_elements(*self.ERROR)
        return found[0].text if found else ""

    def _submit_and_wait(self, action):
        self.driver.execute_script("window.__trangCu = true")
        action()
        WebDriverWait(self.driver, 10, ignored_exceptions=[WebDriverException]).until(
            lambda d: d.execute_script(
                "return !window.__trangCu && document.readyState === 'complete'"))

    def login(self, user, password, remember=False, use_enter=False):
        self.open()
        # Gỡ required/maxlength (nếu có) để kiểm tra được phía máy chủ
        self.driver.execute_script(
            "document.querySelectorAll('input').forEach(i => {"
            " i.removeAttribute('maxlength'); i.removeAttribute('required'); });"
            "document.querySelectorAll('form').forEach(f => f.noValidate = true);")
        self.element(self.USERNAME).send_keys(user)
        self.element(self.PASSWORD).send_keys(password)
        if remember:
            self.element(self.REMEMBER).click()
        if use_enter:
            self._submit_and_wait(
                lambda: self.element(self.PASSWORD).send_keys(Keys.ENTER))
        else:
            self._submit_and_wait(self.element(self.SUBMIT).click)

    def logout(self):
        self._submit_and_wait(self.element(self.LOGOUT).click)

    def open_dashboard(self):
        self.driver.get(config.BASE_URL + "/dashboard")
        return self.path()
