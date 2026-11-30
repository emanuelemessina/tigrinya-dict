import SYL from './syllables.json';
import CONS from './consonants.json';

export interface Syllable {
  /** consonant key, e.g. "S", "TH", "GLOTTAL" */
  c: string;
  /** vowel order 1..7 (ä u i a e ɨ o) */
  o: number;
  /** labialized (ʷ) */
  w: boolean;
}

export interface Consonant {
  rom: string;
  ipa: string;
  legs: number;
  fold?: string;
}

const table = SYL as unknown as Record<string, [string, number, number]>;
const cons = CONS as unknown as Record<string, Consonant>;

export function syllable(ch: string): Syllable | undefined {
  const t = table[ch];
  return t && { c: t[0], o: t[1], w: t[2] === 1 };
}

export function consonant(key: string): Consonant {
  return cons[key];
}

const reverse = new Map<string, string>();
for (const [ch, [c, o, w]] of Object.entries(table)) {
  const k = `${c}|${o}|${w}`;
  if (!reverse.has(k)) reverse.set(k, ch);
}

/** The syllable for a consonant/order/labialization, if Unicode has one. */
export function compose(c: string, o: number, w: boolean): string | undefined {
  return reverse.get(`${c}|${o}|${w ? 1 : 0}`);
}

const GEEZ_RE = /[ሀ-፿ⶀ-⷟꬀-꬯]/;
export const hasGeez = (s: string): boolean => GEEZ_RE.test(s);
