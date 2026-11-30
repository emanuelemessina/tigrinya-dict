<script lang="ts">
  import type { Mode } from '../lib/types';

  let {
    value = $bindable(''),
    mode,
    onToggle,
  }: { value: string; mode: Mode; onToggle: () => void } = $props();

  const LABELS: Record<Mode, string> = { en: 'EN', rom: 'TI', geez: 'ግዕዝ' };
  const TITLES: Record<Mode, string> = {
    en: 'Searching English. Tap to search romanized Tigrinya.',
    rom: 'Searching romanized Tigrinya. Tap to search English.',
    geez: 'Ge’ez input detected: searching Tigrinya headwords.',
  };
  const PLACEHOLDERS: Record<Mode, string> = {
    en: 'Search English…',
    rom: 'Search Tigrinya (selam, ts’ebuq…)',
    geez: 'ፈልጥ…',
  };

  let input: HTMLInputElement;
  export const focus = () => input?.focus();
</script>

<header class="bar">
  <button
    class="mode"
    class:auto={mode === 'geez'}
    type="button"
    title={TITLES[mode]}
    aria-label={TITLES[mode]}
    onclick={onToggle}>{LABELS[mode]}</button
  >
  <input
    bind:this={input}
    bind:value
    type="search"
    placeholder={PLACEHOLDERS[mode]}
    autocomplete="off"
    autocapitalize="off"
    spellcheck="false"
    enterkeyhint="search"
    aria-label="Search"
  />
  {#if value}
    <button class="clear" type="button" aria-label="Clear" onclick={() => ((value = ''), input.focus())}
      >✕</button
    >
  {/if}
  <a class="info" href="#/about" aria-label="About and settings">ⓘ</a>
</header>

<style>
  .bar {
    position: sticky;
    top: 0;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.6rem 0.75rem;
    padding-top: max(0.6rem, env(safe-area-inset-top));
    background: var(--bar);
    border-bottom: 1px solid var(--line);
  }
  .mode {
    flex: none;
    min-width: 3.2rem;
    height: 2.5rem;
    border: 1px solid var(--line);
    border-radius: 0.5rem;
    background: var(--chip);
    color: var(--fg);
    font-weight: 700;
    font-size: 0.95rem;
    cursor: pointer;
  }
  .mode.auto {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--on-accent);
  }
  input {
    flex: 1;
    min-width: 0;
    height: 2.5rem;
    padding: 0 0.75rem;
    border: 1px solid var(--line);
    border-radius: 0.5rem;
    background: var(--bg);
    color: var(--fg);
    font-size: 1.1rem;
  }
  input:focus {
    outline: 2px solid var(--accent);
    outline-offset: -1px;
  }
  input::-webkit-search-cancel-button {
    display: none;
  }
  .clear,
  .info {
    flex: none;
    border: 0;
    background: none;
    color: var(--muted);
    font-size: 1.15rem;
    padding: 0.25rem;
    cursor: pointer;
    text-decoration: none;
  }
  .clear {
    margin-left: -2.4rem;
    width: 2rem;
  }
</style>
