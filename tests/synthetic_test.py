"""Debugging only (synthetic signals). Report results must come from real recordings."""
from pathlib import Path
import sys
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config as C
from src.chirp import make_chirp, speed_of_sound
from src.detect import (
    detect_echo,
    estimate_distance,
    matched_filter,
    noise_threshold,
)
from src.ranging_methods import method_a


def make_synthetic_shot(chirp, d_true, tau0, fs, temp_c, echo_amp=0.05, noise_std=0.05, rng=None):
    """Build a synthetic recording with a direct chirp at tau0 and an echo at d_true."""
    rng = rng or np.random.default_rng(0)
    n_rec = int(round(C.REC_DURATION * fs))
    sig = rng.normal(0.0, noise_std, size=n_rec)

    d_idx = int(round(tau0 * fs))
    sig[d_idx : d_idx + len(chirp)] += 1.0 * chirp

    if d_true is not None:
        c = speed_of_sound(temp_c)
        echo_idx = int(round((tau0 + 2.0 * d_true / c) * fs))
        sig[echo_idx : echo_idx + len(chirp)] += echo_amp * chirp
    return sig


def main():
    rng = np.random.default_rng(7)
    fs = C.FS
    temp_c = C.TEMP_C
    c = speed_of_sound(temp_c)
    tau0 = 0.020
    chirp = make_chirp(fs=fs)
    n_blank = int(round((tau0 + 2.0 * C.GUARD_RANGE / c) * fs))

    print(f"Synthetic sanity check (fs={fs} Hz, T={temp_c} C, c={c:.2f} m/s, tau0={tau0:.3f} s)")
    for d_true in (0.50, 1.00, 1.50, 2.00, 3.00):
        sig = make_synthetic_shot(chirp, d_true, tau0, fs, temp_c, rng=rng)
        mf = matched_filter(sig, chirp)
        env = np.abs(signal.hilbert(mf))
        thr = noise_threshold(env[n_blank:], k=6.0)
        hit = detect_echo(env, thr, n_blank)
        assert hit is not None, f"Missed synthetic echo at {d_true:.2f} m"

        n, delta = hit
        d_est = estimate_distance(n, delta, fs, tau0, temp_c)
        err_cm = abs(d_est - d_true) * 100.0
        status = "PASS" if err_cm < 1.0 else "FAIL"
        print(f"  d_true = {d_true:.2f} m | d_est = {d_est:.4f} m | err = {err_cm:.2f} cm | [{status}]")
        assert err_cm < 1.0, f"Error too large at {d_true:.2f} m: {err_cm:.2f} cm"

    # End-to-end check on method_a() (high-SNR echo too, verifying sidelobe immunity via argmax)
    sig_2m = make_synthetic_shot(chirp, 2.00, tau0, fs, temp_c, echo_amp=0.3, rng=rng)
    res = method_a(sig_2m, chirp, fs=fs)
    assert res["range"] is not None, "method_a missed synthetic 2.00 m echo"
    err_a_cm = abs(res["range"] - 2.00) * 100.0
    status_a = "PASS" if err_a_cm < 1.0 else "FAIL"
    print(f"  method_a (2.00 m)  | d_est = {res['range']:.4f} m | err = {err_a_cm:.2f} cm | SNR = {res['snr_db']:.1f} dB | [{status_a}]")
    assert err_a_cm < 1.0

    # No-echo check (direct path + noise only)
    sig_empty = make_synthetic_shot(chirp, None, tau0, fs, temp_c, rng=rng)
    env_empty = np.abs(signal.hilbert(matched_filter(sig_empty, chirp)))
    thr_empty = noise_threshold(env_empty[n_blank:], k=6.0)
    hit_empty = detect_echo(env_empty, thr_empty, n_blank)
    assert hit_empty is None, f"False positive on noise-only shot: {hit_empty}"
    print("  no-echo shot       | detect_echo returned None | [PASS]")


if __name__ == "__main__":
    main()
