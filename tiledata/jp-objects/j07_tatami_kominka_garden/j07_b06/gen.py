#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b06
(일본 정원 연못·잉어·석등·다리 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow;
    stepping-stones-p is a flat walkable Class C ground decal)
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


def _draw_garden_boulder(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    front_h: int = 3,
    moss_ratio: float = 0.45,
    dark_variant: bool = False,
    seed: int = 0,
) -> None:
    """
    Sculpts a 3/4 top-down Japanese garden river boulder with:
      - Opaque contact shadow
      - Chiseled shaded front stone face (front_h px)
      - Sunlit top-left rock plane
      - Optional velvety moss patches clinging to top-left/shoulder
    """
    if dark_variant:
        out = P["ibushi"][0]
        dk = P["ibushi"][1]
        md = P["ibushi"][2]
        lt = P["ibushi"][4]
        hi = P["ibushi"][5]
    else:
        out = P["stone"][0]
        dk = P["stone"][1]
        md = P["stone"][2]
        lt = P["stone"][4]
        hi = P["stone"][5]

    x_min = int(cx - rx - 2)
    x_max = int(cx + rx + 2)
    y_min = int(cy - ry - 2)
    y_max = int(cy + ry + front_h + 2)

    def in_rock_top(px: int, py: int) -> bool:
        dx = (px - cx) / max(rx, 0.5)
        dy = (py - cy) / max(ry, 0.5)
        # Subtle faceted rock perturbation
        wobble = 0.06 * math.sin((px * 1.7 + py * 2.3 + seed) * 0.9)
        return (dx * dx + dy * dy) <= (1.0 + wobble)

    # 1. Front vertical rock thickness (projected downward by front_h)
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if not in_rock_top(x, y):
                # Check if shifted upward hits rock top -> front face!
                hit_above = False
                depth_k = 0
                for k in range(1, front_h + 1):
                    if in_rock_top(x, y - k):
                        hit_above = True
                        depth_k = k
                        break
                if hit_above:
                    is_bottom = not in_rock_top(x, y + 1 - front_h) and depth_k == front_h
                    is_side = (not in_rock_top(x - 1, y - depth_k)) or (not in_rock_top(x + 1, y - depth_k))
                    if is_bottom or is_side:
                        c.set(x, y, out)
                    else:
                        fcol = md if (x < cx - rx * 0.15 and depth_k == 1) else dk
                        c.set(x, y, fcol)

    # 2. 3/4 Top rock plane + mossy patches
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if in_rock_top(x, y):
                edge_n = not in_rock_top(x, y - 1)
                edge_s = not in_rock_top(x, y + 1)
                edge_w = not in_rock_top(x - 1, y)
                edge_e = not in_rock_top(x + 1, y)
                if edge_n or edge_w or edge_e:
                    c.set(x, y, out)
                elif edge_s:
                    # Crisp 1px front-rim bevel between top plane and vertical front face
                    c.set(x, y, lt if x <= cx + 1 else md)
                else:
                    nx = (x - cx) / max(rx, 1.0)
                    ny = (y - cy) / max(ry, 1.0)
                    light = -nx * 0.65 - ny * 0.75
                    if light > 0.30:
                        col = hi
                    elif light > -0.18:
                        col = lt
                    else:
                        col = md
                    # Rock grain speckle
                    if ((x * 7 + y * 13 + seed) % 11) == 0 and col == lt:
                        col = hi if light > 0.05 else md

                    # Velvety moss patch on upper/left crown
                    if moss_ratio > 0.0:
                        m_score = -nx * 0.4 - ny * 0.7 + 0.22 * math.sin(x * 1.3 + seed)
                        if m_score > (1.0 - moss_ratio * 1.55):
                            col = P["moss"][4] if light > 0.22 else (P["moss"][3] if light > -0.1 else P["foliage"][2])
                            if ((x + y + seed) % 5) == 0 and light > 0.15:
                                col = P["foliage"][5]
                    c.set(x, y, col)


# ==============================================================================
# 1. jp-j07-koi-pond-bridge (64x48, 4x3, Class A)
# Ornamental Japanese garden koi pond rimmed with mossy river boulders, clear
# teal-blue water showing vibrant red-and-white kohaku and gold koi carp
# swimming around green lily pads and pink lotus.
# ==============================================================================
def gen_koi_pond_bridge() -> None:
    c = Canvas(64, 48)
    sh = P["kuro"][1]

    # Organic gourd/kidney Japanese koi pond math mask (two connected lobes)
    def pond_field(px: int, py: int) -> float:
        # Left wider lobe (cx=23, cy=24, rx=18.5, ry=13.5)
        d1 = ((px - 23.0) / 18.5) ** 2 + ((py - 24.5) / 13.5) ** 2
        # Right coving lobe (cx=43, cy=23, rx=15.5, ry=12.5)
        d2 = ((px - 43.0) / 15.5) ** 2 + ((py - 23.0) / 12.5) ** 2
        # Smooth union
        val = min(d1, d2)
        if 25 <= px <= 40:
            # Slight pinch at waist (x=33) like classic gourd-shaped shinji-ike pond
            bridge_blend = ((px - 33.0) / 13.0) ** 2 + ((py - 24.0) / 11.5) ** 2
            val = min(val, bridge_blend)
        return val

    # 1. Outer ground contact shadow beneath southern & eastern boulder ring
    for y in range(10, 47):
        for x in range(3, 62):
            if pond_field(x - 1, y - 4) <= 1.34:
                c.set(x, y, sh)

    # 2. Rear / North & Side Perimeter Mossy River Boulders (drawn BEFORE water inner bank or around rim)
    north_boulders = [
        (14, 9, 5.5, 3.6, 3, 0.65, False, 1),
        (23, 8, 5.8, 3.5, 3, 0.55, True, 2),
        (32, 9, 5.2, 3.3, 3, 0.70, False, 3),
        (41, 8, 5.8, 3.5, 3, 0.60, False, 4),
        (50, 9, 5.5, 3.6, 3, 0.50, True, 5),
        # Upper-left & upper-right bank boulders
        (8, 14, 4.8, 3.6, 3, 0.60, True, 6),
        (56, 14, 4.8, 3.6, 3, 0.55, False, 7),
        (6, 21, 4.5, 4.0, 3, 0.65, False, 8),
        (58, 20, 4.5, 3.8, 3, 0.60, True, 9),
        (6, 28, 4.8, 3.8, 4, 0.50, True, 10),
        (57, 27, 4.8, 3.8, 4, 0.65, False, 11),
    ]
    for args in north_boulders:
        _draw_garden_boulder(c, *args)

    # 3. Sunken 3/4 Pond Basin: Exposed wet stone north inner bank (4px deep!) + clear teal-blue water
    for y in range(9, 40):
        for x in range(6, 58):
            pf = pond_field(x, y)
            if pf <= 0.88:
                # Check distance from north shoreline (is y-1..y-4 outside water?)
                north_wall_depth = 0
                for dy in range(1, 5):
                    if pond_field(x, y - dy) > 0.88:
                        north_wall_depth = dy
                        break

                if north_wall_depth == 1:
                    # Crisp shoreline shadow / wet rock lip
                    c.set(x, y, P["flagstone"][0])
                elif north_wall_depth in (2, 3):
                    # Vertical 3/4 wet submerged stone bank visible along north shore!
                    wcol = P["flagstone"][2] if ((x + y) % 3 != 0 and x < 42) else P["flagstone"][1]
                    if (x * 5 + y) % 7 == 0:
                        wcol = P["moss"][1]
                    c.set(x, y, wcol)
                elif north_wall_depth == 4:
                    # Submerged shallow ledge transition into teal water
                    c.set(x, y, P["teal"][0])
                else:
                    # Clear Teal-Blue Koi Pond Water Depth Gradient
                    if pf > 0.70:
                        col = P["teal"][1]
                    elif pf > 0.44:
                        col = P["teal"][2]
                    else:
                        # Sunlit clear teal-cyan central water
                        col = P["teal"][3] if (x + y * 2) < 92 else P["teal"][2]
                    # Subtle dappled underwater river-pebble & caustic texture
                    if ((x * 7 + y * 11) % 19) == 0 and pf < 0.65:
                        col = P["glass"][4]
                    elif ((x * 13 + y * 5) % 23) == 0:
                        col = P["teal"][1]
                    c.set(x, y, col)

    # 4. Crisp Horizontal Water Surface Sparkles & Gentle Ripples
    for rx, ry, rlen in ((16, 17, 3), (38, 16, 4), (27, 30, 3), (47, 27, 2)):
        c.hline(rx, rx + rlen - 1, ry, P["teal"][4])
        c.set(rx + 1, ry, P["glass"][6])

    # 5. Vibrant Swimming Nishikigoi Carp (Kohaku Red-White, Golden Ogon, Tricolor Sanke)
    # (A) Large Prize Kohaku Koi (Red & White) curving gracefully center-left (x=17..29, y=20..26)
    # Underwater drop shadow (1px offset down-right in deep teal[0])
    for sx, sy in (
        (19, 25), (20, 25), (21, 25), (22, 24), (23, 24), (24, 24), (25, 24), (26, 25), (27, 26)
    ):
        c.set(sx, sy, P["teal"][0])
    # Streamlined white koi body curving toward upper-left head (18, 22) and forked tail (28..29, 24..25)
    kohaku_px = [
        # Head & nose pointing left-up
        (18, 22, P["white"][6]), (19, 21, P["white"][6]), (19, 22, P["red"][4]), (19, 23, P["white"][5]),
        # Plump mid-body with bold crimson Hi markings
        (20, 21, P["red"][4]), (20, 22, P["red"][4]), (20, 23, P["white"][6]),
        (21, 21, P["red"][5]), (21, 22, P["red"][3]), (21, 23, P["white"][5]),
        (22, 21, P["white"][6]), (22, 22, P["white"][6]), (22, 23, P["white"][4]),
        (23, 21, P["white"][6]), (23, 22, P["red"][4]), (23, 23, P["red"][3]),
        (24, 22, P["red"][4]), (24, 23, P["white"][6]),
        # Tapering caudal peduncle & graceful forked white tail fin
        (25, 22, P["white"][6]), (25, 23, P["white"][5]),
        (26, 23, P["white"][6]),
        (27, 22, P["white"][5]), (27, 24, P["white"][6]),
        (28, 22, P["glass"][6]), (28, 25, P["glass"][6]),
        # Translucent white pectoral fins splayed out!
        (20, 20, P["glass"][6]), (21, 24, P["glass"][6]),
    ]
    for kx, ky, kcol in kohaku_px:
        c.set(kx, ky, kcol)

    # (B) Golden Yamabuki Ogon Koi swimming right-ward in right lobe (x=35..45, y=21..26)
    for sx, sy in ((36, 25), (37, 25), (38, 25), (39, 24), (40, 24), (41, 24), (42, 24)):
        c.set(sx, sy, P["teal"][0])
    gold_koi_px = [
        # Forked golden tail on left (35..36) -> head on right (43..44)
        (35, 22, P["yellow"][4]), (35, 24, P["yellow"][3]),
        (36, 23, P["yellow"][4]),
        (37, 23, P["orange"][4]), (38, 22, P["yellow"][5]), (38, 23, P["orange"][3]),
        (39, 22, P["yellow"][5]), (39, 23, P["yellow"][4]),
        (40, 21, P["yellow"][5]), (40, 22, P["orange"][4]), (40, 23, P["yellow"][3]),
        (41, 21, P["yellow"][5]), (41, 22, P["yellow"][4]), (41, 23, P["orange"][3]),
        (42, 21, P["yellow"][5]), (42, 22, P["yellow"][4]),
        (43, 22, P["yellow"][5]),
        # Pectoral fins
        (41, 20, P["yellow"][4]), (41, 24, P["yellow"][4]),
    ]
    for kx, ky, kcol in gold_koi_px:
        c.set(kx, ky, kcol)

    # (C) Smaller Calico / Sanke Koi near center-upper water (x=28..34, y=16..19)
    sanke_px = [
        (28, 17, P["white"][6]), (29, 17, P["red"][4]), (29, 18, P["white"][5]),
        (30, 17, P["white"][6]), (30, 18, P["kuro"][1]),  # classic black sumi spot
        (31, 18, P["red"][4]), (32, 18, P["white"][6]),
        (33, 17, P["glass"][6]), (33, 19, P["glass"][6]),
    ]
    for kx, ky, kcol in sanke_px:
        c.set(kx, ky, kcol)

    # 6. Floating Green Notched Lily Pads & Blooming Pink Sacred Lotus
    def draw_lily_pad(lcx: int, lcy: int, rx: float, ry: float, notch_dir: str = "e") -> None:
        # Dark water shadow rim
        c.fill_ellipse(lcx, lcy + 1, rx, ry, P["teal"][0])
        c.fill_ellipse(lcx, lcy, rx, ry, P["foliage"][3])
        c.fill_ellipse(lcx - 0.5, lcy - 0.3, rx - 0.8, ry - 0.5, P["foliage"][4])
        c.set(lcx - 1, lcy - 1, P["foliage"][5])
        # Characteristic V-notch cut into lily pad
        if notch_dir == "e":
            c.set(int(lcx + rx), lcy, P["teal"][2])
            c.set(int(lcx + rx - 1), lcy, P["teal"][1])
        else:
            c.set(int(lcx - rx), lcy, P["teal"][2])
            c.set(int(lcx - rx + 1), lcy, P["teal"][1])

    # Left lily pad cluster + blooming pink lotus flower!
    draw_lily_pad(14, 27, 3.8, 2.3, "e")
    draw_lily_pad(19, 30, 3.0, 1.9, "w")
    # Blooming Pink Water Lily / Lotus atop pad at (14, 25..27)
    lotus_px = [
        (13, 26, P["pink"][3]), (14, 26, P["pink"][4]), (15, 26, P["pink"][3]),
        (12, 25, P["pink"][4]), (13, 25, P["pink"][5]), (14, 25, P["yellow"][5]), (15, 25, P["pink"][5]), (16, 25, P["pink"][3]),
        (13, 24, P["pink"][5]), (14, 24, P["white"][6]), (15, 24, P["pink"][4]),
    ]
    for lx, ly, lcol in lotus_px:
        c.set(lx, ly, lcol)

    # Right lily pad cluster + pink lotus bud
    draw_lily_pad(48, 19, 3.6, 2.2, "w")
    draw_lily_pad(45, 28, 3.8, 2.3, "e")
    # Small pink lotus blossom on lower-right pad (46, 26..27)
    for lx, ly, lcol in (
        (45, 27, P["pink"][3]), (46, 27, P["pink"][4]), (47, 27, P["pink"][3]),
        (45, 26, P["pink"][5]), (46, 26, P["yellow"][4]), (47, 26, P["pink"][4]),
        (46, 25, P["white"][6]),
    ):
        c.set(lx, ly, lcol)

    # 7. Foreground Southern Perimeter Mossy River Boulders + Flat Viewing/Stepping Slab (3/4 overlap!)
    # Overlapping the southern water shoreline with 4px top planes + 4px chiseled front faces!
    south_boulders = [
        (9, 34, 5.2, 3.6, 4, 0.55, False, 12),
        (17, 37, 5.8, 3.8, 4, 0.65, True, 13),
        (46, 37, 5.8, 3.7, 4, 0.60, False, 15),
        (54, 33, 5.2, 3.6, 4, 0.50, True, 16),
    ]
    for args in south_boulders:
        _draw_garden_boulder(c, *args)

    # Flat cut-granite garden viewing bridge-slab (kutsunugi/ishi-bashi ledge) spanning center-front bank (x=23..40, y=34..43)
    # Gives a crisp Class-A horizontal stone slab top plane (6px deep, y=34..39) + 4px front chiseled face (y=40..43)!
    c.fill_rect(23, 35, 40, 43, P["stone"][0])
    # Top cut-granite slab plane (y=34..39)
    for sy in range(34, 40):
        for sx in range(23, 41):
            if (sx in (23, 40) and sy in (34, 39)):
                continue
            if sy == 34 or sx in (23, 40):
                c.set(sx, sy, P["stone"][0])
            else:
                scol = P["stone"][5] if (sx + (sy - 34) * 2) < 36 else P["stone"][4]
                if (sx * 3 + sy * 7) % 11 == 0:
                    scol = P["stone"][6] if sx < 32 else P["stone"][3]
                c.set(sx, sy, scol)
    # 1px bright front chamfer edge at y=39 + 3px vertical chiseled granite front face y=40..42 + bottom outline y=43
    c.hline(24, 39, 39, P["stone"][6])
    c.hline(24, 39, 40, P["stone"][3])
    c.hline(24, 39, 41, P["stone"][2])
    c.hline(24, 39, 42, P["stone"][1])
    c.hline(24, 39, 43, P["stone"][0])
    # Soft moss tufts hugging corners of the stone viewing slab
    for mx, my in ((24, 35), (25, 35), (24, 36), (38, 38), (39, 38), (39, 37)):
        c.set(mx, my, P["moss"][4] if mx < 30 else P["moss"][3])

    # Lush Japanese shore fern & iris blades at upper-left & lower-right rocks
    fern_pts = [
        (10, 6, P["foliage"][4]), (9, 5, P["foliage"][5]), (11, 5, P["green"][4]), (12, 6, P["foliage"][3]),
        (53, 37, P["foliage"][4]), (55, 36, P["foliage"][5]), (56, 37, P["green"][3]), (54, 38, P["foliage"][2]),
    ]
    for fx, fy, fcol in fern_pts:
        c.set(fx, fy, fcol)

    c.save("jp-j07-koi-pond-bridge")


