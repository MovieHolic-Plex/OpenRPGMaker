#!/usr/bin/env python3
"""Worker L: Korean Compound Grounds, Driving Course & Platform Props (6 sprites).

Generates 6 crisp 16px-grid 3/4 top-down pixel-art sprites locked to `fable-city.json`:
  1. mc-prop-kr-bus-platform-canopy.png (64x32, 4x2 prop, >= 22 colors)
  2. mc-prop-kr-carwash-tunnel.png      (64x48, 4x3 prop, >= 26 colors)
  3. mc-prop-kr-compound-asphalt.png    (32x32, 2x2 low-contrast seamless terrain, >= 6 colors)
  4. mc-prop-kr-schoolyard-sand.png     (32x32, 2x2 low-contrast seamless terrain, >= 6 colors)
  5. mc-prop-kr-course-tpark.png        (64x48, 4x3 T-parking driving course terrain, >= 14 colors)
  6. mc-prop-kr-course-scurve.png       (64x48, 4x3 S-curve driving course terrain, >= 14 colors)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, RGBA, color_temp_stats, h2, save_and_verify  # noqa: E402

# Crisp 9x7 pixel Hangul glyphs for fascia header "세차" (1px clean cobalt gap between jamo)
HANGUL_7: dict[str, tuple[str, ...]] = {
    "세": (
        "001000101",
        "011100101",
        "010100101",
        "010101101",
        "100010101",
        "100010101",
        "000000101",
    ),
    "차": (
        "001100100",
        "111110100",
        "001000100",
        "010100111",
        "100010100",
        "100010100",
        "000000100",
    ),
}

DIGIT_5: dict[str, tuple[str, ...]] = {
    "1": (
        "0110",
        "1110",
        "0110",
        "0110",
        "1111",
    ),
    "2": (
        "1110",
        "0011",
        "0110",
        "1100",
        "1111",
    ),
}


def compound_asphalt_px(x: int, y: int) -> RGBA:
    """Seamless low-contrast dark slate-charcoal compound tarmac.

    Strictly (16, 16)-periodic in the 2px outer tile boundary ring with subtle (32, 32) interior grain
    so ANY 16px-grid ground kit (1x3, 2x2, 3x1, 3x2, 3x3, 6x4, 6x5) placed at ANY even or odd map
    coordinate joins pixel-for-pixel with zero visible grid seam!
    Uses 7 distinct cool dark slate/asphalt colors (L = 24.6..41.7, span = 17.1 <= 20.0).
    """
    xm = x % 32
    ym = y % 32
    xm16 = x % 16
    ym16 = y % 16

    # Smooth 16px-boundary-periodic tarmac aggregate + gentle 32px patch envelope (zero 16x16 grid lines!)
    env = math.sin(math.pi * (xm16 + 0.5) / 16.0) * math.sin(math.pi * (ym16 + 0.5) / 16.0)
    patch32 = math.sin(2.0 * math.pi * xm / 32.0 + 0.6) * math.cos(2.0 * math.pi * ym / 32.0 - 0.4)
    n_coarse = h2(xm16 // 2, ym16 // 2, 733) + int(round(14.0 * env * patch32))
    n_fine = h2(xm16, ym16, 757)

    if n_coarse < 24:
        col = PB.c("asphalt", 1)  # #2a2838 L=28.6
    elif n_coarse < 48:
        col = PB.c("ibushi", 1)   # #302e42 L=31.2
    elif n_coarse < 68:
        col = PB.c("steel", 1)    # #30303f L=31.6
    elif n_coarse < 88:
        col = PB.c("asphalt", 2)  # #3a3848 L=34.9
    else:
        col = PB.c("tarmac", 2)   # #434151 L=38.4

    if n_fine == 3 and n_coarse >= 60:
        col = PB.c("asphalt", 3)  # #4c4a5a L=41.7
    elif n_fine == 11 and n_coarse < 35:
        col = PB.c("kuro", 1)     # #201e30 L=24.6
    return col


def build_compound_asphalt() -> Image.Image:
    """32x32 (2x2) seamless dark slate-charcoal compound tarmac."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = compound_asphalt_px(x, y)
    return im


