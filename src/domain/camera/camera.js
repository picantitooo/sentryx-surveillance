/** @param {unknown} value */
export function normalizePlaybackUrl(value) {
  return typeof value === 'string' ? value.trim().replace(/\/+$/, '') : '';
}

/** @param {unknown} value */
export function streamPathFromPlaybackUrl(value) {
  try {
    if (typeof value !== 'string' || value.length > 2048 || /[\u0000-\u001f\u007f]/u.test(value)) return '';
    const parsed = new URL(value);
    if (parsed.protocol !== 'https:' || parsed.username || parsed.password) return '';
    return parsed.pathname.split('/').filter(Boolean).at(-1)?.toLowerCase() ?? '';
  } catch {
    return '';
  }
}

/** @param {unknown} value */
export function cameraNumberFromId(value) {
  const number = Number(String(value ?? '').match(/(?:camara|camera)(\d+)$/i)?.[1]);
  return Number.isInteger(number) ? number : 0;
}

/**
 * @param {Array<{ id: string, number?: number, enabled?: boolean }>} cameras
 */
export function nextAvailableCameraNumber(cameras) {
  const activeNumbers = new Set(cameras.filter((item) => item.enabled !== false).map((item) => {
    const savedNumber = Number(item.number);
    return Number.isInteger(savedNumber) && savedNumber > 0 ? savedNumber : cameraNumberFromId(item.id);
  }).filter((value) => Number.isInteger(value) && value > 0));

  let number = 1;
  while (activeNumbers.has(number)) number += 1;
  return number;
}
