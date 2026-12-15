import fs from 'node:fs';
import path from 'node:path';

export interface MetaData {
  title: string;
  revision: string;
  description: string;
  attribution: string;
  source: { title: string; revision: string; url: string };
  counts: {
    sequences: number;
    rows: number;
    realRows: number;
    redirectRows: number;
    senses: number;
    definitions: number;
  };
  entryBucket: number;
  entryBuckets: number[];
  pool: number[];
  rowCounts: Record<string, number>;
  rowOrder: string[];
  word: { chunks: number; entries: number; top: string[] };
  defs: { buckets: number };
}

export type BrowseRecord = [
  seq: number,
  term: string,
  reading: string,
  score: number,
  flags: string,
  rules: string,
  pos: string,
  short: string,
  redir: number,
];

export interface BrowseData {
  rows: Record<string, BrowseRecord[]>;
  counts: Record<string, number>;
  order: string[];
}

export interface SeoEntry {
  seq: number;
  term: string;
  reading: string;
  flags: string;
  pos: string;
  short: string;
  rows: [string, string, string, string, number][];
  h: string;
  sameReading: [number, string, string, string, string, string][];
}

export interface SeoData {
  sequences: number[];
  entries: Record<string, SeoEntry>;
}

export interface PopularLink {
  seq: number;
  term: string;
  reading: string;
}

export const SITE_ORIGIN = 'https://wilsonnet.github.io';
export const BASE_PATH = '/supaidex/';
export const HOME_URL = `${SITE_ORIGIN}${BASE_PATH}`;
export const KANA_ROWS = ['あ', 'か', 'さ', 'た', 'な', 'は', 'ま', 'や', 'ら', 'わ'];

const DICT_DIR = path.resolve(process.cwd(), 'public', 'dict');

let metaCache: MetaData | null = null;
let browseCache: BrowseData | null = null;
let seoCache: SeoData | null = null;
let staticSeqSet: Set<number> | null = null;

function readDict<T>(name: string): T {
  return JSON.parse(fs.readFileSync(path.join(DICT_DIR, name), 'utf8')) as T;
}

export function getMeta(): MetaData {
  if (!metaCache) metaCache = readDict<MetaData>('meta.json');
  return metaCache;
}

export function getBrowse(): BrowseData {
  if (!browseCache) browseCache = readDict<BrowseData>('browse.json');
  return browseCache;
}

export function getSeo(): SeoData {
  if (!seoCache) seoCache = readDict<SeoData>('seo.json');
  return seoCache;
}

export function getStaticSeqSet(): Set<number> {
  if (!staticSeqSet) staticSeqSet = new Set(getSeo().sequences);
  return staticSeqSet;
}

export function popularLinks(limit = 20): PopularLink[] {
  const meta = getMeta();
  const browse = getBrowse();
  const links: PopularLink[] = [];
  const seen = new Set<number>();
  for (const row of meta.rowOrder) {
    const list = browse.rows[row] ?? [];
    for (const record of list.slice(0, 2)) {
      if (seen.has(record[0])) continue;
      seen.add(record[0]);
      links.push({ seq: record[0], term: record[1], reading: record[2] });
      if (links.length >= limit) return links;
    }
  }
  return links;
}

export function wordPath(seq: number): string {
  return `${BASE_PATH}word/${seq}/`;
}

export function wordUrl(seq: number): string {
  return `${SITE_ORIGIN}${wordPath(seq)}`;
}

export function rewriteEntryHtml(html: string): string {
  const staticSet = getStaticSeqSet();
  let out = html.replace(/src="(dict\/media\/[^"]+)"/g, (_match, mediaPath: string) => {
    return `src="${BASE_PATH}${mediaPath}"`;
  });
  out = out.replace(/href="\?entry=(\d+)"/g, (_match, raw: string) => {
    const target = Number(raw);
    return `href="${staticSet.has(target) ? wordPath(target) : `${BASE_PATH}?entry=${target}`}"`;
  });
  out = out.replace(/href="\?q=([^"]*)"/g, (_match, query: string) => {
    return `href="${BASE_PATH}?q=${query}"`;
  });
  return out;
}

export function entryLabel(entry: Pick<SeoEntry, 'term' | 'reading'>): string {
  return entry.reading && entry.reading !== entry.term
    ? `${entry.term}（${entry.reading}）`
    : entry.term;
}

export function entryTitle(entry: Pick<SeoEntry, 'term' | 'reading' | 'h'>): string {
  const hasExample = entry.h.includes('class="example"');
  return `${entryLabel(entry)}の意味・読み方・${hasExample ? '例文' : '解説'} | Supaidex 国語辞典`;
}

export function entryDescription(entry: Pick<SeoEntry, 'term' | 'reading' | 'pos' | 'short'>): string {
  const label = entryLabel(entry);
  const pos = entry.pos
    ? `${entry.pos.split(/\s+/).filter(Boolean).slice(0, 2).join('・')}。`
    : '';
  const rawShort = entry.short.replace(/\s+/g, ' ').trim();
  const punct = /[。！？!?]$/.test(rawShort) ? '' : '。';
  const suffix = ' Supaidex の学習用国語辞典（AI生成）。読み方・品詞・例文・関連語を掲載。';
  let lead = `${label}の意味。${pos}${rawShort}${punct}`;
  const maxLead = Math.max(40, 120 - suffix.length);
  if (lead.length > maxLead) lead = `${lead.slice(0, maxLead - 1)}…`;
  return `${lead}${suffix}`;
}

const ROW_CHARS: Record<string, string> = {};
for (const [row, chars] of [
  ['あ', 'あいうえおぁぃぅぇぉ'],
  ['か', 'かきくけこがぎぐげご'],
  ['さ', 'さしすせそざじずぜぞ'],
  ['た', 'たちつてとだぢづでどっ'],
  ['な', 'なにぬねの'],
  ['は', 'はひふへほばびぶべぼぱぴぷぺぽ'],
  ['ま', 'まみむめも'],
  ['や', 'やゆよゃゅょ'],
  ['ら', 'らりるれろ'],
  ['わ', 'わをんゎゐゑゔ'],
] as const) {
  for (const ch of chars) ROW_CHARS[ch] = row;
}

export function kanaRowFromReading(value: string): string | null {
  const text = value.normalize('NFKC').toLowerCase();
  for (const ch of text) {
    const code = ch.codePointAt(0) ?? 0;
    const folded =
      code >= 0x30a1 && code <= 0x30f6 ? String.fromCodePoint(code - 0x60) : ch;
    if (/\s/.test(folded) || folded === '・' || folded === '･' || folded === '·') continue;
    return ROW_CHARS[folded] ?? null;
  }
  return null;
}
