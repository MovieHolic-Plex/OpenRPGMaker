#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 1 (Sheikah Ancient Landmarks).

Crafts 4 Hero 3/4 Top-Down Sprites locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0px`):
  1. sheikah-shrine-cyan.png   (48x64, 3x4 tiles)
  2. sheikah-shrine-orange.png (48x64, 3x4 tiles)
  3. decayed-guardian.png      (48x32, 3x2 tiles)
  4. sheikah-pedestal.png      (32x32, 2x2 tiles)
Plus 4x QA sheet `_qa_b1_4x.png` on a meadow-green backdrop with 24x32 RPG character scale reference.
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
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b1_sheikah"
)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {k: [hex_to_rgba(c) for c in v] for k, v in raw.items()}


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        im.putdata([c for row in self.px for c in row])
        return im


def hash2d(x: int, y: int, seed: int = 17) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n & 0x7FFFFFFF) % 97


def draw_moss_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    ramps: dict[str, list[tuple[int, int, int, int]]],
    size: int = 2,
    lush: bool = False,
) -> None:
    """Hand-clustered 2-5px organic moss cushion with NW highlight & dark underside."""
    moss = ramps["moss"]
    fol = ramps["foliage"]
    if size == 1:
        for dx, dy, col in (
            (0, 0, fol[4] if lush else moss[4]),
            (1, 0, fol[3] if lush else moss[2]),
            (0, 1, fol[1] if lush else moss[1]),
        ):
            if cv.get(cx + dx, cy + dy)[3] == 255:
                cv.set(cx + dx, cy + dy, col)
        return
    pattern = [
        (-1, -1, fol[5] if lush else moss[4]),
        (0, -1, fol[4] if lush else moss[3]),
        (-1, 0, fol[5] if lush else moss[4]),
        (0, 0, fol[4] if lush else moss[3]),
        (1, 0, fol[3] if lush else moss[2]),
        (-1, 1, fol[2] if lush else moss[2]),
        (0, 1, fol[1] if lush else moss[1]),
        (1, 1, fol[1] if lush else moss[0]),
    ]
    if size >= 3:
        pattern.extend([
            (-2, 0, fol[4] if lush else moss[3]),
            (-2, 1, fol[2] if lush else moss[1]),
            (2, 0, fol[3] if lush else moss[2]),
            (2, 1, fol[1] if lush else moss[1]),
            (0, 2, fol[0] if lush else moss[0]),
            (1, 2, fol[1] if lush else moss[1]),
        ])
    for dx, dy, col in pattern:
        if cv.get(cx + dx, cy + dy)[3] == 255:
            cv.set(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1 & 2. Sheikah Shrine (Activated Cyan & Unactivated Orange) — 48x64
# ---------------------------------------------------------------------------
def build_sheikah_shrine(
    ramps: dict[str, list[tuple[int, int, int, int]]],
    activated: bool,
) -> Image.Image:
    cv = Canvas(48, 64)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    conc = ramps["concrete"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    ink = ramps["ink"]
    asph = ramps["asphalt"]
    midori = ramps["midori"]

    if activated:
        g_deep = ramps["teal"][0]        # #0c2a34
        g_bloom1 = ramps["tile"][1]      # #2c3858
        g_bloom2 = ramps["teal"][1]      # #144a50
        g_mid1 = ramps["glass"][3]       # #346a86
        g_mid2 = ramps["teal"][3]        # #3c9888
        g_bright1 = ramps["teal"][4]     # #6cbca0
        g_bright2 = ramps["glass"][5]    # #86b8c8
        g_core = ramps["glass"][6]       # #c4e0e4
        g_spark = ramps["coolwhite"][5]  # #eef2f2
        g_portal_dark = ramps["glass"][0]
        g_portal_mid = ramps["blue"][2]
    else:
        g_deep = ramps["red"][0]         # #3a1030
        g_bloom1 = ramps["orange"][0]    # #4a2028
        g_bloom2 = ramps["orange"][1]    # #783420
        g_mid1 = ramps["rooftile"][3]    # #a04a38
        g_mid2 = ramps["orange"][2]      # #a85420
        g_bright1 = ramps["orange"][3]   # #d07a2c
        g_bright2 = ramps["orange"][4]   # #e8a448
        g_core = ramps["orange"][5]      # #f6cc7c
        g_spark = ramps["yellow"][5]     # #f8eca0
        g_portal_dark = ramps["brick"][0]
        g_portal_mid = ramps["red"][2]

    cx = 23.5

    # --- Step 1: Grounded SE Cast Shadow ---
    for y in range(47, 63):
        for x in range(4, 47):
            dx = (x - 26.2) / 19.8
            dy = (y - 54.4) / 7.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.78 else ink[0])

    # --- Step 2: Circular Carved Basalt Pedestal Base (3/4 foreshortened ellipse) ---
    base_cy = 51.5
    base_rx = 20.2
    base_ry = 7.4
    for y in range(45, 62):
        for x in range(3, 45):
            dx = (x - cx) / base_rx
            if abs(dx) > 1.0:
                continue
            y_front_arc = base_cy + base_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y_front_arc - 0.5 <= y <= y_front_arc + 3.0:
                ang_idx = int((dx + 1.05) * 6.0)
                is_joint = abs(((dx + 1.05) * 6.0) - ang_idx) < 0.08
                if y >= y_front_arc + 2.1 or abs(dx) > 0.94:
                    col = kuro[0]
                elif is_joint:
                    col = kuro[1]
                else:
                    if dx < -0.35:
                        col = pave[3] if y < y_front_arc + 1.1 else pave[2]
                    elif dx < 0.25:
                        col = pave[2] if y < y_front_arc + 1.1 else pave[1]
                    else:
                        col = pave[1] if y < y_front_arc + 1.1 else kuro[1]
                cv.set(x, y, col)

    for y in range(43, 60):
        for x in range(3, 45):
            dx = (x - cx) / base_rx
            dy = (y - base_cy) / base_ry
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                ang = math.atan2(dy, dx)
                spoke = abs(((ang + math.pi) / (2 * math.pi) * 12.0) % 1.0 - 0.5) < 0.055
                ring_groove = 0.78 <= r <= 0.83
                light = -0.65 * dx - 0.55 * dy
                if r > 0.94:
                    col = ibushi[4] if light > 0.15 else (pave[2] if light > -0.2 else kuro[0])
                elif spoke or ring_groove:
                    col = kuro[1] if light < 0 else pave[1]
                elif r > 0.83:
                    col = conc[4] if light > 0.25 else (pave[3] if light > -0.15 else pave[1])
                else:
                    h = hash2d(x // 2, y // 2, 31)
                    if light > 0.22:
                        col = pave[4] if h > 30 else ibushi[4]
                    elif light > -0.15:
                        col = pave[3] if h > 40 else flag[2]
                    else:
                        col = pave[1] if h > 35 else kuro[2]
                cv.set(x, y, col)

    # --- Step 3: Tapered Hexagonal / Bell-Shaped Ancient Basalt Spire Body ---
    def spire_half_width(y: int) -> float:
        if y >= 49:
            return 16.8
        if y >= 40:
            t = (y - 40) / 9.0
            return 15.6 + 1.2 * t
        if y >= 28:
            t = (y - 28) / 12.0
            return 13.0 + 2.6 * (t ** 0.9)
        if y >= 17:
            t = (y - 17) / 11.0
            return 9.8 + 3.2 * t
        if y >= 9:
            t = (y - 9) / 8.0
            return 7.6 + 2.2 * t
        t = max(0.0, (y - 2) / 7.0)
        return 4.4 + 3.2 * (t ** 0.75)

    # Collar bands placed cleanly at 14.5 (neck), 26.2 (above arch, leaving y=18..26 clear for Sheikah Eye!), 37.5, 46.5
    collar_centers = (14.5, 26.2, 37.5, 46.5)

    for y in range(3, 51):
        hw = spire_half_width(y)
        x_min = int(math.floor(cx - hw))
        x_max = int(math.ceil(cx + hw))
        for x in range(x_min, x_max + 1):
            u = (x - cx) / max(1.0, hw)
            if abs(u) > 1.0:
                continue

            # Twin-fin pierced crown notch at apex (y=3..6)
            if y <= 6:
                notch_w = 0.42 - (y - 3) * 0.08
                if abs(u) < notch_w and y <= 5:
                    continue

            curve_dy = 2.5 * math.sqrt(max(0.0, 1.0 - u * u))
            yv = y - curve_dy

            in_collar_top = False
            in_collar_face = False
            in_collar_under = False
            active_cc = 0.0
            for cc in collar_centers:
                d_col = yv - cc
                if -0.85 <= d_col < 0.25:
                    in_collar_top = True
                    active_cc = cc
                    break
                elif 0.25 <= d_col < 1.75:
                    in_collar_face = True
                    active_cc = cc
                    break
                elif 1.75 <= d_col < 2.65:
                    in_collar_under = True
                    active_cc = cc
                    break

            # Crisp material-colored outer silhouette contour (1px dark slate border)
            if abs(u) >= 0.90 or (y == 3) or (y == 50 and abs(u) > 0.45):
                col = kuro[1] if (u < -0.25 and y > 6) else kuro[0]
                cv.set(x, y, col)
                continue

            # 3/4 top crown dome bevel (y=3..10)
            if y <= 10 and abs(u) < 0.84:
                top_light = -0.55 * u + (10.5 - y) * 0.14
                if top_light > 0.45:
                    col = ibushi[5]
                elif top_light > 0.18:
                    col = kuro[5]
                elif top_light > -0.08:
                    col = kuro[4]
                else:
                    col = kuro[2]
                cv.set(x, y, col)
                continue

            if in_collar_top:
                if u < -0.32:
                    col = cream[3] if hash2d(x, y, 7) > 35 else straw[4]
                elif u < 0.30:
                    col = straw[3] if hash2d(x, y, 7) > 35 else ibushi[4]
                else:
                    col = flag[2]
                cv.set(x, y, col)
                continue

            if in_collar_face:
                dentil = (x + int(active_cc)) % 3 == 0
                if u < -0.32:
                    col = straw[3] if not dentil else flag[3]
                elif u < 0.32:
                    col = flag[3] if not dentil else straw[2]
                else:
                    col = flag[1] if not dentil else straw[1]
                cv.set(x, y, col)
                continue

            if in_collar_under:
                cv.set(x, y, kuro[0] if u > -0.2 else kuro[1])
                continue

            # Hexagonal 3/4 Faceted Dark Basalt Body (clean 2-4px block clusters so glowing runes pop!)
            course = int((yv + 20.0) // 4.5)
            is_h_mortar = abs(((yv + 20.0) % 4.5) - 0.2) < 0.32 and hash2d(x // 2, course, 19) > 35
            is_v_mortar = ((x + (course % 2) * 4) % 8 == 0) and hash2d(x, course, 23) > 30
            h_tex = hash2d(x // 2, y // 2, 41)

            if u < -0.78:
                # Subtle NW stone bevel highlight just inside the left contour
                col = kuro[5] if h_tex > 35 else ibushi[4]
            elif u < -0.34:
                if is_h_mortar or is_v_mortar:
                    col = kuro[1]
                else:
                    col = kuro[3] if h_tex > 35 else (kuro[4] if h_tex > 12 else midori[1])
            elif u <= 0.34:
                # Deep carved frieze & center basalt facet
                if is_h_mortar or is_v_mortar:
                    col = kuro[1]
                else:
                    col = kuro[2] if h_tex > 30 else asph[2]
            else:
                if is_h_mortar or is_v_mortar:
                    col = kuro[0]
                else:
                    col = kuro[1] if h_tex > 35 else asph[1]

            cv.set(x, y, col)

    # --- Step 4: Intricate Glowing Lattice Runes (Crest Cage + Flank Conduits + Crisp Sheikah Eye) ---
    # 4A. Upper Pierced Spire Crest Energy Core (y=6..14, x=18..29)
    for y in range(6, 15):
        hw_crest = 5.2 - abs(y - 10.2) * 0.55
        for x in range(int(cx - hw_crest), int(cx + hw_crest) + 1):
            du = abs(x - cx) / max(1.0, hw_crest)
            is_rib = ((x + y) % 3 == 0) and du > 0.30 and y not in (9, 10, 11)
            if is_rib:
                cv.set(x, y, straw[2] if x < cx else flag[1])
            else:
                if du < 0.32 and 8 <= y <= 12:
                    cv.set(x, y, g_spark if (x + y) % 2 == 0 else g_core)
                elif du < 0.64:
                    cv.set(x, y, g_bright2 if y < 12 else g_bright1)
                else:
                    cv.set(x, y, g_mid2 if x < cx else g_bloom2)

    for side in (-1, 1):
        hx = int(cx + side * 4.5)
        cv.set(hx, 4, straw[3] if side < 0 else flag[2])
        cv.set(hx, 5, g_bright2)
        cv.set(hx, 6, g_core)

    # 4B. Flank Interlocking Diamond/Scroll Lattice Runes (kept cleanly inside spire borders!)
    for y in range(16, 48):
        hw = spire_half_width(y)
        for side in (-1, 1):
            c_outer = cx + side * (hw * 0.67)
            c_inner = cx + side * (hw * 0.47)
            phase = (y - 16) % 6
            # Crisp diagonal diamond lattice steps instead of noisy float sine
            off = (0, 1, 1, 0, -1, -1)[phase]
            rx1 = int(round(c_outer + side * off * 0.6))
            rx2 = int(round(c_inner - side * off * 0.6))

            # Darkened carved channel border + subtle bloom so glowing lattice pops cleanly
            for bx in (rx1 - 1, rx1 + 1, rx2 - 1, rx2 + 1):
                x_lim_l = int(math.ceil(cx - hw)) + 1
                x_lim_r = int(math.floor(cx + hw)) - 1
                if x_lim_l < bx < x_lim_r and cv.get(bx, y)[3] == 255:
                    cur = cv.get(bx, y)
                    if cur in (kuro[1], kuro[2], kuro[3], kuro[4], asph[1], asph[2]):
                        cv.set(bx, y, g_bloom1 if side > 0 else g_bloom2)

            x_lim_l = int(math.ceil(cx - hw)) + 1
            x_lim_r = int(math.floor(cx + hw)) - 1
            if x_lim_l < rx1 < x_lim_r:
                is_node = (phase in (0, 3))
                cv.set(rx1, y, g_core if is_node else (g_bright2 if side < 0 else g_bright1))
            if x_lim_l < rx2 < x_lim_r and y < 44:
                is_node = (phase == 0)
                cv.set(rx2, y, g_bright2 if is_node else g_mid2)
                if is_node and abs(rx1 - rx2) >= 2:
                    cv.set((rx1 + rx2) // 2, y, g_core)

    # 4C. Unobstructed Carved Sheikah Eye Medallion on Dedicated Upper Frieze (y=18..27, cx=23.5)
    # Dark recessed stone tablet behind eye so the emblem reads unmistakably at 1x!
    for ey in range(18, 27):
        for ex in range(18, 30):
            if abs(ex - 23.5) + abs(ey - 22.5) * 1.2 <= 6.2:
                cv.set(ex, ey, kuro[0] if ex > 23 else kuro[1])
    # Almond eye lids (x=19..28, y=21..24)
    for ex, ey, col in (
        (19, 22, g_mid2), (20, 21, g_bright1), (21, 20, g_bright2), (22, 20, g_core),
        (25, 20, g_core), (26, 20, g_bright2), (27, 21, g_bright1), (28, 22, g_mid2),
        (20, 23, g_mid2), (21, 24, g_bright1), (22, 24, g_bright2),
        (25, 24, g_bright2), (26, 24, g_bright1), (27, 23, g_mid2),
    ):
        cv.set(ex, ey, col)
    # Glowing Sheikah Pupil (x=23..24, y=21..23)
    for px, py, col in (
        (23, 21, g_core), (24, 21, g_bright2),
        (22, 22, g_deep), (23, 22, g_spark), (24, 22, g_core), (25, 22, g_deep),
        (23, 23, g_bright2), (24, 23, g_bright1),
    ):
        cv.set(px, py, col)
    # Three upper eyelashes + lower teardrop
    for lx, ly in ((20, 19), (23, 18), (24, 18), (27, 19)):
        cv.set(lx, ly, straw[3] if lx <= 23 else flag[3])
    cv.set(23, 25, g_bright2)
    cv.set(24, 25, g_mid2)
    cv.set(23, 26, g_spark)
    cv.set(24, 26, g_core)

    # --- Step 5: Recessed Arched Entry Portal with Tapered Arched Energy Veil ---
    for y in range(29, 53):
        for x in range(13, 35):
            dx = x - cx
            if y < 38:
                arch_hw = 10.6 * math.sqrt(max(0.0, 1.0 - ((38.0 - y) / 9.4) ** 1.75))
            else:
                arch_hw = 10.6
            if abs(dx) > arch_hw + 0.6:
                continue

            dist_from_edge = arch_hw - abs(dx)
            if dist_from_edge < 1.0 or (y == 29 and abs(dx) <= 3):
                cv.set(x, y, conc[4] if (dx < 0 and y < 35) else kuro[0])
            elif dist_from_edge < 2.3:
                if y < 33 and dx < 1:
                    cv.set(x, y, straw[4])
                elif dx < 0:
                    cv.set(x, y, straw[3] if y % 3 != 0 else flag[4])
                else:
                    cv.set(x, y, flag[2] if y % 3 != 0 else straw[1])
            elif dist_from_edge < 3.4:
                is_pulse = (y + abs(int(dx))) % 3 == 0
                cv.set(x, y, g_core if is_pulse else g_bright1)
            elif dist_from_edge < 4.7:
                cv.set(x, y, g_bloom2 if dx > 0 else kuro[1])
            else:
                # Deep recessed sanctuary interior with arched mystical energy veil & inner altar glow!
                max_in = max(1.0, arch_hw - 4.7)
                inner_u = abs(dx) / max_in
                vert_t = max(0.0, (y - 34.0) / 16.0)  # 0 at arch crown -> 1 at floor
                # Tapered pointed-arch energy veil width widens gracefully toward threshold floor
                veil_w = 0.22 + 0.52 * (vert_t ** 1.15)
                if y >= 50:
                    # Glowing sanctuary floor spill
                    cv.set(x, y, g_spark if inner_u < 0.25 else (
                        g_core if inner_u < 0.55 else (g_bright1 if inner_u < 0.82 else g_bloom2)
                    ))
                elif inner_u <= veil_w and y >= 35:
                    # Soft arched glowing energy curtain with delicate ancient rune ripples
                    core_ratio = inner_u / max(0.15, veil_w)
                    ripple = ((y + int(abs(dx))) % 3 == 0)
                    if core_ratio < 0.35 and vert_t > 0.35:
                        cv.set(x, y, g_spark if (vert_t > 0.72 and ripple) else g_core)
                    elif core_ratio < 0.68:
                        cv.set(x, y, g_bright2 if ripple else g_bright1)
                    else:
                        cv.set(x, y, g_mid2 if vert_t > 0.4 else g_portal_mid)
                else:
                    # Deep obsidian chamber shadow around the glowing veil
                    cv.set(x, y, g_deep if (inner_u < veil_w + 0.22 and y > 36) else (
                        g_portal_dark if y > 38 else kuro[0]
                    ))

    # --- Step 6: Stepped Stone Stair Threshold & Flanking Cheek-Blocks ---
    steps = [
        (51, 52, 17, 30),
        (53, 54, 16, 31),
        (55, 57, 16, 31),
        (58, 60, 17, 30),
    ]
    for s_idx, (y0, y1, sx0, sx1) in enumerate(steps):
        for y in range(y0, y1 + 1):
            is_tread = (y == y0)
            for x in range(sx0, sx1 + 1):
                dx_c = abs(x - cx)
                if x in (sx0, sx1):
                    cv.set(x, y, kuro[1] if x == sx0 else kuro[0])
                elif is_tread:
                    if s_idx <= 1 and dx_c < 3.6:
                        cv.set(x, y, g_bright2 if s_idx == 0 else g_mid1)
                    elif x < cx:
                        cv.set(x, y, conc[4] if s_idx % 2 == 0 else pave[4])
                    else:
                        cv.set(x, y, pave[3] if s_idx % 2 == 0 else pave[2])
                else:
                    cv.set(x, y, pave[1] if x < cx else kuro[1])
    cv.hline(17, 30, 61, kuro[0])

    for bx0, bx1, is_left in ((13, 16, True), (31, 34, False)):
        for y in range(49, 59):
            for x in range(bx0, bx1 + 1):
                if y == 49:
                    cv.set(x, y, straw[4] if is_left else straw[3])
                elif y == 50:
                    cv.set(x, y, conc[4] if x < (bx0 + bx1) / 2 else pave[2])
                elif y in (53, 54) and x in (bx0 + 1, bx0 + 2):
                    cv.set(x, y, g_core if y == 53 else g_bright1)
                elif y == 58 or x in (bx0, bx1):
                    cv.set(x, y, kuro[1] if (x == bx0 and is_left) else kuro[0])
                else:
                    cv.set(x, y, pave[3] if x <= bx0 + 1 else kuro[2])

    # --- Step 7: Clustered Moss Cushions ---
    moss_spots = [
        (10, 39, 2),
        (36, 41, 2),
        (8, 49, 2),
        (38, 52, 2),
        (14, 56, 1),
    ]
    if not activated:
        moss_spots.extend([
            (15, 29, 2),
            (32, 27, 2),
            (7, 53, 3),
            (33, 56, 2),
            (17, 15, 1),
        ])
    for mx, my, msz in moss_spots:
        draw_moss_cluster(cv, mx, my, ramps, size=msz, lush=not activated)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. Decayed Guardian Stalker Wreck — 48x32 (3x2 tiles)
# ---------------------------------------------------------------------------
def build_decayed_guardian(
    ramps: dict[str, list[tuple[int, int, int, int]]],
) -> Image.Image:
    cv = Canvas(48, 32)
    kuro = ramps["kuro"]
    pave = ramps["pavement"]
    stone = ramps["stone"]
    flag = ramps["flagstone"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    soil = ramps["soil"]
    moss = ramps["moss"]
    fol = ramps["foliage"]
    pink = ramps["pink"]
    maple = ramps["maple"]
    white = ramps["white"]
    ink = ramps["ink"]
    midori = ramps["midori"]

    # --- Step 1: Grounded Cast Shadow beneath tilted wreck & sprawled legs ---
    for y in range(19, 31):
        for x in range(2, 47):
            d_body = ((x - 25.0) / 14.8) ** 2 + ((y - 25.4) / 4.6) ** 2
            d_lleg = ((x - 8.0) / 6.5) ** 2 + ((y - 25.5) / 3.0) ** 2
            d_rleg = ((x - 40.5) / 6.5) ** 2 + ((y - 24.8) / 3.0) ** 2
            d = min(d_body, d_lleg, d_rleg)
            if d <= 1.0:
                cv.set(x, y, kuro[0] if d < 0.74 else ink[0])

    def draw_accordion_leg(
        pts: list[tuple[float, float]],
        radii: list[float],
        claw_dir: int,
    ) -> None:
        samples: list[tuple[float, float, float, int]] = []
        seg_idx = 0
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
            for s in range(steps + 1):
                t = s / steps
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t, seg_idx))
                seg_idx += 1

        for sx, sy, sr, _ in samples:
            ir = int(math.ceil(sr + 1.0))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if math.hypot(dx, dy) <= sr + 0.75:
                        cv.set(int(round(sx + dx)), int(round(sy + dy)), kuro[0])

        for sx, sy, sr, s_i in samples:
            ring_is_bronze = ((s_i // 3) % 2 == 0)
            ir = int(math.ceil(sr))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if math.hypot(dx, dy) <= sr - 0.15:
                        px, py = int(round(sx + dx)), int(round(sy + dy))
                        light = (-0.6 * dx - 0.7 * dy) / max(1.0, sr)
                        if ring_is_bronze:
                            col = cream[4] if light > 0.30 else (straw[3] if light > -0.10 else flag[1])
                        else:
                            col = kuro[4] if light > 0.25 else (kuro[2] if light > -0.15 else kuro[1])
                        cv.set(px, py, col)

        kx, ky = int(round(pts[1][0])), int(round(pts[1][1]))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    if dx * dx + dy * dy >= 4:
                        cv.set(kx + dx, ky + dy, kuro[0])
                    elif dx + dy < 0:
                        cv.set(kx + dx, ky + dy, cream[4])
                    elif dx == 0 and dy == 0:
                        cv.set(kx + dx, ky + dy, midori[4])
                    else:
                        cv.set(kx + dx, ky + dy, straw[2])

        ex, ey = int(round(pts[-1][0])), int(round(pts[-1][1]))
        for prong_dy, prong_len in ((-1, 3), (1, 2)):
            for step in range(1, prong_len + 1):
                cx_p = ex + claw_dir * step
                cy_p = ey + prong_dy + (1 if step == prong_len else 0)
                cv.set(cx_p, cy_p, cream[3] if step < prong_len else straw[4])
                cv.set(cx_p, cy_p + 1, kuro[0])

    # Back-left broken leg stump + 2 sprawled foreground accordion legs
    draw_accordion_leg([(15.0, 15.0), (11.0, 12.5), (8.5, 14.0)], [1.8, 1.6, 1.3], -1)
    draw_accordion_leg([(14.0, 18.5), (7.5, 16.5), (3.8, 24.0)], [2.2, 2.0, 1.6], -1)
    draw_accordion_leg([(33.5, 19.0), (40.5, 16.2), (44.2, 23.5)], [2.2, 2.0, 1.6], +1)

    # --- Step 2: Tilted Domed Carved Stone/Bronze Chassis (Clean Cluster Shading + Deliberate Swirl Reliefs) ---
    cos_t = math.cos(0.17)
    sin_t = math.sin(0.17)
    pivot_x, pivot_y = 23.5, 15.0

    for y in range(2, 28):
        for x in range(10, 38):
            rx = x - pivot_x
            ry = y - pivot_y
            ux = rx * cos_t + ry * sin_t
            uy = -rx * sin_t + ry * cos_t

            ground_cut = 25.3 + 0.13 * (x - 23.5) + (0.6 if (x // 4) % 2 == 0 else 0.0)
            if y > ground_cut or uy < -11.8:
                continue
            elif uy < -3.3:
                t = (uy + 11.8) / 8.5
                hw = 4.6 + 4.9 * (t ** 0.52)
            elif uy < -0.9:
                # Deep recessed visor neck trench!
                hw = 8.2
            else:
                t = (uy + 0.9) / 12.2
                hw = 8.9 + 4.3 * (t ** 0.82)

            # Battle-fractured missing armor notch on right skirt
            if 3.8 <= uy <= 6.3 and ux > hw - 2.1:
                continue
            if abs(ux) > hw:
                continue

            u_norm = ux / max(1.0, hw)
            cyl_drop = 2.0 * math.sqrt(max(0.0, 1.0 - u_norm * u_norm))
            uy_34 = uy - cyl_drop

            # Material-colored outer contour
            if abs(ux) >= hw - 0.95 or uy < -10.9:
                cv.set(x, y, flag[2] if (u_norm < -0.35 and uy < -3.8) else kuro[0])
                continue

            # --- Zone A: 3/4 Upper Turret Dome Cap (clean concentric rings) ---
            if uy < -6.8:
                r_top = math.hypot(ux / 7.8, (uy + 8.8) / 2.6)
                light = -0.6 * u_norm - 0.35 * ((uy + 8.8) / 2.6)
                if 0.52 <= r_top <= 0.74:
                    col = cream[4] if light > 0.2 else (straw[3] if light > -0.2 else straw[1])
                elif r_top < 0.30:
                    col = kuro[3] if light > 0 else kuro[1]
                else:
                    col = stone[4] if light > 0.2 else (flag[3] if light > -0.15 else kuro[2])
                cv.set(x, y, col)
                continue

            # --- Zone B: Turret Cheek Armor & Curved Bronze Brow Lip ---
            if uy < -3.2:
                if uy > -4.5:
                    col = cream[4] if u_norm < -0.25 else (straw[3] if u_norm < 0.3 else flag[2])
                else:
                    col = kuro[4] if u_norm < -0.35 else (kuro[3] if u_norm < 0.22 else kuro[1])
                cv.set(x, y, col)
                continue

            # --- Zone C: Wide Deep Recessed Dark Visor Slit (uy in [-3.2, -0.7]) ---
            if uy < -0.7:
                cv.set(x, y, maple[0] if abs(ux + 0.3) < 4.2 else kuro[0])
                continue

            # --- Zone D: Flared Bell Torso with Crisp Ancient Swirl Relief Ribs (zero speckled noise!) ---
            # Clean architectural bronze bands at neck collar, mid-waist, and lower skirt
            is_neck_band = (-0.7 <= uy_34 < 0.65)
            is_lower_band = (4.8 <= uy_34 < 6.0)
            # Two deliberate symmetrical C-scroll / spiral relief medallions on left & right front plates
            d_scroll_l = math.hypot(ux + 4.2, uy_34 - 2.7)
            d_scroll_r = math.hypot(ux - 4.4, uy_34 - 2.7)
            is_scroll_ring = (1.6 <= d_scroll_l <= 2.7) or (1.6 <= d_scroll_r <= 2.7)
            is_center_rib = (abs(ux) <= 0.85 and 0.65 <= uy_34 <= 4.8)
            # Crisp diagonal battle crack across front-right armor plate
            is_crack = abs((ux - 1.2) - (uy - 3.0) * 0.75) < 0.45 and (1.2 <= uy <= 7.2)

            if is_crack:
                cv.set(x, y, kuro[0])
            elif is_neck_band or is_lower_band or is_scroll_ring or is_center_rib:
                if u_norm < -0.35:
                    col = cream[4] if is_neck_band else straw[4]
                elif u_norm < 0.28:
                    col = cream[3] if (is_neck_band or is_scroll_ring) else straw[3]
                else:
                    col = straw[2] if is_scroll_ring else flag[1]
                cv.set(x, y, col)
            else:
                # Smooth, chunky 3/4 bevel-shaded dark ancient obsidian-slate armor!
                if u_norm < -0.45:
                    col = kuro[4] if uy_34 < 3.5 else pave[2]
                elif u_norm < 0.20:
                    col = kuro[2] if uy_34 < 4.0 else kuro[3]
                else:
                    col = kuro[1]
                cv.set(x, y, col)

    # --- Step 3: Crisp Recessed Visor Trench & Glowing Pink/Magenta Eye Lens ---
    eye_x, eye_y = 23, 13
    # Ensure dark visor slit extends cleanly left & right of the eye housing so head & torso separate clearly
    for vx in range(16, 32):
        vy = 12 + (1 if vx > 25 else 0)
        if abs(vx - eye_x) >= 3:
            cv.set(vx, vy, kuro[0])
            cv.set(vx, vy + 1, ink[0] if vx < 23 else kuro[0])

    # Circular bronze eye bezel + luminous pink/magenta Sheikah lens
    for dx, dy, col in (
        (-2, -1, straw[3]), (-1, -2, cream[3]), (0, -2, straw[3]), (1, -2, straw[2]), (2, -1, flag[1]),
        (-2, 0, straw[3]),                                                            (2, 0, kuro[1]),
        (-2, 1, maple[1]),  (-1, 2, pink[1]),   (0, 2, pink[2]),   (1, 2, maple[1]),  (2, 1, kuro[0]),
    ):
        cv.set(eye_x + dx, eye_y + dy, col)
    for dx, dy, col in (
        (-1, -1, pink[3]), (0, -1, pink[5]),  (1, -1, pink[2]),
        (-1, 0, pink[4]),  (0, 0, white[6]),  (1, 0, pink[4]),
        (-1, 1, maple[2]), (0, 1, pink[3]),   (1, 1, maple[1]),
    ):
        cv.set(eye_x + dx, eye_y + dy, col)

    # --- Step 4: Half-Sunk Soil/Turf Rim + Chunky Multi-Lobed Moss Tufts & Creeping Vines ---
    for x in range(11, 37):
        gy = int(round(25.1 + 0.13 * (x - 23.5) + (0.6 if (x // 3) % 2 == 0 else 0.0)))
        if cv.get(x, gy - 1)[3] == 255:
            is_grass = ((x // 2) % 3 != 0)
            cv.set(x, gy, fol[4] if (is_grass and x < 24) else (moss[3] if is_grass else soil[2]))
            cv.set(x, gy + 1, fol[1] if is_grass else soil[0])
            if x in (13, 14, 19, 20, 27, 28):
                cv.set(x, gy - 1, fol[5] if x < 22 else moss[4])

    # Lush multi-lobed moss blanket across NW dome + creeping vine tendrils
    crown_moss = [
        (18, 3, fol[5]), (19, 3, fol[5]), (20, 3, fol[4]), (21, 3, moss[4]),
        (16, 4, fol[5]), (17, 4, fol[6]), (18, 4, fol[5]), (19, 4, fol[4]), (20, 4, fol[3]), (21, 4, fol[2]), (22, 4, moss[2]),
        (15, 5, fol[4]), (16, 5, fol[5]), (17, 5, fol[4]), (18, 5, fol[3]), (19, 5, fol[2]), (20, 5, fol[1]),
        (15, 6, fol[3]), (16, 6, fol[3]), (17, 6, fol[2]), (18, 6, fol[1]),
        # Vine trailing down left turret & torso
        (15, 7, fol[4]), (15, 8, fol[3]), (14, 9, fol[2]),
        (14, 15, fol[5]), (15, 15, fol[4]), (15, 16, fol[3]), (16, 16, moss[3]),
        (16, 17, fol[2]), (16, 18, fol[1]),
        # Right torso moss cushion & leg moss tufts
        (28, 17, moss[4]), (29, 17, fol[4]), (30, 17, fol[3]),
        (28, 18, moss[2]), (29, 18, fol[2]), (30, 18, fol[1]),
        (7, 14, fol[5]), (8, 14, fol[4]), (7, 15, fol[2]),
        (40, 14, moss[4]), (41, 14, fol[3]), (41, 15, fol[1]),
    ]
    for mx, my, mcol in crown_moss:
        cv.set(mx, my, mcol)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. Sheikah Pedestal & Slate Terminal Podium — 32x32 (2x2 tiles)
# ---------------------------------------------------------------------------
def build_sheikah_pedestal(
    ramps: dict[str, list[tuple[int, int, int, int]]],
) -> Image.Image:
    cv = Canvas(32, 32)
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
    tile = ramps["tile"]
    ink = ramps["ink"]

    cx, cy = 15.5, 19.2
    rx, ry = 13.4, 10.2

    # --- Step 1: Grounded SE Cast Shadow ---
    for y in range(11, 32):
        for x in range(3, 31):
            dx = (x - 16.8) / 13.6
            dy = (y - 20.6) / 10.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.set(x, y, kuro[0] if d2 < 0.84 else ink[0])

    # --- Step 2: Outer 3/4 Vertical Curb Riser on South Arc ---
    for y in range(18, 32):
        for x in range(2, 30):
            dx = (x - cx) / rx
            if abs(dx) > 1.0:
                continue
            y_arc = cy + ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y_arc - 0.4 <= y <= y_arc + 1.9:
                joint = int((dx + 1.05) * 4.5)
                is_j = abs(((dx + 1.05) * 4.5) - joint) < 0.09
                if y >= y_arc + 1.15 or abs(dx) > 0.93:
                    col = kuro[0]
                elif is_j:
                    col = kuro[1]
                else:
                    col = pave[2] if dx < -0.2 else (pave[1] if dx < 0.35 else kuro[1])
                cv.set(x, y, col)

    # --- Step 3: Circular Sunken Ancient Basalt Pad with Concentric Cyan Glyph Ring ---
    for y in range(8, 30):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            ang = math.atan2(dy, dx)
            oct_phase = ((ang + math.pi) / (2 * math.pi) * 8.0) % 1.0
            is_radial_joint = (oct_phase < 0.065 or oct_phase > 0.935)
            is_cardinal = (abs(x - cx) < 0.60 or abs(y - cy) < 0.60)
            light = -0.65 * dx - 0.55 * dy

            if r >= 0.93:
                col = ibushi[5] if light > 0.25 else (pave[2] if light > -0.15 else kuro[0])
            elif r >= 0.74:
                is_clasp = abs(((ang + math.pi) / (2 * math.pi) * 4.0 + 0.125) % 1.0 - 0.25) < 0.06
                if is_radial_joint:
                    col = kuro[1] if light < 0.1 else pave[1]
                elif is_clasp:
                    col = cream[3] if light > 0.15 else (straw[3] if light > -0.2 else flag[1])
                else:
                    col = conc[4] if light > 0.25 else (pave[3] if light > -0.15 else kuro[2])
            elif r >= 0.66:
                # 3/4 sunken vertical inner step!
                if dy < -0.05:
                    col = kuro[0] if dy < -0.35 else kuro[1]
                else:
                    col = glass[3] if not is_radial_joint else kuro[2]
            elif r >= 0.48:
                # Outer concentric glowing cyan glyph ring (8 carved rune arcs)
                if is_radial_joint:
                    col = kuro[1]
                else:
                    rune_mod = (x * 2 + y) % 3
                    if 0.54 <= r <= 0.61:
                        col = coolw[5] if rune_mod == 0 else (glass[6] if rune_mod == 1 else teal[4])
                    else:
                        col = teal[3] if rune_mod != 2 else glass[4]
            elif r >= 0.28:
                # Crisp dark basalt separator ring with 4 fine cyan cardinal rays!
                if is_cardinal and r >= 0.34:
                    col = teal[4]
                else:
                    col = kuro[1] if (x + y) % 2 == 0 else tile[0]
            elif r >= 0.16:
                # Crisp inner glowing cyan ring framing central eye!
                col = glass[6] if not is_radial_joint else teal[3]
            else:
                # Incandescent central Sheikah focal iris
                col = coolw[5] if r < 0.09 else teal[2]

            cv.set(x, y, col)

    # Podium cast shadow across NE quadrant of sunken pad
    for y in range(9, 16):
        for x in range(18, 25):
            if (x - 18) + (y - 10) <= 6 and (y - 9) >= (x - 19) * 0.4:
                cur = cv.get(x, y)
                if cur in (conc[4], pave[3], kuro[2]):
                    cv.set(x, y, kuro[1])
                elif cur in (teal[4], glass[6], coolw[5]):
                    cv.set(x, y, glass[3])

    # --- Step 4: Raised Sheikah Slate Terminal Podium on North Rim (x=10..21, y=1..14) ---
    for y in range(11, 15):
        for x in range(10, 22):
            if y == 14 and (x in (10, 21)):
                continue
            if x == 10 or (y == 11 and x < 16):
                col = ibushi[4] if y == 11 else pave[3]
            elif x == 21 or y == 14:
                col = kuro[0]
            elif y == 11:
                col = straw[3] if x < 18 else flag[2]
            else:
                col = kuro[3] if x < 15 else (kuro[2] if x < 19 else kuro[1])
            cv.set(x, y, col)

    for y in range(1, 12):
        if y == 1:
            x0, x1 = 14, 17
        elif y == 2:
            x0, x1 = 13, 18
        elif y <= 4:
            x0, x1 = 12, 19
        else:
            x0, x1 = 11, 20

        for x in range(x0, x1 + 1):
            if y == 1:
                col = ibushi[5] if x <= 15 else flag[3]
            elif x == x0:
                col = cream[3] if y in (5, 6, 7) else (ibushi[4] if y < 6 else kuro[1])
            elif x == x1:
                col = straw[1] if y in (5, 6, 7) else kuro[0]
            elif y == 2:
                col = conc[5] if x <= 15 else ibushi[4]
            elif y == 3:
                col = cream[3] if x <= 15 else straw[2]
            elif 4 <= y <= 10 and 13 <= x <= 18:
                if x in (13, 18) or y in (4, 10):
                    col = straw[3] if x == 13 else kuro[0]
                elif y == 6 and x in (15, 16):
                    col = coolw[5]
                elif (y == 6 and x in (14, 17)) or (y in (5, 7) and x in (15, 16)):
                    col = glass[6]
                elif y == 8 and x in (15, 16):
                    col = teal[4]
                else:
                    col = glass[1]
            else:
                col = kuro[4] if x < 14 else kuro[1]
            cv.set(x, y, col)

    draw_moss_cluster(cv, 4, 16, ramps, size=1, lush=False)
    draw_moss_cluster(cv, 26, 23, ramps, size=2, lush=False)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4x Visual QA Sheet on Meadow-Green Backdrop + 24x32 RPG Character Scale Ref
# ---------------------------------------------------------------------------
def build_qa_sheet(
    sprites: list[tuple[str, Image.Image, object]],
    ramps: dict[str, list[tuple[int, int, int, int]]],
    out_path: Path,
) -> None:
    scale = 4
    w1, h1 = 248, 96
    bg = Image.new("RGBA", (w1, h1), ramps["lawn"][2])
    bg_px = bg.load()
    lawn = ramps["lawn"]
    moss = ramps["moss"]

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
        char_im = sheet.crop((24, 64, 48, 96))

    placements = [
        (8, 16, sprites[0][1]),    # sheikah-shrine-cyan (48x64)
        (84, 16, sprites[1][1]),   # sheikah-shrine-orange (48x64)
        (140, 48, sprites[2][1]),  # decayed-guardian (48x32)
        (206, 48, sprites[3][1]),  # sheikah-pedestal (32x32)
    ]
    for px, py, im in placements:
        bg.alpha_composite(im, (px, py))

    if char_im is not None:
        bg.alpha_composite(char_im, (58, 48))
        bg.alpha_composite(char_im, (176, 12))

    qa4x = bg.resize((w1 * scale, h1 * scale), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(qa4x)
    labels = [
        (8 * 4, 6, f"1. sheikah-shrine-cyan 48x64 ({sprites[0][2].unique_colors}c)"),
        (84 * 4, 6, f"2. sheikah-shrine-orange 48x64 ({sprites[1][2].unique_colors}c)"),
        (138 * 4, 38 * 4, f"3. decayed-guardian 48x32 ({sprites[2][2].unique_colors}c)"),
        (198 * 4, 38 * 4, f"4. pedestal 32x32 ({sprites[3][2].unique_colors}c)"),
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
        ("sheikah-shrine-cyan.png", build_sheikah_shrine(ramps, activated=True)),
        ("sheikah-shrine-orange.png", build_sheikah_shrine(ramps, activated=False)),
        ("decayed-guardian.png", build_decayed_guardian(ramps)),
        ("sheikah-pedestal.png", build_sheikah_pedestal(ramps)),
    ]

    verified: list[tuple[str, Image.Image, object]] = []
    all_ok = True
    for fname, im in specs:
        out_p = OUT_DIR / fname
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        verified.append((fname, im, rep))
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:28s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"{status}"
        )
        if not rep.ok:
            all_ok = False

    qa_path = OUT_DIR / "_qa_b1_4x.png"
    build_qa_sheet(verified, ramps, qa_path)
    print(f"QA sheet -> {qa_path}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
