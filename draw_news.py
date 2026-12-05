#!/usr/bin/env python3
"""Draw the front page for THE WORLD — Saturday 5 December 2026.

Flat vector illustration, PIL only, no network, no randomness.
Deterministic: same input -> byte-identical PNG.

Layout budget (1024x1024):
  masthead 0-182 | hero 200-478 | row2 496-716 | row3 738-1000
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
DARKBLUE = (28, 52, 92)
GREY = (90, 86, 76)
RULE = (26, 26, 26)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    """Wrap text to fit max_w pixels; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def kicker(d, x, y, text, color=RED):
    f = font(SANS_B, 20)
    d.text((x, y), text.upper(), font=f, fill=color)
    return y + 28


def headline(d, x, y, text, f, max_w, leading, fill=INK):
    lines = wrap(d, text, f, max_w)
    return draw_lines(d, lines, x, y, f, fill, leading)


def deck(d, x, y, text, f, max_w, leading, fill=(58, 56, 50)):
    lines = wrap(d, text, f, max_w)
    return draw_lines(d, lines, x, y, f, fill, leading)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- outer border ----
d.rectangle([10, 10, W - 11, H - 11], outline=RULE, width=2)

# ---- masthead ----
mast = font(SERIF_B, 96)
d.text((W // 2, 24), "THE WORLD", font=mast, fill=INK, anchor="ma")
d.line([28, 128, W - 28, 128], fill=RULE, width=2)
date_f = font(SANS_B, 27)
d.text((W // 2, 140), "SATURDAY  5  DECEMBER  2026", font=date_f, fill=INK, anchor="ma")
d.line([28, 182, W - 28, 182], fill=RULE, width=5)

# ================= HERO: BITCOIN =================
hx, hy, hw = 30, 200, 964
d.rectangle([hx, hy, hx + hw, 478], outline=RULE, width=2)
y = kicker(d, hx + 22, hy + 16, "Markets  •  Crypto")
y = headline(d, hx + 22, y, "BITCOIN BELOW $50,000", font(SERIF_B, 58), 560, 64)
y = deck(d, hx + 22, y + 6,
         "Quantum scare sends the coin to a two-year low. Fear hits a record; "
         "no hack has been shown.",
         font(SANS, 25), 560, 32)
# falling chart (right)
cx0, cy0, cx1, cy1 = hx + 620, hy + 30, hx + hw - 24, 478 - 26
d.rectangle([cx0, cy0, cx1, cy1], fill=(255, 255, 255), outline=RULE, width=1)
for gy in range(cy0 + 30, cy1 - 10, 34):
    d.line([cx0 + 8, gy, cx1 - 8, gy], fill=(220, 216, 204), width=1)
# gold coin, top-right of chart (clear of the $126k label)
d.ellipse([cx1 - 92, cy0 + 16, cx1 - 36, cy0 + 72], fill=GOLD,
          outline=(150, 118, 20), width=2)
d.text((cx1 - 64, cy0 + 44), "B", font=font(SANS_B, 34), fill=(255, 255, 255), anchor="mm")
# falling line: $126k -> $49k
pts = []
n = 9
for i in range(n):
    px = cx0 + 20 + i * (cx1 - cx0 - 44) / (n - 1)
    frac = [0.06, 0.12, 0.10, 0.22, 0.30, 0.44, 0.55, 0.72, 0.90][i]
    py = cy0 + 100 + frac * (cy1 - cy0 - 130)
    pts.append((px, py))
d.line(pts, fill=RED, width=5, joint="curve")
for (px, py) in pts:
    d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
d.text((cx0 + 16, cy0 + 8), "$126k", font=font(SANS_B, 18), fill=GREY)
d.text((cx1 - 60, cy1 - 24), "$49k", font=font(SANS_B, 20), fill=RED)
d.text((cx0, cy1 + 4), "Down over 60% from its peak", font=font(SANS, 18), fill=GREY)

# ================= ROW 2: SAROV + F-16 (512-716) =================
d.line([28, 496, W - 28, 496], fill=RULE, width=2)
# ---- Sarov (left) ----
sx, sw = 30, 466
y = kicker(d, sx, 512, "Russia  •  Sarov")
# compact illustration: building + flame + badge (544-604)
d.rectangle([sx, 578, sx + 120, 604], fill=(52, 52, 52))
d.rectangle([sx + 130, 590, sx + 200, 604], fill=(90, 86, 76))
d.polygon([(sx + 34, 578), (sx + 52, 544), (sx + 66, 564),
           (sx + 82, 538), (sx + 96, 578)], fill=(224, 84, 24))
d.rectangle([sx + 214, 552, sx + 300, 574], fill=RED)
d.text((sx + 257, 563), "5 DEAD", font=font(SANS_B, 17), fill=(255, 255, 255), anchor="mm")
y = headline(d, sx, 612, "5 KILLED AT SAROV", font(SERIF_B, 36), sw, 42)
y = deck(d, sx, 658,
         "Fire at Russia's secret nuclear arms centre; no radiation hazard.",
         font(SANS, 21), sw, 27)
# ---- F-16 (right) ----
fx, fw = 528, 466
d.line([510, 512, 510, 716], fill=RULE, width=1)
y = kicker(d, fx, 512, "Gulf  •  Strait of Hormuz")
# compact illustration: sea + jet profile + drone boat (544-604)
d.rectangle([fx, 582, fx + 300, 604], fill=(196, 222, 235))
# jet: tapered fuselage, swept wing, tail fin
d.polygon([(fx + 18, 560), (fx + 268, 548), (fx + 274, 556),
           (fx + 268, 564), (fx + 18, 570)], fill=DARKBLUE)
d.polygon([(fx + 112, 566), (fx + 72, 594), (fx + 162, 566)], fill=DARKBLUE)
d.polygon([(fx + 22, 560), (fx + 32, 536), (fx + 48, 560)], fill=DARKBLUE)
# drone boat
d.rectangle([fx + 316, 586, fx + 380, 604], fill=(120, 90, 40))
d.line([fx + 348, 586, fx + 348, 566], fill=(120, 90, 40), width=4)
d.text((fx + 348, 556), "DRONE BOAT", font=font(SANS_B, 13), fill=(120, 90, 40), anchor="mm")
y = headline(d, fx, 612, "F-16 DOWN IN HORMUZ", font(SERIF_B, 32), fw, 38)
y = deck(d, fx, 658,
         "Pilot rescued by drone boat. Pentagon suspects an Iranian missile.",
         font(SANS, 21), fw, 27)

# ================= ROW 3: GONZALEZ + FORT HOOD + BEIRUT (738-1000) =================
d.line([28, 722, W - 28, 722], fill=RULE, width=2)
# ---- Gonzalez ----
gx, gw = 30, 300
y = kicker(d, gx, 738, "Venezuela")
d.rectangle([gx, 772, gx + 130, 788], fill=(252, 209, 22))
d.rectangle([gx, 788, gx + 130, 804], fill=(0, 56, 147))
d.rectangle([gx, 804, gx + 130, 820], fill=(207, 20, 43))
for i, dx in enumerate([0, 22, 44, 66, 88, 110]):
    d.ellipse([gx + dx, 830, gx + dx + 12, 842], fill=DARKBLUE)
y = headline(d, gx, 846, "GONZÁLEZ COMES HOME", font(SERIF_B, 30), gw, 36)
y = deck(d, gx, 922,
         "Election winner returns after 27 months in exile, greeted by Machado.",
         font(SANS, 19), gw, 25)
# ---- Fort Hood ----
mx, mw = 356, 300
d.line([340, 738, 340, 1006], fill=RULE, width=1)
y = kicker(d, mx, 738, "United States")
d.rectangle([mx, 772, mx + 130, 780], fill=(90, 86, 76))
for i in range(4):
    d.rectangle([mx + 8 + i * 32, 780, mx + 24 + i * 32, 824], fill=(120, 114, 100))
d.rectangle([mx, 824, mx + 130, 832], fill=(90, 86, 76))
d.rectangle([mx + 150, 776, mx + 260, 800], fill=RED)
d.text((mx + 205, 788), "1 PM TODAY", font=font(SANS_B, 16), fill=(255, 255, 255), anchor="mm")
y = headline(d, mx, 846, "FORT HOOD EXECUTION", font(SERIF_B, 30), mw, 36)
y = deck(d, mx, 922,
         "Supreme Court clears the way. First military execution since 1961.",
         font(SANS, 19), mw, 25)
# ---- Beirut ----
bx, bw = 682, 312
d.line([666, 738, 666, 1006], fill=RULE, width=1)
y = kicker(d, bx, 738, "Lebanon")
d.rectangle([bx, 812, bx + 36, 838], fill=(70, 66, 58))
d.rectangle([bx + 44, 798, bx + 84, 838], fill=(90, 86, 76))
d.rectangle([bx + 92, 820, bx + 128, 838], fill=(70, 66, 58))
d.polygon([(bx + 170, 778), (bx + 180, 798), (bx + 202, 798),
           (bx + 186, 812), (bx + 192, 832), (bx + 170, 820),
           (bx + 148, 832), (bx + 154, 812), (bx + 138, 798),
           (bx + 160, 798)], fill=(224, 84, 24))
y = headline(d, bx, 846, "BEIRUT ON EDGE", font(SERIF_B, 30), bw, 36)
y = deck(d, bx, 922,
         "Grenade wounds 3 soldiers as Hezbollah calls a 'Friday of Rage'.",
         font(SANS, 19), bw, 25)

# ---- footer ----
d.line([28, 1006, W - 28, 1006], fill=RULE, width=1)

img.save("entry.png", "PNG", optimize=True)
print("saved entry.png", img.size)
