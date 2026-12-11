from pytest_bdd import given, parsers, scenarios, then, when

from pages.chat_page import ChatPage

scenarios("../../bdd/features/chat.feature")


@given(parsers.parse('o notebook "{notebook_id}" possui {count:d} documentos'))
def dado_docs_chat(mock_server, notebook_id, count):
    mock_server.state.documents_by_notebook[notebook_id] = []


@given(
    parsers.parse(
        'o tutor responderá com "{resposta}" e fonte "{arquivo}" com trecho "{trecho}"'
    )
)
def dado_resposta_tutor(mock_server, resposta, arquivo, trecho):
    mock_server.state.chat_error_status = None
    mock_server.state.chat_response = {
        "resposta": resposta,
        "referencias": [{"id": 1, "arquivo": arquivo, "trecho": trecho}],
    }


@given(parsers.parse("o tutor retornará erro {status_code:d} ao responder"))
def dado_erro_tutor(mock_server, status_code):
    mock_server.state.chat_error_status = status_code


@when(parsers.parse('envio a pergunta "{pergunta}"'))
def quando_envio_pergunta(driver, pergunta):
    ChatPage(driver).send_question(pergunta)


@when(parsers.parse('clico em "{label}"'))
def quando_clico_em(driver, label):
    if label == "Nova conversa":
        ChatPage(driver).click_clear()


@then(parsers.parse('devo visualizar minha mensagem "{mensagem}" no chat'))
def entao_mensagem_usuario(driver, mensagem):
    assert mensagem in ChatPage(driver).user_message_text()


@then(parsers.parse('devo visualizar a resposta do tutor contendo "{trecho}"'))
def entao_resposta_tutor(driver, trecho):
    assert trecho in ChatPage(driver).bot_answer_text()


@then(parsers.parse('devo visualizar a fonte "{arquivo}" nas referências da resposta'))
def entao_fonte_resposta(driver, arquivo):
    assert arquivo in ChatPage(driver).open_and_get_sources_text()


@then("o chat deve exibir o estado inicial vazio")
def entao_chat_vazio(driver):
    assert ChatPage(driver).is_empty_state_visible()


@then("devo visualizar uma mensagem de erro no chat")
def entao_erro_chat(driver):
    assert ChatPage(driver).is_error_visible()
