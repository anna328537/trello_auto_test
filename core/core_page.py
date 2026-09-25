from typing import Generic, TypeVar

T = TypeVar('T')


class CorePage(Generic[T]):
    _driver: T = None

    def __init__(self, driver: T):
        self._driver = driver
