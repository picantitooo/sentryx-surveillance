import { fireEvent, render, screen } from '@testing-library/svelte';
import { describe, expect, it, vi } from 'vitest';
import AlertsView from '../../../src/lib/presentation/components/alerts/AlertsView.svelte';

const defaults = {
  alerts: [], cameras: [{ id: 'camara1', number: 1 }], loading: false, error: '',
  onRefresh: vi.fn(), onDetail: vi.fn(), onPageChange: vi.fn(), onFilterChange: vi.fn(),
  page: 1, pageCount: 1, total: 0,
  formatDate: () => '17/11/2026 10:00', duration: () => '—', confidence: () => '90%',
  labelClass: (value: unknown) => String(value ?? 'Sin clasificación'),
  statusLabel: (value: unknown) => String(value ?? 'Registrado')
};

describe('AlertsView', () => {
  it('muestra interrupciones y delega detalle, filtros y paginación', async () => {
    const alert = { id: 'a1', status: 'interrupted', clase: 'Robo', threshold: 0.85, interruption_reason: 'Sin señal' };
    const onDetail = vi.fn(), onFilterChange = vi.fn(), onPageChange = vi.fn(), onRefresh = vi.fn();
    render(AlertsView, { props: { ...defaults, alerts: [alert, { clase: 'Pelea', status: 'active' }],
      page: 2, pageCount: 3, total: 14, onDetail, onFilterChange, onPageChange, onRefresh } });
    expect(screen.getByText(/Sin señal/)).toBeVisible();
    expect(screen.getByText(/Mostrando 2 de 14/)).toBeVisible();
    await fireEvent.click(screen.getAllByRole('button', { name: /Ver detalle/ })[0]);
    await fireEvent.click(screen.getByRole('button', { name: /Anterior/ }));
    await fireEvent.click(screen.getByRole('button', { name: /Siguiente/ }));
    await fireEvent.click(screen.getByRole('button', { name: 'Actualizar eventos' }));
    await fireEvent.change(screen.getByLabelText('Cámara'), { target: { value: 'camara1' } });
    await fireEvent.input(screen.getByLabelText('Clase'), { target: { value: 'Robo' } });
    expect(onDetail).toHaveBeenCalledWith(alert);
    expect(onPageChange.mock.calls).toEqual([[1], [3]]);
    expect(onRefresh).toHaveBeenCalledOnce();
    expect(onFilterChange.mock.calls).toEqual([[{ camera: 'camara1' }], [{ clase: 'Robo' }]]);
  });

  it('deshabilita actualizar mientras la consulta está en curso', () => {
    render(AlertsView, { props: { ...defaults, loading: true } });
    expect(screen.getByRole('button', { name: 'Actualizar eventos' })).toBeDisabled();
    expect(screen.getByText('Consultando eventos…')).toBeVisible();
  });
  it('muestra un estado vacío distinguible de un error de consulta', () => {
    render(AlertsView, { props: defaults });
    expect(screen.getByRole('heading', { name: 'No hay eventos para estos filtros' })).toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('notifica el filtro seleccionado al contenedor, sin filtrar solo la página actual', async () => {
    const onFilterChange = vi.fn();
    render(AlertsView, { props: { ...defaults, onFilterChange } });
    await fireEvent.change(screen.getByLabelText('Estado'), { target: { value: 'interrupted' } });
    expect(onFilterChange).toHaveBeenCalledWith({ status: 'interrupted' });
  });

  it('presenta el mensaje de error suministrado por la ruta', () => {
    render(AlertsView, { props: { ...defaults, error: 'FastAPI no respondió.' } });
    expect(screen.getByRole('alert')).toHaveTextContent('FastAPI no respondió.');
  });
});
