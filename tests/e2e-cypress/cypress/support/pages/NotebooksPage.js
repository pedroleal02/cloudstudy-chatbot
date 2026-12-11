export class NotebooksPage {
  get screen() {
    return cy.get('#notebooks-screen');
  }

  get emptyState() {
    return cy.get('#notebooks-empty');
  }

  get list() {
    return cy.get('#notebooks-list');
  }

  get newNotebookButton() {
    return cy.get('#new-notebook-btn');
  }

  get nameInput() {
    return cy.get('#notebook-name-input');
  }

  get descInput() {
    return cy.get('#notebook-desc-input');
  }

  get saveButton() {
    return cy.get('#notebook-save-btn');
  }

  get formError() {
    return cy.get('#notebook-form-error');
  }

  get openNotebookName() {
    return cy.get('#notebook-name');
  }

  get openNotebookDesc() {
    return cy.get('#notebook-desc');
  }

  get editButton() {
    return cy.get('#edit-notebook-btn');
  }

  get deleteButton() {
    return cy.get('#delete-notebook-btn');
  }

  get deleteConfirmButton() {
    return cy.get('#delete-confirm-btn');
  }

  openNotebookByName(name) {
    this.list.contains('.nb-card-name', name).click();
  }

  createNotebook(name, description) {
    this.newNotebookButton.click();
    if (name) {
      this.nameInput.clear().type(name);
    } else {
      this.nameInput.clear();
    }
    if (description) {
      this.descInput.clear().type(description);
    }
    this.saveButton.click();
  }

  editCurrentNotebookName(newName) {
    this.editButton.click();
    this.nameInput.clear().type(newName);
    this.saveButton.click();
  }

  deleteCurrentNotebook() {
    this.deleteButton.click();
    this.deleteConfirmButton.click();
  }
}
