# 〰️ Crypto Volatility Visualizer

**Simulating Market Swings with Mathematics for AI and Python** — Mathematics for AI-I, FA-2 (Dashboarding & Deployment)

🔗 **Live app:** _add your Streamlit Cloud link here after deploying_

An interactive Streamlit dashboard that shows how crypto prices swing. Users build price lines from maths
(sine/cosine waves, an integral for drift, random noise), compare a stable coin with a volatile coin side by side,
and explore real Bitcoin data from the provided dataset.

---

## Features

| Section | What it does |
|---|---|
| **Simulator** | Pick a pattern (sine, cosine, random noise, combined) and move sliders for amplitude, frequency, drift, noise and time horizon. The chart and the metrics (Volatility Index, Average Drift, Max Swing, Price Change) update instantly, and a plain-English panel explains what changed. An expander shows the wave, drift and noise separately. |
| **Compare** | Comparison mode: a stable coin (small amplitude and noise) next to a volatile coin (large amplitude and noise), with shared pattern, frequency, drift and seed, the same y-axis, and a comparison summary table. |
| **Real BTC Data** | Real Bitcoin data with date-range, interval, rolling-window and threshold filters: (1) price over time (line or candlestick), (2) High vs Low comparison, (3) volume analysis with correlation, (4) stable vs volatile periods. Each chart has an automatic insight. |
| **Data Prep** | The full cleaning pipeline, step by step on the real data: load, inspect, convert timestamps, find and handle missing minutes (drop / forward-fill / interpolate), quality checks, rename, subset. |
| **Learn the Maths** | Interactive explanations of sine vs cosine, the integral (area under the drift rate), normal random noise and the Volatility Index formula. |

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

## Dataset and cleaning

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
