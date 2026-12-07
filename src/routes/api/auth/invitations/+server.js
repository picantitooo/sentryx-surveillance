import { json } from '@sveltejs/kit';
import { readJsonObject } from '#presentation/server/read-json.js';
import { validateInvitation } from '#domain/users/invitation.js';
import { callInference } from '#infrastructure/inference/fastapi-client.js';

/** @param {unknown} error */
function errorStatus(error) { const match = /^FastAPI\s+(\d{3}):/i.exec(error instanceof Error ? error.message : ''); return match ? Number(match[1]) : 502; }
/** @param {unknown} error */
function errorMessage(error) { return (error instanceof Error ? error.message : String(error)).replace(/^FastAPI\s+\d{3}:\s*/i, '') || 'No se pudo enviar la invitación.'; }

export async function POST({ request }) {
  const authorization = request.headers.get('authorization');
  if (!authorization) return json({ error: 'Inicia sesión para continuar.' }, { status: 401 });
  const body = (await readJsonObject(request));
  const checked = validateInvitation(body?.email, body?.display_name, body?.role);
  if (!checked.data) return json({ error: checked.message, field: checked.field }, { status: 422 });
  try {
    return json(await callInference('/auth/invitations', { method: 'POST', body: checked.data, authorization }), { status: 201 });
  } catch (error) {
    return json({ error: errorMessage(error), field: error instanceof Error && 'field' in error ? error.field : undefined }, { status: errorStatus(error) });
  }
}
