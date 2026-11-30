<script lang="ts">
  import { onMount } from 'svelte';
  import ResultRow from '../components/ResultRow.svelte';
  import SearchBar from '../components/SearchBar.svelte';
  import { hasGeez } from '../lib/fidel';
  import { replaceQuery } from '../lib/router.svelte';
  import { getEntries, searchEntries } from '../lib/search/client';
  import { glossLine } from '../lib/search';
  import { baseMode, recent } from '../lib/stores.svelte';
  import type { Hit, Mode } from '../lib/types';

  let { initial }: { initial: string } = $props();

  // svelte-ignore state_referenced_locally
  let query = $state(initial);
  let hits = $state<Hit[]>([]);
  let recentHits = $state<Hit[]>([]);
  let loading = $state(false);
  let bar: SearchBar;

  const mode: Mode = $derived(hasGeez(query) ? 'geez' : baseMode.value);

  let timer: ReturnType<typeof setTimeout>;
  let seq = 0;
  $effect(() => {
    const q = query.trim();
    const m = mode;
    replaceQuery(query);
    clearTimeout(timer);
    if (!q) {
      hits = [];
      return;
    }
    const mine = ++seq;
    loading = true;
    timer = setTimeout(async () => {
      const result = await searchEntries(q, m);
      if (mine === seq) {
        hits = result;
        loading = false;
      }
    }, 100);
  });

  onMount(async () => {
    if (!initial) bar.focus();
    const entries = await getEntries(recent.value);
    recentHits = entries.map((e) => ({ id: e.i, t: e.t, r: e.r, p: e.p, g: glossLine(e) }));
  });

  const toggle = () => {
    baseMode.value = baseMode.value === 'en' ? 'rom' : 'en';
    bar.focus();
  };
</script>

<SearchBar bind:this={bar} bind:value={query} {mode} onToggle={toggle} />

<main>
  {#if query.trim()}
    {#if hits.length}
      <ul class="results">
        {#each hits as hit (hit.id)}<ResultRow {hit} />{/each}
      </ul>
    {:else if !loading}
      <p class="empty">
        No results for “{query.trim()}”{#if mode !== 'geez'}
          — try <button class="link" type="button" onclick={toggle}
            >{mode === 'en' ? 'romanized Tigrinya' : 'English'}</button
          >{/if}.
      </p>
    {/if}
  {:else}
    {#if recentHits.length}
      <h2>Recent</h2>
      <ul class="results">
        {#each recentHits as hit (hit.id)}<ResultRow {hit} />{/each}
      </ul>
    {/if}
    <p class="hint">
      Type in Ge’ez (ትግርኛ), romanized Tigrinya, or English. The button on the left switches
      between <b>EN</b> and <b>TI</b> (romanized); Ge’ez input is detected automatically.
    </p>
  {/if}
</main>

<style>
  .results {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  h2 {
    margin: 0;
    padding: 0.9rem 1rem 0.3rem;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }
  .empty,
  .hint {
    padding: 1rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .link {
    border: 0;
    padding: 0;
    background: none;
    color: var(--accent);
    font: inherit;
    text-decoration: underline;
    cursor: pointer;
  }
</style>
