"""Slide renderer: draw(scene_id, k, p) -> PIL image (1920x1080).
k = current beat index; p in [0,1] = animation progress of elements added in beat k."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
F = "/usr/share/fonts/truetype/"
_fc = {}
def font(size, bold=False, mono=False, italic=False):
    key = (size, bold, mono, italic)
    if key not in _fc:
        if mono:
            path = F + "jetbrains-mono/JetBrainsMono-" + ("Bold" if bold else "Regular") + ".ttf"
        else:
            path = F + "lato/Lato-" + ("Bold" if bold else ("Italic" if italic else "Regular")) + ".ttf"
        _fc[key] = ImageFont.truetype(path, size)
    return _fc[key]

BG = (14, 23, 38); PANEL = (24, 36, 58); PANEL2 = (32, 47, 74); LINE = (60, 78, 108)
TXT = (232, 238, 247); MUTED = (154, 168, 189)
AAO = (120, 134, 156); AAON = (242, 184, 75); DCS1 = (60, 200, 180); DCSC = (91, 155, 255)
RED = (255, 93, 93); ORANGE = (255, 159, 67); GREEN = (76, 214, 138); PURPLE = (190, 120, 255)

SCENE_ORDER = ["title", "problem", "propagate", "bench", "numbering", "dcs", "clean",
               "cascade", "cascres", "carr", "why", "limits", "takeaways"]

def mix(c, a, bg=BG):
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))

def vis(beat, k, p):
    """Visibility factor of an element introduced at `beat`."""
    if beat < k: return 1.0
    if beat == k: return p
    return 0.0

# ---------- primitives ----------
def text(d, xy, s, size=40, color=TXT, bold=False, mono=False, italic=False, anchor="la"):
    f = font(size, bold, mono, italic)
    if any(c in s for c in "✓✗"):
        f = ImageFont.truetype(F + "dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf", int(size * 0.92))
    d.text(xy, s, font=f, fill=color, anchor=anchor)

def wrap(s, size, width, bold=False, mono=False):
    f = font(size, bold, mono); words = s.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def para(d, xy, s, size=40, width=800, color=TXT, bold=False, lh=1.35, mono=False):
    x, y = xy
    for ln in wrap(s, size, width, bold, mono):
        text(d, (x, y), ln, size, color, bold, mono); y += int(size * lh)
    return y

def box(d, xy, fill=PANEL, outline=None, r=18, w=3):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)

def arrow(d, a, b, color=MUTED, w=5, head=18):
    import math
    d.line([a, b], fill=color, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p1 = (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45))
    p2 = (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))
    d.polygon([b, p1, p2], fill=color)

def base(title, sid):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):  # soft vertical gradient
        a = y / H
        d.line([(0, y), (W, y)], fill=(int(14 + 6 * a), int(23 + 8 * a), int(38 + 14 * a)))
    if title:
        text(d, (110, 70), title, 58, TXT, bold=True)
        d.rounded_rectangle((110, 152, 230, 160), radius=4, fill=DCSC)
    # footer
    text(d, (110, 1020), "Distracted by the Last Error?  ·  Scored candidates for failure attribution", 24, MUTED)
    if sid in SCENE_ORDER:
        i = SCENE_ORDER.index(sid); n = len(SCENE_ORDER)
        for j in range(n):
            x = W - 110 - (n - 1 - j) * 30
            d.ellipse((x - 7, 1025, x + 7, 1039), fill=DCSC if j == i else (LINE if j > i else (70, 110, 180)))
    return im, d

def bars(d, x0, y0, w, h, groups, series, p_of, ymax=60, ylabel="", fmt="{:.1f}", gap=0.28, show_axis=True,
         label_size=30, val_size=28, hlines=()):
    """groups: list of group labels; series: list of (name, color, values, beat). p_of(beat)->vis."""
    if show_axis:
        for t in range(0, ymax + 1, 10 if ymax <= 60 else 20):
            yy = y0 + h - h * t / ymax
            d.line([(x0, yy), (x0 + w, yy)], fill=(40, 55, 80), width=1)
            text(d, (x0 - 14, yy), str(t), 22, MUTED, anchor="rm")
        if ylabel: text(d, (x0, y0 - 46), ylabel, 26, MUTED)
    for val, col, lab in hlines:
        yy = y0 + h - h * val / ymax
        for xx in range(int(x0), int(x0 + w), 24):
            d.line([(xx, yy), (xx + 12, yy)], fill=col, width=3)
        text(d, (x0 + w + 10, yy), lab, 22, col, anchor="lm")
    gw = w / len(groups); ns = len(series)
    bw = gw * (1 - gap) / ns
    for gi, g in enumerate(groups):
        gx = x0 + gi * gw + gw * gap / 2
        text(d, (x0 + gi * gw + gw / 2, y0 + h + 18), g, label_size, TXT, bold=True, anchor="ma")
        for si, (name, col, vals, beat) in enumerate(series):
            v = vals[gi]; a = p_of(beat)
            if a <= 0 or v is None: continue
            bh = h * v / ymax * ease(a)
            bx = gx + si * bw
            d.rounded_rectangle((bx + 4, y0 + h - bh, bx + bw - 4, y0 + h), radius=6, fill=mix(col, min(1, a * 1.5)))
            if a > 0.85:
                text(d, (bx + bw / 2, y0 + h - bh - 8), fmt.format(v), val_size, mix(TXT, (a - .85) / .15), bold=True, anchor="mb")

def legend(d, x, y, items, size=28):
    for name, col in items:
        d.rounded_rectangle((x, y + 4, x + 26, y + 30), radius=5, fill=col)
        text(d, (x + 38, y), name, size, TXT); x += 38 + font(size).getlength(name) + 48

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def fade(d, beat, k, p, fn):
    a = vis(beat, k, p)
    if a > 0: fn(a)

# ---------- scenes ----------
def s_title(d, k, p):
    text(d, (W // 2, 300), "Distracted by the Last Error?", 92, TXT, bold=True, anchor="mm")
    text(d, (W // 2, 410), "Scored Candidates for Failure Attribution", 54, DCSC, anchor="mm")
    text(d, (W // 2, 480), "in Multi-Agent LLM Logs", 54, DCSC, anchor="mm")
    text(d, (W // 2, 580), "M. U. Farooq  ·  FAST-NUCES  ·  ACL Rolling Review short paper", 32, MUTED, anchor="mm")
    def agenda(a):
        items = ["The problem", "Benchmark", "Numbering control", "DCS method", "CARMA-Cascade", "A negative result"]
        x = 190; y = 720
        for i, it in enumerate(items):
            aa = max(0, min(1, a * 2.2 - i * 0.22))
            if aa <= 0: continue
            wdt = font(30, True).getlength(it) + 56
            box(d, (x, y, x + wdt, y + 66), fill=mix(PANEL2, aa), outline=mix(DCSC, aa), r=33, w=2)
            text(d, (x + wdt / 2, y + 33), it, 30, mix(TXT, aa), bold=True, anchor="mm")
            x += wdt + 22
    fade(d, 1, k, p, agenda)

AGENTS = [("Orchestrator", (91, 155, 255)), ("WebSurfer", (60, 200, 180)), ("Assistant", (242, 184, 75)), ("Coder", (190, 120, 255))]
def s_problem(d, k, p):
    def team(a):
        xs = [300, 720, 1140, 1560]
        for i, (n, c) in enumerate(AGENTS):
            x = xs[i]
            d.ellipse((x - 70, 250 - 70, x + 70, 250 + 70), fill=mix(c, a * .35), outline=mix(c, a), width=5)
            text(d, (x, 250), n[0], 64, mix(TXT, a), bold=True, anchor="mm")
            text(d, (x, 350), n, 32, mix(TXT, a), anchor="ma")
            if i < 3: arrow(d, (x + 90, 250), (xs[i + 1] - 90, 250), mix(MUTED, a))
        text(d, (W // 2, 430), "agents exchange long messages: plans, searches, code, results", 30, mix(MUTED, a), anchor="ma")
    fade(d, 0, k, p, team)
    def fail(a):
        box(d, (300, 520, 900, 760), fill=mix(PANEL, a), outline=mix(RED, a))
        text(d, (600, 590), "✗  Task failed", 52, mix(RED, a), bold=True, anchor="mm")
        text(d, (600, 670), "Which agent?  Which step?", 40, mix(TXT, a), anchor="mm")
    fade(d, 1, k, p, fail)
    def judge(a):
        box(d, (1020, 520, 1620, 760), fill=mix(PANEL, a), outline=mix(DCSC, a))
        text(d, (1320, 575), "LLM judge reads the whole log", 34, mix(TXT, a), bold=True, anchor="mm")
        text(d, (1320, 640), "→  decisive step t*", 40, mix(DCSC, a), bold=True, anchor="mm")
        text(d, (1320, 705), "earliest mistake whose fix would", 28, mix(MUTED, a), anchor="mm")
        text(d, (1320, 740), "most likely have saved the run", 28, mix(MUTED, a), anchor="mm")
        arrow(d, (910, 640), (1010, 640), mix(MUTED, a))
    fade(d, 2, k, p, judge)

LOG = [("Orchestrator", "Plan: find the 2019 population, then compute growth"),
       ("WebSurfer", "Searching the census site ..."),
       ("WebSurfer", "Population in 2019: 48,200"),
       ("Orchestrator", "Next: compute the growth rate"),
       ("Assistant", "Growth = (48,200 - 40,100) / 40,100 = 20.2%"),
       ("Assistant", "Final answer: 20.2%"),
       ("Orchestrator", "Task complete")]
def draw_log(d, x, y, states, a=1.0, w=1100, rowh=92, numbered=True, size=30):
    for i, (ag, msg) in enumerate(LOG):
        st = states.get(i)
        col = {"origin": RED, "prop": ORANGE, "planted": PURPLE}.get(st, LINE)
        fill = mix({"origin": (70, 30, 40), "prop": (70, 50, 30), "planted": (55, 35, 80)}.get(st, PANEL), a)
        yy = y + i * rowh
        box(d, (x, yy, x + w, yy + rowh - 14), fill=fill, outline=mix(col, a), r=12, w=3 if st else 2)
        lab = f"[{i}] " if numbered else ""
        text(d, (x + 22, yy + (rowh - 14) / 2), f"{lab}{ag}:", size, mix(MUTED, a), bold=True, anchor="lm")
        off = font(size, True).getlength(f"{lab}{ag}:") + 36
        text(d, (x + 22 + off, yy + (rowh - 14) / 2), msg, size, mix(TXT, a), anchor="lm")

def s_propagate(d, k, p):
    states = {}
    if k >= 0: states[2] = "origin"
    if k >= 1: states[4] = "prop"; states[5] = "prop"
    x0, y0 = 110, 220
    draw_log(d, x0, y0, states, w=1150)
    text(d, (x0, y0 + 7 * 92 + 6), "illustrative example", 24, MUTED, italic=True)
    def lab_o(a):
        text(d, (1300, y0 + 2 * 92 + 38), "wrong number copied", 32, mix(RED, a), bold=True, anchor="lm")
    fade(d, 0, k, p, lab_o)
    def lab_p(a):
        text(d, (1300, y0 + 4 * 92 + 38), "uses it  (propagated)", 32, mix(ORANGE, a), bold=True, anchor="lm")
        text(d, (1300, y0 + 5 * 92 + 38), "reports it  (propagated)", 32, mix(ORANGE, a), bold=True, anchor="lm")
    fade(d, 1, k, p, lab_p)
    def verdict(a):
        text(d, (1300, y0 + 2 * 92 + 80), "✓ decisive step (gold)", 30, mix(GREEN, a), bold=True, anchor="lm")
        text(d, (1300, y0 + 5 * 92 + 80), "✗ a distracted judge picks this", 30, mix(RED, a), bold=True, anchor="lm")
    fade(d, 2, k, p, verdict)
    def q(a):
        box(d, (1300, 230, 1810, 400), fill=mix(PANEL2, a), outline=mix(DCSC, a))
        para(d, (1330, 255), "How often are judges distracted by later errors?", 32, 460, mix(TXT, a), bold=True)
    fade(d, 3, k, p, q)

def stat(d, xy, big, small, col, a, w=520, h=240):
    x, y = xy
    box(d, (x, y, x + w, y + h), fill=mix(PANEL, a), outline=mix(col, a))
    text(d, (x + 36, y + 30), big, 76, mix(col, a), bold=True)
    para(d, (x + 36, y + 125), small, 30, w - 60, mix(TXT, a))

def s_bench(d, k, p):
    fade(d, 0, k, p, lambda a: stat(d, (110, 230), "126", "algorithm-generated logs · mean 8.7 steps", DCSC, a))
    fade(d, 0, k, p, lambda a: stat(d, (680, 230), "58", "hand-crafted logs · much longer", DCS1, a))
    fade(d, 0, k, p, lambda a: text(d, (110, 485), "Who&When benchmark", 28, mix(MUTED, a), italic=True))
    def metric(a):
        box(d, (1250, 230, 1810, 470), fill=mix(PANEL, a), outline=mix(AAON, a))
        text(d, (1280, 260), "Metric", 30, mix(MUTED, a))
        para(d, (1280, 305), "strict step accuracy: name exactly the decisive step", 34, 500, mix(TXT, a), bold=True)
    fade(d, 1, k, p, metric)
    def baseline(a):
        box(d, (110, 520, 1810, 700), fill=mix(PANEL, a), outline=mix(AAO, a))
        text(d, (150, 550), "Baseline: All-at-Once (AAO), official prompt", 38, mix(TXT, a), bold=True)
        text(d, (150, 610), "1 call · whole log in the prompt", 32, mix(MUTED, a))
        text(d, (1000, 610), "always step 0: 15.9%    ·    random step: 12.0%", 32, mix(AAON, a))
    fade(d, 2, k, p, baseline)
    def judges(a):
        text(d, (110, 760), "Judges (one run each)", 30, mix(MUTED, a))
        x = 110
        for n, c in [("GPT-5.4-mini  (OpenAI API)", DCSC), ("Ministral-14B", DCS1), ("Mistral-Nemo-12B", AAON)]:
            wd = font(34, True).getlength(n) + 60
            box(d, (x, 810, x + wd, 890), fill=mix(PANEL2, a), outline=mix(c, a), r=40)
            text(d, (x + wd / 2, 850), n, 34, mix(TXT, a), bold=True, anchor="mm"); x += wd + 30
    fade(d, 3, k, p, judges)

def s_numbering(d, k, p):
    if k <= 1:
        a0 = 1.0 if k > 0 else p
        box(d, (110, 220, 940, 820), fill=PANEL, outline=LINE)
        text(d, (140, 245), "Official prompt: no step numbers", 32, AAO, bold=True)
        y = 310
        for ag, msg in LOG[:6]:
            text(d, (140, y), f"{ag}: {msg[:30]}{'...' if len(msg) > 30 else ''}", 25, TXT, mono=True); y += 80
        def right(a):
            box(d, (980, 220, 1810, 820), fill=mix(PANEL, a), outline=mix(AAON, a))
            text(d, (1010, 245), "Ours: same prompt, numbered steps", 32, mix(AAON, a), bold=True)
            y = 310
            for i, (ag, msg) in enumerate(LOG[:6]):
                text(d, (1010, y), f"[{i}] {ag}: {msg[:24]}{'...' if len(msg) > 24 else ''}", 25, mix(TXT, a), mono=True); y += 80
        fade(d, 1, k, p, right)
        text(d, (110, 860), "To report an index, the judge must count messages itself.", 32, MUTED)
        return
    pv = lambda b: vis(b, k, p)
    legend(d, 110, 200, [("AAO (official)", AAO), ("AAO# (numbered)", AAON)])
    bars(d, 200, 330, 1500, 560, ["GPT-5.4-mini", "Ministral-14B", "Nemo-12B"],
         [("AAO", AAO, [20.6, 15.1, 14.3], 2), ("AAO#", AAON, [38.9, 34.1, 30.2], 2)], pv, ymax=50,
         ylabel="step accuracy (%), algorithm-generated logs", hlines=[(15.9, RED, "step 0")] if k >= 3 else ())
    def note(a):
        box(d, (1240, 190, 1810, 300), fill=mix(PANEL2, a), outline=mix(AAON, a))
        text(d, (1525, 222), "+16 to +19 points", 40, mix(AAON, a), bold=True, anchor="mm")
        text(d, (1525, 270), "every judge, paired McNemar p < 0.01", 26, mix(TXT, a), anchor="mm")
    fade(d, 3, k, p, note)

JSON = ['{"candidates": [',
        '  {"step": 2, "p": 0.62, "kind": "origin"},',
        '  {"step": 4, "p": 0.21, "kind": "propagated"},',
        '  {"step": 5, "p": 0.09, "kind": "propagated"}',
        ']}']
def s_dcs(d, k, p):
    def one(a):
        box(d, (110, 220, 700, 330), fill=mix(PANEL2, a), outline=mix(DCSC, a))
        text(d, (405, 275), "1 call  →  scored candidates", 36, mix(TXT, a), bold=True, anchor="mm")
    fade(d, 0, k, p, one)
    def js(a):
        box(d, (110, 370, 1100, 740), fill=mix((10, 16, 28), a), outline=mix(LINE, a))
        for i, ln in enumerate(JSON):
            col = RED if '"origin"' in ln else (ORANGE if "propagated" in ln else TXT)
            text(d, (150, 400 + i * 56), ln, 32, mix(col, a), mono=True)
        text(d, (150, 690), "up to K = 5 candidates: step, probability p, origin / propagated", 24, mix(MUTED, a))
    fade(d, 1, k, p, js)
    def defin(a):
        box(d, (1150, 220, 1810, 500), fill=mix(PANEL, a), outline=mix(GREEN, a))
        text(d, (1180, 245), "Definition in the prompt", 30, mix(GREEN, a), bold=True)
        para(d, (1180, 295), "Decisive = the earliest error that caused the failure. A later step may look wrong only because it reused an earlier wrong result.", 28, 600, mix(TXT, a))
        text(d, (1180, 455), "Prediction = top-scored candidate", 28, mix(DCSC, a), bold=True)
    fade(d, 2, k, p, defin)
    def dcs1(a):
        box(d, (1150, 540, 1810, 700), fill=mix(PANEL, a), outline=mix(DCS1, a))
        text(d, (1180, 565), "DCS-1 (control)", 30, mix(DCS1, a), bold=True)
        para(d, (1180, 612), "same prompt, K = 1: is the gain from the list or the instructions?", 28, 600, mix(TXT, a))
        para(d, (110, 800), "Related: TRIAGE also returns a ranked list of steps. Our focus: how the list behaves when a later error is present.", 28, 1600, mix(MUTED, a))
    fade(d, 3, k, p, dcs1)

def s_clean(d, k, p):
    pv = lambda b: vis(b, k, p)
    if k <= 3:
        legend(d, 110, 200, [("AAO", AAO), ("AAO#", AAON), ("DCS-1", DCS1), ("DCS", DCSC)])
        bars(d, 200, 330, 1500, 560, ["GPT-5.4-mini", "Ministral-14B", "Nemo-12B"],
             [("AAO", AAO, [20.6, 15.1, 14.3], 0), ("AAO#", AAON, [38.9, 34.1, 30.2], 0),
              ("DCS-1", DCS1, [45.2, 45.2, 44.4], 3), ("DCS", DCSC, [46.8, 41.3, 43.7], 1)],
             pv, ymax=60, ylabel="step accuracy (%), clean algorithm-generated logs (n = 126)")
        def gains(a):
            box(d, (1150, 185, 1810, 300), fill=mix(PANEL2, a), outline=mix(DCSC, a))
            text(d, (1180, 205), "DCS vs AAO#:", 28, mix(MUTED, a))
            text(d, (1180, 245), "+7.9 (p=0.10)  +7.1 (p=0.16)  +13.5 (p=0.016)", 28, mix(TXT, a), bold=True)
        fade(d, 2, k, p, gains)
        return
    if k == 4:
        legend(d, 110, 200, [("AAO", AAO), ("DCS", DCSC)])
        bars(d, 300, 330, 1300, 560, ["GPT-5.4-mini", "Ministral-14B", "Nemo-12B"],
             [("AAO", AAO, [5.2, 3.5, 3.5], 4), ("DCS", DCSC, [20.7, 5.3, 3.5], 4)], pv, ymax=30,
             ylabel="step accuracy (%), hand-crafted logs (n = 58 / 57)")
        fade(d, 4, k, p, lambda a: text(d, (1810, 215), "GPT: p = 0.012", 34, mix(DCSC, a), bold=True, anchor="ra"))
        return
    rows = [("DCS (ours)", "GPT-5.4-mini", "1", "46.8", "20.7", DCSC),
            ("DCFA", "GPT-5", "several", "47.6", "24.1", TXT),
            ("SIRCA", "GPT-5.6-sol", "several", "42.1", "27.6", TXT),
            ("AIG", "GPT-5.6-sol", "several", "51.6", "24.1", TXT)]
    a = vis(5, k, p)
    hdr = ["Method", "Judge", "Calls", "Algorithm", "Hand-crafted"]; xs = [160, 560, 960, 1220, 1520]
    for x, h in zip(xs, hdr): text(d, (x, 250), h, 32, mix(MUTED, a), bold=True)
    d.line([(140, 300), (1800, 300)], fill=mix(LINE, a), width=2)
    for i, r in enumerate(rows):
        y = 330 + i * 95
        for x, v in zip(xs, r[:5]): text(d, (x, y), v, 38, mix(r[5], a), bold=(i == 0))
    para(d, (160, 740), "Published numbers use different, larger judges and several calls: indicative, not a controlled comparison.", 30, 1600, mix(MUTED, a))

def s_cascade(d, k, p):
    states = {2: "origin"}
    if k >= 1: states[5] = "planted"
    show = list(LOG)
    if k >= 1: LOG[5] = ("Assistant", "Final answer: 20.2%, rounded from 21.9%")
    draw_log(d, 110, 220, states, w=1150)
    LOG[:] = show
    def rew(a):
        text(d, (1300, 220 + 5 * 92 + 38), "planted later error", 32, mix(PURPLE, a), bold=True, anchor="lm")
        box(d, (1300, 480, 1810, 680), fill=mix(PANEL, a), outline=mix(PURPLE, a))
        para(d, (1330, 500), "A step after t*, written by a reasoning agent, is rewritten by ministral-8b (never a judge) to hold one new, self-contained error.", 27, 460, mix(TXT, a))
    fade(d, 1, k, p, rew)
    def lab(a):
        text(d, (1300, 220 + 2 * 92 + 38), "gold label stays t* = 2", 32, mix(GREEN, a), bold=True, anchor="lm")
        text(d, (110, 880), "111 logs after filtering rewrites that announce the change", 30, mix(MUTED, a))
    fade(d, 2, k, p, lab)
    def dr(a):
        box(d, (1300, 760, 1810, 940), fill=mix(PANEL2, a), outline=mix(PURPLE, a))
        text(d, (1330, 785), "Distraction rate (DR)", 32, mix(PURPLE, a), bold=True)
        para(d, (1330, 835), "% of predictions on the planted step; random = 12.1%", 28, 460, mix(TXT, a))
    fade(d, 3, k, p, dr)

def s_cascres(d, k, p):
    pv = lambda b: vis(b, k, p)
    legend(d, 110, 195, [("AAO# clean", mix(AAON, .45)), ("AAO# cascaded", AAON), ("DCS clean", mix(DCSC, .45)), ("DCS cascaded", DCSC)], size=26)
    G = ["GPT-5.4m", "Min-14B", "Nemo"]
    bars(d, 170, 330, 800, 520, G,
         [("a", mix(AAON, .45), [14.4, 9.0, 13.5], 0), ("b", AAON, [48.6, 48.6, 36.9], 0),
          ("c", mix(DCSC, .45), [4.5, 1.8, 3.6], 2), ("d", DCSC, [23.4, 5.4, 14.4], 2)], pv, ymax=60,
         ylabel="distraction rate (%)", label_size=26, val_size=22, gap=0.2, hlines=[(12.1, PURPLE, "random")])
    bars(d, 1090, 330, 720, 520, G,
         [("a", mix(AAON, .45), [40.5, 35.1, 32.4], 1), ("b", AAON, [27.0, 21.6, 26.1], 1),
          ("c", mix(DCSC, .45), [50.5, 45.9, 48.6], 2), ("d", DCSC, [46.8, 46.8, 39.6], 2)], pv, ymax=60,
         ylabel="step accuracy (%)", label_size=26, val_size=22, gap=0.2)
    def note(a):
        box(d, (170, 930, 1810, 1000), fill=mix(PANEL2, a), outline=mix(DCSC, a), r=14)
        text(d, (990, 965), "Cascaded logs, DCS vs AAO#:  +19.8  ·  +25.2  ·  +13.5 points   (all Holm-significant; distraction too)", 28, mix(TXT, a), bold=True, anchor="mm")
    fade(d, 3, k, p, note)

def s_carr(d, k, p):
    def graph(a):
        xs = [220 + i * 230 for i in range(7)]; y = 400
        for (i, j, lab) in [(2, 4, "48,200"), (4, 5, "20.2%"), (0, 3, "growth")]:
            x1, x2 = xs[i], xs[j]; mid = (x1 + x2) / 2; hgt = 60 + 40 * (j - i)
            d.arc((x1, y - hgt, x2, y + hgt), 180, 360, fill=mix(DCSC, a), width=4)
            text(d, (mid, y - hgt - 12), lab, 26, mix(DCSC, a), mono=True, anchor="mb")
        for i, x in enumerate(xs):
            col = RED if i == 2 else (ORANGE if i in (4, 5) else LINE)
            d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=mix(PANEL2, a), outline=mix(col, a), width=4)
            text(d, (x, y), str(i), 40, mix(TXT, a), bold=True, anchor="mm")
        text(d, (110, 500), "Lexical artifact graph: steps linked by reused values (numbers, file names, identifiers)", 30, mix(MUTED, a))
    fade(d, 0, k, p, graph)
    def formula(a):
        box(d, (110, 580, 1810, 790), fill=mix(PANEL, a), outline=mix(LINE, a))
        text(d, (150, 605), "CARR re-ranks DCS candidates", 32, mix(TXT, a), bold=True)
        text(d, (150, 665), "r_i = p_i · Π_{j<i} (1 − γ p_j P_ji) · (1 + β Σ_{k>i} p_k P_ik)", 36, mix(DCSC, a), mono=True)
        text(d, (150, 735), "down-weight steps fed by an earlier strong candidate; up-weight sources   (γ = 1, β = 0.5)", 26, mix(MUTED, a))
    fade(d, 1, k, p, formula)
    def res(a):
        box(d, (110, 830, 1810, 960), fill=mix((60, 30, 38), a), outline=mix(RED, a))
        text(d, (960, 895), "Changed ≤ 3 of 126 predictions  ·  accuracy moved by ≤ 1.6 points", 40, mix(TXT, a), bold=True, anchor="mm")
    fade(d, 2, k, p, res)

def s_why(d, k, p):
    pv = lambda b: vis(b, k, p)
    if k <= 1:
        bars(d, 200, 330, 650, 520, ["algorithm", "hand-crafted"], [("l", DCS1, [61.1, 41.4], 0)], pv, ymax=100,
             ylabel="% logs where t* has a downstream link")
        if k >= 1:
            bars(d, 1100, 330, 650, 520, ["linked", "unlinked"], [("d", DCSC, [53.2, 36.7], 1)], pv, ymax=60,
                 ylabel="DCS accuracy (%), GPT-5.4-mini")
            fade(d, 1, k, p, lambda a: text(d, (1100, 200), "CARR still does nothing on linked logs", 34, mix(TXT, a), bold=True))
        return
    a = 1.0 if k > 2 else p
    text(d, (110, 205), "Gold step is in the DCS list but not ranked first:", 34, TXT, bold=True)
    rows = [("GPT-5.4-mini", 40, 3), ("Ministral-14B", 53, 4), ("Nemo-12B", 41, 13)]
    x0 = 960; sc = 13
    text(d, (x0 + 20, 285), "gold is LATER than top pick →", 28, GREEN, bold=True)
    text(d, (x0 - 20, 285), "← gold is EARLIER", 28, ORANGE, bold=True, anchor="ra")
    for i, (n, later, earlier) in enumerate(rows):
        y = 350 + i * 110
        text(d, (300, y + 30), n, 32, TXT, bold=True, anchor="rm")
        d.rounded_rectangle((x0, y, x0 + later * sc * ease(a), y + 60), radius=8, fill=GREEN)
        d.rounded_rectangle((x0 - earlier * sc * ease(a), y, x0, y + 60), radius=8, fill=ORANGE)
        if a > .8:
            text(d, (x0 + later * sc + 16, y + 30), str(later), 32, TXT, bold=True, anchor="lm")
            text(d, (x0 - earlier * sc - 16, y + 30), str(earlier), 32, TXT, bold=True, anchor="rm")
    d.line([(x0, 330), (x0, 690)], fill=TXT, width=3)
    def concl(a):
        box(d, (110, 760, 1810, 960), fill=mix(PANEL2, a), outline=mix(DCSC, a))
        text(d, (150, 790), "DCS errs too EARLY, not too late.", 40, mix(TXT, a), bold=True)
        text(d, (150, 860), "CARR moves blame even earlier  →  the wrong direction for the errors that remain.", 32, mix(ORANGE, a))
    fade(d, 3, k, p, concl)

LIMITS = ["Three small or mid-sized judges, one run each; a stronger judge may be less distracted, so the cascade gain of DCS may shrink as judges improve.",
          "Planted errors are synthetic. The provenance graph is lexical. Judges see the correct final answer (benchmark default).",
          "DCS-1 was not run on the cascades: list vs prompt as the source of robustness is still open."]
def bullets(d, k, p, items, y0=240, size=36, colr=DCSC, numbered=False, start=0):
    y = y0
    for i, s in enumerate(items):
        a = vis(i + start, k, p)
        if a <= 0: break
        if numbered:
            d.ellipse((110, y - 4, 180, y + 66), fill=mix(colr, a))
            text(d, (145, y + 31), str(i + 1), 40, mix(BG, a, TXT), bold=True, anchor="mm")
        else:
            d.ellipse((120, y + 14, 140, y + 34), fill=mix(colr, a))
        y = para(d, (210, y), s, size, 1550, mix(TXT, a)) + 40

def s_limits(d, k, p): bullets(d, k, p, LIMITS, colr=AAON)

TAKE = ["Number the steps: free, +16 to +19 points for the standard baseline.",
        "Test attribution with a planted later error: plain judges blame it in up to half of the logs.",
        "Scored candidates + earliest-error definition: more accurate and much harder to distract, in one call.",
        "Design re-rankers for the errors that remain: for DCS, blame placed too early."]
def s_takeaways(d, k, p):
    if k == 5:
        a = p
        text(d, (W // 2, 430), "Thank you", 96, mix(TXT, a), bold=True, anchor="mm")
        text(d, (W // 2, 540), "Every number here is generated by script from the logged runs.", 36, mix(MUTED, a), anchor="mm")
        return
    bullets(d, k, p, TAKE, y0=240, size=38, numbered=True, start=1)

DRAW = {"title": s_title, "problem": s_problem, "propagate": s_propagate, "bench": s_bench, "numbering": s_numbering,
        "dcs": s_dcs, "clean": s_clean, "cascade": s_cascade, "cascres": s_cascres, "carr": s_carr, "why": s_why,
        "limits": s_limits, "takeaways": s_takeaways}

def draw(scene, k, p):
    im, d = base(scene["title"], scene["id"])
    DRAW[scene["id"]](d, k, p)
    return im
