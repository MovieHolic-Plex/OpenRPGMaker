#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 5: Monster Fortresses, Watchtowers & 16-Mask Spiked Palisade.

Crafts 6 Hero Monster Camp Assets + 1 Complete 16-Mask Spiked Palisade Autotile (22 PNGs total)
using genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255), matching `bokoblin-skull-cave.png`.

Outputs:
  Props (`tiledata/wild-frontier/props/monsters/`):
    1. monster-watchtower.png     (48x64, 3x4)
    2. monster-platform-deck.png  (64x48, 4x3)
    3. explosive-barrel-red.png   (16x16, 1x1)
    4. meat-roast-spit.png        (32x32, 2x2)
    5. skull-totem-pole.png       (16x32, 1x2)
    6. monster-crate-stack.png    (32x32, 2x2)
  16-Mask Fence (`tiledata/wild-frontier/fences/spiked-palisade/`):
    7. m_00.png .. m_15.png       (16 x 16x16, N=1, E=2, S=4, W=8)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import MASKS_16, render_terrain_qa_sheet  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

PROPS_OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "props" / "monsters"
PALISADE_OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "fences" / "spiked-palisade"
REF_SKULL_CAVE = PROPS_OUT_DIR / "bokoblin-skull-cave.png"

VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa"
)
QA_MONSTERS_4X = VQA_DIR / "r1_b5_monsters_4x.png"
QA_PALISADE_3X = VQA_DIR / "r1_b5_palisade_3x.png"

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]


def load_ramps(path: Path) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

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

    def log_beam(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        hi: RGBA,
        mid: RGBA,
        sh: RGBA,
        vertical_bias: bool = True,
    ) -> None:
        """Draw a 3px-thick shaded round timber beam between two points."""
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(steps + 1):
            t = i / max(1, steps)
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            if vertical_bias:
                self.put(cx - 1, cy, hi)
                self.put(cx, cy, mid)
                self.put(cx + 1, cy, sh)
            else:
                self.put(cx, cy - 1, hi)
                self.put(cx, cy, mid)
                self.put(cx, cy + 1, sh)

    def rope_knot(self, cx: int, cy: int) -> None:
        """Crisp hemp rope X-lashing knot matching bokoblin-skull-cave.png."""
        c = self.c
        self.put(cx - 1, cy - 1, c("straw", 5))
        self.put(cx, cy - 1, c("straw", 3))
        self.put(cx + 1, cy - 1, c("straw", 4))
        self.put(cx - 1, cy, c("straw", 3))
        self.put(cx, cy, c("straw", 5))
        self.put(cx + 1, cy, c("straw", 2))
        self.put(cx - 1, cy + 1, c("straw", 4))
        self.put(cx, cy + 1, c("straw", 2))
        self.put(cx + 1, cy + 1, c("wood", 0))

    def ellipse_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        core: RGBA,
        rim: RGBA,
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    self.put(x, y, core)
                elif d <= 1.0 and ((x + y) % 2 == 0 or d <= 0.86):
                    self.put(x, y, rim)


