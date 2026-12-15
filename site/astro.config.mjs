import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  site: 'https://wilsonnet.github.io',
  base: '/supaidex/',
  trailingSlash: 'ignore',
  output: 'static',
  vite: {
    plugins: [tailwindcss()],
  },
});
