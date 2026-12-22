## Project Overview

**Simple Audio Sonar Ranging System** uses sound to detect surrounding objects and calculate their distances.

The sonar system emits a signal and waits it to reflect and return back and use travel time to calculate distance just like Submarines, bats and parking sensors all work this way and in embedded systems like using ultrasonic sensor.


The system works by:

1. Playing a sound signal (such as a chirp) through a speaker.
2. The sound travels through the air and reflects when it hits an object.
3. A microphone records the reflected sound (echo).
4. We process the recorded signal to remove noise and detect the echo.
5. Calculate the object's distance using the time difference between transmitting the sound and receiving its echo.

**Distance equation:**

$$Distance = \frac{Speed\ of\ Sound \times Echo\ Time}{2}$$

We divide by 2 because the sound travels to the object and back.

**What is a Chirp Signal?**

A chirp signal is a waveform whose frequency continuously increases (Up-Chirp) or decreases (Down-Chirp) over time.

**Why do we use it?**

We use chirp signals to create a distinguishable frequency pattern that can be detected in the received echo using a Matched Filter (Cross-Correlation).

This allows us to:

- Detect weak echoes even in noisy environments.
    
- Estimate the echo's time delay.
    
- Perform pulse compression, producing a sharp peak for better detection and range resolution.
    

**One important thing to remember:** The Matched Filter doesn't convert the chirp into a single frequency. It produces a sharp correlation peak when it finds a match with the transmitted chirp.

---

## Sonar System Stages

The microphone records a signal containing several things:

-   **Transmitted signal:** The sound we intentionally played.
-   **Echo:** The reflected sound that returns from the object.
-   **Noise:** Unwanted sounds, such as background noise, microphone
    noise, and other reflections.
-   **Echo arrival time:** The moment the reflected sound reaches the
    microphone.


**Challenges** 

are the noise solved with filter design
detecting the echo we will show two different algorithms

```
1. Recording and Sending the signal 
2. Noise Removal - Filter Design
3. Analyzing original and processed signals
4.  Echo Detection
	1. Amplitude Threshold
	2. Matched Filter
5.  Distance Calculation
```
### 1. Recording and Sending the signal 

#### Chirp Frequency Range ($2\text{ kHz} - 10\text{ kHz}$)

* **Lower Bound ($2\text{ kHz}$):** Chosen to avoid common low-frequency ambient noise, including electrical hum, cooling fan noise, and human speech (which are primarily concentrated below $2\text{ kHz}$).
* **Upper Bound ($10\text{ kHz}$):** Provides a wide bandwidth of $B = 10\text{ kHz} - 2\text{ kHz} = 8\text{ kHz}$, yielding high range resolution:
  $$\Delta R = \frac{c}{2 B} = \frac{343}{2 \times 8000} \approx 2.1\text{ cm}$$
* **Hardware Constraints:** Staying at or below $10\text{ kHz}$ ensures operation within the high-efficiency range of standard laptop speakers and microphones, whose sensitivity typically drops off above $10\text{ kHz}$.

### 2.  Noise Removal - Filter Design

#### Sampling Rate Selection ($f_s = 48\text{ kHz}$)

The sampling rate of $48,000\text{ Hz}$ configured in `sonar/config.py` is based on four engineering justifications (in order of priority):

1. **Nyquist Criterion & Anti-Aliasing**
   * With a maximum chirp frequency of $F_{\text{max}} = 10\text{ kHz}$, the minimum Nyquist rate required is $2 \times 10\text{ kHz} = 20\text{ kHz}$.
   * Choosing $48\text{ kHz}$ provides an oversampling factor of $4.8\times$, ensuring a wide safety margin against aliasing.

2. **Native Hardware Rate**
   * Most laptop sound cards and microphones operate natively at $48\text{ kHz}$.
   * Using the native rate prevents the OS or hardware from performing resampling, which can distort the chirp waveform and introduce unnecessary latency.

3. **Filter Transition Band**
   * The band-pass filter uses a passband up to $10\text{ kHz}$ and a stopband starting at $12\text{ kHz}$.
   * Because the Nyquist limit is $f_s / 2 = 24\text{ kHz}$, the filter has a comfortable $12\text{ kHz}$ transition region to achieve a $40\text{ dB}$ roll-off before reaching the end of the spectrum.

