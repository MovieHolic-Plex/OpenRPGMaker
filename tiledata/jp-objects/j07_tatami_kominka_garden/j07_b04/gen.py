#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b04
(고민가 부엌(도마)·카마도·조리 10종)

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


# ==============================================================================
# 1. jp-j07-kamado-rice-stove (48x32, 3x2, Class B)
# Traditional plastered clay Japanese kamado hearth stove with two round iron
# hagama rice pots topped with thick cedar lids and warm orange firewood glow
# in the firebox beneath.
# ==============================================================================
def gen_kamado_rice_stove() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Ground contact shadow beneath stone hearth plinth
    c.fill_rect(3, 28, 45, 30, sh)
    c.hline(5, 43, 31, sh)

    # Plastered clay / ochre earth ramp
    cl_out = P["soil"][0]
    cl_dk = P["soil"][2]
    cl_md = P["soil"][3]
    cl_lt = P["soil"][4]
    cl_hi = P["soil"][5]
    pl_lt = P["cream"][3]
    pl_hi = P["cream"][4]
    pl_top = P["cream"][5]

    # --- 1. Dressed Stone Plinth Base (x=3..44, y=26..29) ---
    st_out = P["stone"][0]
    c.fill_rect(3, 26, 44, 28, P["stone"][3])
    c.hline(3, 44, 29, st_out)
    c.vline(3, 26, 29, st_out)
    c.vline(44, 26, 29, st_out)
    for sx in (13, 24, 35):
        c.vline(sx, 27, 28, P["stone"][1])
        c.set(sx + 1, 27, P["stone"][5])

    # --- 2. Deep 3/4 Orthographic Plastered Clay Hearth Top Deck (x=3..44, y=6..15) ---
    # 9px deep rectangular top deck + 1px front lip bevel y=15 + 1px overhang shadow y=16
    for y in range(6, 15):
        for x in range(3, 45):
            if x in (3, 44) or y == 6:
                c.set(x, y, cl_out)
            else:
                if x + (y - 6) * 3 < 34:
                    col = pl_hi if ((x * 5 + y * 7) % 11 != 0) else pl_lt
                else:
                    col = pl_lt if ((x * 3 + y * 11) % 9 != 0) else cl_hi
                if y == 7 and 4 <= x <= 42:
                    col = pl_top
                c.set(x, y, col)

    # Subtle curved lime-plaster rear backsplash ridge along y=5..6
    c.hline(4, 43, 5, cl_out)
    c.hline(5, 42, 6, pl_top)

    # Crisp 1px front plastered bullnose bevel (y=15) & overhang shadow (y=16)
    c.hline(4, 43, 15, pl_top)
    c.hline(32, 43, 15, pl_hi)
    c.set(3, 15, cl_out)
    c.set(44, 15, cl_out)
    c.hline(4, 43, 16, cl_dk)
    c.set(3, 16, cl_out)
    c.set(44, 16, cl_out)

    # --- 3. Vertical Plastered Ochre-Clay Front Wall (x=3..44, y=17..26) ---
    for y in range(17, 27):
        for x in range(3, 45):
            if x in (3, 44):
                c.set(x, y, cl_out)
            elif y == 26:
                c.set(x, y, P["stone"][1])
            else:
                # Warm ochre-plaster gradient, darker near base & right
                if y <= 19:
                    col = cl_hi if x < 30 else cl_lt
                elif y <= 23:
                    col = cl_lt if x < 28 else cl_md
                else:
                    col = cl_md if x < 26 else cl_dk
                # Rustic hand-troweled clay texture flecks
                if (x * 7 + y * 13) % 17 == 0:
                    col = pl_lt if y < 21 else cl_dk
                c.set(x, y, col)

    # --- 4. Twin Arched Fireboxes with Glowing Orange Firewood & Soot Rim ---
    def draw_firebox(cx: int, rx: int) -> None:
        # Soot halo above firebox arch
        c.hline(cx - rx + 1, cx + rx - 1, 17, cl_dk)
        c.hline(cx - rx, cx + rx, 18, P["soil"][1])
        # Arched cast-iron / scorched brick opening (y=19..26)
        for fy in range(19, 27):
            w = rx - (1 if fy == 19 else 0)
            for fx in range(cx - w, cx + w + 1):
                if fx in (cx - w, cx + w) or fy == 19:
                    c.set(fx, fy, P["kuro"][2] if fx < cx else P["kuro"][0])
                else:
                    c.set(fx, fy, P["kuro"][0])
        # Burning split firewood logs at bottom of firebox (y=24..26)
        c.hline(cx - rx + 2, cx + rx - 2, 25, P["darkwood"][1])
        c.hline(cx - rx + 1, cx + rx - 1, 26, P["red"][2])
        # Glowing crimson-orange-yellow flame core (y=21..25)
        c.fill_rect(cx - 3, 23, cx + 3, 25, P["red"][3])
        c.fill_rect(cx - 2, 22, cx + 2, 24, P["orange"][3])
        c.fill_rect(cx - 1, 22, cx + 1, 24, P["orange"][4])
        c.set(cx, 21, P["orange"][3])
        c.set(cx - 2, 22, P["red"][4])
        c.set(cx, 23, P["yellow"][5])
        c.set(cx - 1, 24, P["yellow"][4])
        c.set(cx + 1, 24, P["orange"][5])
        # Warm firelight spill onto stone hearth sill (y=27..28)
        c.hline(cx - 3, cx + 3, 27, P["orange"][2])
        c.hline(cx - 1, cx + 1, 27, P["orange"][4])
        c.hline(cx - 2, cx + 2, 28, P["brick"][3])

    draw_firebox(14, 5)
    draw_firebox(33, 5)

    # Small split firewood stick end protruding from left firebox onto hearth plinth
    c.hline(9, 12, 26, P["cedar"][3])
    c.set(9, 26, P["cream"][5])
    c.set(9, 27, P["cedar"][4])

    # --- 5. Two Round Cast-Iron Hagama Rice Pots + Thick Cedar Wooden Lids ---
    ir_out = P["kuro"][0]
    ir_dk = P["kuro"][1]
    ir_md = P["kuro"][2]
    ir_lt = P["kuro"][3]
    ir_hi = P["steel"][3]

    cd_out = P["wood"][0]
    cd_dk = P["cedar"][2]
    cd_md = P["cedar"][3]
    cd_lt = P["cedar"][4]
    cd_hi = P["cedar"][5]
    cd_top = P["cedar"][6]

    def draw_hagama(cx: float, cy: float, rx: float, ry: float, steam: bool) -> None:
        # Contact shadow cast onto plaster kamado deck
        c.fill_ellipse(cx + 0.6, cy + 1.4, rx + 0.6, ry + 0.5, cl_dk)
        # Wide iron tsuba flange ring resting on stove hole
        c.fill_ellipse(cx, cy + 0.8, rx + 0.5, ry + 0.4, ir_dk)
        c.stroke_ellipse(cx, cy + 0.8, rx + 0.5, ry + 0.4, ir_out)
        # Upper iron pot collar above flange
        c.fill_ellipse(cx, cy, rx - 0.6, ry - 0.2, ir_md)
        # Specular iron sheen on front-left of iron collar
        c.hline(int(cx - rx + 2), int(cx - 1), int(cy + ry - 0.3), ir_lt)
        c.set(int(cx - rx + 3), int(cy + ry - 0.3), ir_hi)

        # Thick round Sawara-cedar wooden lid (kamabuta):
        # 2px vertical cedar lid edge + 3/4 elliptical cedar top plane
        lid_cy = cy - 1.4
        lid_rx = rx - 1.0
        lid_ry = ry - 0.5
        # Lid vertical skirt (thickness)
        c.fill_ellipse(cx, lid_cy + 1.2, lid_rx, lid_ry, cd_dk)
        c.stroke_ellipse(cx, lid_cy + 1.2, lid_rx, lid_ry, cd_out)
        # Lid 3/4 flat wooden top surface
        x_min, x_max = int(cx - lid_rx - 1), int(cx + lid_rx + 1)
        y_min, y_max = int(lid_cy - lid_ry - 1), int(lid_cy + lid_ry + 1)
        for ly in range(y_min, y_max + 1):
            for lx in range(x_min, x_max + 1):
                dx = (lx - cx) / max(lid_rx, 0.5)
                dy = (ly - lid_cy) / max(lid_ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    col = cd_top if (lx + ly * 2 < cx + lid_cy * 2 - 1) else cd_hi
                    if lx > cx + 2:
                        col = cd_lt
                    # Subtle horizontal cedar plank grain on lid
                    if int(ly) == int(lid_cy) and (lx % 3 == 0):
                        col = cd_lt
                    c.set(lx, ly, col)
        c.stroke_ellipse(cx, lid_cy, lid_rx, lid_ry, cd_out)
        # Front bevel gleam along bottom curve of cedar lid
        c.hline(int(cx - lid_rx + 3), int(cx + 1), int(lid_cy + lid_ry - 1), cd_top)

        # Thick raised rectangular wooden crossbar handle (totte) across lid center!
        hx1, hx2 = int(cx - lid_rx + 2), int(cx + lid_rx - 2)
        hy = int(lid_cy)
        c.hline(hx1 + 1, hx2, hy + 1, cd_dk)        # handle cast shadow on lid
        c.hline(hx1, hx2, hy - 1, cd_out)           # back edge of handle bar
        c.hline(hx1, hx2, hy, cd_md)                # front vertical face of handle
        c.hline(hx1 + 1, hx2 - 1, hy - 1, cd_top)   # 3/4 top strip of handle bar!
        c.set(hx1, hy, cd_out)
        c.set(hx2, hy, cd_out)

        if steam:
            # Tiny crisp puff of white cooking steam escaping left pot rim
            sx = int(cx - lid_rx)
            sy = int(lid_cy - 1)
            c.set(sx, sy, P["coolwhite"][4])
            c.set(sx - 1, sy - 1, P["white"][6])
            c.set(sx, sy - 2, P["white"][5])
            c.set(sx - 1, sy - 3, P["coolwhite"][4])

    # Left larger main rice hagama (cx=14.5, cy=9.8) + right soup/rice hagama (cx=33.0, cy=10.0)
    draw_hagama(14.5, 9.8, 7.8, 4.0, steam=True)
    draw_hagama(33.0, 10.0, 7.0, 3.7, steam=False)

    c.save("jp-j07-kamado-rice-stove")


# ==============================================================================
# 2. jp-j07-ohitsu-rice-tub (32x32, 2x2, Class B)
# Round cedar wooden ohitsu rice tub bound with two copper hoops, lid resting
# half-off showing steaming white rice inside and wooden shamoji rice paddle.
# ==============================================================================
def gen_ohitsu_rice_tub() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under cylindrical tub & small paddle rest
    c.fill_ellipse(15.0, 27.5, 11.2, 2.8, sh)
    c.fill_ellipse(25.0, 27.5, 3.8, 1.8, sh)

    cd_out = P["wood"][0]
    cd_1 = P["cedar"][1]
    cd_2 = P["cedar"][2]
    cd_3 = P["cedar"][3]
    cd_4 = P["cedar"][4]
    cd_5 = P["cedar"][5]
    cd_6 = P["cedar"][6]

    cx = 14.5
    top_cy = 11.5
    bot_cy = 24.5
    rx = 9.8
    ry = 4.5

    # --- 1. Cylindrical Sawara-Cedar Stave Body (x=5..24, y=11..28) ---
    for x in range(int(cx - rx), int(cx + rx) + 1):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(top_cy + ry * 0.25 * arc))
        y_bot = int(round(bot_cy + ry * 0.72 * arc))

        # Left-top cylindrical lighting across wooden staves
        if x in (int(cx - rx), int(cx + rx)):
            base_col = cd_out
        elif dx < -0.55:
            base_col = cd_4
        elif dx < -0.10:
            base_col = cd_6
        elif dx < 0.30:
            base_col = cd_5
        elif dx < 0.68:
            base_col = cd_3
        else:
            base_col = cd_2

        # Vertical cedar stave seam lines every 3-4px
        is_seam = (x in (8, 12, 16, 20))
        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                c.set(x, y, cd_out)
            elif is_seam and base_col != cd_out:
                c.set(x, y, cd_3 if dx < 0.2 else cd_1)
            else:
                c.set(x, y, base_col)

    # --- 2. Two Gleaming Hammered Copper Hoops (Taga) Following Cylinder Curve ---
    cp_out = P["brick"][1]
    cp_dk = P["brick"][3]
    cp_md = P["orange"][2]
    cp_lt = P["orange"][3]
    cp_hi = P["orange"][5]

    for hoop_base_y in (16.2, 21.8):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx = (x - cx) / rx
            if abs(dx) > 1.0:
                continue
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            hy = int(round(hoop_base_y + ry * 0.52 * arc))
            if x in (int(cx - rx), int(cx + rx)):
                col_top, col_bot = cd_out, cd_out
            elif dx < -0.55:
                col_top, col_bot = cp_lt, cp_md
            elif dx < 0.0:
                col_top, col_bot = cp_hi, cp_lt
            elif dx < 0.45:
                col_top, col_bot = cp_lt, cp_dk
            else:
                col_top, col_bot = cp_dk, cp_out
            c.set(x, hy, col_top)
            c.set(x, hy + 1, col_bot)

    # --- 3. Deep 3/4 Elliptical Cedar Rim & Fluffy Steaming White Rice Inside ---
    # Outer cedar tub rim (rx=9.8, ry=4.5 around top_cy=11.5 -> 9px tall ellipse!)
    c.fill_ellipse(cx, top_cy, rx, ry, cd_5)
    c.stroke_ellipse(cx, top_cy, rx, ry, cd_out)
    # Inner tub cavity
    c.fill_ellipse(cx, top_cy + 0.3, rx - 1.5, ry - 1.1, cd_2)

    # Plump fluffy mound of freshly steamed white rice filling the tub!
    rice_rx, rice_ry = rx - 1.8, ry - 1.2
    for y in range(int(top_cy - rice_ry - 1), int(top_cy + rice_ry + 2)):
        for x in range(int(cx - rice_rx - 1), int(cx + rice_rx + 2)):
            dx = (x - cx) / rice_rx
            dy = (y - (top_cy + 0.2)) / rice_ry
            if dx * dx + dy * dy <= 1.0:
                # Crisp rice-grain cluster shading (purest white on upper-left mound)
                if (x + y * 2) % 5 == 0:
                    rcol = P["coolwhite"][4]
                elif x + y < 25:
                    rcol = P["white"][6]
                elif x + y < 29:
                    rcol = P["white"][5]
                else:
                    rcol = P["coolwhite"][3]
                c.set(x, y, rcol)

    # Re-enforce front lower cedar rim lip in front of rice mound
    for x in range(int(cx - rx + 1), int(cx + rx)):
        dx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        ry_front = int(round(top_cy + ry * arc))
        c.set(x, ry_front, cd_out)
        c.set(x, ry_front - 1, cd_6 if dx < 0.25 else cd_4)

    # --- 4. Thick Round Cedar Lid Resting Half-Off to Upper-Right (cx=19.2, cy=8.8) ---
    lid_cx, lid_cy = 19.2, 8.8
    lid_rx, lid_ry = 8.4, 3.8

    # Cast shadow of shifted lid across right side of rice & rim
    for y in range(7, 15):
        for x in range(11, 25):
            dx = (x - (lid_cx - 1.2)) / lid_rx
            dy = (y - (lid_cy + 1.6)) / lid_ry
            if dx * dx + dy * dy <= 1.0:
                cur = c.get(x, y)
                if cur in (P["white"][6], P["white"][5], P["coolwhite"][4]):
                    c.set(x, y, P["coolwhite"][2])

    # Lid 2px vertical cedar skirt
    c.fill_ellipse(lid_cx, lid_cy + 1.3, lid_rx, lid_ry, cd_2)
    c.stroke_ellipse(lid_cx, lid_cy + 1.3, lid_rx, lid_ry, cd_out)

    # Lid 3/4 wooden top face
    for y in range(int(lid_cy - lid_ry - 1), int(lid_cy + lid_ry + 2)):
        for x in range(int(lid_cx - lid_rx - 1), int(lid_cx + lid_rx + 2)):
            dx = (x - lid_cx) / lid_rx
            dy = (y - lid_cy) / lid_ry
            if dx * dx + dy * dy <= 1.0:
                col = cd_6 if (x + y < 27) else (cd_5 if x < 22 else cd_4)
                if y == int(lid_cy) and x % 3 == 0:
                    col = cd_4
                c.set(x, y, col)
    c.stroke_ellipse(lid_cx, lid_cy, lid_rx, lid_ry, cd_out)

    # Wooden crossbar cleat handle across the half-off lid
    c.hline(14, 24, 9, cd_3)
    c.hline(14, 24, 8, cd_6)
    c.hline(15, 24, 10, cd_1)
    c.set(13, 8, cd_out)
    c.set(25, 8, cd_out)

    # --- 5. Iconic Wooden Shamoji Rice Paddle Resting Across Open Left Rice Mound ---
    # Wide rounded pale-hinoki scoop sitting on the steamed white rice (x=8..13, y=10..13)
    # with tapered wooden handle extending cleanly out to upper-left (x=2..8, y=7..10)!
    c.fill_ellipse(10.5, 11.5, 2.6, 1.7, P["cream"][4])
    c.fill_ellipse(10.3, 11.2, 2.2, 1.3, P["cream"][6])
    # A couple of white rice grains clinging to the paddle scoop
    c.set(11, 11, P["white"][6])
    c.set(10, 12, P["white"][6])
    # Shamoji wooden handle jutting over left rim
    handle_pts = [
        (8, 10, P["cream"][5]), (7, 10, P["cedar"][4]),
        (7, 9, P["cream"][6]), (6, 9, P["cream"][5]), (6, 10, cd_out),
        (5, 8, P["cream"][6]), (5, 9, P["cedar"][4]),
        (4, 8, P["cream"][5]), (3, 7, P["cream"][6]), (3, 8, cd_out),
        (2, 7, cd_out), (4, 7, cd_out),
    ]
    for hx, hy, hcol in handle_pts:
        c.set(hx, hy, hcol)

    # --- 6. Rising Delicate Wisps of Hot Steam Above Open Rice (y=2..7) ---
    steam_pts = [
        (9, 6, P["white"][6]), (8, 5, P["coolwhite"][4]), (9, 4, P["white"][5]), (8, 2, P["coolwhite"][3]),
        (12, 5, P["coolwhite"][4]), (13, 4, P["white"][6]), (12, 3, P["coolwhite"][3]),
    ]
    for sx, sy, scol in steam_pts:
        c.set(sx, sy, scol)

    # Small soft folded white cotton kitchen cloth (fukin) with indigo stitch beside base right
    c.fill_rect(23, 25, 27, 27, P["coolwhite"][2])
    c.fill_rect(23, 24, 27, 26, P["white"][5])
    c.hline(24, 26, 24, P["white"][6])
    c.hline(23, 27, 27, P["coolwhite"][1])
    c.set(22, 25, P["coolwhite"][3])
    c.set(22, 26, P["coolwhite"][1])
    c.set(28, 25, P["coolwhite"][2])
    c.set(28, 26, P["coolwhite"][1])
    c.hline(24, 26, 25, P["navy"][3])  # traditional aizome blue sashiko stripe on cloth!

    c.save("jp-j07-ohitsu-rice-tub")


