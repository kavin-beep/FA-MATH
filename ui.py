"""Design system for the Crypto Volatility Visualizer: "the price machine".

Black, white and electric blue on a visible grid, with orange kept for one meaning: volatile. Each page opens with a
machine built from the numbers on that page, and the header grid and the logo bend with the current volatility.

web/style.css    the look                          web/machines.js  the five interactive 3D machines
web/engine.js    header, page changes, reveals     web/iso.js       the small WebGL renderer they are drawn with
web/chart.js     Plotly charts that draw in        web/stats.js     numbers that count up
"""
import html as _html
import re
from functools import lru_cache
from pathlib import Path

import streamlit as st
from plotly.offline import get_plotlyjs_version

PLOTLY_JS_VERSION = get_plotlyjs_version()
WEB = Path(__file__).parent / "web"
REPO = "https://github.com/kavin-beep/FA-MATH"

INK, PAPER, BLUE, ORANGE, RUST, GREY = "#1A1A1A", "#FFFFFF", "#0055FF", "#FF4D00", "#C93A00", "#BDBDBD"
SKY = "#6F9BFF"  # blue for lines and text on black
FONT, MONO = "Host Grotesk, sans-serif", "JetBrains Mono, monospace"


def esc(x):
    return _html.escape(str(x), quote=True)


@lru_cache(maxsize=16)
def _load(names, stamp):
    return "\n".join((WEB / n).read_text(encoding="utf-8") for n in names)


def _read(*names):
    """Contents of files in web/, read again only when one of them has changed."""
    return _load(names, tuple((WEB / n).stat().st_mtime_ns for n in names))


# ============================================================================ components
def _components():
    v2 = st.components.v2.component
    return {"motion": v2("wv_motion", js=_read("iso.js", "machines.js", "engine.js"), isolate_styles=False),
            "chart": v2("wv_chart", js=_read("chart.js"), isolate_styles=False),
            "stats": v2("wv_stats", js=_read("stats.js"), isolate_styles=False),
            "html": v2("wv_block", js=_read("block.js"), isolate_styles=False),
            "link": v2("wv_link", js=_read("link.js"), isolate_styles=False)}


_COMP = {}  # shared by every visitor: only ever replaced whole, never emptied, because another page may be reading it


def init(page, slug, motion=True):
    """Inject the stylesheet and start the engine."""
    css = _read("style.css")
    assert "<" not in css, "a < inside the stylesheet makes the HTML sanitizer drop it"
    st.html(f"<style>{css}</style>")
    global _COMP
    _COMP = _components()
    with st.container(key="wvmotion"):
        _mount("motion", lambda: None, key="wv-motion", data={"page": page, "slug": slug, "motion": bool(motion)})


def _mount(name, fallback, **kw):
    """Mount a component; if this Streamlit build cannot (e.g. the test harness), draw a plain version."""
    if not _COMP.get("_broken"):
        try:
            return _COMP[name](**kw)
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


def live(on_set=None, **state):
    """Send live numbers to the header, the logo and the machine; on_set receives the values a visitor sets on a machine."""
    def changed():
        v = _trigger("wv-link", "set")
        if v and on_set:
            on_set(dict(v))
    with st.container(key="wvlink"):
        _mount("link", lambda: None, key="wv-link", data=state, on_set_change=changed)


def html_block(body, key, active=None, on_pick=None):
    """Raw HTML in the page. [data-nav] elements switch page; [data-pick] elements call on_pick."""
    _mount("html", lambda: st.html(body), key=key, data={"html": body, "active": active},
           on_nav_change=lambda k=key: _go_page(k),
           on_pick_change=(lambda k=key: on_pick(_trigger(k, "pick"))) if on_pick else (lambda: None))


