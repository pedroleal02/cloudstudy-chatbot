from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    SCREEN = (By.ID, "login-screen")
    LOGIN_BTN = (By.ID, "login-btn")
    ERROR_MSG = (By.ID, "login-error")
    USER_EMAIL = (By.ID, "user-email")
    LOGOUT_BTN = (By.ID, "logout-btn")

    def is_screen_visible(self) -> bool:
        return self.wait_visible(self.SCREEN).is_displayed()

    def is_screen_hidden(self) -> bool:
        return bool(self.wait_invisible(self.SCREEN))

    def login_button_text(self) -> str:
        return self.wait_visible(self.LOGIN_BTN).text

    def logout_button_text(self) -> str:
        return self.wait_visible(self.LOGOUT_BTN).text

    def user_email_text(self) -> str:
        return self.wait_visible(self.USER_EMAIL).text

    def error_text(self) -> str:
        return self.wait_visible(self.ERROR_MSG).text
