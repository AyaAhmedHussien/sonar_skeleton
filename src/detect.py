"""Matched filter and detection.  Owner: Member 3"""


def matched_filter(y, x):
    # TODO
    raise NotImplementedError


def noise_threshold(env_noise, k):
    """median + k*1.4826*MAD"""
    # TODO
    raise NotImplementedError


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
