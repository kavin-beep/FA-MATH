"""Wavelet design system for the Crypto Volatility Visualizer.

Python helpers that draw the animated interface: global theme, top bar, heroes, section heads, stat cards
that count up, insight panels, and the animated Plotly renderer (charts rise into place when scrolled into
view and morph smoothly when a slider changes).
"""
import html as _html
import math
import re

import streamlit as st
from plotly.offline import get_plotlyjs_version

from ui_cinema import CINEMA
from ui_css import CSS
from ui_js import CHART_JS, HTML_JS, MOTION_JS, STATS_JS

PLOTLY_JS_VERSION = get_plotlyjs_version()

FOREST, FOREST2, LIME, LIME2 = "#1B2E24", "#24392D", "#D4F59A", "#C3EE6F"
SAGE, SLATE, CHAR, LAV, CORAL = "#5F7A57", "#B8C2CF", "#2B2B2B", "#B9A2E8", "#FF6B4A"
PAPER, INK, MUTED, GOLD = "#F4F3EC", "#14241B", "#5E6B62", "#E0A93B"

GLYPH = ('<svg viewBox="0 0 24 24"><path d="M2 12c2.5-7 5-7 7.5 0s5 7 7.5 0 3.5-5 5-3" fill="none" '
         'stroke="#1B2E24" stroke-width="2.4" stroke-linecap="round"/></svg>')


def esc(x):
    return _html.escape(str(x), quote=True)


# ============================================================================ components
def _components():
    v2 = st.components.v2
    return {
        "motion": v2.component("wv_motion", js=MOTION_JS, isolate_styles=False),
        "chart": v2.component("wv_chart", js=CHART_JS, isolate_styles=False),
        "stats": v2.component("wv_stats", js=STATS_JS, isolate_styles=False),
        "html": v2.component("wv_html", js=HTML_JS, isolate_styles=False),
    }


_COMP = {}


def init(page, motion=True, pages=()):
    """Inject the stylesheet and start the motion engine (scroll reveals, parallax, cursor, page curtain)."""
    css = CSS + CINEMA
    assert "<" not in css, "a < inside the stylesheet makes the HTML sanitizer drop it"
    st.html(f"<style>{css}</style>")
    _COMP.update(_components())
    _COMP.pop("_broken", None)
    with st.container(key="wvmotion"):
        _mount("motion", lambda: None, key="wv-motion", data={"page": page, "motion": bool(motion), "pages": list(pages)})


def _c(name):
    return _COMP[name]


def _mount(name, fallback, **kw):
    """Mount a motion component; if this Streamlit build cannot (e.g. the test harness), draw a plain version."""
    if not _COMP.get("_broken"):
        try:
            return _c(name)(**kw)
        except TypeError:
            _COMP["_broken"] = True
    return fallback()


def _trigger(key, name):
    v = st.session_state.get(key)
    if v is None:
        return None
    try:
        return v[name]
    except (KeyError, TypeError, IndexError):
        return getattr(v, name, None)


def _go_page(key):
    target = _trigger(key, "nav")
    if target:
        st.session_state.page = target


# ============================================================================ text helpers
def words(text, start=0):
    """Split text into masked words that rise one after another. Returns (html, next_index)."""
    out = []
    for i, w in enumerate(str(text).split()):
        out.append(f'<span class="w"><span class="wi" style="--i:{start + i}">{esc(w)}</span></span>')
    return " ".join(out), start + len(out)


def scrub(html_text):
    """Wrap each word of a sentence (tags kept intact) so it inks in as the section scrolls up the screen."""
    pieces = re.split(r"(<[^>]+>)", str(html_text))
    n = max(1, len(re.findall(r"\S+", re.sub(r"<[^>]+>", " ", str(html_text)))))
    out, k = [], 0
    for piece in pieces:
        if piece.startswith("<"):
            out.append(piece)
            continue
        def wrap(m):
            nonlocal k
            k += 1
            return f'<span class="sw" style="--k:{0.85 * (k - 1) / n:.3f}">{m.group(0)}</span>'
        out.append(re.sub(r"\S+", wrap, piece))
    return "".join(out)


