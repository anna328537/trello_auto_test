from pathlib import Path
from playwright.sync_api import Browser
from core.core_driver import CoreDriver
from core.core_element import CoreLocator
from .playwright_element import PlaywrightElement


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

    def find_element(self, locator: CoreLocator, wait_until_element=True, timeout=None):
        raw = self._page.locator(f'{locator.handler_by}={locator.get_locator()}')
        if wait_until_element:
            raw.wait_for(state='visible', timeout=timeout)
        element = PlaywrightElement(raw, locator)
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

    @property
    def page(self):
        return self._page

    @property
    def context(self):
        return self._context
