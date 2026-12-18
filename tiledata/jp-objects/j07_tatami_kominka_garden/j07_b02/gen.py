#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b02
(전통 장롱·가전·생활 가구 10종)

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


# ==============================================================================
# Shared Wood & Hardware Helpers
# ==============================================================================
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
    # Inner subtle highlight near top-left
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_drawer_box(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    seam: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    iron_dk: RGBA,
    iron_hi: RGBA,
    double_pull: bool = False,
) -> None:
    """Draws a recessed wooden drawer front with top bevel, wood grain, and forged iron pull(s)."""
    c.stroke_rect(x1, y1, x2, y2, seam)
    for y in range(y1 + 1, y2):
        for x in range(x1 + 1, x2):
            col = lt if y == y1 + 1 else (dk if y == y2 - 1 else md)
            if y > y1 + 1 and y < y2 - 1 and ((x + y * 3) % 6 == 0):
                col = dk
            c.set(x, y, col)

    cy = (y1 + y2) // 2
    if double_pull and (x2 - x1) >= 10:
        px_list = [x1 + 3, x2 - 3]
        for px in px_list:
            c.hline(px - 1, px + 1, cy, iron_dk)
            c.set(px, cy, iron_hi)
            if y2 - y1 >= 5:
                c.hline(px - 1, px + 1, cy + 1, iron_dk)
        # Central keyhole lockplate
        mx = (x1 + x2) // 2
        c.fill_rect(mx, y1 + 1, mx + 1, y1 + 2, iron_dk)
        c.set(mx, y1 + 1, iron_hi)
    else:
        mx = (x1 + x2) // 2
        c.hline(mx - 1, mx + 1, cy, iron_dk)
        c.set(mx, cy, iron_hi)
        if y2 - y1 >= 5:
            c.set(mx - 1, cy + 1, iron_dk)
            c.set(mx + 1, cy + 1, iron_dk)
            c.set(mx, cy + 1, iron_hi)


# ==============================================================================
# 1. jp-j07-tansu-chest-lg (48x48, 3x3, Class A)
# Stepped Japanese kaidan-dansu staircase chest of drawers in rich chestnut wood
# with ornate dark iron corner brackets, sliding doors and drawer pulls.
# ==============================================================================
def gen_tansu_chest_lg() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_rect(4, 44, 45, 46, sh)
    c.hline(5, 44, 47, sh)

    w_out = P["darkwood"][0]
    w_eave = P["darkwood"][1]
    w_seam = P["darkwood"][1]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_top_md = P["cha"][4]
    w_top_lt = P["wood"][5]
    w_top_hi = P["cedar"][5]

    ir_dk = P["kuro"][0]
    ir_md = P["kuro"][2]
    ir_hi = P["steel"][4]
    brass = P["yellow"][3]

    # 4 ascending staircase steps from left to right:
    # Step 1 (leftmost lowest):  x=3..13, top y=26..33, front y=34..44
    # Step 2 (mid-left):         x=13..23, top y=18..25, front y=26..44
    # Step 3 (mid-right):        x=23..33, top y=10..17, front y=18..44
    # Step 4 (rightmost tallest):x=33..44, top y=2..9,   front y=10..44
    steps = [
        (33, 44, 2, 9, 10),
        (23, 33, 10, 17, 18),
        (13, 23, 18, 25, 26),
        (3, 13, 26, 33, 34),
    ]

    # Paint solid chestnut body front faces first (right to left so shared risers interlock cleanly)
    for sx1, sx2, ty1, ty2, fy1 in steps:
        for y in range(fy1, 45):
            for x in range(sx1, sx2 + 1):
                if x == sx1 or x == sx2 or y == 44:
                    c.set(x, y, w_out)
                else:
                    col = w_md if (x + y) % 5 != 0 else w_dk
                    if x == sx1 + 1:
                        col = w_lt
                    c.set(x, y, col)

    # Unify interior chestnut wood frame across the full chest below step intersections
    for y in range(11, 44):
        x_start = 34 if y < 18 else (24 if y < 26 else (14 if y < 34 else 4))
        for x in range(x_start, 44):
            col = w_md
            if (y % 4 == 0) and ((x + y * 2) % 5 != 0):
                col = w_dk
            elif (x + y * 3) % 11 == 0:
                col = w_lt
            c.set(x, y, col)

    # Outer vertical silhouettes & base plinth
    c.vline(33, 2, 10, w_out)
    c.vline(23, 10, 18, w_out)
    c.vline(13, 18, 26, w_out)
    c.vline(3, 26, 44, w_out)
    c.vline(44, 2, 44, w_out)
    c.hline(3, 44, 44, w_out)
    c.hline(4, 43, 43, P["darkwood"][2])

    # Paint each step's 6px-deep 3/4 wooden tread + 1px front bevel + 1px eave shadow
    for sx1, sx2, ty1, ty2, _ in steps:
        _draw_wood_top_plane(c, sx1, ty1, sx2, ty2, w_out, w_dk, w_top_md, w_top_lt, w_top_hi, w_eave)
        # Cast subtle vertical riser shadow on the taller step wall immediately to the right
        if sx2 < 44:
            c.vline(sx2, ty1, ty2 - 1, w_out)
            c.vline(sx2 + 1, ty1, ty2 - 2, w_dk)

    # Structural timber frame dividers (stiles & rails)
    c.hline(34, 43, 18, w_lt)
    c.hline(24, 43, 26, w_lt)
    c.hline(14, 43, 34, w_lt)
    c.vline(13, 34, 43, w_lt)
    c.vline(23, 26, 34, w_lt)
    c.vline(30, 34, 43, w_lt)

    # Compartment 1: Top-right twin small apothecary drawers (x=35..42, y=11..17)
    _draw_drawer_box(c, 35, 11, 42, 14, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)
    _draw_drawer_box(c, 35, 14, 42, 17, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)

    # Compartment 2: Upper-mid right drawer + small sliding door (x=25..42, y=19..25)
    _draw_drawer_box(c, 25, 19, 33, 25, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)
    _draw_drawer_box(c, 34, 19, 42, 25, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)

    # Compartment 3: Mid-left medium drawer under step 2 (x=15..22, y=27..33)
    _draw_drawer_box(c, 15, 27, 22, 33, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)

    # Compartment 4: Mid-right sliding double hikido cabinet doors (x=24..42, y=27..33)
    c.stroke_rect(24, 27, 42, 33, w_seam)
    # Left sliding panel (x=25..33) with vertical wood slats
    for x in range(25, 33):
        col = w_lt if x % 2 == 1 else w_dk
        c.vline(x, 28, 32, col)
    c.vline(33, 27, 33, w_seam)  # door overlap stile
    # Right sliding panel (x=34..41)
    for x in range(34, 42):
        col = w_md if x % 2 == 0 else w_dk
        c.vline(x, 28, 32, col)
    # Recessed oval iron hikite finger pulls
    c.vline(31, 29, 31, ir_dk)
    c.set(31, 30, ir_hi)
    c.vline(35, 29, 31, ir_dk)
    c.set(35, 30, ir_hi)

    # Compartment 5: Bottom-left drawer under lowest step (x=5..12, y=35..42)
    _draw_drawer_box(c, 5, 35, 12, 42, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi)

    # Compartment 6: Bottom-center stacked wide drawers (x=14..29, y=35..42)
    _draw_drawer_box(c, 14, 35, 29, 38, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi, double_pull=True)
    _draw_drawer_box(c, 14, 39, 29, 42, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi, double_pull=True)

    # Compartment 7: Bottom-right deep safe drawer with heavy ornate iron lockplate (x=31..42, y=35..42)
    _draw_drawer_box(c, 31, 35, 42, 42, w_seam, w_dk, w_md, w_lt, ir_dk, ir_hi, double_pull=True)
    c.fill_rect(36, 36, 37, 38, ir_dk)
    c.set(36, 37, brass)

    # Ornate forged black-iron corner kanagu brackets along steps and outer base corners
    corner_brackets = [
        (34, 10, 1, 1), (43, 10, -1, 1),
        (24, 18, 1, 1), (14, 26, 1, 1),
        (4, 34, 1, 1),
        (4, 42, 1, -1), (43, 42, -1, -1),
        (13, 42, 1, -1), (30, 42, -1, -1),
    ]
    for bx, by, dx, dy in corner_brackets:
        c.set(bx, by, ir_dk)
        c.set(bx + dx, by, ir_dk)
        c.set(bx + 2 * dx, by, ir_md)
        c.set(bx, by + dy, ir_dk)
        c.set(bx, by, ir_hi)
        # Warm chestnut sheen highlight adjacent to iron fitting
        if c.get(bx + dx, by + dy) == w_md:
            c.set(bx + dx, by + dy, P["cha"][3])

    c.save("jp-j07-tansu-chest-lg")


