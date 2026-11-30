<script lang="ts">
  import { useRegisterSW } from 'virtual:pwa-register/svelte';
  import About from './routes/About.svelte';
  import Entry from './routes/Entry.svelte';
  import Search from './routes/Search.svelte';
  import { router } from './lib/router.svelte';
  import { coloring } from './lib/stores.svelte';

  const { offlineReady } = useRegisterSW();
  let toast = $state(false);
  $effect(() => {
    if ($offlineReady) {
      toast = true;
      setTimeout(() => (toast = false), 3500);
    }
  });

  $effect(() => {
    document.documentElement.classList.toggle('nocolor', !coloring.value);
  });

  $effect(() => {
    if (router.route.name !== 'entry') document.title = 'Tigrinya–English Dictionary';
    window.scrollTo(0, 0);
  });
</script>

<div class="app">
  {#if router.route.name === 'entry'}
    {#key router.route.id}<Entry id={router.route.id} />{/key}
  {:else if router.route.name === 'about'}
    <About />
  {:else}
    <Search initial={router.route.q} />
  {/if}
</div>

{#if toast}
  <div class="toast" role="status">Ready to work offline</div>
{/if}

<style>
  .app {
    max-width: 640px;
    min-height: 100dvh;
    margin: 0 auto;
    background: var(--bg);
  }
  .toast {
    position: fixed;
    left: 50%;
    bottom: max(1rem, env(safe-area-inset-bottom));
    transform: translateX(-50%);
    padding: 0.5rem 1rem;
    border-radius: 999px;
    background: var(--fg);
    color: var(--bg);
    font-size: 0.9rem;
  }
</style>
