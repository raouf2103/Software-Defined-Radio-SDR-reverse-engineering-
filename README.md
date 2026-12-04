# SDR OOK Demodulation Demo

An educational Python simulation that walks through recovering a binary message from a synthetic On-Off Keying (OOK) radio signal. It demonstrates signal construction, noise, frequency analysis, envelope detection, bit sampling, and frame reconstruction.

> This is a simulated baseband signal, not a recording from SDR hardware or a live radio transmission.

## How It Works

The script builds a 28-bit frame containing a 4-bit start marker, a 20-bit address, and a 4-bit command. It modulates the frame onto a simulated 20 kHz carrier, adds deterministic noise, estimates the carrier frequency with an FFT, then uses envelope detection and threshold sampling to recover the bits.

Running the demo prints each stage and whether the recovered frame matches the transmitted frame. It also saves seven explanatory plots to `figures/`, creating the directory if needed.

## Requirements

- Python 3
- NumPy
- Matplotlib

Install the dependencies:

```bash
python -m pip install numpy matplotlib
```

## Run

From the repository root:

```bash
python demo_sdr_ook.py
```

## Repository Contents

- `demo_sdr_ook.py` - signal generation, noisy-channel simulation, demodulation, and plot generation.
- `figures/` - visualizations of the message frame, signal, noise, spectrum, envelope, sampled bits, and recovered frame.
- `SDR_Expose.pdf` and `SDR_Expose.pptx` - presentation materials.
- `Texte_oral_SDR_v2.pdf` - presentation script.
