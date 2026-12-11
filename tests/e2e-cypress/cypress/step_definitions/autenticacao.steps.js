import { Given, Then } from '@badeball/cypress-cucumber-preprocessor';
import { LoginPage } from '../support/pages/LoginPage';
import { NotebooksPage } from '../support/pages/NotebooksPage';

const loginPage = new LoginPage();
const notebooksPage = new NotebooksPage();

Given('que acesso o CloudStudy sem sessão ativa', () => {
  cy.visitCloudStudy({ email: null });
});

Given('que acesso o CloudStudy com retorno de erro {string}', (errorCode) => {
  cy.visitCloudStudy({ email: null, query: `?error=${encodeURIComponent(errorCode)}` });
});

Then('devo visualizar a tela de entrada', () => {
  loginPage.screen.should('be.visible');
});

Then('o botão {string} deve estar visível', (label) => {
  if (label === 'Sair') {
    loginPage.logoutButton.should('be.visible').and('contain.text', label);
  } else {
    loginPage.loginButton.should('be.visible').and('contain.text', label);
  }
});

Then('a tela de notebooks deve permanecer oculta', () => {
  notebooksPage.screen.should('not.be.visible');
});

Then('devo visualizar o e-mail {string} no cabeçalho', (email) => {
  loginPage.userEmail.should('be.visible').and('have.text', email);
});

Then('a tela de entrada deve permanecer oculta', () => {
  loginPage.screen.should('not.be.visible');
});

Then('devo visualizar a mensagem de erro de login {string}', (message) => {
  loginPage.errorMessage.should('be.visible').and('contain.text', message);
});
