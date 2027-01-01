"""
Crypto Volatility Visualizer
Simulating market swings with Mathematics for AI and Python  (FA-2: Dashboarding & Deployment)

Sections
  1. Simulator        - build a price line from sine / cosine waves, an integral (drift) and random noise
  2. Compare          - stable coin vs volatile coin side by side
  3. Real BTC Data    - price, High vs Low, volume and stable/volatile periods from the real dataset
  4. Data Prep        - the cleaning pipeline (load, inspect, convert timestamps, handle missing data, rename, subset)
  5. Learn the Maths  - the formulas behind every control

The look and motion live in ui.py and web/: every page opens with a 3D machine built from the numbers on that page.
Run locally:  streamlit run app.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).parent))  # so ui.py loads from any working directory
import ui  # noqa: E402
from ui import BLUE, INK, MONO, ORANGE, PAPER, RUST, SKY  # noqa: E402

# ----------------------------------------------------------------------------- setup
st.set_page_config(page_title="wavelet: Crypto Volatility Visualizer", page_icon="🟦", layout="wide",
                   initial_sidebar_state="auto")

DATA_DIR = Path(__file__).parent / "data"
RAW_SUBSET = DATA_DIR / "btc_1min_raw_2025_feb_apr.csv"
DAILY_FILE = DATA_DIR / "btc_daily_full_history.csv"

# Facts about the full raw file (measured once by prepare_data.py; the 357 MB file is not deployed)
FULL_ROWS, FULL_START, FULL_END = 7_163_677, "1 Jan 2012", "15 Aug 2025"

# Chart colours. Blue always means calm or up, orange always means volatile or down. The pair stays apart for every kind of
# colour blindness, and every series is also labelled.
PRICE, STABLE, VOLATILE, UP, DOWN = INK, BLUE, ORANGE, BLUE, ORANGE
BAND = "rgba(0,85,255,.14)"


def end_label(fig, x, y, text, color, row=None, col=None):
    """Direct label beside the last point of a series: a square plus its value in the right margin, clear of the line."""
    kw = dict(row=row, col=col) if row else {}
    fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", marker=dict(size=10, color=color, symbol="square"),
                             hoverinfo="skip", showlegend=False), **kw)
    fig.add_annotation(x=x, y=y, text=text, showarrow=False, xanchor="left", yanchor="middle", xshift=11, name="end",
                       font=dict(family=MONO, size=13, color=PAPER), bgcolor=RUST if color == ORANGE else color, borderpad=5, **kw)


def striped(color):
    """Bar fill made of vertical stripes."""
    return dict(color=color, line=dict(width=0), pattern=dict(shape="|", fgcolor=PAPER, size=6, solidity=.3, fillmode="overlay"))


PAGES = ["Simulator", "Compare", "Real BTC Data", "Data Prep", "Learn the Maths"]
SLUGS = dict(zip(PAGES, ["sim", "cmp", "real", "prep", "maths"]))
PATTERNS = ["Sine wave", "Cosine wave", "Random noise", "Combined (realistic)"]
NA_METHODS = ["Drop the missing minutes", "Forward-fill (repeat last price)", "Linear interpolation"]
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
            "change": float((last - first) / abs(first) * 100) if first else 0.0}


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


@st.cache_data
def months():
    """One [close, daily volatility %] pair per month since January 2012, for the city on the Real BTC Data page."""
    d = load_daily()["Price"]
    m = pd.DataFrame({"close": d.resample("MS").last(), "vol": d.pct_change().mul(100).resample("MS").std()})
    return [[round(float(a), 2 if a < 100 else 0), round(float(b), 2)] for a, b in m.itertuples(index=False)], [f"{i:%b %Y}" for i in m.index]


@st.cache_data
def btc_pulse():
    """Recent Bitcoin line and its daily volatility, used by the header on pages without a simulation."""
    d = load_daily()["Price"].iloc[-160:]
    return dict(curve=unit(d), vol=round(float(d.pct_change().std() * 100), 2))


def unit(series, n=160):
    """A line squeezed to 0..1 and at most n points, for the header grid and the display on the machine."""
    a = np.asarray(series, dtype=float)
    a = a[np.linspace(0, len(a) - 1, min(n, len(a))).astype(int)]
    span = a.max() - a.min()
    return [round(float(v), 3) for v in ((a - a.min()) / span if span > 0 else a * 0 + .5)]


def belt(df, n=36):
    """The simulated price as n candles, measured in price units above the lowest one."""
    blocks = np.array_split(df["price"].to_numpy(), n)
    low = min(float(b.min()) for b in blocks)
    return [[round(float(v) - low, 2) for v in (b[0], b.max(), b.min(), b[-1])] for b in blocks]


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


def pick_c_pattern(name):
    if name in PATTERNS:
        st.session_state.c_pattern = name


def pick_method(name):
    if name in NA_METHODS:
        st.session_state.na_method = name


def set_from_machine(v):
    """A visitor moved a part of the machine: pistons (amplitude), plank (drift), cubes (noise) or the die (seed)."""
    if "amp" in v:
        st.session_state.amp = float(min(30.0, max(0.0, round(float(v["amp"]) * 2) / 2)))
    if "drift" in v:
        st.session_state.drift = float(min(1.0, max(-1.0, round(float(v["drift"]) * 20) / 20)))
    if "noise" in v:
        st.session_state.noise = float(min(10.0, max(0.0, round(float(v["noise"]), 1))))
    if "seed" in v:
        st.session_state.seed = int(min(9999, max(0, int(v["seed"]))))


page = st.session_state.page or st.session_state.get("_last_page", "Simulator")
st.session_state["_last_page"] = page
ui.init(page, SLUGS[page], st.session_state.motion_on)
ui.sidebar_brand()
# One slot per page, in the sidebar and in the main area. A page always renders into its own slot, so while a slow page
# is still loading, the one being left can be hidden instead of showing through (see "one page at a time" in web/style.css).
SIDE = {p: st.sidebar.container(key=f"side-{s}") for p, s in SLUGS.items()}
ui.topbar(PAGES, on_cta=go_real, on_nav=keep_page)


PATTERN_TABS = [
    ("Sine wave", "Sine", "Sine wave", "Smooth ups and downs that start from the middle of the swing."),
    ("Cosine wave", "Cosine", "Cosine wave", "The same wave moved a quarter-cycle, so it starts at a peak."),
    ("Random noise", "Noise", "Random noise", "A random walk with rare jumps. It has no pattern, so nobody can predict it."),
    ("Combined (realistic)", "Combined", "Combined (realistic)", "Cycles, trend and shocks at once. The closest to a real chart."),
]
FACTS = [f"{FULL_ROWS:,} minutes of Bitcoin", f"{FULL_START} to {FULL_END}", "One wave", "One integral", "One roll of the dice", "One price"]


# ============================================================================ PAGE 1: SIMULATOR
def page_simulator():
    sb = SIDE[page]
    sb.header("Simulation controls")
    sb.caption("Change a control and the chart morphs to the new shape instantly.")
    sb.selectbox("Price pattern", PATTERNS, key="pattern",
                 help="Sine/Cosine = regular cycles · Random noise = unpredictable shocks · "
                      "Combined = cycles + drift + shocks together")
    sb.slider("Amplitude A (swing size)", 0.0, 30.0, step=0.5, key="amp",
              help="How tall each swing is, in price units above and below the trend.")
    sb.slider("Frequency f (waves)", 1, 20, key="freq",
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

    calm = "calm" if m["vol"] < 1 else "moderate" if m["vol"] < 4 else "Bitcoin-like"
    ui.live(set_from_machine, pattern=s.pattern, amp=s.amp, freq=s.freq, drift=s.drift, noise=s.noise, seed=int(s.seed), vol=m["vol"], curve=unit(df["price"]), candles=belt(df))
    ui.hero("sim", ["Build a market", "[out of maths]", "and watch it move."], "No real prices on this page",
            "A cycle, a trend and random shocks go in. A price comes out. Change any part and the machine, the charts and "
            "every number follow.",
            [("See real Bitcoin", "Real BTC Data"), ("Compare two coins", "Compare")],
            badge=f"Volatility {m['vol']:.2f}%", meta="Mathematics for AI-I, FA-2", total=4)
    ui.machine("sim", "Drag the pistons, tilt the plank, roll the die", "Out: the simulated price as candles", PATTERN_TABS,
               active=s.pattern, on_pick=pick_pattern)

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
    ui.section("Readings", "Your market,\nmeasured.",
               "The figures count to their new value when a control changes. The small tag shows the change since your last setting.",
               meta=f"{s.pattern}, seed {s.seed}")
    ui.stats([
        ui.stat("Volatility Index", m["vol"], 2, suf="%", delta=dv, good=gv, sub=f"{calm} behaviour", tone="blue" if m["vol"] < 4 else "orange",
                note="Standard deviation of the day-to-day % change in price. Higher = jumpier."),
        ui.stat("Average drift", m["drift"], 3, suf=" /day", sign=True, delta=dd, good=gd, sub="best-fit slope",
                note="Slope of the best-fit straight line through the price, the average trend per day."),
        ui.stat("Max swing", m["swing"], 2, delta=dsw, good=gsw, sub="highest − lowest",
                note="Highest price − lowest price in the window."),
        ui.stat("Price change", m["change"], 1, suf="%", sign=True, delta=dc, good=gc, sub="start to end",
                note="Overall gain or loss from start to end."),
    ], key="sim-stats")

    with st.container(key="card-sim-chart"):
        ui.card_head("Simulated price", f"{s.horizon} days, random seed {s.seed}")
        view = thin(df)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=view["t"], y=view["price"], mode="lines", name="Simulated price",
                                 line=dict(color=PRICE, width=1.8),
                                 hovertemplate="Day %{x:.1f}<br>Price %{y:.2f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=view["t"], y=s.p0 + view["drift"], mode="lines", name="Trend (∫μ dt)",
                                 line=dict(color=BLUE, width=2, dash="dash"), hoverinfo="skip",
                                 visible=True if s.drift != 0 else "legendonly"))
        ui.style_fig(fig, f"Simulated price over time: {s.pattern}", "Price (USD)", "Time (days)", height=480)
        end_label(fig, float(df["t"].iloc[-1]), float(df["price"].iloc[-1]), f"{df['price'].iloc[-1]:,.2f}", PRICE)
        ui.chart(fig, "sim-main")
        if df["price"].min() <= 0:
            st.warning("The simulated price dropped below zero. Real prices cannot go negative. Try a smaller "
                       "amplitude or a less negative drift, or raise the starting price.")

    # plain-English explanation that reacts to the controls
    wave_txt = {"Sine wave": f"a smooth sine wave that swings ±{s.amp:g} around the trend and repeats "
                             f"{s.freq} times (one wave every {s.horizon / s.freq:.0f} days), starting from the middle",
                "Cosine wave": f"a cosine wave, the same ±{s.amp:g} cycle as a sine wave, but shifted a quarter-wave so "
                               f"it starts at a peak; it repeats {s.freq} times",
                "Random noise": f"pure random shocks: a random walk scaled by A = {s.amp:g} plus rare sudden jumps. "
                                "There is no repeating pattern, so it cannot be predicted",
                "Combined (realistic)": f"a main cycle (±{s.amp:g}, {s.freq} waves) plus a faster, smaller cycle, "
                                        "random-walk shocks and rare jumps, the closest to a real chart"}[s.pattern]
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
    c1, c2 = st.columns([1.2, 1], gap="medium")
    with c1:
        ui.insight(f"The line is built from {wave_txt}, plus {trend_txt}, plus random noise with σ = {s.noise:g}. "
                   f"The Volatility Index is <b>{m['vol']:.2f}%</b>, which is {calm} behaviour.",
                   label="What am I seeing?", extra=changed)
    with c2:
        with st.container(key="card-formula"):
            ui.card_head("The formula")
            st.latex(r"P(t) = P_0 + A\sin\!\left(\frac{2\pi f t}{T}\right) + \int_0^t \mu\,d\tau + \sigma\,\varepsilon(t)")

    ui.story(df, s.p0, s.pattern)

    ui.section("Take it apart", "Every part\non its own axis.", "The same four lines, each with its own scale, and the numbers behind them.")
    with st.expander("See the maths pieces separately (wave + drift + noise = price)"):
        parts = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                              subplot_titles=("Wave (sine / cosine cycles)", "Drift = ∫₀ᵗ μ dτ (integral of the trend rate)",
                                              "Noise (random shocks)", "Total simulated price"))
        view = thin(df, 1200)
        for i, (col, colr) in enumerate([("wave", BLUE), ("drift", "#7A7A7A"), ("noise", ORANGE), ("price", INK)], 1):
            parts.add_trace(go.Scatter(x=view["t"], y=view[col], mode="lines", line=dict(color=colr, width=2),
                                       name=col, showlegend=False), row=i, col=1)
        ui.style_fig(parts, "", "", "", height=640)
        parts.update_xaxes(title_text="Time (days)", row=4, col=1)
        parts.update_layout(margin=dict(t=30))
        ui.chart(parts, "sim-parts")
        st.caption("Adding the first three rows point by point gives the fourth row (plus the starting price P₀).")
        st.download_button("Download simulated data (CSV)", df.round(4).to_csv(index=False), "simulated_prices.csv",
                           "text/csv")

    ui.section("Your turn", "Now draw one\nby hand.", "Sketch 100 days of prices. Your line is measured with the same formulas as the simulator, "
               "so you can feel what a volatility of 5% looks like.")
    ui.sketch_pad()
    ui.closing(["You built a market.", "[now meet the real one]"], "Open real Bitcoin", "Real BTC Data", FACTS)
    s["prev_metrics"], s["prev_params"] = m, now


# ============================================================================ PAGE 2: COMPARE
def page_compare():
    sb = SIDE[page]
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
        st.markdown(f"<b style='color:{SKY}'>■ Stable coin</b>", unsafe_allow_html=True)
        st.slider("Amplitude (stable)", 0.0, 30.0, step=0.5, key="s_amp")
        st.slider("Noise (stable)", 0.0, 10.0, step=0.1, key="s_noise")
    with sb.container(border=True):
        st.markdown(f"<b style='color:{ORANGE}'>■ Volatile coin</b>", unsafe_allow_html=True)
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

    ui.live(calm=[round(float(v) - 100, 2) for v in thin(stable, 160)["price"]], wild=[round(float(v) - 100, 2) for v in thin(vol, 160)["price"]],
            calmVol=ms["vol"], wildVol=mv["vol"], vol=mv["vol"], curve=unit(vol["price"]))
    ui.hero("cmp", ["Same trend,", "[same dice]", "a different ride."], "A fair test: only two settings differ",
            "Both coins share one pattern, frequency, drift and random seed. Only the amplitude and the noise differ, and that "
            "alone changes how risky the ride feels.",
            [("See real Bitcoin", "Real BTC Data"), ("Back to the simulator", "Simulator")],
            badge=f"{ratio:.1f} times jumpier" if np.isfinite(ratio) else "Stable coin is flat", meta="Stable against volatile", total=3)
    ui.machine("cmp", "Each tower is 30 prices stacked in time. Click one to push it", "Lean = distance from the start price", PATTERN_TABS,
               active=s.c_pattern, on_pick=pick_c_pattern)

    ui.section("Side by side", "A calm coin\nnext to a wild one.",
               "Both charts share one y-axis by default, so the stable coin's small swings are not stretched to look dramatic.", meta=f"{s.c_horizon} days, seed {s.c_seed}")
    cols = st.columns(2, gap="medium")
    for col, name, color, df, mm, ck, wild in [(cols[0], "Stable coin", STABLE, stable, ms, "card-stable", False),
                                               (cols[1], "Volatile coin", VOLATILE, vol, mv, "card-volatile", True)]:
        with col:
            with st.container(key=ck):
                ui.card_head(name, f"A = {s.v_amp if wild else s.s_amp:g}, σ = {s.v_noise if wild else s.s_noise:g}")
                tone = "orange" if wild else "blue"
                ui.stats([ui.stat("Volatility Index", mm["vol"], 2, suf="%", tone=tone),
                          ui.stat("Drift / day", mm["drift"], 2, sign=True, tone=tone),
                          ui.stat("Max swing", mm["swing"], 1, tone=tone)], key=f"stats-{ck}")
                view = thin(df)
                fig = go.Figure(go.Scatter(x=view.t, y=view.price, mode="lines", line=dict(color=color, width=2.4),
                                           name=name, hovertemplate="Day %{x:.1f}<br>Price %{y:.2f}<extra></extra>"))
                ui.style_fig(fig, f"{name}: simulated price", "Price (USD)", "Time (days)", height=400)
                if s.same_y:
                    fig.update_yaxes(range=[lo - pad, hi + pad])
                end_label(fig, float(df.t.iloc[-1]), float(df.price.iloc[-1]), f"{df.price.iloc[-1]:,.2f}", color)
                ui.chart(fig, f"chart-{ck}")

    drift_gap = abs(mv["drift"] - ms["drift"])
    drift_note = ("about the same trend, set by the shared drift" if drift_gap < 0.1 else
                  f"trends differ by {drift_gap:.2f}/day: random shocks pushed the volatile coin off the shared trend")
    change_note = ("similar overall result, only the journey differs" if abs(mv["change"] - ms["change"]) < 10 else
                   "very different end results: big swings make the outcome less certain")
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
    with ui.band("summary"):
        ui.section("Summary", "Four measures,\ntwo coins.", "Bars are scaled to the larger value in each row.", dark=True)
        st.html('<div class="tscroll" data-rv="show"><table class="ctable"><thead><tr><th>Measure</th><th>Stable coin</th><th>Volatile coin</th>'
                f'<th>Difference</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>')
    ui.section("Together", "One chart,\nboth coins.", "The same two lines on one set of axes, for a direct check.")
    with st.expander("Overlay both coins on one chart"):
        ov = go.Figure()
        ov.add_trace(go.Scatter(x=thin(stable).t, y=thin(stable).price, name="Stable coin", line=dict(color=STABLE, width=2.4)))
        ov.add_trace(go.Scatter(x=thin(vol).t, y=thin(vol).price, name="Volatile coin", line=dict(color=VOLATILE, width=1.5)))
        ui.style_fig(ov, "Stable vs volatile: same trend, different risk", "Price (USD)", "Time (days)")
        ui.chart(ov, "cmp-overlay")
    ui.insight(f"Both coins share the same pattern, frequency, drift and random seed. The only difference is amplitude "
               f"({s.s_amp:g} vs {s.v_amp:g}) and noise ({s.s_noise:g} vs {s.v_noise:g}). That alone makes the volatile "
               f"coin about <b>{ratio:.0f}× jumpier</b>. Two coins can follow the same trend and still carry very "
               "different risk.")
    ui.closing(["Which one is Bitcoin?", "[check the record]"], "Open real Bitcoin", "Real BTC Data", FACTS)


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
    sb = SIDE[page]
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
            st.caption(f"{log['rows_loaded']:,} rows loaded, {log['missing_minutes']:,} missing minutes "
                       f"handled ({st.session_state.na_method.lower()}). Timestamp became Date, Close became Price. "
                       "Details in **Data Prep**.")

    mon, names = months()
    close = np.array([v[0] for v in mon])
    move = np.diff(close) / close[:-1] * 100
    top, best, worst = int(close.argmax()), int(move.argmax()) + 1, int(move.argmin()) + 1
    pulse = btc_pulse()
    ui.live(months=mon, **pulse)
    ui.hero("real", ["Real Bitcoin,", "[minute by minute]", "since 2012."], f"{FULL_ROWS:,} rows in the original file",
            "Price, high against low, volume, and calm against wild periods from the real <b>btcusd_1-min_data.csv</b> dataset. "
            "Change a filter in the sidebar and every chart redraws.",
            [("See how it was cleaned", "Data Prep"), ("Learn the maths", "Learn the Maths")],
            badge=f"Volatility {pulse['vol']:.2f}%", meta=f"{FULL_START} to {FULL_END}", total=5)
    ui.machine("real", "Drag to turn the city. Point at a month to read it", "Height = closing price, orange = wildest quarter of months",
               [(0, f"First month, {names[0]}", "start", ""), (best, f"Best month, {move[best - 1]:+.0f}%", "up", ""),
                (worst, f"Worst month, {move[worst - 1]:+.0f}%", "down", ""), (top, f"Highest close, {names[top]}", "peak", "")], kind="focus")

    if not isinstance(rng, (list, tuple)) or len(rng) != 2:
        st.info("Pick an end date to complete the date range.")
        return
    sub = data.loc[str(rng[0]):str(rng[1])]
    if interval == "1 minute" and len(sub) > 60_000:
        st.warning("1-minute view is limited to about 6 weeks for speed. Showing the first 60,000 minutes.")
        sub = sub.iloc[:60_000]
    df = resample(sub, interval)
    if len(df) < 5:
        st.warning("Not enough data in this range. Widen the date range or choose a smaller interval.")
        return
    window = min(window, max(3, len(df) // 2))  # a short range has fewer periods than the chosen window
    when = "%d %b %Y" if interval in ("1 day", "1 week", "1 month") else "%d %b %Y %H:%M"
    df["Rolling vol %"] = df["Return %"].rolling(window, min_periods=max(3, window // 3)).std()
    thr = df["Rolling vol %"].quantile(pct / 100)
    df["Volatile"] = df["Rolling vol %"] > thr
    n = len(df)
    LT = line_trace(n)

    ui.section("Key numbers", "This range\nat a glance.",
               f"<b>{n:,} {interval} periods</b> from {df.index.min():%d %b %Y} to {df.index.max():%d %b %Y}. "
               "Hover over any chart for exact values, drag to zoom, double-click to reset.", meta=f"{interval} periods")
    vol_sum = df["Volume"].sum()
    ui.stats([
        ui.stat("Average close", df["Price"].mean(), 0, pre="$", sub="mean of closes"),
        ui.stat("Volatility Index", df["Return %"].std(), 3, suf="%", tone="blue", sub=f"std of {interval} % changes"),
        ui.stat("Highest high", df["High"].max(), 0, pre="$", sub=f"{df['High'].idxmax():%d %b %Y}"),
        ui.stat("Lowest low", df["Low"].min(), 0, pre="$", sub=f"{df['Low'].idxmin():%d %b %Y}"),
        ui.stat("Total volume", vol_sum / 1000 if vol_sum >= 10000 else vol_sum, 1 if vol_sum >= 10000 else 0,
                suf="k BTC" if vol_sum >= 10000 else " BTC", sub=f"{vol_sum:,.0f} BTC traded"),
    ], key="real-stats")

    # ---- 1. price over time
    ui.section("Price", "Where the\nprice went.", "Switch to candlesticks in the sidebar to see the open, high, low and close of every period.")
    with st.container(key="card-real-price"):
        ui.card_head("Close price over time", f"{interval} {'candlesticks' if show_candles else 'line'}")
        if show_candles:
            fig = go.Figure(go.Candlestick(x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Price"],
                                           name="BTC/USD", increasing_line_color=UP, decreasing_line_color=DOWN,
                                           increasing_fillcolor=UP, decreasing_fillcolor=DOWN))
            fig.update_layout(xaxis_rangeslider_visible=False)
        else:
            fig = go.Figure()
            fig.add_trace(LT(x=df.index, y=df["Price"], mode="lines", name="Close price", line=dict(color=PRICE, width=2)))
        ui.style_fig(fig, f"Bitcoin close price over time ({interval})", "Close price (USD)")
        if not show_candles:
            end_label(fig, df.index[-1], float(df["Price"].iloc[-1]), fmt_usd(df["Price"].iloc[-1]), PRICE)
        span_days = (df.index.max() - df.index.min()).days
        quick = [(7, "1W", "day"), (1, "1M", "month"), (6, "6M", "month"), (1, "1Y", "year")]
        buttons = [dict(count=c, label=l, step=u, stepmode="backward") for c, l, u in quick
                   if (c * {"day": 1, "month": 30, "year": 365}[u]) < span_days]
        if buttons:
            fig.update_xaxes(rangeselector=dict(buttons=buttons + [dict(step="all", label="All")], x=0, y=1.05,
                                                yanchor="bottom", bgcolor=PAPER, activecolor="#D6E3FF",
                                                bordercolor=INK, borderwidth=1, font=dict(family=MONO, size=12, color=INK)))
            fig.update_layout(title_y=0.995, margin_t=92)
        ui.chart(fig, "real-price")
        first, last = df["Price"].iloc[0], df["Price"].iloc[-1]
        big = df["Return %"].abs().idxmax()
        fall = df["Price"] / df["Price"].cummax() - 1  # how far each close is below the highest close before it
        low_at, worst_fall = fall.idxmin(), float(fall.min())
        ui.insight(f"The price moved from {fmt_usd(first)} to {fmt_usd(last)} (<b>{(last / first - 1) * 100:+.1f}%</b>), "
                   f"ranging between {fmt_usd(df['Price'].min())} and {fmt_usd(df['Price'].max())}. The biggest single "
                   f"{interval} move was <b>{df.loc[big, 'Return %']:+.2f}%</b> on {big:{when}}."
                   + (f"<br><b>What it means:</b> the start and the end hide the ride in between. At the worst point, on {low_at:%d %b %Y}, "
                      f"the price was <b>{-worst_fall * 100:.1f}%</b> below its earlier peak. Someone who bought at that peak would need a "
                      f"{(1 / (1 + worst_fall) - 1) * 100:.1f}% rise just to break even." if worst_fall < 0 else ""))

    # ---- 2. high vs low
    ui.section("High and low", "The gap is\nthe volatility.", "The further the high is from the low, the harder the price was pulled inside that period.")
    with st.container(key="card-real-hl"):
        ui.card_head("High vs low", f"per {interval} period")
        hl = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3], vertical_spacing=0.07)
        hl.add_trace(LT(x=df.index, y=df["Low"], name="Low", line=dict(color=DOWN, width=1.8)), row=1, col=1)
        hl.add_trace(LT(x=df.index, y=df["High"], name="High", line=dict(color=UP, width=1.8), fill="tonexty",
                        fillcolor=BAND), row=1, col=1)
        hl.add_trace(go.Bar(x=df.index, y=df["Range %"], name="Range % (High − Low) / Close", marker_color=INK,
                            marker_line_width=0), row=2, col=1)
        ui.style_fig(hl, f"High and low price per {interval} period", "Price (USD)", height=540)
        hl.update_yaxes(title_text="Range %", row=2, col=1)
        hl.update_xaxes(title_text="", row=1, col=1)
        ui.chart(hl, "real-hl")
        wide = df["Range %"].idxmax()
        ui.insight(f"The shaded gap between High and Low is the volatility inside each period. On average the price "
                   f"stretched <b>{df['Range %'].mean():.2f}%</b> within each {interval} period; the widest stretch was "
                   f"<b>{df.loc[wide, 'Range %']:.2f}%</b> on {wide:{when}}. Wide gaps cluster in the jumpy "
                   "stretches of the price chart."
                   f"<br><b>What it means:</b> the closing price alone hides risk. In that widest period a trade could have gone through "
                   f"anywhere between {fmt_usd(df.loc[wide, 'Low'])} and {fmt_usd(df.loc[wide, 'High'])}, although the chart above shows "
                   "it as a single point.")

    # ---- 3. volume
    ui.section("Volume", "Do busy markets\nmove more?", "Each period's traded volume against the size of its price change.")
    ok = df[["Volume", "Return %"]].dropna()
    ok = ok[ok["Volume"] > 0]
    x, y = ok["Volume"], ok["Return %"].abs()
    r = float(np.corrcoef(x, y)[0, 1]) if len(ok) > 2 else float("nan")
    with st.container(key="card-real-vol"):
        ui.card_head("Trading volume vs size of price change", f"correlation r = {r:.2f}")
        vcol1, vcol2 = st.columns([3, 2], gap="medium")
        with vcol1:
            vf = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.55, 0.45], vertical_spacing=0.07)
            vf.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume (BTC)", marker_color=INK if n > 400 else None,
                                marker=None if n > 400 else striped(INK)),
                         row=1, col=1)
            vf.add_trace(go.Bar(x=df.index, y=df["Return %"].abs(), name="Size of price change |%|",
                                marker_color=VOLATILE if n > 400 else None, marker=None if n > 400 else striped(VOLATILE)), row=2, col=1)
            ui.style_fig(vf, "Volume above, size of price change below", "Volume (BTC)", height=480)
            vf.update_yaxes(title_text="|Change| %", row=2, col=1)
            vf.update_xaxes(title_text="", row=1, col=1)
            ui.chart(vf, "real-vol")
        with vcol2:
            SC = go.Scatter if len(ok) <= 4000 else go.Scattergl
            sc = go.Figure(SC(x=x, y=y, mode="markers", marker=dict(color=BLUE, size=7, opacity=0.55, symbol="square"),
                              name="periods", hovertemplate="Volume %{x:,.1f} BTC<br>|Change| %{y:.2f}%<extra></extra>"))
            if len(ok) > 2:
                k, b0 = np.polyfit(x, y, 1)
                xs = np.linspace(x.min(), x.max(), 50)
                sc.add_trace(go.Scatter(x=xs, y=k * xs + b0, mode="lines", line=dict(color=VOLATILE, width=3), name="trend line"))
            ui.style_fig(sc, "Volume vs price change", "|Change| %", "Volume (BTC)", height=480)
            sc.update_layout(hovermode="closest")
            ui.chart(sc, "real-scatter")
        strength = ("strong" if abs(r) >= 0.6 else "moderate" if abs(r) >= 0.3 else "weak")
        busy = x >= x.quantile(0.9)
        ui.insight(f"The correlation between volume and the size of the price change is <b>r = {r:.2f}</b> "
                   f"({strength} and {'positive' if r > 0 else 'negative'}). "
                   + ("Busy periods usually come with bigger price moves: heavy trading and volatility go together."
                      if r > 0.3 else "Volume alone is not a reliable signal of big moves in this range.")
                   + f"<br><b>What it means:</b> in the busiest tenth of periods the price moved <b>{y[busy].mean():.2f}%</b> on average, "
                     f"against {y[~busy].mean():.2f}% in the rest. This shows that the two happen together, not that one causes the other.")

    # ---- 4. stable vs volatile periods
    with ui.band("regimes"):
        ui.section("Calm and wild", "Calm stretches,\nwild stretches.", "The same price, split by how much it was moving at the time.", dark=True)
        with st.container(key="card-real-sv"):
            ui.card_head("Stable vs volatile periods", f"{window}-period rolling standard deviation, {pct}th percentile threshold")
            sv = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.07)
            calm = df["Price"].where(~df["Volatile"])
            wild = df["Price"].where(df["Volatile"])
            sv.add_trace(LT(x=df.index, y=calm, name="Stable period", line=dict(color=SKY, width=2.2),
                            connectgaps=False), row=1, col=1)
            sv.add_trace(LT(x=df.index, y=wild, name="Volatile period", line=dict(color=VOLATILE, width=2.6),
                            connectgaps=False), row=1, col=1)
            sv.add_trace(LT(x=df.index, y=df["Rolling vol %"], name=f"Rolling volatility ({window} periods)",
                            line=dict(color=PAPER, width=1.8)), row=2, col=1)
            sv.add_hline(y=thr, line=dict(color=VOLATILE, dash="dash", width=2), row=2, col=1,
                         annotation_text=f"threshold ({pct}th pct)", annotation_position="top right")
            n_seg = shade_segments(sv, df["Volatile"].fillna(False), df.index, VOLATILE, row=1)
            ui.style_fig(sv, "Stable (blue) vs volatile (orange, shaded) periods", "Close price (USD)", height=580, dark=True)
            sv.update_yaxes(title_text="Rolling vol %", row=2, col=1)
            sv.update_xaxes(title_text="", row=1, col=1)
            ui.chart(sv, "real-sv")
            share = df["Volatile"].mean() * 100
            peak = df["Rolling vol %"].idxmax()
            wild_sd, calm_sd = df.loc[df["Volatile"], "Return %"].std(), df.loc[~df["Volatile"], "Return %"].std()
            ui.insight(f"Using a {window}-period rolling standard deviation, <b>{share:.0f}%</b> of this range is marked "
                       f"volatile across <b>{n_seg} separate stretch{'' if n_seg == 1 else 'es'}</b> (above the {pct}th percentile, {thr:.3f}%). The "
                       f"most turbulent point was around <b>{peak:{when}}</b>. Calm stretches look almost flat, like "
                       "the stable coin in the simulator, while volatile stretches look like the high-amplitude, "
                       "high-noise coin."
                       + (f"<br><b>What it means:</b> risk is not constant. A typical {interval} change was <b>{wild_sd:.2f}%</b> in the volatile "
                          f"stretches and {calm_sd:.2f}% in the calm ones, so the same coin was <b>{wild_sd / calm_sd:.1f} times</b> riskier to hold "
                          "at some times than at others." if calm_sd > 0 and wild_sd > 0 else ""))

    with st.expander("See the data behind these charts"):
        st.dataframe(df.round(3), width="stretch", height=300)
        st.download_button("Download this view (CSV)", df.round(4).to_csv(), "btc_view.csv", "text/csv")
    ui.closing(["The numbers are real.", "[see how they were cleaned]"], "Open data prep", "Data Prep", FACTS)


# ============================================================================ PAGE 4: DATA PREP
COLUMNS = [("Timestamp", "The moment the minute starts, in Unix seconds", "The date on every time axis"),
           ("Open", "The first price traded", "Start of each candle"),
           ("High", "The highest price reached", "Top edge of the High and Low chart"),
           ("Low", "The lowest price reached", "Bottom edge of the High and Low chart"),
           ("Close", "The last price traded", "The main price line, returns and volatility"),
           ("Volume", "How much Bitcoin changed hands, in BTC", "The volume bars, compared with the price changes")]


def page_prep():
    sb = SIDE[page]
    sb.header("Data preparation")
    sb.radio("How should missing minutes be handled?",
             NA_METHODS, key="na_method",
             help="Your choice is used everywhere in the Real BTC Data section too.")
    sb.caption("Dropping is the honest default: no trades were recorded, so we do not invent prices. "
               "Filling would draw a flat or straight line across the gap and make that stretch look calmer than "
               "it really was.")

    raw = load_raw()
    clean_df, log = clean(st.session_state.na_method)
    hourly = raw.assign(t=pd.to_datetime(raw["Timestamp"], unit="s")).set_index("t")["Close"].resample("1h").last()
    hourly = hourly.reindex(pd.date_range("2025-03-14", periods=72, freq="1h"))
    ui.live(hours=[None if pd.isna(v) else round(float(v)) for v in hourly], method=st.session_state.na_method, **btc_pulse())
    ui.hero("prep", ["Clean the data", "[before you trust it]", "with a chart."], f"{FULL_ROWS:,} rows, {FULL_START} to {FULL_END}",
            "The original <b>btcusd_1-min_data.csv</b> is 357 MB, too big to deploy. We kept three months of raw rows "
            "(1 Feb to 30 Apr 2025) exactly as they are in the original and clean them here, step by step.",
            [("See the charts", "Real BTC Data"), ("Learn the maths", "Learn the Maths")],
            badge=f"{log['missing_minutes']:,} minutes missing", meta="Seven steps, run live", total=1)
    ui.machine("prep", "Drag the scanner along the belt", "Real hours, 14 to 16 March 2025",
               [(NA_METHODS[0], "Leave them out", "drop", "The honest default: no trades were recorded, so no prices are invented."),
                (NA_METHODS[1], "Repeat the last", "fill", "Copies the last known price across the gap. It draws a flat line that never happened."),
                (NA_METHODS[2], "Draw a line", "line", "Joins the two ends of the gap. It looks calmer than the market really was.")],
               active=st.session_state.na_method, on_pick=pick_method)

    ui.section("The pipeline", "Seven steps\nto clean data.", "Each card is one step, run live on the real data. Your choice above is used on the Real BTC Data page too.",
               meta=st.session_state.na_method)

    with st.container(key="card-step1"):
        ui.step_head(1, "Load the dataset", "read_csv")
        st.code('df = pd.read_csv("data/btc_1min_raw_2025_feb_apr.csv")\ndf.head()', language="python")
        st.dataframe(raw.head(), width="stretch")
        ui.stats([ui.stat("Rows", raw.shape[0], 0, tone="blue"), ui.stat("Columns", raw.shape[1], 0),
                  ui.stat("Memory", raw.memory_usage(deep=True).sum() / 1e6, 1, suf=" MB")], key="prep-s1")

    with st.container(key="card-step2"):
        ui.step_head(2, "Check the columns and their types", "shape, dtypes, describe")
        st.code("df.shape, df.dtypes, df.describe()", language="python")
        x1, x2 = st.columns([1, 2])
        x1.dataframe(raw.dtypes.astype(str).rename("dtype"), width="stretch")
        x2.dataframe(raw.describe().round(2), width="stretch")
        st.markdown("All six columns are numbers (`float64`). **Timestamp** is a large number, the seconds since "
                    "1 Jan 1970 (Unix time), so it is not yet a readable date.")
        st.markdown("**What each column means**")
        st.table(pd.DataFrame(COLUMNS, columns=["Column", "Meaning for one minute", "What this app uses it for"]).set_index("Column"))

    with st.container(key="card-step3"):
        ui.step_head(3, "Convert Timestamp into a proper date-time", "to_datetime")
        st.code('df["Timestamp"] = pd.to_datetime(df["Timestamp"], unit="s")', language="python")
        demo = raw[["Timestamp"]].head(3).copy()
        demo["Converted"] = pd.to_datetime(demo["Timestamp"], unit="s")
        st.dataframe(demo.rename(columns={"Timestamp": "Before (Unix seconds)", "Converted": "After (date-time)"}),
                     width="stretch", hide_index=True)

    with st.container(key="card-step4"):
        ui.step_head(4, "Handle missing data", "isna, reindex, dropna")
        st.code('df.isna().sum()\n'
                'full = pd.date_range(df.index.min(), df.index.max(), freq="1min")\n'
                'df = df.reindex(full)          # minutes with no record become NaN rows\n'
                'df = df.dropna()               # or .ffill() / .interpolate()', language="python")
        ui.stats([ui.stat("Blank cells in file", log["nan_cells"], 0),
                  ui.stat("Missing minutes found", log["missing_minutes"], 0, tone="orange"),
                  ui.stat("NaN rows after handling", log["nan_rows_after_handling"], 0),
                  ui.stat("Rows after cleaning", log["rows_final"], 0, tone="blue")], key="prep-s4")
        st.markdown(f"`isna()` finds **no blank cells**, but the data is not complete: when we build the full minute grid, "
                    f"**{log['missing_minutes']:,} minutes are missing**, a gap of about 19 hours on **15 March 2025 "
                    f"(00:00 to 19:21)**. Current choice: **{st.session_state.na_method}** (change it in the sidebar).")
        g = clean_df.loc["2025-03-14 12:00":"2025-03-16 06:00", "Price"]
        g = g.reindex(pd.date_range("2025-03-14 12:00", "2025-03-16 06:00", freq="1min"))  # show dropped minutes as a gap
        gf = go.Figure(go.Scatter(x=g.index, y=g, mode="lines", line=dict(color=PRICE, width=1.8), name="Price",
                                  connectgaps=False))
        gf.add_vrect(x0="2025-03-15 00:00", x1="2025-03-15 19:21", fillcolor=ORANGE, opacity=0.2, line_width=0,
                     annotation_text="missing minutes", annotation_position="top left")
        ui.style_fig(gf, "Zoom on the gap: 14–16 March 2025", "Price (USD)", height=340)
        ui.chart(gf, "prep-gap")

    with st.container(key="card-step5"):
        ui.step_head(5, "Other quality checks", "duplicates, High ≥ Low, volume")
        q = pd.DataFrame({"Check": ["Duplicate timestamps", "Rows where High < Low", "Minutes with zero volume",
                                    "Timestamps sorted in order"],
                          "Result": [str(log["duplicates"]), str(log["bad_high_low"]), f"{log['zero_volume']:,}", "Yes"],
                          "Action": ["None needed", "None needed",
                                     "Kept: a quiet minute with no trades is real information", "Sorted to be safe"]})
        st.dataframe(q, hide_index=True, width="stretch")

    with st.container(key="card-step6"):
        ui.step_head(6, "Rename columns into simpler names", "rename")
        st.markdown("**Close** is the last traded price of each minute, the value most often used as *the* Bitcoin price, so it is the "
                    "main column in every chart. We call it **Price**, and the converted Timestamp becomes **Date**.")
        st.code('df = df.rename(columns={"Close": "Price"})\ndf.index.name = "Date"', language="python")
        st.dataframe(clean_df.head(), width="stretch")

    with st.container(key="card-step7"):
        ui.step_head(7, "Subset for simplicity", "loc, resample")
        st.markdown("For clear charts we work with **one month at a time** by default (March 2025, which has both "
                    "calm days and sharp swings), and group the minutes into hours. You can pick any range and interval "
                    "in **Real BTC Data**.")
        st.code('march = df.loc["2025-03-01":"2025-03-31"]\n'
                'hourly = march.resample("1h").agg({"Open": "first", "High": "max", "Low": "min",\n'
                '                                    "Price": "last", "Volume": "sum"})', language="python")
        march = resample(clean_df.loc["2025-03-01":"2025-03-31"], "1 hour")
        ui.stats([ui.stat("Shape after subset", text=f"{march.shape[0]} by {march.shape[1]}", tone="blue"),
                  ui.stat("From", text=f"{march.index.min():%d %b %Y}"),
                  ui.stat("To", text=f"{march.index.max():%d %b %Y}")], key="prep-s7")
        st.download_button("Download the cleaned 1-minute data (CSV)", clean_df.to_csv(), "btc_clean_feb_apr_2025.csv",
                           "text/csv")
    ui.insight("Loaded the file, checked the types, converted Timestamp, found and handled the missing minutes, ran quality checks, "
               "renamed Close to Price, then cut it to one month.", label="Cleaning log")
    ui.closing(["Clean data in hand,", "[now read it]"], "Open the charts", "Real BTC Data", FACTS)


# ============================================================================ PAGE 5: MATHS
def page_maths():
    SIDE[page].header("Learn the maths")
    SIDE[page].markdown("Every slider in the app maps to exactly one symbol:\n\n"
                        "- **Amplitude** → A\n- **Frequency** → f\n- **Drift** → μ\n- **Noise** → σ\n"
                        "- **Time horizon** → T")
    ui.live(**btc_pulse())
    ui.hero("maths", ["Four ideas run", "[every chart here]", "and none is hard."], "Every slider is one symbol",
            "<b>Sine and cosine</b> make the cycles, the <b>integral</b> makes the trend, <b>random noise</b> makes the shocks, "
            "and the <b>standard deviation</b> measures how wild it all is.",
            [("Try the simulator", "Simulator"), ("Compare two coins", "Compare")],
            badge="P(t) = start + cycle + trend + shocks", meta="Learn the maths", total=6)
    ui.machine("maths", "Drag up for size, sideways for speed", "32 columns, one idea at a time",
               [("cycle", "Cycle", "cycle", "Sine and cosine are one wave. Cosine is a quarter of a turn ahead."),
                ("trend", "Trend", "trend", "Add up the rate in the front row, column by column, and you get the total behind it."),
                ("shocks", "Shocks", "shocks", "Each shock is random. Added up, they wander off with no pattern."),
                ("spread", "Spread", "spread", "Standard deviation is the width of the hill: narrow is calm, wide is wild.")], kind="mode")

    ui.section("The model", "One formula,\nfour parts.", "The start price, then a cycle, a trend and shocks added on top.")
    with st.container(key="card-model"):
        ui.card_head("The simulated price P(t)")
        st.latex(r"P(t) = \underbrace{P_0}_{\text{start}} + \underbrace{A\sin\!\left(\tfrac{2\pi f t}{T}\right)}_{\text{cycles}}"
                 r" + \underbrace{\int_0^t \mu\,d\tau}_{\text{trend}} + \underbrace{\sigma\,\varepsilon(t)}_{\text{shocks}}")

    ui.section("Cycles", "Sine and cosine\nmake the cycles.", "Move A and f, and watch both curves stretch and repeat.")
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
                                 line=dict(color=BLUE, width=2.6)))
        fig.add_trace(go.Scatter(x=t, y=A * np.cos(2 * np.pi * f * t / 100), name="A·cos(2πft/T)",
                                 line=dict(color=INK, width=2, dash="dash")))
        ui.style_fig(fig, "Sine vs cosine (T = 100 days)", "Swing", "Time (days)", height=340)
        with c2:
            ui.chart(fig, "m-sine")

    ui.section("Trend", "The integral\nmakes the trend.", "Pick a drift rate. The shaded area adds up to the trend line.")
    with st.container(key="card-m2"):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            shape = st.radio("Drift rate μ(t)", ["Constant", "Speeding up", "Reversing"], key="m_shape")
            st.markdown("The integral **adds up the area under the rate curve**. A constant rate gives a straight line "
                        "(∫μ dτ = μt); a rate that changes gives a curved trend. The app computes it as a running total "
                        "(trapezoid rule), the numerical version of the integral.")
        t = np.linspace(0, 100, 401)
        mu = {"Constant": np.full_like(t, 0.3), "Speeding up": 0.006 * t, "Reversing": 0.6 - 0.012 * t}[shape]
        area = np.concatenate([[0], np.cumsum((mu[1:] + mu[:-1]) / 2 * np.diff(t))])
        fi = make_subplots(rows=1, cols=2, subplot_titles=("Rate μ(t), with its area shaded", "Accumulated trend ∫₀ᵗ μ dτ"))
        fi.add_trace(go.Scatter(x=t, y=mu, fill="tozeroy", fillcolor=BAND, line=dict(color=INK, width=2), name="μ(t)"),
                     row=1, col=1)
        fi.add_trace(go.Scatter(x=t, y=area, line=dict(color=BLUE, width=3), name="∫μ dτ"), row=1, col=2)
        ui.style_fig(fi, "", "", "Time (days)", height=340)
        fi.update_layout(showlegend=False, margin=dict(t=34))
        with c2:
            ui.chart(fi, "m-integral")

    ui.section("Shocks", "Random noise\nmakes the shocks.", "Raise σ and the bell gets wider: large jumps become more common.")
    with st.container(key="card-m3"):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            sig = st.slider("σ (noise)", 0.5, 10.0, 3.0, key="m_sig")
            st.markdown("Each shock is σ·ε with ε drawn from a **normal (bell-curve) distribution** with mean 0. About "
                        f"68% of shocks fall within ±σ (±{sig:g}) and 95% within ±2σ (±{2 * sig:g}). Shocks have no "
                        "pattern, so unlike a sine wave they cannot be predicted.")
        e = np.random.default_rng(1).standard_normal(5000) * sig
        counts, edges = np.histogram(e, bins=np.linspace(-32, 32, 65))
        hf = go.Figure(go.Bar(x=(edges[:-1] + edges[1:]) / 2, y=counts, marker=striped(VOLATILE),
                              opacity=1, name="shocks", hovertemplate="Shock %{x:.1f}<br>Count %{y}<extra></extra>"))
        for k, dash in [(1, "dash"), (2, "dot")]:
            for sgn in (-1, 1):
                hf.add_vline(x=sgn * k * sig, line=dict(color=INK, dash=dash, width=1.6))
        ui.style_fig(hf, "5,000 random shocks σ·ε", "Count", "Shock size", height=340)
        hf.update_layout(bargap=0.08)
        with c2:
            ui.chart(hf, "m-noise")

    ui.section("Volatility", "One number\nfor all of it.", "The Volatility Index on every page is this formula.")
    with st.container(key="card-m4"):
        st.latex(r"\begin{gathered} r_i = \frac{P_i - P_{i-1}}{P_{i-1}}\times 100\% \\[10pt] "
                 r"\text{Volatility Index} = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(r_i-\bar r)^2} \end{gathered}")
        st.markdown("The **Volatility Index** is the standard deviation of the percentage changes. A stablecoin's changes "
                    "are all close to 0, so its index is near 0%; Bitcoin's changes are large in both directions, so its "
                    "index is much higher. **Average drift** is the slope of the best-fit straight line through the "
                    "price (least squares), the average trend per day.")

    ui.section("Glossary", "Good words\nto know.", "Open a question to read the answer.")
    ui.questions([("What is amplitude (A)?", "The height of the swings above and below the trend."),
                  ("What is frequency (f)?", "The number of complete waves in the window."),
                  ("What is drift (μ)?", "The long-term trend rate per day."),
                  ("What does an integral do?", "It adds up a rate over time. On a chart, that is the area under the curve."),
                  ("What is noise (σ)?", "The strength of the random shocks."),
                  ("What is volatility?", "How much, and how often, the price changes."),
                  ("What is a stablecoin?", "A coin designed to stay at $1, such as USDT or USDC."),
                  ("What does OHLCV stand for?", "Open, High, Low, Close and Volume: the price columns of the dataset.")])
    ui.closing(["That is all the maths.", "[now use it]"], "Open the simulator", "Simulator", FACTS)


# ============================================================================ ROUTER
ROUTES = dict(zip(PAGES, [page_simulator, page_compare, page_real, page_prep, page_maths]))
MAIN = {p: st.container(key=f"pg-{s}") for p, s in SLUGS.items()}
with MAIN[page]:
    ROUTES[page]()
    ui.footer(PAGES)

st.sidebar.divider()
st.sidebar.toggle("Motion", key="motion_on",
                  help="Turn this off to stop the moving header, the page transitions and the running machines.")
st.sidebar.caption("Mathematics for AI-I, FA-2. Built with Python, pandas, NumPy, Plotly and Streamlit. "
                   "Simulations are for learning only and are not financial advice. "
                   f"[Source code on GitHub]({ui.REPO})")
