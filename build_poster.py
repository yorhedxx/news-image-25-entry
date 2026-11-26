#!/usr/bin/env python3
"""Build the News Image 25 Nov 2026 front page — v4, champion-pattern rebuild.

Layout, box sizes and typography follow the measured format of the
24 Nov round-3 leaders (see ../v3-study/UKURAN-LEADERS.md): margin 14,
content width 996, Liberation Serif masthead 64, hero boxes 326 wide,
mid boxes 192 wide in rows of 5+5, ALSO list in 2 columns + map box,
DATE CHECK box, status legend, navy footer bar.

All stories, headlines, bodies and illustrations are our own original
work, verified in ../SOURCES.md. Deterministic: fixed data, no
randomness, no clock, no network. Renders entry-v3.png and entry.png
(byte-identical copies) next to this script.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
OUT1 = os.path.join(BASE, "entry-v4.png")
OUT2 = os.path.join(BASE, "entry.png")
MAP_DOTS = os.path.join(BASE, "map-dots.json")

CREAM = (247, 243, 232)
PAPER = (252, 250, 244)
NAVY = (14, 34, 68)
INK = (26, 26, 26)
GREY = (90, 90, 86)
DGREY = (60, 60, 58)
RED = (164, 30, 34)
AMBER = (242, 183, 5)
LIGHTMAP = (226, 233, 240)
BORDER = (210, 204, 188)
AUDIT_BG = (238, 232, 216)

REGION_COLORS = {
    "NORTH AMERICA": (176, 58, 72),
    "WESTERN EUROPE": (31, 95, 180),
    "EASTERN EUROPE": (106, 168, 220),
    "LATIN AMERICA": (199, 62, 130),
    "MIDDLE EAST": (217, 123, 41),
    "AFRICA": (46, 125, 79),
    "EAST ASIA": (122, 79, 163),
    "OCEANIA": (42, 138, 138),
    "WORLD & SPACE": (90, 107, 124),
}

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
_cache = {}


def font(size, bold=False, serif=True, italic=False):
    key = (size, bold, serif, italic)
    if key not in _cache:
        if serif:
            name = ("LiberationSerif-BoldItalic.ttf" if bold and italic else
                    "LiberationSerif-Bold.ttf" if bold else
                    "LiberationSerif-Italic.ttf" if italic else
                    "LiberationSerif-Regular.ttf")
        else:
            name = ("LiberationSans-BoldItalic.ttf" if bold and italic else
                    "LiberationSans-Bold.ttf" if bold else
                    "LiberationSans-Italic.ttf" if italic else
                    "LiberationSans-Regular.ttf")
        _cache[key] = ImageFont.truetype(FONT_DIR + name, size)
    return _cache[key]


def fit_size(draw, s, max_w, start, bold=False, serif=True, italic=False):
    size = start
    while size > 8 and draw.textlength(s, font=font(size, bold, serif, italic)) > max_w:
        size -= 1
    return size


def wrap(s, f, max_w, draw):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def trunc(draw, s, f, max_w, suffix="..."):
    if draw.textlength(s, font=f) <= max_w:
        return s
    while s and draw.textlength(s + suffix, font=f) > max_w:
        s = s[:-1]
    return s + suffix


def chip(draw, x, y, label, fill, fg=(255, 255, 255), f=None, pad=5, h=16):
    f = f or font(9, bold=True, serif=False)
    w = int(draw.textlength(label, font=f)) + pad * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + pad, y + (h - f.size) // 2 - 1), label, font=f, fill=fg)
    return w


STATUS_COLORS = {"CONFIRMED": (34, 110, 60), "OFFICIAL": (31, 95, 180),
                 "REPORTED": (96, 104, 112), "CLAIM": (176, 94, 0),
                 "SCHEDULED": (122, 79, 163), "ONGOING": (164, 30, 34),
                 "ON RECORD": (90, 107, 124)}


def status_chip_r(draw, x_right, y, status, fsize=9, h=14):
    """Draw a status chip right-aligned at x_right; returns its left edge."""
    f = font(fsize, bold=True, serif=False)
    w = int(draw.textlength(status, font=f)) + 10
    chip(draw, x_right - w, y, status, STATUS_COLORS.get(status, (90, 107, 124)),
         f=f, h=h)
    return x_right - w


# ---------------------------------------------------------------- data
# Poster numbering follows the submitted v2 poster: heroes renumbered
# 1-3 (Shenzhou, Hormuz, PCE); cards and ALSO keep SOURCES.md numbers.
HEROES = [
    dict(num=1, place="JIUQUAN, CHINA", topic="SPACE", region="WORLD & SPACE",
         status="REPORTED", scene="rocket",
         head="Pakistan's first astronaut reaches orbit",
         body="Long March-2F lifts off 00:18 UTC; Muhammad Zeeshan Ali, 40, "
              "is the first Pakistani in orbit.",
         src="Reuters"),
    dict(num=2, place="STRAIT OF HORMUZ", topic="ENERGY", region="MIDDLE EAST",
         status="CLAIM", scene="tanker",
         head="Mines stalk Hormuz as Riyadh tower is hit again",
         body="Iran's Guards say a ship hit a mine near Hormuz; a Houthi "
              "strike wounds 11 at Riyadh's PIF Tower.",
         src="DeepDraft"),
    dict(num=3, place="MADRID, SPAIN", topic="FOOTBALL", region="WESTERN EUROPE",
         status="REPORTED", scene="stadium",
         head="Real Madrid thrash PSV 5-1",
         body="From 0-1 down at the Bernabeu: Valverde, Bellingham, "
              "Mbappe x2 and Vinicius turn it into a rout.",
         src="Reuters"),
]

MEDIUM = [
    dict(num=4, place="CANBERRA", topic="ECONOMY", region="OCEANIA",
         status="CONFIRMED", scene="cpi",
         head="Australia inflation jumps to 4.9%",
         body="October CPI beats the 4.8% forecast; power +25.2%.",
         src="ABS · WSJ"),
    dict(num=5, place="TOKYO", topic="MARKETS", region="EAST ASIA",
         status="REPORTED", scene="nikkei",
         head="Nikkei falls 2.8% on Wednesday",
         body="Chips drag the index to 57,009; Advantest -12%.",
         src="WSJ"),
    dict(num=6, place="WASHINGTON", topic="ECON", region="NORTH AMERICA",
         status="SCHEDULED", scene="calendar",
         head="America's inflation verdict due tonight",
         body="PCE + Q3 GDP print 13:30 UTC: PCE 3.8% y/y, core 3.2%, "
              "GDP 3.4% expected.",
         src="BEA schedule"),
    dict(num=7, place="LAUSANNE", topic="FOOTBALL", region="AFRICA",
         status="OFFICIAL", scene="trophy",
         head="Senegal restored as AFCON champions",
         body="CAS overturns CAF's forfeit ruling; the 1-0 final stands.",
         src="Reuters"),
    dict(num=8, place="NEW YORK", topic="WEATHER", region="NORTH AMERICA",
         status="REPORTED", scene="storm",
         head="Nor'easter threatens Thanksgiving",
         body="Rain 1 in/hr, 50 mph gusts, king-tide flooding.",
         src="Reuters"),
    dict(num=10, place="WASHINGTON", topic="TRADE", region="WORLD & SPACE",
         status="REPORTED", scene="tariff",
         head="Trump tariff findings imminent",
         body="Section 301 probe of 16 partners; new duties expected.",
         src="Reuters"),
    dict(num=11, place="IOWA", topic="SAFETY", region="NORTH AMERICA",
         status="SCHEDULED", scene="blast",
         head="Army to blast 68 barrels of lead azide",
         body="9 a.m. CT detonation; five-mile evacuation urged.",
         src="CNN"),
    dict(num=12, place="LONDON", topic="MARKETS", region="WORLD & SPACE",
         status="REPORTED", scene="gold",
         head="Gold slips to $3,544 before PCE",
         body="Spot -0.3% as December hike odds firm; silver $40.79.",
         src="Reuters"),
    dict(num=13, place="SAN JOSE", topic="CHIPS", region="WORLD & SPACE",
         status="REPORTED", scene="chipdown",
         head="Nvidia bounce fades; shares -6%",
         body="Nasdaq -1.5% Tuesday as the relief rally fizzles.",
         src="Reuters"),
    dict(num=14, place="CARTAGENA", topic="CRIME", region="LATIN AMERICA",
         status="CONFIRMED", scene="store",
         head="Hostages held in Cartagena store",
         body="~20 still held after a failed truck robbery; snipers out.",
         src="AP · Reuters"),
]

# ALSO: stories 9 and 15 (moved from the medium grid) plus 16-36,
# SOURCES.md numbering preserved. 23 items, split 12 / 11 by column.
ALSO = [
    (9,  "Palm Beach", "Trump meets NATO chief Rutte in Florida", "Reuters", "NORTH AMERICA"),
    (15, "London", "BoE's Bailey faces MPs at 14:15 GMT", "Parliament", "WESTERN EUROPE"),
    (16, "Venezuela", "Citi weighs a return, Bloomberg reports", "Reuters", "LATIN AMERICA"),
    (17, "Huawei", "US jury convicts Huawei of trade-secret theft, fraud", "AP", "EAST ASIA"),
    (18, "CIA", "Unclassified CIA system breached in a cyberattack", "AP", "NORTH AMERICA"),
    (19, "Washington", "Trump awards Giuliani Medal of Freedom", "Reuters", "NORTH AMERICA"),
    (20, "Vatican", "Vatican releases excerpts of Pope Francis' diary", "AP", "WORLD & SPACE"),
    (21, "US", "Trump pardons turkeys Freedom & Feathers", "Reuters", "NORTH AMERICA"),
    (22, "Gaza", "Gaza camps flood; WAFA: food-vehicle strike kills 4", "WAFA", "MIDDLE EAST"),
    (23, "Moscow", "Putin vows revenge for refinery hits", "Independent", "EASTERN EUROPE"),
    (24, "Poland", "Poland blames Russia for drone incursion", "Independent", "EASTERN EUROPE"),
    (25, "Beijing", "China extends gallium ban suspension 2 months", "Argus", "EAST ASIA"),
    (26, "Blue Nile", "Sudan war: Tasis forces claim a Blue Nile base", "Citizen", "AFRICA"),
    (27, "Germany", "Germany's detailed Q3 GDP due 07:00 GMT", "Reuters", "WESTERN EUROPE"),
    (28, "Washington", "Treasury sells $44bn of 7-year notes", "Reuters", "NORTH AMERICA"),
    (29, "Fed", "Federal Reserve Beige Book due 14:00 ET", "Fed", "NORTH AMERICA"),
    (30, "US", "US new home sales (October) due 10:00 ET", "Census", "NORTH AMERICA"),
    (31, "Wall Street", "Dow tops 50,000; Nasdaq -1.5%, S&P -0.5%", "Reuters", "WORLD & SPACE"),
    (32, "Zimbabwe", "Uebert Angel arrested, report says", "Radio Gen.", "AFRICA"),
    (33, "New Zealand", "Drugs in soup sachets: ~250kg seized", "NZ Police", "OCEANIA"),
    (34, "Juba", "South Sudan voter sign-up extended to Juba prison", "Tamazuj", "AFRICA"),
    (35, "Ethiopia", "Ethiopia offers inclusive Sudan dialogue", "Dabanga", "AFRICA"),
    (36, "Tokyo", "Reuters poll: Nikkei seen at 65,000 by June 2027", "Reuters", "EAST ASIA"),
]

# Day-in-numbers figures, each verified against SOURCES.md:
# 4.9% = story 4 (ABS CPI) · -2.8% = story 5 (WSJ Nikkei) ·
# $91.40 = story 3 (Brent settle) · 96% = story 1 (Dec hike odds) ·
# $44bn = story 28 (Treasury 7-year note auction) ·
# 50,000 = story 31 (Dow tops 50,000). The v3 stats duplicating mid
# cards 11 (68 barrels) and 14 (~20 hostages) were replaced by these
# two ALSO-story figures in v4 (de-duplication, build sheet section 5).
NUMBERS = [
    ("4.9%", "Australia's Oct CPI y/y", NAVY),
    ("-2.8%", "Nikkei's Wednesday fall", RED),
    ("$91.40", "Brent crude settles", NAVY),
    ("96%", "odds of a Dec Fed hike", NAVY),
    ("$44bn", "Treasury 7-year note sale", NAVY),
    ("50,000", "Dow tops the 50,000 mark", NAVY),
]

TIMELINE = [("00:18", "Shenzhou liftoff"), ("00:30", "Australia CPI"),
            ("13:30", "PCE + GDP due"), ("14:15", "Bailey at MPs"),
            ("15:00", "Iowa detonation"), ("19:00", "Beige Book")]

REGION_TABS = [("NORTH AMERICA", 10), ("WORLD & SPACE", 6), ("AFRICA", 5),
               ("EAST ASIA", 4), ("WESTERN EUROPE", 3), ("EASTERN EUROPE", 2),
               ("LATIN AMERICA", 2), ("MIDDLE EAST", 2), ("OCEANIA", 2)]

PINS = {  # num -> (lon, lat, region) for the 13 illustrated stories
    1: (100.3, 40.9, "WORLD & SPACE"), 2: (56.3, 26.5, "MIDDLE EAST"),
    3: (-3.7, 40.4, "WESTERN EUROPE"), 4: (149.1, -35.3, "OCEANIA"),
    5: (139.7, 35.7, "EAST ASIA"), 6: (-77.0, 38.9, "NORTH AMERICA"),
    7: (-17.4, 14.7, "AFRICA"), 8: (-74.0, 41.5, "NORTH AMERICA"),
    10: (-79.5, 36.8, "WORLD & SPACE"), 11: (-91.3, 40.8, "NORTH AMERICA"),
    12: (-0.1, 51.5, "WORLD & SPACE"), 13: (-121.9, 37.3, "WORLD & SPACE"),
    14: (-75.5, 10.4, "LATIN AMERICA"),
}


# ---------------------------------------------------------------- scenes
def bigchip(d, x, y, text, fill=(18, 18, 22), fg=(255, 255, 255), size=20,
            sub=None, subcolor=None):
    """Champion-style integrated stat chip: bold white figure on a dark or
    red block, optional small caption line under the figure."""
    f = font(size, bold=True, serif=False)
    w = int(d.textlength(text, font=f)) + 16
    if sub:
        sf = font(8.5, bold=True, serif=False)
        w = max(w, int(d.textlength(sub, font=sf)) + 16)
    h = size + 10 + (13 if sub else 0)
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    d.text((x + 8, y + 3), text, font=f, fill=fg)
    if sub:
        d.text((x + 8, y + 5 + size), sub, font=sf,
               fill=subcolor or (255, 214, 120))
    return w, h


def _sky(draw, box, top, bottom):
    draw.rectangle(box, fill=top)
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene(draw, kind, box):
    """Original hero illustration inside box (x0, y0, x1, y1), 326x88."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "rocket":
        _sky(draw, box, (13, 20, 48), (58, 84, 132))
        # star field (fixed pseudo-random pattern, deterministic)
        for i in range(46):
            sx = x0 + (i * 67 + 23) % (w - 12) + 4
            sy = y0 + (i * 29 + 7) % 40 + 3
            r = 1.6 if i % 5 else 2.6
            draw.ellipse([sx, sy, sx + r, sy + r], fill=(235, 240, 250))
        # crescent moon top-right
        draw.ellipse([x1 - 46, y0 + 6, x1 - 22, y0 + 30], fill=(240, 236, 210))
        draw.ellipse([x1 - 38, y0 + 3, x1 - 16, y0 + 27], fill=(24, 34, 66))
        # distant hills + assembly building with lit windows (left)
        draw.polygon([(x0, y1 - 18), (x0 + 60, y1 - 30), (x0 + 130, y1 - 20),
                      (x0 + 200, y1 - 26), (x1, y1 - 16), (x1, y1), (x0, y1)],
                     fill=(24, 38, 60))
        draw.rectangle([x0 + 10, y1 - 44, x0 + 62, y1 - 18], fill=(30, 44, 70))
        draw.polygon([(x0 + 6, y1 - 44), (x0 + 36, y1 - 54), (x0 + 66, y1 - 44)],
                     fill=(20, 30, 52))
        for wy in range(3):
            for wx in range(5):
                if (wx + wy) % 2 == 0:
                    draw.rectangle([x0 + 16 + wx * 9, y1 - 40 + wy * 8,
                                    x0 + 21 + wx * 9, y1 - 36 + wy * 8],
                                   fill=(255, 205, 90))
        # searchlight beams sweeping from the pad
        draw.polygon([(x0 + 84, y1 - 16), (cx - 26, y0 + 16), (cx - 8, y0 + 22),
                      (x0 + 96, y1 - 14)], fill=(96, 116, 150))
        draw.polygon([(x1 - 60, y1 - 16), (cx + 44, y0 + 10), (cx + 58, y0 + 18),
                      (x1 - 46, y1 - 14)], fill=(96, 116, 150))
        # ground + pad apron
        draw.rectangle([x0, y1 - 16, x1, y1], fill=(34, 52, 40))
        draw.rectangle([cx - 56, y1 - 19, cx + 62, y1 - 13], fill=(96, 96, 92))
        # gantry tower with swing arms to the rocket
        gx = cx + 30
        draw.rectangle([gx, y0 + 18, gx + 7, y1 - 18], fill=(150, 60, 50))
        draw.rectangle([gx + 12, y0 + 18, gx + 15, y1 - 18], fill=(120, 126, 134))
        for ay in (y0 + 30, y0 + 46, y0 + 60):
            draw.rectangle([cx + 9, ay, gx + 3, ay + 3], fill=(170, 176, 184))
        draw.rectangle([gx - 2, y0 + 14, gx + 17, y0 + 19], fill=(200, 70, 55))
        # rocket body (taller, right of centre)
        draw.polygon([(cx, y0 + 2), (cx - 10, y0 + 40), (cx + 10, y0 + 40)], fill=(236, 240, 244))
        draw.rectangle([cx - 10, y0 + 40, cx + 10, y0 + 68], fill=(242, 183, 5))
        draw.rectangle([cx - 10, y0 + 40, cx + 10, y0 + 49], fill=(164, 30, 34))
        draw.ellipse([cx - 3.5, y0 + 22, cx + 3.5, y0 + 31], fill=(31, 95, 180))
        draw.rectangle([cx - 10, y0 + 56, cx + 10, y0 + 59], fill=(120, 60, 40))
        draw.polygon([(cx - 10, y0 + 68), (cx - 18, y0 + 80), (cx - 10, y0 + 76)], fill=(164, 30, 34))
        draw.polygon([(cx + 10, y0 + 68), (cx + 18, y0 + 80), (cx + 10, y0 + 76)], fill=(164, 30, 34))
        draw.polygon([(cx - 5, y0 + 78), (cx + 5, y0 + 78), (cx, y1 - 12)], fill=(255, 170, 40))
        # smoke bank rolling sideways from the base
        for dx, dy, r in [(-64, -14, 10), (-46, -17, 13), (-26, -19, 11), (24, -18, 12),
                          (44, -16, 13), (62, -13, 9), (0, -15, 10), (-84, -11, 7),
                          (80, -11, 7)]:
            draw.ellipse([cx + dx - r, y1 + dy - r // 2, cx + dx + r, y1 + dy + r // 2],
                         fill=(206, 212, 220))
        # crowd silhouettes along the bottom edge + camera flashes
        for i in range(26):
            hx = x0 + 8 + i * 12
            if cx - 66 < hx < cx + 74:
                continue
            draw.ellipse([hx, y1 - 9, hx + 5, y1 - 4], fill=(10, 14, 22))
            draw.rectangle([hx - 1, y1 - 4, hx + 6, y1], fill=(10, 14, 22))
            if i % 6 == 2:
                draw.ellipse([hx + 1, y1 - 13, hx + 4, y1 - 10], fill=(255, 250, 210))
        # integrated stat chip
        bigchip(draw, x0 + 8, y0 + 8, "00:18 UTC", size=19,
                sub="1ST PAKISTANI IN ORBIT")
    elif kind == "tanker":
        _sky(draw, box, (252, 204, 128), (216, 122, 58))
        draw.ellipse([x1 - 58, y0 + 4, x1 - 24, y0 + 38], fill=(255, 238, 196))
        for bx, by in [(x0 + 60, y0 + 12), (x0 + 78, y0 + 9), (x0 + 150, y0 + 16)]:
            draw.arc([bx, by, bx + 10, by + 6], 200, 330, fill=(90, 60, 40), width=1)
            draw.arc([bx + 8, by, bx + 18, by + 6], 200, 330, fill=(90, 60, 40), width=1)
        # Riyadh shoreline on the right horizon: tower block with smoke
        draw.rectangle([x1 - 128, y1 - 27, x1, y1 - 22], fill=(146, 96, 58))
        draw.polygon([(x1 - 44, y1 - 24), (x1 - 38, y1 - 58), (x1 - 33, y1 - 58),
                      (x1 - 28, y1 - 24)], fill=(70, 62, 66))
        draw.rectangle([x1 - 66, y1 - 38, x1 - 52, y1 - 24], fill=(96, 80, 74))
        draw.rectangle([x1 - 22, y1 - 34, x1 - 10, y1 - 24], fill=(96, 80, 74))
        for dx, dy, r in [(0, -62, 6), (7, -68, 8), (16, -72, 10), (27, -74, 12)]:
            draw.ellipse([x1 - 38 + dx - r, y0 + 88 + dy - r // 2,
                          x1 - 38 + dx + r, y0 + 88 + dy + r // 2], fill=(88, 80, 82))
        draw.ellipse([x1 - 41, y1 - 47, x1 - 33, y1 - 39], fill=(255, 140, 40))
        # sea with wave texture
        draw.rectangle([x0, y1 - 24, x1, y1], fill=(22, 64, 108))
        for i in range(14):
            wy = y1 - 20 + (i % 4) * 5
            wx = x0 + (i * 53 + 12) % (w - 60)
            draw.line([(wx, wy), (wx + 26, wy)], fill=(96, 156, 196), width=1)
        # distant second ship silhouette
        draw.polygon([(x1 - 176, y1 - 32), (x1 - 128, y1 - 32), (x1 - 134, y1 - 25),
                      (x1 - 168, y1 - 25)], fill=(122, 86, 60))
        draw.rectangle([x1 - 162, y1 - 39, x1 - 144, y1 - 32], fill=(122, 86, 60))
        # main tanker
        draw.polygon([(x0 + 12, y1 - 42), (x1 - 130, y1 - 42), (x1 - 142, y1 - 22),
                      (x0 + 22, y1 - 22)], fill=(38, 42, 50))
        for i, c in enumerate([(164, 30, 34), (242, 183, 5), (31, 95, 180), (46, 125, 79),
                               (122, 79, 163)]):
            draw.rectangle([x0 + 26 + i * 22, y1 - 60, x0 + 44 + i * 22, y1 - 42], fill=c)
        draw.rectangle([x0 + 140, y1 - 58, x0 + 152, y1 - 42], fill=(70, 76, 86))
        draw.line([(x0 + 146, y1 - 58), (x0 + 146, y1 - 68)], fill=(70, 76, 86), width=2)
        # two mines with spark lines
        for mx, my in [(cx + 34, y1 - 68), (cx + 74, y1 - 40)]:
            draw.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(18, 18, 18))
            draw.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(255, 200, 60))
            draw.line([(mx, my + 6), (mx - 12, my + 16)], fill=(255, 200, 60), width=2)
            draw.line([(mx, my + 6), (mx + 13, my + 15)], fill=(255, 200, 60), width=2)
        # integrated stat chip (bottom-left, over the sea)
        bigchip(draw, x0 + 8, y1 - 38, "11 WOUNDED", fill=(164, 30, 34), size=13,
                sub="RIYADH TOWER HIT")
    elif kind == "calendar":
        _sky(draw, box, (24, 52, 96), (52, 96, 150))
        # clock at left
        draw.ellipse([x0 + 22, cy - 24, x0 + 70, cy + 24], fill=(252, 250, 244),
                     outline=(242, 183, 5), width=3)
        draw.line([(x0 + 46, cy), (x0 + 46, cy - 15)], fill=(14, 34, 68), width=3)
        draw.line([(x0 + 46, cy), (x0 + 58, cy + 6)], fill=(164, 30, 34), width=3)
        # calendar card
        draw.rounded_rectangle([cx - 10, y0 + 10, cx + 84, y1 - 8], radius=6, fill=(252, 250, 244))
        draw.rectangle([cx - 10, y0 + 10, cx + 84, y0 + 28], fill=(164, 30, 34))
        draw.text((cx + 2, y0 + 12), "NOV 25", font=font(11, bold=True, serif=False),
                  fill=(255, 255, 255))
        draw.text((cx + 2, y0 + 34), "20:30", font=font(20, bold=True, serif=False), fill=(14, 34, 68))
        draw.text((cx + 2, y0 + 58), "PCE + GDP", font=font(10, bold=True, serif=False),
                  fill=(90, 90, 86))
        # rising bars at right
        for i, v in enumerate([0.3, 0.5, 0.42, 0.68]):
            bx = cx + 104 + i * 22
            bh = int(v * (h - 30))
            draw.rectangle([bx, y1 - 10 - bh, bx + 14, y1 - 10],
                           fill=(242, 183, 5) if i == 3 else (120, 170, 220))
    elif kind == "stadium":
        # night stadium: packed stands, hoardings, floodlights, players, ball
        draw.rectangle(box, fill=(16, 24, 44))
        draw.rectangle([x0, y0, x1, y0 + 38], fill=(36, 46, 72))
        for ry in range(5):
            for i in range(52):
                px = x0 + 4 + i * 6 + (ry % 2) * 3
                py = y0 + 4 + ry * 7
                c = [(252, 250, 244), (206, 64, 64), (240, 200, 90),
                     (120, 170, 220), (240, 240, 240)][(i * 7 + ry * 3) % 5]
                draw.rectangle([px, py, px + 3, py + 3], fill=c)
        # two flags waved in the crowd
        for fx, fc in [(x0 + 52, (206, 64, 64)), (x1 - 84, (252, 250, 244))]:
            draw.line([(fx, y0 + 26), (fx, y0 + 12)], fill=(200, 200, 200), width=1)
            draw.rectangle([fx, y0 + 4, fx + 13, y0 + 12], fill=fc)
        # floodlight pylons + glow
        for fx in (x0 + 22, x1 - 30):
            draw.rectangle([fx, y0 + 1, fx + 4, y0 + 20], fill=(130, 136, 146))
            draw.ellipse([fx - 6, y0 - 1, fx + 10, y0 + 9], fill=(255, 246, 205))
            draw.polygon([(fx + 2, y0 + 8), (fx - 16, y0 + 40), (fx + 22, y0 + 40)],
                         fill=(70, 80, 104))
        # advertising hoardings between stands and pitch
        draw.rectangle([x0, y0 + 38, x1, y0 + 47], fill=(240, 238, 230))
        for i, word in enumerate(["BERNABÉU", "MADRID", "UEFA", "MADRID", "BERNABÉU"]):
            hx = x0 + 12 + i * 64
            draw.text((hx, y0 + 39), word, font=font(8, bold=True, serif=False),
                      fill=(30, 40, 80))
        # pitch with mowing stripes
        draw.rectangle([x0, y0 + 47, x1, y1], fill=(32, 106, 58))
        for i in range(6):
            if i % 2 == 0:
                draw.rectangle([x0 + i * w // 6, y0 + 47, x0 + (i + 1) * w // 6, y1],
                               fill=(38, 118, 64))
        draw.ellipse([cx - 56, y0 + 54, cx + 56, y1 - 1], outline=(252, 250, 244), width=2)
        draw.line([(cx, y0 + 47), (cx, y1)], fill=(252, 250, 244), width=1)
        # goal frames at both ends
        for gx in (x0 + 4, x1 - 16):
            draw.rectangle([gx, y0 + 62, gx + 12, y0 + 80], outline=(252, 250, 244), width=2)
        # players: white kit (Madrid) vs dark kit (PSV), head + shirt + shorts
        def player(px, py, kit, shorts):
            draw.ellipse([px - 2, py - 7, px + 3, py - 2], fill=(232, 190, 150))
            draw.rectangle([px - 3, py - 2, px + 4, py + 5], fill=kit)
            draw.rectangle([px - 3, py + 5, px + 4, py + 9], fill=shorts)
        for px, py in [(cx - 88, y0 + 66), (cx - 34, y0 + 76), (cx + 22, y0 + 64),
                       (cx + 84, y0 + 74), (x0 + 44, y0 + 70)]:
            player(px, py, (252, 250, 244), (252, 250, 244))
        for px, py in [(cx - 58, y0 + 60), (cx + 52, y0 + 80), (x1 - 52, y0 + 66)]:
            player(px, py, (178, 32, 40), (30, 30, 34))
        # the ball near a white boot
        draw.ellipse([cx + 28, y0 + 72, cx + 37, y0 + 81], fill=(252, 250, 244))
        draw.ellipse([cx + 31, y0 + 75, cx + 34, y0 + 78], fill=(26, 26, 26))
        # integrated scoreboard chip
        bigchip(draw, x0 + 8, y0 + 6, "5–1", fill=(164, 30, 34), size=17,
                sub="FROM 0–1 DOWN")
    else:
        draw.rectangle(box, fill=(200, 216, 228))


def banner(draw, kind, box):
    """Short wide scene strip for medium cards; all coords relative to box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    F = font(11, bold=True, serif=False)

    def tx(s, fx, fy, fill, f=None):
        draw.text((x0 + fx * w, y0 + fy * h), s, font=f or F, fill=fill)

    if kind == "cpi":
        draw.rectangle(box, fill=(230, 238, 243))
        # gridlines + axis
        for gy in (0.3, 0.55, 0.8):
            draw.line([(x0 + 4, y0 + h * gy), (x1 - 4, y0 + h * gy)],
                      fill=(196, 206, 214), width=1)
        draw.line([(x0 + 4, y1 - 3), (x1 - 4, y1 - 3)], fill=(90, 100, 110), width=1)
        # dashed forecast line (4.8% expected) just under the top bar
        fy = y0 + h * 0.14
        for dx in range(6, int(w * 0.60), 9):
            draw.line([(x0 + dx, fy), (x0 + dx + 5, fy)], fill=(120, 128, 136), width=1)
        for i, v in enumerate([0.30, 0.38, 0.34, 0.44, 0.40, 0.55, 0.70, 0.97]):
            bx = x0 + w * (0.03 + i * 0.068)
            bh = v * h * 0.82
            draw.rectangle([bx, y1 - 3 - bh, bx + w * 0.05, y1 - 3],
                           fill=(164, 30, 34) if i == 7 else (31, 95, 180))
        # rising arrow over the bars
        draw.line([(x0 + w * 0.06, y0 + h * 0.52), (x0 + w * 0.34, y0 + h * 0.30),
                   (x0 + w * 0.52, y0 + h * 0.36)], fill=(164, 30, 34), width=2)
        draw.polygon([(x0 + w * 0.52, y0 + h * 0.36), (x0 + w * 0.47, y0 + h * 0.30),
                      (x0 + w * 0.55, y0 + h * 0.27)], fill=(164, 30, 34))
        # power bolt (electricity +25.2% drove the print)
        draw.polygon([(x0 + w * 0.665, y0 + h * 0.44), (x0 + w * 0.615, y0 + h * 0.78),
                      (x0 + w * 0.655, y0 + h * 0.78), (x0 + w * 0.625, y1 - 2),
                      (x0 + w * 0.70, y0 + h * 0.62), (x0 + w * 0.66, y0 + h * 0.62)],
                     fill=(242, 183, 5), outline=(180, 130, 0))
        bigchip(draw, x0 + w * 0.70, y0 + h * 0.07, "4.9%", fill=(14, 34, 68), size=13)
    elif kind == "nikkei":
        draw.rectangle(box, fill=(22, 32, 52))
        for gy in (0.28, 0.52, 0.76):
            draw.line([(x0 + 3, y0 + h * gy), (x1 - 3, y0 + h * gy)],
                      fill=(52, 68, 94), width=1)
        # candlesticks sliding down to the right (one green bounce)
        candles = [(0.14, 0.28), (0.24, 0.37), (0.33, 0.45), (0.42, 0.52),
                   (0.52, 0.63), (0.60, 0.71), (0.70, 0.79), (0.78, 0.88)]
        for i, (top, bot) in enumerate(candles):
            bx = x0 + w * (0.04 + i * 0.105)
            bw = w * 0.062
            green = (i == 3)
            c = (70, 190, 110) if green else (224, 72, 62)
            draw.line([(bx + bw / 2, y0 + h * (top - 0.07)), (bx + bw / 2, y0 + h * (bot + 0.05))],
                      fill=c, width=1)
            draw.rectangle([bx, y0 + h * top, bx + bw, y0 + h * bot], fill=c)
        # falling trend line across the candles
        draw.line([(x0 + w * 0.03, y0 + h * 0.14), (x0 + w * 0.45, y0 + h * 0.40),
                   (x1 - w * 0.05, y1 - h * 0.08)], fill=(255, 120, 105), width=2)
        bigchip(draw, x0 + w * 0.045, y0 + h * 0.60, "-2.8%", fill=(164, 30, 34), size=12)
        draw.text((x1 - w * 0.30, y0 + h * 0.10), "57,009",
                  font=font(11, bold=True, serif=False), fill=(200, 214, 232))
    elif kind == "soccer":
        draw.rectangle(box, fill=(34, 110, 60))
        draw.ellipse([cx - h * 0.32, y0 + h * 0.18, cx + h * 0.32, y1 - h * 0.18],
                     fill=(252, 250, 244))
        draw.ellipse([cx - h * 0.10, y0 + h * 0.40, cx + h * 0.10, y0 + h * 0.60], fill=(26, 26, 26))
        tx("5-1", 0.05, 0.10, (255, 255, 255), font(12, bold=True, serif=False))
    elif kind == "trophy":
        draw.rectangle(box, fill=(22, 58, 38))
        # confetti across the backdrop
        conf = [(242, 183, 5), (224, 72, 62), (120, 170, 220), (252, 250, 244)]
        for i in range(26):
            px = x0 + (i * 37 + 11) % (w - 8) + 3
            py = y0 + (i * 23 + 5) % (h - 10) + 3
            draw.rectangle([px, py, px + 4, py + 2], fill=conf[i % 4])
        # trophy: cup with handles, stem and base, bright gold on the dark green
        tcx = x0 + w * 0.66
        draw.arc([tcx - w * 0.155, y0 + h * 0.16, tcx - w * 0.045, y0 + h * 0.52],
                 90, 270, fill=(255, 205, 60), width=3)
        draw.arc([tcx + w * 0.045, y0 + h * 0.16, tcx + w * 0.155, y0 + h * 0.52],
                 270, 90, fill=(255, 205, 60), width=3)
        draw.polygon([(tcx - w * 0.085, y0 + h * 0.10), (tcx + w * 0.085, y0 + h * 0.10),
                      (tcx + w * 0.05, y0 + h * 0.58), (tcx - w * 0.05, y0 + h * 0.58)],
                     fill=(255, 205, 60))
        draw.rectangle([tcx - w * 0.085, y0 + h * 0.10, tcx + w * 0.085, y0 + h * 0.17],
                       fill=(255, 224, 120))
        draw.rectangle([tcx - w * 0.018, y0 + h * 0.58, tcx + w * 0.018, y0 + h * 0.74],
                       fill=(230, 170, 30))
        draw.rectangle([tcx - w * 0.07, y0 + h * 0.74, tcx + w * 0.07, y0 + h * 0.86],
                       fill=(230, 170, 30))
        # football at the base
        draw.ellipse([x0 + w * 0.86, y0 + h * 0.62, x0 + w * 0.97, y0 + h * 0.92],
                     fill=(252, 250, 244))
        draw.ellipse([x0 + w * 0.895, y0 + h * 0.72, x0 + w * 0.935, y0 + h * 0.82],
                     fill=(26, 26, 26))
        bigchip(draw, x0 + w * 0.05, y0 + h * 0.10, "1–0", fill=(164, 30, 34), size=14)
        draw.text((x0 + w * 0.05, y1 - h * 0.24), "CAS RULING",
                  font=font(8.5, bold=True, serif=False), fill=(220, 232, 220))
    elif kind == "storm":
        draw.rectangle(box, fill=(74, 88, 110))
        # heavy cloud bank across the top
        for fx, fy, r in [(0.16, 0.20, 0.17), (0.36, 0.14, 0.21), (0.58, 0.18, 0.19),
                          (0.80, 0.15, 0.20), (0.95, 0.22, 0.14)]:
            draw.ellipse([x0 + fx * w - r * w, y0 + fy * h - r * h * 0.8,
                          x0 + fx * w + r * w, y0 + fy * h + r * h * 0.8], fill=(52, 62, 80))
        # slanted rain streaks
        for i in range(16):
            rx = x0 + (i * 29 + 8) % (w - 10) + 4
            ry = y0 + h * (0.34 + (i % 3) * 0.16)
            draw.line([(rx, ry), (rx - 4, ry + 8)], fill=(168, 192, 214), width=1)
        # lightning bolt centre-left
        draw.polygon([(x0 + w * 0.30, y0 + h * 0.30), (x0 + w * 0.345, y0 + h * 0.30),
                      (x0 + w * 0.325, y0 + h * 0.52), (x0 + w * 0.365, y0 + h * 0.52),
                      (x0 + w * 0.295, y1 - h * 0.16)], fill=(242, 183, 5))
        # shoreline: house + wind-bent tree at right
        draw.rectangle([x0, y1 - h * 0.20, x1, y1], fill=(30, 44, 40))
        draw.rectangle([x0 + w * 0.80, y1 - h * 0.44, x0 + w * 0.92, y1 - h * 0.20],
                       fill=(40, 40, 44))
        draw.polygon([(x0 + w * 0.785, y1 - h * 0.44), (x0 + w * 0.86, y1 - h * 0.56),
                      (x0 + w * 0.935, y1 - h * 0.44)], fill=(120, 50, 40))
        draw.rectangle([x0 + w * 0.845, y1 - h * 0.34, x0 + w * 0.875, y1 - h * 0.26],
                       fill=(255, 205, 90))
        draw.line([(x0 + w * 0.70, y1 - h * 0.20), (x0 + w * 0.715, y1 - h * 0.52)],
                  fill=(24, 32, 26), width=3)
        draw.ellipse([x0 + w * 0.665, y1 - h * 0.72, x0 + w * 0.76, y1 - h * 0.48],
                     fill=(36, 84, 48))
        # whitecaps on the shore band
        for i in range(6):
            wx = x0 + w * (0.05 + i * 0.11)
            draw.arc([wx, y1 - h * 0.17, wx + w * 0.07, y1 - h * 0.03], 180, 360,
                     fill=(210, 224, 234), width=1)
        bigchip(draw, x0 + w * 0.40, y0 + h * 0.55, "50 MPH", fill=(18, 18, 22), size=12)
    elif kind == "tariff":
        draw.rectangle(box, fill=(24, 52, 96))
        # official document sheet, left
        draw.rectangle([x0 + w * 0.04, y0 + h * 0.10, x0 + w * 0.40, y1 - h * 0.08],
                       fill=(248, 246, 240))
        draw.rectangle([x0 + w * 0.04, y0 + h * 0.10, x0 + w * 0.40, y0 + h * 0.30],
                       fill=(164, 30, 34))
        draw.text((x0 + w * 0.065, y0 + h * 0.13), "SECTION 301",
                  font=font(8, bold=True, serif=False), fill=(255, 255, 255))
        for i in range(4):
            ly = y0 + h * (0.42 + i * 0.13)
            draw.line([(x0 + w * 0.07, ly), (x0 + w * (0.37 - (i % 2) * 0.06), ly)],
                      fill=(150, 150, 146), width=2)
        # grid of 16 partner flags (abstract colour bars), right
        flag_cols = [(196, 40, 44), (36, 84, 160), (240, 180, 30), (40, 140, 80),
                     (230, 110, 30), (110, 70, 170), (30, 150, 160), (200, 60, 120),
                     (90, 160, 60), (170, 40, 90), (60, 110, 190), (235, 200, 60),
                     (150, 60, 40), (70, 170, 190), (120, 120, 130), (100, 60, 150)]
        for i, c in enumerate(flag_cols):
            fx = x0 + w * (0.475 + (i % 4) * 0.125)
            fy = y0 + h * (0.06 + (i // 4) * 0.145)
            draw.rectangle([fx, fy, fx + w * 0.105, fy + h * 0.115], fill=c)
            draw.rectangle([fx, fy, fx + w * 0.105, fy + h * 0.04], fill=(252, 250, 244))
        bigchip(draw, x0 + w * 0.475, y1 - h * 0.335, "16 PARTNERS",
                fill=(164, 30, 34), size=10)
    elif kind == "blast":
        draw.rectangle(box, fill=(216, 116, 48))
        # explosion starburst behind the barrels
        bcx, bcy = x0 + w * 0.70, y0 + h * 0.46
        for j, ang in enumerate(range(0, 360, 24)):
            import math
            r2 = h * (0.36 if j % 2 == 0 else 0.26)
            x_ = bcx + r2 * math.cos(math.radians(ang))
            y_ = bcy + r2 * math.sin(math.radians(ang))
            draw.line([(bcx, bcy), (x_, y_)], fill=(255, 190, 70), width=3)
        draw.ellipse([bcx - h * 0.17, bcy - h * 0.17, bcx + h * 0.17, bcy + h * 0.17],
                     fill=(255, 160, 60))
        draw.ellipse([bcx - h * 0.09, bcy - h * 0.09, bcx + h * 0.09, bcy + h * 0.09],
                     fill=(255, 226, 140))
        # grey smoke puffs climbing from the burst
        for dx, dy, r in [(-6, -26, 7), (4, -32, 9), (14, -27, 6)]:
            draw.ellipse([bcx + dx - r, bcy + dy - r // 2, bcx + dx + r, bcy + dy + r // 2],
                         fill=(120, 110, 104))
        # desert ground + a row of barrels waiting on the range
        draw.rectangle([x0, y1 - h * 0.22, x1, y1], fill=(146, 84, 40))
        for i in range(6):
            bx = x0 + w * (0.05 + i * 0.085)
            draw.rectangle([bx, y1 - h * 0.46, bx + w * 0.062, y1 - h * 0.22],
                           fill=(96, 104, 112))
            draw.rectangle([bx, y1 - h * 0.40, bx + w * 0.062, y1 - h * 0.365],
                           fill=(164, 30, 34))
            draw.rectangle([bx, y1 - h * 0.29, bx + w * 0.062, y1 - h * 0.255],
                           fill=(164, 30, 34))
        # warning triangle sign
        sx, sy = x0 + w * 0.885, y0 + h * 0.14
        draw.polygon([(sx, sy), (sx + w * 0.085, sy + h * 0.30), (sx - w * 0.085, sy + h * 0.30)],
                     fill=(252, 250, 244), outline=(164, 30, 34))
        draw.text((sx - 3, sy + h * 0.10), "!", font=font(14, bold=True, serif=False),
                  fill=(164, 30, 34))
        draw.line([(sx, sy + h * 0.30), (sx, y1 - h * 0.22)], fill=(80, 60, 40), width=2)
        bigchip(draw, x0 + w * 0.05, y0 + h * 0.08, "68 BARRELS",
                fill=(18, 18, 22), size=11)
        draw.text((x0 + w * 0.05, y1 - h * 0.19), "5-MILE EVAC · 09:00 CT",
                  font=font(8, bold=True, serif=False), fill=(255, 240, 210))
    elif kind == "gold":
        draw.rectangle(box, fill=(36, 36, 40))
        # sparkle glints
        for sx, sy in [(0.10, 0.18), (0.30, 0.10), (0.88, 0.14), (0.60, 0.08)]:
            px, py = x0 + w * sx, y0 + h * sy
            draw.line([(px - 3, py), (px + 3, py)], fill=(255, 232, 150), width=1)
            draw.line([(px, py - 3), (px, py + 3)], fill=(255, 232, 150), width=1)
        # pyramid of ingots (3-2-1), right side
        def ingot(bx, by, s=1.0):
            iw, ih = w * 0.115 * s, h * 0.20 * s
            draw.polygon([(bx, by), (bx + iw * 0.18, by - ih), (bx + iw * 0.82, by - ih),
                          (bx + iw, by)], fill=(242, 183, 5))
            draw.polygon([(bx + iw * 0.18, by - ih), (bx + iw * 0.82, by - ih),
                          (bx + iw * 0.74, by - ih * 0.45), (bx + iw * 0.26, by - ih * 0.45)],
                         fill=(255, 214, 90))
        base = y1 - h * 0.10
        for i in range(3):
            ingot(x0 + w * (0.56 + i * 0.125), base)
        for i in range(2):
            ingot(x0 + w * (0.625 + i * 0.125), base - h * 0.21)
        ingot(x0 + w * 0.6875, base - h * 0.42)
        # scattered coins bottom-left
        for i, (cyy, cxx) in enumerate([(0.80, 0.06), (0.84, 0.16), (0.78, 0.26), (0.86, 0.36)]):
            draw.ellipse([x0 + w * cxx, y0 + h * cyy, x0 + w * cxx + w * 0.075,
                          y0 + h * cyy + h * 0.13], fill=(242, 183, 5),
                         outline=(200, 150, 20))
        # small down tick for the day's slip
        draw.line([(x0 + w * 0.40, y0 + h * 0.16), (x0 + w * 0.50, y0 + h * 0.30)],
                  fill=(255, 110, 95), width=2)
        draw.polygon([(x0 + w * 0.50, y0 + h * 0.30), (x0 + w * 0.455, y0 + h * 0.27),
                      (x0 + w * 0.50, y0 + h * 0.20)], fill=(255, 110, 95))
        draw.text((x0 + w * 0.515, y0 + h * 0.13), "-0.3%",
                  font=font(9, bold=True, serif=False), fill=(255, 110, 95))
        bigchip(draw, x0 + w * 0.045, y0 + h * 0.10, "$3,544",
                fill=(242, 183, 5), fg=(26, 26, 26), size=13)
    elif kind == "chipdown":
        draw.rectangle(box, fill=(20, 30, 48))
        # circuit traces with pads running to the processor
        traces = [([(0.03, 0.22), (0.30, 0.22), (0.38, 0.34)], (0.38, 0.34)),
                  ([(0.03, 0.78), (0.28, 0.78), (0.38, 0.64)], (0.38, 0.64)),
                  ([(0.97, 0.20), (0.72, 0.20), (0.63, 0.33)], (0.63, 0.33)),
                  ([(0.97, 0.80), (0.74, 0.80), (0.63, 0.65)], (0.63, 0.65)),
                  ([(0.50, 0.03), (0.50, 0.16)], (0.50, 0.16)),
                  ([(0.16, 0.97), (0.16, 0.86), (0.30, 0.86)], (0.16, 0.97))]
        for pts, _ in traces:
            xy = [(x0 + fx * w, y0 + fy * h) for fx, fy in pts]
            draw.line(xy, fill=(64, 110, 90), width=2)
            ex, ey = xy[-1]
            draw.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=(120, 200, 160))
        # processor body with pins on all four sides
        bx0, by0, bx1, by1 = cx - w * 0.115, y0 + h * 0.20, cx + w * 0.115, y1 - h * 0.20
        for i in range(4):
            px = bx0 + (i + 0.5) * (bx1 - bx0) / 4
            draw.line([(px, by0 - 4), (px, by0)], fill=(170, 178, 186), width=2)
            draw.line([(px, by1), (px, by1 + 4)], fill=(170, 178, 186), width=2)
            py = by0 + (i + 0.5) * (by1 - by0) / 4
            draw.line([(bx0 - 4, py), (bx0, py)], fill=(170, 178, 186), width=2)
            draw.line([(bx1, py), (bx1 + 4, py)], fill=(170, 178, 186), width=2)
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=3, fill=(46, 125, 79))
        draw.rounded_rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], radius=2,
                               outline=(120, 200, 150))
        draw.text((cx - 8, y0 + h * 0.36), "AI", font=font(11, bold=True, serif=False),
                  fill=(252, 250, 244))
        # falling step line top-left into the chip
        bigchip(draw, x0 + w * 0.045, y0 + h * 0.09, "-6%", fill=(164, 30, 34), size=12)
        draw.text((x1 - w * 0.315, y1 - h * 0.235), "NASDAQ -1.5%",
                  font=font(8.5, bold=True, serif=False), fill=(255, 130, 115))
    elif kind == "calendar":
        draw.rectangle(box, fill=(24, 52, 96))
        draw.ellipse([x0 + w * 0.04, y0 + h * 0.16, x0 + w * 0.20, y0 + h * 0.84],
                     fill=(252, 250, 244), outline=(242, 183, 5), width=2)
        ccx, ccy = x0 + w * 0.12, y0 + h * 0.50
        draw.line([(ccx, ccy), (ccx, ccy - h * 0.20)], fill=(14, 34, 68), width=2)
        draw.line([(ccx, ccy), (ccx + w * 0.045, ccy + h * 0.10)], fill=(164, 30, 34), width=2)
        draw.rounded_rectangle([x0 + w * 0.28, y0 + h * 0.10, x0 + w * 0.62, y1 - h * 0.10],
                               radius=3, fill=(252, 250, 244))
        draw.rectangle([x0 + w * 0.28, y0 + h * 0.10, x0 + w * 0.62, y0 + h * 0.34],
                       fill=(164, 30, 34))
        draw.text((x0 + w * 0.315, y0 + h * 0.13), "NOV 25",
                  font=font(9, bold=True, serif=False), fill=(255, 255, 255))
        draw.text((x0 + w * 0.315, y0 + h * 0.44), "PCE + GDP",
                  font=font(10, bold=True, serif=False), fill=(14, 34, 68))
        bigchip(draw, x0 + w * 0.655, y0 + h * 0.08, "13:30", fill=(164, 30, 34),
                size=13)
        # mini expectation bars under the chip: PCE 3.8 / core 3.2 / GDP 3.4
        for i, (v, lab) in enumerate([(0.95, "3.8"), (0.80, "3.2"), (0.85, "3.4")]):
            bx = x0 + w * (0.68 + i * 0.105)
            bh = v * h * 0.30
            draw.rectangle([bx, y1 - h * 0.06 - bh, bx + w * 0.07, y1 - h * 0.06],
                           fill=(242, 183, 5) if i == 0 else (120, 170, 220))
            draw.text((bx - 1, y1 - h * 0.06 - bh - 9), lab,
                      font=font(7.5, bold=True, serif=False), fill=(220, 228, 240))
    elif kind == "store":
        draw.rectangle(box, fill=(226, 234, 240))
        # box truck (the failed robbery getaway) at left
        draw.rectangle([x0 + w * 0.03, y0 + h * 0.34, x0 + w * 0.27, y1 - h * 0.16],
                       fill=(120, 128, 138))
        draw.polygon([(x0 + w * 0.27, y0 + h * 0.48), (x0 + w * 0.335, y0 + h * 0.58),
                      (x0 + w * 0.335, y1 - h * 0.16), (x0 + w * 0.27, y1 - h * 0.16)],
                     fill=(96, 104, 114))
        draw.rectangle([x0 + w * 0.285, y0 + h * 0.52, x0 + w * 0.325, y0 + h * 0.64],
                       fill=(170, 205, 230))
        for wx in (x0 + w * 0.075, x0 + w * 0.215, x0 + w * 0.305):
            draw.ellipse([wx, y1 - h * 0.24, wx + w * 0.055, y1 - h * 0.10],
                         fill=(30, 30, 34))
        # storefront: striped awning, sign band, windows, door
        sx0, sx1 = x0 + w * 0.40, x1 - w * 0.03
        draw.rectangle([sx0, y0 + h * 0.30, sx1, y1 - h * 0.16], fill=(31, 95, 180))
        for i in range(6):
            if i % 2 == 0:
                draw.rectangle([sx0 + i * (sx1 - sx0) / 6, y0 + h * 0.16,
                                sx0 + (i + 1) * (sx1 - sx0) / 6, y0 + h * 0.30],
                               fill=(164, 30, 34))
            else:
                draw.rectangle([sx0 + i * (sx1 - sx0) / 6, y0 + h * 0.16,
                                sx0 + (i + 1) * (sx1 - sx0) / 6, y0 + h * 0.30],
                               fill=(252, 250, 244))
        draw.rectangle([sx0, y0 + h * 0.30, sx1, y0 + h * 0.44], fill=(20, 40, 90))
        draw.text((sx0 + w * 0.02, y0 + h * 0.315), "EXITO",
                  font=font(9, bold=True, serif=False), fill=(255, 255, 255))
        for i in range(2):
            wx = sx0 + w * (0.03 + i * 0.16)
            draw.rectangle([wx, y0 + h * 0.52, wx + w * 0.12, y1 - h * 0.16],
                           fill=(170, 205, 230))
        draw.rectangle([sx1 - w * 0.11, y0 + h * 0.52, sx1 - w * 0.02, y1 - h * 0.16],
                       fill=(252, 250, 244))
        # police tape across the front
        draw.rectangle([x0, y1 - h * 0.15, x1, y1 - h * 0.05], fill=(242, 183, 5))
        for i in range(9):
            tx0 = x0 + i * w * 0.115
            draw.polygon([(tx0, y1 - h * 0.05), (tx0 + w * 0.05, y1 - h * 0.15),
                          (tx0 + w * 0.075, y1 - h * 0.15), (tx0 + w * 0.025, y1 - h * 0.05)],
                         fill=(26, 26, 26))
        bigchip(draw, x0 + w * 0.03, y0 + h * 0.04, "~20 HELD", fill=(164, 30, 34),
                size=11)
    else:
        draw.rectangle(box, fill=(200, 216, 228))


# ---------------------------------------------------------------- layout
MX = 14
X1 = W - MX  # 1010
CW = X1 - MX  # 996


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- kicker bar (navy, full bleed) y 0-24
    d.rectangle([0, 0, W, 24], fill=NAVY)
    kf = font(11, bold=True, serif=False)
    d.text((MX, 5), "ONE DAY OF WORLD NEWS", font=kf, fill=CREAM)
    right = "36 STORIES · 9 REGIONS · 14 FIELDS · EVERY ONE FROM WEDNESDAY 25 NOVEMBER 2026"
    d.text((X1 - d.textlength(right, font=kf), 5), right, font=kf, fill=AMBER)

    # ---- masthead: Liberation Serif Bold 64, fit to width
    date = "Wednesday 25 November 2026"
    sz = fit_size(d, date, CW, 64, bold=True, serif=True)
    d.text((MX, 30), date, font=font(sz, bold=True, serif=True), fill=NAVY)
    d.line([(MX, 88), (X1, 88)], fill=NAVY, width=2)

    # ---- sub-headline: red italic serif 17
    deck = ("Pakistan's first astronaut reaches orbit · Mines stalk Hormuz · "
            "Real Madrid thrash PSV 5-1")
    dsz = fit_size(d, deck, CW, 17, serif=True, italic=True)
    d.text((MX, 94), deck, font=font(dsz, serif=True, italic=True), fill=RED)

    # ---- region strip h20, 11 bold
    y = 120
    x = MX
    for name, count in REGION_TABS:
        label = f"{name} {count}"
        w = chip(d, x, y, label, REGION_COLORS[name],
                 f=font(11, bold=True, serif=False), h=20)
        x += w + 6
    note = "= 36 stories"
    d.text((X1 - d.textlength(note, font=font(11, bold=True, serif=False)), y + 3),
           note, font=font(11, bold=True, serif=False), fill=NAVY)

    # ---- UTC timeline strip: navy h22
    y = 146
    d.rectangle([MX, y, X1, y + 22], fill=NAVY)
    lf = font(10.5, bold=True, serif=False)
    d.text((MX + 8, y + 4), "THE DAY IN UTC", font=lf, fill=AMBER)
    x = MX + 118
    tf, lf2 = font(10.5, bold=True, serif=False), font(10.5, serif=False)
    for i, (t, lab) in enumerate(TIMELINE):
        if i:
            d.text((x, y + 4), "·", font=lf2, fill=(160, 175, 200))
            x += d.textlength("· ", font=lf2)
        d.text((x, y + 4), t, font=tf, fill=(255, 255, 255))
        x += d.textlength(t + " ", font=tf)
        d.text((x, y + 4), lab, font=lf2, fill=(200, 210, 225))
        x += d.textlength(lab + " ", font=lf2)

    # ---- day in numbers: label block + 6 figures, numbers serif 26
    y = 172
    d.rectangle([MX, y, MX + 86, y + 42], fill=NAVY)
    for i, ln in enumerate(["THE DAY", "IN", "NUMBERS"]):
        d.text((MX + 8, y + 3 + i * 13), ln, font=font(10, bold=True, serif=False), fill=CREAM)
    col_x = MX + 94
    col_w = (X1 - col_x) // 6  # 151
    nf = font(26, bold=True, serif=True)
    cf = font(9, serif=False)
    for i, (big, cap, color) in enumerate(NUMBERS):
        cx = col_x + i * col_w
        if i:
            d.line([(cx - 5, y + 4), (cx - 5, y + 38)], fill=(205, 198, 182), width=1)
        d.text((cx + 2, y + 0), big, font=nf, fill=color)
        capline = trunc(d, cap, cf, col_w - 8)
        d.text((cx + 2, y + 30), capline, font=cf, fill=GREY)
    d.line([(MX, y + 44), (X1, y + 44)], fill=NAVY, width=1)

    # ---- heroes: 3 boxes 326 wide, gutter 9, block y 218-414 (h 196)
    hy0 = 218
    hero_w, hero_h, gut = 326, 196, 9
    for i, hero in enumerate(HEROES):
        x = MX + i * (hero_w + gut)
        d.rectangle([x, hy0, x + hero_w, hy0 + hero_h], fill=PAPER, outline=BORDER)
        scene(d, hero["scene"], (x + 1, hy0 + 1, x + hero_w - 1, hy0 + 89))
        d.rectangle([x + 1, hy0 + 89, x + hero_w - 1, hy0 + 91],
                    fill=REGION_COLORS[hero["region"]])
        ly = hy0 + 95
        n = chip(d, x + 4, ly, str(hero["num"]), REGION_COLORS[hero["region"]],
                 f=font(9.5, bold=True, serif=False), h=14)
        d.text((x + 4 + n + 5, ly + 1), f"{hero['place']} · {hero['topic']}",
               font=font(9.5, bold=True, serif=False), fill=REGION_COLORS[hero["region"]])
        status_chip_r(d, x + hero_w - 4, ly, hero["status"], fsize=9, h=14)
        hf = font(22, bold=True, serif=True)
        hlines = wrap(hero["head"], hf, hero_w - 10, d)[:2]
        yy = draw_lines(d, x + 5, ly + 18, hlines, hf, INK, 25)
        bf = font(10.5, serif=False)
        blines = wrap(hero["body"] + f" ({hero['src']})", bf, hero_w - 10, d)[:2]
        draw_lines(d, x + 5, yy + 2, blines, bf, DGREY, 13.5)

    # ---- medium rows 5+5: boxes 192 wide, gutter 9, h 150
    mid_w, mid_h = 192, 150
    for idx, card in enumerate(MEDIUM):
        col, row = idx % 5, idx // 5
        x = MX + col * (mid_w + gut)
        y = 420 + row * (mid_h + 6)
        d.rectangle([x, y, x + mid_w, y + mid_h], fill=PAPER, outline=BORDER)
        banner(d, card["scene"], (x + 1, y + 1, x + mid_w - 1, y + 57))
        ly = y + 61
        n = chip(d, x + 4, ly, str(card["num"]), REGION_COLORS[card["region"]],
                 f=font(8.5, bold=True, serif=False), h=13, pad=4)
        place = trunc(d, f"{card['place']} · {card['topic']}",
                      font(8, bold=True, serif=False), 96)
        d.text((x + 4 + n + 4, ly + 1), place,
               font=font(8, bold=True, serif=False), fill=REGION_COLORS[card["region"]])
        status_chip_r(d, x + mid_w - 4, ly, card["status"], fsize=8, h=13)
        hf = font(16, bold=True, serif=True)
        hlines = wrap(card["head"], hf, mid_w - 8, d)[:2]
        yy = draw_lines(d, x + 4, ly + 17, hlines, hf, INK, 18)
        bf = font(9.5, serif=False)
        blines = wrap(card["body"] + f" ({card['src']})", bf, mid_w - 8, d)[:2]
        draw_lines(d, x + 4, yy + 1, blines, bf, DGREY, 12)

    # ---- ALSO header + columns, map box
    ay = 734
    d.text((MX, ay), "ALSO ON WEDNESDAY — 23 MORE",
           font=font(12, bold=True, serif=False), fill=NAVY)
    d.line([(MX, ay + 17), (MX + 646, ay + 17)], fill=NAVY, width=2)
    col_w2 = 320
    rows_y = ay + 24
    pitch = 12.8
    af = font(10, serif=False)
    sf = font(8.5, serif=True)
    for ci in range(2):
        items = ALSO[ci * 12:(ci + 1) * 12] if ci == 0 else ALSO[12:]
        cx = MX + ci * (col_w2 + 9)
        baf = font(10, bold=True, serif=False)
        for ri, (num, lead, text, src, region) in enumerate(items):
            yy = rows_y + ri * pitch
            n = chip(d, cx, int(yy), str(num), REGION_COLORS[region],
                     f=font(8.5, bold=True, serif=False), h=13, pad=4)
            tx = cx + n + 5
            tag = f" ({src})"
            leadtxt = lead + ": "
            lw = d.textlength(leadtxt, font=baf)
            avail = cx + col_w2 - tx - lw - d.textlength(tag, font=sf) - 2
            line = trunc(d, text, af, avail)
            d.text((tx, yy + 1), leadtxt, font=baf, fill=INK)
            d.text((tx + lw, yy + 1), line, font=af, fill=INK)
            d.text((tx + lw + d.textlength(line, font=af) + 2, yy + 2), tag,
                   font=sf, fill=GREY)

    # map panel x 672-1010, y 734-906
    px0, py0, px1, py1 = 672, ay, X1, 906
    d.rectangle([px0, py0, px1, py1], fill=LIGHTMAP, outline=(180, 190, 200))
    d.text((px0 + 8, py0 + 5), "WHERE IT HAPPENED — PIN = STORY",
           font=font(10, bold=True, serif=False), fill=NAVY)
    mx0, my0, mx1, my1 = px0 + 6, py0 + 24, px1 - 6, py1 - 50
    dots = json.load(open(MAP_DOTS))["dots"]
    for lon, lat in dots:
        dx = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        dy = my0 + (83 - lat) / (83 + 56) * (my1 - my0)
        d.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(120, 140, 165))
    # Display offsets (degrees) so the crowded US East Coast pins
    # (3 Washington, 8 New York, 10 Washington-trade, 11 Iowa) stay legible.
    PIN_OFF = {6: (10.0, -6.0), 8: (5.0, 3.5), 10: (-2.0, -3.0), 11: (-3.5, 2.0)}
    pin_order = sorted(PINS, key=lambda n: (n in PIN_OFF, n == 8))
    for num in pin_order:
        lon, lat, region = PINS[num]
        olon, olat = PIN_OFF.get(num, (0, 0))
        lon, lat = lon + olon, lat + olat
        dx = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        dy = my0 + (83 - lat) / (83 + 56) * (my1 - my0)
        r, fsz = (6, 6.5) if num in PIN_OFF else (7.5, 7.5)
        d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=REGION_COLORS[region],
                  outline=(255, 255, 255), width=1)
        t = str(num)
        pf = font(fsz, bold=True, serif=False)
        tw = d.textlength(t, font=pf)
        d.text((dx - tw / 2, dy - fsz * 0.72), t, font=pf, fill=(255, 255, 255))
    lx, ly = px0 + 8, py1 - 43
    for ri, group in enumerate([REGION_TABS[:3], REGION_TABS[3:6], REGION_TABS[6:]]):
        lx = px0 + 8
        ly = py1 - 43 + ri * 13
        for name, count in group:
            d.rectangle([lx, ly, lx + 8, ly + 8], fill=REGION_COLORS[name])
            label = f"{name} {count}"
            d.text((lx + 11, ly - 1), label, font=font(7.5, bold=True, serif=False), fill=INK)
            lx += 11 + d.textlength(label, font=font(7.5, bold=True, serif=False)) + 9

    # ---- DATE CHECK box y 914-956 (h 42)
    y = 914
    d.rectangle([MX, y, X1, y + 42], fill=AUDIT_BG, outline=(200, 190, 170))
    d.rectangle([MX, y, MX + 5, y + 42], fill=RED)
    chip(d, MX + 12, y + 13, "DATE CHECK", RED, f=font(9, bold=True, serif=False), h=15)
    audit = ("All 36 stories happened, or were first reported, on Wed 25 Nov 2026 "
             "(UTC). Kept out as other days: Nvidia +31% (Mon 23) · "
             "EU sanctions package (Mon 23) · COP31 collapse (Sun 22) · US "
             "confidence 103.3 (Tue 24) · Chen Jining probe (Tue 24) · "
             "Simalungun crash (Fri 20).")
    lines = wrap(audit, font(10, serif=False), X1 - 130 - 10, d)[:2]
    draw_lines(d, 132, y + 7, lines, font(10, serif=False), INK, 13)

    # ---- status legend strip y 962-986
    y = 964
    x = MX
    lf9 = font(9, serif=False)
    for status, meaning in [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "on the record"),
                            ("REPORTED", "one outlet"), ("CLAIM", "one side's word"),
                            ("SCHEDULED", "due today, not yet out")]:
        w = chip(d, x, y, status, STATUS_COLORS[status],
                 f=font(8, bold=True, serif=False), h=13, pad=4)
        x += w + 4
        d.text((x, y + 1), meaning, font=lf9, fill=DGREY)
        x += d.textlength(meaning, font=lf9) + 12
    tail = "Illustrations are original drawings, not photos."
    d.text((X1 - d.textlength(tail, font=font(9, serif=True, italic=True)), y + 1),
           tail, font=font(9, serif=True, italic=True), fill=GREY)

    # ---- navy footer bar y 992-1024
    d.rectangle([0, 992, W, H], fill=NAVY)
    close = "THE WORLD IN ONE DAY — WEDNESDAY 25 NOVEMBER 2026 · ONE PAGE · 36 STORIES · 9 REGIONS"
    ff = font(11, bold=True, serif=False)
    d.text(((W - d.textlength(close, font=ff)) / 2, 1002), close, font=ff, fill=CREAM)

    return img


def main():
    img = build()
    img.save(OUT1, optimize=True)
    img.save(OUT2, optimize=True)
    print("saved", OUT1, "and", OUT2)


if __name__ == "__main__":
    main()