4. **Sample Spacing Resolution**
   * At $48\text{ kHz}$, the physical distance represented between consecutive samples is:
     $$\Delta R_{\text{sample}} = \frac{c}{2 f_s} \approx \frac{343}{2 \times 48000} \approx 3.6\text{ mm}$$
   * This is significantly finer than the chirp's range resolution ($\approx 2.1\text{ cm}$), enabling millimeter-level accuracy when detecting echo peaks.

#### The Radix-2 Fast Fourier Transform

##### 1. Introduction

The Discrete Fourier Transform (DFT) converts a signal of N samples from the time domain to the frequency domain:

$$X[k] = \sum_{n=0}^{N-1} x[n]\, W_N^{nk}, \qquad W_N = e^{-j2\pi/N}, \qquad k = 0, 1, \ldots, N-1$$

Computing this sum directly takes on the order of N² operations, which becomes expensive for long signals. The Fast Fourier Transform (FFT) computes the same result in the order of N log₂ N operations. This report describes the radix-2 Cooley-Tukey algorithm with decimation in time, which requires N to be a power of two.

##### 2. Core Idea: Divide and Conquer

The input is split into its even-indexed and odd-indexed samples. The N-point DFT can then be written using two DFTs of length N/2:

$$X[k] = E[k] + W_N^{k}\, O[k]$$

$$X[k + N/2] = E[k] - W_N^{k}\, O[k]$$

for k = 0, 1, …, N/2 − 1, where E[k] is the DFT of the even-indexed samples and O[k] is the DFT of the odd-indexed samples.

The second equation costs almost nothing extra. E[k] and O[k] repeat every N/2 points, and the factor W_N^k only changes sign after half a period. The same split is applied again to each half until only single samples remain, and the DFT of a single sample is the sample itself.

##### 3. Algorithm Stages

The algorithm is carried out iteratively, building from the smallest transforms up to the full one.

###### 3.1 Bit-Reversal Ordering

Repeatedly separating even and odd samples leaves the input in bit-reversed order: each sample's new position is its index with the binary digits reversed. For N = 8, the order becomes:

x[0], x[4], x[2], x[6], x[1], x[5], x[3], x[7]

Reordering the input first means that every later stage combines neighbouring groups.

###### 3.2 Butterfly Operations

The basic unit of the FFT is the butterfly. It takes two values, a and b, and a twiddle factor W, and produces:

$$A = a + Wb, \qquad B = a - Wb$$

Only one complex multiplication, Wb, is needed for both outputs.

###### 3.3 Building the Transform

There are log₂ N stages, each containing N/2 butterflies. For N = 8:

1. **Stage 1** combines single samples into four 2-point DFTs.
2. **Stage 2** combines these into two 4-point DFTs.
3. **Stage 3** combines these into the final 8-point DFT.

The twiddle factors are complex rotations on the unit circle. A stage that forms transforms of length m uses W_m^k, for k = 0, 1, …, m/2 − 1.

##### 4. Computational Complexity

Each of the log₂ N stages performs N/2 butterflies, giving about (N/2) log₂ N complex multiplications. For N = 1024:

|Method|Approximate complex multiplications|
|---|--:|
|Direct DFT|1,048,576|
|Radix-2 FFT|5,120|

This is roughly 200 times fewer multiplications.

##### 5. Inverse FFT

The inverse transform can use the same algorithm, by conjugating the spectrum, applying the forward FFT, conjugating the result and dividing by N:

$$x[n] = \frac{1}{N}\, \overline{\text{FFT}\left(\overline{X}\right)}[n]$$

##### 6. Input Length and Zero-Padding

The radix-2 method needs a length that is a power of two. A signal of another length can be extended with zeros to the next power of two. This samples the spectrum on a finer frequency grid, but does not improve the true frequency resolution.

##### 7. Conclusion

