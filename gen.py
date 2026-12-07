#!/usr/bin/env python3
"""Generate entry.png: Sunday 6 December 2026 world news in one image.

1024x1024 JPEG (saved as entry.png), panel format: masthead, hero,
6 story panels, 15-brief strip, Friday-close footer line.
All text is measured with the real fonts; any overflow raises.
Deterministic: fixed layout, no randomness, fixed JPEG quality.
"""
import io
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

NOTO = "/usr/share/fonts/truetype/noto"
F_BOLD = f"{NOTO}/NotoSans-Bold.ttf"
F_CB = f"{NOTO}/NotoSans-CondensedBold.ttf"
F_CEB = f"{NOTO}/NotoSans-CondensedExtraBold.ttf"
F_CR = f"{NOTO}/NotoSans-Condensed.ttf"

# palette
PAPER = (247, 243, 232)
INK = (18, 28, 46)
NAVY = (13, 27, 46)
RED = (192, 43, 32)
TEAL = (10, 110, 104)
AMBER = (217, 140, 20)
SKY = (28, 58, 95)
CARD = (255, 253, 247)
MUTED = (84, 92, 106)
RULE = (196, 188, 168)

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def tw(d, text, f):
    return d.textlength(text, font=f)


def fit(d, text, f, max_w, what):
    w = tw(d, text, f)
    if w > max_w:
        raise SystemExit(f"OVERFLOW {what}: {text!r} width {w:.0f} > {max_w}")
    return w


def wrap(d, text, f, max_w, max_lines, what):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if tw(d, trial, f) <= max_w:
            cur = trial
        else:
            if not cur:
                raise SystemExit(f"OVERFLOW {what}: single word {word!r} too wide")
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise SystemExit(f"OVERFLOW {what}: {len(lines)} lines > {max_lines}: {text!r}")
    return lines


def draw_lines(d, x, y, lines, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


# ---------------- vector scenes (confined to their box) ----------------

def scene_hero(d, box):
    x0, y0, x1, y1 = box
    sea_y = y1 - 52
    d.rectangle(box, fill=(24, 44, 74))
    # sun glow
    d.ellipse([x1 - 120, y0 + 8, x1 - 40, y0 + 88], fill=(240, 178, 84))
    # Faisaliah-like tower: tapered block with pyramid top
    tx0, tx1 = x0 + 120, x0 + 230
    top_y, base_y = y0 + 26, sea_y
    d.polygon([(tx0, base_y), (tx0 + 14, top_y + 34), (tx1 - 14, top_y + 34), (tx1, base_y)], fill=(214, 196, 158))
    d.polygon([(tx0 + 14, top_y + 34), (tx0 + 55, top_y), (tx1 - 55, top_y), (tx1 - 14, top_y + 34)], fill=(232, 216, 178))
    d.ellipse([tx0 + 42, top_y + 40, tx0 + 68, top_y + 66], fill=(90, 70, 40))
    for r in range(5):
        wy = top_y + 78 + r * 22
        d.line([(tx0 + 16, wy), (tx1 - 16, wy)], fill=(150, 128, 84), width=3)
    # neighbouring blocks
    d.rectangle([x0 + 26, base_y - 90, x0 + 100, base_y], fill=(58, 80, 112))
    d.rectangle([tx1 + 22, base_y - 118, tx1 + 96, base_y], fill=(46, 66, 96))
    d.rectangle([tx1 + 104, base_y - 70, x1 - 16, base_y], fill=(58, 80, 112))
    # drone + fireball at tower
    dx, dy = tx1 + 30, top_y + 52
    d.line([(dx - 70, dy - 26), (dx - 8, dy - 4)], fill=(240, 200, 120), width=3)
    d.ellipse([dx - 10, dy - 10, dx + 10, dy + 10], fill=(20, 20, 20))
    d.line([(dx - 20, dy - 14), (dx + 20, dy - 14)], fill=(20, 20, 20), width=4)
    fx, fy = tx1 - 8, top_y + 58
    for r, col in [(30, (232, 84, 32)), (20, (244, 150, 40)), (11, (252, 210, 90))]:
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=col)
    # sea + tanker
    d.rectangle([x0, sea_y, x1, y1], fill=(16, 74, 96))
    for i in range(6):
        wy = sea_y + 10 + i * 7
        d.line([(x0 + 10 + (i % 3) * 40, wy), (x0 + 90 + (i % 3) * 40, wy)], fill=(90, 160, 190), width=2)
    kx0, ky = x0 + 230, sea_y + 16
    d.polygon([(kx0, ky + 18), (kx0 + 150, ky + 18), (kx0 + 134, ky + 30), (kx0 + 14, ky + 30)], fill=(150, 40, 30))
    d.rectangle([kx0 + 8, ky + 6, kx0 + 120, ky + 18], fill=(120, 120, 128))
    d.rectangle([kx0 + 124, ky - 4, kx0 + 142, ky + 18], fill=(200, 200, 205))
    for r, col in [(13, (232, 84, 32)), (8, (244, 150, 40))]:
        d.ellipse([kx0 + 60 - r, ky - r, kx0 + 60 + r, ky + r], fill=col)


