"""Time-domain, spectrum, and spectrogram plots.  Owner: Member 2 (Aya)
Axes labelled with units (Time s, Frequency kHz, Power dB).
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal


def plot_time(x, fs, title="Time-Domain Waveform", ax=None):
    """Plot signal amplitude versus time (s)."""
    created = ax is None
    if created:
        _, ax = plt.subplots(figsize=(9, 3))
    t = np.arange(len(x)) / fs
    ax.plot(t, x, lw=0.7)
    ax.set(title=title, xlabel="Time (s)", ylabel="Amplitude")
    ax.grid(alpha=0.3)
    return ax


def plot_spectrum(x, fs, title="Frequency Spectrum (FFT)", ax=None):
    """Plot Hanning-windowed FFT magnitude spectrum (Frequency kHz vs Power dB)."""
    created = ax is None
    if created:
        _, ax = plt.subplots(figsize=(9, 3.5))
    x = np.asarray(x, dtype=float)
    win = np.hanning(len(x))
    X = np.abs(np.fft.rfft(x * win)) / len(x)
    freqs_khz = np.fft.rfftfreq(len(x), 1.0 / fs) / 1e3
    ax.plot(freqs_khz, 20 * np.log10(X + 1e-12), lw=0.9)
    ax.axvspan(2, 10, color="g", alpha=0.08, label="Chirp band (2–10 kHz)")
    ax.set(title=title, xlabel="Frequency (kHz)", ylabel="Power (dB)", xlim=(0, fs / 2e3))
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    return ax


def plot_spectrogram(x, fs, title="Spectrogram (STFT)", ax=None, vmin=-110):
    """Plot STFT spectrogram (Time s vs Frequency kHz, Power dB)."""
    created = ax is None
    if created:
        _, ax = plt.subplots(figsize=(9, 3.5))
    f, t, S = signal.spectrogram(x, fs, nperseg=512, noverlap=448)
    im = ax.pcolormesh(t, f / 1e3, 10 * np.log10(S + 1e-14), shading="auto", vmin=vmin)
    ax.set(title=title, xlabel="Time (s)", ylabel="Frequency (kHz)", ylim=(0, 16))
    plt.colorbar(im, ax=ax, label="Power (dB)")
    return ax


def plot_signal_overview(x, fs, title="Signal Overview", save_path=None):
    """Combine time-domain waveform, FFT spectrum, and spectrogram in one figure."""
    fig, ax = plt.subplots(3, 1, figsize=(10, 8.5))
    plot_time(x, fs, title=f"1) Time Domain — {title}", ax=ax[0])
    plot_spectrum(x, fs, title=f"2) FFT Spectrum — {title}", ax=ax[1])
    plot_spectrogram(x, fs, title=f"3) Spectrogram (STFT) — {title}", ax=ax[2])
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150)
        plt.close(fig)
    return fig
