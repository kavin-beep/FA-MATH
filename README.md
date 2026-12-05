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

The app has its own look ("wavelet" style): lime, forest-green, sage and charcoal panels, big uppercase Archivo
headlines with an Instrument Serif accent and Figtree body text.

- **Opening titles:** the first visit plays a short title sequence: letterbox bars, the wordmark coming into focus
  letter by letter, a wave drawing itself and a 000 to 100 counter. It plays once per browser tab.
- **Animated charts:** every chart is a Plotly figure built in Python. A small in-page renderer draws it so that the
  lines and bars **rise into place when you scroll to them** (with a light beam sweeping across), and **morph
  smoothly** to the new shape when you move a slider. The latest value is labelled at the end of each line, and the
  Real BTC price chart has quick range buttons. Hover, zoom and pan still work as normal.
- **Colours you can tell apart:** the green / orange pair used for up vs down and stable vs volatile was checked with
  a colour-vision-deficiency validator.
- **Scroll story (Simulator):** a pinned panel where scrolling draws the three parts of P(t) (cycles, trend, shocks)
  one by one from your current simulation, then adds them into the final price line.
- **Count-up numbers:** the metric cards count to their values and tween when a control changes, with a chip that
  shows the change from the last setting.
- **Page transitions:** switching section closes letterbox bars and three colour panels, cascades the section name in
  letter by letter, then the new page unfolds into place.
- **Scrolling motion:** smooth inertial scrolling; section numbers fill with colour and their sentences ink in word by
  word as you scroll; headlines come into focus word by word; the hero shrinks and dims while its live line field
  bends around the pointer; floating cards move at different depths; the two-row marquee leans with scroll speed;
  a chapter rail on the right jumps to any section; a progress bar tracks how far you have read.
- **Atmosphere and pointer:** drifting aurora light, fine film grain and a soft vignette; a cursor ring that labels
  what a click will do ("Load", "Open", "Top"); spotlight lighting that follows the pointer across cards.
- **Accessible:** real buttons that work from the keyboard with visible focus rings, labelled charts and stat cards,
  page changes announced to screen readers, and decorative graphics hidden from them.
- A **"Heavy motion"** switch at the bottom of the sidebar turns the big effects off and pauses everything that loops,
  and the app follows the computer's "reduce motion" setting.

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
ui.py                      # design system: hero, section heads, stat cards, animated chart helper
ui_css.py                  # stylesheet: colours, fonts, text animations, transitions
ui_cinema.py               # cinematic layer: titles, curtain, cursor, chapter rail, scroll story, grain
ui_js.py                   # in-page JavaScript: chart motion, count-up numbers, scroll reveals, page curtain
requirements.txt           # libraries used
data/                      # small data files used by the app
data_preparation.ipynb     # Stage 4-5 notebook (cleaning + charts, outputs saved)
prepare_data.py            # creates the files in data/ from the full raw CSV
.streamlit/config.toml     # theme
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
