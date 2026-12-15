const metaDict = document.querySelector<HTMLMetaElement>('meta[name="dict-base"]');
const DICT_BASE = metaDict?.content ?? '/dict/';
const metaSiteBase = document.querySelector<HTMLMetaElement>('meta[name="site-base"]');
const rawSiteBase = metaSiteBase?.content ?? '/supaidex/';
const SITE_BASE = rawSiteBase.endsWith('/') ? rawSiteBase : `${rawSiteBase}/`;

type Mode = 'word' | 'def';

type WordRecord = [
  key: string,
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

type SummaryRecord = [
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

interface Meta {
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

interface WordManifest {
  starts: string[];
  ends: string[];
  top: string[];
  chunkEntries: number;
  topEntries: number;
  topThreshold: number;
}

interface EntryData {
  r: [string, string, string, string, number][];
  s: string;
  h: string;
}

type EntryChunk = Record<string, EntryData>;
type BrowseData = { rows: Record<string, SummaryRecord[]>; counts: Record<string, number>; order: string[] };
type DocsMeta = { seq: number[]; term: string[]; reading: string[]; tags: string[]; pos: string[] };
type PostingBucket = Record<string, string>;

interface Route {
  q: string;
  mode: Mode;
  row: string | null;
  entry: number | null;
}

interface Candidate {
  query: string;
  allowed: string[] | null;
  reason?: string;
  via?: string;
}

interface ResultItem {
  seq: number;
  term: string;
  reading: string;
  score: number;
  flags: string;
  rules: string;
  pos: string;
  short: string;
  redir: number;
  via?: string;
  quality: number;
}

const view = document.getElementById('view') as HTMLElement;
const input = document.getElementById('search-input') as HTMLInputElement;
const searchForm = document.getElementById('search-form') as HTMLFormElement;
const clearButton = document.getElementById('clear-search') as HTMLButtonElement;
const statusEl = document.getElementById('search-status') as HTMLElement;
const searchAssist = document.getElementById('search-assist') as HTMLElement | null;
const modeButtons = Array.from(document.querySelectorAll<HTMLButtonElement>('.mode-btn'));
const tabLinks = Array.from(document.querySelectorAll<HTMLAnchorElement>('.tab'));
const wordmark = document.querySelector<HTMLAnchorElement>('[data-home]');
const wotdNav = document.querySelector<HTMLButtonElement>('[data-wotd-nav]');

const rowsValid = new Set(['あ', 'か', 'さ', 'た', 'な', 'は', 'ま', 'や', 'ら', 'わ']);

const jsonCache = new Map<string, Promise<unknown>>();
const decodedPostings = new Map<string, number[]>();

let meta: Meta | null = null;
let manifest: WordManifest | null = null;
let manifestPromise: Promise<WordManifest> | null = null;
let docsPromise: Promise<DocsMeta> | null = null;
let route: Route = parseRoute();
let renderToken = 0;
let inputTimer: number | null = null;
let isComposing = false;
let activeRow: string | null = null;
let lastResults: ResultItem[] = [];
let searchQuery = '';
let searchMode: Mode = 'word';
let resultLimit = 40;

// ---------------------------------------------------------------------------
// Utilities

function esc(value: string): string {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function isReducedMotion(): boolean {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function fetchJSON<T>(path: string): Promise<T> {
  const url = `${DICT_BASE}${path}`;
  let promise = jsonCache.get(url) as Promise<T> | undefined;
  if (!promise) {
    promise = fetch(url).then(async (response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
      return (await response.json()) as T;
    });
    jsonCache.set(url, promise);
    promise.catch(() => {
      jsonCache.delete(url);
    });
  }
  return promise;
}

function loadMeta(): Promise<Meta> {
  if (meta) return Promise.resolve(meta);
  return fetchJSON<Meta>('meta.json').then((value) => {
    meta = value;
    return value;
  });
}

function loadManifest(): Promise<WordManifest> {
  if (manifest) return Promise.resolve(manifest);
  if (!manifestPromise) {
    manifestPromise = fetchJSON<WordManifest>('word/manifest.json').then((value) => {
      manifest = value;
      return value;
    });
    manifestPromise.catch(() => {
      manifestPromise = null;
    });
  }
  return manifestPromise;
}

async function loadEntry(seq: number): Promise<EntryData | null> {
  if (!meta) throw new Error('meta not loaded');
  const bucket = Math.floor(seq / meta.entryBucket);
  if (!meta.entryBuckets.includes(bucket)) return null;
  try {
    const chunk = await fetchJSON<EntryChunk>(`entries/${bucket}.json`);
    return chunk[String(seq)] ?? null;
  } catch (error) {
    const message = error instanceof Error ? error.message : '';
    if (message.startsWith('HTTP 404')) return null;
    throw error;
  }
}

function prefetchEntry(seq: number): void {
  if (!meta) return;
  const bucket = Math.floor(seq / meta.entryBucket);
  void fetchJSON<EntryChunk>(`entries/${bucket}.json`).catch(() => undefined);
}

function parseRoute(): Route {
  const params = new URLSearchParams(window.location.search);
  const qRaw = params.get('q') ?? '';
  const mode: Mode = params.get('mode') === 'def' ? 'def' : 'word';
  const rowRaw = params.get('row');
  const row = rowRaw && rowsValid.has(rowRaw) ? rowRaw : null;
  const entryRaw = params.get('entry');
  const entry = entryRaw && /^\d+$/.test(entryRaw) ? Number(entryRaw) : null;
  return { q: qRaw, mode, row, entry };
}

function routeUrl(next: Route): string {
  const params = new URLSearchParams();
  if (next.q) params.set('q', next.q);
  if (next.mode === 'def' && (next.q || next.entry !== null)) params.set('mode', 'def');
  if (next.row) params.set('row', next.row);
  if (next.entry !== null) params.set('entry', String(next.entry));
  const query = params.toString();
  return `${window.location.pathname}${query ? `?${query}` : ''}`;
}

function entryHref(seq: number, from: Route = route): string {
  const params = new URLSearchParams();
  if (from.q) params.set('q', from.q);
  if (from.mode === 'def' && (from.q || from.row)) params.set('mode', 'def');
  if (from.row) params.set('row', from.row);
  params.set('entry', String(seq));
  return `?${params.toString()}`;
}

function compactCount(n: number): string {
  return n.toLocaleString('ja-JP');
}

function scrollToTop(): void {
  window.scrollTo({ top: 0, behavior: isReducedMotion() ? 'auto' : 'smooth' });
}

// ---------------------------------------------------------------------------
// Text normalization, romaji-to-kana, and independent Japanese deinflection

function normalizeWord(value: string): string {
  const text = value.normalize('NFKC').toLowerCase();
  let out = '';
  for (const ch of text) {
    const code = ch.codePointAt(0) ?? 0;
    let c = ch;
    if (code >= 0x30a1 && code <= 0x30f6) c = String.fromCodePoint(code - 0x60);
    if (/\s/.test(c) || c === '・' || c === '･' || c === '·') continue;
    out += c;
  }
  return out;
}

function normalizeDef(value: string): string {
  const text = value.normalize('NFKC').toLowerCase();
  let out = '';
  for (const ch of text) {
    const code = ch.codePointAt(0) ?? 0;
    let c = ch;
    if (code >= 0x30a1 && code <= 0x30f6) c = String.fromCodePoint(code - 0x60);
    if (/[\p{L}\p{N}]/u.test(c)) out += c;
  }
  return out;
}

const ROMAJI = new Map<string, string>();
{
  const vowels = ['a', 'i', 'u', 'e', 'o'];
  const rows: Record<string, string[]> = {
    '': ['あ', 'い', 'う', 'え', 'お'],
    k: ['か', 'き', 'く', 'け', 'こ'],
    s: ['さ', 'し', 'す', 'せ', 'そ'],
    t: ['た', 'ち', 'つ', 'て', 'と'],
    n: ['な', 'に', 'ぬ', 'ね', 'の'],
    h: ['は', 'ひ', 'ふ', 'へ', 'ほ'],
    m: ['ま', 'み', 'む', 'め', 'も'],
    y: ['や', '', 'ゆ', '', 'よ'],
    r: ['ら', 'り', 'る', 'れ', 'ろ'],
    w: ['わ', '', '', '', 'を'],
    g: ['が', 'ぎ', 'ぐ', 'げ', 'ご'],
    z: ['ざ', 'じ', 'ず', 'ぜ', 'ぞ'],
    d: ['だ', 'ぢ', 'づ', 'で', 'ど'],
    b: ['ば', 'び', 'ぶ', 'べ', 'ぼ'],
    p: ['ぱ', 'ぴ', 'ぷ', 'ぺ', 'ぽ'],
    f: ['ふぁ', 'ふぃ', 'ふ', 'ふぇ', 'ふぉ'],
    v: ['ゔぁ', 'ゔぃ', 'ゔ', 'ゔぇ', 'ゔぉ'],
  };
  for (const [consonant, kana] of Object.entries(rows)) {
    for (let i = 0; i < vowels.length; i++) {
      const value = kana[i];
      if (value) ROMAJI.set(`${consonant}${vowels[i]}`, value);
    }
  }
  // Hepburn / common variants.
  const overrides: Record<string, string> = {
    shi: 'し',
    chi: 'ち',
    tsu: 'つ',
    fu: 'ふ',
    ji: 'じ',
    wo: 'を',
    si: 'し',
    ti: 'ち',
    tu: 'つ',
    hu: 'ふ',
    zi: 'じ',
    di: 'ぢ',
    du: 'づ',
    dzu: 'づ',
    she: 'しぇ',
    je: 'じぇ',
    che: 'ちぇ',
    ts: 'つ',
  };
  for (const [key, value] of Object.entries(overrides)) ROMAJI.set(key, value);
  const yRows: [string, string][] = [
    ['k', 'き'],
    ['g', 'ぎ'],
    ['s', 'し'],
    ['z', 'じ'],
    ['t', 'ち'],
    ['d', 'ぢ'],
    ['n', 'に'],
    ['h', 'ひ'],
    ['b', 'び'],
    ['p', 'ぴ'],
    ['m', 'み'],
    ['r', 'り'],
  ];
  const small = ['ゃ', 'ぃ', 'ゅ', 'ぇ', 'ょ'];
  for (const [consonant, kana] of yRows) {
    for (let i = 0; i < vowels.length; i++) {
      ROMAJI.set(`${consonant}y${vowels[i]}`, `${kana}${small[i]}`);
    }
  }
  const shDigraphs = ['しゃ', 'しぃ', 'しゅ', 'しぇ', 'しょ'];
  const chDigraphs = ['ちゃ', 'ちぃ', 'ちゅ', 'ちぇ', 'ちょ'];
  const jDigraphs = ['じゃ', 'じぃ', 'じゅ', 'じぇ', 'じょ'];
  for (let i = 0; i < vowels.length; i++) {
    if (i === 1) continue; // keep Hepburn shi / chi / ji single kana intact
    ROMAJI.set(`sh${vowels[i]}`, shDigraphs[i] ?? '');
    ROMAJI.set(`sy${vowels[i]}`, shDigraphs[i] ?? '');
    ROMAJI.set(`ch${vowels[i]}`, chDigraphs[i] ?? '');
    ROMAJI.set(`ty${vowels[i]}`, chDigraphs[i] ?? '');
    ROMAJI.set(`cy${vowels[i]}`, chDigraphs[i] ?? '');
    ROMAJI.set(`j${vowels[i]}`, jDigraphs[i] ?? '');
    ROMAJI.set(`zy${vowels[i]}`, jDigraphs[i] ?? '');
  }
}

function romajiToKana(value: string): string | null {
  let text = value.trim().toLowerCase().normalize('NFKC');
  if (!text || !/^[a-zāīūēō\s'’-]+$/.test(text)) return null;
  text = text
    .replaceAll('ā', 'aa')
    .replaceAll('ī', 'ii')
    .replaceAll('ū', 'uu')
    .replaceAll('ē', 'ee')
    .replaceAll('ō', 'ou')
    .replace(/[\s\-]/g, '')
    .replaceAll('’', "'");
  if (!text || !/^[a-z']+$/.test(text)) return null;
  let out = '';
  let i = 0;
  const consonant = /[bcdfghjklmnpqrstvwxyz]/;
  while (i < text.length) {
    const ch = text[i] ?? '';
    if (ch === "'") {
      i++;
      continue;
    }
    if (ch === 'n') {
      const next = text[i + 1] ?? '';
      const after = text[i + 2] ?? '';
      if (next === 'n') {
        if (after && (consonant.test(after) || after === "'")) {
          out += 'ん';
          i += 1;
          continue;
        }
      }
      if (!next || (!'aiueoy'.includes(next) && next !== "'")) {
        out += 'ん';
        i += 1;
        continue;
      }
    }
    if (ch === 'n' && text[i + 1] === 'n' && !'aiueoy'.includes(text[i + 2] ?? '')) {
      out += 'ん';
      i += 1;
      continue;
    }
    if (consonant.test(ch) && ch !== 'n' && text[i + 1] === ch && text[i + 2] !== undefined) {
      out += 'っ';
      i += 1;
      continue;
    }
    let matched = false;
    for (const len of [3, 2, 1]) {
      const piece = text.slice(i, i + len);
      if (piece.length !== len) continue;
      const kana = ROMAJI.get(piece);
      if (kana) {
        out += kana;
        i += len;
        matched = true;
        break;
      }
    }
    if (!matched) return null;
  }
  return out || null;
}

const V1 = ['v1'];
const V5 = ['v5'];
const VS = ['vs', 'vs-i', 'vs-s'];
const VK = ['vk'];
const ADJI = ['adj-i'];
const ADJNA = ['adj-na'];

const I_TO_U: Record<string, string> = {
  い: 'う',
  き: 'く',
  ぎ: 'ぐ',
  し: 'す',
  じ: 'ず',
  ち: 'つ',
  ぢ: 'づ',
  に: 'ぬ',
  ひ: 'ふ',
  び: 'ぶ',
  ぴ: 'ぷ',
  み: 'む',
  り: 'る',
};
const E_TO_U: Record<string, string> = {
  え: 'う',
  け: 'く',
  げ: 'ぐ',
  せ: 'す',
  ぜ: 'ず',
  て: 'つ',
  で: 'づ',
  ね: 'ぬ',
  へ: 'ふ',
  べ: 'ぶ',
  ぺ: 'ぷ',
  め: 'む',
  れ: 'る',
};
const A_TO_U: Record<string, string> = {
  か: 'く',
  が: 'ぐ',
  さ: 'す',
  ざ: 'ず',
  た: 'つ',
  だ: 'づ',
  な: 'ぬ',
  は: 'ふ',
  ば: 'ぶ',
  ぱ: 'ぷ',
  ま: 'む',
  ら: 'る',
  わ: 'う',
};
const O_TO_U: Record<string, string> = {
  お: 'う',
  こ: 'く',
  ご: 'ぐ',
  そ: 'す',
  ぞ: 'ず',
  と: 'つ',
  ど: 'づ',
  の: 'ぬ',
  ほ: 'ふ',
  ぼ: 'ぶ',
  ぽ: 'ぷ',
  も: 'む',
  ろ: 'る',
  を: 'う',
};
const I_E_ROW = new Set('いきしちにひみりぎじびぴえけせてねへめれげぜべぺ');

function isKana(ch: string): boolean {
  const code = ch.codePointAt(0) ?? 0;
  return (code >= 0x3041 && code <= 0x3096) || (code >= 0x30a1 && code <= 0x30f6);
}

function deinflect(base: string): { query: string; allowed: string[]; reason: string }[] {
  const out: { query: string; allowed: string[]; reason: string }[] = [];
  const seen = new Set<string>();
  const add = (query: string, allowed: string[], reason: string): void => {
    if (!query || query === base) return;
    const key = `${query}\u0000${allowed.join('|')}`;
    if (seen.has(key)) return;
    seen.add(key);
    out.push({ query, allowed, reason });
  };
  const ends = (suffix: string): boolean => base.endsWith(suffix);
  const drop = (n: number): string => base.slice(0, base.length - n);
  const addIchidanIfStem = (stem: string, reason: string): void => {
    if (!stem) return;
    const last = stem.at(-1) ?? '';
    if (I_E_ROW.has(last) || !isKana(last)) add(`${stem}る`, V1, reason);
  };
  const addGodanFrom = (stem: string, map: Record<string, string>, reason: string): void => {
    const last = stem.at(-1) ?? '';
    const replacement = map[last];
    if (replacement) add(`${stem.slice(0, -1)}${replacement}`, V5, reason);
  };

  // Adj-i forms first (so 高かった doesn't only look like a godan t-form).
  if (ends('かった')) add(`${drop(3)}い`, ADJI, 'た形');
  if (ends('くない')) add(`${drop(3)}い`, ADJI, 'ない形');
  if (ends('くなかった')) add(`${drop(5)}い`, ADJI, 'た形');
  if (ends('くて')) add(`${drop(2)}い`, ADJI, 'て形');
  if (ends('ければ')) add(`${drop(3)}い`, ADJI, 'ば形');
  if (ends('くなければ')) add(`${drop(5)}い`, ADJI, 'ば形');
  if (ends('かろう')) add(`${drop(3)}い`, ADJI, '意向形');
  if (ends('く') && !ends('なく') && base.length >= 2) add(`${drop(1)}い`, ADJI, '連用形');

  // Polite forms.
  for (const suffix of ['ませんでした', 'ません', 'ました', 'ます']) {
    if (!ends(suffix)) continue;
    const stem = drop(suffix.length);
    if (!stem) continue;
    const reason = 'ます形';
    if (stem.endsWith('し')) {
      add(`${stem.slice(0, -1)}する`, VS, reason);
      add(`${stem.slice(0, -1)}す`, V5, reason);
    }
    if (stem.endsWith('来') || base.endsWith('来ます')) add(`${stem.slice(0, -1)}来る`, VK, reason);
    if (stem === 'き' || stem === 'こ') {
      add('くる', VK, reason);
      add('来る', VK, reason);
      if (stem === 'き') add('きる', V1, reason);
    }
    addGodanFrom(stem, I_TO_U, reason);
    addIchidanIfStem(stem, reason);
    break;
  }

  // Negative forms.
  if (ends('しない')) add('する', VS, 'ない形');
  if (ends('来ない')) add('来る', VK, 'ない形');
  if (ends('こない')) add('くる', VK, 'ない形');
  for (const suffix of ['なかった', 'なくて', 'ない']) {
    if (!ends(suffix)) continue;
    const stem = drop(suffix.length);
    if (stem) {
      addGodanFrom(stem, A_TO_U, 'ない形');
      addIchidanIfStem(stem, 'ない形');
      if (stem.endsWith('来')) add('来る', VK, 'ない形');
    }
    break;
  }

  // Te-form (て / で).
  if (ends('て') || ends('で')) {
    if (ends('って')) {
      const stem = drop(2);
      add(`${stem}う`, V5, 'て形');
      add(`${stem}つ`, V5, 'て形');
      add(`${stem}る`, V5, 'て形');
      if (ends('行って')) add('行く', V5, 'て形');
    } else if (ends('んで')) {
      const stem = drop(2);
      add(`${stem}ぶ`, V5, 'て形');
      add(`${stem}む`, V5, 'て形');
      add(`${stem}ぬ`, V5, 'て形');
    } else if (ends('いて')) {
      add(`${drop(2)}く`, V5, 'て形');
    } else if (ends('いで')) {
      add(`${drop(2)}ぐ`, V5, 'て形');
    } else if (ends('して')) {
      const stem = drop(2);
      if (stem) {
        add(`${stem}す`, V5, 'て形');
        add(`${stem}する`, VS, 'て形');
      }
      if (base === 'して') add('する', VS, 'て形');
    }
    addIchidanIfStem(drop(1), 'て形');
  }

  // Ta-form.
  if (ends('た')) {
    if (ends('だった')) {
      add(drop(3), ADJNA, 'た形');
    } else if (ends('った')) {
      const stem = drop(2);
      add(`${stem}う`, V5, 'た形');
      add(`${stem}つ`, V5, 'た形');
      add(`${stem}る`, V5, 'た形');
      if (ends('行った')) add('行く', V5, 'た形');
    } else if (ends('んだ')) {
      const stem = drop(2);
      add(`${stem}ぶ`, V5, 'た形');
      add(`${stem}む`, V5, 'た形');
      add(`${stem}ぬ`, V5, 'た形');
    } else if (ends('いた')) {
      add(`${drop(2)}く`, V5, 'た形');
    } else if (ends('いだ')) {
      add(`${drop(2)}ぐ`, V5, 'た形');
    } else if (ends('した')) {
      const stem = drop(2);
      if (stem) {
        add(`${stem}す`, V5, 'た形');
        add(`${stem}する`, VS, 'た形');
      }
      if (base === 'した') add('する', VS, 'た形');
    }
    const stem = drop(1);
    addIchidanIfStem(stem, 'た形');
    if (stem.endsWith('来')) add('来る', VK, 'た形');
  }

  // Adjectival noun forms.
  if (ends('だった')) add(drop(3), ADJNA, 'た形');
  if (ends('ではない')) add(drop(4), ADJNA, 'ない形');
  if (ends('じゃない')) add(drop(4), ADJNA, 'ない形');
  if (ends('だ')) add(drop(1), ADJNA, 'だ形');
  if (ends('な')) add(drop(1), ADJNA, 'な形');
  if (ends('で')) add(drop(1), ADJNA, 'て形');

  // Ba-form.
  if (ends('ければ')) add(`${drop(3)}い`, ADJI, 'ば形');
  if (ends('れば')) {
    const stem = drop(2);
    add(`${stem}る`, V1, 'ば形');
    if (stem.endsWith('来')) add('来る', VK, 'ば形');
    if (stem === 'く') add('くる', VK, 'ば形');
    if (stem === 'く' || stem === '来') add('くる', VK, 'ば形');
  }
  if (ends('ば')) {
    const stem = drop(1);
    addGodanFrom(stem, E_TO_U, 'ば形');
    if (stem === 'すれ') add('する', VS, 'ば形');
  }

  // Volitional.
  if (ends('しよう')) add('する', VS, '意向形');
  if (ends('来よう')) add('来る', VK, '意向形');
  if (ends('こよう')) add('くる', VK, '意向形');
  if (ends('よう')) {
    const stem = drop(2);
    addIchidanIfStem(stem, '意向形');
    if (stem.endsWith('来')) add('来る', VK, '意向形');
  } else if (ends('う') && base.length >= 2) {
    const prev = base.at(-2) ?? '';
    const replacement = O_TO_U[prev];
    if (replacement) add(`${base.slice(0, -2)}${replacement}`, V5, '意向形');
  }

  // Imperative and godan potential.
  if (base === 'しろ' || base === 'せよ') add('する', VS, '命令形');
  if (base === 'こい' || base === '来い') add('くる', VK, '命令形');
  if (base === '来い') add('来る', VK, '命令形');
  if (ends('ろ')) addIchidanIfStem(drop(1), '命令形');
  if (ends('る')) {
    const stem = drop(1);
    addGodanFrom(stem, E_TO_U, '可能形');
  }

  // Passive / potential / causative.
  if (ends('させられる')) addIchidanIfStem(drop(5), '使役受身');
  if (ends('られる')) {
    const stem = drop(3);
    addIchidanIfStem(stem, '受身・可能');
    if (stem === 'こ' || stem.endsWith('来')) add('くる', VK, '受身・可能');
    if (stem.endsWith('来')) add('来る', VK, '受身・可能');
  }
  if (ends('れる')) {
    const stem = drop(2);
    addGodanFrom(stem, A_TO_U, '受身・可能');
    addIchidanIfStem(stem, '受身・可能');
  }
  if (ends('させる')) {
    const stem = drop(3);
    addIchidanIfStem(stem, '使役');
    addGodanFrom(stem, A_TO_U, '使役');
    if (stem.endsWith('来')) add('来る', VK, '使役');
  }
  if (ends('せる')) addGodanFrom(drop(2), A_TO_U, '使役');

  // Progressive / perfect ている (common enough to include).
  if (ends('ている') || ends('でいる')) {
    const stem = drop(3);
    if (stem) {
      const last = stem.at(-1) ?? '';
      if (I_E_ROW.has(last) || !isKana(last)) add(`${stem}る`, V1, 'ている形');
      if (last === 'い') add(`${stem.slice(0, -1)}く`, V5, 'ている形');
      if (ends('っている')) {
        const baseStem = drop(4);
        add(`${baseStem}う`, V5, 'ている形');
        add(`${baseStem}つ`, V5, 'ている形');
        add(`${baseStem}る`, V5, 'ている形');
        if (ends('行っている')) add('行く', V5, 'ている形');
      }
      if (ends('んでいる')) {
        const baseStem = drop(4);
        add(`${baseStem}ぶ`, V5, 'ている形');
        add(`${baseStem}む`, V5, 'ている形');
        add(`${baseStem}ぬ`, V5, 'ている形');
      }
      if (ends('している')) {
        const baseStem = drop(4);
        add(`${baseStem}す`, V5, 'ている形');
        add(`${baseStem}する`, VS, 'ている形');
      }
    }
  }

  return out;
}

function buildDirectQueries(raw: string): { query: string; via: 'direct' | 'romaji' }[] {
  const list: { query: string; via: 'direct' | 'romaji' }[] = [];
  const seen = new Set<string>();
  const norm = normalizeWord(raw);
  if (norm) {
    list.push({ query: norm, via: 'direct' });
    seen.add(norm);
  }
  const kana = romajiToKana(raw);
  if (kana && !seen.has(kana)) {
    list.push({ query: kana, via: 'romaji' });
  }
  return list;
}

// ---------------------------------------------------------------------------
// Word index lookup

function lowerBoundEnds(ends: string[], value: string): number {
  let lo = 0;
  let hi = ends.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    const end = ends[mid] ?? '';
    if (end < value) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

async function loadChunk(index: number): Promise<WordRecord[]> {
  return fetchJSON<WordRecord[]>(`word/chunks/${index}.json`);
}

async function loadTopFile(char: string): Promise<WordRecord[]> {
  const hex = (char.codePointAt(0) ?? 0).toString(16);
  return fetchJSON<WordRecord[]>(`word/top/${hex}.json`);
}

async function fetchExactKeyRecords(key: string): Promise<WordRecord[]> {
  const mf = await loadManifest();
  const index = lowerBoundEnds(mf.ends, key);
  if (index >= mf.starts.length) return [];
  const start = mf.starts[index] ?? '';
  const end = mf.ends[index] ?? '';
  if (start > key || end < key) return [];
  const chunk = await loadChunk(index);
  return chunk.filter((record) => record[0] === key);
}

async function fetchPrefixRecords(prefix: string): Promise<WordRecord[]> {
  if (!prefix) return [];
  const mf = await loadManifest();
  if (prefix.length === 1 && mf.top.includes(prefix)) {
    return loadTopFile(prefix);
  }
  const hi = `${prefix}\uffff`;
  const startIndex = lowerBoundEnds(mf.ends, prefix);
  const indexes: number[] = [];
  for (let i = startIndex; i < mf.starts.length; i++) {
    const start = mf.starts[i] ?? '';
    if (start > hi) break;
    indexes.push(i);
  }
  if (indexes.length === 0) return [];
  const chunks = await Promise.all(indexes.map((index) => loadChunk(index)));
  const records: WordRecord[] = [];
  for (const chunk of chunks) {
    for (const record of chunk) {
      if (record[0].startsWith(prefix)) records.push(record);
    }
  }
  return records;
}

const POS_FALLBACK: Record<string, string[]> = {
  'adj-na': ['な形容詞', '形容動詞'],
  'adj-i': ['い形容詞'],
  v1: ['一段動詞'],
  v5: ['五段動詞'],
  vs: ['サ変動詞'],
  vk: ['カ変動詞'],
};

function rulesMatch(rules: string, pos: string, allowed: string[]): boolean {
  const tokens = rules.split(/\s+/).filter(Boolean);
  return allowed.some((token) => {
    if (tokens.includes(token)) return true;
    const labels = POS_FALLBACK[token];
    return labels !== undefined && labels.some((label) => pos.includes(label));
  });
}

function matchQuality(
  record: { term: string; reading: string },
  query: string,
  deinflected: boolean,
): number {
  const nt = normalizeWord(record.term);
  const nr = normalizeWord(record.reading);
  const exactTerm = nt === query;
  const exactReading = nr === query;
  const prefixTerm = nt.startsWith(query);
  const prefixReading = nr.startsWith(query);
  if (!exactTerm && !exactReading && !prefixTerm && !prefixReading) return 99;
  let quality = 0;
  if (exactTerm || exactReading) {
    quality = exactReading && !exactTerm ? 0.5 : 0;
  } else {
    quality = prefixTerm && !prefixReading ? 2 : prefixReading && !prefixTerm ? 2.35 : 2.2;
  }
  if (deinflected) quality += exactTerm || exactReading ? 1.6 : 3.5;
  return quality;
}

const HIGH_CONFIDENCE_REASONS = new Set([
  'た形',
  'て形',
  'ない形',
  'ます形',
  'ば形',
  '意向形',
  '受身・可能',
  '使役',
  '使役受身',
  'ている形',
]);

function isHighConfidenceReason(reason: string | undefined): boolean {
  return reason !== undefined && HIGH_CONFIDENCE_REASONS.has(reason);
}

async function searchWords(rawQuery: string): Promise<{
  items: ResultItem[];
  total: number;
  notices: string[];
}> {
  const direct = buildDirectQueries(rawQuery);
  if (direct.length === 0) return { items: [], total: 0, notices: [] };

  const directResults = await Promise.all(
    direct.map(async (candidate) => ({
      candidate,
      records: await fetchPrefixRecords(candidate.query),
    })),
  );

  const map = new Map<number, ResultItem>();
  const notices: string[] = [];
  const addRecord = (
    record: WordRecord,
    candidate: Candidate,
    query: string,
    deinflected: boolean,
  ): void => {
    const [, seq, term, reading, score, flags, rules, pos, short, redir] = record;
    const quality = matchQuality({ term, reading }, query, deinflected);
    if (quality >= 99) return;
    const via = deinflected
      ? `「${rawQuery.trim()}」→ ${candidate.query}${candidate.reason ? `（${candidate.reason}）` : ''}`
      : candidate.via === 'romaji'
        ? 'ローマ字入力'
        : undefined;
    const item: ResultItem = {
      seq,
      term,
      reading,
      score,
      flags,
      rules,
      pos,
      short,
      redir,
      via,
      quality,
    };
    const existing = map.get(seq);
    if (!existing || betterResult(item, existing)) map.set(seq, item);
  };

  let hasExact = false;
  let hasAny = false;
  for (const { candidate, records } of directResults) {
    for (const record of records) {
      const termKey = normalizeWord(record[2]);
      const readingKey = normalizeWord(record[3]);
      if (termKey === candidate.query || readingKey === candidate.query) {
        if (record[9] === 0) hasExact = true;
      }
      hasAny = true;
      addRecord(
        record,
        { query: candidate.query, allowed: null, via: candidate.via },
        candidate.query,
        false,
      );
    }
    if (candidate.via === 'romaji' && records.length > 0) {
      notices.push(`ローマ字「${rawQuery.trim()}」を「${candidate.query}」として検索しました。`);
    }
  }

  // Deinflect conjugated forms. When the query is already an exact headword, only
  // high-confidence conjugations run (e.g. 来た → 来る, した → する), keeping lookup fast.
  {
    const deinflectedCandidates: Candidate[] = [];
    const seen = new Set<string>();
    for (const candidate of direct) {
      if (candidate.via === 'direct' && /^[a-z]+$/.test(candidate.query)) continue;
      for (const item of deinflect(candidate.query)) {
        if (hasExact && !isHighConfidenceReason(item.reason)) continue;
        const key = `${item.query}\u0000${item.allowed.join('|')}`;
        if (seen.has(key)) continue;
        seen.add(key);
        deinflectedCandidates.push({
          query: item.query,
          allowed: item.allowed,
          reason: item.reason,
        });
      }
    }
    if (deinflectedCandidates.length > 0) {
      const lists = await Promise.all(
        deinflectedCandidates.map(async (candidate) => ({
          candidate,
          records: await fetchPrefixRecords(candidate.query),
        })),
      );
      for (const { candidate, records } of lists) {
        for (const record of records) {
          if (record[9] === 1) continue;
          if (!rulesMatch(record[6], record[7], candidate.allowed ?? [])) continue;
          addRecord(record, candidate, candidate.query, true);
          hasAny = true;
        }
      }
      if (map.size > 0) {
        const reasons = new Set<string>();
        for (const item of map.values()) {
          if (item.via && item.via.includes('→')) reasons.add(item.via);
        }
        if (reasons.size > 0) {
          const first = [...reasons].slice(0, 2).join(' / ');
          notices.unshift(`辞書形に戻して検索しました: ${first}${reasons.size > 2 ? ' ほか' : ''}`);
        }
      }
    }
  }

  const items = [...map.values()].sort(compareResults);
  return { items, total: items.length, notices: hasAny ? notices : notices };
}

function betterResult(a: ResultItem, b: ResultItem): boolean {
  return compareResults(a, b) < 0;
}

function compareResults(a: ResultItem, b: ResultItem): number {
  if (a.quality !== b.quality) return a.quality - b.quality;
  const aStar = a.flags.includes('★') ? 0 : 1;
  const bStar = b.flags.includes('★') ? 0 : 1;
  if (a.score !== b.score) return b.score - a.score;
  if (aStar !== bStar) return aStar - bStar;
  if (a.redir !== b.redir) return a.redir - b.redir;
  if (a.term.length !== b.term.length) return a.term.length - b.term.length;
  if (a.term !== b.term) return a.term < b.term ? -1 : 1;
  return a.seq - b.seq;
}

// ---------------------------------------------------------------------------
// Definition bigram index lookup

function fnv1a(text: string): number {
  const bytes = new TextEncoder().encode(text);
  let hash = 0x811c9dc5;
  for (const byte of bytes) {
    hash ^= byte;
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash >>> 0;
}

function decodeVarints(base64: string): number[] {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  const ids: number[] = [];
  let prev = 0;
  let value = 0;
  let shift = 0;
  for (let i = 0; i < bytes.length; i++) {
    const byte = bytes[i] ?? 0;
    value |= (byte & 0x7f) << shift;
    if ((byte & 0x80) === 0) {
      prev += value;
      ids.push(prev);
      value = 0;
      shift = 0;
    } else {
      shift += 7;
    }
  }
  return ids;
}

async function getBucket(bucket: number): Promise<PostingBucket | null> {
  if (!meta) throw new Error('meta not loaded');
  try {
    return await fetchJSON<PostingBucket>(`defs/postings/${bucket}.json`);
  } catch {
    return null;
  }
}

async function loadDocEntryForGram(gram: string): Promise<number[] | null> {
  if (!meta) throw new Error('meta not loaded');
  const bucketId = fnv1a(gram) % meta.defs.buckets;
  const bucket = await getBucket(bucketId);
  if (!bucket) return null;
  const encoded = bucket[gram];
  if (!encoded) return null;
  const cacheKey = `${bucketId}:${gram}`;
  const cached = decodedPostings.get(cacheKey);
  if (cached) return cached;
  const ids = decodeVarints(encoded);
  decodedPostings.set(cacheKey, ids);
  return ids;
}

function intersectPostings(a: number[], b: number[]): number[] {
  const out: number[] = [];
  let i = 0;
  let j = 0;
  while (i < a.length && j < b.length) {
    const av = a[i] ?? 0;
    const bv = b[j] ?? 0;
    if (av === bv) {
      out.push(av);
      i++;
      j++;
    } else if (av < bv) {
      i++;
    } else {
      j++;
    }
  }
  return out;
}

function loadDocsMeta(): Promise<DocsMeta> {
  if (!docsPromise) {
    docsPromise = fetchJSON<DocsMeta>('defs/docs.json');
    docsPromise.catch(() => {
      docsPromise = null;
    });
  }
  return docsPromise;
}

async function searchDefinitions(rawQuery: string): Promise<{
  status: 'ok' | 'short' | 'empty' | 'no-tokens';
  items: ResultItem[];
  total: number;
}> {
  const rawTokens = rawQuery.trim().split(/\s+/).filter(Boolean);
  const tokens = rawTokens.map(normalizeDef).filter(Boolean);
  if (tokens.length === 0 || rawTokens.length === 0) return { status: 'empty', items: [], total: 0 };
  if (tokens.some((token) => token.length < 2)) {
    return { status: 'short', items: [], total: 0 };
  }
  const grams = new Set<string>();
  for (const token of tokens) {
    for (let i = 0; i < token.length - 1; i++) grams.add(token.slice(i, i + 2));
  }
  if (grams.size === 0) return { status: 'short', items: [], total: 0 };
  const lists = await Promise.all([...grams].map((gram) => loadDocEntryForGram(gram)));
  if (lists.some((list) => !list || list.length === 0)) {
    return { status: 'ok', items: [], total: 0 };
  }
  const valid = lists as number[][];
  valid.sort((a, b) => a.length - b.length);
  let acc = valid[0] ?? [];
  for (let i = 1; i < valid.length && acc.length > 0; i++) {
    acc = intersectPostings(acc, valid[i] ?? []);
  }
  const docs = await loadDocsMeta();
  const items: ResultItem[] = [];
  const total = acc.length;
  for (const id of acc.slice(0, 40)) {
    const seq = docs.seq[id];
    const term = docs.term[id];
    const reading = docs.reading[id];
    const flags = docs.tags[id];
    if (seq === undefined || term === undefined || reading === undefined) continue;
    items.push({
      seq,
      term,
      reading,
      score: 0,
      flags: flags ?? '',
      rules: '',
      pos: docs.pos?.[id] ?? '',
      short: '',
      redir: 0,
      quality: 0,
    });
  }
  return { status: 'ok', items, total };
}

// ---------------------------------------------------------------------------
// Rendering helpers

function tagHtml(flags: string, extraClass = ''): string {
  const tokens = flags.split(/\s+/).filter(Boolean);
  const parts: string[] = [];
  for (const token of tokens) {
    let cls = 'tag tag--flag';
    if (token === '★') cls = 'tag tag--star';
    parts.push(`<span class="${cls}${extraClass}">${esc(token)}</span>`);
  }
  return parts.join('');
}

function posHtml(pos: string): string {
  return pos
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 3)
    .map((label) => `<span class="tag tag--pos">${esc(label)}</span>`)
    .join('');
}

function resultRowHtml(
  item: ResultItem,
  from: Route,
  options: { placeholderSnippet?: boolean; staticLinks?: boolean } = {},
): string {
  const href = options.staticLinks ? `${SITE_BASE}word/${item.seq}/` : entryHref(item.seq, from);
  const entryAttr = options.staticLinks ? '' : ` data-entry="${item.seq}"`;
  const metaTags: string[] = [];
  if (item.flags) metaTags.push(tagHtml(item.flags));
  if (item.pos) metaTags.push(posHtml(item.pos));
  if (item.redir === 1) metaTags.push('<span class="tag tag--redirect">転送</span>');
  if (item.via) metaTags.push(`<span class="tag tag--via">${esc(item.via)}</span>`);
  const hasSnippet = item.short.trim().length > 0;
  let defBlock = '';
  if (hasSnippet) {
    defBlock = `<p class="result-def" lang="ja">${esc(item.short)}</p>`;
  } else if (options.placeholderSnippet) {
    defBlock = `<p class="result-def" data-snippet-for="${item.seq}" lang="ja"></p>`;
  }
  return `<li class="result-item">
    <a class="result-row${hasSnippet || options.placeholderSnippet ? ' result-row--snippet' : ''}" href="${esc(href)}"${entryAttr}>
      <div class="result-main">
        <div class="result-head">
          <span class="result-term" lang="ja">${esc(item.term)}</span>
          ${item.reading && item.reading !== item.term ? `<span class="result-reading" lang="ja">${esc(item.reading)}</span>` : ''}
        </div>
        ${metaTags.length ? `<div class="result-meta">${metaTags.join('')}</div>` : ''}
      </div>
      ${defBlock}
      <span class="result-arrow" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M3 8h9M8.5 3.8 12.7 8l-4.2 4.2" stroke="currentColor" stroke-width="1.4" stroke-linecap="square"/></svg>
      </span>
    </a>
  </li>`;
}

function resultListHtml(
  items: ResultItem[],
  from: Route,
  options: { placeholderSnippet?: boolean; snippetLimit?: number; staticLinks?: boolean } = {},
): string {
  const limit = options.snippetLimit ?? 12;
  return `<ol class="result-list">${items
    .map((item, index) =>
      resultRowHtml(item, from, {
        placeholderSnippet: options.placeholderSnippet === true && index < limit,
        staticLinks: options.staticLinks === true,
      }),
    )
    .join('')}</ol>`;
}

async function hydrateDefinitionSnippets(token: number, items: ResultItem[]): Promise<void> {
  const slice = items.slice(0, 12);
  await Promise.all(
    slice.map(async (item) => {
      try {
        const entry = await loadEntry(item.seq);
        if (token !== renderToken) return;
        const el = view.querySelector<HTMLElement>(`[data-snippet-for="${item.seq}"]`);
        if (!el) return;
        const text = entry?.s?.trim() ?? '';
        if (text) el.textContent = text;
        else el.remove();
      } catch {
        const el = view.querySelector<HTMLElement>(`[data-snippet-for="${item.seq}"]`);
        if (token === renderToken) el?.remove();
      }
    }),
  );
}

function setActiveRow(row: string | null): void {
  if (activeRow === row) return;
  activeRow = row;
  for (const tab of tabLinks) {
    if (tab.dataset.row === row) tab.setAttribute('aria-current', 'true');
    else tab.removeAttribute('aria-current');
  }
}

function setStatus(text: string): void {
  if (statusEl) statusEl.textContent = text;
}

function setBusy(busy: boolean): void {
  view.setAttribute('aria-busy', busy ? 'true' : 'false');
}

function setModeButtons(mode: Mode): void {
  for (const button of modeButtons) {
    button.setAttribute('aria-pressed', button.dataset.mode === mode ? 'true' : 'false');
  }
}

function loadingHtml(message: string): string {
  return `<div class="loading-state" role="status"><span class="loading-dot" aria-hidden="true"></span><span>${esc(message)}</span></div>`;
}

function errorHtml(message: string): string {
  return `<div class="state-box" role="alert">
    <h1 class="state-title">読み込みに失敗しました</h1>
    <p class="state-text">${esc(message)}</p>
    <div class="state-actions">
      <button type="button" class="btn-outline" data-retry>再試行</button>
      <a class="btn-outline" href="${esc(window.location.pathname)}" data-home-link>ホームへ戻る</a>
    </div>
  </div>`;
}

function emptyHtml(title: string, text: string, actions: string): string {
  return `<div class="state-box">
    <h1 class="state-title">${esc(title)}</h1>
    <p class="state-text">${esc(text)}</p>
    <div class="state-actions">${actions}</div>
  </div>`;
}

function rowName(row: string): string {
  return `${row}行`;
}

// ---------------------------------------------------------------------------
// Views

async function renderHome(token: number): Promise<void> {
  document.title = 'Supaidex — 日本語 国語辞典｜無料で引ける学習辞典';
  setActiveRow(null);
  setStatus(`全 ${compactCount(meta?.counts.sequences ?? 211900)} 語を収録`);
  const current = route;
  view.innerHTML = loadingHtml('今日の言葉を準備しています…');
  try {
    const m = await loadMeta();
    const now = new Date();
    const dayNumber = Math.floor(
      (Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(1970, 0, 1)) / 86400000,
    );
    const pool = m.pool;
    if (pool.length === 0) throw new Error('word pool is empty');
    const seq = pool[((dayNumber % pool.length) + pool.length) % pool.length]!;
    const entry = await loadEntry(seq);
    if (token !== renderToken) return;
    if (!entry) throw new Error('word-of-the-day entry missing');
    const primary = entry.r[0];
    const term = primary?.[0] ?? '';
    const reading = primary?.[1] ?? '';
    const flags = primary?.[2] ?? '';
    setActiveRow(rowFromReading(reading || term));
    document.title = `今日の言葉: ${term}${reading && reading !== term ? `（${reading}）` : ''} — Supaidex`;
    const dateText = new Intl.DateTimeFormat('ja-JP', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      weekday: 'short',
    }).format(now);
    const variants = entry.r.length > 1
      ? `<div class="entry-variants"><span class="entry-variants-label">別表記</span>${entry.r
          .map(
            (row, index) =>
              `<span class="entry-variant"><span class="entry-variant-term" lang="ja">${esc(row[0])}</span>${
                row[1] && row[1] !== row[0] ? `<span>（${esc(row[1])}）</span>` : ''
              }${
                row[2] && index > 0 ? `<span class="entry-variant-flag">${esc(row[2])}</span>` : ''
              }</span>`,
          )
          .join('')}</div>`
      : '';
    view.innerHTML = `<div class="view-head">
        <h1 class="view-title">今日の言葉</h1>
        <time class="wotd-date">${esc(dateText)}</time>
      </div>
      <article class="entry entry--wotd" aria-labelledby="wotd-term">
        <header class="entry-head">
          <div class="entry-title">
            <h2 id="wotd-term" class="entry-term" lang="ja">${esc(term)}</h2>
            ${reading && reading !== term ? `<p class="entry-reading" lang="ja">${esc(reading)}</p>` : ''}
            ${flags ? `<div class="entry-flags">${tagHtml(flags)}</div>` : ''}
          </div>
          ${variants}
        </header>
        <div class="entry-body">${entry.h}</div>
        <div class="wotd-actions">
          <a class="wotd-open" href="${esc(entryHref(seq, current))}" data-entry="${seq}">この項目を開く <span aria-hidden="true">→</span></a>
          <button type="button" class="btn-outline" data-random>おまかせで別のことば</button>
        </div>
      </article>
      <section class="home-picks" id="home-picks" aria-label="拾い読み">
        <div class="loading-state" role="status"><span class="loading-dot" aria-hidden="true"></span><span>拾い読みを準備しています…</span></div>
      </section>
      <section class="home-about" aria-label="この辞書について">
        <p class="m-0"><strong>収録内容</strong><br>全 ${compactCount(m.counts.sequences)} 語（${compactCount(m.counts.realRows)} 表記・読み、${compactCount(m.counts.senses)} 語義）と ${compactCount(m.counts.redirectRows)} 件の転送行。Jitendex ${esc(m.source.revision)} を基にした AI 生成の日本語定義です。</p>
        <p class="m-0"><strong>探し方</strong><br>漢字・かな・ローマ字で語句を検索できます（食べる / たべる / taberu）。活用した形も辞書形に戻して探します。語句の意味から探すときは「定義」に切り替えて2文字以上で検索してください。項目を開くと、同じ読みのことばや漢字からも言葉をたどれます。</p>
      </section>`;
    void loadHomePicks(token, dayNumber);
  } catch (error) {
    if (token !== renderToken) return;
    view.innerHTML = errorHtml(error instanceof Error ? error.message : 'ホームを表示できませんでした。');
  }
}

async function loadHomePicks(token: number, dayNumber: number): Promise<void> {
  try {
    const m = await loadMeta();
    const data = await fetchJSON<BrowseData>('browse.json');
    if (token !== renderToken) return;
    const container = document.getElementById('home-picks');
    if (!container) return;
    const rows = m.rowOrder;
    const picks: ResultItem[] = [];
    const used = new Set<number>();
    for (let i = 0; i < rows.length && picks.length < 6; i++) {
      const row = rows[(dayNumber + i * 3) % rows.length];
      if (!row) continue;
      const list = data.rows[row];
      if (!list || list.length === 0) continue;
      const start = (dayNumber * 7 + i * 5) % list.length;
      for (let offset = 0; offset < list.length && picks.length < 6; offset++) {
        const record = list[(start + offset) % list.length];
        if (!record || used.has(record[0])) continue;
        used.add(record[0]);
        picks.push({
          seq: record[0],
          term: record[1],
          reading: record[2],
          score: record[3],
          flags: record[4],
          rules: record[5],
          pos: record[6],
          short: record[7],
          redir: record[8],
          quality: 0,
        });
        break;
      }
    }
    if (picks.length === 0) {
      container.innerHTML = '';
      return;
    }
    const context: Route = { q: '', mode: 'word', row: null, entry: null };
    const popular: string[] = [];
    const popularSeen = new Set<number>();
    for (const row of rows) {
      const list = data.rows[row];
      if (!list) continue;
      for (const record of list.slice(0, 2)) {
        if (popularSeen.has(record[0])) continue;
        popularSeen.add(record[0]);
        popular.push(
          `<li><a class="popular-link" href="${esc(`${SITE_BASE}word/${record[0]}/`)}"><span class="popular-term" lang="ja">${esc(record[1])}</span>${
            record[2] && record[2] !== record[1]
              ? `<span class="popular-reading" lang="ja">${esc(record[2])}</span>`
              : ''
          }</a></li>`,
        );
        if (popular.length >= 20) break;
      }
      if (popular.length >= 20) break;
    }
    container.innerHTML = `<div class="home-picks-head">
        <h2 class="home-picks-title">拾い読み</h2>
        <span class="picks-note">気になる言葉を開いて、言葉の散歩へ</span>
      </div>
      ${resultListHtml(picks, context, { staticLinks: true })}
      <nav class="home-popular" aria-labelledby="home-popular-title">
        <div class="home-picks-head">
          <h2 id="home-popular-title" class="home-picks-title">主な言葉</h2>
          <span class="picks-note">気になる言葉から引いてみる</span>
        </div>
        <ul class="popular-list">${popular.join('')}</ul>
      </nav>`;
  } catch {
    if (token === renderToken) {
      const container = document.getElementById('home-picks');
      if (container) container.innerHTML = '';
    }
  }
}

function rowFromReading(reading: string): string | null {
  const key = normalizeWord(reading);
  const first = key[0];
  if (!first) return null;
  const map: Record<string, string> = {};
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
    for (const ch of chars) map[ch] = row;
  }
  return map[first] ?? null;
}

async function renderBrowse(row: string, token: number): Promise<void> {
  setActiveRow(row);
  document.title = `${rowName(row)}のことば — Supaidex`;
  setStatus(`${rowName(row)}のことば`);
  view.innerHTML = loadingHtml(`${rowName(row)}のことばを準備しています…`);
  try {
    const data = await fetchJSON<BrowseData>('browse.json');
    if (token !== renderToken) return;
    const items = data.rows[row] ?? [];
    const count = data.counts[row] ?? 0;
    const list = items.map((record) => ({
      seq: record[0],
      term: record[1],
      reading: record[2],
      score: record[3],
      flags: record[4],
      rules: record[5],
      pos: record[6],
      short: record[7],
      redir: record[8],
      quality: 0,
    }));
    view.innerHTML = `<div class="view-head">
        <h1 class="view-title">${esc(rowName(row))}のことば</h1>
        <span class="view-count">${compactCount(count)} 語</span>
      </div>
      <p class="view-note">読みが「${esc(row)}」で始まる語のうち、よく使われるものを抜粋しています。検索欄からは語句・読み・ローマ字で絞り込めます。</p>
      ${list.length ? resultListHtml(list, route) : emptyHtml('項目がありません', 'この行のことばが見つかりませんでした。', '')}`;
  } catch (error) {
    if (token !== renderToken) return;
    view.innerHTML = errorHtml(error instanceof Error ? error.message : '五十音データを表示できませんでした。');
  }
}

async function renderEntry(seq: number, token: number): Promise<void> {
  const from = route;
  setActiveRow(null);
  view.innerHTML = loadingHtml('項目を読み込んでいます…');
  setBusy(true);
  try {
    const entry = await loadEntry(seq);
    if (token !== renderToken) return;
    if (!entry) {
      document.title = '項目が見つかりません — Supaidex';
      view.innerHTML = emptyHtml(
        '項目が見つかりません',
        '指定された項目は辞書に存在しません。検索し直してください。',
        `<a class="btn-outline" href="${esc(routeUrl({ q: from.q, mode: from.mode, row: from.row, entry: null }))}" data-back-link>戻る</a>`,
      );
      return;
    }
    const primary = entry.r[0];
    if (!primary) throw new Error('entry has no rows');
    const [term, reading, flags] = primary;
    const primaryReading = reading || term;
    const matchedRow = entry.r.find((row) => normalizeWord(row[0]) === normalizeWord(from.q) || normalizeWord(row[1]) === normalizeWord(from.q));
    const headTerm = matchedRow?.[0] ?? term;
    const headReading = matchedRow?.[1] ?? reading;
    const headFlags = matchedRow?.[2] ?? flags;
    const rowActive = rowFromReading(primaryReading);
    setActiveRow(rowActive);
    document.title = `${headTerm}${headReading && headReading !== headTerm ? `（${headReading}）` : ''} — Supaidex`;
    const backTarget: Route = { q: from.q, mode: from.mode, row: from.row, entry: null };
    const backLabel = from.q
      ? '検索結果へ戻る'
      : from.row
        ? `${rowName(from.row)}へ戻る`
        : 'ホームへ戻る';
    const variants = entry.r.length > 1
      ? `<div class="entry-variants"><span class="entry-variants-label">別表記</span>${entry.r
          .map(
            (row, index) =>
              `<span class="entry-variant"><span class="entry-variant-term" lang="ja">${esc(row[0])}</span>${
                row[1] && row[1] !== row[0] ? `<span>（${esc(row[1])}）</span>` : ''
              }${row[2] && index > 0 ? `<span class="entry-variant-flag">${esc(row[2])}</span>` : ''}</span>`,
          )
          .join('')}</div>`
      : '';
    const exploreReading = headReading || headTerm;
    const kanji = [...new Set([...headTerm].filter((ch) => /[\u3400-\u9fff\u3005]/.test(ch)))].slice(0, 6);
    const exploreChips: string[] = [];
    if (exploreReading) {
      exploreChips.push(
        `<a class="explore-chip" href="?q=${encodeURIComponent(exploreReading)}" data-search-q="${esc(exploreReading)}">読み「${esc(exploreReading)}」で検索</a>`,
      );
    }
    for (const ch of kanji) {
      exploreChips.push(
        `<a class="explore-chip" href="?q=${encodeURIComponent(ch)}" data-search-q="${esc(ch)}">「${esc(ch)}」で始まる語</a>`,
      );
    }
    view.innerHTML = `<div class="entry-topbar">
        <a class="back-link" href="${esc(routeUrl(backTarget))}" data-back-link>
          <span aria-hidden="true">←</span> ${esc(backLabel)}
        </a>
        <div class="entry-tools">
          <button type="button" class="copy-btn" data-copy-link>
            <svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true"><rect x="4.5" y="4.5" width="7" height="7" stroke="currentColor" stroke-width="1.2"/><path d="M2.5 9.5v-7h7" stroke="currentColor" stroke-width="1.2"/></svg>
            <span>リンクをコピー</span>
          </button>
        </div>
      </div>
      <article class="entry" aria-labelledby="entry-term">
        <header class="entry-head">
          <div class="entry-title">
            <h1 id="entry-term" class="entry-term" lang="ja">${esc(headTerm)}</h1>
            ${headReading && headReading !== headTerm ? `<p class="entry-reading" lang="ja">${esc(headReading)}</p>` : ''}
            ${headFlags ? `<div class="entry-flags">${tagHtml(headFlags)}</div>` : ''}
          </div>
          ${variants}
        </header>
        <div class="entry-body">${entry.h}</div>
        <section class="entry-explore" aria-labelledby="explore-title">
          <div class="explore-head">
            <h2 id="explore-title" class="explore-title">この言葉から広がる</h2>
            <div class="explore-chips">${exploreChips.join('')}</div>
          </div>
          <div id="same-reading" class="related-block">
            <h3 class="subhead">同じ読みのことば</h3>
            <p class="related-empty">同じ読みのことばを探しています…</p>
          </div>
          <button type="button" class="btn-outline explore-again" data-random>おまかせで別のことばを開く</button>
        </section>
        <aside class="entry-ai-note" aria-label="注意">
          Supaidex は AI が生成した定義を使う非公式の学習用国語辞典です。内容には誤りや不足が含まれる場合があります。重要な判断には信頼できる国語辞典や原典を確認してください。
        </aside>
      </article>`;
    void loadSameReading(token, seq, exploreReading);
  } catch (error) {
    if (token !== renderToken) return;
    view.innerHTML = errorHtml(error instanceof Error ? error.message : '項目を読み込めませんでした。');
  } finally {
    if (token === renderToken) setBusy(false);
  }
}

async function loadSameReading(token: number, seq: number, reading: string): Promise<void> {
  const box = document.getElementById('same-reading');
  if (!box) return;
  const key = normalizeWord(reading);
  if (!key) {
    box.remove();
    return;
  }
  try {
    const records = await fetchExactKeyRecords(key);
    if (token !== renderToken) return;
    const liveBox = document.getElementById('same-reading');
    if (!liveBox) return;
    const map = new Map<number, ResultItem>();
    for (const record of records) {
      if (record[9] === 1) continue;
      const rseq = record[1];
      if (rseq === seq) continue;
      if (normalizeWord(record[3] || record[2]) !== key) continue;
      if (map.has(rseq)) continue;
      map.set(rseq, {
        seq: rseq,
        term: record[2],
        reading: record[3],
        score: record[4],
        flags: record[5],
        rules: record[6],
        pos: record[7],
        short: record[8],
        redir: record[9],
        quality: 0,
      });
    }
    const items = [...map.values()]
      .sort((a, b) => {
        const aStar = a.flags.includes('★') ? 0 : 1;
        const bStar = b.flags.includes('★') ? 0 : 1;
        if (a.score !== b.score) return b.score - a.score;
        if (aStar !== bStar) return aStar - bStar;
        if (a.term.length !== b.term.length) return a.term.length - b.term.length;
        return a.term < b.term ? -1 : a.term > b.term ? 1 : 0;
      })
      .slice(0, 6);
    if (items.length === 0) {
      liveBox.innerHTML = `<h3 class="subhead">同じ読みのことば</h3><p class="related-empty">ほかに同じ読みの登録はありません。</p>`;
      return;
    }
    const context: Route = { q: '', mode: 'word', row: null, entry: null };
    liveBox.innerHTML = `<div class="related-head">
        <h3 class="subhead">同じ読みのことば<span class="related-count">${compactCount(map.size)}語</span></h3>
        <a class="related-all" href="?q=${encodeURIComponent(reading)}" data-search-q="${esc(reading)}">読みで検索 <span aria-hidden="true">→</span></a>
      </div>
      ${resultListHtml(items, context)}`;
  } catch {
    if (token === renderToken) {
      const liveBox = document.getElementById('same-reading');
      if (liveBox) liveBox.remove();
    }
  }
}

async function renderSearch(token: number): Promise<void> {
  const q = route.q.trim();
  if (!q) {
    await renderHome(token);
    return;
  }
  const mode = route.mode;
  setModeButtons(mode);
  view.innerHTML = loadingHtml(mode === 'def' ? '定義索引を準備しています…' : '検索しています…');
  setBusy(true);
  try {
    if (mode === 'def') {
      const result = await searchDefinitions(q);
      if (token !== renderToken) return;
      if (result.status === 'short') {
        setActiveRow(null);
        document.title = `定義検索: ${q} — Supaidex`;
        view.innerHTML = `<div class="view-head">
            <h1 class="view-title">「<span lang="ja">${esc(q)}</span>」の定義検索</h1>
            <span class="view-count">定義検索</span>
          </div>
          ${emptyHtml(
            '検索語を2文字以上にしてください',
            '定義検索は、定義文に含まれる2文字以上の語（例：果物、食べる、天気）で使えます。1文字の語は「語句」検索で引いてください。',
            `<button type="button" class="btn-outline" data-switch-word>語句検索に切り替える</button>`,
          )}`;
        setStatus('定義検索は2文字以上');
        return;
      }
      if (result.status === 'empty') {
        setActiveRow(null);
        view.innerHTML = emptyHtml('検索語がありません', '調べたいことばを入力してください。', '');
        setStatus('全 211,900 語を収録');
        return;
      }
      lastResults = result.items;
      searchQuery = q;
      searchMode = 'def';
      resultLimit = 60;
      document.title = `定義検索: ${q} — Supaidex`;
      setActiveRow(null);
      const shown = result.items;
      setStatus(`${compactCount(result.total)} 語が定義文に一致`);
      view.innerHTML = `<div class="view-head">
          <h1 class="view-title">「<span lang="ja">${esc(q)}</span>」の定義検索</h1>
          <span class="view-count">${compactCount(result.total)} 語</span>
        </div>
        <p class="view-note">定義文・注記に検索語を含む語を、よく使われる順に表示しています（最大40語）。上位12語の定義は自動で読み込みます。</p>
        ${shown.length
          ? resultListHtml(shown, route, { placeholderSnippet: true, snippetLimit: 12 })
          : emptyHtml(
              '定義文に一致する語がありません',
              '別のことばに言い換えるか、「語句」検索で見出し語を探してください。',
              `<button type="button" class="btn-outline" data-switch-word>語句検索に切り替える</button>`,
            )}`;
      if (shown.length) void hydrateDefinitionSnippets(token, shown);
      return;
    }

    const result = await searchWords(q);
    if (token !== renderToken) return;
    lastResults = result.items;
    searchQuery = q;
    searchMode = 'word';
    resultLimit = 40;
    document.title = `「${q}」の検索結果 — Supaidex`;
    setActiveRow(activeRowFromQuery(q, result.items));
    setStatus(result.total > 0 ? `${compactCount(result.total)} 語一致` : '一致なし');
    const shown = result.items.slice(0, resultLimit);
    const noticeHtml = result.notices.length
      ? `<div class="search-notice" role="note">${result.notices.map((n) => `<span>${esc(n)}</span>`).join('')}</div>`
      : '';
    if (result.total === 0) {
      view.innerHTML = `<div class="view-head">
          <h1 class="view-title">「<span lang="ja">${esc(q)}</span>」の検索結果</h1>
          <span class="view-count">0 語</span>
        </div>
        ${noticeHtml}
        ${emptyHtml(
          '見つかりませんでした',
          '漢字・ひらがな・カタカナ・ローマ字で入力してください。活用した形（例：食べた）も辞書形に戻して探します。',
          `<button type="button" class="btn-outline" data-switch-def>定義で検索する</button>
           <button type="button" class="btn-outline" data-home-button>ホームへ戻る</button>`,
        )}`;
      return;
    }
    view.innerHTML = `<div class="view-head">
        <h1 class="view-title">「<span lang="ja">${esc(q)}</span>」の検索結果</h1>
        <span class="view-count">${compactCount(result.total)} 語</span>
      </div>
      ${noticeHtml}
      ${resultListHtml(shown, route)}
      ${result.total > shown.length ? `<div class="result-more"><button type="button" class="btn-outline" data-more-results>さらに表示（残り ${compactCount(result.total - shown.length)} 語）</button></div>` : ''}`;
  } catch (error) {
    if (token !== renderToken) return;
    view.innerHTML = errorHtml(error instanceof Error ? error.message : '検索に失敗しました。');
  } finally {
    if (token === renderToken) setBusy(false);
  }
}

function activeRowFromQuery(query: string, items: ResultItem[]): string | null {
  const norm = normalizeWord(query);
  const row = rowFromReading(norm);
  if (row) return row;
  for (const item of items) {
    const r = rowFromReading(item.reading || item.term);
    if (r) return r;
  }
  return null;
}

async function renderRoute(): Promise<void> {
  const token = ++renderToken;
  if (route.entry !== null) {
    await renderEntry(route.entry, token);
  } else if (route.q) {
    searchQuery = route.q;
    searchMode = route.mode;
    await renderSearch(token);
  } else if (route.row) {
    await renderBrowse(route.row, token);
  } else {
    await renderHome(token);
  }
}

// ---------------------------------------------------------------------------
// Navigation & events

function syncControls(): void {
  input.value = route.q;
  clearButton.hidden = route.q.length === 0;
  setModeButtons(route.mode);
}

function commitRoute(next: Route, push: boolean, syncInput = true): void {
  const url = routeUrl(next);
  if (push) window.history.pushState(null, '', url);
  else window.history.replaceState(null, '', url);
  route = next;
  if (syncInput) syncControls();
  else {
    clearButton.hidden = input.value.length === 0;
    setModeButtons(route.mode);
  }
  void renderRoute();
}

function navigateFromInput(): void {
  const value = input.value;
  clearButton.hidden = value.length === 0;
  const q = value.trim();
  if (!q) {
    commitRoute({ q: '', mode: route.mode, row: null, entry: null }, false, false);
    return;
  }
  commitRoute({ q, mode: route.mode, row: null, entry: null }, false, false);
}

function scheduleInputRender(): void {
  if (inputTimer !== null) window.clearTimeout(inputTimer);
  inputTimer = window.setTimeout(() => {
    inputTimer = null;
    if (isComposing) return;
    navigateFromInput();
  }, 70);
}

input.addEventListener('compositionstart', () => {
  isComposing = true;
});
input.addEventListener('compositionend', () => {
  isComposing = false;
  scheduleInputRender();
});
input.addEventListener('input', () => {
  clearButton.hidden = input.value.length === 0;
  if (isComposing) return;
  scheduleInputRender();
});
input.addEventListener('focus', showSearchAssist);
input.addEventListener('click', showSearchAssist);
document.addEventListener('focusin', (event) => {
  const target = event.target as Node | null;
  if (!searchAssist || !target) return;
  if (searchAssist.contains(target) || target === input) {
    searchAssist.hidden = false;
  } else {
    searchAssist.hidden = true;
  }
});
document.addEventListener('pointerdown', (event) => {
  if (!searchAssist) return;
  const target = event.target as Node | null;
  if (!target) return;
  if (searchAssist.contains(target) || target === input || input.contains(target)) {
    searchAssist.hidden = false;
  } else {
    searchAssist.hidden = true;
  }
});

function showSearchAssist(): void {
  if (searchAssist) searchAssist.hidden = false;
}
searchForm.addEventListener('submit', (event) => {
  event.preventDefault();
  if (inputTimer !== null) {
    window.clearTimeout(inputTimer);
    inputTimer = null;
  }
  navigateFromInput();
  if (searchMode === 'word' && lastResults.length > 0 && route.q) {
    // Enter opens the first result when one is available for the current query.
    if (lastResults[0] && searchQuery === route.q.trim()) {
      const item = lastResults[0];
      commitRoute({ ...route, entry: item.seq }, true, false);
    }
  }
});

clearButton.addEventListener('click', () => {
  input.value = '';
  clearButton.hidden = true;
  if (inputTimer !== null) {
    window.clearTimeout(inputTimer);
    inputTimer = null;
  }
  commitRoute({ q: '', mode: route.mode, row: null, entry: null }, true);
  input.focus();
});

for (const button of modeButtons) {
  button.addEventListener('click', () => {
    const mode: Mode = button.dataset.mode === 'def' ? 'def' : 'word';
    if (route.mode === mode) return;
    const next: Route = {
      q: route.q,
      mode,
      row: route.row,
      entry: route.q ? null : route.entry,
    };
    commitRoute(next, true);
    if (!next.q) input.focus();
  });
}

for (const tab of tabLinks) {
  tab.addEventListener('click', (event) => {
    event.preventDefault();
    const row = tab.dataset.row;
    if (!row) return;
    input.value = '';
    commitRoute({ q: '', mode: 'word', row, entry: null }, true);
  });
}

wordmark?.addEventListener('click', (event) => {
  event.preventDefault();
  input.value = '';
  commitRoute({ q: '', mode: 'word', row: null, entry: null }, true);
});
wotdNav?.addEventListener('click', () => {
  input.value = '';
  commitRoute({ q: '', mode: 'word', row: null, entry: null }, true);
  scrollToTop();
});

async function openRandom(): Promise<void> {
  try {
    const m = await loadMeta();
    if (m.pool.length === 0) return;
    let seq = m.pool[Math.floor(Math.random() * m.pool.length)]!;
    if (seq === route.entry && m.pool.length > 1) {
      seq = m.pool[(m.pool.indexOf(seq) + 1) % m.pool.length]!;
    }
    commitRoute({ ...route, entry: seq }, true, false);
    scrollToTop();
  } catch (error) {
    view.innerHTML = errorHtml(error instanceof Error ? error.message : 'おまかせ表示に失敗しました。');
  }
}
document.addEventListener('click', (event) => {
  const target = event.target as Element | null;
  if (!target) return;
  const randomTrigger = target.closest<HTMLElement>('[data-random]');
  if (randomTrigger) {
    event.preventDefault();
    void openRandom();
    return;
  }
  const anchor = target.closest<HTMLAnchorElement>('a');
  if (!anchor) {
    const retry = target.closest<HTMLButtonElement>('[data-retry]');
    if (retry) {
      void renderRoute();
      return;
    }
    const more = target.closest<HTMLButtonElement>('[data-more-results]');
    if (more) {
      resultLimit += 40;
      const shown = lastResults.slice(0, resultLimit);
      const listEl = view.querySelector('.result-list');
      const moreWrap = more.parentElement;
      if (listEl) {
        listEl.innerHTML = shown.map((item) => resultRowHtml(item, route)).join('');
      }
      if (moreWrap) {
        if (lastResults.length > shown.length) {
          more.textContent = `さらに表示（残り ${compactCount(lastResults.length - shown.length)} 語）`;
        } else {
          moreWrap.remove();
        }
      }
      return;
    }
    const switchWord = target.closest<HTMLButtonElement>('[data-switch-word]');
    if (switchWord) {
      commitRoute({ ...route, mode: 'word' }, true);
      return;
    }
    const switchDef = target.closest<HTMLButtonElement>('[data-switch-def]');
    if (switchDef) {
      commitRoute({ ...route, mode: 'def' }, true);
      return;
    }
    const homeBtn = target.closest<HTMLButtonElement>('[data-home-button]');
    if (homeBtn) {
      input.value = '';
      commitRoute({ q: '', mode: 'word', row: null, entry: null }, true);
      return;
    }
    const copyBtn = target.closest<HTMLButtonElement>('[data-copy-link]');
    if (copyBtn) {
      void copyCurrentLink(copyBtn);
    }
    return;
  }

  // Explore links (reading / kanji / search suggestions).
  const searchQ = anchor.dataset.searchQ;
  if (searchQ !== undefined) {
    event.preventDefault();
    input.value = searchQ;
    clearButton.hidden = searchQ.length === 0;
    if (searchAssist) searchAssist.hidden = true;
    commitRoute({ q: searchQ, mode: 'word', row: null, entry: null }, true, false);
    scrollToTop();
    return;
  }

  // Entry links.
  const entryAttr = anchor.dataset.entry;
  if (entryAttr) {
    event.preventDefault();
    const seq = Number(entryAttr);
    if (!Number.isFinite(seq)) return;
    const next: Route = { q: '', mode: 'word', row: null, entry: seq };
    // The anchor carries its return context (search query / mode / kana row).
    const href = anchor.getAttribute('href') ?? '';
    if (href.startsWith('?')) {
      const parsed = new URLSearchParams(href.slice(1));
      const parsedEntry = parsed.get('entry');
      next.q = parsed.get('q') ?? '';
      next.mode = parsed.get('mode') === 'def' ? 'def' : 'word';
      next.row = parsed.get('row');
      next.entry = parsedEntry && /^\d+$/.test(parsedEntry) ? Number(parsedEntry) : seq;
    }
    commitRoute(next, true, false);
    scrollToTop();
    return;
  }

  // In-entry xref links and back links.
  const href = anchor.getAttribute('href') ?? '';
  if (href.startsWith('?') && anchor.classList.contains('dict-link')) {
    event.preventDefault();
    const parsed = new URLSearchParams(href.slice(1));
    if (parsed.has('entry')) {
      const seq = Number(parsed.get('entry'));
      if (Number.isFinite(seq)) {
        commitRoute({ ...route, entry: seq }, true, false);
        scrollToTop();
      }
    } else if (parsed.has('q')) {
      const q = parsed.get('q') ?? '';
      input.value = q;
      commitRoute({ q, mode: 'word', row: null, entry: null }, true, false);
      scrollToTop();
    }
    return;
  }
  if (anchor.hasAttribute('data-back-link')) {
    event.preventDefault();
    const hrefAttr = anchor.getAttribute('href') ?? '';
    if (hrefAttr.startsWith('?')) {
      const parsed = new URLSearchParams(hrefAttr.slice(1));
      const q = parsed.get('q') ?? '';
      input.value = q;
      commitRoute(
        {
          q,
          mode: parsed.get('mode') === 'def' ? 'def' : 'word',
          row: parsed.get('row'),
          entry: null,
        },
        true,
        false,
      );
    }
    return;
  }
  if (anchor.hasAttribute('data-home-link')) {
    event.preventDefault();
    input.value = '';
    commitRoute({ q: '', mode: 'word', row: null, entry: null }, true);
  }
});

// Prefetch entry details on hover/focus to make clicks instant.
document.addEventListener('pointerover', (event) => {
  const target = event.target as Element | null;
  const anchor = target?.closest<HTMLAnchorElement>('a[data-entry]');
  if (anchor?.dataset.entry) {
    const seq = Number(anchor.dataset.entry);
    if (Number.isFinite(seq)) prefetchEntry(seq);
  }
});
document.addEventListener('focusin', (event) => {
  const target = event.target as Element | null;
  const anchor = target?.closest<HTMLAnchorElement>('a[data-entry]');
  if (anchor?.dataset.entry) {
    const seq = Number(anchor.dataset.entry);
    if (Number.isFinite(seq)) prefetchEntry(seq);
  }
});

async function copyCurrentLink(button: HTMLButtonElement): Promise<void> {
  const label = button.querySelector('span');
  const text = window.location.href;
  try {
    await navigator.clipboard.writeText(text);
    if (label) label.textContent = 'コピーしました';
  } catch {
    // Clipboard API can fail on insecure contexts or denied permission.
    if (label) label.textContent = 'URL をコピーできません';
  }
  window.setTimeout(() => {
    if (label) label.textContent = 'リンクをコピー';
  }, 1800);
}

document.addEventListener('keydown', (event) => {
  if (event.key === '/' && !event.metaKey && !event.ctrlKey && !event.altKey) {
    const target = event.target as HTMLElement | null;
    const tag = target?.tagName ?? '';
    if (!['INPUT', 'TEXTAREA', 'SELECT'].includes(tag) && !target?.isContentEditable) {
      event.preventDefault();
      input.focus();
      input.select();
    }
  }
  if (event.key === 'Escape' && document.activeElement === input && input.value.length > 0) {
    event.preventDefault();
    input.value = '';
    clearButton.hidden = true;
    if (inputTimer !== null) {
      window.clearTimeout(inputTimer);
      inputTimer = null;
    }
    commitRoute({ q: '', mode: route.mode, row: null, entry: null }, false, false);
  }
});

window.addEventListener('popstate', () => {
  route = parseRoute();
  syncControls();
  void renderRoute();
});

// ---------------------------------------------------------------------------
// Boot

function syncPlaceholder(): void {
  input.placeholder = window.matchMedia('(min-width: 640px)').matches
    ? 'ことば・読み・ローマ字で検索（例：食べる / たべる / taberu）'
    : 'ことば・読み・ローマ字で検索';
}

async function boot(): Promise<void> {
  syncPlaceholder();
  const placeholderMedia = window.matchMedia('(min-width: 640px)');
  placeholderMedia.addEventListener('change', syncPlaceholder);
  // Prefetch search manifest immediately in parallel with metadata.
  void loadManifest().catch(() => undefined);
  try {
    const m = await loadMeta();
    for (const node of document.querySelectorAll<HTMLElement>('[data-count]')) {
      const key = node.dataset.count as keyof Meta['counts'] | undefined;
      if (key && typeof m.counts[key] === 'number') {
        node.textContent = compactCount(m.counts[key]);
      }
    }
    const revision = document.querySelector<HTMLElement>('[data-revision]');
    if (revision) {
      revision.textContent = `Jitendex ${m.source.revision} ベース / リビジョン ${m.revision}`;
    }
  } catch (error) {
    view.innerHTML = errorHtml(error instanceof Error ? error.message : '辞書データを読み込めませんでした。');
    setBusy(false);
    return;
  }
  for (const tab of tabLinks) {
    const row = tab.dataset.row ?? '';
    const count = meta?.rowCounts[row];
    if (count !== undefined) {
      tab.setAttribute('aria-label', `${row}行のことば（${compactCount(count)}語）`);
      tab.title = `${row}行（${compactCount(count)}語）`;
    }
  }
  syncControls();
  await renderRoute();
}

void boot();
