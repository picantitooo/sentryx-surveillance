import { fireEvent, render, screen, waitFor, within } from '@testing-library/svelte';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import Dashboard from '../../../src/routes/+page.svelte';
import SignIn from '../../../src/routes/sign-in/+page.svelte';
import Invitation from '../../../src/routes/accept-invitation/+page.svelte';
import Users from '../../../src/routes/users/+page.svelte';
import { getClerk, getSessionToken, signOutAndRedirect } from '../../../src/lib/auth/clerk-client.js';

vi.mock('../../../src/lib/auth/clerk-client.js', () => ({
  getClerk: vi.fn(), getSessionToken: vi.fn(), signOutAndRedirect: vi.fn(), sentriXAppearance: {}
}));
beforeEach(() => {
  vi.resetAllMocks();
  history.replaceState(null, '', '/');
  sessionStorage.clear();
  localStorage.clear();
  vi.mocked(getSessionToken).mockResolvedValue('fixture');
});

const entry = { id: 'camara1', name: 'Entrada QA', number: 1, url: 'https://media.example.test/door' };

it('reintenta errores transitorios de perfil y permite recuperar la sesión manualmente', async () => {
  let attempts = 0;
  dashboardApi((url) => {
    if (url.pathname !== '/api/auth/me') return;
    if (++attempts <= 3) throw new TypeError('Sin red');
    return Response.json({ role: 'admin' });
  });
  vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
  try {
    render(Dashboard);
    await vi.advanceTimersByTimeAsync(0);
    expect(attempts).toBe(1);
    await vi.advanceTimersByTimeAsync(1000);
    expect(attempts).toBe(2);
    await vi.advanceTimersByTimeAsync(3000);
    expect(screen.getByText(/Revisa tu conexión/)).toBeVisible();
    await fireEvent.click(screen.getByRole('button', { name: 'Reintentar' }));
    await vi.advanceTimersByTimeAsync(0);
    expect(screen.getByRole('heading', { name: 'Resumen general' })).toBeVisible();
    expect(attempts).toBe(4);
  } finally { vi.useRealTimers(); }
});

it('cierra la sesión cuando el perfil devuelve 401 y no carga datos del panel', async () => {
  const request = dashboardApi((url) => url.pathname === '/api/auth/me'
    ? Response.json({}, { status: 401 }) : undefined);
  render(Dashboard);
  expect(await screen.findByText(/Tu sesión expiró/)).toBeVisible();
  expect(signOutAndRedirect).toHaveBeenCalledOnce();
  expect(request.mock.calls.map(([path]) => path)).toEqual(['/api/auth/me']);
});

it('informa el fallo de invitación, conserva el formulario y restaura el botón', async () => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  const request = vi.fn().mockResolvedValueOnce(Response.json({ role: 'admin' }))
    .mockResolvedValueOnce(Response.json({ items: [{ id: 'a', role: 'admin', email: 'admin@example.test',
      display_name: 'Administración QA', is_active: false }] }))
    .mockResolvedValueOnce(Response.json({ error: 'Correo ya invitado' }, { status: 409 }));
  vi.stubGlobal('fetch', request);
  render(Users);
  expect(await screen.findByRole('cell', { name: 'Administración QA' })).toBeVisible();
  expect(screen.getByText('Inactivo')).toBeVisible();
  const email = screen.getByLabelText('Correo electrónico');
  await fireEvent.input(email, { target: { value: 'admin@example.test' } });
  await fireEvent.input(screen.getByLabelText('Nombre visible'), { target: { value: 'QA' } });
  await fireEvent.change(screen.getByLabelText('Rol'), { target: { value: 'admin' } });
  const submit = screen.getByRole('button', { name: /Enviar invitación/ });
  await fireEvent.click(submit);
  expect(await screen.findByRole('alert')).toHaveTextContent('Correo ya invitado');
  expect(email).toHaveValue('admin@example.test');
  expect(submit).toBeEnabled();
  expect(JSON.parse(request.mock.calls[2][1].body).role).toBe('admin');
  expect(request).toHaveBeenCalledTimes(3);
});

it('mantiene oculto el formulario de usuarios si falla la consulta del perfil', async () => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  const request = vi.fn().mockResolvedValue(new Response('gateway', { status: 502 }));
  vi.stubGlobal('fetch', request);
  render(Users);
  expect(await screen.findByRole('alert')).toHaveTextContent('HTTP 502');
  expect(screen.queryByLabelText('Rol')).toBeNull();
  expect(request).toHaveBeenCalledOnce();
});

it.each(['caducada', 'corrupta'])('recarga detecciones si la caché está %s', async (kind) => {
  let calls = 0;
  dashboardApi((url) => {
    if (url.pathname !== '/api/detections') return;
    return Response.json({ items: [{ id: 'd', clase: ++calls === 1 ? 'robo' : 'hurto' }] });
  });
  render(Dashboard);
  await navigate('Detecciones');
  expect(await screen.findByRole('cell', { name: 'robo' })).toBeVisible();
  const key = Object.keys(sessionStorage).find((key) => sessionStorage.getItem(key)?.includes('"robo"'))!;
  expect(key).toBeDefined();
  sessionStorage.setItem(key, kind === 'corrupta' ? '{' : JSON.stringify({ savedAt: 0, value: { items: [] } }));
  await navigate('Resumen general');
  await navigate('Detecciones');
  expect(await screen.findByRole('cell', { name: 'hurto' })).toBeVisible();
  expect(calls).toBeGreaterThan(1);
});

