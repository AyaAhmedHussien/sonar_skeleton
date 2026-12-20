"""Shared parameters for the chirp sonar project.

Sampling-rate justification
---------------------------
Chirp sweeps F0..F1 = 2..10 kHz  ->  highest frequency F_max = 10 kHz.
Nyquist: fs > 2 * 10 kHz = 20 kHz.  We use fs = 48 kHz (native rate of most
laptop sound cards, avoiding hardware resampling) = 4.8x F_max, leaving
headroom for the band-pass filter transition band (up to 12 kHz) and avoiding aliasing.
Theoretical range resolution (pulse compression):
    dR = c / (2 * B) = 343 / (2 * 8000) = 2.14 cm
Range sample spacing:
    c / (2 * fs) = 3.6 mm  (finer than the resolution).
"""

FS = 48_000            # Hz (sampling rate)
F0, F1 = 2_000, 10_000 # Hz (linear chirp sweep)
T_CHIRP = 0.010        # s  (chirp duration)
REC_DURATION = 0.350   # s  (covers ~225-230 ms laptop latency + echoes up to 5 m+)
MAX_RANGE = 5.0        # m  (maximum search range)
GUARD_RANGE = 0.46     # m  (blanked after direct path to reject laptop body/screen echoes)
TEMP_C = 25.0          # deg C (room air temperature)