The radix-2 FFT breaks a large DFT into progressively smaller ones and reuses their results. Bit-reversal ordering and repeated butterfly operations make it efficient and well suited to tasks such as spectral analysis and fast cross-correlation.

#### Band-Pass Filter Design

##### 1. Purpose

The received sonar signal contains the chirp echo together with room hum, fan noise and high-frequency noise. A band-pass filter keeps the chirp band and suppresses the rest before the range is estimated.

##### 2. Filter Specification

|Parameter|Requirement|
|---|---|
|Sampling rate|48 kHz|
|Passband|2–10 kHz (the chirp bandwidth)|
|Stopband|below 1 kHz and above 12 kHz|
|Maximum passband ripple, Ap|1 dB|
|Minimum stopband attenuation, As|40 dB|

##### 3. Chosen Filter: Chebyshev Type II

The selected design is an infinite impulse response (IIR) Chebyshev Type II filter. Its passband is smooth (monotonic), and its ripple is confined to the stopband.

The design starts from an analog low-pass prototype with the magnitude response

$$|H(j\Omega)|^2 = \frac{1}{1 + \dfrac{1}{\varepsilon^2\, T_n^2(\Omega_s/\Omega)}}, \qquad \varepsilon = \frac{1}{\sqrt{10^{A_s/10} - 1}}$$

where T_n is the Chebyshev polynomial of order n and Ω_s is the stopband edge.

##### 4. Design Procedure

1. **Order selection.** The lowest order that satisfies all four band edges and both decibel limits is calculated. The result is n = 7.
2. **Analog prototype.** A low-pass Chebyshev II filter of that order is formed.
3. **Band-pass transformation.** The low-pass response is mapped to the required band. This doubles the number of poles to 14.
4. **Bilinear transform.** The analog filter is converted to a digital one, with frequency pre-warping so that the band edges fall in the correct places.
5. **Second-order sections.** The result is factored into seven biquads, which are numerically more reliable than a single high-order equation.

##### 5. Filtering Algorithm

Each biquad applies the difference equation (with a₀ normalized to 1):

$$y[n] = b_0 x[n] + b_1 x[n-1] + b_2 x[n-2] - a_1 y[n-1] - a_2 y[n-2]$$

The sections are connected in cascade, so the output of one is the input of the next. All initial states are zero.

The filter delays different frequencies by different amounts. Since the range is found from the difference between the echo and direct-path peaks, and both pass through the same filter, this delay largely cancels.

##### 6. Verification

The designed response is checked against the specification:

|Check|Result|Requirement|
|---|--:|--:|
|Passband ripple|1.00 dB|≤ 1 dB|
|Stopband attenuation|40.0 dB|≥ 40 dB|
|Stability|All 14 poles inside the unit circle|\|p\| < 1|

##### 7. Comparison With Other Designs

Five filters were tested on the same 25 real recordings.

|Filter|Order|Attenuation (dB)|Mean absolute error (cm)|RMS error (cm)|
|---|--:|--:|--:|--:|
|**Chebyshev II**|**7**|**40.0**|**0.26**|**0.34**|
|FIR (Kaiser)|114|40.6|0.92|1.70|
|Elliptic|5|40.0|2.15|4.00|
|Butterworth|16|42.3|2.77|3.55|
|Chebyshev I|7|41.7|2.87|4.61|

##### 8. Conclusion

Chebyshev II was chosen because it met the specification and gave the lowest ranging error on the recorded data, with a mean absolute error of 0.26 cm. It also needs a much lower order than the Butterworth and FIR designs. Elliptic reaches the specification with a lower order (5), but its ranging error was larger.

The filter was selected using these same 25 recordings, so new recordings would give a more independent measure of its accuracy.
### 3. Analyzing original and processed signals

Analyze the original and processed signals using FFT and spectrograms and plots


### 4.  Echo Detection
#### 1. Amplitude Threshold
#### 2. Matched Filter
### 5.  Distance Calculation

$$Distance = \frac{Speed\ of\ Sound \times Echo\ Time}{2}$$

$$\Delta t = (n_{echo} - n_{direct})\, T_s = \frac{n_{echo} - n_{direct}}{f_s}$$

Substituting into the distance equation:

