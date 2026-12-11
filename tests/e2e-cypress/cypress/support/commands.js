const COGNITO_CLIENT_ID = '6fnd0k4ll3kn5td28a09ld9jmp';
const COGNITO_ISSUER = 'https://cognito-idp.us-east-1.amazonaws.com/us-east-1_nh10bzBWJ';

function encodeBase64Url(obj) {
  const json = JSON.stringify(obj);
  return btoa(unescape(encodeURIComponent(json)))
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '');
}

function buildFakeIdToken(email) {
  const header = encodeBase64Url({ alg: 'RS256', typ: 'JWT' });
  const payload = encodeBase64Url({
    sub: '11111111-aaaa-4aaa-8aaa-111111111111',
    email,
    aud: COGNITO_CLIENT_ID,
    iss: COGNITO_ISSUER,
    token_use: 'id',
    exp: Math.floor(Date.now() / 1000) + 3600,
  });
  return `${header}.${payload}.fake-signature`;
}

Cypress.Commands.add('visitCloudStudy', ({ email = null, query = '' } = {}) => {
  cy.visit(`/${query}`, {
    onBeforeLoad(win) {
      win.sessionStorage.clear();
      if (email) {
        const idToken = buildFakeIdToken(email);
        win.sessionStorage.setItem(
          'cloudstudy.tokens',
          JSON.stringify({ idToken, accessToken: 'fake-access-token' })
        );
      }
    },
  });
});