# ==============================================================================
# 2. jp-j07-mizuya-cupboard (48x48, 3x3, Class A)
# Tall traditional Japanese mizuya-dansu kitchen sideboard with slatted sliding
# doors and glass upper cabinet showing stacked blue-white ceramic bowls & teapots.
# ==============================================================================
def gen_mizuya_cupboard() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    # Contact shadow
    c.fill_rect(4, 44, 44, 46, sh)
    c.hline(5, 43, 47, sh)

    w_out = P["darkwood"][0]
    w_eave = P["darkwood"][1]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][4]
    top_md = P["cedar"][3]
    top_lt = P["cedar"][4]
    top_hi = P["cedar"][5]

    ir_dk = P["kuro"][0]
    ir_hi = P["steel"][4]

    # Upper hutch body (x=5..42, y=2..24)
    c.fill_rect(5, 9, 42, 24, w_md)
    c.stroke_rect(5, 9, 42, 24, w_out)
    # 6px-deep 3/4 wooden top plane (y=2..9: top y=2..7, bevel y=8, eave y=9)
    _draw_wood_top_plane(c, 5, 2, 42, 9, w_out, w_dk, top_md, top_lt, top_hi, w_eave)

    # Upper sliding glass doors frame (x=7..40, y=10..23)
    c.stroke_rect(7, 10, 40, 23, w_dk)
    # Dark interior backing behind glass panes
    c.fill_rect(8, 11, 39, 22, P["glass"][0])
    # Interior wooden middle dish shelf at y=17
    c.hline(8, 39, 17, P["wood"][3])
    c.hline(8, 39, 18, P["darkwood"][1])

    # --- Ceramics inside upper glass cabinet ---
    # Top shelf left (x=9..21, y=12..16): Two stacks of blue-and-white sometsuke rice bowls
    # Stack 1 (x=10..14)
    c.hline(10, 14, 13, P["white"][6])
    c.hline(10, 14, 14, P["blue"][3])
    c.hline(11, 13, 15, P["white"][5])
    c.hline(11, 13, 16, P["blue"][2])
    # Stack 2 (x=16..20): wider shallow cobalt plates
    c.hline(16, 20, 14, P["white"][6])
    c.hline(16, 20, 15, P["blue"][4])
    c.hline(17, 19, 16, P["coolwhite"][4])

    # Top shelf right (x=26..38, y=12..16): Celadon green teacups + tall white sake bottle
    c.fill_rect(27, 14, 29, 16, P["midori"][5])
    c.hline(27, 29, 14, P["midori"][6])
    c.fill_rect(31, 14, 33, 16, P["midori"][4])
    c.hline(31, 33, 14, P["midori"][6])
    # White & cobalt tokkuri flask (x=35..37, y=12..16)
    c.vline(36, 12, 13, P["white"][6])
    c.fill_rect(35, 14, 37, 16, P["white"][5])
    c.hline(35, 37, 15, P["blue"][3])

    # Bottom glass shelf left (x=9..21, y=19..22): Round blue-and-white ceramic teapot (kyusu/dobin)
    c.fill_rect(11, 19, 15, 22, P["white"][6])
    c.hline(11, 15, 21, P["blue"][3])
    c.set(12, 20, P["blue"][4])
    c.set(14, 20, P["blue"][4])
    c.set(10, 20, P["white"][5])  # spout
    c.hline(12, 14, 18, P["darkwood"][3])  # arched bamboo handle
    # Small matching bowl beside teapot (x=17..20)
    c.hline(17, 20, 20, P["white"][6])
    c.hline(17, 20, 21, P["blue"][3])
    c.hline(18, 19, 22, P["coolwhite"][4])

    # Bottom glass shelf right (x=26..38, y=19..22): Terracotta kyusu teapot + stacked white bowls
    c.fill_rect(27, 20, 30, 22, P["aka"][4])
    c.hline(28, 29, 19, P["aka"][5])
    c.set(26, 20, P["aka"][3])  # side handle/spout
    # Stacked bowls (x=33..37)
    c.hline(33, 37, 19, P["white"][6])
    c.hline(33, 37, 20, P["blue"][3])
    c.hline(33, 37, 21, P["white"][5])
    c.hline(34, 36, 22, P["blue"][2])

    # Subtle diagonal glass sheen streaks & central overlapping wooden sliding door stiles
    c.line(9, 14, 12, 11, P["glass"][5])
    c.line(27, 15, 31, 11, P["glass"][5])
    c.line(35, 21, 38, 18, P["glass"][4])
    # Wooden mullions & center door overlap (x=23..24)
    c.vline(23, 10, 23, w_lt)
    c.vline(24, 10, 23, w_out)
    c.vline(25, 11, 22, P["glass"][1])
    # Finger grooves on glass door stiles
    c.vline(8, 16, 18, ir_dk)
    c.vline(39, 16, 18, ir_dk)

    # --- Lower Sideboard Section (projects 1px wider: x=4..43, y=24..44) ---
    # 3/4 visible counter ledge lip at y=24..26
    c.hline(4, 43, 24, w_out)
    c.hline(5, 42, 24, top_lt)
    c.hline(5, 42, 25, top_hi)
    c.set(4, 25, w_out)
    c.set(43, 25, w_out)
    c.fill_rect(4, 26, 43, 44, w_md)
    c.stroke_rect(4, 26, 43, 44, w_out)
    c.hline(5, 42, 26, w_eave)

    # Row of 3 utility drawers (y=27..31)
    _draw_drawer_box(c, 6, 27, 16, 31, w_eave, w_dk, w_md, w_hi, ir_dk, ir_hi)
    _draw_drawer_box(c, 18, 27, 29, 31, w_eave, w_dk, w_md, w_hi, ir_dk, ir_hi)
    _draw_drawer_box(c, 31, 27, 41, 31, w_eave, w_dk, w_md, w_hi, ir_dk, ir_hi)

    # Horizontal divider rail
    c.hline(5, 42, 32, w_hi)

    # Lower twin slatted (koshi) sliding wooden doors (x=6..41, y=33..42)
    c.stroke_rect(6, 33, 41, 42, w_eave)
    # Left slatted door (x=7..23)
    c.stroke_rect(7, 34, 23, 41, w_lt)
    for x in range(8, 23):
        col = top_lt if (x % 2 == 0) else w_eave
        c.vline(x, 35, 40, col)
    c.hline(7, 23, 37, w_lt)  # horizontal mid transom bar

    # Right slatted door (x=24..40, recessed 1px behind left door)
    c.vline(24, 33, 42, w_out)
    c.stroke_rect(25, 34, 40, 41, w_md)
    for x in range(26, 40):
        col = w_hi if (x % 2 == 0) else w_eave
        c.vline(x, 35, 40, col)
    c.hline(25, 40, 37, w_md)

    # Dark iron hikite pulls on slatted doors
    c.fill_rect(21, 37, 22, 38, ir_dk)
    c.set(21, 37, ir_hi)
    c.fill_rect(26, 37, 27, 38, ir_dk)
    c.set(27, 37, ir_hi)

    # Plinth base & corner iron brackets
    c.hline(5, 42, 43, w_dk)
    for bx in (5, 42):
        c.set(bx, 43, ir_dk)
        c.set(bx, 42, ir_hi)

    c.save("jp-j07-mizuya-cupboard")


