import { describe, expect, it } from 'vitest';
import { MAX_FRAME_AGE_SECONDS, hasVideoSignal, sourceStatusLabel } from '../../../src/lib/presentation/monitoring/source-status.js';

describe('estado de una fuente en presentación', () => {
  it('identifica una fuente en análisis con frames recientes', () => {
    expect(sourceStatusLabel({ status: 'running', last_frame_age_seconds: 1 })).toBe('En análisis');
  });

  it('no presenta señal cuando el estado está vencido', () => {
    expect(hasVideoSignal({ status: 'running', status_age_seconds: MAX_FRAME_AGE_SECONDS + 1 })).toBe(false);
    expect(sourceStatusLabel({ status: 'running', status_age_seconds: MAX_FRAME_AGE_SECONDS + 1 })).toBe('Sin datos recientes');
  });

});
