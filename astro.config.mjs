import { defineConfig } from 'astro/config';

// The deploy workflow sets these from the repository's GitHub Pages address.
export default defineConfig({
  site: process.env.SITE || 'https://shajedulkarim.github.io',
  base: process.env.BASE || '/editor-umaima',
});
