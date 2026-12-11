export class DocumentsPage {
  get panel() {
    return cy.get('#docs-panel');
  }

  get emptyMessage() {
    return cy.get('#docs-empty');
  }

  get list() {
    return cy.get('#docs-list');
  }

  get fileInput() {
    return cy.get('#docs-input');
  }

  get note() {
    return cy.get('#docs-note');
  }

  ensurePanelOpen() {
    this.panel.then(($el) => {
      if (!$el.prop('open')) {
        cy.get('#docs-panel > summary').click();
      }
    });
  }

  uploadFile(fileName, content) {
    this.ensurePanelOpen();
    this.fileInput.selectFile(
      {
        contents: Cypress.Buffer.from(content),
        fileName,
      },
      { force: true }
    );
  }

  deleteDocumentByName(fileName) {
    this.ensurePanelOpen();
    cy.get(`button[aria-label="Excluir ${fileName}"]`).click();
    cy.get(`button[aria-label="Excluir ${fileName}"]`).should('contain.text', 'Confirmar exclusão').click();
  }
}
