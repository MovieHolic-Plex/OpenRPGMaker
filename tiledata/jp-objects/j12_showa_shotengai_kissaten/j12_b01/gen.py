#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Japanese Showa Shotengai, Dagashiya, Kissaten & Nostalgic Neighborhood — Batch j12_b01
(쇼와 아케이드 상점가 입구·아치·거리 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned Shotengai arch walkthrough, garapon raffle table, shoe display, etc.)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides;
    flat walkable Class C herringbone brick arcade pavement decal)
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
# 1. jp-j12-shotengai-arch-lg (64x48, 4x3, Class A) — 쇼와 상점가 레트로 네온 아치
# ==============================================================================
def gen_shotengai_arch_lg() -> None:
    """
    Nostalgic Showa Japanese shopping-street (Shotengai) retro metal entrance arch
    with warm glowing globe bulbs and vintage curved welcome signboard.
    Open walkthrough center, NO people!
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    md = P["midori"]
    tl = P["teal"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    nv = P["navy"]

    # Split contact shadows strictly under left & right pillars ONLY (center x=16..47 is 100% open walkthrough!)
    c.shadow_rect(2, 41, 15, 46, pv[0], pv[1])
    c.shadow_rect(48, 41, 61, 46, pv[0], pv[1])

    # --- 1. Left & Right Retro Painted-Steel Arch Pillars & Concrete Plinths ---
    # Left pillar: x=4..13, Right pillar: x=50..59 (y=18..44)
    for px1, px2, side in ((4, 13, "L"), (50, 59, "R")):
        # Fluted retro Showa verdigris-teal steel column shaft (y=18..39)
        c.fill_rect(px1, 18, px2, 39, md[0])
        c.vline(px1 + 1, 18, 39, tl[4] if side == "L" else md[3])
        c.vline(px1 + 2, 18, 39, md[4])
        c.fill_rect(px1 + 3, 18, px2 - 2, 39, md[2])
        c.vline(px2 - 1, 18, 39, md[1])

        # Horizontal retro chrome/cream decorative collars on shaft
        for cy in (20, 36):
            c.hline(px1, px2, cy, kr[0])
            c.hline(px1 + 1, px2 - 1, cy, cr[5])

        # Vertical Backlit Shop-Directory / Sponsor Lightbox mounted on pillar front (y=22..34)
        c.fill_rect(px1 + 2, 22, px2 - 2, 34, mp[0])
        c.fill_rect(px1 + 3, 23, px2 - 3, 33, cr[6])
        # Mini retro colored shop plaques stacked inside pillar directory ("喫茶", "菓子", "精肉")
        c.hline(px1 + 3, px2 - 3, 24, rd[4])
        c.hline(px1 + 3, px2 - 3, 26, tl[3])
        c.hline(px1 + 3, px2 - 3, 28, or_[4])
        c.hline(px1 + 3, px2 - 3, 30, nv[2])
        c.hline(px1 + 3, px2 - 3, 32, rd[3])

        # Heavy 3/4 Molded Concrete Plinth Base (x=px1-1..px2+1, y=38..44)
        bx1, bx2 = px1 - 1, px2 + 1
        c.fill_rect(bx1, 38, bx2, 44, kr[0])
        c.hline(bx1 + 1, bx2 - 1, 39, cn[5])
        c.hline(bx1 + 1, bx2 - 1, 40, cn[6])  # 3/4 plinth top front highlight
        c.fill_rect(bx1 + 1, 41, bx2 - 1, 42, cn[3])
        c.hline(bx1 + 1, bx2 - 1, 43, pv[2])
        # Crimson & yellow retro bumper stripe on plinth
        c.hline(bx1 + 2, bx2 - 2, 42, rd[3])

    # Curved Art-Deco / Showa Steel Spandrel Gusset Brackets framing the walkthrough arch (y=19..24)
    # Left gusset (x=14..18, y=19..24)
    for dy, span in enumerate((5, 4, 3, 2, 1)):
        gy = 19 + dy
        c.hline(14, 13 + span, gy, md[2])
        c.set(13 + span, gy, md[0])
        if dy == 0:
            c.hline(14, 17, gy, cr[4])
    # Right gusset (x=45..49, y=19..24)
    for dy, span in enumerate((5, 4, 3, 2, 1)):
        gy = 19 + dy
        c.hline(50 - span, 49, gy, md[2])
        c.set(50 - span, gy, md[0])
        if dy == 0:
            c.hline(46, 49, gy, cr[4])

    # --- 2. Class A 3/4 Overhead Steel Box-Girder & Stepped Curved Arch Crown ---
    # Left & right wing top planes (x=2..15 and x=48..61, y=5..10 — 5px 3/4 top deck!)
    _draw_top_plane(c, 2, 5, 16, 10, md[0], md[2], md[3], md[4], md[5], mp[0])
    _draw_top_plane(c, 47, 5, 61, 10, md[0], md[2], md[3], md[4], md[5], mp[0])

    # Central marquee 3/4 roof deck (x=14..49, y=2..8 — full 5px deep 3/4 arch crown top surface!)
    _draw_top_plane(c, 14, 2, 49, 8, mp[0], rd[2], rd[3], rd[4], or_[4], mp[0])
    # Raised central vintage curved crest cap (x=21..42, y=1..3) with transverse rib lines on the 3/4 deck
    c.fill_rect(21, 1, 42, 3, mp[0])
    c.hline(22, 41, 1, mp[0])
    c.hline(22, 41, 2, or_[5])
    c.hline(22, 41, 3, rd[4])
    for rx in (19, 26, 32, 37, 44):
        c.vline(rx, 3, 5, rd[2])

    # --- 3. Vintage Crimson-and-Gold Marquee Signboard & Glowing Globe Bulbs (x=2..61, y=8..20) ---
    # Main horizontal wing marquee boxes (x=2..61, y=10..18)
    c.fill_rect(2, 10, 61, 18, mp[0])
    c.fill_rect(3, 11, 60, 17, rd[2])
    c.stroke_rect(3, 11, 60, 17, rd[3])

    # Central Raised Curved Welcome Nameplate ("すずらん商店街", x=14..49, y=8..19)
    c.fill_rect(14, 8, 49, 19, mp[0])
    # Outer crimson neon bezel + warm golden chase-bulb track
    c.fill_rect(15, 8, 48, 18, rd[3])
    c.stroke_rect(16, 9, 47, 17, or_[4])

    # Illuminated Cream Acrylic Curved Welcome Signboard Interior (x=17..46, y=10..16)
    c.fill_rect(17, 10, 46, 16, cr[6])
    c.hline(18, 45, 10, wh[6])
    c.hline(18, 45, 16, cr[4])
    # Festive red/teal retro twin pin-stripes inside sign corners
    c.hline(18, 21, 10, tl[3])
    c.hline(42, 45, 10, tl[3])

    # Bold Crisp Showa Pixel Calligraphy across Center Signboard (y=11..15):
    # 5 crisp balanced kanji/kana character glyphs in crimson & deep navy ("す ず ら ん 街")
    glyph_xs = [19, 25, 31, 37, 42]
    for idx, gx in enumerate(glyph_xs):
        ink = rd[3] if idx < 4 else nv[1]
        if idx == 0:  # す
            c.hline(gx, gx + 3, 11, ink)
            c.vline(gx + 2, 11, 14, ink)
            c.set(gx + 1, 13, ink)
            c.set(gx + 2, 15, ink)
        elif idx == 1:  # ず
            c.hline(gx, gx + 2, 11, ink)
            c.vline(gx + 1, 11, 15, ink)
            c.set(gx, 13, ink)
            c.set(gx + 3, 11, rd[4])
        elif idx == 2:  # ら
            c.hline(gx + 1, gx + 2, 11, ink)
            c.vline(gx, 12, 13, ink)
            c.hline(gx + 1, gx + 3, 13, ink)
            c.hline(gx + 1, gx + 2, 15, ink)
        elif idx == 3:  # ん
            c.line(gx + 2, 11, gx, 15, ink)
            c.set(gx + 1, 13, ink)
            c.hline(gx + 2, gx + 3, 15, ink)
        else:  # 街
            c.vline(gx, 11, 15, ink)
            c.hline(gx + 1, gx + 3, 11, ink)
            c.vline(gx + 2, 11, 15, ink)
            c.hline(gx + 1, gx + 3, 13, ink)
            c.hline(gx + 1, gx + 3, 15, ink)

    # Left & Right Wing Circular "歓迎 (Welcome)" Glowing Medallions (cx=8.5 & cx=54.5, cy=14.0)
    for mcx in (8.5, 54.5):
        c.fill_ellipse(mcx, 14.0, 4.2, 3.6, mp[0])
        c.fill_ellipse(mcx, 14.0, 3.3, 2.8, yl[5])
        c.fill_ellipse(mcx, 14.0, 2.3, 2.0, wh[6])
        ix = int(mcx)
        c.hline(ix - 1, ix + 1, 14, rd[3])
        c.vline(ix, 13, 15, rd[3])

    # --- 4. Warm Glowing Showa Globe Bulbs Studding Arch Perimeter & Under-Soffit! ---
    # Top marquee rim globe bulbs (spaced every 4px across central crest & wings)
    for bx in range(16, 48, 4):
        c.set(bx, 8, yl[5])
        c.set(bx + 1, 8, or_[4])
    for bx in (4, 8, 12, 51, 55, 59):
        c.set(bx, 11, yl[5])
        c.set(bx, 17, yl[5])

    # Hanging Warm Suzuran (Lily-of-the-Valley) Globe Lamps along Under-Arch Walkthrough Soffit!
    c.hline(15, 48, 19, kr[1])
    for lx in (19, 27, 36, 44):
        c.set(lx, 19, sl[4])          # lamp socket stem
        c.fill_rect(lx - 1, 20, lx + 1, 21, yl[5])
        c.set(lx, 20, wh[6])          # bright glowing filament core
        c.set(lx, 22, or_[4])         # warm amber lower globe tip

    c.save("jp-j12-shotengai-arch-lg")


# ==============================================================================
# 2. jp-j12-rolling-shutter-cl (64x48, 4x3, Class A) — 상점가 반쯤 닫힌 철제 셔터
# ==============================================================================
def gen_rolling_shutter_cl() -> None:
    """
    Weathered corrugated grey steel Shotengai shopfront rolling shutter half-closed
    with peeling retro neighborhood stickers and handle lock.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    ib = P["ibushi"]
    kw = P["kawara"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["stone"]
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Concrete Shopfront Threshold Step & Left/Right Tiled Pilaster Jambs (x=3..60, y=12..44) ---
    c.fill_rect(3, 12, 60, 44, kr[0])
    # Front concrete shopfront threshold step (y=41..44) with floor lock-bolt slots
    c.hline(4, 59, 41, cn[5])
    c.fill_rect(4, 42, 59, 43, cn[3])
    c.hline(4, 59, 43, pv[2])
    c.set(29, 42, kr[0])  # floor latch hole left
    c.set(34, 42, kr[0])  # floor latch hole right

    # Left & Right Retro Showa Tile/Steel Shopfront Jamb Columns (x=4..7 and x=56..59, y=13..41)
    for jx1, jx2 in ((4, 7), (56, 59)):
        for y in range(13, 41):
            tcol = kw[4] if (y % 4 != 0) else kw[2]
            c.fill_rect(jx1, y, jx2 - 1, y, tcol)
            c.set(jx1, y, kw[5] if (y % 4 != 0) else kw[3])
            c.set(jx2, y, sl[2])
    # Galvanized shutter guide channel rails at x=7 and x=56
    c.vline(7, 13, 41, sl[4])
    c.vline(56, 13, 41, sl[2])

    # Manual Key-Switch / Chain Control Box mounted on Right Pilaster (x=57..59, y=24..29)
    c.fill_rect(57, 24, 59, 29, sl[1])
    c.fill_rect(57, 25, 58, 28, sl[5])
    c.set(58, 26, rd[4])
    c.set(58, 27, kr[0])

    # --- 2. Class A Protruding Overhead Steel Rolling-Shutter Hood Box (x=2..61, y=3..13) ---
    # 7px deep 3/4 weathered galvanized-steel top plane (y=3..9) + bevel (y=10) + eave shadow (y=11)
    _draw_top_plane(c, 2, 3, 61, 11, kr[0], sl[2], sl[3], sl[4], sl[5], kr[0], grain=True)
    # Subtle weathered rain-rust patches & seam ribs on top of the steel shutter hood (y=4..8)
    for rx in (18, 32, 46):
        c.vline(rx, 4, 9, sl[2])
        c.vline(rx + 1, 4, 9, sl[5])
    c.fill_rect(10, 5, 13, 6, ch[4])
    c.set(11, 6, ch[3])
    c.fill_rect(49, 6, 52, 7, ch[4])

    # Front fascia of shutter hood drum housing (x=3..60, y=10..12)
    c.hline(3, 60, 10, sl[5])
    c.hline(3, 60, 11, sl[3])
    c.hline(3, 60, 12, kr[0])
    # Faded retro shop-name stencil plate centered on hood fascia (x=22..41, y=9..11)
    c.fill_rect(22, 9, 41, 11, cr[4])
    for sx in range(24, 40, 3):
        c.hline(sx, sx + 1, 10, kw[1])
    # End-plate rivets
    for rvx in (4, 59):
        c.set(rvx, 10, sl[6])
        c.set(rvx, 11, sl[1])

    # --- 3. Lower Half-Open Recessed Shopfront Interior Gap (x=8..55, y=33..40) ---
    # Shows unmistakable 3/4 recessed doorway depth under the half-lowered shutter!
    # Deep shadow cast downward by the half-closed shutter curtain (y=33..35)
    c.fill_rect(8, 33, 55, 35, kr[0])
    c.hline(8, 55, 35, kw[1])
    # Recessed Showa shop vestibule terracotta/checker tile floor (y=36..40)
    for y in range(36, 41):
        for x in range(8, 56):
            checker = ((x // 4) + ((y - 36) // 2)) % 2
            fcol = cr[3] if checker == 0 else ch[4]
            if y == 36:
                fcol = st[2] if checker == 0 else ch[2]
            c.set(x, y, fcol)

    # Bottom glimpse of wooden-framed sliding glass shop doors set back at y=34..37 (NO people!)
    c.hline(10, 53, 36, wd[3])
    c.hline(10, 53, 37, cd[4])
    for wx1, wx2 in ((11, 24), (26, 37), (39, 52)):
        c.hline(wx1, wx2, 34, gl[1])
        c.hline(wx1, wx2, 35, gl[3])
        c.set(wx1 + 3, 35, gl[5])  # glint on lower glass pane
    # Tiny forgotten retro blue plastic milk/bottle crate corner sitting on vestibule tile (x=47..53, y=37..40)
    c.fill_rect(47, 37, 53, 40, bl[1])
    c.hline(48, 52, 37, bl[4])
    c.fill_rect(48, 38, 52, 39, bl[3])
    # Small green rubber welcome mat centered in recessed doorway (x=25..38, y=38..40)
    c.fill_rect(25, 38, 38, 40, gn[1])
    c.hline(26, 37, 39, gn[3])

    # --- 4. Half-Closed Weathered Corrugated Grey Steel Shutter Curtain (x=8..55, y=13..32) ---
    for y in range(13, 30):
        # 2px corrugated steel slat profile: odd y = sunlit convex rib, even y = shadowed concave groove
        is_ridge = (y % 2 == 1)
        for x in range(8, 56):
            # Subtle vertical weathering & grime bands near edges and center
            if x in (8, 9, 54, 55):
                col = sl[3] if is_ridge else sl[1]
            elif ((x * 7 + y * 3) % 29 == 0):
                col = ch[4] if is_ridge else ch[3]  # tiny weathered rust fleck
            elif ((x + y) % 13 == 0):
                col = ib[5] if is_ridge else sl[2]
            else:
                col = sl[4] if is_ridge else sl[2]
                if is_ridge and 12 <= x <= 44 and y <= 23:
                    col = ib[5]  # soft top-left daylight sheen on upper slats
            c.set(x, y, col)

    # Peeling Retro Neighborhood Stickers, Handbills & Locksmith Decals on Shutter!
    # Sticker 1 (Left, x=12..20, y=17..22): Faded Yellow & Red Showa Festival / Sale Poster with peeled white corner
    c.fill_rect(12, 17, 20, 22, yl[4])
    c.hline(12, 19, 17, rd[4])
    c.hline(13, 18, 19, rd[3])
    c.hline(13, 17, 21, kr[1])
    # Peeled top-right corner curling forward (x=19..20, y=17..18)
    c.set(20, 17, sl[2])
    c.set(19, 18, wh[6])
    c.set(20, 18, cr[4])

    # Sticker 2 (Center, x=26..30, y=21..24): Tiny Red-and-White Emergency / Locksmith Phone Sticker
    c.fill_rect(26, 21, 30, 24, wh[5])
    c.hline(26, 30, 21, rd[4])
    c.hline(27, 29, 23, bl[3])

    # Sticker 3 (Right, x=39..46, y=16..22): Faded Sky-Blue Chonaikai Notice Bill half-torn at bottom
    c.fill_rect(39, 16, 46, 21, bl[5])
    c.hline(40, 45, 17, nv[2])
    c.hline(40, 44, 19, nv[3])
    c.hline(42, 46, 21, sl[2])  # torn diagonal bottom-right edge
    c.set(41, 21, wh[6])

    # Heavy Galvanized Bottom Shutter Sill Bar, Pull Grips & Center Handle Lock (x=8..55, y=29..32)
    c.hline(8, 55, 29, sl[5])
    c.fill_rect(8, 30, 55, 31, sl[3])
    c.hline(8, 55, 32, kr[0])

    # Twin recessed hand-pull cups (x=15..18 and x=45..48 at y=30..31)
    for gx1, gx2 in ((15, 18), (45, 48)):
        c.fill_rect(gx1, 30, gx2, 31, kr[1])
        c.hline(gx1, gx2, 31, sl[5])

    # Center Chrome Slide-Latch Handle & Keyhole Lock Plate (x=28..35, y=28..31)
    c.fill_rect(28, 28, 35, 31, kr[1])
    c.fill_rect(29, 29, 34, 30, sl[6])
    c.set(30, 29, wh[6])
    c.set(33, 30, kr[0])         # keyhole slot
    c.set(31, 30, yl[4])         # tiny brass padlock/cylinder accent

    c.save("jp-j12-rolling-shutter-cl")


# ==============================================================================
# 3. jp-j12-lottery-garapon-tb (48x32, 3x2, Class B) — 상점가 경품 추첨 가라폰 테이블
# ==============================================================================
def gen_lottery_garapon_tb() -> None:
    """
    Unmanned Japanese Shotengai seasonal prize-raffle folding table draped in
    red-white stripes holding a wooden octagonal garapon lottery wheel, handbell
    and tissue box prizes. NO people!
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    pk = P["pink"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 24, 45, 30, pv[0], pv[1])

    # --- 1. Folding Raffle Table Draped in Crisp White Top & Red-White Kohaku-maku Skirt ---
    # Table footprint: x=3..44, y=12..28 (strictly unmanned, ZERO people!)
    # 6px deep 3/4 rectangular white tablecloth top plane (y=12..17)
    _draw_top_plane(c, 3, 12, 44, 18, mp[0], cw[3], wh[5], wh[6], wh[6], mp[1])
    # Subtle red festive runner border along top plane edges
    c.hline(4, 43, 13, rd[4])

    # Golden braided trim cord along top of front pleated skirt (y=18)
    for x in range(4, 44):
        c.set(x, 18, yl[5] if (x % 2 == 0) else or_[4])

    # Iconic Vertical Red-and-White Striped Pleated Bunting Skirt (紅白幕, x=3..44, y=19..28)
    c.vline(3, 18, 28, mp[0])
    c.vline(44, 18, 28, mp[0])
    for x in range(4, 44):
        stripe_idx = ((x - 4) // 4) % 2
        in_stripe = (x - 4) % 4
        for y in range(19, 28):
            if stripe_idx == 0:
                # Festive crimson stripe with soft vertical pleat fold shading
                if in_stripe == 0:
                    col = rd[4]
                elif in_stripe in (1, 2):
                    col = rd[3]
                else:
                    col = rd[2]
                if y == 27:
                    col = rd[1]
            else:
                # Crisp white stripe with soft vertical pleat fold shading
                if in_stripe == 0:
                    col = wh[6]
                elif in_stripe in (1, 2):
                    col = wh[5]
                else:
                    col = cw[3]
                if y == 27:
                    col = cw[2]
            c.set(x, y, col)
    c.hline(3, 44, 28, mp[0])

    # Small red-and-white "歳末大売出し / 福引 (Raffle)" sign banner pinned to front center skirt (x=17..30, y=20..25)
    c.fill_rect(17, 20, 30, 25, mp[0])
    c.fill_rect(18, 21, 29, 24, wh[6])
    c.stroke_rect(18, 21, 29, 24, yl[4])
    # Bold crimson kanji ticks ("福 引")
    c.fill_rect(20, 22, 22, 23, rd[3])
    c.fill_rect(25, 22, 27, 23, rd[3])

    # --- 2. Centerpiece: Wooden Octagonal Garapon Lottery Wheel (新井式回転抽選器, x=13..28, y=2..16) ---
    # Dark-wood base board resting on tabletop (x=15..27, y=14..16)
    c.fill_rect(15, 14, 27, 16, dw[0])
    c.hline(16, 26, 15, wd[4])
    # Small dark-felt ball catch tray on left of drum (x=11..15, y=13..16) with winning golden & white balls!
    c.fill_rect(11, 13, 15, 16, dw[0])
    c.fill_rect(12, 14, 14, 15, gn[1])
    c.set(12, 14, yl[5])  # 1st prize golden ball!
    c.set(14, 14, wh[6])  # consolation white ball

    # Octagonal Drum Body (x=16..26, y=2..13) with 3/4 top octagonal facet + brass corner straps!
    # Outer dark wood / brass silhouette of octagon
    for y in range(2, 14):
        inset = 0
        if y in (2, 13):
            inset = 3
        elif y in (3, 12):
            inset = 2
        elif y in (4, 11):
            inset = 1
        x1, x2 = 16 + inset, 26 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (2, 13):
                c.set(x, y, dw[0])
            elif y <= 4:
                # 3/4 top-facing octagonal cedar facet lit from top-left
                c.set(x, y, cd[6] if x <= 21 else cd[4])
            else:
                # Rich warm mahogany/lacquer front octagonal drum face
                c.set(x, y, fw[4] if (x + y < 29) else fw[2])

    # Gleaming brass edge bindings & corner rivets on octagonal garapon wheel
    for bx, by in ((19, 3), (23, 3), (17, 5), (25, 5), (17, 10), (25, 10), (19, 12), (23, 12)):
        c.set(bx, by, yl[5])
    # Festive red-and-gold decorative sunburst medallion around center axle (cx=21, cy=8)
    c.fill_rect(19, 6, 23, 10, rd[3])
    c.set(19, 6, fw[4])
    c.set(23, 6, fw[2])
    c.set(19, 10, fw[3])
    c.set(23, 10, fw[2])
    c.fill_rect(20, 7, 22, 9, yl[4])
    c.set(21, 8, wh[6])  # center brass axle hub

    # Cast-iron A-frame stand legs straddling front axle (x=20..22, y=9..15) + Crank Handle on right (x=26..28)
    c.vline(21, 9, 15, kr[1])
    c.set(20, 14, kr[2])
    c.set(22, 14, kr[2])
    # Brass & wood rotary crank handle jutting to right (x=26..28, y=7..9)
    c.hline(26, 27, 8, yl[4])
    c.fill_rect(28, 7, 28, 9, rd[4])
    c.set(28, 7, or_[5])

    # --- 3. Left Props: Golden Brass 1st-Prize Handbell (当たり鐘) & Raffle Ticket Box (x=5..11, y=8..16) ---
    # Brass handbell (x=5..8, y=8..15)
    c.fill_rect(6, 8, 7, 10, dw[2])     # turned wooden handle
    c.set(6, 8, cd[5])
    c.fill_rect(6, 11, 7, 12, yl[5])    # upper brass bell dome
    c.fill_rect(5, 13, 8, 14, yl[4])    # flared brass bell skirt
    c.set(5, 13, yl[5])
    c.set(8, 14, or_[3])
    c.hline(5, 8, 15, dw[0])

    # Small stack of pink/yellow paper raffle tickets beside bell (x=9..10, y=14..15)
    c.fill_rect(9, 14, 10, 15, pk[4])
    c.set(9, 14, yl[5])

    # --- 4. Right Props: Stacked Pastel Tissue-Box Prizes & Prize Tier Card (x=30..42, y=6..16) ---
    # 3 stacked 3/4 rectangular tissue boxes (classic Shotengai raffle prizes!)
    # Bottom blue box (x=32..42, y=12..15)
    c.fill_rect(32, 12, 42, 15, kr[0])
    c.hline(33, 41, 12, bl[5])
    c.hline(33, 41, 13, bl[4])
    c.hline(33, 41, 14, wh[6])
    # Middle pink floral tissue box (x=32..42, y=9..12)
    c.fill_rect(32, 9, 42, 12, kr[0])
    c.hline(33, 41, 9, pk[5])
    c.hline(33, 41, 10, pk[4])
    c.hline(33, 41, 11, wh[5])
    # Top yellow/mint tissue box with 3/4 top face & white popped tissue puff! (x=33..41, y=5..9)
    c.fill_rect(33, 6, 41, 9, kr[0])
    c.fill_rect(34, 7, 40, 8, yl[5])
    c.hline(36, 38, 7, cw[3])           # oval tissue dispensing slot
    c.fill_rect(36, 5, 38, 6, wh[6])    # crisp white tissue puff sticking up!
    c.set(35, 6, wh[5])

    # Tiny gold-trimmed "特賞 (Grand Prize)" tabletop tent card at x=29..31, y=12..15
    c.fill_rect(29, 12, 31, 15, rd[3])
    c.set(30, 13, yl[5])
    c.set(30, 14, wh[6])

    c.save("jp-j12-lottery-garapon-tb")


# ==============================================================================
# 4. jp-j12-shotengai-flags-ln (64x32, 4x2, Class A) — 상점가 세일 페넌트·초롱 줄
# ==============================================================================
def gen_shotengai_flags_ln() -> None:
    """
    Festive Showa shopping-street overhead wire strung with colorful red-yellow
    sale pennants and glowing warm cream-and-red paper lanterns.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    md = P["midori"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    bl = P["blue"]
    gn = P["green"]

    # --- 1. Left & Right Arcade Overhang Painted-Steel Mounting Brackets (Class A 3/4 caps) ---
    # Left bracket: x=1..6, y=2..18 | Right bracket: x=57..62, y=2..18
    for bx1, bx2, is_left in ((1, 6, True), (57, 62, False)):
        # 5px 3/4 steel bracket cap block (y=2..7)
        _draw_top_plane(c, bx1, 2, bx2, 7, kr[0], md[1], md[3], md[4], md[5], kr[0])
        # Vertical bolted wall-plate & diagonal brace (y=8..18)
        px1, px2 = (bx1, bx1 + 2) if is_left else (bx2 - 2, bx2)
        c.fill_rect(px1, 8, px2, 18, kr[0])
        c.vline(px1 + 1, 8, 17, md[3])
        c.set(px1 + 1, 10, sl[5])  # bolt head
        c.set(px1 + 1, 16, sl[5])  # bolt head
        # Protruding horizontal hook arm & insulator spool at y=8..9
        hx = bx2 if is_left else bx1
        c.fill_rect(bx1 + 1, 8, bx2 - 1, 9, sl[3])
        c.set(hx, 8, cr[5])        # ceramic wire insulator

    # --- 2. Twin Catenary Overhead Steel Wires Spanning the Shotengai Street (x=6..57) ---
    def wire_y1(x: int) -> int:
        # Upper lantern power/support cable: gentle catenary sag y=5 at ends -> y=8 at center
        d = abs(x - 31.5) / 25.5
        return int(round(8.2 - 3.0 * (d * d)))

    def wire_y2(x: int) -> int:
        # Lower festive pennant cord: gentle catenary sag y=11 at ends -> y=15 at center
        d = abs(x - 31.5) / 25.5
        return int(round(15.2 - 4.0 * (d * d)))

    for x in range(6, 58):
        c.set(x, wire_y2(x), kr[2])
        c.set(x, wire_y1(x), kr[1])

    # --- 3. Lower Festive Cord: Colorful Triangular & Rectangular Sale Pennants ("大売出し") ---
    # Placed first so foreground glowing paper lanterns cleanly overlap where natural!
    pennants = [
        # (center_x, color_ramp, shape)
        (10, yl, "tri"),
        (18, bl, "tri"),
        (23, rd, "rect"),
        (31, yl, "banner"),  # central festive red-bordered yellow SALE banner!
        (40, rd, "rect"),
        (45, gn, "tri"),
        (53, yl, "tri"),
    ]
    for px, ramp, kind in pennants:
        wy = wire_y2(px)
        if kind == "tri":
            # Crisp 5px-wide hanging triangular vinyl pennant (7px tall)
            for dy in range(1, 8):
                half = max(0, 2 - (dy // 3))
                for dx in range(-half, half + 1):
                    col = ramp[5] if dx <= 0 else ramp[3]
                    if dy == 1:
                        col = wh[6]  # white stitching tape along cord
                    c.set(px + dx, wy + dy, col)
            c.set(px, wy + 8, ramp[2])
        elif kind == "rect":
            # Vertical rectangular Japanese Shotengai "感謝 / 特売" flag (5x9)
            c.fill_rect(px - 2, wy + 1, px + 2, wy + 9, mp[0])
            c.fill_rect(px - 1, wy + 2, px + 1, wy + 8, ramp[4])
            c.set(px, wy + 3, wh[6])
            c.set(px, wy + 5, wh[6])
            c.set(px, wy + 7, yl[5])
        else:
            # Central Wide Showa "大売出し (BIG SALE)" Horizontal/Vertical Streamer Flag (x=28..35, 8x11)
            c.fill_rect(28, wy + 1, 35, wy + 11, mp[0])
            c.fill_rect(29, wy + 2, 34, wy + 10, rd[4])
            c.fill_rect(30, wy + 3, 33, wy + 9, yl[5])
            # Bold crimson pixel kanji strokes inside central yellow sale banner
            c.hline(30, 33, wy + 4, rd[3])
            c.vline(31, wy + 3, wy + 6, rd[3])
            c.hline(30, 33, wy + 7, rd[3])
            c.set(32, wy + 8, rd[3])

    # --- 4. Four Glowing Warm Cream-and-Crimson Showa Paper Lanterns (提灯 Chochin) ---
    # Strung from the upper catenary power wire with unmistakable 3/4 elliptical top rims!
    lantern_xs = [14, 25, 38, 49]
    for idx, lx in enumerate(lantern_xs):
        wy = wire_y1(lx)
        # Lamp drop cord from upper wire
        c.vline(lx, wy, wy + 2, kr[0])

        ly = wy + 2  # top of lantern
        # Plump 7px-wide x 11px-tall cylindrical-ovoid chochin body (lx-3 .. lx+3, ly .. ly+10)
        c.fill_rect(lx - 2, ly, lx + 2, ly + 10, mp[0])
        c.fill_rect(lx - 3, ly + 2, lx + 3, ly + 8, mp[0])

        # 3/4 Elliptical Dark-Lacquer Top Rim Cap (3px tall: ly..ly+2) with warm inner bulb glow!
        c.hline(lx - 2, lx + 2, ly, kr[1])
        c.hline(lx - 2, lx + 2, ly + 1, kr[2])
        c.set(lx, ly + 1, yl[5])       # warm glowing bulb socket peeking inside 3/4 rim!
        c.hline(lx - 2, lx + 2, ly + 2, kr[0])

        # Glowing Cream & Festive Crimson Paper Body (ly+3 .. ly+8)
        is_red_top = (idx % 2 == 0)
        for row in range(ly + 3, ly + 9):
            for dx in range(-2, 3):
                # Alternating Showa Shotengai Kohaku (red/cream) festival lantern pattern
                in_red_band = (row <= ly + 5) if is_red_top else (row >= ly + 6)
                if in_red_band:
                    col = rd[4] if dx <= 0 else rd[3]
                    if dx == 0 and row in (ly + 4, ly + 7):
                        col = or_[5]   # warm internal candle/bulb radiance through red paper!
                else:
                    col = cr[6] if dx <= 0 else cr[5]
                    if dx == 0:
                        col = wh[6]    # bright warm core
                c.set(lx + dx, row, col)

            # Subtle outer side curvature pixels at dx = -3, +3 for rows ly+3..ly+7
            if ly + 3 <= row <= ly + 7:
                in_red_band = (row <= ly + 5) if is_red_top else (row >= ly + 6)
                c.set(lx - 3, row, rd[3] if in_red_band else cr[4])
                c.set(lx + 3, row, mp[1] if in_red_band else cr[2])

        # Crisp dark kanji character tick on cream half of each lantern ("祭" / "祝")
        ky = (ly + 7) if is_red_top else (ly + 4)
        c.set(lx, ky, mp[1])
        c.set(lx - 1, ky, rd[3])

        # Dark-lacquer bottom ring (ly+9..ly+10) + tiny swaying golden tassel (ly+11..ly+12)
        c.hline(lx - 2, lx + 2, ly + 9, kr[1])
        c.hline(lx - 1, lx + 1, ly + 10, kr[0])
        c.set(lx, ly + 11, yl[4])
        c.set(lx, ly + 12, or_[4])

    c.save("jp-j12-shotengai-flags-ln")


# ==============================================================================
# 5. jp-j12-retro-street-clock (32x64, 2x4, Class A) — 상점가 광장 구식 원형 시계탑
# ==============================================================================
def gen_retro_street_clock() -> None:
    """
    Tall dark-green vintage cast-iron Shotengai plaza clock pillar topped with
    an illuminated round cream-faced clock and tiny decorative finial.
    """
    c = Canvas(32, 64)
    kr = P["kuro"]
    md = P["midori"]
    gn = P["green"]
    fl = P["foliage"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["stone"]
    yl = P["yellow"]
    or_ = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]

    # Ground contact shadow
    c.shadow_rect(5, 56, 26, 62, pv[0], pv[1])

    # --- 1. Stepped Stone Plaza Plinth Base (x=7..24, y=54..60) ---
    # Clear 3/4 rectangular granite curb block (3px top plane y=54..56 + front face y=57..60)
    _draw_top_plane(c, 7, 54, 24, 58, kr[0], st[3], cn[4], cn[5], cn[6], pv[1])
    c.fill_rect(7, 58, 24, 60, kr[0])
    c.fill_rect(8, 58, 23, 59, cn[3])
    c.hline(8, 23, 59, pv[2])

    # --- 2. Vintage Dark-Green Cast-Iron Pedestal Housing (x=9..22, y=42..55) ---
    # Molded 3/4 cast-iron collar cap at top of lower pedestal (x=9..22, y=42..46)
    _draw_top_plane(c, 9, 42, 22, 46, fl[0], md[1], md[2], md[3], md[5], fl[0])
    # Fluted dark-green cast-iron pedestal body (x=10..21, y=46..54)
    c.fill_rect(10, 46, 21, 54, fl[0])
    c.vline(11, 46, 53, md[3])
    c.vline(12, 46, 53, md[4])
    c.fill_rect(13, 46, 18, 53, md[2])
    c.vline(19, 46, 53, md[1])
    c.vline(20, 46, 53, fl[1])
    # Recessed Antique Brass Dedication Plaque on Pedestal Front (x=13..18, y=48..52)
    c.fill_rect(12, 47, 19, 52, fl[0])
    c.fill_rect(13, 48, 18, 51, yl[3])
    c.hline(13, 17, 48, yl[5])
    c.hline(14, 17, 50, or_[2])
    # Flared cast-iron base molding foot (x=9..22, y=54..55)
    c.hline(9, 22, 54, md[3])
    c.hline(9, 22, 55, fl[0])

    # --- 3. Fluted Cylindrical Dark-Green Cast-Iron Pillar Shaft (x=13..18, y=24..42) ---
    for y in range(24, 43):
        c.set(13, y, fl[0])
        c.set(14, y, md[4])   # bright left cylindrical flute highlight
        c.set(15, y, md[3])
        c.set(16, y, md[2])
        c.set(17, y, md[1])
        c.set(18, y, fl[0])

    # Decorative Cast-Iron Astragal Ring Collars along Pillar (y=34..35)
    c.hline(12, 19, 34, md[5])
    c.hline(12, 19, 35, fl[0])
    c.set(15, 34, yl[4])

    # --- 4. Ornate Wrought-Iron Scroll Brackets & Retro Shotengai Plaza Nameplate (y=23..30) ---
    # Left & right scrolled wrought-iron curls (x=7..12 and x=19..24, y=23..29)
    for sx, d in ((12, -1), (19, 1)):
        c.hline(sx + d * 4, sx, 24, md[3])
        c.set(sx + d * 5, 25, md[4])
        c.set(sx + d * 5, 26, fl[0])
        c.set(sx + d * 4, 27, yl[4])  # tiny brass scroll rosette
        c.line(sx + d * 3, 25, sx, 29, md[2])

    # Vintage Cream-and-Gold Nameplate Plaque below clock ("すずらん広場", x=9..22, y=25..28)
    c.fill_rect(9, 25, 22, 28, fl[0])
    c.fill_rect(10, 26, 21, 27, cr[6])
    c.set(10, 26, yl[4])
    c.set(21, 26, yl[4])
    for tx in (12, 14, 17, 19):
        c.set(tx, 26, rd[3])

    # --- 5. Illuminated Round Vintage Clock Drum Head (x=6..25, y=6..24) & Decorative Finial ---
    # Tiny Decorative Cast-Iron & Brass Finial Spire on Top (x=14..17, y=1..6)
    c.vline(15, 1, 5, fl[0])
    c.vline(16, 2, 5, md[3])
    c.set(15, 1, yl[5])               # finial spire tip glint
    c.fill_rect(14, 3, 17, 4, yl[4])  # gleaming brass orb
    c.set(14, 3, yl[5])
    c.hline(13, 18, 5, md[4])         # finial pedestal collar

    # 3/4 Cylindrical Clock Drum Depth Hood!
    # Drawn slightly higher/offset behind the circular front bezel (cy=13.0 vs front cy=15.5)
    # so a crisp 3px dark-green & brass curved 3/4 top drum shell is clearly visible!
    c.fill_ellipse(15.5, 13.2, 8.8, 7.6, fl[0])
    c.fill_ellipse(15.5, 13.4, 7.8, 6.7, md[3])
    # Bright top-left daylight highlight arc across the 3/4 top drum shell (y=6..9)
    c.hline(12, 18, 7, md[5])
    c.hline(10, 15, 8, md[4])

    # Front Circular Cast-Iron & Polished-Brass Clock Bezel (cx=15.5, cy=15.5, rx=8.8, ry=8.2)
    c.fill_ellipse(15.5, 15.5, 8.8, 8.2, fl[0])
    c.fill_ellipse(15.5, 15.5, 7.8, 7.3, md[2])
    # Warm polished brass inner bezel ring
    c.fill_ellipse(15.5, 15.5, 6.8, 6.4, yl[3])
    c.hline(13, 17, 9, yl[5])         # top brass ring specular glint

    # Side ornamental cast-iron ears on clock drum (x=5..6 and x=25..26, y=14..16)
    for ex in (5, 26):
        c.vline(ex, 14, 16, fl[0])
        c.set(ex, 15, yl[4])

    # Warm Illuminated Cream Clock Dial Face (cx=15.5, cy=15.5, rx=5.8, ry=5.4)
    c.fill_ellipse(15.5, 15.5, 5.8, 5.4, cr[5])
    c.fill_ellipse(15.2, 15.2, 4.6, 4.3, cr[6])
    c.fill_ellipse(15.0, 15.0, 2.8, 2.6, wh[6])  # soft backlit center glow

    # Crisp Vintage Clock Hour Numerals / Ticks (12, 3, 6, 9 + diagonal markers)
    c.hline(15, 16, 11, kr[1])  # 12 o'clock
    c.hline(15, 16, 20, kr[1])  # 6 o'clock
    c.vline(10, 15, 16, kr[1])  # 9 o'clock
    c.vline(21, 15, 16, kr[1])  # 3 o'clock
    for hx, hy in ((12, 12), (19, 12), (12, 19), (19, 19)):
        c.set(hx, hy, cr[2])

    # Classic Clock Hands (10:10 nostalgic welcoming angle) + Crimson Center Pin!
    c.line(15, 15, 12, 13, kr[0])     # hour hand pointing toward 10
    c.line(16, 15, 19, 12, kr[0])     # minute hand pointing toward 2
    c.set(15, 15, rd[4])              # center brass/crimson cap pin
    c.set(16, 16, yl[4])

    c.save("jp-j12-retro-street-clock")


# ==============================================================================
# 6. jp-j12-shoestore-display (48x32, 3x2, Class B) — 상점가 양품점·신발가게 야외 매대
# ==============================================================================
def gen_shoestore_display() -> None:
    """
    Retro Japanese neighborhood shoe-and-sundries shop sidewalk wagon stacked
    with white canvas sneakers, slippers, socks and red bargain price tags.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    tl = P["teal"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 45, 30, pv[0], pv[1])

    # --- 1. Sidewalk Steel Wagon Legs, Caster Wheels & Lower Shoebox Storage Shelf (y=20..29) ---
    # Rear caster wheels (higher & darker for 3/4 depth: x=8..9 and x=38..39, y=25..27)
    for rx in (8, 38):
        c.fill_rect(rx, 25, rx + 1, 27, kr[1])
        c.set(rx, 25, sl[3])

    # Tubular painted-blue steel wagon legs (x=5..6 and x=41..42, y=20..27)
    for lx in (5, 41):
        c.fill_rect(lx, 20, lx + 1, 27, nv[0])
        c.vline(lx, 20, 26, bl[3])
        # Front swivel caster wheels (x=lx..lx+1, y=27..29)
        c.fill_rect(lx, 27, lx + 1, 29, kr[0])
        c.set(lx, 27, sl[5])
        c.set(lx, 28, kr[2])

    # Lower wire-rack shelf stacked with retro cardboard shoeboxes (x=7..40, y=22..26)
    c.hline(6, 41, 26, nv[1])
    shoeboxes = [
        (8, 17, cd[5], rd[4]),    # kraft box with red size label
        (18, 28, wh[5], bl[4]),   # white canvas sneaker box with blue label
        (29, 39, cd[4], gn[4]),   # kraft slipper box with green label
    ]
    for bx1, bx2, bcol, lcol in shoeboxes:
        c.fill_rect(bx1, 22, bx2, 25, dw[1])
        c.fill_rect(bx1 + 1, 23, bx2 - 1, 25, bcol)
        c.hline(bx1 + 1, bx2 - 1, 22, wh[6] if bcol == wh[5] else cd[6])  # lid lip
        c.fill_rect(bx1 + 2, 24, bx1 + 4, 24, lcol)                        # end size sticker

    # --- 2. Class B Two-Tier 3/4 Slanted Shop Wagon Bin Body (x=3..44, y=6..21) ---
    c.fill_rect(3, 6, 44, 21, nv[0])
    # Retro enameled Shotengai wagon blue side rims (2px wide top ledges showing clear 3/4 depth!)
    for sx in (4, 42):
        c.fill_rect(sx, 7, sx + 1, 18, bl[4])
        c.vline(sx, 7, 18, bl[5])
    # Top rear wagon rail + warm cedar tray interior
    c.hline(4, 43, 6, bl[5])
    c.fill_rect(6, 7, 41, 17, cd[3])
    # Horizontal mid-tier wooden step divider at y=12..13
    c.hline(6, 41, 12, dw[1])
    c.hline(6, 41, 13, cd[5])

    # --- 3. Upper Clip-On "大特価 (BARGAIN)" Sign Pole Rising Above Back Rail (x=18..29, y=1..7) ---
    c.fill_rect(18, 1, 29, 6, mp[0])
    c.fill_rect(19, 2, 28, 5, rd[4])
    c.hline(19, 28, 2, yl[5])
    # Crisp white/yellow pixel lettering ("特価" / "SALE")
    c.fill_rect(20, 3, 22, 4, wh[6])
    c.set(21, 4, rd[4])
    c.fill_rect(25, 3, 27, 4, yl[5])
    c.vline(23, 6, 7, sl[5])  # chrome sign clip post

    # --- 4. Merchandise Tier 1 (Back Row y=6..12): Sneakers, Checkered Slippers & Bundled Socks ---
    # Left Bay (x=7..18): Classic Japanese White Canvas School/Street Sneakers (うわばき / キャンバス靴, 2 pairs!)
    for px, toe_col in ((7, rd[4]), (13, bl[4])):
        # Pair of side-by-side 3/4 sneakers pointing forward-downward (width 5px: 2px + 2px shoes)
        for dx in (0, 3):
            sx = px + dx
            c.fill_rect(sx, 7, sx + 1, 11, wh[6])
            c.set(sx, 7, kr[2])           # dark inner ankle collar opening!
            c.set(sx + 1, 8, cw[3])       # canvas tongue shadow
            c.hline(sx, sx + 1, 10, toe_col)  # iconic red/blue rubber toe band!
            c.hline(sx, sx + 1, 11, wh[5])    # white rubber toe bumper

    # Center Bay (x=19..30): Cozy Showa Vinyl & Plaid Room Slippers (2 pairs: emerald green & warm terracotta)
    for px, scol, hcol in ((20, gn[3], gn[5]), (26, rd[3], or_[4])):
        for dx in (0, 2):
            sx = px + dx
            c.fill_rect(sx, 8, sx + 1, 11, scol)
            c.set(sx, 8, cr[4])           # cushioned footbed heel
            c.set(sx, 9, hcol)            # plaid vamp strap highlight

    # Right Bay (x=32..40): Upright Bundled 3-Pack Cotton Socks with Paper Header Hangers!
    sock_packs = [(32, wh[6], bl[4]), (35, nv[2], yl[5]), (38, pk[4], rd[4])]
    for sx, scol, hcol in sock_packs:
        c.fill_rect(sx, 6, sx + 1, 7, hcol)   # paper hanger header tag
        c.fill_rect(sx, 8, sx + 1, 11, scol)  # folded cotton socks
        c.hline(sx, sx + 1, 9, wh[5] if scol != wh[6] else rd[4])  # belly band label

    # --- 5. Merchandise Tier 2 (Front Row y=13..17): Retro Jogger Sneakers, Kids' Shoes & Sandals ---
    # Left-front (x=7..17): Retro Cream/Navy Striped Jogger Sneakers & Bright Red Kids' Canvas Shoes
    for sx, body_c, stripe_c in ((7, cr[6], nv[2]), (10, cr[6], nv[2]), (13, rd[4], wh[6]), (16, rd[4], wh[6])):
        c.fill_rect(sx, 14, sx + 1, 17, body_c)
        c.set(sx, 14, dw[1])              # shoe collar opening
        c.set(sx + 1, 15, stripe_c)       # side sneaker stripe
        c.hline(sx, sx + 1, 17, wh[6])    # crisp white rubber sole front!

    # Center-front (x=19..29): Pastel Teal & Tan Showa Bathroom/Balcony Sandals
    for sx, scol in ((20, tl[4]), (22, tl[4]), (26, cd[5]), (28, cd[5])):
        c.fill_rect(sx, 14, sx + 1, 17, scol)
        c.set(sx, 15, wh[6] if scol == tl[4] else cd[6])
        c.set(sx + 1, 17, dw[2])

    # Right-front (x=31..40): Folded Work/School Ankle Socks & Yellow Rain Boot Pair
    for sx in (31, 34):
        c.fill_rect(sx, 14, sx + 1, 17, cw[5])
        c.hline(sx, sx + 1, 15, bl[3])
    # Cute bright yellow Showa kids' rain boots standing at right corner (x=37..40, y=13..17)
    for sx in (37, 39):
        c.fill_rect(sx, 13, sx + 1, 17, yl[4])
        c.set(sx, 13, rd[4])              # red rain-boot trim collar
        c.set(sx, 15, yl[5])

    # --- 6. Front Wagon Lip & Bold Red-Yellow Bargain Price Cards ("500円" / "3足980円", y=18..21) ---
    c.hline(4, 43, 18, bl[5])             # crisp 1px front 3/4 wagon lip highlight
    c.fill_rect(4, 19, 43, 20, bl[3])     # painted-blue steel wagon front apron
    c.hline(3, 44, 21, nv[0])

    # Two punchy Shotengai handwritten red-and-yellow bargain price tags clipped onto front apron!
    for tx1, tx2 in ((8, 16), (29, 38)):
        c.fill_rect(tx1, 17, tx2, 21, mp[0])
        c.fill_rect(tx1 + 1, 18, tx2 - 1, 20, yl[5])
        c.hline(tx1 + 1, tx2 - 1, 18, rd[4])
        # Bold crimson price digits ("500" / "980")
        for px in range(tx1 + 2, tx2 - 1, 2):
            c.set(px, 19, rd[3])
            c.set(px, 20, rd[4])

    c.save("jp-j12-shoestore-display")


# ==============================================================================
# 7. jp-j12-notice-board-town (48x32, 3x2, Class A) — 정내회(초나이카이) 나무 지붕 게시판
# ==============================================================================
def gen_notice_board_town() -> None:
    """
    Traditional neighborhood association wooden noticeboard with small tiled rain
    roof pinned with local festival posters, recycling chart and flyers.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    kw = P["kawara"]
    ib = P["ibushi"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cn = P["concrete"]
    pv = P["pavement"]
    md = P["midori"]
    ms = P["moss"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    pk = P["pink"]
    gl = P["glass"]

    # Split/spanning contact shadow under posts and board
    c.shadow_rect(3, 26, 44, 30, pv[0], pv[1])

    # --- 1. Twin Sturdy Cedar Posts & Concrete Footings (x=5..8 and x=39..42, y=9..29) ---
    for px1, px2 in ((5, 8), (39, 42)):
        # Concrete ground anchor block (y=26..29)
        c.fill_rect(px1 - 1, 26, px2 + 1, 29, kr[0])
        c.hline(px1, px2, 26, cn[5])
        c.fill_rect(px1, 27, px2, 28, cn[3])
        # Cedar post shaft (y=9..26)
        c.fill_rect(px1, 9, px2, 26, dw[0])
        c.vline(px1 + 1, 9, 25, cd[4])
        c.vline(px1 + 2, 9, 25, wd[4])

    # --- 2. Class A Small Pitched Japanese Kawara-Tile Rain Roof (x=2..45, y=2..9) ---
    # Wooden ridge pole cap with copper end plates (x=3..44, y=2..3)
    c.fill_rect(3, 2, 44, 3, dw[0])
    c.hline(4, 43, 2, cd[5])
    c.hline(4, 43, 3, wd[3])
    c.set(4, 2, yl[4])   # brass/copper ridge cap end left
    c.set(43, 2, yl[4])  # brass/copper ridge cap end right

    # 5px Deep 3/4 Sloped Kawara Roof Tiles (x=2..45, y=4..8) with vertical tile ribs!
    c.fill_rect(2, 4, 45, 9, kr[0])
    for y in range(4, 8):
        for x in range(3, 45):
            rib = (x % 3 == 0)
            if rib:
                # Convex marugawara round tile ridge
                col = kw[5] if (x + y * 2 < 34) else kw[4]
                if y == 4:
                    col = ib[6]
            else:
                # Concave hiragawara pan tile channel
                col = kw[3] if (x % 3 == 1) else kw[2]
                if y == 7:
                    col = kw[4]
            c.set(x, y, col)

    # Scalloped front kawara eave tile tips (軒丸瓦) at y=8 + deep eave shadow at y=9
    for x in range(3, 45):
        c.set(x, 8, ib[6] if (x % 3 == 0) else kw[3])
    c.hline(3, 44, 9, dw[0])

    # --- 3. Framed Cedar Noticeboard Case & Chonaikai Header Plaque (x=7..40, y=9..24) ---
    c.fill_rect(7, 9, 40, 24, dw[0])
    # Warm cedar frame border
    c.stroke_rect(8, 10, 39, 22, cd[4])
    c.hline(8, 39, 10, wd[3])
    # Protruding 3/4 bottom cedar sill ledge (x=6..41, y=23..24)
    c.hline(6, 41, 23, cd[6])
    c.hline(6, 41, 24, wd[2])

    # Traditional Wooden Chonaikai Header Plaque ("すずらん町内会", x=18..29, y=8..10)
    c.fill_rect(18, 8, 29, 10, dw[0])
    c.hline(19, 28, 9, cr[5])
    for tx in (20, 22, 25, 27):
        c.set(tx, 9, dw[1])

    # Classic Japanese Dark-Green Baize / Cork Bulletin Backing (x=9..38, y=11..21)
    for y in range(11, 22):
        for x in range(9, 39):
            c.set(x, y, md[2] if ((x + y) % 5 != 0) else ms[1])

    # --- 4. Pinned Local Festival Poster, Color Recycling Chart & Town Flyers! ---
    # (A) Left: Vibrant Summer/Autumn Matsuri Festival Poster ("夏祭り", x=10..17, y=12..20)
    c.fill_rect(10, 12, 17, 20, cr[6])
    c.hline(10, 17, 12, rd[4])        # festive crimson header band
    # Cute red festival chochin lantern & golden firework motif on poster!
    c.fill_rect(12, 14, 14, 16, rd[4])
    c.set(13, 15, yl[5])
    c.set(16, 14, yl[4])
    c.set(15, 17, or_[4])
    c.vline(11, 14, 19, kr[2])        # vertical kanji date column
    c.hline(13, 16, 19, nv[2])
    # Red & yellow pushpins at top corners
    c.set(10, 12, yl[5])
    c.set(17, 12, yl[5])

    # (B) Center: Municipal Color-Coded Garbage & Recycling Schedule Chart (x=19..28, y=12..20)
    c.fill_rect(19, 12, 28, 20, wh[6])
    c.hline(19, 28, 12, bl[4])        # blue municipal header ("資源ごみ収集日")
    # Color-coded weekday sorting table blocks (burnable, plastic, cans/bottles, paper)
    c.hline(20, 23, 14, yl[4])
    c.hline(25, 27, 14, bl[4])
    c.hline(20, 23, 16, gn[4])
    c.hline(25, 27, 16, pk[4])
    c.hline(20, 23, 18, or_[4])
    c.hline(25, 27, 18, cw[3])
    c.set(23, 12, rd[4])              # red magnet pin

    # (C) Right Upper: Yellow "火の用心 (Fire Caution)" Mini Poster (x=30..34, y=12..16)
    c.fill_rect(30, 12, 34, 16, yl[5])
    c.hline(31, 33, 13, rd[4])
    c.vline(32, 13, 15, rd[3])

    # (D) Right Lower/Overlapping: Sky-Blue Town Circular Memo ("回覧", x=33..37, y=15..20)
    c.fill_rect(33, 15, 37, 20, cw[5])
    c.hline(33, 37, 15, bl[3])
    c.hline(34, 36, 17, nv[2])
    c.hline(34, 36, 19, nv[3])
    c.set(35, 15, rd[4])              # red pushpin

    # Thin central sliding-glass door overlap frame & crisp diagonal glass reflection glint!
    c.vline(24, 11, 21, sl[4])
    c.line(13, 20, 17, 16, gl[6])
    c.line(29, 19, 32, 16, gl[6])

    c.save("jp-j12-notice-board-town")


# ==============================================================================
# 8. jp-j12-retro-mailbox-rd (32x48, 2x3, Class A) — 쇼와 빨간 원통형 우체통
# ==============================================================================
def gen_retro_mailbox_rd() -> None:
    """
    Classic nostalgic Showa crimson cylindrical cast-iron Japanese postal mailbox
    pillar (Marugata Post No. 1) with curved top cap and white '〒' postal mark.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["stone"]

    # Ground contact shadow
    c.shadow_rect(6, 40, 26, 45, pv[0], pv[1])

    # --- 1. Sidewalk Concrete Anchor Pad (x=7..24, y=39..43) ---
    c.fill_rect(7, 39, 24, 43, kr[0])
    c.set(7, 39, TRANSPARENT)
    c.set(24, 39, TRANSPARENT)
    c.hline(8, 23, 39, cn[5])
    c.hline(8, 23, 40, cn[6])
    c.fill_rect(8, 41, 23, 42, cn[3])
    c.hline(9, 22, 42, st[2])

    # --- 2. Flared Dark Cast-Iron Base Skirt of Marugata Post (x=8..23, y=34..40) ---
    for y in range(34, 41):
        w_ext = 1 if y >= 37 else 0
        x1, x2 = 9 - w_ext, 22 + w_ext
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 40:
                col = mp[0]
            elif y == 34:
                col = rd[4] if x <= 15 else mp[2]  # molded base ring highlight
            else:
                # Dark crimson-iron lower base shading
                if x <= x1 + 2:
                    col = mp[3]
                elif x <= 15:
                    col = mp[2]
                elif x <= 19:
                    col = mp[1]
                else:
                    col = kr[1]
            c.set(x, y, col)

    # --- 3. Cylindrical Crimson Cast-Iron Pillar Body (x=9..22, y=10..34) ---
    for y in range(10, 35):
        for x in range(9, 23):
            if x in (9, 22):
                col = mp[0]
            elif x == 10:
                col = rd[2]           # soft left Fresnel bounce
            elif x in (11, 12):
                col = rd[4]           # sunlit cylindrical highlight band
            elif x in (13, 14, 15):
                col = rd[3]           # rich Showa postal vermilion core
            elif x in (16, 17, 18):
                col = mp[3]           # warm mid-crimson roll-off
            elif x in (19, 20):
                col = mp[2]           # right cylinder shadow
            else:
                col = mp[1]           # deep right edge shadow
            c.set(x, y, col)

    # Molded Horizontal Cast-Iron Waist Rib around Cylinder (y=26..27)
    c.hline(9, 22, 26, mp[0])
    c.hline(10, 16, 26, rd[5])
    c.hline(17, 21, 26, rd[2])
    c.hline(10, 21, 27, mp[1])

    # --- 4. Class A Domed 3/4 Curved Mushroom Top Cap (x=8..23, y=3..11) ---
    # Overhangs the 14px cylinder by 1px on each side (16px wide cap) with 7px 3/4 dome depth!
    # Tiny top center cast-iron acorn knob (x=14..17, y=3..4)
    c.fill_rect(14, 3, 17, 4, mp[0])
    c.set(15, 3, rd[5])
    c.set(15, 4, rd[4])
    c.set(16, 4, rd[3])

    # Curved 3/4 dome rows (y=4..10)
    dome_spans = [
        (4, 12, 19),
        (5, 10, 21),
        (6, 9, 22),
        (7, 8, 23),
        (8, 8, 23),
        (9, 8, 23),
        (10, 9, 22),
    ]
    for y, x1, x2 in dome_spans:
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or (y == 4 and x in (12, 19)):
                col = mp[0]
            elif y == 10:
                col = mp[0]           # overhanging cap brim underside shadow!
            elif y == 9:
                col = rd[4] if x <= 16 else mp[2]  # front cap rim bevel
            else:
                # Top-left glossy specular highlight on curved cast-iron dome
                dist_hi = (x - 12.5) ** 2 + ((y - 6.2) * 1.4) ** 2
                if dist_hi <= 3.2:
                    col = or_[5]      # bright warm enamel gloss spot!
                elif dist_hi <= 8.5:
                    col = rd[5]
                elif x <= 16:
                    col = rd[4] if y <= 7 else rd[3]
                elif x <= 19:
                    col = rd[3] if y <= 6 else mp[3]
                else:
                    col = mp[2] if y <= 6 else mp[1]
            c.set(x, y, col)
    # 1px under-dome shadow collar on cylinder top (y=11)
    c.hline(10, 21, 11, mp[1])

    # --- 5. Protruding Hooded Mail-Drop Visor ("郵便", x=10..21, y=12..17) ---
    # Rain visor hood jutting forward over mail slot
    c.fill_rect(10, 12, 21, 14, mp[0])
    c.hline(11, 19, 12, rd[5])
    c.hline(11, 20, 13, rd[3])
    # Tiny crisp white "郵便" embossed nameplate strip on visor front (x=13..18, y=13)
    c.set(13, 13, wh[6])
    c.set(15, 13, wh[6])
    c.set(16, 13, wh[5])
    c.set(18, 13, wh[5])

    # Recessed dark horizontal mail-drop mouth (x=11..20, y=15..16) + lower lip bevel (y=17)
    c.fill_rect(11, 15, 20, 16, kr[0])
    c.hline(12, 19, 17, rd[4])

    # --- 6. Iconic Crisp White '〒' Japanese Postal Emblem (x=12..19, y=19..24) ---
    # Top bar of 〒 (y=19, x=13..18)
    c.hline(13, 16, 19, wh[6])
    c.hline(17, 18, 19, cw[4])
    # Second wider bar of 〒 (y=21, x=12..19)
    c.hline(12, 16, 21, wh[6])
    c.hline(17, 19, 21, cw[4])
    # Vertical center stem of 〒 (x=15..16, y=21..24)
    c.vline(15, 21, 24, wh[6])
    c.vline(16, 21, 24, cw[4])

    # --- 7. Lower Collection Door Panel, Brass Keyhole & Collection Time Plate (y=28..33) ---
    c.stroke_rect(12, 28, 19, 33, mp[1])
    # White enameled collection-times schedule card (x=13..16, y=29..31)
    c.fill_rect(13, 29, 16, 31, wh[5])
    c.hline(13, 16, 29, bl[4])
    c.set(14, 30, rd[4])
    # Brass keyhole escutcheon on right edge of door (x=18, y=30..31)
    c.set(18, 30, yl[5])
    c.set(18, 31, kr[0])

    c.save("jp-j12-retro-mailbox-rd")


# ==============================================================================
# 9. jp-j12-folding-awning-str (64x32, 4x2, Class A) — 상점가 줄무늬 천막 차양
# ==============================================================================
def gen_folding_awning_str() -> None:
    """
    Weathered green-and-cream striped retractable Shotengai storefront canvas awning
    with scalloped valance edge and metal side arms.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    gn = P["green"]
    md = P["midori"]
    fl = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    wd = P["wood"]
    dw = P["darkwood"]
    ch = P["cha"]
    yl = P["yellow"]

    # --- 1. Rear Shopfront Mounting Timber/Steel Header Cassette (x=2..61, y=2..7) ---
    # 4px 3/4 galvanized hood flashing box protecting the canvas roller tube
    _draw_top_plane(c, 2, 2, 61, 7, kr[0], sl[2], sl[3], sl[4], sl[6], kr[0])
    # End bearing brackets & warm rust accents on hood box
    for bx in (4, 5, 58, 59):
        c.set(bx, 3, sl[6])
        c.set(bx, 5, ch[3])

    # --- 2. Under-Canopy Shadow Cavity & Folding Retractable Steel Side Arms (y=22..30) ---
    # Drawn before valance overlap so the scalloped fabric edge cleanly overhangs the metal arms!
    # Recessed dark storefront soffit shadow beneath awning (x=6..57, y=23..26)
    c.fill_rect(6, 23, 57, 26, kr[1])
    c.hline(7, 56, 26, sl[1])

    # Left Wall-Mount Bracket & Articulated Folding Scissor Arm (x=3..13, y=23..29)
    c.fill_rect(3, 23, 6, 29, kr[0])
    c.vline(4, 24, 28, sl[4])
    c.set(5, 25, sl[6])               # wall anchor bolt
    c.set(5, 28, sl[5])
    # Angled galvanized steel elbow arm extending from wall bracket out to front roller bar
    c.line(5, 27, 13, 23, kr[0])
    c.line(5, 26, 12, 23, sl[5])
    c.set(9, 25, yl[4])               # brass pivot knuckle joint

    # Right Wall-Mount Bracket, Articulated Arm & Hanging Hand-Crank Gear Loop (x=50..60, y=22..30)
    c.fill_rect(57, 23, 60, 29, kr[0])
    c.vline(59, 24, 28, sl[3])
    c.set(58, 25, sl[5])
    c.set(58, 28, sl[4])
    c.line(58, 27, 50, 23, kr[0])
    c.line(58, 26, 51, 23, sl[4])
    c.set(54, 25, yl[4])              # brass pivot knuckle joint

    # Iconic Shotengai Awning Winding Crank Gearbox & Hanging Eyelet Hook on Right (x=55..56, y=23..30)
    c.vline(56, 24, 28, sl[4])
    c.vline(55, 25, 28, kr[0])
    c.stroke_rect(55, 28, 57, 30, yl[4])  # brass crank hook ring!
    c.set(56, 29, TRANSPARENT)

    # --- 3. Class A Sloped 3/4 Striped Canvas Canopy Plane (x=2..61, y=7..19 — 13px deep!) ---
    # 14 alternating 4px-wide stripes across x=4..59 (forest/retro green & aged Showa cream)
    c.vline(2, 7, 23, fl[0])
    c.vline(3, 7, 19, sl[4])
    c.vline(3, 20, 23, gn[1])
    c.vline(60, 7, 19, sl[3])
    c.vline(60, 20, 23, gn[1])
    c.vline(61, 7, 23, fl[0])

    for y in range(7, 20):
        for x in range(4, 60):
            stripe_idx = ((x - 4) // 4) % 2
            in_stripe = (x - 4) % 4
            is_seam = (in_stripe == 0 and x > 4)

            # Sunlit upper-left 3/4 slope rolling gently toward front roller bar
            sun_zone = (y <= 14) and ((x + (y - 7) * 2) < 58)

            if stripe_idx == 0:
                # Weathered Showa Shotengai emerald/verdigris green canvas stripe
                if y == 7:
                    col = gn[1]       # shadow under top roller hood
                elif y == 19:
                    col = gn[4]       # crisp 1px front steel-bar canvas bend highlight!
                elif is_seam:
                    col = md[2]       # stitched canvas seam groove
                else:
                    col = gn[3] if sun_zone else md[3]
                    # Subtle weathered sun-fade & fabric weave texture
                    if y in (8, 9) and x < 42:
                        col = gn[4]
                    elif ((x * 5 + y * 7) % 23 == 0) and 9 <= y <= 16:
                        col = md[4]
                    elif ((x * 3 + y * 11) % 31 == 0):
                        col = gn[2]
            else:
                # Nostalgic sun-warmed cream canvas stripe
                if y == 7:
                    col = cr[2]       # shadow under top roller hood
                elif y == 19:
                    col = wh[6]       # crisp 1px front steel-bar canvas bend highlight!
                elif is_seam:
                    col = cr[3]       # stitched canvas seam groove
                else:
                    col = cr[6] if sun_zone else cr[5]
                    # Subtle aged tea/rain weathering patch on old Shotengai canvas
                    if y in (8, 9) and x < 42:
                        col = wh[6]
                    elif ((x * 7 + y * 5) % 29 == 0) and 8 <= y <= 16:
                        col = cr[4]
            c.set(x, y, col)

    # --- 4. Hanging Scalloped Front Valance Skirt (フリル, x=3..60, y=20..25) ---
    # Shaded 1 step darker than the sloped top roof so the 90-degree front fold reads instantly!
    for x in range(4, 60):
        stripe_idx = ((x - 4) // 4) % 2
        in_stripe = (x - 4) % 4
        # Each 4px stripe forms one rounded scallop lobe: middle 2px (in_stripe 1,2) drop 1px lower!
        max_y = 24 if in_stripe in (1, 2) else 23

        for y in range(20, max_y + 1):
            if y == 20:
                # Shadow crease right under the front roller bar bend
                col = gn[1] if stripe_idx == 0 else cr[3]
            elif y == max_y:
                # Crisp cream/white braided piping trim along the scalloped bottom edge!
                col = cr[5] if stripe_idx == 0 else cr[4]
            else:
                if stripe_idx == 0:
                    col = gn[2] if in_stripe != 3 else fl[1]
                else:
                    col = cr[4] if in_stripe != 3 else cr[3]
            c.set(x, y, col)

        # Dark 1px outline under each scallop curve separating valance from dark under-canopy cavity
        c.set(x, max_y + 1, fl[0])

    c.save("jp-j12-folding-awning-str")


# ==============================================================================
# 10. jp-j12-brick-arcade-tile (48x32, 3x2, Class C) — 상점가 헤링본 벽돌 보도 데칼
# ==============================================================================
def gen_brick_arcade_tile() -> None:
    """
    Walkable ground decal of warm terracotta-and-tan nostalgic Showa Shotengai
    herringbone brick pavement patch.
    Strictly low-contrast walkable floor palette (no harsh black outlines, flat flush decal).
    """
    c = Canvas(48, 32)
    br = P["brick"]
    ak = P["aka"]
    ch = P["cha"]
    er = P["earth"]
    st = P["stone"]
    cd = P["cedar"]

    # Low-contrast warm terracotta & buff-tan palette band (L ≈ 45..66, zero harsh darks!)
    mortar = er[0]        # #604034 warm sandy-earth mortar joint
    curb_dk = er[1]       # #7e5c44 weathered stone/brick border shadow
    curb_md = er[3]       # #9c7a5a warm tan border stone
    curb_lt = er[4]       # #a98866 sunlit buff border stone
    curb_hi = er[5]       # #b89a78 top-left chamfer highlight

    # Four harmonious Shotengai paver clay tones (terracotta red-clay, burnt sienna, warm ochre, buff tan)
    clay_tones = [
        (br[4], br[5]),   # (#a8503e, #c47452) classic Showa red-terracotta brick
        (ch[4], ch[5]),   # (#95593f, #b47a4c) warm roasted chestnut clay brick
        (ak[4], ak[5]),   # (#ac5640, #c87850) sun-baked salmon-terracotta brick
        (er[2], cd[4]),   # (#8d6b4f, #b88e5c) nostalgic golden-tan buff brick
    ]

    # --- 1. Flush Chamfered Soldier-Course Stone & Brick Trim Frame (x=1..46, y=1..30) ---
    c.fill_rect(1, 1, 46, 30, mortar)
    # Rounded/chamfered outer corners so the patch blends organically onto arcade streets
    for cx, cy in ((1, 1), (46, 1), (1, 30), (46, 30)):
        c.set(cx, cy, TRANSPARENT)

    # Top & Bottom Soldier-Course Border Bricks (y=2..3 and y=28..29, 3px brick + 1px mortar)
    for x in range(2, 46):
        is_joint = (x % 4 == 1)
        # Top border row (y=2..3)
        if is_joint:
            c.vline(x, 2, 3, mortar)
        else:
            b_var = ((x // 4) % 2 == 0)
            c.set(x, 2, curb_hi if b_var else curb_lt)
            c.set(x, 3, curb_md if b_var else er[2])
        # Bottom border row (y=28..29)
        if is_joint:
            c.vline(x, 28, 29, mortar)
        else:
            b_var = (((x // 4) + 1) % 2 == 0)
            c.set(x, 28, curb_lt if b_var else curb_md)
            c.set(x, 29, curb_dk)

    # Left & Right Soldier-Course Border Bricks (x=2..3 and x=44..45, y=4..27)
    for y in range(4, 28):
        is_joint = (y % 4 == 0)
        if is_joint:
            c.hline(2, 3, y, mortar)
            c.hline(44, 45, y, mortar)
        else:
            b_var = ((y // 4) % 2 == 0)
            c.set(2, y, curb_hi if b_var else curb_lt)
            c.set(3, y, curb_md)
            c.set(44, y, curb_lt if b_var else curb_md)
            c.set(45, y, curb_dk)

    # --- 2. Inner Interlocking 90-Degree Showa Shotengai Herringbone Brick Field (x=4..43, y=4..27) ---
    # Classic pixel-crisp stepped herringbone tessellation!
    # Along diagonal d = (x + y), consecutive diagonals pair into 4x2 horizontal and 2x4 vertical bricks.
    # Let's tile cleanly using deterministic integer herringbone brick IDs!
    # Standard 2:1 brick herringbone lattice on a 1px grid with brick size 4x2 (area 8) or 6x3:
    # Even crisper at 1x & 4x: 6x3 / 3x6 bricks (each brick has a 5x2 or 2x5 clay face + 1px warm mortar seam!)
    # Let's verify 6x3 herringbone math:
    # Wait: in a classic L-herringbone with brick width B=6, thickness T=3 (B = 2*T):
    # Normalize coordinates onto grid of T=3 blocks: gx = x // 3, gy = y // 3, lx = x % 3, ly = y % 3.
    # On the (gx, gy) unit-square grid, standard herringbone pairs squares:
    # Let s = (gx + gy) % 4:
    #   - s == 0: left half of a horizontal 2x1 Domino -> merges with (gx+1, gy) [which has s == 1]!
    #       Wait: if (gx, gy) has s=0, then (gx+1, gy) has s=1! What about (gx-1, gy)? That has s=3!
    #       Let's check ALL 4 residues of m = (gx - gy) % 4 or Let's verify a 100% partition of Z^2 into 2x1 and 1x2 dominoes!
    # Partition of Z^2 into interlocking herringbone dominoes:
    # Consider k = (gx + gy):
    # Wait — in a true herringbone tiling of 2x1 and 1x2 dominoes on Z^2:
    # Color each cell by r = (gx + 2 * gy) % 4:
    #   Let's test every cell (gx, gy):
    #   - If r == 0: (gx + 1, gy) has (gx + 1 + 2*gy) % 4 == 1! (Horizontal domino: r=0 is left, r=1 is right)
    #   - If r == 1: paired with (gx - 1, gy) which has r == 0!
    #   - If r == 2: (gx, gy + 1) has (gx + 2*(gy + 1)) % 4 == (r + 2) % 4 == 0 — NO, that collides with r=0!
    # Let's test staircase diagonal d = (gx - gy) % 4:
    #   - Suppose cells with (gx - gy) % 4 == 0 pair RIGHT with (gx + 1, gy) -> which has ((gx + 1) - gy) % 4 == 1!
    #     So diagonals d=0 and d=1 are 100% covered by HORIZONTAL dominoes {(gx, gy), (gx+1, gy)} where (gx - gy) % 4 == 0!
    #   - Remaining cells are diagonals d=2 and d=3!
    #     Take any cell with (gx - gy) % 4 == 2, and pair it UP/DOWN:
    #     Check (gx, gy - 1): gx - (gy - 1) = gx - gy + 1 ≡ 2 + 1 = 3 (mod 4)!
    #     Wait: if d=2 pairs with (gx, gy - 1) which has d=3, does every d=3 cell have a unique d=2 partner at (gx, gy + 1)?
    #     YES! Because for any cell with (gx - gy) % 4 == 3, its neighbor (gx, gy + 1) has gx - (gy + 1) = (gx - gy - 1) ≡ 2 (mod 4)!
    # BINGO! That's a 100% exact, gapless, overlap-free mathematical herringbone domino partition of Z^2!
    # Let's double-check!
    #   d = (gx - gy) % 4:
    #   - d == 0: Left half of Horizontal brick; anchor = (gx, gy), orient = "H"
    #   - d == 1: Right half of Horizontal brick; anchor = (gx - 1, gy), orient = "H"
    #   - d == 3: Top half of Vertical brick; anchor = (gx, gy), orient = "V"
    #   - d == 2: Bottom half of Vertical brick; anchor = (gx, gy - 1), orient = "V"
    # With block size T = 3px, each Horizontal brick is 6x3 px (5x2 clay + 1px mortar right/bottom)
    # and each Vertical brick is 3x6 px (2x5 clay + 1px mortar right/bottom)!

    c.fill_rect(4, 4, 43, 27, mortar)

    for y in range(4, 28):
        for x in range(4, 44):
            # Inner border mortar cushion at top/left edge (x=4 or y=4 stays mortar? No, bricks start right at x=4, y=4!)
            gx = (x - 4) // 3
            gy = (y - 4) // 3
            lx = (x - 4) % 3
            ly = (y - 4) % 3
            d = (gx - gy) % 4

            if d == 0:
                ax, ay, orient, bx_in, by_in = gx, gy, "H", lx, ly
            elif d == 1:
                ax, ay, orient, bx_in, by_in = gx - 1, gy, "H", lx + 3, ly
            elif d == 3:
                ax, ay, orient, bx_in, by_in = gx, gy, "V", lx, ly
            else:  # d == 2
                ax, ay, orient, bx_in, by_in = gx, gy - 1, "V", lx, ly + 3

            # Check if this pixel is on the 1px mortar joint (rightmost col or bottommost row of its 6x3 or 3x6 brick)
            if orient == "H":
                is_mortar = (bx_in == 5) or (by_in == 2) or (x == 43) or (y == 27)
            else:
                is_mortar = (bx_in == 2) or (by_in == 5) or (x == 43) or (y == 27)

            if is_mortar:
                c.set(x, y, mortar)
            else:
                # Deterministic warm clay variation per brick anchor (ax, ay)
                tone_idx = ((ax * 7 + ay * 13 + (1 if orient == "V" else 0)) % 4)
                sh_col, lt_col = clay_tones[tone_idx]
                # Subtle top-left bevel highlight on upper/left clay pixel of each brick, warm body on lower/right
                if bx_in == 0 or by_in == 0:
                    col = lt_col
                else:
                    col = sh_col
                c.set(x, y, col)

    # --- 3. Nostalgic Flush Cast-Bronze Shotengai Survey Medallion Inlaid at Center (x=22..25, y=14..17) ---
    # Tiny flush walkable brass/stone street emblem plate (low-contrast, zero trip hazard!)
    c.fill_rect(22, 14, 25, 17, mortar)
    c.fill_rect(23, 15, 24, 16, cd[5])
    c.set(23, 15, cd[6])
    c.set(24, 16, st[3])

    c.save("jp-j12-brick-arcade-tile")


ITEMS = [
    ("jp-j12-shotengai-arch-lg", 4, 3, "A"),
    ("jp-j12-rolling-shutter-cl", 4, 3, "A"),
    ("jp-j12-lottery-garapon-tb", 3, 2, "B"),
    ("jp-j12-shotengai-flags-ln", 4, 2, "A"),
    ("jp-j12-retro-street-clock", 2, 4, "A"),
    ("jp-j12-shoestore-display", 3, 2, "B"),
    ("jp-j12-notice-board-town", 3, 2, "A"),
    ("jp-j12-retro-mailbox-rd", 2, 3, "A"),
    ("jp-j12-folding-awning-str", 4, 2, "A"),
    ("jp-j12-brick-arcade-tile", 3, 2, "C"),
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
        "J12 Showa Shotengai, Dagashiya & Kissaten - Batch j12_b01 (4x QA + 1x | fable-city.json)",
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
    gen_shotengai_arch_lg()
    gen_rolling_shutter_cl()
    gen_lottery_garapon_tb()
    gen_shotengai_flags_ln()
    gen_retro_street_clock()
    gen_shoestore_display()
    gen_notice_board_town()
    gen_retro_mailbox_rd()
    gen_folding_awning_str()
    gen_brick_arcade_tile()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
