import { Given, When, Then } from '@badeball/cypress-cucumber-preprocessor';
import { mockState } from '../support/mockState';
import { DocumentsPage } from '../support/pages/DocumentsPage';

const documentsPage = new DocumentsPage();

Given('o notebook {string} possui {int} documentos', (notebookId, count) => {
  mockState.documentsByNotebook[notebookId] = Array.from({ length: count }, (_, idx) => ({
    documentoId: `01JD5ZK3Q8X7M2N4P6R8T0DC${String(idx).padStart(2, '0')}`,
    nome: `doc-${idx + 1}.pdf`,
    tipo: 'pdf',
    tamanhoBytes: 1024,
    status: 'PRONTO',
    criadoEm: '2026-11-20T10:00:00.000Z',
  }));
});

Given('o notebook {string} possui os seguintes documentos:', (notebookId, dataTable) => {
  mockState.documentsByNotebook[notebookId] = dataTable.hashes().map((row) => ({
    documentoId: row.id,
    nome: row.nome,
    tipo: row.tipo,
    tamanhoBytes: Number(row.tamanhoBytes),
    status: row.status,
    criadoEm: '2026-11-20T10:00:00.000Z',
  }));
});

When('envio o arquivo {string} com conteúdo {string}', (fileName, content) => {
  documentsPage.uploadFile(fileName, content);
});

When('excluo o documento {string} confirmando em dois cliques', (fileName) => {
  documentsPage.deleteDocumentByName(fileName);
});

Then('o painel de documentos deve exibir a mensagem de vazio', () => {
  documentsPage.ensurePanelOpen();
  documentsPage.emptyMessage.should('be.visible');
});

Then('devo visualizar o documento {string} na lista de documentos', (fileName) => {
  documentsPage.ensurePanelOpen();
  documentsPage.list.should('contain.text', fileName);
});

Then('devo visualizar aviso de documento contendo {string}', (texto) => {
  documentsPage.note.should('be.visible').and('contain.text', texto);
});

Then('o documento {string} não deve aparecer na lista de documentos', (fileName) => {
  documentsPage.list.should('not.contain.text', fileName);
});