it('mantiene operativa la consulta cuando el navegador impide guardar la caché', async () => {
  const write = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new DOMException('Cuota'); });
  try {
    dashboardApi((url) => url.pathname === '/api/detections'
      ? Response.json({ items: [{ id: 'd', clase: 'robo' }] }) : undefined);
    render(Dashboard);
    await navigate('Detecciones');
    expect(await screen.findByRole('cell', { name: 'robo' })).toBeVisible();
    expect(screen.queryByText(/No se pudieron consultar las detecciones/)).toBeNull();
  } finally { write.mockRestore(); }
});

it('cierra el formulario con Escape y devuelve el foco a la acción que lo abrió', async () => {
  dashboardApi(() => undefined);
  render(Dashboard);
  await navigate('Cámaras');
  await screen.findByText(entry.name);
  const open = screen.getByRole('button', { name: /Agregar cámara/ });
  await fireEvent.click(open);
  const dialog = await screen.findByRole('dialog');
  const close = within(dialog).getByRole('button', { name: 'Cerrar', exact: true });
  expect(within(dialog).getByLabelText(/Nombre de la cámara/)).toHaveFocus();
  close.focus();
  await fireEvent.keyDown(close, { key: 'Tab', shiftKey: true });
  const submit = within(dialog).getByRole('button', { name: /Guardar|Registrar/ });
  expect(submit).toHaveFocus();
  await fireEvent.keyDown(submit, { key: 'Tab' });
  expect(close).toHaveFocus();
  await fireEvent.keyDown(close, { key: 'Escape' });
  expect(screen.queryByRole('dialog')).toBeNull();
  expect(open).toHaveFocus();
});
function dashboardApi(handle: (url: URL, options: RequestInit) => Response | Promise<Response> | undefined, cameras = [entry]) {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  const request = vi.fn(async (path: string, options: RequestInit) => {
    const url = new URL(path, location.origin);
    const result = await handle(url, options);
    if (result) return result;
    switch (url.pathname) {
      case '/api/auth/me': return Response.json({ role: 'admin' });
      case '/api/camera': return Response.json({ cameras });
      case '/api/monitoring': return Response.json({ available: false, sources: {}, alerts: [] });
      case '/api/detections/summary': return Response.json({ total: 0 });
      default: throw new Error('Solicitud inesperada: ' + url.pathname);
    }
  });
  vi.stubGlobal('fetch', request);
  return request;
}
async function navigate(name: string) {
  const nav = await screen.findByRole('navigation', { name: 'Navegación principal' });
  await fireEvent.click(within(nav).getByRole('button', { name, exact: true }));
}

it('previene registros duplicados e inseguros y conserva campos ante un fallo del servidor', async () => {
  const api = dashboardApi((url, options) => url.pathname === '/api/camera' && options.method === 'POST'
    ? Response.json({ error: 'Servicio temporalmente caído' }, { status: 503 }) : undefined);
  render(Dashboard);
  await navigate('Cámaras');
  await screen.findByText(entry.name);
  await fireEvent.click(screen.getByRole('button', { name: /Agregar cámara/ }));
  const dialog = screen.getByRole('dialog', { name: 'Registrar cámara' });
  const name = within(dialog).getByLabelText(/Nombre de la cámara/);
  const url = within(dialog).getByLabelText(/Dirección WebRTC/);
  const form = name.closest('form')!;
  await fireEvent.submit(form);
  expect(within(dialog).getByText('Ingresa el nombre de la cámara.')).toBeVisible();
  await fireEvent.input(name, { target: { value: 'Patio' } });
  for (const [value, message] of [
    ['mal formada', /Ingresa una dirección HTTPS válida/],
    ['http://media.example.test/other', /debe utilizar HTTPS/],
    [entry.url + '/', /ya está vinculada/]
  ] as const) {
    await fireEvent.input(url, { target: { value } });
    await fireEvent.submit(form);
    expect(within(dialog).getByText(message)).toBeVisible();
  }
  expect(api.mock.calls.some(([, options]) => options.method === 'POST')).toBe(false);
  await fireEvent.input(url, { target: { value: 'https://media.example.test/patio/' } });
  await fireEvent.submit(form);
  expect(await within(dialog).findByText('Servicio temporalmente caído')).toBeVisible();
  expect(name).toHaveValue('Patio');
  expect(url).toHaveValue('https://media.example.test/patio');
  expect(screen.queryByText('Operación completada')).toBeNull();
});

