import { json } from '@sveltejs/kit';
import { queryInteger, queryText } from '#presentation/server/query-input.js';
import { createServerServices } from '#presentation/server/server-services.js';
import { requireAuthorization } from '#presentation/server/require-authorization.js';

export async function GET({ url, request }) {
  const unauthorized = requireAuthorization(request); if (unauthorized) return unauthorized;
  const { alertService } = createServerServices(request.headers.get('authorization'));
  const camera = queryText(url, 'camera', 64);
  const status = queryText(url, 'status', 32);
  const clase = queryText(url, 'clase');
  if (status && !['active', 'closed', 'interrupted'].includes(status)) {
    return json({ error: 'Selecciona un estado válido.', field: 'status' }, { status: 400 });
  }
  const limit = queryInteger(url, 'limit', 100);
  const offset = queryInteger(url, 'offset', 0);
  try {
    return json(await alertService.list({ camera, status, clase, limit, offset }));
  } catch (error) {
    return json({ items: [], total: 0, limit, offset, error: error instanceof Error ? error.message : String(error) }, { status: 502 });
  }
}
