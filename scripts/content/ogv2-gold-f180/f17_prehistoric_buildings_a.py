#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F17) — Prehistoric Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/prehistoric.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
rich 3/4 roof & cliff top planes (45-55% of building height), firelit interiors,
centered south entrances, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`)
Tribal/Primeval Pictogram Totem Plaques (ZERO text/letters).

Generates 4 Hero Buildings:
  1. pr-f18-bld-mammoth-chieftain-hall.png (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  2. pr-f18-bld-obsidian-flint-smithy.png  (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  3. pr-f18-bld-shaman-spirit-cave.png     (7x7 tiles = 112x112px, signSlot: dx=2, dy=4, w=3, h=1)
  4. pr-f18-bld-hunter-longhouse.png       (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "meta_f17.json"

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
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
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
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque contact shadow anchored beneath primeval stone/timber plinths."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge_dist = min(x - x0, x1 - x, y1 - y)
            if x in (x0, x1) and y in (y0, y1):
                continue
            if (x - x0 + y - y0 < 2) or (x1 - x + y1 - y < 2):
                continue
            tone = 0 if (y <= y0 + 2 and edge_dist >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_standing_torch(
    cv: Canvas,
    tx: int,
    y_top: int,
    y_bot: int,
    bone_post: bool = True,
    skull_cup: bool = False,
) -> None:
    """Primeval standing bone/wood pitch torch with vivid multi-step roaring flame."""
    # Post shaft
    for y in range(y_top + 9, y_bot + 1):
        if bone_post:
            cv.p(tx - 1, y, C("cream", 1))
            cv.p(tx, y, C("cream", 5 if (y % 5 != 0) else 3))
            cv.p(tx + 1, y, C("cream", 2))
        else:
            cv.p(tx - 1, y, C("wood", 0))
            cv.p(tx, y, C("wood", 4))
            cv.p(tx + 1, y, C("wood", 2))
        if y in (y_top + 12, y_top + 17):
            cv.hline(tx - 1, tx + 1, y, C("red", 3))
    # Torch brazier cup / horned mini-skull bowl
    cy = y_top + 7
    cv.rect(tx - 3, cy, tx + 3, cy + 2, C("darkwood", 1))
    if skull_cup:
        cv.hline(tx - 2, tx + 2, cy, C("cream", 5))
        cv.hline(tx - 2, tx + 2, cy + 1, C("cream", 3))
        cv.p(tx - 1, cy + 1, C("red", 3))
        cv.p(tx + 1, cy + 1, C("red", 3))
        cv.p(tx - 4, cy - 1, C("cream", 5))
        cv.p(tx + 4, cy - 1, C("cream", 4))
    else:
        cv.hline(tx - 2, tx + 2, cy, C("cha", 4))
        cv.hline(tx - 2, tx + 2, cy + 1, C("wood", 2))
    # Glowing coal bed
    cv.hline(tx - 2, tx + 2, cy - 1, C("red", 4))
    # Multi-tongue dancing flame (y_top .. cy - 1)
    flame_pixels = [
        (tx, y_top, C("orange", 4)),
        (tx - 1, y_top + 1, C("red", 4)),
        (tx, y_top + 1, C("yellow", 5)),
        (tx + 1, y_top + 1, C("orange", 4)),
        (tx - 2, y_top + 2, C("red", 3)),
        (tx - 1, y_top + 2, C("orange", 5)),
        (tx, y_top + 2, C("yellow", 5)),
        (tx + 1, y_top + 2, C("orange", 4)),
        (tx + 2, y_top + 2, C("red", 3)),
        (tx - 2, y_top + 3, C("orange", 3)),
        (tx - 1, y_top + 3, C("yellow", 5)),
        (tx, y_top + 3, C("white", 6)),
        (tx + 1, y_top + 3, C("yellow", 5)),
        (tx + 2, y_top + 3, C("orange", 3)),
        (tx - 3, y_top + 4, C("red", 3)),
        (tx - 2, y_top + 4, C("orange", 4)),
        (tx - 1, y_top + 4, C("yellow", 5)),
        (tx, y_top + 4, C("white", 6)),
        (tx + 1, y_top + 4, C("orange", 5)),
        (tx + 2, y_top + 4, C("orange", 4)),
        (tx - 2, y_top + 5, C("red", 4)),
        (tx - 1, y_top + 5, C("orange", 5)),
        (tx, y_top + 5, C("yellow", 5)),
        (tx + 1, y_top + 5, C("orange", 5)),
        (tx + 2, y_top + 5, C("red", 3)),
    ]
    for fx, fy, fc in flame_pixels:
        cv.p(fx, fy, fc)
    # Floating sparks
    cv.p(tx - 2, y_top - 1, C("orange", 4))
    cv.p(tx + 1, y_top - 2, C("yellow", 5))


# ==============================================================================
# 1. MAMMOTH-TUSK CHIEFTAIN GREAT LODGE (8x7 tiles = 128x112px)
#    signSlot: {"dx": 2, "dy": 4, "w": 4, "h": 1} -> x=32..95, y=64..79
# ==============================================================================
def build_mammoth_chieftain_hall() -> Canvas:
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & Polygonal River-Cobble Lodge Plinth (y=98..110)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 103, 124, 110)

    for y in range(98, 108):
        inset = 2 if y >= 106 else 0
        x0, x1 = 7 + inset, 120 - inset
        cy = (y - 98) // 4
        ry = (y - 98) % 4
        stagger = 5 if cy % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (98, 107):
                cv.p(x, y, C("stone", 0))
            else:
                bx = (x + stagger) % 10
                n = _hnoise(x // 10 + cy * 7, cy, 17)
                sun = 1 if x < 58 else (0 if x < 92 else -1)
                if ry == 3 or bx == 0:
                    cv.p(x, y, C("stone", 1))
                elif ry == 0:
                    cv.p(x, y, C("stone", max(2, min(5, 4 + sun))))
                else:
                    ramp = "stone" if n % 3 != 0 else "flagstone"
                    cv.p(x, y, C(ramp, max(1, min(5, 3 + sun + (1 if n % 5 == 0 else 0)))))

    # Stepped Chieftain Threshold Slabs in Front of South Entrance (x=44..83, y=102..109)
    cv.rect(46, 102, 81, 105, C("stone", 0))
    cv.hline(47, 80, 103, C("cream", 4))
    cv.hline(47, 80, 104, C("stone", 3))
    cv.rect(44, 105, 83, 108, C("stone", 0))
    cv.hline(45, 82, 106, C("stone", 5))
    cv.hline(45, 82, 107, C("stone", 3))
    # Red-ochre ceremonial stripe on top step
    for sx in range(50, 78, 4):
        cv.hline(sx, sx + 1, 103, C("red", 3))

    # ------------------------------------------------------------------
    # B. Lower Lodge Palisade Wall, Stretched Hides & Painted Shields (y=60..101)
    # ------------------------------------------------------------------
    # Vertical charred-timber & mammoth-leg-bone wall bays (x=10..117, y=60..100)
    for y in range(60, 101):
        for x in range(10, 118):
            if x in (10, 117) or y == 100:
                cv.p(x, y, C("darkwood", 0))
            else:
                log_i = (x - 11) // 5
                lx = (x - 11) % 5
                n = _hnoise(log_i, y // 6, 29)
                sun = 1 if x < 54 else (0 if x < 88 else -1)
                if lx == 0:
                    cv.p(x, y, C("darkwood", 1))
                elif lx == 1:
                    cv.p(x, y, C("wood", max(2, min(6, 4 + sun))))
                elif lx in (2, 3):
                    ramp = "cedar" if (log_i % 3 == 0) else "wood"
                    cv.p(x, y, C(ramp, max(1, min(5, 3 + sun + (1 if n % 7 == 0 else 0)))))
                else:
                    cv.p(x, y, C("wood", max(1, 2 + sun)))

    # Heavy Mammoth-Bone & Charred-Log Corner Buttresses + Sign Flanking Pillars
    for px0 in (9, 30, 95, 115):
        cv.rect(px0, 60, px0 + 3, 101, C("cream", 0))
        for y in range(61, 100):
            if y in (68, 79, 91):
                # Rawhide & red-ochre sinew lashings around bone pillars
                cv.hline(px0, px0 + 3, y, C("red", 2))
                cv.hline(px0 + 1, px0 + 2, y - 1, C("cha", 4))
            else:
                cv.p(px0 + 1, y, C("cream", 5 if px0 < 70 else 4))
                cv.p(px0 + 2, y, C("cream", 3 if px0 < 70 else 2))

    # Red-Ochre Painted Lintel Frieze Directly Under the Roof Eaves (x=9..118, y=60..64)
    cv.rect(9, 60, 118, 64, C("red", 0))
    for x in range(10, 118):
        sun = 1 if x < 64 else 0
        cv.p(x, 61, C("red", 3 + sun))
        cv.p(x, 62, C("aka", 4 + sun))
        cv.p(x, 63, C("red", 2 + sun))
        # White-clay & yellow-ochre tribal chevron war-paint along the lintel
        m = (x - 10) % 8
        if m in (0, 4):
            cv.p(x, 61, C("cream", 5))
        elif m in (1, 3):
            cv.p(x, 62, C("yellow", 5))
        elif m == 2:
            cv.p(x, 63, C("cream", 6))

    # Left & Right Firelit Hide-Curtained Lodge Windows (x=15..28 and x=99..112, y=67..81)
    for wx0 in (15, 99):
        wx1 = wx0 + 13
        cv.rect(wx0, 67, wx1, 81, C("darkwood", 0))
        cv.rect(wx0 + 1, 68, wx1 - 1, 80, C("cedar", 4))
        # Bone lintel & sill
        cv.hline(wx0 - 1, wx1 + 1, 67, C("cream", 4))
        cv.hline(wx0 - 1, wx1 + 1, 81, C("cream", 3))
        for y in range(69, 80):
            for x in range(wx0 + 2, wx1 - 1):
                dx_edge = min(x - (wx0 + 2), (wx1 - 2) - x)
                # Parted hide curtains at top corners
                if y - 69 + dx_edge <= 4:
                    cv.p(x, y, C("cha", 5 if x < (wx0 + 7) else 3))
                elif x == wx0 + 6 or y == 74:
                    # Crossed bone window mullions
                    cv.p(x, y, C("cream", 3))
                else:
                    dist = abs(x - (wx0 + 6.5)) + abs(y - 76)
                    if dist <= 2.5:
                        cv.p(x, y, C("yellow", 5))
                    elif dist <= 5.0:
                        cv.p(x, y, C("orange", 4))
                    else:
                        cv.p(x, y, C("red", 3))

    # Painted Hide War-Shields & Hanging Mammoth-Fang Trophies Below Windows (y=84..97)
    for scx in (21, 105):
        for y in range(84, 97):
            for x in range(scx - 6, scx + 7):
                d = math.hypot(x - scx, y - 90.0)
                if d <= 5.8:
                    if d >= 4.8:
                        cv.p(x, y, C("darkwood", 1))
                    elif d >= 3.6:
                        cv.p(x, y, C("cream", 5 if x <= scx else 3))
                    elif d >= 2.0:
                        cv.p(x, y, C("red", 4 if y <= 90 else 2))
                    else:
                        cv.p(x, y, C("yellow", 5 if d <= 1.1 else 3))
        # Hanging bone feathers beneath shield
        for fx in (scx - 3, scx, scx + 3):
            cv.vline(fx, 96, 99, C("cream", 5))
            cv.p(fx, 99, C("red", 4))

    # ------------------------------------------------------------------
    # C. MODE-1 SIGNBOARD (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Tribal Totem Plaque: Bleached Mammoth Skull + Radiant Sun & Crossed Spears
    #    ZERO TEXT / LETTERS!
    # ------------------------------------------------------------------
    cv.rect(33, 65, 94, 78, C("darkwood", 0))
    cv.rect(34, 66, 93, 77, C("cha", 4))
    cv.hline(34, 93, 66, C("cha", 6))
    cv.hline(34, 93, 77, C("wood", 2))
    # Sinew corner bindings & ivory bone pegs
    for bx in (34, 35, 92, 93):
        for by in (66, 67, 76, 77):
            cv.p(bx, by, C("red", 3))
    for px_peg, py_peg in ((36, 67), (91, 67), (36, 76), (91, 76)):
        cv.p(px_peg, py_peg, C("cream", 6))

    # Chiseled dark volcanic-slate plaque interior (x=36..91, y=67..76)
    for y in range(67, 77):
        for x in range(36, 92):
            if (x in (36, 91)) and (y in (67, 76)):
                continue
            tone = 1 if ((x + y) % 5 != 0) else 2
            cv.p(x, y, C("kuro", tone))

    # Subtle red-ochre chevron border dashes inside left/right edges of plaque
    for y in (69, 72, 75):
        cv.p(38, y, C("red", 3))
        cv.p(39, y - 1, C("orange", 4))
        cv.p(89, y, C("red", 3))
        cv.p(88, y - 1, C("orange", 4))

    # Crossed Flint-Tipped Sun-Spears Behind Mammoth Skull (x=42..85, y=68..75)
    cv.line(43, 75, 82, 68, C("cha", 5))
    cv.line(84, 75, 45, 68, C("cha", 5))
    # Left-top flint spearhead (x=42..46, y=68..70)
    for sx, sy, sc in (
        (42, 68, C("cream", 6)), (43, 68, C("cream", 6)), (44, 68, C("cream", 5)),
        (43, 69, C("cream", 5)), (44, 69, C("cream", 4)), (45, 69, C("red", 4)),
    ):
        cv.p(sx, sy, sc)
    # Right-top flint spearhead (x=81..85, y=68..70)
    for sx, sy, sc in (
        (85, 68, C("cream", 6)), (84, 68, C("cream", 6)), (83, 68, C("cream", 5)),
        (84, 69, C("cream", 5)), (83, 69, C("cream", 4)), (82, 69, C("red", 4)),
    ):
        cv.p(sx, sy, sc)

    # Radiant Red-Ochre Sun-Disc at Top Center (x=61..66, y=67..70)
    for sx in range(61, 67):
        cv.p(sx, 68, C("orange", 5))
    cv.hline(62, 65, 67, C("yellow", 5))
    cv.p(59, 68, C("red", 4))
    cv.p(68, 68, C("red", 4))

    # Central Bleached Mammoth Skull Emblem + Giant Curved Ivory Tusks (x=44..83, y=69..76)
    # Cranium & cheekbones (x=58..69, y=69..75)
    cv.hline(60, 67, 69, C("cream", 6))
    cv.hline(59, 68, 70, C("cream", 6))
    cv.hline(58, 69, 71, C("cream", 5))
    cv.hline(59, 68, 72, C("cream", 5))
    cv.hline(60, 67, 73, C("cream", 4))
    cv.hline(61, 66, 74, C("cream", 4))
    cv.hline(62, 65, 75, C("cream", 3))
    # Dark eye orbits & nasal trunk cavity
    cv.rect(59, 71, 60, 72, C("ink", 0))
    cv.rect(67, 71, 68, 72, C("ink", 0))
    cv.rect(63, 72, 64, 73, C("ink", 0))
    cv.p(63, 70, C("red", 4))
    cv.p(64, 70, C("red", 4))
    # Sweeping Left & Mirrored Right Mammoth Tusks on Plaque (x=46..81, y=70..75)
    for tx, ty, tt in (
        (59, 74, 4), (58, 75, 5), (57, 75, 5), (56, 75, 6), (55, 75, 6),
        (54, 75, 6), (53, 74, 6), (52, 74, 6), (51, 73, 6), (50, 73, 6),
        (49, 72, 6), (48, 71, 6), (47, 70, 5), (55, 74, 4), (52, 73, 5),
    ):
        cv.p(tx, ty, C("cream", tt))
        cv.p(127 - tx, ty, C("cream", max(3, tt - 1)))
    cv.p(54, 75, C("red", 4))
    cv.p(73, 75, C("red", 4))

    # D. Centered South Chieftain Entrance & Flanking Standing Torches (y=80..103)
    cv.rect(47, 80, 80, 102, C("darkwood", 0))
    for y in range(81, 102):
        cv.p(48, y, C("cream", 3))
        cv.p(49, y, C("cream", 6 if y < 94 else 5))
        cv.p(50, y, C("cream", 4))
        cv.p(77, y, C("cream", 4))
        cv.p(78, y, C("cream", 5 if y < 94 else 4))
        cv.p(79, y, C("cream", 2))
        if y in (85, 92, 98):
            cv.hline(48, 50, y, C("red", 3))
            cv.hline(77, 79, y, C("red", 3))

    cv.rect(48, 80, 79, 83, C("red", 2))
    cv.hline(49, 78, 81, C("aka", 5))
    for lx in range(51, 77, 4):
        cv.p(lx, 81, C("cream", 6))
        cv.p(lx + 1, 82, C("yellow", 4))

    for y in range(84, 102):
        gap_half = int(2 + ((y - 84) / 18.0) * 7.5)
        for x in range(51, 77):
            dist_mid = abs(x - 63.5)
            if dist_mid <= gap_half:
                if y >= 98 and dist_mid <= 4.5:
                    cv.p(x, y, C("yellow", 5) if dist_mid <= 2.0 else C("orange", 4))
                elif y >= 95:
                    cv.p(x, y, C("red", 3 if dist_mid <= 5.5 else 1))
                elif y >= 90:
                    cv.p(x, y, C("red", 2 if dist_mid <= 4.0 else 0))
                else:
                    cv.p(x, y, C("darkwood", 1 if dist_mid <= 3.0 else 0))
            elif dist_mid <= gap_half + 2.0:
                cv.p(x, y, C("cream", 5 if x < 64 else 4))
            else:
                cv.p(x, y, C("cha", 4 if x < 64 else 3))

    # Blazing Bone-and-Skull Standing Torches Flanking the Portal (below y=79 signSlot)
    draw_standing_torch(cv, 40, 82, 102, bone_post=True, skull_cup=True)
    draw_standing_torch(cv, 87, 82, 102, bone_post=True, skull_cup=True)

    # E. 3/4 Stitched Mammoth-Hide Dome Roof, Rib Arches & Sweeping Tusks (y=2..60)
    cv.darken_rect(10, 60, 117, 61, steps=1)

    # Multi-pelt Stitched Mammoth & Bison Hide 3/4 Dome (y=12..59)
    for y in range(12, 60):
        ty = (y - 12) / 47.0
        # Dome profile: wide generous 3/4 crown tapering smoothly to eaves
        half_w = int(round(26 + 31 * math.sin(ty * math.pi * 0.54)))
        rx0, rx1 = 64 - half_w, 63 + half_w
        tier = (y - 12) // 12
        ry_t = (y - 12) % 12
        for x in range(rx0, rx1 + 1):
            nx = (x - 63.5) / max(1.0, half_w)
            ny = (y - 36.0) / 26.0
            if x in (rx0, rx1) or y == 12 or y == 59:
                cv.p(x, y, C("darkwood", 0))
                continue
            # Pelt patchwork seams (curved horizontal tier seams + staggered radial seams)
            stagger = 9 if (tier % 2 == 1) else 0
            pelt_col = (x - rx0 + stagger) // 18
            pelt_rx = (x - rx0 + stagger) % 18
            # Directional top-left sunlight across the 3/4 dome
            light = -nx * 1.4 - ny * 1.1
            base_tone = int(round(3.6 + light))
            n = _hnoise(x // 2, y // 2, 41 + tier * 7 + pelt_col * 3)
            if n % 9 == 0:
                base_tone += 1
            elif n % 11 == 0:
                base_tone -= 1

            # Choose pelt leather ramp per patch so stitched hides read distinctly
            ramp_choice = ("cha", "cedar", "wood", "floorwood")[(tier + pelt_col) % 4]
            max_i = len(R[ramp_choice]) - 1
            tone = max(1, min(max_i - 1, base_tone))

            if ry_t == 0 and y > 14:
                # Horizontal hide overlap seam + pale sinew cross-stitches
                cv.p(x, y, C("cream", 4) if (x % 4 == 1) else C("darkwood", 1))
            elif pelt_rx == 0 and 4 < (x - rx0) < (rx1 - rx0 - 4):
                # Radial hide seam + cross-stitching
                cv.p(x, y, C("cream", 4) if (y % 4 == 2) else C("darkwood", 1))
            else:
                cv.p(x, y, C(ramp_choice, tone))

    # Central Hearth Smoke-Hole Oculus at Dome Crown (x=51..76, y=15..24)
    for y in range(14, 26):
        for x in range(50, 78):
            d = ((x - 63.5) / 13.0) ** 2 + ((y - 19.5) / 5.2) ** 2
            if d <= 0.58:
                # Warm glowing hearth smoke/embers inside oculus
                glow = ((x - 63.5) / 9.0) ** 2 + ((y - 21.0) / 3.5) ** 2
                if glow <= 0.45:
                    cv.p(x, y, C("orange", 4))
                elif glow <= 0.95:
                    cv.p(x, y, C("red", 2))
                else:
                    cv.p(x, y, C("darkwood", 0))
            elif d <= 1.0:
                # Lashed mammoth-vertebrae & driftwood oculus collar
                if d >= 0.85:
                    cv.p(x, y, C("darkwood", 0))
                elif (x + y) % 5 == 0:
                    cv.p(x, y, C("red", 3))
                else:
                    cv.p(x, y, C("cream", 5 if y < 20 else 3))

    # Gentle Hearth Smoke Puffs Rising Above Oculus (y=3..14)
    for sx, sy, sr, st in (
        (63, 12, 2.2, 4), (61, 9, 2.4, 5), (65, 7, 2.0, 5), (62, 4, 1.6, 6), (66, 3, 1.2, 5),
    ):
        for py in range(int(sy - sr - 1), int(sy + sr + 2)):
            for px in range(int(sx - sr - 1), int(sx + sr + 2)):
                if (px - sx) ** 2 + (py - sy) ** 2 <= sr * sr:
                    cv.p(px, py, C("stone", st))

    # 5 Pairs of Giant Curved Bleached Mammoth Rib Arches Over the Dome!
    # Each rib sweeps from the central oculus collar outward & downward to the eaves.
    rib_specs = [
        # (x_top, y_top, x_mid, y_mid, x_bot, y_bot, thickness)
        (51, 18, 26, 30, 9, 58, 2.3),
        (54, 21, 35, 36, 21, 59, 2.2),
        (58, 23, 46, 40, 36, 59, 2.1),
        (76, 18, 101, 30, 118, 58, 2.3),
        (73, 21, 92, 36, 106, 59, 2.2),
        (69, 23, 81, 40, 91, 59, 2.1),
    ]
    for x0, y0, xm, ym, x1, y1, r_thick in rib_specs:
        is_left = x1 < 64
        steps = 64
        pts: list[tuple[float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * xm + t ** 2 * x1
            by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ym + t ** 2 * y1
            pts.append((bx, by))
        # Soft dark contour pass first
        for bx, by in pts:
            cv.disc(bx, by, r_thick + 0.75, C("cream", 0))
        # Ivory bone core + sunlit top ridge + red-ochre sinew bindings
        for idx_p, (bx, by) in enumerate(pts):
            lashing = idx_p in (12, 34, 54)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    d = math.hypot(dx, dy)
                    if d <= r_thick:
                        px, py = int(round(bx + dx)), int(round(by + dy))
                        if lashing:
                            cv.p(px, py, C("red", 3 if dy <= 0 else 2))
                        elif dy <= -1 or (is_left and dx <= -1):
                            cv.p(px, py, C("cream", 6))
                        elif dy == 0:
                            cv.p(px, py, C("cream", 5 if is_left else 4))
                        else:
                            cv.p(px, py, C("kinari", 3 if is_left else 2))

    # Dramatic Twin Giant Sweeping Mammoth Tusks Arching Over the South Brow!
    # Left & Right colossal ivory tusks anchored in eaves sockets (x=31 & x=96, y=58)
    # curving outward and sweeping up to majestic crossed/horned ivory tips above the lodge!
    for side in (-1, 1):
        # Bezier curve from socket (63.5 + side*30, 58) -> outer sweep (63.5 + side*42, 34) -> tip (63.5 + side*18, 6)
        sx0, sy0 = 63.5 + side * 29.0, 58.0
        sxm, sym = 63.5 + side * 44.0, 31.0
        sx1, sy1 = 63.5 + side * 15.0, 5.0
        steps = 72
        curve = []
        for i in range(steps + 1):
            t = i / steps
            bx = (1 - t) ** 2 * sx0 + 2 * (1 - t) * t * sxm + t ** 2 * sx1
            by = (1 - t) ** 2 * sy0 + 2 * (1 - t) * t * sym + t ** 2 * sy1
            rad = 2.8 * (1.0 - 0.68 * t)
            curve.append((bx, by, rad, t))
        for bx, by, rad, _ in curve:
            cv.disc(bx, by, rad + 0.85, C("cream", 0))
        for bx, by, rad, t in curve:
            band = (0.18 <= t <= 0.23) or (0.52 <= t <= 0.56) or (0.78 <= t <= 0.82)
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    if math.hypot(dx, dy) <= rad:
                        px, py = int(round(bx + dx)), int(round(by + dy))
                        if band:
                            cv.p(px, py, C("red", 4 if dy <= 0 else 2))
                        elif t > 0.86:
                            cv.p(px, py, C("yellow", 5 if dy <= 0 else 4))
                        elif dy <= -1 or dx <= -1:
                            cv.p(px, py, C("cream", 6))
                        elif dy == 0:
                            cv.p(px, py, C("cream", 5))
                        else:
                            cv.p(px, py, C("cream", 3))

    # Central Chieftain Mammoth-Crown Crest Above Lintel (x=56..71, y=49..60)
    cv.disc(63.5, 55.0, 5.2, C("cream", 0))
    cv.disc(63.5, 55.0, 4.1, C("cream", 5))
    cv.hline(61, 66, 52, C("cream", 6))
    cv.rect(60, 54, 61, 55, C("ink", 0))
    cv.rect(66, 54, 67, 55, C("ink", 0))
    cv.hline(62, 65, 53, C("red", 4))
    # Mini curved tusks flanking the brow skull
    for dx_t in range(1, 7):
        cv.p(59 - dx_t, 57 - dx_t // 2, C("cream", 6))
        cv.p(68 + dx_t, 57 - dx_t // 2, C("cream", 5))

    return cv


# ==============================================================================
# 2. VOLCANIC BASALT & OBSIDIAN FORGE HUT (6x6 tiles = 96x96px)
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_obsidian_flint_smithy() -> Canvas:
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & Polygonal Volcanic Basalt Plinth (y=83..94)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 3, 88, 93, 94)

    for y in range(83, 92):
        inset = 1 if y >= 90 else 0
        x0, x1 = 5 + inset, 90 - inset
        cy = (y - 83) // 4
        ry = (y - 83) % 4
        stagger = 4 if cy % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (83, 91):
                cv.p(x, y, C("kuro", 0))
            else:
                bx = (x + stagger) % 9
                n = _hnoise(x // 9 + cy * 5, cy, 53)
                sun = 1 if x < 46 else 0
                if ry == 3 or bx == 0:
                    cv.p(x, y, C("kuro", 1))
                elif ry == 0:
                    cv.p(x, y, C("kuro", 4 + sun))
                else:
                    cv.p(x, y, C("kuro" if n % 3 != 0 else "asphalt", 2 + sun + (1 if n % 4 == 0 else 0)))

    # Basalt Threshold Steps at Centered South Entrance (x=31..64, y=88..93)
    cv.rect(32, 87, 63, 90, C("kuro", 0))
    cv.hline(33, 62, 88, C("kuro", 5))
    cv.hline(33, 62, 89, C("kuro", 3))
    cv.rect(30, 90, 65, 93, C("kuro", 0))
    cv.hline(31, 64, 91, C("kuro", 4))
    cv.hline(31, 64, 92, C("kuro", 2))

    # ------------------------------------------------------------------
    # B. Volcanic Basalt Cobble Workshop Wall (x=7..88, y=45..85)
    # ------------------------------------------------------------------
    for y in range(45, 86):
        cy = (y - 45) // 5
        ry = (y - 45) % 5
        stagger = 5 if cy % 2 == 1 else 0
        for x in range(7, 89):
            if x in (7, 88) or y == 85:
                cv.p(x, y, C("kuro", 0))
            else:
                bx = (x + stagger) % 10
                n = _hnoise((x + stagger) // 10, cy, 67)
                sun = 1 if (x < 44 and y < 72) else (0 if x < 68 else -1)
                if ry == 4 or bx == 0:
                    # Warm clay-and-ash mortar between dark basalt blocks
                    cv.p(x, y, C("soil", 1 if sun >= 0 else 0))
                elif ry == 0 and 1 <= bx <= 8:
                    cv.p(x, y, C("kuro", max(2, min(6, 4 + sun))))
                else:
                    ramp = "kuro" if n % 4 != 0 else "pavement"
                    cv.p(x, y, C(ramp, max(1, min(5, 3 + sun + (1 if n % 6 == 0 else 0)))))

    # Charred Timber Tie-Beam & Obsidian-Studded Cornice Under Eaves (x=7..88, y=45..48)
    cv.rect(7, 45, 88, 48, C("darkwood", 0))
    cv.hline(8, 87, 46, C("wood", 4))
    cv.hline(8, 87, 47, C("wood", 2))
    for ox in range(11, 86, 6):
        cv.p(ox, 46, C("glass", 5))
        cv.p(ox + 1, 47, C("kawara", 2))

    # ------------------------------------------------------------------
    # C. MODE-1 SIGNBOARD (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Obsidian Hand-Axe & Roaring Forge-Flame Pictogram Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(17, 49, 78, 62, C("darkwood", 0))
    cv.rect(18, 50, 77, 61, C("brick", 4))
    cv.hline(18, 77, 50, C("rooftile", 5))
    cv.hline(18, 77, 61, C("brick", 2))
    # Corner ivory rivets
    for rx_p, ry_p in ((19, 51), (76, 51), (19, 60), (76, 60)):
        cv.p(rx_p, ry_p, C("cream", 6))

    # Dark volcanic slate background (x=20..75, y=51..60)
    for y in range(51, 61):
        for x in range(20, 76):
            if x in (20, 75) and y in (51, 60):
                continue
            cv.p(x, y, C("ink", 0 if (x + y) % 4 != 0 else 1))

    # Left Pictogram (x=24..49, y=52..59): Knapped Obsidian Hand-Axe & Haft
    # Diagonal wooden haft (x=25..39, y=58->53)
    cv.line(25, 59, 38, 53, C("cha", 5))
    cv.line(26, 59, 39, 53, C("cha", 6))
    cv.line(27, 59, 39, 54, C("cha", 3))
    # Red-ochre sinew cross-lashing at axe head socket (x=36..40, y=52..55)
    for lx, ly in ((36, 53), (37, 53), (37, 54), (38, 54), (38, 52)):
        cv.p(lx, ly, C("red", 4))
    # Faceted Glossy Obsidian Hand-Axe / Cleaver Blade (x=38..49, y=51..59)
    blade_rows = [
        (51, 39, 44),
        (52, 38, 46),
        (53, 38, 48),
        (54, 39, 49),
        (55, 39, 49),
        (56, 40, 48),
        (57, 40, 47),
        (58, 41, 45),
        (59, 42, 44),
    ]
    for by, bx0, bx1 in blade_rows:
        for bx in range(bx0, bx1 + 1):
            if bx == bx1 or (by in (51, 59) and bx >= bx1 - 1):
                # Razor-sharp conchoidal white-cyan obsidian cutting edge!
                cv.p(bx, by, C("glass", 6 if by <= 55 else 5))
            elif bx == bx1 - 1:
                cv.p(bx, by, C("glass", 4))
            elif (bx + by) % 4 == 0:
                # Internal glassy flake scar facet
                cv.p(bx, by, C("kawara", 4))
            else:
                cv.p(bx, by, C("kawara", 1 if bx < bx0 + 3 else 2))

    # Center Ember Sparks Divider (x=52..54, y=54..57)
    cv.p(52, 56, C("orange", 4))
    cv.p(53, 54, C("yellow", 5))
    cv.p(54, 57, C("red", 4))

    # Right Pictogram (x=57..72, y=51..59): Roaring Primeval Kiln Flame Over Lava-Stone Brazier
    cv.hline(58, 71, 59, C("kuro", 4))
    cv.hline(59, 70, 58, C("red", 3))
    flame_emblem = [
        (64, 51, C("yellow", 5)), (65, 51, C("orange", 4)),
        (62, 52, C("red", 4)), (63, 52, C("orange", 5)), (64, 52, C("yellow", 5)), (65, 52, C("orange", 5)), (67, 52, C("red", 4)),
        (60, 53, C("red", 3)), (62, 53, C("orange", 4)), (63, 53, C("yellow", 5)), (64, 53, C("white", 6)), (65, 53, C("yellow", 5)), (66, 53, C("orange", 4)), (68, 53, C("red", 3)),
        (59, 54, C("red", 3)), (60, 54, C("orange", 4)), (61, 54, C("orange", 5)), (62, 54, C("yellow", 5)), (63, 54, C("white", 6)), (64, 54, C("white", 6)), (65, 54, C("yellow", 5)), (66, 54, C("orange", 5)), (67, 54, C("orange", 4)), (69, 54, C("red", 3)),
        (59, 55, C("red", 4)), (60, 55, C("orange", 4)), (61, 55, C("yellow", 5)), (62, 55, C("yellow", 5)), (63, 55, C("white", 6)), (64, 55, C("white", 6)), (65, 55, C("yellow", 5)), (66, 55, C("yellow", 5)), (67, 55, C("orange", 4)), (68, 55, C("red", 4)),
        (60, 56, C("red", 4)), (61, 56, C("orange", 5)), (62, 56, C("yellow", 5)), (63, 56, C("yellow", 5)), (64, 56, C("white", 6)), (65, 56, C("yellow", 5)), (66, 56, C("orange", 5)), (67, 56, C("red", 4)),
        (61, 57, C("orange", 4)), (62, 57, C("orange", 5)), (63, 57, C("yellow", 5)), (64, 57, C("yellow", 5)), (65, 57, C("orange", 5)), (66, 57, C("orange", 4)),
    ]
    for fx, fy, fc in flame_emblem:
        cv.p(fx, fy, fc)

    # ------------------------------------------------------------------
    # D. 1F Glowing Lava-Coal Hearth, South Entrance & Obsidian Blade Rack (y=64..90)
    # ------------------------------------------------------------------
    # Left Bay (x=9..31, y=64..88): Clay-Arch Lava-Coal Forge Pit + Basalt Knapping Anvil
    for y in range(64, 86):
        for x in range(10, 31):
            d_top = math.hypot(x - 20.0, max(0.0, 72.0 - y) * 1.25)
            if y < 72 and d_top > 10.2:
                continue
            if y < 72 and d_top > 8.0 or x in (10, 11, 29, 30):
                # Fired red-clay kiln arch ring
                cv.p(x, y, C("brick", 0) if d_top > 9.4 else C("rooftile", 4 if x < 20 else 3))
            else:
                # Incandescent lava-coal forge interior
                glow = math.hypot(x - 20.0, (y - 79.0) * 1.15)
                if glow <= 3.0:
                    cv.p(x, y, C("white", 6))
                elif glow <= 5.2:
                    cv.p(x, y, C("yellow", 5))
                elif glow <= 7.5:
                    cv.p(x, y, C("orange", 4))
                elif glow <= 9.5:
                    cv.p(x, y, C("red", 3))
                else:
                    cv.p(x, y, C("red", 1))

    # Heavy Flat-Topped Basalt Knapping Anvil & Raw Obsidian Nodule in Front (x=11..25, y=80..89)
    cv.rect(11, 81, 22, 84, C("kuro", 0))
    cv.hline(12, 21, 81, C("stone", 5))
    cv.hline(12, 21, 82, C("kuro", 4))
    cv.rect(13, 84, 20, 89, C("kuro", 0))
    cv.rect(14, 85, 19, 88, C("kuro", 3))
    # Glossy obsidian core sitting on anvil + deer-antler billet hammer
    cv.rect(15, 79, 18, 80, C("ink", 0))
    cv.p(16, 79, C("glass", 6))
    cv.p(17, 80, C("kawara", 4))
    cv.hline(20, 23, 80, C("cream", 5))

    # Centered South Workshop Entrance (`x=33..62`, y=64..87, aligned with ddx=2, dw=2)
    cv.rect(33, 64, 62, 87, C("darkwood", 0))
    # Heavy charred timber posts & carved basalt lintel
    cv.rect(34, 65, 36, 86, C("wood", 3))
    cv.rect(59, 65, 61, 86, C("wood", 2))
    cv.rect(34, 65, 61, 68, C("kuro", 3))
    cv.hline(35, 60, 65, C("kuro", 5))
    # Sinew lashings at door top corners
    cv.rect(34, 67, 36, 68, C("red", 3))
    cv.rect(59, 67, 61, 68, C("red", 3))
    # Parted leather smith's curtain revealing warm glowing forge interior (x=37..58, y=69..87)
    for y in range(69, 87):
        gap = 3 + (y - 69) // 3
        for x in range(37, 59):
            dm = abs(x - 47.5)
            if dm <= gap:
                if y >= 82 and dm <= 3.5:
                    cv.p(x, y, C("orange", 4))
                elif y >= 76:
                    cv.p(x, y, C("red", 2 if dm <= 4.5 else 1))
                else:
                    cv.p(x, y, C("darkwood", 1))
            elif dm <= gap + 1.5:
                cv.p(x, y, C("cha", 5))
            else:
                cv.p(x, y, C("wood", 3 if x < 48 else 2))

    # Right Bay: Firelit Workshop Window (x=66..84, y=65..75) + Outdoor Flint/Obsidian Blade Rack (y=75..89)
    cv.rect(66, 65, 84, 75, C("darkwood", 0))
    cv.rect(67, 66, 83, 74, C("wood", 3))
    for y in range(67, 74):
        for x in range(68, 83):
            if x == 75 or y == 70:
                cv.p(x, y, C("darkwood", 1))
            else:
                cv.p(x, y, C("orange", 5 if y <= 69 else 4))

    # Timber & Sinew Flint/Obsidian Weapon Display Rack (x=64..87, y=75..89)
    cv.rect(64, 79, 87, 89, C("darkwood", 0))
    cv.hline(65, 86, 80, C("cedar", 5))
    cv.hline(65, 86, 85, C("cedar", 4))
    cv.vline(65, 79, 88, C("wood", 4))
    cv.vline(86, 79, 88, C("wood", 3))
    for rx_i, bx in enumerate((68, 73, 78, 83)):
        # Upright hardwood spear/axe shafts
        cv.vline(bx, 76, 88, C("cha", 5 if rx_i < 2 else 4))
        cv.p(bx, 78, C("red", 4))  # sinew binding
        # Gleaming knapped obsidian / pale-chert flint spearheads & axe blades at top (y=72..77)
        if rx_i % 2 == 0:
            # Glossy black-blue obsidian leaf spearpoint
            cv.vline(bx, 72, 76, C("ink", 0))
            cv.vline(bx - 1, 74, 76, C("kawara", 3))
            cv.vline(bx + 1, 74, 76, C("glass", 6))
            cv.p(bx, 72, C("glass", 6))
        else:
            # Pale banded chert/flint hand-axe blade
            cv.rect(bx - 1, 74, bx + 2, 76, C("cream", 5))
            cv.p(bx + 2, 75, C("white", 6))
            cv.p(bx - 1, 76, C("cream", 3))

    # ------------------------------------------------------------------
    # E. 3/4 Basalt-and-Thatch Roof, Glowing Clay Kiln Chimney & Obsidian Ridge (y=1..45)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 45, 88, 46, steps=1)

    # Main 3/4 Hybrid Basalt-Slab & Woven-Reed Thatch Roof (y=13..45, x tapers 12..83 to 4..91)
    for y in range(13, 46):
        t = (y - 13) / 32.0
        rx0 = int(round(12 - t * 8))
        rx1 = int(round(83 + t * 8))
        tier = (y - 13) // 8
        ry_t = (y - 13) % 8
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (13, 45):
                cv.p(x, y, C("darkwood", 0))
                continue
            # Left 42% of roof = fireproof overlapping volcanic basalt slabs around the kiln;
            # Right 58% of roof = thick golden-straw & scorched-reed thatch bundles lashed to purlins!
            split_x = 39 + ((y * 3) % 5) - 2
            sun = 1 if (x < 48 and y < 31) else (0 if x < 72 else -1)
            if x <= split_x:
                stagger = 4 if (tier % 2 == 1) else 0
                sx = (x + stagger) % 8
                n = _hnoise(x // 8, tier, 81)
                if ry_t == 7 or sx == 0:
                    cv.p(x, y, C("kuro", 1))
                elif ry_t == 0:
                    cv.p(x, y, C("kuro", max(2, min(6, 5 + sun))))
                else:
                    cv.p(x, y, C("kuro", max(2, min(5, 3 + sun + (1 if n % 5 == 0 else 0)))))
            else:
                # Bundled reed thatch with horizontal lashed purlin poles & scalloped butts
                bundle_x = x % 4
                n = _hnoise(x, y // 2, 93)
                if ry_t == 7:
                    # Scalloped bundle shadow along each thatch tier
                    cv.p(x, y, C("straw", 0 if bundle_x == 0 else 1))
                elif ry_t == 3:
                    # Horizontal sapling purlin pole + red-sinew tie every 6px
                    if x % 6 in (0, 1):
                        cv.p(x, y, C("red", 3))
                    else:
                        cv.p(x, y, C("wood", 3 + max(0, sun)))
                elif bundle_x == 0:
                    cv.p(x, y, C("straw", max(1, 2 + sun)))
                else:
                    ramp_th = "straw" if n % 3 != 0 else "yellow"
                    cv.p(x, y, C(ramp_th, max(2, min(5, 3 + sun + (1 if ry_t <= 1 else 0)))))

    # Heavy Charred Ridgepole + Jagged Raw Obsidian Crystal Outcrop on Right Ridge (y=8..16)
    cv.rect(32, 11, 83, 14, C("darkwood", 0))
    cv.hline(33, 82, 12, C("wood", 5))
    cv.hline(33, 82, 13, C("wood", 3))
    for lx in range(36, 81, 8):
        cv.vline(lx, 11, 14, C("red", 3))

    # Gleaming Volcanic Obsidian Crystal Spires Mounted on Right Ridge (x=62..79, y=5..14)
    spires = [
        (64, 8, 13, 2),
        (68, 5, 13, 3),
        (73, 7, 13, 2),
        (77, 9, 13, 2),
    ]
    for scx, sy0, sy1, hw in spires:
        for y in range(sy0, sy1 + 1):
            t = (y - sy0) / max(1, sy1 - sy0)
            w_cur = max(0, int(round(hw * (0.35 + 0.75 * t))))
            for x in range(scx - w_cur, scx + w_cur + 1):
                if x in (scx - w_cur, scx + w_cur) and y > sy0:
                    cv.p(x, y, C("ink", 0))
                elif x <= scx - 1 or y <= sy0 + 1:
                    cv.p(x, y, C("glass", 6 if y <= sy0 + 2 else 5))
                elif x == scx:
                    cv.p(x, y, C("kawara", 4))
                else:
                    cv.p(x, y, C("ink", 1))

    # Massive Terracotta-Clay & Basalt Beehive Kiln Chimney on Left Roof (x=11..33, y=3..38)
    for y in range(6, 39):
        t = (y - 6) / 32.0
        half = int(round(6.5 + t * 4.5))
        cx = 22
        kx0, kx1 = cx - half, cx + half
        for x in range(kx0, kx1 + 1):
            if x in (kx0, kx1) or y == 38:
                cv.p(x, y, C("brick", 0))
            elif y in (12, 20, 29):
                # Basalt & twisted-vine reinforcing bands around clay kiln dome
                cv.p(x, y, C("kuro", 4 if x < cx else 2))
            else:
                nx = (x - cx) / max(1.0, half)
                tone = int(round(4.0 - nx * 1.6))
                n = _hnoise(x, y, 107)
                if n % 7 == 0:
                    tone += 1
                cv.p(x, y, C("rooftile" if y < 22 else "brick", max(1, min(5, tone))))

    # Glowing Lava-Coal Crown Rim & Incandescent Kiln Throat at Top (x=15..29, y=4..9)
    for y in range(4, 10):
        for x in range(15, 30):
            d = ((x - 22.0) / 7.2) ** 2 + ((y - 6.5) / 2.6) ** 2
            if d <= 0.52:
                if d <= 0.18:
                    cv.p(x, y, C("white", 6))
                elif d <= 0.35:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("orange", 5))
            elif d <= 1.0:
                cv.p(x, y, C("kuro", 0 if d >= 0.84 else 3))

    # Glowing Side Draft Hole on Kiln Body (x=19..24, y=23..27)
    cv.rect(19, 23, 24, 27, C("brick", 0))
    cv.rect(20, 24, 23, 26, C("orange", 5))
    cv.hline(21, 22, 25, C("yellow", 5))

    # Rising Volcanic Ash Smoke & Bright Forge Sparks Above Kiln (y=1..4)
    for px_s, py_s, rc, ri in (
        (20, 3, "yellow", 5), (24, 2, "orange", 5), (22, 1, "yellow", 5),
        (18, 2, "pavement", 3), (19, 1, "pavement", 4), (25, 1, "pavement", 3), (27, 2, "pavement", 2),
    ):
        cv.p(px_s, py_s, C(rc, ri))

    return cv


# ==============================================================================
# 3. SACRED SHAMAN CLIFF-CAVE SANCTUARY (7x7 tiles = 112x112px)
#    signSlot: {"dx": 2, "dy": 4, "w": 3, "h": 1} -> x=32..79, y=64..79
# ==============================================================================
def build_shaman_spirit_cave() -> Canvas:
    cv = Canvas(112, 112)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & Sacred Cliff-Base Altar Steps (y=98..110)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 3, 103, 109, 110)

    # Wide sacred stone terrace & mossy boulder footings (x=5..106, y=99..108)
    for y in range(99, 108):
        inset = 2 if y >= 106 else 0
        x0, x1 = 5 + inset, 106 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 107:
                cv.p(x, y, C("stone", 0))
            else:
                n = _hnoise(x // 6, y // 3, 131)
                sun = 1 if x < 54 else 0
                if y == 99 and n % 3 == 0:
                    cv.p(x, y, C("moss", 3 + sun))
                else:
                    cv.p(x, y, C("stone", max(1, min(5, 3 + sun + (1 if y <= 101 else -1)))))

    # Stepped Red-Ochre & Stone Sanctuary Threshold Before Cave Mouth (x=36..75, y=102..109)
    cv.rect(38, 102, 73, 105, C("stone", 0))
    cv.hline(39, 72, 103, C("stone", 5))
    cv.hline(39, 72, 104, C("stone", 3))
    cv.rect(35, 105, 76, 108, C("stone", 0))
    cv.hline(36, 75, 106, C("stone", 4))
    cv.hline(36, 75, 107, C("stone", 2))

    # ------------------------------------------------------------------
    # B. Primeval Cliff-Rock Massif & Mossy Jungle 3/4 Overhang (y=8..102)
    # ------------------------------------------------------------------
    # Sculpted irregular primeval cliff silhouette with stepped boulder ledges (x=5..106, y=8..102)
    for y in range(8, 103):
        if y < 28:
            t = (y - 8) / 20.0
            half_w = int(round(31 + 18 * math.sin(t * math.pi * 0.5)))
            step_l = (_hnoise(y // 3, 1, 149) % 2)
            step_r = (_hnoise(y // 3, 2, 151) % 2)
        else:
            wobble = int(round(1.6 * math.sin(y * 0.16)))
            half_w = min(50, 49 + wobble // 2)
            step_l = (_hnoise(y // 6, 1, 149) % 3) - 1
            step_r = (_hnoise(y // 6, 2, 151) % 3) - 1
        cx = 55.5
        rx0 = max(5, int(round(cx - half_w + step_l)))
        rx1 = min(106, int(round(cx + half_w - step_r)))

        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 8 or y == 102:
                cv.p(x, y, C("stone", 0))
                continue

            # Determine mossy 3/4 cliff plateau top (y=9..44) vs vertical craggy rock face (y=45..101)
            moss_brow = 41 + int(3.5 * math.sin(x * 0.14)) + (_hnoise(x // 3, 0, 157) % 4)
            # Keep space clear in center brow (x=34..77, y=24..56) where Triceratops skull sits,
            # though painting mossy stone underneath gives natural rock bedding!
            nx = (x - 55.5) / 50.0
            if y <= moss_brow:
                # Lush 3/4 emerald primeval moss, fern tufts & sun-dappled rock crown
                ny = (y - 24.0) / 18.0
                light = -nx * 1.3 - ny * 1.1
                clump = _hnoise(x // 3, y // 3, 163)
                detail = _hnoise(x, y, 167)
                if y >= moss_brow - 2:
                    # Hanging jungle moss & fern fringe dripping over cliff brow
                    cv.p(x, y, C("foliage", 1 if detail % 2 == 0 else 3))
                else:
                    tone = max(1, min(5, int(round(3.3 + light + (1 if clump % 4 == 0 else 0)))))
                    ramp_m = "foliage" if (clump % 3 == 0) else ("green" if clump % 3 == 1 else "midori")
                    if detail % 13 == 0 and y < moss_brow - 4:
                        # Exposed grey limestone outcrop peeking through moss
                        cv.p(x, y, C("stone", max(2, min(5, tone + 1))))
                    else:
                        cv.p(x, y, C(ramp_m, tone))
            else:
                # Stratified polygonal primeval cliff face with vertical fissures & ledges
                strata_y = (y + int(2.0 * math.sin(x * 0.09))) // 8
                ry_s = (y + int(2.0 * math.sin(x * 0.09))) % 8
                block_x = (x + (5 if strata_y % 2 == 1 else 0)) // 13
                rx_s = (x + (5 if strata_y % 2 == 1 else 0)) % 13
                n = _hnoise(block_x, strata_y, 173)
                sun = 1 if (x < 46 and y < 82) else (0 if x < 76 else -1)
                if ry_s == 0:
                    cv.p(x, y, C("stone", 1))
                elif ry_s == 1:
                    cv.p(x, y, C("stone", max(2, min(5, 4 + sun))))
                elif rx_s == 0 and (n % 2 == 0):
                    cv.p(x, y, C("stone", 1))
                else:
                    ramp_r = "stone" if n % 3 != 0 else "ibushi"
                    cv.p(x, y, C(ramp_r, max(1, min(5, 3 + sun + (1 if n % 5 == 0 else 0)))))

    # Cascading Jungle Vines Hanging Down Left & Right Cliff Shoulders (x=9..20, x=91..102)
    for vx, vlen in ((11, 78), (15, 70), (20, 62), (91, 64), (96, 73), (100, 81)):
        for y in range(38, vlen):
            sway = (y // 5) % 2
            cv.p(vx + sway, y, C("foliage", 4 if vx < 56 else 3))
            if y % 4 == 0:
                cv.p(vx + sway - 1, y, C("green", 5 if vx < 56 else 4))
            elif y % 4 == 2:
                cv.p(vx + sway + 1, y, C("foliage", 2))

    # ------------------------------------------------------------------
    # C. GIANT TRICERATOPS SKULL CROWN NESTLED IN OVERHANG (x=24..87, y=11..60)
    # ------------------------------------------------------------------
    # Cast deep rock recess shadow behind skull frill
    cv.darken_rect(29, 16, 82, 58, steps=2)

    # 1) Massive Scalloped Bone Neck-Frill (x=30..81, y=13..43)
    for y in range(13, 44):
        for x in range(29, 83):
            dx = (x - 55.5) / 25.5
            dy = (y - 29.0) / 15.5
            r2 = dx * dx + dy * dy
            # Scalloped epoccipital bone spikes around upper frill rim
            angle = math.atan2(dy, dx)
            scallop = 0.07 * math.cos(angle * 9.0) if dy < 0.25 else 0.0
            if r2 <= 1.0 + scallop:
                # Pair of natural oval frill fenestrae (openings in frill)
                fen_l = ((x - 45.0) / 4.2) ** 2 + ((y - 26.5) / 3.4) ** 2
                fen_r = ((x - 66.0) / 4.2) ** 2 + ((y - 26.5) / 3.4) ** 2
                if fen_l <= 1.0 or fen_r <= 1.0:
                    cv.p(x, y, C("stone", 0) if (fen_l <= 0.65 or fen_r <= 0.65) else C("cream", 2))
                elif r2 >= 0.84 + scallop:
                    cv.p(x, y, C("cream", 0 if y > 32 else 6))
                else:
                    # Shaman red-ochre war-paint sun-rays on upper frill!
                    war_paint = (20 <= y <= 24) and (abs(abs(x - 55.5) - 10.5) <= 1.5 or abs(x - 55.5) <= 1.5)
                    if war_paint:
                        cv.p(x, y, C("red", 4 if y <= 22 else 3))
                    else:
                        tone = 6 if (x < 54 and y < 27) else (5 if x < 64 else 4)
                        if abs(x - 55.5) <= 1.0:
                            # Central sagittal frill ridge
                            tone = min(6, tone + 1)
                        cv.p(x, y, C("cream", tone))

    # 2) Cranium, Cheek Jugal Horns, Glowing Spirit-Jade Eye Orbits & Hooked Rostral Beak (y=31..59)
    for y in range(31, 60):
        t = (y - 31) / 28.0
        half = int(round(16.0 * (1.0 - 0.68 * (t ** 1.25))))
        # Jugal cheek flare around y=38..43
        if 37 <= y <= 43:
            half += 4 - abs(y - 40)
        sx0, sx1 = int(round(55.5 - half)), int(round(55.5 + half))
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y == 59:
                cv.p(x, y, C("cream", 0))
            else:
                # Deep eye orbits at (47, 40) and (64, 40) with eerie emerald spirit-fire pinpoint!
                d_el = math.hypot(x - 47.0, y - 40.0)
                d_er = math.hypot(x - 64.0, y - 40.0)
                if d_el <= 3.0 or d_er <= 3.0:
                    if d_el <= 1.1 or d_er <= 1.1:
                        cv.p(x, y, C("foliage", 6))
                    elif d_el <= 1.9 or d_er <= 1.9:
                        cv.p(x, y, C("foliage", 4))
                    else:
                        cv.p(x, y, C("ink", 0))
                elif 48 <= y <= 53 and 52 <= x <= 59 and abs(x - 55.5) >= 1.5:
                    # Nasal openings flanking the nasal bridge
                    cv.p(x, y, C("ink", 0))
                elif y >= 55:
                    # Keratinous hooked Triceratops beak
                    cv.p(x, y, C("yellow", 4 if x < 56 else 3))
                else:
                    tone = 6 if (x < 55 and y < 44) else (5 if x < 60 else 3)
                    cv.p(x, y, C("cream", tone))

    # 3) Two Long Forward-Sweeping Supraorbital Brow Horns + Central Nasal Horn!
    for side in (-1, 1):
        hx0, hy0 = 55.5 + side * 9.0, 35.0
        hxm, hym = 55.5 + side * 21.0, 24.0
        hx1, hy1 = 55.5 + side * 28.0, 11.0
        steps = 48
        pts_h = []
        for i in range(steps + 1):
            t = i / steps
            bx = (1 - t) ** 2 * hx0 + 2 * (1 - t) * t * hxm + t ** 2 * hx1
            by = (1 - t) ** 2 * hy0 + 2 * (1 - t) * t * hym + t ** 2 * hy1
            rad = 3.1 * (1.0 - 0.72 * t)
            pts_h.append((bx, by, rad, t))
        for bx, by, rad, _ in pts_h:
            cv.disc(bx, by, rad + 0.8, C("cream", 0))
        for bx, by, rad, t in pts_h:
            ring = 0.28 <= t <= 0.35
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    if math.hypot(dx, dy) <= rad:
                        px, py = int(round(bx + dx)), int(round(by + dy))
                        if ring:
                            cv.p(px, py, C("red", 4 if dy <= 0 else 2))
                        elif t > 0.82:
                            cv.p(px, py, C("yellow", 5))
                        elif dy <= -1 or dx <= -1:
                            cv.p(px, py, C("cream", 6))
                        else:
                            cv.p(px, py, C("cream", 4 if dy == 0 else 3))

    # Central Up-Curving Nasal Horn (x=53..58, y=44..52)
    for y in range(44, 52):
        hw = 0 if y <= 45 else (1 if y <= 48 else 2)
        for x in range(55 - hw, 56 + hw + 1):
            cv.p(x, y, C("yellow", 5) if y <= 46 else C("cream", 6 if x <= 55 else 4))

    # ------------------------------------------------------------------
    # D. MODE-1 SIGNBOARD (`signSlot`: dx=2, dy=4, w=3, h=1 -> x=32..79, y=64..79)
    #    Sacred Red-Ochre Handprint & Spirit-Spiral Petroglyph Tablet (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(33, 64, 78, 79, C("soil", 0))
    cv.rect(34, 65, 77, 78, C("aka", 5))
    cv.hline(34, 77, 65, C("aka", 7))
    cv.hline(34, 77, 78, C("red", 2))
    # Turquoise-jade & bone corner talisman studs
    for tx_c, ty_c in ((35, 66), (76, 66), (35, 77), (76, 77)):
        cv.p(tx_c, ty_c, C("foliage", 6))

    # Prepared dark manganese-stained cave sandstone canvas (x=36..75, y=66..77)
    for y in range(66, 78):
        for x in range(36, 76):
            if x in (36, 75) and y in (66, 77):
                continue
            cv.p(x, y, C("darkwood", 0 if (x * 3 + y) % 5 != 0 else 1))

    # Left Pictogram (x=39..53, y=67..76): Crisp Red-Ochre Shaman Handprint + Stencil Dots!
    # White-clay blown-pigment aura dots around the ochre handprint
    for ax, ay in (
        (39, 70), (41, 67), (44, 66), (48, 66), (51, 68), (53, 71), (52, 75), (40, 75),
    ):
        cv.p(ax, ay, C("cream", 5))
    # 5 Spread Fingers: thumb on left (40..41), index (43), middle (45..46), ring (48), pinky (50)
    # Thumb (x=40..42, y=72..74)
    cv.line(40, 72, 42, 74, C("red", 4))
    cv.p(40, 71, C("aka", 6))
    # Index finger (x=43, y=68..71)
    cv.vline(43, 68, 71, C("aka", 6))
    # Middle finger (x=45..46, y=67..71)
    cv.vline(45, 67, 71, C("aka", 7))
    cv.vline(46, 68, 71, C("red", 4))
    # Ring finger (x=48, y=68..71)
    cv.vline(48, 68, 71, C("aka", 6))
    # Little finger (x=50, y=69..72)
    cv.vline(50, 69, 72, C("red", 4))
    # Palm of hand (x=43..49, y=72..76)
    for y in range(72, 77):
        px0 = 43 if y < 76 else 44
        px1 = 49 if y < 76 else 48
        for x in range(px0, px1 + 1):
            if (x, y) == (46, 74):
                # Sacred spirit-eye dot in center of palm
                cv.p(x, y, C("yellow", 5))
            else:
                cv.p(x, y, C("red", 4 if y <= 74 else 3))

    # Divider Jade Diamond (x=55..56, y=71..72)
    cv.rect(55, 71, 56, 72, C("foliage", 5))

    # Right Pictogram (x=59..73, y=67..76): Crisp Golden-Ochre Primeval Sun-Spirit Spiral!
    spiral_pts = [
        # Outer top -> right -> bottom -> left -> inner turns -> center eye
        (63, 67, 4), (64, 67, 5), (65, 67, 5), (66, 67, 5), (67, 67, 5), (68, 67, 4),
        (69, 68, 4), (70, 69, 4), (71, 70, 4), (71, 71, 5), (71, 72, 5), (71, 73, 4),
        (70, 74, 4), (69, 75, 4), (68, 76, 4), (67, 76, 5), (66, 76, 5), (65, 76, 5), (64, 76, 4), (63, 76, 4),
        (62, 75, 4), (61, 74, 4), (60, 73, 5), (60, 72, 5), (60, 71, 5), (61, 70, 5),
        (62, 69, 5), (63, 69, 5), (64, 69, 5), (65, 69, 5), (66, 69, 5), (67, 69, 5),
        (68, 70, 5), (69, 71, 5), (69, 72, 5), (68, 73, 5), (67, 74, 5), (66, 74, 5), (65, 74, 5), (64, 74, 5),
        (63, 73, 5), (63, 72, 5), (64, 71, 5), (65, 71, 5), (66, 71, 5), (66, 72, 5),
    ]
    for sx, sy, st in spiral_pts:
        cv.p(sx, sy, C("orange", st) if st == 4 else C("yellow", 5))
    cv.p(65, 72, C("white", 6))

    # ------------------------------------------------------------------
    # E. Hanging Bone Wind-Chimes, Dark Torchlit Cave Mouth & Jade Crystals (y=60..105)
    # ------------------------------------------------------------------
    # Hanging Bone & Fang Wind-Chimes Under Left (x=14..28) & Right (x=83..97) Cliff Overhangs
    for bar_x0 in (14, 83):
        bar_x1 = bar_x0 + 14
        # Suspension vine cords
        cv.vline(bar_x0 + 3, 58, 63, C("wood", 2))
        cv.vline(bar_x1 - 3, 58, 63, C("wood", 2))
        # Driftwood crossbar (y=63..64)
        cv.rect(bar_x0, 63, bar_x1, 64, C("wood", 0))
        cv.hline(bar_x0 + 1, bar_x1 - 1, 63, C("cedar", 5))
        # 4 dangling bone/fang/jade wind-chime strands
        for ci, cx_ch in enumerate((bar_x0 + 2, bar_x0 + 6, bar_x0 + 10, bar_x0 + 13)):
            ch_len = (78, 83, 80, 75)[ci]
            for cy in range(65, ch_len + 1):
                if cy in (66, 72):
                    # Spirit-jade bead or red-ochre knot
                    cv.p(cx_ch, cy, C("foliage", 6) if ci % 2 == 0 else C("red", 4))
                elif cy >= ch_len - 3:
                    # Curved bleached raptor claw / hollow rib bone chime
                    cv.p(cx_ch, cy, C("cream", 6 if cy < ch_len else 4))
                    if cy == ch_len - 1:
                        cv.p(cx_ch + (1 if ci % 2 == 0 else -1), cy, C("cream", 5))
                else:
                    cv.p(cx_ch, cy, C("cream", 3 if cy % 2 == 0 else 5))

    # Dark Torchlit Sacred Cave Mouth Centered at South (`x=38..73`, y=80..104)
    for y in range(80, 104):
        dy = (y - 91.0) / 11.5
        for x in range(37, 75):
            dx = (x - 55.5) / 18.0
            r2 = dx * dx + (dy * dy if y < 91 else 0.0)
            if r2 > 1.0:
                continue
            if r2 > 0.74 or x in (37, 38, 73, 74):
                # Rugged carved stone cave arch stones with ochre runes
                if (y % 5 == 1) and (x in (39, 72)):
                    cv.p(x, y, C("red", 4))
                else:
                    cv.p(x, y, C("stone", 0 if r2 > 0.9 else (4 if x < 55 else 2)))
            else:
                # Deep receding cavern darkness + warm dancing torchlight on inner walls & floor
                depth = math.hypot((x - 55.5) / 13.0, (y - 95.0) / 12.0)
                if y >= 99:
                    cv.p(x, y, C("soil", 2) if abs(x - 55.5) > 6 else C("orange", 3))
                elif depth > 0.78 and y >= 86:
                    # Torchlight grazing the inner rock ribs
                    cv.p(x, y, C("red", 2 if y < 93 else 3))
                elif y >= 95 and abs(x - 55.5) <= 4.0:
                    # Subtle glowing shaman brazier deep inside the cave!
                    cv.p(x, y, C("foliage", 5) if abs(x - 55.5) <= 1.5 and y == 96 else C("teal", 2))
                else:
                    cv.p(x, y, C("ink", 0 if y < 92 else 1))

    # Flanking Ritual Skull-Topped Standing Torches (`x=30` & `x=81`, y=82..104, outside signSlot)
    draw_standing_torch(cv, 30, 82, 104, bone_post=True, skull_cup=True)
    draw_standing_torch(cv, 81, 82, 104, bone_post=True, skull_cup=True)

    # Glowing Spirit-Jade Crystal Clusters & Painted Shaman Offering Bowls at Cliff Foot (y=94..104)
    for jcx in (17, 94):
        for dx, h_sp in ((-3, 5), (0, 8), (3, 6)):
            for y in range(102 - h_sp, 103):
                cv.p(jcx + dx, y, C("foliage", 6 if y <= 103 - h_sp else 4))
                cv.p(jcx + dx + 1, y, C("foliage", 3 if y > 103 - h_sp else 5))
        # Red-clay offering bowl beside crystal
        bx_bowl = jcx + (7 if jcx < 56 else -8)
        cv.rect(bx_bowl - 2, 100, bx_bowl + 2, 103, C("brick", 0))
        cv.hline(bx_bowl - 1, bx_bowl + 1, 101, C("rooftile", 5))
        cv.hline(bx_bowl - 1, bx_bowl + 1, 100, C("yellow", 5))

    return cv


# ==============================================================================
# 4. CLAN HUNTER TIMBER-AND-THATCH LONGHOUSE (7x6 tiles = 112x96px)
#    signSlot: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_hunter_longhouse() -> Canvas:
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & River-Stone / Split-Log Sill Foundation (y=83..94)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 3, 88, 109, 94)

    for y in range(84, 92):
        inset = 1 if y >= 90 else 0
        x0, x1 = 6 + inset, 105 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (84, 91):
                cv.p(x, y, C("stone", 0))
            elif y in (85, 86):
                # Heavy horizontal split-cedar sill log resting on river stones
                cv.p(x, y, C("cedar", 5 if (y == 85 and x < 68) else 3))
            else:
                bx = (x + (4 if y >= 89 else 0)) % 8
                cv.p(x, y, C("stone", 1 if bx == 0 else (4 if x < 56 else 3)))

    # Welcoming Split-Log Hunter Porch Steps at Centered South Entrance (x=40..71, y=88..93)
    cv.rect(41, 87, 70, 90, C("darkwood", 0))
    cv.hline(42, 69, 88, C("cedar", 5))
    cv.hline(42, 69, 89, C("wood", 3))
    cv.rect(39, 90, 72, 93, C("darkwood", 0))
    cv.hline(40, 71, 91, C("cedar", 4))
    cv.hline(40, 71, 92, C("wood", 2))

    # ------------------------------------------------------------------
    # B. Timber Palisade Longhouse Wall, Stretched Pelts & Hunter Gear (y=46..85)
    # ------------------------------------------------------------------
    for y in range(46, 86):
        for x in range(8, 104):
            if x in (8, 103) or y == 85:
                cv.p(x, y, C("darkwood", 0))
            else:
                post_i = (x - 9) // 6
                px_m = (x - 9) % 6
                n = _hnoise(post_i, y // 5, 191)
                sun = 1 if x < 52 else (0 if x < 82 else -1)
                if px_m == 0:
                    cv.p(x, y, C("darkwood", 1))
                elif px_m == 1:
                    cv.p(x, y, C("cedar", max(2, min(6, 5 + sun))))
                elif px_m in (2, 3, 4):
                    ramp_w = "wood" if (post_i % 2 == 0) else "cedar"
                    cv.p(x, y, C(ramp_w, max(1, min(5, 3 + sun + (1 if n % 6 == 0 else 0)))))
                else:
                    cv.p(x, y, C("wood", max(1, 2 + sun)))

    # Heavy Sinew-Lashed Structural Log Pillars at Corners & Flanking Sign/Door
    for px0 in (8, 29, 80, 101):
        cv.rect(px0, 46, px0 + 2, 85, C("darkwood", 0))
        for y in range(47, 85):
            if y in (53, 64, 76):
                cv.hline(px0, px0 + 2, y, C("red", 3))
                cv.p(px0 + 1, y - 1, C("cha", 5))
            else:
                cv.p(px0 + 1, y, C("cedar", 5 if px0 < 56 else 4))

    # Stretched Spotted Saber-Cat & Deer Pelts Laced in Willow Frames on Left & Right Bays!
    # Left Bay: Stretched Spotted Saber-Cat Pelt Frame (x=11..27, y=49..67)
    cv.rect(11, 49, 27, 67, C("wood", 0))
    cv.rect(12, 50, 26, 66, C("cedar", 4))
    cv.rect(13, 51, 25, 65, C("darkwood", 1))
    for y in range(52, 65):
        for x in range(14, 25):
            # Scalloped stretched-hide silhouette with sinew lacing to outer frame
            dx = abs(x - 19.0)
            dy = abs(y - 58.0)
            if dx >= 4.5 and dy >= 4.8:
                if (x + y) % 2 == 0:
                    cv.p(x, y, C("cream", 4))
                continue
            # Spotted golden saber-cat fur pattern
            spot = ((x - 15) % 4 == 1 and (y - 53) % 4 == 1) or ((x - 15) % 4 == 3 and (y - 53) % 4 == 3)
            if spot:
                cv.p(x, y, C("darkwood", 1))
            elif dx <= 1.5:
                cv.p(x, y, C("cha", 6))
            else:
                cv.p(x, y, C("floorwood", 4 if x < 20 else 3))

    # Below Left Pelt: Warm Firelit Hunter Window (x=13..26, y=70..81)
    cv.rect(13, 70, 26, 81, C("darkwood", 0))
    cv.hline(12, 27, 70, C("cream", 4))
    for y in range(71, 80):
        for x in range(14, 26):
            if x == 19 or y == 75:
                cv.p(x, y, C("wood", 1))
            else:
                cv.p(x, y, C("yellow", 5 if y <= 74 else 4))

    # Right Bay: Warm Firelit Hunter Window (x=85..98, y=50..61) + Antler & Javelin Quiver Below!
    cv.rect(85, 50, 98, 61, C("darkwood", 0))
    cv.hline(84, 99, 50, C("cream", 4))
    for y in range(51, 60):
        for x in range(86, 98):
            if x == 91 or y == 55:
                cv.p(x, y, C("wood", 1))
            else:
                cv.p(x, y, C("orange", 5 if y <= 54 else 4))

    # Stretched Russet Deer Pelt & Smoked Meat Rack on Right Lower Wall (x=84..99, y=64..84)
    cv.rect(84, 64, 99, 77, C("wood", 0))
    cv.hline(85, 98, 65, C("cedar", 5))
    # Hanging smoked meat haunches & bone-tipped javelins leaning in woven quiver
    for mx in (87, 91, 95):
        cv.p(mx, 66, C("cream", 5))
        cv.rect(mx - 1, 67, mx + 1, 72, C("red", 3 if mx < 94 else 2))
        cv.p(mx - 1, 68, C("aka", 5))
        cv.p(mx, 73, C("cream", 5))
    # Woven reed quiver with 3 bone-tipped hunting spears at bottom right (x=87..98, y=75..86)
    cv.rect(89, 78, 97, 86, C("darkwood", 0))
    for y in range(79, 86):
        for x in range(90, 97):
            cv.p(x, y, C("straw", 4 if (x + y) % 2 == 0 else 2))
    for jx in (90, 93, 96):
        cv.vline(jx, 73, 78, C("cha", 5))
        cv.vline(jx, 71, 72, C("cream", 6))

    # ------------------------------------------------------------------
    # C. MODE-1 SIGNBOARD (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Crossed Bone-Spears & Curved Saber-Fang Clan Totem Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(33, 49, 78, 62, C("darkwood", 0))
    cv.rect(34, 50, 77, 61, C("cedar", 4))
    cv.hline(34, 77, 50, C("cedar", 6))
    cv.hline(34, 77, 61, C("wood", 2))
    # Rawhide sinew X-lashings at all 4 plaque corners
    for cx_l, cy_l in ((35, 51), (76, 51), (35, 60), (76, 60)):
        cv.p(cx_l, cy_l, C("red", 4))
        cv.p(cx_l + (1 if cx_l < 56 else -1), cy_l, C("cha", 6))

    # Dark smoked-leather totem background (x=36..75, y=51..60)
    for y in range(51, 61):
        for x in range(36, 76):
            if x in (36, 75) and y in (51, 60):
                continue
            cv.p(x, y, C("darkwood", 0 if (x + y) % 3 != 0 else 1))

    # Two Crisp Crossed Bone-Spears Spanning Plaque (x=39..72, y=51..60)
    # Spear 1: bottom-left (40, 59) -> top-right (71, 52)
    cv.line(40, 59, 69, 52, C("cha", 5))
    cv.line(41, 59, 69, 53, C("cha", 3))
    # Spear 2: bottom-right (71, 59) -> top-left (40, 52)
    cv.line(71, 59, 42, 52, C("cha", 5))
    cv.line(70, 59, 42, 53, C("cha", 3))

    # Barbed Bleached Bone Spearhead at Top-Left (x=38..43, y=51..54)
    for sx, sy, sc in (
        (38, 51, C("cream", 6)), (39, 51, C("cream", 6)), (40, 51, C("cream", 5)),
        (39, 52, C("cream", 6)), (40, 52, C("cream", 5)), (41, 52, C("cream", 4)),
        (40, 53, C("cream", 4)), (42, 51, C("cream", 5)), (43, 53, C("red", 4)),
    ):
        cv.p(sx, sy, sc)
    # Barbed Bleached Bone Spearhead at Top-Right (x=68..73, y=51..54)
    for sx, sy, sc in (
        (73, 51, C("cream", 6)), (72, 51, C("cream", 6)), (71, 51, C("cream", 5)),
        (72, 52, C("cream", 6)), (71, 52, C("cream", 5)), (70, 52, C("cream", 4)),
        (71, 53, C("cream", 4)), (69, 51, C("cream", 5)), (68, 53, C("red", 4)),
    ):
        cv.p(sx, sy, sc)

    # Central Curved Saber-Tooth Tiger Fang Trophy Over Spear Crossing (x=51..60, y=51..60)
    # Red-ochre & sinew root socket at top (x=52..57, y=51..53)
    cv.rect(52, 51, 57, 52, C("red", 4))
    cv.hline(53, 56, 51, C("aka", 6))
    # Sweeping curved ivory saber-fang blade tapering to razor tip at (59, 60)
    fang_rows = [
        (53, 52, 57, 6),
        (54, 52, 57, 6),
        (55, 53, 58, 6),
        (56, 53, 58, 6),
        (57, 54, 58, 5),
        (58, 55, 59, 5),
        (59, 57, 59, 6),
        (60, 58, 59, 6),
    ]
    for fy, fx0, fx1, ft in fang_rows:
        for fx in range(fx0, fx1 + 1):
            cv.p(fx, fy, C("cream", ft if fx <= fx0 + 1 else max(3, ft - 2)))

    # ------------------------------------------------------------------
    # D. Centered South Entrance Crowned with Giant Stag Antlers (y=64..88)
    # ------------------------------------------------------------------
    # Heavy Split-Timber Hunter Doorway (`x=43..68`, y=67..86, cleanly below y=63 signSlot)
    cv.rect(43, 67, 68, 86, C("darkwood", 0))
    cv.rect(44, 68, 46, 85, C("cedar", 4))
    cv.rect(65, 68, 67, 85, C("cedar", 3))
    cv.rect(44, 68, 67, 70, C("cedar", 5))
    # Double split-plank & stretched-hide doors with warm hearth crack & bone handles
    for y in range(71, 86):
        for x in range(47, 65):
            if x in (55, 56):
                cv.p(x, y, C("orange", 4) if (x == 55 and 74 <= y <= 82) else C("darkwood", 0))
            elif y in (73, 81):
                # Sinew-lashed horizontal cross-battens
                cv.p(x, y, C("cha", 5 if x < 56 else 4))
            else:
                cv.p(x, y, C("wood", 4 if (x % 3 == 0) else (3 if x < 56 else 2)))
    # Bone door handles
    cv.vline(53, 76, 78, C("cream", 6))
    cv.vline(58, 76, 78, C("cream", 5))

    # Wide Bleached Megaloceros / Stag Antler Rack Mounted Over Door Lintel (x=42..69, y=64..69)
    cv.rect(53, 66, 58, 69, C("cream", 5))
    cv.hline(54, 57, 66, C("cream", 6))
    cv.p(54, 68, C("ink", 0))
    cv.p(57, 68, C("ink", 0))
    for side in (-1, 1):
        base_x = 55 if side == -1 else 56
        for step in range(1, 12):
            ax = base_x + side * step
            ay = min(68, 68 - (step // 4))
            cv.p(ax, ay, C("cream", 6 if side == -1 else 5))
            cv.p(ax, ay + 1, C("cream", 3))
            if step in (4, 7, 10):
                # Upward antler tines starting at y=64 (never entering signSlot y=48..63)
                cv.vline(ax, max(64, ay - 2), ay - 1, C("cream", 6))

    # ------------------------------------------------------------------
    # E. 3/4 Bundled Palm/Fern & Straw Thatch Ridge Roof Lashed with Sinew (y=2..47)
    # ------------------------------------------------------------------
    cv.darken_rect(8, 46, 103, 47, steps=2)

    # 4 Layered Tiers of Bundled Golden-Reed & Emerald-Palm/Fern Frond Thatch (y=10..46)
    for y in range(10, 47):
        t = (y - 10) / 36.0
        rx0 = int(round(13 - t * 9))
        rx1 = int(round(98 + t * 9))
        tier = (y - 10) // 9
        ry_t = (y - 10) % 9
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 46:
                cv.p(x, y, C("straw", 0))
                continue

            bundle_w = 5
            bx = (x + (2 if tier % 2 == 1 else 0)) % bundle_w
            bundle_id = (x + (2 if tier % 2 == 1 else 0)) // bundle_w
            n = _hnoise(bundle_id, tier, 211)
            sun = 1 if (x < 54 and y < 30) else (0 if x < 82 else -1)

            # Tier 1 & Tier 3 weave lush green jungle palm/fern fronds into the golden reed thatch!
            is_fern_bundle = (tier in (1, 2) and (bundle_id % 3 == 0)) or (ry_t in (5, 6) and (bundle_id % 4 == 1))

            if ry_t == 8:
                # Deep scalloped shadow under each thick thatch bundle butt
                cv.p(x, y, C("darkwood", 1) if bx == 0 else C("straw", 0))
            elif ry_t == 3:
                # Horizontal lashed sapling purlin pole + red-ochre sinew X-bindings!
                if (x % 8) in (0, 1):
                    cv.p(x, y, C("red", 4 if sun >= 0 else 3))
                else:
                    cv.p(x, y, C("cedar", max(2, 4 + sun)))
            elif bx == 0:
                # Crease between adjacent tied thatch bundles
                cv.p(x, y, C("midori", 1) if is_fern_bundle else C("straw", max(1, 1 + sun)))
            else:
                if is_fern_bundle:
                    tone = max(2, min(6, 4 + sun + (1 if bx == 2 else 0)))
                    cv.p(x, y, C("midori" if n % 2 == 0 else "moss", min(len(R["moss"]) - 1, tone)))
                else:
                    tone = max(2, min(5, 3 + sun + (1 if (bx in (1, 2) and ry_t <= 2) else 0)))
                    cv.p(x, y, C("straw" if n % 3 != 0 else "yellow", tone))

    # Trophy Antlers & Drying Furs Hanging Straight Off Left & Right Roof Eaves (y=43..49)
    for ex in (18, 93):
        cv.rect(ex - 3, 44, ex + 3, 48, C("cha", 5))
        cv.hline(ex - 2, ex + 2, 45, C("cream", 5))
        cv.vline(ex - 4, 42, 45, C("cream", 6))
        cv.vline(ex + 4, 42, 45, C("cream", 5))

    # Heavy Sinew-Lashed Timber Ridgepole Across Roof Crown (x=11..100, y=7..11)
    cv.rect(11, 7, 100, 11, C("darkwood", 0))
    cv.hline(12, 99, 8, C("cedar", 6))
    cv.hline(12, 99, 9, C("cedar", 4))
    cv.hline(12, 99, 10, C("wood", 2))
    # Thick X-lashed rawhide & red-ochre bindings every 10px along ridgepole
    for lx in range(18, 96, 10):
        cv.p(lx, 8, C("red", 4))
        cv.p(lx + 1, 9, C("red", 4))
        cv.p(lx + 1, 8, C("cream", 5))
        cv.p(lx, 9, C("cream", 4))

    # Crossed Timber Gable-Horn Finials + Bleached Skull Totems at Left & Right Ridge Ends!
    for gx in (14, 97):
        # Crossed cedar gable poles (y=2..11)
        cv.line(gx - 4, 2, gx + 3, 11, C("cedar", 5))
        cv.line(gx + 4, 2, gx - 3, 11, C("cedar", 4))
        cv.p(gx - 4, 2, C("cream", 6))
        cv.p(gx + 4, 2, C("cream", 6))
        # Red-ochre binding + small raptor/boar skull at crossing (gx, 6)
        cv.rect(gx - 1, 5, gx + 1, 7, C("cream", 6))
        cv.p(gx, 4, C("red", 4))

    return cv


# ==============================================================================
# METADATA & VERIFICATION CLI
# ==============================================================================
METADATA_F17 = [
    {
        "id": "pr-f18-bld-mammoth-chieftain-hall",
        "name": "매머드 엄니 족장 대집회소",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "prehistoric",
            "building",
            "chieftain",
            "mammoth",
            "tusk",
            "lodge",
            "totem",
        ],
        "description": "거대한 탈색 매머드 갈비뼈 아치와 쌍엄니가 꿰맨 가죽 지붕을 감싸고, 적토 문양 상인방과 매머드 두개골·태양창 픽토그램 토템 현판 및 횃불 남향 출입구를 갖춘 족장 대집회소",
    },
    {
        "id": "pr-f18-bld-obsidian-flint-smithy",
        "name": "흑요석 화산암 석기 대장간",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "prehistoric",
            "building",
            "smithy",
            "forge",
            "obsidian",
            "flint",
            "kiln",
        ],
        "description": "현무암 판석과 억새 초가 지붕 위로 용암 숯불이 타오르는 붉은 점토 가마 굴뚝과 흑요석 결정이 솟아 있고, 석기 날 선반과 흑요석 주먹도끼·불꽃 픽토그램 현판이 달린 원시 석기 대장간",
    },
    {
        "id": "pr-f18-bld-shaman-spirit-cave",
        "name": "주술사 정령 바위동굴 성소",
        "type": "building",
        "w": 7,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 3, "h": 1},
        "tags": [
            "prehistoric",
            "building",
            "shaman",
            "sanctuary",
            "cave",
            "triceratops",
            "petroglyph",
        ],
        "description": "이끼 낀 원시 절벽 처마 위에 거대한 트리케라톱스 두개골 왕관이 얹혀 있고, 뼈 풍경과 적토 손바닥·정령 나선 암각화 현판 및 횃불이 밝히는 동굴 입구를 갖춘 주술사 성소",
    },
    {
        "id": "pr-f18-bld-hunter-longhouse",
        "name": "부족 사냥꾼 통나무 초가 장옥",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "prehistoric",
            "building",
            "hunter",
            "longhouse",
            "thatch",
            "pelt",
            "antler",
        ],
        "description": "힘줄로 단단히 묶은 야자·양치초가 3/4 용마루 지붕과 처마의 말리는 모피·사슴뿔 장식, 교차한 뼈창·검치 송곳니 픽토그램 토템 현판이 있는 부족 사냥꾼 장옥",
    },
]

BUILDERS = [
    ("pr-f18-bld-mammoth-chieftain-hall.png", build_mammoth_chieftain_hall, (128, 112)),
    ("pr-f18-bld-obsidian-flint-smithy.png", build_obsidian_flint_smithy, (96, 96)),
    ("pr-f18-bld-shaman-spirit-cave.png", build_shaman_spirit_cave, (112, 112)),
    ("pr-f18-bld-hunter-longhouse.png", build_hunter_longhouse, (112, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_f17.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f17_pr_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F17, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F17)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
