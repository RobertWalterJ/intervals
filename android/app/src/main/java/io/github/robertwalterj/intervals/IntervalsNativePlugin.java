package io.github.robertwalterj.intervals;

import android.Manifest;
import android.app.NotificationManager;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.provider.MediaStore;
import android.provider.Settings;
import android.view.WindowManager;
import androidx.core.app.NotificationManagerCompat;
import androidx.core.content.ContextCompat;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONObject;

@CapacitorPlugin(
    name = "IntervalsNative",
    permissions = {
        @Permission(alias = "location", strings = { Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION }),
        @Permission(alias = "notifications", strings = { Manifest.permission.POST_NOTIFICATIONS })
    }
)
public class IntervalsNativePlugin extends Plugin {
    static volatile IntervalsNativePlugin instance;
    static volatile boolean appVisible = false;

    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final Handler main = new Handler(Looper.getMainLooper());
    private AudioFocusHelper focus;
    private LocationHelper warm;

    @Override
    public void load() {
        instance = this;
        focus = AudioFocusHelper.get(getContext());
        CardNotifier.ensureChannels(getContext());
    }

    @Override protected void handleOnResume() { appVisible = true; }
    @Override protected void handleOnPause() { appVisible = false; }
    @Override protected void handleOnDestroy() {
        appVisible = false;
        if (warm != null) warm.stop();
        if (focus != null) focus.abandon();
        if (instance == this) instance = null;
    }

    /** Sends an event to the page from anywhere in the app (service, receivers). */
    static void emit(String name, JSObject data) {
        IntervalsNativePlugin p = instance;
        if (p != null) p.notifyListeners(name, data);
    }

    // ---------------------------------------------------------------- permissions