def headline(parts):
    """parts: list of (text, kind). kind: None, 'hl' (highlight sweep), 'serif' (italic serif), 'br', or 'rot' (list)."""
    out, i, hl_n = [], 0, 0
    for text, kind in parts:
        if kind == "br":
            out.append("<br>")
            continue
        if kind == "rot":
            items = list(text) + [text[0]]
            track = "".join(f"<span>{esc(t)}</span>" for t in items)
            out.append(f'<span class="rot"><span class="rot-track">{track}</span></span>')
            continue
        h, i = words(text, i)
        if kind == "hl":
            out.append(f'<span class="hl" style="--hd:{0.85 + 0.25 * hl_n:.2f}s">{h}</span>')
            hl_n += 1
        elif kind == "serif":
            out.append(f'<span class="serif">{h}</span>')
        else:
            out.append(h)
    return " ".join(out)


# ============================================================================ top bar
def logo_html():
    return (f'<button type="button" class="wv-logo" data-nav="Simulator" aria-label="wavelet lab, go to the Simulator">'
            f'<span class="glyph" aria-hidden="true">{GLYPH}</span><span class="word">wavelet</span><sup>LAB</sup></button>')


def topbar(pages, on_cta, on_nav):
    with st.container(key="topbar"):
        c1, c2, c3 = st.columns([1.3, 5.4, 1.2], vertical_alignment="center", gap="small")
        with c1:
            html_block(logo_html(), key="wv-logo")
        with c2:
            with st.container(key="nav"):
                st.segmented_control("Section", pages, key="page", label_visibility="collapsed", on_change=on_nav)
        with c3:
            with st.container(key="cta"):
                st.button("Explore BTC data  ↗", on_click=on_cta, width="stretch",
                          help="Open the real Bitcoin price history (2012 to 2025)")


def sidebar_brand(tag):
    st.sidebar.html(f'<div class="sb-brand">{logo_html().replace("data-nav", "data-x").replace("<button", "<span").replace("</button>", "</span>")}'
                    f'<div class="sb-tag">Control room<br>{esc(tag)}</div></div>')


# ============================================================================ generic HTML block with buttons
def html_block(body, key, active=None, on_pick=None):
    """Raw HTML in the page. [data-nav] elements switch section; [data-pick] elements call on_pick."""
    _mount("html", lambda: st.html(body), key=key, data={"html": body, "active": active},
           on_nav_change=lambda k=key: _go_page(k),
           on_pick_change=(lambda k=key: on_pick(_trigger(k, "pick"))) if on_pick else (lambda: None))


# ============================================================================ hero
def _wave_path(w=1200, h=190, mid=100, amp=42, noisy=False):
    pts = []
    for x in range(0, w + 1, 6):
        y = mid - amp * math.sin(2 * math.pi * x / 300)
        if noisy:
            y = mid + 10 - 0.55 * amp * math.sin(2 * math.pi * x / 600 * 2 + 1) \
                - 11 * math.sin(2 * math.pi * x / (600 / 7) + 1.3) - 7 * math.sin(2 * math.pi * x / (600 / 13) + .4) \
                - 4 * math.sin(2 * math.pi * x / (600 / 31))
        pts.append(f"{x},{y:.1f}")
    line = "M" + " L".join(pts)
    return line, line + f" L{w},{h} L0,{h} Z"


_LINE, _AREA = _wave_path()
_NOISY, _ = _wave_path(noisy=True)


