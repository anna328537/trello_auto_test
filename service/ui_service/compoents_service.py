from page_object.pages.components import ComponentsOperator, sidebarOperator, ticketOperator


class ComponentsService:
    def __init__(self, driver):
        self.driver = driver
        self.operator = ComponentsOperator(driver)
        self.sidebar_operator = sidebarOperator(driver)
        self.ticket_operator = ticketOperator(driver)

    def close_jira_popup(self):
        self.operator.click_jira_popup_close_btn()

    def register_popup_handler(self):
        self.operator.register_popup_handler()
