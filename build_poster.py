#!/usr/bin/env python3
"""Build the News Image 25 Nov 2026 front page — fresh original code.

Renders a 1024x1024 PNG broadsheet from the verified stories in
SOURCES.md. Deterministic: fixed data, no randomness, no clock, no network.
"""
import json
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/home/hatch/workspace/news-image-25/entry/entry.png"
MAP_DOTS = "/home/hatch/workspace/news-image-25/entry/map-dots.json"

CREAM = (247, 243, 232)
PAPER = (252, 250, 244)
NAVY = (14, 34, 68)
NAVY2 = (24, 52, 96)
INK = (26, 26, 26)
GREY = (90, 90, 86)
RED = (164, 30, 34)
AMBER = (242, 183, 5)
SKY = (176, 208, 232)
LIGHTMAP = (226, 233, 240)

REGION_COLORS = {
    "AMERICAS": (176, 58, 72),
    "EUROPE": (31, 95, 180),
    "ASIA-PACIFIC": (122, 79, 163),
    "AFRICA": (46, 125, 79),
    "MIDDLE EAST": (217, 123, 41),
    "OCEANIA": (42, 138, 138),
    "WORLD": (90, 107, 124),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
_cache = {}


def font(size, bold=False, serif=True):
    key = (size, bold, serif)
    if key not in _cache:
        name = ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf") if serif \
            else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        _cache[key] = ImageFont.truetype(FONT_DIR + name, size)
    return _cache[key]


def text_w(draw, xy, s, f, fill):
    draw.text(xy, s, font=f, fill=fill)


def fit_size(draw, s, max_w, start, bold=False, serif=True):
    """Largest font size <= start whose rendered width fits max_w."""
    size = start
    while size > 8 and draw.textlength(s, font=font(size, bold, serif)) > max_w:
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


def status_chip(draw, x, y, status):
    colors = {"REPORTED": (34, 110, 60), "SCHEDULED": (31, 95, 180),
              "CLAIM": (176, 94, 0), "ONGOING": (164, 30, 34),
              "ON RECORD": (90, 107, 124)}
    return chip(draw, x, y, status, colors.get(status, (90, 107, 124)))


# ---------------------------------------------------------------- data
HEROES = [
    dict(num=1, place="JIUQUAN, CHINA", topic="SPACE", region="ASIA-PACIFIC",
         status="REPORTED", scene="rocket",
         head="Pakistan's first astronaut reaches orbit",
         body="Long March-2F lifts off 00:18 UTC; Muhammad Zeeshan Ali, 40, is the "
              "first Pakistani in orbit.",
         src="Reuters"),
    dict(num=2, place="STRAIT OF HORMUZ", topic="ENERGY", region="MIDDLE EAST",
         status="CLAIM", scene="tanker",
         head="Mines stalk Hormuz as Riyadh tower is hit again",
         body="Iran's Guards say a container ship hit a mine; a Houthi strike "
              "wounds 11 at Riyadh's PIF Tower.",
         src="DeepDraft · Saudi Civil Defense"),
    dict(num=3, place="WASHINGTON, US", topic="ECONOMY", region="AMERICAS",
         status="SCHEDULED", scene="calendar",
         head="America's inflation verdict due tonight",
         body="PCE + Q3 GDP print 20:30 WIB: PCE 3.8% y/y, core 3.2%, GDP 3.4% "
              "expected. No result yet.",
         src="BEA schedule"),
]

MEDIUM = [
    dict(num=4, place="CANBERRA, AUSTRALIA", topic="ECONOMY", region="OCEANIA",
         status="REPORTED", scene="cpi",
         head="Australia's inflation jumps to 4.9%",
         body="October CPI beats forecast; power +25.2% (ABS)",
         src="ABS · WSJ"),
    dict(num=5, place="TOKYO, JAPAN", topic="MARKETS", region="ASIA-PACIFIC",
         status="REPORTED", scene="nikkei",
         head="Nikkei falls 2.8% on Wednesday",
         body="Chips drag index to 57,009; Advantest −12% (WSJ)",
         src="WSJ"),
    dict(num=6, place="MADRID, SPAIN", topic="FOOTBALL", region="EUROPE",
         status="REPORTED", scene="soccer",
         head="Real Madrid roar back to thrash PSV 5–1",
         body="Bellingham, Mbappe x2, Vinicius strike (Reuters)",
         src="Reuters"),
    dict(num=7, place="LAUSANNE, SWITZERLAND", topic="FOOTBALL", region="AFRICA",
         status="REPORTED", scene="trophy",
         head="Senegal reinstated as AFCON champions",
         body="CAS overturns CAF ruling; final stands (Reuters)",
         src="Reuters"),
    dict(num=8, place="NEW YORK, US", topic="WEATHER", region="AMERICAS",
         status="REPORTED", scene="storm",
         head="Nor'easter and king tides threaten Thanksgiving",
         body="Rain, 50 mph gusts; coastal flooding (Reuters)",
         src="Reuters"),
    dict(num=9, place="PALM BEACH, US", topic="DIPLOMACY", region="AMERICAS",
         status="SCHEDULED", scene="meet",
         head="Trump to meet NATO chief Rutte today",
         body="Talks in Florida after Trump's Asia trip (Reuters)",
         src="Reuters · White House"),
    dict(num=10, place="WASHINGTON, US", topic="TRADE", region="AMERICAS",
         status="REPORTED", scene="tariff",
         head="Trump tariffs probe findings imminent",
         body="Section 301 findings; new duties expected (Reuters)",
         src="Reuters"),
    dict(num=11, place="MIDDLETOWN, IOWA", topic="SAFETY", region="AMERICAS",
         status="SCHEDULED", scene="blast",
         head="Army to detonate 68 barrels of lead azide",
         body="Largest blast in ~50 years; 5-mile evacuation (CNN)",
         src="CNN"),
    dict(num=12, place="LONDON, UK", topic="MARKETS", region="WORLD",
         status="REPORTED", scene="gold",
         head="Gold slips to $3,544 ahead of PCE",
         body="Spot gold −0.3% as December hike odds rise (Reuters)",
         src="Reuters"),
    dict(num=13, place="SAN JOSE, US", topic="CHIPS", region="AMERICAS",
         status="REPORTED", scene="chipdown",
         head="Nvidia bounce fades; shares −6% Tuesday",
         body="Nasdaq −1.5%; Dow tops 50,000 (Reuters)",
         src="Reuters"),
    dict(num=14, place="CARTAGENA, COLOMBIA", topic="CRIME", region="AMERICAS",
         status="ONGOING", scene="store",
         head="Supermarket hostage standoff continues",
         body="Gunmen seized ~30; ~20 still held, snipers out (AP)",
         src="AP · Reuters"),
    dict(num=15, place="LONDON, UK", topic="ECONOMY", region="EUROPE",
         status="SCHEDULED", scene="parliament",
         head="BoE's Bailey faces MPs at 14:15 GMT",
         body="Evidence on November policy report (Parliament)",
         src="UK Parliament"),
]

ALSO = [
    (16, "Citi weighs a return to Venezuela five years after exiting", "Reuters", "AMERICAS", "bank"),
    (17, "US jury convicts Huawei of trade-secret theft and bank fraud", "AP", "AMERICAS", "gavel"),
    (18, "An unclassified CIA system was breached in a cyberattack", "AP", "AMERICAS", "lock"),
    (19, "Trump awards Medal of Freedom to Rudy Giuliani, 82", "Reuters", "AMERICAS", "medal"),
    (20, "Vatican releases excerpts of Pope Francis' private diary", "AP", "WORLD", "book"),
    (21, "Trump pardons Thanksgiving turkeys Freedom and Feathers", "Reuters", "AMERICAS", "bird"),
    (22, "Gaza camps flood; WAFA: strike on food vehicle kills 4", "WAFA", "MIDDLE EAST", "rain"),
    (23, "Putin vows retaliation as Ukraine keeps hitting refineries", "Independent", "EUROPE", "flame"),
    (24, "Poland accuses Russia of a deliberate drone incursion", "Independent", "EUROPE", "drone"),
    (25, "China extends gallium export-ban suspension by two months", "Argus", "ASIA-PACIFIC", "chip"),
    (26, "Sudan war: Tasis forces claim a Blue Nile base captured", "Citizen", "AFRICA", "flag"),
    (27, "Germany's detailed Q3 GDP due 07:00 GMT", "Reuters", "EUROPE", "chart"),
    (28, "US Treasury sells $44bn of 7-year notes at auction", "Reuters", "AMERICAS", "bond"),
    (29, "Federal Reserve Beige Book due 14:00 ET", "Fed", "AMERICAS", "book"),
    (30, "US new home sales (October) due 10:00 ET", "Census", "AMERICAS", "house"),
    (31, "Dow tops 50,000 as Nasdaq falls 1.5% and S&P 500 −0.5%", "Reuters", "AMERICAS", "chart"),
    (32, "Zimbabwe prophet Uebert Angel arrested over alleged sex offences", "Radio Generation", "AFRICA", "gavel"),
    (33, "NZ seizes ~250kg of drugs hidden in onion-soup sachets", "NZ Police", "OCEANIA", "box"),
    (34, "South Sudan voter sign-up extended to Juba Central Prison", "Radio Tamazuj", "AFRICA", "ballot"),
    (35, "Ethiopia offers to host an inclusive Sudanese dialogue", "Radio Dabanga", "AFRICA", "hand"),
    (36, "Nikkei seen at 65,000 by June 2027, a Reuters poll finds", "Reuters", "ASIA-PACIFIC", "chart"),
]

NUMBERS = [
    ("4.9%", "Australia's Oct CPI — fastest in ~3 years"),
    ("-2.8%", "Nikkei's Wednesday fall, led by chips"),
    ("$91.40", "Brent settles on Hormuz tension"),
    ("68", "barrels of lead azide, Iowa blast"),
    ("20", "hostages still held in Cartagena"),
]

TIMELINE = ("00:18 Shenzhou liftoff  ·  00:30 GMT Australia CPI 4.9%  ·  "
             "09:00 CT Iowa detonation  ·  14:15 GMT Bailey testifies  ·  "
             "20:30 WIB PCE + GDP due")

REGION_TABS = [("AMERICAS", 16), ("EUROPE", 5), ("ASIA-PACIFIC", 4),
               ("AFRICA", 5), ("MIDDLE EAST", 2), ("OCEANIA", 2), ("WORLD", 2)]

PINS = {  # num -> (lon, lat, region)
    1: (100.3, 40.9, "ASIA-PACIFIC"), 2: (56.3, 26.5, "MIDDLE EAST"),
    3: (-77.0, 38.9, "AMERICAS"), 4: (149.1, -35.3, "OCEANIA"),
    5: (139.7, 35.7, "ASIA-PACIFIC"), 6: (-3.7, 40.4, "EUROPE"),
    7: (-17.4, 14.7, "AFRICA"), 8: (-74.0, 41.5, "AMERICAS"),
    9: (-80.0, 26.7, "AMERICAS"),
    11: (-91.3, 40.8, "AMERICAS"),
    13: (-121.9, 37.3, "AMERICAS"), 14: (-75.5, 10.4, "AMERICAS"),
    15: (-0.1, 51.5, "EUROPE"),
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
    """Draw a small original illustration inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "rocket":
        _sky(draw, box, (16, 24, 54), (64, 90, 140))
        for sx, sy in [(x0 + 14, y0 + 12), (x1 - 30, y0 + 20), (x0 + w // 2, y0 + 8)]:
            draw.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
        draw.polygon([(cx, y0 + 8), (cx - 9, y0 + 52), (cx + 9, y0 + 52)], fill=(230, 236, 242))
        draw.rectangle([cx - 9, y0 + 52, cx + 9, y0 + 78], fill=(242, 183, 5))
        draw.rectangle([cx - 9, y0 + 52, cx + 9, y0 + 60], fill=(164, 30, 34))
        draw.polygon([(cx - 9, y0 + 78), (cx - 16, y0 + 90), (cx - 9, y0 + 84)], fill=(164, 30, 34))
        draw.polygon([(cx + 9, y0 + 78), (cx + 16, y0 + 90), (cx + 9, y0 + 84)], fill=(164, 30, 34))
        draw.polygon([(cx - 5, y0 + 90), (cx + 5, y0 + 90), (cx, y1 - 6)], fill=(255, 170, 40))
        draw.rectangle([x0, y1 - 8, x1, y1], fill=(40, 60, 44))
    elif kind == "tanker":
        _sky(draw, box, (250, 196, 120), (214, 120, 60))
        draw.ellipse([x1 - 52, y0 + 8, x1 - 20, y0 + 40], fill=(255, 236, 190))
        draw.rectangle([x0, y1 - 26, x1, y1], fill=(24, 68, 110))
        draw.polygon([(x0 + 12, y1 - 44), (x1 - 14, y1 - 44), (x1 - 26, y1 - 24), (x0 + 22, y1 - 24)],
                     fill=(40, 44, 52))
        for i, c in enumerate([(164, 30, 34), (242, 183, 5), (31, 95, 180)]):
            draw.rectangle([x0 + 26 + i * 20, y1 - 62, x0 + 42 + i * 20, y1 - 44], fill=c)
        draw.ellipse([cx - 5, y1 - 74, cx + 5, y1 - 64], fill=(20, 20, 20))
        draw.ellipse([cx - 2, y1 - 71, cx + 2, y1 - 67], fill=(255, 200, 60))
        draw.line([(cx, y1 - 64), (cx - 14, y1 - 52)], fill=(255, 200, 60), width=2)
        draw.line([(cx, y1 - 64), (cx + 12, y1 - 50)], fill=(255, 200, 60), width=2)
    elif kind == "calendar":
        _sky(draw, box, (24, 52, 96), (52, 96, 150))
        draw.rounded_rectangle([cx - 42, y0 + 14, cx + 42, y1 - 10], radius=6, fill=(252, 250, 244))
        draw.rectangle([cx - 42, y0 + 14, cx + 42, y0 + 34], fill=(164, 30, 34))
        draw.text((cx - 30, y0 + 16), "NOV 25", font=font(11, bold=True, serif=False), fill=(255, 255, 255))
        draw.text((cx - 22, y0 + 44), "20:30", font=font(20, bold=True, serif=False), fill=(14, 34, 68))
        draw.text((cx - 30, y0 + 70), "PCE + GDP", font=font(11, bold=True, serif=False), fill=(90, 90, 86))
    elif kind == "cpi":
        _sky(draw, box, (232, 240, 244), (200, 216, 228))
        vals = [0.35, 0.45, 0.42, 0.55, 0.72, 0.95]
        bw = w // 8
        for i, v in enumerate(vals):
            bx = x0 + 12 + i * (bw + 4)
            bh = int(v * (h - 22))
            draw.rectangle([bx, y1 - 8 - bh, bx + bw, y1 - 8],
                           fill=(164, 30, 34) if i == len(vals) - 1 else (31, 95, 180))
        draw.text((x0 + 10, y0 + 4), "4.9%", font=font(13, bold=True, serif=False), fill=(164, 30, 34))
    elif kind == "nikkei":
        _sky(draw, box, (24, 34, 54), (52, 68, 96))
        pts = [(x0 + 8, y0 + 16), (x0 + w // 3, y0 + 26), (x0 + 2 * w // 3, y0 + 22), (x1 - 10, y1 - 12)]
        draw.line(pts, fill=(255, 90, 80), width=3)
        draw.polygon([(x1 - 22, y1 - 16), (x1 - 8, y1 - 16), (x1 - 15, y1 - 4)], fill=(255, 90, 80))
        draw.text((x0 + 8, y0 + 4), "-2.8%", font=font(12, bold=True, serif=False), fill=(255, 255, 255))
    elif kind == "soccer":
        _sky(draw, box, (34, 110, 60), (90, 160, 90))
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(252, 250, 244),
                     outline=(26, 26, 26), width=2)
        draw.polygon([(cx, cy - 10), (cx + 10, cy - 3), (cx + 6, cy + 9), (cx - 6, cy + 9), (cx - 10, cy - 3)],
                     fill=(26, 26, 26))
        draw.text((x0 + 8, y0 + 4), "5-1", font=font(13, bold=True, serif=False), fill=(255, 255, 255))
    elif kind == "trophy":
        _sky(draw, box, (242, 183, 5), (200, 140, 20))
        draw.polygon([(cx - 20, y0 + 14), (cx + 20, y0 + 14), (cx + 14, y0 + 52), (cx - 14, y0 + 52)],
                     fill=(255, 220, 90))
        draw.arc([cx - 34, y0 + 16, cx - 8, y0 + 44], 90, 270, fill=(255, 220, 90), width=5)
        draw.arc([cx + 8, y0 + 16, cx + 34, y0 + 44], -90, 90, fill=(255, 220, 90), width=5)
        draw.rectangle([cx - 5, y0 + 52, cx + 5, y0 + 66], fill=(255, 220, 90))
        draw.rectangle([cx - 16, y0 + 66, cx + 16, y0 + 72], fill=(255, 220, 90))
        draw.text((cx - 8, y0 + 26), "1", font=font(16, bold=True, serif=False), fill=(164, 30, 34))
    elif kind == "storm":
        _sky(draw, box, (90, 104, 128), (140, 150, 160))
        for ox, oy, r in [(x0 + 26, y0 + 18, 16), (x0 + 52, y0 + 10, 20), (x0 + 78, y0 + 20, 15)]:
            draw.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(70, 80, 96))
        draw.polygon([(cx - 6, y0 + 34), (cx + 2, y0 + 34), (cx - 4, y0 + 56), (cx + 8, y0 + 56),
                      (cx - 4, y0 + 80)], fill=(242, 183, 5))
        for i in range(3):
            rx = x0 + 22 + i * 26
            draw.line([(rx, y1 - 22), (rx - 4, y1 - 12)], fill=(31, 95, 180), width=2)
            draw.line([(rx + 8, y1 - 22), (rx + 4, y1 - 12)], fill=(31, 95, 180), width=2)
    elif kind == "meet":
        _sky(draw, box, (232, 240, 244), (200, 216, 228))
        draw.rectangle([x0 + 16, y0 + 14, x0 + 16 + w // 2 - 22, y1 - 14], fill=(164, 30, 34))
        draw.rectangle([x1 - 16 - (w // 2 - 22), y0 + 14, x1 - 16, y1 - 14], fill=(31, 95, 180))
        draw.text((x0 + 22, y0 + 30), "US", font=font(12, bold=True, serif=False), fill=(255, 255, 255))
        draw.text((x1 - 52, y0 + 30), "NATO", font=font(12, bold=True, serif=False), fill=(255, 255, 255))
        draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(242, 183, 5))
        draw.text((cx - 7, cy - 9), "M", font=font(13, bold=True, serif=False), fill=(14, 34, 68))
    elif kind == "tariff":
        _sky(draw, box, (24, 52, 96), (52, 96, 150))
        draw.rectangle([x0 + 10, y1 - 20, x1 - 10, y1 - 8], fill=(90, 90, 86))
        for i, c in enumerate([(164, 30, 34), (242, 183, 5), (31, 95, 180), (46, 125, 79)]):
            draw.rectangle([x0 + 14 + i * 26, y1 - 44, x0 + 36 + i * 26, y1 - 20], fill=c)
        draw.text((x0 + 10, y0 + 4), "301", font=font(13, bold=True, serif=False), fill=(255, 255, 255))
    elif kind == "blast":
        _sky(draw, box, (250, 200, 120), (220, 120, 50))
        draw.ellipse([cx - 26, y0 + 10, cx + 26, y0 + 62], fill=(255, 170, 40))
        draw.ellipse([cx - 14, y0 + 22, cx + 14, y0 + 50], fill=(255, 220, 90))
        draw.rectangle([x0, y1 - 12, x1, y1], fill=(60, 50, 40))
        draw.text((x0 + 8, y0 + 4), "09:00 CT", font=font(11, bold=True, serif=False), fill=(120, 30, 10))
    elif kind == "gold":
        _sky(draw, box, (40, 40, 44), (80, 80, 88))
        for i in range(3):
            bx = x0 + 16 + i * 30
            draw.polygon([(bx, y1 - 18), (bx + 6, y1 - 40), (bx + 22, y1 - 40), (bx + 28, y1 - 18)],
                         fill=(242, 183, 5))
        draw.text((x0 + 10, y0 + 4), "$3,544", font=font(13, bold=True, serif=False), fill=(242, 183, 5))
    elif kind == "chipdown":
        _sky(draw, box, (24, 34, 54), (52, 68, 96))
        draw.rounded_rectangle([cx - 30, cy - 22, cx + 30, cy + 22], radius=4, fill=(46, 125, 79))
        draw.rectangle([cx - 16, cy - 8, cx + 16, cy + 8], fill=(252, 250, 244))
        draw.text((cx - 11, cy - 8), "AI", font=font(12, bold=True, serif=False), fill=(46, 125, 79))
        for dx in (-24, 24):
            for dy in (-12, 0, 12):
                draw.line([(cx + dx, cy + dy), (cx + dx + (6 if dx < 0 else -6), cy + dy)],
                          fill=(242, 183, 5), width=2)
        draw.text((x0 + 8, y0 + 4), "-6%", font=font(12, bold=True, serif=False), fill=(255, 90, 80))
    elif kind == "store":
        _sky(draw, box, (232, 240, 244), (200, 216, 228))
        draw.rectangle([x0 + 14, y0 + 26, x1 - 14, y1 - 10], fill=(31, 95, 180))
        draw.rectangle([x0 + 14, y0 + 26, x1 - 14, y0 + 40], fill=(164, 30, 34))
        draw.text((x0 + 22, y0 + 28), "EXIT0", font=font(10, bold=True, serif=False), fill=(255, 255, 255))
        draw.rectangle([cx - 16, y0 + 52, cx + 16, y1 - 10], fill=(252, 250, 244))
        draw.polygon([(x0 + 14, y1 - 16), (x1 - 14, y1 - 16), (x1 - 14, y1 - 10), (x0 + 14, y1 - 10)],
                     fill=(242, 183, 5))
    elif kind == "parliament":
        _sky(draw, box, (232, 240, 244), (200, 216, 228))
        draw.polygon([(cx, y0 + 8), (cx - 34, y0 + 34), (cx + 34, y0 + 34)], fill=(90, 107, 124))
        draw.rectangle([x0 + 20, y0 + 34, x1 - 20, y0 + 44], fill=(90, 107, 124))
        for i in range(4):
            px = x0 + 26 + i * 20
            draw.rectangle([px, y0 + 44, px + 10, y1 - 10], fill=(120, 134, 150))
        draw.rectangle([x0 + 20, y1 - 10, x1 - 20, y1 - 4], fill=(90, 107, 124))
    else:  # generic: coloured band with big initial
        draw.rectangle(box, fill=(200, 216, 228))
        draw.text((cx - 8, cy - 12), kind[0].upper(), font=font(18, bold=True, serif=False), fill=NAVY)


def icon(draw, kind, box):
    """Small 12x12 pictogram for ALSO rows, drawn in a coloured tile."""
    x0, y0, x1, y1 = box
    palette = {"bank": (31, 95, 180), "gavel": (90, 107, 124), "lock": (46, 125, 79),
               "medal": (242, 183, 5), "book": (122, 79, 163), "bird": (217, 123, 41),
               "rain": (31, 95, 180), "flame": (200, 60, 30), "drone": (90, 107, 124),
               "chip": (46, 125, 79), "flag": (164, 30, 34), "chart": (31, 95, 180),
               "bond": (122, 79, 163), "house": (217, 123, 41), "box": (176, 120, 60),
               "ballot": (42, 138, 138), "hand": (46, 125, 79)}
    c = palette.get(kind, (90, 107, 124))
    draw.rectangle(box, fill=c)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    fg = (255, 255, 255)
    if kind in ("chart",):
        draw.line([(x0 + 2, y1 - 3), (cx, y0 + 5), (x1 - 2, y0 + 3)], fill=fg, width=1)
    elif kind in ("flag",):
        draw.line([(x0 + 3, y0 + 2), (x0 + 3, y1 - 2)], fill=fg, width=1)
        draw.polygon([(x0 + 3, y0 + 2), (x1 - 2, y0 + 4), (x0 + 3, y0 + 6)], fill=fg)
    elif kind in ("lock",):
        draw.rectangle([x0 + 3, y0 + 6, x1 - 3, y1 - 2], fill=fg)
        draw.arc([x0 + 4, y0 + 2, x1 - 4, y0 + 8], 180, 360, fill=fg, width=1)
    elif kind in ("book",):
        draw.rectangle([x0 + 3, y0 + 2, x1 - 3, y1 - 2], outline=fg, width=1)
        draw.line([(cx, y0 + 2), (cx, y1 - 2)], fill=fg, width=1)
    elif kind in ("house",):
        draw.polygon([(x0 + 2, y0 + 7), (cx, y0 + 2), (x1 - 2, y0 + 7)], fill=fg)
        draw.rectangle([x0 + 3, y0 + 7, x1 - 3, y1 - 2], fill=fg)
    elif kind in ("medal",):
        draw.ellipse([cx - 3, y0 + 4, cx + 3, y1 - 2], fill=fg)
    elif kind in ("flame",):
        draw.polygon([(cx, y0 + 2), (cx + 3, y0 + 6), (cx + 2, y1 - 2), (cx - 2, y1 - 2), (cx - 3, y0 + 6)], fill=fg)
    elif kind in ("rain",):
        draw.ellipse([x0 + 2, y0 + 2, x1 - 2, y0 + 6], fill=fg)
        draw.line([(x0 + 3, y0 + 8), (x0 + 3, y1 - 2)], fill=fg, width=1)
        draw.line([(cx, y0 + 8), (cx, y1 - 2)], fill=fg, width=1)
        draw.line([(x1 - 3, y0 + 8), (x1 - 3, y1 - 2)], fill=fg, width=1)
    elif kind in ("bird",):
        draw.ellipse([x0 + 2, y0 + 4, x1 - 3, y1 - 3], fill=fg)
        draw.polygon([(x1 - 3, y0 + 5), (x1, y0 + 7), (x1 - 3, y0 + 8)], fill=fg)
    elif kind in ("drone",):
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=fg)
        draw.line([(x0 + 1, y0 + 2), (x1 - 1, y0 + 2)], fill=fg, width=1)
        draw.line([(x0 + 1, y1 - 2), (x1 - 1, y1 - 2)], fill=fg, width=1)
    elif kind in ("gavel",):
        draw.line([(x0 + 2, y1 - 3), (x1 - 2, y0 + 3)], fill=fg, width=2)
        draw.rectangle([x0 + 6, y0 + 2, x1 - 2, y0 + 5], fill=fg)
    elif kind in ("box",):
        draw.rectangle([x0 + 2, y0 + 3, x1 - 2, y1 - 2], outline=fg, width=1)
        draw.line([(x0 + 2, y0 + 3), (x1 - 2, y1 - 2)], fill=fg, width=1)
    elif kind in ("ballot",):
        draw.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=fg, width=1)
        draw.line([(x0 + 3, cy), (cx - 1, y1 - 3), (x1 - 3, y0 + 3)], fill=fg, width=1)
    elif kind in ("hand",):
        draw.ellipse([cx - 4, y0 + 3, cx + 4, y1 - 3], outline=fg, width=1)
    elif kind in ("chip",):
        draw.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=fg, width=1)
        draw.line([(cx, y0 + 2), (cx, y1 - 2)], fill=fg, width=1)
    elif kind in ("bond",):
        draw.rectangle([x0 + 2, y0 + 3, x1 - 2, y1 - 3], outline=fg, width=1)
        draw.text((x0 + 3, y0 + 2), "$", font=font(7, bold=True, serif=False), fill=fg)
    else:  # bank
        draw.polygon([(x0 + 2, y0 + 5), (cx, y0 + 2), (x1 - 2, y0 + 5)], fill=fg)
        draw.rectangle([x0 + 3, y0 + 6, x1 - 3, y1 - 2], fill=fg)

# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    MX = 16
    CW = W - 2 * MX  # 992

    # masthead
    d.rectangle([0, 0, W, 36], fill=NAVY)
    d.text((MX, 10), "THE WORLD IN ONE DAY", font=font(13, bold=True, serif=False), fill=(247, 243, 232))
    mid = "WEDNESDAY 25 NOVEMBER 2026"
    d.text(((W - d.textlength(mid, font=font(13, bold=True, serif=False))) / 2, 10), mid,
           font=font(13, bold=True, serif=False), fill=AMBER)
    right = "36 STORIES  ·  7 REGIONS  ·  ONE PAGE"
    d.text((W - MX - d.textlength(right, font=font(11, bold=True, serif=False)), 11), right,
           font=font(11, bold=True, serif=False), fill=(200, 210, 225))

    # giant date
    date = "Wednesday 25 November 2026"
    sz = fit_size(d, date, CW, 54, bold=True, serif=True)
    d.text((MX, 44), date, font=font(sz, bold=True, serif=True), fill=NAVY)

    # deck
    deck = ("Pakistan's first astronaut reaches orbit  ·  "
            "Mines stalk Hormuz as Brent climbs  ·  "
            "America's inflation verdict due tonight")
    dsz = fit_size(d, deck, CW, 15, bold=False, serif=True)
    d.text((MX, 104), deck, font=font(dsz, serif=True), fill=RED)

    # region tabs
    y = 128
    x = MX
    for name, count in REGION_TABS:
        label = f"{name} {count}"
        w = chip(d, x, y, label, REGION_COLORS[name], f=font(10, bold=True, serif=False), h=20)
        x += w + 6
    note = "every story illustrated"
    d.text((W - MX - d.textlength(note, font=font(11, serif=True)), y + 3), note,
           font=font(11, serif=True), fill=GREY)

    # timeline strip
    y = 154
    d.rectangle([MX, y, W - MX, y + 18], fill=(232, 228, 216))
    d.text((MX + 6, y + 3), "THE DAY IN UTC", font=font(9, bold=True, serif=False), fill=NAVY)
    d.text((MX + 108, y + 3), TIMELINE, font=font(10, serif=False), fill=INK)

    # heroes + numbers rail
    y0 = 178
    col_w = 240
    gap = 10
    hero_h = 216
    for i, hero in enumerate(HEROES):
        x = MX + i * (col_w + gap)
        scene(d, hero["scene"], (x, y0, x + col_w, y0 + 108))
        d.rectangle([x, y0 + 108, x + col_w, y0 + 110], fill=REGION_COLORS[hero["region"]])
        ly = y0 + 114
        n = chip(d, x, ly, str(hero["num"]), REGION_COLORS[hero["region"]],
                 f=font(10, bold=True, serif=False), h=15)
        d.text((x + n + 5, ly), f"{hero['place']} · {hero['topic']}",
               font=font(9, bold=True, serif=False), fill=REGION_COLORS[hero["region"]])
        sw = status_chip(d, x + col_w - 62, ly, hero["status"])
        hy = ly + 19
        lines = wrap(hero["head"], font(16, bold=True, serif=True), col_w, d)[:2]
        hy = draw_lines(d, x, hy, lines, font(16, bold=True, serif=True), INK, 19)
        by = hy + 3
        blines = wrap(hero["body"], font(10, serif=False), col_w, d)[:2]
        draw_lines(d, x, by, blines, font(10, serif=False), (60, 60, 58), 13)
        d.text((x, y0 + hero_h - 13), f"({hero['src']})", font=font(9, serif=True), fill=GREY)

    # numbers rail
    rx = MX + 3 * (col_w + gap)
    d.rectangle([rx, y0, rx + col_w, y0 + hero_h], fill=NAVY)
    d.text((rx + 10, y0 + 7), "THE DAY IN NUMBERS", font=font(11, bold=True, serif=False), fill=(247, 243, 232))
    d.line([(rx + 10, y0 + 26), (rx + col_w - 10, y0 + 26)], fill=AMBER, width=2)
    ny = y0 + 33
    for big, cap in NUMBERS:
        d.text((rx + 10, ny), big, font=font(18, bold=True, serif=False), fill=AMBER)
        capline = trunc(d, cap, font(9, serif=False), col_w - 20)
        d.text((rx + 10, ny + 22), capline, font=font(9, serif=False), fill=(220, 226, 235))
        ny += 36

    # medium cards: 4 cols x 3 rows
    my0 = 402
    card_h = 96
    vgap = 6
    for idx, card in enumerate(MEDIUM):
        col, row = idx % 4, idx // 4
        x = MX + col * (col_w + gap)
        y = my0 + row * (card_h + vgap)
        d.rectangle([x, y, x + col_w, y + card_h], fill=PAPER, outline=(210, 204, 188))
        banner(d, card["scene"], (x + 1, y + 1, x + col_w - 1, y + 31))
        ty = y + 34
        n = chip(d, x + 4, ty, str(card["num"]), REGION_COLORS[card["region"]],
                 f=font(9, bold=True, serif=False), h=14)
        d.text((x + 4 + n + 4, ty + 1), f"{card['place']} · {card['topic']}",
               font=font(8, bold=True, serif=False), fill=REGION_COLORS[card["region"]])
        status_chip(d, x + col_w - 60, ty, card["status"])
        hy = ty + 17
        hlines = wrap(card["head"], font(12, bold=True, serif=True), col_w - 10, d)[:2]
        hy = draw_lines(d, x + 5, hy, hlines, font(12, bold=True, serif=True), INK, 13)
        src_tag = f" ({card['src']})"
        avail = col_w - 10 - d.textlength(src_tag, font=font(9, serif=False))
        bline = trunc(d, card["body"], font(9, serif=False), avail) + src_tag
        d.text((x + 5, hy + 1), bline, font=font(9, serif=False), fill=(60, 60, 58))

    return img, d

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
    elif kind == "meet":
        draw.rectangle([x0, y0, cx, y1], fill=(164, 30, 34))
        draw.rectangle([cx, y0, x1, y1], fill=(31, 95, 180))
        draw.ellipse([cx - h * 0.28, y0 + h * 0.22, cx + h * 0.28, y1 - h * 0.22], fill=(242, 183, 5))
        draw.text((cx - 5, y0 + h * 0.28), "M", font=font(11, bold=True, serif=False), fill=(14, 34, 68))
        tx("US", 0.06, 0.28, (255, 255, 255))
        tx("NATO", 0.82, 0.28, (255, 255, 255))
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
        tx("ÉXITO", 0.05, 0.14, (14, 34, 68))
    elif kind == "parliament":
        draw.rectangle(box, fill=(232, 240, 244))
        draw.polygon([(cx, y0 + h * 0.08), (cx - w * 0.14, y0 + h * 0.45),
                      (cx + w * 0.14, y0 + h * 0.45)], fill=(90, 107, 124))
        for i in range(4):
            px = x0 + w * (0.38 + i * 0.075)
            draw.rectangle([px, y0 + h * 0.48, px + w * 0.035, y1 - h * 0.08], fill=(120, 134, 150))
        tx("14:15", 0.05, 0.12, (14, 34, 68))
    else:
        draw.rectangle(box, fill=(200, 216, 228))

# ---------------------------------------------------------------- also / map / audit / footer
def draw_also_map(d, img):
    MX = 16
    y0 = 710
    # ALSO header
    d.text((MX, y0), "ALSO ON WEDNESDAY — 21 MORE STORIES",
           font=font(12, bold=True, serif=False), fill=NAVY)
    d.line([(MX, y0 + 18), (MX + 630, y0 + 18)], fill=NAVY, width=2)
    # two columns of ALSO rows
    col_w = 312
    row_h = 13.6
    ry = y0 + 24
    for ci in range(2):
        items = ALSO[ci * 11:(ci + 1) * 11]
        cx = MX + ci * (col_w + 8)
        for ri, (num, text, src, region, kind) in enumerate(items):
            yy = ry + ri * row_h
            icon(d, kind, (cx, int(yy), cx + 12, int(yy) + 12))
            n = chip(d, cx + 15, int(yy), str(num), REGION_COLORS[region],
                     f=font(8, bold=True, serif=False), h=12, pad=3)
            tx = cx + 15 + n + 4
            srctag = f"({src})"
            avail = cx + col_w - tx - d.textlength(srctag, font=font(8, serif=True)) - 4
            line = trunc(d, text, font(9, serif=False), avail)
            d.text((tx, yy), line, font=font(9, serif=False), fill=INK)
            d.text((cx + col_w - d.textlength(srctag, font=font(8, serif=True)), yy + 1),
                   srctag, font=font(8, serif=True), fill=GREY)

    # map panel
    px0, py0, px1, py1 = 668, 710, W - MX, 880
    d.rectangle([px0, py0, px1, py1], fill=LIGHTMAP, outline=(180, 190, 200))
    d.text((px0 + 8, py0 + 5), "WHERE IT HAPPENED — pins carry the story number",
           font=font(10, bold=True, serif=False), fill=NAVY)
    mx0, my0, mx1, my1 = px0 + 6, py0 + 24, px1 - 6, py1 - 34
    dots = json.load(open(MAP_DOTS))["dots"]
    for lon, lat in dots:
        dx = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        dy = my0 + (83 - lat) / (83 + 56) * (my1 - my0)
        d.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(120, 140, 165))
    for num, (lon, lat, region) in sorted(PINS.items()):
        dx = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        dy = my0 + (83 - lat) / (83 + 56) * (my1 - my0)
        r = 8
        d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=REGION_COLORS[region],
                  outline=(255, 255, 255), width=1)
        t = str(num)
        tw = d.textlength(t, font=font(8, bold=True, serif=False))
        d.text((dx - tw / 2, dy - 6), t, font=font(8, bold=True, serif=False), fill=(255, 255, 255))
    # legend
    lx, ly = px0 + 8, py1 - 30
    for name, count in REGION_TABS:
        d.rectangle([lx, ly, lx + 8, ly + 8], fill=REGION_COLORS[name])
        label = f"{name} {count}"
        d.text((lx + 11, ly - 1), label, font=font(8, bold=True, serif=False), fill=INK)
        lx += 11 + d.textlength(label, font=font(8, bold=True, serif=False)) + 8
        if lx > px1 - 90:
            lx = px0 + 8
            ly += 12


def draw_audit_footer(d):
    MX = 16
    # audit box
    y = 888
    d.rectangle([MX, y, W - MX, y + 56], fill=(238, 232, 216), outline=(200, 190, 170))
    d.rectangle([MX, y, MX + 5, y + 56], fill=RED)
    chip(d, MX + 12, y + 6, "DATES AUDITED", RED, f=font(9, bold=True, serif=False), h=15)
    audit = ("Covers Wed 25 Nov 2026 (UTC): what happened, or was first reported, on 25 Nov "
             "in any time zone. Kept out as earlier days: Nvidia +31% — Mon 23 Nov  ·  "
             "EU 22nd sanctions package — Mon 23 Nov  ·  US consumer confidence 103.3 — Tue 24 Nov  ·  "
             "COP31 collapse — Sun 22 Nov  ·  Simalungun train crash — Fri 20 Nov.")
    lines = wrap(audit, font(10, serif=False), W - 2 * MX - 24, d)[:2]
    draw_lines(d, MX + 12, y + 25, lines, font(10, serif=False), INK, 13)
    # how-sure footer
    fy = 950
    sure = ("HOW SURE — ON RECORD: official result or statement  ·  REPORTED: carried by the day's wires  ·  "
            "CLAIM: one side's account, labelled  ·  ONGOING: still unfolding  ·  SCHEDULED: confirmed for today, not yet happened.")
    d.text((MX, fy), sure, font=font(9, serif=False), fill=GREY)
    d.text((MX, fy + 12), "Scenes are drawn illustrations, not photographs. Full source list in SOURCES.md.",
           font=font(9, serif=True), fill=GREY)
    # closing bar
    d.rectangle([0, 974, W, H], fill=NAVY)
    close = "THE WORLD IN ONE DAY  —  WEDNESDAY 25 NOVEMBER 2026  ·  ONE PAGE"
    d.text(((W - d.textlength(close, font=font(11, bold=True, serif=False))) / 2, 986), close,
           font=font(11, bold=True, serif=False), fill=(247, 243, 232))


def main():
    img, d = build()
    draw_also_map(d, img)
    draw_audit_footer(d)
    img.save(OUT, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
