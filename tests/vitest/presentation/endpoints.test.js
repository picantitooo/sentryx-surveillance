// @vitest-environment node
import { afterEach, expect, it, vi } from 'vitest';

vi.mock('$app/env/private', () => ({
  INFERENCE_API_URL: 'https://backend.example.test', INFERENCE_API_KEY: 'fixture',
  CAMERA_PLAYBACK_URL: '', PUBLIC_CLERK_PUBLISHABLE_KEY: 'pk_test_fixture'
}));

const modules = import.meta.glob('../../../src/routes/api/**/+server.js', { eager: true });
const handlers = Object.fromEntries(Object.entries(modules).flatMap(([path, mod]) =>
  Object.entries(mod).filter(([method]) => /^(GET|POST|PUT|PATCH|DELETE)$/.test(method))
    .map(([method, handler]) => [method + ' ' + path.split('/api/')[1].replace('/+server.js', ''), handler])));
const json = (body, status = 200) => Response.json(body, { status });
const api = (key, { auth = 'Bearer fixture', query = '', body, malformed = false, id = 'item /1' } = {}) => {
  const [method, route] = key.split(' ');
  const url = new URL('/api/' + route + query, 'https://sentrix.example.test');
  const request = new Request(url, {
    method, headers: auth ? { authorization: auth } : {},
    body: malformed ? '{' : body === undefined ? undefined : JSON.stringify(body)
  });
  return handlers[key]({ request, url, params: { id } });
};

it.each([
  ['POST camera', '', 400],
  ['PUT camera', '?id=camara1', 400],
  ['POST camera/start', '', 404],
  ['POST auth/invitations', '', 422],
  ['PATCH users/[id]/role', '', 422],
  ['PATCH users/[id]/status', '', 422]
])('%s aplica su respuesta de validación frente a JSON mal formado', async (key, query, status) => {
  const calls = upstream({});
  const response = await api(key, { malformed: true, query });
  expect(response.status).toBe(status);
  expect(await response.json()).toHaveProperty('error', expect.any(String));
  expect(calls).toHaveLength(0);
});

it.each([
  ['GET alerts', '/alerts', { limit: '100', offset: '0' }],
  ['GET detections', '/detections', { limit: '10', offset: '0' }],
  ['GET service-logs', '/inference-logs', { limit: '100' }],
  ['GET detections/summary', '/detections/summary', {}],
  ['GET users', '/users', {}]
])('%s usa solo los parámetros predeterminados al omitir filtros', async (key, path, params) => {
  const calls = upstream({ ['GET ' + path]: () => json(key === 'GET detections' ? [] : {}) });
  expect((await api(key)).status).toBe(200);
  expect(Object.fromEntries(calls[0].url.searchParams)).toEqual(params);
});
function upstream(routes) {
  const calls = [];
  vi.stubGlobal('fetch', vi.fn(async (target, options) => {
    const url = new URL(target);
    const key = (options.method ?? 'GET') + ' ' + url.pathname;
    calls.push({ key, url, options });
    const factory = routes[key];
    if (!factory) throw new Error('Solicitud inesperada: ' + key);
    return factory();
  }));
  return calls;
}
afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

it.each(Object.keys(handlers).filter((key) => key !== 'GET auth/config'))(
  '%s requiere una sesión antes de consultar FastAPI', async (key) => {
    const calls = upstream({});
    const response = await api(key, { auth: null });
    expect(response.status).toBe(401);
    expect(await response.json()).toHaveProperty('error', expect.stringMatching(/sesión/i));
    expect(calls).toHaveLength(0);
  }
);

it('publica únicamente la clave publicable', async () => {
  const calls = upstream({});
  expect(await (await api('GET auth/config', { auth: null })).json()).toEqual({ publishableKey: 'pk_test_fixture' });
  expect(calls).toHaveLength(0);
});

