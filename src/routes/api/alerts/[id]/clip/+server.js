import { json } from '@sveltejs/kit';
import { requireResourceId } from '#presentation/server/query-input.js';
import { createServerServices } from '#presentation/server/server-services.js';
import { requireAuthorization } from '#presentation/server/require-authorization.js';

export async function GET({ params, request }) {
  const unauthorized = requireAuthorization(request); if (unauthorized) return unauthorized;
  const { alertService } = createServerServices(request.headers.get('authorization'));
  const id = requireResourceId(params.id);
  try {
    return json(await alertService.getClip(id));
  } catch (error) {
    return json({ status: 'missing', url: null, duration_seconds: null, error: error instanceof Error ? error.message : String(error) }, { status: 502 });
  }
}
