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
    ("EUROPE", 5, NAVY),
    ("N. AMERICA", 5, BRICK),
    ("SE ASIA", 4, GREEN),
    ("MID EAST", 2, GOLD),
    ("E. ASIA", 3, (47, 93, 90)),
    ("S. ASIA", 5, (91, 58, 110)),
    ("OCEANIA", 8, (122, 74, 33)),
    ("AFRICA", 2, (74, 85, 104)),
    ("LATIN AM", 1, (107, 122, 42)),
    ("GLOBAL", 2, (122, 42, 58)),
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
    f_mast = serif_b(56)
    mast = "Friday 27 November 2026"
    mw = draw.textlength(mast, font=f_mast)
    draw.text(((W - mw) / 2, 48), mast, font=f_mast, fill=INK)

    # Deck: the 3 leads, separated by middle dots
    f_deck = serif_i(17)
    deck = ("EU budget & Ukraine loan deadlocked \u00b7 "
            "Thanksgiving storm blacks out  900,000+ \u00b7 "
            "Tokyo core CPI up  2.9%")
    dw = draw.textlength(deck, font=f_deck)
    draw.text(((W - dw) / 2, 118), deck, font=f_deck, fill=BRICK)

    hairline(draw, 141)

    # KPI strip: 6 cells, y 145..189
    kpis = [
        ("900,000+", "US CUSTOMERS", "WITHOUT POWER"),
        ("2.9%", "TOKYO CORE", "CPI, NOV"),
        ("\u20ac45 BN", "EU LOAN FOR", "UKRAINE 2027"),
        ("$96.19", "BRENT", "PER BARREL"),
        ("70%", "DRONES", "DOWNED"),
        ("65/130", "NZ HUNG", "PARLIAMENT"),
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

    # UTC timeline: 6 stamps, labels above the line, dots on it.
    # First three are events already reported by that UTC time on 27 Nov;
    # the last three are same-day fixtures, marked SCHED (result not yet known).
    # Qantas stamp dropped: the 25 Nov near-miss / 26 Nov ATSB probe opening
    # is a brief (R2) with its true dates, not a 27 Nov timestamp.
    stamps = [
        ("00:19", "SANDPAPERGATE"),
        ("01:41", "EU BUDGET STALLS"),
        ("01:01", "NZ FINAL COUNT"),
        ("07:30", "SCHED: CABINET"),
        ("10:00", "SCHED: ASIA CUP"),
        ("12:00", "SCHED: FIBA"),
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
    # bottom row: source left; UTC + badge right (UTC omitted when unknown)
    f_src = sans(11)
    draw.text((x + 10, y + h - 22), source, font=f_src, fill=GREY)
    bw = badge(draw, x + w - 10 - 78, y + h - 24, badge_txt, BADGE_COLORS[badge_txt])
    if utc:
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
    # Diagonal rain streaks ONLY in the right margin, well clear of pin
    # circle 2 (top-left, x+10..x+36, y+10..y+36). No streaks on the left.
    for i in range(3):
        rx2 = x + w - 10 - i * 14
        draw.line([(rx2, y + 8), (rx2 - 6, y + 28)], fill=(150, 170, 200), width=2)
    # wind arcs along the bottom strip, below the "CUSTOMERS WITHOUT POWER" line
    for j, yy in enumerate((y + 72, y + 82)):
        draw.arc([x + 60 + j * 8, yy - 6, x + w - 60, yy + 8], 200, 340,
                 fill=(200, 210, 225), width=2)
    f_big = sans_b(30)
    t = "900,000+"
    tw = draw.textlength(t, font=f_big)
    draw.text((x + (w - tw) / 2, y + 14), t, font=f_big, fill=(255, 255, 255))
    f_sm = sans_b(11)
    s = "CUSTOMERS WITHOUT POWER"
    sw = draw.textlength(s, font=f_sm)
    draw.text((x + (w - sw) / 2, y + 52), s, font=f_sm, fill=(210, 220, 235))


def visual_cpi(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(47, 93, 90))
    # rising bars (Tokyo prices)
    for i, bh in enumerate((18, 26, 34, 44)):
        bx = x + 24 + i * 16
        draw.rectangle([bx, y + h - 12 - bh, bx + 10, y + h - 12], fill=GOLD)
    f_big = sans_b(28)
    t = "2.9%"
    draw.text((x + 104, y + 20), t, font=f_big, fill=(255, 255, 255))
    f_sm = sans_b(11)
    s = "CORE CPI \u00b7 NOV"
    draw.text((x + 104, y + 56), s, font=f_sm, fill=(220, 235, 230))


LEADS = [
    dict(n=1, title="EU deadlocked on budget and \u20ac45bn Ukraine loan",
         dek=("24 of 27 back the \u20ac45bn loan; Costa cuts \u20ac204bn; Germany "
              "ties a deal to all 27 joining. Decision due 17\u201318 Dec."),
         source="Reuters \u00b7 France 24", badge="ONGOING", utc="",
         visual=visual_eu),
    dict(n=2, title="Thanksgiving storm blacks out 900,000+",
         dek=("Outages still biting Fri 27 Nov UTC as crews restore power; "
              "81 mph gusts in Sea Bright, New Jersey. Macy's 100th parade "
              "delayed to Sat 28 Nov."),
         source="BBC \u00b7 Fox Weather", badge="CONFIRMED", utc="",
         visual=visual_storm),
    dict(n=3, title="Tokyo core prices up 2.9%, 16-month high",
         dek=("Core CPI 2.9% in Nov, fastest since Jul 2025; BOJ hike eyed "
              "at its 17\u201318 Dec meeting."),
         source="Reuters", badge="REPORTED", utc="",
         visual=visual_cpi),
]


def draw_leads(draw):
    y, h = 236, 232
    w = (CW - 2 * 12) // 3  # 317
    for i, lead in enumerate(LEADS):
        x = X0 + i * (w + 12)
        lead_card(draw, x, y, w, h, lead["n"], lead["title"], lead["dek"],
                  lead["source"], lead["badge"], lead["utc"], lead["visual"])

# ---------------------------------------------------------------- secondary cards
def mini_visual(draw, x, y, w, h, bg, big, small, fg=(255, 255, 255), shift=0):
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    f_big = sans_b(18)
    if shift:
        # left-aligned clear of the pin circle (used by Card 11 "14 COUNTS")
        draw.text((x + shift, y + 2), big, font=f_big, fill=fg)
        f_sm = sans_b(10)
        draw.text((x + shift, y + 21), small, font=f_sm, fill=fg)
        return
    tw = draw.textlength(big, font=f_big)
    draw.text((x + (w - tw) / 2, y + 2), big, font=f_big, fill=fg)
    f_sm = sans_b(10)
    sw = draw.textlength(small, font=f_sm)
    draw.text((x + (w - sw) / 2, y + 21), small, font=f_sm, fill=fg)


def mini_chart(draw, x, y, w, h, bg, big, small):
    # Small rising line chart. The arrow tail starts at x+32, right of the
    # pin circle (x+6..x+28); it never originates underneath the pin.
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    pts = [(x + 32, y + 24), (x + 42, y + 19), (x + 50, y + 21),
           (x + 58, y + 13), (x + 66, y + 8)]
    draw.line(pts, fill=INK, width=2)
    draw.polygon([(pts[-1][0] - 4, pts[-1][1] + 1), (pts[-1][0] + 5, pts[-1][1] + 1),
                  (pts[-1][0] + 1, pts[-1][1] - 5)], fill=INK)
    f_big = sans_b(18)
    draw.text((x + 74, y + 2), big, font=f_big, fill=INK)
    f_sm = sans_b(10)
    draw.text((x + 74, y + 21), small, font=f_sm, fill=INK)


SECONDARIES = [
    dict(n=4, title="NZ final count: hung parliament",
         dek="Coalition 65 of 130; needs Opportunity's 7 to govern.",
         source="Reuters \u00b7 AAP", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, NAVY, "65/130", "HUNG PARLIAMENT")),
    dict(n=5, title="Zelensky: US focus costs lives",
         dek="Patriot delays bite; Kyiv downs 70% of fast drones.",
         source="BBC", badge="REPORTED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, GREEN, "70%", "DRONES DOWNED")),
    dict(n=6, title="Brent near month high at $96.19",
         dek="WTI $85.41; Hormuz attacks lift supply fears.",
         source="Reuters", badge="REPORTED",
         vis=lambda d, x, y, w, h: mini_chart(d, x, y, w, h, (232, 214, 160), "$96.19", "BRENT / BARREL")),
    dict(n=7, title="Black Friday: cautious shoppers",
         dek="NRF: holiday sales seen up 4.2% to $1 trillion.",
         source="Reuters", badge="REPORTED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (122, 74, 33), "+4.2%", "HOLIDAY SALES")),
    dict(n=8, title="Japan Tobacco up 2% on bid talk",
         dek="Imperial Brands tie-up eyed; Imperial worth \u00a325.9bn.",
         source="Reuters \u00b7 BBG", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (74, 85, 104), "+2%", "TOBACCO BID")),
    dict(n=9, title="Australia passes 20% gas reservation",
         dek="East-coast exporters must reserve gas from 2028.",
         source="Reuters", badge="REPORTED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (47, 93, 90), "20%", "DOMESTIC GAS")),
    dict(n=10, title="NZ 131/4 at tea on Test day one",
         dek="Latham 59; Akash Deep strikes twice in Christchurch.",
         source="Reuters \u00b7 AFP", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, NAVY, "131/4", "NZ AT TEA")),
    dict(n=11, title="India cabinet meets on women's quota",
         dek="33% seats for women; Lok Sabha may grow to 850.",
         source="TNIE \u00b7 Jagran", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, BRICK, "33%", "WOMEN'S QUOTA")),
    dict(n=12, title="Victoria votes Sat; final day of campaign",
         dek="Coalition leads 57.5\u201342.5; One Nation bus tours Labor seats.",
         source="ABC \u00b7 Poll Bludger", badge="CONFIRMED",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, GOLD, "57.5%", "COALITION 2PP", fg=INK)),
    dict(n=13, title="Murmu begins six-day, three-state tour",
         dek="Kerala first: Kalady, then Thrissur; ends 2 Dec.",
         source="PIB", badge="OFFICIAL",
         vis=lambda d, x, y, w, h: mini_visual(d, x, y, w, h, (110, 42, 30), "6 DAYS", "3 STATES")),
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
    "EU picks Hernandez de Cos as next ECB chief (AP) [REPORTED]",
    "IAEA seeks ceasefire to repair Zaporizhzhia power link (Reuters) [REPORTED]",
    "Australia sanctions two over Iran-linked attacks (Reuters) [REPORTED]",
    "Taiwan votes in local elections Sat; China threat looms (Guardian) [REPORTED]",
    "Maryland: 1.9m told to save water after outages (AP) [REPORTED]",
    "Lagos bus fire kills 6, injures 12 (Vanguard) [REPORTED]",
    "Hamas says 1,700 killed in Gaza ceasefire breaches (Hamas) [CLAIM]",
    "Indonesia proposes 0.5% palm-oil export fee (Asean Coverage) [REPORTED]",
    "FIBA Asia Fri: Australia can clinch vs Iran (FIBA) [OFFICIAL] (SCHED)",
    "FIBA Asia Fri: NZ face Jordan; Philippines vs Syria (FIBA) [OFFICIAL] (SCHED)",
    "FIBA Americas Fri: Brazil-USA; Canada already clinched (FIBA) [OFFICIAL] (SCHED)",
    "Tata Trusts hearing Fri 3pm in Bombay HC (LawBeat) [REPORTED] (SCHED)",
    "Black Friday: Target gift cards for first 100 shoppers (TheStreet) [REPORTED]",
    "Qantas-Air NZ incident 25 Nov; ATSB probe opened 26 Nov (Guardian) [REPORTED]",
    "Philippines growth may hit 3% in 2026 (Asean Coverage) [REPORTED]",
    "Lyon set to be dropped for Perth Test (SMH) [CONFIRMED]",
    "Sandpapergate forum: no blame findings, no sanctions (Reuters) [CONFIRMED]",
    "UK vehicle output up 4.8% in Oct, SMMT says (Reuters) [REPORTED]",
    "SC to hear lamp-lighting contempt pleas Fri (The Hindu) [REPORTED]",
    "India SC: judicial member must sit on PMLA bench (The Hindu) [REPORTED]",
    "Child marriage: first global day marked 27 Nov (UN) [OFFICIAL]",
    "Rising Stars semi: Shaheens vs Bangladesh A, Doha (ACC) [OFFICIAL] (SCHED)",
    "Canada BC forestry package due; details embargoed (NRCan) [OFFICIAL] (SCHED)",
    "Nigeria: 58m fake emergency calls in 2025 (Punch) [REPORTED]",
]


