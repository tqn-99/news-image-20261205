#!/usr/bin/env python3
"""Draw THE WORLD — Saturday 5 December 2026 (news-image v3 rebuild).

v3 edits on the v2 script: 38 stories (13 scenes + 25 briefs, up from 33),
winner-template layout + innovations: (1) Bitcoin data-viz chart inside the
dominant hero, (2) UTC timeline strip "THE DAY IN TIME", (3) footer
"VOICES & WHAT TO WATCH TOMORROW" with a sourced quote of the day,
(4) colour-coded region dots on every brief. Plus colour-coded region
kickers + black masthead bar as a distinct visual identity.
Deterministic: no random, no network, no timestamps inside the image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FD = "/usr/share/fonts/truetype/dejavu"

INK = (17, 17, 17)
PAPER = (255, 255, 255)
GRAY = (242, 242, 242)
LGRAY = (230, 230, 230)
MGRAY = (120, 120, 120)
DGRAY = (70, 70, 70)
RED = (193, 39, 45)
BLUE = (31, 78, 121)
TEAL = (14, 124, 123)
AMBER = (217, 142, 0)
GREEN = (46, 125, 50)
PURPLE = (106, 27, 154)
ORANGE = (230, 81, 0)
SKY = (178, 214, 235)
SEA = (38, 84, 124)


def F(size, bold=False):
    return ImageFont.truetype(
        os.path.join(FD, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
        size)


def wrap(d, text, font, max_w, max_lines=None):
    """Greedy word wrap by pixel width. Returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
            if max_lines and len(lines) >= max_lines:
                break
    if cur and (not max_lines or len(lines) < max_lines):
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


STATUS_STYLE = {
    "CONFIRMED": ((46, 125, 50), (255, 255, 255)),
    "REPORTED": ((217, 142, 0), (17, 17, 17)),
    "CLAIM": ((193, 39, 45), (255, 255, 255)),
    "OFFICIAL": ((31, 78, 121), (255, 255, 255)),
}


def status_tag(d, x, y, status):
    bg, fg = STATUS_STYLE[status]
    f = F(8, True)
    tw = d.textlength(status, font=f)
    d.rounded_rectangle([x, y, x + tw + 10, y + 13], radius=3, fill=bg)
    d.text((x + 5, y + 2), status, font=f, fill=fg)
    return tw + 10


def source_line(d, x, y, source, status, max_w):
    f = F(8)
    d.text((x, y), source, font=f, fill=MGRAY)
    sw = d.textlength(source, font=f)
    status_tag(d, x + sw + 6, y - 1, status)


# ---------------------------------------------------------------- data
REGION_COLOR = {
    "MARKETS": INK, "MIDDLE EAST": RED, "ASIA-PACIFIC": TEAL, "RUSSIA": PURPLE,
    "LATIN AMERICA": GREEN, "USA": BLUE, "ASIA": TEAL, "EUROPE": PURPLE,
    "AFRICA": AMBER, "SPORT": ORANGE,
}

