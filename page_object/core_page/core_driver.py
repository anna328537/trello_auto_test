from abc import abstractmethod
from typing import Callable, Generic, List, TypeVar
from page_object.core_page.core_element import CoreLocator, CoreElement

T = TypeVar('T')

class CoreDriver(Generic[T]):
    _ori_driver: T = None
    _element_retry_handler: List[Callable[[], None]] = None

    def __init__(self, driver: T):
        self._ori_driver = driver
        self._element_retry_handler = []

    @abstractmethod
    def find_element(
		    self,
				locator: CoreLocator,
        wait_until_element: bool = True,
        timeout: int = None
        ) -> CoreElement:
        pass

    @abstractmethod
    def close(self):
        pass

    @abstractmethod
    def source(self) -> str:
        pass

    @abstractmethod
    def refresh(self):
        pass

    @abstractmethod
    def goto(self, url: str):
        pass

    @abstractmethod
    def screenshot(self, path: str, full_page: bool = False):
        pass

    # ===== 全域 retry handler =====
    def add_driver_refind_element_handler(self, event: Callable[[], None]):
        self._element_retry_handler.append(event)

    def get_driver_refind_element_handlers(self) -> List[Callable[[], None]]:
        return self._element_retry_handler