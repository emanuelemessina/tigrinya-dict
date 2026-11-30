import { compose, consonant, syllable } from './table';

/** Fold variant letters (ሠ→ሰ, ፀ→ጸ, ኀ→ሐ) and drop everything that is not Ge'ez. */
export function normGeez(text: string): string {
  let out = '';
  for (const ch of text) {
    const s = syllable(ch);
    if (!s) continue;
    const fold = consonant(s.c).fold;
    out += (fold && compose(fold, s.o, s.w)) || ch;
  }
  return out;
}

/**
 * Loose ASCII key for romanized search: lowercase, no diacritics or
 * apostrophes, ny→n, doubled letters collapsed. "Ts'eḥay" → "tsehay".
 */
export function romKey(text: string): string {
  return text
    .toLowerCase()
    .replace(/ɨ/g, 'i')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z]/g, '')
    .replace(/ny/g, 'n')
    .replace(/(.)\1+/g, '$1');
}