def build_schoolyard_sand() -> Image.Image:
    """32x32 (2x2) seamless compacted Korean schoolyard decomposed-granite (마사토) ground.

    Uses mineral taupe/sand/feldspar tones (`stone[3..5]`, `kinari[1..2]`, `concrete[3..4]`,
    `pavement[4..5]`, `ibushi[5..6]`) with smooth 3/4 drag-mat wave combing and fine quartz grit:
    - ZERO paving joints (unmistakably sandy earth, distinct from grey sidewalk & dark asphalt)
    - `oklab_dl_span <= 20.0`, `adj_oklab_dl <= 3.2`, `bias <= 8.0`, `warmY <= 2.5%`.
    """
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        ay = 2.0 * math.pi * y / 32.0
        for x in range(32):
            ax = 2.0 * math.pi * x / 32.0
            # Organic multi-directional compacted earth & gentle drag-sweep patches (seamless on 32x32, no stripe banding)
            wave = (
                0.34 * math.sin(2.0 * ay + 1.1 * math.sin(ax + 0.7))
                + 0.32 * math.cos(ay - 2.0 * ax + 0.5)
                + 0.24 * math.sin(ay + ax - 0.9)
            )
            # Smooth 2x2 + 4x4 periodic mineral cluster noise so sand patches blend naturally across seams
            n4 = h2((x // 4) % 8, (y // 4) % 8, 409)
            nc = h2((x // 2) % 16, (y // 2) % 16, 421)
            nf = h2(x, y, 449)
            jitter = ((nc - 48) * 0.6 + (n4 - 48) * 0.5) / 115.0
            val = wave + jitter

            if val < -0.52:
                col = PB.c("pavement", 4) if (nc % 2 == 0) else PB.c("concrete", 3)
            elif val < -0.18:
                col = PB.c("pavement", 4) if (nc % 3 == 0) else PB.c("ibushi", 5)
            elif val < 0.16:
                col = PB.c("stone", 4) if (nc % 4 != 0) else PB.c("ibushi", 5)
            elif val < 0.46:
                if nc % 3 == 0:
                    col = PB.c("kinari", 2)  # warm pinkish-tan decomposed granite feldspar
                elif nc % 3 == 1:
                    col = PB.c("concrete", 4)
                else:
                    col = PB.c("pavement", 5)
            else:
                col = PB.c("stone", 5) if (nc % 2 == 0) else PB.c("kinari", 2)

            # Fine quartz / feldspar sand grains (kept gently graded so adj_oklab_dl <= 3.2, span <= 20.0)
            if nf == 5 and val > 0.05:
                col = PB.c("ibushi", 6)
            elif nf == 17 and val > 0.25:
                col = PB.c("kinari", 3)  # rare warm quartz glint (<1.2% warmY, L=83.1 - 64.2 = 18.9)
            elif nf == 29 and val < -0.10:
                col = PB.c("concrete", 3)
            px[x, y] = col
    return im


def build_bus_platform_canopy() -> Image.Image:
    """64x32 (4x2) Korean bus terminal cantilevered steel & polycarbonate boarding canopy."""
    cv = Canvas(64, 32)

    # 1) Cantilevered 3/4 steel-and-polycarbonate roof deck (x=2..61, y=2..15)
    # Outer dark steel structural rim (chamfered 1px at top corners for sleek canopy silhouette)
    cv.hline(3, 60, 2, PB.c("kuro", 0))
    cv.hline(2, 61, 3, PB.c("steel", 5))
    cv.hline(2, 61, 14, PB.c("blue", 2))
    cv.hline(2, 61, 15, PB.c("kuro", 0))
    cv.vline(2, 3, 14, PB.c("kuro", 0))
    cv.vline(61, 3, 14, PB.c("kuro", 0))
    # Rear steel gutter purlin highlight & inner flange
    cv.hline(3, 60, 3, PB.c("steel", 6))
    cv.hline(3, 60, 4, PB.c("steel", 2))

    # 6 translucent-look sky-tinted polycarbonate skylight bays separated by steel I-ribs
    rib_xs = {3, 12, 21, 31, 32, 42, 51, 60}
    for y in range(5, 13):
        for x in range(3, 61):
            if x in rib_xs:
                # Steel structural rafter rib with 1px specular ridge
                if x in (3, 60):
                    col = PB.c("steel", 3)
                elif x in (12, 21, 31, 42, 51):
                    col = PB.c("steel", 5 if y in (6, 7) else 3)
                else:
                    col = PB.c("steel", 1)
                cv.set(x, y, col)
                continue

            # Horizontal sub-purlin shadow bar under polycarbonate at y=8
            if y == 8:
                cv.set(x, y, PB.c("tile", 2 if (x % 2 == 0) else 3))
                continue

            # Smoked sky-blue polycarbonate barrel reflection gradient + diagonal sky glints
            local_x = (x - 4) % 9
            diag = local_x + (y - 5)
            if diag in (3, 4):
                col = PB.c("white", 6) if diag == 3 and y <= 7 else PB.c("glass", 6)
            elif diag in (2, 5):
                col = PB.c("glass", 5)
            elif y <= 6:
                col = PB.c("glass", 4)
            elif y <= 10:
                col = PB.c("glass", 3) if local_x not in (0, 8) else PB.c("tile", 3)
            else:
                col = PB.c("glass", 2) if local_x not in (0, 8) else PB.c("glass", 1)
            cv.set(x, y, col)

    # South front fascia valence: silver top drip edge + Korean bus-terminal cobalt band
    cv.hline(3, 60, 12, PB.c("coolwhite", 5))
    cv.hline(3, 60, 13, PB.c("blue", 3))
    cv.hline(3, 60, 14, PB.c("navy", 2))
    # Fascia rivet accents at rafter stations
    for rx in (12, 21, 31, 42, 51):
        cv.set(rx, 13, PB.c("coolwhite", 4))

    # 2) Two slim H-beam steel support columns (x=10..13 and x=50..53, y=15..29)
    for cx in (10, 50):
        # Under-canopy capital gusset bracket (x=cx-1..cx+4, y=16..17)
        cv.rect(cx - 1, 16, cx + 4, 17, PB.c("kuro", 1))
        cv.hline(cx, cx + 3, 16, PB.c("steel", 2))
        # Slim column shaft (cx..cx+3, y=15..29)
        for y in range(16, 29):
            cv.set(cx, y, PB.c("kuro", 0))
            cv.set(cx + 1, y, PB.c("steel", 5 if y > 17 else 3))
            cv.set(cx + 2, y, PB.c("steel", 3 if y > 17 else 1))
            cv.set(cx + 3, y, PB.c("kuro", 1))
        # Subtle cobalt/white terminal column band at y=21..22
        cv.set(cx + 1, 21, PB.c("coolwhite", 5))
        cv.set(cx + 2, 21, PB.c("coolwhite", 3))
        cv.set(cx + 1, 22, PB.c("blue", 4))
        cv.set(cx + 2, 22, PB.c("blue", 2))
        # Bolted steel baseplate + small contact shadow (y=28..30)
        cv.rect(cx - 1, 28, cx + 4, 29, PB.c("steel", 2))
        cv.hline(cx, cx + 3, 28, PB.c("steel", 5))
        cv.hline(cx - 1, cx + 4, 30, PB.c("kuro", 0))
        cv.set(cx - 1, 28, PB.c("kuro", 1))
        cv.set(cx + 4, 28, PB.c("kuro", 1))

    # 3) Hanging navy/cobalt bay number signs ("1" at x=15..22, "2" at x=41..48, y=16..22)
    for sx, digit in ((15, "1"), (41, "2")):
        # Suspension rods at y=15..16
        cv.set(sx + 1, 16, PB.c("steel", 4))
        cv.set(sx + 6, 16, PB.c("steel", 4))
        # Sign frame (8x7: x=sx..sx+7, y=16..22)
        cv.frame(sx, 16, sx + 7, 22, PB.c("kuro", 0))
        cv.rect(sx + 1, 17, sx + 6, 21, PB.c("navy", 2))
        cv.hline(sx + 1, sx + 6, 17, PB.c("blue", 4))
        # Crisp white bay numeral (4x5 at sx+2..sx+5, y=17..21)
        rows = DIGIT_5[digit]
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(sx + 2 + dx, 17 + dy, PB.c("white", 6))

    # 4) Electronic LED departure board in center under canopy (x=24..39, y=16..21)
    cv.set(26, 16, PB.c("steel", 3))
    cv.set(37, 16, PB.c("steel", 3))
    cv.frame(24, 16, 39, 21, PB.c("kuro", 0))
    cv.rect(25, 17, 38, 20, PB.c("ink", 0))
    cv.hline(25, 38, 16, PB.c("steel", 3))
    # Top LED destination & time row (y=18) + bottom LED row (y=19)
    for lx in (26, 27, 29, 30, 31):
        cv.set(lx, 18, PB.c("teal", 4))
    for lx in (34, 36, 37):
        cv.set(lx, 18, PB.c("green", 4))
    for lx in (26, 28, 29, 31):
        cv.set(lx, 19, PB.c("coolwhite", 4))
    cv.set(34, 19, PB.c("red", 4))
    cv.set(36, 19, PB.c("yellow", 3))
    cv.set(37, 19, PB.c("teal", 5))

    # 5) Waiting bench underneath left-inner bay (x=15..26, y=25..29) — leaving wide transparent
    # middle boarding corridor (x=27..49, y=22..31) & outer margins so tarmac shows around columns!
    # 3 molded cobalt seats on stainless beam
    cv.hline(15, 26, 27, PB.c("steel", 4))
    cv.hline(15, 26, 28, PB.c("kuro", 1))
    # Bench legs at x=16 and x=25
    cv.vline(16, 28, 29, PB.c("steel", 2))
    cv.vline(25, 28, 29, PB.c("steel", 2))
    cv.set(16, 30, PB.c("kuro", 0))
    cv.set(25, 30, PB.c("kuro", 0))
    for seat_x in (15, 19, 23):
        cv.rect(seat_x, 25, seat_x + 2, 26, PB.c("blue", 3))
        cv.hline(seat_x, seat_x + 2, 25, PB.c("blue", 5))
        cv.set(seat_x + 2, 26, PB.c("navy", 2))

    return cv.img


def build_carwash_tunnel() -> Image.Image:
    """64x48 (4x3) Korean gas-station automatic car-wash portal building ("세차")."""
    cv = Canvas(64, 48)

    # Grounded 3/4 right-side drop shadow (x=62..63, y=6..45)
    cv.rect(62, 6, 63, 45, PB.c("kuro", 1))

    # 1) Sloped/ribbed metal roof top (x=2..61, y=2..14) with central turbine blower housing
    cv.frame(2, 2, 61, 14, PB.c("kuro", 0))
    cv.hline(3, 60, 3, PB.c("white", 6))
    cv.vline(3, 3, 13, PB.c("coolwhite", 5))
    cv.vline(60, 3, 13, PB.c("coolwhite", 2))
    # Standing-seam ribbed galvanized steel deck (x=4..59, y=4..13)
    for y in range(4, 14):
        for x in range(4, 60):
            if (x - 4) % 5 == 0:
                col = PB.c("steel", 5 if y <= 7 else 4)
            elif (x - 4) % 5 == 1:
                col = PB.c("tile", 2)
            else:
                col = PB.c("tile", 5 if y <= 6 else (4 if y <= 10 else 3))
            cv.set(x, y, col)
    cv.hline(3, 60, 13, PB.c("coolwhite", 4))

    # Central roof blower / dryer turbine housing (x=20..43, y=3..12)
    cv.rect(22, 5, 45, 13, PB.c("tile", 1))  # roof shadow cast by blower
    cv.frame(20, 3, 43, 11, PB.c("kuro", 0))
    cv.rect(21, 4, 42, 10, PB.c("steel", 4))
    cv.hline(21, 42, 4, PB.c("steel", 6))
    cv.hline(21, 42, 10, PB.c("steel", 2))
    # Twin lateral squirrel-cage fan housings + center cobalt blower plenum hood
    for fx in (22, 37):
        cv.frame(fx, 5, fx + 4, 9, PB.c("steel", 1))
        cv.rect(fx + 1, 6, fx + 3, 8, PB.c("kuro", 1))
        cv.set(fx + 2, 7, PB.c("steel", 5))
    cv.frame(28, 4, 35, 12, PB.c("navy", 1))
    cv.rect(29, 5, 34, 11, PB.c("blue", 3))
    cv.hline(29, 34, 5, PB.c("blue", 5))

    # 2) Cobalt-blue fascia header (x=2..61, y=15..23) with white Hangul "세차" + green/red entry lights
    cv.frame(2, 15, 61, 23, PB.c("kuro", 0))
    cv.hline(3, 60, 15, PB.c("coolwhite", 5))
    cv.rect(3, 16, 60, 22, PB.c("blue", 2))
    cv.hline(3, 60, 16, PB.c("blue", 4))
    cv.hline(3, 60, 22, PB.c("navy", 1))
    # Subtle horizontal accent stripes flanking center sign
    cv.hline(16, 20, 19, PB.c("blue", 5))
    cv.hline(43, 47, 19, PB.c("blue", 5))

    # Left entry traffic indicator box (x=5..14, y=16..22): GREEN "GO" arrow + RED "STOP" lamp
    cv.frame(5, 16, 14, 22, PB.c("kuro", 0))
    cv.rect(6, 17, 13, 21, PB.c("ink", 0))
    # Green entry indicator (left cell x=7..9, y=18..20)
    cv.rect(7, 18, 9, 20, PB.c("green", 3))
    cv.set(8, 18, PB.c("green", 5))
    cv.set(8, 19, PB.c("teal", 5))
    # Divider + Red stop indicator (right cell x=11..12, y=18..20)
    cv.vline(10, 17, 21, PB.c("steel", 2))
    cv.rect(11, 18, 12, 20, PB.c("red", 2))
    cv.set(11, 18, PB.c("red", 4))

    # Right wash-stage LED status panel (x=49..58, y=16..22)
    cv.frame(49, 16, 58, 22, PB.c("kuro", 0))
    cv.rect(50, 17, 57, 21, PB.c("ink", 0))
    # Foam/water wave LED bars + red/green status dots
    cv.hline(51, 54, 18, PB.c("glass", 5))
    cv.hline(51, 53, 20, PB.c("teal", 4))
    cv.set(56, 18, PB.c("green", 4))
    cv.set(56, 20, PB.c("red", 4))

    # Crisp white pixel Hangul "세차" centered at x=22..41, y=16..22 (9w + 2 gap + 9w = 20px)
    for idx, ch in enumerate(("세", "차")):
        gx = 22 + idx * 11
        rows = HANGUL_7[ch]
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    if 16 + dy + 1 <= 22:
                        cv.set(gx + dx + 1, 16 + dy + 1, PB.c("navy", 0))
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(gx + dx, 16 + dy, PB.c("white", 6))

    # 3) White & cobalt side portal piers (x=2..13 and x=50..61, y=24..45)
    for px0, px1, is_left in ((2, 13, True), (50, 61, False)):
        cv.frame(px0, 24, px1, 45, PB.c("kuro", 0))
        for y in range(25, 42):
            for x in range(px0 + 1, px1):
                if (y - 25) % 6 == 0:
                    col = PB.c("coolwhite", 2)
                elif x == px0 + 1:
                    col = PB.c("white", 6) if is_left else PB.c("coolwhite", 4)
                elif x == px1 - 1:
                    col = PB.c("coolwhite", 2)
                else:
                    col = PB.c("coolwhite", 4 if y < 35 else 3)
                cv.set(x, y, col)
        # Vertical cobalt accent trim along inner portal jamb
        jamb_x = px1 - 2 if is_left else px0 + 2
        cv.vline(jamb_x, 25, 41, PB.c("blue", 3))
        # Photoelectric entry sensor eye on inner jamb
        eye_x = px1 - 1 if is_left else px0 + 1
        cv.rect(eye_x, 34, eye_x, 36, PB.c("kuro", 0))
        cv.set(eye_x, 35, PB.c("teal", 4) if is_left else PB.c("red", 4))
        # Dark steel/concrete base plinth (y=42..44)
        cv.rect(px0 + 1, 42, px1 - 1, 44, PB.c("steel", 2))
        cv.hline(px0 + 1, px1 - 1, 42, PB.c("steel", 4))

    # Self-service wash payment/menu terminal box on left pier (x=4..9, y=28..37)
    cv.frame(4, 28, 9, 37, PB.c("steel", 1))
    cv.rect(5, 29, 8, 36, PB.c("steel", 4))
    cv.rect(5, 30, 8, 32, PB.c("glass", 5))
    cv.set(6, 31, PB.c("white", 6))
    cv.set(5, 34, PB.c("blue", 3))
    cv.set(7, 34, PB.c("green", 4))
    cv.set(8, 34, PB.c("red", 3))

    # 4) Dark recessed tunnel opening (x=14..49, y=24..45)
    cv.rect(14, 24, 49, 45, PB.c("ink", 0))
    # Perspective dark ceiling & rear vinyl splash curtains (x=25..38, y=26..39)
    cv.rect(15, 24, 48, 27, PB.c("kuro", 1))
    for cx in range(26, 38):
        cv.vline(cx, 28, 39, PB.c("navy", 1 if (cx % 2 == 0) else 0))
    # Overhead galvanized dryer air-knife hood inside tunnel (x=26..37, y=26..30)
    cv.frame(26, 26, 37, 30, PB.c("kuro", 0))
    cv.rect(27, 27, 36, 29, PB.c("steel", 3))
    cv.hline(27, 36, 27, PB.c("steel", 5))

    # Wet tunnel asphalt floor + cyan/sky puddle reflections + threshold drain grate (y=40..45)
    for y in range(40, 46):
        for x in range(14, 50):
            if y >= 44:
                # Stainless slotted drainage trench across threshold
                col = PB.c("steel", 3 if (x % 2 == 0) else 1)
            elif 26 <= x <= 37 and (x + y) % 4 == 0:
                col = PB.c("glass", 2)
            elif 28 <= x <= 35 and y in (41, 42):
                col = PB.c("tile", 1)
            else:
                col = PB.c("asphalt", 1 if y >= 42 else 0)
            cv.set(x, y, col)

    # Overhead & side galvanized high-pressure water/foam spray arch rails (x=15..48, y=25..41)
    cv.hline(15, 48, 25, PB.c("steel", 5))
    cv.hline(15, 48, 26, PB.c("steel", 2))
    cv.vline(15, 25, 41, PB.c("steel", 4))
    cv.vline(48, 25, 41, PB.c("steel", 4))
    # Water jet nozzles & diagonal mist droplets spraying inward from side rails
    for ny in (28, 32, 36):
        cv.set(16, ny, PB.c("white", 6))
        cv.set(17, ny + 1, PB.c("glass", 6))
        cv.set(47, ny, PB.c("white", 6))
        cv.set(46, ny + 1, PB.c("glass", 6))

    # Twin vertical blue rotary car-wash brushes (left x=18..26, right x=37..45, y=27..41)
    for bx_mid in (22, 41):
        # Top steel spindle mount + bottom bearing
        cv.vline(bx_mid, 25, 27, PB.c("steel", 5))
        cv.vline(bx_mid, 41, 42, PB.c("steel", 3))
        for y in range(27, 42):
            # Serrated rotary bristle silhouette: wider on alternating rows for fluffy spinning look
            half_w = 4 if (y % 2 == 0) else 3
            for dx in range(-half_w, half_w + 1):
                x = bx_mid + dx
                adx = abs(dx)
                if dx == -1:
                    col = PB.c("glass", 5) if (y % 3 == 0) else PB.c("blue", 5)
                elif dx == 0:
                    col = PB.c("blue", 4) if (y % 2 == 0) else PB.c("blue", 3)
                elif dx == 1:
                    col = PB.c("blue", 3)
                elif dx < 0:
                    col = PB.c("blue", 4 if adx == 2 else 2)
                else:
                    col = PB.c("blue", 2 if adx == 2 else 1)
                # Horizontal spinning bristle motion streaks
                if y in (30, 35, 39) and adx <= 2:
                    col = PB.c("glass", 6) if dx <= 0 else PB.c("blue", 4)
                cv.set(x, y, col)

    # Stainless side wheel guide rails converging into tunnel at base (y=41..45)
    for step in range(5):
        ry = 45 - step
        lx = 16 + step
        rx = 47 - step
        cv.set(lx, ry, PB.c("white", 6) if step < 3 else PB.c("steel", 5))
        cv.set(lx + 1, ry, PB.c("steel", 4))
        cv.set(lx + 2, ry, PB.c("kuro", 0))
        cv.set(rx, ry, PB.c("white", 6) if step < 3 else PB.c("steel", 5))
        cv.set(rx - 1, ry, PB.c("steel", 4))
        cv.set(rx - 2, ry, PB.c("kuro", 0))

    return cv.img


def _curb_block_col(x: int, y: int, top_edge: bool = False, left_edge: bool = False) -> RGBA:
    """3/4 precast Korean driving-course granite/concrete curb block shading (16px-tile periodic!)."""
    xm = x % 16
    ym = y % 16
    if xm not in (0, 15) and ym not in (0, 15) and ((xm + ym // 2) % 8 == 4):
        return PB.c("pavement", 2)
    if top_edge:
        return PB.c("concrete", 5) if xm in (0, 15) or ((xm + ym) % 4 != 2) else PB.c("coolwhite", 3)
    if left_edge:
        return PB.c("concrete", 4)
    if xm in (0, 15) or ym in (0, 15):
        return PB.c("concrete", 3)
    n = h2(xm, ym, 613)
    if n < 35:
        return PB.c("concrete", 3)
    if n < 75:
        return PB.c("pavement", 4)
    return PB.c("concrete", 2)


def _paint_h_port_col(px, x: int, y_off: int = 0) -> None:
    """Paint one column `x` of a standard 48px-tall horizontal 2-tile (32px clear) driving course corridor."""
    xm = x % 16
    # North curb (y_off + 2..4), hose (+5), white (+6..7)
    for dy in (2, 3, 4):
        y = y_off + dy
        px[x, y] = PB.c("concrete", 1) if dy == 4 else _curb_block_col(x, y, top_edge=(dy == 2))
    px[x, y_off + 5] = PB.c("kuro", 0) if (xm % 4 != 2) else PB.c("ink", 0)
    px[x, y_off + 6] = PB.c("white", 5) if (xm % 8 != 4) else PB.c("coolwhite", 5)
    px[x, y_off + 7] = PB.c("coolwhite", 3)
    # Subtle twin tire tracks inside 32px clear lane (y_off + 8..39, center = y_off + 23.5)
    for dy in (15, 16, 31, 32):
        y = y_off + dy
        if xm not in (0, 15) and h2(x, y, 937) < 42:
            px[x, y] = PB.c("asphalt", 0)
    # South white (+40..41), hose (+42), curb (+43..45)
    px[x, y_off + 40] = PB.c("coolwhite", 3)
    px[x, y_off + 41] = PB.c("white", 5) if (xm % 8 != 4) else PB.c("coolwhite", 5)
    px[x, y_off + 42] = PB.c("kuro", 0) if (xm % 4 != 2) else PB.c("ink", 0)
    for dy in (43, 44, 45):
        y = y_off + dy
        px[x, y] = PB.c("concrete", 1) if dy == 45 else _curb_block_col(x, y, top_edge=(dy == 43))


def _paint_v_port_row(px, y: int, x_off: int = 0) -> None:
    """Paint one row `y` of a standard 48px-wide vertical 2-tile (32px clear) driving course corridor."""
    ym = y % 16
    # West curb (x_off + 2..4), hose (+5), white (+6..7)
    for dx in (2, 3, 4):
        x = x_off + dx
        px[x, y] = PB.c("concrete", 1) if dx == 4 else _curb_block_col(x, y, left_edge=(dx == 2))
    px[x_off + 5, y] = PB.c("kuro", 0) if (ym % 4 != 2) else PB.c("ink", 0)
    px[x_off + 6, y] = PB.c("white", 5) if (ym % 8 != 4) else PB.c("coolwhite", 5)
    px[x_off + 7, y] = PB.c("coolwhite", 3)
    # Subtle twin tire tracks inside 32px clear lane (x_off + 8..39, center = x_off + 23.5)
    for dx in (15, 16, 31, 32):
        x = x_off + dx
        if ym not in (0, 15) and h2(x, y, 941) < 42:
            px[x, y] = PB.c("asphalt", 0)
    # East white (+40..41), hose (+42), curb (+43..45)
    px[x_off + 40, y] = PB.c("coolwhite", 3)
    px[x_off + 41, y] = PB.c("white", 5) if (ym % 8 != 4) else PB.c("coolwhite", 5)
    px[x_off + 42, y] = PB.c("kuro", 0) if (ym % 4 != 2) else PB.c("ink", 0)
    for dx in (43, 44, 45):
        x = x_off + dx
        px[x, y] = PB.c("concrete", 1) if dx == 45 else _curb_block_col(x, y, left_edge=(dx == 43))


def build_course_tpark() -> Image.Image:
    """96x80 (6x5) Full-bleed Korean driving-test T-parking (직각주차) course matching 48px E/W ports!

    Geometry:
      - Full-bleed x=0..95 horizontal corridor at y=0..47 (32px = 2 full tiles clear asphalt y=8..39!)
      - Vertical T-parking pocket: x=32..63 (32px = 2 full tiles clear width!) x y=40..72
      - Connects seamlessly with ZERO gap to corner-nw/ne, straight-h, or scurve on left/right!
    """
    im = Image.new("RGBA", (96, 80))
    px = im.load()
    for y in range(80):
        for x in range(96):
            px[x, y] = compound_asphalt_px(x, y)

    # 1) Full-bleed standard 48px horizontal corridor across x=0..95
    for x in range(96):
        _paint_h_port_col(px, x, 0)

    # Clear the T-pocket throat (x=29..66, y=40..45) back to asphalt before drawing vertical pocket curbs
    for y in range(40, 46):
        for x in range(29, 67):
            px[x, y] = compound_asphalt_px(x, y)

    # 2) Subtle steering/reverse tire-wear arcs inside the 2-tile T-maneuver zone
    for x in range(20, 76):
        for y in range(14, 70):
            d1 = math.hypot(x - 66.0, y - 42.0)
            if 18.0 <= d1 <= 22.0 and x <= 66 and y <= 44 and h2(x, y, 811) < 55:
                px[x, y] = PB.c("asphalt", 0)
            if x in (38, 39, 56, 57) and 42 <= y <= 68 and h2(x, y, 823) < 55:
                px[x, y] = PB.c("asphalt", 0)

    # 3) T-pocket vertical side curbs (x=26..28 and x=67..69, y=43..77) + rear curb (x=26..69, y=75..77)
    for y in range(43, 78):
        for x in range(26, 70):
            in_left_v = 26 <= x <= 28
            in_right_v = 67 <= x <= 69
            in_rear = 75 <= y <= 77
            if in_left_v or in_right_v or in_rear:
                is_south_face = y == 77
                is_top = y == 75 and 29 <= x <= 66
                px[x, y] = PB.c("concrete", 1) if is_south_face else _curb_block_col(x, y, top_edge=is_top)

    # 4) Black sensor hoses + crisp 2px white T-parking confirmation lines framing exact 32px pocket (x=32..63)
    for x in range(24, 30):
        px[x, 42] = PB.c("kuro", 0) if ((x % 16) % 4 != 2) else PB.c("ink", 0)
    for x in range(24, 32):
        px[x, 40] = PB.c("coolwhite", 3)
        px[x, 41] = PB.c("white", 5) if ((x % 16) % 8 != 4) else PB.c("coolwhite", 5)

    for x in range(66, 72):
        px[x, 42] = PB.c("kuro", 0) if ((x % 16) % 4 != 2) else PB.c("ink", 0)
    for x in range(64, 72):
        px[x, 40] = PB.c("coolwhite", 3)
        px[x, 41] = PB.c("white", 5) if ((x % 16) % 8 != 4) else PB.c("coolwhite", 5)

    for y in range(42, 75):
        px[29, y] = PB.c("kuro", 0)
        px[66, y] = PB.c("kuro", 0)
    for y in range(40, 73):
        px[30, y] = PB.c("white", 5)
        px[31, y] = PB.c("coolwhite", 3)
        px[65, y] = PB.c("white", 5)
        px[64, y] = PB.c("coolwhite", 3)

    for x in range(29, 67):
        px[x, 74] = PB.c("kuro", 0)
    for x in range(30, 66):
        px[x, 73] = PB.c("white", 5)
        px[x, 72] = PB.c("coolwhite", 3)

    # Dashed rear confirmation line ("확인선") at y=66 (x=35..60) + center lane dashes (y=23..24)
    for x in range(35, 61):
        if (x - 35) % 5 != 4:
            px[x, 66] = PB.c("coolwhite", 4)
    for x in range(6, 90):
        if (x % 12) in (2, 3, 4, 5, 6):
            px[x, 23] = PB.c("coolwhite", 4)
            px[x, 24] = PB.c("steel", 5)

    # 5) Yellow corner sensor caps at throat & rear corners (warmY < 1.0%)
    throat_ticks = [
        (27, 43), (28, 43), (28, 44), (29, 42), (28, 42),
        (67, 43), (68, 43), (67, 44), (66, 42), (67, 42),
        (29, 73), (30, 74), (66, 73), (65, 74),
    ]
    for idx, (tx, ty) in enumerate(throat_ticks):
        px[tx, ty] = PB.c("yellow", 4 if (idx % 2 == 0) else 3)

    return im


def _build_scurve_lut() -> list[list[tuple[float, float]]]:
    """Full-bleed 96x64 (6x4) S-curve LUT shifting exact +16px (1 tile): y=23.5 (W port) -> y=39.5 (E port)."""
    pts: list[tuple[float, float, float, float]] = []
    steps = 96 * 10
    for i in range(steps):
        x = -2.0 + 99.0 * (i / (steps - 1))
        # Flat straight tangent on x<=10 (y=23.5) and x>=85 (y=39.5) so W & E ports match 48px straight 100%!
        t = max(0.0, min(1.0, (x - 10.0) / 75.0))
        y = 23.5 + 16.0 * (0.5 - 0.5 * math.cos(math.pi * t))
        dy_dx = (16.0 * 0.5 * math.pi / 75.0) * math.sin(math.pi * t) if 0.0 < t < 1.0 else 0.0
        inv_len = 1.0 / math.hypot(1.0, dy_dx)
        pts.append((x, y, -dy_dx * inv_len, 1.0 * inv_len))

    lut: list[list[tuple[float, float]]] = []
    for y in range(64):
        row: list[tuple[float, float]] = []
        py = y + 0.0
        for x in range(96):
            px_f = float(x)
            best_d2 = 1e9
            best_sign = 1.0
            for cx, cy, nx, ny in pts:
                dx = px_f - cx
                dy = py - cy
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_sign = 1.0 if (dx * nx + dy * ny) >= 0.0 else -1.0
            row.append((math.sqrt(best_d2), best_sign))
        lut.append(row)
    return lut


_SCURVE_LUT = _build_scurve_lut()


def build_course_scurve() -> Image.Image:
    """96x64 (6x4) Full-bleed S-curve course: W port at rows 0..2 (y=0..47) -> E port at rows 1..3 (y=16..63)!"""
    im = Image.new("RGBA", (96, 64))
    px = im.load()
    for y in range(64):
        for x in range(96):
            px[x, y] = compound_asphalt_px(x, y)

    clear_per_col = [0] * 96
    for y in range(64):
        for x in range(96):
            # Exact port-locked straight ends on x <= 3 and x >= 92 for pixel-identical border mating!
            if x <= 3:
                dist = abs(y - 23.5)
                side = 1.0 if y >= 23.5 else -1.0
            elif x >= 92:
                dist = abs(y - 39.5)
                side = 1.0 if y >= 39.5 else -1.0
            else:
                dist, side = _SCURVE_LUT[y][x]

            if dist < 16.0:
                clear_per_col[x] += 1
                if 7.0 <= dist <= 8.5 and h2(x, y, 937) < 48:
                    px[x, y] = PB.c("asphalt", 0)
                elif dist <= 0.65 and (x % 11) in (2, 3, 4, 5):
                    px[x, y] = PB.c("coolwhite", 4)
            elif dist < 18.0:
                # 2px white S-curve line (inner half white[5], outer half coolwhite[3] matching straight port)
                if side < 0:
                    px[x, y] = PB.c("coolwhite", 3) if dist < 17.0 else PB.c("white", 5)
                else:
                    px[x, y] = PB.c("coolwhite", 3) if dist < 17.0 else PB.c("white", 5)
            elif dist < 19.0:
                px[x, y] = PB.c("kuro", 0) if ((x + y) % 4 != 0) else PB.c("ink", 0)
            elif dist < 22.0:
                is_south_lip = dist >= 21.0 and side > 0
                is_top_bevel = dist < 20.0 and side < 0
                px[x, y] = PB.c("concrete", 1) if is_south_lip else _curb_block_col(x, y, top_edge=is_top_bevel)

    # Enforce exact _paint_h_port_col at x=0..1 (y_off=0) and x=94..95 (y_off=16) so borders match 100.0%!
    for x in (0, 1):
        for y in range(64):
            px[x, y] = compound_asphalt_px(x, y)
        _paint_h_port_col(px, x, 0)
    for x in (94, 95):
        for y in range(64):
            px[x, y] = compound_asphalt_px(x, y)
        _paint_h_port_col(px, x, 16)

    for x in range(96):
        assert clear_per_col[x] >= 32, f"S-curve clear corridor at x={x} is {clear_per_col[x]}px (< 32px)"

    sensor_markers = [
        (36, 44), (37, 44), (58, 19), (59, 19),
    ]
    for idx, (sx, sy) in enumerate(sensor_markers):
        px[sx, sy] = PB.c("yellow", 4 if (idx % 2 == 0) else 3)

    return im


def build_course_corner(kind: str) -> Image.Image:
    """48x48 (3x3) Smooth 90-degree curved 2-tile (32px clear) driving course corner ('nw', 'ne', 'sw', 'se')."""
    im = Image.new("RGBA", (48, 48))
    px = im.load()
    for y in range(48):
        for x in range(48):
            px[x, y] = compound_asphalt_px(x, y)

    for y in range(48):
        for x in range(48):
            u = (47 - x) if kind in ("nw", "sw") else x
            v = (47 - y) if kind in ("nw", "ne") else y
            r = math.hypot(u, v)

            if 1.5 <= r < 4.5:
                is_south = (kind in ("nw", "ne") and r < 2.6 and u >= v) or (kind in ("sw", "se") and r >= 3.5)
                px[x, y] = PB.c("concrete", 1) if is_south else _curb_block_col(x, y, top_edge=(r >= 3.5))
            elif 4.5 <= r < 5.5:
                px[x, y] = PB.c("kuro", 0) if ((x + y) % 4 != 0) else PB.c("ink", 0)
            elif 5.5 <= r < 7.5:
                px[x, y] = PB.c("white", 5) if r < 6.5 else PB.c("coolwhite", 3)
            elif 7.5 <= r < 39.5:
                if (14.8 <= r <= 16.2 or 30.8 <= r <= 32.2) and h2(x, y, 947) < 42:
                    px[x, y] = PB.c("asphalt", 0)
                elif 23.0 <= r <= 24.0 and (int(math.atan2(v, max(0.1, u)) * 18.0) % 4 in (1, 2)):
                    px[x, y] = PB.c("coolwhite", 4)
            elif 39.5 <= r < 41.5:
                px[x, y] = PB.c("coolwhite", 3) if r < 40.5 else PB.c("white", 5)
            elif 41.5 <= r < 42.5:
                px[x, y] = PB.c("kuro", 0) if ((x + y) % 4 != 0) else PB.c("ink", 0)
            elif 42.5 <= r < 45.5:
                is_south = kind in ("sw", "se") and r >= 44.5 and v > u * 0.4
                px[x, y] = PB.c("concrete", 1) if is_south else _curb_block_col(x, y, top_edge=(r < 43.5))

    # Lock exact 1px active horizontal & vertical port border signatures (100% disjoint: u=0,v=2..45 and u=2..45,v=0)
    x_port = 47 if kind in ("nw", "sw") else 0
    y_port = 47 if kind in ("nw", "ne") else 0
    _paint_h_port_col(px, x_port, 0)
    _paint_v_port_row(px, y_port, 0)

    # Subtle yellow corner sensor cap on inner curb apex
    ix = 44 if kind in ("nw", "sw") else 3
    iy = 44 if kind in ("nw", "ne") else 3
    px[ix, iy] = PB.c("yellow", 4)
    px[ix + (-1 if ix > 24 else 1), iy] = PB.c("yellow", 3)
    return im


def build_course_straight_h() -> Image.Image:
    """16x48 (1x3) Repeatable horizontal 2-tile (32px clear) straight course module."""
    im = Image.new("RGBA", (16, 48))
    px = im.load()
    for y in range(48):
        for x in range(16):
            px[x, y] = compound_asphalt_px(x, y)
    for x in range(16):
        _paint_h_port_col(px, x, 0)
        if 5 <= x <= 10:
            px[x, 23] = PB.c("coolwhite", 4)
            px[x, 24] = PB.c("steel", 5)
    px[8, 3] = PB.c("yellow", 3)
    return im


def build_course_straight_v() -> Image.Image:
    """48x16 (3x1) Repeatable vertical 2-tile (32px clear) straight course module."""
    im = Image.new("RGBA", (48, 16))
    px = im.load()
    for y in range(16):
        for x in range(48):
            px[x, y] = compound_asphalt_px(x, y)
    for y in range(16):
        _paint_v_port_row(px, y, 0)
        if 5 <= y <= 10:
            px[23, y] = PB.c("coolwhite", 4)
            px[24, y] = PB.c("steel", 5)
    px[3, 8] = PB.c("yellow", 3)
    return im


def build_course_start_v() -> Image.Image:
    """48x32 (3x2) Vertical Start/Finish stop-line & electronic sensor gate module."""
    im = Image.new("RGBA", (48, 32))
    px = im.load()
    for y in range(32):
        for x in range(48):
            px[x, y] = compound_asphalt_px(x, y)
    for y in range(32):
        _paint_v_port_row(px, y, 0)

    # Crisp white stop line (y=19..21 across x=8..39) + yellow/slate sensor bar (y=17)
    for x in range(8, 40):
        px[x, 19] = PB.c("coolwhite", 4)
        px[x, 20] = PB.c("white", 6)
        px[x, 21] = PB.c("coolwhite", 3)
        if x % 3 != 0:
            px[x, 17] = PB.c("yellow", 3) if (x % 6 == 1) else PB.c("kuro", 0)

    # Southbound start arrow (y=6..14, x=21..26) pointing down toward stop line
    for y in range(6, 14):
        px[23, y] = PB.c("white", 5)
        px[24, y] = PB.c("coolwhite", 4)
    for d in range(1, 4):
        px[23 - d, 13 - d] = PB.c("coolwhite", 4)
        px[24 + d, 13 - d] = PB.c("coolwhite", 4)
    px[23, 14] = px[24, 14] = PB.c("white", 6)

    # Electronic timing sensor boxes mounted on West & East curbs (y=18..21)
    for sx in (2, 43):
        for sy in range(18, 22):
            px[sx, sy] = PB.c("steel", 5)
            px[sx + 1, sy] = PB.c("blue", 4) if sy in (19, 20) else PB.c("kuro", 0)
    return im


def main() -> None:
    specs = [
        ("mc-prop-kr-bus-platform-canopy.png", build_bus_platform_canopy(), False, 0.0, 22, 3.0),
        ("mc-prop-kr-carwash-tunnel.png", build_carwash_tunnel(), False, 0.0, 26, 3.0),
        ("mc-prop-kr-compound-asphalt.png", build_compound_asphalt(), True, 0.0, 6, 3.0),
        ("mc-prop-kr-schoolyard-sand.png", build_schoolyard_sand(), True, 8.0, 6, 2.5),
        ("mc-prop-kr-course-tpark.png", build_course_tpark(), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-scurve.png", build_course_scurve(), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-corner-nw.png", build_course_corner("nw"), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-corner-ne.png", build_course_corner("ne"), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-corner-sw.png", build_course_corner("sw"), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-corner-se.png", build_course_corner("se"), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-straight-h.png", build_course_straight_h(), False, 0.0, 12, 2.5),
        ("mc-prop-kr-course-straight-v.png", build_course_straight_v(), False, 0.0, 12, 2.5),
        ("mc-prop-kr-course-start-v.png", build_course_start_v(), False, 0.0, 14, 2.5),
    ]
    for fn, im, low_c, max_b, min_cols, max_wy in specs:
        rep = save_and_verify(im, fn, terrain_low_contrast=low_c, max_bias=max_b)
        assert rep.unique_colors >= min_cols, f"{fn}: unique_colors={rep.unique_colors} < {min_cols}"
        _, wy_pct = color_temp_stats(im)
        assert wy_pct <= max_wy, f"{fn}: warmY={wy_pct:.2f}% > {max_wy:.2f}%"
    print(f"Summary: {len(specs)}/{len(specs)} Worker L compound grounds, driving course & platform props PASSED!")


if __name__ == "__main__":
    main()
