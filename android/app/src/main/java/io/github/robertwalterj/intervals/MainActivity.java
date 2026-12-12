package io.github.robertwalterj.intervals;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebView;
import com.getcapacitor.Bridge;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.BridgeWebViewClient;
import com.getcapacitor.JSObject;
import java.io.File;
import java.io.FileOutputStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends BridgeActivity {
    static final String CRASH_FILE = "last_crash.txt";
    private static final int CRASH_MAX = 8000;
    private static long lastRecover = 0;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Plugins must be registered before super.onCreate builds the bridge.
        registerPlugin(IntervalsNativePlugin.class);
        installCrashHandler(getApplicationContext());
        super.onCreate(savedInstanceState);
    }

    /** The End button on the workout card opens the app with an action id; the page shows its end confirm. */
    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        String id = intent == null ? null : intent.getStringExtra(CardNotifier.EXTRA_ACTION);
        if (id == null) return;
        intent.removeExtra(CardNotifier.EXTRA_ACTION);
        JSObject o = new JSObject();
        o.put("id", id);
        IntervalsNativePlugin.emit("action", o);
    }

    /** The bridge exists once load() returns, so the renderer-death hook goes in here. */
    @Override
    protected void load() {
        super.load();
        Bridge b = getBridge();
        if (b == null) return;
        b.setWebViewClient(new BridgeWebViewClient(b) {
            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                super.onRenderProcessGone(view, detail);
                writeCrash(MainActivity.this, "WebView renderer gone\nTime: " + stamp() + "\ndidCrash: " + detail.didCrash()
                    + "\nrendererPriorityAtExit: " + detail.rendererPriorityAtExit());
                long now = System.currentTimeMillis();
                if (now - lastRecover > 5000) { // guard against a recreate loop
                    lastRecover = now;
                    runOnUiThread(() -> { if (!isFinishing() && !isDestroyed()) recreate(); });
                }
                return true;
            }
        });
    }

    static String stamp() { return new SimpleDateFormat("yyyy-MM-dd HH:mm:ss Z", Locale.US).format(new Date()); }

    static void writeCrash(Context c, String text) {
        try {
            if (text.length() > CRASH_MAX) text = text.substring(0, CRASH_MAX);
            try (FileOutputStream out = new FileOutputStream(new File(c.getFilesDir(), CRASH_FILE))) {
                out.write(text.getBytes(StandardCharsets.UTF_8));
            }
        } catch (Throwable ignored) {}
    }

    private static void installCrashHandler(Context c) {
        final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            try {
                StringWriter sw = new StringWriter();
                e.printStackTrace(new PrintWriter(sw));
                String[] lines = sw.toString().split("\n");
                StringBuilder sb = new StringBuilder();
                sb.append("Java crash: ").append(e.getClass().getName()).append('\n')
                    .append("Time: ").append(stamp()).append('\n')
                    .append("Thread: ").append(t.getName()).append('\n')
                    .append("Message: ").append(String.valueOf(e.getMessage())).append('\n');
                for (int i = 0; i < lines.length && i < 30; i++) sb.append(lines[i]).append('\n');
                writeCrash(c, sb.toString());
            } catch (Throwable ignored) {}
            if (prev != null) prev.uncaughtException(t, e);
        });
    }
}
