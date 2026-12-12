package io.github.robertwalterj.intervals;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.os.Build;
import androidx.core.app.NotificationCompat;
import org.json.JSONArray;
import org.json.JSONObject;

/** Channels and the workout card, shared by the foreground service and the test card. */
final class CardNotifier {
    // "workout2": the first channel was created as low importance, which Android and
    // Samsung hide from the lock screen as a silent notification. A channel's importance
    // cannot be raised after creation, so the card moved to a new channel.
    static final String CH_WORKOUT = "workout2";
    static final String CH_CHANGES = "changes";
    static final String ACTION_CARD = "io.github.robertwalterj.intervals.CARD_ACTION";

    private CardNotifier() {}

    static void ensureChannels(Context ctx) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = ctx.getSystemService(NotificationManager.class);
        if (nm == null) return;
        NotificationChannel w = new NotificationChannel(CH_WORKOUT, "Workout card", NotificationManager.IMPORTANCE_DEFAULT);
        w.setDescription("The live workout card on the lock screen");
        w.setShowBadge(false);
        w.setSound(null, null);
        w.enableVibration(false);
        w.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        nm.createNotificationChannel(w);
        try { nm.deleteNotificationChannel("workout"); } catch (Exception ignored) {}
        NotificationChannel c = new NotificationChannel(CH_CHANGES, "Interval changes", NotificationManager.IMPORTANCE_HIGH);
        c.setDescription("A short banner at each interval change");
        c.setShowBadge(false);
        c.setSound(null, null);
        c.enableVibration(false); // the app vibrates by itself, with the pattern for each activity
        c.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        nm.createNotificationChannel(c);
    }

    /** Card buttons that open the app instead of acting in the background. */
    static final java.util.Set<String> OPEN_ACTIONS = java.util.Collections.singleton("end");
    static final String EXTRA_ACTION = "io.github.robertwalterj.intervals.CARD_OPEN_ACTION";

    static PendingIntent openApp(Context ctx) { return openApp(ctx, null, 0); }

    /** Opens the app; with an action id, MainActivity hands it to the page as an "action" event. */
    static PendingIntent openApp(Context ctx, String action, int code) {
        Intent i = ctx.getPackageManager().getLaunchIntentForPackage(ctx.getPackageName());
        if (i == null) i = new Intent();
        i.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
        if (action != null) {
            i.setAction(ACTION_CARD + ".open." + action); // a distinct action keeps this PendingIntent apart from the plain open
            i.putExtra(EXTRA_ACTION, action);
        }
        return PendingIntent.getActivity(ctx, code, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    static int parseColor(String s, int fallback) {
        try { return Color.parseColor(s); } catch (Exception e) { return fallback; }
    }

    /** Builds the ongoing card from {title, text, endsAt, color, paused, progress, actions:[{id,title}]}. */
    static Notification build(Context ctx, JSONObject o) {
        String title = o.optString("title", "Intervals");
        String text = o.optString("text", "");
        long endsAt = o.optLong("endsAt", 0);
        boolean paused = o.optBoolean("paused", false);
        int progress = o.optInt("progress", -1);
        int color = parseColor(o.optString("color", "#FF4B1F"), 0xFFFF4B1F);

        NotificationCompat.Builder b = new NotificationCompat.Builder(ctx, CH_WORKOUT)
            .setSmallIcon(R.drawable.ic_stat_strip)
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(new NotificationCompat.BigTextStyle().bigText(text))
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setSilent(true)
            .setLocalOnly(false)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .setCategory(NotificationCompat.CATEGORY_WORKOUT)
            .setColor(color)
            .setColorized(true)
            .setContentIntent(openApp(ctx));

        long now = System.currentTimeMillis();
        if (!paused && endsAt > now) {
            b.setUsesChronometer(true).setChronometerCountDown(true).setWhen(endsAt).setShowWhen(true);
        } else {
            b.setShowWhen(false);
        }
        if (progress >= 0) b.setProgress(100, Math.min(100, progress), false);

        JSONArray acts = o.optJSONArray("actions");
        if (acts != null) {
            for (int i = 0; i < acts.length() && i < 3; i++) {
                JSONObject a = acts.optJSONObject(i);
                if (a == null) continue;
                String id = a.optString("id");
                PendingIntent pi;
                if (OPEN_ACTIONS.contains(id)) {
                    // End opens the app and asks there, so a stray tap in a pocket never ends a workout.
                    // Android 12+ blocks starting an activity from a broadcast, so this is an activity intent.
                    pi = openApp(ctx, id, 100 + i);
                } else {
                    Intent in = new Intent(ctx, ActionReceiver.class).setAction(ACTION_CARD + "." + id).putExtra("id", id);
                    pi = PendingIntent.getBroadcast(ctx, 100 + i, in, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
                }
                b.addAction(0, a.optString("title", a.optString("id")), pi);
            }
        }
        return b.build();
    }
}