it('registra la cámara aunque el análisis no arranque y permite reintentar', async () => {
  const api = dashboardApi((url, options) => {
    if (url.pathname === '/api/camera' && options.method === 'POST') {
      return Response.json({ camera: entry, inference: { available: false } }, { status: 201 });
    }
    if (url.pathname === '/api/camera/start') return Response.json({ source: { status: 'pending' } });
  }, []);
  render(Dashboard);
  await navigate('Monitoreo en vivo');
  await fireEvent.click(await screen.findByRole('button', { name: 'Registrar cámara' }));
  const dialog = await screen.findByRole('dialog', { name: 'Registrar cámara' });
  const name = within(dialog).getByLabelText(/Nombre de la cámara/);
  await fireEvent.input(name, { target: { value: entry.name } });
  await fireEvent.input(within(dialog).getByLabelText(/Dirección WebRTC/), { target: { value: entry.url } });
  await fireEvent.submit(name.closest('form')!);
  expect(await screen.findByText(/La inferencia no respondió/)).toBeVisible();
  const retry = await screen.findByRole('button', { name: /Reintentar IA/ });
  await waitFor(() => expect(retry).toBeEnabled());
  await fireEvent.click(retry);
  expect(await screen.findByText('Solicitud enviada al servidor de inferencia.')).toBeVisible();
  expect(api.mock.calls.find(([url]) => url === '/api/camera/start')?.[1].body).toBe('{"id":"camara1"}');
});

it('distingue carga, vacío y fallo de detecciones y transmite filtros', async () => {
  let resolveFirst!: (response: Response) => void;
  const first = new Promise<Response>((resolve) => { resolveFirst = resolve; });
  const api = dashboardApi((url) => {
    if (url.pathname !== '/api/detections') return;
    return url.searchParams.has('clase') ? Response.json({ error: 'Consulta caída' }, { status: 502 }) : first;
  });
  render(Dashboard);
  await navigate('Detecciones');
  expect(await screen.findByText('Consultando detecciones…')).toBeVisible();
  resolveFirst(Response.json({ items: [], total: 0 }));
  expect(await screen.findByText('No hay detecciones para los filtros seleccionados.')).toBeVisible();
  await fireEvent.change(screen.getByLabelText('Acción estimada'), { target: { value: 'robo' } });
  expect(await screen.findByText(/No se pudieron consultar las detecciones: Consulta caída/)).toBeVisible();
  expect(api.mock.calls.some(([url]) => url.includes('offset=0&clase=robo'))).toBe(true);
});

it('consulta alertas, abre evidencias y muestra un clip parcial', async () => {
  const alert = { id: 'evt /1', clase: 'robo', status: 'interrupted', camera: 'camara1',
    fecha_hora: '2026-11-11T15:00:00Z', interruption_reason: 'Señal interrumpida' };
  const request = dashboardApi((url) => {
    if (url.pathname === '/api/alerts') return Response.json({ items: [alert], total: 1 });
    if (url.pathname === '/api/alerts/evt%20%2F1') return Response.json(alert);
    if (url.pathname.endsWith('/clip')) return Response.json({ status: 'partial', url: '/fixture.mp4' });
  });
  render(Dashboard);
  await navigate('Eventos y alertas');
  await fireEvent.change(await screen.findByLabelText('Estado'), { target: { value: 'interrupted' } });
  await fireEvent.click(await screen.findByRole('button', { name: /Ver detalle/ }));
  const dialog = await screen.findByRole('dialog');
  expect(await within(dialog).findByText('Clip parcial')).toBeVisible();
  expect(within(dialog).getByText('Señal interrumpida')).toBeVisible();
  expect(request.mock.calls.some(([url]) => url.includes('status=interrupted'))).toBe(true);
  await fireEvent.keyDown(dialog, { key: 'Escape' });
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
});

it('reutiliza la consulta de alertas al volver y permite ignorar la caché al actualizar', async () => {
  let count = 0;
  dashboardApi((url) => {
    if (url.pathname !== '/api/alerts') return;
    const camera = ++count === 1 ? 'Entrada archivada' : 'Entrada actualizada';
    return Response.json({ items: [{ id: 'evt', clase: 'robo', status: 'closed', camera }], total: 1 });
  });
  render(Dashboard);
  await navigate('Eventos y alertas');
  expect(await screen.findByText('Entrada archivada')).toBeVisible();
  await navigate('Resumen general');
  await navigate('Eventos y alertas');
  expect(await screen.findByText('Entrada archivada')).toBeVisible();
  expect(count).toBe(1);
  await fireEvent.click(screen.getByRole('button', { name: 'Actualizar eventos' }));
  expect(await screen.findByText('Entrada actualizada')).toBeVisible();
  expect(count).toBe(2);
});

