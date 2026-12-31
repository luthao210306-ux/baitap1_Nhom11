"""Page Object. Locator /certificates lấy theo HTML thật."""
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

NAMES = {"type": "certificate_type", "purpose": "purpose", "other": "other_purpose",
         "quantity": "quantity", "email": "contact_email",
         "delivery": "delivery_method", "confirm": "confirm_information"}
ROWS = "tr[data-testid='request-row']"

# Gán giá trị cho select, radio, checkbox, input; cho phép cả giá trị lạ (ca INVALID)
SET_JS = """
const els=[...document.getElementsByName(arguments[0])], v=arguments[1], e=els[0];
if(!e) throw new Error('Không thấy ô '+arguments[0]);
if(e.type==='radio'){els.forEach(x=>x.checked=false); if(v==='')return;
  let t=els.find(x=>x.value===v); if(!t){t=e; t.value=v;} t.checked=true;}
else if(e.type==='checkbox'){e.checked=!!v;}
else{ if(e.tagName==='SELECT' && ![...e.options].some(o=>o.value===v)) e.add(new Option(v,v));
  if(e.type==='number' && v!=='' && isNaN(v)) e.type='text';
  e.removeAttribute('maxlength'); e.disabled=false; e.value=v;}
e.dispatchEvent(new Event('input',{bubbles:true}));
e.dispatchEvent(new Event('change',{bubbles:true}));
"""


class CertificatesPage:
    def __init__(self, driver, base):
        self.d, self.base = driver, base
        self.wait = WebDriverWait(driver, 10)

    def login(self, user, password):
        self.d.delete_all_cookies()
        self.d.get(self.base + "/login")
        secret = self.d.find_element(By.CSS_SELECTOR, "input[type='password']")
        form = secret.find_element(By.XPATH, "./ancestor::form")
        name = form.find_element(By.CSS_SELECTOR,
            "input:not([type='hidden']):not([type='password']):not([type='checkbox'])")
        name.send_keys(user)
        secret.send_keys(password)
        self._reload(secret.submit)
        self.wait.until(EC.url_contains("/dashboard"))
        self.open()

    def _reload(self, action):
        old = self.d.find_element(By.TAG_NAME, "html")
        action()
        # Chrome đôi khi báo lỗi tạm thời đúng lúc đổi trang: bỏ qua và kiểm tra lại
        WebDriverWait(self.d, 10, ignored_exceptions=[WebDriverException]).until(
            EC.staleness_of(old))
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    def press(self, element):
        # cuộn phần tử ra giữa màn hình (không cuộn mượt) rồi mới bấm
        self.d.execute_script(
            "arguments[0].scrollIntoView({block:'center', behavior:'instant'});", element)
        element.click()

    def open(self):
        self.d.get(self.base + "/certificates")

    def el(self, field):
        return self.d.find_element(By.NAME, NAMES[field])

    def set(self, field, value):
        self.d.execute_script(SET_JS, NAMES[field], value)

    def fill(self, **data):
        for field, value in data.items():
            self.set(field, value)

    def submit(self):
        # form đã có novalidate nên request luôn tới server
        self._reload(lambda: self.d.execute_script(
            "document.getElementById('certificate-request-form').requestSubmit();"))

    def codes(self):
        """Mã kết quả (data-code) của các thông báo đang hiển thị và có chữ."""
        return {e.get_attribute("data-code")
                for e in self.d.find_elements(By.CSS_SELECTOR, "[data-code]")
                if e.is_displayed() and e.text.strip()}

    def click(self, testid):
        self.press(self.d.find_element(By.CSS_SELECTOR, f"[data-testid='{testid}']"))

    def token(self):
        return self.d.find_element(By.CSS_SELECTOR, "meta[name='csrf-token']").get_attribute("content")

    def text(self):
        return self.d.find_element(By.TAG_NAME, "body").text

    def rows(self):
        return [r.text for r in self.d.find_elements(By.CSS_SELECTOR, ROWS)]

    def pending(self):
        return self.d.find_elements(By.CSS_SELECTOR, ROWS + "[data-status='pending']")

    def ask_cancel(self):
        self.press(self.pending()[0].find_element(
            By.CSS_SELECTOR, "[data-testid='cancel-request-button']"))

    def answer(self, yes):
        testid = "confirm-cancel-button" if yes else "dismiss-cancel-button"
        button = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, f"[data-testid='{testid}']")))
        if yes:
            self._reload(lambda: self.press(button))
        else:
            self.press(button)

    def cancel_request(self):
        """(url, dữ liệu) của lệnh hủy dòng pending đầu tiên."""
        url = self.pending()[0].find_element(
            By.CSS_SELECTOR, "[data-testid='cancel-request-button']").get_attribute("data-cancel-url")
        return url, {"_token": self.token(), "_method": "DELETE"}