    private boolean locationGranted() {
        Context c = getContext();
        return ContextCompat.checkSelfPermission(c, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
            || ContextCompat.checkSelfPermission(c, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED;
    }

    private boolean notificationsGranted() {
        if (Build.VERSION.SDK_INT >= 33) {
            return ContextCompat.checkSelfPermission(getContext(), Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED;
        }
        return NotificationManagerCompat.from(getContext()).areNotificationsEnabled();
    }

    private JSObject permState() {
        JSObject r = new JSObject();
        r.put("location", locationGranted() ? "granted" : "prompt");
        r.put("notifications", notificationsGranted() ? "granted" : "prompt");
        return r;
    }

    /** Keeps the screen on (or lets it time out) by flagging the activity window. */
    @PluginMethod
    public void keepAwake(PluginCall call) {
        final boolean on = Boolean.TRUE.equals(call.getBoolean("on", false));
        getActivity().runOnUiThread(() -> {
            if (on) getActivity().getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            else getActivity().getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            call.resolve();
        });
    }

    @PluginMethod
    @Override
    public void checkPermissions(PluginCall call) {
        call.resolve(permState());
    }

    @PluginMethod
    @Override
    public void requestPermissions(PluginCall call) {
        List<String> aliases = new ArrayList<>();
        if (!locationGranted()) aliases.add("location");
        if (Build.VERSION.SDK_INT >= 33 && !notificationsGranted()) aliases.add("notifications");
        if (aliases.isEmpty()) { call.resolve(permState()); return; }
        requestPermissionForAliases(aliases.toArray(new String[0]), call, "permsDone");
    }

    @PermissionCallback
    private void permsDone(PluginCall call) {
        call.resolve(permState());
    }

    // ---------------------------------------------------------------- workout session

    @PluginMethod
    public void startSession(PluginCall call) {
        boolean gps = Boolean.TRUE.equals(call.getBoolean("gps", false));
        boolean gpsAllowed = locationGranted();
        if (warm != null) { warm.stop(); warm = null; } // the service takes over GPS
        JSObject card = new JSObject();
        copyCard(call.getData(), card);
        Intent i = new Intent(getContext(), WorkoutService.class).setAction(WorkoutService.ACTION_START)
            .putExtra("card", card.toString()).putExtra("gps", gps).putExtra("gpsAllowed", gpsAllowed);
        try {
            ContextCompat.startForegroundService(getContext(), i);
        } catch (Exception e) {
            call.reject("Could not start the workout service: " + e.getMessage());
            return;
        }
        JSObject r = new JSObject();
        r.put("started", true);
        r.put("gps", gps && gpsAllowed);
        r.put("notifications", notificationsGranted());
        call.resolve(r);
    }

    private static void copyCard(JSONObject from, JSObject to) {
        String[] keys = { "title", "text", "endsAt", "color", "paused", "progress", "actions" };
        for (String k : keys) { if (from.has(k)) { try { to.put(k, from.get(k)); } catch (Exception ignored) {} } }
    }

    /** True while the foreground service (and so its card) is running. A reloaded page asks this to restore or clear an orphaned card. */
    @PluginMethod
    public void sessionActive(PluginCall call) {
        JSObject r = new JSObject();
        r.put("active", WorkoutService.running != null);
        call.resolve(r);
    }

    @PluginMethod
    public void updateCard(PluginCall call) {
        WorkoutService s = WorkoutService.running;
        if (s == null) { call.reject("No session"); return; }
        JSObject card = new JSObject();
        copyCard(call.getData(), card);
        main.post(() -> s.applyCard(card));
        call.resolve();
    }

    @PluginMethod
    public void schedule(PluginCall call) {
        WorkoutService s = WorkoutService.running;
        if (s == null) { call.reject("No session"); return; }
        JSONArray list = call.getArray("boundaries", new JSArray());
        main.post(() -> s.schedule(list));
        call.resolve();
    }

    @PluginMethod
    public void stopSession(PluginCall call) {
        String summary = call.getString("summary");
        Context c = getContext();
        WorkoutService s = WorkoutService.running;
        if (s != null) main.post(s::teardown);
        c.stopService(new Intent(c, WorkoutService.class));
        if (warm != null) { warm.stop(); warm = null; }
        if (summary != null && !summary.isEmpty() && notificationsGranted()) {
            try {
                androidx.core.app.NotificationCompat.Builder b = new androidx.core.app.NotificationCompat.Builder(c, CardNotifier.CH_CHANGES)
                    .setSmallIcon(R.drawable.ic_stat_strip)
                    .setContentTitle(call.getString("title", "Workout done"))
                    .setContentText(summary)
                    .setPriority(androidx.core.app.NotificationCompat.PRIORITY_DEFAULT)
                    .setCategory(androidx.core.app.NotificationCompat.CATEGORY_STATUS)
                    .setAutoCancel(true)
                    .setSilent(true)
                    .setContentIntent(CardNotifier.openApp(c));
                NotificationManagerCompat.from(c).notify(WorkoutService.ID_DONE, b.build());
            } catch (SecurityException ignored) {}
        }
        call.resolve();
    }

    /** One card for the Set up sheet. It clears itself after 60 seconds. */
    @PluginMethod
    public void testCard(PluginCall call) {
        if (!notificationsGranted()) { call.reject("Notifications are off"); return; }
        Context c = getContext();
        CardNotifier.ensureChannels(c);
        try {
            JSONObject o = new JSONObject();
            o.put("title", "RUN · 0:36 left");
            o.put("text", "Next: Walk 1:00 · Rep 2 of 8 · 0.62 km");
            o.put("endsAt", System.currentTimeMillis() + 60000);
            o.put("color", "#FF4B1F");
            o.put("progress", 40);
            o.put("actions", new JSONArray("[{\"id\":\"toggle\",\"title\":\"Pause\"},{\"id\":\"skip\",\"title\":\"Skip\"}]"));
            NotificationManagerCompat nm = NotificationManagerCompat.from(c);
            nm.notify(WorkoutService.ID_DONE + 7, CardNotifier.build(c, o));
            main.postDelayed(() -> { try { nm.cancel(WorkoutService.ID_DONE + 7); } catch (Exception ignored) {} }, 60000);
            call.resolve();
        } catch (Exception e) {
            call.reject(e.getMessage());
        }
    }

    // ---------------------------------------------------------------- GPS warm-up (app open, before Start)

    @PluginMethod
    public void watchLocation(PluginCall call) {
        if (!locationGranted()) { JSObject r = new JSObject(); r.put("granted", false); call.resolve(r); return; }
        if (WorkoutService.running == null) {
            if (warm == null) warm = new LocationHelper(getContext());
            main.post(() -> warm.start());
        }
        JSObject r = new JSObject(); r.put("granted", true);
        call.resolve(r);
    }

    @PluginMethod
    public void clearLocation(PluginCall call) {
        if (warm != null) { LocationHelper w = warm; warm = null; main.post(w::stop); }
        call.resolve();
    }

    // ---------------------------------------------------------------- audio focus

    @PluginMethod
    public void requestAudioFocus(PluginCall call) {
        boolean duck = "duck".equals(call.getString("mode", "pause"));
        long dur = call.getLong("durationMs", 1500L);
        boolean ok = focus.request(duck, dur);
        JSObject r = new JSObject(); r.put("granted", ok);
        call.resolve(r);
    }

    @PluginMethod
    public void abandonAudioFocus(PluginCall call) {
        focus.abandon();
        call.resolve();
    }

    // ---------------------------------------------------------------- settings pages

    @PluginMethod
    public void openAppSettings(PluginCall call) {
        try {
            Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getContext().getPackageName()));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (Exception e) { call.reject(e.getMessage()); }
    }

    @PluginMethod
    public void batteryStatus(PluginCall call) {
        PowerManager pm = (PowerManager) getContext().getSystemService(Context.POWER_SERVICE);
        JSObject r = new JSObject();
        r.put("unrestricted", pm != null && pm.isIgnoringBatteryOptimizations(getContext().getPackageName()));
        call.resolve(r);
    }

    /** Shows Android's own "Let Intervals always run in the background?" Allow / Deny window. */
    @PluginMethod
    public void requestBatteryExemption(PluginCall call) {
        try {
            Intent i = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + getContext().getPackageName()));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (Exception e) { call.reject(e.getMessage()); }
    }

    // ---------------------------------------------------------------- updater

    @SuppressWarnings("deprecation")
    @PluginMethod
    public void getAppInfo(PluginCall call) {
        try {
            Context c = getContext();
            PackageInfo pi = c.getPackageManager().getPackageInfo(c.getPackageName(), 0);
            JSObject r = new JSObject();
            r.put("versionName", pi.versionName);
            r.put("versionCode", Build.VERSION.SDK_INT >= 28 ? pi.getLongVersionCode() : pi.versionCode);
            r.put("canInstall", Build.VERSION.SDK_INT < 26 || c.getPackageManager().canRequestPackageInstalls());
            r.put("sdk", Build.VERSION.SDK_INT);
            call.resolve(r);
        } catch (Exception e) { call.reject(e.getMessage()); }
    }

    @PluginMethod
    public void openInstallPermission(PluginCall call) {
        try {
            Intent i = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getContext().getPackageName()));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (Exception e) { call.reject(e.getMessage()); }
    }

