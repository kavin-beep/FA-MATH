"""
Crypto Volatility Visualizer
Simulating market swings with Mathematics for AI and Python  (FA-2: Dashboarding & Deployment)

Sections
  1. Simulator        - build a price line from sine / cosine waves, an integral (drift) and random noise
  2. Compare          - stable coin vs volatile coin side by side
  3. Real BTC Data    - price, High vs Low, volume and stable/volatile periods from the real dataset
  4. Data Prep        - the cleaning pipeline (load, inspect, convert timestamps, handle missing data, rename, subset)
  5. Learn the Maths  - the formulas behind every control

The look and motion (animated charts, count-up numbers, page transitions, scroll reveals) live in ui.py.
Run locally:  streamlit run app.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).parent))  # so the ui*.py helpers load from any working directory
import ui  # noqa: E402
from ui import CORAL, FOREST, LIME, LIME2, SAGE  # noqa: E402

# ----------------------------------------------------------------------------- setup
st.set_page_config(page_title="Crypto Volatility Visualizer · wavelet", page_icon="〰️", layout="wide",
                   initial_sidebar_state="expanded")

DATA_DIR = Path(__file__).parent / "data"
RAW_SUBSET = DATA_DIR / "btc_1min_raw_2025_feb_apr.csv"
DAILY_FILE = DATA_DIR / "btc_daily_full_history.csv"

# Facts about the full raw file (measured once by prepare_data.py; the 357 MB file is not deployed)
FULL_ROWS, FULL_START, FULL_END = 7_163_677, "1 Jan 2012", "15 Aug 2025"

# chart colours (Wavelet palette)
# green/orange pair checked with a colour-vision-deficiency validator (adjacent-pair separation passes)
PRICE, STABLE, VOLATILE, VIOLET, UP, DOWN = FOREST, "#0B6E47", "#F0602F", "#8467D7", "#0B6E47", "#F0602F"
BAND = "rgba(195,238,111,.55)"


def end_label(fig, x, y, text, color, dark=False, row=None, col=None):
    """Direct label at the last point of a series: a dot plus its value, so the latest reading needs no hovering."""
    kw = dict(row=row, col=col) if row else {}
    fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", marker=dict(size=10, color=color, line=dict(width=2.5,
                  color=FOREST if dark else "#FFFFFF")), hoverinfo="skip", showlegend=False), **kw)
    fig.add_annotation(x=x, y=y, text=f"<b>{text}</b>", showarrow=False, xanchor="right", yanchor="bottom", xshift=-8,
                       yshift=8, font=dict(family="Figtree, sans-serif", size=12.5, color=FOREST if dark else "#F4F3EC"),
                       bgcolor=LIME if dark else FOREST, borderpad=5, **kw)

PAGES = ["Simulator", "Compare", "Real BTC Data", "Data Prep", "Learn the Maths"]
PATTERNS = ["Sine wave", "Cosine wave", "Random noise", "Combined (realistic)"]
PTS_PER_DAY = 24  # one simulated point per hour

SIM_DEFAULTS = dict(pattern="Sine wave", amp=5.0, freq=3, drift=0.2, noise=2.0, horizon=100, p0=100.0, seed=42)
CMP_DEFAULTS = dict(c_pattern="Combined (realistic)", c_freq=3, c_drift=0.1, c_horizon=100, c_seed=6,
                    s_amp=1.0, s_noise=0.3, v_amp=20.0, v_noise=6.0, same_y=True)
PRESETS = {"Stablecoin-like": dict(amp=1.0, noise=0.3, drift=0.0, freq=3),
           "Bitcoin-like": dict(amp=20.0, noise=6.0, drift=0.3, freq=4)}

for k, v in {**SIM_DEFAULTS, **CMP_DEFAULTS}.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("page", "Simulator")
st.session_state.setdefault("na_method", "Drop the missing minutes")
st.session_state.setdefault("motion_on", True)
# Streamlit forgets a widget's value when its page is not shown; re-assigning keeps settings when switching sections.
for _k in [*SIM_DEFAULTS, *CMP_DEFAULTS, "na_method", "motion_on"]:
    st.session_state[_k] = st.session_state[_k]


# ============================================================================ MATHS
def simulate(pattern, amp, freq, drift, noise, horizon, p0=100.0, seed=42):
    """P(t) = P0 + wave(t) + integral_0^t mu dtau + noise(t).  t is in days, one point per hour."""
    n = int(horizon * PTS_PER_DAY) + 1
    t = np.linspace(0.0, float(horizon), n)
    dt = t[1] - t[0]
    rng = np.random.default_rng(int(seed))
    eps = rng.standard_normal(n)

    # 1) wave - regular cycles
    if pattern == "Sine wave":
        wave = amp * np.sin(2 * np.pi * freq * t / horizon)
    elif pattern == "Cosine wave":
        wave = amp * np.cos(2 * np.pi * freq * t / horizon)
    elif pattern == "Combined (realistic)":
        # main cycle + a faster, smaller cycle (e.g. weekly rhythm on top of a monthly one)
        wave = amp * np.sin(2 * np.pi * freq * t / horizon) + 0.35 * amp * np.cos(2 * np.pi * 3 * freq * t / horizon)
    else:
        wave = np.zeros(n)

    # 2) drift - the integral of the drift rate mu, done numerically (trapezoid rule, running total)
    mu = np.full(n, float(drift))
    trend = np.concatenate([[0.0], np.cumsum((mu[1:] + mu[:-1]) / 2 * dt)])

    # 3) noise - random shocks
    shocks = noise * eps                                     # sigma * epsilon(t), epsilon ~ N(0, 1)
    if pattern in ("Random noise", "Combined (realistic)"):
        walk_scale = amp if pattern == "Random noise" else 0.4 * amp
        walk = walk_scale * np.cumsum(rng.standard_normal(n)) * np.sqrt(dt / horizon) * 2  # shocks that last
        jumps = np.cumsum((rng.random(n) < 0.004) * rng.normal(0, max(amp, 1) * 0.5, n))  # rare big jumps
        shocks = shocks + walk + jumps

    price = p0 + wave + trend + shocks
    return pd.DataFrame({"t": t, "wave": wave, "drift": trend, "noise": shocks, "price": price})


def sim_metrics(df, horizon):
    daily = df["price"].iloc[::PTS_PER_DAY]
    rets = daily.pct_change().dropna() * 100
    first, last = df["price"].iloc[0], df["price"].iloc[-1]
    slope = float(np.polyfit(df["t"], df["price"], 1)[0])  # best-fit straight line: price per day
    return {"vol": float(rets.std()) if len(rets) > 1 else 0.0,
            "drift": slope,
            "swing": float(df["price"].max() - df["price"].min()),
            "change": (last - first) / abs(first) * 100 if first else 0.0}


def thin(df, max_pts=2400):
    """Keep at most max_pts rows for drawing (metrics always use every point)."""
    step = max(1, int(np.ceil(len(df) / max_pts)))
    return df.iloc[::step]


# ============================================================================ DATA
@st.cache_data(show_spinner="Loading the Bitcoin dataset...")
def load_raw():
    return pd.read_csv(RAW_SUBSET)


@st.cache_data
def load_daily():
    d = pd.read_csv(DAILY_FILE, parse_dates=["Date"]).set_index("Date")
    return d.rename(columns={"Close": "Price"})


@st.cache_data(show_spinner="Cleaning the data...")
def clean(method):
    """The full Stage-4 pipeline. Returns the clean frame and a log of what was done."""
    raw = load_raw()
    log = {"rows_loaded": len(raw), "nan_cells": int(raw.isna().sum().sum()),
           "duplicates": int(raw["Timestamp"].duplicated().sum())}
    df = raw.drop_duplicates(subset="Timestamp").copy()
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], unit="s")          # Unix seconds -> date-time
    df = df.sort_values("Timestamp").set_index("Timestamp")

    full_grid = pd.date_range(df.index.min(), df.index.max(), freq="1min")  # every minute that should exist
    log["missing_minutes"] = int(len(full_grid) - len(df))
    df = df.reindex(full_grid)                                           # missing minutes become NaN rows
    log["nan_rows_after_reindex"] = int(df["Close"].isna().sum())

    if method == "Drop the missing minutes":
        df = df.dropna(subset=["Close"])
    elif method == "Forward-fill (repeat last price)":
        df["Close"] = df["Close"].ffill()
        for c in ("Open", "High", "Low"):
            df[c] = df[c].fillna(df["Close"])
        df["Volume"] = df["Volume"].fillna(0.0)
    else:  # linear interpolation
        df["Close"] = df["Close"].interpolate(method="time")
        for c in ("Open", "High", "Low"):
            df[c] = df[c].fillna(df["Close"])
        df["Volume"] = df["Volume"].fillna(0.0)
    log["nan_rows_after_handling"] = int(df["Close"].isna().sum())
    log["bad_high_low"] = int((df["High"] < df["Low"]).sum())
    log["zero_volume"] = int((df["Volume"] == 0).sum())

    df = df.rename(columns={"Close": "Price"})                           # simpler name
    df.index.name = "Date"
    log["rows_final"] = len(df)
    return df, log


RULES = {"1 minute": "1min", "15 minutes": "15min", "1 hour": "1h", "4 hours": "4h", "1 day": "1D",
         "1 week": "1W", "1 month": "1MS"}


def resample(df, label):
    rule = RULES[label]
    if rule == "1min":
        out = df.copy()
    else:
        out = df.resample(rule).agg({"Open": "first", "High": "max", "Low": "min", "Price": "last",
                                     "Volume": "sum"}).dropna(subset=["Price"])
    out["Return %"] = out["Price"].pct_change() * 100
    out["Range %"] = (out["High"] - out["Low"]) / out["Price"] * 100
    return out


def fmt_usd(x):
    return f"${x:,.0f}"


def line_trace(n):
    """SVG lines animate smoothly; very long series switch to WebGL for speed."""
    return go.Scatter if n <= 5000 else go.Scattergl


# ============================================================================ NAVIGATION
def set_compare_from_toggle():
    st.session_state.page = "Compare" if st.session_state.cmp_toggle else "Simulator"


def keep_page():
    """Clicking the active section again would deselect it; keep the last section instead."""
    if not st.session_state.page:
        st.session_state.page = st.session_state.get("_last_page", "Simulator")


def go_real():
    st.session_state.page = "Real BTC Data"


def reset_sim():
    for k, v in SIM_DEFAULTS.items():
        st.session_state[k] = v


def apply_preset(name):
    for k, v in PRESETS[name].items():
        st.session_state[k] = v


def reset_cmp():
    for k, v in CMP_DEFAULTS.items():
        st.session_state[k] = v


def pick_pattern(name):
    if name in PATTERNS:
        st.session_state.pattern = name


page = st.session_state.page or st.session_state.get("_last_page", "Simulator")
st.session_state["_last_page"] = page
ui.init(page, st.session_state.motion_on, PAGES)
ui.topbar(PAGES, on_cta=go_real, on_nav=keep_page)


# ============================================================================ PAGE 1: SIMULATOR
def page_simulator():
    sb = st.sidebar
    ui.sidebar_brand("Simulator")
    sb.header("Simulation controls")
    sb.caption("Change a control and the chart morphs to the new shape instantly.")
    sb.selectbox("Price pattern", PATTERNS, key="pattern",
                 help="Sine/Cosine = regular cycles · Random noise = unpredictable shocks · "
                      "Combined = cycles + drift + shocks together")
    sb.slider("Amplitude A (swing size)", 0.0, 30.0, step=0.5, key="amp",
              help="How tall each swing is, in price units above and below the trend.")
    sb.slider("Frequency f (waves in the window)", 1, 20, key="freq",
              help="How many complete waves fit into the time window. One wave lasts T / f days.",
              disabled=st.session_state.pattern == "Random noise")
    sb.slider("Drift μ (trend per day)", -1.0, 1.0, step=0.05, key="drift",
              help="Long-term slope. The app integrates this rate over time: ∫μ dt = μ·t.")
    sb.slider("Noise σ (random shocks)", 0.0, 10.0, step=0.1, key="noise",
              help="Standard deviation of the random shock added at every time step.")
    sb.slider("Time horizon T (days)", 30, 365, step=5, key="horizon")
    sb.number_input("Starting price P₀", 10.0, 100000.0, step=10.0, key="p0")
    sb.divider()
    st.session_state.cmp_toggle = False
    sb.toggle("Comparison mode (stable vs volatile)", key="cmp_toggle", on_change=set_compare_from_toggle)
    c1, c2 = sb.columns([1, 1])
    c1.number_input("Random seed", 0, 9999, step=1, key="seed",
                    help="Same seed = same random shocks, so experiments are repeatable.")
    c2.write("")
    c2.button("Reset", on_click=reset_sim, width="stretch")
    sb.caption("Presets")
    p1, p2 = sb.columns(2)
    p1.button("Stablecoin-like", on_click=apply_preset, args=("Stablecoin-like",), width="stretch")
    p2.button("Bitcoin-like", on_click=apply_preset, args=("Bitcoin-like",), width="stretch")

    s = st.session_state
    df = simulate(s.pattern, s.amp, s.freq, s.drift, s.noise, s.horizon, s.p0, s.seed)
    m = sim_metrics(df, s.horizon)
    prev = s.get("prev_metrics")

    ui.hero("sim", "Crypto Volatility Visualizer · Simulator",
            [("Build a market", None), ("", "br"), ("that", None), (["swings", "drifts", "jumps", "calms down"], "rot"),
             ("", "br"), ("on", None), ("command.", "hl")],
            "Shape a price line from a <b>sine wave</b>, an <b>integral</b> for the trend and <b>random shocks</b>. "
            "Every chart and number below reacts the moment you move a slider.",
            [("Compare coins", "Compare", "light"), ("Real BTC data", "Real BTC Data", "dark")],
            ['<div class="chip-card"><small>Model</small><b>P(t)</b><span class="up">sin + ∫μ + σε</span></div>',
             '<div class="chip-pill">4 patterns ✺</div>',
             '<div class="chip-card dark"><small>Points per day</small><b>24</b></div>',
             '<div class="chip-pill lav">∫ μ dt</div>'],
            [("Amplitude", "A"), ("Frequency", "f"), ("Noise", "σ")], "SIMULATED PRICE · MODEL")

    ui.pattern_band(s.pattern, pick_pattern)

    ui.section("02", "Live metrics", [("Your market,", None), ("in numbers", "hl")],
               "Each card counts to its new value when a control changes. The small chip shows the change from the "
               "last setting.")

    def delta(key, fmt, inverse=False):
        if not prev:
            return None, None
        d = m[key] - prev[key]
        if abs(d) < 1e-9:
            return None, None
        return fmt.format(d), (d < 0) if inverse else (d > 0)

    dv, gv = delta("vol", "{:+.2f} pts", True)
    dd, gd = delta("drift", "{:+.3f}")
    dsw, gsw = delta("swing", "{:+.2f}", True)
    dc, gc = delta("change", "{:+.1f} pts")
    calm = "calm" if m["vol"] < 1 else "moderate" if m["vol"] < 4 else "Bitcoin-like"
    ui.stats([
        ui.stat("Volatility Index", m["vol"], 2, suf="%", delta=dv, good=gv, sub=f"{calm} behaviour", tone="lime",
                note="Standard deviation of the day-to-day % change in price. Higher = jumpier."),
        ui.stat("Average drift", m["drift"], 3, suf=" /day", sign=True, delta=dd, good=gd, sub="best-fit slope",
                tone="white", note="Slope of the best-fit straight line through the price, the average trend per day."),
        ui.stat("Max swing", m["swing"], 2, delta=dsw, good=gsw, sub="highest − lowest", tone="sage",
                note="Highest price − lowest price in the window."),
        ui.stat("Price change", m["change"], 1, suf="%", sign=True, delta=dc, good=gc, sub="start → end", tone="char",
                note="Overall gain or loss from start to end."),
    ], key="sim-stats")

    ui.story(df, s.p0, s.pattern)

    ui.section("03", "Price path", [("Watch the", None), ("line morph", "hl")],
               "Hover for exact values, drag to zoom, double-click to reset.")
    with st.container(key="card-sim-chart"):
        ui.card_head("Chart", f"Simulated price · {s.pattern}", f"{s.horizon} days · seed {s.seed}")
        view = thin(df)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=view["t"], y=view["price"], mode="lines", line=dict(color=LIME2, width=7),
                                 opacity=0.5, hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=view["t"], y=view["price"], mode="lines", name="Simulated price",
                                 line=dict(color=PRICE, width=2.2),
                                 hovertemplate="Day %{x:.1f}<br>Price %{y:.2f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=view["t"], y=s.p0 + view["drift"], mode="lines", name="Trend (∫μ dt)",
                                 line=dict(color=VIOLET, width=2, dash="dash"), hoverinfo="skip",
                                 visible=True if s.drift != 0 else "legendonly"))
        ui.style_fig(fig, f"Simulated Price Over Time — {s.pattern}", "Price (USD)", "Time (days)", height=480)
        end_label(fig, float(df["t"].iloc[-1]), float(df["price"].iloc[-1]), f"{df['price'].iloc[-1]:,.2f}", PRICE)
        ui.chart(fig, "sim-main")
        if df["price"].min() <= 0:
            st.warning("The simulated price dropped below zero. Real prices cannot go negative — try a smaller "
                       "amplitude or a less negative drift, or raise the starting price.")

    # plain-English explanation that reacts to the controls
    wave_txt = {"Sine wave": f"a smooth sine wave that swings ±{s.amp:g} around the trend and repeats "
                             f"{s.freq} times (one wave every {s.horizon / s.freq:.0f} days), starting from the middle",
                "Cosine wave": f"a cosine wave — the same ±{s.amp:g} cycle as a sine wave, but shifted a quarter-wave so "
                               f"it starts at a peak; it repeats {s.freq} times",
                "Random noise": f"pure random shocks: a random walk scaled by A = {s.amp:g} plus rare sudden jumps. "
                                "There is no repeating pattern, so it cannot be predicted",
                "Combined (realistic)": f"a main cycle (±{s.amp:g}, {s.freq} waves) plus a faster, smaller cycle, "
                                        "random-walk shocks and rare jumps — the closest to a real chart"}[s.pattern]
    trend_txt = ("no long-term trend (μ = 0)" if s.drift == 0 else
                 f"a drift of {s.drift:+.2f} per day, which the integral turns into a total trend of "
                 f"{s.drift * s.horizon:+.1f} over {s.horizon} days")
    changed = ""
    last = s.get("prev_params")
    now = {k: s[k] for k in SIM_DEFAULTS}
    if last:
        diffs = [k for k in now if now[k] != last[k]]
        names = {"amp": "amplitude", "freq": "frequency", "drift": "drift", "noise": "noise", "horizon": "time horizon",
                 "pattern": "pattern", "p0": "starting price", "seed": "random seed"}
        if diffs:
            k = diffs[0]
            effect = {"amp": "so every swing changed height and the Volatility Index moved with it",
                      "freq": "so the waves are now packed more or less tightly",
                      "drift": "so the whole line tilts differently",
                      "noise": "so the random jitter on top of the line changed",
                      "horizon": "so you are looking at a longer or shorter stretch of time",
                      "pattern": "so the basic shape of the line changed",
                      "p0": "so the line moved up or down as a whole",
                      "seed": "so the random shocks are a different (but equally likely) sequence"}[k]
            changed = (f"<b>What just changed:</b> you moved the <b>{names[k]}</b> from {last[k]} to {now[k]}, "
                       f"{effect}.")
    c1, c2 = st.columns([1.35, 1], gap="medium")
    with c1:
        ui.insight(f"The line is built from {wave_txt}, plus {trend_txt}, plus random noise with σ = {s.noise:g}. "
                   f"The Volatility Index is <b>{m['vol']:.2f}%</b> — {calm} behaviour.",
                   label="What am I seeing?", extra=changed)
    with c2:
        with st.container(key="card-formula"):
            ui.card_head("Formula", "The model", lime=True)
            st.latex(r"P(t) = P_0 + A\sin\!\left(\frac{2\pi f t}{T}\right) + \int_0^t \mu\,d\tau + \sigma\,\varepsilon(t)")

    with st.expander("See the maths pieces separately (wave + drift + noise = price)"):
        parts = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                              subplot_titles=("Wave (sine / cosine cycles)", "Drift = ∫₀ᵗ μ dτ (integral of the trend rate)",
                                              "Noise (random shocks)", "Total simulated price"))
        view = thin(df, 1200)
        for i, (col, colr) in enumerate([("wave", SAGE), ("drift", VIOLET), ("noise", CORAL), ("price", FOREST)], 1):
            parts.add_trace(go.Scatter(x=view["t"], y=view[col], mode="lines", line=dict(color=colr, width=1.6),
                                       name=col, showlegend=False), row=i, col=1)
        ui.style_fig(parts, "", "", "", height=640)
        parts.update_xaxes(title_text="Time (days)", row=4, col=1)
        parts.update_layout(margin=dict(t=30))
        ui.chart(parts, "sim-parts")
        st.caption("Adding the first three rows point by point gives the fourth row (plus the starting price P₀).")
        st.download_button("Download simulated data (CSV)", df.round(4).to_csv(index=False), "simulated_prices.csv",
                           "text/csv")

    s["prev_metrics"], s["prev_params"] = m, now


# ============================================================================ PAGE 2: COMPARE
def page_compare():
    sb = st.sidebar
    ui.sidebar_brand("Comparison mode")
    sb.header("Simulation controls")
    st.session_state.cmp_toggle = True
    sb.toggle("Comparison mode (stable vs volatile)", key="cmp_toggle", on_change=set_compare_from_toggle)
    sb.subheader("Shared settings")
    sb.caption("Kept the same for both coins so the test is fair.")
    sb.selectbox("Price pattern", PATTERNS, key="c_pattern")
    sb.slider("Frequency f", 1, 20, key="c_freq")
    sb.slider("Drift μ (per day)", -1.0, 1.0, step=0.05, key="c_drift")
    sb.slider("Time horizon T (days)", 30, 365, step=5, key="c_horizon")
    sb.number_input("Random seed (shared)", 0, 9999, key="c_seed")
    with sb.container(border=True):
        st.markdown(f"<b style='color:{LIME}'>● Stable coin settings</b>", unsafe_allow_html=True)
        st.slider("Amplitude (stable)", 0.0, 30.0, step=0.5, key="s_amp")
        st.slider("Noise (stable)", 0.0, 10.0, step=0.1, key="s_noise")
    with sb.container(border=True):
        st.markdown(f"<b style='color:{CORAL}'>● Volatile coin settings</b>", unsafe_allow_html=True)
        st.slider("Amplitude (volatile)", 0.0, 30.0, step=0.5, key="v_amp")
        st.slider("Noise (volatile)", 0.0, 10.0, step=0.1, key="v_noise")
    sb.checkbox("Use the same y-axis for both charts", key="same_y",
                help="A shared scale stops the small stable swings from being stretched to look dramatic.")
    sb.button("Reset comparison", on_click=reset_cmp)

    s = st.session_state
    stable = simulate(s.c_pattern, s.s_amp, s.c_freq, s.c_drift, s.s_noise, s.c_horizon, 100.0, s.c_seed)
    vol = simulate(s.c_pattern, s.v_amp, s.c_freq, s.c_drift, s.v_noise, s.c_horizon, 100.0, s.c_seed)
    ms, mv = sim_metrics(stable, s.c_horizon), sim_metrics(vol, s.c_horizon)
    lo = min(stable.price.min(), vol.price.min())
    hi = max(stable.price.max(), vol.price.max())
    pad = (hi - lo) * 0.05 + 0.5
    ratio = mv["vol"] / ms["vol"] if ms["vol"] > 0 else float("inf")

    ui.hero("cmp", "Comparison mode · stable vs volatile",
            [("Same trend.", None), ("", "br"), ("Totally different", "hl"), ("risk.", "serif")],
            "Two coins share the same pattern, frequency, drift and random seed. Only the <b>amplitude</b> and "
            "<b>noise</b> differ, and that alone changes how risky the ride feels.",
            [("Back to simulator", "Simulator", "light"), ("Real BTC data", "Real BTC Data", "dark")],
            ['<div class="chip-card"><small>Stable coin</small><b>Low σ</b><span class="up">calm ride</span></div>',
             '<div class="chip-pill">same seed ✺</div>',
             '<div class="chip-card dark"><small>Volatile coin</small><b>High σ</b></div>',
             '<div class="chip-pill lav">same drift</div>'],
            [("Stable", "A small"), ("Volatile", "A large"), ("Seed", "shared")], "STABLE VS VOLATILE · MODEL")

    ui.section("01", "Side by side", [("Calm coin vs", None), ("wild coin", "hl")],
               "Both charts share one y-axis by default, so the stable coin's small swings are not stretched to look dramatic.")
    cols = st.columns(2, gap="medium")
    for col, name, color, df, mm, ck, dark in [(cols[0], "Stable coin", STABLE, stable, ms, "card-sage-stable", False),
                                               (cols[1], "Volatile coin", VOLATILE, vol, mv, "card-dark-volatile", True)]:
        with col:
            with st.container(key=ck):
                ui.card_head("Small swings" if not dark else "Large swings", name,
                             f"A = {s.s_amp if not dark else s.v_amp:g} · σ = {s.s_noise if not dark else s.v_noise:g}",
                             lime=dark)
                tone = "white" if not dark else "forest"
                ui.stats([ui.stat("Volatility Index", mm["vol"], 2, suf="%", tone=tone),
                          ui.stat("Drift / day", mm["drift"], 2, sign=True, tone=tone),
                          ui.stat("Max swing", mm["swing"], 1, tone=tone)], key=f"stats-{ck}")
                view = thin(df)
                fig = go.Figure(go.Scatter(x=view.t, y=view.price, mode="lines", line=dict(color=color, width=2),
                                           name=name, hovertemplate="Day %{x:.1f}<br>Price %{y:.2f}<extra></extra>"))
                ui.style_fig(fig, f"{name} — Simulated Price", "Price (USD)", "Time (days)", height=400, dark=dark)
                if s.same_y:
                    fig.update_yaxes(range=[lo - pad, hi + pad])
                end_label(fig, float(df.t.iloc[-1]), float(df.price.iloc[-1]), f"{df.price.iloc[-1]:,.2f}", color, dark=dark)
                ui.chart(fig, f"chart-{ck}")

    drift_gap = abs(mv["drift"] - ms["drift"])
    drift_note = ("about the same trend — set by the shared drift" if drift_gap < 0.1 else
                  f"trends differ by {drift_gap:.2f}/day — random shocks pushed the volatile coin off the shared trend")
    change_note = ("similar overall result — only the journey differs" if abs(mv["change"] - ms["change"]) < 10 else
                   "very different end results — big swings make the outcome less certain")
    rows = [("Volatility Index (%)", ms["vol"], mv["vol"], f"{ms['vol']:.2f}", f"{mv['vol']:.2f}",
             f"volatile is {ratio:.1f}× jumpier" if np.isfinite(ratio) else "stable coin is perfectly flat"),
            ("Max swing (high − low)", ms["swing"], mv["swing"], f"{ms['swing']:.2f}", f"{mv['swing']:.2f}",
             f"{mv['swing'] / ms['swing']:.1f}× wider range" if ms["swing"] > 0 else "—"),
            ("Average drift (per day)", abs(ms["drift"]), abs(mv["drift"]), f"{ms['drift']:+.3f}", f"{mv['drift']:+.3f}",
             drift_note),
            ("Price change (%)", abs(ms["change"]), abs(mv["change"]), f"{ms['change']:+.1f}", f"{mv['change']:+.1f}",
             change_note)]
    body = []
    for i, (name, a, b, ta, tb, diff) in enumerate(rows):
        top = max(a, b, 1e-9)
        body.append(f'<tr style="--d:{0.1 * i:.1f}s"><td>{name}</td>'
                    f'<td class="s"><span class="n">{ta}</span><div class="barw"><div class="bar" style="width:{a / top * 100:.1f}%;--d:{0.2 + 0.1 * i:.1f}s"></div></div></td>'
                    f'<td class="v"><span class="n">{tb}</span><div class="barw"><div class="bar" style="width:{b / top * 100:.1f}%;--d:{0.3 + 0.1 * i:.1f}s"></div></div></td>'
                    f'<td>{diff}</td></tr>')
    ui.section("02", "Comparison summary", [("The numbers", None), ("side by side", "hl")])
    with st.container(key="card-summary"):
        ui.card_head("Summary", "Stable vs volatile", "bars are scaled to the larger value in each row")
        st.html('<table class="ctable"><thead><tr><th>Measure</th><th>Stable coin</th><th>Volatile coin</th>'
                f'<th>Difference</th></tr></thead><tbody>{"".join(body)}</tbody></table>')
    with st.expander("Overlay both coins on one chart"):
        ov = go.Figure()
        ov.add_trace(go.Scatter(x=thin(stable).t, y=thin(stable).price, name="Stable coin", line=dict(color=STABLE, width=2.4)))
        ov.add_trace(go.Scatter(x=thin(vol).t, y=thin(vol).price, name="Volatile coin", line=dict(color=VOLATILE, width=1.5)))
        ui.style_fig(ov, "Stable vs Volatile — same trend, different risk", "Price (USD)", "Time (days)")
        ui.chart(ov, "cmp-overlay")
    ui.insight(f"Both coins share the same pattern, frequency, drift and random seed — the only difference is amplitude "
               f"({s.s_amp:g} vs {s.v_amp:g}) and noise ({s.s_noise:g} vs {s.v_noise:g}). That alone makes the volatile "
               f"coin about <b>{ratio:.0f}× jumpier</b>. Two coins can follow the same trend and still carry very "
               "different risk.")


# ============================================================================ PAGE 3: REAL DATA
def shade_segments(fig, mask, x, color, row=None, max_shapes=80):
    """Shade contiguous True runs of mask as vertical bands."""
    m = mask.values.astype(int)
    edges = np.diff(np.concatenate([[0], m, [0]]))
    starts, ends = np.where(edges == 1)[0], np.where(edges == -1)[0] - 1
    order = np.argsort(-(ends - starts))[:max_shapes]
    for i in order:
        kw = dict(x0=x[starts[i]], x1=x[ends[i]], fillcolor=color, opacity=0.16, line_width=0, layer="below")
        if row:
            fig.add_vrect(row=row, col=1, **kw)
        else:
            fig.add_vrect(**kw)
    return len(starts)


def page_real():
    sb = st.sidebar
    ui.sidebar_brand("Real BTC data")
    sb.header("Real data filters")
    source = sb.radio("Dataset view", ["Feb–Apr 2025 (1-minute detail)", "Full history 2012–2025 (daily)"],
                      help="The detailed view uses the cleaned 1-minute data; the full history uses one row per day.")
    if source.startswith("Feb"):
        data, log = clean(st.session_state.na_method)
        dmin, dmax = data.index.min().date(), data.index.max().date()
        rng = sb.date_input("Date range", value=(pd.Timestamp("2025-03-01").date(), pd.Timestamp("2025-03-31").date()),
                            min_value=dmin, max_value=dmax, help="Default: one month (March 2025) for clarity.")
        interval = sb.selectbox("Time interval (resample)", ["1 minute", "15 minutes", "1 hour", "4 hours", "1 day"],
                                index=2)
        window_default, window_max = 24, 168
    else:
        data, log = load_daily(), None
        dmin, dmax = data.index.min().date(), data.index.max().date()
        rng = sb.date_input("Date range", value=(pd.Timestamp("2017-01-01").date(), dmax), min_value=dmin,
                            max_value=dmax)
        interval = sb.selectbox("Time interval (resample)", ["1 day", "1 week", "1 month"], index=0)
        window_default, window_max = 30, 180
    window = sb.slider("Rolling window (periods) for volatility", 3, window_max, window_default,
                       help="Volatility is measured as the standard deviation of returns over this many periods.")
    pct = sb.slider("Volatile-period threshold (percentile)", 50, 95, 75, step=5,
                    help="Periods whose rolling volatility is above this percentile are marked as volatile.")
    show_candles = sb.toggle("Candlestick view for price chart", value=False)
    if log is not None:
        with sb.container(border=True):
            st.markdown("**Data cleaning summary**")
            st.caption(f"{log['rows_loaded']:,} rows loaded · {log['missing_minutes']:,} missing minutes "
                       f"handled ({st.session_state.na_method.lower()}) · Timestamp → Date · Close → Price. "
                       "Details in **Data Prep**.")

    ui.hero("real", "Real Bitcoin data · 2012 – 2025",
            [("Real Bitcoin,", None), ("", "br"), ("minute", "hl"), ("by minute.", "hl")],
            "Price, High vs Low, volume and stable vs volatile periods from the real <b>btcusd_1-min_data.csv</b> "
            "dataset. Use the sidebar filters, and every chart reshapes itself.",
            [("How it was cleaned", "Data Prep", "light"), ("Learn the maths", "Learn the Maths", "dark")],
            ['<div class="chip-card"><small>Rows in raw file</small><b>7.16M</b><span class="up">1-min OHLCV</span></div>',
             '<div class="chip-pill">4 charts ✺</div>',
             '<div class="chip-card dark"><small>Gap found</small><b>1,160 min</b></div>',
             '<div class="chip-pill lav">volume ↔ moves</div>'],
            [("From", "2012"), ("To", "2025"), ("Step", "1 min")], "BTC / USD · REAL DATA")

    if not isinstance(rng, (list, tuple)) or len(rng) != 2:
        st.info("Pick an end date to complete the date range.")
        return
    sub = data.loc[str(rng[0]):str(rng[1])]
    if interval == "1 minute" and len(sub) > 60_000:
        st.warning("1-minute view is limited to about 6 weeks for speed — showing the first 60,000 minutes.")
        sub = sub.iloc[:60_000]
    df = resample(sub, interval)
    if len(df) < 5:
        st.warning("Not enough data in this range — widen the date range or choose a smaller interval.")
        return
    df["Rolling vol %"] = df["Return %"].rolling(window, min_periods=max(3, window // 3)).std()
    thr = df["Rolling vol %"].quantile(pct / 100)
    df["Volatile"] = df["Rolling vol %"] > thr
    n = len(df)
    LT = line_trace(n)

    ui.section("00", "Key metrics", [("This range", None), ("at a glance", "hl")],
               f"<b>{n:,} {interval} periods</b> from {df.index.min():%d %b %Y} to {df.index.max():%d %b %Y}. "
               "Hover over any chart for exact values; drag to zoom, double-click to reset.")
    vol_sum = df["Volume"].sum()
    ui.stats([
        ui.stat("Average close", df["Price"].mean(), 0, pre="$", tone="lime", sub="mean of closes"),
        ui.stat("Volatility Index", df["Return %"].std(), 3, suf="%", tone="white", sub=f"std of {interval} % changes"),
        ui.stat("Highest high", df["High"].max(), 0, pre="$", tone="sage", sub=f"{df['High'].idxmax():%d %b %Y}"),
        ui.stat("Lowest low", df["Low"].min(), 0, pre="$", tone="slate", sub=f"{df['Low'].idxmin():%d %b %Y}"),
        ui.stat("Total volume", vol_sum / 1000 if vol_sum >= 10000 else vol_sum, 1 if vol_sum >= 10000 else 0,
                suf="k BTC" if vol_sum >= 10000 else " BTC", tone="char", sub=f"{vol_sum:,.0f} BTC traded"),
    ], key="real-stats")

    # ---- 1. price over time
    ui.section("01", "Price over time", [("Bitcoin's", None), ("price path", "hl")])
    with st.container(key="card-real-price"):
        ui.card_head("Chart 01", "Close price over time", f"{interval} · {'candlestick' if show_candles else 'line'}")
        if show_candles:
            fig = go.Figure(go.Candlestick(x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Price"],
                                           name="BTC/USD", increasing_line_color=UP, decreasing_line_color=DOWN,
                                           increasing_fillcolor=UP, decreasing_fillcolor=DOWN))
            fig.update_layout(xaxis_rangeslider_visible=False)
        else:
            fig = go.Figure()
            if LT is go.Scatter:
                fig.add_trace(go.Scatter(x=df.index, y=df["Price"], mode="lines", line=dict(color=LIME2, width=9),
                                         opacity=0.5, hoverinfo="skip", showlegend=False))
            fig.add_trace(LT(x=df.index, y=df["Price"], mode="lines", name="Close price", line=dict(color=PRICE, width=2)))
        ui.style_fig(fig, f"Bitcoin Close Price Over Time ({interval})", "Close price (USD)")
        if not show_candles:
            end_label(fig, df.index[-1], float(df["Price"].iloc[-1]), fmt_usd(df["Price"].iloc[-1]), PRICE)
        span_days = (df.index.max() - df.index.min()).days
        quick = [(7, "1W", "day"), (1, "1M", "month"), (6, "6M", "month"), (1, "1Y", "year")]
        buttons = [dict(count=c, label=l, step=u, stepmode="backward") for c, l, u in quick
                   if (c * {"day": 1, "month": 30, "year": 365}[u]) < span_days]
        if buttons:
            fig.update_xaxes(rangeselector=dict(buttons=buttons + [dict(step="all", label="All")], x=0, y=1.0,
                                                yanchor="bottom", bgcolor="rgba(27,46,36,.06)", activecolor=LIME,
                                                bordercolor="rgba(0,0,0,0)", font=dict(family="Figtree, sans-serif",
                                                                                      size=12, color="#14241B")))
            fig.update_layout(title_y=0.995, margin_t=84)
        ui.chart(fig, "real-price")
        first, last = df["Price"].iloc[0], df["Price"].iloc[-1]
        big = df["Return %"].abs().idxmax()
        ui.insight(f"The price moved from {fmt_usd(first)} to {fmt_usd(last)} (<b>{(last / first - 1) * 100:+.1f}%</b>), "
                   f"ranging between {fmt_usd(df['Price'].min())} and {fmt_usd(df['Price'].max())}. The biggest single "
                   f"{interval} move was <b>{df.loc[big, 'Return %']:+.2f}%</b> on {big:%d %b %Y %H:%M}.")

    # ---- 2. high vs low
    ui.section("02", "High vs Low", [("The gap is the", None), ("volatility", "hl")])
    with st.container(key="card-real-hl"):
        ui.card_head("Chart 02", "High vs Low comparison", f"per {interval} period")
        hl = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3], vertical_spacing=0.07)
        hl.add_trace(LT(x=df.index, y=df["Low"], name="Low", line=dict(color=DOWN, width=1.3)), row=1, col=1)
        hl.add_trace(LT(x=df.index, y=df["High"], name="High", line=dict(color=UP, width=1.3), fill="tonexty",
                        fillcolor=BAND), row=1, col=1)
        hl.add_trace(go.Bar(x=df.index, y=df["Range %"], name="Range % (High − Low) / Close", marker_color=FOREST,
                            marker_line_width=0), row=2, col=1)
        ui.style_fig(hl, f"High vs Low Price per {interval} period", "Price (USD)", height=540)
        hl.update_yaxes(title_text="Range %", row=2, col=1)
        hl.update_xaxes(title_text="", row=1, col=1)
        ui.chart(hl, "real-hl")
        wide = df["Range %"].idxmax()
        ui.insight(f"The shaded gap between High and Low is the volatility inside each period. On average the price "
                   f"stretched <b>{df['Range %'].mean():.2f}%</b> within one {interval} period; the widest stretch was "
                   f"<b>{df.loc[wide, 'Range %']:.2f}%</b> on {wide:%d %b %Y %H:%M}. Wide gaps cluster in the jumpy "
                   "stretches of chart 01.")

    # ---- 3. volume
    ui.section("03", "Volume analysis", [("Busy markets", None), ("move more", "hl")])
    ok = df[["Volume", "Return %"]].dropna()
    ok = ok[ok["Volume"] > 0]
    x, y = ok["Volume"], ok["Return %"].abs()
    r = float(np.corrcoef(x, y)[0, 1]) if len(ok) > 2 else float("nan")
    with st.container(key="card-real-vol"):
        ui.card_head("Chart 03", "Trading volume vs size of price change", f"correlation r = {r:.2f}")
        vcol1, vcol2 = st.columns([3, 2], gap="medium")
        with vcol1:
            vf = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.55, 0.45], vertical_spacing=0.07)
            vf.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume (BTC)", marker_color=VIOLET, marker_line_width=0,
                                marker_cornerradius=3),
                         row=1, col=1)
            vf.add_trace(go.Bar(x=df.index, y=df["Return %"].abs(), name="Size of price change |%|",
                                marker_color=VOLATILE, marker_line_width=0, marker_cornerradius=3), row=2, col=1)
            ui.style_fig(vf, "Trading Volume vs Size of Price Change", "Volume (BTC)", height=480)
            vf.update_yaxes(title_text="|Change| %", row=2, col=1)
            vf.update_xaxes(title_text="", row=1, col=1)
            ui.chart(vf, "real-vol")
        with vcol2:
            SC = go.Scatter if len(ok) <= 4000 else go.Scattergl
            sc = go.Figure(SC(x=x, y=y, mode="markers", marker=dict(color=FOREST, size=6, opacity=0.4,
                                                                    line=dict(width=0)),
                              name="periods", hovertemplate="Volume %{x:,.1f} BTC<br>|Change| %{y:.2f}%<extra></extra>"))
            if len(ok) > 2:
                k, b0 = np.polyfit(x, y, 1)
                xs = np.linspace(x.min(), x.max(), 50)
                sc.add_trace(go.Scatter(x=xs, y=k * xs + b0, mode="lines", line=dict(color=VOLATILE, width=3), name="trend line"))
            ui.style_fig(sc, f"Volume vs |price change|  (r = {r:.2f})", "|Change| %", "Volume (BTC)", height=480)
            sc.update_layout(hovermode="closest")
            ui.chart(sc, "real-scatter")
        strength = ("strong" if abs(r) >= 0.6 else "moderate" if abs(r) >= 0.3 else "weak")
        ui.insight(f"The correlation between volume and the size of the price change is <b>r = {r:.2f}</b> "
                   f"({strength} and {'positive' if r > 0 else 'negative'}). "
                   + ("Busy periods usually come with bigger price moves — heavy trading and volatility go together."
                      if r > 0.3 else "Volume alone is not a reliable signal of big moves in this range."))

    # ---- 4. stable vs volatile periods
    ui.section("04", "Stable vs volatile", [("Calm stretches,", None), ("wild stretches", "hl")])
    with st.container(key="card-real-sv"):
        ui.card_head("Chart 04", "Stable vs volatile periods", f"{window}-period rolling std · {pct}th percentile")
        sv = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.07)
        calm = df["Price"].where(~df["Volatile"])
        wild = df["Price"].where(df["Volatile"])
        sv.add_trace(LT(x=df.index, y=calm, name="Stable period", line=dict(color=STABLE, width=1.8),
                        connectgaps=False), row=1, col=1)
        sv.add_trace(LT(x=df.index, y=wild, name="Volatile period", line=dict(color=VOLATILE, width=2),
                        connectgaps=False), row=1, col=1)
        sv.add_trace(LT(x=df.index, y=df["Rolling vol %"], name=f"Rolling volatility ({window} periods)",
                        line=dict(color=VIOLET, width=1.6)), row=2, col=1)
        sv.add_hline(y=thr, line=dict(color=VOLATILE, dash="dash", width=1.4), row=2, col=1,
                     annotation_text=f"threshold ({pct}th pct)", annotation_position="top left")
        n_seg = shade_segments(sv, df["Volatile"].fillna(False), df.index, VOLATILE, row=1)
        ui.style_fig(sv, "Stable (green) vs Volatile (orange, shaded) periods", "Close price (USD)", height=580)
        sv.update_yaxes(title_text="Rolling vol %", row=2, col=1)
        sv.update_xaxes(title_text="", row=1, col=1)
        ui.chart(sv, "real-sv")
        share = df["Volatile"].mean() * 100
        peak = df["Rolling vol %"].idxmax()
        ui.insight(f"Using a {window}-period rolling standard deviation, <b>{share:.0f}%</b> of this range is marked "
                   f"volatile across <b>{n_seg} separate stretches</b> (above the {pct}th percentile, {thr:.3f}%). The "
                   f"most turbulent point was around <b>{peak:%d %b %Y %H:%M}</b>. Calm stretches look almost flat — like "
                   "the stable coin in the simulator — while volatile stretches look like the high-amplitude, "
                   "high-noise coin.")

    with st.expander("See the data behind these charts"):
        st.dataframe(df.round(3), width="stretch", height=300)
        st.download_button("Download this view (CSV)", df.round(4).to_csv(), "btc_view.csv", "text/csv")


# ============================================================================ PAGE 4: DATA PREP
def page_prep():
    sb = st.sidebar
    ui.sidebar_brand("Data preparation")
    sb.header("Data preparation")
    sb.radio("How should missing minutes be handled?",
             ["Drop the missing minutes", "Forward-fill (repeat last price)", "Linear interpolation"], key="na_method",
             help="Your choice is used everywhere in the Real BTC Data section too.")
    sb.caption("Dropping is the honest default: no trades were recorded, so we do not invent prices. "
               "Filling would draw a flat or straight line across the gap and make that stretch look calmer than "
               "it really was.")

    raw = load_raw()
    clean_df, log = clean(st.session_state.na_method)
    ui.hero("prep", "Stage 4 · Data preparation & exploration",
            [("From raw rows", None), ("", "br"), ("to", "serif"), ("clean signal.", "hl")],
            f"The original file <b>btcusd_1-min_data.csv</b> has <b>{FULL_ROWS:,} rows</b> (one per minute from "
            f"{FULL_START} to {FULL_END}, about 357 MB), too big to deploy. We kept a <b>3-month subset "
            "(1 Feb – 30 Apr 2025)</b> of the raw rows, exactly as they appear in the original file, and clean it here "
            "step by step.",
            [("See the charts", "Real BTC Data", "light"), ("Learn the maths", "Learn the Maths", "dark")],
            [f'<div class="chip-card"><small>Rows kept</small><b>{log["rows_loaded"] / 1000:,.0f}k</b><span class="up">raw 1-min</span></div>',
             '<div class="chip-pill">7 steps ✺</div>',
             f'<div class="chip-card dark"><small>Missing minutes</small><b>{log["missing_minutes"]:,}</b></div>',
             '<div class="chip-pill lav">Close → Price</div>'],
            [("Load", "read_csv"), ("Fix", "dropna"), ("Rename", "Price")], "CLEANING PIPELINE · 7 STEPS")

    ui.section("00", "Seven steps", [("The cleaning", None), ("pipeline", "hl")],
               "Each card is one step of the pipeline, run live on the real data.")

    with st.container(key="card-step1"):
        ui.step_head(1, "Load the dataset", "read_csv")
        st.code('df = pd.read_csv("data/btc_1min_raw_2025_feb_apr.csv")\ndf.head()', language="python")
        st.dataframe(raw.head(), width="stretch")
        ui.stats([ui.stat("Rows", raw.shape[0], 0, tone="lime"), ui.stat("Columns", raw.shape[1], 0, tone="white"),
                  ui.stat("Memory", raw.memory_usage(deep=True).sum() / 1e6, 1, suf=" MB", tone="white")], key="prep-s1")

    with st.container(key="card-step2"):
        ui.step_head(2, "Check the columns and their types", "shape · dtypes · describe")
        st.code("df.shape, df.dtypes, df.describe()", language="python")
        x1, x2 = st.columns([1, 2])
        x1.dataframe(raw.dtypes.astype(str).rename("dtype"), width="stretch")
        x2.dataframe(raw.describe().round(2), width="stretch")
        st.markdown("All six columns are numbers (`float64`). **Timestamp** is a large number — seconds since "
                    "1 Jan 1970 (Unix time) — so it is not yet a readable date.")

    with st.container(key="card-step3"):
        ui.step_head(3, "Convert Timestamp into a proper date-time", "to_datetime")
        st.code('df["Timestamp"] = pd.to_datetime(df["Timestamp"], unit="s")', language="python")
        demo = raw[["Timestamp"]].head(3).copy()
        demo["Converted"] = pd.to_datetime(demo["Timestamp"], unit="s")
        st.dataframe(demo.rename(columns={"Timestamp": "Before (Unix seconds)", "Converted": "After (date-time)"}),
                     width="stretch", hide_index=True)

    with st.container(key="card-step4"):
        ui.step_head(4, "Handle missing data", "isna · reindex · dropna")
        st.code('df.isna().sum()\n'
                'full = pd.date_range(df.index.min(), df.index.max(), freq="1min")\n'
                'df = df.reindex(full)          # minutes with no record become NaN rows\n'
                'df = df.dropna()               # or .ffill() / .interpolate()', language="python")
        ui.stats([ui.stat("Blank cells in file", log["nan_cells"], 0, tone="white"),
                  ui.stat("Missing minutes found", log["missing_minutes"], 0, tone="lime"),
                  ui.stat("NaN rows after handling", log["nan_rows_after_handling"], 0, tone="white"),
                  ui.stat("Rows after cleaning", log["rows_final"], 0, tone="char")], key="prep-s4")
        st.markdown(f"`isna()` finds **no blank cells**, but the data is not complete: when we build the full minute grid, "
                    f"**{log['missing_minutes']:,} minutes are missing** — a gap of about 19 hours on **15 March 2025 "
                    f"(00:00 – 19:21)**. Current choice: **{st.session_state.na_method}** (change it in the sidebar).")
        g = clean_df.loc["2025-03-14 12:00":"2025-03-16 06:00", "Price"]
        g = g.reindex(pd.date_range("2025-03-14 12:00", "2025-03-16 06:00", freq="1min"))  # show dropped minutes as a gap
        gf = go.Figure(go.Scatter(x=g.index, y=g, mode="lines", line=dict(color=PRICE, width=1.6), name="Price",
                                  connectgaps=False))
        gf.add_vrect(x0="2025-03-15 00:00", x1="2025-03-15 19:21", fillcolor=CORAL, opacity=0.14, line_width=0,
                     annotation_text="missing minutes", annotation_position="top left")
        ui.style_fig(gf, "Zoom on the gap: 14–16 March 2025", "Price (USD)", height=340)
        ui.chart(gf, "prep-gap")

    with st.container(key="card-step5"):
        ui.step_head(5, "Other quality checks", "duplicates · High ≥ Low · volume")
        q = pd.DataFrame({"Check": ["Duplicate timestamps", "Rows where High < Low", "Minutes with zero volume",
                                    "Timestamps sorted in order"],
                          "Result": [str(log["duplicates"]), str(log["bad_high_low"]), f"{log['zero_volume']:,}", "Yes"],
                          "Action": ["None needed", "None needed",
                                     "Kept — a quiet minute with no trades is real information", "Sorted to be safe"]})
        st.dataframe(q, hide_index=True, width="stretch")

    with st.container(key="card-step6"):
        ui.step_head(6, "Rename columns into simpler names", "rename")
        st.code('df = df.rename(columns={"Close": "Price"})\ndf.index.name = "Date"', language="python")
        st.dataframe(clean_df.head(), width="stretch")

    with st.container(key="card-step7"):
        ui.step_head(7, "Subset for simplicity", "loc · resample")
        st.markdown("For clear charts we work with **one month at a time** by default (March 2025 — it contains both "
                    "calm days and sharp swings), and group the minutes into hours. You can pick any range and interval "
                    "in **Real BTC Data**.")
        st.code('march = df.loc["2025-03-01":"2025-03-31"]\n'
                'hourly = march.resample("1h").agg({"Open": "first", "High": "max", "Low": "min",\n'
                '                                    "Price": "last", "Volume": "sum"})', language="python")
        march = resample(clean_df.loc["2025-03-01":"2025-03-31"], "1 hour")
        ui.stats([ui.stat("Shape after subset", text=f"{march.shape[0]} × {march.shape[1]}", tone="lime"),
                  ui.stat("From", text=f"{march.index.min():%d %b %Y}", tone="white"),
                  ui.stat("To", text=f"{march.index.max():%d %b %Y}", tone="white")], key="prep-s7")
        st.download_button("Download the cleaned 1-minute data (CSV)", clean_df.to_csv(), "btc_clean_feb_apr_2025.csv",
                           "text/csv")
    ui.insight("Loaded → checked types → converted Timestamp → found & handled missing minutes → quality checks → "
               "renamed Close to Price → subset to one month.", label="Cleaning log", light=True)


# ============================================================================ PAGE 5: MATHS
def page_maths():
    ui.sidebar_brand("Learn the maths")
    st.sidebar.header("Learn the maths")
    st.sidebar.markdown("Every slider in the app maps to exactly one symbol:\n\n"
                        "- **Amplitude** → A\n- **Frequency** → f\n- **Drift** → μ\n- **Noise** → σ\n"
                        "- **Time horizon** → T")
    ui.hero("maths", "Learn the maths",
            [("The maths", None), ("behind every", "hl"), ("swing.", "serif")],
            "Four ideas build every chart in this app: <b>sine and cosine</b> for cycles, the <b>integral</b> for the "
            "trend, <b>normal random noise</b> for shocks, and the <b>standard deviation</b> to measure volatility.",
            [("Try the simulator", "Simulator", "light"), ("Compare coins", "Compare", "dark")],
            ['<div class="chip-card"><small>Cycles</small><b>sin · cos</b><span class="up">period T / f</span></div>',
             '<div class="chip-pill">∫ μ dτ ✺</div>',
             '<div class="chip-card dark"><small>Shocks</small><b>σ · ε</b></div>',
             '<div class="chip-pill lav">std of returns</div>'],
            [("Cycles", "A·sin"), ("Trend", "∫μ"), ("Shocks", "σε")], "THE MODEL · P(t)")
    with st.container(key="card-model"):
        ui.card_head("Model", "One formula, four parts", lime=True)
        st.latex(r"P(t) = \underbrace{P_0}_{\text{start}} + \underbrace{A\sin\!\left(\tfrac{2\pi f t}{T}\right)}_{\text{cycles}}"
                 r" + \underbrace{\int_0^t \mu\,d\tau}_{\text{trend}} + \underbrace{\sigma\,\varepsilon(t)}_{\text{shocks}}")

    ui.section("01", "Cycles", [("Sine and cosine:", None), ("regular cycles", "hl")])
    with st.container(key="card-m1"):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            A = st.slider("A (amplitude)", 1.0, 20.0, 10.0, key="m_A")
            f = st.slider("f (frequency)", 1, 8, 2, key="m_f")
            st.markdown("cos(x) = sin(x + π/2): the **same wave shifted by a quarter-cycle**, so cosine starts at a peak "
                        "while sine starts in the middle. One wave lasts **T / f** days.")
        t = np.linspace(0, 100, 600)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=t, y=A * np.sin(2 * np.pi * f * t / 100), name="A·sin(2πft/T)",
                                 line=dict(color=FOREST, width=2.6)))
        fig.add_trace(go.Scatter(x=t, y=A * np.cos(2 * np.pi * f * t / 100), name="A·cos(2πft/T)",
                                 line=dict(color=CORAL, width=2.2, dash="dash")))
        ui.style_fig(fig, "Sine vs cosine (T = 100 days)", "Swing", "Time (days)", height=340)
        with c2:
            ui.chart(fig, "m-sine")

    ui.section("02", "Trend", [("The integral:", None), ("rate → trend", "hl")])
    with st.container(key="card-m2"):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            shape = st.radio("Drift rate μ(t)", ["Constant", "Speeding up", "Reversing"], key="m_shape")
            st.markdown("The integral **adds up the area under the rate curve**. A constant rate gives a straight line "
                        "(∫μ dτ = μt); a rate that changes gives a curved trend. The app computes it as a running total "
                        "(trapezoid rule) — the numerical version of the integral.")
        t = np.linspace(0, 100, 401)
        mu = {"Constant": np.full_like(t, 0.3), "Speeding up": 0.006 * t, "Reversing": 0.6 - 0.012 * t}[shape]
        area = np.concatenate([[0], np.cumsum((mu[1:] + mu[:-1]) / 2 * np.diff(t))])
        fi = make_subplots(rows=1, cols=2, subplot_titles=("Rate μ(t) — shaded area", "Accumulated trend ∫₀ᵗ μ dτ"))
        fi.add_trace(go.Scatter(x=t, y=mu, fill="tozeroy", fillcolor=BAND, line=dict(color=FOREST, width=2.2), name="μ(t)"),
                     row=1, col=1)
        fi.add_trace(go.Scatter(x=t, y=area, line=dict(color=VIOLET, width=3), name="∫μ dτ"), row=1, col=2)
        ui.style_fig(fi, "", "", "Time (days)", height=340)
        fi.update_layout(showlegend=False, margin=dict(t=34))
        with c2:
            ui.chart(fi, "m-integral")

    ui.section("03", "Shocks", [("Random noise:", None), ("no pattern", "hl")])
    with st.container(key="card-m3"):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            sig = st.slider("σ (noise)", 0.5, 10.0, 3.0, key="m_sig")
            st.markdown("Each shock is σ·ε with ε drawn from a **normal (bell-curve) distribution** with mean 0. About "
                        f"68% of shocks fall within ±σ (±{sig:g}) and 95% within ±2σ (±{2 * sig:g}). Shocks have no "
                        "pattern, so — unlike a sine wave — they cannot be predicted.")
        e = np.random.default_rng(1).standard_normal(5000) * sig
        counts, edges = np.histogram(e, bins=np.linspace(-32, 32, 65))
        hf = go.Figure(go.Bar(x=(edges[:-1] + edges[1:]) / 2, y=counts, marker_color=VOLATILE, marker_line_width=0, marker_cornerradius=4,
                              opacity=0.85, name="shocks", hovertemplate="Shock %{x:.1f}<br>Count %{y}<extra></extra>"))
        for k, dash in [(1, "dash"), (2, "dot")]:
            for sgn in (-1, 1):
                hf.add_vline(x=sgn * k * sig, line=dict(color=FOREST, dash=dash, width=1.4))
        ui.style_fig(hf, "5,000 random shocks σ·ε", "Count", "Shock size", height=340)
        hf.update_layout(bargap=0.08)
        with c2:
            ui.chart(hf, "m-noise")

    ui.section("04", "Measure", [("Volatility:", None), ("one number", "hl")])
    with st.container(key="card-m4"):
        st.latex(r"r_i = \frac{P_i - P_{i-1}}{P_{i-1}}\times 100\%, \qquad "
                 r"\text{Volatility Index} = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(r_i-\bar r)^2}")
        st.markdown("The **Volatility Index** is the standard deviation of the percentage changes. A stablecoin's changes "
                    "are all close to 0, so its index is near 0%; Bitcoin's changes are large in both directions, so its "
                    "index is much higher. **Average drift** is the slope of the best-fit straight line through the "
                    "price (least squares) — the average trend per day.")

    ui.section("05", "Glossary", [("Words you", None), ("will meet", "hl")])
    with st.container(key="card-glossary"):
        st.dataframe(pd.DataFrame({
            "Term": ["Amplitude (A)", "Frequency (f)", "Drift (μ)", "Integral", "Noise (σ)", "Volatility",
                     "Stablecoin", "OHLCV"],
            "Meaning": ["Height of the swings above/below the trend", "Number of complete waves in the window",
                        "Long-term trend rate per day", "Adds up a rate over time (area under the curve)",
                        "Strength of random shocks", "How much and how often the price changes",
                        "Coin designed to stay at $1 (e.g. USDT, USDC)",
                        "Open, High, Low, Close, Volume — the dataset's price columns"]}),
            hide_index=True, width="stretch")


# ============================================================================ ROUTER
ROUTES = {"Simulator": ("sim", page_simulator), "Compare": ("cmp", page_compare), "Real BTC Data": ("real", page_real),
          "Data Prep": ("prep", page_prep), "Learn the Maths": ("maths", page_maths)}
slug, render = ROUTES[page]
with st.container(key=f"pg-{slug}"):
    render()
    ui.footer(PAGES)

st.sidebar.divider()
st.sidebar.toggle("Heavy motion", key="motion_on",
                  help="Page curtains, parallax, the custom cursor and big entrance animations. Turn off for a calmer view.")
st.sidebar.caption("Mathematics for AI-I · FA-2 · Built with Python, pandas, NumPy, Plotly and Streamlit. "
                   "Simulations are for learning only — not financial advice.")
