# page_object/core_page/core_element.py
from abc import ABC, abstractmethod
from pydantic import BaseModel, Field, StrictStr
from typing import Optional, Generic, TypeVar
from inspect import signature
from functools import wraps
from common.logger import logger


T = TypeVar('T')


class CoreLocator(BaseModel):
    name: StrictStr = Field(..., description='元素名稱，給 logger / 報告讀的')
    xpath: StrictStr = Field('', description='XPath 定位路徑')
    handler_by: StrictStr = Field(default='xpath', description='定位策略')

    def get_locator(self) -> str:
        return getattr(self, self.handler_by)

    def dump(self, *args, **kwargs) -> 'CoreLocator':
        """進行參數化填入並返回新的 CoreLocator。原始不動。"""
        data = self.model_dump()
        if args or kwargs:
            for k, v in data.items():
                if isinstance(v, str):
                    data[k] = v.format(*args, **kwargs)
        return CoreLocator(**data)

def element_method_decorator(function):
    sig = signature(function)
    @wraps(function)
    def wrapper(self, *args, **kwargs):
        bound = sig.bind(self, *args, **kwargs)
        bound.apply_defaults()
        retry = bound.arguments.get('retry', True)
        self._preaction()
        try:
            for attempt in range(2 if retry else 1):
                try:
                    # 不記錄 fill 的值（可能是密碼）。
                    logger.info('[Element] %s on %s', function.__name__, self.locator.name)
                    result = function(self, *args, **kwargs)
                    break
                except self.retryable_errors:
                    if not retry or attempt == 1:
                        raise
                    logger.info('[Element] retry %s', self.locator.name)
                    self.run_retry_events()
        except Exception:
            logger.error('[Element] %s failed on %s', function.__name__, self.locator.name)
            raise
        else:
            self._afteraction()
            return result
    return wrapper

class CoreElement(ABC, Generic[T]):
    retryable_errors = (TimeoutError,)
    def __init__(self, element: T, core_locator: CoreLocator):
        self._ori_element = element
        self.locator = core_locator
        self._retry_handlers = []

    def add_retry_handler(self, handler_list):
        self._retry_handlers.extend(handler_list or [])

    def run_retry_events(self):
        for event in self._retry_handlers:
            event()

    def _preaction(self):
        pass

    def _afteraction(self):
        pass

    @abstractmethod
    def is_visible(self, timeout: int | None = None, retry: bool = True) -> bool:
        raise NotImplementedError

    @abstractmethod
    def is_enabled(self, timeout: int | None = None, retry: bool = True) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_text_content(self, timeout: int | None = None, retry: bool = True) -> str:
        raise NotImplementedError

    @abstractmethod
    def clear(self, timeout: int | None = None, retry: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def fill(self, value: str, timeout: int | None = None, retry: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def click(self, timeout: int | None = None, retry: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def dispatch_click(self, timeout: int | None = None, retry: bool = True) -> None:
        """直接對元素送出 click 事件，不用滑鼠點座標；元素被其他視窗蓋住也能點到。
        只用來關干擾用的彈窗，測試流程本身請用 click"""
        raise NotImplementedError

    @abstractmethod
    def press(self, key:str, timeout: int | None = None, retry: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def hover(self, timeout: int | None = None, retry: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_attribute(self, attribute_name: str, timeout: int | None = None, retry: bool = True) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def focus(self, timeout: int | None = None, retry: bool = True) -> None:
        """強制讓元素取得焦點"""
        raise NotImplementedError

    @abstractmethod
    def wait_hidden(self, timeout: int | None = None) -> None:
        """等待元素消失（隱藏或從頁面移除），例如等描述編輯器收起來再按 Esc 關卡片"""
        raise NotImplementedError