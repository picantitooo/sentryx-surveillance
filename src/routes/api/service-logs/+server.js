import { json } from '@sveltejs/kit';
import { queryInteger, queryText } from '#presentation/server/query-input.js';
import { createServerServices } from '#presentation/server/server-services.js';
import { requireAuthorization } from '#presentation/server/require-authorization.js';

export async function GET({ url, request }) {
  const unauthorized = requireAuthorization(request); if (unauthorized) return unauthorized;
  const { serviceLogService } = createServerServices(request.headers.get('authorization'));
  const camera = queryText(url, 'camera', 64);
  const level = queryText(url, 'level', 16);
  const eventType = queryText(url, 'event_type', 64);
  if (level && !['INFO', 'WARNING', 'ERROR'].includes(level)) {
    return json({ error: 'Selecciona un nivel de registro válido.', field: 'level' }, { status: 400 });
  }
  const limit = Math.min(Math.max(queryInteger(url, 'limit', 100), 1), 500);

  try {
    return json(await serviceLogService.list({ camera, level, eventType, limit }));
  } catch (error) {
    return json({ logs: [], total: 0, error: error instanceof Error ? error.message : String(error) }, { status: 502 });
  }
}