def draw_briefs(draw):
    f_sec = sans_b(15)
    title = "ALSO ON FRIDAY 27 NOVEMBER"
    tw = draw.textlength(title, font=f_sec)
    tx = X0 + (CW - tw) / 2
    draw.text((tx, 698), title, font=f_sec, fill=INK)
    draw.line([(X0, 705), (tx - 10, 705)], fill=HAIR + (64,), width=1)
    draw.line([(tx + tw + 10, 705), (X1, 705)], fill=HAIR + (64,), width=1)
    f_br = sans(11)
    col_w = (CW - 24) // 2
    for i, b in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        x = X0 + col * (col_w + 24)
        y = 718 + row * 12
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
    # Asia: ring traced clockwise from the Arctic; the western edge runs
    # (30,36) -> (28,45) -> (28,55) -> (29,62) -> close (30,70), so there
    # is NO long straight closing edge down lon 30 (the old E-Europe seam).
    # Northern India is traced explicitly (66,25)->(57,27)->(54,29)->(50,30)
    # so New Delhi (77.2E, 28.6N) falls on land, not in the sea.
    [(30, 70), (40, 68), (60, 70), (75, 73), (90, 75), (110, 77), (130, 72),
     (160, 70), (178, 65), (162, 60), (158, 52), (142, 50), (140, 40),
     (130, 35), (127, 40), (120, 32), (110, 20), (105, 10), (100, 8),
     (97, 15), (92, 20), (88, 22), (86, 20), (80, 13), (77, 8),
     (74, 12), (72, 20), (68, 23), (66, 25), (61, 25), (57, 27),
     (54, 29), (50, 30), (48, 30), (44, 29), (40, 20), (39, 15),
     (35, 28), (36, 36), (30, 36), (28, 45), (28, 55), (29, 62)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19), (142, -11),
     (135, -12), (130, -13), (122, -14), (114, -20)],
]