it('permite editar la misma transmisión y muestra el fallo de reinicio sin deshacer la edición', async () => {
  const api = dashboardApi((url, options) => {
    if (url.pathname === '/api/camera' && options.method === 'PUT') {
      return Response.json({ camera: { ...entry, name: 'Patio QA' }, inference: { available: false, error: 'Worker en pausa' } });
    }
  });
  render(Dashboard);
  await navigate('Cámaras');
  await fireEvent.click(await screen.findByRole('button', { name: /Editar / }));
  const dialog = await screen.findByRole('dialog', { name: 'Editar cámara' });
  const name = within(dialog).getByLabelText(/Nombre de la cámara/);
  await fireEvent.input(name, { target: { value: 'Patio QA' } });
  await fireEvent.submit(name.closest('form')!);
  expect(await screen.findByText('Patio QA')).toBeVisible();
  expect(screen.getByText('Cámara actualizada, pero no se pudo reiniciar el análisis.')).toBeVisible();
  expect(screen.getByRole('alert')).toHaveTextContent('Worker en pausa');
  expect(api.mock.calls.find(([, options]) => options.method === 'PUT')?.[0]).toBe('/api/camera?id=camara1');
});

it('persiste el contraste reforzado y restaura la preferencia al montar de nuevo', async () => {
  dashboardApi(() => undefined, []);
  const first = render(Dashboard);
  await fireEvent.click(await screen.findByRole('button', { name: 'Accesibilidad' }));
  await fireEvent.click(screen.getByRole('button', { name: /Activar contraste reforzado/ }));
  expect(screen.getByRole('button', { name: /Desactivar contraste reforzado/ })).toHaveAttribute('aria-pressed', 'true');
  first.unmount();
  render(Dashboard);
  await fireEvent.click(await screen.findByRole('button', { name: 'Accesibilidad' }));
  expect(screen.getByRole('button', { name: /Desactivar contraste reforzado/ })).toHaveAttribute('aria-pressed', 'true');
});

