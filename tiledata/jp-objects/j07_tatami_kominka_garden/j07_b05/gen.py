#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b05
(툇마루(엔가와)·여름 정취·현관 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
"""

from __future__ import annotations

import json
import math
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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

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


def _draw_wood_top_plane(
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
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.65) else md
                if (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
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


def _draw_engawa_base(c: Canvas, seed_offset: int = 0) -> None:
    """
    Shared 3/4 raised polished Japanese wooden engawa veranda strip (48x32)
    for engawa-watermelon and engawa-cushion-tea:
      - Deep 14px orthographic horizontal cedar/keyaki plank deck (x=2..45, y=5..18)
      - 2px thick front框框 kamachi beam (bevel y=19..20, overhang shadow y=21)
      - Vertical front apron fascia + 3 timber tsuka support posts on granite pad stones (y=22..29)
      - Ground contact shadow (y=29..30)
    """
    sh = P["kuro"][1]
    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][4]
    w_lt = P["cedar"][4]
    w_hi = P["cedar"][5]
    w_gl = P["cedar"][6]

    # Ground contact shadow beneath veranda & support stones
    c.fill_rect(3, 28, 45, 30, sh)
    c.hline(5, 43, 31, sh)

    # Dark recessed crawlspace under veranda (x=4..43, y=22..28)
    c.fill_rect(4, 22, 43, 28, P["darkwood"][1])
    c.hline(4, 43, 22, P["darkwood"][0])

    # Three timber support posts (tsuka) on granite foundation stones (tsuka-ishi)
    for px in (6, 22, 38):
        # Timber post (4px wide, y=22..26)
        c.vline(px, 22, 26, w_out)
        c.vline(px + 1, 22, 26, P["wood"][4])
        c.vline(px + 2, 22, 26, P["wood"][3])
        c.vline(px + 3, 22, 26, w_out)
        # Granite pad stone (6px wide, y=27..29)
        c.fill_rect(px - 1, 27, px + 4, 28, P["stone"][3])
        c.hline(px, px + 3, 27, P["stone"][5])
        c.stroke_rect(px - 1, 27, px + 4, 29, P["stone"][0])

    # Deep 3/4 Orthographic Polished Engawa Deck (x=2..45, y=5..18) — 4 horizontal planks
    plank_seams = (8, 12, 16)
    for y in range(5, 19):
        for x in range(2, 46):
            if x in (2, 45) or y == 5:
                c.set(x, y, w_out)
            elif y in plank_seams:
                # Plank seam line + staggered butt joints
                c.set(x, y, P["wood"][2] if x < 34 else P["wood"][1])
            else:
                # Warm sun-polished cedar sheen from top-left
                diag = x + (y - 5) * 2
                if diag < 26:
                    col = w_hi
                elif diag < 44:
                    col = w_lt
                else:
                    col = w_md
                # Subtle organic wood grain streaks & glossy sun reflection
                if ((x + seed_offset) * 3 + y * 7) % 13 == 0:
                    col = w_gl if diag < 30 else w_lt
                elif ((x + seed_offset) * 5 + y * 11) % 17 == 0:
                    col = w_md if col == w_lt else w_dk
                c.set(x, y, col)

    # Top-left sun highlight along rear & left deck edge
    c.hline(3, 38, 6, w_gl)
    c.vline(3, 6, 18, w_hi)

    # Vertical plank butt-joints on alternating plank courses
    for jx, jy1, jy2 in ((17, 6, 7), (33, 9, 11), (12, 13, 15), (29, 17, 18)):
        qx = (jx + seed_offset) % 34 + 6
        c.vline(qx, jy1, jy2, P["wood"][2])
        c.vline(qx + 1, jy1, jy2, w_hi)

    # Front Kamachi Beam (y=19..22): 1px bright bevel y=19, 2px front beam face y=20..21, bottom edge y=22
    c.hline(3, 44, 19, w_gl)
    c.hline(34, 44, 19, w_hi)
    c.hline(3, 44, 20, w_lt)
    c.hline(3, 44, 21, P["wood"][3])
    c.hline(2, 45, 22, w_out)
    c.vline(2, 19, 22, w_out)
    c.vline(45, 19, 22, w_out)


# ==============================================================================
# 1. jp-j07-engawa-watermelon (48x32, 3x2, Class B)
# Polished wooden engawa veranda strip holding a ceramic plate of bright red
# sliced watermelon wedges, small salt shaker, green spiral mosquito coil and
# glass wind chime shadow. NO people.
# ==============================================================================
def gen_engawa_watermelon() -> None:
    c = Canvas(48, 32)
    _draw_engawa_base(c, seed_offset=0)

    # --- 1. Subtle Dappled Furin Wind-Chime Shadow Cast on Right Engawa Boards ---
    # Small bell + fluttering tanzaku shadow projected diagonally onto deck (x=40..44, y=6..12)
    sh_wood = P["wood"][3]
    for sx, sy in (
        (41, 6), (42, 6),
        (40, 7), (41, 7), (42, 7), (43, 7),
        (40, 8), (41, 8), (42, 8), (43, 8),
        (42, 9),
        (42, 10), (43, 10),
        (43, 11), (44, 11),
        (43, 12), (44, 12),
    ):
        if c.get(sx, sy) != P["darkwood"][0]:
            c.set(sx, sy, sh_wood)

    # --- 2. Glazed Blue-and-White Summer Ceramic Plate (cx=15, cy=13, rx=8, ry=4.5) ---
    # Contact shadow on wood deck
    c.fill_ellipse(16, 14, 8.2, 4.3, P["wood"][1])
    # Porcelain rim & blue-glazed border
    c.fill_ellipse(15, 13, 8.0, 4.3, P["blue"][2])
    c.fill_ellipse(15, 12.7, 7.2, 3.7, P["white"][6])
    c.fill_ellipse(15, 13.0, 6.0, 3.0, P["coolwhite"][4])
    # Crisp cobalt-blue rim dots & top-left porcelain highlight
    for px in (9, 11, 15, 19, 21):
        c.set(px, 16 if 11 <= px <= 19 else 14, P["blue"][4])
    c.hline(11, 17, 9, P["white"][6])

    # --- 3. Three Bright Red Sliced Watermelon Wedges with Seeds & Green Rind ---
    # Rear-left wedge (standing triangular slice, x=9..15, y=7..13)
    # Green outer rind curve along bottom-left (x=9..14, y=12..13)
    c.hline(9, 14, 13, P["foliage"][2])
    c.set(8, 12, P["foliage"][2])
    c.hline(9, 14, 12, P["foliage"][5])
    c.hline(10, 14, 11, P["white"][6])
    # Juicy crimson triangular flesh tapering up to apex (12, 7)
    c.hline(10, 14, 10, P["red"][3])
    c.hline(10, 14, 9, P["red"][4])
    c.hline(11, 13, 8, P["red"][4])
    c.hline(11, 12, 7, P["red"][5])
    c.set(9, 10, P["red"][1])
    c.set(10, 8, P["red"][2])
    c.set(15, 9, P["red"][1])
    c.set(15, 10, P["red"][1])
    # Black watermelon seeds
    c.set(11, 9, P["kuro"][0])
    c.set(13, 10, P["kuro"][0])

    # Front-right main watermelon wedge (overlapping slightly in front, x=13..21, y=8..15)
    # Dark outline / rind shadow
    c.hline(14, 20, 15, P["foliage"][1])
    c.set(13, 14, P["foliage"][2])
    c.set(21, 14, P["foliage"][1])
    # Bright green rind + crisp white inner rind
    c.hline(14, 20, 14, P["foliage"][4])
    c.hline(14, 20, 13, P["white"][6])
    # Juicy red flesh pyramid rising to apex (17, 8)
    c.hline(14, 20, 12, P["red"][3])
    c.hline(15, 19, 11, P["red"][4])
    c.hline(15, 19, 10, P["red"][4])
    c.hline(16, 18, 9, P["red"][5])
    c.set(17, 8, P["red"][5])
    # 3/4 side thickness of the cut wedge on right (x=19..20)
    c.set(20, 11, P["red"][2])
    c.set(19, 9, P["red"][2])
    # Crisp dark seeds
    c.set(16, 10, P["kuro"][0])
    c.set(18, 11, P["kuro"][0])
    c.set(15, 12, P["kuro"][0])

    # --- 4. Retro Japanese Table Salt Shaker (Shio-ire, x=25..28, y=10..16) ---
    # Shadow on deck
    c.fill_rect(26, 15, 29, 16, P["wood"][1])
    # Red plastic/enamel cap (y=10..11)
    c.hline(26, 27, 10, P["red"][4])
    c.hline(25, 28, 11, P["red"][2])
    c.set(26, 11, P["red"][4])
    # Clear/white glass cylinder body filled with white salt (y=12..15)
    c.fill_rect(25, 12, 28, 15, P["white"][6])
    c.vline(25, 12, 15, P["glass"][3])
    c.vline(28, 12, 15, P["coolwhite"][2])
    c.hline(25, 28, 15, P["glass"][2])
    c.set(26, 13, P["glass"][5])

    # --- 5. Green Spiral Mosquito Coil (Katori-Senko) on Ceramic Dish (cx=35, cy=13) ---
    # Contact shadow
    c.fill_ellipse(36, 14.5, 5.2, 3.2, P["wood"][1])
    # White/celadon fireproof saucer dish (rx=5, ry=3)
    c.fill_ellipse(35, 13.5, 5.0, 3.0, P["stone"][1])
    c.fill_ellipse(35, 13.2, 4.4, 2.5, P["coolwhite"][4])
    c.fill_ellipse(35, 13.4, 3.6, 1.9, P["white"][5])
    # Tiny brass center stand pin
    c.set(35, 13, P["yellow"][3])

    # Crisp green concentric spiral mosquito coil (`green` / `foliage`)
    coil_pts_outer = [
        (33, 12), (34, 12), (35, 12), (36, 12), (37, 12),
        (38, 13), (37, 14), (36, 14), (35, 14), (34, 14), (33, 14),
        (32, 13),
    ]
    for gx, gy in coil_pts_outer:
        c.set(gx, gy, P["green"][2] if gy >= 14 else P["green"][3])
    # Inner coil turn
    c.set(34, 13, P["green"][4])
    c.set(36, 13, P["green"][4])
    # Glowing red-orange burning tip at outer end (32, 13) + tiny ash dot
    c.set(32, 13, P["orange"][4])
    c.set(31, 13, P["red"][4])
    # Delicate wisp of fragrant white mosquito-coil smoke rising (y=7..11)
    c.set(32, 11, P["coolwhite"][4])
    c.set(31, 10, P["white"][5])
    c.set(32, 8, P["coolwhite"][4])
    c.set(33, 7, P["white"][5])

    c.save("jp-j07-engawa-watermelon")


# ==============================================================================
# 2. jp-j07-engawa-cushion-tea (48x32, 3x2, Class B)
# Two woven straw floor cushions on wooden veranda beside a low bamboo tea tray
# with iced mugicha glasses and round paper uchiwa fan. NO people.
# ==============================================================================
def gen_engawa_cushion_tea() -> None:
    c = Canvas(48, 32)
    _draw_engawa_base(c, seed_offset=7)

    # Helper: 3/4 Woven Straw Round Floor Cushion (Enza)
    def draw_straw_enza(cx: int, cy: int) -> None:
        st_0 = P["straw"][0]
        st_1 = P["straw"][1]
        st_2 = P["straw"][2]
        st_3 = P["straw"][3]
        st_4 = P["straw"][4]
        st_5 = P["straw"][5]

        # Contact shadow on engawa planks
        c.fill_ellipse(cx + 0.5, cy + 1.8, 6.2, 3.8, P["wood"][1])
        # Thick 2px braided front wall thickness (3/4 cushion volume)
        c.fill_ellipse(cx, cy + 1.0, 5.8, 3.5, st_0)
        c.fill_ellipse(cx, cy + 0.6, 5.4, 3.1, st_2)
        # Woven top cushion face
        c.fill_ellipse(cx, cy - 0.3, 5.3, 3.0, st_4)
        # Concentric spiral braid rings & radial weave texture
        c.stroke_ellipse(cx, cy - 0.3, 3.6, 2.0, st_3)
        c.hline(cx - 3, cx + 2, cy - 3, st_5)
        c.set(cx, cy, st_1)  # central spiral knot
        c.set(cx - 1, cy - 1, st_5)
        for bx in range(cx - 4, cx + 5, 2):
            if c.get(bx, cy + 2) in (st_2, st_4):
                c.set(bx, cy + 2, st_1)

    # --- 1. Left & Right Woven Straw Enza Floor Cushions ---
    draw_straw_enza(10, 13)
    draw_straw_enza(37, 13)

    # --- 2. Center Low Woven Bamboo Tea Tray (x=18..29, y=9..17) ---
    # Contact shadow
    c.fill_rect(19, 16, 30, 17, P["wood"][1])
    # Outer dark-bamboo / cedar tray frame (x=18..29, y=9..16)
    tr_out = P["wood"][0]
    tr_rim = P["cedar"][5]
    tr_mid = P["straw"][3]
    tr_dk = P["wood"][2]
    c.fill_rect(18, 9, 29, 15, tr_mid)
    c.stroke_rect(18, 9, 29, 16, tr_out)
    # 3/4 raised bamboo tray rim (top & left bright, front lip highlight y=15, front thickness y=16)
    c.hline(19, 28, 9, tr_rim)
    c.vline(18, 10, 15, tr_rim)
    c.hline(19, 28, 15, P["straw"][5])
    c.hline(19, 28, 16, tr_dk)
    # Woven bamboo mat interior pattern inside tray (x=19..28, y=10..14)
    for ty in range(10, 15):
        for tx in range(19, 29):
            c.set(tx, ty, P["straw"][4] if (tx + ty) % 2 == 0 else P["straw"][2])

    # --- 3. Two Chilled Iced Mugicha (Barley Tea) Glasses on Coasters ---
    def draw_mugicha_glass(gx: int, gy: int) -> None:
        # Tiny dark lacquer coaster (4x2 at base gy+4..gy+5)
        c.hline(gx, gx + 3, gy + 5, P["darkwood"][0])
        c.hline(gx, gx + 3, gy + 4, P["darkwood"][3])
        # Chilled glass tumbler (4px wide, gy..gy+4)
        # Top glass rim with floating white ice cubes
        c.hline(gx, gx + 3, gy, P["glass"][6])
        c.set(gx, gy + 1, P["glass"][5])
        c.set(gx + 1, gy + 1, P["white"][6])  # floating ice cube!
        c.set(gx + 2, gy + 1, P["rooftile"][4])
        c.set(gx + 3, gy + 1, P["glass"][3])
        # Cold amber-brown roasted barley tea body (gy+2..gy+4)
        for yy in range(gy + 2, gy + 5):
            c.set(gx, yy, P["rooftile"][5] if yy == gy + 2 else P["rooftile"][4])
            c.set(gx + 1, yy, P["orange"][3] if yy == gy + 2 else P["rooftile"][3])
            c.set(gx + 2, yy, P["rooftile"][2])
            c.set(gx + 3, yy, P["wood"][1])

    draw_mugicha_glass(20, 8)
    draw_mugicha_glass(25, 9)

    # --- 4. Round Summer Paper Uchiwa Fan Resting on Right Cushion Edge (x=35..43, y=12..19) ---
    # Slender bamboo handle sticking out toward bottom-left (x=34..36, y=17..19)
    c.set(34, 19, P["straw"][5])
    c.set(35, 18, P["straw"][4])
    c.set(36, 17, P["wood"][1])
    # Round uchiwa fan paddle (cx=39.5, cy=15.0, rx=3.8, ry=2.8)
    c.fill_ellipse(39.5, 15.3, 3.8, 2.7, P["navy"][1])
    c.fill_ellipse(39.5, 14.8, 3.3, 2.3, P["white"][6])
    # Refreshing blue summer wave & crimson goldfish/blossom accent on fan face
    c.hline(38, 41, 15, P["blue"][4])
    c.hline(37, 40, 16, P["blue"][3])
    c.set(41, 14, P["red"][4])
    c.set(38, 14, P["white"][6])

    c.save("jp-j07-engawa-cushion-tea")


# ==============================================================================
# 3. jp-j07-shoji-sliding-open (48x48, 3x3, Class A)
# Traditional Japanese wooden lattice shoji sliding screen doors set in cedar
# frame, one panel slid halfway open showing warm translucent cream washi grid
# panes and open doorway walkthrough on right.
# ==============================================================================
def gen_shoji_sliding_open() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    cd_out = P["darkwood"][0]
    cd_dk = P["wood"][2]
    cd_md = P["cedar"][3]
    cd_lt = P["cedar"][4]
    cd_hi = P["cedar"][5]
    cd_top = P["cedar"][6]

    # Contact shadow along base threshold sill
    c.fill_rect(3, 45, 45, 46, sh)
    c.hline(5, 43, 47, sh)

    # --- 1. Class A Cedar Doorway Top Lintel Beam (Kamoi, x=2..45, y=2..9) ---
    # 6px deep 3/4 rectangular top plane (y=2..7) + 1px front bevel (y=8) + 1px overhang shadow (y=9)
    _draw_wood_top_plane(c, 2, 2, 45, 9, cd_out, P["cedar"][2], cd_md, cd_lt, cd_hi, P["darkwood"][1])

    # --- 2. Bottom Grooved Wooden Threshold Sill (Shikii, x=2..45, y=41..45) ---
    # 3/4 top track surface (y=41..43) showing twin dark sliding grooves + front bevel y=44 + bottom y=45
    c.fill_rect(2, 41, 45, 44, cd_lt)
    c.hline(3, 44, 41, P["wood"][1])  # rear sliding track groove
    c.hline(3, 44, 42, cd_top)        # center ridge between tracks
    c.hline(3, 44, 43, P["wood"][2])  # front sliding track groove
    c.hline(3, 44, 44, cd_hi)         # front sill bullnose
    c.hline(2, 45, 45, cd_out)

    # --- 3. Left & Right Vertical Cedar Doorway Jamb Pillars (Hashira, x=2..6 & x=41..45, y=9..45) ---
    for px1, px2 in ((2, 6), (41, 45)):
        for y in range(9, 45):
            c.set(px1, y, cd_out)
            c.set(px1 + 1, y, cd_top if y < 32 else cd_hi)
            c.set(px1 + 2, y, cd_lt)
            c.set(px1 + 3, y, cd_md if y < 36 else cd_dk)
            c.set(px2, y, cd_out)

    # Helper to draw a single Shoji Sliding Screen Door Panel (y=10..42)
    def draw_shoji_panel(x1: int, x2: int, is_front: bool) -> None:
        st_lt = cd_hi if is_front else cd_lt
        st_md = cd_lt if is_front else cd_md
        st_out = cd_out if is_front else P["wood"][1]

        # Outer cedar panel frame (x1..x2, y=10..42)
        c.fill_rect(x1, 10, x2, 42, st_md)
        c.vline(x1, 10, 42, st_out)
        c.vline(x2, 10, 42, st_out)
        c.hline(x1, x2, 10, P["darkwood"][1])
        c.hline(x1, x2, 42, st_out)
        # Vertical stile highlights
        c.vline(x1 + 1, 11, 41, st_lt)
        c.vline(x2 - 1, 11, 41, st_md)

        # Warm Translucent Cream Washi Paper Interior (x1+2..x2-2, y=12..34)
        wx1, wx2 = x1 + 2, x2 - 2
        for wy in range(12, 35):
            for wx in range(wx1, wx2 + 1):
                # Soft warm sunlight glow across translucent washi
                if is_front:
                    wcol = P["cream"][6] if (wx - wx1 + (wy - 12)) < 18 else P["cream"][5]
                else:
                    # Slightly shaded rear door behind front door
                    wcol = P["cream"][5] if (wx - wx1 + (wy - 12)) < 14 else P["cream"][4]
                c.set(wx, wy, wcol)

        # Delicate Kumiko Cedar Lattice Bars (2 vertical muntins -> 3 columns; 4 horizontal bars -> 5 rows)
        w_span = wx2 - wx1 + 1
        v1 = wx1 + w_span // 3
        v2 = wx1 + (2 * w_span) // 3
        bar_col = cd_lt if is_front else cd_md
        for vx in (v1, v2):
            c.vline(vx, 12, 34, bar_col)
        for hy in (16, 21, 26, 30):
            c.hline(wx1, wx2, hy, bar_col)

        # Lower Cedar Kickplate Panel (Koshita, x1+2..x2-2, y=35..41)
        c.hline(x1 + 1, x2 - 1, 35, P["wood"][2])
        for ky in range(36, 42):
            for kx in range(wx1, wx2 + 1):
                kcol = st_lt if ky == 36 else (st_md if (kx + ky * 3) % 5 != 0 else cd_dk)
                c.set(kx, ky, kcol)
        # Recessed decorative cedar grain panel line on kickplate
        c.stroke_rect(wx1 + 1, 37, wx2 - 1, 40, P["wood"][3] if is_front else P["wood"][2])

    # --- 4. Rear Left Shoji Panel (x=7..23, slid on rear track) ---
    draw_shoji_panel(7, 23, is_front=False)

    # --- 5. Half-Slid Front Shoji Panel (x=15..31, overlapped halfway left!) ---
    # Casts a crisp 1px drop shadow onto the rear shoji door at x=14, y=11..41
    c.vline(14, 11, 41, P["cream"][2])
    c.vline(14, 35, 41, P["wood"][1])
    draw_shoji_panel(15, 31, is_front=True)

    # Recessed dark-lacquer oval finger-pull (hikite) on right stile of front sliding door (x=29..30, y=24..26)
    c.fill_rect(29, 24, 30, 26, P["darkwood"][1])
    c.set(29, 25, P["kuro"][0])

    # --- 6. Open Walkthrough Passageway on Right (x=32..40, y=10..40) ---
    # Subtle 1px underside lintel shadow at y=10 so the open doorway depth reads crisply
    c.hline(32, 40, 10, P["darkwood"][1])
    # Subtle 1px inner jamb reveal shadow along right pillar inner edge (x=40, y=11..40)
    c.vline(40, 10, 40, P["darkwood"][1])

    c.save("jp-j07-shoji-sliding-open")


# ==============================================================================
# 4. jp-j07-ranma-transom-carv (48x32, 3x2, Class A)
# Intricate carved cedar wood ranma interior transom panel with openwork pine,
# clouds and flying crane silhouette in dark timber frame.
# ==============================================================================
def gen_ranma_transom_carv() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_3 = P["darkwood"][3]
    dw_4 = P["darkwood"][4]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]

    # Subtle bottom mounting shadow
    c.hline(4, 44, 29, sh)

    # --- 1. Class A Outer Dark-Timber Architectural Frame (x=2..45, y=3..28) ---
    # 6px deep 3/4 rectangular top beam (y=3..8) + 1px front bevel (y=9) + 1px overhang shadow (y=10)
    _draw_wood_top_plane(c, 2, 3, 45, 10, dw_out, dw_2, dw_4, w_lt, w_hi, dw_1)

    # Left & Right outer dark-timber frame stiles (x=2..5 & x=42..45, y=10..28)
    for px1, px2 in ((2, 5), (42, 45)):
        for y in range(10, 29):
            c.set(px1, y, dw_out)
            c.set(px1 + 1, y, w_lt if y < 22 else dw_4)
            c.set(px1 + 2, y, dw_3)
            c.set(px2, y, dw_out)

    # Bottom frame rail with 2px visible 3/4 inner sill plane (y=24..25) + front face (y=26..28)
    c.hline(6, 41, 24, dw_1)
    c.hline(6, 41, 25, w_hi)
    c.hline(3, 44, 26, w_lt)
    c.hline(3, 44, 27, dw_2)
    c.hline(2, 45, 28, dw_out)

    # --- 2. Inner Warm Cedar Mitered Frame Trim (x=6..41, y=10..24) ---
    cd_dk = P["wood"][2]
    cd_md = P["cedar"][3]
    cd_lt = P["cedar"][4]
    cd_hi = P["cedar"][5]
    cd_gl = P["cedar"][6]

    c.hline(6, 41, 10, cd_dk)
    c.hline(6, 41, 11, cd_hi)
    c.hline(6, 41, 24, cd_md)
    c.vline(6, 11, 24, cd_hi)
    c.vline(7, 11, 24, cd_md)
    c.vline(40, 11, 24, cd_md)
    c.vline(41, 11, 24, cd_dk)

    # --- 3. Pierced Openwork Sukashi-Bori Carving (x=8..39, y=12..23) ---
    # Note: Openwork cutouts stay TRANSPARENT, while every carved wood bar gets a 1px dark 3D thickness edge!
    carved_mask: set[tuple[int, int]] = set()
    carved_tone: dict[tuple[int, int], RGBA] = {}

    def put_carve(x: int, y: int, col: RGBA) -> None:
        if 8 <= x <= 39 and 12 <= y <= 23:
            carved_mask.add((x, y))
            carved_tone[(x, y)] = col

    # (A) Horizontal Background Kumiko Tie-Bars (traditional fine lattice support lines at y=15 and y=20)
    for x in range(8, 40):
        if x % 2 == 0 or x < 11 or x > 36:
            put_carve(x, 15, cd_md)
        if x % 2 == 1 or x < 10 or x > 37:
            put_carve(x, 20, cd_md)

    # (B) Left Gnarled Japanese Pine Tree & Fan-Shaped Needle Pads (Matsu, x=8..21, y=12..23)
    # Sweeping trunk & bough curving from bottom-left (8..11, 23) up-right to (19, 17)
    for tx, ty in (
        (8, 22), (9, 22), (9, 23), (10, 23), (11, 23),
        (10, 21), (11, 21), (11, 22),
        (11, 19), (12, 19), (12, 20),
        (13, 18), (14, 18), (15, 18), (16, 18),
        (14, 17), (17, 17), (18, 17),
    ):
        put_carve(tx, ty, cd_lt if ty < 21 else cd_md)

    # Fan-shaped carved pine-needle clusters (3 layered hemispherical fans!)
    pine_fans = [
        (11, 15, 3),  # upper-left pine pad
        (16, 14, 3),  # top-center pine pad
        (16, 20, 2),  # lower pine pad
    ]
    for fcx, fcy, fr in pine_fans:
        for py in range(fcy - 2, fcy + 1):
            for px in range(fcx - fr, fcx + fr + 1):
                if abs(px - fcx) + abs(py - fcy) <= fr + 1:
                    col = cd_gl if py == fcy - 2 else (cd_hi if (px + py) % 2 == 0 else cd_lt)
                    put_carve(px, py, col)

    # (C) Flowing Auspicious Scroll Clouds (Zuiun, upper-right x=20..39 & lower-right x=27..39)
    cloud_pts = [
        # Upper cloud scroll (x=20..31, y=12..14)
        (20, 13), (21, 12), (22, 12), (23, 12), (24, 13), (25, 13),
        (22, 13), (23, 13), (26, 12), (27, 12), (28, 13),
        # Right cloud scroll (x=33..39, y=14..17)
        (34, 14), (35, 14), (36, 14), (37, 15), (38, 15), (39, 15),
        (33, 15), (35, 15), (36, 15), (37, 16), (38, 16),
        # Lower cloud wave (x=23..39, y=21..23)
        (23, 22), (24, 22), (25, 21), (26, 21), (27, 22), (28, 22),
        (25, 22), (26, 22), (31, 22), (32, 21), (33, 21), (34, 21),
        (35, 22), (36, 22), (37, 22), (38, 23), (39, 23), (33, 22), (34, 22),
    ]
    for cx_p, cy_p in cloud_pts:
        put_carve(cx_p, cy_p, cd_hi if cy_p in (12, 14, 21) else cd_lt)

    # (D) Graceful Flying Crane (Tsuru, x=21..34, y=13..21) carved in pale hinoki-cedar relief!
    cr_hi = P["cream"][6]
    cr_lt = P["cream"][5]
    cr_md = P["cedar"][5]
    crane_pixels = [
        # Slender head & beak pointing left toward pine (x=21..23, y=16)
        (21, 16, cd_gl), (22, 16, cr_hi), (23, 16, P["red"][4]),  # red-crowned crane crest!
        # Graceful arched neck (x=23..25, y=17)
        (23, 17, cr_hi), (24, 17, cr_hi), (25, 17, cr_lt),
        # Sculpted crane body (x=25..30, y=17..19)
        (26, 17, cr_hi), (27, 17, cr_hi), (28, 17, cr_lt), (29, 18, cr_lt),
        (25, 18, cr_lt), (26, 18, cr_hi), (27, 18, cr_lt), (28, 18, cr_md),
        (27, 19, cr_md), (28, 19, cr_md),
        # Sweeping upper left/center raised wing (x=25..31, y=13..16)
        (27, 13, cr_hi), (28, 13, cr_hi), (29, 13, cr_lt),
        (26, 14, cr_hi), (27, 14, cr_lt), (28, 14, cr_hi), (29, 14, cr_lt), (30, 14, cr_md),
        (25, 15, cr_hi), (26, 15, cr_lt), (27, 15, cr_hi), (28, 15, cr_md), (29, 15, cr_lt),
        (26, 16, cr_lt), (27, 16, cr_hi), (28, 16, cr_lt),
        # Lower/rear trailing wing & tail feathers + legs extending right (x=30..35, y=18..20)
        (30, 18, P["darkwood"][2]), (31, 18, cr_lt), (32, 18, cr_hi),
        (30, 19, cr_md), (31, 19, P["darkwood"][2]), (32, 19, cd_lt), (33, 19, cd_lt), (34, 19, cd_md),
    ]
    for qx, qy, qcol in crane_pixels:
        put_carve(qx, qy, qcol)

    # First pass: render 1px 3D carved wood thickness edge (down & right of carved wood where empty!)
    for (qx, qy) in carved_mask:
        for dx, dy in ((0, 1), (1, 0)):
            nx, ny = qx + dx, qy + dy
            if 8 <= nx <= 39 and 12 <= ny <= 23 and (nx, ny) not in carved_mask:
                c.set(nx, ny, P["wood"][1])

    # Second pass: render crisp carved cedar & hinoki relief pixels
    for (qx, qy), qcol in carved_tone.items():
        c.set(qx, qy, qcol)

    c.save("jp-j07-ranma-transom-carv")


# ==============================================================================
# 5. jp-j07-genkan-shoe-step (48x32, 3x2, Class B)
# Traditional entryway stone step (kutsunugi-ishi) beside raised polished wooden
# veranda edge with two neatly paired wooden geta sandals and bamboo shoehorn.
# ==============================================================================
def gen_genkan_shoe_step() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][4]
    w_lt = P["cedar"][4]
    w_hi = P["cedar"][5]
    w_gl = P["cedar"][6]

    # Ground contact shadow beneath veranda & granite stepping stone
    c.fill_rect(3, 17, 45, 19, sh)
    c.fill_rect(6, 28, 41, 30, sh)
    c.hline(9, 38, 31, sh)

    # --- 1. Raised Kominka Genkan Wooden Veranda Landing (x=2..45, y=2..17) ---
    # 9px deep 3/4 polished floorboards (y=2..10) + thick dark-keyaki agari-kamachi threshold beam
    for y in range(2, 11):
        for x in range(2, 46):
            if x in (2, 45) or y == 2:
                c.set(x, y, w_out)
            elif y in (5, 8):
                c.set(x, y, P["wood"][2])
            else:
                col = w_hi if (x + y * 2) < 32 else w_lt
                if (x * 5 + y * 7) % 13 == 0:
                    col = w_gl if x < 28 else w_md
                c.set(x, y, col)

    # Thick Polished Keyaki Front Threshold Beam (Agari-kamachi, y=10..17)
    c.hline(3, 44, 10, P["wood"][3])
    c.hline(3, 44, 11, w_gl)          # bright chamfered front nose
    c.hline(34, 44, 11, w_hi)
    # Vertical front timber riser (y=12..17)
    for y in range(12, 17):
        for x in range(3, 45):
            c.set(x, y, P["wood"][3] if (y <= 13 and x < 34) else w_dk)
    c.hline(2, 45, 17, w_out)
    c.vline(2, 10, 17, w_out)
    c.vline(45, 10, 17, w_out)

    # --- 2. Bamboo Shoehorn (Kutsubera) in Stoneware Stand on Right Landing (x=36..41, y=3..11) ---
    # Shadow on wood landing
    c.fill_rect(37, 10, 41, 11, P["wood"][2])
    # Dark brown Bizen-ware ceramic stand cup (x=36..39, y=7..10)
    c.fill_rect(36, 7, 39, 10, P["cha"][2])
    c.hline(36, 39, 7, P["cha"][5])
    c.set(36, 8, P["cha"][4])
    c.hline(36, 39, 10, w_out)
    # Slender curved golden bamboo shoehorn leaning up-right (x=37..41, y=3..8)
    c.line(37, 7, 40, 3, P["straw"][5])
    c.line(38, 7, 41, 4, P["straw"][3])
    c.set(41, 3, P["red"][3])  # tiny crimson hanging cord loop!

    # --- 3. Wide Dressed Granite Kutsunugi-ishi Stepping Stone (x=7..39, y=14..29) ---
    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # Top flat speckled granite slab (8px deep 3/4 top surface: y=14..22, tapered rounded corners)
    for y in range(14, 23):
        inset = 2 if y in (14, 22) else (1 if y in (15, 21) else 0)
        x1, x2 = 7 + inset, 39 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 14:
                c.set(x, y, st_out if y == 14 else st_1)
            else:
                # Dressed pale grey-granite speckled chisel texture
                base = st_5 if (x + (y - 14) * 2) < 34 else st_4
                if (x * 7 + y * 11) % 9 == 0:
                    base = st_6
                elif (x * 13 + y * 5) % 11 == 0:
                    base = P["concrete"][3]
                c.set(x, y, base)

    # Crisp 1px front granite chamfer highlight along y=22..23
    c.hline(9, 35, 22, st_6)
    c.hline(9, 37, 23, st_5)
    c.set(8, 23, st_1)
    c.set(38, 23, st_1)

    # Chiseled vertical granite front face (y=24..28) + moss accents at base corners
    for y in range(24, 29):
        inset = 1 if y == 28 else 0
        x1, x2 = 7 + inset, 39 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 28:
                c.set(x, y, st_out)
            else:
                col = st_3 if (y <= 25 and x < 28) else st_2
                if (x * 5 + y * 9) % 7 == 0:
                    col = st_1 if y >= 26 else st_4
                c.set(x, y, col)

    # Touch of damp green garden moss tucked at lower stone corners
    for mx, my in ((8, 27), (9, 27), (10, 28), (36, 27), (37, 27), (35, 28)):
        c.set(mx, my, P["moss"][2] if my == 28 else P["moss"][3])

    # --- 4. Two Neatly Paired Wooden Geta Sandals on the Granite Stone ---
    # Helper for a single wooden geta sandal (4x5px, facing forward/down ready to wear!)
    def draw_geta(gx: int, gy: int, strap_hi: RGBA, strap_dk: RGBA) -> None:
        # Tiny dark wooden teeth/shadow under sandal
        c.hline(gx, gx + 3, gy + 4, P["darkwood"][0])
        c.hline(gx, gx + 3, gy + 2, P["darkwood"][1])
        # Paulownia wood rectangular footbed (4x4, gy..gy+3)
        c.fill_rect(gx, gy, gx + 3, gy + 3, P["cedar"][5])
        c.hline(gx, gx + 3, gy, P["cedar"][6])
        c.vline(gx + 3, gy, gy + 3, P["cedar"][3])
        # Traditional V-shaped hanao cloth thong strap (facing outward: apex at bottom/front gy+2)
        # Wait: Japanese etiquette places geta pointing OUTWARD (toe forward at bottom gy+2..3, V-strap apex at gy+2!)
        c.set(gx + 1, gy + 2, strap_hi)
        c.set(gx + 2, gy + 2, strap_hi)
        c.set(gx, gy + 1, strap_dk)
        c.set(gx + 3, gy + 1, strap_dk)

    # Left Pair: Paulownia geta with bright crimson hanao straps (x=12..21, y=16..20)
    draw_geta(12, 16, P["red"][4], P["red"][2])
    draw_geta(17, 16, P["red"][4], P["red"][2])

    # Right Pair: Cedar geta with deep indigo-navy hanao straps (x=25..34, y=16..20)
    draw_geta(25, 16, P["navy"][4], P["navy"][2])
    draw_geta(30, 16, P["navy"][4], P["navy"][2])

    c.save("jp-j07-genkan-shoe-step")


# ==============================================================================
# 6. jp-j07-bamboo-sudare-blind (48x48, 3x3, Class A)
# Traditional rolled bamboo slat sudare summer sunblind hanging from wooden eave
# with dark cotton cord ties and partial roll-up at bottom.
# ==============================================================================
def gen_bamboo_sudare_blind() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_4 = P["darkwood"][4]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]

    # Soft ground projection shadow beneath the hanging rolled blind (y=45..46)
    c.hline(6, 41, 45, sh)
    c.hline(8, 39, 46, sh)

    # --- 1. Class A Kominka Wooden Eave Beam & Protruding Rafter Tails (x=2..45, y=2..10) ---
    # 6px deep 3/4 roof eave timber top plane (y=2..7) + 1px front bevel (y=8) + 1px eave shadow (y=9)
    _draw_wood_top_plane(c, 2, 2, 45, 9, dw_out, dw_2, dw_4, w_lt, w_hi, dw_1)

    # Square protruding rafter-tail ends (taruki) under eave beam at y=9..10
    for rx in (5, 14, 23, 32, 40):
        c.fill_rect(rx, 9, rx + 2, 10, w_lt)
        c.set(rx, 9, w_hi)
        c.set(rx + 2, 10, dw_out)

    # --- 2. Top Bamboo Header Rod & Iron Suspension Hooks (x=5..42, y=11..12) ---
    st_0 = P["straw"][0]
    st_1 = P["straw"][1]
    st_2 = P["straw"][2]
    st_3 = P["straw"][3]
    st_4 = P["straw"][4]
    st_5 = P["straw"][5]

    for hx in (11, 36):
        c.vline(hx, 9, 11, P["kuro"][2])
    c.hline(5, 42, 11, st_5)
    c.hline(5, 42, 12, st_2)
    c.set(4, 11, st_0)
    c.set(4, 12, st_0)
    c.set(43, 11, st_0)
    c.set(43, 12, st_0)

    # --- 3. Hanging Split-Bamboo Slat Sudare Screen (x=5..42, y=13..34) ---
    warp_cols = (9, 16, 24, 31, 38)
    for y in range(13, 35):
        is_lit_slat = (y % 2 == 1)
        for x in range(5, 43):
            if x in (5, 42):
                # Dark cotton woven border edge binding
                c.set(x, y, P["kuro"][1] if x == 5 else P["kuro"][0])
            elif x in warp_cols:
                # Vertical black-cotton warp binding threads weaving over bamboo slats
                c.set(x, y, P["kuro"][2] if is_lit_slat else P["kuro"][0])
            else:
                if is_lit_slat:
                    # Sun-warmed golden split bamboo slat with organic node flecks
                    col = st_4 if (x + (y - 13)) < 48 else st_3
                    if (x * 7 + y * 3) % 13 == 0:
                        col = st_5
                    elif (x * 5 + y * 11) % 17 == 0:
                        col = P["cedar"][4]
                    c.set(x, y, col)
                else:
                    # Fine shaded slit / bamboo underside groove
                    # Tiny airy summer daylight glints peeking through micro-slits!
                    if (x + y * 3) % 9 == 0 and 8 < x < 39:
                        c.set(x, y, TRANSPARENT)
                    else:
                        c.set(x, y, st_1 if x < 32 else st_0)

    # --- 4. Partially Rolled-Up Cylindrical Bamboo Bundle at Bottom (x=4..43, y=35..41) ---
    # 7px tall 3D cylindrical bamboo roll!
    c.hline(5, 42, 35, st_0)   # top crease where roll tucks against hanging blind
    c.hline(5, 42, 36, st_5)   # bright sunlit top curve of rolled bundle
    c.hline(5, 42, 37, st_4)
    c.hline(5, 42, 38, P["cedar"][4])
    c.hline(5, 42, 39, st_2)
    c.hline(5, 42, 40, st_1)
    c.hline(5, 42, 41, st_0)   # dark bottom contour of cylinder

    # Spiral rolled bamboo end-caps on left (x=3..5) and right (x=42..44)
    for ex1, ex2, spiral_hi in ((3, 5, st_5), (42, 44, st_4)):
        c.fill_rect(ex1, 36, ex2, 40, st_1)
        c.stroke_rect(ex1, 35, ex2, 41, st_0)
        c.set(ex1 + 1, 37, spiral_hi)
        c.set(ex1 + 1, 38, st_3)
        c.set(ex1 + 1, 39, st_0)

    # Vertical warp threads wrapping cleanly around the bottom roll
    for wx in warp_cols:
        c.vline(wx, 36, 40, P["kuro"][1])

    # --- 5. Twin Dark-Indigo Cotton Roll-Up Cords & Bow Loops (x=16 & x=31) ---
    for cx_cord in (16, 31):
        # Double cord descending from header rod & wrapping under the roll
        c.vline(cx_cord, 11, 41, P["navy"][0])
        c.vline(cx_cord + 1, 35, 41, P["navy"][2])
        # Tied traditional bow knot & dangling tassels resting on front of roll (y=33..43)
        c.set(cx_cord - 1, 34, P["navy"][2])
        c.set(cx_cord + 2, 34, P["navy"][2])
        c.set(cx_cord, 34, P["navy"][3])
        c.set(cx_cord - 1, 42, P["navy"][1])
        c.set(cx_cord + 1, 42, P["navy"][1])
        c.set(cx_cord + 1, 43, P["navy"][0])

    c.save("jp-j07-bamboo-sudare-blind")


# ==============================================================================
# 7. jp-j07-rain-chain-kusari (32x48, 2x3, Class A)
# Traditional Japanese hammered copper lotus-cup rain chain (kusari-doi)
# descending vertically from wooden gutter into a small pebble-filled stone
# catch basin.
# ==============================================================================
def gen_rain_chain_kusari() -> None:
    c = Canvas(32, 48)
    sh = P["kuro"][1]

    # Ground contact shadow beneath carved stone catch basin
    c.fill_ellipse(16.0, 44.5, 11.2, 2.8, sh)
    c.hline(8, 24, 47, sh)

    # --- 1. Top Wooden Eave Corner & Hammered Copper Gutter (x=2..29, y=1..10) ---
    dw_out = P["darkwood"][0]
    _draw_wood_top_plane(
        c, 2, 1, 29, 7,
        dw_out, P["darkwood"][2], P["darkwood"][4], P["wood"][4], P["wood"][5], P["darkwood"][1]
    )

    # Half-round hammered copper eave gutter (nokidoi, x=3..28, y=7..9) with verdigris patina touch
    cu_out = P["cha"][0]
    cu_dk = P["cha"][2]
    cu_md = P["rooftile"][3]
    cu_lt = P["rooftile"][4]
    cu_hi = P["rooftile"][5]
    cu_sp = P["rooftile"][6]

    c.hline(3, 28, 7, cu_hi)
    c.hline(3, 28, 8, cu_md)
    c.hline(3, 28, 9, cu_out)
    c.set(3, 8, cu_out)
    c.set(28, 8, cu_out)
    # Subtle verdigris turquoise patina flecks & gutter brackets
    for bx in (7, 24):
        c.vline(bx, 7, 9, P["kuro"][1])
    c.set(10, 8, P["teal"][3])
    c.set(21, 8, P["teal"][2])
    # Central copper downspout funnel drop (x=14..17, y=9..10)
    c.fill_rect(14, 9, 17, 10, cu_dk)
    c.set(14, 9, cu_hi)
    c.set(15, 10, cu_lt)

    # --- 2. Stone Catch Basin Filled with Wet River Pebbles (x=5..26, y=34..45) ---
    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]

    # Front vertical chiseled granite basin wall (y=38..44)
    for y in range(38, 45):
        rx = 10.5 if y < 43 else (9.5 if y == 43 else 8.0)
        x1, x2 = int(16 - rx), int(16 + rx)
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 44:
                c.set(x, y, st_out)
            else:
                col = st_4 if x < 13 else (st_3 if x < 20 else st_2)
                if y >= 42 and (x + y) % 4 == 0:
                    col = P["moss"][2] if x > 18 else P["moss"][3]
                c.set(x, y, col)

    # 3/4 Elliptical Stone Rim (cx=15.5, cy=37.0, rx=10.5, ry=3.8)
    c.fill_ellipse(15.5, 37.0, 10.5, 3.8, st_1)
    c.fill_ellipse(15.5, 36.8, 10.0, 3.4, st_5)
    c.fill_ellipse(15.5, 37.2, 8.2, 2.5, P["kuro"][1])  # wet interior basin well

    # Wet glistening river pebbles & rainwater ripple inside basin (x=8..23, y=35..39)
    pebbles = [
        (9, 37, P["kuro"][3]), (10, 37, P["kuro"][4]),
        (11, 36, P["stone"][4]), (12, 36, P["stone"][5]),
        (12, 38, P["tile"][3]), (13, 38, P["tile"][4]),
        (18, 36, P["kuro"][3]), (19, 36, P["kuro"][4]),
        (20, 37, P["stone"][3]), (21, 37, P["stone"][4]),
        (17, 38, P["tile"][2]), (18, 38, P["tile"][4]),
        (15, 39, P["kuro"][2]), (16, 39, P["kuro"][3]),
    ]
    for px, py, pcol in pebbles:
        c.set(px, py, pcol)
    # Glistening water splash droplets around chain anchor in center (x=14..17, y=37..38)
    c.set(14, 37, P["glass"][6])
    c.set(17, 37, P["glass"][5])
    c.set(15, 38, P["glass"][5])

    # --- 3. Four Hammered Copper Lotus Cups & Linking Chain Rings (y=11..37) ---
    cup_tops = (11, 17, 23, 29)
    for cy_top in cup_tops:
        # 5px tall flared hammered copper lotus-petal cup (cy_top .. cy_top+4)
        # Row 0 (cy_top): 3/4 open cup mouth (width 8px: x=12..19) showing dark hollow interior + water glint
        c.hline(12, 19, cy_top, cu_hi)
        c.hline(13, 18, cy_top, P["cha"][1])   # hollow dark inside of cup
        c.set(12, cy_top, cu_sp)               # bright left petal tip
        c.set(15, cy_top, P["glass"][5])       # rainwater glint inside cup
        c.set(19, cy_top, cu_md)

        # Row 1 (cy_top+1): wide sculpted lotus petals (x=12..19)
        c.set(12, cy_top + 1, cu_sp)
        c.set(13, cy_top + 1, cu_hi)
        c.set(14, cy_top + 1, cu_lt)
        c.set(15, cy_top + 1, cu_md)
        c.set(16, cy_top + 1, cu_lt)
        c.set(17, cy_top + 1, cu_md)
        c.set(18, cy_top + 1, cu_dk)
        c.set(19, cy_top + 1, cu_out)

        # Row 2 (cy_top+2): tapering mid belly (x=13..18)
        c.set(13, cy_top + 2, cu_hi)
        c.set(14, cy_top + 2, cu_lt)
        c.set(15, cy_top + 2, P["teal"][3] if cy_top == 23 else cu_md)  # touch of patina
        c.set(16, cy_top + 2, cu_md)
        c.set(17, cy_top + 2, cu_dk)
        c.set(18, cy_top + 2, cu_out)

        # Row 3 (cy_top+3): tapered cup base (x=14..17)
        c.set(14, cy_top + 3, cu_lt)
        c.set(15, cy_top + 3, cu_md)
        c.set(16, cy_top + 3, cu_dk)
        c.set(17, cy_top + 3, cu_out)

        # Row 4 & 5: copper chain link + glistening water trickle connecting to next cup
        c.set(15, cy_top + 4, cu_hi)
        c.set(16, cy_top + 4, cu_out)
        c.set(15, cy_top + 5, cu_md)
        c.set(16, cy_top + 5, P["glass"][5])

    # Final copper anchor chain link descending into wet pebbles (y=35..37)
    c.set(15, 35, cu_hi)
    c.set(16, 35, cu_dk)
    c.set(15, 36, cu_md)
    c.set(16, 36, cu_out)
    c.set(16, 37, cu_dk)

    c.save("jp-j07-rain-chain-kusari")


# ==============================================================================
# 8. jp-j07-furin-eave-stand (32x32, 2x2, Class B)
# Small wooden eave bracket / garden hanger suspending a clear painted glass
# Edo furin wind chime with crimson-and-white paper tanzaku strip fluttering.
# ==============================================================================
def gen_furin_eave_stand() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_3 = P["darkwood"][3]
    dw_4 = P["darkwood"][4]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]

    # Ground contact shadow beneath wooden stand base
    c.fill_rect(6, 28, 26, 30, sh)
    c.hline(8, 24, 31, sh)

    # --- 1. 3/4 Dark-Wood Display Base Block (x=5..25, y=24..29) ---
    # 4px deep 3/4 rectangular top plane (y=24..26) + 1px bevel (y=27) + 2px front face (y=28..29)
    _draw_wood_top_plane(c, 5, 24, 25, 28, dw_out, dw_2, dw_4, w_lt, w_hi, dw_2)
    c.hline(6, 24, 28, dw_3)
    c.hline(5, 25, 29, dw_out)
    c.set(5, 28, dw_out)
    c.set(25, 28, dw_out)
    # Soft circular shadow projected by suspended furin directly onto wooden base top!
    c.hline(18, 21, 25, dw_1)

    # Decorative smooth river pebble & moss tuft resting on left base corner (x=11..14, y=24..26)
    c.fill_rect(11, 25, 13, 26, P["moss"][3])
    c.set(12, 24, P["stone"][5])
    c.set(13, 25, P["stone"][3])

    # --- 2. Vertical Cedar Upright Post & Projecting Top Bracket Arm (x=6..25, y=1..25) ---
    # Vertical post on left (x=7..10, y=2..25)
    for y in range(2, 26):
        c.set(7, y, dw_out)
        c.set(8, y, w_hi if y < 18 else w_lt)
        c.set(9, y, dw_4)
        c.set(10, y, dw_out)

    # Top horizontal overhanging hanger arm (x=6..25, y=1..5)
    c.hline(6, 25, 1, dw_out)
    c.hline(7, 24, 2, P["cedar"][5])  # 2px 3/4 top strip of arm
    c.hline(7, 24, 3, w_hi)
    c.hline(7, 24, 4, dw_3)            # front face of arm
    c.hline(6, 25, 5, dw_out)
    c.vline(6, 1, 5, dw_out)
    c.vline(25, 1, 5, dw_out)

    # Diagonal wooden mortise knee-brace in inner corner (x=11..13, y=6..8)
    c.line(11, 8, 13, 6, w_lt)
    c.line(11, 9, 14, 6, dw_2)

    # --- 3. Painted Clear-Blue Edo Glass Furin Bell (cx=18.5, y=6..14) ---
    # Hanging silk thread from bracket arm (x=19, y=5..6)
    c.set(19, 5, P["red"][3])
    c.set(19, 6, P["red"][4])

    # Globular Edo glass dome (x=14..23, y=7..14, 10x8px)
    gl_out = P["glass"][1]
    gl_dk = P["glass"][2]
    gl_md = P["glass"][3]
    gl_lt = P["glass"][4]
    gl_hi = P["glass"][5]
    gl_sp = P["glass"][6]

    # Top glass crown (y=7)
    c.hline(17, 20, 7, gl_lt)
    c.set(17, 7, gl_sp)
    # Upper shoulder (y=8, x=15..22)
    c.hline(15, 22, 8, gl_lt)
    c.set(15, 8, gl_md)
    c.set(16, 8, P["white"][6])  # crisp curved glass specular shine!
    c.set(17, 8, gl_sp)
    c.set(22, 8, gl_dk)

    # Round glass belly (y=9..12, x=14..23)
    for gy in range(9, 13):
        for gx in range(14, 24):
            if gx == 14:
                col = gl_md
            elif gx == 23:
                col = gl_out
            elif gx <= 16 and gy <= 10:
                col = gl_sp
            elif gx <= 19:
                col = gl_hi
            elif gx <= 21:
                col = gl_lt
            else:
                col = gl_dk
            c.set(gx, gy, col)

    # Specular arc + Hand-painted Edo crimson goldfish & white water ripple on glass belly!
    c.set(15, 9, P["white"][6])
    c.set(15, 10, P["white"][6])
    # Tiny painted red goldfish swimming across glass (x=18..21, y=10..11)
    c.set(18, 10, P["red"][4])
    c.set(19, 10, P["red"][3])
    c.set(20, 11, P["red"][4])
    c.set(21, 10, P["orange"][4])
    # Delicate painted white wave ripple (x=16..19, y=12)
    c.set(16, 12, P["white"][6])
    c.set(17, 12, P["white"][5])

    # 3/4 Open Glass Bell Mouth Rim & Glass Clapper Bead (y=13..14, x=15..22)
    c.hline(15, 22, 13, gl_sp)
    c.hline(16, 21, 13, gl_dk)   # dark inner bell rim cavity
    c.hline(16, 21, 14, gl_hi)
    c.set(15, 13, gl_md)
    c.set(22, 13, gl_out)
    c.set(19, 14, P["red"][4])   # tiny painted glass clapper bead!

    # --- 4. Gently Fluttering Crimson-and-White Paper Tanzaku Strip (x=17..23, y=15..22) ---
    # Clean 2px air gap between bottom of tanzaku (y=22) and wooden base top (y=24)!
    c.set(19, 15, P["white"][5])

    for ty in range(16, 23):
        sway = 0 if ty <= 18 else (1 if ty <= 20 else 2)
        tx1 = 17 + sway
        tx2 = 21 + sway
        for tx in range(tx1, tx2 + 1):
            if tx == tx2 or ty == 22:
                col = P["red"][2] if ty >= 20 else P["coolwhite"][2]
            elif ty >= 20:
                col = P["red"][4] if (tx - tx1) <= 2 else P["red"][3]
            else:
                col = P["white"][6] if (tx - tx1) <= 2 else P["white"][5]
            c.set(tx, ty, col)

    # Delicate vertical ink calligraphy strokes & white wave dot on tanzaku
    c.set(19, 17, P["navy"][2])
    c.set(19, 18, P["navy"][2])
    c.set(20, 19, P["navy"][3])
    c.set(20, 21, P["white"][6])
    c.set(21, 21, P["pink"][5])

    c.save("jp-j07-furin-eave-stand")


# ==============================================================================
# 9. jp-j07-futon-airing-rail (48x32, 3x2, Class B)
# Wooden balcony railing draped with two puffy quilted Japanese futons
# (crimson floral and navy-cream) airing in sunlight with wicker futon-beater.
# ==============================================================================
def gen_futon_airing_rail() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_2 = P["darkwood"][2]
    dw_4 = P["darkwood"][4]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][5]

    # Ground contact shadow beneath balcony railing
    c.fill_rect(3, 28, 45, 30, sh)
    c.hline(6, 42, 31, sh)

    # --- 1. Wooden Veranda / Balcony Railing (Tesuri, x=2..45, y=5..29) ---
    # Bottom wooden sill rail (x=3..44, y=25..28)
    c.hline(3, 44, 25, dw_out)
    c.hline(4, 43, 26, w_hi)
    c.hline(4, 43, 27, w_md)
    c.hline(3, 44, 28, dw_out)

    # Top horizontal handrail visible in gaps (x=5..42, y=6..9)
    c.hline(5, 42, 6, dw_out)
    c.hline(6, 41, 7, P["cedar"][6])
    c.hline(6, 41, 8, w_lt)
    c.hline(5, 42, 9, dw_out)

    # Vertical wooden balusters peeking in center gap & below draped futons (y=9..25)
    for bx in range(8, 40, 4):
        c.vline(bx, 9, 25, dw_2)
        c.vline(bx + 1, 9, 25, w_lt)
        c.vline(bx + 2, 9, 25, dw_out)

    # Left & Right Sturdy Square Cedar End-Posts (x=2..6 & x=41..45, y=4..29)
    for px1, px2 in ((2, 6), (41, 45)):
        # 3/4 post cap (y=4..6)
        c.fill_rect(px1, 4, px2, 6, w_hi)
        c.stroke_rect(px1, 4, px2, 6, dw_out)
        c.hline(px1 + 1, px2 - 1, 5, P["cedar"][6])
        # Post shaft (y=7..29)
        for y in range(7, 29):
            c.set(px1, y, dw_out)
            c.set(px1 + 1, y, w_hi if y < 22 else w_lt)
            c.set(px1 + 2, y, w_lt)
            c.set(px1 + 3, y, dw_4)
            c.set(px2, y, dw_out)
        c.hline(px1, px2, 29, dw_out)

    # --- 2. Left Puffy Quilted Futon: Crimson Floral Kakebuton (x=7..23, y=4..23) ---
    # Cast shadow on balusters directly beneath hanging hem (y=24)
    c.hline(8, 23, 24, dw_out)

    rd_out = P["red"][0]
    rd_1 = P["red"][1]
    rd_2 = P["red"][2]
    rd_3 = P["red"][3]
    rd_4 = P["red"][4]
    rd_5 = P["red"][5]

    # Plump 6px-deep 3/4 sun-warmed folded top roll over the handrail (y=4..9) + puffy front drape (y=10..23)
    for y in range(4, 24):
        inset = 1 if y in (4, 23) else 0
        x1, x2 = 7 + inset, 23 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (4, 23):
                c.set(x, y, rd_out if (x == x2 or y == 23) else rd_1)
            elif y <= 8:
                # Rounded sunlit 3/4 top fold over rail!
                col = rd_5 if (y in (5, 6) and x < 20) else rd_4
                c.set(x, y, col)
            elif y == 9:
                # Front fold crest highlight
                c.set(x, y, rd_5 if x < 19 else rd_4)
            else:
                # Vertical plush quilted front face (y=10..22)
                col = rd_3 if (x < 19 and y < 20) else rd_2
                c.set(x, y, col)

    # Classic Japanese white cotton rectangular inner collar/window frame (x=11..19, y=6..19)
    # Wraps over the top 3/4 fold (y=6..9) and down the front (y=10..19) to reinforce 3/4 curvature!
    for y in range(6, 20):
        for x in range(11, 20):
            if 13 <= x <= 17 and 8 <= y <= 17:
                continue  # inner patterned center medallion
            wcol = P["white"][6] if y <= 10 or x <= 14 else P["white"][5]
            if y == 19 or x == 19:
                wcol = P["coolwhite"][3]
            c.set(x, y, wcol)

    # Crisp pink-and-gold floral blossom motifs across the crimson brocade
    for fx, fy in ((9, 7), (20, 7), (9, 13), (15, 12), (21, 14), (9, 19), (15, 21), (20, 20)):
        c.set(fx, fy, P["yellow"][5])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if 8 <= fx + dx <= 22 and 5 <= fy + dy <= 22:
                c.set(fx + dx, fy + dy, P["pink"][5] if fy < 14 else P["pink"][4])

    # --- 3. Right Puffy Quilted Futon: Indigo-Navy & Cream Pattern (x=25..40, y=4..23) ---
    c.hline(25, 40, 24, dw_out)

    nv_out = P["navy"][0]
    nv_1 = P["navy"][1]
    nv_2 = P["navy"][2]
    nv_3 = P["navy"][3]
    nv_4 = P["navy"][4]
    nv_5 = P["navy"][5]

    for y in range(4, 24):
        inset = 1 if y in (4, 23) else 0
        x1, x2 = 25 + inset, 40 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (4, 23):
                c.set(x, y, nv_out if (x == x2 or y == 23) else nv_1)
            elif y <= 8:
                col = nv_5 if (y in (5, 6) and x < 37) else nv_4
                c.set(x, y, col)
            elif y == 9:
                c.set(x, y, nv_5 if x < 36 else nv_4)
            else:
                col = nv_3 if (x < 36 and y < 20) else nv_2
                c.set(x, y, col)

    # Cream inner rectangular border wrapping over 3/4 top curve & front (x=28..37, y=6..19)
    for y in range(6, 20):
        for x in range(28, 38):
            if 30 <= x <= 35 and 8 <= y <= 17:
                continue
            ccol = P["cream"][6] if (y <= 10 or x <= 31) else P["cream"][5]
            if y == 19 or x == 37:
                ccol = P["cream"][3]
            c.set(x, y, ccol)

    # Crisp white/sky diamond-crest motifs on indigo quilt
    for dx_p, dy_p in ((27, 12), (32, 11), (33, 15), (27, 19), (32, 21)):
        c.set(dx_p, dy_p, P["white"][6])
        c.set(dx_p + 1, dy_p, P["blue"][5])
        c.set(dx_p, dy_p + 1, P["blue"][5])

    # Plump rounded buckwheat pillow (makura) airing on top of right futon's 3/4 fold (x=28..36, y=2..6)
    c.hline(29, 36, 7, nv_2)  # soft contact shadow on futon fold
    c.hline(29, 35, 2, P["coolwhite"][1])
    c.hline(29, 35, 6, P["coolwhite"][2])
    c.vline(28, 3, 5, P["coolwhite"][1])
    c.vline(36, 3, 5, P["coolwhite"][1])
    c.fill_rect(29, 3, 35, 5, P["white"][6])
    c.hline(29, 35, 5, P["coolwhite"][4])
    # Traditional blue patterned center band wrap around pillow
    c.fill_rect(31, 3, 33, 5, P["blue"][3])
    c.hline(31, 32, 3, P["blue"][5])
    c.set(32, 4, P["white"][6])

    # --- 4. Woven Rattan/Wicker Futon-Beater (Futon-Tataki) Resting at Right (x=36..43, y=13..26) ---
    rt_out = P["wood"][1]
    rt_md = P["straw"][3]
    rt_hi = P["straw"][5]

    # Clover/heart triple-loop woven rattan beater head (x=36..42, y=13..19)
    loop_pixels = [
        (38, 13), (39, 13), (40, 13),
        (37, 14), (41, 14),
        (36, 15), (38, 15), (40, 15), (42, 15),
        (36, 16), (39, 16), (42, 16),
        (37, 17), (38, 17), (40, 17), (41, 17),
        (38, 18), (39, 18), (40, 18),
    ]
    for lx, ly in loop_pixels:
        c.set(lx + 1, ly + 1, nv_out if lx < 40 else dw_out)  # crisp drop shadow
    for lx, ly in loop_pixels:
        c.set(lx, ly, rt_hi if ly <= 15 or lx <= 38 else rt_md)

    # Slender wrapped rattan handle extending diagonally down-right (x=39..42, y=19..26)
    c.line(39, 19, 42, 25, rt_hi)
    c.line(40, 19, 43, 25, rt_out)
    c.set(42, 26, P["red"][3])  # red hanging cord loop at handle tip

    c.save("jp-j07-futon-airing-rail")


# ==============================================================================
# 10. jp-j07-laundry-pole-yukata (48x48, 3x3, Class A)
# Traditional garden bamboo laundry pole on twin wooden V-supports drying an
# indigo-white patterned cotton yukata and hand towels in the breeze.
# ==============================================================================
def gen_laundry_pole_yukata() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    # Ground contact shadows: under left stone block, under right stone block, and soft sway shadow under yukata
    c.fill_rect(3, 44, 11, 46, sh)
    c.fill_rect(37, 44, 45, 46, sh)
    c.fill_ellipse(20.5, 45.0, 6.0, 1.8, sh)

    dw_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][5]

    # --- 1. Twin Concrete/Granite Base Weight Blocks (Monohoshi-ishi, Left x=3..10, Right x=37..44, y=38..45) ---
    st_out = P["stone"][0]
    for bx1, bx2 in ((3, 10), (37, 44)):
        # 4px deep 3/4 rectangular stone top plane (y=38..41) + 1px bevel (y=42) + 2px front face (y=43..44)
        _draw_wood_top_plane(
            c, bx1, 38, bx2, 43,
            st_out, P["stone"][3], P["stone"][4], P["stone"][5], P["stone"][6], P["stone"][2]
        )
        c.hline(bx1 + 1, bx2 - 1, 43, P["stone"][3])
        c.hline(bx1 + 1, bx2 - 1, 44, P["stone"][2])
        c.hline(bx1, bx2, 45, st_out)
        c.vline(bx1, 43, 45, st_out)
        c.vline(bx2, 43, 45, st_out)

    # --- 2. Twin Wooden Uprights & Crossed V-Supports (Left cx=6.5, Right cx=40.5, y=5..40) ---
    for px in (6, 40):
        # Vertical cedar post rising from center of stone block (x=px..px+2, y=12..40)
        for y in range(12, 41):
            c.set(px - 1, y, dw_out)
            c.set(px, y, w_hi if y < 30 else w_lt)
            c.set(px + 1, y, w_md)
            c.set(px + 2, y, dw_out)
        # Crossed wooden V-fork cradle arms at top (y=5..13) holding the bamboo pole!
        # Left arm of V
        c.line(px - 3, 5, px, 12, w_hi)
        c.line(px - 2, 5, px + 1, 12, w_md)
        c.line(px - 4, 6, px - 1, 12, dw_out)
        # Right arm of V
        c.line(px + 4, 5, px + 1, 12, w_hi)
        c.line(px + 5, 5, px + 2, 12, dw_out)
        # Black hemp twine lashing knot at V-crotch (y=11..13)
        c.fill_rect(px - 1, 11, px + 2, 13, P["kuro"][1])
        c.hline(px, px + 1, 11, P["kuro"][3])

    # --- 3. Long Segmented Bamboo Laundry Pole (Monohoshi-zao, x=1..46, y=8..10) ---
    bm_hi = P["straw"][5]
    bm_md = P["moss"][4]
    bm_dk = P["moss"][2]
    bm_out = P["moss"][0]

    c.hline(1, 46, 8, bm_hi)
    c.hline(1, 46, 9, bm_md)
    c.hline(1, 46, 10, bm_dk)
    # Bamboo node rings spaced every 7px + dark hollow end-caps
    for nx in range(4, 45, 7):
        c.vline(nx, 8, 10, P["straw"][4])
        c.set(nx + 1, 9, bm_out)
    c.vline(1, 8, 10, bm_out)
    c.vline(46, 8, 10, bm_out)

    # --- 4. Indigo-and-White Patterned Summer Cotton Yukata Threaded on Pole (x=9..30, y=8..41) ---
    nv_0 = P["navy"][0]
    nv_1 = P["navy"][1]
    nv_2 = P["navy"][2]
    nv_3 = P["navy"][3]
    nv_4 = P["navy"][4]
    wh_hi = P["white"][6]
    wh_md = P["white"][5]
    wh_sh = P["coolwhite"][3]

    # (A) Outstretched Left & Right Kimono Sleeves (Tamoto, x=9..15 & x=24..30, y=8..20)
    # Bamboo pole threads straight through the cuffs at x=9 & x=30!
    for sx1, sx2, is_left in ((9, 15, True), (24, 30, False)):
        for y in range(8, 21):
            # Rounded bottom corner of tamoto sleeve pouch at outer edge (y=19..20)
            x_start = sx1 + (1 if (is_left and y == 20) else 0)
            x_end = sx2 - (1 if (not is_left and y == 20) else 0)
            for x in range(x_start, x_end + 1):
                if y == 8:
                    col = nv_4 if (x % 2 == 0) else nv_3
                elif y == 20 or (is_left and x == x_start) or (not is_left and x == x_end):
                    col = nv_0 if y == 20 else nv_1
                else:
                    col = nv_3 if (x + y < (30 if is_left else 43)) else nv_2
                c.set(x, y, col)
        # Open cuff slit at y=9..12 where bamboo pole emerges
        cuff_x = sx1 if is_left else sx2
        c.vline(cuff_x, 9, 11, wh_md)

    # (B) Main Yukata Shoulders, Collar & Gently Swaying Full-Length Robe Body (x=15..25, y=8..41)
    for y in range(8, 42):
        # Gentle rightward summer breeze sway near lower hem!
        sway = 0 if y < 26 else (1 if y < 35 else 2)
        rx1 = 15 + (sway // 2)
        rx2 = 24 + sway
        for x in range(rx1, rx2 + 1):
            if y == 8:
                col = nv_4
            elif x == rx1:
                col = nv_1
            elif x in (rx2, rx2 - 1) and y == 41:
                col = nv_0
            elif y == 41 or x == rx2:
                col = nv_0
            else:
                # Vertical cotton fabric drape folds catching top-left sun
                fold = (x - rx1) % 4
                if fold in (0, 1) and y < 36:
                    col = nv_4 if y < 16 else nv_3
                else:
                    col = nv_2 if y < 34 else nv_1
            c.set(x, y, col)

    # Crisp White Layered Yukata V-Collar (Eri, x=17..22, y=8..16) & Center Overlap Seam
    c.line(17, 8, 20, 15, wh_hi)
    c.line(18, 8, 20, 14, wh_md)
    c.line(22, 8, 20, 15, wh_md)
    c.set(19, 9, P["darkwood"][1])  # neck opening hollow
    c.set(20, 9, P["darkwood"][1])
    c.set(19, 10, nv_1)
    c.set(20, 10, nv_1)
    # Diagonal front overlap seam running down robe
    c.line(20, 16, 22, 39, nv_1)

    # Crisp White & Sky-Blue Dyed Summer Asanoha / Morning-Glory Floral Clusters Across Yukata!
    floral_clusters = [
        (12, 13), (11, 17),          # left sleeve
        (27, 12), (28, 16),          # right sleeve
        (17, 18), (22, 21),          # upper robe
        (18, 26), (22, 29),          # mid robe
        (19, 34), (24, 37), (21, 39) # swaying hem
    ]
    for fx, fy in floral_clusters:
        c.set(fx, fy, wh_hi)
        c.set(fx + 1, fy, P["blue"][5])
        c.set(fx, fy + 1, P["blue"][5])
        c.set(fx - 1, fy, wh_md)
        if fy % 2 == 0:
            c.set(fx, fy - 1, wh_md)

    # --- 5. Two Cotton Tenugui Hand Towels Drying on Right Side of Pole (x=32..37, y=8..25) ---
    # Rear folded towel layer peeking behind at bottom-right (3/4 depth!)
    c.fill_rect(33, 22, 37, 25, wh_sh)
    c.vline(37, 9, 25, P["coolwhite"][1])
    c.hline(33, 37, 25, P["coolwhite"][1])

    # Front crisp white cotton tenugui towel (x=32..36, y=8..23, swaying 1px right at bottom)
    for y in range(8, 24):
        sw = 1 if y >= 19 else 0
        for x in range(32 + sw, 36 + sw + 1):
            if x == 36 + sw or y == 23:
                col = wh_sh
            else:
                col = wh_hi if (x - (32 + sw)) <= 2 else wh_md
            c.set(x, y, col)

    # Classic blue Mame-Shibori (polka-dot) dye pattern & crimson bottom stripe on tenugui towel!
    for dy_t in (11, 14, 17):
        c.set(33, dy_t, P["blue"][4])
        c.set(35, dy_t + 1, P["blue"][3])
    c.hline(33, 36, 21, P["red"][3])

    c.save("jp-j07-laundry-pole-yukata")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-engawa-watermelon", 3, 2, "B"),
    ("jp-j07-engawa-cushion-tea", 3, 2, "B"),
    ("jp-j07-shoji-sliding-open", 3, 3, "A"),
    ("jp-j07-ranma-transom-carv", 3, 2, "A"),
    ("jp-j07-genkan-shoe-step", 3, 2, "B"),
    ("jp-j07-bamboo-sudare-blind", 3, 3, "A"),
    ("jp-j07-rain-chain-kusari", 2, 3, "A"),
    ("jp-j07-furin-eave-stand", 2, 2, "B"),
    ("jp-j07-futon-airing-rail", 3, 2, "B"),
    ("jp-j07-laundry-pole-yukata", 3, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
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
        "J07 Tatami, Kominka & Garden - Batch j07_b05 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_engawa_watermelon()
    gen_engawa_cushion_tea()
    gen_shoji_sliding_open()
    gen_ranma_transom_carv()
    gen_genkan_shoe_step()
    gen_bamboo_sudare_blind()
    gen_rain_chain_kusari()
    gen_furin_eave_stand()
    gen_futon_airing_rail()
    gen_laundry_pole_yukata()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
