import type { APIRoute } from 'astro';
import { HOME_URL, getMeta, getSeo, wordUrl } from '../lib/dictionary';

export const GET: APIRoute = () => {
  const meta = getMeta();
  const seo = getSeo();
  const lastmod = meta.revision
    ? meta.revision.split('.').slice(0, 3).join('-')
    : new Date().toISOString().slice(0, 10);
  const urls = [
    `<url><loc>${HOME_URL}</loc><lastmod>${lastmod}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>`,
    ...seo.sequences.map(
      (seq) =>
        `<url><loc>${wordUrl(seq)}</loc><lastmod>${lastmod}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>`,
    ),
  ];
  const body = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`;
  return new Response(body, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
