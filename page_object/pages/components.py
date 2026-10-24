from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class SearchLocator:
    jira_popup_close_btn = CoreLocator(name='jira_popup_close', xpath="//*[@id='layer-manager-discovery-ad']//button[@title='最小化']")

class sidebarLocator:
    jira_popup_close_btn = CoreLocator(name='jira_popup_close', xpath="//*[@id='layer-manager-discovery-ad']//button[@title='最小化']")

class ticketLocator:
    jira_popup_close_btn = CoreLocator(name='jira_popup_close', xpath="//*[@id='layer-manager-discovery-ad']//button[@title='最小化']")


class ComponentsOperator(CorePage[PlaywrightDriver]):
    def click_jira_popup_close_btn(self):
        self._driver.page.locator(ComponentsLocator.jira_popup_close_btn.xpath).click()

    def register_popup_handler(self):
        close_button = self._driver.page.locator(ComponentsLocator.jira_popup_close_btn.xpath)
        self._driver.page.add_locator_handler(
            close_button,
            self.click_jira_popup_close_btn,
        )
