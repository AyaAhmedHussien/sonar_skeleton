"""From-scratch algorithms.  Owner: Member 3 (Jana — FFT)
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


def next_power_of_two(n):
    """Return the smallest power of 2 that is >= n."""
    if n <= 1:
        return 1
    p = 1
    while p < n:
        p *= 2
    return p


def next_pow2(n):
    """Alias for next_power_of_two()."""
    return next_power_of_two(n)


def bit_reverse_reorder(x):
    """Reorder a 1D power-of-two array into bit-reversed index order."""
    n = len(x)
    bits = n.bit_length() - 1
    out = np.empty(n, dtype=np.complex128)
    for i in range(n):
        rev = 0
        for b in range(bits):
            rev = (rev << 1) | ((i >> b) & 1)
        out[rev] = x[i]
    return out


def fft(x):
    """Iterative Radix-2 Cooley-Tukey FFT (Decimation in Time)."""
    x = np.asarray(x, dtype=np.complex128)
    if x.ndim != 1:
        raise ValueError("Input must be a 1D array.")
    n = len(x)
    if n == 0 or (n & (n - 1)) != 0:
        raise ValueError("Input length must be a power of 2.")

    X = bit_reverse_reorder(x)

    size = 2
    while size <= n:
        half = size // 2
        twiddles = np.exp(-2j * np.pi * np.arange(half) / size)
        for start in range(0, n, size):
            even = X[start : start + half].copy()
            odd = twiddles * X[start + half : start + size]
            X[start : start + half] = even + odd
            X[start + half : start + size] = even - odd
        size *= 2

    return X


def ifft(X):
    """Inverse FFT computed using fft() and complex conjugation."""
    X = np.asarray(X, dtype=np.complex128)
    return np.conj(fft(np.conj(X))) / len(X)


def xcorr_fft(y, x):
    """Correlation via FFT with zero-padding L >= N+M-1."""
    # TODO
    raise NotImplementedError


def hilbert_envelope(s):
    """Envelope via FFT: zero negative freqs, double positives, IFFT, abs."""
    # TODO
    raise NotImplementedError
