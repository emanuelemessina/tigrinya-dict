import type { Entry, Hit, Mode } from '../types';
import SearchWorker from './worker?worker';

const worker = new SearchWorker();
const pending = new Map<number, { resolve: (v: unknown) => void; reject: (e: Error) => void }>();
let nextId = 0;

worker.onmessage = (ev: MessageEvent<{ id: number; result?: unknown; error?: string }>) => {
  const p = pending.get(ev.data.id);
  if (!p) return;
  pending.delete(ev.data.id);
  if (ev.data.error) p.reject(new Error(ev.data.error));
  else p.resolve(ev.data.result);
};

function call<T>(msg: Record<string, unknown>): Promise<T> {
  const id = nextId++;
  return new Promise<T>((resolve, reject) => {
    pending.set(id, { resolve: resolve as (v: unknown) => void, reject });
    worker.postMessage({ ...msg, id });
  });
}

export const searchEntries = (q: string, mode: Mode) => call<Hit[]>({ type: 'search', q, mode });

export const getEntries = (ids: number[]) => call<Entry[]>({ type: 'get', ids });

export const getEntry = (id: number) => getEntries([id]).then((r) => r[0] as Entry | undefined);
