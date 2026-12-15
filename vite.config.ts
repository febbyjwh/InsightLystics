import tailwind from '@tailwindcss/vite';
import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';

const apiTarget = process.env.INSIGHTLYTICS_API_TARGET || 'http://127.0.0.1:8000';

const proxy = {
  '/api': {
    target: apiTarget,
    changeOrigin: true,
    rewrite: (path: string) => path.replace(/^\/api/, ''),
  },
};

const host = process.env.FIGMA_PUBLIC_URL ? new URL(process.env.FIGMA_PUBLIC_URL).hostname : undefined;


export default defineConfig({
  root: 'frontend',
  plugins: [tailwind()],
  server: {
    host: '0.0.0.0',
    strictPort: true,
    allowedHosts: host ? [host] : [],
    proxy,
    fs: {
      allow: ['./frontend/', './node_modules/', './inly.png'].map(path => fileURLToPath(new URL(path, import.meta.url))),
    },
  },
  preview: { proxy },
});

