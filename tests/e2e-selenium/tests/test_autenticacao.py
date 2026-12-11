from urllib.parse import quote
from pytest_bdd import given, parsers, scenarios, then

from pages.login_page import LoginPage
from pages.notebooks_page import NotebooksPage

scenarios("../../bdd/features/autenticacao.feature")


@given("que acesso o CloudStudy sem sessão ativa")
def dado_acesso_sem_sessao(open_app):
    open_app(email=None)


@given(parsers.parse('que acesso o CloudStudy com retorno de erro "{error_code}"'))
def dado_acesso_com_erro(open_app, error_code):
    open_app(email=None, query=f"?error={quote(error_code)}")


@then("devo visualizar a tela de entrada")
def entao_tela_entrada_visivel(driver):
    assert LoginPage(driver).is_screen_visible()


@then(parsers.parse('o botão "{label}" deve estar visível'))
def entao_botao_visivel(driver, label):
    page = LoginPage(driver)
    if label == "Sair":
        assert label in page.logout_button_text()
    else:
        assert label in page.login_button_text()


@then("a tela de notebooks deve permanecer oculta")
def entao_notebooks_oculta(driver):
    assert NotebooksPage(driver).is_screen_hidden()


@then(parsers.parse('devo visualizar o e-mail "{email}" no cabeçalho'))
def entao_email_cabecalho(driver, email):
    assert LoginPage(driver).user_email_text() == email


@then("a tela de entrada deve permanecer oculta")
def entao_tela_entrada_oculta(driver):
    assert LoginPage(driver).is_screen_hidden()


@then(parsers.parse('devo visualizar a mensagem de erro de login "{message}"'))
def entao_erro_login(driver, message):
    assert message in LoginPage(driver).error_text()
