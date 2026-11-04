from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class ComponentsLocator:
     jira_popup_close_btn = CoreLocator(name='jira_popup_close', xpath="//*[@id='layer-manager-discovery-ad']//button[@title='最小化']")
     # Jira 廣告最小化後會跳出「Trello 推出新的卡片建立方式」功能介紹彈窗，會遮住整個畫面擋住點擊
     # 用「同一個 dialog 裡有『檢視更新內容』按鈕」來限定，避免誤關到其他 dialog（例如卡片視窗）
     feature_spotlight_close_btn = CoreLocator(name='feature_spotlight_close', xpath="//div[@role='dialog'][.//button[@aria-label='檢視更新內容']]//button[@aria-label='關閉']")

class ComponentsOperator(CorePage[PlaywrightDriver]):
    def click_jira_popup_close_btn(self):
        self._driver.find_element(ComponentsLocator.jira_popup_close_btn).click()

    def click_feature_spotlight_close_btn(self):
        self._driver.find_element(ComponentsLocator.feature_spotlight_close_btn).click()

    def register_popup_handler(self):
        self._driver.add_popup_handler(ComponentsLocator.jira_popup_close_btn, self.click_jira_popup_close_btn)
        self._driver.add_popup_handler(ComponentsLocator.feature_spotlight_close_btn, self.click_feature_spotlight_close_btn)