# ==============================================================================
# 3. jp-j07-butsudan-altar (32x48, 2x3, Class A)
# Traditional dark lacquer household Buddhist altar cabinet with open folding
# doors revealing warm gold interior, brass bell, incense burner, white flowers
# and small fruit offering.
# ==============================================================================
def gen_butsudan_altar() -> None:
    c = Canvas(32, 48)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_rect(5, 44, 27, 46, sh)
    c.hline(6, 26, 47, sh)

    lac_out = P["kuro"][0]
    lac_dk = P["kuro"][1]
    lac_md = P["kuro"][2]
    lac_lt = P["kuro"][3]
    lac_hi = P["kuro"][4]

    gd_dk = P["yellow"][1]
    gd_md = P["yellow"][2]
    gd_lt = P["yellow"][3]
    gd_hi = P["yellow"][4]
    gd_sp = P["yellow"][5]

    # Main urushi-black lacquer cabinet body (x=6..25, y=3..44)
    c.fill_rect(6, 9, 25, 44, lac_dk)
    c.stroke_rect(6, 9, 25, 44, lac_out)

    # 6px-deep 3/4 glossy black lacquer top plane (y=3..9)
    _draw_wood_top_plane(c, 6, 3, 25, 9, lac_out, lac_dk, lac_md, lac_lt, lac_hi, lac_out)
    # Fine gilt trim accents at front top corners
    c.set(7, 8, gd_lt)
    c.set(24, 8, gd_lt)

    # Open bifolding outer shrine doors (tobira) swinging outward left (x=1..5) and right (x=26..30)
    # Left wing (x=1..5, y=9..29)
    c.fill_rect(1, 10, 5, 29, lac_out)
    c.hline(1, 5, 9, lac_lt)  # 2px top edge thickness of open door wing
    c.hline(1, 5, 10, lac_md)
    # Inner gold-leaf panels on open left door
    c.fill_rect(2, 12, 4, 20, gd_lt)
    c.hline(2, 4, 16, gd_dk)
    c.vline(3, 12, 20, gd_hi)
    c.fill_rect(2, 22, 4, 27, gd_md)
    c.set(3, 24, gd_hi)

    # Right wing (x=26..30, y=9..29)
    c.fill_rect(26, 10, 30, 29, lac_out)
    c.hline(26, 30, 9, lac_lt)
    c.hline(26, 30, 10, lac_md)
    c.fill_rect(27, 12, 29, 20, gd_lt)
    c.hline(27, 29, 16, gd_dk)
    c.vline(28, 12, 20, gd_hi)
    c.fill_rect(27, 22, 29, 27, gd_md)
    c.set(28, 24, gd_hi)

    # --- Radiant Gold-Leaf Inner Sanctuary (x=8..23, y=11..28) ---
    c.fill_rect(8, 11, 23, 28, gd_lt)
    # Ornate carved golden temple canopy (kuuden) at top of sanctuary (y=11..13)
    c.hline(8, 23, 11, gd_dk)
    c.hline(9, 22, 12, gd_hi)
    c.hline(8, 23, 13, P["orange"][2])
    for gx in range(9, 23, 3):
        c.set(gx, 13, gd_sp)

    # Side golden pillars inside sanctuary
    c.vline(8, 14, 26, gd_md)
    c.vline(9, 14, 26, gd_hi)
    c.vline(22, 14, 26, gd_md)
    c.vline(23, 14, 26, gd_dk)

    # Central Honzon niche / scroll alcove (x=13..18, y=14..22)
    c.fill_rect(13, 14, 18, 22, P["maple"][0])
    c.stroke_rect(13, 14, 18, 22, gd_dk)
    # Golden halo & miniature sacred scroll/statue motif (no human character sprite, stylized golden lotus & halo)
    c.fill_rect(14, 15, 17, 20, P["cream"][5])
    c.fill_rect(15, 16, 16, 19, gd_hi)
    c.set(15, 16, gd_sp)
    c.hline(14, 17, 20, gd_lt)  # lotus pedestal

    # Stepped inner altar tier (shumidan, y=22..25)
    c.hline(9, 22, 22, P["maple"][1])
    c.hline(9, 22, 23, gd_md)

    # --- Altar Offerings & Ritual Implements (y=20..30) ---
    # Pull-out zen-biki offering tray projecting slightly forward at y=27..30 (x=6..25)
    c.fill_rect(6, 27, 25, 29, lac_md)
    c.hline(6, 25, 27, lac_lt)
    c.hline(7, 24, 28, P["maple"][2])  # red-lacquer/brocade runner mat
    c.hline(6, 25, 30, lac_out)
    c.set(7, 29, gd_lt)
    c.set(24, 29, gd_lt)

    # 1. Left: White chrysanthemum bouquet in dark bronze vase (x=8..11, y=20..28)
    c.fill_rect(9, 25, 10, 28, lac_md)  # vase
    c.set(9, 26, gd_md)
    # Green leaves + white & pale-yellow flowers
    c.set(8, 23, P["foliage"][3])
    c.set(11, 23, P["foliage"][4])
    c.set(9, 24, P["foliage"][2])
    c.set(9, 21, P["white"][6])
    c.set(10, 22, P["white"][5])
    c.set(8, 22, P["white"][6])
    c.set(10, 20, P["cream"][6])
    c.set(11, 21, gd_sp)

    # 2. Center-left: Tiny white candle in brass stand (x=12, y=22..27)
    c.vline(12, 24, 26, P["white"][6])
    c.set(12, 27, gd_lt)
    c.set(12, 23, P["orange"][4])
    c.set(12, 22, gd_sp)

    # 3. Center: Celadon/bronze incense burner (koro) at x=14..17, y=25..28
    c.fill_rect(14, 26, 17, 28, P["midori"][3])
    c.hline(14, 17, 26, P["midori"][5])
    c.hline(15, 16, 25, P["concrete"][4])  # white ash
    c.set(15, 24, P["orange"][4])  # glowing incense tip
    c.set(16, 23, P["coolwhite"][4])  # delicate smoke wisp

    # 4. Center-right: Small fruit offering (bright orange mikan) on footed gold dish (x=18..20, y=24..28)
    c.hline(18, 20, 26, gd_lt)
    c.set(19, 27, gd_md)
    c.fill_rect(18, 24, 20, 25, P["orange"][4])
    c.set(19, 24, P["orange"][5])
    c.set(19, 23, P["foliage"][4])  # tiny green leaf stem

    # 5. Right: Gleaming brass orin bowl bell on crimson brocade cushion (x=21..24, y=25..28)
    c.hline(21, 24, 28, P["red"][3])  # red silk cushion
    c.hline(21, 24, 26, gd_hi)
    c.hline(21, 24, 27, gd_lt)
    c.set(22, 26, gd_sp)  # bright brass rim gleam

    # --- Lower Cabinet Section (x=6..25, y=31..44) ---
    # Two small storage drawers (y=31..35)
    c.stroke_rect(7, 31, 15, 35, lac_out)
    c.hline(8, 14, 32, lac_md)
    c.set(11, 33, gd_hi)

    c.stroke_rect(16, 31, 24, 35, lac_out)
    c.hline(17, 23, 32, lac_md)
    c.set(20, 33, gd_hi)

    # Lower double lacquer doors with golden floral corner fittings (y=36..42)
    c.stroke_rect(7, 36, 24, 42, lac_out)
    c.fill_rect(8, 37, 15, 41, lac_dk)
    c.fill_rect(16, 37, 23, 41, lac_dk)
    c.vline(15, 36, 42, lac_md)
    c.vline(16, 36, 42, lac_out)
    # Gold door pulls & corner kanagu
    c.set(14, 39, gd_hi)
    c.set(17, 39, gd_hi)
    for gx, gy in ((8, 37), (23, 37), (8, 41), (23, 41)):
        c.set(gx, gy, gd_lt)

    # Base plinth & carved corner feet (y=43..44)
    c.hline(6, 25, 43, lac_md)
    c.hline(9, 22, 44, TRANSPARENT)  # recessed apron cutout between feet
    c.hline(9, 22, 44, sh)

    c.save("jp-j07-butsudan-altar")


# ==============================================================================
# 4. jp-j07-kamidana-shelf (48x32, 3x2, Class A)
# Wall-mounted pale hinoki cypress household Shinto kamidana miniature shrine
# shelf with braided straw shimenawa rope, white zigzag shide paper, green
# sakaki twig vases and small mirror.
# ==============================================================================
def gen_kamidana_shelf() -> None:
    c = Canvas(48, 32)

    # Pale hinoki cypress wood palette
    hn_out = P["wood"][2]
    hn_dk = P["cedar"][3]
    hn_md = P["cedar"][5]
    hn_lt = P["cedar"][6]
    hn_hi = P["cream"][5]
    hn_top = P["cream"][6]

    # Soft wall cast shadow beneath wall-mounted shelf & brackets
    w_sh = P["stone"][1]
    c.fill_rect(5, 27, 43, 29, w_sh)
    c.fill_rect(8, 29, 11, 30, w_sh)
    c.fill_rect(37, 29, 40, 30, w_sh)

    # --- 1. Upper Wall Canopy / Kumoi Lintel Bar (x=3..44, y=1..6, Class A 5px top) ---
    _draw_wood_top_plane(c, 3, 1, 44, 6, hn_out, hn_dk, hn_lt, hn_hi, hn_top, hn_dk)
    # Side hanging curtain/frame posts (ude-hashira) linking upper canopy to lower shelf
    c.vline(4, 6, 20, hn_out)
    c.vline(5, 6, 20, hn_md)
    c.vline(42, 6, 20, hn_md)
    c.vline(43, 6, 20, hn_out)

    # --- 2. Lower Main Tana-Ita Hinoki Shelf Board (x=3..44, y=19..26, 6px deep 3/4 deck) ---
    _draw_wood_top_plane(c, 3, 19, 44, 26, hn_out, hn_dk, hn_lt, hn_hi, hn_top, hn_dk)
    # Shelf front thickness & wooden wall support brackets (y=26..29)
    c.hline(3, 44, 26, hn_out)
    # Left & right carved wooden brackets under shelf
    for bx in (7, 38):
        c.fill_rect(bx, 27, bx + 2, 29, hn_md)
        c.vline(bx, 27, 29, hn_out)
        c.vline(bx + 2, 27, 29, hn_out)
        c.hline(bx, bx + 2, 30, hn_out)

    # --- 3. Central Miniature 3-Bay Hinoki Shinto Shrine (Miya-gata, x=14..33, y=9..23) ---
    # Shrine base platform on shelf (x=15..32, y=21..23)
    c.fill_rect(15, 21, 32, 23, hn_md)
    c.stroke_rect(15, 21, 32, 23, hn_out)
    c.hline(16, 31, 21, hn_hi)

    # Shrine walls (x=16..31, y=14..21)
    c.fill_rect(16, 14, 31, 21, hn_lt)
    c.stroke_rect(16, 14, 31, 21, hn_out)
    # Side sanctuary doors (left x=17..19, right x=28..30)
    c.stroke_rect(17, 16, 19, 20, hn_dk)
    c.set(18, 18, P["yellow"][3])
    c.stroke_rect(28, 16, 30, 20, hn_dk)
    c.set(29, 18, P["yellow"][3])

    # Central sanctuary open doors & sacred round Shinkyo mirror (x=21..26, y=15..20)
    c.fill_rect(21, 15, 26, 20, P["wood"][1])
    # Gleaming sacred circular mirror (shinkyo) on tiny golden stand
    c.hline(23, 24, 15, P["white"][6])
    c.fill_rect(22, 16, 25, 17, P["coolwhite"][5])
    c.set(22, 16, P["white"][6])
    c.set(23, 16, P["white"][6])
    c.set(25, 17, P["glass"][5])
    c.hline(23, 24, 18, P["glass"][5])
    c.hline(22, 25, 19, P["yellow"][3])  # carved gold mirror stand
    c.hline(21, 26, 20, P["cedar"][4])   # mini sanctuary steps

    # Pitched Shinmei-zukuri hinoki roof (x=14..33, y=10..14)
    c.hline(15, 32, 10, hn_out)
    c.hline(15, 32, 11, hn_top)
    c.hline(14, 33, 12, hn_hi)
    c.hline(14, 33, 13, hn_lt)
    c.hline(14, 33, 14, hn_out)
    c.set(14, 11, hn_out)
    c.set(33, 11, hn_out)
    # Crossed Chigi gable finials & Katsuogi ridge billets
    c.set(16, 9, hn_hi)
    c.set(15, 8, hn_out)
    c.set(31, 9, hn_hi)
    c.set(32, 8, hn_out)
    for kx in (20, 23, 27):
        c.hline(kx, kx + 1, 9, hn_top)

    # --- 4. Flanking Offerings on the Shelf Deck ---
    # White porcelain sake jars (heishi) & water drop jar (mizutama)
    for hx in (13, 34):
        c.fill_rect(hx, 20, hx + 1, 23, P["white"][6])
        c.set(hx + 1, 22, P["coolwhite"][4])
        c.set(hx, 19, P["white"][5])
    # Tiny white dishes of sacred salt/rice at front center (y=22..23)
    c.hline(19, 20, 23, P["coolwhite"][4])
    c.set(19, 22, P["white"][6])
    c.hline(27, 28, 23, P["coolwhite"][4])
    c.set(28, 22, P["white"][6])

    # Left & Right white porcelain vases with lush green Sakaki evergreen branches
    for vx in (8, 38):
        # White square-necked sakaki-tate vase (y=19..23)
        c.fill_rect(vx, 19, vx + 2, 23, P["white"][6])
        c.vline(vx + 2, 19, 23, P["coolwhite"][3])
        c.hline(vx, vx + 2, 23, P["coolwhite"][2])
        # Glossy emerald sakaki leaves (y=12..18)
        leaves = [
            (vx + 1, 18, P["foliage"][2]),
            (vx, 17, P["foliage"][3]), (vx + 1, 17, P["foliage"][4]), (vx + 2, 17, P["foliage"][2]),
            (vx - 1, 16, P["foliage"][3]), (vx + 1, 16, P["foliage"][5]), (vx + 3, 16, P["foliage"][3]),
            (vx, 15, P["foliage"][4]), (vx + 1, 15, P["foliage"][2]), (vx + 2, 15, P["foliage"][4]),
            (vx - 1, 14, P["foliage"][2]), (vx + 1, 14, P["foliage"][5]), (vx + 2, 14, P["foliage"][3]),
            (vx, 13, P["foliage"][4]), (vx + 1, 13, P["foliage"][5]),
            (vx + 1, 12, P["foliage"][3]),
        ]
        for lx, ly, lcol in leaves:
            c.set(lx, ly, lcol)

    # --- 5. Braided Golden Straw Shimenawa Rope & 4 White Zigzag Shide ---
    st_dk = P["straw"][1]
    st_md = P["straw"][3]
    st_lt = P["straw"][4]
    st_hi = P["straw"][5]

    for x in range(6, 42):
        # Gentle tapered catenary curve thicker near middle/left
        sag = 0 if (x < 10 or x > 37) else (1 if (x < 16 or x > 31) else 1)
        ry = 6 + sag
        thick = 2 if 11 <= x <= 36 else 1
        # Diagonal braided twist texture
        c1 = st_hi if (x % 3 == 0) else (st_lt if (x % 3 == 1) else st_md)
        c2 = st_md if (x % 3 == 0) else st_dk
        c.set(x, ry, c1)
        if thick == 2:
            c.set(x, ry + 1, c2)

    # 4 crisp white zigzag lightning-fold paper shide streamers hanging from shimenawa
    for sx in (11, 19, 28, 36):
        c.set(sx, 8, P["white"][6])
        c.set(sx + 1, 8, P["coolwhite"][4])
        c.set(sx - 1, 9, P["white"][6])
        c.set(sx, 9, P["white"][5])
        c.set(sx, 10, P["white"][6])
        c.set(sx + 1, 10, P["coolwhite"][4])
        c.set(sx - 1, 11, P["white"][6])
        c.set(sx, 11, P["coolwhite"][3])

    c.save("jp-j07-kamidana-shelf")