# Island groups the mainland polygons miss: UK + Ireland, Japan,
# Philippines, Indonesia, New Zealand.
ISLANDS = [
    # Great Britain
    [(-5.7, 50.0), (-3.5, 53.3), (-5.0, 56.0), (-3.0, 58.6), (-1.5, 57.5),
     (0.5, 52.8), (1.7, 51.1), (-1.0, 50.7), (-4.0, 50.3)],
    # Ireland
    [(-10.0, 51.5), (-6.0, 55.3), (-5.5, 54.0), (-8.0, 51.5)],
    # Japan (Hokkaido -> Kyushu arc). East-coast points sit at lon 140-141
    # around Tokyo Bay, so Tokyo (139.7E, 35.7N) falls on land, not in
    # the Pacific east of the islands.
    [(130.0, 31.0), (131.5, 33.0), (133.5, 34.0), (135.5, 34.5),
     (137.5, 35.0), (140.0, 35.5), (141.0, 37.0), (141.5, 39.0),
     (142.0, 41.0), (143.0, 43.0), (145.0, 44.5), (143.0, 45.5),
     (141.0, 43.0), (140.0, 40.0), (139.0, 38.0), (137.0, 36.5),
     (135.0, 35.0), (133.0, 34.0), (130.5, 32.0)],
    # Philippines (Luzon)
    [(120.0, 18.0), (121.5, 18.5), (122.0, 16.0), (122.0, 14.0),
     (121.0, 13.5), (120.0, 14.5), (119.5, 16.5)],
    # Philippines (Mindanao)
    [(122.5, 7.0), (124.0, 8.0), (126.0, 7.0), (125.0, 6.0), (122.0, 6.5)],
    # Indonesia (Sumatra)
    [(95.0, 5.0), (98.0, 3.0), (101.0, 0.0), (104.0, -3.0), (106.0, -6.0),
     (103.0, -5.0), (100.0, -1.0), (97.0, 3.0)],
    # Indonesia (Java)
    [(105.5, -6.8), (108.0, -7.0), (111.0, -7.5), (114.0, -7.8),
     (114.5, -8.5), (111.0, -8.0), (107.0, -7.5)],
    # Indonesia (Borneo)
    [(109.0, 1.0), (111.0, 2.0), (114.0, 3.0), (117.0, 4.0), (118.0, 1.0),
     (117.0, -2.0), (114.0, -3.0), (110.0, -3.0), (109.0, 0.0)],
    # Indonesia (Sulawesi)
    [(119.0, 0.0), (121.0, 1.0), (123.0, 0.5), (120.5, -2.0), (120.0, -4.0),
     (119.5, -5.5), (119.0, -2.0)],
    # Indonesia (New Guinea)
    [(131.0, -1.0), (136.0, -2.0), (141.0, -3.0), (146.0, -6.0),
     (150.0, -8.0), (147.0, -9.0), (141.0, -8.0), (136.0, -4.0), (132.0, -2.0)],
    # New Zealand
    [(167.0, -45.0), (169.0, -43.0), (171.0, -41.5), (173.0, -39.0),
     (175.0, -38.0), (176.0, -37.5), (178.0, -38.0), (175.0, -40.0),
     (173.0, -42.0), (170.0, -44.0), (167.0, -46.0)],
]

