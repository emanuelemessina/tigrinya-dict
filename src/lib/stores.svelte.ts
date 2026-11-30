/** Small persisted app state (localStorage). */

function persisted<T>(key: string, initial: T) {
  let value = $state<T>(initial);
  try {
    const raw = localStorage.getItem(key);
    if (raw !== null) value = JSON.parse(raw) as T;
  } catch {
    /* ignore corrupt storage */
  }
  return {
    get value() {
      return value;
    },
    set value(v: T) {
      value = v;
      localStorage.setItem(key, JSON.stringify(v));
    },
  };
}

/** Search mode chosen with the mode button (Ge'ez is detected automatically). */
export const baseMode = persisted<'en' | 'rom'>('mode', 'en');

/** Leg/vowel coloring of Ge'ez headwords. */
export const coloring = persisted<boolean>('coloring', true);

/** Recently opened entry ids, newest first. */
export const recent = persisted<number[]>('history', []);

export function remember(id: number) {
  recent.value = [id, ...recent.value.filter((x) => x !== id)].slice(0, 30);
}
