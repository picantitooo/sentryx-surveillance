/** @param {unknown} email @param {unknown} name @param {unknown} role */
export function validateInvitation(email, name, role) {
  const address = typeof email === 'string' ? email.trim() : '';
  const displayName = typeof name === 'string' ? name.trim() : '';
  const controls = /[\u0000-\u001f\u007f]/u;
  if (!address || [...address].length > 254 || controls.test(address) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/u.test(address)) {
    return { field: 'email', message: 'Ingresa un correo electrónico válido.' };
  }
  if (!displayName || [...displayName].length > 120 || controls.test(displayName)) {
    return { field: 'display_name', message: 'Ingresa un nombre de hasta 120 caracteres, sin caracteres de control.' };
  }
  if (role !== 'admin' && role !== 'operator') return { field: 'role', message: 'Selecciona un rol válido.' };
  return { data: { email: address, display_name: displayName, role } };
}