# ===========================================================================
# 1. monster-watchtower.png (48x64, 3x4 tiles)
#    Rickety Bokoblin wooden lookout tower: four leaning lashed-log stilts,
#    central rope-and-plank climbing ladder, elevated 3/4 timber deck with
#    crude jagged railings, tattered crimson monster pennant pole & horned skull!
# ===========================================================================
def build_monster_watchtower(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    # Grounded contact shadows anchoring the splayed stilts & central ladder
    cv.ellipse_shadow(23.5, 57.5, 19.5, 4.6, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(6.5, 59.0, 3.8, 2.0, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(40.5, 59.0, 3.8, 2.0, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(23.5, 60.2, 6.5, 2.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) REAR STILTS & BACK X-BRACING (deep shaded timber for 3D depth) ---
    cv.log_beam(11, 55, 14, 27, c("darkwood", 4), c("darkwood", 2), c("darkwood", 0), True)
    cv.log_beam(36, 55, 33, 27, c("darkwood", 3), c("darkwood", 2), c("darkwood", 0), True)

    # Rear X-brace poles behind the central ladder
    cv.line(12, 51, 34, 32, c("darkwood", 2))
    cv.line(12, 52, 34, 33, c("darkwood", 0))
    cv.line(35, 51, 13, 32, c("darkwood", 2))
    cv.line(35, 52, 13, 33, c("darkwood", 0))
    cv.hline(12, 35, 41, c("darkwood", 3))
    cv.hline(12, 35, 42, c("darkwood", 0))

    # Side diagonal braces linking front & rear stilts
    cv.line(7, 52, 13, 35, c("wood", 3))
    cv.line(8, 52, 13, 36, c("wood", 1))
    cv.line(12, 49, 8, 35, c("wood", 2))
    cv.line(40, 52, 34, 35, c("wood", 2))
    cv.line(39, 52, 34, 36, c("darkwood", 0))
    cv.line(35, 49, 39, 35, c("wood", 2))

    # --- 2) FRONT LEANING LASHED-LOG STILTS & FRONT BRACING ---
    # Front-left main leaning log stilt (x=6,y=59 -> x=10,y=28)
    for s in range(33):
        t = s / 32.0
        cy = 59 - s
        cx = int(round(6.0 + t * 4.0))
        cv.put(cx - 1, cy, c("darkwood", 1))
        cv.put(cx, cy, c("cedar", 5) if s % 5 != 0 else c("cedar", 4))
        cv.put(cx + 1, cy, c("wood", 3))
        cv.put(cx + 2, cy, c("darkwood", 0))

    # Front-right main leaning log stilt (x=41,y=59 -> x=37,y=28)
    for s in range(33):
        t = s / 32.0
        cy = 59 - s
        cx = int(round(41.0 - t * 4.0))
        cv.put(cx - 2, cy, c("wood", 1))
        cv.put(cx - 1, cy, c("cedar", 4) if s % 5 != 0 else c("wood", 4))
        cv.put(cx, cy, c("wood", 2))
        cv.put(cx + 1, cy, c("darkwood", 0))

    # Diagonal knee-struts bracing the deck overhang + mid horizontal tie-poles
    cv.log_beam(8, 41, 15, 29, c("cedar", 4), c("wood", 3), c("darkwood", 0), True)
    cv.log_beam(39, 41, 32, 29, c("cedar", 3), c("wood", 2), c("darkwood", 0), True)
    cv.hline(7, 19, 45, c("cedar", 4))
    cv.hline(7, 19, 46, c("wood", 1))
    cv.hline(28, 40, 45, c("cedar", 4))
    cv.hline(28, 40, 46, c("wood", 1))

    # Hemp rope lashings on stilt joints
    cv.rope_knot(8, 45)
    cv.rope_knot(39, 45)
    cv.rope_knot(9, 40)
    cv.rope_knot(38, 40)

    # --- 3) REAR RAILING & PENNANT POLE BASE (behind 3/4 deck surface) ---
    # Rear horizontal rail
    cv.hline(11, 36, 16, c("cedar", 4))
    cv.hline(11, 36, 17, c("wood", 2))
    cv.hline(11, 36, 18, c("darkwood", 0))
    # Rear crooked sharpened pickets (positioned clear of the crimson banner swallowtail!)
    rear_pickets = [(25, 13), (28, 14), (31, 13)]
    for px_r, py_top in rear_pickets:
        cv.put(px_r, py_top, c("cedar", 6))
        cv.put(px_r, py_top + 1, c("cedar", 5))
        cv.put(px_r + 1, py_top + 1, c("wood", 3))
        for py in range(py_top + 2, 21):
            cv.put(px_r, py, c("wood", 4))
            cv.put(px_r + 1, py, c("wood", 1))
        cv.put(px_r, 17, c("straw", 5))
        cv.put(px_r + 1, 17, c("straw", 3))

    # Rear-right sharpened pike / skull-spike corner post (x=34..36, y=10..21)
    cv.put(35, 10, c("cedar", 6))
    cv.put(35, 11, c("cedar", 5))
    cv.put(36, 11, c("cedar", 3))
    for py in range(12, 21):
        cv.put(34, py, c("wood", 4))
        cv.put(35, py, c("wood", 2))
        cv.put(36, py, c("darkwood", 0))
    cv.rope_knot(35, 17)
    # Small crimson rag tied to rear-right post
    cv.put(37, 13, c("red", 4))
    cv.put(37, 14, c("red", 3))
    cv.put(38, 14, c("red", 2))
    cv.put(37, 15, c("maple", 2))
    cv.put(35, 13, c("straw", 5))

    # --- 4) ELEVATED 3/4 TIMBER DECK PLATFORM (y=19..29, x=5..42) ---
    # Under-deck dark shadow fascia & heavy cross-bearer beam
    cv.rect(8, 28, 39, 30, c("darkwood", 0))
    cv.hline(8, 39, 28, c("wood", 2))
    cv.hline(8, 39, 29, c("wood", 1))

    # 4 courses of ragged overhanging rough-hewn wooden deck planks (3/4 top surface)
    plank_courses = [
        (19, 20, 7, 40, [18, 30]),
        (21, 22, 5, 41, [14, 26, 35]),
        (23, 24, 7, 42, [16, 29]),
        (25, 27, 6, 40, [15, 32]),
    ]
    for ci, (y0, y1, x0, x1, joints) in enumerate(plank_courses):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Central ladder climb-through notch on front course
                if ci == 3 and 20 <= x <= 27 and y >= 26:
                    continue
                if x == x0:
                    col = c("cedar", 5) if y == y0 else c("wood", 3)
                elif x == x1:
                    col = c("darkwood", 0)
                elif y == y1 and ci < 3:
                    col = c("wood", 1) if (x + ci) % 4 != 0 else c("darkwood", 1)
                elif x in joints:
                    col = c("wood", 1)
                else:
                    # Warm sunlit rough timber grain across the 3/4 floor plane
                    seg = sum(1 for j in joints if x > j)
                    warm = (ci + seg) % 2 == 0
                    if y == y0:
                        col = c("cedar", 5) if (warm and x < 32) else c("cedar", 4)
                    elif y == 27:
                        col = c("wood", 3) if x < 30 else c("wood", 2)
                    else:
                        col = c("floorwood", 4) if warm else c("wood", 4)
                cv.put(x, y, col)

    # Protruding round log joist ends beneath the front deck lip
    for jx in (11, 16, 31, 36):
        cv.put(jx, 28, c("cedar", 5))
        cv.put(jx + 1, 28, c("cedar", 4))
        cv.put(jx, 29, c("wood", 3))
        cv.put(jx + 1, 29, c("darkwood", 0))

    # --- 5) CRUDE JAGGED SIDE & FRONT RAILINGS (flanking central ladder gap x=19..28) ---
    # Front-left & front-right stout sharpened corner posts rising above the deck
    for px_c, is_left in ((9, True), (37, False)):
        cv.put(px_c, 16, c("cedar", 6))
        cv.put(px_c, 17, c("cedar", 5))
        cv.put(px_c + 1, 17, c("cedar", 4))
        for py in range(18, 30):
            cv.put(px_c - 1, py, c("cedar", 4) if is_left else c("wood", 3))
            cv.put(px_c, py, c("wood", 4) if is_left else c("wood", 2))
            cv.put(px_c + 1, py, c("darkwood", 0))

    # Jagged front-left & front-right pickets
    front_pickets = [(13, 18), (17, 17), (30, 17), (34, 18)]
    for px_f, py_top in front_pickets:
        cv.put(px_f, py_top, c("cedar", 6))
        cv.put(px_f, py_top + 1, c("cedar", 5))
        cv.put(px_f + 1, py_top + 1, c("cedar", 3))
        for py in range(py_top + 2, 28):
            cv.put(px_f, py, c("cedar", 4) if px_f < 24 else c("wood", 4))
            cv.put(px_f + 1, py, c("wood", 1))

    # Front lashed cross-rails left & right of ladder opening
    cv.hline(8, 18, 22, c("cedar", 5))
    cv.hline(8, 18, 23, c("wood", 2))
    cv.hline(29, 39, 22, c("cedar", 5))
    cv.hline(29, 39, 23, c("wood", 2))
    for kx in (9, 13, 17, 30, 34, 37):
        cv.put(kx, 22, c("straw", 5))
        cv.put(kx + 1, 22, c("straw", 3))
        cv.put(kx, 23, c("straw", 4))
    cv.rope_knot(10, 29)
    cv.rope_knot(37, 29)

    # --- 6) CENTRAL ROPE-AND-PLANK CLIMBING LADDER (x=19..28, y=26..61) ---
    for y in range(26, 62):
        t = (y - 26) / 35.0
        lx = int(round(20.0 - t * 1.0))
        rx = int(round(27.0 + t * 1.0))
        # Left ladder rail
        cv.put(lx, y, c("cedar", 5))
        cv.put(lx + 1, y, c("wood", 2))
        # Right ladder rail
        cv.put(rx - 1, y, c("cedar", 4))
        cv.put(rx, y, c("darkwood", 0))

    # 8 uneven lashed wooden plank rungs
    rungs = [
        (29, 0),
        (33, 1),
        (37, 0),
        (41, -1),
        (45, 0),
        (49, 1),
        (53, 0),
        (57, 0),
    ]
    for ry, tilt in rungs:
        t = (ry - 26) / 35.0
        lx = int(round(20.0 - t * 1.0))
        rx = int(round(27.0 + t * 1.0))
        for x in range(lx - 1, rx + 2):
            yy = ry + (1 if (tilt > 0 and x > 23) else (1 if (tilt < 0 and x < 24) else 0))
            cv.put(x, yy, c("cedar", 6) if x < 25 else c("cedar", 5))
            cv.put(x, yy + 1, c("wood", 2) if x < 25 else c("darkwood", 0))
        # Hemp rope wraps binding each rung end
        y_l = ry + (1 if tilt < 0 else 0)
        y_r = ry + (1 if tilt > 0 else 0)
        cv.put(lx, y_l, c("straw", 5))
        cv.put(lx + 1, y_l, c("straw", 3))
        cv.put(rx - 1, y_r, c("straw", 5))
        cv.put(rx, y_r, c("straw", 3))

    # --- 7) TALL PENNANT POLE, CRIMSON MONSTER BANNER & HORNED SKULL TROPHY ---
    # Tall crooked pole rising from rear-left corner post (x=11..12, y=4..21)
    for py in range(4, 21):
        px_p = 11 if py < 13 else 12
        cv.put(px_p, py, c("cedar", 4))
        cv.put(px_p + 1, py, c("wood", 2))
        cv.put(px_p + 2, py, c("darkwood", 0))

    # Horizontal banner crossbar (x=12..24, y=6)
    cv.hline(12, 24, 6, c("cedar", 5))
    cv.hline(12, 24, 7, c("wood", 1))
    cv.rope_knot(12, 6)

    # Tattered crimson monster pennant banner (x=14..23, y=7..16, hanging cleanly above rear rail!)
    for y in range(7, 17):
        for x in range(14, 24):
            rx = x - 14  # 0..9
            # Ragged shredded swallowtail fringes at bottom (y=13..16)
            if y == 13 and rx in (4, 5):
                continue
            if y == 14 and rx in (3, 4, 5, 6):
                continue
            if y == 15 and rx not in (0, 1, 2, 7, 8, 9):
                continue
            if y == 16 and rx not in (0, 1, 8, 9):
                continue

            # Pale painted Bokoblin skull/crescent mark in center of pennant
            if (rx, y) in [
                (3, 9), (4, 9), (5, 9), (6, 9),
                (2, 10), (4, 10), (5, 10), (7, 10),
                (3, 11), (6, 11),
                (4, 12), (5, 12),
            ]:
                col = c("cream", 6) if rx <= 4 else c("cream", 5)
            elif (rx, y) in [(3, 10), (6, 10)]:
                col = c("kuro", 0)  # skull eye dots
            elif (rx, y) in [(4, 11), (5, 11)]:
                col = c("yellow", 4)
            elif rx == 0:
                col = c("red", 4) if y < 13 else c("red", 3)
            elif rx == 9 or y >= 15:
                col = c("maple", 1)
            elif rx >= 7:
                col = c("red", 2)
            else:
                col = c("red", 3) if (x + y) % 4 != 0 else c("red", 4)
            cv.put(x, y, col)

    # Tiny horned skull trophy crowning the pole apex (x=7..16, y=1..5)
    horns = [
        (7, 1, ("cream", 6)), (7, 2, ("cream", 5)), (8, 2, ("cream", 6)), (9, 3, ("cream", 4)),
        (16, 1, ("cream", 5)), (16, 2, ("cream", 4)), (15, 2, ("cream", 5)), (14, 3, ("stone", 3)),
    ]
    for hx, hy, (rmp, idx) in horns:
        cv.put(hx, hy, c(rmp, idx))
    # Sculpted bone cranium (x=9..14, y=2..5)
    cv.hline(10, 13, 2, c("cream", 6))
    cv.hline(9, 14, 3, c("cream", 5))
    cv.put(10, 3, c("cream", 6))
    cv.put(11, 3, c("cream", 6))
    cv.hline(9, 14, 4, c("cream", 4))
    cv.put(10, 4, c("kuro", 0))   # left eye socket
    cv.put(13, 4, c("kuro", 0))   # right eye socket
    cv.hline(10, 13, 5, c("cream", 5))
    cv.put(11, 5, c("kuro", 0))   # nasal notch between teeth
    cv.put(13, 5, c("stone", 2))

    return cv.im


# ===========================================================================
# 2. monster-platform-deck.png (64x48, 4x3 tiles)
#    Elevated crude timber camp platform built on sturdy vertical log pilings
#    with 3/4 wooden deck planks, diagonal X-cross-bracing, crude plank stairs
#    on the right side & four sharpened corner spike posts!
# ===========================================================================
def build_monster_platform_deck(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 48, R)
    c = cv.c

    # Grounded shadow under main stilt platform & right-side plank stairs
    cv.ellipse_shadow(26.0, 39.8, 22.8, 5.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(53.0, 39.2, 9.2, 4.5, c("kuro", 0), c("asphalt", 0))
    cv.rect(8, 37, 44, 42, c("kuro", 0))

    # --- 1) UNDER-DECK CAVITY & REAR VERTICAL LOG PILINGS ---
    cv.rect(8, 28, 44, 36, c("darkwood", 0))
    for rx in (13, 28, 40):
        for y in range(28, 39):
            cv.put(rx, y, c("darkwood", 3))
            cv.put(rx + 1, y, c("darkwood", 2))
            cv.put(rx + 2, y, c("kuro", 0))
    # Rear dark cross-braces visible inside under-deck shadow
    cv.line(14, 37, 27, 29, c("darkwood", 2))
    cv.line(29, 37, 40, 29, c("darkwood", 2))

    # --- 2) STURDY FRONT VERTICAL LOG PILINGS & DIAGONAL X-CROSS-BRACING ---
    # Diagonal X-cross-bracing across left bay (x=10..24) & right bay (x=27..41)
    for bx0, bx1 in ((10, 24), (27, 41)):
        cv.log_beam(bx0, 39, bx1, 29, c("cedar", 4), c("wood", 3), c("darkwood", 0), False)
        cv.log_beam(bx0, 29, bx1, 39, c("cedar", 5), c("wood", 4), c("wood", 1), False)
        cv.rope_knot((bx0 + bx1) // 2, 34)

    # Three thick 4px front vertical log pilings
    for px0 in (7, 24, 41):
        for y in range(27, 43):
            bark_notch = (y + px0) % 6 == 0
            cv.put(px0, y, c("cedar", 4) if not bark_notch else c("wood", 3))
            cv.put(px0 + 1, y, c("wood", 4))
            cv.put(px0 + 2, y, c("wood", 2) if not bark_notch else c("wood", 1))
            cv.put(px0 + 3, y, c("darkwood", 0))
        # Base contact rim
        cv.hline(px0, px0 + 3, 43, c("kuro", 0))
        # Rope bindings at top & bottom of pilings
        cv.rope_knot(px0 + 1, 29)
        cv.rope_knot(px0 + 1, 39)

    # --- 3) REAR CORNER SPIKE POSTS & LOW BACK GUARD RAIL (y=3..11) ---
    def draw_spike_post(px0: int, y_tip: int, y_bot: int) -> None:
        # Conical sharpened pale-cedar spike point (4px wide trunk)
        cv.put(px0 + 1, y_tip, c("cedar", 6))
        cv.put(px0 + 2, y_tip, c("cedar", 5))
        cv.put(px0 + 1, y_tip + 1, c("cedar", 6))
        cv.put(px0 + 2, y_tip + 1, c("cedar", 4))
        cv.put(px0, y_tip + 2, c("cedar", 5))
        cv.put(px0 + 1, y_tip + 2, c("cedar", 5))
        cv.put(px0 + 2, y_tip + 2, c("cedar", 3))
        cv.put(px0 + 3, y_tip + 2, c("wood", 2))
        for y in range(y_tip + 3, y_bot + 1):
            cv.put(px0, y, c("cedar", 4))
            cv.put(px0 + 1, y, c("wood", 4))
            cv.put(px0 + 2, y, c("wood", 2))
            cv.put(px0 + 3, y, c("darkwood", 0))
        # Hemp collar wrap below the sharpened cone
        cv.hline(px0, px0 + 3, y_tip + 4, c("straw", 5))
        cv.put(px0 + 3, y_tip + 4, c("straw", 2))
        cv.hline(px0, px0 + 3, y_tip + 5, c("straw", 3))

    # Low lashed rear guard rail & intermediate sharpened stakes
    cv.hline(9, 42, 8, c("cedar", 4))
    cv.hline(9, 42, 9, c("wood", 2))
    cv.hline(9, 42, 10, c("darkwood", 0))
    for sx in (18, 32):
        cv.put(sx, 5, c("cedar", 6))
        cv.put(sx, 6, c("cedar", 5))
        cv.put(sx + 1, 6, c("cedar", 3))
        for sy in range(7, 11):
            cv.put(sx, sy, c("wood", 4))
            cv.put(sx + 1, sy, c("wood", 1))
        cv.put(sx, 8, c("straw", 5))
        cv.put(sx + 1, 9, c("straw", 3))

    draw_spike_post(6, 2, 12)
    draw_spike_post(42, 2, 12)

    # Small tattered crimson cloth strip tied to rear-left corner spike post
    for ry_c, rx_span in [(7, (4, 5)), (8, (3, 5)), (9, (3, 5)), (10, (4, 5)), (11, (3, 3))]:
        for rx_c in range(rx_span[0], rx_span[1] + 1):
            cv.put(rx_c, ry_c, c("red", 4) if ry_c <= 8 else (c("red", 3) if rx_c == 4 else c("maple", 2)))

    # --- 4) BROAD 3/4 WOODEN DECK PLANK FLOOR (x=5..46, y=10..26) ---
    deck_courses = [
        (10, 12, 6, 45, [19, 34]),
        (13, 15, 5, 46, [15, 28, 39]),
        (16, 18, 6, 46, [22, 36]),
        (19, 21, 4, 46, [14, 27, 38]),
        (22, 24, 6, 45, [18, 32]),
        (25, 26, 5, 45, [16, 29, 40]),
    ]
    for ci, (y0, y1, x0, x1, joints) in enumerate(deck_courses):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = c("cedar", 5) if y == y0 else c("wood", 3)
                elif x == x1 and ci in (0, 4, 5):
                    col = c("darkwood", 0)
                elif y == y1 and ci < 5:
                    col = c("wood", 1) if (x + ci) % 5 != 0 else c("darkwood", 1)
                elif x in joints:
                    col = c("wood", 1)
                elif (x - 1) in joints and y == y0 + 1:
                    col = c("steel", 1)  # iron peg/nail head near plank joint
                elif (x + 1) in joints and y == y0 + 1:
                    col = c("wood", 2)
                else:
                    seg = sum(1 for j in joints if x > j)
                    variant = (ci * 3 + seg) % 3
                    if y == y0:
                        col = c("cedar", 5) if variant != 2 else c("cedar", 4)
                    elif variant == 0:
                        col = c("floorwood", 4) if (x + y) % 7 != 0 else c("cedar", 4)
                    elif variant == 1:
                        col = c("cedar", 4) if (x * 2 + y) % 6 != 0 else c("wood", 4)
                    else:
                        col = c("wood", 4) if y < 25 else c("wood", 3)
                cv.put(x, y, col)

    # Heavy horizontal front ledger beam & projecting joist log ends (y=27..28)
    cv.hline(6, 45, 27, c("wood", 3))
    cv.hline(6, 45, 28, c("darkwood", 0))
    for jx in (11, 16, 21, 30, 35, 39):
        cv.put(jx, 27, c("cedar", 5))
        cv.put(jx + 1, 27, c("cedar", 4))
        cv.put(jx, 28, c("wood", 2))
        cv.put(jx + 1, 28, c("darkwood", 0))

    # Left side low lashed guard timber (x=5..8, y=10..24)
    for y in range(11, 23):
        cv.put(6, y, c("cedar", 5))
        cv.put(7, y, c("wood", 3))
        cv.put(8, y, c("darkwood", 0))

    # --- 5) FRONT CORNER SPIKE POSTS (jutting boldly at front-left & stair head) ---
    draw_spike_post(6, 17, 28)
    draw_spike_post(41, 17, 28)

    # --- 6) CRUDE LASHED PLANK STAIRS ON RIGHT SIDE (x=46..61, y=13..42) ---
    # Rear sloped stringer log & mid support struts
    cv.log_beam(46, 13, 60, 28, c("wood", 4), c("wood", 2), c("darkwood", 0), False)
    for sx_p, sy0, sy1 in [(51, 28, 40), (57, 33, 41)]:
        for sy in range(sy0, sy1 + 1):
            cv.put(sx_p, sy, c("wood", 3))
            cv.put(sx_p + 1, sy, c("wood", 1))
            cv.put(sx_p + 2, sy, c("darkwood", 0))
    cv.line(45, 36, 51, 30, c("wood", 2))

    # 6 distinct 3/4 wooden plank step treads descending Eastward (x=46..60)
    for step in range(6):
        tx0 = 46 + step * 2 + (1 if step >= 3 else 0)
        tx1 = tx0 + 2
        ty0 = 14 + step * 3
        ty1 = ty0 + 9
        for y in range(ty0, ty1 + 1):
            for x in range(tx0, tx1 + 1):
                if y == ty0:
                    col = c("cedar", 6) if x == tx0 else c("cedar", 5)
                elif y == ty1:
                    col = c("darkwood", 0)
                elif x == tx0:
                    col = c("cedar", 5) if y < ty1 - 2 else c("cedar", 4)
                elif x == tx1:
                    col = c("wood", 2) if y < ty1 - 1 else c("darkwood", 0)
                else:
                    col = c("floorwood", 4) if step % 2 == 0 else c("cedar", 4)
                cv.put(x, y, col)
        # Crisp dark vertical step-riser drop shadow between treads!
        cv.vline(tx1, ty0 + 1, ty1, c("wood", 1))
        cv.vline(tx1 + 1, ty0 + 2, ty1 + 1, c("darkwood", 0))

    # Front sloped stair stringer & rickety lashed handrail
    cv.log_beam(45, 25, 60, 40, c("wood", 4), c("wood", 2), c("darkwood", 0), False)
    # Bottom stair newel spike post (x=58..60, y=30..42)
    cv.put(59, 30, c("cedar", 6))
    cv.put(59, 31, c("cedar", 5))
    cv.put(60, 31, c("cedar", 4))
    for py in range(32, 43):
        cv.put(58, py, c("cedar", 4))
        cv.put(59, py, c("wood", 3))
        cv.put(60, py, c("darkwood", 0))
    # Sloped lashed handrail pole with dark underside outline for crisp stair separation
    cv.line(45, 20, 58, 32, c("cedar", 6))
    cv.line(45, 21, 58, 33, c("wood", 3))
    cv.line(45, 22, 58, 34, c("darkwood", 0))
    cv.rope_knot(45, 21)
    cv.rope_knot(59, 33)

    return cv.im


# ===========================================================================
# 3. explosive-barrel-red.png (16x16, 1x1 tile)
#    Iconic BoTW Red Explosive Powder Barrel — banded crimson-red wooden
#    barrel with pale painted skull warning mark & dark iron hoops!
# ===========================================================================
def build_explosive_barrel_red(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, R)
    c = cv.c

    # Grounded shadow
    cv.hline(4, 12, 15, c("kuro", 0))
    cv.hline(2, 13, 14, c("kuro", 0))
    cv.put(14, 13, c("asphalt", 0))
    cv.put(14, 14, c("asphalt", 0))
    cv.put(2, 14, c("asphalt", 0))

    # Barrel horizontal spans per row y=1..13 (bulging cask silhouette)
    spans = {
        1: (5, 10),
        2: (3, 12),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (3, 12),
        13: (4, 11),
    }

    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            # 3/4 elliptical wooden top lid & crimson rim (y=1..3)
            if y == 1:
                col = c("red", 3) if x <= 7 else c("maple", 2)
            elif y == 2:
                if x == x0:
                    col = c("red", 3)
                elif x == x1:
                    col = c("maple", 1)
                elif x == 9:
                    col = c("cedar", 5)  # wooden powder bung stopper
                elif x == 10:
                    col = c("wood", 1)
                else:
                    col = c("maple", 2) if x <= 7 else c("maple", 1)
            elif y == 3:
                if x == x0:
                    col = c("red", 3)
                elif x == x1:
                    col = c("maple", 0)
                elif 4 <= x <= 10:
                    col = c("red", 5) if x <= 7 else c("red", 4)  # sunlit front rim lip
                else:
                    col = c("red", 2)
            else:
                # Cylindrical crimson barrel staves with subtle stave grooves
                if x == x0:
                    col = c("maple", 2)
                elif x == x1 or y == 13:
                    col = c("maple", 0)
                elif x in (3, 4):
                    col = c("red", 4) if y <= 9 else c("red", 3)
                elif x == 5:
                    col = c("red", 3)
                elif x in (6, 7, 8):
                    col = c("red", 3) if x <= 7 else c("red", 2)
                elif x in (9, 10):
                    col = c("brick", 3) if x == 9 else c("red", 1)
                else:
                    col = c("maple", 1)
                # Subtle dark stave seam at x=5 and x=10 outside hoops/skull
                if x == 11 and y in (7, 8, 9, 10):
                    col = c("maple", 1)
            cv.put(x, y, col)

    # Upper & lower curved dark forged iron hoops (3/4 perspective curve)
    for hy_side, hy_mid in ((4, 5), (10, 11)):
        for x in range(2, 14):
            hy = hy_side if x in (2, 3, 12, 13) else hy_mid
            if x == 2:
                col = c("steel", 1)
            elif x in (3, 4):
                col = c("steel", 4) if x == 4 else c("steel", 3)  # metallic left highlight
            elif x in (5, 6, 7, 8):
                col = c("steel", 2) if x != 7 else c("steel", 3)  # rivet glint at x=7
            elif x in (9, 10, 11):
                col = c("steel", 1)
            else:
                col = c("kuro", 0)
            cv.put(x, hy, col)

    # Iconic Pale Painted Bokoblin Skull Warning Emblem on front belly (x=5..10, y=6..10)
    # Sculpted rounded dome + distinct outward Bokoblin horn-ears at (5,6) and (10,6)!
    skull_px = [
        (5, 6, ("cream", 5)), (10, 6, ("cream", 4)),  # flared Bokoblin horn-ears
        (7, 6, ("cream", 6)), (8, 6, ("cream", 5)),   # rounded cranium crown
        (6, 7, ("cream", 6)), (7, 7, ("cream", 6)), (8, 7, ("cream", 5)), (9, 7, ("cream", 5)),
        # Fierce dark eye sockets & nasal bridge (y=8)
        (6, 8, ("kuro", 0)), (7, 8, ("cream", 6)), (8, 8, ("cream", 5)), (9, 8, ("kuro", 0)),
        # Cheekbones & painted fangs (y=9..10)
        (6, 9, ("cream", 5)), (7, 9, ("cream", 6)), (8, 9, ("cream", 5)), (9, 9, ("cream", 4)),
        (6, 10, ("cream", 5)), (8, 10, ("cream", 4)),
    ]
    for sx, sy, (rmp, idx) in skull_px:
        cv.put(sx, sy, c(rmp, idx))

    return cv.im


# ===========================================================================
# 4. meat-roast-spit.png (32x32, 2x2 tiles)
#    Crackling monster campfire with Y-forked wooden spit poles suspending a
#    sizzling golden-brown seared haunch of meat over glowing flames!
# ===========================================================================
def build_meat_roast_spit(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    # Grounded cast shadow under firepit & flanking Y-fork spit stakes
    cv.ellipse_shadow(15.5, 25.0, 10.5, 4.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(4.5, 25.5, 3.2, 1.8, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(26.5, 25.5, 3.2, 1.8, c("kuro", 0), c("asphalt", 0))

    # --- 1) CHARRED ASH BED, CRISSCROSSED FIREWOOD LOGS & FIELDSTONE RING ---
    for y in range(21, 28):
        for x in range(8, 24):
            d = ((x - 15.5) / 7.5) ** 2 + ((y - 24.2) / 3.2) ** 2
            if d <= 1.0:
                if d < 0.42:
                    cv.put(x, y, c("red", 2) if (x + y) % 2 == 0 else c("orange", 2))
                elif d < 0.76:
                    cv.put(x, y, c("darkwood", 1) if (x + y) % 2 == 0 else c("rooftile", 1))
                else:
                    cv.put(x, y, c("darkwood", 0))

    # Crisscrossed burning firewood logs sticking out of the pit
    cv.log_beam(8, 26, 22, 21, c("wood", 3), c("darkwood", 2), c("darkwood", 0), False)
    cv.log_beam(9, 21, 23, 26, c("orange", 2), c("darkwood", 2), c("kuro", 0), False)
    # Glowing ember ends on logs
    for ex, ey in [(12, 23), (14, 24), (17, 23), (19, 24), (15, 25)]:
        cv.put(ex, ey, c("orange", 4) if (ex + ey) % 2 == 0 else c("red", 3))

    # Rough jagged fieldstones ringing the campfire
    stones = [
        (7, 22, 3, 3), (10, 19, 3, 2), (15, 19, 3, 2), (20, 20, 3, 2),
        (22, 22, 3, 3), (20, 25, 4, 3), (15, 26, 4, 3), (10, 25, 4, 3),
    ]
    for sx, sy, sw, sh in stones:
        for dy in range(sh):
            for dx in range(sw):
                if sw >= 3 and sh >= 3 and (dx, dy) in ((0, 0), (sw - 1, 0)):
                    continue
                px_s, py_s = sx + dx, sy + dy
                toward_fire = (py_s <= 23 and dy == sh - 1) or (py_s >= 25 and dy == 0)
                if dx == sw - 1 or dy == sh - 1:
                    col = c("stone", 0)
                elif toward_fire:
                    col = c("orange", 3) if (px_s % 2 == 0) else c("rooftile", 3)
                elif dx == 0 or dy == 0:
                    col = c("stone", 4)
                else:
                    col = c("stone", 2)
                cv.put(px_s, py_s, col)

    # --- 2) CRACKLING CAMPFIRE FLAMES LICKING UP UNDER THE ROAST ---
    flame_pixels = [
        # Outer red/crimson flame licks
        (11, 21, ("red", 3)), (11, 20, ("red", 4)), (12, 18, ("red", 3)),
        (20, 21, ("red", 3)), (20, 20, ("red", 3)), (19, 18, ("red", 3)),
        (14, 16, ("red", 4)), (17, 17, ("red", 3)), (15, 15, ("orange", 4)),
        # Mid bright orange flame tongues
        (12, 22, ("orange", 3)), (12, 21, ("orange", 4)), (12, 19, ("orange", 4)),
        (13, 22, ("orange", 4)), (13, 20, ("orange", 4)), (13, 18, ("orange", 4)), (13, 17, ("orange", 3)),
        (16, 17, ("orange", 4)), (17, 18, ("orange", 4)), (18, 19, ("orange", 4)),
        (18, 21, ("orange", 4)), (19, 21, ("orange", 3)), (19, 22, ("orange", 3)),
        (15, 16, ("orange", 5)), (16, 18, ("orange", 5)),
        # White-hot / golden-yellow inner flame core
        (14, 23, ("yellow", 4)), (15, 23, ("yellow", 5)), (16, 23, ("yellow", 5)), (17, 23, ("orange", 4)),
        (13, 21, ("yellow", 5)), (14, 22, ("yellow", 5)), (15, 22, ("cream", 6)), (16, 22, ("yellow", 5)), (17, 22, ("yellow", 4)),
        (14, 21, ("cream", 6)), (15, 21, ("cream", 6)), (16, 21, ("yellow", 5)), (17, 21, ("yellow", 4)),
        (14, 20, ("yellow", 5)), (15, 20, ("cream", 6)), (16, 20, ("yellow", 5)), (17, 20, ("orange", 4)),
        (14, 19, ("yellow", 5)), (15, 19, ("yellow", 5)), (16, 19, ("orange", 5)),
        (15, 18, ("yellow", 5)), (15, 17, ("yellow", 4)),
        # Rising sizzling sparks
        (10, 16, ("orange", 4)), (21, 15, ("yellow", 5)), (22, 11, ("orange", 4)),
    ]
    for fx, fy, (rmp, idx) in flame_pixels:
        cv.put(fx, fy, c(rmp, idx))

    # --- 3) LEFT & RIGHT Y-FORKED WOODEN SPIT POLES ---
    def draw_y_fork_pole(px_c: int, is_left: bool) -> None:
        # Main vertical stake driven into ground (y=12..26)
        for y in range(12, 27):
            off = 0 if y < 19 else (0 if is_left else 0)
            cv.put(px_c + off - 1, y, c("cedar", 4))
            cv.put(px_c + off, y, c("wood", 3))
            cv.put(px_c + off + 1, y, c("darkwood", 0))
        # Y-fork left & right upper prongs (y=7..12)
        for dy in range(1, 6):
            y = 12 - dy
            spread = 1 if dy <= 2 else 2
            # Left prong of Y
            cv.put(px_c - spread, y, c("cedar", 5) if dy >= 4 else c("cedar", 4))
            cv.put(px_c - spread + 1, y, c("wood", 2))
            # Right prong of Y
            cv.put(px_c + spread - 1, y, c("cedar", 4))
            cv.put(px_c + spread, y, c("darkwood", 0) if dy < 5 else c("wood", 3))
        # Hemp rope wrap around the Y-crotch (y=12..13)
        cv.hline(px_c - 1, px_c + 1, 12, c("straw", 5))
        cv.put(px_c + 1, 12, c("straw", 3))
        cv.hline(px_c - 1, px_c + 1, 13, c("straw", 4))
        # Small brace stone at base
        bx_s = px_c - 2 if is_left else px_c + 1
        cv.rect(bx_s, 24, bx_s + 1, 26, c("stone", 3))
        cv.put(bx_s + 1, 26, c("stone", 0))

    draw_y_fork_pole(4, True)
    draw_y_fork_pole(26, False)

    # --- 4) HORIZONTAL SPIT SKEWER ROD & CROOKED CRANK HANDLE ---
    cv.hline(1, 29, 9, c("wood", 4))
    cv.hline(1, 29, 10, c("darkwood", 1))
    # Spit crank handle on right end (x=29..30, y=9..13)
    cv.vline(29, 9, 12, c("cedar", 4))
    cv.vline(30, 10, 13, c("wood", 1))
    cv.put(30, 12, c("cedar", 5))
    # Rope lashings securing spit rod into Y-forks
    cv.put(4, 10, c("straw", 5))
    cv.put(26, 10, c("straw", 5))

    # --- 5) SIZZLING GOLDEN-BROWN SEARED MONSTER MEAT HAUNCH ON BONE ---
    # Thick white marrow bone knuckles protruding left (x=6..9, y=8..11) & right (x=22..25, y=8..11)
    left_bone = [
        (6, 7, ("stone", 1)), (7, 7, ("stone", 1)),
        (6, 8, ("white", 6)), (7, 8, ("cream", 6)), (8, 8, ("stone", 1)),
        (6, 9, ("white", 6)), (7, 9, ("white", 6)), (8, 9, ("cream", 6)), (9, 9, ("cream", 5)),
        (7, 10, ("cream", 5)), (8, 10, ("cream", 4)), (9, 10, ("stone", 3)),
        (6, 11, ("cream", 5)), (7, 11, ("stone", 1)), (8, 11, ("stone", 1)),
    ]
    right_bone = [
        (23, 8, ("white", 6)), (24, 8, ("cream", 6)),
        (22, 9, ("cream", 6)), (23, 9, ("white", 6)), (24, 9, ("cream", 5)),
        (22, 10, ("cream", 4)), (23, 10, ("stone", 2)), (24, 10, ("cream", 5)),
        (23, 11, ("stone", 1)), (24, 11, ("stone", 1)),
    ]
    for bx, by, (rmp, idx) in left_bone + right_bone:
        cv.put(bx, by, c(rmp, idx))

    # Plump seared drumstick/haunch silhouette (heavier left thigh x=9..18, tapering shank x=19..22)
    for y in range(4, 16):
        for x in range(9, 23):
            rx = 7.2 if x <= 15 else 6.4
            ry_m = 5.4 if x <= 16 else (4.2 - max(0, x - 17) * 0.45)
            if ry_m <= 0.5:
                continue
            cy_m = 9.6 + max(0, x - 17) * 0.12
            d = ((x - 15.0) / rx) ** 2 + ((y - cy_m) / ry_m) ** 2
            if d > 1.0:
                continue

            # Curved char grill-sear arcs across the plump haunch!
            sear = ((x + (y // 2)) in (16, 19, 22)) and (5 < y < 13) and (11 <= x <= 20)

            # Edge contour & fire-lit warm rim
            if d >= 0.78:
                if y >= 13:
                    col = c("orange", 4) if x in (13, 14, 15, 16) else c("red", 2)
                elif x >= 20 or y >= 12:
                    col = c("maple", 1)
                elif y <= 5:
                    col = c("floorwood", 2)
                else:
                    col = c("floorwood", 2)
            elif sear:
                col = c("floorwood", 1) if y < 10 else c("maple", 1)
            else:
                if y <= 6 and 11 <= x <= 16:
                    col = c("yellow", 5) if (x in (12, 13) and y == 6) else c("orange", 5)
                elif y <= 8 and 10 <= x <= 18:
                    col = c("orange", 4) if x <= 15 else c("floorwood", 4)
                elif y <= 11:
                    col = c("floorwood", 4) if x <= 14 else c("rooftile", 4)
                elif y <= 13:
                    col = c("rooftile", 3) if x <= 16 else c("brick", 3)
                else:
                    col = c("orange", 3)
            cv.put(x, y, col)

    # Cut meat cross-section ring around left bone socket (x=9..10, y=7..12)
    cv.put(10, 7, c("kinari", 4))
    cv.put(10, 8, c("red", 4))
    cv.put(10, 11, c("red", 3))
    cv.put(10, 12, c("kinari", 3))
    # Specular fat-glaze sparkle dot
    cv.put(13, 6, c("cream", 6))

    return cv.im


# ===========================================================================
# 5. skull-totem-pole.png (16x32, 1x2 tiles)
#    Tall monster camp boundary totem — lashed crooked post topped with a
#    horned animal skull, bone rib ornaments & ragged red cloth strip!
# ===========================================================================
def build_skull_totem_pole(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    # Grounded shadow & wedged anchor stones at base
    cv.ellipse_shadow(8.0, 28.5, 5.2, 2.2, c("kuro", 0), c("asphalt", 0))

    # Tall crooked bark post (y=9..29, subtle crook x=7..9 -> 6..8 -> 7..9)
    for y in range(9, 30):
        px0 = 6 if 15 <= y <= 21 else 7
        cv.put(px0, y, c("cedar", 4))
        cv.put(px0 + 1, y, c("wood", 3))
        cv.put(px0 + 2, y, c("darkwood", 0))

    # Angled wooden brace stake & wedged fieldstones at base (y=24..29)
    cv.line(4, 28, 7, 23, c("cedar", 4))
    cv.line(5, 28, 7, 24, c("wood", 1))
    # Left & right base stones
    for sx, sy, col in [
        (4, 27, c("stone", 4)), (5, 27, c("stone", 3)), (4, 28, c("stone", 2)), (5, 28, c("stone", 1)),
        (9, 26, c("stone", 4)), (10, 26, c("stone", 3)), (11, 27, c("stone", 2)),
        (9, 27, c("stone", 3)), (10, 27, c("stone", 2)), (9, 28, c("stone", 1)), (10, 28, c("stone", 0)), (11, 28, c("stone", 0)),
    ]:
        cv.put(sx, sy, col)
    cv.rope_knot(8, 24)

    # Horizontal crossbar (x=2..13, y=11)
    cv.hline(2, 13, 11, c("cedar", 5))
    cv.hline(2, 13, 12, c("wood", 1))

    # Ragged crimson cloth banner strip hanging down from crossbar (x=4..11, y=13..23)
    for y in range(13, 24):
        x_shift = -1 if y >= 18 else 0
        for rx in range(5):  # 5px wide cloth streamer
            x = 5 + rx + x_shift
            # Tattered forked bottom tails (y=20..23)
            if y == 20 and rx == 2:
                continue
            if y == 21 and rx in (2, 3):
                continue
            if y == 22 and rx not in (0, 1, 4):
                continue
            if y == 23 and rx not in (0, 4):
                continue

            if (rx, y) in [(1, 15), (2, 15), (3, 15), (2, 17)]:
                col = c("cream", 5)
            elif (rx, y) in [(2, 16)]:
                col = c("yellow", 4)
            elif rx == 0:
                col = c("red", 4) if y < 19 else c("red", 3)
            elif rx == 4 or y >= 21:
                col = c("maple", 1)
            else:
                col = c("red", 3) if (x + y) % 3 != 0 else c("red", 2)
            cv.put(x, y, col)

    # Curved bone rib / tusk ornaments dangling from left & right crossbar ends (y=12..17)
    rib_ornaments = [
        # Left pair of curved pale ribs
        (2, 11, ("straw", 5)), (3, 12, ("cream", 6)), (2, 13, ("cream", 6)),
        (2, 14, ("cream", 5)), (3, 15, ("cream", 4)), (4, 16, ("cream", 3)),
        # Right pair of curved pale ribs
        (13, 11, ("straw", 4)), (12, 12, ("cream", 5)), (13, 13, ("cream", 5)),
        (13, 14, ("cream", 4)), (12, 15, ("cream", 3)), (11, 16, ("stone", 3)),
        # Mid-pole pair of smaller lashed rib bones at y=18..19
        (3, 18, ("cream", 6)), (4, 18, ("cream", 5)), (10, 18, ("cream", 4)), (11, 18, ("stone", 3)),
    ]
    for bx, by, (rmp, idx) in rib_ornaments:
        cv.put(bx, by, c(rmp, idx))

    # Hemp rope X-knot binding crossbar & neck of skull
    cv.rope_knot(7, 11)

    # --- CROWNING HORNED ANIMAL SKULL (x=1..14, y=1..10) ---
    # Sweeping curved ivory horns arcing out & up on both sides
    horns = [
        # Left horn sweeping from temple (4,5) out to (1,2) and tip (2,1)
        (2, 1, ("cream", 6)), (1, 2, ("cream", 6)), (1, 3, ("cream", 5)),
        (2, 3, ("cream", 6)), (2, 4, ("cream", 5)), (3, 4, ("cream", 5)),
        (3, 5, ("cream", 4)), (4, 5, ("stone", 3)),
        # Right horn sweeping from temple (11,5) out to (14,2) and tip (13,1)
        (13, 1, ("cream", 5)), (14, 2, ("cream", 5)), (14, 3, ("cream", 4)),
        (13, 3, ("cream", 5)), (13, 4, ("cream", 4)), (12, 4, ("cream", 4)),
        (12, 5, ("stone", 3)), (11, 5, ("stone", 2)),
    ]
    for hx, hy, (rmp, idx) in horns:
        cv.put(hx, hy, c(rmp, idx))

    # Sculpted beast cranium, dark eye sockets & jagged snout fangs (x=4..11, y=3..10)
    skull_rows = {
        3: (5, 10),
        4: (4, 11),
        5: (4, 11),
        6: (4, 11),
        7: (4, 11),
        8: (5, 10),
        9: (5, 10),
    }
    for y, (x0, x1) in skull_rows.items():
        for x in range(x0, x1 + 1):
            if (x, y) in [(5, 6), (6, 6), (5, 7), (6, 7), (9, 6), (10, 6), (9, 7), (10, 7)]:
                col = c("kuro", 0)  # deep sun-bleached hollow eye sockets
            elif (x, y) in [(7, 8), (8, 8)]:
                col = c("kuro", 0)  # dark nasal slit
            elif x == x1 or (y >= 8 and x >= 9):
                col = c("stone", 2)
            elif y <= 4:
                col = c("cream", 6) if x <= 8 else c("cream", 5)
            elif y == 5:
                col = c("cream", 6) if x == 7 else (c("cream", 5) if x <= 8 else c("cream", 4))
            else:
                col = c("cream", 5) if x <= 7 else c("cream", 4)
            cv.put(x, y, col)

    # Cranial suture line & jagged upper teeth at y=10
    cv.put(8, 4, c("stone", 2))
    cv.put(7, 5, c("stone", 2))
    for tx, col_t in [(5, c("cream", 5)), (7, c("cream", 5)), (8, c("cream", 4)), (10, c("stone", 3))]:
        cv.put(tx, 10, col_t)

    return cv.im


# ===========================================================================
# 6. monster-crate-stack.png (32x32, 2x2 tiles)
#    Stacked rough splintered wooden loot crates, banded supply barrel &
#    resting spiked Boko wooden club leaning beside them!
# ===========================================================================
def build_monster_crate_stack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    # Grounded shadow anchoring crate stack, supply barrel & leaning club
    cv.ellipse_shadow(15.5, 25.8, 13.8, 4.4, c("kuro", 0), c("asphalt", 0))

    # --- 1) BANDED WOODEN SUPPLY BARREL ON RIGHT (x=17..28, y=13..27) ---
    barrel_spans = {
        13: (20, 25),
        14: (18, 27),
        15: (18, 27),
        16: (17, 28),
        17: (17, 28),
        18: (17, 28),
        19: (17, 28),
        20: (17, 28),
        21: (17, 28),
        22: (17, 28),
        23: (17, 28),
        24: (17, 28),
        25: (18, 27),
        26: (19, 26),
    }
    for y, (x0, x1) in barrel_spans.items():
        for x in range(x0, x1 + 1):
            if y == 13:
                col = c("wood", 2)
            elif y == 14:
                if x in (x0, x1):
                    col = c("wood", 1)
                else:
                    col = c("cedar", 4) if x <= 22 else c("wood", 3)
            elif y == 15:
                col = c("cedar", 5) if 19 <= x <= 25 else c("wood", 2)
            else:
                if x == x1 or y == 26:
                    col = c("darkwood", 0)
                elif x == x0:
                    col = c("wood", 2)
                elif x in (18, 19):
                    col = c("cedar", 5) if x == 19 else c("cedar", 4)
                elif x in (20, 21, 22):
                    col = c("floorwood", 4) if x != 21 else c("wood", 4)
                elif x in (23, 24, 25):
                    col = c("wood", 3) if x != 24 else c("wood", 2)
                else:
                    col = c("wood", 1)
            cv.put(x, y, col)

    # Forged dark iron hoops around the supply barrel (y=17..18 and y=23..24)
    for hy_s, hy_m in ((16, 17), (22, 23)):
        for x in range(17, 29):
            hy = hy_s if x in (17, 18, 27, 28) else hy_m
            if x in (18, 19, 20):
                col = c("steel", 4) if x == 19 else c("steel", 3)
            elif x in (21, 22, 23, 24):
                col = c("steel", 2)
            elif x in (25, 26):
                col = c("steel", 1)
            else:
                col = c("kuro", 0)
            cv.put(x, hy, col)

    # --- 2) LARGE ROUGH SPLINTERED WOODEN LOOT CRATE ON BOTTOM-LEFT (x=2..17, y=13..27) ---
    # 3/4 Top plank lid (y=13..16, x=3..17)
    for y in range(13, 17):
        for x in range(3, 18):
            if y == 13 and x in (3, 17):
                continue
            if x == 3 or y == 13:
                col = c("wood", 2)
            elif x == 17:
                col = c("darkwood", 0)
            elif y == 15:
                col = c("wood", 2)  # lid plank gap
            else:
                col = c("cedar", 5) if x <= 10 else c("cedar", 4)
            cv.put(x, y, col)

    # Front nailed slat face with rough diagonal brace & splintered crack gap (y=17..27, x=2..17)
    for y in range(17, 28):
        for x in range(2, 18):
            if x == 17 or y == 27:
                col = c("darkwood", 0)
            elif x == 2:
                col = c("wood", 2)
            elif y in (17, 26) or x in (3, 16):
                # Outer crate frame slats
                col = c("cedar", 5) if (y == 17 and x <= 12) else (c("cedar", 4) if x <= 10 and y < 26 else c("wood", 3))
            elif (x - 4) == (y - 18) or (x - 5) == (y - 18):
                # Diagonal reinforcement batten across front
                col = c("cedar", 5) if (x - 5) == (y - 18) else c("wood", 4)
            elif y == 21 and 9 <= x <= 14:
                # Splintered dark crack between rough planks!
                col = c("kuro", 0) if x in (11, 12, 13) else c("darkwood", 1)
            elif (x, y) in [(5, 23), (6, 22), (6, 23), (7, 24)]:
                # Faded crimson monster paint mark on lower-left slats
                col = c("red", 3) if x <= 6 else c("maple", 2)
            else:
                col = c("wood", 3) if (y % 2 == 0) else c("floorwood", 3)
            cv.put(x, y, col)

    # Iron corner nails on large crate
    for nx, ny in [(3, 18), (16, 18), (3, 25), (16, 25)]:
        cv.put(nx, ny, c("steel", 2))

    # --- 3) SMALLER CROOKED LOOT CRATE STACKED ON TOP (x=6..18, y=4..15) ---
    # 3/4 top lid (y=4..7, x=7..18)
    for y in range(4, 8):
        for x in range(7, 19):
            if y == 4 and x in (7, 18):
                continue
            if x == 18:
                col = c("darkwood", 0)
            elif x == 7 or y == 4:
                col = c("wood", 2)
            elif y == 6:
                col = c("wood", 2)
            else:
                col = c("cedar", 6) if x <= 12 else c("cedar", 5)
            cv.put(x, y, col)

    # Front face of top crate (y=8..14, x=6..18)
    for y in range(8, 15):
        for x in range(6, 19):
            if x == 18 or y == 14:
                col = c("darkwood", 0)
            elif x == 6:
                col = c("wood", 2)
            elif y in (8, 13) or x in (7, 17):
                col = c("cedar", 5) if (x <= 13 and y < 13) else c("wood", 3)
            elif y == 10:
                col = c("darkwood", 1)  # plank seam
            else:
                col = c("floorwood", 4) if x <= 12 else c("wood", 4)
            cv.put(x, y, col)

    # Coarse hemp rope binding strapped vertically over the top crate (x=12..13, y=4..14)
    for y in range(4, 14):
        cv.put(12, y, c("straw", 5) if y < 8 else c("straw", 4))
        cv.put(13, y, c("straw", 3) if y < 8 else c("straw", 2))
    cv.put(12, 8, c("straw", 5))

    # --- 4) RESTING HEAVY SPIKED BOKO WOODEN CLUB LEANING IN FRONT (x=14..29, y=5..29) ---
    # Cast drop shadow of leaning club across crate/barrel seam
    cv.line(15, 28, 22, 13, c("kuro", 0))

    # Tapered wooden handle at bottom-center (14,28) angling up-right to bulbous club head (24,9)
    for s in range(20):
        t = s / 19.0
        cx = int(round(14.0 + t * 10.0))
        cy = int(round(28.0 - t * 19.0))
        if s <= 6:
            # Handle & crimson/hemp grip wrap
            grip = s in (2, 3, 4, 5)
            cv.put(cx, cy, c("straw", 5) if (grip and s % 2 == 0) else (c("red", 3) if grip else c("cedar", 5)))
            cv.put(cx + 1, cy, c("straw", 3) if grip else c("wood", 2))
            cv.put(cx + 1, cy + 1, c("darkwood", 0))
        elif s <= 12:
            # Thickening wooden club neck
            cv.put(cx - 1, cy, c("cedar", 5))
            cv.put(cx, cy, c("floorwood", 4))
            cv.put(cx + 1, cy, c("wood", 3))
            cv.put(cx + 1, cy + 1, c("darkwood", 0))

    # Massive bulbous knotted Boko Club head (cx=24, cy=9, rx=3.8, ry=4.0)
    for y in range(5, 14):
        for x in range(20, 29):
            d = ((x - 24.0) / 3.8) ** 2 + ((y - 9.2) / 3.9) ** 2
            if d <= 1.0:
                if d >= 0.72:
                    col = c("darkwood", 0) if (x >= 26 or y >= 11) else c("wood", 2)
                elif x <= 22 and y <= 8:
                    col = c("cedar", 6)
                elif x <= 24 and y <= 9:
                    col = c("cedar", 5)
                elif x <= 25 and y <= 11:
                    col = c("floorwood", 4)
                else:
                    col = c("wood", 3)
                cv.put(x, y, col)

    # Hemp lashing around club head collar + 3 sharp pale bone/horn spikes jutting from club head!
    cv.put(21, 12, c("straw", 5))
    cv.put(22, 12, c("straw", 4))
    cv.put(22, 13, c("straw", 3))
    club_spikes = [
        # Top-left spike
        (20, 5, ("cream", 6)), (21, 5, ("cream", 6)), (21, 6, ("cream", 4)),
        # Top-crown spike
        (25, 4, ("cream", 6)), (25, 5, ("cream", 5)), (26, 5, ("stone", 3)),
        # Right outward spike
        (29, 8, ("cream", 6)), (28, 8, ("cream", 5)), (28, 9, ("stone", 3)),
    ]
    for sx, sy, (rmp, idx) in club_spikes:
        cv.put(sx, sy, c(rmp, idx))

    return cv.im


# ===========================================================================
# 7. spiked-palisade (m_00.png .. m_15.png, 16 x 16x16 RGBA, N=1, E=2, S=4, W=8)
#    Sharpened pointed wooden log palisade bound with hemp rope lashings &
#    occasional angled defensive spikes — 100% seamless on all 16 masks!
# ===========================================================================
def spx(arr: np.ndarray, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < 16 and 0 <= y < 16:
        arr[y, x] = col


def fpx(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(16, x1), min(16, y1)
    if cx0 < cx1 and cy0 < cy1:
        arr[cy0:cy1, cx0:cx1] = col


def draw_spiked_palisade(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["kuro"][0]         # #14121f crisp contact shadow (not #000000)
    sh_s = R["asphalt"][0]      # #1c1a2c soft outer contact shadow
    dw_0 = R["darkwood"][0]     # #140c14 deep bark outline / inter-log groove
    dw_2 = R["darkwood"][2]     # #331e22 dark bark shadow
    wd_1 = R["wood"][1]         # #33202a shaded right bark
    wd_2 = R["wood"][2]         # #4a2e2c mid-dark bark
    wd_3 = R["wood"][3]         # #633f2e warm weathered log body
    wd_4 = R["wood"][4]         # #7e5536 sunlit log body
    fw_4 = R["floorwood"][4]    # #c48a48 warm golden timber accent
    cd_3 = R["cedar"][3]        # #9a7048 shaved wood cone shade
    cd_4 = R["cedar"][4]        # #b88e5c sunlit bark / rail highlight
    cd_5 = R["cedar"][5]        # #d2ac78 freshly sharpened wood cone
    cd_6 = R["cedar"][6]        # #e6c898 sharp conical point highlight

    rp_2 = R["straw"][2]        # #857644 shaded hemp twine
    rp_3 = R["straw"][3]        # #aa9c5c mid hemp rope
    rp_4 = R["straw"][4]        # #cabe7c sunlit hemp lashing
    rp_5 = R["straw"][5]        # #e4dca4 bright rope knot highlight

    def paint_ew_palisade_col(x: int) -> None:
        """Paint 1 column of E-W vertical sharpened log palisade.

        Crucial seam invariant:
        At both x=0 (cid=0, dx=0) and x=15 (cid=3, dx=3), rows y=0..3 and y=15
        remain alpha=0, while rows y=4..14 are opaque (alpha=255), guaranteeing
        100% E-W boundary match across all masks with E or W!
        """
        cid = (x % 16) // 4     # 0, 1, 2, 3 (four 4px logs per 16px tile)
        dx = x % 4              # 0=left groove, 1=sunlit left, 2=mid trunk, 3=shaded right

        # Staggered sharpened conical log points (y=1..3; x=0 and x=15 start strictly at y=4!)
        if cid in (0, 3):
            # Medium height log (tip at y=2 on dx=1,2)
            if dx in (1, 2):
                spx(arr, x, 2, cd_6 if dx == 1 else cd_5)
                spx(arr, x, 3, cd_5 if dx == 1 else cd_3)
            elif dx == 3 and cid == 0:
                spx(arr, x, 3, dw_2)
            elif dx == 0 and cid == 3:
                spx(arr, x, 3, cd_4)
        elif cid == 1:
            # Tall sharp log point (tip at y=1 on dx=1)
            if dx == 1:
                spx(arr, x, 1, cd_6)
                spx(arr, x, 2, cd_6)
                spx(arr, x, 3, cd_5)
            elif dx == 2:
                spx(arr, x, 2, cd_5)
                spx(arr, x, 3, cd_3)
            elif dx == 0:
                spx(arr, x, 3, cd_4)
            else:
                spx(arr, x, 3, dw_2)
        else:
            # cid == 2: jagged sharp point (tip at y=1 on dx=2)
            if dx == 2:
                spx(arr, x, 1, cd_6)
                spx(arr, x, 2, cd_5)
                spx(arr, x, 3, cd_3)
            elif dx == 1:
                spx(arr, x, 2, cd_6)
                spx(arr, x, 3, cd_5)
            elif dx == 0:
                spx(arr, x, 3, dw_2)
            else:
                spx(arr, x, 3, dw_0)

        # Cylindrical rough bark trunk (y=4..13)
        warm_log = cid in (0, 2)
        for y in range(4, 14):
            if y == 4 and dx in (1, 2):
                # Chiseled collar transition from shaved cone to dark bark
                col = cd_4 if dx == 1 else wd_4
            elif dx == 0:
                col = dw_0 if (y % 5 != 0) else dw_2
            elif dx == 1:
                col = (cd_4 if y < 8 else wd_4) if warm_log else wd_4
            elif dx == 2:
                col = (fw_4 if y == 6 else wd_3) if warm_log else wd_2
            else:
                col = wd_1 if y < 11 else dw_0

            if y == 13:
                col = dw_0 if dx in (0, 3) else wd_1
            spx(arr, x, y, col)

        # Heavy horizontal lashed crossbeam & golden hemp X-knots across y=7..8
        if dx in (1, 2):
            odd = (cid % 2 == 0)
            spx(arr, x, 7, rp_5 if (dx == 1) == odd else rp_3)
            spx(arr, x, 8, rp_3 if (dx == 1) == odd else rp_4)
            spx(arr, x, 9, dw_0)  # crisp drop shadow under rope lashing
        else:
            spx(arr, x, 7, cd_4 if dx == 0 else wd_3)
            spx(arr, x, 8, wd_2 if dx == 0 else dw_2)

        # Secondary lower rope binding at y=11 on logs 0 & 3
        if cid in (0, 3) and dx in (1, 2):
            spx(arr, x, 11, rp_4 if dx == 1 else rp_2)

        # Occasional angled outward defensive stake lashed across log 2 (x=8..11, y=9..12)
        if cid == 2:
            if dx == 0:
                spx(arr, x, 12, cd_6)  # sharp forward defensive spike tip!
            elif dx == 1:
                spx(arr, x, 11, cd_6)
                spx(arr, x, 12, cd_5)
            elif dx == 2:
                spx(arr, x, 10, cd_5)
                spx(arr, x, 11, cd_3)

        # Grounded contact shadow at y=14 (keeps y=15 alpha=0!)
        spx(arr, x, 14, sh_d)

    def paint_ns_palisade_row(y: int, allow_side_spikes: bool = True) -> None:
        """Paint 1 row of N-S vertical sharpened log file along x=4..11.

        Sculpts overlapping conical pointed log tips (^ chevrons every 4px)
        bound along a side rail with hemp knots so N-S rows visually match E-W logs!
        At y=0 (when N=1) and y=15 (when S=1), opaque pixels occupy EXACTLY x=4..11.
        """
        ry = y % 4
        spx(arr, 4, y, dw_0)
        if ry == 0:
            # Pointed conical log apex (x=6..7 bright tip) overlapping dark bark behind (x=5,8,9)
            spx(arr, 5, y, dw_2)
            spx(arr, 6, y, cd_6)
            spx(arr, 7, y, cd_5)
            spx(arr, 8, y, dw_2)
            spx(arr, 9, y, wd_2)  # continuous vertical side lashing rail
        elif ry == 1:
            # Flared shaved wood cone shoulders (x=5..8) + side rail (x=9)
            spx(arr, 5, y, cd_5)
            spx(arr, 6, y, cd_6)
            spx(arr, 7, y, cd_4)
            spx(arr, 8, y, cd_3)
            spx(arr, 9, y, wd_2)
        elif ry == 2:
            # Bark trunk + crisp golden hemp rope binding at x=7..9!
            spx(arr, 5, y, wd_4)
            spx(arr, 6, y, wd_3)
            spx(arr, 7, y, rp_5)
            spx(arr, 8, y, rp_4)
            spx(arr, 9, y, rp_3)
        else:
            # Lower bark trunk & recessed shadow pocket just above the next log tip
            spx(arr, 5, y, wd_3)
            spx(arr, 6, y, dw_2)
            spx(arr, 7, y, dw_0)
            spx(arr, 8, y, wd_1)
            spx(arr, 9, y, wd_1)
        spx(arr, 10, y, dw_0)
        spx(arr, 11, y, sh_d)

        # Occasional outward defensive spikes on interior rows (never touching y=0,15 or x=0,15!)
        if allow_side_spikes:
            if y == 5 and not w:
                spx(arr, 2, 4, cd_6)
                spx(arr, 3, 5, cd_5)
                spx(arr, 3, 6, dw_2)
            elif y == 11 and not e:
                spx(arr, 13, 10, cd_6)
                spx(arr, 12, 11, cd_5)
                spx(arr, 11, 11, cd_3)
                spx(arr, 12, 12, sh_s)

    def paint_king_post(y_bot: int = 13) -> None:
        """Stout sharpened corner / end-cap / junction king-post aligned to x=4..11."""
        # Tall conical sharpened king-post crown (y=1..3, keeps y=0 untouched if not N!)
        if not n:
            spx(arr, 6, 1, cd_6)
            spx(arr, 7, 1, cd_5)
            spx(arr, 5, 2, cd_5)
            spx(arr, 6, 2, cd_6)
            spx(arr, 7, 2, cd_5)
            spx(arr, 8, 2, cd_3)
            spx(arr, 4, 3, dw_2)
            spx(arr, 5, 3, cd_5)
            spx(arr, 6, 3, cd_5)
            spx(arr, 7, 3, cd_4)
            spx(arr, 8, 3, cd_3)
            spx(arr, 9, 3, wd_2)
            spx(arr, 10, 3, dw_0)
        else:
            # Blend cleanly into incoming N spine while keeping raised king-post tip at y=2..3
            spx(arr, 6, 2, cd_6)
            spx(arr, 7, 2, cd_5)
            spx(arr, 5, 3, cd_5)
            spx(arr, 6, 3, cd_6)
            spx(arr, 7, 3, cd_4)
            spx(arr, 8, 3, cd_3)

        for y in range(4, y_bot + 1):
            spx(arr, 4, y, dw_0)
            spx(arr, 10, y, dw_0)
            if y in (7, 8, 11):
                # Heavy double crisscross hemp rope collar around king-post
                odd = (y % 2 == 1)
                spx(arr, 5, y, rp_5 if odd else rp_4)
                spx(arr, 6, y, rp_4 if odd else rp_5)
                spx(arr, 7, y, rp_5 if odd else rp_3)
                spx(arr, 8, y, rp_3 if odd else rp_4)
                spx(arr, 9, y, rp_2)
            elif y == 4:
                spx(arr, 5, y, cd_4)
                spx(arr, 6, y, cd_5)
                spx(arr, 7, y, wd_4)
                spx(arr, 8, y, wd_3)
                spx(arr, 9, y, wd_1)
            elif y == 9:
                spx(arr, 5, y, dw_2)
                spx(arr, 6, y, wd_1)
                spx(arr, 7, y, dw_2)
                spx(arr, 8, y, dw_0)
                spx(arr, 9, y, dw_0)
            else:
                spx(arr, 5, y, cd_4)
                spx(arr, 6, y, wd_4)
                spx(arr, 7, y, fw_4 if y == 6 else wd_3)
                spx(arr, 8, y, wd_2)
                spx(arr, 9, y, wd_1)
            if not (e and 4 <= y <= 14):
                spx(arr, 11, y, sh_d)

        # Outward angled defensive spikes on exposed faces of isolated/corner/end posts
        if not w:
            spx(arr, 2, 9, cd_6)
            spx(arr, 3, 10, cd_5)
            spx(arr, 3, 11, wd_2)
            spx(arr, 2, 14, sh_s)
            spx(arr, 3, 14, sh_d)
        if not e:
            spx(arr, 13, 9, cd_6)
            spx(arr, 12, 10, cd_5)
            spx(arr, 11, 11, cd_3)
            spx(arr, 12, 11, dw_0)
            spx(arr, 12, 14, sh_d)
            spx(arr, 13, 14, sh_s)

        if not s:
            fpx(arr, 4, 14, 12, 15, sh_d)

    # Pure straight horizontal & vertical fast-paths
    if w and e and not n and not s:
        for x in range(16):
            paint_ew_palisade_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_palisade_row(y, allow_side_spikes=True)
        return arr

    # 1) Connected West & East palisade arms
    if w:
        for x in range(0, 7):
            paint_ew_palisade_col(x)
    if e:
        for x in range(8, 16):
            paint_ew_palisade_col(x)

    # 2) Connected North palisade spine up to king-post
    if n:
        for y in range(0, 5):
            paint_ns_palisade_row(y, allow_side_spikes=False)

    # 3) Central stout lashed king-post
    paint_king_post(y_bot=12 if s else 13)

    # 4) Connected South palisade spine overlapping foreground cleanly in 3/4 view
    if s:
        for y in range(8, 16):
            paint_ns_palisade_row(y, allow_side_spikes=(not e and not w))

    return arr


def verify_four_way_seams(slug: str, tiles: dict[int, np.ndarray]) -> list[str]:
    """Strict 16-mask boundary margin & seam continuity check."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, 3] > 0
        for mb in w_masks:
            pb = tiles[mb][:, 0, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: E-W seam alpha mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, 3] > 0
        for mb in n_masks:
            pb = tiles[mb][0, :, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: S-N seam alpha mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


# ===========================================================================
# Visual QA Sheet Renderer (4x Monster Camp Diorama + 24x32 RPG Adventurer)
# ===========================================================================
def extract_scale_character(charset_path: Path, idx: int = 0) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    col = (idx % 4) * 72 + 24
    row = (idx // 4) * 128 + 64
    return sheet.crop((col, row, col + 24, row + 32))


def render_monsters_4x_qa_sheet(
    written_props: dict[str, Path],
    R: Ramps,
    out_path: Path,
) -> None:
    scale = 4
    sw, sh = 256, 156
    scene = Image.new("RGBA", (sw, sh), R["lawn"][2])
    spx_im = scene.load()

    # Calm-contrast steppe turf + beaten dirt monster camp clearing in center
    turf_cols = [R["lawn"][2], R["lawn"][3], R["lawn"][3], R["moss"][3], R["lawn"][4]]
    dirt_cols = [R["earth"][2], R["earth"][3], R["earth"][3], R["earth"][4], R["soil"][3]]
    for y in range(sh):
        for x in range(sw):
            in_camp = (((x - 128.0) / 108.0) ** 2 + ((y - 84.0) / 60.0) ** 2) <= 1.0
            cid = ((x // 3) * 11 + (y // 2) * 17 + ((x + y) // 4) * 5) % 5
            spx_im[x, y] = dirt_cols[cid] if in_camp else turf_cols[cid]
            if x % 16 == 0 and y % 16 == 0:
                spx_im[x, y] = R["earth"][1] if in_camp else R["lawn"][1]

    loaded = {k: Image.open(p).convert("RGBA") for k, p in written_props.items()}
    hero_a = extract_scale_character(CHARSET_PATH, 0)
    hero_b = extract_scale_character(CHARSET_PATH, 2)

    # Top row: 1. monster-watchtower (48x64) | 24x32 Hero | 2. monster-platform-deck (64x48) + Hero on deck | [Ref] bokoblin-skull-cave
    scene.alpha_composite(loaded["monster-watchtower.png"], (12, 8))
    scene.alpha_composite(hero_a, (66, 36))
    scene.alpha_composite(loaded["monster-platform-deck.png"], (98, 20))
    # Place second 24x32 RPG character standing right on the elevated platform deck!
    scene.alpha_composite(hero_b, (116, 4))
    if REF_SKULL_CAVE.is_file():
        ref_im = Image.open(REF_SKULL_CAVE).convert("RGBA")
        scene.alpha_composite(ref_im, (180, 20))

    # Bottom row: 5. skull-totem-pole (16x32) | 3. explosive-barrel-red (16x16) | 4. meat-roast-spit (32x32) | 6. monster-crate-stack (32x32) | 24x32 Hero
    scene.alpha_composite(loaded["skull-totem-pole.png"], (20, 98))
    scene.alpha_composite(loaded["explosive-barrel-red.png"], (58, 114))
    scene.alpha_composite(loaded["explosive-barrel-red.png"], (76, 110))
    scene.alpha_composite(loaded["meat-roast-spit.png"], (108, 98))
    scene.alpha_composite(loaded["monster-crate-stack.png"], (160, 98))
    scene.alpha_composite(hero_a, (206, 98))

    zoomed = scene.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)
    header_h = 36
    footer_h = 32
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (24, 22, 32, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (12, 10),
        "Wild-Frontier R1 Batch 5 (4x) -- Watchtower (48x64) | Platform Deck (64x48) | Red Barrel (16x16) | Roast Spit | Totem | Crate Stack",
        fill=(246, 234, 216, 255),
    )
    labels = [
        (24, header_h + 292, "1. monster-watchtower (48x64)"),
        (390, header_h + 292, "2. monster-platform-deck (64x48)"),
        (728, header_h + 292, "[Style Ref] bokoblin-skull-cave"),
        (32, header_h + 536, "5. skull-totem (16x32)"),
        (214, header_h + 536, "3. explosive-barrel-red (16x16)"),
        (416, header_h + 536, "4. meat-roast-spit (32x32)"),
        (626, header_h + 536, "6. monster-crate-stack (32x32)"),
        (812, header_h + 536, "24x32 Hero"),
    ]
    for lx, ly, txt in labels:
        draw.text((lx + 2, ly + 2), txt, fill=(20, 18, 31, 255))
        draw.text((lx, ly), txt, fill=(250, 243, 220, 255))

    draw.text(
        (12, header_h + zoomed.height + 9),
        "Locked Palette: fable-city.json (pv=0, av=0, #000000=0px, binary alpha) | Scale Ref: FantasyPeople1.png (24x32)",
        fill=(210, 200, 175, 255),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    PROPS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    PALISADE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    VQA_DIR.mkdir(parents=True, exist_ok=True)

    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    prop_builders = [
        ("monster-watchtower.png", build_monster_watchtower),
        ("monster-platform-deck.png", build_monster_platform_deck),
        ("explosive-barrel-red.png", build_explosive_barrel_red),
        ("meat-roast-spit.png", build_meat_roast_spit),
        ("skull-totem-pole.png", build_skull_totem_pole),
        ("monster-crate-stack.png", build_monster_crate_stack),
    ]

    all_ok = True
    written_props: dict[str, Path] = {}

    print("=== Wild-Frontier R1 Batch 5 — 6 Hero Monster Props ===")
    for fname, fn in prop_builders:
        im = fn(R)
        out_p = PROPS_OUT_DIR / fname
        im.save(out_p)
        written_props[fname] = out_p
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{status:4s} | {fname:26s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            all_ok = False

    print("\n=== Wild-Frontier R1 Batch 5 — 16-Mask Spiked Palisade ===")
    palisade_tiles: dict[int, np.ndarray] = {}
    for m in MASKS_16:
        arr = draw_spiked_palisade(m, R)
        palisade_tiles[m] = arr
        fname = f"m_{m:02d}.png"
        out_p = PALISADE_OUT_DIR / fname
        Image.fromarray(arr, "RGBA").save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{status:4s} | spiked-palisade/{fname:8s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            all_ok = False

    seam_errs = verify_four_way_seams("spiked-palisade", palisade_tiles)
    if seam_errs:
        all_ok = False
        for err in seam_errs:
            print(f"SEAM FAIL: {err}")
    else:
        print("SEAM PASS | spiked-palisade m_00..m_15 (0 boundary/seam mismatches across all 16 masks)")

    render_monsters_4x_qa_sheet(written_props, R, QA_MONSTERS_4X)
    print(f"\nQA Sheet (Props 4x)    -> {QA_MONSTERS_4X}")

    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None
    render_terrain_qa_sheet(
        PALISADE_OUT_DIR,
        QA_PALISADE_3X,
        topology="16-mask",
        charset_png=charset,
        scale=3,
    )
    print(f"QA Sheet (Palisade 3x) -> {QA_PALISADE_3X}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
