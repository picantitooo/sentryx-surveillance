import { readFile, writeFile } from 'node:fs/promises';

const root = 'reports/vitest-coverage';
const read = async (name) => JSON.parse(await readFile(`${root}/${name}`, 'utf8'));
const summary = await read('coverage-summary.json');
const detail = await read('coverage-final.json');
const fields = ['statements', 'branches', 'functions', 'lines'];
const layers = {};
const comparable = Object.fromEntries(fields.map((field) => [field, { covered: 0, total: 0 }]));
const relative = (path) => path.replaceAll('\\', '/').split('/src/').at(-1);
for (const [path, counts] of Object.entries(summary)) {
  if (path === 'total') continue;
  const key = relative(path).split('/')[0];
  const layer = ['domain', 'application', 'infrastructure'].includes(key) ? key : 'presentation';
  const entry = layers[layer] ??= {};
  for (const field of fields) {
    const count = entry[field] ??= { covered: 0, total: 0 };
    count.covered += counts[field].covered;
    count.total += counts[field].total;
    if (/^(domain|application|lib\/presentation)\//.test(relative(path))) {
      comparable[field].covered += counts[field].covered;
      comparable[field].total += counts[field].total;
    }
  }
}
const pending = Object.entries(detail).map(([path, file]) => ({
  path: relative(path),
  functions: Object.entries(file.f).filter(([, hits]) => !hits).map(([id]) => file.fnMap[id]),
  branches: Object.entries(file.b).flatMap(([id, hits]) =>
    hits.flatMap((count, index) => count ? [] : [{ type: file.branchMap[id].type, location: file.branchMap[id].locations[index] }]))
}));
const baseline = [29.54, 25.70, 24.74, 37.03];
const heading = '| Alcance | Sentencias | Ramas | Funciones | Líneas |';
const matrix = Object.entries(layers).map(([layer, counts]) =>
  `| ${layer} | ${fields.map((field) => {
    const { covered, total } = counts[field];
    return total ? `${(covered / total * 100).toFixed(2)}% (${covered}/${total})` : 'N/A';
  }).join(' | ')} |`);
await writeFile(`${root}/architecture.md`, [
  '# Cobertura de SentriX por capa', '', heading, '|---|---:|---:|---:|---:|',
  `| Base histórica, alcance anterior | ${baseline.map((x) => x + '%').join(' | ')} |`,
  `| Actual, alcance histórico | ${fields.map((field) => (comparable[field].covered / comparable[field].total * 100).toFixed(2) + '%').join(' | ')} |`,
  `| Global actual | ${fields.map((field) => summary.total[field].pct + '%').join(' | ')} |`, ...matrix,
  '| Global anterior, 77 pruebas y mismo alcance | 20.53% | 25.22% | 21.86% | 21.77% |',
  '| Global anterior, 123 pruebas y mismo alcance | 58.58% | 48.36% | 50.76% | 68.51% |',
  '| Global anterior, 140 pruebas y mismo alcance | 81.14% | 65.92% | 73.38% | 86.62% |',
  '| Global anterior, 164 pruebas y mismo alcance | 93.17% | 75.81% | 90.68% | 93.88% |',
  '', 'La base histórica no incluía toda la infraestructura, las rutas ni la inicialización. Los porcentajes globales tienen denominadores distintos.',
  '', 'Las rutas, la composición del servidor, Clerk y la configuración del framework se agrupan en presentación. Los archivos declarativos .d.ts y las historias de Storybook quedan fuera por no ser código productivo ejecutable. HTML y CSS quedan fuera de la instrumentación JavaScript de V8.',
  '', '## Funciones y ramas pendientes', '',
  ...pending.filter((item) => item.functions.length || item.branches.length).map((item) =>
    `- ${item.path} · Funciones: ${item.functions.map((fn) => `${fn.name}:${fn.loc.start.line}`).join(', ') || 'ninguna'} · Ramas: ${item.branches.map((branch) => `${branch.type}:${branch.location.start.line}`).join(', ') || 'ninguna'}`)
].join('\n') + '\n');
