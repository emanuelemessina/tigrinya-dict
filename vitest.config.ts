import { defineConfig } from 'vitest/config';

// vmThreads: the default pools fail to start under Node 26
export default defineConfig({ test: { include: ['src/**/*.test.ts'], pool: 'vmThreads' } });
