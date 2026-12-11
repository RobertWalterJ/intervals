"""Spring-damper secondary motion for looping moves.

The keyframed joint angles stay as targets. Each free joint angle a chases its target as a PD spring-damper,
    a'' = wn^2 (target - a) - 2 zeta wn a'
integrated with semi-implicit Euler at `hz` (240 by default), clamped hard to the joint's limits after every step
(the velocity into a limit is killed). The simulation runs for `cycles` loops and the last one is sampled at `fps`,
so the result is a seamless cycle. Proximal joints get a higher natural frequency than distal ones, so hands and
feet lag a little (follow-through). Pinned contacts are not passed in: they are not sprung.

    out = spring_pass(targets, period, joints, fps=24)
    targets  {name: f(t) -> degrees}, each periodic over `period` seconds
    joints   {name: dict(f=<natural frequency, Hz>, zeta=<damping ratio>, lo=<min deg>, hi=<max deg>)}
    out      dict(n=<frames>, frames={name: [deg per frame]}, target={name: [deg per frame]}, stats={name: {...}})

No Blender needed: plain Python, so it can run in the animation script or on its own.
"""
import math

def spring_pass(targets, period, joints, fps=24, hz=240, cycles=2):
    assert hz % fps == 0, 'hz must be a multiple of fps'
    n = int(round(period * hz)); dt = 1.0 / hz; step = hz // fps; nf = n // step
    out = dict(n=nf, fps=fps, hz=hz, period=nf / fps, frames={}, target={}, stats={})
    for name, f in targets.items():
        j = joints[name]; wn = 2 * math.pi * j['f']; z = j['zeta']; lo = j.get('lo', -1e9); hi = j.get('hi', 1e9)
        tg = [f(i * dt) for i in range(n)]
        a = min(max(tg[0], lo), hi); v = 0.0; hit = 0; tr = []
        for c in range(cycles):
            last = c == cycles - 1
            for i in range(n):
                v += (wn * wn * (tg[i] - a) - 2 * z * wn * v) * dt; a += v * dt
                if a > hi:
                    a = hi; hit += last
                    if v > 0: v = 0.0
                elif a < lo:
                    a = lo; hit += last
                    if v < 0: v = 0.0
                if last: tr.append(a)
        rng = max(tg) - min(tg)
        over = max(max(tr) - max(tg), min(tg) - min(tr), 0.0)
        # settling: once the target stops moving, how long the joint stays more than 1 % of the range (at least 0.1 deg) away from it
        tol = max(0.01 * rng, 0.1); settle = 0.0; i = 0
        while i < n:
            if abs(tg[i] - tg[i - 1]) < 1e-9 and abs(tg[i - 1] - tg[i - 2]) > 1e-9:
                k = i; bad = i
                while k < n and abs(tg[k] - tg[i]) < 1e-9:
                    if abs(tr[k] - tg[k]) > tol: bad = k + 1
                    k += 1
                settle = max(settle, (bad - i) * dt); i = k
            else: i += 1
        out['frames'][name] = [tr[i * step] for i in range(nf)]
        out['target'][name] = [tg[i * step] for i in range(nf)]
        out['stats'][name] = dict(f_hz=j['f'], zeta=z, lo=lo, hi=hi, target_min=round(min(tg), 2), target_max=round(max(tg), 2),
                                  out_min=round(min(tr), 2), out_max=round(max(tr), 2), overshoot_deg=round(over, 2),
                                  overshoot_pct=round(100 * over / rng, 2) if rng > 1e-6 else 0.0, settle_s=round(settle, 3),
                                  limit_steps=hit, max_lag_deg=round(max(abs(x - y) for x, y in zip(tr, tg)), 2))
    return out

def unique_frames(out, tol=0.02):
    """Frames whose every joint is within `tol` degrees of an earlier rendered frame reuse that frame: src[i] is the frame to render for i."""
    src = []; names = list(out['frames'])
    for i in range(out['n']):
        hitj = None
        if i:
            j = src[i - 1]
            if all(abs(out['frames'][k][i] - out['frames'][k][j]) < tol for k in names): hitj = j
        if hitj is None and i and all(abs(out['frames'][k][i] - out['frames'][k][0]) < tol for k in names): hitj = 0
        src.append(i if hitj is None else hitj)
    return src

def ramp(t0, dur, hold, a, b, profile=None):
    """A there-and-back target: a until t0, to b over dur, hold, back to a over dur."""
    p = profile or (lambda s: 0.5 - 0.5 * math.cos(math.pi * s))
    def f(t):
        if t < t0: return a
        if t < t0 + dur: return a + (b - a) * p((t - t0) / dur)
        if t < t0 + dur + hold: return b
        if t < t0 + 2 * dur + hold: return a + (b - a) * p(1 - (t - t0 - dur - hold) / dur)
        return a
    return f
