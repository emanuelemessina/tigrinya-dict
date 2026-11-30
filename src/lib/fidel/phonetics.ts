import { consonant, syllable } from './table';

/** One consonant slot of a word; v = vowel order, or 0 for a vowelless 6th order. */
interface Seg {
  c: string;
  w: boolean;
  v: number;
}

const ROM_V = ['', 'e', 'u', 'i', 'a', 'é', 'i', 'o'];
const IPA_V = ['', 'ə', 'u', 'i', 'a', 'e', 'ɨ', 'o'];
const PUNCT: Record<string, string> = {
  '፡': ' ', '።': '.', '፣': ',', '፤': ';', '፥': ':', '፦': ':', '፧': '?', '፨': '¶',
};

/**
 * Split a word into segments and decide which 6th-order syllables get the
 * epenthetic vowel ɨ. Tigrinya allows at most one consonant between vowels
 * inside a word (gemination is not written, so it is ignored here).
 */
function segment(word: string[]): Seg[] {
  const segs: Seg[] = word.map((ch) => {
    const s = syllable(ch)!;
    // a labialized 6th order (ቍ) is pronounced with a rounded vowel
    const v = s.o === 6 && !s.w ? 0 : s.o;
    return { c: s.c, w: s.w, v };
  });
  if (segs.length === 0) return segs;
  // a word cannot start with a consonant cluster
  if (segs[0].v === 0) segs[0].v = 6;

  let run: number[] = [];
  const flush = (final: boolean) => {
    if (run.length >= 2) {
      if (final) {
        // keep the last consonant as coda, vocalize every second one before it
        for (let i = run.length - 2; i >= 0; i -= 2) segs[run[i]].v = 6;
      } else {
        // keep the first consonant as coda of the previous syllable
        for (let i = 1; i < run.length; i += 2) segs[run[i]].v = 6;
      }
    }
    run = [];
  };
  segs.forEach((s, i) => {
    if (s.v === 0) run.push(i);
    else flush(false);
  });
  flush(true);
  return segs;
}

function render(text: string, word: (segs: Seg[], out: string[]) => void): string {
  const out: string[] = [];
  let buf: string[] = [];
  const flush = () => {
    if (buf.length) word(segment(buf), out);
    buf = [];
  };
  for (const ch of text) {
    if (syllable(ch)) buf.push(ch);
    else {
      flush();
      out.push(PUNCT[ch] ?? ch);
    }
  }
  flush();
  return out.join('').replace(/ {2,}/g, ' ').replace(/ ([.,;:?])/g, '$1').trim();
}

/** Practical romanization, e.g. ሰላም → selam, ትግርኛ → tigriña. */
export function romanize(text: string): string {
  return render(text, (segs, out) => {
    segs.forEach((s, i) => {
      let c = consonant(s.c).rom;
      if (s.c === 'GLOTTAL' && i === 0) c = '';
      const w = s.w && s.v !== 6 ? 'w' : '';
      const v = s.w && s.v === 6 ? 'u' : ROM_V[s.v];
      out.push(c + w + v);
    });
  });
}

/** Broad IPA transcription (no gemination, no stress). */
export function toIpa(text: string): string {
  return render(text, (segs, out) => {
    for (const s of segs) out.push(consonant(s.c).ipa + (s.w ? 'ʷ' : '') + IPA_V[s.v]);
  });
}