def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(96, 74, 88))
    d.ellipse([x0 + 8, y0 + 6, x0 + 44, y0 + 42], fill=(244, 190, 110))
    bx0, bx1 = x0 + 90, x0 + 210
    d.rectangle([bx0, y0 + 18, bx1, y1 - 6], fill=(178, 164, 150))
    d.polygon([(bx0, y0 + 18), (bx0 + 40, y0 + 30), (bx0 + 70, y0 + 16), (bx1, y0 + 26)], fill=(120, 104, 92))
    for r in range(2):
        for c in range(4):
            wx = bx0 + 10 + c * 28
            wy = y0 + 24 + r * 10
            d.rectangle([wx, wy, wx + 16, wy + 7], fill=(60, 54, 66))
    d.rectangle([bx0 + 46, y0 + 22, bx0 + 74, y0 + 42], fill=(40, 34, 40))
    for r, col in [(16, (232, 84, 32)), (10, (244, 150, 40)), (5, (252, 210, 90))]:
        d.ellipse([bx0 + 60 - r, y0 + 26 - r, bx0 + 60 + r, y0 + 26 + r], fill=col)
    d.rectangle([x0 + 16, y1 - 34, x0 + 70, y1 - 6], fill=(140, 126, 112))
    d.rectangle([x1 - 64, y1 - 28, x1 - 12, y1 - 6], fill=(150, 136, 120))


def scene_ukraine(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 70, 96))
    # refinery tanks
    for i, tx in enumerate([x0 + 30, x0 + 110, x0 + 190]):
        d.rectangle([tx, y1 - 34, tx + 62, y1 - 8], fill=(170, 176, 184))
        d.ellipse([tx, y1 - 40, tx + 62, y1 - 28], fill=(196, 202, 210))
    d.rectangle([x0 + 252, y0 + 10, x0 + 264, y1 - 8], fill=(150, 156, 164))
    # smoke over middle tank (shut refining)
    for r, (sx, sy) in enumerate([(x0 + 130, y0 + 22), (x0 + 146, y0 + 14), (x0 + 164, y0 + 8)]):
        rr = 10 + r * 4
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(70, 74, 84))
    # down arrow badge
    ax, ay = x0 + 44, y0 + 22
    d.ellipse([ax - 17, ay - 17, ax + 17, ay + 17], fill=(46, 160, 90))
    d.polygon([(ax - 5, ay - 8), (ax + 5, ay - 8), (ax + 5, ay + 2), (ax + 10, ay + 2), (ax, ay + 11), (ax - 10, ay + 2), (ax - 5, ay + 2)], fill=(255, 255, 255))


