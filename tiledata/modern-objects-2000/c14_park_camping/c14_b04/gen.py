#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b04 (캠핑 텐트·타프·글램핑·해먹 10종)
Blank-slate 1-Pass object-gen-v2 pixel art generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if only_empty:
                self.set_if_empty(x, y, col)
            else:
                self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int], only_empty: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty:
                        self.set_if_empty(x, y, col)
                    else:
                        self.set(x, y, col)

    def draw_peg(self, x: int, y: int) -> None:
        """Tiny steel camp stake driven into the ground."""
        self.set(x, y, R["steel"][2])
        self.set(x, y - 1, R["steel"][5])
        self.set(x + 1, y, R["asphalt"][0])

    def draw_glow_bulb(self, cx: int, cy: int, big: bool = False) -> None:
        """Opaque pixel-art warm Edison/fairy glow without semi-transparent alpha."""
        if big:
            for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                self.set(cx + dx, cy + dy, R["orange"][3])
            for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
                self.set(cx + dx, cy + dy, R["orange"][4])
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                self.set(cx + dx, cy + dy, R["yellow"][4])
            self.set(cx, cy, R["yellow"][5])
        else:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                self.set(cx + dx, cy + dy, R["orange"][4])
            self.set(cx, cy, R["yellow"][5])


# ---------------------------------------------------------------------------
# 1. mo2k-c14-camp-dome-tent (3x3 = 48x48, Class A)
# Cozy olive-green & warm-tan 4-person camping dome tent with zipped mesh
# doorway and glowing interior lantern
# ---------------------------------------------------------------------------
def gen_camp_dome_tent() -> Image.Image:
    c = Canvas(3, 3)  # 48x48

    # Ground shadow (opaque dark base biased bottom-right)
    c.ellipse(25, 40, 19, 5.5, R["asphalt"][0])
    c.rect(9, 39, 41, 43, R["asphalt"][0])
    c.rect(11, 43, 40, 44, R["ink"][0])

    # Guy-lines & corner stakes (left & right)
    c.line(8, 28, 2, 39, R["straw"][4], only_empty=True)
    c.line(39, 28, 45, 39, R["straw"][4], only_empty=True)
    c.line(9, 36, 4, 43, R["straw"][3], only_empty=True)
    c.line(38, 36, 43, 43, R["straw"][3], only_empty=True)
    for px, py in [(2, 39), (45, 39), (4, 43), (43, 43)]:
        c.draw_peg(px, py)

    # Main dome silhouette:
    # Top 3/4 dome roof cap: y=6..20 (15px deep rounded dome roof plane!)
    # Front/lower tent body: y=20..41 (straight-ish slightly bowed dome walls, x=7..40)
    for y in range(6, 42):
        if y < 20:
            # Upper 3/4 dome cap curvature
            t = (20 - y) / 14.0
            inset = int(round((t ** 1.75) * 11))
        else:
            # Lower tent walls: crisp vertical-ish dome tension (x=7..40, slight 1px bottom tuck)
            inset = 0 if y < 39 else 1
        x0 = 7 + inset
        x1 = 40 - inset

        for x in range(x0, x1 + 1):
            is_border = (x == x0 or x == x1 or y == 6 or y == 41)
            if is_border:
                c.set(x, y, R["moss"][0] if y < 37 else R["kuro"][0])
                continue

            # Bathtub waterproof groundsheet skirt at y=37..40
            if y >= 37:
                shade = 3 if x < 24 else 2
                if y == 37:
                    c.set(x, y, R["kuro"][4])
                else:
                    c.set(x, y, R["kuro"][shade])
                continue

            # Upper 3/4 rainfly roof (y=7..19) vs front wall (y=20..36)
            if y <= 19:
                # Olive outer wings + warm tan center crown fly
                dist_cx = abs(x - 23.5)
                in_tan_crown = dist_cx < (8.5 - (19 - y) * 0.22)
                # Top-left light bias
                light = (24 - x) * 0.08 + (16 - y) * 0.16
                if in_tan_crown:
                    idx = 5 if light > 1.2 else (4 if light > -0.2 else 3)
                    if (x + y) % 5 == 0 and light > 0.6:
                        idx = min(6, idx + 1)
                    c.set(x, y, R["cream"][idx])
                else:
                    idx = 4 if light > 0.9 else (3 if light > -0.5 else 2)
                    if x > 33:
                        idx = max(1, idx - 1)
                    c.set(x, y, R["moss"][idx])
            else:
                # Front elevation beneath the rainfly eave
                # Side panels olive-green, inner vestibule frame warm tan
                if x <= 13 or x >= 34:
                    idx = 3 if x < 20 else 2
                    if x >= 37:
                        idx = 1
                    if y == 20:
                        idx = 1  # Eave shadow under rainfly lip
                    c.set(x, y, R["moss"][idx])
                else:
                    idx = 4 if x < 24 else 3
                    if y in (20, 21):
                        idx = 1  # Deep 2px eave shadow under front rainfly brow
                    c.set(x, y, R["cream"][idx])

    # Crisp 3/4 rainfly eave brow line across y=19..20 (Class A top/front separation)
    for x in range(8, 40):
        arch = -1 if 16 <= x <= 31 else 0
        ey = 19 + arch
        c.set(x, ey, R["cream"][5] if 16 <= x <= 31 else R["moss"][4])
        c.set(x, ey + 1, R["moss"][0])
        if 16 <= x <= 31:
            c.set(x, 20, R["kuro"][1])

    # Crossed black fiberglass exo-poles over the 3/4 dome roof + top vent cap
    c.line(10, 17, 36, 9, R["kuro"][1])
    c.line(11, 9, 37, 17, R["kuro"][1])
    # Pole sleeve highlights
    c.line(11, 16, 23, 12, R["kuro"][3])
    c.line(12, 9, 23, 12, R["kuro"][3])
    # Top square rainfly vent cap (x=20..27, y=7..11)
    c.rect(20, 8, 27, 11, R["moss"][3])
    c.hline(20, 27, 8, R["moss"][5])
    c.hline(20, 27, 11, R["moss"][0])
    c.rect(21, 12, 26, 12, R["kuro"][1])  # Vent shadow slit

    # Arched zipped D-doorway on front face (x=15..32, y=21..38)
    for y in range(21, 39):
        arch_in = 0
        if y == 21:
            arch_in = 3
        elif y == 22:
            arch_in = 2
        elif y in (23, 24):
            arch_in = 1
        dx0 = 15 + arch_in
        dx1 = 32 - arch_in
        for x in range(dx0, dx1 + 1):
            if x == dx0 or x == dx1 or y == 21 or y == 38:
                c.set(x, y, R["kuro"][1])
                continue
            # Warm glowing interior through fine mesh screen!
            dist = math.hypot(x - 23.5, (y - 26.0) * 1.1)
            if y >= 34:
                # Cozy sleeping bag / air mat inside tent floor
                if x < 24:
                    c.set(x, y, R["teal"][3 if y == 34 else 2])
                else:
                    c.set(x, y, R["orange"][3 if y == 34 else 2])
            else:
                if dist < 2.6:
                    col = R["yellow"][5]
                elif dist < 5.2:
                    col = R["yellow"][4] if (x + y) % 2 == 0 else R["orange"][4]
                elif dist < 8.0:
                    col = R["orange"][4] if (x + y) % 2 == 0 else R["orange"][3]
                else:
                    col = R["orange"][2] if (x + y) % 2 == 0 else R["cha"][3]
                c.set(x, y, col)

    # Hanging interior lantern silhouette at top-center of doorway (x=23..24, y=23..27)
    c.vline(23, 22, 23, R["kuro"][1])
    c.hline(22, 25, 24, R["kuro"][2])
    c.rect(23, 25, 24, 26, R["cream"][6])
    c.hline(22, 25, 27, R["kuro"][2])

    # Rolled-back olive door flaps tied on left & right of doorway (x=13..15 & x=32..34)
    for y in range(23, 37):
        c.set(14, y, R["moss"][4])
        c.set(15, y, R["moss"][2])
        c.set(32, y, R["moss"][2])
        c.set(33, y, R["moss"][3])
    # Black toggle ties holding rolled flaps
    for ty in (26, 32):
        c.hline(13, 15, ty, R["kuro"][1])
        c.hline(32, 34, ty, R["kuro"][1])

    # Side air vent flaps near base
    c.rect(9, 32, 11, 34, R["kuro"][2])
    c.hline(9, 11, 32, R["moss"][4])
    c.rect(36, 32, 38, 34, R["kuro"][1])
    c.hline(36, 38, 32, R["moss"][3])

    # Cozy camp shoes / Welcome mat at threshold (x=18..29, y=40..43)
    c.rect(18, 40, 29, 43, R["straw"][2])
    c.rect(19, 40, 28, 42, R["straw"][4])
    for x in range(19, 29, 2):
        c.set(x, 41, R["aka"][4])
    # Tiny pair of tan hiking boots beside mat (x=13..16, y=40..42)
    c.rect(13, 40, 14, 42, R["cha"][4])
    c.set(13, 40, R["cha"][6])
    c.rect(15, 40, 16, 42, R["cha"][3])
    c.set(15, 40, R["cha"][5])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c14-camp-bell-glamp (4x4 = 64x64, Class A)
