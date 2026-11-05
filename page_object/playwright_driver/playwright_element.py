from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError, expect
from page_object.core_page.core_element import CoreElement, element_method_decorator


class PlaywrightElement(CoreElement[Locator]):
    retryable_errors = (PlaywrightTimeoutError,)

    # 功能：檢查元素「現在」是否顯示在畫面上，回傳 True / False（不會等待）
    @element_method_decorator
    def is_visible(self, timeout=None, retry=True) -> bool:

        return self._ori_element.is_visible()

    # 功能：檢查元素是否可以操作（例如按鈕沒有被停用 disabled），回傳 True / False
    @element_method_decorator
    def is_enabled(self, timeout=None, retry=True) -> bool:
        return self._ori_element.is_enabled(timeout=timeout)

    # 功能：取得元素裡的文字內容，預設會去掉前後空白（strip=False 則保留原樣）
    @element_method_decorator
    def get_text_content(self, timeout=None, retry=True, strip=True) -> str:
        text = self._ori_element.text_content(timeout=timeout) or ''
        return text.strip() if strip else text

    # 功能：清空輸入框的內容（用填入空字串的方式清除）
    @element_method_decorator
    def clear(self, timeout=None, retry=True):
        self._ori_element.fill('', timeout=timeout)

    # 功能：在輸入框填入文字，會先清掉原本的內容再填入 value
    @element_method_decorator
    def fill(self, value: str, timeout=None, retry=True):
        self._ori_element.fill(str(value), timeout=timeout)

    # 功能：模擬真人用滑鼠點擊元素（會等元素可點擊、沒被蓋住，再移動滑鼠到元素上點下去）
    @element_method_decorator
    def click(self, timeout=None, retry=True):
        self._ori_element.click(timeout=timeout)

    # 功能：直接對元素送出點擊事件，不用滑鼠點座標，元素被其他視窗蓋住也點得到（只用來關干擾用的彈窗）
    @element_method_decorator
    def dispatch_click(self, timeout=None, retry=True):
        # Playwright 原生的 dispatch_event：直接對元素送出 click 事件
        # 不檢查是否被蓋住、不移動滑鼠，所以被其他視窗蓋住的按鈕也點得到
        self._ori_element.dispatch_event("click", timeout=timeout)

    # 功能：把滑鼠移到元素上停住（滑鼠懸停），例如讓滑過才出現的選單或提示顯示出來
    @element_method_decorator
    def hover(self, timeout=None, retry=True):
        self._ori_element.hover(timeout=timeout)

    # 功能：取得元素指定屬性的值（例如 href、aria-label），沒有這個屬性就回傳 None
    @element_method_decorator
    def get_attribute(self, attribute_name: str, timeout=None, retry=True) -> str | None:
        return self._ori_element.get_attribute(attribute_name, timeout=timeout)

    # 功能：把畫面捲動到這個元素的位置，讓它出現在可視範圍內（已經看得到就不捲）
    # 目前未使用到
    @element_method_decorator
    def scroll_to(self, timeout=None, retry=True):
        self._ori_element.scroll_into_view_if_needed(timeout=timeout)

    # 功能：在下拉選單（<select>）中，選擇 value 指定的選項，並回傳被選中的選項
    # 目前未使用到
    @element_method_decorator
    def select_option(self, value, timeout=None, retry=True):
        return self._ori_element.select_option(value=value, timeout=timeout)

    # 功能：對這個元素按鍵盤按鍵（例如 'Enter'、'Escape'），會先讓元素取得焦點再按
    @element_method_decorator
    def press(self, key: str, timeout=None, retry=True):
        self._ori_element.press(key, timeout=timeout)

    # 功能：用滑鼠在元素上連點兩下（雙擊），例如雙擊文字進入編輯模式
    # 目前未使用到
    @element_method_decorator
    def double_click(self, timeout=None, retry=True):
        self._ori_element.dblclick(timeout=timeout)

    # 功能：讓元素取得焦點（游標移到這個元素上），之後的鍵盤輸入會作用在它身上
    @element_method_decorator
    def focus(self, timeout: int | None = None, retry: bool = True) -> None:
        # 呼叫 Playwright 原生元素的 focus 方法
        self._ori_element.focus(timeout=timeout)

    # 功能：等待元素出現在畫面上（看得到）才往下執行，超過 timeout 還沒出現就拋出錯誤
    # 目前未使用到
    def wait_visible(self, timeout=None):
        self._ori_element.wait_for(state='visible', timeout=timeout)

    # 功能：斷言元素在畫面上看得到，最多等 timeout 毫秒（預設 15 秒），看不到就讓測試失敗
    # 目前未使用到
    def expect_visible(self, timeout=15000):
        expect(self._ori_element).to_be_visible(timeout=timeout)

    # 功能：斷言元素的文字內容等於 text，最多等 timeout 毫秒（預設 15 秒），不一樣就讓測試失敗
    # 目前未使用到
    def expect_text(self, text: str, timeout=15000):
        expect(self._ori_element).to_have_text(text, timeout=timeout)

    # 功能：等待元素消失（隱藏或從頁面移除）才往下執行，超過 timeout 還沒消失就拋出錯誤
    def wait_hidden(self, timeout=None):
        self._ori_element.wait_for(state="hidden", timeout=timeout)
