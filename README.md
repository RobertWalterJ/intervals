# Intervals

A run and walk interval timer that installs like an app and works offline. The design is athletic minimal: Archivo type, a monochrome base, vivid activity colours and an interval strip that draws each workout as a bar chart. Presets, a builder with steps and repeat blocks, time or distance targets, voice and beep cues, GPS-only distance, a route map with elevation gain for every session, and a history you can export as GPX.

Live at https://robertwalterj.github.io/intervals/

## Training moves

Besides run and walk steps, a workout can hold bodyweight strength, knee (ATG), mobility, stretch and yoga moves. Pick a type in the step editor, then a move from the list (grouped, with easier and harder options). Moves can carry their own rest, and repeat blocks make circuits with rest between rounds. A few ready-made sessions are in the presets. Demonstration clips go in `moves/<id>.webp` (still) and `moves/<id>.mp4` (muted loop); moves without a clip show a coloured tile.

## Install on Android

1. Open the link above in Chrome.
2. Tap Install on the card at the top of Workouts, or use the Chrome menu, then Install app.
3. Open Intervals from the home screen.

## Android app

A native Android build (Capacitor) lives beside the web app. It keeps GPS, the lock-screen countdown card and interval changes running with the screen off, and it pauses or lowers your podcast or music around each cue. The browser app is unchanged.

**Install the first time**

1. On the phone, open the latest release at https://github.com/RobertWalterJ/intervals/releases/latest in Chrome.
2. Download the `.apk` file.
3. Open it. Android asks once to allow Chrome to install apps: allow it. You can switch that permission back off afterwards.
4. Open Intervals, then Settings, then Set up, and allow location and notifications and set Battery to Unrestricted.

**Updates**

Every push to `main` that changes the app builds a signed APK and publishes it as a GitHub Release (tag `android-v<version>-build<number>`). The app checks the latest release when it opens and every 6 hours, and from Settings, Check for updates. When a newer build exists a card at the top of Workouts offers Update now. Android shows its own confirmation, then restarts the app. Updates never appear during a run. The first time, the app asks you to allow Intervals to install its own updates.

**Move your history from the browser**

In the browser app, Settings, Backup, Export backup. In the Android app, Settings, Backup, Import backup, and pick that file. It adds what is missing and never overwrites.

**One-time setup for the owner**

Add one repository secret: Settings, Secrets and variables, Actions, New repository secret, named `ANDROID_KEY_PASSWORD`, with a long random password. The first build creates the signing key, encrypts it with that password and commits `android/release.keystore.enc`. Keep the password somewhere safe: without it no future build can be signed to update the installed app. Then run the "Android app" workflow once (Actions, Run workflow).

## Update (browser app)

Change the files, then bump `VERSION` in `sw.js` (and `APP_VERSION` in `index.html`) so phones fetch a new shell cache. Open apps show an "Updated. Reload to use the new version" prompt.

## Files

- `index.html`: the whole app (markup, styles, script)
- `sw.js`: service worker, offline shell, font caching and a small tile cache
- `maplibre-gl.js`, `maplibre-gl.css`: MapLibre GL 4.7.1, self-hosted and loaded only when a map is shown
- `manifest.webmanifest`: install identity (id and scope are `/intervals/`)
- `icon.svg`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png`: app icons
- `.nojekyll`: tells GitHub Pages to serve files as they are
- `android/`, `capacitor.config.json`, `package.json`, `scripts/build-web.mjs`: the Android app (see above)
- `.github/workflows/android.yml`: builds and publishes the signed APK
- `CLAUDE.md`: notes for Claude sessions

Data is kept in localStorage under the `intervals:` prefix. Route tracks live in IndexedDB (`intervals-db`, store `tracks`). Base map tiles come from OpenFreeMap; climb comes from Open-Meteo's elevation API.
