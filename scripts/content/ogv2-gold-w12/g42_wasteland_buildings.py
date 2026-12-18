#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G42) — Wasteland-Ruins Post-Apocalyptic Landmark Buildings & Sign Overlay.

Generates 5 museum-grade 3/4 pixel-art post-apocalyptic landmark buildings & modular sign plate
strictly locked to `palettes/wasteland-ruins.json` (pv=0, av=0, zero #000000):
  1. wl-w12-vault-blast-gate.png     (128x112, 8x7) — Underground Vault Steel Blast-Gate Headhouse ('07')
  2. wl-w12-container-shanty-2f.png  (112x112, 7x7) — 2-Story Stacked Shipping-Container Shanty + Solar
  3. wl-w12-scrap-saloon-bar.png     (112x96,  7x6) — Wasteland Survivor Scrap Saloon (Neon Mug/Chalice/Bolt Pictogram)
  4. wl-w12-water-purifier-tower.png (96x112,  6x7) — Settlement Riveted Water-Purifier Tower
  5. wl-sign-en-saloon-bar.png       (48x16,   3x1) — Modular Glowing 'BAR' Neon Signboard Overlay Plate
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g42"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Integer RGBA pixel canvas strictly locked to discrete fable-city palette tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_if_opaque(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 255:
            self.px[y][x] = c

    def p_if_empty(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bevel_plate(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: Color,
        hi: Color,
        mid: Color,
        lo: Color,
        rivets: bool = True,
        seed: int = 11,
    ) -> None:
        self.box(x0, y0, x1, y1, outline, mid)
        if x1 - x0 >= 3 and y1 - y0 >= 3:
            self.hline(x0 + 1, x1 - 2, y0 + 1, hi)
            self.vline(x0 + 1, y0 + 1, y1 - 2, hi)
            self.hline(x0 + 2, x1 - 1, y1 - 1, lo)
            self.vline(x1 - 1, y0 + 2, y1 - 1, lo)
            for y in range(y0 + 2, y1 - 1):
                for x in range(x0 + 2, x1 - 1):
                    n = _hnoise(x, y, seed)
                    if n < 24:
                        self.p(x, y, lo)
                    elif n > 238:
                        self.p(x, y, hi)
        if rivets and x1 - x0 >= 6 and y1 - y0 >= 5:
            for rx, ry in (
                (x0 + 2, y0 + 2),
                (x1 - 2, y0 + 2),
                (x0 + 2, y1 - 2),
                (x1 - 2, y1 - 2),
            ):
                self.p(rx, ry, outline)
                if rx - 1 > x0 and ry - 1 > y0:
                    self.p(rx, ry - 1, hi)

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, c: Color
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def rust_drip(
        self, x: int, y0: int, length: int, seed: int = 0
    ) -> None:
        for i in range(length):
            yy = y0 + i
            n = _hnoise(x, yy, seed)
            if i == 0:
                self.p_if_opaque(x, yy, C("brick", 1))
            elif i < length // 2:
                self.p_if_opaque(x, yy, C("rooftile", 2 if n < 128 else 3))
                if n > 195:
                    self.p_if_opaque(x + 1, yy, C("aka", 3))
            else:
                if n < 185:
                    self.p_if_opaque(x, yy, C("aka", 3 if i < length - 1 else 4))

    def sandbag(self, x0: int, y0: int, w: int = 8, h: int = 4, seed: int = 0) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        self.rect(x0 + 1, y0, x1 - 1, y1, C("straw", 2))
        self.vline(x0, y0 + 1, y1 - 1, C("straw", 0))
        self.vline(x1, y0 + 1, y1 - 1, C("straw", 0))
        self.hline(x0 + 1, x1 - 1, y0, C("straw", 0))
        self.hline(x0 + 1, x1 - 1, y1, C("straw", 0))
        self.hline(x0 + 1, x1 - 2, y0 + 1, C("straw", 4))
        self.p(x0 + 1, y0 + 1, C("cream", 4))
        self.hline(x0 + 2, x1 - 1, y1 - 1, C("straw", 1))
        if _hnoise(x0, y0, seed) > 120:
            self.p(x0 + w // 2, y0 + 1, C("straw", 3))
        self.p(x1 - 1, y0 + 1, C("straw", 3))

    def contact_shadow(
        self, x0: int, y0: int, x1: int, y1: int, inner: Color, outer: Color
    ) -> None:
        self.fill_ellipse(
            (x0 + x1) * 0.5,
            (y0 + y1) * 0.5,
            (x1 - x0) * 0.5,
            (y1 - y0) * 0.5,
            outer,
        )
        self.fill_ellipse(
            (x0 + x1) * 0.5,
            (y0 + y1) * 0.5,
            max(1.0, (x1 - x0) * 0.5 - 2.0),
            max(1.0, (y1 - y0) * 0.5 - 1.0),
            inner,
        )

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [px for row in self.px for px in row]
        img.putdata(flat)
        return img


STENCIL_GLYPHS_9X11: dict[str, list[str]] = {
    "0": [
        "..##.##..",
        ".###.###.",
        "###...###",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "##.....##",
        "###...###",
        ".###.###.",
        "..##.##..",
    ],
    "7": [
        "####.####",
        "####.####",
        "##....###",
        ".....###.",
        "....###..",
        "....###..",
        "...###...",
        "...###...",
        "..###....",
        "..###....",
        "..###....",
    ],
}

NEON_GLYPHS_8X10: dict[str, list[str]] = {
    "B": [
        "######..",
        "#######.",
        "##....##",
        "##....##",
        "######..",
        "#######.",
        "##....##",
        "##....##",
        "#######.",
        "######..",
    ],
    "A": [
        "..####..",
        ".######.",
        "##....##",
        "##....##",
        "########",
        "########",
        "##....##",
        "##....##",
        "##....##",
        "##....##",
    ],
    "R": [
        "######..",
        "#######.",
        "##....##",
        "##....##",
        "#######.",
        "######..",
        "##..###.",
        "##...###",
        "##....##",
        "##....##",
    ],
}


# ==============================================================================
# 1. wl-w12-vault-blast-gate.png (8x7 tiles = 128x112 px)
#    Monumental Fallout-style Underground Vault Bunker Headhouse & '07' Blast Door
# ==============================================================================


def _draw_desert_rock_shoulder(
    cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int, left_side: bool
) -> None:
    """Sculpt stratified red-sandstone & weathered desert rock cliff shoulders."""
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        widen = int(round(t * 7))
        rx0 = x0 - widen if left_side else x0
        rx1 = x1 if left_side else x1 + widen
        ledge_wave = int(2.0 * math.sin(y * 0.27 + (0.0 if left_side else 1.9)))
        if left_side:
            rx0 = max(1, rx0 + ledge_wave)
        else:
            rx1 = min(cv.w - 2, rx1 + ledge_wave)

        for x in range(rx0, rx1 + 1):
            edge_dist = (x - rx0) if left_side else (rx1 - x)
            strata = (y + (x // 5) + (_hnoise(x, y, 31) % 3)) % 9
            n = _hnoise(x, y, 37)
            if edge_dist == 0 or y == y_top or y == y_bot:
                col = C("stone", 0) if strata < 4 else C("brick", 0)
            elif y - y_top <= 4:
                # Sunlit top rock shelf
                col = C("aka", 5 if n > 140 else 4) if strata < 5 else C("stone", 5)
            elif strata in (0, 1):
                col = C("brick", 2 if not left_side and edge_dist < 4 else 3)
            elif strata in (2, 3, 4):
                col = C("aka", 3 if n < 90 else (5 if left_side and edge_dist < 4 else 4))
            elif strata in (5, 6):
                col = C("soil", 2 if not left_side and edge_dist < 4 else 3)
            else:
                col = C("stone", 2 if n < 100 else 3)

            # Deep vertical fissure shadows
            if (x + (y // 3)) % 11 == 0 and 3 < y - y_top < (y_bot - y_top - 3):
                col = C("stone", 1)
            cv.p(x, y, col)

    # Protruding rusted rebar rods from blasted rock/concrete interface
    rebars = (
        [(x0 + 2, y_top + 6, -4, -3), (x0 + 4, y_top + 22, -5, -1), (x0 + 1, y_top + 44, -4, -2)]
        if left_side
        else [(x1 - 2, y_top + 8, 4, -3), (x1 - 3, y_top + 25, 5, -2), (x1 - 1, y_top + 46, 4, -1)]
    )
    for bx, by, dx, dy in rebars:
        cv.line(bx, by, bx + dx, by + dy, C("brick", 1))
        cv.p(bx + dx, by + dy, C("rooftile", 3))
        cv.p(bx + dx // 2, by + dy // 2 - 1, C("rooftile", 4))


def _draw_mushroom_vent(cv: Canvas, cx: int, cy: int, radius: int) -> None:
    """Armored 3/4 mushroom air-intake vent dome with dark louvered throat & plinth."""
    # Cast shadow on concrete roof deck
    cv.fill_ellipse(cx + 2, cy + 5, radius + 1, radius * 0.58 + 1, C("pavement", 0))
    # Concrete curb collar
    cv.box(cx - radius + 1, cy + 1, cx + radius - 1, cy + 6, C("concrete", 0), C("concrete", 2))
    cv.hline(cx - radius + 2, cx + radius - 2, cy + 2, C("concrete", 4))
    # Louvered dark air-intake grille neck
    for ly in range(cy - 1, cy + 4):
        cv.hline(cx - radius + 2, cx + radius - 2, ly, C("kuro", 0 if ly % 2 == 0 else 2))
    for lx in range(cx - radius + 3, cx + radius - 2, 3):
        cv.vline(lx, cy - 1, cy + 3, C("steel", 2))

    # 3/4 domed armored steel cap
    ry = max(4, int(round(radius * 0.62)))
    for y in range(cy - ry - 2, cy + 2):
        for x in range(cx - radius - 1, cx + radius + 2):
            dx = (x - cx) / max(1.0, float(radius))
            dy = (y - (cy - 2)) / max(1.0, float(ry))
            d2 = dx * dx + dy * dy
            if d2 <= 1.06:
                if d2 > 0.84 or y == cy + 1:
                    c = C("steel", 0)
                else:
                    light = -0.55 * dx - 0.65 * dy
                    if light > 0.36:
                        c = C("steel", 6)
                    elif light > 0.12:
                        c = C("steel", 5)
                    elif light > -0.15:
                        c = C("steel", 4)
                    elif light > -0.38:
                        c = C("steel", 3)
                    else:
                        c = C("steel", 2)
                cv.p(x, y, c)
    # Rivet bolts & rust streak on dome
    for rx_off in (-radius + 3, 0, radius - 3):
        cv.p(cx + rx_off, cy - 1, C("steel", 1))
        cv.p(cx + rx_off, cy - 2, C("steel", 5))
    cv.p(cx + 2, cy - 3, C("rooftile", 2))
    cv.p(cx + 2, cy - 2, C("rooftile", 3))


def draw_vault_blast_gate() -> Image.Image:
    w, h = 128, 112
    cv = Canvas(w, h)

    # 1. Grounded contact shadows across bunker footprint & central threshold ramp
    cv.contact_shadow(5, 95, 122, 107, C("asphalt", 0), C("pavement", 0))
    cv.contact_shadow(43, 102, 84, 111, C("asphalt", 0), C("asphalt", 1))

    # 2. Battered Desert Sandstone & Rubble Shoulders framing the subterranean headhouse
    _draw_desert_rock_shoulder(cv, 8, 22, 14, 101, left_side=True)
    _draw_desert_rock_shoulder(cv, 105, 119, 14, 101, left_side=False)

    # 3. Deep 3/4 Reinforced Concrete Bunker Roof Slab (y=4..38 -> ~32% visible top plane!)
    for y in range(4, 39):
        inset = max(0, (16 - y) // 2) if y < 16 else 0
        lx = 15 + inset
        rx = 112 - inset
        for x in range(lx, rx + 1):
            n = _hnoise(x, y, 71)
            if y == 4 or x == lx or x == rx:
                col = C("concrete", 0)
            elif y in (5, 6):
                # Rear parapet coping sunlit top
                col = C("concrete", 5 if n > 70 else 4)
            elif y == 7:
                col = C("concrete", 2)
            elif x in (lx + 1, lx + 2) or x in (rx - 2, rx - 1):
                # Left/right parapet coping walls
                col = C("concrete", 5 if x < 64 else 3)
            elif y >= 35:
                # Heavy front brow cornice top & beveled overhang lip
                if y == 35:
                    col = C("concrete", 6 if 24 < x < 102 and n > 60 else 5)
                elif y == 36:
                    col = C("concrete", 4)
                elif y == 37:
                    col = C("concrete", 2)
                else:
                    col = C("concrete", 0)
            else:
                # Recessed gravel/concrete bunker roof deck with expansion joints
                joint = (x in (47, 80)) or (y == 21)
                if joint:
                    col = C("pavement", 1)
                else:
                    base_idx = 3 if (x + y < 95) else 2
                    if n < 35:
                        col = C("pavement", base_idx - 1)
                    elif n > 215:
                        col = C("concrete", base_idx + 1)
                    else:
                        col = C("concrete", base_idx)
                    # Desert red dust accumulation near rock shoulders
                    if (x < lx + 11 or x > rx - 11) and n > 110:
                        col = C("aka", 4 if n > 185 else 3)
            cv.p(x, y, col)

    # Central raised octagonal concrete Vault crown pad & armored inspection hatch (x=52..75, y=9..25)
    cv.bevel_plate(52, 9, 75, 25, C("concrete", 0), C("concrete", 5), C("concrete", 3), C("concrete", 1), rivets=False, seed=83)
    cv.box(56, 12, 71, 22, C("steel", 0), C("steel", 2))
    cv.hline(57, 70, 13, C("steel", 4))
    cv.hline(57, 70, 17, C("steel", 1))
    cv.rect(62, 15, 65, 19, C("yellow", 3))
    cv.box(61, 14, 66, 20, C("kuro", 0))
    # Armored power conduits running from hatch forward to portal brow
    for cx_pipe in (59, 68):
        cv.vline(cx_pipe, 23, 35, C("steel", 1))
        cv.vline(cx_pipe - 1, 23, 35, C("steel", 4))

    # Left Twin Armored Air-Intake Mushroom Vents on roof deck
    _draw_mushroom_vent(cv, 31, 17, 8)
    _draw_mushroom_vent(cv, 43, 25, 6)

    # Right Heavy Exhaust Stack + Tripod Rotating Red/Amber Warning Beacon
    # Exhaust pipe (x=95..103, y=6..26)
    cv.fill_ellipse(100, 26, 6, 3, C("pavement", 0))
    for y in range(7, 26):
        for x in range(95, 103):
            dx = x - 98.5
            if x in (95, 102):
                c = C("steel", 0)
            elif dx < -1.0:
                c = C("steel", 5)
            elif dx < 1.0:
                c = C("steel", 3)
            else:
                c = C("steel", 1)
            cv.p(x, y, c)
    cv.hline(94, 103, 12, C("steel", 0))
    cv.hline(94, 103, 13, C("steel", 4))
    cv.hline(94, 103, 19, C("steel", 0))
    cv.fill_ellipse(98.5, 7, 4.0, 2.0, C("kuro", 0))
    cv.hline(96, 101, 6, C("steel", 4))
    # Rusted soot stain below exhaust
    cv.rust_drip(97, 14, 8, seed=19)

    # Warning Beacon Cage (x=82..91, y=12..28)
    cv.box(82, 22, 91, 28, C("steel", 0), C("steel", 2))
    cv.hline(83, 90, 23, C("yellow", 3))
    cv.p(85, 23, C("kuro", 1))
    cv.p(88, 23, C("kuro", 1))
    # Glowing red/amber dome + clean warm rim glow on roof base
    cv.hline(81, 92, 21, C("brick", 2))
    cv.box(83, 14, 90, 22, C("kuro", 0), C("red", 3))
    cv.rect(85, 15, 88, 20, C("red", 4))
    cv.rect(85, 16, 87, 18, C("orange", 5))
    cv.p(86, 16, C("yellow", 5))
    # Protective wire cage bars over beacon
    cv.hline(83, 90, 14, C("steel", 3))
    cv.hline(83, 90, 18, C("steel", 1))

    # Sandbag breastworks stacked along left & right roof brow ledges
    for sx, sy in ((19, 30), (27, 30), (23, 27), (91, 30), (99, 30), (95, 27)):
        cv.sandbag(sx, sy, w=8, h=4, seed=sx + sy)

    # 4. Monumental Sloped Concrete Bunker Facade & Wing Buttresses (y=39..102)
    for y in range(39, 103):
        batter = (y - 39) // 14
        lx = 14 - batter
        rx = 113 + batter
        for x in range(lx, rx + 1):
            n = _hnoise(x, y, 109)
            if x == lx or x == rx or y == 102:
                col = C("concrete", 0)
            elif y in (39, 40):
                # Deep shadow directly beneath overhanging roof brow
                col = C("pavement", 0 if y == 39 else 1)
            else:
                # Wing buttress pilaster relief (x=15..27 and x=100..112)
                in_left_buttress = lx + 2 <= x <= 28
                in_right_buttress = 99 <= x <= rx - 2
                course = (y - 40) % 12 == 0
                if course:
                    col = C("pavement", 1)
                elif in_left_buttress:
                    if x == lx + 2:
                        col = C("concrete", 5)
                    elif x == 28:
                        col = C("pavement", 1)
                    else:
                        col = C("concrete", 4 if n > 180 else 3)
                elif in_right_buttress:
                    if x == 99:
                        col = C("concrete", 4)
                    elif x == rx - 2:
                        col = C("pavement", 1)
                    else:
                        col = C("concrete", 3 if n > 140 else 2)
                else:
                    col = C("pavement", 2 if n < 150 else 3)

                # Concrete form-tie holes every 12px vertically
                if (y - 46) % 12 == 0 and x in (20, 25, 102, 107):
                    col = C("pavement", 0)
                # Rising desert dust stain along lower plinth (y >= 94)
                if y >= 95 and n > (103 - y) * 28:
                    col = C("soil", 2 if y < 99 else 3)
            cv.p(x, y, col)

    # Weathering cracks & rust drips on concrete wing walls
    for rx_drip, ry_drip, rlen in ((20, 47, 11), (25, 59, 14), (102, 47, 12), (107, 71, 13)):
        cv.rust_drip(rx_drip, ry_drip, rlen, seed=rx_drip)
    cv.line(17, 64, 21, 71, C("pavement", 0))
    cv.line(21, 71, 20, 77, C("pavement", 1))
    cv.line(109, 55, 105, 63, C("pavement", 0))

    # Mounted Blast-Proof Steel Plaque / Vent Louvers on concrete wings
    cv.bevel_plate(17, 78, 26, 92, C("steel", 0), C("steel", 4), C("steel", 2), C("steel", 1), rivets=True, seed=41)
    for ly in range(81, 90, 2):
        cv.hline(19, 24, ly, C("kuro", 0))
    cv.bevel_plate(101, 78, 110, 92, C("steel", 0), C("steel", 4), C("steel", 2), C("steel", 1), rivets=True, seed=43)
    # Keycard / Intercom Blast Terminal on right wing
    cv.rect(103, 81, 108, 85, C("kuro", 0))
    cv.p(104, 82, C("green", 4))
    cv.p(106, 82, C("red", 4))
    cv.hline(104, 107, 84, C("yellow", 3))
    cv.hline(103, 108, 88, C("yellow", 2))

    # 5. 45° Yellow-and-Charcoal Hazard Chevron Blast Portal Frame (x=29..98, y=41..98)
    for y in range(41, 99):
        for x in range(29, 99):
            # Chamfered top corners of portal frame
            chamfer = (x - 29) + (y - 41) < 8 or (98 - x) + (y - 41) < 8
            if chamfer:
                continue
            on_outer_trim = (
                y in (41, 42)
                or x in (29, 30, 97, 98)
                or (x - 29) + (y - 41) in (8, 9)
                or (98 - x) + (y - 41) in (8, 9)
            )
            in_cavern = 37 <= x <= 90 and y >= 49 and not (
                (x - 37) + (y - 49) < 6 or (90 - x) + (y - 49) < 6
            )
            on_inner_trim = not in_cavern and (
                (35 <= x <= 92 and y >= 47)
                and not ((x - 35) + (y - 47) < 6 or (92 - x) + (y - 47) < 6)
            )
            if on_outer_trim:
                cv.p(x, y, C("steel", 0 if (x in (29, 98) or y == 41) else 3))
            elif on_inner_trim:
                cv.p(x, y, C("steel", 0 if y == 47 or x in (35, 92) else 4))
            elif not in_cavern:
                # Crisp 45-degree yellow & charcoal hazard chevrons!
                diag = ((x + y) // 5) % 2 if x < 64 else (((127 - x) + y) // 5) % 2
                n = _hnoise(x, y, 131)
                if n > 236:
                    # Battle-chipped paint showing steel primer beneath
                    cv.p(x, y, C("steel", 3))
                elif diag == 0:
                    shade = 4 if y < 52 else (3 if n > 70 else 2)
                    cv.p(x, y, C("yellow", shade))
                else:
                    cv.p(x, y, C("kuro", 1 if n > 90 else 0))

    # Armored Status Lights embedded in upper portal corners (Red left, Amber right)
    # Left status lamp housing
    cv.box(32, 49, 38, 55, C("steel", 0), C("red", 2))
    cv.rect(34, 51, 36, 53, C("red", 4))
    cv.p(34, 51, C("orange", 5))
    # Right status lamp housing
    cv.box(89, 49, 95, 55, C("steel", 0), C("orange", 2))
    cv.rect(91, 51, 93, 53, C("yellow", 4))
    cv.p(91, 51, C("yellow", 5))

    # 6. Deep Shadowed Blast Vestibule Cavern (x=37..90, y=49..97)
    for y in range(49, 98):
        for x in range(37, 91):
            if (x - 37) + (y - 49) < 6 or (90 - x) + (y - 49) < 6:
                continue
            d_center = math.hypot(x - 63.5, y - 72.0)
            if d_center > 28.0:
                cv.p(x, y, C("ink", 0))
            else:
                cv.p(x, y, C("kuro", 0 if (x + y) % 3 else 1))
    # Heavy circular steel blast-door pocket ring recessed in cavern wall
    for y in range(49, 97):
        for x in range(37, 91):
            if (x - 37) + (y - 49) < 6 or (90 - x) + (y - 49) < 6:
                continue
            r = math.hypot(x - 63.5, y - 72.0)
            if 24.5 <= r <= 27.2:
                cv.p(x, y, C("steel", 1 if x > 64 or y > 72 else 2))

    # 7. Iconic Giant 12-Tooth Geared Steel Blast Door (center=(63.5, 72.0), outer R=24.2)
    cx_door, cy_door = 63.5, 72.0
    for y in range(47, 97):
        for x in range(38, 90):
            dx = x - cx_door
            dy = y - cy_door
            r = math.hypot(dx, dy)
            if r > 24.4:
                continue
            ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
            # 12 radial gear teeth spaced every 30 degrees (centered at 0, 30, 60, ...)
            sector = ((ang + 15.0) % 30.0) - 15.0  # [-15, +15)
            # Tapered trapezoidal gear tooth profile: wider at root (r=19.5), narrower at tip (r=24.0)
            half_tooth_deg = 8.4 - max(0.0, (r - 19.2)) * 0.55
            in_tooth = abs(sector) <= half_tooth_deg

            if r > 19.6 and not in_tooth:
                continue

            # Determine material & 3D directional lighting from top-left (-0.65, -0.75)
            light = (-0.65 * dx - 0.75 * dy) / max(1.0, r)
            if r > 23.1 or (r > 19.6 and abs(abs(sector) - half_tooth_deg) < 1.35):
                # Crisp steel[0] gear tooth contour
                col = C("steel", 0)
            elif r > 19.6:
                # Gear tooth beveled metal face
                if sector < -2.5 and dy < 6:
                    col = C("steel", 5)
                elif light > 0.25:
                    col = C("steel", 5 if r < 22.0 else 6)
                elif light > -0.15:
                    col = C("steel", 3)
                else:
                    col = C("steel", 1)
            elif 18.4 <= r <= 19.6:
                # Outer machined collar groove
                col = C("steel", 0 if light < 0 else 2)
            elif 15.2 <= r < 18.4:
                # Raised heavy riveted rim flange
                if light > 0.35:
                    col = C("steel", 5)
                elif light > -0.1:
                    col = C("steel", 4)
                elif light > -0.45:
                    col = C("steel", 2)
                else:
                    col = C("steel", 1)
            elif 14.0 <= r < 15.2:
                # Deep inner dish step shadow / highlight
                col = C("steel", 1 if light > -0.1 else 0)
            else:
                # Inner recessed blast door dish (brushed gunmetal steel)
                n = _hnoise(x, y, 157)
                if abs(dy) <= 3.6:
                    # Horizontal Vault emblem bar across center behind '07'
                    if abs(dy) > 2.6:
                        col = C("rooftile", 1)
                    else:
                        col = C("rooftile", 3 if dx > 4 else 4)
                elif 10.6 <= r <= 11.6:
                    col = C("steel", 3 if light < 0 else 1)
                else:
                    base = 3 if light > 0.22 else (2 if light > -0.3 else 1)
                    if n > 220 and base < 4:
                        base += 1
                    col = C("steel", base)
            cv.p(x, y, col)

    # 12 Brass/Steel Bolt Rivets around the blast door rim (r = 16.8)
    for k in range(12):
        rad = math.radians(k * 30.0 + 15.0)
        rx = int(round(cx_door + 16.8 * math.cos(rad)))
        ry = int(round(cy_door + 16.8 * math.sin(rad)))
        cv.p(rx, ry, C("yellow", 4 if k in (5, 6, 7, 8) else 2))
        cv.p(rx + 1, ry + 1, C("steel", 0))

    # Subtle rust streaks on lower gear teeth
    cv.rust_drip(58, 86, 6, seed=201)
    cv.rust_drip(70, 85, 7, seed=202)

    # 8. Massive Twin Hydraulic Locking Rams & Hinges Engaging the Blast Door (y=68..76)
    # Left hydraulic ram assembly (x=31..48, y=68..76)
    cv.bevel_plate(30, 67, 39, 77, C("steel", 0), C("steel", 4), C("steel", 2), C("steel", 1), rivets=True, seed=61)
    # Chrome hydraulic piston rod + brass collar
    cv.rect(40, 70, 47, 74, C("coolwhite", 3))
    cv.hline(40, 47, 70, C("steel", 0))
    cv.hline(40, 47, 71, C("coolwhite", 5))
    cv.hline(40, 47, 74, C("steel", 0))
    cv.vline(40, 69, 75, C("yellow", 3))
    cv.vline(47, 69, 75, C("rooftile", 4))

    # Right hydraulic ram assembly (x=79..97, y=68..76)
    cv.bevel_plate(88, 67, 97, 77, C("steel", 0), C("steel", 4), C("steel", 2), C("steel", 1), rivets=True, seed=62)
    cv.rect(80, 70, 87, 74, C("coolwhite", 3))
    cv.hline(80, 87, 70, C("steel", 0))
    cv.hline(80, 87, 71, C("coolwhite", 5))
    cv.hline(80, 87, 74, C("steel", 0))
    cv.vline(87, 69, 75, C("yellow", 3))
    cv.vline(80, 69, 75, C("rooftile", 4))

    # 9. Crisp Stenciled Yellow '07' (9x11 pixel numerals each!) on Blast Door Center
    # '0' at x=54..62, y=67..77; '7' at x=65..73, y=67..77
    for glyph_ch, gx0, gy0 in (("0", 54, 67), ("7", 65, 67)):
        rows = STENCIL_GLYPHS_9X11[glyph_ch]
        # 1px dark drop-shadow pass for crisp legibility at 1x
        for ry_i, row_str in enumerate(rows):
            for rx_i, ch in enumerate(row_str):
                if ch == "#":
                    cv.p(gx0 + rx_i + 1, gy0 + ry_i + 1, C("kuro", 0))
        # Crisp Vault yellow paint pass with top sunlit highlight & slight wear
        for ry_i, row_str in enumerate(rows):
            for rx_i, ch in enumerate(row_str):
                if ch == "#":
                    px_x, px_y = gx0 + rx_i, gy0 + ry_i
                    top_edge = ry_i == 0 or rows[ry_i - 1][rx_i] != "#"
                    if (px_x + px_y) == 139:
                        # Single tiny chip for authentic wasteland grit without hurting legibility
                        cv.p(px_x, px_y, C("yellow", 2))
                    elif top_edge or ry_i < 3:
                        cv.p(px_x, px_y, C("yellow", 5))
                    elif ry_i < 8:
                        cv.p(px_x, px_y, C("yellow", 4))
                    else:
                        cv.p(px_x, px_y, C("yellow", 3))

    # 10. Centered Heavy Steel Threshold Ramp (dx=3..4 -> x=48..79, y=95..109) & Crash Bollards
    for y in range(95, 110):
        flare = (y - 95) // 3
        lx = 46 - flare
        rx = 81 + flare
        for x in range(lx, rx + 1):
            if y == 95 or x == lx or x == rx or y == 109:
                col = C("steel", 0)
            elif y >= 106:
                # Yellow/black caution toe-plate at front edge of ramp
                stripe = ((x - lx) // 4) % 2
                col = C("yellow", 3 if y == 106 else 2) if stripe == 0 else C("kuro", 1)
            elif x in (lx + 1, lx + 2, rx - 2, rx - 1):
                # Raised steel curb guide rails along ramp sides
                col = C("steel", 5 if x < 64 else 3)
            else:
                # Diamond-tread steel deck plates + center expansion seam
                if x in (63, 64):
                    col = C("steel", 1)
                elif (x + y) % 4 == 0 and x % 2 == 0:
                    col = C("steel", 4)
                else:
                    col = C("steel", 2 if y < 99 else 3)
            cv.p(x, y, col)

    # Flanking Heavy Yellow/Rust Crash Bollards (left x=38..42, right x=85..89, y=94..105)
    for bx in (38, 85):
        cv.fill_ellipse(bx + 2, 105, 4, 2, C("asphalt", 0))
        for y in range(94, 105):
            for x in range(bx, bx + 5):
                if x in (bx, bx + 4) or y in (94, 104):
                    c = C("kuro", 0)
                elif y in (95, 96):
                    c = C("yellow", 5 if x == bx + 1 else 4)
                elif y in (98, 99, 102):
                    c = C("kuro", 1 if x > bx + 1 else 2)
                else:
                    c = C("yellow", 4 if x == bx + 1 else (3 if x == bx + 2 else 2))
                cv.p(x, y, c)

    return cv.to_image()


# ==============================================================================
# 2. wl-w12-container-shanty-2f.png (7x7 tiles = 112x112 px)
#    Two-Story Stacked Shipping-Container Survivor Dwelling + Solar Roof & Stairs
# ==============================================================================


def _draw_iso_corner_casting(cv: Canvas, x0: int, y0: int) -> None:
    """Draw authentic 5x5 ISO shipping-container steel corner casting with twist-lock holes."""
    cv.box(x0, y0, x0 + 4, y0 + 4, C("steel", 0), C("coolwhite", 2))
    cv.hline(x0 + 1, x0 + 3, y0 + 1, C("coolwhite", 4))
    cv.p(x0 + 2, y0 + 2, C("kuro", 0))
    cv.p(x0 + 3, y0 + 3, C("steel", 2))


def _draw_solar_panel_rack(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw a tilted 3/4 dark-blue photovoltaic solar panel array on steel struts."""
    # Shadow cast onto oxide-red container roof deck
    cv.rect(x0 + 2, y1 - 1, x1 + 2, y1 + 2, C("brick", 0))
    # Rear elevated steel mounting legs
    for lx in (x0 + 3, (x0 + x1) // 2, x1 - 3):
        cv.vline(lx, y0 - 2, y0 + 1, C("steel", 1))
        cv.p(lx - 1, y0 - 1, C("steel", 4))

    # Brushed aluminum frame bezel
    cv.box(x0, y0, x1, y1, C("navy", 0), C("navy", 1))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("coolwhite", 4))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C("coolwhite", 3))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C("steel", 3))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, C("steel", 2))

    # Silicon wafer grid cells + silver busbars + diagonal sky reflection
    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            cell_v = (x - ix0) % 5 == 4
            cell_h = (y - iy0) % 4 == 3
            diag_glint = -2 <= ((x - ix0) + (y - iy0) - 11) <= 0
            diag_soft = 1 <= ((x - ix0) + (y - iy0) - 11) <= 3
            if cell_v and cell_h:
                c = C("coolwhite", 5)
            elif cell_v or cell_h:
                c = C("blue", 4 if diag_glint else 3)
            elif diag_glint:
                c = C("blue", 5)
            elif diag_soft:
                c = C("blue", 3)
            else:
                c = C("navy", 2 if (x + y) % 3 == 0 else 1)
            cv.p(x, y, c)


def _draw_survivor_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    shutter_side: str = "left",
    planter: bool = False,
) -> None:
    """Torch-cut container window with warm amber interior, mullion & plywood shutter."""
    # Angle-iron welded frame + drop shadow
    cv.rect(x0, y1 + 1, x1 + 1, y1 + 2, C("kuro", 0))
    cv.box(x0, y0, x1, y1, C("steel", 0), C("orange", 2))
    cv.box(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("steel", 3), C("orange", 3))

    # Warm glowing interior gradient (brighter yellow lamp top-center, warm amber shelf below)
    cx = (x0 + x1) // 2
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            d = math.hypot((x - cx) * 0.75, y - (y0 + 4))
            if y >= y1 - 3 and abs(x - cx) > 2:
                # Interior bottle/plant silhouette on sill
                c = C("wood", 1) if (x % 4 == 0) else C("orange", 2)
            elif d < 3.6:
                c = C("yellow", 5)
            elif d < 6.8:
                c = C("yellow", 4)
            elif y < (y0 + y1) // 2 + 1:
                c = C("orange", 4)
            else:
                c = C("orange", 3)
            cv.p(x, y, c)

    # Interior iron security bars / cross mullion
    cv.vline(cx, y0 + 2, y1 - 2, C("wood", 0))
    cv.hline(x0 + 2, x1 - 2, (y0 + y1) // 2, C("wood", 1))

    # Hinged patched plywood shutter (wood/cedar planks + iron strap hinges)
    sw = max(6, (x1 - x0) // 2 - 1)
    sx0 = x0 - sw + 1 if shutter_side == "left" else x1
    sx1 = sx0 + sw - 1
    cv.rect(sx0 + 1, y0 + 2, sx1 + 1, y1 + 1, C("kuro", 0))
    for y in range(y0 + 1, y1):
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y in (y0 + 1, y1 - 1):
                c = C("wood", 0)
            elif (x - sx0) % 3 == 0:
                c = C("wood", 2)
            else:
                c = C("cedar", 4 if y < (y0 + y1) // 2 else 3)
            cv.p(x, y, c)
    # Iron hinge straps
    for hy in (y0 + 3, y1 - 3):
        cv.hline(sx0 + 1, sx1 - 1, hy, C("steel", 2))
        cv.p(sx0 + 2, hy, C("steel", 5))

    if planter:
        # Salvaged ammo-box window herb planter
        cv.box(x0 + 1, y1, x1 - 1, y1 + 4, C("wood", 0), C("rooftile", 2))
        cv.hline(x0 + 2, x1 - 2, y1 + 1, C("rooftile", 4))
        for gx in range(x0 + 2, x1 - 1):
            gh = 2 if (gx % 3 == 0) else 1
            for gy in range(y1 - gh, y1 + 1):
                cv.p(gx, gy, C("foliage", 5 if gy == y1 - gh else 3))


def draw_container_shanty_2f() -> Image.Image:
    w, h = 112, 112
    cv = Canvas(w, h)

    # 1. Grounded Contact Shadows under 1F container, entry porch & exterior staircase
    cv.contact_shadow(4, 97, 92, 108, C("asphalt", 0), C("pavement", 0))
    cv.contact_shadow(38, 103, 73, 110, C("asphalt", 0), C("asphalt", 1))
    cv.contact_shadow(80, 98, 109, 108, C("asphalt", 0), C("pavement", 0))

    # Concrete foundation blocks lifting the 1F container off damp wasteland dirt
    for fx in (8, 34, 74, 83):
        cv.box(fx, 101, fx + 6, 105, C("concrete", 0), C("concrete", 3))
        cv.hline(fx + 1, fx + 5, 102, C("concrete", 5))

    # 2. 1F Weathered Cobalt-Blue 20ft Shipping Container (x=6..88, y=58..103)
    # Exposed right-side 1F 3/4 roof deck (x=76..88, y=51..59) where 2F container shifts left
    for y in range(51, 59):
        for x in range(75, 89):
            if y == 51 or x == 88:
                col = C("navy", 0)
            elif x == 87:
                col = C("blue", 4)
            else:
                rib = (x - 75) % 4
                col = C("blue", 4 if rib == 0 else (3 if rib in (1, 2) else 2))
                if _hnoise(x, y, 211) > 205:
                    col = C("rooftile", 3)
            cv.p(x, y, col)

    # 1F Container Front Wall with Authentic Vertical Corrugated Steel Ribs (y=58..103)
    for y in range(58, 104):
        for x in range(6, 89):
            n = _hnoise(x, y, 223)
            if x in (6, 88) or y in (58, 103):
                col = C("navy", 0)
            elif y in (59, 60):
                # Deep overhang cast shadow from cantilevered 2F oxide-red container
                col = C("navy", 0 if x < 79 else 2)
            elif y == 61 and x < 79:
                col = C("blue", 1)
            elif y in (101, 102):
                # Heavy bottom ISO side rail I-beam
                col = C("blue", 2 if y == 101 else 1)
            elif x in (7, 8, 86, 87):
                # Corner square steel tubular posts
                col = C("blue", 4 if x in (7, 8) else 2)
            else:
                # 4px vertical corrugated container steel wave profile
                rib = (x - 9) % 4
                if rib == 0:
                    col = C("blue", 4 if y < 84 else 3)
                elif rib == 1:
                    col = C("blue", 3)
                elif rib == 2:
                    col = C("blue", 2)
                else:
                    col = C("navy", 1)

                # Oxide rust patches & scrapes eating into blue paint
                rust_patch = (
                    (10 <= x <= 18 and 91 <= y <= 100 and n > 95)
                    or (67 <= x <= 76 and 87 <= y <= 99 and n > 105)
                    or (35 <= x <= 41 and 63 <= y <= 71 and n > 120)
                )
                if rust_patch:
                    col = C("rooftile", 3 if n > 175 else 2) if rib < 2 else C("brick", 1)
                elif y >= 98 and n > 155:
                    col = C("soil", 2)
            cv.p(x, y, col)

    # Faded White Shipping Container Stencil ID on left 1F upper bay (x=11..23, y=64..68)
    for sx in (11, 12, 14, 15, 18, 20, 21, 23):
        cv.vline(sx, 64, 67, C("coolwhite", 4))
    cv.hline(18, 21, 66, C("coolwhite", 3))

    # 1F ISO Corner Castings
    _draw_iso_corner_casting(cv, 6, 99)
    _draw_iso_corner_casting(cv, 84, 99)
    _draw_iso_corner_casting(cv, 84, 57)

    # 1F Left Survivor Window with Plywood Shutter & Herb Planter (x=15..34, y=72..88)
    _draw_survivor_window(cv, 15, 72, 34, 88, shutter_side="left", planter=True)

    # 1F Right Barred Porthole / Security Window (x=72..83, y=73..86)
    cv.box(72, 73, 83, 86, C("steel", 0), C("orange", 2))
    cv.box(73, 74, 82, 85, C("steel", 3), C("yellow", 4))
    cv.rect(75, 79, 80, 84, C("orange", 3))
    for bx in (75, 78, 80):
        cv.vline(bx, 74, 85, C("steel", 1))
    cv.hline(73, 82, 79, C("steel", 2))

    # 1F Centered Heavy Survivor Steel Door (dx=3 -> centered in x=40..71: frame x=43..68, y=69..103)
    cv.box(43, 69, 68, 103, C("steel", 0), C("steel", 2))
    cv.hline(44, 67, 70, C("steel", 4))
    cv.vline(44, 70, 102, C("steel", 4))
    cv.vline(67, 70, 102, C("steel", 1))
    # Double reinforced container doors with central gasket & locking bars
    cv.rect(45, 71, 55, 102, C("steel", 3))
    cv.rect(56, 71, 66, 102, C("steel", 2))
    cv.vline(55, 71, 102, C("kuro", 0))
    # Welded diagonal scrap-armor plate & yellow caution stripe across lower door
    cv.bevel_plate(46, 86, 54, 96, C("steel", 0), C("rooftile", 4), C("rooftile", 3), C("brick", 1), rivets=True, seed=91)
    for y_caut in range(98, 101):
        for x_caut in range(46, 66):
            if x_caut == 55:
                continue
            stripe = ((x_caut + y_caut) // 3) % 2
            cv.p(x_caut, y_caut, C("yellow", 3) if stripe == 0 else C("kuro", 1))
    # Warm interior light slit & armored vision slot on right leaf (x=58..64, y=75..79)
    cv.box(58, 75, 64, 79, C("steel", 0), C("yellow", 4))
    cv.hline(59, 63, 76, C("yellow", 5))
    cv.p(61, 77, C("steel", 1))
    # Vertical container cam-lock rods & brass latch handles
    for lx in (52, 58):
        cv.vline(lx, 71, 101, C("steel", 5))
        cv.vline(lx + 1, 71, 101, C("steel", 0))
        cv.rect(lx - 1, 84, lx + 1, 87, C("yellow", 3))

    # Overhead Caged Bulkhead Porch Light above 1F Door (x=53..58, y=63..68)
    cv.box(53, 63, 58, 68, C("steel", 0), C("yellow", 5))
    cv.hline(54, 57, 67, C("orange", 4))
    cv.p(52, 65, C("orange", 3))
    cv.p(59, 65, C("orange", 3))

    # Festive Warm String Lights draped under 2F Container Overhang (x=9..78, y=61..65)
    for x in range(9, 78):
        sag = int(round(2.2 * abs(math.sin((x - 9) * 0.14))))
        wy = 61 + sag
        cv.p(x, wy, C("kuro", 0))
        if (x - 11) % 8 == 0:
            bulb_col = C("yellow", 5) if ((x // 8) % 3 != 1) else C("orange", 5)
            cv.p(x, wy + 1, bulb_col)
            cv.p_if_opaque(x, wy + 2, C("orange", 4))

    # Centered Entry Porch Step & Scrap-Timber Welcome Deck (x=40..71, y=103..109)
    cv.box(40, 103, 71, 109, C("wood", 0), C("wood", 3))
    cv.hline(41, 70, 104, C("cedar", 4))
    for px_plank in range(44, 70, 5):
        cv.vline(px_plank, 104, 108, C("wood", 1))
    cv.hline(41, 70, 108, C("wood", 1))

    # 3. 2F Offset Oxide-Red Shipping Container (x=3..79, y=5..59)
    # 3a. Clear 3/4 Corrugated Container Roof Deck (y=5..35 -> ~31% top depth!)
    for y in range(5, 36):
        for x in range(3, 80):
            n = _hnoise(x, y, 251)
            if y == 5 or x in (3, 79):
                col = C("brick", 0)
            elif y in (6, 7):
                # Rear top structural steel rail (sunlit)
                col = C("brick", 5 if n > 90 else 4)
            elif y in (34, 35):
                # Front roof eave rail
                col = C("brick", 6 if y == 34 and n > 140 else (5 if y == 34 else 1))
            elif x in (4, 5, 77, 78):
                col = C("brick", 4 if x < 10 else 2)
            else:
                # Transverse corrugated roof ribs running front-to-back (4px pitch)
                rib = (x - 6) % 4
                if rib == 0:
                    col = C("aka", 5 if y < 22 else 4)
                elif rib in (1, 2):
                    col = C("brick", 4 if n > 110 else 3)
                else:
                    col = C("brick", 2)
                # Sun-bleached & rusted roof pockets
                if n > 232:
                    col = C("rooftile", 4)
                elif n < 22:
                    col = C("brick", 1)
            cv.p(x, y, col)

    # 2F Roof ISO Corner Castings (all 4 corners of the 3/4 roof plane!)
    _draw_iso_corner_casting(cv, 3, 5)
    _draw_iso_corner_casting(cv, 75, 5)
    _draw_iso_corner_casting(cv, 3, 32)
    _draw_iso_corner_casting(cv, 75, 32)

    # 3b. Twin Tilted Dark-Blue Photovoltaic Solar Panel Racks on 2F Roof (x=9..33 & x=36..60)
    _draw_solar_panel_rack(cv, 9, 9, 33, 28)
    _draw_solar_panel_rack(cv, 36, 9, 60, 28)
    # Orange power conduit cable linking solar panels to 2F junction box
    cv.hline(34, 35, 19, C("orange", 4))
    cv.hline(61, 64, 24, C("orange", 3))
    cv.vline(64, 24, 34, C("orange", 3))

    # 3c. Salvaged Rooftop HVAC Unit & Blue Rainwater Drum on right side of 2F Roof (x=62..76)
    # HVAC Condenser Unit (x=62..74, y=9..21)
    cv.rect(64, 20, 76, 22, C("brick", 0))
    cv.bevel_plate(62, 9, 74, 20, C("steel", 0), C("coolwhite", 4), C("steel", 4), C("steel", 2), rivets=False, seed=277)
    cv.fill_ellipse(68.0, 14.5, 3.8, 3.2, C("kuro", 0))
    cv.p(68, 14, C("steel", 4))
    cv.p(66, 13, C("steel", 3))
    cv.p(70, 16, C("steel", 3))
    cv.p(72, 11, C("green", 4))

    # Blue Plastic Rainwater Barrel (x=64..73, y=22..32)
    cv.fill_ellipse(70, 31, 5, 2, C("brick", 0))
    for y in range(23, 32):
        for x in range(64, 73):
            if x in (64, 72) or y == 31:
                c = C("blue", 0)
            elif y == 27:
                c = C("navy", 1)
            elif x <= 66:
                c = C("blue", 4)
            elif x <= 69:
                c = C("blue", 3)
            else:
                c = C("blue", 2)
            cv.p(x, y, c)
    cv.fill_ellipse(68.5, 23.0, 4.2, 1.8, C("teal", 4))
    cv.fill_ellipse(68.5, 23.0, 2.6, 1.0, C("glass", 5))
    # Brass gravity water pipe into 2F ceiling
    cv.vline(63, 28, 34, C("yellow", 3))

    # 3d. 2F Oxide-Red Corrugated Front Wall (y=36..59)
    for y in range(36, 60):
        for x in range(3, 80):
            n = _hnoise(x, y, 283)
            if x in (3, 79) or y == 59:
                col = C("brick", 0)
            elif y == 36:
                col = C("brick", 1)
            elif y in (57, 58):
                # Heavy bottom ISO girder rail of 2F container
                col = C("brick", 2 if y == 57 else 1)
            elif x in (4, 5, 77, 78):
                col = C("red", 3 if x < 10 else 1)
            else:
                rib = (x - 6) % 4
                if rib == 0:
                    col = C("red", 4 if y < 49 else 3)
                elif rib == 1:
                    col = C("brick", 4)
                elif rib == 2:
                    col = C("brick", 3)
                else:
                    col = C("brick", 1)
                if n > 228:
                    col = C("rooftile", 4)
                elif n < 25:
                    col = C("rooftile", 1)
            cv.p(x, y, col)

    _draw_iso_corner_casting(cv, 3, 55)
    _draw_iso_corner_casting(cv, 75, 55)

    # Riveted galvanized scrap patch plate on center of 2F wall (x=31..39, y=42..51)
    cv.bevel_plate(31, 42, 39, 51, C("steel", 0), C("steel", 5), C("steel", 3), C("steel", 2), rivets=True, seed=293)
    cv.rust_drip(33, 52, 6, seed=295)
    cv.rust_drip(37, 52, 5, seed=296)

    # Two Warm-Lit 2F Survivor Windows (left x=12..27, y=41..53; center-right x=43..59, y=41..53)
    _draw_survivor_window(cv, 12, 41, 27, 53, shutter_side="left", planter=False)
    _draw_survivor_window(cv, 43, 41, 59, 53, shutter_side="right", planter=False)

    # 2F Side-Access Steel Doorway opening onto Upper Stair Landing (x=68..76, y=39..57)
    cv.box(68, 39, 76, 57, C("steel", 0), C("steel", 2))
    cv.hline(69, 75, 40, C("steel", 4))
    cv.box(70, 42, 74, 47, C("steel", 0), C("yellow", 4))
    cv.p(71, 43, C("yellow", 5))
    cv.p(70, 50, C("yellow", 3))

    # 4. Exterior Steel Staircase + 2F Grated Landing + Safety Handrail (x=79..108, y=45..105)
    # Structural H-beam vertical steel columns + concrete footings
    for post_x in (81, 102):
        cv.box(post_x - 1, 101, post_x + 3, 105, C("concrete", 0), C("concrete", 3))
        cv.vline(post_x, 57, 101, C("steel", 0))
        cv.vline(post_x + 1, 57, 101, C("steel", 3))
        cv.vline(post_x + 2, 57, 101, C("kuro", 1))
    # Diagonal steel cross-brace under upper landing
    cv.line(83, 60, 101, 78, C("steel", 2))
    cv.line(83, 78, 101, 60, C("steel", 1))

    # Salvaged Wooden Supply Crates & Spare Tire tucked neatly under stairs (x=84..98, y=89..103)
    cv.bevel_plate(84, 91, 93, 102, C("wood", 0), C("cedar", 4), C("wood", 4), C("wood", 2), rivets=False, seed=311)
    cv.line(85, 92, 92, 101, C("wood", 2))
    cv.fill_ellipse(97.0, 99.0, 4.2, 3.8, C("tarmac", 0))
    cv.fill_ellipse(97.0, 99.0, 3.0, 2.6, C("tarmac", 2))
    cv.fill_ellipse(97.0, 99.0, 1.4, 1.2, C("steel", 3))

    # 2F Steel Grating Landing Deck (x=78..104, y=54..59)
    cv.box(78, 54, 104, 59, C("steel", 0), C("steel", 2))
    cv.hline(79, 103, 55, C("steel", 4))
    for gx in range(80, 103, 3):
        cv.p(gx, 56, C("kuro", 0))
        cv.p(gx + 1, 57, C("steel", 3))
    # Yellow caution toe-board on landing
    cv.hline(79, 103, 53, C("yellow", 3))

    # 2F Landing Safety Handrail (x=79..104, y=45..53)
    for post_rx in (80, 88, 96, 103):
        cv.vline(post_rx, 45, 53, C("steel", 1))
        cv.vline(post_rx - 1 if post_rx == 103 else post_rx + 1, 46, 53, C("steel", 3))
    cv.hline(80, 103, 45, C("yellow", 4))
    cv.hline(80, 103, 46, C("steel", 0))
    cv.hline(80, 103, 49, C("steel", 3))

    # Descending Steel Stair Flight (10 crisp horizontal treads from (x=89, y=60) down to (x=99, y=102))
    # Rear & front diagonal stringers
    cv.line(87, 59, 98, 103, C("steel", 0))
    cv.line(88, 59, 99, 103, C("steel", 2))
    for step_i in range(10):
        sy = 61 + step_i * 4
        sx = 88 + step_i
        tx1 = min(107, sx + 9)
        # Step riser shadow + sunlit diamond-plate tread
        cv.hline(sx, tx1, sy + 2, C("kuro", 0))
        cv.hline(sx, tx1, sy + 1, C("steel", 2))
        cv.hline(sx, tx1, sy, C("steel", 5 if step_i % 2 == 0 else 4))
        cv.p(sx, sy, C("yellow", 3))
        cv.p(tx1, sy + 1, C("steel", 0))

    # Sloped Outer Staircase Handrail + Balusters
    for bal_i in range(0, 10, 2):
        bx = min(107, 96 + bal_i)
        by = 61 + bal_i * 4
        cv.vline(bx, by - 8, by, C("steel", 1))
    cv.line(96, 52, 107, 94, C("yellow", 4))
    cv.line(96, 53, 107, 95, C("steel", 0))
    cv.line(96, 56, 107, 98, C("steel", 3))

    return cv.to_image()


# ==============================================================================
# 3. wl-w12-scrap-saloon-bar.png (7x6 tiles = 112x96 px)
#    Wasteland Survivor Scrap-Metal & Timber Saloon with Glowing Pink Neon 'BAR'
# ==============================================================================


def _draw_saloon_neon_sign_plate(
    cv: Canvas, ox: int, oy: int, mode: str = "pictogram"
) -> None:
    """Draw the 3x1-tile (48x16px) Wasteland Saloon neon sign box at slot (ox, oy).

    Frame occupies (ox+1 .. ox+46, oy+2 .. oy+15), leaving oy+0..1 transparent so
    rooftop row ry=0 stays non-fully-opaque (`upper` + passable) in `bake_wave12_all.py`.
      - mode="pictogram": Zero letters! Glowing Cyan/Pink Cocktail Chalice +
        Electric Yellow-White Lightning Bolt + Neon Foaming Saloon Mug.
      - mode="en": Modular English overlay plate with glowing Hot-Pink 'BAR' neon tubes.
    """
    # Welded iron sign backing frame (ox+1..ox+46, oy+2..oy+15 -> 46x14 px)
    cv.box(ox + 1, oy + 2, ox + 46, oy + 15, C("kuro", 0), C("ink", 0))
    cv.box(ox + 2, oy + 3, ox + 45, oy + 14, C("steel", 2))
    cv.hline(ox + 2, ox + 44, oy + 3, C("steel", 4))

    # Horizontal metal cage mesh lines inside backing rack (ox+3..ox+44)
    for gy in (oy + 6, oy + 9, oy + 12):
        cv.hline(ox + 3, ox + 44, gy, C("kuro", 1))

    # Cyan/Teal Accent Neon Corner Brackets framing the dark sign board
    for cx0, cx1 in ((ox + 3, ox + 6), (ox + 41, ox + 44)):
        cv.hline(cx0, cx1, oy + 4, C("teal", 4))
        cv.hline(cx0, cx1, oy + 13, C("teal", 4))
    cv.vline(ox + 3, oy + 4, oy + 6, C("glass", 6))
    cv.vline(ox + 3, oy + 11, oy + 13, C("teal", 4))
    cv.vline(ox + 44, oy + 4, oy + 6, C("glass", 6))
    cv.vline(ox + 44, oy + 11, oy + 13, C("teal", 4))

    if mode == "pictogram":
        # 1. Left (ox+7..ox+16, oy+4..oy+13): Glowing Cyan & Hot-Pink Cocktail Chalice
        for hy in range(oy + 5, oy + 13):
            half_w = max(1.2, float((oy + 9) - hy) + 1.0) if hy <= oy + 9 else 1.2
            for hx in range(ox + 7, ox + 17):
                if abs(hx - (ox + 11.0)) <= half_w:
                    cv.p(hx, hy, C("teal", 1) if hy <= oy + 8 else C("pink", 1))
        # Crisp V-shaped neon cyan chalice rim & bowl
        cv.hline(ox + 7, ox + 15, oy + 5, C("glass", 6))
        cv.line(ox + 7, oy + 5, ox + 11, oy + 9, C("teal", 5))
        cv.line(ox + 15, oy + 5, ox + 11, oy + 9, C("teal", 4))
        # Hot-pink glowing cocktail fill + green olive on golden pick
        cv.hline(ox + 9, ox + 13, oy + 7, C("pink", 4))
        cv.p(ox + 11, oy + 7, C("pink", 5))
        cv.line(ox + 13, oy + 4, ox + 11, oy + 6, C("yellow", 5))
        cv.p(ox + 12, oy + 5, C("green", 5))
        # Glowing pink stem & chalice foot
        cv.vline(ox + 11, oy + 9, oy + 12, C("pink", 5))
        cv.hline(ox + 9, ox + 13, oy + 13, C("pink", 4))
        cv.hline(ox + 10, ox + 12, oy + 13, C("white", 6))

        # 2. Center (ox+19..ox+25, oy+4..oy+13): Blazing Electric Lightning Bolt
        bolt_pts = [
            (23, 4, "white", 6),
            (24, 4, "yellow", 5),
            (22, 5, "white", 6),
            (23, 5, "yellow", 5),
            (21, 6, "yellow", 5),
            (22, 6, "orange", 4),
            (20, 7, "white", 6),
            (21, 7, "yellow", 5),
            (20, 8, "yellow", 5),
            (21, 8, "white", 6),
            (22, 8, "white", 6),
            (23, 8, "yellow", 5),
            (24, 8, "orange", 4),
            (22, 9, "yellow", 5),
            (23, 9, "white", 6),
            (21, 10, "white", 6),
            (22, 10, "yellow", 5),
            (20, 11, "yellow", 5),
            (21, 11, "orange", 4),
            (19, 12, "white", 6),
            (20, 12, "yellow", 5),
            (19, 13, "yellow", 5),
        ]
        # Warm electric amber halo around lightning bolt
        for bx, by, _, _ in bolt_pts:
            for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                hx, hy = ox + bx + ddx, oy + by + ddy
                if ox + 5 <= hx <= ox + 42 and oy + 4 <= hy <= oy + 13:
                    cv.p(hx, hy, C("orange", 2))
        for bx, by, bramp, bidx in bolt_pts:
            cv.p(ox + bx, oy + by, C(bramp, bidx))

        # 3. Right (ox+28..ox+40, oy+4..oy+13): Glowing Neon Foaming Saloon Mug
        for hy in range(oy + 5, oy + 14):
            for hx in range(ox + 28, ox + 40):
                cv.p(hx, hy, C("pink", 1))
        # Billowing snowy foam head overflowing mug rim (oy+4..oy+6)
        cv.hline(ox + 30, ox + 35, oy + 4, C("white", 6))
        cv.hline(ox + 29, ox + 36, oy + 5, C("white", 6))
        cv.hline(ox + 29, ox + 36, oy + 6, C("coolwhite", 5))
        cv.p(ox + 31, oy + 5, C("coolwhite", 4))
        cv.p(ox + 30, oy + 7, C("white", 6))  # froth drip over rim
        # Neon hot-pink tankard walls + glowing golden-amber brew interior (oy+7..oy+12)
        cv.box(ox + 29, oy + 7, ox + 36, oy + 13, C("pink", 5), C("orange", 4))
        cv.vline(ox + 31, oy + 7, oy + 12, C("yellow", 5))
        cv.vline(ox + 32, oy + 8, oy + 11, C("white", 6))
        cv.vline(ox + 34, oy + 7, oy + 12, C("pink", 3))
        cv.hline(ox + 30, ox + 35, oy + 13, C("white", 6))
        # Glowing cyan neon mug handle on right (ox+37..ox+39, oy+8..oy+11)
        cv.hline(ox + 37, ox + 38, oy + 8, C("glass", 6))
        cv.vline(ox + 39, oy + 8, oy + 11, C("teal", 5))
        cv.hline(ox + 37, ox + 38, oy + 11, C("teal", 4))

    elif mode == "en":
        # Centered 8x10 Hot-Pink/Magenta 'BAR' Neon Tube Letters:
        # 'B' at ox+9..16, 'A' at ox+20..27, 'R' at ox+31..38, oy+4..13
        letter_specs = [("B", ox + 9, oy + 4), ("A", ox + 20, oy + 4), ("R", ox + 31, oy + 4)]
        # Pass 1: Atmospheric magenta neon halo around tube strokes
        for ch, lx0, ly0 in letter_specs:
            rows = NEON_GLYPHS_8X10[ch]
            for ry_i, row_str in enumerate(rows):
                for rx_i, sym in enumerate(row_str):
                    if sym == "#":
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                if dx == 0 and dy == 0:
                                    continue
                                hx, hy = lx0 + rx_i + dx, ly0 + ry_i + dy
                                if ox + 4 <= hx <= ox + 43 and oy + 4 <= hy <= oy + 13:
                                    cv.p(hx, hy, C("pink", 1 if abs(dx) + abs(dy) == 2 else 2))

        # Pass 2: Saturated hot-pink neon glass tube + blazing white-pink core!
        for ch, lx0, ly0 in letter_specs:
            rows = NEON_GLYPHS_8X10[ch]
            for ry_i, row_str in enumerate(rows):
                for rx_i, sym in enumerate(row_str):
                    if sym == "#":
                        px_x, px_y = lx0 + rx_i, ly0 + ry_i
                        h_core = 0 < rx_i < 7 and row_str[rx_i - 1] == "#" and row_str[rx_i + 1] == "#"
                        v_core = 0 < ry_i < 9 and rows[ry_i - 1][rx_i] == "#" and rows[ry_i + 1][rx_i] == "#"
                        if h_core or v_core or (rx_i % 2 == 0 and ry_i in (0, 4, 9)):
                            cv.p(px_x, px_y, C("white", 6) if (rx_i + ry_i) % 2 == 0 else C("pink", 5))
                        else:
                            cv.p(px_x, px_y, C("pink", 4) if ry_i < 7 else C("red", 3))
    else:
        raise ValueError(f"Unknown saloon sign mode: {mode}")


def _draw_oil_drum_table(
    cv: Canvas, cx: int, y_bot: int, drum_ramp: str = "blue", mug_color: str = "yellow"
) -> None:
    """Draw a 55-gallon rusted oil drum repurposed as an outdoor saloon cocktail table."""
    cv.fill_ellipse(cx + 1, y_bot, 6.0, 2.2, C("asphalt", 0))
    # Cylindrical oil drum body (width 10px, height 12px)
    x0, x1 = cx - 5, cx + 4
    y0 = y_bot - 12
    for y in range(y0, y_bot):
        rib = y in (y0 + 4, y0 + 8)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == y_bot - 1:
                c = C(drum_ramp, 0)
            elif rib:
                c = C(drum_ramp, 4 if x < cx else 2)
            elif x <= x0 + 2:
                c = C(drum_ramp, 4)
            elif x <= cx + 1:
                c = C(drum_ramp, 3)
            else:
                c = C(drum_ramp, 1)
            if _hnoise(x, y, 331 + cx) > 205 and x not in (x0, x1):
                c = C("rooftile", 3)
            cv.p(x, y, c)

    # Round wooden cable-spool tabletop (3/4 ellipse)
    cv.fill_ellipse(cx - 0.5, y0, 6.4, 2.6, C("wood", 0))
    cv.fill_ellipse(cx - 0.5, y0 - 0.5, 5.5, 2.0, C("cedar", 4))
    cv.hline(cx - 4, cx + 3, y0 - 1, C("cedar", 5))

    # Frothy mug + green bottle sitting on tabletop
    cv.rect(cx - 3, y0 - 4, cx - 1, y0 - 1, C(mug_color, 4))
    cv.hline(cx - 3, cx - 1, y0 - 4, C("white", 6))
    cv.vline(cx + 2, y0 - 5, y0 - 1, C("green", 4))
    cv.p(cx + 2, y0 - 5, C("yellow", 4))


def draw_scrap_saloon_bar() -> Image.Image:
    w, h = 112, 96
    cv = Canvas(w, h)

    # 1. Grounded Contact Shadows under Saloon Body, Boardwalk & Outdoor Patio Props
    cv.contact_shadow(5, 81, 106, 92, C("asphalt", 0), C("pavement", 0))
    cv.contact_shadow(38, 87, 73, 95, C("asphalt", 0), C("asphalt", 1))

    # 2. 3/4 Patched Sheet-Metal & Corrugated Tin Roof Deck (x=7..104, y=12..39 -> ~32% top depth!)
    for y in range(12, 40):
        t = (y - 12) / 27.0
        inset = int(round((1.0 - t) * 4.0))
        lx = 7 + inset
        rx = 104 - inset
        for x in range(lx, rx + 1):
            n = _hnoise(x, y, 353)
            if y == 12 or x == lx or x == rx:
                col = C("steel", 0)
            elif y == 39:
                col = C("wood", 0)
            elif y == 38:
                # Timber fascia & corrugated tin drip edge
                col = C("wood", 3 if (x % 6) else 1)
            else:
                # Overlapping patchwork sheets across the 3/4 roof deck!
                in_rust_plate_l = 22 <= x <= 44 and 15 <= y <= 28
                in_copper_patch = 63 <= x <= 82 and 24 <= y <= 35
                in_dark_tar = 45 <= x <= 62 and 14 <= y <= 23
                rib = (x - lx) % 4

                if in_rust_plate_l:
                    if x in (22, 44) or y in (15, 28):
                        col = C("brick", 0)
                    else:
                        col = C("rooftile", 4 if (rib == 0 and n > 90) else (3 if n > 80 else 2))
                elif in_copper_patch:
                    if x in (63, 82) or y in (24, 35):
                        col = C("rooftile", 1)
                    else:
                        col = C("aka", 5 if rib == 0 else (4 if n > 100 else 3))
                elif in_dark_tar:
                    col = C("tarmac", 2 if n > 120 else 1)
                else:
                    # Galvanized corrugated tin roof sheets
                    if rib == 0:
                        col = C("ibushi", 6 if y < 25 else 5)
                    elif rib in (1, 2):
                        col = C("steel", 4 if n > 110 else 3)
                    else:
                        col = C("steel", 2)
                    if n > 234:
                        col = C("rooftile", 3)

                # Horizontal sheet overlap seam at y=25
                if y == 25 and not in_copper_patch:
                    col = C("kuro", 1)
                # Rivet dots along patch borders
                if in_rust_plate_l and y in (16, 27) and x % 4 == 0:
                    col = C("steel", 5)
            cv.p(x, y, col)

    # Old rubber tire weighting down roof tin on left-front (x=23..31, y=30..36)
    cv.fill_ellipse(27.0, 33.0, 4.3, 2.6, C("tarmac", 0))
    cv.fill_ellipse(27.0, 32.8, 3.2, 1.8, C("tarmac", 2))
    cv.fill_ellipse(27.0, 32.8, 1.5, 0.9, C("rooftile", 2))

    # 3. Left Rusted Truck-Muffler Smokestack (x=13..20, y=2..23)
    cv.fill_ellipse(18.0, 22.5, 4.5, 2.0, C("kuro", 0))
    for y in range(5, 23):
        for x in range(14, 20):
            if x in (14, 19):
                c = C("brick", 0)
            elif y in (9, 16):
                # Iron clamping bands
                c = C("steel", 4 if x < 17 else 2)
            elif x == 15:
                c = C("rooftile", 4)
            elif x in (16, 17):
                c = C("rooftile", 3 if (x + y) % 3 else 2)
            else:
                c = C("brick", 1)
            # Perforated muffler heat shield holes
            if y in (11, 13, 15) and x in (16, 18):
                c = C("kuro", 0)
            cv.p(x, y, c)
    # Flared dark exhaust lip + tiny rising smoke wisps
    cv.hline(13, 20, 5, C("kuro", 1))
    cv.hline(14, 19, 4, C("steel", 3))
    for sx, sy, sc in ((16, 2, 4), (17, 3, 5), (18, 2, 3), (19, 1, 4)):
        cv.p(sx, sy, C("white", sc))

    # 4. Right Salvaged Parabolic Satellite Dish (x=85..101, y=5..26)
    # Tripod steel legs on roof
    cv.line(93, 18, 88, 25, C("steel", 1))
    cv.line(93, 18, 98, 25, C("steel", 0))
    cv.vline(93, 18, 26, C("steel", 3))
    # Tilted 3/4 elliptical dish bowl
    for y in range(5, 21):
        for x in range(85, 102):
            dx = (x - 93.0) / 7.8
            dy = (y - 12.5) / 7.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    c = C("steel", 0)
                else:
                    # Concave dish shading (lit inner right-bottom, shaded inner top-left rim)
                    light = 0.35 * dx + 0.45 * dy + 0.25
                    if _hnoise(x, y, 379) > 225:
                        c = C("rooftile", 3)
                    elif light > 0.42:
                        c = C("coolwhite", 5)
                    elif light > 0.18:
                        c = C("coolwhite", 4)
                    elif light > -0.05:
                        c = C("coolwhite", 3)
                    else:
                        c = C("coolwhite", 1)
                cv.p(x, y, c)
    # Feedhorn LNB arm + blinking red receiver tip + coax cable
    cv.line(93, 13, 88, 8, C("kuro", 1))
    cv.line(93, 16, 88, 8, C("steel", 2))
    cv.rect(87, 7, 89, 9, C("kuro", 0))
    cv.p(87, 7, C("red", 4))
    cv.p(88, 7, C("orange", 5))
    cv.line(93, 25, 84, 30, C("kuro", 0))

    # 5. Center Iron Roof Truss & Glowing Neon Saloon Pictogram Sign inside signSlot
    #    signSlot = {"dx": 2, "dy": 0, "w": 3, "h": 1} -> x=32..79, y=0..15
    # Welded iron roof truss legs & cast shadow on corrugated roof (y=16..23)
    cv.rect(34, 21, 77, 23, C("kuro", 0))
    for strut_x in (36, 55, 75):
        cv.vline(strut_x, 16, 22, C("steel", 3))
        cv.vline(strut_x + 1, 16, 22, C("steel", 1))
        cv.line(strut_x, 16, strut_x + 3, 22, C("kuro", 1))

    # Rooftop Neon Pictogram Sign (Cocktail Chalice + Lightning Bolt + Foaming Mug, zero letters!)
    _draw_saloon_neon_sign_plate(cv, ox=32, oy=0, mode="pictogram")

    # Pink/cyan neon bounce reflection across the corrugated tin roof directly in front of sign!
    for y in range(24, 36):
        for x in range(34, 79):
            if (x - 7) % 4 == 0 and _hnoise(x, y, 401) > 75:
                if 38 <= x <= 48:
                    cv.p_if_opaque(x, y, C("teal", 3 if y < 29 else 2))
                elif 51 <= x <= 59 and y < 30:
                    cv.p_if_opaque(x, y, C("yellow", 3))
                else:
                    cv.p_if_opaque(x, y, C("pink", 3 if y < 30 else 2))

    # 6. Weathered Timber, Riveted Scrap-Steel & Corrugated Tin Saloon Facade (x=8..103, y=40..88)
    for y in range(40, 89):
        for x in range(8, 104):
            n = _hnoise(x, y, 419)
            if x in (8, 103) or y == 88:
                col = C("wood", 0)
            elif x in (9, 10, 40, 41, 70, 71, 101, 102):
                # Heavy vertical scarred timber structural posts
                col = C("wood", 4 if x in (9, 40, 70, 101) else 2)
            elif y >= 78:
                # Lower rusted corrugated tin & scrap steel wainscot
                rib = x % 3
                col = C("rooftile", 3 if rib == 0 else 2) if n > 95 else C("steel", 2 if rib == 0 else 1)
            else:
                # Horizontal weathered cedar/timber siding planks (5px board courses)
                plank_seam = (y - 40) % 5 == 0
                if plank_seam:
                    col = C("wood", 1)
                elif (y - 40) % 5 == 1:
                    col = C("cedar", 3 if n > 110 else 2)
                else:
                    col = C("wood", 3 if n > 90 else 2)
            cv.p(x, y, col)

    # Riveted scrap-steel armor patch plates bolted over saloon facade
    cv.bevel_plate(90, 46, 100, 59, C("steel", 0), C("steel", 4), C("steel", 3), C("steel", 1), rivets=True, seed=431)

    # 7. Tattered Red-and-Cream Striped Canvas Front Awning (x=6..94, y=39..52)
    # Shadow cast under awning across facade
    cv.rect(9, 51, 93, 54, C("darkwood", 0))
    for y in range(39, 52):
        slope_shift = (y - 39) // 3
        ax0 = 8 - min(2, slope_shift)
        ax1 = 93 + min(1, slope_shift)
        for x in range(ax0, ax1 + 1):
            stripe = ((x - ax0) // 4) % 2
            n = _hnoise(x, y, 443)
            # Tattered & scalloped front valence fringe (y >= 49)
            if y >= 49:
                # Torn notches in the wasteland canvas skirt
                torn = (26 <= x <= 28 and y >= 50) or (63 <= x <= 65 and y >= 50) or (y == 51 and stripe == 1 and x % 4 in (0, 3))
                if torn:
                    continue
                if y == 51 or x in (ax0, ax1):
                    col = C("red", 0) if stripe == 0 else C("cream", 1)
                else:
                    col = C("red", 2) if stripe == 0 else C("cream", 3)
            elif y == 39 or x in (ax0, ax1):
                col = C("brick", 0)
            elif y == 48:
                # Crease line between sloped canopy & vertical valence
                col = C("red", 1) if stripe == 0 else C("cream", 2)
            else:
                if stripe == 0:
                    col = C("red", 4 if y < 44 and n > 80 else 3)
                else:
                    col = C("cream", 5 if y < 44 and n > 80 else 4)
                # Stitched burlap patch repair on awning (x=48..55, y=42..46)
                if 48 <= x <= 55 and 42 <= y <= 46:
                    col = C("straw", 3 if (x + y) % 2 == 0 else 2)
            cv.p(x, y, col)

    # 8. Left Warm Amber Bottle-Lined Bar Showcase Window (x=13..37, y=56..75)
    cv.box(13, 56, 37, 75, C("wood", 0), C("orange", 3))
    cv.box(14, 57, 36, 74, C("cedar", 4), C("yellow", 4))
    # Warm golden tavern ceiling glow + backlit bottle shelves
    for y in range(58, 74):
        for x in range(15, 36):
            if y < 62:
                c = C("yellow", 5 if 20 <= x <= 30 else 4)
            elif y in (65, 71):
                # Dark wooden liquor shelves
                c = C("wood", 1)
            elif y > 71:
                c = C("orange", 3)
            else:
                c = C("orange", 4 if (x + y) % 2 == 0 else 3)
            cv.p(x, y, c)
    # Rows of colorful liquor bottles silhouetted on the backlit bar shelves!
    bottle_palette = [("green", 4), ("red", 4), ("teal", 4), ("blue", 4), ("yellow", 5), ("pink", 4), ("green", 3)]
    for idx_b, bx in enumerate(range(16, 35, 3)):
        bramp, bidx = bottle_palette[idx_b % len(bottle_palette)]
        # Upper shelf bottle
        cv.vline(bx, 62, 64, C(bramp, bidx))
        cv.p(bx, 61, C("white", 6))
        # Lower shelf bottle
        bramp2, bidx2 = bottle_palette[(idx_b + 3) % len(bottle_palette)]
        cv.vline(bx + 1, 68, 70, C(bramp2, bidx2))
        cv.p(bx + 1, 67, C("yellow", 5))
    # Window sill ledge
    cv.hline(12, 38, 75, C("cedar", 4))
    cv.hline(12, 38, 76, C("wood", 0))

    # 9. Centered Saloon Batwing / Sheet-Metal Entrance (dx=3 -> x=40..71, doorway x=43..68, y=54..88)
    # Warm glowing tavern doorway interior
    cv.box(43, 54, 68, 88, C("wood", 0), C("orange", 3))
    for y in range(55, 88):
        for x in range(44, 68):
            d_lamp = math.hypot((x - 55.5) * 0.7, y - 58.0)
            if d_lamp < 5.0:
                cv.p(x, y, C("yellow", 5))
            elif d_lamp < 9.5:
                cv.p(x, y, C("yellow", 4))
            elif y >= 83:
                # Warm lit tavern floorboards visible beneath swinging batwing doors!
                cv.p(x, y, C("floorwood", 4 if (x % 4) else 2))
            else:
                cv.p(x, y, C("orange", 4 if y < 65 else 2))

    # Iconic Double Swinging Louvered Batwing Doors + Scrap-Steel Kickplates (y=63..82)
    for wing_x0, wing_x1, left_wing in ((45, 55, True), (56, 66, False)):
        for y in range(63, 83):
            # Curved saloon batwing top crest profile
            dip = abs(wing_x1 - 2 - (wing_x0 + wing_x1) // 2)
            top_y = 63 + (1 if left_wing else 1)
            if left_wing:
                curve_cut = y == 63 and True
            for x in range(wing_x0, wing_x1 + 1):
                rel = (x - wing_x0) if left_wing else (wing_x1 - x)
                local_top = 63 + (0 if rel < 4 else (1 if rel < 8 else 2))
                if y < local_top:
                    continue
                if x in (wing_x0, wing_x1) or y in (local_top, 82):
                    c = C("wood", 0)
                elif y >= 77:
                    # Riveted galvanized scrap-metal kickplate at bottom of batwing door
                    c = C("steel", 4 if y == 77 else 3)
                elif y % 2 == 0 and x not in (wing_x0 + 1, wing_x1 - 1):
                    # Wooden saloon louvers with warm amber light peeking between slats
                    c = C("wood", 2)
                else:
                    c = C("cedar", 4 if rel < 5 else 3)
                cv.p(x, y, c)
        # Brass spring hinges at outer jambs
        hx = wing_x0 + 1 if left_wing else wing_x1 - 1
        cv.rect(hx, 66, hx + (1 if left_wing else -1), 68, C("yellow", 4))
        cv.rect(hx, 75, hx + (1 if left_wing else -1), 77, C("yellow", 3))

    # Wasteland Horned Skull / Gear Trophy mounted above Saloon Door (x=50..61, y=50..56)
    cv.line(50, 50, 54, 53, C("cream", 5))
    cv.line(61, 50, 57, 53, C("cream", 5))
    cv.rect(54, 52, 57, 55, C("cream", 6))
    cv.p(54, 54, C("kuro", 0))
    cv.p(57, 54, C("kuro", 0))

    # Flanking Warm Hanging Cage Lanterns on timber posts (x=40 and x=71, y=57..62)
    for lx in (39, 71):
        cv.box(lx, 57, lx + 3, 62, C("kuro", 0), C("yellow", 5))
        cv.hline(lx + 1, lx + 2, 61, C("orange", 4))

    # Centered Timber Saloon Boardwalk Step (dx=3 -> x=40..71, y=88..93)
    cv.box(40, 88, 71, 93, C("wood", 0), C("wood", 3))
    cv.hline(41, 70, 89, C("cedar", 4))
    for px_step in range(45, 70, 5):
        cv.vline(px_step, 89, 92, C("wood", 1))

    # 10. Right Neon Window, Specials Chalkboard, Twin Propane Cylinders & Oil-Drum Patio Tables
    # Right Tavern Window with glowing cyan neon mug sign (x=74..88, y=56..70)
    cv.box(74, 56, 88, 70, C("wood", 0), C("navy", 1))
    cv.box(75, 57, 87, 69, C("cedar", 3), C("ink", 1))
    cv.box(78, 60, 83, 66, C("teal", 4), C("teal", 2))
    cv.hline(78, 83, 59, C("white", 6))
    cv.vline(84, 61, 65, C("pink", 4))

    # Chalkboard Menu Sign mounted neatly on upper-right wall beside awning (x=90..100, y=45..57)
    cv.box(90, 45, 100, 57, C("cedar", 3), C("kuro", 0))
    cv.hline(92, 98, 47, C("yellow", 4))
    cv.hline(92, 97, 50, C("white", 5))
    cv.hline(92, 98, 52, C("teal", 4))
    cv.hline(92, 96, 54, C("white", 4))

    # Twin Tall Pressurized Propane Cylinders Chained to Right Wall (x=91..103, y=61..88)
    for tx in (91, 98):
        # Domed tank shoulder & body
        cv.fill_ellipse(tx + 2.5, 64.0, 2.8, 2.2, C("coolwhite", 4))
        for y in range(64, 88):
            for x in range(tx, tx + 6):
                if x in (tx, tx + 5) or y == 87:
                    c = C("steel", 0)
                elif x == tx + 1:
                    c = C("coolwhite", 5 if y < 76 else 4)
                elif x in (tx + 2, tx + 3):
                    c = C("coolwhite", 3)
                else:
                    c = C("coolwhite", 1)
                if y in (74, 75) and x not in (tx, tx + 5):
                    # Iron securing chain across twin tanks
                    c = C("steel", 2 if (x + y) % 2 else 4)
                elif y >= 81 and _hnoise(x, y, 467) > 130 and x not in (tx, tx + 5):
                    c = C("rooftile", 3)
                cv.p(x, y, c)
        # Brass top valve collar & red shutoff wheel
        cv.rect(tx + 1, 61, tx + 4, 63, C("steel", 2))
        cv.p(tx + 2, 60, C("yellow", 4))
        cv.hline(tx + 1, tx + 3, 59, C("red", 4))
    # Copper regulator manifold feeding into saloon kitchen
    cv.hline(89, 100, 62, C("rooftile", 4))

    # Outdoor Oil-Drum Cocktail Tables flanking the entrance boardwalk
    _draw_oil_drum_table(cv, 17, 91, drum_ramp="blue", mug_color="yellow")
    _draw_oil_drum_table(cv, 81, 91, drum_ramp="red", mug_color="orange")

    return cv.to_image()


# ==============================================================================
# 4. wl-w12-water-purifier-tower.png (6x7 tiles = 96x112 px)
#    Settlement Riveted Cylindrical Water-Purifier Tower & Twin Filter Columns
# ==============================================================================


def _draw_red_wheel_valve(cv: Canvas, cx: int, cy: int, r: int = 4) -> None:
    """Draw a crisp circular industrial red handwheel valve with spokes & brass hub."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - 1.25 <= d <= r + 0.35:
                if d > r - 0.15:
                    cv.p(x, y, C("brick", 0))
                else:
                    cv.p(x, y, C("red", 4 if (x <= cx and y <= cy) else 2))
            elif d < r - 1.25 and (x == cx or y == cy):
                cv.p(x, y, C("red", 3))
    cv.p(cx, cy, C("yellow", 4))
    cv.p(cx - 1, cy - 1, C("red", 5))


def _draw_filtration_cylinder(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 501
) -> None:
    """Draw a tall transparent blue/cyan water-filtration cylinder with brass end-caps."""
    w_cyl = x1 - x0 + 1
    cx = (x0 + x1) * 0.5

    # Concrete plinth base (y1..y1+3)
    cv.box(x0 - 1, y1, x1 + 1, y1 + 3, C("concrete", 0), C("concrete", 3))
    cv.hline(x0, x1, y1 + 1, C("concrete", 5))

    # Top & Bottom Heavy Bolted Brass/Steel Manifold Caps
    for cap_y0, cap_y1 in ((y0, y0 + 4), (y1 - 4, y1)):
        for y in range(cap_y0, cap_y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (cap_y0, cap_y1):
                    c = C("rooftile", 0)
                elif x <= x0 + 2:
                    c = C("yellow", 4)
                elif x <= cx + 1:
                    c = C("rooftile", 4)
                else:
                    c = C("rooftile", 2)
                cv.p(x, y, c)
        # Flange bolts
        for bx in range(x0 + 2, x1, 3):
            cv.p(bx, cap_y0 + 2, C("yellow", 5))

    # Transparent Pressurized Acrylic/Glass Water Column + Bottom Filter Media Bed
    body_y0, body_y1 = y0 + 5, y1 - 5
    for y in range(body_y0, body_y1 + 1):
        for x in range(x0 + 1, x1):
            rel = (x - (x0 + 1)) / max(1.0, float(w_cyl - 3))
            if x in (x0 + 1, x1 - 1):
                c = C("glass", 1)
            elif y >= body_y1 - 4:
                # Layered quartz sand & activated carbon filter bed at cylinder base
                if y >= body_y1 - 2:
                    c = C("kuro", 2 if rel < 0.45 else 1)
                else:
                    c = C("straw", 4 if rel < 0.45 else 2)
            elif y <= body_y0 + 2:
                # Top air headspace + water meniscus ring
                if y == body_y0 + 2:
                    c = C("glass", 6 if rel < 0.5 else 5)
                else:
                    c = C("glass", 5 if rel < 0.35 else 3)
            else:
                # Clean purified cyan/blue water column with vertical glass specular bar!
                if 0.14 <= rel <= 0.28:
                    c = C("white", 6) if y % 5 != 0 else C("glass", 6)
                elif rel < 0.50:
                    c = C("teal", 4 if (x + y) % 4 else 5)
                elif rel < 0.78:
                    c = C("glass", 4 if y < (body_y0 + body_y1) // 2 else 3)
                else:
                    c = C("blue", 2)
            cv.p(x, y, c)

    # Rising sparkling white/cyan purification bubbles inside water column
    for bi in range(6):
        by = body_y0 + 5 + bi * 4
        bx = x0 + 4 + ((bi * 3 + seed) % max(2, w_cyl - 6))
        if body_y0 + 3 < by < body_y1 - 5:
            cv.p(bx, by, C("white", 6 if bi % 2 == 0 else 5))
            cv.p(bx + 1, by + 1, C("teal", 5))

    # Central stainless steel tie-rod ring clamp
    mid_y = (body_y0 + body_y1) // 2
    cv.hline(x0, x1, mid_y, C("steel", 1))
    cv.hline(x0 + 1, x1 - 1, mid_y - 1, C("steel", 4))


def draw_water_purifier_tower() -> Image.Image:
    w, h = 96, 112
    cv = Canvas(w, h)

    # 1. Grounded Contact Shadows under Tower Legs, Filter Plinths & Pump Cabin
    cv.contact_shadow(8, 97, 87, 108, C("asphalt", 0), C("pavement", 0))
    cv.contact_shadow(31, 102, 64, 110, C("asphalt", 0), C("asphalt", 1))

    # 2. Structural X-Braced H-Beam Steel Support Legs & Concrete Piers (y=47..105)
    # Horizontal steel girder beam under tank ring
    cv.rect(15, 49, 80, 51, C("steel", 1))
    cv.hline(15, 80, 49, C("steel", 0))

    # Outer Left (x=13..17) & Outer Right (x=78..82) Heavy H-Beam Columns
    for col_x in (13, 78):
        # Reinforced concrete pedestal pier (y=99..105)
        cv.box(col_x - 2, 99, col_x + 6, 105, C("concrete", 0), C("concrete", 3))
        cv.hline(col_x - 1, col_x + 5, 100, C("concrete", 5))
        # Steel baseplate + anchor bolts
        cv.hline(col_x - 1, col_x + 5, 98, C("steel", 0))
        cv.p(col_x, 99, C("steel", 4))
        cv.p(col_x + 4, 99, C("steel", 4))
        # Vertical H-beam flanges & web
        for y in range(47, 99):
            cv.p(col_x, y, C("steel", 0))
            cv.p(col_x + 1, y, C("steel", 4 if y > 53 else 2))
            cv.p(col_x + 2, y, C("kuro", 2 if (y % 6) else 3))
            cv.p(col_x + 3, y, C("steel", 2))
            cv.p(col_x + 4, y, C("steel", 0))

    # Crisp 2px-thick Steel X-Braces in Left (x=18..43) & Right (x=52..77) Upper Truss Bays
    for bx0, bx1 in ((18, 43), (52, 77)):
        cv.line(bx0, 51, bx1, 61, C("steel", 0))
        cv.line(bx0, 52, bx1, 62, C("steel", 3))
        cv.line(bx0, 61, bx1, 51, C("steel", 0))
        cv.line(bx0, 62, bx1, 52, C("steel", 2))

    # Central Heavy Flanged Main Downcomer Pipe feeding from Tank Cone into Cabin Roof (x=44..51, y=47..59)
    for y in range(47, 60):
        for x in range(44, 52):
            if x in (44, 51):
                c = C("steel", 0)
            elif y in (51, 55):
                c = C("steel", 4 if x < 48 else 2)
            elif x in (45, 46):
                c = C("steel", 5)
            elif x in (47, 48):
                c = C("steel", 3)
            else:
                c = C("steel", 1)
            cv.p(x, y, c)
    cv.hline(43, 52, 51, C("steel", 0))
    cv.hline(43, 52, 55, C("steel", 0))

    # 3. Enclosed Lower Pump-House Cabin (dx=2..3 -> x=29..66, y=57..104)
    # 3a. 3/4 Sloped Corrugated Steel Cabin Roof (y=57..66)
    for y in range(57, 67):
        inset = max(0, (62 - y) // 2)
        lx, rx = 29 + inset, 66 - inset
        for x in range(lx, rx + 1):
            if y == 57 or x in (lx, rx) or y == 66:
                c = C("steel", 0)
            elif y == 65:
                c = C("steel", 5 if x < 50 else 3)
            else:
                rib = (x - 29) % 4
                c = C("steel", 4 if rib == 0 else (3 if rib in (1, 2) else 2))
                if _hnoise(x, y, 521) > 210:
                    c = C("rooftile", 3)
            cv.p(x, y, c)

    # 3b. Riveted Steel & Concrete Lower Pump-House Walls (x=30..65, y=67..103)
    for y in range(67, 104):
        for x in range(30, 66):
            if x in (30, 65) or y == 103:
                c = C("steel", 0)
            elif y == 67:
                c = C("kuro", 0)
            elif y >= 98:
                # Concrete foundation curb
                c = C("concrete", 4 if x < 48 else 2)
            elif x in (31, 32):
                c = C("steel", 4)
            elif x in (63, 64):
                c = C("steel", 1)
            else:
                c = C("steel", 3 if (x + y) % 7 else 2)
                if y == 82:
                    c = C("steel", 1)
            cv.p(x, y, c)

    # Centered Valve-Station Steel Entrance Door (dx=2..3 -> x=37..58, y=73..103)
    cv.bevel_plate(37, 73, 58, 103, C("steel", 0), C("steel", 4), C("steel", 2), C("steel", 1), rivets=True, seed=541)
    # Brass-rimmed Porthole Window showing glowing turquoise purified water control room
    cv.fill_ellipse(47.5, 82.0, 5.2, 5.2, C("rooftile", 1))
    cv.fill_ellipse(47.5, 82.0, 4.2, 4.2, C("yellow", 4))
    cv.fill_ellipse(47.5, 82.0, 3.0, 3.0, C("teal", 4))
    cv.p(46, 80, C("white", 6))
    cv.p(47, 81, C("glass", 6))
    # Heavy door latch wheel & caution stripe along door sill
    cv.rect(53, 88, 55, 91, C("yellow", 4))
    for x_sill in range(39, 57):
        cv.p(x_sill, 101, C("yellow", 3) if (x_sill // 3) % 2 == 0 else C("kuro", 1))

    # Analog Pressure Gauge & Purifier Status LEDs mounted on cabin left header (x=32..36, y=69..78)
    cv.box(32, 69, 36, 73, C("kuro", 0), C("white", 6))
    cv.p(34, 71, C("red", 4))
    cv.p(35, 70, C("red", 3))
    cv.p(33, 75, C("green", 5))
    cv.p(35, 75, C("yellow", 4))

    # Centered Diamond-Plate Steel Threshold Ramp (dx=2..3 -> x=35..60, y=103..108)
    cv.box(35, 103, 60, 108, C("steel", 0), C("steel", 3))
    cv.hline(36, 59, 104, C("steel", 5))
    for tx in range(37, 59, 4):
        cv.p(tx, 106, C("yellow", 3))

    # 4. Twin Transparent Blue/Cyan Vertical Filtration Cylinders (Left x=18..28, Right x=67..77, y=64..101)
    _draw_filtration_cylinder(cv, 18, 64, 28, 101, seed=557)
    _draw_filtration_cylinder(cv, 67, 64, 77, 101, seed=563)

    # Copper/Brass Piping Manifolds + Three Crisp Red Wheel Valves!
    # Upper brass feed pipes from pump cabin out to filter cylinder caps
    for py, col_c in ((61, C("yellow", 4)), (62, C("rooftile", 4)), (63, C("rooftile", 1))):
        cv.hline(22, 34, py, col_c)
        cv.hline(61, 73, py, col_c)
    cv.vline(23, 61, 64, C("rooftile", 4))
    cv.vline(72, 61, 64, C("rooftile", 4))

    # Lower brass return manifolds into cabin + Red Wheel Valves
    for py, col_c in ((87, C("yellow", 4)), (88, C("rooftile", 4)), (89, C("rooftile", 1))):
        cv.hline(23, 31, py, col_c)
        cv.hline(64, 72, py, col_c)
    _draw_red_wheel_valve(cv, 23, 88, r=4)
    _draw_red_wheel_valve(cv, 72, 88, r=4)
    _draw_red_wheel_valve(cv, 61, 78, r=3)

    # 5. Elevated Riveted Cylindrical Galvanized & Rusted Steel Water Tank (x=14..81, y=4..49)
    cx_tank = 47.5
    rx_tank = 33.5

    # Back half of 3/4 Catwalk Handrail (drawn behind cylinder barrel for true 3D wrap!)
    cv.fill_ellipse(cx_tank, 43.5, 40.5, 7.2, C("steel", 0))
    cv.fill_ellipse(cx_tank, 43.5, 39.2, 6.2, C("steel", 2))

    # 5a. Cylindrical Galvanized-and-Rusted Tank Barrel (x=14..81, y=15..46)
    for y in range(15, 47):
        for x in range(14, 82):
            dx = (x - cx_tank) / rx_tank  # [-1.0, +1.0]
            if abs(dx) > 1.0:
                continue
            # Bottom elliptical curvature of tank barrel (curves down +5px at front center!)
            front_curve = int(round(4.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > 41 + front_curve:
                continue

            n = _hnoise(x, y, 587)
            if x in (14, 81) or y == 41 + front_curve:
                col = C("steel", 0)
            else:
                # Cylindrical horizontal specular/diffuse shading (sun from top-left, dx ~ -0.42)
                if -0.58 <= dx <= -0.28:
                    col = C("coolwhite", 5 if n > 90 else 4)
                elif -0.78 <= dx < -0.58 or -0.28 < dx <= 0.04:
                    col = C("coolwhite", 3 if n > 100 else 2)
                elif dx < -0.78 or 0.04 < dx <= 0.36:
                    col = C("steel", 4 if n > 110 else 3)
                elif 0.36 < dx <= 0.72:
                    col = C("steel", 2 if n > 95 else 1)
                elif 0.72 < dx <= 0.88:
                    # Core shadow band on right cylinder flank
                    col = C("tile", 1) if n < 130 else C("steel", 1)
                else:
                    # Subtle sky bounce rim light on far-right edge
                    col = C("steel", 3)

                # Vertical riveted sheet seam lines
                if x in (26, 42, 59, 72):
                    col = C("steel", 1 if dx > 0 else 2)

                # Curved 3/4 Elliptical Horizontal Rivet Hoops wrapping around cylinder!
                hoop_hit = False
                for base_hy in (21, 30, 38):
                    hy = base_hy + int(round(3.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
                    if y == hy:
                        col = C("steel", 1 if dx > 0.2 else 2)
                        hoop_hit = True
                    elif y == hy - 1 and (x % 4 == 0):
                        col = C("coolwhite", 5 if dx < 0.2 else 3)
                        hoop_hit = True

                # Oxide rust streaks & welded copper/rust patch plate on right-center flank
                in_patch = 58 <= x <= 68 and 24 <= y <= 33
                if in_patch and not hoop_hit:
                    if x in (58, 68) or y in (24, 33):
                        col = C("brick", 0)
                    else:
                        col = C("rooftile", 4 if dx < 0.45 else 3)
                elif not hoop_hit and (
                    (25 <= x <= 28 and 24 <= y <= 38 and n > 105)
                    or (61 <= x <= 65 and 34 <= y <= 43 and n > 95)
                ):
                    col = C("rooftile", 3 if n > 165 else 2)
            cv.p(x, y, col)

    # 5b. Unmistakable 3/4 Elliptical Domed Roof Cap (x=14..81, y=4..21)
    for y in range(4, 22):
        for x in range(14, 82):
            dx = (x - cx_tank) / rx_tank
            if abs(dx) > 1.0:
                continue
            # Upper dome profile (ry_up = 11.0) + front elliptical eave rim (ry_front = 4.5)
            y_top_lim = 15.5 - 11.0 * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_bot_lim = 15.5 + 4.5 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y < y_top_lim or y > y_bot_lim:
                continue

            dy_norm = (y - 13.0) / 9.0
            if y <= y_top_lim + 1.05 or abs(dx) > 0.96:
                col = C("steel", 0)
            elif y >= y_bot_lim - 1.0:
                # Crisp eave rim lip separating 3/4 roof dome from vertical cylinder wall!
                col = C("steel", 0 if y >= y_bot_lim - 0.3 else 5)
            else:
                light = -0.55 * dx - 0.50 * dy_norm + 0.15
                if light > 0.44:
                    col = C("coolwhite", 5)
                elif light > 0.20:
                    col = C("coolwhite", 4)
                elif light > -0.04:
                    col = C("coolwhite", 3)
                elif light > -0.25:
                    col = C("steel", 3)
                else:
                    col = C("steel", 2)
                # Radial standing-seam roof ribs converging to crown apex (47.5, 6.0)
                ang_rib = math.degrees(math.atan2(y - 7.5, (x - cx_tank) * 0.45))
                if abs(((ang_rib + 180.0) % 36.0) - 18.0) < 2.3 and y > 8:
                    col = C("steel", 2 if dx > 0 else 4)
            cv.p(x, y, col)

    # Top Circular Inspection Hatch + Handwheel + Gooseneck Breather Vent on Tank Dome!
    cv.fill_ellipse(47.5, 9.5, 6.2, 2.8, C("steel", 0))
    cv.fill_ellipse(47.5, 9.0, 5.2, 2.1, C("coolwhite", 4))
    cv.hline(45, 50, 8, C("red", 4))
    cv.p(47, 9, C("yellow", 4))
    # Gooseneck breather vent pipe (x=59..64, y=2..10)
    cv.vline(60, 3, 10, C("steel", 4))
    cv.vline(61, 2, 10, C("steel", 1))
    cv.hline(60, 63, 2, C("steel", 4))
    cv.hline(62, 64, 3, C("steel", 0))
    cv.p(63, 4, C("kuro", 0))

    # 5c. Painted Blue/White Purified Water-Droplet Emblem on Tank Center (x=44..54, y=24..36)
    for y in range(24, 37):
        half_w = (y - 24) // 2 if y <= 31 else int(round(math.sqrt(max(0.0, 16.0 - (y - 32) ** 2))))
        for x in range(49 - half_w, 49 + half_w + 1):
            if x == 49 - half_w or x == 49 + half_w or y in (24, 36):
                cv.p(x, y, C("blue", 1))
            elif x <= 48 and y >= 28:
                cv.p(x, y, C("coolwhite", 5 if x == 47 and y in (30, 31) else 4))
            else:
                cv.p(x, y, C("blue", 4 if y < 32 else 3))

    # 5d. Vertical Sight-Glass Water-Level Gauge on Tank Front-Left (x=30..35, y=20..41)
    cv.rect(30, 20, 34, 22, C("rooftile", 3))
    cv.rect(30, 39, 34, 41, C("rooftile", 3))
    cv.box(31, 22, 34, 39, C("steel", 0), C("glass", 5))
    # Cyan water fill inside sight-glass + red floating level marker at y=27
    cv.rect(32, 27, 33, 38, C("teal", 4))
    cv.vline(32, 28, 37, C("glass", 6))
    cv.hline(31, 34, 27, C("red", 4))
    # Painted calibration ruler ticks next to sight glass
    for ty in range(23, 39, 3):
        cv.hline(35, 36, ty, C("kuro", 0))

    # 5e. Front 3/4 Elliptical Circumferential Catwalk Grating & Safety Handrail (x=7..88, y=38..52)
    for x in range(8, 88):
        dx_cat = (x - cx_tank) / 40.0
        if abs(dx_cat) > 1.0:
            continue
        y_walk = 43 + int(round(6.2 * math.sqrt(max(0.0, 1.0 - dx_cat * dx_cat))))
        # Perforated catwalk deck + yellow caution toe-board
        cv.p(x, y_walk + 2, C("steel", 0))
        cv.p(x, y_walk + 1, C("yellow", 3 if abs(dx_cat) < 0.6 else 2))
        cv.p(x, y_walk, C("steel", 4 if x % 2 == 0 else 2))
        # Curved front top-rail & mid-rail (7px above catwalk deck)
        cv.p(x, y_walk - 6, C("steel", 5 if dx_cat < 0.2 else 3))
        cv.p(x, y_walk - 5, C("steel", 0))
        cv.p(x, y_walk - 3, C("steel", 3 if dx_cat < 0.2 else 2))
        # Vertical handrail stanchion posts every 9px
        if (x - 10) % 9 == 0:
            cv.vline(x, y_walk - 6, y_walk, C("steel", 1))

    # Left-Side Steel Safety-Cage Access Ladder descending along outer left leg (x=8..13, y=43..97)
    cv.vline(8, 44, 97, C("steel", 0))
    cv.vline(9, 44, 97, C("steel", 4))
    cv.vline(12, 44, 97, C("steel", 2))
    for rung_y in range(47, 97, 4):
        cv.hline(9, 12, rung_y, C("steel", 3))
        if rung_y < 76 and (rung_y - 47) % 8 == 0:
            # Safety cage hoops around upper ladder
            cv.hline(6, 9, rung_y - 1, C("steel", 2))
            cv.vline(6, rung_y - 1, rung_y + 3, C("steel", 1))

    return cv.to_image()


# ==============================================================================
# 5. wl-sign-en-saloon-bar.png (3x1 tiles = 48x16 px)
#    Modular English ('BAR') Neon Signboard Overlay Plate for wl-w12-scrap-saloon-bar
#    Aligns 1:1 with signSlot: {"dx": 2, "dy": 0, "w": 3, "h": 1}
# ==============================================================================


def draw_sign_en_saloon_bar() -> Image.Image:
    cv = Canvas(48, 16)
    _draw_saloon_neon_sign_plate(cv, ox=0, oy=0, mode="en")
    return cv.to_image()


# ==============================================================================
# Entry Point & Programmatic Palette / Binary-Alpha Verification
# ==============================================================================

SPRITE_BUILDERS = [
    ("wl-w12-vault-blast-gate.png", (128, 112), draw_vault_blast_gate),
    ("wl-w12-container-shanty-2f.png", (112, 112), draw_container_shanty_2f),
    ("wl-w12-scrap-saloon-bar.png", (112, 96), draw_scrap_saloon_bar),
    ("wl-w12-water-purifier-tower.png", (96, 112), draw_water_purifier_tower),
    ("wl-sign-en-saloon-bar.png", (48, 16), draw_sign_en_saloon_bar),
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate 5 museum-grade wasteland-ruins landmark buildings & sign overlay (G42)."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "pieces",
        help="Output directory for verified 1x PNG sprites.",
    )
    args = parser.parse_args()

    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    all_ok = True
    with tempfile.TemporaryDirectory(prefix="ogv2_g42_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder()
            if img.size != expected_size:
                print(f"[FAIL] {filename}: size {img.size} != expected {expected_size}")
                all_ok = False
                continue
            staged_path = stage_dir / filename
            img.save(staged_path, format="PNG")
            res = verify_sprite(staged_path, allowed, forbid_pure_black=True)
            pv = getattr(res, "palette_violations", 0)
            av = getattr(res, "alpha_violations", 0)
            pb = getattr(res, "pure_black_pixels", 0)
            status = "PASS" if (pv == 0 and av == 0 and pb == 0 and res.ok) else "FAIL"
            print(
                f"[{status}] {filename} ({img.width}x{img.height}) -> pv={pv}, av={av}, pure_black={pb}"
            )
            if status != "PASS":
                all_ok = False
            else:
                shutil.copy2(staged_path, out_dir / filename)

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