SCENES = [
    dict(n=1, kicker="MARKETS", headline="BITCOIN CRASHES TO $41,700",
         deck="Quantum scare wipes $3.79B in a day; Fear & Greed 3/100, lowest on record. Down 67% from its $126,080 peak.",
         source="CoinDesk • CryptoTimes", status="CONFIRMED", illus="chart"),
    dict(n=2, kicker="MIDDLE EAST", headline="F-16 DOWN IN HORMUZ",
         deck="Pilot rescued by drone boat; Pentagon suspects Iranian missile — cause unconfirmed.",
         source="WSJ • CBS", status="REPORTED", illus="f16"),
    dict(n=3, kicker="ASIA-PACIFIC", headline="PAPUA RIOTS KILL 64",
         deck="Two days of unrest, thousands flee; death toll still rising.",
         source="Police via Globe TV", status="REPORTED", illus="papua"),
    dict(n=4, kicker="RUSSIA", headline="5 KILLED AT SAROV",
         deck="Blast and fire at secret nuclear arms centre; no radiation danger.",
         source="AP • Reuters", status="CONFIRMED", illus="sarov"),
    dict(n=5, kicker="LATIN AMERICA", headline="GONZÁLEZ COMES HOME",
         deck="Election winner returns after 27 months in exile; Coromoto pilgrimage today.",
         source="AP • NPR", status="CONFIRMED", illus="gonzalez"),
    dict(n=6, kicker="USA", headline="FORT HOOD EXECUTION",
         deck="Firing squad set for 1pm today; first US military execution since 1961.",
         source="AP", status="CONFIRMED", illus="forthood"),
    dict(n=7, kicker="MIDDLE EAST", headline="BEIRUT ON EDGE",
         deck="Grenade wounds 3 soldiers as Hezbollah calls 'Friday of Rage'.",
         source="Al Jazeera", status="CONFIRMED", illus="beirut"),
    dict(n=8, kicker="USA", headline="BOLTON JAILED",
         deck="Ex-NSA chief gets 6 months for classified files; Trump: 'sleazebag'.",
         source="Inshorts • AP", status="CONFIRMED", illus="bolton"),
    dict(n=9, kicker="ASIA", headline="BARRICK HOSTAGES",
         deck="Militants seize mine camp in Balochistan; foreign hostages taken.",
         source="Globe TV • CamVista", status="REPORTED", illus="barrick"),
    dict(n=10, kicker="EUROPE", headline="KYIV STRUCK",
         deck="Russian missiles hit homes; 2 killed, 17 hurt in Dniprovskyi.",
         source="Globe TV", status="REPORTED", illus="kyiv"),
    dict(n=11, kicker="AFRICA", headline="TUNISIA BOAT SINKS",
         deck="23 migrants drown, 4 of them children, off the Tunisian coast.",
         source="Globe TV", status="REPORTED", illus="tunisia"),
    dict(n=12, kicker="EUROPE", headline="LAGARDE TO DAVOS",
         deck="ECB chief to lead World Economic Forum; board votes her chair.",
         source="Politico", status="CONFIRMED", illus="lagarde"),
    dict(n=13, kicker="SPORT", headline="SINDAROV HOLDS",
         deck="Game 9 draw; leads Gukesh 5.5–3.5, two points from the crown.",
         source="Sky Sports", status="CONFIRMED", illus="chess"),
]

NUMBERS = [
    ("$41,700", "BITCOIN LOW"),
    ("$3.79B", "LIQUIDATED 24H"),
    ("64", "KILLED IN PAPUA"),
    ("6 MO", "BOLTON SENTENCE"),
    ("600K+", "RUSSIAN DEAD (MI6)"),
    ("5.5–3.5", "SINDAROV LEADS"),
]

TIMELINE = [
    ("02:06", "Bitcoin $43,671, −17% in a day", "CoinGecko"),
    ("02:11", "Bitcoin breaks $42,000", "CoinDesk"),
    ("03:59", "Tianwen-2 samples asteroid", "CNSA"),
    ("04:01", "Papua toll 64; Bolton jailed", "Globe TV"),
    ("06:29", "Lagarde to WEF; EU curbs exports", "8to5"),
    ("19:00", "Fort Hood firing squad due, 1pm CST", "AP"),
]

BRIEFS = [
    ("China tunnel fire kills 26", "Al Jazeera", "ASIA-PACIFIC"),
    ("King Charles and tech chiefs set AI safety principles", "SimpleLife", "EUROPE"),
    ("US sheds 6,000 jobs in Nov; jobless 4.0%", "BLS", "USA"),
    ("Nasdaq falls 2.4%; Nvidia drops 7.8%", "CryptoTimes", "MARKETS"),
    ("Bitcoin ETFs see $715.6M outflows in a day", "Farside", "MARKETS"),
    ("Utah beats Texas Tech 34–33 for Big 12 title, 13–0", "JKN", "SPORT"),
    ("Pretorius, 20, youngest with centuries in all formats — 124", "myKhel", "SPORT"),
    ("Trump edges O'Sullivan 6–4 in UK snooker QF", "Guardian", "SPORT"),
    ("Pallister completes freestyle hat-trick, 1500m in 15:09.27", "Guardian", "SPORT"),
    ("EU to curb scrap-metal and critical-mineral exports", "Politico", "EUROPE"),
    ("Spain names 62 Moroccan spies in Ceuta", "Euronews", "EUROPE"),
    ("EU, NATO, Ukraine in peace talks with Witkoff, Kushner", "EC", "EUROPE"),
    ("Vance meets Qatar, UAE on Iran; Pezeshkian open to talks", "Inshorts", "MIDDLE EAST"),
    ("Judge lets Trump close Kennedy Center for 2 years", "Inshorts", "USA"),
    ("World's largest wildlife crossing opens in California", "Inshorts", "USA"),
    ("~40 European states move on Russia's shadow oil fleet", "WorldScope", "EUROPE"),
    ("Trump: Putin unlikely at Florida G20", "WorldScope", "USA"),
    ("ICC hears testimony on ex-Philippines president's death squads", "CamVista", "ASIA-PACIFIC"),
    ("Handala hackers hit US jails, send bomb threats via tablets", "Globe TV", "USA"),
    ("Tesla FSD launches in China as Level 2 driver aid", "SimpleLife", "ASIA-PACIFIC"),
    ("Trump names Mike Waltz White House press secretary, from Jan 1", "AP • CONFIRMED", "USA"),
    ("MI6 chief: 600,000+ Russian troops killed; 1.6M casualties in all", "AP • CONFIRMED", "EUROPE"),
    ("Gambians vote for president, dropping marbles into drums", "AP • CONFIRMED", "AFRICA"),
    ("Nvidia delays quarterly filing amid probe of Huang", "AP • REPORTED", "MARKETS"),
    ("Tianwen-2 samples asteroid Kamo'oalewa at 03:59 UTC", "CNSA via SpaceNews • OFFICIAL", "ASIA-PACIFIC"),
]

