#!/usr/bin/env python3
"""OGv2 Phase-3 Worker P3-10: Outdoor Campus Sports Field, Science Courtyard & Shuttle Stop Props (Pure 1-Pass).

Generates 6 1x 3/4 top-down pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-ogv2-track-hurdles-pair.png    (32x32, 2x2) - Athletic track-and-field hurdles & lane cones
  2. mc-ogv2-baseball-backstop.png     (48x48, 3x3) - Curved steel baseball backstop cage, home plate & bat rack
  3. mc-ogv2-tennis-net-umpire.png     (64x32, 4x2) - Campus tennis court net & elevated umpire chair with canopy
  4. mc-ogv2-weather-stevenson-box.png (32x32, 2x2) - Louvered Stevenson weather screen, anemometer & rain gauge
  5. mc-ogv2-botany-greenhouse-pod.png (48x48, 3x3) - Campus biology glasshouse pavilion with ferns, orchids & misting pipe
  6. mc-ogv2-shuttle-stop-totem.png    (48x32, 3x2) - University shuttle arrival totem ('순환') & heated bench shelter
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"


def load_ramps(allowed_rgb: set[tuple[int, int, int]]) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0) and rgb in allowed_rgb, f"Invalid color {name}: {h}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


ALLOWED_RGB = load_palette(PALETTE_PATH)
P = load_ramps(ALLOWED_RGB)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.dot(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.dot(x0 + dx, y0 + dy, fg)


# ==============================================================================
# 1. mc-ogv2-track-hurdles-pair.png (32x32, 2x2 tiles)
#    School athletic field track-and-field hurdles & lane cones in 3/4 view
# ==============================================================================
def gen_track_hurdles_pair() -> Canvas:
    cv = Canvas(32, 32)

    def draw_hurdle(bx: int, by: int) -> None:
        """Draw one 17px-wide white-and-blue L-base athletic hurdle in 3/4 view."""
        lx = bx + 2
        rx = bx + 13
        # Ground contact shadows under L-feet & crossbar projection
        cv.rect(lx, by + 8, lx + 3, by + 14, P["pavement"][0])
        cv.rect(rx, by + 8, rx + 3, by + 14, P["pavement"][0])
        cv.hline(bx + 2, bx + 15, by + 14, P["pavement"][0])

        # Receding L-shaped ground base tubes extending northward (by+7 .. by+13)
        for fx in (lx, rx):
            # Counterweight end cap at north tip
            cv.rect(fx, by + 7, fx + 1, by + 8, P["kuro"][1])
            cv.dot(fx, by + 7, P["kuro"][3])
            # Horizontal 3/4 ground foot rail (blue/silver powder-coated steel)
            cv.vline(fx, by + 9, by + 13, P["blue"][4])
            cv.vline(fx + 1, by + 9, by + 13, P["blue"][2])
            cv.vline(fx + 2, by + 8, by + 13, P["navy"][0])
            # Front elbow gusset at base of upright
            cv.rect(fx, by + 12, fx + 1, by + 13, P["blue"][3])
            cv.dot(fx, by + 13, P["navy"][0])

        # Rear low stabilizer tie-bar between L-bases
        cv.hline(lx + 2, rx - 1, by + 10, P["steel"][3])
        cv.hline(lx + 2, rx - 1, by + 11, P["steel"][1])

        # Telescoping vertical uprights (lower blue sleeve + upper chrome inner tube)
        for fx in (lx, rx):
            # Lower blue outer sleeve (by+7 .. by+12)
            cv.vline(fx, by + 8, by + 12, P["blue"][4])
            cv.vline(fx + 1, by + 8, by + 12, P["blue"][2])
            cv.vline(fx + 2, by + 9, by + 12, P["navy"][0])
            # Spring-loaded height lock button
            cv.dot(fx + 1, by + 9, P["yellow"][5])
            # Upper chrome telescoping tube (by+5 .. by+7)
            cv.vline(fx, by + 5, by + 7, P["steel"][6])
            cv.vline(fx + 1, by + 5, by + 7, P["steel"][3])

        # Top horizontal PVC/wood hurdle crossbar (bx .. bx+16, by .. by+5)
        # Back rim
        cv.hline(bx + 1, bx + 15, by, P["coolwhite"][1])
        cv.hline(bx + 2, bx + 4, by, P["navy"][1])
        cv.hline(bx + 12, bx + 14, by, P["navy"][1])

        # Generous 2px 3/4 Top Plane (by+1 .. by+2)
        cv.rect(bx + 1, by + 1, bx + 15, by + 2, P["white"][6])
        cv.hline(bx + 1, bx + 15, by + 2, P["white"][5])
        # Blue racing stripes wrapping over top plane at both ends
        cv.rect(bx + 2, by + 1, bx + 4, by + 2, P["blue"][5])
        cv.rect(bx + 12, by + 1, bx + 14, by + 2, P["blue"][5])

        # Front vertical face of crossbar (by+3 .. by+4)
        cv.rect(bx + 1, by + 3, bx + 15, by + 4, P["white"][5])
        cv.hline(bx + 1, bx + 15, by + 4, P["white"][3])
        # Crisp blue vertical/chevron end stripes on front face
        cv.rect(bx + 2, by + 3, bx + 4, by + 4, P["blue"][3])
        cv.vline(bx + 4, by + 3, by + 4, P["blue"][2])
        cv.rect(bx + 12, by + 3, bx + 14, by + 4, P["blue"][3])
        cv.vline(bx + 14, by + 3, by + 4, P["blue"][2])
        # Center red lane alignment tick on hurdle bar
        cv.dot(bx + 8, by + 3, P["red"][3])

        # Side end-caps & bottom shadow edge of crossbar
        cv.vline(bx, by + 1, by + 4, P["coolwhite"][0])
        cv.vline(bx + 16, by + 1, by + 4, P["navy"][0])
        cv.hline(bx + 1, bx + 15, by + 5, P["coolwhite"][0])
        cv.hline(bx + 2, bx + 4, by + 5, P["navy"][0])
        cv.hline(bx + 12, bx + 14, by + 5, P["navy"][0])

    def draw_cone(cx: int, base_y: int, tall: bool) -> None:
        """Draw an orange track lane cone with square 3/4 base & white reflective collar."""
        if tall:
            # Ground shadow
            cv.rect(cx - 2, base_y, cx + 5, base_y + 2, P["pavement"][0])
            # Square weighted orange/rubber 3/4 base (8x3)
            cv.rect(cx - 3, base_y - 2, cx + 4, base_y, P["orange"][3])
            cv.hline(cx - 2, cx + 3, base_y - 2, P["orange"][4])
            cv.hline(cx - 3, cx + 4, base_y, P["orange"][0])
            cv.dot(cx - 3, base_y - 2, P["orange"][1])
            cv.dot(cx + 4, base_y - 2, P["orange"][0])
            # Tapered conical body (8 rows up)
            widths = [
                (cx - 2, cx + 3),
                (cx - 2, cx + 3),
                (cx - 1, cx + 2),
                (cx - 1, cx + 2),
                (cx - 1, cx + 2),
                (cx, cx + 1),
                (cx, cx + 1),
            ]
            for i, (xa, xb) in enumerate(widths):
                yy = base_y - 2 - i
                is_band = i in (3, 4)
                for xx in range(xa, xb + 1):
                    rel = xx - xa
                    span = max(1, xb - xa)
                    if is_band:
                        col = P["white"][6] if rel == 0 else (P["white"][5] if rel < span else P["coolwhite"][2])
                    else:
                        col = P["orange"][5] if rel == 0 else (P["orange"][4] if rel < span else P["orange"][2])
                    cv.dot(xx, yy, col)
                # Subtle material outline on shaded right slope
                cv.dot(xb + 1, yy, P["coolwhite"][0] if is_band else P["orange"][0])
            # Cone top tip
            cv.hline(cx, cx + 1, base_y - 9, P["orange"][1])
        else:
            # Compact track lane cone (back-left)
            cv.rect(cx - 2, base_y, cx + 4, base_y + 1, P["pavement"][0])
            cv.rect(cx - 2, base_y - 1, cx + 3, base_y, P["orange"][3])
            cv.hline(cx - 2, cx + 3, base_y, P["orange"][0])
            rows = [
                (cx - 1, cx + 2, False),
                (cx - 1, cx + 2, True),
                (cx, cx + 1, False),
                (cx, cx + 1, False),
            ]
            for i, (xa, xb, is_band) in enumerate(rows):
                yy = base_y - 2 - i
                cv.dot(xa, yy, P["white"][6] if is_band else P["orange"][5])
                for xx in range(xa + 1, xb + 1):
                    cv.dot(xx, yy, P["white"][4] if is_band else P["orange"][3])
                cv.dot(xb + 1, yy, P["orange"][0])
            cv.hline(cx, cx + 1, base_y - 6, P["orange"][1])

    # 1) Back-left compact track marker cone (x=3..9, y=4..11)
    draw_cone(5, 10, tall=False)

    # 2) Rear-right staggered hurdle in Lane 2 (x=13..29, y=2..17)
    draw_hurdle(13, 2)

    # 3) Front-left primary hurdle in Lane 1 (x=1..17, y=14..29)
    draw_hurdle(1, 14)

    # 4) Yellow saucer agility disc marker on ground (x=19..23, y=21..23)
    cv.rect(19, 22, 23, 23, P["pavement"][0])
    cv.hline(20, 22, 21, P["yellow"][5])
    cv.hline(19, 23, 22, P["yellow"][4])
    cv.dot(21, 21, P["orange"][3])  # center saucer hole
    cv.dot(23, 22, P["yellow"][2])

    # 5) Front-right tall track cone (x=22..30, y=19..30)
    draw_cone(25, 29, tall=True)

    return cv


# ==============================================================================
# 2. mc-ogv2-baseball-backstop.png (48x48, 3x3 tiles)
#    Schoolyard curved steel-frame baseball backstop cage, home plate & bat rack
# ==============================================================================
def gen_baseball_backstop() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadows (lower-right offset) ---
    cv.rect(4, 33, 35, 36, P["pavement"][0])
    cv.rect(2, 35, 10, 39, P["pavement"][0])
    cv.rect(30, 34, 37, 38, P["pavement"][0])
    cv.rect(12, 43, 30, 46, P["pavement"][0])
    cv.rect(35, 41, 46, 45, P["pavement"][0])

    # --- 1) Angled/Winged Galvanized Steel Backstop Vertical Cage (y=12..36) ---
    # Center back wall (x=9..29, y=12..34)
    for y in range(12, 26):
        for x in range(10, 29):
            # Woven galvanized diamond chain-link wire mesh with breathable apertures
            if (x + y) % 2 == 0:
                col = P["steel"][4] if y < 16 else P["steel"][3]
                cv.dot(x, y, col)
            elif y < 15 or (x % 4 == 0):
                cv.dot(x, y, P["kuro"][1])
            # Remaining odd cells stay transparent (alpha=0) so wire mesh reads airy & authentic!

    # Left angled wing (x=3..9, y=14..37) & Right angled wing (x=29..35, y=14..36)
    for x in range(4, 9):
        y_top = 12 + (9 - x) // 2
        y_pad = 25 + (9 - x) // 2
        y_bot = 34 + (9 - x) // 2
        for y in range(y_top, y_pad):
            if (x + y) % 2 == 0:
                cv.dot(x, y, P["steel"][4])
            elif y < y_top + 2:
                cv.dot(x, y, P["kuro"][1])
        # Forest-green vinyl padded impact skirt on left wing
        cv.vline(x, y_pad, y_bot, P["green"][2] if x % 2 == 0 else P["foliage"][2])
        cv.dot(x, y_pad, P["green"][4])
        cv.dot(x, y_bot, P["green"][0])

    for x in range(30, 35):
        y_top = 12 + (x - 29) // 2
        y_pad = 25 + (x - 29) // 2
        y_bot = 34 + (x - 29) // 2
        for y in range(y_top, y_pad):
            if (x + y) % 2 == 0:
                cv.dot(x, y, P["steel"][2])
            elif y < y_top + 2:
                cv.dot(x, y, P["kuro"][1])
        # Shaded green vinyl impact pad on right wing
        cv.vline(x, y_pad, y_bot, P["foliage"][1] if x % 2 == 0 else P["green"][1])
        cv.dot(x, y_pad, P["green"][3])
        cv.dot(x, y_bot, P["green"][0])

    # Center lower green padded backstop tarpaulin + yellow strike-zone target box (x=10..28, y=25..34)
    cv.rect(10, 25, 28, 34, P["green"][2])
    cv.hline(10, 28, 25, P["green"][4])
    cv.hline(10, 28, 26, P["foliage"][2])
    cv.hline(10, 28, 33, P["green"][1])
    cv.hline(10, 28, 34, P["green"][0])
    # Brass tarp grommets along top of vinyl pad
    for gx in range(12, 28, 4):
        cv.dot(gx, 26, P["steel"][5])
    # Painted yellow catcher/pitcher strike-zone rectangle in center of pad!
    cv.box(16, 27, 22, 32, P["yellow"][5])
    cv.hline(17, 21, 32, P["yellow"][3])

    # Heavy Galvanized Steel Pipe Vertical Uprights & Mid-Rail
    cv.hline(10, 28, 19, P["steel"][4])
    cv.hline(10, 28, 20, P["steel"][1])
    cv.line(4, 21, 9, 19, P["steel"][4])
    cv.line(29, 19, 34, 21, P["steel"][2])

    for px, y0, y1 in ((3, 14, 37), (9, 11, 34), (19, 12, 34), (29, 11, 34), (35, 14, 36)):
        cv.vline(px, y0, y1, P["steel"][5] if px <= 19 else P["steel"][4])
        cv.vline(px + 1, y0, y1, P["steel"][1])
        # Concrete/steel anchor flange shoe at base of each post
        cv.rect(px - 1, y1, px + 1, y1 + 1, P["steel"][3])
        cv.hline(px - 1, px + 1, y1 + 1, P["kuro"][0])

    # --- 2) 3/4 Cantilevered Wire-Mesh Canopy Hood Overhang (y=2..14, 12px visible top plane!) ---
    # Back ridge bar (x=9..29, y=3..4) & front overhang lip (x=4..34, y=11..12)
    for y in range(4, 12):
        # Trapezoid widening southward from x=9..29 (at y=4) to x=4..34 (at y=11)
        span_grow = ((y - 4) * 5) // 7
        xa = 9 - span_grow
        xb = 29 + span_grow
        for x in range(xa + 1, xb):
            if (x + y) % 2 == 0:
                cv.dot(x, y, P["steel"][5] if y < 8 else P["steel"][4])
            else:
                cv.dot(x, y, P["ibushi"][2] if y % 2 == 0 else P["kuro"][1])

    # Galvanized steel hood perimeter pipes & 4 radial roof ribs
    cv.hline(9, 29, 2, P["kuro"][0])
    cv.hline(9, 29, 3, P["steel"][6])
    cv.hline(9, 29, 4, P["steel"][3])
    # Left & right angled hood edge pipes
    cv.line(9, 3, 3, 11, P["steel"][6])
    cv.line(8, 3, 2, 11, P["kuro"][0])
    cv.line(29, 3, 35, 11, P["steel"][4])
    cv.line(30, 3, 36, 11, P["kuro"][0])
    # Interior radial steel hood rafters
    cv.line(14, 4, 11, 11, P["steel"][5])
    cv.line(19, 4, 19, 11, P["steel"][5])
    cv.line(24, 4, 27, 11, P["steel"][4])
    # Crisp sunlit front overhang pipe lip (y=11..13)
    cv.hline(3, 35, 11, P["steel"][6])
    cv.hline(3, 35, 12, P["steel"][3])
    cv.hline(4, 34, 13, P["kuro"][0])

    # --- 3) Home-Plate Batter's Box Turf Mat & Baseball (x=11..28, y=36..45) ---
    cv.rect(11, 36, 28, 44, P["lawn"][1])
    cv.rect(12, 37, 27, 43, P["foliage"][2])
    cv.hline(11, 28, 36, P["lawn"][3])
    cv.hline(11, 28, 45, P["foliage"][0])
    cv.vline(11, 36, 44, P["foliage"][1])
    cv.vline(28, 36, 44, P["foliage"][0])
    # Crisp white chalk left/right batter's boxes
    cv.box(12, 37, 16, 43, P["white"][5])
    cv.box(23, 37, 27, 43, P["white"][5])
    # Iconic white pentagonal Home Plate in center (x=18..21, y=38..42)
    cv.rect(18, 38, 21, 40, P["white"][6])
    cv.hline(18, 21, 41, P["white"][5])
    cv.hline(19, 20, 42, P["white"][4])
    cv.hline(18, 21, 37, P["kuro"][1])  # rubber bevel
    cv.dot(19, 43, P["kuro"][0])
    cv.dot(20, 43, P["kuro"][0])
    # Crisp baseball with red seam on turf edge
    cv.rect(14, 40, 15, 41, P["white"][6])
    cv.dot(15, 41, P["red"][3])

    # --- 4) Wooden Bat Rack Holding Aluminum Bats & Batting Helmets (x=34..46, y=22..44) ---
    # Rear rack frame posts
    cv.vline(35, 27, 42, P["wood"][2])
    cv.vline(45, 27, 42, P["wood"][1])
    # Lower wooden barrel trough (3/4 top + front plank, y=39..42)
    cv.rect(34, 39, 45, 40, P["cedar"][5])
    cv.rect(34, 41, 45, 42, P["wood"][4])
    cv.hline(34, 45, 43, P["wood"][0])

    # 4 Upright Baseball Bats standing in rack (drawn before front slotted rail for true overlap!)
    bat_specs = [
        (37, P["steel"][6], P["steel"][3], P["kuro"][1]),     # Silver alloy bat
        (39, P["blue"][5], P["blue"][3], P["kuro"][2]),       # Anodized blue alloy bat
        (41, P["cedar"][6], P["cedar"][4], P["wood"][2]),     # Pro maple/ash wood bat
        (43, P["red"][4], P["steel"][5], P["kuro"][1]),       # Red/silver composite bat
    ]
    for bx, c_hi, c_sh, c_grip in bat_specs:
        # Handle knob & taped grip at top (y=23..28)
        cv.hline(bx - 1, bx, 23, P["steel"][5])
        cv.vline(bx, 24, 28, c_grip)
        # Thickening bat barrel below slotted rail (y=31..40)
        cv.vline(bx, 31, 40, c_hi)
        cv.vline(bx + 1, 33, 40, c_sh)

    # Upper notched wooden crossbar (3/4 top face y=28..29 + front face y=30)
    cv.rect(34, 28, 45, 29, P["cedar"][5])
    cv.hline(34, 45, 28, P["cedar"][6])
    cv.hline(34, 45, 30, P["wood"][4])
    cv.hline(34, 45, 31, P["wood"][1])
    for bx, _, _, _ in bat_specs:
        cv.dot(bx, 29, P["wood"][1])  # notch slot around bat neck
    # Front A-frame side legs of bat rack
    cv.vline(34, 28, 43, P["wood"][3])
    cv.vline(45, 28, 43, P["wood"][0])

    # Two glossy batting helmets:
    # 1) Navy batting helmet perched on left side/ground shelf (x=31..35, y=38..42)
    cv.rect(31, 39, 34, 41, P["navy"][3])
    cv.hline(32, 34, 38, P["navy"][4])
    cv.dot(32, 39, P["white"][6])       # glossy crown highlight
    cv.hline(30, 32, 40, P["navy"][2])  # helmet bill visor
    cv.hline(31, 34, 42, P["navy"][0])
    # 2) Crimson batting helmet beside right foot of rack (x=41..46, y=40..44)
    cv.rect(42, 41, 45, 43, P["red"][3])
    cv.hline(42, 44, 40, P["red"][4])
    cv.dot(43, 41, P["white"][6])       # glossy dome highlight
    cv.hline(41, 42, 42, P["red"][2])   # visor bill
    cv.hline(42, 45, 44, P["red"][0])

    return cv


# ==============================================================================
# 3. mc-ogv2-tennis-net-umpire.png (64x32, 4x2 tiles)
#    Campus tennis/badminton court net & elevated umpire chair with sun canopy
# ==============================================================================
def gen_tennis_net_umpire() -> Canvas:
    cv = Canvas(64, 32)

    # --- Ground Contact Shadows ---
    cv.rect(3, 27, 48, 29, P["pavement"][0])
    cv.rect(2, 26, 7, 30, P["pavement"][0])
    cv.rect(43, 26, 48, 30, P["pavement"][0])
    cv.rect(48, 26, 62, 30, P["pavement"][0])

    # --- 1) Stretched Dark-Mesh Tennis Net with Crisp White Top Tape (x=5..45, y=12..26) ---
    for x in range(6, 45):
        # Authentic slight 1px tension dip toward center strap (x=25)
        dip = 0 if (x < 12 or x > 38) else 1
        y_tape = 12 + dip

        # Crisp white canvas top headband (2px 3/4 top + 1px lower stitch edge)
        cv.dot(x, y_tape - 1, P["coolwhite"][2])
        cv.dot(x, y_tape, P["white"][6])
        cv.dot(x, y_tape + 1, P["white"][4])

        # Taut dark cord mesh body (y_tape+2 .. 25)
        for y in range(y_tape + 2, 26):
            if (x + y) % 2 == 0:
                cv.dot(x, y, P["kuro"][2] if y < 19 else P["kuro"][1])
            elif x % 2 == 0:
                cv.dot(x, y, P["ibushi"][1])
            # Odd apertures remain alpha=0 so court shows cleanly through mesh!

        # Bottom black braided cord hem at y=26 (1px suspended clearance above shadow!)
        cv.dot(x, 26, P["kuro"][0])

    # Center white canvas height-regulation strap & steel ground anchor (x=24..26, y=13..28)
    cv.rect(24, 13, 26, 26, P["white"][5])
    cv.vline(25, 13, 26, P["white"][6])
    cv.vline(26, 14, 26, P["coolwhite"][2])
    cv.hline(24, 26, 19, P["steel"][4])  # tension buckle
    cv.rect(24, 27, 26, 28, P["steel"][3])
    cv.dot(25, 28, P["kuro"][0])

    # --- 2) Left & Right Forest-Green Steel Net Posts (x=3..6 and x=44..47) ---
    for px in (3, 44):
        # Round base flange plate
        cv.rect(px - 1, 27, px + 3, 28, P["green"][1])
        cv.hline(px - 1, px + 3, 29, P["green"][0])
        cv.hline(px, px + 2, 27, P["green"][3])
        # Heavy green steel post cylinder (y=11..27)
        cv.vline(px, 11, 27, P["green"][4])
        cv.vline(px + 1, 11, 27, P["green"][3])
        cv.vline(px + 2, 11, 27, P["green"][1])
        cv.vline(px + 3, 12, 27, P["green"][0])
        # Brass top pulley cap
        cv.hline(px, px + 2, 10, P["yellow"][5])
        cv.hline(px, px + 3, 11, P["yellow"][3])

    # Brass cable-tension hand crank wheel on outer left post (x=1..2, y=16..19)
    cv.vline(2, 17, 18, P["yellow"][4])
    cv.vline(1, 16, 19, P["yellow"][5])
    cv.dot(1, 19, P["yellow"][2])

    # Optic-yellow/lime tennis balls resting near left post (x=8..13, y=28..30)
    for bx, by in ((8, 28), (12, 29)):
        cv.rect(bx, by, bx + 1, by + 1, P["foliage"][6])
        cv.dot(bx, by, P["yellow"][5])
        cv.dot(bx + 1, by + 1, P["foliage"][4])

    # --- 3) Tall White Elevated Umpire Chair with Sun Canopy (x=48..62, y=1..30) ---
    # Rear white tubular legs (x=52..53 and x=59..60, y=13..28)
    for lx in (52, 59):
        cv.vline(lx, 13, 27, P["coolwhite"][3])
        cv.vline(lx + 1, 13, 27, P["coolwhite"][1])
        cv.rect(lx, 27, lx + 1, 28, P["kuro"][1])

    # Horizontal side stabilizer braces between front & rear legs
    cv.hline(50, 60, 21, P["coolwhite"][2])
    cv.hline(50, 60, 25, P["coolwhite"][1])

    # Front angled white ladder legs (x=49..50 and x=56..57, y=13..29)
    for lx in (49, 56):
        cv.vline(lx, 13, 28, P["white"][6])
        cv.vline(lx + 1, 13, 28, P["coolwhite"][2])
        cv.vline(lx + 2, 14, 28, P["coolwhite"][0])
        # Rubber non-slip foot
        cv.rect(lx, 28, lx + 1, 29, P["kuro"][0])

    # 4 crisp horizontal ladder steps climbing front of chair (y=16, 19, 22, 25)
    for sy in (16, 19, 22, 25):
        cv.hline(50, 56, sy, P["white"][6])
        cv.hline(50, 56, sy + 1, P["coolwhite"][1])

    # Elevated Umpire Platform & Molded Bucket Seat (x=50..60, y=8..14)
    # Footrest platform at y=14
    cv.hline(49, 57, 14, P["white"][6])
    cv.hline(49, 57, 15, P["coolwhite"][0])
    # Molded green/navy ergonomic umpire bucket seat facing left toward court
    cv.rect(53, 8, 59, 13, P["green"][3])
    cv.vline(58, 8, 13, P["white"][6])        # white outer shell back
    cv.vline(59, 8, 13, P["coolwhite"][2])
    cv.vline(60, 9, 13, P["coolwhite"][0])
    cv.hline(54, 58, 8, P["green"][4])
    cv.rect(51, 12, 58, 13, P["green"][4])    # 3/4 seat pan cushion
    # White armrests & fold-over wooden scorecard tablet (x=49..54, y=10..11)
    cv.hline(51, 58, 10, P["white"][6])
    cv.rect(49, 10, 52, 11, P["cedar"][5])    # wooden clipboard/score desk
    cv.dot(50, 10, P["white"][6])             # white score sheet on desk!

    # Rear slender canopy stanchion tubes rising from seat back (x=58..60, y=5..9)
    cv.vline(58, 5, 8, P["white"][5])
    cv.vline(59, 5, 8, P["coolwhite"][1])
    cv.vline(53, 6, 8, P["coolwhite"][2])

    # Small Striped Green-and-White 3/4 Sun Canopy Overhead (x=48..62, y=1..6)
    # 5px visible 3/4 top surface (y=1..5) + 1px front valance trim (y=6)
    cv.hline(50, 60, 1, P["green"][1])
    for y in range(2, 6):
        xa = 49 if y == 2 else 48
        xb = 61 if y == 2 else 62
        for x in range(xa, xb + 1):
            stripe = ((x - 48) // 3) % 2
            if stripe == 0:
                col = P["green"][4] if y <= 3 else P["green"][3]
            else:
                col = P["white"][6] if y <= 3 else P["white"][5]
            cv.dot(x, y, col)
        cv.dot(xa, y, P["green"][0])
        cv.dot(xb, y, P["coolwhite"][0])
    # Scalloped/banded front canopy valance at y=6
    for x in range(48, 63):
        stripe = ((x - 48) // 3) % 2
        cv.dot(x, 6, P["green"][1] if stripe == 0 else P["coolwhite"][2])
    cv.hline(49, 61, 7, P["green"][0])
    cv.clear(50, 7)
    cv.clear(56, 7)

    return cv


# ==============================================================================
# 4. mc-ogv2-weather-stevenson-box.png (32x32, 2x2 tiles)
#    Korean school science courtyard Stevenson weather screen & rain gauge
# ==============================================================================
def gen_weather_stevenson_box() -> Canvas:
    cv = Canvas(32, 32)

    # --- Ground Contact Shadows ---
    cv.rect(4, 25, 20, 29, P["pavement"][0])
    cv.rect(7, 28, 16, 31, P["pavement"][0])
    cv.rect(22, 27, 31, 30, P["pavement"][0])

    # --- 1) Anemometer 3-Cup Wind Rotor on Roof Mast (x=14..21, y=1..6) ---
    cv.vline(17, 2, 6, P["steel"][5])
    cv.vline(18, 2, 6, P["steel"][2])
    cv.hline(14, 21, 3, P["steel"][4])
    # Left cup (open hollow facing viewer)
    cv.rect(13, 2, 14, 3, P["steel"][6])
    cv.dot(14, 3, P["kuro"][1])
    # Center-top cup
    cv.rect(17, 1, 18, 2, P["yellow"][5])
    cv.dot(18, 1, P["yellow"][3])
    # Right cup
    cv.rect(20, 2, 21, 3, P["steel"][5])
    cv.dot(21, 3, P["steel"][1])

    # --- 2) Double-Roofed Pitched White Wooden Stevenson Top (x=2..20, y=5..11) ---
    # 6px-deep sunlit 3/4 top roof plane (y=5..10)
    cv.hline(4, 18, 5, P["coolwhite"][1])
    cv.rect(3, 6, 19, 9, P["white"][6])
    cv.hline(3, 19, 8, P["white"][5])
    cv.hline(2, 20, 9, P["white"][5])
    # Subtle horizontal wood roof board seams on 3/4 top plane
    cv.hline(4, 18, 7, P["coolwhite"][4])
    # Side roof bargeboards
    cv.vline(2, 6, 10, P["coolwhite"][1])
    cv.vline(20, 6, 10, P["coolwhite"][0])
    # Front overhanging roof fascia + dark air-ventilation gap between double roofs!
    cv.hline(2, 20, 10, P["white"][4])
    cv.hline(3, 19, 11, P["ink"][1])         # iconic ventilated double-roof shadow gap!
    cv.dot(4, 11, P["white"][5])             # roof spacer blocks
    cv.dot(11, 11, P["white"][5])
    cv.dot(18, 11, P["white"][4])

    # --- 3) White Louvered Wooden Weather Screen Box (x=4..19, y=12..21) ---
    cv.rect(4, 12, 18, 20, P["white"][5])
    # Corner frame stiles
    cv.vline(4, 12, 21, P["coolwhite"][1])
    cv.vline(5, 12, 20, P["white"][6])
    cv.vline(17, 12, 20, P["white"][4])
    cv.vline(18, 12, 21, P["coolwhite"][0])
    cv.hline(4, 18, 21, P["coolwhite"][0])

    # Double-hinged front louvered doors (left door x=6..10, center stile x=11, right door x=12..16)
    cv.vline(11, 12, 20, P["white"][5])
    for ly in (13, 15, 17, 19):
        # Sunlit top edge of angled louver slat
        cv.hline(6, 10, ly, P["white"][6])
        cv.hline(12, 16, ly, P["white"][6])
        # Shaded air-intake louver slot underneath
        cv.hline(6, 10, ly + 1, P["coolwhite"][1])
        cv.hline(12, 16, ly + 1, P["coolwhite"][1])

    # Tiny brass door latch & padlock at center seam (x=11..12, y=16..17)
    cv.dot(11, 16, P["yellow"][5])
    cv.dot(11, 17, P["yellow"][3])

    # --- 4) 4 White Wooden Legs + Cross-Braces (y=21..28) ---
    # Rear legs (slightly inset & darker for 3D depth)
    cv.vline(6, 22, 25, P["coolwhite"][2])
    cv.vline(16, 22, 25, P["coolwhite"][1])
    cv.hline(5, 17, 24, P["coolwhite"][2])
    # Front outer legs
    cv.vline(4, 21, 28, P["white"][5])
    cv.vline(5, 21, 28, P["coolwhite"][1])
    cv.vline(17, 21, 28, P["white"][4])
    cv.vline(18, 21, 28, P["coolwhite"][0])
    # Concrete footing blocks under front legs
    cv.rect(4, 28, 5, 29, P["concrete"][3])
    cv.rect(17, 28, 18, 29, P["concrete"][2])

    # --- 5) Miniature 2-Step Observation Stool in Front (x=7..15, y=24..30) ---
    # Upper step (3/4 top tread y=24..25 + riser y=26)
    cv.rect(8, 24, 14, 25, P["white"][6])
    cv.hline(8, 14, 25, P["white"][4])
    cv.hline(8, 14, 26, P["coolwhite"][2])
    # Lower front step (3/4 top tread y=27..28 + riser y=29..30)
    cv.rect(7, 27, 15, 28, P["white"][6])
    cv.hline(7, 15, 28, P["white"][4])
    cv.hline(7, 15, 29, P["coolwhite"][2])
    cv.hline(7, 15, 30, P["coolwhite"][0])
    cv.vline(7, 25, 30, P["coolwhite"][1])
    cv.vline(15, 25, 30, P["coolwhite"][0])

    # --- 6) Cylindrical Brass & Stainless Rain Gauge (`우량계`, x=22..30, y=16..30) ---
    # Square concrete mounting pad (x=22..30, y=26..29)
    cv.rect(22, 26, 30, 27, P["concrete"][5])
    cv.hline(22, 30, 28, P["concrete"][3])
    cv.hline(22, 30, 29, P["concrete"][0])

    # Cylindrical stainless-steel collector body (x=23..29, y=19..27)
    shades = [
        P["steel"][1],
        P["steel"][4],
        P["steel"][6],  # specular vertical highlight!
        P["steel"][5],
        P["steel"][3],
        P["steel"][2],
        P["steel"][0],
    ]
    for dx, col in enumerate(shades):
        cv.vline(23 + dx, 19, 26, col)
    # Bottom mounting flange collar
    cv.hline(23, 29, 27, P["steel"][1])
    cv.dot(24, 27, P["steel"][4])
    cv.dot(28, 27, P["kuro"][0])
    # Brass middle clamping band & calibration badge (y=22..23)
    cv.hline(23, 29, 22, P["yellow"][4])
    cv.dot(25, 22, P["yellow"][5])
    cv.dot(29, 22, P["yellow"][1])

    # 3/4 Open Brass Collector Funnel Rim on Top (x=23..29, y=16..18)
    cv.hline(24, 28, 16, P["yellow"][5])
    cv.hline(23, 29, 17, P["yellow"][4])
    cv.hline(23, 29, 18, P["yellow"][3])
    cv.dot(23, 17, P["yellow"][5])
    cv.dot(29, 17, P["yellow"][1])
    cv.dot(29, 18, P["yellow"][1])
    # Dark recessed funnel intake throat inside brass rim
    cv.hline(25, 27, 17, P["ink"][1])
    cv.dot(26, 17, P["ink"][0])

    return cv


# ==============================================================================
# 5. mc-ogv2-botany-greenhouse-pod.png (48x48, 3x3 tiles)
#    Campus biology botanical glasshouse pavilion with ferns, orchids & misting
# ==============================================================================
def gen_botany_greenhouse_pod() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadow (lower-right offset) ---
    cv.rect(5, 41, 46, 45, P["pavement"][0])
    cv.rect(16, 44, 32, 46, P["pavement"][0])

    # --- 1) 3/4 Pitched Sage-Green Aluminum & Clear Glass Roof (x=3..44, y=3..20) ---
    # Total building y=3..44 (42px tall), roof y=3..20 (18px = 43% 3/4 top plane!)
    # Sloped glazed glass bays (5 bays across x=4..43, y=6..19)
    for y in range(6, 20):
        # Slight eave flare near bottom of roof slope
        xa = 5 if y < 9 else 4
        xb = 42 if y < 9 else 43
        for x in range(xa, xb + 1):
            # Humid botanical tint visible beneath clear roof glass
            if y < 11:
                col = P["glass"][4] if (x + y) % 5 != 0 else P["glass"][5]
            elif y < 15:
                col = P["teal"][2] if (x % 7 < 3) else P["glass"][3]
            else:
                col = P["foliage"][2] if (x % 5 in (1, 2)) else P["glass"][2]
            cv.dot(x, y, col)

    # Overhead silver misting pipe & fine spray visible beneath glass roof (y=12..14)
    cv.hline(7, 40, 12, P["steel"][5])
    for mx in (11, 19, 28, 36):
        cv.dot(mx, 12, P["yellow"][4])       # brass misting nozzle
        cv.dot(mx - 1, 13, P["glass"][6])    # mist droplet
        cv.dot(mx + 1, 14, P["coolwhite"][5])

    # Crisp diagonal sky-reflection streaks across each of the 5 glass roof panes
    bay_xs = [(5, 11), (13, 19), (21, 26), (28, 34), (36, 42)]
    for bx0, bx1 in bay_xs:
        cv.line(bx0 + 1, 15, bx1 - 1, 8, P["glass"][6])
        cv.line(bx0 + 2, 16, bx1, 9, P["glass"][5])

    # Sage-green powder-coated aluminum roof rafters, purlin & perimeter eaves
    cv.hline(5, 42, 5, P["midori"][1])
    cv.hline(5, 42, 6, P["midori"][5])
    cv.hline(4, 43, 13, P["midori"][3])  # mid-slope horizontal glass purlin
    # Outer sloped gable bargeboards & 4 interior rafters
    cv.line(5, 6, 3, 19, P["midori"][5])
    cv.line(4, 6, 2, 19, P["midori"][0])
    cv.line(42, 6, 44, 19, P["midori"][3])
    cv.line(43, 6, 45, 19, P["midori"][0])
    for rx in (12, 20, 27, 35):
        cv.vline(rx, 6, 19, P["midori"][4] if rx <= 20 else P["midori"][3])
        cv.vline(rx + 1, 7, 19, P["midori"][1])

    # Popped-up roof ridge vent louver along crest (`천창 환기구`, x=14..33, y=3..6)
    cv.hline(14, 33, 3, P["midori"][0])
    cv.hline(14, 33, 4, P["midori"][6])
    cv.hline(15, 32, 5, P["glass"][6])
    cv.hline(15, 32, 6, P["ink"][1])     # propped-open ventilation shadow slot!
    for vx in (14, 20, 27, 33):
        cv.vline(vx, 3, 6, P["midori"][3])

    # Front gutter eave beam (x=3..44, y=19..20)
    cv.hline(3, 44, 19, P["midori"][5])
    cv.hline(3, 44, 20, P["midori"][1])
    cv.dot(3, 20, P["midori"][0])
    cv.dot(44, 20, P["midori"][0])

    # --- 2) Glazed Front Wall & Lush Botanical Interior (x=4..43, y=21..35) ---
    # Deep humid glasshouse interior backdrop
    cv.rect(5, 21, 42, 35, P["glass"][1])
    cv.hline(5, 42, 21, P["glass"][0])

    # Interior ceiling misting pipe & fine water spray (y=22..24)
    cv.hline(6, 41, 22, P["steel"][4])
    for mx in (9, 15, 32, 38):
        cv.dot(mx, 22, P["yellow"][5])
        cv.dot(mx - 1, 23, P["glass"][6])
        cv.dot(mx + 1, 23, P["glass"][5])
        cv.dot(mx, 24, P["glass"][6])

    # LEFT WING INTERIOR (x=6..17, y=25..35): Lush Potted Ferns & Tropical Monstera
    # Wooden potting bench shelf at y=34..35
    cv.hline(6, 17, 34, P["cedar"][4])
    cv.hline(6, 17, 35, P["wood"][2])
    # Potted Boston fern #1 (x=6..11)
    cv.rect(8, 32, 10, 34, P["rooftile"][4])
    cv.hline(7, 10, 32, P["rooftile"][5])
    for fx, fy, fc in (
        (6, 30, P["foliage"][5]), (7, 29, P["foliage"][6]), (8, 28, P["foliage"][6]),
        (9, 27, P["foliage"][5]), (10, 29, P["foliage"][4]), (11, 31, P["foliage"][3]),
        (7, 31, P["green"][4]), (8, 30, P["foliage"][5]), (9, 31, P["foliage"][4]),
    ):
        cv.dot(fx, fy, fc)
    # Tall broad-leaf tropical fern / palm #2 (x=12..17)
    cv.rect(13, 32, 15, 34, P["brick"][5])
    cv.rect(12, 26, 16, 31, P["foliage"][3])
    for fx, fy, fc in (
        (12, 26, P["foliage"][6]), (13, 25, P["foliage"][6]), (14, 27, P["green"][4]),
        (15, 26, P["foliage"][5]), (16, 28, P["foliage"][5]), (12, 29, P["green"][5]),
        (14, 29, P["foliage"][6]), (16, 30, P["foliage"][4]),
    ):
        cv.dot(fx, fy, fc)

    # RIGHT WING INTERIOR (x=30..41, y=25..35): Flowering Pink/White Orchids & Hygrometer
    cv.hline(30, 41, 34, P["cedar"][4])
    cv.hline(30, 41, 35, P["wood"][2])
    # Hanging brass hygrometer/thermometer dial at x=35..36, y=25..26
    cv.rect(35, 25, 36, 26, P["white"][6])
    cv.dot(36, 26, P["yellow"][4])
    # Potted Pink Phalaenopsis Orchids (x=30..35)
    cv.rect(31, 32, 33, 34, P["coolwhite"][4])
    cv.rect(31, 30, 34, 31, P["foliage"][4])
    for ox, oy, oc in (
        (30, 28, P["pink"][5]), (31, 27, P["pink"][4]), (32, 26, P["pink"][5]),
        (33, 27, P["white"][6]), (34, 28, P["pink"][4]), (32, 29, P["foliage"][5]),
    ):
        cv.dot(ox, oy, oc)
    # Potted Golden/Crimson Bromeliad & White Orchids (x=36..41)
    cv.rect(38, 32, 40, 34, P["rooftile"][4])
    cv.rect(37, 29, 41, 31, P["foliage"][4])
    for ox, oy, oc in (
        (37, 28, P["yellow"][5]), (38, 27, P["orange"][4]), (39, 26, P["white"][6]),
        (40, 27, P["pink"][5]), (41, 28, P["yellow"][4]), (39, 29, P["foliage"][6]),
    ):
        cv.dot(ox, oy, oc)

    # Glass specular reflection streaks over left & right front windows
    cv.line(7, 32, 10, 23, P["glass"][6])
    cv.line(31, 31, 34, 23, P["glass"][6])
    cv.line(38, 32, 41, 24, P["glass"][5])

    # --- 3) Warm Red-Brick Kneewall Base on Left & Right Wings (y=36..43) ---
    for wx0, wx1 in ((4, 18), (29, 43)):
        # Crisp limestone/concrete sill cap at y=36
        cv.hline(wx0, wx1, 36, P["concrete"][5])
        # Red-brick courses (y=37..42)
        cv.rect(wx0, 37, wx1, 42, P["brick"][3])
        for by in range(37, 43):
            if by % 2 == 0:
                cv.hline(wx0, wx1, by, P["brick"][2])
            offset = 0 if (by // 2) % 2 == 0 else 2
            for bx in range(wx0 + offset, wx1 + 1, 4):
                cv.dot(bx, by, P["stone"][2])       # mortar joint
                if bx + 1 <= wx1:
                    cv.dot(bx + 1, by, P["brick"][5] if by < 40 else P["brick"][4])
        cv.hline(wx0, wx1, 43, P["brick"][0])

    # Outer sage-green aluminum corner mullions & intermediate window mullions
    for mx in (4, 5, 42, 43):
        cv.vline(mx, 21, 35, P["midori"][4] if mx in (4, 42) else P["midori"][2])
    cv.vline(3, 21, 43, P["midori"][0])
    cv.vline(44, 21, 43, P["midori"][0])
    cv.vline(12, 21, 35, P["midori"][3])
    cv.vline(35, 21, 35, P["midori"][3])
    cv.hline(5, 18, 27, P["midori"][3])
    cv.hline(29, 42, 27, P["midori"][3])

    # --- 4) Center Sliding Aluminum & Glass Door + Stone Threshold (x=18..29, y=21..45) ---
    # Overhead sliding door aluminum track rail (x=16..31, y=20..21)
    cv.hline(16, 31, 20, P["steel"][5])
    cv.hline(16, 31, 21, P["midori"][2])
    # Door frame stiles (x=18..19 and x=28..29) + sliding leaf center stile (x=23..24)
    cv.rect(19, 22, 28, 42, P["glass"][2])
    # Interior stone walkway & potted greenery visible behind sliding glass door
    cv.rect(20, 35, 27, 41, P["stone"][2])
    cv.rect(25, 29, 27, 34, P["foliage"][4])
    cv.dot(26, 28, P["foliage"][6])
    # Crisp diagonal glass reflection on door pane
    cv.line(20, 38, 23, 25, P["glass"][6])
    cv.line(25, 37, 27, 27, P["glass"][5])
    # Sage-green sliding door stiles & kickplate
    cv.vline(18, 21, 43, P["midori"][4])
    cv.vline(19, 21, 42, P["midori"][2])
    cv.vline(24, 22, 42, P["midori"][4])
    cv.vline(28, 21, 42, P["midori"][2])
    cv.vline(29, 21, 43, P["midori"][0])
    cv.hline(19, 28, 41, P["midori"][3])
    cv.hline(19, 28, 42, P["steel"][2])
    # Vertical brushed-steel door pull bar (x=22, y=30..34)
    cv.vline(22, 30, 34, P["steel"][6])
    cv.dot(22, 35, P["kuro"][1])

    # Stone entrance step / threshold mat (x=17..30, y=43..45)
    cv.rect(17, 43, 30, 44, P["concrete"][5])
    cv.hline(17, 30, 44, P["concrete"][3])
    cv.hline(17, 30, 45, P["concrete"][0])

    return cv


# ==============================================================================
# 6. mc-ogv2-shuttle-stop-totem.png (48x32, 3x2 tiles)
#    University campus shuttle bus shelter heated bench & digital arrival totem
# ==============================================================================
HANGUL_SUNHWAN: dict[str, list[str]] = {
    # Crisp 5x6 pixel Hangul '순' (ㅅ + ㅜ + ㄴ)
    "순": [
        "..#..",
        ".#.#.",
        "#####",
        "..#..",
        ".#...",
        ".####",
    ],
    # Crisp 5x6 pixel Hangul '환' (ㅎ + ㅏ + ㄴ)
    "환": [
        ".#..#",
        "###.#",
        ".#.##",
        ".#..#",
        ".#...",
        ".####",
    ],
}


def gen_shuttle_stop_totem() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadows ---
    cv.rect(2, 28, 16, 30, P["pavement"][0])
    cv.rect(18, 27, 47, 30, P["pavement"][0])

    # ==========================================================================
    # LEFT (x=2..15, y=2..29): Navy/Gold Campus Shuttle Digital Totem ('순환')
    # ==========================================================================
    # Granite/steel totem pedestal base (x=2..15, y=26..29)
    cv.rect(2, 26, 15, 27, P["concrete"][4])
    cv.hline(2, 15, 26, P["concrete"][5])
    cv.hline(2, 15, 28, P["kuro"][2])
    cv.hline(2, 15, 29, P["kuro"][0])

    # Navy enamel monolith body (x=2..15, y=4..26)
    cv.rect(2, 4, 15, 25, P["navy"][2])
    cv.vline(2, 4, 25, P["navy"][3])       # sunlit left bevel
    cv.vline(15, 4, 25, P["navy"][0])      # shaded right bevel

    # 3/4 University Gold Crown Cap (x=2..15, y=2..5)
    cv.hline(3, 14, 2, P["yellow"][3])
    cv.rect(2, 3, 15, 4, P["yellow"][5])
    cv.hline(2, 15, 5, P["yellow"][3])
    cv.dot(15, 3, P["yellow"][2])
    cv.dot(15, 4, P["yellow"][1])

    # Crisp Hangul '순환' Header on Navy Banner (y=7..12, ZERO English!)
    cv.bitmap(3, 7, HANGUL_SUNHWAN["순"], P["white"][6], shadow=P["navy"][0])
    cv.bitmap(9, 7, HANGUL_SUNHWAN["환"], P["yellow"][5], shadow=P["navy"][0])

    # Gold divider rule at y=14
    cv.hline(3, 14, 14, P["yellow"][4])

    # Recessed Dark BIT Digital Arrival Display (x=3..14, y=15..24)
    cv.box(3, 15, 14, 24, P["steel"][2], fill=P["ink"][0])
    # Top campus shuttle loop diagram (stops + moving shuttle dot)
    cv.hline(5, 12, 16, P["teal"][3])
    cv.dot(5, 16, P["white"][6])
    cv.dot(9, 16, P["yellow"][5])
    cv.dot(12, 16, P["white"][6])
    # 3 Glowing LED Bus Arrival Progress Bars (y=18, 20, 22)
    # Row 1: Imminent shuttle arrival (red route badge + bright green/amber bar)
    cv.hline(4, 5, 18, P["red"][4])
    cv.hline(7, 12, 18, P["foliage"][6])
    cv.dot(13, 18, P["orange"][5])
    # Row 2: Next loop shuttle (blue route badge + yellow bar)
    cv.hline(4, 5, 20, P["blue"][4])
    cv.hline(7, 10, 20, P["yellow"][5])
    cv.hline(11, 13, 20, P["kuro"][2])
    # Row 3: Third shuttle (teal route badge + green bar)
    cv.hline(4, 5, 22, P["teal"][4])
    cv.hline(7, 9, 22, P["green"][4])
    cv.hline(10, 13, 22, P["kuro"][2])

    # Gold lower accent strip at y=25
    cv.hline(3, 14, 25, P["yellow"][4])

    # ==========================================================================
    # RIGHT (x=17..46, y=2..29): Cantilevered Glass Canopy & Heated Bench
    # ==========================================================================
    # Paved shelter curb pad (x=19..45, y=27..28)
    cv.hline(19, 45, 27, P["concrete"][3])
    cv.hline(19, 45, 28, P["pavement"][1])

    # Heavy Rear Cantilever Steel Columns (x=21..22 and x=41..42, y=11..28)
    for cx in (21, 41):
        cv.vline(cx, 11, 28, P["steel"][4])
        cv.vline(cx + 1, 11, 28, P["kuro"][1])

    # Rear Tempered-Glass Windscreen & Campus Loop Map Poster (x=20..43, y=12..23)
    cv.rect(20, 12, 43, 22, P["glass"][2])
    cv.hline(20, 43, 12, P["glass"][0])
    cv.hline(20, 43, 18, P["steel"][3])     # horizontal glass mullion bar
    cv.vline(20, 12, 23, P["steel"][3])
    cv.vline(32, 12, 22, P["steel"][3])
    cv.vline(43, 12, 23, P["kuro"][1])
    # Glass reflection diagonal streaks on rear windscreen
    cv.line(34, 17, 37, 13, P["glass"][5])
    cv.line(38, 21, 41, 18, P["glass"][5])

    # Campus shuttle circular route map board mounted on left glass bay (x=23..30, y=13..19)
    cv.rect(23, 13, 30, 19, P["white"][5])
    cv.hline(23, 30, 13, P["navy"][3])
    cv.hline(23, 30, 14, P["yellow"][4])
    # Miniature campus loop ring map (navy/teal/orange loop, no letters!)
    cv.box(25, 15, 28, 18, P["teal"][3])
    cv.dot(25, 16, P["orange"][4])
    cv.dot(28, 17, P["navy"][3])

    # --- Cantilevered Glass & Navy-Steel Canopy Roof (x=17..46, y=2..12) ---
    # 9px-deep 3/4 cantilevered skylight top plane (y=2..10) + front fascia (y=10..12)
    cv.hline(18, 45, 2, P["kuro"][0])
    cv.rect(17, 3, 46, 9, P["steel"][4])
    cv.vline(17, 3, 11, P["kuro"][1])
    cv.vline(46, 3, 11, P["kuro"][0])

    # 3 Wide Tempered-Glass Skylight Panels in Canopy (y=4..9)
    for gx0, gx1 in ((19, 26), (28, 35), (37, 44)):
        for y in range(4, 10):
            gcol = P["glass"][5] if y <= 5 else (P["glass"][4] if y <= 7 else P["glass"][3])
            cv.hline(gx0, gx1, y, gcol)
        # Bright diagonal sky reflection across skylight glass
        cv.line(gx0 + 1, 8, gx0 + 5, 4, P["glass"][6])
        cv.line(gx0 + 2, 9, gx0 + 6, 5, P["white"][6])
        # Dark steel cantilever spider-fitting nodes
        cv.dot(gx0, 4, P["kuro"][2])
        cv.dot(gx1, 4, P["kuro"][2])

    # Sleek Campus Navy & Gold Front Fascia + Warm Under-Canopy LED Strip (y=10..12)
    cv.hline(17, 46, 10, P["navy"][3])
    cv.hline(17, 46, 11, P["navy"][1])
    cv.hline(18, 23, 10, P["yellow"][5])    # gold university accent bar on left fascia
    cv.dot(44, 10, P["yellow"][5])          # gold shuttle beacon indicator
    cv.hline(19, 44, 12, P["cream"][6])     # warm white LED downlight glow strip!

    # --- Modern Wood-and-Steel Heated Bench (`온열 벤치`, x=21..42, y=19..29) ---
    # Warm cedar-slat backrest (x=22..41, y=19..22)
    cv.hline(22, 41, 19, P["cedar"][6])
    cv.hline(22, 41, 20, P["cedar"][4])
    cv.hline(22, 41, 21, P["wood"][2])     # gap between slats
    cv.hline(22, 41, 22, P["cedar"][5])

    # 3/4 Bench Seat Plane (x=21..42, y=23..25): Cedar frame + Carbon Heated Seat Pads!
    cv.rect(22, 23, 41, 25, P["cedar"][5])
    cv.hline(22, 41, 23, P["cedar"][6])
    # Dual dark-carbon thermal heating seat cushions (x=24..30 and x=33..39, y=23..25)
    for hx0, hx1 in ((24, 30), (33, 39)):
        cv.rect(hx0, 23, hx1, 25, P["kuro"][2])
        cv.hline(hx0, hx1, 23, P["kuro"][3])
        # Subtle warm amber thermal element dots on heated seat pad
        cv.dot(hx0 + 2, 24, P["orange"][4])
        cv.dot(hx0 + 4, 24, P["orange"][4])

    # Brushed steel front seat rail with glowing red/orange 'heated seat ON' LED indicator!
    cv.hline(22, 41, 26, P["steel"][4])
    cv.dot(23, 26, P["red"][4])             # thermal power LED
    cv.dot(24, 26, P["orange"][5])
    cv.hline(22, 41, 27, P["kuro"][0])

    # Brushed stainless-steel bench armrests & legs (x=21..22, x=31..32 center, x=41..42)
    for ax in (21, 41):
        cv.vline(ax, 20, 29, P["steel"][6] if ax == 21 else P["steel"][5])
        cv.vline(ax + 1, 21, 29, P["kuro"][1])
        cv.dot(ax, 20, P["steel"][6])
    # Center support pedestal leg
    cv.vline(31, 27, 29, P["steel"][4])
    cv.vline(32, 27, 29, P["kuro"][1])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs = [
        ("mc-ogv2-track-hurdles-pair.png", gen_track_hurdles_pair),
        ("mc-ogv2-baseball-backstop.png", gen_baseball_backstop),
        ("mc-ogv2-tennis-net-umpire.png", gen_tennis_net_umpire),
        ("mc-ogv2-weather-stevenson-box.png", gen_weather_stevenson_box),
        ("mc-ogv2-botany-greenhouse-pod.png", gen_botany_greenhouse_pod),
        ("mc-ogv2-shuttle-stop-totem.png", gen_shuttle_stop_totem),
    ]

    failed = False
    print(
        f"{'Sprite':<36} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6} {'Status':<6} {'PixelSHA256':<64} {'FileSHA256'}"
    )
    print("-" * 212)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        file_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<36} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status:<6} {rep.pixel_sha256:<64} {file_sha}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
