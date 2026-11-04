from pathlib import Path
from playwright.sync_api import Browser
from page_object.core_page.core_driver import CoreDriver
from page_object.core_page.core_element import CoreLocator
from page_object.playwright_driver.playwright_element import PlaywrightElement
from playwright.sync_api import expect
import re

class PlaywrightDriver(CoreDriver[Browser]):
    def __init__(self, browser: Browser, url='about:blank', *, storage_state=None, timeout=15000):
        super().__init__(browser)
        self._context = browser.new_context(viewport={'width':1440,'height':900},
                                            storage_state=storage_state)
        try:
            self._page = self._context.new_page()
            self._page.set_default_timeout(timeout)
            self._page.goto(url, wait_until='domcontentloaded')
        except Exception:
            self._context.close()
            raise

    def _raw_locator(self, locator: CoreLocator):
        # CoreLocator → Playwright 原生 Locator（例如 "xpath=//..."），統一在這裡組
        return self._page.locator(f'{locator.handler_by}={locator.get_locator()}')

    def find_element(self, locator: CoreLocator, wait_until_element=True, timeout=None):
        raw = self._raw_locator(locator)
        if wait_until_element:
            raw.wait_for(state='visible', timeout=timeout)
        element = PlaywrightElement(element= raw, core_locator= locator)
        element.add_retry_handler(self.get_driver_refind_element_handlers())
        return element

    def close(self):
        # Browser 由 session fixture / 外層 with 擁有；每題只關自己的 context。
        self._context.close()

    def source(self):
        return self._page.content()

    def refresh(self):
        self._page.reload(wait_until='domcontentloaded')

    def goto(self, url):
        self._page.goto(url, wait_until='domcontentloaded')

    def screenshot(self, path, full_page=False):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._page.screenshot(path=str(path), full_page=full_page)

    def expect_url_in_page(self,url: str):
        current_url = self._page.url
        print(f"【等待前的網址是】: {current_url}")

        # 1. wait_for_url 也改用正規表達式，確保能正確捕捉到 boards
        self._page.wait_for_url(re.compile(url), timeout=30_000)

        current_url = self._page.url
        print(f"【等待後的網址是】: {current_url}")

        # 2. 斷言也使用正規表達式
        expect(self._page).to_have_url(re.compile(url), timeout=5_000)

    def press_key(self, key: str):
        self._page.keyboard.press(key)

    def add_popup_handler(self, locator: CoreLocator, handler):
        # 包裝 Playwright 的 add_locator_handler：
        # 之後每次操作前，只要 locator 指的元素出現在畫面上，就先執行 handler（例如關掉彈窗）
        self._page.add_locator_handler(self._raw_locator(locator), handler)

    @property
    def page(self):
        return self._page

    @property
    def context(self):
        return self._context
