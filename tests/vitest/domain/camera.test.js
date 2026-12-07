import { describe, expect, it } from 'vitest';
import { cameraNumberFromId, nextAvailableCameraNumber, normalizePlaybackUrl, streamPathFromPlaybackUrl } from '../../../src/domain/camera/camera.js';

describe('reglas del dominio de cámara', () => {
  it.each([
    [' https://media.example/camera01/// ', 'https://media.example/camera01'],
    ['', ''],
    [null, '']
  ])('normaliza una URL de reproducción válida (%s)', (input, expected) => {
    expect(normalizePlaybackUrl(input)).toBe(expected);
  });

  it.each([
    ['https://media.example/live/CAMERA_01/', 'camera_01'],
    ['http://media.example/camera01', ''],
    ['rtsp://media.example/camera01', ''],
    ['no-es-url', '']
  ])('clasifica protocolos para stream path (%s)', (input, expected) => {
    expect(streamPathFromPlaybackUrl(input)).toBe(expected);
  });

  it.each([
    ['camara1', 1], ['camera12', 12], ['camara0', 0], ['entrada', 0], ['', 0]
  ])('extrae solamente identificadores permitidos (%s)', (id, expected) => {
    expect(cameraNumberFromId(id)).toBe(expected);
  });

  it('asigna el primer número ausente entre cámaras activas', () => {
    expect(nextAvailableCameraNumber([
      { id: 'camara1', enabled: true },
      { id: 'camara2', enabled: false },
      { id: 'camera3', enabled: true }
    ])).toBe(2);
  });
});
