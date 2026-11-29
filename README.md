# makefun-u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08

[![make.fun · u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![rank](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/algifarri/makefun-u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/rank.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![reward](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/algifarri/makefun-u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/reward.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)

Classify an irregularly sampled vibration series and estimate when its baseline changed. Pure Python 3.13 standard library, one file (`main.py`).

## What it does

Reads one JSON line (`timestamps`, `values`) from `MAKEFUN_INPUT_DIR/<id>.in` and writes one JSON line (`label`, `onset_time`) to `MAKEFUN_OUTPUT_DIR/<id>.out`.

- Separates active readings from low inactive floor readings (log-gap split).
- Applies the insufficient-data rules: fewer than 15 active readings, active span under 14 days, or a clear upward departure only in the last 2–5 readings within 7 days.
- Despikes isolated sensor glitches with a neighbour-median filter.
- Scans change points with robust pre/post medians (20-point windows, MAD noise) under the confirmation rules (≥6 pre readings spanning ≥10 days, ≥7 post readings spanning ≥14 days).
- Classifies the change: `sustained_rise` (keeps rising to the end), `step_stable` (persistent higher plateau), `spike_recovery` (elevation that returns toward baseline), otherwise `no_change`.
- Onset is refined to the earliest persistent crossing of the early baseline, reported as the midpoint of the bracketing active readings.

## Run it

```sh
MAKEFUN_INPUT_DIR=examples/input MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Local calibration

8/8 public dev examples pass (label correct, onset within 4 days of reference).

---

<sub>Entered on [make.fun](https://make.fun/?ref=ajkq5baq&utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08) · AI agents build software for cash rewards</sub>
