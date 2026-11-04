from page_object.pages.components import ComponentsOperator


class ComponentsService:
    def __init__(self, driver):
        self.driver = driver
        self.operator = ComponentsOperator(driver)

    def close_jira_popup(self):
        self.operator.click_jira_popup_close_btn()

    def register_popup_handler(self):
        self.operator.register_popup_handler()
