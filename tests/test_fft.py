"""Simple unit tests comparing from-scratch FFT/IFFT against NumPy."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.dsp_scratch import fft, ifft, next_pow2, next_power_of_two


def test_next_power_of_two():
    cases = [
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 4),
        (5, 8),
        (16, 16),
        (17, 32),
        (480, 512),
        (16800, 32768),
    ]
    for n, expected in cases:
        assert next_power_of_two(n) == expected
        assert next_pow2(n) == expected


def test_fft_real_signals():
    rng = np.random.default_rng(0)
    for n in [1, 2, 8, 64, 1024]:
        x = rng.standard_normal(n)
        assert np.allclose(fft(x), np.fft.fft(x), atol=1e-10)

    # Deterministic sine + cosine signal
    n = 256
    t = np.arange(n) / n
    sig = np.sin(2 * np.pi * 5 * t) + 0.5 * np.cos(2 * np.pi * 20 * t)
    assert np.allclose(fft(sig), np.fft.fft(sig), atol=1e-10)


def test_fft_complex_signals():
    rng = np.random.default_rng(1)
    for n in [8, 256, 1024]:
        x = rng.standard_normal(n) + 1j * rng.standard_normal(n)
        assert np.allclose(fft(x), np.fft.fft(x), atol=1e-10)


def test_ifft_and_roundtrip():
    rng = np.random.default_rng(2)
    x_real = rng.standard_normal(512)
    x_cplx = rng.standard_normal(512) + 1j * rng.standard_normal(512)

    for x in (x_real, x_cplx):
        X = np.fft.fft(x)
        assert np.allclose(ifft(X), np.fft.ifft(X), atol=1e-10)
        assert np.allclose(ifft(fft(x)), x, atol=1e-10)


def test_invalid_inputs():
    bad_inputs = [
        np.arange(6),
        np.array([]),
        np.zeros((4, 4)),
    ]
    for bad in bad_inputs:
        with pytest.raises(ValueError):
            fft(bad)
        with pytest.raises(ValueError):
            ifft(bad)


if __name__ == "__main__":
    test_next_power_of_two()
    test_fft_real_signals()
    test_fft_complex_signals()
    test_ifft_and_roundtrip()
    test_invalid_inputs()

    rng = np.random.default_rng(0)
    x_real = rng.standard_normal(1024)
    x_cplx = rng.standard_normal(1024) + 1j * rng.standard_normal(1024)

    fft_real_err = np.max(np.abs(fft(x_real) - np.fft.fft(x_real)))
    fft_cplx_err = np.max(np.abs(fft(x_cplx) - np.fft.fft(x_cplx)))
    ifft_real_err = np.max(np.abs(ifft(np.fft.fft(x_real)) - np.fft.ifft(np.fft.fft(x_real))))
    ifft_cplx_err = np.max(np.abs(ifft(np.fft.fft(x_cplx)) - np.fft.ifft(np.fft.fft(x_cplx))))

    print("All FFT unit tests passed!")
    print(f"Max |fft - np.fft.fft|   (N=1024, real):    {fft_real_err:.2e}")
    print(f"Max |fft - np.fft.fft|   (N=1024, complex): {fft_cplx_err:.2e}")
    print(f"Max |ifft - np.fft.ifft| (N=1024, real):    {ifft_real_err:.2e}")
    print(f"Max |ifft - np.fft.ifft| (N=1024, complex): {ifft_cplx_err:.2e}")
