#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Japanese Showa Shotengai, Dagashiya, Kissaten & Nostalgic Neighborhood — Batch j12_b08
(쇼와 주택가 골목·함석담장·저녁노을 풍경 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Crisp 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def stroke_ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, thickness: float, c: RGBA
    ) -> None:
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        in_rx = max(rx - thickness, 0.2)
        in_ry = max(ry - thickness, 0.2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx, 0.5)
                dy_o = (y - cy) / max(ry, 0.5)
                dx_i = (x - cx) / in_rx
                dy_i = (y - cy) / in_ry
                if (dx_o * dx_o + dy_o * dy_o <= 1.0) and (dx_i * dx_i + dy_i * dy_i >= 1.0):
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    Strict vertical left/right edges (no trapezoid, no isometric side face).
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j12-enamel-sign-wall (48x32, 3x2, Class A) — 법랑 간판 붙은 녹슨 함석 담장
# ==============================================================================
def gen_enamel_sign_wall() -> None:
    """
    Weathered corrugated galvanized tin Showa alley wall nailed with colorful
    vintage rusted red-and-blue Japanese enamel tin advertisements.
    """
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    cn = P["concrete"]
    pv = P["pavement"]
    br = P["brick"]
    ch = P["cha"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    ms = P["moss"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 45, 30, pv[0], pv[1])

    # --- 1. 3/4 Top Wooden Frame Coping & Galvanized Tin Cap (x=3..44, y=2..7, 6px deep) ---
    _draw_top_plane(c, 3, 2, 44, 7, dw[0], wd[2], wd[3], wd[4], cd[4], kr[1], grain=True)
    # Galvanized flashing metal sheet overlapping front half of top coping (y=4..6)
    for x in range(4, 44):
        rib = (x % 3 == 0)
        c.set(x, 4, sl[4] if rib else sl[3])
        c.set(x, 5, sl[5] if rib else sl[4])
        c.set(x, 6, sl[6] if rib else sl[5])
    # Rust spots along top metal flashing
    for rx in (8, 9, 18, 29, 30, 39):
        c.set(rx, 5, br[4])
        c.set(rx, 6, ch[3])

    # Three protruding wooden backing post caps along top (x=3..5, x=23..24, x=42..44)
    for px1, px2 in ((3, 5), (22, 24), (42, 44)):
        c.fill_rect(px1, 2, px2, 6, dw[0])
        c.fill_rect(px1 + 1, 3, px2 - 1, 4, cd[4])
        c.hline(px1 + 1, px2 - 1, 5, wd[4])

    # --- 2. Corrugated Galvanized Tin Front Wall (x=3..44, y=8..25) ---
    c.fill_rect(3, 8, 44, 28, kr[0])
    for x in range(4, 44):
        phase = x % 3
        if phase == 0:
            col_top, col_mid, col_bot = sl[5], ib[5], ib[4]
        elif phase == 1:
            col_top, col_mid, col_bot = ib[4], ib[3], sl[2]
        else:
            col_top, col_mid, col_bot = sl[2], ib[2], ib[1]
        for y in range(8, 25):
            if y == 8:
                c.set(x, y, kr[1])
            elif y < 14:
                c.set(x, y, col_top)
            elif y < 21:
                c.set(x, y, col_mid)
            else:
                c.set(x, y, col_bot)

    # Horizontal wooden batten seam & rivet dots at y=16
    for x in range(4, 44):
        if x % 3 != 2:
            c.set(x, 16, sl[2])
        if x % 6 == 1:
            c.set(x, 16, ch[2])

    # Warm Showa rust streaks & weathered oxidation patches on corrugated sheets
    rust_patches = [
        (5, 19, 7, 24),
        (15, 21, 18, 24),
        (25, 8, 27, 11),
        (33, 20, 36, 24),
        (41, 16, 43, 24),
    ]
    for rx1, ry1, rx2, ry2 in rust_patches:
        for ry in range(ry1, ry2 + 1):
            for rx in range(rx1, rx2 + 1):
                if (rx + ry) % 2 == 0:
                    c.set(rx, ry, br[3] if ry > 21 else ch[4])
                elif (rx * 3 + ry) % 3 == 0:
                    c.set(rx, ry, or_[2])

    # --- 3. Concrete Base Curb & Alley Moss (x=3..44, y=25..28) ---
    c.hline(4, 43, 25, cn[4])
    c.fill_rect(4, 26, 43, 27, cn[2])
    for mx in (6, 7, 13, 22, 23, 31, 38, 39, 40):
        c.set(mx, 26, ms[2])
        if mx % 2 == 0:
            c.set(mx, 27, ms[1])
    for jx in (14, 24, 34):
        c.vline(jx, 25, 27, cn[1])

    # --- 4. Vintage Showa Enamel Tin Signs (ホーロー看板) ---
    # Sign A (Left vertical crimson & white tonic/curry enamel sign: x=6..14, y=9..23)
    c.fill_rect(6, 9, 14, 23, rd[0])
    c.fill_rect(7, 10, 13, 22, rd[3])
    c.hline(7, 13, 10, rd[4])
    # Top blue circular brand medallion
    c.fill_rect(8, 11, 12, 14, wh[6])
    c.fill_rect(9, 12, 11, 13, bl[3])
    c.set(10, 12, yl[5])
    # Bold white vertical Japanese kanji strokes
    for ky in (16, 18, 20):
        c.hline(9, 11, ky, wh[6])
    c.vline(10, 15, 21, wh[5])
    # Corner nail rust drips
    c.set(7, 10, ch[2])
    c.set(13, 22, br[2])
    c.set(13, 23, ch[3])

    # Sign B (Center-top cobalt-blue & yellow horizontal enamel sign: x=17..32, y=9..15)
    c.fill_rect(17, 9, 32, 15, nv[0])
    c.stroke_rect(18, 10, 31, 14, wh[5])
    c.fill_rect(19, 11, 30, 13, bl[3])
    c.hline(19, 25, 11, bl[4])
    # Red-and-yellow emblem circle on left of sign
    c.fill_rect(19, 11, 21, 13, yl[4])
    c.set(20, 12, rd[3])
    # Crisp white pixel katakana lettering
    for lx in (23, 25, 27, 29):
        c.vline(lx, 11, 13, wh[6])
        if lx in (23, 27):
            c.set(lx + 1, 11, wh[5])
    # Chipped rust corner bottom-right
    c.set(31, 14, ch[3])
    c.set(31, 15, br[3])

    # Sign C (Center-bottom small warm yellow/orange enamel plaque: x=18..29, y=17..22)
    c.fill_rect(18, 17, 29, 22, ch[1])
    c.fill_rect(19, 18, 28, 21, yl[4])
    c.hline(19, 28, 18, yl[5])
    c.fill_rect(20, 19, 22, 20, rd[3])
    c.hline(24, 27, 19, rd[2])
    c.hline(24, 26, 20, kr[0])

    # Sign D (Right vertical sky-white & red "たばこ/塩" style enamel sign: x=34..41, y=10..22)
    c.fill_rect(34, 10, 41, 22, nv[1])
    c.fill_rect(35, 11, 40, 21, cr[6])
    c.fill_rect(35, 11, 40, 14, rd[3])
    c.hline(36, 39, 12, wh[6])
    # Bold navy vertical glyph strokes on cream lower half
    c.hline(36, 39, 16, bl[2])
    c.vline(37, 15, 19, bl[2])
    c.hline(36, 39, 19, bl[3])
    # Weathered rust spot at bottom-left nail
    c.set(35, 21, ch[3])
    c.set(35, 22, br[3])

    c.save("jp-j12-enamel-sign-wall")


# ==============================================================================
# 2. jp-j12-alley-potted-row (64x32, 4x2, Class B) — 골목길 앞 다육·나팔꽃 화분 행렬
# ==============================================================================
def gen_alley_potted_row() -> None:
    """
    Charming Showa narrow-alley row of mismatched terracotta pots,
    morning-glory trellis, red geraniums and a blue plastic watering can.
    """
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    br = P["brick"]
    so = P["soil"]
    st = P["straw"]
    fl = P["foliage"]
    ln = P["lawn"]
    ms = P["moss"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gl = P["glass"]
    sl = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadows across the 4-tile alley planter lineup
    c.shadow_rect(2, 24, 18, 30, pv[0], pv[1])
    c.shadow_rect(18, 24, 48, 30, pv[0], pv[1])
    c.shadow_rect(48, 24, 62, 30, pv[0], pv[1])

    def draw_terracotta_pot(cx: int, top_y: int, rx: int, h: int, tone: str = "terra") -> None:
        """3/4 cylindrical pot with 4px elliptical rim, dark soil inside, and shaded body."""
        if tone == "terra":
            out, dk, md, lt, hi = br[1], br[2], br[4], br[5], br[6]
        elif tone == "ceramic_blue":
            out, dk, md, lt, hi = nv[1], bl[1], bl[3], bl[4], gl[5]
        else:
            out, dk, md, lt, hi = sl[1], sl[2], sl[4], sl[5], sl[6]

        # Lower pot body (slightly tapered 1px near base)
        bot_y = top_y + h
        for py in range(top_y + 2, bot_y + 1):
            taper = 1 if (py >= bot_y - 2 and rx >= 4) else 0
            x1, x2 = cx - rx + taper, cx + rx - taper
            for px in range(x1, x2 + 1):
                if px in (x1, x2) or py == bot_y:
                    c.set(px, py, out)
                elif px < cx - 1:
                    c.set(px, py, lt)
                elif px <= cx + 1:
                    c.set(px, py, md)
                else:
                    c.set(px, py, dk)
        # Rolled upper collar lip (top_y .. top_y + 3)
        c.fill_ellipse(cx, top_y + 1.5, rx + 0.4, 2.0, out)
        c.fill_ellipse(cx, top_y + 1.5, rx - 0.5, 1.3, lt)
        c.hline(cx - rx + 1, cx, top_y + 3, hi)
        # Rich dark potting soil inside rim
        c.fill_ellipse(cx, top_y + 1.5, max(rx - 1.3, 1.2), 0.9, so[1])
        c.set(cx - 1, top_y + 1, so[2])

    # --- 1. Left: Potted Morning-Glory (朝顔 Asagao) with Split-Bamboo Trellis (x=3..18, y=2..29) ---
    draw_terracotta_pot(10, 19, 5, 9, "terra")
    # Split-bamboo ring & 4-stake trellis frame rising from soil (x=4..16, y=3..20)
    c.line(7, 20, 5, 4, st[3])
    c.line(13, 20, 15, 4, st[2])
    c.vline(9, 4, 20, st[3])
    c.vline(11, 4, 20, st[2])
    # Horizontal bamboo hoops at y=6, y=11, y=16
    for hy, hrx in ((6, 5), (11, 5), (16, 4)):
        c.hline(10 - hrx, 10 + hrx, hy, st[4])
        c.set(10 - hrx, hy + 1, st[2])
        c.set(10 + hrx, hy + 1, st[2])

    # Lush climbing vine leaves (2~4px clusters, NO flat circle)
    leaf_clusters = [
        (6, 15), (9, 14), (13, 15), (7, 11), (11, 12),
        (14, 10), (6, 7), (10, 8), (13, 6), (8, 4), (12, 4),
    ]
    for lx, ly in leaf_clusters:
        c.fill_rect(lx - 1, ly, lx + 1, ly + 1, fl[2])
        c.set(lx - 1, ly, fl[4])
        c.set(lx, ly, fl[5])
        c.set(lx + 1, ly + 1, fl[1])

    # Vivid Morning-Glory Trumpet Blossoms (blue/indigo & magenta-pink with white star centers!)
    def draw_asagao_bloom(bx: int, by: int, c_dk: RGBA, c_lt: RGBA) -> None:
        c.fill_rect(bx - 1, by - 1, bx + 1, by + 1, c_lt)
        c.set(bx - 1, by - 1, c_dk)
        c.set(bx + 1, by + 1, c_dk)
        c.set(bx, by - 2, c_lt)
        c.set(bx - 2, by, c_lt)
        c.set(bx, by, wh[6])  # iconic white trumpet throat!

    draw_asagao_bloom(7, 6, nv[3], bl[4])
    draw_asagao_bloom(13, 8, pk[2], pk[4])
    draw_asagao_bloom(9, 12, bl[2], bl[5])
    draw_asagao_bloom(14, 14, nv[3], bl[4])
    draw_asagao_bloom(6, 14, pk[3], pk[5])

    # --- 2. Center: Weathered 2-Tier Wooden Showa Plant Stand (x=19..47, y=10..29) ---
    # Back upper wooden shelf (3/4 top surface y=13..16 + legs down to y=28)
    _draw_top_plane(c, 20, 13, 46, 16, dw[0], wd[2], wd[3], wd[4], cd[4], dw[1], grain=True)
    # Rear stand legs
    c.fill_rect(21, 17, 22, 27, dw[1])
    c.fill_rect(44, 17, 45, 27, dw[1])

    # Upper Tier Potted Plants sitting on back shelf (y=3..15):
    # (2a) Glazed blue ceramic pot with upright Sansevieria / Aloe succulent rosettes (x=21..28)
    draw_terracotta_pot(25, 10, 3, 4, "ceramic_blue")
    for sx, sy_top, col in ((23, 6, tl[3]), (25, 4, fl[5]), (27, 6, tl[4]), (24, 5, fl[4])):
        c.vline(sx, sy_top, 10, col)
        c.set(sx, sy_top, fl[6])

    # (2b) Lush Blooming Red Geraniums (赤いゼラニウム) in warm terracotta pot (x=30..38)
    draw_terracotta_pot(34, 9, 4, 5, "terra")
    # Bushy scalloped geranium foliage
    c.fill_ellipse(34, 8, 4.8, 2.6, fl[2])
    for gx, gy in ((31, 7), (33, 6), (36, 7), (34, 8), (37, 8)):
        c.fill_rect(gx, gy, gx + 1, gy + 1, fl[4])
        c.set(gx, gy, fl[5])
    # Vivid crimson flower umbels rising above foliage!
    for fx, fy in ((31, 4), (34, 3), (37, 5)):
        c.fill_rect(fx - 1, fy, fx + 1, fy + 1, rd[3])
        c.set(fx, fy - 1, rd[4])
        c.set(fx - 1, fy, rd[5])
        c.set(fx + 1, fy + 1, rd[2])
        c.vline(fx, fy + 2, 7, fl[3])

    # (2c) Cute round spiky cactus & pink bud in tiny clay pot (x=40..45)
    draw_terracotta_pot(43, 10, 2, 4, "terra")
    c.fill_ellipse(43, 8, 2.2, 2.4, fl[3])
    c.vline(42, 7, 9, fl[5])
    c.set(43, 5, pk[4])  # tiny pink cactus blossom!
    c.set(44, 6, wh[5])

    # Front Lower Wooden Step Shelf (x=19..47, y=20..23, legs down to y=29)
    _draw_top_plane(c, 19, 20, 47, 23, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1], grain=True)
    c.fill_rect(20, 24, 22, 29, dw[0])
    c.vline(21, 24, 28, wd[3])
    c.fill_rect(44, 24, 46, 29, dw[0])
    c.vline(45, 24, 28, wd[2])
    c.hline(22, 44, 26, wd[2])

    # Lower Tier Plants sitting on front step & alley ground (y=13..29):
    # (2d) Recycled Showa square metal tin can (一斗缶) planter with cascading green fern (x=21..27, y=16..22)
    _draw_top_plane(c, 21, 16, 27, 18, sl[1], sl[3], sl[4], sl[5], sl[6], sl[2])
    c.fill_rect(22, 17, 26, 17, so[1])
    c.fill_rect(21, 19, 27, 22, sl[3])
    c.vline(22, 19, 21, sl[5])
    c.set(25, 20, or_[2])  # rust spot on tin can
    # Cascading green fern fronds
    for fx, fy in ((20, 16), (22, 14), (24, 13), (26, 15), (27, 17)):
        c.fill_rect(fx, fy, fx + 1, fy + 1, ln[4])
        c.set(fx, fy, fl[6])

    # (2e) Terracotta pot with cheerful Yellow/Orange Marigolds (x=29..36, y=15..22)
    draw_terracotta_pot(33, 17, 3, 4, "terra")
    c.fill_ellipse(33, 16, 3.5, 1.8, fl[3])
    for mx, my, mc in ((31, 14, yl[4]), (33, 13, or_[4]), (35, 14, yl[5])):
        c.fill_rect(mx, my, mx + 1, my + 1, mc)
        c.set(mx, my, yl[5])

    # (2f) Plump echeveria succulent dish on right of lower shelf (x=38..45, y=16..22)
    draw_terracotta_pot(41, 18, 3, 3, "ceramic_blue")
    c.fill_ellipse(41, 16.5, 2.8, 1.8, tl[3])
    c.set(40, 16, tl[5])
    c.set(42, 16, tl[4])
    c.set(41, 15, pk[4])

    # --- 3. Right: Iconic Showa Sky-Blue Plastic Watering Can (ポリじょうろ, x=48..61, y=14..29) ---
    # Angled pouring spout extending left-upward (x=48..53, y=17..24)
    c.line(53, 24, 49, 18, bl[3])
    c.line(53, 25, 49, 19, nv[2])
    c.line(54, 24, 50, 18, bl[4])
    # Cream-white conical sprinkler rose head (ハス口) at tip (x=47..50, y=16..19)
    c.fill_rect(48, 16, 50, 18, cr[5])
    c.set(47, 17, wh[6])
    c.set(48, 16, wh[6])
    c.set(48, 18, cr[3])

    # Arched top plastic carry handle & rear grip (x=53..61, y=14..25)
    c.hline(54, 58, 14, bl[4])
    c.hline(54, 58, 15, bl[5])
    c.vline(53, 15, 18, bl[4])
    c.vline(59, 15, 25, bl[3])
    c.vline(60, 16, 24, nv[2])

    # Cylindrical blue plastic watering can tank (x=52..59, y=17..29) with 4px 3/4 top ellipse
    for py in range(19, 29):
        for px in range(52, 60):
            if px in (52, 59) or py == 28:
                c.set(px, py, nv[1])
            elif px <= 54:
                c.set(px, py, bl[4])
            elif px <= 57:
                c.set(px, py, bl[3])
            else:
                c.set(px, py, bl[2])
    c.vline(53, 20, 27, bl[5])  # glossy plastic highlight rib
    # 3/4 elliptical tank top & dark water fill opening
    c.fill_ellipse(55.5, 18.5, 3.8, 1.8, nv[1])
    c.fill_ellipse(55.5, 18.5, 3.0, 1.2, bl[4])
    c.fill_rect(54, 18, 56, 19, gl[1])  # dark water hole on top
    c.set(55, 18, gl[5])

    c.save("jp-j12-alley-potted-row")


# ==============================================================================
# 3. jp-j12-milk-delivery-bx (32x32, 2x2, Class B) — 대문 옆 나무 우유배달함과 유리병
# ==============================================================================
def gen_milk_delivery_bx() -> None:
    """
    Cute nostalgic white-and-blue wooden Japanese morning milk-delivery box
    mounted on a low post with two fresh glass milk bottles beside it.
    """
    c = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    pk = P["pink"]
    gl = P["glass"]
    sl = P["steel"]
    st = P["stone"]
    cn = P["concrete"]
    ms = P["moss"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 24, 29, 30, pv[0], pv[1])

    # --- 1. Low Wooden Mounting Post & Mossy Stone Doorstep Slab ---
    # Sturdy cedar mounting post behind/under the milk box (x=8..14, y=2..29)
    _draw_top_plane(c, 8, 2, 14, 5, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1])
    c.fill_rect(8, 19, 14, 28, dw[0])
    c.fill_rect(9, 19, 13, 27, wd[3])
    c.vline(9, 19, 27, wd[4])
    c.vline(13, 19, 27, wd[2])
    # Concrete base collar around post foot (x=6..16, y=26..29)
    c.fill_rect(6, 26, 16, 29, cn[1])
    c.hline(7, 15, 26, cn[4])
    c.fill_rect(7, 27, 15, 28, cn[2])
    c.set(7, 28, ms[2])

    # Low stone doorstep / concrete milk bottle pad on the right (x=17..29, y=22..29)
    _draw_top_plane(c, 17, 22, 29, 26, st[0], st[3], st[4], st[5], st[6], st[1])
    c.fill_rect(17, 27, 29, 29, st[0])
    c.fill_rect(18, 27, 28, 28, st[2])
    c.set(18, 28, ms[2])
    c.set(27, 28, ms[3])

    # --- 2. Nostalgic White-and-Blue Wooden Milk Delivery Box (牛乳箱, x=3..19, y=5..20) ---
    # 6px-deep 3/4 slanted/pitched cobalt-blue painted wooden lid (x=3..19, y=5..10)
    _draw_top_plane(c, 3, 5, 19, 10, nv[0], bl[2], bl[3], bl[4], bl[5], nv[1])
    # Metal piano-hinge strip along back of lid & cute round pull knob at front
    c.hline(5, 17, 5, sl[4])
    c.set(11, 9, wh[6])

    # White-painted wooden box body (x=4..18, y=11..20)
    c.fill_rect(4, 11, 18, 20, nv[0])
    c.fill_rect(5, 11, 17, 19, wh[5])
    c.vline(5, 11, 19, wh[6])   # sunlit left edge
    c.vline(17, 11, 19, cw[2])  # right edge shading
    # Classic Showa cobalt-blue painted border & dairy brand emblem band!
    c.hline(5, 17, 11, cw[3])   # lid overhang shadow on white wood
    c.stroke_rect(6, 12, 16, 18, bl[3])
    # Iconic dairy crown/clover crest & bold blue brand stripe inside panel
    c.fill_rect(8, 13, 14, 15, bl[3])
    c.set(11, 13, yl_dot := P["yellow"][4])  # tiny gold crown/star dot!
    c.hline(9, 13, 14, wh[6])
    # Red "毎日/牛乳" accent stamp & silver side clasp
    c.fill_rect(8, 16, 9, 17, rd[3])
    c.hline(11, 14, 17, bl[2])
    c.set(17, 15, sl[5])

    # --- 3. Two Fresh Showa Glass Milk Bottles beside Box (x=19..28, y=13..25) ---
    def draw_milk_bottle(bx: int, by: int, cap_col: RGBA, cap_hi: RGBA) -> None:
        """4px wide nostalgic tapered glass milk bottle filled with creamy white milk."""
        # Lower glass cylinder filled with creamy fresh milk (by+4 .. by+10)
        c.fill_rect(bx, by + 4, bx + 3, by + 10, cw[1])
        c.fill_rect(bx + 1, by + 4, bx + 2, by + 9, wh[6])
        c.vline(bx, by + 4, by + 9, cw[3])
        c.vline(bx + 1, by + 5, by + 9, wh[6])  # bright glass highlight
        c.vline(bx + 2, by + 5, by + 9, cr[6])  # rich cream milk tone
        c.vline(bx + 3, by + 4, by + 9, gl[4])  # cyan glass refraction edge
        c.hline(bx + 1, bx + 2, by + 10, cw[2])
        # Tiny blue/red printed dairy logo dot on bottle belly!
        c.set(bx + 2, by + 7, cap_col)
        # Tapered clear glass shoulder & neck (by+1 .. by+3)
        c.fill_rect(bx + 1, by + 2, bx + 2, by + 3, gl[5])
        c.set(bx + 1, by + 3, wh[6])
        # Iconic round glass lip & pastel paper pull-cap on top (by .. by+1)
        c.hline(bx, bx + 3, by + 1, gl[6])
        c.hline(bx + 1, bx + 2, by, cap_col)
        c.set(bx + 1, by, cap_hi)

    # Bottle 1 (Back-left on stone pad, blue paper cap): x=19..22, y=13..23
    draw_milk_bottle(19, 13, bl[4], bl[5])
    # Bottle 2 (Front-right on stone pad, cheerful red/pink paper cap): x=24..27, y=14..24
    draw_milk_bottle(24, 14, rd[4], pk[5])

    c.save("jp-j12-milk-delivery-bx")


