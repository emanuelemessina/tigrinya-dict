<script lang="ts">
  import { speak, tts } from '../lib/tts/speak.svelte';

  let { text, label = 'Play pronunciation' }: { text: string; label?: string } = $props();

  const busy = $derived(tts.busy === text);
  const playing = $derived(tts.playing === text);
</script>

<button
  class="speak"
  class:busy
  class:playing
  type="button"
  aria-label={playing ? 'Stop' : label}
  title={label}
  aria-busy={busy}
  onclick={() => speak(text)}
>
  <svg viewBox="0 0 24 24" width="1em" height="1em" aria-hidden="true">
    <path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor" />
    <path
      class="wave"
      d="M16 8.5a4.5 4.5 0 0 1 0 7M18.5 6a8 8 0 0 1 0 12"
      fill="none"
      stroke="currentColor"
      stroke-width="1.8"
      stroke-linecap="round"
    />
  </svg>
</button>

<style>
  .speak {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 2.2rem;
    height: 2.2rem;
    padding: 0 0.4rem;
    border: 0;
    border-radius: 999px;
    background: var(--chip);
    color: var(--fg);
    font-size: 1.15rem;
    cursor: pointer;
    vertical-align: middle;
    flex: none;
  }
  .speak:hover {
    color: var(--accent);
  }
  .playing {
    color: var(--accent);
  }
  .playing .wave {
    animation: pulse 0.8s ease-in-out infinite alternate;
  }
  .busy svg {
    animation: pulse 0.6s ease-in-out infinite alternate;
  }
  @keyframes pulse {
    to {
      opacity: 0.3;
    }
  }
</style>
