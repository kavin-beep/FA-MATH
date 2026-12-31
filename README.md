# 〰️ Crypto Volatility Visualizer

**Simulating Market Swings with Mathematics for AI and Python** — Mathematics for AI-I, FA-2 (Dashboarding & Deployment)

🔗 **Live app:** https://fa-math-f95zsyhfogjgctxyakmk3a.streamlit.app

📁 **Code:** https://github.com/kavin-beep/FA-MATH

An interactive Streamlit dashboard that shows how crypto prices swing. Users build price lines from maths
(sine/cosine waves, an integral for drift, random noise), compare a stable coin with a volatile coin side by side,
and explore real Bitcoin data from the provided dataset.

---

## Where each part of the FA-2 brief is

| Brief | Where to find it |
|---|---|
| **Stage 4:** load, first rows, shape, column types | Data Prep, steps 1 and 2 |
| What each column means, and why Close is the main column | Data Prep, steps 2 and 6 |
| Convert Timestamp to a date | Data Prep, step 3 |
| Missing data: drop or fill | Data Prep, step 4 (three methods to compare) |
| Rename columns, take a subset | Data Prep, steps 6 and 7 |
| **Stage 5:** price over time, High vs Low, volume, stable vs volatile | Real BTC Data, four Plotly charts, each with an explanation |
| **Stage 6:** pattern, amplitude, frequency and drift controls | Simulator, sidebar |
| Live charts, Volatility Index, Average Drift | Simulator, main panel |
| Stable and volatile money side by side | Compare |
| **Stage 7:** `app.py`, `requirements.txt`, GitHub, Streamlit Cloud | This repository and the live link above |

## Features

| Section | What it does |
|---|---|
| **Simulator** | Pick a pattern (sine, cosine, random noise, combined) and move sliders for amplitude, frequency, drift, noise and time horizon. The chart and the metrics (Volatility Index, Average Drift, Max Swing, Price Change) update instantly, and a plain-English panel explains what changed. An expander shows the wave, drift and noise separately. |
| **Compare** | Comparison mode: a stable coin (small amplitude and noise) next to a volatile coin (large amplitude and noise), with shared pattern, frequency, drift and seed, the same y-axis, and a comparison summary table. |
| **Real BTC Data** | Real Bitcoin data with date-range, interval, rolling-window and threshold filters: (1) price over time (line or candlestick), (2) High vs Low comparison, (3) volume analysis with correlation, (4) stable vs volatile periods. Each chart has an automatic insight. |
| **Data Prep** | The full cleaning pipeline, step by step on the real data: load, inspect, convert timestamps, find and handle missing minutes (drop / forward-fill / interpolate), quality checks, rename, subset. |
| **Learn the Maths** | Interactive explanations of sine vs cosine, the integral (area under the drift rate), normal random noise and the Volatility Index formula. |

## The charts, with short explanations

The numbers below are for the default settings. In the app, every explanation is recalculated when a filter changes.

**1. Simulated price.** A sine wave (amplitude 5, three waves), a drift of +0.20 per day and random noise added together. The
dashed line is the integral of the drift: 0.20 × 100 days = +20.

![Simulated price with its trend line](docs/simulator.png)

**2. Stable coin and volatile coin.** Same pattern, frequency, drift and random seed. Only the amplitude (1 and 20) and the noise
(0.3 and 6) differ, and the Volatility Index goes from 0.50% to 9.74%. Both charts use the same y-axis, so the comparison is fair.

![Stable and volatile coin side by side](docs/compare.png)

**3. Bitcoin close price over time (March 2025, hourly).** The month ends only 1.5% lower than it started, but on the way the
price fell 17.8% from its peak.

![Bitcoin close price over time](docs/price.png)

**4. High vs Low.** The gap between the two lines is the volatility inside each hour: 0.83% on average, and 7.68% in the wildest hour.

![High and low price with the range below](docs/high_low.png)

**5. Volume.** Hours with more trading usually have bigger price changes (correlation r = 0.69). In the busiest tenth of hours the
price moved 1.22% on average, against 0.35% in the rest.

![Trading volume and size of the price change](docs/volume.png)

**6. Stable vs volatile periods.** An hour is marked volatile when the standard deviation of the last 24 hourly changes is in the
top quarter. The first half of the month holds all the volatile stretches; the second half is calm.

![Stable and volatile periods](docs/stable_volatile.png)

## Interface and motion

The whole site is built around one idea: **a machine that manufactures a price**. Black, white and one electric blue,
square corners, large Host Grotesk headlines and JetBrains Mono labels. Blue always means calm, cycle or up; orange
always means volatile, shocks or down.

- **Five 3D machines, one per page.** Each is drawn from the numbers on the page and can be handled:
  - *Simulator*: three feeders (cycle, trend, shocks) press a price into candles. The buttons on the machine, or a
    drag, change the same values as the sidebar sliders, and the die rolls new random shocks.
  - *Compare*: the stable and the volatile coin as two towers of blocks.
  - *Real BTC Data*: every month of Bitcoin since 2012 as a building in a city.
  - *Data Prep*: a scanner on a belt that shows what each cleaning method does to the missing hours.
  - *Learn the Maths*: rows of columns that change between cycle, trend, shocks and spread.
