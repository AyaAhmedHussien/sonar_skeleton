"""Matched filter and detection.  Owner: Member 3"""
import numpy as np
from .dsp_scratch import xcorr_loops


def matched_filter(y, x):
    """Apply the matched filter to recording y using reference chirp x.

    For real signals, correlating y with x is equivalent to convolving y
    with the time-reversed chirp x[::-1]. Uses from-scratch xcorr_loops().
    """
    return xcorr_loops(y, x)


def noise_threshold(env_noise, k):
    """median + k*1.4826*MAD"""
    env = np.asarray(env_noise, dtype=float)
    if env.size == 0:
        raise ValueError("env_noise must not be empty")
    med = np.median(env)
    mad = np.median(np.abs(env - med))
    return float(med + k * 1.4826 * mad)


def parabolic(env, n):
    """Sub-sample offset delta."""
    # TODO
    raise NotImplementedError


def detect_echo(env, thr, n_blank):
    """Return (n, delta) of first echo after blanking, or None."""
    # TODO
    raise NotImplementedError


def estimate_distance(n, delta, fs, tau0, temp_c):
    # TODO
    raise NotImplementedError
