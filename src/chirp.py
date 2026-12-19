"""Chirp design.  Owner: Member 2
Equations: k=(f1-f0)/T ; phase=2*pi*(f0*t + k/2*t^2) ; x=w(t)*sin(phase)
"""


def speed_of_sound(temp_c=20.0):
    """Return c in m/s from temperature."""
    # TODO
    raise NotImplementedError


def make_chirp(f0, f1, T, fs):
    """Return windowed linear chirp (1-D array of T*fs samples)."""
    # TODO
    raise NotImplementedError


def range_resolution(f0, f1, c=343.0):
    """Return theoretical range resolution in metres."""
    # TODO
    raise NotImplementedError
