"""From-scratch algorithms.  Owner: Member 3
No numpy.fft / scipy.signal inside these functions. Verify each against the library.
"""


import numpy as np


def xcorr_loops(y, x):
    """r[n] = sum_m y[m+n]*x[m]. Nested loops.

    Computes lags n = 0, ..., len(y) - 1, matching:
        scipy.signal.correlate(y, x, mode="full")[len(x) - 1 : len(x) - 1 + len(y)]
    """
    y_list = np.asarray(y, dtype=float).tolist()
    x_list = np.asarray(x, dtype=float).tolist()
    N = len(y_list)
    M = len(x_list)

    r = [0.0] * N
    for n in range(N):
        acc = 0.0
        limit = min(M, N - n)  # stop before m + n goes past the end of y
        for m in range(limit):
            acc += y_list[m + n] * x_list[m]
        r[n] = acc
    return np.array(r, dtype=float)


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
