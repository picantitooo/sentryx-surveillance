/** @param {unknown} value @param {{relative?: boolean, blank?: boolean}} [options] */
export function safeMediaUrl(value, { relative = false, blank = false } = {}) {
  if (typeof value !== 'string' || /[\s\\\u0000-\u001f\u007f]/u.test(value)) return undefined;
  if (blank && value === 'about:blank') return value;
  if (relative && value.startsWith('/') && !value.startsWith('//')) return value;
  try {
    const url = new URL(value);
    if (url.protocol === 'https:' && !url.username && !url.password) return value;
  } catch { /* Invalid URLs must not reach navigation attributes. */ }
  return undefined;
}
