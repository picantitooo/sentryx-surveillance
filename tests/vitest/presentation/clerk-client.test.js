import { afterEach, beforeEach, expect, it, vi } from 'vitest';

beforeEach(() => vi.resetModules());
afterEach(() => {
  vi.unstubAllGlobals();
  document.querySelectorAll('script[src*="clerk.example.test"], link[href="https://clerk.example.test"]').forEach((node) => node.remove());
});

it('comparte una única carga e inicializa Clerk antes de solicitar el token', async () => {
  const key = 'pk_test_' + btoa('clerk.example.test$');
  const fetch = vi.fn().mockResolvedValue(Response.json({ publishableKey: key }));
  const getToken = vi.fn().mockResolvedValue('fixture-token');
  const clerk = { load: vi.fn().mockResolvedValue(undefined), session: { getToken } };
  vi.stubGlobal('fetch', fetch);
  vi.stubGlobal('Clerk', clerk);
  const { getClerk, getSessionToken } = await import('../../../src/lib/auth/clerk-client.js');
  const initializing = getClerk();
  const token = getSessionToken();
  await vi.waitFor(() => expect(document.querySelectorAll('script[src*="clerk.example.test"]')).toHaveLength(2));
  expect(getToken).not.toHaveBeenCalled();
  expect(document.querySelector('[data-clerk-publishable-key]')).toHaveAttribute('data-clerk-publishable-key', key);
  document.querySelectorAll('script[src*="clerk.example.test"]').forEach((node) => node.dispatchEvent(new Event('load')));
  expect(await initializing).toBe(clerk);
  expect(await token).toBe('fixture-token');
  expect(fetch).toHaveBeenCalledOnce();
  expect(clerk.load).toHaveBeenCalledOnce();
});

it('reintenta la configuración después de un fallo de red y devuelve sesión vacía sin clave', async () => {
  const fetch = vi.fn().mockRejectedValueOnce(new TypeError('Sin red')).mockResolvedValueOnce(Response.json({}));
  vi.stubGlobal('fetch', fetch);
  const { getClerk, getSessionToken } = await import('../../../src/lib/auth/clerk-client.js');
  await expect(getClerk()).rejects.toThrow('Sin red');
  await expect(getSessionToken()).resolves.toBeNull();
  expect(fetch).toHaveBeenCalledTimes(2);
});

it('rechaza una clave mal formada antes de insertar scripts externos', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(Response.json({ publishableKey: 'pk_test_!!' })));
  const { getClerk } = await import('../../../src/lib/auth/clerk-client.js');
  await expect(getClerk()).rejects.toThrow('no es válida');
  expect(document.querySelector('[data-clerk-publishable-key]')).toBeNull();
});