# (number, lon, lat, dx, dy) - dx/dy in px offsets for clustered pins; leader line
# connects the true spot to the offset pin. True spots come from the
# equirectangular projection in draw_map (see PIN TABLE in the reviser
# notes); every offset pin centre was checked to sit >= 14 px from every
# other pin centre (pin radius 7) and >= 7 px inside the inner frame.
PINS = [
    (1, 4.4, 50.9, 0, 0),        # Brussels
    (2, -74.0, 40.7, 0, 0),      # New York
    (3, 139.7, 35.7, 0, 0),      # Tokyo (CPI)
    (4, 174.8, -41.3, -16, -20), # Wellington (NZ election; pin in Coral Sea, clear of Australia)
    (5, 30.5, 50.45, 0, 0),      # Kyiv (Zelensky)
    (6, 1.5, 60.5, -14, -8),     # North Sea (Brent)
    (7, -87.6, 41.9, -14, 8),    # Chicago (Black Friday)
    (8, 139.7, 35.7, 0, 16),     # Tokyo (Japan Tobacco; same city as 3)
    (9, 149.1, -35.3, -20, 8),   # Canberra (gas)
    (10, 172.6, -43.5, -2, 10),  # Christchurch (Test)
    (11, 77.2, 28.6, 0, -12),    # New Delhi (cabinet)
    (12, 145.0, -37.8, 8, 4),    # Melbourne (Victoria)
    (13, 76.27, 9.93, 0, 10),    # Kochi (Murmu tour starts in Kerala)
]