# ==============================================================================
# 5. jp-j07-oshiire-fusuma (64x48, 4x3, Class A)
# Wide Japanese oshiire closet with painted mountain-mist fusuma sliding doors
# half-open, revealing neatly folded striped futon bedding and pillows stacked
# on the middle wooden shelf.
# ==============================================================================
def gen_oshiire_fusuma() -> None:
    c = Canvas(64, 48)
    sh = P["kuro"][1]

    # Contact shadow along base sill
    c.fill_rect(2, 44, 62, 46, sh)
    c.hline(3, 61, 47, sh)

    w_out = P["darkwood"][0]
    w_eave = P["darkwood"][1]
    fr_dk = P["wood"][2]
    fr_md = P["cedar"][3]
    fr_lt = P["cedar"][4]
    fr_hi = P["cedar"][5]

    # Outer architectural timber closet casing (x=2..61, y=2..44)
    c.fill_rect(2, 9, 61, 44, fr_dk)
    c.stroke_rect(2, 9, 61, 44, w_out)

    # 7px-deep 3/4 wooden top header plane (y=2..9: top y=2..7, bevel y=8, eave y=9)
    _draw_wood_top_plane(c, 2, 2, 61, 9, w_out, fr_dk, fr_md, fr_lt, fr_hi, w_eave)

    # Left & Right structural hashira pillars (x=2..4 and x=59..61)
    for px in (3, 60):
        c.vline(px, 9, 43, fr_lt)
    c.vline(4, 9, 43, fr_md)
    c.vline(59, 9, 43, fr_dk)
    c.vline(5, 10, 42, w_out)
    c.vline(58, 10, 42, w_out)

    # Upper kamoi track (y=10) & lower shikii grooved sliding sill track (y=41..44)
    c.hline(5, 58, 10, w_eave)
    c.hline(3, 60, 41, fr_hi)
    c.hline(5, 58, 42, fr_dk)  # sliding groove 1
    c.hline(3, 60, 43, fr_lt)  # sill ridge
    c.hline(2, 61, 44, w_out)

    # ==========================================================================
    # Left Bay (x=6..28, y=11..41): Open Oshiire Closet Interior
    # ==========================================================================
    # Recessed cedar-plank interior walls
    for y in range(11, 42):
        for x in range(6, 29):
            col = P["wood"][2] if (y % 4 != 0) else P["wood"][1]
            if x <= 8:  # left inner side wall shadow gradient
                col = P["darkwood"][2] if x == 6 else P["wood"][1]
            elif y <= 12:  # ceiling overhang shadow inside closet
                col = P["darkwood"][1]
            c.set(x, y, col)

    # Middle wooden shelf (nakadana, y=27..29)
    c.hline(6, 28, 27, fr_lt)
    c.hline(6, 28, 28, fr_hi)
    c.hline(6, 28, 29, w_out)
    c.hline(6, 28, 30, P["darkwood"][1])  # shadow beneath shelf

    # --- Neatly Folded Striped Futon Stack & Pillows on Middle Shelf (x=8..27, y=13..26) ---
    # 1. Bottom folded mattress (shikibuton, y=22..26): plush cream with crimson-stripe weave
    c.fill_rect(8, 22, 26, 26, P["cream"][5])
    c.hline(9, 25, 22, P["cream"][6])  # top highlight of bottom fold
    c.hline(8, 26, 24, P["aka"][4])    # traditional red stripe + fold crease
    c.hline(9, 25, 25, P["cream"][4])
    c.hline(8, 26, 26, P["cream"][2])  # contact crease on shelf
    # Rounded U-fold end on left (x=8..9) & right (x=25..26)
    c.vline(8, 23, 25, P["cream"][3])
    c.vline(26, 23, 25, P["cream"][3])
    c.set(8, 22, P["wood"][2])
    c.set(26, 22, P["wood"][2])

    # 2. Middle folded comforter (kakebuton, y=17..21): indigo & sky-blue striped quilt with white sheet fold
    c.fill_rect(8, 17, 26, 21, P["navy"][3])
    c.hline(9, 25, 17, P["blue"][4])   # lit top roll
    for sx in range(10, 25, 3):        # crisp vertical woven stripes along fold
        c.vline(sx, 17, 21, P["blue"][5])
        c.vline(sx + 1, 18, 20, P["navy"][2])
    c.hline(9, 25, 19, P["white"][6])  # crisp white inner collar sheet sandwiched in U-fold!
    c.hline(8, 26, 21, P["navy"][1])
    c.set(8, 17, P["wood"][2])
    c.set(26, 17, P["wood"][2])

    # 3. Top layer (y=13..16): Two neatly stacked plump pillows & folded sage blanket
    # Left pillow (sage green & white cover, x=9..16, y=14..16)
    c.fill_rect(9, 14, 16, 16, P["midori"][5])
    c.hline(10, 15, 14, P["midori"][6])
    c.fill_rect(11, 14, 14, 16, P["white"][6])
    c.hline(9, 16, 16, P["midori"][3])
    # Right pillow (warm coral/terracotta & cream cover, x=18..25, y=14..16)
    c.fill_rect(18, 14, 25, 16, P["aka"][5])
    c.hline(19, 24, 14, P["aka"][6])
    c.fill_rect(20, 14, 23, 16, P["cream"][6])
    c.hline(18, 25, 16, P["aka"][3])

    # --- Lower Compartment Beneath Nakadana (x=6..28, y=31..41) ---
    # Pale paulownia (kiri) 2-drawer kimono storage chest on left (x=8..18, y=33..41)
    c.fill_rect(8, 33, 18, 41, P["cream"][4])
    c.stroke_rect(8, 33, 18, 41, P["wood"][2])
    c.hline(9, 17, 33, P["cream"][5])
    c.hline(8, 18, 37, P["wood"][2])
    c.hline(12, 14, 35, P["kuro"][1])  # upper drawer iron pull
    c.hline(12, 14, 39, P["kuro"][1])  # lower drawer iron pull

    # Woven bamboo/straw storage basket on right (x=20..27, y=34..41)
    c.fill_rect(20, 34, 27, 41, P["straw"][3])
    c.stroke_rect(20, 34, 27, 41, P["wood"][2])
    c.hline(20, 27, 34, P["straw"][5])  # lid rim
    for by in range(36, 41):
        for bx in range(21, 27):
            c.set(bx, by, P["straw"][4] if (bx + by) % 2 == 0 else P["straw"][2])

    # 1px vertical cast shadow from the half-open fusuma door onto the interior at x=28
    for y in range(11, 42):
        c.set(28, y, P["darkwood"][0])

    # ==========================================================================
    # Right Bay (x=29..58, y=11..41): Half-Open Mountain-Mist Fusuma Doors
    # ==========================================================================
    # Front fusuma door (x=29..54) slid right, overlapping rear fusuma edge (x=55..58)
    lac_border = P["kuro"][0]
    lac_hi = P["kuro"][2]
    p_base = P["kinari"][5]
    p_warm = P["cream"][6]
    p_sh = P["kinari"][3]

    # Rear fusuma sliver peeking on far right (x=55..58)
    c.fill_rect(55, 11, 58, 41, P["kinari"][4])
    c.stroke_rect(55, 11, 58, 41, lac_border)

    # Front main fusuma panel (x=29..54, y=11..41)
    c.fill_rect(29, 11, 54, 41, p_base)
    c.stroke_rect(29, 11, 54, 41, lac_border)
    c.vline(30, 12, 40, lac_hi)  # glossy black lacquer frame inner highlight

    # Subtle paper sheen top-left
    for y in range(12, 22):
        for x in range(31, 48):
            if (x + y) % 3 != 0:
                c.set(x, y, p_warm)

    # --- Painted Sumi-e Mountain-Mist Landscape (산수화) on Fusuma Paper (x=31..53, y=15..40) ---
    # 1. Distant misty blue-grey mountain peak (upper-right to center, y=17..28)
    for x in range(35, 54):
        # Twin soft mountain peaks at x=41 and x=49
        h1 = max(0, 7 - abs(x - 41) * 0.9)
        h2 = max(0, 9 - abs(x - 49) * 1.0)
        peak_h = int(round(max(h1, h2)))
        if peak_h > 0:
            y_top = 27 - peak_h
            for y in range(y_top, 28):
                col = P["kawara"][5] if y <= y_top + 1 else (P["kawara"][6] if y <= y_top + 4 else P["kawara"][7])
                c.set(x, y, col)

    # Horizontal drifting white morning mist bands breaking mountain base (y=25..28)
    c.hline(34, 47, 26, P["white"][6])
    c.hline(38, 52, 27, p_base)
    c.hline(33, 44, 28, P["white"][6])

    # 2. Midground ink-wash mountain ridge on left-center (x=31..46, y=28..36)
    for x in range(31, 46):
        mh = int(round(max(0, 6 - abs(x - 36) * 0.75)))
        if mh > 0:
            yt = 35 - mh
            for y in range(yt, 36):
                col = P["ibushi"][3] if y <= yt + 1 else (P["ibushi"][4] if y <= yt + 3 else P["ibushi"][5])
                c.set(x, y, col)

    # Drifting lower mist band (y=35..36)
    c.hline(31, 49, 35, p_base)
    c.hline(35, 52, 36, P["white"][6])

    # 3. Foreground craggy sumi-ink cliff & dwarf pine silhouettes at bottom-right (x=42..53, y=31..40)
    for x in range(43, 54):
        ch = int(round(max(1, 7 - abs(x - 50) * 0.85)))
        yt = 40 - ch
        for y in range(yt, 41):
            col = P["ibushi"][2] if y <= yt + 1 else P["ibushi"][3]
            c.set(x, y, col)
    # Sumi pine needles & twisted branch jutting left from cliff (x=41..47, y=30..34)
    c.line(47, 34, 43, 31, P["kuro"][2])
    for px, py in ((42, 31), (43, 30), (44, 30), (41, 31), (45, 31), (46, 30), (47, 30)):
        c.set(px, py, P["midori"][2])
    # Tiny ink bird silhouettes high in misty sky
    c.set(36, 16, P["ibushi"][3])
    c.set(37, 17, P["ibushi"][4])
    c.set(39, 15, P["ibushi"][4])

    # Subtle bottom paper shadow above track
    for x in range(31, 43):
        c.set(x, 40, p_sh)

    # Recessed oval black-lacquer & gold hikite finger pull on front fusuma (x=32..33, y=25..27)
    c.fill_rect(32, 25, 33, 27, lac_border)
    c.set(32, 26, P["yellow"][3])

    c.save("jp-j07-oshiire-fusuma")


