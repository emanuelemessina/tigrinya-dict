import { normGeez, romKey, romanize, toIpa } from '../fidel';
import type { Entry, Hit, Mode, RawEntry } from '../types';

export const MAX_RESULTS = 200;

interface Indexed {
  e: Entry;
  /** normalized Ge'ez headword */
  tk: string;
  /** loose romanized key */
  rk: string;
  /** lowercased glosses per sense, without "to " and parentheses */
  gl: string[][];
}

export interface SearchIndex {
  items: Indexed[];
  byId: Map<number, Entry>;
}

const cleanGloss = (g: string) =>
  g
    .toLowerCase()
    .replace(/\([^)]*\)/g, ' ')
    .replace(/^\s*to\s+/, '')
    .replace(/\s+/g, ' ')
    .trim();

export function buildIndex(raw: RawEntry[]): SearchIndex {
  const items: Indexed[] = raw.map((r) => {
    const e: Entry = { ...r, r: r.r ?? romanize(r.t), a: r.a ?? toIpa(r.t) };
    return { e, tk: normGeez(e.t), rk: romKey(e.r), gl: e.s.map((s) => s.e.map(cleanGloss)) };
  });
  return { items, byId: new Map(items.map((it) => [it.e.i, it.e])) };
}

export function glossLine(e: Entry, max = 3): string {
  return e.s
    .flatMap((s) => s.e)
    .slice(0, max)
    .join('; ');
}

const toHit = (e: Entry): Hit => ({ id: e.i, t: e.t, r: e.r, p: e.p, g: glossLine(e) });

/** exact < prefix < substring; Infinity when no match */
function stringScore(key: string, q: string): number {
  if (!q) return Infinity;
  if (key === q) return 0;
  if (key.startsWith(q)) return 1;
  if (key.includes(q)) return 2;
  return Infinity;
}

const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function englishScore(it: Indexed, q: string, word: RegExp, prefix: RegExp): number {
  let best = Infinity;
  it.gl.forEach((glosses, si) => {
    glosses.forEach((g, gi) => {
      let s: number;
      if (g === q) s = 0;
      else if (word.test(g)) s = 10 + Math.min(g.length / 10, 5);
      else if (prefix.test(g)) s = 20 + Math.min(g.length / 10, 5);
      else if (g.includes(q)) s = 30;
      else return;
      best = Math.min(best, s + si * 0.5 + gi * 0.05);
    });
  });
  return best;
}

export function levenshtein(a: string, b: string): number {
  const prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    let diag = prev[0];
    prev[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const tmp = prev[j];
      prev[j] = Math.min(prev[j] + 1, prev[j - 1] + 1, diag + (a[i - 1] === b[j - 1] ? 0 : 1));
      diag = tmp;
    }
  }
  return prev[b.length];
}

export function search(index: SearchIndex, query: string, mode: Mode): Hit[] {
  const scored: [number, Indexed][] = [];
  if (mode === 'geez') {
    const q = normGeez(query);
    for (const it of index.items) {
      const s = stringScore(it.tk, q);
      if (s < Infinity) scored.push([s, it]);
    }
  } else if (mode === 'rom') {
    const q = romKey(query);
    for (const it of index.items) {
      const s = stringScore(it.rk, q);
      if (s < Infinity) scored.push([s, it]);
    }
    if (scored.length < 5 && q.length >= 3) {
      const tol = q.length >= 6 ? 2 : 1;
      for (const it of index.items) {
        if (scored.some(([, x]) => x === it)) continue;
        const d = Math.min(levenshtein(q, it.rk), levenshtein(q, it.rk.slice(0, q.length)) + 0.5);
        if (d <= tol) scored.push([3 + d, it]);
      }
    }
  } else {
    const q = cleanGloss(query);
    if (q) {
      const word = new RegExp(`\\b${escapeRe(q)}\\b`);
      const prefix = new RegExp(`\\b${escapeRe(q)}`);
      for (const it of index.items) {
        const s = englishScore(it, q, word, prefix);
        if (s < Infinity) scored.push([s, it]);
      }
    }
  }
  scored.sort((a, b) => a[0] - b[0] || a[1].tk.length - b[1].tk.length || a[1].e.i - b[1].e.i);
  return scored.slice(0, MAX_RESULTS).map(([, it]) => toHit(it.e));
}
