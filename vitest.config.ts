import { mergeConfig } from 'vite';
import { defineConfig } from 'vitest/config';
import viteConfig from './vite.config.ts';

export default mergeConfig(viteConfig, defineConfig({
  resolve: {
    // Los componentes Svelte deben montarse en JSDOM, no resolver la entrada SSR.
    conditions: ['browser']
  },
  test: {
    include: ['tests/{unit,vitest}/**/*.test.{js,ts}'],
    reporters: ['default', 'junit', 'json'],
    outputFile: { junit: 'reports/vitest/junit.xml', json: 'reports/vitest/execution.json' },
    environment: 'jsdom',
    setupFiles: ['./tests/vitest/setup.ts'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'json-summary', 'html'],
      reportsDirectory: 'reports/vitest-coverage',
      include: ['src/**/*.{js,ts,svelte}'],
      exclude: ['src/**/*.stories.*', 'src/**/*.d.ts'],
      thresholds: { statements: 80, branches: 80, functions: 80, lines: 80 }
    }
  }
}));
