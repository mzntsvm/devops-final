const { test, before, after } = require('node:test');
const assert = require('node:assert');
const app = require('../src/app');

let server;
let base;

before(async () => {
  await new Promise((resolve) => {
    server = app.listen(0, resolve);
  });
  base = `http://127.0.0.1:${server.address().port}`;
});

after(() => server.close());

test('GET / returns project name', async () => {
  const res = await fetch(`${base}/`);
  assert.strictEqual(res.status, 200);
  assert.strictEqual(await res.text(), 'DevOps Final Project');
});

test('GET /health returns ok', async () => {
  const res = await fetch(`${base}/health`);
  assert.strictEqual(res.status, 200);
  assert.deepStrictEqual(await res.json(), { status: 'ok' });
});

test('GET /metrics exposes prometheus metrics', async () => {
  await fetch(`${base}/`);
  const res = await fetch(`${base}/metrics`);
  const body = await res.text();
  assert.strictEqual(res.status, 200);
  assert.match(body, /http_requests_total/);
  assert.match(body, /process_cpu_user_seconds_total/);
});

// Выполняется только в CI, где поднят сервисный контейнер postgres
test('postgres service is reachable', { skip: !process.env.DATABASE_URL }, async () => {
  const { Client } = require('pg');
  const client = new Client({ connectionString: process.env.DATABASE_URL });
  await client.connect();
  const { rows } = await client.query('SELECT 1 AS ok');
  await client.end();
  assert.strictEqual(rows[0].ok, 1);
});
