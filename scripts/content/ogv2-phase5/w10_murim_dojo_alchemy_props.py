#!/usr/bin/env python3
"""OGv2 Phase 5 W10 — Wuxia Martial Training Ground, Alchemy Pill Furnace & Sword Shrine props.

Generates 6 strict 3/4 top-down pixel-art sprites into tiledata/murim-ogv2-p5/pieces/
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-p5" / "pieces"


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
# 1. mu-ogv2-wooden-dummy-trio.png (48x32)
# ---------------------------------------------------------------------------
def build_wooden_dummy_trio() -> Image.Image:
    cv = Canvas(48, 32)
    sh = C("asphalt", 0)
    sh2 = C("pavement", 0)

    # Ground contact shadow beneath timber frame & stone locks
    cv.hline(3, 42, 28, sh)
    cv.hline(4, 45, 29, sh)
    cv.hline(13, 19, 30, sh)
    cv.hline(39, 46, 30, sh)
    cv.hline(3, 41, 24, sh2)

    # Rear & front continuous heavy timber frame rails (x=2..41)
    # Stone anchor blocks along frame
    for bx in (2, 14, 27, 38):
        cv.rect(bx, 21, bx + 3, 23, C("stone", 3))
        cv.hline(bx, bx + 3, 21, C("stone", 5))
        cv.set(bx, 21, C("stone", 1))
        cv.set(bx + 3, 21, C("stone", 1))
        cv.hline(bx, bx + 3, 24, C("pavement", 1))

        cv.rect(bx, 26, bx + 3, 28, C("stone", 3))
        cv.hline(bx, bx + 3, 26, C("stone", 5))
        cv.hline(bx, bx + 3, 28, C("pavement", 0))

    # Rear horizontal timber beam (y=21..23)
    cv.hline(3, 40, 21, C("wood", 5))
    cv.hline(3, 40, 22, C("wood", 3))
    cv.hline(3, 40, 23, C("darkwood", 1))
    # Crossbars under the 3 dummies (cx = 8, 21, 34)
    for cx in (8, 21, 34):
        for y in range(21, 28):
            cv.set(cx - 2, y, C("darkwood", 1))
            cv.set(cx - 1, y, C("wood", 5))
            cv.set(cx, y, C("wood", 4))
            cv.set(cx + 1, y, C("wood", 2))
            cv.set(cx + 2, y, C("darkwood", 0))

    # Front horizontal stabilizing rail (y=26..28)
    cv.hline(3, 40, 26, C("cedar", 4))
    cv.hline(3, 40, 27, C("wood", 2))
    cv.hline(3, 40, 28, C("darkwood", 0))
    for bx in (3, 15, 28, 39):
        cv.set(bx + 1, 26, C("yellow", 3))  # iron/brass bolt peg

    def draw_dummy(cx: int, top_y: int, variant: int) -> None:
        # Trunk x = cx-3 .. cx+2 (6px wide), y = top_y+2 .. 25
        ramp_main = "cedar" if variant == 0 else ("aka" if variant == 1 else "wood")
        for y in range(top_y + 2, 26):
            if variant == 0:
                cols = [
                    C("darkwood", 1),
                    C("cedar", 3),
                    C("cedar", 5),
                    C("cedar", 4),
                    C("wood", 3),
                    C("darkwood", 0),
                ]
            elif variant == 1:
                cols = [
                    C("darkwood", 0),
                    C("aka", 2),
                    C("aka", 5),
                    C("aka", 4),
                    C("brick", 2),
                    C("darkwood", 0),
                ]
            else:
                cols = [
                    C("darkwood", 1),
                    C("wood", 3),
                    C("wood", 6),
                    C("wood", 5),
                    C("wood", 2),
                    C("darkwood", 0),
                ]
            for dx, c in enumerate(cols):
                cv.set(cx - 3 + dx, y, c)
            # Subtle wood vertical grain
            if (y + cx) % 4 == 0:
                cv.set(cx, y, C(ramp_main, 3))

        # Bands / striking pads
        if variant == 1:
            # Woven straw striking pad on chest & hip with crimson cord
            for y in (top_y + 6, top_y + 7, top_y + 8, top_y + 13, top_y + 14):
                cv.set(cx - 3, y, C("straw", 1))
                cv.set(cx - 2, y, C("straw", 3))
                cv.set(cx - 1, y, C("straw", 5) if y % 2 == 0 else C("straw", 4))
                cv.set(cx, y, C("straw", 4) if y % 2 == 0 else C("straw", 3))
                cv.set(cx + 1, y, C("straw", 2))
                cv.set(cx + 2, y, C("straw", 0))
            cv.hline(cx - 2, cx + 1, top_y + 6, C("red", 3))
            cv.hline(cx - 2, cx + 1, top_y + 13, C("red", 3))
        elif variant == 2:
            # Forged dark steel collar bands
            for y in (top_y + 5, top_y + 12, top_y + 18):
                cv.set(cx - 3, y, C("kuro", 1))
                cv.set(cx - 2, y, C("steel", 3))
                cv.set(cx - 1, y, C("steel", 5))
                cv.set(cx, y, C("steel", 4))
                cv.set(cx + 1, y, C("steel", 2))
                cv.set(cx + 2, y, C("kuro", 0))
        else:
            # Darkwood mortise bands
            for y in (top_y + 6, top_y + 12):
                cv.hline(cx - 2, cx + 1, y, C("darkwood", 2))

        # 3/4 Circular End-Grain Top Cap (y = top_y .. top_y+3)
        cv.hline(cx - 2, cx + 1, top_y, C("darkwood", 1))
        cv.hline(cx - 2, cx + 1, top_y + 1, C("cedar", 6))
        cv.set(cx - 3, top_y + 1, C("darkwood", 1))
        cv.set(cx + 2, top_y + 1, C("darkwood", 1))
        cv.set(cx - 3, top_y + 2, C("wood", 2))
        cv.set(cx - 2, top_y + 2, C("cedar", 6))
        cv.set(cx - 1, top_y + 2, C("cedar", 4))  # pith ring
        cv.set(cx, top_y + 2, C("cedar", 5))
        cv.set(cx + 1, top_y + 2, C("cedar", 4))
        cv.set(cx + 2, top_y + 2, C("darkwood", 1))
        cv.hline(cx - 2, cx + 1, top_y + 3, C("cedar", 5))

        # Upper Left & Right Pegged Striking Arms
        ly = top_y + 6 if variant != 2 else top_y + 7
        ry = top_y + 7 if variant != 2 else top_y + 6
        # Left arm jutting forward-left (cx-6 .. cx-2)
        cv.hline(cx - 6, cx - 3, ly, C("cedar", 5))
        cv.hline(cx - 6, cx - 3, ly + 1, C("wood", 3))
        cv.set(cx - 6, ly, C("cedar", 6))
        cv.set(cx - 6, ly + 1, C("darkwood", 1))
        cv.hline(cx - 5, cx - 3, ly + 2, C("darkwood", 0))
        # Right arm jutting forward-right (cx+1 .. cx+5)
        cv.hline(cx + 2, cx + 5, ry, C("cedar", 5))
        cv.hline(cx + 2, cx + 5, ry + 1, C("wood", 2))
        cv.set(cx + 5, ry, C("cedar", 4))
        cv.set(cx + 5, ry + 1, C("darkwood", 0))
        cv.hline(cx + 2, cx + 4, ry + 2, C("darkwood", 0))

        # Middle central pegged arm jutting toward viewer (cx-1..cx+1, top_y+11..top_y+14)
        my = top_y + 11
        cv.hline(cx - 1, cx, my, C("cedar", 5))
        cv.hline(cx - 2, cx, my + 1, C("cedar", 6))
        cv.set(cx + 1, my + 1, C("wood", 2))
        cv.hline(cx - 2, cx, my + 2, C("wood", 3))
        cv.hline(cx - 2, cx, my + 3, C("darkwood", 0))

        # Lower bent sweeping leg (목인장 외다리) jutting forward & down
        ky = top_y + 16
        cv.hline(cx - 1, cx + 1, ky, C("cedar", 4))
        cv.hline(cx - 2, cx, ky + 1, C("cedar", 5))
        cv.hline(cx - 2, cx, ky + 2, C("wood", 4))
        cv.hline(cx - 2, cx - 1, ky + 3, C("wood", 3))
        cv.hline(cx - 2, cx - 1, ky + 4, C("darkwood", 1))
        cv.set(cx + 1, ky + 1, C("darkwood", 0))
        cv.set(cx + 1, ky + 2, C("darkwood", 0))
        cv.set(cx, ky + 3, C("darkwood", 0))

    draw_dummy(8, 3, 0)
    draw_dummy(21, 2, 1)
    draw_dummy(34, 3, 2)

    # 2 Carved Grey Stone Strength-Training Locks (石鎖, 석쇄)
    def draw_stone_lock(x0: int, y0: int, w: int) -> None:
        # Handle arch at y0..y0+2
        cv.hline(x0 + 1, x0 + w - 2, y0, C("stone", 5))
        cv.set(x0, y0 + 1, C("stone", 4))
        cv.set(x0 + 1, y0 + 1, C("stone", 2))
        cv.set(x0 + w - 2, y0 + 1, C("stone", 3))
        cv.set(x0 + w - 1, y0 + 1, C("stone", 1))
        # Open grip hole in center at y0+1!
        for gx in range(x0 + 2, x0 + w - 2):
            cv.set(gx, y0 + 1, C("pavement", 0))
        # 3/4 Top Bevel of stone block (y0+2..y0+3)
        cv.hline(x0, x0 + w - 1, y0 + 2, C("stone", 6))
        cv.set(x0, y0 + 2, C("stone", 3))
        cv.set(x0 + w - 1, y0 + 2, C("stone", 2))
        cv.hline(x0, x0 + w - 1, y0 + 3, C("stone", 5))
        cv.set(x0 + w - 1, y0 + 3, C("stone", 2))
        # Chiseled vertical stone body (y0+4..y0+7)
        for y in range(y0 + 4, y0 + 7):
            cv.set(x0, y, C("stone", 1))
            for x in range(x0 + 1, x0 + w - 1):
                cv.set(x, y, C("stone", 3) if x < x0 + w // 2 + 1 else C("stone", 2))
            cv.set(x0 + w - 1, y, C("stone", 0))
        # Chiseled Weight Groove on front face
        cv.hline(x0 + 2, x0 + w - 3, y0 + 5, C("pavement", 1))
        cv.hline(x0, x0 + w - 1, y0 + 7, C("pavement", 0))

    draw_stone_lock(13, 22, 6)
    draw_stone_lock(39, 21, 7)
    return cv.im


# ---------------------------------------------------------------------------
# 2. mu-ogv2-plum-blossom-poles.png (48x32)
# ---------------------------------------------------------------------------
def build_plum_blossom_poles() -> Image.Image:
    cv = Canvas(48, 32)
    # 9 staggered poles: (cx, base_y, height_px) sorted strictly back-to-front by base_y!
    # Heights span 8px .. 22px smoothly.
    poles = [
        (15, 17, 13),  # top_y = 4
        (28, 17, 15),  # top_y = 2
        (39, 19, 12),  # top_y = 7
        (6, 21, 10),   # top_y = 11
        (22, 24, 22),  # top_y = 2 (central master pole, 22px!)
        (33, 25, 17),  # top_y = 8
        (13, 27, 11),  # top_y = 16
        (42, 28, 9),   # top_y = 19
        (25, 29, 8),   # top_y = 21 (front starter pole, 8px!)
    ]

    # Subtle ground shadows under collars first
    for cx, by, _ in poles:
        cv.ellipse_fill(cx + 0.5, by + 0.8, 4.8, 2.0, C("asphalt", 0))

    for idx, (cx, by, h) in enumerate(poles):
        top_y = by - h

        # 1) Carved grey octagonal stone collar at base (cx-4 .. cx+3, by-2 .. by+1)
        cv.hline(cx - 3, cx + 2, by - 2, C("stone", 5))
        cv.hline(cx - 4, cx + 3, by - 1, C("stone", 4))
        cv.set(cx - 4, by - 1, C("stone", 2))
        cv.set(cx - 3, by - 1, C("stone", 6))
        cv.set(cx + 3, by - 1, C("stone", 1))

        cv.hline(cx - 4, cx + 3, by, C("stone", 3))
        cv.set(cx - 4, by, C("stone", 1))
        cv.set(cx - 2, by, C("stone", 4))
        cv.set(cx + 2, by, C("stone", 2))
        cv.set(cx + 3, by, C("pavement", 0))
        cv.hline(cx - 3, cx + 2, by + 1, C("pavement", 0))

        # 2) Round timber post shaft (cx-3 .. cx+2, y = top_y+1 .. by-1)
        use_cedar = idx % 2 == 0
        for y in range(top_y + 1, by):
            if use_cedar:
                row = [
                    C("darkwood", 1),
                    C("cedar", 3),
                    C("cedar", 5),
                    C("wood", 4),
                    C("wood", 2),
                    C("darkwood", 0),
                ]
            else:
                row = [
                    C("darkwood", 1),
                    C("wood", 3),
                    C("wood", 5),
                    C("cedar", 3),
                    C("wood", 2),
                    C("darkwood", 0),
                ]
            for dx, col in enumerate(row):
                cv.set(cx - 3 + dx, y, col)
            # Bark / age vertical grain texture
            if (y * 3 + idx) % 5 == 0:
                cv.set(cx - 1, y, C("wood", 3))
            if (y * 2 + idx) % 6 == 0:
                cv.set(cx, y, C("darkwood", 2))
        # Base ambient shadow where timber meets stone socket
        cv.hline(cx - 2, cx + 1, by - 1, C("darkwood", 1))

        # Forged iron hoop band near upper shaft on taller poles (h >= 12)
        if h >= 12:
            iy = top_y + 4
            cv.set(cx - 3, iy, C("kuro", 1))
            cv.set(cx - 2, iy, C("steel", 3))
            cv.set(cx - 1, iy, C("steel", 5))
            cv.set(cx, iy, C("steel", 4))
            cv.set(cx + 1, iy, C("steel", 2))
            cv.set(cx + 2, iy, C("kuro", 0))

        # 3) Worn sunlit 3/4 circular top face (6x4 ellipse at top_y-1 .. top_y+2)
        cv.hline(cx - 2, cx + 1, top_y - 1, C("wood", 2))
        cv.hline(cx - 2, cx + 1, top_y, C("cedar", 6))
        cv.set(cx - 3, top_y, C("wood", 2))
        cv.set(cx + 2, top_y, C("wood", 2))

        cv.set(cx - 3, top_y + 1, C("wood", 3))
        cv.set(cx - 2, top_y + 1, C("cream", 6))  # sunlit foot-worn scuff
        cv.set(cx - 1, top_y + 1, C("cedar", 4))  # growth ring / pith
        cv.set(cx, top_y + 1, C("cream", 5))
        cv.set(cx + 1, top_y + 1, C("cedar", 5))
        cv.set(cx + 2, top_y + 1, C("darkwood", 1))

        cv.hline(cx - 2, cx + 1, top_y + 2, C("cedar", 5))
        cv.set(cx - 2, top_y + 2, C("cedar", 6))
        cv.set(cx + 1, top_y + 2, C("wood", 4))

    # Fallen pink plum-blossom petals on collars/ground for unmistakable 매화장 touch
    for px, py, pc in [
        (11, 17, C("pink", 4)),
        (12, 17, C("pink", 5)),
        (36, 25, C("pink", 4)),
        (21, 29, C("pink", 5)),
        (29, 29, C("pink", 3)),
    ]:
        cv.set(px, py, pc)

    return cv.im


# ---------------------------------------------------------------------------
# 3. mu-ogv2-alchemy-pill-furnace.png (48x48)
# ---------------------------------------------------------------------------
def build_alchemy_pill_furnace() -> Image.Image:
    cv = Canvas(48, 48)

    # 1) Octagonal Carved Stone Plinth (x=4..43, y=30..46)
    # Contact shadow
    for y in range(36, 47):
        cut = max(0, y - 41) * 2 + (4 if y < 38 else 0)
        cv.hline(6 + cut, 44 - cut, y, C("asphalt", 0))

    # Octagonal 3/4 top deck (y=30..39)
    for y in range(30, 40):
        dy = abs(y - 34.5)
        inset = int(max(0, dy - 1.5) * 2.2)
        x0, x1 = 5 + inset, 42 - inset
        for x in range(x0, x1 + 1):
            dist_c = math.hypot(x - 23.5, (y - 34.5) * 1.5)
            if dist_c < 5.5:
                col = C("orange", 3) if (x + y) % 2 == 0 else C("teal", 3)
            elif dist_c < 9.5:
                col = C("straw", 2) if (x + y) % 3 == 0 else C("stone", 4)
            else:
                col = C("stone", 5) if x + y < 58 else C("stone", 4)
            cv.set(x, y, col)
        cv.set(x0, y, C("stone", 2))
        cv.set(x1, y, C("stone", 1))
    cv.hline(12, 35, 30, C("stone", 2))
    # Radial stone slab seams on octagonal deck
    cv.line(12, 31, 17, 34, C("stone", 3))
    cv.line(35, 31, 30, 34, C("stone", 3))
    cv.hline(6, 13, 35, C("stone", 3))
    cv.hline(34, 41, 35, C("stone", 3))

    # Beveled front & diagonal 45-deg stone risers (y=39..45)
    # Left diagonal riser (x=5..13), center riser (x=14..33), right diagonal riser (x=34..42)
    for r in range(6):
        y = 39 + r
        # Left chamfer
        lx0 = 5 + r
        cv.hline(lx0, 13, y, C("stone", 4) if r < 2 else C("stone", 3))
        cv.set(lx0, y, C("stone", 1))
        # Center front riser
        cv.hline(14, 33, y, C("stone", 4) if r == 0 else C("stone", 2))
        if 1 <= r <= 3:
            cv.hline(16, 31, y, C("pavement", 2))
            cv.set(16, y, C("pavement", 1))
            cv.set(23, y, C("stone", 3))
            cv.set(24, y, C("stone", 3))
        if r == 5:
            cv.hline(13, 34, y, C("pavement", 0))
        # Right shadowed chamfer
        rx1 = 42 - r
        cv.hline(34, rx1, y, C("pavement", 2) if r == 0 else C("pavement", 1))
        cv.set(rx1, y, C("pavement", 0))

    # 2) Sunken Brazier Ring & Glowing Emerald/Amber Spiritual Fire (y=28..37)
    cv.ellipse_fill(23.5, 35.0, 7.5, 2.8, C("pavement", 1))
    cv.ellipse_fill(23.5, 35.0, 6.2, 2.0, C("brick", 1))
    # Spiritual flames: emerald outer wisps + golden-amber inner core
    emerald_pts = [
        (18, 34, 4), (19, 33, 5), (18, 32, 3), (20, 31, 5),
        (28, 34, 4), (29, 33, 4), (28, 31, 5), (27, 30, 5),
        (21, 35, 4), (26, 35, 4), (22, 30, 5), (25, 30, 5),
    ]
    for fx, fy, fi in emerald_pts:
        cv.set(fx, fy, C("teal", fi))
    for fx, fy in [(19, 34), (27, 33), (21, 32), (26, 32)]:
        cv.set(fx, fy, C("green", 5))
    # Amber / white-gold core fire under belly
    cv.hline(21, 26, 35, C("orange", 3))
    cv.hline(20, 27, 34, C("orange", 4))
    cv.hline(21, 26, 33, C("yellow", 4))
    cv.hline(22, 25, 32, C("yellow", 5))
    cv.hline(22, 25, 31, C("cream", 6))
    cv.set(23, 33, C("cream", 6))
    cv.set(24, 34, C("yellow", 5))

    # 3) Left & Right Splayed Cast-Bronze Beast Legs (drawn before/integrated with belly)
    # Left leg (x=10..15, y=25..37)
    for dy, (x0, x1) in enumerate([(11, 15), (10, 15), (10, 14), (10, 14), (10, 13), (10, 13), (11, 14), (11, 14), (10, 14), (10, 15)]):
        y = 27 + dy
        for x in range(x0, x1 + 1):
            if x == x0:
                col = C("cha", 1)
            elif x == x0 + 1:
                col = C("yellow", 4) if dy < 4 else C("cha", 5)
            elif x == x1:
                col = C("orange", 4) if 4 <= dy <= 7 else C("cha", 1)  # inner fire rim!
            else:
                col = C("midori", 3) if dy % 3 == 1 else C("cha", 3)
            cv.set(x, y, col)
    cv.hline(10, 14, 37, C("cha", 0))

    # Right leg (x=32..37, y=27..37)
    for dy, (x0, x1) in enumerate([(32, 36), (32, 37), (33, 37), (33, 37), (34, 37), (34, 37), (33, 36), (33, 36), (33, 37), (32, 37)]):
        y = 27 + dy
        for x in range(x0, x1 + 1):
            if x == x1:
                col = C("cha", 0)
            elif x == x0:
                col = C("teal", 4) if 4 <= dy <= 7 else C("cha", 2)  # jade fire rim!
            elif x == x0 + 1:
                col = C("cha", 4) if dy < 3 else C("midori", 3)
            else:
                col = C("cha", 2)
            cv.set(x, y, col)
    cv.hline(33, 37, 37, C("cha", 0))

    # 4) Twin Ornate Dragon-Ear Handles (left x=4..11, right x=36..43, y=11..24)
    left_ear = [
        (7, 11, 11), (5, 11, 12), (4, 10, 13), (4, 7, 14), (4, 6, 15),
        (4, 6, 16), (4, 7, 17), (5, 8, 18), (6, 10, 19), (7, 11, 20), (9, 11, 21),
    ]
    for x0, x1, y in left_ear:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, C("cha", 1))
            elif y <= 13:
                cv.set(x, y, C("yellow", 5) if x == x0 + 1 else C("yellow", 3))
            else:
                cv.set(x, y, C("yellow", 4) if x == x0 + 1 else C("midori", 3))
    cv.set(6, 11, C("yellow", 5))  # dragon horn crest
    cv.set(8, 12, C("red", 4))     # dragon eye glint

    for x0, x1, y in left_ear:
        rx0, rx1 = 47 - x1, 47 - x0
        for x in range(rx0, rx1 + 1):
            if x == rx0 or x == rx1:
                cv.set(x, y, C("cha", 0))
            elif y <= 13:
                cv.set(x, y, C("yellow", 4) if x == rx0 + 1 else C("cha", 4))
            else:
                cv.set(x, y, C("midori", 3) if x == rx0 + 1 else C("cha", 2))
    cv.set(41, 11, C("yellow", 4))
    cv.set(39, 12, C("red", 3))

    # 5) Domed Patinated Bronze-and-Gold Cauldron Belly (x=10..37, y=14..30)
    for y in range(14, 31):
        ny = (y - 22.0) / 8.5
        half_w = int(round(13.8 * math.sqrt(max(0.0, 1.0 - 0.72 * ny * ny))))
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, C("cha", 0) if x > 24 else C("cha", 1))
                continue
            # 3D sphere normal lighting from top-left (-0.45, -0.5)
            nx = (x - 23.5) / 13.5
            light = -0.52 * nx - 0.45 * ny + 0.52
            # Patina patches (verdigris bronze)
            patina = ((x * 5 + y * 7) % 13 < 3) and (17 <= y <= 27) and (x > 25 or y > 24)
            if y >= 28 and 18 <= x <= 29:
                # Warm spiritual fire underglow on lower belly
                col = C("orange", 4) if 21 <= x <= 26 else C("yellow", 2)
            elif light > 0.78:
                col = C("cream", 5) if light > 0.88 else C("yellow", 5)
            elif light > 0.60:
                col = C("yellow", 4) if not patina else C("midori", 5)
            elif light > 0.42:
                col = C("cha", 5) if not patina else C("midori", 4)
            elif light > 0.25:
                col = C("cha", 3) if not patina else C("teal", 2)
            else:
                col = C("cha", 2) if not patina else C("midori", 1)
            cv.set(x, y, col)

    # Golden Bagua / Thunder-scroll Fretwork Band around equator (y=20..22)
    for x in range(12, 36):
        cv.set(x, 20, C("yellow", 4) if x < 28 else C("yellow", 2))
        cv.set(x, 22, C("yellow", 3) if x < 26 else C("cha", 2))
        if x % 3 == 0:
            cv.set(x, 21, C("yellow", 5) if x < 26 else C("yellow", 3))
        else:
            cv.set(x, 21, C("cha", 1))

    # Central Elixir-Fire Viewing Medallion on front belly (x=21..26, y=20..25)
    cv.rect(21, 20, 26, 25, C("cha", 1))
    cv.hline(22, 25, 20, C("yellow", 5))
    cv.hline(22, 25, 25, C("yellow", 3))
    cv.vline(21, 21, 24, C("yellow", 4))
    cv.vline(26, 21, 24, C("yellow", 2))
    # Inner jade & gold alchemy pill radiance
    cv.rect(22, 21, 25, 24, C("teal", 4))
    cv.set(23, 22, C("cream", 6))
    cv.set(24, 22, C("yellow", 5))
    cv.set(23, 23, C("yellow", 5))
    cv.set(24, 23, C("green", 5))

    # Third Front-Center Tripod Beast Leg (삼족 전면 다리, x=22..25, y=28..39)
    for y in range(28, 40):
        cv.set(22, y, C("orange", 4) if 31 <= y <= 35 else C("cha", 1))
        cv.set(23, y, C("yellow", 4) if y < 32 else C("cha", 5))
        cv.set(24, y, C("cha", 3))
        cv.set(25, y, C("teal", 4) if 31 <= y <= 35 else C("cha", 0))
    # Lion boss on center leg shoulder
    cv.hline(22, 25, 28, C("yellow", 5))
    cv.hline(21, 26, 39, C("cha", 0))
    cv.hline(22, 25, 38, C("yellow", 3))

    # 6) 3/4 Cauldron Mouth Rim & Tiered Pagoda Lid Vent (y=1..16)
    # Wide 3/4 elliptical bronze collar rim (x=12..35, y=13..16)
    cv.ellipse_fill(23.5, 14.5, 11.8, 2.6, C("cha", 1))
    cv.ellipse_fill(23.5, 14.3, 10.8, 2.0, C("yellow", 4))
    for x in range(26, 35):
        if cv.get_a(x, 14):
            cv.set(x, 14, C("yellow", 3))

    # Domed Lotus Lid (x=14..33, y=9..14)
    for y in range(9, 15):
        hw = int(round(9.5 * math.sqrt(max(0.05, 1.0 - ((y - 14.0) / 5.8) ** 2))))
        for x in range(24 - hw, 24 + hw):
            if x == 24 - hw or x == 24 + hw - 1:
                col = C("cha", 1)
            elif (x - 24) % 3 == 0:
                col = C("yellow", 4) if x < 25 else C("yellow", 3)  # lotus rib
            elif x < 22:
                col = C("midori", 4) if y >= 11 else C("yellow", 5)
            elif x < 26:
                col = C("cha", 4)
            else:
                col = C("midori", 2) if y >= 11 else C("cha", 2)
            cv.set(x, y, col)

    # Second Pagoda Vent Tier (x=18..29, y=5..9)
    cv.hline(17, 30, 8, C("yellow", 5))  # overhanging pagoda eave
    cv.hline(16, 31, 9, C("cha", 1))
    cv.set(16, 8, C("yellow", 5))        # upturned eave corner
    cv.set(31, 8, C("yellow", 4))
    for y in range(6, 8):
        cv.hline(19, 28, y, C("cha", 2))
        cv.set(19, y, C("cha", 1))
        cv.set(28, y, C("cha", 0))
    # Glowing incense/elixir vent slots in pagoda lantern
    for vx in (21, 24, 26):
        cv.set(vx, 7, C("teal", 5) if vx != 24 else C("yellow", 5))
    cv.hline(18, 29, 5, C("yellow", 4))

    # Golden Gourd Finial (보주/호리병 꼭지, x=22..25, y=1..4)
    cv.hline(23, 24, 1, C("cream", 6))
    cv.hline(22, 25, 2, C("yellow", 5))
    cv.set(25, 2, C("yellow", 3))
    cv.hline(23, 24, 3, C("yellow", 4))
    cv.hline(22, 25, 4, C("yellow", 5))
    cv.set(25, 4, C("cha", 3))

    # Delicate Jade-White Spiritual Vapor Wisps (단연, x=27..35, y=1..5)
    for sx, sy, sc in [
        (27, 5, C("teal", 5)),
        (28, 4, C("midori", 6)),
        (29, 4, C("white", 5)),
        (30, 3, C("teal", 5)),
        (31, 2, C("midori", 7)),
        (32, 2, C("white", 6)),
        (34, 1, C("midori", 6)),
    ]:
        cv.set(sx, sy, sc)

    return cv.im


# ---------------------------------------------------------------------------
# 4. mu-ogv2-eighteen-weapons-rack.png (64x32)
# ---------------------------------------------------------------------------
def build_eighteen_weapons_rack() -> Image.Image:
    cv = Canvas(64, 32)
    sh = C("asphalt", 0)

    # Ground contact shadow
    cv.hline(3, 60, 28, sh)
    cv.hline(4, 61, 29, sh)
    for fx in (4, 30, 55):
        cv.hline(fx, fx + 5, 30, sh)

    # Rear & Front carved rosewood trestle feet (left x=4..8, mid x=30..33, right x=55..59)
    for fx, fw in [(4, 5), (30, 4), (55, 5)]:
        cv.rect(fx, 23, fx + fw - 1, 29, C("darkwood", 2))
        cv.hline(fx, fx + fw - 1, 23, C("aka", 3))
        cv.vline(fx, 23, 29, C("darkwood", 1))
        cv.vline(fx + fw - 1, 23, 29, C("darkwood", 0))
        cv.hline(fx, fx + fw - 1, 29, C("darkwood", 0))
        cv.hline(fx + 1, fx + fw - 2, 28, C("aka", 2))

    # Lower Notched Rosewood Trough Shelf (x=4..59, y=22..27) — clear 3/4 top deck y=22..24
    cv.hline(4, 59, 22, C("darkwood", 1))
    cv.hline(4, 59, 23, C("aka", 4))
    cv.hline(4, 59, 24, C("aka", 3))
    cv.hline(4, 59, 25, C("darkwood", 3))
    cv.hline(4, 59, 26, C("brick", 1))
    cv.hline(4, 59, 27, C("darkwood", 0))
    # Brass corner & center decorative plates on trough apron
    for bx in (6, 18, 31, 44, 56):
        cv.set(bx, 25, C("yellow", 4))
        cv.set(bx + 1, 25, C("yellow", 3))

    # Tall Rosewood Upright Posts (x=5..6, 31..32, 57..58, y=11..25)
    for px in (5, 31, 57):
        cv.vline(px, 11, 25, C("aka", 3))
        cv.vline(px + 1, 11, 25, C("darkwood", 1))
        cv.hline(px, px + 1, 11, C("yellow", 4))  # brass post cap

    # Rear Upper Crossbar (draw behind weapon shafts first: y=13..15)
    cv.hline(3, 60, 13, C("cedar", 4))
    cv.hline(3, 60, 14, C("aka", 3))
    cv.hline(3, 60, 15, C("darkwood", 1))
    # Upturned dragon/cloud horn ends at x=2..4 & x=59..61
    cv.set(2, 12, C("aka", 4))
    cv.set(3, 12, C("yellow", 4))
    cv.set(2, 13, C("darkwood", 1))
    cv.set(61, 12, C("aka", 3))
    cv.set(60, 12, C("yellow", 4))
    cv.set(61, 13, C("darkwood", 0))

    # --- Upright Weapons (butts notched into y=23..24, braced against rail y=13..15) ---

    # 1) x=9: Grand Green-Dragon Crescent Halberd (청룡언월도, y=1..24)
    cv.vline(9, 9, 24, C("brick", 2))
    cv.vline(10, 9, 24, C("darkwood", 1))
    cv.set(9, 24, C("yellow", 3))  # butt spike
    # Golden dragon socket & red horsehair tassel
    cv.rect(8, 8, 10, 9, C("yellow", 4))
    cv.set(8, 8, C("yellow", 5))
    cv.line(7, 9, 6, 11, C("red", 4))
    cv.set(7, 10, C("red", 2))
    # Heavy curved crescent blade (y=1..8, x=7..12)
    blade_rows = [
        (9, 10, 1),
        (8, 11, 2),
        (7, 11, 3),
        (7, 12, 4),
        (7, 12, 5),
        (8, 11, 6),
        (8, 11, 7),
    ]
    for x0, x1, y in blade_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = C("white", 6) if y <= 4 else C("coolwhite", 5)  # gleaming cutting arc
            elif x == x1:
                col = C("steel", 1)  # notched spine
            else:
                col = C("steel", 5) if x == x0 + 1 else C("steel", 3)
            cv.set(x, y, col)
    cv.set(12, 3, C("steel", 2))  # hooked back spur

    # 2..4) Red-tasseled Spears (홍영창 x3) at x=14, 17, 20
    for sx, tip_y, shaft_c in [(14, 3, C("straw", 4)), (17, 1, C("cedar", 5)), (20, 2, C("straw", 3))]:
        cv.vline(sx, tip_y + 5, 24, shaft_c)
        cv.set(sx, 24, C("darkwood", 0))
        # Leaf/wavy steel spearhead
        cv.set(sx, tip_y, C("white", 6))
        cv.set(sx, tip_y + 1, C("coolwhite", 5))
        cv.hline(sx - 1, sx + 1, tip_y + 2, C("steel", 5))
        cv.set(sx + 1, tip_y + 2, C("steel", 2))
        cv.hline(sx - 1, sx + 1, tip_y + 3, C("steel", 4))
        cv.set(sx, tip_y + 4, C("yellow", 4))
        # Fluffy crimson silk tassel
        cv.hline(sx - 1, sx + 1, tip_y + 5, C("red", 4))
        cv.set(sx - 1, tip_y + 6, C("red", 3))
        cv.set(sx + 1, tip_y + 6, C("maple", 2))
    # Make x=20 a wavy Serpent Pike (사모) tip
    cv.set(21, 3, C("white", 5))
    cv.set(19, 4, C("coolwhite", 5))

    # 5) x=24: Sky-Piercing Crescent Ji Halberd (방천화극, y=1..24)
    cv.vline(24, 7, 24, C("aka", 3))
    cv.vline(24, 1, 6, C("coolwhite", 5))
    cv.set(24, 1, C("white", 6))
    # Side crescent ear (x=25..26, y=3..7) + left spur (x=22..23)
    for y in (3, 4, 5, 6, 7):
        cv.set(26 if y in (3, 7) else 25, y, C("coolwhite", 5))
    cv.set(26, 5, C("steel", 3))
    cv.set(23, 5, C("steel", 4))
    cv.set(24, 7, C("yellow", 4))
    cv.hline(23, 25, 8, C("red", 4))

    # 6) x=28: Spiked Iron Mace-Pole (낭아봉, y=4..24)
    cv.vline(28, 11, 24, C("wood", 3))
    for y in range(4, 11):
        cv.set(28, y, C("kuro", 4) if y % 2 == 0 else C("kuro", 2))
        if y % 2 == 1:
            cv.set(27, y, C("steel", 5))
            cv.set(29, y, C("steel", 3))
    cv.set(28, 3, C("steel", 5))

    # 7 & 8) Center Crossed Twin Golden Maces (쌍추·금강간, x=29..34, y=9..23)
    # Mounted across the center divider post
    cv.line(29, 10, 34, 20, C("yellow", 2))
    cv.line(29, 9, 32, 15, C("yellow", 5))
    cv.line(34, 10, 29, 20, C("yellow", 3))
    cv.line(34, 9, 31, 15, C("yellow", 4))
    # Pommel rings & crimson cords at y=20..22
    cv.set(29, 21, C("red", 4))
    cv.set(34, 21, C("red", 3))
    cv.hline(30, 33, 15, C("yellow", 5))  # brass clasp on center post

    # 9, 10, 11) Broadswords / Sabres (구환대도 · 안모도 · 참마도, x=36, 40, 44)
    broadswords = [
        (36, 3, True),   # Nine-ring heavy sabre
        (40, 5, False),  # Goose-quill sabre
        (44, 2, False),  # Long Dadao cleaver
    ]
    for bx, ty, ringed in broadswords:
        # Curved wide single-edged blade (ty .. 12)
        for y in range(ty, 13):
            off = -1 if y <= ty + 2 else 0
            cv.set(bx - 1 + off, y, C("white", 6) if y < ty + 5 else C("coolwhite", 5))
            cv.set(bx + off, y, C("steel", 4))
            cv.set(bx + 1, y, C("yellow", 4) if (ringed and y % 2 == 1) else C("steel", 2))
        # Brass disc guard at y=13
        cv.hline(bx - 1, bx + 1, 13, C("yellow", 4))
        # Wrapped hilt / scabbard down to y=24
        for y in range(14, 25):
            cv.set(bx, y, C("aka", 2) if y < 18 else C("darkwood", 1))
        cv.set(bx + 1, 15, C("red", 4))

    # 12 & 13) Straight Double-Edged Jian Swords (청강검 · 장검, x=48, 51)
    for jx, ty, guard_c, tassel_c in [
        (48, 4, C("teal", 4), C("blue", 4)),
        (51, 3, C("yellow", 4), C("red", 4)),
    ]:
        cv.set(jx, ty, C("white", 6))
        for y in range(ty + 1, 13):
            cv.set(jx, y, C("coolwhite", 5) if y % 2 == 0 else C("steel", 5))
        cv.hline(jx - 1, jx + 1, 13, guard_c)
        for y in range(14, 24):
            cv.set(jx, y, C("kawara", 2) if jx == 48 else C("darkwood", 2))
        cv.set(jx, 24, C("yellow", 3))
        cv.set(jx - 1, 14, tassel_c)
        cv.set(jx - 1, 15, tassel_c)

    # 14) Hook Sword (쌍구검, x=54, y=4..24)
    cv.vline(54, 5, 24, C("steel", 4))
    cv.set(53, 4, C("white", 6))
    cv.set(52, 5, C("coolwhite", 5))  # hooked tip
    cv.vline(53, 12, 15, C("steel", 5))  # crescent hand guard
    cv.vline(54, 16, 24, C("darkwood", 2))

    # 15) Three-Pronged Trident / Monk Fork (삼지창, x=56, y=2..24)
    cv.vline(56, 7, 24, C("cedar", 4))
    cv.vline(56, 2, 6, C("white", 6))
    cv.vline(55, 3, 6, C("steel", 4))
    cv.vline(57, 3, 6, C("steel", 3))
    cv.hline(55, 57, 6, C("yellow", 4))

    # Front rail retaining pegs across y=14 so weapons sit INSIDE the 3/4 rack
    for rx in (7, 12, 16, 19, 22, 26, 38, 42, 46, 50, 53, 58):
        cv.set(rx, 14, C("cedar", 5))
        cv.set(rx, 15, C("darkwood", 1))

    # 16) Horizontal Brass-Tipped Eyebrow Staff (제미곤) on front-left hooks (x=11..27, y=19)
    cv.hline(13, 25, 19, C("cedar", 5))
    cv.hline(11, 12, 19, C("yellow", 4))
    cv.hline(26, 27, 19, C("yellow", 4))
    cv.hline(11, 27, 20, C("darkwood", 1))

    # 17 & 18) Recurve Horn Bow (각궁) & Twin Sai/Dagger on front-right hooks (x=37..52, y=18..21)
    cv.hline(41, 48, 18, C("cha", 5))
    cv.hline(38, 40, 19, C("cha", 6))
    cv.hline(49, 51, 19, C("cha", 4))
    cv.set(37, 18, C("yellow", 4))
    cv.set(52, 18, C("yellow", 3))
    cv.hline(38, 51, 20, C("cream", 5))  # taut bowstring
    # Short dagger in crimson scabbard hung below bow (x=42..48, y=21)
    cv.hline(42, 46, 21, C("red", 3))
    cv.hline(47, 48, 21, C("yellow", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mu-ogv2-ancient-sword-stele.png (48x48)
# ---------------------------------------------------------------------------
def build_ancient_sword_stele() -> Image.Image:
    cv = Canvas(48, 48)

    # 1) Ground contact shadow
    cv.ellipse_fill(24.5, 41.5, 20.5, 4.5, C("asphalt", 0))
    cv.ellipse_fill(25.5, 42.5, 17.5, 3.5, C("ink", 0))

    # Helper to draw craggy flat-topped 3/4 boulder slabs
    def draw_boulder(cx: int, top_y: int, w: int, top_h: int, face_h: int, shade_bias: int = 0) -> None:
        x0 = cx - w // 2
        x1 = x0 + w - 1
        # 3/4 Top stone terrace
        for dy in range(top_h):
            y = top_y + dy
            ins = max(0, 2 - dy) if dy < 2 else (1 if dy == top_h - 1 else 0)
            lx, rx = x0 + ins, x1 - ins
            for x in range(lx, rx + 1):
                if x == lx or dy == 0:
                    col = C("stone", 2)
                elif x == rx:
                    col = C("stone", 1)
                else:
                    v = 5 + shade_bias - (1 if x > cx + 2 else 0)
                    if (x * 3 + y * 5) % 11 == 0:
                        col = C("flagstone", 4)
                    else:
                        col = C("stone", v)
                cv.set(x, y, col)
        # Craggy vertical cliff face
        for dy in range(face_h):
            y = top_y + top_h + dy
            ins_l = 1 if dy >= face_h - 2 else 0
            ins_r = 1 if dy >= face_h - 2 else 0
            lx, rx = x0 + ins_l, x1 - ins_r
            for x in range(lx, rx + 1):
                if x == lx:
                    col = C("stone", 1)
                elif x == rx or dy == face_h - 1:
                    col = C("stone", 0)
                else:
                    fissure = (x + dy // 2) in (cx - 3, cx + 4)
                    if fissure:
                        col = C("stone", 1)
                    elif x < cx - 1:
                        col = C("stone", 4 if dy < 2 else 3)
                    elif x < cx + 3:
                        col = C("flagstone", 2)
                    else:
                        col = C("stone", 2 if dy < 3 else 1)
                cv.set(x, y, col)

    # Back-left & Back-right crags
    draw_boulder(11, 25, 14, 5, 10, 0)
    draw_boulder(37, 26, 14, 5, 10, -1)

    # 2) Weathered Ancient Stone Stele (x=18..30, y=5..31) — ZERO letters!
    # 3/4 Bevelled stone top cap (y=5..8)
    cv.hline(19, 28, 5, C("stone", 2))
    cv.hline(18, 29, 6, C("stone", 6))
    cv.set(18, 6, C("stone", 3))
    cv.hline(18, 30, 7, C("stone", 5))
    cv.set(30, 7, C("stone", 2))
    cv.hline(18, 30, 8, C("stone", 4))
    # Chipped upper-right corner covered in mountain moss
    cv.set(29, 5, (0, 0, 0, 0))
    for mx, my, mi in [(26, 5, 4), (27, 5, 5), (28, 6, 4), (27, 6, 3), (29, 6, 2), (28, 7, 3)]:
        cv.set(mx, my, C("moss", mi))

    # Stele body (y=9..30): left sunlit bevel x=18..19, front tablet x=20..29, right edge x=30
    for y in range(9, 31):
        cv.set(18, y, C("stone", 1))
        cv.set(19, y, C("stone", 5) if y < 22 else C("stone", 4))
        for x in range(20, 30):
            base = 4 if (x < 25 and y < 18) else 3
            if (x * 7 + y * 3) % 13 == 0:
                cv.set(x, y, C("flagstone", 3))
            else:
                cv.set(x, y, C("stone", base))
        cv.set(30, y, C("stone", 0))

    # Recessed shrine frame on stele (x=21..28, y=10..26) with carved archaic sword-totem groove
    cv.rect(21, 10, 28, 26, C("stone", 2))
    cv.hline(21, 28, 10, C("stone", 1))
    cv.vline(21, 10, 26, C("stone", 1))
    cv.hline(22, 28, 26, C("stone", 4))
    # Carved non-text vertical sword glyph + weathered diagonal crack on stele
    cv.vline(24, 12, 22, C("stone", 1))
    cv.vline(25, 13, 21, C("stone", 4))  # lit right bevel of carved sword groove
    cv.hline(23, 26, 14, C("stone", 1))  # carved crossguard groove
    cv.line(20, 17, 23, 19, C("stone", 1))  # weathered rock crack

    # Main Central Altar Slab & Lower Foreground Crags (overlapping stele base at y=28..44)
    draw_boulder(24, 28, 24, 6, 9, 0)
    draw_boulder(12, 33, 13, 4, 6, 0)
    draw_boulder(36, 34, 13, 4, 6, -1)

    # Lush creeping moss cushions across rock ledges & stele foot
    moss_patches = [
        (7, 26, 5, 3),
        (18, 27, 6, 3),
        (28, 28, 5, 3),
        (36, 27, 5, 3),
        (13, 33, 5, 3),
        (31, 34, 6, 3),
    ]
    for mx0, my0, mw, mh in moss_patches:
        for dy in range(mh):
            for dx in range(mw):
                if (dx in (0, mw - 1)) and dy == mh - 1:
                    continue
                tone = 5 if (dx + dy < 2) else (4 if dy == 0 else (3 if dx < mw - 1 else 2))
                cv.set(mx0 + dx, my0 + dy, C("moss", tone))
                if dx == 1 and dy == 1:
                    cv.set(mx0 + dx, my0 + dy, C("foliage", 4))

    # 3) Five Ancient Swords Plunged Blade-Down into the Shrine Rocks!

    # Sword 1: Back-Left Heavy Dark-Iron Greatsword (중검, tilted left, y=10..27)
    cv.line(9, 10, 10, 14, C("darkwood", 2))
    cv.set(9, 9, C("kuro", 5))  # heavy iron pommel
    cv.line(7, 15, 12, 14, C("cha", 4))  # wide bronze guard
    for step in range(12):
        bx = 10 + step // 5
        by = 15 + step
        cv.set(bx - 1, by, C("ibushi", 5))
        cv.set(bx, by, C("kuro", 3))
        cv.set(bx + 1, by, C("kuro", 1))
    cv.hline(9, 13, 27, C("stone", 1))  # rock cleft impact

    # Sword 2: Back-Right Patinated Bronze Jian (청동고검, tilted right, y=11..28)
    cv.line(39, 11, 38, 15, C("cha", 3))
    cv.set(39, 10, C("yellow", 4))
    cv.line(36, 15, 40, 16, C("yellow", 3))
    for step in range(12):
        bx = 38 - step // 5
        by = 16 + step
        cv.set(bx - 1, by, C("midori", 5))
        cv.set(bx, by, C("midori", 3))
        cv.set(bx + 1, by, C("cha", 2))
    cv.hline(35, 39, 28, C("stone", 1))

    # Sword 3: Central Master Sword (주검, cx=24, y=13..34) + Fluttering Faded Silk Ribbon!
    # Ring pommel & wrapped hilt (y=13..19)
    cv.hline(23, 25, 13, C("yellow", 4))
    cv.set(23, 14, C("yellow", 5))
    cv.set(25, 14, C("cha", 3))
    for y in range(15, 19):
        cv.set(23, y, C("aka", 4) if y % 2 == 1 else C("darkwood", 2))
        cv.set(24, y, C("aka", 2) if y % 2 == 1 else C("darkwood", 1))
    # Winged archaic bronze crossguard (y=19..20)
    cv.hline(20, 27, 19, C("yellow", 5))
    cv.set(20, 18, C("yellow", 4))
    cv.set(27, 18, C("yellow", 3))
    cv.hline(21, 26, 20, C("cha", 3))
    # Gleaming wide frost-steel blade plunged into central altar rock (y=21..33)
    for y in range(21, 34):
        cv.set(22, y, C("kawara", 2))
        cv.set(23, y, C("white", 6) if y < 28 else C("coolwhite", 5))
        cv.set(24, y, C("coolwhite", 4) if y < 29 else C("steel", 3))
        cv.set(25, y, C("steel", 1))
    # Radial cracks in altar stone around plunged blade
    cv.hline(21, 26, 33, C("stone", 0))
    cv.set(20, 32, C("stone", 1))
    cv.set(27, 34, C("stone", 1))

    # Faded Silk Ribbon fluttering in wind from central hilt (x=25..39, y=15..20)
    ribbon_upper = [
        (25, 16, 5), (26, 16, 6), (27, 15, 6), (28, 15, 5), (29, 15, 4),
        (30, 16, 5), (31, 16, 6), (32, 17, 5), (33, 17, 4), (34, 16, 5),
        (35, 16, 6), (36, 15, 5), (37, 15, 4), (38, 16, 3),
    ]
    ribbon_lower = [
        (25, 17, 3), (26, 17, 4), (27, 18, 5), (28, 18, 4), (29, 19, 3),
        (30, 19, 4), (31, 18, 5), (32, 19, 4), (33, 20, 3), (34, 20, 4),
    ]
    for rx, ry, ri in ribbon_upper:
        cv.set(rx, ry, C("aka", ri))
        cv.set(rx, ry + 1, C("red", 2) if ri <= 4 else C("pink", 3))
    for rx, ry, ri in ribbon_lower:
        cv.set(rx, ry, C("aka", ri))

    # Sword 4: Front-Left Slender Jade-Guard Jian (x=12..15, y=22..35)
    cv.vline(13, 22, 25, C("darkwood", 2))
    cv.set(13, 22, C("teal", 5))
    cv.hline(11, 15, 26, C("teal", 4))
    for y in range(27, 35):
        cv.set(13, y, C("white", 5) if y < 31 else C("coolwhite", 4))
        cv.set(14, y, C("steel", 2))
    cv.hline(12, 15, 35, C("stone", 1))

    # Sword 5: Front-Right Weathered Ring-Pommel Sabre (x=34..38, y=23..36)
    cv.set(36, 23, C("yellow", 4))
    cv.set(37, 23, C("yellow", 3))
    cv.vline(36, 24, 26, C("brick", 2))
    cv.hline(34, 38, 27, C("yellow", 3))
    for y in range(28, 36):
        cv.set(35, y, C("coolwhite", 5))
        cv.set(36, y, C("steel", 3))
        cv.set(37, y, C("ibushi", 1))
    cv.hline(34, 38, 36, C("stone", 0))

    # Small weathered stone incense cup on front altar ledge (x=18..21, y=34..38)
    cv.rect(18, 36, 21, 38, C("stone", 2))
    cv.hline(18, 21, 35, C("stone", 5))
    cv.hline(19, 20, 35, C("straw", 4))  # incense ash
    cv.vline(19, 32, 34, C("aka", 4))    # incense stick + glowing tip
    cv.set(19, 32, C("orange", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mu-ogv2-inn-wine-jars-counter.png (48x32)
# ---------------------------------------------------------------------------
def build_inn_wine_jars_counter() -> Image.Image:
    cv = Canvas(48, 32)
    sh = C("asphalt", 0)

    # Ground contact shadows under counter & wine jars
    cv.hline(3, 45, 28, sh)
    cv.hline(4, 46, 29, sh)
    cv.hline(32, 43, 30, sh)

    # 1) Dark Timber Jianghu Tavern Counter (x=2..29, y=9..28)
    # 3/4 Countertop (y=9..16, 8px deep!)
    cv.hline(3, 28, 9, C("darkwood", 1))
    for y in range(10, 16):
        for x in range(2, 30):
            if x == 2 or x == 29:
                col = C("darkwood", 1)
            elif y == 10:
                col = C("cedar", 5) if x < 20 else C("wood", 5)
            elif y in (12, 14) and x % 9 != 0:
                col = C("wood", 4)  # subtle plank grain
            else:
                col = C("wood", 5) if x < 18 else C("wood", 4)
            cv.set(x, y, col)
    # Sunlit front edge bevel at y=16 & overhang shadow at y=17
    cv.hline(2, 29, 16, C("cedar", 5))
    cv.set(2, 16, C("darkwood", 1))
    cv.set(29, 16, C("wood", 3))
    cv.hline(3, 28, 17, C("darkwood", 0))

    # Recessed Panelled Darkwood Counter Front (x=3..28, y=18..28)
    cv.rect(3, 18, 28, 27, C("darkwood", 2))
    cv.vline(3, 18, 28, C("darkwood", 1))
    cv.vline(4, 18, 27, C("wood", 3))
    cv.vline(27, 18, 27, C("wood", 2))
    cv.vline(28, 18, 28, C("darkwood", 0))
    cv.hline(3, 28, 27, C("darkwood", 0))
    # 3 carved recessed front panels
    for px0, px1 in [(6, 11), (13, 18), (20, 25)]:
        cv.rect(px0, 19, px1, 25, C("darkwood", 3))
        cv.hline(px0, px1, 19, C("darkwood", 1))
        cv.vline(px0, 19, 25, C("darkwood", 1))
        cv.hline(px0 + 1, px1, 25, C("wood", 2))
    # Corner feet extending to y=28
    cv.hline(3, 5, 28, C("darkwood", 0))
    cv.hline(26, 28, 28, C("darkwood", 0))

    # --- Props on Countertop ---
    # A) Wooden Abacus (주판, x=4..12, y=10..15)
    cv.rect(4, 10, 12, 15, C("darkwood", 0))
    cv.rect(5, 11, 11, 14, C("darkwood", 2))
    cv.hline(4, 12, 10, C("wood", 3))
    cv.hline(5, 11, 12, C("wood", 4))  # reckoning divider bar
    # Golden-boxwood beads on columns
    for bx in (5, 7, 8, 10, 11):
        cv.set(bx, 11, C("yellow", 4) if bx % 2 == 1 else C("cedar", 6))
        cv.set(bx, 13 if bx in (5, 8, 11) else 14, C("yellow", 5))

    # Stitched Blue Inn Ledger beside abacus (x=14..17, y=10..14)
    cv.rect(14, 10, 17, 14, C("blue", 2))
    cv.vline(14, 10, 14, C("white", 5))  # stitched spine
    cv.hline(15, 17, 14, C("white", 4))  # paper fore-edge
    cv.set(16, 11, C("cream", 5))        # blank title strip (zero letters!)

    # B) Lacquer Tray + Porcelain Flagon & Drinking Bowls (x=19..28, y=6..15)
    cv.rect(19, 11, 28, 15, C("aka", 1))
    cv.rect(20, 12, 27, 14, C("aka", 2))
    # Tall Blue-and-White Porcelain Wine Pot (x=20..23, y=6..13)
    cv.hline(21, 22, 6, C("red", 4))       # red cloth stopper
    cv.hline(21, 22, 7, C("white", 6))
    cv.hline(20, 23, 8, C("white", 6))
    cv.hline(20, 23, 9, C("blue", 4))      # cobalt band
    cv.set(20, 9, C("blue", 5))
    cv.hline(20, 23, 10, C("white", 5))
    cv.hline(20, 23, 11, C("coolwhite", 4))
    cv.hline(21, 22, 12, C("coolwhite", 2))
    cv.set(19, 9, C("white", 5))           # pouring spout

    # Porcelain Bowls (stacked pair at x=24..27, y=8..11 + filled front bowl at x=24..27, y=12..14)
    def draw_bowl(bx: int, by: int, with_wine: bool) -> None:
        cv.hline(bx, bx + 3, by, C("white", 6))
        if with_wine:
            cv.hline(bx + 1, bx + 2, by, C("yellow", 4))  # amber wine surface!
        cv.set(bx, by + 1, C("blue", 4))
        cv.set(bx + 1, by + 1, C("white", 5))
        cv.set(bx + 2, by + 1, C("coolwhite", 4))
        cv.set(bx + 3, by + 1, C("blue", 3))
        cv.hline(bx + 1, bx + 2, by + 2, C("coolwhite", 2))

    draw_bowl(24, 8, False)
    draw_bowl(24, 12, True)

    # 2) Low Woven Straw Ring Pallet under Wine Jars (x=29..45, y=26..29)
    cv.hline(30, 44, 26, C("straw", 4))
    cv.hline(29, 45, 27, C("straw", 3))
    cv.hline(30, 44, 28, C("straw", 1))

    # 3) Four Stacked Plump Brown Clay Wine Jars with Crimson Cloth Seals!
    def draw_wine_jar(cx: int, ty: int, has_seal_tag: bool) -> None:
        # Jar total height = 13px (ty .. ty+12), max width = 10px (cx-5 .. cx+4)
        body_widths = [
            (3, 6),   # neck under cloth
            (4, 8),   # upper shoulder
            (5, 10),  # plump upper belly
            (6, 10),  # mid belly
            (7, 10),  # mid belly
            (8, 10),  # lower belly
            (9, 8),   # taper
            (10, 6),  # foot taper
            (11, 6),  # base rim
        ]
        for dy, w in body_widths:
            y = ty + dy
            x0 = cx - w // 2
            x1 = x0 + w - 1
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = C("darkwood", 1)
                elif x == x1 or dy == 11:
                    col = C("darkwood", 0)
                else:
                    nx = (x - (cx - 0.5)) / 4.8
                    ny = (dy - 6.5) / 4.5
                    light = -0.55 * nx - 0.45 * ny + 0.5
                    if light > 0.80:
                        col = C("cream", 5) if (dy == 4 and x == x0 + 2) else C("cha", 6)
                    elif light > 0.60:
                        col = C("cha", 5)
                    elif light > 0.40:
                        col = C("floorwood", 3) if dy in (5, 6) else C("cha", 4)
                    elif light > 0.22:
                        col = C("cha", 3)
                    else:
                        col = C("cha", 2)
                cv.set(x, y, col)

        # Crimson Cloth Seal Cap & Pleated Skirt (rows ty .. ty+4)
        # 3/4 Circular Crimson Top Cap (ty..ty+1)
        cv.hline(cx - 2, cx + 1, ty, C("red", 2))
        cv.hline(cx - 3, cx + 2, ty + 1, C("red", 4))
        cv.set(cx - 2, ty + 1, C("red", 5))
        cv.set(cx - 1, ty + 1, C("red", 5))
        cv.set(cx + 2, ty + 1, C("red", 2))
        # Hemp/gold cord tied tightly around neck (ty+2)
        cv.hline(cx - 3, cx + 2, ty + 2, C("straw", 4))
        cv.set(cx - 1, ty + 2, C("yellow", 5))
        cv.set(cx + 2, ty + 2, C("straw", 2))
        # Draping pleated crimson cloth skirt corners over shoulder (ty+3..ty+4)
        cv.hline(cx - 4, cx + 3, ty + 3, C("red", 3))
        cv.set(cx - 3, ty + 3, C("red", 4))
        cv.set(cx, ty + 3, C("red", 4))
        cv.set(cx + 3, ty + 3, C("maple", 1))
        for px, pc in [
            (cx - 4, C("maple", 2)),
            (cx - 2, C("red", 4)),
            (cx, C("red", 3)),
            (cx + 2, C("maple", 2)),
        ]:
            cv.set(px, ty + 4, pc)

        # Traditional Diamond Paper Seal on front belly (ZERO letters — pure 1px brush dot!)
        if has_seal_tag:
            sy = ty + 7
            cv.set(cx - 1, sy - 1, C("cream", 6))
            cv.hline(cx - 2, cx, sy, C("cream", 5))
            cv.set(cx - 1, sy, C("red", 3))  # 1px vermilion brush dot
            cv.set(cx - 1, sy + 1, C("cream", 4))

    # Strict back-to-front painter's order for the 4 stacked jars:
    draw_wine_jar(33, 14, False)  # 1. Back-left jar beside counter
    draw_wine_jar(41, 15, True)   # 2. Back-right jar
    draw_wine_jar(37, 18, True)   # 3. Front-center-right jar
    draw_wine_jar(37, 5, True)    # 4. Top stacked jar resting on the trio!

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mu-ogv2-wooden-dummy-trio.png", (48, 32), build_wooden_dummy_trio),
        ("mu-ogv2-plum-blossom-poles.png", (48, 32), build_plum_blossom_poles),
        ("mu-ogv2-alchemy-pill-furnace.png", (48, 48), build_alchemy_pill_furnace),
        ("mu-ogv2-eighteen-weapons-rack.png", (64, 32), build_eighteen_weapons_rack),
        ("mu-ogv2-ancient-sword-stele.png", (48, 48), build_ancient_sword_stele),
        ("mu-ogv2-inn-wine-jars-counter.png", (48, 32), build_inn_wine_jars_counter),
    ]

    all_ok = True
    for filename, expected_size, builder in specs:
        im = builder()
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:36s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"| sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