# ==============================================================================
# 3. jp-j07-stone-sink-kitchen (48x32, 3x2, Class B)
# Rustic stone-tiled old kominka kitchen sink counter with brass wall tap,
# thick wooden cutting board, kitchen knife, green negi scallions and stoneware bowls.
# ==============================================================================
def gen_stone_sink_kitchen() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Contact shadow under stone sink cabinet
    c.fill_rect(3, 28, 45, 30, sh)
    c.hline(5, 43, 31, sh)

    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # --- 1. Low Tiled Backsplash Ledge at Back (x=3..44, y=4..9) ---
    # 3px 3/4 stone backsplash top cap (y=4..6) + retro mosaic tile face (y=7..8)
    c.stroke_rect(3, 4, 44, 9, st_out)
    c.hline(4, 43, 5, st_6)
    c.hline(4, 43, 6, st_5)
    for x in range(4, 44):
        tcol = P["tile"][5] if (x // 3) % 2 == 0 else P["tile"][4]
        c.set(x, 7, tcol)
        c.set(x, 8, P["tile"][3] if x % 3 == 0 else tcol)

    # --- 2. Deep 3/4 Stone & Mosaic-Tile Countertop Plane (x=3..44, y=8..18) ---
    # Strictly parallel vertical left/right outer edges x=3, x=44 (NO trapezoid/iso!)
    for y in range(8, 18):
        for x in range(3, 45):
            if x in (3, 44) or y == 8:
                c.set(x, y, st_out)
            else:
                # Subtle stone-tile grid texture on counter surround
                if (x - 4) % 4 == 0 or (y - 8) % 3 == 0:
                    col = st_4 if x < 34 else st_3
                else:
                    col = st_6 if (x + y < 38) else st_5
                c.set(x, y, col)

    # Crisp 1px front stone counter lip highlight (y=18) & overhang shadow (y=19)
    c.hline(4, 43, 18, st_6)
    c.hline(34, 43, 18, st_5)
    c.set(3, 18, st_out)
    c.set(44, 18, st_out)
    c.hline(4, 43, 19, st_1)
    c.set(3, 19, st_out)
    c.set(44, 19, st_out)

    # --- 3. Left Recessed Wet Stone-Tile Sink Basin (x=5..23, y=9..17) ---
    c.stroke_rect(5, 9, 23, 17, st_out)
    # Visible 3px inner rear & left tiled basin wall (3/4 recessed depth!)
    for bx in range(6, 23):
        mcol = P["tile"][4] if (bx // 2) % 2 == 0 else P["tile"][5]
        c.set(bx, 10, P["tile"][2])
        c.set(bx, 11, mcol)
        c.set(bx, 12, P["tile"][3])
    c.vline(6, 10, 16, P["tile"][3])
    c.vline(22, 10, 16, P["tile"][1])

    # Wet dark-slate basin floor (x=7..21, y=13..16) with shimmering water puddle & drain
    for by in range(13, 17):
        for bx in range(7, 22):
            wcol = P["pavement"][2] if (bx + by) % 3 != 0 else P["pavement"][3]
            c.set(bx, by, wcol)
    # Shallow water puddle ripples around drain & faucet drip
    c.hline(9, 14, 14, P["glass"][3])
    c.hline(10, 13, 15, P["glass"][4])
    c.set(11, 14, P["glass"][6])  # bright water ripple glint!
    c.set(9, 15, P["kuro"][0])    # round brass/iron drain hole

    # Two Glazed Ceramic Stoneware Bowls inside right side of sink basin (x=15..21, y=12..16)
    # Bowl 1 (larger blue-rimmed ceramic chawan/donburi at x=15..20, y=12..16)
    c.fill_rect(15, 13, 20, 15, P["tile"][4])
    c.hline(16, 19, 12, P["white"][6])
    c.hline(16, 19, 13, P["coolwhite"][4])
    c.hline(16, 19, 14, P["tile"][5])
    c.hline(16, 19, 16, P["kuro"][1])
    # Tiny stacked terracotta-brown stoneware dish peeking beside it (x=18..21, y=11..13)
    c.hline(18, 21, 11, P["cha"][5])
    c.hline(18, 21, 12, P["cha"][3])

    # --- 4. Vintage Brass Wall Faucet (Jaguchi) Above Sink Basin (x=10..14, y=2..12) ---
    br_dk = P["yellow"][1]
    br_md = P["yellow"][3]
    br_lt = P["yellow"][4]
    br_hi = P["yellow"][5]

    # Wall escutcheon flange at (11..13, 6..7)
    c.fill_rect(11, 6, 13, 7, br_md)
    # Brass T-bar cross valve handle at top (x=10..14, y=3)
    c.hline(10, 14, 3, br_hi)
    c.set(12, 2, br_lt)
    c.vline(12, 3, 6, br_lt)
    # Curved brass downward spout (x=11..12, y=7..9)
    c.set(12, 7, br_hi)
    c.set(11, 8, br_lt)
    c.set(12, 8, br_dk)
    c.set(11, 9, br_md)
    # Falling crystal water droplet at (11, 11..12)!
    c.set(11, 11, P["glass"][6])
    c.set(11, 12, P["glass"][5])

    # --- 5. Right Prep Counter: Thick Wooden Cutting Board, Kitchen Knife & Green Negi ---
    # Thick Hinoki Cutting Board (Manaita, x=25..42, y=9..16)
    cb_out = P["wood"][1]
    c.hline(25, 42, 17, st_2)  # board shadow on stone counter
    c.fill_rect(25, 9, 42, 15, P["cedar"][5])
    c.hline(26, 41, 10, P["cedar"][6])
    c.hline(26, 41, 13, P["cedar"][6])
    c.hline(25, 42, 15, P["cream"][5])  # crisp 1px front bevel of thick board
    c.hline(25, 42, 16, P["cedar"][3])  # 1px thick wooden board front edge
    c.stroke_rect(25, 9, 42, 16, cb_out)
    # Subtle wood grain on cutting board
    c.hline(26, 41, 9, cb_out)
    c.hline(26, 41, 15, P["cream"][5])
    c.hline(26, 41, 16, P["cedar"][2])

    # Fresh Japanese Green Negi Scallions Across Upper Cutting Board (x=27..41, y=10..12)
    # Crisp white lower stalks (x=27..33) + vibrant forked green tops (x=34..41)
    c.hline(27, 33, 11, P["white"][6])
    c.hline(28, 33, 12, P["coolwhite"][4])
    c.hline(34, 40, 10, P["foliage"][5])
    c.hline(34, 41, 11, P["green"][3])
    c.hline(34, 39, 12, P["foliage"][3])
    # Chopped green scallion rings near left of stalk!
    c.set(27, 13, P["green"][4])
    c.set(29, 12, P["green"][4])

    # Japanese Nakiri / Santoku Kitchen Knife Resting on Lower Board (x=27..38, y=13..15)
    # Wide rectangular gleaming steel blade (x=28..34, y=13..15)
    c.fill_rect(28, 13, 33, 14, P["steel"][5])
    c.hline(28, 33, 13, P["steel"][3])   # spine
    c.hline(28, 33, 14, P["white"][6])   # razor bevel gleam!
    # Dark magnolia/chestnut wooden handle with black ferrule (x=34..39, y=13..14)
    c.set(34, 13, P["kuro"][0])
    c.set(34, 14, P["kuro"][1])
    c.hline(35, 39, 13, P["darkwood"][4])
    c.hline(35, 39, 14, P["darkwood"][2])

    # --- 6. Front Rustic Stone Apron & Open Timber Under-Sink Shelf (x=3..44, y=20..28) ---
    # Dressed grey stone masonry apron band (y=20..22)
    for y in range(20, 23):
        for x in range(4, 44):
            if y == 22:
                c.set(x, y, st_out)
            elif x in (13, 24, 34):
                c.set(x, y, st_2)
            else:
                c.set(x, y, st_4 if (x < 28 and y == 20) else st_3)
        c.set(3, y, st_out)
        c.set(44, y, st_out)

    # Left, center, and right stone/timber support piers + open recessed under-counter bay (y=23..28)
    c.fill_rect(4, 23, 43, 27, P["kuro"][0])
    # Slatted wooden bottom rack inside bay (y=26..27)
    for x in range(8, 40):
        c.set(x, 27, P["wood"][2] if x % 2 == 0 else P["darkwood"][1])
    # Small galvanized steel washbasin & wooden bucket stored underneath!
    c.fill_rect(10, 24, 17, 26, P["steel"][3])
    c.hline(10, 17, 24, P["steel"][5])
    c.fill_rect(29, 23, 35, 26, P["cedar"][3])
    c.hline(29, 35, 25, P["orange"][3])  # tiny copper hoop on under-sink bucket!

    # Sturdy stone corner & center piers (x=3..7, x=22..25, x=40..44, y=23..28)
    for px1, px2 in ((3, 7), (22, 25), (40, 44)):
        for py in range(23, 29):
            for px in range(px1, px2 + 1):
                if px in (px1, px2) or py == 28:
                    c.set(px, py, st_out)
                elif px == px1 + 1:
                    c.set(px, py, st_4)
                else:
                    c.set(px, py, st_2)

    c.save("jp-j07-stone-sink-kitchen")


# ==============================================================================
# 4. jp-j07-tsukemono-barrel (32x32, 2x2, Class B)
# Wooden tsukemono pickle barrel bound with bamboo hoops, wooden drop-lid
# weighed down by two smooth round river pressing stones.
# ==============================================================================
def gen_tsukemono_barrel() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Ground contact shadow beneath wide pickle barrel
    c.fill_ellipse(15.5, 28.0, 12.2, 2.8, sh)

    wd_out = P["wood"][0]
    wd_1 = P["wood"][2]
    wd_2 = P["wood"][3]
    wd_3 = P["cedar"][3]
    wd_4 = P["cedar"][4]
    wd_5 = P["cedar"][5]
    wd_6 = P["cedar"][6]

    cx = 15.5
    top_cy = 11.0
    bot_cy = 25.0
    rx = 11.2
    ry = 4.8

    # --- 1. Wide Cedar Stave Tsukemono Barrel Cylinder (x=4..27, y=11..28) ---
    for x in range(int(cx - rx), int(cx + rx) + 1):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(top_cy + ry * 0.20 * arc))
        y_bot = int(round(bot_cy + ry * 0.68 * arc))

        if x in (int(cx - rx), int(cx + rx)):
            bcol = wd_out
        elif dx < -0.58:
            bcol = wd_3
        elif dx < -0.12:
            bcol = wd_5
        elif dx < 0.28:
            bcol = wd_4
        elif dx < 0.68:
            bcol = wd_2
        else:
            bcol = wd_1

        is_stave = (x in (7, 10, 14, 18, 21, 24))
        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                c.set(x, y, wd_out)
            elif is_stave and bcol != wd_out:
                c.set(x, y, wd_2 if dx < 0.2 else P["wood"][1])
            else:
                c.set(x, y, bcol)

    # --- 2. Two Braided Bamboo Hoops (Take-Taga) Curving Around Barrel ---
    bm_out = P["moss"][0]
    bm_dk = P["moss"][2]
    bm_md = P["moss"][3]
    bm_lt = P["moss"][4]
    bm_hi = P["straw"][4]

    for hoop_y in (16.5, 22.0):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx = (x - cx) / rx
            if abs(dx) > 1.0:
                continue
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            hy = int(round(hoop_y + ry * 0.50 * arc))
            if x in (int(cx - rx), int(cx + rx)):
                c1, c2 = wd_out, wd_out
            else:
                # Diagonal braided split-bamboo twist highlight!
                twist = ((x + int(hoop_y)) % 3 == 0)
                if dx < -0.5:
                    c1 = bm_lt if twist else bm_md
                    c2 = bm_dk
                elif dx < 0.2:
                    c1 = bm_hi if twist else bm_lt
                    c2 = bm_md
                elif dx < 0.65:
                    c1 = bm_md if twist else bm_dk
                    c2 = bm_out
                else:
                    c1, c2 = bm_dk, bm_out
            c.set(x, hy, c1)
            c.set(x, hy + 1, c2)

    # --- 3. Deep 3/4 Elliptical Barrel Rim & Sunken Wooden Drop-Lid (Otoshibuta) ---
    # Outer stave rim (10px tall 3/4 ellipse y=6..16)
    c.fill_ellipse(cx, top_cy, rx, ry, wd_5)
    c.stroke_ellipse(cx, top_cy, rx, ry, wd_out)

    # Inner dark barrel wall visible at back of opening (2px recessed step!)
    c.fill_ellipse(cx, top_cy + 0.4, rx - 1.3, ry - 0.9, wd_1)
    c.hline(8, 22, 8, wd_2)

    # Golden turmeric/nuka pickle brine peeking in narrow gap around sunken drop-lid!
    c.fill_ellipse(cx, top_cy + 1.1, rx - 1.6, ry - 1.2, P["yellow"][2])

    # Sunken round planked wooden drop-lid (otoshibuta) inside barrel
    lid_cy = top_cy + 1.2
    lid_rx, lid_ry = rx - 2.2, ry - 1.5
    for y in range(int(lid_cy - lid_ry - 1), int(lid_cy + lid_ry + 2)):
        for x in range(int(cx - lid_rx - 1), int(cx + lid_rx + 2)):
            dx = (x - cx) / lid_rx
            dy = (y - lid_cy) / lid_ry
            if dx * dx + dy * dy <= 1.0:
                col = wd_5 if (x + y < 28) else wd_4
                if y == int(lid_cy):
                    col = wd_2  # horizontal plank seam across drop-lid
                c.set(x, y, col)
    c.stroke_ellipse(cx, lid_cy, lid_rx, lid_ry, wd_1)

    # --- 4. Two Smooth Heavy Round River Pressing Stones (Tsukemono-Ishi) on Lid ---
    # Contact shadows of stones on drop-lid
    c.fill_ellipse(12.5, 11.2, 4.4, 2.0, wd_out)
    c.fill_ellipse(20.0, 11.8, 3.6, 1.7, wd_out)

    # Stone 1 (Left larger blue-grey smooth river boulder, cx=12.0, cy=8.8, rx=4.4, ry=3.0)
    for y in range(5, 13):
        for x in range(7, 18):
            dx = (x - 12.0) / 4.4
            dy = (y - 8.8) / 3.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.76:
                    scol = P["ibushi"][1]
                elif dx + dy < -0.45:
                    scol = P["ibushi"][6]
                elif dx + dy < 0.05:
                    scol = P["ibushi"][5]
                elif dx + dy < 0.55:
                    scol = P["ibushi"][4]
                else:
                    scol = P["ibushi"][2]
                c.set(x, y, scol)
    c.set(10, 7, P["ibushi"][7])  # crisp smooth river-cobble gleam!

    # Stone 2 (Right medium warm-grey granite river stone, cx=19.8, cy=9.8, rx=3.5, ry=2.5)
    for y in range(7, 14):
        for x in range(16, 24):
            dx = (x - 19.8) / 3.5
            dy = (y - 9.8) / 2.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    scol = P["stone"][1]
                elif dx + dy < -0.40:
                    scol = P["stone"][6]
                elif dx + dy < 0.15:
                    scol = P["stone"][5]
                elif dx + dy < 0.55:
                    scol = P["stone"][4]
                else:
                    scol = P["stone"][2]
                c.set(x, y, scol)
    c.set(18, 8, P["white"][5])

    # Re-enforce front barrel rim lip cleanly overlapping bottom of sunken cavity
    for x in range(int(cx - rx + 1), int(cx + rx)):
        dx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        ry_front = int(round(top_cy + ry * arc))
        c.set(x, ry_front, wd_out)
        c.set(x, ry_front - 1, wd_6 if dx < 0.25 else wd_4)

    c.save("jp-j07-tsukemono-barrel")


# ==============================================================================
# 5. jp-j07-miso-crocks-row (48x32, 3x2, Class B)
# Low timber shelf holding three brown glazed stoneware miso and soy-sauce
# crocks tied with white cloth covers and straw twine.
# ==============================================================================
def gen_miso_crocks_row() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under low timber bench shelf
    c.fill_rect(3, 28, 45, 30, sh)

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]
    w_top = P["cedar"][5]

    # --- 1. Low Sturdy Timber Bench Shelf (x=2..45, y=19..29) ---
    # Rear depth-offset shadow legs
    for rlx in (6, 23, 40):
        c.fill_rect(rlx, 25, rlx + 1, 28, P["darkwood"][1])
    # Lower horizontal stretcher rail beneath bench (x=5..42, y=26..27)
    c.hline(5, 42, 26, w_md)
    c.hline(5, 42, 27, w_out)

    # 6px 3/4 rectangular wooden plank shelf top (y=19..24: 4px plane + 1px bevel + 1px overhang)
    _draw_wood_top_plane(c, 2, 19, 45, 24, w_out, w_dk, w_lt, w_hi, w_top, P["darkwood"][1])

    # Front wooden apron rail (y=25) & three sturdy block feet (x=3..6, 22..25, 41..44, y=25..29)
    c.hline(3, 44, 25, w_dk)
    c.set(2, 25, w_out)
    c.set(45, 25, w_out)
    for lx in (3, 22, 41):
        c.fill_rect(lx, 25, lx + 3, 28, w_md)
        c.vline(lx, 25, 29, w_out)
        c.vline(lx + 3, 25, 29, w_out)
        c.vline(lx + 1, 25, 28, w_lt)
        c.hline(lx, lx + 3, 29, w_out)

    # --- 2. Three Brown-Glazed Stoneware Miso & Soy Crocks (Kame) with Cloth Covers ---
    def draw_crock(
        cx: int,
        top_y: int,
        rx: int,
        glaze: list[RGBA],
        cloth: list[RGBA],
        red_seal_left: bool,
    ) -> None:
        bot_y = 22
        # Contact shadow on wooden shelf top
        c.fill_ellipse(cx + 0.5, bot_y + 0.3, rx - 0.3, 1.6, P["darkwood"][1])

        # Plump glazed ceramic crock body (top_y+5 .. bot_y)
        neck_y = top_y + 5
        for y in range(neck_y, bot_y + 1):
            t = (y - neck_y) / max(1, bot_y - neck_y)
            # Classic swelling kame jar profile: narrow neck -> wide shoulder -> tapered foot
            bulge = math.sin(t * math.pi * 0.88)
            row_rx = int(round((rx - 1.5) + 1.8 * bulge))
            for x in range(cx - row_rx, cx + row_rx + 1):
                dx = (x - cx) / max(row_rx, 1)
                if x in (cx - row_rx, cx + row_rx) or y == bot_y:
                    col = glaze[0]
                elif dx < -0.52:
                    col = glaze[3]
                elif dx < -0.10:
                    # Glossy ceramic specular highlight on upper-left shoulder!
                    col = glaze[5] if (0.15 <= t <= 0.48) else glaze[4]
                elif dx < 0.32:
                    col = glaze[3]
                elif dx < 0.68:
                    col = glaze[2]
                else:
                    col = glaze[1]
                c.set(x, y, col)

        # Bright wet-glaze ceramic pinpoint specular glint on shoulder
        c.set(cx - 2, neck_y + 3, P["cream"][6])
        c.set(cx - 2, neck_y + 4, glaze[5])

        # Draped White/Kinari Cloth Cover Over Mouth & Scalloped Pleated Skirt!
        # 3/4 Elliptical cloth top cap (top_y .. top_y+4 -> 5px deep elliptical top!)
        cap_cy = top_y + 2.0
        cap_rx = rx - 1.2
        cap_ry = 2.2
        c.fill_ellipse(cx, cap_cy, cap_rx, cap_ry, cloth[3])
        c.fill_ellipse(cx - 0.6, cap_cy - 0.3, cap_rx - 1.2, cap_ry - 0.7, cloth[4])
        c.stroke_ellipse(cx, cap_cy, cap_rx, cap_ry, cloth[0])

        # Pleated cloth skirt hanging down around crock neck (top_y+3 .. top_y+7)
        skirt_rx = rx - 0.6
        for sy in range(top_y + 3, top_y + 8):
            for sx in range(cx - int(skirt_rx), cx + int(skirt_rx) + 1):
                # Ruffled scalloped cloth bottom edge at sy == top_y + 7
                if sy == top_y + 7 and (sx + cx) % 2 == 1:
                    continue
                if sx in (cx - int(skirt_rx), cx + int(skirt_rx)):
                    ccol = cloth[0]
                elif (sx - cx) % 2 == 0 and sy >= top_y + 5:
                    ccol = cloth[2] if sx < cx + 2 else cloth[1]
                else:
                    ccol = cloth[4] if sx < cx else cloth[3]
                c.set(sx, sy, ccol)

        # Braided Golden Straw Twine Cinched Tight Around Neck + Front Bow Knot!
        tw_y = top_y + 5
        c.hline(cx - int(skirt_rx) + 1, cx + int(skirt_rx) - 1, tw_y, P["straw"][3])
        c.hline(cx - int(skirt_rx) + 2, cx, tw_y, P["straw"][4])
        # Little straw twine bow tails hanging at front-center
        c.set(cx, tw_y, P["straw"][5])
        c.set(cx - 1, tw_y + 1, P["straw"][4])
        c.set(cx + 1, tw_y + 1, P["straw"][3])

        # Traditional Washi Paper Label Tag (hanko + brush calligraphy) pasted on crock belly
        ly1 = neck_y + 4
        c.fill_rect(cx - 2, ly1, cx + 1, ly1 + 3, P["cream"][6])
        c.vline(cx + 2, ly1, ly1 + 3, glaze[1])
        # Tiny vertical sumi-ink brush kanji strokes & vermilion seal dot
        c.set(cx - 1, ly1 + 1, P["kuro"][1])
        c.set(cx - 1, ly1 + 2, P["kuro"][2])
        seal_x = cx - 2 if red_seal_left else cx
        c.set(seal_x, ly1 + 2, P["red"][3])

    # Glaze ramps (6 tones each: outline, shadow, mid-dark, mid, light, highlight)
    glaze_mahogany = [P["cha"][0], P["cha"][1], P["cha"][2], P["cha"][3], P["cha"][4], P["cha"][6]]
    glaze_amber = [P["brick"][0], P["brick"][1], P["brick"][2], P["cha"][3], P["cha"][5], P["rooftile"][5]]
    glaze_kurocha = [P["darkwood"][0], P["darkwood"][1], P["darkwood"][2], P["darkwood"][4], P["cha"][3], P["cha"][5]]

    cloth_white = [P["white"][1], P["white"][3], P["white"][4], P["white"][5], P["white"][6]]
    cloth_kinari = [P["cream"][1], P["cream"][3], P["cream"][4], P["cream"][5], P["cream"][6]]

    # Three handcrafted stoneware crocks with slight natural height variation
    draw_crock(10, 5, 6, glaze_mahogany, cloth_white, red_seal_left=False)
    draw_crock(24, 3, 6, glaze_amber, cloth_white, red_seal_left=True)
    draw_crock(38, 6, 6, glaze_kurocha, cloth_kinari, red_seal_left=False)

    c.save("jp-j07-miso-crocks-row")


