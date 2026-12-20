"""Chirp design (from scratch — no scipy dependency).  Owner: Member 2 (Aya)
Equations: k=(f1-f0)/T ; phase=2*pi*(f0*t + k/2*t^2) ; x=w(t)*sin(phase)
"""
import numpy as np
from . import config as C


def speed_of_sound(temp_c=C.TEMP_C):
    """Return c in m/s from air temperature (deg C)."""
    return 331.3 + 0.606 * temp_c


def tukey_window(n_samples, alpha=0.2):
    """FROM-SCRATCH Tukey (tapered cosine) window of length n_samples."""
    if alpha <= 0:
        return np.ones(n_samples, dtype=float)
    if alpha >= 1:
        n = np.arange(n_samples, dtype=float)
        return 0.5 * (1.0 - np.cos(2.0 * np.pi * n / (n_samples - 1)))

    n = np.arange(n_samples, dtype=float)
    per = alpha * (n_samples - 1) / 2.0
    w = np.ones(n_samples, dtype=float)
    left = n < per
    right = n > (n_samples - 1) - per
    w[left] = 0.5 * (1.0 + np.cos(np.pi * (n[left] / per - 1.0)))
    w[right] = 0.5 * (1.0 + np.cos(np.pi * ((n[right] - (n_samples - 1)) / per + 1.0)))
    return w


def make_chirp(f0=C.F0, f1=C.F1, T=C.T_CHIRP, fs=C.FS, alpha=0.2):
    """Return Tukey-windowed linear chirp (1-D array of T*fs samples)."""
    t = np.arange(int(round(T * fs))) / fs
    k = (f1 - f0) / T
    phase = 2.0 * np.pi * (f0 * t + 0.5 * k * t ** 2)
    win = tukey_window(len(t), alpha=alpha)
    return win * np.sin(phase)


def range_resolution(f0=C.F0, f1=C.F1, c=None):
    """Return theoretical range resolution in metres: dR = c / (2 * B)."""
    if c is None:
        c = speed_of_sound()
    B = f1 - f0
    return c / (2.0 * B)
