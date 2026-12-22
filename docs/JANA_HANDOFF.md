# Handoff — From-Scratch Radix-2 DIT FFT

**Owner:** **Jana** (Member 3 — FFT section)

---

## What Was Implemented

In `src/dsp_scratch.py` (using only Python and NumPy — no `numpy.fft` or `scipy.fft`):

- `next_power_of_two(n)` (and alias `next_pow2(n)`) — returns the smallest power of 2 ≥ `n` (returns `1` for `n <= 1`).
- `bit_reverse_reorder(x)` — reorders a 1D power-of-two array into bit-reversed index order.
- `fft(x)` — iterative **Radix-2 Cooley-Tukey FFT (Decimation in Time)** for 1D real or complex signals whose length is a power of 2.
- `ifft(X)` — inverse FFT using `fft()` and complex conjugation: `conj(fft(conj(X))) / N`.

Other stubs in `src/dsp_scratch.py` (`xcorr_loops`, `dft`, `xcorr_fft`, `hilbert_envelope`) were left unchanged for the rest of Member 3's work.

---

## How the Algorithm Works

1. **Input validation:** Converts input to 1D `complex128` and checks that `len(x)` is a positive power of 2 (raises `ValueError` otherwise).
2. **Bit-reversal reordering:** Places each sample `x[i]` at the index formed by reversing the binary bits of `i`. This puts pairs in the order needed for bottom-up combining without recursion.
3. **Iterative butterfly stages:** Loops over sub-DFT sizes `2, 4, 8, ..., N`. For each stage (`half = size // 2`), computes twiddle factors `W = exp(-2j * pi * k / size)` for `k = 0..half-1` and updates each block in place (copying `even` first):
   - `X[k] = even + W * odd`
   - `X[k + half] = even - W * odd`
4. **Inverse FFT:** Takes the complex conjugate of `X`, runs `fft()`, conjugates the result again, and divides by `N`.

---

## Files Created / Modified

- **Modified:** `src/dsp_scratch.py` — implemented `next_power_of_two()`, `next_pow2()`, `bit_reverse_reorder()`, `fft()`, and `ifft()`.
- **Created:** `tests/test_fft.py` — unit tests comparing against `np.fft.fft` and `np.fft.ifft`.
- **Created:** `verify_fft_report.py` — simple real-sonar verification script comparing from-scratch FFT/IFFT against NumPy and saving 1 plot.
- **Created:** `report/fft_verification_report.md` — Radix-2 FFT implementation report, verification results, figure, and notes for team review.
- **Created:** `results/figures/fft_imgs/fft_vs_numpy_real_sonar.png` — overlaid spectra + absolute error plot.
- **Created:** `docs/JANA_HANDOFF.md` — this handoff summary for Jana's section.
- **Modified:** `README.md` — added a short FFT section and updated status/docs links.

---

## Validation Results

Verified with both `pytest -v tests/test_fft.py` (`5 passed in 0.59s`) and `python tests/test_fft.py`:

| Test / Check | Result |
|---|---|
| `test_next_power_of_two` | PASSED (`0, 1, 2, 3, 5, 16, 17, 480, 16800` + `next_pow2` alias) |
| `test_fft_real_signals` | PASSED (lengths `1, 2, 8, 64, 1024`, sine/cosine mix, `atol=1e-10`) |
| `test_fft_complex_signals` | PASSED (lengths `8, 256, 1024`, `atol=1e-10`) |
| `test_ifft_and_roundtrip` | PASSED (`ifft` vs `np.fft.ifft` and `ifft(fft(x)) ≈ x`, `atol=1e-10`) |
| `test_invalid_inputs` | PASSED (non-power-of-2 length, empty array, 2D array raise `ValueError`) |

Max absolute error against NumPy (`N = 1024`):

- `fft` vs `np.fft.fft` (real): **`5.42e-14`**
- `fft` vs `np.fft.fft` (complex): **`7.55e-14`**
- `ifft` vs `np.fft.ifft` (real): **`1.91e-15`**
- `ifft` vs `np.fft.ifft` (complex): **`2.10e-15`**

---

## How to Use

```python
import numpy as np
from src.dsp_scratch import fft, ifft, next_power_of_two

x = np.array([1, 2, 3, 4], dtype=float)
n = next_power_of_two(len(x))  # 4 (zero-pad if len(x) is not a power of 2)
X = fft(x)
x_rec = ifft(X)
```

Run the tests and generate report results/figures:

```bash
pytest -v tests/test_fft.py
# or
python tests/test_fft.py

# Verify against NumPy on a real sonar recording + save fft_vs_numpy_real_sonar.png
python verify_fft_report.py
```

See `report/fft_verification_report.md` for the full report, verification results (`max err = 1.20e-15`), figure, and notes.
