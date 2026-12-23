"""Simple unit tests for Amplitude Threshold Detection (mu + 5*sigma)."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config as C
from src.chirp import speed_of_sound
from src.filters import apply_filter, design_filter
from src.ranging_methods import amplitude_threshold_detect


def _burst(n_len, fs, f_hz=5_000.0):
    t = np.arange(n_len) / fs
    return np.hanning(n_len) * np.sin(2.0 * np.pi * f_hz * t)


def test_synthetic_echo_detection():
    fs = C.FS
    c = speed_of_sound(C.TEMP_C)
    d_true = 2.00

    rng = np.random.default_rng(0)
    sig = rng.normal(0.0, 1e-4, int(0.15 * fs))

    burst_n = int(0.002 * fs)  # short 2 ms pulse
    direct_idx = int(0.050 * fs)
    echo_idx = direct_idx + int(round(2.0 * d_true / c * fs))
    sig[direct_idx : direct_idx + burst_n] += 0.05 * _burst(burst_n, fs)
    sig[echo_idx : echo_idx + burst_n] += 0.02 * _burst(burst_n, fs)

    res = amplitude_threshold_detect(
        sig,
        fs=fs,
        params={"noise_window": (0.005, 0.040), "blank_s": 0.004},
    )

    assert res["thr"] == pytest.approx(res["mu"] + 5.0 * res["sigma"])
    assert res["range"] is not None
    assert abs(res["range"] - d_true) < 0.03
    assert res["echo_time"] == pytest.approx(2.0 * res["range"] / c)


def test_noise_only_returns_no_echo():
    rng = np.random.default_rng(1)
    noise = rng.normal(0.0, 1e-4, int(0.15 * C.FS))
    res = amplitude_threshold_detect(noise, fs=C.FS, params={"noise_window": (0.005, 0.040)})

    assert res["range"] is None
    assert res["echo_idx"] is None
    assert res["echo_time"] is None


def test_real_sonar_recording():
    fs, x = wavfile.read("data/recordings/d_2.00_01.wav")
    sos, _ = design_filter(fs, kind="cheby2")
    rxf = apply_filter(sos, x.astype(float))

    res = amplitude_threshold_detect(rxf, fs=fs)

    assert res["mu"] > 0
    assert res["sigma"] > 0
    assert res["thr"] == pytest.approx(res["mu"] + 5.0 * res["sigma"])
    assert res["direct"] is not None
    assert res["env"].shape == rxf.shape
