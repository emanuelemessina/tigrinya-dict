import { describe, expect, it } from 'vitest';
import type { RawEntry } from '../types';
import { buildIndex, search } from '.';

const raw: RawEntry[] = [
  { i: 0, t: 'ሰላም', p: 'n.', s: [{ e: ['peace'] }, { e: ['hello'] }], src: [] },
  { i: 1, t: 'ሰላምታ', p: 'n.', s: [{ e: ['greeting'] }], src: [] },
  { i: 2, t: 'ህድኣት', p: 'n.', s: [{ e: ['calm', 'peace of mind'] }], src: [] },
  { i: 3, t: 'በልዐ', p: 'v.', s: [{ e: ['to eat'] }], src: [] },
  { i: 4, t: 'ኣሰላሚ', p: 'n.', s: [{ e: ['peacemaker'] }], src: [] },
];
const index = buildIndex(raw);
const ids = (q: string, m: 'en' | 'rom' | 'geez') => search(index, q, m).map((h) => h.id);

describe('search', () => {
  it('Ge’ez: exact, then prefix, then substring', () => {
    expect(ids('ሰላም', 'geez')).toEqual([0, 1]);
    expect(ids('ሠላ', 'geez')).toEqual([0, 1, 4]);
  });
  it('romanized: loose key and typo fallback', () => {
    expect(ids('selam', 'rom')).toEqual([0, 1, 4]);
    expect(ids('selaam', 'rom')[0]).toBe(0);
    expect(ids('belae', 'rom')).toContain(3);
  });
  it('English: whole gloss first, then word, then prefix', () => {
    expect(ids('peace', 'en')).toEqual([0, 2, 4]);
    expect(ids('to eat', 'en')).toEqual([3]);
    expect(ids('eat', 'en')).toEqual([3]);
  });
  it('fills in romanization for result rows', () => {
    expect(search(index, 'ሰላምታ', 'geez')[0]).toMatchObject({ r: 'selamta', g: 'greeting' });
  });
});