# ==============================================================================
# 2. jp-j07-drum-bridge-red (64x32, 4x2, Class A)
# Arched vermilion-red wooden Japanese garden taiko-bashi footbridge with
# curved rails and brass giboshi post finials spanning horizontally.
# ==============================================================================
def gen_drum_bridge_red() -> None:
    c = Canvas(64, 32)
    sh = P["kuro"][1]

    # Arch profile function across x=4..59 (rises 5px at center x=31.5)
    def arch_rise(x: int) -> int:
        t = (x - 31.5) / 27.5
        t = max(-1.0, min(1.0, t))
        return int(round(5.0 * (1.0 - t * t)))

    # 1. Ground / water-crossing contact shadow beneath arched bridge & stone abutments
    c.fill_rect(2, 26, 61, 29, sh)
    c.hline(6, 57, 30, sh)

    # 2. Left & Right Cut-Granite Bridge Abutment Piers (x=2..7 & x=56..61, y=14..28)
    for ax1, ax2 in ((2, 7), (56, 61)):
        # 3/4 stone pier top (y=14..22) + front stone block face (y=23..28)
        c.fill_rect(ax1, 14, ax2, 28, P["stone"][0])
        c.fill_rect(ax1 + 1, 15, ax2 - 1, 22, P["stone"][4])
        c.hline(ax1 + 1, ax2 - 1, 15, P["stone"][5])
        c.hline(ax1 + 1, ax2 - 1, 22, P["stone"][6])
        c.fill_rect(ax1 + 1, 23, ax2 - 1, 27, P["stone"][2])
        c.hline(ax1 + 1, ax2 - 1, 23, P["stone"][3])
        # Moss accent on pier corner
        c.set(ax1 + 1, 26, P["moss"][3])
        c.set(ax1 + 2, 27, P["moss"][2])

    # Vermilion-red lacquer & aged hinoki deck ramps
    r_out = P["red"][0]
    r_dk = P["red"][1]
    r_md = P["red"][2]
    r_br = P["red"][3]
    r_lt = P["red"][4]
    r_hi = P["red"][5]

    # 3. Rear Arched Vermilion Parapet Railing (north side of bridge, visible behind walkable deck!)
    # Rear deck edge sits at y_rear(x) = 14 - arch_rise(x) -> center y=9, ends y=14
    for x in range(5, 59):
        yr = 14 - arch_rise(x)
        # Top curved rear handrail (yr - 5 .. yr - 4)
        c.set(x, yr - 6, r_out)
        c.set(x, yr - 5, r_lt if x < 42 else r_br)
        c.set(x, yr - 4, r_md)
        # Middle horizontal rear rail (yr - 2)
        c.set(x, yr - 2, r_md)
        # Vertical rear balusters every 5px
        if x % 5 == 1:
            c.vline(x, yr - 3, yr - 1, r_dk)

    # Four Rear Newel Posts (Oyabashira) with gleaming brass Giboshi onion finials!
    post_xs = (6, 22, 41, 57)
    for px in post_xs:
        yr = 14 - arch_rise(px)
        # Red lacquer post (2px wide: px..px+1)
        c.fill_rect(px, yr - 6, px + 1, yr, r_md)
        c.vline(px, yr - 6, yr, r_br)
        # Brass Giboshi finial (yr - 9 .. yr - 7)
        c.hline(px, px + 1, yr - 7, P["yellow"][2])
        c.set(px, yr - 8, P["yellow"][5])
        c.set(px + 1, yr - 8, P["yellow"][3])
        c.set(px, yr - 9, P["straw"][5])

    # 4. Wide 3/4 Walkable Arched Wooden Bridge Deck (11px deep in Y: yr .. yr + 10!)
    # Unobstructed upper 7px of transverse hinoki planks + lower 4px peeking cleanly behind front rail!
    for x in range(4, 60):
        yr = 14 - arch_rise(x)
        yf = yr + 10
        for y in range(yr, yf + 1):
            if y == yr:
                # 1px shadow cast by rear curb onto deck boards
                c.set(x, y, P["wood"][1])
            elif x in (4, 59):
                # Entry threshold timber edge
                c.set(x, y, P["darkwood"][0])
            elif x % 4 == 0:
                # Transverse plank seam / anti-slip wooden cleat across the arched deck!
                c.set(x, y, P["wood"][2] if y < yr + 8 else P["wood"][1])
            else:
                # Sunlit weathered cypress bridge planks following arch curvature
                slope_light = (31.5 - x) * 0.4 + (yr + 5 - y) * 0.8
                if slope_light > 4.0:
                    col = P["cedar"][6]
                elif slope_light > -3.0:
                    col = P["cedar"][5]
                elif slope_light > -9.0:
                    col = P["cedar"][4]
                else:
                    col = P["cedar"][3]
                # Subtle horizontal wood-plank joint halfway across deck width
                if y == yr + 5 and (x // 4) % 2 == 0:
                    col = P["cedar"][3]
                c.set(x, y, col)

    # 5. Front Arched Structural Timber Stringer Fascia & Under-Bridge Arch Rib
    # Below front deck edge yf = yr + 10: vermilion arched side beam (yf .. yf+3) + dark arch rib (yf+4..yf+5)
    for x in range(5, 59):
        yr = 14 - arch_rise(x)
        yf = yr + 10
        c.set(x, yf, r_hi if x < 36 else r_lt)        # deck curb trim top
        c.set(x, yf + 1, r_br if x < 44 else r_md)    # vermilion fascia upper
        c.set(x, yf + 2, r_md if x < 44 else r_dk)    # vermilion fascia lower
        c.set(x, yf + 3, r_out)                       # bottom outline of red stringer
        # Brass decorative nail-head cover (kugikakushi) along the red arch stringer!
        if x in (11, 17, 27, 36, 46, 52):
            c.set(x, yf + 1, P["yellow"][4])
        # Dark structural curved timber rib underneath arch center
        if 9 <= x <= 54:
            c.set(x, yf + 4, P["darkwood"][1])
            if 13 <= x <= 50:
                c.set(x, yf + 5, P["darkwood"][0])

    # 6. Front Arched Vermilion Parapet Railing (foreshortened 4px height so wide wooden deck dominates!)
    for x in range(5, 59):
        yr = 14 - arch_rise(x)
        yf = yr + 10
        # Open vertical front balusters every 5px (cleanly letting deck planks show through!)
        if x % 5 == 1:
            c.vline(x, yf - 3, yf - 1, r_md)
        # Top curved front handrail (bright top bevel at yf - 4, red front face at yf - 3)
        c.set(x, yf - 4, r_hi if x < 38 else r_lt)
        c.set(x, yf - 3, r_br if x < 44 else r_md)

    # Four Front Newel Posts (Oyabashira) with gleaming brass Giboshi finials (foreground depth!)
    for px in post_xs:
        yr = 14 - arch_rise(px)
        yf = yr + 10
        # Outline around 2px wide vermilion newel post (px..px+1, yf-5..yf+2)
        c.vline(px - 1, yf - 5, yf + 2, r_out)
        c.vline(px + 2, yf - 5, yf + 2, r_out)
        c.vline(px, yf - 5, yf + 2, r_lt)
        c.vline(px + 1, yf - 5, yf + 2, r_br)
        c.hline(px, px + 1, yf + 3, r_out)
        # Gleaming brass Giboshi onion-bud finial crowning front post (yf - 8 .. yf - 6)
        c.hline(px - 1, px + 2, yf - 6, P["yellow"][1])
        c.hline(px, px + 1, yf - 6, P["yellow"][3])
        c.set(px - 1, yf - 7, P["yellow"][1])
        c.set(px, yf - 7, P["yellow"][5])
        c.set(px + 1, yf - 7, P["yellow"][4])
        c.set(px + 2, yf - 7, P["yellow"][1])
        c.set(px, yf - 8, P["yellow"][5])
        c.set(px + 1, yf - 8, P["yellow"][3])

    c.save("jp-j07-drum-bridge-red")


# ==============================================================================
# 3. jp-j07-shishi-odoshi-rock (48x32, 3x2, Class B)
# Iconic tilting green bamboo shishi-odoshi deer-scarer water spout trickling
# clear water into a mossy carved stone tsukubai basin ringed with dark wet
# pebbles and ferns.
# ==============================================================================
def gen_shishi_odoshi_rock() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # 1. Ground Contact Shadow & Wet Black River-Pebble Catchment Bed (gorota-ishi, x=4..44, y=17..30)
    c.fill_ellipse(25, 25, 20.5, 5.8, sh)
    c.fill_ellipse(24.5, 24.0, 19.5, 5.4, P["kuro"][0])

    # Individual wet dark pebbles across the sunken catchment bed
    pebble_centers = [
        (9, 23), (12, 25), (15, 26), (18, 27), (22, 28), (27, 28), (32, 28), (37, 27), (40, 25),
        (11, 21), (15, 22), (19, 24), (39, 22), (41, 23), (14, 28), (35, 28), (24, 29), (29, 29),
    ]
    for idx_p, (px, py) in enumerate(pebble_centers):
        p_lt = P["kuro"][4] if idx_p % 2 == 0 else P["ibushi"][3]
        p_dk = P["kuro"][2] if idx_p % 2 == 0 else P["ibushi"][1]
        c.set(px, py, p_lt)
        c.set(px + 1, py, p_dk)
        c.set(px, py + 1, p_dk)
        if idx_p % 4 == 0:
            c.set(px, py, P["coolwhite"][2])  # wet pebble glint

    # 2. Rear-Right Lush Green Garden Fern Fronds (x=35..45, y=7..20)
    fern_fronds = [
        # Arching leaflets radiating from (38, 17)
        [(38, 16), (39, 14), (40, 12), (42, 10), (44, 9)],
        [(37, 15), (38, 13), (39, 10), (40, 8), (41, 7)],
        [(39, 17), (41, 16), (43, 15), (45, 15)],
        [(36, 14), (36, 11), (37, 9)],
    ]
    for f_idx, stem in enumerate(fern_fronds):
        for s_i, (fx, fy) in enumerate(stem):
            col = P["foliage"][5] if s_i >= 3 else (P["foliage"][4] if f_idx % 2 == 0 else P["green"][3])
            c.set(fx, fy, col)
            # Pinnae side leaflets along frond
            if s_i in (1, 2, 3):
                c.set(fx - 1, fy + 1, P["foliage"][3])
                c.set(fx + 1, fy + 1, P["foliage"][2])

    # 3. Mossy Carved Granite Tsukubai Water Basin (center-right: cx=29, cy=18, rx=9.5, ry=5.2, front_h=6)
    _draw_garden_boulder(c, 29.0, 18.0, 9.5, 5.2, front_h=6, moss_ratio=0.65, dark_variant=False, seed=21)

    # Carved circular/oval water hollow recessed inside the Tsukubai boulder top (cx=29, cy=17.5, rx=5.8, ry=3.0)
    c.fill_ellipse(29.0, 17.3, 6.0, 3.2, P["stone"][1])       # carved inner stone bevel
    c.fill_ellipse(29.0, 17.8, 5.6, 2.8, P["teal"][1])        # deep clear basin water
    c.fill_ellipse(29.0, 18.0, 4.4, 2.1, P["teal"][2])
    # Exposed wet inner north rim wall (y=15..16) for crisp 3/4 sunken depth!
    c.hline(25, 33, 15, P["flagstone"][1])
    c.hline(26, 32, 16, P["teal"][0])
    # Concentric sparkling water ripple rings around droplet splash point (26, 18)!
    c.stroke_ellipse(26.5, 18.0, 2.8, 1.4, P["teal"][4])
    c.set(26, 18, P["white"][6])
    c.set(27, 18, P["glass"][6])
    c.set(31, 18, P["teal"][4])

    # 4. Small Striking Stone (makura-ishi) under rear tail of bamboo rocker (x=7..12, y=20..25)
    _draw_garden_boulder(c, 9.5, 21.5, 3.0, 2.0, front_h=3, moss_ratio=0.4, dark_variant=True, seed=5)

    # 5. Tall Bamboo Water Supply Post & Angled Spout (Kakehi, x=9..21, y=2..21)
    bm_out = P["foliage"][0]
    bm_dk = P["foliage"][2]
    bm_md = P["foliage"][3]
    bm_lt = P["foliage"][4]
    bm_hi = P["foliage"][5]
    bm_node = P["moss"][5]

    # Upright bamboo water standpipe (x=10..13, y=3..20)
    for y in range(3, 21):
        c.set(10, y, bm_out)
        c.set(11, y, bm_hi if y % 6 != 0 else bm_node)
        c.set(12, y, bm_md if y % 6 != 0 else P["moss"][3])
        c.set(13, y, bm_out)
    # Elliptical bamboo top cap at y=2..3
    c.hline(10, 13, 2, bm_out)
    c.hline(11, 12, 3, P["straw"][4])

    # Horizontal/slightly-angled upper bamboo feed spout jutting right (x=12..21, y=6..8)
    for x in range(12, 21):
        yy = 6 if x < 17 else 7
        c.set(x, yy - 1, bm_out)
        c.set(x, yy, bm_hi if x != 16 else bm_node)
        c.set(x, yy + 1, bm_dk)
        c.set(x, yy + 2, bm_out)
    # Bevel-cut bamboo spout tip at x=21, y=7..8
    c.set(21, 7, P["straw"][5])
    c.set(21, 8, bm_dk)

    # 6. Tilting Shishi-Odoshi Bamboo Rocker Tube & Twin Pivot Posts (x=8..25, y=12..26)
    # Rear pivot post (x=15..16, y=11..23) drawn behind rocker tube
    c.vline(15, 11, 23, bm_dk)
    c.vline(16, 11, 23, bm_out)

    # Tilting green bamboo rocker cylinder (from lower-left tail (8, 18) up-right to beveled open mouth (24, 13))
    for dx_i in range(0, 17):
        rx = 8 + dx_i
        ry = 18 - (dx_i * 5) // 16
        is_node = dx_i in (4, 11)
        c.set(rx, ry - 1, bm_out)
        c.set(rx, ry, bm_node if is_node else bm_hi)
        c.set(rx, ry + 1, P["moss"][3] if is_node else bm_lt)
        c.set(rx, ry + 2, bm_dk)
        c.set(rx, ry + 3, bm_out)

    # Diagonal sliced hollow bamboo mouth at right tip (x=23..25, y=13..15) showing pale inner bamboo & water!
    c.set(24, 13, P["straw"][5])
    c.set(25, 13, P["straw"][4])
    c.set(24, 14, P["teal"][4])
    c.set(25, 14, P["straw"][3])
    c.set(25, 15, bm_out)

    # Foreground twin pivot post (x=16..18, y=12..26) + traditional black palm-twine cross-knot (kuro[0])!
    for y in range(13, 27):
        c.set(16, y, bm_out)
        c.set(17, y, bm_lt if y != 19 else bm_node)
        c.set(18, y, bm_out)
    # Black shuro-nawa twine binding at pivot axle (x=16..18, y=15..16)
    c.fill_rect(16, 15, 18, 16, P["kuro"][0])
    c.set(17, 15, P["kuro"][2])

    # 7. Trickling Crystal Water Stream: upper spout (21, 8..12) -> rocker mouth -> dripping into Tsukubai (26, 15..18)!
    c.vline(21, 9, 12, P["glass"][6])
    c.set(22, 11, P["white"][6])
    c.set(22, 13, P["teal"][5])
    # Trickling water droplets falling from bamboo rocker lip into the stone basin ripples!
    c.set(25, 15, P["white"][6])
    c.set(26, 16, P["glass"][6])
    c.set(26, 17, P["teal"][5])

    # Small front-left moss & fern tuft accent (x=4..8, y=21..26)
    for fx, fy, fcol in (
        (5, 24, P["foliage"][3]), (6, 23, P["foliage"][4]), (4, 23, P["green"][4]),
        (6, 25, P["moss"][3]), (7, 25, P["moss"][4]), (5, 22, P["foliage"][5]),
    ):
        c.set(fx, fy, fcol)

    c.save("jp-j07-shishi-odoshi-rock")


# ==============================================================================
# 4. jp-j07-yukimi-lantern (32x32, 2x2, Class B)
# Classic low wide-umbrella snow-viewing granite stone garden lantern
# (yukimi-doro) standing on three curved stone legs with warm glowing paper
# firebox.
# ==============================================================================
def gen_yukimi_lantern() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # 1. Ground Contact Shadow & Mossy Footing Cushions under the 3 Arched Legs
    c.fill_ellipse(16.0, 27.6, 10.8, 2.8, sh)
    for mx, my, mcol in (
        (6, 27, P["moss"][2]), (7, 28, P["foliage"][2]), (10, 27, P["moss"][3]),
        (21, 27, P["moss"][2]), (24, 28, P["foliage"][2]), (25, 27, P["moss"][2]),
        (14, 25, P["foliage"][1]), (17, 25, P["foliage"][1]),
    ):
        c.set(mx, my, mcol)

    # 2. Three Arched Granite Legs (Ashi: 1 rear-center shaded leg + 2 splayed curved front legs!)
    # Rear-center leg (x=14..17, y=22..25, recessed higher & darker for crisp 3/4 tripod depth!)
    c.fill_rect(14, 22, 17, 25, st_out)
    c.fill_rect(15, 22, 16, 24, st_2)

    # Front-left curved stone leg splaying gracefully down-left from (10..12, 22) to foot (6..9, 27..28)
    fl_leg = [
        (10, 22, st_out), (11, 22, st_4), (12, 22, st_3), (13, 22, st_out),
        (9, 23, st_out), (10, 23, st_5), (11, 23, st_4), (12, 23, st_out),
        (8, 24, st_out), (9, 24, st_5), (10, 24, st_4), (11, 24, st_out),
        (7, 25, st_out), (8, 25, st_6), (9, 25, st_4), (10, 25, st_out),
        (6, 26, st_out), (7, 26, st_5), (8, 26, st_4), (9, 26, st_out),
        (6, 27, st_out), (7, 27, st_5), (8, 27, st_3), (9, 27, st_out),
        (6, 28, st_out), (7, 28, st_out), (8, 28, st_out),
    ]
    for lx, ly, lcol in fl_leg:
        c.set(lx, ly, lcol)

    # Front-right curved stone leg splaying gracefully down-right from (18..21, 22) to foot (22..25, 27..28)
    fr_leg = [
        (18, 22, st_out), (19, 22, st_3), (20, 22, st_2), (21, 22, st_out),
        (19, 23, st_out), (20, 23, st_4), (21, 23, st_2), (22, 23, st_out),
        (20, 24, st_out), (21, 24, st_4), (22, 24, st_2), (23, 24, st_out),
        (21, 25, st_out), (22, 25, st_4), (23, 25, st_2), (24, 25, st_out),
        (22, 26, st_out), (23, 26, st_3), (24, 26, st_2), (25, 26, st_out),
        (22, 27, st_out), (23, 27, st_3), (24, 27, st_1), (25, 27, st_out),
        (23, 28, st_out), (24, 28, st_out), (25, 28, st_out),
    ]
    for lx, ly, lcol in fr_leg:
        c.set(lx, ly, lcol)

    # 3. Carved Hexagonal Middle Stone Platform (Chudai, x=8..23, y=20..22)
    c.hline(9, 22, 20, st_5)
    c.hline(8, 23, 21, st_3)
    c.set(8, 21, st_out)
    c.set(23, 21, st_out)
    c.hline(9, 22, 22, st_out)
    # Warm lantern light spill reflecting onto middle stone ledge!
    c.hline(13, 18, 20, P["cream"][4])

    # 4. Hexagonal Carved Firebox (Hibukuro) with Warm Glowing Paper Windows (x=10..21, y=14..19)
    c.fill_rect(10, 14, 21, 19, st_out)
    # Left angled facet window (x=11..12, y=15..18)
    c.vline(11, 15, 18, st_4)
    c.vline(12, 15, 18, P["orange"][4])
    c.set(12, 16, P["yellow"][4])
    # Stone front-left & front-right colonnette pillars (x=13 and x=18)
    c.vline(13, 14, 19, st_4)
    c.vline(18, 14, 19, st_2)
    # Wide central glowing paper shoji firebox window (x=14..17, y=15..18)
    c.fill_rect(14, 15, 17, 18, P["yellow"][4])
    c.fill_rect(15, 16, 16, 17, P["yellow"][5])
    c.hline(14, 17, 15, P["orange"][3])  # eave shadow across top of firebox window
    # Delicate stone moon/lattice bar across glowing window
    c.vline(15, 15, 18, P["orange"][4])
    # Right angled facet (x=19..20, y=15..18)
    c.vline(19, 15, 18, P["orange"][3])
    c.vline(20, 15, 18, st_2)
    # 1px dark underside roof shadow at y=14
    c.hline(10, 21, 14, st_1)

    # 5. Iconic Wide Hexagonal Umbrella Snow-Viewing Stone Roof (Kasa, x=3..28, y=5..14)
    # Deep 9px visible 3/4 top surface (y=5..13) with 6 radial ribs & upturned warabite tips!
    for y in range(5, 14):
        # Umbrella half-width expands smoothly from apex (y=5, hw=3) to wide eave brim (y=11..12, hw=12.5)
        if y == 5:
            hw = 3
        elif y == 6:
            hw = 6
        elif y == 7:
            hw = 8
        elif y == 8:
            hw = 10
        elif y in (9, 10):
            hw = 11
        elif y in (11, 12):
            hw = 12
        else:
            hw = 10  # hexagonal front facet eave lip at y=13

        x1 = 16 - hw - 1
        x2 = 15 + hw + 1
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or (y == 5 and x in (x1 + 1, x2 - 1)):
                c.set(x, y, st_out)
            elif y == 13:
                # Front hexagonal brim edge highlight & outline
                c.set(x, y, st_6 if x < 18 else st_4)
            elif y == 12 and (x <= x1 + 3 or x >= x2 - 3):
                # Left & right angled hexagonal brim bevels
                c.set(x, y, st_5 if x < 16 else st_3)
            else:
                # 3/4 top-left sunlit sculpted granite umbrella facets
                dx = x - 15.5
                dy = y - 8.5
                if dx + dy * 1.2 < -3.5:
                    col = st_6
                elif dx + dy * 1.1 < 3.5:
                    col = st_5
                elif dx < 6.5:
                    col = st_4
                else:
                    col = st_3
                # Subtle radial hexagonal rib ridges fanning from (15.5, 5)
                if (y >= 7) and (
                    abs((x - 15.5) - (y - 5) * 0.95) < 0.65
                    or abs((x - 15.5) + (y - 5) * 0.95) < 0.65
                    or x == 15
                ):
                    col = st_6 if x <= 16 else st_4
                c.set(x, y, col)

    # Bottom outline under front umbrella brim so firebox contrast is razor-crisp
    c.hline(5, 26, 14, st_out)
    c.hline(3, 5, 13, st_out)
    c.hline(26, 28, 13, st_out)
    # Upturned scroll tips (warabite) at far left (3, 10..11) and far right (28, 10..11)
    c.set(3, 10, st_5)
    c.set(3, 11, st_out)
    c.set(28, 10, st_3)
    c.set(28, 11, st_out)

    # Soft garden moss touches on weathered granite umbrella slope
    for mx, my, mcol in (
        (21, 8, P["moss"][3]), (22, 8, P["moss"][4]), (22, 9, P["moss"][3]), (23, 9, P["moss"][2]),
        (9, 10, P["moss"][4]), (10, 10, P["moss"][3]),
    ):
        c.set(mx, my, mcol)

    # 6. Carved Lotus-Bud Finial (Hoju, x=14..17, y=2..5) crowning apex
    c.hline(14, 17, 5, st_2)
    c.hline(14, 17, 4, st_4)
    c.set(14, 4, st_out)
    c.set(17, 4, st_out)
    c.set(15, 3, st_6)
    c.set(16, 3, st_4)
    c.set(14, 3, st_out)
    c.set(17, 3, st_out)
    c.hline(15, 16, 2, st_out)

    c.save("jp-j07-yukimi-lantern")


# ==============================================================================
# 5. jp-j07-kasuga-lantern-moss (32x48, 2x3, Class A)
# Tall weathered granite Kasuga garden lantern accented with soft green moss
# patches, hexagonal carved firebox and curved stone pagoda cap.
# ==============================================================================
def gen_kasuga_lantern_moss() -> None:
    c = Canvas(32, 48)
    sh = P["kuro"][1]

    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # 1. Ground Contact Shadow (y=43..46)
    c.fill_ellipse(16.5, 44.2, 11.0, 2.8, sh)

    # 2. Class A Hexagonal Stepped Granite Plinth Base (Kiso, x=6..25, y=36..45)
    # 5px visible 3/4 hexagonal stone top plane (y=36..40) + 4px carved vertical plinth front (y=41..44)
    c.fill_rect(6, 37, 25, 44, st_out)
    c.hline(8, 23, 36, st_out)
    c.hline(8, 23, 45, st_out)
    # Top 3/4 stone platform plane (y=37..40)
    for y in range(37, 41):
        x1 = 8 if y == 37 else 7
        x2 = 23 if y == 37 else 24
        for x in range(x1, x2 + 1):
            col = st_5 if (x + (y - 37) * 2) < 19 else st_4
            c.set(x, y, col)
    # Crisp 1px front chamfer highlight at y=40
    c.hline(8, 21, 40, st_6)
    # Vertical front plinth face (y=41..44) with carved recessed panel moldings
    for y in range(41, 45):
        for x in range(7, 25):
            col = st_3 if x < 16 else st_2
            if y in (42, 43) and x in (10, 11, 14, 15, 16, 17, 20, 21):
                col = st_2 if x < 16 else st_1
            c.set(x, y, col)
    # Carved lotus collar pad (kaeribana) cradling the base of the column (x=10..21, y=35..38)
    c.fill_rect(10, 36, 21, 38, st_out)
    c.hline(11, 20, 36, st_5)
    c.hline(11, 20, 37, st_3)
    c.set(12, 37, st_5)
    c.set(15, 37, st_5)
    c.set(18, 37, st_4)

    # Lush creeping green moss hugging the base plinth corners!
    base_moss = [
        (7, 39, P["moss"][3]), (8, 39, P["moss"][4]), (8, 40, P["moss"][4]),
        (7, 41, P["moss"][3]), (8, 41, P["moss"][3]), (9, 42, P["moss"][2]),
        (7, 43, P["foliage"][2]), (8, 43, P["moss"][2]), (9, 44, P["foliage"][2]),
        (21, 43, P["moss"][2]), (22, 42, P["moss"][3]), (23, 43, P["foliage"][2]), (22, 44, P["foliage"][1]),
    ]
    for mx, my, mcol in base_moss:
        c.set(mx, my, mcol)

    # 3. Cylindrical Granite Column Shaft (Sao, x=11..20, y=24..36)
    for y in range(24, 36):
        is_ring = y in (29, 30)  # central carved nodal ring (fushi)
        x_off = 1 if is_ring else 0
        c.set(11 - x_off, y, st_out)
        c.set(20 + x_off, y, st_out)
        for x in range(12 - x_off, 20 + x_off):
            if x <= 13:
                col = st_6 if is_ring else st_5
            elif x <= 16:
                col = st_5 if is_ring else st_4
            elif x <= 18:
                col = st_3
            else:
                col = st_2
            c.set(x, y, col)
    # Moss patch clinging to mid-column ring
    for mx, my, mcol in ((12, 29, P["moss"][4]), (13, 30, P["moss"][3]), (14, 30, P["moss"][4]), (13, 31, P["foliage"][3])):
        c.set(mx, my, mcol)

    # 4. Flared Hexagonal Middle Platform (Chudai, x=7..24, y=20..24) with carved lotus petals
    c.hline(9, 22, 24, st_out)
    c.hline(8, 23, 23, st_2)
    c.hline(9, 17, 23, st_3)
    c.hline(7, 24, 22, st_4)
    c.set(7, 22, st_out)
    c.set(24, 22, st_out)
    # 2px visible 3/4 upper ledge + front lip of chudai (y=20..21)
    c.hline(7, 24, 20, st_out)
    c.hline(8, 23, 20, st_5)
    c.hline(7, 24, 21, st_6)
    c.hline(17, 23, 21, st_4)
    c.set(7, 21, st_out)
    c.set(24, 21, st_out)
    # Moss accent on right chudai ledge
    c.set(21, 20, P["moss"][3])
    c.set(22, 21, P["moss"][4])

    # 5. Hexagonal Carved Firebox (Hibukuro, x=9..22, y=13..19)
    # Features stone colonnettes, carved deer/cloud side panel & warm amber lantern glow
    c.fill_rect(9, 13, 22, 19, st_out)
    # Left angled facet (x=10..11, y=14..18)
    c.vline(10, 14, 18, st_4)
    c.vline(11, 14, 18, P["cream"][4])
    c.set(11, 16, P["yellow"][4])
    # Front-left & front-right granite pillars (x=12 and x=19)
    c.vline(12, 14, 19, st_5)
    c.vline(19, 14, 19, st_3)
    # Central firebox window (x=13..18, y=14..18): stone lattice frame + warm candle glow
    c.fill_rect(13, 14, 18, 18, P["cream"][5])
    c.fill_rect(14, 15, 17, 17, P["yellow"][4])
    c.fill_rect(15, 16, 16, 17, P["yellow"][5])
    # Stone lattice crossbars & lower carved kick-rail
    c.hline(13, 18, 18, st_4)
    c.vline(15, 14, 17, st_3)
    c.hline(13, 18, 14, st_1)  # deep eave shadow under pagoda roof
    # Right angled facet (x=20..21, y=14..18)
    c.vline(20, 14, 18, P["orange"][3])
    c.vline(21, 14, 18, st_2)

    # 6. Class A Curved Pagoda Stone Roof Cap (Kasa, x=4..27, y=6..13)
    # 7px visible 3/4 curved granite roof surface (y=6..12) + front eave lip (y=13) + upturned warabite scrolls!
    roof_widths = {
        6: 3,
        7: 5,
        8: 7,
        9: 9,
        10: 10,
        11: 11,
        12: 11,
    }
    for y, hw in roof_widths.items():
        x1 = 16 - hw - 1
        x2 = 15 + hw + 1
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.set(x, y, st_out)
            else:
                dx = x - 15.5
                if dx < -3.0:
                    col = st_6 if y <= 10 else st_5
                elif dx < 2.5:
                    col = st_5 if y <= 10 else st_4
                elif dx < 6.5:
                    col = st_4 if y <= 9 else st_3
                else:
                    col = st_2
                # Carved hip scroll ribs (kudarimune)
                if abs(dx + (y - 6) * 1.1) < 0.7:
                    col = st_6
                elif abs(dx - (y - 6) * 1.1) < 0.7:
                    col = st_4
                c.set(x, y, col)

    # Upturned hexagonal corner scroll tips (warabite) at (4..5, 10..12) & (26..27, 10..12)
    c.set(4, 10, st_6)
    c.set(4, 11, st_5)
    c.set(4, 12, st_out)
    c.set(27, 10, st_3)
    c.set(27, 11, st_2)
    c.set(27, 12, st_out)

    # Crisp front eave brim (y=12..13)
    c.hline(6, 17, 12, st_6)
    c.hline(18, 25, 12, st_4)
    c.hline(5, 26, 13, st_out)

    # Rich velvety emerald moss draped organically across the weathered pagoda roof!
    roof_moss = [
        (10, 8, P["moss"][4]), (11, 8, P["moss"][5]), (12, 8, P["moss"][4]),
        (9, 9, P["moss"][4]), (10, 9, P["foliage"][4]), (11, 9, P["moss"][3]),
        (8, 10, P["moss"][3]), (9, 10, P["foliage"][3]),
        (18, 9, P["moss"][3]), (19, 9, P["moss"][4]), (20, 10, P["moss"][3]),
        (21, 10, P["foliage"][3]), (22, 11, P["moss"][2]), (23, 11, P["foliage"][2]),
    ]
    for mx, my, mcol in roof_moss:
        c.set(mx, my, mcol)

    # 7. Carved Sacred Jewel Finial (Hoju & Ukebana Lotus Base, x=13..18, y=1..6)
    c.hline(13, 18, 6, st_out)
    c.hline(14, 17, 5, st_4)
    c.set(13, 5, st_out)
    c.set(18, 5, st_out)
    # Onion-shaped stone jewel (y=2..4)
    c.fill_rect(14, 3, 17, 4, st_5)
    c.set(14, 3, st_6)
    c.set(17, 4, st_3)
    c.vline(13, 3, 4, st_out)
    c.vline(18, 3, 4, st_out)
    c.hline(15, 16, 2, st_6)
    c.set(14, 2, st_out)
    c.set(17, 2, st_out)
    c.hline(15, 16, 1, st_out)

    c.save("jp-j07-kasuga-lantern-moss")


# ==============================================================================
# 6. jp-j07-stepping-stones-p (48x32, 3x2, Class C)
# Flat walkable ground decal of five irregular natural grey-slate tobiishi
# garden stepping stones arranged in a gentle curve amidst emerald moss patches.
# ==============================================================================
def gen_stepping_stones_p() -> None:
    c = Canvas(48, 32)

    # 5 irregular natural slate stepping stones arranged in an authentic Japanese tea-garden chidori curve:
    # (cx, cy, rx, ry, seed, dark_slate)
    stones = [
        (8.0, 19.5, 5.2, 3.5, 3, False),
        (16.5, 11.5, 4.8, 3.2, 7, True),
        (25.0, 19.0, 6.0, 4.0, 11, False),  # central anchor stepping slab (garanseki)
        (33.5, 11.0, 4.9, 3.3, 15, False),
        (40.5, 19.0, 5.0, 3.5, 19, True),
    ]

    # 1. Soft Emerald Roji Moss Patches & Cushions Nestling the Path (walkable low-profile decal!)
    moss_patches = [
        (11.5, 16.5, 5.5, 3.6),
        (20.5, 15.0, 6.2, 4.0),
        (29.5, 15.0, 6.0, 3.8),
        (37.0, 15.5, 5.5, 3.6),
        (7.5, 22.0, 4.8, 2.5),
        (25.0, 22.0, 5.8, 2.8),
        (40.5, 21.8, 4.8, 2.5),
        (16.5, 14.0, 4.6, 2.4),
        (33.5, 13.5, 4.6, 2.4),
    ]
    for mcx, mcy, mrx, mry in moss_patches:
        for y in range(int(mcy - mry - 2), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 2), int(mcx + mrx + 2)):
                dx = (x - mcx) / mrx
                dy = (y - mcy) / mry
                wob = 0.14 * math.sin(x * 1.5 + y * 2.1)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 + wob:
                    # Cluster-textured velvety emerald moss (low-to-moderate contrast for walkability)
                    cl = (x // 2 + y // 2) % 3
                    if d2 > 0.78 + wob:
                        col = P["foliage"][1]
                    elif y < mcy - 0.5 and cl == 0:
                        col = P["moss"][4]
                    elif cl == 1:
                        col = P["lawn"][3]
                    else:
                        col = P["foliage"][3]
                    if (x * 5 + y * 3) % 13 == 0 and d2 < 0.65:
                        col = P["lawn"][4]
                    c.set(x, y, col)

    # Tiny decorative river pebbles tucked into moss margins
    for px, py in ((13, 21), (20, 11), (30, 21), (36, 18), (12, 13)):
        c.set(px, py, P["ibushi"][4])
        c.set(px + 1, py, P["ibushi"][2])

    # 2. Five Flat Walkable Natural Grey-Slate Tobiishi Stepping Stones (1px slim 3/4 rim thickness)
    for scx, scy, srx, sry, seed, is_dark in stones:
        if is_dark:
            s_out = P["ibushi"][1]
            s_rim = P["ibushi"][2]
            s_md = P["ibushi"][4]
            s_lt = P["ibushi"][5]
        else:
            s_out = P["flagstone"][1]
            s_rim = P["flagstone"][2]
            s_md = P["flagstone"][3]
            s_lt = P["flagstone"][4]

        def in_slab(px: int, py: int) -> bool:
            dx = (px - scx) / srx
            dy = (py - scy) / sry
            # Organic natural split-slate polygon silhouette
            ang_wob = 0.09 * math.sin(px * 1.2 + seed) + 0.07 * math.cos(py * 1.6 - seed)
            return (dx * dx + dy * dy) <= (1.0 + ang_wob)

        # 1px slim southern stone thickness + moss-nestled shadow edge (y+1)
        for y in range(int(scy - sry - 2), int(scy + sry + 3)):
            for x in range(int(scx - srx - 2), int(scx + srx + 3)):
                if not in_slab(x, y) and in_slab(x, y - 1):
                    c.set(x, y, s_out)

        # Smooth walkable flat slate top surface
        for y in range(int(scy - sry - 2), int(scy + sry + 2)):
            for x in range(int(scx - srx - 2), int(scx + srx + 2)):
                if in_slab(x, y):
                    e_n = not in_slab(x, y - 1)
                    e_s = not in_slab(x, y + 1)
                    e_w = not in_slab(x - 1, y)
                    e_e = not in_slab(x + 1, y)
                    if e_n or e_w or e_e:
                        c.set(x, y, s_out)
                    elif e_s:
                        # Subtle 1px front slate bevel
                        c.set(x, y, s_rim)
                    else:
                        # Flat calm slate grain (walkable decal friendly)
                        col = s_lt if (x - scx) + (y - scy) * 1.4 < 0.8 else s_md
                        if ((x * 3 + y * 5 + seed) % 9) == 0:
                            col = s_md if col == s_lt else s_lt
                        c.set(x, y, col)

    c.save("jp-j07-stepping-stones-p")


# ==============================================================================
# 7. jp-j07-karesansui-rock-g (64x48, 4x3, Class A)
# Zen karesansui dry rock garden patch with pale white gravel raked into
# concentric ripples around a triad of dark mossy standing boulders.
# ==============================================================================
def gen_karesansui_rock_g() -> None:
    c = Canvas(64, 48)
    sh = P["kuro"][1]

    # 1. Ground Contact Shadow under Cut-Stone Zen Garden Curb Frame
    c.fill_rect(3, 44, 61, 46, sh)
    c.hline(5, 59, 47, sh)

    # 2. Weathered Cut-Granite / Dark Garden Curb Border (ishi-waku, x=2..61, y=7..45)
    # Provides crisp Class-A architectural 3/4 border (2px curb top + 3px front chiseled stone face y=42..45)
    cb_out = P["ibushi"][0]
    cb_dk = P["ibushi"][1]
    cb_md = P["ibushi"][3]
    cb_lt = P["ibushi"][4]
    cb_hi = P["ibushi"][5]

    c.fill_rect(2, 7, 61, 45, cb_out)
    # Rear stone curb bar (y=7..9)
    c.hline(3, 60, 8, cb_hi)
    c.hline(3, 60, 9, cb_dk)
    # Left & Right stone curb bars (x=2..4 & x=59..61)
    for y in range(8, 43):
        c.set(3, y, cb_hi if y % 9 != 0 else cb_md)
        c.set(4, y, cb_md)
        c.set(59, y, cb_lt)
        c.set(60, y, cb_md if y % 9 != 0 else cb_dk)
    # Ashlar stone block joints along front & rear curbs
    # Front stone curb (top bevel y=41..42, chiseled 3/4 vertical front face y=43..44, bottom outline y=45)
    c.hline(3, 60, 41, cb_hi)
    c.hline(3, 60, 42, cb_lt)
    c.hline(3, 60, 43, cb_md)
    c.hline(3, 60, 44, cb_dk)
    for jx in (14, 26, 38, 50):
        c.vline(jx, 8, 9, cb_out)
        c.vline(jx, 41, 44, cb_out)
        c.vline(jx + 1, 41, 43, cb_hi)

    # 3. Pale Shirakawa White Granite Gravel Field Raked into Concentric Zen Samon Ripples (x=5..58, y=10..40)
    gr_trough = P["coolwhite"][2]
    gr_mid = P["coolwhite"][4]
    gr_lt = P["white"][5]
    gr_crest = P["white"][6]

    for y in range(10, 41):
        for x in range(5, 59):
            # Distance to the central triad moss island (elliptical metric around cx=31, cy=26)
            d_main = math.hypot((x - 30.5) / 1.45, (y - 25.5) / 0.90)
            d_right = math.hypot((x - 41.5) / 1.25, (y - 27.5) / 0.85)
            d_ring = min(d_main, d_right + 2.0)

            if d_ring <= 19.2:
                # Concentric oval Zen ripple rings (3px wavelength: crest -> mid -> trough)
                phase = int(round(d_ring)) % 3
                if phase == 0:
                    col = gr_crest
                elif phase == 1:
                    col = gr_lt if y <= 26 else gr_mid
                else:
                    col = gr_trough
            else:
                # Outer straight horizontal Zen wave rake lines (samon)
                phase = (y - 10) % 3
                if phase == 0:
                    col = gr_crest
                elif phase == 1:
                    col = gr_lt
                else:
                    col = gr_trough

            # Subtle fine granite crystal sparkle without breaking rake pattern
            if (x * 11 + y * 7) % 17 == 0 and col == gr_lt:
                col = gr_crest
            # 1px inner curb shadow along top & left inside gravel bed
            if y == 10 or x == 5:
                col = P["coolwhite"][1]
            c.set(x, y, col)

    # 4. Velvety Emerald Moss Island Cushion (koke-jima) Anchoring the Rock Triad (x=14..49, y=22..35)
    for y in range(21, 36):
        for x in range(13, 50):
            d1 = ((x - 28.0) / 13.5) ** 2 + ((y - 28.0) / 5.8) ** 2
            d2 = ((x - 40.5) / 8.5) ** 2 + ((y - 29.0) / 4.6) ** 2
            dm = min(d1, d2)
            if dm <= 1.0:
                if dm > 0.80:
                    mcol = P["foliage"][1] if y >= 29 else P["moss"][2]
                elif y < 27 and (x + y) % 2 == 0:
                    mcol = P["moss"][4]
                elif (x * 3 + y) % 4 == 0:
                    mcol = P["foliage"][4]
                else:
                    mcol = P["moss"][3]
                c.set(x, y, mcol)

    # 5. Zen Sanzon-seki Triad of Three Craggy Standing Mossy Boulders!
    rk_out = P["kuro"][0]
    rk_1 = P["ibushi"][1]
    rk_2 = P["ibushi"][2]
    rk_3 = P["ibushi"][3]
    rk_4 = P["ibushi"][4]
    rk_5 = P["ibushi"][5]

    # --- (A) Tall Central Standing Craggy Zen Rock (Chu-son, x=23..37, y=4..31) ---
    # Angular sculptural mountain-peak boulder with visible 3/4 upper shoulder facets + vertical chiseled crags!
    for y in range(4, 32):
        if y == 4:
            x1, x2 = 29, 31
        elif y == 5:
            x1, x2 = 28, 33
        elif y <= 7:
            x1, x2 = 27, 34
        elif y <= 10:
            x1, x2 = 25, 35
        elif y <= 15:
            x1, x2 = 24, 36
        else:
            x1, x2 = 23, 37

        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (4, 31):
                c.set(x, y, rk_out)
            else:
                # 3/4 top-left sunlit rock facets vs diagonal crag shadow planes
                ridge_x = 30 - (y - 5) // 4  # central vertical crag ridge shifting slightly left
                if y <= 9 and x <= ridge_x + 2:
                    # Upper 3/4 slanted table/crown facet catching sky light!
                    col = rk_5 if x <= ridge_x else rk_4
                elif x < ridge_x:
                    # Left sunlit vertical rock face
                    col = rk_4 if (x + y) % 7 != 0 else rk_5
                    if y >= 25:
                        col = rk_3
                elif x == ridge_x:
                    # Sharp craggy granite ridge highlight!
                    col = rk_5 if y < 23 else rk_4
                elif x <= ridge_x + 3:
                    # Center-right chiseled shadow plane
                    col = rk_2 if y < 24 else rk_1
                else:
                    # Deep right rock facet
                    col = rk_1
                # Diagonal geological fissure line
                if x - y == 8 or x + y == 49:
                    col = rk_1 if x < ridge_x else rk_out
                c.set(x, y, col)

    # Moss patches clinging to craggy ledges of central standing boulder
    for mx, my, mcol in (
        (27, 9, P["moss"][4]), (28, 9, P["moss"][5]), (26, 10, P["moss"][3]),
        (25, 16, P["moss"][4]), (26, 16, P["moss"][3]), (27, 17, P["foliage"][3]),
        (32, 21, P["moss"][3]), (33, 22, P["foliage"][2]),
        (25, 29, P["moss"][3]), (26, 30, P["moss"][4]), (27, 30, P["foliage"][3]),
    ):
        c.set(mx, my, mcol)

    # --- (B) Left Secondary Angular Craggy Zen Boulder (x=13..25, y=14..32) ---
    # Natural asymmetric mountain-shoulder boulder with 5px 3/4 upper slanted table plane + craggy front face!
    left_spans = {
        14: (18, 21),
        15: (17, 23),
        16: (16, 24),
        17: (15, 24),
        18: (15, 25),
        19: (14, 25),
        20: (14, 25),
        21: (14, 25),
        22: (13, 25),
        23: (13, 25),
        24: (13, 25),
        25: (13, 25),
        26: (13, 24),
        27: (14, 24),
        28: (14, 24),
        29: (14, 24),
        30: (15, 23),
        31: (16, 22),
    }
    for y, (x1, x2) in left_spans.items():
        prev_span = left_spans.get(y - 1)
        next_span = left_spans.get(y + 1)
        for x in range(x1, x2 + 1):
            is_edge = (
                x in (x1, x2)
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_edge:
                c.set(x, y, rk_out)
            elif y <= 19:
                # 5px 3/4 sunlit angled upper table facet!
                col = rk_5 if (x <= 21 and y < 19) else rk_4
                if y == 19 and x <= 22:
                    col = rk_5  # crisp 3/4 front ridge
                c.set(x, y, col)
            else:
                ridge_l = 19 - (y - 20) // 4
                if x < ridge_l:
                    col = rk_4 if y < 26 else rk_3
                elif x == ridge_l:
                    col = rk_5 if y < 25 else rk_4
                elif x <= ridge_l + 3:
                    col = rk_2
                else:
                    col = rk_1
                if x + y == 42:
                    col = rk_1
                c.set(x, y, col)
    # Lush moss cap & crevice tufts on left boulder
    for mx, my, mcol in (
        (16, 17, P["moss"][4]), (17, 17, P["moss"][5]), (18, 17, P["moss"][4]), (17, 18, P["moss"][3]),
        (15, 28, P["moss"][3]), (16, 29, P["moss"][4]), (17, 30, P["foliage"][3]),
    ):
        c.set(mx, my, mcol)

    # --- (C) Right Low Sculpted Companion Zen Boulder (Fune-ishi, x=35..49, y=19..33) ---
    # Asymmetric boat/turtle-back natural Zen rock with 5px 3/4 top deck + faceted front face!
    right_spans = {
        19: (40, 44),
        20: (38, 46),
        21: (37, 47),
        22: (36, 48),
        23: (36, 48),
        24: (35, 49),
        25: (35, 49),
        26: (35, 49),
        27: (35, 49),
        28: (36, 48),
        29: (36, 48),
        30: (36, 47),
        31: (37, 46),
        32: (39, 44),
    }
    for y, (x1, x2) in right_spans.items():
        prev_span = right_spans.get(y - 1)
        next_span = right_spans.get(y + 1)
        for x in range(x1, x2 + 1):
            is_edge = (
                x in (x1, x2)
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_edge:
                c.set(x, y, rk_out)
            elif y <= 24:
                # 5px 3/4 top rock plane!
                col = rk_5 if (x <= 43 and y < 24) else rk_4
                if y == 24 and 38 <= x <= 44:
                    col = rk_5  # front bevel ridge
                c.set(x, y, col)
            else:
                ridge_r = 42 - (y - 24) // 3
                if x < ridge_r:
                    col = rk_3
                elif x == ridge_r:
                    col = rk_4
                elif x <= ridge_r + 3:
                    col = rk_2
                else:
                    col = rk_1
                if x - y == 15:
                    col = rk_1
                c.set(x, y, col)
    for mx, my, mcol in (
        (41, 21, P["moss"][4]), (42, 21, P["moss"][5]), (43, 22, P["moss"][3]), (44, 22, P["foliage"][3]),
        (38, 30, P["moss"][3]), (39, 31, P["moss"][4]), (40, 31, P["foliage"][2]),
    ):
        c.set(mx, my, mcol)

    # Small corner moss tufts inside the stone curb frame
    for mx, my in ((6, 39), (7, 40), (57, 11), (58, 11), (58, 12)):
        c.set(mx, my, P["moss"][3])

    c.save("jp-j07-karesansui-rock-g")


# ==============================================================================
# 8. jp-j07-stone-water-basin (32x32, 2x2, Class B)
# Moss-rimmed carved round stone chozubachi garden water basin filled with
# crystal water and a green bamboo ladle resting cleanly across the rim.
# ==============================================================================
def gen_stone_water_basin() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # 1. Ground Contact Shadow & Wet Pebble Base Ring (y=24..30)
    c.fill_ellipse(16.0, 27.0, 11.2, 3.6, sh)
    for px, py in ((6, 26), (8, 28), (12, 29), (20, 29), (24, 28), (26, 26)):
        c.set(px, py, P["ibushi"][3])
        c.set(px + 1, py, P["ibushi"][1])

    # 2. Carved Cylindrical / Barrel Granite Chozubachi Body (x=6..25, y=6..28)
    # Full 3/4 elliptical top face (cy=11.0, rx=9.5, ry=5.2 -> 10px tall ellipse!)
    # + sculpted barrel-curved granite cylinder wall descending to y=27!
    cx, top_cy, rx, ry = 15.5, 11.0, 9.5, 5.2
    bot_cy = 23.5

    # Vertical cylindrical granite body (between top_cy and bot_cy)
    for y in range(int(top_cy), int(bot_cy + ry + 2)):
        for x in range(5, 27):
            # Slight barrel curve taper near very bottom
            cur_rx = rx - (0.6 if y >= 24 else 0.0)
            dx = (x - cx) / cur_rx
            in_cyl = False
            if y <= bot_cy:
                in_cyl = abs(dx) <= 1.0
            else:
                dy_b = (y - bot_cy) / (ry * 0.78)
                in_cyl = (dx * dx + dy_b * dy_b) <= 1.0

            if in_cyl:
                # Check if boundary of cylinder silhouette
                is_left = abs((x - 1 - cx) / cur_rx) > 1.0
                is_right = abs((x + 1 - cx) / cur_rx) > 1.0
                is_bot = False
                if y >= bot_cy:
                    dy_next = (y + 1 - bot_cy) / (ry * 0.78)
                    is_bot = (dx * dx + dy_next * dy_next) > 1.0

                if is_left or is_right or is_bot:
                    c.set(x, y, st_out)
                else:
                    # Cylindrical shading from top-left + subtle chiseled horizontal groove band at y=19
                    if y == 19:
                        col = st_2 if dx < 0.2 else st_1
                    elif y == 20 and dx < 0.35:
                        col = st_5
                    elif dx < -0.45:
                        col = st_5
                    elif dx < 0.15:
                        col = st_4
                    elif dx < 0.58:
                        col = st_3
                    else:
                        col = st_2
                    # Granite chisel speckle
                    if (x * 7 + y * 5) % 13 == 0 and col in (st_4, st_3):
                        col = st_5 if col == st_4 else st_2
                    c.set(x, y, col)

    # 3. 3/4 Elliptical Carved Stone Top Rim (cx=15.5, cy=11.0, rx=9.5, ry=5.2)
    c.fill_ellipse(cx, top_cy + 0.5, rx, ry, st_out)
    c.fill_ellipse(cx, top_cy, rx - 0.5, ry - 0.4, st_4)
    c.fill_ellipse(cx - 0.5, top_cy - 0.2, rx - 1.0, ry - 0.7, st_5)
    # Bright front rim bevel highlight along southern curve of stone lip (y=14..15)
    for x in range(10, 21):
        if c.get(x, 15) in (st_4, st_5):
            c.set(x, 15, st_6)
    c.stroke_ellipse(cx, top_cy, rx, ry, st_out)

    # 4. Crystal-Clear Teal Water Interior Hollow (cx=15.5, cy=11.0, rx=6.6, ry=3.3)
    c.fill_ellipse(cx, top_cy, 6.8, 3.5, st_1)         # inner carved stone bevel
    # 1-2px visible wet inner north granite wall (y=8..9) before water level!
    c.fill_ellipse(cx, top_cy + 0.5, 6.4, 3.0, P["teal"][1])
    c.fill_ellipse(cx, top_cy + 0.7, 5.5, 2.4, P["teal"][2])
    c.fill_ellipse(cx - 0.6, top_cy + 0.8, 4.0, 1.7, P["teal"][3])
    # Crystal water surface reflection glints
    c.hline(12, 15, 10, P["teal"][4])
    c.set(13, 10, P["glass"][6])
    c.set(17, 12, P["teal"][5])

    # 5. Soft Velvety Emerald Moss Patches Accented Around Rim & Damp Base!
    moss_accents = [
        # Upper-left & right mossy rim cushions
        (8, 9, P["moss"][4]), (9, 8, P["moss"][5]), (10, 8, P["moss"][4]), (8, 10, P["foliage"][3]),
        (7, 11, P["moss"][3]), (8, 12, P["moss"][4]),
        (21, 9, P["moss"][3]), (22, 10, P["moss"][4]), (23, 11, P["foliage"][3]), (22, 12, P["moss"][2]),
        # Damp front-left & lower moss creeping up granite barrel
        (9, 16, P["moss"][4]), (10, 16, P["moss"][3]), (9, 17, P["foliage"][3]),
        (8, 24, P["moss"][3]), (9, 25, P["foliage"][3]), (10, 26, P["moss"][2]),
        (19, 26, P["moss"][2]), (20, 25, P["foliage"][2]), (21, 26, P["foliage"][1]),
    ]
    for mx, my, mcol in moss_accents:
        c.set(mx, my, mcol)

    # 6. Fresh Green Bamboo Ladle (Hishaku) Resting Cleanly Diagonally Across the Rim!
    # Handle runs from upper-left rim/cup (13, 10) diagonally across right rim to (28, 15)
    # Cast 1px drop shadow onto water & stone rim first
    for hx in range(15, 26):
        hy = 11 + ((hx - 15) * 4) // 11
        if c.get(hx, hy + 1)[3] == 255:
            c.set(hx, hy + 1, P["teal"][0] if hx < 21 else st_1)

    # Slender green bamboo handle with node joint at x=22
    for hx in range(15, 29):
        hy = 10 + ((hx - 15) * 5) // 13
        col = P["moss"][5] if hx == 22 else (P["foliage"][5] if hx < 23 else P["foliage"][4])
        c.set(hx, hy, col)
        c.set(hx, hy - 1, P["foliage"][1] if hx >= 21 else P["foliage"][2])
    c.set(28, 15, P["foliage"][0])

    # Cylindrical green bamboo ladle cup (x=10..15, y=7..12) resting on left-center water/rim!
    c.fill_rect(10, 8, 15, 12, P["foliage"][0])
    # Bamboo cup outer wall (y=9..11)
    for cy_l in range(9, 12):
        c.set(11, cy_l, P["foliage"][5])
        c.set(12, cy_l, P["green"][4])
        c.set(13, cy_l, P["green"][3])
        c.set(14, cy_l, P["foliage"][2])
    # Open bamboo cup rim & sparkling water inside ladle cup (y=7..8)
    c.hline(11, 14, 7, P["foliage"][0])
    c.hline(11, 14, 8, P["straw"][5])
    c.set(12, 8, P["glass"][6])
    c.set(13, 8, P["teal"][4])

    c.save("jp-j07-stone-water-basin")


# ==============================================================================
# 9. jp-j07-moss-garden-mound (48x32, 3x2, Class B)
# Lush rounded Japanese tsukiyama moss mound accented with decorative river
# stones, dwarf fern tuft and tiny clipped pine sapling.
# ==============================================================================
def gen_moss_garden_mound() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # 1. Ground Contact Shadow under Tsukiyama Mound & Front Stones (y=25..29)
    c.fill_ellipse(24.5, 26.2, 20.5, 3.8, sh)

    # 2. Lush Rounded Dual-Crested Tsukiyama Moss Mound (x=4..43, y=12..27)
    def in_mound(px: int, py: int) -> float:
        # Main left-center moss hillock (cx=20.5, cy=21.0, rx=16.0, ry=8.5)
        d1 = ((px - 20.5) / 16.0) ** 2 + ((py - 21.0) / 8.5 if py < 21.0 else (py - 21.0) / 6.2) ** 2
        # Gentle right shoulder slope (cx=32.5, cy=22.0, rx=11.0, ry=6.8)
        d2 = ((px - 32.5) / 11.0) ** 2 + ((py - 22.0) / 6.8 if py < 22.0 else (py - 22.0) / 5.2) ** 2
        return min(d1, d2)

    for y in range(11, 29):
        for x in range(3, 45):
            mf = in_mound(x, y)
            if mf <= 1.0:
                e_n = in_mound(x, y - 1) > 1.0
                e_s = in_mound(x, y + 1) > 1.0
                e_w = in_mound(x - 1, y) > 1.0
                e_e = in_mound(x + 1, y) > 1.0
                if e_s or e_w or e_e:
                    c.set(x, y, P["foliage"][0])
                elif e_n:
                    c.set(x, y, P["foliage"][2] if x < 28 else P["foliage"][1])
                else:
                    # 3D spherical/hillock lighting from top-left + 2~3px velvety moss tuft clusters
                    lx = (x - 18.0) / 16.0
                    ly = (y - 17.5) / 8.0
                    sun = -lx * 0.45 - ly * 0.75
                    cl = ((x // 2) * 3 + (y // 2) * 5) % 4
                    if sun > 0.25:
                        col = P["moss"][5] if cl == 0 else (P["foliage"][5] if cl == 1 else P["moss"][4])
                    elif sun > -0.15:
                        col = P["moss"][4] if cl == 0 else (P["lawn"][4] if cl == 1 else P["foliage"][4])
                    elif sun > -0.48:
                        col = P["foliage"][3] if cl in (0, 1) else P["moss"][3]
                    else:
                        col = P["foliage"][2] if cl != 0 else P["foliage"][1]
                    c.set(x, y, col)

    # 3. Lush Dwarf Garden Fern Tuft (Shida, x=27..38, y=14..22) radiating cleanly on right slope
    fern_blades = [
        [(30, 20), (31, 19), (33, 18), (35, 17), (37, 17)],
        [(30, 20), (31, 18), (32, 16), (33, 15), (34, 14)],
        [(29, 20), (29, 18), (28, 16), (27, 15)],
        [(31, 21), (33, 20), (35, 20), (37, 21)],
    ]
    for b_i, blade in enumerate(fern_blades):
        for s_i, (fx, fy) in enumerate(blade):
            col = P["green"][5] if s_i >= 3 else (P["green"][4] if b_i % 2 == 0 else P["foliage"][5])
            c.set(fx, fy, col)
            if s_i in (1, 2, 3):
                c.set(fx, fy + 1, P["foliage"][2])
                if b_i == 1:
                    c.set(fx + 1, fy, P["green"][3])

    # 4. Clipped Miniature Black Pine Sapling (Niwaki Matsu, x=13..28, y=2..19) atop Main Crest!
    # Cast dappled canopy shadow onto the moss mound around trunk base (x=17..26, y=16..19)
    for sy in range(16, 20):
        for sx in range(17, 26):
            if (sx - 21) ** 2 + ((sy - 18) * 2) ** 2 <= 18:
                c.set(sx, sy, P["foliage"][1])

    # Sinuous gnarled dark-pine trunk & branches (x=18..24, y=7..18)
    trunk_px = [
        # Root flare gripping moss at y=17..18
        (19, 18, P["darkwood"][1]), (20, 18, P["wood"][3]), (21, 18, P["wood"][2]), (22, 18, P["darkwood"][0]),
        (20, 17, P["wood"][4]), (21, 17, P["wood"][2]), (22, 17, P["darkwood"][1]),
        # S-curving bonsai pine trunk rising y=10..16
        (20, 16, P["wood"][4]), (21, 16, P["wood"][2]),
        (19, 15, P["wood"][4]), (20, 15, P["wood"][3]), (21, 15, P["darkwood"][1]),
        (19, 14, P["wood"][5]), (20, 14, P["wood"][3]),
        (20, 13, P["wood"][4]), (21, 13, P["wood"][2]),
        (21, 12, P["wood"][4]), (22, 12, P["darkwood"][1]),
        (21, 11, P["wood"][3]), (21, 10, P["wood"][4]),
        # Left & right spreading pine boughs
        (18, 13, P["wood"][3]), (17, 12, P["wood"][4]),
        (23, 12, P["wood"][3]), (24, 11, P["wood"][2]),
    ]
    for tx, ty, tcol in trunk_px:
        c.set(tx, ty, tcol)

    # Helper: Sculpted Niwaki Cloud-Pruned Pine Needle Pad (clustered tufts, NOT smooth lollipops!)
    def draw_pine_pad(pcx: float, pcy: float, prx: float, pry: float) -> None:
        for py in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for px in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                dx = (px - pcx) / prx
                # Flat-bottomed, domed-top Japanese cloud-pad silhouette!
                dy = (py - pcy) / (pry * 1.15 if py < pcy else pry * 0.72)
                tuft = 0.14 * math.sin(px * 2.1 + py * 1.3)
                if dx * dx + dy * dy <= 1.0 + tuft:
                    is_out = (
                        ((px - 1 - pcx) / prx) ** 2 + dy * dy > 1.0 + tuft
                        or ((px + 1 - pcx) / prx) ** 2 + dy * dy > 1.0 + tuft
                        or dx * dx + ((py - 1 - pcy) / (pry * 1.15)) ** 2 > 1.0 + tuft
                        or (py >= pcy and dx * dx + ((py + 1 - pcy) / (pry * 0.72)) ** 2 > 1.0 + tuft)
                    )
                    if is_out:
                        c.set(px, py, P["midori"][0] if py >= pcy else P["midori"][1])
                    elif py >= pcy + 1:
                        c.set(px, py, P["midori"][1])
                    elif dx + dy < -0.25:
                        c.set(px, py, P["foliage"][5] if (px + py) % 2 == 0 else P["green"][4])
                    elif dx + dy < 0.35:
                        c.set(px, py, P["green"][3] if (px * 3 + py) % 2 == 0 else P["midori"][3])
                    else:
                        c.set(px, py, P["midori"][2])

    # Three asymmetrical Niwaki cloud-pruned pine pads (left lower, right mid, top apex crown)
    draw_pine_pad(16.0, 10.5, 4.0, 2.4)
    draw_pine_pad(25.5, 10.0, 4.2, 2.4)
    draw_pine_pad(20.8, 5.5, 4.8, 2.8)

    # 5. Foreground Decorative River Stones Nestled into the Southern Moss Skirt!
    # Left anchor boulder (x=7..15, y=20..27) + paired right river stones (x=32..42, y=21..28)
    _draw_garden_boulder(c, 11.0, 22.5, 4.2, 2.5, front_h=3, moss_ratio=0.30, dark_variant=False, seed=31)
    _draw_garden_boulder(c, 35.5, 23.5, 3.8, 2.3, front_h=3, moss_ratio=0.25, dark_variant=False, seed=37)
    _draw_garden_boulder(c, 40.5, 22.5, 2.8, 1.9, front_h=2, moss_ratio=0.20, dark_variant=True, seed=41)

    c.save("jp-j07-moss-garden-mound")


# ==============================================================================
# 10. jp-j07-well-bamboo-cover (32x32, 2x2, Class B)
# Traditional round stone-curbed Japanese garden well (ido) topped with a
# slatted bamboo cover, wooden bucket and mossy stone rim.
# ==============================================================================
def gen_well_bamboo_cover() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    st_out = P["stone"][0]
    st_1 = P["stone"][1]
    st_2 = P["stone"][2]
    st_3 = P["stone"][3]
    st_4 = P["stone"][4]
    st_5 = P["stone"][5]
    st_6 = P["stone"][6]

    # 1. Ground Contact Shadow under Stone Well Curb & Cedar Bucket (y=24..29)
    c.fill_ellipse(14.5, 25.5, 11.5, 3.8, sh)
    c.fill_ellipse(25.0, 27.8, 5.0, 2.2, sh)

    # 2. Round Stacked-Granite Well Curb (Izutsu, cx=14.0, top_cy=12.5, rx=10.2, ry=5.5, bot_cy=22.5)
    cx, top_cy, rx, ry = 14.0, 12.5, 10.2, 5.5
    bot_cy = 22.5

    # Curved ashlar stone masonry wall (y=12..27)
    for y in range(int(top_cy), int(bot_cy + ry + 1)):
        for x in range(3, 26):
            dx = (x - cx) / rx
            if y <= bot_cy:
                in_wall = abs(dx) <= 1.0
            else:
                dy_b = (y - bot_cy) / (ry * 0.78)
                in_wall = (dx * dx + dy_b * dy_b) <= 1.0

            if in_wall:
                is_left = abs((x - 1 - cx) / rx) > 1.0
                is_right = abs((x + 1 - cx) / rx) > 1.0
                is_bot = False
                if y >= bot_cy:
                    dy_n = (y + 1 - bot_cy) / (ry * 0.78)
                    is_bot = (dx * dx + dy_n * dy_n) > 1.0

                if is_left or is_right or is_bot:
                    c.set(x, y, st_out)
                else:
                    # Horizontal stone course seams at y=19 and y=23 + staggered vertical ashlar joints
                    course = (y - 15) // 4
                    is_h_seam = y in (19, 23)
                    v_joint_period = 6
                    is_v_seam = ((x + course * 3) % v_joint_period == 0) and y >= 16
                    if is_h_seam or is_v_seam:
                        col = st_1 if dx < 0.35 else st_out
                    elif dx < -0.45:
                        col = st_5
                    elif dx < 0.15:
                        col = st_4
                    elif dx < 0.55:
                        col = st_3
                    else:
                        col = st_2
                    # Top-of-stone block highlight just below horizontal seam
                    if y in (20, 24) and not is_v_seam and dx < 0.25:
                        col = st_5
                    c.set(x, y, col)

    # 3. 3/4 Elliptical Mossy Granite Well Rim & Dark Deep Well Shaft Interior
    c.fill_ellipse(cx, top_cy, rx, ry, st_out)
    c.fill_ellipse(cx, top_cy, rx - 0.6, ry - 0.5, st_4)
    c.fill_ellipse(cx - 0.4, top_cy - 0.2, rx - 1.0, ry - 0.8, st_5)
    # Front stone rim lip highlight
    for x in range(8, 20):
        if c.get(x, 17) in (st_4, st_5):
            c.set(x, 17, st_6)
    # Dark mysterious well shaft hollow inside the stone curb (cx=14.0, cy=12.5, rx=7.2, ry=3.6)
    c.fill_ellipse(cx, top_cy, 7.3, 3.7, st_1)
    c.fill_ellipse(cx, top_cy + 0.3, 6.8, 3.2, P["kuro"][0])
    # Faint deep groundwater reflection glimmer down in the shaft (visible on uncovered crescent / slat gaps!)
    c.hline(12, 16, 14, P["teal"][0])
    c.set(14, 14, P["teal"][2])

    # Lush green moss growing along the damp granite well rim & masonry crevices!
    well_moss = [
        (5, 11, P["moss"][4]), (6, 10, P["moss"][5]), (7, 9, P["moss"][4]), (5, 12, P["foliage"][3]),
        (6, 14, P["moss"][4]), (7, 15, P["moss"][3]),
        (21, 10, P["moss"][3]), (22, 11, P["moss"][4]), (23, 12, P["foliage"][3]),
        (7, 19, P["moss"][4]), (8, 19, P["moss"][3]), (8, 20, P["foliage"][3]),
        (6, 23, P["moss"][3]), (7, 24, P["foliage"][2]), (8, 25, P["moss"][2]),
        (16, 23, P["moss"][3]), (17, 24, P["foliage"][2]),
    ]
    for mx, my, mcol in well_moss:
        c.set(mx, my, mcol)

    # 4. Slatted Green-Golden Bamboo Well Cover (Ido-buta, x=5..23, y=7..16)
    # Traditional Japanese bamboo pole mat resting across the upper ~80% of the well rim
    # (5 horizontal segmented green-gold bamboo culms at y=8, 10, 12, 14, 16 with 1px dark shaft gaps y=9, 11, 13, 15!)
    slat_spans = [
        (8, 9, 19),
        (10, 7, 21),
        (12, 5, 23),
        (14, 6, 22),
        (16, 8, 20),  # front-most bamboo pole leaving a tiny dark sliver of rim/well edge cleanly readable
    ]
    for sy, sx1, sx2 in slat_spans:
        # Left & right cut bamboo pole end-caps
        c.set(sx1 - 1, sy, P["foliage"][0])
        c.set(sx2 + 1, sy, P["foliage"][0])
        c.set(sx1, sy, P["straw"][5])  # pale cut bamboo end ring!
        for sx in range(sx1 + 1, sx2 + 1):
            # Segmented fresh-to-seasoned green bamboo slats
            is_node = (sx + sy) % 6 == 0
            if is_node:
                col = P["straw"][4]
            elif sx < 14:
                col = P["moss"][5] if sy <= 12 else P["moss"][4]
            else:
                col = P["moss"][4] if sy <= 12 else P["moss"][3]
            c.set(sx, sy, col)
        # 1px underside shadow / dark gap directly below each bamboo pole (except over outer stone rim)
        for sx in range(sx1, sx2 + 1):
            cur = c.get(sx, sy + 1)
            if cur in (st_4, st_5, st_6):
                c.set(sx, sy + 1, st_2)  # shadow cast by bamboo pole onto stone rim!

    # Twin vertical braided black shuro-nawa twine binding rows (x=10 and x=18, y=8..16)
    for bx in (10, 18):
        for by in (8, 10, 12, 14, 16):
            c.set(bx, by, P["kuro"][0])
        for by in (9, 11, 13, 15):
            c.set(bx, by, P["kuro"][2])

    # 5. Traditional Round Cedar Wooden Well Bucket (Tsurube-Oke) at Front-Right (x=20..29, y=17..28)
    bk_out = P["darkwood"][0]
    cd_dk = P["wood"][2]
    cd_md = P["cedar"][3]
    cd_lt = P["cedar"][4]
    cd_hi = P["cedar"][5]
    cd_gl = P["cedar"][6]

    # Coiled hemp well-rope (straw[3..5]) draping from bamboo cover edge (19, 16) down to bucket rim (22, 19)
    for rx_p, ry_p, rcol in (
        (19, 16, P["straw"][5]), (20, 17, P["straw"][4]), (21, 18, P["straw"][4]), (21, 19, P["straw"][3]),
    ):
        c.set(rx_p, ry_p, rcol)

    # Cedar stave bucket cylinder body (x=21..28, y=20..28) with curved round bottom!
    for y in range(20, 29):
        for x in range(21, 29):
            if y == 28 and x in (21, 22, 27, 28):
                continue
            if y == 27 and x in (21, 28):
                continue
            if (
                x in (21, 28)
                or (y == 27 and x in (22, 27))
                or (y == 28 and 23 <= x <= 26)
            ):
                c.set(x, y, bk_out)
            elif y in (22, 25):
                # Dark copper/iron bucket binding hoops!
                c.set(x, y, P["kuro"][2] if x <= 24 else P["kuro"][0])
            else:
                # Vertical cedar staves shaded cylindrically from top-left
                if x == 22:
                    col = cd_gl
                elif x in (23, 24):
                    col = cd_hi
                elif x == 25:
                    col = cd_lt
                elif x == 26:
                    col = cd_md
                else:
                    col = cd_dk
                c.set(x, y, col)

    # Crisp 3/4 Elliptical Cedar Bucket Top Rim & Crystal Water Surface (cx=24.5, cy=19.5, rx=3.8, ry=2.0)
    c.fill_ellipse(24.5, 19.5, 3.8, 2.0, bk_out)
    c.fill_ellipse(24.5, 19.5, 3.0, 1.4, cd_hi)
    # Clear sparkling well water inside elliptical bucket mouth!
    c.hline(23, 26, 19, P["teal"][3])
    c.hline(24, 25, 20, P["teal"][4])
    c.set(23, 19, P["glass"][6])
    c.set(22, 20, cd_gl)  # bright front-left cedar rim lip
    # Subtle side handle ears (2px tall) on left & right of bucket rim
    c.set(22, 18, cd_gl)
    c.set(21, 18, bk_out)
    c.set(27, 18, cd_md)
    c.set(28, 18, bk_out)

    c.save("jp-j07-well-bamboo-cover")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-koi-pond-bridge", 4, 3, "A"),
    ("jp-j07-drum-bridge-red", 4, 2, "A"),
    ("jp-j07-shishi-odoshi-rock", 3, 2, "B"),
    ("jp-j07-yukimi-lantern", 2, 2, "B"),
    ("jp-j07-kasuga-lantern-moss", 2, 3, "A"),
    ("jp-j07-stepping-stones-p", 3, 2, "C"),
    ("jp-j07-karesansui-rock-g", 4, 3, "A"),
    ("jp-j07-stone-water-basin", 2, 2, "B"),
    ("jp-j07-moss-garden-mound", 3, 2, "B"),
    ("jp-j07-well-bamboo-cover", 2, 2, "B"),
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
        "J07 Tatami, Kominka & Garden - Batch j07_b06 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
    gen_koi_pond_bridge()
    gen_drum_bridge_red()
    gen_shishi_odoshi_rock()
    gen_yukimi_lantern()
    gen_kasuga_lantern_moss()
    gen_stepping_stones_p()
    gen_karesansui_rock_g()
    gen_stone_water_basin()
    gen_moss_garden_mound()
    gen_well_bamboo_cover()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
