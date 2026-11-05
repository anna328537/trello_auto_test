from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# components.py：存放「每個頁面都有」的共用區塊與功能
# 例如不論在哪個頁面，最上方都有搜尋列、最左側都有 side bar，彈窗也可能在任何頁面跳出來

# ===== 預留的共用區塊，之後要用時再填入正確的定位（xpath 先留空） =====
class SearchLocator:
    # 最上方的搜尋列
    pass

class SidebarLocator:
    # 最左側的 side bar
    pass

class TicketLocator:
    pass

# ===== 彈窗：可能在任何頁面跳出來，所以也放在這裡 =====
class ComponentsLocator:
     jira_popup_close_btn = CoreLocator(name='jira_popup_close', xpath="//*[@id='layer-manager-discovery-ad']//button[@title='最小化']")
     # Jira 廣告最小化後會跳出「Trello 推出新的卡片建立方式」功能介紹彈窗，會遮住整個畫面擋住點擊
     # 這個彈窗沒有 data-testid，按鈕文字又會隨介面語言改變（繁體「關閉 / 檢視更新內容」、簡體「忽略 / 查看更新」）
     # 所以改用不受語言影響的結構定位：上方導覽列（authenticated-header）裡、只有 2 個按鈕的 dialog，第 1 個按鈕就是「關閉 / 忽略」
     # 限定在導覽列裡，避免誤關到其他 dialog（例如卡片視窗）；「建立」選單和建立看板表單不是導覽列裡的 dialog，不會被抓到
     feature_spotlight_close_btn = CoreLocator(name='feature_spotlight_close', xpath="//*[@data-testid='authenticated-header']//div[@role='dialog'][count(.//button)=2]//button[1]")

class ComponentsOperator(CorePage[PlaywrightDriver]):
    def click_jira_popup_close_btn(self):
        self._driver.find_element(ComponentsLocator.jira_popup_close_btn).click()

    def click_feature_spotlight_close_btn(self):
        # 這個彈窗可能在卡片視窗打開時跳出來，「關閉」按鈕會被卡片視窗蓋住，用 click 會點不到而卡住
        # 所以改用 dispatch_click 直接對按鈕送出點擊事件
        self._driver.find_element(ComponentsLocator.feature_spotlight_close_btn).dispatch_click()

    def register_popup_handler(self):
        self._driver.add_popup_handler(ComponentsLocator.jira_popup_close_btn, self.click_jira_popup_close_btn)
        self._driver.add_popup_handler(ComponentsLocator.feature_spotlight_close_btn, self.click_feature_spotlight_close_btn)

# ===== 預留的共用區塊 =====
class SidebarOperator(CorePage[PlaywrightDriver]):
    pass

class TicketOperator(CorePage[PlaywrightDriver]):
    pass