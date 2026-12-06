package io.github.robertwalterj.intervals;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import com.getcapacitor.JSObject;

/** Result of a PackageInstaller session: shows Android's own "Update this app?" prompt, and reports failures. */
public class InstallReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        int status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            Intent confirm = intent.getParcelableExtra(Intent.EXTRA_INTENT);
            if (confirm != null) {
                confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try { context.startActivity(confirm); } catch (Exception ignored) {}
            }
            return;
        }
        JSObject o = new JSObject();
        o.put("status", status == PackageInstaller.STATUS_SUCCESS ? "success" : "failed");
        o.put("message", String.valueOf(intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE)));
        IntervalsNativePlugin.emit("updateStatus", o);
    }
}