it('pagina fuentes y permite ocultar y recuperar el reproductor de la cámara seleccionada', async () => {
  const cameras = Array.from({ length: 5 }, (_, i) => ({
    ...entry, id: 'camara' + (i + 1), number: i + 1, name: 'Fuente QA ' + (i + 1), url: 'about:blank'
  }));
  const request = dashboardApi((url) => {
    if (url.pathname === '/api/monitoring') return Response.json({ available: true, alerts: [], sources: {
      camara5: { status: 'running', last_frame_age_seconds: 1, frames_received: 20, latest_result: {
        clase: 'robo', confianza: 0.9, anomaly_score: 0.88, processing_ms: 12, alert: { incident: true }
      } }
    } });
    if (url.pathname === '/api/camera/start') return Response.json({ error: 'Worker ocupado' }, { status: 503 });
  }, cameras);
  render(Dashboard);
  await navigate('Monitoreo en vivo');
  const page = await screen.findByRole('navigation', { name: 'Paginación de cámaras del monitor' });
  expect(screen.getByTitle('Video de Fuente QA 1')).toBeVisible();
  await fireEvent.click(within(page).getByRole('button', { name: /Siguiente/ }));
  expect(screen.getByTitle('Video de Fuente QA 5')).toBeVisible();
  expect(screen.queryByTitle('Video de Fuente QA 1')).toBeNull();
  await fireEvent.click(within(page).getByRole('button', { name: /Anterior/ }));
  expect(screen.getByTitle('Video de Fuente QA 1')).toBeVisible();
  await fireEvent.click(within(page).getByRole('button', { name: /Siguiente/ }));
  await fireEvent.click(screen.getByRole('button', { name: 'Ampliar' }));
  expect(await screen.findByRole('heading', { name: 'Clasificación en vivo' })).toBeVisible();
  expect(await screen.findByText('12.00 ms')).toBeVisible();
  expect(screen.getByText('robo', { exact: true })).toBeVisible();
  await fireEvent.click(screen.getByRole('button', { name: 'Ocultar' }));
  expect(screen.queryByTitle('Video de Fuente QA 5')).toBeNull();
  expect(screen.getByText('Reproductor oculto')).toBeVisible();
  await fireEvent.click(screen.getByRole('button', { name: 'Mostrar' }));
  expect(screen.getByTitle('Video de Fuente QA 5')).toBeVisible();
  await fireEvent.click(screen.getByRole('button', { name: /Activar \/ reintentar análisis/ }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Worker ocupado');
  expect(request.mock.calls.find(([url]) => url === '/api/camera/start')?.[1].body).toBe('{"id":"camara5"}');
});

it('distingue el cierre de un incidente de un receptor conectado sin fotogramas', async () => {
  dashboardApi((url) => {
    if (url.pathname === '/api/monitoring') return Response.json({ available: true, sources: {
      camara1: { status: 'reconnecting', latest_result: { class_name: 'hurto', alert: { closing: true } } }
    } });
  }, [{ ...entry, url: 'about:blank' }]);
  render(Dashboard);
  await navigate('Monitoreo en vivo');
  await fireEvent.click(await screen.findByRole('button', { name: 'Ampliar' }));
  expect(await screen.findByText('Finalizando incidente…')).toBeVisible();
  const technical = screen.getByRole('heading', { name: 'Estado del análisis' }).closest('section')!;
  expect(within(technical).getByText('reconnecting')).toBeVisible();
  expect(within(technical).getByText('Conectada')).toBeVisible();
  expect(within(technical).getAllByText('—').length).toBeGreaterThan(0);
});

it('permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta', async () => {
  const request = dashboardApi((url) => {
    if (url.pathname !== '/api/alerts') return;
    if (url.searchParams.has('clase')) return Response.json({ error: 'Eventos no disponibles' }, { status: 502 });
    const offset = Number(url.searchParams.get('offset'));
    return Response.json({ total: 100, items: [{ id: 'evt-' + offset, camera: offset ? 'Patio QA' : 'Entrada QA',
      status: 'closed', clase: 'hurto' }] });
  });
  render(Dashboard);
  await navigate('Eventos y alertas');
  expect(await screen.findByText('Entrada QA')).toBeVisible();
  const nav = await screen.findByRole('navigation', { name: 'Paginación de eventos' });
  await fireEvent.click(within(nav).getByRole('button', { name: /Siguiente/ }));
  expect(await screen.findByText('Patio QA')).toBeVisible();
  await fireEvent.click(within(nav).getByRole('button', { name: /Anterior/ }));
  expect(await screen.findByText('Entrada QA')).toBeVisible();
  await fireEvent.change(screen.getByLabelText('Cámara'), { target: { value: 'camara1' } });
  await fireEvent.input(screen.getByLabelText('Clase'), { target: { value: 'robo' } });
  expect(await screen.findByRole('alert')).toHaveTextContent('Eventos no disponibles');
  const urls = request.mock.calls.map(([path]) => new URL(path, location.origin));
  expect(urls.some(({ searchParams }) => searchParams.get('camera') === 'camara1'
    && searchParams.get('clase') === 'robo' && searchParams.get('offset') === '0')).toBe(true);
});

it('mantiene la cámara si el borrado falla y permite descartar el aviso', async () => {
  vi.stubGlobal('confirm', () => true);
  dashboardApi((url, options) => url.pathname === '/api/camera' && options.method === 'DELETE'
    ? Response.json({ error: 'No se pudo eliminar' }, { status: 503 }) : undefined);
  render(Dashboard);
  await navigate('Cámaras');
  await fireEvent.click(await screen.findByRole('button', { name: /Eliminar / }));
  const error = await screen.findByRole('alert');
  expect(error).toHaveTextContent('No se pudo eliminar');
  expect(screen.getByText(entry.name)).toBeVisible();
  await fireEvent.click(within(error).getByRole('button', { name: 'Cerrar aviso' }));
  expect(screen.queryByRole('alert')).toBeNull();
});

it('restablece tamaño de texto, espaciado y ayudas de lectura', async () => {
  dashboardApi(() => undefined, []);
  render(Dashboard);
  await fireEvent.click(await screen.findByRole('button', { name: 'Accesibilidad' }));
  const size = screen.getByRole('button', { name: /Agrandar texto/ });
  await fireEvent.click(size);
  expect(size).toHaveTextContent('Grande');
  await fireEvent.click(size);
  expect(size).toHaveTextContent('Muy grande');
  await fireEvent.click(size);
  expect(size).toHaveAttribute('aria-pressed', 'false');
  for (const name of [/Separar letras/, /Lectura para dislexia/, /Alinear lectura/, /Reducir movimiento/]) {
    const toggle = screen.getByRole('button', { name });
    await fireEvent.click(toggle);
    expect(toggle).toHaveAttribute('aria-pressed', 'true');
  }
  await fireEvent.click(screen.getByRole('button', { name: /Restablecer configuraciones/ }));
  expect(screen.getByRole('button', { name: /Separar letras/ })).toHaveAttribute('aria-pressed', 'false');
  expect(screen.getByRole('button', { name: /Reducir movimiento/ })).toHaveAttribute('aria-pressed', 'false');
  await fireEvent.click(screen.getByRole('button', { name: /Cerrar menú de accesibilidad/ }));
  expect(screen.queryByRole('heading', { name: 'Menú de accesibilidad' })).toBeNull();
});

it('respeta la cancelación del borrado y elimina la fuente tras confirmación y éxito', async () => {
  const confirm = vi.fn().mockReturnValueOnce(false).mockReturnValueOnce(true);
  vi.stubGlobal('confirm', confirm);
  const request = dashboardApi((url, options) => url.pathname === '/api/camera' && options.method === 'DELETE'
    ? Response.json({ removed: true, inferenceStopped: true }) : undefined);
  render(Dashboard);
  await navigate('Cámaras');
  const remove = await screen.findByRole('button', { name: /Eliminar / });
  await fireEvent.click(remove);
  expect(screen.getByText(entry.name)).toBeVisible();
  expect(request.mock.calls.some(([, opts]) => opts.method === 'DELETE')).toBe(false);
  await fireEvent.click(remove);
  expect(await screen.findByText('Aún no hay cámaras')).toBeVisible();
  expect(screen.getByText(/Se eliminó la cámara/)).toBeVisible();
});

it('resume incidencias por clase y hora y abre los eventos desde una alerta prioritaria', async () => {
  const alert = { id: 'evt', status: 'active', clase: 'vandalismo', camera: 'camara1',
    timestamp_inicio: 1762858800 };
  const api = dashboardApi((url) => {
    if (url.pathname === '/api/detections/summary') return Response.json({ total: 106,
      by_class: { normal: 100, robo: 4, hurto: 2, sin_datos: 0 },
      by_hour: [{ hour: 8, anomalies: 4 }, { hour: '9', total: 2 }]
    });
    if (url.pathname === '/api/monitoring') return Response.json({ available: true, alerts: [alert], sources: {
      camara1: { status: 'running', last_frame_age_seconds: 1, latest_result: {
        clase: 'hurto', confianza: 0.92, fecha_hora: '2026-11-11T15:00:00Z'
      } }
    } });
    if (url.pathname === '/api/alerts') return Response.json({ items: [alert], total: 1 });
  });
  render(Dashboard);
  const priority = await screen.findByRole('button', { name: /vandalismo/ });
  const distribution = screen.getByRole('heading', { name: 'Detecciones por tipo' }).closest('section')!;
  expect(await within(distribution).findByText('robo')).toBeVisible();
  expect(within(distribution).getByText('hurto')).toBeVisible();
  expect(within(distribution).queryByText('normal')).toBeNull();
  expect(within(distribution).queryByText('sin datos')).toBeNull();
  expect(screen.getByTitle('8:00 — 4 incidencias')).toBeInTheDocument();
  expect(screen.getByTitle('9:00 — 2 incidencias')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /hurto.*camara1/i })).toBeVisible();
  await fireEvent.click(priority);
  expect(await screen.findByRole('heading', { name: 'Eventos confirmados' })).toBeVisible();
  expect(api.mock.calls.some(([path]) => path.startsWith('/api/alerts?'))).toBe(true);
});

