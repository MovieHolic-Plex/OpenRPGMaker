#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b02
(미술부·서예부·사진부·만화연구부 10종)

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
# 1. jp-j09-art-easel-canvas (32x48, 2x3, Class A)
# 미술부 나무 이젤과 유화 캔버스 (물감 묻은 삼각 나무 이젤·파란 하늘과 해바라기 유화 캔버스·선반 위 붓)
# ==============================================================================
def gen_art_easel_canvas() -> None:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    ora = P["orange"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    pk = P["pink"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow across tripod footprint
    c.shadow_oval(15.5, 43.0, 12.0, 3.2, pv[0], pv[1])
    c.line(7, 44, 15, 39, pv[0])
    c.line(24, 44, 16, 39, pv[0])

    # --- 1. Rear Tripod Support Leg & Central Vertical Spine (3/4 depth offset) ---
    # Rear leg receding back-center (y=34..40, darker wood)
    for y in range(34, 41):
        c.set(15, y, dw[1])
        c.set(16, y, wd[2])
        c.set(17, y, dw[0])
    c.hline(15, 16, 40, dw[0])

    # Central vertical easel mast above & below canvas
    # Top mast block (x=14..17, y=2..9) with 3/4 square top end at y=2..3
    c.fill_rect(14, 2, 17, 9, dw[1])
    c.hline(14, 17, 2, dw[1])
    c.hline(15, 16, 3, cd[6])  # 3/4 top face of mast
    c.vline(15, 4, 8, cd[4])
    c.vline(16, 4, 8, cd[3])
    # Brass wing-nut adjustment screw on mast
    c.set(18, 5, yl[4])
    c.set(18, 6, yl[2])

    # Upper canvas clamp block (x=11..20, y=6..10) with clear 3/4 top surface
    c.fill_rect(11, 6, 20, 10, dw[1])
    c.hline(12, 19, 7, cd[5])  # top surface of clamp
    c.hline(12, 19, 8, cd[6])  # front bevel highlight
    c.hline(12, 19, 9, wd[3])  # clamp front face
    c.set(15, 9, sl[5])        # metal clamp pin

    # Lower central mast & horizontal cross-brace under tray (y=36..42)
    for y in range(36, 42):
        c.set(14, y, dw[1])
        c.set(15, y, cd[3])
        c.set(16, y, wd[3])
        c.set(17, y, dw[0])
    c.hline(9, 22, 39, dw[1])
    c.hline(9, 22, 40, cd[4])
    c.hline(9, 22, 41, wd[2])

    # Two splayed front tripod legs emerging below ledge (y=35..44)
    # Left front leg (x=9..11 at y=35 -> x=5..7 at y=44)
    for step, y in enumerate(range(35, 45)):
        lx = 9 - (step * 4) // 9
        c.set(lx, y, dw[1])
        c.set(lx + 1, y, cd[5] if step % 3 != 1 else cd[4])
        c.set(lx + 2, y, cd[3])
        c.set(lx + 3, y, dw[0])
    c.hline(5, 8, 44, dw[0])
    # Paint flecks on left leg!
    c.set(8, 38, bl[4])
    c.set(7, 41, rd[4])

    # Right front leg (x=20..22 at y=35 -> x=24..26 at y=44)
    for step, y in enumerate(range(35, 45)):
        rx = 19 + (step * 4) // 9
        c.set(rx, y, dw[1])
        c.set(rx + 1, y, cd[4])
        c.set(rx + 2, y, wd[3])
        c.set(rx + 3, y, dw[0])
    c.hline(23, 26, 44, dw[0])
    # Paint flecks on right leg!
    c.set(22, 37, yl[4])
    c.set(24, 42, gr[4])

    # Upper A-frame peeks behind canvas top corners
    c.set(11, 9, cd[3])
    c.set(20, 9, cd[2])

    # --- 2. Stretched Oil-Painting Canvas (x=5..26, y=9..31, Class A 3/4 top edge) ---
    # Canvas outer contour + 3/4 thick linen top stretcher edge (y=9..11)
    c.fill_rect(5, 9, 26, 31, wd[1])
    c.hline(6, 25, 10, wh[5])  # 3/4 top plane of thick stretched linen canvas
    c.hline(6, 25, 11, wh[6])  # crisp front top-edge highlight of canvas!
    # Left lit & right shaded canvas thickness borders
    c.vline(6, 12, 30, wh[5])
    c.vline(25, 12, 30, wh[2])

    # Oil Painting Artwork inside canvas (x=7..24, y=12..30): Blue Sky & Golden Sunflowers
    # Sky gradient (cerulean top -> bright sky horizon)
    for y in range(12, 24):
        sky_c = bl[3] if y < 15 else (bl[4] if y < 19 else bl[5])
        c.hline(7, 24, y, sky_c)
    # Impasto white & cream clouds top-left and right
    c.hline(8, 12, 13, wh[6])
    c.hline(9, 13, 14, gl[6])
    c.set(10, 12, wh[6])
    c.hline(19, 22, 15, wh[6])
    c.hline(20, 23, 16, cr[5])

    # Rolling emerald meadow background (y=23..30)
    for y in range(23, 31):
        g_col = fl[4] if y < 26 else (fl[3] if y < 29 else fl[2])
        c.hline(7, 24, y, g_col)
    c.hline(8, 15, 23, fl[5])

    # Three bold impasto Sunflowers (left tall, center hero, right lower)
    # Stems & leaves first
    c.vline(11, 21, 30, gr[2])
    c.set(10, 26, gr[4])
    c.set(12, 27, fl[5])
    c.vline(16, 19, 30, gr[1])
    c.vline(17, 20, 30, gr[3])
    c.set(15, 25, gr[4])
    c.set(18, 26, fl[5])
    c.vline(21, 23, 30, gr[2])
    c.set(22, 27, gr[4])

    # Left sunflower bloom (center 11, 19)
    c.fill_rect(9, 17, 13, 21, yl[4])
    c.set(11, 16, yl[5])
    c.set(11, 22, yl[3])
    c.set(8, 19, yl[5])
    c.set(14, 19, ora[4])
    c.set(9, 17, yl[5])
    c.set(13, 21, ora[3])
    c.fill_rect(10, 18, 12, 20, wd[2])
    c.set(10, 18, ora[2])

    # Center large hero sunflower bloom (center 16, 17)
    c.fill_rect(14, 15, 19, 20, yl[4])
    c.hline(15, 18, 14, yl[5])
    c.hline(15, 18, 21, ora[4])
    c.vline(13, 16, 19, yl[5])
    c.vline(20, 16, 19, ora[4])
    c.set(14, 15, yl[5])
    c.set(15, 15, yl[5])
    c.fill_rect(15, 16, 18, 19, wd[1])
    c.set(15, 16, ora[2])
    c.set(16, 17, wd[3])

    # Right smaller sunflower bloom (center 21, 22)
    c.fill_rect(20, 21, 23, 24, yl[4])
    c.set(21, 20, yl[5])
    c.set(19, 22, yl[5])
    c.set(23, 23, ora[3])
    c.fill_rect(21, 22, 22, 23, wd[2])

    # --- 3. Wide 3/4 Wooden Easel Shelf Ledge & Brushes (x=3..28, y=30..36) ---
    # 4px top tray plane (y=30..33), 1px front lip bevel (y=34), front fascia (y=35), bottom shadow (y=36)
    _draw_top_plane(c, 3, 30, 28, 35, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)
    c.hline(3, 28, 36, dw[0])
    c.hline(4, 27, 35, cd[3])
    c.set(4, 35, cd[4])

    # Colorful dried paint splatters along the wooden easel tray!
    c.set(5, 32, rd[4])
    c.set(6, 33, rd[3])
    c.set(19, 32, yl[5])
    c.set(20, 32, ora[4])
    c.set(24, 31, bl[4])
    c.set(25, 32, bl[5])
    c.set(22, 35, gr[4])
    c.set(10, 35, yl[4])

    # Two paintbrushes resting horizontally on the shelf ledge + folded wiping cloth
    # Brush 1 (upper, red tip): x=7..16, y=31
    c.hline(7, 13, 31, wd[2])
    c.set(14, 31, sl[5])
    c.set(15, 31, rd[4])
    c.set(16, 31, rd[5])
    # Brush 2 (lower, sky-blue tip): x=9..18, y=32
    c.hline(11, 17, 32, cd[2])
    c.set(10, 32, sl[6])
    c.set(9, 32, bl[4])
    c.set(8, 32, bl[5])
    # Small paint-stained wiping cloth draped over right shelf corner (x=25..27, y=32..35)
    c.fill_rect(25, 32, 27, 34, wh[5])
    c.set(25, 32, wh[6])
    c.set(26, 33, pk[3])
    c.set(26, 35, wh[3])

    c.save("jp-j09-art-easel-canvas")


# ==============================================================================
# 2. jp-j09-plaster-bust-stand (32x48, 2x3, Class A)
# 미술실 데생용 석고상과 받침대 (튼튼한 원목 좌대 위 하얀 고전 데생 석고 흉상 — white plaster statue only!)
# ==============================================================================
def gen_plaster_bust_stand() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]
    sl = P["steel"]

    # Ground contact shadow
    c.shadow_oval(15.5, 44.0, 11.5, 3.0, pv[0], pv[1])

    # --- 1. Sturdy Square Wooden Art-Room Pedestal Stand (x=6..25, y=24..44, Class A) ---
    # Top 3/4 wooden tabletop plinth (y=24..30: 5px top surface y=24..28, bevel y=29, overhang y=30)
    _draw_top_plane(c, 6, 24, 25, 30, dw[1], wd[3], cd[3], cd[4], cd[5], dw[0], grain=True)
    # Subtle white plaster/chalk dust flecks on pedestal top
    c.set(8, 26, wh[4])
    c.set(22, 27, cw[4])
    c.set(10, 28, wh[5])

    # Pedestal main column body (x=8..23, y=31..40) — strictly vertical straight sides!
    for y in range(31, 41):
        for x in range(8, 24):
            if x in (8, 23):
                c.set(x, y, dw[0])
            elif x == 9:
                c.set(x, y, cd[4])
            elif x == 22:
                c.set(x, y, wd[2])
            else:
                c.set(x, y, cd[3] if x < 17 else wd[3])

    # Recessed front architectural panel on pedestal (x=11..20, y=32..39)
    c.stroke_rect(11, 32, 20, 39, wd[1])
    c.hline(12, 19, 39, cd[4])
    c.vline(19, 33, 38, cd[4])
    c.fill_rect(12, 33, 18, 38, wd[3])

    # Small taped white classroom inventory tag ("B-04") on pedestal front
    c.fill_rect(14, 34, 17, 36, wh[5])
    c.set(14, 34, wh[6])
    c.hline(15, 16, 35, sl[2])

    # Stepped wider wooden base plinth at bottom (x=6..25, y=41..44)
    c.fill_rect(6, 41, 25, 44, dw[0])
    c.hline(7, 24, 41, cd[5])  # 3/4 top ledge of base molding
    c.hline(7, 24, 42, cd[4])  # bevel
    for x in range(7, 25):
        c.set(x, 43, cd[3] if x < 17 else wd[2])

    # --- 2. Classical White Gypsum Plaster Cast Bust (x=8..23, y=4..27) ---
    # 100% pure white & coolwhite gypsum ramps ONLY — sculptural truncated shoulders & turned socle!
    # Contact shadow of plaster socle on the wooden tabletop
    c.fill_ellipse(16.2, 26.8, 5.2, 1.8, wd[2])

    # Turned circular plaster socle foot (cx=15.5, y=22..27)
    c.fill_ellipse(15.5, 26.0, 4.4, 1.5, cw[1])
    c.fill_ellipse(15.5, 25.6, 4.0, 1.2, wh[4])
    c.hline(13, 16, 25, wh[6])
    # Narrow turned waist stem of socle (x=13..18, y=23..25)
    c.fill_rect(13, 23, 18, 25, cw[2])
    c.vline(13, 23, 25, cw[0])
    c.vline(18, 23, 25, cw[0])
    c.vline(14, 23, 24, wh[5])
    c.vline(15, 23, 24, wh[6])

    # Angular Carved Truncated Classical Bust Shoulders & Toga Chest Block (x=8..23, y=16..23)
    for y in range(16, 23):
        # Taper slightly toward bottom cut of bust chest block like an authentic Agrippa/Mars gypsum cast
        inset = 0 if y <= 19 else (y - 19)
        lx = 8 + inset
        rx = 23 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 22:
                c.set(x, y, cw[0])
            elif y == 16 and x not in (lx, rx):
                c.set(x, y, cw[1])
            elif x <= lx + 3:
                c.set(x, y, wh[6] if y <= 19 else wh[5])
            elif x <= 16:
                c.set(x, y, wh[5] if y <= 20 else wh[4])
            elif x <= 19:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[2])

    # Top shoulder bevel planes & carved classical toga drapery folds across chest
    c.hline(9, 13, 16, cw[1])
    c.hline(18, 22, 16, cw[1])
    c.hline(9, 13, 17, wh[6])
    c.hline(18, 21, 17, wh[4])
    # Diagonal carved plaster drapery ridges (pure coolwhite/white gypsum planes)
    c.line(10, 18, 17, 21, cw[3])
    c.line(11, 18, 18, 21, wh[6])
    c.line(19, 17, 15, 21, cw[2])
    # Chiseled planar cut edges on left/right shoulder truncations
    c.vline(9, 18, 20, wh[5])
    c.vline(22, 18, 19, cw[1])

    # Sculpted plaster neck & sternocleidomastoid planes (x=13..18, y=14..17)
    c.fill_rect(13, 14, 18, 17, wh[4])
    c.vline(13, 14, 16, cw[1])
    c.vline(18, 14, 16, cw[0])
    c.vline(14, 15, 17, wh[6])
    c.set(16, 15, cw[3])
    c.set(17, 15, cw[2])
    # Cast shadow under chin onto plaster neck
    c.hline(14, 17, 15, cw[2])

    # Classical Greco-Roman Plaster Head (x=11..20, y=4..14)
    # Outer plaster silhouette
    for y in range(5, 14):
        c.set(11, y, cw[1] if y < 10 else cw[0])
        c.set(20, y, cw[0])
    c.hline(12, 19, 4, cw[1])
    c.hline(13, 18, 14, cw[1])

    # Interior planar gypsum facial & hair facets
    for y in range(5, 14):
        for x in range(12, 20):
            if x <= 15:
                c.set(x, y, wh[5])
            elif x <= 17:
                c.set(x, y, wh[4])
            else:
                c.set(x, y, cw[3])

    # Chiseled classical curly gypsum hair mass (y=5..8)
    c.hline(12, 16, 5, wh[6])
    c.set(12, 6, wh[6])
    c.set(14, 6, cw[3])  # sculpted curl hollow
    c.set(15, 6, wh[6])  # curl highlight
    c.set(17, 6, cw[2])  # curl hollow
    c.set(18, 6, wh[4])
    c.set(19, 6, cw[2])
    c.set(11, 7, wh[5])
    c.set(13, 7, cw[3])
    c.set(16, 7, cw[3])
    c.set(19, 7, cw[1])
    c.set(11, 8, wh[6])  # side temple lock
    c.set(20, 8, cw[1])

    # Planar brow ridge, blind recessed gypsum eye sockets (NO pupils!), straight Greek nose & chin
    c.hline(13, 18, 8, wh[6])   # lit forehead plane
    c.set(18, 8, cw[4])
    # Blind plaster eye-socket shadow planes at y=9..10 (pure coolwhite[2], unmistakably solid white stone/plaster)
    c.hline(13, 14, 9, cw[2])
    c.hline(17, 18, 9, cw[2])
    # Straight Greek nose bridge highlight down center (x=15..16, y=9..11)
    c.vline(15, 9, 11, wh[6])
    c.vline(16, 9, 11, cw[3])
    c.set(15, 12, cw[2])        # under-nose shadow facet
    # Sculpted plaster mouth ridge & cleft chin (y=12..14)
    c.hline(14, 17, 13, cw[3])
    c.set(14, 12, wh[6])
    c.set(14, 13, wh[6])        # lit chin facet
    c.set(15, 13, wh[5])

    c.save("jp-j09-plaster-bust-stand")