def scene_pakistan(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(112, 92, 70))
    d.polygon([(x0, y1), (x0 + 110, y0 + 12), (x0 + 200, y1)], fill=(88, 70, 54))
    d.polygon([(x0 + 150, y1), (x0 + 250, y0 + 22), (x1, y1)], fill=(96, 78, 60))
    # mine headframe
    hx = x0 + 196
    d.line([(hx, y1 - 8), (hx + 14, y0 + 18)], fill=(40, 36, 32), width=4)
    d.line([(hx + 30, y1 - 8), (hx + 14, y0 + 18)], fill=(40, 36, 32), width=4)
    d.line([(hx - 4, y0 + 34), (hx + 34, y0 + 34)], fill=(40, 36, 32), width=3)
    d.ellipse([hx + 8, y0 + 12, hx + 20, y0 + 24], fill=(40, 36, 32))
    # blast
    bx, by = x0 + 120, y1 - 22
    for r, col in [(20, (232, 84, 32)), (13, (244, 150, 40)), (7, (252, 210, 90))]:
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    for ang in range(0, 360, 45):
        ex = bx + int(30 * math.cos(math.radians(ang)))
        ey = by + int(30 * math.sin(math.radians(ang)))
        d.line([(bx, by), (ex, ey)], fill=(244, 170, 60), width=3)


def scene_tornado(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(66, 78, 98))
    # funnel
    cx = x0 + 150
    d.polygon([(cx - 70, y0 + 6), (cx + 70, y0 + 6), (cx + 10, y1 - 16), (cx - 6, y1 - 16)], fill=(150, 160, 176))
    for i in range(4):
        wy = y0 + 12 + i * 12
        half = 62 - i * 13
        d.arc([cx - half, wy - 5, cx + half, wy + 7], 0, 180, fill=(110, 122, 142), width=3)
    # houses
    for hx in [x0 + 24, x1 - 78]:
        d.rectangle([hx, y1 - 26, hx + 52, y1 - 6], fill=(196, 180, 152))
        d.polygon([(hx - 4, y1 - 26), (hx + 26, y1 - 40), (hx + 56, y1 - 26)], fill=(150, 60, 44))
        d.rectangle([hx + 20, y1 - 18, hx + 32, y1 - 6], fill=(70, 58, 44))
    # debris
    for dx, dy in [(cx + 60, y1 - 30), (cx - 84, y1 - 20), (cx + 84, y1 - 44)]:
        d.rectangle([dx, dy, dx + 12, dy + 5], fill=(220, 205, 170))


def scene_ecuador(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(74, 96, 84))
    # rain
    for i in range(9):
        rx = x0 + 16 + i * 34
        d.line([(rx, y0 + 4), (rx - 6, y0 + 18)], fill=(170, 205, 225), width=3)
    # hillside + slide scar
    d.polygon([(x0, y1), (x0 + 120, y0 + 26), (x0 + 240, y1)], fill=(88, 116, 78))
    d.polygon([(x0 + 96, y0 + 40), (x0 + 130, y0 + 40), (x0 + 168, y1 - 8), (x0 + 118, y1 - 8)], fill=(140, 104, 70))
    # house at base, tilted roof
    hx, hy = x0 + 196, y1 - 34
    d.rectangle([hx, hy, hx + 58, y1 - 8], fill=(210, 196, 168))
    d.polygon([(hx - 4, hy), (hx + 30, hy - 14), (hx + 62, hy + 4)], fill=(160, 70, 46))
    # flood water
    d.rectangle([x0, y1 - 12, x1, y1], fill=(40, 110, 150))
    for i in range(4):
        wx = x0 + 14 + i * 70
        d.line([(wx, y1 - 6), (wx + 36, y1 - 6)], fill=(150, 200, 230), width=2)


