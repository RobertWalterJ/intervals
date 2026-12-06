package io.github.robertwalterj.intervals;

import android.annotation.SuppressLint;
import android.content.Context;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Looper;
import androidx.annotation.NonNull;
import com.google.android.gms.common.ConnectionResult;
import com.google.android.gms.common.GoogleApiAvailability;
import com.google.android.gms.location.FusedLocationProviderClient;
import com.google.android.gms.location.LocationCallback;
import com.google.android.gms.location.LocationRequest;
import com.google.android.gms.location.LocationResult;
import com.google.android.gms.location.LocationServices;
import com.google.android.gms.location.Priority;
import com.getcapacitor.JSObject;

/** High accuracy GPS at 1 s: Fused Location when Google Play services exist, the GPS provider otherwise. */
final class LocationHelper {
    private final Context ctx;
    private FusedLocationProviderClient fused;
    private LocationCallback fusedCb;
    private LocationManager lm;
    private LocationListener lmCb;
    private boolean on = false;

    LocationHelper(Context ctx) { this.ctx = ctx.getApplicationContext(); }

    boolean isOn() { return on; }

    static void emitLocation(Location l) {
        if (l == null) return;
        JSObject o = new JSObject();
        o.put("lat", l.getLatitude());
        o.put("lon", l.getLongitude());
        o.put("accuracy", l.hasAccuracy() ? (double) l.getAccuracy() : 9999d);
        o.put("altitude", l.hasAltitude() ? (Object) l.getAltitude() : JSObject.NULL);
        o.put("speed", l.hasSpeed() ? (double) l.getSpeed() : 0d);
        o.put("time", l.getTime() > 0 ? l.getTime() : System.currentTimeMillis());
        IntervalsNativePlugin.emit("location", o);
    }

    @SuppressLint("MissingPermission")
    boolean start() {
        if (on) return true;
        try {
            if (GoogleApiAvailability.getInstance().isGooglePlayServicesAvailable(ctx) == ConnectionResult.SUCCESS) {
                fused = LocationServices.getFusedLocationProviderClient(ctx);
                LocationRequest req = new LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 1000L)
                    .setMinUpdateIntervalMillis(500L)
                    .setMinUpdateDistanceMeters(0f)
                    .setWaitForAccurateLocation(false)
                    .build();
                fusedCb = new LocationCallback() {
                    @Override
                    public void onLocationResult(@NonNull LocationResult r) {
                        for (Location l : r.getLocations()) emitLocation(l);
                    }
                };
                fused.requestLocationUpdates(req, fusedCb, Looper.getMainLooper());
            } else {
                lm = (LocationManager) ctx.getSystemService(Context.LOCATION_SERVICE);
                lmCb = new LocationListener() {
                    @Override public void onLocationChanged(@NonNull Location l) { emitLocation(l); }
                    @Override public void onStatusChanged(String p, int s, Bundle e) {}
                    @Override public void onProviderEnabled(@NonNull String p) {}
                    @Override public void onProviderDisabled(@NonNull String p) {}
                };
                lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 1000L, 0f, lmCb, Looper.getMainLooper());
            }
            on = true;
        } catch (Exception e) {
            on = false;
        }
        return on;
    }

    void stop() {
        try { if (fused != null && fusedCb != null) fused.removeLocationUpdates(fusedCb); } catch (Exception ignored) {}
        try { if (lm != null && lmCb != null) lm.removeUpdates(lmCb); } catch (Exception ignored) {}
        fused = null; fusedCb = null; lm = null; lmCb = null; on = false;
    }
}
