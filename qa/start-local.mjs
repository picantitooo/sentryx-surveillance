import { startTestApplication } from '../tests/black-box/support/test-server.js';

const app = await startTestApplication({ browserFixtures: true });
console.log(app.baseUrl);
for await (const chunk of process.stdin) {
  if (String(chunk).includes('stop')) break;
}
await app.close();
