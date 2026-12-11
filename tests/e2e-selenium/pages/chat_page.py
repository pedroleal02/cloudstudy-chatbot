from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ChatPage(BasePage):
    INPUT = (By.ID, "user-input")
    SEND_BTN = (By.ID, "send-btn")
    CLEAR_BTN = (By.ID, "clear-btn")
    EMPTY_STATE = (By.ID, "empty-state")
    USER_MSG = (By.CSS_SELECTOR, "#chat-messages .msg-user")
    BOT_ANSWER = (By.CSS_SELECTOR, "#chat-messages .msg-bot .answer")
    BOT_SOURCES = (By.CSS_SELECTOR, "#chat-messages .msg-bot details.fontes")
    BOT_SOURCES_SUMMARY = (By.CSS_SELECTOR, "#chat-messages .msg-bot details.fontes > summary")
    ERROR_MSG = (By.CSS_SELECTOR, "#chat-messages .msg-error")

    def send_question(self, question: str):
        field = self.wait_visible(self.INPUT)
        field.clear()
        field.send_keys(question)
        self.wait_clickable(self.SEND_BTN).click()

    def click_clear(self):
        self.wait_clickable(self.CLEAR_BTN).click()

    def user_message_text(self) -> str:
        return self.wait_visible(self.USER_MSG).text

    def bot_answer_text(self) -> str:
        return self.wait_visible(self.BOT_ANSWER).text

    def open_and_get_sources_text(self) -> str:
        self.wait_clickable(self.BOT_SOURCES_SUMMARY).click()
        return self.wait_visible(self.BOT_SOURCES).text

    def is_empty_state_visible(self) -> bool:
        return self.wait_visible(self.EMPTY_STATE).is_displayed()

    def is_error_visible(self) -> bool:
        return self.wait_visible(self.ERROR_MSG).is_displayed()
