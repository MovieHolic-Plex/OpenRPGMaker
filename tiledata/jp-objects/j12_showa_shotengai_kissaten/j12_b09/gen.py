#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Town — Batch j12_b09
(쇼와 동네 공원·놀이터·도라에몽 공터 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned playground equipment, vacant lot pipes, park bench)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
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
# 1. jp-j12-concrete-pipes-3 (64x48, 4x3, Class A)
# Iconic Japanese anime empty-lot pyramid stack of three huge grey hollow
# concrete drainage pipes resting on grassy dirt. NO people.
# ==============================================================================
def _draw_dokan_pipe(
    c: Canvas,
    cx: float,
    front_cy: float,
    rx: float,
    ry: float,
    length_y: int,
    seed_off: int = 0,
) -> None:
    """
    Draws one North-South hollow concrete Hume drainage pipe (dokan) in strict
    3/4 top-down orthographic projection:
      - Curved cylindrical top barrel extending length_y pixels Northward
      - Mid-barrel expansion joint ring + flared front bell collar (socket)
      - Circular front concrete ring wall + deep hollow interior tunnel floor
    """
    cn = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    ms = P["moss"]

    # Sweep cross-section slices from rear (s = length_y) to front bell collar (s = 1)
    for s in range(length_y, 0, -1):
        cy_s = front_cy - s
        is_collar = s <= 3
        rx_s = rx + (0.9 if is_collar else 0.0)
        ry_s = ry + (0.7 if is_collar else 0.0)

        x_min = int(cx - rx_s - 1)
        x_max = int(cx + rx_s + 1)
        y_min = int(cy_s - ry_s - 1)
        y_max = int(cy_s + ry_s + 1)

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx_s
                ny = (y - cy_s) / ry_s
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue

                # Outer silhouette rim of rear cap, collar step, and side walls
                if s == length_y and d2 >= 0.80:
                    c.set(x, y, cn[0])
                    continue
                if s == 3 and d2 >= 0.84:
                    c.set(x, y, cn[1])
                    continue
                if abs(nx) >= 0.90:
                    c.set(x, y, cn[0])
                    continue

                # Cylindrical top-left lighting across nx (-1.0 .. +1.0)
                if nx < -0.74:
                    col = cn[3] if not is_collar else cn[4]
                elif nx < -0.52:
                    col = cn[5] if not is_collar else cn[6]
                elif nx < -0.22:
                    col = cn[6] if is_collar or (s % 3 != 0) else cn[5]
                elif nx < 0.24:
                    col = cn[4] if not is_collar else cn[5]
                elif nx < 0.58:
                    col = cn[3] if not is_collar else cn[4]
                elif nx < 0.78:
                    col = cn[2] if not is_collar else cn[3]
                else:
                    col = cn[1]

                # Mid-barrel concrete mold seam ring
                if s == (length_y // 2 + 1) and ny < 0.2:
                    col = cn[2] if nx > -0.2 else cn[3]
                elif s == (length_y // 2) and ny < 0.2 and -0.65 < nx < 0.35:
                    col = cn[5]

                # Subtle weathered concrete pores & faint moss near lower sides
                hval = (x * 13 + y * 29 + seed_off * 17) % 37
                if not is_collar and hval == 0 and -0.6 < nx < 0.6:
                    col = cn[3] if col in (cn[4], cn[5]) else cn[2]
                elif not is_collar and hval == 5 and nx > 0.45 and s > 4:
                    col = ms[2]

                c.set(x, y, col)

    # Front circular collar face + hollow interior tunnel at cy = front_cy
    rx_f = rx + 0.9
    ry_f = ry + 0.7
    x_min = int(cx - rx_f - 1)
    x_max = int(cx + rx_f + 1)
    y_min = int(front_cy - ry_f - 1)
    y_max = int(front_cy + ry_f + 1)

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx_f
            ny = (y - front_cy) / ry_f
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue

            if d2 >= 0.84:
                # Outer bevel of front concrete collar
                c.set(x, y, cn[0] if (ny > 0.3 or nx > 0.4) else cn[1])
            elif d2 >= 0.46:
                # Concrete pipe wall thickness ring
                if d2 <= 0.54:
                    c.set(x, y, cn[1] if ny < 0.1 else cn[3])
                elif nx + ny < -0.25:
                    c.set(x, y, cn[5])
                elif nx + ny < 0.35:
                    c.set(x, y, cn[4])
                else:
                    c.set(x, y, cn[3])
            else:
                # Deep hollow interior tunnel
                # Upper vault in deep shadow; lower curved floor catches ambient light
                if ny < -0.18:
                    c.set(x, y, kr[0])
                elif ny < 0.15:
                    c.set(x, y, kr[1] if abs(nx) < 0.45 else kr[0])
                elif ny < 0.42:
                    c.set(x, y, pv[1] if abs(nx) < 0.40 else kr[1])
                else:
                    c.set(x, y, cn[2] if abs(nx) < 0.32 else pv[1])


def gen_concrete_pipes_3() -> None:
    c = Canvas(64, 48)
    pv = P["pavement"]
    ea = P["earth"]
    so = P["soil"]
    lw = P["lawn"]
    fl = P["foliage"]
    ms = P["moss"]
    wd = P["wood"]
    yl = P["yellow"]
    cn = P["concrete"]

    # 1. Vacant-lot grassy dirt patch & ground contact shadow
    c.shadow_oval(31.5, 38.5, 27.5, 7.5, pv[0], pv[1])
    for y in range(30, 46):
        for x in range(5, 59):
            dx = (x - 31.5) / 26.5
            dy = (y - 38.0) / 7.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                col = ea[2] if (x + y * 3) % 5 != 0 else ea[3]
                if d2 > 0.78:
                    col = lw[2] if (x + y) % 2 == 0 else ms[2]
                if y >= 42 and abs(x - 31.5) < 18:
                    col = ea[3] if (x * 7 + y) % 4 != 0 else so[2]
                c.set(x, y, col)

    # Background grass tufts behind lower pipes
    for gx in (7, 10, 52, 55):
        c.vline(gx, 28, 32, fl[2])
        c.vline(gx + 1, 29, 33, lw[4])
        c.set(gx, 27, lw[5])

    # 2. Bottom two concrete drainage pipes (side-by-side base of pyramid)
    _draw_dokan_pipe(c, cx=20.0, front_cy=34.0, rx=10.2, ry=7.8, length_y=12, seed_off=1)
    _draw_dokan_pipe(c, cx=43.0, front_cy=34.0, rx=10.2, ry=7.8, length_y=12, seed_off=2)

    # Wooden chock wedges holding outer pipes + contact shadow under pipes
    c.fill_rect(8, 39, 11, 41, wd[1])
    c.hline(8, 10, 39, wd[4])
    c.set(11, 40, wd[3])

    c.fill_rect(52, 39, 55, 41, wd[1])
    c.hline(53, 55, 39, wd[3])
    c.set(52, 40, wd[2])

    # Occlusion shadow cast by top pipe onto inner shoulders of bottom two pipes
    for y in range(14, 30):
        for x in range(21, 43):
            cur = c.get(x, y)
            if cur[3] == 255 and cur in (cn[4], cn[5], cn[6]):
                c.set(x, y, cn[1] if 25 <= x <= 38 else cn[2])

    # 3. Top-center stacked concrete pipe resting in saddle
    _draw_dokan_pipe(c, cx=31.5, front_cy=21.0, rx=10.2, ry=7.8, length_y=11, seed_off=3)

    # 4. Foreground vacant-lot weeds & tiny yellow dandelions around pipe bases
    weed_clusters = [
        (9, 42),
        (13, 43),
        (29, 42),
        (31, 43),
        (33, 42),
        (49, 43),
        (54, 42),
    ]
    for wx, wy in weed_clusters:
        c.set(wx, wy, fl[2])
        c.set(wx - 1, wy - 1, lw[3])
        c.set(wx, wy - 1, lw[4])
        c.set(wx + 1, wy - 1, fl[3])
        c.set(wx, wy - 2, lw[5])
    # Tiny nostalgic dandelion blossoms
    c.set(12, 42, yl[5])
    c.set(32, 41, yl[5])
    c.set(51, 42, yl[4])

    c.save("jp-j12-concrete-pipes-3")


# ==============================================================================
# 2. jp-j12-park-jungle-gym (64x48, 4x3, Class A)
# Classic Showa neighborhood playground tubular steel cube jungle-gym climbing
# frame painted bright primary red, yellow and blue. NO people.
# ==============================================================================
def gen_park_jungle_gym() -> None:
    c = Canvas(64, 48)
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    ea = P["earth"]
    wh = P["white"]

    # Stepped 5-bay wide x 2-bay deep x 3-tier tall orthographic 3/4 lattice:
    #   ix in 0..5 -> x = 6 + ix * 10  (6, 16, 26, 36, 46, 56)
    #   iz in 0..2 -> back(0), mid(1), front(2), dz = 4px per bay (8px deep 3/4 top planes!)
    #   iy in 0..3 -> height levels, dy = 10px per story (zero bar Y collision!)
    # Outer wings (ix 0..1 and 4..5) rise to iy=2; center tower (ix 1..4) rises to iy=3.

    def px_x(ix: int) -> int:
        return 6 + ix * 10

    def px_y(iy: int, iz: int) -> int:
        return 43 - (2 - iz) * 4 - iy * 10

    def has_node(ix: int, iy: int, iz: int) -> bool:
        if not (0 <= ix <= 5 and 0 <= iz <= 2 and 0 <= iy <= 3):
            return False
        if iy <= 2:
            return True
        return 1 <= ix <= 4

    def ramp_for_segment(ix: int, iy: int) -> list[RGBA]:
        key = (ix + iy) % 3
        if key == 0:
            return rd
        if key == 1:
            return yl
        return bl

    # 1. Worn sandy patch & crisp lattice ground contact shadow
    c.shadow_rect(6, 35, 58, 46, pv[0], pv[1])
    for ix in range(6):
        x0 = px_x(ix)
        c.hline(x0, x0 + 1, 45, pv[0])
    for gx in range(7, 57):
        if gx % 10 in (3, 4, 5, 6):
            c.set_if_empty(gx, 45, pv[1])
    # Subtle sandy scuff patches under center climbing bays
    for y in range(37, 45):
        for x in range(12, 53):
            if (x + y * 2) % 3 == 0 and c.get(x, y) in (pv[0], pv[1]):
                c.set(x, y, ea[1])

    # 2. Painter's Algorithm back-to-front by depth plane iz = 0, 1, 2
    for iz in range(3):
        # Tone brightness shifts smoothly by depth plane:
        # iz=0 (rear): shaded [1, 2], iz=1 (middle): mid [2, 3], iz=2 (front): vivid [4, 5]
        hi_idx = 2 if iz == 0 else (3 if iz == 1 else 5)
        lo_idx = 1 if iz == 0 else (2 if iz == 1 else 3)
        joint_hi = st[3] if iz == 0 else (st[4] if iz == 1 else st[6])
        joint_lo = st[1] if iz == 0 else (st[2] if iz == 1 else st[3])

        # Concrete anchor footings at ground level iy=0
        for ix in range(6):
            fx = px_x(ix)
            fy = px_y(0, iz)
            foot_top = cn[3] if iz == 0 else (cn[4] if iz == 1 else cn[5])
            foot_fr = cn[1] if iz == 0 else (cn[2] if iz == 1 else cn[3])
            c.fill_rect(fx - 1, fy, fx + 2, fy + 1, foot_top)
            c.hline(fx - 1, fx + 2, fy + 2, foot_fr)

        # Front-to-back Z-bars connecting (iz - 1) -> iz on horizontal levels iy >= 1
        if iz >= 1:
            z_hi = 3 if iz == 1 else 4
            z_lo = 1 if iz == 1 else 2
            for iy in range(1, 4):
                for ix in range(6):
                    if has_node(ix, iy, iz) and has_node(ix, iy, iz - 1):
                        rmp = ramp_for_segment(ix, iy)
                        x0 = px_x(ix)
                        ya = px_y(iy, iz - 1)
                        yb = px_y(iy, iz)
                        c.vline(x0, ya + 1, yb, rmp[z_hi])
                        c.vline(x0 + 1, ya + 1, yb, rmp[z_lo])

        # Vertical posts along iy -> iy+1 at this iz plane
        for ix in range(6):
            for iy in range(3):
                if has_node(ix, iy, iz) and has_node(ix, iy + 1, iz):
                    rmp = ramp_for_segment(ix, iy)
                    x0 = px_x(ix)
                    y_bot = px_y(iy, iz)
                    y_top = px_y(iy + 1, iz)
                    c.vline(x0, y_top + 1, y_bot, rmp[hi_idx])
                    c.vline(x0 + 1, y_top + 1, y_bot, rmp[lo_idx])
                    if iz == 2:
                        # Subtle outer dark contour on extreme outer vertical edges
                        if ix == 0 or (iy == 2 and ix == 1):
                            c.vline(x0 - 1, y_top + 1, y_bot - 1, rmp[0])
                        if ix == 5 or (iy == 2 and ix == 4):
                            c.vline(x0 + 2, y_top + 1, y_bot - 1, rmp[0])

        # Horizontal X-bars along ix -> ix+1 at this iz plane (for iy >= 1)
        for iy in range(1, 4):
            for ix in range(5):
                if has_node(ix, iy, iz) and has_node(ix + 1, iy, iz):
                    rmp = ramp_for_segment(ix + 1, iy)
                    xa = px_x(ix)
                    xb = px_x(ix + 1)
                    y0 = px_y(iy, iz)
                    c.hline(xa + 1, xb, y0, rmp[hi_idx])
                    c.hline(xa + 1, xb, y0 + 1, rmp[lo_idx])
                    # Dark top outline on highest rear top edges for crisp silhouette
                    if iz == 0 and ((iy == 3) or (iy == 2 and ix in (0, 4))):
                        c.hline(xa, xb + 1, y0 - 1, rmp[0])

        # Galvanized steel spherical clamp joints at every active node
        for iy in range(1, 4):
            for ix in range(6):
                if has_node(ix, iy, iz):
                    jx = px_x(ix)
                    jy = px_y(iy, iz)
                    c.set(jx, jy, wh[6] if iz == 2 and iy >= 2 else joint_hi)
                    c.set(jx + 1, jy, joint_hi)
                    c.set(jx, jy + 1, joint_hi if iz == 2 else joint_lo)
                    c.set(jx + 1, jy + 1, joint_lo)

    c.save("jp-j12-park-jungle-gym")


# ==============================================================================
# 3. jp-j12-park-swing-set-2 (64x48, 4x3, Class A)
# Nostalgic A-frame green-and-yellow Japanese neighborhood park two-seat chain
# swing set over worn sandy ground. NO people.
# ==============================================================================
def _thick_pipe_line(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col_hi: RGBA,
    col_md: RGBA,
    col_dk: RGBA,
) -> None:
    """Draws a crisp 3px cylindrical angled steel pipe with left-top highlight."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        px = round(x0 + (x1 - x0) * t)
        py = round(y0 + (y1 - y0) * t)
        c.set(px - 1, py, col_hi)
        c.set(px, py, col_md)
        c.set(px + 1, py, col_dk)


def gen_park_swing_set_2() -> None:
    c = Canvas(64, 48)
    gr = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    ea = P["earth"]
    so = P["soil"]
    sw = P["straw"]
    wh = P["white"]

    # 1. Worn sandy ground scuff pits directly beneath the two swing seats
    for scx in (23.0, 40.0):
        c.shadow_oval(scx, 41.5, 7.5, 3.6, ea[2], ea[3])
        c.fill_ellipse(scx, 41.5, 6.0, 2.5, ea[3])
        c.fill_ellipse(scx, 41.2, 4.5, 1.8, sw[3])
        # Direct oval drop shadow of the suspended swing seat onto the sand pit
        c.fill_ellipse(scx + 0.5, 41.5, 4.2, 1.4, so[1])

    # Contact shadows for 4 A-frame concrete footings
    for fx, fy in ((14, 35), (49, 35), (7, 43), (56, 43)):
        c.shadow_oval(fx, fy + 1, 3.5, 1.6, pv[0], pv[1])

    # 2. Rear A-frame legs (iz=back, higher Y=34, darker forest green)
    # Concrete pads first
    for rfx in (13, 48):
        c.fill_rect(rfx, 33, rfx + 3, 34, cn[4])
        c.hline(rfx, rfx + 3, 35, cn[2])
    _thick_pipe_line(c, 10, 7, 14, 33, gr[2], gr[1], gr[0])
    _thick_pipe_line(c, 53, 7, 49, 33, gr[2], gr[1], gr[0])

    # 3/4 front-to-back horizontal A-frame tie-bars connecting front leg & rear leg
    _thick_pipe_line(c, 8, 26, 13, 21, yl[4], yl[3], yl[1])
    _thick_pipe_line(c, 55, 26, 50, 21, yl[4], yl[3], yl[1])

    # 3. Two Suspended Chain Swings (strictly unmanned!)
    swings = [
        # (center_x, seat_y, seat_ramp)
        (23, 30, rd),  # Left swing: nostalgic red rubber/wood seat
        (40, 29, bl),  # Right swing: nostalgic sky-blue seat settled 1px higher
    ]
    for scx, sy, srmp in swings:
        lx = scx - 4
        rx = scx + 4
        # Hanging galvanized steel chains (y=9..sy)
        for cy in range(9, sy + 1):
            is_bright = cy % 2 == 1
            c.set(lx, cy, wh[5] if is_bright else st[3])
            c.set(lx + 1, cy, st[2] if is_bright else st[1])
            c.set(rx, cy, wh[5] if is_bright else st[3])
            c.set(rx + 1, cy, st[2] if is_bright else st[1])

        # 3/4 Top-Down Swing Seat (11px wide x 5px tall: 4px flat top + 1px front lip)
        sx1, sx2 = scx - 5, scx + 5
        # Seat 3/4 top surface (sy .. sy+3)
        c.fill_rect(sx1, sy, sx2, sy + 3, srmp[4])
        c.hline(sx1 + 1, sx2 - 1, sy, srmp[3])
        c.hline(sx1 + 1, sx2 - 1, sy + 1, srmp[5])
        c.hline(sx1 + 1, sx2 - 1, sy + 3, srmp[5])  # front bevel highlight
        c.vline(sx1, sy, sy + 4, srmp[1])
        c.vline(sx2, sy, sy + 4, srmp[1])
        # Front rubber bumper edge (sy+4)
        c.hline(sx1 + 1, sx2 - 1, sy + 4, srmp[2])
        # Metal U-shackle chain brackets clasping left & right seat edges
        for bx in (lx, rx):
            c.fill_rect(bx, sy - 1, bx + 1, sy + 2, st[5])
            c.set(bx, sy, wh[6])
            c.set(bx + 1, sy + 2, st[2])

    # 4. Front A-frame legs (iz=front, lower Y=42, vivid lit park green + yellow knee band)
    for ffx in (5, 55):
        c.fill_rect(ffx, 41, ffx + 3, 42, cn[5])
        c.hline(ffx, ffx + 3, 43, cn[2])
        c.hline(ffx, ffx + 3, 44, cn[0])

    _thick_pipe_line(c, 9, 7, 7, 41, gr[4], gr[3], gr[1])
    _thick_pipe_line(c, 54, 7, 56, 41, gr[4], gr[3], gr[1])
    # Yellow safety warning bands halfway down front legs
    for ky in (25, 26, 27):
        c.hline(7, 9, ky, yl[4])
        c.set(7, ky, yl[5])
        c.hline(54, 56, ky, yl[4])
        c.set(54, ky, yl[5])

    # 5. Heavy Horizontal Top Crossbar Pipe (x=6..57, y=5..8)
    c.hline(7, 56, 4, gr[0])
    c.hline(6, 57, 5, yl[5])
    c.hline(6, 57, 6, yl[4])
    c.hline(6, 57, 7, yl[3])
    c.hline(7, 56, 8, yl[1])
    c.vline(6, 5, 7, gr[0])
    c.vline(57, 5, 7, gr[0])

    # Green cast-iron A-frame apex saddle brackets & 4 silver chain hanger collars
    for ax in (8, 52):
        c.fill_rect(ax, 4, ax + 3, 8, gr[3])
        c.hline(ax, ax + 3, 4, gr[0])
        c.hline(ax, ax + 3, 5, gr[5])
        c.hline(ax, ax + 3, 8, gr[1])
    for hx in (19, 27, 36, 44):
        c.fill_rect(hx, 5, hx + 1, 8, st[4])
        c.set(hx, 5, wh[6])
        c.set(hx + 1, 8, st[1])

    c.save("jp-j12-park-swing-set-2")


# ==============================================================================
# 4. jp-j12-park-slide-retro (64x48, 4x3, Class A)
# Retro Japanese playground sky-blue steel frame slide with yellow safety rails,
# rear ladder steps and gleaming metallic chute. NO people.
# ==============================================================================
def gen_park_slide_retro() -> None:
    c = Canvas(64, 48)
    bl = P["blue"]
    yl = P["yellow"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    pv = P["pavement"]
    ea = P["earth"]
    sw = P["straw"]

    # 1. Ground contact shadows & sandy chute landing cushion pit on right
    c.shadow_rect(4, 36, 26, 44, pv[0], pv[1])
    c.shadow_rect(25, 38, 47, 44, pv[1], None)
    c.shadow_oval(52.5, 41.5, 8.0, 3.8, ea[2], ea[3])
    c.fill_ellipse(53.0, 41.5, 6.2, 2.6, ea[4])
    c.fill_ellipse(53.5, 41.2, 4.4, 1.7, sw[4])

    # 2. Platform Tower Support Frame (x=14..25)
    # Rear vertical sky-blue steel legs (y=16..35)
    for rx in (15, 24):
        c.fill_rect(rx - 1, 34, rx + 1, 35, cn[4])
        c.vline(rx, 16, 34, bl[2])
        c.vline(rx + 1, 16, 34, bl[1])
    # Horizontal rear & side cross-braces
    c.hline(15, 24, 27, bl[1])
    c.line(15, 32, 15, 28, bl[2])
    c.line(24, 32, 24, 28, bl[2])

    # Front vertical sky-blue steel legs (y=18..42)
    for fx in (14, 23):
        c.fill_rect(fx - 1, 41, fx + 2, 42, cn[5])
        c.hline(fx - 1, fx + 2, 43, cn[2])
        c.vline(fx, 18, 41, bl[4])
        c.vline(fx + 1, 18, 41, bl[2])
    c.hline(15, 23, 33, bl[3])
    c.hline(15, 23, 34, bl[1])

    # 3. Rear Yellow Safety Rail behind top platform (x=14..24, y=4..10)
    c.hline(15, 23, 4, yl[1])
    c.hline(14, 24, 5, yl[4])
    c.hline(14, 24, 6, yl[2])
    c.vline(14, 5, 10, yl[3])
    c.vline(24, 5, 10, yl[3])
    c.vline(19, 6, 10, yl[2])

    # 4. Left Access Ladder (x=4..14, climbing in 3/4 view from ground to top platform)
    # Rear ladder stringer (from (5,35) up to (14,10))
    _thick_pipe_line(c, 5, 35, 14, 10, bl[3], bl[2], bl[0])
    # Rear yellow curved top handrail loop
    c.vline(12, 4, 10, yl[3])
    c.hline(9, 12, 4, yl[4])
    c.vline(9, 5, 13, yl[3])

    # 6 Horizontal 3/4 Ladder Step Treads (connecting rear stringer to front stringer)
    for step_i in range(6):
        t = (step_i + 0.6) / 6.4
        sx_back = round(5 + (14 - 5) * t)
        sy_back = round(35 + (10 - 35) * t)
        sy_front = sy_back + 6
        # Each tread is a 6px-deep 3/4 horizontal step plate
        for sy in range(sy_back, sy_front + 1):
            col = yl[5] if sy in (sy_back, sy_front - 1) else yl[4]
            if sy == sy_front:
                col = yl[2]
            c.hline(sx_back - 1, sx_back + 1, sy, col)

    # Front ladder stringer (from (5,41) up to (14,16))
    c.fill_rect(3, 40, 6, 42, cn[4])
    _thick_pipe_line(c, 5, 41, 14, 16, bl[5], bl[4], bl[1])
    # Front yellow curved top handrail loop
    c.vline(12, 9, 16, yl[4])
    c.hline(9, 12, 9, yl[5])
    c.vline(8, 10, 19, yl[4])

    # 5. Class A 3/4 Top Landing Platform Deck (x=13..25, y=10..18 — 8px deep!)
    c.fill_rect(13, 10, 25, 16, bl[4])
    c.stroke_rect(13, 10, 25, 16, bl[0])
    c.hline(14, 24, 11, bl[5])
    # Non-slip diamond plate texture dots on top deck
    for ty in (12, 14):
        for tx in range(15, 24, 2):
            c.set(tx, ty, bl[3])
            c.set(tx + 1, ty, cw[4])
    # Front bevel & steel skirt fascia
    c.hline(14, 24, 16, cw[4])
    c.hline(13, 25, 17, bl[2])
    c.hline(13, 25, 18, bl[0])

    # 6. Gleaming Metallic Slide Chute sloping right (x=24..55)
    # Short support legs under chute exit (x=50..52)
    c.fill_rect(49, 41, 52, 42, cn[4])
    c.vline(50, 35, 41, bl[2])
    c.vline(51, 36, 42, bl[4])
    # Mid-chute diagonal steel strut bracing back to tower leg
    _thick_pipe_line(c, 36, 29, 24, 36, bl[3], bl[2], bl[0])

    def chute_y_back(x: int) -> int:
        if x <= 46:
            return 10 + round((x - 24) * 22 / 22)
        # Smooth horizontal run-out curve at bottom (x=47..55)
        extra = min(2, (x - 46) // 3 + 1)
        return 32 + extra

    for x in range(24, 56):
        yb = chute_y_back(x)
        # Rear sky-blue rolled chute side wall (yb-1 .. yb)
        c.set(x, yb - 2, bl[0])
        c.set(x, yb - 1, bl[4])
        c.set(x, yb, bl[2])

        # Wide 7px 3/4 Stainless-Steel Sliding Bed (yb+1 .. yb+7)
        for dy in range(1, 8):
            py = yb + dy
            # Brushed metallic gradient + diagonal bright sheen bands
            sheen = (x + dy * 2) % 11
            if dy == 1:
                col = st[3]  # subtle inner crease shadow under back rim
            elif sheen in (0, 1):
                col = wh[6]
            elif sheen in (2, 3, 9):
                col = cw[5]
            elif dy in (3, 4, 5):
                col = st[6]
            else:
                col = st[5]
            c.set(x, py, col)

        # Front sky-blue rolled chute side rail & vertical steel cheek fascia (yb+8 .. yb+10)
        c.set(x, yb + 7, bl[5])
        c.set(x, yb + 8, bl[4])
        c.set(x, yb + 9, bl[2])
        c.set(x, yb + 10, bl[0])

    # Curved rounded end-lip of slide chute at x=55..56
    yb_end = chute_y_back(55)
    c.vline(56, yb_end, yb_end + 8, st[4])
    c.vline(56, yb_end + 8, yb_end + 9, bl[2])
    c.set(56, yb_end - 1, bl[0])
    c.set(56, yb_end + 10, bl[0])

    # 7. Front Platform Yellow Safety Guardrail & Overhead Chute Sit-Bar
    c.hline(14, 24, 11, yl[5])
    c.hline(14, 24, 12, yl[3])
    c.vline(14, 11, 16, yl[4])
    c.vline(19, 12, 16, yl[3])
    c.vline(24, 11, 16, yl[4])

    # Iconic yellow overhead safety sit-down arch across slide mouth (x=24..26)
    c.vline(25, 4, 9, yl[3])
    c.hline(24, 26, 4, yl[5])
    c.vline(26, 5, 16, yl[5])
    c.vline(27, 6, 16, yl[3])

    c.save("jp-j12-park-slide-retro")


# ==============================================================================
# 5. jp-j12-park-water-fount (32x48, 2x3, Class A)
# Classic Japanese neighborhood park mosaic-tiled concrete cylindrical
# drinking-water fountain with chrome upward bubbler and lower handwash tap.
# ==============================================================================
def gen_park_water_fount() -> None:
    c = Canvas(32, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    tl = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    te = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]

    # 1. Ground contact shadow & concrete drainage apron slab (x=3..29, y=34..45)
    c.shadow_rect(3, 37, 29, 46, pv[0], pv[1])
    # Concrete base apron top (y=35..42) + 2px front curb (y=43..44)
    c.fill_rect(4, 35, 28, 42, cn[4])
    c.stroke_rect(4, 35, 28, 42, cn[1])
    c.hline(5, 27, 36, cn[5])
    c.hline(5, 27, 42, cn[5])
    c.hline(4, 28, 43, cn[2])
    c.hline(4, 28, 44, cn[0])

    # Recessed dark iron slotted drain grate on right under lower handwash tap (x=20..27, y=37..41)
    c.fill_rect(19, 36, 27, 41, cn[2])  # damp darkened concrete splash zone
    c.fill_rect(20, 37, 26, 40, st[1])
    for gx in (21, 23, 25):
        c.vline(gx, 37, 40, st[3])
    c.set(23, 39, gl[5])  # tiny water splash glint on grate

    # Cute concrete kid's stepping block on left (x=3..9, y=32..42)
    c.fill_rect(3, 32, 9, 36, cn[5])
    c.stroke_rect(3, 32, 9, 36, cn[0])
    c.hline(4, 8, 33, cn[6])
    c.hline(4, 8, 36, cn[6])
    c.fill_rect(3, 37, 9, 41, cn[3])
    c.vline(3, 37, 41, cn[0])
    c.vline(9, 37, 41, cn[1])
    c.hline(3, 9, 42, cn[0])

    # 2. Cylindrical Mosaic-Tiled Fountain Pedestal (x=8..22, y=13..40)
    # Molded concrete base collar (y=38..40)
    c.fill_rect(8, 38, 22, 40, cn[3])
    c.hline(9, 14, 38, cn[5])
    c.hline(15, 21, 38, cn[4])
    c.hline(9, 21, 40, cn[1])
    c.vline(8, 38, 40, cn[0])
    c.vline(22, 38, 40, cn[0])

    # Retro Showa 2x2 pastel ceramic mosaic tiles wrapping cylinder (y=15..37)
    left_tiles = [wh[6], gl[5], te[5], cw[5]]
    mid_tiles = [gl[4], wh[4], bl[4], te[4]]
    right_tiles = [tl[3], gl[2], cw[2], tl[2]]

    for y in range(15, 38):
        c.set(8, y, tl[0])
        c.set(22, y, tl[0])
        ty = (y - 15) // 2
        is_grout_y = (y - 15) % 4 == 3
        for x in range(9, 22):
            tx = (x - 9) // 2
            idx = (tx * 3 + ty * 5) % 4
            if x <= 12:
                col = left_tiles[idx]
                if is_grout_y:
                    col = cw[3]
            elif x <= 17:
                col = mid_tiles[idx]
                if is_grout_y:
                    col = tl[4]
            else:
                col = right_tiles[idx]
                if is_grout_y:
                    col = tl[1]
            c.set(x, y, col)

    # Upper concrete neck ring right below bowl (y=14..15)
    c.hline(8, 22, 14, cn[2])
    c.hline(9, 15, 15, cn[4])
    c.hline(16, 21, 15, cn[2])

    # 3. 3/4 Elliptical Top Drinking Basin (cx=15.0, cy=10.5, rx=8.2, ry=4.5 -> 10px tall ellipse cap!)
    # Outer white/concrete flared bowl rim
    for y in range(6, 16):
        for x in range(6, 25):
            nx = (x - 15.0) / 8.3
            ny = (y - 10.5) / 4.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.78:
                    c.set(x, y, cn[0] if ny > 0.25 else cn[1])
                elif ny > 0.45:
                    # Thick front curved lip of concrete basin
                    c.set(x, y, cn[6] if nx < 0.1 else cn[4])
                else:
                    c.set(x, y, wh[6] if nx < 0.0 else cn[5])

    # Recessed blue-porcelain inner bowl (cx=15.0, cy=10.2, rx=5.8, ry=2.5)
    for y in range(7, 14):
        for x in range(9, 22):
            nx = (x - 15.0) / 5.8
            ny = (y - 10.2) / 2.5
            if nx * nx + ny * ny <= 1.0:
                if ny < -0.2:
                    c.set(x, y, tl[3] if nx > 0 else gl[4])
                else:
                    c.set(x, y, gl[5] if nx < 0 else gl[4])

    # Center-left bowl drain hole
    c.set(13, 10, st[1])
    c.set(14, 10, tl[2])

    # Chrome upward drinking bubbler nozzle & sparkling water arc
    c.fill_rect(18, 9, 19, 11, st[5])
    c.set(18, 9, wh[6])
    c.set(19, 11, st[2])
    # Sparkling upward drinking water arc curving left into drain
    c.set(17, 7, wh[6])
    c.set(16, 6, gl[6])
    c.set(15, 7, wh[6])
    c.set(14, 8, gl[5])

    # 4. Lower Chrome Handwash Tap jutting right over drain grate (x=22..27, y=24..32)
    c.hline(22, 25, 26, st[5])
    c.hline(22, 25, 27, st[2])
    c.set(25, 24, wh[6])  # chrome T-valve handle
    c.hline(24, 26, 25, st[4])
    c.set(26, 27, st[5])
    c.set(26, 28, st[3])  # downward faucet spout
    # Falling water droplets
    c.set(26, 30, wh[6])
    c.set(26, 33, gl[5])

    c.save("jp-j12-park-water-fount")


# ==============================================================================
# 6. jp-j12-park-sandbox-toy (64x32, 4x2, Class C)
# Walkable ground decal of a concrete-edged Japanese neighborhood park square
# beige sandbox with a tiny red plastic bucket and yellow shovel.
# ==============================================================================
def gen_park_sandbox_toy() -> None:
    c = Canvas(64, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    cr = P["cream"]
    sw = P["straw"]
    ea = P["earth"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    fl = P["foliage"]
    wh = P["white"]

    # 1. Flat ground decal perimeter & subtle 1px south ground contact line
    c.hline(4, 59, 29, pv[2])

    # 2. Low Concrete Curb Frame (x=3..60, y=3..28) — flat walkable profile
    c.fill_rect(3, 3, 60, 27, cn[4])
    c.stroke_rect(3, 3, 60, 28, cn[1])

    # Top-left curb bevel highlights
    c.hline(4, 59, 4, cn[5])
    c.vline(4, 4, 26, cn[5])
    c.hline(4, 59, 26, cn[5])
    # Low 1px south vertical concrete curb lip (y=27..28)
    c.hline(4, 59, 27, cn[3])
    c.hline(3, 60, 28, cn[1])

    # Concrete block expansion joints along top, bottom, left, right curbs
    for jx in (17, 31, 45):
        c.vline(jx, 3, 5, cn[2])
        c.vline(jx, 25, 27, cn[2])
    for jy in (11, 19):
        c.hline(3, 6, jy, cn[2])
        c.hline(57, 60, jy, cn[2])

    # 3. Warm Low-Contrast Beige Sandbox Interior (x=7..56, y=6..24)
    # Inner 1px concrete drop & subtle sand recess shadow along North/West walls
    c.hline(7, 56, 6, cn[2])
    c.hline(7, 56, 7, ea[3])
    c.vline(7, 7, 24, ea[3])
    c.stroke_rect(6, 5, 57, 25, cn[2])

    for y in range(7, 25):
        for x in range(8, 57):
            # Smooth sculpted low-contrast sand ripples (cream[3..5], straw[4])
            wave = ((x // 4) + (y // 3)) % 4
            if y == 7 or x == 8:
                col = ea[4]
            elif wave == 0:
                col = cr[5]
            elif wave in (1, 2):
                col = cr[4]
            else:
                col = sw[4]
            # Gentle scooped pit in center-middle (x=24..34, y=12..18)
            dx_p = (x - 29.0) / 5.5
            dy_p = (y - 15.0) / 3.2
            if dx_p * dx_p + dy_p * dy_p <= 1.0:
                col = ea[4] if dy_p < 0 else cr[3]
            c.set(x, y, col)

    # 4. Cute Molded Sandcastle / Overturned-Bucket Sand Pudding Mound (x=13..22, y=11..19)
    c.fill_ellipse(18.5, 17.5, 5.2, 2.2, ea[3])
    for y in range(12, 18):
        half_w = 3 + (y - 12) // 2
        for x in range(18 - half_w, 18 + half_w + 1):
            col = cr[5] if x < 18 else (cr[4] if x < 20 else ea[4])
            c.set(x, y, col)
    # Flat circular sand-pudding top + tiny green leaf flag
    c.hline(16, 20, 11, cr[5])
    c.hline(15, 20, 12, cr[6])
    c.set(18, 9, fl[5])
    c.set(18, 10, fl[3])

    # 5. Tiny Yellow Plastic Shovel lying flat on the sand (x=27..37, y=18..22)
    c.hline(28, 36, 22, ea[2])  # 1px contact shadow on sand
    # Yellow square scoop blade
    c.fill_rect(27, 18, 31, 21, yl[4])
    c.hline(27, 30, 18, yl[5])
    c.vline(27, 18, 21, yl[2])
    c.set(29, 20, yl[3])
    # Shaft + D-handle
    c.hline(32, 34, 19, yl[4])
    c.hline(32, 34, 20, yl[2])
    c.stroke_rect(35, 18, 37, 21, yl[4])
    c.set(35, 18, yl[5])
    c.set(36, 19, cr[4])  # sand visible inside D-handle hole

    # 6. Tiny Red Plastic Bucket (x=40..48, y=10..19)
    c.fill_ellipse(44.5, 18.5, 4.5, 1.8, ea[2])
    # Tapered red bucket body
    for y in range(12, 19):
        trim = (y - 12) // 4
        x1 = 41 + trim
        x2 = 47 - trim
        for x in range(x1, x2 + 1):
            if x == x1:
                col = rd[1]
            elif x == x1 + 1:
                col = rd[5]
            elif x <= 44:
                col = rd[4]
            elif x < x2:
                col = rd[3]
            else:
                col = rd[1]
            c.set(x, y, col)
    c.hline(42, 46, 18, rd[1])
    # 3/4 elliptical bucket rim filled with mounded sand
    c.fill_rect(40, 10, 48, 12, rd[4])
    c.hline(41, 47, 10, rd[5])
    c.set(40, 10, cr[4])
    c.set(48, 10, cr[4])
    c.hline(42, 46, 11, sw[5])  # golden sand heaped inside bucket
    c.hline(41, 47, 12, rd[5])
    # Curved white plastic bail handle resting forward-right
    c.set(48, 13, wh[6])
    c.set(49, 14, wh[5])
    c.set(48, 15, wh[4])

    # 7. Tiny Sky-Blue Star/Shell Sand Mold in lower-right corner (x=50..53, y=20..22)
    c.fill_rect(50, 20, 53, 22, bl[4])
    c.hline(50, 52, 20, bl[5])
    c.set(53, 22, ea[2])

    c.save("jp-j12-park-sandbox-toy")


# ==============================================================================
# 7. jp-j12-park-clock-bench (48x32, 3x2, Class B)
# Weathered green-painted Showa park wooden slat bench with two cute plump grey
# park pigeons perched and pecking nearby. NO people.
# ==============================================================================
def gen_park_clock_bench() -> None:
    c = Canvas(48, 32)
    gr = P["green"]
    md = P["midori"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    kw = P["kawara"]
    kr = P["kuro"]
    te = P["teal"]
    pk = P["pink"]
    or_ = P["orange"]
    rd = P["red"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadows under bench & ground pigeon
    c.shadow_rect(4, 23, 36, 28, pv[0], pv[1])
    c.shadow_oval(41.5, 27.5, 4.5, 1.8, pv[0], pv[1])

    # 2. Bench Cast-Iron Rear Legs & Backrest Uprights
    for rx in (7, 32):
        c.fill_rect(rx, 21, rx + 1, 24, st[1])
        c.hline(rx, rx + 1, 24, st[0])
    for ux in (8, 31):
        c.fill_rect(ux, 5, ux + 1, 15, st[1])
        c.vline(ux, 5, 15, st[2])

    # 3. Backrest: 3 Weathered Green-Painted Wooden Slats (x=5..35)
    for sy in (5, 9, 12):
        sh = 2 if sy == 12 else 2
        c.fill_rect(5, sy, 35, sy + sh, md[3])
        c.hline(5, 35, sy, md[5])  # crisp 1px top edge highlight (Class B thin slat)
        c.hline(5, 35, sy + sh, md[1])
        c.vline(5, sy, sy + sh, md[0])
        c.vline(35, sy, sy + sh, md[0])
        # Subtle green paint variation & weathered chipped wood spots
        for x in range(7, 34):
            if (x + sy * 3) % 7 == 0:
                c.set(x, sy + 1, gr[3])
        # Silver bolt heads over iron straps
        c.set(8, sy + 1, st[5])
        c.set(31, sy + 1, st[5])

    # Chipped paint patches revealing warm aged cedar wood underneath
    c.hline(14, 16, 6, cd[4])
    c.hline(23, 24, 10, cd[3])

    # 4. 3/4 Seat Plane: 7px deep (x=4..36, y=15..21 — 3 horizontal slats + front edge)
    seat_rows = [
        (15, 16, md[4], md[5]),
        (17, 18, md[4], gr[4]),
        (19, 20, md[5], gr[5]),
    ]
    for y1, y2, base_c, hi_c in seat_rows:
        c.hline(5, 35, y1, hi_c)
        c.hline(5, 35, y2, base_c)
        c.set(4, y1, md[0])
        c.set(4, y2, md[0])
        c.set(36, y1, md[0])
        c.set(36, y2, md[0])
    # Dark narrow slat gaps on 3/4 seat plane
    c.hline(6, 34, 17, md[2])
    c.hline(6, 34, 19, md[2])
    # Weathered wood patch on front seat slat
    c.hline(18, 21, 19, cd[4])
    c.set(19, 20, cd[3])
    # Front seat apron edge (y=21)
    c.hline(4, 36, 21, md[1])
    c.hline(6, 34, 22, dw[1])

    # 5. Cast-Iron Curved Armrests & Front Legs (x=4..6 and x=34..36)
    for ax in (4, 34):
        # 3/4 armrest bar running front-to-back (y=11..16)
        c.fill_rect(ax, 11, ax + 1, 16, st[2])
        c.vline(ax, 11, 15, st[4])
        c.set(ax, 11, st[5])
        c.vline(ax + 1, 12, 16, st[0])
        # Front vertical cast-iron leg descending to y=27
        c.fill_rect(ax, 17, ax + 1, 26, st[2])
        c.vline(ax, 17, 26, st[4])
        c.vline(ax + 1, 17, 26, st[0])
        # Flared iron foot pad
        c.hline(ax, ax + 2 if ax == 4 else ax + 1, 27, st[1])
        c.set(ax, 27, st[3])

    # 6. Pigeon 1 — Cute Plump Grey Pigeon Perched on Right Backrest (x=24..30, y=1..5)
    c.fill_rect(25, 1, 27, 2, kw[5])  # round grey head
    c.set(25, 1, kw[6])
    c.set(25, 2, kr[0])  # dark eye
    c.set(24, 2, or_[4])  # tiny beak facing left
    c.set(26, 3, te[4])  # iridescent green neck shimmer
    c.set(27, 3, pk[3])
    c.fill_rect(26, 3, 29, 4, kw[5])  # plump body
    c.set(26, 3, te[4])
    c.hline(27, 29, 3, kw[6])
    c.hline(28, 29, 4, kw[3])  # dark slate wing bar
    c.set(30, 4, kw[2])  # tail tip
    c.set(30, 5, kw[1])
    c.set(27, 5, rd[3])  # tiny perched feet
    c.set(28, 5, rd[3])

    # 7. Pigeon 2 — Plump Grey Pigeon Pecking Crumbs on Ground (x=36..46, y=20..28)
    # Tiny scattered bread crumbs right beneath pigeon's beak (cleanly separated from bench leg)
    c.set(36, 27, cr[5])
    c.set(37, 28, cr[4])

    # Lowered pecking head & beak (facing down-left toward crumbs)
    c.set(36, 25, or_[4])  # beak pecking down
    c.fill_rect(37, 23, 39, 25, kw[5])  # head
    c.set(38, 23, kw[6])
    c.set(37, 24, kr[0])  # eye
    # Iridescent emerald-violet collar
    c.set(39, 23, te[4])
    c.set(39, 24, te[3])
    c.set(39, 25, pk[3])
    # Plump rounded grey body & folded wing bars (x=39..44, y=21..26)
    c.fill_rect(40, 21, 43, 25, kw[5])
    c.hline(40, 42, 21, kw[6])
    c.hline(39, 43, 26, kw[3])
    c.vline(44, 22, 24, kw[4])
    # Classic double dark-slate pigeon wing bars
    c.vline(41, 22, 24, kw[2])
    c.vline(43, 22, 24, kw[2])
    # Tilted tail feathers
    c.hline(44, 45, 21, kw[3])
    c.hline(45, 46, 20, kw[2])
    c.set(45, 22, kw[1])
    # Tiny crimson pigeon legs
    c.set(41, 27, rd[3])
    c.set(42, 27, rd[4])

    c.save("jp-j12-park-clock-bench")


# ==============================================================================
# 8. jp-j12-park-panda-spring (32x32, 2x2, Class B)
# Cute nostalgic Japanese neighborhood playground painted white-and-black panda
# spring rocker riding toy mounted on a coiled yellow spring.
# ==============================================================================
def gen_park_panda_spring() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    pk = P["pink"]
    gr = P["green"]
    cn = P["concrete"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadow & circular anchor base plate (y=25..30)
    c.shadow_oval(16.0, 27.8, 9.5, 3.2, pv[0], pv[1])
    c.fill_ellipse(16.0, 27.2, 7.8, 2.5, cn[2])
    c.fill_ellipse(16.0, 26.6, 7.5, 2.2, gr[2])
    c.fill_ellipse(15.8, 26.3, 6.4, 1.7, gr[3])
    # 4 silver anchor bolts on green base disc
    for bx, by in ((11, 26), (21, 26), (13, 28), (19, 28)):
        c.set(bx, by, st[5])

    # 2. Heavy Coiled Yellow Steel Spring (x=12..20, y=19..26)
    # Bottom red mounting flange
    c.hline(13, 19, 26, rd[3])
    c.hline(14, 18, 25, rd[4])
    # Dark interior hollow core of spring
    c.fill_rect(14, 19, 18, 25, kr[1])
    # 3 glossy diagonal yellow spring coils
    for cy in (20, 22, 24):
        c.hline(12, 19, cy, yl[4])
        c.hline(13, 16, cy, yl[5])
        c.set(12, cy, yl[2])
        c.set(20, cy + 1, yl[2])
        c.hline(13, 19, cy + 1, yl[3])
        c.set(13, cy, wh[6])  # glossy yellow enamel highlight

    # Top red steel chassis rail & blue footrest pegs (x=9..23, y=18..19)
    c.hline(10, 22, 18, rd[4])
    c.hline(10, 22, 19, rd[2])
    c.set(10, 18, rd[5])
    # Front footrest peg jutting toward viewer
    c.fill_rect(11, 19, 13, 20, bl[4])
    c.set(11, 19, bl[5])

    # 3. Painted Fiberglass Panda Rocker Body (x=5..26, y=3..18, facing 3/4 front-left)
    # Plump white panda torso & rump (x=13..25, y=8..17)
    c.fill_ellipse(19.0, 13.0, 6.2, 4.6, wh[5])
    c.fill_ellipse(18.6, 11.8, 5.2, 3.2, wh[6])
    # Cool underside & right contour shading
    for x in range(14, 25):
        c.set(x, 17, cw[2])
    c.vline(25, 11, 15, cw[1])
    # Cute round charcoal-black panda tail nub on right (ZERO #000000!)
    c.fill_rect(25, 11, 26, 13, kr[1])
    c.set(25, 11, kr[3])

    # Contoured 3/4 Top Red Saddle Seat on Panda's Back (x=16..22, y=8..11)
    c.fill_rect(16, 8, 22, 10, rd[4])
    c.hline(17, 21, 8, rd[5])
    c.hline(17, 21, 11, rd[3])
    c.set(18, 9, rd[5])

    # Charcoal-black shoulder band & stubby front/hind panda legs (kr[0..3])
    # Hind leg (x=20..23, y=13..18)
    c.fill_rect(20, 13, 23, 17, kr[1])
    c.vline(20, 13, 17, kr[2])
    c.hline(20, 23, 17, kr[0])
    # Front shoulder harness & front leg (x=11..15, y=9..18)
    c.fill_rect(12, 9, 15, 17, kr[1])
    c.vline(12, 10, 16, kr[2])
    c.set(13, 11, kr[3])
    c.hline(11, 14, 17, kr[0])

    # Sky-blue kid's grab handlebar behind neck (x=14..16, y=6..9)
    c.vline(15, 6, 9, bl[4])
    c.hline(14, 16, 6, yl[5])  # yellow rubber handgrip knob

    # 4. Cute Plump 3/4 Front-Left Panda Head (x=5..15, y=3..14)
    # Twin round panda ears
    c.fill_rect(5, 4, 7, 6, kr[1])
    c.set(5, 4, kr[2])
    c.fill_rect(12, 3, 14, 5, kr[1])
    c.set(12, 3, kr[2])

    # Glossy white rounded panda head with broad 3/4 skull dome
    c.fill_ellipse(10.0, 9.5, 5.0, 4.8, wh[5])
    c.fill_ellipse(9.8, 7.8, 4.0, 2.8, wh[6])  # bright top skull highlight
    c.hline(7, 13, 14, cw[2])
    c.vline(5, 8, 12, cw[2])

    # Iconic separated oval charcoal eye patches + sparkling cute eyes (3px white bridge between eyes!)
    c.fill_rect(6, 8, 7, 10, kr[1])
    c.set(7, 8, wh[6])  # left eye sparkle
    c.fill_rect(11, 8, 12, 10, kr[1])
    c.set(11, 8, wh[6])  # right eye sparkle
    c.fill_rect(8, 8, 10, 10, wh[6])  # bright white nose bridge between eye patches

    # Cute 1px button nose, rosy pink cheeks & cheerful painted red smile
    c.set(9, 10, kr[0])  # nose
    c.set(6, 11, pk[4])  # left blush
    c.set(12, 11, pk[4])  # right blush
    c.hline(8, 10, 12, rd[4])  # happy painted mouth

    # Front left handlebar grip jutting out on near side of cheek/neck
    c.hline(8, 10, 15, bl[4])
    c.set(7, 15, yl[5])

    c.save("jp-j12-park-panda-spring")


# ==============================================================================
# 9. jp-j12-riverbank-sign-sh (48x48, 3x3, Class A)
# Classic Japanese grassy river-embankment (dote) concrete access steps flanked
# by white pipe railing and a yellow 'Beware of River' sign.
# ==============================================================================
def gen_riverbank_sign_sh() -> None:
    c = Canvas(48, 48)
    lw = P["lawn"]
    fl = P["foliage"]
    ms = P["moss"]
    ea = P["earth"]
    cn = P["concrete"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    gl = P["glass"]
    kr = P["kuro"]

    # 1. Bottom ground contact shadow along embankment toe & step base
    c.shadow_rect(2, 42, 45, 46, pv[0], pv[1])

    # 2. Grassy Dote River-Embankment Crest (y=4..11, 8px deep 3/4 top) & Sloped Banks (y=12..42)
    for y in range(4, 43):
        for x in range(2, 46):
            # Upper flat levee crown (y=4..11)
            if y == 4:
                c.set(x, y, fl[1] if (x % 5 != 0) else lw[2])
            elif y <= 11:
                # Subtle worn dirt footpath hint along upper dote crest (y=6..8)
                if 6 <= y <= 8 and (x + y) % 3 != 0:
                    col = ea[4] if y == 7 else ea[3]
                else:
                    cl = ((x // 3) * 5 + (y // 2) * 3) % 4
                    col = [lw[3], lw[4], ms[3], lw[5]][cl]
                c.set(x, y, col)
            else:
                # Sloping grassy embankment flanking the concrete steps
                cl = ((x // 3) * 7 + (y // 3) * 5) % 5
                if cl == 0:
                    col = lw[4]
                elif cl == 1:
                    col = lw[3]
                elif cl == 2:
                    col = ms[3]
                elif cl == 3:
                    col = lw[2]
                else:
                    col = fl[3]
                # Terraced grass tuft shadow ridges every 7px down the slope
                if (y + (x // 4)) % 7 == 0:
                    col = fl[2]
                elif (y + (x // 4)) % 7 == 1:
                    col = lw[5]
                c.set(x, y, col)

    # Embankment outer grass silhouette softening & concrete toe retaining curb (y=42..44)
    for y in range(5, 43):
        c.set(2, y, fl[1])
        c.set(45, y, fl[1])
    c.fill_rect(2, 42, 10, 43, cn[4])
    c.hline(2, 10, 44, cn[1])
    c.fill_rect(33, 42, 45, 43, cn[4])
    c.hline(33, 45, 44, cn[1])

    # Tiny nostalgic riverbank clover & dandelion dots on left grassy slope
    for fx, fy, fcol in ((5, 19, wh[6]), (7, 29, yl[5]), (4, 36, wh[5]), (41, 39, yl[5])):
        c.set(fx, fy, fcol)

    # 3. Central Concrete Access Staircase (x=10..33, y=8..45 — pure orthographic vertical walls!)
    # Left & Right sloped concrete cheek-wall curbs (x=10..12 and x=31..33)
    for cx1 in (10, 31):
        c.fill_rect(cx1, 8, cx1 + 2, 44, cn[4])
        c.vline(cx1, 8, 44, cn[0])
        c.vline(cx1 + 1, 8, 43, cn[5])
        c.vline(cx1 + 2, 9, 44, cn[2])
        c.hline(cx1, cx1 + 2, 8, cn[0])
        c.hline(cx1, cx1 + 2, 45, cn[0])

    # Top concrete landing at levee crest (x=13..30, y=8..11)
    c.hline(13, 30, 8, cn[1])
    c.fill_rect(13, 9, 30, 10, cn[5])
    c.hline(13, 30, 11, cn[6])  # crisp front nosing highlight

    # 6 Descending Concrete Steps (y=12..41: each step = 2px shaded riser + 3px lit 3/4 tread)
    for i in range(6):
        sy = 12 + i * 5
        # 2px vertical riser face
        c.hline(13, 30, sy, cn[1])
        c.hline(13, 30, sy + 1, cn[2])
        # 3px horizontal 3/4 step tread
        c.hline(13, 30, sy + 2, cn[4])
        c.hline(13, 30, sy + 3, cn[5])
        c.hline(13, 30, sy + 4, cn[6])  # step nosing highlight
        # Subtle cast shadow from left cheek-wall & handrail onto left side of steps
        c.vline(13, sy + 2, sy + 4, cn[3])
        c.set(14, sy + 2, cn[3])
        # Subtle weathered concrete speckle
        c.set(18 + (i * 5) % 10, sy + 3, cn[4])

    # Bottom step riser & landing apron (y=42..45)
    c.hline(13, 30, 42, cn[1])
    c.hline(13, 30, 43, cn[3])
    c.hline(13, 30, 44, cn[5])
    c.hline(13, 30, 45, cn[0])

    # 4. Flanking White Painted Steel Pipe Handrails (mounted along cheek-walls)
    for side_idx, rx in enumerate((11, 32)):
        # Top curved U-return post (y=2..9)
        ret_x = rx - 2 if side_idx == 0 else rx + 2
        c.vline(ret_x, 3, 8, cw[3])
        c.hline(min(rx, ret_x), max(rx, ret_x), 2, wh[6])
        c.hline(min(rx, ret_x), max(rx, ret_x), 3, cw[3])
        # Main white pipe rail & 3 vertical stanchion bases
        c.vline(rx, 2, 41, wh[6])
        c.vline(rx + 1 if side_idx == 0 else rx - 1, 3, 41, cw[3])
        for py_base in (9, 24, 41):
            c.hline(rx - 1, rx + 1, py_base, st[2])
            c.set(rx, py_base - 1, wh[5])

    # 5. Yellow 'Beware of River' Warning Signboard on Right Grassy Shoulder (x=35..46, y=11..37)
    # Twin steel signposts planted in grass (x=37, 43, y=25..36)
    for px_post in (37, 43):
        c.vline(px_post, 25, 36, cw[4])
        c.vline(px_post + 1, 25, 36, st[2])
        c.hline(px_post - 1, px_post + 1, 37, fl[1])  # grass occlusion shadow at post base

    # Signboard 3/4 top thickness bevel (y=11) + bright yellow face (x=35..45, y=12..24)
    c.hline(35, 45, 11, st[4])
    c.fill_rect(35, 12, 45, 24, yl[4])
    c.stroke_rect(35, 12, 45, 24, kr[1])
    c.hline(36, 44, 12, yl[5])

    # Bold Red Hazard Header Band ('危険 / ちゅうい')
    c.fill_rect(36, 13, 44, 15, rd[3])
    for wx in (37, 40, 43):
        c.set(wx, 14, wh[6])

    # Center black-navy warning icon / bold pixel text strokes (ZERO #000000!)
    c.vline(38, 17, 19, kr[0])
    c.set(37, 18, kr[0])
    c.vline(41, 17, 19, kr[0])
    c.hline(41, 43, 17, kr[0])
    c.hline(41, 43, 19, kr[0])

    # Blue Wavy River Water Hazard Motif across bottom of sign (y=21..23)
    for wx in range(36, 45):
        wy = 21 if (wx % 3 == 0) else 22
        c.set(wx, wy, gl[5])
        for fill_y in range(wy + 1, 24):
            c.set(wx, fill_y, bl[3])

    c.save("jp-j12-riverbank-sign-sh")


# ==============================================================================
# 10. jp-j12-park-globe-spin (48x48, 3x3, Class A)
# Nostalgic retro Japanese playground spinning spherical steel globe jungle-gym
# (kaiten jungle gym) painted bright red and sky-blue.
# ==============================================================================
def _plot_arc_2px(
    c: Canvas,
    pts: list[tuple[int, int]],
    col_hi: RGBA,
    col_sh: RGBA,
) -> None:
    """Plots a connected 2px tubular arc from sampled integer points."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        c.line(x0, y0, x1, y1, col_hi)
        c.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, col_sh)


def gen_park_globe_spin() -> None:
    c = Canvas(48, 48)
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    pv = P["pavement"]
    ea = P["earth"]

    cx, cy = 23.5, 21.0
    R = 15.2

    # 1. Worn circular dirt ring & ground contact shadow under spinning globe
    c.shadow_oval(24.0, 41.5, 14.5, 4.2, pv[0], pv[1])
    c.fill_ellipse(23.5, 41.0, 11.5, 3.2, ea[2])
    # Central circular concrete anchor pad
    c.fill_ellipse(23.5, 41.2, 7.2, 2.4, cn[2])
    c.fill_ellipse(23.5, 40.5, 6.8, 2.0, cn[4])
    c.fill_ellipse(23.2, 40.2, 5.0, 1.4, cn[5])

    # 2. BACK HEMISPHERE BARS (receded darker shades so hollow sphere reads in crisp 3D!)
    # Back halves (theta in pi .. 2*pi, sin < 0) of 3 tilted 3/4 latitude hoops
    lat_rings = [
        (13.0, 11.8, 3.0, yl, rd),
        (21.0, 15.2, 4.3, bl, bl),
        (29.0, 11.8, 3.2, yl, rd),
    ]
    for ry_c, rx_r, ry_r, front_rmp, back_rmp in lat_rings:
        pts_back: list[tuple[int, int]] = []
        for step in range(25):
            th = math.pi + (math.pi * step / 24.0)
            px = round(cx + rx_r * math.cos(th))
            py = round(ry_c + ry_r * math.sin(th))
            pts_back.append((px, py))
        for i in range(len(pts_back) - 1):
            c.line(pts_back[i][0], pts_back[i][1], pts_back[i + 1][0], pts_back[i + 1][1], back_rmp[1])

    # Back meridian ribs curving behind the central axle
    for rx_m, rmp_m in ((-9.0, bl), (-3.0, rd), (3.5, bl), (9.5, rd)):
        pts_m: list[tuple[int, int]] = []
        for step in range(25):
            phi = -math.pi / 2 + (math.pi * step / 24.0)
            px = round(cx + rx_m * math.cos(phi))
            py = round(cy + R * math.sin(phi))
            pts_m.append((px, py))
        for i in range(len(pts_m) - 1):
            c.line(pts_m[i][0], pts_m[i][1], pts_m[i + 1][0], pts_m[i + 1][1], rmp_m[1])

    # Internal radial steel spokes connecting lower standing ring (y=29) to central axle
    c.line(12, 29, 23, 29, st[2])
    c.line(24, 29, 35, 29, st[2])
    c.line(16, 27, 31, 31, st[2])
    c.line(16, 31, 31, 27, st[3])

    # 3. CENTRAL VERTICAL ROTATION AXLE & LOWER BEARING HUB (visible inside hollow cage!)
    # Lower cast-steel bearing housing (x=20..27, y=35..41)
    c.fill_rect(20, 36, 27, 40, st[3])
    c.vline(20, 36, 40, st[1])
    c.vline(21, 36, 40, st[5])
    c.vline(22, 36, 40, cw[5])
    c.vline(26, 36, 40, st[2])
    c.vline(27, 36, 40, st[0])
    c.hline(20, 27, 36, yl[4])  # yellow safety bearing collar
    c.hline(21, 26, 41, st[1])

    # Vertical polished steel central shaft running from North Pole (y=6) to bearing hub (y=36)
    for y in range(6, 36):
        c.set(22, y, st[2])
        c.set(23, y, cw[5])
        c.set(24, y, st[4])
        c.set(25, y, st[1])

    # 4. FRONT HEMISPHERE BARS (vivid lit 2px Showa red, sky-blue & yellow steel tubes!)
    # Outer spherical silhouette meridian hoop (left half bright red, right half bright sky-blue)
    pts_left_outer: list[tuple[int, int]] = []
    pts_right_outer: list[tuple[int, int]] = []
    for step in range(33):
        phi = -math.pi / 2 + (math.pi * step / 32.0)
        dy = R * math.sin(phi)
        dx = R * math.cos(phi)
        pts_left_outer.append((round(cx - dx), round(cy + dy)))
        pts_right_outer.append((round(cx + dx - 1), round(cy + dy)))

    _plot_arc_2px(c, pts_left_outer, rd[5], rd[2])
    _plot_arc_2px(c, pts_right_outer, bl[4], bl[1])

    # Front curved meridian ribs across front hemisphere
    front_meridians = [
        (-10.2, bl[5], bl[2]),
        (-4.2, rd[5], rd[3]),
        (4.2, bl[5], bl[3]),
        (10.2, rd[4], rd[2]),
    ]
    for rx_m, c_hi, c_sh in front_meridians:
        pts_fm: list[tuple[int, int]] = []
        for step in range(29):
            phi = -math.pi / 2 + (math.pi * step / 28.0)
            px = round(cx + rx_m * math.cos(phi))
            py = round(cy + R * math.sin(phi))
            pts_fm.append((px, py))
        _plot_arc_2px(c, pts_fm, c_hi, c_sh)

    # Front halves (theta in 0 .. pi, sin >= 0) of the 3 tilted 3/4 latitude hoops
    front_lats = [
        (13.0, 11.8, 3.0, yl[5], yl[3]),  # upper tropic safety hoop
        (21.0, 15.2, 4.3, bl[5], bl[3]),  # wide equator hoop (with red/blue alternation)
        (29.0, 11.8, 3.2, rd[5], rd[3]),  # lower standing/handrail hoop
    ]
    for idx_l, (ry_c, rx_r, ry_r, c_hi, c_sh) in enumerate(front_lats):
        pts_fl: list[tuple[int, int]] = []
        for step in range(29):
            th = math.pi * step / 28.0
            px = round(cx + rx_r * math.cos(th))
            py = round(ry_c + ry_r * math.sin(th))
            pts_fl.append((px, py))
        for i in range(len(pts_fl) - 1):
            x0, y0 = pts_fl[i]
            x1, y1 = pts_fl[i + 1]
            # Alternate red/blue quadrants on equator for authentic Showa kaiten-gym look
            if idx_l == 1 and x0 < 23:
                c.line(x0, y0, x1, y1, rd[5])
                c.line(x0, y0 + 1, x1, y1 + 1, rd[3])
            else:
                c.line(x0, y0, x1, y1, c_hi)
                c.line(x0, y0 + 1, x1, y1 + 1, c_sh)

    # 5. North Pole 3/4 Rotating Spider Hub Cap (cx=23.5, cy=6.0, rx=4.2, ry=1.8)
    c.fill_ellipse(23.5, 6.2, 4.2, 1.8, yl[3])
    c.fill_ellipse(23.3, 5.8, 3.2, 1.2, yl[5])
    c.hline(22, 24, 5, wh[6])
    c.set(23, 4, st[5])  # top bearing finial nut

    # Crisp specular joint highlights where front meridians cross front latitude hoops
    for jx, jy in ((14, 15), (20, 16), (27, 16), (13, 24), (19, 25), (28, 25), (20, 32), (27, 32)):
        c.set(jx, jy, wh[6])

    c.save("jp-j12-park-globe-spin")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j12-concrete-pipes-3", 4, 3, "A"),
    ("jp-j12-park-jungle-gym", 4, 3, "A"),
    ("jp-j12-park-swing-set-2", 4, 3, "A"),
    ("jp-j12-park-slide-retro", 4, 3, "A"),
    ("jp-j12-park-water-fount", 2, 3, "A"),
    ("jp-j12-park-sandbox-toy", 4, 2, "C"),
    ("jp-j12-park-clock-bench", 3, 2, "B"),
    ("jp-j12-park-panda-spring", 2, 2, "B"),
    ("jp-j12-riverbank-sign-sh", 3, 3, "A"),
    ("jp-j12-park-globe-spin", 3, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J12 Showa Neighborhood Park, Playground & Doraemon Empty Lot - Batch j12_b09 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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
    gen_concrete_pipes_3()
    gen_park_jungle_gym()
    gen_park_swing_set_2()
    gen_park_slide_retro()
    gen_park_water_fount()
    gen_park_sandbox_toy()
    gen_park_clock_bench()
    gen_park_panda_spring()
    gen_riverbank_sign_sh()
    gen_park_globe_spin()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