EXCLUDED = ["Buffett died — 1 Dec", "Mauritania boat — 1 Dec",
            "Estonia seals border — 1 Dec", "Kyiv mall strike — 2 Dec",
            "Epstein files bill — 2 Dec", "Nobel chair ousted — 4 Dec"]

WATCH = [
    '"At any moment things can go out of control" — Iran FM at Doha Forum (AP).',
    "Fort Hood — aftermath of the first US military execution since 1961.",
    "Bitcoin — does $40,000 hold? Traders watch the round number; Fed meets Dec 8–9.",
]


# ------------------------------------------------------- illustrations
# Each takes (d, x, y, w, h) and draws flat vector art inside the box.
# Coordinates are relative fractions of w/h so any box size works.

def ill_f16(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=SEA)
    # parachute
    px, py = x + w * 0.30, y + h * 0.30
    d.pieslice([px - 14, py - 14, px + 14, py + 4], 180, 360, fill=PAPER)
    d.line([px - 13, py, px, py + 16, px + 13, py], fill=INK, width=1)
    d.ellipse([px - 3, py + 15, px + 3, py + 21], fill=INK)
    # jet
    jx, jy = x + w * 0.55, y + h * 0.42
    d.polygon([(jx - 34, jy), (jx + 26, jy - 6), (jx + 38, jy),
               (jx + 26, jy + 6), (jx - 34, jy + 3)], fill=(60, 60, 60))
    d.polygon([(jx - 8, jy - 2), (jx + 2, jy - 20), (jx + 10, jy - 2)],
              fill=(60, 60, 60))
    d.polygon([(jx - 8, jy + 2), (jx + 2, jy + 18), (jx + 10, jy + 2)],
              fill=(60, 60, 60))
    d.polygon([(jx - 34, jy - 2), (jx - 24, jy - 14), (jx - 18, jy - 2)],
              fill=(60, 60, 60))
    # drone boat
    bx, by = x + w * 0.68, y + h * 0.80
    d.rectangle([bx, by, bx + 34, by + 7], fill=(40, 40, 40))
    d.line([bx + 17, by, bx + 17, by - 12], fill=INK, width=2)
    d.ellipse([bx + 14, by - 15, bx + 20, by - 9], fill=RED)


def ill_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 235, 214))
    # island
    d.polygon([(x + w * 0.12, y + h * 0.55), (x + w * 0.30, y + h * 0.28),
               (x + w * 0.62, y + h * 0.30), (x + w * 0.88, y + h * 0.55),
               (x + w * 0.70, y + h * 0.78), (x + w * 0.35, y + h * 0.80)],
              fill=(76, 140, 74))
    # flames
    for fx, fh in [(0.30, 26), (0.55, 32), (0.75, 22)]:
        cx, cy = x + w * fx, y + h * 0.55
        d.polygon([(cx - 8, cy), (cx, cy - fh), (cx + 8, cy)], fill=(230, 81, 0))
        d.polygon([(cx - 4, cy), (cx, cy - fh * 0.55), (cx + 4, cy)],
                  fill=(255, 200, 40))
    # crowd dots
    for i in range(7):
        cx = x + w * (0.15 + i * 0.11)
        d.ellipse([cx, y + h * 0.88, cx + 6, y + h * 0.88 + 6], fill=INK)


