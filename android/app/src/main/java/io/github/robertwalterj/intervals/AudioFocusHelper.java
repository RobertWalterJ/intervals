package io.github.robertwalterj.intervals;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;

/**
 * Takes transient audio focus around a cue so podcasts and audiobooks pause (and resume by themselves),
 * or music ducks. Releases it after the requested time. Overlapping requests share one focus and extend it.
 */
final class AudioFocusHelper {
    private final AudioManager am;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private AudioFocusRequest req;
    private boolean duck;
    private long releaseAtUp = 0;
    private final Runnable releaser = new Runnable() { @Override public void run() { abandon(); } };

    private static AudioFocusHelper shared;

    static synchronized AudioFocusHelper get(Context ctx) {
        if (shared == null) shared = new AudioFocusHelper(ctx);
        return shared;
    }

    private AudioFocusHelper(Context ctx) {
        am = (AudioManager) ctx.getApplicationContext().getSystemService(Context.AUDIO_SERVICE);
    }

    synchronized boolean request(boolean duckMode, long durationMs) {
        if (am == null) return false;
        long dur = Math.max(200, Math.min(durationMs, 15000));
        long until = SystemClock.uptimeMillis() + dur;
        // A pause request outranks a duck request that is already held.
        if (req != null && (duck == duckMode || duck == false)) {
            if (until > releaseAtUp) { releaseAtUp = until; handler.removeCallbacks(releaser); handler.postAtTime(releaser, until); }
            return true;
        }
        if (req != null) abandon();
        AudioAttributes attrs = new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
            .build();
        AudioFocusRequest r = new AudioFocusRequest.Builder(duckMode ? AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK : AudioManager.AUDIOFOCUS_GAIN_TRANSIENT)
            .setAudioAttributes(attrs)
            .setOnAudioFocusChangeListener(new AudioManager.OnAudioFocusChangeListener() { @Override public void onAudioFocusChange(int change) {} }, handler)
            .build();
        int res = am.requestAudioFocus(r);
        if (res != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) return false;
        req = r; duck = duckMode; releaseAtUp = until;
        handler.removeCallbacks(releaser);
        handler.postAtTime(releaser, until);
        return true;
    }

    synchronized void abandon() {
        handler.removeCallbacks(releaser);
        if (am != null && req != null) { try { am.abandonAudioFocusRequest(req); } catch (Exception ignored) {} }
        req = null; releaseAtUp = 0;
    }
}
