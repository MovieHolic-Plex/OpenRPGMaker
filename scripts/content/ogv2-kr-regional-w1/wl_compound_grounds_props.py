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

    Periodic on (32, 16) at seam boundaries with subtle (32, 32) interior grain so both
    32x32 `compound-asphalt` and 64x48 `course-*` tiles match seamlessly on any 16px grid!
    Uses 7 distinct cool dark slate/asphalt colors (L = 24.6..41.7, span = 17.1 <= 20.0).
    """
    xm = x % 32
    ym = y % 32
    ym16 = y % 16

    # Subtle sealed bitumen roller seam near mid-tile (kept off outer 0/15 edges for clean border match)
    is_h_joint = ym == 15 and xm not in (0, 31)
    is_v_joint = (xm == 9 and 2 <= ym <= 14) or (xm == 25 and 17 <= ym <= 29)

    if is_h_joint:
        n_j = h2(xm, ym, 911)
        if n_j < 45:
            return PB.c("kuro", 1)
        return PB.c("asphalt", 1)
    if is_v_joint:
        n_v = h2(xm, ym, 919)
        return PB.c("kuro", 1) if n_v < 30 else PB.c("asphalt", 1)

    # At outer 16px boundary ring (ym16 in (0, 15) or xm in (0, 31)), use strictly (32, 16)-periodic grain
    # so 64x48 (3x16 tall) and 32x32 (2x16 tall) tiles match pixel-for-pixel at every edge.
    gy = ym16 // 2 if ym16 in (0, 1, 14, 15) else ym // 2
    n_coarse = h2(xm // 2, gy, 733)
    n_fine = h2(xm, ym16 if ym16 in (0, 1, 14, 15) else ym, 757)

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

    # Subtle crushed-granite mineral fleck (sparse so adj_oklab_dl stays ~1.8 <= 3.2)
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
    """3/4 precast Korean driving-course granite/concrete curb block shading."""
    if (x + y // 2) % 7 == 0:
        return PB.c("pavement", 2)
    if top_edge:
        return PB.c("concrete", 5) if ((x + y) % 3 != 0) else PB.c("coolwhite", 3)
    if left_edge:
        return PB.c("concrete", 4)
    n = h2(x, y, 613)
    if n < 35:
        return PB.c("concrete", 3)
    if n < 75:
        return PB.c("pavement", 4)
    return PB.c("concrete", 2)


def build_course_tpark() -> Image.Image:
    """96x80 (6x5) Korean driving-test T-parking (직각주차) course guaranteeing >= 2 tiles (32px) per lane!

    Geometry:
      - Horizontal approach/exit lane: y=8..39 (32px = exact 2 full tiles clear asphalt!)
      - Vertical T-parking pocket: x=32..63 (32px = exact 2 full tiles clear width!) x y=40..72
      - Surrounded by crisp 2px white sensor lines, 1px black rubber sensor hoses, and concrete curbs.
    """
    im = Image.new("RGBA", (96, 80))
    px = im.load()
    for y in range(80):
        for x in range(96):
            px[x, y] = compound_asphalt_px(x, y)

    # 1) Subtle steering/reverse tire-wear arcs inside the 2-tile T-maneuver zone
    for x in range(20, 76):
        for y in range(14, 70):
            d1 = math.hypot(x - 66.0, y - 42.0)
            if 18.0 <= d1 <= 22.0 and x <= 66 and y <= 44 and h2(x, y, 811) < 55:
                px[x, y] = PB.c("asphalt", 0)
            if x in (38, 39, 56, 57) and 42 <= y <= 68 and h2(x, y, 823) < 55:
                px[x, y] = PB.c("asphalt", 0)

    # 2) North precast concrete curb wall (x=4..91, y=2..4) + sensor hose (y=5) + white line (y=6..7)
    for y in range(2, 5):
        for x in range(4, 92):
            px[x, y] = PB.c("concrete", 1) if y == 4 else _curb_block_col(x, y, top_edge=(y == 2), left_edge=(x == 4))
    for x in range(4, 92):
        px[x, 5] = PB.c("kuro", 0) if (x % 4 != 0) else PB.c("ink", 0)
        px[x, 6] = PB.c("white", 5) if (x % 8 != 0) else PB.c("coolwhite", 5)
        px[x, 7] = PB.c("coolwhite", 3)

    # 3) Left & Right T-throat concrete curb L-islands + pocket side/rear curbs
    # Clear pocket is x=32..63 (exact 2 middle tile columns dx=2,3!), clear lane is y=8..39 (exact 2 rows!)
    for y in range(43, 78):
        for x in range(4, 92):
            in_left_h = (4 <= x <= 28) and (43 <= y <= 45)
            in_left_v = (26 <= x <= 28) and (43 <= y <= 77)
            in_right_h = (67 <= x <= 91) and (43 <= y <= 45)
            in_right_v = (67 <= x <= 69) and (43 <= y <= 77)
            in_rear = (26 <= x <= 69) and (75 <= y <= 77)
            if in_left_h or in_left_v or in_right_h or in_right_v or in_rear:
                is_south_face = (
                    (in_left_h and y == 45 and x < 26)
                    or (in_right_h and y == 45 and x > 69)
                    or (y == 77 and 26 <= x <= 69)
                )
                is_top = (y == 43 and (x <= 28 or x >= 67)) or (y == 75 and 29 <= x <= 66)
                px[x, y] = PB.c("concrete", 1) if is_south_face else _curb_block_col(x, y, top_edge=is_top)

    # 4) Black sensor hoses + crisp 2px white T-parking confirmation lines framing exact 32px channels
    for x in range(4, 30):
        px[x, 42] = PB.c("kuro", 0)
    for x in range(4, 32):
        px[x, 40] = PB.c("coolwhite", 3)
        px[x, 41] = PB.c("white", 5)

    for x in range(66, 92):
        px[x, 42] = PB.c("kuro", 0)
    for x in range(64, 92):
        px[x, 40] = PB.c("coolwhite", 3)
        px[x, 41] = PB.c("white", 5)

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

    # Dashed rear confirmation line ("확인선") at y=66 (x=35..60)
    for x in range(35, 61):
        if (x - 35) % 5 != 4:
            px[x, 66] = PB.c("coolwhite", 4)

    # Crisp white approach & exit arrows inside 32px horizontal lane (y=22..25)
    for ax in (10, 76):
        for x in range(ax, ax + 8):
            px[x, 23] = PB.c("coolwhite", 4)
            px[x, 24] = PB.c("steel", 5)
        px[ax + 5, 21] = PB.c("coolwhite", 4)
        px[ax + 6, 22] = PB.c("coolwhite", 4)
        px[ax + 6, 25] = PB.c("coolwhite", 4)
        px[ax + 5, 26] = PB.c("coolwhite", 4)
        px[ax + 8, 23] = PB.c("white", 6)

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
    """Analytical S-curve LUT on 96x64 (6x4) with centerline shifting y=22 -> y=42 (full 32px = 2-tile lane!)."""
    pts: list[tuple[float, float, float, float]] = []
    steps = 96 * 8
    for i in range(steps):
        x = 3.0 + 89.0 * (i / (steps - 1))
        # Smooth cosine S-curve from y=22.0 (left) to y=42.0 (right) across x=14..82
        t = max(0.0, min(1.0, (x - 14.0) / 68.0))
        y = 22.0 + 20.0 * (0.5 - 0.5 * math.cos(math.pi * t))
        dy_dx = (20.0 * 0.5 * math.pi / 68.0) * math.sin(math.pi * t) if 0.0 < t < 1.0 else 0.0
        inv_len = 1.0 / math.hypot(1.0, dy_dx)
        # Unit normal pointing south-west (+y): (-dy_dx, 1.0) * inv_len
        pts.append((x, y, -dy_dx * inv_len, 1.0 * inv_len))

    lut: list[list[tuple[float, float]]] = []
    for y in range(64):
        row: list[tuple[float, float]] = []
        py = y + 0.5
        for x in range(96):
            px_f = x + 0.5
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


def _scurve_signed_dist(px_x: float, px_y: float) -> tuple[float, float]:
    return _SCURVE_LUT[int(px_y)][int(px_x)]


def build_course_scurve() -> Image.Image:
    """96x64 (6x4) Korean driving-test S-curve course guaranteeing >= 2 tiles (32px, half-width 16px) clear lane!"""
    im = Image.new("RGBA", (96, 64))
    px = im.load()
    for y in range(64):
        for x in range(96):
            px[x, y] = compound_asphalt_px(x, y)

    clear_per_col = [0] * 96
    for y in range(2, 62):
        for x in range(3, 93):
            dist, side = _scurve_signed_dist(x, y)

            in_entry_mouth = x <= 4 and 6 <= y <= 38
            in_exit_mouth = x >= 91 and 26 <= y <= 58
            if in_entry_mouth or in_exit_mouth:
                if dist <= 16.05:
                    clear_per_col[x] += 1
                elif dist <= 17.75:
                    px[x, y] = PB.c("coolwhite", 4)
                continue

            if dist <= 16.05:
                # Guaranteed >= 32px (2-tile!) clear asphalt corridor + twin tire tracks at dist ~ 7.5
                clear_per_col[x] += 1
                if 6.8 <= dist <= 8.4 and h2(x, y, 937) < 50:
                    px[x, y] = PB.c("asphalt", 0)
            elif dist <= 17.75:
                # Crisp 2px white S-curve line
                px[x, y] = PB.c("white", 5) if dist <= 16.9 else PB.c("coolwhite", 3)
            elif dist <= 18.95:
                # Continuous black rubber sensor hose
                px[x, y] = PB.c("kuro", 0) if ((x + y) % 3 != 0) else PB.c("ink", 0)
            elif dist <= 22.0:
                is_south_lip = dist > 21.0 and side > 0 and not (5 <= x <= 38 and 41 <= y <= 60)
                is_top_bevel = 18.95 < dist <= 19.95 and side < 0
                px[x, y] = PB.c("concrete", 1) if is_south_lip else _curb_block_col(x, y, top_edge=is_top_bevel)
            else:
                in_bl_island = side > 0 and 5 <= x <= 38 and 41 <= y <= 60 and (x - 5 + 60 - y) >= 3
                in_tr_island = side < 0 and 57 <= x <= 90 and 3 <= y <= 22 and (90 - x + y - 3) >= 3
                if in_bl_island or in_tr_island:
                    on_outer_rim = (
                        (in_bl_island and (x in (5, 6) or y in (59, 60)))
                        or (in_tr_island and (x in (89, 90) or y in (3, 4)))
                    )
                    if in_bl_island and y == 60:
                        px[x, y] = PB.c("concrete", 1)
                    elif on_outer_rim:
                        px[x, y] = _curb_block_col(x, y, top_edge=(in_tr_island and y == 3))
                    else:
                        n_isl = h2(x // 2, y // 2, 953)
                        px[x, y] = PB.c("pavement", 2) if (x + y) % 9 == 0 else PB.c("concrete", 2 if n_isl < 45 else 3)

    for x in range(3, 93):
        assert clear_per_col[x] >= 32, f"S-curve clear corridor at x={x} is {clear_per_col[x]}px (< 32px)"

    # Entry & exit guide arrows inside the 32px corridor
    for x in range(8, 15):
        px[x, 22] = PB.c("coolwhite", 4)
    px[13, 20] = px[14, 21] = px[14, 23] = px[13, 24] = PB.c("coolwhite", 4)
    px[15, 22] = PB.c("white", 6)

    for x in range(80, 87):
        px[x, 42] = PB.c("coolwhite", 4)
    px[85, 40] = px[86, 41] = px[86, 43] = px[85, 44] = PB.c("coolwhite", 4)
    px[87, 42] = PB.c("white", 6)

    sensor_markers = [
        (7, 3), (8, 3), (7, 40), (8, 40),
        (36, 44), (37, 44), (58, 19), (59, 19),
        (87, 23), (88, 23), (87, 60), (88, 60),
    ]
    for idx, (sx, sy) in enumerate(sensor_markers):
        if 0 <= sx < 96 and 0 <= sy < 64:
            px[sx, sy] = PB.c("yellow", 4 if (idx % 2 == 0) else 3)

    return im


def main() -> None:
    specs = [
        ("mc-prop-kr-bus-platform-canopy.png", build_bus_platform_canopy(), False, 0.0, 22, 3.0),
        ("mc-prop-kr-carwash-tunnel.png", build_carwash_tunnel(), False, 0.0, 26, 3.0),
        ("mc-prop-kr-compound-asphalt.png", build_compound_asphalt(), True, 0.0, 6, 3.0),
        ("mc-prop-kr-schoolyard-sand.png", build_schoolyard_sand(), True, 8.0, 6, 2.5),
        ("mc-prop-kr-course-tpark.png", build_course_tpark(), False, 0.0, 14, 2.5),
        ("mc-prop-kr-course-scurve.png", build_course_scurve(), False, 0.0, 14, 2.5),
    ]
    for fn, im, low_c, max_b, min_cols, max_wy in specs:
        rep = save_and_verify(im, fn, terrain_low_contrast=low_c, max_bias=max_b)
        assert rep.unique_colors >= min_cols, f"{fn}: unique_colors={rep.unique_colors} < {min_cols}"
        _, wy_pct = color_temp_stats(im)
        assert wy_pct <= max_wy, f"{fn}: warmY={wy_pct:.2f}% > {max_wy:.2f}%"
    print("Summary: 6/6 Worker L compound grounds, driving course & platform props PASSED!")


if __name__ == "__main__":
    main()
