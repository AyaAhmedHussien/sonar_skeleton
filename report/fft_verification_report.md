# Radix-2 FFT Implementation Report

**Owner:** **Jana** (Member 3 — FFT section)

## 1. Overview

This implementation computes the **Discrete Fourier Transform (DFT)** using the **iterative Radix-2 Cooley-Tukey algorithm (Decimation in Time)** in `src/dsp_scratch.py`.

Unlike the direct DFT, which requires $O(N^2)$ operations, the FFT reduces the computational complexity to:

$$
O(N\log_2 N)
$$

The implementation uses NumPy for array handling and complex arithmetic, but performs the FFT stages itself rather than calling `numpy.fft` or `scipy.fft`.

## 2. Main Functions

| Function | Purpose |
|---|---|
| `next_power_of_two(n)` | Returns the smallest power of two greater than or equal to `n` (returns `1` for `n <= 1`). |
| `next_pow2(n)` | Alias for `next_power_of_two(n)`. |
| `bit_reverse_reorder(x)` | Rearranges samples into bit-reversed index order. |
| `fft(x)` | Computes the forward FFT using iterative butterfly stages. |
| `ifft(X)` | Computes the inverse FFT using the forward FFT and complex conjugation. |

## 3. How the Algorithm Works

The implementation follows three main steps:

### Step 1: Bit-Reversal Reordering

The input samples are rearranged according to the binary reversal of their indices. This ordering allows the algorithm to combine small groups first and progressively build larger transforms.

For an 8-point input, the index order changes as follows:

| Original index | 3-bit binary | Reversed index |
|---:|:---:|---:|
| 0 | 000 | 0 |
| 1 | 001 | 4 |
| 2 | 010 | 2 |
| 3 | 011 | 6 |
| 4 | 100 | 1 |
| 5 | 101 | 5 |
| 6 | 110 | 3 |
| 7 | 111 | 7 |

### Step 2: Iterative Butterfly Stages

The FFT processes increasingly larger groups of samples. The group size starts at 2 and doubles at every stage:

$$
2,\ 4,\ 8,\ \ldots,\ N
$$

Each butterfly combines two values using addition and subtraction:

$$
A = E + W O
$$

$$
B = E - W O
$$

Here, $E$ and $O$ are the two halves of a group, and $W$ is a twiddle factor.

### Step 3: Twiddle Factors

Twiddle factors provide the required complex rotations:

$$
W_m^k = e^{-j2\pi k/m}
$$

They are calculated for each stage using NumPy's complex exponential function. The butterfly operations then combine the two halves to produce the next stage's results.

## 4. Inverse FFT

The inverse transform reuses the forward FFT through the conjugation identity:

$$
\text{IFFT}(X) = \frac{\overline{\text{FFT}(\overline{X})}}{N}
$$

The `ifft()` function therefore:
1. Takes the complex conjugate of the input spectrum.
2. Applies the implemented `fft()` function.
3. Takes the conjugate of the result and divides by the signal length.

## 5. Input Requirements and Notes

- The FFT input must be a one-dimensional, non-empty array.
- Its length must be a power of two.
- Real and complex input samples are supported.
- `next_power_of_two()` returns `1` for `n <= 1` and can determine a suitable length when zero-padding is needed.
- `bit_reverse_reorder()` is a helper intended for valid power-of-two input lengths; the validation is performed by `fft()`.

**Zero-padding example:**

```python
import numpy as np
from src.dsp_scratch import fft, next_power_of_two

x = np.array([1, 2, 3, 4, 5])
n = next_power_of_two(len(x))
x_padded = np.pad(x, (0, n - len(x)))

X = fft(x_padded)
```

## 6. Usage Example

```python
import numpy as np
from src.dsp_scratch import fft, ifft

x = np.array([1, 2, 3, 4, 5, 6, 7, 8])

# Forward transform
X = fft(x)

# Reconstruct the original signal
x_recovered = ifft(X)

print("Spectrum:", X)
print("Recovered signal:", np.real_if_close(x_recovered))
```

## 7. Verification and Results