def hero(slug, kicker, parts, sub, ctas, chips, mini, card_title="BTC / SIM · MODEL"):
    """Big lime hero with word-by-word headline, highlight sweeps, a flowing chart mockup and floating chips.

    ctas: [(label, target_page, 'light'|'dark')]; chips: list of HTML snippets placed around the mockup;
    mini: [(label, value)] shown under the mockup chart."""
    btns = "".join(
        f'<button type="button" class="btn {tone} wv-magnet" data-nav="{esc(target)}" data-cursor="Open">'
        f'<span class="roll"><span data-t="{esc(label)}">{esc(label)}</span></span>'
        f'<span class="ar" aria-hidden="true">&#8599;</span></button>' for label, target, tone in ctas)
    mini_html = "".join(f"<div><small>{esc(a)}</small><b>{esc(b)}</b></div>" for a, b in mini)
    spots = [("top:-4px;right:-8px", "-0.10", "0s", "-2deg", ".9s"), ("top:56%;right:-30px", "-0.22", "1.2s", "2deg", "1.15s"),
             ("bottom:-6px;left:-6px", "-0.16", ".6s", "1.5deg", "1.35s"), ("top:34%;left:-30px", "-0.28", "2s", "-1deg", "1.5s")]
    floats = "".join(
        f'<div class="fl" style="{pos}" data-parallax="{par}" data-depth="{1.4 + 0.5 * k:.1f}" aria-hidden="true"><div class="hv-pop" style="--d:{d}"><div class="fl-in" '
        f'style="--b:{b};--r:{r}">{chip}</div></div></div>'
        for k, (chip, (pos, par, b, r, d)) in enumerate(zip(chips, spots)))
    grid_lines = "".join(f'<line x1="0" x2="1200" y1="{y}" y2="{y}"/>' for y in (40, 80, 120, 160))
    body = f"""
<section class="wv-hero wv-noreveal" id="hero-{esc(slug)}" aria-label="{esc(kicker)}">
  <canvas class="hero-canvas" aria-hidden="true"></canvas>
  <div class="hero-shape" aria-hidden="true" style="width:420px;height:420px;right:-120px;top:-160px;background:radial-gradient(circle,#fff8,transparent 70%)" data-parallax="0.18"></div>
  <div class="grid">
    <div>
      <span class="kicker"><b></b>{esc(kicker)}</span>
      <h1 class="wv-h1">{headline(parts)}</h1>
      <p class="sub fade-up" style="--d:1.1s">{sub}</p>
      <div class="ctas fade-up" style="--d:1.3s">{btns}</div>
      <div class="scroll-cue fade-up" style="--d:1.6s" aria-hidden="true"><span class="mouse"></span>Scroll to explore</div>
    </div>
    <div class="hv">
      <div class="hv-pop" style="--d:.45s" data-parallax="-0.06" data-depth="0.7" aria-hidden="true">
        <div class="hv-card">
          <div class="hv-top"><span class="dots"><i></i><i></i><i></i></span><span>{esc(card_title)}</span><span class="live">MODEL</span></div>
          <div class="hv-chart">
            <svg viewBox="0 0 600 190" preserveAspectRatio="none"><g class="grid">{grid_lines}</g>
              <g class="flow"><path class="area" d="{_AREA}"/><path class="ln" d="{_LINE}"/></g>
              <g class="flow f2"><path class="ln2" d="{_NOISY}"/></g></svg>
            <div class="scan"></div>
          </div>
          <div class="hv-row">{mini_html}</div>
        </div>
      </div>
      {floats}
    </div>
  </div>
  {marquee()}
</section>"""
    html_block(body, key=f"hero-{slug}")


def marquee():
    items = ["Sine waves", "<i>cosine</i>", "∫ μ dt", "Random noise σ·ε", "<i>volatility</i>", "BTC / USD", "Stable vs volatile",
             "<i>drift</i>", "7,163,677 rows"]
    row = "".join(f"<span>{it}<em>✺</em></span>" for it in items)
    return (f'<div class="wv-marquee" aria-hidden="true"><div class="mq">{row}{row}</div>'
            f'<div class="mq rev">{row}{row}</div></div>')


# ============================================================================ sections, cards, insights
def section(num, chip, parts, sub="", dark=False):
    """Section heading: outlined number, label chip, uppercase title that rises word by word."""
    st.html(_section_html(num, chip, parts, sub, dark))


