import { defineConfig, devices } from '@playwright/test';
const baseURL = 'https://www.sentrixsurveillance.tech';
export default defineConfig({
 testDir: './tests/e2e/production/specs', workers: 1, retries: 0,
 timeout: 60000, expect: { timeout: 20000 },
 outputDir: 'test-results-production',
 reporter: [['list'], ['html',{outputFolder:'playwright-report-production',open:'never'}], ['json',{outputFile:'test-results-production-summary.json'}]],
 use: {baseURL, headless:false, actionTimeout:20000, navigationTimeout:20000, video:'on', screenshot:'on', trace:'on'},
 projects: ['chromium','firefox','webkit'].flatMap(browserName => ['admin','operator'].map(role => ({
 name: `${browserName}-${role}`, metadata:{role}, use:{...devices[{'chromium':'Desktop Chrome','firefox':'Desktop Firefox','webkit':'Desktop Safari'}[browserName]],browserName,storageState:`.sentrix-e2e-auth/${browserName}-${role}.json`}
 })))
});
