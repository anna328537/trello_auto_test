from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError, expect
from page_object.core_page.core_element import CoreElement, element_method_decorator


class PlaywrightElement(CoreElement[Locator]):
    retryable_errors = (PlaywrightTimeoutError,)

    @element_method_decorator
    def is_visible(self, timeout=None, retry=True) -> bool:
        # 保留講義介面，但 is_visible 是立即查詢；timeout 不會讓它等待。
        return self._ori_element.is_visible()

    @element_method_decorator
    def is_enabled(self, timeout=None, retry=True) -> bool:
        return self._ori_element.is_enabled(timeout=timeout)

    @element_method_decorator
    def get_text_content(self, timeout=None, retry=True, strip=True) -> str:
        text = self._ori_element.text_content(timeout=timeout) or ''
        return text.strip() if strip else text

    @element_method_decorator
    def clear(self, timeout=None, retry=True):
        self._ori_element.fill('', timeout=timeout)

    @element_method_decorator
    def fill(self, value: str, timeout=None, retry=True):
        self._ori_element.fill(str(value), timeout=timeout)

    @element_method_decorator
    def click(self, timeout=None, retry=True):
        self._ori_element.click(timeout=timeout)

    @element_method_decorator
    def hover(self, timeout=None, retry=True):
        self._ori_element.hover(timeout=timeout)

    @element_method_decorator
    def get_attribute(self, attribute_name: str, timeout=None, retry=True) -> str | None:
        return self._ori_element.get_attribute(attribute_name, timeout=timeout)

    @element_method_decorator
    def scroll_to(self, timeout=None, retry=True):
        self._ori_element.scroll_into_view_if_needed(timeout=timeout)

    @element_method_decorator
    def select_option(self, value, timeout=None, retry=True):
        return self._ori_element.select_option(value=value, timeout=timeout)

    @element_method_decorator
    def press(self, key: str, timeout=None, retry=True):
        self._ori_element.press(key, timeout=timeout)

    @element_method_decorator
    def double_click(self, timeout=None, retry=True):
        self._ori_element.dblclick(timeout=timeout)

    @element_method_decorator
    def focus(self, timeout: int | None = None, retry: bool = True) -> None:
        # 呼叫 Playwright 原生元素的 focus 方法
        self._ori_element.focus(timeout=timeout)

    @element_method_decorator
    def press(self, key:str, timeout: int | None = None, retry: bool = True) -> None:
        # 呼叫 Playwright 原生元素的 press 方法
        self._ori_element.press(key=key)


    def wait_visible(self, timeout=None):
        self._ori_element.wait_for(state='visible', timeout=timeout)

    def expect_visible(self, timeout=15000):
        expect(self._ori_element).to_be_visible(timeout=timeout)

    def expect_text(self, text: str, timeout=15000):
        expect(self._ori_element).to_have_text(text, timeout=timeout)

    def wait_hidden(self, timeout=None):
        self._ori_element.wait_for(state="hidden", timeout=timeout)