# ==============================================================================
# 6. jp-j07-crt-tv-tatami (32x32, 2x2, Class B)
# Retro 1980s Japanese wood-grain CRT television on low wooden stand with
# V-shaped rabbit-ear indoor antenna, rotary channel knobs and doily cloth on top.
# ==============================================================================
def gen_crt_tv_tatami() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_ellipse(15.5, 28.5, 11.5, 2.3, sh)
    c.hline(5, 26, 29, sh)

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][4]

    # --- 1. Low Showa Wooden TV Stand (x=4..27, y=22..29) ---
    # 3/4 Stand top ledge peeking 1px wider around TV base
    c.hline(4, 27, 22, w_out)
    c.hline(5, 26, 23, w_hi)
    c.set(4, 23, w_out)
    c.set(27, 23, w_out)
    # Stand front frame & open VCR/magazine cubby (y=24..28)
    c.fill_rect(4, 24, 27, 28, w_md)
    c.stroke_rect(4, 24, 27, 28, w_out)
    c.fill_rect(6, 25, 25, 27, P["darkwood"][1])  # dark open shelf interior
    # Silver VCR deck on left (x=7..16) + colorful TV magazine stack on right (x=18..24)
    c.fill_rect(7, 25, 16, 27, P["steel"][3])
    c.hline(7, 16, 25, P["steel"][5])
    c.hline(9, 13, 26, P["kuro"][1])   # cassette slot
    c.set(15, 26, P["green"][4])       # VCR clock LED
    c.hline(18, 24, 26, P["red"][3])   # magazine spine
    c.hline(19, 24, 27, P["cream"][5])
    # Short wooden stand feet
    c.fill_rect(5, 28, 7, 29, w_out)
    c.set(6, 28, w_dk)
    c.fill_rect(24, 28, 26, 29, w_out)
    c.set(25, 28, w_dk)

    # --- 2. 1980s Wood-Grain CRT Television Cabinet (x=5..26, y=7..22) ---
    # 5px-deep 3/4 wooden cabinet top plane (y=7..11) + front edge y=11
    _draw_wood_top_plane(c, 5, 7, 26, 12, w_out, w_dk, w_lt, w_hi, P["cedar"][5], w_dk)

    # White lace doily cloth draped neatly over top center (x=8..23, y=7..12)
    c.fill_rect(9, 8, 22, 11, P["white"][5])
    c.hline(10, 21, 8, P["white"][6])
    # Openwork lace eyelet pattern on top
    for lx in range(10, 22, 2):
        c.set(lx, 9, P["coolwhite"][3])
        c.set(lx + 1, 10, P["white"][6])
    # Scalloped pixel lace front fringe drooping 1px over top front bevel (y=11..12)
    for lx in range(9, 23):
        if lx % 2 == 1:
            c.set(lx, 11, P["white"][6])
            c.set(lx, 12, P["coolwhite"][4])
        else:
            c.set(lx, 11, P["coolwhite"][4])

    # V-Shaped Rabbit-Ear Indoor Antenna mounted on top center (base x=14..17, y=7..8)
    # Telescoping silver dipole rods rising cleanly to (9, 1) and (22, 1)
    c.line(14, 7, 9, 1, P["steel"][5])
    c.line(17, 7, 22, 1, P["steel"][5])
    c.set(9, 1, P["white"][6])
    c.set(22, 1, P["white"][6])
    c.set(12, 4, P["white"][6])
    c.set(19, 4, P["white"][6])
    # Dark bakelite antenna base pod
    c.fill_rect(14, 7, 17, 8, P["kuro"][1])
    c.hline(15, 16, 7, P["kuro"][3])

    # CRT Front Face (x=5..26, y=12..22)
    c.fill_rect(5, 12, 26, 22, w_md)
    c.stroke_rect(5, 12, 26, 22, w_out)
    # Re-stamp doily front scallops on y=12 so frame stroke doesn't overwrite them
    for lx in range(10, 22, 2):
        c.set(lx, 12, P["white"][6])
        c.set(lx + 1, 12, P["coolwhite"][3])

    # Wood side cheeks (x=6, x=25) & dark charcoal inner bezel (x=7..24, y=13..21)
    c.vline(6, 13, 21, w_lt)
    c.vline(25, 13, 21, w_dk)
    c.fill_rect(7, 13, 24, 21, P["kuro"][1])

    # Rounded Glass CRT Screen (x=8..19, y=13..21)
    for y in range(13, 22):
        for x in range(8, 20):
            if (x in (8, 19)) and (y in (13, 21)):
                continue  # curved CRT corners
            if x == 8 or y == 13:
                col = P["glass"][1]
            elif x == 19 or y == 21:
                col = P["kuro"][2]
            else:
                # Subtle curved phosphor screen gradient
                col = P["glass"][3] if (x + y < 27) else P["glass"][2]
            c.set(x, y, col)
    # Crisp diagonal glass reflection highlight in top-left of CRT tube
    c.set(10, 15, P["glass"][6])
    c.set(11, 15, P["white"][6])
    c.set(10, 16, P["white"][6])
    c.set(12, 14, P["glass"][5])
    c.set(9, 17, P["glass"][5])

    # Right Control Strip (x=21..24, y=13..21): Rotary Channel Dials & Speaker Grille
    c.fill_rect(21, 13, 24, 21, P["kuro"][2])
    # VHF rotary dial (x=22..23, y=14..15)
    c.fill_rect(22, 14, 23, 15, P["steel"][5])
    c.set(22, 14, P["white"][6])
    c.set(23, 15, P["kuro"][0])
    # UHF rotary dial (x=22..23, y=17..18)
    c.fill_rect(22, 17, 23, 18, P["steel"][5])
    c.set(22, 17, P["white"][6])
    c.set(23, 18, P["kuro"][0])
    # Glowing red power indicator + speaker grille dots
    c.set(21, 20, P["red"][4])
    c.hline(22, 24, 20, P["kuro"][0])

    c.save("jp-j07-crt-tv-tatami")


