import json
import os
import shutil
import pytest
from pytest_bdd import given, parsers, when
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from support.auth_helper import build_fake_id_token
from support.mock_server import CloudStudyMockServer


def parse_datatable(datatable) -> list[dict[str, str]]:
    headers = datatable[0]
    return [dict(zip(headers, row)) for row in datatable[1:]]


@pytest.fixture(scope="session")
def mock_server():
    server = CloudStudyMockServer()
    server.start()
    yield server
    server.stop()


@pytest.fixture(autouse=True)
def reset_mock_state(mock_server):
    mock_server.state.reset()


@pytest.fixture
def driver():
    env_browser = os.getenv("BROWSER", "").lower()
    if env_browser:
        browser = env_browser
    elif shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser"):
        browser = "chrome"
    else:
        browser = "firefox"
    headless = os.getenv("HEADLESS", "1") != "0"

    if browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        instance = webdriver.Firefox(options=options)
    else:
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1280,900")
        instance = webdriver.Chrome(options=options)

    yield instance
    instance.quit()


@pytest.fixture
def open_app(driver, mock_server):
    def _open(email: str | None = None, query: str = ""):
        driver.get(f"{mock_server.base_url}/styles.css")
        driver.execute_script("window.sessionStorage.clear();")
        if email:
            token = build_fake_id_token(email)
            payload = json.dumps({"idToken": token, "accessToken": "fake-access-token"})
            driver.execute_script("window.sessionStorage.setItem('cloudstudy.tokens', arguments[0]);", payload)
        driver.get(f"{mock_server.base_url}/{query}")

    return _open


@given(parsers.parse('que estou autenticado como "{email}"'))
def dado_autenticado(mock_server, email):
    mock_server.state.email = email


@given(parsers.parse("possuo {count:d} notebooks cadastrados"))
def dado_quantidade_notebooks(mock_server, count):
    mock_server.state.notebooks = [
        {
            "notebookId": f"01JD5ZK3Q8X7M2N4P6R8T0V2{idx:02d}",
            "nome": f"Notebook {idx + 1}",
            "descricao": "",
            "criadoEm": "2026-11-16T10:00:00.000Z",
            "atualizadoEm": "2026-11-16T10:00:00.000Z",
        }
        for idx in range(count)
    ]


@given("possuo os seguintes notebooks cadastrados:")
def dado_tabela_notebooks(mock_server, datatable):
    mock_server.state.notebooks = [
        {
            "notebookId": row["id"],
            "nome": row["nome"],
            "descricao": row.get("descricao", ""),
            "criadoEm": "2026-11-16T10:00:00.000Z",
            "atualizadoEm": "2026-11-16T10:00:00.000Z",
        }
        for row in parse_datatable(datatable)
    ]


@when("acesso o CloudStudy")
def quando_acesso_cloudstudy(open_app, mock_server):
    open_app(email=mock_server.state.email)


@when(parsers.parse('abro o notebook "{nome}"'))
def quando_abro_notebook(driver, nome):
    from pages.notebooks_page import NotebooksPage

    NotebooksPage(driver).open_notebook_by_name(nome)
