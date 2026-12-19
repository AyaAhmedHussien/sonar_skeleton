"""From-scratch algorithms.  Owner: Member 3
No numpy.fft / scipy.signal inside these functions. Verify each against the library.
"""


def xcorr_loops(y, x):
    """r[n] = sum_m y[m+n]*x[m]. Nested loops."""
    # TODO
    raise NotImplementedError


def dft(x):
    """Direct O(N^2) DFT."""
    # TODO
    raise NotImplementedError


def fft(x):
    """Radix-2 Cooley-Tukey (len power of 2)."""
    # TODO
    raise NotImplementedError


def ifft(X):
    """Inverse FFT using fft()."""
    # TODO
    raise NotImplementedError


def next_pow2(n):
    # TODO
    raise NotImplementedError


def xcorr_fft(y, x):
    """Correlation via FFT with zero-padding L >= N+M-1."""
    # TODO
    raise NotImplementedError


def hilbert_envelope(s):
    """Envelope via FFT: zero negative freqs, double positives, IFFT, abs."""
    # TODO
    raise NotImplementedError