# ==============================================================================
# 7. jp-j07-black-rotary-phone (32x32, 2x2, Class B)
# Small wooden telephone stand draped with white lace runner holding classic
# glossy black Showa rotary dial telephone (kuro-denwa) and memo pad.
# ==============================================================================
def gen_black_rotary_phone() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under stand legs
    c.fill_ellipse(15.5, 28.0, 10.5, 2.4, sh)

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][4]
    w_top = P["cedar"][5]

    # --- 1. Showa Wooden Telephone Table Stand (x=5..26, y=10..29) ---
    # Rear legs (depth-offset higher & darker: x=8..9 and x=22..23, y=23..26)
    c.fill_rect(8, 23, 9, 26, P["darkwood"][2])
    c.fill_rect(22, 23, 23, 26, P["darkwood"][2])
    # Lower stretcher shelf between legs (x=7..24, y=25..26) holding yellow phonebook!
    c.hline(7, 24, 25, w_dk)
    c.hline(7, 24, 26, w_out)
    # Thick yellow Townpage directory resting on lower shelf (x=10..19, y=23..25)
    c.fill_rect(10, 23, 19, 25, P["yellow"][3])
    c.hline(10, 19, 23, P["yellow"][4])
    c.hline(11, 18, 24, P["white"][5])  # page edge

    # Front legs (x=6..7 and x=24..25, y=23..29)
    for lx in (6, 24):
        c.vline(lx, 23, 29, w_out)
        c.vline(lx + 1, 23, 28, w_lt)
        c.set(lx + 1, 29, w_out)

    # Stand upper drawer/apron box (x=5..26, y=18..23)
    c.fill_rect(5, 18, 26, 23, w_md)
    c.stroke_rect(5, 18, 26, 23, w_out)
    c.stroke_rect(7, 19, 24, 22, w_dk)
    c.hline(15, 16, 20, P["yellow"][4])  # small brass drawer knob

    # 3/4 Wooden Tabletop (x=5..26, y=10..18: 8px deep top surface!)
    _draw_wood_top_plane(c, 5, 10, 26, 18, w_out, w_dk, w_lt, w_hi, w_top, w_dk)

    # --- 2. White Lace Runner Cloth Draped Front-to-Back (x=7..24, y=10..20) ---
    for y in range(11, 18):
        for x in range(7, 25):
            # Subtle woven lace eyelet grid
            col = P["white"][6] if (x + y) % 2 == 0 else P["white"][5]
            if x in (7, 24):
                col = P["coolwhite"][4]
            c.set(x, y, col)
    # Front lace overhang skirt drooping over front tabletop edge (y=18..20)
    for x in range(7, 25):
        c.set(x, 18, P["white"][6])
        if x % 2 == 1:
            c.set(x, 19, P["coolwhite"][4])
            c.set(x, 20, P["white"][5])
        else:
            c.set(x, 19, P["white"][5])

    # --- 3. Classic Glossy Black Showa Rotary Phone (Kuro-Denwa, x=7..18, y=5..16) ---
    bk_0 = P["kuro"][0]
    bk_1 = P["kuro"][1]
    bk_2 = P["kuro"][2]
    bk_3 = P["kuro"][3]
    bk_hi = P["kuro"][5]

    # Contact shadow of phone on white lace
    c.hline(8, 18, 16, P["coolwhite"][2])

    # Coiled black handset cord curling on left side of stand (x=5..7, y=10..15)
    for cy in range(10, 16):
        cx_off = 5 if (cy % 2 == 0) else 6
        c.set(cx_off, cy, bk_0)
        c.set(cx_off + 1, cy, bk_2)

    # Sculpted trapezoidal/pyramidal glossy black bakelite body (x=8..17, y=9..15)
    c.fill_rect(9, 9, 16, 15, bk_1)
    c.fill_rect(8, 11, 17, 15, bk_1)
    c.hline(9, 16, 15, bk_0)
    c.vline(8, 11, 15, bk_0)
    c.vline(17, 11, 15, bk_0)
    # Glossy bakelite shoulder highlights
    c.set(9, 10, bk_hi)
    c.set(10, 9, bk_3)
    c.set(16, 10, bk_2)

    # Iconic Circular White Rotary Finger-Wheel Dial on sloped front (x=11..14, y=11..14)
    c.fill_rect(11, 11, 14, 14, P["white"][6])
    c.set(11, 11, P["steel"][4])
    c.set(14, 11, P["steel"][4])
    c.set(11, 14, P["steel"][4])
    c.set(14, 14, P["steel"][5])  # silver finger-stop
    # Center number plate & dark finger-hole ring cue
    c.set(12, 12, bk_2)
    c.set(13, 13, bk_2)
    c.set(12, 13, P["white"][5])
    c.set(13, 12, P["white"][5])

    # Cradle prongs (y=8, x=10 and x=15)
    c.set(10, 8, P["steel"][4])
    c.set(15, 8, P["steel"][4])

    # Heavy Sculpted Black Handset (juwaki) resting horizontally across top (x=6..19, y=5..8)
    # Left earpiece cup (x=6..8, y=6..8) & right mouthpiece cup (x=17..19, y=6..8)
    c.fill_rect(6, 6, 8, 8, bk_0)
    c.set(7, 6, bk_3)
    c.fill_rect(17, 6, 19, 8, bk_0)
    c.set(18, 6, bk_2)
    # Curved horizontal grip bar (x=8..17, y=5..7)
    c.fill_rect(8, 5, 17, 6, bk_1)
    c.hline(9, 16, 5, bk_hi)  # crisp glossy highlight ridge along top of handset!
    c.hline(9, 16, 7, bk_0)

    # --- 4. Memo Pad & Pen Beside Telephone (x=19..24, y=11..16) ---
    c.fill_rect(19, 12, 23, 16, P["white"][6])
    c.hline(19, 23, 12, P["red"][3])        # red glue binding strip at top of pad
    c.hline(19, 23, 16, P["coolwhite"][3])  # pad paper stack thickness
    c.hline(20, 22, 14, P["ibushi"][4])     # tiny handwritten note line
    c.hline(20, 21, 15, P["ibushi"][5])
    # Small ballpoint pen resting diagonally/vertically at x=24, y=12..15
    c.vline(24, 12, 14, P["navy"][3])
    c.set(24, 15, P["yellow"][4])

    c.save("jp-j07-black-rotary-phone")


