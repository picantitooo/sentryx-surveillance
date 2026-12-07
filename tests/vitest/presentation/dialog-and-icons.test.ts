import { fireEvent, render, screen } from '@testing-library/svelte';
import { expect, it, vi } from 'vitest';
import Dialog from '../../../src/lib/presentation/components/alerts/AlertDetailDialog.svelte';
import NavIcon from '../../../src/lib/presentation/components/ui/NavIcon.svelte';

const props = {
  alert: { clase: 'Robo' }, formatDate: String, duration: String,
  labelClass: String, statusLabel: String, onClose: vi.fn()
};

it.each([
  [{ loading: true }, 'Consultando evidencia…', false],
  [{ clip: { status: 'recording' } }, /Grabando/, false],
  [{ clip: { status: 'partial' } }, 'Clip parcial', false],
  [{ clip: { status: 'partial', url: '/evidence.mp4' } }, 'Clip parcial', true],
  [{ clip: { status: 'ready' }, error: '503' }, /No se pudo consultar el clip: 503/, false],
  [{ clip: { status: 'ready', url: '/evidence.mp4' } }, 'EVIDENCIA DEL EVENTO', true],
] as const)('representa la disponibilidad de evidencia %j', (state, message, hasVideo) => {
  const { container } = render(Dialog, { props: { ...props, ...state } });
  expect(screen.getByText(message)).toBeVisible();
  if (hasVideo) expect(container.querySelector('video')).toHaveAttribute('src', '/evidence.mp4');
  else expect(container.querySelector('video')).toBeNull();
});

it('muestra metadatos de interrupción y conserva el foco dentro del diálogo', async () => {
  const onClose = vi.fn();
  const { container } = render(Dialog, { props: {
    ...props, onClose, clip: { url: '/evidence.mp4' },
    alert: { id: 'evt-1', clase: 'Robo', session_id: 's-1', status: 'interrupted',
      threshold: 0.85, confianza: 0.92, interruption_reason: 'Se perdió señal' }
  } });
  const close = screen.getByRole('button', { name: /Cerrar detalle/ });
  const dialog = screen.getByRole('dialog', { name: 'Robo' });
  const video = container.querySelector('video')!;
  // JSDOM no crea controles nativos de video ni los hace enfocables.
  video.tabIndex = 0;
  expect(close).toHaveFocus();
  expect(screen.getByText('Se perdió señal')).toBeVisible();
  expect(screen.getByText('Anomalía VadCLIP')).toBeVisible();
  expect(screen.getByText('92.0%')).toBeVisible();
  await fireEvent.keyDown(close, { key: 'Tab', shiftKey: true });
  expect(video).toHaveFocus();
  await fireEvent.keyDown(video, { key: 'Tab' });
  expect(close).toHaveFocus();
  await fireEvent.click(dialog);
  expect(onClose).not.toHaveBeenCalled();
  await fireEvent.keyDown(close, { key: 'Escape' });
  await fireEvent.click(dialog.parentElement!);
  await fireEvent.click(close);
  expect(onClose).toHaveBeenCalledTimes(3);
});

it('mantiene distinguibles las seis secciones y oculta sus iconos decorativos a lectores de pantalla', async () => {
  const { container, rerender } = render(NavIcon);
  const svg = container.querySelector('svg')!;
  expect(svg).toHaveAttribute('aria-hidden', 'true');
  expect(svg.querySelectorAll('rect')).toHaveLength(4);
  const drawings = new Set([svg.innerHTML]);
  for (const kind of ['monitor', 'camera', 'detections', 'alerts', 'logs'] as const) {
    await rerender({ kind });
    drawings.add(svg.innerHTML);
    if (kind === 'camera') expect(svg.querySelector('circle')).not.toBeNull();
  }
  expect(drawings.size).toBe(6);
});
