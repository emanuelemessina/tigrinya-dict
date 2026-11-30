import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  base: '/tigrinya-dict/',
  plugins: [
    svelte(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.png'],
      manifest: {
        name: 'Tigrinya–English Dictionary',
        short_name: 'ትግርኛ Dict',
        description: 'Offline Tigrinya–English dictionary',
        theme_color: '#1f2937',
        background_color: '#ffffff',
        display: 'standalone',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,woff2,json}'],
        maximumFileSizeToCacheInBytes: 30 * 1024 * 1024,
        // Word audio clips are cached as they are played (~21 MB in all).
        runtimeCaching: [
          {
            urlPattern: ({ url }) => /\/audio\/[0-9a-f]+\.mp3$/.test(url.pathname),
            handler: 'CacheFirst',
            options: { cacheName: 'word-audio', expiration: { maxEntries: 10000 } },
          },
        ],
      },
    }),
  ],
  worker: { format: 'es' },
});
