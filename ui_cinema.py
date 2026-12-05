"""Cinematic layer of the stylesheet: film grain, aurora light, opening titles, page curtain, cursor,
chapter rail, scroll story, scroll-linked text, spotlight lighting, chart beams and accessibility states.
Appended after ui_css.CSS, so rules here win when both style the same thing."""

CINEMA = r"""
/* ============================================================ atmosphere: dot grid, drifting aurora, grain, vignette */
.stApp { background: transparent !important; isolation: isolate; }
.stApp::before { content: ''; position: fixed; inset: 0; z-index: -2; pointer-events: none;
  background: radial-gradient(rgba(27,46,36,.075) 1px, transparent 1.2px) 0 0/24px 24px, var(--paper); }
.stApp::after { content: ''; position: fixed; inset: -20%; z-index: -1; pointer-events: none; opacity: .75;
  background: radial-gradient(38% 32% at 20% 30%, rgba(212,245,154,.55), transparent 70%),
              radial-gradient(30% 28% at 80% 70%, rgba(185,162,232,.22), transparent 70%),
              radial-gradient(34% 30% at 70% 15%, rgba(95,122,87,.16), transparent 70%);
  animation: wvAurora 26s ease-in-out infinite alternate; }
@keyframes wvAurora { 0% { transform: translate3d(0,0,0) rotate(0deg); } 50% { transform: translate3d(4%, -3%, 0) rotate(6deg); }
  100% { transform: translate3d(-4%, 3%, 0) rotate(-5deg); } }
.wv-vignette { position: fixed; inset: 0; z-index: 999980; pointer-events: none;
  background: radial-gradient(120% 90% at 50% 45%, transparent 62%, rgba(20,36,27,.10) 100%); }
.wv-grain { position: fixed; inset: -60%; z-index: 999981; pointer-events: none; opacity: .055; mix-blend-mode: multiply;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  animation: wvGrain .9s steps(6) infinite; }
@keyframes wvGrain { 0% { transform: translate(0,0); } 20% { transform: translate(-4%,3%); } 40% { transform: translate(3%,-5%); }
  60% { transform: translate(-6%,-2%); } 80% { transform: translate(5%,4%); } 100% { transform: translate(-2%,6%); } }
.wv-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }

/* ============================================================ cursor: lagging ring with labels + precise dot */
.wv-cursor, .wv-dot { position: fixed; left: 0; top: 0; z-index: 1000001; pointer-events: none; display: none; will-change: transform; }
.wv-cursor { width: 38px; height: 38px; border-radius: 50%; border: 1.5px solid var(--forest); display: none;
  transition: background .3s, border-color .3s; }
.wv-cursor .cl { position: absolute; inset: 0; display: grid; place-items: center; font-family: var(--display); font-weight: 800;
  font-size: .32rem; letter-spacing: .12em; text-transform: uppercase; color: var(--forest); opacity: 0; transition: opacity .25s; }
.wv-cursor.lab { background: var(--lime); border-color: var(--lime); box-shadow: 0 10px 30px -10px rgba(20,36,27,.5); }
.wv-cursor.lab .cl { opacity: 1; }
.wv-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--forest); }
@media (pointer: fine) { .wv-cursor { display: block; } .wv-dot { display: block; } }

/* ============================================================ progress bar + chapter rail */
.wv-progress { height: 3px; box-shadow: 0 0 18px rgba(195,238,111,.9); }
.wv-rail { position: fixed; right: 18px; top: 50%; transform: translate(30px, -50%); z-index: 999985; display: flex; flex-direction: column;
  gap: 10px; opacity: 0; pointer-events: none; transition: opacity .5s, transform .7s var(--ease); }
.wv-rail.show { opacity: 1; pointer-events: auto; transform: translate(0, -50%); }
.wv-rail button { all: unset; cursor: pointer; position: relative; width: 12px; height: 12px; border-radius: 50%; display: block;
  background: rgba(27,46,36,.18); transition: background .3s, transform .4s var(--ease); }
.wv-rail button::after { content: ''; position: absolute; inset: -8px; }
.wv-rail button.on { background: var(--forest); transform: scale(1.35); box-shadow: 0 0 0 4px var(--lime); }
.wv-rail button span { position: absolute; right: 22px; top: 50%; transform: translate(10px, -50%); white-space: nowrap; opacity: 0;
  font-family: var(--display); font-weight: 800; font-size: .66rem; letter-spacing: .14em; text-transform: uppercase;
  background: var(--forest); color: var(--lime); padding: .3rem .6rem; border-radius: 999px; transition: opacity .3s, transform .4s var(--ease); pointer-events: none; }
.wv-rail button:hover span, .wv-rail button:focus-visible span, .wv-rail button.on span { opacity: 1; transform: translate(0, -50%); }
.wv-rail button.on:not(:hover):not(:focus-visible) span { opacity: 0; }

/* ============================================================ page curtain: letterbox + three wipes + letter cascade */
.wv-curtain { position: fixed; inset: 0; z-index: 1000003; pointer-events: none; overflow: hidden; }
.wv-curtain .c1, .wv-curtain .c2, .wv-curtain .c3 { position: absolute; inset: 0; transform: translateY(105%); }
.wv-curtain .c1 { background: var(--lime); } .wv-curtain .c2 { background: var(--sage); }
.wv-curtain .c3 { background: var(--forest); display: flex; align-items: center; justify-content: center; }
.wv-curtain .lb { position: absolute; left: 0; right: 0; height: 0; background: #0E1A13; z-index: 3; transition: height .5s var(--io); }
.wv-curtain .lb.t { top: 0; } .wv-curtain .lb.b { bottom: 0; }
.wv-curtain .ct { text-align: center; }
.wv-curtain .ck { display: block; font-family: var(--display); font-weight: 800; font-size: .8rem; letter-spacing: .4em; color: rgba(244,243,236,.55);
  margin-bottom: 1rem; opacity: 0; }
.wv-curtain .cn { display: block; overflow: hidden; font-family: var(--display); font-stretch: 122%; font-weight: 900; text-transform: uppercase;
  font-size: clamp(2.4rem, 6.6vw, 6.4rem); line-height: .95; color: var(--lime); padding: .05em 0; white-space: nowrap; max-width: 94vw; }
.wv-curtain .cn span { display: inline-block; transform: translateY(115%) rotate(8deg); }
.wv-curtain .cl2 { display: block; width: 0; height: 3px; margin: 1.2rem auto 0; background: var(--lime); }
.wv-curtain.cover { pointer-events: auto; }
.wv-curtain.cover .lb, .wv-curtain.sweep .lb { height: 8vh; }
.wv-curtain.cover .c1 { animation: cIn .6s var(--io) forwards; }
.wv-curtain.cover .c2 { animation: cIn .6s var(--io) .07s forwards; }
.wv-curtain.cover .c3 { animation: cIn .6s var(--io) .14s forwards; }
.wv-curtain.cover .ck { animation: ctIn .5s var(--ease) .5s forwards; }
.wv-curtain.cover .cn span { animation: wvLetter .8s var(--ease) forwards; animation-delay: calc(.48s + var(--i) * 32ms); }
.wv-curtain.cover .cl2 { animation: wvLine 1.6s var(--io) .6s forwards; }
.wv-curtain.reveal .c1, .wv-curtain.reveal .c2, .wv-curtain.reveal .c3 { transform: none; }
.wv-curtain.reveal .c3 { animation: cOut .8s var(--io) forwards; }
.wv-curtain.reveal .c2 { animation: cOut .8s var(--io) .08s forwards; }
.wv-curtain.reveal .c1 { animation: cOut .8s var(--io) .16s forwards; }
.wv-curtain.reveal .ck { opacity: 1; animation: ctOut .3s ease forwards; }
.wv-curtain.reveal .cn span { transform: none; animation: wvLetterOut .45s var(--io) forwards; animation-delay: calc(var(--i) * 18ms); }
.wv-curtain.reveal .cl2 { width: 240px; }
.wv-curtain.sweep .c1 { animation: cSweep 1.6s var(--io) forwards; }
.wv-curtain.sweep .c2 { animation: cSweep 1.6s var(--io) .06s forwards; }
.wv-curtain.sweep .c3 { animation: cSweep 1.6s var(--io) .12s forwards; }
.wv-curtain.sweep .ck { animation: ctSweep 1.6s var(--ease) forwards; }
.wv-curtain.sweep .cn span { animation: wvLetterSweep 1.6s var(--ease) forwards; animation-delay: calc(var(--i) * 22ms); }
@keyframes cIn { from { transform: translateY(105%); } to { transform: translateY(0); } }
@keyframes cOut { from { transform: translateY(0); } to { transform: translateY(-105%); } }
@keyframes ctIn { to { opacity: 1; } }
@keyframes ctOut { to { opacity: 0; } }
@keyframes cSweep { 0% { transform: translateY(105%); } 40%, 60% { transform: translateY(0); } 100% { transform: translateY(-105%); } }
@keyframes ctSweep { 0%, 30% { opacity: 0; } 45%, 62% { opacity: 1; } 78%, 100% { opacity: 0; } }
@keyframes wvLetter { to { transform: none; } }
@keyframes wvLetterOut { to { transform: translateY(-115%) rotate(-6deg); } }
@keyframes wvLetterSweep { 0%, 25% { transform: translateY(115%) rotate(8deg); } 42%, 60% { transform: none; } 78%, 100% { transform: translateY(-115%) rotate(-6deg); } }
@keyframes wvLine { from { width: 0; } to { width: 240px; } }

/* ============================================================ opening titles */
.wv-loader { position: fixed; inset: 0; z-index: 1000004; display: grid; place-items: center; pointer-events: none; }
.wv-loader .half { position: absolute; left: 0; right: 0; height: 50.5%; background: var(--forest); transition: transform 1.25s var(--io) .25s; }
.wv-loader .half.top { top: 0; } .wv-loader .half.bot { bottom: 0; }
.wv-loader .lb { position: absolute; left: 0; right: 0; height: 9vh; background: #0E1A13; z-index: 2; transition: transform 1s var(--io); }
.wv-loader .lb.t { top: 0; } .wv-loader .lb.b { bottom: 0; }
.wv-loader .ld-in { position: relative; z-index: 3; text-align: center; color: var(--paper); width: min(80vw, 640px); transition: opacity .5s, transform .8s var(--io), filter .6s; }
.wv-loader .ld-kick { font-family: var(--display); font-weight: 700; font-size: .7rem; letter-spacing: .4em; text-transform: uppercase;
  color: rgba(244,243,236,.5); opacity: 0; animation: ctIn .8s ease .1s forwards; }
.wv-loader .ld-word { font-family: var(--serif); font-size: clamp(4.5rem, 13vw, 10rem); line-height: .9; margin: .6rem 0 .2rem; }
.wv-loader .ld-word i span { display: inline-block; opacity: 0; transform: translateY(40%) scale(.9); filter: blur(14px);
  animation: wvFocus 1.1s var(--ease) forwards; animation-delay: calc(.2s + var(--i) * 70ms); }
@keyframes wvFocus { to { opacity: 1; transform: none; filter: blur(0); } }
.wv-loader .ld-word sup { font-family: var(--display); font-size: .9rem; font-weight: 800; letter-spacing: .25em; color: var(--lime); vertical-align: top; }
.wv-loader .ld-wave { width: 100%; height: 60px; overflow: visible; }
.wv-loader .ld-wave path { fill: none; stroke: var(--lime); stroke-width: 2.5; stroke-dasharray: 1 1; stroke-dashoffset: 1;
  animation: wvDash 1.6s var(--io) .3s forwards; filter: drop-shadow(0 0 8px rgba(195,238,111,.8)); }
@keyframes wvDash { to { stroke-dashoffset: 0; } }
.wv-loader .ld-row { display: flex; justify-content: space-between; align-items: baseline; margin-top: .6rem; }
.wv-loader .ld-cap { font-family: var(--display); font-size: .7rem; font-weight: 700; letter-spacing: .32em; text-transform: uppercase; color: rgba(244,243,236,.55); }
.wv-loader .ld-num { font-family: var(--display); font-weight: 900; font-stretch: 120%; font-size: 1.6rem; color: var(--lime); font-variant-numeric: tabular-nums; }
.wv-loader.out .ld-in { opacity: 0; transform: scale(1.08); filter: blur(10px); }
.wv-loader.out .half.top { transform: translateY(-101%); } .wv-loader.out .half.bot { transform: translateY(101%); }
.wv-loader.out .lb.t { transform: translateY(-100%); } .wv-loader.out .lb.b { transform: translateY(100%); }

/* ============================================================ page entrance: 3D unfold */
[class*="st-key-pg-"] { animation: wvUnfold 1.3s var(--ease) both; transform-origin: 50% 0; }
@keyframes wvUnfold { from { opacity: 0; transform: perspective(1600px) rotateX(9deg) translateY(90px) scale(.965); filter: blur(10px); }
  to { opacity: 1; transform: none; filter: none; } }

/* ============================================================ hero: living canvas, focus-pull headline, depth */
.wv-hero canvas.hero-canvas { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none; }
.wv-hero::after { content: ''; position: absolute; inset: 0; background: var(--forest); opacity: var(--dim, 0); pointer-events: none; z-index: 4; border-radius: inherit; }
.wv-hero .wi { filter: blur(12px); animation-name: wvWordFocus; }
@keyframes wvWordFocus { to { transform: none; filter: blur(0); } }
html.wv-motion .wv-reveal .wi { filter: blur(10px); }
html.wv-motion .wv-reveal.in .wi { animation-name: wvWordFocus; }
.wv-h1 .w:hover .wi { color: var(--sage); transition: color .3s; }
.hv-card { transition: box-shadow .5s; }
.hv-chart .ln { filter: drop-shadow(0 6px 8px rgba(27,46,36,.25)); }
.hero-badge { position: absolute; right: 2.2rem; top: 2rem; z-index: 3; width: 112px; height: 112px; }
.hero-badge svg { width: 100%; height: 100%; animation: wvSpin 18s linear infinite; }
.hero-badge text { font-family: var(--display); font-weight: 800; font-size: 10.5px; letter-spacing: 3.2px; fill: var(--forest); text-transform: uppercase; }
.hero-badge .core { position: absolute; inset: 34px; border-radius: 50%; background: var(--forest); color: var(--lime); display: grid; place-items: center; font-size: 1.2rem; }

/* buttons in HTML blocks are real button elements (keyboard + screen readers) */
button.btn, button.pcard, button.wv-logo, .wv-footer button { font: inherit; text-align: inherit; cursor: pointer; }
button.btn { background-clip: padding-box; }
button.pcard { border: 0; width: 100%; color: inherit; }
button.wv-logo { border: 0; }
.wv-footer .links button { all: unset; display: block; cursor: pointer; color: var(--paper); font-family: var(--display); font-weight: 800;
  text-transform: uppercase; font-size: 1.05rem; margin: .3rem 0; transition: color .3s, transform .4s var(--ease); }
.wv-footer .links button:hover { color: var(--lime); transform: translateX(6px); }
.wv-footer .top { all: unset; cursor: pointer; position: absolute; right: 3rem; bottom: 6.5rem; z-index: 2; width: 84px; height: 84px; border-radius: 50%;
  background: var(--lime); color: var(--forest); display: grid; place-items: center; font-size: 1.6rem; transition: transform .4s var(--ease); }
.wv-footer .top:hover { transform: rotate(-45deg) scale(1.06); }

/* keyboard focus */
:focus-visible { outline: 3px solid var(--forest) !important; outline-offset: 3px !important; border-radius: 12px; }
[data-testid="stSidebar"] :focus-visible, .band :focus-visible, .wv-footer :focus-visible, [class*="st-key-card-dark"] :focus-visible { outline-color: var(--lime) !important; }
.btn:focus-visible, .pcard:focus-visible { box-shadow: 0 0 0 4px var(--lime), 0 6px 0 var(--forest); }

/* ============================================================ section heads: number fills, words ink in as you scroll */
.sec .num { background: linear-gradient(to top, var(--lime2) calc(clamp(0, (var(--p, 1) - .12) * 2.6, 1) * 100%), transparent 0);
  -webkit-background-clip: text; background-clip: text; }
.sec .num { transform: translateY(calc((.5 - var(--p, .5)) * 40px)); }
.sec p .sw { opacity: clamp(.18, calc((var(--p, 1) * 2.3 - var(--k, 0)) * 3), 1); transition: opacity .15s linear; }
.sec.dark .num { background-image: linear-gradient(to top, var(--lime) calc(clamp(0, (var(--p, 1) - .12) * 2.6, 1) * 100%), transparent 0); }

/* ============================================================ cards: cinematic mask reveal + spotlight */
html.wv-motion [class*="st-key-card"][data-rv="1"] { transition: opacity 1s var(--ease), transform 1.3s var(--ease), clip-path 1.3s var(--ease), box-shadow .5s;
  transition-delay: var(--rvd, 0ms); clip-path: inset(-80px -80px -80px -80px round 32px); }
html.wv-motion [class*="st-key-card"][data-rv="1"]:not([data-in]) { opacity: 0; transform: translateY(70px) scale(.95); clip-path: inset(14% 8% 14% 8% round 60px); }
[class*="st-key-card"], .st-card, .pcard, .hv-card, .insight { --mx: 50%; --my: 0%; }
[class*="st-key-card"] { position: relative; }
[class*="st-key-card"]::after { content: ''; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; opacity: 0; transition: opacity .5s;
  background: radial-gradient(420px circle at var(--mx) var(--my), rgba(212,245,154,.28), transparent 60%); }
[class*="st-key-card"]:hover::after { opacity: 1; }
[class*="st-key-card-dark"]::after { background: radial-gradient(420px circle at var(--mx) var(--my), rgba(212,245,154,.10), transparent 60%); }
.st-card::after, .pcard::after { content: ''; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; opacity: 0; transition: opacity .4s;
  background: radial-gradient(260px circle at var(--mx) var(--my), rgba(255,255,255,.35), transparent 60%); }
.st-card:hover::after, .pcard:hover::after { opacity: 1; }
.insight::before { content: ''; position: absolute; inset: 0; pointer-events: none; background: radial-gradient(380px circle at var(--mx) var(--my), rgba(212,245,154,.14), transparent 60%); }

/* stat cards: motion blur while counting */
.st-card .v { display: inline-block; transition: filter .35s, transform .5s var(--ease); }
.st-card.counting .v { filter: blur(1.4px); transform: translateY(-2px) skewX(-4deg); }

/* ============================================================ charts: scanning beam on first draw, pulse on morph */
.wv-chart::after { content: ''; position: absolute; top: 6%; bottom: 8%; left: 0; width: 120px; pointer-events: none; opacity: 0;
  background: linear-gradient(90deg, transparent, rgba(195,238,111,.55) 70%, rgba(255,255,255,.95) 92%, transparent); mix-blend-mode: multiply; border-radius: 40px; }
.wv-chart.beam::after { animation: wvBeam 1.45s var(--io) forwards; }
@keyframes wvBeam { 0% { opacity: 0; transform: translateX(-140px); } 12% { opacity: 1; } 88% { opacity: 1; } 100% { opacity: 0; transform: translateX(calc(100cqw + 40px)); } }
.wv-chart { container-type: inline-size; }
.wv-chart.pulse .wv-gd { animation: wvPulse2 .9s var(--ease); }
@keyframes wvPulse2 { 30% { filter: drop-shadow(0 0 14px rgba(195,238,111,.9)); } }

/* ============================================================ scroll story (pinned) */
.story { position: relative; height: 250vh; margin: 2.4rem 0 1rem; }
.story-stage { position: sticky; top: 5.6rem; height: calc(100vh - 7.2rem); min-height: 520px; background: var(--forest); color: var(--paper); border-radius: 44px;
  overflow: hidden; display: grid; grid-template-columns: .9fr 1.4fr; gap: 2rem; padding: 2.4rem 2.6rem; }
.story-stage .glow { position: absolute; width: 640px; height: 640px; left: calc(var(--p, 0) * 60% - 200px); top: -260px; border-radius: 50%;
  background: radial-gradient(circle, rgba(195,238,111,.28), transparent 65%); pointer-events: none; }
.story-steps { position: relative; z-index: 1; display: flex; flex-direction: column; justify-content: center; gap: .6rem; }
.story-steps .chip { align-self: flex-start; font-family: var(--display); font-weight: 800; font-size: .7rem; letter-spacing: .2em; text-transform: uppercase;
  background: var(--lime); color: var(--forest); border-radius: 999px; padding: .32rem .8rem; }
.story-steps h2 { font-family: var(--display) !important; font-weight: 900 !important; font-stretch: 118%; text-transform: uppercase; color: var(--paper) !important;
  font-size: clamp(1.8rem, 2.8vw, 2.6rem) !important; line-height: 1 !important; margin: .4rem 0 .8rem !important; padding: 0 !important; }
.story-step { display: grid; grid-template-columns: auto 1fr; gap: .9rem; align-items: start; padding: .8rem 1rem; border-radius: 20px;
  opacity: .32; transform: translateX(-10px); transition: opacity .6s var(--ease), transform .6s var(--ease), background .6s; }
.story-step .n { font-family: var(--display); font-weight: 900; font-stretch: 120%; font-size: 1.6rem; color: transparent; -webkit-text-stroke: 1.2px var(--lime); line-height: 1; }
.story-step b { display: block; font-family: var(--display); font-weight: 850; text-transform: uppercase; letter-spacing: .02em; font-size: 1.02rem; }
.story-step span.f { font-family: var(--serif); font-style: italic; font-size: 1.15rem; text-transform: none; letter-spacing: 0; color: var(--lime); margin-left: .35rem; }
.story-step p { margin: .25rem 0 0; font-size: .9rem; line-height: 1.5; color: rgba(244,243,236,.75); }
.story[data-step="0"] .story-step.s0, .story[data-step="1"] .story-step.s1, .story[data-step="2"] .story-step.s2, .story[data-step="3"] .story-step.s3 {
  opacity: 1; transform: none; background: rgba(244,243,236,.06); }
.story[data-step="0"] .story-step.s0 .n, .story[data-step="1"] .story-step.s1 .n, .story[data-step="2"] .story-step.s2 .n, .story[data-step="3"] .story-step.s3 .n { color: var(--lime); }
.story-plot { position: relative; z-index: 1; background: rgba(244,243,236,.04); border: 1px solid rgba(244,243,236,.08); border-radius: 30px; padding: 1rem; display: flex; flex-direction: column; }
.story-plot svg { flex: 1; width: 100%; min-height: 0; overflow: visible; }
.story-plot .gl line { stroke: rgba(244,243,236,.07); }
.story-plot path { fill: none; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1 1; }
/* no vector-effect here: non-scaling-stroke measures dashes in screen pixels, which breaks the pathLength=1 draw */
.story-plot .l1 { stroke: var(--lime); stroke-width: 2.4; stroke-dashoffset: calc(1 - clamp(0, (var(--p, 1) - .02) / .2, 1)); }
.story-plot .l2 { stroke: var(--lav); stroke-width: 2.4; stroke-dashoffset: calc(1 - clamp(0, (var(--p, 1) - .27) / .2, 1)); }
.story-plot .l3 { stroke: var(--coral); stroke-width: 1.4; stroke-dashoffset: calc(1 - clamp(0, (var(--p, 1) - .52) / .2, 1)); }
.story-plot .l4 { stroke: #fff; stroke-width: 2.8; stroke-dashoffset: calc(1 - clamp(0, (var(--p, 1) - .76) / .2, 1)); filter: drop-shadow(0 0 10px rgba(212,245,154,.7)); }
.story-plot .l1, .story-plot .l2, .story-plot .l3 { opacity: calc(1 - clamp(0, (var(--p, 0) - .76) / .2, 1) * .72); }
.story-legend { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .7rem; }
.story-legend span { font-family: var(--display); font-weight: 800; font-size: .66rem; letter-spacing: .12em; text-transform: uppercase; padding: .32rem .7rem;
  border-radius: 999px; background: rgba(244,243,236,.07); color: rgba(244,243,236,.5); transition: background .5s, color .5s; }
.story-legend i { display: inline-block; width: 10px; height: 3px; border-radius: 3px; margin-right: .4rem; vertical-align: middle; }
.story[data-step="0"] .story-legend .k0, .story[data-step="1"] .story-legend .k1, .story[data-step="2"] .story-legend .k2, .story[data-step="3"] .story-legend span {
  background: rgba(212,245,154,.16); color: var(--paper); }
.story-cue { position: absolute; left: 2.6rem; bottom: 1.4rem; z-index: 1; font-family: var(--display); font-weight: 700; font-size: .66rem; letter-spacing: .25em;
  text-transform: uppercase; color: rgba(244,243,236,.45); }
.story-cue b { display: inline-block; width: 120px; height: 3px; margin-left: .7rem; vertical-align: middle; border-radius: 3px;
  background: linear-gradient(90deg, var(--lime) calc(var(--p, 0) * 100%), rgba(244,243,236,.15) 0); }

/* marquee: second row runs the other way in outline type */
.wv-marquee .mq.rev { animation-direction: reverse; animation-duration: 40s; margin-top: .5rem; }
.wv-marquee .mq.rev span { color: transparent; -webkit-text-stroke: 1px rgba(212,245,154,.6); }
.wv-marquee .mq.rev span i, .wv-marquee .mq.rev span em { -webkit-text-stroke: 0; color: rgba(244,243,236,.4); }

/* ============================================================ calm mode pauses everything that loops (WCAG 2.2.2) */
html.wv-calm .wv-cursor, html.wv-calm .wv-dot, html.wv-calm .wv-curtain, html.wv-calm .wv-grain, html.wv-calm .wv-loader { display: none !important; }
html.wv-calm .wv-marquee .mq, html.wv-calm .rot-track, html.wv-calm .flow, html.wv-calm .scan, html.wv-calm .hero-badge svg, html.wv-calm .fl-in,
html.wv-calm .stApp::after, html.wv-calm .insight .ic, html.wv-calm .band .glow, html.wv-calm .wv-logo .glyph path { animation-play-state: paused !important; }
html.wv-calm [class*="st-key-pg-"] { animation-duration: .3s; }
html.wv-calm .sec p .sw { opacity: 1; }
html.wv-calm [class*="st-key-card"][data-rv="1"] { clip-path: none !important; }
html.wv-calm .wv-hero .wi, html.wv-calm .wv-reveal .wi { filter: none !important; }
@media (prefers-reduced-motion: reduce) { .wv-cursor, .wv-dot, .wv-grain, .wv-rail { display: none !important; } .story { height: auto; } .story-stage { position: relative; }
  .story-plot path { stroke-dashoffset: 0 !important; } }
@media (max-width: 1100px) { .story-stage { grid-template-columns: 1fr; overflow-y: auto; } .hero-badge { display: none; } .wv-rail { display: none; } }
"""
