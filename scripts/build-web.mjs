// Copies the PWA into www/ for Capacitor. The service worker is left out on purpose:
// the native app does not register one (index.html skips it when running natively).
import { cpSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'www');
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });

const files = [
  'index.html', 'manifest.webmanifest',
  'icon.svg', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png', 'badge-96.png',
  'maplibre-gl.js', 'maplibre-gl.css'
];
for (const f of files) {
  const src = join(root, f);
  if (!existsSync(src)) throw new Error('Missing ' + f);
  cpSync(src, join(out, f));
}
console.log('www/ ready (' + files.length + ' files)');