it('actualiza el estado de la cámara al sondear y se recupera después de una caída', async () => {
  let polls = 0;
  dashboardApi((url) => {
    if (url.pathname !== '/api/monitoring') return;
    polls++;
    if (polls === 2) return Response.json({ error: 'Sin servicio' }, { status: 502 });
    return Response.json({ available: true, alerts: [], sources: {
      camara1: { status: 'running', last_frame_age_seconds: 1 }
    } });
  });
  vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval'] });
  const view = render(Dashboard);
  let mounted = true;
  try {
    expect(await screen.findByText('1 de 1 disponibles')).toBeVisible();
    await vi.advanceTimersByTimeAsync(3000);
    expect(await screen.findByText('0 de 1 disponibles')).toBeVisible();
    await vi.advanceTimersByTimeAsync(3000);
    expect(await screen.findByText('1 de 1 disponibles')).toBeVisible();
    view.unmount();
    mounted = false;
    await vi.advanceTimersByTimeAsync(3000);
    expect(polls).toBe(3);
  } finally {
    if (mounted) view.unmount();
    vi.useRealTimers();
  }
});

it('mantiene el evento visible cuando la consulta del clip falla', async () => {
  const alert = { id: 'evt-missing', clase: 'robo', status: 'closed', camera: 'Entrada QA' };
  dashboardApi((url) => {
    if (url.pathname === '/api/alerts') return Response.json({ items: [alert] });
    if (url.pathname === '/api/alerts/evt-missing') return Response.json(alert);
    if (url.pathname.endsWith('/clip')) return Response.json({ error: 'Evidencia no disponible' }, { status: 502 });
  });
  render(Dashboard);
  await navigate('Eventos y alertas');
  await fireEvent.click(await screen.findByRole('button', { name: /Ver detalle/ }));
  const dialog = await screen.findByRole('dialog', { name: 'robo' });
  expect(await within(dialog).findByText(/No se pudo consultar el clip: Evidencia no disponible/)).toBeVisible();
  expect(within(dialog).getByText('evt-missing')).toBeVisible();
  await fireEvent.click(within(dialog).getByRole('button', { name: 'Cerrar detalle del evento' }));
  expect(screen.queryByRole('dialog')).toBeNull();
});

it('pagina el historial técnico, mantiene sus métricas y vuelve al inicio al buscar por sesión', async () => {
  dashboardApi((url) => {
    if (url.pathname !== '/api/service-logs') return;
    return Response.json({ logs: Array.from({ length: 6 }, (_, i) => ({
      id: 'log-' + i, message: 'Registro QA ' + i, level: i ? 'WARNING' : 'ERROR',
      session_id: 'session-' + i, window_id: 'window-' + i, detection_id: 'det-' + i,
      processing_ms: 10 + i, inference_ms: i % 2 ? 3 : null
    })) });
  });
  render(Dashboard);
  await navigate('Registros del servicio');
  const pagination = await screen.findByRole('navigation', { name: 'Paginación de registros técnicos' });
  expect(screen.getByText('Registro QA 0')).toBeVisible();
  expect(screen.getByText('12.50 ms')).toBeVisible();
  await fireEvent.click(within(pagination).getByRole('button', { name: /Siguiente/ }));
  expect(screen.getByText('Registro QA 5')).toBeVisible();
  expect(screen.getByText('Detección: det-5')).toBeVisible();
  await fireEvent.click(within(pagination).getByRole('button', { name: /Anterior/ }));
  expect(screen.queryByText('Registro QA 5')).toBeNull();
  await fireEvent.click(within(pagination).getByRole('button', { name: /Siguiente/ }));
  await fireEvent.input(screen.getByPlaceholderText(/Evento, mensaje/), { target: { value: 'SESSION-0' } });
  expect(screen.getByText('Registro QA 0')).toBeVisible();
  expect(screen.getByText('Página 1 de 1')).toBeVisible();
});

