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


def _parabolic_interp(env, idx):
    if 0 < idx < len(env) - 1:
        a, b, c = env[idx - 1], env[idx], env[idx + 1]
        den = a - 2 * b + c
        if den != 0:
            return idx + 0.5 * (a - c) / den
    return float(idx)


def method_a(recording, chirp, fs=C.FS, params=None):
    """Matched filter (pulse compression) range estimator.

    Returns dict with keys: range (m or None), snr_db, env, direct, mf.
    """
    p = params or {}
    c = p.get("c", speed_of_sound(p.get("temp_c", C.TEMP_C)))
    guard = p.get("guard_range", C.GUARD_RANGE)
    max_range = p.get("max_range", C.MAX_RANGE)
    thr_sigma = p.get("thr_sigma", 6.0)

    mf = signal.correlate(recording, chirp, mode="full")[len(chirp) - 1:len(chirp) - 1 + len(recording)]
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

    kk = _parabolic_interp(env, k)
    dd = _parabolic_interp(env, d)
    out["range"] = c * (kk - dd) / fs / 2.0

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


def amplitude_threshold_detect(recording, fs=C.FS, params=None):
    """Amplitude threshold detector using background noise stats (mu + k*sigma).

    Modular and independent baseline for comparison with method_a (matched filter).
    Returns dict with keys: range (m or None), echo_time (s or None), direct,
    echo_idx, env, mu, sigma, thr, noise_slice, snr_db.
    """
    p = params or {}
    c = p.get("c", speed_of_sound(p.get("temp_c", C.TEMP_C)))
    k = p.get("k", 5.0)
    t_chirp = p.get("t_chirp", C.T_CHIRP)
    guard_range = p.get("guard_range", C.GUARD_RANGE)
    max_range = p.get("max_range", C.MAX_RANGE)
    noise_window = p.get("noise_window", None)
    direct_idx = p.get("direct_idx", None)
    blank_s = p.get("blank_s", max(t_chirp, 2.0 * guard_range / c))
    skip_s = p.get("skip_s", 0.010)

    # 1. Compute analytic signal envelope
    x = np.asarray(recording, dtype=float)
    env = np.abs(signal.hilbert(x))

    # 2. Skip brief startup transient (avoids filter edge artifact on real recordings)
    skip = int(round(skip_s * fs))
    if len(env) < 3 * skip:
        skip = 0

    # 3. Select background noise section (where no echo is expected)
    pk = int(np.argmax(env[skip:])) + skip
    if noise_window is not None:
        n0 = max(0, int(round(noise_window[0] * fs)))
        n1 = min(len(env), int(round(noise_window[1] * fs)))
    elif pk - int(0.020 * fs) - skip >= int(0.050 * fs):
        # Real recordings: quiet pre-chirp section before ~225 ms sound-card latency
        n0 = skip
        n1 = min(int(round(0.150 * fs)), pk - int(round(0.020 * fs)))
    else:
        # Short signals starting near t = 0: use echo-free tail section
        n0 = int(0.80 * len(env))
        n1 = len(env)

    # 4. Compute noise mean (mu), std (sigma), and threshold (mu + k*sigma)
    noise = env[n0:n1]
    mu = float(np.mean(noise))
    sigma = float(np.std(noise))
    thr = mu + k * sigma

    out = dict(
        range=None,
        echo_time=None,
        direct=None,
        echo_idx=None,
        env=env,
        mu=mu,
        sigma=sigma,
        thr=thr,
        noise_slice=(n0, n1),
        snr_db=np.nan,
    )

    # 5. Locate direct-path arrival (walk back from main peak to burst onset)
    if direct_idx is not None:
        direct = int(direct_idx)
    else:
        if env[pk] <= thr:
            return out
        direct = pk
        while direct > skip and env[direct - 1] > thr:
            direct -= 1
    out["direct"] = direct

    # 6. Detect the first sample exceeding the threshold after direct-path blanking
    lo = direct + int(round(blank_s * fs))
    hi = min(len(env), direct + int(round(2.0 * max_range / c * fs)))
    if lo >= hi:
        return out

    hits = np.flatnonzero(env[lo:hi] > thr)
    if len(hits) == 0:
        return out

    # 7. Convert echo arrival sample to round-trip time and distance
    echo_idx = int(hits[0] + lo)
    echo_time = (echo_idx - direct) / fs
    distance = c * echo_time / 2.0
    peak_echo = float(env[echo_idx : min(len(env), echo_idx + int(round(t_chirp * fs)))].max())

    out["echo_idx"] = echo_idx
    out["echo_time"] = echo_time
    out["range"] = distance
    out["snr_db"] = float(20.0 * np.log10(peak_echo / (sigma + 1e-12)))
    return out


