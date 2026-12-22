"""Verify from-scratch FFT/IFFT against NumPy on a real sonar recording (Jana)."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile

from src.dsp_scratch import fft, ifft, next_power_of_two

WAV_PATH = os.path.join("data", "recordings", "d_2.00_01.wav")
OUT_PATH = os.path.join("results", "figures", "fft_imgs", "fft_vs_numpy_real_sonar.png")


def main():
    # 1. Load real sonar recording, window it, and zero-pad to a power of 2
    fs, raw = wavfile.read(WAV_PATH)
    if raw.ndim > 1:
        raw = raw[:, 0]
    raw = raw.astype(float)
    n_orig = len(raw)

    x_win = raw * np.hanning(n_orig)
    n_fft = next_power_of_two(n_orig)
    x_pad = np.pad(x_win, (0, n_fft - n_orig))

    # 2. Run from-scratch FFT/IFFT and built-in NumPy FFT/IFFT
    X_mine = fft(x_pad)
    X_builtin = np.fft.fft(x_pad)
    x_rec = ifft(X_mine)
    x_builtin_rec = np.fft.ifft(X_builtin)

    # 3. Print error summary
    fft_err = float(np.max(np.abs(X_mine - X_builtin)))
    ifft_err = float(np.max(np.abs(x_rec - x_builtin_rec)))
    rt_err = float(np.max(np.abs(x_rec - x_pad)))
    match = np.allclose(X_mine, X_builtin, atol=1e-10)

    print(f"File:          {WAV_PATH} (fs={fs} Hz, {n_orig} -> {n_fft} samples)")
    print(f"Max |FFT err|: {fft_err:.2e}")
    print(f"Max |IFFT err|:{ifft_err:.2e}")
    print(f"Roundtrip err: {rt_err:.2e}")
    print(f"Match (1e-10): {match}")

    # 4. Plot overlaid spectra and absolute error
    half = n_fft // 2 + 1
    freqs_khz = np.arange(half) * fs / n_fft / 1e3
    mag_mine_db = 20.0 * np.log10(np.abs(X_mine[:half]) / n_orig + 1e-12)
    mag_ref_db = 20.0 * np.log10(np.abs(X_builtin[:half]) / n_orig + 1e-12)
    abs_err = np.abs(X_mine[:half] - X_builtin[:half])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 5.8), sharex=True)

    ax1.axvspan(2, 10, color="g", alpha=0.08, label="Chirp band (2–10 kHz)")
    ax1.plot(freqs_khz, mag_mine_db, color="#1f77b4", lw=1.4, label="From-scratch FFT")
    ax1.plot(freqs_khz, mag_ref_db, color="#ff7f0e", lw=1.1, ls="--", label="Built-in np.fft.fft")
    ax1.set(
        title=f"From-Scratch FFT vs NumPy — d_2.00_01.wav (N={n_fft})",
        ylabel="Magnitude (dB)",
        xlim=(0, fs / 2e3),
    )
    ax1.legend(fontsize=8.5, loc="upper right")
    ax1.grid(alpha=0.3)

    ax2.axvspan(2, 10, color="g", alpha=0.08)
    ax2.semilogy(freqs_khz, np.maximum(abs_err, 1e-17), color="#c0392b", lw=0.8)
    ax2.set(
        title=f"Absolute Error |X_mine - X_builtin| (max = {fft_err:.2e})",
        xlabel="Frequency (kHz)",
        ylabel="Absolute Error",
        ylim=(1e-17, 1e-10),
    )
    ax2.grid(True, which="both", alpha=0.25)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT_PATH, dpi=150)
    plt.close(fig)
    print(f"Saved plot:    {OUT_PATH}")


if __name__ == "__main__":
    main()
