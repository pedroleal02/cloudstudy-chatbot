import { Given, When, Then } from '@badeball/cypress-cucumber-preprocessor';
import { mockState } from '../support/mockState';
import { ChatPage } from '../support/pages/ChatPage';

const chatPage = new ChatPage();

Given(
  'o tutor responderá com {string} e fonte {string} com trecho {string}',
  (resposta, arquivo, trecho) => {
    mockState.chatErrorStatus = null;
    mockState.chatResponse = {
      resposta,
      referencias: [{ id: 1, arquivo, trecho }],
    };
  }
);

Given('o tutor retornará erro {int} ao responder', (statusCode) => {
  mockState.chatErrorStatus = statusCode;
});

When('envio a pergunta {string}', (pergunta) => {
  chatPage.sendQuestion(pergunta);
});

When('clico em {string}', (label) => {
  if (label === 'Nova conversa') {
    chatPage.clearButton.click();
  }
});

Then('devo visualizar minha mensagem {string} no chat', (mensagem) => {
  chatPage.userMessages.should('contain.text', mensagem);
});

Then('devo visualizar a resposta do tutor contendo {string}', (trechoResposta) => {
  chatPage.botAnswers.should('contain.text', trechoResposta);
});

Then('devo visualizar a fonte {string} nas referências da resposta', (arquivo) => {
  chatPage.botSources.find('summary').click();
  chatPage.botSources.should('contain.text', arquivo);
});

Then('o chat deve exibir o estado inicial vazio', () => {
  chatPage.emptyState.should('be.visible');
});

Then('devo visualizar uma mensagem de erro no chat', () => {
  chatPage.errorMessages.should('be.visible');
});
