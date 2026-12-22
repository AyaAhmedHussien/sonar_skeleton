# From-Scratch Radix-2 DIT FFT — Verification Report

**Owner:** **Jana** (Member 3 — FFT section)

Short verification of the from-scratch **Radix-2 Cooley-Tukey FFT (Decimation in Time)** against NumPy's built-in `np.fft.fft` / `np.fft.ifft`.

---

## Files

| File | Purpose |
|---|---|
| `src/dsp_scratch.py` | From-scratch `fft()`, `ifft()`, `next_power_of_two()` (`next_pow2()`), and `bit_reverse_reorder()` |
| `tests/test_fft.py` | Unit tests checking correctness against NumPy and invalid input handling |
| `verify_fft_report.py` | Simple check on a real sonar recording (`data/recordings/d_2.00_01.wav`) that prints errors and saves 1 plot |
| `results/figures/fft_imgs/fft_vs_numpy_real_sonar.png` | Overlaid spectra + absolute error plot for the report |
| `docs/JANA_HANDOFF.md` | Short handoff summary for Jana's section |

---

## How It Works

- **Bit-reversal reordering:** Reorders the 1D power-of-two input so pairs can be combined iteratively without recursion.
- **Iterative butterfly stages:** Loops over sizes `2, 4, 8, ..., N`, applying twiddle factors $W_{\text{size}}^k = e^{-j2\pi k/\text{size}}$ to update `even + W * odd` and `even - W * odd`.
- **Inverse FFT:** Computes `ifft(X)` as `conj(fft(conj(X))) / N`.
- **Padding helper:** `next_power_of_two(n)` rounds a signal length (e.g. `16,800`) up to a power of 2 (`32,768`).

---

## How to Run

```bash
pytest -v tests/test_fft.py
python verify_fft_report.py
```

---

## Verification Results

### 1. Unit Tests (`tests/test_fft.py`)
- `pytest -v tests/test_fft.py`: **5 passed** (`next_power_of_two`, real FFT, complex FFT, IFFT + roundtrip, invalid inputs).

### 2. Real Sonar Recording (`verify_fft_report.py`)
Input: `data/recordings/d_2.00_01.wav` (`fs = 48,000 Hz`, Hanning-windowed, `16,800` samples zero-padded to `N = 32,768`).

| Check | Result |
|---|---|
| Max `|fft(x) - np.fft.fft(x)|` | **`1.20e-15`** |
| Max `|ifft(X_mine) - np.fft.ifft(X_builtin)|` | **`1.77e-17`** |
| Roundtrip `|ifft(fft(x)) - x|` | **`1.37e-17`** |
| `np.allclose(..., atol=1e-10)` | **`True`** |

---

## Report Figure — `fft_vs_numpy_real_sonar.png`

- **Top panel:** Magnitude spectrum (dB) of `d_2.00_01.wav` (`2–10 kHz` chirp band shaded green) comparing the from-scratch FFT (solid blue) against built-in `np.fft.fft` (dashed orange). The two curves overlap completely.
- **Bottom panel:** Pointwise absolute error `|X_mine - X_builtin|` on a log scale, peaking at **`1.20e-15`**.
- **Suggested report caption:**
  > *Figure: Verification of the from-scratch Radix-2 DIT FFT against NumPy's `np.fft.fft` on a real 2.00 m sonar recording (`d_2.00_01.wav`, zero-padded to `N = 32,768`): overlaid magnitude spectra (top) and absolute error (bottom, max error `1.20e-15`).*
