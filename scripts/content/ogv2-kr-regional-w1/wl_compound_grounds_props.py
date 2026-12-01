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
    """64x48 (4x3) Korean driving-test T-parking (직각주차) course surface.

    Outer 3px perimeter matches `compound-asphalt` seamlessly. Inside:
      - Horizontal approach/exit corridor (y=8..20, x=3..60)
      - Vertical reverse T-parking pocket (x=23..40, y=20..40)
      - Concrete curb throat corners & border curbs, black rubber pressure-sensor strips,
        crisp white T-border lines, and subtle amber/yellow sensor corner ticks (warmY <= 2.5%).
    """
    im = Image.new("RGBA", (64, 48))
    px = im.load()
    for y in range(48):
        for x in range(64):
            px[x, y] = compound_asphalt_px(x, y)

    # 1) Subtle dark tire steering/reverse wear arcs inside the T-maneuver zone
    for x in range(12, 48):
        for y in range(11, 38):
            # Reverse right-turn arc from horizontal lane (x=38..46, y=13..16) into bay (x=27..36, y=22..35)
            d1 = math.hypot(x - 42.0, y - 25.0)
            if 9.2 <= d1 <= 11.4 and x <= 42 and y <= 26:
                if h2(x, y, 811) < 60:
                    px[x, y] = PB.c("asphalt", 0)
            if x in (27, 28, 35, 36) and 23 <= y <= 36 and h2(x, y, 823) < 55:
                px[x, y] = PB.c("asphalt", 0)

    # 2) North continuous precast concrete curb wall (x=4..59, y=4..6)
    for y in range(4, 7):
        for x in range(4, 60):
            if y == 6:
                px[x, y] = PB.c("concrete", 1)
            else:
                px[x, y] = _curb_block_col(x, y, top_edge=(y == 4), left_edge=(x == 4))
    # North black pressure-sensor hose (y=7) + crisp 2px white course line (y=8..9)
    for x in range(3, 61):
        px[x, 7] = PB.c("kuro", 0) if (x % 4 != 0) else PB.c("ink", 0)
        if 4 <= x <= 59:
            px[x, 8] = PB.c("white", 5) if (x % 6 != 0) else PB.c("coolwhite", 5)
            px[x, 9] = PB.c("coolwhite", 3)

    # 3) Left & Right T-throat concrete curb L-islands + pocket side/rear curbs
    # Left curb L-arm: horizontal x=4..20, y=23..25 + vertical x=18..20, y=23..43
    # Right curb L-arm: horizontal x=43..59, y=23..25 + vertical x=43..45, y=23..43
    # Rear pocket curb: x=18..45, y=42..44
    for y in range(23, 45):
        for x in range(4, 60):
            in_left_h = (4 <= x <= 20) and (23 <= y <= 25)
            in_left_v = (18 <= x <= 20) and (23 <= y <= 44)
            in_right_h = (43 <= x <= 59) and (23 <= y <= 25)
            in_right_v = (43 <= x <= 45) and (23 <= y <= 44)
            in_rear = (18 <= x <= 45) and (42 <= y <= 44)
            if in_left_h or in_left_v or in_right_h or in_right_v or in_rear:
                is_south_face = (
                    (in_left_h and y == 25 and x < 18)
                    or (in_right_h and y == 25 and x > 45)
                    or (y == 44 and 18 <= x <= 45)
                )
                is_top = (y == 23 and (x <= 20 or x >= 43)) or (y == 42 and 21 <= x <= 42)
                px[x, y] = PB.c("concrete", 1) if is_south_face else _curb_block_col(x, y, top_edge=is_top)

    # 4) Black sensor hose + crisp 2px white T-parking confirmation lines along throat & pocket
    # Left horizontal shoulder: white line y=20..21 (x=4..23), black sensor y=22 (x=4..21)
    for x in range(4, 22):
        px[x, 22] = PB.c("kuro", 0)
    for x in range(4, 24):
        px[x, 20] = PB.c("coolwhite", 3)
        px[x, 21] = PB.c("white", 5)

    # Right horizontal shoulder: white line y=20..21 (x=40..59), black sensor y=22 (x=42..59)
    for x in range(42, 60):
        px[x, 22] = PB.c("kuro", 0)
    for x in range(40, 60):
        px[x, 20] = PB.c("coolwhite", 3)
        px[x, 21] = PB.c("white", 5)

    # Left pocket vertical wall: black sensor x=21 (y=22..41), white line x=22..23 (y=20..39)
    for y in range(22, 42):
        px[21, y] = PB.c("kuro", 0)
    for y in range(20, 40):
        px[22, y] = PB.c("white", 5)
        px[23, y] = PB.c("coolwhite", 3)

    # Right pocket vertical wall: black sensor x=42 (y=22..41), white line x=40..41 (y=20..39)
    for y in range(22, 42):
        px[42, y] = PB.c("kuro", 0)
    for y in range(20, 40):
        px[41, y] = PB.c("white", 5)
        px[40, y] = PB.c("coolwhite", 3)

    # Pocket rear wall: black sensor y=41 (x=21..42), white rear border y=39..40 (x=22..41)
    for x in range(21, 43):
        px[x, 41] = PB.c("kuro", 0)
    for x in range(22, 42):
        px[x, 40] = PB.c("white", 5)
        px[x, 39] = PB.c("coolwhite", 3)

    # Dashed confirmation sensor line ("주차 확인선") inside rear of pocket at y=35 (x=25..38)
    for x in range(25, 39):
        if (x - 25) % 4 != 3:
            px[x, 35] = PB.c("coolwhite", 4)

    # Crisp white approach arrow on left corridor (x=8..14, y=14..15)
    for x in range(8, 14):
        px[x, 14] = PB.c("coolwhite", 4)
        px[x, 15] = PB.c("steel", 5)
    px[12, 13] = PB.c("coolwhite", 4)
    px[12, 16] = PB.c("coolwhite", 4)
    px[14, 14] = PB.c("white", 6)

    # 5) Subtle amber/yellow sensor corner ticks at the 2 critical T-throat corners & rear corners
    # Kept compact (~26 pixels out of 3072 = 0.85% warmY <= 2.5%!)
    throat_ticks = [
        # Left T-throat corner sensor cap
        (19, 23), (20, 23), (20, 24), (21, 22), (20, 22), (19, 22), (21, 23),
        # Right T-throat corner sensor cap
        (43, 23), (44, 23), (43, 24), (42, 22), (43, 22), (44, 22), (42, 23),
        # Rear corner sensor ticks
        (21, 40), (22, 41), (42, 40), (41, 41),
    ]
    for idx, (tx, ty) in enumerate(throat_ticks):
        px[tx, ty] = PB.c("yellow", 4 if (idx % 2 == 0) else 3)
    # Subtle muted ochre anti-alias edge beside corner ticks (wood[4] is non-WY!)
    for tx, ty in ((18, 23), (20, 25), (45, 23), (43, 25)):
        px[tx, ty] = PB.c("wood", 4)

    return im