$$d = \frac{v\, \Delta n}{2 f_s} = \frac{v\,(n_{echo} - n_{direct})}{2 f_s}$$

## Echo Detection Algorithms
### Amplitude Threshold Detection

In a waveform the background noise usually has small amplitudes, while
the echo might produce a larger amplitude.
we consider a value when the signal exceeds points an echo
This value is called the **threshold**.

#### Selecting the Threshold

One possible approach is to measure the background noise before the
expected echo.

For example:

1.  Record a section where no echo is expected.
2.  Calculate the standard deviation of the noise.
3.  Set the threshold to a multiple of that standard deviation.

_The threshold is set five standard deviations above the noise mean"_—where **μ** is the noise mean and **σ** (sigma) is the standard deviation.

t echo = envelope(t) > μ + 5 σ

$$t_{\text{echo}} = \text{first } t \quad \text{with} \quad \text{envelope}(t) > \mu + 5\sigma$$
The raw signal oscillates between positive and negative values, making it difficult to detect its overall amplitude.

The **Hilbert Transform** helps us calculate the signal's **envelope**, which represents how its amplitude changes over time.

**Skipping the Initial Signal (Time Gating)**

We ignore the initial part of the received signal because it contains the direct sound from the speaker to the microphone, not the reflected echo.

We start searching for an echo only after a predefined delay.
#### Problems or Challenges

1. if a loud noise occurs before actual echo then it will detect the noise spikes instead which is called false positive
2. if the echo weaker and has been distorted and never exceeds the threshold, the algorithm won't detect it. This is called a **false negative**.
#### Advantages
1. Very easy to understand = Simple implementation
2. Requires little computation = Fast execution
3. Systematic late bias because envelope energy needs time to build up; merges overlapping echoes.
#### Disadvantages
1. Sensitive to sudden noise
2. Weak echoes can be missed
#### Implementation
#### 

### Matched Filter Detection

The sonar transmits a chirp and records what comes back. The echo is a delayed, weaker copy of that chirp, mixed with noise. Because we generated the chirp ourselves, we know exactly what pattern to search for. Finding where it occurs in the recording gives the echo delay.

| Symbol | Meaning                           |
| ------ | --------------------------------- |
| s[n]   | Transmitted chirp, M samples long |
| r[n]   | Received signal                   |
| h[n]   | Matched filter impulse response   |
| z[n]   | Matched filter output             |
#### Cross-Correlation

Cross-correlation measures how similar two signals are when one is shifted relative to the other:

$$c[\tau] = \sum_{k} r[k]\, s[k - \tau]$$

For each shift τ, the chirp is placed over part of the received signal, the overlapping samples are multiplied, and the products are added. The result is an array of scores, and a large score indicates a good match.



$$c[\tau] = \sum_{k} r[k]\, s[k - \tau] \quad\Longleftrightarrow\quad c[\tau] = r[\tau] * s[-\tau]$$

Correlation is just convolution with the time-reversed template.

#### Matched Filter
A matched filter is a filter designed using a known transmitted signal.

Its purpose is to produce a strong response when the received signal
contains a delayed version of that known signal.

For a real chirp, its impulse response is the chirp reversed in time:

$$h[n] = s[M - 1 - n]$$

The received signal passes through this filter:

$$z[n] = r[n] * h[n]$$
$$z[n] = r[n] * h[n] = \sum_{k} r[k]\, h[n - k]$$

The output (z\[n\]) produces a peak when the received signal matches the
transmitted chirp.

The convolution operation slides the reversed chirp across the received signal and calculates how well the two signals match.

**Why It Works**
For a known signal in additive white noise, the matched filter gives the highest possible output signal-to-noise ratio among linear filters. A chirp also sweeps through many frequencies, so its correlation with itself has a narrow main peak. This makes the arrival time easier to locate.


**Weaknesses:**

- It needs a known template.
- It costs O(N·M) directly. The FFT version brings this to O(N log N), which is your fourth algorithm in the table and fits your from-scratch FFT.
- Sidelobes can mask weak echoes near strong ones. Applying a window (Hann or Tukey) to the chirp reduces them.