def ill_sarov(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 232, 232))
    d.rectangle([x + w * 0.18, y + h * 0.42, x + w * 0.82, y + h * 0.88],
                fill=(120, 120, 120))
    d.polygon([(x + w * 0.12, y + h * 0.42), (x + w * 0.50, y + h * 0.24),
               (x + w * 0.88, y + h * 0.42)], fill=(90, 90, 90))
    for i in range(3):
        wx = x + w * (0.26 + i * 0.22)
        d.rectangle([wx, y + h * 0.52, wx + 12, y + h * 0.66],
                    fill=(255, 220, 90))
    # flame on roof
    cx, cy = x + w * 0.50, y + h * 0.26
    d.polygon([(cx - 10, cy), (cx, cy - 22), (cx + 10, cy)], fill=(230, 81, 0))
    # radiation trefoil
    tx, ty = x + w * 0.82, y + h * 0.20
    d.ellipse([tx - 11, ty - 11, tx + 11, ty + 11], fill=(255, 220, 0))
    d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=INK)
    for a in (90, 210, 330):
        import math
        ax = tx + 8 * math.cos(math.radians(a))
        ay = ty + 8 * math.sin(math.radians(a))
        d.ellipse([ax - 3, ay - 3, ax + 3, ay + 3], fill=INK)


def ill_gonzalez(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # flag: yellow / blue / red
    fx, fy, fw, fh = x + w * 0.58, y + h * 0.14, w * 0.34, h * 0.30
    d.rectangle([fx, fy, fx + fw, fy + fh / 3], fill=(255, 210, 0))
    d.rectangle([fx, fy + fh / 3, fx + fw, fy + 2 * fh / 3], fill=(0, 60, 160))
    d.rectangle([fx, fy + 2 * fh / 3, fx + fw, fy + fh], fill=(200, 20, 30))
    # plane
    px, py = x + w * 0.32, y + h * 0.30
    d.ellipse([px - 30, py - 7, px + 30, py + 7], fill=PAPER)
    d.polygon([(px - 6, py), (px + 8, py - 16), (px + 16, py)], fill=PAPER)
    d.polygon([(px - 22, py + 2), (px - 30, py + 12), (px - 14, py + 4)],
              fill=PAPER)
    # runway + crowd
    d.rectangle([x, y + h * 0.78, x + w, y + h * 0.86], fill=(90, 90, 90))
    for i in range(6):
        cx = x + w * (0.12 + i * 0.13)
        d.ellipse([cx, y + h * 0.68, cx + 6, y + h * 0.68 + 6], fill=INK)


def ill_forthood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    # courthouse
    d.polygon([(x + w * 0.18, y + h * 0.34), (x + w * 0.50, y + h * 0.16),
               (x + w * 0.82, y + h * 0.34)], fill=BLUE)
    for i in range(3):
        cx = x + w * (0.28 + i * 0.22)
        d.rectangle([cx - 6, y + h * 0.36, cx + 6, y + h * 0.78], fill=PAPER)
    d.rectangle([x + w * 0.16, y + h * 0.78, x + w * 0.84, y + h * 0.86],
                fill=BLUE)
    # scales
    sx, sy = x + w * 0.82, y + h * 0.30
    d.line([sx, sy - 14, sx, sy + 12], fill=INK, width=2)
    d.line([sx - 12, sy - 12, sx + 12, sy - 12], fill=INK, width=2)
    d.polygon([(sx - 16, sy - 2), (sx - 8, sy - 2), (sx - 12, sy + 6)],
              fill=AMBER)
    d.polygon([(sx + 8, sy - 2), (sx + 16, sy - 2), (sx + 12, sy + 6)],
              fill=AMBER)


def ill_beirut(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 224, 200))
    # skyline
    for i, (bx, bw, bh) in enumerate([(0.06, 0.16, 0.52), (0.26, 0.14, 0.68),
                                      (0.44, 0.18, 0.44), (0.66, 0.14, 0.60),
                                      (0.84, 0.12, 0.40)]):
        d.rectangle([x + w * bx, y + h * (0.88 - bh), x + w * (bx + bw),
                     y + h * 0.88], fill=(110, 110, 110))
    # explosion burst
    cx, cy = x + w * 0.52, y + h * 0.30
    import math
    pts = []
    for i in range(12):
        a = math.radians(i * 30)
        r = 20 if i % 2 == 0 else 9
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(255, 160, 0))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
    # cedar
    gx, gy = x + w * 0.88, y + h * 0.30
    d.polygon([(gx, gy - 12), (gx + 8, gy + 2), (gx - 8, gy + 2)], fill=GREEN)


