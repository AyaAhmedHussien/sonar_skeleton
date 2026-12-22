"""Compare from-scratch xcorr_loops against scipy.signal.correlate; print max difference and run time."""
from pathlib import Path
import sys
import time
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config as C
from src.chirp import make_chirp
from src.dsp_scratch import xcorr_loops


def scipy_xcorr(y, x):
    """Reference non-negative lags matching xcorr_loops(y, x)."""
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    if len(y) == 0:
        return np.array([], dtype=float)
    if len(x) == 0:
        return np.zeros(len(y), dtype=float)
    full = signal.correlate(y, x, mode="full")
    return full[len(x) - 1 : len(x) - 1 + len(y)]


def check_case(name, y, x, tol=1e-10):
    t0 = time.perf_counter()
    got = xcorr_loops(y, x)
    t_scratch = time.perf_counter() - t0

    t1 = time.perf_counter()
    ref = scipy_xcorr(y, x)
    t_scipy = time.perf_counter() - t1

    max_err = float(np.max(np.abs(got - ref))) if len(ref) else 0.0
    status = "PASS" if max_err <= tol and got.shape == ref.shape else "FAIL"
    ratio = f"{t_scratch / t_scipy:.1f}x slower" if t_scipy > 0 else "n/a"
    print(
        f"[{status}] {name:<26s} | max_err = {max_err:.3e} | "
        f"scratch = {t_scratch:.4f}s | scipy = {t_scipy:.6f}s ({ratio})"
    )
    assert status == "PASS", f"{name} failed (max_err={max_err:.3e}, shapes {got.shape} vs {ref.shape})"


def main():
    rng = np.random.default_rng(42)

    check_case("random (500 x 50)", rng.standard_normal(500), rng.standard_normal(50))
    check_case("M > N (20 x 50)", rng.standard_normal(20), rng.standard_normal(50))
    check_case("empty y (0 x 5)", np.array([]), np.array([1.0, 2.0, 3.0, 4.0, 5.0]))
    check_case("empty x (5 x 0)", np.array([1.0, 2.0, 3.0, 4.0, 5.0]), np.array([]))

    chirp = make_chirp()
    n_rec = int(round(C.REC_DURATION * C.FS))
    sig = rng.standard_normal(n_rec)
    sig[10800 : 10800 + len(chirp)] += 0.8 * chirp
    check_case(f"sonar ({n_rec} x {len(chirp)})", sig, chirp)


if __name__ == "__main__":
    main()
