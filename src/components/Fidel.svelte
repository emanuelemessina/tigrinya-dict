<script lang="ts">
  import { coloring } from '../lib/fidel';

  let { text }: { text: string } = $props();

  const parts = $derived(
    Array.from(text, (ch) => {
      const c = coloring(ch);
      return { ch, l: c?.legs, o: c?.order };
    }),
  );
</script>

<span class="fidel" lang="ti"
  >{#each parts as p, i (i)}{#if p.l !== undefined}<span data-l={p.l} data-o={p.o}>{p.ch}</span
      >{:else}{p.ch}{/if}{/each}</span
>
