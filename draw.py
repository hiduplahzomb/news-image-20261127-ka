#!/usr/bin/env python3
"""Render entry.png (1024x1024) for make.fun news-image-20261127.

"The World in One Page - Friday 27 November 2026"
Account: KA @hiduplahzomb-2 / GitHub hiduplahzomb.

Deterministic: no timestamps, no randomness. All facts come from
news-image-20261127-stories.md (38 curated stories; #38 dropped for a
weak source + muddled claim, so 37 stories appear on the page).
Run: python3 draw.py  ->  writes entry.png next to this file.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
M = 24                      # outer margin
X0, X1 = M, W - M           # content span 24..1000
CW = X1 - X0                # 976

# ---- palette (broadsheet warm) ----
PAPER = (247, 241, 227)
LIGHT = (253, 249, 239)
INK = (26, 23, 18)
GREY = (90, 83, 72)
BRICK = (166, 58, 42)
NAVY = (31, 42, 68)
GREEN = (46, 107, 79)
GOLD = (192, 138, 44)
CREAM = (247, 241, 227)
HAIR = (26, 23, 18)
MAPLAND = (216, 205, 180)
MAPSEA = (238, 232, 214)

# region colours (bar + map pins share the code via the bar only; pins are brick)
REGION_COLORS = [
    ("EUROPE", 3, NAVY),
    ("N. AMERICA", 4, BRICK),
    ("SE ASIA", 4, GREEN),
    ("MID EAST", 7, GOLD),
    ("E. ASIA", 3, (47, 93, 90)),
    ("S. ASIA", 6, (91, 58, 110)),
    ("OCEANIA", 6, (122, 74, 33)),
    ("AFRICA", 2, (74, 85, 104)),
    ("LATIN AM", 1, (107, 122, 42)),
    ("GLOBAL", 1, (122, 42, 58)),
]
N_STORIES = 37
N_REGIONS = 10
N_FIELDS = 8

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size)


def serif_i(size):
    f = font("DejaVuSerif-Italic.ttf", size)
    return f


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


WARNINGS = []


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines. Warns if a word alone is too wide."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(w, font=fnt) > max_w:
                WARNINGS.append("OVERFLOW word %r too wide for %dpx" % (w, max_w))
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading=None, align="left"):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.22)
    for ln in lines:
        if align == "center":
            w = draw.textlength(ln, font=fnt)
            draw.text((x + (max_w - w) / 2, y), ln, font=fnt, fill=fill)
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def check_width(draw, text, fnt, max_w, label):
    w = draw.textlength(text, font=fnt)
    if w > max_w:
        WARNINGS.append("OVERFLOW %s: %r is %.0fpx > %dpx" % (label, text, w, max_w))
    return w


def badge(draw, x, y, text, bg, fg=(255, 255, 255), size=10):
    """Badge chip; x,y = top-left. Returns width."""
    fnt = sans_b(size)
    tw = draw.textlength(text, font=fnt)
    w = int(tw + 12)
    h = size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 6, y + 3), text, font=fnt, fill=fg)
    return w


BADGE_COLORS = {
    "OFFICIAL": NAVY,
    "CONFIRMED": GREEN,
    "REPORTED": GOLD,
    "CLAIM": BRICK,
    "ONGOING": (122, 74, 33),
}


def hairline(draw, y, x0=X0, x1=X1):
    draw.line([(x0, y), (x1, y)], fill=HAIR + (64,), width=1)


# ---------------------------------------------------------------- header
def draw_header(draw):
    # Eyebrow strip (navy bar, y 24..46)
    draw.rectangle([X0, 24, X1, 46], fill=NAVY)
    f_left = sans_b(15)
    f_right = sans(12)
    draw.text((X0 + 12, 24 + 4), "THE WORLD IN ONE DAY", font=f_left, fill=CREAM)
    right = "37 STORIES \u00b7 10 REGIONS \u00b7 ALL REPORTED FRIDAY 27 NOVEMBER 2026 UTC"
    rw = draw.textlength(right, font=f_right)
    draw.text((X1 - 12 - rw, 24 + 5), right, font=f_right, fill=CREAM)

    # Masthead: date is the dominant element
    f_mast = serif_b(60)
    mast = "Friday 27 November 2026"
    mw = draw.textlength(mast, font=f_mast)
    draw.text(((W - mw) / 2, 50), mast, font=f_mast, fill=INK)

    # Deck: the 3 leads, separated by middle dots
    f_deck = serif_i(17)
    deck = ("EU budget & Ukraine loan deadlocked \u00b7 "
            "Thanksgiving storm blacks out 900,000+ \u00b7 "
            "Bangkok refinery blast injures 9")
    dw = draw.textlength(deck, font=f_deck)
    draw.text(((W - dw) / 2, 116), deck, font=f_deck, fill=BRICK)

    hairline(draw, 141)

    # KPI strip: 6 cells, y 145..189
    kpis = [
        ("900,000+", "US CUSTOMERS", "WITHOUT POWER"),
        ("77,000", "UK NET", "MIGRATION"),
        ("\u20ac45 BN", "EU LOAN FOR", "UKRAINE 2027"),
        ("$94.71", "BRENT", "PER BARREL"),
        ("42,666", "WEST BANK", "DISPLACED"),
        ("13 + 13", "PONGKOR DEAD", "+ MISSING"),
    ]
    cell_w = CW / 6.0
    f_num = sans_b(28)
    f_lab = sans_b(10)
    for i, (num, l1, l2) in enumerate(kpis):
        cx = X0 + i * cell_w
        nw = draw.textlength(num, font=f_num)
        draw.text((cx + (cell_w - nw) / 2, 144), num, font=f_num, fill=INK)
        for j, lab in enumerate((l1, l2)):
            lw = draw.textlength(lab, font=f_lab)
            draw.text((cx + (cell_w - lw) / 2, 172 + j * 10), lab,
                      font=f_lab, fill=GREY)
        if i:
            draw.line([(cx, 146), (cx, 188)], fill=HAIR + (64,), width=1)

    # UTC timeline: 6 stamps, labels above the line, dots on it
    stamps = [
        ("00:04", "HAMAS TALKS"),
        ("00:27", "SOLOMON PACT"),
        ("01:37", "BRENT $94.71"),
        ("09:00", "EU SUMMIT"),
        ("10:00", "ASIA CUP SEMI"),
        ("18:00", "CANADA FORESTRY"),
    ]
    f_tl = sans_b(10)
    draw.line([(X0 + 8, 210), (X1 - 8, 210)], fill=GREY, width=1)
    for i, (t, lab) in enumerate(stamps):
        cx = X0 + (i + 0.5) * CW / 6.0
        txt = t + "  " + lab
        tw = draw.textlength(txt, font=f_tl)
        draw.text((cx - tw / 2, 196), txt, font=f_tl, fill=INK)
        draw.ellipse([cx - 3, 207, cx + 3, 213], fill=BRICK)

    # Region distribution bar: 10 equal labelled segments, y 216..230
    seg_w = CW / 10.0
    f_rg = sans_b(10)
    for i, (name, count, col) in enumerate(REGION_COLORS):
        x = X0 + i * seg_w
        draw.rectangle([x, 216, x + seg_w - 1, 230], fill=col)
        lab = "%s %d" % (name, count)
        lw = draw.textlength(lab, font=f_rg)
        draw.text((x + (seg_w - lw) / 2, 218), lab, font=f_rg, fill=(255, 255, 255))


# ---------------------------------------------------------------- lead cards
def num_circle(draw, x, y, n, d=26):
    draw.ellipse([x, y, x + d, y + d], fill=BRICK)
    fnt = sans_b(14)
    s = str(n)
    tw = draw.textlength(s, font=fnt)
    draw.text((x + (d - tw) / 2, y + 5), s, font=fnt, fill=(255, 255, 255))


def lead_card(draw, x, y, w, h, n, title, dek, source, badge_txt, utc, visual):
    draw.rectangle([x, y, x + w, y + h], fill=LIGHT, outline=HAIR + (64,), width=1)
    vh = 92  # illustration height (40% of card)
    visual(draw, x, y, w, vh)
    num_circle(draw, x + 10, y + 10, n)
    ty = y + vh + 8
    ty = draw_wrapped(draw, x + 10, ty, title, serif_b(20), w - 20, INK, leading=24)
    draw_wrapped(draw, x + 10, ty + 4, dek, sans(13), w - 20, GREY, leading=15)
    # bottom row: source left; UTC + badge right
    f_src = sans(11)
    draw.text((x + 10, y + h - 22), source, font=f_src, fill=GREY)
    bw = badge(draw, x + w - 10 - 78, y + h - 24, badge_txt, BADGE_COLORS[badge_txt])
    f_utc = sans_b(11)
    uw = draw.textlength(utc, font=f_utc)
    draw.text((x + w - 10 - 78 - 6 - uw, y + h - 22), utc, font=f_utc, fill=INK)


def visual_eu(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # circle of 12 gold stars
    import math
    cx, cy, r = x + 52, y + h // 2, 26
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5], fill=GOLD)
    f_big = sans_b(32)
    t = "\u20ac45 BN"
    tw = draw.textlength(t, font=f_big)
    draw.text((x + 92, y + 18), t, font=f_big, fill=(255, 255, 255))
    f_sm = sans_b(11)
    s = "UKRAINE LOAN \u00b7 2027"
    sw = draw.textlength(s, font=f_sm)
    draw.text((x + 92, y + 56), s, font=f_sm, fill=GOLD)


def visual_storm(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(43, 58, 85))
    # diagonal rain streaks
    for i in range(14):
        rx = x + 12 + i * 22
        draw.line([(rx, y + 8), (rx - 8, y + 34)], fill=(150, 170, 200), width=2)
    # wind arcs
    for j, yy in enumerate((y + 44, y + 56, y + 68)):
        draw.arc([x + 200 + j * 6, yy - 8, x + 300, yy + 10], 200, 340,
                 fill=(200, 210, 225), width=2)
    f_big = sans_b(30)
    t = "900,000+"
    tw = draw.textlength(t, font=f_big)
    draw.text((x + (w - tw) / 2, y + 14), t, font=f_big, fill=(255, 255, 255))
    f_sm = sans_b(11)
    s = "CUSTOMERS WITHOUT POWER"
    sw = draw.textlength(s, font=f_sm)
    draw.text((x + (w - sw) / 2, y + 52), s, font=f_sm, fill=(210, 220, 235))


def visual_blast(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(110, 42, 30))
    # flame polygon (gold)
    fx, fy = x + 52, y + h - 12
    flame = [(fx, fy), (fx - 16, fy - 34), (fx - 6, fy - 30), (fx - 2, fy - 52),
             (fx + 8, fy - 30), (fx + 18, fy - 36), (fx + 12, fy - 12)]
    draw.polygon(flame, fill=GOLD)
    draw.polygon([(fx - 4, fy), (fx + 2, fy - 26), (fx + 8, fy)], fill=(240, 180, 60))
    f_big = sans_b(28)
    t = "9 INJURED"
    draw.text((x + 92, y + 20), t, font=f_big, fill=(255, 255, 255))
    f_sm = sans_b(11)
    s = "3 CRITICAL \u00b7 PLANT SHUT"
    draw.text((x + 92, y + 56), s, font=f_sm, fill=(245, 220, 200))


LEADS = [
    dict(n=1, title="EU deadlocked on budget and \u20ac45bn Ukraine loan",
         dek=("Costa's compromise cuts \u20ac204bn; Germany ties a budget deal to "
              "all 27 joining the loan. Decision due 17\u201318 Dec."),
         source="Reuters \u00b7 France 24", badge="ONGOING", utc="09:00 UTC",
         visual=visual_eu),
    dict(n=2, title="Thanksgiving storm blacks out 900,000+",
         dek=("Nor'easter brings record coastal flooding; 81 mph gusts in Sea Bright, "
              "New Jersey. Macy's 100th parade delayed to Sat 28 Nov."),
         source="BBC \u00b7 Fox Weather", badge="CONFIRMED", utc="02:00 UTC",
         visual=visual_storm),
    dict(n=3, title="Bangkok refinery blast injures 9; plant shut down",
         dek=("Bangchak refinery blast, Thu 26 Nov 15:00 local; fire out in under "
              "an hour. Minister orders shutdown pending safety checks."),
         source="AP \u00b7 Reuters", badge="CONFIRMED", utc="08:00 UTC",
         visual=visual_blast),
]


def draw_leads(draw):
    y, h = 236, 232
    w = (CW - 2 * 12) // 3  # 317
    for i, lead in enumerate(LEADS):
        x = X0 + i * (w + 12)
        lead_card(draw, x, y, w, h, lead["n"], lead["title"], lead["dek"],
                  lead["source"], lead["badge"], lead["utc"], lead["visual"])

# ---------------------------------------------------------------- secondary cards
def mini_visual(draw, x, y, w, h, bg, big, small, fg=(255, 255, 255)):
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    f_big = sans_b(18)
    tw = draw.textlength(big, font=f_big)
    draw.text((x + (w - tw) / 2, y + 2), big, font=f_big, fill=fg)
    f_sm = sans_b(10)
    sw = draw.textlength(small, font=f_sm)
    draw.text((x + (w - sw) / 2, y + 21), small, font=f_sm, fill=fg)


def mini_chart(draw, x, y, w, h, bg, big, small):
    # small rising line chart on the left, big number on the right
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    pts = [(x + 8, y + 26), (x + 22, y + 20), (x + 34, y + 22),
           (x + 46, y + 12), (x + 58, y + 6)]
    draw.line(pts, fill=INK, width=2)
    draw.polygon([(pts[-1][0] - 4, pts[-1][1] + 1), (pts[-1][0] + 5, pts[-1][1] + 1),
                  (pts[-1][0] + 1, pts[-1][1] - 5)], fill=INK)
    f_big = sans_b(18)
    tw = draw.textlength(big, font=f_big)
    draw.text((x + 66, y + 2), big, font=f_big, fill=INK)
    f_sm = sans_b(10)
    draw.text((x + 66, y + 21), small, font=f_sm, fill=INK)


SECONDARIES = [
    dict(n=4, title="Duterte ICC trial starts Monday",
         dek="85 murders + 2 attempted, 2011\u20132018; 500+ victims.",
         source="Reuters", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, NAVY, "30 NOV", "TRIAL STARTS")),
    dict(n=5, title="UN rights chief warns of atrocity risk",
         dek="42,666 displaced in West Bank since 7 Oct 2023.",
         source="AsiaOne \u00b7 UN", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, GREEN, "42,666", "DISPLACED")),
    dict(n=6, title="Brent near $94.71 as supply fears lift oil",
         dek="WTI $84.03; OPEC+ ministers meet 29 Nov.",
         source="Reuters", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_chart(d, x, y, w, h, (232, 214, 160), "$94.71", "BRENT / BARREL")),
    dict(n=7, title="Black Friday: cautious shoppers",
         dek="NRF: holiday sales seen up 4.2% to $1 trillion.",
         source="Reuters", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (122, 74, 33), "+4.2%", "HOLIDAY SALES")),
    dict(n=8, title="Rupee bulls first in 18 months",
         dek="Rupee 8-month high 92.175/$; rupiah 18,395/$.",
         source="Reuters", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (74, 85, 104), "92.175", "RUPEE 8-MO HIGH")),
    dict(n=9, title="Australia passes 20% gas reservation",
         dek="East-coast exporters must reserve gas from 2028.",
         source="Guardian Australia", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (47, 93, 90), "20%", "DOMESTIC GAS")),
    dict(n=10, title="UK net migration 77,000",
         dek="738,000 in, 661,000 out; lowest since 1997 (data 26 Nov).",
         source="Reuters \u00b7 ONS", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, NAVY, "77,000", "NET MIGRATION")),
    dict(n=11, title="Huntingdon attacker guilty of 14 counts",
         dek="10 stabbed Nov 2025; verdict 26 Nov.",
         source="Reuters \u00b7 BBC", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, BRICK, "14 COUNTS", "GUILTY")),
    dict(n=12, title="S. Africa court voids Ramaphosa report",
         dek="Phala Phala panel unlawful; ruling 26 Nov.",
         source="W. Cape High Court", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, GOLD, "$500,000", "PHALA PHALA", fg=INK)),
    dict(n=13, title="Bogor gold-mine flood: 13 dead, 13 missing",
         dek="26 miners trapped 23 Nov; 325 rescuers on site.",
         source="Reuters \u00b7 Basarnas", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (110, 42, 30), "13 + 13", "DEAD + MISSING")),
]


def draw_secondaries(draw):
    w, h = 187, 105
    gap_x, gap_y = 10, 8
    y0 = 476
    for i, card in enumerate(SECONDARIES):
        row, col = divmod(i, 5)
        x = X0 + col * (w + gap_x)
        y = y0 + row * (h + gap_y)
        draw.rectangle([x, y, x + w, y + h], fill=LIGHT, outline=HAIR + (64,), width=1)
        card["vis"](draw, x + 1, y + 1, w - 2, 32)
        num_circle(draw, x + 6, y + 5, card["n"], d=22)
        t_lines = wrap(draw, card["title"], sans_b(13), w - 16)
        d_lines = wrap(draw, card["dek"], sans(10), w - 16)
        if len(t_lines) > 2:
            WARNINGS.append("OVERFLOW secondary #%d title wraps to %d lines: %r"
                            % (card["n"], len(t_lines), card["title"]))
        if len(d_lines) > 2:
            WARNINGS.append("OVERFLOW secondary #%d dek wraps to %d lines: %r"
                            % (card["n"], len(d_lines), card["dek"]))
        ty = draw_wrapped(draw, x + 8, y + 37, card["title"], sans_b(13),
                          w - 16, INK, leading=14)
        draw_wrapped(draw, x + 8, ty + 2, card["dek"], sans(10), w - 16, GREY,
                     leading=11)
        f_src = sans(10)
        draw.text((x + 8, y + h - 12), card["source"], font=f_src, fill=GREY)
        bw = int(draw.textlength(card["badge"], font=sans_b(9)) + 12)
        badge(draw, x + w - 8 - bw, y + h - 14, card["badge"],
              BADGE_COLORS[card["badge"]], size=9)


# ---------------------------------------------------------------- brief list
BRIEFS = [
    "Hamas consults factions after Israeli strikes in Gaza (Archynetys) [REPORTED]",
    "Israel to advance Trump Gaza plan 'substantially' in days (Ynet)",
    "Gaza: 1,705 dead since ceasefire; meningitis warning (Gaza Unlocked) [REPORTED]",
    "India, China reject US 'overcapacity' charge (The Daily Jagran)",
    "Japan Tobacco up 2% on Imperial Brands takeover talk (Reuters)",
    "Qantas\u2013Air NZ near-miss at Sydney probed by ATSB (Guardian Australia)",
    "Victoria campaign ends; Coalition defends sewerage lease plan (ABC)",
    "Nathan Lyon set to be dropped from Australia Test squad (SMH)",
    "Sandpapergate forum: no blame findings, no sanctions (Reuters)",
    "Solomon Islands picks Australia defence pact over China (Coffeebrew) [REPORTED]",
    "Kim orders wider tactical nuclear build-up \u2014 KCNA report, 26 Nov (AP)",
    "Argentina Senate suspends 2027 primaries (The Insight International) [REPORTED]",
    "Rights group claims Shin Bet tortures Palestinians (The Insight Int'l) [CLAIM]",
    "Guinea-Bissau delays elections to Nov 2028 \u2014 decree 26 Nov (Reuters)",
    "India's President Murmu begins six-day tour of three states (PIB \u00b7 TNIE)",
    "India cabinet meets; women's quota bill tied to delimitation (TNIE \u00b7 Deccan Herald)",
    "Tata Trusts sue in Bombay High Court over Chandrasekaran (TNIE)",
    "Tamil Nadu grants 15 days' paternity leave to govt staff (Jagran)",
    "Canada to announce BC forestry package \u2014 details embargoed (NRCan)",
    "Nvidia halts server shipments to four SE Asian nations (FT)",
    "Microsoft adds Anthropic Claude to 365 Copilot (TechShots)",
    "MiniMax launches H3 model family (AI Daily)",
    "Child marriage every 3 seconds, first global day (Save the Children)",
    "Rising Stars semi: Pakistan Shaheens vs Bangladesh A, Doha (ACC)",
]


def draw_briefs(draw):
    f_sec = sans_b(15)
    title = "ALSO ON FRIDAY 27 NOVEMBER"
    tw = draw.textlength(title, font=f_sec)
    tx = X0 + (CW - tw) / 2
    draw.text((tx, 700), title, font=f_sec, fill=INK)
    draw.line([(X0, 707), (tx - 10, 707)], fill=HAIR + (64,), width=1)
    draw.line([(tx + tw + 10, 707), (X1, 707)], fill=HAIR + (64,), width=1)
    f_br = sans(11)
    col_w = (CW - 24) // 2
    for i, b in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        x = X0 + col * (col_w + 24)
        y = 720 + row * 12
        check_width(draw, "\u2022 " + b, f_br, col_w, "brief %d" % (i + 1))
        draw.text((x, y), "\u2022 " + b, font=f_br, fill=INK)


# ---------------------------------------------------------------- bottom block
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 47), (-70, 42), (-75, 35), (-80, 25), (-90, 20),
     (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-70, -20), (-77, -12),
     (-80, -3)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (45, 60), (40, 50),
     (35, 45), (30, 42), (23, 40), (19, 42), (12, 44), (3, 43), (-2, 37)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (36, -18), (32, -28), (20, -35),
     (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8)],
    # Asia
    [(30, 70), (40, 68), (60, 70), (75, 73), (90, 75), (110, 77), (130, 72),
     (160, 70), (178, 65), (162, 60), (158, 52), (142, 50), (140, 40),
     (130, 35), (127, 40), (120, 32), (110, 20), (105, 10), (100, 8),
     (97, 15), (92, 20), (88, 22), (80, 15), (75, 8), (72, 20), (65, 25),
     (60, 25), (55, 26), (50, 30), (48, 30), (43, 12), (40, 15), (35, 28),
     (35, 36), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19), (142, -11),
     (135, -12), (130, -13), (122, -14), (114, -20)],
]

# (number, lon, lat, dx, dy) - dx/dy in px offsets for clustered pins; leader line
# connects the true spot to the offset pin.
PINS = [
    (1, 4.4, 50.9, 0, 0),        # Brussels
    (2, -74.0, 40.7, 0, 0),      # New York
    (3, 100.5, 13.8, 0, 0),      # Bangkok
    (4, 4.3, 52.1, 26, -16),     # The Hague
    (5, 6.1, 46.2, 36, 4),       # Geneva (UN rights chief)
    (6, 1.0, 58.0, -24, -12),    # North Sea (Brent)
    (7, -87.6, 41.9, -10, 6),    # Chicago (offset kept inside the US)
    (8, 72.8, 19.1, 0, 0),       # Mumbai
    (9, 149.1, -35.3, 0, 0),     # Canberra
    (10, -0.1, 51.5, -16, 12),   # London (closer in than before)
    (11, -0.18, 52.3, -6, -14),   # Huntingdon (north of the UK coast, NOT the Med)
    (12, 28.2, -25.7, 0, 0),     # Pretoria
    (13, 106.8, -6.6, 10, 6),    # Bogor
]


def draw_map(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=MAPSEA, outline=HAIR + (64,), width=1)
    mx0, my0 = x0 + 4, y0 + 4
    mw, mh = w - 8, h - 8

    def proj(lon, lat):
        px = mx0 + (lon + 170.0) * mw / 360.0
        py = my0 + (78.0 - lat) * mh / 136.0
        return px, py

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        draw.polygon(pts, fill=MAPLAND, outline=GREY)
    f_pin = sans_b(10)
    # pass 1: leader lines + true-spot dots (dots closer than 4px merge into one)
    dots = []
    for n, lon, lat, dx, dy in PINS:
        if dx or dy:
            px, py = proj(lon, lat)
            cx, cy = px + dx, py + dy
            draw.line([(px, py), (cx, cy)], fill=GREY, width=1)
            if not any((px - ox) ** 2 + (py - oy) ** 2 < 16 for ox, oy in dots):
                dots.append((px, py))
                draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
    # pass 2: numbered pins on top
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=BRICK,
                     outline=(255, 255, 255), width=1)
        s = str(n)
        tw = draw.textlength(s, font=f_pin)
        draw.text((cx - tw / 2, cy - 6), s, font=f_pin, fill=(255, 255, 255))


DATE_CHECK_ITEMS = [
    "Shenzhou-24 launch (25 Nov) \u2014 not 27 Nov",
    "Cikande factory fire (21 Nov) \u2014 no new toll 27 Nov",
    "US tariffs on 14 partners (25 Nov) \u2014 reactions only",
    "Miss Universe 2026 (24 Nov) \u2014 not 27 Nov",
    "Spain election (29 Nov) \u2014 not yet held",
    "Duterte ICC trial (30 Nov) \u2014 preview only",
    "Kim nuclear visit \u2014 KCNA version (26 Nov)",
]


def draw_bottom(draw):
    y0, y1 = 870, 998
    # --- map (left) ---
    mx0, mw = X0, 306
    f_map = sans_b(12)
    draw.text((mx0, y0 + 2), "WHERE IT HAPPENED", font=f_map, fill=NAVY)
    draw_map(draw, mx0, y0 + 20, mw, y1 - y0 - 20)

    # --- DATE CHECK (middle) ---
    dx0, dw = 342, 326
    draw.rectangle([dx0, y0, dx0 + dw, y1], outline=BRICK, width=3)
    f_dc = sans_b(14)
    draw.text((dx0 + 10, y0 + 6), "DATE CHECK", font=f_dc, fill=BRICK)
    f_st = sans(11)
    stmt = ("Every story above happened or was reported on "
            "Friday 27 November 2026 (UTC).")
    draw_wrapped(draw, dx0 + 10, y0 + 26, stmt, f_st, dw - 20, INK, leading=13)
    f_it = sans(10)
    iy = y0 + 56
    for item in DATE_CHECK_ITEMS:
        check_width(draw, "\u2022 " + item, f_it, dw - 20, "date-check")
        draw.text((dx0 + 10, iy), "\u2022 " + item, font=f_it, fill=INK)
        iy += 10

    # --- legend (right) ---
    lx0, lw = 680, 320
    f_lg = sans_b(12)
    draw.text((lx0, y0 + 2), "HOW SURE", font=f_lg, fill=INK)
    legend = [
        ("OFFICIAL", "institution itself"),
        ("CONFIRMED", "verified, 2+ wires"),
        ("REPORTED", "single-source report"),
        ("CLAIM", "one side's claim"),
        ("ONGOING", "still developing"),
    ]
    ly = y0 + 20
    for name, meaning in legend:
        bw = badge(draw, lx0, ly, name, BADGE_COLORS[name], size=9)
        draw.text((lx0 + bw + 6, ly + 1), meaning, font=sans(10), fill=GREY)
        ly += 17
    draw.text((lx0, ly + 2), "Original graphics, not photos.",
              font=serif_i(11), fill=GREY)


def draw_footer(draw):
    f_ft = sans(10)
    txt = ("Friday 27 November 2026 \u00b7 37 stories \u00b7 10 regions \u00b7 "
           "8 fields \u00b7 All times UTC \u00b7 Compiled from wire reports; "
           "see sources per story.")
    tw = draw.textlength(txt, font=f_ft)
    draw.text(((W - tw) / 2, 1001), txt, font=f_ft, fill=GREY)
    src = ("Sources: Reuters, AP, BBC, France 24, Guardian Australia, ABC, "
           "ONS, KCNA, FT, TechShots, AI Daily, Save the Children, ACC, "
           "NRCan + wires per story.")
    sw = draw.textlength(src, font=f_ft)
    draw.text(((W - sw) / 2, 1012), src, font=f_ft, fill=GREY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_leads(draw)
    draw_secondaries(draw)
    draw_briefs(draw)
    draw_bottom(draw)
    draw_footer(draw)
    img.save(OUT, format="PNG")
    return img


def main():
    render()
    size = os.path.getsize(OUT)
    with open(OUT, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    print("entry.png: %d bytes, sha256=%s" % (size, sha))
    if size > 1048576:
        print("FAIL: entry.png exceeds 1 MiB")
        sys.exit(1)
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for w in WARNINGS:
            print("  " + w)
    else:
        print("no overflow warnings")


if __name__ == "__main__":
    main()