def _scurve_signed_dist(px_x: float, px_y: float) -> tuple[float, float]:
    """Signed distance (d, s_progress) from the analytical reverse-arc S-curve centerline.

    Geometry on 64x48:
      - Straight entry segment: (4.0, 14.0) -> (16.5, 14.0)
      - Arc 1 around C1=(16.5, 30.6), R=16.6 from angle -90 deg to tangent point (31.5, 23.5)
      - Arc 2 around C2=(46.5, 16.4), R=16.6 from (31.5, 23.5) to angle +90 deg at (46.5, 33.0)
      - Straight exit segment: (46.5, 33.0) -> (59.0, 33.0)
    Returns (unsigned_dist_to_centerline, signed_side) where signed_side < 0 is north/right-of-C2,
    signed_side > 0 is south/inside-C1.
    """
    # Sample dense polyline along exact analytical S-curve (fast & exact for 64x48)
    return _SCURVE_LUT[int(px_y)][int(px_x)]


def _build_scurve_lut() -> list[list[tuple[float, float]]]:
    pts: list[tuple[float, float, float, float]] = []
    # 1) Left straight lead-in: x=3.5..16.5, y=14.0, normal=(0, 1)
    for i in range(27):
        x = 3.5 + 13.0 * (i / 26.0)
        pts.append((x, 14.0, 0.0, 1.0))
    # 2) Arc 1: center (16.5, 30.6), R=16.6, theta from -pi/2 to atan2(23.5-30.6, 31.5-16.5)
    th_end = math.atan2(23.5 - 30.6, 31.5 - 16.5)  # -0.4421 rad (-25.3 deg)
    for i in range(1, 36):
        th = -0.5 * math.pi + (th_end + 0.5 * math.pi) * (i / 35.0)
        cx, cy = 16.5 + 16.6 * math.cos(th), 30.6 + 16.6 * math.sin(th)
        # Inward normal toward C1 (south/left): (-cos(th), -sin(th))
        pts.append((cx, cy, -math.cos(th), -math.sin(th)))
    # 3) Arc 2: center (46.5, 16.4), R=16.6, theta from pi + th_end to +pi/2
    th2_start = math.pi + th_end  # 2.6995 rad (+154.7 deg)
    for i in range(1, 36):
        th = th2_start + (0.5 * math.pi - th2_start) * (i / 35.0)
        cx, cy = 46.5 + 16.6 * math.cos(th), 16.4 + 16.6 * math.sin(th)
        # Keep continuous normal pointing south-west / left of travel: (cos(th), sin(th))
        pts.append((cx, cy, math.cos(th), math.sin(th)))
    # 4) Right straight lead-out: x=46.5..59.5, y=33.0, normal=(0, 1)
    for i in range(1, 27):
        x = 46.5 + 13.0 * (i / 26.0)
        pts.append((x, 33.0, 0.0, 1.0))

    lut: list[list[tuple[float, float]]] = []
    for y in range(48):
        row: list[tuple[float, float]] = []
        py = y + 0.5
        for x in range(64):
            px = x + 0.5
            best_d2 = 1e9
            best_sign = 1.0
            for cx, cy, nx, ny in pts:
                dx = px - cx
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
    """64x48 (4x3) Korean driving-test S-curve (S자·굴절코스) surface.

    Outer perimeter matches `compound-asphalt` seamlessly. Inside:
      - Sweeping reverse-arc S-curve driving corridor (width ~12px)
      - Inner & outer precast concrete curb islands framing the S-bends
      - Continuous black sensor hoses + crisp white curved lane lines + subtle yellow sensor markers.
    """
    im = Image.new("RGBA", (64, 48))
    px = im.load()
    for y in range(48):
        for x in range(64):
            px[x, y] = compound_asphalt_px(x, y)

    # Render S-curve corridor, white lines, black sensor strips, and inner/outer concrete curb islands
    # Keep 3px outer border (x<3, x>60, y<3, y>44) untouched compound_asphalt!
    for y in range(3, 45):
        for x in range(3, 61):
            dist, side = _scurve_signed_dist(x, y)

            # Open entry mouth at top-left (x=3..5, y=8..19) & exit mouth at bottom-right (x=58..60, y=27..38)
            in_entry_mouth = x <= 4 and 8 <= y <= 19
            in_exit_mouth = x >= 59 and 27 <= y <= 38
            if in_entry_mouth or in_exit_mouth:
                if 5.2 <= dist <= 6.5:
                    px[x, y] = PB.c("coolwhite", 4)
                continue

            if dist <= 5.1:
                # Driving corridor asphalt + subtle twin S-shaped tire wear tracks at dist ~ 2.3
                if 1.8 <= dist <= 2.9 and h2(x, y, 937) < 52:
                    px[x, y] = PB.c("asphalt", 0)
            elif dist <= 6.55:
                # Crisp 1.5px white curved S-course confirmation line
                px[x, y] = PB.c("white", 5) if dist <= 5.95 else PB.c("coolwhite", 3)
            elif dist <= 7.65:
                # Continuous black rubber pressure-sensor hose hugging curb base
                px[x, y] = PB.c("kuro", 0) if ((x + y) % 3 != 0) else PB.c("ink", 0)
            elif dist <= 10.4:
                # Raised 3/4 precast concrete curb wall
                is_south_lip = dist > 9.5 and side > 0 and not (5 <= x <= 25 and 22 <= y <= 40)
                is_top_bevel = 7.65 < dist <= 8.55 and side < 0
                if is_south_lip:
                    px[x, y] = PB.c("concrete", 1)
                else:
                    px[x, y] = _curb_block_col(x, y, top_edge=is_top_bevel)
            else:
                # Contiguous D-shaped inner concrete curb islands tucked directly behind both S-bends!
                # Bottom-Left Island (side > 0, x=5..26, y=22..41) & Top-Right Island (side < 0, x=37..58, y=6..25)
                in_bl_island = side > 0 and 5 <= x <= 26 and 22 <= y <= 41 and (x - 5 + 41 - y) >= 3
                in_tr_island = side < 0 and 37 <= x <= 58 and 6 <= y <= 25 and (58 - x + y - 6) >= 3
                if in_bl_island or in_tr_island:
                    on_outer_rim = (
                        (in_bl_island and (x in (5, 6) or y in (40, 41) or (x - 5 + 41 - y) in (3, 4)))
                        or (in_tr_island and (x in (57, 58) or y in (6, 7) or (58 - x + y - 6) in (3, 4)))
                    )
                    if in_bl_island and y == 41:
                        px[x, y] = PB.c("concrete", 1)
                    elif on_outer_rim:
                        px[x, y] = _curb_block_col(x, y, top_edge=(in_tr_island and y == 6))
                    else:
                        n_isl = h2(x // 2, y // 2, 953)
                        if (x + y) % 9 == 0:
                            px[x, y] = PB.c("pavement", 2)
                        else:
                            px[x, y] = PB.c("concrete", 2 if n_isl < 45 else 3)

    # Crisp white entry & exit guide arrows inside the S-corridor
    # Top-left entry arrow (-> at x=7..12, y=14)
    for x in range(7, 12):
        px[x, 14] = PB.c("coolwhite", 4)
    px[10, 13] = PB.c("coolwhite", 4)
    px[10, 15] = PB.c("coolwhite", 4)
    px[12, 14] = PB.c("white", 6)

    # Bottom-right exit arrow (-> at x=51..56, y=33)
    for x in range(51, 56):
        px[x, 33] = PB.c("coolwhite", 4)
    px[54, 32] = PB.c("coolwhite", 4)
    px[54, 34] = PB.c("coolwhite", 4)
    px[56, 33] = PB.c("white", 6)

    # Subtle yellow/amber sensor markers at entry, apexes, inflection, and exit (~24 px = 0.78% warmY <= 2.5%!)
    sensor_markers = [
        # Entry curb sensor markers (top-left)
        (6, 6), (7, 6), (6, 21), (7, 21),
        # First bend inner/outer apex sensor markers
        (24, 24), (25, 25), (27, 9), (28, 9),
        # Center inflection sensor markers
        (25, 28), (38, 19),
        # Second bend inner/outer apex sensor markers
        (38, 22), (39, 23), (35, 38), (36, 38),
        # Exit curb sensor markers (bottom-right)
        (56, 25), (57, 25), (56, 40), (57, 40),
    ]
    for idx, (sx, sy) in enumerate(sensor_markers):
        px[sx, sy] = PB.c("yellow", 4 if (idx % 2 == 0) else 3)
        if sx + 1 < 60 and idx % 3 == 0:
            px[sx + 1, sy] = PB.c("wood", 4)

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
