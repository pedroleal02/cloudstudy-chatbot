import { Before, Given, When } from '@badeball/cypress-cucumber-preprocessor';
import { mockState, registerApiIntercepts } from '../support/mockState';

Before(() => {
  mockState.reset();
  registerApiIntercepts();
});

Given('que estou autenticado como {string}', (email) => {
  mockState.email = email;
});

Given('possuo {int} notebooks cadastrados', (count) => {
  mockState.notebooks = Array.from({ length: count }, (_, idx) => ({
    notebookId: `01JD5ZK3Q8X7M2N4P6R8T0V2${String(idx).padStart(2, '0')}`,
    nome: `Notebook ${idx + 1}`,
    descricao: '',
    criadoEm: '2026-11-16T10:00:00.000Z',
    atualizadoEm: '2026-11-16T10:00:00.000Z',
  }));
});

Given('possuo os seguintes notebooks cadastrados:', (dataTable) => {
  mockState.notebooks = dataTable.hashes().map((row) => ({
    notebookId: row.id,
    nome: row.nome,
    descricao: row.descricao || '',
    criadoEm: '2026-11-16T10:00:00.000Z',
    atualizadoEm: '2026-11-16T10:00:00.000Z',
  }));
});

When('acesso o CloudStudy', () => {
  cy.visitCloudStudy({ email: mockState.email });
});
