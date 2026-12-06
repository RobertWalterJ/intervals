package io.github.robertwalterj.intervals;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Locale;

/** Downloads a release APK from GitHub, checks it, and hands it to the system installer. Runs on a worker thread. */
final class Updater {
    private Updater() {}

    interface Result { void ok(); void fail(String message); }

    static boolean allowedHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("github.com") || h.endsWith(".github.com") || h.endsWith(".githubusercontent.com");
    }

    private static HttpURLConnection open(String url) throws Exception {
        String cur = url;
        for (int hop = 0; hop < 8; hop++) {
            URL u = new URL(cur);
            if (!"https".equals(u.getProtocol()) || !allowedHost(u.getHost())) throw new Exception("Blocked download host");
            HttpURLConnection c = (HttpURLConnection) u.openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(20000);
            c.setReadTimeout(30000);
            c.setRequestProperty("User-Agent", "Intervals-Android");
            c.setRequestProperty("Accept", "application/octet-stream");
            int code = c.getResponseCode();
            if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                String loc = c.getHeaderField("Location");
                c.disconnect();
                if (loc == null) throw new Exception("Redirect without a location");
                cur = new URL(u, loc).toString();
                continue;
            }
            if (code != 200) { c.disconnect(); throw new Exception("Download failed (HTTP " + code + ")"); }
            return c;
        }
        throw new Exception("Too many redirects");
    }

    static String fetchSha256(String url) throws Exception {
        HttpURLConnection c = open(url);
        try (InputStream in = c.getInputStream()) {
            byte[] buf = new byte[256];
            int n = in.read(buf);
            String s = n > 0 ? new String(buf, 0, n, "UTF-8").trim() : "";
            return s.length() >= 64 ? s.substring(0, 64).toLowerCase(Locale.ROOT) : "";
        } finally { c.disconnect(); }
    }

    static void run(final Context ctx, String url, String sha256, String sha256Url, Result cb) {
        try {
            String want = sha256 == null ? "" : sha256.trim().toLowerCase(Locale.ROOT);
            if (want.startsWith("sha256:")) want = want.substring(7);
            if (want.isEmpty() && sha256Url != null && !sha256Url.isEmpty()) want = fetchSha256(sha256Url);

            File dir = new File(ctx.getCacheDir(), "updates");
            //noinspection ResultOfMethodCallIgnored
            dir.mkdirs();
            File[] old = dir.listFiles();
            if (old != null) for (File f : old) //noinspection ResultOfMethodCallIgnored
                f.delete();
            File apk = new File(dir, "intervals-update.apk");

            HttpURLConnection c = open(url);
            long total = c.getContentLengthLong();
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(apk)) {
                byte[] buf = new byte[64 * 1024];
                long got = 0; int lastPct = -1; int n;
                while ((n = in.read(buf)) > 0) {
                    out.write(buf, 0, n); md.update(buf, 0, n); got += n;
                    int pct = total > 0 ? (int) (got * 100 / total) : -1;
                    if (pct != lastPct) { lastPct = pct; JSObject o = new JSObject(); o.put("percent", pct); IntervalsNativePlugin.emit("updateProgress", o); }
                }
            } finally { c.disconnect(); }

            StringBuilder hex = new StringBuilder();
            for (byte b : md.digest()) hex.append(String.format(Locale.ROOT, "%02x", b));
            if (!want.isEmpty() && !want.equals(hex.toString())) {
                //noinspection ResultOfMethodCallIgnored
                apk.delete();
                throw new Exception("The download did not match its checksum");
            }
            JSObject done = new JSObject(); done.put("percent", 100); IntervalsNativePlugin.emit("updateProgress", done);
            try { install(ctx, apk); } catch (Exception e) { installViaIntent(ctx, apk); }
            cb.ok();
        } catch (Exception e) {
            cb.fail(e.getMessage() == null ? e.toString() : e.getMessage());
        }
    }

    private static void install(Context ctx, File apk) throws Exception {
        PackageInstaller pi = ctx.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        sp.setSize(apk.length());
        if (Build.VERSION.SDK_INT >= 31) sp.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED);
        int id = pi.createSession(sp);
        try (PackageInstaller.Session s = pi.openSession(id)) {
            try (InputStream in = new FileInputStream(apk); OutputStream out = s.openWrite("intervals", 0, apk.length())) {
                byte[] buf = new byte[64 * 1024]; int n;
                while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
                s.fsync(out);
            }
            Intent i = new Intent(ctx, InstallReceiver.class).setAction("io.github.robertwalterj.intervals.INSTALL_RESULT");
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            PendingIntent pend = PendingIntent.getBroadcast(ctx, id, i, flags);
            s.commit(pend.getIntentSender());
        }
    }

    private static void installViaIntent(Context ctx, File apk) {
        Uri uri = FileProvider.getUriForFile(ctx, ctx.getPackageName() + ".fileprovider", apk);
        Intent i = new Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive");
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
        ctx.startActivity(i);
    }
}