def ill_bolton(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 235, 235))
    # document
    dx, dy = x + w * 0.14, y + h * 0.18
    d.rectangle([dx, dy, dx + w * 0.52, dy + h * 0.62], fill=PAPER,
                outline=INK, width=1)
    for i in range(4):
        ly = dy + 10 + i * 10
        d.line([dx + 8, ly, dx + w * 0.52 - 8, ly], fill=MGRAY, width=2)
    d.rectangle([dx + 8, dy + h * 0.42, dx + w * 0.40, dy + h * 0.42 + 14],
                fill=RED)
    d.text((dx + 11, dy + h * 0.42 + 2), "CLASSIFIED", font=F(7, True),
           fill=PAPER)
    # bars
    for i in range(3):
        bx = x + w * (0.74 + i * 0.09)
        d.rectangle([bx, y + h * 0.10, bx + 5, y + h * 0.90], fill=INK)


def ill_barrick(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    d.polygon([(x, y + h * 0.85), (x + w * 0.30, y + h * 0.25),
               (x + w * 0.55, y + h * 0.85)], fill=(150, 110, 70))
    d.polygon([(x + w * 0.40, y + h * 0.85), (x + w * 0.72, y + h * 0.35),
               (x + w, y + h * 0.85)], fill=(120, 85, 55))
    d.polygon([(x + w * 0.30, y + h * 0.25), (x + w * 0.26, y + h * 0.30),
               (x + w * 0.34, y + h * 0.30)], fill=PAPER)
    # mine entrance
    mx, my = x + w * 0.44, y + h * 0.72
    d.pieslice([mx - 14, my - 14, mx + 14, my + 14], 180, 360, fill=INK)
    d.rectangle([mx - 14, my, mx + 14, my + 8], fill=INK)
    # helmet
    hx, hy = x + w * 0.80, y + h * 0.72
    d.pieslice([hx - 12, hy - 12, hx + 12, hy + 4], 180, 360, fill=(255, 210, 0))
    d.rectangle([hx - 14, hy + 2, hx + 14, hy + 6], fill=(255, 210, 0))


def ill_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 232, 240))
    d.rectangle([x + w * 0.14, y + h * 0.34, x + w * 0.60, y + h * 0.88],
                fill=(140, 140, 140))
    for r in range(3):
        for c in range(3):
            wx = x + w * (0.20 + c * 0.13)
            wy = y + h * (0.42 + r * 0.15)
            d.rectangle([wx, wy, wx + 9, wy + 11], fill=(255, 220, 90))
    # missile streak
    d.line([x + w * 0.78, y + h * 0.12, x + w * 0.58, y + h * 0.42],
           fill=(255, 120, 0), width=4)
    d.ellipse([x + w * 0.74, y + h * 0.08, x + w * 0.82, y + h * 0.16],
              fill=RED)
    # smoke
    for sx, sy, sr in [(0.66, 0.44, 10), (0.72, 0.52, 13), (0.62, 0.58, 9)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                   y + h * sy + sr], fill=(180, 180, 180))
    # fire at base
    fx, fy = x + w * 0.52, y + h * 0.88
    d.polygon([(fx - 12, fy), (fx, fy - 20), (fx + 12, fy)], fill=(230, 81, 0))


def ill_tunisia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=SKY)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    # boat
    bx, by = x + w * 0.30, y + h * 0.58
    d.polygon([(bx, by), (bx + 44, by), (bx + 36, by + 12), (bx + 8, by + 12)],
              fill=(120, 70, 30))
    d.line([bx + 22, by, bx + 22, by - 24], fill=INK, width=2)
    d.polygon([(bx + 22, by - 24), (bx + 22, by - 4), (bx + 40, by - 4)],
              fill=PAPER)
    # waves
    for i in range(3):
        wx = x + w * (0.10 + i * 0.28)
        d.arc([wx, y + h * 0.78, wx + 22, y + h * 0.78 + 12], 180, 360,
              fill=PAPER, width=2)
    # lifebuoy
    lx, ly = x + w * 0.80, y + h * 0.30
    d.ellipse([lx - 11, ly - 11, lx + 11, ly + 11], outline=(255, 120, 0),
              width=6)


