"""Global stylesheet for the Wavelet look: palette, fonts, layout, text animations and motion states."""

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,100..900;1,62..125,100..900&family=Figtree:ital,wght@0,300..900;1,300..900&family=Instrument+Serif:ital@0;1&display=swap');
:root {
  --forest:#1B2E24; --forest2:#24392D; --lime:#D4F59A; --lime2:#C3EE6F; --sage:#5F7A57; --slate:#B8C2CF;
  --char:#2B2B2B; --lav:#B9A2E8; --coral:#FF6B4A; --paper:#F4F3EC; --ink:#14241B; --muted:#5E6B62;
  --ease:cubic-bezier(.16,1,.3,1); --io:cubic-bezier(.76,0,.24,1);
  --display:'Archivo',system-ui,sans-serif; --serif:'Instrument Serif',Georgia,serif; --body:'Figtree',system-ui,sans-serif;
}

/* ============================================================ canvas */
html, body { background: var(--paper); }
[data-testid="stMainBlockContainer"] { max-width: 1380px; padding: 1rem 2.4rem 0; }
[data-testid="stHeader"] { background: transparent; pointer-events: none; }
[data-testid="stHeader"] button, [data-testid="stHeader"] a, [data-testid="stHeader"] [data-testid="stStatusWidget"] { pointer-events: auto; }
[data-testid="stDecoration"], [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] { display: none; }
.st-key-wvmotion { position: absolute !important; height: 0; width: 0 !important; overflow: hidden; margin: 0; }
[data-testid="stMain"] { overflow-x: hidden; }
::selection { background: var(--lime2); color: var(--forest); }
.stApp h1, .stApp h2, .stApp h3 { font-family: var(--display); font-stretch: 112%; letter-spacing: -.015em; }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] a { color: var(--forest); }
.stApp a.wv-logo { color: var(--paper); cursor: pointer; }
.stApp .sb-brand a.wv-logo { color: var(--forest); }

/* ============================================================ top bar + nav */
[data-testid="stLayoutWrapper"]:has(> .st-key-topbar) { position: sticky; top: .7rem; z-index: 999991; }
.st-key-topbar { background: rgba(244,243,236,.78);
  backdrop-filter: blur(18px) saturate(1.5); -webkit-backdrop-filter: blur(18px) saturate(1.5);
  border: 1px solid rgba(27,46,36,.10); border-radius: 999px; padding: .45rem .55rem .45rem .6rem;
  box-shadow: 0 22px 44px -30px rgba(20,36,27,.6); animation: wvDrop 1.1s var(--ease) .2s both; margin-right: 2.6rem; }
@keyframes wvDrop { from { transform: translateY(-140%); opacity: 0; } to { transform: none; opacity: 1; } }
.st-key-topbar [data-testid="stHorizontalBlock"] { align-items: center; }
.wv-logo { display: inline-flex; align-items: center; gap: .55rem; background: var(--forest); color: var(--paper);
  border-radius: 999px; padding: .3rem .85rem .3rem .3rem; text-decoration: none; white-space: nowrap; }
.wv-logo .glyph { width: 32px; height: 32px; border-radius: 50%; background: var(--lime); display: grid; place-items: center; }
.wv-logo .glyph svg { width: 22px; height: 22px; }
.wv-logo .glyph path { stroke-dasharray: 60; animation: wvGlyph 3.2s var(--io) infinite; }
@keyframes wvGlyph { 0% { stroke-dashoffset: 60; } 45%, 70% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -60; } }
.wv-logo .word { font-family: var(--serif); font-style: italic; font-size: 1.45rem; line-height: 1; letter-spacing: -.01em; }
.wv-logo sup { font-family: var(--display); font-size: .56rem; font-weight: 800; letter-spacing: .16em; color: var(--lime); margin-left: .15rem; }

.st-key-nav [data-testid="stButtonGroup"] { gap: .25rem; flex-wrap: nowrap; justify-content: center; }
.st-key-nav [data-testid="stButtonGroup"] > div { gap: .15rem; flex-wrap: nowrap; justify-content: center; }
.st-key-nav button { border: 0 !important; border-radius: 999px !important; background: transparent !important;
  color: var(--ink) !important; padding: .5rem .8rem !important; white-space: nowrap; min-height: 0 !important; box-shadow: none !important;
  transition: background .4s var(--ease), color .3s, transform .4s var(--ease); overflow: hidden; }
.st-key-nav button p { font-family: var(--display) !important; font-weight: 700 !important; font-size: .8rem !important; white-space: nowrap;
  letter-spacing: .02em; text-transform: uppercase; color: inherit !important; }
.st-key-nav button:hover { background: var(--lime) !important; color: var(--forest) !important; transform: translateY(-2px); }
.st-key-nav button[data-testid$="Active"], .st-key-nav button[data-testid$="Active"]:hover { background: var(--forest) !important; color: var(--lime) !important; transform: none;
  animation: wvNavPop .6s var(--ease); }
@keyframes wvNavPop { from { transform: scale(.85); } }
.st-key-nav button[data-testid$="Active"] p { color: var(--lime) !important; }

