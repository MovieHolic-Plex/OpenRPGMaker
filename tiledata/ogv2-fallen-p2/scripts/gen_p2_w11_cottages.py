#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Fallen Star (beodeul_city P2 remake) — Wave 11: Snowfield & Swamp Village Cottages (4 sprites, 64x80)

Sprites produced into tiledata/ogv2-fallen-p2/pieces/:
  1. fs-p2-bd-snowfield-hut.png          (64x80) — Snowfield Trapper's Log Cabin
  2. fs-p2-bd-snowfield-s2.png           (64x80) — Snowfield Timber-Framed Townhouse (Blue-Slate Roof)
  3. fs-p2-bd-snowfield-w3.png           (64x80) — Snowfield Stone-and-Pine Cottage (Warm Rust-Red Roof)
  4. fs-p2-bd-swamp-stilt-pierhut.png    (64x80) — Swamp / Riverside Stilt Pier Hut (No Snow)
"""

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "ogv2-fallen-p2" / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette():
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash returning 0..255 for organic pixel placement."""
    v = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) >> 8) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]):
        self.w = w
        self.h = h
        self.ramps = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r = self.ramps[ramp]
        idx = max(0, min(len(r) - 1, idx))
        return r[idx]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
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


def draw_icicles(cv: Canvas, eave_y: int, specs: list[tuple[int, int]]):
    """Draw glistening snow/ice icicles hanging from eave_y: (x, length)."""
    c = cv.c
    for ix, length in specs:
        # 2px root at eave_y, tapering to 1px crystal tip
        cv.set(ix, eave_y, c("white", 6))
        cv.set(ix + 1, eave_y, c("coolwhite", 4))
        for dy in range(1, length + 1):
            yy = eave_y + dy
            if dy == 1 and length >= 4:
                cv.set(ix, yy, c("white", 6))
                cv.set(ix + 1, yy, c("glass", 5))
            elif dy < length - 1:
                cv.set(ix, yy, c("glass", 6) if dy % 2 == 1 else c("coolwhite", 4))
            elif dy == length - 1:
                cv.set(ix, yy, c("glass", 5))
            else:
                cv.set(ix, yy, c("coolwhite", 3))


