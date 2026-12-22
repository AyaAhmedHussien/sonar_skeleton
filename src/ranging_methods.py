"""The two methods to compare.
A: filter -> matched filter (pulse compression) -> envelope -> peak + parabolic interp
B: filter -> envelope -> threshold (no correlation, baseline)

Comparison & justification documented in: docs/matched_filter_vs_energy_threshold_report.md
Contributor: Aya
"""
import numpy as np
from scipy import signal
from . import config as C
from .chirp import speed_of_sound
from .detect import estimate_distance, matched_filter, parabolic


def method_a(recording, chirp, fs=C.FS, params=None):
    """Matched filter (pulse compression) range estimator.

    Returns dict with keys: range (m or None), snr_db, env, direct, mf.
    """
    p = params or {}
    temp_c = p.get("temp_c", C.TEMP_C)
    c = p.get("c", speed_of_sound(temp_c))
    guard = p.get("guard_range", C.GUARD_RANGE)
    max_range = p.get("max_range", C.MAX_RANGE)
    thr_sigma = p.get("thr_sigma", 6.0)

    mf = matched_filter(recording, chirp)
    env = np.abs(signal.hilbert(mf))
    d = int(np.argmax(env))
    lo = d + int(round(2 * guard / c * fs))
    hi = min(len(env), d + int(round(2 * max_range / c * fs)))

    out = dict(range=None, snr_db=np.nan, env=env, direct=d, mf=mf)
    if hi - lo < 10:
        return out

    win = env[lo:hi]
    k = int(np.argmax(win)) + lo
    noise = np.median(win) / 0.8326  # Rayleigh median -> sigma
    if env[k] < thr_sigma * noise:
        return out

    delta_k = parabolic(env, k)
    delta_d = parabolic(env, d)
    if "c" in p:
        out["range"] = c * ((k + delta_k) - (d + delta_d)) / fs / 2.0
    else:
        out["range"] = estimate_distance(k, delta_k, fs, (d + delta_d) / fs, temp_c)

    mask = np.ones(len(mf), dtype=bool)
    for pk in (d, k):
        mask[max(0, pk - 200):pk + 200] = False
    out["snr_db"] = 20.0 * np.log10(env[k] / (np.std(mf[mask]) + 1e-12))
    return out


def method_b(recording, fs=C.FS, params=None):
    """Plain energy / envelope threshold range estimator (baseline).

    Returns dict with keys: range (m or None), snr_db, env, thr.
    """
    p = params or {}
    c = p.get("c", speed_of_sound(p.get("temp_c", C.TEMP_C)))
    smooth_ms = p.get("smooth_ms", 0.5)
    thr_factor = p.get("thr_factor", 4.0)
    t_chirp = p.get("t_chirp", C.T_CHIRP)

    env = np.abs(signal.hilbert(recording))
    n = max(1, int(smooth_ms * 1e-3 * fs))
    env = np.convolve(env, np.ones(n) / n, mode="same")
    thr = thr_factor * np.median(env)
    above = env > thr
    edges = np.flatnonzero(above[1:] & ~above[:-1]) + 1

    out = dict(range=None, snr_db=np.nan, env=env, thr=thr)
    if len(edges) < 2:
        return out

    out["range"] = c * (edges[1] - edges[0]) / fs / 2.0
    peak = env[edges[1]:edges[1] + int(t_chirp * fs)].max()
    out["snr_db"] = 20.0 * np.log10(peak / (np.median(env) + 1e-12))
    return out