def ill_lagarde(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    # ECB tower
    tx = x + w * 0.20
    d.rectangle([tx, y + h * 0.18, tx + w * 0.30, y + h * 0.88], fill=BLUE)
    for r in range(5):
        wy = y + h * (0.24 + r * 0.12)
        d.line([tx + 5, wy, tx + w * 0.30 - 5, wy], fill=PAPER, width=2)
    # euro sign
    d.text((x + w * 0.56, y + h * 0.18), "€", font=F(30, True), fill=BLUE)
    # arrow to mountains (Davos)
    d.line([x + w * 0.58, y + h * 0.62, x + w * 0.86, y + h * 0.44],
           fill=RED, width=3)
    d.polygon([(x + w * 0.86, y + h * 0.44), (x + w * 0.78, y + h * 0.42),
               (x + w * 0.84, y + h * 0.54)], fill=RED)
    d.polygon([(x + w * 0.72, y + h * 0.88), (x + w * 0.82, y + h * 0.60),
               (x + w * 0.92, y + h * 0.88)], fill=PAPER)


def ill_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    bs = min(w, h) * 0.72
    bx, by = x + (w - bs) / 2, y + (h - bs) / 2
    sq = bs / 4
    for r in range(4):
        for c in range(4):
            fill = INK if (r + c) % 2 == 0 else PAPER
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq,
                         by + (r + 1) * sq], fill=fill)
    # king (white) and pawn (dark)
    kx, ky = bx + sq * 1.0, by + sq * 0.5
    d.ellipse([kx - 7, ky - 7, kx + 7, ky + 7], fill=PAPER, outline=INK)
    d.text((kx - 3, ky - 9), "+", font=F(10, True), fill=INK)
    px, py = bx + sq * 3.0, by + sq * 2.6
    d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=INK)


ILLUS = {"f16": ill_f16, "papua": ill_papua, "sarov": ill_sarov,
         "gonzalez": ill_gonzalez, "forthood": ill_forthood,
         "beirut": ill_beirut, "bolton": ill_bolton, "barrick": ill_barrick,
         "kyiv": ill_kyiv, "tunisia": ill_tunisia, "lagarde": ill_lagarde,
         "chess": ill_chess}


# ------------------------------------------------------- bitcoin chart
def draw_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=LGRAY, width=1)
    d.text((x + 8, y + 5), "BITCOIN PRICE, USD — FROM $126,080 PEAK",
           font=F(9, True), fill=DGRAY)
    # plot area
    px, py, pw, ph = x + 34, y + 22, w - 44, h - 42
    lo, hi = 35000, 140000
    pts = [("6 OCT", 126080), ("1 DEC", 59400), ("4 DEC", 54000),
           ("5 DEC", 41700), ("NOW", 44600)]
    # gridlines
    for v in (40000, 60000, 80000, 100000, 120000):
        gy = py + ph - (v - lo) / (hi - lo) * ph
        d.line([px, gy, px + pw, gy], fill=(235, 235, 235), width=1)
        d.text((x + 4, gy - 5), "$%dk" % (v // 1000), font=F(7), fill=MGRAY)
    # line
    xy = []
    for i, (lab, v) in enumerate(pts):
        cx = px + pw * i / (len(pts) - 1)
        cy = py + ph - (v - lo) / (hi - lo) * ph
        xy.append((cx, cy))
    d.line(xy, fill=RED, width=3, joint="curve")
    for (cx, cy), (lab, v) in zip(xy, pts):
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                  outline=PAPER, width=1)
        d.text((cx - 16, cy - 16), "$%dk" % round(v / 1000), font=F(8, True),
               fill=INK)
        d.text((cx - 12, py + ph + 4), lab, font=F(7, True), fill=DGRAY)
    # $50k dashed line
    gy50 = py + ph - (50000 - lo) / (hi - lo) * ph
    for gx in range(int(px), int(px + pw), 8):
        d.line([gx, gy50, gx + 4, gy50], fill=AMBER, width=1)
    d.text((px + 4, gy50 - 12), "$50k broken", font=F(7, True),
           fill=(150, 90, 0))


# ------------------------------------------------------- world map
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(234, 242, 248))
    # continents as rough polygons in a 1000x80 space, scaled to w/h
    sx, sy = w / 1000.0, h / 80.0

    def poly(points, fill):
        d.polygon([(x + px * sx, y + py * sy) for px, py in points], fill=fill)

    land = (170, 200, 170)
    poly([(60, 14), (150, 6), (230, 10), (250, 24), (210, 36), (180, 48),
          (120, 46), (80, 34), (55, 22)], land)                    # N America
    poly([(225, 42), (265, 42), (285, 58), (265, 76), (240, 74),
          (225, 58)], land)                                        # S America
    poly([(470, 8), (520, 5), (545, 14), (530, 26), (495, 28),
          (475, 18)], land)                                        # Europe
    poly([(475, 32), (540, 30), (565, 44), (545, 64), (510, 66),
          (485, 48)], land)                                        # Africa
    poly([(550, 6), (700, 3), (850, 10), (880, 24), (820, 40), (700, 44),
          (600, 36), (560, 20)], land)                             # Asia
    poly([(820, 52), (880, 50), (895, 62), (860, 68), (825, 64)], land)
    # pins: (num, map-x, map-y)
    pins = [(1, 205, 22), (2, 632, 42), (3, 858, 56), (4, 592, 12),
            (5, 252, 56), (6, 165, 36), (7, 606, 34), (8, 228, 30),
            (9, 688, 40), (10, 550, 14), (11, 505, 52), (12, 505, 18),
            (13, 482, 26)]
    for n, mx, my in pins:
        cx, cy = x + mx * sx, y + my * sy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=PAPER, width=1)
        t = str(n)
        tw = d.textlength(t, font=F(8, True))
        d.text((cx - tw / 2, cy - 6), t, font=F(8, True), fill=PAPER)


