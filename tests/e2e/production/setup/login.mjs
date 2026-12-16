import { chromium, firefox, webkit } from '@playwright/test';
import { mkdir, writeFile } from 'node:fs/promises';
const [engine='chromium', role='operator'] = process.argv.slice(2);
if (!['admin','operator'].includes(role) || !['chromium','firefox','webkit'].includes(engine)) throw Error('Argumentos: navegador admin|operator');
const browser = await {chromium,firefox,webkit}[engine].launch({headless:false});
try {
 const context = await browser.newContext();
 const page = await context.newPage();
 const profile = page.waitForResponse(r => new URL(r.url()).pathname === '/api/auth/me' && r.ok(), {timeout:180000});
 await page.goto('https://www.sentrixsurveillance.tech/');
 console.log('Inicia sesión manualmente como '+role+' y completa Clerk.');
 const response = await profile;
 const data = await response.json();
 if (data.role !== role) throw Error('Rol incorrecto; no se guardó sesión.');
 await page.getByRole('navigation',{name:'Navegación principal'}).waitFor({timeout:20000});
 await mkdir('.sentrix-e2e-auth',{recursive:true});
 await writeFile('.sentrix-e2e-auth/.gitignore','*\n');
 await context.storageState({path:`.sentrix-e2e-auth/${engine}-${role}.json`});
 console.log('Sesión guardada localmente.');
} finally { await browser.close(); }