def draw_stone_chimney(cv: Canvas, x0: int, y0: int, x1: int, y1: int, snowy: bool = True, warm_stone: bool = True):
    """Draw a 3/4 cobble chimney with corbelled rim, dark flue, and optional snow cap."""
    c = cv.c
    ramp_main = "stone" if warm_stone else "pavement"
    # Shaft
    for y in range(y0 + 3, y1 + 1):
        course = (y - y0) // 3
        is_mortar_row = ((y - y0) % 3 == 2)
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.set(x, y, c(ramp_main, 1))
            elif x == x1:
                cv.set(x, y, c("ink", 0) if ramp_main == "stone" else c("kuro", 0))
            elif is_mortar_row:
                cv.set(x, y, c(ramp_main, 1 if x > (x0 + x1) // 2 else 2))
            else:
                joint_x = x0 + 2 + ((course * 3) % max(2, (x1 - x0 - 3)))
                if x == joint_x:
                    cv.set(x, y, c(ramp_main, 1))
                else:
                    lit = 4 if (x < (x0 + x1) // 2 and (y - y0) % 3 == 0) else (3 if x <= (x0 + x1) // 2 else 2)
                    cv.set(x, y, c(ramp_main, lit))

    # Corbelled cap rim (1px wider each side)
    cx0, cx1 = x0 - 1, x1 + 1
    for x in range(cx0, cx1 + 1):
        cv.set(x, y0 + 2, c(ramp_main, 1 if x in (cx0, cx1) else 2))
        cv.set(x, y0 + 1, c(ramp_main, 2 if x in (cx0, cx1) else (4 if x < (cx0 + cx1) // 2 else 3)))

    # Flue opening
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c("ink", 0))
    cv.set((x0 + x1) // 2, y0 + 1, c("orange", 1))

    if snowy:
        # Fluffy snow rim on left & front of chimney crown
        for x in range(cx0, cx1):
            cv.set(x, y0, c("white", 6) if x <= (cx0 + cx1) // 2 else c("coolwhite", 4))
        cv.set(cx0 + 1, y0 - 1, c("white", 6))
        cv.set(cx0 + 2, y0 - 1, c("white", 6))
        cv.set(cx0 + 3, y0 - 1, c("coolwhite", 5))
        cv.set(cx0, y0 + 1, c("coolwhite", 4))
        cv.set(cx0 + 1, y0 + 1, c("coolwhite", 3))


# =============================================================================
# 1. fs-p2-bd-snowfield-hut.png (64x80) — Snowfield Trapper's Log Cabin
# =============================================================================
def gen_snowfield_hut(ramps) -> Image.Image:
    cv = Canvas(64, 80, ramps)
    c = cv.c

    # --- 1) Foundation Stone Plinth (x=4..51, y=75..79) ---
    for y in range(75, 79):
        for x in range(4, 52):
            if y == 78:
                cv.set(x, y, c("kuro", 0))
                continue
            if x in (4, 51):
                cv.set(x, y, c("pavement", 0))
            elif y == 75:
                cv.set(x, y, c("pavement", 4 if (x % 7 != 0) else 2))
            else:
                joint = ((x + (y % 2) * 3) % 6 == 0)
                if joint:
                    cv.set(x, y, c("pavement", 1))
                else:
                    shade = 3 if x < 28 else 2
                    cv.set(x, y, c("stone", shade + (1 if y == 76 and x % 5 == 1 else 0)))
    # Grounding contact line at y=79
    cv.hline(5, 50, 79, c("kuro", 0))

    # --- 2) Warm Honey-Cedar Horizontal Log Walls + Chinking (y=46..74) ---
    for y in range(46, 75):
        rel = y - 46
        course = rel // 4
        in_log = rel % 4  # 0=top highlight, 1=mid honey, 2=lower curve, 3=chinking groove

        # Main wall span x=4..51
        for x in range(4, 52):
            # Eave shadow band right under overhanging roof (y=46..48)
            if y == 46:
                cv.set(x, y, c("darkwood", 0))
                continue
            if y == 47:
                cv.set(x, y, c("darkwood", 1) if x > 28 else c("wood", 1))
                continue
            if y == 48:
                cv.set(x, y, c("wood", 2) if x < 30 else c("wood", 1))
                continue

            # Right-side gentle ambient falloff
            right_bias = 1 if x > 38 else 0
            grain = h2(x, course, 11)

            if in_log == 0:
                idx = 5 - right_bias if (grain % 5 != 0) else 4 - right_bias
                col = c("cedar", idx)
            elif in_log == 1:
                if grain % 17 == 0:
                    col = c("wood", 3)  # small wood knot
                elif grain % 7 == 0:
                    col = c("floorwood", 3 - right_bias)
                else:
                    col = c("cedar", 4 - right_bias)
            elif in_log == 2:
                col = c("cedar", 2 if right_bias == 0 else 1) if grain % 4 != 0 else c("wood", 3 - right_bias)
            else:
                # Pale mortar chinking line tucked under dark shadow crease
                if (x + course) % 5 == 0:
                    col = c("wood", 1)
                else:
                    col = c("cream", 3 - right_bias if x < 36 else 2)

            if x == 4:
                col = c("wood", 2)
            elif x == 51:
                col = c("darkwood", 1)
            cv.set(x, y, col)

        # Interlocking saddle-notched log ends protruding at x=2..4 & x=51..53
        if y >= 49 and in_log in (0, 1, 2):
            protrude_left = (course % 2 == 0)
            lx0 = 2 if protrude_left else 3
            rx1 = 53 if not protrude_left else 52
            # Left notched end-grain circle
            for lx in range(lx0, 5):
                if lx == lx0 or in_log in (0, 2):
                    cv.set(lx, y, c("wood", 1 if in_log == 2 else 2))
                else:
                    cv.set(lx, y, c("cream", 4) if lx == lx0 + 1 else c("cedar", 4))
            # Right notched end-grain circle
            for rx in range(51, rx1 + 1):
                if rx == rx1 or in_log in (0, 2):
                    cv.set(rx, y, c("darkwood", 1))
                else:
                    cv.set(rx, y, c("cream", 3) if rx == rx1 - 1 else c("cedar", 2))

    # --- 3) Cozy Glowing 4-Pane Cabin Window on Left (x=7..16, y=54..65) ---
    # Drop shadow around frame
    cv.hline(8, 17, 66, c("darkwood", 1))
    cv.vline(17, 55, 65, c("darkwood", 1))
    # Hewn cedar outer frame (x=7..16, y=54..64)
    cv.rect(7, 54, 16, 64, c("wood", 2))
    cv.hline(7, 16, 54, c("cedar", 4))
    cv.vline(7, 54, 64, c("cedar", 3))
    cv.vline(16, 54, 64, c("darkwood", 1))
    # Inner hearth-lit glass (x=8..15, y=55..63)
    for wy in range(55, 64):
        for wx in range(8, 16):
            dist = (wx - 8) + (wy - 55)
            if dist <= 3:
                gcol = c("yellow", 5)
            elif dist <= 6:
                gcol = c("yellow", 4)
            elif dist <= 9:
                gcol = c("orange", 4)
            else:
                gcol = c("orange", 3)
            cv.set(wx, wy, gcol)
    # Dark wood mullions (crossbar at x=11..12? 1px at x=11 & x=12 makes 3px+2px+3px, let's use 1px inner bevel + cross)
    cv.hline(8, 15, 55, c("orange", 2))
    cv.vline(11, 55, 63, c("darkwood", 1))
    cv.vline(12, 55, 63, c("wood", 2))
    cv.hline(8, 15, 59, c("darkwood", 1))
    # Snowy window sill (x=6..17, y=64..65)
    cv.hline(6, 17, 64, c("white", 6))
    cv.set(16, 64, c("coolwhite", 4))
    cv.set(17, 64, c("coolwhite", 3))
    cv.hline(6, 17, 65, c("coolwhite", 3))
    cv.set(7, 65, c("coolwhite", 4))
    cv.set(10, 65, c("white", 5))

    # --- 4) Arched Plank Doorway (x=21..34, y=56..78) ---
    for dy in range(56, 77):
        for dx in range(21, 35):
            # Rounded upper arch corners
            if dy == 56 and dx in (21, 34):
                continue
            if dy == 56 or (dy == 57 and dx in (21, 34)):
                cv.set(dx, dy, c("darkwood", 1))
            elif dy == 57 or dx in (21, 22, 33, 34):
                # Thick hewn cedar arch jambs
                if dx == 21:
                    cv.set(dx, dy, c("wood", 2))
                elif dx == 22:
                    cv.set(dx, dy, c("cedar", 4 if dy < 66 else 3))
                elif dx == 33:
                    cv.set(dx, dy, c("cedar", 2))
                elif dx == 34:
                    cv.set(dx, dy, c("darkwood", 1))
                else:
                    cv.set(dx, dy, c("cedar", 3 if dx < 28 else 2))
            else:
                # Recessed vertical door planks (x=23..32, y=58..76)
                if dy == 58:
                    cv.set(dx, dy, c("darkwood", 0))
                elif dx in (25, 28, 30):
                    # Plank vertical seams
                    cv.set(dx, dy, c("darkwood", 1) if dx != 28 else c("darkwood", 0))
                else:
                    base = 4 if dx < 27 else (3 if dx < 30 else 2)
                    if (dy + dx) % 9 == 0:
                        base = max(1, base - 1)
                    cv.set(dx, dy, c("wood", base))

    # Warm hearth light peeking along threshold bottom (y=76)
    cv.hline(24, 31, 76, c("orange", 2))
    cv.hline(26, 29, 76, c("yellow", 3))

    # Wrought-iron strap hinges (left side) & brass latch ring (right side)
    for hy in (62, 71):
        cv.hline(23, 28, hy, c("steel", 2))
        cv.set(23, hy, c("steel", 4))
        cv.set(26, hy, c("steel", 4))
        cv.set(28, hy, c("steel", 3))
        cv.hline(23, 27, hy + 1, c("darkwood", 0))
    # Brass ring handle at x=30..31, y=66..68
    cv.set(31, 66, c("yellow", 5))
    cv.set(30, 67, c("yellow", 4))
    cv.set(31, 67, c("darkwood", 0))
    cv.set(31, 68, c("orange", 3))

    # Stone doorstep slab (x=20..35, y=77..78)
    cv.hline(20, 35, 77, c("stone", 5))
    cv.set(20, 77, c("stone", 3))
    cv.set(35, 77, c("stone", 2))
    cv.hline(20, 35, 78, c("pavement", 2))
    cv.hline(20, 35, 79, c("kuro", 0))

    # --- 5) Stacked Firewood Lean-To at Lower-Right (x=40..51, y=62..76) ---
    # Slanted wood hood + snow dusting (x=39..52, y=61..64)
    cv.hline(39, 51, 61, c("white", 6))
    cv.hline(39, 52, 62, c("coolwhite", 4))
    cv.set(40, 62, c("white", 5))
    cv.hline(39, 52, 63, c("wood", 3))
    cv.hline(39, 52, 64, c("darkwood", 0))
    # Vertical side posts of firewood rack
    cv.vline(40, 64, 76, c("wood", 2))
    cv.vline(51, 64, 76, c("darkwood", 1))
    # Recessed dark backing behind logs
    cv.rect(41, 65, 50, 76, c("darkwood", 0))
    # Staggered split log end-faces (3x3 / 2x2 pale circular ends)
    log_centers = [
        (42, 66), (45, 66), (48, 66),
        (43, 69), (46, 69), (49, 69),
        (42, 72), (45, 72), (48, 72),
        (41, 75), (44, 75), (47, 75), (49, 75),
    ]
    for lx, ly in log_centers:
        cv.set(lx, ly, c("cream", 5))
        cv.set(lx + 1, ly, c("cream", 4))
        cv.set(lx, ly + 1, c("cedar", 5))
        cv.set(lx + 1, ly + 1, c("cedar", 3))

    # Little snow cushions at ground corners
    for sx, sy in [(3, 77), (4, 77), (5, 77), (6, 78), (3, 78), (4, 78), (50, 77), (51, 77), (52, 78), (51, 78)]:
        cv.set(sx, sy, c("white", 5) if sy == 77 else c("coolwhite", 3))

    # --- 6) Pitched Slate-Brown Shingled Roof + Fluffy Snow Blanket (y=13..45, x=1..54) ---
    for y in range(13, 46):
        # Clipped-gable / half-hip taper from y=13..29, then full eave width x=1..54
        if y < 29:
            inset = (29 - y) * 9 // 16 + 1
        else:
            inset = 0
        x0 = 1 + inset
        x1 = 54 - inset

        course = (y - 13) // 4
        in_shingle = (y - 13) % 4

        for x in range(x0, x1 + 1):
            # Exposed dark slate-brown wood shake shingles underneath
            stagger = (course % 2) * 3
            is_seam = ((x + stagger) % 6 == 0)
            if x in (x0, x1):
                col = c("darkwood", 1)
            elif in_shingle == 3:
                col = c("kuro", 0) if y == 45 else c("darkwood", 1)
            elif is_seam:
                col = c("darkwood", 1)
            else:
                sh_var = h2(x // 6, course, 31) % 3
                lit = 4 if (in_shingle == 2 and x < 34) else (3 if x < 36 else 2)
                col = c("cha", max(1, lit - (1 if sh_var == 0 else 0)))
            cv.set(x, y, col)

        # Overpaint sculpted fluffy snow blanket across roof
        for x in range(x0, x1 + 1):
            # Organic scalloped lower snow boundary (~y=35..42, exposing shingles below)
            wave = (
                37.5
                + 2.6 * math.sin(x * 0.28 + 0.6)
                + 1.5 * math.cos(x * 0.61 - 0.4)
            )
            snow_bot = int(round(wave))
            # Secondary mid-slope drift crease around y=25..27
            mid_crease = int(round(25.5 + 1.4 * math.sin(x * 0.22 + 1.2)))

            if y <= snow_bot:
                if x == x0:
                    scol = c("coolwhite", 2)
                elif x == x1:
                    scol = c("coolwhite", 1)
                elif y <= 15:
                    scol = c("white", 6) if x < 38 else c("coolwhite", 5)
                elif y == snow_bot:
                    scol = c("coolwhite", 1) if x > 32 else c("coolwhite", 2)
                elif y == snow_bot - 1:
                    scol = c("coolwhite", 3) if x < 36 else c("coolwhite", 2)
                elif y == mid_crease:
                    scol = c("coolwhite", 3) if x < 34 else c("coolwhite", 2)
                elif y == mid_crease + 1 and x < 38:
                    scol = c("white", 6)
                else:
                    # Sunlit upper-left snow vs cool ice-blue right slope
                    if x < 26 and y < 28:
                        scol = c("white", 6)
                    elif x < 38:
                        scol = c("coolwhite", 5) if (x + y) % 7 != 0 else c("white", 5)
                    else:
                        scol = c("coolwhite", 4) if y < 26 else c("coolwhite", 3)
                cv.set(x, y, scol)
            elif y == snow_bot + 1 and x0 < x < x1:
                # Crisp drop shadow cast by overhanging snow drift onto brown shingles
                cv.set(x, y, c("darkwood", 0))

    # Small snow tufts resting right on the eave lip (y=43..45) above icicles
    for sx0, sx1 in [(3, 12), (18, 23), (34, 41), (45, 52)]:
        for sx in range(sx0, sx1 + 1):
            cv.set(sx, 44, c("white", 6) if sx < (sx0 + sx1) // 2 else c("coolwhite", 4))
            cv.set(sx, 45, c("coolwhite", 3) if sx in (sx0, sx1) else c("coolwhite", 4))
            if sx0 < sx < sx1 and sx % 2 == 0:
                cv.set(sx, 43, c("white", 5))

    # --- 7) Stone Chimney on Upper-Left Roof (x=9..16, y=9..24) ---
    draw_stone_chimney(cv, 9, 9, 16, 24, snowy=True, warm_stone=True)
    # Snow collar banked against chimney base + cast shadow on roof snow
    cv.hline(8, 17, 24, c("white", 6))
    cv.hline(8, 17, 25, c("coolwhite", 3))
    for sy in range(15, 25):
        cv.set(17, sy, c("coolwhite", 2))
        cv.set(18, sy + 1, c("coolwhite", 3))

    # --- 8) Delicate Glistening Icicles Along Eave (y=46..52) ---
    draw_icicles(cv, 46, [(5, 6), (10, 4), (19, 5), (22, 3), (35, 5), (39, 3), (47, 6), (51, 4)])

    return cv.img


# =============================================================================
# 2. fs-p2-bd-snowfield-s2.png (64x80) — Snowfield Timber-Framed Townhouse
# =============================================================================
def gen_snowfield_s2(ramps) -> Image.Image:
    cv = Canvas(64, 80, ramps)
    c = cv.c

    # --- 1) Lower Blue-Grey Fieldstone Wainscot & Plinth (x=3..52, y=66..79) ---
    for y in range(66, 79):
        course = (y - 66) // 4
        in_row = (y - 66) % 4
        for x in range(3, 53):
            if y == 78:
                cv.set(x, y, c("kawara", 0))
                continue
            if x == 3:
                cv.set(x, y, c("kawara", 1))
            elif x == 52:
                cv.set(x, y, c("kuro", 0))
            elif in_row == 3:
                cv.set(x, y, c("kawara", 1))
            else:
                seam = ((x + course * 4) % 7 == 0)
                if seam:
                    cv.set(x, y, c("kawara", 1))
                else:
                    lit = 4 if (in_row == 0 and x < 34) else (3 if x < 36 else 2)
                    ramp = "kawara" if (x // 7 + course) % 2 == 0 else "pavement"
                    cv.set(x, y, c(ramp, lit))
    cv.hline(4, 51, 79, c("kuro", 0))

    # --- 2) Warm Cream Plaster + Dark Oak Half-Timber Upper Wall (x=3..52, y=46..65) ---
    for y in range(46, 66):
        for x in range(3, 53):
            if y == 46:
                cv.set(x, y, c("ink", 0))
            elif y == 47:
                # Carved oak corbel brackets every 6px under eaves
                cv.set(x, y, c("wood", 3) if (x % 6 in (1, 2)) else c("darkwood", 1))
            elif y == 48:
                cv.set(x, y, c("wood", 2) if x < 32 else c("darkwood", 2))
            else:
                # Warm parchment plaster
                shade = 5 if (x < 28 and y < 58) else (4 if x < 38 else 3)
                if h2(x, y, 53) % 19 == 0:
                    shade = max(3, shade - 1)
                cv.set(x, y, c("cream", shade))

    # Dark oak half-timber frame beams
    # Horizontal girth beam at y=64..65
    cv.hline(3, 52, 64, c("wood", 3))
    cv.hline(3, 52, 65, c("darkwood", 2))
    # Vertical oak posts: corners (3..5, 50..52) and door-flanking posts (19..20, 36..37)
    for px0, px1 in [(3, 5), (19, 20), (36, 37), (50, 52)]:
        for py in range(48, 66):
            for px in range(px0, px1 + 1):
                if px == px0 and px0 < 40:
                    cv.set(px, py, c("wood", 3))
                elif px == px1:
                    cv.set(px, py, c("darkwood", 1))
                else:
                    cv.set(px, py, c("darkwood", 3))
    # Classic diagonal corner braces in plaster panels
    for i in range(6):
        # Left lower brace
        cv.set(5 + i, 59 + i, c("darkwood", 2))
        cv.set(6 + i, 59 + i, c("wood", 2))
        # Right lower brace
        cv.set(50 - i, 59 + i, c("darkwood", 1))
        cv.set(49 - i, 59 + i, c("darkwood", 2))

    # --- 3) Cozy Amber Windows with Dark Teal Shutters (Left x=6..16, Right x=39..49, y=51..62) ---
    for wx0 in (6, 39):
        wx1 = wx0 + 10  # 6..16 and 39..49
        # Oak header & snowy sill
        cv.hline(wx0, wx1, 51, c("darkwood", 2))
        # Dark teal wooden shutters (2px each side: wx0..wx0+1 and wx1-1..wx1)
        for sy in range(52, 61):
            louver = (sy % 2 == 0)
            cv.set(wx0, sy, c("teal", 2 if louver else 1))
            cv.set(wx0 + 1, sy, c("teal", 3 if louver else 1))
            cv.set(wx1 - 1, sy, c("teal", 2 if louver else 0))
            cv.set(wx1, sy, c("teal", 0))
        # Dark oak window jamb & glowing amber glass (wx0+2 .. wx1-2 => 5px wide: e.g. 8..14 = 7px!)
        # Wait: wx0=6, wx1=16 => wx0+2=8, wx1-2=14 (7px wide: 8,9,10 | 11 | 12,13,14!)
        for gy in range(52, 61):
            for gx in range(wx0 + 2, wx1 - 1):
                if gx in (wx0 + 2, wx1 - 2) or gy == 52:
                    cv.set(gx, gy, c("darkwood", 1))
                else:
                    d = (gx - (wx0 + 3)) + (gy - 53)
                    col = c("yellow", 5) if d <= 2 else (c("yellow", 4) if d <= 5 else c("orange", 4))
                    cv.set(gx, gy, col)
        # Cross muntins inside glass (center x = wx0 + 5, y = 56)
        cv.vline(wx0 + 5, 53, 60, c("darkwood", 2))
        cv.hline(wx0 + 3, wx1 - 3, 56, c("darkwood", 2))
        # Snowy window sill (y=61..62)
        cv.hline(wx0, wx1, 61, c("white", 6))
        cv.set(wx1, 61, c("coolwhite", 4))
        cv.hline(wx0, wx1, 62, c("coolwhite", 3))
        cv.hline(wx0 + 1, wx1, 63, c("cream", 2))

    # --- 4) Sturdy Framed Timber Door + Wall Lantern (x=22..35, y=56..78) ---
    # Heavy chamfered oak door frame (x=22..35, y=56..76)
    for dy in range(56, 77):
        for dx in range(22, 36):
            if dy == 56:
                cv.set(dx, dy, c("darkwood", 1))
            elif dy == 57:
                cv.set(dx, dy, c("wood", 4 if dx < 30 else 3))
            elif dx == 22:
                cv.set(dx, dy, c("darkwood", 1))
            elif dx == 23:
                cv.set(dx, dy, c("wood", 4))
            elif dx == 34:
                cv.set(dx, dy, c("wood", 2))
            elif dx == 35:
                cv.set(dx, dy, c("darkwood", 0))
            else:
                # Inner recessed door (x=24..33, y=58..76)
                if 58 <= dy <= 60:
                    # Amber transom fanlight window at top of door!
                    if dx in (27, 30):
                        cv.set(dx, dy, c("darkwood", 2))
                    else:
                        cv.set(dx, dy, c("yellow", 5 if dy == 58 else 4))
                elif dy == 61:
                    cv.set(dx, dy, c("darkwood", 1))
                else:
                    # Twin carved vertical oak panels
                    if dx in (24, 28, 29, 33) or dy in (62, 69, 76):
                        cv.set(dx, dy, c("wood", 3 if dx < 29 else 2))
                    else:
                        # Carved inner panel bevel
                        cv.set(dx, dy, c("cedar", 3 if (dx in (25, 30) or dy in (63, 70)) else 2))

    # Brass door handle at x=32, y=68..69
    cv.set(32, 68, c("yellow", 5))
    cv.set(32, 69, c("orange", 3))

    # Stone townhouse threshold steps (x=21..36, y=77..78)
    cv.hline(21, 36, 77, c("kawara", 5))
    cv.set(21, 77, c("kawara", 3))
    cv.set(36, 77, c("kawara", 2))
    cv.hline(21, 36, 78, c("kawara", 2))
    cv.hline(21, 36, 79, c("kuro", 0))

    # Warm Wrought-Iron Wall Lantern beside door (x=18..21, y=56..62)
    cv.hline(19, 21, 56, c("kuro", 0))
    cv.set(19, 57, c("steel", 2))
    cv.set(20, 57, c("kuro", 1))
    for ly in (58, 59, 60):
        cv.set(18, ly, c("orange", 4))
        cv.set(19, ly, c("yellow", 5))
        cv.set(20, ly, c("yellow", 4) if ly < 60 else c("orange", 3))
    cv.set(19, 61, c("kuro", 0))
    cv.set(18, 57, c("cream", 6))  # warm glow on plaster

    # --- 5) Deep Slate-Blue Tiled Pitched Roof + Windswept Snowdrifts (y=12..45, x=1..54) ---
    for y in range(12, 46):
        # Steeper townhouse gable-hip profile
        if y < 30:
            inset = (30 - y) * 6 // 18 + 1
        else:
            inset = 0
        x0 = 1 + inset
        x1 = 54 - inset

        course = (y - 12) // 4
        in_tile = (y - 12) % 4

        for x in range(x0, x1 + 1):
            stagger = (course % 2) * 2
            seam = ((x + stagger) % 4 == 0)
            if x == x0:
                col = c("tile", 1)
            elif x == x1:
                col = c("navy", 0)
            elif in_tile == 3:
                col = c("navy", 0) if y == 45 else c("tile", 0)
            elif seam:
                col = c("tile", 1)
            else:
                tvar = h2(x // 4, course, 77) % 3
                if in_tile == 2 and x < 36:
                    col = c("tile", 4 - (1 if tvar == 0 else 0))
                else:
                    col = c("tile", (3 if x < 34 else 2) - (1 if tvar == 1 and x >= 34 else 0))
            cv.set(x, y, col)

        # Thick diagonal windswept snowdrifts across top & sides
        for x in range(x0, x1 + 1):
            drift_bot = int(round(
                28.0
                - 0.08 * (x - 10)
                + 3.2 * math.cos(x * 0.21 - 0.5)
                + 1.3 * math.sin(x * 0.55)
            ))
            if y <= drift_bot:
                if x == x0:
                    scol = c("coolwhite", 2)
                elif x == x1:
                    scol = c("coolwhite", 1)
                elif y <= 14:
                    scol = c("white", 6) if x < 40 else c("coolwhite", 5)
                elif y == drift_bot:
                    scol = c("coolwhite", 2) if x < 32 else c("coolwhite", 1)
                elif y == drift_bot - 1:
                    scol = c("coolwhite", 3) if x < 36 else c("coolwhite", 2)
                else:
                    scol = c("white", 6) if (x < 30 and y < 23) else (c("coolwhite", 5) if x < 38 else c("coolwhite", 4))
                cv.set(x, y, scol)
            elif y == drift_bot + 1 and x0 < x < x1:
                cv.set(x, y, c("navy", 0))

    # Lower corner snowdrifts resting on blue-slate eaves
    for sx0, sx1 in [(2, 14), (41, 53)]:
        for sx in range(sx0, sx1 + 1):
            top_y = 41 + (1 if sx in (sx0, sx1, sx0 + 1, sx1 - 1) else 0)
            for sy in range(top_y, 46):
                if sy == top_y:
                    cv.set(sx, sy, c("white", 6) if sx < 30 else c("coolwhite", 5))
                elif sy == 45:
                    cv.set(sx, sy, c("coolwhite", 2))
                else:
                    cv.set(sx, sy, c("coolwhite", 4) if sx < 30 else c("coolwhite", 3))

    # --- 6) Central Peaked Townhouse Attic Gablet / Dormer (x=22..35, y=21..41) ---
    for gy in range(21, 42):
        half = min(6, (gy - 21) * 6 // 9 + 1)
        gx0 = 28 - half
        gx1 = 29 + half
        for gx in range(gx0, gx1 + 1):
            # Snow-covered mini gable roof hood (2px thick along sloped rafters)
            dist_edge = min(gx - gx0, gx1 - gx)
            if gy <= 23 or (gy <= 31 and dist_edge <= 1):
                cv.set(gx, gy, c("white", 6) if gx <= 28 else c("coolwhite", 4))
            elif gy <= 32 and dist_edge == 2:
                cv.set(gx, gy, c("darkwood", 2))
            else:
                # Cream plaster gable face + oak border
                if gx in (gx0, gx1) or gy == 41:
                    cv.set(gx, gy, c("darkwood", 2))
                else:
                    cv.set(gx, gy, c("cream", 5 if gx <= 29 else 4))
    # Tiny glowing diamond/arched attic window inside gablet (x=27..30, y=32..38)
    cv.rect(27, 32, 30, 38, c("darkwood", 1))
    cv.rect(28, 33, 29, 37, c("yellow", 5))
    cv.set(29, 37, c("orange", 4))
    cv.hline(26, 31, 39, c("white", 6))
    cv.hline(26, 31, 40, c("coolwhite", 3))

    # --- 7) Icicles Along Blue-Slate Eaves ---
    draw_icicles(cv, 46, [(4, 5), (9, 4), (13, 3), (43, 4), (47, 6), (51, 3)])

    return cv.img


# =============================================================================
# 3. fs-p2-bd-snowfield-w3.png (64x80) — Snowfield Stone-and-Pine Cottage
# =============================================================================
def gen_snowfield_w3(ramps) -> Image.Image:
    cv = Canvas(64, 80, ramps)
    c = cv.c

    # --- 1) Rugged Cool-Grey Cobblestone & Mortar Walls (x=3..52, y=46..78) ---
    for y in range(46, 79):
        course = (y - 46) // 4
        in_row = (y - 46) % 4
        for x in range(3, 53):
            if y == 78:
                cv.set(x, y, c("kuro", 0))
                continue
            if y == 46:
                cv.set(x, y, c("darkwood", 0))
                continue
            if y in (47, 48):
                # Heavy pine timber wall-plate under eaves
                cv.set(x, y, c("wood", 2 if y == 47 else 3) if x < 34 else c("darkwood", 2))
                continue

            # Sturdy Pine Timber Corner Posts (x=3..6 and x=49..52)
            if 3 <= x <= 6:
                if x == 3:
                    cv.set(x, y, c("wood", 1))
                elif x == 4:
                    cv.set(x, y, c("cedar", 4))
                elif x == 5:
                    cv.set(x, y, c("cedar", 3 if y % 7 != 0 else 2))
                else:
                    cv.set(x, y, c("wood", 2))
                continue
            if 49 <= x <= 52:
                if x == 49:
                    cv.set(x, y, c("cedar", 3))
                elif x in (50, 51):
                    cv.set(x, y, c("cedar", 2) if x == 50 else c("wood", 2))
                else:
                    cv.set(x, y, c("darkwood", 1))
                continue

            # Hand-laid cool-grey cobblestone & mortar courses (x=7..48)
            stagger = (course % 2) * 3
            stone_w = 5 if (course % 3 != 0) else 6
            rx = (x + stagger) % stone_w
            if in_row == 3 or rx == 0:
                # Cool mortar joint
                cv.set(x, y, c("pavement", 1) if (in_row == 3 and rx == 0) else c("concrete", 2 if x < 35 else 1))
            else:
                # Rounded cobble bevel: top-left lit, bottom-right shaded
                s_hash = h2((x + stagger) // stone_w, course, 99) % 3
                ramp = "concrete" if s_hash == 0 else ("ibushi" if s_hash == 1 else "pavement")
                if in_row == 0 and rx in (1, 2) and x < 38:
                    idx = 5 if ramp != "ibushi" else 6
                elif in_row == 2 or rx == stone_w - 1:
                    idx = 2
                else:
                    idx = 4 if x < 32 else 3
                cv.set(x, y, c(ramp, idx))

    # Foundation plinth grounding at y=76..79
    for x in range(3, 53):
        if x not in range(21, 37):
            cv.set(x, 76, c("pavement", 3 if x % 5 != 0 else 1))
            cv.set(x, 77, c("pavement", 2 if x < 32 else 1))
    cv.hline(4, 51, 79, c("kuro", 0))

    # --- 2) Warm Glowing Multipane Cottage Window on Left (x=7..18, y=53..67) ---
    # Dressed stone lintel (x=7..18, y=53..54)
    cv.hline(7, 18, 53, c("concrete", 5))
    cv.hline(7, 18, 54, c("pavement", 2))
    # Pine window frame (x=8..17, y=55..65)
    cv.rect(8, 55, 17, 65, c("wood", 2))
    cv.vline(8, 55, 65, c("cedar", 3))
    # 6-pane warm glowing glass (x=9..16, y=56..64)
    for wy in range(56, 65):
        for wx in range(9, 17):
            d = (wx - 9) + (wy - 56)
            col = c("yellow", 5) if d <= 3 else (c("yellow", 4) if d <= 7 else (c("orange", 4) if d <= 11 else c("rooftile", 4)))
            cv.set(wx, wy, col)
    # Muntins: 2 vertical (x=11, 14? 9,10 | 11 | 12,13 | 14 | 15,16 = 3x2 panes!) & 1 horizontal (y=60)
    cv.vline(11, 56, 64, c("darkwood", 2))
    cv.vline(14, 56, 64, c("darkwood", 2))
    cv.hline(9, 16, 60, c("darkwood", 2))
    # Thick snowy stone sill (x=7..18, y=65..67)
    cv.hline(7, 18, 65, c("white", 6))
    cv.set(18, 65, c("coolwhite", 4))
    cv.hline(7, 18, 66, c("coolwhite", 4))
    cv.set(17, 66, c("coolwhite", 3))
    cv.set(18, 66, c("coolwhite", 2))
    cv.hline(8, 18, 67, c("pavement", 1))

    # --- 3) Heavy Iron-Studded Door (x=22..35, y=56..78) + Festive Pine Wreath Above ---
    # Stone arch voussoir surround + pine inner jamb (x=22..35, y=56..76)
    for dy in range(56, 77):
        for dx in range(22, 36):
            if dy == 56 and dx in (22, 35):
                continue
            if dy in (56, 57) or dx in (22, 23, 34, 35):
                # Alternating dressed stone arch blocks
                arch_joint = ((dx + dy) % 4 == 0)
                if dx == 35:
                    cv.set(dx, dy, c("pavement", 1))
                elif arch_joint:
                    cv.set(dx, dy, c("pavement", 2))
                else:
                    cv.set(dx, dy, c("concrete", 4 if dx < 30 else 3))
            else:
                # Heavy dark-oak door planks (x=24..33, y=58..76)
                if dy == 58:
                    cv.set(dx, dy, c("darkwood", 0))
                elif dx in (26, 29, 31):
                    cv.set(dx, dy, c("darkwood", 1))
                else:
                    cv.set(dx, dy, c("darkwood", 4 if dx < 29 else 3))

    # Metallic iron studs across upper, middle, and lower crossbars + iron ring knocker
    for sy in (60, 66, 72):
        cv.hline(24, 33, sy + 1, c("darkwood", 1))
        for sx in (25, 28, 30, 32):
            cv.set(sx, sy, c("steel", 5 if sx < 30 else 4))
    # Iron ring handle at x=31..32, y=68..69
    cv.set(31, 68, c("steel", 5))
    cv.set(32, 68, c("steel", 4))
    cv.set(31, 69, c("steel", 3))
    cv.set(32, 69, c("darkwood", 0))

    # Stone threshold step (x=21..36, y=77..78)
    cv.hline(21, 36, 77, c("concrete", 5))
    cv.hline(21, 36, 78, c("pavement", 2))
    cv.hline(21, 36, 79, c("kuro", 0))

    # Festive Evergreen Pine Wreath above doorway (x=26..31, y=49..54)
    wreath_ring = [
        (27, 49), (28, 49), (29, 49), (30, 49),
        (26, 50), (27, 50), (30, 50), (31, 50),
        (26, 51), (31, 51),
        (26, 52), (31, 52),
        (26, 53), (27, 53), (30, 53), (31, 53),
        (27, 54), (28, 54), (29, 54), (30, 54),
    ]
    for wx, wy in wreath_ring:
        cv.set(wx, wy, c("foliage", 4 if (wx + wy) % 2 == 0 else 2))
    # Snow glint & red holly berries + ribbon bow
    cv.set(28, 49, c("white", 6))
    cv.set(29, 49, c("coolwhite", 4))
    cv.set(26, 51, c("red", 4))
    cv.set(31, 52, c("red", 3))
    cv.set(28, 54, c("red", 4))
    cv.set(29, 54, c("red", 3))
    cv.set(27, 55, c("red", 3))
    cv.set(30, 55, c("red", 2))

    # Right facade props: Wall Lantern (x=39..41, y=55..60) + Snow-Capped Pine Barrel (x=40..47, y=67..77)
    cv.hline(38, 40, 55, c("kuro", 0))
    cv.set(40, 56, c("steel", 2))
    cv.set(39, 57, c("yellow", 5))
    cv.set(40, 57, c("yellow", 4))
    cv.set(39, 58, c("yellow", 4))
    cv.set(40, 58, c("orange", 4))
    cv.set(40, 59, c("kuro", 0))
    # Barrel at x=40..47, y=67..77
    cv.hline(41, 46, 67, c("white", 6))
    cv.hline(40, 47, 68, c("coolwhite", 4))
    for by in range(69, 78):
        for bx in range(40, 48):
            if bx in (40, 47) and by in (69, 77):
                continue
            if by in (71, 75):
                cv.set(bx, by, c("steel", 3 if bx < 44 else 2))
            elif bx == 40:
                cv.set(bx, by, c("wood", 2))
            elif bx == 47:
                cv.set(bx, by, c("darkwood", 1))
            elif bx == 43:
                cv.set(bx, by, c("wood", 2))
            else:
                cv.set(bx, by, c("cedar", 4 if bx < 44 else 2))

    # --- 4) Warm Rust-Red / Terracotta Shingled Roof + Snow Caps (y=12..45, x=1..54) ---
    for y in range(12, 46):
        if y < 29:
            inset = (29 - y) * 8 // 17 + 1
        else:
            inset = 0
        x0 = 1 + inset
        x1 = 54 - inset

        course = (y - 12) // 4
        in_sh = (y - 12) % 4

        for x in range(x0, x1 + 1):
            stagger = (course % 2) * 3
            seam = ((x + stagger) % 5 == 0)
            if x == x0:
                col = c("cedar", 3)  # Pine bargeboard trim
            elif x == x0 + 1 and y < 32:
                col = c("cedar", 4)
            elif x == x1:
                col = c("maple", 0)
            elif in_sh == 3:
                col = c("maple", 0) if y == 45 else c("brick", 1)
            elif seam:
                col = c("brick", 2)
            else:
                rvar = h2(x // 5, course, 123) % 3
                ramp = "brick" if rvar != 0 else "aka"
                if in_sh == 2 and x < 36:
                    col = c(ramp, 5)
                else:
                    col = c(ramp, 4 if x < 34 else 3)
            cv.set(x, y, col)

        # Heavy bright snow cap on ridge (y=12..23) + drifted snow patches
        for x in range(x0, x1 + 1):
            ridge_snow = int(round(21.5 + 2.4 * math.sin(x * 0.25 + 0.3) + 1.1 * math.cos(x * 0.58)))
            if y <= ridge_snow:
                if x == x0:
                    scol = c("coolwhite", 3)
                elif x == x1:
                    scol = c("coolwhite", 2)
                elif y <= 14:
                    scol = c("white", 6) if x < 38 else c("coolwhite", 5)
                elif y == ridge_snow:
                    scol = c("coolwhite", 2)
                elif y == ridge_snow - 1:
                    scol = c("coolwhite", 4) if x < 36 else c("coolwhite", 3)
                else:
                    scol = c("white", 6) if x < 32 else c("coolwhite", 5)
                cv.set(x, y, scol)
            elif y == ridge_snow + 1 and x0 < x < x1:
                cv.set(x, y, c("maple", 1))

    # Snow drifts along lower rust-red eaves (y=41..45)
    for sx0, sx1 in [(2, 10), (21, 33), (38, 53)]:
        for sx in range(sx0, sx1 + 1):
            ty = 42 if sx not in (sx0, sx1) else 43
            if (sx % 4 == 1) and sx0 + 1 < sx < sx1 - 1:
                ty = 41
            for sy in range(ty, 46):
                if sy == ty:
                    cv.set(sx, sy, c("white", 6) if sx < 36 else c("coolwhite", 5))
                elif sy == 45:
                    cv.set(sx, sy, c("coolwhite", 2))
                else:
                    cv.set(sx, sy, c("coolwhite", 4 if sx < 36 else 3))

    # --- 5) Left Roof Dormer / Gable Trim (x=8..20, y=24..41) ---
    for dy in range(24, 42):
        half = min(6, (dy - 24) * 6 // 8 + 1)
        dx0 = 14 - half
        dx1 = 14 + half
        for dx in range(dx0, dx1 + 1):
            edge_d = min(dx - dx0, dx1 - dx)
            if dy <= 26 or (dy <= 33 and edge_d <= 1):
                cv.set(dx, dy, c("white", 6) if dx <= 14 else c("coolwhite", 4))
            elif dy <= 34 and edge_d == 2:
                cv.set(dx, dy, c("cedar", 3 if dx <= 14 else 2))
            else:
                if dx in (dx0, dx1) or dy == 41:
                    cv.set(dx, dy, c("wood", 2))
                else:
                    cv.set(dx, dy, c("pavement", 3))
    # Glowing dormer window (x=12..16, y=33..39)
    cv.rect(12, 33, 16, 39, c("darkwood", 1))
    cv.rect(13, 34, 15, 38, c("yellow", 5))
    cv.set(14, 36, c("darkwood", 2))
    cv.set(15, 38, c("orange", 4))
    cv.hline(11, 17, 40, c("white", 6))

    # --- 6) Stone Chimney on Right-Top Roof (x=40..47, y=9..24) ---
    draw_stone_chimney(cv, 40, 9, 47, 24, snowy=True, warm_stone=False)
    cv.hline(39, 48, 24, c("white", 6))
    cv.hline(39, 48, 25, c("coolwhite", 3))

    # --- 7) Icicles ---
    draw_icicles(cv, 46, [(4, 5), (23, 4), (31, 3), (41, 5), (49, 4)])

    return cv.img


# =============================================================================
# 4. fs-p2-bd-swamp-stilt-pierhut.png (64x80) — Swamp / Riverside Stilt Pier Hut
# =============================================================================
def gen_swamp_pierhut(ramps) -> Image.Image:
    cv = Canvas(64, 80, ramps)
    c = cv.c

    # --- 1) Damp Moss-Stained Timber Sill & Stilt Pier Foundation (x=2..53, y=71..79) ---
    # Deep shadowy under-pier gap behind stilts & cross-braces (x=5..50, y=74..78)
    for y in range(74, 79):
        for x in range(5, 51):
            cv.set(x, y, c("ink", 0) if y in (74, 78) else c("tarmac", 0))
    # Diagonal under-pier timber X-bracing inside left & right bays
    for i in range(5):
        cv.set(9 + i, 74 + i, c("darkwood", 3))
        cv.set(14 - i, 74 + i, c("darkwood", 2))
        cv.set(40 + i, 74 + i, c("darkwood", 3))
        cv.set(45 - i, 74 + i, c("darkwood", 2))

    # Heavy horizontal pier sill girder (x=2..53, y=71..73)
    for y in range(71, 74):
        for x in range(2, 54):
            if x in (2, 53):
                cv.set(x, y, c("darkwood", 1))
            elif y == 71:
                # Damp moss & weathered driftwood top edge
                m = h2(x, 71, 201) % 6
                cv.set(x, y, c("moss", 2) if m == 0 else (c("moss", 3) if m == 1 else c("wood", 3 if x < 34 else 2)))
            elif y == 72:
                m = h2(x, 72, 202) % 5
                cv.set(x, y, c("moss", 1) if m == 0 else c("darkwood", 4 if x < 34 else 3))
            else:
                cv.set(x, y, c("darkwood", 1))
    # Iron girder bolts over stilt heads
    for bx in (6, 18, 37, 49):
        cv.set(bx, 72, c("steel", 3))

    # 4 Thick Damp Stilt Pilings (x=4..8, x=16..19, x=36..39, x=47..51, y=74..79)
    for sx0, sx1 in [(4, 8), (16, 19), (36, 39), (47, 51)]:
        for sy in range(74, 80):
            for sx in range(sx0, sx1 + 1):
                if sy == 79:
                    cv.set(sx, sy, c("ink", 0))
                elif sy == 74:
                    # Hemp rope lashing collar around stilt top
                    cv.set(sx, sy, c("straw", 3 if sx < (sx0 + sx1) // 2 + 1 else 1))
                elif sx == sx0:
                    cv.set(sx, sy, c("darkwood", 2))
                elif sx == sx1:
                    cv.set(sx, sy, c("ink", 0))
                elif sy >= 77:
                    # Algae / damp marsh moss waterline stain
                    cv.set(sx, sy, c("moss", 2 if (sx + sy) % 2 == 0 else 1))
                else:
                    cv.set(sx, sy, c("wood", 2 if sx == sx0 + 1 else 1))

    # --- 2) Weathered Driftwood & Sun-Bleached Cedar Walls (x=3..52, y=46..70) ---
    for y in range(46, 71):
        plank = (y - 46) // 3
        in_p = (y - 46) % 3
        for x in range(3, 53):
            if y == 46:
                cv.set(x, y, c("darkwood", 0))
                continue
            if y == 47:
                cv.set(x, y, c("darkwood", 1) if x > 28 else c("soil", 1))
                continue

            # Vertical dock-timber framing posts: corners (3..5, 50..52) & door jamb posts (19..20, 35..36)
            if x in (3, 4, 5, 19, 20, 35, 36, 50, 51, 52):
                if x in (3, 19, 35, 50):
                    cv.set(x, y, c("soil", 3) if y < 67 else c("moss", 2))
                elif x in (5, 20, 36, 52):
                    cv.set(x, y, c("darkwood", 1))
                else:
                    cv.set(x, y, c("wood", 2) if y < 66 else c("moss", 1))
                continue

            # Horizontal weathered driftwood & sun-bleached cedar shiplap planks
            if in_p == 2:
                cv.set(x, y, c("soil", 0) if y < 68 else c("moss", 0))
            else:
                butt_joint = ((x + plank * 7) % 13 == 0)
                if butt_joint:
                    cv.set(x, y, c("soil", 1))
                elif y >= 67 and h2(x, y, 303) % 3 == 0:
                    # Damp marsh moss creeping up lower planks
                    cv.set(x, y, c("moss", 2 if in_p == 0 else 1))
                else:
                    wvar = h2(x // 4, plank, 305) % 3
                    ramp = "earth" if wvar == 0 else ("soil" if wvar == 1 else "flagstone")
                    lit = (4 if in_p == 0 else 3) if x < 34 else (3 if in_p == 0 else 2)
                    cv.set(x, y, c(ramp, lit))

    # --- 3) Shuttered Small Window on Left with Dim Warm Lantern Glow (x=8..17, y=52..63) ---
    # Weathered driftwood frame
    cv.hline(8, 17, 52, c("wood", 2))
    cv.hline(8, 17, 62, c("earth", 3))
    cv.hline(8, 17, 63, c("darkwood", 1))
    # Left & right weathered olive-wood shutters (x=8..9 and x=16..17, y=53..61)
    for sy in range(53, 62):
        slat = (sy % 2 == 0)
        cv.set(8, sy, c("moss", 2 if slat else 1))
        cv.set(9, sy, c("flagstone", 2 if slat else 1))
        cv.set(16, sy, c("moss", 1 if slat else 0))
        cv.set(17, sy, c("darkwood", 1))
    # Recessed dim warm oil-lantern window glow (x=10..15, y=53..61)
    for wy in range(53, 62):
        for wx in range(10, 16):
            dist = abs(wx - 12.5) + abs(wy - 57.5)
            if dist < 1.8:
                gcol = c("yellow", 4)
            elif dist < 3.2:
                gcol = c("orange", 4)
            elif dist < 4.6:
                gcol = c("orange", 2)
            else:
                gcol = c("rooftile", 2)
            cv.set(wx, wy, gcol)
    # Rustic wooden crossbars inside window
    cv.vline(12, 53, 61, c("darkwood", 1))
    cv.hline(10, 15, 57, c("darkwood", 1))
    # Tiny moss tuft on window sill
    cv.set(9, 62, c("moss", 3))
    cv.set(10, 62, c("moss", 2))

    # --- 4) Rustic Plank Door + Pier Landing Steps (x=21..34, y=56..78) ---
    # Door lintel & frame (x=21..34, y=56..71)
    cv.hline(21, 34, 56, c("darkwood", 1))
    cv.hline(21, 34, 57, c("earth", 3))
    for dy in range(58, 72):
        for dx in range(21, 35):
            if dx == 21:
                cv.set(dx, dy, c("wood", 2))
            elif dx == 22:
                cv.set(dx, dy, c("earth", 3))
            elif dx == 33:
                cv.set(dx, dy, c("soil", 2))
            elif dx == 34:
                cv.set(dx, dy, c("darkwood", 0))
            else:
                # Vertical driftwood door planks (x=23..32)
                if dx in (25, 28, 30):
                    cv.set(dx, dy, c("darkwood", 1))
                elif dy in (60, 68):
                    # Horizontal Z-batten ledges
                    cv.set(dx, dy, c("wood", 4 if dx < 29 else 3))
                elif abs((dx - 23) - (dy - 61)) <= 1 and 61 <= dy <= 67:
                    # Diagonal wooden brace
                    cv.set(dx, dy, c("wood", 3))
                else:
                    cv.set(dx, dy, c("cedar", 2 if dx < 28 else 1) if (dx + dy) % 5 != 0 else c("earth", 2))
    # Rusty iron latch at x=31, y=64..65
    cv.set(31, 64, c("brick", 4))
    cv.set(31, 65, c("darkwood", 0))

    # Cantilevered boardwalk landing & 2 dock steps bridging door down to y=78 (x=20..35, y=72..78)
    # Upper boardwalk plank (y=72..74)
    cv.hline(20, 35, 72, c("earth", 4))
    cv.set(21, 72, c("moss", 3))
    cv.set(34, 72, c("moss", 2))
    cv.hline(20, 35, 73, c("wood", 3))
    cv.hline(20, 35, 74, c("darkwood", 1))
    # Lower dock step (x=21..34, y=75..78)
    cv.hline(21, 34, 75, c("earth", 3))
    cv.set(22, 75, c("moss", 2))
    cv.hline(21, 34, 76, c("wood", 2))
    cv.hline(21, 34, 77, c("darkwood", 1))
    cv.hline(21, 34, 78, c("ink", 0))

    # --- 5) Coiled Mooring Rope Hanging on Right Wall (x=39..47, y=52..65) ---
    # Iron wall cleat (x=42..44, y=52..53)
    cv.hline(42, 44, 52, c("steel", 3))
    cv.set(43, 53, c("darkwood", 0))
    # Coiled hemp rope loop (oval ring x=39..47, y=53..62)
    for ry in range(53, 63):
        for rx in range(39, 48):
            dist = math.hypot((rx - 43.0) / 3.8, (ry - 57.5) / 4.2)
            if 0.48 <= dist <= 1.05:
                twist = (rx + ry) % 3
                if dist > 0.92 or ry >= 61:
                    cv.set(rx, ry, c("straw", 1) if ry >= 61 else c("straw", 2))
                elif twist == 0:
                    cv.set(rx, ry, c("straw", 2))
                else:
                    cv.set(rx, ry, c("straw", 4 if rx <= 43 and ry <= 58 else 3))
            elif dist < 0.48:
                cv.set(rx, ry, c("darkwood", 1))
    # Hanging frayed rope tail (x=45..46, y=61..65)
    cv.vline(45, 61, 64, c("straw", 3))
    cv.vline(46, 62, 65, c("straw", 1))
    cv.set(44, 65, c("straw", 4))

    # --- 6) Layered Ochre-Brown Thatched / Cedar-Shake Hipped Roof + Moss Tufts (y=13..45, x=1..54) ---
    # Ridge pole strapped with hemp ties (x=10..45, y=13..16)
    for x in range(10, 46):
        tie = (x in (14, 15, 22, 23, 31, 32, 40, 41))
        cv.set(x, 13, c("straw", 4) if tie else c("wood", 2))
        cv.set(x, 14, c("straw", 5 if x < 34 else 3) if tie else c("cedar", 4 if x < 34 else 3))
        cv.set(x, 15, c("straw", 2) if tie else c("wood", 3 if x < 34 else 2))
        cv.set(x, 16, c("darkwood", 1))

    # 5 Layered ragged thatch / shake tiers (y=17..45)
    tier_edges = [22, 28, 34, 40, 45]
    for y in range(17, 46):
        if y < 31:
            inset = (31 - y) * 9 // 15 + 1
        else:
            inset = 0
        x0 = 1 + inset
        x1 = 54 - inset

        # Determine which tier we're in
        tier_idx = 0
        for ti, te in enumerate(tier_edges):
            if y <= te:
                tier_idx = ti
                break
        tier_bot = tier_edges[tier_idx]
        ragged_drop = (h2(0, tier_idx, 401) % 2)  # unused scalar, compute per-x below

        for x in range(x0, x1 + 1):
            rx_jag = h2(x, tier_idx, 409) % 2
            is_tier_lip = (y == tier_bot - rx_jag)
            is_tier_shadow = (y == tier_bot and rx_jag == 1) or (y == 45 and rx_jag == 1)

            if x == x0:
                col = c("soil", 1)
            elif x == x1:
                col = c("darkwood", 1)
            elif is_tier_shadow:
                col = c("darkwood", 1) if y == 45 else c("soil", 0)
            elif is_tier_lip:
                col = c("straw", 4 if x < 34 else 3)
            else:
                # Vertical thatch reed / cedar shake fiber streaks
                streak = h2(x, tier_idx * 7 + (y // 2), 419) % 6
                right_dim = 1 if x > 35 else 0
                if streak == 0:
                    col = c("soil", max(1, 2 - right_dim))
                elif streak in (1, 2):
                    col = c("straw", max(1, 3 - right_dim))
                elif streak in (3, 4):
                    col = c("earth", max(1, 3 - right_dim))
                else:
                    col = c("cedar", max(1, 3 - right_dim))
            cv.set(x, y, col)

    # Hip rafter ribs for crisp 3/4 hipped structure
    for y in range(17, 44):
        lx = 10 - (y - 17) * 8 // 26
        rx = 45 + (y - 17) * 8 // 26
        cv.set(lx, y, c("straw", 3))
        cv.set(lx + 1, y, c("soil", 1))
        cv.set(rx, y, c("soil", 1))
        cv.set(rx - 1, y, c("earth", 2))

    # Damp Olive & Marsh-Green Moss Tufts clinging along eaves & shaded slopes
    moss_patches = [
        (5, 42, 4), (13, 43, 5), (24, 41, 4), (33, 43, 5), (43, 42, 6),
        (36, 33, 4), (44, 34, 4), (17, 27, 3), (39, 27, 4),
    ]
    for mx, my, mw in moss_patches:
        for dx in range(mw):
            px = mx + dx
            cv.set(px, my, c("moss", 4 if dx < mw // 2 else 3))
            cv.set(px, my + 1, c("moss", 2 if dx % 2 == 0 else 3))
            if 0 < dx < mw - 1:
                cv.set(px, my - 1, c("foliage", 3 if dx % 2 == 0 else 2))
            if my + 2 <= 45 and dx % 2 == 1:
                cv.set(px, my + 2, c("moss", 1))

    return cv.img


# =============================================================================
# Programmatic Verification & Entry Point
# =============================================================================
def verify_sprite(path: Path, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> dict:
    im = Image.open(path)
    assert im.mode == "RGBA", f"{path.name}: expected RGBA, got {im.mode}"
    assert im.size == expected_size, f"{path.name}: expected {expected_size}, got {im.size}"

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    return {
        "file": path.name,
        "path": str(path),
        "size": f"{im.size[0]}x{im.size[1]}",
        "bbox": im.getbbox(),
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()

    specs = [
        ("fs-p2-bd-snowfield-hut.png", (64, 80), gen_snowfield_hut),
        ("fs-p2-bd-snowfield-s2.png", (64, 80), gen_snowfield_s2),
        ("fs-p2-bd-snowfield-w3.png", (64, 80), gen_snowfield_w3),
        ("fs-p2-bd-swamp-stilt-pierhut.png", (64, 80), gen_swamp_pierhut),
    ]

    print("=" * 98)
    print(f"{'Sprite File':36s} | {'Size':5s} | {'BBox':16s} | {'Opaque':6s} | {'PV':2s} | {'AV':2s} | {'PB':2s}")
    print("-" * 98)

    all_ok = True
    for filename, expected_size, builder in specs:
        img = builder(ramps)
        out_path = OUT_DIR / filename
        img.save(out_path, "PNG")
        res = verify_sprite(out_path, expected_size, allowed_rgb)
        print(
            f"{res['file']:36s} | {res['size']:5s} | {str(res['bbox']):16s} | "
            f"{res['opaque_pixels']:6d} | {res['palette_violations']:2d} | "
            f"{res['alpha_violations']:2d} | {res['pure_black']:2d}"
        )
        if res["palette_violations"] != 0 or res["alpha_violations"] != 0 or res["pure_black"] != 0:
            all_ok = False

    print("=" * 98)
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