.st-key-cta button, .wv-pill { font-family: var(--display); font-weight: 800; text-transform: uppercase; letter-spacing: .03em;
  border-radius: 999px !important; border: 2px solid var(--forest) !important; background: #fff !important; color: var(--forest) !important;
  box-shadow: 0 5px 0 var(--forest) !important; transition: transform .25s var(--ease), box-shadow .25s var(--ease) !important; }
.st-key-cta button:hover, .wv-pill:hover { transform: translateY(-3px); box-shadow: 0 8px 0 var(--forest) !important; }
.st-key-cta button:active, .wv-pill:active { transform: translateY(4px); box-shadow: 0 1px 0 var(--forest) !important; }
.st-key-cta button p { font-weight: 800 !important; font-size: .82rem !important; }

/* ============================================================ page transition (content) */
[class*="st-key-pg-"] { animation: wvPageIn 1.15s var(--ease) both; }
@keyframes wvPageIn { from { opacity: 0; transform: translateY(70px) scale(.98); filter: blur(8px); } to { opacity: 1; transform: none; filter: none; } }

/* ============================================================ scroll reveal */
html.wv-motion [data-rv="1"]:not([data-in]) { opacity: 0; transform: translateY(56px) scale(.975); }
html.wv-motion [data-rv="1"] { transition: opacity 1s var(--ease), transform 1.2s var(--ease); transition-delay: var(--rvd, 0ms); }

