const API_BASE = 'https://w5rd9nyes0.execute-api.us-east-1.amazonaws.com';
const S3_MOCK_URL = 'https://s3.mock.cloudstudy.local/upload';

export const mockState = {
  email: null,
  notebooks: [],
  documentsByNotebook: {},
  chatResponse: null,
  chatErrorStatus: null,
  docCounter: 0,
  nbCounter: 0,

  reset() {
    this.email = null;
    this.notebooks = [];
    this.documentsByNotebook = {};
    this.chatResponse = null;
    this.chatErrorStatus = null;
    this.docCounter = 0;
    this.nbCounter = 0;
  },
};

export function registerApiIntercepts() {
  cy.intercept('GET', `${API_BASE}/notebooks`, (req) => {
    req.reply({
      statusCode: 200,
      body: { notebooks: mockState.notebooks },
    });
  }).as('listarNotebooks');

  cy.intercept('POST', `${API_BASE}/notebooks`, (req) => {
    mockState.nbCounter += 1;
    const now = new Date().toISOString();
    const novo = {
      notebookId: `01JD5ZK3Q8X7M2N4P6R8T0NB${String(mockState.nbCounter).padStart(2, '0')}`,
      nome: req.body.nome,
      descricao: req.body.descricao || '',
      criadoEm: now,
      atualizadoEm: now,
    };
    mockState.notebooks.push(novo);
    mockState.documentsByNotebook[novo.notebookId] = [];
    req.reply({
      statusCode: 201,
      body: { notebook: novo },
    });
  }).as('criarNotebook');

  cy.intercept('GET', `${API_BASE}/notebooks/*`, (req) => {
    const pathname = new URL(req.url).pathname;
    if (pathname.includes('/documentos')) return;
    const id = decodeURIComponent(pathname.split('/').pop());
    const found = mockState.notebooks.find((n) => n.notebookId === id);
    if (!found) {
      req.reply({ statusCode: 404, body: { erro: 'Notebook não encontrado.' } });
      return;
    }
    req.reply({ statusCode: 200, body: { notebook: found } });
  }).as('obterNotebook');

  cy.intercept('PATCH', `${API_BASE}/notebooks/*`, (req) => {
    const id = decodeURIComponent(new URL(req.url).pathname.split('/').pop());
    const found = mockState.notebooks.find((n) => n.notebookId === id);
    if (!found) {
      req.reply({ statusCode: 404, body: { erro: 'Notebook não encontrado.' } });
      return;
    }
    if (req.body.nome !== undefined) found.nome = req.body.nome;
    if (req.body.descricao !== undefined) found.descricao = req.body.descricao;
    found.atualizadoEm = new Date().toISOString();
    req.reply({ statusCode: 200, body: { notebook: found } });
  }).as('atualizarNotebook');

  cy.intercept('DELETE', `${API_BASE}/notebooks/*`, (req) => {
    const pathname = new URL(req.url).pathname;
    if (pathname.includes('/documentos/')) return;
    const id = decodeURIComponent(pathname.split('/').pop());
    mockState.notebooks = mockState.notebooks.filter((n) => n.notebookId !== id);
    delete mockState.documentsByNotebook[id];
    req.reply({ statusCode: 204, body: '' });
  }).as('excluirNotebook');

  cy.intercept('GET', `${API_BASE}/notebooks/*/documentos`, (req) => {
    const parts = new URL(req.url).pathname.split('/');
    const notebookId = decodeURIComponent(parts[2]);
    const docs = mockState.documentsByNotebook[notebookId] || [];
    req.reply({ statusCode: 200, body: { documentos: docs } });
  }).as('listarDocumentos');

  cy.intercept('POST', `${API_BASE}/notebooks/*/documentos/upload`, (req) => {
    const parts = new URL(req.url).pathname.split('/');
    const notebookId = decodeURIComponent(parts[2]);
    mockState.docCounter += 1;
    const nome = req.body.nome;
    const ext = nome.includes('.') ? nome.split('.').pop().toLowerCase() : '';
    const doc = {
      documentoId: `01JD5ZK3Q8X7M2N4P6R8T0UP${String(mockState.docCounter).padStart(2, '0')}`,
      nome,
      tipo: ext,
      tamanhoBytes: req.body.tamanhoBytes,
      status: 'PENDENTE',
      criadoEm: new Date().toISOString(),
    };
    if (!mockState.documentsByNotebook[notebookId]) {
      mockState.documentsByNotebook[notebookId] = [];
    }
    mockState.documentsByNotebook[notebookId].push(doc);
    req.reply({
      statusCode: 201,
      body: {
        documento: doc,
        upload: {
          url: S3_MOCK_URL,
          campos: { key: `uploads/${doc.documentoId}/${nome}` },
        },
      },
    });
  }).as('solicitarUpload');

  cy.intercept('POST', S3_MOCK_URL, { statusCode: 204, body: '' }).as('enviarArquivoS3');

  cy.intercept('POST', `${API_BASE}/notebooks/*/documentos/*/confirmar`, (req) => {
    const parts = new URL(req.url).pathname.split('/');
    const notebookId = decodeURIComponent(parts[2]);
    const docId = decodeURIComponent(parts[4]);
    const docs = mockState.documentsByNotebook[notebookId] || [];
    const doc = docs.find((d) => d.documentoId === docId);
    if (!doc) {
      req.reply({ statusCode: 404, body: { erro: 'Documento não encontrado.' } });
      return;
    }
    doc.status = 'INDEXANDO';
    req.reply({ statusCode: 200, body: { documento: doc } });
  }).as('confirmarDocumento');

  cy.intercept('DELETE', `${API_BASE}/notebooks/*/documentos/*`, (req) => {
    const parts = new URL(req.url).pathname.split('/');
    const notebookId = decodeURIComponent(parts[2]);
    const docId = decodeURIComponent(parts[4]);
    const docs = mockState.documentsByNotebook[notebookId] || [];
    mockState.documentsByNotebook[notebookId] = docs.filter((d) => d.documentoId !== docId);
    req.reply({ statusCode: 204, body: '' });
  }).as('excluirDocumento');

  cy.intercept('POST', `${API_BASE}/chat`, (req) => {
    if (mockState.chatErrorStatus) {
      req.reply({
        statusCode: mockState.chatErrorStatus,
        body: { erro: 'Erro interno ao consultar o tutor.' },
      });
      return;
    }
    req.reply({
      statusCode: 200,
      body: mockState.chatResponse || { resposta: 'Resposta padrão.', referencias: [] },
    });
  }).as('enviarChat');
}
