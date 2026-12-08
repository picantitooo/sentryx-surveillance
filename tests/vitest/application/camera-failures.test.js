import { expect, it, vi } from 'vitest';
import { createCameraService } from '../../../src/application/cameras/camera-service.js';

const input = { name: 'Patio', streamPath: 'patio', normalizedUrl: 'https://example.test/patio' };
const current = { id: 'camara1', active: true };

it('espera los dos ciclos del worker con el temporizador predeterminado antes de reactivar', async () => {
  vi.useFakeTimers();
  try {
    const inferenceClient = vi.fn().mockResolvedValue({ status: 'running' });
    const cameraRegistry = {
      list: vi.fn(), get: vi.fn().mockResolvedValue(current), register: vi.fn(),
      update: vi.fn().mockResolvedValue(current), remove: vi.fn()
    };
    const service = createCameraService({ inferenceClient, cameraRegistry });
    const updating = service.update(current.id, input);
    await vi.advanceTimersByTimeAsync(4999);
    expect(cameraRegistry.update).toHaveBeenCalledOnce();
    expect(inferenceClient.mock.calls).toEqual([['/sources/camara1', { method: 'DELETE' }]]);
    await vi.advanceTimersByTimeAsync(1);
    await expect(updating).resolves.toMatchObject({ inference: { available: true } });
    expect(inferenceClient).toHaveBeenLastCalledWith('/sources/start', { method: 'POST', body: { source_id: 'camara1' } });
  } finally {
    vi.useRealTimers();
  }
});
const create = () => {
  const cameraRegistry = {
    list: vi.fn().mockResolvedValue([current]), get: vi.fn().mockResolvedValue(current),
    register: vi.fn(), update: vi.fn().mockResolvedValue(current), remove: vi.fn()
  };
  const inferenceClient = vi.fn().mockResolvedValue({});
  const wait = vi.fn().mockResolvedValue(undefined);
  return { cameraRegistry, inferenceClient, wait, service: createCameraService({ cameraRegistry, inferenceClient, wait }) };
};

it('propaga un fallo de registro que no es conflicto y no inicia inferencia', async () => {
  const { service, cameraRegistry, inferenceClient } = create();
  cameraRegistry.register.mockRejectedValue(new Error('503'));
  await expect(service.register(input)).rejects.toThrow('503');
  expect(cameraRegistry.list).toHaveBeenCalledOnce();
  expect(inferenceClient).not.toHaveBeenCalled();
});

it.each([true, false])('retiene el error original al restaurar la fuente activa (%s)', async (canRestore) => {
  const { service, cameraRegistry, inferenceClient, wait } = create();
  const failure = new Error('No se guardó');
  cameraRegistry.update.mockRejectedValue(failure);
  inferenceClient.mockResolvedValueOnce({});
  if (!canRestore) inferenceClient.mockRejectedValueOnce(new Error('Sin conexión'));
  await expect(service.update(current.id, input)).rejects.toBe(failure);
  expect(inferenceClient.mock.calls).toEqual([
    ['/sources/camara1', { method: 'DELETE' }],
    ['/sources/start', { method: 'POST', body: { source_id: 'camara1' } }]
  ]);
  expect(wait).not.toHaveBeenCalled();
});

it('conserva una edición persistida si falla el reinicio posterior', async () => {
  const { service, inferenceClient, wait } = create();
  inferenceClient.mockResolvedValueOnce({}).mockRejectedValueOnce(new Error('Sin worker'));
  await expect(service.update(current.id, input)).resolves.toEqual({
    camera: current, inference: { available: false, error: 'Sin worker' }
  });
  expect(wait).toHaveBeenCalledWith(5000);
});

it('protege el inventario si no se pudo detener la cámara', async () => {
  const { service, cameraRegistry, inferenceClient } = create();
  inferenceClient.mockRejectedValueOnce(new Error('Sin conexión'));
  await expect(service.remove(current.id)).resolves.toMatchObject({ removed: false, inferenceStopped: false });
  expect(cameraRegistry.remove).not.toHaveBeenCalled();
  await expect(service.remove(current.id)).resolves.toMatchObject({ removed: true, inferenceStopped: true });
  expect(cameraRegistry.remove).toHaveBeenCalledWith(current.id);
});
