#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build-time renderer for the entry image (dev machine only; uses PIL).

The submitted program (main.py) is standard-library only: it copies the
pre-rendered entry.png asset to the output directory, as the competition
rules explicitly allow ("a repository holding the image and a one-line
program that copies it there"). This script is kept in the repository so
the image can be reproduced and revised.

Newspaper front-page style, adapted from the submitted 23 November 2026
entry (entry-news/) with entirely new copy for Thursday 26 November 2026.
Every depicted claim was verified against two independent sources; see
SOURCES.md for the outlet, URL and confirming wording of each claim.

Fact-check notes (see SOURCES.md for detail):
- Hormuz: the two-tanker mine strike is Iran's Revolutionary Guards'
  claim, carried by Tasnim; it is NOT independently confirmed. The image
  says "Iran says" and notes the claim is unconfirmed outside Iran.
  UKMTO separately confirmed a projectile hit a tanker east of Khasab.
- Cairo: the tanker crashed on Wednesday evening (25 Nov); the toll of
  31 killed and 21 injured was confirmed and reported on Thursday 26 Nov.
- Kyiv: strikes fell overnight 25-26 Nov; seven wounded, two seriously.
- Gaza: "at least nine" killed overnight (Reuters); Al Jazeera's later
  count was ten. The lower, earlier figure is used.
- Kuwait/Jazan: Kuwait and Italy blame Iran for the Kuwait drone attack;
  Iran denies it. The Jazan strike is blamed on the Houthis by the
  Saudi-led coalition.
- UK migration: ONS provisional estimate, year ending June 2026.
- Bogor: the flood happened Monday 23 Nov; the toll of 13 dead and 13
  missing was confirmed on Thursday 26 Nov.
"""
import os
from PIL import Image, ImageDraw, ImageFont

# ================= fonts and palette =================

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

INK = (24, 28, 38)
BODY = (46, 50, 60)
PAPER = (247, 243, 234)
CARD = (255, 253, 248)
NAVY = (18, 38, 74)
AMBER = (255, 196, 64)
RULE_SOFT = (178, 172, 158)
WHITE = (255, 255, 255)


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading=1.16):
    """Draw wrapped text; return the y just past the last line."""
    x, y = xy
    lh = int(fnt.size * leading)
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def n_lines(draw, text, fnt, max_w):
    return len(wrap(draw, text, fnt, max_w))


# ================= icons (white line-art on a coloured chip) =================

def _globe(d, cx, cy, r, fg, w):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fg, width=w)
    d.line([cx - r, cy, cx + r, cy], fill=fg, width=max(2, w - 1))
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r], outline=fg, width=max(2, w - 1))
    yy = int(r * 0.52)
    d.line([cx - int(r * 0.86), cy - yy, cx + int(r * 0.86), cy - yy], fill=fg, width=max(2, w - 1))
    d.line([cx - int(r * 0.86), cy + yy, cx + int(r * 0.86), cy + yy], fill=fg, width=max(2, w - 1))


def _ship(d, cx, cy, r, fg, w):
    hull = [(cx - r, cy - r * 0.05), (cx + r, cy - r * 0.05),
            (cx + r * 0.7, cy + r * 0.4), (cx - r * 0.7, cy + r * 0.4)]
    d.polygon(hull, fill=fg)
    d.rectangle([cx - r * 0.42, cy - r * 0.55, cx + r * 0.05, cy - r * 0.05], fill=fg)
    d.line([cx + r * 0.42, cy - r * 0.85, cx + r * 0.42, cy - r * 0.05], fill=fg, width=w)
    d.line([cx - r * 0.85, cy + r * 0.72, cx - r * 0.3, cy + r * 0.72], fill=fg, width=max(2, w - 1))
    d.line([cx - r * 0.12, cy + r * 0.72, cx + r * 0.43, cy + r * 0.72], fill=fg, width=max(2, w - 1))
    d.line([cx + r * 0.6, cy + r * 0.72, cx + r * 0.9, cy + r * 0.72], fill=fg, width=max(2, w - 1))


def _building(d, cx, cy, r, fg, w):
    x0, y0, x1, y1 = cx - r * 0.55, cy - r, cx + r * 0.55, cy + r * 0.8
    d.rectangle([x0, y0, x1, y1], outline=fg, width=w)
    s = r * 0.22
    for r_ in range(3):
        for c_ in range(2):
            wx = x0 + r * 0.18 + c_ * r * 0.42
            wy = y0 + r * 0.22 + r_ * r * 0.5
            d.rectangle([wx, wy, wx + s * 0.8, wy + s * 0.8], fill=fg)
    d.line([cx + r * 0.1, y0, cx - r * 0.05, cy - r * 0.2, cx + r * 0.18, cy + r * 0.25,
            cx - r * 0.02, y1], fill=fg, width=max(2, w - 1))
    d.line([cx - r, cy + r, cx + r, cy + r], fill=fg, width=w)


def _anchor(d, cx, cy, r, fg, w):
    rr = r * 0.22
    d.ellipse([cx - rr, cy - r, cx + rr, cy - r + 2 * rr], outline=fg, width=w)
    d.line([cx, cy - r + 2 * rr, cx, cy + r * 0.75], fill=fg, width=w)
    d.line([cx - r * 0.55, cy - r * 0.35, cx + r * 0.55, cy - r * 0.35], fill=fg, width=w)
    d.arc([cx - r * 0.8, cy - r * 0.1, cx + r * 0.8, cy + r * 1.15], 20, 160, fill=fg, width=w)
    d.polygon([(cx - r * 0.8, cy + r * 0.32), (cx - r * 0.52, cy + r * 0.3),
               (cx - r * 0.72, cy + r * 0.62)], fill=fg)
    d.polygon([(cx + r * 0.8, cy + r * 0.32), (cx + r * 0.52, cy + r * 0.3),
               (cx + r * 0.72, cy + r * 0.62)], fill=fg)


def _drone(d, cx, cy, r, fg, w):
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        px, py = cx + dx * r * 0.72, cy + dy * r * 0.62
        d.line([cx, cy, px, py], fill=fg, width=w)
        pr = r * 0.3
        d.ellipse([px - pr, py - pr * 0.45, px + pr, py + pr * 0.45], outline=fg, width=max(2, w - 1))
    d.rectangle([cx - r * 0.3, cy - r * 0.22, cx + r * 0.3, cy + r * 0.22], outline=fg, width=w)
    d.ellipse([cx - r * 0.1, cy - r * 0.1, cx + r * 0.1, cy + r * 0.1], fill=fg)


def _flame(d, cx, cy, r, fg, w):
    shape = [(0.0, -1.0), (0.3, -0.5), (0.58, -0.08), (0.62, 0.3),
             (0.45, 0.72), (0.2, 0.92), (-0.2, 0.92), (-0.45, 0.72),
             (-0.62, 0.3), (-0.55, -0.1), (-0.28, -0.42)]
    pts = [(cx + x * r * 0.9, cy + y * r) for x, y in shape]
    d.polygon(pts, outline=fg, width=w)
    inner = [(x * 0.45, y * 0.45 + 0.38) for x, y in shape]
    d.polygon([(cx + x * r * 0.9, cy + y * r) for x, y in inner], fill=fg)


def _pick(d, cx, cy, r, fg, w):
    # Crossed pickaxes over a mine shaft: two diagonal handles, two heads.
    d.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7], fill=fg, width=w)
    d.line([cx + r * 0.7, cy + r * 0.7, cx - r * 0.7, cy - r * 0.7], fill=fg, width=w)
    d.arc([cx - r, cy - r, cx + r * 0.1, cy + r * 0.1], 180, 270, fill=fg, width=w)
    d.arc([cx - r * 0.1, cy - r, cx + r, cy + r * 0.1], 270, 360, fill=fg, width=w)
    d.line([cx - r, cy + r * 0.85, cx + r, cy + r * 0.85], fill=fg, width=max(2, w - 1))


def _chart(d, cx, cy, r, fg, w):
    d.line([cx - r, cy + r * 0.85, cx + r, cy + r * 0.85], fill=fg, width=max(2, w - 1))
    pts = [(cx - r * 0.9, cy - r * 0.5), (cx - r * 0.45, cy - r * 0.05),
           (cx - r * 0.05, cy + r * 0.45), (cx + r * 0.35, cy + r * 0.1),
           (cx + r * 0.85, cy - r * 0.7)]
    d.line(pts, fill=fg, width=w)
    d.polygon([(cx + r * 0.85, cy - r * 0.7), (cx + r * 0.6, cy - r * 0.62),
               (cx + r * 0.78, cy - r * 0.42)], fill=fg)


ICONS = {"globe": _globe, "ship": _ship, "building": _building,
         "anchor": _anchor, "drone": _drone, "flame": _flame,
         "pick": _pick, "chart": _chart}


def icon_chip(d, kind, x, y, size, bg, fg=WHITE):
    """Draw a square chip with a centred white line icon."""
    d.rectangle([x, y, x + size, y + size], fill=bg)
    r = size * 0.36
    w = max(2, size // 16)
    ICONS[kind](d, x + size / 2, y + size / 2, r, fg, w)


# ================= story copy (fact-checked, see SOURCES.md) =================

TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "THURSDAY · 26 NOVEMBER 2026"

# Category colours: war=red, disaster=purple, diplomacy=amber,
# migration=blue, markets=navy.
CAT = {
    "war": (178, 34, 44),
    "diplomacy": (176, 96, 16),
    "disaster": (146, 44, 120),
    "migration": (30, 92, 140),
    "markets": (18, 38, 74),
}

LEAD = {
    "kicker": "STRAIT OF HORMUZ · GULF CRISIS",
    "cat": "war",
    "icon": "anchor",
    "place": "Strait of Hormuz",
    "headline": "TWO TANKERS HIT BY MINES",
    "body": ("Iran says two tankers exploded and caught fire off Khasab, "
             "Oman; one carried over 2 million barrels of crude. "
             "Unconfirmed outside Iran."),
    "quote": "Oil prices jump as shipping fears grow.",
    "short": "Iran says two tankers hit mines; claim unconfirmed",
}

STORIES = [
    {
        "kicker": "CAIRO, EGYPT · DISASTER", "cat": "disaster", "icon": "flame",
        "place": "Cairo, Egypt",
        "headline": "Tanker fire kills at least 31 in Cairo",
        "body": ("A fuel tanker crashed on the Ring Road and burst into "
                 "flames, engulfing dozens of vehicles; 21 were injured."),
        "short": "Ring Road blaze engulfs dozens of vehicles",
    },
    {
        "kicker": "KYIV, UKRAINE · WAR", "cat": "war", "icon": "building",
        "place": "Kyiv, Ukraine",
        "headline": "Missiles hit Kyiv shopping centre",
        "body": ("Overnight ballistic strikes wound seven, two seriously; "
                 "Russia launched 113 drones across Ukraine."),
        "short": "Seven wounded; 113 drones launched overnight",
    },
    {
        "kicker": "GAZA · MIDDLE EAST", "cat": "war", "icon": "drone",
        "place": "Gaza",
        "headline": "Israeli strikes kill at least nine in Gaza",
        "body": ("A Hamas-appointed deputy education minister is among "
                 "the dead in a third straight night of attacks."),
        "short": "Third straight night of strikes despite ceasefire",
    },
    {
        "kicker": "GULF · ATTACKS WIDEN", "cat": "war", "icon": "ship",
        "place": "Kuwait and Saudi Arabia",
        "headline": "Two Italians killed in Kuwait drone attack",
        "body": ("Kuwait and Italy blame Iran; Tehran denies it. A Houthi "
                 "projectile kills one worker at a Saudi refinery."),
        "short": "Iran denies Kuwait role; one killed at Jazan refinery",
    },
    {
        "kicker": "LONDON · MIGRATION", "cat": "migration", "icon": "globe",
        "place": "London, UK",
        "headline": "UK net migration falls to 77,000",
        "body": ("Lowest since 1997 outside the pandemic, official "
                 "figures show; down from 204,000 a year earlier."),
        "short": "Lowest since 1997 outside the pandemic",
    },
    {
        "kicker": "BOGOR, INDONESIA · DISASTER", "cat": "disaster", "icon": "pick",
        "place": "Bogor, Indonesia",
        "headline": "Mine flood kills 13; 13 still missing",
        "body": ("Heavy rain flooded an illegal gold mine, trapping 26 "
                 "workers 100 metres underground; rescuers keep searching."),
        "short": "26 trapped 100 metres underground in illegal mine",
    },
]

MARKETS = {
    "kicker": "MARKETS", "cat": "markets", "icon": "chart",
    "place": "Oil markets",
    "headline": "Brent nears $97 as Gulf fears grow",
    "body": ("Brent crude nears $97 as Gulf fears grow · U.S. markets "
             "shut for Thanksgiving"),
    "short": "Brent nears $97 · U.S. markets shut for Thanksgiving",
}

# ================= render =================

W = H = 1024
M = 28
RED = CAT["war"]
warn = []

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------------- masthead (classic newspaper) ----------------
d.rectangle([M, 16, W - M, 21], fill=INK)
d.rectangle([M, 26, W - M, 28], fill=INK)
tf = F(SERIF_B, 63)
tw = d.textlength(TITLE, font=tf)
d.text(((W - tw) / 2, 34), TITLE, font=tf, fill=INK)
df = F(SANS_B, 32)
dw = d.textlength(DATE_LINE, font=df)
d.text(((W - dw) / 2, 106), DATE_LINE, font=df, fill=RED)
d.rectangle([M, 146, W - M, 148], fill=INK)
d.rectangle([M, 152, W - M, 157], fill=INK)

# ---------------- lead story ----------------
LY, LH = 168, 216
d.rectangle([M, LY, W - M, LY + LH], fill=CARD, outline=INK, width=3)
PW = 196
d.rectangle([M, LY, M + PW, LY + LH], fill=CAT[LEAD["cat"]])
icon_chip(d, LEAD["icon"], M + 58, LY + 26, 80, CAT[LEAD["cat"]])
d.text((M + PW / 2, LY + 122), "HORMUZ", font=F(SANS_B, 24), fill=WHITE, anchor="ma")
d.text((M + PW / 2, LY + 156), "GULF", font=F(SANS_B, 20), fill=(245, 200, 200), anchor="ma")
d.text((M + PW / 2, LY + 184), "CRISIS", font=F(SANS_B, 20), fill=(245, 200, 200), anchor="ma")
x = M + PW + 24
tx_w = W - M - x - 20
d.text((x, LY + 14), LEAD["kicker"], font=F(SANS_B, 21), fill=RED)
hf = F(SERIF_B, 47)
hl = wrap(d, LEAD["headline"], hf, tx_w)
if len(hl) > 2:
    warn.append(f"lead headline {len(hl)} lines")
y = LY + 46
for ln in hl:
    d.text((x, y), ln, font=hf, fill=INK)
    y += 52
bf = F(SANS_R, 23)
bl = wrap(d, LEAD["body"], bf, tx_w)
if len(bl) > 3:
    warn.append(f"lead body {len(bl)} lines")
for ln in bl:
    d.text((x, y + 4), ln, font=bf, fill=BODY)
    y += 27
qf = F(SERIF_I, 23)
d.text((x, LY + LH - 40), LEAD["quote"], font=qf, fill=NAVY)
if y + 4 > LY + LH - 44:
    warn.append("lead body crowds the quote line")

# ---------------- story cards ----------------
GY = LY + LH + 12
CW, CHH, GAP = 484, 178, 8
body_f = F(SANS_R, 19)
head_f = F(SERIF_B, 26)
kick_f = F(SANS_B, 19)
for i, s in enumerate(STORIES):
    col, row = i % 2, i // 2
    x0 = M + col * (CW + GAP)
    y0 = GY + row * (CHH + GAP)
    d.rectangle([x0, y0, x0 + CW, y0 + CHH], fill=CARD, outline=RULE_SOFT, width=2)
    icon_chip(d, s["icon"], x0 + 12, y0 + 10, 34, CAT[s["cat"]])
    d.text((x0 + 56, y0 + 16), s["kicker"], font=kick_f, fill=CAT[s["cat"]])
    hl = wrap(d, s["headline"], head_f, CW - 24)
    if len(hl) > 2:
        warn.append(f"card {i} headline {len(hl)} lines")
    y = y0 + 50
    for ln in hl:
        d.text((x0 + 12, y), ln, font=head_f, fill=INK)
        y += 28
    bl = wrap(d, s["body"], body_f, CW - 24)
    if len(bl) > 3:
        warn.append(f"card {i} body {len(bl)} lines")
    yy = y0 + 108
    for ln in bl:
        d.text((x0 + 12, yy), ln, font=body_f, fill=BODY)
        yy += 20
    if yy > y0 + CHH - 5:
        warn.append(f"card {i} body overflows card")

# ---------------- markets strip ----------------
MY = GY + 3 * (CHH + GAP) + 8
d.rectangle([M, MY, W - M, MY + 46], fill=NAVY)
d.text((M + 16, MY + 5), "MARKETS", font=F(SANS_B, 15), fill=AMBER)
mf = F(SANS_B, 18)
mt = "Brent crude nears $97 as Gulf fears grow · U.S. markets shut for Thanksgiving"
if d.textlength(mt, font=mf) > W - 2 * M - 32:
    warn.append("markets line too wide")
d.text((M + 16, MY + 22), mt, font=mf, fill=WHITE)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.quantize(colors=256, method=Image.MEDIANCUT).save(out, optimize=True)
print("wrote", out, os.path.getsize(out), "bytes")
for w_ in warn:
    print("WARN:", w_)
if not warn:
    print("fit check: clean")
