"""Filter design, verification, from-scratch biquad filter, and plots.
Owner: Member 2 (Aya)

Default filter: IIR Chebyshev Type II band-pass (order 7, 14 poles), chosen
after comparing Elliptic, Chebyshev I, Chebyshev II, Butterworth, and FIR Kaiser
on the same specification and 25 real recordings (see docs/bandpass_filter_comparison_report.md).
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from . import config as C

# Written filter specification
SPEC = dict(
    fs=C.FS,
    passband=(2_000, 10_000),   # Hz (matches linear chirp sweep)
    stopband=(1_000, 12_000),   # Hz (attenuate < 1 kHz and > 12 kHz)
    max_passband_ripple_db=1.0, # Ap (dB)
    min_stopband_atten_db=40.0, # As (dB)
)


def design_filter(fs=C.FS, kind="cheby2", spec=SPEC):
    """Return (sos, order) for the band-pass filter.

    kind: 'cheby2' (default), 'ellip', 'cheby1', or 'butter'.
    """
    wp, ws = spec["passband"], spec["stopband"]
    rp, rs = spec["max_passband_ripple_db"], spec["min_stopband_atten_db"]

    if kind == "cheby2":
        n, wn = signal.cheb2ord(wp, ws, rp, rs, fs=fs)
        sos = signal.cheby2(n, rs, wn, btype="bandpass", output="sos", fs=fs)
    elif kind == "ellip":
        n, wn = signal.ellipord(wp, ws, rp, rs, fs=fs)
        sos = signal.ellip(n, rp, rs, wn, btype="bandpass", output="sos", fs=fs)
    elif kind == "cheby1":
        n, wn = signal.cheb1ord(wp, ws, rp, rs, fs=fs)
        sos = signal.cheby1(n, rp, wn, btype="bandpass", output="sos", fs=fs)
    elif kind == "butter":
        n, wn = signal.buttord(wp, ws, rp, rs, fs=fs)
        sos = signal.butter(n, wn, btype="bandpass", output="sos", fs=fs)
    else:
        raise ValueError(f"Unknown filter kind: {kind!r}")
    return sos, n


def verify_filter(sos, fs=C.FS, spec=SPEC):
    """Verify measured response and stability against the written spec."""
    w, h = signal.sosfreqz(sos, worN=16384, fs=fs)
    mag = 20 * np.log10(np.abs(h) + 1e-12)
    pb = (w >= spec["passband"][0]) & (w <= spec["passband"][1])
    sb = (w <= spec["stopband"][0]) | (w >= spec["stopband"][1])
    ripple = float(mag[pb].max() - mag[pb].min())
    atten = float(-mag[sb].max())
    poles = signal.sos2zpk(sos)[1]
    return dict(
        passband_ripple_db=ripple,
        stopband_atten_db=atten,
        ripple_ok=ripple <= spec["max_passband_ripple_db"] + 1e-6,
        atten_ok=atten >= spec["min_stopband_atten_db"] - 1e-6,
        stable=bool(np.all(np.abs(poles) < 1.0)),
    )


def apply_filter(sos, x, use_scratch=True):
    """Filter x using cascaded biquad difference equations by default.

    Set use_scratch=False only for benchmarking/verification against scipy.signal.sosfilt.
    Constant latency cancels out because range uses the difference between
    the echo peak and the direct-path peak after the same filter.
    """
    if use_scratch:
        return difference_equation_filter(sos, x)
    return signal.sosfilt(sos, x)


def difference_equation_filter(sos, x):
    """FROM-SCRATCH cascade of biquad sections (Direct Form I):
        y[n] = (b0*x[n] + b1*x[n-1] + b2*x[n-2] - a1*y[n-1] - a2*y[n-2]) / a0
    """
    y = np.asarray(x, dtype=float).tolist()
    for b0, b1, b2, a0, a1, a2 in np.asarray(sos, dtype=float):
        x1 = x2 = y1 = y2 = 0.0
        out = [0.0] * len(y)
        for n, xn in enumerate(y):
            yn = (b0 * xn + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0
            x2, x1 = x1, xn
            y2, y1 = y1, yn
            out[n] = yn
        y = out
    return np.array(y)


def plot_response(sos, fs=C.FS, title="Filter Frequency Response", spec=SPEC, save_path=None):
    """Plot Magnitude (dB) and Phase (rad) with specification lines."""
    w, h = signal.sosfreqz(sos, worN=16384, fs=fs)
    mag_db = 20 * np.log10(np.abs(h) + 1e-12)
    phase = np.unwrap(np.angle(h))

    fig, ax = plt.subplots(2, 1, figsize=(9.5, 6.5), sharex=True)
    ax[0].plot(w / 1e3, mag_db, lw=1.2)
    ax[0].axvspan(spec["passband"][0] / 1e3, spec["passband"][1] / 1e3,
                  color="g", alpha=0.08, label="Passband (2–10 kHz)")
    ax[0].axhline(-spec["max_passband_ripple_db"], color="orange", ls="--", lw=0.9, label="-1 dB max ripple")
    ax[0].axhline(-spec["min_stopband_atten_db"], color="r", ls="--", lw=0.9, label="-40 dB min atten")
    ax[0].set(ylim=(-90, 5), ylabel="Magnitude (dB)", title=title)
    ax[0].legend(fontsize=8)
    ax[0].grid(alpha=0.3)

    ax[1].plot(w / 1e3, phase, lw=1.0)
    ax[1].set(xlim=(0, 20), xlabel="Frequency (kHz)", ylabel="Unwrapped Phase (rad)", title="Phase Response")
    ax[1].grid(alpha=0.3)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150)
        plt.close(fig)
    return fig


def plot_pole_zero(sos, title="Pole-Zero Plot", save_path=None):
    """Plot zeros and poles relative to the unit circle."""
    z, p, _ = signal.sos2zpk(sos)
    th = np.linspace(0, 2 * np.pi, 400)

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.plot(np.cos(th), np.sin(th), "k:", lw=0.9, label="Unit circle")
    ax.plot(z.real, z.imag, "o", mfc="none", label=f"Zeros ({len(z)})")
    ax.plot(p.real, p.imag, "x", label=f"Poles ({len(p)})")
    ax.set(aspect="equal", xlabel="Real", ylabel="Imag", title=title)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150)
        plt.close(fig)
    return fig
