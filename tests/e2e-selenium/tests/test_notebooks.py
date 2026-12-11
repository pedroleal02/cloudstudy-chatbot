from pytest_bdd import parsers, scenarios, then, when

from pages.notebooks_page import NotebooksPage

scenarios("../../bdd/features/notebooks.feature")


@when(parsers.parse('crio um notebook com nome "{nome}" e descrição "{descricao}"'))
def quando_crio_notebook(driver, nome, descricao):
    NotebooksPage(driver).create_notebook(nome, descricao)


@when("tento salvar um notebook sem informar o nome")
def quando_salvo_sem_nome(driver):
    NotebooksPage(driver).create_notebook("", "")


@when(parsers.parse('edito o notebook para o nome "{novo_nome}"'))
def quando_edito_notebook(driver, novo_nome):
    NotebooksPage(driver).edit_current_notebook_name(novo_nome)


@when("excluo o notebook atual confirmando a ação")
def quando_excluo_notebook(driver):
    NotebooksPage(driver).delete_current_notebook()


@then(parsers.parse('devo visualizar a mensagem de lista vazia "{mensagem}"'))
def entao_lista_vazia(driver, mensagem):
    assert mensagem in NotebooksPage(driver).empty_state_text()


@then(parsers.parse('devo visualizar o notebook "{nome}" na lista'))
def entao_notebook_na_lista(driver, nome):
    assert nome in NotebooksPage(driver).list_text()


@then(parsers.parse('o notebook aberto deve exibir o título "{titulo}"'))
def entao_titulo_notebook_aberto(driver, titulo):
    assert NotebooksPage(driver).open_notebook_title() == titulo


@then(parsers.parse('o notebook aberto deve exibir a descrição "{descricao}"'))
def entao_descricao_notebook_aberto(driver, descricao):
    assert NotebooksPage(driver).open_notebook_description() == descricao


@then(parsers.parse('devo visualizar o erro de formulário "{erro}"'))
def entao_erro_formulario(driver, erro):
    assert erro in NotebooksPage(driver).form_error_text()
