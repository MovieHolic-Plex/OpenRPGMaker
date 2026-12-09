#!/usr/bin/env python3
"""Wild-Frontier Wave 5 — Batch 5: 12 Environmental 4–6 Frame Looping Tile Animations.

Authors 12 lush, smooth, seamlessly looping 3/4 pixel-art environmental animation strips
strictly locked 100% to `harness/object-gen-v2/palettes/fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha `0|255` ONLY):

  1. `anim-campfire-cookpot`      (2x2T = 32x32, 4f @ 7fps, strip 128x32)
  2. `anim-sheikah-blue-brazier`  (1x2T = 16x32, 4f @ 8fps, strip  64x32)
  3. `anim-royal-wall-torch`      (1x2T = 16x32, 4f @ 8fps, strip  64x32)
  4. `anim-waterfall-cascade`     (2x3T = 32x48, 4f @ 9fps, strip 128x48)
  5. `anim-crystal-water-shimmer` (1x1T = 16x16, 4f @ 5fps, strip  64x16)
  6. `anim-lava-bubble-vent`      (2x2T = 32x32, 4f @ 6fps, strip 128x32)
  7. `anim-hotspring-steam`       (2x2T = 32x32, 4f @ 5fps, strip 128x32)
  8. `anim-fairy-motes`           (2x2T = 32x32, 6f @ 7fps, strip 192x32)
  9. `anim-korok-petal-swirl`     (2x2T = 32x32, 6f @ 7fps, strip 192x32)
 10. `anim-malice-eye-pulse`      (2x2T = 32x32, 4f @ 6fps, strip 128x32)
 11. `anim-windmill-blades`       (2x2T = 32x32, 4f @ 6fps, strip 128x32)
 12. `anim-shrine-teleporter-pad` (2x2T = 32x32, 6f @ 8fps, strip 192x32)

Outputs:
  - `tiledata/wild-frontier/animations/<slug>.png`
  - `tiledata/wild-frontier/animations/manifest.json`
  - 4x Visual QA frame-by-frame sheet (`w5_b5_env_animations_4x.png`)
  - 3x Animated 4x3 live preview GIF (`w5_b5_env_animations_preview.gif`)
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "animations"

VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w5_vqa"
)
QA_SHEET_PATH = VQA_DIR / "w5_b5_env_animations_4x.png"
PREVIEW_GIF_PATH = VQA_DIR / "w5_b5_env_animations_preview.gif"

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


R: Ramps = load_ramps()


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps = R):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_shadow(
        self, cx: float, cy: float, rx: float, ry: float, core: RGBA, rim: RGBA
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    self.put(x, y, core)
                elif d <= 1.0 and ((x + y) % 2 == 0 or d <= 0.86):
                    self.put(x, y, rim)


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def pack_strip(frames: list[Image.Image]) -> Image.Image:
    w, h = frames[0].size
    strip = Image.new("RGBA", (w * len(frames), h), CLEAR)
    for idx, frm in enumerate(frames):
        assert frm.size == (w, h)
        strip.paste(frm, (idx * w, 0))
    return strip


def _dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _dist_polyline(px: float, py: float, pts: list[tuple[float, float]]) -> float:
    return min(
        _dist_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        for i in range(len(pts) - 1)
    )


# ==============================================================================
# 1. `anim-campfire-cookpot` (2x2T = 32x32, 4f @ 7fps, mode="landmark", og="front_prop")
#    Traveler's stone-ringed campfire with flickering orange-gold flames beneath
#    a bubbling cast-iron cooking pot & rising white steam puffs!
# ==============================================================================
def build_anim_campfire_cookpot() -> list[Image.Image]:
    frames: list[Image.Image] = []
    for f in range(4):
        cv = PixCanvas(32, 32)
        c = cv.c

        # Grounded shadow & ash pit
        cv.ellipse_shadow(15.0, 25.5, 12.2, 5.2, c("kuro", 0), c("asphalt", 0))
        for y in range(20, 29):
            for x in range(6, 25):
                d = ((x - 15.0) / 8.8) ** 2 + ((y - 24.5) / 3.8) ** 2
                if d <= 1.0:
                    if d < 0.48:
                        # Glowing coal bed pulsing with frame f
                        pulse = (x + y + f) % 3
                        col = c("red", 3) if pulse == 0 else (c("brick", 3) if pulse == 1 else c("orange", 3))
                    elif d < 0.78:
                        col = c("brick", 1) if (x + y) % 2 == 0 else c("cha", 1)
                    else:
                        col = c("kuro", 0)
                    cv.put(x, y, col)

        def draw_cobble(cx0: int, cy0: int, cw: int, ch: int, warm_side: str) -> None:
            glow_boost = (f in (0, 2) and warm_side == "L") or (f in (1, 3) and warm_side == "R") or warm_side == "C"
            for dy in range(ch):
                for dx in range(cw):
                    if cw >= 4 and ch >= 3 and dx in (0, cw - 1) and dy in (0, ch - 1):
                        continue
                    px, py = cx0 + dx, cy0 + dy
                    is_edge = dx in (0, cw - 1) or dy in (0, ch - 1)
                    if dy == ch - 1:
                        col = c("stone", 0)
                    elif warm_side == "N" and dy == ch - 2:
                        col = c("orange", 2) if glow_boost else c("brick", 2)
                    elif warm_side == "L" and dx == cw - 1:
                        col = c("orange", 3) if glow_boost else c("rooftile", 3)
                    elif warm_side == "R" and dx == 0:
                        col = c("orange", 3) if glow_boost else c("rooftile", 3)
                    elif warm_side == "S" and dy == 0:
                        col = c("orange", 3) if (f % 2 == (dx % 2)) else c("rooftile", 4)
                    elif is_edge and dx == cw - 1:
                        col = c("stone", 1)
                    elif dx <= 1 and dy <= 1:
                        col = c("stone", 5) if (dx == 0 and dy == 0) else c("concrete", 4)
                    else:
                        col = c("stone", 3) if (dx + dy) % 2 == 0 else c("concrete", 2)
                    cv.put(px, py, col)

        # Back stone ring
        draw_cobble(8, 19, 4, 3, "N")
        draw_cobble(13, 18, 5, 3, "N")
        draw_cobble(18, 19, 4, 3, "N")
        draw_cobble(5, 21, 4, 3, "L")
        draw_cobble(21, 21, 4, 3, "R")

        # Crossed burning logs & hot embers under pot
        cv.line(8, 25, 20, 22, c("wood", 3))
        cv.line(8, 26, 20, 23, c("darkwood", 1))
        cv.line(10, 22, 21, 25, c("wood", 4))
        cv.line(10, 23, 21, 26, c("wood", 1))
        cv.put(8, 25, c("cedar", 4))
        cv.put(21, 25, c("cedar", 3))

        # Flickering lower & side flames licking around & beneath the pot (4 distinct frames!)
        flame_patterns: list[list[tuple[int, int, RGBA]]] = [
            # f0: left tongue surges high up pot cheek, center roaring gold, right medium lick
            [
                (7, 19, c("red", 3)), (7, 20, c("orange", 4)), (8, 20, c("yellow", 4)), (9, 21, c("orange", 5)),
                (6, 17, c("red", 4)), (7, 17, c("orange", 4)), (7, 18, c("yellow", 4)), (6, 16, c("red", 3)),
                (10, 22, c("orange", 4)), (11, 22, c("yellow", 5)), (12, 23, c("yellow", 5)),
                (13, 23, c("cream", 6)), (14, 23, c("cream", 6)), (15, 23, c("yellow", 5)),
                (16, 23, c("orange", 5)), (17, 22, c("orange", 4)), (18, 22, c("orange", 3)),
                (11, 24, c("orange", 4)), (12, 24, c("yellow", 4)), (14, 24, c("yellow", 5)),
                (15, 24, c("orange", 4)), (17, 24, c("red", 4)),
                (22, 20, c("orange", 4)), (22, 19, c("red", 4)), (23, 19, c("red", 3)),
                (6, 14, c("yellow", 4)),  # spark left
            ],
            # f1: center-left & right tongue flare tall up pot cheek, hot core shifts right
            [
                (7, 20, c("red", 4)), (8, 20, c("orange", 4)), (7, 19, c("orange", 3)),
                (10, 23, c("orange", 4)), (11, 23, c("orange", 5)), (12, 22, c("yellow", 4)),
                (13, 23, c("yellow", 5)), (14, 22, c("cream", 6)), (15, 23, c("cream", 6)),
                (16, 22, c("yellow", 5)), (17, 23, c("yellow", 5)), (18, 22, c("orange", 4)),
                (19, 22, c("orange", 4)), (12, 24, c("orange", 4)), (14, 24, c("yellow", 4)),
                (16, 24, c("yellow", 5)), (18, 24, c("orange", 3)),
                (22, 20, c("yellow", 4)), (22, 19, c("orange", 4)), (23, 18, c("orange", 4)),
                (22, 18, c("yellow", 4)), (23, 17, c("red", 4)), (22, 16, c("red", 3)),
                (24, 14, c("yellow", 4)),  # spark right
            ],
            # f2: twin balanced lateral flame tongues + roaring center ember flare
            [
                (6, 19, c("red", 4)), (7, 19, c("orange", 4)), (7, 18, c("orange", 4)),
                (6, 18, c("red", 3)), (8, 21, c("yellow", 4)), (9, 22, c("orange", 4)),
                (11, 23, c("yellow", 5)), (12, 23, c("orange", 5)), (13, 22, c("yellow", 5)),
                (14, 23, c("cream", 6)), (15, 22, c("cream", 6)), (16, 23, c("yellow", 5)),
                (17, 23, c("orange", 4)), (18, 23, c("red", 4)),
                (13, 24, c("cream", 6)), (14, 24, c("yellow", 5)), (15, 24, c("yellow", 4)),
                (11, 24, c("orange", 4)), (17, 24, c("orange", 3)),
                (22, 20, c("orange", 4)), (23, 19, c("orange", 3)), (22, 18, c("red", 4)),
                (8, 15, c("orange", 4)), (23, 15, c("red", 4)),
            ],
            # f3: left & center-right swirl, low broad golden-crimson bed
            [
                (7, 20, c("orange", 4)), (6, 19, c("red", 3)), (7, 18, c("red", 4)),
                (8, 19, c("orange", 3)), (10, 22, c("orange", 4)),
                (11, 22, c("orange", 5)), (12, 23, c("cream", 6)), (13, 23, c("yellow", 5)),
                (14, 23, c("yellow", 4)), (15, 23, c("yellow", 5)), (16, 23, c("cream", 6)),
                (17, 22, c("yellow", 5)), (18, 22, c("orange", 4)), (19, 21, c("orange", 3)),
                (12, 24, c("yellow", 5)), (13, 24, c("orange", 4)), (15, 24, c("orange", 5)),
                (16, 24, c("yellow", 4)),
                (22, 20, c("orange", 3)), (23, 20, c("red", 4)), (22, 19, c("red", 3)),
                (7, 15, c("yellow", 5)),  # rising left ember
            ],
        ]
        for fx, fy, fcol in flame_patterns[f]:
            cv.put(fx, fy, fcol)

        # Suspension hook chain behind pot mouth
        for y in range(5, 10):
            cv.put(15, y, c("steel", 3) if y % 2 == 0 else c("kuro", 1))

        # Cast-iron cooking pot body (x=8..21, y=12..21) with warm firelight under-belly
        pot_spans = {
            13: (9, 21),
            14: (8, 22),
            15: (8, 22),
            16: (8, 22),
            17: (8, 22),
            18: (9, 21),
            19: (10, 20),
            20: (11, 19),
            21: (13, 17),
        }
        warm_shift = (f % 2)
        for y, (x0, x1) in pot_spans.items():
            for x in range(x0, x1 + 1):
                is_edge = x in (x0, x1)
                if y == 21:
                    col = c("rooftile", 2 + warm_shift) if 14 <= x <= 16 else c("kuro", 0)
                elif y == 20 and 12 <= x <= 18:
                    col = c("brick", 2) if (x + f) % 2 == 0 else c("cha", 1)
                elif is_edge:
                    col = c("cha", 2) if (y >= 18 and ((x == x0 and f in (0, 3)) or (x == x1 and f in (1, 2)))) else c("kuro", 0)
                elif x in (x0 + 1, x0 + 2) and y in (15, 16):
                    col = c("steel", 4) if (x == x0 + 2 and y == 15) else c("steel", 3)
                elif x <= 13:
                    col = c("kuro", 3) if y <= 16 else c("kuro", 2)
                elif x <= 17:
                    col = c("kuro", 2)
                else:
                    col = c("kuro", 1)
                cv.put(x, y, col)

        # Side iron pot lug handles
        for hx, hy in ((7, 14), (7, 15), (23, 14), (23, 15)):
            cv.put(hx, hy, c("steel", 3) if hx == 7 else c("kuro", 1))
        cv.put(7, 13, c("steel", 4))
        cv.put(23, 13, c("steel", 2))

        # 3/4 Elliptical Pot Rim & Bubbling Golden Stew Surface! (y=10..15, x=8..22)
        for y in range(10, 16):
            for x in range(8, 23):
                d_out = ((x - 15.0) / 7.0) ** 2 + ((y - 12.3) / 2.6) ** 2
                d_in = ((x - 15.0) / 5.5) ** 2 + ((y - 12.4) / 1.75) ** 2
                if d_in <= 1.0:
                    # Rich simmering golden-orange curry/stew broth
                    col = c("orange", 3) if (x + y) % 2 == 0 else c("orange", 4)
                    if y <= 11:
                        col = c("orange", 2)
                    cv.put(x, y, col)
                elif d_out <= 1.0:
                    if y <= 11:
                        col = c("steel", 4) if x <= 15 else c("steel", 2)
                    elif y >= 14:
                        col = c("steel", 5) if 11 <= x <= 17 else c("steel", 3)
                    elif x <= 10:
                        col = c("steel", 5)
                    elif x >= 20:
                        col = c("kuro", 1)
                    else:
                        col = c("kuro", 3)
                    cv.put(x, y, col)

        # Animated simmering stew bubbles inside the pot (f0..f3)
        stew_bubbles: list[list[tuple[int, int, RGBA]]] = [
            [(12, 12, c("cream", 6)), (13, 12, c("yellow", 4)), (17, 13, c("yellow", 5))],
            [(12, 12, c("yellow", 4)), (15, 12, c("cream", 6)), (16, 12, c("yellow", 5)), (18, 12, c("yellow", 4))],
            [(14, 13, c("yellow", 5)), (17, 12, c("cream", 6)), (18, 12, c("yellow", 5)), (11, 13, c("yellow", 4))],
            [(13, 13, c("cream", 6)), (15, 12, c("yellow", 4)), (17, 13, c("orange", 5)), (11, 12, c("yellow", 5))],
        ]
        for bx, by, bcol in stew_bubbles[f]:
            cv.put(bx, by, bcol)

        # Wire bail handle arch
        for bx, by in ((9, 11), (10, 9), (11, 8), (13, 8), (17, 8), (19, 8), (20, 9), (21, 11)):
            cv.put(bx, by, c("steel", 4) if bx < 15 else c("steel", 2))
        cv.put(15, 7, c("steel", 5))
        cv.put(15, 8, c("steel", 4))

        # Front stone ring cobbles (drawn in front of fire base for 3/4 depth)
        draw_cobble(4, 24, 4, 3, "L")
        draw_cobble(22, 24, 4, 3, "R")
        draw_cobble(8, 26, 4, 3, "S")
        draw_cobble(18, 26, 4, 3, "S")
        draw_cobble(13, 27, 5, 3, "S")

        # Tripod wooden legs straddling the campfire
        for step in range(25):
            t = step / 24.0
            lx = round(15 - t * 12.5)
            ly = round(3 + t * 24.0)
            cv.put(lx, ly, c("cedar", 4) if step % 4 != 0 else c("cedar", 5))
            cv.put(lx + 1, ly, c("wood", 2))
            rx = round(15 + t * 12.0)
            ry = round(3 + t * 23.5)
            cv.put(rx, ry, c("wood", 4) if ry < 20 else c("wood", 3))
            cv.put(rx + 1, ry, c("wood", 1))
        for lx in range(14, 17):
            cv.put(lx, 3, c("straw", 5) if lx == 15 else c("straw", 4))
            cv.put(lx, 4, c("straw", 3))

        # Rising white steam puffs curling upward in front of tripod & above pot mouth (4-frame loop!)
        steam_frames: list[list[tuple[int, int, RGBA]]] = [
            [
                # Fresh plump puff rising from pot mouth (y=9..11, x=11..13)
                (12, 11, c("coolwhite", 4)), (11, 10, c("coolwhite", 5)), (12, 10, c("white", 6)),
                (13, 10, c("coolwhite", 5)), (12, 9, c("white", 6)), (13, 9, c("coolwhite", 4)),
                # Mid curling cloudlet puff (y=5..7, x=17..19)
                (17, 7, c("coolwhite", 4)), (17, 6, c("coolwhite", 5)), (18, 6, c("white", 6)),
                (19, 6, c("coolwhite", 5)), (18, 5, c("white", 6)), (19, 5, c("coolwhite", 4)),
                # High dissipating wisp (y=1..2, x=10..12)
                (10, 2, c("coolwhite", 4)), (11, 1, c("coolwhite", 5)), (12, 1, c("white", 6)),
            ],
            [
                # Puff A climbs to y=7..9 (x=10..12)
                (11, 9, c("coolwhite", 4)), (10, 8, c("coolwhite", 5)), (11, 8, c("white", 6)),
                (12, 8, c("coolwhite", 5)), (11, 7, c("white", 6)), (12, 7, c("coolwhite", 4)),
                # Puff B climbs to y=3..5 (x=18..20)
                (18, 5, c("coolwhite", 4)), (18, 4, c("coolwhite", 5)), (19, 4, c("white", 6)),
                (20, 4, c("coolwhite", 4)), (19, 3, c("coolwhite", 5)),
                # High wisp vanishes at y=0 + nascent wisp at right rim y=10..11
                (11, 0, c("coolwhite", 4)),
                (16, 11, c("coolwhite", 4)), (17, 10, c("coolwhite", 5)),
            ],
            [
                # Puff A climbs to y=5..7 (x=10..12)
                (11, 7, c("coolwhite", 4)), (10, 6, c("coolwhite", 5)), (11, 6, c("white", 6)),
                (12, 6, c("coolwhite", 5)), (10, 5, c("white", 6)), (11, 5, c("coolwhite", 4)),
                # Puff B dissipates at y=1..2 (x=19..20)
                (19, 2, c("coolwhite", 5)), (20, 1, c("coolwhite", 4)), (18, 2, c("coolwhite", 4)),
                # New right puff swells at y=8..10 (x=16..18)
                (16, 10, c("coolwhite", 4)), (16, 9, c("coolwhite", 5)), (17, 9, c("white", 6)),
                (18, 9, c("coolwhite", 5)), (17, 8, c("white", 6)),
            ],
            [
                # Puff A climbs to y=2..4 (x=10..12)
                (10, 4, c("coolwhite", 4)), (10, 3, c("coolwhite", 5)), (11, 3, c("white", 6)),
                (12, 3, c("coolwhite", 4)), (11, 2, c("coolwhite", 5)),
                # Puff B last mote at y=0
                (20, 0, c("coolwhite", 4)),
                # Right puff climbs to y=6..8 (x=17..19)
                (17, 8, c("coolwhite", 4)), (17, 7, c("coolwhite", 5)), (18, 7, c("white", 6)),
                (19, 7, c("coolwhite", 5)), (18, 6, c("white", 6)), (17, 6, c("coolwhite", 4)),
                # Fresh left wisp emerges at y=11
                (12, 11, c("coolwhite", 5)), (13, 11, c("white", 6)),
            ],
        ]
        for sx, sy, scol in steam_frames[f]:
            cv.put(sx, sy, scol)

        frames.append(cv.im)
    return frames


# ==============================================================================
# 2. `anim-sheikah-blue-brazier` (1x2T = 16x32, 4f @ 8fps, mode="tall_1w", og="front_prop")
#    Carved dark Sheikah stone pedestal torch ablaze with undulating luminous
#    cyan-turquoise blue flame & floating sparks!
# ==============================================================================
def build_anim_sheikah_blue_brazier() -> list[Image.Image]:
    frames: list[Image.Image] = []
    for f in range(4):
        cv = PixCanvas(16, 32)
        c = cv.c

        # Grounded SE Contact Shadow (y=26..31)
        for y in range(26, 32):
            for x in range(2, 16):
                dx = (x - 8.5) / 6.8
                dy = (y - 28.8) / 2.6
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    cv.put(x, y, c("kuro", 0) if d2 < 0.74 else c("ink", 0))

        # Stepped Ancient Basalt Plinth Base (y=25..30)
        for y in range(27, 31):
            for x in range(2, 14):
                if y == 30 and x in (2, 13):
                    continue
                if y == 27:
                    col = c("cream", 4) if x <= 3 else (c("concrete", 4) if x <= 5 else (c("ibushi", 4) if x <= 8 else (c("straw", 2) if x >= 12 else c("pavement", 3))))
                elif x == 2:
                    col = c("stone", 3) if y == 28 else c("soil", 2)
                elif x == 13 or y == 30:
                    col = c("kuro", 0)
                elif y == 29 and x in (3, 4):
                    col = c("foliage", 3) if x == 3 else c("moss", 3)
                else:
                    col = c("pavement", 3) if x <= 5 else (c("pavement", 2) if x <= 9 else c("kuro", 2))
                cv.put(x, y, col)

        for x in range(3, 13):
            cv.put(x, 25, c("cream", 4) if x <= 6 else (c("straw", 3) if x <= 9 else c("flagstone", 2)))
            cv.put(x, 26, c("pavement", 3) if x <= 6 else (c("kuro", 2) if x <= 10 else c("kuro", 0)))
        cv.put(3, 28, c("foliage", 4))
        cv.put(4, 28, c("moss", 4))

        # Tapered Carved Stone Pillar with Pulsing Cyan Sheikah Eye Emblem (y=17..24)
        eye_bright = f in (1, 2)
        for y in range(17, 25):
            for x in range(4, 12):
                if x == 4:
                    col = c("cream", 3) if y in (18, 23) else c("ibushi", 4)
                elif x == 11:
                    col = c("straw", 1) if y in (18, 23) else c("kuro", 0)
                elif y == 17:
                    col = c("teal", 3 if eye_bright else 2) if 6 <= x <= 9 else c("kuro", 0)
                elif 19 <= y <= 23 and 6 <= x <= 9:
                    if y == 20 and x in (7, 8):
                        col = c("white", 6) if eye_bright else c("coolwhite", 5)
                    elif (y == 20 and x in (6, 9)) or (y in (19, 21) and x in (7, 8)):
                        col = c("glass", 6 if eye_bright else 5)
                    elif y == 22 and x in (7, 8):
                        col = c("teal", 5 if eye_bright else 4)
                    else:
                        col = c("tile", 1)
                else:
                    col = c("pavement", 3) if x == 5 else (c("kuro", 2) if x <= 9 else c("kuro", 1))
                cv.put(x, y, col)

        # Flared Stone & Bronze Lantern Bowl (y=12..16)
        for y in range(12, 17):
            x0 = 3 if y == 16 else 2
            x1 = 12 if y == 16 else 13
            for x in range(x0, x1 + 1):
                if y == 16:
                    col = c("straw", 3) if x <= 6 else (c("flagstone", 2) if x <= 9 else c("kuro", 0))
                elif y == 15:
                    col = c("cream", 4) if x <= 5 else (c("straw", 3) if x <= 9 else (c("straw", 1) if x < 13 else c("kuro", 0)))
                elif x == x0:
                    col = c("ibushi", 5) if y <= 13 else c("concrete", 3)
                elif x == x1:
                    col = c("kuro", 1) if y == 12 else c("kuro", 0)
                elif y in (12, 13) and 4 <= x <= 11:
                    if y == 12 and 6 <= x <= 9:
                        col = c("white", 6) if x in (7, 8) else c("glass", 6)
                    elif 5 <= x <= 10:
                        col = c("glass", 6) if y == 12 else c("teal", 4)
                    else:
                        col = c("blue", 3)
                elif y == 12:
                    col = c("glass", 5 if f % 2 == 0 else 4)
                else:
                    if 6 <= x <= 9:
                        col = c("glass", 4) if x <= 7 else c("teal", 3 if eye_bright else 2)
                    else:
                        col = c("concrete", 3) if x <= 5 else (c("pavement", 2) if x <= 9 else c("kuro", 2))
                cv.put(x, y, col)

        # Twin Curved Sheikah Horn Prongs cradling the bowl (x=1..2 and x=13..14, y=8..13)
        horn_glow_l = c("glass", 6 if f == 0 else 5)
        horn_glow_r = c("glass", 6 if f == 2 else 4)
        for hx, hy, hcol in [
            (2, 8, horn_glow_l), (1, 9, c("ibushi", 5)), (2, 9, c("glass", 4)),
            (1, 10, c("ibushi", 4)), (2, 10, c("pavement", 3)), (1, 11, c("pavement", 3)),
            (2, 11, c("pavement", 2)), (2, 12, c("ibushi", 4)),
            (13, 8, horn_glow_r), (13, 9, c("teal", 3)), (14, 9, c("pavement", 2)),
            (13, 10, c("pavement", 2)), (14, 10, c("kuro", 2)), (13, 11, c("kuro", 2)),
            (14, 11, c("kuro", 0)), (13, 12, c("kuro", 1)),
        ]:
            cv.put(hx, hy, hcol)

        # Undulating Luminous Cyan-Turquoise Blue Flame & Floating Sparks (y=0..11, 4 frames)
        legend: dict[str, RGBA] = {
            "n": c("blue", 2),       # #2c4c90 deep cobalt aura edge
            "b": c("blue", 3),       # #4470b0 outer blue flame
            "d": c("teal", 2),       # #20706c dark turquoise tongue
            "t": c("teal", 3),       # #3c9888 vibrant cyan-turquoise body
            "T": c("teal", 4),       # #6cbca0 bright aqua inner flame
            "M": c("teal", 5),       # #a4dcc0 luminous mint-cyan crest
            "g": c("glass", 4),      # #5490a8 cerulean shimmer
            "G": c("glass", 5),      # #86b8c8 bright sky-cyan
            "C": c("glass", 6),      # #c4e0e4 ice-cyan flame heart
            "W": c("white", 6),      # #fcfaf4 incandescent white core
        }
        flame_ascii = [
            # f0: Crest leans left, right wisp curls, twin sparks
            [
                ".....C..........",
                "......t....G....",
                ".....tMt........",
                ".....tCMd.......",
                "....btCCt.t.....",
                "....bTCCTdt.....",
                "....tCWWCTb.....",
                "....tCWWCTGb....",
                "....bTCWCTtb....",
                ".....tCWCTt.....",
                "....btTCCTtb....",
                "...nbtCWWCTbn...",
            ],
            # f1: Tall surging central cyan spire, sparks climb
            [
                "....G..M........",
                ".......Ct..C....",
                "......tMT.......",
                "......tCMt......",
                ".....btCCTb.....",
                "....dtTCWCTd....",
                "....bTCWWCTt....",
                "....tCCWWCCt....",
                "....tTCWWCTb....",
                "....btCWCTtb....",
                "....btTCCTtb....",
                "...nbtCWWCTbn...",
            ],
            # f2: Crest whips right, left secondary tongue licks up
            [
                "...........C....",
                "....G....tM.....",
                "........tCM.....",
                ".....d..tCCb....",
                "....tM.tTCCb....",
                "....tTtTCCTt....",
                "....bTCWWCTb....",
                "....bGCWWCTt....",
                "....btTCWCTt....",
                ".....tTCWCTb....",
                "....btTCCTtb....",
                "...nbtCWWCTbn...",
            ],
            # f3: Twin-forked undulating flame crown, sparks spiral
            [
                "................",
                ".....C....G.....",
                ".....tM..Mt.....",
                ".....tCt.TCb....",
                "....btCTtCTb....",
                "....tTCCWCCT....",
                "....tTCWWCTt....",
                "....bTCWWCTb....",
                "....btCWWCTb....",
                ".....tTCCTt.....",
                "....btTCCTtb....",
                "...nbtCWWCTbn...",
            ],
        ]
        for ry, row in enumerate(flame_ascii[f]):
            for rx, ch in enumerate(row):
                if ch != ".":
                    cv.put(rx, ry, legend[ch])

        frames.append(cv.im)
    return frames


# ==============================================================================
# 3. `anim-royal-wall-torch` (1x2T = 16x32, 4f @ 8fps, mode="tall_1w", og="front_prop")
#    Gilded Hyrule Castle brazier sconce torch with dancing warm gold-crimson flame!
# ==============================================================================
def build_anim_royal_wall_torch() -> list[Image.Image]:
    frames: list[Image.Image] = []
    for f in range(4):
        cv = PixCanvas(16, 32)
        c = cv.c
        flicker = f in (1, 2)
        legend: dict[str, RGBA] = {
            # Wall shadow, dark royal steel & gilded bronze-gold sconce
            "s": c("asphalt", 0),                  # #1c1a2c subtle wall cast shadow
            "k": c("kuro", 0),                     # #14121f deepest metal crease
            "i": c("kuro", 2),                     # #2f2e42 royal dark blue-steel backplate
            "p": c("tile", 1),                     # #2c3858 Hyrule royal navy-steel enamel
            "b": c("yellow", 1),                   # #7a5420 shaded antique bronze-gold
            "g": c("yellow", 2),                   # #aa8024 mid gilded trim
            "l": c("yellow", 3),                   # #d4ac38 sunlit royal gold bevel
            "h": c("yellow", 4) if flicker else c("yellow", 3),  # flickering cresset gold rim
            "q": c("cream", 5),                    # #f2e8c4 bright gold finial specular
            "j": c("red", 4 if flicker else 3),    # crimson royal crest gem pip
            "w": c("darkwood", 1),                 # #22141c charred coal/pitch bed
            # Warm gold-crimson royal flame
            "e": c("brick", 3),                    # #893437 dark crimson ember tip
            "R": c("red", 3),                      # #b84434 licking crimson outer flame
            "F": c("red", 4),                      # #d86a44 bright red-orange tongue
            "o": c("orange", 3),                   # #d07a2c rich royal orange flame
            "O": c("orange", 4),                   # #e8a448 blazing golden-orange body
            "A": c("orange", 5),                   # #f6cc7c luminous amber inner flame
            "Y": c("yellow", 4),                   # #ecd060 hot golden flame heart
            "G": c("yellow", 5),                   # #f8eca0 intense white-gold core
            "W": c("cream", 6),                    # #faf3dc incandescent core pinpoint
        }

        sconce_rows = [
            "...qhhlhhlhgb...",  # y=13 gilded fluted cresset rim + winged prongs
            "....blwwwwgb....",  # y=14 pitch & ember bowl
            "....kblgglbk....",  # y=15 fluted gold bowl belly
            ".....kglgbk.....",  # y=16 cresset neck collar
            "....qlgggglb....",  # y=17 royal winged wall escutcheon top
            "...qlibpbbilbs..",  # y=18 royal navy-enamel & gold shield
            "....glpjjplbs...",  # y=19 crimson crest jewel center
            "....glpggplbs...",  # y=20 gold bracket boss
            ".....lpbblgks...",  # y=21 curved gilded arm & shaft
            ".....glpbglks...",  # y=22
            "....qlgggglbs...",  # y=23 lower gold collar ring
            ".....kglgbks....",  # y=24 tapered gilded tail finial
            "......lgbks.....",  # y=25
            "......lgks......",  # y=26
            ".......bks......",  # y=27
            ".......ks.......",  # y=28
            "................",  # y=29
            "................",  # y=30
            "................",  # y=31
        ]

        flame_frames = [
            # f0: Main gold-crimson plume sways left, right ember lick
            [
                ".....O..........",
                ".....FO...e.....",
                "....RFAo........",
                "....FOYOF.R.....",
                "...RFOYAOFe.....",
                "...oOAGYAOFR....",
                "...FOYGWGAYo....",
                "...oOAGWGAOF....",
                "...RFOYWYAOo....",
                "....FOYGYOFR....",
                "....eOAAAOe.....",
                "....RFwOwwR.....",
                "................",
            ],
            # f1: Tall central royal blaze + twin rising golden sparks
            [
                "....Y..F........",
                "......FOo..o....",
                ".....RFYO.......",
                ".....oOAYFR.....",
                "....RFOYGOFo....",
                "...eFOAGWAOFR...",
                "...oOYGWWGYOo...",
                "...FOAGWWGAOF...",
                "...oOAYWWYAOo...",
                "....FOYGYAOFe...",
                "....RFAAAOFR....",
                "....eFwOWwRe....",
                "................",
            ],
            # f2: Main plume whips right, left crimson tongue curls
            [
                "..........O.....",
                "....e....oOF....",
                "........FOYR....",
                "....R..FOYOF....",
                "...RFoFOYAOF....",
                "...oOFAYGYOFe...",
                "...oOAYGWGAYR...",
                "...FOAGWWGAOo...",
                "...oOAYWYAOFR...",
                "....FOYGYOFe....",
                "....eOAAAOFR....",
                "....RwwOwFe.....",
                "................",
            ],
            # f3: Dancing triple-lick crown (left + center + right)
            [
                "................",
                "....o.....F.....",
                "....FO..RFO.....",
                "....OYR.OYOF....",
                "...FOYOFAYOF....",
                "...oOAYGWYAOe...",
                "...FOAGWWGAOR...",
                "...oOYGWWGYOF...",
                "...RFOYWYAOo....",
                "....FOYAYOFR....",
                "....eOAAAOe.....",
                "....RFwOwwR.....",
                "................",
            ],
        ]

        full_rows = ["................"] + flame_frames[f][:12] + sconce_rows
        assert len(full_rows) == 32
        for ry, row in enumerate(full_rows):
            for rx, ch in enumerate(row):
                if ch != ".":
                    cv.put(rx, ry, legend[ch])

        frames.append(cv.im)
    return frames


# ==============================================================================
# 4. `anim-waterfall-cascade` (2x3T = 32x48, 4f @ 9fps, mode="landmark", og="structure")
#    Scrolling frothy turquoise-and-white vertical waterfall cascade pouring
#    down wet stone into a churning misty splash pool!
# ==============================================================================
def build_anim_waterfall_cascade() -> list[Image.Image]:
    frames: list[Image.Image] = []
    for f in range(4):
        cv = PixCanvas(32, 48)
        c = cv.c

        # 1) Wet dark stone gorge walls flanking the chute (x=0..3 and x=28..31, y=0..41)
        for y in range(0, 42):
            lw = 4 if (y % 11) not in (5, 6) else 3
            rw = 4 if ((y + 4) % 11) not in (5, 6) else 3
            for x in range(0, lw):
                if x == 0:
                    col = c("kuro", 1) if y % 5 else c("kuro", 0)
                elif x == lw - 1:
                    # Wet glistening inner gorge edge
                    col = c("glass", 4) if (y - f * 3) % 9 == 0 else c("kuro", 0)
                else:
                    if y < 10 and (x + y) % 3 == 0:
                        col = c("moss", 2) if x == 1 else c("foliage", 2)
                    else:
                        col = c("pavement", 2) if (x == 1 and y % 4 < 2) else c("kuro", 2)
                cv.put(x, y, col)

            for dx in range(0, rw):
                x = 31 - dx
                if dx == 0:
                    col = c("kuro", 0)
                elif dx == rw - 1:
                    col = c("teal", 3) if (y - f * 3 + 4) % 9 == 0 else c("kuro", 1)
                else:
                    if y < 9 and (x + y) % 4 == 0:
                        col = c("moss", 1)
                    else:
                        col = c("kuro", 2) if dx == 2 else c("kuro", 1)
                cv.put(x, y, col)

        # 2) Top Spillway Lip (y=0..6, x=3..28): rushing turquoise brook cresting over wet stone brink
        for y in range(0, 7):
            for x in range(3, 29):
                # Small wet divider boulder perched at center brink (x=15..16, y=1..4)
                if 15 <= x <= 16 and 1 <= y <= 4:
                    if y == 1:
                        col = c("moss", 3) if x == 15 else c("stone", 3)
                    elif y == 4:
                        col = c("kuro", 0)
                    else:
                        col = c("pavement", 3) if x == 15 else c("kuro", 2)
                    cv.put(x, y, col)
                    continue

                # Scrolling horizontal crest bands accelerating toward brink y=5..6 (moves +1px down per frame!)
                crest = (y * 2 - f * 2 + (x % 4 == 0)) % 8
                if y >= 5:
                    # Frothy white-cyan waterfall lip!
                    col = c("white", 6) if ((x + f) % 3 != 0) else c("glass", 6)
                elif crest in (0, 1):
                    col = c("glass", 6) if crest == 0 else c("teal", 5)
                elif crest in (2, 3):
                    col = c("teal", 4)
                elif crest in (4, 5):
                    col = c("teal", 3) if (x + y) % 2 == 0 else c("glass", 4)
                else:
                    col = c("teal", 2)
                cv.put(x, y, col)

        # 3) Vertical Scrolling Turquoise & White Cascade Chute (y=7..35, x=4..27)
        # Advances strictly +4px downward per frame across a 16px primary period (4 * 4 = 16px exact loop!)
        col_phase = [
            0, 3, 7, 11, 2, 6, 13, 9, 4, 14, 1, 5,
            10, 15, 3, 8, 12, 2, 7, 13, 5, 9, 1, 6,
        ]
        for x in range(4, 28):
            ci = x - 4
            cp = col_phase[ci]
            is_divider_wake = x in (15, 16)
            is_edge_stream = ci in (0, 1, 22, 23)
            for y in range(7, 36):
                # Downward scrolling coordinate (y - 4*f) mod 16 -> moves +4px down each frame!
                sv = (y - f * 4 + cp) % 16
                sv_fast = (y - f * 4 + cp * 2) % 8

                if is_edge_stream:
                    if sv in (0, 1, 2):
                        col = c("glass", 6) if sv == 1 else c("glass", 5)
                    elif sv in (3, 4, 5, 6):
                        col = c("teal", 3)
                    elif sv in (8, 9):
                        col = c("glass", 4)
                    else:
                        col = c("teal", 2) if ci in (1, 22) else c("teal", 1)
                elif is_divider_wake:
                    # Aerated frothy seam below the brink boulder
                    if sv_fast in (0, 1, 2):
                        col = c("white", 6) if sv_fast == 1 else c("coolwhite", 5)
                    elif sv_fast in (3, 4):
                        col = c("glass", 6)
                    else:
                        col = c("teal", 4)
                else:
                    # Lush vertical turquoise water ribbons & tumbling white foam streaks
                    if sv in (0, 1, 2):
                        col = c("white", 6) if sv == 1 else c("glass", 6)
                    elif sv in (3, 4):
                        col = c("teal", 5)
                    elif sv in (5, 6, 7):
                        col = c("teal", 4) if (x % 2 == 0) else c("glass", 4)
                    elif sv in (8, 9):
                        col = c("coolwhite", 5) if (ci % 3 == 1 and sv == 8) else c("teal", 3)
                    elif sv in (10, 11, 12):
                        col = c("teal", 3) if sv != 11 else c("glass", 3)
                    else:
                        col = c("teal", 2)
                cv.put(x, y, col)

        # 4) Churning Splash Pool & Expanding Concentric Foam Ripples (y=35..47, x=1..30)
        for y in range(36, 48):
            for x in range(1, 31):
                dx = (x - 15.5) / 14.8
                dy = (y - 41.5) / 6.2
                r = math.hypot(dx, dy)
                if r > 1.04:
                    continue
                if r > 0.94:
                    # Wet dark basin rim / foam collar
                    cv.put(x, y, c("teal", 1) if y < 44 else c("kuro", 1))
                    continue
                # Outward expanding concentric ripple rings: (r * 12 - f * 3) mod 12
                ring = (int(r * 16.0) - f * 4) % 16
                if ring in (0, 1, 2):
                    col = c("white", 6) if (ring == 1 and r < 0.72) else c("glass", 6)
                elif ring in (3, 4):
                    col = c("teal", 5)
                elif ring in (5, 6, 7, 8):
                    col = c("teal", 4) if (x + y) % 2 == 0 else c("glass", 4)
                elif ring in (9, 10):
                    col = c("glass", 5) if r < 0.55 else c("teal", 3)
                else:
                    col = c("teal", 3) if r < 0.65 else c("teal", 2)
                cv.put(x, y, col)

        # 5) Billowing Frothy Plunge-Pool Foam Cloud Bank at Impact Line (y=32..38, x=3..28)
        foam_centers = [
            (6.0, 35.5 + (0.6 if f in (0, 2) else -0.4), 3.2, 2.3),
            (11.0, 35.0 + (-0.6 if f == 1 else (0.5 if f == 3 else 0.0)), 3.8, 2.7),
            (16.0, 34.8 + (0.7 if f == 2 else (-0.5 if f == 0 else 0.1)), 4.2, 2.9),
            (21.0, 35.2 + (-0.6 if f == 3 else (0.5 if f == 1 else 0.0)), 3.8, 2.6),
            (25.8, 35.6 + (0.5 if f in (1, 3) else -0.4), 3.1, 2.2),
        ]
        for y in range(31, 40):
            for x in range(3, 29):
                best = 99.0
                top_lit = False
                for fcx, fcy, frx, fry in foam_centers:
                    d = ((x - fcx) / frx) ** 2 + ((y - fcy) / fry) ** 2
                    if d < best:
                        best = d
                        top_lit = (y <= fcy - 0.3)
                if best <= 1.0:
                    if best < 0.45 or top_lit:
                        col = c("white", 6)
                    elif best < 0.78:
                        col = c("coolwhite", 5) if (x + y + f) % 2 == 0 else c("glass", 6)
                    else:
                        col = c("glass", 5)
                    cv.put(x, y, col)

        # Leaping misty spray droplets above the foam bank (cycling across f0..f3)
        spray_sets = [
            [(5, 31, c("white", 6)), (10, 29, c("glass", 6)), (15, 30, c("white", 6)), (22, 29, c("coolwhite", 5)), (27, 31, c("glass", 6))],
            [(6, 29, c("glass", 6)), (12, 30, c("white", 6)), (17, 28, c("coolwhite", 5)), (20, 30, c("white", 6)), (26, 29, c("glass", 5))],
            [(4, 30, c("coolwhite", 5)), (9, 31, c("white", 6)), (14, 28, c("glass", 6)), (19, 29, c("white", 6)), (25, 30, c("white", 6))],
            [(7, 30, c("white", 6)), (11, 28, c("coolwhite", 5)), (16, 29, c("white", 6)), (23, 30, c("glass", 6)), (27, 29, c("coolwhite", 5))],
        ]
        for sx, sy, scol in spray_sets[f]:
            cv.put(sx, sy, scol)

        frames.append(cv.im)
    return frames


# ==============================================================================
# 5. `anim-crystal-water-shimmer` (1x1T = 16x16, 4f @ 5fps, mode="flat", og="terrain")
#    Transparent overlay tile of dancing sunlit diamond water glints & soft ripples!
# ==============================================================================
def build_anim_crystal_water_shimmer() -> list[Image.Image]:
    frames: list[Image.Image] = []

    def draw_glint(cv: PixCanvas, gx: int, gy: int, phase: int) -> None:
        c = cv.c
        if phase == 0:
            # Soft nascent aqua pip
            cv.put(gx, gy, c("glass", 6))
            cv.put(gx + 1, gy, c("teal", 4))
        elif phase == 1:
            # Crisp 5-pixel sunlit diamond cross
            cv.put(gx, gy, c("white", 6))
            cv.put(gx - 1, gy, c("glass", 6))
            cv.put(gx + 1, gy, c("glass", 6))
            cv.put(gx, gy - 1, c("glass", 5))
            cv.put(gx, gy + 1, c("glass", 5))
        elif phase == 2:
            # Peak brilliant sunlit diamond star
            cv.put(gx, gy, c("cream", 6))
            for dx in (-1, 1):
                cv.put(gx + dx, gy, c("white", 6))
            for dy in (-1, 1):
                cv.put(gx, gy + dy, c("glass", 6))
            cv.put(gx - 2, gy, c("glass", 5))
            cv.put(gx + 2, gy, c("glass", 5))
        else:
            # Twin separating sparkle motes
            cv.put(gx - 1, gy, c("glass", 5))
            cv.put(gx + 1, gy, c("glass", 6))

    for f in range(4):
        cv = PixCanvas(16, 16)
        c = cv.c

        # Soft drifting horizontal water-surface ripple arcs (wrap seamlessly mod 16)
        ripple_specs = [
            (2, 1 + f * 2, 4, c("glass", 5), c("teal", 4)),
            (6, 9 + f * 2, 5, c("glass", 6), c("glass", 4)),
            (10, 4 + f * 2, 4, c("glass", 5), c("teal", 4)),
            (14, 12 + f * 2, 5, c("glass", 6), c("glass", 4)),
        ]
        for ry, rx0, rlen, c_hi, c_lo in ripple_specs:
            for i in range(rlen):
                x = (rx0 + i) % 16
                y = ry + (1 if i in (0, rlen - 1) else 0)
                if y < 16:
                    cv.put(x, y, c_hi if 0 < i < rlen - 1 else c_lo)

        # Three staggered sunlit diamond glints (phases offset so shimmer dances across tile)
        draw_glint(cv, 4, 4, (f + 0) % 4)
        draw_glint(cv, 12, 8, (f + 2) % 4)
        draw_glint(cv, 6, 12, (f + 1) % 4)

        frames.append(cv.im)
    return frames


# ==============================================================================
# 6. `anim-lava-bubble-vent` (2x2T = 32x32, 4f @ 6fps, mode="landmark", og="terrain")
#    Volcanic basalt caldera vent with glowing magma swelling into a bright
#    yellow-orange bubble that pops & ripples seamlessly!
# ==============================================================================
def build_anim_lava_bubble_vent() -> list[Image.Image]:
    frames: list[Image.Image] = []
    for f in range(4):
        cv = PixCanvas(32, 32)
        c = cv.c

        # 1) Craggy 3/4 Volcanic Basalt Caldera Rim (x=1..30, y=5..30)
        cx, cy = 15.5, 18.0
        for y in range(4, 31):
            for x in range(1, 31):
                ang = math.atan2(y - cy, x - cx)
                wob = 0.08 * math.sin(ang * 5.0 + 0.4) + 0.06 * math.cos(ang * 3.0 - 1.1)
                r_out = math.hypot((x - cx) / 14.0, (y - cy) / 10.2) + wob
                r_in = math.hypot((x - cx) / 9.8, (y - (cy + 0.4)) / 6.2) + wob * 0.6

                if r_out > 1.05:
                    if y >= 22 and r_out <= 1.14:
                        cv.put(x, y, c("kuro", 0))
                    continue

                if r_in > 1.0:
                    # Basalt caldera rock ring + glowing cooling magma cracks
                    crack = abs(math.sin(ang * 4.0 + r_out * 2.2)) < 0.11 and r_in < 1.24
                    if r_out > 0.95:
                        col = c("kuro", 0) if y >= 15 else c("kuro", 1)
                    elif crack:
                        col = c("orange", 3 if (f % 2 == 0) else 2) if r_in < 1.12 else c("brick", 3)
                    elif r_in < 1.13:
                        # Inner caldera wall heated by molten magma!
                        if y < cy:
                            # North inner cliff overhang visible in 3/4 view
                            col = c("brick", 2) if (x + f) % 3 == 0 else c("cha", 1)
                        else:
                            col = c("stone", 2) if x < 16 else c("kuro", 2)
                    else:
                        # Top-left lit craggy basalt facets
                        lit = (x < 18 and y < 20)
                        h = h2(x, y, 71)
                        if lit and h > 150:
                            col = c("steel", 3)
                        elif lit and h > 70:
                            col = c("kuro", 3)
                        else:
                            col = c("kuro", 2) if h > 90 else c("kuro", 1)
                    cv.put(x, y, col)
                else:
                    # 2) Churning Molten Magma Pool Interior
                    # Subtle swirling magma convection bands shifting with frame f
                    swirl = math.sin(x * 0.48 + y * 0.55 - f * (math.pi / 2.0))
                    if r_in > 0.86:
                        col = c("brick", 3) if swirl < 0 else c("red", 2)
                    elif r_in > 0.68:
                        col = c("red", 3) if swirl < 0.15 else c("red", 4)
                    elif swirl > 0.42:
                        col = c("orange", 4)
                    elif swirl > -0.25:
                        col = c("orange", 3)
                    else:
                        col = c("red", 3)
                    cv.put(x, y, col)

        # 3) 4-Frame Magma Bubble Swell -> Peak Blister -> Burst Splatter -> Shockwave Ripple!
        if f == 0:
            # Fading outer ring from previous pop + nascent bright magma dome rising at center
            for y in range(12, 24):
                for x in range(7, 25):
                    rr = math.hypot((x - 15.5) / 8.2, (y - 18.2) / 4.8)
                    if 0.86 <= rr <= 1.0:
                        cv.put(x, y, c("orange", 4))
            # Nascent swelling blister (rx=3.2, ry=2.4)
            for y in range(14, 21):
                for x in range(11, 20):
                    d = ((x - 15.0) / 3.3) ** 2 + ((y - 17.5) / 2.5) ** 2
                    if d <= 1.0:
                        col = c("yellow", 5) if d < 0.3 else (c("yellow", 4) if d < 0.65 else c("orange", 4))
                        cv.put(x, y, col)
            cv.put(14, 16, c("cream", 6))
            # Secondary mini bubble on right
            cv.rect(20, 16, 21, 17, c("orange", 5))
            cv.put(20, 16, c("yellow", 5))

        elif f == 1:
            # Giant taut incandescent yellow-orange magma hemisphere dome!
            bx, by, brx, bry = 15.0, 16.0, 5.4, 4.6
            for y in range(10, 22):
                for x in range(9, 22):
                    d = ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2
                    if d <= 1.0:
                        # 3D sphere shading from top-left incandescent crown to fiery base collar
                        dl = math.hypot((x - (bx - 1.3)) / brx, (y - (by - 1.3)) / bry)
                        if d > 0.82:
                            col = c("red", 3) if y >= by else c("orange", 3)
                        elif dl < 0.32:
                            col = c("cream", 6)
                        elif dl < 0.58:
                            col = c("yellow", 5)
                        elif dl < 0.85:
                            col = c("yellow", 4)
                        else:
                            col = c("orange", 4)
                        cv.put(x, y, col)
            # Base meniscus glow ring around swollen bubble
            for x in range(10, 21):
                cv.put(x, 20, c("orange", 5) if 12 <= x <= 18 else c("red", 4))

        elif f == 2:
            # Bubble bursts violently! Jagged fiery crown ring + flying molten droplets!
            for y in range(13, 22):
                for x in range(9, 22):
                    r = math.hypot((x - 15.0) / 5.6, (y - 17.5) / 3.4)
                    if 0.68 <= r <= 1.02:
                        # Jagged torn magma crown teeth pointing upward on top rim
                        if y <= 16 and (x % 2 == 1):
                            cv.put(x, y - 1, c("yellow", 5))
                        cv.put(x, y, c("yellow", 4) if y <= 17 else c("orange", 5))
                    elif r < 0.68:
                        cv.put(x, y, c("cream", 6) if r < 0.32 else c("yellow", 5))
            # Ejected hot magma splatter droplets arcing outward/upward!
            droplets = [
                (10, 8, c("yellow", 5)), (10, 9, c("orange", 4)),
                (13, 5, c("cream", 6)), (13, 6, c("yellow", 5)),
                (17, 5, c("cream", 6)), (17, 6, c("yellow", 4)),
                (20, 8, c("yellow", 5)), (20, 9, c("orange", 4)),
                (15, 8, c("yellow", 5)),
                (8, 12, c("orange", 4)), (22, 11, c("orange", 4)),
            ]
            for dx, dy, dcol in droplets:
                cv.put(dx, dy, dcol)

        else:
            # f == 3: Expanding bright concentric shockwave ring across caldera + falling embers
            for y in range(12, 24):
                for x in range(7, 25):
                    r = math.hypot((x - 15.3) / 7.2, (y - 18.0) / 4.2)
                    if 0.76 <= r <= 0.98:
                        cv.put(x, y, c("yellow", 4) if r < 0.88 else c("orange", 4))
                    elif 0.30 <= r <= 0.48:
                        cv.put(x, y, c("orange", 5))
            # Falling cooling magma droplets splashes
            for dx, dy, dcol in [
                (8, 14, c("orange", 4)), (9, 15, c("red", 4)),
                (22, 14, c("orange", 4)), (21, 15, c("red", 4)),
                (12, 11, c("orange", 5)), (18, 11, c("orange", 5)),
                (15, 18, c("yellow", 4)),
            ]:
                cv.put(dx, dy, dcol)

        frames.append(cv.im)
    return frames


# ==============================================================================
# 7. `anim-hotspring-steam` (2x2T = 32x32, 4f @ 5fps, mode="overhang_all", og="organic")
#    Transparent overlay of gentle pale curling mineral-spring steam wisps
#    drifting upward!
# ==============================================================================
def build_anim_hotspring_steam() -> list[Image.Image]:
    frames: list[Image.Image] = []
    # Graceful S-curling mineral-spring vapor wisps drifting upward (-3px/frame across 12px period!)
    # Uses delicate 1-2px sinuous vapor threads & airy dithered cloudlets instead of blocky blobs.
    plumes = [
        # (base_x, y_min, y_max, phase_offset, amp, s_freq)
        (9.0, 3, 28, 0.0, 1.8, 11.0),
        (22.0, 2, 27, 4.0, -1.8, 11.5),
        (15.5, 5, 30, 8.0, 1.5, 10.5),
    ]
    for f in range(4):
        cv = PixCanvas(32, 32)
        c = cv.c
        shift = f * 3  # moves -3px upward each frame; 4 * 3 = 12px exact seamless loop!

        for bx, ymin, ymax, p_off, amp, s_freq in plumes:
            span = max(1.0, float(ymax - ymin))
            for y in range(ymin, ymax + 1):
                # Periodic coordinate along rising vapor column (period = 12px)
                u = (y + shift + p_off) % 12.0
                if u > 8.6:
                    continue
                wisp_t = u / 8.6  # 0 (top crest of wisp) .. 1 (trailing tail of wisp)
                # Tapered teardrop/curling wisp thickness: rounded head near wisp_t~0.3, thin tail
                profile = math.sin(wisp_t * math.pi) * (1.15 - 0.35 * wisp_t)
                env = math.sin(((y - ymin) / span) * math.pi)
                rad = profile * (0.55 + 1.15 * env)
                if rad < 0.42:
                    continue

                # True vertical S-curve wave fixed in world-height + gentle sway so wisps snake as they climb!
                sway = math.sin((y / s_freq) * 2.0 * math.pi + p_off)
                cx = bx + amp * sway

                for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dist = abs(x - cx)
                    if dist > rad:
                        continue
                    norm = dist / max(0.5, rad)
                    # Airy vaporous edge dithering
                    if norm > 0.62 and ((x + y + f) % 2 == 1):
                        continue
                    if env < 0.32 or wisp_t > 0.82:
                        if (x + y) % 2 == 0:
                            cv.put(x, y, c("glass", 5) if y > 18 else c("coolwhite", 4))
                    elif norm < 0.34 and 0.18 <= wisp_t <= 0.55 and env > 0.58:
                        cv.put(x, y, c("white", 6))
                    elif norm < 0.66:
                        cv.put(x, y, c("coolwhite", 5) if y < 18 else c("glass", 6))
                    else:
                        cv.put(x, y, c("glass", 5) if y > 15 else c("coolwhite", 4))

        frames.append(cv.im)
    return frames


# ==============================================================================
# 8. `anim-fairy-motes` (2x2T = 32x32, 6f @ 7fps, mode="overhang_all", og="organic")
#    Transparent overlay of glowing golden & cyan forest fairy fireflies
#    drifting & twinkling in smooth harmonic loops!
# ==============================================================================
def build_anim_fairy_motes() -> list[Image.Image]:
    frames: list[Image.Image] = []

    def gold_pos(theta: float) -> tuple[float, float]:
        return (
            15.5 + 8.6 * math.cos(theta),
            14.5 + 5.2 * math.sin(theta) + 1.8 * math.sin(2.0 * theta),
        )

    def cyan_pos(theta: float) -> tuple[float, float]:
        return (
            15.5 - 7.8 * math.cos(theta + 0.55),
            17.0 - 4.8 * math.sin(theta + 0.55) + 1.5 * math.cos(2.0 * theta),
        )

    def draw_fairy(
        cv: PixCanvas,
        fx: float,
        fy: float,
        trail1: tuple[float, float],
        trail2: tuple[float, float],
        wing_up: bool,
        is_gold: bool,
    ) -> None:
        c = cv.c
        ix, iy = round(fx), round(fy)
        c_core = c("cream", 6) if is_gold else c("white", 6)
        c_mid = c("yellow", 5) if is_gold else c("glass", 6)
        c_halo = c("yellow", 4) if is_gold else c("teal", 4)
        c_trail1 = c("orange", 4) if is_gold else c("teal", 5)
        c_trail2 = c("yellow", 3) if is_gold else c("teal", 3)
        c_wing = c("white", 6) if is_gold else c("coolwhite", 5)

        # Trailing stardust motes first
        cv.put(round(trail2[0]), round(trail2[1]), c_trail2)
        cv.put(round(trail1[0]), round(trail1[1]), c_trail1)

        # Luminous fairy halo + core
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.put(ix + dx, iy + dy, c_mid)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            cv.put(ix + dx, iy + dy, c_halo)
        # Fluttering translucent pixel fairy wings!
        wy = iy - 2 if wing_up else iy - 1
        cv.put(ix - 2, wy, c_wing)
        cv.put(ix + 2, wy, c_wing)
        if wing_up:
            cv.put(ix - 3, wy - 1, c("coolwhite", 4))
            cv.put(ix + 3, wy - 1, c("coolwhite", 4))
        cv.put(ix, iy, c_core)

    # Ambient smaller forest fireflies (x, y, phase_offset, is_gold)
    fireflies = [
        (6, 7, 0, True),
        (25, 8, 2, False),
        (8, 25, 4, False),
        (24, 24, 1, True),
        (16, 6, 3, False),
        (15, 26, 5, True),
    ]

    for f in range(6):
        cv = PixCanvas(32, 32)
        c = cv.c
        th = 2.0 * math.pi * (f / 6.0)

        # Background ambient firefly twinkles (smooth 6-step harmonic pulse + 1px bob)
        for bx, by, poff, is_gold in fireflies:
            st = (f + poff) % 6
            yy = by - (1 if st in (1, 2, 3) else 0)
            c_hi = c("yellow", 5) if is_gold else c("glass", 6)
            c_md = c("yellow", 4) if is_gold else c("teal", 4)
            c_lo = c("orange", 3) if is_gold else c("teal", 3)
            if st == 0:
                cv.put(bx, yy, c_lo)
            elif st in (1, 5):
                cv.put(bx, yy, c_md)
            elif st in (2, 4):
                cv.put(bx, yy, c_hi)
                cv.put(bx + 1, yy, c_lo)
            else:
                # Peak star twinkle (st == 3)
                cv.put(bx, yy, c("cream", 6) if is_gold else c("white", 6))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    cv.put(bx + dx, yy + dy, c_hi)

        # Two primary orbiting fairies (cyan + golden)
        cp0 = cyan_pos(th)
        draw_fairy(
            cv, cp0[0], cp0[1],
            cyan_pos(th - 0.45), cyan_pos(th - 0.90),
            wing_up=(f % 2 == 1), is_gold=False,
        )
        gp0 = gold_pos(th)
        draw_fairy(
            cv, gp0[0], gp0[1],
            gold_pos(th - 0.45), gold_pos(th - 0.90),
            wing_up=(f % 2 == 0), is_gold=True,
        )

        frames.append(cv.im)
    return frames


# ==============================================================================
# 9. `anim-korok-petal-swirl` (2x2T = 32x32, 6f @ 7fps, mode="overhang_all", og="organic")
#    Transparent overlay of pink cherry-blossom petals & bright green leaves
#    swirling gently in the Great Deku Tree breeze!
#    Uses exact 3-fold rotational symmetry advancing 20°/frame (6 * 20° = 120°!)
#    for silky-smooth, unhurried, 100% seamless vortex motion!
# ==============================================================================
def build_anim_korok_petal_swirl() -> list[Image.Image]:
    frames: list[Image.Image] = []

    def draw_cherry_petal(cv: PixCanvas, cx: float, cy: float, orient: int, small: bool = False) -> None:
        c = cv.c
        ix, iy = round(cx), round(cy)
        if small:
            cv.put(ix, iy, c("pink", 5))
            if orient % 2 == 0:
                cv.put(ix + 1, iy, c("pink", 4))
                cv.put(ix, iy + 1, c("pink", 3))
            else:
                cv.put(ix - 1, iy, c("pink", 4))
                cv.put(ix, iy - 1, c("kinari", 5))
            return

        # Crisp notched 3x2 / 2x3 / diagonal cherry-blossom petal tumbling through 4 poses
        pose = orient % 4
        if pose == 0:
            cv.put(ix - 1, iy, c("pink", 5))
            cv.put(ix, iy, c("kinari", 5))
            cv.put(ix + 1, iy, c("pink", 4))
            cv.put(ix - 1, iy + 1, c("pink", 4))
            cv.put(ix, iy + 1, c("pink", 3))
        elif pose == 1:
            cv.put(ix, iy - 1, c("kinari", 5))
            cv.put(ix + 1, iy - 1, c("pink", 5))
            cv.put(ix, iy, c("pink", 4))
            cv.put(ix - 1, iy + 1, c("pink", 3))
            cv.put(ix, iy + 1, c("pink", 4))
        elif pose == 2:
            cv.put(ix, iy - 1, c("pink", 5))
            cv.put(ix, iy, c("kinari", 5))
            cv.put(ix + 1, iy, c("pink", 4))
            cv.put(ix, iy + 1, c("pink", 4))
            cv.put(ix + 1, iy + 1, c("pink", 3))
        else:
            cv.put(ix - 1, iy - 1, c("pink", 5))
            cv.put(ix, iy, c("kinari", 5))
            cv.put(ix - 1, iy, c("pink", 4))
            cv.put(ix + 1, iy, c("pink", 4))
            cv.put(ix + 1, iy + 1, c("pink", 3))

    def draw_korok_leaf(cv: PixCanvas, cx: float, cy: float, orient: int) -> None:
        c = cv.c
        ix, iy = round(cx), round(cy)
        pose = orient % 3
        if pose == 0:
            # Horizontal-tilted bright Deku leaf with dark midrib tip
            cv.put(ix - 1, iy, c("foliage", 6))
            cv.put(ix, iy, c("foliage", 5))
            cv.put(ix + 1, iy, c("green", 4))
            cv.put(ix, iy - 1, c("foliage", 6))
            cv.put(ix - 1, iy + 1, c("foliage", 4))
            cv.put(ix + 2, iy, c("foliage", 3))
        elif pose == 1:
            # Diagonal tumbling leaf
            cv.put(ix, iy - 1, c("foliage", 6))
            cv.put(ix - 1, iy, c("foliage", 6))
            cv.put(ix, iy, c("foliage", 5))
            cv.put(ix + 1, iy, c("green", 4))
            cv.put(ix, iy + 1, c("foliage", 4))
            cv.put(ix + 1, iy + 1, c("foliage", 3))
        else:
            # Vertical-tilted leaf
            cv.put(ix, iy - 1, c("foliage", 6))
            cv.put(ix + 1, iy - 1, c("green", 5))
            cv.put(ix, iy, c("foliage", 5))
            cv.put(ix - 1, iy, c("foliage", 4))
            cv.put(ix, iy + 1, c("green", 4))
            cv.put(ix, iy + 2, c("foliage", 3))

    for f in range(6):
        cv = PixCanvas(32, 32)
        c = cv.c
        cx0, cy0 = 15.5, 16.0

        # 1) Delicate 2-fold sweeping wind-wisp arcs (180° symmetry => 30°/frame * 6 = 180° exact!)
        wind_base = math.radians(f * 30.0)
        for k in range(2):
            a0 = wind_base + k * math.pi
            for s in range(9):
                a = a0 + s * 0.13
                wx = round(cx0 + 9.2 * math.cos(a))
                wy = round(cy0 + 6.2 * math.sin(a))
                if s in (0, 8):
                    wcol = c("glass", 5)
                elif s in (3, 4, 5):
                    wcol = c("coolwhite", 5)
                else:
                    wcol = c("green", 5)
                if s != 6:  # airy broken breeze dash
                    cv.put(wx, wy, wcol)

        # 2) Outer ring: 3 pink cherry petals + 3 bright green leaves (120° symmetry => 20°/frame * 6 = 120°!)
        step_deg = f * 20.0
        for k in range(3):
            # Outer pink cherry-blossom petal
            ang_p = math.radians(15.0 + k * 120.0 + step_deg)
            bob_p = 1.2 * math.sin(3.0 * ang_p)
            px = cx0 + (11.5 + bob_p * 0.5) * math.cos(ang_p)
            py = cy0 + (8.4 + bob_p * 0.4) * math.sin(ang_p)
            # Pose indexed so at f=6 (k -> k+1), pose matches k+1 at f=0! (4 poses don't divide 3, so derive from angle!)
            p_pose = int(round((math.degrees(ang_p) % 360.0) / 30.0)) % 4
            draw_cherry_petal(cv, px, py, p_pose, small=False)

            # Outer bright green Deku leaf (offset by +60°)
            ang_l = math.radians(75.0 + k * 120.0 + step_deg)
            lx = cx0 + 10.6 * math.cos(ang_l)
            ly = cy0 + 7.8 * math.sin(ang_l)
            l_pose = int(round((math.degrees(ang_l) % 360.0) / 40.0)) % 3
            draw_korok_leaf(cv, lx, ly, l_pose)

            # Inner swirling ring: 3 smaller cherry petals rotating at 20°/frame
            ang_in = math.radians(45.0 + k * 120.0 + step_deg)
            ix = cx0 + 5.2 * math.cos(ang_in)
            iy = cy0 + 3.8 * math.sin(ang_in)
            in_pose = int(round((math.degrees(ang_in) % 360.0) / 30.0)) % 2
            draw_cherry_petal(cv, ix, iy, in_pose, small=True)

        # Tiny glowing Korok forest pollen pips at center vortex (120° symmetry)
        for k in range(3):
            ang_m = math.radians(100.0 + k * 120.0 + step_deg)
            mx = round(cx0 + 2.4 * math.cos(ang_m))
            my = round(cy0 + 1.8 * math.sin(ang_m))
            cv.put(mx, my, c("foliage", 6) if k % 2 == 0 else c("pink", 5))

        frames.append(cv.im)
    return frames


# ==============================================================================
# 10. `anim-malice-eye-pulse` (2x2T = 32x32, 4f @ 6fps, mode="landmark", og="organic")
#     Creeping dark obsidian-crimson Calamity Malice mass with a glowing golden
#     eye that widens, pulses & blinks ominously! (ZERO green pixels!)
# ==============================================================================
def build_anim_malice_eye_pulse() -> list[Image.Image]:
    frames: list[Image.Image] = []
    cx, cy = 15.5, 15.5

    # Aperture height & pupil half-width across 4 frames:
    # f0: alert gaze, f1: wide glowing surge, f2: narrowing squint, f3: ominous blink!
    lid_heights = [5.1, 6.2, 2.5, 0.45]
    pupil_widths = [1.15, 0.65, 0.95, 0.0]

    for f in range(4):
        cv = PixCanvas(32, 32)
        c = cv.c
        c_out = c("kuro", 0)
        c_plum0 = c("ink", 0)
        c_plum1 = c("pink", 0)
        c_plum2 = c("maple", 1)
        c_red1 = c("red", 2)
        c_red2 = c("red", 3)
        c_mag0 = c("pink", 1)
        c_mag1 = c("pink", 2)
        c_mag2 = c("pink", 3)
        c_mag3 = c("pink", 4)
        c_sock = c("maple", 0)

        # Writhing tendril tips shifting subtly with frame f
        tw = 0.8 if f == 1 else (-0.6 if f == 3 else 0.0)
        tendril_arms: list[list[tuple[float, float]]] = [
            [(10.0, 12.0), (5.5, 8.0 + tw), (2.0, 4.0)],
            [(21.0, 12.0), (25.5, 8.0 - tw), (29.0, 4.0)],
            [(9.0, 16.5), (4.0, 17.0 - tw), (1.5, 19.0)],
            [(22.0, 16.5), (27.0, 17.0 + tw), (29.5, 19.0)],
            [(11.0, 21.0), (6.5, 25.5), (3.0 - tw * 0.5, 28.5)],
            [(20.0, 21.0), (24.5, 25.5), (28.0 + tw * 0.5, 28.5)],
            [(15.5, 9.0), (15.0 + tw, 4.5), (16.0, 2.0)],
            [(15.5, 22.0), (16.0 - tw, 26.5), (15.0, 29.5)],
        ]

        surge = (f == 1)
        for y in range(32):
            for x in range(32):
                dx = (x - cx) / (11.5 if surge else 11.1)
                dy = (y - (cy + 0.8)) / (9.7 if surge else 9.3)
                ang = math.atan2(y - cy, x - cx)
                wob = 0.13 * math.sin(ang * 5.0 + 0.6 + f * 0.35) + 0.09 * math.cos(ang * 3.0 - 0.8)
                r_body = math.hypot(dx, dy) + wob

                d_arm = min(_dist_polyline(float(x), float(y), arm) for arm in tendril_arms)
                dist_c = math.hypot(x - cx, y - cy)
                arm_rad = max(0.85, 2.65 - dist_c * 0.11)

                in_mass = (r_body <= 1.02) or (d_arm <= arm_rad)
                if not in_mass:
                    if y >= 20 and ((r_body <= 1.12 and dy > 0.2) or (d_arm <= arm_rad + 0.85 and y > 17)):
                        cv.put(x, y, c_out)
                    continue

                is_edge = (r_body > 0.90 and d_arm > arm_rad - 0.75)
                if is_edge:
                    cv.put(x, y, c_out if y >= 14 else c_plum0)
                else:
                    ridge = math.sin(x * 0.55 - y * 0.45 + f * 0.8) + 0.7 * math.cos(x * 0.35 + y * 0.65)
                    if d_arm <= 0.75 and dist_c > 7.5:
                        cv.put(x, y, c_mag2 if surge else (c_mag1 if y < 18 else c_red1))
                    elif ridge > 0.82 and y < 25:
                        cv.put(x, y, c_mag3 if (surge and ridge > 1.2) else (c_mag2 if ridge > 1.15 else c_mag1))
                    elif ridge > 0.22:
                        cv.put(x, y, c_red2 if surge else (c_red1 if (x + y) % 2 == 0 else c_mag0))
                    elif ridge > -0.45:
                        cv.put(x, y, c_plum2)
                    else:
                        cv.put(x, y, c_plum1 if y < 21 else c_plum0)

        # Pulsing malice pustules around the tendrils (cycle brightness across f0..f3!)
        nodules = [(7, 10, 0), (24, 10, 1), (8, 24, 2), (23, 24, 3), (12, 6, 1), (20, 6, 3)]
        for nx, ny, nphase in nodules:
            active = ((f + nphase) % 2 == 0) or surge
            cv.rect(nx - 1, ny - 1, nx + 1, ny + 1, c_red2 if active else c_red1)
            cv.put(nx, ny, c_mag3 if (active and surge) else (c_mag2 if active else c_mag1))
            if active:
                cv.put(nx - 1, ny - 1, c("red", 4) if surge else c_mag3)

        # Fleshy Magenta Eyelids & Glowing Golden-Amber Malice Eyeball!
        lid_max = lid_heights[f]
        pw = pupil_widths[f]
        for y in range(7, 25):
            for x in range(6, 26):
                nx = (x - 15.5) / 8.0
                if abs(nx) > 1.12:
                    continue
                lid_h = lid_max * max(0.0, 1.0 - nx * nx * 0.88)
                dy = abs(y - 15.5)
                if f == 3:
                    # Ominous blink: heavy closed fleshy eyelids + clenched crimson-amber seam at y=15..16!
                    if dy <= 4.2 * max(0.0, 1.0 - nx * nx * 0.82):
                        if y == 15 and abs(nx) < 0.82:
                            # Glowing ember crack peeking between clenched lids
                            cv.put(x, y, c("orange", 4) if abs(x - 15.5) < 2.0 else c_red2)
                        elif y == 16 and abs(nx) < 0.88:
                            cv.put(x, y, c_sock)
                        elif y < 15:
                            cv.put(x, y, c_mag2 if y in (12, 13) else c_mag1)
                        else:
                            cv.put(x, y, c_red1 if y == 17 else c_plum1)
                    continue

                if lid_h < dy <= lid_h + 1.85:
                    if y < 15.5:
                        cv.put(x, y, c_mag3 if (surge and dy <= lid_h + 0.8) else (c_mag2 if dy <= lid_h + 0.9 else c_mag1))
                    else:
                        cv.put(x, y, c_red2 if dy <= lid_h + 0.9 else c_plum0)
                elif dy <= lid_h:
                    edge_dist = lid_h - dy
                    r_eye = math.hypot((x - 15.5) / 6.8, (y - 15.5) / max(1.8, lid_max))
                    if edge_dist < 0.55 or r_eye > 0.98:
                        col = c_sock
                    elif r_eye > 0.82:
                        col = c("orange", 2) if y > 16 else c("orange", 3)
                    elif r_eye > 0.60:
                        col = c("orange", 4) if not surge else c("yellow", 4)
                    elif r_eye > 0.34:
                        col = c("yellow", 5) if surge else c("yellow", 4)
                    else:
                        col = c("cream", 6) if surge else c("yellow", 5)
                    cv.put(x, y, col)

        # Vertical Cat-Like Dark Slit Pupil + Corneal Glint (when eye is open/squinting: f=0,1,2)
        if f != 3:
            y_top = max(10, int(math.ceil(15.5 - lid_max + 0.6)))
            y_bot = min(21, int(math.floor(15.5 + lid_max - 0.6)))
            for y in range(y_top, y_bot + 1):
                # Fiery crimson-amber inner iris halo around slit
                cv.put(14, y, c("red", 3) if 13 <= y <= 18 else c("orange", 3))
                cv.put(17, y, c("red", 3) if 13 <= y <= 18 else c("orange", 3))
                cv.put(15, y, c_out)
                if pw > 0.8:
                    cv.put(16, y, c_out if y_top < y < y_bot else c_sock)
                else:
                    # f1 razor-thin contracted slit pupil during bright surge!
                    cv.put(16, y, c("red", 3) if 13 <= y <= 18 else c("orange", 4))
            # Wet corneal specular glint
            glint_y = max(y_top, 13 if f == 2 else 12)
            cv.put(13, glint_y, c("cream", 6))
            if f in (0, 1):
                cv.put(14, glint_y, c("cream", 6))
                cv.put(18, min(y_bot, 17), c("yellow", 5))

        frames.append(cv.im)
    return frames


# ==============================================================================
# 11. `anim-windmill-blades` (2x2T = 32x32, 4f @ 6fps, mode="overhang_all", og="structure")
#     Crisp Hateno wooden-and-cream-canvas windmill sails rotating smoothly
#     through 0°/22.5°/45°/67.5° (exact 90° rotational symmetry loop)!
# ==============================================================================
def build_anim_windmill_blades() -> list[Image.Image]:
    frames: list[Image.Image] = []
    cx, cy = 15.5, 15.5

    for f in range(4):
        cv = PixCanvas(32, 32)
        c = cv.c
        base_deg = f * 22.5  # 0.0, 22.5, 45.0, 67.5 -> 90.0 wraps seamlessly onto 0.0!
        base_rad = math.radians(base_deg)

        # Sample every pixel against the 4 symmetric blades (90° apart) in blade-local coordinates
        # Blade k points along unit vector u = (cos a, sin a), trailing sail side along v = (-sin a, cos a)
        sail_mask: dict[tuple[int, int], tuple[str, float, float]] = {}

        for y in range(32):
            for x in range(32):
                dx = x - cx
                dy = y - cy
                r_c = math.hypot(dx, dy)
                if r_c <= 2.7 or r_c > 15.0:
                    continue

                hit: tuple[str, float, float] | None = None
                for k in range(4):
                    ang = base_rad + k * (math.pi / 2.0)
                    ca, sa = math.cos(ang), math.sin(ang)
                    # u = radial distance along spar, v = perpendicular offset toward trailing canvas sail
                    u = dx * ca + dy * sa
                    v = -dx * sa + dy * ca

                    if 2.4 <= u <= 14.3 and abs(v) <= 0.68:
                        hit = ("spar", u, v)
                        break
                    elif 4.0 <= u <= 13.6 and 0.68 < v <= 4.35:
                        # Slight taper near hub and tip for crisp Hateno sail silhouette
                        max_v = 4.25 if 5.0 <= u <= 12.6 else 3.55
                        if v <= max_v:
                            # Wooden lattice cross-ribs at u ~ 4.4, 7.4, 10.4, 13.2 or outer batten rail
                            is_rib = (
                                abs(u - 4.3) < 0.48
                                or abs(u - 7.4) < 0.45
                                or abs(u - 10.4) < 0.45
                                or abs(u - 13.2) < 0.50
                                or v > max_v - 0.62
                            )
                            hit = ("rib" if is_rib else "sail", u, v)
                            break
                if hit is not None:
                    sail_mask[(x, y)] = hit

        # Render sail & spar pixels with consistent top-left world lighting & crisp dark outlines
        for (x, y), (kind, _u, v) in sail_mask.items():
            # Top-left directional world illumination
            lit_nw = ((x - 1, y) not in sail_mask) or ((x, y - 1) not in sail_mask)
            shd_se = ((x + 1, y) not in sail_mask) or ((x, y + 1) not in sail_mask)

            if kind == "spar":
                if shd_se and not lit_nw:
                    col = c("darkwood", 1)
                elif lit_nw:
                    col = c("cedar", 5) if (x + y < 31) else c("cedar", 4)
                else:
                    col = c("wood", 4)
            elif kind == "rib":
                if shd_se and not lit_nw:
                    col = c("wood", 2)
                elif lit_nw:
                    col = c("cedar", 4)
                else:
                    col = c("wood", 3)
            else:
                # Taut cream-canvas Hateno windmill sail!
                if lit_nw:
                    col = c("cream", 6) if (x + y < 32) else c("cream", 5)
                elif shd_se:
                    col = c("cream", 2)
                else:
                    col = c("cream", 5) if v < 2.4 else c("cream", 4)
            cv.put(x, y, col)

        # Central Octagonal Forged-Iron & Cedar Rotor Hub Boss (r <= 3.0) with 4 rotating bolts!
        for y in range(12, 20):
            for x in range(12, 20):
                d = math.hypot(x - cx, y - cy)
                if d <= 3.05:
                    if d > 2.35:
                        col = c("kuro", 1) if (x + y > 31) else c("steel", 2)
                    elif d > 1.25:
                        col = c("cedar", 4) if (x + y <= 30) else c("wood", 2)
                    else:
                        col = c("steel", 5) if (x <= 15 and y <= 15) else c("steel", 3)
                    cv.put(x, y, col)

        # 4 rotating iron rivet glints on the hub collar (90° symmetric!)
        for k in range(4):
            ang = base_rad + math.pi / 4.0 + k * (math.pi / 2.0)
            bx = round(cx + 2.0 * math.cos(ang))
            by = round(cy + 2.0 * math.sin(ang))
            cv.put(bx, by, c("cream", 5) if (bx + by <= 31) else c("steel", 4))

        frames.append(cv.im)
    return frames


# ==============================================================================
# 12. `anim-shrine-teleporter-pad` (2x2T = 32x32, 6f @ 8fps, mode="flat", og="structure")
#     Walkable carved Sheikah travel medallion / warp stone pad with luminous
#     cyan-gold concentric rune rings pulsing outward!
# ==============================================================================
def build_anim_shrine_teleporter_pad() -> list[Image.Image]:
    frames: list[Image.Image] = []
    cx, cy = 15.5, 15.5
    rx_pad, ry_pad = 14.0, 12.2  # 3/4 foreshortened walkable circular stone medallion

    for f in range(6):
        cv = PixCanvas(32, 32)
        c = cv.c
        # Outward radial pulse phase in [0, 1) advancing 1/6 per frame (100% seamless at f=6!)
        phase = f / 6.0

        for y in range(2, 31):
            for x in range(1, 31):
                nx = (x - cx) / rx_pad
                ny = (y - cy) / ry_pad
                r = math.hypot(nx, ny)

                # Grounded south plinth thickness & contact shadow (y > cy)
                if r > 1.0:
                    ny_riser = (y - (cy + 1.6)) / ry_pad
                    r_riser = math.hypot(nx, ny_riser)
                    if y > cy + 2 and r_riser <= 1.02:
                        cv.put(x, y, c("kuro", 0) if r_riser > 0.94 else c("kuro", 1))
                    continue

                ang = math.atan2(ny, nx)
                adeg = math.degrees(ang) % 360.0

                # Traveling radial wave value: peaks at r == phase (and wraps radially with period 0.55)
                # Using cos(2*pi*(r - phase)) gives a smooth single outward-expanding wave crest every 6 frames!
                wave = 0.5 + 0.5 * math.cos(2.0 * math.pi * (r * 1.15 - phase))

                # 1) Outer beveled bronze-and-slate rim (0.86 < r <= 1.0)
                is_cardinal = any(abs(((adeg - cd + 180.0) % 360.0) - 180.0) < 13.0 for cd in (0.0, 90.0, 180.0, 270.0))
                is_diag_clasp = any(abs(((adeg - cd + 180.0) % 360.0) - 180.0) < 8.0 for cd in (45.0, 135.0, 225.0, 315.0))

                if r > 0.92:
                    if is_cardinal:
                        # Antique bronze-gold cardinal clasp resonating with golden glow as wave hits rim!
                        col = c("yellow", 4) if wave > 0.72 else (c("yellow", 3) if (x + y < 31) else c("yellow", 1))
                    else:
                        col = c("ibushi", 4) if (x + y < 29) else (c("kuro", 2) if y < cy + 4 else c("kuro", 0))
                    cv.put(x, y, col)
                    continue

                if 0.80 <= r <= 0.92:
                    if is_cardinal:
                        col = c("cream", 5) if (wave > 0.75 and r < 0.88) else c("yellow", 3)
                    elif is_diag_clasp:
                        col = c("yellow", 3) if wave > 0.65 else c("straw", 2)
                    else:
                        # Outer engraved Sheikah rune ring!
                        if wave > 0.80:
                            col = c("glass", 6)
                        elif wave > 0.52:
                            col = c("teal", 4)
                        else:
                            col = c("teal", 2)
                    cv.put(x, y, col)
                    continue

                # 2) Middle concentric rune ring (0.48 <= r <= 0.58)
                if 0.48 <= r <= 0.58:
                    # Broken ancient Sheikah rune dashes around middle track
                    is_dash = (int(adeg / 15.0) % 2 == 0)
                    if is_dash:
                        if wave > 0.78:
                            col = c("white", 6)
                        elif wave > 0.48:
                            col = c("teal", 5)
                        else:
                            col = c("teal", 3)
                    else:
                        col = c("glass", 4) if wave > 0.72 else c("kuro", 2)
                    cv.put(x, y, col)
                    continue

                # 3) Inner gold-trimmed sigil ring (0.24 <= r <= 0.33)
                if 0.24 <= r <= 0.33:
                    if is_cardinal:
                        col = c("yellow", 4) if wave > 0.6 else c("yellow", 2)
                    else:
                        col = c("glass", 6) if wave > 0.72 else (c("teal", 4) if wave > 0.38 else c("teal", 2))
                    cv.put(x, y, col)
                    continue

                # 4) Central Sheikah Warp Core (r < 0.24)
                if r < 0.24:
                    if r < 0.11:
                        col = c("white", 6) if f in (0, 1, 5) else c("glass", 6)
                    else:
                        col = c("glass", 6) if wave > 0.55 else c("teal", 4)
                    cv.put(x, y, col)
                    continue

                # 5) Radial constellation spokes & carved dark Sheikah slate floor field
                is_spoke = any(abs(((adeg - cd + 180.0) % 360.0) - 180.0) < 5.5 for cd in (0.0, 90.0, 180.0, 270.0))
                if is_spoke and 0.33 < r < 0.80:
                    col = c("teal", 4) if wave > 0.68 else c("tile", 2)
                else:
                    # Subtle carved slate quadrants shaded in 3/4 top-left lighting
                    lit_q = (x < 16 and y < 16)
                    col = c("pavement", 2) if lit_q else (c("kuro", 2) if (x + y) % 3 != 0 else c("kuro", 1))
                cv.put(x, y, col)

        # 6) Four orbiting luminous cyan-gold constellation motes gliding along r=0.68
        #    4-fold symmetry: 15°/frame * 6 frames = 90° exact seamless wrap!
        orb_rad = math.radians(22.5 + f * 15.0)
        for k in range(4):
            a = orb_rad + k * (math.pi / 2.0)
            ox = round(cx + 0.68 * rx_pad * math.cos(a))
            oy = round(cy + 0.68 * ry_pad * math.sin(a))
            cv.put(ox, oy, c("white", 6))
            # Trailing cyan glint behind the orbiting rune mote
            ta = a - 0.18
            tx = round(cx + 0.68 * rx_pad * math.cos(ta))
            ty = round(cy + 0.68 * ry_pad * math.sin(ta))
            if (tx, ty) != (ox, oy):
                cv.put(tx, ty, c("teal", 5))

        frames.append(cv.im)
    return frames


# ==============================================================================
# Catalog Specification & Verification Pipeline
# ==============================================================================
@dataclass(frozen=True)
class AnimSpec:
    slug: str
    name: str
    width_tiles: int
    height_tiles: int
    frames: int
    fps: int
    mode: str
    og: str
    tags: list[str]
    bg_kind: str  # "meadow" | "shrine" | "castle" | "water" | "volcano" | "hotspring" | "forest" | "malice" | "sky_roof"
    builder: Callable[[], list[Image.Image]]


ANIM_SPECS: list[AnimSpec] = [
    AnimSpec(
        slug="anim-campfire-cookpot",
        name="야영 모닥불과 끓는 요리솥",
        width_tiles=2,
        height_tiles=2,
        frames=4,
        fps=7,
        mode="landmark",
        og="front_prop",
        tags=["야영", "모닥불", "요리솥", "불", "연기", "애니메이션"],
        bg_kind="meadow",
        builder=build_anim_campfire_cookpot,
    ),
    AnimSpec(
        slug="anim-sheikah-blue-brazier",
        name="시커 푸른 고대 불꽃 화로",
        width_tiles=1,
        height_tiles=2,
        frames=4,
        fps=8,
        mode="tall_1w",
        og="front_prop",
        tags=["시커", "푸른불꽃", "화로", "고대", "퍼즐", "애니메이션"],
        bg_kind="shrine",
        builder=build_anim_sheikah_blue_brazier,
    ),
    AnimSpec(
        slug="anim-royal-wall-torch",
        name="하이랄 왕궁 금장 벽걸이 횃불",
        width_tiles=1,
        height_tiles=2,
        frames=4,
        fps=8,
        mode="tall_1w",
        og="front_prop",
        tags=["왕궁", "횃불", "조명", "불", "벽걸이", "애니메이션"],
        bg_kind="castle",
        builder=build_anim_royal_wall_torch,
    ),
    AnimSpec(
        slug="anim-waterfall-cascade",
        name="청록 절벽 폭포와 물보라 소",
        width_tiles=2,
        height_tiles=3,
        frames=4,
        fps=9,
        mode="landmark",
        og="structure",
        tags=["폭포", "물", "절벽", "물보라", "자연", "애니메이션"],
        bg_kind="water",
        builder=build_anim_waterfall_cascade,
    ),
    AnimSpec(
        slug="anim-crystal-water-shimmer",
        name="맑은 수면 윤슬 반짝임 오버레이",
        width_tiles=1,
        height_tiles=1,
        frames=4,
        fps=5,
        mode="flat",
        og="terrain",
        tags=["물", "윤슬", "물결", "오버레이", "자연", "애니메이션"],
        bg_kind="water",
        builder=build_anim_crystal_water_shimmer,
    ),
    AnimSpec(
        slug="anim-lava-bubble-vent",
        name="화산 용암 기포 분출구",
        width_tiles=2,
        height_tiles=2,
        frames=4,
        fps=6,
        mode="landmark",
        og="terrain",
        tags=["화산", "용암", "고론", "분화구", "위험", "애니메이션"],
        bg_kind="volcano",
        builder=build_anim_lava_bubble_vent,
    ),
    AnimSpec(
        slug="anim-hotspring-steam",
        name="온천 수증기 김 피어오름 오버레이",
        width_tiles=2,
        height_tiles=2,
        frames=4,
        fps=5,
        mode="overhang_all",
        og="organic",
        tags=["온천", "수증기", "안개", "오버레이", "자연", "애니메이션"],
        bg_kind="hotspring",
        builder=build_anim_hotspring_steam,
    ),
    AnimSpec(
        slug="anim-fairy-motes",
        name="숲의 요정 반딧불이 선회 오버레이",
        width_tiles=2,
        height_tiles=2,
        frames=6,
        fps=7,
        mode="overhang_all",
        og="organic",
        tags=["요정", "반딧불이", "신성", "숲", "오버레이", "애니메이션"],
        bg_kind="forest",
        builder=build_anim_fairy_motes,
    ),
    AnimSpec(
        slug="anim-korok-petal-swirl",
        name="코록 숲 벚꽃잎·나뭇잎 산들바람 소용돌이",
        width_tiles=2,
        height_tiles=2,
        frames=6,
        fps=7,
        mode="overhang_all",
        og="organic",
        tags=["코록", "벚꽃", "나뭇잎", "바람", "숲", "오버레이", "애니메이션"],
        bg_kind="forest",
        builder=build_anim_korok_petal_swirl,
    ),
    AnimSpec(
        slug="anim-malice-eye-pulse",
        name="재앙의 원념 눈알 맥동·깜빡임",
        width_tiles=2,
        height_tiles=2,
        frames=4,
        fps=6,
        mode="landmark",
        og="organic",
        tags=["원념", "재앙", "눈알", "기믹", "위험", "애니메이션"],
        bg_kind="malice",
        builder=build_anim_malice_eye_pulse,
    ),
    AnimSpec(
        slug="anim-windmill-blades",
        name="하테노 목조·캔버스 풍차 날개 회전",
        width_tiles=2,
        height_tiles=2,
        frames=4,
        fps=6,
        mode="overhang_all",
        og="structure",
        tags=["풍차", "하테노", "마을", "회전", "건물", "애니메이션"],
        bg_kind="sky_roof",
        builder=build_anim_windmill_blades,
    ),
    AnimSpec(
        slug="anim-shrine-teleporter-pad",
        name="시커 고대 워프 트래블 메달리온 발판",
        width_tiles=2,
        height_tiles=2,
        frames=6,
        fps=8,
        mode="flat",
        og="structure",
        tags=["시커", "워프", "사당", "룬", "발판", "애니메이션"],
        bg_kind="shrine",
        builder=build_anim_shrine_teleporter_pad,
    ),
]


def count_frame_diff_pixels(a: Image.Image, b: Image.Image) -> int:
    assert a.size == b.size
    da = a.tobytes()
    db = b.tobytes()
    diff = 0
    for i in range(0, len(da), 4):
        if da[i : i + 4] != db[i : i + 4]:
            diff += 1
    return diff


def make_swatch_bg(w: int, h: int, kind: str) -> Image.Image:
    """Create a subtle, context-appropriate 1x pixel-art tile backdrop for VQA & GIF preview."""
    im = Image.new("RGBA", (w, h), (28, 30, 42, 255))
    px = im.load()
    for y in range(h):
        for x in range(w):
            checker = ((x // 8) + (y // 8)) % 2
            n = h2(x, y, 19) % 5
            if kind == "meadow":
                col = R["lawn"][2 if n else 1] if checker == 0 else R["foliage"][3 if n < 3 else 2]
            elif kind == "forest":
                col = R["foliage"][1 if n else 0] if checker == 0 else R["foliage"][2 if n < 3 else 1]
            elif kind == "water":
                col = R["teal"][2 if n < 3 else 1] if checker == 0 else R["glass"][3 if n < 2 else 2]
            elif kind == "hotspring":
                col = R["teal"][3 if n < 2 else 2] if checker == 0 else R["glass"][3]
            elif kind == "volcano":
                col = R["asphalt"][1 if n else 0] if checker == 0 else R["cha"][1]
            elif kind == "malice":
                col = R["ink"][1 if n < 2 else 0] if checker == 0 else R["kuro"][1]
            elif kind == "castle":
                col = R["pavement"][1 if n < 3 else 2] if checker == 0 else R["concrete"][1]
            elif kind == "sky_roof":
                col = R["tile"][2 if n < 3 else 3] if checker == 0 else R["kawara"][2]
            else:  # shrine
                col = R["kuro"][2 if n < 3 else 1] if checker == 0 else R["tarmac"][1]
            px[x, y] = col
    return im


def render_vqa_sheet_4x(
    specs: list[AnimSpec],
    frames_map: dict[str, list[Image.Image]],
    diff_map: dict[str, list[int]],
    out_path: Path,
) -> None:
    scale = 4
    pad_x = 18
    header_h = 54
    row_gap = 12

    rows_meta: list[tuple[AnimSpec, int]] = []
    total_h = header_h + 12
    for sp in specs:
        fw = sp.width_tiles * T * scale
        fh = sp.height_tiles * T * scale
        row_h = max(fh + 28, 96)
        rows_meta.append((sp, row_h))
        total_h += row_h + row_gap

    sheet_w = 1360
    sheet = Image.new("RGBA", (sheet_w, total_h), (20, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad_x, 10),
        "Wild-Frontier Wave 5 (Batch 5) - 12 Environmental Looping Tile Animations [4x Frame-by-Frame VQA]",
        fill=(242, 245, 252, 255),
    )
    draw.text(
        (pad_x, 30),
        "Palette Lock: fable-city.json ONLY (pv=0, av=0, #000000=0px, binary alpha 0|255) | Seamless Horizontal Strips",
        fill=(152, 214, 228, 255),
    )

    cy = header_h + 6
    label_col_w = 345

    for idx, (sp, row_h) in enumerate(rows_meta, start=1):
        draw.rounded_rectangle(
            (pad_x - 6, cy, sheet_w - pad_x + 6, cy + row_h - 2),
            radius=6,
            fill=(28, 31, 45, 255),
            outline=(54, 60, 84, 255),
        )
        fw_1x = sp.width_tiles * T
        fh_1x = sp.height_tiles * T
        strip_w = fw_1x * sp.frames
        diffs = diff_map[sp.slug]
        diff_str = "/".join(str(d) for d in diffs)

        draw.text(
            (pad_x + 6, cy + 8),
            f"{idx:02d}. {sp.slug}",
            fill=(246, 226, 152, 255),
        )
        draw.text(
            (pad_x + 6, cy + 26),
            f"{sp.width_tiles}x{sp.height_tiles}T ({fw_1x}x{fh_1x}px) | {sp.frames}f @ {sp.fps}fps | strip {strip_w}x{fh_1x}",
            fill=(206, 214, 232, 255),
        )
        draw.text(
            (pad_x + 6, cy + 44),
            f"mode={sp.mode} | og={sp.og} | bg={sp.bg_kind}",
            fill=(164, 184, 212, 255),
        )
        draw.text(
            (pad_x + 6, cy + 62),
            f"adj diff_px (incl wrap): [{diff_str}]",
            fill=(136, 224, 172, 255),
        )

        frms = frames_map[sp.slug]
        fx_cursor = pad_x + label_col_w
        fy_top = cy + (row_h - fh_1x * scale) // 2 + 4

        for fi, frm in enumerate(frms):
            bg_1x = make_swatch_bg(fw_1x, fh_1x, sp.bg_kind)
            comp_1x = Image.alpha_composite(bg_1x, frm)
            comp_4x = comp_1x.resize((fw_1x * scale, fh_1x * scale), Image.Resampling.NEAREST)

            draw.rectangle(
                (fx_cursor - 1, fy_top - 1, fx_cursor + comp_4x.width, fy_top + comp_4x.height),
                outline=(84, 96, 126, 255),
            )
            sheet.paste(comp_4x, (fx_cursor, fy_top))
            draw.text(
                (fx_cursor + 2, fy_top - 13),
                f"f{fi}",
                fill=(196, 208, 230, 255),
            )
            fx_cursor += comp_4x.width + 14

        cy += row_h + row_gap

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def render_preview_gif_3x(
    specs: list[AnimSpec],
    frames_map: dict[str, list[Image.Image]],
    out_path: Path,
) -> None:
    """Render a 3x looping 4x3 live preview GIF (12 ticks = LCM(4, 6) for 100% seamless loop!)."""
    scale = 3
    cols, rows = 4, 3
    cell_w = 188
    cell_h = 186
    pad = 12
    head_h = 36
    gif_w = pad + cols * (cell_w + pad)
    gif_h = head_h + pad + rows * (cell_h + pad)

    total_ticks = 12  # Exact LCM(4, 6) -> 4f loops 3x seamlessly, 6f loops 2x seamlessly!
    gif_frames: list[Image.Image] = []

    # Pre-build static backdrop tiles for each of the 12 cells so noise doesn't jitter
    cell_bgs: dict[str, Image.Image] = {}
    for sp in specs:
        # Center the sprite inside a cozy 48x48 (or 48x52 for 2x3T) 1x diorama stage!
        stage_w = 48
        stage_h = max(48, sp.height_tiles * T)
        cell_bgs[sp.slug] = make_swatch_bg(stage_w, stage_h, sp.bg_kind)

    for tick in range(total_ticks):
        canvas = Image.new("RGBA", (gif_w, gif_h), (20, 22, 32, 255))
        draw = ImageDraw.Draw(canvas)
        draw.text(
            (pad, 10),
            f"Wild-Frontier Wave 5 — 12 Environmental Tile Animations [3x Live Loop | tick {tick + 1:02d}/12]",
            fill=(240, 244, 252, 255),
        )

        for idx, sp in enumerate(specs):
            gx = idx % cols
            gy = idx // cols
            cx0 = pad + gx * (cell_w + pad)
            cy0 = head_h + pad + gy * (cell_h + pad)

            draw.rounded_rectangle(
                (cx0, cy0, cx0 + cell_w - 1, cy0 + cell_h - 1),
                radius=6,
                fill=(29, 32, 46, 255),
                outline=(58, 66, 92, 255),
            )

            frms = frames_map[sp.slug]
            fi = tick % sp.frames
            frm = frms[fi]

            bg_1x = cell_bgs[sp.slug].copy()
            ox = (bg_1x.width - frm.width) // 2
            oy = (bg_1x.height - frm.height) // 2
            bg_1x.alpha_composite(frm, (ox, oy))

            stage_3x = bg_1x.resize((bg_1x.width * scale, bg_1x.height * scale), Image.Resampling.NEAREST)
            sx = cx0 + (cell_w - stage_3x.width) // 2
            sy = cy0 + 22 + (cell_h - 38 - stage_3x.height) // 2

            draw.rectangle(
                (sx - 1, sy - 1, sx + stage_3x.width, sy + stage_3x.height),
                outline=(86, 98, 128, 255),
            )
            canvas.paste(stage_3x, (sx, sy))

            short_slug = sp.slug.removeprefix("anim-")
            draw.text((cx0 + 7, cy0 + 5), f"{idx + 1:02d}. {short_slug}", fill=(246, 226, 152, 255))
            draw.text(
                (cx0 + 7, cy0 + cell_h - 15),
                f"{sp.width_tiles}x{sp.height_tiles}T | {sp.frames}f@{sp.fps}fps (f{fi})",
                fill=(164, 196, 222, 255),
            )

        # Quantize cleanly with 256-color MEDIANCUT so all 12 strips retain rich ramp colors
        gif_frames.append(canvas.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=135,
        loop=0,
        optimize=False,
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    frames_map: dict[str, list[Image.Image]] = {}
    diff_map: dict[str, list[int]] = {}
    manifest_entries: list[dict[str, object]] = []

    print(f"Generating 12 Wild-Frontier Wave 5 environmental animations -> {OUT_DIR}")
    for idx, sp in enumerate(ANIM_SPECS, start=1):
        frms = sp.builder()
        expected_w = sp.width_tiles * T
        expected_h = sp.height_tiles * T
        if len(frms) != sp.frames:
            raise AssertionError(f"{sp.slug}: expected {sp.frames} frames, got {len(frms)}")
        for fi, frm in enumerate(frms):
            if frm.size != (expected_w, expected_h):
                raise AssertionError(
                    f"{sp.slug} frame {fi}: expected {expected_w}x{expected_h}, got {frm.size}"
                )

        # Verify every adjacent frame pair (including wrap-around f_{N-1} -> f_0) & all pairs!
        adj_diffs: list[int] = []
        for fi in range(sp.frames):
            nxt = (fi + 1) % sp.frames
            d_px = count_frame_diff_pixels(frms[fi], frms[nxt])
            if d_px <= 0:
                raise AssertionError(f"{sp.slug}: frozen duplicate adjacent frames f{fi} == f{nxt}!")
            adj_diffs.append(d_px)
        for i in range(sp.frames):
            for j in range(i + 1, sp.frames):
                if count_frame_diff_pixels(frms[i], frms[j]) <= 0:
                    raise AssertionError(f"{sp.slug}: duplicate frames f{i} == f{j}!")

        strip = pack_strip(frms)
        expected_strip_size = (expected_w * sp.frames, expected_h)
        if strip.size != expected_strip_size:
            raise AssertionError(f"{sp.slug}: strip size {strip.size} != {expected_strip_size}")

        out_png = OUT_DIR / f"{sp.slug}.png"
        strip.save(out_png)

        rep = verify_sprite(
            out_png,
            allowed_rgb,
            forbid_pure_black=True,
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise AssertionError(f"{sp.slug} failed verify_sprite: {rep}")

        # Explicitly ban green pixels on Malice Eye Pulse
        if sp.slug == "anim-malice-eye-pulse":
            green_rgbs = {
                c[:3]
                for rname in ("lawn", "green", "foliage", "moss", "midori")
                for c in R[rname]
            }
            raw = strip.tobytes()
            for bi in range(0, len(raw), 4):
                if raw[bi + 3] and (raw[bi], raw[bi + 1], raw[bi + 2]) in green_rgbs:
                    raise AssertionError("anim-malice-eye-pulse contains forbidden green pixel!")

        frames_map[sp.slug] = frms
        diff_map[sp.slug] = adj_diffs

        manifest_entries.append(
            {
                "slug": sp.slug,
                "name": sp.name,
                "width_tiles": sp.width_tiles,
                "height_tiles": sp.height_tiles,
                "frames": sp.frames,
                "fps": sp.fps,
                "mode": sp.mode,
                "og": sp.og,
                "tags": sp.tags,
                "file": f"{sp.slug}.png",
            }
        )
        print(
            f"  [{idx:02d}/12] {sp.slug:28s} | {strip.width:3d}x{strip.height:2d}px "
            f"({sp.width_tiles}x{sp.height_tiles}T x {sp.frames}f @ {sp.fps}fps) | "
            f"colors={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"blk={rep.pure_black_pixels} | diff_px={adj_diffs}"
        )

    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest -> {manifest_path} ({len(manifest_entries)} entries)")

    render_vqa_sheet_4x(ANIM_SPECS, frames_map, diff_map, QA_SHEET_PATH)
    print(f"Wrote 4x VQA sheet -> {QA_SHEET_PATH}")

    render_preview_gif_3x(ANIM_SPECS, frames_map, PREVIEW_GIF_PATH)
    print(f"Wrote 3x live preview GIF -> {PREVIEW_GIF_PATH}")


if __name__ == "__main__":
    main()