# ============================================================================ logo: our own pixel letters
GLYPHS = {"w": ["", "", "", "#...#", "#...#", "#.#.#", "##.##", "#...#"], "a": ["", "", "", ".####", "#...#", "#...#", "#..##", ".##.#"],
          "v": ["", "", "", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."], "e": ["", "", "", ".###.", "#...#", "#####", "#....", ".####"],
          "l": ["#", "#", "#", "#", "#", "#", "#", "##"], "t": ["", ".#", ".#", "####", ".#", ".#", ".#", "..##"]}


@lru_cache(maxsize=None)
def word(color=PAPER, cls=""):
    """The word "wavelet" as pixels, one group per column so the engine can move letters and columns. The square is the last price."""
    cols, of = [], []
    for n, ch in enumerate("wavelet."):
        if ch == ".":
            cols.append([7])
            of.append(n)
            continue
        g = GLYPHS[ch]
        for x in range(max(map(len, g))):
            cols.append([y for y in range(8) if x < len(g[y]) and g[y][x] == "#"])
        cols.append([])
        of += [n] * (len(cols) - len(of))
    body = "".join(f'<g data-l="{of[i]}"><rect x="{i * 10}" width="10.3" y="{ys[0] * 10}" height="0"/>' + "".join(
        f'<rect x="{i * 10}" y="{y * 10}" width="10.3" height="10.3" fill="{BLUE if i == len(cols) - 1 else color}"/>' for y in ys) + "</g>"
        for i, ys in enumerate(cols) if ys)
    return (f'<div class="word {cls}" data-word role="img" aria-label="wavelet"><svg viewBox="0 -14 {len(cols) * 10} 108" aria-hidden="true" '
            f'shape-rendering="crispEdges">{body}</svg></div>')


# ============================================================================ top bar and sidebar
def topbar(pages, on_cta, on_nav):
    with st.container(key="topbar"):
        c1, c2 = st.columns([5, 1])
        with c1:
            with st.container(key="nav"):
                st.segmented_control("Page", pages, key="page", label_visibility="collapsed", on_change=on_nav)
        with c2:
            with st.container(key="cta"):
                st.button("Real Bitcoin", on_click=on_cta, help="Open the real Bitcoin price history (2012 to 2025)")


def sidebar_brand():
    with st.sidebar:
        html_block(f'<div class="sb-brand">{word()}</div>', key="sb-brand")


# ============================================================================ opening of a page
def lines(rows):
    """Big type that slides in line by line. A row in [brackets] is typed out in blue."""
    out = []
    for i, r in enumerate(rows):
        if r.startswith("["):
            out.append(f'<span class="ln mono"><span class="wv-sr">{esc(r.strip("[]"))}</span><span class="type" aria-hidden="true">{esc(r)}</span></span> ')
        else:
            out.append(f'<span class="ln"><span class="up" style="--i:{i}">{esc(r)}</span></span> ')
    return "".join(out)


def hero(slug, title, label, sub, ctas, badge, meta, total):
    """Header band with the bending grid, then a three-line title beside a short text and two buttons.

    title: lines, the one in [brackets] is typed in blue; ctas: [(label, page)]; total: how many sections the page has."""
    _sections(total)
    btns = "".join(f'<button type="button" class="btn{" go" if i == 0 else ""}" data-nav="{esc(p)}"><span>{esc(t)}</span></button>' for i, (t, p) in enumerate(ctas))
    html_block(f"""
<section class="hero" id="hero-{esc(slug)}">
  <div class="band" data-field><canvas aria-hidden="true"></canvas><div class="band-in">{word()}<span class="badge" data-live="1">{esc(badge)}</span><span class="meta">{esc(meta)}</span></div></div>
  <div class="head" data-rv="head"><h1>{lines(title)}</h1>
    <div class="side late"><p class="lab"><i></i><i></i><i></i><span>{esc(label)}</span></p><p class="sub">{sub}</p><div class="ctas">{btns}</div></div></div>
</section>""", key=f"hero-{slug}")


def machine(slug, hint, out, tabs=(), kind="pick", active=None, on_pick=None):
    """The 3D machine of a page under a row of tabs.

    tabs: [(value, label, icon, description)]. kind 'pick' tells Python, 'mode' and 'focus' only move the machine."""
    row = "".join(f'<button type="button" class="tab{" active" if kind == "mode" and i == 0 else ""}" data-{kind}="{esc(v)}" aria-pressed="{"true" if kind == "mode" and i == 0 else "false"}">'
                  f'<canvas data-pix="{esc(ic)}" width="48" height="44" aria-hidden="true"></canvas><span>{esc(t)}</span></button>' for i, (v, t, ic, _) in enumerate(tabs))
    desc = "".join(f"<p>{esc(d)}</p>" for *_, d in tabs)
    head = f'<div class="tabs" style="--n:{len(tabs)}" data-rv="show">{row}</div>' + (f'<div class="descs">{desc}</div>' if kind != "focus" else "") if tabs else ""
    html_block(f'{head}<div class="mach" data-machine="{esc(slug)}"><canvas></canvas><div class="chips"></div>'
               f'<p class="hint" role="status">{esc(hint)}</p><p class="outp">{esc(out)}</p></div>', key=f"machine-{slug}", active=active, on_pick=on_pick)


# ============================================================================ sections, cards, notes
def _sections(total):
    """Start the [2/5] counters of a page. Kept per visitor, so two people loading pages at once do not share a count."""
    st.session_state["_sec"] = [0, total]


def _tag(label, meta=""):
    sec = st.session_state.setdefault("_sec", [0, 0])
    sec[0] += 1
    return (f'<div class="tag"><span>[{sec[0]}/{sec[1]}]</span><span class="rule s"></span><b>{esc(label)}</b><span class="rule"></span>'
            + (f'<em data-live="1">{esc(meta)}</em>' if meta else "") + "</div>")


def section(label, title, sub="", meta="", dark=False):
    """Section opening: a ruled label, a large title (a line break splits it) and a short text beside it."""
    p = f'<p class="sub late">{sub}</p>' if sub else ""
    html_block(f'<div class="sec{" dark" if dark else ""}" data-rv="sec">{_tag(label, meta)}<div class="row{"" if sub else " solo"}"><h2>{lines(title.split(chr(10)))}</h2>{p}</div></div>',
               key="sec-" + re.sub(r"\W+", "-", label.lower()))


def band(name):
    """Full-width black band for a section."""
    return st.container(key=f"band-{name}")


def card_head(title, meta=""):
    st.html(f'<div class="card-head"><h3>{esc(title)}</h3><span>{esc(meta)}</span></div>')


def insight(text, label="What this shows", extra=""):
    ex = f'<span class="chg">{extra}</span>' if extra else ""
    st.html(f'<div class="insight"><i></i><div><b class="lab">{esc(label)}</b><p>{text}{ex}</p></div></div>')


def step_head(n, title, code):
    st.html(f'<div class="step-head"><span class="sn">Step {n}</span><h3>{esc(title)}</h3><code>{esc(code)}</code></div>')


def questions(items):
    """Rows that open to an answer."""
    body = "".join(f'<div class="fq{" open" if i == 0 else ""}"><button type="button" aria-expanded="{"true" if i == 0 else "false"}"><span>{esc(q)}</span><i></i></button>'
                   f'<div class="ans"><p>{esc(a)}</p></div></div>' for i, (q, a) in enumerate(items))
    html_block(f'<div class="faq" data-rv="show">{body}</div>', key="faq")


# ============================================================================ scroll story
def _svg_path(xs, ys, x0, x1, y0, y1, w=1000, h=420, pad=16):
    span_x, span_y = (x1 - x0) or 1, (y1 - y0) or 1
    return "M" + "L".join(f"{(x - x0) / span_x * w:.1f},{pad + (1 - (y - y0) / span_y) * (h - 2 * pad):.1f}" for x, y in zip(xs, ys))


def story(df, p0, pattern):
    """Pinned explainer. Scrolling draws the four parts of P(t) one after another on a shared scale, then their sum.
    Built from the simulation currently on screen."""
    v = df.iloc[::max(1, len(df) // 320)]
    t = v["t"].to_numpy()
    parts = [p0 + v["wave"].to_numpy(), p0 + v["drift"].to_numpy(), p0 + v["noise"].to_numpy(), v["price"].to_numpy()]
    lo, hi = min(float(a.min()) for a in parts), max(float(a.max()) for a in parts)
    pad = (hi - lo) * 0.06 or 1.0
    lays = "".join(f'<div class="lay l{i}"><svg viewBox="0 0 1000 420" preserveAspectRatio="none"><path data-live="1" d="{_svg_path(t, y, t[0], t[-1], lo - pad, hi + pad)}"></path></svg></div>'
                   for i, y in enumerate(parts))
    steps = [("Cycle", "A·sin(2πft/T)", SKY, "This pattern has no regular cycle, so its line stays flat." if pattern == "Random noise"
              else "A wave that rises and falls on a fixed rhythm. Amplitude sets its height, frequency how often it repeats."),
             ("Trend", "∫ μ dt", GREY, "The drift rate added up hour after hour gives one slow, steady slope."),
             ("Shocks", "σ·ε(t)", ORANGE, "Random kicks with no pattern. Nobody can forecast this part."),
             ("Price", "P(t)", PAPER, f"Stack all three on the starting price of {p0:,.0f} and you get the simulated price.")]
    html_block(f"""
<section class="story dark" data-pin data-step="0" aria-label="How the price line is built, in four steps"><div class="stage" data-rv="sec">
  {_tag("How it adds up", "scroll to build it")}<h2>{lines(["One line, four parts."])}</h2>
  <div class="demo" role="img" aria-label="The cycle, trend and shock parts of the current simulation on one scale, then added into the price">{lays}</div>
  <div class="strip">{"".join(f'<p data-live="1">{esc(f)}: {esc(txt)}</p>' for _, f, _, txt in steps)}</div>
  <div class="steps">{"".join(f'<button type="button" data-goto="{i}" aria-pressed="{"true" if i == 0 else "false"}"><i style="background:{c}"></i>{esc(n)}</button>' for i, (n, _, c, _) in enumerate(steps))}</div>
</div></section>""", key="sim-story")


# ============================================================================ sketch pad
def sketch_pad():
    """Draw 100 days of prices by hand; the browser measures the line with the same formulas as the simulator."""
    outs = "".join(f'<div><b data-out="{k}">–</b><span>{esc(n)}</span></div>' for k, n in
                   (("vol", "Volatility Index"), ("drift", "Average drift"), ("swing", "Max swing"), ("change", "Price change")))
    html_block(f"""
<div class="pad" data-rv="show">
  <div class="pad-in"><div class="pad-area" role="img" aria-label="Drawing area for your own price line, from day 0 to day 100 and price 50 to 150">
    <svg viewBox="0 0 1000 360" preserveAspectRatio="none"><path class="mid" d="M0 180H1000"/><path class="mine" d=""/></svg>
    <span class="lbl y" style="top:0">150</span><span class="lbl y" style="top:50%">100</span><span class="lbl y" style="top:100%">50</span><span class="lbl x" style="left:0">day 0</span><span class="lbl x" style="right:0">day 100</span>
    <span class="empty">Draw a price line here</span>
  </div></div>
  <div class="pad-out">{outs}</div>
  <div class="pad-row"><button type="button" class="btn" data-pad="calm"><span>Draw a calm one</span></button><button type="button" class="btn" data-pad="wild"><span>Draw a wild one</span></button><button type="button" class="btn" data-pad="clear"><span>Clear</span></button>
    <p class="pad-say" data-out="say" role="status">Draw a line from left to right.</p></div>
</div>""", key="sketch-pad")


# ============================================================================ stat cells
def stat(label, value=None, dec=0, pre="", suf="", sign=False, text=None, delta=None, good=None, sub="", tone="", note=""):
    d = {"label": label, "dec": dec, "pre": pre, "suf": suf, "sign": sign, "delta": delta, "good": None if good is None else bool(good), "sub": sub, "tone": tone or "none", "note": note}
    if text is not None:
        d["text"] = str(text)
    else:
        d["value"] = float(value)
    return d


def stats(items, key, cols=None):
    """Grid of numbers that count up when they come into view and tween when they change."""
    def plain():
        for col, it in zip(st.columns(len(items)), items):
            col.metric(it["label"], it.get("text") or f"{it['pre']}{it['value']:,.{it['dec']}f}{it['suf']}", it["delta"])
    _mount("stats", plain, key=key, data={"items": items, "cols": cols or len(items), "key": key})


# ============================================================================ charts
def _merge(old, new):
    """New settings laid over old ones, group by group."""
    out = dict(old)
    for k, v in new.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def style_fig(fig, title, ytitle, xtitle="Date", height=430, dark=False):
    """House style for a Plotly figure: hairline guides, one solid base line, mono labels. dark=True for black bands.

    The whole layout is written in one go: setting it property by property took most of the time of an update."""
    ink, body, grid, base, box = (PAPER, "#C4C4C4", "#303030", "#7A7A7A", "#242424") if dark else (INK, "#4D4D4D", "#E6E6E6", INK, PAPER)
    clear, lay = "rgba(0,0,0,0)", fig.layout.to_plotly_json()
    notes = lay.get("annotations") or []
    ends = [a for a in notes if a.get("name") == "end"]  # value tags beside the last point need room on the right
    room = max((len(a["text"]) for a in ends), default=0) * 8 + (28 if ends else 12)
    axis = dict(gridcolor=grid, gridwidth=1, griddash="dot", zeroline=False, automargin=True, tickfont=dict(family=MONO, color=body, size=12))
    label = dict(font=dict(family=FONT, size=13.5, color=body))
    xax = dict(axis, title=dict(label, text=xtitle), showline=True, linecolor=base, linewidth=1, ticks="outside", tickcolor=base, ticklen=5,
               showspikes=True, spikecolor=SKY if dark else BLUE, spikethickness=1.4, spikedash="solid", spikemode="across")
    yax = dict(axis, title=dict(label, text=ytitle))
    style = dict(
        height=height, paper_bgcolor=clear, plot_bgcolor=clear,
        title=dict(text=title, x=0, xref="paper", y=0.985, yanchor="top", font=dict(family=FONT, size=16, color=ink, weight=500)),
        font=dict(family=FONT, size=13.5, color=ink), margin=dict(l=8, r=room, t=66, b=8), hovermode="x unified",
        hoverlabel=dict(bgcolor=box, bordercolor=base, font=dict(family=MONO, color=ink, size=12.5)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, bgcolor=clear, font=dict(size=13.5, color=ink)),
        modebar=dict(bgcolor=clear, color=body, activecolor=BLUE))
    style.update({k: xax for k in {"xaxis", *(k for k in lay if re.fullmatch(r"xaxis\d*", k))}})
    style.update({k: yax for k in {"yaxis", *(k for k in lay if re.fullmatch(r"yaxis\d*", k))}})
    lay = _merge(lay, style)
    if notes:
        lay["annotations"] = [a if a.get("name") == "end" else {**a, "font": dict(family=FONT, size=14, color=ink, weight=500)} for a in notes]
    lay["template"] = "none"
    fig.layout = lay
    return fig


def chart(fig, key, height=None, title=None):
    """Draw a Plotly figure: a price marker uncovers it on first view, later changes morph from the old shape."""
    h = int(height or fig.layout.height or 430)
    if title is None:
        title = re.sub(r"<[^>]+>", " ", (fig.layout.title.text or "Chart") if fig.layout.title else "Chart")
    _mount("chart", lambda: st.plotly_chart(fig, width="stretch", key=key), key=key,
           data={"fig": fig.to_json(), "h": h, "ver": PLOTLY_JS_VERSION, "title": title})


# ============================================================================ closing card and footer
def closing(title, cta, page, facts):
    """Black band with one large white card, between two moving lines of facts."""
    run = "".join(f"<span>{esc(f)}</span>" for f in facts)
    tick = f'<div>{run}</div><div aria-hidden="true">{run}</div><div aria-hidden="true">{run}</div>'
    html_block(f"""
<div class="tick">{tick}</div>
<section class="close"><div class="c" data-rv="head"><i></i><i></i><i></i><i></i><h2>{lines(title)}</h2><button type="button" class="btn go" data-nav="{esc(page)}"><span>{esc(cta)}</span></button></div></section>
<div class="tick b" aria-hidden="true">{tick}</div>""", key="closing")


def footer(pages):
    links = "".join(f'<button type="button" data-nav="{esc(p)}">{esc(p)}</button>' for p in pages)
    html_block(f"""
<footer class="foot">
  <div class="box"><h3>Crypto Volatility Visualizer</h3><p>Market swings built from sine waves, integrals and random noise, then checked against real Bitcoin data.</p>
    <p>Made for Mathematics for AI-I, FA-2. Simulations are for learning only and are not financial advice.</p></div>
  <nav class="box" aria-label="Pages"><h3>Pages</h3>{links}</nav>
  <div class="box"><h3>Built with</h3><p>Python, pandas, NumPy, Plotly and Streamlit. Data: Bitcoin 1-minute prices, 2012 to 2025.</p><p><a href="{REPO}" target="_blank" rel="noopener">Source code on GitHub</a></p><button type="button" class="btn" data-top><span>Back to the top</span></button></div>
  {word(INK, "big box")}
</footer>""", key="wv-footer")
