// Copies the PWA into www/ for Capacitor. The service worker is left out on purpose:
// the native app does not register one (index.html skips it when running natively).
import { cpSync, mkdirSync, rmSync, existsSync, readFileSync, writeFileSync } from 'node:fs';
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
// Move demonstrations (moves/*.webp and moves/*.mp4), when present.
if (existsSync(join(root, 'moves'))) cpSync(join(root, 'moves'), join(out, 'moves'), { recursive: true });
// Capacitor's JS runtime. The native bridge alone does not provide registerPlugin, so
// without this file every call from the page to Android fails. It is added to the app
// copy only; the web version on GitHub Pages never loads it.
cpSync(join(root, 'node_modules/@capacitor/core/dist/capacitor.js'), join(out, 'capacitor.js'));
const page = join(out, 'index.html');
const html = readFileSync(page, 'utf8');
const i = html.indexOf('<script');
if (i < 0) throw new Error('No <script> in index.html');
writeFileSync(page, html.slice(0, i) + '<script src="capacitor.js"></script>\n' + html.slice(i));
console.log('www/ ready (' + (files.length + 1) + ' files)');