it('usa el total del servidor y vuelve a la página anterior conservando el resultado', async () => {
  const request = dashboardApi((url) => {
    if (url.pathname !== '/api/detections') return;
    const second = url.searchParams.get('offset') === '10';
    return Response.json({ total: 11, items: [{ id: second ? 'second' : 'first',
      clase: second ? 'hurto' : 'robo', camera: 'camara1', confianza: 0.95 }] });
  });
  render(Dashboard);
  await navigate('Detecciones');
  expect(await screen.findByRole('cell', { name: 'robo' })).toBeVisible();
  const pagination = await screen.findByRole('navigation', { name: 'Paginación de detecciones' });
  expect(within(pagination).getByRole('button', { name: /Anterior/ })).toBeDisabled();
  await fireEvent.click(within(pagination).getByRole('button', { name: /Siguiente/ }));
  expect(await screen.findByRole('cell', { name: 'hurto' })).toBeVisible();
  expect(within(pagination).getByRole('button', { name: /Siguiente/ })).toBeDisabled();
  await fireEvent.click(within(pagination).getByRole('button', { name: /Anterior/ }));
  expect(await screen.findByRole('cell', { name: 'robo' })).toBeVisible();
  const offsets = request.mock.calls.filter(([path]) => path.startsWith('/api/detections?'))
    .map(([path]) => new URL(path, location.origin).searchParams.get('offset'));
  expect(offsets[0]).toBe('0');
  expect(offsets).toContain('10');
  expect(within(pagination).getByRole('button', { name: /Anterior/ })).toBeDisabled();
});

it('filtra registros por nivel y cámara y recupera la lista tras un error', async () => {
  let fail = true;
  const request = dashboardApi((url) => {
    if (url.pathname !== '/api/service-logs') return;
    if (fail) return Response.json({ error: 'Sin conexión' }, { status: 502 });
    return Response.json({ logs: [{ id: '1', camera: 'camara1', level: 'ERROR', message: 'Worker detenido',
      event_type: 'worker_stopped', processing_ms: 20, inference_ms: 5 }] });
  });
  render(Dashboard);
  await navigate('Registros del servicio');
  expect(await screen.findByText('Sin conexión')).toBeVisible();
  fail = false;
  await fireEvent.change(screen.getByLabelText('Nivel'), { target: { value: 'ERROR' } });
  await screen.findByText('Worker detenido');
  await fireEvent.change(screen.getByLabelText('Cámara'), { target: { value: 'camara1' } });
  await waitFor(() => expect(request.mock.calls.some(([url]) => url.includes('level=ERROR&camera=camara1'))).toBe(true));
  expect(await screen.findByText('Worker detenido')).toBeVisible();
  expect(screen.queryByText('Sin conexión')).not.toBeInTheDocument();
  await fireEvent.input(screen.getByPlaceholderText(/Evento, mensaje/), { target: { value: 'sin coincidencias' } });
  expect(screen.queryByText('Worker detenido')).not.toBeInTheDocument();
});
afterEach(() => vi.unstubAllGlobals());

it('monta el ingreso por invitación y desmonta el widget al salir', async () => {
  const mountSignIn = vi.fn(), unmountSignIn = vi.fn();
  vi.mocked(getClerk).mockResolvedValue({ mountSignIn, unmountSignIn });
  const view = render(SignIn);
  const host = screen.getByLabelText('Formulario de inicio de sesión');
  await waitFor(() => expect(mountSignIn).toHaveBeenCalledWith(host,
    expect.objectContaining({ routing: 'hash', withSignUp: false, forceRedirectUrl: '/' })));
  view.unmount();
  expect(unmountSignIn).toHaveBeenCalledWith(host);
});

it('muestra un error de Clerk en el ingreso', async () => {
  vi.mocked(getClerk).mockRejectedValue(new Error('SDK no disponible'));
  render(SignIn);
  expect(await screen.findByRole('alert')).toHaveTextContent('SDK no disponible');
});

it('rechaza una invitación sin ticket antes de cargar el SDK', async () => {
  render(Invitation);
  expect(await screen.findByRole('alert')).toHaveTextContent('no es válida o ya venció');
  expect(getClerk).not.toHaveBeenCalled();
});

