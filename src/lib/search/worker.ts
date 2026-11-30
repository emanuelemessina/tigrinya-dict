/// <reference lib="webworker" />
import type { RawEntry } from '../types';
import { buildIndex, search, type SearchIndex } from '.';

export type Request =
  | { id: number; type: 'search'; q: string; mode: 'en' | 'rom' | 'geez' }
  | { id: number; type: 'get'; ids: number[] };

let ready: Promise<SearchIndex> | undefined;

function load(): Promise<SearchIndex> {
  ready ??= fetch(`${import.meta.env.BASE_URL}data/dict.json`)
    .then((r) => r.json() as Promise<RawEntry[]>)
    .then(buildIndex);
  return ready;
}

self.onmessage = async (ev: MessageEvent<Request>) => {
  const req = ev.data;
  try {
    const index = await load();
    const result =
      req.type === 'search'
        ? search(index, req.q, req.mode)
        : req.ids.map((i) => index.byId.get(i)).filter(Boolean);
    self.postMessage({ id: req.id, result });
  } catch (err) {
    self.postMessage({ id: req.id, error: String(err) });
  }
};

load();
