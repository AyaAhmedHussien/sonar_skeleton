"""Matched filter and detection.  Owner: Member 3"""
import numpy as np
from .chirp import speed_of_sound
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
    """Sub-sample offset delta around peak index n."""
    if n <= 0 or n >= len(env) - 1:
        return 0.0
    a, b, c = float(env[n - 1]), float(env[n]), float(env[n + 1])
    den = a - 2.0 * b + c
    if den == 0.0:
        return 0.0
    return 0.5 * (a - c) / den


def detect_echo(env, thr, n_blank):
    """Return (n, delta) of first echo after blanking, or None."""
    env = np.asarray(env, dtype=float)
    start = max(0, int(n_blank))
    if start >= len(env):
        return None

    above = env[start:] > thr
    if not np.any(above):
        return None

    # Find the first contiguous region above threshold after n_blank
    first = int(np.argmax(above))
    end = first
    while end < len(above) and above[end]:
        end += 1

    # Take the peak inside that region so parabolic() sits on a true maximum
    n = start + first + int(np.argmax(env[start + first : start + end]))
    delta = parabolic(env, n)
    return n, delta


def estimate_distance(n, delta, fs, tau0, temp_c):
    """Convert echo sample position (n + delta) into distance in meters.

    Uses calibration model tau_measured = (2 / c) * d + tau0, where tau0
    is the system/direct-path delay in seconds and c depends on temp_c.
    """
    c = speed_of_sound(temp_c)
    t_echo = (n + delta) / fs - tau0
    return float(c * t_echo / 2.0)
