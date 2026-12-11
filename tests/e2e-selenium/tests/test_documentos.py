from pytest_bdd import given, parsers, scenarios, then, when

from pages.documents_page import DocumentsPage
from tests.conftest import parse_datatable

scenarios("../../bdd/features/documentos.feature")


@given(parsers.parse('o notebook "{notebook_id}" possui {count:d} documentos'))
def dado_quantidade_documentos(mock_server, notebook_id, count):
    mock_server.state.documents_by_notebook[notebook_id] = [
        {
            "documentoId": f"01JD5ZK3Q8X7M2N4P6R8T0DC{idx:02d}",
            "nome": f"doc-{idx + 1}.pdf",
            "tipo": "pdf",
            "tamanhoBytes": 1024,
            "status": "PRONTO",
            "criadoEm": "2026-11-20T10:00:00.000Z",
        }
        for idx in range(count)
    ]


@given(parsers.parse('o notebook "{notebook_id}" possui os seguintes documentos:'))
def dado_tabela_documentos(mock_server, notebook_id, datatable):
    mock_server.state.documents_by_notebook[notebook_id] = [
        {
            "documentoId": row["id"],
            "nome": row["nome"],
            "tipo": row["tipo"],
            "tamanhoBytes": int(row["tamanhoBytes"]),
            "status": row["status"],
            "criadoEm": "2026-11-20T10:00:00.000Z",
        }
        for row in parse_datatable(datatable)
    ]


@when(parsers.parse('envio o arquivo "{file_name}" com conteúdo "{content}"'))
def quando_envio_arquivo(driver, tmp_path, file_name, content):
    file_path = tmp_path / file_name
    file_path.write_text(content, encoding="utf-8")
    DocumentsPage(driver).upload_file(file_path)


@when(parsers.parse('excluo o documento "{file_name}" confirmando em dois cliques'))
def quando_excluo_documento(driver, file_name):
    DocumentsPage(driver).delete_document_by_name(file_name)


@then("o painel de documentos deve exibir a mensagem de vazio")
def entao_documentos_vazio(driver):
    assert DocumentsPage(driver).is_empty_visible()


@then(parsers.parse('devo visualizar o documento "{file_name}" na lista de documentos'))
def entao_documento_na_lista(driver, file_name):
    DocumentsPage(driver).wait_document_visible(file_name)


@then(parsers.parse('devo visualizar aviso de documento contendo "{texto}"'))
def entao_aviso_documento(driver, texto):
    assert texto in DocumentsPage(driver).note_text()


@then(parsers.parse('o documento "{file_name}" não deve aparecer na lista de documentos'))
def entao_documento_removido(driver, file_name):
    DocumentsPage(driver).wait_document_absent(file_name)