def scene_f1(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(26, 34, 54))
    # floodlights
    for lx in [x0 + 30, x1 - 40]:
        d.rectangle([lx, y0 + 6, lx + 10, y0 + 16], fill=(252, 230, 150))
        d.line([(lx + 5, y0 + 16), (lx + 5, y1 - 30)], fill=(90, 100, 120), width=3)
    # track
    d.rectangle([x0, y1 - 20, x1, y1], fill=(44, 48, 58))
    d.line([(x0, y1 - 20), (x1, y1 - 20)], fill=(230, 230, 230), width=2)
    # car
    cy = y1 - 34
    d.polygon([(x0 + 60, cy + 12), (x0 + 96, cy + 2), (x0 + 170, cy + 2), (x0 + 200, cy + 10), (x0 + 248, cy + 14), (x0 + 248, cy + 20), (x0 + 60, cy + 20)], fill=(200, 40, 40))
    d.rectangle([x0 + 128, cy - 8, x0 + 160, cy + 4], fill=(160, 30, 30))
    d.rectangle([x0 + 52, cy - 2, x0 + 66, cy + 14], fill=(120, 20, 20))
    for wx in [x0 + 88, x0 + 214]:
        d.ellipse([wx - 11, cy + 10, wx + 11, cy + 32], fill=(16, 16, 18))
        d.ellipse([wx - 4, cy + 17, wx + 4, cy + 25], fill=(150, 150, 158))
    # chequer flag
    fx, fy = x1 - 66, y0 + 12
    d.line([(fx, fy), (fx, fy + 34)], fill=(220, 220, 220), width=3)
    for r in range(3):
        for c in range(4):
            col = (240, 240, 240) if (r + c) % 2 == 0 else (20, 20, 20)
            d.rectangle([fx + 2 + c * 8, fy + r * 7, fx + 10 + c * 8, fy + 7 + r * 7], fill=col)


PANELS = [
    ("GAZA CITY", RED, "HAMAS CHIEF KILLED IN STRIKE",
     "Sabih hit pre-dawn; 6 dead, 12 hurt",
     "5TH WARTIME CHIEF", scene_gaza),
    ("UKRAINE", SKY, "LOSSES DOWN 25%: KYIV",
     "Drapatyi: Russian gains halted",
     "57% REFINING SHUT", scene_ukraine),
    ("PAKISTAN", AMBER, "2,000 KG BOMB AT GOLD MINE",
     "Sat raid on Reko Diq mine",
     "19 OF 23 FREED", scene_pakistan),
    ("ARKANSAS, USA", TEAL, "EF-3 TORNADO HITS TOWN",
     "36 treated, 200+ buildings hit",
     "0 DEATHS REPORTED", scene_tornado),
    ("ECUADOR", TEAL, "LANDSLIDE KILLS 5 CHILDREN",
     "Floods kill 3+; record El Nino",
     "TOLL 45 SINCE AUG", scene_ecuador),
    ("ABU DHABI - F1", RED, "VERSTAPPEN WINS FINALE",
     "Passes Piastri on penultimate lap",
     "5TH WIN OF 2026", scene_f1),
]

