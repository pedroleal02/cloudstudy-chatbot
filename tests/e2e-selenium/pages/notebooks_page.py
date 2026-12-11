from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class NotebooksPage(BasePage):
    SCREEN = (By.ID, "notebooks-screen")
    EMPTY_STATE = (By.ID, "notebooks-empty")
    LIST = (By.ID, "notebooks-list")
    NEW_BTN = (By.ID, "new-notebook-btn")
    NAME_INPUT = (By.ID, "notebook-name-input")
    DESC_INPUT = (By.ID, "notebook-desc-input")
    SAVE_BTN = (By.ID, "notebook-save-btn")
    FORM_ERROR = (By.ID, "notebook-form-error")
    OPEN_NAME = (By.ID, "notebook-name")
    OPEN_DESC = (By.ID, "notebook-desc")
    EDIT_BTN = (By.ID, "edit-notebook-btn")
    DELETE_BTN = (By.ID, "delete-notebook-btn")
    DELETE_CONFIRM_BTN = (By.ID, "delete-confirm-btn")

    def is_screen_hidden(self) -> bool:
        return bool(self.wait_invisible(self.SCREEN))

    def empty_state_text(self) -> str:
        return self.wait_visible(self.EMPTY_STATE).text

    def list_text(self) -> str:
        return self.wait_visible(self.LIST).text

    def open_notebook_by_name(self, name: str):
        self.wait_visible(self.LIST)
        card = self.wait_clickable(
            (By.XPATH, f'//ul[@id="notebooks-list"]//span[@class="nb-card-name" and normalize-space()="{name}"]/..')
        )
        card.click()

    def create_notebook(self, name: str, description: str):
        self.wait_clickable(self.NEW_BTN).click()
        name_el = self.wait_visible(self.NAME_INPUT)
        name_el.clear()
        if name:
            name_el.send_keys(name)
        desc_el = self.wait_visible(self.DESC_INPUT)
        desc_el.clear()
        if description:
            desc_el.send_keys(description)
        self.wait_clickable(self.SAVE_BTN).click()

    def edit_current_notebook_name(self, new_name: str):
        self.wait_clickable(self.EDIT_BTN).click()
        name_el = self.wait_visible(self.NAME_INPUT)
        name_el.clear()
        name_el.send_keys(new_name)
        self.wait_clickable(self.SAVE_BTN).click()

    def delete_current_notebook(self):
        self.wait_clickable(self.DELETE_BTN).click()
        self.wait_clickable(self.DELETE_CONFIRM_BTN).click()

    def open_notebook_title(self) -> str:
        return self.wait_visible(self.OPEN_NAME).text

    def open_notebook_description(self) -> str:
        return self.wait_visible(self.OPEN_DESC).text

    def form_error_text(self) -> str:
        return self.wait_visible(self.FORM_ERROR).text
