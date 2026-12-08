import { describe, expect, it, vi } from 'vitest';
import { createAlertService } from '../../../src/application/alerts/alert-service.js';
import { createCameraService, CameraNotFoundError } from '../../../src/application/cameras/camera-service.js';
import { createDetectionService } from '../../../src/application/detections/detection-service.js';

describe('casos de uso de aplicación', () => {
  it('normaliza y transmite filtros de alertas mediante su puerto HTTP', async () => {
    const inferenceClient = vi.fn().mockResolvedValue({ items: [] });
    await createAlertService({ inferenceClient }).list({ camera: ' camara1 ', status: 'active', clase: 'robo', limit: 999, offset: -2 });
    expect(inferenceClient).toHaveBeenCalledWith('/alerts?limit=500&offset=0&camera=camara1&status=active&clase=robo');
  });

  it('conserva paginación y total recibido al consultar detecciones', async () => {
    const inferenceClient = vi.fn().mockResolvedValue({ data: [{ id: 'det-1' }], headers: { 'x-total-count': '42' } });
    const result = await createDetectionService({ inferenceClient }).list({ limit: 10, offset: 20, clase: 'robo' });
    expect(inferenceClient).toHaveBeenCalledWith('/detections?limit=10&offset=20&clase=robo', { includeHeaders: true });
    expect(result).toEqual({ items: [{ id: 'det-1' }], total: 42 });
  });

  it('rechaza iniciar análisis de una cámara inexistente sin invocar infraestructura', async () => {
    const inferenceClient = vi.fn();
    const service = createCameraService({ inferenceClient, cameraRegistry: { list: vi.fn(), get: vi.fn().mockResolvedValue(null), register: vi.fn(), update: vi.fn(), remove: vi.fn() } });
    await expect(service.start('camara9')).rejects.toBeInstanceOf(CameraNotFoundError);
    expect(inferenceClient).not.toHaveBeenCalled();
  });
});
