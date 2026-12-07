/** @param {unknown} value @returns {value is Record<string, unknown>} */
const record = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
/** @param {unknown} value @param {(item: unknown) => boolean} item */
const list = (value, item = record) => value == null || (Array.isArray(value) && value.every(item));
/** @param {unknown} value */
const camera = (value) => record(value) && typeof value.id === 'string' && value.id.trim() !== ''
  && typeof value.name === 'string' && typeof value.url === 'string';
/** @param {unknown} value */
const optionalRecord = (value) => value == null || record(value);
/** @param {unknown} role */
const knownRole = (role) => role === 'admin' || role === 'operator';

/** @param {unknown} value @param {string} path @param {string} [method] */
export function validateApiResponse(value, path, method = 'GET') {
  const route = path.split('?')[0];
  let valid = false;
  if (record(value)) {
    valid = true;
    switch (route) {
      case '/api/auth/me': valid = knownRole(value.role); break;
      case '/api/users': valid = list(value.items, (item) => record(item) &&
        typeof item.id === 'string' && typeof item.email === 'string' &&
        knownRole(item.role) && typeof item.is_active === 'boolean'); break;
      case '/api/camera': valid = method === 'GET' ? list(value.cameras, camera)
        : method === 'DELETE' ? typeof value.removed === 'boolean'
          : camera(value.camera) && optionalRecord(value.inference); break;
      case '/api/monitoring': valid = typeof value.available === 'boolean' && optionalRecord(value.sources)
        && Object.values(value.sources ?? {}).every(optionalRecord) && list(value.alerts); break;
      case '/api/alerts':
      case '/api/detections': valid = list(value.items); break;
      case '/api/service-logs': valid = list(value.logs); break;
      case '/api/detections/summary': valid = list(value.by_hour) && optionalRecord(value.by_class); break;
      default:
        if (route.endsWith('/clip')) valid = (value.url == null || typeof value.url === 'string')
          && (value.status == null || (typeof value.status === 'string' && ['recording', 'ready', 'partial', 'missing'].includes(value.status)));
    }
  }
  if (!valid) throw new Error('El servicio devolvió una respuesta inesperada. Intenta nuevamente.');
}