/* split-word text animation (headlines, section heads) */
.w { display: inline-block; overflow: hidden; vertical-align: top; padding: .06em .03em .02em; margin: -.06em -.03em -.02em; }
.wi { display: inline-block; will-change: transform; }
.wv-hero .wi { transform: translateY(115%) rotate(7deg); animation: wvWordUp 1.05s var(--ease) forwards; animation-delay: calc(var(--i) * 75ms + 250ms); }
html.wv-motion .wv-reveal .wi { transform: translateY(115%) rotate(7deg); }
html.wv-motion .wv-reveal.in .wi { animation: wvWordUp 1.05s var(--ease) forwards; animation-delay: calc(var(--i) * 60ms); }
@keyframes wvWordUp { to { transform: none; } }
.hl { background: linear-gradient(var(--hlc, #fff), var(--hlc, #fff)) no-repeat 0 0 / 0% 100%; -webkit-box-decoration-break: clone; box-decoration-break: clone;
  padding: 0 .14em; border-radius: .12em; }
.wv-hero .hl { animation: wvHl .9s var(--io) forwards; animation-delay: var(--hd, 1s); }
html.wv-motion .wv-reveal .hl { background-size: 0% 100%; }
html.wv-motion .wv-reveal.in .hl, html:not(.wv-motion) .wv-reveal .hl { animation: wvHl .9s var(--io) forwards; animation-delay: var(--hd, .45s); }
@keyframes wvHl { to { background-size: 100% 100%; } }
.fade-up { opacity: 0; transform: translateY(24px); animation: wvFade 1s var(--ease) forwards; animation-delay: var(--d, .8s); }
html.wv-motion .wv-reveal .fade-up { animation: none; }
html.wv-motion .wv-reveal.in .fade-up { animation: wvFade 1s var(--ease) forwards; animation-delay: var(--d, .5s); }
@keyframes wvFade { to { opacity: 1; transform: none; } }

/* ============================================================ hero */
.wv-hero { position: relative; overflow: hidden; background: var(--lime); border-radius: 44px; padding: 3.6rem 3.4rem 0;
  margin-top: .4rem; transform-origin: 50% 0; color: var(--forest); }
.wv-hero .grid { display: grid; grid-template-columns: 1.15fr .95fr; gap: 2.5rem; align-items: center; position: relative; z-index: 2; }
.wv-hero .kicker { display: inline-flex; align-items: center; gap: .6rem; font-family: var(--display); font-weight: 700; font-size: .78rem;
  letter-spacing: .22em; text-transform: uppercase; background: rgba(27,46,36,.08); border-radius: 999px; padding: .45rem .9rem;
  opacity: 0; animation: wvFade .9s var(--ease) .1s forwards; transform: translateY(14px); }
.wv-hero .kicker b { width: 8px; height: 8px; border-radius: 50%; background: var(--forest); animation: wvPulse 1.6s ease-in-out infinite; }
@keyframes wvPulse { 50% { transform: scale(1.8); opacity: .4; } }
.wv-h1 { font-family: var(--display); font-weight: 900; font-stretch: 118%; text-transform: uppercase; font-size: clamp(2.5rem, 4.9vw, 4.9rem);
  line-height: .96; letter-spacing: -.025em; margin: 1.2rem 0 1.1rem; color: var(--forest); }
.wv-h1 .serif { font-family: var(--serif); font-style: italic; text-transform: none; font-weight: 400; font-stretch: 100%; letter-spacing: -.01em; }
.rot { display: inline-block; height: 1.02em; overflow: hidden; vertical-align: bottom; background: var(--forest); color: var(--lime);
  border-radius: .16em; padding: 0 .2em; margin: .05em 0; opacity: 0; animation: wvFade .8s var(--ease) 1.05s forwards; }
.rot-track { display: block; animation: wvRot 9s var(--io) 1.8s infinite; }
.rot-track span { display: block; height: 1.02em; line-height: 1.02em; }
@keyframes wvRot { 0%, 20% { transform: translateY(0); } 25%, 45% { transform: translateY(-1.02em); } 50%, 70% { transform: translateY(-2.04em); }
  75%, 95% { transform: translateY(-3.06em); } 100% { transform: translateY(-4.08em); } }
.wv-hero .sub { font-size: 1.08rem; line-height: 1.55; max-width: 36rem; color: rgba(27,46,36,.82); }
.wv-hero .ctas { display: flex; gap: .9rem; flex-wrap: wrap; margin: 1.6rem 0 0; }
.btn { display: inline-flex; align-items: center; gap: .7rem; font-family: var(--display); font-weight: 800; font-size: .84rem;
  letter-spacing: .04em; text-transform: uppercase; border-radius: 999px; padding: .95rem 1.4rem; cursor: pointer; text-decoration: none;
  border: 2px solid var(--forest); transition: transform .3s var(--ease), box-shadow .3s var(--ease), background .3s; user-select: none; }
.btn.light { background: #fff; color: var(--forest); box-shadow: 0 6px 0 var(--forest); }
.btn.dark { background: var(--forest); color: var(--lime); box-shadow: 0 6px 0 rgba(27,46,36,.35); }
.btn:hover { transform: translateY(-3px); box-shadow: 0 9px 0 var(--forest); }
.btn:active { transform: translateY(5px); box-shadow: 0 1px 0 var(--forest); }
.btn .ar { width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center; background: var(--lime); color: var(--forest);
  transition: transform .45s var(--ease); font-size: .95rem; }
.btn.dark .ar { background: var(--lime); }
.btn:hover .ar { transform: rotate(45deg); }
.roll { display: inline-block; height: 1.2em; line-height: 1.2em; overflow: hidden; }
.roll > span { display: block; transition: transform .55s var(--ease); }
.roll > span::after { content: attr(data-t); display: block; }
.btn:hover .roll > span, .wv-footer a:hover .roll > span { transform: translateY(-1.2em); }
.wv-hero .scroll-cue { display: inline-flex; align-items: center; gap: .6rem; margin-top: 2.1rem; font-family: var(--display); font-weight: 700;
  font-size: .72rem; letter-spacing: .25em; text-transform: uppercase; opacity: .7; }
.wv-hero .mouse { width: 20px; height: 32px; border: 2px solid var(--forest); border-radius: 12px; position: relative; }
.wv-hero .mouse::after { content: ''; position: absolute; left: 50%; top: 6px; width: 4px; height: 7px; margin-left: -2px; border-radius: 2px;
  background: var(--forest); animation: wvScroll 1.7s var(--ease) infinite; }
@keyframes wvScroll { 0% { transform: translateY(0); opacity: 1; } 80% { transform: translateY(12px); opacity: 0; } 100% { opacity: 0; } }

/* hero visual */
.hv { position: relative; min-height: 380px; }
.hv-pop { opacity: 0; transform: translateY(60px) scale(.92) rotate(-2deg); animation: wvPop 1.2s var(--ease) forwards; animation-delay: var(--d, .5s); }
@keyframes wvPop { to { opacity: 1; transform: none; } }
.hv-card { position: relative; background: #fff; border-radius: 28px; box-shadow: 0 40px 70px -40px rgba(20,36,27,.55), 0 0 0 1px rgba(27,46,36,.06);
  padding: 1.1rem 1.1rem .9rem; margin: 3.2rem 1.6rem 2.6rem 2rem; }
.hv-top { display: flex; align-items: center; gap: .7rem; font-family: var(--display); font-weight: 800; font-size: .72rem; letter-spacing: .14em; }
.hv-top .dots i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #E3E6DD; margin-right: 4px; }
.hv-top .live { margin-left: auto; color: var(--sage); }
.hv-top .live::before { content: '\25CF'; margin-right: .35rem; animation: wvBlink 1.2s steps(2) infinite; }
@keyframes wvBlink { 50% { opacity: .2; } }
.hv-chart { position: relative; height: 190px; margin: .8rem 0 .7rem; border-radius: 18px; overflow: hidden;
  background: linear-gradient(180deg, #F6FAEC, #fff); }
.hv-chart svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.hv-chart .flow { animation: wvFlow 7s linear infinite; }
.hv-chart .flow.f2 { animation-duration: 11s; }
@keyframes wvFlow { to { transform: translateX(-600px); } }
.hv-chart .ln { fill: none; stroke: var(--forest); stroke-width: 2.6; stroke-linejoin: round; vector-effect: non-scaling-stroke; }
.hv-chart .ln2 { fill: none; stroke: var(--coral); stroke-width: 1.8; stroke-dasharray: 5 6; vector-effect: non-scaling-stroke; opacity: .85; }
.hv-chart .area { fill: rgba(195,238,111,.45); }
.hv-chart .grid line { stroke: rgba(27,46,36,.07); stroke-width: 1; vector-effect: non-scaling-stroke; }
.hv-chart .scan { position: absolute; top: 0; bottom: 0; width: 2px; background: linear-gradient(transparent, var(--forest), transparent);
  animation: wvScan 4.5s var(--io) infinite alternate; opacity: .4; }
@keyframes wvScan { from { left: 6%; } to { left: 94%; } }
.hv-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: .6rem; }
.hv-row div { background: var(--paper); border-radius: 14px; padding: .55rem .7rem; }
.hv-row small { display: block; font-size: .64rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
.hv-row b { font-family: var(--display); font-stretch: 110%; font-size: 1.05rem; }
.fl { position: absolute; z-index: 3; }
.fl-in { animation: wvBob 6s ease-in-out infinite; animation-delay: var(--b, 0s); }
@keyframes wvBob { 50% { transform: translateY(-14px) rotate(var(--r, 1deg)); } }
.chip-card { background: #fff; border-radius: 20px; padding: .8rem 1rem; box-shadow: 0 24px 40px -26px rgba(20,36,27,.6); min-width: 170px; }
.chip-card small { display: block; font-size: .66rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.chip-card b { font-family: var(--display); font-stretch: 115%; font-size: 1.6rem; display: block; line-height: 1.1; color: var(--forest); }
.chip-card .up { display: inline-block; margin-top: .25rem; font-size: .72rem; font-weight: 800; background: var(--lime); border-radius: 999px; padding: .15rem .55rem; color: var(--forest); }
.chip-card.dark { background: var(--forest); color: var(--paper); }
.chip-card.dark b { color: var(--lime); } .chip-card.dark small { color: rgba(244,243,236,.6); }
.chip-pill { background: var(--forest); color: var(--lime); font-family: var(--display); font-weight: 900; font-stretch: 115%; font-size: 1.05rem;
  border-radius: 999px; padding: .55rem 1rem; box-shadow: 0 18px 30px -18px rgba(20,36,27,.8); white-space: nowrap; }
.chip-pill.lav { background: var(--lav); color: var(--forest); }
.hero-shape { position: absolute; border-radius: 50%; z-index: 1; pointer-events: none; }

/* marquee */
.wv-marquee { position: relative; z-index: 2; margin: 2.6rem -3.4rem 0; background: var(--forest); color: var(--lime); overflow: hidden;
  padding: 1.05rem 0; transform: skewY(calc(var(--skew, 0deg) * .35)); }
.wv-marquee .mq { display: flex; width: max-content; animation: wvMarq 32s linear infinite; }
.wv-marquee span { font-family: var(--display); font-weight: 900; font-stretch: 120%; font-size: 1.5rem; text-transform: uppercase;
  white-space: nowrap; padding: 0 1.4rem; display: inline-flex; align-items: center; gap: 2.4rem; transform: skewX(calc(var(--skew, 0deg) * -1.2)); }
.wv-marquee span i { font-style: normal; font-family: var(--serif); font-weight: 400; color: var(--paper); text-transform: none; font-size: 1.7rem; }
.wv-marquee span em { font-style: normal; color: var(--paper); font-size: 1.1rem; }
@keyframes wvMarq { to { transform: translateX(-50%); } }
.wave-top { position: absolute; left: 0; right: 0; bottom: 3.4rem; height: 70px; z-index: 1; }

/* ============================================================ sections, cards */
.sec { margin: 3.4rem 0 1.2rem; display: grid; grid-template-columns: auto 1fr; gap: 0 1.4rem; align-items: end; }
.sec .num { font-family: var(--display); font-weight: 900; font-stretch: 120%; font-size: 4.4rem; line-height: .8;
  color: transparent; -webkit-text-stroke: 1.6px var(--forest); grid-row: span 2; }
.sec .chip { justify-self: start; font-family: var(--display); font-weight: 800; font-size: .72rem; letter-spacing: .18em; text-transform: uppercase;
  background: var(--lime); border-radius: 999px; padding: .32rem .8rem; color: var(--forest); }
.sec h2 { font-family: var(--display) !important; font-weight: 900 !important; font-stretch: 118%; text-transform: uppercase;
  font-size: clamp(1.8rem, 3vw, 2.7rem) !important; line-height: 1 !important; margin: .5rem 0 0 !important; padding: 0 !important; color: var(--forest); }
.sec p { grid-column: 2; margin: .6rem 0 0; color: var(--muted); max-width: 46rem; font-size: 1.02rem; }
.sec.dark .num { -webkit-text-stroke-color: var(--lime); } .sec.dark h2 { color: var(--paper); } .sec.dark p { color: rgba(244,243,236,.7); }
.sec.dark .hl { --hlc: var(--lime); color: var(--forest); }

[class*="st-key-card"] { background: #fff; border-radius: 32px; padding: 1.6rem 1.7rem 1.4rem; border: 1px solid rgba(27,46,36,.07);
  box-shadow: 0 30px 60px -48px rgba(20,36,27,.55); transition: box-shadow .5s var(--ease); }
[class*="st-key-card"]:hover { box-shadow: 0 40px 70px -44px rgba(20,36,27,.6); }
[class*="st-key-card-dark"] { background: var(--char); border-color: transparent; color: var(--paper); }
[class*="st-key-card-dark"] p, [class*="st-key-card-dark"] span, [class*="st-key-card-dark"] label { color: var(--paper); }
[class*="st-key-card-sage"] { background: #E7EDE0; }
[class*="st-key-card-forest"] { background: var(--forest); color: var(--paper); }
.card-head { display: flex; align-items: center; gap: .8rem; flex-wrap: wrap; margin-bottom: .2rem; }
.card-head .tag { font-family: var(--display); font-weight: 800; font-size: .7rem; letter-spacing: .16em; text-transform: uppercase;
  background: var(--forest); color: var(--lime); border-radius: 999px; padding: .32rem .75rem; }
.card-head .tag.lime { background: var(--lime); color: var(--forest); }
.card-head h3 { font-family: var(--display) !important; font-stretch: 112%; font-weight: 850 !important; text-transform: uppercase;
  font-size: 1.35rem !important; margin: 0 !important; padding: 0 !important; color: inherit; letter-spacing: -.01em; }
.card-head .meta { margin-left: auto; font-size: .82rem; color: var(--muted); }
[class*="st-key-card-dark"] .card-head .meta { color: rgba(244,243,236,.6); }

/* insight */
.insight { display: grid; grid-template-columns: auto 1fr; gap: 1rem; align-items: start; background: var(--forest); color: var(--paper);
  border-radius: 24px; padding: 1.15rem 1.35rem; margin: .4rem 0 .2rem; position: relative; overflow: hidden; }
.insight::after { content: ''; position: absolute; inset: 0; background: linear-gradient(100deg, transparent 30%, rgba(212,245,154,.16) 50%, transparent 70%);
  transform: translateX(-100%); animation: wvShine 1.6s var(--ease) .2s; pointer-events: none; }
@keyframes wvShine { to { transform: translateX(100%); } }
.insight .ic { width: 44px; height: 44px; border-radius: 50%; background: var(--lime); color: var(--forest); display: grid; place-items: center;
  font-size: 1.3rem; animation: wvSpin 7s linear infinite; }
@keyframes wvSpin { to { transform: rotate(360deg); } }
.insight .lab { font-family: var(--display); font-weight: 800; font-size: .68rem; letter-spacing: .2em; color: var(--lime); text-transform: uppercase; }
.insight p { margin: .25rem 0 0; line-height: 1.6; font-size: .98rem; animation: wvTextIn .8s var(--ease) both; }
.insight b { color: var(--lime); font-weight: 800; }
.insight.light { background: var(--lime); color: var(--forest); } .insight.light .ic { background: var(--forest); color: var(--lime); }
.insight.light .lab { color: var(--forest); } .insight.light b { color: var(--forest); background: #fff; padding: 0 .25em; border-radius: .2em; }
@keyframes wvTextIn { from { opacity: 0; transform: translateY(10px); filter: blur(4px); } to { opacity: 1; transform: none; filter: none; } }
.insight .chg { display: block; margin-top: .55rem; padding-top: .55rem; border-top: 1px dashed rgba(244,243,236,.25); animation: wvTextIn .8s var(--ease) .15s both; }

/* ============================================================ stat cards */
.wv-stats { display: grid; grid-template-columns: repeat(var(--cols, 4), minmax(0, 1fr)); gap: 1rem; margin: .2rem 0 .6rem; }
.st-card { position: relative; border-radius: 26px; padding: 1.05rem 1.15rem 1rem; min-height: 150px; display: flex; flex-direction: column;
  justify-content: space-between; overflow: hidden; opacity: 0; transform: translateY(40px) scale(.96);
  transition: opacity .9s var(--ease) calc(var(--i) * 90ms), transform 1s var(--ease) calc(var(--i) * 90ms), box-shadow .4s; will-change: transform; }
.wv-stats.in .st-card { opacity: 1; transform: none; }
.wv-stats.in .st-card.wv-tilt { transition: opacity .9s var(--ease) calc(var(--i) * 90ms), transform .35s var(--ease), box-shadow .4s; }
.st-card:hover { box-shadow: 0 28px 44px -28px rgba(20,36,27,.65); }
.st-card.bump .v { animation: wvBump .6s var(--ease); display: inline-block; }
@keyframes wvBump { 30% { transform: scale(1.07); } }
.st-top { display: flex; align-items: center; justify-content: space-between; gap: .5rem; }
.st-chip { font-family: var(--display); font-weight: 800; font-size: .66rem; letter-spacing: .15em; text-transform: uppercase; border-radius: 999px;
  padding: .3rem .65rem; background: var(--lime); color: var(--forest); }
.st-arrow { width: 30px; height: 30px; border-radius: 50%; display: grid; place-items: center; font-size: .95rem; background: var(--forest); color: var(--lime);
  transition: transform .5s var(--ease); flex: none; }
.st-card:hover .st-arrow { transform: rotate(45deg); }
.st-val { font-family: var(--display); font-weight: 900; font-stretch: 115%; font-size: clamp(1.5rem, 2.3vw, 2.25rem); letter-spacing: -.02em;
  line-height: 1; margin: 1rem 0 .55rem; white-space: nowrap; }
.st-bot { display: flex; align-items: center; gap: .5rem; flex-wrap: wrap; min-height: 1.5rem; }
.st-delta { font-size: .74rem; font-weight: 800; border-radius: 999px; padding: .18rem .55rem; display: none; }
.st-delta.on { display: inline-block; }
.st-delta.good { background: var(--forest); color: var(--lime); } .st-delta.bad { background: var(--coral); color: #fff; } .st-delta.flat { background: rgba(27,46,36,.1); }
.st-delta.pop { animation: wvPopIn .5s var(--ease); }
@keyframes wvPopIn { from { transform: scale(.4); opacity: 0; } }
.st-note { font-size: .78rem; opacity: .7; line-height: 1.3; }
.tone-white { background: #fff; color: var(--forest); box-shadow: inset 0 0 0 1px rgba(27,46,36,.08); }
.tone-lime { background: var(--lime); color: var(--forest); } .tone-lime .st-chip { background: #fff; }
.tone-slate { background: var(--slate); color: var(--forest); } .tone-slate .st-chip { background: #fff; }
.tone-sage { background: var(--sage); color: var(--paper); } .tone-sage .st-arrow { background: var(--lime); color: var(--forest); }
.tone-char { background: var(--char); color: var(--paper); } .tone-char .st-arrow { background: var(--lav); color: var(--forest); }
.tone-forest { background: var(--forest); color: var(--paper); } .tone-forest .st-arrow { background: var(--lime); color: var(--forest); }
.tone-lav { background: var(--lav); color: var(--forest); } .tone-lav .st-chip { background: #fff; }
.tone-sage .st-delta.flat, .tone-char .st-delta.flat, .tone-forest .st-delta.flat { background: rgba(244,243,236,.15); }
.tone-sage .st-delta.good, .tone-char .st-delta.good, .tone-forest .st-delta.good { background: var(--lime); color: var(--forest); }

/* ============================================================ pattern band */
.band { background: var(--forest); border-radius: 44px; padding: 2.6rem 2.4rem 2.4rem; margin: 2.2rem 0 .6rem; position: relative; overflow: hidden; color: var(--paper); }
.band .sec { margin-top: 0; }
.band .glow { position: absolute; width: 520px; height: 520px; right: -160px; top: -220px; border-radius: 50%;
  background: radial-gradient(circle, rgba(195,238,111,.35), transparent 65%); animation: wvBob 9s ease-in-out infinite; pointer-events: none; }
.pcards { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1.1rem; margin-top: 1.6rem; position: relative; z-index: 1; }
.pcard { position: relative; border-radius: 28px; padding: 1.2rem 1.2rem 1.1rem; min-height: 330px; display: flex; flex-direction: column; cursor: pointer;
  transition: transform .35s var(--ease), box-shadow .4s var(--ease), outline-color .3s; outline: 3px solid transparent; outline-offset: 4px; }
.pcard.c-white { background: #fff; color: var(--forest); } .pcard.c-slate { background: var(--slate); color: var(--forest); }
.pcard.c-sage { background: var(--sage); color: var(--paper); } .pcard.c-char { background: var(--char); color: var(--paper); }
.pcard .lbl { align-self: flex-start; font-family: var(--display); font-weight: 800; font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
  background: var(--lime); color: var(--forest); padding: .32rem .7rem; border-radius: 6px; }
.pcard h4 { font-family: var(--display); font-weight: 850; font-stretch: 112%; text-transform: uppercase; font-size: 1.2rem; line-height: 1.05; margin: .9rem 0 .35rem; color: inherit; }
.pcard p { font-size: .86rem; line-height: 1.45; opacity: .8; margin: 0; }
.pcard svg { width: 100%; height: 86px; margin: auto 0 .6rem; overflow: visible; }
.pcard svg path { fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 900; stroke-dashoffset: 900; }
.pcard svg .base { stroke-dasharray: 4 5; stroke-dashoffset: 0; opacity: .35; stroke-width: 1.2; }
.wv-reveal.in .pcard svg path:not(.base), html:not(.wv-motion) .pcard svg path:not(.base) { animation: wvDraw 2.2s var(--ease) forwards; animation-delay: calc(var(--i) * 150ms + .3s); }
@keyframes wvDraw { to { stroke-dashoffset: 0; } }
.pcard .go { position: absolute; right: 1rem; bottom: 1rem; width: 48px; height: 48px; border-radius: 50%; background: var(--lime); color: var(--forest);
  display: grid; place-items: center; font-size: 1.25rem; transition: transform .45s var(--ease), background .3s; }
.pcard.c-char .go { background: var(--lav); }
.pcard:hover .go { transform: rotate(45deg) scale(1.08); }
.pcard .state { font-family: var(--display); font-weight: 800; font-size: .66rem; letter-spacing: .16em; text-transform: uppercase; opacity: 0;
  position: absolute; left: 1.2rem; bottom: 1.35rem; transition: opacity .3s, transform .4s var(--ease); transform: translateY(8px); }
.pcard.active { outline-color: var(--lime); transform: translateY(-8px); box-shadow: 0 30px 50px -30px rgba(0,0,0,.6); }
.pcard.active .state { opacity: 1; transform: none; }
.pcard.active .go { background: var(--forest); color: var(--lime); box-shadow: 0 0 0 3px var(--lime); }
.pcard.active .state::before { content: ''; display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--lime2); margin-right: .45rem; animation: wvPulse 1.4s infinite; }
.pcards .pcard { opacity: 0; transform: translateY(70px) rotate(2deg); }
.wv-reveal.in .pcards .pcard, html:not(.wv-motion) .pcards .pcard { animation: wvCardIn 1.1s var(--ease) forwards; animation-delay: calc(var(--i) * 110ms + .15s); }
@keyframes wvCardIn { to { opacity: 1; transform: none; } }
.wv-reveal.in .pcards .pcard.active { animation-name: wvCardInActive; }
@keyframes wvCardInActive { to { opacity: 1; transform: translateY(-8px); } }

/* comparison table */
.ctable { width: 100%; border-collapse: separate; border-spacing: 0 .5rem; }
.ctable th { text-align: left; font-family: var(--display); font-weight: 800; font-size: .7rem; letter-spacing: .16em; text-transform: uppercase; color: var(--muted); padding: 0 .9rem; }
.ctable td { background: var(--paper); padding: .9rem; font-size: .95rem; vertical-align: middle; }
.ctable td:first-child { border-radius: 16px 0 0 16px; font-weight: 700; } .ctable td:last-child { border-radius: 0 16px 16px 0; }
.ctable .n { font-family: var(--display); font-stretch: 110%; font-weight: 800; font-size: 1.05rem; }
.ctable .barw { height: 8px; border-radius: 8px; background: rgba(27,46,36,.08); margin-top: .4rem; overflow: hidden; }
.ctable .bar { height: 100%; border-radius: 8px; transform-origin: left; animation: wvGrow 1.4s var(--ease) both; animation-delay: var(--d, .2s); }
@keyframes wvGrow { from { transform: scaleX(0); } }
.ctable .s .bar { background: var(--sage); } .ctable .v .bar { background: var(--coral); }
.ctable tr { animation: wvTextIn .8s var(--ease) both; animation-delay: var(--d, 0s); }

/* step timeline (data prep) */
.step-head { display: flex; align-items: center; gap: 1rem; margin-bottom: .4rem; }
.step-head .sn { font-family: var(--display); font-weight: 900; font-stretch: 120%; font-size: 3.2rem; line-height: .8; color: transparent;
  -webkit-text-stroke: 1.5px var(--forest); transition: color .5s; }
[class*="st-key-card"]:hover .step-head .sn { color: var(--lime2); }
.step-head h3 { font-family: var(--display) !important; font-weight: 850 !important; font-stretch: 112%; text-transform: uppercase; font-size: 1.3rem !important; margin: 0 !important; padding: 0 !important; }
.step-head small { display: block; font-size: .7rem; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; color: var(--sage); }

/* footer */
.wv-footer { background: var(--forest); color: var(--paper); border-radius: 44px 44px 0 0; margin: 4.5rem -2.4rem 0; padding: 3.2rem 3.4rem 1.6rem; position: relative; overflow: hidden; }
.wv-footer .big { font-family: var(--serif); font-style: italic; font-size: clamp(5rem, 16vw, 15rem); line-height: .8; letter-spacing: -.03em; color: var(--lime); white-space: nowrap; }
.wv-footer .big span { display: inline-block; }
.wv-footer .cols { display: flex; justify-content: space-between; gap: 2rem; flex-wrap: wrap; margin-bottom: 2.4rem; }
.wv-footer h5 { font-family: var(--display); font-size: .7rem; letter-spacing: .2em; text-transform: uppercase; color: rgba(244,243,236,.5); margin: 0 0 .7rem; }
.wv-footer a { display: block; color: var(--paper); text-decoration: none; font-family: var(--display); font-weight: 800; text-transform: uppercase; font-size: 1.05rem; margin: .3rem 0; cursor: pointer; }
.stApp .wv-footer a { color: var(--paper); } .stApp .wv-footer a:hover { color: var(--lime); }
.wv-footer .note { max-width: 26rem; color: rgba(244,243,236,.7); line-height: 1.6; font-size: .92rem; }
.wv-footer .legal { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 1rem; border-top: 1px solid rgba(244,243,236,.15); padding-top: 1rem; margin-top: 1rem; font-size: .8rem; color: rgba(244,243,236,.55); }

/* ============================================================ charts */
.wv-chart { position: relative; }
.wv-skel { position: absolute; inset: 0; display: flex; align-items: flex-end; gap: 3%; padding: 12% 4% 8%; transition: opacity .6s; }
.wv-skel i { flex: 1; border-radius: 12px 12px 4px 4px; background: linear-gradient(90deg, #EEF1E8, #F8FAF3, #EEF1E8); background-size: 200% 100%;
  animation: wvShim 1.3s linear infinite; }
.wv-skel i:nth-child(1) { height: 40%; } .wv-skel i:nth-child(2) { height: 70%; } .wv-skel i:nth-child(3) { height: 55%; }
.wv-skel b { position: absolute; left: 4%; top: 6%; width: 34%; height: 14px; border-radius: 8px; background: #EEF1E8; }
@keyframes wvShim { to { background-position: -200% 0; } }
.wv-chart.ready .wv-skel { opacity: 0; pointer-events: none; }
.wv-chart.failed .wv-skel::after { content: 'Chart library could not load: check your internet connection'; position: absolute; inset: 0; display: grid; place-items: center; font-size: .9rem; color: var(--muted); }
.wv-gd.wv-wipe { animation: wvWipe 1.25s var(--io) both; }
@keyframes wvWipe { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
.wv-gd .modebar { border-radius: 10px; }
[class*="st-key-card-dark"] .wv-skel i, [class*="st-key-card-dark"] .wv-skel b { background: linear-gradient(90deg, #343434, #3d3d3d, #343434); background-size: 200% 100%; }

/* ============================================================ native widgets */
.stButton button, .stDownloadButton button { border-radius: 999px; font-weight: 700; border: 2px solid var(--forest);
  box-shadow: 0 4px 0 var(--forest); transition: transform .25s var(--ease), box-shadow .25s var(--ease); }
.stButton button:hover, .stDownloadButton button:hover { transform: translateY(-2px); box-shadow: 0 6px 0 var(--forest); border-color: var(--forest); color: var(--forest); }
.stButton button:active, .stDownloadButton button:active { transform: translateY(3px); box-shadow: 0 1px 0 var(--forest); }
[data-testid="stSidebar"] .stButton button { border-color: var(--lime); box-shadow: 0 4px 0 var(--lime); background: transparent; color: var(--paper); }
[data-testid="stSidebar"] .stButton button:hover { color: var(--forest); background: var(--lime); box-shadow: 0 6px 0 #8FB84A; }
[data-testid="stExpander"] details { border-radius: 24px; border: 1px solid rgba(27,46,36,.1); background: #fff; overflow: hidden; }
[data-testid="stExpander"] summary { padding: 1rem 1.3rem; }
[data-testid="stExpander"] summary p { font-family: var(--display); font-weight: 800; text-transform: uppercase; letter-spacing: .02em; }
[data-testid="stExpander"] summary:hover { background: #F6FAEC; }
[data-testid="stCode"] pre, .stCode pre { border-radius: 18px !important; }
[data-testid="stDataFrame"] { border-radius: 18px; overflow: hidden; }
.katex { font-size: 1.25em; }
[data-testid="stAlert"] { border-radius: 18px; }

/* sidebar */
[data-testid="stSidebar"] h2 { font-family: var(--display) !important; font-stretch: 115%; text-transform: uppercase; font-weight: 900 !important;
  letter-spacing: .01em; color: var(--lime) !important; font-size: 1.25rem !important; }
[data-testid="stSidebar"] h3 { font-family: var(--display) !important; text-transform: uppercase; font-size: .85rem !important; letter-spacing: .14em; color: rgba(244,243,236,.65) !important; }
[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stSidebar"] [data-testid="stLayoutWrapper"] { border-radius: 20px; }
.sb-brand { display: flex; align-items: center; gap: .7rem; padding: .2rem 0 1rem; border-bottom: 1px solid rgba(244,243,236,.12); margin-bottom: .3rem; }
.sb-brand .wv-logo { background: var(--lime); color: var(--forest); } .sb-brand .wv-logo .glyph { background: var(--forest); }
.sb-brand .wv-logo .glyph path { stroke: var(--lime); } .sb-brand .wv-logo sup { color: var(--forest); }
.sb-tag { font-family: var(--display); font-size: .64rem; font-weight: 800; letter-spacing: .2em; color: rgba(244,243,236,.55); text-transform: uppercase; line-height: 1.4; }

/* calm mode + reduced motion */
html.wv-calm .wv-cursor, html.wv-calm .wv-curtain { display: none; }
html.wv-calm [data-rv="1"] { transition: opacity .4s ease !important; transform: none !important; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
  .wv-cursor, .wv-curtain, .wv-loader { display: none !important; }
}

/* responsive */
@media (max-width: 1100px) {
  .wv-hero .grid { grid-template-columns: 1fr; } .hv { min-height: 340px; }
  .pcards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .wv-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"] { padding: .6rem 1rem 0; }
  .wv-hero { padding: 2.2rem 1.4rem 0; border-radius: 30px; } .wv-marquee { margin: 2rem -1.4rem 0; }
  .pcards, .wv-stats { grid-template-columns: 1fr; } .wv-footer { margin: 3rem -1rem 0; padding: 2.4rem 1.4rem 1.2rem; }
  .sec .num { font-size: 3rem; }
}
"""
