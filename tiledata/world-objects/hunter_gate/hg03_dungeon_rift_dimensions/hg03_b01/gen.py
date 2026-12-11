#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b01.

World: hunter_gate
Slug: hg03_dungeon_rift_dimensions / Batch: hg03_b01
Title: 블루 게이트·마정석 수정 동굴 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left key light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_crystal_prism(
    c: Canvas,
    cx_top: float,
    y_top: int,
    cx_bot: float,
    y_bot: int,
    half_w: int,
    tip_h: int,
) -> None:
    """Draw a sharp hexagonal 3/4 faceted glowing cyan-blue mana crystal spire."""
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]

    total_h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / total_h
        cx = cx_top + (cx_bot - cx_top) * t
        if y - y_top < tip_h:
            hw = max(1.0, half_w * ((y - y_top + 1) / max(1, tip_h)))
        else:
            hw = float(half_w)
        lx = int(round(cx - hw))
        rx = int(round(cx + hw))
        ridge_x = int(round(cx - hw * 0.25))
        for x in range(lx, rx + 1):
            if x == lx:
                col = nav[1] if y > y_top + tip_h else gls[4]
            elif x == rx:
                col = nav[0]
            elif y == y_top:
                col = wht[6]
            elif y - y_top < tip_h:
                # 3/4 Pyramid crystal apex facets (bright sunlit top-left cap!)
                if x <= ridge_x:
                    col = wht[6] if (y - y_top) <= 2 else gls[6]
                else:
                    col = tel[4] if x < cx + hw * 0.35 else blu[3]
            else:
                # Vertical prism facets + internal mana core glow toward base
                glow_boost = 1 if (t > 0.65 and abs(x - cx) <= hw * 0.45) else 0
                if x == ridge_x:
                    col = wht[6] if (y - y_top) < total_h * 0.55 else gls[6]
                elif x < ridge_x:
                    col = gls[min(6, 5 + glow_boost)]
                elif x <= cx + hw * 0.35:
                    col = tel[min(5, 4 + glow_boost)] if ((x + y) % 7 != 0) else gls[5]
                else:
                    col = blu[min(5, 2 + glow_boost)]
            c.px(x, y, col)

    # Diagonal internal crystal refraction glint lines
    mid_y = y_top + tip_h + (total_h - tip_h) // 3
    mid_cx = int(round(cx_top + (cx_bot - cx_top) * 0.4))
    c.line(mid_cx - max(1, half_w - 2), mid_y + 2, mid_cx + max(1, half_w - 2), mid_y - 1, wht[6])