def _section_html(num, chip, parts, sub="", dark=False):
    p = f'<p class="fade-up" style="--d:.55s">{scrub(sub)}</p>' if sub else ""
    return (f'<div class="sec wv-reveal{" dark" if dark else ""}" data-progress data-label="{esc(chip)}">'
            f'<span class="num" aria-hidden="true">{esc(num)}</span>'
            f'<span class="chip fade-up" style="--d:.1s">{esc(chip)}</span><h2>{headline(parts)}</h2>{p}</div>')


def card_head(tag, title, meta="", lime=False):
    st.html(f'<div class="card-head"><span class="tag{" lime" if lime else ""}">{esc(tag)}</span>'
            f'<h3>{esc(title)}</h3><span class="meta">{meta}</span></div>')


def insight(text, label="Insight", light=False, extra=""):
    ex = f'<span class="chg">{extra}</span>' if extra else ""
    st.html(f'<div class="insight{" light" if light else ""}"><span class="ic" aria-hidden="true">✦</span><div><span class="lab">{esc(label)}</span>'
            f'<p>{text}{ex}</p></div></div>')


def step_head(n, title, small):
    st.html(f'<div class="step-head"><span class="sn">{n:02d}</span><div><small>{esc(small)}</small><h3>{esc(title)}</h3></div></div>')


# ============================================================================ pinned scroll story
def _svg_path(xs, ys, x0, x1, y0, y1, w=1000, h=420, pad=26):
    span_x, span_y = (x1 - x0) or 1, (y1 - y0) or 1
    pts = [f"{(x - x0) / span_x * w:.1f},{pad + (1 - (y - y0) / span_y) * (h - 2 * pad):.1f}" for x, y in zip(xs, ys)]
    return "M" + " L".join(pts)


