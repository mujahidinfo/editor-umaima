import { defineConfig } from 'astro/config';

// Vercel provides the production domain at build time, custom domains included.
// It is used for the canonical link and the share image.
const domain = process.env.VERCEL_PROJECT_PRODUCTION_URL;

export default defineConfig({
  site: domain ? `https://${domain}` : 'http://localhost:4321',
});