# ==============================================================================
# 6. jp-j07-drying-persimmon (48x32, 3x2, Class A)
# Horizontal bamboo pole under wooden eave beam strung with dozens of bright
# orange peeled hoshigaki persimmons hanging in neat vertical strings to dry.
# ==============================================================================
def gen_drying_persimmon() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_3 = P["darkwood"][3]
    dw_4 = P["darkwood"][4]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]

    # Ground contact shadows under side posts & dappled droplets under persimmon curtain
    c.fill_rect(2, 29, 8, 30, sh)
    c.fill_rect(39, 29, 45, 30, sh)
    for sx in (10, 15, 20, 25, 30, 35):
        c.hline(sx - 1, sx + 1, 30, sh)

    # --- 1. Class A Kominka Wooden Eave Beam Header (Nokigeta, x=2..45, y=1..8) ---
    # 6px 3/4 rectangular top plane (y=1..6) + 1px front bevel (y=7) + 1px eave shadow (y=8)
    _draw_wood_top_plane(c, 2, 1, 45, 8, dw_out, dw_2, dw_4, w_lt, w_hi, dw_1)

    # Protruding rafter tail ends (taruki) embedded along front of eave beam (y=6..8)
    for rx in (8, 16, 24, 32, 39):
        c.fill_rect(rx, 6, rx + 1, 7, P["cedar"][5])
        c.hline(rx, rx + 1, 8, dw_out)

    # --- 2. Left & Right Kominka Timber Eave Posts on Foundation Stones (y=8..29) ---
    for px1, px2 in ((3, 6), (41, 44)):
        for y in range(8, 28):
            c.set(px1, y, dw_out)
            c.set(px1 + 1, y, w_lt if y % 7 != 0 else dw_3)
            c.set(px1 + 2, y, dw_3)
            c.set(px2, y, dw_out)
        # Small granite foundation post-stone (tsuka-ishi, y=27..29)
        c.fill_rect(px1 - 1, 27, px2 + 1, 29, P["stone"][3])
        c.hline(px1 - 1, px2 + 1, 27, P["stone"][5])
        c.stroke_rect(px1 - 1, 27, px2 + 1, 29, P["stone"][0])

    # --- 3. Suspended Horizontal Green-Gold Bamboo Drying Pole (x=5..42, y=10..11) ---
    # Twisted straw rope suspension loops from eave beam at x=8 and x=39
    for lx in (8, 39):
        c.vline(lx, 8, 11, P["straw"][4])
        c.vline(lx + 1, 8, 11, P["straw"][2])

    for x in range(5, 43):
        if x in (5, 42):
            c.set(x, 10, P["moss"][1])
            c.set(x, 11, P["moss"][0])
        elif x % 7 == 0:
            # Segmented bamboo culm node rings
            c.set(x, 10, P["straw"][5])
            c.set(x, 11, P["moss"][2])
        else:
            c.set(x, 10, P["straw"][4] if x < 32 else P["moss"][4])
            c.set(x, 11, P["moss"][2])

    # --- 4. Seven Vertical Strings of Glowing Orange Hoshigaki Persimmons (25 fruits!) ---
    or_out = P["orange"][0]
    or_dk = P["red"][2]
    or_md = P["orange"][3]
    or_lt = P["orange"][4]
    or_hi = P["orange"][5]
    calyx = P["darkwood"][1]

    # (column_x, list_of_fruit_top_y, slight_sugar_bloom_indices)
    strings = [
        (10, [13, 18, 23], {2}),
        (15, [12, 17, 22, 26], {1}),
        (20, [13, 18, 23], set()),
        (24, [12, 17, 22, 26], {2}),
        (29, [13, 18, 23], {0}),
        (34, [12, 17, 22, 26], set()),
        (38, [13, 18, 23], {1}),
    ]

    for sx, ys, bloom_set in strings:
        # Knot on bamboo pole + vertical straw twine
        c.set(sx, 10, P["straw"][5])
        c.vline(sx, 11, ys[-1] + 2, P["straw"][3])

        for idx, fy in enumerate(ys):
            # Plump 4x3 / 3x3 oval peeled persimmon hanging from dark dried calyx
            c.hline(sx - 1, sx, fy, calyx)
            # Persimmon glowing flesh (fy+1 .. fy+2) + tapered bottom tip (fy+3)
            c.set(sx - 2, fy + 1, or_md)
            c.set(sx - 1, fy + 1, or_hi)
            c.set(sx, fy + 1, or_lt)
            c.set(sx + 1, fy + 1, or_dk)

            c.set(sx - 2, fy + 2, or_dk)
            c.set(sx - 1, fy + 2, P["cream"][5] if idx in bloom_set else or_lt)
            c.set(sx, fy + 2, or_md)
            c.set(sx + 1, fy + 2, or_out)

            if fy + 3 <= 29:
                c.set(sx - 1, fy + 3, or_md)
                c.set(sx, fy + 3, or_dk)

    c.save("jp-j07-drying-persimmon")


