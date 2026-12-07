import { json } from '@sveltejs/kit';
import { requireResourceId } from '#presentation/server/query-input.js';
import { readJsonObject } from '#presentation/server/read-json.js';
import { callInference } from '#infrastructure/inference/fastapi-client.js';

/** @param {unknown} error */
function errorStatus(error) { const match = /^FastAPI\s+(\d{3}):/i.exec(error instanceof Error ? error.message : ''); return match ? Number(match[1]) : 502; }
export async function PATCH({ request, params }) {
  const authorization = request.headers.get('authorization');
  if (!authorization) return json({ error: 'Inicia sesión para continuar.' }, { status: 401 });
  const body = await readJsonObject(request);
  if (typeof body?.is_active !== 'boolean') return json({ error: 'is_active debe ser booleano.' }, { status: 422 });
  const id = requireResourceId(params.id);
  try { return json(await callInference(`/users/${encodeURIComponent(id)}/status`, { method: 'PATCH', body: { is_active: body.is_active }, authorization })); }
  catch (error) { return json({ error: (error instanceof Error ? error.message : String(error)).replace(/^FastAPI\s+\d{3}:\s*/i, '') }, { status: errorStatus(error) }); }
}
