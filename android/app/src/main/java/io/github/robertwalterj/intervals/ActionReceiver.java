package io.github.robertwalterj.intervals;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import com.getcapacitor.JSObject;

/** Pause and Skip buttons on the workout card. Handed to the page as an "action" event. */
public class ActionReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        String id = intent.getStringExtra("id");
        if (id == null) return;
        JSObject o = new JSObject();
        o.put("id", id);
        IntervalsNativePlugin.emit("action", o);
    }
}