const reads = [
  ['GET alerts', '?camera=camara1&status=closed&clase=Robo&limit=12&offset=2', '/alerts',
    { items: [], total: 0 }, { camera: 'camara1', status: 'closed', clase: 'Robo', limit: '12', offset: '2' }],
  ['GET alerts/[id]', '', '/alerts/item%20%2F1', { id: 'item /1' }, {}],
  ['GET alerts/[id]/clip', '', '/alerts/item%20%2F1/clip', { status: 'recording' }, {}],
  ['GET detections', '?clase=Robo&q=patio&limit=2&offset=1', '/detections', [], { clase: 'Robo', q: 'patio', limit: '2', offset: '1' }],
  ['GET detections/summary', '?date=2026-11-11', '/detections/summary', { total: 2 }, { date: '2026-11-11' }],
  ['GET service-logs', '?camera=camara1&level=ERROR&event_type=start&limit=600', '/inference-logs',
    { items: [], total: 0 }, { camera: 'camara1', level: 'ERROR', event_type: 'start', limit: '500' }],
  ['GET users', '?limit=2&offset=0&role=operator&active=false&other=x', '/users',
    { items: [] }, { limit: '2', offset: '0', role: 'operator', active: 'false' }],
  ['GET auth/me', '', '/auth/me', { role: 'admin' }, {}]
];
it.each(reads)('%s conserva filtros y traduce fallos de FastAPI', async (key, query, path, data, filters) => {
  let fail = false;
  const calls = upstream({ ['GET ' + path]: () => fail ? json({ detail: 'Servicio caído' }, 503) : json(data) });
  const response = await api(key, { query });
  expect(response.status).toBe(200);
  const payload = await response.json();
  if (key === 'GET detections') expect(payload).toMatchObject({ items: [] });
  else if (key === 'GET service-logs') expect(payload).toEqual({ logs: [], total: 0 });
  else expect(payload).toEqual(data);
  expect(Object.fromEntries(calls[0].url.searchParams)).toEqual(filters);
  expect(calls[0].options.headers.Authorization).toBe('Bearer fixture');
  fail = true;
  const failure = await api(key, { query });
  expect(failure.status).toBe(/users|auth\/me/.test(key) ? 503 : 502);
  expect(await failure.json()).toHaveProperty('error', expect.stringContaining('HTTP 503'));
});

it.each([
  ['GET auth/me', '/auth/me'],
  ['GET users', '/users'],
  ['PATCH users/[id]/role', '/users/item%20%2F1/role', { role: 'operator' }],
  ['PATCH users/[id]/status', '/users/item%20%2F1/status', { is_active: true }],
  ['POST auth/invitations', '/auth/invitations', { role: 'operator', email: 'qa@example.test', display_name: 'QA' }]
])('%s convierte un error de transporte en 502', async (key, path, body) => {
  upstream({ [key.split(' ')[0] + ' ' + path]: () => { throw new TypeError('Red indisponible'); } });
  const response = await api(key, { body });
  expect(response.status).toBe(502);
  expect(await response.json()).toEqual({ error: 'Red indisponible' });
});

it.each([
  ['POST auth/invitations', { email: ' qa@example.test ', display_name: ' QA ', role: 'operator' },
    { email: 'qa@example.test', display_name: 'QA', role: 'operator' }, '/auth/invitations', 201],
  ['PATCH users/[id]/role', { role: 'admin' }, { role: 'admin' }, '/users/item%20%2F1/role', 200],
  ['PATCH users/[id]/status', { is_active: false }, { is_active: false }, '/users/item%20%2F1/status', 200]
])('%s valida el cuerpo y conserva el rechazo del servicio', async (key, body, forwarded, path, status) => {
  let fail = false;
  const calls = upstream({ [key.split(' ')[0] + ' ' + path]: () => fail ? json({ detail: 'Acceso denegado' }, 403) : json(forwarded) });
  expect((await api(key, { body: {} })).status).toBe(422);
  expect(calls).toHaveLength(0);
  const response = await api(key, { body });
  expect(response.status).toBe(status);
  expect(await response.json()).toEqual(forwarded);
  expect(JSON.parse(calls[0].options.body)).toEqual(forwarded);
  fail = true;
  const denied = await api(key, { body });
  expect(denied.status).toBe(403);
  expect(await denied.json()).toEqual({ error: 'Acceso denegado' });
});

const camera = { source_id: 'camara1', name: 'Entrada', stream_path: 'door' };
it('impide editar con un nombre vacío o una ruta incompatible antes de contactar con FastAPI', async () => {
  const calls = upstream({});
  const invalidName = await api('PUT camera', { query: '?id=camara1', body: { name: ' ', url: 'https://media.example.test/door' } });
  const invalidUrl = await api('PUT camera', { query: '?id=camara1', body: { name: 'Entrada', url: 'https://media.example.test/invalid.path' } });
  expect(invalidName.status).toBe(400);
  expect(await invalidName.json()).toHaveProperty('error', expect.stringMatching(/nombre/));
  expect(invalidUrl.status).toBe(400);
  expect(await invalidUrl.json()).toHaveProperty('error', expect.stringMatching(/HTTPS/));
  expect(calls).toHaveLength(0);
});

it('recibe una invitación de administrador y rechaza un nombre que solo tiene espacios', async () => {
  const calls = upstream({ 'POST /auth/invitations': () => json({ id: 'fixture-invitation' }) });
  const data = { role: 'admin', email: 'qa@example.test', display_name: ' QA ' };
  const invalid = await api('POST auth/invitations', { body: { ...data, display_name: ' ' } });
  expect(invalid.status).toBe(422);
  expect(calls).toHaveLength(0);
  const valid = await api('POST auth/invitations', { body: data });
  expect(valid.status).toBe(201);
  expect(await valid.json()).toEqual({ id: 'fixture-invitation' });
  expect(JSON.parse(calls[0].options.body)).toEqual({ ...data, display_name: 'QA' });
});
it.each([
  ['GET camera', '', undefined, 503, /Servicio no disponible/],
  ['PUT camera', '?id=camara1', { name: 'Entrada', url: 'https://media.example.test/door' }, 404, /ya no existe/],
  ['DELETE camera', '?id=camara1', undefined, 403, /Sin permiso/]
])('%s traduce fallos sin inventar un resultado exitoso', async (key, query, body, status, message) => {
  vi.spyOn(console, 'error').mockImplementation(() => {});
  upstream({ 'GET /cameras': () => json({ detail: 'Sin permiso' }, status) });
  const response = await api(key, { query, body });
  expect(response.status).toBe(status);
  expect((await response.json()).error).toMatch(message);
});

