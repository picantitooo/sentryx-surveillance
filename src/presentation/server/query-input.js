import { error } from '@sveltejs/kit';

/** @param {URL} url @param {string} field @param {number} [max] */
export function queryText(url, field, max = 100) {
  const values = url.searchParams.getAll(field);
  const value = values[0]?.trim();
  if (values.length > 1 || (value && (value.length > max || /[\u0000-\u001f\u007f]/u.test(value)))) {
    error(400, `El parámetro «${field}» no es válido.`);
  }
  return value || undefined;
}

/** @param {URL} url @param {string} field @param {number} fallback */
export function queryInteger(url, field, fallback) {
  const value = queryText(url, field, 16);
  if (!value) return fallback;
  if (!/^-?\d+$/u.test(value) || !Number.isSafeInteger(Number(value))) {
    error(400, `El parámetro «${field}» debe ser un número entero válido.`);
  }
  return Number(value);
}

/** @param {URL} url @param {string} field */
export function queryDate(url, field) {
  const value = queryText(url, field, 10);
  if (!value) return undefined;
  const date = new Date(value);
  if (!/^\d{4}-\d{2}-\d{2}$/u.test(value) || !Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== value) {
    error(400, `El parámetro «${field}» debe contener una fecha válida (AAAA-MM-DD).`);
  }
  return value;
}

/** @param {unknown} value @param {string} [field] @param {number} [max] */
export function requireResourceId(value, field = 'id', max = 128) {
  if (typeof value !== 'string' || !value.trim() || value.length > max ||
      value === '.' || value === '..' || /[\u0000-\u001f\u007f\\]/u.test(value)) {
    error(400, `El parámetro «${field}» no es válido.`);
  }
  return value;
}