# ==============================================================================
# 8. jp-j07-wall-pendulum-clk (32x48, 2x3, Class A)
# Antique dark mahogany Japanese wall pendulum clock with round cream Roman
# dial and glass lower window revealing a gleaming brass pendulum.
# ==============================================================================
def gen_wall_pendulum_clk() -> None:
    c = Canvas(32, 48)

    # Soft wall cast shadow below/right of hanging clock
    w_sh = P["kuro"][1]
    c.fill_rect(9, 43, 24, 45, w_sh)
    c.fill_rect(13, 45, 19, 46, w_sh)

    # Rich antique reddish-brown mahogany palette
    mh_out = P["darkwood"][0]
    mh_dk = P["brick"][1]
    mh_md = P["brick"][2]
    mh_lt = P["cha"][3]
    mh_hi = P["cha"][4]
    mh_top = P["cha"][5]

    gd_dk = P["yellow"][2]
    gd_lt = P["yellow"][3]
    gd_hi = P["yellow"][4]
    gd_sp = P["yellow"][5]

    # --- 1. Carved Top Crown / Hood with 6px-deep Class A 3/4 Top Plane (x=7..24, y=3..9) ---
    _draw_wood_top_plane(c, 7, 3, 24, 9, mh_out, mh_dk, mh_lt, mh_hi, mh_top, mh_out)
    # Turned decorative mahogany finials on front-left & front-right crown corners
    for fx in (8, 23):
        c.set(fx, 2, mh_hi)
        c.set(fx, 1, mh_out)
    # Central arched crest ornament at front of crown (x=13..18, y=7..8)
    c.hline(13, 18, 7, mh_top)
    c.hline(14, 17, 6, gd_lt)

    # --- 2. Upper Octagonal Mahogany Dial Case (x=6..25, y=9..24) ---
    for y in range(9, 25):
        # Chamfered octagonal corners at top (y=9..11) and bottom (y=22..24)
        inset = 0
        if y in (9, 24):
            inset = 2
        elif y in (10, 23):
            inset = 1
        x1, x2 = 6 + inset, 25 - inset
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y in (9, 24):
                c.set(x, y, mh_out)
            elif x == x1 + 1 or y == 10:
                c.set(x, y, mh_hi)
            elif x == x2 - 1 or y == 23:
                c.set(x, y, mh_dk)
            else:
                c.set(x, y, mh_md)

    # Brass inner dial bezel ring + Round Cream Roman Dial (cx=15.5, cy=16.5, r=6.2)
    c.fill_ellipse(15.5, 16.5, 6.6, 6.6, mh_out)
    c.fill_ellipse(15.5, 16.5, 5.8, 5.8, gd_lt)
    c.fill_ellipse(15.5, 16.5, 5.1, 5.1, P["cream"][6])
    # Subtle top-inner bezel shadow on cream dial
    for dx in range(-2, 4):
        c.set(15 + dx, 12, P["cream"][4])

    # Crisp 4 cardinal Roman hour ticks (12, 3, 6, 9) + subtle warm-taupe secondary hour dots
    cardinal_ticks = [(15, 12), (16, 12), (20, 16), (15, 21), (16, 21), (11, 16)]
    for tx, ty in cardinal_ticks:
        c.set(tx, ty, mh_out)
    minor_ticks = [(18, 13), (19, 19), (12, 19), (13, 13)]
    for tx, ty in minor_ticks:
        c.set(tx, ty, P["cream"][2])

    # Subtle key-winding holes + crisp black clock hands at 10:10 + brass center pin
    c.set(14, 19, P["cream"][1])
    c.set(17, 19, P["cream"][1])
    c.line(15, 16, 13, 14, P["kuro"][0])  # hour hand (10)
    c.line(16, 16, 19, 14, P["kuro"][0])  # minute hand (2)
    c.set(15, 16, gd_hi)
    c.set(16, 17, mh_out)

    # --- 3. Stepped Mid-Waist Molding (x=7..24, y=24..26) ---
    c.hline(7, 24, 24, mh_out)
    c.hline(8, 23, 25, mh_top)
    c.set(7, 25, mh_out)
    c.set(24, 25, mh_out)
    c.hline(7, 24, 26, mh_out)

    # --- 4. Lower Pendulum Box & Glass Window (x=8..23, y=26..40) ---
    c.fill_rect(8, 26, 23, 40, mh_md)
    c.stroke_rect(8, 26, 23, 40, mh_out)
    # Carved fluted mahogany side pilasters (x=9..10 and x=21..22)
    c.vline(9, 27, 39, mh_hi)
    c.vline(10, 27, 39, mh_dk)
    c.vline(21, 27, 39, mh_lt)
    c.vline(22, 27, 39, mh_dk)

    # Recessed glass pendulum window (x=11..20, y=27..38)
    c.stroke_rect(11, 27, 20, 38, mh_out)
    c.fill_rect(12, 28, 19, 37, P["darkwood"][1])  # deep interior shadow

    # Gleaming Brass Pendulum Rod & Round Bob inside window!
    c.vline(15, 28, 32, gd_lt)
    c.vline(16, 28, 32, gd_dk)
    # Circular polished brass pendulum bob (cx=15.5, cy=34.5, r=2.3)
    c.fill_ellipse(15.5, 34.5, 2.4, 2.4, gd_lt)
    c.fill_ellipse(15.2, 34.2, 1.5, 1.5, gd_hi)
    c.set(14, 33, gd_sp)
    c.set(15, 34, P["cream"][6])

    # Gold glass-stencil corner flourishes & diagonal glass reflection
    for gx, gy in ((12, 28), (19, 28), (12, 37), (19, 37)):
        c.set(gx, gy, gd_lt)
    c.line(12, 31, 14, 29, P["glass"][5])
    c.set(18, 36, P["glass"][4])

    # --- 5. Carved Bottom Apron & Turned Drop Finial (y=40..44) ---
    c.hline(7, 24, 40, mh_top)
    c.set(7, 40, mh_out)
    c.set(24, 40, mh_out)
    c.hline(7, 24, 41, mh_out)
    # Scalloped bottom skirt & central finial
    c.fill_rect(10, 42, 21, 42, mh_dk)
    c.set(10, 42, mh_out)
    c.set(21, 42, mh_out)
    c.fill_rect(14, 43, 17, 43, mh_lt)
    c.hline(15, 16, 44, mh_out)

    c.save("jp-j07-wall-pendulum-clk")


# ==============================================================================
# 9. jp-j07-retro-green-fan (32x32, 2x2, Class B)
# Classic retro Showa electric standing table fan with mint-green base,
# push-button speed switches, wire safety cage and translucent sky-blue blades.
# ==============================================================================
def gen_retro_green_fan() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Contact shadow under fan base
    c.fill_ellipse(15.5, 28.5, 8.8, 2.4, sh)

    # Showa retro mint-green ramp (teal + midori darks)
    mt_out = P["teal"][0]
    mt_dk = P["teal"][2]
    mt_md = P["teal"][3]
    mt_lt = P["teal"][4]
    mt_hi = P["teal"][5]

    # --- 1. 3/4 Mint-Green Table Base (x=8..23, y=22..29) ---
    # 5px-deep rounded 3/4 top deck (y=22..26) + front bevel y=27 + vertical skirt y=28..29
    for y in range(22, 30):
        inset = 2 if y == 22 else (1 if y in (23, 29) else 0)
        x1, x2 = 8 + inset, 23 - inset
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y in (22, 29):
                c.set(x, y, mt_out)
            elif y <= 26:
                c.set(x, y, mt_hi if (x + y < 38) else mt_lt)
            elif y == 27:
                c.set(x, y, mt_hi)  # crisp 1px front bevel highlight
            else:
                c.set(x, y, mt_md if x < 18 else mt_dk)

    # Cream recessed switch plate on front slope of 3/4 base deck (x=10..21, y=24..26)
    c.fill_rect(10, 24, 21, 26, P["cream"][5])
    c.hline(10, 21, 24, mt_dk)
    # Push-button speed switches (stop red, 1 cream, 2 sky-blue, 3 mint-white) + chrome timer dial
    c.set(11, 25, P["red"][4])      # 0 Stop
    c.set(13, 25, P["cream"][6])    # 1 Low
    c.set(15, 25, P["blue"][4])     # 2 Med
    c.set(17, 25, P["white"][6])    # 3 High
    # Chrome rotary timer knob on right of base
    c.fill_rect(19, 25, 20, 26, P["steel"][5])
    c.set(19, 25, P["white"][6])

    # --- 2. Sculpted Mint-Green Neck Column (x=14..17, y=18..23) ---
    c.fill_rect(14, 18, 17, 23, mt_md)
    c.vline(14, 18, 22, mt_out)
    c.vline(15, 18, 23, mt_hi)
    c.vline(17, 18, 22, mt_out)
    c.set(13, 20, P["steel"][5])  # chrome tilt thumbscrew

    # --- 3. Circular Wire Safety Cage & Translucent Sky-Blue Blades (cx=15.5, cy=11.0, r=8.8) ---
    cx, cy = 15.5, 11.0

    # Subtle dark rear cage lattice backdrop + rear mint motor housing pod (3/4 depth cue)
    c.fill_ellipse(cx, cy, 8.0, 8.0, P["steel"][1])
    c.fill_ellipse(15.5, 9.8, 3.8, 3.4, mt_dk)
    c.hline(14, 17, 6, mt_lt)

    # Rear wire cage concentric ring
    c.stroke_ellipse(cx, cy, 5.8, 5.8, P["steel"][2])

    # 3 Vivid Translucent Sky-Blue Clover/Petal Fan Blades (120 deg apart: -135, -15, +105 deg)
    blade_angles = [-2.32, -0.22, 1.88]
    for y in range(3, 20):
        for x in range(7, 25):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if 1.8 <= r <= 7.2:
                ang = math.atan2(dy, dx)
                for bang in blade_angles:
                    da = (ang - bang + math.pi) % (2 * math.pi) - math.pi
                    half_w = 0.52 + 0.025 * r
                    if abs(da) <= half_w:
                        # Rich translucent sky-blue acrylic blade tones
                        if da < -0.22:
                            bcol = P["glass"][6]  # bright leading-edge glint
                        elif da > 0.24:
                            bcol = P["blue"][3]   # deeper sky-blue trailing edge
                        elif r < 4.3:
                            bcol = P["blue"][5]
                        else:
                            bcol = P["glass"][5]
                        c.set(x, y, bcol)
                        break

    # Delicate Front Wire Safety Cage: 8 fine radial wire spokes (dotted over blades so sky-blue stays vivid!)
    spoke_dirs = [
        (0, -1), (0, 1), (-1, 0), (1, 0),
        (-0.707, -0.707), (0.707, -0.707), (-0.707, 0.707), (0.707, 0.707),
    ]
    for ux, uy in spoke_dirs:
        for step in range(2, 8):
            px = int(round(cx + ux * step))
            py = int(round(cy + uy * step))
            cur = c.get(px, py)
            # Over sky-blue blades, place light silver glint every other step to preserve blade read
            if cur in (P["glass"][5], P["glass"][6], P["blue"][5], P["blue"][3]):
                if step % 2 == 1:
                    c.set(px, py, P["coolwhite"][4])
            else:
                c.set(px, py, P["steel"][4])

    # Outer 2px guard hoop (mint-green rear shroud band + bright silver front cage rim)
    c.stroke_ellipse(cx, cy - 0.4, 8.7, 8.4, mt_out)
    c.stroke_ellipse(cx, cy, 8.3, 8.3, mt_md)
    c.stroke_ellipse(cx, cy, 7.8, 7.8, P["steel"][5])
    # Top-left bright chrome gleam on cage rim
    for gx, gy in ((11, 4), (12, 3), (13, 3), (14, 3), (9, 6), (10, 5)):
        c.set(gx, gy, P["white"][6])

    # Central Chrome & Mint Nose Badge (cx=15.5, cy=11.0)
    c.fill_rect(14, 10, 17, 12, P["steel"][5])
    c.hline(15, 16, 9, P["white"][6])
    c.set(14, 10, P["white"][6])
    c.set(17, 12, P["steel"][2])
    c.fill_rect(15, 10, 16, 11, mt_lt)
    c.set(15, 11, P["red"][4])  # classic retro red center emblem dot

    c.save("jp-j07-retro-green-fan")


