"""Filter design and plots.  Owner: Member 2
Write the specs (passband, stopband, Ap, As) in the report first.
"""


def design_filter(fs):
    """Return (sos, order) for the bandpass filter."""
    # TODO
    raise NotImplementedError


def apply_filter(sos, x):
    """Filter x. Decide: sosfilt (delay) or sosfiltfilt (zero-phase)."""
    # TODO
    raise NotImplementedError


def difference_equation_filter(sos, x):
    """FROM-SCRATCH filter: implement y[n] = b0x[n]+b1x[n-1]+b2x[n-2]-a1y[n-1]-a2y[n-2]
    per biquad section; compare with the library."""
    # TODO
    raise NotImplementedError


def plot_response(sos, fs):
    """Magnitude (dB) + phase, with spec lines."""
    # TODO
    raise NotImplementedError


def plot_pole_zero(sos):
    """Pole-zero plot with unit circle."""
    # TODO
    raise NotImplementedError
