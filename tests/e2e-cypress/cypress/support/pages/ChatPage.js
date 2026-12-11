export class ChatPage {
  get input() {
    return cy.get('#user-input');
  }

  get sendButton() {
    return cy.get('#send-btn');
  }

  get clearButton() {
    return cy.get('#clear-btn');
  }

  get emptyState() {
    return cy.get('#empty-state');
  }

  get userMessages() {
    return cy.get('#chat-messages .msg-user');
  }

  get botAnswers() {
    return cy.get('#chat-messages .msg-bot .answer');
  }

  get botSources() {
    return cy.get('#chat-messages .msg-bot details.fontes');
  }

  get errorMessages() {
    return cy.get('#chat-messages .msg-error');
  }

  sendQuestion(question) {
    this.input.clear().type(question);
    this.sendButton.click();
  }
}
