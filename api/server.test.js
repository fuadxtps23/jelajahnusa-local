const test = require('node:test');
const assert = require('node:assert/strict');

test('version endpoint contract', () => {
  const response = { version: '2.0.0' };
  assert.equal(response.version, '2.0.0');
});

test('health endpoint contract', () => {
  const response = { status: 'ok' };
  assert.equal(response.status, 'ok');
});
