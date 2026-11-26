#!/usr/bin/env python3
"""Build the News Image 25 Nov 2026 front page — v3, leader-format geometry.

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
OUT1 = os.path.join(BASE, "entry-v3.png")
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
    "AMERICAS": (176, 58, 72),
    "EUROPE": (31, 95, 180),
    "ASIA-PACIFIC": (122, 79, 163),
    "AFRICA": (46, 125, 79),
    "MIDDLE EAST": (217, 123, 41),
    "OCEANIA": (42, 138, 138),
    "WORLD": (90, 107, 124),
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


STATUS_COLORS = {"REPORTED": (34, 110, 60), "SCHEDULED": (31, 95, 180),
                 "CLAIM": (176, 94, 0), "ONGOING": (164, 30, 34),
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
    dict(num=1, place="JIUQUAN, CHINA", topic="SPACE", region="ASIA-PACIFIC",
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
    dict(num=3, place="WASHINGTON, US", topic="ECONOMY", region="AMERICAS",
         status="SCHEDULED", scene="calendar",
         head="America's inflation verdict due tonight",
         body="PCE + Q3 GDP print 13:30 UTC: PCE 3.8% y/y, core 3.2%, GDP "
              "3.4% expected. Nothing printed yet.",
         src="BEA schedule"),
]

MEDIUM = [
    dict(num=4, place="CANBERRA", topic="ECONOMY", region="OCEANIA",
         status="REPORTED", scene="cpi",
         head="Australia inflation jumps to 4.9%",
         body="October CPI beats the 4.8% forecast; power +25.2%.",
         src="ABS · WSJ"),
    dict(num=5, place="TOKYO", topic="MARKETS", region="ASIA-PACIFIC",
         status="REPORTED", scene="nikkei",
         head="Nikkei falls 2.8% on Wednesday",
         body="Chips drag the index to 57,009; Advantest -12%.",
         src="WSJ"),
    dict(num=6, place="MADRID", topic="FOOTBALL", region="EUROPE",
         status="REPORTED", scene="soccer",
         head="Real Madrid thrash PSV 5-1",
         body="From 0-1 down: Valverde, Bellingham, Mbappe x2, Vinicius.",
         src="Reuters"),
    dict(num=7, place="LAUSANNE", topic="FOOTBALL", region="AFRICA",
         status="REPORTED", scene="trophy",
         head="Senegal restored as AFCON champions",
         body="CAS overturns CAF's forfeit ruling; the 1-0 final stands.",
         src="Reuters"),
    dict(num=8, place="NEW YORK", topic="WEATHER", region="AMERICAS",
         status="REPORTED", scene="storm",
         head="Nor'easter threatens Thanksgiving",
         body="Rain 1 in/hr, 50 mph gusts, king-tide flooding.",
         src="Reuters"),
    dict(num=10, place="WASHINGTON", topic="TRADE", region="AMERICAS",
         status="REPORTED", scene="tariff",
         head="Trump tariff findings imminent",
         body="Section 301 probe of 16 partners; new duties expected.",
         src="Reuters"),
    dict(num=11, place="IOWA", topic="SAFETY", region="AMERICAS",
         status="SCHEDULED", scene="blast",
         head="Army to blast 68 barrels of lead azide",
         body="9 a.m. CT detonation; five-mile evacuation urged.",
         src="CNN"),
    dict(num=12, place="LONDON", topic="MARKETS", region="WORLD",
         status="REPORTED", scene="gold",
         head="Gold slips to $3,544 before PCE",
         body="Spot -0.3% as December hike odds firm; silver $40.79.",
         src="Reuters"),
    dict(num=13, place="SAN JOSE", topic="CHIPS", region="AMERICAS",
         status="REPORTED", scene="chipdown",
         head="Nvidia bounce fades; shares -6%",
         body="Nasdaq -1.5% Tuesday as the relief rally fizzles.",
         src="Reuters"),
    dict(num=14, place="CARTAGENA", topic="CRIME", region="AMERICAS",
         status="ONGOING", scene="store",
         head="Hostages held in Cartagena store",
         body="~20 still held after a failed truck robbery; snipers out.",
         src="AP · Reuters"),
]

# ALSO: stories 9 and 15 (moved from the medium grid) plus 16-36,
# SOURCES.md numbering preserved. 23 items, split 12 / 11 by column.
ALSO = [
    (9,  "Trump meets NATO chief Rutte in Florida today", "Reuters", "AMERICAS"),
    (15, "BoE's Bailey faces MPs at 14:15 GMT", "Parliament", "EUROPE"),
    (16, "Citi weighs a return to Venezuela, Bloomberg reports", "Reuters", "AMERICAS"),
    (17, "US jury convicts Huawei of trade-secret theft, fraud", "AP", "AMERICAS"),
    (18, "Unclassified CIA system breached in a cyberattack", "AP", "AMERICAS"),
    (19, "Trump awards Medal of Freedom to Rudy Giuliani, 82", "Reuters", "AMERICAS"),
    (20, "Vatican releases excerpts of Pope Francis' diary", "AP", "WORLD"),
    (21, "Trump pardons Thanksgiving turkeys Freedom & Feathers", "Reuters", "AMERICAS"),
    (22, "Gaza camps flood; WAFA: food-vehicle strike kills 4", "WAFA", "MIDDLE EAST"),
    (23, "Putin vows retaliation as Ukraine hits refineries", "Independent", "EUROPE"),
    (24, "Poland accuses Russia of a deliberate drone incursion", "Independent", "EUROPE"),
    (25, "China extends gallium export-ban suspension 2 months", "Argus", "ASIA-PACIFIC"),
    (26, "Sudan war: Tasis forces claim a Blue Nile base", "Citizen", "AFRICA"),
    (27, "Germany's detailed Q3 GDP due 07:00 GMT", "Reuters", "EUROPE"),
    (28, "US Treasury sells $44bn of 7-year notes at auction", "Reuters", "AMERICAS"),
    (29, "Federal Reserve Beige Book due 14:00 ET", "Fed", "AMERICAS"),
    (30, "US new home sales (October) due 10:00 ET", "Census", "AMERICAS"),
    (31, "Dow tops 50,000 as Nasdaq falls 1.5%, S&P -0.5%", "Reuters", "AMERICAS"),
    (32, "Zimbabwe prophet Uebert Angel arrested, report says", "Radio Gen.", "AFRICA"),
    (33, "NZ seizes ~250kg of drugs hidden in soup sachets", "NZ Police", "OCEANIA"),
    (34, "South Sudan voter sign-up extended to Juba prison", "Tamazuj", "AFRICA"),
    (35, "Ethiopia offers to host an inclusive Sudan dialogue", "Dabanga", "AFRICA"),
    (36, "Reuters poll: Nikkei seen at 65,000 by June 2027", "Reuters", "ASIA-PACIFIC"),
]

# Day-in-numbers figures, each verified against SOURCES.md:
# 4.9% = story 4 (ABS CPI) · -2.8% = story 5 (WSJ Nikkei) ·
# $91.40 = story 3 (Brent settle) · 96% = story 1 (Dec hike odds) ·
# 68 = story 11 (barrels of lead azide) · ~20 = story 14 (hostages held)
NUMBERS = [
    ("4.9%", "Australia's Oct CPI y/y", NAVY),
    ("-2.8%", "Nikkei's Wednesday fall", RED),
    ("$91.40", "Brent crude settles", NAVY),
    ("96%", "odds of a Dec Fed hike", NAVY),
    ("68", "barrels of lead azide", NAVY),
    ("~20", "hostages still held", NAVY),
]

TIMELINE = [("00:18", "Shenzhou liftoff"), ("00:30", "Australia CPI"),
            ("13:30", "PCE + GDP due"), ("14:15", "Bailey at MPs"),
            ("15:00", "Iowa detonation"), ("19:00", "Beige Book")]

REGION_TABS = [("AMERICAS", 16), ("EUROPE", 5), ("ASIA-PACIFIC", 4),
               ("AFRICA", 5), ("MIDDLE EAST", 2), ("OCEANIA", 2), ("WORLD", 2)]

PINS = {  # num -> (lon, lat, region) for the 13 illustrated stories
    1: (100.3, 40.9, "ASIA-PACIFIC"), 2: (56.3, 26.5, "MIDDLE EAST"),
    3: (-77.0, 38.9, "AMERICAS"), 4: (149.1, -35.3, "OCEANIA"),
    5: (139.7, 35.7, "ASIA-PACIFIC"), 6: (-3.7, 40.4, "EUROPE"),
    7: (-17.4, 14.7, "AFRICA"), 8: (-74.0, 41.5, "AMERICAS"),
    10: (-79.5, 36.8, "AMERICAS"), 11: (-91.3, 40.8, "AMERICAS"),
    12: (-0.1, 51.5, "EUROPE"), 13: (-121.9, 37.3, "AMERICAS"),
    14: (-75.5, 10.4, "AMERICAS"),
}


# ---------------------------------------------------------------- scenes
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
        _sky(draw, box, (16, 24, 54), (64, 90, 140))
        for sx, sy in [(x0 + 14, y0 + 10), (x1 - 30, y0 + 16), (x0 + w // 3, y0 + 6),
                       (x1 - 70, y0 + 8), (x0 + 40, y0 + 22)]:
            draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
        # launch pad and smoke
        draw.rectangle([x0, y1 - 8, x1, y1], fill=(40, 60, 44))
        draw.rectangle([cx - 30, y1 - 14, cx + 30, y1 - 8], fill=(90, 90, 86))
        for dx, r in [(-38, 7), (-24, 9), (26, 8), (40, 6)]:
            draw.ellipse([cx + dx - r, y1 - 12 - r, cx + dx + r, y1 - 12 + r],
                         fill=(210, 216, 224))
        draw.rectangle([cx + 22, y0 + 30, cx + 26, y1 - 14], fill=(120, 126, 134))
        # rocket body
        draw.polygon([(cx, y0 + 4), (cx - 9, y0 + 44), (cx + 9, y0 + 44)], fill=(230, 236, 242))
        draw.rectangle([cx - 9, y0 + 44, cx + 9, y0 + 70], fill=(242, 183, 5))
        draw.rectangle([cx - 9, y0 + 44, cx + 9, y0 + 52], fill=(164, 30, 34))
        draw.ellipse([cx - 3, y0 + 26, cx + 3, y0 + 34], fill=(31, 95, 180))
        draw.polygon([(cx - 9, y0 + 70), (cx - 16, y0 + 82), (cx - 9, y0 + 78)], fill=(164, 30, 34))
        draw.polygon([(cx + 9, y0 + 70), (cx + 16, y0 + 82), (cx + 9, y0 + 78)], fill=(164, 30, 34))
        draw.polygon([(cx - 5, y0 + 80), (cx + 5, y0 + 80), (cx, y1 - 10)], fill=(255, 170, 40))
    elif kind == "tanker":
        _sky(draw, box, (250, 196, 120), (214, 120, 60))
        draw.ellipse([x1 - 56, y0 + 6, x1 - 24, y0 + 38], fill=(255, 236, 190))
        draw.rectangle([x0, y1 - 24, x1, y1], fill=(24, 68, 110))
        for i in range(4):
            wy = y1 - 18 + i * 5
            draw.line([(x0 + 10 + (i % 2) * 22, wy), (x0 + 60 + (i % 2) * 22, wy)],
                      fill=(90, 150, 190), width=1)
            draw.line([(x1 - 90 + (i % 2) * 18, wy), (x1 - 40 + (i % 2) * 18, wy)],
                      fill=(90, 150, 190), width=1)
        # distant second ship silhouette
        draw.polygon([(x1 - 120, y1 - 34), (x1 - 66, y1 - 34), (x1 - 74, y1 - 26),
                      (x1 - 112, y1 - 26)], fill=(120, 84, 60))
        draw.rectangle([x1 - 104, y1 - 42, x1 - 84, y1 - 34], fill=(120, 84, 60))
        # main tanker
        draw.polygon([(x0 + 12, y1 - 42), (x1 - 130, y1 - 42), (x1 - 142, y1 - 22),
                      (x0 + 22, y1 - 22)], fill=(40, 44, 52))
        for i, c in enumerate([(164, 30, 34), (242, 183, 5), (31, 95, 180), (46, 125, 79)]):
            draw.rectangle([x0 + 26 + i * 22, y1 - 60, x0 + 44 + i * 22, y1 - 42], fill=c)
        draw.rectangle([x0 + 128, y1 - 56, x0 + 140, y1 - 42], fill=(70, 76, 86))
        # mine with spark lines
        draw.ellipse([cx + 30, y1 - 70, cx + 42, y1 - 58], fill=(20, 20, 20))
        draw.ellipse([cx + 34, y1 - 66, cx + 38, y1 - 62], fill=(255, 200, 60))
        draw.line([(cx + 36, y1 - 58), (cx + 22, y1 - 46)], fill=(255, 200, 60), width=2)
        draw.line([(cx + 36, y1 - 58), (cx + 50, y1 - 44)], fill=(255, 200, 60), width=2)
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
        draw.rectangle(box, fill=(232, 240, 244))
        for i, v in enumerate([0.35, 0.45, 0.42, 0.55, 0.72, 0.95]):
            bx = x0 + w * (0.05 + i * 0.11)
            bh = v * h * 0.85
            draw.rectangle([bx, y1 - 2 - bh, bx + w * 0.07, y1 - 2],
                           fill=(164, 30, 34) if i == 5 else (31, 95, 180))
        tx("4.9%", 0.72, 0.08, (164, 30, 34), font(12, bold=True, serif=False))
    elif kind == "nikkei":
        draw.rectangle(box, fill=(24, 34, 54))
        pts = [(x0 + w * 0.05, y0 + h * 0.25), (x0 + w * 0.35, y0 + h * 0.45),
               (x0 + w * 0.65, y0 + h * 0.40), (x1 - w * 0.06, y1 - h * 0.15)]
        draw.line(pts, fill=(255, 90, 80), width=2)
        tx("-2.8%", 0.05, 0.08, (255, 255, 255), font(12, bold=True, serif=False))
    elif kind == "soccer":
        draw.rectangle(box, fill=(34, 110, 60))
        draw.ellipse([cx - h * 0.32, y0 + h * 0.18, cx + h * 0.32, y1 - h * 0.18],
                     fill=(252, 250, 244))
        draw.ellipse([cx - h * 0.10, y0 + h * 0.40, cx + h * 0.10, y0 + h * 0.60], fill=(26, 26, 26))
        tx("5-1", 0.05, 0.10, (255, 255, 255), font(12, bold=True, serif=False))
    elif kind == "trophy":
        draw.rectangle(box, fill=(200, 140, 20))
        draw.polygon([(cx - w * 0.08, y0 + h * 0.10), (cx + w * 0.08, y0 + h * 0.10),
                      (cx + w * 0.05, y0 + h * 0.62), (cx - w * 0.05, y0 + h * 0.62)],
                     fill=(255, 220, 90))
        draw.rectangle([cx - w * 0.02, y0 + h * 0.62, cx + w * 0.02, y0 + h * 0.80], fill=(255, 220, 90))
        draw.rectangle([cx - w * 0.07, y0 + h * 0.80, cx + w * 0.07, y1 - h * 0.05], fill=(255, 220, 90))
        tx("CAS", 0.05, 0.10, (255, 255, 255), font(12, bold=True, serif=False))
    elif kind == "storm":
        draw.rectangle(box, fill=(90, 104, 128))
        for fx, fy, r in [(0.30, 0.35, 0.16), (0.50, 0.28, 0.20), (0.68, 0.36, 0.15)]:
            draw.ellipse([x0 + fx * w - r * w, y0 + fy * h - r * h,
                          x0 + fx * w + r * w, y0 + fy * h + r * h], fill=(70, 80, 96))
        draw.polygon([(cx - 3, y0 + h * 0.45), (cx + 3, y0 + h * 0.45), (cx - 2, y0 + h * 0.70),
                      (cx + 6, y0 + h * 0.70), (cx - 3, y1 - h * 0.05)], fill=(242, 183, 5))
        tx("50 mph", 0.78, 0.10, (255, 255, 255))
    elif kind == "tariff":
        draw.rectangle(box, fill=(24, 52, 96))
        for i, c in enumerate([(164, 30, 34), (242, 183, 5), (31, 95, 180), (46, 125, 79)]):
            bx = x0 + w * (0.30 + i * 0.13)
            draw.rectangle([bx, y0 + h * 0.30, bx + w * 0.10, y1 - h * 0.12], fill=c)
        tx("301", 0.05, 0.12, (255, 255, 255), font(12, bold=True, serif=False))
    elif kind == "blast":
        draw.rectangle(box, fill=(220, 120, 50))
        draw.ellipse([cx - h * 0.34, y0 + h * 0.08, cx + h * 0.34, y1 - h * 0.08], fill=(255, 200, 60))
        tx("09:00 CT", 0.05, 0.12, (120, 30, 10))
    elif kind == "gold":
        draw.rectangle(box, fill=(40, 40, 44))
        for i in range(3):
            bx = x0 + w * (0.52 + i * 0.13)
            draw.polygon([(bx, y1 - h * 0.12), (bx + w * 0.02, y0 + h * 0.30),
                          (bx + w * 0.09, y0 + h * 0.30), (bx + w * 0.11, y1 - h * 0.12)],
                         fill=(242, 183, 5))
        tx("$3,544", 0.05, 0.12, (242, 183, 5), font(12, bold=True, serif=False))
    elif kind == "chipdown":
        draw.rectangle(box, fill=(24, 34, 54))
        draw.rounded_rectangle([cx - w * 0.12, y0 + h * 0.18, cx + w * 0.12, y1 - h * 0.18],
                               radius=3, fill=(46, 125, 79))
        draw.text((cx - 8, y0 + h * 0.30), "AI", font=font(10, bold=True, serif=False),
                  fill=(252, 250, 244))
        tx("-6%", 0.05, 0.12, (255, 90, 80), font(12, bold=True, serif=False))
    elif kind == "store":
        draw.rectangle(box, fill=(232, 240, 244))
        draw.rectangle([x0 + w * 0.30, y0 + h * 0.28, x1 - w * 0.30, y1 - h * 0.10], fill=(31, 95, 180))
        draw.rectangle([x0 + w * 0.30, y0 + h * 0.28, x1 - w * 0.30, y0 + h * 0.48], fill=(164, 30, 34))
        draw.rectangle([cx - w * 0.06, y0 + h * 0.55, cx + w * 0.06, y1 - h * 0.10], fill=(252, 250, 244))
        tx("EXITO", 0.05, 0.14, (14, 34, 68))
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
    right = "36 STORIES · 7 REGIONS · EVERY ONE FROM WEDNESDAY 25 NOVEMBER 2026"
    d.text((X1 - d.textlength(right, font=kf), 5), right, font=kf, fill=AMBER)

    # ---- masthead: Liberation Serif Bold 64, fit to width
    date = "Wednesday 25 November 2026"
    sz = fit_size(d, date, CW, 64, bold=True, serif=True)
    d.text((MX, 30), date, font=font(sz, bold=True, serif=True), fill=NAVY)
    d.line([(MX, 88), (X1, 88)], fill=NAVY, width=2)

    # ---- sub-headline: red italic serif 17
    deck = ("Pakistan's first astronaut reaches orbit · Mines stalk Hormuz · "
            "America's inflation verdict due tonight")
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
        for ri, (num, text, src, region) in enumerate(items):
            yy = rows_y + ri * pitch
            n = chip(d, cx, int(yy), str(num), REGION_COLORS[region],
                     f=font(8.5, bold=True, serif=False), h=13, pad=4)
            tx = cx + n + 5
            tag = f" ({src})"
            avail = cx + col_w2 - tx - d.textlength(tag, font=sf) - 2
            line = trunc(d, text, af, avail)
            d.text((tx, yy + 1), line, font=af, fill=INK)
            d.text((tx + d.textlength(line, font=af) + 2, yy + 2), tag,
                   font=sf, fill=GREY)

    # map panel x 672-1010, y 734-906
    px0, py0, px1, py1 = 672, ay, X1, 906
    d.rectangle([px0, py0, px1, py1], fill=LIGHTMAP, outline=(180, 190, 200))
    d.text((px0 + 8, py0 + 5), "WHERE IT HAPPENED — PIN = STORY",
           font=font(10, bold=True, serif=False), fill=NAVY)
    mx0, my0, mx1, my1 = px0 + 6, py0 + 24, px1 - 6, py1 - 36
    dots = json.load(open(MAP_DOTS))["dots"]
    for lon, lat in dots:
        dx = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        dy = my0 + (83 - lat) / (83 + 56) * (my1 - my0)
        d.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(120, 140, 165))
    # Display offsets (degrees) so the crowded US East Coast pins
    # (3 Washington, 8 New York, 10 Washington-trade, 11 Iowa) stay legible.
    PIN_OFF = {3: (10.0, -6.0), 8: (5.0, 3.5), 10: (-2.0, -3.0), 11: (-3.5, 2.0),
               6: (-6.0, -4.0)}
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
    lx, ly = px0 + 8, py1 - 30
    for ri, group in enumerate([REGION_TABS[:4], REGION_TABS[4:]]):
        lx = px0 + 8
        ly = py1 - 30 + ri * 13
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
             "in some time zone. Kept out as earlier days: Nvidia +31% (Mon 23) · "
             "EU sanctions package (Mon 23) · COP31 collapse (Sun 22) · US "
             "confidence 103.3 (Tue 24) · Chen Jining probe (Tue 24) · "
             "Simalungun crash (Fri 20).")
    lines = wrap(audit, font(10, serif=False), X1 - 130 - 10, d)[:2]
    draw_lines(d, 132, y + 7, lines, font(10, serif=False), INK, 13)

    # ---- status legend strip y 962-986
    y = 964
    x = MX
    lf9 = font(9, serif=False)
    for status, meaning in [("REPORTED", "wire-carried"), ("CLAIM", "one side's account"),
                            ("ONGOING", "still unfolding"),
                            ("SCHEDULED", "set for today, not yet happened")]:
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
    close = "THE WORLD IN ONE DAY — WEDNESDAY 25 NOVEMBER 2026 · ONE PAGE · 36 STORIES · 7 REGIONS"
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