def story(df, p0, pattern):
    """A pinned, scroll-driven explainer: as the reader scrolls, the four parts of P(t) draw themselves one by one
    on a shared scale, then fuse into the final price line. Built from the simulation currently on screen."""
    step = max(1, len(df) // 320)
    v = df.iloc[::step]
    t = v["t"].to_numpy()
    lines = {"l1": p0 + v["wave"].to_numpy(), "l2": p0 + v["drift"].to_numpy(),
             "l3": p0 + v["noise"].to_numpy(), "l4": v["price"].to_numpy()}
    lo = min(float(a.min()) for a in lines.values())
    hi = max(float(a.max()) for a in lines.values())
    padv = (hi - lo) * 0.06 or 1.0
    lo, hi = lo - padv, hi + padv
    paths = "".join(f'<path class="{k}" pathLength="1" d="{_svg_path(t, y, t[0], t[-1], lo, hi)}"/>' for k, y in lines.items())
    grid = "".join(f'<line x1="0" x2="1000" y1="{y}" y2="{y}"/>' for y in (26, 125, 210, 295, 394))
    no_wave = pattern == "Random noise"
    steps = [
        ("01", "Cycles", "A·sin(2πft/T)", "No regular cycle in this pattern, so this line stays flat." if no_wave
         else "The wave rises and falls on a fixed rhythm. Amplitude sets its height, frequency how often it repeats."),
        ("02", "Trend", "∫ μ dt", "Adding up the drift rate hour after hour gives a slow, steady slope."),
        ("03", "Shocks", "σ·ε(t)", "Random kicks with no pattern. This is the part nobody can forecast."),
        ("04", "Price", "P(t)", f"Stack all three on the starting price {p0:,.0f} and you get the line in the chart below."),
    ]
    steps_html = "".join(
        f'<div class="story-step s{i}"><span class="n">{n}</span><div><b>{esc(name)}<span class="f">{esc(f)}</span></b>'
        f'<p>{esc(txt)}</p></div></div>' for i, (n, name, f, txt) in enumerate(steps))
    legend = (f'<div class="story-legend" aria-hidden="true"><span class="k0"><i style="background:{LIME}"></i>Cycles</span>'
              f'<span class="k1"><i style="background:{LAV}"></i>Trend</span><span class="k2"><i style="background:{CORAL}"></i>Shocks</span>'
              f'<span class="k3"><i style="background:#fff"></i>Price</span></div>')
    body = f"""
<section class="story wv-noreveal" data-progress="pin" data-step="0" aria-label="How the price line is built, in four steps">
  <div class="story-stage">
    <div class="glow" aria-hidden="true"></div>
    <div class="story-steps"><span class="chip">Scroll to build it</span><h2>One line,<br>four ingredients</h2>{steps_html}</div>
    <div class="story-plot"><svg viewBox="0 0 1000 420" preserveAspectRatio="none" role="img"
      aria-label="The cycle, trend and shock parts of the current simulation drawn on one scale, then added into the price">
      <g class="gl">{grid}</g>{paths}</svg>{legend}</div>
    <div class="story-cue" aria-hidden="true">Keep scrolling<b></b></div>
  </div>
</section>"""
    html_block(body, key="sim-story")


# ============================================================================ stat cards
def stat(label, value=None, dec=0, pre="", suf="", sign=False, text=None, delta=None, good=None, sub="", tone="white", note=""):
    d = {"label": label, "dec": dec, "pre": pre, "suf": suf, "sign": sign, "delta": delta, "good": good, "sub": sub,
         "tone": tone, "note": note}
    if text is not None:
        d["text"] = str(text)
    else:
        d["value"] = float(value)
    return d


def stats(items, key, cols=None):
    """Row of stat cards whose numbers count up when they scroll into view and tween when they change."""
    def plain():
        for col, it in zip(st.columns(len(items)), items):
            col.metric(it["label"], it.get("text") or f"{it['pre']}{it['value']:,.{it['dec']}f}{it['suf']}", it["delta"])
    _mount("stats", plain, key=key, data={"items": items, "cols": cols or len(items)})


# ============================================================================ charts
def style_fig(fig, title, ytitle, xtitle="Date", height=430, dark=False):
    ink = PAPER if dark else INK
    sub = "rgba(244,243,236,.62)" if dark else MUTED
    grid = "rgba(244,243,236,.09)" if dark else "rgba(27,46,36,.07)"
    fig.update_layout(
        template="none", height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        title=dict(text=title, x=0.005, y=0.985, yanchor="top", font=dict(family="Figtree, sans-serif", size=14, color=sub)),
        font=dict(family="Figtree, sans-serif", size=12.5, color=ink),
        margin=dict(l=8, r=8, t=54, b=8), hovermode="x unified",
        hoverlabel=dict(bgcolor=FOREST, bordercolor=LIME, font=dict(family="Figtree, sans-serif", color=PAPER, size=13)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, bgcolor="rgba(0,0,0,0)",
                    font=dict(size=12, color=ink)),
        modebar=dict(bgcolor="rgba(0,0,0,0)", color=sub, activecolor=LIME if dark else FOREST),
    )
    fig.update_xaxes(title_text=xtitle, gridcolor=grid, zeroline=False, showline=False, ticks="", automargin=True,
                     tickfont=dict(color=sub), title_font=dict(size=12, color=sub), showspikes=True, spikecolor=sub,
                     spikethickness=1, spikedash="dot", spikemode="across")
    fig.update_yaxes(title_text=ytitle, gridcolor=grid, zeroline=False, showline=False, ticks="", automargin=True,
                     tickfont=dict(color=sub), title_font=dict(size=12, color=sub))
    for a in fig.layout.annotations or []:
        a.font = dict(family="Figtree, sans-serif", size=12.5, color=sub)
    return fig


def chart(fig, key, height=None, wipe=True, title=None):
    """Draw a Plotly figure with motion: rises in on first view, morphs on updates."""
    h = int(height or fig.layout.height or 430)
    if title is None:
        title = re.sub(r"<[^>]+>", " ", (fig.layout.title.text or "Chart") if fig.layout.title else "Chart")
    _mount("chart", lambda: st.plotly_chart(fig, width="stretch", key=key), key=key,
           data={"fig": fig.to_json(), "h": h, "ver": PLOTLY_JS_VERSION, "wipe": bool(wipe), "title": title})


# ============================================================================ pattern band + footer
PATTERN_INFO = [
    ("Sine wave", "Sine", "Smooth cycles", "Regular ups and downs that start from the middle of the swing.", "c-white",
     "M0,43 C25,8 50,8 75,43 S125,78 150,43 S200,8 225,43 S275,78 300,43"),
    ("Cosine wave", "Cosine", "Quarter-wave shift", "The same wave moved a quarter-cycle, so it starts at a peak.", "c-slate",
     "M0,12 C30,12 45,74 75,74 S120,12 150,12 S195,74 225,74 S270,12 300,12"),
    ("Random noise", "Noise", "Pure shocks", "A random walk with rare jumps: no pattern, so it cannot be predicted.", "c-sage",
     "M0,46 L14,38 L24,52 L38,30 L50,44 L62,40 L72,60 L86,50 L98,22 L110,34 L124,28 L136,48 L150,42 L164,64 L176,58 "
     "L190,36 L204,40 L216,18 L230,30 L244,26 L258,46 L272,40 L286,52 L300,34"),
    ("Combined (realistic)", "Combined", "Real-market mix", "Cycles + drift + shocks together: the closest to a real chart.",
     "c-char", "M0,62 C15,40 25,56 38,44 S60,30 75,48 S95,58 112,36 S140,26 152,34 S172,20 190,30 S212,12 228,24 "
               "S250,8 266,18 S288,6 300,10"),
]


def pattern_band(active, on_pick):
    cards = []
    for i, (name, lbl, title, desc, cls, path) in enumerate(PATTERN_INFO):
        cards.append(
            f'<button type="button" class="pcard {cls} wv-tilt" data-pick="{esc(name)}" style="--i:{i}" data-cursor="Load"'
            f' aria-pressed="{"true" if name == active else "false"}" aria-label="Load the {esc(name)} pattern">'
            f'<span class="lbl">{esc(lbl)}</span><h4>{esc(title)}</h4><p>{esc(desc)}</p>'
            f'<svg viewBox="0 0 300 86" preserveAspectRatio="none" aria-hidden="true"><path class="base" d="M0,43 L300,43"/><path d="{path}"/></svg>'
            f'<span class="state">Active pattern</span><span class="go wv-magnet" aria-hidden="true">&#8599;</span></button>')
    body = (f'<div class="band wv-reveal"><div class="glow"></div>'
            + _section_html("01", "Pick a pattern", [("Four ways to", None), ("move a market", "hl")],
                            "Tap a card to load its pattern into the simulator. The sidebar sliders then shape it.", dark=True)
            + f'<div class="pcards">{"".join(cards)}</div></div>')
    html_block(body, key="pattern-band", active=active, on_pick=on_pick)


def footer(pages):
    links = "".join(f'<button type="button" data-nav="{esc(p)}">{esc(p)}</button>' for p in pages)
    letters = "".join(f'<span class="w"><span class="wi" style="--i:{i}">{c}</span></span>' for i, c in enumerate("wavelet"))
    top = '<button type="button" class="top wv-magnet" data-top data-cursor="Top" aria-label="Back to top">&#8593;</button>'
    body = f"""
<footer class="wv-footer wv-reveal">
  {top}
  <div class="cols">
    <div><h5>Crypto Volatility Visualizer</h5><p class="note">Simulating market swings with sine, cosine, integrals and random
      noise, then checking them against real Bitcoin data. Mathematics for AI-I · FA-2.</p></div>
    <nav class="links" aria-label="Sections"><h5>Sections</h5>{links}</nav>
    <div><h5>Built with</h5><p class="note">Python · pandas · NumPy · Plotly · Streamlit</p></div>
  </div>
  <div class="big" aria-hidden="true">{letters}</div>
  <div class="legal"><span>Simulations are for learning only, not financial advice.</span><span>Data: Bitcoin 1-minute OHLCV, 2012 to 2025</span></div>
</footer>"""
    html_block(body, key="wv-footer")
