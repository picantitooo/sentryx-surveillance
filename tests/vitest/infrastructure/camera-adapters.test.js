// @vitest-environment node
import { mkdtemp, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, expect, it, vi } from 'vitest';
import { getRegisteredCamera, getRegisteredCameras, registerCamera, updateRegisteredCamera, removeRegisteredCamera } from '../../../src/infrastructure/cameras/fastapi-camera-registry.js';

afterEach(() => vi.unstubAllEnvs());

it('normaliza el inventario remoto y aplica la política de cámaras deshabilitadas', async () => {
  vi.stubEnv('CAMERA_PLAYBACK_BASE_URL', 'https://media.example/');
  const inferenceClient = vi.fn().mockResolvedValue({ items: [
    { source_id: 'camara2', stream_path: 'hall a', nombre: 'Hall' },
    { id: 'camara3', enabled: false }, { name: 'Sin identificador' }
  ] });
  expect(await getRegisteredCameras({ inferenceClient })).toEqual([
    expect.objectContaining({ id: 'camara2', number: 2, name: 'Hall', url: 'https://media.example/hall%20a/' })
  ]);
  expect(await getRegisteredCameras({ inferenceClient, includeDisabled: true })).toHaveLength(2);
  expect(await getRegisteredCamera(' camara3 ', { inferenceClient })).toBeNull();
  expect(await getRegisteredCamera('', { inferenceClient })).toBeNull();
  expect(inferenceClient).toHaveBeenCalledTimes(3);
});

it('adapta altas, cambios y bajas al contrato FastAPI y propaga fallos', async () => {
  const camera = { id: 'camara/a', name: 'Entrada', streamPath: 'door' };
  const body = { source_id: camera.id, name: camera.name, stream_path: camera.streamPath };
  const inferenceClient = vi.fn().mockResolvedValueOnce({ camera: body })
    .mockResolvedValueOnce({ ...body, active: true }).mockResolvedValueOnce({ removed: true })
    .mockRejectedValueOnce(new Error('Servicio no disponible'));
  expect(await registerCamera(camera, { inferenceClient })).toMatchObject({ id: camera.id, streamPath: 'door' });
  expect(await updateRegisteredCamera(camera, { inferenceClient })).toMatchObject({ active: true });
  expect(await removeRegisteredCamera(camera.id, { inferenceClient })).toEqual({ removed: true });
  await expect(getRegisteredCameras({ inferenceClient })).rejects.toThrow('Servicio no disponible');
  expect(inferenceClient.mock.calls).toEqual([
    ['/cameras', { method: 'POST', body }],
    ['/cameras/camara%2Fa', { method: 'PUT', body }],
    ['/cameras/camara%2Fa', { method: 'DELETE' }],
    ['/cameras']
  ]);
});

it('migra el inventario legado, persiste cambios y conserva el error de un archivo corrupto', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'sentrix-vitest-'));
  vi.stubEnv('CAMERA_DATA_DIR', directory);
  vi.resetModules();
  try {
    const store = await import('../../../src/infrastructure/persistence/json-camera-store.js');
    expect(await store.getCamera()).toBeNull();
    const legacy = { id: 'camara1', name: 'Entrada' };
    await writeFile(join(directory, 'camera.json'), JSON.stringify(legacy));
    expect(await store.getCamera()).toEqual(legacy);
    await store.putCamera({ ...legacy, name: 'Patio' });
    await store.putCamera({ id: 'camara2', name: 'Puerta' });
    await store.removeCamera('camara1');
    expect(await store.getCamera('camara1')).toBeNull();
    expect(await store.getCamera()).toMatchObject({ id: 'camara2' });
    await writeFile(join(directory, 'cameras.json'), '{invalid');
    await expect(store.getCameras()).rejects.toThrow(SyntaxError);
  } finally {
    // mkdtemp devuelve el directorio creado exclusivamente para este caso.
    await rm(directory, { recursive: true, force: true });
  }
});
