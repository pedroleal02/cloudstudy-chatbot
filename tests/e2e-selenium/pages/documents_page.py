from pathlib import Path
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class DocumentsPage(BasePage):
    PANEL = (By.ID, "docs-panel")
    SUMMARY = (By.CSS_SELECTOR, "#docs-panel > summary")
    EMPTY_MSG = (By.ID, "docs-empty")
    LIST = (By.ID, "docs-list")
    FILE_INPUT = (By.ID, "docs-input")
    NOTE = (By.ID, "docs-note")

    def ensure_panel_open(self):
        panel = self.wait_visible(self.PANEL)
        if not panel.get_attribute("open"):
            self.wait_clickable(self.SUMMARY).click()

    def is_empty_visible(self) -> bool:
        self.ensure_panel_open()
        return self.wait_visible(self.EMPTY_MSG).is_displayed()

    def upload_file(self, file_path: Path):
        self.ensure_panel_open()
        file_input = self.wait_presence(self.FILE_INPUT)
        file_input.send_keys(str(file_path.resolve()))

    def delete_document_by_name(self, file_name: str):
        self.ensure_panel_open()
        locator = (By.CSS_SELECTOR, f'button[aria-label="Excluir {file_name}"]')
        btn = self.wait_clickable(locator)
        btn.click()
        self.wait_text_in(locator, "Confirmar exclusão")
        self.wait_clickable(locator).click()

    def wait_document_visible(self, file_name: str):
        self.ensure_panel_open()
        self.wait_text_in(self.LIST, file_name)

    def wait_document_absent(self, file_name: str):
        self.wait.until(lambda d: file_name not in d.find_element(*self.LIST).text)

    def note_text(self) -> str:
        return self.wait_visible(self.NOTE).text