# ==============================================================================
# 7. jp-j07-hanging-daikon (48x32, 3x2, Class A)
# Rustic wooden drying rack hanging bundles of white daikon radishes with leafy
# green tops tied with straw rope for winter takuan.
# ==============================================================================
def gen_hanging_daikon() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    w_out = P["wood"][0]
    w_1 = P["wood"][1]
    w_2 = P["wood"][2]
    w_3 = P["wood"][3]
    w_4 = P["wood"][4]
    w_5 = P["cedar"][4]
    w_6 = P["cedar"][5]

    # Full floor contact shadow under freestanding drying rack & hanging radish shadow
    c.fill_rect(3, 28, 45, 30, sh)

    # --- 1. Freestanding Rustic Timber Rack Posts & 3/4 Foot Skids (y=8..29) ---
    for px in (5, 40):
        # 3/4 Front-to-back ground foot skid beam (rear end y=24..26 darker, front end y=27..29 brighter)
        c.fill_rect(px - 2, 24, px + 4, 26, w_2)
        c.stroke_rect(px - 2, 24, px + 4, 29, w_out)
        c.fill_rect(px - 1, 25, px + 3, 27, w_4)
        c.hline(px - 1, px + 3, 27, w_6)  # front skid 3/4 bevel
        c.hline(px - 1, px + 3, 28, w_2)
        # Diagonal brace strut at top corner
        if px == 5:
            c.line(8, 12, 12, 8, w_3)
            c.line(8, 13, 13, 8, w_out)
        else:
            c.line(39, 12, 35, 8, w_3)
            c.line(39, 13, 34, 8, w_out)
        # Vertical mortised upright timber post (x=px..px+3, y=8..27)
        for y in range(8, 28):
            c.set(px, y, w_out)
            c.set(px + 1, y, w_5 if y % 6 != 0 else w_4)
            c.set(px + 2, y, w_3)
            c.set(px + 3, y, w_out)

    # Secondary lower stabilizing horizontal bamboo tie-bar behind daikon tips (y=19..20)
    c.hline(9, 39, 19, P["straw"][3])
    c.hline(9, 39, 20, w_1)

    # --- 2. Class A Thick Rough-Hewn Timber Crossbar Header at Top (x=2..45, y=2..8) ---
    # 5px 3/4 top surface (y=2..6) + 1px front bevel (y=7) + 1px underside shadow (y=8)
    _draw_wood_top_plane(c, 2, 2, 45, 8, w_out, w_2, w_4, w_5, w_6, w_1)

    # --- 3. Four Well-Separated Plump Bundles of Winter Daikon Radishes Tied with Straw Rope ---
    bundle_xs = [12, 20, 28, 35]

    lf_0 = P["foliage"][0]
    lf_1 = P["foliage"][1]
    lf_2 = P["foliage"][2]
    lf_3 = P["foliage"][3]
    lf_4 = P["foliage"][4]
    lf_5 = P["foliage"][5]

    for idx, bx in enumerate(bundle_xs):
        len_adj = 1 if idx % 2 == 1 else 0

        # Thick braided golden straw rope (aranawa) slung over the top timber beam (y=2..11)!
        c.fill_rect(bx - 1, 2, bx + 1, 7, P["straw"][4])
        c.vline(bx - 1, 2, 7, P["straw"][5])
        c.vline(bx + 1, 2, 7, P["straw"][2])
        c.hline(bx - 2, bx + 2, 10, P["straw"][4])
        c.hline(bx - 2, bx + 2, 11, P["straw"][2])
        c.set(bx, 10, P["straw"][5])  # straw knot!

        # Lush leafy emerald daikon greens flaring above & below the straw tie (y=5..13)
        leaf_pixels = [
            (bx - 2, 6, lf_4), (bx - 1, 5, lf_5), (bx, 6, lf_3), (bx + 1, 5, lf_4), (bx + 2, 6, lf_2),
            (bx - 2, 7, lf_5), (bx + 2, 7, lf_3),
            (bx - 2, 8, lf_4), (bx - 1, 8, lf_3), (bx + 1, 8, lf_2), (bx + 2, 8, lf_1),
            (bx - 2, 9, lf_3), (bx - 1, 9, lf_4), (bx, 9, lf_2), (bx + 1, 9, lf_3), (bx + 2, 9, lf_0),
            (bx - 2, 12, lf_4), (bx - 1, 12, lf_5), (bx, 12, lf_2), (bx + 1, 12, lf_3), (bx + 2, 12, lf_1),
            (bx - 1, 13, lf_4), (bx + 1, 13, lf_2),
        ]
        for lx, ly, lcol in leaf_pixels:
            c.set(lx, ly, lcol)

        # Pair of plump sun-drying white daikon radish roots hanging side-by-side!
        # Rear-right radish (bx+1..bx+2, y=13..23+len_adj) shaded cooler so front radish pops
        for ry in range(13, 23 + len_adj):
            c.set(bx + 1, ry, P["coolwhite"][4] if ry < 19 else P["cream"][4])
            c.set(bx + 2, ry, P["coolwhite"][2])
        c.set(bx + 2, 23 + len_adj, P["cream"][3])

        # Front-left plump creamy-white daikon root (bx-2..bx, y=13..25+len_adj)
        for ry in range(13, 25 + len_adj):
            if ry == 13:
                c.set(bx - 2, ry, P["green"][4])
                c.set(bx - 1, ry, P["midori"][6])
                c.set(bx, ry, P["midori"][4])
            elif ry >= 23 + len_adj:
                off = 1 if ry == 24 + len_adj else 0
                c.set(bx - 2 + off, ry, P["cream"][5])
                c.set(bx - 1 + off, ry, P["cream"][3])
            else:
                c.set(bx - 2, ry, P["white"][6])
                c.set(bx - 1, ry, P["white"][5] if ry % 4 != 0 else P["cream"][6])
                c.set(bx, ry, P["coolwhite"][3])

        c.set(bx - 1, 25 + len_adj, P["cream"][4])

    c.save("jp-j07-hanging-daikon")

