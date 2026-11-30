<script lang="ts">
  import { entryHref } from '../lib/router.svelte';
  import type { Hit } from '../lib/types';
  import Fidel from './Fidel.svelte';

  let { hit }: { hit: Hit } = $props();
</script>

<li>
  <a href={entryHref(hit.id)}>
    <div class="head">
      <span class="ti"><Fidel text={hit.t} /></span>
      <span class="rom">{hit.r}</span>
      {#if hit.p}<span class="pos">{hit.p}</span>{/if}
    </div>
    <div class="gloss">{hit.g}</div>
  </a>
</li>

<style>
  a {
    display: block;
    padding: 0.6rem 1rem;
    color: inherit;
    text-decoration: none;
    border-bottom: 1px solid var(--line);
  }
  a:hover,
  a:focus-visible {
    background: var(--hover);
  }
  .head {
    display: flex;
    align-items: baseline;
    gap: 0.6rem;
    min-width: 0;
  }
  .ti {
    font-size: 1.45rem;
    line-height: 1.3;
    flex: none;
    max-width: 60%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .rom {
    color: var(--muted);
    font-size: 0.95rem;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .pos {
    margin-left: auto;
    flex: none;
    color: var(--muted);
    font-size: 0.8rem;
    font-style: italic;
  }
  .gloss {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-size: 0.95rem;
  }
</style>
