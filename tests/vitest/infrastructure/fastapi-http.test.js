// @vitest-environment node
import { afterEach, expect, it, vi } from 'vitest';
import { callInference } from '../../../src/infrastructure/inference/fastapi-client.js';
import { createServerServices } from '../../../src/presentation/server/server-services.js';

vi.mock('$app/env/private', () => ({
  INFERENCE_API_URL: 'https://backend.example.test/', INFERENCE_API_KEY: 'fixture', CAMERA_PLAYBACK_URL: ''
}));
afterEach(() => vi.unstubAllGlobals());

it('usa la clave de servicio cuando el consumidor interno carece de autorización', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json({ status: 'ok' }));
  vi.stubGlobal('fetch', fetch);
  await expect(callInference('/health')).resolves.toEqual({ status: 'ok' });
  expect(fetch.mock.calls[0][1].headers).toEqual({ 'X-API-Key': 'fixture' });
});

it('conserva el código HTTP si el servicio entrega una página de error no JSON', async () => {
  const fetch = vi.fn().mockResolvedValue(new Response('<h1>Gateway</h1>', { status: 502 }));
  vi.stubGlobal('fetch', fetch);
  await expect(callInference('/health', { authorization: 'Bearer fixture' })).rejects.toThrow('FastAPI 502: HTTP 502');
  expect(fetch).toHaveBeenCalledOnce();
});
it('preserva cuerpo, cabeceras de paginación y autenticación de la solicitud', async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json([], { headers: { 'X-Total-Count': '32' } }));
  vi.stubGlobal('fetch', fetch);
  const result = await callInference('/detections', { includeHeaders: true, authorization: 'Bearer fixture' });
  expect(result).toMatchObject({ data: [], headers: { 'x-total-count': '32' } });
  expect(fetch).toHaveBeenCalledWith('https://backend.example.test/detections',
    expect.objectContaining({ headers: { Authorization: 'Bearer fixture' } }));
});

it.each([true, false])('aplica la política de reintento ante timeout (%s)', async (retryOnTimeout) => {
  const timeout = new DOMException('Tiempo agotado', 'TimeoutError');
  const fetch = vi.fn().mockRejectedValueOnce(timeout).mockResolvedValueOnce(Response.json({ status: 'ok' }));
  vi.stubGlobal('fetch', fetch);
  const call = callInference('/health', { retryOnTimeout });
  if (retryOnTimeout) await expect(call).resolves.toEqual({ status: 'ok' });
  else await expect(call).rejects.toBe(timeout);
  expect(fetch).toHaveBeenCalledTimes(retryOnTimeout ? 2 : 1);
});

it('mantiene las credenciales de los servicios aisladas entre solicitudes concurrentes', async () => {
  const fetch = vi.fn(async () => Response.json({ items: [] }));
  vi.stubGlobal('fetch', fetch);
  const first = createServerServices('Bearer primera');
  const second = createServerServices('Bearer segunda');
  await Promise.all([first.alertService.get('evt /1'), second.alertService.getClip('evt /2')]);
  expect(fetch.mock.calls.map(([url, options]) => [url, options.headers.Authorization])).toEqual([
    ['https://backend.example.test/alerts/evt%20%2F1', 'Bearer primera'],
    ['https://backend.example.test/alerts/evt%20%2F2/clip', 'Bearer segunda']
  ]);
});
