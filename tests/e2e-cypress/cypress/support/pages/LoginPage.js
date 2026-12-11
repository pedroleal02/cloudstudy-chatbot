export class LoginPage {
  get screen() {
    return cy.get('#login-screen');
  }

  get loginButton() {
    return cy.get('#login-btn');
  }

  get errorMessage() {
    return cy.get('#login-error');
  }

  get userEmail() {
    return cy.get('#user-email');
  }

  get logoutButton() {
    return cy.get('#logout-btn');
  }
}
