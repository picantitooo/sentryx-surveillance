import { json } from '@sveltejs/kit';
import { queryDate, queryInteger, queryText } from '#presentation/server/query-input.js';
import { createServerServices } from '#presentation/server/server-services.js';
import { requireAuthorization } from '#presentation/server/require-authorization.js';

export async function GET({ url, request }) {
  const unauthorized = requireAuthorization(request); if (unauthorized) return unauthorized;
  const { detectionService } = createServerServices(request.headers.get('authorization'));
  const limit = queryInteger(url, 'limit', 10);
  const offset = queryInteger(url, 'offset', 0);
  const clase = queryText(url, 'clase');
  const query = queryText(url, 'q');
  const since = queryDate(url, 'since');
  const until = queryDate(url, 'until');
  if (since && until && since > until) return json({ error: 'La fecha final debe ser igual o posterior a la inicial.', field: 'until' }, { status: 400 });
  try { return json(await detectionService.list({ limit, offset, clase, query, since, until })); }
  catch (error) { return json({ items: [], total: 0, error: error instanceof Error ? error.message : String(error) }, { status: 502 }); }
}
