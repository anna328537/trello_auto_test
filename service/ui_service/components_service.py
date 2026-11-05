from page_object.pages.components import ComponentsOperator, SidebarOperator, TicketOperator


class ComponentsService:
    def __init__(self, driver):
        self.driver = driver
        self.operator = ComponentsOperator(driver)
        # 老師預留：每個頁面都有的共用區塊（side bar、ticket），之後要用時再在 Operator 加上操作
        self.sidebar_operator = SidebarOperator(driver)
        self.ticket_operator = TicketOperator(driver)

    def close_jira_popup(self):
        self.operator.click_jira_popup_close_btn()

    def register_popup_handler(self):
        self.operator.register_popup_handler()
