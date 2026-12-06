package io.github.robertwalterj.intervals;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Plugins must be registered before super.onCreate builds the bridge.
        registerPlugin(IntervalsNativePlugin.class);
        super.onCreate(savedInstanceState);
    }
}
