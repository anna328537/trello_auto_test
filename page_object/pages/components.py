from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 存放「每個頁面都有」的共用區塊與功能
# 例如不論在哪個頁面，最上方都有搜尋列、最左側都有 side bar，彈窗也可能在任何頁面跳出來


class SearchLocator:
    # 最上方的搜尋列
    # 搜尋列一開始只是佔位用的輸入框（skeleton），點下去才會打開真正可以輸入的搜尋框
    search_input_skeleton = CoreLocator(name='search_input_skeleton', xpath='//*[@data-testid="cross-product-search-input-skeleton"]')
    # 打開後的搜尋框（注意這個屬性是 data-test-id，中間有連字號，跟其他元素的 data-testid 不一樣）
    search_dialog_input = CoreLocator(name='search_dialog_input', xpath='//*[@data-test-id="search-dialog-input"]')
    # 搜尋過一次之後，佔位輸入框就會被換成真正的搜尋框，之後不會再出現
    # 所以「點開搜尋列」時兩個都可能是目前畫面上的那一個，用 | 合併成一個定位（兩者不會同時存在）
    search_entry = CoreLocator(name='search_entry',
                               xpath='//*[@data-testid="cross-product-search-input-skeleton"] | //*[@data-test-id="search-dialog-input"]')

    # 搜尋結果下拉選單裡的看板：每個結果是一個 <a>，裡面的 <span name="看板名稱"> 就是看板名稱
    # 用 name 屬性比對（使用者自訂的資料，不受介面語言影響）
    @staticmethod
    def search_result(board_name: str) -> CoreLocator:
        return CoreLocator(name=f'search_result({board_name})',
                           xpath=f'//a[@data-testid="cross-product-search-result"][.//span[@name="{board_name}"]]')

class HeaderLocator:
    # 上方導覽列的「建立」按鈕（每個頁面都有），不用看板列表頁的「建立新看板」方塊（只有在看板列表頁才有）
    header_create_menu_button = CoreLocator(name='header_create', xpath='//*[@data-testid="header-create-menu-button"]')
    # 搜尋列左側的 Trello 圖示，點擊後回到首頁
    # 沒有 data-testid，aria-label 又會隨介面語言改變（簡體「返回主页」），所以用不受語言影響的 href="/" 定位
    # 限定在上方導覽列（authenticated-header）裡，避免抓到頁面其他連到 "/" 的連結
    trello_logo = CoreLocator(name='trello_logo', xpath='//*[@data-testid="authenticated-header"]//a[@href="/"]')
    # 首頁才有的左側欄，用來確認真的回到首頁
    home_left_sidebar = CoreLocator(name='home_left_sidebar', xpath='//*[@data-testid="home-left-sidebar"]')

class CreateBoardPopoverLocator:
    # 點上方「建立」後跳出的選單 → 「建立看板」→ 建立看板的表單（任何頁面都能打開，所以放在這裡）
    # 只負責選項、填欄位、送出；送出後進入新看板，看板內頁的操作交給 BoardDetailOperator（由 Service 串接）
    create_board_button = CoreLocator(name='create_board', xpath='//*[@data-testid="create-board-button"]')
    input_board_name = CoreLocator(name='board_name', xpath='//*[@data-testid="create-board-title-input"]')
    create_board_submit_button = CoreLocator(name='create_board_submit', xpath='//*[@data-testid="create-board-submit-button"]')

# ===== 預留的共用區塊，之後要用時再填入正確的定位（xpath 先留空） =====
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

    def wait_feature_spotlight_visible(self, timeout):
        # 等「功能介紹」彈窗出現，最多等 timeout 毫秒；出現回傳 True，沒出現回傳 False（不拋錯）
        try:
            self._driver.find_element(ComponentsLocator.feature_spotlight_close_btn, timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    def wait_feature_spotlight_hidden(self):
        # 等「功能介紹」彈窗消失
        self._driver.find_element(ComponentsLocator.feature_spotlight_close_btn, wait_until_element=False).wait_hidden()

    def register_popup_handler(self):
        self._driver.add_popup_handler(ComponentsLocator.jira_popup_close_btn, self.click_jira_popup_close_btn)
        self._driver.add_popup_handler(ComponentsLocator.feature_spotlight_close_btn, self.click_feature_spotlight_close_btn)

# ===== 搜尋列 =====
class SearchOperator(CorePage[PlaywrightDriver]):
    def click_search_input(self):
        # 點搜尋列：第一次是點佔位輸入框打開搜尋框，之後是直接點已經存在的搜尋框
        self._driver.find_element(SearchLocator.search_entry).click()

    def input_search_keyword(self, keyword):
        self._driver.find_element(SearchLocator.search_dialog_input).fill(keyword)

    def is_search_result_visible(self, board_name):
        # 搜尋結果是打完字後才非同步載入的，所以要等它出現（find_element 預設會等元素 visible）
        # 等不到（逾時）就代表搜尋結果裡沒有這個看板，回傳 False；判斷結果交給 Service 層 assert
        try:
            self._driver.find_element(SearchLocator.search_result(board_name))
            return True
        except Exception:
            return False

    def click_search_result(self, board_name):
        self._driver.find_element(SearchLocator.search_result(board_name)).click()

# ===== 上方導覽列 =====
class HeaderOperator(CorePage[PlaywrightDriver]):
    def click_header_create_button(self):
        self._driver.find_element(HeaderLocator.header_create_menu_button).click()

    def click_trello_logo(self):
        self._driver.find_element(HeaderLocator.trello_logo).click()

    def is_home_page_visible(self):
        # 首頁載入需要時間，所以等左側欄出現（find_element 預設會等元素 visible）
        # 等不到（逾時）就回傳 False；判斷結果交給 Service 層 assert
        try:
            self._driver.find_element(HeaderLocator.home_left_sidebar)
            return True
        except Exception:
            return False

# ===== 建立看板表單 =====
class CreateBoardPopoverOperator(CorePage[PlaywrightDriver]):
    def click_create_board_button(self):
        self._driver.find_element(CreateBoardPopoverLocator.create_board_button).click()

    def input_board_name(self, board_name):
        self._driver.find_element(CreateBoardPopoverLocator.input_board_name).fill(board_name)

    def click_create_board_submit_button(self):
        self._driver.find_element(CreateBoardPopoverLocator.create_board_submit_button).click()

# ===== 預留的共用區塊 =====
class SidebarOperator(CorePage[PlaywrightDriver]):
    pass

class TicketOperator(CorePage[PlaywrightDriver]):
    pass