Because the FFT and IFFT were written from scratch in `src/dsp_scratch.py`, they were verified against NumPy's built-in `np.fft.fft` and `np.fft.ifft`.

### How to Run

```bash
pytest -v tests/test_fft.py
python verify_fft_report.py
```

### Unit Tests (`tests/test_fft.py`)

- `pytest -v tests/test_fft.py`: **5 passed** (`test_next_power_of_two`, `test_fft_real_signals`, `test_fft_complex_signals`, `test_ifft_and_roundtrip`, `test_invalid_inputs`).
- `python tests/test_fft.py` (`N = 1024`):
  - Max `|fft - np.fft.fft|` (real): **`5.42e-14`**
  - Max `|fft - np.fft.fft|` (complex): **`7.55e-14`**
  - Max `|ifft - np.fft.ifft|` (real): **`1.91e-15`**
  - Max `|ifft - np.fft.ifft|` (complex): **`2.10e-15`**

### Real Sonar Recording (`verify_fft_report.py`)

Tested on `data/recordings/d_2.00_01.wav` (`fs = 48,000 Hz`, Hanning-windowed, `16,800` samples zero-padded to `N = 32,768`).

| Check | Result |
|---|---|
| Max `\|fft(x) - np.fft.fft(x)\|` | **`1.20e-15`** |
| Max `\|ifft(X_mine) - np.fft.ifft(X_builtin)\|` | **`1.77e-17`** |
| Roundtrip `\|ifft(fft(x)) - x\|` | **`1.37e-17`** |
| `np.allclose(..., atol=1e-10)` | **`True`** |

![FFT Verification on Real Sonar Signal](../results/figures/fft_imgs/fft_vs_numpy_real_sonar.png)

*Figure: Verification of the from-scratch Radix-2 DIT FFT against NumPy's `np.fft.fft` on a real 2.00 m sonar recording (`d_2.00_01.wav`, zero-padded to `N = 32,768`): overlaid magnitude spectra (top) and absolute error (bottom, max error `1.20e-15`).*

### Understanding the Figure & Max Error (Notes)

- **Top graph (Spectrum Comparison):**
  - The x-axis is **Frequency (0 to 24 kHz)** and the y-axis is **Magnitude (dB)**.
  - The green shaded band (`2–10 kHz`) marks the sonar chirp's frequency range, where the signal is strongest.
  - The **solid blue line** (from-scratch FFT) and the **dashed orange line** (NumPy `np.fft.fft`) lie completely on top of each other, showing they produce the same spectrum.
- **Bottom graph (Absolute Error):**
  - Zooms in on the exact difference `|your_FFT - numpy_FFT|` at every frequency. It stays around `10^-16` to `10^-15` across the entire frequency range.
- **What "Max Error (`1.20e-15`)" means:**
  - Across all `32,768` output points, we compute `|your_answer - numpy_answer|` and take the **largest single difference**.
  - `1.20e-15` means `0.0000000000000012` (14 zeros after the decimal point).
  - It is not literally `0` because IEEE-754 `float64` numbers store about 15–16 digits of accuracy; doing the operations in a slightly different order creates tiny rounding differences at the 15th decimal place (**floating-point rounding error / machine precision**).
  - **Max `|IFFT err| = 1.77e-17`** means `ifft()` matches `np.fft.ifft()` to ~17 decimal places, and **roundtrip error `= 1.37e-17`** means applying `fft()` then `ifft()` recovers the original signal (`0.0000000000000000137` max difference).
- **One-sentence presentation summary:**
  > *"We verified our from-scratch Radix-2 FFT against NumPy's built-in FFT on a real 2 m sonar recording (`N = 32,768`). The two spectra overlap completely, with a maximum difference of `1.20e-15` — purely double-precision rounding error — confirming our implementation is exact."*

## 8. Summary

The implementation builds the FFT from its fundamental operations: bit-reversal reordering, twiddle-factor calculation, and iterative butterfly combinations. It also provides an inverse transform using the same forward FFT implementation.

This makes the code suitable for demonstrating the Radix-2 FFT algorithm and using it in DSP tasks such as frequency analysis and FFT-based cross-correlation.
