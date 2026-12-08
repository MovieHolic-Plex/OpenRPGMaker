#!/usr/bin/env python3
"""1-Pass object-gen-v2 Remake: Pack F Batch 5 (6 Snow & Winter Streetscape Props).

Generates:
  - snowbank-sm (32x16, 2x1)
  - snowbank-lg (48x16, 3x1)
  - snowman (16x32, 1x2)
  - frosted-pine (32x48, 2x3)
  - salt-grit-bin (32x16, 2x1)
  - icicle-lamp (16x48, 1x3)

Verifies all 6 PNGs against `harness/object-gen-v2/palettes/fable-city.json`
with `forbid_pure_black=True` and writes a 4x QA contact sheet `_qa_b5_4x.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
OUT_ROOT = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_f_props"
)
QA_SHEET_PATH = OUT_ROOT / "_qa_b5_4x.png"


def _load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)
CLEAR = (0, 0, 0, 0)


def _px(im: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def _hline(
    im: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]
) -> None:
    for x in range(x0, x1 + 1):
        _px(im, x, y, c)


def _vline(
    im: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        _px(im, x, y, c)


def _hash2(x: int, y: int, seed: int = 17) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


# ---------------------------------------------------------------------------
# 1. snowbank-sm (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_snowbank_sm() -> Image.Image:
    w, h = 32, 16
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    PV = R["pavement"]
    CN = R["concrete"]
    SL = R["soil"]

    # Organic asymmetric plowed drift profile: main left-center crest + right lobe
    top_y: list[int] = []
    bot_y: list[int] = []
    for x in range(w):
        if x < 1 or x > 30:
            top_y.append(99)
            bot_y.append(-1)
            continue
        # Two overlapping organic mounds
        l1 = 7.4 * math.exp(-(((x - 11.2) / 7.2) ** 2))
        l2 = 5.6 * math.exp(-(((x - 21.8) / 6.4) ** 2))
        l3 = 2.8 * math.exp(-(((x - 5.0) / 3.4) ** 2))
        height_val = max(l1, l2 * 0.92 + l1 * 0.22, l3)
        ty = int(round(10.8 - height_val))
        # Subtle organic bottom wave
        by = int(
            round(
                13.4
                + 0.9 * math.sin((x - 3) * 0.32)
                - (1.4 if x < 3 else 0.0)
                - (1.2 if x > 28 else 0.0)
            )
        )
        by = min(14, max(ty + 2, by))
        if x in (1, 30):
            ty = max(ty, 10)
            by = min(by, 12)
        top_y.append(ty)
        bot_y.append(by)

    # Grounded opaque cast shadow offset bottom-right
    for x in range(3, 31):
        by = bot_y[min(30, max(1, x - 1))]
        if by >= 0:
            _px(im, x, min(15, by + 1), PV[0])
            if 6 <= x <= 28 and by + 1 < 15:
                _px(im, x, min(15, by + 2), PV[0] if x % 2 == 0 else TL[1])

    # Sculpt snow body with top-left sunlit crests & glacial-blue front hollows
    for x in range(1, 31):
        ty, by = top_y[x], bot_y[x]
        if ty > by:
            continue
        span = max(1, by - ty)
        slope_x = (top_y[min(30, x + 1)] - top_y[max(1, x - 1)]) * 0.5

        for y in range(ty, by + 1):
            t = (y - ty) / span
            # Wind-carved diagonal ridge line sweeping across the drift
            ridge_y = ty + 2.2 + 1.3 * math.sin((x - 4) * 0.36)
            d_ridge = y - ridge_y
            n = (_hash2(x, y, 31) - 0.5) * 0.12

            if y == ty:
                # Soft material outline along top silhouette
                c = CW[3] if slope_x >= -0.4 else CW[1]
                if 7 <= x <= 14 or 19 <= x <= 23:
                    c = CW[4]
            elif y == by:
                c = TL[2] if x > 14 else CW[0]
            elif x in (1, 30):
                c = CW[0] if x == 1 else TL[2]
            else:
                # Light value: brighter top-left, glacial hollow below ridge & right
                light = 1.0 - 0.82 * t + 0.16 * slope_x + n
                if -0.7 <= d_ridge <= 0.45 and 5 <= x <= 26:
                    light += 0.20  # Secondary sunlit wind ridge crest
                elif 0.45 < d_ridge <= 2.1 and 7 <= x <= 27:
                    light -= 0.22  # Concave glacial blue hollow directly under crest

                if light > 0.88:
                    c = W[6]
                elif light > 0.74:
                    c = CW[5]
                elif light > 0.58:
                    c = CW[4]
                elif light > 0.44:
                    c = GL[6] if (x + y) % 3 == 0 else CW[3]
                elif light > 0.29:
                    c = GL[5] if x > 10 else CW[2]
                elif light > 0.15:
                    c = TL[5] if (x + y) % 2 == 0 else CW[1]
                else:
                    c = TL[4]
            _px(im, x, y, c)

    # Crisp specular snow pillow highlights on main crests
    for px, py in [(9, 4), (10, 4), (11, 4), (12, 5), (20, 6), (21, 6), (6, 8), (7, 8)]:
        _px(im, px, py, W[6])
    # Glacial hollow accents
    for px, py in [(13, 8), (14, 8), (15, 9), (23, 9), (24, 10), (25, 10)]:
        _px(im, px, py, GL[5])

    # Plowed road-grit & gravel flecks along the lower slush skirt
    grit_pts = [
        (5, 12, PV[2]),
        (8, 13, SL[2]),
        (11, 13, CN[2]),
        (15, 13, PV[1]),
        (17, 12, CN[3]),
        (20, 13, SL[3]),
        (24, 13, PV[2]),
        (27, 12, CN[2]),
    ]
    for gx, gy, gc in grit_pts:
        if gy <= bot_y[gx]:
            _px(im, gx, gy, gc)

    return im


# ---------------------------------------------------------------------------
# 2. snowbank-lg (48x16, 3x1)
# ---------------------------------------------------------------------------
def build_snowbank_lg() -> Image.Image:
    w, h = 48, 16
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    PV = R["pavement"]
    CN = R["concrete"]
    SL = R["soil"]

    top_y: list[int] = []
    bot_y: list[int] = []
    for x in range(w):
        if x < 1 or x > 46:
            top_y.append(99)
            bot_y.append(-1)
            continue
        p1 = 7.6 * math.exp(-(((x - 10.5) / 6.8) ** 2))
        p2 = 8.8 * math.exp(-(((x - 24.5) / 8.5) ** 2))
        p3 = 6.6 * math.exp(-(((x - 38.0) / 6.6) ** 2))
        h_val = max(p1, p2, p3, 0.55 * (p1 + p2), 0.55 * (p2 + p3))
        ty = int(round(10.5 - h_val))
        ty = max(1, ty)
        by = int(
            round(
                13.6
                + 0.8 * math.sin((x - 2) * 0.25)
                - (1.5 if x < 3 else 0.0)
                - (1.4 if x > 44 else 0.0)
            )
        )
        by = min(14, max(ty + 2, by))
        if x in (1, 46):
            ty = max(ty, 10)
            by = min(by, 12)
        top_y.append(ty)
        bot_y.append(by)

    # Grounded cast shadow
    for x in range(3, 47):
        by = bot_y[min(46, max(1, x - 1))]
        if by >= 0:
            _px(im, x, min(15, by + 1), PV[0])
            if 5 <= x <= 44 and by < 14:
                _px(im, x, 15, PV[0] if x % 3 != 0 else TL[1])

    # Multi-ridge wind-swept snow body
    for x in range(1, 47):
        ty, by = top_y[x], bot_y[x]
        span = max(1, by - ty)
        slope_x = (top_y[min(46, x + 1)] - top_y[max(1, x - 1)]) * 0.5

        for y in range(ty, by + 1):
            t = (y - ty) / span
            r1 = ty + 2.4 + 1.4 * math.sin((x - 3) * 0.28)
            r2 = ty + 5.2 + 1.2 * math.cos((x - 8) * 0.24)
            n = (_hash2(x, y, 73) - 0.5) * 0.11

            if y == ty:
                c = CW[4] if slope_x >= -0.3 else CW[2]
                if x in (9, 10, 11, 22, 23, 24, 25, 36, 37):
                    c = CW[5]
            elif y == by:
                c = TL[2] if x > 18 else CW[0]
            elif x in (1, 46):
                c = CW[0] if x == 1 else TL[2]
            else:
                light = 1.0 - 0.80 * t + 0.15 * slope_x + n
                # Layered wind-swept S-ridges & glacial troughs
                if -0.6 <= (y - r1) <= 0.5:
                    light += 0.18
                elif 0.5 < (y - r1) <= 1.9:
                    light -= 0.20
                if -0.5 <= (y - r2) <= 0.5 and span >= 8:
                    light += 0.15
                elif 0.5 < (y - r2) <= 1.8 and span >= 8:
                    light -= 0.16
                # Deep saddle troughs between the 3 peaks
                if (15 <= x <= 18 or 31 <= x <= 34) and y >= ty + 2:
                    light -= 0.14

                if light > 0.87:
                    c = W[6]
                elif light > 0.73:
                    c = CW[5]
                elif light > 0.58:
                    c = CW[4]
                elif light > 0.44:
                    c = GL[6] if (x + y) % 2 == 0 else CW[3]
                elif light > 0.30:
                    c = GL[5]
                elif light > 0.17:
                    c = TL[5] if (x + y) % 2 == 0 else CW[1]
                else:
                    c = TL[4]
            _px(im, x, y, c)

    # Bright sunlit crest clusters
    for cx, cy in [
        (8, 4),
        (9, 4),
        (10, 4),
        (21, 3),
        (22, 2),
        (23, 2),
        (24, 3),
        (35, 5),
        (36, 5),
        (37, 5),
    ]:
        _px(im, cx, cy, W[6])

    # Partially buried beveled granite sidewalk curb corner peeking out (x=6..18, y=11..14)
    # 3/4 top bevel of granite curbstone + vertical chiseled face + mortar joint
    _hline(im, 7, 16, 11, CN[5])  # Sunlit granite top chamfer
    _px(im, 6, 12, CN[4])
    _px(im, 17, 11, CN[4])
    _hline(im, 6, 17, 12, CN[3])  # Upper granite face
    _hline(im, 6, 17, 13, CN[2])  # Lower granite face
    _hline(im, 6, 17, 14, PV[1])  # Curb base outline
    # Mortar joint seam at x=12
    _px(im, 12, 11, CN[3])
    _px(im, 12, 12, PV[1])
    _px(im, 12, 13, PV[0])
    # Snow tongue draping over middle of curb (x=9..10) with icy shadow
    _px(im, 9, 11, CW[5])
    _px(im, 10, 11, CW[3])
    _px(im, 9, 12, GL[5])
    _px(im, 18, 12, TL[3])

    # Second small exposed granite curb edge on right (x=34..40, y=12..14)
    _hline(im, 35, 39, 12, CN[4])
    _hline(im, 34, 40, 13, CN[2])
    _hline(im, 34, 40, 14, PV[1])
    _px(im, 37, 12, PV[2])
    _px(im, 37, 13, PV[1])

    # Road-salt & grit flecks near plowed base
    for gx, gy, gc in [
        (4, 12, SL[2]),
        (20, 13, PV[2]),
        (23, 14, SL[2]),
        (26, 13, CN[2]),
        (29, 14, PV[1]),
        (32, 13, SL[3]),
        (42, 13, PV[2]),
    ]:
        _px(im, gx, gy, gc)

    return im


# ---------------------------------------------------------------------------
# 3. snowman (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_snowman() -> Image.Image:
    w, h = 16, 32
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    PV = R["pavement"]
    KR = R["kuro"]
    RD = R["red"]
    AK = R["aka"]
    OR = R["orange"]
    NV = R["navy"]
    BL = R["blue"]
    WD = R["wood"]
    DW = R["darkwood"]
    ST = R["steel"]

    # Grounded cool-blue snow cast shadow (bottom-right offset ellipse)
    for y in range(26, 31):
        for x in range(2, 16):
            dx = (x - 8.8) / 6.2
            dy = (y - 28.4) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                _px(im, x, y, PV[0] if d < 0.68 else TL[1])

    def draw_snow_sphere(cx: float, cy: float, rx: float, ry: float) -> None:
        x0, x1 = max(0, int(cx - rx - 1)), min(w - 1, int(cx + rx + 1))
        y0, y1 = max(0, int(cy - ry - 1)), min(h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    continue
                nz = math.sqrt(max(0.0, 1.0 - r2))
                # Rim detection: check if any 4-neighbor falls outside sphere
                is_rim = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enn = ((x + ox - cx) / rx) ** 2 + ((y + oy - cy) / ry) ** 2
                    if enn > 1.0:
                        is_rim = True
                        break
                # Top-left 3/4 directional light vector (-0.52, -0.58, 0.63)
                dot = -0.52 * nx - 0.58 * ny + 0.63 * nz
                if is_rim:
                    if dot > 0.32:
                        c = CW[2]
                    elif dot > -0.05:
                        c = CW[1]
                    else:
                        c = TL[2]
                else:
                    if dot > 0.72:
                        c = W[6]
                    elif dot > 0.50:
                        c = CW[5]
                    elif dot > 0.28:
                        c = CW[4]
                    elif dot > 0.08:
                        c = CW[3]
                    elif dot > -0.12:
                        c = GL[6] if (x + y) % 2 == 0 else GL[5]
                    else:
                        c = TL[5] if dot > -0.28 else TL[4]
                _px(im, x, y, c)

    # Lower plump snowball (rounded sphere, slightly settled into snow base)
    draw_snow_sphere(7.5, 23.2, 5.6, 5.2)
    # Soft snow mound settle at bottom of lower snowball
    for x, c in [(4, CW[2]), (5, CW[3]), (6, CW[3]), (7, GL[6]), (8, GL[5]), (9, TL[5]), (10, TL[4]), (11, TL[2])]:
        _px(im, x, 28, c)

    # Twig arms sticking out left & right before upper head overlaps
    # Left branched twig (x=0..2, y=17..20)
    for px, py, pc in [
        (2, 19, DW[2]),
        (1, 18, WD[3]),
        (0, 17, WD[4]),
        (0, 19, WD[2]),
        (1, 17, CW[5]),  # tiny snow dust on twig
    ]:
        _px(im, px, py, pc)
    # Right branched twig (x=13..15, y=17..20)
    for px, py, pc in [
        (13, 19, DW[2]),
        (14, 18, WD[2]),
        (15, 17, WD[3]),
        (15, 19, DW[1]),
        (14, 17, CW[4]),
    ]:
        _px(im, px, py, pc)

    # Upper head snowball
    draw_snow_sphere(7.5, 13.0, 4.4, 4.1)

    # Woven red knitted scarf around neck (y=16..18) + fluttering fringed tail (x=10..13, y=17..23)
    scarf_neck = [
        (4, 16, RD[2]),
        (5, 16, RD[4]),
        (6, 16, RD[3]),
        (7, 16, RD[4]),
        (8, 16, RD[3]),
        (9, 16, RD[2]),
        (10, 16, RD[3]),
        (11, 16, RD[1]),
        (4, 17, RD[1]),
        (5, 17, RD[3]),
        (6, 17, RD[5]),
        (7, 17, RD[3]),
        (8, 17, RD[4]),
        (9, 17, RD[2]),
        (10, 17, RD[4]),
        (11, 17, RD[2]),
        (5, 18, AK[1]),
        (6, 18, RD[2]),
        (7, 18, RD[1]),
        (8, 18, RD[2]),
        (9, 18, AK[1]),
    ]
    for px, py, pc in scarf_neck:
        _px(im, px, py, pc)

    # Knot & fluttering knit tail on right side with cast shadow on snowball
    scarf_tail = [
        (10, 18, RD[4]),
        (11, 18, RD[3]),
        (12, 18, RD[1]),
        (10, 19, RD[3]),
        (11, 19, RD[5]),
        (12, 19, RD[2]),
        (9, 19, TL[4]),   # scarf shadow on body
        (11, 20, RD[3]),
        (12, 20, RD[4]),
        (13, 20, RD[1]),
        (10, 20, TL[4]),
        (11, 21, RD[2]),
        (12, 21, RD[3]),
        (13, 21, RD[2]),
        (11, 22, AK[1]),  # fringe tassels
        (13, 22, RD[4]),
    ]
    for px, py, pc in scarf_tail:
        _px(im, px, py, pc)

    # Coal buttons down front of lower snowball
    _px(im, 7, 20, KR[0])
    _px(im, 8, 20, ST[2])
    _px(im, 7, 23, KR[0])
    _px(im, 8, 23, ST[2])
    _px(im, 7, 26, KR[1])

    # Face: coal eyes, 3/4 carrot nose pointing forward-right, warm smile
    _px(im, 6, 12, KR[0])
    _px(im, 10, 12, KR[0])
    # Carrot nose (x=8..11, y=13)
    _px(im, 8, 13, OR[2])
    _px(im, 9, 13, OR[4])
    _px(im, 10, 13, OR[3])
    _px(im, 11, 13, OR[2])
    # Subtle pebble smile dots
    _px(im, 6, 14, KR[2])
    _px(im, 7, 15, KR[1])
    _px(im, 9, 15, KR[2])

    # Cozy winter knit beanie (navy/blue ribbed dome + fair-isle cream stripe + snow pom-pom)
    beanie = [
        # Fluffy pom-pom on top (y=3..4)
        (7, 3, W[6]),
        (8, 3, CW[4]),
        (6, 4, CW[5]),
        (7, 4, W[6]),
        (8, 4, CW[3]),
        (9, 4, CW[1]),
        # Knit crown (y=5..7)
        (5, 5, NV[2]),
        (6, 5, BL[4]),
        (7, 5, BL[3]),
        (8, 5, BL[2]),
        (9, 5, NV[2]),
        (10, 5, NV[1]),
        (4, 6, NV[1]),
        (5, 6, BL[4]),
        (6, 6, BL[5]),
        (7, 6, BL[3]),
        (8, 6, BL[3]),
        (9, 6, BL[2]),
        (10, 6, NV[1]),
        (11, 6, NV[0]),
        # Fair-isle knit pattern stripe (y=7)
        (4, 7, NV[1]),
        (5, 7, W[5]),
        (6, 7, RD[4]),
        (7, 7, W[6]),
        (8, 7, RD[3]),
        (9, 7, CW[3]),
        (10, 7, NV[2]),
        (11, 7, NV[0]),
        # Ribbed folded cuff (y=8..9)
        (3, 8, NV[1]),
        (4, 8, BL[4]),
        (5, 8, BL[3]),
        (6, 8, BL[4]),
        (7, 8, BL[2]),
        (8, 8, BL[3]),
        (9, 8, NV[2]),
        (10, 8, BL[2]),
        (11, 8, NV[1]),
        (12, 8, NV[0]),
        (3, 9, NV[0]),
        (4, 9, NV[2]),
        (5, 9, BL[2]),
        (6, 9, NV[2]),
        (7, 9, NV[1]),
        (8, 9, NV[2]),
        (9, 9, NV[1]),
        (10, 9, NV[0]),
        (11, 9, NV[0]),
    ]
    for px, py, pc in beanie:
        _px(im, px, py, pc)

    return im


# ---------------------------------------------------------------------------
# 4. frosted-pine (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_frosted_pine() -> Image.Image:
    """Organic multi-tiered evergreen pine following mc-c-city-tree-keyaki cluster craft."""
    w, h = 32, 48
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    FL = R["foliage"]
    GR = R["green"]
    MD = R["midori"]
    WD = R["wood"]
    DW = R["darkwood"]
    AS = R["asphalt"]
    PV = R["pavement"]

    # 1. Grounded opaque jagged-edge cast shadow (keyaki style, y=40..46, x=4..29)
    for y in range(40, 47):
        for x in range(4, 30):
            dx = (x - 17.0) / 11.8
            dy = (y - 43.3) / 3.1
            # Jagged pixel teeth around perimeter like keyaki
            tooth = 0.12 * (((x * 3 + y * 5) % 3) - 1)
            if dx * dx + dy * dy <= 1.0 + tooth:
                c = AS[0] if (dx * dx + dy * dy) < 0.72 else PV[0]
                _px(im, x, y, c)

    # 2. Textured furrowed pine bark trunk (x=13..18, y=32..44) with flared roots
    for y in range(32, 45):
         flare = 1 if y >= 41 else (2 if y >= 43 else 0)
         x0 = 13 - (1 if y >= 42 else 0)
         x1 = 18 + flare
         for x in range(x0, x1 + 1):
             if x == x0:
                 c = DW[1]
             elif x == x1:
                 c = DW[0]
             elif x == x0 + 1:
                 c = WD[4] if (y % 3 != 0) else WD[3]
             elif x == x0 + 2:
                 c = WD[3] if (y % 2 == 0) else DW[3]
             elif x == x0 + 3:
                 c = DW[2] if (y % 4 != 1) else WD[2]
             else:
                 c = DW[1]
             _px(im, x, y, c)
    # Bark knot & root detail
    _px(im, 15, 39, DW[0])
    _px(im, 14, 38, WD[5])
    _px(im, 12, 43, WD[3])
    _px(im, 11, 44, DW[2])

    # 3. Snow-banked root pillow hugging base of trunk (x=8..24, y=42..45)
    snow_root = [
        (10, 42, CW[5]), (11, 42, W[6]), (12, 42, CW[4]), (13, 42, CW[3]),
        (18, 43, CW[3]), (19, 43, GL[6]), (20, 43, GL[5]),
        (9, 43, CW[4]), (10, 43, W[6]), (11, 43, CW[5]), (12, 43, CW[4]), (13, 43, GL[6]), (14, 43, GL[5]),
        (8, 44, CW[2]), (9, 44, CW[4]), (10, 44, CW[3]), (11, 44, GL[6]), (12, 44, GL[5]), (13, 44, TL[5]),
        (15, 44, CW[3]), (16, 44, GL[5]), (17, 44, TL[5]), (18, 44, GL[5]), (19, 44, TL[4]), (20, 44, TL[3]), (21, 44, TL[2]),
        (9, 45, CW[0]), (10, 45, TL[3]), (11, 45, TL[2]), (16, 45, TL[2]), (17, 45, TL[2]), (18, 45, TL[2]),
    ]
    for px, py, pc in snow_root:
        _px(im, px, py, pc)

    # 4. Multi-tiered organic pine bough clusters (bottom tier -> crown spire)
    # Each cluster is (cx, cy, rx, ry, snow_bias, tier_id)
    # Drawn back-to-front / bottom-to-top so upper boughs & their snow pillows overhang lower tiers!
    clusters: list[tuple[float, float, float, float, float, int]] = [
        # Tier 4 (lowest wide bough skirt, y ~ 27..38)
        (7.5, 32.8, 5.6, 4.4, 0.50, 4),
        (24.2, 33.0, 5.5, 4.3, 0.44, 4),
        (12.2, 33.8, 5.4, 4.5, 0.48, 4),
        (19.6, 33.8, 5.4, 4.5, 0.42, 4),
        (15.8, 34.4, 5.8, 4.4, 0.52, 4),
        # Tier 3 (lower-mid boughs, y ~ 19..30)
        (8.8, 24.8, 5.2, 4.2, 0.55, 3),
        (22.8, 25.0, 5.1, 4.1, 0.46, 3),
        (13.2, 25.8, 5.3, 4.3, 0.54, 3),
        (18.6, 25.8, 5.2, 4.2, 0.48, 3),
        (15.8, 23.6, 5.6, 4.0, 0.58, 3),
        # Tier 2 (upper-mid boughs, y ~ 11..21)
        (10.6, 16.8, 4.8, 3.9, 0.58, 2),
        (21.0, 17.0, 4.7, 3.9, 0.50, 2),
        (14.2, 17.6, 4.9, 4.0, 0.56, 2),
        (17.8, 17.5, 4.8, 3.9, 0.52, 2),
        (15.8, 15.2, 5.0, 3.8, 0.62, 2),
        # Tier 1 (crown boughs & snowy leader spire, y ~ 2..13)
        (12.8, 10.2, 4.0, 3.4, 0.60, 1),
        (18.8, 10.4, 3.9, 3.4, 0.52, 1),
        (15.8, 9.6, 4.3, 3.6, 0.64, 1),
        (15.8, 5.4, 3.1, 3.4, 0.68, 0),
    ]

    for idx, (cx, cy, rx, ry, snow_cov, tier) in enumerate(clusters):
        # Cast dark evergreen under-shadow onto the tier below first
        if tier < 4:
            for y in range(int(cy), min(h - 9, int(cy + ry + 2))):
                for x in range(max(1, int(cx - rx)), min(w - 1, int(cx + rx + 1))):
                    nx = (x - cx) / (rx * 0.95)
                    ny = (y - (cy + 1.4)) / (ry * 0.95)
                    if nx * nx + ny * ny <= 0.92 and im.getpixel((x, y))[3] == 255:
                        cur = im.getpixel((x, y))
                        # Deepen underlying needles into rich interior shadow
                        if cur in (W[6], CW[5], CW[4], CW[3]):
                            _px(im, x, y, GL[5] if x < 16 else TL[4])
                        elif cur not in (FL[0], DW[0], DW[1]):
                            _px(im, x, y, FL[0] if (x + y) % 2 == 0 else FL[1])

        x0 = max(1, int(math.floor(cx - rx - 1)))
        x1 = min(w - 2, int(math.ceil(cx + rx + 1)))
        y0 = max(1, int(math.floor(cy - ry - 1)))
        y1 = min(h - 9, int(math.ceil(cy + ry + 1)))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Organic pine needle tuft silhouette modulation (not smooth ellipse!)
                ang = math.atan2(ny, nx)
                tuft = 0.13 * math.sin(ang * 5.0 + idx * 1.7) + 0.08 * math.cos(
                    ang * 8.0 - idx * 1.1
                )
                # Drooping pine bough lower tips
                if ny > 0.2:
                    tuft += 0.10 * math.cos((x - cx) * 1.45 + idx)
                r2 = nx * nx + ny * ny
                limit = 1.0 + tuft
                if r2 > limit:
                    continue

                nz = math.sqrt(max(0.0, 1.0 - min(1.0, r2 / max(0.4, limit))))
                is_rim = r2 > (limit - 0.23)
                # Top-left directional light
                light = -0.48 * nx - 0.62 * ny + 0.58 * nz
                # Sculpted scalloped snow line across upper portion of the pine bough
                scallop = 0.18 * math.sin((x - cx) * 1.15 + idx * 0.9)
                snow_line = -0.05 + (snow_cov - 0.50) * 0.9 + scallop

                is_snow = ny <= snow_line and not (is_rim and ny > snow_line - 0.15)

                if is_snow:
                    if is_rim and ny < -0.25:
                        c = CW[4] if nx <= 0.15 else CW[2]
                    elif is_rim:
                        c = CW[1] if nx <= 0 else TL[3]
                    elif ny > snow_line - 0.22:
                        # Icy blue underside lip of snow pillow overhanging needles
                        c = GL[6] if nx < -0.1 else (GL[5] if nx < 0.35 else TL[5])
                    else:
                        if light > 0.66:
                            c = W[6]
                        elif light > 0.44:
                            c = CW[5]
                        elif light > 0.24:
                            c = CW[4]
                        else:
                            c = GL[6] if nx < 0.2 else CW[3]
                else:
                    # Rich evergreen pine needle clusters (foliage + midori + green)
                    n_tex = _hash2(x, y, 101 + idx)
                    if is_rim:
                        if ny < 0 and nx < 0:
                            c = FL[2]
                        elif ny > 0.45:
                            c = FL[0]
                        else:
                            c = FL[1] if nx < 0.3 else FL[0]
                    else:
                        if light > 0.36:
                            c = MD[4] if n_tex > 0.45 else GR[3]
                        elif light > 0.16:
                            c = FL[3] if n_tex > 0.4 else MD[3]
                        elif light > -0.04:
                            c = FL[2] if n_tex > 0.35 else MD[2]
                        elif light > -0.22:
                            c = FL[1]
                        else:
                            c = FL[0]
                _px(im, x, y, c)

    # 5. Hand-crafted pine leader tip & crisp needle/snow cluster accents
    leader = [
        (15, 1, CW[3]),
        (15, 2, W[6]), (16, 2, CW[4]),
        (14, 3, CW[5]), (15, 3, W[6]), (16, 3, CW[3]), (17, 3, CW[1]),
    ]
    for px, py, pc in leader:
        _px(im, px, py, pc)

    # Frosted pine needle tufts peeking through between snow pillows for organic richness
    needle_tufts = [
        (14, 7, MD[4]), (15, 8, FL[2]), (17, 8, FL[1]),
        (11, 13, MD[4]), (12, 14, FL[3]), (16, 13, FL[2]), (19, 14, FL[1]),
        (9, 21, MD[4]), (10, 22, FL[3]), (15, 21, MD[3]), (21, 22, FL[1]),
        (7, 29, MD[4]), (8, 30, FL[3]), (13, 30, MD[3]), (14, 31, FL[2]),
        (18, 30, FL[2]), (23, 30, FL[1]), (24, 31, FL[0]),
    ]
    for px, py, pc in needle_tufts:
        _px(im, px, py, pc)

    return im


# ---------------------------------------------------------------------------
# 5. salt-grit-bin (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_salt_grit_bin() -> Image.Image:
    w, h = 32, 16
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    YL = R["yellow"]
    OR = R["orange"]
    ST = R["steel"]
    KR = R["kuro"]
    AS = R["asphalt"]
    PV = R["pavement"]
    CN = R["concrete"]
    SW = R["straw"]

    # 1. Grounded opaque cast shadow offset bottom-right (x=4..30, y=13..15)
    _hline(im, 5, 29, 14, PV[0])
    _hline(im, 6, 28, 15, AS[0])
    for sy in range(10, 15):
        _px(im, 28, sy, PV[0])
        if sy >= 11:
            _px(im, 29, sy, PV[0])
    _px(im, 30, 13, PV[0])
    _px(im, 30, 14, AS[0])

    # 2. Heavy-duty molded yellow municipal chest body (x=3..27, y=6..14)
    # Recessed forklift skids / feet at y=14 (left foot x=4..9, right foot x=21..26)
    _hline(im, 4, 9, 14, YL[0])
    _hline(im, 5, 8, 13, YL[1])
    _hline(im, 21, 26, 14, YL[0])
    _hline(im, 22, 25, 13, YL[1])
    # Dark clearance gap under middle of chest
    _hline(im, 10, 20, 14, AS[0])

    # Main front wall & beveled side corners (y=7..13, x=3..27)
    for y in range(7, 14):
        for x in range(3, 28):
            if y == 13 and (x == 3 or x == 27):
                continue  # Chamfered bottom corners
            if x == 3:
                c = YL[1] if y < 12 else YL[0]  # Warm dark brown-gold material outline
            elif x == 4:
                c = YL[4] if y < 11 else YL[3]  # Sunlit left corner chamfer
            elif x == 27:
                c = YL[0]  # Right shaded outline
            elif x == 26:
                c = YL[1]  # Right shaded 3/4 bevel
            elif y == 13:
                c = YL[0]  # Bottom sill outline
            elif y == 7:
                c = YL[1]  # Under-lid cast shadow groove
            else:
                c = YL[3] if x < 20 else YL[2]
            _px(im, x, y, c)

    # 3. Molded front vertical reinforcement ribs/panels (3 recessed/embossed bays)
    for rx0, rx1 in [(6, 9), (13, 17), (21, 24)]:
        for y in range(9, 13):
            _px(im, rx0, y, YL[4] if rx0 < 20 else YL[3])  # Left rib highlight
            for mx in range(rx0 + 1, rx1):
                _px(im, mx, y, YL[2] if y < 12 else YL[1])  # Recessed panel face
            _px(im, rx1, y, YL[1] if rx1 < 20 else YL[0])  # Right rib shadow
        _hline(im, rx0, rx1, 8, YL[1])  # Top recess shadow

    # 4. Sloped 3/4 hinged lid (x=2..28, y=1..7 — ~40% height clearly visible top plane!)
    # Draw exposed yellow molded lid first, then drape sculpted snow cap on top
    for y in range(2, 7):
        x_left = 4 if y == 2 else (3 if y == 3 else 2)
        x_right = 26 if y == 2 else (27 if y == 3 else 28)
        for x in range(x_left, x_right + 1):
            if y == 2:
                c = YL[1]
            elif y == 6:
                # Front thick molded yellow lid lip overhang
                if x in (2, 28):
                    c = YL[0]
                elif x < 11:
                    c = YL[4]
                elif x < 22:
                    c = YL[3]
                else:
                    c = OR[2]
            elif x == x_left:
                c = YL[2]
            elif x == x_right:
                c = YL[0]
            else:
                # Sloped 3/4 yellow top plane with molded lid channels
                c = YL[5] if (y == 3 and x < 16) else (YL[4] if x < 21 else YL[3])
                if x in (9, 15, 21) and y in (3, 4, 5):
                    c = YL[3] if x < 20 else YL[2]  # Molded lid stiffener ridges
            _px(im, x, y, c)

    # Dark recess grab-handle slot & galvanized steel clasp latch at center front (x=12..18)
    _hline(im, 12, 18, 7, KR[0])
    _hline(im, 13, 17, 8, KR[1])
    # Steel hasp latch straddling lid & body (x=14..16, y=6..9)
    _px(im, 14, 6, ST[5])
    _px(im, 15, 6, ST[6])
    _px(im, 16, 6, ST[3])
    _px(im, 14, 7, ST[4])
    _px(im, 15, 7, ST[5])
    _px(im, 16, 7, ST[2])
    _px(im, 15, 8, ST[4])
    _px(im, 15, 9, ST[1])

    # 5. Sculpted snow cap blanketing the sloped lid with exposed yellow corner & icy overhang
    # Left-to-center thick snow drift (x=3..24, y=1..6), leaving right-front yellow corner peeking out
    snow_lid: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for x in range(3, 26):
        if x < 5:
            ty, by = 2, 5
        elif x < 18:
            ty = 1 if 7 <= x <= 15 else 2
            by = 6 if x in (7, 8, 9, 18, 19) else 5
        elif x < 23:
            ty, by = 2, 5
        else:
            ty, by = 2, 4
        for y in range(ty, by + 1):
            if y == ty:
                c = CW[4] if x < 16 else CW[2]
                if 8 <= x <= 13:
                    c = CW[5]
            elif y == by:
                c = GL[5] if x < 16 else TL[4]
            elif y == ty + 1:
                c = W[6] if x < 15 else CW[5]
            elif y == ty + 2:
                c = CW[5] if x < 13 else CW[4]
            else:
                c = GL[6] if (x + y) % 2 == 0 else CW[3]
            snow_lid.append((x, y, c))

    for px, py, pc in snow_lid:
        _px(im, px, py, pc)

    # Tiny icy overhang drip on left & right of latch + coarse road-salt grit spill at base
    _px(im, 8, 7, GL[6])
    _px(im, 9, 7, TL[4])
    _px(im, 19, 6, GL[6])
    _px(im, 19, 7, GL[4])
    for gx, gy, gc in [
        (3, 14, CW[4]),
        (4, 15, CN[5]),
        (11, 15, SW[4]),
        (13, 15, CN[4]),
        (16, 15, SW[3]),
        (19, 15, CW[3]),
    ]:
        _px(im, gx, gy, gc)

    return im


# ---------------------------------------------------------------------------
# 6. icicle-lamp (16x48, 1x3)
# ---------------------------------------------------------------------------
def build_icicle_lamp() -> Image.Image:
    w, h = 16, 48
    im = Image.new("RGBA", (w, h), CLEAR)

    W = R["white"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TL = R["tile"]
    KR = R["kuro"]
    ST = R["steel"]
    YL = R["yellow"]
    OR = R["orange"]
    CR = R["cream"]
    AS = R["asphalt"]
    PV = R["pavement"]

    # 1. Grounded cast shadow stretching bottom-right from plinth (x=5..15, y=44..47)
    for y in range(44, 48):
        x_end = 14 if y in (44, 47) else 15
        for x in range(5, x_end + 1):
            if y == 47 and x < 7:
                continue
            _px(im, x, y, AS[0] if x < 13 and y < 47 else PV[0])

    # 2. Ornate stepped cast-iron plinth & pedestal (x=4..11, y=37..46)
    # Lower wide foot (x=4..11, y=43..46)
    for y in range(43, 47):
        for x in range(4, 12):
            if y == 46 and x in (4, 11):
                continue
            if x == 4:
                c = KR[1]
            elif x == 5:
                c = ST[3] if y < 45 else ST[2]
            elif x in (6, 7):
                c = KR[2] if y == 43 else KR[1]
            elif x in (8, 9):
                c = KR[1] if y == 43 else KR[0]
            else:
                c = KR[0]
            _px(im, x, y, c)

    # Pedestal shaft with recessed vertical flute (x=5..10, y=38..42)
    for y in range(38, 43):
        _px(im, 5, y, KR[1])
        _px(im, 6, y, ST[3])
        _px(im, 7, y, KR[2] if y in (38, 42) else KR[1])
        _px(im, 8, y, ST[1] if y not in (38, 42) else KR[2])
        _px(im, 9, y, KR[1])
        _px(im, 10, y, KR[0])
    # Molded upper pedestal collar (x=5..10, y=37)
    _hline(im, 5, 10, 37, KR[1])
    _px(im, 6, 37, ST[4])
    _px(im, 7, 37, ST[3])

    # Snow pillows dusted onto pedestal shoulder & foot base
    plinth_snow = [
        (5, 37, CW[4]), (6, 37, W[6]), (7, 37, CW[5]), (8, 37, GL[6]),
        (5, 38, GL[5]), (6, 38, CW[3]),
        (4, 43, CW[5]), (5, 43, W[6]), (6, 43, CW[4]), (7, 43, GL[5]),
        (3, 45, CW[3]), (4, 45, W[6]), (5, 45, CW[4]), (6, 45, GL[6]), (7, 45, TL[4]),
        (3, 46, CW[1]), (4, 46, CW[3]), (5, 46, GL[5]), (10, 45, CW[3]), (11, 45, TL[4]),
    ]
    for px, py, pc in plinth_snow:
        _px(im, px, py, pc)

    # 3. Fluted dark-iron post (x=6..9, y=17..36) with decorative ring & scroll brackets
    for y in range(17, 37):
        _px(im, 6, y, KR[1])
        _px(im, 7, y, ST[3] if y % 2 == 0 else ST[4])  # Crisp fluted left highlight
        _px(im, 8, y, KR[2] if y % 3 == 0 else ST[1])
        _px(im, 9, y, KR[0])

    # Mid-post ornamental ring collar at y=27..28 with tiny snow speck
    for x, c in [(5, KR[1]), (6, ST[4]), (7, ST[5]), (8, ST[2]), (9, KR[1]), (10, KR[0])]:
        _px(im, x, 27, c)
    _px(im, 6, 26, CW[5])
    _px(im, 7, 26, GL[6])
    _hline(im, 6, 9, 28, KR[0])

    # Ornate wrought-iron scroll corbel brackets under lantern (y=16..19, x=4..11)
    brackets = [
        (4, 17, ST[3]), (5, 17, KR[2]), (10, 17, KR[1]), (11, 17, KR[0]),
        (4, 18, KR[1]), (5, 19, ST[2]), (10, 19, KR[0]), (11, 18, KR[0]),
        (4, 16, CW[5]),  # Snow fleck on left scroll
    ]
    for px, py, pc in brackets:
        _px(im, px, py, pc)

    # 4. Lantern lower cup & warm glowing amber frosted glass cage (y=8..16, x=4..11)
    # Tapered lower iron cup (y=15..16)
    _hline(im, 5, 10, 16, KR[0])
    _px(im, 6, 16, ST[3])
    _px(im, 7, 16, ST[2])
    _hline(im, 4, 11, 15, KR[1])
    _px(im, 5, 15, ST[3])
    _px(im, 11, 15, KR[0])

    # Warm glowing amber glass panes (y=8..14, x=4..11) framed by 3/4 vertical mullions
    for y in range(8, 15):
        for x in range(4, 12):
            # Vertical iron cage bars at x=4 (left), x=8 (front-center corner), x=11 (right)
            if x == 4:
                c = ST[2] if y < 12 else KR[1]
            elif x == 8:
                c = KR[1] if y < 13 else KR[0]
            elif x == 11:
                c = KR[0]
            else:
                # Glowing incandescent mantle core around (6..7, 10..11) & (9, 10..11)
                dist = abs(x - 6.7) * 0.75 + abs(y - 10.6) * 0.85
                if y == 8:
                    c = OR[2]  # Under-eave warm shadow
                elif y == 14 and x in (5, 10):
                    c = GL[6] if x == 5 else GL[5]  # Frosted icy rim at bottom corners of pane
                elif dist < 1.3:
                    c = CR[6]
                elif dist < 2.1:
                    c = YL[5]
                elif dist < 2.9:
                    c = YL[4]
                elif dist < 3.7:
                    c = OR[4]
                else:
                    c = OR[3]
            _px(im, x, y, c)

    # 5. Tiered dark-iron lantern hood + thick sculpted snow cap (y=1..8, x=2..13)
    # Iron finial spire peeking out at top (x=7..8, y=1..2)
    _px(im, 7, 1, ST[4])
    _px(im, 8, 1, KR[1])
    _px(im, 7, 2, CW[5])
    _px(im, 8, 2, ST[2])

    # Iron eave brim at y=7..8 (x=2..13)
    _hline(im, 2, 13, 7, KR[1])
    _px(im, 3, 7, ST[3])
    _px(im, 4, 7, ST[4])
    _px(im, 13, 7, KR[0])
    _hline(im, 3, 12, 8, KR[0])

    # Thick sculpted snow cap blanketing the sloped lantern roof (y=3..7, x=2..12)
    hood_snow = [
        (6, 3, CW[5]), (7, 3, W[6]), (8, 3, CW[4]), (9, 3, CW[2]),
        (4, 4, CW[5]), (5, 4, W[6]), (6, 4, W[6]), (7, 4, CW[5]), (8, 4, CW[4]), (9, 4, CW[3]), (10, 4, CW[1]),
        (3, 5, CW[4]), (4, 5, W[6]), (5, 5, CW[5]), (6, 5, CW[4]), (7, 5, CW[4]), (8, 5, GL[6]), (9, 5, GL[5]), (10, 5, TL[5]), (11, 5, KR[2]),
        (2, 6, CW[3]), (3, 6, CW[5]), (4, 6, CW[4]), (5, 6, GL[6]), (6, 6, CW[3]), (7, 6, GL[5]), (8, 6, GL[5]), (9, 6, TL[5]), (10, 6, TL[4]), (11, 6, ST[2]), (12, 6, KR[1]),
        (2, 7, GL[6]), (5, 7, CW[4]), (6, 7, GL[5]), (9, 7, GL[5]),
    ]
    for px, py, pc in hood_snow:
        _px(im, px, py, pc)

    # 6. Glistening pale blue-white icicles hanging beneath the hood eaves!
    # Left outer icicle (x=2, y=8..12 — 5px long glistening spire!)
    for py, pc in [(8, W[6]), (9, GL[6]), (10, GL[6]), (11, GL[5]), (12, GL[4])]:
        _px(im, 2, py, pc)
    # Left-inner short icicle (x=3, y=8..10)
    for py, pc in [(8, CW[5]), (9, GL[6]), (10, GL[5])]:
        _px(im, 3, py, pc)
    # Front-left pane icicle overlapping upper glass (x=6, y=8..10)
    for py, pc in [(8, W[6]), (9, GL[6]), (10, GL[5])]:
        _px(im, 6, py, pc)
    # Right-front icicle (x=12, y=8..11)
    for py, pc in [(8, CW[5]), (9, GL[6]), (10, GL[5]), (11, GL[4])]:
        _px(im, 12, py, pc)
    # Right outer icicle (x=13, y=8..13 — 6px dramatic winter icicle!)
    for py, pc in [(8, CW[4]), (9, GL[6]), (10, GL[5]), (11, GL[5]), (12, GL[4]), (13, TL[4])]:
        _px(im, 13, py, pc)

    return im


BUILDERS: list[tuple[str, Callable[[], Image.Image]]] = [
    ("snowbank-sm", build_snowbank_sm),
    ("snowbank-lg", build_snowbank_lg),
    ("snowman", build_snowman),
    ("frosted-pine", build_frosted_pine),
    ("salt-grit-bin", build_salt_grit_bin),
    ("icicle-lamp", build_icicle_lamp),
]


def save_qa_contact_sheet(paths: list[Path], out_path: Path, scale: int = 4) -> None:
    cols = 3
    rows = (len(paths) + cols - 1) // cols
    cell_w, cell_h = 240, 236
    bg = R["asphalt"][0]
    card_bg = R["asphalt"][2]
    card_border = R["pavement"][3]
    text_col = R["coolwhite"][5]

    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), bg)
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=card_bg,
            outline=card_border,
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=text_col)
        up = im.resize((w * scale, h * scale), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 24 + ((cell_h - 32) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    written: list[Path] = []
    all_ok = True

    print(f"Loaded palette {PALETTE_PATH.name}: {len(allowed)} locked RGB colors")
    for slug, builder in BUILDERS:
        im = builder()
        out_png = OUT_ROOT / slug / f"{slug}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_png)
        written.append(out_png)

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"[{status}] {slug:14s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False

    save_qa_contact_sheet(written, QA_SHEET_PATH, scale=4)
    print(f"Saved 4x QA contact sheet -> {QA_SHEET_PATH}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
