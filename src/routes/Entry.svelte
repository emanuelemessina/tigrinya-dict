<script lang="ts">
  import Fidel from '../components/Fidel.svelte';
  import SpeakButton from '../components/SpeakButton.svelte';
  import { getEntry } from '../lib/search/client';
  import { remember } from '../lib/stores.svelte';
  import { tts } from '../lib/tts/speak.svelte';
  import type { Entry } from '../lib/types';

  let { id }: { id: number } = $props();

  let entry = $state<Entry | undefined>();
  let missing = $state(false);

  $effect(() => {
    const want = id;
    missing = false;
    getEntry(want).then((e) => {
      if (want !== id) return;
      entry = e;
      missing = !e;
      if (e) {
        remember(e.i);
        document.title = `${e.t} · Tigrinya–English Dictionary`;
      }
    });
  });

  const SOURCE_NAMES: Record<string, string> = {
    wikt: 'Wiktionary',
    gatitos: 'GATITOS',
    panlex: 'PanLex',
    tatoeba: 'Tatoeba',
    tico: 'TICO-19',
    nllb: 'NLLB',
    custom: 'contributors',
  };

  function back() {
    if (history.length > 1) history.back();
    else location.hash = '#/';
  }
</script>

<header class="bar">
  <button class="back" type="button" onclick={back} aria-label="Back">←</button>
</header>

<main>
  {#if entry}
    <article>
      <h1><Fidel text={entry.t} /></h1>
      <p class="pron">
        <SpeakButton text={entry.t} />
        <span class="rom">{entry.r}</span>
        <span class="ipa">/{entry.a}/</span>
        {#if entry.p}<span class="pos">{entry.p}</span>{/if}
      </p>

      <ol class="senses">
        {#each entry.s as sense, i (i)}
          <li>
            {sense.e.join('; ')}
            {#if sense.n}<span class="note">({sense.n})</span>{/if}
          </li>
        {/each}
      </ol>

      {#if entry.x?.length}
        <h2>Examples</h2>
        <ul class="examples">
          {#each entry.x as [ti, en, src], i (i)}
            <li>
              <p class="ex-ti" lang="ti">{ti}</p>
              <p class="ex-en">{en}</p>
              <p class="ex-src">{SOURCE_NAMES[src] ?? src}</p>
            </li>
          {/each}
        </ul>
      {/if}

      {#if tts.error}<p class="tts-error" role="alert">{tts.error}</p>{/if}

      <p class="credits">
        Sources: {entry.src.map((s) => SOURCE_NAMES[s] ?? s).join(', ')}.
        {#if !entry.src.includes('custom') && entry.a}Pronunciation may be generated automatically;
          gemination is not shown when the source does not mark it.{/if}
        The audio is a synthetic voice and may mispronounce words.
      </p>
    </article>
  {:else if missing}
    <p class="missing">Entry not found. <a href="#/">Back to search</a></p>
  {/if}
</main>

<style>
  .bar {
    position: sticky;
    top: 0;
    display: flex;
    padding: 0.4rem 0.5rem;
    padding-top: max(0.4rem, env(safe-area-inset-top));
    background: var(--bar);
    border-bottom: 1px solid var(--line);
  }
  .back {
    border: 0;
    background: none;
    color: var(--fg);
    font-size: 1.5rem;
    padding: 0.2rem 0.6rem;
    cursor: pointer;
  }
  article {
    padding: 1rem 1.1rem 2rem;
  }
  h1 {
    margin: 0;
    font-size: 3rem;
    font-weight: 400;
    line-height: 1.25;
  }
  .pron {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.4rem 0.9rem;
    margin: 0.4rem 0 1rem;
  }
  .rom {
    font-size: 1.2rem;
  }
  .ipa {
    color: var(--muted);
    font-family: 'Charis SIL', 'Doulos SIL', 'Gentium Plus', 'Segoe UI', sans-serif;
  }
  .pos {
    padding: 0.05rem 0.5rem;
    border-radius: 999px;
    background: var(--chip);
    font-size: 0.8rem;
    font-style: italic;
  }
  .senses {
    margin: 0;
    padding-left: 1.6rem;
    font-size: 1.1rem;
    line-height: 1.55;
  }
  .note {
    color: var(--muted);
    font-size: 0.9em;
  }
  h2 {
    margin: 1.6rem 0 0.4rem;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }
  .examples {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  .examples li {
    padding: 0.6rem 0;
    border-bottom: 1px solid var(--line);
  }
  .examples p {
    margin: 0;
  }
  .ex-ti {
    font-size: 1.15rem;
    line-height: 1.5;
  }
  .ex-en {
    margin-top: 0.15rem !important;
  }
  .ex-src {
    margin-top: 0.2rem !important;
    color: var(--muted);
    font-size: 0.75rem;
  }
  .tts-error {
    margin-top: 1rem;
    color: #b91c1c;
    font-size: 0.9rem;
  }
  .credits,
  .missing {
    margin-top: 1.5rem;
    color: var(--muted);
    font-size: 0.8rem;
    line-height: 1.5;
  }
  .missing {
    padding: 1rem;
    font-size: 1rem;
  }
</style>