# ------------------------------------------------------- layout
def kicker_line(d, x, y, n, kicker, color):
    f = F(9, True)
    d.text((x, y), "%d  " % n, font=f, fill=RED)
    nw = d.textlength("%d  " % n, font=f)
    d.rectangle([x + nw, y + 1, x + nw + 8, y + 9], fill=color)
    d.text((x + nw + 12, y), kicker, font=f, fill=color)


def small_scene(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=LGRAY, width=1)
    ILLUS[s["illus"]](d, x + 1, y + 1, w - 2, 56)
    ty = y + 60
    kicker_line(d, x + 6, ty, s["n"], s["kicker"], REGION_COLOR[s["kicker"]])
    hl = wrap(d, s["headline"], F(12, True), w - 12, 2)
    ty = draw_lines(d, x + 6, ty + 13, hl, F(12, True), INK, 14)
    dk = wrap(d, s["deck"], F(10), w - 12, 2)
    ty = draw_lines(d, x + 6, ty + 2, dk, F(10), DGRAY, 12)
    source_line(d, x + 6, y + h - 13, s["source"], s["status"], w - 12)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # ---- masthead: black bar + ticker (distinct identity)
    d.rectangle([0, 0, W, 54], fill=INK)
    d.text((12, 8), "THE WORLD", font=F(38, True), fill=PAPER)
    dt = "SATURDAY 5 DECEMBER 2026"
    d.text((W - 12 - d.textlength(dt, font=F(15, True)), 20), dt,
           font=F(15, True), fill=PAPER)
    d.rectangle([0, 54, W, 74], fill=GRAY)
    tick = ("38 SOURCED STORIES  •  13 DRAWN SCENES  •  6 CONTINENTS  •  "
            "BITCOIN CRASHES  •  F-16 DOWN  •  PAPUA RIOTS  •  TIANWEN-2 SAMPLES ASTEROID")
    d.text((12, 60), tick, font=F(11, True), fill=DGRAY)
    d.line([0, 74, W, 74], fill=INK, width=1)
    y = 75

    # ---- IN NUMBERS strip
    d.text((12, y + 4), "IN NUMBERS", font=F(11, True), fill=RED)
    bw = (W - 24 - 110) / 6
    for i, (val, lab) in enumerate(NUMBERS):
        bx = 12 + 110 + i * bw
        d.rectangle([bx, y + 2, bx + bw - 6, y + 42], fill=GRAY)
        vw = d.textlength(val, font=F(19, True))
        d.text((bx + (bw - 6 - vw) / 2, y + 5), val, font=F(19, True),
               fill=INK)
        lw = d.textlength(lab, font=F(8, True))
        d.text((bx + (bw - 6 - lw) / 2, y + 28), lab, font=F(8, True),
               fill=DGRAY)
    y += 44
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- dominant hero 1: Bitcoin + data-viz chart
    s = SCENES[0]
    hy = y
    tx = 12
    d.text((tx, hy + 8), "1  MARKETS", font=F(10, True), fill=RED)
    hl = wrap(d, s["headline"], F(27, True), 600, 2)
    ty = draw_lines(d, tx, hy + 26, hl, F(27, True), INK, 31)
    dk = wrap(d, s["deck"], F(12), 600, 3)
    ty = draw_lines(d, tx, ty + 4, dk, F(12), DGRAY, 15)
    source_line(d, tx, hy + 130, s["source"], s["status"], 600)
    draw_chart(d, 648, hy + 6, W - 660, 140)
    y = hy + 152
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- heroes 2-3: half width, illustration left
    hw = (W - 24 - 8) / 2
    for i, s in enumerate(SCENES[1:3]):
        hx = 12 + i * (hw + 8)
        d.rectangle([hx, y + 1, hx + hw, y + 111], fill=PAPER, outline=LGRAY,
                    width=1)
        ILLUS[s["illus"]](d, hx + 1, y + 2, 148, 108)
        tx2 = hx + 158
        kicker_line(d, tx2, y + 8, s["n"], s["kicker"],
                    REGION_COLOR[s["kicker"]])
        hl = wrap(d, s["headline"], F(15, True), hw - 168, 2)
        ty2 = draw_lines(d, tx2, y + 23, hl, F(15, True), INK, 18)
        dk = wrap(d, s["deck"], F(11), hw - 168, 3)
        ty2 = draw_lines(d, tx2, ty2 + 3, dk, F(11), DGRAY, 14)
        source_line(d, tx2, y + 96, s["source"], s["status"], hw - 168)
    y += 112
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- small scenes 4-13: two rows of five
    sw = (W - 24 - 4 * 8) / 5
    sh = 134
    for row in range(2):
        for col in range(5):
            s = SCENES[3 + row * 5 + col]
            sx = 12 + col * (sw + 8)
            small_scene(d, sx, y + 1, sw, sh - 2, s)
        y += sh
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- INNOVATION 2: timeline "THE DAY IN TIME" (UTC), 56px
    d.text((12, y + 3), "THE DAY IN TIME", font=F(11, True), fill=RED)
    d.text((W - 12 - d.textlength("ALL TIMES UTC", font=F(9, True)), y + 5),
           "ALL TIMES UTC", font=F(9, True), fill=MGRAY)
    tl_y = y + 32
    d.line([24, tl_y, W - 24, tl_y], fill=LGRAY, width=2)
    tw = (W - 48) / 6
    for i, (t, txt, src) in enumerate(TIMELINE):
        cx = 24 + tw * i + tw / 2
        d.ellipse([cx - 4, tl_y - 4, cx + 4, tl_y + 4], fill=RED,
                  outline=PAPER, width=1)
        d.text((cx - d.textlength(t, font=F(9, True)) / 2, tl_y - 14), t,
               font=F(9, True), fill=INK)
        lines = wrap(d, txt, F(8), tw - 8, 2)
        ly = tl_y + 7
        for ln in lines:
            d.text((cx - d.textlength(ln, font=F(8)) / 2, ly), ln, font=F(8),
                   fill=DGRAY)
            ly += 10
    y += 56
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- world map with pins, 78px
    d.text((12, y + 3), "THE DAY ON THE MAP — WHERE IT HAPPENED",
           font=F(11, True), fill=BLUE)
    draw_map(d, 12, y + 16, W - 24, 60)
    y += 78
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- briefs: two columns x thirteen, 148px
    d.text((12, y + 4), "ALSO ON SATURDAY 5 DECEMBER",
           font=F(11, True), fill=INK)
    by = y + 18
    cw = (W - 24 - 16) / 2
    for i, (txt, src, region) in enumerate(BRIEFS):
        col, row = divmod(i, 13)
        bx = 12 + col * (cw + 16)
        ry = by + row * 10
        d.rectangle([bx, ry + 1, bx + 7, ry + 8],
                    fill=REGION_COLOR[region])
        d.text((bx + 10, ry), txt, font=F(9), fill=INK)
        tw2 = d.textlength(txt, font=F(9))
        d.text((bx + 10 + tw2 + 4, ry), "— " + src, font=F(8), fill=MGRAY)
    y += 148
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- EXCLUDED strip, 28px
    d.text((12, y + 5), "EXCLUDED · NOT 5 DEC:", font=F(10, True), fill=RED)
    ex = "   ".join(EXCLUDED)
    d.text((12 + d.textlength("EXCLUDED · NOT 5 DEC:  ", font=F(10, True)),
            y + 5), ex, font=F(10), fill=DGRAY)
    y += 28
    d.line([0, y, W, y], fill=INK, width=1)

    # ---- INNOVATION 3: VOICES & WHAT TO WATCH TOMORROW, 48px
    d.text((12, y + 3), "VOICES & WHAT TO WATCH TOMORROW", font=F(11, True),
           fill=GREEN)
    for i, txt in enumerate(WATCH):
        d.text((12, y + 16 + i * 11), "%d. %s" % (i + 1, txt), font=F(10),
               fill=DGRAY)
    y += 48

    # ---- legend + footer, 14px
    d.line([0, y, W, y], fill=INK, width=1)
    leg = ("STATUS:  CONFIRMED = 2+ outlets  •  REPORTED = 1 outlet  •  "
           "CLAIM = unverified  •  All stories occurred or broke on Sat 5 Dec 2026")
    d.text((12, y + 4), leg, font=F(9), fill=MGRAY)
    y += 14

    return img


def main():
    img = build()
    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
