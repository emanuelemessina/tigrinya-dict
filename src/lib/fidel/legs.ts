import { consonant, syllable } from './table';

export interface Coloring {
  /** leg count of the letter family (0 = round letter) */
  legs: number;
  /** vowel order 1..7, sets the shade */
  order: number;
}

export function coloring(ch: string): Coloring | undefined {
  const s = syllable(ch);
  if (!s) return undefined;
  return { legs: consonant(s.c).legs, order: s.o };
}
