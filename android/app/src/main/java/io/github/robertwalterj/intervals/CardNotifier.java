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

    static PendingIntent openApp(Context ctx) {
        Intent i = ctx.getPackageManager().getLaunchIntentForPackage(ctx.getPackageName());
        if (i == null) i = new Intent();
        i.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
        return PendingIntent.getActivity(ctx, 0, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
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
                Intent in = new Intent(ctx, ActionReceiver.class).setAction(ACTION_CARD + "." + a.optString("id")).putExtra("id", a.optString("id"));
                PendingIntent pi = PendingIntent.getBroadcast(ctx, 100 + i, in, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
                b.addAction(0, a.optString("title", a.optString("id")), pi);
            }
        }
        return b.build();
    }
}
