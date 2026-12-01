#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Gothic Manor Interior (Wave 3)
Generates 10 crisp 3/4 pixel-art gothic manor interior sprites locked strictly
to harness/object-gen-v2/palettes/fable-city.json (zero #000000, binary alpha).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAL_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PAL_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = _load_ramps()

RGBA = tuple[int, int, int, int]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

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
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, format="PNG")
        return out


def _draw_flame(c: Canvas, cx: int, top_y: int, tall: bool = True) -> None:
    """Crisp pixel candle flame matching gm-c-altar anchor."""
    if tall:
        c.px(cx, top_y, R["orange"][3])
        c.px(cx, top_y + 1, R["yellow"][4])
        c.px(cx + 1, top_y + 1, R["orange"][4])
        c.px(cx, top_y + 2, R["white"][6])
        c.px(cx + 1, top_y + 2, R["yellow"][5])
        c.px(cx, top_y + 3, R["yellow"][5])
        c.px(cx + 1, top_y + 3, R["orange"][3])
    else:
        c.px(cx, top_y, R["orange"][4])
        c.px(cx, top_y + 1, R["yellow"][5])
        c.px(cx + 1, top_y + 1, R["orange"][3])
        c.px(cx, top_y + 2, R["white"][6])
        c.px(cx + 1, top_y + 2, R["yellow"][4])


