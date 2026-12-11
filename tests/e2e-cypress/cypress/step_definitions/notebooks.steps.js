import { When, Then } from '@badeball/cypress-cucumber-preprocessor';
import { NotebooksPage } from '../support/pages/NotebooksPage';

const notebooksPage = new NotebooksPage();

When('crio um notebook com nome {string} e descrição {string}', (nome, descricao) => {
  notebooksPage.createNotebook(nome, descricao);
});

When('tento salvar um notebook sem informar o nome', () => {
  notebooksPage.createNotebook('', '');
});

When('abro o notebook {string}', (nome) => {
  notebooksPage.openNotebookByName(nome);
});

When('edito o notebook para o nome {string}', (novoNome) => {
  notebooksPage.editCurrentNotebookName(novoNome);
});

When('excluo o notebook atual confirmando a ação', () => {
  notebooksPage.deleteCurrentNotebook();
});

Then('devo visualizar a mensagem de lista vazia {string}', (mensagem) => {
  notebooksPage.emptyState.should('be.visible').and('contain.text', mensagem);
});

Then('devo visualizar o notebook {string} na lista', (nome) => {
  notebooksPage.list.should('be.visible').and('contain.text', nome);
});

Then('o notebook aberto deve exibir o título {string}', (titulo) => {
  notebooksPage.openNotebookName.should('be.visible').and('have.text', titulo);
});

Then('o notebook aberto deve exibir a descrição {string}', (descricao) => {
  notebooksPage.openNotebookDesc.should('be.visible').and('have.text', descricao);
});

Then('devo visualizar o erro de formulário {string}', (erro) => {
  notebooksPage.formError.should('be.visible').and('contain.text', erro);
});