it('monta y limpia el alta cuando la URL contiene un ticket', async () => {
  history.replaceState(null, '', '/accept-invitation?__clerk_ticket=fixture');
  const mountSignUp = vi.fn(), unmountSignUp = vi.fn();
  vi.mocked(getClerk).mockResolvedValue({ mountSignUp, unmountSignUp });
  const view = render(Invitation);
  await waitFor(() => expect(mountSignUp).toHaveBeenCalledWith(expect.any(HTMLElement),
    expect.objectContaining({ routing: 'hash', forceRedirectUrl: '/' })));
  const host = mountSignUp.mock.calls[0][0];
  view.unmount();
  expect(unmountSignUp).toHaveBeenCalledWith(host);
});

it('impide que un operador vea el formulario o consulte el inventario de usuarios', async () => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  const fetch = vi.fn().mockResolvedValue(Response.json({ role: 'operator' }));
  vi.stubGlobal('fetch', fetch);
  render(Users);
  expect(await screen.findByRole('alert')).toHaveTextContent('solo para administradores');
  expect(screen.queryByLabelText('Rol')).not.toBeInTheDocument();
  expect(fetch).toHaveBeenCalledTimes(1);
});

it('envía la invitación del administrador y actualiza el inventario', async () => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  const fetch = vi.fn().mockResolvedValueOnce(Response.json({ role: 'admin' }))
    .mockResolvedValueOnce(Response.json({ items: [] }))
    .mockResolvedValueOnce(Response.json({}, { status: 201 }))
    .mockResolvedValueOnce(Response.json({ items: [{ id: '1', email: 'qa@example.test', role: 'operator', is_active: true }] }));
  vi.stubGlobal('fetch', fetch);
  render(Users);
  const email = await screen.findByLabelText('Correo electrónico');
  await fireEvent.input(email, { target: { value: 'qa@example.test' } });
  await fireEvent.input(screen.getByLabelText('Nombre visible'), { target: { value: 'QA' } });
  await fireEvent.click(screen.getByRole('button', { name: /Enviar invitación/ }));
  expect(await screen.findByText('Invitación enviada a qa@example.test.')).toBeVisible();
  expect(await screen.findByRole('cell', { name: 'qa@example.test' })).toBeVisible();
  expect(JSON.parse(fetch.mock.calls[2][1].body)).toEqual({ email: 'qa@example.test', display_name: 'QA', role: 'operator' });
  expect(email).toHaveValue('');
});

it('mantiene el panel bloqueado si no existe configuración de acceso', async () => {
  vi.mocked(getClerk).mockResolvedValue(null);
  const fetch = vi.fn();
  vi.stubGlobal('fetch', fetch);
  render(Dashboard);
  expect(screen.getByRole('heading', { name: 'Verificando sesión' })).toBeVisible();
  expect(await screen.findByRole('heading', { name: 'Acceso no disponible' })).toBeVisible();
  expect(fetch).not.toHaveBeenCalled();
});

it('permite cerrar la sesión desde el bloqueo de una cuenta rechazada', async () => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  vi.stubGlobal('fetch', vi.fn(async () => Response.json({ error: 'Cuenta inactiva' }, { status: 403 })));
  render(Dashboard);
  await fireEvent.click(await screen.findByRole('button', { name: /Cerrar sesión e intentar/ }));
  expect(signOutAndRedirect).toHaveBeenCalledOnce();
});

it.each(['admin', 'operator'])('muestra las acciones de inventario permitidas al rol %s', async (role) => {
  vi.mocked(getClerk).mockResolvedValue({ user: {} });
  vi.stubGlobal('fetch', vi.fn(async (path: string) => {
    if (path === '/api/auth/me') return Response.json({ role });
    if (path === '/api/camera') return Response.json({ cameras: [{
      id: 'camara1', name: 'Entrada QA', number: 1, url: 'https://media.example.test/door'
    }] });
    if (path === '/api/monitoring') return Response.json({ available: false, sources: {}, alerts: [] });
    if (path.startsWith('/api/detections/summary')) return Response.json({ total: 0 });
    throw new Error('Solicitud inesperada: ' + path);
  }));
  render(Dashboard);
  await fireEvent.click(await screen.findByRole('button', { name: 'Cámaras', exact: true }));
  expect(await screen.findByRole('heading', { name: 'Inventario de cámaras' })).toBeVisible();
  expect(await screen.findByText('Entrada QA')).toBeVisible();
  expect(screen.getByRole('button', { name: /Reintentar IA/ })).toBeEnabled();
  expect(Boolean(screen.queryByRole('link', { name: 'Usuarios' }))).toBe(role === 'admin');
  expect(Boolean(screen.queryByRole('button', { name: /Eliminar / }))).toBe(role === 'admin');
  await fireEvent.click(screen.getByRole('button', { name: /Editar / }));
  expect(await screen.findByRole('heading', { name: 'Editar cámara' })).toBeVisible();
  await fireEvent.click(screen.getByRole('button', { name: 'Cerrar', exact: true }));
  expect(screen.queryByRole('heading', { name: 'Editar cámara' })).not.toBeInTheDocument();
});
