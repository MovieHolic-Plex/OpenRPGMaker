#!/usr/bin/env python3
"""OGv2 Murim Worker MU-07 — Jianghu Street Stalls, Leitai Stage & Sect Courtyard Props.

Generates 6 strict 3/4 top-down pixel-art sprites into tiledata/murim-ogv2-bundle/pieces/
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0):
  1. mu-prop-leitai-stage.png   (64x64)
  2. mu-prop-baozi-stall.png    (48x48)
  3. mu-prop-sect-banners.png   (48x48)
  4. mu-prop-bronze-ding.png    (32x48)
  5. mu-prop-escort-cart.png    (48x32)
  6. mu-prop-courtyard-well.png (32x32)
"""
from __future__ import annotations

import json
import math
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


RAMPS = _load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mu-prop-leitai-stage.png (64x64)
#    Martial Arts Tournament Leitai Arena (비무대 뇌대)
# ---------------------------------------------------------------------------
def build_leitai_stage() -> Image.Image:
    cv = Canvas(64, 64)

    # Ground contact shadows under platform & projecting south steps
    cv.hline(4, 60, 55, C("asphalt", 0))
    cv.hline(5, 59, 56, C("asphalt", 0))
    cv.hline(19, 44, 61, C("asphalt", 0))
    cv.hline(20, 43, 62, C("asphalt", 0))

    # 1) Spacious 3/4 Top Platform Deck (x=4..59, y=8..41, 34px deep top surface!)
    # Outer darkwood & crimson-lacquered timber deck frame
    cv.rect(4, 8, 59, 41, C("darkwood", 1))
    cv.hline(5, 58, 9, C("red", 4))
    cv.hline(5, 58, 10, C("red", 3))
    cv.hline(5, 58, 39, C("red", 3))
    cv.hline(5, 58, 40, C("red", 2))
    cv.vline(5, 9, 40, C("red", 4))
    cv.vline(6, 9, 40, C("red", 3))
    cv.vline(57, 9, 40, C("red", 2))
    cv.vline(58, 9, 40, C("red", 1))

    # Inner floor base: pavement spandrels + inlaid octagonal flagstone fighting arena
    for y in range(11, 39):
        for x in range(7, 57):
            # Octagonal chamfer test inside (7..56, 11..38)
            dx_edge = min(x - 7, 56 - x)
            dy_edge = min(y - 11, 38 - y)
            oct_sum = dx_edge + int(dy_edge * 1.45)
            if oct_sum < 10:
                # Outer spandrel corners in cool carved pavement
                col = C("pavement", 4) if (x + y < 48) else C("pavement", 3)
                if oct_sum == 9:
                    col = C("red", 2)  # crimson octagonal inlay border!
            elif oct_sum == 10:
                col = C("yellow", 3) if (x + y) % 2 == 0 else C("red", 3)
            else:
                # Spacious octagonal flagstone arena floor with ashlar block joints
                bx = (x - 7) % 8
                by = (y - 11) % 5
                row_shift = 4 if ((y - 11) // 5) % 2 == 1 else 0
                bxs = (x - 7 + row_shift) % 8
                if by == 0 or bxs == 0:
                    col = C("flagstone", 2)
                elif by == 1 and bxs in (1, 2):
                    col = C("flagstone", 5)
                elif (x + y) < 52:
                    col = C("flagstone", 4)
                else:
                    col = C("flagstone", 3)
            cv.set(x, y, col)

    # Crisp inner timber edge bevel
    cv.hline(7, 56, 11, C("darkwood", 2))
    cv.vline(7, 11, 38, C("darkwood", 2))

    # 2) Central Circular Yin-Yang / Taiji Emblem (3/4 foreshortened ellipse at cx=31.5, cy=24.5)
    cx, cy = 31.5, 24.5
    rx_out, ry_out = 14.2, 10.2
    rx_in, ry_in = 12.2, 8.6

    for y in range(13, 37):
        for x in range(16, 48):
            nx = (x - cx) / rx_out
            ny = (y - cy) / ry_out
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            nx_i = (x - cx) / rx_in
            ny_i = (y - cy) / ry_in
            r2_i = nx_i * nx_i + ny_i * ny_i
            if r2_i > 1.0:
                # Carved stone & brass outer taiji ring
                if r2 > 0.86:
                    cv.set(x, y, C("pavement", 1) if ny > 0.2 else C("stone", 2))
                else:
                    # 8 radial bagua tick marks (pure geometric dashes, zero letters)
                    ang = math.atan2(ny, nx)
                    seg = abs(((ang / (math.pi / 4)) + 8.5) % 1.0 - 0.5)
                    if seg < 0.14:
                        cv.set(x, y, C("yellow", 4) if nx + ny < 0 else C("yellow", 3))
                    else:
                        cv.set(x, y, C("stone", 6) if nx + ny < 0 else C("stone", 4))
                continue

            # Inside Taiji Yin-Yang disc!
            # Upper-left fish lobe center (-0.0, -0.5) and lower-right lobe (+0.0, +0.5) in rotated coords
            # Rotate slightly (-20 deg) for dynamic martial symmetry
            ca, sa = 0.94, -0.34
            ux = nx_i * ca - ny_i * sa
            uy = nx_i * sa + ny_i * ca

            d_top = math.hypot(ux, uy + 0.48)
            d_bot = math.hypot(ux, uy - 0.48)

            # Determine White (Yang) vs Navy (Yin)
            if d_top < 0.19:
                is_white = False  # Single clean Navy eye inside White lobe
            elif d_bot < 0.19:
                is_white = True   # Single clean White eye inside Navy lobe
            elif d_top < 0.48:
                is_white = True
            elif d_bot < 0.48:
                is_white = False
            else:
                is_white = ux < 0.0

            if is_white:
                if r2_i > 0.85:
                    col = C("white", 4)
                elif nx_i + ny_i < -0.25:
                    col = C("white", 6)
                elif nx_i + ny_i < 0.35:
                    col = C("white", 5)
                else:
                    col = C("white", 4)
            else:
                if r2_i > 0.85:
                    col = C("navy", 0)
                elif nx_i + ny_i < -0.2:
                    col = C("navy", 3)
                elif nx_i + ny_i < 0.35:
                    col = C("navy", 2)
                else:
                    col = C("navy", 1)
            cv.set(x, y, col)

    # 3) Elevated Platform Front Wall (x=4..59, y=41..54)
    # Overhanging red timber cornice lip (y=41..43)
    cv.hline(4, 59, 41, C("yellow", 4))
    cv.hline(4, 59, 42, C("red", 4))
    cv.hline(4, 59, 43, C("darkwood", 1))

    # Timber-framed stone substructure wall (y=44..51) + carved stone plinth base (y=52..54)
    for y in range(44, 52):
        for x in range(5, 59):
            if x in (5, 58):
                col = C("darkwood", 0)
            elif x in (6, 7, 18, 19, 44, 45, 56, 57):
                # Red lacquered structural pillars
                col = C("red", 3) if (x % 2 == 0 and x < 46) else C("red", 2)
                if y == 44:
                    col = C("red", 1)
            elif y in (44, 51):
                col = C("red", 2) if y == 51 else C("darkwood", 1)
            else:
                # Recessed carved grey stone frieze panels
                col = C("stone", 3) if (x + y) % 5 != 0 else C("stone", 4)
                if y == 45:
                    col = C("pavement", 1)
                elif x > 45:
                    col = C("pavement", 2)
            cv.set(x, y, col)

    # Decorative brass studs & cloud relief accents on left/right front bays
    for bx in (11, 14, 49, 52):
        cv.rect(bx, 47, bx + 1, 48, C("yellow", 4))
        cv.set(bx, 47, C("yellow", 5))

    # Heavy carved stone foundation base (y=52..54)
    cv.hline(4, 59, 52, C("stone", 5))
    cv.hline(4, 59, 53, C("stone", 3))
    cv.hline(4, 59, 54, C("pavement", 1))
    for sx in range(10, 56, 8):
        cv.vline(sx, 52, 54, C("stone", 2))

    # 4) Four Corner Red Wooden Posts with Golden Finials & Silk Tassels
    def draw_corner_post(px: int, top_y: int, bot_y: int, tassel_dir: int) -> None:
        # Stone column drum base on deck
        cv.rect(px - 1, bot_y - 2, px + 4, bot_y, C("stone", 2))
        cv.hline(px, px + 3, bot_y - 2, C("stone", 5))
        # Red lacquered wooden pillar shaft (4px wide)
        for y in range(top_y + 3, bot_y - 1):
            cv.set(px, y, C("darkwood", 1))
            cv.set(px + 1, y, C("red", 4))
            cv.set(px + 2, y, C("red", 3))
            cv.set(px + 3, y, C("maple", 1))
        # Golden collar ring
        cv.hline(px, px + 3, top_y + 4, C("yellow", 4))
        cv.set(px + 1, top_y + 4, C("yellow", 5))
        # Bronze-gold lotus finial cap
        cv.hline(px, px + 3, top_y + 2, C("cha", 2))
        cv.hline(px, px + 3, top_y + 1, C("yellow", 4))
        cv.hline(px + 1, px + 2, top_y, C("yellow", 5))
        cv.set(px + 1, top_y, C("cream", 6))

        # Hanging crimson & gold silk tassel swinging outward/inward
        tx = px + 4 if tassel_dir > 0 else px - 2
        cv.set(tx, top_y + 4, C("yellow", 4))
        cv.set(tx, top_y + 5, C("yellow", 5))
        cv.hline(tx, tx + 1, top_y + 6, C("red", 4))
        for ty in range(top_y + 7, top_y + 12):
            cv.set(tx, ty, C("red", 4) if ty < top_y + 10 else C("red", 3))
            cv.set(tx + 1, ty, C("red", 2) if ty < top_y + 11 else C("yellow", 4))
        cv.set(tx, top_y + 12, C("yellow", 4))

    # North-west & North-east corner posts
    draw_corner_post(5, 2, 13, 1)
    draw_corner_post(55, 2, 13, -1)
    # Ceremonial silk cord draped slightly at north corners
    cv.line(9, 6, 15, 9, C("red", 3))
    cv.line(54, 6, 48, 9, C("red", 3))

    # South-west & South-east corner posts (rising high above front corners!)
    draw_corner_post(5, 28, 42, 1)
    draw_corner_post(55, 28, 42, -1)

    # 5) Projecting Front South Stone Steps (x=19..44, y=42..60)
    # Stepped stone cheek balustrades with crimson cap rails (x=19..22 and x=41..44)
    for step_i in range(6):
        sy0 = 43 + step_i * 3
        sy1 = min(60, sy0 + 3)
        # Left balustrade block
        cv.rect(19, sy0, 22, sy1, C("stone", 3))
        cv.hline(19, 22, sy0, C("stone", 6))
        cv.vline(19, sy0, sy1, C("stone", 1))
        cv.vline(22, sy0, sy1, C("stone", 2))
        # Right balustrade block
        cv.rect(41, sy0, 44, sy1, C("stone", 2))
        cv.hline(41, 44, sy0, C("stone", 5))
        cv.vline(41, sy0, sy1, C("stone", 1))
        cv.vline(44, sy0, sy1, C("pavement", 0))

        # Horizontal stone stair tread + riser (x=23..40)
        ty = 43 + step_i * 3
        cv.hline(23, 40, ty, C("stone", 6))
        cv.hline(23, 40, ty + 1, C("stone", 4))
        cv.hline(23, 40, ty + 2, C("pavement", 1))
        # Central crimson-and-gold ceremonial runner / relief strip down steps
        cv.hline(29, 34, ty, C("red", 4))
        cv.hline(29, 34, ty + 1, C("red", 3))
        cv.hline(29, 34, ty + 2, C("maple", 1))
        cv.set(29, ty, C("yellow", 4))
        cv.set(34, ty, C("yellow", 4))

    # Carved brass-capped stone newel posts at bottom of south steps (y=56..60)
    for nx in (19, 41):
        cv.rect(nx, 55, nx + 3, 60, C("stone", 4))
        cv.hline(nx, nx + 3, 55, C("yellow", 5))
        cv.hline(nx, nx + 3, 56, C("red", 3))
        cv.vline(nx, 55, 60, C("stone", 1))
        cv.vline(nx + 3, 55, 60, C("pavement", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mu-prop-baozi-stall.png (48x48)
#    Jianghu Steamed-Bun & Noodle Street Stall (만두 국수 노점)
# ---------------------------------------------------------------------------
def build_baozi_stall() -> Image.Image:
    cv = Canvas(48, 48)

    # Contact shadows under counter, bamboo poles & two customer stools
    cv.hline(5, 42, 36, C("asphalt", 0))
    cv.hline(6, 41, 37, C("asphalt", 0))
    cv.hline(9, 19, 45, C("asphalt", 0))
    cv.hline(26, 36, 45, C("asphalt", 0))

    # 1) Rear Bamboo Support Poles (x=6..7, x=40..41, y=5..25)
    for px in (6, 40):
        for y in range(5, 25):
            cv.set(px, y, C("moss", 4) if y % 5 != 0 else C("straw", 4))
            cv.set(px + 1, y, C("foliage", 2) if y % 5 != 0 else C("moss", 2))

    # Under-canopy shadow backdrop & hanging spice/garlic braid + menu board (pure wood grain, no letters)
    cv.rect(7, 17, 40, 22, C("darkwood", 1))
    # Hanging dried red chili / garlic strings under left-center eave
    for dy in range(4):
        cv.set(23, 18 + dy, C("red", 4))
        cv.set(24, 18 + dy, C("red", 3))
        cv.set(26, 18 + dy, C("cream", 5))

    # Small warm Jianghu paper lantern hanging at left front pole (x=8..11, y=18..23)
    cv.vline(9, 17, 18, C("darkwood", 2))
    cv.hline(8, 11, 19, C("red", 3))
    cv.rect(8, 20, 11, 22, C("orange", 4))
    cv.rect(9, 20, 10, 21, C("yellow", 5))
    cv.set(9, 20, C("cream", 6))
    cv.hline(8, 11, 23, C("red", 2))
    cv.set(9, 24, C("yellow", 4))

    # 2) Wooden Counter & Brick Broth Stove Unit (x=5..42, y=22..36)
    # 3/4 Top surface of counter (x=5..30, y=22..29 — 8px deep!)
    for y in range(22, 30):
        for x in range(5, 31):
            if y == 22 or x == 5:
                col = C("darkwood", 2)
            elif y == 29:
                col = C("wood", 6)
            elif (y - 22) % 3 == 0:
                col = C("wood", 4)
            else:
                col = C("floorwood", 5) if x < 20 else C("floorwood", 4)
            cv.set(x, y, col)

    # Counter front apron (x=6..30, y=30..35)
    for y in range(30, 36):
        for x in range(6, 31):
            if y == 30:
                col = C("darkwood", 1)
            elif y == 35:
                col = C("darkwood", 0)
            elif x % 4 == 0:
                col = C("darkwood", 2)
            else:
                col = C("wood", 3) if y < 33 else C("wood", 2)
            cv.set(x, y, col)
    cv.hline(7, 29, 32, C("wood", 4))  # horizontal stretcher batten

    # Right-side Clay/Brick Broth Stove & Iron Cauldron (x=30..42, y=21..35)
    # 3/4 stove top deck (y=22..29)
    cv.rect(30, 22, 42, 29, C("stone", 4))
    cv.hline(30, 42, 22, C("stone", 2))
    cv.vline(42, 22, 35, C("pavement", 0))
    # Brick stove front body (y=29..35) with glowing firemouth!
    for y in range(29, 36):
        for x in range(30, 42):
            if y == 29:
                col = C("stone", 5)
            elif y == 35:
                col = C("brick", 0)
            elif (x + (y % 2) * 2) % 4 == 0 or y % 2 == 0:
                col = C("brick", 2)
            else:
                col = C("brick", 3) if x < 38 else C("brick", 1)
            cv.set(x, y, col)
    # Glowing stove hearth arch at front (x=34..38, y=31..35)
    cv.rect(34, 31, 38, 35, C("darkwood", 0))
    cv.hline(35, 37, 32, C("orange", 3))
    cv.hline(35, 37, 33, C("orange", 4))
    cv.hline(35, 37, 34, C("yellow", 5))
    cv.set(36, 34, C("cream", 6))

    # Iron Cauldron Broth Pot set into stove top (cx=36.0, cy=24.5, rx=5.2, ry=3.4)
    cv.ellipse_fill(36.0, 25.0, 5.4, 3.5, C("kuro", 0))
    cv.ellipse_fill(36.0, 24.5, 5.2, 3.2, C("kuro", 2))
    cv.ellipse_fill(36.0, 24.3, 4.4, 2.5, C("steel", 2))
    # Rich simmering golden noodle broth inside cauldron
    cv.ellipse_fill(36.0, 24.4, 3.6, 1.9, C("yellow", 4))
    cv.hline(34, 37, 24, C("yellow", 5))
    cv.set(35, 24, C("cream", 6))
    cv.set(37, 25, C("green", 4))  # chopped scallion fleck
    cv.set(34, 25, C("green", 3))
    # Wooden soup ladle handle resting across rim
    cv.line(37, 24, 41, 20, C("wood", 5))
    cv.set(41, 20, C("cedar", 6))

    # Porcelain noodle bowls & chopstick holder on front-left counter (x=7..12, y=25..28)
    cv.rect(7, 26, 10, 28, C("white", 4))
    cv.hline(7, 10, 26, C("white", 6))
    cv.hline(7, 10, 27, C("blue", 3))
    # Chopstick bamboo cylinder
    cv.rect(26, 25, 28, 28, C("cedar", 3))
    cv.hline(26, 28, 25, C("straw", 5))
    cv.vline(27, 23, 25, C("cream", 5))
    cv.vline(28, 23, 25, C("straw", 5))

    # 3) Stacked Round Bamboo Steamer Baskets (cedar/straw) on Counter
    def draw_steamer_tier(cx: float, cy: float, rx: float, open_buns: bool) -> None:
        # Outer cylindrical side wall of bamboo basket (3px tall)
        x0, x1 = int(round(cx - rx)), int(round(cx + rx))
        for y in range(int(cy), int(cy) + 4):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    col = C("wood", 1)
                elif y == int(cy) + 3:
                    col = C("cedar", 2)
                elif x < cx - 1:
                    col = C("straw", 4) if y % 2 == 0 else C("cedar", 5)
                elif x < cx + 2:
                    col = C("cedar", 4)
                else:
                    col = C("cedar", 3) if y % 2 == 0 else C("wood", 3)
                cv.set(x, y, col)
        # Top elliptical bamboo rim
        cv.ellipse_fill(cx, cy, rx, 2.2, C("cedar", 2))
        cv.ellipse_fill(cx, cy, rx - 0.7, 1.7, C("straw", 5))
        if open_buns:
            # Dark steamer interior + 4 plump white baozi buns!
            cv.ellipse_fill(cx, cy + 0.2, rx - 1.4, 1.3, C("wood", 2))
            for bx, by in [
                (int(cx) - 2, int(cy) - 1),
                (int(cx) + 1, int(cy) - 1),
                (int(cx) - 1, int(cy) + 1),
                (int(cx) + 2, int(cy)),
            ]:
                cv.rect(bx, by, bx + 1, by + 1, C("white", 6))
                cv.set(bx + 1, by + 1, C("white", 4))
                cv.set(bx, by, C("cream", 6))
        else:
            # Woven bamboo dome lid
            cv.ellipse_fill(cx, cy - 0.4, rx - 1.2, 1.4, C("straw", 4))
            cv.hline(int(cx) - 2, int(cx) + 2, int(cy) - 1, C("straw", 5))
            cv.hline(int(cx) - 1, int(cx) + 1, int(cy) - 1, C("cedar", 3))  # woven handle loop

    # Secondary 2-tier closed steamer stack (cx=22.5)
    draw_steamer_tier(22.5, 23.0, 3.6, open_buns=False)
    draw_steamer_tier(22.5, 20.0, 3.6, open_buns=False)

    # Tall 3-tier open baozi steamer stack (cx=15.0)
    draw_steamer_tier(15.0, 24.0, 4.6, open_buns=False)
    draw_steamer_tier(15.0, 21.0, 4.6, open_buns=False)
    draw_steamer_tier(15.0, 18.0, 4.6, open_buns=True)

    # 4) Angled Straw/Cream Cloth Canopy on Bamboo Poles (x=3..44, y=3..18)
    # Front bamboo poles rising to support front eave (x=5..6 and x=41..42, y=16..36)
    for px in (5, 41):
        for y in range(16, 36):
            cv.set(px, y, C("straw", 4) if y % 5 == 0 else C("moss", 4))
            cv.set(px + 1, y, C("moss", 2) if y % 5 == 0 else C("foliage", 2))

    # Sloped 3/4 woven straw & cream cloth canopy top surface (y=3..15)
    for y in range(3, 16):
        t = (y - 3) / 12.0
        x0 = int(round(6 - 3 * t))
        x1 = int(round(41 + 3 * t))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = C("straw", 1)
            elif y == 3:
                # Top bamboo ridge pole
                col = C("straw", 4) if x % 6 != 0 else C("moss", 3)
            elif y == 4:
                col = C("moss", 2)
            elif (x - x0) % 7 == 0:
                # Stitched seam / bamboo rafter rib under canvas
                col = C("straw", 3) if y < 11 else C("straw", 2)
            else:
                # Alternating warm cream & woven straw cloth panels
                panel = ((x - x0) // 7) % 2
                if panel == 0:
                    col = C("cream", 6) if y < 8 else (C("cream", 5) if y < 13 else C("cream", 4))
                else:
                    col = C("straw", 5) if y < 9 else (C("straw", 4) if y < 13 else C("straw", 3))
            cv.set(x, y, col)

    # Front scalloped cloth valance (y=16..18, x=3..44)
    cv.hline(3, 44, 16, C("red", 3))  # crimson hem cord
    for x in range(3, 45):
        dip = (x % 4) in (1, 2)
        cv.set(x, 17, C("cream", 4) if (x // 4) % 2 == 0 else C("straw", 3))
        if dip:
            cv.set(x, 18, C("straw", 1))
        else:
            cv.set(x, 17, C("straw", 2))

    # Bamboo cross-tie knots at front awning corners
    cv.rect(4, 15, 6, 16, C("straw", 5))
    cv.rect(41, 15, 43, 16, C("straw", 4))

    # 5) Crisp White Steam Wisps Puffing Up from Steamer Baskets & Broth Cauldron!
    steam_pixels = [
        # Above baozi steamer (x=13..18, y=9..17)
        (14, 16, C("white", 6)), (15, 16, C("white", 5)),
        (13, 15, C("white", 6)), (14, 15, C("coolwhite", 5)),
        (14, 14, C("white", 6)), (15, 14, C("white", 6)),
        (15, 13, C("coolwhite", 4)), (16, 13, C("white", 6)),
        (14, 11, C("white", 6)), (15, 11, C("coolwhite", 5)),
        (13, 10, C("white", 5)),
        # Secondary wisp
        (18, 16, C("white", 5)), (19, 15, C("white", 6)), (18, 14, C("coolwhite", 4)),
        # Broth pot steam curl (x=35..38, y=18..22)
        (35, 22, C("white", 6)), (36, 21, C("white", 6)),
        (35, 20, C("coolwhite", 5)), (36, 19, C("white", 5)),
    ]
    for sx, sy, scol in steam_pixels:
        cv.set(sx, sy, scol)

    # 6) Two Low Wooden Stools in Front of Stall (y=37..45)
    def draw_stool(sx: int, sy: int) -> None:
        # 3/4 rectangular wooden seat top (9x4 px)
        cv.rect(sx, sy, sx + 8, sy + 3, C("cedar", 5))
        cv.hline(sx, sx + 8, sy, C("wood", 2))
        cv.hline(sx + 1, sx + 7, sy + 1, C("cedar", 6))
        cv.hline(sx, sx + 8, sy + 3, C("wood", 3))
        cv.vline(sx, sy, sy + 3, C("wood", 2))
        cv.vline(sx + 8, sy, sy + 3, C("darkwood", 1))
        # Splayed wooden legs & stretcher bar (sy+4..sy+7)
        cv.vline(sx + 1, sy + 4, sy + 7, C("wood", 4))
        cv.vline(sx + 2, sy + 4, sy + 7, C("darkwood", 2))
        cv.vline(sx + 6, sy + 4, sy + 7, C("wood", 3))
        cv.vline(sx + 7, sy + 4, sy + 7, C("darkwood", 1))
        # Back legs peeking in 3/4
        cv.vline(sx + 3, sy + 4, sy + 6, C("darkwood", 1))
        cv.vline(sx + 5, sy + 4, sy + 6, C("darkwood", 1))
        # Horizontal stretcher rung
        cv.hline(sx + 2, sx + 6, sy + 5, C("wood", 4))

    draw_stool(10, 38)
    draw_stool(27, 38)

    return cv.im


# ---------------------------------------------------------------------------
# 3. mu-prop-sect-banners.png (48x48)
#    Towering Sect Heraldic Flagpoles (문파 대장기 깃대)
# ---------------------------------------------------------------------------
def build_sect_banners() -> Image.Image:
    cv = Canvas(48, 48)

    # Contact shadows under twin carved stone flagpole blocks
    cv.hline(3, 45, 45, C("asphalt", 0))
    cv.hline(4, 44, 46, C("asphalt", 0))

    # 1) Paved Flagstone Courtyard Sill & Twin Carved Stone Pedestal Blocks (y=31..45)
    # Connecting courtyard flagstone threshold between pedestals (3/4 top visible)
    for y in range(34, 43):
        for x in range(18, 29):
            col = C("flagstone", 4) if y < 40 else C("flagstone", 2)
            if y == 34:
                col = C("flagstone", 2)
            elif y == 40:
                col = C("flagstone", 5)
            cv.set(x, y, col)

    def draw_stone_pedestal(bx: int, by: int, pole_x: int) -> None:
        # bx..bx+15 (16px wide), 3/4 top face y=by..by+6 (7px deep!), front riser y=by+7..by+12
        for y in range(by, by + 7):
            for x in range(bx, bx + 16):
                if x == bx or y == by:
                    col = C("stone", 2)
                elif x == bx + 15:
                    col = C("stone", 1)
                elif y == by + 6:
                    col = C("stone", 6)
                else:
                    col = C("stone", 5) if (x + y) < (bx + by + 12) else C("stone", 4)
                cv.set(x, y, col)

        # Front carved relief riser (by+7..by+12)
        for y in range(by + 7, by + 13):
            for x in range(bx, bx + 16):
                if x == bx:
                    col = C("stone", 1)
                elif x == bx + 15 or y == by + 12:
                    col = C("pavement", 0)
                elif (by + 8 <= y <= by + 10) and (bx + 3 <= x <= bx + 12):
                    # Recessed carved cloud-scroll stone panel
                    col = C("pavement", 3) if (x + y) % 3 == 0 else C("pavement", 2)
                else:
                    col = C("stone", 3) if x < bx + 12 else C("stone", 2)
                cv.set(x, y, col)

        # Raised 3/4 carved lotus stone drum collar around flagpole base
        cv.ellipse_fill(pole_x + 1.0, by + 3.5, 4.2, 2.3, C("stone", 2))
        cv.ellipse_fill(pole_x + 1.0, by + 3.2, 3.6, 1.8, C("stone", 6))

        # Twin heavy darkwood clamping cheek uprights (협주) locking pole into stone block
        for cx_off in (-2, 3):
            ux = pole_x + cx_off
            cv.vline(ux, by - 4, by + 4, C("darkwood", 4 if cx_off < 0 else 2))
            cv.vline(ux + 1, by - 4, by + 4, C("darkwood", 1))
            cv.set(ux, by - 4, C("yellow", 4))  # brass cap

        # Iron binding bands across clamping uprights & pole
        cv.hline(pole_x - 2, pole_x + 4, by - 2, C("steel", 4))
        cv.hline(pole_x - 2, pole_x + 4, by + 1, C("steel", 3))

    draw_stone_pedestal(3, 32, 8)
    draw_stone_pedestal(25, 33, 29)

    # 2) Dramatic Wuxia War Banners (drawn before pole front highlights for crisp layering)
    # Banner A (Left, x=11..24, y=6..29): Crimson & Gold Notched/Serrated Wuxia War Banner
    for y in range(6, 28):
        dy = y - 6
        # Serrated flame-tooth triangular taper on right fly edge (clean gap before right pole)
        base_w = 12 - int(dy * 0.25)
        tooth = (dy % 4)
        fly_x = 11 + base_w + (2 if tooth == 0 else (1 if tooth == 1 else 0))
        wave = 1 if (7 <= dy <= 13) else 0
        for x in range(11, fly_x + 1):
            is_top = y == 6
            is_bot = dy >= 20 or x >= fly_x - 1
            if is_top or is_bot or x == fly_x:
                # Ornate golden cloud-tooth border
                col = C("yellow", 5) if (x + y) % 3 == 0 else C("yellow", 4)
                if x == fly_x and tooth >= 2:
                    col = C("yellow", 3)
            elif x == 12 or y == 7 or x == fly_x - 2:
                # Cloud scroll inner trim line
                col = C("yellow", 4) if (x + y) % 2 == 0 else C("red", 2)
            else:
                # Rippling crimson silk field
                shade = 4 if ((x - 11 + wave) % 6 < 3 and y < 20) else 3
                if (x - 11) % 6 == 5:
                    shade = 2
                col = C("red", shade)
            cv.set(x, y, col)

    # Pure Geometric Golden Sun-Flame / Martial Diamond Emblem on Left Banner (NO letters!)
    em_x, em_y = 16, 14
    cv.vline(em_x, em_y - 3, em_y + 3, C("yellow", 5))
    cv.hline(em_x - 2, em_x + 2, em_y, C("yellow", 5))
    cv.rect(em_x - 1, em_y - 2, em_x + 1, em_y + 2, C("yellow", 4))
    cv.set(em_x, em_y, C("cream", 6))
    cv.set(em_x - 2, em_y - 2, C("yellow", 4))
    cv.set(em_x + 2, em_y - 2, C("yellow", 4))
    cv.set(em_x - 2, em_y + 2, C("yellow", 3))
    cv.set(em_x + 2, em_y + 2, C("yellow", 3))

    # Fluttering crimson/gold bottom tail ribbon on Left Banner
    for i, (tx, ty) in enumerate([(12, 28), (13, 29), (14, 30), (16, 28), (17, 29)]):
        cv.set(tx, ty, C("yellow", 4) if i in (2, 4) else C("red", 3))

    # Banner B (Right, x=32..46, y=8..31): Indigo-Navy & Jade-Teal Serrated Wuxia War Banner
    for y in range(8, 30):
        dy = y - 8
        base_w = 13 - int(dy * 0.25)
        tooth = (dy % 4)
        fly_x = min(46, 32 + base_w + (2 if tooth == 0 else (1 if tooth == 1 else 0)))
        wave = 1 if (5 <= dy <= 12) else 0
        for x in range(32, fly_x + 1):
            is_top = y == 8
            is_bot = dy >= 20 or x >= fly_x - 1
            if is_top or is_bot or x == fly_x:
                # Jade-teal & silver cloud border
                col = C("teal", 5) if (x + y) % 3 == 0 else C("teal", 4)
                if x == fly_x and tooth >= 2:
                    col = C("teal", 3)
            elif x == 33 or y == 9 or x == fly_x - 2:
                col = C("teal", 3) if (x + y) % 2 == 0 else C("navy", 1)
            else:
                shade = 3 if ((x - 32 + wave) % 6 < 3 and y < 22) else 2
                if (x - 32) % 6 == 5:
                    shade = 1
                col = C("navy", shade)
            cv.set(x, y, col)

    # Pure Geometric Jade Crescent & Sword-Star Crest on Right Banner (NO letters!)
    rx_c, ry_c = 37, 16
    cv.vline(rx_c, ry_c - 3, ry_c + 3, C("coolwhite", 5))
    cv.hline(rx_c - 2, rx_c + 2, ry_c, C("teal", 5))
    cv.rect(rx_c - 1, ry_c - 1, rx_c + 1, ry_c + 1, C("teal", 4))
    cv.set(rx_c, ry_c, C("white", 6))
    cv.set(rx_c - 2, ry_c - 2, C("teal", 4))
    cv.set(rx_c - 2, ry_c + 2, C("teal", 4))

    # Fluttering navy/teal tail ribbons on Right Banner
    for i, (tx, ty) in enumerate([(33, 30), (34, 31), (35, 32), (37, 30), (38, 31)]):
        cv.set(tx, ty, C("teal", 4) if i in (2, 4) else C("navy", 2))

    # 3) Pair of Tall Darkwood Flagpoles, Yardarms & Bronze Spear Finials
    def draw_flagpole(px: int, top_y: int, bot_y: int, banner_y: int, is_crimson: bool) -> None:
        # 3px-wide tall darkwood pole
        for y in range(top_y + 4, bot_y + 1):
            cv.set(px, y, C("darkwood", 5) if y % 7 != 0 else C("yellow", 4))
            cv.set(px + 1, y, C("darkwood", 3) if y % 7 != 0 else C("yellow", 3))
            cv.set(px + 2, y, C("darkwood", 1))
        # Horizontal darkwood yardarm bar at top of banner
        yard_r = 13 if is_crimson else 14
        cv.hline(px - 2, px + yard_r, banner_y - 1, C("darkwood", 4))
        cv.hline(px - 2, px + yard_r, banner_y, C("darkwood", 1))
        cv.set(px - 2, banner_y - 1, C("yellow", 5))
        cv.set(px + yard_r, banner_y - 1, C("yellow", 4))
        # Hanging small silk tassel off left tip of yardarm
        tassel_col = C("red", 4) if is_crimson else C("teal", 4)
        cv.vline(px - 2, banner_y + 1, banner_y + 3, tassel_col)
        cv.set(px - 2, banner_y + 4, C("yellow", 4))
        # Bronze spearhead finial + red/teal horsehair plume at pole peak
        cv.vline(px + 1, top_y, top_y + 3, C("yellow", 5))
        cv.set(px, top_y + 2, C("yellow", 4))
        cv.set(px + 2, top_y + 2, C("yellow", 3))
        cv.set(px + 1, top_y, C("cream", 6))
        cv.hline(px, px + 2, top_y + 3, tassel_col)

    draw_flagpole(8, 1, 35, 6, True)
    draw_flagpole(29, 3, 36, 8, False)

    return cv.im


# ---------------------------------------------------------------------------
# 4. mu-prop-bronze-ding.png (32x48)
#    Giant Sect Courtyard Bronze Tripod Censer (청동 대형 향로 정)
# ---------------------------------------------------------------------------
def build_bronze_ding() -> Image.Image:
    cv = Canvas(32, 48)

    # Contact shadow under stone pedestal slab
    cv.hline(2, 29, 45, C("asphalt", 0))
    cv.hline(3, 28, 46, C("asphalt", 0))

    # 1) Monumental Carved Stone Slab Base (x=2..29, y=34..45)
    # 3/4 Top surface of stone slab (y=34..40, 7px deep!)
    for y in range(34, 41):
        inset = max(0, 36 - y)
        x0, x1 = 2 + inset, 29 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or y == 34:
                col = C("stone", 2)
            elif x == x1:
                col = C("stone", 1)
            elif y == 40:
                col = C("stone", 6)
            else:
                # Subtle warm reflection in center + flagstone slab joints
                d = math.hypot(x - 15.5, (y - 37.5) * 1.5)
                if d < 5.0:
                    col = C("stone", 3)
                elif (x in (10, 21)):
                    col = C("stone", 3)
                else:
                    col = C("stone", 5) if x < 20 else C("stone", 4)
            cv.set(x, y, col)

    # Chiseled stone front riser (y=41..44)
    for y in range(41, 45):
        for x in range(2, 30):
            if x == 2:
                col = C("stone", 1)
            elif x == 29 or y == 44:
                col = C("pavement", 0)
            elif y in (42, 43) and 5 <= x <= 26 and x not in (15, 16):
                col = C("pavement", 2) if x < 16 else C("pavement", 1)
            else:
                col = C("stone", 3) if x < 22 else C("stone", 2)
            cv.set(x, y, col)

    # 2) Three Cabriole Patinated Bronze Legs (Left, Right, and Front-Center Tripod Leg)
    # Left leg (x=5..9, y=28..38)
    for dy in range(11):
        y = 28 + dy
        x0 = 5 if 2 <= dy <= 8 else 6
        x1 = 9 if dy < 5 else 8
        for x in range(x0, x1 + 1):
            if x == x0:
                col = C("teal", 0)
            elif x == x0 + 1:
                col = C("yellow", 4) if dy < 3 else C("midori", 5)
            elif x == x1:
                col = C("cha", 0)
            else:
                col = C("teal", 3)
            cv.set(x, y, col)
    cv.hline(5, 8, 38, C("cha", 0))

    # Right leg (x=22..26, y=28..38)
    for dy in range(11):
        y = 28 + dy
        x0 = 22 if dy < 5 else 23
        x1 = 26 if 2 <= dy <= 8 else 25
        for x in range(x0, x1 + 1):
            if x == x1:
                col = C("cha", 0)
            elif x == x0:
                col = C("midori", 4) if dy >= 3 else C("yellow", 3)
            else:
                col = C("teal", 1) if dy > 5 else C("midori", 2)
            cv.set(x, y, col)
    cv.hline(23, 26, 38, C("cha", 0))

    # 3) Twin Upright Loop Ear Handles (쌍귀, y=11..18)
    for side in (-1, 1):
        hx0 = 4 if side < 0 else 24
        hx1 = 7 if side < 0 else 27
        for y in range(11, 19):
            for x in range(hx0, hx1 + 1):
                # Hollow center slot at y=13..16
                if 13 <= y <= 16 and x in (hx0 + 1, hx1 - 1) and (hx1 - hx0 >= 3):
                    if (side < 0 and x == 6) or (side > 0 and x == 25):
                        continue
                if x == hx0 or x == hx1 or y == 11:
                    col = C("yellow", 4) if (y <= 12 and x < 26) else C("teal", 0)
                else:
                    col = C("midori", 5) if side < 0 else C("teal", 3)
                cv.set(x, y, col)
        cv.hline(hx0 + 1, hx1 - 1, 11, C("yellow", 5 if side < 0 else 4))

    # 4) Monumental Patinated Bronze Cauldron Belly (x=5..26, y=17..32)
    for y in range(17, 33):
        ny = (y - 24.0) / 8.5
        hw = int(round(10.8 * math.sqrt(max(0.05, 1.0 - 0.68 * ny * ny))))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 32:
                cv.set(x, y, C("teal", 0) if x < 16 else C("cha", 0))
                continue
            nx = (x - 15.5) / 10.5
            light = -0.55 * nx - 0.35 * ny + 0.52
            verdigris = ((x * 3 + y * 5) % 7 < 3)
            if light > 0.78:
                col = C("yellow", 5) if not verdigris else C("teal", 5)
            elif light > 0.58:
                col = C("midori", 5) if not verdigris else C("teal", 4)
            elif light > 0.40:
                col = C("midori", 4) if not verdigris else C("teal", 3)
            elif light > 0.22:
                col = C("midori", 2) if not verdigris else C("teal", 2)
            else:
                col = C("midori", 1) if not verdigris else C("teal", 1)
            cv.set(x, y, col)

    # Ornate Taotie / Thunder-Scroll Relief Band (y=22..26)
    for x in range(6, 26):
        cv.set(x, 22, C("yellow", 4) if x < 20 else C("yellow", 3))
        cv.set(x, 26, C("yellow", 3) if x < 19 else C("yellow", 2))
        for y in range(23, 26):
            if (x + y) % 3 == 0:
                cv.set(x, y, C("yellow", 5) if x < 18 else C("midori", 4))
            elif x % 4 == 0:
                cv.set(x, y, C("teal", 4) if x < 19 else C("teal", 2))
            else:
                cv.set(x, y, C("midori", 1))

    # Central bronze beast-mask boss on front belly (x=13..18, y=23..26)
    cv.rect(13, 23, 18, 26, C("cha", 1))
    cv.hline(14, 17, 23, C("yellow", 5))
    cv.set(14, 24, C("orange", 4))  # gleaming bronze eye left
    cv.set(17, 24, C("orange", 4))  # gleaming bronze eye right
    cv.hline(15, 16, 25, C("teal", 4))

    # Front-center Third Tripod Leg (삼족 정면 다리, x=14..17, y=30..40)
    for y in range(30, 41):
        cv.set(14, y, C("teal", 0))
        cv.set(15, y, C("yellow", 4) if y < 34 else C("midori", 5))
        cv.set(16, y, C("teal", 3) if y < 36 else C("midori", 3))
        cv.set(17, y, C("cha", 0))
    cv.hline(14, 17, 30, C("yellow", 5))
    cv.hline(13, 18, 40, C("cha", 0))
    cv.hline(14, 17, 39, C("yellow", 3))

    # 5) 3/4 Open Top Rim & Glowing Orange Incense Embers Inside (x=5..26, y=13..20)
    cv.ellipse_fill(15.5, 17.0, 10.2, 3.6, C("teal", 0))
    cv.ellipse_fill(15.5, 16.8, 9.5, 3.1, C("yellow", 4))
    cv.ellipse_fill(15.5, 16.8, 8.6, 2.5, C("midori", 5))
    # Inner incense ash bowl & glowing orange/gold embers!
    cv.ellipse_fill(15.5, 17.0, 7.4, 1.9, C("soil", 1))
    cv.ellipse_fill(15.5, 17.1, 6.2, 1.5, C("orange", 2))
    cv.ellipse_fill(15.5, 17.1, 4.6, 1.1, C("orange", 4))
    cv.hline(13, 18, 17, C("orange", 5))
    cv.hline(14, 17, 17, C("yellow", 5))
    cv.set(15, 16, C("orange", 4))
    cv.set(17, 16, C("orange", 5))
    cv.set(12, 17, C("orange", 4))
    cv.set(19, 17, C("orange", 3))

    # Three planted crimson joss incense sticks with glowing orange tips (y=12..16)
    for ix, iy in [(14, 12), (16, 11), (18, 12)]:
        cv.vline(ix, iy + 1, 16, C("red", 3))
        cv.set(ix, iy, C("orange", 5))

    # 6) Graceful Curling White Incense Smoke Wisp (y=1..11, bold crisp silhouette)
    smoke_pts = [
        (15, 10, C("coolwhite", 3)), (16, 10, C("white", 6)), (17, 10, C("coolwhite", 4)),
        (14, 9, C("coolwhite", 3)), (15, 9, C("white", 6)), (16, 9, C("white", 5)),
        (13, 8, C("coolwhite", 3)), (14, 8, C("white", 6)), (15, 8, C("coolwhite", 5)),
        (14, 7, C("coolwhite", 4)), (15, 7, C("white", 6)), (16, 7, C("coolwhite", 4)),
        (15, 6, C("coolwhite", 3)), (16, 6, C("white", 6)), (17, 6, C("white", 5)),
        (16, 5, C("coolwhite", 4)), (17, 5, C("white", 6)), (18, 5, C("coolwhite", 3)),
        (15, 4, C("coolwhite", 3)), (16, 4, C("white", 6)), (17, 4, C("coolwhite", 5)),
        (14, 3, C("coolwhite", 3)), (15, 3, C("white", 6)), (16, 3, C("coolwhite", 4)),
        (14, 2, C("white", 6)), (15, 2, C("coolwhite", 3)),
        (15, 1, C("coolwhite", 4)),
    ]
    for sx, sy, scol in smoke_pts:
        cv.set(sx, sy, scol)

    return cv.im


# ---------------------------------------------------------------------------
# 5. mu-prop-escort-cart.png (48x32)
#    Biaoju Armed Escort Treasure Cart (표국 운송 마차)
# ---------------------------------------------------------------------------
def build_escort_cart() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground contact shadow beneath wagon bed, wheels & front prop stand
    cv.hline(5, 41, 29, C("asphalt", 0))
    cv.hline(7, 39, 30, C("asphalt", 0))

    # Far-side wheels peeking behind wagon chassis (3/4 depth cue)
    cv.ellipse_fill(12.0, 22.0, 4.5, 4.0, C("darkwood", 0))
    cv.ellipse_fill(29.0, 22.0, 4.5, 4.0, C("darkwood", 0))

    # 1) Twin Wooden Hitch Shafts & Front Prop Leg on Right (x=36..46, y=14..28)
    # Far shaft (y=14..16)
    cv.line(36, 15, 45, 14, C("darkwood", 2))
    cv.line(36, 16, 45, 15, C("wood", 4))
    # Near shaft (y=20..22)
    cv.line(36, 20, 46, 19, C("wood", 6))
    cv.line(36, 21, 46, 20, C("darkwood", 2))
    # Yoke crossbar & iron ring at front tip (x=44..46)
    cv.vline(45, 14, 20, C("wood", 5))
    cv.vline(46, 14, 20, C("darkwood", 1))
    cv.set(46, 17, C("yellow", 4))
    # Wooden parking prop strut under front chassis (x=38..39, y=22..28)
    cv.vline(38, 22, 28, C("wood", 4))
    cv.vline(39, 22, 28, C("darkwood", 1))

    # 2) Heavy Wood/Darkwood Wagon Bed & Rear/Side Rails (x=3..38, y=8..24)
    # 3/4 Cargo bed floor & rear rail (y=8..19)
    cv.rect(4, 8, 37, 23, C("darkwood", 1))
    cv.hline(4, 37, 8, C("wood", 5))
    cv.hline(5, 36, 9, C("wood", 4))
    cv.rect(5, 10, 36, 19, C("floorwood", 2))

    # 3) Loaded Cargo in 3/4 Top View (y=6..19 — rich 3/4 top surfaces!)
    # Cargo A (Left-Back, x=6..19, y=6..16): Large Iron-Bound Red & Gold Treasure Chest!
    # 3/4 chest lid top (y=6..10, 5px deep bright top!)
    cv.rect(6, 6, 19, 16, C("maple", 0))
    cv.rect(7, 7, 18, 10, C("red", 5))
    cv.hline(7, 18, 10, C("red", 4))
    # Chest front face (y=12..16, distinctly shaded vertical front!)
    cv.hline(7, 18, 11, C("yellow", 4))  # brass lid rim!
    cv.rect(7, 12, 18, 16, C("red", 2))
    cv.hline(7, 18, 12, C("red", 3))
    # Iron & gold-studded strapping bands across chest top & front
    for strap_x in (9, 16):
        cv.vline(strap_x, 7, 16, C("steel", 3))
        cv.set(strap_x, 7, C("yellow", 5))
        cv.set(strap_x, 11, C("yellow", 5))
    # Gleaming golden front lockplate & corners
    cv.rect(12, 11, 13, 14, C("yellow", 5))
    cv.set(12, 13, C("cha", 1))
    for cx_p, cy_p in [(7, 7), (18, 7), (7, 11), (18, 11)]:
        cv.set(cx_p, cy_p, C("yellow", 5))

    # Cargo B (Center, x=15..25, y=10..19): Second Nested Crimson-Gold Strongbox in Foreground
    cv.rect(15, 10, 25, 19, C("darkwood", 0))
    cv.rect(16, 11, 24, 13, C("red", 5))  # 3/4 bright top lid
    cv.hline(16, 24, 14, C("yellow", 4))  # crisp lid seam
    cv.rect(16, 15, 24, 18, C("red", 2))  # darker front face
    cv.vline(18, 11, 18, C("yellow", 4))
    cv.vline(22, 11, 18, C("yellow", 3))
    cv.rect(20, 14, 20, 16, C("yellow", 5))  # brass hasp

    # Cargo C (Right, x=24..36, y=6..18): Sealed Silk-Wrapped Crates with Rope Lashing!
    # Rear wooden crate peeking at x=23..31, y=5..10
    cv.rect(22, 5, 31, 10, C("wood", 1))
    cv.rect(23, 6, 30, 8, C("cedar", 6))
    cv.hline(23, 30, 9, C("cedar", 4))
    cv.line(24, 6, 29, 8, C("straw", 4))

    # Main silk-wrapped escort crate (x=25..36, y=8..18)
    cv.rect(25, 8, 36, 18, C("navy", 0))
    # 3/4 top surface of silk-wrapped crate (y=9..12, bright top!)
    cv.rect(26, 9, 35, 12, C("teal", 5))
    cv.hline(26, 35, 12, C("teal", 4))
    cv.hline(26, 35, 13, C("teal", 3))  # front top bevel
    # Front face of silk-wrapped crate (y=14..17)
    cv.rect(26, 14, 35, 17, C("teal", 2))
    # Criss-cross hemp rope lashing over top & front
    cv.vline(28, 9, 17, C("straw", 5))
    cv.vline(33, 9, 17, C("straw", 4))
    cv.hline(26, 35, 11, C("straw", 5))
    cv.hline(26, 35, 13, C("straw", 3))
    # Diamond cream paper seal on front with 1px vermilion dot (ZERO letters!)
    cv.set(30, 14, C("cream", 6))
    cv.hline(29, 31, 15, C("cream", 5))
    cv.set(30, 15, C("red", 3))
    cv.set(30, 16, C("cream", 4))

    # 4) Near-Side Heavy Slatted Timber Wagon Rail & Iron Corner Brackets (y=18..24)
    cv.hline(4, 37, 18, C("wood", 6))     # top handrail of side wall
    cv.hline(4, 37, 19, C("darkwood", 2))
    for x in range(5, 37):
        if x in (5, 12, 20, 28, 36):
            cv.vline(x, 18, 23, C("steel", 3) if x in (5, 36) else C("wood", 5))
        else:
            cv.set(x, 20, C("wood", 4))
            cv.set(x, 21, C("darkwood", 1))
            cv.set(x, 22, C("wood", 3))
    # Heavy chassis sill beam (y=23..24)
    cv.hline(3, 38, 23, C("wood", 4))
    cv.hline(3, 38, 24, C("darkwood", 0))
    # Iron corner rivets
    for rx in (5, 20, 36):
        cv.set(rx, 18, C("steel", 5))
        cv.set(rx, 23, C("steel", 4))

    # 5) Two Heavy Spoked Wooden Wheels with Iron Tires (cx=13, cy=24 and cx=30, cy=24)
    def draw_spoked_wheel(wcx: int, wcy: int) -> None:
        r_out = 5.4
        for y in range(wcy - 6, wcy + 7):
            for x in range(wcx - 6, wcx + 7):
                d = math.hypot(x - wcx, y - wcy)
                if d > r_out:
                    continue
                if d >= 4.4:
                    # Outer iron tire rim + dark outline
                    col = C("steel", 3) if (x + y < wcx + wcy) else C("kuro", 1)
                elif d >= 3.3:
                    # Heavy wooden felloe ring
                    col = C("wood", 5) if y < wcy else C("wood", 3)
                elif d <= 1.6:
                    # Wooden hub + gleaming brass axle cap
                    col = C("yellow", 5) if d < 0.9 else C("darkwood", 2)
                else:
                    # 8 radial wooden spokes vs dark under-chassis gap
                    dx, dy = x - wcx, y - wcy
                    on_spoke = (dx == 0) or (dy == 0) or (abs(dx) == abs(dy))
                    if on_spoke:
                        col = C("cedar", 5) if y <= wcy else C("wood", 4)
                    else:
                        col = C("asphalt", 0)
                cv.set(x, y, col)

    draw_spoked_wheel(13, 24)
    draw_spoked_wheel(30, 24)

    # 6) Triangular Red/Yellow Biaoju Escort Dart Pennant on Front Corner (x=35..46, y=1..18)
    # Slender iron-shod bamboo flagpole mounted at front-right corner (x=36, y=1..18)
    cv.vline(36, 1, 18, C("darkwood", 3))
    cv.vline(35, 2, 18, C("wood", 5))
    cv.set(36, 1, C("yellow", 5))  # brass dart tip finial!
    cv.set(35, 1, C("cream", 6))

    # Crisp triangular crimson & gold escort pennant fluttering right (x=37..46, y=2..9)
    for y in range(2, 10):
        dy = y - 2
        span = max(0, 9 - int(dy * 1.15))
        for dx in range(span + 1):
            x = 37 + dx
            if dy == 0 or dx >= span - 1 or (dy >= 6):
                # Serrated golden border
                col = C("yellow", 5) if (x + y) % 2 == 0 else C("yellow", 4)
            else:
                col = C("red", 4) if dx < 4 else C("red", 3)
            cv.set(x, y, col)
    # Tiny golden geometric dart diamond in center of pennant (ZERO letters!)
    cv.hline(38, 40, 4, C("yellow", 5))
    cv.set(39, 5, C("cream", 6))
    # Red tassel under finial
    cv.set(34, 3, C("red", 4))
    cv.set(34, 4, C("yellow", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mu-prop-courtyard-well.png (32x32)
#    Roofed Stone Courtyard Well (기와지붕 우물)
# ---------------------------------------------------------------------------
def build_courtyard_well() -> Image.Image:
    cv = Canvas(32, 32)

    # Ground contact shadow around octagonal courtyard collar
    cv.hline(3, 28, 29, C("asphalt", 0))
    cv.hline(5, 26, 30, C("asphalt", 0))

    # 1) Back-half of Two Timber Posts & Windlass Support (drawn before roof & front curb)
    for px in (5, 25):
        cv.vline(px, 9, 22, C("wood", 5) if px == 5 else C("wood", 4))
        cv.vline(px + 1, 9, 22, C("darkwood", 2))

    # 2) Octagonal Stone Well Curb Showing Dark Navy/Teal Water in 3/4 View (y=17..29, x=3..28)
    # First fill extruded 3D octagonal stone body from y=20..28 so side corners never notch!
    for y in range(20, 29):
        r = max(0, y - 24)
        # Left chamfered wall (x=3..9), Center wall (x=10..21), Right chamfered wall (x=22..28)
        for x in range(3, 29):
            if y >= 27 and x in (3, 28):
                continue
            if x == 3 or (y >= 27 and x == 4):
                col = C("stone", 1)
            elif x == 28 or (y >= 27 and x == 27) or y == 28:
                col = C("pavement", 0)
            elif x < 10:
                col = C("stone", 4) if y != 26 else C("stone", 2)
            elif x <= 21:
                col = C("stone", 2) if (y == 26 or x in (10, 15, 21)) else C("stone", 3)
            else:
                col = C("pavement", 1) if y == 26 else C("pavement", 2)
            cv.set(x, y, col)

    # Now paint crisp 3/4 octagonal top stone rim + inner water shaft (y=17..24)
    oct_insets = {17: 6, 18: 4, 19: 2, 20: 0, 21: 0, 22: 2, 23: 4, 24: 6}
    for y in range(17, 25):
        inset = oct_insets[y]
        x0, x1 = 3 + inset, 28 - inset
        for x in range(x0, x1 + 1):
            in_dx = min(x - x0, x1 - x)
            in_open = (19 <= y <= 22) and (in_dx >= 3)
            if not in_open:
                if y == 17 or x == x0:
                    col = C("stone", 2)
                elif x == x1:
                    col = C("stone", 1)
                elif y >= 23 or (y == 22 and in_dx < 3):
                    col = C("stone", 6) if x <= 21 else C("stone", 4)
                elif x in (10, 21):
                    col = C("stone", 3)
                else:
                    col = C("stone", 5) if x < 19 else C("stone", 4)
            else:
                if y == 19:
                    col = C("pavement", 1)
                elif y == 20:
                    col = C("navy", 1) if x not in (12, 13, 19) else C("teal", 2)
                elif y == 21:
                    col = C("teal", 3) if 10 <= x <= 20 else C("navy", 2)
                else:
                    col = C("teal", 4) if 11 <= x <= 18 else C("navy", 2)
            cv.set(x, y, col)

    # Crisp shimmering water ripple highlights inside well
    cv.hline(11, 14, 21, C("teal", 5))
    cv.set(12, 21, C("coolwhite", 5))
    cv.hline(16, 19, 22, C("teal", 4))

    # Touch of courtyard moss at damp stone base corners
    cv.set(5, 27, C("moss", 3))
    cv.set(6, 28, C("moss", 2))
    cv.set(24, 28, C("moss", 2))

    # Re-anchor timber post bases cleanly onto left/right curb shoulders
    cv.rect(5, 18, 6, 21, C("wood", 4))
    cv.vline(6, 18, 21, C("darkwood", 2))
    cv.hline(4, 7, 21, C("steel", 2))
    cv.rect(25, 18, 26, 21, C("wood", 3))
    cv.vline(26, 18, 21, C("darkwood", 1))
    cv.hline(24, 27, 21, C("steel", 2))

    # 3) Wood Windlass Beam, Crank Handle, Coiled Rope & Wooden Bucket (y=11..20)
    # Horizontal wooden windlass axle spanning between posts (x=6..25, y=12..13)
    cv.hline(6, 25, 12, C("wood", 6))
    cv.hline(6, 25, 13, C("darkwood", 2))
    # Iron L-crank handle on right post (x=27..29, y=12..15)
    cv.hline(27, 28, 12, C("steel", 4))
    cv.vline(28, 12, 15, C("steel", 3))
    cv.hline(28, 29, 15, C("wood", 5))

    # Thick coiled hemp rope drum wound around windlass center-left (x=11..16, y=11..14)
    for rx in range(11, 17):
        hi = C("straw", 5) if rx % 2 == 1 else C("straw", 4)
        lo = C("straw", 3) if rx % 2 == 1 else C("straw", 2)
        cv.set(rx, 11, hi)
        cv.set(rx, 12, C("straw", 5))
        cv.set(rx, 13, lo)
        cv.set(rx, 14, C("straw", 1))

    # Taut vertical rope descending from coil into well water (x=13, y=15..21)
    cv.vline(13, 15, 20, C("straw", 4))
    cv.set(13, 21, C("straw", 3))

    # Cute Iron-Hooped Wooden Bucket resting on right-front stone curb lip (x=18..23, y=15..20)
    # Wire bail handle
    cv.hline(19, 22, 14, C("steel", 4))
    cv.set(18, 15, C("steel", 3))
    cv.set(23, 15, C("steel", 2))
    # Bucket staves + gleaming water inside bucket top!
    cv.rect(18, 15, 23, 20, C("cedar", 4))
    cv.hline(19, 22, 15, C("teal", 5))  # fresh water brimming inside bucket!
    cv.vline(18, 15, 20, C("wood", 2))
    cv.vline(19, 16, 20, C("cedar", 6))
    cv.vline(23, 15, 20, C("darkwood", 1))
    cv.hline(18, 23, 17, C("steel", 3))  # upper iron hoop
    cv.hline(18, 23, 20, C("steel", 2))  # bottom iron hoop

    # 4) Cute Two-Post Kawara Mini-Roof at Top (x=1..30, y=1..10)
    # Upturned kawara ridge beam & ornamental end finials (y=1..2)
    cv.hline(4, 27, 2, C("kawara", 6))
    cv.hline(5, 26, 1, C("kawara", 7))
    # Upturned ridge horn finials (망와)
    cv.set(3, 1, C("kawara", 7))
    cv.set(4, 1, C("kawara", 6))
    cv.set(27, 1, C("kawara", 6))
    cv.set(28, 1, C("kawara", 5))

    # 3/4 Sloping Kawara Tile Roof Courses (y=3..9)
    for y in range(3, 10):
        dy = y - 3
        x0 = max(1, 4 - (dy + 1) // 2)
        x1 = min(30, 27 + (dy + 1) // 2)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                # Upturned eave edge
                col = C("kawara", 5) if y <= 7 else C("kawara", 1)
            elif (x - 2) % 3 == 0:
                # Raised round kawara tile rib
                col = C("kawara", 6) if (y < 6 and x < 22) else (C("kawara", 5) if x < 23 else C("kawara", 4))
            else:
                # Concave pan tile channel
                col = C("kawara", 3) if y < 7 else C("kawara", 2)
                if x > 22:
                    col = C("kawara", 2) if y < 7 else C("kawara", 1)
            cv.set(x, y, col)

    # Upturned flying eave tips & round eave-end tiles (수막새, y=8..10)
    cv.set(1, 8, C("kawara", 6))
    cv.set(30, 8, C("kawara", 5))
    for x in range(2, 30):
        cv.set(x, 9, C("kawara", 6) if (x - 2) % 3 == 0 else C("kawara", 1))
    # Darkwood eave fascia beam under roof (y=10)
    cv.hline(3, 28, 10, C("darkwood", 1))
    cv.hline(5, 26, 10, C("wood", 3))

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mu-prop-leitai-stage.png", (64, 64), build_leitai_stage),
        ("mu-prop-baozi-stall.png", (48, 48), build_baozi_stall),
        ("mu-prop-sect-banners.png", (48, 48), build_sect_banners),
        ("mu-prop-bronze-ding.png", (32, 48), build_bronze_ding),
        ("mu-prop-escort-cart.png", (48, 32), build_escort_cart),
        ("mu-prop-courtyard-well.png", (32, 32), build_courtyard_well),
    ]

    all_ok = True
    for filename, expected_size, builder in specs:
        im = builder()
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = _stage_dir / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:30s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"| sha256={rep.pixel_sha256[:16]} | {status}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        sys.exit(1)
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()


if __name__ == "__main__":
    main()