# ==============================================================================
# 3. jp-j09-still-life-table (48x32, 3x2, Class B)
# 정물화 세팅 테이블 (붉은 천 드레이프·초록 와인병·빨간 사과·레몬·도자기 물병)
# ==============================================================================
def gen_still_life_table() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    ora = P["orange"]
    wh = P["white"]
    cr = P["cream"]
    bl = P["blue"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_oval(23.5, 27.0, 20.0, 3.4, pv[0], pv[1])

    # --- 1. Art Club Wooden Still-Life Table (x=4..43, y=11..28) ---
    # Recessed back legs (3/4 depth offset, darker)
    for lx in (9, 36):
        c.fill_rect(lx, 20, lx + 2, 25, dw[0])
        c.vline(lx + 1, 20, 24, wd[1])

    # Front table legs (x=5..7 and x=40..42, y=19..28)
    for lx in (5, 40):
        c.fill_rect(lx, 19, lx + 2, 28, dw[0])
        c.vline(lx + 1, 20, 27, cd[3] if lx == 5 else wd[3])
        c.set(lx + 1, 20, wd[1])

    # Front wooden apron under tabletop (x=6..41, y=19..20)
    c.fill_rect(6, 19, 41, 20, dw[1])
    c.hline(8, 39, 19, wd[2])

    # 3/4 Orthographic Rectangular Tabletop (y=11..18: 6px top plane y=11..16, bevel y=17, overhang y=18)
    _draw_top_plane(c, 4, 11, 43, 18, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # --- 2. Flowing Crimson Still-Life Drapery Cloth (x=9..35, y=11..24) ---
    # Cloth spread across tabletop (y=11..16) with soft diagonal fold ridges
    for y in range(11, 17):
        lx = 10 - (y - 11) // 3
        rx = 34 + (y - 11) // 3
        for x in range(lx, rx + 1):
            if y == 11:
                c.set(x, y, mp[1])
            elif x in (lx, rx):
                c.set(x, y, mp[1])
            else:
                fold = (x + y * 2) % 6
                if fold in (0, 1):
                    c.set(x, y, rd[3])
                elif fold == 2:
                    c.set(x, y, rd[4])
                elif fold in (3, 4):
                    c.set(x, y, rd[2])
                else:
                    c.set(x, y, mp[2])

    # Cloth overhang cascading over front edge of table (x=11..29, y=17..24)
    hem_y = [21, 22, 23, 24, 24, 23, 22, 23, 24, 24, 23, 22, 21, 22, 23, 23, 22, 21, 20]
    for idx, x in enumerate(range(11, 30)):
        hy = hem_y[idx]
        # Cast shadow on table apron right under hanging cloth
        if hy + 1 <= 25:
            c.set(x, min(hy + 1, 20), dw[0])
        for y in range(17, hy + 1):
            if x in (11, 29) or y == hy:
                c.set(x, y, mp[0])
            elif y == 17:
                # Lit front table-edge roll of the crimson cloth
                c.set(x, y, rd[4] if idx % 4 != 3 else rd[3])
            else:
                pleat = idx % 4
                if pleat == 0:
                    c.set(x, y, rd[3])
                elif pleat == 1:
                    c.set(x, y, rd[4] if y < 20 else rd[3])
                elif pleat == 2:
                    c.set(x, y, mp[2])
                else:
                    c.set(x, y, mp[1])

    # --- 3. Tall Dark-Emerald Glass Wine Bottle (x=17..21, y=2..15) ---
    # Contact shadow on crimson cloth
    c.hline(17, 22, 15, mp[0])
    # Bottle neck & cork lip (x=18..20, y=2..7)
    c.hline(18, 20, 2, rd[2])   # crimson foil capsule top
    c.vline(18, 3, 7, fl[0])
    c.vline(19, 3, 7, gr[3])
    c.vline(20, 3, 7, fl[1])
    c.set(19, 3, rd[4])         # foil highlight
    c.set(19, 5, gr[5])         # neck glass glint
    # Bottle shoulders & cylindrical body (x=17..21, y=7..15)
    for y in range(8, 15):
        c.set(17, y, fl[0])
        c.set(18, y, gr[4] if y < 13 else gr[3])
        c.set(19, y, gr[2])
        c.set(20, y, fl[2])
        c.set(21, y, fl[0])
    c.set(18, 7, gr[3])
    c.set(20, 7, fl[1])
    # Crisp vertical glass specular reflection
    c.vline(18, 8, 10, gr[5])
    c.set(18, 8, wh[6])
    # Vintage cream paper wine label (x=18..20, y=11..13)
    c.fill_rect(18, 11, 20, 13, cr[5])
    c.set(18, 11, wh[6])
    c.set(19, 12, rd[3])
    c.hline(18, 20, 15, fl[0])

    # --- 4. Glazed Ceramic Water Pitcher (x=27..35, y=5..16) ---
    # Contact shadow on cloth/wood
    c.hline(27, 34, 16, mp[0])
    # Curved ceramic handle on right (x=33..35, y=7..13)
    c.hline(33, 35, 7, bl[1])
    c.vline(35, 8, 12, bl[1])
    c.vline(34, 8, 12, wh[4])
    c.set(34, 8, wh[6])
    c.hline(33, 34, 12, bl[1])
    # Rounded glazed pitcher belly (x=27..33, y=9..15)
    for y in range(9, 16):
        lx = 28 if y in (9, 15) else 27
        rx = 32 if y in (9, 15) else 33
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 15:
                c.set(x, y, bl[1])
            elif x <= lx + 2:
                c.set(x, y, wh[6] if y < 14 else wh[5])
            elif x <= 31:
                c.set(x, y, cr[6] if y < 14 else wh[4])
            else:
                c.set(x, y, wh[2])
    # Decorative cobalt-blue ceramic stripe around pitcher belly at y=12..13
    c.hline(28, 32, 12, bl[4])
    c.set(28, 12, bl[5])
    c.set(32, 12, bl[2])
    # Pitcher neck & 3/4 elliptical pouring spout rim (x=27..33, y=5..8)
    c.fill_rect(28, 6, 32, 8, wh[5])
    c.vline(28, 6, 8, bl[1])
    c.vline(32, 6, 8, bl[1])
    c.set(27, 6, wh[6])  # pouring spout lip jutting left
    c.set(27, 5, bl[1])
    c.hline(28, 32, 5, bl[1])
    c.hline(28, 31, 6, gl[2])   # dark 3/4 interior opening of pitcher mouth
    c.hline(28, 31, 7, wh[6])   # front rim highlight

    # --- 5. Red Apples & Bright Lemon (foreground still-life fruit) ---
    # Left Red Apple (x=11..15, y=11..15)
    c.fill_ellipse(13.0, 13.2, 2.2, 2.0, mp[0])
    c.fill_ellipse(12.8, 13.0, 1.7, 1.5, rd[3])
    c.set(12, 12, rd[5])
    c.set(12, 13, rd[4])
    c.set(13, 11, dw[1])  # stem
    c.set(14, 11, gr[4])  # tiny leaf

    # Front-Center Red Apple in front of bottle & pitcher (x=22..26, y=12..16)
    c.fill_ellipse(24.0, 14.2, 2.3, 2.0, mp[0])
    c.fill_ellipse(23.8, 14.0, 1.8, 1.5, rd[4])
    c.set(23, 13, wh[6])  # glossy apple highlight
    c.set(24, 15, rd[2])
    c.set(24, 12, dw[1])

    # Right Yellow Lemon on tabletop (x=36..40, y=12..15)
    c.hline(36, 40, 15, wd[2])
    c.fill_rect(36, 13, 40, 14, yl[1])
    c.hline(37, 39, 12, yl[2])
    c.hline(37, 39, 13, yl[5])
    c.hline(37, 39, 14, yl[4])
    c.set(36, 13, yl[5])  # pointed lemon tip left
    c.set(40, 14, yl[3])  # pointed lemon tip right
    c.set(37, 13, wh[6])  # citrus sheen

    c.save("jp-j09-still-life-table")


# ==============================================================================
# 4. jp-j09-paint-supply-rack (48x32, 3x2, Class B)
# 물감·캔버스 보관 선반 (물감 얼룩 묻은 원목 미술 선반·알록달록 물감 튜브·붓통·세워둔 캔버스)
# ==============================================================================
def gen_paint_supply_rack() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    sl = P["steel"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadow under cabinet & canvas cradle
    c.shadow_rect(3, 25, 45, 29, pv[0], pv[1])

    # --- 1. Main Paint-Splattered Wooden Art Supply Cabinet (x=4..32, y=6..28) ---
    # 3/4 Top Plane of Cabinet (y=6..12: 5px top surface y=6..10, bevel y=11, eave y=12)
    _draw_top_plane(c, 4, 6, 32, 12, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)
    # Colorful paint stains on cabinet top!
    c.set(6, 8, rd[4])
    c.set(7, 9, rd[3])
    c.set(19, 9, yl[5])
    c.set(29, 8, bl[4])
    c.set(30, 9, tl[4])

    # Cabinet Front Frame, Middle Shelf & Vertical Divider (x=4..32, y=13..28)
    c.fill_rect(4, 13, 32, 28, dw[0])
    # Outer left & right wooden stiles
    c.vline(5, 13, 27, cd[4])
    c.vline(31, 13, 27, wd[3])
    # Center vertical partition (x=18)
    c.vline(18, 13, 26, cd[3])
    # Middle horizontal shelf bar (y=19..20) & bottom plinth (y=26..27)
    c.hline(5, 31, 19, cd[5])
    c.hline(5, 31, 20, wd[2])
    c.hline(5, 31, 26, cd[5])
    c.hline(5, 31, 27, wd[3])
    # Paint drips on front shelf edge!
    c.set(9, 19, pk[4])
    c.set(10, 20, pk[3])
    c.set(23, 19, gr[4])
    c.set(27, 27, yl[4])

    # Dark interior cubbies:
    # Upper-Left (x=6..17, y=13..18): Colorful Acrylic & Oil Paint Tubes in Compartments!
    c.fill_rect(6, 13, 17, 18, dw[1])
    tube_cols = [rd[4], ora[4], yl[5], gr[4], tl[4], bl[4], pk[4], rd[3], yl[4], bl[5]]
    for idx, tx in enumerate(range(7, 17)):
        tc = tube_cols[idx]
        c.vline(tx, 15, 17, tc)
        c.set(tx, 18, wh[6])  # tiny white screw cap at front of each paint tube!
    # Second row of tubes stacked slightly higher behind
    for idx, tx in enumerate(range(7, 16, 2)):
        c.hline(tx, tx + 1, 14, tube_cols[(idx + 3) % len(tube_cols)])

    # Upper-Right (x=19..30, y=13..18): Row of Glass Pigment Jars & Acrylic Bottles
    c.fill_rect(19, 13, 30, 18, dw[1])
    jar_specs = [(20, rd[4]), (23, yl[4]), (26, bl[4]), (29, gr[4])]
    for jx, jc in jar_specs:
        c.fill_rect(jx, 15, jx + 1, 18, jc)
        c.hline(jx, jx + 1, 14, wh[6])  # white jar lid

    # Lower-Left (x=6..17, y=21..25): Stacked Wooden Palettes & Watercolor Tin Boxes
    c.fill_rect(6, 21, 17, 25, dw[1])
    c.hline(7, 12, 25, cd[5])
    c.hline(7, 12, 24, cd[6])  # wooden palettes
    c.set(9, 24, rd[4])
    c.set(11, 24, bl[4])
    c.fill_rect(13, 22, 16, 25, bl[3])  # blue metal Holbein watercolor box stack
    c.hline(13, 16, 22, bl[5])
    c.hline(7, 11, 22, rd[3])  # crimson pastel box

    # Lower-Right (x=19..30, y=21..25): Bulk White Gesso & Modeling Paste Tubs
    c.fill_rect(19, 21, 30, 25, dw[1])
    for gx, lbl in ((20, bl[4]), (25, rd[3])):
        c.fill_rect(gx, 22, gx + 3, 25, wh[5])
        c.hline(gx, gx + 3, 21, wh[6])
        c.vline(gx + 3, 22, 25, cw[3])
        c.hline(gx + 1, gx + 2, 23, lbl)

    # --- 2. Brush Jars & Turpentine / Linseed Bottles atop Cabinet (y=1..9) ---
    # Brush Jar 1 (x=7..10, y=1..9): Ceramic cup packed with long paintbrushes
    c.vline(7, 2, 4, wd[3])
    c.set(7, 1, rd[4])     # red-dipped bristle tip
    c.vline(8, 1, 4, cd[5])
    c.set(8, 1, yl[5])     # yellow-dipped bristle tip
    c.vline(9, 2, 4, dw[2])
    c.set(9, 2, bl[4])     # blue bristle tip
    c.vline(10, 3, 4, gr[4])
    c.fill_rect(7, 5, 10, 9, wh[5])
    c.vline(7, 5, 9, cw[1])
    c.vline(10, 5, 9, cw[2])
    c.hline(7, 10, 5, wh[6])
    c.set(8, 7, bl[4])     # paint smudge on jar

    # Brush Jar 2 (x=12..15, y=2..9): Clear glass jam-jar with brushes
    c.vline(13, 2, 4, cd[4])
    c.set(13, 1, cr[6])    # fan/hog brush head
    c.set(12, 1, cr[5])
    c.vline(14, 2, 4, rd[3])
    c.fill_rect(12, 5, 15, 9, gl[5])
    c.vline(12, 5, 8, gl[6])
    c.vline(15, 5, 8, gl[2])
    c.hline(12, 15, 9, gl[2])

    # Amber Glass Linseed Oil Bottle (x=18..21, y=3..9)
    c.hline(19, 20, 3, wh[6])  # cap
    c.fill_rect(18, 5, 21, 9, ora[3])
    c.vline(18, 5, 8, ora[5])
    c.vline(21, 5, 8, wd[1])
    c.hline(19, 20, 4, ora[4])
    c.hline(19, 20, 7, cr[6])  # tiny label

    # Rectangular Metal Turpentine Can (x=23..28, y=3..9)
    c.set(24, 2, rd[4])        # red spout cap
    c.fill_rect(23, 3, 28, 9, sl[1])
    c.hline(24, 27, 3, sl[6])  # 3/4 tin top
    c.fill_rect(24, 4, 27, 8, sl[4])
    c.vline(24, 4, 8, sl[5])
    c.hline(24, 27, 6, bl[3])  # blue solvent stripe

    # --- 3. Vertical Canvas Storage Slot Rack on Right (x=33..44, y=7..28) ---
    # Wooden floor cradle frame (x=33..44, y=21..28)
    c.fill_rect(33, 23, 44, 28, dw[0])
    c.hline(34, 43, 24, cd[4])
    c.hline(34, 43, 26, wd[3])
    c.vline(34, 18, 27, cd[5])  # left upright post
    c.vline(43, 18, 27, cd[4])  # right upright post

    # Three Upright Stretched Canvases slotted vertically side-by-side (x=35..42, y=7..25)
    # Canvas 1 (leftmost, white primed gesso linen): x=35..36, y=8..24
    c.vline(35, 8, 24, wh[6])
    c.vline(36, 8, 24, cw[3])
    c.set(35, 7, cd[5])
    # Canvas 2 (middle, warm raw linen + wooden stretcher): x=37..39, y=7..24
    c.vline(37, 7, 24, dw[1])
    c.vline(38, 7, 24, cr[5])
    c.vline(39, 7, 24, cd[4])
    c.hline(38, 39, 7, cr[6])
    # Canvas 3 (rightmost, slightly angled showing colorful painted front preview): x=40..42, y=9..24
    c.vline(40, 9, 24, wh[6])
    c.vline(41, 9, 16, gl[5])  # painted sky strip visible
    c.vline(41, 17, 24, gr[4]) # painted meadow strip visible
    c.set(41, 15, yl[5])       # painted sun/flower accent
    c.vline(42, 9, 24, wd[2])

    c.save("jp-j09-paint-supply-rack")


# ==============================================================================
# 5. jp-j09-art-sink-splatter (48x32, 3x2, Class B)
# 물감 얼룩 미술실 세면대 (색색 물감 자국 묻은 도자기 미술실 세면대·크롬 수도꼭지·붓 담근 물통)
# ==============================================================================
def gen_art_sink_splatter() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows under sink legs & yellow rinse bucket
    c.shadow_rect(4, 25, 35, 29, pv[0], pv[1])
    c.shadow_oval(40.0, 27.2, 4.8, 2.2, pv[0], pv[1])

    # --- 1. Under-Sink Steel Support Legs & Chrome S-Trap Drain Pipe (y=21..28) ---
    # Back support legs (darker, offset inward)
    c.fill_rect(8, 21, 9, 26, sl[1])
    c.fill_rect(30, 21, 31, 26, sl[1])
    # Front painted steel legs (x=5..7 and x=32..34, y=21..28)
    for lx in (5, 32):
        c.fill_rect(lx, 21, lx + 2, 28, sl[0])
        c.vline(lx + 1, 21, 27, sl[4])
        c.set(lx + 2, 27, sl[2])
    # Under-sink slatted wooden duckboard shelf (x=8..31, y=25..26)
    c.hline(8, 31, 25, cd[4])
    c.hline(8, 31, 26, wd[2])
    # Chrome U-bend / S-trap drain plumbing in center (x=17..22, y=21..26)
    c.fill_rect(18, 21, 19, 24, sl[4])
    c.set(18, 22, sl[6])
    c.hline(18, 21, 24, sl[5])
    c.hline(18, 21, 25, sl[2])
    c.vline(21, 22, 24, sl[3])

    # --- 2. Raised Ceramic Backsplash & Dual Chrome Gooseneck Taps (x=4..35, y=3..9) ---
    c.fill_rect(4, 4, 35, 9, cw[0])
    c.hline(5, 34, 5, wh[6])   # 3/4 top plane of ceramic backsplash
    c.hline(5, 34, 6, wh[5])
    for x in range(5, 35):
        c.set(x, 7, cw[4] if (x - 5) % 6 != 0 else cw[2])  # subtle tile joint lines
        c.set(x, 8, cw[3] if (x - 5) % 6 != 0 else cw[2])

    # Paint handprint/splatter smudges on backsplash tile
    c.set(9, 7, pk[4])
    c.set(19, 7, yl[4])
    c.set(20, 8, ora[4])
    c.set(31, 7, bl[4])

    # Two Chrome School Utility Faucets mounted at x=13 and x=26
    for fx in (13, 26):
        # Wall flange & valve cross-handle
        c.fill_rect(fx - 1, 6, fx + 1, 8, sl[2])
        c.set(fx, 6, sl[6])
        c.set(fx - 2, 7, sl[5])
        c.set(fx - 1, 7, bl[4] if fx == 26 else rd[4])  # color tap cap
        # Curved chrome spout arching forward into basin (y=3..9)
        c.vline(fx, 3, 6, sl[5])
        c.set(fx + 1, 3, sl[6])
        c.vline(fx + 2, 4, 7, sl[5])
        c.vline(fx + 3, 5, 7, sl[2])
        c.set(fx + 2, 8, sl[6])  # spout nozzle tip
    # Glistening cyan water droplet falling from left faucet
    c.set(15, 10, gl[6])
    c.set(15, 12, gl[5])

    # --- 3. Wide 3/4 Ceramic Utility Trough Sink Basin (x=4..35, y=9..21) ---
    c.fill_rect(4, 9, 35, 21, cw[0])
    # Thick white ceramic outer top rim (left x=5..6, right x=33..34, front y=16..17)
    c.fill_rect(5, 9, 34, 17, wh[5])
    c.hline(5, 34, 9, cw[2])
    c.vline(5, 10, 16, wh[6])
    c.hline(5, 34, 16, wh[6])  # bright 3/4 front ceramic rim bevel!
    c.hline(5, 34, 17, wh[4])

    # Sunken Interior Ceramic Trough (x=7..32, y=10..15)
    c.fill_rect(7, 10, 32, 11, cw[2])  # inner back wall of basin
    c.fill_rect(7, 12, 32, 15, cw[4])  # basin floor
    # Pooled rinse water swirl around central stainless drain (x=13..24, y=12..15)
    c.fill_rect(13, 13, 24, 15, gl[5])
    c.hline(15, 22, 14, gl[6])
    c.fill_rect(18, 13, 19, 14, sl[1])  # drain strainer
    c.set(18, 13, sl[4])

    # Vivid Rainbow Paint Streaks & Splatters inside the white ceramic trough!
    c.line(11, 11, 14, 14, rd[4])
    c.set(12, 13, pk[4])
    c.line(21, 11, 24, 14, bl[4])
    c.set(25, 13, tl[4])
    c.set(16, 12, yl[5])
    c.set(17, 12, ora[4])

    # Plastic brush-soaking cup sitting inside left corner of sink (x=8..10, y=9..14)
    c.fill_rect(8, 11, 10, 14, tl[3])
    c.vline(8, 11, 14, tl[5])
    c.vline(8, 8, 10, wd[3])   # brush handle sticking out
    c.set(8, 7, yl[5])
    c.vline(10, 8, 10, cd[4])
    c.set(10, 8, rd[4])
    # Green scrubbing sponge & bar of soap on right rim (x=29..32, y=14..16)
    c.fill_rect(29, 14, 31, 15, gr[4])
    c.set(29, 14, gr[5])

    # Front Ceramic Sink Apron Face (x=5..34, y=18..20) with Colorful Paint Drips!
    for y in range(18, 21):
        for x in range(5, 35):
            c.set(x, y, wh[4] if x < 24 else cw[3])
    c.hline(5, 34, 18, cw[2])  # subtle under-lip crease
    # Iconic art-room colorful paint drips running over the white ceramic front apron!
    c.vline(11, 16, 19, rd[4])
    c.set(12, 17, rd[3])
    c.vline(17, 17, 20, yl[4])
    c.set(18, 17, ora[4])
    c.vline(23, 16, 19, bl[4])
    c.vline(24, 17, 18, tl[4])
    c.set(29, 18, pk[4])

    # --- 4. Bright Yellow Plastic Paint-Rinse Bucket on Floor Right (x=36..44, y=16..27) ---
    # Cylindrical yellow plastic bucket body
    for y in range(18, 27):
        inset = 1 if y >= 24 else 0
        lx = 36 + inset
        rx = 44 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 26:
                c.set(x, y, yl[0])
            elif x <= lx + 2:
                c.set(x, y, yl[5] if y < 24 else yl[4])
            elif x <= 41:
                c.set(x, y, yl[4])
            else:
                c.set(x, y, yl[2])
    # Blue & red paint drips down outside of yellow bucket
    c.vline(39, 20, 23, bl[4])
    c.set(41, 21, rd[4])
    # Curved silver wire bail handle draping down front
    c.hline(38, 42, 22, sl[5])
    c.set(37, 21, sl[4])
    c.set(43, 21, sl[3])
    # 3/4 Elliptical Open Top Rim filled with turquoise rinse water (cx=40.0, cy=18.0)
    c.fill_ellipse(40.0, 18.0, 4.3, 2.0, yl[1])
    c.fill_ellipse(40.0, 18.0, 3.4, 1.3, tl[3])
    c.hline(38, 41, 18, gl[5])  # water surface highlight
    c.hline(37, 42, 19, yl[5])  # front plastic rim highlight
    # Long paintbrush leaning out of bucket rim
    c.line(41, 18, 44, 13, wd[3])
    c.set(44, 13, cd[5])

    c.save("jp-j09-art-sink-splatter")


# ==============================================================================
# 6. jp-j09-darkroom-enlarger (48x32, 3x2, Class B)
# 사진부 암실 확대기와 붉은 안전등 (필름 확대기 기둥·붉게 빛나는 암실 안전등·흰 현상액 트레이 3개)
# ==============================================================================
def gen_darkroom_enlarger() -> None:
    c = Canvas(48, 32)
    asp = P["asphalt"]
    kr = P["kuro"]
    sl = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    ora = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    gl = P["glass"]
    cr = P["cream"]
    cd = P["cedar"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 44, 29, pv[0], pv[1])

    # --- 1. Darkroom Matte-Slate Worktable (x=3..44, y=12..28) ---
    # Back table legs (recessed, darker)
    for lx in (8, 37):
        c.fill_rect(lx, 21, lx + 1, 25, kr[0])
    # Front steel/wood darkroom table legs (x=5..7 and x=40..42, y=20..28)
    for lx in (5, 40):
        c.fill_rect(lx, 20, lx + 2, 28, kr[0])
        c.vline(lx + 1, 21, 27, asp[3])
    # Under-table chemical bottle storage shelf bar (x=7..40, y=24..25)
    c.hline(7, 40, 24, asp[3])
    c.hline(7, 40, 25, kr[1])
    # Two dark brown amber chemical jugs stored on lower shelf (x=11..14, x=16..19)
    for bx, cap_c in ((11, rd[4]), (16, wh[5])):
        c.fill_rect(bx, 21, bx + 2, 24, mp[1])
        c.set(bx, 22, ora[3])
        c.set(bx + 1, 21, cap_c)

    # Front table apron (x=6..41, y=20)
    c.hline(6, 41, 20, kr[1])

    # 3/4 Orthographic Matte Darkroom Tabletop (y=12..19: 6px top plane y=12..17, bevel y=18, overhang y=19)
    _draw_top_plane(c, 3, 12, 44, 19, kr[0], asp[1], asp[2], asp[3], asp[4], kr[0], grain=False)
    # Subtle warm ruby safelight reflection tint on center-right tabletop behind trays
    c.hline(20, 31, 13, mp[1])
    c.hline(22, 29, 12, mp[2])

    # --- 2. Tall Vertical Film Enlarger on Left (x=5..17, y=1..17) ---
    # White masking easel baseboard on tabletop (x=5..16, y=13..17)
    c.fill_rect(5, 13, 16, 17, kr[1])
    c.fill_rect(6, 14, 15, 16, wh[6])    # photo paper sheet held in easel!
    c.hline(6, 15, 13, yl[4])            # yellow steel easel masking blade
    c.vline(6, 13, 16, yl[3])
    # Faint projected warm exposure image on the easel paper
    c.fill_rect(9, 14, 14, 15, cr[5])
    c.set(11, 15, sl[3])

    # Sturdy angled/vertical chrome steel enlarger column mounted to baseboard rear (x=7..9, y=1..13)
    c.fill_rect(7, 11, 10, 13, kr[2])    # heavy die-cast column base mount on easel
    c.hline(7, 10, 11, sl[4])
    c.vline(7, 2, 11, kr[0])
    c.vline(8, 1, 11, sl[5])
    c.vline(9, 1, 11, sl[2])
    c.set(8, 1, sl[6])
    # Elevation rack teeth & friction hand-crank knob
    for ry in range(3, 10, 2):
        c.set(8, ry, sl[6])
    c.hline(5, 7, 6, sl[4])
    c.set(5, 6, kr[2])

    # Iconic Enlarger Condenser Lamp Head, Pleated Bellows & Lens (x=10..16, y=1..10)
    # Twin parallel support arms connecting column to enlarger head
    c.hline(9, 11, 4, sl[5])
    c.hline(9, 11, 7, sl[3])
    # Upper cylindrical condenser lamphouse (x=11..16, y=1..5)
    c.fill_rect(11, 1, 16, 5, kr[1])
    c.hline(12, 15, 1, kr[4])   # 3/4 top cap of enlarger lamp dome
    c.hline(12, 15, 2, kr[5])   # front-top rim bevel of condenser dome
    c.vline(12, 3, 5, kr[3])
    c.vline(15, 3, 5, kr[2])
    # Negative film strip sticking out sides of negative carrier stage at y=6!
    c.hline(10, 17, 6, sl[5])
    c.set(10, 6, ora[3])        # 35mm amber negative strip tail left
    c.set(17, 6, ora[3])        # 35mm negative strip tail right
    # Tapered pleated black bellows cone (x=11..16, y=7..8)
    c.hline(11, 16, 7, kr[0])
    c.hline(12, 15, 8, kr[2])
    # Objective lens turret & glowing lens aperture at bottom (x=13..14, y=9..10)
    c.fill_rect(13, 9, 14, 10, sl[3])
    c.set(13, 10, wh[6])        # glowing enlarger lens aperture dot!

    # --- 3. Glowing Red Darkroom Safelight Lamp (center-back, x=23..30, y=2..12) ---
    # Heavy circular dark metal base & upright stand post behind middle tray (x=26..27, y=8..12)
    c.hline(25, 28, 12, kr[2])
    c.vline(26, 7, 11, kr[3])
    c.vline(27, 7, 11, kr[1])
    # Angled dark metal lamp hood + radiant glowing ruby-red safelight dome (x=23..29, y=2..8)
    c.fill_rect(24, 2, 28, 4, kr[1])
    c.hline(25, 27, 2, kr[4])
    # Radiant ruby safelight filter face (x=23..29, y=4..8)
    c.fill_rect(23, 4, 29, 8, mp[1])
    c.fill_rect(24, 4, 28, 7, rd[3])
    c.fill_rect(25, 5, 27, 7, rd[4])
    c.set(26, 5, ora[5])        # hot glowing ruby filament core!
    c.set(25, 6, rd[5])
    c.set(27, 6, rd[5])
    c.hline(24, 28, 8, rd[2])

    # --- 4. Three Distinct White Chemical Developing Trays with 1px Tabletop Separation ---
    # Tray 1 (Developer, x=18..24), Tray 2 (Stop Bath, x=26..32), Tray 3 (Fixer, x=34..40)
    trays = [
        (18, 24, cr[4], cr[5], True, False),   # Developer tray with emerging B&W print
        (26, 32, pk[3], rd[4], False, True),   # Stop-bath tray tinted ruby by safelight + bamboo tongs
        (34, 40, gl[5], gl[6], True, False),   # Clear fixer tray with crisp B&W print
    ]
    for tx1, tx2, liq_dk, liq_lt, has_print, has_tongs in trays:
        # 1px dark contact shadow on tabletop between trays
        c.vline(tx2 + 1, 14, 17, kr[0])
        # Crisp white plastic 3/4 tray walls
        c.fill_rect(tx1, 13, tx2, 17, cw[1])
        c.hline(tx1, tx2, 13, wh[5])           # back tray rim
        c.vline(tx1, 13, 16, wh[6])            # left tray rim
        c.vline(tx2, 13, 16, wh[4])            # right tray rim
        c.hline(tx1, tx2, 16, wh[6])           # bright 3/4 front tray lip!
        c.hline(tx1 + 1, tx2 - 1, 17, cw[3])   # tray front wall thickness
        # Chemical bath interior (tx1+1..tx2-1, y=14..15)
        c.fill_rect(tx1 + 1, 14, tx2 - 1, 15, liq_dk)
        c.set(tx1 + 1, 14, liq_lt)
        if has_print:
            # Submerged miniature B&W photograph developing in bath
            c.fill_rect(tx1 + 2, 14, tx2 - 2, 15, wh[5])
            c.set(tx1 + 2, 14, kr[2])
            c.set(tx1 + 3, 15, sl[3])
        if has_tongs:
            # Bamboo darkroom print tongs resting diagonally on tray corner
            c.line(tx2 - 2, 15, tx2 + 1, 12, cd[5])
            c.set(tx2, 12, cd[6])

    c.save("jp-j09-darkroom-enlarger")


# ==============================================================================
# 7. jp-j09-photo-drying-line (48x32, 3x2, Class A)
# 암실 흑백 사진 건조 줄 (나무 기둥 사이 빨랫줄에 나무 집게로 매단 흑백 사진 인화지 5장)
# ==============================================================================
def gen_photo_drying_line() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sl = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    ora = P["orange"]
    pv = P["pavement"]

    # Ground contact shadows under both wooden post stands + faint drip-mat bar between them
    c.shadow_oval(5.5, 27.5, 4.5, 2.2, pv[0], pv[1])
    c.shadow_oval(41.5, 27.5, 4.5, 2.2, pv[0], pv[1])
    c.shadow_rect(9, 26, 38, 28, pv[1], None)

    # Narrow dark rubber/plastic darkroom drip tray runner on floor under the hanging wet prints
    c.fill_rect(9, 25, 38, 27, kr[1])
    c.hline(10, 37, 25, sl[3])
    c.hline(10, 37, 26, gl[3])  # faint wet sheen in drip runner
    c.set(17, 26, gl[5])
    c.set(29, 26, gl[5])

    # --- 1. Left & Right Freestanding Wooden Drying Posts (Class A 3/4 bases & caps) ---
    for px in (3, 39):
        # 3/4 Block Wooden Stand Base (px-1..px+5, y=23..28)
        _draw_top_plane(c, px - 1, 23, px + 5, 27, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=False)
        c.hline(px - 1, px + 5, 28, dw[0])
        c.hline(px, px + 4, 27, wd[3])

        # Vertical Square Cedar Post (px+1..px+3, y=4..24) with 3/4 square top cap (y=4..6)
        c.fill_rect(px, 4, px + 4, 24, dw[1])
        c.hline(px + 1, px + 3, 5, cd[5])  # 3/4 top face of wooden post
        c.hline(px + 1, px + 3, 6, cd[6])  # front top bevel of wooden post
        for y in range(7, 24):
            c.set(px + 1, y, cd[5])
            c.set(px + 2, y, cd[4])
            c.set(px + 3, y, wd[3])

    # Screw-eye metal hooks on inner sides of posts (y=8)
    c.set(8, 8, sl[5])
    c.set(38, 8, sl[5])

    # --- 2. Horizontal Steel Drying Wire with Gentle 1px Catenary Sag (x=8..38, y=8..9) ---
    for x in range(8, 39):
        wy = 8 if (x <= 13 or x >= 34) else 9
        c.set(x, wy, sl[5] if x % 2 == 0 else sl[4])
        c.set_if_empty(x, wy + 1, pv[1] if 14 <= x <= 33 else TRANSPARENT)
    # Clean remove any accidental floating shadow pixel under wire: keep air crisp!
    for x in range(8, 39):
        wy = 8 if (x <= 13 or x >= 34) else 9
        if c.get(x, wy + 1) == pv[1]:
            c.set(x, wy + 1, TRANSPARENT)

    # --- 3. Five Freshly Developed B&W Photographic Prints Clipped with Wooden Clothespins ---
    # Print X ranges (5px wide each, 1px crisp air gap between every print):
    # #1: 9..13 | #2: 15..19 | #3: 21..25 | #4: 27..31 | #5: 33..37
    prints = [
        (9, 10, 19, "mountain"),   # #1: Mt. Fuji & bright sky B&W landscape
        (15, 11, 20, "portrait"),  # #2: Clubroom / window silhouette B&W shot
        (21, 11, 21, "cat"),       # #3: Vertical B&W stray cat on school steps
        (27, 11, 20, "train"),     # #4: Railway crossing & utility pole B&W shot
        (33, 10, 19, "tree"),      # #5: Lone cherry/keyaki tree against bright clouds
    ]

    for x1, y1, y2, motif in prints:
        x2 = x1 + 4
        cx = x1 + 2
        wy = 8 if (cx <= 13 or cx >= 34) else 9

        # Crisp White Photographic Paper Border (x1..x2, y1..y2)
        c.fill_rect(x1, y1, x2, y2, wh[6])
        # Subtle right/bottom 1px paper edge shading so white border pops cleanly
        c.vline(x2, y1 + 1, y2, cw[3])
        c.hline(x1 + 1, x2, y2, cw[3])

        # Inner 3x(h-2) B&W Monochrome Silver-Gelatin Image Area (x1+1..x2-1, y1+1..y2-1)
        ix1, ix2 = x1 + 1, x2 - 1
        iy1, iy2 = y1 + 1, y2 - 1

        if motif == "mountain":
            c.fill_rect(ix1, iy1, ix2, iy1 + 2, cw[4])
            c.set(ix1, iy1, wh[6])
            c.set(ix1 + 1, iy1 + 2, wh[6])  # snow cap
            c.hline(ix1, ix2, iy1 + 3, sl[3])
            c.fill_rect(ix1, iy1 + 4, ix2, iy2, kr[2])
            c.set(ix2, iy2, kr[1])
        elif motif == "portrait":
            c.fill_rect(ix1, iy1, ix2, iy2, sl[4])
            c.vline(ix1, iy1, iy2, wh[5])  # bright sunlit window frame left
            c.fill_rect(ix1 + 1, iy1 + 2, ix2, iy2, kr[1])
            c.set(ix1 + 1, iy1 + 1, kr[2])
        elif motif == "cat":
            c.fill_rect(ix1, iy1, ix2, iy2, cw[4])
            c.hline(ix1, ix2, iy2, sl[2])
            # Little black cat silhouette sitting in center
            c.set(ix1 + 1, iy1 + 2, kr[1])
            c.fill_rect(ix1 + 1, iy1 + 3, ix1 + 2, iy2 - 1, kr[0])
            c.set(ix1, iy2 - 1, kr[1])  # tail
        elif motif == "train":
            c.fill_rect(ix1, iy1, ix2, iy1 + 2, wh[5])
            c.vline(ix2, iy1, iy2, kr[1])  # utility pole
            c.hline(ix1, ix2, iy1 + 3, kr[2])
            c.fill_rect(ix1, iy1 + 4, ix2 - 1, iy2, sl[3])
            c.set(ix1 + 1, iy1 + 4, wh[6])  # train headlight glint
        elif motif == "tree":
            c.fill_rect(ix1, iy1, ix2, iy1 + 3, cw[4])
            c.fill_rect(ix1, iy1 + 1, ix1 + 1, iy1 + 3, kr[1])  # dark foliage crown
            c.set(ix2, iy1 + 2, kr[2])
            c.vline(ix1 + 1, iy1 + 4, iy2, kr[0])  # trunk
            c.hline(ix1, ix2, iy2, sl[2])

        # Wooden Clothespin clipping top center onto drying wire (cx, wy-1..y1+1)
        c.vline(cx, wy - 1, y1 + 1, cd[6])
        c.set(cx, wy, sl[4])       # tiny metal spring coil on clothespin
        c.set(cx + 1, wy - 1, ora[3])
        c.set(cx + 1, y1, wd[3])

    # Tiny glistening water droplet hanging off bottom corner of middle print #3
    c.set(25, 22, gl[6])

    c.save("jp-j09-photo-drying-line")


# ==============================================================================
# 8. jp-j09-manga-club-desk (48x32, 3x2, Class B)
# 만화연구부 작화 책상 (빛나는 LED 라이트패드·잉크 칠한 만화 원고지·G펜·먹물병·스크린톤, NO people!)
# ==============================================================================
def gen_manga_club_desk() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    sl = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    ora = P["orange"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 44, 29, pv[0], pv[1])

    # --- 1. Wooden Manga Club Drafting Desk (x=3..44, y=7..28, ZERO people!) ---
    # Recessed back desk legs (x=8..9 and x=38..39, y=22..25)
    for lx in (8, 38):
        c.fill_rect(lx, 22, lx + 1, 25, dw[0])

    # Front desk legs (x=5..7 and x=40..42, y=21..28)
    for lx in (5, 40):
        c.fill_rect(lx, 21, lx + 2, 28, dw[0])
        c.vline(lx + 1, 22, 27, cd[4] if lx == 5 else wd[3])

    # Front desk apron with two slim manuscript drawers (x=7..40, y=19..21)
    c.fill_rect(7, 19, 40, 21, dw[1])
    c.fill_rect(9, 19, 22, 20, wd[3])
    c.fill_rect(25, 19, 38, 20, wd[3])
    c.hline(14, 17, 20, sl[5])  # left drawer pull
    c.hline(30, 33, 20, sl[5])  # right drawer pull

    # Deep 3/4 Orthographic Wooden Tabletop (y=7..18: 10px top surface y=7..16, bevel y=17, overhang y=18)
    _draw_top_plane(c, 3, 7, 44, 18, dw[1], wd[3], cd[4], cd[5], cd[6], dw[0], grain=True)

    # --- 2. Glowing Slim LED Light-Pad (Trace Box) in Center (x=14..30, y=8..16) ---
    # Sleek black/charcoal slim bezel frame (Class B thin upper hardware: 1px crisp bezel!)
    c.fill_rect(14, 8, 30, 16, kr[1])
    c.hline(14, 30, 16, kr[0])
    # Illuminated cool-cyan/white LED glowing glass surface (x=15..29, y=9..15)
    c.fill_rect(15, 9, 29, 15, gl[6])
    c.hline(15, 29, 9, wh[6])
    c.vline(15, 9, 15, wh[6])
    c.set(30, 12, gl[5])  # glowing cyan LED power button dot on right bezel!

    # B4 Manga Manuscript Paper taped atop the glowing light-pad (x=17..27, y=9..15)
    c.fill_rect(17, 9, 27, 15, wh[6])
    # Non-photo cyan-blue inner manuscript crop border
    c.stroke_rect(18, 10, 26, 14, gl[5])
    # Crisp inked black comic panels & gutters inside manuscript (NO living people!)
    c.fill_rect(19, 10, 21, 12, kr[1])  # dramatic dark night/explosion panel top-left
    c.set(20, 11, wh[6])                # tiny white speech bubble inside panel!
    c.vline(22, 10, 14, wh[6])          # crisp white panel gutter
    c.fill_rect(23, 10, 25, 11, sl[4])  # toned sky panel top-right
    c.hline(19, 25, 12, wh[6])          # horizontal gutter
    c.hline(19, 22, 13, kr[2])          # diagonal/speed-line lower panel
    c.set(24, 13, kr[0])
    c.set(25, 14, kr[1])
    # Tiny pink drafting tape corners holding manuscript to light-pad
    c.set(17, 9, ora[4])
    c.set(27, 9, ora[4])

    # --- 3. Left Side: Screentone Sheets, Tone Knife & Eraser (x=5..13, y=9..16) ---
    # Bottom screentone sheet slightly angled/offset (x=5..11, y=10..15)
    c.fill_rect(5, 10, 11, 15, wh[5])
    # Top translucent halftone screentone sheet (x=6..12, y=11..15) with crisp pixel dot matrix!
    for y in range(11, 16):
        for x in range(6, 13):
            if x in (6, 12) or y in (11, 15):
                c.set(x, y, cw[3])
            else:
                c.set(x, y, sl[3] if (x + y) % 2 == 0 else wh[6])
    # Yellow craft tone-cutter knife resting beside screentones (x=6..11, y=9)
    c.hline(6, 9, 9, yl[4])
    c.set(10, 9, sl[6])  # gleaming hobby blade tip
    # Blue-sleeved plastic Mono eraser at front-left (x=11..13, y=15..16)
    c.set(11, 15, wh[6])
    c.set(12, 15, bl[4])
    c.set(13, 15, bl[3])

    # --- 4. Right Side: Black Sumi Ink Bottle, G-Pen Nib Holders & Pen Cup (x=31..42, y=4..16) ---
    # Classic Square Black Manga Ink Bottle (x=32..35, y=8..12)
    c.fill_rect(32, 9, 35, 12, kr[0])
    c.set(32, 9, kr[3])         # glass shoulder highlight
    c.fill_rect(33, 10, 34, 11, wh[6])  # crisp white bottle front label
    c.hline(33, 34, 8, rd[4])   # red screw cap

    # Two Wooden G-Pen / Maru-Pen Dip Nib Holders on desk front-right (x=31..37, y=14..15)
    # G-pen 1
    c.hline(33, 37, 14, wd[2])
    c.set(32, 14, sl[6])        # gleaming steel G-pen nib!
    c.set(31, 14, kr[0])        # ink-dipped nib point
    # Maru-pen 2
    c.hline(32, 36, 15, cd[3])
    c.set(37, 15, sl[6])        # steel nib pointing right

    # Tall Cup packed with Copic markers, white Deleter ink pen & clear ruler (x=38..42, y=4..12)
    c.vline(39, 4, 7, gl[6])    # clear plastic ruler sticking upright
    c.vline(40, 5, 7, rd[4])    # red marker cap
    c.vline(41, 5, 7, bl[4])    # blue marker cap
    c.fill_rect(38, 8, 42, 12, cw[2])
    c.vline(38, 8, 12, wh[6])
    c.vline(39, 8, 12, wh[5])
    c.vline(42, 8, 12, sl[2])
    c.hline(38, 42, 8, wh[6])

    # Small white correction-fluid bottle next to pen cup (x=39..41, y=13..15)
    c.fill_rect(39, 14, 40, 15, wh[6])
    c.set(39, 13, bl[4])

    c.save("jp-j09-manga-club-desk")


# ==============================================================================
# 9. jp-j09-calligraphy-club-m (48x32, 3x2, Class B)
# 서예부 대형 바닥 붓글씨 작업 (짙은 남색 모전 깔개 위 굵은 먹글씨 화선지·대형 대붓·먹물 대접)
# ==============================================================================
def gen_calligraphy_club_m() -> None:
    c = Canvas(48, 32)
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kr = P["kuro"]
    sl = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Subtle contact shadow along thick navy felt floor mat perimeter
    c.shadow_rect(2, 7, 45, 29, pv[0], pv[1])

    # --- 1. Thick Dark-Navy Wool Felt Floor Mat (모전/시타지키, x=3..44, y=6..28) ---
    for y in range(6, 27):
        for x in range(3, 45):
            if x in (3, 44) or y == 6:
                c.set(x, y, nv[0])
            else:
                # Subtle woven wool felt texture (low-contrast navy[1..2])
                felt = nv[2] if ((x + y * 3) % 7 != 0) else nv[1]
                c.set(x, y, felt)
    # Top-left lit felt edge + 2px layered front felt thickness (y=27..28)
    c.hline(4, 43, 7, nv[3])
    c.vline(4, 7, 26, nv[3])
    c.hline(3, 44, 27, nv[3])   # front top bevel of thick wool mat
    c.hline(3, 44, 28, nv[0])   # thick mat bottom edge

    # --- 2. Long White Washi / Hanshi Calligraphy Banner Paper (x=7..35, y=9..24) ---
    # 1px crisp drop shadow on navy mat
    c.hline(8, 36, 25, nv[0])
    c.vline(36, 10, 25, nv[0])
    # Warm off-white handmade calligraphy paper
    for y in range(9, 25):
        for x in range(7, 36):
            if (x == 35 or y == 24):
                c.set(x, y, cw[4])
            elif (x + y * 5) % 11 == 0:
                c.set(x, y, cr[6])
            else:
                c.set(x, y, wh[6])

    # Two Heavy Gleaming Brass Paperweights (문진/분친) pinning top left & right of banner (y=10..11)
    for wx1, wx2 in ((9, 15), (27, 33)):
        c.hline(wx1, wx2, 11, cw[3])      # shadow on paper
        c.hline(wx1, wx2, 10, yl[4])      # brass bar body
        c.hline(wx1 + 1, wx2 - 1, 10, yl[5])
        c.set((wx1 + wx2) // 2, 9, yl[5]) # little central brass knob!

    # Bold Expressive Black Sumi Kanji Brushwork Strokes across Paper (x=11..32, y=12..22)
    # Left Kanji character (flowing shodō brushwork, e.g. 「風」/「夢」 style tapered strokes)
    c.line(13, 13, 19, 12, kr[0])
    c.hline(14, 18, 13, kr[1])
    c.line(13, 13, 11, 21, kr[0])   # sweeping left curved radical
    c.line(14, 14, 12, 20, kr[1])
    c.line(19, 13, 19, 20, kr[0])   # strong right hook stroke
    c.set(20, 21, kr[0])
    c.set(20, 20, kr[2])
    c.hline(15, 17, 16, kr[0])      # inner brush stroke
    c.line(16, 15, 15, 19, kr[1])
    c.line(14, 20, 18, 19, kr[0])

    # Right Kanji character (dynamic calligraphic 「光」/「花」 sweeping strokes, x=23..32, y=12..22)
    c.vline(27, 12, 16, kr[0])
    c.set(28, 12, kr[1])
    c.set(24, 14, kr[0])
    c.set(25, 15, kr[1])
    c.set(30, 13, kr[0])
    c.set(29, 14, kr[1])
    c.line(23, 17, 31, 16, kr[0])   # bold horizontal sweep
    c.hline(24, 30, 17, kr[1])
    c.line(26, 17, 23, 22, kr[0])   # left sweeping leg
    c.set(24, 21, kr[1])
    c.vline(28, 17, 21, kr[0])      # right sweeping hook leg with dry-brush tail!
    c.hline(29, 31, 21, kr[0])
    c.set(32, 21, kr[2])
    c.set(32, 20, kr[3])            # kasure dry-brush flick!

    # Tiny authentic sumi ink飛沫 splatter dots on the white paper
    c.set(21, 14, kr[2])
    c.set(33, 18, kr[3])
    c.set(12, 16, kr[2])

    # Bright Vermilion Hanko Artist Seal Stamp (낙관) in bottom-left corner of paper (x=9..10, y=21..22)
    c.fill_rect(9, 21, 10, 22, rd[3])
    c.set(9, 21, rd[4])

    # Tiny white porcelain vermilion seal-paste box (인주함) on left felt mat (x=4..6, y=20..22)
    c.fill_rect(4, 20, 6, 22, cw[2])
    c.hline(4, 6, 20, wh[6])
    c.set(5, 21, rd[4])

    # --- 3. Large Lacquer Sumi Ink Basin on Upper-Right Felt (먹물 대접, x=37..43, y=8..15) ---
    c.fill_ellipse(40.0, 12.2, 3.5, 2.8, nv[0])
    # Rich crimson-lacquer outer bowl wall & 3/4 rim
    c.fill_ellipse(40.0, 11.6, 3.4, 2.5, mp[1])
    c.fill_ellipse(40.0, 11.2, 3.1, 2.1, rd[3])
    # Glossy jet-dark liquid sumi ink pool inside basin
    c.fill_ellipse(40.0, 11.2, 2.3, 1.4, kr[0])
    c.hline(39, 40, 10, sl[4])  # wet liquid ink highlight arc!
    c.hline(38, 41, 13, rd[4])  # front crimson bowl rim highlight

    # --- 4. Giant Shodō Performance Mop Brush (대형 대붓, x=29..43, y=15..25) ---
    # Small wooden brush pillow rest under shaft (x=38..40, y=19..21)
    c.fill_rect(38, 19, 40, 21, dw[1])
    c.hline(38, 40, 19, cd[5])

    # Thick bamboo/cedar performance mop-brush shaft angling from (43,16) down to ferrule (35,21)
    c.line(43, 17, 36, 21, dw[0])
    c.line(43, 16, 36, 20, cd[4])
    c.line(42, 15, 35, 19, cd[6])
    c.set(43, 15, rd[4])        # bright red hanging cord loop at butt of giant brush
    # Gold/black bound ferrule collar (x=34..36, y=20..22)
    c.fill_rect(34, 20, 36, 22, kr[1])
    c.hline(35, 36, 20, yl[5])

    # Voluminous Conical Horsehair Bristle Head (white root -> glossy black sumi-soaked tip, x=28..34, y=21..25)
    c.fill_rect(32, 21, 34, 23, wh[6])
    c.set(33, 24, cw[3])
    c.fill_rect(30, 22, 32, 24, kr[1])
    c.fill_rect(29, 23, 31, 25, kr[0])
    c.set(28, 24, kr[0])        # pointed ink-loaded giant brush tip!
    c.set(31, 22, sl[4])        # wet ink sheen on brush bristles

    c.save("jp-j09-calligraphy-club-m")


# ==============================================================================
# 10. jp-j09-pottery-kiln-art (32x48, 2x3, Class A)
# 미술실 도자기 전기 가마 (벽돌·회색 소형 도자기 전기 가마와 온도계·옆 선반 위 초벌 점토 그릇)
# ==============================================================================
def gen_pottery_kiln_art() -> None:
    c = Canvas(32, 48)
    sl = P["steel"]
    kr = P["kuro"]
    br = P["brick"]
    st = P["stone"]
    so = P["soil"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    ora = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground contact shadow under kiln & side pottery drying rack
    c.shadow_rect(2, 40, 30, 45, pv[0], pv[1])

    # --- 1. Heavy Steel Stand Frame under Electric Kiln (x=3..20, y=38..44) ---
    # Back support feet (darker)
    c.fill_rect(5, 39, 6, 42, kr[0])
    c.fill_rect(17, 39, 18, 42, kr[0])
    # Front sturdy steel legs & cross-frame
    c.fill_rect(3, 38, 5, 44, sl[0])
    c.vline(4, 39, 43, sl[3])
    c.fill_rect(18, 38, 20, 44, sl[0])
    c.vline(19, 39, 43, sl[2])
    c.hline(5, 18, 40, sl[2])
    c.hline(5, 18, 41, sl[0])

    # --- 2. Compact Boxy Grey-and-Brick School Electric Pottery Kiln (x=3..20, y=9..38, Class A!) ---
    # 3/4 Orthographic Rectangular Kiln Roof Top (y=9..16: 6px top plane y=9..14, bevel y=15, overhang y=16)
    _draw_top_plane(c, 3, 9, 20, 16, sl[0], sl[3], sl[4], sl[5], sl[6], sl[0], grain=False)
    # Inner refractory firebrick slab inset on top of kiln (x=6..15, y=10..13)
    c.fill_rect(6, 10, 15, 13, br[4])
    c.hline(6, 15, 10, br[2])
    c.hline(7, 14, 11, br[6])
    for bx in (9, 12):
        c.vline(bx, 11, 13, br[3])  # brick seam joints on top
    # Top circular exhaust vent collar & plug (x=10..12, y=11..12)
    c.fill_rect(10, 11, 12, 12, kr[1])
    c.set(10, 11, sl[5])

    # Kiln Front Body & Refractory Firebrick Door (x=3..16, y=17..38)
    c.fill_rect(3, 17, 16, 38, sl[0])
    # Brushed steel outer jacket frame around front door
    c.stroke_rect(4, 17, 15, 37, sl[4])
    c.vline(4, 17, 37, sl[5])

    # Thick Grooved Refractory Firebrick Insulated Door Panel (x=5..14, y=18..36)
    for y in range(18, 37):
        for x in range(5, 15):
            # Brick mortar horizontal courses every 3px
            if (y - 18) % 3 == 0:
                c.set(x, y, br[2])
            elif ((y - 18) // 3 + (x // 4)) % 2 == 0 and x in (8, 12):
                c.set(x, y, br[3])
            else:
                c.set(x, y, br[5] if x < 11 else br[4])
    c.vline(5, 19, 35, br[6])  # lit left brick edge

    # Glowing Warm Orange Spyhole / Peephole Plug in center of kiln door (x=9..10, y=24..25)
    c.fill_rect(8, 23, 11, 26, sl[1])
    c.set(9, 24, yl[5])         # hot firing glow peeking through peephole!
    c.set(10, 24, ora[5])
    c.set(9, 25, ora[4])
    c.set(10, 25, rd[4])

    # Heavy Black/Steel Hinges on Left (x=3..4) & Insulated Toggle Clamp Latch on Right (x=14..16)
    for hy in (21, 33):
        c.fill_rect(3, hy, 5, hy + 1, kr[1])
        c.set(4, hy, sl[5])
    # Latch handle
    c.fill_rect(14, 27, 16, 29, kr[1])
    c.set(15, 27, sl[6])
    c.set(15, 28, rd[3])        # red heat-insulated grip handle

    # --- 3. Side-Mounted Temperature Controller & Analog Pyrometer Dial Box (x=16..20, y=17..36) ---
    c.fill_rect(16, 17, 20, 36, sl[0])
    c.fill_rect(17, 18, 19, 35, sl[2])
    c.vline(17, 18, 35, sl[3])
    # Round White Analog Pyrometer Temperature Dial Gauge at top (x=17..19, y=19..22)
    c.fill_rect(17, 19, 19, 22, wh[6])
    c.set(18, 21, kr[1])
    c.set(19, 20, rd[4])        # red pyrometer needle pointing high!
    # Digital glowing orange °C readout window (x=17..19, y=25..26)
    c.fill_rect(17, 25, 19, 26, kr[0])
    c.set(17, 25, ora[5])
    c.set(18, 25, yl[5])
    c.set(19, 25, ora[4])
    # Power & Heater indicator LEDs + dial knob below (y=29..33)
    c.set(17, 29, gr[4])        # green power LED
    c.set(19, 29, rd[4])        # red firing LED
    c.fill_rect(17, 31, 18, 32, kr[1])
    c.set(18, 31, sl[5])

    # --- 4. Side Wooden Pottery Drying Rack with Raw Unfired Clay Bowls (x=22..29, y=19..44) ---
    # 3-Tier Open Wooden Rack Frame (x=22..29, y=22..44)
    # Back posts (darker)
    c.vline(23, 22, 42, dw[1])
    c.vline(28, 22, 42, dw[1])
    # Front upright posts
    c.vline(22, 23, 44, cd[4])
    c.vline(29, 23, 44, wd[3])

    # Three wooden shelf planes (top y=23..25, middle y=32..34, bottom y=39..41)
    for sy in (23, 32, 39):
        c.hline(22, 29, sy, cd[5])      # 3/4 shelf top surface
        c.hline(22, 29, sy + 1, cd[6])  # front shelf bevel
        c.hline(22, 29, sy + 2, dw[0])  # shelf underside shadow

    # Top Shelf: Two Raw Unfired Grey-Buff Greenware Clay Bowls (x=23..25 and x=26..28, y=20..23)
    for bx in (23, 26):
        c.fill_rect(bx, 21, bx + 2, 23, st[4])
        c.set(bx, 21, st[6])
        c.set(bx + 2, 22, st[2])
        c.hline(bx, bx + 2, 20, st[5])  # 3/4 bowl rim
        c.set(bx + 1, 20, st[2])        # hollow interior of clay chawan!

    # Middle Shelf: Bisque-Fired Terracotta Vase & Small Clay Cup (y=27..32)
    # Terracotta pot (x=23..26, y=27..32)
    c.hline(24, 25, 27, br[6])          # narrow vase rim
    c.fill_rect(23, 28, 26, 31, br[5])
    c.vline(23, 28, 31, br[6])
    c.vline(26, 28, 31, br[3])
    c.hline(24, 25, 32, br[3])
    # Raw buff clay teacup beside it (x=27..28, y=29..32)
    c.fill_rect(27, 29, 28, 32, so[5])
    c.set(27, 29, wh[5])

    # Bottom Shelf: Two Raw Clay Cylinder Mugs Drying (x=23..25 and x=26..28, y=36..39)
    c.fill_rect(23, 36, 25, 39, so[4])
    c.set(23, 36, so[5])
    c.set(24, 36, so[2])
    c.fill_rect(26, 36, 28, 39, st[5])
    c.set(27, 36, st[2])

    c.save("jp-j09-pottery-kiln-art")


ITEMS = [
    ("jp-j09-art-easel-canvas", 2, 3, "A"),
    ("jp-j09-plaster-bust-stand", 2, 3, "A"),
    ("jp-j09-still-life-table", 3, 2, "B"),
    ("jp-j09-paint-supply-rack", 3, 2, "B"),
    ("jp-j09-art-sink-splatter", 3, 2, "B"),
    ("jp-j09-darkroom-enlarger", 3, 2, "B"),
    ("jp-j09-photo-drying-line", 3, 2, "A"),
    ("jp-j09-manga-club-desk", 3, 2, "B"),
    ("jp-j09-calligraphy-club-m", 3, 2, "B"),
    ("jp-j09-pottery-kiln-art", 2, 3, "A"),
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
        "J09 Japanese School Art, Calligraphy, Photography & Manga Clubs - Batch j09_b02 (4x QA + 1x | fable-city.json)",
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
    gen_art_easel_canvas()
    gen_plaster_bust_stand()
    gen_still_life_table()
    gen_paint_supply_rack()
    gen_art_sink_splatter()
    gen_darkroom_enlarger()
    gen_photo_drying_line()
    gen_manga_club_desk()
    gen_calligraphy_club_m()
    gen_pottery_kiln_art()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
