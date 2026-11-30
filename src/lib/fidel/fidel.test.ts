import { describe, expect, it } from 'vitest';
import { coloring, hasGeez, normGeez, romKey, romanize, toIpa } from '.';

describe('romanize', () => {
  it.each([
    ['ሰላም', 'selam'],
    ['ትግርኛ', 'tigriña'],
    ['ኣብ', 'ab'],
    ['ስእሊ', "si'li"],
    ['ብዙሕ', 'bizuḥ'],
    ['ቋንቋ', 'qwanqwa'],
    ['ጸሓይ', "ts'eḥay"],
    ['ሰላም፡ ዓለም።', 'selam ʿalem.'],
  ])('%s → %s', (ti, rom) => expect(romanize(ti)).toBe(rom));
});

describe('ipa', () => {
  it('uses ejectives and ɨ', () => {
    expect(toIpa('ትግርኛ')).toBe('tɨɡrɨɲa');
    expect(toIpa('ጠል')).toBe('tʼəl');
  });
});

describe('normalize', () => {
  it('folds variant letters', () => {
    expect(normGeez('ሠላም')).toBe('ሰላም');
    expect(normGeez('ፀሓይ!')).toBe('ጸሓይ');
  });
  it('builds a loose romanized key', () => {
    expect(romKey("Ts'eḥay")).toBe('tsehay');
    expect(romKey('tigrinya')).toBe(romKey('tigriña'));
    expect(romKey('selaam')).toBe('selam');
  });
  it('detects Ge’ez', () => {
    expect(hasGeez('abc ሰ')).toBe(true);
    expect(hasGeez('abc')).toBe(false);
  });
});

describe('coloring', () => {
  it('gives legs of the family and the vowel order', () => {
    expect(coloring('ሐ')).toEqual({ legs: 3, order: 1 });
    expect(coloring('ሖ')).toEqual({ legs: 3, order: 7 });
    expect(coloring('ረ')).toEqual({ legs: 0, order: 1 });
    expect(coloring('ነ')).toEqual({ legs: 1, order: 1 });
    expect(coloring('a')).toBeUndefined();
  });
});