def draw_map(draw, x0, y0, w, h):
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=MAPSEA, outline=HAIR + (64,), width=1)
    mx0, my0 = x0 + 4, y0 + 4
    mw, mh = w - 8, h - 8

    # Equirectangular over the whole world: x = left + (lon+180)/360*width,
    # y = top + (90-lat)/180*height. Land polygons AND pins share this
    # projection, so a pin at a place's true lat/lon lands on its land.
    def proj(lon, lat):
        px = mx0 + (lon + 180.0) * mw / 360.0
        py = my0 + (90.0 - lat) * mh / 180.0
        return px, py

    for cont in CONTINENTS + ISLANDS:
        pts = [proj(lon, lat) for lon, lat in cont]
        draw.polygon(pts, fill=MAPLAND, outline=GREY)
    f_pin = sans_b(9)
    # pass 1: leader lines + true-spot dots (a dot per true spot; the
    # numbered circles below may be offset for clusters)
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        if dx or dy:
            cx, cy = px + dx, py + dy
            draw.line([(px, py), (cx, cy)], fill=GREY, width=1)
        draw.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=INK)
    # pass 2: numbered pins on top (radius 7)
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BRICK,
                     outline=(255, 255, 255), width=1)
        s = str(n)
        tw = draw.textlength(s, font=f_pin)
        draw.text((cx - tw / 2, cy - 5), s, font=f_pin, fill=(255, 255, 255))


DATE_CHECK_ITEMS = [
    "Shenzhou-24 launch (25 Nov) \u2014 not 27 Nov",
    "Cikande factory fire (21 Nov) \u2014 no new toll 27 Nov",
    "US tariffs on 14 partners (25 Nov) \u2014 reactions only",
    "Miss Universe 2026 (24 Nov) \u2014 not 27 Nov",
    "Spain election (29 Nov) \u2014 not yet held",
    "Duterte ICC trial (30 Nov) \u2014 not yet held",
    "Guinea-Bissau vote delayed to 2028 (26 Nov)",
]


def draw_bottom(draw):
    y0, y1 = 866, 998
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
    iy = y0 + 54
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
    src = ("Sources: Reuters, AP, BBC, France 24, Guardian, ABC, TNIE, "
           "FIBA, ACC, UN, PIB, LawBeat + wires per story.")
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
