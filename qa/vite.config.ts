import { defineConfig, mergeConfig } from 'vite';
import production from '../vite.config.ts';

// This configuration is used only by the loopback Selenium harness.
export default mergeConfig(production, defineConfig({
  plugins: [{
    name: 'sentrix-local-qa-identity',
    enforce: 'pre',
    resolveId(source) {
      if (source.endsWith('/auth/clerk-client.js')) return '\0sentrix-qa-identity';
    },
    load(id) {
      if (id !== '\0sentrix-qa-identity') return;
      return `
        export const sentriXAppearance = {};
        export async function getClerk() { return { user: { id: 'synthetic-qa' } }; }
        export async function getSessionToken() { return 'black-box-session'; }
        export async function signOutAndRedirect() { location.assign('/sign-in'); }
      `;
    }
  }]
}));