    @PluginMethod
    public void downloadAndInstall(PluginCall call) {
        final String url = call.getString("url");
        if (url == null || url.isEmpty()) { call.reject("No url"); return; }
        final String sha = call.getString("sha256", "");
        final String shaUrl = call.getString("sha256Url", "");
        final Context c = getContext();
        if (Build.VERSION.SDK_INT >= 26 && !c.getPackageManager().canRequestPackageInstalls()) { call.reject("Install permission is off"); return; }
        io.execute(() -> Updater.run(c, url, sha, shaUrl, new Updater.Result() {
            @Override public void ok() { call.resolve(); }
            @Override public void fail(String m) { call.reject(m); }
        }));
    }

    // ---------------------------------------------------------------- crash report

    @PluginMethod
    public void lastCrash(PluginCall call) {
        JSObject r = new JSObject();
        String text = "";
        try {
            File f = new File(getContext().getFilesDir(), MainActivity.CRASH_FILE);
            if (f.exists()) text = new String(java.nio.file.Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8);
        } catch (Exception ignored) {}
        r.put("text", text);
        call.resolve(r);
    }

    @PluginMethod
    public void clearCrash(PluginCall call) {
        //noinspection ResultOfMethodCallIgnored
        new File(getContext().getFilesDir(), MainActivity.CRASH_FILE).delete();
        call.resolve();
    }

    // ---------------------------------------------------------------- files

    /** Writes text into the Downloads folder and returns the file name it was saved under. */
    @PluginMethod
    public void saveFile(PluginCall call) {
        final String name = call.getString("name");
        final String data = call.getString("data");
        final String mime = call.getString("mime", "application/octet-stream");
        if (name == null || data == null || name.contains("/") || name.contains("\\")) { call.reject("Bad file"); return; }
        io.execute(() -> {
            try {
                byte[] bytes = data.getBytes(StandardCharsets.UTF_8);
                Context c = getContext();
                String saved = name;
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentResolver cr = c.getContentResolver();
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    v.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                    v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                    Uri u = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    if (u == null) throw new Exception("Could not create the file");
                    try (OutputStream out = cr.openOutputStream(u)) { out.write(bytes); }
                    // The system may have renamed it to avoid a clash.
                    try (android.database.Cursor cur = cr.query(u, new String[] { MediaStore.MediaColumns.DISPLAY_NAME }, null, null, null)) {
                        if (cur != null && cur.moveToFirst()) saved = cur.getString(0);
                    }
                } else {
                    File dir = c.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                    if (dir == null) throw new Exception("No storage");
                    //noinspection ResultOfMethodCallIgnored
                    dir.mkdirs();
                    try (OutputStream out = new FileOutputStream(new File(dir, name))) { out.write(bytes); }
                    saved = dir.getAbsolutePath() + "/" + name;
                }
                JSObject r = new JSObject(); r.put("name", saved);
                call.resolve(r);
            } catch (Exception e) {
                call.reject(e.getMessage() == null ? "Could not save" : e.getMessage());
            }
        });
    }
}
