import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { startRealFrontend } from '../../support/frontend-server.js';

let app;
before(async () => { app = await startRealFrontend(); });
after(async () => { await app?.close(); });

test('sin sesión, el panel no expone el estado de inferencia', async () => {
  const response = await fetch(`${app.baseUrl}/api/inference`, { signal: AbortSignal.timeout(30_000) });
  const payload = await response.json();
  assert.equal(response.status, 401);
  assert.equal(payload.health, undefined);
});
