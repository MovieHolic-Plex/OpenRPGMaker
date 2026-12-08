#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Japanese Rural Objects — J02 (j02_inaka_road_bus)
Batch j02_b01: Japanese Railroad Crossing (踏切 Fumikiri) Full Variation 10-Pack.

Strict adherence to object-gen-v2 rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} (av=0)
- Zero pure black #000000 (0px)
- Form-Class A/C 3/4 orthographic top-down perspective (no trapezoid, no iso side wall)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in hex_list]
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Draw grounded opaque drop shadow only on transparent pixels."""
        sh = P["asphalt"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = sh

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Fumikiri Architectural Components
# ---------------------------------------------------------------------------

def draw_concrete_plinth(c: Canvas, cx: int, y_top: int, half_w: int = 4, h_top: int = 3, h_front: int = 4, weathered: bool = False) -> None:
    """3/4 concrete foundation base with parallel top plane, bright front lip, vertical front face, and shadow."""
    x0, x1 = cx - half_w, cx + half_w
    y_mid = y_top + h_top
    y_bot = y_mid + h_front - 1

    # Cast ground shadow to bottom-right
    c.shadow(x0 + 2, y_bot - 1, x1 + 3, y_bot + 1)
    c.shadow(x1 + 1, y_mid + 1, x1 + 2, y_bot)

    ramp = P["stone"] if weathered else P["concrete"]
    # Outer dark border
    c.rect(x0, y_top, x1, y_bot, ramp[1])
    # Top 3/4 surface
    c.rect(x0 + 1, y_top + 1, x1 - 1, y_mid - 1, ramp[5])
    c.hline(x0 + 1, x1 - 1, y_mid - 1, ramp[6])  # 1px front top lip
    # Anchor bolts on top corners
    c.set(x0 + 1, y_top + 1, P["steel"][2])
    c.set(x1 - 1, y_top + 1, P["steel"][2])
    # Front vertical face
    c.rect(x0 + 1, y_mid, x1 - 1, y_bot - 1, ramp[3])
    c.hline(x0 + 1, x1 - 2, y_mid, ramp[2])  # eave shadow under top lip
    c.vline(x0 + 1, y_mid + 1, y_bot - 1, ramp[4])  # NW lit left edge
    c.vline(x1 - 1, y_mid, y_bot - 1, ramp[2])  # SE shaded right edge
    if weathered:
        c.set(x0 + 2, y_mid + 1, P["moss"][2])
        c.set(x1 - 2, y_bot - 1, P["cha"][3])


def draw_striped_pole(c: Canvas, x_left: int, y0: int, y1: int, period: int = 6, weathered: bool = False, coastal: bool = False) -> None:
    """4px-wide cylindrical vertical pole with diagonal yellow/dark-slate hazard stripes."""
    for y in range(y0, y1 + 1):
        for dx in range(4):
            x = x_left + dx
            stripe_phase = (y + dx) % period
            is_yellow = stripe_phase < (period // 2)
            if weathered:
                if is_yellow:
                    tones = [P["straw"][2], P["straw"][4], P["yellow"][2], P["straw"][1]]
                else:
                    tones = [P["wood"][1], P["cha"][3], P["wood"][2], P["darkwood"][1]]
            else:
                if is_yellow:
                    tones = [P["yellow"][2], P["yellow"][4], P["yellow"][3], P["yellow"][1]]
                else:
                    tones = [P["kuro"][1], P["kuro"][3], P["kuro"][2], P["kuro"][0]]
            col = tones[dx]
            if coastal and (y % 7 == 0) and dx in (2, 3):
                col = P["cha"][4] if is_yellow else P["cha"][2]
            c.set(x, y, col)

    # Pole collar / flange at bottom
    c.hline(x_left - 1, x_left + 4, y1, P["steel"][2] if not weathered else P["cha"][2])
    c.hline(x_left, x_left + 3, y1 - 1, P["steel"][4] if not weathered else P["cha"][3])


def draw_bell_cap(c: Canvas, cx: int, y_top: int, weathered: bool = False) -> None:
    """Top cast-metal alarm speaker / bell dome with 3/4 highlight."""
    ramp = P["cha"] if weathered else P["steel"]
    c.hline(cx - 1, cx + 2, y_top, ramp[2])
    c.hline(cx - 2, cx + 3, y_top + 1, ramp[4])
    c.set(cx - 1, y_top + 1, ramp[6])
    c.set(cx, y_top + 1, ramp[5])
    c.hline(cx - 2, cx + 3, y_top + 2, ramp[3])
    c.set(cx - 2, y_top + 2, ramp[4])
    c.set(cx + 3, y_top + 2, ramp[1])
    c.hline(cx - 1, cx + 2, y_top + 3, ramp[1])


def draw_crossbuck(c: Canvas, cx: int, cy: int, radius: int = 4, weathered: bool = False, green_trim: bool = False) -> None:
    """
    Razor-sharp 45-degree Japanese X crossbuck warning sign (踏切警標) centered on 2px pole center (cx, cx+1).
    """
    outline = P["wood"][1] if weathered else P["kuro"][1]
    white_hi = P["stone"][5] if weathered else P["white"][6]
    white_mid = P["stone"][4] if weathered else P["white"][5]
    white_lo = P["stone"][3] if weathered else P["white"][3]
    tip_col = P["midori"][4] if green_trim else (P["cha"][4] if weathered else P["yellow"][3])

    pts_blade: set[tuple[int, int]] = set()
    for step in range(-radius, radius + 1):
        # True 45-degree (\) blade
        xa, ya = cx + step, cy + step
        for ox, oy in ((0, 0), (1, 0), (0, -1), (1, 1)):
            pts_blade.add((xa + ox, ya + oy))
        # True 45-degree (/) blade
        xb, yb = cx + 1 - step, cy + step
        for ox, oy in ((0, 0), (-1, 0), (0, -1), (-1, 1)):
            pts_blade.add((xb + ox, yb + oy))

    # If abandoned/weathered, chip top-right blade corner
    if weathered:
        pts_blade = {(x, y) for (x, y) in pts_blade if not (x >= cx + radius and y <= cy - radius + 1)}

    # 1px dark slate outline around blades
    for (bx, by) in pts_blade:
        for nx, ny in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
            if (nx, ny) not in pts_blade:
                c.set(nx, ny, outline)

    # Fill white blades + colored tips
    for (bx, by) in sorted(pts_blade, key=lambda t: t[1]):
        dist_y = abs(by - cy)
        if dist_y >= radius:
            c.set(bx, by, tip_col)
        elif (bx, by - 1) not in pts_blade:
            c.set(bx, by, white_hi)
        elif (bx, by + 1) not in pts_blade:
            c.set(bx, by, white_lo)
        else:
            c.set(bx, by, white_mid)

    # Center mounting bolt hub
    c.rect(cx, cy, cx + 1, cy, P["steel"][3] if not weathered else P["cha"][2])


def draw_lamp_unit(c: Canvas, cx: int, cy: int, lit_level: int = 0, broken: bool = False) -> None:
    """
    Single circular crossing flasher lamp with curved top sun-visor hood.
    lit_level: 0 = unlit ruby, 1 = active crimson secondary phase, 2 = active peak blazing crimson-core.
    """
    if broken:
        # Bent dark visor and hollow broken socket
        c.hline(cx - 2, cx + 1, cy - 3, P["cha"][1])
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, P["kuro"][0])
        c.set(cx - 2, cy - 1, P["cha"][3])
        c.set(cx + 2, cy + 1, P["cha"][2])
        c.set(cx - 1, cy, P["glass"][4])  # jagged glass shard
        c.set(cx + 1, cy + 2, P["red"][1])
        return

    # Outer backing housing & curved 3/4 sun-visor hood on top
    c.hline(cx - 2, cx + 2, cy - 3, P["kuro"][2])
    c.set(cx - 1, cy - 3, P["kuro"][3])  # top-left visor highlight
    c.hline(cx - 3, cx + 3, cy - 2, P["kuro"][0])
    c.set(cx - 3, cy - 2, P["kuro"][2])
    c.rect(cx - 3, cy - 1, cx + 3, cy + 2, P["kuro"][0])
    c.hline(cx - 2, cx + 2, cy + 3, P["kuro"][0])

    if lit_level == 0:
        # Dark unlit ruby glass lens (5x4 inner)
        c.rect(cx - 2, cy - 1, cx + 2, cy + 2, P["red"][0])
        c.rect(cx - 1, cy, cx + 1, cy + 1, P["red"][1])
        c.set(cx - 1, cy - 1, P["red"][3])  # crisp upper-left glass reflection
        c.set(cx, cy - 1, P["red"][2])
    elif lit_level == 1:
        # Active crimson glow (companion phase — vivid red with warm orange center)
        c.hline(cx - 2, cx + 2, cy + 3, P["red"][1])
        c.rect(cx - 2, cy - 1, cx + 2, cy + 2, P["red"][2])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 2, P["red"][3])
        c.rect(cx - 1, cy, cx + 1, cy + 1, P["red"][4])
        c.set(cx, cy, P["orange"][4])
        c.set(cx - 1, cy, P["red"][5])
    else:
        # Peak flash! Intense crimson halo + bright fiery orange + warm yellow-white core
        c.hline(cx - 2, cx + 2, cy - 2, P["red"][2])
        c.hline(cx - 2, cx + 2, cy + 3, P["red"][2])
        c.vline(cx - 3, cy - 1, cy + 2, P["red"][2])
        c.vline(cx + 3, cy - 1, cy + 2, P["red"][2])
        c.rect(cx - 2, cy - 1, cx + 2, cy + 2, P["red"][3])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 2, P["red"][4])
        c.rect(cx - 1, cy, cx + 1, cy + 1, P["orange"][4])
        c.set(cx, cy, P["white"][6])
        c.set(cx - 1, cy, P["yellow"][5])
        c.set(cx, cy + 1, P["yellow"][5])
        c.set(cx + 1, cy, P["orange"][5])


def draw_lamp_crossbar(
    c: Canvas,
    cx_left_pole: int,
    y_bar: int,
    left_lit: int = 0,
    right_lit: int = 0,
    span: int = 5,
    weathered: bool = False,
    broken_left: bool = False,
) -> None:
    """Horizontal mounting bracket and twin warning flashers centered around pole [cx_left_pole..cx_left_pole+3]."""
    mid_l = cx_left_pole - span
    mid_r = cx_left_pole + 3 + span
    bar_col = P["cha"][2] if weathered else P["kuro"][2]
    bar_sh = P["wood"][0] if weathered else P["kuro"][0]
    c.hline(mid_l, mid_r, y_bar, bar_col)
    c.hline(mid_l, mid_r, y_bar + 1, bar_sh)
    # Junction box in center
    c.rect(cx_left_pole, y_bar - 1, cx_left_pole + 3, y_bar + 2, P["steel"][2] if not weathered else P["cha"][3])
    c.hline(cx_left_pole, cx_left_pole + 3, y_bar - 1, P["steel"][4] if not weathered else P["cha"][4])

    draw_lamp_unit(c, mid_l, y_bar, lit_level=left_lit, broken=broken_left)
    draw_lamp_unit(c, mid_r, y_bar, lit_level=right_lit, broken=False)


def draw_direction_box(c: Canvas, x_pole: int, y_top: int, arrow: str = "none") -> None:
    """
    Direction indicator box (方向指示器) mounted on pole.
    arrow: 'none', 'right', 'left', 'both'
    """
    x0, x1 = x_pole - 3, x_pole + 6
    c.rect(x0, y_top, x1, y_top + 4, P["kuro"][0])
    c.hline(x0, x1, y_top, P["kuro"][3])  # 3/4 top hood rim
    if arrow == "none":
        c.hline(x0 + 2, x0 + 4, y_top + 2, P["kuro"][2])
        c.hline(x1 - 4, x1 - 2, y_top + 2, P["kuro"][2])
    elif arrow == "right":
        c.hline(x0 + 1, x0 + 3, y_top + 2, P["kuro"][2])
        c.hline(x0 + 4, x1 - 1, y_top + 2, P["orange"][4])
        c.set(x1 - 2, y_top + 1, P["orange"][4])
        c.set(x1 - 2, y_top + 3, P["orange"][4])
        c.set(x1 - 1, y_top + 2, P["yellow"][5])
        c.set(x1 - 2, y_top + 2, P["yellow"][5])
    elif arrow == "left":
        c.hline(x0 + 1, x1 - 4, y_top + 2, P["orange"][4])
        c.set(x0 + 2, y_top + 1, P["orange"][4])
        c.set(x0 + 2, y_top + 3, P["orange"][4])
        c.set(x0 + 1, y_top + 2, P["yellow"][5])
        c.set(x0 + 2, y_top + 2, P["yellow"][5])
        c.hline(x1 - 3, x1 - 1, y_top + 2, P["kuro"][2])


def draw_motor_box(c: Canvas, x0: int, y0: int, w: int = 8, h: int = 9, weathered: bool = False) -> None:
    """
    Japanese barrier mechanism housing (遮断機本体) with clear 3/4 top lid (3px top + 1px lip + front face).
    """
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    c.shadow(x0 + 2, y1 + 1, x1 + 2, y1 + 3)

    if weathered:
        out, top_c, lip_c, body_c, sh_c = P["wood"][1], P["straw"][3], P["straw"][4], P["cha"][4], P["cha"][2]
    else:
        out, top_c, lip_c, body_c, sh_c = P["yellow"][1], P["yellow"][4], P["yellow"][5], P["yellow"][3], P["yellow"][2]

    c.rect(x0, y0, x1, y1, out)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, top_c)
    c.hline(x0 + 1, x1 - 1, y0 + 3, lip_c)
    c.rect(x0 + 1, y0 + 4, x1 - 1, y1 - 1, body_c)
    c.hline(x0 + 1, x1 - 1, y0 + 4, sh_c)
    c.vline(x1 - 1, y0 + 4, y1 - 1, sh_c)
    cx = (x0 + x1) // 2
    cy = y0 + 6
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, P["kuro"][1])
    c.set(cx, cy, P["steel"][5] if not weathered else P["cha"][3])


def draw_vertical_barrier_arm(c: Canvas, x0: int, y_top: int, y_bot: int) -> None:
    """Symmetric 3px-wide raised vertical yellow-black striped barrier arm with crisp red-white reflector tip."""
    # Rounded 1px top crown + 3px red/white reflector band
    c.set(x0 + 1, y_top, P["red"][4])
    for y, tones in (
        (y_top + 1, (P["red"][4], P["red"][3], P["red"][1])),
        (y_top + 2, (P["white"][6], P["white"][5], P["white"][3])),
    ):
        c.set(x0, y, tones[0])
        c.set(x0 + 1, y, tones[1])
        c.set(x0 + 2, y, tones[2])

    for y in range(y_top + 3, y_bot + 1):
        is_yellow = ((y - (y_top + 3)) // 3) % 2 == 0
        if is_yellow:
            c.set(x0, y, P["yellow"][4])
            c.set(x0 + 1, y, P["yellow"][3])
            c.set(x0 + 2, y, P["yellow"][1])
        else:
            c.set(x0, y, P["kuro"][3])
            c.set(x0 + 1, y, P["kuro"][2])
            c.set(x0 + 2, y, P["kuro"][0])


def draw_horizontal_barrier_arm(c: Canvas, x_start: int, x_end: int, y_top: int, tip_at_right: bool = True) -> None:
    """
    3px-tall lowered horizontal yellow-black striped barrier bar with hanging reflector tags & ground shadow.
    """
    xa, xb = min(x_start, x_end), max(x_start, x_end)
    c.shadow(xa + 1, y_top + 10, xb, y_top + 11)

    for x in range(xa, xb + 1):
        is_tip = (x >= xb - 2) if tip_at_right else (x <= xa + 2)
        if is_tip:
            c.set(x, y_top, P["red"][4])
            c.set(x, y_top + 1, P["red"][3])
            c.set(x, y_top + 2, P["red"][1])
            continue
        is_yellow = ((x + y_top) // 3) % 2 == 0
        if is_yellow:
            c.set(x, y_top, P["yellow"][5])
            c.set(x, y_top + 1, P["yellow"][3])
            c.set(x, y_top + 2, P["yellow"][1])
        else:
            c.set(x, y_top, P["kuro"][3])
            c.set(x, y_top + 1, P["kuro"][1])
            c.set(x, y_top + 2, P["kuro"][0])

    # Hanging red/white warning reflector tags beneath the arm
    for tx in range(xa + 5, xb - 3, 6):
        c.set(tx, y_top + 3, P["steel"][3])
        c.set(tx, y_top + 4, P["white"][6])
        c.set(tx + 1, y_top + 4, P["red"][4])
        c.set(tx, y_top + 5, P["red"][3])
        c.set(tx + 1, y_top + 5, P["white"][5])


# ---------------------------------------------------------------------------
# 10 Individual Sprite Generators
# ---------------------------------------------------------------------------

def gen_01_fumikiri_open_l() -> None:
    """1. jp-j02-fumikiri-open-l (2x3 = 32x48 px, Form-Class C)"""
    c = Canvas(32, 48)
    px_pole = 10  # pole occupies x=10..13

    draw_concrete_plinth(c, cx=12, y_top=38, half_w=5, h_top=3, h_front=4)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=38)
    draw_bell_cap(c, cx=11, y_top=2)

    draw_vertical_barrier_arm(c, x0=21, y_top=3, y_bot=31)
    c.line(4, 36, 15, 34, P["steel"][2])
    c.line(4, 35, 15, 33, P["steel"][4])
    c.rect(2, 34, 5, 38, P["kuro"][1])
    c.hline(2, 5, 34, P["kuro"][3])
    c.shadow(3, 43, 8, 44)

    c.rect(14, 32, 15, 35, P["steel"][2])
    draw_motor_box(c, x0=15, y0=29, w=8, h=9)
    draw_concrete_plinth(c, cx=19, y_top=38, half_w=3, h_top=2, h_front=4)

    draw_crossbuck(c, cx=11, cy=11, radius=4)
    draw_lamp_crossbar(c, cx_left_pole=px_pole, y_bar=21, left_lit=0, right_lit=0, span=5)
    draw_direction_box(c, x_pole=px_pole, y_top=25, arrow="none")

    c.save("jp-j02-fumikiri-open-l")


def gen_02_fumikiri_open_r() -> None:
    """2. jp-j02-fumikiri-open-r (2x3 = 32x48 px, Form-Class C)"""
    c = Canvas(32, 48)
    px_pole = 18  # pole occupies x=18..21

    draw_concrete_plinth(c, cx=20, y_top=38, half_w=5, h_top=3, h_front=4)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=38)
    draw_bell_cap(c, cx=19, y_top=2)

    draw_vertical_barrier_arm(c, x0=8, y_top=3, y_bot=31)
    c.line(17, 34, 27, 36, P["steel"][2])
    c.line(17, 33, 27, 35, P["steel"][4])
    c.rect(26, 34, 29, 38, P["kuro"][1])
    c.hline(26, 29, 34, P["kuro"][3])
    c.shadow(27, 43, 30, 44)

    c.rect(16, 32, 17, 35, P["steel"][2])
    draw_motor_box(c, x0=9, y0=29, w=8, h=9)
    draw_concrete_plinth(c, cx=13, y_top=38, half_w=3, h_top=2, h_front=4)

    draw_crossbuck(c, cx=19, cy=11, radius=4)
    draw_lamp_crossbar(c, cx_left_pole=px_pole, y_bar=21, left_lit=0, right_lit=0, span=5)
    draw_direction_box(c, x_pole=px_pole, y_top=25, arrow="none")

    c.save("jp-j02-fumikiri-open-r")


def gen_03_fumikiri_shut_l() -> None:
    """3. jp-j02-fumikiri-shut-l (3x3 = 48x48 px, Form-Class C)"""
    c = Canvas(48, 48)
    px_pole = 10

    draw_concrete_plinth(c, cx=12, y_top=38, half_w=5, h_top=3, h_front=4)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=38)
    draw_bell_cap(c, cx=11, y_top=2)

    c.line(3, 31, 15, 33, P["steel"][4])
    c.line(3, 32, 15, 34, P["steel"][2])
    c.rect(2, 29, 5, 33, P["kuro"][1])
    c.hline(2, 5, 29, P["kuro"][3])

    draw_horizontal_barrier_arm(c, x_start=21, x_end=46, y_top=32, tip_at_right=True)

    c.rect(14, 32, 15, 35, P["steel"][2])
    draw_motor_box(c, x0=15, y0=29, w=8, h=9)
    draw_concrete_plinth(c, cx=19, y_top=38, half_w=3, h_top=2, h_front=4)

    draw_crossbuck(c, cx=11, cy=11, radius=4)
    draw_lamp_crossbar(c, cx_left_pole=px_pole, y_bar=20, left_lit=2, right_lit=1, span=5)
    draw_direction_box(c, x_pole=px_pole, y_top=24, arrow="right")

    c.save("jp-j02-fumikiri-shut-l")


def gen_04_fumikiri_shut_r() -> None:
    """4. jp-j02-fumikiri-shut-r (3x3 = 48x48 px, Form-Class C)"""
    c = Canvas(48, 48)
    px_pole = 34

    draw_concrete_plinth(c, cx=36, y_top=38, half_w=5, h_top=3, h_front=4)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=38)
    draw_bell_cap(c, cx=35, y_top=2)

    c.line(32, 33, 44, 31, P["steel"][4])
    c.line(32, 34, 44, 32, P["steel"][2])
    c.rect(42, 29, 45, 33, P["kuro"][1])
    c.hline(42, 45, 29, P["kuro"][3])

    draw_horizontal_barrier_arm(c, x_start=1, x_end=26, y_top=32, tip_at_right=False)

    c.rect(32, 32, 33, 35, P["steel"][2])
    draw_motor_box(c, x0=25, y0=29, w=8, h=9)
    draw_concrete_plinth(c, cx=29, y_top=38, half_w=3, h_top=2, h_front=4)

    draw_crossbuck(c, cx=35, cy=11, radius=4)
    draw_lamp_crossbar(c, cx_left_pole=px_pole, y_bar=20, left_lit=1, right_lit=2, span=5)
    draw_direction_box(c, x_pole=px_pole, y_top=24, arrow="left")

    c.save("jp-j02-fumikiri-shut-r")


def gen_05_fumikiri_coast() -> None:
    """5. jp-j02-fumikiri-coast (3x3 = 48x48 px, Form-Class C) — Kamakura/Enoden seaside crossing"""
    c = Canvas(48, 48)
    px_pole = 16  # seaside signal post at x=16..19

    # Sea-wall concrete curb bed along bottom (x=2..30, y=40..45) with masonry block joints & 3/4 top face
    c.shadow(4, 44, 33, 46)
    c.rect(2, 40, 30, 45, P["concrete"][1])
    c.rect(3, 41, 29, 42, P["concrete"][5])
    c.hline(3, 29, 42, P["concrete"][6])
    c.rect(3, 43, 29, 44, P["concrete"][3])
    for jx in (11, 20):
        c.vline(jx, 41, 44, P["concrete"][2])
    c.set(8, 43, P["cha"][4])   # sea salt rust stain
    c.set(23, 44, P["moss"][3]) # coastal sea-moss touch

    # Main seaside weathered signal pole (x=16..19)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=40, coastal=True)
    draw_bell_cap(c, cx=17, y_top=2)
    c.set(18, 3, P["cha"][4])

    # Enoden-inspired X crossbuck + vivid active crimson flashers
    draw_crossbuck(c, cx=17, cy=11, radius=4, green_trim=True)
    draw_lamp_crossbar(c, cx_left_pole=px_pole, y_bar=20, left_lit=2, right_lit=2, span=6)
    c.set(15, 20, P["cha"][4])
    c.set(20, 21, P["cha"][3])

    # Active lowered seaside barrier arm extending right (x=26..46, y=31..33) + motor housing (x=21..27)
    draw_horizontal_barrier_arm(c, x_start=26, x_end=46, y_top=31, tip_at_right=True)
    draw_motor_box(c, x0=21, y0=28, w=7, h=9)
    c.set(26, 34, P["cha"][4])

    # Yellow caution plate ("注意") cleanly separated on pole left/front (x=10..19, y=24..31)
    c.rect(10, 24, 19, 31, P["kuro"][1])
    c.rect(11, 25, 18, 30, P["yellow"][4])
    c.hline(11, 18, 25, P["red"][3])
    # Balanced two-character kanji micro-glyphs
    c.set(12, 27, P["kuro"][1])
    c.hline(13, 14, 27, P["kuro"][1])
    c.hline(12, 14, 29, P["kuro"][1])
    c.rect(16, 27, 17, 29, P["kuro"][1])
    c.set(16, 28, P["yellow"][4])

    # Iconic Coastal White Guardrail (白ガードレール) in foreground (x=2..26, y=34..43)
    for gx in (5, 22):
        c.rect(gx, 34, gx + 2, 42, P["coolwhite"][1])
        c.vline(gx + 1, 34, 42, P["white"][5])
        c.hline(gx, gx + 2, 34, P["white"][6])
        c.set(gx + 2, 41, P["cha"][4])
    c.hline(2, 26, 35, P["coolwhite"][2])
    c.hline(2, 26, 36, P["white"][6])
    c.hline(2, 26, 37, P["coolwhite"][3])
    c.hline(2, 26, 38, P["white"][5])
    c.hline(2, 26, 39, P["coolwhite"][1])
    c.vline(2, 36, 38, P["white"][5])
    c.vline(26, 36, 38, P["coolwhite"][2])
    c.set(24, 37, P["orange"][4])
    c.set(10, 37, P["cha"][4])
    c.set(11, 38, P["cha"][5])
    c.set(18, 39, P["cha"][3])

    c.save("jp-j02-fumikiri-coast")


def gen_06_fumikiri_abandoned() -> None:
    """6. jp-j02-fumikiri-abandoned (2x3 = 32x48 px, Form-Class C)"""
    c = Canvas(32, 48)

    draw_concrete_plinth(c, cx=11, y_top=38, half_w=5, h_top=3, h_front=4, weathered=True)

    # Slightly tilted rusted pole leaning right from bottom x=9..12 up to top x=11..14
    for y in range(5, 39):
        shift = (38 - y) // 12
        xl = 9 + shift
        for dx in range(4):
            is_yellow = ((y + dx) % 6) < 3
            if is_yellow:
                tones = [P["straw"][2], P["straw"][3], P["yellow"][1], P["straw"][0]]
            else:
                tones = [P["wood"][1], P["cha"][3], P["cha"][2], P["darkwood"][1]]
            c.set(xl + dx, y, tones[dx])

    draw_bell_cap(c, cx=12, y_top=2, weathered=True)
    draw_crossbuck(c, cx=12, cy=11, radius=4, weathered=True)
    draw_lamp_crossbar(c, cx_left_pole=10, y_bar=21, left_lit=0, right_lit=0, span=5, weathered=True, broken_left=True)

    # Rusted motor box + beefy 3px->1px snapped barrier arm stub pointing jaggedly up-right
    draw_motor_box(c, x0=14, y0=30, w=7, h=8, weathered=True)
    for i in range(8):
        sx = 19 + i
        sy = 32 - i
        is_yel = (i // 2) % 2 == 0
        hi_t = P["straw"][4] if is_yel else P["cha"][3]
        mid_t = P["straw"][3] if is_yel else P["cha"][2]
        lo_t = P["straw"][1] if is_yel else P["wood"][1]
        c.set(sx, sy, hi_t)
        c.set(sx, sy + 1, mid_t)
        if i < 6:
            c.set(sx + 1, sy + 1, lo_t)
    # Jagged splintered tips
    c.set(27, 24, P["cedar"][5])
    c.set(26, 26, P["straw"][3])

    # Fallen broken barrier tip segment lying on ground at bottom-right (x=17..29, y=42..45)
    c.shadow(17, 44, 29, 46)
    for i in range(12):
        fx = 17 + i
        fy = 42 + (i // 5)
        is_yel = (i // 3) % 2 == 0
        c.set(fx, fy, P["straw"][4] if is_yel else P["kuro"][2])
        c.set(fx, fy + 1, P["straw"][2] if is_yel else P["kuro"][0])
    c.rect(27, 43, 28, 44, P["red"][2])

    # Lush creeping green ivy vines + 2-3px leaf clusters climbing plinth, pole, motor box, and crossbar
    ivy_clusters = [
        (7, 41, [(0, 1, 2), (1, 0, 5), (1, 1, 3), (2, 0, 4)]),
        (10, 35, [(0, 1, 3), (1, 0, 5), (1, 1, 4), (2, 1, 2)]),
        (9, 29, [(0, 0, 4), (1, 0, 5), (1, 1, 3), (0, 1, 2)]),
        (8, 21, [(-1, 1, 3), (0, 0, 5), (1, 0, 4), (0, 1, 3), (1, 2, 2)]),
        (15, 20, [(0, 0, 4), (1, 0, 5), (1, 1, 3), (2, 1, 2)]),
        (14, 36, [(0, 1, 2), (1, 0, 4), (1, 1, 3)]),
    ]
    # Connecting vine stem along pole
    for vy in range(22, 41):
        vx = 10 + ((40 - vy) // 12) + (1 if vy % 4 < 2 else 0)
        c.set(vx, vy, P["foliage"][2])
    for bx, by, offsets in ivy_clusters:
        for ox, oy, lv in offsets:
            c.set(bx + ox, by + oy, P["foliage"][lv])

    c.save("jp-j02-fumikiri-abandoned")


def gen_07_fumikiri_double_arch() -> None:
    """7. jp-j02-fumikiri-double-arch (4x3 = 64x48 px, Form-Class C) — Double-track overhead gantry"""
    c = Canvas(64, 48)

    draw_concrete_plinth(c, cx=7, y_top=38, half_w=4, h_top=3, h_front=5)
    draw_concrete_plinth(c, cx=56, y_top=38, half_w=4, h_top=3, h_front=5)

    for px0 in (5, 54):
        for y in range(6, 26):
            c.set(px0, y, P["steel"][2])
            c.set(px0 + 1, y, P["steel"][5])
            c.set(px0 + 2, y, P["steel"][4])
            c.set(px0 + 3, y, P["steel"][3])
            c.set(px0 + 4, y, P["steel"][1])
            if y % 5 == 0:
                c.hline(px0 + 1, px0 + 3, y, P["steel"][2])
        for y in range(26, 39):
            for dx in range(5):
                is_yel = ((y + dx) % 6) < 3
                if is_yel:
                    tones = [P["yellow"][2], P["yellow"][4], P["yellow"][3], P["yellow"][2], P["yellow"][1]]
                else:
                    tones = [P["kuro"][1], P["kuro"][3], P["kuro"][2], P["kuro"][1], P["kuro"][0]]
                c.set(px0 + dx, y, tones[dx])

    # Overhead 3/4 Steel Truss Gantry Beam (x=4..59, y=3..12)
    c.rect(4, 3, 59, 6, P["steel"][1])
    c.rect(5, 4, 58, 5, P["steel"][5])
    c.hline(5, 58, 5, P["steel"][6])
    c.rect(5, 6, 58, 12, P["kuro"][1])
    c.hline(4, 59, 6, P["steel"][3])
    c.hline(4, 59, 12, P["steel"][2])
    c.hline(5, 58, 11, P["steel"][4])
    for tx in range(6, 56, 6):
        c.line(tx, 7, tx + 3, 11, P["steel"][4])
        c.line(tx + 3, 11, tx + 6, 7, P["steel"][3])
    for gx0, gx1 in ((5, 11), (52, 58)):
        c.rect(gx0, 12, gx1, 14, P["steel"][3])
        c.hline(gx0, gx1, 12, P["steel"][5])

    # Central yellow-black overhead warning plaque ("踏切注意", x=27..36, y=6..12)
    c.rect(27, 6, 36, 12, P["kuro"][0])
    c.rect(28, 7, 35, 11, P["yellow"][4])
    c.hline(29, 34, 8, P["kuro"][1])
    c.hline(29, 34, 10, P["red"][3])

    # Twin X Crossbuck Signs mounted symmetrically at cx=19 and cx=43
    for scx in (19, 43):
        c.vline(scx, 12, 21, P["steel"][3])
        c.vline(scx + 1, 12, 21, P["steel"][2])
        draw_crossbuck(c, cx=scx, cy=11, radius=4)

    # Glowing Dual Crimson Flasher Units beneath each crossbuck
    for scx, l_lvl, r_lvl in ((19, 2, 1), (43, 1, 2)):
        c.hline(scx - 5, scx + 6, 21, P["kuro"][2])
        c.hline(scx - 5, scx + 6, 22, P["kuro"][0])
        draw_lamp_unit(c, scx - 4, 21, lit_level=l_lvl)
        draw_lamp_unit(c, scx + 5, 21, lit_level=r_lvl)

    # Symmetrical dual glowing direction arrow boxes (x=5..14 on left, x=49..58 on right)
    draw_direction_box(c, x_pole=8, y_top=25, arrow="right")
    draw_direction_box(c, x_pole=52, y_top=25, arrow="left")

    c.save("jp-j02-fumikiri-double-arch")


def gen_08_fumikiri_alarm_pole() -> None:
    """8. jp-j02-fumikiri-alarm-pole (1x3 = 16x48 px, Form-Class C) — Minimal rural warning post"""
    c = Canvas(16, 48)
    px_pole = 6

    draw_concrete_plinth(c, cx=7, y_top=39, half_w=4, h_top=3, h_front=4)
    draw_striped_pole(c, x_left=px_pole, y0=5, y1=39)
    draw_bell_cap(c, cx=7, y_top=2)

    draw_crossbuck(c, cx=7, cy=11, radius=4)

    c.hline(3, 12, 21, P["kuro"][2])
    c.hline(3, 12, 22, P["kuro"][0])
    draw_lamp_unit(c, 3, 21, lit_level=0)
    draw_lamp_unit(c, 12, 21, lit_level=0)

    c.rect(5, 26, 10, 34, P["kuro"][1])
    c.rect(6, 27, 9, 33, P["yellow"][4])
    c.hline(7, 8, 28, P["kuro"][1])
    c.hline(7, 8, 30, P["kuro"][1])
    c.hline(7, 8, 32, P["red"][3])

    c.save("jp-j02-fumikiri-alarm-pole")


def gen_09_fumikiri_sos_box() -> None:
    """9. jp-j02-fumikiri-sos-box (2x2 = 32x32 px, Form-Class A) — Relay cabinet + legible 'SOS' push-button post"""
    c = Canvas(32, 32)

    # Grounded shadows for cabinet & SOS post
    c.shadow(3, 28, 19, 30)
    c.shadow(21, 28, 31, 30)

    # --- Left: Grey Steel Railway Relay Equipment Cabinet (機器箱, x=1..16, y=4..28) ---
    # Form-Class A: 6px parallel rectangular 3/4 top roof (y=4..9) + 1px front lip (y=10) + eave shadow (y=11) + front doors (y=12..25)
    c.rect(1, 4, 16, 28, P["steel"][1])
    c.rect(2, 5, 15, 9, P["coolwhite"][4])
    c.hline(2, 15, 5, P["coolwhite"][3])
    c.rect(4, 6, 13, 8, P["coolwhite"][3])
    c.hline(4, 13, 6, P["coolwhite"][5])
    c.hline(2, 15, 10, P["white"][5])   # 1px bright front roof lip
    c.hline(2, 15, 11, P["steel"][1])   # 1px dark eave shadow

    # Vertical front double doors (y=12..25)
    c.rect(2, 12, 15, 25, P["coolwhite"][2])
    c.vline(2, 12, 25, P["coolwhite"][4])
    c.vline(15, 12, 25, P["steel"][3])
    c.vline(8, 12, 25, P["steel"][2])       # center door seam
    c.vline(9, 12, 25, P["coolwhite"][4])   # right door catchlight

    # Louver ventilation slots on upper doors
    for ly in (14, 16, 18):
        c.hline(4, 6, ly, P["steel"][2])
        c.hline(11, 13, ly, P["steel"][2])

    # Chrome latch handles & high-voltage warning badge + JR spec badge
    c.vline(7, 19, 21, P["white"][6])
    c.vline(10, 19, 21, P["white"][6])
    c.rect(4, 21, 6, 23, P["yellow"][4])
    c.set(5, 22, P["red"][3])
    c.rect(11, 21, 13, 22, P["blue"][3])
    c.set(12, 21, P["white"][6])

    # Concrete plinth base under cabinet (y=26..28)
    c.rect(1, 26, 16, 28, P["concrete"][1])
    c.rect(2, 26, 15, 27, P["concrete"][3])
    c.hline(2, 15, 26, P["concrete"][4])

    # Steel conduit pipe linking cabinet to SOS post (x=16..23, y=24..25)
    c.hline(16, 23, 24, P["steel"][4])
    c.hline(16, 23, 25, P["steel"][1])

    # --- Right: Vivid Crimson 'SOS' Emergency Stop Push-Button Post (非常ボタン, x=18..30, y=6..28) ---
    # Concrete base pad & yellow-black striped support post (x=22..26, y=21..28)
    c.rect(21, 26, 27, 28, P["concrete"][2])
    c.hline(22, 26, 26, P["concrete"][5])
    for y in range(21, 26):
        is_yel = ((y - 21) // 2) % 2 == 0
        c.set(23, y, P["yellow"][4] if is_yel else P["kuro"][3])
        c.set(24, y, P["yellow"][3] if is_yel else P["kuro"][2])
        c.set(25, y, P["yellow"][1] if is_yel else P["kuro"][0])

    # Crimson SOS Box (x=18..30, y=5..20) — Form-Class A 4px 3/4 top plane (y=5..8) + front face (y=9..20)
    c.rect(18, 5, 30, 20, P["red"][1])
    c.rect(19, 6, 29, 7, P["red"][4])
    c.hline(19, 29, 8, P["red"][5])  # bright 3/4 front top lip
    # Red emergency beacon dome atop SOS box
    c.hline(23, 25, 4, P["red"][4])
    c.set(24, 4, P["yellow"][5])

    # Crimson front face (y=9..19)
    c.rect(19, 9, 29, 19, P["red"][3])
    c.hline(19, 29, 9, P["red"][2])  # eave shadow

    # Crisp 3x5 white pixel letters "S O S" at y=10..14 (S:19..21, O:23..25, S:27..29), leaving y=15 crimson gap!
    wc = P["white"][6]
    for sx in (19, 27):
        c.hline(sx, sx + 2, 10, wc)
        c.set(sx, 11, wc)
        c.hline(sx, sx + 2, 12, wc)
        c.set(sx + 2, 13, wc)
        c.hline(sx, sx + 2, 14, wc)
    # Letter 'O' at x=23..25, y=10..14
    c.hline(23, 25, 10, wc)
    c.hline(23, 25, 14, wc)
    c.vline(23, 11, 13, wc)
    c.vline(25, 11, 13, wc)

    # Recessed push-button window below 'SOS' (x=22..26, y=16..18) cleanly separated by y=15 crimson row
    c.rect(22, 16, 26, 18, P["kuro"][1])
    c.rect(23, 16, 25, 18, P["white"][5])
    c.set(24, 17, P["yellow"][4])  # tactile emergency push-button core

    c.save("jp-j02-fumikiri-sos-box")


def gen_10_fumikiri_planks() -> None:
    """10. jp-j02-fumikiri-planks (3x2 = 48x32 px, Form-Class A) — Timber & concrete railway crossing deck"""
    c = Canvas(48, 32)

    c.shadow(2, 30, 47, 30)
    c.shadow(47, 5, 47, 29)

    c.rect(1, 2, 46, 29, P["kuro"][1])
    c.hline(2, 45, 3, P["concrete"][5])
    c.hline(2, 45, 4, P["concrete"][4])

    plank_bands = [(5, 8), (12, 18), (22, 25)]
    for (py0, py1) in plank_bands:
        for y in range(py0, py1 + 1):
            board_idx = (y - py0) // 2
            base_w = P["wood"][4] if board_idx % 2 == 0 else P["cedar"][3]
            hi_w = P["cedar"][4] if board_idx % 2 == 0 else P["wood"][5]
            lo_w = P["wood"][2]
            for x in range(7, 41):
                col = base_w
                if (y - py0) % 2 == 0 and (x + y * 3) % 7 in (0, 1):
                    col = hi_w
                elif (y - py0) % 2 == 1 and (x * 5 + y) % 9 == 0:
                    col = lo_w
                c.set(x, y, col)
            if (y - py0) % 2 == 1 and y < py1:
                c.hline(7, 40, y, P["wood"][2])

        for jx in (18, 29):
            c.vline(jx, py0, py1, P["wood"][1])
        for bx in (9, 16, 20, 27, 31, 38):
            by = (py0 + py1) // 2
            c.set(bx, by, P["steel"][1])
            c.set(bx + 1, by, P["wood"][5])

    # Pre-cast Concrete Curb Blocks & Yellow-Black Hazard Stripes flanking Left (x=2..6) and Right (x=41..45)
    for cx0, cx1 in ((2, 6), (41, 45)):
        for y in range(3, 26):
            for x in range(cx0, cx1 + 1):
                is_curb_stripe = (x <= 4) if cx0 == 2 else (x >= 43)
                if is_curb_stripe:
                    is_yel = ((x + y) // 3) % 2 == 0
                    c.set(x, y, P["yellow"][4] if is_yel else P["kuro"][2])
                else:
                    c.set(x, y, P["concrete"][5] if x in (5, 41) else P["concrete"][3])
                    if y % 5 == 0:
                        c.set(x, y, P["concrete"][2])

    # Twin East-West Steel Rails cutting horizontally across the full 48px width (y=9..11 and y=19..21)
    for ry in (9, 19):
        c.hline(0, 47, ry, P["kuro"][0])
        c.hline(0, 47, ry + 1, P["steel"][6])
        c.hline(0, 47, ry + 2, P["steel"][4])
        for rx in (0, 1, 5, 6, 41, 42, 46, 47):
            c.set(rx, ry, P["steel"][2])
            c.set(rx, ry + 2, P["steel"][3])

    # Form-Class A 3/4 Front Vertical Riser / Curb Thickness along South Edge (y=25..28)
    for x in range(2, 46):
        if x <= 4 or x >= 43:
            is_yel = ((x + 25) // 3) % 2 == 0
            c.set(x, 25, P["yellow"][5] if is_yel else P["kuro"][3])
        elif x in (5, 6, 41, 42):
            c.set(x, 25, P["concrete"][6])
        else:
            c.set(x, 25, P["cedar"][5])

    for y in range(26, 29):
        for x in range(2, 46):
            if x <= 4 or x >= 43:
                is_yel = ((x + 25) // 3) % 2 == 0
                c.set(x, y, (P["yellow"][2] if y == 26 else P["yellow"][3]) if is_yel else P["kuro"][1])
            elif x in (5, 6, 41, 42):
                c.set(x, y, P["concrete"][2] if y == 26 else P["concrete"][3])
            else:
                if y == 26:
                    c.set(x, y, P["wood"][1])
                elif y == 27:
                    c.set(x, y, P["wood"][3] if (x % 6 != 0) else P["wood"][1])
                else:
                    c.set(x, y, P["concrete"][2])

    c.save("jp-j02-fumikiri-planks")


# ---------------------------------------------------------------------------
# Labeled 4x Nearest-Neighbor QA Contact Sheet
# ---------------------------------------------------------------------------

SPRITE_SPECS = [
    ("jp-j02-fumikiri-open-l", "2x3 (32x48) C"),
    ("jp-j02-fumikiri-open-r", "2x3 (32x48) C"),
    ("jp-j02-fumikiri-shut-l", "3x3 (48x48) C"),
    ("jp-j02-fumikiri-shut-r", "3x3 (48x48) C"),
    ("jp-j02-fumikiri-coast", "3x3 (48x48) C"),
    ("jp-j02-fumikiri-abandoned", "2x3 (32x48) C"),
    ("jp-j02-fumikiri-double-arch", "4x3 (64x48) C"),
    ("jp-j02-fumikiri-alarm-pole", "1x3 (16x48) C"),
    ("jp-j02-fumikiri-sos-box", "2x2 (32x32) A"),
    ("jp-j02-fumikiri-planks", "3x2 (48x32) A"),
]


def build_preview_4x() -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 260
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 34, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02_B01 - Japanese Railroad Crossing (Fumikiri) 10-Pack | 4x Nearest-Neighbor QA Sheet | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (name, meta) in enumerate(SPRITE_SPECS):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(46, 46, 62, 255), outline=(88, 90, 112, 255))

        im = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)

        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 20 + (192 - up.height) // 2
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (62, 62, 78, 255) if ((bx // 8 + by // 8) % 2 == 0) else (52, 52, 68, 255)
                draw.rectangle([sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)], fill=chk)
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(112, 118, 140, 255))

        sheet.alpha_composite(up, (sx, sy))

        short_label = name.replace("jp-j02-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 38), f"{idx + 1}. {short_label}", fill=(248, 236, 160, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 22), meta, fill=(180, 186, 204, 255), font=font)

    out = BATCH_DIR / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    gen_01_fumikiri_open_l()
    gen_02_fumikiri_open_r()
    gen_03_fumikiri_shut_l()
    gen_04_fumikiri_shut_r()
    gen_05_fumikiri_coast()
    gen_06_fumikiri_abandoned()
    gen_07_fumikiri_double_arch()
    gen_08_fumikiri_alarm_pole()
    gen_09_fumikiri_sos_box()
    gen_10_fumikiri_planks()
    out = build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet {out}")


if __name__ == "__main__":
    main()
