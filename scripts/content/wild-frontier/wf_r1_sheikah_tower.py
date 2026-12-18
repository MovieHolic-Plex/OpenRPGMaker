#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 6:
Sheikah Tower Stackable Modules, Guardian Wreck Variants & Blue Flame Braziers (7 Hero Assets).

Crafts 7 iconic 3/4 top-down sprites locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255, rich 28–50 colors):
  1. sheikah-tower-base.png       (64x48, 4x3)
  2. sheikah-tower-shaft.png      (48x48, 3x3)
  3. sheikah-tower-top.png        (64x48, 4x3)
  4. guardian-turret-wreck.png    (32x32, 2x2)
  5. guardian-buried-head.png     (32x32, 2x2)
  6. blue-flame-brazier-lit.png   (16x32, 1x2)
  7. blue-flame-brazier-unlit.png (16x32, 1x2)

Also renders a 4x zoomed Visual QA sheet (`r1_b6_sheikah_tower_4x.png`) showing both
the assembled full-height Sheikah Tower (base + shaft + top, plus 2x shaft stack)
and all 7 individual pieces beside a 24x32 RPG character from `FantasyPeople1.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "sheikah"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r1_b6_sheikah_tower_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]


def hex_to_rgba(h: str) -> RGBA:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_ramps() -> Ramps:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {k: [hex_to_rgba(c) for c in v] for k, v in raw.items()}


def hash2d(x: int, y: int, seed: int = 17) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n & 0x7FFFFFFF) % 97


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, c: RGBA | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        im.putdata([c for row in self.px for c in row])
        return im


def draw_moss_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    ramps: Ramps,
    size: int = 2,
    lush: bool = True,
) -> None:
    """Hand-clustered 2-5px organic moss cushion with NW highlight & dark underside."""
    moss = ramps["moss"]
    fol = ramps["foliage"]
    if size == 1:
        pts = [
            (0, 0, fol[4] if lush else moss[4]),
            (1, 0, fol[3] if lush else moss[2]),
            (0, 1, fol[1] if lush else moss[1]),
        ]
    elif size == 2:
        pts = [
            (-1, -1, fol[5] if lush else moss[4]),
            (0, -1, fol[4] if lush else moss[3]),
            (-1, 0, fol[5] if lush else moss[4]),
            (0, 0, fol[4] if lush else moss[3]),
            (1, 0, fol[3] if lush else moss[2]),
            (-1, 1, fol[2] if lush else moss[2]),
            (0, 1, fol[1] if lush else moss[1]),
            (1, 1, fol[0] if lush else moss[0]),
        ]
    else:
        pts = [
            (-1, -1, fol[6] if lush else moss[5]),
            (0, -1, fol[5] if lush else moss[4]),
            (1, -1, fol[3] if lush else moss[3]),
            (-2, 0, fol[4] if lush else moss[3]),
            (-1, 0, fol[5] if lush else moss[4]),
            (0, 0, fol[4] if lush else moss[3]),
            (1, 0, fol[3] if lush else moss[2]),
            (2, 0, fol[2] if lush else moss[2]),
            (-2, 1, fol[2] if lush else moss[1]),
            (-1, 1, fol[2] if lush else moss[2]),
            (0, 1, fol[1] if lush else moss[1]),
            (1, 1, fol[1] if lush else moss[0]),
            (2, 1, fol[0] if lush else moss[0]),
            (0, 2, fol[0] if lush else moss[0]),
        ]
    for dx, dy, col in pts:
        if cv.get(cx + dx, cy + dy)[3] == 255:
            cv.set(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# Shared Periodic Sheikah Tower Shaft Cross-Section (24px vertical period)
# Guarantees 0-pixel-seam stacking across:
#   top (y=44..47) -> shaft (y=0..47) [x1, x2, x3...] -> base (y=0..4)
# ---------------------------------------------------------------------------
def shaft_cyl_drop(dx: float) -> int:
    """3/4 cylindrical foreshortening drop (0px at outer edges, +2px at front center)."""
    u = min(1.0, abs(dx) / 14.5)
    return int(round(2.1 * math.sqrt(max(0.0, 1.0 - u * u))))


def paint_tower_shaft_row(
    cv: Canvas,
    cx: float,
    y: int,
    global_y_mod24: int,
    ramps: Ramps,
) -> None:
    """Render one horizontal scanline `y` of the 3/4 cylindrical Sheikah lattice shaft."""
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    teal = ramps["teal"]
    glass = ramps["glass"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    tile = ramps["tile"]
    asph = ramps["asphalt"]
    ink = ramps["ink"]
    moss = ramps["moss"]
    fol = ramps["foliage"]

    x_min = max(0, int(math.floor(cx - 18.5)))
    x_max = min(cv.w - 1, int(math.ceil(cx + 18.5)))

    for x in range(x_min, x_max + 1):
        dx = x - cx
        adx = abs(dx)
        drop = shaft_cyl_drop(dx)
        # 3/4 curve-compensated periodic vertical coordinate in [0..23]
        yp = (global_y_mod24 - drop) % 24

        # --- 1. Protruding Side Climbing Hold Brackets (|dx| in 14.5 .. 17.6) ---
        is_main_lug = yp in (22, 23, 0, 1, 2)
        is_mid_lug = yp in (10, 11, 12, 13, 14)
        lug_outer = 17.6 if is_main_lug else (16.6 if is_mid_lug else 14.5)
        if adx > lug_outer:
            continue

        if adx > 14.5:
            is_left = dx < 0
            is_top_lip = (yp == 22) or (yp == 10)
            is_bot_lip = (yp == 2) or (yp == 14)
            is_outer_tip = adx >= lug_outer - 1.0
            if is_outer_tip or is_bot_lip:
                col = kuro[1] if (is_left and not is_bot_lip) else kuro[0]
            elif is_main_lug and yp in (23, 0) and 15.2 <= adx <= 16.2:
                # Glowing cyan climbing-rung rune pip
                col = glass[6] if is_left else teal[3]
            elif is_top_lip:
                col = cream[4] if is_left else straw[3]
            else:
                if is_left:
                    col = ibushi[4] if yp in (23, 11) else pave[2]
                else:
                    col = pave[2] if yp in (23, 11) else kuro[1]
            cv.set(x, y, col)
            continue

        # --- 2. Recessed Cylindrical Dark Basalt Core + 3 Vertical Cyan Energy Conduits ---
        # Base dark cylindrical stone interior
        h_core = hash2d(int(dx + 24) // 2, yp // 3, 41)
        if dx < -4.0:
            core_col = asph[2] if h_core > 45 else kuro[2]
        elif dx < 3.5:
            core_col = kuro[1] if h_core > 35 else asph[0]
        else:
            core_col = ink[0] if h_core > 50 else kuro[0]

        if yp in (6, 18):
            core_col = tile[0] if abs(dx) < 8.0 else kuro[0]

        # Central main vertical glowing cyan conduit (dx ~ 0)
        is_pulse = yp in (5, 6, 7, 17, 18, 19)
        if adx <= 0.6:
            core_col = coolw[5] if is_pulse else glass[6]
        elif adx <= 1.6:
            core_col = glass[5] if is_pulse else teal[4]
        elif adx <= 2.6:
            core_col = teal[2] if is_pulse else glass[2]
        elif adx <= 3.4:
            core_col = tile[1] if dx < 0 else teal[0]

        # Twin flanking vertical glowing cyan conduits (dx ~ -5.8 and +5.8)
        df = abs(adx - 5.8)
        is_side_pulse = yp in (1, 2, 13, 14)
        if df <= 0.55:
            core_col = glass[6] if (dx < 0 or is_side_pulse) else glass[5]
        elif df <= 1.35:
            core_col = teal[3] if dx < 0 else blue[3]
        elif df <= 2.05 and adx > 3.6:
            core_col = glass[1] if dx < 0 else blue[1]

        col = core_col

        # --- 3. Outer 3/4 Octagonal Basalt Corner Piers & Bronze Ribs (10.6 <= |dx| <= 14.5) ---
        if adx >= 10.6:
            is_left = dx < 0
            if adx >= 13.6:
                col = pave[1] if is_left else kuro[0]
            elif adx >= 11.7:
                if yp in (6, 18):
                    col = kuro[1] if is_left else kuro[0]
                elif is_left:
                    col = conc[4] if adx < 12.7 else ibushi[3]
                else:
                    col = pave[2] if adx < 12.6 else kuro[1]
            else:
                # Vertical ancient bronze framing rib
                if is_left:
                    col = cream[4] if yp in (23, 0, 11, 12) else straw[3]
                else:
                    col = straw[2] if yp in (23, 0, 11, 12) else flag[1]

        # --- 4. 3/4 Curved Horizontal Collar Rings (at yp in {23,0,1} and mid-tie {11,12,13}) ---
        if yp in (23, 0, 1) and adx < 13.7:
            if yp == 23:
                col = cream[4] if dx < -3 else (straw[3] if dx < 4 else flag[2])
            elif yp == 0:
                if abs(adx - 5.8) <= 0.9 or adx <= 1.2:
                    # Cyan rune slits set into the main bronze collar ring
                    col = coolw[5] if adx <= 0.7 else glass[5]
                else:
                    col = ibushi[4] if dx < -3 else (pave[3] if dx < 4 else kuro[2])
            else:  # yp == 1
                col = kuro[1] if dx < -2 else kuro[0]

        elif yp in (11, 12, 13) and adx < 13.7:
            # Mid-bay slender bronze & basalt tie ring
            if yp == 11:
                col = straw[4] if dx < -2 else (straw[2] if dx < 4 else flag[1])
            elif yp == 12:
                if 4.6 <= adx <= 6.8:
                    # Open aperture bridge letting flanking cyan glow peek or glint
                    col = glass[5] if abs(adx - 5.8) <= 0.6 else pave[2]
                else:
                    col = pave[3] if dx < -2 else (pave[2] if dx < 4 else kuro[1])
            else:
                col = kuro[0]

        # --- 5. Foreground Interlocking Geometric Diamond Climbing Lattice (|dx| < 10.8) ---
        if adx < 10.8 and yp not in (23, 0, 1):
            # u goes 0.0 at yp=0 -> 1.0 at yp=12 -> 0.0 at yp=24
            u = (yp / 12.0) if yp <= 12 else ((24.0 - yp) / 12.0)
            # Family A: outer piers (|dx|=10.6 at yp=0) -> center (dx=0 at yp=12)
            target_a = 10.6 * (1.0 - u)
            # Family B: center (dx=0 at yp=0) -> outer piers (|dx|=10.6 at yp=12)
            target_b = 10.6 * u

            da = abs(adx - target_a)
            db = abs(adx - target_b)
            d_strut = min(da, db)

            if d_strut <= 1.38:
                # Signed normal offset for 3/4 NW lighting on diagonal stone/bronze bar
                on_a = da <= db
                target = target_a if on_a else target_b
                side_off = adx - target
                # NW bevel highlight on upper-left edge of strut
                if d_strut >= 1.02:
                    col = kuro[1] if (dx < 0 and side_off < 0) else kuro[0]
                elif (dx < 0 and side_off < -0.15) or (dx >= 0 and side_off < -0.25):
                    col = cream[4] if dx < 2 else straw[3]
                elif abs(side_off) <= 0.45:
                    col = conc[3] if dx < -1 else (pave[2] if dx < 4 else kuro[2])
                else:
                    col = straw[2] if dx < 0 else kuro[1]

            # Embossed bronze & cyan medallion at central diamond crossing (dx~0, yp~12)
            d_med = math.hypot(dx, yp - 12.0)
            if d_med <= 2.6:
                if d_med <= 0.9:
                    col = coolw[5]
                elif d_med <= 1.6:
                    col = teal[4]
                elif d_med <= 2.2:
                    col = cream[4] if (dx + (yp - 12)) < 0 else straw[2]
                else:
                    col = kuro[0]

            # Secondary mini rune clasp where Family A & B cross (|dx|~5.3, yp~6 or 18)
            for cy_cross in (6.0, 18.0):
                d_clasp = math.hypot(adx - 5.3, yp - cy_cross)
                if d_clasp <= 1.65:
                    if d_clasp <= 0.75:
                        col = glass[6] if dx < 0 else teal[4]
                    else:
                        col = cream[3] if dx < 0 else straw[2]

        # Periodic subtle weathered moss fleck tucked on left pier ledge (yp in 20..22)
        if -13.3 <= dx <= -11.6 and yp in (21, 22):
            if yp == 21 and dx <= -12.2:
                col = fol[4] if dx < -12.8 else moss[3]
            elif yp == 22:
                col = moss[2] if dx < -12.5 else fol[1]

        cv.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. sheikah-tower-base.png — 64x48 (4x3 tiles)
# Massive stepped octagonal dark-basalt foundation erupting from cracked highland rock
# ---------------------------------------------------------------------------
def build_sheikah_tower_base(ramps: Ramps) -> Image.Image:
    cv = Canvas(64, 48)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    stone = ramps["stone"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    soil = ramps["soil"]
    teal = ramps["teal"]
    glass = ramps["glass"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    cx = 31.5

    # --- Step 1: Grounded SE Cast Shadow ---
    for y in range(25, 48):
        for x in range(1, 63):
            dx = (x - 33.8) / 29.2
            dy = (y - 37.0) / 10.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.76 else ink[0])

    # --- Step 2: Jagged Cracked Highland Bedrock & Upturned Earth Strata ---
    # Bold angular rock wedges erupting radially outward from beneath the tower plinth
    rock_shards = [
        # (tip_x, tip_y, base_x, base_y, half_w, tilt_light)
        (2.0, 31.0, 14.0, 35.0, 5.2, 0.45),
        (5.5, 41.5, 18.0, 38.0, 5.8, 0.28),
        (17.5, 46.5, 23.5, 39.5, 6.0, 0.10),
        (33.5, 47.0, 32.5, 40.5, 6.2, -0.12),
        (49.5, 45.0, 41.5, 38.8, 5.8, -0.32),
        (60.5, 37.0, 48.0, 35.0, 5.4, -0.45),
        (57.5, 27.5, 46.0, 31.0, 4.4, -0.25),
        (6.5, 24.5, 17.5, 29.5, 4.4, 0.50),
    ]
    # Highland churned earth apron first
    for y in range(26, 47):
        for x in range(2, 62):
            dx = (x - cx) / 28.4
            dy = (y - 35.6) / 10.6
            r = math.hypot(dx, dy)
            jag = 0.08 * math.sin(math.atan2(dy, dx) * 7.0 + 0.6)
            if r <= 0.96 + jag:
                h = hash2d(x // 2, y // 2, 73)
                if r > 0.89 + jag:
                    col = soil[0] if dy > 0 else soil[1]
                elif dx + dy < -0.25:
                    col = soil[3] if h > 42 else soil[2]
                elif dx + dy < 0.30:
                    col = soil[2] if h > 45 else soil[1]
                else:
                    col = soil[1] if h > 40 else soil[0]
                cv.set(x, y, col)

    # Sculpt crisp tilted jagged highland rock slabs bursting outward
    for tx, ty, bx, by, hw, l_bias in rock_shards:
        vx, vy = tx - bx, ty - by
        vlen = max(1.0, math.hypot(vx, vy))
        ux, uy = vx / vlen, vy / vlen
        nx, ny = -uy, ux
        for y in range(max(18, int(min(ty, by) - hw - 2)), min(48, int(max(ty, by) + hw + 3))):
            for x in range(max(1, int(min(tx, bx) - hw - 2)), min(63, int(max(tx, bx) + hw + 3))):
                px, py = x - bx, y - by
                along = (px * ux + py * uy) / vlen
                across = px * nx + py * ny
                if -0.15 <= along <= 1.0:
                    w_here = hw * (1.0 - 0.68 * max(0.0, along))
                    if abs(across) <= w_here:
                        is_edge = abs(across) >= w_here - 0.95 or along >= 0.90
                        is_crack = abs(across - 0.35) < 0.45 and 0.15 < along < 0.78
                        if is_edge:
                            col = flag[1] if (l_bias > 0.1 and py < 0) else kuro[0]
                        elif is_crack:
                            col = ink[0]
                        else:
                            top_plane = across < -0.12 * w_here or along < 0.38
                            if l_bias > 0.2 and top_plane:
                                col = stone[4] if across < 0 else stone[3]
                            elif l_bias > -0.2 and top_plane:
                                col = stone[3] if across < 0 else flag[3]
                            else:
                                col = stone[2] if across < 0 else stone[1]
                        cv.set(x, y, col)

    # --- Step 3: Stepped Octagonal Carved Dark-Basalt Plinth (2 Tiers + Glowing Cyan Rune Ring) ---
    def oct_metric(dx: float, dy: float) -> float:
        ax, ay = abs(dx), abs(dy)
        return max(ax, ay, (ax + ay) * 0.735)

    # Tier 1: Wide Lower Octagonal Plinth (cy_top=30.0, rx=22.5, ry=8.2, riser height=6px)
    t1_cy, t1_rx, t1_ry = 30.0, 22.5, 8.2
    # Vertical front 3/4 faces of Tier 1 (y from top plane down +6px)
    for y in range(28, 45):
        for x in range(7, 57):
            dx = (x - cx) / t1_rx
            if abs(dx) > 1.0:
                continue
            # Find front boundary y_front(x) for octagonal metric <= 1.0
            best_y = None
            for sy in range(240, 410):
                fy = sy * 0.1
                if oct_metric(dx, (fy - t1_cy) / t1_ry) <= 1.0:
                    best_y = fy
            if best_y is None:
                continue
            if best_y - 0.3 <= y <= best_y + 5.6:
                ry_off = y - best_y
                is_corner = abs(abs(dx) - 0.36) < 0.045
                if ry_off >= 4.7 or abs(dx) > 0.95:
                    col = kuro[0]
                elif ry_off <= 0.9:
                    # Bronze upper coping trim along plinth edge
                    col = cream[4] if dx < -0.35 else (straw[3] if dx < 0.30 else flag[2])
                elif is_corner:
                    col = ibushi[4] if dx < 0 else kuro[0]
                elif 2.2 <= ry_off <= 3.3 and abs((abs(dx) - 0.18)) < 0.11:
                    # Glowing cyan plinth vent runes on front facets
                    col = coolw[5] if ry_off < 2.8 else teal[4]
                else:
                    if dx < -0.36:
                        col = pave[3] if ry_off < 2.8 else pave[2]
                    elif dx < 0.36:
                        col = pave[2] if ry_off < 2.8 else kuro[2]
                    else:
                        col = kuro[2] if ry_off < 2.6 else kuro[1]
                cv.set(x, y, col)

    # Top plane of Tier 1 with recessed Glowing Cyan Perimeter Rune Ring
    for y in range(21, 39):
        for x in range(8, 56):
            dx = (x - cx) / t1_rx
            dy = (y - t1_cy) / t1_ry
            om = oct_metric(dx, dy)
            if om > 1.0:
                continue
            light = -0.65 * dx - 0.55 * dy
            ang = math.atan2(dy, dx)
            is_radial_seam = abs(((ang + math.pi) / (2 * math.pi) * 8.0) % 1.0 - 0.5) < 0.045
            if om >= 0.93:
                col = ibushi[5] if light > 0.20 else (pave[3] if light > -0.15 else kuro[1])
            elif 0.77 <= om <= 0.88:
                # Glowing Cyan Concentric Rune Ring around the octagonal plinth!
                glyph_break = ((x + y * 2) % 5 == 0)
                if glyph_break or is_radial_seam:
                    col = tile[1] if light < 0 else glass[2]
                elif 0.81 <= om <= 0.85:
                    col = coolw[5] if light > 0.15 else glass[6]
                else:
                    col = teal[4] if light > -0.1 else blue[3]
            elif is_radial_seam:
                col = kuro[1]
            else:
                h = hash2d(x // 2, y // 2, 19)
                if light > 0.20:
                    col = conc[4] if h > 40 else pave[4]
                elif light > -0.15:
                    col = pave[3] if h > 45 else ibushi[3]
                else:
                    col = pave[1] if h > 40 else kuro[2]
            cv.set(x, y, col)

    # Tier 2: Upper Stepped Octagonal Collar Platform (cy_top=18.5, rx=18.2, ry=6.5, riser=6.5px)
    t2_cy, t2_rx, t2_ry = 18.5, 18.2, 6.5
    for y in range(17, 33):
        for x in range(12, 52):
            dx = (x - cx) / t2_rx
            if abs(dx) > 1.0:
                continue
            best_y = None
            for sy in range(160, 270):
                fy = sy * 0.1
                if oct_metric(dx, (fy - t2_cy) / t2_ry) <= 1.0:
                    best_y = fy
            if best_y is None:
                continue
            if best_y - 0.3 <= y <= best_y + 6.5:
                ry_off = y - best_y
                if ry_off >= 5.6 or abs(dx) > 0.94:
                    col = kuro[0]
                elif ry_off <= 1.0:
                    col = cream[4] if dx < -0.25 else (straw[3] if dx < 0.30 else straw[1])
                elif 2.4 <= ry_off <= 3.8:
                    # Continuous glowing cyan energy ring recessed around mid-collar
                    if abs(abs(dx) - 0.38) < 0.06:
                        col = straw[3] if dx < 0 else flag[1]
                    elif 2.8 <= ry_off <= 3.4:
                        col = coolw[5] if abs(dx) < 0.25 else glass[6]
                    else:
                        col = teal[3] if dx < 0.2 else blue[2]
                else:
                    col = pave[3] if dx < -0.3 else (kuro[3] if dx < 0.25 else kuro[1])
                cv.set(x, y, col)

    for y in range(11, 26):
        for x in range(13, 51):
            dx = (x - cx) / t2_rx
            dy = (y - t2_cy) / t2_ry
            om = oct_metric(dx, dy)
            if om > 1.0:
                continue
            light = -0.65 * dx - 0.55 * dy
            if om >= 0.91:
                col = cream[4] if light > 0.2 else (straw[3] if light > -0.2 else flag[1])
            elif 0.74 <= om <= 0.85:
                col = glass[6] if light > 0.05 else teal[4]
            else:
                col = ibushi[4] if light > 0.18 else (pave[2] if light > -0.15 else kuro[1])
            cv.set(x, y, col)

    # --- Step 4: 6 Visible Radial Stone & Bronze Buttresses Bracing Shaft to Plinth ---
    buttresses = [
        # (top_dx, top_y, bot_dx, bot_y, half_w, is_front_conduit)
        (-15.0, 5.0, -22.0, 31.0, 2.3, False),
        (15.0, 5.0, 22.0, 31.0, 2.3, False),
        (-11.0, 8.0, -16.5, 36.5, 2.6, True),
        (11.0, 8.0, 16.5, 36.5, 2.6, True),
        (-4.2, 9.0, -6.2, 38.5, 2.2, True),
        (4.2, 9.0, 6.2, 38.5, 2.2, True),
    ]
    for tdx, ty, bdx, by, bhw, has_cyan in buttresses:
        for y in range(int(ty), int(by) + 1):
            t = (y - ty) / max(1.0, by - ty)
            cx_b = cx + tdx + (bdx - tdx) * (t ** 0.92)
            hw_here = bhw * (0.85 + 0.35 * t)
            x0 = int(math.floor(cx_b - hw_here))
            x1 = int(math.ceil(cx_b + hw_here))
            for x in range(x0, x1 + 1):
                off = x - cx_b
                if abs(off) > hw_here:
                    continue
                is_left_side = tdx < 0
                if abs(off) >= hw_here - 0.85 or y == int(by):
                    col = pave[1] if (is_left_side and off < 0) else kuro[0]
                elif has_cyan and abs(off) <= 0.55 and 0.18 <= t <= 0.86:
                    # Glowing cyan conduit vein feeding down the radial buttresses!
                    col = coolw[5] if (y % 5 == 0) else (glass[6] if is_left_side else teal[4])
                elif off < -0.25:
                    col = cream[4] if t < 0.25 else (ibushi[4] if is_left_side else pave[3])
                elif off < 0.45:
                    col = straw[3] if (y % 6 in (0, 1)) else (pave[3] if is_left_side else kuro[2])
                else:
                    col = kuro[2] if is_left_side else kuro[1]
                cv.set(x, y, col)

    # --- Step 5: Heavy Top Socket Collar (y=3..13) & Seamless Shaft Throat (y=0..10) ---
    # First paint the shaft throat on y=0..10 so y=0..3 matches `sheikah-tower-shaft.png` 100%!
    for y in range(0, 11):
        paint_tower_shaft_row(cv, cx, y, y % 24, ramps)

    # Overlay the 3/4 curved bronze-and-basalt socket collar ring starting strictly BELOW y = 2 + drop(dx)
    # so y=0..1 at edges and y=0..3 at center remain 100% unmodified shaft pixels!
    for x in range(12, 52):
        dx = x - cx
        adx = abs(dx)
        if adx > 18.2:
            continue
        drop = shaft_cyl_drop(dx)
        y_start = 3 + drop
        y_end = 9 + drop
        for y in range(y_start, y_end + 1):
            if adx > 16.6 and y < y_start + 1:
                continue
            ry_c = y - y_start
            if adx >= 17.3 or ry_c == (y_end - y_start):
                col = pave[1] if (dx < 0 and ry_c < 3) else kuro[0]
            elif ry_c == 0:
                # Sunlit bronze socket lip hugging the shaft throat!
                col = cream[4] if dx < -4 else (cream[3] if dx < 4 else straw[2])
            elif ry_c == 1:
                col = straw[3] if dx < 0 else flag[2]
            elif ry_c in (3, 4) and (adx <= 2.0 or abs(adx - 7.5) <= 1.4 or abs(adx - 13.5) <= 1.2):
                # Glowing cyan socket locking runes
                col = coolw[5] if ry_c == 3 and adx <= 1.2 else (glass[6] if ry_c == 3 else teal[3])
            else:
                col = ibushi[4] if dx < -5 else (pave[3] if dx < 3 else kuro[2])
            cv.set(x, y, col)

    # --- Step 6: Highland Moss Tufts Clinging to Cracked Rock & Plinth Corners ---
    for mx, my, msz, mlush in (
        (11, 29, 2, True),
        (15, 38, 3, True),
        (49, 39, 2, False),
        (53, 33, 2, False),
        (25, 43, 2, True),
        (40, 43, 1, False),
    ):
        draw_moss_cluster(cv, mx, my, ramps, size=msz, lush=mlush)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. sheikah-tower-shaft.png — 48x48 (3x3 tiles)
# Vertically seamless stackable Sheikah lattice shaft (24px period x 2 bays)
# ---------------------------------------------------------------------------
def build_sheikah_tower_shaft(ramps: Ramps) -> Image.Image:
    cv = Canvas(48, 48)
    cx = 23.5
    for y in range(48):
        paint_tower_shaft_row(cv, cx, y, y % 24, ramps)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. sheikah-tower-top.png — 64x48 (4x3 tiles)
# Cantilevered Sheikah Tower Summit Platform with brackets, terminal & twin horn fins
# ---------------------------------------------------------------------------
def build_sheikah_tower_top(ramps: Ramps) -> Image.Image:
    cv = Canvas(64, 48)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    teal = ramps["teal"]
    glass = ramps["glass"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    cx = 31.5

    # --- Step 1: Seamless Bottom Shaft Connection (y=36..47, mod 24 matches shaft y=0!) ---
    for y in range(36, 48):
        paint_tower_shaft_row(cv, cx, y, y % 24, ramps)

    # --- Step 2: Back Crown Prongs (2 smaller rear Sheikah crown fins behind deck north rim) ---
    for side in (-1, 1):
        for y in range(3, 15):
            t = (y - 3) / 11.0
            fx = cx + side * (13.5 + 3.2 * t)
            hw = 0.8 + 1.4 * t
            for x in range(int(fx - hw - 1), int(fx + hw + 2)):
                off = x - fx
                if abs(off) <= hw:
                    if abs(off) >= hw - 0.7 or y == 3:
                        col = straw[3] if (side < 0 and off < 0) else kuro[0]
                    elif abs(off) <= 0.45 and 5 <= y <= 11:
                        col = glass[5] if y < 8 else teal[3]
                    else:
                        col = ibushi[3] if side < 0 else kuro[2]
                    cv.set(x, y, col)

    # --- Step 3: Flaring Corbelled Under-Deck Cone & 4 Curved Cantilever Brackets (y=26..44) ---
    # Strictly stops above y_limit = 43 + drop(dx) so y=46..47 (center) and y=44..47 (sides) stay 100% pure shaft!
    for x in range(6, 58):
        dx = x - cx
        adx = abs(dx)
        drop = shaft_cyl_drop(dx)
        y_bot = 43 + drop
        for y in range(26, y_bot + 1):
            t = (y_bot - y) / max(1.0, y_bot - 26.0)  # 0 at shaft collar -> 1 under deck
            cone_hw = 15.2 + 11.2 * (t ** 1.15)
            if adx > cone_hw:
                continue
            if y == y_bot:
                # 3/4 curved bronze lower collar band clamping onto the shaft
                col = cream[4] if dx < -4 else (straw[3] if dx < 4 else flag[1])
            elif y == y_bot - 1:
                col = straw[3] if dx < 0 else kuro[1]
            elif adx >= cone_hw - 1.0:
                col = pave[1] if dx < 0 else kuro[0]
            else:
                # Deep under-deck overhang shadow + glowing cyan energy ring midway up cone
                if abs(t - 0.42) < 0.08:
                    col = glass[5] if dx < 0 else teal[3]
                elif dx < -4:
                    col = pave[2] if t < 0.55 else kuro[2]
                elif dx < 4:
                    col = kuro[1]
                else:
                    col = kuro[0] if t > 0.45 else ink[0]
            cv.set(x, y, col)

    # 4 Curved Ancient Basalt & Bronze Cantilever Brackets with Cyan Energy Veins
    bracket_specs = [
        (-13.8, -26.2, 2.3, True),
        (13.8, 26.2, 2.3, False),
        (-5.8, -12.5, 2.1, True),
        (5.8, 12.5, 2.1, False),
    ]
    for dx_bot, dx_top, bhw, is_left in bracket_specs:
        for y in range(27, 44):
            t = (43.0 - y) / 16.0  # 0 at bottom -> 1 at deck underside
            # Graceful outward cantilever curve
            bx = cx + dx_bot + (dx_top - dx_bot) * (t ** 0.72)
            hw = bhw * (0.9 + 0.25 * t)
            for x in range(int(math.floor(bx - hw)), int(math.ceil(bx + hw)) + 1):
                off = x - bx
                if abs(off) > hw:
                    continue
                if abs(off) >= hw - 0.8:
                    col = straw[2] if (is_left and off < 0) else kuro[0]
                elif abs(off) <= 0.50 and 29 <= y <= 42:
                    # Glowing cyan conduit vein feeding power from shaft to observation deck!
                    col = coolw[5] if (y % 4 == 0) else (glass[6] if is_left else teal[4])
                elif off < 0:
                    col = cream[4] if is_left else straw[3]
                else:
                    col = pave[3] if is_left else kuro[2]
                cv.set(x, y, col)

    # --- Step 4: Broad 3/4 Circular Stone Observation Deck (cy=21.5, rx=26.8, ry=9.8) ---
    deck_cy, deck_rx, deck_ry = 21.5, 26.8, 9.8

    # 3/4 South Vertical Deck Fascia / Rim (3.5px thick)
    for y in range(21, 36):
        for x in range(4, 60):
            dx = (x - cx) / deck_rx
            if abs(dx) > 1.0:
                continue
            y_arc = deck_cy + deck_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y_arc - 0.3 <= y <= y_arc + 3.6:
                ry_f = y - y_arc
                ang_j = abs(((dx + 1.05) * 7.0) - round((dx + 1.05) * 7.0)) < 0.07
                if ry_f >= 2.7 or abs(dx) > 0.96:
                    col = kuro[0]
                elif ry_f <= 0.85:
                    col = cream[4] if dx < -0.25 else (straw[3] if dx < 0.30 else flag[2])
                elif 1.3 <= ry_f <= 2.1 and abs((dx * 5.0) - round(dx * 5.0)) < 0.12:
                    # Glowing cyan perimeter beacon pips along observation deck rim
                    col = coolw[5] if abs(dx) < 0.35 else glass[5]
                elif ang_j:
                    col = kuro[1]
                else:
                    col = pave[3] if dx < -0.3 else (pave[2] if dx < 0.25 else kuro[1])
                cv.set(x, y, col)

    # 3/4 Foreshortened Circular Deck Top Surface with Perimeter Cyan Rune Ring & Radial Conduits
    for y in range(11, 32):
        for x in range(4, 60):
            dx = (x - cx) / deck_rx
            dy = (y - deck_cy) / deck_ry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            ang = math.atan2(dy, dx)
            light = -0.65 * dx - 0.55 * dy
            spoke8 = abs(((ang + math.pi) / (2 * math.pi) * 8.0) % 1.0 - 0.5) < 0.048
            is_cardinal_ray = (abs(x - cx) <= 0.7 or abs(y - deck_cy) <= 0.55) and (0.22 <= r <= 0.76)

            if r >= 0.93:
                col = ibushi[5] if light > 0.2 else (pave[3] if light > -0.15 else kuro[1])
            elif r >= 0.78:
                # Perimeter glowing cyan rune ring encircling the observation deck!
                rune_gap = ((x * 3 + y * 2) % 7 == 0)
                if spoke8 or rune_gap:
                    col = straw[3] if light > 0 else kuro[2]
                elif 0.82 <= r <= 0.88:
                    col = coolw[5] if light > 0.1 else glass[6]
                else:
                    col = teal[4] if light > -0.15 else blue[3]
            elif r >= 0.71:
                # Bronze inner bezel ring
                col = cream[4] if light > 0.2 else (straw[3] if light > -0.15 else flag[2])
            elif is_cardinal_ray:
                col = glass[6] if r < 0.45 else teal[4]
            elif 0.38 <= r <= 0.46:
                # Inner cyan ring framing the central terminal court
                col = glass[5] if not spoke8 else teal[2]
            elif spoke8:
                col = kuro[1]
            else:
                h = hash2d(x // 2, y // 2, 57)
                if light > 0.22:
                    col = conc[4] if h > 38 else ibushi[4]
                elif light > -0.15:
                    col = pave[3] if h > 42 else flag[2]
                else:
                    col = pave[2] if h > 40 else kuro[2]
            cv.set(x, y, col)

    # --- Step 5: Central Glowing Cyan Sheikah Slate Terminal Pedestal (x=27..36, y=7..22) ---
    # SE cast shadow from terminal pedestal across deck floor
    for y in range(18, 24):
        for x in range(34, 42):
            if (x - 34) + (y - 18) * 1.3 <= 8.5:
                cur = cv.get(x, y)
                if cur[3] == 255:
                    cv.set(x, y, glass[3] if cur in (glass[6], coolw[5], teal[4]) else kuro[1])

    # Terminal base plinth (y=19..22, x=27..36)
    for y in range(19, 23):
        for x in range(27, 37):
            if y == 22 and x in (27, 36):
                continue
            if y == 19:
                col = cream[4] if x < 32 else straw[3]
            elif x == 27:
                col = ibushi[4]
            elif x == 36 or y == 22:
                col = kuro[0]
            else:
                col = pave[3] if x < 32 else kuro[2]
            cv.set(x, y, col)

    # Terminal arched monolith + glowing cyan Sheikah Eye/Teardrop screen (y=7..19, x=28..35)
    for y in range(7, 19):
        if y == 7:
            x0, x1 = 30, 33
        elif y <= 9:
            x0, x1 = 29, 34
        else:
            x0, x1 = 28, 35
        for x in range(x0, x1 + 1):
            if y == 7:
                col = cream[5] if x <= 31 else straw[3]
            elif x == x0:
                col = cream[4] if 10 <= y <= 15 else ibushi[4]
            elif x == x1:
                col = straw[2] if 10 <= y <= 15 else kuro[0]
            elif 10 <= y <= 16 and 30 <= x <= 33:
                # Glowing cyan Sheikah terminal screen + teardrop core!
                if y in (12, 13) and x in (31, 32):
                    col = coolw[5]
                elif (y in (11, 14) and x in (31, 32)) or (y in (12, 13) and x in (30, 33)):
                    col = glass[6]
                elif y == 15 and x in (31, 32):
                    col = teal[4]
                else:
                    col = teal[2]
            elif y in (8, 9):
                col = conc[4] if x <= 31 else pave[2]
            else:
                col = kuro[3] if x <= 31 else kuro[1]
            cv.set(x, y, col)

    # --- Step 6: Twin Iconic Horn-Like Curved Ancient Antenna Fins (West & East Summit Horns!) ---
    # Sweeping from outer deck flanks (y=28, dx=±27.5) up & inward to sharp glowing tips at (y=1, dx=±20.5)!
    for side in (-1, 1):
        is_left = side < 0
        for y in range(1, 30):
            t = (y - 1) / 28.0  # 0 at tip (y=1) -> 1 at outer deck mount (y=29)
            # Outward bow around mid-height, curving dramatically inward toward the summit crown
            curve_dx = 20.2 + 8.8 * math.sin(t * math.pi * 0.78)
            fx = cx + side * curve_dx
            hw = 0.75 + 2.85 * (t ** 0.80)
            x0 = int(math.floor(fx - hw - 0.5))
            x1 = int(math.ceil(fx + hw + 0.5))
            for x in range(x0, x1 + 1):
                off = (x - fx) * side  # negative = inner (facing deck), positive = outer edge
                if abs(x - fx) > hw:
                    continue
                if y <= 2:
                    # Glowing cyan energy spire tip!
                    col = coolw[5] if y == 1 else glass[6]
                elif abs(x - fx) >= hw - 0.80:
                    if off < 0:
                        # Inner bronze scrollwork spine facing the terminal deck
                        col = cream[4] if (is_left or y < 12) else straw[3]
                    else:
                        col = pave[2] if is_left else kuro[0]
                elif abs(x - fx) <= 0.65 and 3 <= y <= 24:
                    # Continuous glowing cyan energy channel running up each horn fin!
                    col = coolw[5] if (y % 5 == 0) else (glass[6] if y < 14 else teal[4])
                else:
                    if is_left:
                        col = conc[4] if (x - fx) < 0 else pave[2]
                    else:
                        col = pave[3] if (x - fx) < 0 else kuro[1]
                cv.set(x, y, col)

    # Weatherworn moss flecks on outer stone rim & fin bases (adds organic richness)
    draw_moss_cluster(cv, 7, 25, ramps, size=2, lush=False)
    draw_moss_cluster(cv, 55, 26, ramps, size=1, lush=False)
    draw_moss_cluster(cv, 15, 29, ramps, size=1, lush=True)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. guardian-turret-wreck.png — 32x32 (2x2 tiles)
# Weathered broken stationary Guardian Turret dome on cracked stone cylinder base,
# mossy armor plates, tilted broken sensor head with dim violet-pink eye
# ---------------------------------------------------------------------------
def build_guardian_turret_wreck(ramps: Ramps) -> Image.Image:
    cv = Canvas(32, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    stone = ramps["stone"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    soil = ramps["soil"]
    earth = ramps["earth"]
    pink = ramps["pink"]
    maple = ramps["maple"]
    navy = ramps["navy"]
    teal = ramps["teal"]
    tile = ramps["tile"]
    white = ramps["white"]
    ink = ramps["ink"]

    cx = 15.5

    # --- Step 1: Grounded SE Cast Shadow & Highland Rubble Apron ---
    for y in range(21, 32):
        for x in range(2, 31):
            dx = (x - 17.0) / 13.0
            dy = (y - 26.5) / 4.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.76 else ink[0])

    # Fallen broken masonry rubble chips & dirt around turret base
    rubble_pixels = [
        (4, 27, stone[3]), (5, 27, stone[4]), (5, 28, stone[1]), (6, 28, soil[2]),
        (26, 28, stone[2]), (27, 28, flag[2]), (27, 29, kuro[0]),
        (9, 29, soil[3]), (10, 29, earth[2]), (11, 30, soil[1]),
        (22, 29, soil[2]), (23, 29, stone[2]), (23, 30, soil[0]),
    ]
    for rx, ry, rcol in rubble_pixels:
        cv.set(rx, ry, rcol)

    # --- Step 2: Cracked Cylindrical Ancient Stone Emplacement Base (y=17..29, x=3..28) ---
    # 3/4 elliptical top stone deck of the cylindrical emplacement pedestal (cy=19.8, rx=11.6, ry=3.4)
    for y in range(16, 24):
        for x in range(3, 29):
            dx = (x - cx) / 11.6
            dy = (y - 19.8) / 3.4
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Chipped missing notch on NE rim
                if dy < 0.0 and dx > 0.52:
                    continue
                if r2 >= 0.84:
                    col = stone[4] if (dx + dy) < -0.15 else (pave[3] if dx < 0.35 else kuro[1])
                elif r2 >= 0.55:
                    col = cream[4] if dx < -0.2 else (straw[3] if dx < 0.3 else flag[2])
                else:
                    col = kuro[2]
                cv.set(x, y, col)

    for y in range(19, 30):
        t = (y - 19) / 10.0
        rx_y = 11.4 + 0.8 * t
        for x in range(3, 29):
            dx = x - cx
            if abs(dx) > rx_y:
                continue
            u = dx / rx_y
            y_top_arc = 19.8 + 3.2 * math.sqrt(max(0.0, 1.0 - u * u))
            if y < y_top_arc - 0.4:
                continue
            cyl_y = y - 2.4 * math.sqrt(max(0.0, 1.0 - u * u))

            # Jagged battle fissure splitting down front-right of stone cylinder!
            crack_x = 3.0 + (y - 20) * 0.45 + (0.5 if y % 2 == 0 else -0.2)
            is_fissure = abs(dx - crack_x) <= (0.85 if y < 26 else 0.55) and y >= 20

            if abs(dx) >= rx_y - 0.9 or y == 29:
                col = flag[2] if (u < -0.45 and y < 26) else kuro[0]
            elif is_fissure:
                col = ink[0] if dx >= crack_x else soil[1]
            elif y <= y_top_arc + 0.7:
                # 3/4 front bevel of the cylindrical stone emplacement lip
                col = stone[4] if u < -0.3 else (conc[3] if u < 0.25 else pave[2])
            elif int(round(cyl_y)) == 23:
                # Horizontal carved ashlar mortar groove + dormant dark rune slots
                if abs(abs(dx) - 4.8) <= 0.9:
                    col = teal[1] if dx < 0 else tile[0]
                else:
                    col = pave[1] if u < -0.2 else kuro[0]
            else:
                ashlar_j = (int(dx + 17) % 5 == 0)
                if ashlar_j:
                    col = pave[1] if u < 0 else kuro[1]
                elif u < -0.40:
                    col = stone[4] if y < 25 else conc[3]
                elif u < 0.18:
                    col = stone[3] if y < 25 else pave[2]
                elif u < 0.60:
                    col = pave[2] if y < 24 else kuro[2]
                else:
                    col = kuro[1]
            cv.set(x, y, col)

    # --- Step 3: Stationary Guardian Armored Torso Skirt (y=11..20, x=6..25) ---
    for y in range(11, 21):
        t = (y - 11) / 9.0
        hw = 7.2 + 2.4 * (t ** 0.85)
        # Shattered armor notch on right skirt
        for x in range(5, 27):
            dx = x - cx
            if y in (15, 16, 17) and dx > hw - 2.2:
                continue
            if abs(dx) > hw:
                continue
            u = dx / hw
            uy_34 = y - 1.6 * math.sqrt(max(0.0, 1.0 - u * u))

            # Symmetrical ancient bronze C-scroll medallions & collar bands
            d_sc_l = math.hypot(dx + 3.6, uy_34 - 14.8)
            d_sc_r = math.hypot(dx - 3.8, uy_34 - 14.8)
            is_scroll = (1.3 <= d_sc_l <= 2.3) or (1.3 <= d_sc_r <= 2.3)
            is_band = (uy_34 <= 12.1) or (uy_34 >= 17.6)
            is_center_rib = abs(dx) <= 0.7 and (12.0 <= uy_34 <= 17.6)

            if abs(dx) >= hw - 0.9 or y == 20:
                col = kuro[2] if (u < -0.45 and y < 17) else kuro[0]
            elif is_band or is_scroll or is_center_rib:
                if u < -0.32:
                    col = cream[4]
                elif u < 0.25:
                    col = straw[3] if is_band else cream[3]
                else:
                    col = straw[1] if is_scroll else flag[1]
            else:
                col = kuro[4] if u < -0.40 else (kuro[2] if u < 0.25 else kuro[1])
            cv.set(x, y, col)

    # --- Step 4: Tilted Broken Sensor Head Dome (~13 deg right tilt, y=2..14) ---
    cos_t = math.cos(0.23)
    sin_t = math.sin(0.23)
    px0, py0 = 15.8, 9.5

    for y in range(2, 15):
        for x in range(7, 25):
            rx = x - px0
            ry = y - py0
            ux = rx * cos_t + ry * sin_t
            uy = -rx * sin_t + ry * cos_t

            if uy < -6.8 or uy > 3.2:
                continue
            if uy < 0.6:
                t = (uy + 6.8) / 7.4
                hw = 3.2 + 4.4 * (t ** 0.55)
            else:
                # Deep recessed broken visor trench!
                hw = 6.9

            # Cracked missing chunk on upper-right dome crest
            if uy < -3.8 and ux > 2.2:
                continue
            if abs(ux) > hw:
                continue

            u = ux / max(1.0, hw)
            if abs(ux) >= hw - 0.9 or uy < -5.9:
                col = ibushi[4] if (u < -0.35 and uy < 0) else kuro[0]
            elif uy >= 0.5:
                # Recessed dark visor trench with subtle violet-navy ambient glow
                col = navy[1] if abs(ux - 0.4) < 3.4 else kuro[0]
            elif uy > -1.0:
                # Curved bronze brow lip above sensor visor
                col = cream[4] if u < -0.25 else (straw[3] if u < 0.30 else flag[2])
            elif uy < -3.6:
                # 3/4 Upper Turret Dome Cap with concentric bronze crown ring
                r_cap = math.hypot(ux / 5.5, (uy + 5.0) / 1.9)
                if 0.48 <= r_cap <= 0.78:
                    col = cream[4] if u < 0 else straw[2]
                else:
                    col = stone[4] if u < -0.2 else (flag[3] if u < 0.25 else kuro[2])
            else:
                # Diagonal crack across head dome
                if abs(ux - (uy + 2.5) * 0.9 - 1.4) < 0.48:
                    col = ink[0]
                else:
                    col = kuro[4] if u < -0.35 else (pave[2] if u < 0.22 else kuro[1])
            cv.set(x, y, col)

    # --- Step 5: Dim Violet-Pink / Magenta Broken Sensor Eye (centered at 16, 10) ---
    ex, ey = 16, 10
    # Cracked bronze bezel ring
    bezel = [
        (-2, -1, straw[3]), (-1, -2, cream[3]), (0, -2, straw[2]), (1, -2, flag[1]),
        (-2, 0, straw[2]),                                         (2, 0, kuro[0]),
        (-2, 1, ink[2]),    (-1, 2, navy[1]),   (0, 2, maple[1]),  (1, 1, kuro[0]),
    ]
    for dx, dy, bcol in bezel:
        cv.set(ex + dx, ey + dy, bcol)
    # Dim moody violet-pink eye iris (violet-indigo rim -> dusty magenta -> soft pink spark)
    lens = [
        (-1, -1, ink[2]),   (0, -1, pink[3]),  (1, -1, navy[2]),
        (-1, 0, pink[2]),   (0, 0, pink[5]),   (1, 0, pink[3]),
        (-1, 1, navy[1]),   (0, 1, pink[1]),   (1, 1, maple[0]),
    ]
    for dx, dy, lcol in lens:
        cv.set(ex + dx, ey + dy, lcol)
    # Tiny faint glint on NW edge of cracked lens
    cv.set(ex - 1, ey - 1, white[4])

    # --- Step 6: Multi-Lobed Moss Blanket Across Turret Dome, Armor Plates & Stone Base ---
    for mx, my, msz, mlush in (
        (12, 4, 2, True),
        (10, 7, 2, True),
        (10, 14, 2, True),
        (21, 18, 1, False),
        (8, 22, 2, True),
        (22, 25, 2, False),
    ):
        draw_moss_cluster(cv, mx, my, ramps, size=msz, lush=mlush)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. guardian-buried-head.png — 32x32 (2x2 tiles)
# Half-submerged Guardian chassis tilted deeply into highland earth with one
# segmented metal leg jutting skyward & moss draped across its cracked dome
# ---------------------------------------------------------------------------
def build_guardian_buried_head(ramps: Ramps) -> Image.Image:
    cv = Canvas(32, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    stone = ramps["stone"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    soil = ramps["soil"]
    earth = ramps["earth"]
    cedar = ramps["cedar"]
    moss = ramps["moss"]
    fol = ramps["foliage"]
    pink = ramps["pink"]
    maple = ramps["maple"]
    midori = ramps["midori"]
    teal = ramps["teal"]
    ink = ramps["ink"]

    # --- Step 1: Grounded Shadow & Highland Earth Trench Mound Background (y=18..31) ---
    for y in range(19, 32):
        for x in range(1, 31):
            dx = (x - 16.2) / 14.5
            dy = (y - 25.5) / 5.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.78 else ink[0])

    for y in range(19, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 24.8) / 5.2
            r = math.hypot(dx, dy)
            jag = 0.08 * math.sin(x * 0.9 + y * 0.5)
            if r <= 0.96 + jag:
                h = hash2d(x // 2, y // 2, 61)
                if r >= 0.86 + jag and y >= 25:
                    col = soil[0]
                elif dx < -0.2 and dy < 0.15:
                    col = earth[4] if h > 50 else soil[3]
                elif dy < 0.35:
                    col = soil[2] if h > 42 else cedar[2]
                else:
                    col = soil[1] if h > 38 else soil[0]
                cv.set(x, y, col)

    # --- Step 2: One Segmented Accordion Metal Leg Jutting Dramatically Skyward! ---
    # Shoulder socket (19.5, 19.0) -> Skyward Knee Joint (26.0, 9.5) -> Upper Shin (23.5, 3.0) + Broken Claw Prongs
    leg_pts = [(19.5, 19.0), (26.0, 9.5), (23.8, 3.2)]
    leg_radii = [2.4, 2.0, 1.5]
    samples: list[tuple[float, float, float, int]] = []
    seg_i = 0
    for i in range(len(leg_pts) - 1):
        x0, y0 = leg_pts[i]
        x1, y1 = leg_pts[i + 1]
        r0, r1 = leg_radii[i], leg_radii[i + 1]
        steps = max(5, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            t = s / steps
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t, seg_i))
            seg_i += 1

    # Material-colored dark contour pass for skyward leg
    for sx, sy, sr, _ in samples:
        ir = int(math.ceil(sr + 1.0))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) <= sr + 0.72:
                    cv.set(int(round(sx + dx)), int(round(sy + dy)), kuro[0])

    # Alternating bronze & obsidian-slate accordion rings
    for sx, sy, sr, s_idx in samples:
        is_bronze = ((s_idx // 3) % 2 == 0)
        ir = int(math.ceil(sr))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) <= sr - 0.12:
                    px, py = int(round(sx + dx)), int(round(sy + dy))
                    light = (-0.65 * dx - 0.65 * dy) / max(1.0, sr)
                    if is_bronze:
                        col = cream[4] if light > 0.25 else (straw[3] if light > -0.15 else flag[1])
                    else:
                        col = kuro[4] if light > 0.22 else (pave[2] if light > -0.15 else kuro[1])
                    cv.set(px, py, col)

    # Articulated bronze & verdigris-teal knee joint sphere at (26, 10)
    kx, ky = 26, 10
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d2 = dx * dx + dy * dy
            if d2 <= 5:
                if d2 >= 4:
                    cv.set(kx + dx, ky + dy, kuro[0])
                elif dx == 0 and dy == 0:
                    cv.set(kx + dx, ky + dy, midori[4])
                elif dx + dy < 0:
                    cv.set(kx + dx, ky + dy, cream[4])
                else:
                    cv.set(kx + dx, ky + dy, straw[2])

    # Twin skyward claw prongs at top tip (24, 3) jutting to y=1!
    claw_px = [
        (22, 1, cream[4]), (22, 2, straw[3]), (21, 2, kuro[1]), (23, 2, kuro[0]),
        (25, 1, cream[3]), (25, 2, straw[2]), (26, 2, kuro[0]), (24, 3, straw[3]),
    ]
    for cx_p, cy_p, ccol in claw_px:
        cv.set(cx_p, cy_p, ccol)

    # Small broken left leg stump protruding slightly from dirt on left (x=3..6, y=19..22)
    for lx, ly, lcol in (
        (3, 20, cream[3]), (4, 20, straw[3]), (5, 20, kuro[2]),
        (3, 21, straw[2]), (4, 21, kuro[2]), (5, 21, kuro[1]),
        (2, 21, kuro[0]), (3, 22, kuro[0]), (4, 22, soil[1]),
    ):
        cv.set(lx, ly, lcol)

    # --- Step 3: Deeply Tilted (~-26 deg left) Half-Submerged Cracked Guardian Chassis ---
    cos_t = math.cos(-0.45)
    sin_t = math.sin(-0.45)
    piv_x, piv_y = 13.5, 16.5

    for y in range(5, 26):
        # Irregular foreground earth burial line overlapping the sunken lower torso!
        burial_y = 22.8 + 0.16 * (x_ref := 0)  # refined per x below
        for x in range(3, 25):
            burial_y = 22.4 + 0.14 * (x - 13.5) + (0.7 if ((x // 3) % 2 == 0) else -0.3)
            if y > burial_y:
                continue

            rx = x - piv_x
            ry = y - piv_y
            ux = rx * cos_t + ry * sin_t
            uy = -rx * sin_t + ry * cos_t

            if uy < -9.2 or uy > 6.5:
                continue
            if uy < -1.8:
                t = (uy + 9.2) / 7.4
                hw = 3.8 + 4.8 * (t ** 0.54)
            elif uy < 0.5:
                hw = 7.7
            else:
                t = (uy - 0.5) / 6.0
                hw = 8.3 + 2.8 * t

            if abs(ux) > hw:
                continue

            u = ux / max(1.0, hw)
            uy_34 = uy - 1.6 * math.sqrt(max(0.0, 1.0 - u * u))

            # Wide jagged battle crack splitting down the tilted dome!
            is_dome_crack = (
                (-8.0 <= uy <= -1.2)
                and abs(ux - (0.8 + (uy + 5.0) * 0.42)) < (0.75 if uy < -4.0 else 0.52)
            )

            if abs(ux) >= hw - 0.9 or uy < -8.3:
                col = ibushi[4] if (u < -0.3 and uy < -1.5) else kuro[0]
            elif is_dome_crack:
                col = ink[0] if ux > 0.8 else teal[0]
            elif uy < -5.2:
                # 3/4 Tilted Dome Crown + Concentric Bronze Ring
                r_top = math.hypot(ux / 6.2, (uy + 6.9) / 2.1)
                if 0.48 <= r_top <= 0.76:
                    col = cream[4] if u < 0.05 else straw[2]
                else:
                    col = stone[4] if u < -0.2 else (flag[3] if u < 0.25 else kuro[2])
            elif uy < -1.8:
                if uy > -3.0:
                    col = cream[4] if u < -0.2 else (straw[3] if u < 0.3 else flag[2])
                else:
                    col = kuro[4] if u < -0.35 else (pave[2] if u < 0.25 else kuro[1])
            elif uy < 0.5:
                # Recessed visor trench tilted toward the soil!
                col = maple[0] if abs(ux + 0.5) < 3.5 else kuro[0]
            else:
                # Upper submerged torso collar & bronze scroll relief peeking out of earth
                d_sc = math.hypot(ux + 3.4, uy_34 - 2.6)
                is_bronze = (uy_34 < 1.5) or (1.3 <= d_sc <= 2.3) or (abs(ux) <= 0.7)
                if is_bronze:
                    col = cream[3] if u < -0.2 else (straw[3] if u < 0.25 else flag[1])
                else:
                    col = kuro[3] if u < -0.3 else (kuro[2] if u < 0.25 else kuro[1])
            cv.set(x, y, col)

    # Half-buried dormant cracked sensor eye socket peeking out at (13, 17)
    ex, ey = 13, 17
    for dx, dy, ecol in (
        (-1, -1, cream[3]), (0, -1, straw[3]), (1, -1, straw[2]),
        (-1, 0, pink[2]),   (0, 0, pink[4]),   (1, 0, maple[2]),
        (-1, 1, maple[1]),  (0, 1, pink[2]),   (1, 1, kuro[0]),
    ):
        cv.set(ex + dx, ey + dy, ecol)

    # --- Step 4: Foreground Overlapping Highland Earth Clods, Stones & Turf Rim ---
    for x in range(4, 26):
        gy = int(round(22.4 + 0.14 * (x - 13.5) + (0.7 if ((x // 3) % 2 == 0) else -0.3)))
        if cv.get(x, gy - 1)[3] == 255:
            is_turf = (x % 4 != 2)
            cv.set(x, gy, fol[4] if (is_turf and x < 16) else (moss[3] if is_turf else earth[3]))
            cv.set(x, gy + 1, fol[1] if is_turf else soil[2])
            cv.set(x, gy + 2, soil[1] if (x + gy) % 2 == 0 else soil[0])
            if x in (7, 8, 14, 15, 20):
                cv.set(x, gy - 1, fol[5] if x < 16 else moss[4])

    # Small unearthed highland rocks resting against buried chassis
    for rx, ry, rcol in (
        (6, 24, stone[4]), (7, 24, stone[3]), (7, 25, stone[1]),
        (17, 24, stone[3]), (18, 24, flag[3]), (19, 25, kuro[1]),
        (24, 22, earth[3]), (25, 22, soil[2]),
    ):
        cv.set(rx, ry, rcol)

    # --- Step 5: Lush Moss Blanket Draped Across Cracked Dome & Trailing Vines ---
    dome_moss = [
        (8, 7, fol[5]), (9, 7, fol[6]), (10, 7, fol[4]),
        (6, 8, fol[5]), (7, 8, fol[6]), (8, 8, fol[5]), (9, 8, fol[4]), (10, 8, moss[3]),
        (5, 9, fol[4]), (6, 9, fol[5]), (7, 9, fol[4]), (8, 9, fol[3]), (9, 9, fol[2]),
        (5, 10, fol[3]), (6, 10, fol[3]), (7, 10, fol[2]), (8, 10, fol[1]),
        # Vine trailing down left cheek & knee
        (6, 11, fol[4]), (6, 12, fol[3]), (7, 13, moss[3]), (7, 14, fol[2]),
        (24, 9, moss[4]), (25, 9, fol[4]), (24, 10, fol[2]),
    ]
    for mx, my, mcol in dome_moss:
        cv.set(mx, my, mcol)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6 & 7. blue-flame-brazier-lit.png & blue-flame-brazier-unlit.png — 16x32 (1x2)
# Iconic Hateno / Akkala Ancient Tech Lab stone lantern pedestal
# ---------------------------------------------------------------------------
def build_blue_flame_brazier(ramps: Ramps, lit: bool) -> Image.Image:
    cv = Canvas(16, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    stone = ramps["stone"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    soil = ramps["soil"]
    earth = ramps["earth"]
    moss = ramps["moss"]
    fol = ramps["foliage"]
    teal = ramps["teal"]
    glass = ramps["glass"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    navy = ramps["navy"]
    tile = ramps["tile"]
    white = ramps["white"]
    asph = ramps["asphalt"]
    cha = ramps["cha"]
    ink = ramps["ink"]

    # --- Step 1: Grounded SE Contact Shadow (y=26..31, x=2..15) ---
    for y in range(26, 32):
        for x in range(2, 16):
            dx = (x - 8.5) / 6.8
            dy = (y - 28.8) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.74 else ink[0])

    # --- Step 2: Stepped Ancient Basalt Plinth Base (y=24..30, x=2..13) ---
    # Lower foot slab (y=27..30, x=2..13)
    for y in range(27, 31):
        for x in range(2, 14):
            if y == 30 and x in (2, 13):
                continue
            if y == 27:
                if x in (2, 3):
                    col = cream[4]
                elif x <= 8:
                    col = conc[4] if x <= 5 else ibushi[4]
                elif x in (12, 13):
                    col = straw[2]
                else:
                    col = pave[3]
            elif x == 2:
                col = stone[3] if y == 28 else soil[2]
            elif x == 13 or y == 30:
                col = kuro[0]
            elif y == 29 and x in (3, 4):
                # Highland dust & moss accent on NW plinth foot
                col = fol[3] if x == 3 else moss[3]
            elif y == 29 and x in (10, 11):
                col = earth[2] if x == 10 else soil[1]
            else:
                col = pave[3] if x <= 5 else (pave[2] if x <= 9 else kuro[2])
            cv.set(x, y, col)

    # Upper plinth step & bronze moulding collar (y=25..26, x=3..12)
    for x in range(3, 13):
        cv.set(x, 25, cream[4] if x <= 6 else (straw[3] if x <= 9 else flag[2]))
        cv.set(x, 26, pave[3] if x <= 6 else (kuro[2] if x <= 10 else kuro[0]))
    # Tiny moss cushion on left step
    cv.set(3, 28, fol[4])
    cv.set(4, 28, moss[4])

    # --- Step 3: Tapered Carved Stone Pillar with Sheikah Eye Emblem (y=17..24, x=4..11) ---
    for y in range(17, 25):
        for x in range(4, 12):
            if x == 4:
                # Left sunlit bronze/stone rib
                col = cream[3] if y in (18, 23) else ibushi[4]
            elif x == 11:
                col = straw[1] if y in (18, 23) else kuro[0]
            elif y == 17:
                # Under-bowl shadow neck ring
                col = teal[2] if (lit and 6 <= x <= 9) else kuro[0]
            elif 19 <= y <= 23 and 6 <= x <= 9:
                # Carved Sheikah Eye / Teardrop Emblem on pillar front!
                if y == 20 and x in (7, 8):
                    col = coolw[5] if lit else stone[3]
                elif (y == 20 and x in (6, 9)) or (y in (19, 21) and x in (7, 8)):
                    col = glass[5] if lit else straw[3]
                elif y == 22 and x in (7, 8):
                    # Single Sheikah tear drop below eye
                    col = teal[4] if lit else cream[2]
                else:
                    col = tile[1] if lit else asph[1]
            else:
                col = pave[3] if x == 5 else (kuro[2] if x <= 9 else kuro[1])
            cv.set(x, y, col)

    # --- Step 4: Flared 3/4 Ancient Stone & Bronze Lantern Bowl + Twin Horn Prongs (y=9..16) ---
    # Bowl body (y=12..16, x=2..13)
    for y in range(12, 17):
        x0 = 3 if y == 16 else 2
        x1 = 12 if y == 16 else 13
        for x in range(x0, x1 + 1):
            if y == 16:
                col = straw[3] if x <= 6 else (flag[2] if x <= 9 else kuro[0])
            elif y == 15:
                # Lower bronze scroll band around cauldron belly
                col = cream[4] if x <= 5 else (straw[3] if x <= 9 else (straw[1] if x < 13 else kuro[0]))
            elif x == x0:
                col = ibushi[5] if y <= 13 else conc[3]
            elif x == x1:
                col = kuro[1] if y == 12 else kuro[0]
            elif y in (12, 13) and 4 <= x <= 11:
                # 3/4 Elliptical Recessed Brazier Fire Basin Interior!
                if lit:
                    if y == 12 and 6 <= x <= 9:
                        col = white[6] if x in (7, 8) else coolw[5]
                    elif 5 <= x <= 10:
                        col = glass[6] if y == 12 else teal[4]
                    else:
                        col = blue[3]
                else:
                    # Cold unlit dark stone & charred ash basin waiting to be lit!
                    if y == 12 and x in (6, 7):
                        col = cha[2]
                    elif y == 13 and x in (7, 8):
                        col = cha[1]
                    elif x in (4, 11):
                        col = stone[1] if x == 4 else kuro[0]
                    else:
                        col = asph[0] if (x + y) % 2 == 0 else kuro[1]
            elif y == 12:
                # Rim top plane
                col = glass[4] if lit else (cream[4] if x < 8 else straw[2])
            else:
                # y == 14 front curved stone lip of bowl
                if lit and 6 <= x <= 9:
                    col = glass[4] if x <= 7 else teal[2]
                else:
                    col = conc[3] if x <= 5 else (pave[2] if x <= 9 else kuro[2])
            cv.set(x, y, col)

    # North back rim of 3/4 bowl (y=11, x=3..12)
    for x in range(3, 13):
        if lit and 4 <= x <= 11:
            pass  # Flame covers center of back rim
        else:
            cv.set(x, 11, ibushi[4] if x <= 6 else (pave[3] if x <= 9 else flag[1]))
    if not lit:
        # Crisp 3/4 elliptical north rim + subtle bronze clips on unlit bowl
        for x in range(4, 12):
            cv.set(x, 11, conc[4] if x <= 6 else (pave[3] if x <= 9 else pave[2]))
        cv.set(5, 11, cream[3])
        cv.set(10, 11, straw[3])
        # Subtle dormant rune groove glint on unlit rim
        cv.set(7, 14, tile[2])
        cv.set(8, 14, tile[1])

    # Twin Iconic Curved Sheikah Horn Prongs cradling the bowl (x=1..2 and x=13..14, y=8..13)
    left_horn = [
        (2, 8, glass[5] if lit else cream[4]),
        (1, 9, ibushi[5]), (2, 9, glass[4] if lit else cream[3]),
        (1, 10, conc[4]),  (2, 10, teal[3] if lit else straw[3]),
        (1, 11, pave[3]),  (2, 11, pave[2]),
        (1, 12, pave[2]),
        (1, 13, kuro[1]),
    ]
    right_horn = [
        (13, 8, teal[4] if lit else straw[3]),
        (13, 9, teal[3] if lit else straw[2]), (14, 9, pave[3]),
        (13, 10, blue[2] if lit else flag[2]), (14, 10, pave[2]),
        (13, 11, kuro[2]),                     (14, 11, kuro[1]),
                                               (14, 12, kuro[0]),
                                               (14, 13, kuro[0]),
    ]
    for hx, hy, hcol in left_horn + right_horn:
        cv.set(hx, hy, hcol)

    # --- Step 5: Vivid Blazing Cyan-Blue Ancient Flame (lit state only, y=1..12) ---
    if lit:
        # Layered pixel-sculpted multi-tongue ancient blue fire!
        # Outer cobalt/navy/deep-teal fire aura (zero harsh black outline on fire!)
        flame_rows: dict[int, list[tuple[int, RGBA]]] = {
            1: [(8, glass[5]), (6, blue[3])],
            2: [(7, blue[3]), (8, glass[6]), (9, teal[3])],
            3: [(5, blue[2]), (6, teal[4]), (7, glass[6]), (8, coolw[5]), (9, teal[4]), (10, navy[2])],
            4: [(5, blue[3]), (6, glass[5]), (7, coolw[5]), (8, glass[6]), (9, glass[5]), (10, blue[3]), (11, navy[2])],
            5: [(4, navy[2]), (5, blue[4]), (6, teal[4]), (7, coolw[5]), (8, white[6]), (9, glass[5]), (10, teal[3]), (11, blue[2])],
            6: [(4, blue[2]), (5, teal[3]), (6, glass[6]), (7, white[6]), (8, white[6]), (9, coolw[5]), (10, teal[4]), (11, blue[3]), (12, navy[1])],
            7: [(3, navy[2]), (4, blue[3]), (5, teal[4]), (6, coolw[5]), (7, white[6]), (8, white[6]), (9, glass[6]), (10, teal[4]), (11, blue[3]), (12, navy[2])],
            8: [(3, blue[2]), (4, teal[3]), (5, glass[5]), (6, coolw[5]), (7, white[6]), (8, white[6]), (9, coolw[5]), (10, glass[5]), (11, teal[3]), (12, blue[2])],
            9: [(3, teal[1]), (4, blue[3]), (5, teal[4]), (6, glass[6]), (7, white[6]), (8, white[6]), (9, coolw[5]), (10, glass[5]), (11, blue[3]), (12, teal[1])],
            10: [(4, blue[2]), (5, teal[3]), (6, glass[6]), (7, coolw[5]), (8, white[6]), (9, glass[6]), (10, teal[4]), (11, blue[2])],
            11: [(4, teal[2]), (5, glass[4]), (6, coolw[5]), (7, white[6]), (8, white[6]), (9, coolw[5]), (10, glass[4]), (11, teal[2])],
        }
        for fy, row_pts in flame_rows.items():
            for fx, fcol in row_pts:
                cv.set(fx, fy, fcol)
        # Detached floating ember sparks
        cv.set(4, 2, glass[4])
        cv.set(11, 2, teal[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4x Visual QA Sheet — Assembled Full-Height Sheikah Tower + All 7 Pieces + RPG Character
# ---------------------------------------------------------------------------
def build_qa_sheet(
    verified: dict[str, tuple[Image.Image, object]],
    ramps: Ramps,
    out_path: Path,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    w1, h1 = 336, 224
    lawn = ramps["lawn"]
    moss = ramps["moss"]
    bg = Image.new("RGBA", (w1, h1), lawn[2])
    bg_px = bg.load()

    # Low-contrast Beodeul-style clustered meadow turf with subtle 16px grid markers
    for y in range(h1):
        for x in range(w1):
            if x % 16 == 0 and y % 16 == 0:
                bg_px[x, y] = lawn[1]
                continue
            h = hash2d(x // 3, y // 2, 91)
            if h < 16:
                bg_px[x, y] = lawn[3]
            elif h < 26:
                bg_px[x, y] = moss[3]
            elif h > 86:
                bg_px[x, y] = lawn[1]

    char_im: Image.Image | None = None
    if CHARSET_PATH.exists():
        sheet = Image.open(CHARSET_PATH).convert("RGBA")
        # Front-facing standing character frame (24x32)
        char_im = sheet.crop((24, 0, 48, 32))

    im_base = verified["sheikah-tower-base.png"][0]
    im_shaft = verified["sheikah-tower-shaft.png"][0]
    im_top = verified["sheikah-tower-top.png"][0]
    im_turret = verified["guardian-turret-wreck.png"][0]
    im_buried = verified["guardian-buried-head.png"][0]
    im_lit = verified["blue-flame-brazier-lit.png"][0]
    im_unlit = verified["blue-flame-brazier-unlit.png"][0]

    # --- Left Showcase: Assembled Full-Height Towers! ---
    # 1) Standard 3-module stack (base + 1x shaft + top = 64x144) at x=8, y=64
    #    Painter's order bottom-to-top or top-to-bottom? In 3/4 RPG stacking, base sits on ground,
    #    shaft rises above (y-48), top crowns summit (y-96): exact abutting 48px vertical modules!
    bg.alpha_composite(im_base, (8, 160))
    bg.alpha_composite(im_shaft, (8 + 8, 112))
    bg.alpha_composite(im_top, (8, 64))

    # 2) Tall 4-module stack (base + 2x shaft + top = 64x192) at x=84, y=16
    #    Proves shaft-to-shaft vertical tiling + base-to-shaft + shaft-to-top simultaneously!
    bg.alpha_composite(im_base, (84, 160))
    bg.alpha_composite(im_shaft, (84 + 8, 112))
    bg.alpha_composite(im_shaft, (84 + 8, 64))
    bg.alpha_composite(im_top, (84, 16))

    if char_im is not None:
        bg.alpha_composite(char_im, (62, 174))

    # --- Right Showcase: All 7 Individual Pieces ---
    # Row 1 (Tower Modules separated): y=32
    bg.alpha_composite(im_top, (164, 32))
    bg.alpha_composite(im_shaft, (236, 32))
    bg.alpha_composite(im_base, (164, 96))
    if char_im is not None:
        bg.alpha_composite(char_im, (236, 110))

    # Row 2 (Guardian Wrecks & Blue Flame Braziers): y=168
    bg.alpha_composite(im_turret, (164, 168))
    bg.alpha_composite(im_buried, (212, 168))
    bg.alpha_composite(im_lit, (260, 168))
    bg.alpha_composite(im_unlit, (286, 168))
    if char_im is not None:
        bg.alpha_composite(char_im, (308, 168))

    qa4x = bg.resize((w1 * scale, h1 * scale), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(qa4x)

    def c_str(name: str) -> str:
        return f"{verified[name][1].unique_colors}c"

    labels = [
        (8 * 4, 52 * 4, "Stack 1x (64x144)"),
        (84 * 4, 4 * 4, "Stack 2x (64x192)"),
        (164 * 4, 20 * 4, f"3. tower-top 64x48 ({c_str('sheikah-tower-top.png')})"),
        (236 * 4, 20 * 4, f"2. tower-shaft 48x48 ({c_str('sheikah-tower-shaft.png')})"),
        (164 * 4, 84 * 4, f"1. tower-base 64x48 ({c_str('sheikah-tower-base.png')})"),
        (160 * 4, 156 * 4, f"4. turret {c_str('guardian-turret-wreck.png')}"),
        (208 * 4, 156 * 4, f"5. buried {c_str('guardian-buried-head.png')}"),
        (256 * 4, 156 * 4, f"6. lit {c_str('blue-flame-brazier-lit.png')}"),
        (282 * 4, 156 * 4, f"7. unlit {c_str('blue-flame-brazier-unlit.png')}"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 1, ly + 1), text, fill=(20, 18, 31, 255))
        draw.text((lx, ly), text, fill=(252, 250, 244, 255))

    qa4x.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sheikah-tower-base.png", build_sheikah_tower_base(ramps)),
        ("sheikah-tower-shaft.png", build_sheikah_tower_shaft(ramps)),
        ("sheikah-tower-top.png", build_sheikah_tower_top(ramps)),
        ("guardian-turret-wreck.png", build_guardian_turret_wreck(ramps)),
        ("guardian-buried-head.png", build_guardian_buried_head(ramps)),
        ("blue-flame-brazier-lit.png", build_blue_flame_brazier(ramps, lit=True)),
        ("blue-flame-brazier-unlit.png", build_blue_flame_brazier(ramps, lit=False)),
    ]

    verified: dict[str, tuple[Image.Image, object]] = {}
    all_ok = True
    for fname, im in specs:
        out_p = OUT_DIR / fname
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        verified[fname] = (im, rep)
        color_ok = 28 <= rep.unique_colors <= 50
        status = "PASS" if (rep.ok and color_ok) else "FAIL"
        print(
            f"{fname:28s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"{status}"
        )
        if not rep.ok or not color_ok:
            if not color_ok:
                print(f"  -> color count {rep.unique_colors} outside target [28..50]")
            if rep.errors:
                print(f"  -> errors: {rep.errors}")
            all_ok = False

    build_qa_sheet(verified, ramps, QA_SHEET_PATH)
    print(f"QA sheet -> {QA_SHEET_PATH}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