it('conserva la cámara cuando el análisis no se puede detener', async () => {
  const calls = upstream({
    'GET /cameras': () => json([camera]),
    'DELETE /sources/camara1': () => json({ detail: 'Worker no disponible' }, 503)
  });
  const response = await api('DELETE camera', { query: '?id=camara1' });
  expect(await response.json()).toMatchObject({ removed: false, inferenceStopped: false, warning: expect.any(String) });
  expect(calls.map(({ key }) => key)).toEqual(['GET /cameras', 'DELETE /sources/camara1']);
});

it('propaga el conflicto del segundo intento de alta sin iniciar el análisis', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {});
  const calls = upstream({
    'GET /cameras': () => json([camera]),
    'POST /cameras': () => json({ detail: 'Identificador ocupado' }, 409)
  });
  const response = await api('POST camera', { body: { name: 'Patio', url: 'https://media.example.test/patio' } });
  expect(response.status).toBe(409);
  expect(await response.json()).toEqual({ error: 'Identificador ocupado' });
  expect(calls.map(({ key }) => key)).toEqual(['GET /cameras', 'POST /cameras', 'GET /cameras', 'POST /cameras']);
});

it('devuelve indisponibilidad al intentar iniciar una cámara existente', async () => {
  upstream({
    'GET /cameras': () => json([camera]),
    'POST /sources/start': () => json({ detail: 'Sin worker' }, 503)
  });
  const response = await api('POST camera/start', { body: { id: 'camara1' } });
  expect(response.status).toBe(502);
  expect(await response.json()).toEqual({ error: 'FastAPI 503: HTTP 503' });
});
it('conecta inventario, alta, edición, arranque y baja con sus contratos', async () => {
  const source = { status: 'running' };
  const calls = upstream({
    'GET /cameras': () => json([camera]), 'POST /cameras': () => json({ camera: { ...camera, source_id: 'camara2' } }),
    'PUT /cameras/camara1': () => json({ camera }), 'DELETE /cameras/camara1': () => json({ removed: true }),
    'POST /sources/start': () => json(source), 'DELETE /sources/camara1': () => json({})
  });
  const body = { name: ' Entrada ', url: 'https://media.example.test/door/' };
  expect(await (await api('GET camera')).json()).toMatchObject({ cameras: [{ id: 'camara1' }] });
  expect((await api('POST camera', { body: { ...body, name: 'x'.repeat(101) } })).status).toBe(400);
  expect((await api('POST camera', { body: { ...body, url: 'http://media.example.test/door' } })).status).toBe(400);
  expect((await api('POST camera', { body })).status).toBe(201);
  expect((await api('PUT camera', { body })).status).toBe(400);
  expect(await (await api('PUT camera', { query: '?id=camara1', body })).json()).toMatchObject({ camera: { id: 'camara1' } });
  expect(await (await api('POST camera/start', { body: { id: 'camara1' } })).json()).toEqual({ source });
  expect((await api('POST camera/start', { body: { id: 'missing' } })).status).toBe(404);
  expect((await api('DELETE camera')).status).toBe(400);
  expect(await (await api('DELETE camera', { query: '?id=camara1' })).json()).toMatchObject({ removed: true, inferenceStopped: true });
  expect(JSON.parse(calls.find((call) => call.key === 'POST /cameras').options.body)).toEqual({ ...camera, source_id: 'camara2' });
});

it.each(['GET monitoring', 'GET inference'])('%s distingue datos frescos de indisponibilidad', async (key) => {
  let unavailable = false;
  upstream({
    'GET /health': () => unavailable ? json({}, 503) : json({ status: 'ok', rtsp: { workers: [{}] } }),
    'GET /cameras': () => json([camera]), 'GET /alerts': () => json({ items: [] }),
    'GET /sources': () => json({ sources: [{ ...camera, status: 'running' }] }),
    'GET /sources/camara1/status': () => json({ status: 'running' }),
    'GET /detections': () => json([])
  });
  const response = await api(key, { query: '?id=camara1' });
  expect(response.status).toBe(200);
  expect(await response.json()).toMatchObject({ available: true });
  unavailable = true;
  const failure = await api(key);
  expect(failure.status).toBe(502);
  expect(await failure.json()).toMatchObject({ available: false });
});