# ==============================================================================
# 10. jp-j07-futon-bed-single (32x48, 2x3, Class B)
# Single traditional Japanese floor futon spread neatly with pale cream mattress
# pad, indigo floral-patterned kakebuton quilt folded back slightly at top,
# and buckwheat pillow.
# ==============================================================================
def gen_futon_bed_single() -> None:
    c = Canvas(32, 48)
    sh = P["kuro"][1]

    # Floor contact shadow around spread futon
    c.fill_rect(5, 44, 27, 46, sh)
    c.vline(27, 16, 45, sh)
    c.hline(6, 26, 46, sh)

    cr_out = P["cream"][0]
    cr_dk = P["cream"][2]
    cr_md = P["cream"][4]
    cr_lt = P["cream"][5]
    cr_hi = P["cream"][6]

    # --- 1. Bottom Pale-Cream Shikibuton Mattress Pad (x=5..26, y=3..44) ---
    for y in range(3, 45):
        for x in range(5, 27):
            if (x in (5, 26)) and (y in (3, 44)):
                continue
            if x == 5 or x == 26 or y == 3 or y == 44:
                c.set(x, y, cr_out)
            elif y == 4:
                c.set(x, y, cr_hi)
            elif y >= 42:
                # 2px front mattress pad thickness visible beneath quilt foot
                c.set(x, y, cr_md if y == 42 else cr_dk)
            else:
                col = cr_hi if (x + y < 26) else cr_lt
                c.set(x, y, col)

    # Subtle cotton tufting dimples on exposed head of cream mattress
    for tx, ty in ((8, 7), (23, 7), (8, 12), (23, 12)):
        c.set(tx, ty, cr_md)

    # --- 2. Buckwheat Pillow (Sobagara Makura, x=10..21, y=5..12) ---
    # Soft cast shadow of pillow onto cream mattress
    c.hline(10, 22, 12, cr_dk)
    c.hline(11, 21, 13, cr_md)

    # Plump rectangular pillow with 3/4 top (y=5..9) + 2px front bolster roll (y=10..11)
    mk_out = P["darkwood"][1]
    mk_dk = P["cha"][2]
    mk_md = P["cha"][3]
    mk_lt = P["cha"][4]
    for y in range(5, 12):
        for x in range(10, 22):
            if (x in (10, 21)) and (y in (5, 11)):
                continue
            if x == 10 or x == 21 or y == 5 or y == 11:
                c.set(x, y, mk_out)
            elif 13 <= x <= 18:
                # Crisp white removable cotton center pillow cover band
                if y <= 8:
                    c.set(x, y, P["white"][6])
                elif y == 9:
                    c.set(x, y, P["white"][5])
                else:
                    c.set(x, y, P["coolwhite"][3])
            else:
                # Textured brown-woven buckwheat bolster ends
                c.set(x, y, mk_lt if y <= 8 else (mk_md if y == 9 else mk_dk))

    # --- 3. Indigo Floral-Patterned Kakebuton Quilt (x=4..27, y=15..43) ---
    nv_out = P["navy"][0]
    nv_dk = P["navy"][1]
    nv_md = P["navy"][2]
    nv_lt = P["navy"][3]
    nv_hi = P["navy"][4]
    bl_accent = P["blue"][3]

    # Main quilt silhouette (1px wider & puffier than mattress pad: x=4..27, y=15..43)
    for y in range(15, 44):
        for x in range(4, 28):
            if (x in (4, 27)) and (y in (15, 43)):
                continue
            if x == 4 or x == 27 or y == 43:
                c.set(x, y, nv_out)
                continue

            # Folded-back white collar cover (eri-kaba) at top of quilt (y=15..19),
            # flaring slightly deeper on the right side (diagonal turn-down fold at x=19..26, y=15..21)!
            fold_bot = 19 + (1 if x >= 19 else 0) + (1 if x >= 23 else 0)
            if y == 15:
                c.set(x, y, P["coolwhite"][2])
            elif y < fold_bot:
                # Crisp white folded-back collar sheet top surface
                wcol = P["white"][6] if (y <= 17 and x < 23) else P["white"][5]
                if x == 26:
                    wcol = P["coolwhite"][4]
                c.set(x, y, wcol)
            elif y == fold_bot:
                # Rolled fold thickness edge of white collar sheet
                c.set(x, y, P["coolwhite"][3])
            elif y == fold_bot + 1:
                # Soft crease shadow cast by folded-back collar onto indigo quilt
                c.set(x, y, nv_dk)
            elif y <= 39:
                # Puffy 3/4 top surface of indigo comforter
                # Outer indigo satin border frame (x=5..6, x=25..26, y=38..39) vs central patterned panel
                is_border = (x <= 6 or x >= 25 or y >= 38)
                if is_border:
                    col = nv_lt if (x <= 18 and y <= 36) else nv_md
                    if y == 39:
                        col = nv_hi if x < 20 else nv_lt  # 1px front puff ridge highlight!
                else:
                    # Inner brocade field with gentle diagonal loft shading
                    loft = math.sin((x - 7) * 0.32 + (y - 22) * 0.22)
                    col = bl_accent if loft > 0.45 else (nv_lt if loft > -0.35 else nv_md)
                c.set(x, y, col)
            else:
                # Plump 3px front vertical rolled quilt foot thickness (y=40..42)
                if y == 40:
                    c.set(x, y, nv_lt if x < 18 else nv_md)
                elif y == 41:
                    c.set(x, y, nv_md if x < 20 else nv_dk)
                else:
                    c.set(x, y, nv_dk)

    # Inner decorative gold/light-blue quilted stitching frame around central brocade panel (x=7..24, y=22..37)
    for x in range(7, 25):
        if x % 2 == 0:
            c.set(x, 37, P["blue"][4])
    for y in range(22, 38):
        if y % 2 == 0:
            c.set(7, y, P["blue"][4])
            c.set(24, y, P["blue"][3])

    # Traditional scattered Japanese Komon / Sakura floral motifs on the indigo brocade panel (x=8..23, y=22..36)
    def draw_quilt_flower(fx: int, fy: int, white_petals: bool = True) -> None:
        petal = P["white"][6] if white_petals else P["pink"][5]
        petal_sh = P["coolwhite"][4] if white_petals else P["pink"][3]
        c.set(fx, fy, P["yellow"][4])      # golden stamen center
        c.set(fx, fy - 1, petal)
        c.set(fx - 1, fy, petal)
        c.set(fx + 1, fy, petal_sh)
        c.set(fx, fy + 1, petal_sh)

    flowers = [
        (10, 24, True), (16, 23, False), (21, 25, True),
        (13, 28, False), (19, 29, True), (9, 31, False),
        (15, 33, True), (21, 34, False), (11, 35, True),
    ]
    for fx, fy, wp in flowers:
        draw_quilt_flower(fx, fy, white_petals=wp)

    # Tiny sage/sky-blue leaf accents between blossoms
    accents = [
        (12, 25, P["midori"][5]), (18, 25, P["blue"][5]),
        (10, 28, P["blue"][5]), (16, 30, P["midori"][5]),
        (22, 31, P["blue"][5]), (13, 34, P["midori"][5]),
        (18, 35, P["blue"][5]),
    ]
    for ax, ay, acol in accents:
        c.set(ax, ay, acol)

    c.save("jp-j07-futon-bed-single")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-tansu-chest-lg", 3, 3, "A"),
    ("jp-j07-mizuya-cupboard", 3, 3, "A"),
    ("jp-j07-butsudan-altar", 2, 3, "A"),
    ("jp-j07-kamidana-shelf", 3, 2, "A"),
    ("jp-j07-oshiire-fusuma", 4, 3, "A"),
    ("jp-j07-crt-tv-tatami", 2, 2, "B"),
    ("jp-j07-black-rotary-phone", 2, 2, "B"),
    ("jp-j07-wall-pendulum-clk", 2, 3, "A"),
    ("jp-j07-retro-green-fan", 2, 2, "B"),
    ("jp-j07-futon-bed-single", 2, 3, "B"),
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
        "J07 Tatami, Kominka & Garden - Batch j07_b02 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
    gen_tansu_chest_lg()
    gen_mizuya_cupboard()
    gen_butsudan_altar()
    gen_kamidana_shelf()
    gen_oshiire_fusuma()
    gen_crt_tv_tatami()
    gen_black_rotary_phone()
    gen_wall_pendulum_clk()
    gen_retro_green_fan()
    gen_futon_bed_single()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
