// Prueba de humo: comprueba en segundos que el despliegue responde y que la API no entrega datos sin credencial.
// Solo hace GET. Uso: npm run test:smoke
// Otro entorno: API_URL=http://127.0.0.1:8000 PANEL_URL=http://127.0.0.1:5173 npm run test:smoke
const api = (process.env.API_URL ?? 'https://api.sentrixsurveillance.tech').replace(/\/$/, '');
const panel = (process.env.PANEL_URL ?? 'https://www.sentrixsurveillance.tech').replace(/\/$/, '');

const checks = [
  ['SM-01 API viva', `${api}/health`, 200, async (r) => (await r.json()).status === 'ok'],
  ['SM-02 Documentación Swagger', `${api}/docs`, 200],
  ['SM-03 Contrato OpenAPI', `${api}/openapi.json`, 200, async (r) => Boolean((await r.json()).paths?.['/alerts'])],
  ['SM-04 Alertas sin credencial', `${api}/alerts`, 401],
  ['SM-05 Cámaras sin credencial', `${api}/cameras`, 401],
  ['SM-06 Panel disponible', `${panel}/`, 200],
  ['SM-07 Pantalla de ingreso', `${panel}/sign-in`, 200],
  ['SM-08 Panel no expone cámaras sin sesión', `${panel}/api/camera`, 401]
];

let failed = 0;
console.log(`Prueba de humo · ${new Date().toISOString()}\nAPI:   ${api}\nPanel: ${panel}\n`);
for (const [name, url, expected, verify] of checks) {
  const started = performance.now();
  let status = 'sin respuesta';
  let ok = false;
  try {
    // 70 s: la API en Render (plan gratuito) puede tardar en despertar.
    const response = await fetch(url, { signal: AbortSignal.timeout(70_000) });
    status = response.status;
    ok = status === expected && (!verify || (await verify(response)));
  } catch (error) {
    status = error.name;
  }
  if (!ok) failed += 1;
  console.log(`${ok ? 'PASA ' : 'FALLA'} ${name} · esperado ${expected}, obtenido ${status} · ${Math.round(performance.now() - started)} ms`);
}
console.log(`\n${checks.length - failed}/${checks.length} comprobaciones pasan`);
process.exitCode = failed ? 1 : 0;
