import assert from 'node:assert/strict';
import { test } from 'vitest';
import {
  cameraNumberFromId,
  nextAvailableCameraNumber,
} from '../../../src/domain/camera/camera.js';

test('obtiene el número desde identificadores camera y camara', () => {
  assert.equal(cameraNumberFromId('camara12'), 12);
  assert.equal(cameraNumberFromId('camera7'), 7);
});

test('selecciona el primer número disponible', () => {
  const cameras = [
    { id: 'camara1', number: 1, enabled: true },
    { id: 'camara3', number: 3, enabled: true }
  ];
  assert.equal(nextAvailableCameraNumber(cameras), 2);
});

test('permite reutilizar el número de una cámara deshabilitada', () => {
  const cameras = [
    { id: 'camara1', number: 1, enabled: true },
    { id: 'camara2', number: 2, enabled: false }
  ];
  assert.equal(nextAvailableCameraNumber(cameras), 2);
});
