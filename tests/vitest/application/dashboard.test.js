import { expect, it, vi } from 'vitest';
import { createMonitoringService } from '../../../src/application/monitoring/monitoring-service.js';

it.each([
  [[{}], [{ id: 'camara1' }, {}], true],
  [{}, { items: [{ source_id: 'camara1' }] }, false],
  [undefined, { sources: { camara1: { status: 'running' } } }, false]
])('compone el panel con la forma de workers y fuentes recibida', async (workers, sources, available) => {
  const inferenceClient = vi.fn(async (path) => {
    if (path === '/health') return { status: 'ok', rtsp: { workers } };
    if (path === '/sources') return sources;
    if (path === '/alerts?status=active&limit=100&offset=0') return {};
    throw new Error(path);
  });
  const service = createMonitoringService({ inferenceClient, cameraRegistry: { list: async () => [], get: async () => null } });
  expect(await service.getDashboardSnapshot()).toMatchObject({ available, alerts: [], sources: { camara1: {} } });
  expect(inferenceClient).toHaveBeenCalledTimes(3);
});

it('diferencia una caída de salud de un fallo parcial durante el sondeo', async () => {
  const inferenceClient = vi.fn().mockRejectedValueOnce(new Error('Sin salud'))
    .mockResolvedValueOnce({ status: 'ok' }).mockRejectedValueOnce(new Error('Sin alertas'));
  const service = createMonitoringService({ inferenceClient, cameraRegistry: { list: async () => [], get: async () => null } });
  await expect(service.getDashboardSnapshot()).rejects.toThrow('Sin salud');
  await expect(service.getDashboardSnapshot()).resolves.toMatchObject({ sources: {}, alerts: [], error: 'Sin alertas' });
});
