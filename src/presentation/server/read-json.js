import { error } from '@sveltejs/kit';

const MAX_BYTES = 16 * 1024;

/** @param {Request} request */
export async function readJsonObject(request) {
  if (Number(request.headers.get('content-length')) > MAX_BYTES) error(413, 'La solicitud supera el tamaño permitido.');
  if (!request.body) return null;
  const reader = request.body.getReader();
  const decoder = new TextDecoder('utf-8', { fatal: true });
  let bytes = 0;
  let text = '';
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      bytes += value.byteLength;
      if (bytes > MAX_BYTES) {
        void reader.cancel().catch(() => {});
        error(413, 'La solicitud supera el tamaño permitido.');
      }
      try { text += decoder.decode(value, { stream: true }); }
      catch { return null; }
    }
    try {
      const value = JSON.parse(text + decoder.decode());
      return value && typeof value === 'object' && !Array.isArray(value) ? value : null;
    } catch { return null; }
  } finally { reader.releaseLock(); }
}
