#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c16_b05.

Category: c16_hotel_gallery (현대미술관·화랑·갤러리 전시 작품 10종)
Palette : harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    lst = R[ramp]
    return lst[max(0, min(len(lst) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def checker(self, x0: int, y0: int, x1: int, y1: int, c0: RGBA, c1: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c0 if (x + y) % 2 == 0 else c1)

    def disc(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c16-art-oil-landscape (4x2 -> 64x32, Form-Class B)
# Museum-scale framed impressionist coastal landscape oil painting inside an
# ornate antique-gold frame with subtle picture spotlight & wall didactic card
# ---------------------------------------------------------------------------
def gen_art_oil_landscape() -> Canvas:
    cv = Canvas(64, 32)

    # Wall cast shadow behind ornate frame (top-left gallery light)
    cv.rect(4, 7, 56, 29, C("pavement", 1))
    cv.hline(5, 55, 30, C("pavement", 2))
    cv.vline(56, 8, 28, C("pavement", 2))

    # Ornate antique-gold outer frame (x=2..55, y=5..28)
    # 3/4 top frame molding ledge (2px visible thickness + spotlight glow)
    cv.hline(3, 54, 5, C("yellow", 3))
    cv.hline(17, 40, 5, C("yellow", 5))
    cv.hline(23, 34, 5, C("cream", 6))
    cv.px(2, 5, C("yellow", 1))
    cv.px(55, 5, C("yellow", 1))

    # Main carved gold frame body
    cv.rect(2, 6, 55, 28, C("yellow", 2))
    cv.box(2, 6, 55, 28, C("yellow", 0))
    cv.hline(3, 54, 6, C("yellow", 4))
    cv.vline(3, 6, 27, C("yellow", 4))
    cv.hline(3, 54, 27, C("yellow", 1))
    cv.vline(54, 7, 27, C("yellow", 1))

    # Gadrooned gold beading & baroque corner rosettes
    for x in range(6, 52, 3):
        cv.px(x, 6, C("yellow", 5) if 18 <= x <= 39 else C("yellow", 4))
        cv.px(x + 1, 6, C("orange", 3))
        cv.px(x, 27, C("yellow", 3))
        cv.px(x + 1, 27, C("yellow", 1))
    for y in range(9, 25, 3):
        cv.px(3, y, C("yellow", 5))
        cv.px(3, y + 1, C("orange", 3))
        cv.px(54, y, C("yellow", 3))
        cv.px(54, y + 1, C("yellow", 1))

    # Four ornate acanthus corner medallions
    corners = [(2, 5), (53, 5), (2, 26), (53, 26)]
    for cx, cy in corners:
        cv.rect(cx, cy, cx + 2, cy + 2, C("yellow", 1))
        cv.px(cx + 1, cy + 1, C("yellow", 5))
        cv.px(cx, cy + 1, C("yellow", 4))
        cv.px(cx + 1, cy, C("yellow", 4))
        cv.px(cx + 2, cy + 2, C("wood", 1))

    # Inner cream-linen museum slip liner (x=5..52, y=8..25)
    cv.box(4, 7, 53, 26, C("straw", 2))
    cv.box(5, 8, 52, 25, C("cream", 4))
    cv.hline(5, 52, 8, C("straw", 1))   # inner top overhang shade
    cv.vline(5, 8, 25, C("straw", 2))   # inner left rabbet shade
    cv.hline(6, 52, 25, C("cream", 6))  # inner bottom lit bevel
    cv.vline(52, 9, 25, C("cream", 5))  # inner right lit bevel

    # --- Impressionist Coastal Landscape Oil Canvas (x=6..51, y=9..24) ---
    # 1) Luminous sky with broken impressionist brushwork & golden sunset
    for y in range(9, 16):
        for x in range(6, 52):
            dist_sun = abs(x - 36) + abs(y - 13) * 2.2
            if dist_sun < 4.5:
                c = C("cream", 6)
            elif dist_sun < 8.0:
                c = C("yellow", 5) if (x + y) % 2 == 0 else C("cream", 5)
            elif dist_sun < 12.5:
                c = C("kinari", 5) if (x * 3 + y) % 3 != 0 else C("orange", 5)
            elif y <= 11:
                c = C("glass", 5) if (x + y) % 2 == 0 else C("blue", 5)
            elif y <= 13:
                c = C("glass", 6) if (x + y * 2) % 3 != 0 else C("kinari", 4)
            else:
                c = C("pink", 5) if (x + y) % 2 == 0 else C("cream", 5)
            cv.px(x, y, c)

    # Subtle spotlight brightness boost at upper-middle sky
    for x in range(23, 36):
        cv.px(x, 9, C("white", 6) if x % 2 == 0 else C("glass", 6))
    # Drifting rose-lavender horizon clouds
    for x, y in [(18, 11), (19, 11), (20, 11), (27, 10), (28, 10), (44, 11), (45, 11), (46, 12), (47, 12)]:
        cv.px(x, y, C("pink", 4))
    cv.px(36, 13, C("white", 6))  # sun core
    cv.px(37, 13, C("white", 6))

    # 2) Distant misty blue-violet coastal headland on horizon (y=14..15)
    for x in range(24, 49):
        h_top = 14 if (28 <= x <= 34 or 41 <= x <= 45) else 15
        for y in range(h_top, 16):
            cv.px(x, y, C("kawara", 5) if x < 38 else C("tile", 5))
    cv.hline(34, 39, 15, C("orange", 4))  # sunset horizon glow

    # 3) Shimmering Impressionist Sea (x=14..51, y=16..24)
    for y in range(16, 25):
        for x in range(14, 52):
            if y == 16:
                base = C("blue", 3) if (x % 3 != 0) else C("glass", 3)
            elif y <= 18:
                base = C("glass", 4) if (x + y) % 2 == 0 else C("blue", 4)
            elif y <= 21:
                base = C("teal", 3) if (x + y) % 3 == 0 else C("glass", 4)
            else:
                base = C("teal", 4) if (x + y) % 2 == 0 else C("glass", 5)
            cv.px(x, y, base)

    # Broken impasto sunset reflections dancing on the water (x=33..41)
    sun_strokes = [
        (35, 16, 38, C("yellow", 5)),
        (34, 17, 39, C("orange", 5)),
        (36, 18, 38, C("cream", 6)),
        (33, 19, 37, C("yellow", 4)),
        (35, 20, 40, C("orange", 4)),
        (34, 21, 38, C("yellow", 5)),
        (36, 22, 39, C("cream", 5)),
        (35, 23, 37, C("orange", 4)),
    ]
    for x0, y, x1, col in sun_strokes:
        for x in range(x0, x1 + 1):
            if (x + y) % 2 == 0 or x == (x0 + x1) // 2:
                cv.px(x, y, col)

    # Sparkling turquoise & cobalt wave strokes across sea
    for x, y, col in [
        (22, 17, C("blue", 2)), (23, 17, C("blue", 2)),
        (43, 17, C("blue", 2)), (44, 17, C("blue", 2)),
        (26, 19, C("glass", 6)), (27, 19, C("glass", 6)),
        (45, 20, C("glass", 5)), (46, 20, C("teal", 5)),
        (42, 22, C("blue", 3)), (43, 22, C("blue", 3)),
        (47, 23, C("glass", 6)), (48, 23, C("white", 6)),
    ]:
        cv.px(x, y, col)

    # Distant white sailboat on right horizon (x=45..47, y=12..16)
    cv.vline(46, 12, 15, C("white", 6))
    cv.vline(45, 13, 15, C("cream", 5))
    cv.px(47, 14, C("kinari", 4))
    cv.hline(45, 47, 16, C("wood", 2))
    cv.hline(45, 47, 17, C("glass", 6))

    # 4) Golden sandy cove beach & breaking white surf (x=13..31, y=20..24)
    beach_rows = [
        (20, 15, 20),
        (21, 14, 23),
        (22, 13, 26),
        (23, 12, 29),
        (24, 6, 32),
    ]
    for y, bx0, bx1 in beach_rows:
        for x in range(bx0, bx1 - 2):
            cv.px(x, y, C("cream", 4) if (x + y) % 2 == 0 else C("cedar", 5))
        # Foam surf line
        cv.px(bx1 - 2, y, C("cream", 6))
        cv.px(bx1 - 1, y, C("white", 6))
        cv.px(bx1, y, C("glass", 6))

    # 5) Rocky ochre coastal bluff & Mediterranean pine trees on left (x=6..20, y=10..24)
    cliff_profile = {
        13: 11, 14: 13, 15: 15, 16: 17, 17: 18, 18: 19,
        19: 19, 20: 18, 21: 17, 22: 16, 23: 15, 24: 13,
    }
    for y, max_x in cliff_profile.items():
        for x in range(6, max_x + 1):
            if x >= max_x - 1:
                c = C("orange", 4) if y < 19 else C("cedar", 4)  # sunlit cliff rim
            elif (x + y) % 3 == 0:
                c = C("cedar", 2)
            elif (x * 2 + y) % 2 == 0:
                c = C("cedar", 3)
            else:
                c = C("straw", 2)
            cv.px(x, y, c)

    # Windswept coastal pine canopy clusters atop the cliff (x=6..17, y=9..16)
    cv.vline(10, 12, 16, C("wood", 1))
    cv.vline(14, 13, 16, C("wood", 2))
    pine_clusters = [
        # (y, x0, x1, sun_x)
        (9, 8, 11, 10),
        (10, 7, 13, 11),
        (11, 6, 15, 13),
        (12, 6, 16, 14),
        (13, 6, 15, 13),
        (14, 6, 11, 10),
        (14, 13, 16, 15),
        (15, 6, 9, 8),
    ]
    for py, px0, px1, sun_x in pine_clusters:
        for px in range(px0, px1 + 1):
            if px >= sun_x:
                col = C("foliage", 5) if py <= 12 else C("foliage", 4)
            elif py <= 10:
                col = C("foliage", 3)
            elif (px + py) % 2 == 0:
                col = C("foliage", 2)
            else:
                col = C("foliage", 1)
            cv.px(px, py, col)

    # --- Overhead Brass Picture Spotlight Fixture (x=20..37, y=1..5) ---
    cv.rect(27, 1, 30, 2, C("yellow", 1))
    cv.hline(28, 29, 1, C("yellow", 3))
    cv.px(28, 3, C("yellow", 2))
    cv.px(29, 3, C("yellow", 1))
    # Sleek cylindrical brass lamp hood overhanging top center
    cv.hline(21, 36, 2, C("yellow", 1))
    cv.hline(20, 37, 3, C("yellow", 4))
    cv.hline(23, 34, 3, C("yellow", 5))
    cv.px(20, 3, C("yellow", 1))
    cv.px(37, 3, C("yellow", 1))
    cv.hline(20, 37, 4, C("yellow", 2))
    cv.hline(22, 35, 4, C("cream", 6))  # warm LED picture light aperture

    # --- Curatorial Museum Wall Placard beside Frame (x=58..62, y=21..26) ---
    cv.rect(59, 22, 62, 26, C("pavement", 2))  # 1px card shadow
    cv.rect(58, 21, 61, 25, C("white", 6))
    cv.hline(58, 61, 25, C("white", 4))
    cv.hline(59, 60, 22, C("kuro", 2))
    cv.hline(59, 60, 24, C("coolwhite", 2))

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c16-art-abstract-pop (3x2 -> 48x32, Form-Class B)
# Crisp museum gallery modern geometric color-field abstract painting in
# cobalt, ochre, and vermilion with thin white floating frame
# ---------------------------------------------------------------------------
def gen_art_abstract_pop() -> Canvas:
    cv = Canvas(48, 32)

    # Wall drop shadow (right & bottom)
    cv.rect(5, 4, 44, 29, C("pavement", 1))
    cv.hline(6, 44, 30, C("pavement", 2))
    cv.vline(45, 5, 29, C("pavement", 2))

    # Thin white museum floating frame (x=3..43, y=2..28)
    # 2px 3/4 top edge + crisp 1px front gallery white border
    cv.hline(3, 43, 2, C("coolwhite", 3))
    cv.hline(4, 42, 2, C("white", 6))
    cv.rect(3, 3, 43, 28, C("white", 6))
    cv.vline(3, 3, 28, C("coolwhite", 4))
    cv.vline(43, 3, 28, C("coolwhite", 3))
    cv.hline(3, 43, 28, C("coolwhite", 4))

    # 1px dark recessed float shadow-gap between white frame & stretched canvas
    cv.box(4, 4, 42, 27, C("kuro", 1))

    # Stretched modern canvas (x=5..41, y=5..26 -> 37x22 px)
    # Base warm archival ivory field with subtle canvas weave
    for y in range(5, 27):
        for x in range(5, 42):
            cv.px(x, y, C("cream", 6) if (x + y) % 3 != 0 else C("white", 5))

    # Field 1: Deep Cobalt-Ultramarine tall left block (x=5..16, y=5..17)
    for y in range(5, 18):
        for x in range(5, 17):
            if y == 5 or x == 5:
                c = C("blue", 4)  # top-left gallery light catch on pigment
            elif (x * 3 + y * 5) % 7 == 0:
                c = C("blue", 3)
            elif y >= 15:
                c = C("blue", 1)
            else:
                c = C("blue", 2)
            cv.px(x, y, c)

    # Field 2: Golden-Ochre lower-left & central architectural L-field
    for y in range(19, 27):
        for x in range(5, 25):
            c = C("yellow", 4) if (x + y) % 4 != 0 else C("orange", 4)
            if y == 19:
                c = C("yellow", 5)
            elif y == 26:
                c = C("yellow", 2)
            cv.px(x, y, c)
    for y in range(11, 20):
        for x in range(18, 25):
            cv.px(x, y, C("yellow", 3) if (x + y) % 3 != 0 else C("orange", 3))

    # Field 3: Bold Vermilion-Cadmium upper-right block (x=26..41, y=5..15)
    for y in range(5, 16):
        for x in range(26, 42):
            if y == 5:
                c = C("red", 4)
            elif (x + y * 2) % 5 == 0:
                c = C("orange", 3)
            elif y >= 14 or x == 41:
                c = C("red", 2)
            else:
                c = C("red", 3)
            cv.px(x, y, c)

    # Field 4: Deep Navy / Cobalt lower-right counter-block (x=26..41, y=17..26)
    for y in range(17, 27):
        for x in range(26, 42):
            c = C("navy", 2) if (x + y) % 3 != 0 else C("blue", 1)
            if x >= 36 and y >= 21:
                c = C("cream", 6)  # crisp ivory corner cutout
            cv.px(x, y, c)

    # Iconic Bauhaus / Ellsworth Kelly overlapping Vermilion & Cobalt geometric circle
    # Hand-stepped crisp 11x11 pixel circle centered at (17, 15): spans 2, 4, 5, 5, 5, 5, 5, 5, 5, 4, 2
    circle_spans = {
        10: 2, 11: 4, 12: 5, 13: 5, 14: 5, 15: 5, 16: 5, 17: 5, 18: 5, 19: 4, 20: 2,
    }
    for y, span in circle_spans.items():
        for x in range(17 - span, 17 + span + 1):
            dx = x - 17
            dy = y - 15
            if x <= 17:
                col = C("red", 4) if dx + dy < -1 else C("red", 3)
            else:
                col = C("blue", 4) if dy < 0 else C("blue", 3)
            cv.px(x, y, col)

    # Crisp charcoal constructivist grid lines & ochre accent bar
    cv.vline(25, 5, 26, C("kuro", 1))
    cv.hline(5, 11, 18, C("kuro", 1))
    cv.hline(26, 41, 16, C("kuro", 1))
    cv.vline(35, 17, 26, C("kuro", 1))
    cv.hline(26, 34, 20, C("yellow", 4))
    cv.hline(26, 34, 21, C("orange", 4))

    # Subtle canvas edge highlight along top inside float gap
    cv.hline(5, 16, 5, C("blue", 4))
    cv.hline(17, 24, 5, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c16-art-triptych (4x2 -> 64x32, Form-Class B)
# Three synchronized slim black-framed contemporary gallery art prints hung in
# a clean horizontal triptych with wall caption plaque
# ---------------------------------------------------------------------------
def gen_art_triptych() -> Canvas:
    cv = Canvas(64, 32)

    frames_x = [3, 23, 43]  # each 17px wide (x..x+16), y=3..25 (23px tall)

    # Continuous panoramic mountain/wave profile across gx = 0..36
    for idx, fx in enumerate(frames_x):
        # Wall drop shadow
        cv.rect(fx + 1, 5, fx + 17, 26, C("pavement", 1))
        cv.vline(fx + 17, 5, 26, C("pavement", 2))

        # Slim matte-black aluminum frame (fx..fx+16, y=3..25)
        cv.hline(fx, fx + 16, 3, C("kuro", 4))  # 1px 3/4 top metallic edge
        cv.px(fx + 16, 3, C("kuro", 2))
        cv.rect(fx, 4, fx + 16, 25, C("kuro", 1))
        cv.vline(fx, 4, 25, C("kuro", 2))
        cv.vline(fx + 16, 4, 25, C("kuro", 0))
        cv.hline(fx, fx + 16, 25, C("kuro", 0))

        # Wide archival museum white passe-partout mat (fx+1..fx+15, y=5..24)
        cv.rect(fx + 1, 5, fx + 15, 24, C("white", 6))
        cv.hline(fx + 1, fx + 15, 5, C("coolwhite", 4))  # top frame rabbet shadow
        cv.vline(fx + 1, 5, 24, C("white", 5))
        cv.hline(fx + 1, fx + 15, 24, C("white", 5))

        # Bevel-cut mat window opening (fx+3..fx+13 -> 11px, y=7..21 -> 15px)
        px0, py0 = fx + 3, 7
        cv.hline(px0 - 1, px0 + 10, py0 - 1, C("coolwhite", 3))
        cv.vline(px0 - 1, py0 - 1, py0 + 14, C("coolwhite", 4))

        # Panoramic synchronized monotone sumi-ink & stone lithograph across 3 panels
        for ly in range(15):
            for lx in range(11):
                gx = idx * 13 + lx  # continuous panoramic X across 0..36
                if ly <= 3:
                    col = C("ibushi", 7) if (lx + ly) % 3 != 0 else C("white", 5)
                elif ly <= 7:
                    col = C("ibushi", 6)
                else:
                    col = C("ibushi", 7)

                # Distant misty ridge sweeping smoothly across all 3 frames
                mist_y = int(round(6.6 - 2.4 * math.sin((gx - 4) * 0.15)))
                if mist_y <= ly <= 10:
                    col = C("ibushi", 5) if ly == mist_y else C("ibushi", 4)

                # Foreground dramatic sumi-ink mountain ridge
                fg_y = int(round(8.6 - 3.0 * math.sin((gx - 9) * 0.18)))
                if fg_y <= ly <= 10:
                    if ly == fg_y and gx < 22:
                        col = C("kuro", 3)
                    elif (gx + ly) % 3 == 0:
                        col = C("kuro", 2)
                    else:
                        col = C("kuro", 1)

                # Calm architectural water horizon & soft broken ink reflections (ly=11..14)
                if ly == 11:
                    col = C("kuro", 4)
                elif ly >= 12:
                    col = C("ibushi", 6) if ly % 2 == 0 else C("white", 5)
                    if fg_y <= 7 and ly == 12 and gx % 2 == 0:
                        col = C("ibushi", 4)
                    elif fg_y <= 6 and ly == 13 and (gx + 1) % 3 == 0:
                        col = C("ibushi", 5)

                cv.px(px0 + lx, py0 + ly, col)

        # Panel-specific fine curatorial focal motifs
        if idx == 0:
            # Left print: crisp 5x5 pixel charcoal lunar disc (spans 1, 2, 2, 2, 1)
            for dy, sp in [(-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1)]:
                for dx in range(-sp, sp + 1):
                    cv.px(px0 + 3 + dx, py0 + 3 + dy, C("kuro", 1))
            cv.px(px0 + 2, py0 + 2, C("kuro", 3))
        elif idx == 1:
            # Center print: minimalist dark monolith torii/pilings in calm water
            cv.vline(px0 + 4, py0 + 9, py0 + 12, C("kuro", 0))
            cv.vline(px0 + 7, py0 + 10, py0 + 12, C("kuro", 0))
            cv.px(px0 + 4, py0 + 13, C("kuro", 3))
            cv.px(px0 + 7, py0 + 13, C("kuro", 3))
        elif idx == 2:
            # Right print: minimalist ink birds + tiny vermilion artist seal stamp
            cv.px(px0 + 4, py0 + 3, C("kuro", 2))
            cv.px(px0 + 5, py0 + 4, C("kuro", 3))
            cv.px(px0 + 7, py0 + 2, C("kuro", 2))
            cv.px(px0 + 9, py0 + 13, C("red", 3))  # authentic red hanko print chop

    # Synchronized centered curatorial wall caption plaque (x=27..35, y=28..30)
    cv.rect(28, 29, 36, 30, C("pavement", 2))
    cv.rect(27, 28, 35, 30, C("white", 6))
    cv.hline(27, 35, 30, C("coolwhite", 4))
    cv.hline(28, 32, 29, C("kuro", 2))
    cv.px(34, 29, C("coolwhite", 2))

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c16-marble-bust-ped (2x3 -> 32x48, Form-Class C)
# Sculpted white classical marble portrait bust displayed atop a minimalist
# gallery-white square plinth with small brass title label
# ---------------------------------------------------------------------------
def gen_marble_bust_ped() -> Canvas:
    cv = Canvas(32, 48)

    # Right-bottom opaque floor grounding shadow
    cv.rect(8, 44, 28, 46, C("pavement", 1))
    cv.rect(26, 41, 28, 45, C("pavement", 1))
    cv.hline(9, 27, 46, C("pavement", 2))
    cv.vline(29, 42, 45, C("pavement", 2))

    # --- Minimalist Gallery-White Square Plinth (x=6..25, y=24..45) ---
    # 6px deep parallel 3/4 top plane (y=24..29)
    cv.hline(6, 25, 24, C("coolwhite", 1))
    cv.rect(7, 25, 24, 28, C("white", 6))
    cv.hline(7, 24, 25, C("white", 5))
    cv.vline(6, 24, 44, C("coolwhite", 1))
    cv.vline(25, 24, 44, C("coolwhite", 0))
    # Crisp 1px front bevel highlight + 1px overhang eave shadow
    cv.hline(7, 24, 29, C("white", 6))
    cv.hline(7, 24, 30, C("coolwhite", 3))

    # Vertical front face of plinth (y=31..43)
    for y in range(31, 44):
        for x in range(7, 25):
            if x <= 9:
                c = C("white", 6)
            elif x <= 19:
                c = C("white", 5)
            elif x <= 22:
                c = C("coolwhite", 4)
            else:
                c = C("coolwhite", 3)
            cv.px(x, y, c)

    # Recessed dark museum kickplate base (y=44..45)
    cv.rect(6, 44, 25, 45, C("kuro", 2))
    cv.hline(6, 25, 45, C("kuro", 0))

    # Small polished brass curatorial title label on plinth front (x=12..19, y=33..35)
    cv.rect(12, 33, 19, 35, C("yellow", 1))
    cv.rect(12, 33, 18, 34, C("yellow", 4))
    cv.hline(13, 16, 33, C("yellow", 5))
    cv.hline(13, 17, 34, C("yellow", 2))

    # Contact shadow of bust on the plinth's 6px top plane
    cv.rect(10, 26, 22, 28, C("coolwhite", 3))
    cv.hline(12, 21, 27, C("coolwhite", 2))

    # --- Classical White Carrara Marble Portrait Bust (y=3..27) ---
    # Turned circular marble socle foot (x=11..20, y=23..27)
    cv.hline(12, 19, 27, C("coolwhite", 0))
    cv.hline(11, 20, 26, C("coolwhite", 2))
    cv.hline(12, 17, 26, C("white", 5))
    cv.hline(12, 19, 25, C("coolwhite", 3))
    cv.hline(13, 16, 25, C("white", 6))
    cv.hline(13, 18, 24, C("coolwhite", 2))
    cv.hline(14, 16, 24, C("white", 5))

    # Draped classical Greco-Roman toga chest & shoulders (x=7..24, y=15..23)
    shoulder_span = {
        15: (10, 21),
        16: (8, 23),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (8, 23),
        21: (9, 22),
        22: (11, 20),
        23: (12, 19),
    }
    for y, (sx0, sx1) in shoulder_span.items():
        for x in range(sx0, sx1 + 1):
            if x == sx0:
                c = C("coolwhite", 1)
            elif x == sx1 or y == 23:
                c = C("coolwhite", 0)
            elif x <= 12:
                c = C("white", 6)
            elif x <= 17:
                c = C("white", 5)
            elif x <= 20:
                c = C("coolwhite", 4)
            else:
                c = C("coolwhite", 2)
            cv.px(x, y, c)

    # Smooth continuous Roman toga drapery folds sweeping diagonally across chest
    toga_folds = [
        # Fold 1 (upper collar sash from left shoulder to right chest)
        ((9, 16), (10, 16), (11, 17), (12, 17), (13, 18), (14, 18), (15, 18), (16, 19), (17, 19), (18, 19)),
        # Fold 2 (lower sculpted sash fold)
        ((8, 18), (9, 19), (10, 19), (11, 20), (12, 20), (13, 20), (14, 21), (15, 21), (16, 21), (17, 21)),
    ]
    for ridge in toga_folds:
        for rx, ry in ridge:
            cv.px(rx, ry, C("white", 6))
            if ry + 1 <= 22:
                cv.px(rx, ry + 1, C("coolwhite", 3) if rx < 16 else C("coolwhite", 2))

    # V-neckline & sculpted neck column (x=13..18, y=13..16)
    cv.rect(13, 13, 18, 15, C("white", 5))
    cv.vline(13, 13, 15, C("coolwhite", 1))
    cv.vline(14, 13, 16, C("white", 6))
    cv.vline(17, 13, 16, C("coolwhite", 3))
    cv.vline(18, 13, 15, C("coolwhite", 1))
    cv.hline(14, 17, 13, C("coolwhite", 2))  # chin cast shadow

    # Classical marble head & curly Roman hair crown (x=10..21, y=3..13)
    head_span = {
        3: (13, 18),
        4: (11, 20),
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),
        11: (12, 19),
        12: (13, 18),
    }
    for y, (hx0, hx1) in head_span.items():
        for x in range(hx0, hx1 + 1):
            if x == hx0 and y >= 7:
                c = C("coolwhite", 1)
            elif x == hx1:
                c = C("coolwhite", 0)
            elif x <= 14:
                c = C("white", 6)
            elif x <= 17:
                c = C("white", 5)
            else:
                c = C("coolwhite", 3)
            cv.px(x, y, c)

    # Sculpted curly marble hair locks & laurel crown texture (y=3..7 + sideburns)
    hair_curls = [
        (13, 3, C("white", 6)), (14, 3, C("coolwhite", 3)), (16, 3, C("white", 5)), (18, 3, C("coolwhite", 1)),
        (11, 4, C("white", 6)), (12, 4, C("white", 6)), (15, 4, C("coolwhite", 3)), (17, 4, C("white", 5)), (19, 4, C("coolwhite", 2)),
        (10, 5, C("coolwhite", 2)), (11, 5, C("white", 6)), (13, 5, C("coolwhite", 3)), (14, 5, C("white", 6)),
        (16, 5, C("coolwhite", 2)), (18, 5, C("coolwhite", 3)), (20, 5, C("coolwhite", 1)),
        (10, 6, C("coolwhite", 1)), (11, 6, C("white", 5)), (12, 6, C("coolwhite", 3)), (19, 6, C("coolwhite", 2)), (20, 6, C("coolwhite", 1)),
        (10, 7, C("coolwhite", 2)), (11, 7, C("coolwhite", 3)), (20, 7, C("coolwhite", 1)),
        (11, 8, C("coolwhite", 2)), (20, 8, C("coolwhite", 1)),
    ]
    for x, y, col in hair_curls:
        cv.px(x, y, col)

    # Serene classical facial features in subtle marble chiaroscuro
    cv.hline(13, 18, 7, C("white", 6))        # lit marble brow
    cv.px(13, 8, C("coolwhite", 2))           # left eye socket shade
    cv.px(14, 8, C("coolwhite", 3))
    cv.px(17, 8, C("coolwhite", 2))           # right eye socket shade
    cv.px(18, 8, C("coolwhite", 1))
    cv.vline(15, 7, 10, C("white", 6))        # straight classical nose bridge
    cv.px(16, 9, C("coolwhite", 3))           # nose side plane
    cv.px(16, 10, C("coolwhite", 2))          # under-nose shadow
    cv.hline(14, 17, 11, C("coolwhite", 3))   # serene sculpted mouth line
    cv.px(15, 12, C("white", 6))              # marble chin highlight
    cv.px(13, 12, C("coolwhite", 2))
    cv.px(18, 12, C("coolwhite", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c16-modern-metal-sc (2x3 -> 32x48, Form-Class C)
# Twisting abstract gleaming brass-and-steel ribbon sculpture mounted on a low
# charcoal museum gallery pedestal
# ---------------------------------------------------------------------------
def gen_modern_metal_sc() -> Canvas:
    cv = Canvas(32, 48)

    # Right-bottom floor grounding shadow
    cv.rect(7, 44, 29, 46, C("pavement", 1))
    cv.rect(27, 41, 29, 45, C("pavement", 1))
    cv.hline(8, 28, 46, C("pavement", 2))

    # --- Low Charcoal Museum Gallery Pedestal (x=5..26, y=31..45) ---
    # 6px deep parallel 3/4 top plane (y=31..36)
    cv.hline(5, 26, 31, C("kuro", 0))
    cv.rect(6, 32, 25, 35, C("kuro", 3))
    cv.hline(6, 25, 32, C("kuro", 4))
    # Sculpture cast shadow across pedestal top
    cv.rect(14, 33, 24, 35, C("kuro", 2))
    # Crisp 1px front bevel highlight
    cv.hline(6, 25, 36, C("kuro", 5))
    cv.vline(5, 31, 45, C("kuro", 0))
    cv.vline(26, 31, 45, C("kuro", 0))

    # Vertical dark charcoal front face (y=37..44)
    for y in range(37, 45):
        for x in range(6, 26):
            if y == 37:
                c = C("kuro", 1)
            elif x <= 17:
                c = C("kuro", 2)
            else:
                c = C("kuro", 1)
            cv.px(x, y, c)
    cv.hline(5, 26, 45, C("kuro", 0))

    # Brushed-steel curatorial plaque on charcoal pedestal (x=12..19, y=39..41)
    cv.rect(12, 39, 19, 41, C("kuro", 0))
    cv.rect(12, 39, 18, 40, C("steel", 5))
    cv.hline(13, 17, 40, C("steel", 3))

    # Circular dark-steel mounting base plate on plinth top (x=11..20, y=32..34)
    cv.hline(12, 19, 34, C("kuro", 0))
    cv.hline(11, 20, 33, C("steel", 2))
    cv.hline(12, 17, 33, C("steel", 4))
    cv.hline(13, 18, 32, C("steel", 3))

    # --- Twisting Abstract Brass & Mirror-Steel Mobius Ribbon Sculpture (y=2..33) ---
    # Back sweeping ribbon strand: Mirror-Chromed Stainless Steel (S-curve ascending)
    for t_i in range(160):
        t = t_i / 159.0
        y = 32.5 - t * 29.0
        # Sweeps right at bottom, left at middle, right-crest at top
        cx = 16.0 + 6.4 * math.sin(t * math.pi * 1.85 + 0.25)
        half_w = 2.1 + 0.7 * math.sin(t * math.pi)
        iy = int(round(y))
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = C("steel", 1)
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.35:
                    col = C("white", 6) if 0.22 < t < 0.85 else C("steel", 6)
                elif rel < 0.65:
                    col = C("steel", 5)
                else:
                    col = C("steel", 3)
            cv.px(x, iy, col)

    # Front counter-twisting ribbon strand: Gleaming Burnished Gold-Brass
    for t_i in range(160):
        t = t_i / 159.0
        y = 32.5 - t * 29.5
        # Counter-phase helix forming crisp Mobius figure-eight negative-space apertures!
        cx = 15.8 - 6.6 * math.sin(t * math.pi * 1.80 + 0.15)
        half_w = 2.0 + 0.8 * math.sin(t * math.pi * 1.2)
        iy = int(round(y))
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        # Let steel pass IN FRONT at lower crossing (t ~ 0.15..0.30), brass IN FRONT above!
        under_steel = 0.14 <= t <= 0.30
        for x in range(x0, x1 + 1):
            if under_steel and cv.get(x, iy) != CLEAR:
                continue
            if x == x0:
                col = C("yellow", 1)
            elif x == x1:
                col = C("wood", 1)
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.34:
                    col = C("cream", 6) if (0.35 < t < 0.55 or 0.75 < t < 0.92) else C("yellow", 5)
                elif rel < 0.68:
                    col = C("yellow", 4)
                else:
                    col = C("orange", 3)
            cv.px(x, iy, col)

    # Sculpted soaring finial crest & Mobius top fold (x=13..22, y=2..6)
    cv.hline(15, 19, 2, C("yellow", 2))
    cv.hline(14, 20, 3, C("yellow", 5))
    cv.px(16, 3, C("cream", 6))
    cv.px(17, 3, C("cream", 6))
    cv.px(14, 3, C("yellow", 1))
    cv.px(20, 3, C("steel", 2))

    # Crisp negative-space apertures inside UPPER loop (y=7..12) and LOWER loop (y=22..27)
    # while keeping the central diagonal brass-over-steel Mobius crossing (y=14..20) solid & continuous!
    for y in range(7, 13):
        for x in range(15, 18):
            if y in (7, 12) and x == 17:
                continue
            cv.px(x, y, CLEAR)
    for y in range(23, 28):
        for x in range(14, 18):
            if y == 23 and x in (14, 17):
                continue
            cv.px(x, y, CLEAR)

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c16-gallery-bench (4x2 -> 64x32, Form-Class A)
# Iconic modernist gallery viewing bench with tufted black leather seat
# cushion and sleek stainless-steel legs (Barcelona museum island bench)
# ---------------------------------------------------------------------------
def gen_gallery_bench() -> Canvas:
    cv = Canvas(64, 32)

    # Opaque floor grounding shadow under bench & offset right-bottom
    cv.rect(7, 26, 60, 29, C("pavement", 1))
    cv.hline(8, 59, 30, C("pavement", 2))
    cv.rect(57, 25, 61, 29, C("pavement", 2))

    # Rear stainless-steel legs (3/4 depth offset: recessed higher & darker, y=22..26)
    for rx in [11, 33, 51]:
        cv.vline(rx, 22, 26, C("steel", 1))
        cv.vline(rx + 1, 22, 26, C("steel", 3))
        cv.px(rx + 1, 26, C("kuro", 0))
    # Rear stainless stretcher crossbar
    cv.hline(12, 51, 24, C("steel", 2))

    # Front sleek brushed stainless-steel bar legs (y=22..29)
    for lx in [7, 30, 54]:
        cv.vline(lx, 22, 29, C("steel", 1))
        cv.vline(lx + 1, 22, 28, C("steel", 6))
        cv.vline(lx + 2, 22, 28, C("steel", 4))
        cv.vline(lx + 3, 22, 29, C("steel", 1))
        cv.hline(lx + 1, lx + 2, 29, C("kuro", 1))  # black floor glide pads

    # Sleek stainless-steel perimeter frame bar beneath leather cushion (x=4..59, y=21..22)
    cv.hline(4, 59, 21, C("steel", 5))
    cv.hline(8, 28, 21, C("steel", 6))
    cv.hline(34, 52, 21, C("steel", 6))
    cv.px(4, 21, C("steel", 2))
    cv.px(59, 21, C("steel", 1))
    cv.hline(4, 59, 22, C("steel", 2))
    cv.px(4, 22, C("steel", 1))
    cv.px(59, 22, C("steel", 0))

    # --- Form-Class A Deep 3/4 Top Seat Cushion (x=4..59, y=7..17 -> 11px top plane!) ---
    cv.rect(4, 7, 59, 20, C("kuro", 2))
    # Rounded 1px top corners
    cv.hline(5, 58, 7, C("kuro", 0))
    cv.vline(4, 8, 20, C("kuro", 0))
    cv.vline(59, 8, 20, C("kuro", 0))
    cv.px(4, 7, CLEAR)
    cv.px(59, 7, CLEAR)

    # 6 columns x 2 rows of plump square-tufted black aniline leather cushions
    seams_x = [13, 22, 31, 40, 49]
    seam_y = 12

    for row in range(2):
        cy0 = 8 if row == 0 else 13
        cy1 = 11 if row == 0 else 17
        col_bounds = [(5, 12), (14, 21), (23, 30), (32, 39), (41, 48), (50, 58)]
        for cx0, cx1 in col_bounds:
            for y in range(cy0, cy1 + 1):
                for x in range(cx0, cx1 + 1):
                    # Smooth pillowed leather sheen inside each tufted square
                    if y == cy0 and x <= cx1 - 2:
                        c = C("kuro", 4) if row == 0 else C("kuro", 3)
                    elif x == cx0 and y <= cy1 - 1:
                        c = C("kuro", 3)
                    elif y == cy1 or x == cx1:
                        c = C("kuro", 1)
                    else:
                        c = C("kuro", 3) if (x + y) % 4 == 0 else C("kuro", 2)
                    cv.px(x, y, c)
            # Subtle specular aniline leather glint at top-left of each puff
            cv.px(cx0 + 1, cy0, C("ibushi", 4))
            cv.px(cx0 + 2, cy0, C("kuro", 4))

    # Deep creased tuft welt seams across 3/4 top surface
    cv.hline(5, 58, seam_y, C("kuro", 1))
    for sx in seams_x:
        cv.vline(sx, 8, 20, C("kuro", 1))
        # Sunken leather button tuft at intersection + subtle button rim catchlight
        cv.px(sx, seam_y, C("kuro", 0))
        cv.px(sx - 1, seam_y, C("kuro", 0))
        cv.px(sx, seam_y - 1, C("kuro", 4))
        # Half-tuft perimeter dimples at back & front edge
        cv.px(sx, 8, C("kuro", 0))
        cv.px(sx, 17, C("kuro", 0))

    # Crisp 1px front leather piping edge (y=18) separating 11px top plane from front fascia!
    cv.hline(5, 58, 18, C("kuro", 4))
    for sx in seams_x:
        cv.px(sx, 18, C("kuro", 2))  # slight pinch at tuft seam

    # Vertical front leather cushion boxing (y=19..20)
    for x in range(5, 59):
        if x in seams_x:
            cv.px(x, 19, C("kuro", 0))
            cv.px(x, 20, C("kuro", 0))
        else:
            cv.px(x, 19, C("kuro", 2))
            cv.px(x, 20, C("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c16-gallery-wall-div (4x3 -> 64x48, Form-Class B)
# Freestanding gallery exhibition partition wall mounting a vibrant portrait
# painting beneath twin ceiling-bar track lights
# ---------------------------------------------------------------------------
def gen_gallery_wall_div() -> Canvas:
    cv = Canvas(64, 48)

    # Floor grounding shadow behind & right of freestanding partition + stabilizer feet
    cv.rect(6, 44, 61, 46, C("pavement", 1))
    cv.hline(7, 60, 46, C("pavement", 2))
    cv.rect(59, 41, 61, 45, C("pavement", 2))

    # --- Freestanding Gallery Partition Wall Body (x=5..58, y=6..43) ---
    # 5px deep parallel 3/4 architectural wall top cap (y=6..10)
    cv.hline(5, 58, 6, C("coolwhite", 1))
    cv.rect(6, 7, 57, 9, C("coolwhite", 5))
    cv.hline(6, 57, 8, C("white", 6))
    # Crisp 1px front upper edge (y=10) + 1px overhang shadow (y=11)
    cv.hline(6, 57, 10, C("white", 6))
    cv.hline(6, 57, 11, C("coolwhite", 3))
    cv.vline(5, 6, 43, C("coolwhite", 1))
    cv.vline(58, 6, 43, C("coolwhite", 0))

    # Front white exhibition wall surface (x=6..57, y=12..40) with twin spotlight cones
    for y in range(12, 41):
        for x in range(6, 58):
            # Distance to twin spotlight cones centered at x=25 and x=43
            d1 = math.hypot((x - 26) * 0.75, (y - 21) * 0.9)
            d2 = math.hypot((x - 45) * 0.85, (y - 22) * 0.95)
            d = min(d1, d2)
            if d < 12.0:
                c = C("white", 6)
            elif d < 20.0:
                c = C("white", 5)
            else:
                c = C("coolwhite", 4)
            cv.px(x, y, c)

    # Recessed dark museum shadow-gap baseboard (y=41..43)
    cv.hline(6, 57, 41, C("coolwhite", 2))
    cv.rect(6, 42, 57, 43, C("kuro", 2))
    cv.hline(5, 58, 43, C("kuro", 0))

    # Stabilizing steel gallery partition T-feet at left (x=4..12) and right (x=51..59)
    for fx0 in [4, 51]:
        cv.rect(fx0, 43, fx0 + 8, 45, C("steel", 2))
        cv.hline(fx0 + 1, fx0 + 7, 43, C("steel", 5))
        cv.hline(fx0 + 1, fx0 + 7, 44, C("steel", 3))
        cv.box(fx0, 43, fx0 + 8, 45, C("kuro", 1))

    # --- Twin Ceiling-Bar Track Lights Mounted on Top Cap (y=2..11) ---
    # Matte-black electrified track bar along center of 3/4 wall top (x=13..51, y=7..8)
    cv.hline(13, 51, 7, C("kuro", 3))
    cv.hline(13, 51, 8, C("kuro", 1))
    for lx in [24, 43]:
        # Mounting stem & articulated spotlight arm overhanging front wall edge
        cv.rect(lx, 4, lx + 2, 7, C("kuro", 2))
        cv.px(lx + 1, 4, C("steel", 4))
        # Cylindrical spotlight head (lx-1..lx+3, y=6..11)
        cv.rect(lx - 1, 6, lx + 3, 10, C("kuro", 1))
        cv.vline(lx - 1, 6, 10, C("kuro", 3))
        cv.vline(lx + 3, 6, 10, C("kuro", 0))
        cv.hline(lx - 1, lx + 3, 6, C("kuro", 4))
        # Warm glowing halogen/LED spotlight lens aimed down at portrait & label
        cv.hline(lx, lx + 2, 10, C("yellow", 5))
        cv.hline(lx, lx + 2, 11, C("cream", 6))

    # --- Vibrant Contemporary Portrait Painting Mounted on Wall (x=15..38, y=15..36) ---
    # Wall cast shadow behind frame
    cv.rect(17, 17, 39, 37, C("coolwhite", 2))
    # Warm natural walnut-and-gilt gallery frame (24x22 px)
    cv.rect(15, 15, 38, 36, C("cedar", 3))
    cv.box(15, 15, 38, 36, C("wood", 1))
    cv.hline(16, 37, 15, C("yellow", 4))  # top frame rim catching track spotlight
    cv.hline(16, 37, 16, C("cedar", 5))
    cv.vline(16, 16, 35, C("cedar", 4))
    cv.hline(16, 37, 35, C("cedar", 2))
    cv.vline(37, 16, 35, C("cedar", 2))
    # White inner mat border
    cv.box(17, 17, 36, 34, C("white", 6))

    # Portrait canvas interior (x=18..35, y=18..33 -> 18x16 px)
    # Rich emerald-turquoise & deep ultramarine split modernist backdrop
    for y in range(18, 34):
        for x in range(18, 36):
            if x <= 26:
                c = C("teal", 4) if (x + y) % 3 != 0 else C("glass", 5)
            else:
                c = C("blue", 2) if (x + y) % 3 != 0 else C("navy", 2)
            cv.px(x, y, c)
    # Asymmetric warm golden-ochre geometric sun block in upper-left background (x=18..23, y=18..23)
    cv.rect(18, 18, 22, 22, C("yellow", 4))
    cv.rect(18, 18, 21, 21, C("yellow", 5))

    # Stylized contemporary fine-art portrait (Modigliani / Matisse expressive museum portrait)
    # Vermilion-crimson coat & golden-ochre scarf shoulders (y=28..33, x=20..34)
    for y in range(28, 34):
        span = 4 + (y - 28)
        for x in range(max(19, 27 - span), min(34, 27 + span) + 1):
            if x <= 25:
                c = C("red", 4) if y < 32 else C("red", 3)
            elif 26 <= x <= 28:
                c = C("yellow", 5) if x == 26 else C("orange", 4)  # woven ochre scarf
            else:
                c = C("red", 2)
            cv.px(x, y, c)
    # Slender Modigliani neck & sculpted 3/4 face (x=24..30, y=20..28)
    cv.rect(26, 26, 28, 28, C("kinari", 3))
    cv.px(26, 27, C("kinari", 4))
    # Flowing dark espresso/indigo bob hair silhouette framing the head cleanly (no side yellow bumps!)
    cv.rect(23, 19, 31, 26, C("kuro", 1))
    cv.hline(24, 30, 19, C("navy", 1))
    cv.px(23, 19, CLEAR)  # restore backdrop corner
    cv.px(23, 19, C("teal", 4))
    cv.px(31, 19, C("blue", 2))
    cv.vline(24, 20, 22, C("navy", 2))  # hair sheen
    # Sculpted face oval inside hair frame (x=25..29, y=21..26)
    cv.rect(25, 21, 29, 25, C("kinari", 4))
    cv.hline(26, 28, 26, C("kinari", 3))
    cv.vline(25, 21, 25, C("kinari", 5))  # lit left cheek
    cv.vline(29, 22, 25, C("kinari", 2))  # shaded right cheek
    # Expressive fine-art eyes, nose line & coral lip
    cv.px(25, 22, C("kuro", 2))
    cv.px(28, 22, C("kuro", 2))
    cv.vline(27, 22, 24, C("kinari", 2))
    cv.hline(26, 27, 25, C("red", 3))

    # --- Curatorial Exhibition Vinyl Header & Wall Placard on Right (x=42..52, y=20..31) ---
    # Wall vinyl exhibition title bars directly under right spotlight
    cv.hline(42, 51, 20, C("kuro", 2))
    cv.hline(42, 48, 22, C("coolwhite", 1))
    # Floating white curatorial didactic card (x=42..50, y=25..31)
    cv.rect(43, 26, 51, 32, C("coolwhite", 3))
    cv.rect(42, 25, 50, 31, C("white", 6))
    cv.hline(43, 47, 26, C("kuro", 2))
    cv.hline(43, 49, 28, C("coolwhite", 2))
    cv.hline(43, 48, 29, C("coolwhite", 2))

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c16-media-art-screen (4x3 -> 64x48, Form-Class B)
# Dark contemporary media-art installation monolith screen glowing with
# flowing cyan and magenta digital wave visuals
# ---------------------------------------------------------------------------
def gen_media_art_screen() -> Canvas:
    cv = Canvas(64, 48)

    # Right-bottom floor grounding shadow
    cv.rect(6, 44, 61, 46, C("pavement", 1))
    cv.rect(60, 40, 62, 45, C("pavement", 1))
    cv.hline(7, 60, 46, C("pavement", 2))

    # --- Dark Media-Art Architectural Monolith Housing (x=4..59, y=4..45) ---
    # 6px deep parallel 3/4 monolith top plane (y=4..9)
    cv.hline(4, 59, 4, C("kuro", 0))
    cv.rect(5, 5, 58, 8, C("kuro", 3))
    cv.hline(5, 58, 5, C("kuro", 4))
    # Modular LED cabinet seams & recessed cooling vent channel on top plane
    cv.hline(14, 49, 6, C("kuro", 0))
    cv.hline(14, 49, 7, C("kuro", 1))
    for sx in [22, 41]:
        cv.vline(sx, 5, 8, C("kuro", 1))
    # Crisp 1px front metallic chamfer edge (y=9)
    cv.hline(5, 58, 9, C("steel", 3))
    cv.vline(4, 4, 45, C("kuro", 0))
    cv.vline(59, 4, 45, C("kuro", 0))

    # Slim 2px dark obsidian screen bezel & monolith base plinth (y=10..45)
    cv.rect(5, 10, 58, 45, C("kuro", 1))
    cv.box(5, 10, 58, 41, C("kuro", 0))

    # --- Seamless Edge-to-Edge LED Digital Wave Canvas (x=6..57, y=11..40 -> 52x30 px) ---
    for y in range(11, 41):
        ny = (y - 11) / 29.0  # 0..1
        for x in range(6, 58):
            nx = (x - 6) / 51.0  # 0..1

            # Deep nocturnal digital void background
            col = C("kuro", 0) if (x + y) % 3 != 0 else C("navy", 0)
            if 0.18 < ny < 0.85:
                col = C("glass", 0) if (x * 2 + y) % 3 == 0 else C("navy", 0)

            # Primary flowing cyan-turquoise harmonic wave ribbon
            y_cyan1 = 24.5 - 6.8 * math.sin(nx * math.pi * 2.15 + 0.35) - 2.0 * math.cos(nx * math.pi * 4.0)
            y_cyan2 = 28.0 - 5.0 * math.sin(nx * math.pi * 1.7 - 0.6)
            dc1 = abs(y - y_cyan1)
            dc2 = abs(y - y_cyan2)

            # Secondary counter-flowing magenta-rose wave ribbon
            y_mag1 = 23.0 + 6.5 * math.sin(nx * math.pi * 1.95 - 0.25)
            y_mag2 = 18.5 + 4.2 * math.cos(nx * math.pi * 2.6 + 0.8)
            dm1 = abs(y - y_mag1)
            dm2 = abs(y - y_mag2)

            cyan_e = max(0.0, 1.0 - dc1 / 4.6) + 0.65 * max(0.0, 1.0 - dc2 / 3.5)
            mag_e = max(0.0, 1.0 - dm1 / 4.4) + 0.60 * max(0.0, 1.0 - dm2 / 3.2)

            if cyan_e > 0.15 and mag_e > 0.15:
                # Bioluminescent interference intersection (white-cyan / electric indigo)
                s = cyan_e + mag_e
                if s > 1.45:
                    col = C("white", 6)
                elif cyan_e >= mag_e:
                    col = C("glass", 6) if s > 1.05 else C("blue", 4)
                else:
                    col = C("pink", 5) if s > 1.05 else C("navy", 4)
            elif cyan_e >= mag_e and cyan_e > 0.12:
                if cyan_e > 0.92:
                    col = C("white", 6) if x % 2 == 0 else C("glass", 6)
                elif cyan_e > 0.72:
                    col = C("glass", 6)
                elif cyan_e > 0.52:
                    col = C("teal", 4) if (x + y) % 2 == 0 else C("glass", 5)
                elif cyan_e > 0.32:
                    col = C("glass", 3)
                else:
                    col = C("glass", 1)
            elif mag_e > 0.12:
                if mag_e > 0.92:
                    col = C("pink", 5)
                elif mag_e > 0.70:
                    col = C("pink", 4)
                elif mag_e > 0.48:
                    col = C("pink", 3)
                elif mag_e > 0.28:
                    col = C("pink", 2)
                else:
                    col = C("pink", 0)

            cv.px(x, y, col)

    # Crisp luminous digital particle motes floating around wave crests
    particles = [
        (11, 16, C("glass", 6)), (14, 14, C("teal", 5)), (17, 15, C("white", 6)),
        (21, 29, C("pink", 5)), (25, 31, C("pink", 4)), (29, 14, C("pink", 5)),
        (33, 16, C("white", 6)), (38, 33, C("glass", 6)), (42, 31, C("teal", 5)),
        (46, 17, C("glass", 6)), (49, 15, C("white", 6)), (53, 27, C("pink", 4)),
        (15, 34, C("glass", 5)), (35, 25, C("white", 6)), (51, 20, C("glass", 6)),
    ]
    for px, py, pcol in particles:
        cv.px(px, py, pcol)

    # Architectural monolith plinth base (y=42..45) with subtle LED color spill at y=42
    cv.rect(5, 42, 58, 44, C("kuro", 2))
    cv.hline(5, 58, 45, C("kuro", 0))
    for x in range(7, 57):
        nx = (x - 6) / 51.0
        if math.sin(nx * math.pi * 2.0) > 0.15:
            cv.px(x, 42, C("glass", 2))
        else:
            cv.px(x, 42, C("pink", 1))
    # Subtle museum installation ID micro-plate at bottom right bezel
    cv.hline(52, 55, 43, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c16-audio-guide-desk (3x2 -> 48x32, Form-Class A)
# Minimalist white museum visitor desk displaying a charging dock of black
# audio-guide handsets, headphones, and folded exhibition maps
# ---------------------------------------------------------------------------
def gen_audio_guide_desk() -> Canvas:
    cv = Canvas(48, 32)

    # Right-bottom floor grounding shadow
    cv.rect(5, 28, 45, 30, C("pavement", 1))
    cv.rect(44, 24, 46, 29, C("pavement", 1))
    cv.hline(6, 45, 30, C("pavement", 2))

    # --- Minimalist Gallery-White Corian Visitor Desk (x=3..44, y=6..29) ---
    # Form-Class A: 10px deep parallel rectangular 3/4 counter top (y=6..15)
    cv.hline(3, 44, 6, C("coolwhite", 1))
    cv.rect(4, 7, 43, 14, C("white", 6))
    cv.rect(30, 7, 43, 14, C("white", 5))
    cv.hline(4, 43, 7, C("coolwhite", 5))
    cv.vline(3, 6, 28, C("coolwhite", 1))
    cv.vline(44, 6, 28, C("coolwhite", 0))

    # Crisp 1px front counter nose highlight (y=15) + 1px overhang eave shadow (y=16)
    cv.hline(4, 43, 15, C("white", 6))
    cv.hline(4, 43, 16, C("coolwhite", 3))

    # Architectural front vertical panel (y=17..27)
    cv.rect(4, 17, 43, 27, C("coolwhite", 4))
    # Recessed gallery-white center front inlay panel (x=8..39, y=18..26)
    cv.rect(8, 18, 39, 26, C("white", 5))
    cv.hline(8, 39, 18, C("coolwhite", 3))
    cv.vline(8, 18, 26, C("coolwhite", 3))
    cv.hline(9, 39, 26, C("white", 6))

    # Centered cobalt-blue museum audio-guide pictogram emblem (x=19..28, y=19..25)
    cv.rect(19, 19, 28, 25, C("blue", 2))
    cv.hline(20, 27, 19, C("blue", 3))
    for cx_c, cy_c in [(19, 19), (28, 19), (19, 25), (28, 25)]:
        cv.px(cx_c, cy_c, C("white", 5))
    # Crisp unmistakable white headphone pictogram inside emblem (wide 4px inner arch!)
    cv.hline(22, 25, 20, C("white", 6))
    cv.px(21, 21, C("white", 6))
    cv.px(26, 21, C("white", 6))
    cv.rect(20, 22, 21, 24, C("white", 6))
    cv.rect(26, 22, 27, 24, C("white", 6))

    # Recessed dark brushed-steel kickplate base (y=28..29)
    cv.hline(4, 43, 28, C("steel", 2))
    cv.hline(3, 44, 29, C("kuro", 1))

    # --- Prop 1: Multi-Slot Black Audio-Guide Handset Charging Dock (x=6..21, y=4..13) ---
    cv.hline(7, 21, 14, C("coolwhite", 3))  # contact shadow on counter
    # Matte-black 3/4 dock base (x=6..21, y=8..13)
    cv.rect(6, 8, 21, 13, C("kuro", 2))
    cv.box(6, 8, 21, 13, C("kuro", 0))
    cv.hline(7, 20, 9, C("kuro", 3))
    cv.hline(7, 20, 12, C("kuro", 4))  # dock front bevel

    # Back row of 4 upright slim black audio-guide handsets (y=4..9)
    for hx in [7, 11, 15, 18]:
        cv.rect(hx, 4, hx + 2, 8, C("kuro", 1))
        cv.hline(hx, hx + 2, 4, C("kuro", 4))
        cv.px(hx + 1, 5, C("glass", 5))  # illuminated mini OLED screen
        cv.px(hx + 1, 7, C("green", 4))  # green charged status LED

    # Front row of 4 upright audio-guide handsets (y=6..11, staggered 1px)
    for hx in [8, 12, 16, 19]:
        cv.rect(hx, 6, hx + 2, 11, C("kuro", 0))
        cv.vline(hx, 6, 10, C("kuro", 2))
        cv.hline(hx, hx + 1, 6, C("kuro", 4))
        cv.px(hx + 1, 8, C("teal", 5))   # glowing cyan display
        cv.px(hx + 1, 10, C("green", 5))

    # --- Prop 2: Sleek Museum Over-Ear Headphones on Counter (x=23..30, y=7..13) ---
    cv.hline(24, 30, 13, C("coolwhite", 3))  # contact shadow
    # Padded black headband arc
    cv.hline(25, 28, 7, C("kuro", 3))
    cv.hline(24, 29, 8, C("kuro", 1))
    cv.px(24, 9, C("steel", 5))  # silver hinge
    cv.px(29, 9, C("steel", 4))
    # Left & right cushioned earcups resting on desk
    cv.rect(23, 10, 25, 12, C("kuro", 1))
    cv.px(24, 10, C("kuro", 3))
    cv.rect(28, 10, 30, 12, C("kuro", 1))
    cv.px(29, 10, C("kuro", 3))
    # Thin coiled cord leading to dock
    cv.px(22, 12, C("kuro", 2))

    # --- Prop 3: Folded Exhibition Maps & Brochures Tray (x=32..41, y=6..13) ---
    cv.hline(33, 42, 14, C("coolwhite", 3))
    # Low acrylic holder tray
    cv.box(32, 8, 41, 13, C("coolwhite", 2))
    cv.rect(33, 9, 40, 12, C("coolwhite", 4))
    # Stack A (left: cobalt-header folded gallery map, x=33..36, y=6..12)
    cv.rect(33, 6, 36, 12, C("white", 6))
    cv.hline(33, 36, 6, C("coolwhite", 3))
    cv.rect(33, 7, 36, 8, C("blue", 3))
    cv.hline(34, 35, 10, C("kuro", 3))
    cv.hline(33, 36, 12, C("coolwhite", 4))  # paper stack thickness
    # Stack B (right: vermilion/ochre modern art guide, x=37..40, y=6..12)
    cv.rect(37, 6, 40, 12, C("cream", 6))
    cv.hline(37, 40, 6, C("coolwhite", 3))
    cv.rect(37, 7, 40, 8, C("red", 3))
    cv.px(39, 9, C("yellow", 4))
    cv.hline(38, 39, 10, C("kuro", 3))
    cv.hline(37, 40, 12, C("cream", 4))

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c16-rope-barrier-gal (3x1 -> 48x16, Form-Class C)
# Low minimalist museum matte-black protective tension-wire stanchions with
# an angled white exhibition curatorial placard
# ---------------------------------------------------------------------------
def gen_rope_barrier_gal() -> Canvas:
    cv = Canvas(48, 16)

    # Helper to draw a low minimalist matte-black museum stanchion base + post
    def draw_stanchion(cx: int, post_top: int = 4) -> None:
        # Opaque floor grounding shadow under weighted circular base
        cv.hline(cx - 2, cx + 4, 14, C("pavement", 1))
        cv.px(cx + 4, 13, C("pavement", 1))
        # Elliptical 3/4 weighted matte-black floor disc (cx-3..cx+3, y=11..13)
        cv.hline(cx - 2, cx + 2, 11, C("kuro", 4))
        cv.hline(cx - 3, cx + 3, 12, C("kuro", 2))
        cv.px(cx - 3, 12, C("kuro", 3))
        cv.px(cx - 2, 12, C("kuro", 4))
        cv.px(cx + 3, 12, C("kuro", 0))
        cv.hline(cx - 2, cx + 2, 13, C("kuro", 0))
        # Short cylindrical matte-black post (cx-1..cx+1, y=post_top..11)
        cv.vline(cx - 1, post_top, 11, C("kuro", 3))
        cv.vline(cx, post_top, 11, C("kuro", 2))
        cv.vline(cx + 1, post_top, 11, C("kuro", 0))
        # Precision machined cap
        cv.hline(cx - 1, cx + 1, post_top, C("kuro", 5))
        cv.px(cx - 1, post_top, C("steel", 5))

    # Left & Right outer tension-wire stanchions + Center curatorial placard stand
    draw_stanchion(6, post_top=4)
    draw_stanchion(23, post_top=7)
    draw_stanchion(41, post_top=4)

    # Taut horizontal protective stainless/graphite tension wire at y=7
    for x in range(8, 40):
        if 22 <= x <= 24:
            continue
        cv.px(x, 7, C("steel", 4) if x % 3 != 0 else C("steel", 3))

    # Machined black wire-tension collars on outer stanchions
    cv.px(8, 7, C("kuro", 1))
    cv.px(9, 7, C("steel", 5))
    cv.px(38, 7, C("steel", 5))
    cv.px(39, 7, C("kuro", 1))

    # --- Angled 3/4 White Exhibition Curatorial Placard on Center Stand (x=17..29, y=1..8) ---
    # Thin matte-black aluminum backing plate & 3/4 angled top lip
    cv.hline(18, 28, 1, C("kuro", 4))
    cv.rect(17, 2, 29, 8, C("kuro", 1))
    cv.vline(29, 2, 8, C("kuro", 0))
    cv.hline(17, 29, 8, C("kuro", 0))

    # Crisp gallery-white angled curatorial label card (x=18..28, y=2..7 -> 11x6 px)
    cv.rect(18, 2, 28, 7, C("white", 6))
    cv.hline(18, 28, 7, C("white", 5))
    cv.vline(28, 2, 7, C("coolwhite", 4))

    # Miniature curatorial typography & artwork key diagram on placard
    cv.hline(19, 24, 3, C("kuro", 2))        # bold artwork title line
    cv.rect(26, 3, 27, 4, C("blue", 3))      # mini color diagram key
    cv.px(27, 4, C("red", 3))
    cv.hline(19, 24, 5, C("coolwhite", 2))   # artist / medium micro-line
    cv.hline(19, 27, 6, C("coolwhite", 2))   # curatorial note micro-line

    return cv


GENERATORS = [
    ("mo2k-c16-art-oil-landscape", 4, 2, "B", gen_art_oil_landscape),
    ("mo2k-c16-art-abstract-pop", 3, 2, "B", gen_art_abstract_pop),
    ("mo2k-c16-art-triptych", 4, 2, "B", gen_art_triptych),
    ("mo2k-c16-marble-bust-ped", 2, 3, "C", gen_marble_bust_ped),
    ("mo2k-c16-modern-metal-sc", 2, 3, "C", gen_modern_metal_sc),
    ("mo2k-c16-gallery-bench", 4, 2, "A", gen_gallery_bench),
    ("mo2k-c16-gallery-wall-div", 4, 3, "B", gen_gallery_wall_div),
    ("mo2k-c16-media-art-screen", 4, 3, "B", gen_media_art_screen),
    ("mo2k-c16-audio-guide-desk", 3, 2, "A", gen_audio_guide_desk),
    ("mo2k-c16-rope-barrier-gal", 3, 1, "C", gen_rope_barrier_gal),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 2
    rows = math.ceil(len(rendered) / cols)
    card_w, card_h = 420, 260
    pad = 16
    header_h = 48
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c16_b05 (Contemporary Art Museum & Gallery 10) [4x QA + 1x Inset]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fclass, im) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rounded_rectangle(
            [cx, cy, cx + card_w - 1, cy + card_h - 1],
            radius=8,
            fill=(36, 36, 50, 255),
            outline=(72, 74, 92, 255),
            width=1,
        )

        label = f"{idx + 1:02d}. {item_id}"
        meta = f"{tw}x{th} ({im.width}x{im.height}px) | Class {fclass}"
        draw.text((cx + 12, cy + 10), label, fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 12, cy + 25), meta, fill=(164, 172, 190, 255), font=font)

        # 4x stage area with subtle gallery checkerboard so binary alpha & dark outlines read clearly
        stage_x0, stage_y0 = cx + 12, cy + 44
        stage_w, stage_h = card_w - 24, card_h - 56
        c_a = (58, 56, 72, 255)
        c_b = (50, 48, 64, 255)
        cell = 8
        for sy in range(stage_y0, stage_y0 + stage_h, cell):
            for sx in range(stage_x0, stage_x0 + stage_w, cell):
                fill = c_a if ((sx // cell) + (sy // cell)) % 2 == 0 else c_b
                draw.rectangle(
                    [sx, sy, min(sx + cell - 1, stage_x0 + stage_w - 1), min(sy + cell - 1, stage_y0 + stage_h - 1)],
                    fill=fill,
                )

        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        ux = stage_x0 + (stage_w - up.width) // 2 - 18
        uy = stage_y0 + (stage_h - up.height) // 2

        # Subtle 16px*4 (=64px) tile boundary guide box around 4x sprite
        draw.rectangle(
            [ux - 1, uy - 1, ux + up.width, uy + up.height],
            outline=(92, 100, 128, 255),
            width=1,
        )
        sheet.alpha_composite(up, (ux, uy))

        # 1x actual-size inset on the right side of the stage
        ix = stage_x0 + stage_w - im.width - 14
        iy = stage_y0 + (stage_h - im.height) // 2
        draw.rectangle(
            [ix - 4, iy - 16, ix + im.width + 3, iy + im.height + 3],
            fill=(42, 42, 58, 255),
            outline=(84, 88, 108, 255),
        )
        draw.text((ix - 1, iy - 13), "1x", fill=(180, 184, 200, 255), font=font)
        sheet.alpha_composite(im, (ix, iy))

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in catalog["batches"]["c16_b05"]["items"]}
    assert len(cat_items) == len(GENERATORS) == 10

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []

    for item_id, tw, th, fclass, fn in GENERATORS:
        meta = cat_items[item_id]
        assert meta["w"] == tw and meta["h"] == th, f"Size mismatch for {item_id}"
        assert meta["formClass"] == fclass, f"FormClass mismatch for {item_id}"
        cv = fn()
        assert (cv.w, cv.h) == (tw * 16, th * 16), f"Pixel size mismatch for {item_id}"
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        rendered.append((item_id, tw, th, fclass, cv.img))
        print(f"Generated {out_path.name} ({cv.w}x{cv.h}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"Generated {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
