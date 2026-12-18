#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 4: Exploration Camp, Goddess Statue & Monster Skull Fort.

Generates 4 iconic 3/4 top-down landmarks locked strictly to `fable-city.json`
(pv=0, av=0, pure_black=0, binary alpha 0|255, 25-55 colors per landmark) plus
a 4x meadow QA sheet with a 24x32 scale adventurer from FantasyPeople1.png.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b4_landmarks"
)


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
        self, cx: float, cy: float, rx: float, ry: float,
        core: tuple[int, int, int, int], rim: tuple[int, int, int, int],
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.74:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.87:
                        self.put(x, y, rim)


# ---------------------------------------------------------------------------
# 1. cooking-pot-campfire.png (32x32, 2x2 tiles)
# ---------------------------------------------------------------------------
def build_cooking_pot_campfire(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    # Grounded cast shadow under river-stone ring & stacked logs
    cv.ellipse_shadow(14.5, 25.0, 11.8, 5.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(25.5, 25.8, 5.0, 2.8, c("kuro", 0), c("pavement", 0))

    # Charred ash & ember bed inside stone ring
    for y in range(20, 28):
        for x in range(6, 23):
            d = ((x - 14.0) / 8.0) ** 2 + ((y - 24.0) / 3.6) ** 2
            if d <= 1.0:
                if d < 0.35:
                    cv.put(x, y, c("red", 1) if (x + y) % 2 == 0 else c("orange", 1))
                elif d < 0.72:
                    cv.put(x, y, c("darkwood", 1) if (x * 3 + y) % 2 == 0 else c("soil", 0))
                else:
                    cv.put(x, y, c("darkwood", 0))

    def draw_cobble(cx: int, cy: int, w: int, h: int, fire_dx: int, fire_dy: int) -> None:
        for dy in range(h):
            for dx in range(w):
                if w >= 4 and h >= 3 and dx in (0, w - 1) and dy in (0, h - 1):
                    continue
                px, py = cx + dx, cy + dy
                is_edge = (dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1)
                toward_fire = (
                    (fire_dx < 0 and dx == 0)
                    or (fire_dx > 0 and dx == w - 1)
                    or (fire_dy < 0 and dy == 0)
                    or (fire_dy > 0 and dy == h - 1)
                )
                if dy == h - 1 and not (fire_dy > 0):
                    col = c("stone", 0)
                elif toward_fire and not (dy == h - 1 and fire_dy <= 0):
                    col = c("orange", 4) if (dx + dy) % 2 == 0 else c("rooftile", 4)
                elif is_edge and (dx == w - 1 or dy == h - 1):
                    col = c("stone", 1)
                elif dx <= 1 and dy <= 1:
                    col = c("stone", 5) if (dx == 0 and dy == 0) else c("concrete", 4)
                else:
                    col = c("stone", 3) if (dx + dy) % 2 == 0 else c("concrete", 2)
                cv.put(px, py, col)

    # Back half of river stones
    draw_cobble(8, 19, 4, 3, 1, 1)
    draw_cobble(12, 18, 4, 3, 0, 1)
    draw_cobble(16, 19, 4, 3, -1, 1)
    draw_cobble(5, 21, 4, 3, 1, 1)
    draw_cobble(19, 21, 4, 3, -1, 1)

    # Back central tripod leg (behind pot & steam, x=14..15, y=5..11)
    for y in range(5, 11):
        cv.put(14, y, c("wood", 2))
        cv.put(15, y, c("wood", 0))

    # Crossed burning logs & crackling campfire flames
    cv.line(8, 24, 15, 22, c("darkwood", 2))
    cv.line(8, 25, 15, 23, c("darkwood", 0))
    cv.line(19, 24, 12, 22, c("wood", 2))
    cv.line(19, 25, 12, 23, c("darkwood", 0))
    for ex, ey in [(11, 23), (13, 24), (15, 23), (17, 24), (10, 24)]:
        cv.put(ex, ey, c("red", 3))

    flame_pixels = [
        (8, 21, ("red", 3)), (8, 22, ("red", 2)),
        (9, 19, ("orange", 3)), (9, 20, ("red", 4)), (9, 21, ("orange", 4)), (9, 23, ("red", 3)),
        (10, 20, ("orange", 4)), (10, 21, ("yellow", 4)), (10, 22, ("orange", 4)), (10, 23, ("red", 4)),
        (11, 21, ("yellow", 5)), (11, 22, ("orange", 5)), (11, 23, ("orange", 4)),
        (12, 21, ("yellow", 5)), (12, 22, ("yellow", 5)), (12, 23, ("orange", 5)), (12, 24, ("orange", 3)),
        (13, 21, ("cream", 6)), (13, 22, ("cream", 6)), (13, 23, ("yellow", 4)), (13, 24, ("orange", 4)),
        (14, 21, ("cream", 6)), (14, 22, ("cream", 6)), (14, 23, ("yellow", 5)), (14, 24, ("orange", 5)),
        (15, 21, ("yellow", 5)), (15, 22, ("yellow", 5)), (15, 23, ("yellow", 4)), (15, 24, ("orange", 4)),
        (16, 21, ("yellow", 4)), (16, 22, ("orange", 5)), (16, 23, ("orange", 4)),
        (17, 20, ("orange", 4)), (17, 21, ("orange", 4)), (17, 22, ("orange", 3)), (17, 23, ("red", 4)),
        (18, 19, ("red", 4)), (18, 20, ("orange", 3)), (18, 21, ("red", 3)), (18, 22, ("red", 2)),
        (19, 21, ("red", 3)),
        (7, 18, ("orange", 4)), (20, 17, ("yellow", 5)),
    ]
    for fx, fy, (rmp, idx) in flame_pixels:
        cv.put(fx, fy, c(rmp, idx))

    # Heavy Cast-Iron Cauldron (broad rounded pot belly y=13..21, flared rim y=10..14)
    row_spans = {
        13: (8, 20),
        14: (7, 21),
        15: (7, 21),
        16: (7, 21),
        17: (7, 21),
        18: (8, 20),
        19: (9, 19),
        20: (10, 18),
        21: (12, 16),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            is_left = x == x0
            is_right = x == x1
            is_bot = y == 21 or (y == 20 and x in (10, 11, 17, 18)) or (y == 19 and x in (9, 19))
            if is_left or is_right:
                col = c("rooftile", 1) if y >= 19 else c("kuro", 0)
            elif is_bot:
                col = c("orange", 4) if (12 <= x <= 16 and y == 21) else c("rooftile", 4)
            elif y >= 19:
                col = (c("rooftile", 3) if y == 19 else c("orange", 3)) if 11 <= x <= 17 else c("brick", 1)
            elif y == 18:
                col = c("rooftile", 1) if 11 <= x <= 17 else c("kuro", 1)
            else:
                if x in (x0 + 1, x0 + 2) and y in (15, 16):
                    col = c("steel", 4) if (x == x0 + 2 and y == 15) else c("steel", 3)
                elif x <= 12:
                    col = c("kuro", 3) if y <= 16 else c("kuro", 2)
                elif x <= 16:
                    col = c("kuro", 2)
                else:
                    col = c("kuro", 1)
            cv.put(x, y, col)

    # Cast-iron side ear handles
    for hx, hy in [(6, 14), (6, 15), (22, 14), (22, 15)]:
        cv.put(hx, hy, c("steel", 3) if hx == 6 else c("kuro", 1))
    cv.put(6, 13, c("steel", 4))
    cv.put(22, 13, c("steel", 2))

    # Cauldron 3/4 rolled rim & savory simmering stew
    for y in range(10, 16):
        for x in range(7, 22):
            d_outer = ((x - 14.0) / 7.0) ** 2 + ((y - 12.3) / 2.6) ** 2
            d_inner = ((x - 14.0) / 5.5) ** 2 + ((y - 12.4) / 1.75) ** 2
            if d_inner <= 1.0:
                if (x, y) in [(11, 12), (16, 13)]:
                    col = c("red", 3)
                elif (x, y) in [(12, 12), (17, 12)]:
                    col = c("red", 4)
                elif (x, y) in [(14, 12), (13, 13)]:
                    col = c("foliage", 5)
                elif (x, y) in [(15, 12), (10, 12)]:
                    col = c("cream", 6)
                elif (x, y) in [(13, 12), (16, 12)]:
                    col = c("yellow", 5)
                else:
                    col = c("orange", 4) if (x + y) % 2 == 0 else c("yellow", 4)
                cv.put(x, y, col)
            elif d_outer <= 1.0:
                if y <= 11:
                    col = c("steel", 4) if x <= 14 else c("steel", 2)
                elif y >= 14:
                    col = c("steel", 5) if 10 <= x <= 16 else c("steel", 3)
                elif x <= 9:
                    col = c("steel", 5)
                elif x >= 19:
                    col = c("kuro", 1)
                else:
                    col = c("kuro", 3)
                cv.put(x, y, col)

    # Iron bail handle & hanging hook chain
    for bx, by in [(8, 12), (8, 10), (9, 9), (10, 8), (12, 8), (16, 8), (18, 8), (19, 9), (20, 10), (20, 12)]:
        cv.put(bx, by, c("steel", 4) if bx < 14 else c("steel", 2))
    cv.put(14, 6, c("steel", 3))
    cv.put(14, 7, c("steel", 5))
    cv.put(14, 8, c("steel", 4))

    # Front half of river-stone ring
    draw_cobble(4, 24, 4, 3, 1, -1)
    draw_cobble(20, 24, 4, 3, -1, -1)
    draw_cobble(7, 26, 4, 3, 1, -1)
    draw_cobble(17, 26, 4, 3, -1, -1)
    draw_cobble(12, 27, 5, 3, 0, -1)

    # Lashed Wooden Tripod front legs (wider stance: Left (14,3)->(1,27), Right (14,3)->(26,26))
    for step in range(25):
        t = step / 24.0
        lx = round(14 - t * 12.2)
        ly = round(3 + t * 24.0)
        cv.put(lx, ly, c("cedar", 4) if step % 4 != 0 else c("cedar", 5))
        cv.put(lx + 1, ly, c("wood", 2) if ly < 18 else c("rooftile", 3))
        if ly >= 25:
            cv.put(lx, ly + 1, c("wood", 0))

    for step in range(24):
        t = step / 23.0
        rx = round(14 + t * 11.5)
        ry = round(3 + t * 23.0)
        cv.put(rx, ry, c("wood", 4) if ry < 18 else c("orange", 3))
        cv.put(rx + 1, ry, c("wood", 1))
        if ry >= 24:
            cv.put(rx + 1, ry + 1, c("wood", 0))

    # Crossed tripod tips & hemp rope lashing at apex
    cv.put(13, 2, c("cedar", 5))
    cv.put(12, 1, c("cedar", 4))
    cv.put(15, 2, c("wood", 4))
    cv.put(16, 1, c("wood", 3))
    for lx in range(13, 16):
        cv.put(lx, 3, c("straw", 5) if lx == 14 else c("straw", 4))
        cv.put(lx, 4, c("straw", 4) if lx == 13 else c("straw", 3))
        cv.put(lx, 5, c("straw", 2))

    # Tiny stacked firewood logs on right side (x: 23..30, y: 22..28)
    def draw_small_log(x0: int, y0: int) -> None:
        for dx in range(5):
            cv.put(x0 + dx, y0, c("wood", 4) if dx < 3 else c("wood", 3))
            cv.put(x0 + dx, y0 + 1, c("wood", 2))
            cv.put(x0 + dx, y0 + 2, c("wood", 0))
        cv.put(x0 + 5, y0, c("cedar", 6))
        cv.put(x0 + 6, y0, c("cedar", 4))
        cv.put(x0 + 5, y0 + 1, c("cream", 5))
        cv.put(x0 + 6, y0 + 1, c("cedar", 5))
        cv.put(x0 + 5, y0 + 2, c("wood", 1))

    draw_small_log(22, 24)
    draw_small_log(24, 25)
    draw_small_log(23, 22)

    # Graceful curling savory steam wisps rising from the stew & drifting up-right above tripod!
    steam_pts = [
        # Left gentle puff above stew
        (11, 10, ("white", 5)), (10, 9, ("white", 6)), (11, 8, ("coolwhite", 4)),
        # Main S-curl steam wisp drifting up & above right shoulder of tripod
        (16, 10, ("white", 6)), (17, 9, ("white", 6)), (17, 8, ("white", 5)),
        (18, 6, ("white", 6)), (19, 5, ("white", 5)), (19, 4, ("coolwhite", 4)),
        (18, 3, ("white", 5)), (19, 2, ("coolwhite", 3)),
    ]
    for sx, sy, (rmp, idx) in steam_pts:
        cv.put_if_empty(sx, sy, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 2. goddess-statue.png (32x48, 2x3 tiles)
# ---------------------------------------------------------------------------
def build_goddess_statue(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    # Grounded shadow shifted SE under stepped stone plinth
    cv.ellipse_shadow(16.5, 42.8, 13.2, 4.2, c("kuro", 0), c("pavement", 0))
    cv.rect(5, 44, 27, 45, c("kuro", 0))
    cv.hline(7, 28, 46, c("asphalt", 0))

    # --- STEPPED CARVED STONE PLINTH (y: 31..45) ---
    # Lower broad tier: 3/4 top bevel ledge (y: 37..39, x: 4..27), front masonry face (y: 40..44)
    for y in range(37, 45):
        indent = 1 if y in (37, 44) else 0
        x0, x1 = 4 + indent, 27 - indent
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 44:
                col = c("stone", 0)
            elif y == 37:
                col = c("stone", 5) if x < 18 else c("stone", 4)
            elif y == 38:
                col = c("cream", 5) if x < 16 else c("stone", 5)
            elif y == 39:
                col = c("cream", 4) if x < 20 else c("stone", 4)
            elif y == 40:
                col = c("stone", 2)
            else:
                if x in (10, 21):
                    col = c("stone", 1)
                elif x < 10:
                    col = c("stone", 4) if y == 41 else c("stone", 3)
                elif x < 21:
                    col = c("stone", 3) if y < 43 else c("stone", 2)
                else:
                    col = c("concrete", 2) if y == 41 else c("stone", 1)
            cv.put(x, y, col)

    # Upper plinth tier: 3/4 top surface (y: 31..33, x: 7..24), front carved Hylia crest frieze (y: 34..38)
    for y in range(31, 39):
        indent = 1 if y == 31 else 0
        x0, x1 = 7 + indent, 24 - indent
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = c("stone", 1) if y < 34 else c("stone", 0)
            elif y == 31:
                col = c("stone", 5)
            elif y == 32:
                col = c("cream", 5) if x < 17 else c("stone", 5)
            elif y == 33:
                col = c("cream", 4) if x < 18 else c("stone", 4)
            elif y == 38:
                col = c("stone", 1)
            else:
                if y == 35 and x in (12, 13, 18, 19):
                    col = c("cream", 5)
                elif y == 36 and x in (14, 15, 16, 17):
                    col = c("cream", 4)
                elif y == 37 and x in (15, 16):
                    col = c("stone", 5)
                elif x < 14:
                    col = c("stone", 4) if y == 34 else c("stone", 3)
                else:
                    col = c("stone", 3) if y == 34 else c("concrete", 2)
            cv.put(x, y, col)

    # --- SWEEPING SCULPTED FOLDED ANGEL WINGS (y: 7..31, x: 3..28) ---
    # Wider graceful Hylia wing arch framing the tapered hooded figure!
    wing_profile = {
        7: (6, 9),
        8: (4, 10),
        9: (3, 11),
        10: (3, 11),
        11: (3, 12),
        12: (3, 12),
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 11),
        17: (4, 11),
        18: (4, 11),
        19: (4, 11),
        20: (5, 11),
        21: (5, 11),
        22: (5, 11),
        23: (6, 11),
        24: (6, 10),
        25: (6, 10),
        26: (7, 10),
        27: (7, 10),
        28: (8, 10),
        29: (8, 10),
    }
    for y, (lx0, lx1) in wing_profile.items():
        # Left wing (sunlit NW limestone arch + 4 sculpted feather tiers)
        for x in range(lx0, lx1 + 1):
            if x == lx0:
                col = c("stone", 2) if y < 17 else c("stone", 1)
            elif y in (7, 8) and x <= lx0 + 2:
                col = c("cream", 6)
            elif x == lx0 + 1:
                col = c("cream", 5) if y < 22 else c("stone", 5)
            elif x >= lx1 - 1 and y >= 10:
                # Deep ambient occlusion pocket behind statue head/shoulders!
                col = c("stone", 1) if x == lx1 - 1 else c("stone", 0)
            else:
                tier = (y - 9) % 4
                if tier == 0:
                    col = c("cream", 5) if x <= lx0 + 3 else c("stone", 5)
                elif tier == 1:
                    col = c("stone", 5)
                elif tier == 2:
                    col = c("stone", 4)
                else:
                    col = c("stone", 2)
            cv.put(x, y, col)

        # Right wing (mirrored: rx = 31 - x)
        rx0, rx1 = 31 - lx1, 31 - lx0
        for x in range(rx0, rx1 + 1):
            if x == rx1:
                col = c("stone", 0)
            elif y in (7, 8) and x < rx1:
                col = c("stone", 5) if x == rx0 else c("stone", 4)
            elif x <= rx0 + 1 and y >= 10:
                col = c("stone", 0) if x == rx0 else c("stone", 1)
            elif x == rx1 - 1:
                col = c("concrete", 2) if y < 20 else c("stone", 1)
            else:
                tier = (y - 9) % 4
                if tier == 0:
                    col = c("stone", 5) if x <= rx0 + 3 else c("stone", 4)
                elif tier == 1:
                    col = c("stone", 4)
                elif tier == 2:
                    col = c("concrete", 3)
                else:
                    col = c("stone", 2)
            cv.put(x, y, col)

    # --- GRACEFUL TAPERED HOODED GODDESS FIGURE (y: 4..32) ---
    # Hood tapers naturally from dome (14..17) -> cowl (12..19) -> gentle neck tuck (12..19)
    hood_rows = {
        4: (14, 17),
        5: (13, 18),
        6: (12, 19),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (12, 19),
        11: (12, 19),
        12: (12, 19),
        13: (13, 18),  # graceful neck taper!
    }
    for y, (hx0, hx1) in hood_rows.items():
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                col = c("stone", 2) if y <= 8 else c("stone", 1)
            elif x == hx1:
                col = c("stone", 0)
            elif y == 4:
                col = c("cream", 6) if x <= 15 else c("stone", 5)
            elif y == 5:
                col = c("cream", 6) if x <= 15 else c("cream", 4)
            elif y == 6:
                col = c("cream", 5) if x <= 15 else c("stone", 5)
            elif y == 7:
                # Arched cowl brim casting shadow into hood interior
                col = c("stone", 1) if 14 <= x <= 17 else (c("cream", 5) if x == 13 else c("stone", 4))
            elif y == 13:
                col = c("stone", 1) if 14 <= x <= 17 else c("stone", 3)
            else:
                # Delicate 4px serene face (x: 14..17, y: 8..12) framed by draped stone hood rims (x=13, 18)
                if 14 <= x <= 17:
                    if y == 8:
                        col = c("stone", 3)  # soft upper face shadow under hood
                    elif y == 9:
                        # Serene closed-eye shadow line on outer corners
                        col = c("stone", 2) if x in (14, 17) else c("cream", 5)
                    elif y in (10, 11):
                        col = c("cream", 5) if x <= 15 else c("cream", 4)
                    else:
                        col = c("stone", 4) if x <= 15 else c("stone", 3)
                else:
                    col = c("cream", 5) if x == 13 else c("stone", 3)
            cv.put(x, y, col)

    # Tapered Shoulders, Praying Clasped Hands & Flared Draped Robe Skirt (y: 14..32)
    robe_spans = {
        14: (12, 19),
        15: (11, 20),
        16: (11, 20),
        17: (11, 20),
        18: (11, 20),
        19: (11, 20),
        20: (12, 19),  # graceful waist tuck under elbows!
        21: (12, 19),
        22: (11, 20),
        23: (11, 20),
        24: (11, 20),
        25: (11, 20),
        26: (10, 21),
        27: (10, 21),
        28: (10, 21),
        29: (10, 21),
        30: (10, 21),
        31: (10, 21),
        32: (10, 21),
    }
    for y, (rx0, rx1) in robe_spans.items():
        for x in range(rx0, rx1 + 1):
            if x == rx0:
                col = c("stone", 1)
            elif x == rx1 or y == 32:
                col = c("stone", 0)
            elif 17 <= y <= 19 and 14 <= x <= 17:
                # Clasped praying hands centered at chest!
                if y == 17:
                    col = c("cream", 6) if x <= 15 else c("cream", 4)
                elif y == 18:
                    col = c("cream", 5) if x <= 15 else c("stone", 5)
                else:
                    col = c("stone", 4) if x <= 15 else c("stone", 3)
            elif y == 20 and 14 <= x <= 17:
                col = c("stone", 1)  # crisp shadow under clasped hands
            elif 15 <= y <= 19 and (x in (12, 13) or x in (18, 19)):
                # Sleeves / forearms angling inward to prayer hands
                if x <= 13:
                    col = c("cream", 5) if y <= 17 else c("stone", 4)
                else:
                    col = c("stone", 4) if y <= 17 else c("stone", 2)
            else:
                # Fluted vertical stone robe drapery + central ceremonial stole (x=15..16)
                if x in (15, 16) and y >= 21:
                    col = c("cream", 5) if x == 15 else c("cream", 4)
                elif x in (14, 17) and y >= 21:
                    col = c("stone", 2)
                elif x < 14:
                    col = c("cream", 5) if x == rx0 + 1 else c("stone", 5)
                else:
                    col = c("stone", 4) if x == 18 else c("concrete", 2)
            cv.put(x, y, col)

    # --- LUSH EMERALD MOSS PATCHES draped over right shoulder, wing arch & plinth ---
    moss_clusters = [
        # Rich emerald moss mantle draped across right shoulder & wing joint (x: 17..23, y: 13..17)
        (17, 14, ("green", 4)), (18, 13, ("foliage", 5)), (19, 13, ("green", 3)),
        (18, 14, ("green", 3)), (19, 14, ("foliage", 4)), (20, 14, ("green", 3)), (21, 14, ("moss", 3)),
        (18, 15, ("foliage", 3)), (19, 15, ("green", 2)), (20, 15, ("foliage", 3)), (21, 15, ("foliage", 2)),
        (19, 16, ("foliage", 1)), (20, 16, ("green", 1)),
        # Upper right wing crown moss clump (x: 21..26, y: 8..11)
        (22, 8, ("foliage", 5)), (23, 8, ("green", 4)), (24, 9, ("foliage", 4)),
        (22, 9, ("green", 3)), (23, 9, ("foliage", 3)), (25, 9, ("moss", 3)),
        (23, 10, ("foliage", 2)), (24, 10, ("green", 2)), (25, 10, ("foliage", 2)), (26, 11, ("foliage", 1)),
        # Small moss touch on left wing & stepped plinth corners
        (5, 9, ("foliage", 5)), (6, 9, ("green", 3)), (5, 10, ("foliage", 3)),
        (5, 39, ("foliage", 5)), (6, 39, ("green", 3)), (5, 40, ("foliage", 3)), (6, 41, ("foliage", 2)),
        (7, 40, ("moss", 3)), (5, 42, ("foliage", 1)),
        (24, 38, ("green", 3)), (25, 39, ("foliage", 3)), (25, 40, ("foliage", 2)), (26, 41, ("foliage", 1)),
    ]
    for mx, my, (rmp, idx) in moss_clusters:
        cv.put(mx, my, c(rmp, idx))

    # --- VIBRANT FLOWER & SACRED FRUIT OFFERINGS AT PLINTH BASE ---
    offerings = [
        # Leafy flower beds along front plinth ledge
        (8, 39, ("foliage", 4)), (9, 39, ("green", 3)), (10, 39, ("foliage", 3)),
        (11, 40, ("foliage", 2)), (12, 39, ("green", 3)),
        (19, 39, ("foliage", 4)), (20, 39, ("green", 3)), (21, 39, ("foliage", 3)), (22, 40, ("foliage", 2)),
        # Silent Princess glowing blue-teal & white blossoms (left)
        (8, 38, ("teal", 5)), (9, 38, ("white", 6)), (9, 37, ("blue", 4)),
        (10, 38, ("blue", 5)), (11, 38, ("teal", 4)), (12, 38, ("white", 6)),
        # Warm Safflina gold/orange & pink blossoms (right)
        (19, 38, ("yellow", 5)), (20, 38, ("orange", 4)), (20, 37, ("yellow", 5)),
        (21, 38, ("pink", 4)), (22, 38, ("pink", 5)),
        # Sacred red apple offering centered at statue feet (x=15..16, y=31..32)
        (15, 32, ("red", 4)), (16, 32, ("red", 3)), (15, 31, ("green", 4)),
    ]
    for ox, oy, (rmp, idx) in offerings:
        cv.put(ox, oy, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 3. bokoblin-skull-cave.png (64x48, 4x3 tiles)
# ---------------------------------------------------------------------------
def build_bokoblin_skull_cave(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixCanvas(64, 48, R)
    c = cv.c

    # Grounded shadow anchoring skull fort, spike barricades & tribal banners
    cv.ellipse_shadow(32.0, 41.2, 29.5, 5.5, c("kuro", 0), c("asphalt", 0))
    cv.rect(12, 42, 52, 45, c("kuro", 0))

    # --- MASSIVE BOKOBLIN SKULL ROCK CRANIUM (Clean sculpted 16-bit bone/sandstone planes!) ---
    for y in range(2, 44):
        for x in range(10, 54):
            nx = (x - 31.5) / 19.0
            ny = (y - 17.5) / 15.5
            in_skull = False

            # Broad 3/4 rounded bone dome
            if y <= 24 and ((nx * 0.96) ** 2 + (ny * 1.04) ** 2) <= 1.0:
                in_skull = True

            # Distinct Bokoblin horn-ear side ridges sweeping up-outward at y=8..16
            if 8 <= y <= 16:
                # Angled pointed ear-horn lobes at (11..15, 8..16) and (48..52, 8..16)
                dl_ear = ((x - (14.5 - (15 - y) * 0.45)) / 3.4) ** 2 + ((y - 12.2) / 3.8) ** 2
                dr_ear = ((x - (48.5 + (15 - y) * 0.45)) / 3.4) ** 2 + ((y - 12.2) / 3.8) ** 2
                if dl_ear <= 1.0 or dr_ear <= 1.0:
                    in_skull = True

            # Flared zygomatic cheekbones (y: 19..31)
            if 19 <= y <= 31:
                cheek_w = 20.2 - abs(y - 24.5) * 0.65
                if abs(x - 31.5) <= cheek_w:
                    in_skull = True

            # Massive jaw walls flanking the arched cave mouth (y: 28..43)
            if 28 <= y <= 43:
                jaw_w = 18.0 - max(0, y - 35) * 0.55
                if abs(x - 31.5) <= jaw_w:
                    in_skull = True

            if not in_skull:
                continue

            # Smooth, sculptural 3/4 NW lighting bands (ZERO random hash speckles!)
            lx = (x - 24.5) / 22.5
            ly = (y - 9.5) / 20.5
            light = 1.0 - math.sqrt(lx * lx * 0.62 + ly * ly * 0.88)

            # Subtle horizontal weathered rock ledge step at y=11 and y=26
            if y in (11, 26) and 16 <= x <= 46:
                light -= 0.04

            # Fierce brow ridge highlight boost
            if 16 <= y <= 19 and 15 <= x <= 48:
                scowl_y = 17 + int(abs(x - 31.5) * -0.08 + 1.4)
                if abs(y - scowl_y) <= 1:
                    light += 0.16

            if light >= 0.78:
                col = c("cream", 6)
            elif light >= 0.63:
                col = c("cream", 5)
            elif light >= 0.48:
                col = c("cream", 4)
            elif light >= 0.34:
                col = c("cream", 3) if y < 24 else c("stone", 4)
            elif light >= 0.20:
                col = c("cream", 2) if y < 22 else c("stone", 3)
            elif light >= 0.07:
                col = c("stone", 2)
            else:
                col = c("stone", 1)
            cv.put(x, y, col)

    # Soft material-colored dark rock contour around the skull silhouette (NO #000000!)
    snap = [cv.get(x, y) for y in range(48) for x in range(64)]
    for y in range(1, 44):
        for x in range(8, 56):
            if snap[y * 64 + x][3] == 255:
                empty_up = snap[(y - 1) * 64 + x][3] == 0
                empty_dn = snap[(y + 1) * 64 + x][3] == 0
                empty_lt = snap[y * 64 + (x - 1)][3] == 0
                empty_rt = snap[y * 64 + (x + 1)][3] == 0
                if empty_dn or empty_rt:
                    cv.put(x, y, c("stone", 0))
                elif empty_up and x > 35:
                    cv.put(x, y, c("stone", 1))
                elif empty_up or empty_lt:
                    cv.put(x, y, c("cream", 2) if y < 16 else c("stone", 1))

    # Deliberate sculpted cranial suture & rock fracture cracks on the 3/4 dome
    crack_paths = [
        [(31, 3), (31, 4), (30, 5), (30, 6), (31, 7), (31, 8), (32, 9), (31, 10), (31, 11), (30, 12)],
        [(30, 6), (29, 7), (27, 7), (26, 8), (24, 8)],
        [(32, 9), (34, 10), (36, 10), (38, 11), (40, 11)],
        [(15, 22), (16, 23), (15, 24)],
        [(47, 25), (48, 26), (49, 27)],
    ]
    for path in crack_paths:
        for cx_p, cy_p in path:
            cv.put(cx_p, cy_p, c("stone", 2) if cy_p < 9 else c("stone", 1))
            if cy_p < 14:
                cv.put(cx_p + 1, cy_p + 1, c("cream", 6) if cx_p < 32 else c("cream", 4))

    # Lush clustered emerald moss mats perched organically on the 3/4 skull crown & jaw base
    skull_moss = [
        # Left-top crown moss mat (x: 18..24, y: 4..7)
        (19, 4, ("foliage", 5)), (20, 4, ("green", 4)), (21, 4, ("moss", 4)),
        (18, 5, ("foliage", 4)), (19, 5, ("green", 3)), (20, 5, ("foliage", 4)), (21, 5, ("foliage", 3)), (22, 5, ("moss", 3)),
        (19, 6, ("foliage", 3)), (20, 6, ("foliage", 2)), (21, 6, ("green", 2)), (23, 6, ("moss", 2)),
        # Right-top cranium moss patch (x: 38..45, y: 4..8)
        (39, 4, ("moss", 4)), (40, 4, ("foliage", 4)), (41, 5, ("green", 3)), (42, 5, ("foliage", 3)),
        (39, 5, ("foliage", 3)), (40, 6, ("foliage", 2)), (42, 6, ("green", 2)), (43, 6, ("moss", 2)),
        (43, 7, ("foliage", 2)), (44, 7, ("foliage", 1)),
        # Cheek/jaw base moss
        (13, 35, ("moss", 3)), (14, 36, ("foliage", 3)), (14, 37, ("foliage", 2)),
        (48, 36, ("moss", 3)), (49, 37, ("foliage", 2)),
    ]
    for mx, my, (rmp, idx) in skull_moss:
        cv.put(mx, my, c(rmp, idx))

    # --- HEAVY SCOWLING SUPRAORBITAL BROW RIDGE (y: 16..21) ---
    for x in range(15, 49):
        dx = abs(x - 31.5)
        by = 20 if dx < 2.0 else int(20.5 - min(3.2, (dx - 2.0) * 0.25))
        cv.put(x, by - 1, c("cream", 6) if x < 32 else c("cream", 4))
        cv.put(x, by, c("cream", 4) if x < 32 else c("stone", 3))
        cv.put(x, by + 1, c("stone", 0))

    # --- TWO HOLLOW DARK EYE SOCKETS WITH FLICKERING ORANGE TORCHLIGHT (y: 19..27) ---
    def carve_eye_socket(cx_e: float, is_left: bool) -> None:
        for y in range(19, 28):
            for x in range(int(cx_e - 6), int(cx_e + 7)):
                tilt = (x - cx_e) * (0.22 if is_left else -0.22)
                d = ((x - cx_e) / 4.8) ** 2 + ((y - (23.2 + tilt)) / 3.4) ** 2
                if d <= 1.0:
                    if y <= 21:
                        col = c("kuro", 0)
                    elif y == 22:
                        col = c("ink", 0)
                    elif y == 23:
                        col = c("darkwood", 1) if abs(x - cx_e) > 1.8 else c("red", 1)
                    elif y == 24:
                        col = c("red", 2) if abs(x - cx_e) < 2.2 else c("darkwood", 0)
                    else:
                        col = c("orange", 3) if abs(x - cx_e) < 2.0 else c("rooftile", 2)
                    cv.put(x, y, col)
                elif d <= 1.32 and y >= 25:
                    cv.put(x, y, c("orange", 4) if abs(x - cx_e) < 2.5 else c("rooftile", 4))
        tx = int(round(cx_e))
        cv.put(tx, 25, c("wood", 1))
        cv.put(tx, 24, c("yellow", 5))
        cv.put(tx, 23, c("orange", 4))
        cv.put(tx - 1 if is_left else tx + 1, 24, c("orange", 5))
        cv.put(tx, 22, c("red", 3))

    carve_eye_socket(21.5, True)
    carve_eye_socket(41.5, False)

    # --- TRIANGULAR NASAL CAVITY (cx=31.5, y: 24..29) ---
    for y in range(24, 30):
        hw = (y - 23) * 0.48
        for x in range(int(31.5 - hw), int(31.5 + hw) + 1):
            if x in (31, 32) and y >= 28:
                cv.put(x, y, c("cream", 2))
            elif y >= 28:
                cv.put(x, y, c("rooftile", 1))
            else:
                cv.put(x, y, c("kuro", 0))

    # --- WIDE ARCHED DARK JAW-CAVE ENTRANCE FRAMED BY FANGS / TEETH PILLARS ---
    for y in range(31, 45):
        for x in range(19, 45):
            nx_m = (x - 31.5) / 12.2
            top_y = 31.2 + (nx_m ** 2) * 3.8
            if y >= top_y:
                dist_c = abs(x - 31.5)
                if y >= 42:
                    if dist_c < 5:
                        col = c("rooftile", 4) if y == 43 else c("rooftile", 3)
                    elif dist_c < 9:
                        col = c("soil", 1)
                    else:
                        col = c("darkwood", 0)
                elif y >= 39 and dist_c < 7:
                    col = c("red", 1) if y >= 40 else c("rooftile", 1)
                else:
                    col = c("kuro", 0) if y < 37 else c("darkwood", 0)
                cv.put(x, y, col)

    # Upper Maxilla Ridge above cave entrance
    for x in range(19, 45):
        nx_m = (x - 31.5) / 12.5
        ry = int(round(30.5 + (nx_m ** 2) * 3.2))
        cv.put(x, ry - 1, c("cream", 4) if x < 33 else c("cream", 3))
        cv.put(x, ry, c("stone", 1))

    # Left & Right Mega-Fang Pillars
    for dy in range(11):
        y = 32 + dy
        w_f = 4 if dy < 5 else (3 if dy < 8 else (2 if dy < 10 else 1))
        for dx in range(w_f):
            # Left fang
            xl = 18 + dx
            if dx == 0:
                col_l = c("cream", 5) if dy < 7 else c("cream", 4)
            elif dx == w_f - 1:
                col_l = c("rooftile", 3) if dy >= 5 else c("stone", 1)
            else:
                col_l = c("cream", 4) if dy < 6 else c("cream", 3)
            cv.put(xl, y, col_l)

            # Right fang
            xr = 45 - dx
            if dx == 0:
                col_r = c("stone", 1)
            elif dx == w_f - 1:
                col_r = c("rooftile", 3) if dy >= 5 else c("stone", 2)
            else:
                col_r = c("cream", 3) if dy < 6 else c("stone", 4)
            cv.put(xr, y, col_r)

    # Four jagged upper incisor teeth
    for tx, th in [(23, 4), (27, 3), (35, 3), (39, 4)]:
        for dy in range(th):
            y = 32 + dy
            cv.put(tx, y, c("cream", 5) if tx < 32 else c("cream", 4))
            if dy < th - 1:
                cv.put(tx + 1, y, c("cream", 3) if dy == 0 else c("stone", 2))

    # Lower jawbone fangs jutting up at threshold corners
    for lx_f in (22, 41):
        cv.put(lx_f, 43, c("cream", 3))
        cv.put(lx_f, 42, c("cream", 4))
        cv.put(lx_f, 41, c("cream", 5) if lx_f == 22 else c("rooftile", 4))

    # --- FLANKING LASHED WOODEN SPIKE BARRICADES ---
    def draw_spike_barricade(x_base: int, is_left: bool) -> None:
        offsets = [0, 4, 8]
        for idx_s, off in enumerate(offsets):
            bx = x_base + off
            lean = -2 if is_left else 2
            x_top = bx + lean
            y_top = 29 + (idx_s % 2) * 2
            y_bot = 43 + (idx_s % 2)
            steps = y_bot - y_top
            for s in range(steps + 1):
                sy = y_top + s
                sx = round(x_top + (bx - x_top) * (s / max(1, steps)))
                if s <= 2:
                    cv.put(sx, sy, c("cedar", 6) if s == 0 else c("cedar", 5))
                    if s >= 1:
                        cv.put(sx + 1, sy, c("cedar", 3))
                else:
                    cv.put(sx, sy, c("wood", 4) if is_left else c("wood", 3))
                    cv.put(sx + 1, sy, c("wood", 2))
                    cv.put(sx + 2, sy, c("wood", 0))
        hx0, hx1 = x_base - 1, x_base + 10
        cv.hline(hx0, hx1, 36, c("cedar", 4))
        cv.hline(hx0, hx1, 37, c("wood", 1))
        for off in offsets:
            kx = x_base + off
            cv.put(kx, 36, c("straw", 5))
            cv.put(kx + 1, 36, c("straw", 3))
            cv.put(kx, 37, c("straw", 4))

    draw_spike_barricade(2, True)
    draw_spike_barricade(50, False)

    # --- FLANKING CROOKED TOTEM POLES & RAGGED RED TRIBAL BANNERS ---
    def draw_tribal_banner(px: int, banner_dir: int) -> None:
        for y in range(14, 43):
            cv.put(px, y, c("wood", 4))
            cv.put(px + 1, y, c("wood", 1))
        cv.put(px, 12, c("cream", 5))
        cv.put(px + 1, 12, c("cream", 3))
        cv.put(px - 1, 11, c("cream", 6))
        cv.put(px + 2, 11, c("cream", 4))
        cv.put(px, 13, c("straw", 4))
        bx0 = px + 1 if banner_dir > 0 else px - 5
        bx1 = px + 6 if banner_dir > 0 else px
        cv.hline(bx0 - 1, bx1 + 1, 15, c("wood", 3))
        cv.put(px, 15, c("straw", 5))

        for y in range(16, 29):
            for x in range(bx0, bx1 + 1):
                rel_x = x - bx0
                if y == 26 and rel_x in (2,):
                    continue
                if y == 27 and rel_x in (1, 2, 4):
                    continue
                if y == 28 and rel_x not in (0, 5):
                    continue
                if (rel_x, y) in [(2, 19), (3, 19), (1, 21), (4, 21), (2, 22), (3, 22)]:
                    col = c("cream", 5)
                elif (rel_x, y) in [(2, 21), (3, 21)]:
                    col = c("yellow", 4)
                elif rel_x == 0:
                    col = c("red", 4) if y < 23 else c("red", 3)
                elif rel_x == 5 or y >= 26:
                    col = c("maple", 1)
                else:
                    col = c("red", 3) if (x + y) % 3 != 0 else c("red", 2)
                cv.put(x, y, col)

    draw_tribal_banner(5, 1)
    draw_tribal_banner(57, -1)

    return cv.im


# ---------------------------------------------------------------------------
# 4. traveler-camp-tent.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def build_traveler_camp_tent(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # Cohesive grounded shadow under A-frame tent, stakes, backpack & supply crate
    cv.ellipse_shadow(21.0, 24.8, 17.8, 5.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(39.0, 25.0, 7.4, 4.0, c("kuro", 0), c("pavement", 0))

    # --- 1) EXACT PIXEL-SPACE 3/4 LEFT CANVAS ROOF SLOPE (Zero float-sampling aliasing!) ---
    # Parallelogram vertices:
    #   Ridge: Back (13, 4) -> Front (25, 9)
    #   Eave:  Back (4, 17) -> Front (16, 23)  [vector from ridge to eave is (-9, +13)]
    for y in range(4, 25):
        for x in range(3, 27):
            # Solve (x, y) = (13, 4) + u*(12, 5) + v*(-9, 13)
            # det = 12*13 - 5*(-9) = 156 + 45 = 201
            dx = x - 13.0
            dy = y - 4.0
            u = (dx * 13.0 + dy * 9.0) / 201.0
            v = (-dx * 5.0 + dy * 12.0) / 201.0
            if -0.02 <= u <= 1.02 and 0.0 <= v <= 1.02:
                # Crisp sewn diagonal canvas seams at u ~ 0.34 and u ~ 0.68
                on_seam1 = abs(u - 0.34) <= 0.032
                on_seam2 = abs(u - 0.68) <= 0.032
                # Clean weathered stitched canvas patch on rear-mid panel
                in_patch = (0.42 <= u <= 0.60) and (0.42 <= v <= 0.72)
                on_patch_edge = in_patch and (
                    u <= 0.455 or u >= 0.565 or v <= 0.465 or v >= 0.675
                )

                if v >= 0.93:
                    col = c("cha", 2)  # dark canvas eave hem
                elif u <= 0.04:
                    col = c("cha", 3)  # rear gable hem
                elif on_seam1 or on_seam2:
                    col = c("cha", 5) if v < 0.55 else c("cha", 4)
                elif on_patch_edge:
                    col = c("cha", 4)
                elif in_patch:
                    col = c("kinari", 4) if v < 0.56 else c("kinari", 3)
                else:
                    # Smooth warm weathered beige/ochre canvas drape bands!
                    if v < 0.22:
                        col = c("cream", 6) if u < 0.55 else c("cream", 5)
                    elif v < 0.46:
                        col = c("cream", 5)
                    elif v < 0.68:
                        col = c("cream", 4)
                    elif v < 0.82:
                        col = c("cha", 7)
                    else:
                        col = c("cha", 6)
                cv.put(x, y, col)

    # Taut guy-ropes & wooden pegs along left eave
    stakes = [((5, 17), (2, 21)), ((10, 20), (7, 24)), ((15, 23), (12, 27))]
    for (ex, ey), (sx, sy) in stakes:
        cv.line(ex, ey, sx, sy, c("straw", 4))
        cv.put(sx, sy - 1, c("cedar", 5))
        cv.put(sx, sy, c("wood", 3))
        cv.put(sx, sy + 1, c("wood", 0))

    # --- 2) FRONT TRIANGULAR A-FRAME ENTRANCE, DARK COZY INTERIOR & ROLLED RED BEDROLL ---
    # Apex (25, 9), Left front corner (16, 24), Right front corner (34, 24)
    for y in range(10, 26):
        t_y = (y - 9.0) / 15.0
        xl = int(round(25.0 - t_y * 9.0))
        xr = int(round(25.0 + t_y * 9.0))
        for x in range(xl, xr + 1):
            flap_w = 2 if y < 16 else 3
            if x == xl:
                col = c("cha", 3)
            elif x == xr:
                col = c("wood", 1)
            elif x <= xl + flap_w:
                if y == 18:
                    col = c("straw", 5)  # flap tie-back cord
                else:
                    col = c("cha", 5) if x == xl + 1 else c("cha", 3)
            elif x >= xr - flap_w:
                if y == 18:
                    col = c("orange", 4)
                elif 12 <= y <= 20:
                    col = c("orange", 4) if x == xr - flap_w else c("cha", 5)
                else:
                    col = c("cha", 4) if x == xr - flap_w else c("cha", 2)
            else:
                # Dark open tent interior
                if y <= 17:
                    col = c("kuro", 0) if y < 15 else c("darkwood", 1)
                elif y <= 19:
                    col = c("darkwood", 1) if x < 26 else c("rooftile", 1)
                else:
                    # Cozy rolled RED blanket / bedroll with cream spiral roll end at left!
                    if 20 <= x <= 29 and 20 <= y <= 24:
                        if x in (20, 21) and 20 <= y <= 23:
                            # Rolled pillow/blanket spiral end
                            col = c("cream", 5) if (x == 20 and y <= 21) else (c("red", 3) if (x == 21 and y == 22) else c("cream", 4))
                        elif y == 20:
                            col = c("red", 4) if x >= 24 else c("red", 3)
                        elif y == 21:
                            col = c("red", 5) if x in (25, 26, 27) else c("red", 4)
                        elif y == 22:
                            col = c("red", 3) if x >= 24 else c("red", 2)
                        elif y == 23:
                            col = c("maple", 2)
                        else:
                            col = c("maple", 1)
                    else:
                        col = c("soil", 2) if x >= 25 else c("darkwood", 2)
            cv.put(x, y, col)

    # --- 3) WOODEN RIDGEPOLE & FRONT SUPPORT POLE ---
    cv.put(11, 3, c("cedar", 5))
    cv.put(12, 3, c("cedar", 4))
    cv.put(12, 4, c("wood", 2))
    for s in range(16):
        t = s / 15.0
        rx = int(round(13.0 + t * 14.0))
        ry = int(round(4.0 + t * 5.6))
        cv.put(rx, ry, c("cedar", 5) if s < 13 else c("cedar", 6))
        cv.put(rx, ry + 1, c("wood", 3) if s < 13 else c("wood", 2))

    # Front vertical ridgepole post standing at entrance (x=25, y=10..19)
    for py_p in range(10, 19):
        cv.put(25, py_p, c("wood", 3) if py_p < 14 else c("orange", 3))
    cv.put(26, 9, c("straw", 5))
    cv.put(26, 10, c("straw", 4))

    # --- 4) GLOWING BRASS CAMP LANTERN HANGING ON FRONT POLE (x: 27..31, y: 10..17) ---
    # Shifted 1px right with crisp dark bronze cap & base so it pops vividly in silhouette!
    cv.put(28, 10, c("wood", 3))  # overhanging pole tip
    cv.put(29, 10, c("cedar", 5))
    cv.put(28, 11, c("steel", 4))  # metal lantern hook
    # Brass hood cap (y=12)
    cv.hline(27, 29, 12, c("wood", 1))
    cv.put(28, 12, c("yellow", 4))
    # Bright glowing glass core (y=13..15) framed cleanly
    cv.put(27, 13, c("orange", 4))
    cv.put(28, 13, c("cream", 6))
    cv.put(29, 13, c("yellow", 5))
    cv.put(27, 14, c("yellow", 5))
    cv.put(28, 14, c("cream", 6))
    cv.put(29, 14, c("yellow", 4))
    cv.put(27, 15, c("orange", 4))
    cv.put(28, 15, c("yellow", 5))
    cv.put(29, 15, c("orange", 3))
    # Brass base tray (y=16)
    cv.hline(27, 29, 16, c("wood", 0))
    cv.put(28, 16, c("yellow", 3))

    # --- 5) WOODEN SUPPLY CRATE BESIDE TENT (x: 36..45, y: 15..25) ---
    for y in range(15, 19):
        for x in range(36, 46):
            if y == 15 and x in (36, 45):
                continue
            if x == 36 or y == 15:
                col = c("wood", 2)
            elif x == 45:
                col = c("wood", 1)
            elif y == 17:
                col = c("wood", 3)
            else:
                col = c("cedar", 5) if x <= 40 else c("cedar", 4)
            cv.put(x, y, col)

    for y in range(19, 26):
        for x in range(36, 46):
            if x == 45 or y == 25:
                col = c("wood", 0)
            elif x == 36:
                col = c("orange", 3) if y <= 22 else c("wood", 2)
            elif y == 19 or y == 24 or x == 37 or x == 44:
                col = c("cedar", 4) if x <= 40 and y < 24 else c("wood", 4)
            elif (x - 37) == (y - 19) or (x - 38) == (y - 19):
                col = c("cedar", 4)
            else:
                col = c("wood", 2) if (y % 2 == 0) else c("wood", 3)
            cv.put(x, y, col)

    # --- 6) ADVENTURER BACKPACK WITH STRAPPED BEDROLL MAT (x: 32..38, y: 19..27) ---
    for y in range(19, 22):
        for x in range(32, 39):
            if x in (32, 38) and y == 19:
                continue
            if x == 38:
                col = c("foliage", 2)
            elif x in (34, 36):
                col = c("wood", 3) if y == 20 else c("cedar", 4)
            elif y == 19:
                col = c("midori", 5) if x <= 35 else c("midori", 4)
            else:
                col = c("midori", 3) if y == 20 else c("midori", 2)
            cv.put(x, y, col)

    for y in range(22, 28):
        for x in range(32, 39):
            if y == 27 and x in (32, 38):
                continue
            if x == 38 or y == 27:
                col = c("darkwood", 0)
            elif x == 32:
                col = c("orange", 3) if y <= 24 else c("floorwood", 3)
            elif y == 24 and x in (34, 36):
                col = c("yellow", 5)
            elif x in (34, 36) and y <= 25:
                col = c("darkwood", 2)
            elif y <= 23:
                col = c("floorwood", 4) if x <= 35 else c("floorwood", 3)
            else:
                col = c("floorwood", 2) if x <= 35 else c("floorwood", 1)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 4x Meadow Visual QA Sheet Builder
# ---------------------------------------------------------------------------
def extract_scale_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    x0, y0 = 7 * 24, 2 * 32
    return sheet.crop((x0, y0, x0 + 24, y0 + 32))


def render_qa_sheet(
    sprites: list[tuple[str, Path]],
    R: dict[str, list[tuple[int, int, int, int]]],
    out_path: Path,
) -> None:
    scale = 4
    scene_w, scene_h = 240, 148
    scene = Image.new("RGBA", (scene_w, scene_h), R["lawn"][2])
    spx = scene.load()

    turf_cols = [R["lawn"][2], R["lawn"][3], R["lawn"][3], R["moss"][3], R["lawn"][4]]
    for y in range(scene_h):
        for x in range(scene_w):
            cid = ((x // 3) * 11 + (y // 2) * 17 + ((x + y) // 4) * 5) % len(turf_cols)
            spx[x, y] = turf_cols[cid]
            if x % 16 == 0 and y % 16 == 0:
                spx[x, y] = R["lawn"][1]

    char_im = extract_scale_character(CHARSET_PATH)
    loaded = {name: Image.open(p).convert("RGBA") for name, p in sprites}

    placements = [
        (loaded["goddess-statue"], 20, 14),
        (char_im, 58, 30),
        (loaded["bokoblin-skull-cave"], 144, 14),
        (char_im, 114, 30),
        (loaded["traveler-camp-tent"], 16, 92),
        (char_im, 70, 94),
        (loaded["cooking-pot-campfire"], 100, 94),
    ]
    for im, px, py in placements:
        scene.alpha_composite(im, (px, py))

    zoomed = scene.resize((scene_w * scale, scene_h * scale), Image.NEAREST)
    header_h = 36
    footer_h = 32
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (24, 28, 36, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (12, 10),
        "BoTW 2D Pilot Batch 4 (4x) -- Goddess Statue (32x48) | Bokoblin Skull Cave (64x48) | Camp Tent (48x32) | Cooking Pot (32x32)",
        fill=(238, 242, 248, 255),
    )
    draw.text(
        (12, header_h + zoomed.height + 9),
        "Locked Palette: fable-city.json (pv=0, av=0, #000000=0px) | Scale Ref: FantasyPeople1.png (24x32)",
        fill=(180, 210, 185, 255),
    )
    canvas.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("cooking-pot-campfire", build_cooking_pot_campfire),
        ("goddess-statue", build_goddess_statue),
        ("bokoblin-skull-cave", build_bokoblin_skull_cave),
        ("traveler-camp-tent", build_traveler_camp_tent),
    ]

    written: list[tuple[str, Path]] = []
    all_ok = True
    for name, fn in builders:
        im = fn(R)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{status} | {out_p.name:26s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            all_ok = False
        written.append((name, out_p))

    qa_path = OUT_DIR / "_qa_b4_4x.png"
    render_qa_sheet(written, R, qa_path)
    print(f"QA Sheet -> {qa_path}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