- **A header that reacts.** The grid behind the header and the letters of the logo bend more when the volatility rises.
- **Animated charts.** Every chart is a Plotly figure built in Python. On first view a price marker rides along the data
  and uncovers it; when a slider moves, the old shape morphs into the new one. Hover, zoom and pan work as normal.
- **Scroll story (Simulator).** A pinned panel where scrolling draws the parts of P(t) one by one from the current
  simulation, then adds them into the final price line.
- **Sketch pad (Simulator).** Draw 100 days of prices by hand and the page measures the line with the same formulas.
- **Page changes and text.** A wave of squares covers a page change; headlines slide in line by line and the line in
  brackets is typed out.
- **Accessible.** Real buttons that work from the keyboard with visible focus rings, labelled charts and numbers, page
  changes announced to screen readers, and decoration hidden from them. The **Motion** switch in the sidebar turns the
  movement off, and the site follows the computer's "reduce motion" setting.

## The maths

$$P(t) = P_0 + A\sin\left(\frac{2\pi f t}{T}\right) + \int_0^t \mu\,d\tau + \sigma\,\varepsilon(t)$$

| Control | Symbol | Maths | Effect |
|---|---|---|---|
| Amplitude | A | height of the sine/cosine wave | swing size |
| Frequency | f | number of waves in the window (period = T/f) | swing speed |
| Drift | μ | integrated over time with a running total (trapezoid rule): ∫μ dt = μt | long-term slope |
| Noise | σ | σ·ε, ε ~ N(0, 1), plus a random walk and rare jumps for "random noise" / "combined" | sudden shocks |
| Time horizon | T | length of the simulation in days | window size |

- **Volatility Index** = standard deviation of the percentage changes between consecutive points.
- **Average Drift** = slope of the best-fit straight line through the price (least squares).

### What changed from the FA-1 plan

- **Average Drift.** FA-1 planned (last price − first price) / T. That uses only two points, so one random shock on the last day
  could change it a lot. The best-fit slope uses every point.
- **Data Prep page.** Added so that the cleaning in Stage 4 can be seen and tried in the app itself.

## Dataset and cleaning

One row is one minute of trading.

| Column | Meaning | Used for |
|---|---|---|
| `Timestamp` | The moment the minute starts, in Unix seconds | The date on every time axis |
| `Open` | The first price traded | Start of each candle |
| `High` | The highest price reached | Top edge of the High vs Low chart |
| `Low` | The lowest price reached | Bottom edge of the High vs Low chart |
| `Close` | The last price traded, the value most often used as *the* Bitcoin price | The main price line, returns and volatility |
| `Volume` | How much Bitcoin changed hands, in BTC | The volume bars, compared with the price changes |

- **Source:** `btcusd_1-min_data.csv` (provided with the brief): 7,163,677 rows, one per minute, 1 Jan 2012 – 15 Aug 2025,
  columns `Timestamp, Open, High, Low, Close, Volume`. At 357 MB it is too large for GitHub, so `prepare_data.py` cuts it into:
  - `data/btc_1min_raw_2025_feb_apr.csv`: the **raw** 1-minute rows for 1 Feb – 30 Apr 2025 (127,000 rows), cleaned live in the app.
  - `data/btc_daily_full_history.csv`: the whole history resampled to daily OHLCV (4,976 rows).
- **Cleaning steps:** `read_csv` → `head()` / `shape` / `dtypes` → `pd.to_datetime(..., unit="s")` → `isna()` plus
  re-indexing to the full minute grid, which reveals **1,160 missing minutes on 15 Mar 2025 (00:00–19:21)**, handled by
  `dropna()` by default (forward-fill and interpolation are available) → duplicate and High/Low checks → rename `Close → Price`
  → subset to one month (March 2025) and resample to hourly.
- `data_preparation.ipynb` runs the same steps on the full file and includes static versions of the four charts with explanations.

## Project structure

```
app.py                     # the Streamlit app: maths, data cleaning, pages and charts
ui.py                      # interface pieces used by app.py: hero, sections, machines, number cells, chart style
web/style.css              # stylesheet
web/engine.js              # header grid, logo, page changes, scroll reveals, story, sketch pad
web/machines.js            # the five 3D machines
web/iso.js                 # small WebGL 2 renderer the machines are drawn with
web/chart.js               # draws the Plotly figures with motion
web/stats.js, block.js, link.js   # counting numbers, HTML blocks with buttons, link between Python and the page
requirements.txt           # libraries used
data/                      # small data files used by the app
docs/                      # pictures of the charts used in this file
data_preparation.ipynb     # Stage 4-5 notebook (cleaning + charts, outputs saved)
prepare_data.py            # creates the files in data/ from the full raw CSV
.streamlit/config.toml     # colours and fonts
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub and choose **Create app**.
3. Pick the repository, branch `main`, main file `app.py`, then **Deploy**.

---
*Built with Python, pandas, NumPy, Plotly and Streamlit. Simulations are for learning only, not financial advice.
The chart animations load plotly.js from its public CDN, so the browser needs an internet connection.*
