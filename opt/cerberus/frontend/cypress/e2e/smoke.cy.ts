describe('cerberus ui mcq flow', () => {
  it('loads challenge, selects options, and submits', () => {
    cy.visit('/challenges/warmup');
    cy.contains('Challenge: warmup');
    cy.get('button[aria-label^="Option"]').first().click();
    cy.contains('Submit').click();
  });
});