# ---------------------------------------------------------------------------
# 1. gm-c-fireplace-n.png — 48x64 (3x4 tiles)
# ---------------------------------------------------------------------------
def gen_fireplace_n() -> Path:
    c = Canvas(48, 64)
    K = R["kuro"]
    P = R["pavement"]
    ST = R["stone"]
    DK = R["darkwood"]
    BR = R["brick"]
    MP = R["maple"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    CR = R["cream"]
    SL = R["steel"]
    INK = R["ink"]

    # Ground opaque shadow under hearth slab (bottom + right 3/4 bias)
    c.rect(2, 61, 46, 62, INK[0])
    c.hline(3, 47, 63, K[0])
    c.vline(47, 58, 63, K[0])

    # --- Upper Chimney Breast (x=6..41, y=0..25) ---
    # Stepped gothic crown cornice (y=0..3, x=4..43)
    c.hline(4, 43, 0, K[0])
    c.hline(4, 43, 1, ST[4])
    c.hline(30, 43, 1, P[3])
    c.px(4, 1, K[1])
    c.px(43, 1, K[0])
    c.hline(5, 42, 2, P[2])
    c.hline(5, 22, 2, ST[3])
    c.px(5, 2, K[1])
    c.px(42, 2, K[0])
    c.hline(6, 41, 3, K[1])

    # Ashlar dark-stone courses on chimney breast (y=4..25, x=6..41)
    c.rect(6, 4, 41, 25, P[2])
    # Right side depth return of chimney (x=41..42)
    c.vline(6, 4, 25, K[0])
    c.vline(7, 4, 25, P[3])
    c.vline(40, 4, 25, P[1])
    c.vline(41, 4, 25, K[1])
    c.vline(42, 4, 25, K[0])

    # Staggered stone block courses & bevels
    course_ys = [4, 9, 14, 19, 24]
    for idx, cy in enumerate(course_ys):
        c.hline(7, 40, cy, K[1])
        if cy + 1 <= 25:
            c.hline(7, 26, cy + 1, P[3])
            c.hline(27, 40, cy + 1, K[4])
        offset = 4 if (idx % 2 == 0) else 8
        y_end = min(25, cy + 4)
        for jx in range(7 + offset, 40, 8):
            c.vline(jx, cy, y_end, K[1])
            if jx + 1 < 40 and cy + 1 <= y_end:
                c.px(jx + 1, cy + 1, ST[4] if jx < 24 else P[3])
            if jx - 1 > 7:
                c.vline(jx - 1, cy + 1, y_end, P[1])

    # Flanking recessed Gothic lancet blind-tracery panels (left x=9..13, right x=34..38, y=6..23)
    for lx in (9, 34):
        # Pointed lancet top
        c.hline(lx + 1, lx + 3, 6, K[0])
        c.px(lx + 2, 5, K[0])
        c.rect(lx, 7, lx + 4, 22, K[1])
        c.rect(lx + 1, 8, lx + 3, 21, K[2])
        c.vline(lx, 7, 22, K[0])
        c.vline(lx + 4, 7, 22, P[3] if lx < 20 else K[4])
        c.hline(lx, lx + 4, 23, ST[3])
        # Inner trefoil stone rib
        c.px(lx + 2, 7, P[2])
        c.px(lx + 1, 9, K[0])
        c.px(lx + 3, 9, K[0])
        c.vline(lx + 2, 10, 21, K[1])

    # --- Crimson Tapestry Crest above Mantel (x=16..31, y=5..22) ---
    # Brass hanging rod & finials
    c.hline(14, 33, 5, YL[2])
    c.hline(15, 25, 5, YL[3])
    c.px(14, 4, YL[4])
    c.px(14, 5, YL[3])
    c.px(33, 4, YL[3])
    c.px(33, 5, YL[1])
    # Cast shadow right/below tapestry
    c.vline(32, 6, 20, K[0])
    # Tapestry velvet body
    for y in range(6, 20):
        c.hline(16, 31, y, MP[2])
        c.hline(17, 23, y, MP[3])
        c.px(18, y, RD[2] if y < 15 else MP[3])
        c.px(30, y, MP[1])
        # Gold bullion vertical borders
        c.px(16, y, MP[0])
        c.px(17, y, YL[2] if y % 2 == 0 else YL[3])
        c.px(30, y, YL[1] if y % 2 == 0 else YL[2])
        c.px(31, y, MP[0])

    # Pointed triple-swallowtail hem (y=19..22)
    for dx, depth in enumerate([1, 2, 2, 1, 0, 1, 2, 3, 3, 2, 1, 0, 1, 2, 2, 1]):
        tx = 16 + dx
        bot = 19 + depth
        for ty in range(19, bot):
            c.px(tx, ty, MP[2] if dx < 9 else MP[1])
        c.px(tx, bot, YL[3] if dx % 2 == 0 else YL[2])
        if bot + 1 <= 23:
            c.px(tx, bot + 1, K[0])

    # Embroidered Antique-Gold Gothic Fleur-de-lis / Escutcheon Crest (center x=20..27, y=8..17)
    c.rect(21, 9, 26, 15, MP[1])
    c.hline(21, 26, 8, YL[3])
    c.vline(20, 9, 14, YL[3])
    c.vline(27, 9, 14, YL[2])
    c.hline(21, 26, 15, YL[2])
    c.hline(22, 25, 16, YL[2])
    c.hline(23, 24, 17, YL[3])
    # Gold fleur-de-lis inside shield
    c.vline(23, 10, 14, YL[4])
    c.vline(24, 10, 14, YL[3])
    c.px(23, 9, YL[5])
    c.px(21, 11, YL[4])
    c.px(22, 12, YL[3])
    c.px(26, 11, YL[3])
    c.px(25, 12, YL[2])
    c.hline(22, 25, 13, YL[4])

    # --- 3/4 Carved Stone Mantelpiece (y=26..35, x=2..45) ---
    # 4px-deep 3/4 Horizontal Top Shelf Surface (y=26..29)
    c.hline(3, 44, 25, K[0])
    c.hline(2, 45, 26, ST[4])
    c.hline(28, 45, 26, P[4])
    c.px(2, 26, K[0])
    c.px(45, 26, K[0])
    c.rect(2, 27, 45, 28, ST[3])
    c.rect(4, 27, 26, 28, ST[4])
    c.vline(2, 27, 29, K[0])
    c.vline(45, 27, 29, K[0])
    # Crisp sunlit front lip of mantel top
    c.hline(3, 32, 29, ST[5])
    c.hline(33, 44, 29, ST[4])
    # Mantel overhang shadow & carved gothic quatrefoil frieze (y=30..35)
    c.hline(2, 45, 30, P[1])
    c.px(2, 30, K[0])
    c.px(45, 30, K[0])
    c.hline(3, 44, 31, K[0])
    c.rect(4, 32, 43, 35, P[2])
    c.vline(3, 32, 35, K[0])
    c.vline(44, 32, 35, K[0])
    # Carved gothic rosettes along frieze
    for rx in range(6, 41, 6):
        c.rect(rx, 32, rx + 3, 34, K[1])
        c.px(rx + 1, 32, ST[4])
        c.px(rx + 2, 33, ST[3])
        c.px(rx + 1, 33, ST[5] if rx < 24 else ST[3])
        c.px(rx + 2, 32, P[2])
    c.hline(4, 43, 35, K[1])

    # Brass Candlesticks on Mantel Shelf (Left pair x=6..10, Right pair x=37..41) + Center Chalice
    for bx in (7, 39):
        # Brass stepped base on mantel top (y=27..28)
        c.hline(bx - 1, bx + 2, 28, YL[1])
        c.hline(bx - 1, bx + 1, 27, YL[3])
        c.px(bx + 2, 27, YL[2])
        # Turned brass stem & drip cup (y=23..26)
        c.vline(bx, 23, 26, YL[3])
        c.vline(bx + 1, 23, 26, YL[1])
        c.hline(bx - 1, bx + 2, 23, YL[3])
        c.px(bx + 2, 23, YL[2])
        # Cream wax taper (y=19..22)
        c.vline(bx, 19, 22, CR[6])
        c.vline(bx + 1, 19, 22, CR[4])
        # Glowing flame (y=15..18)
        _draw_flame(c, bx, 15, tall=True)

    # Small antique-brass gothic mantel clock / reliquary at center (x=22..25, y=23..28)
    c.rect(22, 24, 25, 28, YL[2])
    c.vline(22, 24, 28, YL[3])
    c.vline(25, 24, 28, YL[1])
    c.hline(23, 24, 23, YL[4])
    c.rect(23, 25, 24, 26, CR[5])
    c.px(23, 25, INK[1])
    c.hline(21, 26, 28, YL[1])

    # --- Pointed Arch Surround, Jamb Columns & Firebox (y=36..56, x=3..44) ---
    c.rect(4, 36, 43, 55, P[2])
    c.vline(3, 36, 55, K[0])
    c.vline(44, 36, 55, K[0])

    # Left (x=4..10) & Right (x=37..43) clustered gothic jamb columns + corbel capitals
    for col_x, is_left in ((4, True), (37, False)):
        # Corbel capital (y=36..38)
        c.rect(col_x, 36, col_x + 6, 38, ST[4] if is_left else ST[3])
        c.hline(col_x, col_x + 6, 38, K[1])
        # Fluted vertical shaft (y=39..52)
        for sy in range(39, 53):
            c.px(col_x, sy, ST[4] if is_left else P[2])
            c.px(col_x + 1, sy, ST[5] if is_left else ST[3])
            c.px(col_x + 2, sy, P[2])
            c.px(col_x + 3, sy, K[1])
            c.px(col_x + 4, sy, ST[3] if is_left else P[3])
            c.px(col_x + 5, sy, P[2] if is_left else P[1])
            c.px(col_x + 6, sy, K[1] if is_left else K[0])
        # Molded column plinth base (y=53..55)
        c.hline(col_x, col_x + 6, 53, ST[4] if is_left else ST[3])
        c.rect(col_x, 54, col_x + 6, 55, P[2] if is_left else P[1])

    # Pointed Gothic Arch Firebox Opening & Stone Voussoirs (x=11..36, y=36..55)
    # Arch profile: inner opening half-width widens from 1px at y=38 (apex) to 11px at y=46..55
    arch_half_w = {
        38: 1,
        39: 3,
        40: 5,
        41: 7,
        42: 8,
        43: 9,
        44: 10,
        45: 11,
    }
    for y in range(36, 56):
        hw = arch_half_w.get(y, 11 if y >= 46 else 0)
        left_open = 24 - hw
        right_open = 23 + hw
        # Stone arch ring (3px thick voussoir ring around opening)
        for x in range(11, 37):
            if y >= 38 and left_open <= x <= right_open:
                # Inside deep soot-darkened herringbone firebrick firebox
                if (x + y) % 4 == 0 and y < 50:
                    c.px(x, y, BR[0])
                elif y >= 47:
                    c.px(x, y, BR[1] if (x + y) % 3 == 0 else INK[0])
                else:
                    c.px(x, y, K[0] if (x * 3 + y) % 5 else INK[0])
            else:
                # Stone spandrel & arch voussoirs
                dist_to_open = min(abs(x - left_open), abs(x - right_open)) if y >= 38 else abs(x - 23)
                if dist_to_open <= 2 and y <= 47:
                    # Beveled gothic arch voussoir stones
                    if (x + y) % 4 == 0:
                        c.px(x, y, K[1])
                    else:
                        c.px(x, y, ST[4] if x < 24 else ST[3])
                elif dist_to_open == 0:
                    c.px(x, y, K[0])
                else:
                    c.px(x, y, P[3] if (x < 24 and y % 4 != 0) else P[2])
        if y >= 45:
            # Inner firebox jamb reveal with warm firelight bounce!
            c.px(left_open - 1, y, K[0])
            c.px(right_open + 1, y, R["rooftile"][3] if y >= 48 else ST[3])

    # Central keystone at arch apex (x=23..24, y=36..38)
    c.rect(23, 36, 24, 38, ST[5])
    c.px(24, 37, ST[3])
    c.vline(22, 36, 38, K[1])
    c.vline(25, 36, 38, K[1])

    # --- Warm Glowing Hearth Logs, Embers & Dancing Flames (x=14..33, y=41..55) ---
    # Warm firelight halo on lower firebrick wall
    for y in range(44, 53):
        for x in range(16, 32):
            if (x - 23.5) ** 2 / 49.0 + (y - 50.0) ** 2 / 36.0 <= 1.0:
                c.px(x, y, BR[2] if (x + y) % 2 == 0 else BR[1])

    # Bed of incandescent coals & embers (y=52..55, x=15..32)
    ember_row_colors = [RD[2], OR[2], OR[4], YL[4], OR[3], RD[3]]
    for y in range(52, 56):
        for x in range(15, 33):
            idx = (x * 5 + y * 7) % len(ember_row_colors)
            c.px(x, y, ember_row_colors[idx])
    c.hline(19, 28, 54, YL[4])
    c.px(22, 54, YL[5])
    c.px(25, 53, YL[5])

    # Crossed charred split oak logs (y=49..53, x=16..31)
    for dx in range(13):
        # Left-to-right slanting log
        lx = 16 + dx
        ly = 50 + (dx // 5)
        c.px(lx, ly, DK[1])
        c.px(lx, ly + 1, DK[0])
        if dx in (3, 6, 9):
            c.px(lx, ly, OR[3])  # glowing ember crack in bark
        # Right-to-left slanting log
        rx = 31 - dx
        ry = 49 + (dx // 5)
        c.px(rx, ry, DK[2] if dx < 6 else DK[1])
        c.px(rx, ry + 1, DK[0])
        if dx in (4, 7):
            c.px(rx, ry, OR[4])
    # Cut log end rings
    c.rect(15, 50, 16, 51, R["wood"][4])
    c.rect(31, 49, 32, 50, R["wood"][3])

    # Multi-tongued dancing flames (y=41..50, x=17..30)
    flame_cols = [
        (17, 47, 50),
        (18, 45, 50),
        (19, 46, 50),
        (20, 43, 50),
        (21, 42, 50),
        (22, 44, 50),
        (23, 40, 50),
        (24, 41, 50),
        (25, 43, 50),
        (26, 42, 50),
        (27, 44, 50),
        (28, 46, 50),
        (29, 45, 50),
        (30, 48, 50),
    ]
    for fx, ftop, fbot in flame_cols:
        span = max(1, fbot - ftop)
        for fy in range(ftop, fbot + 1):
            t = (fy - ftop) / span
            if t < 0.22:
                col = RD[3] if (fx + fy) % 2 == 0 else OR[3]
            elif t < 0.55:
                col = OR[4] if (fx % 2 == 0) else OR[5]
            elif t < 0.82:
                col = YL[4] if abs(fx - 23.5) > 2.5 else YL[5]
            else:
                col = R["white"][6] if abs(fx - 23.5) <= 2.5 else YL[5]
            c.px(fx, fy, col)

    # --- Wrought-Iron Fire Grate & Brass-Topped Andirons (y=47..55, x=14..33) ---
    # Horizontal iron basket rails (with gap cuts so glowing fire breathes through)
    for x in range(14, 34):
        c.px(x, 51, SL[1] if x % 2 == 0 else K[0])
        c.px(x, 55, K[0])
    # Vertical wrought-iron bars with warm orange rim-light
    for gx in (14, 17, 20, 23, 26, 29, 33):
        top_bar = 46 if gx in (14, 33) else 48
        for gy in range(top_bar, 56):
            c.px(gx, gy, K[0] if gx >= 23 else SL[1])
        if gx not in (14, 33):
            c.px(gx, 48, OR[3])  # heated iron tip
        else:
            # Brass finial atop wrought-iron andirons
            c.px(gx, 45, YL[4])
            c.px(gx, 46, YL[2])

    # --- Projecting 3/4 Stone Hearth Apron Slab (y=56..61, x=1..46) ---
    c.hline(1, 46, 56, ST[4])
    c.px(1, 56, K[0])
    c.px(46, 56, K[0])
    c.rect(2, 57, 45, 58, P[3])
    # Warm golden-orange firelight spilled onto center flagstones of hearth!
    c.rect(14, 56, 33, 58, ST[4])
    c.rect(17, 56, 30, 57, R["rooftile"][5])
    c.hline(20, 27, 56, YL[4])
    c.hline(16, 31, 58, ST[5])
    # Flagstone joints on hearth top
    for hx in (9, 16, 24, 31, 38):
        c.vline(hx, 56, 58, P[1] if hx in (9, 38) else ST[2])
    # Hearth front vertical riser (y=59..60)
    c.hline(2, 45, 59, P[2])
    c.hline(15, 32, 59, ST[3])
    c.hline(2, 45, 60, K[1])
    for hx in (9, 16, 24, 31, 38):
        c.vline(hx, 59, 60, K[0])
    c.vline(1, 57, 60, K[0])
    c.vline(46, 57, 60, K[0])

    return c.save("gm-c-fireplace-n.png")


# ---------------------------------------------------------------------------
# 2. gm-c-pew.png — 48x16 (3x1 tiles)
# ---------------------------------------------------------------------------
def gen_pew() -> Path:
    c = Canvas(48, 16)
    DK = R["darkwood"]
    WD = R["wood"]
    K = R["kuro"]
    INK = R["ink"]

    # Opaque floor shadow (bottom + 3/4 right offset)
    c.rect(3, 13, 46, 14, DK[0])
    c.hline(2, 47, 15, K[0])
    c.vline(46, 11, 15, K[0])
    c.vline(47, 13, 15, INK[0])

    # --- Molded Gothic Backrest Crest Rail (y=1..2, x=4..42) ---
    c.hline(4, 42, 0, DK[0])
    c.hline(4, 32, 1, WD[5])
    c.hline(33, 42, 1, WD[4])

    # --- Recessed Carved Gothic Backrest Bays (y=2..5, x=5..41) ---
    c.rect(5, 2, 41, 5, WD[3])
    for bx in (6, 15, 24, 33):
        # 8px carved linenfold / pointed-arch panel bay
        c.rect(bx, 2, bx + 6, 5, DK[2])
        c.hline(bx, bx + 6, 2, DK[1])
        # Gothic arched stiles inside bay
        c.px(bx + 1, 3, WD[2])
        c.px(bx + 3, 2, WD[3])
        c.vline(bx + 3, 3, 5, WD[2])
        c.px(bx + 5, 3, DK[3])
        c.hline(bx + 1, bx + 5, 5, DK[3])

    # --- Clearly Visible 3/4 Angled Wooden Seat Bench (y=6..10, 5px = 36% height!) ---
    c.hline(5, 41, 6, DK[2])  # Rear seat crease shadow
    c.hline(5, 34, 7, WD[4])
    c.hline(35, 41, 7, WD[3])
    # Lengthwise plank join + warm polished walnut top plane
    c.hline(5, 36, 8, WD[5])
    c.hline(37, 41, 8, WD[4])
    for gx in (12, 21, 30, 38):
        c.px(gx, 7, WD[3])
        c.px(gx + 3, 8, WD[4])
    # Sunlit bullnose front lip of seat bench (y=9)
    c.hline(5, 33, 9, WD[6])
    c.hline(34, 41, 9, WD[5])
    # Molded seat front apron (y=10..11)
    c.hline(5, 41, 10, WD[3])
    c.hline(5, 41, 11, DK[2])
    c.hline(5, 41, 12, DK[1])
    # Under-bench gothic arched brace cutouts + center trestle leg (x=22..24)
    c.rect(22, 11, 24, 14, DK[2])
    c.vline(22, 11, 14, WD[3])
    c.vline(24, 11, 14, DK[0])

    # --- Ornate Carved Gothic End-Panels / Cheek Standards (Left x=1..5, Right x=41..45) ---
    for ex, is_left in ((1, True), (41, False)):
        # Pointed gothic finial peaking at y=0
        c.px(ex + 2, 0, WD[6] if is_left else WD[5])
        c.px(ex + 1, 0, DK[0])
        c.px(ex + 3, 0, DK[0])
        # Upper standard pillar (y=1..5)
        c.rect(ex + 1, 1, ex + 3, 5, WD[4] if is_left else WD[3])
        c.vline(ex, 1, 13, DK[0])
        c.vline(ex + 4, 1, 13, DK[1] if is_left else DK[0])
        c.vline(ex + 1, 1, 5, WD[5] if is_left else WD[3])
        # Scrolled 3/4 armrest projection (y=5..8, widening forward)
        c.hline(ex + 1, ex + 3, 5, WD[5] if is_left else WD[4])
        c.rect(ex + 1, 6, ex + 3, 13, WD[3] if is_left else DK[3])
        c.px(ex + 1, 6, WD[6] if is_left else WD[4])
        c.px(ex + 2, 6, WD[5] if is_left else WD[3])
        # Carved gothic lancet recess on cheek panel (y=8..12)
        c.vline(ex + 2, 8, 12, DK[1])
        c.px(ex + 1, 9, WD[4] if is_left else WD[2])
        # Broad trestle shoe foot at y=13..14
        c.hline(ex, ex + 4, 13, WD[3] if is_left else DK[2])
        c.hline(ex, ex + 4, 14, DK[0])

    return c.save("gm-c-pew.png")


# ---------------------------------------------------------------------------
# 3. gm-c-armchair.png — 16x32 (1x2 tiles)
# ---------------------------------------------------------------------------
def gen_armchair() -> Path:
    c = Canvas(16, 32)
    CH = R["cha"]
    DK = R["darkwood"]
    MP = R["maple"]
    RD = R["red"]
    YL = R["yellow"]
    K = R["kuro"]
    INK = R["ink"]

    # Floor drop shadow (y=27..30, x=2..15)
    c.rect(3, 27, 14, 29, INK[0])
    c.hline(2, 14, 30, K[0])
    c.vline(14, 25, 30, K[0])

    # --- Carved Mahogany Crest & Gothic Ears (y=2..5, x=2..13) ---
    c.hline(4, 11, 2, CH[0])
    c.px(7, 1, CH[4])
    c.px(8, 1, YL[3])  # brass/gilded crestmedallion tip
    c.px(2, 2, CH[5])
    c.px(3, 2, CH[4])
    c.px(12, 2, CH[3])
    c.px(13, 2, CH[1])
    c.hline(3, 12, 3, CH[4])
    c.hline(9, 12, 3, CH[3])
    c.px(7, 3, YL[3])
    c.px(8, 3, CH[5])
    c.hline(3, 12, 4, CH[2])

    # --- Wingback Side Cheeks & Diamond-Tufted Crimson Velvet Backrest (y=4..16) ---
    # Mahogany outer wing frame
    c.vline(1, 5, 19, CH[0])
    c.vline(14, 5, 19, CH[0])
    # Left Wingback Cheek (x=2..3, y=4..15) — catches top-left light
    c.vline(2, 4, 14, CH[4])
    c.vline(3, 5, 15, RD[3])
    c.px(3, 5, RD[4])
    # Right Wingback Cheek (x=12..13, y=4..15) — richer shadow
    c.vline(12, 5, 15, MP[2])
    c.vline(13, 4, 14, CH[2])

    # Plush Diamond-Tufted Crimson Velvet Inner Back (x=4..11, y=5..15)
    for y in range(5, 16):
        for x in range(4, 12):
            if x <= 7 and y <= 10:
                col = RD[3] if (x + y) % 3 != 0 else MP[4]
            elif x <= 9 and y <= 13:
                col = MP[3]
            else:
                col = MP[2]
            c.px(x, y, col)
    # Deep diamond button tufts + velvet highlights
    for tx, ty in ((6, 7), (9, 7), (5, 10), (8, 10), (10, 10), (6, 13), (9, 13)):
        c.px(tx, ty, MP[0])
        c.px(tx, ty - 1, RD[4] if tx <= 8 else MP[4])
    c.hline(4, 11, 15, MP[1])

    # --- Sculpted 3/4 Mahogany Armrests (y=14..22) ---
    # Left armrest (x=1..3)
    c.rect(1, 14, 3, 17, CH[4])
    c.vline(1, 14, 21, CH[0])
    c.px(2, 14, CH[5])
    c.px(3, 15, CH[5])
    # Scrolled front mahogany knuckle + brass stud
    c.rect(2, 18, 3, 21, CH[3])
    c.px(2, 18, CH[5])
    c.px(3, 19, YL[3])
    c.px(2, 21, CH[1])

    # Right armrest (x=12..14)
    c.rect(12, 14, 14, 17, CH[3])
    c.vline(14, 14, 21, CH[0])
    c.px(12, 14, CH[4])
    c.rect(12, 18, 13, 21, CH[2])
    c.px(12, 18, CH[4])
    c.px(12, 19, YL[2])
    c.px(13, 21, CH[0])

    # --- Plush 3/4 Tufted Cushion Seat (x=4..11, y=16..21) ---
    c.rect(4, 16, 11, 19, MP[3])
    c.rect(4, 16, 8, 18, RD[3])
    c.hline(5, 7, 17, RD[4])
    # Seat center button tuft
    c.px(7, 18, MP[1])
    c.px(8, 18, MP[2])
    # Plump front cushion roll (y=20..21)
    c.hline(4, 9, 20, RD[3])
    c.hline(10, 11, 20, MP[2])
    c.hline(4, 11, 21, MP[1])

    # Brass-studded sculpted mahogany seat apron (y=22..23, x=2..13)
    c.hline(2, 13, 22, CH[3])
    c.hline(2, 13, 23, CH[1])
    for sx in (3, 6, 9, 12):
        c.px(sx, 22, YL[3] if sx < 9 else YL[2])

    # --- Cabriole Mahogany Legs & Brass Claw Tips (y=24..29) ---
    # Rear legs in deep shadow
    c.vline(4, 24, 27, DK[0])
    c.vline(11, 24, 27, DK[0])
    # Front left leg (x=2..3)
    c.vline(2, 24, 28, CH[4])
    c.vline(3, 24, 28, CH[1])
    c.px(2, 29, YL[3])
    c.px(3, 29, CH[0])
    # Front right leg (x=12..13)
    c.vline(12, 24, 28, CH[3])
    c.vline(13, 24, 28, CH[0])
    c.px(12, 29, YL[2])
    c.px(13, 29, CH[0])

    return c.save("gm-c-armchair.png")


# ---------------------------------------------------------------------------
# 4. gm-c-chair-n.png — 16x16 (1x1 tile, facing NORTH — rear backrest + crimson seat glimpse)
# ---------------------------------------------------------------------------
def gen_chair_n() -> Path:
    c = Canvas(16, 16)
    DK = R["darkwood"]
    WD = R["wood"]
    MP = R["maple"]
    RD = R["red"]
    YL = R["yellow"]
    K = R["kuro"]

    # Opaque ground shadow (y=13..15, x=2..14)
    c.rect(3, 13, 13, 14, DK[0])
    c.hline(3, 14, 15, K[0])

    # --- Glimpse of Forward-Projecting Crimson Velvet Seat Cushion & Front Legs ---
    # Seat cushion widens to x=2..13 at y=5..8 around the tapered rear backrest (x=3..12)
    # Left cushion bolster glimpse (x=2, y=5..8)
    c.px(2, 5, DK[0])
    c.px(2, 6, RD[4])
    c.px(2, 7, RD[3])
    c.px(2, 8, MP[2])
    c.vline(1, 6, 9, DK[0])
    # Right cushion bolster glimpse (x=13, y=5..8)
    c.px(13, 5, DK[0])
    c.px(13, 6, MP[3])
    c.px(13, 7, MP[2])
    c.px(13, 8, MP[1])
    c.vline(14, 6, 9, DK[0])
    # Front legs stepping north in 3/4 perspective (x=2, x=13, y=9..12)
    c.vline(2, 9, 12, WD[3])
    c.vline(13, 9, 12, DK[2])

    # --- Ornate Carved Dark-Oak Rear Backrest (x=3..12, y=0..10) ---
    # Gothic pointed finials on rear uprights (x=3..4 and x=11..12)
    c.px(3, 0, WD[6])
    c.px(4, 0, WD[4])
    c.px(11, 0, WD[5])
    c.px(12, 0, WD[3])
    # Arched carved top crest rail (y=1..2)
    c.hline(5, 10, 0, DK[0])
    c.hline(3, 10, 1, WD[5])
    c.hline(11, 12, 1, WD[4])
    c.hline(3, 12, 2, WD[3])
    c.px(7, 1, YL[3])  # tiny brass rosette tack on rear crest
    c.px(8, 1, WD[6])

    # Rear uprights & central gothic carved splat (y=3..9)
    c.vline(3, 2, 14, WD[4])
    c.vline(4, 3, 9, WD[3])
    c.vline(11, 3, 9, WD[2])
    c.vline(12, 2, 14, DK[1])

    # Carved rear panel + gothic lancet cutouts revealing crimson cushion glimpse!
    c.rect(5, 3, 10, 8, DK[2])
    c.vline(7, 3, 8, WD[4])  # central carved gothic splat
    c.vline(8, 3, 8, WD[3])
    c.hline(5, 10, 3, DK[1])
    c.hline(5, 10, 5, WD[3])  # mid cross-rail
    # Upper pierced gothic lancets (y=4)
    c.px(5, 4, DK[0])
    c.px(6, 4, DK[1])
    c.px(9, 4, DK[1])
    c.px(10, 4, DK[0])
    # Lower pierced gothic openings (y=6..8) showing plush crimson seat cushion from behind!
    c.rect(5, 6, 6, 7, RD[3])
    c.px(5, 8, MP[2])
    c.px(6, 8, MP[3])
    c.rect(9, 6, 10, 7, MP[3])
    c.px(9, 8, MP[2])
    c.px(10, 8, MP[1])

    # Molded lower rear seat rail (y=9..10, x=3..12)
    c.hline(3, 11, 9, WD[4])
    c.hline(3, 12, 10, DK[2])

    # Rear dark-oak legs & carved H-stretcher (y=11..14)
    c.vline(3, 10, 14, WD[4])
    c.vline(4, 10, 14, DK[1])
    c.vline(11, 10, 14, WD[3])
    c.vline(12, 10, 14, DK[0])
    c.hline(5, 10, 12, WD[3])
    c.hline(5, 10, 11, DK[1])

    return c.save("gm-c-chair-n.png")


# ---------------------------------------------------------------------------
# 5. gm-c-chair-s.png — 16x16 (1x1 tile, facing SOUTH — inner backrest + crimson seat top)
# ---------------------------------------------------------------------------
def gen_chair_s() -> Path:
    c = Canvas(16, 16)
    DK = R["darkwood"]
    WD = R["wood"]
    MP = R["maple"]
    RD = R["red"]
    YL = R["yellow"]
    K = R["kuro"]

    # Opaque ground shadow (y=13..15, x=2..14)
    c.rect(3, 13, 13, 14, DK[0])
    c.hline(3, 14, 15, K[0])

    # --- High Carved Dark-Oak Inner Backrest (x=3..12, y=0..6) ---
    c.px(3, 0, WD[6])
    c.px(4, 0, WD[4])
    c.px(11, 0, WD[5])
    c.px(12, 0, WD[3])
    c.hline(5, 10, 0, DK[0])
    c.hline(3, 10, 1, WD[5])
    c.hline(11, 12, 1, WD[4])

    # Uprights & gothic inner splat with crimson velvet back pad (y=2..6)
    c.vline(3, 2, 7, WD[4])
    c.vline(4, 2, 6, DK[3])
    c.vline(11, 2, 6, DK[2])
    c.vline(12, 2, 7, DK[1])
    c.rect(5, 2, 10, 6, DK[2])
    c.hline(5, 10, 2, DK[1])
    # Inner crimson upholstered medallion & carved center motif
    c.rect(6, 3, 9, 5, MP[3])
    c.px(6, 3, RD[3])
    c.px(7, 3, RD[4])
    c.px(7, 4, YL[3])  # brass button tuft
    c.hline(5, 10, 6, DK[1])

    # --- Plush 3/4 Crimson Velvet Seat Top (y=7..10, x=2..13) ---
    c.vline(1, 8, 11, DK[0])
    c.vline(14, 8, 11, DK[0])
    c.hline(3, 12, 7, MP[2])
    c.hline(4, 9, 7, RD[3])
    # Wide lit velvet seat top (y=8..9)
    c.rect(2, 8, 13, 9, MP[3])
    c.rect(3, 8, 9, 9, RD[3])
    c.hline(3, 7, 8, RD[4])
    c.px(7, 9, MP[1])  # subtle center tuft dimple
    c.px(2, 8, WD[4])  # dark-oak corner seat frame bevel
    c.px(13, 8, WD[3])
    # Plump front velvet roll & carved dark-oak seat apron (y=10..11)
    c.hline(2, 10, 10, RD[2])
    c.hline(11, 13, 10, MP[2])
    c.hline(2, 13, 11, WD[3])
    c.px(3, 11, YL[3])
    c.px(12, 11, YL[2])

    # --- Dark Wooden Legs (y=12..14) ---
    # Rear leg hints under seat
    c.vline(4, 12, 13, DK[1])
    c.vline(11, 12, 13, DK[0])
    c.hline(5, 10, 12, DK[1])
    # Front dark-oak legs (x=2..3 and x=12..13)
    c.vline(2, 11, 14, WD[4])
    c.vline(3, 12, 14, DK[2])
    c.vline(12, 12, 14, WD[3])
    c.vline(13, 11, 14, DK[1])

    return c.save("gm-c-chair-s.png")


# ---------------------------------------------------------------------------
# 6. gm-c-candelabra.png — 16x32 (1x2 tiles)
# ---------------------------------------------------------------------------
def gen_candelabra() -> Path:
    c = Canvas(16, 32)
    SL = R["steel"]
    YL = R["yellow"]
    CR = R["cream"]
    K = R["kuro"]
    INK = R["ink"]

    # Opaque tripod floor shadow (y=28..30, x=3..14)
    c.hline(4, 13, 29, INK[0])
    c.hline(3, 14, 30, K[0])
    c.px(8, 31, K[0])

    # --- 3 Glowing Flames & Cream Wax Tapers ---
    # Center tallest taper (x=7..8, flame y=1..4, wax y=5..9, brass cup y=10)
    _draw_flame(c, 7, 1, tall=True)
    c.vline(7, 5, 9, CR[6])
    c.vline(8, 5, 9, CR[4])
    c.px(6, 7, CR[5])  # tiny wax drip
    c.hline(6, 9, 10, YL[3])
    c.px(6, 10, YL[4])
    c.px(9, 10, YL[1])
    c.hline(7, 8, 11, YL[2])

    # Left arm taper (x=2..3, flame y=3..6, wax y=7..11, brass cup y=12)
    _draw_flame(c, 2, 3, tall=True)
    c.vline(2, 7, 11, CR[6])
    c.vline(3, 7, 11, CR[4])
    c.hline(1, 4, 12, YL[3])
    c.px(1, 12, YL[4])
    c.px(4, 12, YL[1])

    # Right arm taper (x=12..13, flame y=3..6, wax y=7..11, brass cup y=12)
    _draw_flame(c, 12, 3, tall=True)
    c.vline(12, 7, 11, CR[5])
    c.vline(13, 7, 11, CR[3])
    c.hline(11, 14, 12, YL[3])
    c.px(14, 12, YL[1])

    # --- Wrought-Iron S-Scroll 3-Arm Crown (y=12..16) ---
    # Left scrolling arm (x=2..6)
    c.px(2, 13, SL[3])
    c.px(3, 13, SL[1])
    c.px(3, 14, SL[3])
    c.px(4, 14, SL[2])
    c.px(4, 15, SL[3])
    c.px(5, 15, SL[2])
    c.px(6, 15, SL[1])
    # Delicate gothic iron curl above/below arm
    c.px(5, 13, SL[2])
    c.px(5, 12, SL[3])
    c.px(4, 16, K[0])

    # Right scrolling arm (x=9..13)
    c.px(13, 13, K[0])
    c.px(12, 13, SL[2])
    c.px(12, 14, K[0])
    c.px(11, 14, SL[2])
    c.px(11, 15, K[0])
    c.px(10, 15, SL[1])
    c.px(9, 15, SL[1])
    c.px(10, 13, SL[2])
    c.px(10, 12, SL[1])
    c.px(11, 16, K[0])

    # Center upper stem & aged-brass crown knop (y=12..16)
    c.vline(7, 12, 14, SL[3])
    c.vline(8, 12, 14, SL[1])
    c.hline(6, 9, 15, YL[3])
    c.px(6, 15, YL[4])
    c.px(9, 15, YL[1])
    c.hline(7, 8, 16, YL[2])

    # --- Slender Turned Wrought-Iron & Brass Shaft (y=17..25, x=7..8) ---
    for y in range(17, 26):
        c.px(7, y, SL[3])
        c.px(8, y, SL[0])
    # Aged-brass ring knops at y=20 and y=24
    for ky in (20, 24):
        c.px(6, ky, YL[4])
        c.px(7, ky, YL[3])
        c.px(8, ky, YL[2])
        c.px(9, ky, YL[1])

    # --- Gothic Tripod Pedestal Base (y=26..30, x=3..12) ---
    # Center pedestal hub
    c.rect(6, 26, 9, 27, SL[2])
    c.px(6, 26, SL[3])
    c.px(9, 27, K[0])
    # Left swept iron leg + brass claw foot
    c.px(5, 27, SL[3])
    c.px(4, 28, SL[3])
    c.px(5, 28, K[0])
    c.px(3, 29, YL[3])
    c.px(4, 29, YL[2])
    # Right swept iron leg + brass claw foot
    c.px(10, 27, SL[2])
    c.px(11, 28, SL[1])
    c.px(10, 28, K[0])
    c.px(12, 29, YL[2])
    c.px(11, 29, YL[1])
    # Front center spur leg + brass foot (3/4 forward projection!)
    c.px(7, 28, SL[3])
    c.px(8, 28, SL[1])
    c.px(7, 29, YL[4])
    c.px(8, 29, YL[2])
    c.px(7, 30, YL[2])

    return c.save("gm-c-candelabra.png")


# ---------------------------------------------------------------------------
# 7. gm-c-stand-lamp.png — 16x32 (1x2 tiles)
# ---------------------------------------------------------------------------
def gen_stand_lamp() -> Path:
    c = Canvas(16, 32)
    YL = R["yellow"]
    OR = R["orange"]
    RD = R["red"]
    MP = R["maple"]
    DK = R["darkwood"]
    CH = R["cha"]
    K = R["kuro"]
    INK = R["ink"]

    # Opaque floor shadow (y=28..30, x=4..14)
    c.rect(4, 28, 13, 29, INK[0])
    c.hline(4, 14, 30, K[0])

    # --- Turned Brass Finial & Crown Cap (y=1..3) ---
    c.px(7, 1, YL[4])
    c.px(8, 1, YL[2])
    c.px(7, 2, YL[3])
    c.px(8, 2, YL[1])
    c.hline(6, 9, 3, YL[3])
    c.px(6, 3, YL[4])
    c.px(9, 3, YL[1])

    # --- Warm Amber / Burgundy Pleated Tiffany-Style Dome Shade (y=4..12, x=1..14) ---
    dome_spans = {
        4: (4, 11),
        5: (3, 12),
        6: (2, 13),
        7: (2, 13),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
    }
    for y, (x0, x1) in dome_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                # Crisp dark bronze leaded outer contour (NOT #000000!)
                c.px(x, y, DK[1] if x == x0 else DK[0])
                continue
            # Radial pleated stained-glass ribs at x=5, 8, 11
            if (y >= 6 and x in (5, 8, 11)) or (y in (4, 5) and x == 8):
                c.px(x, y, YL[1] if x == 5 else DK[2])
                continue
            # Lower burgundy stained-glass border band at y=10
            if y == 10:
                c.px(x, y, RD[3] if x < 8 else MP[3] if x < 11 else MP[2])
                continue
            # Warm glowing amber/gold & burgundy pleated facets (top-left + inner bulb glow)
            if x <= 4:
                c.px(x, y, RD[3] if y >= 8 else OR[4])
            elif x <= 7:
                c.px(x, y, YL[5] if y in (6, 7) else YL[4] if y < 9 else OR[4])
            elif x <= 10:
                c.px(x, y, YL[4] if y == 6 else OR[4] if y < 9 else OR[3])
            else:
                c.px(x, y, MP[3] if y < 8 else MP[2])

    # Scalloped Tiffany jewel & antique-brass bead fringe (y=11, x=1..14)
    for x in range(1, 15):
        if x in (1, 14):
            c.px(x, 11, DK[1])
        elif x % 2 == 0:
            c.px(x, 11, YL[3] if x < 9 else YL[2])
        else:
            c.px(x, 11, RD[2] if x < 8 else MP[2])

    # 3/4 Under-shade warm incandescent glow & brass pull-chain (y=12..15)
    c.hline(3, 12, 12, MP[1])
    c.hline(5, 10, 12, OR[4])
    c.hline(6, 9, 12, YL[5])
    # Delicate brass pull-chain hanging on right (x=10, y=13..15)
    c.px(10, 13, YL[3])
    c.px(10, 14, YL[2])
    c.px(10, 15, YL[4])

    # --- Turned Aged-Brass Pole (y=13..25, x=7..8) ---
    for y in range(13, 26):
        c.px(7, y, YL[4] if y <= 15 else YL[3])
        c.px(8, y, YL[2] if y <= 14 else YL[1])
    # Decorative turned brass balusters at y=17..18 and y=22..23
    for by in (17, 22):
        c.px(6, by, YL[4])
        c.px(7, by, YL[4])
        c.px(8, by, YL[2])
        c.px(9, by, YL[1])
        c.hline(6, 9, by + 1, YL[2])
        c.px(6, by + 1, YL[3])
        c.px(9, by + 1, YL[0])

    # --- Carved Mahogany & Brass Stepped Base (y=26..29, x=3..12) ---
    c.hline(5, 10, 26, YL[3])
    c.px(5, 26, YL[4])
    c.px(10, 26, YL[1])
    c.hline(4, 11, 27, CH[4])
    c.hline(8, 11, 27, CH[3])
    c.hline(3, 12, 28, CH[2])
    c.hline(3, 7, 28, CH[3])
    c.px(3, 28, DK[0])
    c.px(12, 28, DK[0])
    # Brass claw feet on base rim (y=29)
    c.px(4, 29, YL[3])
    c.px(7, 29, YL[4])
    c.px(8, 29, YL[2])
    c.px(11, 29, YL[2])

    return c.save("gm-c-stand-lamp.png")


# ---------------------------------------------------------------------------
# Shared Gothic Bookcase Shell (32x48) for Bookshelf A & B
# ---------------------------------------------------------------------------
def _draw_bookcase_shell(c: Canvas, open_mid_mullion: bool = False) -> None:
    DK = R["darkwood"]
    WD = R["wood"]
    K = R["kuro"]
    INK = R["ink"]

    # Opaque floor drop shadow (y=44..47, x=2..31)
    c.rect(3, 45, 30, 46, INK[0])
    c.hline(2, 31, 47, K[0])
    c.vline(30, 6, 46, K[0])

    # --- 3/4 Carved Cornice Top Surface (y=1..6, x=1..29) ---
    # Stepped gothic top rail & corner finials
    c.hline(2, 28, 1, DK[0])
    c.rect(2, 1, 3, 2, WD[5])
    c.px(2, 0, WD[6])
    c.px(3, 0, DK[0])
    c.rect(27, 1, 28, 2, WD[4])
    c.px(27, 0, WD[5])
    c.px(28, 0, DK[0])

    # Clearly visible 3/4 horizontal walnut top surface (y=2..5, x=2..28)
    c.rect(2, 2, 28, 5, WD[4])
    c.rect(3, 2, 20, 4, WD[5])
    c.hline(4, 15, 3, WD[4])  # subtle wood grain line
    c.vline(1, 2, 44, DK[0])
    c.vline(29, 2, 44, DK[0])
    # Crisp sunlit front cornice lip (y=6)
    c.hline(1, 22, 6, WD[6])
    c.hline(23, 29, 6, WD[5])
    c.px(1, 6, DK[0])
    c.px(29, 6, DK[0])

    # Carved gothic dentil & pointed-arch frieze (y=7..9, x=2..28)
    c.hline(2, 28, 7, DK[2])
    for dx in range(3, 28, 2):
        c.px(dx, 7, WD[4] if dx < 18 else WD[3])
    c.rect(2, 8, 28, 9, WD[3])
    c.hline(2, 28, 9, DK[1])

    # --- Case Interior Back Wall & Vertical Stiles (y=10..40) ---
    c.rect(4, 10, 27, 40, DK[0])
    # Left outer pilaster (x=2..3)
    c.vline(2, 7, 43, WD[5])
    c.vline(3, 9, 41, WD[3])
    # Right outer pilaster + 3/4 side depth (x=27..29)
    c.vline(27, 9, 41, DK[2])
    c.vline(28, 7, 43, WD[3])
    c.vline(29, 7, 44, DK[1])

    # Central gothic fluted pilaster (x=15..16)
    for y in range(9, 41):
        if open_mid_mullion and 18 <= y <= 24:
            continue
        c.px(15, y, WD[4])
        c.px(16, y, DK[2])

    # Gothic corner spandrels at top of each shelf bay
    for sy in (10, 18, 26, 34):
        c.px(4, sy, WD[2])
        c.px(26, sy, DK[2])
        if not (open_mid_mullion and sy == 18):
            c.px(14, sy, DK[2])
            c.px(17, sy, WD[2])

    # 3 intermediate wooden shelves (y=17, 25, 33) — 2px thick (lit edge + shadow)
    for sy in (17, 25, 33):
        c.hline(3, 22, sy, WD[5])
        c.hline(23, 27, sy, WD[4])
        c.hline(4, 26, sy + 1, DK[1])

    # --- Molded Gothic Base Plinth & Bracket Feet (y=41..45, x=1..29) ---
    c.hline(2, 23, 41, WD[5])
    c.hline(24, 28, 41, WD[4])
    c.rect(2, 42, 28, 43, WD[3])
    # Recessed gothic plinth panels
    c.rect(5, 42, 13, 43, DK[2])
    c.hline(5, 13, 42, DK[1])
    c.rect(18, 42, 25, 43, DK[2])
    c.hline(18, 25, 42, DK[1])
    # Bracket feet at left, center, right (y=44..45)
    c.hline(2, 28, 44, DK[1])
    for fx0, fx1 in ((2, 5), (14, 17), (25, 28)):
        c.hline(fx0, fx1, 44, WD[3])
        c.hline(fx0, fx1, 45, DK[1])


def _draw_tome_row(c: Canvas, x_start: int, y_bot: int, specs: list[tuple[int, int, str, bool]]) -> None:
    """Draw packed vertical leather tomes: (width, height, color_key, gold_band)."""
    CR = R["cream"]
    YL = R["yellow"]
    STW = R["straw"]
    palettes = {
        "crimson": (R["red"][3], R["maple"][3], R["maple"][1]),
        "burgundy": (R["maple"][4], R["maple"][2], R["maple"][0]),
        "navy": (R["navy"][3], R["navy"][2], R["navy"][0]),
        "blue": (R["blue"][3], R["navy"][2], R["navy"][1]),
        "emerald": (R["green"][3], R["green"][2], R["green"][0]),
        "moss": (R["midori"][4], R["midori"][2], R["midori"][0]),
        "ochre": (R["rooftile"][5], R["rooftile"][4], R["cha"][2]),
        "tan": (R["cha"][5], R["cha"][3], R["cha"][1]),
        "plum": (R["stone"][2], R["ink"][2], R["ink"][0]),
    }
    cx = x_start
    for w, h, key, band in specs:
        hi, mid, sh = palettes[key]
        y_top = y_bot - h + 1
        for x in range(cx, cx + w):
            col = hi if x == cx else (sh if x == cx + w - 1 and w >= 3 else mid)
            c.vline(x, y_top + 1, y_bot, col)
        # 1px cream page-block glimpse at book top (classic Carbon anchor detail!)
        c.hline(cx, cx + w - 1, y_top, CR[5] if w >= 2 else hi)
        c.px(cx, y_top, hi)
        if band and h >= 5:
            by1 = y_top + 2
            by2 = y_bot - 1
            c.hline(cx, cx + w - 1, by1, YL[3] if key != "ochre" else STW[5])
            if h >= 6:
                c.hline(cx, cx + w - 1, by2, YL[2])
        cx += w


# ---------------------------------------------------------------------------
# 8. gm-c-bookshelf-a.png — 32x48 (2x3 tiles)
# ---------------------------------------------------------------------------
def gen_bookshelf_a() -> Path:
    c = Canvas(32, 48)
    _draw_bookcase_shell(c, open_mid_mullion=False)

    # Shelf 1 (y_bot = 16): Left bay x=4..14 (11px), Right bay x=17..26 (10px)
    _draw_tome_row(c, 4, 16, [
        (3, 6, "crimson", True),
        (2, 5, "navy", True),
        (2, 6, "ochre", False),
        (2, 6, "emerald", True),
        (2, 5, "burgundy", True),
    ])
    _draw_tome_row(c, 17, 16, [
        (2, 6, "navy", True),
        (3, 6, "tan", True),
        (2, 5, "crimson", False),
        (3, 6, "moss", True),
    ])

    # Shelf 2 (y_bot = 24)
    _draw_tome_row(c, 4, 24, [
        (2, 6, "emerald", True),
        (3, 6, "burgundy", True),
        (2, 5, "tan", False),
        (2, 6, "blue", True),
        (2, 6, "ochre", True),
    ])
    _draw_tome_row(c, 17, 24, [
        (3, 6, "crimson", True),
        (2, 5, "plum", False),
        (3, 6, "navy", True),
        (2, 6, "ochre", True),
    ])

    # Shelf 3 (y_bot = 32)
    _draw_tome_row(c, 4, 32, [
        (3, 6, "navy", True),
        (2, 6, "crimson", True),
        (3, 5, "moss", True),
        (3, 6, "tan", True),
    ])
    _draw_tome_row(c, 17, 32, [
        (2, 6, "ochre", True),
        (3, 6, "emerald", True),
        (2, 5, "navy", False),
        (3, 6, "burgundy", True),
    ])

    # Shelf 4 (y_bot = 40 — heavy oversized folio tomes on bottom shelf)
    _draw_tome_row(c, 4, 40, [
        (3, 6, "burgundy", True),
        (3, 6, "ochre", True),
        (2, 6, "emerald", False),
        (3, 6, "navy", True),
    ])
    _draw_tome_row(c, 17, 40, [
        (3, 6, "tan", True),
        (3, 6, "crimson", True),
        (2, 6, "blue", True),
        (2, 5, "moss", False),
    ])

    return c.save("gm-c-bookshelf-a.png")


# ---------------------------------------------------------------------------
# 9. gm-c-bookshelf-b.png — 32x48 (2x3 tiles — scrolls, armillary globe, vials, candle, leaning books)
# ---------------------------------------------------------------------------
def gen_bookshelf_b() -> Path:
    c = Canvas(32, 48)
    _draw_bookcase_shell(c, open_mid_mullion=True)

    CR = R["cream"]
    YL = R["yellow"]
    RD = R["red"]
    MP = R["maple"]
    NV = R["navy"]
    TL = R["teal"]
    GL = R["glass"]
    PK = R["pink"]
    WD = R["wood"]
    DK = R["darkwood"]
    CH = R["cha"]

    # --- Scholar's Lit Candle & Horizontal Folio atop Cornice (y=0..5) ---
    # Brass saucer candlestick at x=6..9, wax y=2..4, flame y=0..2
    c.hline(6, 9, 5, YL[3])
    c.px(6, 5, YL[4])
    c.px(9, 5, YL[1])
    c.vline(7, 3, 4, CR[6])
    c.vline(8, 3, 4, CR[4])
    _draw_flame(c, 7, 0, tall=False)
    # Stacked crimson folio tome lying flat on right top cornice (x=19..25, y=3..5)
    c.hline(19, 25, 3, RD[3])
    c.hline(19, 25, 4, CR[5])
    c.px(19, 4, MP[3])
    c.hline(19, 25, 5, MP[2])

    # --- Shelf 1 (y=10..16): Rolled Parchment Scrolls (left) + Leaning Volumes (right) ---
    # Wooden pigeonhole cubby divider grid (x=4..14) holding 6 rolled parchment scrolls
    c.hline(4, 14, 13, DK[2])
    c.vline(7, 10, 16, DK[2])
    c.vline(11, 10, 16, DK[2])
    scroll_slots = [(4, 11), (8, 11), (12, 11), (5, 14), (8, 14), (12, 14)]
    for sx, sy in scroll_slots:
        c.rect(sx, sy, sx + 1, sy + 1, CR[5])
        c.px(sx, sy, CR[6])
        c.px(sx + 1, sy + 1, CR[3])
        if (sx + sy) % 2 == 1:
            c.px(sx + 1, sy, RD[3])  # crimson wax seal / ribbon!

    # Right bay (x=17..26): 2 upright grimoires + 2 diagonally leaning volumes!
    _draw_tome_row(c, 17, 16, [
        (3, 6, "navy", True),
        (2, 6, "crimson", True),
    ])
    # Leaning ochre & emerald volumes slanting right (x=22..26, y=11..16)
    for dy in range(6):
        ly = 11 + dy
        lx = 22 + (dy // 2)
        c.px(lx, ly, R["rooftile"][5])
        c.px(lx + 1, ly, R["rooftile"][4])
        if lx + 2 <= 26:
            c.px(lx + 2, ly, R["green"][3])

    # --- Shelf 2 (y=18..24 — Open Middle Gallery): Brass Armillary Globe + Apothecary Vials ---
    # Brass Armillary Sphere / Celestial Globe (x=5..13, y=18..24)
    # Pedestal foot
    c.hline(7, 11, 24, YL[3])
    c.px(11, 24, YL[1])
    c.px(9, 23, YL[2])
    # Tilted brass meridian ring (outer circle ~7x5 at x=6..12, y=18..22)
    for rx, ry in ((8, 18), (9, 18), (10, 18), (7, 19), (11, 19), (6, 20), (12, 20),
                   (6, 21), (12, 21), (7, 22), (8, 22), (9, 22), (10, 22), (11, 22)):
        c.px(rx, ry, YL[4] if rx <= 9 and ry <= 20 else YL[2])
    # Inner celestial/terrestrial globe (x=8..10, y=19..21)
    c.rect(8, 19, 10, 21, NV[3])
    c.px(8, 19, TL[4])
    c.px(9, 20, R["straw"][4])  # continent / brass ecliptic band
    c.px(8, 20, YL[3])
    c.px(10, 20, YL[2])

    # Apothecary Vials & Stoppered Potion Flasks (x=15..26, y=19..24)
    # Vial 1: Emerald elixir round-bottom flask (x=15..17)
    c.px(16, 19, WD[5])  # cork
    c.px(16, 20, GL[5])
    c.rect(15, 21, 17, 24, TL[3])
    c.px(15, 21, GL[6])  # glass specular highlight
    c.px(15, 22, TL[5])
    c.px(17, 24, TL[1])
    # Vial 2: Tall ruby tincture phial (x=19..20)
    c.px(19, 19, WD[5])
    c.vline(19, 20, 24, RD[3])
    c.vline(20, 20, 24, MP[2])
    c.px(19, 20, PK[4])
    c.px(19, 21, GL[6])
    # Vial 3: Squat amber alchemical jar (x=22..24)
    c.hline(22, 23, 20, WD[4])
    c.rect(22, 21, 24, 24, YL[3])
    c.px(22, 21, GL[6])
    c.px(22, 22, YL[5])
    c.px(24, 23, R["orange"][2])
    # Vial 4: Slender sapphire bottle (x=25..26)
    c.px(25, 20, WD[5])
    c.vline(25, 21, 24, GL[5])
    c.vline(26, 21, 24, GL[3])
    c.px(25, 21, GL[6])

    # --- Shelf 3 (y=26..32): Horizontal Folio Stack + Brass Hourglass & Leaning Tomes ---
    # Horizontal stacked ledgers (x=4..11, y=28..32)
    c.hline(4, 11, 32, NV[2])
    c.hline(4, 11, 31, CR[4])
    c.px(4, 31, NV[3])
    c.hline(5, 11, 30, MP[3])
    c.hline(5, 11, 29, CR[5])
    c.px(5, 29, RD[3])
    c.hline(5, 10, 28, CH[4])
    # Small brass hourglass beside stack (x=12..14, y=28..32)
    c.hline(12, 14, 28, YL[3])
    c.hline(12, 14, 32, YL[2])
    c.px(13, 29, GL[5])
    c.px(13, 30, YL[4])
    c.px(13, 31, R["straw"][4])

    # Right bay (x=17..26): Leaning volumes + upright tome
    for dy in range(6):
        ly = 27 + dy
        lx = 19 - (dy // 3)
        c.px(lx, ly, MP[4])
        c.px(lx + 1, ly, MP[2])
        c.px(lx + 2, ly, NV[3])
    _draw_tome_row(c, 22, 32, [
        (3, 6, "tan", True),
        (2, 6, "emerald", True),
    ])

    # --- Shelf 4 (y=34..40): Oversized Atlases w/ Brass Bookend + Walnut Lockbox Coffer ---
    _draw_tome_row(c, 4, 40, [
        (3, 6, "burgundy", True),
        (3, 6, "navy", True),
        (2, 5, "ochre", False),
    ])
    # L-shaped brass bookend (x=12..13, y=37..40)
    c.vline(12, 37, 40, YL[3])
    c.px(13, 40, YL[2])

    # Right bay (x=17..26): Carved walnut coffer chest with brass straps & keyhole
    c.rect(17, 35, 26, 40, WD[3])
    c.hline(17, 26, 35, WD[5])
    c.hline(17, 26, 40, DK[1])
    c.vline(18, 35, 40, YL[2])
    c.vline(25, 35, 40, YL[2])
    c.rect(21, 37, 22, 38, YL[3])
    c.px(21, 38, DK[0])  # keyhole

    return c.save("gm-c-bookshelf-b.png")


# ---------------------------------------------------------------------------
# 10. gm-c-rug-persian.png — 48x32 (3x2 tiles — flat top-down Persian carpet decal)
# ---------------------------------------------------------------------------
def gen_rug_persian() -> Path:
    c = Canvas(48, 32)
    MP = R["maple"]
    BR = R["brick"]
    RD = R["red"]
    NV = R["navy"]
    STW = R["straw"]
    YL = R["yellow"]
    CR = R["cream"]
    ST = R["stone"]

    # Fine woven fringe along LEFT (x=0..1) and RIGHT (x=46..47) edges (y=1..30)
    for y in range(1, 31):
        if y % 2 == 1:
            # Tassel strand (2px long)
            c.px(0, y, CR[4] if y % 4 == 1 else STW[4])
            c.px(1, y, STW[3])
            c.px(46, y, STW[3])
            c.px(47, y, CR[3] if y % 4 == 1 else STW[2])
        else:
            # 1px knot at rug selvedge, outer pixel transparent (alpha=0) so fringe reads crisp!
            c.px(1, y, ST[2])
            c.px(46, y, ST[1])

    # Symmetrical 4-quadrant woven Persian carpet body (x=2..45, y=0..31 -> covers nearly full 48x32)
    for y in range(0, 32):
        dy_edge = min(y, 31 - y)
        fy = abs(y - 15.5)  # distance from horizontal centerline
        for x in range(2, 46):
            dx_edge = min(x - 2, 45 - x)
            fx = abs(x - 23.5)  # distance from vertical centerline
            ring = min(dx_edge, dy_edge)

            # 1) Outer corded selvedge (ring == 0)
            if ring == 0:
                col = MP[0] if (x == 45 or y == 31) else MP[1]
                if (x + y) % 3 == 0 and y < 31 and x < 45:
                    col = NV[0]
            # 2) Outer antique-gold guard stripe (ring == 1)
            elif ring == 1:
                col = STW[3] if (x + y) % 2 == 0 else MP[2]
            # 3) Wide Midnight-Navy Gothic Rosette & Vine Border (2 <= ring <= 5)
            elif 2 <= ring <= 5:
                col = NV[1]
                # Corner square rosette medallions
                if dx_edge <= 5 and dy_edge <= 5:
                    cd = abs(dx_edge - 3.5) + abs(dy_edge - 3.5)
                    if cd <= 1.2:
                        col = YL[2]
                    elif cd <= 2.2:
                        col = MP[3]
                else:
                    # Repeating diamond floral cartouches along border
                    along = x if dy_edge <= 5 else y
                    cross = dy_edge if dy_edge <= 5 else dx_edge
                    phase = along % 6
                    if cross in (3, 4) and phase in (2, 3):
                        col = MP[3] if (along + cross) % 2 == 0 else RD[2]
                    elif (cross in (2, 5) and phase in (2, 3)) or (cross in (3, 4) and phase in (1, 4)):
                        col = STW[3]
                    elif cross == 3 and phase in (0, 5):
                        col = STW[2]
            # 4) Inner antique-gold & navy guard stripes (ring == 6, 7)
            elif ring == 6:
                col = STW[3] if (x + y) % 2 == 0 else YL[2]
            elif ring == 7:
                col = NV[1] if (x + y) % 2 == 0 else MP[1]
            # 5) Deep Burgundy Woven Field, Corner Spandrels & Grand Diamond Medallion
            else:
                # Subtle woven burgundy pile texture (low ΔL so sprites pop cleanly on top)
                col = MP[2] if (x + y) % 2 == 0 else BR[2]
                if (x * 3 + y) % 7 == 0:
                    col = MP[1]

                # 4 Corner Spandrels (quarter-diamonds in field corners)
                corner_d = (dx_edge - 8) + (dy_edge - 8)
                if corner_d <= 5:
                    if corner_d == 5:
                        col = STW[3]
                    elif corner_d == 2:
                        col = YL[2]
                    else:
                        col = NV[1] if (x + y) % 2 == 0 else NV[2]

                # East & West Horizontal Pendant Finials (fx in 9.5..12.5, fy <= 2.0)
                md = fx / 1.45 + fy
                if 10.0 <= fx <= 13.0 and fy <= 2.0:
                    if fy <= 0.6 and 10.5 <= fx <= 12.0:
                        col = YL[2]
                    elif fy <= 1.6:
                        col = NV[2] if fx < 12.0 else STW[3]

                # Grand Stepped Central Diamond Medallion
                if md <= 7.2:
                    if md >= 6.3:
                        col = STW[4] if (x + y) % 2 == 0 else YL[2]
                    elif md >= 4.4:
                        col = NV[1] if (x + y) % 2 == 0 else NV[2]
                        # 8-fold antique-gold filigree dots inside navy reserve
                        if ( 1.4 <= fx <= 2.6 and 2.4 <= fy <= 3.6 ) or ( 3.4 <= fx <= 4.6 and 1.4 <= fy <= 2.6 ):
                            col = STW[3]
                    elif md >= 3.2:
                        col = YL[2] if (x + y) % 2 == 0 else STW[3]
                    elif md >= 1.5:
                        col = RD[2] if (x + y) % 2 == 0 else MP[3]
                    else:
                        # Central antique-gold star heart
                        col = YL[3] if (fx <= 0.6 and fy <= 0.6) else STW[4]

            c.px(x, y, col)

    return c.save("gm-c-rug-persian.png")


def main() -> int:
    expected = [
        ("gm-c-fireplace-n.png", (48, 64), gen_fireplace_n),
        ("gm-c-pew.png", (48, 16), gen_pew),
        ("gm-c-armchair.png", (16, 32), gen_armchair),
        ("gm-c-chair-n.png", (16, 16), gen_chair_n),
        ("gm-c-chair-s.png", (16, 16), gen_chair_s),
        ("gm-c-candelabra.png", (16, 32), gen_candelabra),
        ("gm-c-stand-lamp.png", (16, 32), gen_stand_lamp),
        ("gm-c-bookshelf-a.png", (32, 48), gen_bookshelf_a),
        ("gm-c-bookshelf-b.png", (32, 48), gen_bookshelf_b),
        ("gm-c-rug-persian.png", (48, 32), gen_rug_persian),
    ]

    allowed = load_palette(PAL_PATH)
    all_ok = True
    print(f"{'Sprite':<24} {'Dim':<8} {'Opaque':>6} {'Cols':>4} {'PV':>3} {'AV':>3} {'PB':>3} {'Status'}")
    print("-" * 68)
    for name, (ew, eh), fn in expected:
        p = fn()
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        dim_ok = (rep.width, rep.height) == (ew, eh)
        ok = rep.ok and dim_ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if not ok:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({','.join(rep.errors)})"
        print(
            f"{name:<24} {rep.width}x{rep.height:<4} {rep.opaque_pixels:>6} "
            f"{rep.unique_colors:>4} {rep.palette_violations:>3} {rep.alpha_violations:>3} "
            f"{rep.pure_black_pixels:>3} {status}"
        )
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