# ==============================================================================
# 8. jp-j07-rice-straw-bale (32x32, 2x2, Class B)
# Three traditional cylindrical woven golden straw rice bales (kome-dawara)
# stacked in a 2-over-1 pyramid tied neatly with straw bands.
# ==============================================================================
def gen_rice_straw_bale() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under twin bottom cylindrical rice bales
    c.fill_rect(2, 27, 30, 29, sh)
    c.hline(4, 28, 30, sh)

    st_0 = P["straw"][0]
    st_1 = P["straw"][1]
    st_2 = P["straw"][2]
    st_3 = P["straw"][3]
    st_4 = P["straw"][4]
    st_5 = P["straw"][5]
    gd_hi = P["cream"][5]
    rp_dk = P["wood"][1]
    rp_md = P["wood"][3]
    rp_lt = P["cedar"][4]
    rp_hi = P["yellow"][4]

    def draw_tawara(x1: int, y1: int, x2: int, y2: int) -> None:
        """
        Draws one plump horizontal cylindrical woven golden-straw kome-dawara
        rice bale (14px wide x 11px tall) in 3/4 view with rounded barrel ends,
        circular braided sandawara end-cap on left, and 3 curved binding ropes.
        """
        rope_xs = (x1 + 4, (x1 + x2) // 2 + 1, x2 - 3)
        cy = (y1 + y2) / 2.0

        for x in range(x1, x2 + 1):
            is_far_left = (x == x1)
            is_far_right = (x == x2)
            is_near_end = (x in (x1 + 1, x2 - 1))
            is_rope = (x in rope_xs)

            # Rounded cylindrical barrel ends (2px inset at extreme ends, 1px at inner ends & ropes)
            if is_far_left or is_far_right:
                yt, yb = y1 + 2, y2 - 2
            elif is_near_end:
                yt, yb = y1 + 1, y2 - 1
            elif is_rope:
                yt, yb = y1 + 1, y2
            else:
                yt, yb = y1, y2

            for y in range(yt, yb + 1):
                dy = (y - y1) / max(1, y2 - y1)
                if y in (yt, yb) or is_far_left or is_far_right:
                    c.set(x, y, st_0)
                elif x in (x1 + 1, x1 + 2):
                    # Circular woven sandawara end-cap disc on left face of cylinder!
                    dist_c = abs(y - cy)
                    if x == x1 + 2 and 1.2 < dist_c < 3.6:
                        c.set(x, y, rp_md)  # circular rim cord of end-cap
                    elif dist_c < 1.0:
                        c.set(x, y, gd_hi)  # central star knot of sandawara!
                    else:
                        c.set(x, y, st_4 if y < cy else st_2)
                elif is_rope:
                    # Curved straw binding band wrapping around cylinder
                    if dy < 0.30:
                        rcol = rp_hi
                    elif dy < 0.62:
                        rcol = rp_lt
                    else:
                        rcol = rp_dk
                    c.set(x, y, rcol)
                else:
                    # Smooth horizontal woven straw cylinder shading (sunlit 3/4 top + shaded belly)
                    rib = ((y - y1) % 2 == 0 and (x % 2 == 0))
                    if dy < 0.24:
                        col = gd_hi if not rib else st_5
                    elif dy < 0.50:
                        col = st_5 if not rib else st_4
                    elif dy < 0.76:
                        col = st_3 if not rib else st_4
                    else:
                        col = st_2 if not rib else st_1
                    c.set(x, y, col)

            # Little knotted straw ears atop the 3 binding ropes
            if is_rope:
                c.set(x, y1, rp_hi)

    # --- 1. Bottom Row: Twin Horizontal Kome-Dawara Bales (14x11px each, y=17..27) ---
    draw_tawara(2, 17, 15, 27)
    draw_tawara(16, 17, 29, 27)

    # Deep saddle contact shadow cast by upper bale across both lower bales (x=8..23, y=18..20)
    for sx in range(8, 24):
        for sy in (18, 19, 20):
            cur = c.get(sx, sy)
            if cur[3] == 255 and cur != st_0:
                c.set(sx, sy, st_1 if sy == 20 else st_0)

    # --- 2. Top Tier: Third Kome-Dawara Bale Centered in Pyramid Saddle (x=9..22, y=8..18) ---
    draw_tawara(9, 8, 22, 18)

    c.save("jp-j07-rice-straw-bale")


# ==============================================================================
# 9. jp-j07-charcoal-sack-pile (32x32, 2x2, Class B)
# Woven straw charcoal sack open at top revealing dark black charcoal sticks
# beside a neat stack of split kitchen firewood logs.
# ==============================================================================
def gen_charcoal_sack_pile() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow beneath charcoal bale & stacked firewood
    c.fill_rect(2, 27, 30, 29, sh)
    c.hline(4, 27, 30, sh)

    # --- 1. Left: Standing Woven Straw Charcoal Sack (Sumi-Dawara, x=3..16, y=5..28) ---
    sk_out = P["soil"][0]
    sk_1 = P["straw"][1]
    sk_2 = P["straw"][2]
    sk_3 = P["straw"][3]
    sk_4 = P["straw"][4]
    sk_5 = P["straw"][5]

    cx = 9.5
    rx = 6.5
    for y in range(10, 29):
        pinch = 1 if y in (16, 22, 28) else 0
        for x in range(3 + pinch, 17 - pinch):
            dx = (x - cx) / rx
            if x in (3 + pinch, 16 - pinch) or y == 28:
                c.set(x, y, sk_out)
            elif y in (16, 22):
                c.set(x, y, P["wood"][4] if dx < 0.1 else P["wood"][2])
            else:
                weave = ((x * 3 + y) % 4 == 0)
                if dx < -0.45:
                    col = sk_3 if not weave else sk_2
                elif dx < 0.15:
                    col = sk_4 if not weave else sk_3
                elif dx < 0.55:
                    col = sk_2 if not weave else sk_1
                else:
                    col = sk_1
                if x in (6, 9, 12, 14) and y % 2 == 0 and col != sk_1:
                    col = sk_5 if dx < 0.0 else sk_2
                c.set(x, y, col)

    # Deep 3/4 Open Rolled Straw Collar at Top of Sack (x=3..16, y=6..13)
    c.fill_ellipse(9.5, 9.8, 6.8, 3.5, sk_4)
    c.stroke_ellipse(9.5, 9.8, 6.8, 3.5, sk_out)
    c.fill_ellipse(9.5, 9.6, 5.2, 2.4, P["kuro"][0])

    # Standing Glossy Anthracite Binchotan Charcoal Sticks Jutting Out of Open Mouth
    ch_0 = P["kuro"][0]
    ch_1 = P["kuro"][1]
    ch_3 = P["kuro"][3]
    ch_4 = P["kuro"][4]
    ch_hi = P["steel"][4]

    charcoal_sticks = [
        (5, 5, 10),
        (8, 4, 11),
        (11, 5, 11),
        (7, 7, 11),
        (10, 7, 11),
    ]
    for sx, ty, by in charcoal_sticks:
        for cy_i in range(ty, by + 1):
            if cy_i == ty:
                c.set(sx, cy_i, ch_hi)
                c.set(sx + 1, cy_i, ch_4)
            else:
                c.set(sx, cy_i, ch_3 if cy_i % 3 != 0 else ch_4)
                c.set(sx + 1, cy_i, ch_1)
                c.set(sx + 2, cy_i, ch_0)

    c.hline(5, 14, 12, sk_5)
    c.hline(10, 14, 12, sk_3)
    c.hline(5, 14, 13, sk_out)
    c.set(3, 8, sk_4)
    c.set(16, 8, sk_3)

    # --- 2. Right: Organic 3/4 Pyramid Stack of Split Kitchen Firewood Logs (Maki, x=17..29, y=13..28) ---
    bk_out = P["darkwood"][0]
    bk_dk = P["darkwood"][2]
    bk_md = P["wood"][2]
    bk_lt = P["wood"][4]
    hw_md = P["cedar"][4]
    hw_lt = P["cedar"][5]
    hw_hi = P["cream"][5]

    def draw_split_log(fx: int, fy: int, show_top_len: int) -> None:
        """
        Draws an organic split half-round firewood log in 3/4 perspective:
          - Receding 3/4 cylindrical bark/split-wood top surface extending up-back by show_top_len px
          - Rounded arch / wedge bright pale-amber cut heartwood end-grain face at front (5px wide x 4px tall)
        """
        if show_top_len > 0:
            for dy in range(1, show_top_len + 1):
                y_t = fy - dy
                c.set(fx, y_t, bk_out)
                c.set(fx + 1, y_t, bk_lt if dy < show_top_len else bk_out)
                c.set(fx + 2, y_t, hw_md if dy < show_top_len else bk_out)  # split wood grain streak
                c.set(fx + 3, y_t, bk_md if dy < show_top_len else bk_out)
                c.set(fx + 4, y_t, bk_out)

        # Organic arched half-round split-log front face (corners clipped so it's round, NOT a square crate!)
        # Top arch row (fy)
        c.hline(fx + 1, fx + 3, fy, bk_dk)
        # Upper heartwood row (fy + 1)
        c.set(fx, fy + 1, bk_out)
        c.set(fx + 1, fy + 1, hw_hi)
        c.set(fx + 2, fy + 1, hw_hi)
        c.set(fx + 3, fy + 1, hw_lt)
        c.set(fx + 4, fy + 1, bk_out)
        # Lower heartwood row (fy + 2)
        c.set(fx, fy + 2, bk_out)
        c.set(fx + 1, fy + 2, hw_lt)
        c.set(fx + 2, fy + 2, hw_md)
        c.set(fx + 3, fy + 2, P["cedar"][3])
        c.set(fx + 4, fy + 2, bk_out)
        # Bottom bark edge (fy + 3)
        c.hline(fx + 1, fx + 3, fy + 3, bk_out)

    # Bottom row of 3 organic split logs (x=16, 21, 25 at y=25)
    draw_split_log(16, 25, show_top_len=0)
    draw_split_log(20, 25, show_top_len=0)
    draw_split_log(25, 25, show_top_len=4)
    # Second row of 3 logs nestled in valleys (x=17, 21, 24 at y=22)
    draw_split_log(17, 22, show_top_len=0)
    draw_split_log(21, 22, show_top_len=3)
    draw_split_log(24, 22, show_top_len=4)
    # Third row of 2 logs (x=18, 22 at y=19) showing 3/4 receding bark cylinders!
    draw_split_log(18, 19, show_top_len=4)
    draw_split_log(22, 19, show_top_len=5)
    # Apex split log on top (x=20 at y=16) showing full 5px 3/4 receding log body!
    draw_split_log(20, 16, show_top_len=5)

    # Stray fallen black binchotan charcoal stick in front center (x=12..16, y=27..28)
    c.hline(12, 15, 27, ch_3)
    c.set(12, 27, ch_hi)
    c.hline(12, 15, 28, ch_0)

    c.save("jp-j07-charcoal-sack-pile")


# ==============================================================================
# 10. jp-j07-kitchen-noren-indigo (48x32, 3x2, Class A)
# Traditional 3-panel indigo dyed cotton noren doorway curtain hanging from
# bamboo rod with white wave/crest motif and wooden lintel frame.
# Open walkthrough underneath, NO people.
# ==============================================================================
def gen_kitchen_noren_indigo() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_3 = P["darkwood"][3]
    dw_4 = P["darkwood"][4]
    w_lt = P["wood"][4]
    w_hi = P["wood"][5]

    # Contact shadows ONLY under left & right doorway posts — center walkthrough is 100% clear!
    c.fill_rect(3, 29, 10, 30, sh)
    c.fill_rect(37, 29, 44, 30, sh)

    # --- 1. Class A Heavy Wooden Doorway Lintel Beam (Kamoi, x=3..44, y=1..8) ---
    # 6px 3/4 rectangular top plane (y=1..6) + 1px front bevel (y=7) + 1px overhang shadow (y=8)
    _draw_wood_top_plane(c, 3, 1, 44, 8, dw_out, dw_2, dw_4, w_lt, w_hi, dw_1)

    # --- 2. Left & Right Kominka Doorway Jamb Pillars (Hashira, x=4..8 and x=39..43, y=8..30) ---
    for px1, px2 in ((4, 8), (39, 43)):
        for y in range(8, 28):
            c.set(px1, y, dw_out)
            c.set(px1 + 1, y, w_lt if y % 6 != 0 else dw_4)
            c.set(px1 + 2, y, dw_4 if y < 22 else dw_3)
            c.set(px1 + 3, y, dw_2)
            c.set(px2, y, dw_out)
        # Small granite base plinth stones (x=px1..px2, y=28..30)
        c.fill_rect(px1, 28, px2, 29, P["stone"][3])
        c.hline(px1 + 1, px2 - 1, 28, P["stone"][5])
        c.stroke_rect(px1, 28, px2, 30, P["stone"][0])

    # --- 3. Bamboo Noren Hanging Rod & Wall Brackets (x=9..38, y=9..10) ---
    # Wooden hook brackets inside doorway jambs
    c.fill_rect(9, 9, 10, 10, w_lt)
    c.fill_rect(37, 9, 38, 10, dw_3)
    # Bamboo rod across top of opening
    c.hline(9, 38, 9, P["straw"][4])
    c.hline(9, 38, 10, P["straw"][2])

    # --- 4. Three-Panel Aizome Indigo Cotton Noren Curtain (y=9..22, open walkthrough y=23..31!) ---
    nv_0 = P["navy"][0]
    nv_1 = P["navy"][1]
    nv_2 = P["navy"][2]
    nv_3 = P["navy"][3]
    nv_4 = P["navy"][4]
    wh_hi = P["white"][6]
    wh_md = P["white"][5]
    wh_sh = P["coolwhite"][3]

    panels = [
        (10, 18),  # Left panel (9px wide)
        (20, 27),  # Center panel (8px wide)
        (29, 37),  # Right panel (9px wide)
    ]

    for p_idx, (px1, px2) in enumerate(panels):
        # Top rod-loop tabs wrapping over bamboo rod at y=9..10
        for lx in range(px1 + 1, px2, 2):
            c.set(lx, 9, nv_4)
            c.set(lx, 10, nv_2)

        # Draped indigo cotton panel body (y=11..22)
        for y in range(11, 23):
            for x in range(px1, px2 + 1):
                if x in (px1, px2) or y == 22:
                    col = nv_0 if x == px2 or y == 22 else nv_1
                else:
                    # Gentle vertical woven cotton drape folds
                    fold = (x - px1) % 4
                    if y == 11:
                        col = nv_4
                    elif fold in (1, 2) and y < 20:
                        col = nv_3 if (x + p_idx) < 30 else nv_2
                    else:
                        col = nv_2 if y < 19 else nv_1
                c.set(x, y, col)

    # --- 5. Crisp Shironuki White-Dyed Crest (Center Panel) & Seigaiha Rolling Wave Border ---
    # Center panel (x=20..27): Traditional round white Japanese crest (Maru-ni-Igeta well-crib kitchen crest!)
    # Circle ring around (cx=23.5, cy=14.5)
    crest_white = [
        (22, 12), (23, 12), (24, 12), (25, 12),
        (21, 13), (26, 13),
        (21, 14), (23, 14), (24, 14), (26, 14),
        (21, 15), (23, 15), (24, 15), (26, 15),
        (21, 16), (26, 16),
        (22, 17), (23, 17), (24, 17), (25, 17),
    ]
    for cx_p, cy_p in crest_white:
        c.set(cx_p, cy_p, wh_hi if cx_p <= 24 else wh_md)
    # Subtle indigo center well-square inside the white crest
    c.set(23, 14, wh_hi)
    c.set(24, 15, wh_md)
    c.set(22, 14, wh_sh)
    c.set(25, 15, wh_sh)

    # White Seigaiha / Rolling Ocean Wave Pattern Across Lower Hem of All 3 Panels (y=19..21)!
    for px1, px2 in panels:
        for x in range(px1 + 1, px2):
            phase = (x - 10) % 5
            if phase in (1, 2):
                c.set(x, 19, wh_hi)
                c.set(x, 21, wh_sh)
            elif phase == 3:
                c.set(x, 20, wh_hi)
            elif phase == 4:
                c.set(x, 20, wh_md)
                c.set(x, 21, wh_hi)
            else:
                c.set(x, 21, wh_md)

    c.save("jp-j07-kitchen-noren-indigo")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-kamado-rice-stove", 3, 2, "B"),
    ("jp-j07-ohitsu-rice-tub", 2, 2, "B"),
    ("jp-j07-stone-sink-kitchen", 3, 2, "B"),
    ("jp-j07-tsukemono-barrel", 2, 2, "B"),
    ("jp-j07-miso-crocks-row", 3, 2, "B"),
    ("jp-j07-drying-persimmon", 3, 2, "A"),
    ("jp-j07-hanging-daikon", 3, 2, "A"),
    ("jp-j07-rice-straw-bale", 2, 2, "B"),
    ("jp-j07-charcoal-sack-pile", 2, 2, "B"),
    ("jp-j07-kitchen-noren-indigo", 3, 2, "A"),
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
        "J07 Tatami, Kominka & Garden - Batch j07_b04 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
    gen_kamado_rice_stove()
    gen_ohitsu_rice_tub()
    gen_stone_sink_kitchen()
    gen_tsukemono_barrel()
    gen_miso_crocks_row()
    gen_drying_persimmon()
    gen_hanging_daikon()
    gen_rice_straw_bale()
    gen_charcoal_sack_pile()
    gen_kitchen_noren_indigo()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
