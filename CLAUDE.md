# intervals

Run and walk interval timer: presets, a workout builder, GPS-only distance, voice cues, route maps with elevation gain and a session history.

## Product direction

A simple coach on the phone: tell the user when to go, stop and change activity, and help them get better at it over time.

- The watch handles sensors. No heart rate pairing or other device integrations; Robert decided against them in December 2026 as clutter that duplicates his Garmin.
- Prefer fewer, better features. New features are opt-in and secondary to the workout itself (active energy is off by default and never the headline number).
- Where to invest instead: coaching quality (move demos, voice cues, a clean finish moment).

## PWA identity rules (shared origin)

This app shares `https://robertwalterj.github.io/` with all of Robert's other apps, so browser storage and Chrome install records are shared. Full rules: `PWA-IDENTITY-RULES.md` in `GPA Work - Claude Cowork\PWA Repos\`.

- Manifest `id` is unique and never the origin root: use `/<repo>/`. `scope` and `start_url` stay in this app's own folder, with no `#fragment`.
- Every cache, localStorage key and IndexedDB name carries this app's prefix.
- The service worker `activate` step deletes only caches with this app's prefix (beware overlapping prefixes). Never call global `caches.match()`; use `caches.open(OWN).then(c => c.match(req))`.
- Never serve `manifest.webmanifest` cache-first. Bump the cache name when the shell changes.
- Never edit a generated `docs/` by hand: fix the source and rebuild.
- Changing the id or scope makes Chrome treat this as a new app: tell Robert to uninstall and reinstall.
- If Chrome says "already installed" when it is not, add an in-page Install button (`beforeinstallprompt`) before anything drastic. Never suggest clearing site data for the whole origin without warning, because it resets every app's saved progress.

## Android build

The native app is Capacitor 8 wrapping the same `index.html` (everything native is gated on `window.Capacitor?.isNativePlatform?.()`, so the browser app must keep working unchanged). Own plugin `IntervalsNative` is Java in `android/app/src/main/java/io/github/robertwalterj/intervals/` (foreground workout service with GPS, card and interval timers; audio focus; updater; saveFile).

- Build locally: needs JDK 21 and the Android SDK (platform 36), `ANDROID_HOME` set. Run `npm ci`, `npm run sync`, then in `android/`: `VERSION_CODE=1 ./gradlew assembleDebug`. `www/` is generated, never edit it.
- versionName comes from `VERSION` in `sw.js`. Bump `VERSION` (and `APP_VERSION` in `index.html`) for every release. versionCode is `1000 + CI run number`.
- CI (`.github/workflows/android.yml`) builds and publishes a GitHub Release tagged `android-v<version>-build<code>`. The app reads that tag to decide whether an update exists.
- Signing: the repository secret `ANDROID_KEY_PASSWORD` is the keystore and key password. If `android/release.keystore.enc` is missing CI creates a keystore, encrypts it with openssl (AES-256-CBC, PBKDF2) and commits the encrypted file. Never commit a plain keystore (`*.keystore` is ignored). Losing the secret or the key means installed apps can no longer be updated.
- Native storage is separate from the browser's, so history moves through Settings, Backup.
- Never use em dashes in code, UI or docs.