# ==============================================================================
# 4. jp-j12-wood-utility-pole (32x64, 2x4, Class A) — 쇼와 낡은 나무 전봇대와 갓 가로등
# ==============================================================================
def gen_wood_utility_pole() -> None:
    """
    Tall weathered dark-creosote wooden Showa neighborhood utility pole
    with ceramic insulators, warm enamel-shade streetlamp and metal address plate.
    """
    c = Canvas(32, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    md = P["midori"]
    cn = P["concrete"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 56, 26, 62, pv[0], pv[1])

    # --- 1. Tall Dark-Creosote Cylindrical Wooden Pole (x=10..17, y=3..59) ---
    # Pole shaft cylindrical shading (8px diameter)
    for y in range(6, 59):
        c.set(10, y, dw[0])
        c.set(11, y, wd[3] if (y * 3) % 7 != 0 else dw[4])
        c.set(12, y, dw[5] if (y * 5) % 9 != 0 else cd[3])
        c.set(13, y, dw[4])
        c.set(14, y, dw[3] if (y + 2) % 6 != 0 else dw[2])
        c.set(15, y, dw[2])
        c.set(16, y, dw[1])
        c.set(17, y, dw[0])

    # 5px-tall 3/4 Elliptical Timber Top Cap (x=10..17, y=3..7 — complies with view34-guide column ellipse!)
    c.fill_ellipse(13.5, 5.0, 4.0, 2.3, dw[0])
    c.fill_ellipse(13.5, 5.0, 3.1, 1.5, cd[4])
    c.hline(12, 14, 4, cd[5])
    c.set(13, 5, wd[3])  # concentric timber heartwood ring
    c.hline(11, 15, 6, cd[5])

    # Alternating iron lineman climbing pegs (足場釘) down both sides of pole
    for py in (19, 27, 35, 43, 51):
        c.hline(8, 9, py, sl[4])
        c.set(8, py - 1, sl[5])
    for py in (23, 31, 39, 47):
        c.hline(18, 19, py, sl[3])
        c.set(19, py - 1, sl[4])

    # --- 2. Galvanized Steel Crossarm & Glossy White Ceramic Insulators (x=3..24, y=8..18) ---
    # Diagonal steel V-braces supporting crossarm
    c.line(7, 13, 11, 18, sl[3])
    c.line(20, 13, 16, 18, sl[2])
    # Horizontal steel crossarm bar (x=3..24, y=11..13)
    c.fill_rect(3, 11, 24, 13, kr[0])
    c.hline(4, 23, 11, sl[5])
    c.hline(4, 23, 12, sl[3])
    c.set(13, 12, sl[6])  # center mounting bolt
    c.set(14, 12, sl[5])

    # 4 White Porcelain Pin Insulators (白い碍子) atop crossarm
    for ix in (4, 8, 18, 22):
        c.fill_rect(ix, 8, ix + 1, 10, wh[5])
        c.set(ix, 8, wh[6])
        c.set(ix + 1, 9, cw[3])
        c.set(ix, 10, cw[2])

    # Small Showa Grey Pole-Mounted Transformer Bucket on left (x=4..9, y=16..24)
    c.fill_rect(4, 17, 9, 24, kr[0])
    c.fill_rect(5, 18, 8, 23, ib[4])
    c.vline(5, 18, 23, ib[6])
    c.vline(8, 18, 23, ib[2])
    # 3px 3/4 elliptical transformer lid
    c.fill_ellipse(6.5, 17.0, 2.7, 1.3, ib[6])
    c.set(6, 16, wh[5])  # tiny porcelain bushing

    # --- 3. Gooseneck Bracket & Warm Glowing Enamel-Shade Streetlamp (x=17..29, y=21..33) ---
    # Iron mounting collar around pole at y=22..25
    c.hline(10, 17, 23, sl[4])
    c.hline(10, 17, 24, kr[1])
    # Curved gooseneck steel pipe arcing out to x=24
    c.hline(18, 22, 22, sl[4])
    c.hline(19, 23, 21, sl[5])
    c.set(24, 22, sl[4])
    c.vline(24, 23, 25, sl[3])

    # Classic Showa Scalloped Enamel Radial Streetlamp Shade (笠付き裸電球, x=19..29, y=25..29)
    # Dark nostalgic forest-teal enamel top hood + bright white reflective underside
    c.fill_rect(23, 24, 25, 25, md[2])
    c.hline(21, 27, 26, md[4])
    c.set(21, 26, md[5])
    c.hline(20, 28, 27, md[3])
    c.hline(19, 29, 28, md[1])
    c.hline(20, 28, 29, wh[5])
    # Warm glowing incandescent bulb peeking below shade (x=23..25, y=29..32)
    c.fill_rect(23, 29, 25, 31, yl[5])
    c.set(24, 30, cr[6])
    c.set(24, 32, yl[4])
    c.set(22, 30, or_[4])  # warm sunset-amber glow rim
    c.set(26, 30, or_[4])

    # --- 4. Vertical Chonaikai Enamel Address Plate & Retro Tin Band on Pole (y=29..51) ---
    # Long vertical blue-and-white Japanese chome address plate (住居表示板, x=12..15, y=29..42)
    c.fill_rect(12, 29, 15, 42, nv[1])
    c.fill_rect(12, 29, 14, 41, bl[3])
    c.vline(12, 29, 41, bl[4])
    # Crisp white vertical kanji & chome number blocks
    for ay in (31, 33, 35, 38, 40):
        c.hline(13, 14, ay, wh[6])
    c.fill_rect(12, 40, 14, 41, rd[3])  # small red fire-hydrant directional bottom tab
    c.set(13, 40, wh[6])

    # Yellow-and-black diagonal safety reflector / retro poster wrap below (x=11..16, y=45..50)
    c.fill_rect(11, 45, 16, 50, yl[4])
    for sy in range(45, 51):
        for sx in range(11, 17):
            if (sx + sy) % 3 == 0:
                c.set(sx, sy, kr[1])

    # --- 5. Concrete Pole Base Collar & Alley Weeds (x=8..19, y=54..60) ---
    c.fill_ellipse(13.5, 55.5, 5.2, 2.0, cn[4])
    c.fill_rect(9, 56, 18, 59, cn[2])
    c.vline(9, 56, 59, cn[1])
    c.vline(18, 56, 59, cn[1])
    c.hline(10, 17, 59, cn[1])
    # Alley weeds & tiny yellow dandelion sprouting beside pole base
    for wx, wy, wc in ((8, 58, fl[3]), (9, 57, fl[4]), (18, 58, ms[3]), (19, 57, fl[4])):
        c.set(wx, wy, wc)
    c.set(8, 56, yl[5])

    c.save("jp-j12-wood-utility-pole")


# ==============================================================================
# 5. jp-j12-alley-water-pump (32x48, 2x3, Class A) — 동네 골목 수동 작두펌프와 대야
# ==============================================================================
def gen_alley_water_pump() -> None:
    """
    Classic forest-green cast-iron Japanese manual hand water-well pump
    (gacha-ponpu) over a mossy stone basin with wooden bucket.
    """
    c = Canvas(32, 48)
    gn = P["green"]
    md = P["midori"]
    fl = P["foliage"]
    ms = P["moss"]
    st = P["stone"]
    fg = P["flagstone"]
    as_ = P["asphalt"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    gl = P["glass"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    ch = P["cha"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 39, 29, 46, pv[0], pv[1])

    # --- 1. Mossy 3/4 Carved Stone Wash Basin (石造りの流し・水場, x=3..28, y=25..44) ---
    # Outer stone block shell
    c.fill_rect(3, 26, 28, 44, st[0])
    # 3/4 Top Rim of Hollowed Stone Basin (x=4..27, y=26..36)
    c.fill_rect(4, 26, 27, 36, st[4])
    c.hline(4, 27, 26, st[5])
    c.vline(4, 26, 36, st[5])
    # Left raised stone pump-mounting plinth (x=4..14, y=23..30, 5px 3/4 top surface!)
    _draw_top_plane(c, 4, 23, 14, 28, st[0], st[3], st[4], st[5], st[6], st[1])
    c.fill_rect(5, 29, 13, 30, st[2])

    # Sunken Wet Basin Interior Floor (x=6..25, y=29..35, leaving 2px thick front/side stone walls)
    c.fill_rect(14, 28, 25, 35, st[1])
    c.fill_rect(6, 31, 25, 35, as_[1])
    c.fill_rect(7, 32, 24, 34, as_[2])
    # Wet water puddles & iron drain grate on basin floor
    c.fill_rect(8, 32, 13, 34, gl[2])
    c.hline(9, 12, 33, gl[4])
    c.set(10, 33, gl[5])
    # Front stone wall bevel highlight (y=36) & weathered mossy front face (y=37..43)
    c.hline(4, 27, 36, st[6])
    c.hline(4, 27, 37, st[2])
    for y in range(38, 44):
        for x in range(4, 28):
            col = st[3] if x < 16 else fg[2]
            if (x + y * 3) % 7 == 0:
                col = st[2]
            c.set(x, y, col)
    # Stone mortar joint lines & lush damp alley moss patches!
    c.vline(15, 37, 43, st[1])
    for mx, my, mc in (
        (4, 38, ms[3]), (5, 39, ms[2]), (6, 42, ms[2]), (7, 43, fl[2]),
        (14, 41, ms[2]), (15, 42, ms[3]), (16, 43, ms[1]),
        (25, 38, ms[3]), (26, 39, ms[2]), (27, 41, ms[1]), (24, 43, ms[2]),
    ):
        c.set(mx, my, mc)

    # --- 2. Traditional Cedar Wooden Water Bucket (木桶, x=15..25, y=26..36) ---
    # Bucket cylindrical cedar staves sitting inside right side of stone basin
    for py in range(28, 36):
        for px in range(15, 26):
            if px in (15, 25) or py == 35:
                c.set(px, py, dw[0])
            elif px in (17, 20, 23):
                c.set(px, py, wd[3])  # stave seam lines
            elif px < 20:
                c.set(px, py, cd[4])
            else:
                c.set(px, py, cd[2])
    # Twin dark copper/iron hoops around bucket (y=30 & y=33)
    c.hline(16, 24, 30, kr[2])
    c.hline(16, 24, 33, kr[2])
    c.set(17, 30, sl[4])
    c.set(17, 33, sl[4])
    # 4px-tall 3/4 Elliptical Bucket Rim brimming with sparkling clear well water (y=26..29)
    c.fill_ellipse(20.0, 27.5, 5.2, 2.0, dw[0])
    c.fill_ellipse(20.0, 27.5, 4.4, 1.4, cd[5])
    c.fill_ellipse(20.0, 27.5, 3.6, 1.0, gl[4])
    c.hline(18, 21, 27, gl[5])
    c.set(19, 27, wh[6])  # sparkling ripple highlight!

    # --- 3. Classic Forest-Green Cast-Iron Hand Pump (ガチャポンプ, x=5..24, y=4..27) ---
    # Bolted octagonal cast-iron pedestal flange on stone plinth (x=6..13, y=22..26)
    c.fill_ellipse(9.5, 24.5, 3.8, 1.6, gn[0])
    c.fill_ellipse(9.5, 24.0, 3.0, 1.2, md[3])
    c.set(7, 24, sl[5])   # anchor bolt left
    c.set(12, 24, sl[4])  # anchor bolt right

    # Lower cylindrical cast-iron standpipe (x=8..11, y=16..24)
    for py in range(16, 25):
        c.set(8, py, gn[0])
        c.set(9, py, gn[3])
        c.set(10, py, md[2])
        c.set(11, py, gn[0])

    # Flared central cast-iron pump cylinder chamber with raised relief ribs (x=6..13, y=9..17)
    for py in range(9, 18):
        for px in range(6, 14):
            if px in (6, 13):
                c.set(px, py, gn[0])
            elif px <= 8:
                c.set(px, py, gn[4] if px == 7 else gn[3])
            elif px <= 10:
                c.set(px, py, gn[2])
            else:
                c.set(px, py, md[1])
    # Horizontal cast-iron flange collar rings at y=10 & y=16
    c.hline(6, 13, 10, gn[4])
    c.hline(6, 13, 16, md[3])
    c.set(9, 13, ch[4])  # tiny vintage cast-iron maker's plaque / rust touch

    # 5px-tall 3/4 Rounded Elliptical Cast-Iron Pump Cap Dome (x=6..13, y=5..9)
    c.fill_ellipse(9.5, 7.2, 3.8, 2.2, gn[0])
    c.fill_ellipse(9.5, 7.2, 3.0, 1.5, gn[3])
    c.hline(8, 10, 6, gn[4])
    c.set(8, 7, gn[5])
    # Vertical steel piston rod emerging from center of cap (x=9..10, y=3..6)
    c.vline(9, 4, 6, sl[5])
    c.vline(10, 4, 6, sl[3])

    # Curved Cast-Iron Spout extending right over the wooden bucket (x=13..19, y=15..20)
    c.fill_rect(13, 15, 18, 17, gn[0])
    c.hline(13, 17, 15, gn[4])
    c.hline(13, 18, 16, gn[2])
    c.fill_rect(17, 17, 19, 19, gn[0])
    c.set(18, 17, gn[3])
    c.set(18, 18, md[2])
    # Fresh sparkling water stream & droplets falling from spout into bucket! (x=18..19, y=20..26)
    c.vline(18, 20, 23, gl[5])
    c.set(18, 21, wh[6])
    c.set(19, 25, gl[6])
    c.set(17, 26, wh[6])

    # Sweeping Cast-Iron Lever Handle (x=5..24, y=3..14)
    # Pivot bracket ears on left-back of cap (x=5..8, y=4..6)
    c.fill_rect(5, 4, 7, 6, gn[0])
    c.set(6, 5, sl[5])  # pivot pin
    # Long curved iron lever sweeping over piston rod and angling down-right (x=6..24, y=3..14)
    c.line(6, 4, 11, 4, gn[4])
    c.line(6, 5, 11, 5, md[2])
    c.line(11, 4, 23, 12, gn[4])
    c.line(11, 5, 23, 13, gn[1])
    # Weighted rounded ball grip at end of pump handle (x=22..24, y=12..14)
    c.fill_rect(22, 12, 24, 14, gn[0])
    c.set(23, 12, gn[4])
    c.set(23, 13, ch[3])  # hand-worn iron/rust sheen on grip

    c.save("jp-j12-alley-water-pump")


# ==============================================================================
# 6. jp-j12-fire-bell-tower (48x64, 3x4, Class A) — 쇼와 동네 방화 경종대(히노미야구라)
# ==============================================================================
def gen_fire_bell_tower() -> None:
    """
    Tall nostalgic Showa neighborhood rusted-steel fire-watch bell tower lattice
    topped with a tiny pitched roof, bronze alarm bell and ladder.
    """
    c = Canvas(48, 64)
    sl = P["steel"]
    ib = P["ibushi"]
    kw = P["kawara"]
    kr = P["kuro"]
    ch = P["cha"]
    br = P["brick"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    cn = P["concrete"]
    ms = P["moss"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 54, 43, 62, pv[0], pv[1])

    # --- 1. Four 3/4 Concrete Foundation Piers (基礎ブロック, y=49..61) ---
    # Rear-left & Rear-right concrete blocks (recessed higher & darker for 3/4 depth)
    _draw_top_plane(c, 11, 49, 16, 52, cn[1], cn[2], cn[3], cn[4], cn[5], cn[1])
    c.fill_rect(11, 53, 16, 55, cn[2])
    _draw_top_plane(c, 31, 49, 36, 52, cn[1], cn[2], cn[3], cn[4], cn[5], cn[1])
    c.fill_rect(31, 53, 36, 55, cn[2])

    # --- 2. Lower Steel Angle-Iron Lattice Truss Tower (y=28..57) ---
    # Rear legs & rear X-bracing drawn FIRST so front frame cleanly overlaps in 3/4!
    c.line(15, 28, 13, 50, ib[2])
    c.line(32, 28, 34, 50, ib[2])
    # Rear horizontal & X-struts (subtle darker steel)
    for ry in (35, 43):
        c.hline(14, 33, ry, ib[1])
    c.line(15, 29, 33, 35, ib[1])
    c.line(32, 29, 14, 35, ib[1])
    c.line(14, 36, 33, 43, ib[1])
    c.line(33, 36, 14, 43, ib[1])

    # Front two main angle-iron legs (slight structural truss stance: top x=13/34 -> base x=9/38)
    # Drawn 2px thick with rusted-steel highlights!
    for step in range(29, 56):
        t = (step - 29) / 26.0
        lx = int(round(13 - 4 * t))
        rx = int(round(34 + 4 * t))
        # Left front leg
        c.set(lx, step, kr[0])
        c.set(lx + 1, step, ch[4] if step % 5 == 0 else sl[4])
        # Right front leg
        c.set(rx - 1, step, br[3] if (step + 2) % 6 == 0 else sl[3])
        c.set(rx, step, kr[0])

    # Front Horizontal Truss Girts (y=36, y=45, y=52) & Crisp X-Braces
    girts = [(12, 35, 36), (11, 36, 45), (10, 37, 52)]
    for gx1, gx2, gy in girts:
        c.hline(gx1, gx2, gy, sl[4])
        c.hline(gx1, gx2, gy + 1, kr[1])
        # Rust rivets at corners
        c.set(gx1 + 1, gy, ch[3])
        c.set(gx2 - 1, gy, ch[3])

    # Bay 1 Front X-brace (y=29..36)
    c.line(14, 29, 34, 35, sl[3])
    c.line(33, 29, 13, 35, sl[4])
    # Bay 2 Front X-brace (y=37..45)
    c.line(13, 37, 35, 44, sl[3])
    c.line(34, 37, 12, 44, ch[4])
    # Bay 3 Front X-brace (y=46..52)
    c.line(12, 46, 36, 51, ch[3])
    c.line(35, 46, 11, 51, sl[4])

    # Front-left & Front-right 3/4 Concrete Foundation Piers (x=7..13 & x=34..40, y=54..61)
    _draw_top_plane(c, 7, 54, 13, 58, cn[0], cn[3], cn[4], cn[5], cn[6], cn[1])
    c.fill_rect(7, 59, 13, 61, cn[0])
    c.fill_rect(8, 59, 12, 60, cn[3])
    c.set(8, 60, ms[2])

    _draw_top_plane(c, 34, 54, 40, 58, cn[0], cn[3], cn[4], cn[5], cn[6], cn[1])
    c.fill_rect(34, 59, 40, 61, cn[0])
    c.fill_rect(35, 59, 39, 60, cn[3])
    c.set(39, 60, ms[2])

    # Vertical Steel Climbing Ladder running from Watch Platform to Ground (x=19..23, y=28..59)
    c.vline(19, 28, 59, kr[0])
    c.vline(20, 28, 59, sl[5])
    c.vline(23, 28, 59, sl[4])
    c.vline(24, 28, 59, kr[0])
    for rung_y in range(30, 59, 3):
        c.hline(20, 23, rung_y, sl[6] if rung_y % 6 == 0 else sl[4])
    # Safety hoop rings around upper ladder (y=31, 36, 41)
    for hy in (31, 36, 41):
        c.set(18, hy, sl[3])
        c.set(25, hy, sl[3])

    # Cute Red Neighborhood Fire-Extinguisher Box (消火器箱) beside right pier (x=38..43, y=48..57)
    _draw_top_plane(c, 38, 48, 43, 51, rd[0], rd[2], rd[3], rd[4], rd[5], rd[1])
    c.fill_rect(38, 52, 43, 57, rd[0])
    c.fill_rect(39, 52, 42, 56, rd[3])
    c.fill_rect(40, 53, 41, 55, wh[6])  # small white vertical label

    # --- 3. Elevated 3/4 Observation Platform & Guardrail (見張り台, x=11..36, y=19..29) ---
    # Rear guardrail bar (y=19)
    c.hline(12, 35, 19, ib[3])
    for bx in range(14, 35, 4):
        c.vline(bx, 19, 23, ib[2])
    # 3/4 Steel Grate Observation Floor Deck (x=12..35, y=23..28, 6px deep!)
    _draw_top_plane(c, 12, 23, 35, 28, kr[0], ib[2], sl[3], sl[4], sl[5], kr[1])
    # Front Waist-High Steel Guardrail (x=11..36, y=21..28)
    c.hline(11, 36, 21, sl[5])
    c.hline(11, 36, 22, kr[1])
    c.hline(11, 36, 25, sl[4])
    for bx in (11, 15, 19, 24, 28, 32, 36):
        c.vline(bx, 21, 27, sl[4] if bx < 25 else sl[3])
    # Iconic Red & White "火の用心" Fire-Caution Plaque mounted on front railing (x=23..31, y=22..26)
    c.fill_rect(23, 22, 31, 26, rd[0])
    c.fill_rect(24, 23, 30, 25, rd[3])
    c.set(25, 24, wh[6])
    c.set(27, 24, wh[6])
    c.set(29, 24, yl[5])

    # --- 4. Upper Belfry Posts, Hanging Bronze Hansho Bell & Pitched Roof (y=1..23) ---
    # Rear belfry posts
    c.vline(15, 11, 23, ib[2])
    c.vline(32, 11, 23, ib[2])
    # Front belfry posts (strict vertical sides!)
    c.fill_rect(13, 11, 14, 23, kr[0])
    c.vline(14, 11, 23, sl[4])
    c.fill_rect(33, 11, 34, 23, kr[0])
    c.vline(33, 11, 23, ch[4])  # weathered rust sheen

    # Hanging Antique Bronze Fire-Alarm Bell (半鐘 Hansho, x=20..27, y=11..19)
    c.vline(23, 11, 12, kr[1])  # iron suspension shackle
    c.vline(24, 11, 12, sl[4])
    # Domed bronze bell shoulder & body (x=21..26, y=13..17)
    c.fill_rect(22, 13, 25, 14, or_[3])
    c.set(22, 13, yl[5])
    for by in range(14, 18):
        c.set(21, by, ch[1])
        c.set(22, by, yl[4])
        c.set(23, by, or_[4])
        c.set(24, by, or_[3])
        c.set(25, by, ch[3])
        c.set(26, by, ch[1])
    # Flared bronze bell rim at y=18
    c.hline(20, 27, 18, or_[3])
    c.hline(21, 24, 18, yl[5])
    c.hline(21, 26, 19, ch[1])
    # Hanging red-and-white braided pull rope dangling to platform (x=26, y=16..22)
    for ry in range(16, 23):
        c.set(27, ry, rd[4] if ry % 2 == 0 else wh[5])

    # Cute 3/4 Pitched Hexagonal/Hipped Galvanized Metal Belfry Roof (x=10..37, y=3..11)
    # Finial lightning spike at peak (x=23..24, y=1..3)
    c.vline(23, 1, 3, sl[5])
    c.set(24, 2, sl[3])
    c.hline(22, 25, 3, kw[5])
    # Pitched 3/4 roof slope (8px tall visible roof planes y=4..10 + 1px dark eave y=11)
    roof_rows = [
        (4, 19, 28),
        (5, 17, 30),
        (6, 15, 32),
        (7, 13, 34),
        (8, 12, 35),
        (9, 10, 37),
    ]
    for ry, rx1, rx2 in roof_rows:
        for rx in range(rx1, rx2 + 1):
            if rx in (rx1, rx2):
                c.set(rx, ry, kw[0])
            elif rx < 23:
                # Sunlit left-front galvanized roof facet with subtle seam ribs
                c.set(rx, ry, kw[6] if (rx + ry) % 4 == 0 else kw[5])
            elif rx == 23 or rx == 24:
                c.set(rx, ry, sl[6])  # central ridge seam highlight
            else:
                # Shaded right-front roof facet with warm Showa rust spots
                col = kw[3] if (rx - ry) % 4 != 0 else kw[4]
                if (rx in (29, 30) and ry in (7, 8)) or (rx == 33 and ry == 9):
                    col = ch[4]
                c.set(rx, ry, col)
    # Crisp horizontal galvanized front eave fascia & underside shadow (y=10..11)
    c.hline(10, 37, 10, sl[6])
    c.set(10, 10, kw[0])
    c.set(37, 10, kw[0])
    c.hline(26, 36, 10, kw[4])
    c.hline(11, 36, 11, kr[0])

    c.save("jp-j12-fire-bell-tower")


# ==============================================================================
# 7. jp-j12-cat-sunbathing-wl (48x32, 3x2, Class B) — 블록담장 위 낮잠 자는 치즈 고양이
# ==============================================================================
def gen_cat_sunbathing_wl() -> None:
    """
    Grey concrete-block Showa neighborhood garden wall topped with a cozy
    curled-up orange tabby cat snoozing in warm late-afternoon sunlight.
    """
    c = Canvas(48, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["stone"]
    fl = P["foliage"]
    ln = P["lawn"]
    ms = P["moss"]
    or_ = P["orange"]
    yl = P["yellow"]
    br = P["brick"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    pk = P["pink"]
    kr = P["kuro"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 45, 30, pv[0], pv[1])

    # --- 1. Subtle Garden Hedge Greenery Peeking Behind Wall Left (x=5..16, y=4..8) ---
    for hx, hy, hc in (
        (6, 7, fl[2]), (7, 6, fl[4]), (8, 5, fl[5]), (9, 6, fl[3]),
        (10, 7, fl[2]), (11, 5, fl[4]), (12, 6, ln[4]), (13, 7, fl[3]),
        (14, 6, fl[4]), (15, 7, fl[2]),
    ):
        c.fill_rect(hx, hy, hx + 1, hy + 1, hc)
    # Two tiny warm pink sasanqua/camellia buds in the hedge behind wall
    c.set(8, 6, pk[4])
    c.set(13, 6, pk[5])

    # --- 2. Showa Concrete-Block Garden Wall (ブロック塀, x=3..44, y=8..28) ---
    # 6px-deep 3/4 Top Concrete Coping Cap bathed in warm late-afternoon golden light (y=8..13)
    _draw_top_plane(c, 3, 8, 44, 13, cn[0], cn[3], cn[4], cn[5], cr[5], cn[1])
    # Warm golden-hour sunlit patch across top of wall coping
    for x in range(5, 39):
        if x % 10 == 4:
            c.vline(x, 9, 11, cn[3])  # coping block mortar joints
        elif x < 34:
            c.set(x, 9, cr[5] if x < 26 else cn[5])
            c.set(x, 10, cn[5] if x < 28 else cn[4])
    c.hline(4, 36, 12, cr[6])  # warm sunset front-edge bevel highlight!

    # Front Face: 3 Staggered Courses of Grey Concrete Blocks (y=14..28)
    c.fill_rect(3, 14, 44, 28, cn[0])
    c.fill_rect(4, 14, 43, 27, cn[3])

    # Horizontal mortar bed joints at y=18 and y=23
    c.hline(4, 43, 18, cn[1])
    c.hline(4, 43, 19, cn[4])
    c.hline(4, 43, 23, cn[1])
    c.hline(4, 43, 24, cn[4])

    # Staggered vertical mortar joints per course
    for vx in (13, 23, 33):
        c.vline(vx, 14, 17, cn[1])
        c.vline(vx + 1, 14, 17, cn[4])
        c.vline(vx, 24, 27, cn[1])
    for vx in (8, 18, 28, 38):
        c.vline(vx, 19, 22, cn[1])
        c.vline(vx + 1, 19, 22, cn[4])

    # Iconic Showa Diamond/Flower Openwork Breeze-Blocks (透かしブロック) in top course!
    for bx in (6, 16, 26, 36):
        # Recessed diamond cutout window showing dark garden foliage behind
        c.fill_rect(bx, 15, bx + 4, 17, cn[1])
        c.fill_rect(bx + 1, 15, bx + 3, 17, fl[1])
        c.set(bx + 2, 16, fl[2])
        # Four concrete corner spandrels framing the diamond cutout
        c.set(bx, 15, cn[3])
        c.set(bx + 4, 15, cn[3])
        c.set(bx, 17, cn[2])
        c.set(bx + 4, 17, cn[2])

    # Trailing green ivy vine draping over left end of concrete wall (x=4..10, y=9..21)
    ivy_pts = [(5, 9), (6, 10), (5, 12), (7, 13), (6, 15), (5, 17), (7, 18), (6, 20)]
    for ix, iy in ivy_pts:
        c.fill_rect(ix, iy, ix + 1, iy + 1, fl[3])
        c.set(ix, iy, fl[5])

    # Damp moss & tiny yellow alley dandelions along bottom curb (y=25..28)
    for mx in (5, 6, 12, 13, 14, 22, 31, 32, 40, 41, 42):
        c.set(mx, 27, ms[2])
        if mx % 2 == 0:
            c.set(mx, 26, ms[3])
    c.set(13, 25, yl[5])
    c.set(41, 25, yl[4])

    # --- 3. Cozy Curled-Up Snoozing Orange Tabby Cat (茶トラ猫, x=19..36, y=3..12) ---
    # Soft warm shadow cast by sleeping cat on the coping top (x=20..36, y=10..12)
    c.fill_rect(20, 11, 35, 11, cn[2])
    c.hline(21, 34, 10, cn[3])

    # Plump curled ginger body (x=22..34, y=4..10)
    c.fill_ellipse(28.5, 7.5, 6.2, 3.3, ch[2])
    c.fill_ellipse(28.5, 7.3, 5.4, 2.6, or_[3])
    # Warm golden late-afternoon sunlight across arched upper back!
    c.hline(25, 32, 5, or_[4])
    c.hline(26, 31, 5, yl[4])
    c.hline(25, 32, 6, or_[4])
    # Classic dark orange/chestnut tabby stripes on back!
    for sx in (27, 29, 31):
        c.vline(sx, 5, 7, or_[2])
        c.set(sx + 1, 8, br[3])
    # Soft cream belly & tucked haunch highlight
    c.hline(25, 30, 9, cr[6])
    c.hline(26, 29, 8, or_[4])

    # Cute round sleeping tabby head resting on tucked white paws (x=19..25, y=3..10)
    # Pointed triangular cat ears at y=3..4!
    c.set(20, 3, ch[2])
    c.set(20, 4, pk[4])  # left inner ear
    c.set(21, 4, or_[4])
    c.set(24, 3, ch[2])
    c.set(24, 4, or_[4])
    c.set(23, 4, pk[4])  # right inner ear

    # Head oval (x=19..25, y=5..9)
    c.fill_rect(20, 5, 24, 9, or_[3])
    c.vline(19, 6, 8, ch[2])
    c.hline(20, 24, 5, yl[4])  # sunlit forehead
    c.set(22, 5, or_[2])       # tiny tabby forehead 'M' stripe
    # White muzzle, tiny pink nose & peaceful closed sleeping eye line!
    c.fill_rect(20, 8, 23, 9, wh[6])
    c.set(20, 8, pk[4])        # tiny pink nose
    c.hline(21, 22, 7, ch[1])  # peaceful curved closed eye!
    # Tucked white front paw under chin
    c.hline(22, 24, 10, wh[6])
    c.set(21, 10, cr[4])

    # Fluffy striped ginger tail curled snugly around right side with white tip (x=31..36, y=8..11)
    c.fill_rect(32, 8, 35, 10, or_[3])
    c.set(36, 9, ch[2])
    c.set(33, 9, or_[2])  # tail stripe 1
    c.set(35, 8, or_[2])  # tail stripe 2
    c.hline(30, 31, 10, wh[6])  # cute white tail tip tucked forward!

    c.save("jp-j12-cat-sunbathing-wl")


# ==============================================================================
# 8. jp-j12-showa-tricycle-bk (48x32, 3x2, Class B) — 세발자전거와 철제 짐자전거
# ==============================================================================
def gen_showa_tricycle_bk() -> None:
    """
    Classic red metal kid's Showa tricycle parked next to a heavy black vintage
    Japanese delivery utility bicycle with wide rear cargo rack.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    as_ = P["asphalt"]
    wd = P["wood"]
    cd = P["cedar"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadows under utility bicycle & kid's tricycle
    c.shadow_rect(2, 24, 32, 29, pv[0], pv[1])
    c.shadow_rect(30, 24, 46, 30, pv[0], pv[1])

    def draw_spoked_wheel(cx: int, cy: int, r: int, fender: bool = True) -> None:
        # Spokes & silver rim inside dark rubber tire
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - 1) ** 2 <= d2 <= r * r + 1:
                    c.set(x, y, kr[0])
                elif (r - 2) ** 2 <= d2 < (r - 1) ** 2:
                    c.set(x, y, sl[4] if (x + y) % 2 == 0 else sl[3])
                elif d2 > 0 and (x == cx or y == cy):
                    c.set_if_empty(x, y, sl[3])
        c.set(cx, cy, sl[6])  # bright chrome axle hub
        if fender:
            # Curved glossy black steel mudguard over upper half of wheel
            for fx in range(cx - r, cx + r + 1):
                fy = cy - int(round((max(0, (r + 0.3) ** 2 - (fx - cx) ** 2)) ** 0.5))
                if fy <= cy:
                    c.set(fx, fy, kr[1])
                    if fx < cx + 2:
                        c.set(fx, fy - 1, kr[3])

    # --- 1. Left: Heavy Black Vintage Japanese Delivery Utility Bicycle (実用車, x=3..32, y=3..28) ---
    # Front wheel (cx=8, cy=21, r=5) & Rear wheel (cx=24, cy=21, r=5)
    draw_spoked_wheel(8, 21, 5, fender=True)
    draw_spoked_wheel(24, 21, 5, fender=True)

    # Heavy black steel rear box kickstand (両立スタンド) keeping bike upright (x=22..28, y=21..27)
    c.line(24, 21, 22, 27, kr[1])
    c.line(24, 21, 27, 27, kr[0])
    c.hline(22, 27, 27, kr[1])

    # Heavy double-top-tube black enamel diamond frame (x=8..24, y=8..21)
    c.line(9, 10, 8, 21, kr[1])    # front fork
    c.set(9, 14, sl[4])            # fork crown chrome
    c.line(10, 10, 18, 10, kr[2])  # upper top tube (sunlit highlight)
    c.line(10, 12, 18, 12, kr[0])  # second reinforcing utility top tube!
    c.line(10, 11, 16, 20, kr[0])  # down tube
    c.line(18, 9, 16, 20, kr[1])   # seat tube
    c.line(18, 13, 24, 21, kr[1])  # seat stays

    # Nostalgic white-and-red enamel shop name triangle plaque inside frame! (x=12..16, y=11..12)
    c.fill_rect(12, 11, 16, 12, wh[5])
    c.set(13, 11, rd[3])
    c.set(15, 11, kr[0])

    # Enclosed glossy black steel chaincase with gold pinstripe (全ケース, x=15..25, y=19..22)
    c.fill_rect(15, 20, 24, 22, kr[0])
    c.hline(16, 23, 20, kr[2])
    c.hline(16, 21, 21, yl[3])  # vintage gold pinstripe!
    c.set(16, 21, sl[5])        # crank axle center

    # Chrome rod-brake handlebars & retro dynamo headlamp (x=5..11, y=3..11)
    c.vline(9, 5, 9, sl[5])
    c.hline(8, 11, 4, sl[6])
    c.set(11, 5, kr[0])         # black rubber grip (far)
    c.set(8, 6, sl[5])
    c.set(10, 6, kr[0])         # black rubber grip (near)
    # Round chrome headlamp on fork bracket (x=5..7, y=8..10)
    c.fill_rect(6, 8, 7, 10, sl[5])
    c.vline(5, 8, 10, yl[5])    # warm glass headlamp lens

    # Sprung brown leather saddle (革サドル, x=16..20, y=7..9)
    c.hline(16, 20, 8, wd[4])
    c.hline(17, 19, 7, cd[4])
    c.set(19, 9, sl[4])         # saddle coil spring

    # Wide 3/4 Heavy-Duty Rear Steel Cargo Rack (大型荷台, x=21..31, y=11..15)
    # 4px-deep 3/4 tubular steel rack deck + tied kraft parcel / black rubber strap!
    c.stroke_rect(21, 11, 31, 14, kr[1])
    c.fill_rect(22, 12, 30, 13, sl[4])
    c.hline(21, 31, 11, sl[5])
    for rx in (24, 27, 29):
        c.vline(rx, 11, 14, kr[2])
    #Diagonal rack support stays down to rear hub
    c.line(22, 15, 24, 20, kr[1])
    c.line(30, 15, 25, 21, kr[0])
    # Coiled black rubber bungee cord (ゴム紐) & small kraft cardboard delivery parcel on front half of rack
    c.fill_rect(23, 8, 28, 12, cd[4])
    c.hline(23, 28, 8, cd[5])
    c.hline(23, 28, 9, cd[5])
    c.vline(25, 8, 12, kr[0])   # black rubber bungee strap securing parcel!
    c.set(28, 10, cd[2])

    # --- 2. Right Foreground: Classic Red Metal Kid's Showa Tricycle (赤い三輪車, x=31..45, y=12..29) ---
    # Far rear wheel (cx=42, cy=22, r=2.6 — higher & slightly darker for 3/4 depth!)
    c.fill_ellipse(42, 22, 2.7, 2.7, kr[0])
    c.fill_ellipse(42, 22, 1.5, 1.5, cw_disc := P["coolwhite"][3])
    c.set(42, 22, rd[3])

    # Front wheel with tiny pedals (cx=34, cy=24, r=3.5)
    c.fill_ellipse(34, 24, 3.6, 3.6, kr[0])
    c.fill_ellipse(34, 24, 2.2, 2.2, wh[5])
    c.set(34, 24, rd[3])
    c.set(32, 25, kr[2])  # left pedal
    c.set(36, 23, sl[5])  # right pedal crank

    # Red Rear Step-Plate between twin rear wheels (3/4 top surface x=39..44, y=22..24)
    c.fill_rect(39, 22, 44, 24, rd[2])
    c.hline(39, 43, 22, rd[4])
    c.hline(40, 43, 23, wh[5])

    # Bright Cherry-Red Curved Tubular Steel Frame (x=34..41, y=15..24)
    c.line(35, 15, 34, 23, rd[3])  # steering fork
    c.set(35, 17, wh[6])           # tiny white head-badge stripe
    c.line(35, 18, 39, 21, rd[4])  # curved swan backbone tube
    c.line(35, 19, 40, 23, rd[2])  # underside shadow of tube
    c.vline(39, 19, 22, rd[3])     # seat post

    # Near rear wheel (cx=41, cy=25, r=2.9 — lower & brighter in foreground!)
    c.fill_ellipse(41, 25, 3.0, 3.0, kr[0])
    c.fill_ellipse(41, 25, 1.8, 1.8, wh[6])
    c.set(41, 25, rd[4])

    # Cute Cream-White Molded Kid's Saddle (x=38..41, y=17..19)
    c.fill_rect(38, 17, 41, 18, cr[6])
    c.hline(38, 41, 19, cr[3])

    # Chrome T-Handlebars, White Grips, Silver Bell & Red/Yellow Streamer Tassels (x=32..38, y=12..16)
    c.vline(35, 13, 15, sl[5])
    c.hline(33, 37, 13, sl[6])
    c.set(32, 13, wh[6])  # left grip
    c.set(37, 14, wh[5])  # right grip
    c.set(36, 12, yl[5])  # cute little brass/yellow tricycle bell!
    # Colorful Showa plastic handlebar tassels fluttering down
    c.set(32, 14, rd[4])
    c.set(32, 15, yl[4])
    c.set(38, 15, rd[4])
    c.set(38, 16, bl[4])

    c.save("jp-j12-showa-tricycle-bk")


# ==============================================================================
# 9. jp-j12-laundry-bamboo-pl (64x48, 4x3, Class A) — 마당 빨래대 장대와 널린 흰 티·이불
# ==============================================================================
def gen_laundry_bamboo_pl() -> None:
    """
    Green bamboo laundry pole resting on twin concrete stands drying fluttering
    white shirts, striped towel and a plump aired-out cotton futon.
    """
    c = Canvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    fl = P["foliage"]
    ln = P["lawn"]
    st = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    ak = P["aka"]
    yl = P["yellow"]
    pk = P["pink"]
    tl = P["teal"]

    # Ground contact shadows under concrete stands, basket, and beneath hanging futon
    c.shadow_rect(2, 38, 14, 45, pv[0], pv[1])
    c.shadow_rect(14, 39, 26, 45, pv[0], pv[1])
    c.shadow_rect(34, 41, 51, 45, pv[1], pv[2])
    c.shadow_rect(50, 38, 62, 45, pv[0], pv[1])

    def draw_concrete_stand_base(x1: int, x2: int) -> None:
        """Heavy 3/4 Showa concrete laundry stand weight block (物干し台コンクリートベース)."""
        _draw_top_plane(c, x1, 34, x2, 39, cn[0], cn[3], cn[4], cn[5], cn[6], cn[1])
        c.fill_rect(x1, 40, x2, 44, cn[0])
        c.fill_rect(x1 + 1, 40, x2 - 1, 43, cn[3])
        c.vline(x1 + 1, 40, 43, cn[4])
        c.vline(x2 - 1, 40, 43, cn[2])

    # --- 1. Left & Right Concrete Bases & Rear Upright Hooks ---
    draw_concrete_stand_base(3, 12)
    draw_concrete_stand_base(51, 60)

    # Twin upright steel/painted-teal poles per concrete stand (rear hook y=4..35, front hook y=7..36)
    for sx in (6, 54):
        # Rear hook branch (supports rear bamboo pole at y=6..7)
        c.vline(sx, 5, 35, ib[3])
        c.vline(sx + 1, 5, 35, sl[4])
        c.hline(sx - 1, sx + 1, 4, sl[4])
        c.set(sx - 1, 5, sl[3])
        # Front angled Y-cradle arm (supports front bamboo pole at y=10..11)
        c.line(sx + 1, 16, sx + 3, 11, sl[5])
        c.line(sx + 2, 16, sx + 4, 11, ib[2])
        c.set(sx + 4, 10, sl[5])

    # --- 2. Rear Green Segmented Bamboo Pole (青竹の物干し竿, x=2..61, y=6..7) ---
    for x in range(2, 62):
        is_node = (x % 9 == 4)
        c.set(x, 6, st[4] if is_node else ln[4])
        c.set(x, 7, st[2] if is_node else fl[2])
    c.set(2, 6, st[3])
    c.set(61, 6, st[3])

    # --- 3. Plump Sun-Aired Showa Cotton Futon Draped Over Rear/Front Pole Right (x=34..52, y=6..37) ---
    # Back half of folded futon peeking slightly below/behind at bottom & left (3/4 thickness!)
    c.fill_rect(35, 34, 51, 37, ak[1])
    c.hline(36, 50, 36, rd[1])

    # 6px-deep Plump Rounded 3/4 Folded Top Crest of Padded Cotton Futon (x=34..52, y=6..12)
    c.fill_rect(34, 7, 52, 12, ak[0])
    c.hline(35, 51, 6, ak[0])
    # Rich crimson/terracotta brocade outer border on top crest + white cotton center stripe
    c.fill_rect(35, 7, 51, 11, rd[3])
    c.hline(35, 50, 7, rd[4])
    c.hline(36, 49, 8, rd[5])
    # Creamy white cotton center panel visible wrapping over the 3/4 top fold! (x=39..47, y=7..11)
    c.fill_rect(39, 7, 47, 11, wh[5])
    c.hline(39, 47, 7, wh[6])
    c.hline(39, 47, 8, wh[6])
    c.hline(35, 51, 11, rd[4])  # plump front roll highlight
    c.hline(35, 51, 12, ak[2])

    # Front Draped Quilt Face (x=34..52, y=13..35)
    c.fill_rect(34, 13, 52, 35, ak[0])
    # Classic Japanese Showa crimson-and-gold floral brocade frame (x=35..51, y=13..34)
    c.fill_rect(35, 13, 51, 34, rd[3])
    c.vline(35, 13, 34, rd[4])  # sunlit left quilt edge
    c.vline(51, 13, 34, ak[2])  # right quilt edge shade
    c.hline(35, 51, 34, ak[2])
    # Gold & pink Showa floral brocade dots along red border
    for fy in range(14, 34, 4):
        c.set(36, fy, yl[4])
        c.set(37, fy + 1, pk[4])
        c.set(50, fy, yl[4])
        c.set(49, fy + 1, pk[4])
    for fx in range(38, 49, 4):
        c.set(fx, 14, yl[5])
        c.set(fx, 33, yl[4])

    # Plump quilted white cotton center window (白い中窓, x=39..47, y=16..31)
    c.stroke_rect(38, 15, 48, 32, ak[2])
    c.fill_rect(39, 16, 47, 31, wh[5])
    c.vline(39, 16, 30, wh[6])
    c.hline(39, 46, 16, wh[6])
    c.vline(47, 17, 31, cw[3])
    c.hline(40, 47, 31, cw[3])
    # Soft cotton quilting tufts inside white center
    for tx, ty in ((41, 19), (45, 19), (43, 23), (41, 27), (45, 27)):
        c.set(tx, ty, cw[2])
        c.set(tx - 1, ty - 1, wh[6])

    # Two Big White/Blue Plastic Futon Clamps (布団ばさみ) gripping top fold!
    for cx in (37, 49):
        c.fill_rect(cx, 6, cx + 1, 12, bl[4])
        c.vline(cx, 6, 11, wh[6])

    # --- 4. Front Green Segmented Bamboo Pole (x=2..34 and x=52..61, y=10..11) ---
    for x in range(2, 62):
        if 34 <= x <= 52:
            continue  # tucked inside/under the thick folded futon!
        is_node = (x % 8 == 3)
        c.set(x, 10, st[5] if is_node else fl[5])
        c.set(x, 11, st[3] if is_node else fl[3])
    c.set(2, 10, st[4])
    c.set(61, 10, st[4])

    # --- 5. Fluttering White Cotton Shirts & Striped Bath Towel on Front Pole (x=10..33) ---
    # Shirt 1 (Left white short-sleeve crew T-shirt on blue hanger, gently fluttering right: x=10..18, y=10..27)
    c.set(14, 10, sl[5])  # wire hook over front bamboo pole
    c.line(14, 11, 11, 13, bl[4])
    c.line(14, 11, 17, 13, bl[4])
    # T-shirt shoulders, short sleeves & breezy body
    c.fill_rect(10, 14, 18, 17, cw[2])
    c.fill_rect(11, 14, 17, 17, wh[6])
    c.fill_rect(13, 13, 15, 14, cw[3])  # crew collar dip
    c.fill_rect(11, 18, 17, 26, cw[1])
    c.fill_rect(12, 17, 16, 25, wh[5])
    # Sunlit left fold & breezy hem shifted 1px right at bottom
    c.vline(12, 15, 25, wh[6])
    c.vline(14, 19, 25, cw[3])
    c.fill_rect(13, 25, 17, 26, wh[6])
    c.hline(12, 17, 27, cw[2])

    # Shirt 2 (White long/button school shirt on red hanger: x=19..26, y=10..28)
    c.set(22, 10, sl[5])
    c.line(22, 11, 20, 13, rd[3])
    c.line(22, 11, 24, 13, rd[3])
    c.fill_rect(19, 14, 26, 18, cw[2])
    c.fill_rect(20, 14, 25, 27, wh[5])
    c.vline(20, 14, 26, wh[6])
    c.vline(22, 14, 26, cw[3])  # button placket line
    c.vline(25, 15, 27, cw[2])
    c.hline(21, 26, 27, wh[6])

    # Cheerful Blue-and-White Striped Towel pinned with red/yellow clothespins (x=27..33, y=9..26)
    c.set(28, 9, rd[4])   # red clothespin
    c.set(28, 10, rd[3])
    c.set(32, 9, yl[5])   # yellow clothespin
    c.set(32, 10, yl[4])
    for ty in range(11, 26):
        stripe = ((ty - 11) // 2) % 3
        if stripe == 0:
            row_lt, row_dk = wh[6], cw[3]
        elif stripe == 1:
            row_lt, row_dk = bl[4], bl[3]
        else:
            row_lt, row_dk = wh[5], cw[2]
        if ty == 24:
            row_lt, row_dk = yl[5], yl[4]  # cheerful yellow border stripe near bottom!
        for tx in range(27, 34):
            if tx == 27 or tx == 33:
                c.set(tx, ty, cw[1] if stripe != 1 else nv[2])
            else:
                c.set(tx, ty, row_lt if tx < 31 else row_dk)
    # Fringed towel bottom hem at y=26
    for tx in range(28, 33, 2):
        c.set(tx, 26, wh[6])

    # --- 6. Yard Props Below: Sky-Blue Plastic Clothespin Basket & Rattan Futon-Beater ---
    # Sky-blue plastic laundry basket on ground beneath shirts (x=15..24, y=35..43)
    for py in range(37, 44):
        taper = 1 if py >= 42 else 0
        for px in range(15 + taper, 25 - taper):
            if px in (15 + taper, 24 - taper) or py == 43:
                c.set(px, py, nv[1])
            elif (px + py) % 2 == 0 and 38 <= py <= 41:
                c.set(px, py, bl[2])  # woven plastic mesh holes
            else:
                c.set(px, py, bl[4] if px < 20 else bl[3])
    # 4px 3/4 elliptical basket rim + colorful clothespins/towel inside
    c.fill_ellipse(19.5, 36.5, 4.8, 1.8, nv[1])
    c.fill_ellipse(19.5, 36.5, 4.0, 1.2, bl[5])
    c.fill_rect(17, 36, 21, 37, wh[6])
    c.set(18, 36, rd[4])
    c.set(21, 36, yl[5])

    # Woven rattan Futon-Tataki (布団たたき) leaning against right concrete stand (x=49..53, y=27..43)
    c.line(52, 32, 49, 43, st[4])
    c.line(53, 32, 50, 43, st[2])
    # Heart/clover-loop woven rattan beater head at top (x=50..54, y=27..32)
    c.stroke_ellipse_ring(52, 29.5, 2.3, 2.5, 1.1, st[4])
    c.set(51, 28, st[5])

    c.save("jp-j12-laundry-bamboo-pl")


# ==============================================================================
# 10. jp-j12-hopscotch-chalk-d (48x32, 3x2, Class C) — 골목 아스팔트 분필 땅따먹기 낙서
# ==============================================================================
def gen_hopscotch_chalk_d() -> None:
    """
    Walkable ground decal of nostalgic white-and-pastel sidewalk chalk hopscotch
    rings ('ken-ken-pa') and cute doodle drawings on asphalt.
    """
    c = Canvas(48, 32)
    tm = P["tarmac"]
    ln_r = P["lane"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    tl = P["teal"]

    # --- 1. Low-Contrast Walkable Showa Alley Asphalt Patch (x=2..45, y=2..29) ---
    # Soft organic rounded asphalt patch (uses tarmac[0..5] only -> low ΔL, zero harsh outline!)
    for y in range(2, 30):
        for x in range(2, 46):
            # Organic corner bevels so decal blends naturally onto alley roads
            dx_edge = min(x - 2, 45 - x)
            dy_edge = min(y - 2, 29 - y)
            if dx_edge + dy_edge < 3:
                continue
            if dx_edge == 0 or dy_edge == 0 or (dx_edge + dy_edge == 3):
                c.set(x, y, tm[1])
                continue

            # Subtle 2~3px clustered asphalt aggregate texture (no 1px noisy salt-and-pepper)
            cx_blk = x // 2
            cy_blk = y // 2
            hval = (cx_blk * 7 + cy_blk * 13 + (cx_blk ^ cy_blk) * 5) % 11
            if hval in (0, 1):
                col = tm[3]
            elif hval in (2, 3, 4):
                col = tm[1]
            else:
                col = tm[2]
            c.set(x, y, col)

    # Fine weathered alley asphalt hairline crack running subtly near top-right/bottom-left
    for cx, cy in ((14, 4), (15, 5), (15, 6), (16, 7), (31, 25), (32, 26), (34, 27)):
        c.set(cx, cy, tm[0])
        c.set(cx + 1, cy, tm[3])

    # Helper for powdery 3/4 foreshortened sidewalk chalk ring on asphalt
    def draw_chalk_ring(cx: float, cy: float, rx: float, ry: float, main_c: RGBA, dust_c: RGBA) -> None:
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 0.5
                if 0.76 <= d <= 1.12:
                    # Slight chalky stipple variation so it feels hand-drawn with dusty chalk
                    is_bright = ((x * 3 + y * 5) % 4 != 0) and (0.82 <= d <= 1.04)
                    c.set(x, y, main_c if is_bright else dust_c)

    # --- 2. Nostalgic "ケン・ケン・パ" (Ken-Ken-Pa) Chalk Hopscotch Ring Course ---
    # Start chalk line & tiny arrow on left (x=4..6, y=14..18)
    c.vline(4, 13, 18, yl[4])
    c.set(4, 15, yl[5])
    c.hline(5, 6, 15, yl[4])

    # Ring 1 ("ケン" Single Ring — Crisp White Chalk, cx=11, cy=15.5)
    draw_chalk_ring(11.0, 15.5, 3.8, 3.0, wh[5], cw[2])
    c.set(11, 15, wh[4])  # tiny chalk number '1' dot inside

    # Pair 2 ("パ" Twin Rings — Pastel Pink Top & Sky-Blue Bottom, cx=19)
    draw_chalk_ring(19.0, 10.5, 3.6, 2.8, pk[5], pk[3])
    draw_chalk_ring(19.0, 19.5, 3.6, 2.8, gl[6], gl[4])

    # Ring 3 ("ケン" Single Ring — Warm Lemon-Cream Chalk, cx=27, cy=15.0)
    draw_chalk_ring(27.0, 15.0, 3.8, 3.0, yl[5], cr[3])

    # Pair 4 ("パ" Twin Rings — White Top & Mint-Teal Bottom, cx=35)
    draw_chalk_ring(35.0, 10.5, 3.6, 2.8, wh[5], cw[3])
    draw_chalk_ring(35.0, 19.5, 3.6, 2.8, tl[5], tl[3])

    # Goal Semi-Circle / Star Zone on Right (x=40..43, y=13..17)
    c.vline(40, 12, 18, pk[4])
    c.set(41, 12, pk[5])
    c.set(42, 13, pk[4])
    c.vline(43, 14, 16, pk[5])
    c.set(42, 17, pk[4])
    c.set(41, 18, pk[5])
    c.set(41, 15, yl[5])  # tiny yellow star dot inside goal!

    # --- 3. Cute Showa Kid's Chalk Doodles & Chalk Stubs Around Corners ---
    # Top-left corner (x=6..11, y=4..8): Smiling chalk sun doodle!
    c.stroke_rect(7, 5, 9, 7, yl[5])
    c.set(8, 6, or_[4])
    for rx, ry in ((8, 3), (8, 9), (5, 6), (11, 6), (6, 4), (10, 4)):
        c.set(rx, ry, yl[4])

    # Bottom-left corner (x=6..12, y=22..26): Cute chalk kitty face / flower doodle!
    c.hline(8, 10, 23, wh[5])
    c.hline(8, 10, 25, cw[3])
    c.set(7, 24, wh[5])
    c.set(11, 24, cw[3])
    c.set(8, 22, wh[5])   # left kitty ear
    c.set(10, 22, wh[5])  # right kitty ear
    c.set(9, 24, pk[4])   # pink chalk nose!

    # Top-center (x=25..29, y=4..7): Tiny blue chalk spiral / star
    c.set(27, 5, gl[6])
    c.set(26, 6, gl[5])
    c.set(28, 6, gl[5])
    c.set(27, 7, gl[4])
    c.set(27, 4, gl[5])

    # Bottom-center (x=25..29, y=23..26): Cute pastel tulip flower doodle
    c.hline(26, 28, 24, pk[5])
    c.set(26, 23, pk[4])
    c.set(28, 23, pk[4])
    c.vline(27, 25, 26, tl[4])
    c.set(26, 26, tl[4])

    # Bottom-right (x=39..43, y=24..27): Two tiny leftover stubs of white & pink sidewalk chalk!
    c.hline(39, 41, 25, wh[6])
    c.set(41, 25, cw[3])
    c.set(40, 26, tm[0])  # tiny contact shadow under chalk stub
    c.hline(41, 42, 27, pk[5])
    c.set(42, 27, pk[3])

    c.save("jp-j12-hopscotch-chalk-d")


ITEMS = [
    ("jp-j12-enamel-sign-wall", 3, 2, "A"),
    ("jp-j12-alley-potted-row", 4, 2, "B"),
    ("jp-j12-milk-delivery-bx", 2, 2, "B"),
    ("jp-j12-wood-utility-pole", 2, 4, "A"),
    ("jp-j12-alley-water-pump", 2, 3, "A"),
    ("jp-j12-fire-bell-tower", 3, 4, "A"),
    ("jp-j12-cat-sunbathing-wl", 3, 2, "B"),
    ("jp-j12-showa-tricycle-bk", 3, 2, "B"),
    ("jp-j12-laundry-bamboo-pl", 4, 3, "A"),
    ("jp-j12-hopscotch-chalk-d", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J12 Showa Shotengai, Dagashiya & Kissaten - Batch j12_b08 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (266 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_enamel_sign_wall()
    gen_alley_potted_row()
    gen_milk_delivery_bx()
    gen_wood_utility_pole()
    gen_alley_water_pump()
    gen_fire_bell_tower()
    gen_cat_sunbathing_wl()
    gen_showa_tricycle_bk()
    gen_laundry_bamboo_pl()
    gen_hopscotch_chalk_d()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