# Cream-canvas conical glamping bell tent strung with warm fairy lights,
# entrance rug, and wooden crate
# ---------------------------------------------------------------------------
def gen_camp_bell_glamp() -> Image.Image:
    c = Canvas(4, 4)  # 64x64

    # Ground shadow under tent + crate + rug
    c.ellipse(32, 43, 25, 8, R["asphalt"][0])
    c.rect(10, 41, 56, 49, R["asphalt"][0])
    c.rect(45, 50, 59, 57, R["asphalt"][0])
    c.rect(21, 50, 42, 58, R["ink"][0])

    # Perimeter guy-lines & pegs fanning out cleanly
    guy_pairs = [
        (9, 28, 2, 37),
        (8, 35, 2, 45),
        (54, 28, 61, 37),
        (55, 35, 61, 45),
        (14, 44, 8, 53),
        (49, 44, 57, 52),
    ]
    for x0, y0, x1, y1 in guy_pairs:
        c.line(x0, y0, x1, y1, R["straw"][4], only_empty=True)
        c.draw_peg(x1, y1)

    # Central spire pole finial at apex (x=31..32, y=3..7)
    c.vline(31, 4, 7, R["steel"][5])
    c.vline(32, 4, 7, R["steel"][2])
    c.hline(31, 32, 3, R["yellow"][4])

    # 1) Vertical cylindrical lower canvas wall: x=9..54, y=28..45 (18px tall cylinder wall!)
    for y in range(28, 47):
        curve_drop = int(round(2.5 * math.sin(((0.5) * math.pi))))  # unused helper
        for x in range(9, 55):
            # Elliptical bottom hem curvature so cylinder reads truly 3D in 3/4
            nx = (x - 31.5) / 22.5
            bot_y = int(round(44 + 3.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > bot_y:
                continue
            if x == 9 or x == 54 or y == bot_y:
                c.set(x, y, R["cream"][0])
                continue
            if y == bot_y - 1:
                c.set(x, y, R["earth"][1])  # Canvas mud-guard trim
                continue
            # Cylinder lighting left-to-right
            if x < 17:
                col = R["cream"][4]
            elif x < 27:
                col = R["cream"][5]
            elif x < 39:
                col = R["cream"][4]
            elif x < 48:
                col = R["cream"][3]
            else:
                col = R["cream"][2]
            # Vertical seam ribs on cylinder wall
            if x in (16, 47):
                col = R["cream"][2 if x < 32 else 1]
            c.set(x, y, col)

    # Half-moon mesh wall vents on left & right cylinder walls
    for vx0, vx1 in [(12, 18), (45, 51)]:
        c.rect(vx0, 36, vx1, 39, R["kuro"][2])
        c.hline(vx0 + 1, vx1 - 1, 35, R["kuro"][2])
        c.hline(vx0, vx1, 39, R["cream"][5 if vx0 < 30 else 3])

    # 2) Broad conical 3/4 roof canopy: apex (31.5, 7) -> wide eave ellipse centered at y=26
    for y in range(7, 32):
        t = (y - 7) / 21.0
        half_w = 1.5 + t * 22.5
        x0 = int(round(31.5 - half_w))
        x1 = int(round(31.5 + half_w))
        for x in range(x0, x1 + 1):
            nx = (x - 31.5) / max(half_w, 1.0)
            # Front scalloped eave curve drops to y=30 at center, y=27 at sides
            eave_y = int(round(26.5 + 3.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > eave_y and t >= 0.9:
                continue
            if y > 30:
                continue

            if x == x0 or x == x1 or y == 7:
                c.set(x, y, R["cream"][0])
                continue

            # Cone lighting: bright warm cream on top-left slope, warm golden-beige on right slope
            slope_angle = (x - 31.5) / max(half_w, 1.0)
            if slope_angle < -0.35:
                idx = 6
            elif slope_angle < 0.08:
                idx = 5
            elif slope_angle < 0.45:
                idx = 4
            elif slope_angle < 0.75:
                idx = 3
            else:
                idx = 2
            # Subtle woven cotton dither near ridge transitions
            if abs(slope_angle - 0.08) < 0.06 and (x + y) % 2 == 0:
                idx = 5
            c.set(x, y, R["cream"][idx])

    # Radial gore seam lines from apex to eave
    for ex in (14, 21, 42, 49):
        ey = 28 if ex in (14, 49) else 29
        col = R["cream"][3] if ex < 32 else R["cream"][1]
        c.line(31 if ex < 32 else 32, 8, ex, ey, col)

    # Crisp scalloped eave hem + 2px eave shadow on the cylinder wall below!
    for x in range(9, 55):
        nx = (x - 31.5) / 22.5
        eave_y = int(round(26.5 + 3.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        scallop = (x % 4 == 0)
        hy = eave_y + (1 if scallop else 0)
        c.set(x, hy - 1, R["cream"][6] if x < 34 else R["cream"][4])
        c.set(x, hy, R["cream"][1])
        if 10 <= x <= 53:
            c.set(x, hy + 1, R["cream"][0])

    # 3) Front A-frame raised glamping entrance gable & tied-back curtains (x=22..41, y=22..47)
    # Gable peak at (31..32, 22) tucked cleanly inside main cone silhouette
    for y in range(22, 48):
        if y <= 31:
            hw = int(round(0.5 + (y - 22) * 0.95))
        else:
            hw = 9
        gx0 = 31 - hw
        gx1 = 32 + hw
        for x in range(gx0, gx1 + 1):
            if y <= 31 and (x == gx0 or x == gx1):
                c.set(x, y, R["cream"][0])
            elif y <= 31 and (x == gx0 + 1 or x == gx1 - 1):
                c.set(x, y, R["cream"][6] if x < 32 else R["cream"][4])

    # Open doorway interior (x=24..39, y=24..46) glowing with cozy glamping lamp, bed & rug!
    for y in range(24, 47):
        hw = min(7, max(0, int((y - 23) * 0.85)))
        ix0 = 31 - hw
        ix1 = 32 + hw
        for x in range(ix0, ix1 + 1):
            if y >= 42:
                # Warm wooden deck / interior carpet inside doorway
                c.set(x, y, R["floorwood"][4 if (x + y) % 3 else 3])
            elif 35 <= y <= 41 and 26 <= x <= 37:
                # Cozy glamping low bed with white/terracotta blanket visible inside!
                if y <= 37:
                    c.set(x, y, R["cream"][6] if x < 33 else R["cream"][5])
                else:
                    c.set(x, y, R["aka"][5] if (x + y) % 2 == 0 else R["orange"][4])
            else:
                # Warm golden interior glow gradient around central chandelier/lamp
                dist = math.hypot(x - 31.5, y - 29.5)
                if dist < 3.0:
                    c.set(x, y, R["yellow"][5])
                elif dist < 6.0:
                    c.set(x, y, R["yellow"][4] if (x + y) % 2 == 0 else R["orange"][4])
                elif dist < 9.5:
                    c.set(x, y, R["orange"][3])
                else:
                    c.set(x, y, R["cha"][3])

    # Central brass A-frame support pole/chandelier glow inside doorway
    c.vline(31, 24, 27, R["wood"][2])
    c.draw_glow_bulb(31, 28, big=True)

    # Draped cream canvas curtains tied back on left & right of doorway!
    for y in range(25, 47):
        t = (y - 25) / 21.0
        # Left curtain sweep
        lx = int(round(30 - min(7, (y - 23) * 0.8) - (1.6 * math.sin(t * math.pi))))
        for dx in range(0, 3):
            col = R["kinari"][5 - dx] if dx < 2 else R["cream"][1]
            c.set(lx + dx, y, col)
        # Right curtain sweep
        rx = int(round(33 + min(7, (y - 23) * 0.8) + (1.6 * math.sin(t * math.pi))))
        for dx in range(0, 3):
            col = R["kinari"][4 - min(dx, 2)] if dx < 2 else R["cream"][0]
            c.set(rx - dx, y, col)
    # Curtain tie-back sashes at y=36
    c.hline(22, 25, 36, R["aka"][4])
    c.hline(38, 41, 36, R["aka"][3])

    # 4) Warm fairy string lights draped across the bell-tent eave & entrance gable!
    c.line(11, 28, 22, 31, R["kuro"][2])
    c.line(41, 31, 52, 28, R["kuro"][2])
    fairy_pts = [(12, 29), (16, 30), (21, 31), (26, 26), (31, 22), (37, 26), (42, 31), (47, 30), (51, 29)]
    for fx, fy in fairy_pts:
        c.draw_glow_bulb(fx, fy, big=False)

    # 5) Boho patterned woven entrance rug (x=21..42, y=49..57)
    c.rect(21, 49, 42, 57, R["aka"][2])
    c.rect(22, 50, 41, 56, R["cream"][4])
    c.rect(24, 51, 39, 55, R["aka"][4])
    # Geometric Kilim diamond motif in center of rug
    c.hline(28, 35, 53, R["teal"][3])
    c.hline(30, 33, 52, R["yellow"][4])
    c.hline(30, 33, 54, R["yellow"][4])
    c.set(31, 53, R["cream"][6])
    c.set(32, 53, R["cream"][6])
    # Cream rug fringe tassels on left & right ends
    for fy in range(50, 57, 2):
        c.hline(19, 20, fy, R["cream"][5])
        c.hline(43, 44, fy, R["cream"][4])

    # 6) Rustic slatted wooden crate beside entrance (x=46..57, y=44..56, Class A box!)
    # Top 3/4 slatted surface: y=44..49 (6px deep!)
    c.rect(46, 44, 57, 56, R["wood"][0])
    c.rect(47, 45, 56, 49, R["cedar"][5])
    c.hline(47, 56, 47, R["cedar"][3])  # Top plank gap
    c.hline(47, 56, 49, R["cedar"][6])  # Crisp 1px front top edge
    c.hline(47, 56, 50, R["wood"][1])   # 1px eave shadow
    # Front slatted crate face: y=51..55
    c.rect(47, 51, 56, 55, R["cedar"][3])
    c.hline(47, 56, 53, R["wood"][1])   # Crate slat gap
    c.vline(48, 51, 55, R["cedar"][4])
    c.vline(55, 51, 55, R["cedar"][2])
    # Tiny potted succulent & brass lantern sitting on top of wooden crate!
    c.rect(48, 43, 50, 45, R["brick"][4])
    c.hline(48, 50, 42, R["green"][4])
    c.set(49, 41, R["green"][5])
    c.rect(53, 42, 55, 45, R["kuro"][1])
    c.set(54, 43, R["yellow"][5])
    c.set(54, 44, R["orange"][4])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c14-camp-aframe-tent (3x2 = 48x32, Class A)
# Crisp burnt-orange and navy compact A-frame backpacking tent staked neatly
# with guy lines and sleeping pad
# ---------------------------------------------------------------------------
def gen_camp_aframe_tent() -> Image.Image:
    c = Canvas(3, 2)  # 48x32

    # Ground shadow
    c.rect(6, 24, 43, 28, R["asphalt"][0])
    c.rect(8, 28, 42, 29, R["ink"][0])

    # Taut guy-lines staked out from ridge & corners
    c.line(8, 5, 1, 20, R["straw"][4], only_empty=True)
    c.line(39, 5, 46, 20, R["straw"][4], only_empty=True)
    c.line(7, 17, 2, 26, R["straw"][4], only_empty=True)
    c.line(40, 17, 45, 26, R["straw"][4], only_empty=True)
    for px, py in [(1, 20), (46, 20), (2, 26), (45, 26)]:
        c.draw_peg(px, py)

    # 3/4 Orthographic A-Frame Ridge Tent:
    # Horizontal top ridge across x=8..39 at y=4..5
    # Broad visible 3/4 front-facing pitched roof plane: y=5..16 (12px deep!)
    # Vertical navy waterproof bathtub side/front wall & triangular center vestibule opening: y=17..26
    # Straight vertical left & right edges (x=7..40) -> zero trapezoid narrowing!
    c.rect(7, 4, 40, 26, R["orange"][0])

    # Broad 3/4 sloped burnt-orange ripstop roof plane (y=5..15)
    for y in range(5, 16):
        for x in range(8, 40):
            # Subtle catenary ridge highlight at top + sunlit top-left to warm burnt-orange bottom-right
            if y == 5:
                col = R["orange"][5] if x < 30 else R["orange"][4]
            elif y <= 8:
                col = R["orange"][4] if x < 28 else R["orange"][3]
            elif y <= 12:
                col = R["orange"][3] if x < 31 else R["orange"][2]
            else:
                col = R["orange"][2] if x < 18 else R["rooftile"][3]
            # Vertical ripstop panel seams at x=15, 24, 32
            if x in (15, 32):
                col = R["orange"][1]
            c.set(x, y, col)

    # Ridge cap tape & aluminum pole grommet tips at (8,4) and (39,4)
    c.hline(8, 39, 4, R["orange"][1])
    c.hline(9, 38, 5, R["orange"][5])
    c.set(8, 4, R["steel"][5])
    c.set(39, 4, R["steel"][5])

    # Crisp front eave edge at y=16 + 1px dark eave shadow at y=17
    c.hline(7, 40, 16, R["orange"][4])
    c.hline(7, 40, 17, R["navy"][0])

    # Lower vertical navy-blue ripstop wall & bathtub tub (x=7..40, y=18..26)
    for y in range(18, 27):
        for x in range(7, 41):
            if x == 7 or x == 40 or y == 26:
                c.set(x, y, R["navy"][0])
            elif y == 25:
                c.set(x, y, R["navy"][1])
            else:
                c.set(x, y, R["navy"][3] if x < 24 else R["navy"][2])

    # Front A-frame triangular vestibule doorway cut into roof+wall (apex at x=23..24, y=9 -> base x=15..32, y=25)
    for y in range(9, 26):
        hw = int(round((y - 9) * 0.52))
        dx0 = 23 - hw
        dx1 = 24 + hw
        for x in range(dx0, dx1 + 1):
            if x == dx0 or x == dx1:
                # Rolled burnt-orange / cream trim zipper flap
                c.set(x, y, R["orange"][5] if x == dx0 else R["orange"][3])
            elif x == dx0 + 1 or x == dx1 - 1:
                c.set(x, y, R["navy"][0])
            else:
                # Interior of backpacking tent: warm headlamp glow above + teal/yellow sleeping pad on navy floor!
                if y >= 21:
                    # Waffle foam sleeping pad extending nicely inside doorway
                    if (x + y) % 2 == 0:
                        c.set(x, y, R["teal"][4] if y < 24 else R["teal"][3])
                    else:
                        c.set(x, y, R["teal"][3] if y < 24 else R["teal"][2])
                elif y >= 18 and x <= 23:
                    # Rolled mustard pillow/sleeping bag head inside
                    c.set(x, y, R["yellow"][4] if y == 18 else R["yellow"][3])
                else:
                    dist = math.hypot(x - 23.5, y - 14.0)
                    if dist < 2.2:
                        c.set(x, y, R["yellow"][5])
                    elif dist < 4.5:
                        c.set(x, y, R["orange"][4])
                    else:
                        c.set(x, y, R["navy"][1])

    # Front upright silver aluminum A-frame pole grounded cleanly from entrance apex to base (x=24, y=9..26)
    c.vline(24, 10, 25, R["steel"][4])
    c.set(24, 9, R["steel"][6])
    c.set(24, 26, R["kuro"][1])

    # Compact rolled yellow foam sleeping pad strapped beside left front corner (x=8..14, y=24..27)
    c.rect(8, 24, 14, 27, R["kuro"][0])
    c.rect(9, 24, 13, 26, R["yellow"][4])
    c.hline(9, 13, 24, R["yellow"][5])
    c.vline(11, 24, 26, R["kuro"][1])  # Strap

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c14-camp-tarp-canopy (4x3 = 64x48, Class C)
# Elevated tan waterproof camping sun tarp canopy pitched on tall steel poles
# shading a cozy outdoor basecamp
# ---------------------------------------------------------------------------
def gen_camp_tarp_canopy() -> Image.Image:
    c = Canvas(4, 3)  # 64x48

    # Broad cast ground shadow underneath the elevated tarp (offset bottom-right)
    c.rect(10, 31, 56, 43, R["asphalt"][0])
    c.rect(12, 30, 54, 31, R["asphalt"][1])
    c.rect(12, 43, 55, 44, R["ink"][0])

    # Rear steel poles (Class C depth offset: higher ground contact y=33, darker steel)
    for rx in (12, 51):
        c.vline(rx, 21, 33, R["steel"][1])
        c.vline(rx + 1, 21, 33, R["kuro"][1])

    # Cozy shaded basecamp gear under the open tarp canopy (low profile so open space under tarp is unmistakable!)
    # 1) Woven olive/tan ground mat (x=18..46, y=33..41)
    c.rect(18, 33, 46, 41, R["midori"][1])
    c.rect(19, 34, 45, 40, R["midori"][3])
    c.hline(19, 45, 34, R["midori"][4])
    c.rect(21, 35, 43, 39, R["midori"][2])
    # 2) Compact tan hard cooler box under left-center of tarp (x=21..29, y=30..37, Class A mini prop: 4px top)
    c.rect(21, 30, 29, 37, R["wood"][0])
    c.rect(22, 31, 28, 33, R["cream"][5])
    c.hline(22, 28, 33, R["cream"][6])
    c.rect(22, 34, 28, 36, R["cream"][3])
    c.set(25, 35, R["kuro"][1])  # Latch
    # 3) Mini low wooden camp table + glowing brass lantern under right-center (x=34..43, y=31..38)
    c.rect(34, 32, 43, 35, R["cedar"][4])
    c.hline(34, 43, 32, R["cedar"][5])
    c.hline(34, 43, 35, R["wood"][1])
    c.vline(35, 36, 38, R["kuro"][1])
    c.vline(42, 36, 38, R["kuro"][1])
    # Warm glowing lantern on mini table
    c.vline(38, 29, 31, R["kuro"][2])
    c.draw_glow_bulb(38, 30, big=True)

    # Taut diagonal guy-lines from canopy corners to ground pegs
    guys = [
        (7, 5, 2, 25),
        (56, 5, 61, 25),
        (7, 21, 2, 41),
        (56, 21, 61, 41),
    ]
    for x0, y0, x1, y1 in guys:
        c.line(x0, y0, x1, y1, R["straw"][4])
        c.draw_peg(x1, y1)

    # Rectangular 3/4 Sun Tarp Canopy ("렉타 타프"): x=7..56, y=4..22 (19px deep 3/4 top surface!)
    # Strictly rectangular vertical left/right span (x=7..56) with subtle 1px catenary fabric tension sag along edges!
    for y in range(4, 24):
        side_sag = 1 if 10 <= y <= 16 else 0
        lx = 7 + side_sag
        rx = 56 - side_sag
        for x in range(lx, rx + 1):
            # Slight ridge elevation at center x=31..32 (front edge arches up 1px at center pole)
            dist_c = abs(x - 31.5) / 24.5
            top_y = 4 + (1 if dist_c > 0.35 and dist_c < 0.85 else 0)
            bot_y = 21 + (1 if 0.2 < dist_c < 0.85 else 0)
            if y < top_y or y > bot_y + 1:
                continue

            if y == bot_y + 1:
                # 1px dark underside hem shadow
                c.set(x, y, R["earth"][0])
                continue
            if x == lx or x == rx or y == top_y:
                c.set(x, y, R["soil"][1])
                continue
            if y == bot_y:
                # Crisp front tarp hem binding tape
                c.set(x, y, R["cream"][5] if x < 32 else R["cream"][4])
                continue

            # Center reinforced ridge seam (x=31..32)
            if x in (31, 32):
                c.set(x, y, R["earth"][2] if x == 32 else R["cream"][6])
                continue

            # Left wing sunlit warm tan, right wing deeper golden-tan
            if x < 31:
                idx = 5 if y < 13 else 4
                if x - y > 10:
                    idx = 6
                col = R["cream"][idx]
            else:
                idx = 4 if y < 11 else 3
                if x > 45 and y > 14:
                    idx = 2
                col = R["cream"][idx]

            # Diagonal tension fold highlights radiating gently from corners
            if abs((x - 8) - (y - 5) * 1.1) < 0.9 and y < 14:
                col = R["cream"][6]
            elif abs((55 - x) - (y - 5) * 1.1) < 0.9 and y < 14:
                col = R["cream"][4]
            c.set(x, y, col)

    # Reinforced leather/webbing corner & center pole patches on tarp
    for px, py in [(7, 4), (55, 4), (7, 20), (55, 20), (31, 3), (31, 20)]:
        c.rect(px, py, px + 1, py + 1, R["wood"][2])
        c.set(px, py, R["red"][3])  # Anodized red pole spike tip!

    # Front tall steel tarp poles (Class C slender cylindrical shading: brighter & lower ground contact y=42..44)
    # Front-left pole (x=8..9, y=22..42)
    c.vline(8, 22, 42, R["steel"][4])
    c.vline(9, 22, 42, R["steel"][1])
    c.set(8, 42, R["kuro"][1])
    # Front-right pole (x=54..55, y=22..42)
    c.vline(54, 22, 42, R["steel"][4])
    c.vline(55, 22, 42, R["steel"][1])
    c.set(54, 42, R["kuro"][1])
    # Tall central main tarp pole (x=31..32, y=21..44) with red anodized collar
    c.vline(31, 21, 44, R["steel"][5])
    c.vline(32, 21, 44, R["steel"][1])
    c.hline(31, 32, 22, R["red"][3])
    c.hline(31, 32, 32, R["steel"][2])  # Telescoping joint collar

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c14-camp-hammock-std (3x2 = 48x32, Class C)
# Freestanding wooden/steel hammock frame suspending a colorful woven
# terracotta-and-teal striped cotton hammock
# ---------------------------------------------------------------------------
def gen_camp_hammock_std() -> Image.Image:
    c = Canvas(3, 2)  # 48x32

    # Ground shadow underneath freestanding frame + curved hammock shadow
    c.rect(7, 25, 41, 29, R["asphalt"][0])
    c.ellipse(24, 27, 13, 2.5, R["ink"][0])

    # Class C Freestanding Steel Hammock Stand:
    # Rear stabilizer bar & legs (higher y=22, darker steel)
    c.hline(10, 37, 22, R["kuro"][2])
    c.hline(10, 37, 23, R["kuro"][0])
    # Rear end feet caps
    c.rect(9, 21, 10, 23, R["red"][2])
    c.rect(37, 21, 38, 23, R["red"][2])

    # Left & right diagonal depth cross-tubes connecting rear (y=22) to front base (y=27)
    c.line(11, 22, 13, 27, R["kuro"][2])
    c.line(12, 22, 14, 27, R["kuro"][0])
    c.line(36, 22, 34, 27, R["kuro"][2])
    c.line(35, 22, 33, 27, R["kuro"][0])

    # Angled U-stand upright arms rising outward from base joints (x=12->3, y=25->7 and x=35->44, y=25->7)
    for step in range(19):
        ly = 25 - step
        lx = int(round(12 - step * 0.48))
        c.set(lx, ly, R["kuro"][0])
        c.set(lx + 1, ly, R["steel"][3])
        c.set(lx + 2, ly, R["kuro"][1])

        rx = int(round(35 + step * 0.48))
        c.set(rx, ly, R["kuro"][0])
        c.set(rx - 1, ly, R["steel"][2])
        c.set(rx - 2, ly, R["kuro"][1])

    # Top suspension hooks & silver carabiners at (4, 7) and (43, 7)
    c.rect(3, 6, 5, 7, R["steel"][4])
    c.rect(42, 6, 44, 7, R["steel"][4])
    c.set(5, 8, R["steel"][6])
    c.set(42, 8, R["steel"][6])

    # White braided cotton clew ropes fanning from hooks to cedar spreader bars (x=10..11 and x=36..37)
    c.line(5, 8, 10, 9, R["cream"][5])
    c.line(5, 8, 10, 13, R["cream"][4])
    c.line(5, 9, 10, 16, R["cream"][3])

    c.line(42, 8, 37, 9, R["cream"][5])
    c.line(42, 8, 37, 13, R["cream"][4])
    c.line(42, 9, 37, 16, R["cream"][3])

    # Warm cedar wooden spreader bars in 3/4 tilt (left x=10..11, y=9..17; right x=36..37, y=9..17)
    for sy in range(9, 18):
        lx = 10 + (sy - 9) // 5
        c.set(lx, sy, R["cedar"][5])
        c.set(lx + 1, sy, R["wood"][2])
        rx = 37 - (sy - 9) // 5
        c.set(rx, sy, R["wood"][2])
        c.set(rx - 1, sy, R["cedar"][4])

    # Woven Terracotta-and-Teal Striped Cotton Hammock Bed (x=11..36, 3/4 broad curved sleeping sling!)
    stripe_palette = [
        R["aka"][4], R["aka"][5],
        R["cream"][5],
        R["teal"][3], R["teal"][4],
        R["yellow"][4],
        R["cream"][5],
        R["brick"][4], R["brick"][5],
        R["teal"][2], R["teal"][3],
    ]
    for x in range(11, 37):
        nx = (x - 23.5) / 13.0
        sag = int(round(4.2 * (1.0 - nx * nx)))  # Catenary curve deepest in center!
        top_y = 9 + sag
        bot_y = 17 + sag  # 9px visible 3/4 woven bed width!
        base_col = stripe_palette[(x - 11) % len(stripe_palette)]

        for y in range(top_y, bot_y + 1):
            if y == top_y:
                # Far/back hammock rim outline
                c.set(x, y, R["cha"][2])
            elif y == bot_y:
                # Front rolled canvas edge + dark outline
                c.set(x, y, R["cha"][1])
            elif y == bot_y - 1:
                # Sunlit front bolster rim of the hammock sling
                c.set(x, y, R["cream"][6] if base_col == R["cream"][5] else base_col)
            elif y == top_y + 1:
                # Inner shaded recess of hammock cradle
                c.set(x, y, R["cha"][3] if (x % 3 == 0) else base_col)
            else:
                c.set(x, y, base_col)

        # Cozy boho cream fringe tassels hanging 2px below the front curved edge!
        if x % 2 == 0 and 14 <= x <= 33:
            c.set(x, bot_y + 1, R["cream"][5])
            if x % 4 == 0:
                c.set(x, bot_y + 2, R["cream"][3])

    # Fluffy cream & mustard camp pillow resting on left end of hammock (x=12..16, y=10..15)
    c.rect(12, 10, 16, 15, R["cream"][1])
    c.rect(13, 11, 15, 14, R["cream"][6])
    c.set(15, 14, R["cream"][4])

    # Front stabilizer bar of the stand (foreground: lower y=27, brighter steel highlight!)
    c.hline(12, 35, 26, R["steel"][3])
    c.hline(12, 35, 27, R["kuro"][1])
    c.rect(11, 26, 12, 28, R["red"][3])
    c.rect(35, 26, 36, 28, R["red"][3])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c14-camp-folding-set (3x2 = 48x32, Class C)
# Slatted wooden roll-top camping table flanked by two khaki canvas folding
# camp chairs, enamel mugs, and lantern
# ---------------------------------------------------------------------------
def gen_camp_folding_set() -> Image.Image:
    c = Canvas(3, 2)  # 48x32

    # Ground shadows under left chair, center roll-top table, and right chair
    c.rect(3, 25, 15, 29, R["asphalt"][0])
    c.rect(16, 25, 32, 29, R["asphalt"][0])
    c.rect(33, 25, 45, 29, R["asphalt"][0])

    # --- Helper to draw a 3/4 Khaki Canvas Folding Relax Chair (never flat side-profile!) ---
    def draw_camp_chair(x0: int, facing_right: bool) -> None:
        # Chair footprint: 12px wide (x0..x0+11), y=8..28
        # Backrest tilted slightly in 3/4 view (9px wide, y=8..17)
        bx0 = x0 + (0 if facing_right else 2)
        bx1 = bx0 + 9
        # Rear aluminum frame posts
        c.vline(bx0, 8, 25, R["kuro"][1])
        c.vline(bx1, 8, 25, R["kuro"][1])
        # Khaki canvas padded backrest (y=8..16)
        c.rect(bx0, 8, bx1, 16, R["straw"][0])
        for y in range(9, 16):
            for x in range(bx0 + 1, bx1):
                col = R["straw"][4] if (y < 12 and x < bx1 - 2) else R["straw"][3]
                if y == 12:
                    col = R["straw"][2]  # Horizontal quilted stitch seam
                c.set(x, y, col)
        c.hline(bx0 + 1, bx1 - 1, 9, R["straw"][5])

        # Visible 3/4 seat cushion plane (5px deep! y=17..21) shifted 1px inward toward table
        sx0 = x0 + (2 if facing_right else 0)
        sx1 = sx0 + 9
        c.rect(sx0, 17, sx1, 21, R["straw"][0])
        c.rect(sx0 + 1, 17, sx1 - 1, 20, R["straw"][3])
        c.hline(sx0 + 1, sx1 - 1, 18, R["straw"][4])
        c.hline(sx0 + 1, sx1 - 1, 20, R["straw"][5])  # Crisp front seat edge

        # Warm wooden armrests on both left & right sides in 3/4 depth!
        if facing_right:
            c.line(bx0, 15, sx0, 18, R["cedar"][5])
            c.line(bx1, 15, sx1, 18, R["cedar"][4])
        else:
            c.line(bx0, 15, sx0, 18, R["cedar"][4])
            c.line(bx1, 15, sx1, 18, R["cedar"][5])

        # Class C Folding X-Legs with front/rear depth offset:
        # Rear legs end at y=25 (darker), front legs end at y=28 (brighter steel/black)
        c.line(sx0 + 1, 22, sx0 + 3, 28, R["steel"][3])
        c.line(sx0 + 3, 22, sx0 + 1, 27, R["kuro"][1])
        c.line(sx1 - 1, 22, sx1 - 3, 28, R["steel"][2])
        c.line(sx1 - 3, 22, sx1 - 1, 27, R["kuro"][1])
        c.hline(sx0 + 1, sx1 - 1, 27, R["kuro"][2])

    draw_camp_chair(2, facing_right=True)
    draw_camp_chair(34, facing_right=False)

    # --- Center Slatted Wooden Roll-Top Camping Table (x=16..31, y=13..28) ---
    # Rear X-legs (higher & darker, y=20..25)
    c.line(18, 20, 22, 25, R["kuro"][1])
    c.line(22, 20, 18, 25, R["kuro"][1])
    c.line(25, 20, 29, 25, R["kuro"][1])
    c.line(29, 20, 25, 25, R["kuro"][1])

    # Front X-legs (lower y=20..28 & brighter aluminum/dark steel)
    c.line(17, 20, 21, 28, R["steel"][4])
    c.line(21, 20, 17, 28, R["kuro"][2])
    c.line(26, 20, 30, 28, R["steel"][3])
    c.line(30, 20, 26, 28, R["kuro"][2])

    # Roll-top slatted oak/cedar tabletop: x=15..32, y=13..19 (7px deep 3/4 rectangle!)
    c.rect(15, 13, 32, 20, R["wood"][0])
    for x in range(16, 32):
        # Vertical roll-top wood slats every 2px
        is_groove = (x % 2 == 1)
        for y in range(14, 19):
            if is_groove:
                c.set(x, y, R["cedar"][3] if y < 17 else R["cedar"][2])
            else:
                c.set(x, y, R["cedar"][5] if x < 26 else R["cedar"][4])
        # Front 1px sunlit wood bevel at y=19
        c.set(x, 19, R["cedar"][4] if is_groove else R["cedar"][6])
    # 1px underside shadow rail at y=20
    c.hline(16, 31, 20, R["wood"][1])

    # Props on Roll-Top Table:
    # 1) Left teal enamel camp mug (x=17..19, y=12..15)
    c.rect(17, 13, 19, 15, R["teal"][3])
    c.hline(17, 19, 12, R["white"][5])  # Enamel rim
    c.set(18, 12, R["wood"][1])         # Hot coffee inside!
    c.set(16, 14, R["teal"][2])         # Mug handle

    # 2) Right red/cream enamel camp mug (x=28..30, y=13..16)
    c.rect(28, 14, 30, 16, R["red"][3])
    c.hline(28, 30, 13, R["white"][5])
    c.set(29, 13, R["wood"][1])
    c.set(31, 15, R["red"][2])

    # 3) Center glowing vintage brass mini camp lantern (x=22..25, y=9..15)
    c.hline(23, 24, 9, R["yellow"][3])   # Brass cap
    c.hline(22, 25, 10, R["kuro"][1])    # Hood brim
    c.rect(23, 11, 24, 13, R["yellow"][5])
    c.set(22, 12, R["orange"][4])
    c.set(25, 12, R["orange"][4])
    c.rect(22, 14, 25, 15, R["cha"][4])  # Brass fuel tank base
    c.set(23, 14, R["yellow"][4])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c14-camp-cot-sleeping (3x2 = 48x32, Class A)
# Elevated khaki folding camp cot topped with a puffy mustard-and-navy down
# sleeping bag, travel pillow, and camp lantern
# ---------------------------------------------------------------------------
def gen_camp_cot_sleeping() -> Image.Image:
    c = Canvas(3, 2)  # 48x32

    # Ground shadow under cot (x=3..39) and beside mini lantern stand (x=40..46)
    c.rect(4, 25, 40, 29, R["asphalt"][0])
    c.rect(40, 26, 46, 29, R["asphalt"][0])

    # Cot folding scissor X-legs underneath (3 pairs across x=5..37, rear higher/darker, front lower/brighter)
    for lx in (6, 20, 33):
        # Rear scissor leg (y=21..25)
        c.line(lx + 1, 21, lx + 4, 25, R["kuro"][1])
        c.line(lx + 4, 21, lx + 1, 25, R["kuro"][1])
        # Front scissor leg (y=22..28)
        c.line(lx, 22, lx + 4, 28, R["steel"][4])
        c.line(lx + 4, 22, lx, 28, R["kuro"][2])
        c.set(lx, 28, R["kuro"][0])
        c.set(lx + 4, 28, R["kuro"][0])

    # Rectangular Class A Camp Cot Deck: x=2..38, y=8..22 (zero trapezoid! Vertical left/right ends!)
    # Top plane: y=8..18 (11px deep 3/4 horizontal sleeping surface!)
    # Front aluminum rail & taut khaki apron: y=19..21
    c.rect(2, 8, 38, 22, R["kuro"][0])

    # Khaki cot canvas deck visible around head end (x=3..13, y=9..18)
    c.rect(3, 9, 37, 18, R["straw"][3])
    c.hline(3, 37, 9, R["straw"][4])
    # Aluminum end spreader bars on left (x=3) & right (x=37)
    c.vline(3, 9, 19, R["steel"][4])
    c.vline(37, 9, 19, R["steel"][3])
    # Front horizontal cot rail & khaki side skirt (y=19..21)
    c.hline(3, 37, 19, R["steel"][5])
    c.hline(3, 37, 20, R["straw"][2])
    c.hline(3, 37, 21, R["straw"][0])

    # Plush quilted camp travel pillow on head of cot (x=4..11, y=10..17)
    c.rect(4, 10, 11, 17, R["navy"][1])
    c.rect(5, 10, 10, 15, R["kinari"][5])
    c.hline(5, 10, 11, R["white"][6])
    c.hline(5, 10, 16, R["kinari"][3])  # Pillow front thickness

    # Puffy Mustard-and-Navy Down Sleeping Bag (x=11..36, y=7..20, Class A quilted volume!)
    # Top 3/4 puffy surface: y=8..17 (10px deep!), front puffy thickness: y=18..20
    c.rect(11, 7, 36, 20, R["navy"][0])
    for x in range(12, 36):
        # Folded-back navy collar flap at x=12..16!
        is_collar = (x <= 16)
        baffle = ((x - 17) % 4 == 0) and not is_collar
        for y in range(8, 20):
            if is_collar:
                if y <= 16:
                    col = R["navy"][4] if y < 12 else R["navy"][3]
                    if x == 16:
                        col = R["navy"][5]  # Folded cuff highlight
                else:
                    col = R["navy"][2]
                c.set(x, y, col)
            else:
                if y <= 16:
                    # Broad 3/4 mustard down top plane
                    if baffle:
                        col = R["yellow"][2]
                    elif y <= 10:
                        col = R["yellow"][5] if x < 30 else R["yellow"][4]
                    elif y <= 14:
                        col = R["yellow"][4]
                    else:
                        col = R["yellow"][3]
                elif y == 17:
                    # Crisp 1px front ridge highlight along puffy sleeping bag
                    col = R["yellow"][3] if baffle else R["yellow"][5]
                elif y == 18:
                    # Front side baffle face
                    col = R["orange"][2] if baffle else R["yellow"][2]
                else:
                    # Navy bottom zipper piping along y=19
                    col = R["navy"][2]
                c.set(x, y, col)

    # Cozy glowing camp lantern resting on a low wooden stump/stool beside foot of cot (x=40..45, y=16..28)
    c.rect(40, 23, 45, 28, R["wood"][0])
    c.rect(41, 23, 44, 25, R["cedar"][5])  # 3px mini stool top
    c.rect(41, 26, 44, 27, R["cedar"][3])
    # Glowing lantern atop mini stool (x=41..44, y=16..22)
    c.hline(42, 43, 16, R["kuro"][2])
    c.hline(41, 44, 17, R["red"][3])       # Classic red enamel lantern hood!
    c.rect(42, 18, 43, 20, R["yellow"][5])
    c.set(41, 19, R["orange"][4])
    c.set(44, 19, R["orange"][4])
    c.rect(41, 21, 44, 22, R["red"][2])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c14-camp-car-awning (3x2 = 48x32, Class A)
# Organized car-camping gear stack of olive-green folding cargo boxes with
# wood tabletop, coffee dripper, and mat
# ---------------------------------------------------------------------------
def gen_camp_car_awning() -> Image.Image:
    c = Canvas(3, 2)  # 48x32

    # Ground shadow & woven car-camping ground mat (x=2..45, y=20..29)
    c.rect(3, 22, 46, 30, R["asphalt"][0])
    c.rect(2, 20, 45, 28, R["earth"][0])
    c.rect(3, 21, 44, 27, R["straw"][2])
    # Subtle striped border on camp mat
    c.hline(3, 44, 21, R["straw"][3])
    c.hline(3, 44, 26, R["aka"][3])
    for mx in range(4, 44, 4):
        c.set(mx, 26, R["cream"][4])

    # --- Left Main Double Olive Folding Cargo Box with Slatted Wood Tabletop (x=5..28, y=9..27, Class A!) ---
    # 1) Rectangular 3/4 Slatted Walnut/Cedar Wood Top Plane: y=9..15 (7px deep!)
    c.rect(5, 9, 28, 27, R["moss"][0])
    for x in range(6, 28):
        plank_gap = (x in (11, 17, 23))
        for y in range(10, 15):
            if plank_gap:
                c.set(x, y, R["wood"][2])
            else:
                c.set(x, y, R["cedar"][5] if y < 13 else R["cedar"][4])
        # 1px crisp front edge of wood lid at y=15
        c.set(x, 15, R["cedar"][3] if plank_gap else R["cedar"][6])
    # Wood lid outer rim outline
    c.hline(5, 28, 9, R["wood"][1])
    c.vline(5, 9, 15, R["wood"][1])
    c.vline(28, 9, 15, R["wood"][1])

    # 2) 1px Eave Shadow under wooden tabletop overhang (y=16)
    c.hline(6, 27, 16, R["kuro"][0])

    # 3) Olive-Green Molded Ribbed Cargo Box Front Face (y=17..26)
    c.rect(6, 17, 27, 26, R["moss"][3])
    # Horizontal & vertical molded industrial ribs + twin black buckle latches + white gear badge
    c.hline(6, 27, 21, R["moss"][1])  # Mid stacking seam (2 stacked folding boxes!)
    c.hline(6, 27, 22, R["moss"][4])
    for rx in (9, 13, 20, 24):
        c.vline(rx, 18, 20, R["moss"][2])
        c.vline(rx + 1, 18, 20, R["moss"][4])
        c.vline(rx, 23, 25, R["moss"][2])
        c.vline(rx + 1, 23, 25, R["moss"][4])
    # Black folding latch handles & white camp brand sticker label
    c.rect(15, 18, 18, 19, R["white"][5])
    c.set(16, 18, R["orange"][3])
    c.rect(16, 23, 17, 24, R["kuro"][1])

    # --- Pour-Over Coffee Dripper Station on the Wooden Tabletop! ---
    # 1) Glass coffee carafe + ceramic V60 cone dripper (x=8..12, y=4..12)
    c.rect(9, 9, 11, 12, R["glass"][2])     # Dark brewed coffee in glass server
    c.set(9, 10, R["wood"][1])
    c.set(11, 9, R["glass"][6])             # Glass specular highlight
    c.set(8, 10, R["kuro"][1])              # Server handle
    # White ceramic V60 cone dripper sitting on top (inverted cone: wide rim y=5..6 -> narrow base y=7..8)
    c.hline(9, 11, 4, R["cream"][6])        # Paper filter rim peeking out
    c.hline(8, 12, 5, R["white"][6])        # Wide upper cone rim
    c.hline(8, 12, 6, R["white"][4])
    c.hline(9, 11, 7, R["white"][5])        # Narrow cone tip
    c.hline(9, 11, 8, R["white"][3])        # Dripper base saucer on carafe

    # 2) Silver gooseneck pour-over kettle (x=15..20, y=6..12)
    c.rect(16, 8, 19, 12, R["steel"][3])
    c.vline(16, 8, 12, R["steel"][5])
    c.hline(16, 19, 7, R["steel"][6])
    c.set(17, 6, R["wood"][2])              # Wooden lid knob
    c.line(15, 11, 13, 8, R["steel"][5])    # Slender gooseneck spout!
    c.vline(20, 8, 11, R["kuro"][1])        # Kettle handle

    # 3) Mustard enamel coffee mug (x=22..25, y=9..12)
    c.rect(23, 10, 25, 12, R["yellow"][4])
    c.hline(23, 25, 9, R["white"][6])
    c.set(24, 9, R["wood"][1])

    # --- Right Secondary Tan/Olive Cargo Crate + Rolled Car-Awning Bag on Top (x=30..43, y=9..26, Class A!) ---
    c.rect(30, 12, 43, 26, R["moss"][0])
    # Top 3/4 tan lid plane: y=13..17 (5px deep!)
    c.rect(31, 13, 42, 17, R["cream"][4])
    c.hline(31, 42, 13, R["cream"][5])
    c.hline(31, 42, 17, R["cream"][6])      # Front lip
    c.hline(31, 42, 18, R["soil"][0])       # 1px eave shadow
    # Front tan/olive body: y=19..25
    c.rect(31, 19, 42, 25, R["straw"][3])
    c.rect(33, 20, 40, 24, R["moss"][2])
    c.hline(35, 38, 21, R["kuro"][1])       # Recessed handle

    # Rolled khaki canvas roof-awning / tarp duffel strapped across top of right crate (x=29..44, y=9..13)
    c.rect(29, 9, 44, 13, R["kuro"][0])
    c.rect(30, 9, 43, 11, R["straw"][4])
    c.hline(30, 43, 9, R["straw"][5])
    c.hline(30, 43, 12, R["straw"][2])
    # Twin black compression straps
    c.vline(33, 9, 12, R["kuro"][1])
    c.vline(40, 9, 12, R["kuro"][1])
    c.vline(43, 10, 12, R["steel"][4])      # Awning aluminum rail endcap

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c14-camp-garland-pl (3x3 = 48x48, Class C)
# Pair of slim black camp lantern poles stringing warm glowing Edison string
# bulbs and colorful cloth pennants
# ---------------------------------------------------------------------------
def gen_camp_garland_pl() -> Image.Image:
    c = Canvas(3, 3)  # 48x48

    # Ground shadows at left & right pole bases + subtle center cord shadow dots
    c.rect(3, 42, 13, 45, R["asphalt"][0])
    c.rect(35, 42, 45, 45, R["asphalt"][0])

    # Outer guy-lines stabilizing the tall lantern poles against string tension
    c.line(6, 16, 1, 41, R["straw"][4], only_empty=True)
    c.line(41, 16, 46, 41, R["straw"][4], only_empty=True)
    c.draw_peg(1, 41)
    c.draw_peg(46, 41)

    # Left & Right Slim Matte-Black Anodized Camp Poles (Class C 2px tubular poles + tripod ground fork)
    for px in (6, 40):
        # Tripod base legs (rear leg higher, front legs lower)
        c.line(px, 37, px - 2, 42, R["kuro"][2])
        c.line(px + 1, 37, px + 3, 43, R["kuro"][1])
        c.vline(px, 6, 43, R["steel"][3])
        c.vline(px + 1, 6, 43, R["kuro"][0])
        # Brass joint collars along pole
        for cy in (16, 28):
            c.hline(px, px + 1, cy, R["yellow"][3])
        # Brass shepherd-hook top finial
        c.hline(px, px + 1, 5, R["yellow"][4])

    # Side lantern hanger hook on right pole (x=36..39, y=25..33) suspending a glowing vintage brass lantern!
    c.hline(36, 39, 25, R["kuro"][2])
    c.set(36, 26, R["kuro"][2])
    c.hline(35, 37, 27, R["cha"][4])
    c.draw_glow_bulb(36, 29, big=True)
    c.hline(35, 37, 31, R["cha"][3])

    # Cute wooden camp plaque / coiled orange extension reel at left pole base (x=8..13, y=38..43)
    c.rect(8, 38, 13, 43, R["wood"][0])
    c.rect(9, 38, 12, 40, R["cedar"][5])  # 3px 3/4 top of mini crate/sign block
    c.rect(9, 41, 12, 42, R["cedar"][3])
    c.set(10, 37, R["green"][4])
    c.set(11, 37, R["orange"][4])

    # --- Upper String: Catenary Black Cord + 6 Warm Glowing Edison Bulbs (y=8..14) ---
    prev_x, prev_y = 7, 8
    for x in range(8, 41):
        nx = (x - 23.5) / 16.5
        cy = int(round(13.0 - 5.0 * (nx * nx)))
        c.line(prev_x, prev_y, x, cy, R["kuro"][1])
        prev_x, prev_y = x, cy

    bulb_xs = [11, 16, 21, 26, 31, 36]
    for bx in bulb_xs:
        nx = (bx - 23.5) / 16.5
        cy = int(round(13.0 - 5.0 * (nx * nx)))
        c.set(bx, cy + 1, R["kuro"][2])  # Brass/black bulb socket
        c.draw_glow_bulb(bx, cy + 3, big=True)

    # --- Lower String: Catenary Cord + Colorful Triangular Cloth Pennants ("삼각 가랜드", y=19..28) ---
    prev_x, prev_y = 7, 19
    cord_y: dict[int, int] = {7: 19}
    for x in range(8, 41):
        nx = (x - 23.5) / 16.5
        cy = int(round(23.5 - 4.5 * (nx * nx)))
        cord_y[x] = cy
        c.line(prev_x, prev_y, x, cy, R["straw"][3])
        prev_x, prev_y = x, cy

    # 7 festive cloth triangular bunting flags hanging along lower cord
    pennants = [
        (9, R["orange"]),
        (13, R["teal"]),
        (17, R["yellow"]),
        (21, R["aka"]),
        (25, R["cream"]),
        (29, R["teal"]),
        (33, R["orange"]),
    ]
    for px0, ramp in pennants:
        # Each pennant is 4px wide at top cord, tapering to 1px tip 5px below
        base_y = cord_y[px0 + 1]
        for row in range(1, 6):
            y = base_y + row
            if row <= 2:
                xs = range(px0, px0 + 4)
            elif row <= 4:
                xs = range(px0 + 1, px0 + 3)
            else:
                xs = range(px0 + 1, px0 + 2)
            for idx_x, x in enumerate(xs):
                tone = ramp[5 if idx_x == 0 else 4] if row < 4 else ramp[3]
                c.set(x, y, tone)

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c14-camp-shower-tent (2x3 = 32x48, Class A)
# Tall slender teal-and-grey vertical pop-up outdoor camping privacy
# changing/shower tent with rolled door flap
# ---------------------------------------------------------------------------
def gen_camp_shower_tent() -> Image.Image:
    c = Canvas(2, 3)  # 32x48

    # Ground shadow biased bottom-right
    c.rect(7, 40, 28, 45, R["asphalt"][0])
    c.rect(9, 45, 27, 46, R["ink"][0])

    # Guy-lines & stakes on left & right sides
    c.line(6, 20, 1, 39, R["straw"][4], only_empty=True)
    c.line(25, 20, 30, 39, R["straw"][4], only_empty=True)
    c.draw_peg(1, 39)
    c.draw_peg(30, 39)

    # Tall Vertical Pop-Up Tent Body: x=6..25 (20px wide), y=4..43
    # Strictly vertical walls x=6..25 from y=12..43 (zero trapezoid!)
    # 1) Top 3/4 Arched Pop-Up Roof Cap: y=4..12 (9px deep visible top roof plane!)
    for y in range(4, 13):
        inset = 2 if y == 4 else (1 if y in (5, 6) else 0)
        x0 = 6 + inset
        x1 = 25 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 4:
                c.set(x, y, R["teal"][0])
            else:
                # Silver-grey UV-coated roof crown with teal outer trim
                if 10 <= x <= 21 and 6 <= y <= 10:
                    col = R["coolwhite"][4] if (x + y < 24) else R["coolwhite"][3]
                else:
                    col = R["teal"][4] if x < 18 else R["teal"][3]
                c.set(x, y, col)

    # Crossed spring-steel roof straps & dark mesh top shower-hose vent (x=14..17, y=7..9)
    c.line(8, 5, 23, 11, R["kuro"][2])
    c.line(8, 11, 23, 5, R["kuro"][2])
    c.rect(14, 7, 17, 9, R["kuro"][1])
    c.hline(14, 17, 7, R["steel"][4])

    # Crisp 3/4 front eave seam (y=12..13)
    c.hline(6, 25, 12, R["coolwhite"][5])  # Spring-steel pop-up wire piping!
    c.hline(6, 25, 13, R["teal"][0])       # Eave shadow

    # 2) Vertical Front & Corner Walls: x=6..25, y=14..43
    for y in range(14, 44):
        for x in range(6, 26):
            if x == 6 or x == 25 or y == 43:
                c.set(x, y, R["teal"][0] if y < 40 else R["kuro"][0])
            elif x == 7 or x == 24:
                # Silver-grey pop-up spring-wire vertical piping frames!
                c.set(x, y, R["coolwhite"][4] if x == 7 else R["coolwhite"][2])
            elif y >= 40:
                # Dark grey waterproof PE mud skirt at base
                c.set(x, y, R["steel"][2] if x < 16 else R["steel"][1])
            else:
                # Vibrant teal ripstop nylon body
                idx = 4 if (x < 13 and y < 28) else (3 if x < 20 else 2)
                c.set(x, y, R["teal"][idx])

    # 3) Tall Zippered Arch Privacy Doorway (x=10..21, y=17..42)
    for y in range(17, 43):
        in_x = 1 if y == 17 else 0
        dx0 = 10 + in_x
        dx1 = 21 - in_x
        for x in range(dx0, dx1 + 1):
            if x == dx0 or x == dx1 or y == 17:
                c.set(x, y, R["kuro"][1])
            elif y >= 40:
                # Wooden slatted shower duckboard mat on tent floor!
                c.set(x, y, R["cedar"][5] if x % 2 == 0 else R["wood"][2])
            else:
                # Shaded silver-lined waterproof interior of changing/shower tent
                col = R["steel"][2] if x < 17 else R["steel"][1]
                if y < 21:
                    col = R["kuro"][1]
                c.set(x, y, col)

    # Interior details inside open doorway:
    # Black solar camp shower bag & chrome showerhead hanging at top (x=14..17, y=19..26)
    c.rect(14, 19, 17, 22, R["kuro"][0])
    c.set(15, 20, R["steel"][3])
    c.vline(16, 23, 25, R["steel"][4])      # Flexible hose
    c.hline(15, 17, 26, R["steel"][6])      # Chrome showerhead
    # Tiny sparkling water droplets below showerhead
    for wx, wy in [(15, 28), (17, 29), (16, 31), (15, 33)]:
        c.set(wx, wy, R["glass"][5])
    # Fresh white/mustard towel hung on interior side hook (x=11..13, y=25..32)
    c.rect(11, 25, 13, 32, R["cream"][5])
    c.hline(11, 13, 30, R["yellow"][4])     # Towel stripe
    c.vline(13, 25, 32, R["cream"][3])

    # 4) Rolled-Up Teal Door Flap secured neatly above doorway at y=15..18 (x=10..21)
    c.rect(10, 15, 21, 17, R["teal"][1])
    c.hline(10, 21, 15, R["teal"][5])
    c.hline(10, 21, 16, R["teal"][4])
    # Twin black toggle straps holding the rolled door flap
    c.vline(13, 15, 17, R["kuro"][1])
    c.vline(18, 15, 17, R["kuro"][1])

    # Exterior mesh toiletry pocket on right front trim (x=22..23, y=26..31)
    c.rect(22, 27, 23, 31, R["kuro"][2])
    c.set(22, 26, R["orange"][4])           # Shampoo bottle cap peeking out!

    return c.img


ITEMS = [
    ("mo2k-c14-camp-dome-tent", "A", 3, 3, "4인용 돔 텐트", gen_camp_dome_tent),
    ("mo2k-c14-camp-bell-glamp", "A", 4, 4, "감성 벨텐트", gen_camp_bell_glamp),
    ("mo2k-c14-camp-aframe-tent", "A", 3, 2, "백패킹 삼각텐트", gen_camp_aframe_tent),
    ("mo2k-c14-camp-tarp-canopy", "C", 4, 3, "대형 렉타 타프", gen_camp_tarp_canopy),
    ("mo2k-c14-camp-hammock-std", "C", 3, 2, "스탠드 해먹", gen_camp_hammock_std),
    ("mo2k-c14-camp-folding-set", "C", 3, 2, "롤테이블·체어", gen_camp_folding_set),
    ("mo2k-c14-camp-cot-sleeping", "A", 3, 2, "야전침대·침낭", gen_camp_cot_sleeping),
    ("mo2k-c14-camp-car-awning", "A", 3, 2, "차박 폴딩박스", gen_camp_car_awning),
    ("mo2k-c14-camp-garland-pl", "C", 3, 3, "알전구·가랜드폴", gen_camp_garland_pl),
    ("mo2k-c14-camp-shower-tent", "A", 2, 3, "팝업 샤워텐트", gen_camp_shower_tent),
]


def strict_self_check(item_id: str, img: Image.Image, w_tiles: int, h_tiles: int) -> None:
    assert img.size == (w_tiles * 16, h_tiles * 16), f"{item_id}: bad size {img.size}"
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: binary alpha violation at ({x},{y}) a={a}"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id}: palette violation {(r,g,b)} at ({x},{y})"
    assert opaque > 100, f"{item_id}: too few opaque pixels ({opaque})"


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols = 4
    rows = math.ceil(len(rendered) / cols)
    cell_w = 300
    cell_h = 330
    pad = 20
    header_h = 48

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 27, 38, 255))
    draw = ImageDraw.Draw(sheet)

    font = ImageFont.load_default()
    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c14_b04 (Camping Tents, Tarp, Glamping, Hammock) - 4x QA Sheet [fable-city]",
        fill=(242, 232, 196, 255),
        font=font,
    )

    for idx, (item_id, fclass, wt, ht, _ko, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card box
        draw.rectangle([cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(40, 38, 54, 255), outline=(84, 76, 104, 255))

        # 4x scaled sprite centered in upper 264px area with subtle checkerboard + 64px tile grid
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 18 + (260 - up.height) // 2

        for gy in range(0, up.height, 8):
            for gx in range(0, up.width, 8):
                chk = (54, 52, 70, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (46, 44, 60, 255)
                draw.rectangle([sx + gx, sy + gy, sx + min(gx + 7, up.width - 1), sy + min(gy + 7, up.height - 1)], fill=chk)

        sheet.alpha_composite(up, (sx, sy))

        # 16px (64px at 4x) tile boundary grid overlay
        for tx in range(0, wt + 1):
            gx = sx + tx * 64
            draw.line([(gx, sy), (gx, sy + up.height)], fill=(95, 90, 120, 140))
        for ty in range(0, ht + 1):
            gy = sy + ty * 64
            draw.line([(sx, gy), (sx + up.width, gy)], fill=(95, 90, 120, 140))

        short_id = item_id.replace("mo2k-c14-", "")
        draw.text((cx0 + 14, cy0 + cell_h - 42), f"{short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 14, cy0 + cell_h - 24),
            f"Class {fclass} | {wt}x{ht} ({img.width}x{img.height}px)",
            fill=(164, 220, 192, 255) if fclass == "A" else (246, 204, 124, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for item_id, fclass, wt, ht, ko, fn in ITEMS:
        img = fn()
        strict_self_check(item_id, img, wt, ht)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, fclass, wt, ht, ko, img))
        print(f"OK  {item_id}.png  ({img.width}x{img.height}px, Class {fclass})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
