const test = require('node:test');
const assert = require('node:assert/strict');
const { once } = require('node:events');

const app = require('./server');

async function startTestServer(t) {
  const server = app.listen(0, '127.0.0.1');

  await once(server, 'listening');

  t.after(async () => {
    await new Promise((resolve, reject) => {
      server.close((err) => {
        if (err) reject(err);
        else resolve();
      });
    });
  });

  const address = server.address();
  return `http://127.0.0.1:${address.port}`;
}

test('GET /api/health returns status ok', async (t) => {
  const baseUrl = await startTestServer(t);

  const response = await fetch(`${baseUrl}/api/health`);
  const body = await response.json();

  assert.equal(response.status, 200);
  assert.deepEqual(body, { status: 'ok' });
});

test('GET /api/version returns version 2.0.0', async (t) => {
  const baseUrl = await startTestServer(t);

  const response = await fetch(`${baseUrl}/api/version`);
  const body = await response.json();

  assert.equal(response.status, 200);
  assert.deepEqual(body, { version: '2.0.0' });
});
