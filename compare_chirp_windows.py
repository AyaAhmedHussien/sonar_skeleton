"""Compare classic window functions on the 2-10 kHz linear chirp.
Contributor: Aya (Member 2)

Measures the key sonar trade-offs:
- Energy retained (%) relative to Rectangular (no window)
- Mainlobe width (-3 dB) in cm  -> practical range resolution
- Peak Sidelobe Level (PSL, dB) -> lower (more negative) reduces false echoes
- Out-of-band leakage (dB)      -> energy outside 2-10 kHz (spectral splatter)

Saves: results/figures/filter_imgs/03_chirp_window_comparison.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

from src import config as C
from src.chirp import speed_of_sound, tukey_window


def make_raw_chirp():
    t = np.arange(int(round(C.T_CHIRP * C.FS))) / C.FS
    k = (C.F1 - C.F0) / C.T_CHIRP
    return np.sin(2.0 * np.pi * (C.F0 * t + 0.5 * k * t ** 2))


def analyze_window(raw, win, c):
    ch = raw * win
    N = len(ch)

    # Energy retained vs rectangular
    energy_pct = 100.0 * np.sum(ch ** 2) / np.sum(raw ** 2)

    # Autocorrelation (ideal matched filter output) + Hilbert envelope
    ac = signal.correlate(ch, ch, mode="full")
    env = np.abs(signal.hilbert(ac))
    env = env / (np.max(env) + 1e-12)
    center = int(np.argmax(env))
    lags_cm = (np.arange(len(env)) - center) * c / (2.0 * C.FS) * 100.0

    # -3 dB mainlobe width
    above = env >= 10 ** (-3 / 20)
    # Find contiguous region containing center
    lo = center
    while lo > 0 and above[lo - 1]:
        lo -= 1
    hi = center
    while hi < len(above) - 1 and above[hi + 1]:
        hi += 1
    ml_width_cm = lags_cm[hi] - lags_cm[lo]

    # Peak Sidelobe Level (PSL): highest peak outside the mainlobe null
    # Find first local minimum on each side of center (or drop past -3 dB region)
    env_db = 20 * np.log10(env + 1e-12)
    pks, _ = signal.find_peaks(env[center:])
    # Exclude the mainlobe peak if at index 0; first side peak is the first peak after center
    if len(pks) > 0:
        psl_db = float(np.max(env_db[center + pks]))
    else:
        psl_db = -100.0

    # Out-of-band energy leakage (<1 kHz or >12 kHz)
    nfft = 16384
    X = np.abs(np.fft.rfft(ch, n=nfft)) ** 2
    freqs = np.fft.rfftfreq(nfft, 1.0 / C.FS)
    oob = (freqs < 1_000) | (freqs > 12_000)
    oob_db = 10.0 * np.log10(np.sum(X[oob]) / (np.sum(X) + 1e-18) + 1e-18)

    return dict(
        energy_pct=energy_pct,
        ml_width_cm=ml_width_cm,
        psl_db=psl_db,
        oob_db=oob_db,
        lags_cm=lags_cm,
        env_db=env_db,
        freqs_khz=freqs / 1e3,
        spec_db=10.0 * np.log10(X / (np.max(X) + 1e-18) + 1e-12),
    )


def main():
    os.makedirs("results/figures/filter_imgs", exist_ok=True)
    raw = make_raw_chirp()
    N = len(raw)
    c = speed_of_sound()

    windows = [
        ("Rectangular", np.ones(N)),
        ("Tukey (0.2)", tukey_window(N, 0.2)),
        ("Tukey (0.5)", tukey_window(N, 0.5)),
        ("Hamming", np.hamming(N)),
        ("Hann", np.hanning(N)),
        ("Blackman", np.blackman(N)),
    ]

    print("== Chirp Window Comparison (2-10 kHz, 10 ms, fs=48 kHz) ==")
    header = f"{'Window':14s}{'Energy%':>9s}{'ML-3dB(cm)':>12s}{'PSL(dB)':>10s}{'OOB(dB)':>10s}"
    print(header)
    print("-" * len(header))

    results = []
    for name, w in windows:
        r = analyze_window(raw, w, c)
        results.append((name, w, r))
        print(f"{name:14s}{r['energy_pct']:8.1f}%{r['ml_width_cm']:11.2f}{r['psl_db']:10.1f}{r['oob_db']:10.1f}")

    # Plot comparison
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    t_ms = np.arange(N) / C.FS * 1e3

    for name, w, r in results:
        ax[0].plot(t_ms, w, lw=1.2, label=name)
    ax[0].set(xlabel="Time (ms)", ylabel="Amplitude", title="Window Shapes (10 ms)")
    ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3)

    for name, w, r in results:
        ax[1].plot(r["lags_cm"], r["env_db"], lw=1.0, label=name)
    ax[1].set(xlim=(-15, 15), ylim=(-65, 2), xlabel="Range offset (cm)",
              ylabel="MF Envelope (dB)", title="Matched-Filter Mainlobe & Sidelobes")
    ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)

    for name, w, r in results:
        ax[2].plot(r["freqs_khz"], r["spec_db"], lw=0.9, label=name)
    ax[2].set(xlim=(0, 16), ylim=(-70, 2), xlabel="Frequency (kHz)",
              ylabel="Power (dB)", title="Chirp Spectrum (Splatter)")
    ax[2].legend(fontsize=7); ax[2].grid(alpha=0.3)

    fig.tight_layout()
    out = "results/figures/filter_imgs/03_chirp_window_comparison.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
