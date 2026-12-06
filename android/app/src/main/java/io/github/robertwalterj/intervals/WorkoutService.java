package io.github.robertwalterj.intervals;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.VibratorManager;
import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Foreground service for a running workout: holds the workout card, optional GPS, a partial wake lock,
 * and fires each interval change on time from native timers, even when the WebView is throttled.
 */
public class WorkoutService extends Service {
    static final String ACTION_START = "io.github.robertwalterj.intervals.START";
    static final String ACTION_STOP = "io.github.robertwalterj.intervals.STOP";
    static final int ID_CARD = 1001, ID_CHANGE = 1002, ID_DONE = 1003;
    private static final long WAKE_MAX_MS = 6L * 60 * 60 * 1000;

    static volatile WorkoutService running;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Object token = new Object();
    private PowerManager.WakeLock wake;
    private LocationHelper loc;
    private JSONObject card = new JSONObject();

    @Override public IBinder onBind(Intent intent) { return null; }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent == null || ACTION_STOP.equals(intent.getAction())) {
            teardown();
            stopSelf();
            return START_NOT_STICKY;
        }
        try { card = new JSONObject(intent.getStringExtra("card")); } catch (Exception e) { card = new JSONObject(); }
        boolean gps = intent.getBooleanExtra("gps", false);
        boolean gpsAllowed = intent.getBooleanExtra("gpsAllowed", false);
        CardNotifier.ensureChannels(this);
        try {
            Notification n = CardNotifier.build(this, card);
            if (Build.VERSION.SDK_INT >= 29) {
                // Android 14 refuses the location type without the location permission, so fall back to media playback.
                int type = gpsAllowed ? ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION : ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK;
                startForeground(ID_CARD, n, type);
            } else {
                startForeground(ID_CARD, n);
            }
        } catch (Exception e) {
            com.getcapacitor.JSObject js = new com.getcapacitor.JSObject();
            js.put("message", String.valueOf(e.getMessage()));
            IntervalsNativePlugin.emit("error", js);
            stopSelf();
            return START_NOT_STICKY;
        }
        running = this;
        acquireWake();
        if (gps && gpsAllowed) {
            if (loc == null) loc = new LocationHelper(this);
            loc.start();
        } else if (loc != null) {
            loc.stop();
        }
        return START_NOT_STICKY;
    }

    private void acquireWake() {
        try {
            if (wake == null) {
                PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
                wake = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "intervals:workout");
                wake.setReferenceCounted(false);
            }
            if (!wake.isHeld()) wake.acquire(WAKE_MAX_MS);
        } catch (Exception ignored) {}
    }

    void applyCard(JSONObject o) {
        card = o;
        try {
            NotificationManagerCompat.from(this).notify(ID_CARD, CardNotifier.build(this, o));
        } catch (SecurityException ignored) { /* notifications not allowed: the service keeps running */ }
    }

    /** Replaces every pending boundary with the given list: [{at, title, text, pattern:[ms...]}]. */
    void schedule(JSONArray list) {
        handler.removeCallbacksAndMessages(token);
        if (list == null) return;
        long nowWall = System.currentTimeMillis(), nowUp = SystemClock.uptimeMillis();
        for (int i = 0; i < list.length(); i++) {
            final JSONObject b = list.optJSONObject(i);
            if (b == null) continue;
            long delay = b.optLong("at", 0) - nowWall;
            if (delay < -500) continue; // already past
            handler.postAtTime(new Runnable() { @Override public void run() { fire(b); } }, token, nowUp + Math.max(0, delay));
            // Hold audio focus from the countdown to the end of the voice, even if the page's own timers are late.
            final long lead = b.optLong("focusLead", 0), dur = b.optLong("focusDur", 0);
            if (lead > 0) {
                final boolean duck = "duck".equals(b.optString("focusMode", "pause"));
                handler.postAtTime(new Runnable() { @Override public void run() { AudioFocusHelper.get(WorkoutService.this).request(duck, lead + dur); } },
                    token, nowUp + Math.max(0, delay - lead));
            }
        }
    }

    private void fire(JSONObject b) {
        JSONArray p = b.optJSONArray("pattern");
        if (p != null && p.length() > 0) vibrate(p);
        PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
        boolean watching = IntervalsNativePlugin.appVisible && pm != null && pm.isInteractive();
        if (watching) return; // the screen is on and the app is open: no banner needed
        try {
            NotificationCompat.Builder nb = new NotificationCompat.Builder(this, CardNotifier.CH_CHANGES)
                .setSmallIcon(R.drawable.ic_stat_strip)
                .setContentTitle(b.optString("title", "Intervals"))
                .setContentText(b.optString("text", ""))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_STATUS)
                .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
                .setColor(CardNotifier.parseColor(card.optString("color", "#FF4B1F"), 0xFFFF4B1F))
                .setTimeoutAfter(6000)
                .setAutoCancel(true)
                .setSilent(true)
                .setContentIntent(CardNotifier.openApp(this));
            NotificationManagerCompat.from(this).notify(ID_CHANGE, nb.build());
        } catch (SecurityException ignored) {}
    }

    @SuppressWarnings("deprecation")
    private void vibrate(JSONArray p) {
        try {
            long[] t = new long[p.length() + 1]; // createWaveform starts with a pause, navigator.vibrate starts with a buzz
            t[0] = 0;
            for (int i = 0; i < p.length(); i++) t[i + 1] = Math.max(0, p.optLong(i));
            Vibrator v;
            if (Build.VERSION.SDK_INT >= 31) {
                VibratorManager vm = (VibratorManager) getSystemService(Context.VIBRATOR_MANAGER_SERVICE);
                v = vm.getDefaultVibrator();
            } else {
                v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
            }
            if (v != null && v.hasVibrator()) v.vibrate(VibrationEffect.createWaveform(t, -1));
        } catch (Exception ignored) {}
    }

    void teardown() {
        handler.removeCallbacksAndMessages(token);
        if (loc != null) { loc.stop(); loc = null; }
        try { if (wake != null && wake.isHeld()) wake.release(); } catch (Exception ignored) {}
        running = null;
        try { stopForeground(STOP_FOREGROUND_REMOVE); } catch (Exception ignored) {}
        try {
            NotificationManager nm = getSystemService(NotificationManager.class);
            if (nm != null) { nm.cancel(ID_CARD); nm.cancel(ID_CHANGE); }
        } catch (Exception ignored) {}
    }

    @Override
    public void onDestroy() {
        teardown();
        super.onDestroy();
    }
}
