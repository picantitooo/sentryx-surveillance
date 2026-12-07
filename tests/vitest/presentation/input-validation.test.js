// @vitest-environment node
import { expect, it } from 'vitest';
import { readJsonObject } from '../../../src/presentation/server/read-json.js';
import { validateInvitation } from '../../../src/domain/users/invitation.js';
import { streamPathFromPlaybackUrl } from '../../../src/domain/camera/camera.js';
import { queryDate, queryInteger, queryText, requireResourceId } from '../../../src/presentation/server/query-input.js';
import { safeMediaUrl } from '../../../src/lib/presentation/media-url.js';
import { validateApiResponse } from '../../../src/lib/presentation/api-response.js';

it('rechaza inventarios y snapshots malformados y conserva el perfil autorizado', () => {
  expect(() => validateApiResponse({ role: 'admin' }, '/api/auth/me')).not.toThrow();
  expect(() => validateApiResponse({ role: 'desconocido' }, '/api/auth/me')).toThrow();
  expect(() => validateApiResponse({ cameras: [{ id: 'c1', name: 'Entrada', url: null }] }, '/api/camera')).toThrow();
  expect(() => validateApiResponse({ items: [null] }, '/api/users?limit=20')).toThrow();
  expect(() => validateApiResponse({ available: true, sources: [] }, '/api/monitoring')).toThrow();
  expect(() => validateApiResponse({ items: [1] }, '/api/detections')).toThrow();
  expect(() => validateApiResponse({ logs: 'inválido' }, '/api/service-logs')).toThrow();
  expect(() => validateApiResponse({ url: [] }, '/api/alerts/1/clip')).toThrow();
});

it('preserva caracteres legítimos y asocia los errores con su campo', () => {
  expect(validateInvitation(' qa+ops@example.test ', ' María O’Neill ', 'admin')).toEqual({
    data: { email: 'qa+ops@example.test', display_name: 'María O’Neill', role: 'admin' }
  });
  expect(validateInvitation('sin-correo', 'QA', 'admin').field).toBe('email');
  expect(validateInvitation('qa@example.test', 'x'.repeat(121), 'admin').field).toBe('display_name');
  expect(validateInvitation('qa@example.test', 'QA', 'otro').field).toBe('role');
});

it('limita el cuerpo incluso sin Content-Length y distingue objetos de listas', async () => {
  const request = (body) => new Request('https://example.test', { method: 'POST', body });
  await expect(readJsonObject(request('{"name":"María"}'))).resolves.toEqual({ name: 'María' });
  await expect(readJsonObject(request('[]'))).resolves.toBeNull();
  await expect(readJsonObject(request('{"name":"'+ 'x'.repeat(16384) + '"}'))).rejects.toMatchObject({ status: 413 });
});

it('acepta HTTPS normal y rechaza credenciales intercaladas en la URL', () => {
  expect(streamPathFromPlaybackUrl('https://media.example.test/CAMERA-1')).toBe('camera-1');
  expect(streamPathFromPlaybackUrl('https://user:secret@media.example.test/camera-1')).toBe('');
  expect(streamPathFromPlaybackUrl(['https://media.example.test/camera-1'])).toBe('');
});
it('valida búsquedas y fechas y rechaza parámetros repetidos o no enteros', () => {
  const url = new URL('https://example.test/?q=Mar%C3%ADa&date=2024-02-29&limit=20');
  expect(queryText(url, 'q')).toBe('María');
  expect(queryDate(url, 'date')).toBe('2024-02-29');
  expect(queryInteger(url, 'limit', 10)).toBe(20);
  expect(() => queryDate(new URL('?date=2025-02-29', url), 'date')).toThrow();
  expect(() => queryInteger(new URL('?limit=2.5', url), 'limit', 10)).toThrow();
  expect(() => queryText(new URL('?q=a&q=b', url), 'q')).toThrow();
});

it('mantiene identificadores opacos compatibles y limita URL de reproducción', () => {
  expect(requireResourceId('evento /1')).toBe('evento /1');
  expect(() => requireResourceId('..')).toThrow();
  expect(safeMediaUrl('https://media.example.test/clip.mp4?token=fixture')).toBeDefined();
  expect(safeMediaUrl('/evidence.mp4', { relative: true })).toBe('/evidence.mp4');
  expect(safeMediaUrl('//media.example.test/evidence.mp4', { relative: true })).toBeUndefined();
  expect(safeMediaUrl('data:text/plain,fixture')).toBeUndefined();
});