def plot_amplitude_threshold(
    recording,
    res,
    fs=C.FS,
    title="Amplitude Threshold Detection (μ + 5σ)",
    save_path=None,
):
    """Plot signal, noise section, μ + 5σ threshold, and detected echo."""
    import os
    import matplotlib.pyplot as plt

    t_ms = np.arange(len(recording)) / fs * 1e3
    n0, n1 = res["noise_slice"]
    t_n0, t_n1 = n0 / fs * 1e3, n1 / fs * 1e3

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 5.8), sharex=True)

    # Top panel: filtered time-domain signal
    ax1.axvspan(t_n0, t_n1, color="#bdc3c7", alpha=0.35, label=f"Noise region ({t_n0:.0f}–{t_n1:.0f} ms)")
    ax1.plot(t_ms, recording, color="#1f77b4", lw=0.7, label="Signal")
    if res["direct"] is not None:
        ax1.axvline(res["direct"] / fs * 1e3, color="k", ls=":", lw=1.2, label="Direct path")
    if res["echo_idx"] is not None:
        ax1.axvline(res["echo_idx"] / fs * 1e3, color="#c0392b", ls="--", lw=1.2, label="Detected echo")
    ax1.set(title=title, ylabel="Amplitude")
    ax1.legend(fontsize=8, loc="upper left")
    ax1.grid(alpha=0.3)

    # Bottom panel: Hilbert envelope (log scale so noise floor and threshold are clear)
    env_plot = np.maximum(res["env"], 1e-7)
    ax2.axvspan(t_n0, t_n1, color="#bdc3c7", alpha=0.35)
    ax2.semilogy(t_ms, env_plot, color="#1f77b4", lw=0.9, label="Hilbert envelope")
    ax2.axhline(res["thr"], color="#e67e22", ls="--", lw=1.3, label=f"Threshold μ + 5σ ({res['thr']:.2e})")
    if res["direct"] is not None:
        ax2.axvline(res["direct"] / fs * 1e3, color="k", ls=":", lw=1.2)
    if res["echo_idx"] is not None:
        echo_ms = res["echo_idx"] / fs * 1e3
        ax2.axvline(echo_ms, color="#c0392b", ls="--", lw=1.2)
        ax2.plot(
            echo_ms,
            max(res["env"][res["echo_idx"]], 1e-7),
            "ro",
            ms=6,
            zorder=5,
            label=f"Echo: t={res['echo_time']*1e3:.2f} ms, d={res['range']:.3f} m",
        )
    else:
        ax2.text(0.98, 0.85, "No echo detected", transform=ax2.transAxes, ha="right", color="#c0392b", fontsize=9)
    ax2.set(title="Signal Envelope and Threshold Crossing", xlabel="Time (ms)", ylabel="Envelope (log scale)")
    ax2.legend(fontsize=8, loc="upper left")
    ax2.grid(True, which="both", alpha=0.25)

    fig.tight_layout()
    if save_path:
        parent = os.path.dirname(save_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        plt.close(fig)
    else:
        plt.show()
    return fig
