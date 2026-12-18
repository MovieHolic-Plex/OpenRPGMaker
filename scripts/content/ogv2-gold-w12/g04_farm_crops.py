#!/usr/bin/env python3
"""Gold Standard G04 — Lush 3/4 Farm Crop Plots (`farm-valley`, 6 sprites).

Produces ONLY the 6 organic crop plot sprites for `tiledata/farm-valley/ogv2-w12`:
  1. fm-crop-golden-wheat.png    (3x2 = 48x32)
  2. fm-crop-pumpkin-patch.png   (3x2 = 48x32)
  3. fm-crop-tomato-trellis.png  (3x2 = 48x32)
  4. fm-crop-corn-stalks.png     (3x3 = 48x48)
  5. fm-crop-strawberry-rows.png (3x2 = 48x32)
  6. fm-crop-sunflower-bed.png   (3x3 = 48x48)

Art & Technical Contract:
  - Locked palette: `harness/object-gen-v2/palettes/farm-valley.json` (pv=0)
  - Binary alpha: 0 or 255 strictly (av=0), zero #000000 pure black
  - Organic clustered foliage & material-colored soft contours (`foliage[0]`,
    `straw[0]`, `wood[0]`, `soil[0]`), NEVER rectangular planter boxes!
  - Natural mounded soil/root contact shadow on transparent background so plots
    sit seamlessly over tilled soil or meadow grass.
  - Top-left sunlight sculpting every grain ear, pumpkin rib, glossy tomato,
    husked corn cob, seeded strawberry, and 3/4 ray-petal sunflower head.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps(palette_path: Path) -> dict[str, list[Color]]:
    """Load named RGBA color ramps from farm-valley.json."""
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[Color] = []
        for hx in hex_list:
            s = hx.strip()
            cols.append((int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255))
        ramps[name] = cols
    return ramps


class PixelCanvas:
    """Bounds-safe integer RGBA canvas for hand-clustered pixel sculpting."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[list[Color]] = [[CLEAR for _ in range(width)] for _ in range(height)]

    def px(self, x: int, y: int, c: Color | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def px_if_empty(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x][3] == 0:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        legend: Mapping[str, Color | None],
        *,
        flip_x: bool = False,
    ) -> None:
        """Stamp an ASCII pixel cluster matrix using a palette character legend."""
        for dy, row in enumerate(rows):
            line = row[::-1] if flip_x else row
            for dx, ch in enumerate(line):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    self.px(ox + dx, oy + dy, col)

    def mound_shadow_clods(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        ramps: Mapping[str, list[Color]],
        *,
        seed: int = 1,
        mulch: bool = False,
    ) -> None:
        """Sculpt an irregular scalloped soil/root mound on transparent ground."""
        soil = ramps["soil"]
        earth = ramps["earth"]
        straw = ramps["straw"]
        ink = ramps["ink"]

        for dy in range(-ry - 1, ry + 3):
            for dx in range(-rx - 2, rx + 3):
                # Deterministic scalloped edge wobble (no smooth ellipse halo)
                ang_hash = ((dx * 17 + dy * 31 + seed * 13) & 7) - 3
                wobble = ang_hash * 0.055
                nx = dx / max(1.0, float(rx))
                ny = dy / max(1.0, float(ry))
                d2 = nx * nx + ny * ny + wobble
                if d2 > 1.06:
                    # Slight bottom-right contact shadow fringe
                    if dy >= 0 and dx >= -rx + 2 and d2 <= 1.24 and ((dx + dy + seed) % 3 != 0):
                        self.px(cx + dx, cy + dy, ink[0] if dy > ry // 2 else soil[0])
                    continue
                if d2 > 0.84:
                    c = soil[0] if (dy > 0 or dx > rx // 2) else soil[1]
                elif d2 > 0.52:
                    if dy < 0 and dx < rx // 3:
                        c = earth[2] if not mulch else straw[2]
                    else:
                        c = soil[2] if ((dx + dy + seed) & 3) else soil[1]
                else:
                    if mulch:
                        c = straw[3] if (dx + dy + seed) % 3 == 0 else straw[2]
                    else:
                        c = earth[2] if (dx < 0 and dy <= 0) else soil[2]
                self.px(cx + dx, cy + dy, c)

        # Tiny clod highlights & root crumbs (2-3px clustered runs)
        clod_offsets = [
            (-rx // 2, -1, straw[3] if mulch else earth[3]),
            (-rx // 2 + 1, -1, straw[4] if mulch else earth[2]),
            (rx // 3, 0, straw[2] if mulch else soil[3]),
            (0, 1, soil[1]),
            (1, 1, soil[1]),
        ]
        for ox, oy, col in clod_offsets:
            self.px(cx + ox, cy + oy, col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.buf:
            flat.extend(row)
        im.putdata(flat)
        return im


# ==============================================================================
# 1. fm-crop-golden-wheat.png (3x2 = 48x32)
# ==============================================================================

WHEAT_EAR_ARCH_R: tuple[str, ...] = (
    "...a..b.a",
    "..d5o54b.",
    ".d54o43B.",
    ".54o43o1d",
    "d43o321d.",
    "d332o1d..",
    ".d221d...",
    "..d1d....",
)

WHEAT_EAR_CROWN: tuple[str, ...] = (
    "..a.b.a..",
    "..d5o5b..",
    ".d54o43d.",
    ".54o432d.",
    ".d43o21d.",
    "..3321d..",
    "..d21d...",
)

WHEAT_EAR_SWAY_L: tuple[str, ...] = (
    "a.b..a...",
    ".b5o5d...",
    ".B4o45d..",
    "d23o445..",
    ".d123o4d.",
    "..d1233d.",
    "...d12d..",
)

WHEAT_EAR_BACK: tuple[str, ...] = (
    "..b.m.b..",
    ".042430..",
    ".0323210.",
    "..21210..",
    "..0110...",
)


def build_golden_wheat(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """Dense swaying 3/4 golden wheat sheaf rows with sculpted bearded heads."""
    cv = PixelCanvas(48, 32)
    straw = ramps["straw"]
    yellow = ramps["yellow"]
    orange = ramps["orange"]
    soil = ramps["soil"]
    moss = ramps["moss"]
    cream = ramps["cream"]
    ink = ramps["ink"]

    # 1. Organic irregular soil & root contact mounds across two staggered rows
    mound_centers = [
        (9, 25, 6, 3, 1),
        (18, 26, 7, 3, 2),
        (28, 26, 7, 3, 3),
        (38, 25, 6, 3, 4),
        (13, 22, 6, 2, 5),
        (24, 22, 7, 2, 6),
        (35, 22, 6, 2, 7),
    ]
    for mx, my, rx, ry, sd in mound_centers:
        cv.mound_shadow_clods(mx, my, rx, ry, ramps, seed=sd, mulch=False)

    # Extra organic shadow crevices right under the front wheat root crowns
    for sx, sy in [
        (6, 27), (7, 28), (11, 28), (12, 28), (16, 28), (17, 29),
        (22, 29), (23, 29), (27, 28), (28, 29), (33, 28), (34, 28),
        (38, 27), (39, 28), (42, 26),
    ]:
        cv.px(sx, sy, ink[0] if sy >= 28 else soil[0])
    # Scattered fallen golden chaff & straw bits on soil clods
    for cx, cy, cc in [
        (5, 26, straw[3]), (6, 26, straw[2]), (14, 28, straw[3]),
        (20, 28, yellow[2]), (21, 28, straw[2]), (31, 28, straw[3]),
        (36, 27, straw[2]), (41, 25, straw[3]),
    ]:
        cv.px(cx, cy, cc)

    back_legend: dict[str, Color | None] = {
        "b": straw[4],
        "m": yellow[3],
        "4": yellow[4],
        "3": yellow[3],
        "2": orange[2],
        "1": yellow[1],
        "0": straw[0],
    }

    front_legend: dict[str, Color | None] = {
        "a": cream[5],
        "b": straw[5],
        "B": straw[4],
        "5": yellow[5],
        "4": yellow[4],
        "3": yellow[3],
        "2": straw[3],
        "o": orange[3],
        "1": yellow[1],
        "d": straw[0],
    }

    # 2. Back-row deep shadow mass & stalks (creates rich golden-amber depth)
    back_sheaves = [
        (4, 5, False),
        (9, 3, False),
        (14, 4, True),
        (19, 2, False),
        (24, 4, False),
        (29, 3, True),
        (34, 4, False),
        (38, 5, False),
    ]
    for bx, by, flip in back_sheaves:
        stem_x = bx + 3
        for sy in range(by + 4, 22):
            cv.px(stem_x - 1, sy, straw[1] if sy % 3 else straw[0])
            cv.px(stem_x, sy, straw[2] if sy < by + 10 else straw[1])
            cv.px(stem_x + 1, sy, straw[0])
        cv.stamp(bx, by, WHEAT_EAR_BACK, back_legend, flip_x=flip)

    # Mid-canopy shadow pocket weave separating back ears from front nodding ears
    for mx in range(5, 43):
        pocket_y = 10 + ((mx * 5) % 3)
        cv.px(mx, pocket_y, straw[0])
        cv.px(mx, pocket_y + 1, yellow[1] if mx % 2 == 0 else straw[1])

    # 3. Front-row sculpted golden culms (crisp 1px straw reeds + dark inter-culm clefts)
    front_sheaves = [
        (2, 10, 5, 26, "sway_l"),
        (7, 9, 9, 27, "arch_r"),
        (12, 8, 14, 27, "crown"),
        (17, 10, 19, 28, "arch_r"),
        (22, 8, 24, 28, "crown"),
        (27, 9, 29, 28, "arch_r"),
        (32, 8, 34, 27, "crown"),
        (37, 10, 39, 26, "arch_r"),
        (40, 11, 42, 25, "sway_r"),
    ]

    for ex, ey, sx, by, kind in front_sheaves:
        top_stalk = ey + 5
        for sy in range(top_stalk + 1, by + 1):
            sway = 1 if (sy < top_stalk + 4 and kind == "arch_r") else 0
            # Outer left dark cleft
            if sy >= top_stalk + 3:
                cv.px(sx - 2 + sway, sy, straw[0] if sy % 2 else straw[1])
            # Left sunlit reed stalk
            cv.px(sx - 1 + sway, sy, straw[5] if sy < top_stalk + 5 else straw[4])
            # Thin warm shadow groove between paired reeds in sheaf
            cv.px(sx + sway, sy, orange[2] if (sy - top_stalk) in (4, 8) else straw[2])
            # Second reed in sheaf + deep right crevice
            cv.px(sx + 1 + sway, sy, yellow[3] if sy < by - 4 else straw[3])
            if sy >= top_stalk + 2:
                cv.px(sx + 2, sy, straw[0])

        # Root crown twine/tie & flare at soil contact
        cv.px(sx - 1, by - 3, orange[3])
        cv.px(sx, by - 3, yellow[3])
        cv.px(sx + 1, by - 3, orange[2])
        cv.px(sx - 2, by, straw[1])
        cv.px(sx - 1, by, straw[3])
        cv.px(sx, by, straw[2])
        cv.px(sx + 1, by, soil[1])

        # Narrow golden-olive flag leaf arching off mid-stalk
        ly = top_stalk + 5
        if sx % 2 == 1:
            cv.px(sx - 2, ly, straw[4])
            cv.px(sx - 3, ly + 1, moss[4])
            cv.px(sx - 3, ly + 2, moss[2])
        else:
            cv.px(sx + 2, ly, straw[3])
            cv.px(sx + 3, ly + 1, moss[3])
            cv.px(sx + 3, ly + 2, straw[1])

    # 4. Stamp mid-tier & front-row sculpted braided wheat heads
    mid_ears = [
        (5, 6, WHEAT_EAR_ARCH_R, False),
        (15, 5, WHEAT_EAR_CROWN, False),
        (25, 5, WHEAT_EAR_ARCH_R, False),
        (35, 6, WHEAT_EAR_CROWN, True),
    ]
    for mx, my, pat, flip in mid_ears:
        cv.stamp(mx, my, pat, front_legend, flip_x=flip)

    for ex, ey, _sx, _by, kind in front_sheaves:
        if kind == "arch_r":
            cv.stamp(ex, ey, WHEAT_EAR_ARCH_R, front_legend, flip_x=False)
        elif kind == "crown":
            cv.stamp(ex, ey, WHEAT_EAR_CROWN, front_legend, flip_x=False)
        elif kind == "sway_l":
            cv.stamp(ex, ey, WHEAT_EAR_SWAY_L, front_legend, flip_x=False)
        else:
            cv.stamp(ex - 2, ey, WHEAT_EAR_SWAY_L, front_legend, flip_x=True)

    # 5. Hand-placed top-left sunlit kernel glints & delicate 1px golden awns
    awn_highlights = [
        (11, 2, cream[5]), (21, 1, cream[5]), (31, 2, straw[5]),
        (9, 8, cream[6]), (14, 9, cream[6]), (24, 9, cream[6]),
        (34, 9, yellow[5]), (19, 11, yellow[5]), (29, 10, yellow[5]),
    ]
    for ax, ay, ac in awn_highlights:
        cv.px(ax, ay, ac)

    return cv.to_image()


# ==============================================================================
# 2. fm-crop-pumpkin-patch.png (3x2 = 48x32)
# ==============================================================================

PUMPKIN_LEAF_NW: tuple[str, ...] = (
    "..05650..",
    ".0564540.",
    "054643420",
    "043453210",
    ".0323210.",
    "..01210..",
)

PUMPKIN_LEAF_NE: tuple[str, ...] = (
    "..05540..",
    ".0545330.",
    "054353210",
    "033242210",
    ".0221210.",
    "..01100..",
)

PUMPKIN_LEAF_SMALL: tuple[str, ...] = (
    ".05640.",
    "0545320",
    "0433210",
    ".02110.",
)

PUMPKIN_GIANT_12X11: tuple[str, ...] = (
    "....0gg0....",
    "...0Ggg10...",
    "..r454542r..",
    ".r56535432r.",
    "R4564244231R",
    "R45542432320",
    "R45542432210",
    "R34431331210",
    ".R343132110.",
    "..R2202110..",
    "...0R0000...",
)

PUMPKIN_LARGE_11X10: tuple[str, ...] = (
    "....0gG0...",
    "...0g1g0...",
    "..r45443r..",
    ".r5642442r.",
    "R455324321R",
    "R4543133210",
    "R3442132110",
    ".R33212110.",
    "..R210110..",
    "...00000...",
)

PUMPKIN_MED_10X8: tuple[str, ...] = (
    "....0g0...",
    "..r45g43r.",
    ".r5642442r",
    "R455324320",
    "R454313210",
    ".R3421210.",
    "..R21010..",
    "...0000...",
)

PUMPKIN_SMALL_8X7: tuple[str, ...] = (
    "...0g0..",
    ".r45g4r.",
    "r564243r",
    "R4542320",
    "R3431210",
    ".R22010.",
    "..0000..",
)


def build_pumpkin_patch(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """Trailing scalloped pumpkin vines & tendrils cradling 5 ribbed pumpkins."""
    cv = PixelCanvas(48, 32)
    foliage = ramps["foliage"]
    lawn = ramps["lawn"]
    moss = ramps["moss"]
    orange = ramps["orange"]
    yellow = ramps["yellow"]
    red = ramps["red"]
    soil = ramps["soil"]
    ink = ramps["ink"]

    # 1. Soft organic root-hills on transparent ground (no rectangular dirt box!)
    mounds = [
        (13, 21, 9, 5, 11),
        (25, 18, 9, 5, 22),
        (35, 22, 8, 5, 33),
        (10, 11, 6, 3, 44),
        (26, 11, 7, 3, 55),
    ]
    for mx, my, rx, ry, sd in mounds:
        cv.mound_shadow_clods(mx, my, rx, ry, ramps, seed=sd, mulch=False)

    leaf_legend: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": lawn[4],
        "5": foliage[5],
        "6": foliage[6],
    }

    # 2. Snaking woody-green vine runners & curly tendrils extending onto transparent edges
    vine_runners = [
        # Upper-left to center-right main runner
        [(4, 9), (5, 10), (13, 10), (14, 11), (19, 12), (20, 13), (31, 12), (38, 13), (42, 12)],
        # Lower-left to front-right runner
        [(4, 21), (6, 22), (18, 24), (27, 25), (28, 24), (40, 23), (43, 22)],
    ]
    for path in vine_runners:
        for vx, vy in path:
            cv.px(vx, vy, foliage[3])
            cv.px(vx, vy + 1, foliage[1])

    # Delicate curly spiral tendrils around the organic perimeter
    tendrils = [
        # Left upper tendril
        [(4, 7, foliage[4]), (3, 6, foliage[5]), (2, 6, foliage[4]), (2, 7, foliage[3]), (3, 8, foliage[2])],
        # Left lower tendril
        [(4, 24, foliage[4]), (3, 25, foliage[5]), (2, 24, foliage[4]), (2, 23, foliage[3])],
        # Top center tendril
        [(18, 5, foliage[4]), (17, 4, foliage[5]), (18, 3, foliage[5]), (19, 4, foliage[3])],
        # Right upper tendril
        [(42, 9, foliage[4]), (43, 8, foliage[5]), (44, 8, lawn[5]), (45, 9, foliage[3]), (44, 10, foliage[2])],
        # Right lower tendril
        [(42, 25, foliage[4]), (44, 26, foliage[4]), (45, 25, foliage[5]), (44, 24, foliage[3])],
        # Front center baby pumpkin tendril
        [(16, 27, foliage[4]), (15, 28, foliage[5]), (14, 28, foliage[4]), (14, 27, foliage[2])],
    ]
    for t_pts in tendrils:
        for tx, ty, tc in t_pts:
            cv.px(tx, ty, tc)

    # 3. Back & mid carpet of broad scalloped palmate pumpkin leaves
    back_leaves = [
        (12, 3, PUMPKIN_LEAF_NW, False),
        (31, 4, PUMPKIN_LEAF_NE, False),
        (37, 8, PUMPKIN_LEAF_SMALL, False),
        (2, 11, PUMPKIN_LEAF_NW, False),
        (17, 11, PUMPKIN_LEAF_NW, True),
        (28, 12, PUMPKIN_LEAF_NE, False),
        (38, 16, PUMPKIN_LEAF_NW, True),
        (3, 18, PUMPKIN_LEAF_SMALL, False),
        (14, 18, PUMPKIN_LEAF_NE, False),
        (25, 19, PUMPKIN_LEAF_SMALL, True),
        (9, 24, PUMPKIN_LEAF_SMALL, False),
        (26, 24, PUMPKIN_LEAF_SMALL, True),
        (38, 22, PUMPKIN_LEAF_SMALL, False),
    ]
    for lx, ly, pat, flip in back_leaves:
        cv.stamp(lx, ly, pat, leaf_legend, flip_x=flip)

    # 2 cheerful golden squash blossoms nestled among the foliage
    for bx, by in [(16, 6), (40, 14)]:
        cv.px(bx, by, yellow[5])
        cv.px(bx + 1, by, yellow[4])
        cv.px(bx, by + 1, yellow[4])
        cv.px(bx + 1, by + 1, orange[3])
        cv.px(bx - 1, by + 1, foliage[2])

    # 4. Five plump ribbed harvest pumpkins of varied sizes (back-to-front painter's order)
    pumpkin_warm: dict[str, Color | None] = {
        "0": red[0],
        "R": orange[0],
        "r": red[1],
        "1": orange[1],
        "2": red[2],
        "3": orange[2],
        "4": orange[3],
        "5": orange[4],
        "6": yellow[5],
        "g": foliage[3],
        "G": moss[4],
    }
    pumpkin_deep: dict[str, Color | None] = {
        "0": red[0],
        "R": red[0],
        "r": red[1],
        "1": red[2],
        "2": orange[1],
        "3": orange[2],
        "4": orange[3],
        "5": orange[4],
        "6": orange[5],
        "g": foliage[3],
        "G": foliage[5],
    }

    # Contact shadows under all 5 pumpkins before stamping bodies
    pumpkin_shadows = [
        (8, 11, 4, 2),    # #1 back-left small-med
        (25, 12, 5, 2),   # #2 back-center-right medium
        (13, 23, 6, 2),   # #3 front-left giant prize pumpkin
        (34, 24, 5, 2),   # #4 front-right large pumpkin
        (22, 26, 4, 2),   # #5 front-center baby pumpkin
    ]
    for sx, sy, srx, sry in pumpkin_shadows:
        for dy in range(-sry, sry + 1):
            for dx in range(-srx, srx + 1):
                if dx * dx * 2 + dy * dy * 5 <= srx * srx * 2:
                    cv.px(sx + dx, sy + dy, ink[0] if dy > 0 else foliage[0])

    # #1 Back-left medium-small pumpkin (x=4..11, y=5..11)
    cv.stamp(4, 5, PUMPKIN_SMALL_8X7, pumpkin_warm)
    cv.px(8, 4, moss[4])
    cv.px(9, 4, foliage[2])

    # #2 Back-right medium pumpkin (x=20..29, y=4..11)
    cv.stamp(20, 4, PUMPKIN_MED_10X8, pumpkin_warm)
    cv.px(25, 3, moss[4])
    cv.px(26, 3, foliage[3])

    # Mid overlapping leaf partially tucking over the base of back pumpkins
    cv.stamp(16, 11, PUMPKIN_LEAF_SMALL, leaf_legend)

    # #3 Giant prize pumpkin (front-left, x=7..18, y=13..23)
    cv.stamp(7, 13, PUMPKIN_GIANT_12X11, pumpkin_warm)
    # Curved thick woody-green peduncle stem
    cv.px(12, 12, moss[4])
    cv.px(13, 12, foliage[3])
    cv.px(13, 11, moss[4])
    cv.px(14, 11, foliage[2])

    # #4 Large deep-autumn pumpkin (front-right, x=29..39, y=14..23)
    cv.stamp(29, 14, PUMPKIN_LARGE_11X10, pumpkin_deep)
    cv.px(34, 13, foliage[4])
    cv.px(35, 12, moss[4])
    cv.px(36, 12, foliage[2])

    # Foreground small leaf kissing side of large pumpkin
    cv.stamp(25, 16, PUMPKIN_LEAF_SMALL, leaf_legend, flip_x=True)

    # #5 Cute baby foreground pumpkin (front-center, x=18..25, y=20..26)
    cv.stamp(18, 20, PUMPKIN_SMALL_8X7, pumpkin_warm)
    cv.px(21, 19, moss[4])
    cv.px(22, 19, foliage[3])

    return cv.to_image()


# ==============================================================================
# 3. fm-crop-tomato-trellis.png (3x2 = 48x32)
# ==============================================================================

TOMATO_LEAF_CLUSTER: tuple[str, ...] = (
    "..05640..",
    ".0565430.",
    "054534210",
    "04332310.",
    ".021210..",
)

TOMATO_LEAF_TUFT: tuple[str, ...] = (
    ".05640.",
    "0545320",
    "0332210",
    ".01210.",
)

TOMATO_RIPE_4X4: tuple[str, ...] = (
    ".cg.",
    "4w31",
    "3321",
    ".10.",
)

TOMATO_RIPE_3X3: tuple[str, ...] = (
    "w42",
    "321",
    "110",
)


def build_tomato_trellis(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """3/4 crisscrossed cedar/bamboo A-frame trellis laden with glossy tomatoes."""
    cv = PixelCanvas(48, 32)
    cedar = ramps["cedar"]
    wood = ramps["wood"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    foliage = ramps["foliage"]
    lawn = ramps["lawn"]
    red = ramps["red"]
    orange = ramps["orange"]
    yellow = ramps["yellow"]
    pink = ramps["pink"]
    white = ramps["white"]
    soil = ramps["soil"]
    ink = ramps["ink"]

    # 1. Continuous organic mounded dark garden loam hills around the 3 A-frames
    for mx, rx, sd in [(10, 7, 10), (17, 6, 15), (24, 7, 20), (31, 6, 25), (38, 7, 30)]:
        cv.mound_shadow_clods(mx, 26, rx, 3, ramps, seed=sd, mulch=False)
    for mx in (10, 24, 38):
        cv.hline(mx - 3, mx + 3, 28, soil[0])
        cv.hline(mx - 2, mx + 2, 29, ink[0])
    # Small scattered golden straw wisps on the dark loam (never boxy blocks)
    for sx, sy in [(8, 26), (9, 27), (22, 27), (26, 26), (36, 27), (40, 26)]:
        cv.px(sx, sy, straw[3])

    # 2. Back A-frame stake legs (angled slightly inward from back soil to apexes)
    apex_xs = [10, 24, 38]
    for ax in apex_xs:
        for t in range(0, 23):
            y = 3 + t
            # Back leg slants slightly right-ward toward back ground (y=3..24)
            if y <= 24:
                bx = ax + 1 + (t // 6)
                cv.px(bx, y, wood[2] if t < 8 else wood[1])
                cv.px(bx + 1, y, wood[0])

    # 3. Deep interior foliage shadow core (behind crossbar & front stakes)
    leaf_legend_back: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[0],
        "2": foliage[1],
        "3": foliage[2],
        "4": foliage[3],
        "5": foliage[4],
        "6": lawn[4],
    }
    for lx, ly in [(5, 8), (13, 9), (19, 8), (27, 9), (33, 8), (7, 15), (21, 15), (34, 15)]:
        cv.stamp(lx, ly, TOMATO_LEAF_CLUSTER, leaf_legend_back)

    # 4. Horizontal cedar crossbars (upper ridge pole y=4..5 & mid trellis rail y=14..15)
    # Upper ridge pole (x=4..43)
    cv.hline(4, 43, 3, wood[1])
    cv.hline(4, 43, 4, cedar[5])
    cv.hline(4, 43, 5, cedar[3])
    cv.hline(5, 43, 6, wood[1])
    # Pole end caps
    cv.px(3, 4, cedar[4])
    cv.px(3, 5, wood[1])
    cv.px(44, 4, cedar[3])
    cv.px(44, 5, wood[0])

    # Mid horizontal crossbar (x=5..42, partially glimpsed between vine clusters)
    cv.hline(5, 42, 14, cedar[4])
    cv.hline(5, 42, 15, cedar[2])

    # 5. Front A-frame crisscrossed bamboo/cedar stakes + X-tips & twine lashings
    for ax in apex_xs:
        # Crisscrossed X-horns above the ridge pole (y=1..4)
        cv.px(ax - 2, 1, cedar[5])
        cv.px(ax - 1, 1, wood[1])
        cv.px(ax + 2, 1, cedar[4])
        cv.px(ax + 3, 1, wood[0])
        cv.px(ax - 1, 2, cedar[5])
        cv.px(ax, 2, wood[2])
        cv.px(ax + 1, 2, cedar[4])
        cv.px(ax + 2, 2, wood[1])
        cv.px(ax, 3, cedar[5])
        cv.px(ax + 1, 3, cedar[3])

        # Front left-slanting & right-slanting stake pair down to root mounds (y=6..27)
        for dy in range(0, 22):
            y = 6 + dy
            lx = ax - 1 - (dy // 5)
            rx = ax + 1 + (dy // 6)
            # Left stake of A-frame
            cv.px(lx, y, cedar[5] if dy % 5 != 0 else straw[4])
            cv.px(lx + 1, y, cedar[2])
            # Right stake of A-frame
            cv.px(rx, y, cedar[4] if dy % 5 != 0 else straw[3])
            cv.px(rx + 1, y, wood[1])

        # Hemp twine X-lashings at ridge (y=4..5) & mid-rail (y=14..15)
        for tx, ty, tc in [
            (ax - 1, 4, cream[5]), (ax, 4, straw[5]), (ax + 1, 4, straw[4]),
            (ax - 1, 5, straw[4]), (ax, 5, cream[4]), (ax + 1, 5, straw[3]),
            (ax - 3, 14, straw[5]), (ax - 2, 14, straw[3]),
            (ax + 2, 14, straw[4]), (ax + 3, 14, straw[2]),
        ]:
            cv.px(tx, ty, tc)

    # 6. Lush sunlit climbing tomato foliage clusters (leaving stake tops & feet visible!)
    leaf_legend_front: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": lawn[4],
        "5": foliage[5],
        "6": foliage[6],
    }
    front_clusters = [
        (4, 6, TOMATO_LEAF_CLUSTER, False),
        (11, 6, TOMATO_LEAF_TUFT, True),
        (17, 6, TOMATO_LEAF_CLUSTER, False),
        (25, 6, TOMATO_LEAF_TUFT, False),
        (31, 6, TOMATO_LEAF_CLUSTER, True),
        (38, 7, TOMATO_LEAF_TUFT, False),
        (3, 12, TOMATO_LEAF_TUFT, False),
        (9, 11, TOMATO_LEAF_CLUSTER, True),
        (16, 12, TOMATO_LEAF_CLUSTER, False),
        (24, 11, TOMATO_LEAF_CLUSTER, True),
        (32, 12, TOMATO_LEAF_CLUSTER, False),
        (39, 12, TOMATO_LEAF_TUFT, True),
        (4, 18, TOMATO_LEAF_CLUSTER, False),
        (12, 18, TOMATO_LEAF_CLUSTER, True),
        (19, 17, TOMATO_LEAF_CLUSTER, False),
        (27, 18, TOMATO_LEAF_CLUSTER, True),
        (35, 18, TOMATO_LEAF_CLUSTER, False),
        (8, 21, TOMATO_LEAF_TUFT, False),
        (15, 22, TOMATO_LEAF_TUFT, True),
        (22, 21, TOMATO_LEAF_TUFT, True),
        (29, 22, TOMATO_LEAF_TUFT, False),
        (36, 21, TOMATO_LEAF_TUFT, False),
    ]
    for lx, ly, pat, flip in front_clusters:
        cv.stamp(lx, ly, pat, leaf_legend_front, flip_x=flip)

    # Tiny cheerful yellow tomato blossoms on upper vine shoots
    for fx, fy in [(6, 8), (20, 7), (35, 8), (42, 14)]:
        cv.px(fx, fy, yellow[5])
        cv.px(fx + 1, fy, yellow[4])
        cv.px(fx, fy + 1, orange[4])

    # 7. Glossy ripe red & ripening orange tomato trusses with 1px white glint + calyx!
    ripe_red_4: dict[str, Color | None] = {
        "c": foliage[5],
        "g": foliage[3],
        "w": white[6],
        "4": red[4],
        "3": red[3],
        "2": red[2],
        "1": red[1],
        "0": red[0],
    }
    ripe_red_3: dict[str, Color | None] = {
        "w": pink[5],
        "4": red[4],
        "3": red[3],
        "2": red[2],
        "1": red[1],
        "0": red[0],
    }
    ripening_orange_4: dict[str, Color | None] = {
        "c": foliage[5],
        "g": foliage[3],
        "w": white[6],
        "4": yellow[4],
        "3": orange[4],
        "2": orange[3],
        "1": orange[2],
        "0": orange[0],
    }
    ripening_orange_3: dict[str, Color | None] = {
        "w": yellow[5],
        "4": orange[5],
        "3": orange[4],
        "2": orange[3],
        "1": orange[1],
        "0": red[0],
    }

    # Stamp 9 plump 4x4 tomatoes & 5 clustered 3x3 cherry/vine tomatoes
    tomatoes_4x4 = [
        (7, 10, ripe_red_4),
        (14, 14, ripening_orange_4),
        (20, 10, ripe_red_4),
        (26, 15, ripe_red_4),
        (33, 10, ripening_orange_4),
        (39, 15, ripe_red_4),
        (9, 20, ripe_red_4),
        (22, 20, ripe_red_4),
        (35, 20, ripe_red_4),
    ]
    for tx, ty, leg in tomatoes_4x4:
        cv.stamp(tx, ty, TOMATO_RIPE_4X4, leg)

    tomatoes_3x3 = [
        (11, 12, ripe_red_3),
        (18, 16, ripe_red_3),
        (29, 12, ripe_red_3),
        (31, 19, ripening_orange_3),
        (14, 22, ripening_orange_3),
    ]
    for tx, ty, leg in tomatoes_3x3:
        cv.px(tx + 1, ty - 1, foliage[4])
        cv.stamp(tx, ty, TOMATO_RIPE_3X3, leg)

    return cv.to_image()


# ==============================================================================
# 4. fm-crop-corn-stalks.png (3x3 = 48x48)
# ==============================================================================

CORN_TASSEL_FRONT: tuple[str, ...] = (
    "...5b..",
    "..b43..",
    ".5434b.",
    "5303045",
    "30.2.0b",
    "...0..2",
)

CORN_TASSEL_BACK: tuple[str, ...] = (
    "...42..",
    "..432..",
    ".43134.",
    "31.2.12",
    "...0...",
)

CORN_COB_RIGHT: tuple[str, ...] = (
    "...ss.",
    "..g54o",
    ".G5543",
    ".g5432",
    "G44321",
    "g34320",
    "G2310.",
    ".g10..",
)

CORN_COB_LEFT: tuple[str, ...] = (
    ".ss...",
    "o55g..",
    "4543G.",
    "3432g.",
    "24321G",
    "13210g",
    ".021G.",
    "..0g..",
)


def _draw_arching_corn_leaf(
    cv: PixelCanvas,
    sx: int,
    sy: int,
    direction: int,
    reach: int,
    droop: int,
    lit: bool,
    foliage: Sequence[Color],
    lawn: Sequence[Color],
) -> None:
    """Sculpt a 100%-connected sweeping ribbon corn leaf with drooping pointed tip."""
    c_top = foliage[6] if lit else foliage[4]
    c_mid = lawn[4] if lit else foliage[3]
    c_shd = foliage[2] if lit else foliage[1]
    c_out = foliage[0]

    prev_y = sy
    for step in range(1, reach + 1):
        # Smooth integer arch: rises on steps 1..2, crests, then droops 1px/step
        if step == 1:
            y = sy - 1
        elif step == 2:
            y = sy - 2
        elif step == 3:
            y = sy - 2
        else:
            y = sy - 2 + min(droop + 2, step - 3)
        x = sx + direction * step
        # Bridge any vertical step so the blade is strictly 4-connected
        if y > prev_y:
            for by in range(prev_y, y + 1):
                cv.px(x, by, c_mid if step < reach else c_shd)
        if step < reach - 1:
            cv.px(x, y - 1, c_top if direction < 0 or step <= 3 else c_mid)
            cv.px(x, y, c_mid)
            cv.px(x, y + 1, c_shd if step < reach - 2 else c_out)
        elif step == reach - 1:
            cv.px(x, y - 1, c_mid)
            cv.px(x, y, c_shd)
            cv.px(x, y + 1, c_out)
        else:
            # Connected 2px drooping tip
            cv.px(x, y, c_shd)
            cv.px(x, y + 1, c_out)
        prev_y = y


def build_corn_stalks(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """Tall 3/4 rows of leafy green cornstalks, feathery tassels & husked cobs."""
    cv = PixelCanvas(48, 48)
    foliage = ramps["foliage"]
    lawn = ramps["lawn"]
    moss = ramps["moss"]
    straw = ramps["straw"]
    yellow = ramps["yellow"]
    orange = ramps["orange"]
    red = ramps["red"]
    soil = ramps["soil"]
    ink = ramps["ink"]

    # 1. Two undulating mounded soil ridges on transparent ground (no dirt box!)
    for mx, my, rx, ry, sd in [
        (11, 37, 7, 3, 1), (23, 37, 8, 3, 2), (36, 37, 7, 3, 3),
        (9, 42, 7, 3, 4), (20, 43, 8, 3, 5), (31, 43, 8, 3, 6), (40, 42, 6, 3, 7),
    ]:
        cv.mound_shadow_clods(mx, my, rx, ry, ramps, seed=sd, mulch=False)
    for sx in range(5, 43):
        if sx % 4 != 0:
            cv.px(sx, 45, ink[0] if sx % 2 == 0 else soil[0])

    tassel_back_leg: dict[str, Color | None] = {
        "4": straw[4],
        "3": yellow[3],
        "2": straw[3],
        "1": straw[2],
        "0": straw[0],
    }
    tassel_front_leg: dict[str, Color | None] = {
        "5": yellow[5],
        "b": straw[5],
        "4": yellow[4],
        "3": straw[4],
        "2": orange[3],
        "0": straw[0],
    }
    cob_leg: dict[str, Color | None] = {
        "s": orange[3],
        "5": yellow[5],
        "4": yellow[4],
        "3": yellow[3],
        "o": orange[4],
        "2": orange[3],
        "1": yellow[1],
        "0": straw[0],
        "G": foliage[5],
        "g": foliage[3],
    }

    # 2. Back row of 4 tall cornstalks (staggered x = 10, 20, 30, 40; y = 7..37)
    back_xs = [10, 20, 30, 39]
    for i, bx in enumerate(back_xs):
        top_y = 7 + (i % 2)
        for y in range(top_y, 38):
            cv.px(bx - 1, y, foliage[3] if y % 6 != 0 else moss[3])
            cv.px(bx, y, foliage[2])
            cv.px(bx + 1, y, foliage[0])
        # Back-row arching leaves filling upper canopy silhouette
        _draw_arching_corn_leaf(cv, bx - 1, top_y + 5, -1, 6, 3, False, foliage, lawn)
        _draw_arching_corn_leaf(cv, bx + 1, top_y + 6, 1, 6, 3, False, foliage, lawn)
        _draw_arching_corn_leaf(cv, bx - 1, top_y + 13, -1, 7, 4, False, foliage, lawn)
        _draw_arching_corn_leaf(cv, bx + 1, top_y + 14, 1, 6, 4, False, foliage, lawn)
        # Feathery back-row crown tassel
        cv.stamp(bx - 3, top_y - 5, CORN_TASSEL_BACK, tassel_back_leg)

    # Glimpsed back-row corn cobs peeking in shady gaps
    cv.stamp(11, 16, CORN_COB_RIGHT, cob_leg)
    cv.stamp(24, 17, CORN_COB_LEFT, cob_leg)
    cv.stamp(31, 16, CORN_COB_RIGHT, cob_leg)

    # Deep interior shade pockets between rows (y=22..36)
    for sx in range(8, 40):
        if sx % 3 == 0:
            cv.px(sx, 26 + (sx % 5), foliage[0])
            cv.px(sx, 31 + (sx % 4), foliage[0])

    # 3. Front row of 4 sturdy sunlit cornstalks (x = 7, 17, 28, 38; y = 13..43)
    front_xs = [7, 17, 28, 38]
    for i, fx in enumerate(front_xs):
        top_y = 13 + (i % 2)
        base_y = 43 - (1 if i in (0, 3) else 0)
        # Back-side leaves behind the front culm
        _draw_arching_corn_leaf(cv, fx - 1, top_y + 4, -1, 5, 3, True, foliage, lawn)
        _draw_arching_corn_leaf(cv, fx + 1, top_y + 5, 1, 6, 3, True, foliage, lawn)

        # Cylindrical 3px bamboo-jointed corn culm
        for y in range(top_y, base_y + 1):
            is_node = ((y - top_y) % 6 == 4)
            cv.px(fx - 2, y, foliage[0] if y > top_y + 3 and y % 4 == 0 else None)
            cv.px(fx - 1, y, moss[4] if is_node else foliage[5])
            cv.px(fx, y, straw[3] if is_node else lawn[3])
            cv.px(fx + 1, y, foliage[2] if is_node else foliage[1])
            cv.px(fx + 2, y, foliage[0] if y > top_y + 4 and y < base_y - 1 else None)

        # Brace roots gripping the mounded soil clods
        cv.px(fx - 2, base_y, moss[3])
        cv.px(fx - 3, base_y + 1, soil[2])
        cv.px(fx + 2, base_y, foliage[2])
        cv.px(fx + 3, base_y + 1, soil[1])

        # Sweeping foreground ribbon leaves at mid and lower nodes
        _draw_arching_corn_leaf(cv, fx - 1, top_y + 12, -1, 6 if i > 0 else 5, 4, True, foliage, lawn)
        _draw_arching_corn_leaf(cv, fx + 1, top_y + 13, 1, 6 if i < 3 else 5, 4, True, foliage, lawn)
        _draw_arching_corn_leaf(cv, fx - 1, top_y + 21, -1, 5, 3, True, foliage, lawn)
        _draw_arching_corn_leaf(cv, fx + 1, top_y + 22, 1, 5, 3, True, foliage, lawn)

        # Feathery golden-tan tassel crowning each front stalk
        cv.stamp(fx - 3, top_y - 5, CORN_TASSEL_FRONT, tassel_front_leg)

    # 4. Sculpted husked yellow corn cobs angled out from front-stalk leaf axils!
    #    Each has green husk cradle, bright golden kernel rows, and amber-red silk tuft
    front_cobs = [
        (8, 22, CORN_COB_RIGHT, (12, 21)),
        (12, 26, CORN_COB_LEFT, (13, 25)),
        (18, 23, CORN_COB_RIGHT, (22, 22)),
        (29, 24, CORN_COB_RIGHT, (33, 23)),
        (33, 27, CORN_COB_LEFT, (34, 26)),
    ]
    for cx, cy, pat, silk_pt in front_cobs:
        cv.stamp(cx, cy, pat, cob_leg)
        cv.px(silk_pt[0], silk_pt[1], red[3])
        cv.px(silk_pt[0] + 1, silk_pt[1], straw[4])

    return cv.to_image()


# ==============================================================================
# 5. fm-crop-strawberry-rows.png (3x2 = 48x32)
# ==============================================================================

STRAWBERRY_BUSH_DOME: tuple[str, ...] = (
    "...05650...",
    ".056545320.",
    "05645343210",
    "05434532210",
    "03323221100",
    ".02121100..",
)

STRAWBERRY_BUSH_COMPACT: tuple[str, ...] = (
    "..056540..",
    ".05645320.",
    "0543432210",
    "033222110.",
    ".0211100..",
)

BERRY_RIPE_HEART: tuple[str, ...] = (
    ".cg.",
    "4s31",
    "3s21",
    ".20.",
)

BERRY_BLUSH_SMALL: tuple[str, ...] = (
    "c42",
    "4s1",
    ".20",
)

WHITE_BLOSSOM_4P: tuple[str, ...] = (
    ".W.",
    "Wy3",
    ".w.",
)


def build_strawberry_rows(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """Two organic raised straw-mulched strawberry beds with blossoms & ruby berries."""
    cv = PixelCanvas(48, 32)
    foliage = ramps["foliage"]
    lawn = ramps["lawn"]
    straw = ramps["straw"]
    soil = ramps["soil"]
    earth = ramps["earth"]
    red = ramps["red"]
    pink = ramps["pink"]
    white = ramps["white"]
    yellow = ramps["yellow"]
    ink = ramps["ink"]

    # 1. Two organic raised straw-mulched earth beds bridged by a damp dark soil furrow
    #    (Scalloped organic outer ends, transparent corners — zero rectangular border!)
    for fx in range(6, 42):
        cv.px(fx, 13, soil[2] if fx % 3 else straw[1])
        cv.px(fx, 14, soil[1] if fx % 4 else soil[0])
        cv.px(fx, 15, ink[0] if 8 <= fx <= 39 and fx % 3 != 0 else soil[0])
        cv.px(fx, 16, soil[1] if fx % 2 == 0 else soil[0])
        cv.px(fx, 17, soil[2] if fx % 3 else earth[1])

    for row_idx, base_y in enumerate((10, 24)):
        for mx, rx, sd in [(10, 7, 1 + row_idx * 9), (20, 8, 2 + row_idx * 9), (30, 8, 3 + row_idx * 9), (38, 7, 4 + row_idx * 9)]:
            cv.mound_shadow_clods(mx, base_y, rx, 3, ramps, seed=sd, mulch=True)
        # Woven horizontal golden straw-mulch runs along the sunny slope of each bed
        for sx in range(5, 43):
            run = (sx // 3 + row_idx) % 3
            cv.px(sx, base_y + 1, straw[4] if run == 0 else straw[3])
            cv.px(sx, base_y + 2, straw[3] if run == 1 else straw[2])
            if 6 <= sx <= 41:
                cv.px(sx, base_y + 3, earth[1] if run == 2 else soil[1])

    # Organic scalloped contact shadow under front bed (clustered 3-5px runs, not dashed)
    for x0, x1 in [(7, 15), (17, 29), (31, 40)]:
        cv.hline(x0, x1, 28, soil[0])
        cv.hline(x0 + 1, x1 - 1, 29, ink[0])

    bush_leg: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": lawn[4],
        "5": foliage[5],
        "6": foliage[6],
    }

    # 2. Row 1 (Back Raised Bed): 5 organically staggered overlapping trifoliate bushes
    row1_bushes = [
        (3, 4, STRAWBERRY_BUSH_COMPACT, False),
        (11, 3, STRAWBERRY_BUSH_DOME, False),
        (20, 4, STRAWBERRY_BUSH_COMPACT, True),
        (27, 3, STRAWBERRY_BUSH_DOME, True),
        (36, 4, STRAWBERRY_BUSH_COMPACT, False),
    ]
    for bx, by, pat, flip in row1_bushes:
        cv.stamp(bx, by, pat, bush_leg, flip_x=flip)

    # Trailing green stolon runners on left & right ends
    for rx, ry, rc in [
        (2, 9, foliage[4]), (1, 10, foliage[3]), (44, 9, foliage[4]), (45, 10, foliage[2]),
        (2, 22, foliage[5]), (1, 23, foliage[3]), (44, 23, foliage[4]), (45, 24, foliage[2]),
    ]:
        cv.px(rx, ry, rc)

    # 3. Row 2 (Front Raised Bed): 5 lush staggered bushes (offset from Row 1 so NOT a grid!)
    row2_bushes = [
        (3, 17, STRAWBERRY_BUSH_DOME, False),
        (12, 18, STRAWBERRY_BUSH_COMPACT, True),
        (19, 17, STRAWBERRY_BUSH_DOME, False),
        (28, 18, STRAWBERRY_BUSH_COMPACT, False),
        (35, 17, STRAWBERRY_BUSH_DOME, True),
    ]
    for bx, by, pat, flip in row2_bushes:
        cv.stamp(bx, by, pat, bush_leg, flip_x=flip)

    # Extra sunlit trifoliate leaflet accents breaking symmetry across both rows
    for tx, ty in [(9, 5), (18, 5), (33, 5), (10, 19), (25, 19), (34, 19)]:
        cv.px(tx, ty, foliage[6])
        cv.px(tx + 1, ty, foliage[5])
        cv.px(tx, ty + 1, lawn[4])

    # 4. Crisp white 4-petal strawberry blossoms with bright yellow centers
    blossom_leg: dict[str, Color | None] = {
        "W": white[6],
        "w": white[4],
        "3": white[3],
        "y": yellow[4],
    }
    blossoms = [
        (6, 5), (16, 4), (24, 6), (33, 4), (41, 6),
        (8, 18), (16, 20), (25, 18), (39, 19),
    ]
    for wx, wy in blossoms:
        cv.stamp(wx, wy, WHITE_BLOSSOM_4P, blossom_leg)

    # 5. Juicy ruby-red & ripening pink heart-shaped seeded strawberries
    #    hanging over the sunny straw-mulched bed slopes!
    berry_ripe_leg: dict[str, Color | None] = {
        "c": foliage[5],
        "g": foliage[3],
        "4": red[4],
        "3": red[3],
        "2": red[2],
        "1": red[1],
        "0": red[0],
        "s": straw[5],
    }
    berry_pink_leg: dict[str, Color | None] = {
        "c": foliage[5],
        "4": pink[5],
        "s": white[6],
        "2": pink[3],
        "1": red[2],
        "0": red[0],
    }

    # Row 1 berries (hanging along y=8..13 over back straw mulch)
    row1_berries = [
        (5, 9, BERRY_RIPE_HEART, berry_ripe_leg),
        (10, 10, BERRY_BLUSH_SMALL, berry_pink_leg),
        (14, 9, BERRY_RIPE_HEART, berry_ripe_leg),
        (21, 9, BERRY_RIPE_HEART, berry_ripe_leg),
        (26, 10, BERRY_BLUSH_SMALL, berry_pink_leg),
        (30, 9, BERRY_RIPE_HEART, berry_ripe_leg),
        (37, 9, BERRY_RIPE_HEART, berry_ripe_leg),
        (41, 10, BERRY_BLUSH_SMALL, berry_pink_leg),
    ]
    # Row 2 berries (hanging along y=22..27 over front straw mulch)
    row2_berries = [
        (5, 23, BERRY_RIPE_HEART, berry_ripe_leg),
        (9, 24, BERRY_RIPE_HEART, berry_ripe_leg),
        (14, 23, BERRY_BLUSH_SMALL, berry_pink_leg),
        (19, 23, BERRY_RIPE_HEART, berry_ripe_leg),
        (23, 24, BERRY_RIPE_HEART, berry_ripe_leg),
        (29, 23, BERRY_RIPE_HEART, berry_ripe_leg),
        (34, 24, BERRY_BLUSH_SMALL, berry_pink_leg),
        (38, 23, BERRY_RIPE_HEART, berry_ripe_leg),
        (42, 23, BERRY_RIPE_HEART, berry_ripe_leg),
    ]
    for bx, by, pat, leg in row1_berries + row2_berries:
        cv.stamp(bx, by, pat, leg)

    return cv.to_image()


# ==============================================================================
# 6. fm-crop-sunflower-bed.png (3x3 = 48x48)
# ==============================================================================

SUNFLOWER_HERO_15X13: tuple[str, ...] = (
    "....55.5.54....",
    "..55.54345.43..",
    ".5544o4o4o4432.",
    "5544o3o3o3o432d",
    ".44oDcDcDcDo32.",
    "543oDcCaCcDo32d",
    "43ooCcacaCc231d",
    ".432DcCaCcD221.",
    "4432oDcDcDo321d",
    ".3322oo2oo321d.",
    "..d32d.2.d21d..",
    "...d1g.2.g1d...",
    ".....g...g.....",
)

SUNFLOWER_HEAD_13X11: tuple[str, ...] = (
    "...55..5..4..",
    ".55.44344.32.",
    ".544o3o3o432.",
    "544oDcDcDo32d",
    ".43oDcCaCD31.",
    "432oCcacCD22d",
    ".43oDcCaCD21.",
    "4322oDcDco21d",
    ".d32d.22.d21.",
    "..d1g..2.g1d.",
    "....g....g...",
)

HEART_LEAF_LEFT: tuple[str, ...] = (
    ".05650.",
    "0564530",
    "0453420",
    ".032210",
    "..0110.",
)

HEART_LEAF_RIGHT: tuple[str, ...] = (
    ".05540.",
    "0545320",
    "0343210",
    "022110.",
    ".0100..",
)


def build_sunflower_bed(ramps: Mapping[str, list[Color]]) -> Image.Image:
    """7 tall sturdy leafy stems crowned by large cheerful 3/4 golden sunflower heads."""
    cv = PixelCanvas(48, 48)
    foliage = ramps["foliage"]
    lawn = ramps["lawn"]
    moss = ramps["moss"]
    yellow = ramps["yellow"]
    orange = ramps["orange"]
    darkwood = ramps["darkwood"]
    cha = ramps["cha"]
    soil = ramps["soil"]
    ink = ramps["ink"]

    # 1. Organic mounded dark soil & root clod bed on transparent ground (NO wooden box!)
    for mx, my, rx, ry, sd in [
        (11, 41, 7, 3, 1),
        (24, 41, 9, 3, 2),
        (37, 41, 7, 3, 3),
        (17, 39, 7, 3, 4),
        (31, 39, 7, 3, 5),
    ]:
        cv.mound_shadow_clods(mx, my, rx, ry, ramps, seed=sd, mulch=False)
    for x0, x1 in [(7, 15), (18, 30), (33, 41)]:
        cv.hline(x0, x1, 44, soil[0])
        cv.hline(x0 + 1, x1 - 1, 45, ink[0])

    leaf_leg_back: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[0],
        "2": foliage[1],
        "3": foliage[2],
        "4": foliage[3],
        "5": foliage[4],
        "6": lawn[4],
    }
    leaf_leg_front: dict[str, Color | None] = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": lawn[4],
        "5": foliage[5],
        "6": foliage[6],
    }

    head_legend: dict[str, Color | None] = {
        "5": yellow[5],
        "4": yellow[4],
        "3": yellow[3],
        "2": orange[4],
        "o": orange[3],
        "1": orange[2],
        "d": yellow[1],
        "D": darkwood[1],
        "C": darkwood[2],
        "c": cha[3],
        "a": cha[5],
        "g": foliage[3],
    }

    # 7 Sunflowers arranged in 3 staggered depth tiers so all 7 heads AND their
    # tall sturdy leafy stems in the central & basal canopy read clearly!
    #   Tier 1 (Back 3):   #1 (10, 10), #2 Hero (24, 7), #3 (38, 10)
    #   Tier 2 (Mid 2):    #4 (17, 19), #5 (31, 19)
    #   Tier 3 (Front 2):  #6 (10, 29), #7 (37, 29)  -> framing lush leafy center stems!

    # 2. Draw Tier 1 (Back 3) stems & deep green foliage backdrop
    tier1_stems = [
        (10, 13, 40),
        (24, 11, 41),
        (38, 13, 40),
    ]
    for sx, y0, y1 in tier1_stems:
        for y in range(y0, y1 + 1):
            cv.px(sx - 1, y, foliage[4] if y < y0 + 12 else foliage[3])
            cv.px(sx, y, foliage[2])
            cv.px(sx + 1, y, foliage[0])
        cv.stamp(sx - 6, y0 + 4, HEART_LEAF_LEFT, leaf_leg_back)
        cv.stamp(sx + 1, y0 + 6, HEART_LEAF_RIGHT, leaf_leg_back)
        cv.stamp(sx - 6, y0 + 13, HEART_LEAF_LEFT, leaf_leg_back)
        cv.stamp(sx + 1, y0 + 15, HEART_LEAF_RIGHT, leaf_leg_back)

    # Stamp Tier 1 flower heads (#1, #2 hero, #3)
    cv.stamp(10 - 6, 10 - 5, SUNFLOWER_HEAD_13X11, head_legend)
    cv.stamp(24 - 7, 7 - 6, SUNFLOWER_HERO_15X13, head_legend)
    cv.stamp(38 - 6, 10 - 5, SUNFLOWER_HEAD_13X11, head_legend, flip_x=True)

    # 3. Draw Tier 2 (Mid 2) sturdy stems & broad alternating heart leaves
    tier2_stems = [
        (17, 22, 42),
        (31, 22, 42),
    ]
    for sx, y0, y1 in tier2_stems:
        for y in range(y0, y1 + 1):
            cv.px(sx - 2, y, foliage[0] if y % 4 == 0 else None)
            cv.px(sx - 1, y, foliage[5])
            cv.px(sx, y, lawn[3])
            cv.px(sx + 1, y, foliage[1])
            cv.px(sx + 2, y, foliage[0] if y > y0 + 3 else None)
        # Lush broad heart-shaped leaves filling the center gap (x=17..31, y=25..41)
        cv.stamp(sx - 6, y0 + 4, HEART_LEAF_LEFT, leaf_leg_front)
        cv.stamp(sx + 1, y0 + 5, HEART_LEAF_RIGHT, leaf_leg_front)
        cv.stamp(sx - 6, y0 + 11, HEART_LEAF_LEFT, leaf_leg_front)
        cv.stamp(sx + 1, y0 + 12, HEART_LEAF_RIGHT, leaf_leg_front)

    # Re-expose central hero stalk (#2 at x=24) weaving proudly down through mid leaves!
    for y in range(25, 42):
        cv.px(23, y, foliage[5] if y < 35 else foliage[4])
        cv.px(24, y, foliage[3])
        cv.px(25, y, foliage[1])
    cv.stamp(18, 31, HEART_LEAF_LEFT, leaf_leg_front)
    cv.stamp(24, 32, HEART_LEAF_RIGHT, leaf_leg_front)

    # Stamp Tier 2 flower heads (#4 at (17, 19), #5 at (31, 19))
    cv.stamp(17 - 6, 19 - 5, SUNFLOWER_HEAD_13X11, head_legend)
    cv.stamp(31 - 6, 19 - 5, SUNFLOWER_HEAD_13X11, head_legend, flip_x=True)

    # 4. Draw Tier 3 (Front-left #6 & Front-right #7) stems & cascading basal leaves
    tier3_stems = [
        (10, 32, 43),
        (37, 32, 43),
    ]
    for sx, y0, y1 in tier3_stems:
        for y in range(y0, y1 + 1):
            cv.px(sx - 1, y, foliage[5])
            cv.px(sx, y, lawn[4] if y < y0 + 6 else foliage[3])
            cv.px(sx + 1, y, foliage[1])
            cv.px(sx + 2, y, foliage[0])
        # Basal heart-shaped leaves hugging the mounded soil base
        cv.stamp(sx - 7, y0 + 4, HEART_LEAF_LEFT, leaf_leg_front)
        cv.stamp(sx + 1, y0 + 5, HEART_LEAF_RIGHT, leaf_leg_front)

    # Extra foreground basal leaf cluster at center-bottom root crown
    cv.stamp(20, 37, HEART_LEAF_LEFT, leaf_leg_front)
    cv.stamp(25, 38, HEART_LEAF_RIGHT, leaf_leg_front)

    # Root flares at soil contact for front & center stalks
    for rx, ry in [(9, 43), (17, 42), (24, 42), (31, 42), (37, 43)]:
        cv.px(rx - 1, ry, moss[3])
        cv.px(rx, ry, foliage[2])
        cv.px(rx + 1, ry, soil[1])

    # Stamp Tier 3 flower heads (#6 at (10, 29), #7 at (37, 29))
    cv.stamp(10 - 6, 29 - 5, SUNFLOWER_HEAD_13X11, head_legend)
    cv.stamp(37 - 6, 29 - 5, SUNFLOWER_HEAD_13X11, head_legend, flip_x=True)

    return cv.to_image()


# ==============================================================================
# CLI Entrypoint
# ==============================================================================

SPRITE_BUILDERS = (
    ("fm-crop-golden-wheat.png", build_golden_wheat),
    ("fm-crop-pumpkin-patch.png", build_pumpkin_patch),
    ("fm-crop-tomato-trellis.png", build_tomato_trellis),
    ("fm-crop-corn-stalks.png", build_corn_stalks),
    ("fm-crop-strawberry-rows.png", build_strawberry_rows),
    ("fm-crop-sunflower-bed.png", build_sunflower_bed),
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G04 farm-valley 6 lush crop plots.")
    parser.add_argument(
        "--out",
        default="tiledata/farm-valley/ogv2-w12/_stage_g04",
        help="Output directory for generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        default="harness/object-gen-v2/palettes/farm-valley.json",
        help="Path to farm-valley.json locked palette",
    )
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps(Path(args.palette))

    for filename, builder in SPRITE_BUILDERS:
        im = builder(ramps)
        dest = out_dir / filename
        im.save(dest, format="PNG")
        print(f"Wrote {dest} ({im.width}x{im.height})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
