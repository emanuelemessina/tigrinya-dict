/** Entry as stored in public/data/dict.json (see tools/build.py). */
export interface RawEntry {
  i: number;
  t: string;
  p?: string;
  r?: string;
  a?: string;
  s: { e: string[]; n?: string }[];
  x?: [string, string, string][];
  src: string[];
}

/** Entry as used by the app, with romanization and IPA filled in. */
export interface Entry extends RawEntry {
  r: string;
  a: string;
}

export type Mode = 'en' | 'rom' | 'geez';

export interface Hit {
  id: number;
  t: string;
  r: string;
  p?: string;
  /** short gloss line for the result row */
  g: string;
}

export interface Meta {
  entries: number;
  withExamples: number;
  sources: Record<string, { name: string; entries: number }>;
}