STRIP = [
    ("GAMBIA", "3rd term: 39% v 34%"),
    ("MEXICO", "Thousands march v rules"),
    ("EUROPE", "ECB: hike likely this month"),
    ("TAIWAN", "AI servers to China probe"),
    ("JAPAN", "BOJ to 1.5% Dec 17-18"),
    ("INDONESIA", "M5.6 at 589 km deep"),
    ("AUSTRALIA", "Meta cuts 1.5m accts"),
    ("NIGERIA", "Plateau toll rises to 80"),
    ("SOMALIA", "Baidoa fighting erupts"),
    ("SYRIA", "Aleppo gets 500 MW power"),
    ("PORTUGAL", "Azores floods hurt 5"),
    ("FINLAND", "3,500 v 1,000 marchers"),
    ("NFL", "Patriots edge Bills 26-24"),
    ("GULF", "Saudi TASI -0.3% to 10,190"),
    ("CHANNEL", "3 migrants die in 2 days"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16

    # ---- masthead ----
    d.rectangle([0, 0, W, 10], fill=NAVY)
    f_mast = font(F_BOLD, 52)
    mast = "SUNDAY 6 DECEMBER 2026"
    fit(d, mast, f_mast, 720, "masthead")
    d.text((M, 16), mast, font=f_mast, fill=NAVY)
    f_sub = font(F_CB, 23)
    sub = "THE WORLD IN ONE IMAGE"
    # letterspace manually
    x = M
    for ch in sub:
        d.text((x, 74), ch, font=f_sub, fill=RED)
        x += tw(d, ch, f_sub) + 3
    f_note = font(F_CB, 19)
    note = "All stories Sunday 6 Dec unless labelled"
    fit(d, note, f_note, 470, "masthead note")
    d.text((M, 99), note, font=f_note, fill=MUTED)
    # right box
    bx0, bx1 = W - M - 216, W - M
    d.rectangle([bx0, 16, bx1, 116], fill=NAVY)
    f_big = font(F_CEB, 34)
    f_sml = font(F_CB, 19)
    for i, (t1, t2) in enumerate([("24", "STORIES"), ("6", "CONTINENTS")]):
        cx = bx0 + 54 + i * 108
        w1 = fit(d, t1, f_big, 100, "masthead box")
        d.text((cx - w1 / 2, 26), t1, font=f_big, fill=(255, 255, 255))
        w2 = fit(d, t2, f_sml, 104, "masthead box")
        d.text((cx - w2 / 2, 68), t2, font=f_sml, fill=(240, 200, 120))
    d.line([(M, 122), (W - M, 122)], fill=RULE, width=2)

    # ---- hero ----
    hy0, hy1 = 130, 406
    d.rectangle([M, hy0, W - M, hy1], fill=CARD, outline=RULE, width=2)
    scene_hero(d, (M + 8, hy0 + 8, M + 452, hy1 - 8))
    tx = M + 468
    tw_max = W - M - 12 - tx
    f_lab = font(F_CEB, 22)
    lab = "RIYADH, SAUDI ARABIA"
    lw = fit(d, lab, f_lab, tw_max, "hero label") + 16
    d.rectangle([tx, hy0 + 12, tx + lw, hy0 + 44], fill=RED)
    d.text((tx + 8, hy0 + 16), lab, font=f_lab, fill=(255, 255, 255))
    f_hh = font(F_BOLD, 40)
    lines = wrap(d, "DRONE SLAMS INTO LANDMARK TOWER", f_hh, tw_max, 3, "hero headline")
    y = draw_lines(d, tx, hy0 + 54, lines, f_hh, NAVY, 42)
    f_hf = font(F_CB, 21)
    fact = ("Reuters witness saw a fireball as the drone struck on Sunday. "
            "Houthis had threatened the tower on Saturday.")
    flines = wrap(d, fact, f_hf, tw_max, 3, "hero fact")
    y = draw_lines(d, tx, y + 2, flines, f_hf, INK, 23)
    # key-numbers chip
    f_kchip = font(F_CEB, 19)
    kchip = "TOWER 267 M  -  HORMUZ TRAFFIC 40% (2 DEC)"
    kw = fit(d, kchip, f_kchip, tw_max - 16, "hero chip") + 16
    d.rectangle([tx, y + 6, tx + kw, y + 32], fill=NAVY)
    d.text((tx + 8, y + 9), kchip, font=f_kchip, fill=(255, 255, 255))
    # sea sub-box
    sy0 = hy1 - 58
    d.rectangle([tx, sy0, W - M - 12, hy1 - 10], fill=(232, 240, 244), outline=(150, 180, 196), width=2)
    f_sea_h = font(F_CEB, 21)
    sea_h = "AT SEA: 6 TANKER ATTACKS IN 48 H"
    fit(d, sea_h, f_sea_h, tw_max - 16, "sea head")
    d.text((tx + 8, sy0 + 4), sea_h, font=f_sea_h, fill=(16, 74, 96))
    f_sea = font(F_CB, 20)
    sea = "Off UAE, Marisks late Sun; Iran claims 5 afire in Hormuz"
    slines = wrap(d, sea, f_sea, tw_max - 16, 1, "sea fact")
    draw_lines(d, tx + 8, sy0 + 27, slines, f_sea, INK, 23)

    # ---- panels 3x2 ----
    py0 = 414
    pw = (W - 2 * M - 16) // 3
    ph = 178
    f_plab = font(F_CEB, 20)
    f_phead = font(F_CEB, 28)
    f_pfact = font(F_CB, 20)
    f_chip = font(F_CEB, 18)
    for i, (place, col, head, fact, chip, scene) in enumerate(PANELS):
        cx0 = M + (i % 3) * (pw + 8)
        cy0 = py0 + (i // 3) * (ph + 8)
        cx1, cy1 = cx0 + pw, cy0 + ph
        d.rectangle([cx0, cy0, cx1, cy1], fill=CARD, outline=RULE, width=2)
        scene(d, (cx0 + 6, cy0 + 6, cx1 - 6, cy0 + 46))
        fit(d, place, f_plab, pw - 16, f"panel label {place}")
        d.text((cx0 + 8, cy0 + 50), place, font=f_plab, fill=col)
        hlines = wrap(d, head, f_phead, pw - 16, 2, f"panel head {place}")
        y = draw_lines(d, cx0 + 8, cy0 + 72, hlines, f_phead, NAVY, 29)
        flines = wrap(d, fact, f_pfact, pw - 16, 1, f"panel fact {place}")
        draw_lines(d, cx0 + 8, cy0 + 132, flines, f_pfact, INK, 22)
        cw = fit(d, chip, f_chip, pw - 24, f"panel chip {place}") + 14
        d.rectangle([cx0 + 8, cy1 - 24, cx0 + 8 + cw, cy1 - 4], fill=col)
        d.text((cx0 + 15, cy1 - 22), chip, font=f_chip, fill=(255, 255, 255))

    # ---- strip ----
    sy = py0 + 2 * ph + 8 + 8
    d.line([(M, sy), (W - M, sy)], fill=RULE, width=2)
    f_sh = font(F_CEB, 22)
    sh = "AROUND THE WORLD - SUNDAY IN BRIEF"
    fit(d, sh, f_sh, 700, "strip header")
    d.text((M, sy + 5), sh, font=f_sh, fill=NAVY)
    f_reg = font(F_CEB, 21)
    f_br = font(F_CB, 21)
    row_h = 27
    top = sy + 34
    for i, (region, brief) in enumerate(STRIP):
        cx0 = M + (i % 3) * (pw + 8)
        ry = top + (i // 3) * row_h
        rw = fit(d, region + "  ", f_reg, pw - 8, f"strip region {region}")
        bw = tw(d, brief, f_br)
        if rw + bw > pw - 8:
            raise SystemExit(f"OVERFLOW strip brief {region}: {rw + bw:.0f} > {pw - 8}")
        d.text((cx0, ry), region, font=f_reg, fill=RED if i % 3 == 0 else (SKY if i % 3 == 1 else TEAL))
        d.text((cx0 + rw, ry), brief, font=f_br, fill=INK)

    # ---- footer ----
    fy = top + 5 * row_h + 4
    d.rectangle([0, fy, W, H], fill=NAVY)
    f_foot = font(F_CEB, 21)
    foot = "FRI CLOSE: NASDAQ -2.37%   NIKKEI -2.70%   BRENT $91.63   GOLD $3,783"
    fit(d, foot, f_foot, W - 2 * M, "footer markets")
    d.text((M, fy + 6), foot, font=f_foot, fill=(255, 255, 255))
    f_src = font(F_CB, 17)
    src = "Sources: Reuters, AP, Al Jazeera, CNN, USGS, Kyodo - Sunday 6 Dec 2026. Vector scenes drawn for this entry."
    fit(d, src, f_src, W - 2 * M, "footer sources")
    d.text((M, fy + 32), src, font=f_src, fill=(190, 200, 216))
    return img


def save(img):
    for q in (82, 80, 78, 76, 74):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=q, subsampling=1, optimize=False)
        data = buf.getvalue()
        if len(data) <= 340_000:
            with open(OUT, "wb") as fh:
                fh.write(data)
            return q, len(data)
    raise SystemExit("entry exceeds 340 KB at q74")


if __name__ == "__main__":
    img = build()
    q, n = save(img)
    print(f"entry.png written: {n} bytes at q{q}")
