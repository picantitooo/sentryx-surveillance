import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { startRealFrontend } from '../../support/frontend-server.js';

let app;
before(async () => { app = await startRealFrontend(); });
after(async () => { await app?.close(); });

test('sin sesión, el inventario de cámaras del panel responde 401', async () => {
  const response = await fetch(`${app.baseUrl}/api/camera`, { signal: AbortSignal.timeout(20_000) });
  const payload = await response.json();
  assert.equal(response.status, 401);
  assert.equal(payload.cameras, undefined);
});
