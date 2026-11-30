<script lang="ts">
  import Fidel from '../components/Fidel.svelte';
  import { coloring } from '../lib/stores.svelte';
  import type { Meta } from '../lib/types';

  let meta = $state<Meta | undefined>();
  fetch(`${import.meta.env.BASE_URL}data/meta.json`)
    .then((r) => r.json())
    .then((m) => (meta = m));

  const LEGEND = [
    { legs: 0, label: 'no legs', row: 'ረሩሪራሬርሮ' },
    { legs: 1, label: '1 leg', row: 'ነኑኒናኔንኖ' },
    { legs: 2, label: '2 legs', row: 'ለሉሊላሌልሎ' },
    { legs: 3, label: '3 legs', row: 'ሐሑሒሓሔሕሖ' },
  ];
  const VOWELS = ['ä', 'u', 'i', 'a', 'e', 'ɨ', 'o'];

  const LINKS: Record<string, string> = {
    wikt: 'https://en.wiktionary.org/wiki/Category:Tigrinya_language',
    gatitos: 'https://huggingface.co/datasets/google/smol',
    panlex: 'https://panlex.org/',
    tatoeba: 'https://tatoeba.org/',
    tico: 'https://tico-19.github.io/',
    nllb: 'https://opus.nlpl.eu/NLLB/corpus/version/NLLB',
  };
</script>

<header class="bar">
  <a class="back" href="#/" aria-label="Back to search">←</a>
  <h1>About</h1>
</header>

<main>
  <section>
    <h2>Settings</h2>
    <label class="toggle">
      <input type="checkbox" bind:checked={coloring.value} />
      Color Ge’ez letters by legs and vowel
    </label>
  </section>

  <section>
    <h2>Letter colors</h2>
    <p>
      The hue tells how many legs the letter family has; the shade tells the vowel order (lightest
      for <i>o</i>).
    </p>
    <table class="legend">
      <thead>
        <tr>
          <th></th>
          {#each VOWELS as v (v)}<th>{v}</th>{/each}
        </tr>
      </thead>
      <tbody>
        {#each LEGEND as row (row.legs)}
          <tr>
            <th>{row.label}</th>
            {#each Array.from(row.row) as ch, i (i)}<td><Fidel text={ch} /></td>{/each}
          </tr>
        {/each}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Data</h2>
    {#if meta}
      <p>{meta.entries.toLocaleString()} entries, {meta.withExamples.toLocaleString()} with examples.</p>
      <ul>
        {#each Object.entries(meta.sources) as [key, s] (key)}
          <li>
            {#if LINKS[key]}<a href={LINKS[key]} target="_blank" rel="noopener">{s.name}</a
              >{:else}{s.name}{/if} — {s.entries.toLocaleString()} entries
          </li>
        {/each}
      </ul>
    {/if}
    <p>
      The dictionary data is released under CC BY-SA 4.0. PanLex data: Kamholz, Pool & Colowick (2014), PanLex: Building a Resource for Panlingual Lexical Translation, LREC. Example sentences from parallel corpora
      are matched automatically and may be imprecise. Romanization and IPA are generated from the
      script when the source gives none; gemination is then not shown.
    </p>
    <p>
      Word pronunciations are synthesized with Meta’s <a
        href="https://huggingface.co/facebook/mms-tts-tir"
        target="_blank"
        rel="noopener">MMS-TTS Tigrinya</a
      > voice (Pratap et al., 2023, <i>Scaling Speech Technology to 1,000+ Languages</i>) and are
      licensed CC BY-NC 4.0, for non-commercial use only. The voice is synthetic and may mispronounce
      words.
    </p>
    <p>
      Works offline once loaded. <a
        href="https://github.com/emanuelemessina/tigrinya-dict"
        target="_blank"
        rel="noopener">Source code</a
      > (MIT).
    </p>
  </section>
</main>

<style>
  .bar {
    position: sticky;
    top: 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.4rem 0.5rem;
    padding-top: max(0.4rem, env(safe-area-inset-top));
    background: var(--bar);
    border-bottom: 1px solid var(--line);
  }
  .back {
    color: var(--fg);
    font-size: 1.5rem;
    padding: 0.2rem 0.6rem;
    text-decoration: none;
  }
  h1 {
    margin: 0;
    font-size: 1.1rem;
  }
  section {
    padding: 0.5rem 1.1rem;
    line-height: 1.5;
  }
  h2 {
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }
  .toggle {
    display: flex;
    gap: 0.6rem;
    align-items: center;
    cursor: pointer;
  }
  .toggle input {
    width: 1.2rem;
    height: 1.2rem;
    accent-color: var(--accent);
  }
  .legend {
    border-collapse: collapse;
  }
  .legend th {
    font-weight: 400;
    color: var(--muted);
    font-size: 0.85rem;
    text-align: left;
    padding-right: 0.6rem;
  }
  .legend thead th {
    text-align: center;
  }
  .legend td {
    font-size: 1.6rem;
    text-align: center;
    padding: 0 0.3rem;
  }
  a {
    color: var(--accent);
  }
</style>
