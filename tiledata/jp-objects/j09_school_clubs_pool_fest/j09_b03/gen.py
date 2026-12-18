#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b03
(과학부·화학실·천문부·컴퓨터부 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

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
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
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
# 1. jp-j09-science-lab-bench (64x32, 4x2, Class B)
# 과학실 검은 내산 실험대 (무광 검은 실험대·중앙 황동 수도꼭지와 가스콕·유리 비커·아래 원목 스툴 4개, NO people!)
# ==============================================================================
def gen_science_lab_bench() -> None:
    c = Canvas(64, 32)
    kr = P["kuro"]
    asph = P["asphalt"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    ora = P["orange"]
    sl = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow across 64px bench footprint
    c.shadow_rect(3, 25, 61, 29, pv[0], pv[1])

    # --- 1. Wooden Under-Structure & Central Plumbing Cabinet (x=4..59, y=17..28) ---
    # Recessed back wooden legs (3/4 depth offset)
    for lx in (8, 53):
        c.fill_rect(lx, 18, lx + 2, 25, dw[0])
        c.vline(lx + 1, 18, 24, wd[1])

    # Central utility plumbing cabinet pillar (x=28..35, y=17..27)
    c.fill_rect(28, 17, 35, 27, dw[1])
    for y in range(18, 27):
        for x in range(29, 35):
            c.set(x, y, cd[3] if x < 32 else wd[3])
    c.stroke_rect(29, 19, 34, 25, wd[1])
    c.set(33, 22, yl[4])  # small brass cabinet catch

    # Wooden front apron & drawer rail beneath matte-black slab (x=5..58, y=17..19)
    c.fill_rect(5, 17, 58, 19, dw[1])
    c.hline(6, 27, 18, cd[3])
    c.hline(36, 57, 18, wd[3])
    # Small electrical outlet plates on front wooden apron
    c.fill_rect(16, 18, 18, 19, sl[5])
    c.set(17, 18, kr[1])
    c.fill_rect(45, 18, 47, 19, sl[5])
    c.set(46, 18, kr[1])

    # Front outer wooden corner legs (x=4..6 and x=57..59, y=17..28)
    for lx in (4, 57):
        c.fill_rect(lx, 17, lx + 2, 28, dw[0])
        c.vline(lx + 1, 18, 27, cd[4] if lx == 4 else wd[3])
        c.hline(lx, lx + 2, 27, kr[1])  # black rubber chemical-resistant leg boot

    # --- 2. Four Round Wooden Lab Stools Tucked Under Open Bays (NO people!) ---
    for sx in (12, 22, 41, 51):
        # Stool shadow
        c.hline(sx - 3, sx + 3, 29, pv[0])
        # Rear stool leg (recessed)
        c.vline(sx, 23, 27, dw[1])
        # Splayed front left & right wooden stool legs
        c.line(sx - 2, 23, sx - 3, 28, dw[0])
        c.line(sx - 1, 23, sx - 2, 28, cd[3])
        c.line(sx + 2, 23, sx + 3, 28, dw[0])
        c.line(sx + 1, 23, sx + 2, 28, wd[3])
        # Horizontal foot-ring brace between stool legs
        c.hline(sx - 2, sx + 2, 26, wd[2])
        # Round 3/4 elliptical wooden stool seat cap (y=20..23)
        c.fill_rect(sx - 3, 21, sx + 3, 22, dw[1])
        c.hline(sx - 2, sx + 2, 20, dw[1])
        c.hline(sx - 2, sx + 2, 21, cd[5])
        c.set(sx - 1, 21, cd[6])  # top-left wood seat gleam
        c.hline(sx - 2, sx + 2, 22, cd[4])
        c.hline(sx - 2, sx + 2, 23, dw[0])

    # --- 3. Wide Matte-Black Acid-Resistant Tabletop (x=3..60, y=8..16, Class B 7px top) ---
    _draw_top_plane(c, 3, 8, 60, 16, kr[0], kr[1], asph[2], kr[3], kr[4], kr[0], grain=False)
    # Subtle matte sheen highlight near left-front top edge
    c.hline(5, 25, 14, kr[3])

    # --- 4. Central Sunken Utility Sink, Dual Brass Swan-Neck Taps & Gas Cocks ---
    # Sunken dark ceramic lab sink basin (x=27..36, y=9..14)
    c.fill_rect(27, 9, 36, 14, kr[0])
    c.hline(28, 35, 10, kr[2])   # inner back wall of sink trough
    c.fill_rect(28, 11, 35, 13, asph[0])
    c.set(31, 12, sl[4])         # stainless drain strainer
    c.hline(27, 36, 14, kr[4])   # sink front rim bevel

    # Left & Right Tall Brass Gooseneck Lab Water Taps (x=28..30 and x=33..35, y=3..10)
    for tx, dir_x in ((29, 1), (34, -1)):
        # Vertical brass riser pipe
        c.vline(tx, 4, 9, yl[3])
        c.vline(tx - 1 if dir_x == 1 else tx + 1, 5, 9, ora[1])
        c.set(tx, 5, yl[5])
        # High arched swan-neck spout curving inward over sink
        c.hline(min(tx, tx + dir_x * 2), max(tx, tx + dir_x * 2), 3, yl[4])
        c.set(tx + dir_x, 3, yl[5])
        c.set(tx + dir_x * 2, 4, yl[3])
        c.set(tx + dir_x * 2, 5, ora[2])  # downward nozzle tip
        # Cross-handle brass tap valve at base
        c.hline(tx - 1, tx + 1, 8, yl[5])
        c.set(tx, 9, ora[3])

    # Twin Dual-Nozzle Yellow/Brass Bunsen Gas Cocks (x=23..25 and x=38..40, y=7..11)
    for gx in (24, 39):
        c.fill_rect(gx - 1, 9, gx + 1, 11, ora[1])
        c.set(gx, 9, yl[4])
        c.hline(gx - 1, gx + 1, 7, yl[5])  # bright yellow safety gas T-valve lever
        c.set(gx, 8, yl[3])
        c.set(gx - 2, 10, sl[5])           # angled hose barb nozzle

    # --- 5. Glass Beakers, Flasks & Lab Props on Left & Right Workspaces ---
    # Far-left open white lab manual / data sheet (x=6..12, y=10..13)
    c.fill_rect(6, 10, 12, 13, wh[5])
    c.hline(7, 8, 10, wh[6])
    c.vline(9, 10, 13, wh[2])    # center spine crease
    c.hline(7, 8, 11, bl[3])
    c.hline(10, 11, 11, kr[3])
    c.hline(10, 11, 12, rd[3])

    # Left Glass Beaker with Glowing Cyan Copper-Sulfate Solution (x=14..18, y=7..13)
    c.fill_rect(14, 7, 18, 13, gl[1])
    c.hline(14, 18, 7, gl[6])    # 3/4 glass beaker rim
    c.hline(15, 17, 8, gl[3])
    c.fill_rect(15, 9, 17, 12, tl[4])
    c.vline(15, 8, 12, tl[5])    # bright cyan highlight
    c.set(15, 7, wh[6])
    c.hline(15, 17, 13, gl[5])

    # Smaller Amber Erlenmeyer Flask beside beaker (x=19..22, y=8..13)
    c.hline(20, 21, 8, gl[6])
    c.fill_rect(20, 9, 21, 10, gl[3])
    c.fill_rect(19, 11, 22, 13, ora[2])
    c.hline(20, 21, 11, yl[4])
    c.set(20, 12, ora[4])
    c.set(19, 11, wh[6])

    # Right Test-Tube Stand with Red/Green/Blue Tubes (x=43..50, y=7..13)
    c.fill_rect(43, 10, 50, 13, dw[1])
    c.hline(43, 50, 10, cd[5])
    c.hline(43, 50, 13, cd[4])
    for tx, col_hi, col_md in ((44, rd[5], rd[3]), (46, gr[5], gr[3]), (48, bl[5], bl[3])):
        c.set(tx, 7, wh[6])
        c.set(tx, 8, gl[5])
        c.set(tx, 9, col_hi)
        c.set(tx, 11, col_hi)
        c.set(tx, 12, col_md)

    # Far-right Clear Graduated Cylinder & Blue Squeeze Wash Bottle (x=52..58, y=6..13)
    # Tall graduated cylinder (x=52..54, y=6..13)
    c.hline(52, 54, 13, gl[5])
    c.vline(52, 6, 12, gl[5])
    c.vline(53, 6, 12, gl[6])
    c.vline(54, 6, 12, gl[2])
    c.vline(53, 9, 12, bl[4])
    c.set(53, 6, wh[6])
    # Wash bottle with curved nozzle (x=56..58, y=8..13)
    c.fill_rect(56, 9, 58, 13, wh[5])
    c.vline(56, 9, 13, wh[6])
    c.hline(56, 58, 9, bl[4])    # blue screw cap
    c.set(57, 8, gl[6])
    c.set(56, 7, gl[6])          # angled squirt straw

    c.save("jp-j09-science-lab-bench")


# ==============================================================================
# 2. jp-j09-chemistry-flask-set (48x32, 3x2, Class B)
# 화학 실험 기구와 플라스크 (푸른 불꽃 알코올램프 위 가열 삼각플라스크·스탠드·빨강/파랑/에메랄드 용액 시험관대)
# ==============================================================================
def gen_chemistry_flask_set() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    asph = P["asphalt"]
    sl = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    gl = P["glass"]
    wh = P["white"]
    bl = P["blue"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    ora = P["orange"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_oval(23.5, 27.5, 20.5, 3.3, pv[0], pv[1])

    # --- 1. Lab Table / Counter Base (x=3..44, y=13..28, Class B) ---
    # Recessed rear legs
    for lx in (8, 37):
        c.fill_rect(lx, 21, lx + 2, 26, dw[0])
        c.vline(lx + 1, 21, 25, wd[1])

    # Front wooden frame & two shallow drawers (x=5..42, y=21..28)
    for lx in (4, 41):
        c.fill_rect(lx, 21, lx + 2, 28, dw[0])
        c.vline(lx + 1, 21, 27, cd[4] if lx == 4 else wd[3])

    c.fill_rect(6, 21, 41, 24, dw[1])
    # Left & right drawer panels
    for dx1, dx2 in ((8, 22), (25, 39)):
        c.fill_rect(dx1, 21, dx2, 23, cd[3])
        c.hline(dx1, dx2, 21, wd[2])
        c.hline((dx1 + dx2) // 2 - 1, (dx1 + dx2) // 2 + 1, 22, sl[5])  # silver drawer pull

    # Matte dark-slate chemical counter top (x=3..44, y=13..20: 6px top plane y=13..18)
    _draw_top_plane(c, 3, 13, 44, 20, kr[0], kr[1], asph[2], kr[3], kr[4], kr[0], grain=False)

    # --- 2. Retort Ring Stand, Blue-Flame Alcohol Lamp & Boiling Erlenmeyer Flask ---
    # Heavy cast-iron rectangular retort base on counter (x=6..15, y=15..18)
    c.fill_rect(6, 15, 15, 18, kr[0])
    c.hline(7, 14, 15, sl[3])
    c.hline(7, 14, 16, sl[4])
    c.hline(7, 14, 17, kr[2])

    # Tall vertical steel support rod (x=8..9, y=2..16)
    c.vline(8, 2, 16, sl[6])
    c.vline(9, 2, 16, sl[2])
    c.set(8, 2, wh[6])

    # Squat Glass Alcohol Lamp sitting on counter right of rod (x=14..20, y=14..18)
    c.hline(14, 20, 18, kr[0])
    # Faceted clear glass fuel reservoir filled with pale blue/clear alcohol
    c.fill_rect(14, 15, 20, 17, gl[3])
    c.hline(15, 19, 15, gl[6])
    c.fill_rect(15, 16, 19, 17, gl[5])
    c.set(15, 16, wh[6])
    # Brass wick holder collar (x=16..18, y=14)
    c.hline(16, 18, 14, yl[4])
    c.set(17, 14, yl[5])

    # Glowing Blue Alcohol Flame heating the wire gauze above (x=16..18, y=11..13)
    c.hline(16, 18, 13, bl[4])
    c.set(17, 13, wh[6])         # white-hot inner flame core
    c.hline(16, 18, 12, bl[5])
    c.set(17, 12, tl[5])         # bright cyan-blue flame tongue
    c.set(17, 11, bl[4])

    # Iron Support Ring & White Ceramic-Center Wire Gauze (x=10..22, y=10..11)
    c.fill_rect(7, 10, 10, 11, kr[1])   # lower ring boss clamp on vertical rod
    c.set(7, 10, yl[4])                 # brass thumbscrew
    c.hline(10, 22, 11, sl[2])          # iron ring
    c.hline(13, 21, 10, wh[5])          # white ceramic heat-diffuser gauze mat
    c.set(14, 10, wh[6])
    c.set(20, 10, sl[4])

    # Upper Utility Buret/Flask Clamp Arm (x=7..18, y=5..6)
    c.fill_rect(7, 5, 10, 6, kr[1])
    c.set(7, 5, yl[4])                  # brass thumbscrew
    c.hline(10, 15, 5, sl[5])
    c.hline(10, 15, 6, sl[2])

    # Conical Boiling Erlenmeyer Flask Clamped Above Gauze (x=13..21, y=3..9)
    # Flask lip & narrow neck (x=16..18, y=3..6)
    c.hline(16, 18, 3, wh[6])           # flared glass rim
    c.fill_rect(16, 4, 18, 6, gl[2])
    c.vline(16, 4, 6, gl[6])
    # Rubber-coated metal clamp jaws gripping neck at y=5..6
    c.set(15, 5, kr[1])
    c.set(19, 5, kr[1])
    c.hline(16, 18, 5, sl[4])
    # Sloped conical glass shoulders & boiling emerald-cyan solution (y=7..9)
    # y=7: x=15..19
    c.set(15, 7, wh[6])
    c.hline(16, 18, 7, gl[4])
    c.set(19, 7, gl[1])
    # y=8: x=14..20 (liquid meniscus + boiling bubbles!)
    c.set(14, 8, gl[6])
    c.hline(15, 19, 8, tl[5])
    c.set(16, 8, wh[6])                 # boiling bubble
    c.set(18, 8, wh[6])                 # boiling bubble
    c.set(20, 8, gl[1])
    # y=9: wide conical flask base x=13..21
    c.set(13, 9, gl[6])
    c.hline(14, 20, 9, tl[4])
    c.set(15, 9, tl[5])
    c.set(17, 9, wh[6])                 # rising bottom bubble
    c.set(21, 9, tl[1])
    # Tiny rising white steam wisps above flask mouth (y=1..2)
    c.set(17, 1, gl[6])
    c.set(18, 2, wh[6])

    # --- 3. Two-Tier Wooden Test-Tube Rack with Red, Blue & Emerald Solutions (x=25..38, y=6..17) ---
    # Rack shadow on dark slate top
    c.hline(25, 38, 17, kr[0])
    # Wooden end uprights (x=25..26 and x=37..38, y=10..17)
    c.fill_rect(25, 10, 26, 17, dw[1])
    c.vline(25, 10, 16, cd[5])
    c.fill_rect(37, 10, 38, 17, dw[1])
    c.vline(37, 10, 16, wd[3])
    # Bottom wooden base rail (y=16..17) & upper 3/4 perforated guide bar (y=10..11)
    c.hline(25, 38, 16, cd[4])
    c.hline(25, 38, 10, cd[5])
    c.hline(25, 38, 11, wd[2])

    # Three vivid glass test tubes + fourth amber tube (x=27..28, 30..31, 33..34, 35..36)
    tubes = [
        (27, rd[5], rd[3], rd[1]),   # Crimson-Red solution
        (30, bl[5], bl[3], bl[1]),   # Cobalt-Blue solution
        (33, gr[5], gr[3], gr[1]),   # Emerald-Green solution
        (35, yl[5], ora[4], ora[2]), # Golden-Amber solution
    ]
    for tx, hi_c, md_c, dk_c in tubes:
        # Top glass lip at y=6
        c.set(tx, 6, wh[6])
        c.set(tx + 1, 6, gl[5])
        # Upper clear glass tube wall above liquid (y=7..8)
        c.vline(tx, 7, 8, gl[6])
        c.vline(tx + 1, 7, 8, gl[2])
        # Colored chemical solution inside tube (y=9..15, passing through rack bar at y=10..11)
        for ty in range(9, 16):
            if ty in (10, 11):
                continue
            c.set(tx, ty, hi_c)
            c.set(tx + 1, ty, md_c if ty < 15 else dk_c)
        c.set(tx, 9, wh[6])  # bright liquid meniscus glint

    # --- 4. Small Stoppered Reagent Bottle & Goggles/Dropper on Right (x=40..43, y=10..17) ---
    c.hline(40, 43, 17, kr[0])
    c.hline(41, 42, 10, gl[6])          # glass stopper
    c.hline(41, 42, 11, wd[2])          # ground neck
    c.fill_rect(40, 12, 43, 16, ora[2]) # amber reagent bottle
    c.vline(40, 12, 16, ora[4])
    c.fill_rect(41, 13, 42, 15, wh[5])  # tiny white chemical formula label
    c.set(41, 14, rd[3])

    c.save("jp-j09-chemistry-flask-set")


# ==============================================================================
# 3. jp-j09-microscope-table (48x32, 3x2, Class B)
# 생물실 광학 현미경 세트 (검정·은색 광학 현미경 2대·나무 프레파라트 표본함·관찰 일지)
# ==============================================================================
def gen_microscope_table() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_oval(23.5, 27.5, 20.5, 3.2, pv[0], pv[1])

    # --- 1. Warm Oak Biology Lab Desk (x=3..44, y=12..28, Class B) ---
    # Recessed back legs (3/4 depth offset)
    for lx in (8, 37):
        c.fill_rect(lx, 20, lx + 2, 25, dw[0])
        c.vline(lx + 1, 20, 24, wd[1])

    # Front corner legs (x=4..6 and x=41..43, y=20..28)
    for lx in (4, 41):
        c.fill_rect(lx, 20, lx + 2, 28, dw[0])
        c.vline(lx + 1, 20, 27, cd[4] if lx == 4 else wd[3])

    # Front wooden apron with open specimen book cubby (x=6..41, y=20..22)
    c.fill_rect(6, 20, 41, 22, dw[1])
    c.hline(7, 22, 21, cd[3])
    c.hline(25, 40, 21, wd[3])
    c.set(14, 21, yl[4])
    c.set(32, 21, yl[4])

    # 3/4 Orthographic Wooden Tabletop (x=3..44, y=12..19: 6px top plane y=12..17)
    _draw_top_plane(c, 3, 12, 44, 19, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # --- 2. Helper to Draw Crisp Black-and-Silver Compound Optical Microscope ---
    def draw_microscope(mx: int, specimen_col: RGBA) -> None:
        # Contact shadow on tabletop
        c.hline(mx, mx + 7, 16, wd[2])
        # Heavy horseshoe/rectangular black metal base (mx..mx+6, y=14..16)
        c.fill_rect(mx, 14, mx + 6, 16, kr[0])
        c.hline(mx + 1, mx + 5, 14, kr[3])
        c.hline(mx + 1, mx + 5, 15, kr[2])
        # Sub-stage silver condenser mirror / illuminator lens in center of base
        c.fill_rect(mx + 3, 13, mx + 4, 14, sl[5])
        c.set(mx + 3, 13, wh[6])

        # Curved dark cast-iron C-arm on left side (mx..mx+2, y=7..14)
        c.fill_rect(mx, 8, mx + 1, 13, kr[1])
        c.vline(mx, 8, 13, kr[3])
        c.set(mx + 1, 7, kr[2])
        c.set(mx + 2, 7, kr[1])
        # Silver coarse & fine coaxial focus knob wheel on C-arm!
        c.fill_rect(mx - 1, 10, mx, 11, sl[5])
        c.set(mx - 1, 10, wh[6])

        # Flat horizontal black mechanical specimen stage (mx+1..mx+7, y=10..11)
        c.hline(mx + 1, mx + 7, 10, kr[3])
        c.hline(mx + 1, mx + 7, 11, kr[0])
        # Glass microscope slide clipped on stage with stained specimen dot!
        c.hline(mx + 2, mx + 6, 10, gl[6])
        c.set(mx + 4, 10, specimen_col)

        # Revolving silver objective turret & 3 chrome objective lenses (mx+3..mx+5, y=7..9)
        c.hline(mx + 3, mx + 5, 7, sl[5])
        c.set(mx + 3, 8, sl[6])
        c.set(mx + 4, 8, wh[6])
        c.set(mx + 5, 8, sl[3])
        c.set(mx + 4, 9, sl[5])  # active objective lens pointing at slide

        # Silver body head & angled black/silver ocular eyepiece tube (mx+2..mx+6, y=2..6)
        c.fill_rect(mx + 2, 5, mx + 5, 6, cw[4])
        c.set(mx + 2, 5, wh[6])
        c.set(mx + 5, 6, sl[3])
        # Angled ocular barrel extending up-right (y=2..4)
        c.set(mx + 4, 4, sl[5])
        c.set(mx + 5, 4, sl[3])
        c.set(mx + 5, 3, kr[2])
        c.set(mx + 6, 3, kr[1])
        c.set(mx + 5, 2, wh[6])  # gleaming ocular lens rim
        c.set(mx + 6, 2, kr[3])

    # Microscope 1 (Left station, green plant-cell slide, x=6..13)
    draw_microscope(6, gr[4])
    # Microscope 2 (Center-Right station, crimson stained slide, x=24..31)
    draw_microscope(24, rd[4])

    # --- 3. Open Wooden Prepared-Slide Box Between Microscopes (x=15..22, y=9..16) ---
    # Open hinged wooden lid standing at back (x=15..21, y=9..12)
    c.fill_rect(15, 9, 21, 12, dw[1])
    c.hline(16, 20, 9, cd[5])
    c.fill_rect(16, 10, 20, 11, cr_col := P["cream"][5])  # paper index chart glued inside lid
    c.hline(17, 19, 10, wd[3])
    # Lower wooden slide tray (x=15..21, y=12..16)
    c.fill_rect(15, 12, 21, 16, wd[1])
    c.stroke_rect(15, 12, 21, 15, wd[3])
    c.hline(15, 21, 16, dw[0])
    # Neat row of sky-blue glass prepared slides slotted inside tray
    for sx in (16, 18, 20):
        c.vline(sx, 13, 14, gl[6])
    c.set(17, 13, gr[4])
    c.set(19, 14, rd[4])
    c.set(18, 15, yl[4])  # tiny brass clasp on front of slide box

    # --- 4. Open Biology Observation Notebook & Pencil on Right (x=33..42, y=12..17) ---
    # Notebook dark cover edge & shadow
    c.fill_rect(33, 13, 41, 17, bl[1])
    # Open white double-page spread (x=33..41, y=12..16)
    c.fill_rect(33, 12, 41, 16, wh[6])
    c.vline(37, 12, 16, wh[2])   # center binding gutter
    c.hline(33, 41, 16, wh[4])   # paper page thickness
    # Left page: drawn green plant cell / paramecium circle sketch!
    c.fill_rect(34, 13, 36, 15, gr[5])
    c.set(35, 14, fl[2])         # cell nucleus dot!
    # Right page: neat dark observation notes
    c.hline(38, 40, 13, kr[3])
    c.hline(38, 40, 14, bl[3])
    c.hline(38, 39, 15, kr[3])

    # Yellow wooden pencil lying beside notebook (x=42..43, y=13..16)
    c.vline(42, 13, 15, yl[4])
    c.set(42, 12, P["pink"][4])  # pink eraser tip
    c.set(42, 16, cr_col)        # sharpened wood cone
    c.set(42, 17, kr[1])         # graphite lead

    c.save("jp-j09-microscope-table")


# ==============================================================================
# 4. jp-j09-specimen-shelf-lab (48x48, 3x3, Class A)
# 생물실 유리 표본장 (오크 유리장·호박색 표본병·나비 곤충 표본 액자·암모나이트 화석·광물)
# ==============================================================================
def gen_specimen_shelf_lab() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    st = P["stone"]
    gl = P["glass"]
    yl = P["yellow"]
    ora = P["orange"]
    bl = P["blue"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 44, 46, pv[0], pv[1])

    # --- 1. Class A Oak Cabinet Body & Prominent 6px 3/4 Top Plane (x=5..42, y=4..44) ---
    # Outer cabinet shell — strictly vertical sides!
    c.fill_rect(5, 4, 42, 44, dw[0])

    # 6px 3/4 Flat Rectangular Oak Roof Top Surface (y=4..9), Bevel (y=10), Overhang Shadow (y=11)
    _draw_top_plane(c, 5, 4, 42, 11, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # Oak outer side stiles (x=6..7 lit cedar, x=40..41 shaded oak) & central door mullion (x=23..24)
    for y in range(12, 43):
        c.set(6, y, cd[5])
        c.set(7, y, cd[3])
        c.set(40, y, wd[3])
        c.set(41, y, wd[2])

    # --- 2. Upper Glass-Fronted Specimen Display Section (x=8..39, y=12..35) ---
    # Deep dark wood cabinet back wall inside display compartments
    c.fill_rect(8, 12, 22, 35, dw[1])
    c.fill_rect(25, 12, 39, 35, dw[1])
    # Subtle vertical wood backing planks inside
    for bx in (11, 15, 19, 28, 32, 36):
        c.vline(bx, 12, 35, dw[2])

    # Two interior horizontal oak shelves dividing display into 3 rich tiers:
    # Tier 1: y=12..18 (shelf at y=19..20)
    # Tier 2: y=21..27 (shelf at y=28..29)
    # Tier 3: y=30..34 (bottom frame rail at y=35..36)
    for sy in (19, 28):
        c.hline(8, 22, sy, cd[5])
        c.hline(8, 22, sy + 1, wd[2])
        c.hline(25, 39, sy, cd[4])
        c.hline(25, 39, sy + 1, wd[1])

    # --- TIER 1 (y=13..18): Amber Formalin Specimen Jars & Botanical Jar ---
    # Left Bay: 3 glowing amber formalin glass jars (x=9..12, x=14..17, x=19..21)
    jar_specs = [
        (9, 12, 13, ora[4], yl[5], wd[2]),
        (14, 17, 13, ora[3], ora[5], rd[2]),
        (19, 21, 14, yl[4], yl[5], ora[2]),
    ]
    for jx1, jx2, jy1, liq_md, liq_hi, core_c in jar_specs:
        c.hline(jx1, jx2, jy1, sl[5])             # metal/black jar lid
        c.fill_rect(jx1, jy1 + 1, jx2, 18, liq_md)
        c.vline(jx1, jy1 + 1, 18, liq_hi)         # warm amber glass highlight
        c.set(jx1, jy1 + 1, wh[6])                # glass specular dot
        c.vline((jx1 + jx2) // 2, jy1 + 2, 17, core_c)  # preserved biological specimen silhouette
        c.set(jx2, 17, wh[5])                     # tiny white museum catalog sticker

    # Right Bay Tier 1: Emerald botanical jar (x=26..30) + Pale marine coral/shell jar (x=32..37)
    c.hline(27, 29, 13, kr[2])
    c.fill_rect(26, 14, 30, 18, tl[3])
    c.vline(26, 14, 18, tl[5])
    c.vline(28, 15, 17, fl[2])                    # preserved green leaf frond
    c.set(26, 14, wh[6])

    c.hline(33, 36, 13, sl[5])
    c.fill_rect(32, 14, 37, 18, gl[4])
    c.vline(32, 14, 18, gl[6])
    c.fill_rect(34, 15, 35, 17, cr[6])            # preserved white specimen
    c.set(34, 15, wh[6])
    c.set(36, 17, wh[5])

    # --- TIER 2 (y=21..27): Pinned Butterfly Display Frame & Coiled Ammonite Fossil ---
    # Left Bay: White-backed wooden entomology frame with Blue Morpho & Yellow Swallowtail butterflies!
    c.fill_rect(9, 21, 21, 27, wd[3])
    c.fill_rect(10, 22, 20, 26, wh[5])
    c.hline(10, 20, 22, wh[6])
    # Left butterfly: Vivid Blue Morpho (x=11..14, y=23..25)
    c.set(11, 23, bl[5])
    c.set(11, 25, bl[4])
    c.set(12, 24, kr[1])  # thorax
    c.set(13, 23, bl[5])
    c.set(13, 25, bl[4])
    # Right butterfly: Golden-Orange Swallowtail (x=16..19, y=23..25)
    c.set(16, 23, yl[5])
    c.set(16, 25, ora[4])
    c.set(17, 24, kr[1])  # thorax
    c.set(18, 23, yl[5])
    c.set(18, 25, ora[4])

    # Right Bay: Sculpted Spiral Ammonite Fossil (x=26..33, y=21..27) + Pinned Beetle Card (x=35..38)
    # Wooden fossil cradle stand
    c.hline(27, 32, 27, dw[0])
    # Spiral limestone ammonite shell (cx=29.5, cy=24)
    c.fill_rect(27, 22, 32, 26, st[4])
    c.hline(28, 31, 21, st[5])
    c.vline(26, 23, 25, st[6])
    c.vline(33, 23, 25, st[2])
    # Crisp spiral fossil ridges & dark center whorl!
    c.set(28, 22, cr[6])
    c.set(27, 24, cr[6])
    c.set(29, 24, st[1])  # inner spiral eye
    c.set(30, 24, cr[5])
    c.set(30, 23, st[2])
    c.set(31, 25, st[2])
    c.set(28, 26, st[5])
    # Small white beetle card beside fossil (x=35..38, y=22..26)
    c.fill_rect(35, 22, 38, 26, wh[5])
    c.fill_rect(36, 23, 37, 25, kr[1])
    c.set(36, 23, wd[4])  # stag/kabuto beetle sheen

    # --- TIER 3 (y=30..34): Colorful Mineral & Crystal Rocks Collection ---
    # Left Bay: Pink/Violet Quartz Crystal Cluster (x=9..14) & Emerald Malachite (x=16..21)
    c.hline(9, 14, 34, wh[5])   # museum specimen card base
    c.fill_rect(10, 31, 13, 33, pk[3])
    c.set(11, 30, pk[5])        # crystal spire 1
    c.set(12, 31, wh[6])        # crystal facet glint
    c.set(13, 31, pk[4])
    c.set(10, 32, pk[2])

    c.hline(16, 21, 34, wh[5])
    c.fill_rect(17, 31, 20, 33, gr[3])
    c.set(17, 31, gr[5])
    c.set(18, 31, tl[5])
    c.set(19, 32, gr[2])

    # Right Bay: Golden Pyrite Cube Cluster (x=26..31) & Crimson Jasper/Cinnabar Ore (x=33..38)
    c.hline(26, 31, 34, wh[5])
    c.fill_rect(27, 31, 30, 33, yl[3])
    c.fill_rect(27, 31, 28, 32, yl[5])
    c.set(27, 31, wh[6])
    c.set(30, 32, ora[3])

    c.hline(33, 38, 34, wh[5])
    c.fill_rect(34, 31, 37, 33, rd[3])
    c.set(34, 31, rd[5])
    c.set(35, 32, ora[4])
    c.set(37, 33, rd[1])

    # --- 3. Central Door Stile, Glass Door Reflections & Brass Handles ---
    # Subtle diagonal glass pane specular glints (non-obscuring 2-3px streaks near corners)
    c.line(8, 15, 10, 13, gl[6])
    c.line(9, 25, 11, 23, gl[5])
    c.line(25, 16, 28, 13, gl[6])
    c.line(35, 27, 38, 24, gl[5])

    # Glass door inner wood frame borders & central oak stile (x=23..24, y=12..36)
    c.vline(23, 12, 36, cd[4])
    c.vline(24, 12, 36, wd[2])
    c.stroke_rect(7, 12, 23, 35, wd[2])
    c.stroke_rect(24, 12, 40, 35, wd[2])
    # Twin vertical brass door handles at center (x=22 and x=25, y=23..25)
    c.vline(22, 23, 25, yl[5])
    c.vline(25, 23, 25, yl[4])

    # --- 4. Lower Solid Oak Storage Drawers & Plinth Base (x=6..41, y=36..44) ---
    c.hline(6, 41, 36, cd[5])  # waist molding ledge
    # Left & Right lower oak drawers (x=8..22 and x=25..39, y=37..42)
    for dx1, dx2 in ((8, 22), (25, 39)):
        c.stroke_rect(dx1, 37, dx2, 42, dw[1])
        c.fill_rect(dx1 + 1, 38, dx2 - 1, 41, cd[3] if dx1 == 8 else wd[3])
        c.hline(dx1 + 1, dx2 - 1, 38, cd[4])
        # Brass card-holder pull in drawer center
        mx = (dx1 + dx2) // 2
        c.fill_rect(mx - 1, 39, mx + 1, 40, yl[4])
        c.set(mx, 39, wh[6])

    # Bottom stepped oak plinth molding (x=5..42, y=43..44)
    c.hline(6, 41, 43, cd[4])
    c.hline(5, 42, 44, dw[0])

    c.save("jp-j09-specimen-shelf-lab")


# ==============================================================================
# 5. jp-j09-periodic-table-bd (48x32, 3x2, Class A)
# 과학실 벽면 주기율표 차트 (슬림 원목 액자에 담긴 컬러풀한 원소 주기율표 대형 벽걸이 차트)
# ==============================================================================
def gen_periodic_table_bd() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    sl = P["steel"]
    gl = P["glass"]
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    pk = P["pink"]
    pv = P["pavement"]

    # Subtle wall/drop contact shadow below framed chart & chalk-pointer tray
    c.shadow_rect(3, 26, 45, 29, pv[0], pv[1])

    # Top metal wall-mounting hangers (x=11..13 and x=34..36, y=2..3)
    for hx in (11, 34):
        c.fill_rect(hx, 2, hx + 2, 3, sl[2])
        c.set(hx + 1, 2, sl[6])

    # --- 1. Class A Slim Wooden Casing Frame with 3/4 Top Thickness (x=3..44, y=4..27) ---
    # 3px 3/4 wooden top frame plane (y=4..6) + front top rim highlight (y=7)
    c.fill_rect(3, 4, 44, 27, dw[0])
    c.hline(4, 43, 5, cd[4])
    c.hline(4, 43, 6, cd[5])
    c.hline(4, 43, 7, cd[6])   # crisp 3/4 top front wooden frame edge!

    # Vertical wooden frame stiles (left x=4..5 lit cedar, right x=42..43 shaded wood)
    for y in range(7, 26):
        c.set(4, y, cd[5])
        c.set(5, y, wd[3])
        c.set(42, y, cd[3])
        c.set(43, y, wd[2])

    # --- 2. White Poster Background & Title Header (x=6..41, y=8..24) ---
    c.fill_rect(6, 8, 41, 24, wh[6])
    c.hline(6, 41, 8, wh[3])   # recessed inner top shadow under frame molding
    c.vline(6, 8, 24, wh[4])

    # Poster header: bold dark-navy title blocks ("元素周期表") at center (x=18..29, y=9..10)
    for tx in (18, 20, 23, 25, 28):
        c.fill_rect(tx, 9, tx + 1, 10, P["navy"][1])
    # Tiny category legend swatches at top-left (x=11..15, y=10)
    c.set(11, 10, rd[4])
    c.set(13, 10, bl[4])
    c.set(15, 10, gr[4])

    # --- 3. Authentic 18-Group Color-Coded Periodic Table Silhouette! ---
    # Coordinates: 18 element columns mapped cleanly to 2px-wide cells across x=6..41!
    # Wait: 18 columns * 2px = 36px (x=6..41 inclusive is 36px! Let's leave 1px white margin at x=6 and x=41,
    # and map 17 columns or 18 columns across x=7..40 = 34px:
    #   s-block (Groups 1-2):   col 0 (x=7..8), col 1 (x=9..10) -> 4px
    #   d-block (Groups 3-12):  10 cols * 1.8 -> 9 cols of 2px (x=11..28) -> 18px
    #   p-block (Groups 13-18): 6 cols of 2px (x=29..40) -> 12px
    # Total width = 4 + 18 + 12 = 34px (x=7..40), leaving clean 1px white poster margin at x=6 & x=41!

    def draw_elem_cell(cx: int, cy: int, base_c: RGBA, hi_c: RGBA) -> None:
        """Draws a crisp 2x1 or 2x2 color-coded element cell with top-left accent."""
        c.set(cx, cy, hi_c)
        c.set(cx + 1, cy, base_c)

    # Period 1 (y=11): Hydrogen (H) top-left (x=7..8) & Helium (He) top-right (x=39..40)
    draw_elem_cell(7, 11, gr[4], gr[5])     # H (nonmetal green)
    draw_elem_cell(39, 11, pk[4], pk[5])    # He (noble gas pink)

    # Periods 2 & 3 (y=12, y=13): s-block (x=7..10) + open d-valley + p-block (x=29..40)
    for py, p_idx in ((12, 0), (13, 1)):
        # Group 1 Alkali Metals (red/coral) & Group 2 Alkaline Earth (orange/gold)
        draw_elem_cell(7, py, rd[4], rd[5])
        draw_elem_cell(9, py, ora[4], yl[5])
        # Groups 13..18 p-block (x=29, 31, 33, 35, 37, 39)
        if p_idx == 0:
            # Period 2: B(metalloid teal), C/N/O(nonmetal green), F(halogen yellow), Ne(noble pink)
            p_cols = [
                (29, tl[4], tl[5]),
                (31, gr[4], gr[5]),
                (33, gr[3], gr[5]),
                (35, gr[4], gr[5]),
                (37, yl[4], yl[5]),
                (39, pk[4], pk[5]),
            ]
        else:
            # Period 3: Al(post-transition steel/cyan), Si(metalloid teal), P/S(green), Cl(yellow), Ar(pink)
            p_cols = [
                (29, gl[4], gl[5]),
                (31, tl[4], tl[5]),
                (33, gr[4], gr[5]),
                (35, gr[3], gr[5]),
                (37, yl[4], yl[5]),
                (39, pk[3], pk[5]),
            ]
        for gx, bc, hc in p_cols:
            draw_elem_cell(gx, py, bc, hc)

    # White horizontal grid divider at y=14 or continuous crisp rows y=15..19 (Periods 4, 5, 6, 7!)
    # Putting a crisp 1px light cream row separator at y=14 makes the upper H/He & Period 2-3 towers pop!
    c.hline(7, 10, 14, cr[5])
    c.hline(29, 40, 14, cr[5])

    # Periods 4, 5, 6, 7 (y=15..19: 5 rows giving rich tall main table block!)
    for idx, py in enumerate(range(15, 20)):
        # s-block: Alkali (red) & Alkaline Earth (orange/yellow)
        alt = idx % 2
        draw_elem_cell(7, py, rd[3 + alt], rd[5])
        draw_elem_cell(9, py, ora[3 + alt], yl[5])

        # d-block Transition Metals (x=11..28, nine 2px columns in cool sky-blue checkerboard!)
        for d_i, dx in enumerate(range(11, 29, 2)):
            if (d_i + idx) % 2 == 0:
                draw_elem_cell(dx, py, bl[4], bl[5])
            else:
                draw_elem_cell(dx, py, bl[3], bl[4])

        # p-block diagonal metalloid staircase!
        # Group 13..17 + Group 18 Noble Gas
        for p_i, gx in enumerate(range(29, 41, 2)):
            if p_i == 5:
                # Group 18 Noble gases (pink column on far right)
                draw_elem_cell(gx, py, pk[3 + alt], pk[5])
            elif p_i == 4:
                # Group 17 Halogens (bright golden-yellow)
                draw_elem_cell(gx, py, yl[4], yl[5])
            elif p_i < idx // 2 + 1:
                # Post-transition metals (pale blue-grey / glass)
                draw_elem_cell(gx, py, gl[4], gl[6])
            elif p_i == idx // 2 + 1:
                # Diagonal metalloid staircase (vivid teal!)
                draw_elem_cell(gx, py, tl[3], tl[5])
            else:
                # Reactive nonmetals (fresh green)
                draw_elem_cell(gx, py, gr[3], gr[5])

    # 1px white separation gap at y=20 before detached Lanthanide / Actinide f-block!
    c.hline(7, 40, 20, wh[6])

    # Detached 2-Row Lanthanide & Actinide f-block Strip (x=13..36, y=21..22)
    # Row 1 (y=21): Lanthanides in warm teal/emerald
    for f_i, fx in enumerate(range(13, 37, 2)):
        draw_elem_cell(fx, 21, tl[3 + (f_i % 2)], tl[5])
    # Row 2 (y=22): Actinides in warm amber/coral-cream
    for f_i, fx in enumerate(range(13, 37, 2)):
        draw_elem_cell(fx, 22, cr[3 + (f_i % 2)], yl[5])

    # Subtle bottom poster margin (y=23..24) with tiny publisher footer marks
    c.hline(8, 12, 23, wh[3])
    c.hline(34, 39, 23, wh[3])

    # --- 4. Protruding 3/4 Bottom Wooden Pointer/Chalk Ledge (x=2..45, y=25..27) ---
    c.fill_rect(2, 25, 45, 27, dw[0])
    c.hline(3, 44, 25, cd[5])  # 3/4 top surface of bottom tray
    c.hline(3, 44, 26, cd[6])  # front bevel highlight
    c.hline(3, 44, 27, wd[2])  # tray underside

    # Teacher's telescopic chrome pointer stick with red tip resting on bottom ledge!
    c.hline(14, 30, 25, sl[6])
    c.hline(11, 13, 25, kr[1])  # black rubber grip handle
    c.set(31, 25, rd[4])        # bright red pointer ball tip!
    # Colored round magnets & white chalk piece on right of tray
    c.set(36, 25, bl[4])
    c.set(38, 25, yl[5])
    c.hline(40, 41, 25, wh[6])

    c.save("jp-j09-periodic-table-bd")


# ==============================================================================
# 6. jp-j09-telescope-tripod (32x48, 2x3, Class A)
# 천문부 굴절 천체망원경 (하늘을 향한 하얀 경통 적도의 천체망원경·균형추·나무/철제 삼각대)
# ==============================================================================
def gen_telescope_tripod() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow spanning tripod base
    c.shadow_oval(15.5, 43.5, 11.5, 3.2, pv[0], pv[1])
    c.line(6, 44, 15, 40, pv[0])
    c.line(25, 44, 16, 40, pv[0])

    # --- 1. Tall Wooden-and-Steel Tripod with Central Eyepiece Tray (y=23..45) ---
    # Rear tripod leg (recessed higher & shaded darker wood for true 3/4 depth: x=15..17, y=25..40)
    for y in range(25, 41):
        c.set(15, y, dw[0])
        c.set(16, y, wd[2])
        c.set(17, y, dw[0])
    c.hline(15, 17, 40, kr[1])  # rubber spike foot

    # Central horizontal steel accessory tray between legs (x=11..20, y=33..35)
    c.fill_rect(11, 33, 20, 35, sl[1])
    c.hline(12, 19, 33, sl[5])  # 3/4 tray top surface
    c.hline(12, 19, 34, sl[3])
    # Two tiny spare 1.25" astronomy eyepieces sitting on accessory tray!
    c.set(14, 32, sl[6])
    c.set(14, 33, kr[1])
    c.set(17, 32, yl[4])
    c.set(17, 33, kr[1])

    # Left splayed wooden tripod leg (y=24..44: x=12..14 -> x=5..7)
    for step, y in enumerate(range(24, 45)):
        lx = 12 - (step * 7) // 20
        c.set(lx, y, dw[1])
        c.set(lx + 1, y, cd[5] if step != 10 else sl[5])  # metal leg-lock clamp at mid-leg
        c.set(lx + 2, y, cd[3] if step != 10 else sl[3])
        c.set(lx + 3, y, dw[0])
    c.hline(5, 7, 44, kr[0])    # black pointed rubber foot

    # Right splayed wooden tripod leg (y=24..44: x=17..19 -> x=24..26)
    for step, y in enumerate(range(24, 45)):
        rx = 16 + (step * 7) // 20
        c.set(rx, y, dw[1])
        c.set(rx + 1, y, cd[4] if step != 10 else sl[5])
        c.set(rx + 2, y, wd[3] if step != 10 else sl[2])
        c.set(rx + 3, y, dw[0])
    c.hline(24, 26, 44, kr[0])

    # Tripod Hub Head (x=12..19, y=21..24) with 3/4 circular top plate
    c.fill_rect(12, 21, 19, 24, kr[1])
    c.hline(13, 18, 21, sl[5])  # 3/4 top hub plate
    c.hline(13, 18, 22, sl[3])

    # --- 2. German Equatorial Mount & Counterweight Shaft (x=12..25, y=14..26) ---
    # Counterweight steel rod extending down-right opposite optical tube (from 16,18 to 24,26)
    c.line(16, 18, 24, 26, sl[5])
    c.line(16, 19, 23, 26, sl[2])
    c.set(24, 26, yl[4])        # brass safety toe-saver screw at end of shaft!

    # Heavy cylindrical charcoal-grey iron counterweight disc clamped on shaft (x=19..23, y=20..24)
    c.fill_rect(19, 20, 23, 24, kr[0])
    c.fill_rect(20, 20, 22, 23, kr[3])
    c.set(20, 20, sl[5])        # top-left bevel highlight of counterweight cylinder
    c.set(21, 20, kr[4])
    c.set(23, 21, yl[4])        # counterweight lock thumbscrew

    # Equatorial RA/Dec mount housing block (x=13..18, y=14..21)
    c.fill_rect(13, 15, 18, 21, kr[1])
    c.fill_rect(14, 16, 17, 20, sl[3])
    c.vline(14, 16, 20, sl[5])
    c.hline(13, 18, 17, sl[6])  # chrome RA setting circle ring
    # Flexible slow-motion control knob sticking left-down (x=9..12, y=19..21)
    c.line(13, 19, 10, 21, sl[4])
    c.fill_rect(9, 21, 10, 22, kr[1])
    c.set(9, 21, sl[5])

    # --- 3. White Refractor Optical Tube Angled Skyward Up-Right (x=4..28, y=3..20) ---
    # Tube centerline from lower-left focuser (7, 17) up-right to skyward dew-shield (25, 5):
    # dy/dx = -12 / 18 = -2/3 (smooth 3:2 pixel slope!)
    for dx in range(0, 20):
        tx = 7 + dx
        ty = 17 - (dx * 2) // 3
        # Tube diameter: thicker dew-shield near front (dx >= 14), sleek main barrel (dx < 14)
        is_dew_shield = dx >= 14
        is_ring = dx in (6, 10)  # twin black tube mounting rings clamping onto mount saddle!
        top_y = ty - (3 if is_dew_shield else 2)
        bot_y = ty + (2 if is_dew_shield else 2)

        for py in range(top_y, bot_y + 1):
            rel = py - top_y
            span = bot_y - top_y
            if is_ring:
                col = kr[4] if rel == 1 else (kr[2] if rel < span else kr[0])
            else:
                if rel == 0:
                    col = cw[1]                 # clean top silhouette contour
                elif rel == 1:
                    col = wh[6]                 # bright white cylindrical skyward highlight!
                elif rel == 2:
                    col = wh[5]
                elif rel < span:
                    col = cw[3]                 # cool underside cylinder shading
                else:
                    col = cw[0]                 # lower silhouette contour
            c.set(tx, py, col)

    # Gold/blue astronomy club stripe band just behind dew-shield (dx=13)
    c.vline(20, 6, 9, bl[4])
    c.set(20, 7, yl[5])

    # 3/4 Elliptical Skyward Objective Lens & Dew-Shield Aperture at Upper-Right (x=25..28, y=2..8)
    c.fill_rect(25, 3, 28, 8, kr[1])
    c.hline(25, 27, 2, cw[1])
    c.vline(28, 3, 7, kr[0])
    # Multi-coated sapphire-cyan refractor objective glass lens gleaming inside dew-shield!
    c.fill_rect(26, 4, 27, 7, bl[3])
    c.set(26, 4, wh[6])         # crisp starlight lens reflection!
    c.set(27, 5, gl[5])
    c.set(26, 6, bl[4])
    c.set(27, 7, bl[1])

    # Parallel Miniature Finder Scope Mounted Above Main Tube (x=9..15, y=8..13)
    # Two tiny black finder-scope stalks
    c.vline(10, 12, 14, kr[1])
    c.vline(14, 10, 12, kr[1])
    # Mini white finder barrel angled parallel (-2/3 slope)
    for fdx in range(0, 7):
        fx = 9 + fdx
        fy = 12 - (fdx * 2) // 3
        c.set(fx, fy - 1, wh[6])
        c.set(fx, fy, cw[3])
    c.set(15, 8, bl[4])         # tiny finder objective lens
    c.set(9, 12, kr[1])         # finder eyepiece

    # Lower-Left Focuser Drawtube, 90-Degree Star Diagonal & Eyepiece (x=3..7, y=14..20)
    # Chrome focuser drawtube & black focus knob wheel
    c.fill_rect(5, 17, 7, 19, sl[5])
    c.set(5, 17, wh[6])
    c.fill_rect(6, 19, 7, 20, kr[1])  # focus knob under drawtube
    c.set(6, 20, sl[5])
    # 90-degree black prism diagonal & upright brass/black ocular eyepiece (x=3..5, y=14..18)
    c.fill_rect(3, 16, 5, 18, kr[1])
    c.set(4, 15, yl[4])         # brass eyepiece barrel collar
    c.hline(3, 4, 14, kr[2])    # rubber eye-cup looking upward
    c.set(3, 14, gl[5])         # tiny ocular glass glint

    c.save("jp-j09-telescope-tripod")


# ==============================================================================
# 7. jp-j09-star-chart-globe (32x32, 2x2, Class B)
# 천구의·지구본 책상 (황동 자오선 고리 속 푸른 별자리 천구의·원형 성도 조견판·손전등)
# ==============================================================================
def gen_star_chart_globe() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    ora = P["orange"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_oval(15.5, 27.5, 13.0, 3.0, pv[0], pv[1])

    # --- 1. Compact Astronomy Club Wooden Side Table (x=3..28, y=13..28, Class B) ---
    # Recessed back legs (3/4 depth offset)
    for lx in (6, 23):
        c.fill_rect(lx, 21, lx + 2, 26, dw[0])
        c.vline(lx + 1, 21, 25, wd[1])

    # Front table legs (x=4..6 and x=25..27, y=21..28)
    for lx in (4, 25):
        c.fill_rect(lx, 21, lx + 2, 28, dw[0])
        c.vline(lx + 1, 21, 27, cd[4] if lx == 4 else wd[3])

    # Front wooden drawer apron (x=6..25, y=21..23)
    c.fill_rect(6, 21, 25, 23, dw[1])
    c.fill_rect(9, 21, 22, 22, cd[3])
    c.hline(14, 17, 22, yl[4])  # brass drawer pull

    # 6px 3/4 Orthographic Wooden Tabletop (x=3..28, y=13..20: top plane y=13..18)
    _draw_top_plane(c, 3, 13, 28, 20, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # --- 2. Blue Celestial Star Globe in Gleaming Brass Meridian Ring (x=5..17, y=2..17) ---
    # Contact shadow & turned brass/wood pedestal base (x=8..14, y=15..17)
    c.hline(8, 15, 17, dw[1])
    c.hline(9, 13, 16, yl[3])
    c.hline(10, 12, 16, yl[5])
    c.set(11, 15, ora[3])       # pedestal stem

    # Curved Golden-Brass Meridian C-Ring encircling right/top/bottom of tilted sphere
    # Outer arc from top-north pole (10, 2) around right (16, 8) to south pole (12, 14)
    meridian_pts = [
        (9, 2, yl[5]), (10, 2, yl[5]), (11, 2, yl[4]), (12, 2, yl[4]),
        (13, 3, yl[5]), (14, 4, yl[4]), (15, 5, yl[4]),
        (16, 6, yl[4]), (16, 7, yl[5]), (16, 8, yl[4]), (16, 9, ora[3]), (16, 10, ora[3]),
        (15, 11, ora[3]), (14, 12, yl[3]), (13, 13, yl[3]),
        (12, 14, yl[4]), (11, 14, yl[4]), (10, 14, ora[2]),
    ]
    for mx, my, mc in meridian_pts:
        c.set(mx, my, mc)
    # North & south polar axis brass finials
    c.set(9, 3, yl[5])
    c.set(12, 13, yl[4])

    # Deep Cobalt-Navy Celestial Sphere (cx=10.5, cy=8.2, radius=4.8)
    cx_g, cy_g, rg = 10.3, 8.2, 4.7
    for y in range(3, 14):
        for x in range(5, 16):
            dx = (x - cx_g) / rg
            dy = (y - cy_g) / rg
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    c.set(x, y, nv[0])  # crisp dark navy spherical edge
                else:
                    # Top-left spherical light falloff
                    ld = (x - (cx_g - 1.6)) ** 2 + (y - (cy_g - 1.6)) ** 2
                    if ld < 4.5:
                        c.set(x, y, bl[4])
                    elif ld < 11.5:
                        c.set(x, y, bl[3])
                    elif ld < 20.0:
                        c.set(x, y, nv[2])
                    else:
                        c.set(x, y, nv[1])

    # Celestial Ecliptic Band & Tiny Golden/White Constellation Stars on Globe!
    c.set(8, 5, wh[6])          # bright specular starlight highlight
    c.set(9, 6, yl[5])          # Orion / constellation star
    c.set(7, 8, yl[5])
    c.set(10, 8, gl[6])         # Milky Way / ecliptic arc dot
    c.set(11, 7, wh[6])
    c.set(13, 7, yl[4])
    c.set(9, 10, gl[5])
    c.set(12, 10, yl[5])
    c.set(11, 11, bl[5])
    # Thin brass equatorial ring band arcing across globe waist
    c.set(7, 9, yl[3])
    c.set(8, 9, yl[4])
    c.set(13, 8, ora[3])

    # --- 3. Circular Constellation Planisphere (성도 조견판) on Right Tabletop (x=18..26, y=13..16) ---
    # 3/4 elliptical white plastic degree wheel with deep-blue oval sky aperture
    c.fill_rect(19, 13, 25, 16, wh[5])
    c.hline(20, 24, 13, wh[6])
    c.set(18, 14, wh[6])
    c.set(18, 15, wh[4])
    c.set(26, 14, wh[4])
    c.set(26, 15, wh[2])
    # Deep-blue elliptical night-sky window inside planisphere
    c.fill_rect(20, 14, 24, 15, nv[2])
    c.set(21, 14, wh[6])        # Vega/Altair star dot on chart
    c.set(23, 14, yl[5])
    c.set(22, 15, gl[6])        # brass/silver center pivot grommet

    # --- 4. Red-LED Astronomy Night-Vision Pocket Flashlight (x=18..25, y=17..18) ---
    # Sleek black/silver aluminum body pointing left-front with glowing red night-vision lens!
    c.hline(20, 25, 17, kr[3])
    c.hline(20, 25, 18, kr[0])
    c.set(22, 17, sl[5])        # silver pocket clip / switch button
    c.set(19, 17, rd[5])        # glowing red night-vision LED head!
    c.set(19, 18, rd[3])
    c.set(18, 17, ora[5])       # warm red beam glint on wood

    c.save("jp-j09-star-chart-globe")


# ==============================================================================
# 8. jp-j09-computer-club-pc (48x32, 3x2, Class B)
# 컴퓨터부 데스크톱 PC 2대 (파란 코드 화면 모니터 2대·키보드·본체 타워·말린 LAN선, NO people!)
# ==============================================================================
def gen_computer_club_pc() -> None:
    c = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    gr = P["green"]
    yl = P["yellow"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 45, 29, pv[0], pv[1])

    # --- 1. School Computer-Lab Steel & Laminate Desk + Under-Desk PC Tower 2 (x=2..45, y=13..28) ---
    # Recessed back steel legs & dark cable-modesty back panel
    c.fill_rect(6, 21, 41, 25, sl[1])
    c.hline(6, 41, 21, kr[0])

    # Second PC Mid-Tower Case tucked neatly on under-desk left shelf (x=7..13, y=21..28)!
    c.fill_rect(7, 21, 13, 28, kr[0])
    c.fill_rect(8, 21, 12, 27, kr[2])
    c.vline(8, 21, 27, kr[3])
    c.hline(9, 11, 22, kr[0])   # drive bay slot
    c.set(11, 24, gr[4])        # green power LED under desk
    c.set(9, 24, bl[5])         # blue HDD LED

    # Front steel desk legs (x=3..5 and x=42..44, y=21..28)
    for lx in (3, 42):
        c.fill_rect(lx, 21, lx + 2, 28, sl[0])
        c.vline(lx + 1, 21, 27, sl[4] if lx == 3 else sl[3])

    # Light cool-grey school lab desk 3/4 top surface (x=2..45, y=13..20: 6px top plane y=13..18)
    _draw_top_plane(c, 2, 13, 45, 20, sl[1], cw[2], cw[3], cw[4], cw[5], sl[0], grain=False)

    # --- 2. Two Widescreen Desktop LCD Monitors with Glowing Blue Code Screens (Class B slim bezel!) ---
    # Per Class B rule: slim 1px top bezel edge, NO thick 5px CRT brick roof!
    def draw_code_monitor(mx1: int, mx2: int, variant: int) -> None:
        cx_m = (mx1 + mx2) // 2
        # Rectangular monitor stand base on desk (y=14..15) & neck (y=13..14)
        c.fill_rect(cx_m - 2, 14, cx_m + 2, 15, kr[1])
        c.hline(cx_m - 2, cx_m + 2, 14, kr[3])
        c.fill_rect(cx_m - 1, 12, cx_m + 1, 14, kr[2])

        # Monitor outer slim bezel (mx1..mx2, y=4..12) — 1px top rim highlight at y=4
        c.fill_rect(mx1, 4, mx2, 12, kr[0])
        c.hline(mx1 + 1, mx2 - 1, 4, kr[4])  # slim 1px Class B top bezel highlight!
        c.vline(mx1, 5, 11, kr[2])
        c.set(mx2 - 1, 12, gr[4])            # tiny glowing green power LED on bottom-right bezel

        # Glowing Blue Code IDE Screen (mx1+1..mx2-1, y=5..11)
        sx1, sx2 = mx1 + 1, mx2 - 1
        c.fill_rect(sx1, 5, sx2, 11, nv[1])
        # Left explorer sidebar strip (2px wide in darker navy/blue)
        c.fill_rect(sx1, 5, sx1 + 1, 11, nv[0])
        c.set(sx1, 6, bl[4])
        c.set(sx1, 8, yl[4])
        c.set(sx1, 10, gl[5])
        # Top IDE tab bar (y=5)
        c.hline(sx1 + 2, sx2, 5, bl[2])
        c.hline(sx1 + 2, sx1 + 4, 5, bl[4])

        # Crisp indented syntax-highlighted pixel code lines!
        if variant == 0:
            # Left Monitor: C++ / Python game-engine code + cyan highlight block
            c.hline(sx1 + 3, sx1 + 5, 6, pk[4])
            c.hline(sx1 + 7, sx1 + 9, 6, wh[6])
            c.hline(sx1 + 4, sx1 + 8, 7, gl[6])
            c.set(sx1 + 9, 7, yl[5])
            c.hline(sx1 + 4, sx1 + 7, 8, gr[5])
            c.hline(sx1 + 3, sx1 + 6, 9, bl[5])
            c.hline(sx1 + 8, sx1 + 10, 9, wh[6])
            # Bottom blue status bar
            c.hline(sx1 + 2, sx2, 11, bl[3])
            c.hline(sx1 + 3, sx1 + 5, 10, yl[5])
        else:
            # Right Monitor: Blue terminal / split debug window + green matrix output
            c.fill_rect(sx1 + 2, 6, sx2, 10, bl[1])
            c.hline(sx1 + 3, sx1 + 6, 6, wh[6])
            c.hline(sx1 + 8, sx1 + 10, 6, gl[6])
            c.hline(sx1 + 4, sx1 + 9, 7, yl[5])
            c.hline(sx1 + 4, sx1 + 7, 8, gl[6])
            c.set(sx1 + 9, 8, pk[4])
            # Right mini preview/graph box inside IDE
            c.fill_rect(sx2 - 2, 8, sx2, 10, nv[0])
            c.set(sx2 - 2, 10, gr[4])
            c.set(sx2 - 1, 9, gl[6])
            c.set(sx2, 8, yl[5])
            c.hline(sx1 + 3, sx1 + 8, 10, gr[5])
            c.hline(sx1 + 2, sx2, 11, bl[4])

    # Left Monitor (x=4..18) & Center Monitor (x=20..34)
    draw_code_monitor(4, 18, 0)
    draw_code_monitor(20, 34, 1)

    # --- 3. Desktop PC Tower Case 1 on Right End of Desk (x=36..43, y=5..16) ---
    # Proper 3/4 rectangular top plane on boxy PC tower (y=5..7) + vertical front bezel (y=8..16)
    c.fill_rect(36, 5, 43, 16, kr[0])
    c.hline(37, 42, 5, kr[4])   # 3/4 tower top plane back
    c.hline(37, 42, 6, kr[5])   # 3/4 tower top plane front lit
    c.hline(37, 42, 7, kr[2])   # top bevel
    # Front tower fascia (x=37..41, y=8..15) + right depth strip (x=42)
    c.fill_rect(37, 8, 41, 15, kr[2])
    c.vline(37, 8, 15, kr[3])
    c.vline(42, 7, 15, kr[1])
    # Optical 5.25" drive bays & glowing front power/activity LEDs
    c.hline(38, 40, 9, kr[0])
    c.hline(38, 40, 11, kr[0])
    c.set(38, 12, bl[5])        # bright blue power button LED
    c.set(40, 12, gr[4])        # green status LED
    # Front intake mesh grill at bottom of tower
    c.fill_rect(38, 14, 40, 15, kr[1])
    c.set(39, 14, sl[4])

    # --- 4. Two Keyboards (Dark & Retro Beige), Mice & Coiled Blue Cat-6 LAN Cables ---
    # Left Dark Mechanical Keyboard (x=5..14, y=16..17) + dark mouse (x=16, y=16..17)
    c.fill_rect(5, 16, 14, 17, kr[1])
    for kx in range(6, 14, 2):
        c.set(kx, 16, kr[4])
        c.set(kx + 1, 17, kr[3])
    c.set(16, 16, kr[4])
    c.set(16, 17, kr[1])

    # Center Retro Beige/Cream Keyboard (x=21..30, y=16..17) + white mouse (x=32, y=16..17)
    c.fill_rect(21, 16, 30, 17, cr[3])
    c.hline(21, 30, 16, wh[6])
    for kx in range(22, 30, 2):
        c.set(kx, 17, cr[5])
    c.set(32, 16, wh[6])
    c.set(32, 17, cr[3])

    # Coiled Blue Ethernet LAN Cable Loop on Right Front Desk & Trailing Cable (x=34..42, y=16..22)
    # Coiled oval loop on tabletop (x=35..41, y=16..18)
    c.hline(36, 40, 16, bl[5])
    c.set(35, 17, bl[5])
    c.set(41, 17, bl[3])
    c.hline(36, 40, 18, bl[4])
    c.set(34, 17, wh[6])        # clear RJ45 connector boot!
    # Second LAN cable dropping neatly from tower behind/under right side
    c.vline(35, 21, 24, bl[3])
    c.hline(32, 35, 24, bl[4])

    c.save("jp-j09-computer-club-pc")


# ==============================================================================
# 9. jp-j09-robotics-workbench (48x32, 3x2, Class B)
# 로봇공학부 공작 작업대 (인두기 스테이션·초록 PCB 기판·소형 무한궤도 로봇 프레임·빨간 부품함)
# ==============================================================================
def gen_robotics_workbench() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    ora = P["orange"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    md = P["midori"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 45, 29, pv[0], pv[1])

    # --- 1. Heavy-Duty Steel-Legged Electronics Workbench & Lower Parts Shelf (x=3..44, y=12..28) ---
    # Recessed back steel legs
    for lx in (7, 38):
        c.fill_rect(lx, 21, lx + 1, 26, sl[0])

    # Lower horizontal steel storage shelf (x=5..42, y=24..26)
    c.fill_rect(5, 24, 42, 26, sl[1])
    c.hline(6, 41, 24, sl[4])

    # Two Red Plastic Electronic Parts Bins stored on the lower shelf (x=8..15 and x=17..24, y=21..24)
    for bx in (8, 17):
        c.fill_rect(bx, 21, bx + 6, 24, rd[1])
        c.fill_rect(bx + 1, 22, bx + 5, 23, rd[3])
        c.hline(bx + 1, bx + 5, 21, rd[4])
        c.hline(bx + 2, bx + 4, 23, wh[5])  # white component size label ("M3", "IC")

    # Grey plastic wire spool on lower shelf right (x=31..36, y=21..24)
    c.fill_rect(31, 21, 36, 24, kr[2])
    c.hline(32, 35, 22, ora[4])             # copper magnet wire wound on spool
    c.hline(32, 35, 23, yl[4])

    # Front heavy steel workbench legs (x=4..6 and x=41..43, y=21..28)
    for lx in (4, 41):
        c.fill_rect(lx, 21, lx + 2, 28, sl[0])
        c.vline(lx + 1, 21, 27, sl[4] if lx == 4 else sl[2])

    # Thick Butcher-Block Wooden Workbench Top (x=3..44, y=12..20: 7px top surface y=12..18)
    _draw_top_plane(c, 3, 12, 44, 20, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # Anti-static dark green ESD soldering mat in center of tabletop (x=14..27, y=13..17)
    c.fill_rect(14, 13, 27, 17, md[2])
    c.stroke_rect(14, 13, 27, 17, md[4])

    # --- 2. Left: Digital Soldering Iron Station & Angled Iron Stand (x=5..13, y=6..16) ---
    # Classic Hakko-style Blue & Yellow Soldering Controller Box (x=5..10, y=9..15)
    c.fill_rect(5, 9, 10, 15, bl[1])
    c.hline(6, 9, 9, bl[4])     # 3/4 top surface of soldering unit
    c.hline(6, 9, 10, yl[4])    # yellow front bezel trim
    c.fill_rect(6, 11, 9, 14, bl[3])
    # Glowing orange-red digital temperature LED readout ("350°") + yellow rotary knob
    c.fill_rect(6, 11, 8, 12, kr[0])
    c.set(6, 11, rd[5])
    c.set(7, 11, ora[5])
    c.set(8, 13, yl[5])         # yellow temp control knob
    c.set(6, 13, gr[4])         # power switch

    # Metallic Soldering Iron Holder Stand & Yellow Sponge Tray (x=11..13, y=6..16)
    c.fill_rect(11, 13, 13, 16, kr[1])
    c.hline(11, 12, 14, yl[5])  # damp yellow tip-cleaning sponge
    # Angled soldering iron pen resting in spring coil holder (y=6..12)
    c.line(13, 6, 11, 12, sl[5])
    c.set(13, 6, bl[4])         # blue insulated iron handle top
    c.set(12, 8, yl[4])         # yellow grip collar
    c.set(11, 12, wh[6])        # gleaming tinned soldering tip
    # Black silicone cord looping from iron to station
    c.set(10, 15, kr[1])
    c.set(11, 16, kr[0])

    # --- 3. Center: Detailed Green PCB Circuit Board on ESD Mat (x=16..25, y=13..16) ---
    c.fill_rect(16, 13, 25, 16, gr[2])
    c.hline(16, 25, 13, gr[4])  # lit top edge of green fiberglass PCB
    c.vline(16, 13, 16, gr[4])
    # Black dual-inline IC microcontroller chip soldered in center (x=19..22, y=14..15)
    c.fill_rect(19, 14, 22, 15, kr[0])
    c.hline(19, 22, 13, sl[5])  # silver IC pins top row
    c.hline(19, 22, 16, sl[4])  # silver IC pins bottom row
    # Golden copper traces, solder pads, capacitor & tiny red/green status LEDs!
    c.set(17, 14, yl[5])        # gold mounting hole pad
    c.set(24, 14, yl[5])        # gold header pins
    c.set(24, 15, yl[4])
    c.set(17, 15, rd[5])        # tiny red SMD LED
    c.set(18, 15, gr[5])        # tiny green SMD LED
    c.set(23, 14, bl[4])        # blue electrolytic capacitor

    # --- 4. Right-Center: Small Tracked Robot Chassis (x=28..36, y=6..17) ---
    # Rear rubber caterpillar track (x=29..35, y=11..12, partially behind deck)
    c.hline(29, 35, 11, kr[2])
    # Brushed Aluminum & Orange-Anodized Robot Chassis Deck (x=28..35, y=10..14)
    c.fill_rect(28, 10, 35, 14, sl[2])
    c.hline(29, 34, 10, sl[6])  # 3/4 top aluminum robot plate
    c.hline(29, 34, 11, ora[4]) # orange robotics club accent frame
    # Micro-servo / battery pack & microcontroller mounted atop robot deck (x=31..34, y=8..10)
    c.fill_rect(31, 8, 34, 10, bl[3])
    c.set(31, 8, bl[5])
    c.set(33, 9, gr[5])         # glowing green onboard LED
    # Thin vertical radio antenna wire on robot rear (x=35, y=6..9)
    c.vline(35, 7, 9, sl[5])
    c.set(35, 6, rd[5])         # red antenna cap!
    # Dual front ultrasonic rangefinder "eye" cylinders facing left-front (x=27..29, y=9..11)
    c.fill_rect(27, 9, 28, 11, sl[5])
    c.set(27, 9, wh[6])
    c.set(27, 10, nv[1])        # ultrasonic mesh eye 1
    c.set(28, 11, nv[1])        # ultrasonic mesh eye 2
    # Foreground Black Rubber Caterpillar Track & 3 Sprocket Road-Wheels (x=28..36, y=14..17)
    c.fill_rect(28, 14, 36, 17, kr[0])
    c.hline(29, 35, 14, kr[3])  # top run of rubber track treads
    for wx in (29, 32, 35):
        c.fill_rect(wx, 15, wx, 16, sl[5])  # silver track sprocket/road wheels!

    # --- 5. Far-Right: Stacked Red Plastic Component Organizer Bins (x=38..43, y=8..16) ---
    # Two stacked open-front red parts bins on tabletop corner
    for by in (8, 12):
        c.fill_rect(38, by, 43, by + 3, rd[1])
        c.hline(39, 42, by, rd[5])          # 3/4 bin top rim
        c.fill_rect(39, by + 1, 42, by + 3, rd[3])
        # Open slanted mouth on left-front revealing shiny brass/silver screws & resistors!
        c.set(39, by + 1, yl[5])
        c.set(40, by + 1, sl[6])
        c.hline(40, 41, by + 2, wh[5])      # tiny white bin label

    c.save("jp-j09-robotics-workbench")


# ==============================================================================
# 10. jp-j09-fume-hood-chem (48x48, 3x3, Class A)
# 화학실 유리 흄후드 장치 (회색 철제·유리 미닫이 화학 배기 흄후드·내부 조명·시약병·상단 배기 덕트)
# ==============================================================================
def gen_fume_hood_chem() -> None:
    c = Canvas(48, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    asph = P["asphalt"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    gr = P["green"]
    yl = P["yellow"]
    ora = P["orange"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 44, 46, pv[0], pv[1])

    # --- 1. Class A Grey Steel Fume Hood Cabinet Body & 5px 3/4 Roof Plane (x=5..42, y=9..44) ---
    c.fill_rect(5, 9, 42, 44, sl[0])

    # 5px Flat Rectangular 3/4 Steel Roof Plane (y=9..13), Bevel (y=14), Overhang Shadow (y=15)
    _draw_top_plane(c, 5, 9, 42, 15, sl[1], cw[1], cw[2], cw[3], cw[4], sl[0], grain=False)

    # --- 2. Top Cylindrical Exhaust Ventilation Duct with 4px 3/4 Elliptical Cap (x=19..28, y=2..11) ---
    # Flanged steel duct collar bolted onto center of hood roof (x=18..29, y=10..11)
    c.fill_rect(18, 10, 29, 11, sl[1])
    c.hline(19, 28, 10, sl[4])
    c.set(19, 11, sl[6])
    c.set(28, 11, sl[5])
    # Vertical cylindrical galvanized steel exhaust duct column (x=19..28, y=3..10)
    for y in range(4, 11):
        c.set(19, y, sl[1])
        c.set(20, y, cw[4])
        c.set(21, y, wh[5])     # left cylindrical highlight
        c.set(22, y, cw[3])
        c.set(23, y, cw[3])
        c.set(24, y, sl[4])
        c.set(25, y, sl[3])
        c.set(26, y, sl[2])
        c.set(27, y, sl[2])
        c.set(28, y, sl[0])
    # Duct seam ring at y=7
    c.hline(20, 27, 7, sl[2])
    c.set(21, 7, cw[4])
    # 4px 3/4 Elliptical Cylinder Top Cap on Duct (y=2..5, obeying view34-guide column ellipse rule!)
    c.hline(21, 26, 2, sl[1])
    c.hline(20, 27, 3, cw[4])
    c.hline(21, 26, 3, cw[5])
    c.hline(20, 27, 4, cw[3])
    c.hline(21, 26, 5, sl[5])   # front rim of elliptical duct cap

    # --- 3. Upper Fume Hood Chamber, Side Control Pilasters & Sliding Glass Sash (y=16..31) ---
    # Left & Right powder-coated steel side pilasters (x=6..8 and x=39..41, y=16..31)
    for y in range(16, 32):
        c.set(6, y, cw[4])
        c.set(7, y, cw[3])
        c.set(8, y, sl[2])
        c.set(39, y, sl[2])
        c.set(40, y, cw[2])
        c.set(41, y, sl[3])

    # Digital Airflow Monitor & Light/Blower Rocker Switches on Right Pilaster (x=40, y=18..26)
    c.fill_rect(40, 18, 41, 20, kr[1])
    c.set(40, 18, gr[5])        # green safe-exhaust airflow LED
    c.set(40, 19, tl[5])
    c.set(40, 22, ora[4])       # orange blower switch
    c.set(40, 24, bl[4])        # blue chamber light switch

    # Illuminated Fume Hood Interior Back Baffle Wall & Ceiling Light (x=9..38, y=16..30)
    # Bright white fluorescent chamber light strip across ceiling (y=16..17)
    c.hline(10, 37, 16, wh[6])
    c.hline(11, 36, 17, cr[6])

    # Upper half behind sliding glass sash (y=18..23: cool glass-tinted illuminated chamber wall)
    c.fill_rect(9, 18, 38, 23, gl[6])
    # Exhaust baffle slots along back wall behind glass
    c.hline(12, 22, 19, gl[4])
    c.hline(25, 35, 19, gl[4])
    # Lower open workspace below raised glass sash (y=26..28: warm lit cream-white chamber wall!)
    c.fill_rect(9, 26, 38, 28, cr[5])
    c.hline(12, 22, 27, cw[3])  # lower rear exhaust slot
    c.hline(25, 35, 27, cw[3])

    # Dark acid-resistant slate floor inside fume hood chamber (x=9..38, y=29..31)
    c.fill_rect(9, 29, 38, 31, asph[1])
    c.hline(9, 38, 29, kr[3])

    # --- 4. Colorful Chemical Reagent Bottles & Flasks Inside Illuminated Chamber ---
    # 1) Amber brown glass reagent bottle on left (x=11..14, y=23..29)
    c.hline(12, 13, 23, kr[2])          # screw cap (peeking behind sash)
    c.fill_rect(11, 26, 14, 29, ora[2]) # lower body in open sash opening
    c.vline(11, 26, 29, ora[4])
    c.fill_rect(12, 27, 13, 28, wh[6])  # crisp white chemical label

    # 2) Tall Volumetric Flask with Glowing Cyan Reagent (x=17..21, y=21..29)
    c.set(19, 21, wh[6])                # glass stopper behind glass sash
    c.vline(19, 22, 23, gl[4])          # slender neck behind sash
    c.fill_rect(17, 26, 21, 29, tl[4])  # rounded cyan bulb below sash
    c.vline(17, 26, 29, tl[5])
    c.set(18, 26, wh[6])

    # 3) Clear Glass Beaker of Emerald Solution + Stir Rod (x=24..28, y=25..29)
    c.line(27, 23, 25, 28, gl[5])       # diagonal glass stir rod
    c.fill_rect(24, 26, 28, 29, gr[4])
    c.vline(24, 26, 29, gr[5])
    c.hline(24, 28, 26, wh[6])          # beaker rim

    # 4) Tall Crimson-Orange Acid Reagent Bottle & Mini Ring Stand on Right (x=31..35, y=22..29)
    c.hline(32, 34, 22, rd[3])          # red safety cap behind glass sash
    c.hline(32, 34, 23, gl[5])
    c.fill_rect(31, 26, 35, 29, rd[3])
    c.vline(31, 26, 29, rd[5])
    c.fill_rect(32, 27, 34, 28, yl[5])  # yellow hazard diamond label on bottle!

    # --- 5. Half-Lowered Sliding Safety Glass Sash Bar & Diagonal Glass Glints (y=17..25) ---
    # Diagonal specular reflection streaks across the upper safety glass window (y=18..23)
    c.line(11, 22, 15, 18, wh[6])
    c.line(12, 22, 16, 18, wh[5])
    c.line(26, 22, 30, 18, wh[6])
    # Horizontal stainless-steel & dark-rubber Sash Handle Bar at y=24..25!
    c.hline(9, 38, 24, cw[5])
    c.hline(9, 38, 25, kr[2])
    c.fill_rect(20, 24, 27, 25, kr[1])  # central black recessed sash pull grip
    c.hline(21, 26, 24, sl[5])
    # Vertical dark sash guide tracks on inner sides of pilasters (x=9 and x=38)
    c.vline(9, 16, 30, sl[1])
    c.vline(38, 16, 30, sl[1])

    # --- 6. Protruding Dark Airfoil Worktop Sill & Remote Valve Apron (x=4..43, y=31..34) ---
    c.fill_rect(4, 31, 43, 32, kr[0])
    c.hline(5, 42, 31, kr[4])           # 3/4 airfoil front sill bevel highlight!
    # Utility valve control fascia (y=33..34) with color-coded remote gas/water/air knobs
    c.fill_rect(6, 33, 41, 34, cw[2])
    c.hline(6, 41, 33, sl[2])
    c.set(12, 34, yl[5])                # yellow gas remote knob
    c.set(15, 34, gr[4])                # green cold-water remote knob
    c.set(18, 34, bl[4])                # blue vacuum/air remote knob
    c.fill_rect(31, 33, 35, 34, sl[5])  # front AC power duplex socket
    c.set(32, 34, kr[1])
    c.set(34, 34, kr[1])

    # --- 7. Lower Vented Chemical Storage Base Cabinet (x=6..41, y=35..44) ---
    c.hline(6, 41, 35, sl[1])
    # Left & Right grey steel chemical cupboard doors (x=7..23 and x=24..40, y=36..42)
    for dx1, dx2 in ((7, 23), (24, 40)):
        c.stroke_rect(dx1, 36, dx2, 42, sl[1])
        c.fill_rect(dx1 + 1, 37, dx2 - 1, 41, cw[2] if dx1 == 7 else sl[4])
        c.vline(dx1 + 1, 37, 41, cw[4] if dx1 == 7 else cw[2])
        # Louvered chemical ventilation slots near bottom of each door
        c.hline(dx1 + 3, dx2 - 3, 40, sl[2])
        c.hline(dx1 + 3, dx2 - 3, 41, sl[2])

    # Vertical recessed door handles at center (x=22 and x=25, y=38..39)
    c.vline(22, 38, 39, sl[5])
    c.vline(25, 38, 39, sl[5])

    # Yellow/Orange chemical hazard diamond placard on left storage door (x=13..15, y=37..39)
    c.set(14, 37, yl[5])
    c.hline(13, 15, 38, yl[5])
    c.set(14, 38, rd[4])
    c.set(14, 39, ora[4])

    # Dark recessed steel toe-kick plinth at bottom (x=5..42, y=43..44)
    c.hline(6, 41, 43, sl[1])
    c.hline(5, 42, 44, kr[0])

    c.save("jp-j09-fume-hood-chem")


ITEMS = [
    ("jp-j09-science-lab-bench", 4, 2, "B"),
    ("jp-j09-chemistry-flask-set", 3, 2, "B"),
    ("jp-j09-microscope-table", 3, 2, "B"),
    ("jp-j09-specimen-shelf-lab", 3, 3, "A"),
    ("jp-j09-periodic-table-bd", 3, 2, "A"),
    ("jp-j09-telescope-tripod", 2, 3, "A"),
    ("jp-j09-star-chart-globe", 2, 2, "B"),
    ("jp-j09-computer-club-pc", 3, 2, "B"),
    ("jp-j09-robotics-workbench", 3, 2, "B"),
    ("jp-j09-fume-hood-chem", 3, 3, "A"),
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
        "J09 Japanese School Science, Chemistry, Astronomy & Computer Clubs - Batch j09_b03 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_science_lab_bench()
    gen_chemistry_flask_set()
    gen_microscope_table()
    gen_specimen_shelf_lab()
    gen_periodic_table_bd()
    gen_telescope_tripod()
    gen_star_chart_globe()
    gen_computer_club_pc()
    gen_robotics_workbench()
    gen_fume_hood_chem()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
