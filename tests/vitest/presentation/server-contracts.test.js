// @vitest-environment node
import { afterEach, expect, it, vi } from 'vitest';
import { handle } from '../../../src/hooks.server.js';
import { GET } from '../../../src/routes/api/auth/me/+server.js';

vi.mock('$app/env/private', () => ({ INFERENCE_API_URL: 'https://backend.example.test', INFERENCE_API_KEY: 'test-only' }));
afterEach(() => vi.unstubAllGlobals());

it.each(['/api/auth/me', '/sign-in'])('aplica encabezados y controla caché según la ruta %s', async (pathname) => {
  const event = { url: new URL(pathname, 'https://sentrix.example.test') };
  const response = await handle({ event, resolve: async () => new Response('respuesta', { status: 403 }) });
  expect(response.status).toBe(403);
  expect(response.headers.get('x-frame-options')).toBe('DENY');
  expect(response.headers.get('x-content-type-options')).toBe('nosniff');
  expect(response.headers.get('cache-control')).toBe(pathname.startsWith('/api/') ? 'no-store, max-age=0' : null);
});

it('corta la consulta de perfil sin sesión antes de contactar al puerto HTTP', async () => {
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  const result = await GET({ request: new Request('https://sentrix.example.test/api/auth/me') });
  expect(result.status).toBe(401);
  expect(fetch).not.toHaveBeenCalled();
});

it.each([
  [200, { role: 'operator' }, 200, { role: 'operator' }],
  [403, { detail: 'Cuenta inactiva' }, 403, { error: 'Cuenta inactiva' }],
  [422, { detail: [{ loc: ['body', 'name'], msg: 'Detalle interno', input: 'valor sintético' }] }, 422, { error: 'Revisa los datos ingresados.' }]
])('integra el controlador con el adaptador HTTP para una respuesta %s', async (status, body, expectedStatus, expectedBody) => {
  const fetch = vi.fn().mockResolvedValue(Response.json(body, { status }));
  vi.stubGlobal('fetch', fetch);
  const request = new Request('https://sentrix.example.test/api/auth/me', { headers: { authorization: 'Bearer fixture' } });
  const result = await GET({ request });
  expect(result.status).toBe(expectedStatus);
  expect(await result.json()).toEqual(expectedBody);
  expect(fetch).toHaveBeenCalledWith('https://backend.example.test/auth/me',
    expect.objectContaining({ headers: { Authorization: 'Bearer fixture' } }));
});