# ---------------------------------------------------------------------------
# 1. hg-w03-blu-cry (3x4, 48x64, Class A)
# 거대 발광 청색 마정석 기둥
# ---------------------------------------------------------------------------
def make_blu_cry() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]

    # Ground contact shadow + subtle cyan ambient bounce on cave rock collar
    c.shadow_under(6, 43, 58, 61, kur[0])

    # Fractured Dark Cavern Rock Collar Base (x=5..42, y=47..60)
    for y in range(47, 61):
        span = 15 + min(4, (y - 47) // 2)
        if y >= 58:
            span -= (y - 57) * 3
        lx, rx = 24 - span, 24 + span
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 60:
                c.px(x, y, kur[0])
            elif y <= 50:
                # 3/4 Rock shelf top catching cyan crystal glow
                c.px(x, y, til[3] if abs(x - 24) < 11 else stn[2])
            else:
                c.px(x, y, stn[1] if x < 24 else kur[1])

    # Back secondary crystal spires
    draw_crystal_prism(c, 13, 14, 17, 50, half_w=4, tip_h=6)
    draw_crystal_prism(c, 36, 17, 32, 51, half_w=4, tip_h=6)

    # Towering Center Sovereign Mana Crystal Pillar (y=3..54)
    draw_crystal_prism(c, 23, 3, 24, 54, half_w=6, tip_h=9)

    # Angled Mid-Front Left & Right Splaying Crystal Prisms
    draw_crystal_prism(c, 8, 27, 15, 55, half_w=4, tip_h=5)
    draw_crystal_prism(c, 40, 29, 33, 55, half_w=4, tip_h=5)
    # Small foreground crystal teeth gripping the stone collar (y=42..58)
    draw_crystal_prism(c, 19, 41, 20, 57, half_w=3, tip_h=4)
    draw_crystal_prism(c, 29, 43, 28, 57, half_w=3, tip_h=4)

    # Craggy foreground dark-rock talons locking the crystal cluster into cave floor
    for rx0, rx1, ry0 in ((9, 15, 53), (22, 27, 55), (33, 39, 54)):
        c.rect(rx0, ry0, rx1, 59, kur[1])
        c.hline(rx0, rx1, ry0, til[3])
        c.hline(rx0, rx1, 59, kur[0])
    # Luminous cyan fissure sparks at rock-crystal junction
    c.hline(16, 21, 56, tel[5])
    c.hline(28, 32, 56, gls[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-blu-stg (3x3, 48x48, Class A)
# 수정 석순 군락 바위
# ---------------------------------------------------------------------------
def draw_stalagmite_cone(c: Canvas, cx: int, y_top: int, y_bot: int, base_hw: int) -> None:
    """Draw a stepped 3/4 cavern stalagmite rock spire with top-left cave rim lighting."""
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]

    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        # Natural stepped dripstone bulge
        step_wobble = 0.6 if ((y - y_top) % 5 in (3, 4)) else 0.0
        hw = int(round(1.0 + (base_hw - 1.0) * (t ** 0.82) + step_wobble))
        lx, rx = cx - hw, cx + hw
        is_ledge = ((y - y_top) % 5 == 3)
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == y_bot:
                col = kur[0]
            elif is_ledge and x < cx + hw // 2:
                # 3/4 Stepped dripstone horizontal shelf top highlight
                col = stn[4] if x <= cx else stn[3]
            else:
                rel = (x - lx) / max(1, rx - lx)
                if rel < 0.32:
                    col = flg[3]
                elif rel < 0.65:
                    col = stn[2]
                else:
                    col = stn[0]
            c.px(x, y, col)


def make_blu_stg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 44, 43, 45, kur[0])

    # Three clustered cave stalagmites (left-rear, tall center, right-front)
    draw_stalagmite_cone(c, 13, 14, 42, base_hw=8)
    draw_stalagmite_cone(c, 25, 4, 44, base_hw=11)
    draw_stalagmite_cone(c, 36, 19, 43, base_hw=8)

    # Glowing Blue Mana Veins branching up the stalagmite fissures!
    vein_paths = [
        [(23, 41), (22, 37), (23, 33), (24, 28), (24, 23), (25, 18), (24, 13)],
        [(24, 32), (27, 29), (28, 25), (27, 21)],
        [(12, 38), (13, 33), (12, 28), (13, 23)],
        [(35, 40), (36, 35), (37, 30), (35, 26)],
    ]
    for path in vein_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            c.line(x0, y0, x1, y1, tel[5])
            c.px(x0 + 1, y0, blu[3])
        c.px(path[len(path) // 2][0], path[len(path) // 2][1], wht[6])

    # Small faceted crystal buds sprouting from stalagmite bases
    draw_crystal_prism(c, 17, 33, 18, 43, half_w=2, tip_h=3)
    draw_crystal_prism(c, 30, 34, 29, 44, half_w=2, tip_h=3)
    c.px(17, 34, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-blu-ven (3x2, 48x32, Class C)
# 마광석 맥이 박힌 암석
# ---------------------------------------------------------------------------
def make_blu_ven() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 44, 26, 29, kur[0])

    # Chunky 3/4 Multi-Faceted Dark Slate Cavern Boulder (x=4..43, y=5..27)
    for y in range(5, 28):
        if y <= 8:
            lx, rx = 12 - (y - 5) * 2, 35 + (y - 5) * 2
        elif y <= 22:
            lx, rx = 4 + (1 if y > 18 else 0), 43 - (1 if y < 11 else 0)
        else:
            lx, rx = 5 + (y - 22) * 2, 42 - (y - 22) * 2
        for x in range(lx, rx + 1):
            is_edge = (x in (lx, rx) or y in (5, 27))
            if is_edge:
                c.px(x, y, kur[0])
            elif y <= 14:
                # Broad 3/4 boulder top table plane (sunlit/lantern-lit from top-left)
                c.px(x, y, stn[3] if (x + y < 38) else flg[2])
            elif y == 15:
                # Sharp chiseled rock ridge separating top plane from front cliff face
                c.px(x, y, stn[4] if x < 28 else til[3])
            else:
                # Front fractured slate elevation
                c.px(x, y, stn[1] if x < 22 else (kur[2] if x < 34 else kur[1]))

    # Craggy secondary boulder shoulder on left (x=6..18, y=10..24)
    c.line(16, 14, 19, 24, kur[1])
    c.line(29, 15, 27, 26, kur[0])

    # Rich Luminous Blue Mana-Ore Seams Striping Across Top Plane & Down Front Face!
    seam_bands = [
        [(11, 9), (16, 11), (22, 14), (23, 19), (21, 24)],
        [(24, 8), (29, 11), (34, 15), (33, 21), (35, 25)],
        [(9, 17), (14, 19), (18, 22)],
    ]
    for band in seam_bands:
        for i in range(len(band) - 1):
            x0, y0 = band[i]
            x1, y1 = band[i + 1]
            c.line(x0 - 1, y0, x1 - 1, y1, blu[3])
            c.line(x0, y0, x1, y1, tel[5])
            c.line(x0 + 1, y0, x1 + 1, y1, gls[6])

    # Protruding raw crystal ore nodules erupting from upper-left & right ore pockets
    draw_crystal_prism(c, 15, 4, 17, 14, half_w=2, tip_h=3)
    draw_crystal_prism(c, 31, 6, 30, 15, half_w=2, tip_h=3)
    c.px(22, 15, wht[6])
    c.px(34, 15, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-blu-shd (2x3, 32x48, Class A)
# 부유하는 차원 균열 파편
# ---------------------------------------------------------------------------
def make_blu_shd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]

    c.shadow_under(6, 26, 43, 45, kur[0])

    # Rocky Crater Plinth Base (x=5..26, y=35..44) pulsing with cyan rift light in center
    c.ellipse(15.5, 40, 10.5, 4.5, kur[0])
    c.ellipse(15.5, 39, 9.5, 3.6, stn[2])
    c.ellipse(15.5, 38.5, 6.5, 2.2, blu[2])
    c.ellipse(15.5, 38.5, 4.2, 1.4, tel[5])
    c.hline(14, 17, 38, wht[6])
    # Jagged stone rim teeth ringing the crater
    for rx, ry in ((6, 38), (9, 36), (22, 36), (25, 38), (11, 42), (20, 42)):
        c.rect(rx, ry, rx + 1, ry + 2, til[3] if rx < 16 else kur[2])

    # Hovering Jagged Cyan Dimensional Shard floating mid-air (x=9..22, y=3..30)
    # Diamond bipyramid silhouette widest at y=15 (half_w=6)
    for y in range(3, 31):
        if y <= 15:
            hw = max(0, int(round(6.0 * (y - 3) / 12.0)))
        else:
            hw = max(0, int(round(6.0 * (30 - y) / 15.0)))
        lx, rx = 15 - hw, 16 + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (3, 30):
                col = nav[1] if x == rx else blu[4]
            elif y <= 15:
                # Upper 3/4 sunlit faceted pyramid half
                if x < 15:
                    col = wht[6] if (x >= 13 and y >= 9) else gls[6]
                elif x == 15:
                    col = wht[6]
                else:
                    col = tel[4] if x <= 18 else blu[3]
            else:
                # Lower tapered shard half
                if x < 15:
                    col = tel[5]
                elif x == 15:
                    col = gls[6]
                else:
                    col = blu[3] if y < 23 else nav[2]
            c.px(x, y, col)

    # Dimensional rift lightning/crack seam inside shard core + 4 orbiting levitating shard motes
    c.line(13, 12, 17, 16, wht[6])
    c.line(17, 16, 14, 21, wht[6])
    for mx, my in ((5, 13), (25, 10), (6, 25), (25, 23)):
        c.rect(mx, my, mx + 1, my + 2, tel[5])
        c.px(mx, my, wht[6])
        c.px(mx + 1, my + 2, blu[3])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-blu-brg (4x2, 64x32, Class B)
# 수정 다리 석판 통로
# ---------------------------------------------------------------------------
def make_blu_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]

    # Ground abutment shadows under left & right bridge piers
    c.shadow_under(2, 16, 27, 29, kur[0])
    c.shadow_under(48, 62, 27, 29, kur[0])

    # Walkable 3/4 Natural Blue-Veined Cavern Stone Bridge Slab (x=1..62, top deck y=6..17, arch front y=18..28)
    for x in range(1, 63):
        # Gentle natural stone waist narrowing slightly in center of top deck
        dx_mid = abs(x - 31.5) / 30.5
        y_top = 6 + (1 if 0.25 < dx_mid < 0.75 else 0)
        y_deck_bot = 17
        # Underside natural cavern arch opening spanning x=15..48 (rises up to y=22 in center)
        if 15 <= x <= 48:
            arch_t = 1.0 - ((x - 31.5) / 17.5) ** 2
            y_arch_bot = 27 - int(round(arch_t * 6.0))
        else:
            y_arch_bot = 28

        # Fill 3/4 Top Walkway Deck Plane (calm walkable slate flagstone tones)
        for y in range(y_top, y_deck_bot + 1):
            if y == y_top or x in (1, 62):
                col = kur[1]
            elif y == y_top + 1:
                col = stn[3]  # subtle far-rim bevel
            elif y == y_deck_bot:
                col = til[4]  # crisp 3/4 front stone slab lip!
            else:
                grain = ((x // 4) * 3 + (y // 2) * 5) % 6
                col = flg[2] if grain < 3 else (stn[2] if grain < 5 else til[2])
            c.px(x, y, col)

        # Fill Front Chiseled Arch Thickness & Stalactite Under-Ribs
        for y in range(y_deck_bot + 1, y_arch_bot + 1):
            if y == y_arch_bot or x in (1, 62):
                col = kur[0]
            elif y == y_deck_bot + 1:
                col = kur[1]
            else:
                col = stn[1] if x < 30 else kur[2]
            c.px(x, y, col)

    # Luminous Blue Mana-Crystal Veins running organically across stone bridge slab & arch edge
    c.line(8, 11, 21, 13, tel[4])
    c.line(21, 13, 35, 11, gls[5])
    c.line(35, 11, 52, 13, tel[4])
    c.line(24, 13, 28, 16, blu[4])
    c.line(39, 12, 43, 15, blu[4])
    # Small glowing blue crystal clusters anchoring the bridge abutments on corners
    for cx_pt, cy_pt in ((6, 7), (56, 7), (11, 20), (52, 20)):
        c.rect(cx_pt, cy_pt, cx_pt + 2, cy_pt + 2, tel[4])
        c.px(cx_pt, cy_pt, gls[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-blu-crt (3x2, 48x32, Class C)
# 버려진 채굴단 장비 상자
# ---------------------------------------------------------------------------
def make_blu_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]
    stn = R["stone"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]

    c.shadow_under(5, 44, 26, 29, kur[0])

    # Modern Guild Heavy Pelican Supply Crate (x=5..39, y=6..27)
    # 3/4 Ribbed Lid Top Plane (y=6..13)
    c.outline_rect(5, 6, 39, 27, kur[0])
    for y in range(7, 14):
        c.hline(6, 38, y, nav[3] if y <= 10 else nav[2])
    # Lid structural ribs + cave grit dust speckles on right half
    for rx in (11, 18, 26, 33):
        c.vline(rx, 7, 12, stl[4])
        c.vline(rx + 1, 7, 12, nav[1])
    for gx, gy in ((28, 8), (30, 9), (34, 8), (35, 10), (31, 11), (14, 8)):
        c.px(gx, gy, stn[3])

    # Orange high-vis reinforced bumper corners on crate
    for cx0, cx1 in ((5, 8), (36, 39)):
        c.rect(cx0, 6, cx1, 8, org[4])
        c.rect(cx0, 25, cx1, 27, org[3])
    c.hline(6, 38, 14, stl[4])  # steel lid rim seal

    # Crate Front Elevation (y=15..26) with Guild Stencil & Latches
    c.rect(6, 15, 38, 26, nav[1])
    c.vline(6, 15, 25, nav[3])
    for lx in (12, 31):
        c.rect(lx, 14, lx + 2, 17, stl[5])
    # Faded white/orange mining guild emblem plate in center (x=18..26, y=18..22)
    c.rect(18, 18, 26, 22, stl[2])
    c.hline(19, 25, 19, org[4])
    c.hline(19, 24, 21, wht[5])
    # Cave grit & rubble settled along lower right front base
    c.rect(29, 24, 38, 26, stn[2])
    c.hline(31, 37, 25, stn[1])

    # Diagonal Monster-Claw Crack Splitting Lid & Front — leaking glowing cyan mana-vial light!
    crack_pts = [(19, 8), (20, 10), (21, 12), (22, 14), (23, 16), (24, 19), (25, 22)]
    for cx_p, cy_p in crack_pts:
        c.px(cx_p - 1, cy_p, kur[0])
        c.px(cx_p, cy_p, tel[5])
        c.px(cx_p + 1, cy_p, gls[6])
    c.px(22, 14, wht[6])

    # Small wild blue dungeon crystal cluster sprouting right beside the abandoned crate (x=38..44, y=18..27)
    draw_crystal_prism(c, 42, 17, 41, 27, half_w=2, tip_h=3)
    c.rect(38, 24, 43, 27, stn[1])
    c.px(39, 24, til_hi := R["tile"][3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-blu-lnt (1x3, 16x48, Class A)
# 동굴 탐사 마력 랜턴 말뚝
# ---------------------------------------------------------------------------
def make_blu_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stn = R["stone"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    wht = R["white"]

    c.shadow_under(3, 14, 44, 46, kur[0])

    # Craggy Cave Rock Mound + Mini Blue Crystal Shard at Base (x=2..13, y=37..45)
    c.ellipse(7.5, 42, 5.5, 3.2, kur[0])
    c.ellipse(7.5, 41, 4.5, 2.5, stn[2])
    c.hline(5, 9, 39, R["tile"][3])  # cyan lantern bounce light on rock top!
    # Tiny crystal tooth beside stake base
    c.vline(11, 38, 42, tel[4])
    c.px(11, 37, gls[6])
    c.px(12, 40, blu[3])

    # Driven Heavy Steel Piton Stake & Shepherd Hook Arm (x=4..12, y=5..41)
    c.vline(5, 7, 41, stl[5])
    c.vline(6, 7, 41, kur[1])
    c.vline(4, 8, 40, kur[0])
    # Angled piton hammer-head & top hook arm extending right to x=10
    c.rect(3, 5, 6, 7, stl[4])
    c.px(4, 5, wht[6])
    c.hline(6, 11, 6, stl[5])
    c.hline(6, 11, 7, kur[1])
    c.line(6, 11, 9, 8, stl[3])  # diagonal gusset brace
    c.vline(10, 8, 11, stl[4])   # hanging ring

    # Hanging Modern Hunter Portable Cyan Mana Raid Lantern (x=7..13, y=11..24)
    # 3/4 Lantern top cap & bail handle
    c.outline_rect(7, 11, 13, 23, kur[0])
    c.hline(8, 12, 12, stl[5])
    c.px(8, 12, org[4])  # power toggle indicator
    # Intense Glowing Cyan Mana Core Cylinder behind protective steel cage bars
    for y in range(13, 21):
        c.hline(8, 12, y, tel[5] if y in (15, 16, 17) else gls[5])
    c.rect(9, 15, 11, 18, wht[6])  # dazzling white-cyan plasma core!
    # Protective vertical dark-steel cage guard bar
    c.vline(10, 13, 20, stl[2])
    c.px(10, 16, gls[6])
    # Heavy rubberized lantern base cap
    c.hline(8, 12, 21, stl[4])
    c.hline(8, 12, 22, kur[2])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-blu-geo (3x2, 48x32, Class B)
# 쪼개진 거대 마정석 정동
# ---------------------------------------------------------------------------
def make_blu_geo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]

    c.shadow_under(5, 44, 26, 29, kur[0])

    # --- Left-Rear Larger Split Geode Hemisphere tilted toward viewer in 3/4 (cx=17, cy=15) ---
    # Outer rough dark basalt rock rind
    c.ellipse(16, 15, 12.5, 10.5, kur[0])
    c.ellipse(16, 15, 11.4, 9.4, stn[1])
    c.ellipse(15, 13, 9.5, 7.5, stn[3])  # top-left rock dome highlight
    # Fractured flat cut face of left geode half angled toward front-right (cx=18, cy=16)
    c.ellipse(18, 16, 9.2, 7.8, nav[1])
    c.ellipse(18, 16, 8.3, 6.9, gls[5])  # pale agate-cyan crystal wall rim
    c.ellipse(18, 16, 6.8, 5.5, blu[2])  # deep sapphire hollow crystal pocket
    c.ellipse(18, 16, 4.8, 3.8, blu[1])
    # Dazzling inward-pointing drusy cyan crystal teeth lining the hollow cavity!
    teeth_left = [
        (13, 13), (15, 11), (18, 11), (21, 12), (23, 15),
        (22, 18), (19, 20), (15, 20), (13, 17), (17, 15), (19, 16),
    ]
    for tx, ty in teeth_left:
        c.rect(tx, ty, tx + 1, ty + 1, tel[5])
        c.px(tx, ty, wht[6])

    # --- Right-Front Smaller Cracked-Off Geode Wedge resting open face-up (cx=35, cy=20) ---
    c.ellipse(35, 21, 8.8, 6.2, kur[0])
    c.ellipse(35, 21, 7.8, 5.2, stn[1])
    # Upward-facing 3/4 crystal bowl interior of fallen wedge
    c.ellipse(35, 19, 7.2, 4.4, nav[2])
    c.ellipse(35, 19, 6.2, 3.5, gls[5])
    c.ellipse(35, 19, 4.4, 2.3, tel[4])
    for tx, ty in ((31, 18), (34, 17), (37, 18), (39, 19), (35, 20)):
        c.px(tx, ty, wht[6])
        c.px(tx + 1, ty, tel[5])

    # Scattered sparkling crystal chips between the split halves
    for sx, sy in ((25, 25), (27, 26), (29, 24)):
        c.px(sx, sy, gls[6])
        c.px(sx + 1, sy, blu[3])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-blu-bon (3x2, 48x32, Class C)
# 수정 결정에 갇힌 유골
# ---------------------------------------------------------------------------
def make_blu_bon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    kin = R["kinari"]
    crm = R["cream"]
    wht = R["white"]
    stl = R["steel"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]

    c.shadow_under(5, 43, 25, 28, kur[0])

    # Dark cavern stone bed beneath remains (x=5..42, y=15..27)
    c.ellipse(23.5, 21.5, 18.5, 6.0, kur[0])
    c.ellipse(23.5, 21.0, 17.2, 5.0, stn[1])

    # Dented Modern Hunter Tactical Chestplate & Pauldron in center (x=16..29, y=14..24)
    c.outline_rect(16, 14, 28, 23, kur[0])
    c.rect(17, 15, 27, 18, nav[3])
    c.hline(17, 26, 15, stl[5])
    c.rect(17, 19, 27, 22, nav[1])
    # Exposed weathered ivory ribcage arches emerging inside cracked armor
    for rx in (19, 22, 25):
        c.vline(rx, 16, 21, kin[4])
        c.px(rx, 16, crm[6])

    # Weathered Skull resting on left-front in 3/4 view (x=8..15, y=15..23)
    c.outline_rect(8, 15, 15, 22, kur[0])
    c.rect(9, 16, 14, 20, kin[4])
    c.hline(9, 13, 16, crm[6])  # sunlit cranium top
    # Dark eye sockets & nasal hollow
    c.px(10, 19, kur[0])
    c.px(13, 19, kur[0])
    c.px(11, 20, stn[1])
    c.hline(10, 13, 21, kin[3])  # teeth/jawline
    # Outstretched skeletal forearm bone reaching toward snapped hunter blade on right
    c.line(28, 22, 34, 24, kin[4])
    c.line(28, 21, 33, 23, crm[5])
    # Broken tactical sword hilt & snapped blade on right (x=34..42, y=19..24)
    c.line(35, 22, 41, 20, stl[5])
    c.line(35, 23, 41, 21, stl[2])
    c.vline(35, 20, 24, stl[4])  # crossguard

    # Jagged Glowing Blue Mana Crystals Erupting Through & Encrusting the Armor & Bones!
    draw_crystal_prism(c, 24, 4, 25, 20, half_w=3, tip_h=5)
    draw_crystal_prism(c, 30, 7, 29, 22, half_w=3, tip_h=4)
    draw_crystal_prism(c, 19, 8, 20, 18, half_w=2, tip_h=3)
    # Translucent frost-crystal crust glazing over right shoulder & skull temple
    c.rect(13, 14, 15, 16, tel[4])
    c.px(14, 14, wht[6])
    c.rect(26, 18, 31, 21, gls[5])
    c.px(27, 19, tel[5])
    c.px(29, 20, blu[3])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-blu-dst (3x2, 48x32, Class D, decal=true)
# 빛나는 마력 수정 바닥 가루
# ---------------------------------------------------------------------------
def make_blu_dst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]

    # Walkable low-contrast cavern slate dust & shimmering mana-grit patch (organic multi-lobe patch)
    lobes = [
        (22.0, 16.0, 16.5, 9.5),
        (13.0, 18.0, 8.5, 5.5),
        (34.0, 14.0, 9.0, 6.0),
    ]
    for y in range(4, 28):
        for x in range(4, 44):
            d_min = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in lobes)
            if d_min > 1.0:
                continue
            if d_min > 0.72:
                c.px(x, y, tar[1])
            elif d_min > 0.38:
                c.px(x, y, til[1] if (x + y) % 3 == 0 else tar[2])
            else:
                c.px(x, y, til[2] if (x * 3 + y) % 4 != 0 else gls[2])

    # Flat scattered 2-3px shimmering cyan crystal splinters & mana-dust flecks
    shards = [
        (11, 17, gls[5], tel[3]),
        (16, 13, tel[4], blu[3]),
        (20, 18, gls[6], tel[4]),
        (24, 14, tel[5], gls[4]),
        (28, 19, gls[5], blu[3]),
        (33, 13, tel[4], gls[3]),
        (36, 16, gls[5], til[3]),
        (18, 21, tel[3], til[3]),
    ]
    for sx, sy, hi, lo in shards:
        c.px(sx, sy, hi)
        c.px(sx + 1, sy, lo)
        c.px(sx, sy + 1, til[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-blu-cry", 3, 4, "Class A", make_blu_cry),
    ("hg-w03-blu-stg", 3, 3, "Class A", make_blu_stg),
    ("hg-w03-blu-ven", 3, 2, "Class C", make_blu_ven),
    ("hg-w03-blu-shd", 2, 3, "Class A", make_blu_shd),
    ("hg-w03-blu-brg", 4, 2, "Class B", make_blu_brg),
    ("hg-w03-blu-crt", 3, 2, "Class C", make_blu_crt),
    ("hg-w03-blu-lnt", 1, 3, "Class A", make_blu_lnt),
    ("hg-w03-blu-geo", 3, 2, "Class B", make_blu_geo),
    ("hg-w03-blu-bon", 3, 2, "Class C", make_blu_bon),
    ("hg-w03-blu-dst", 3, 2, "Class D (decal)", make_blu_dst),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 318
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b01 Blue Gate Mana Crystal Cave (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
