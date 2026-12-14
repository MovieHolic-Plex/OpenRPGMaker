#!/usr/bin/env python3
"""WL06 Micro-Batch 08 generator (1-shot OPRN v5 + Derek Yu v3.1 mode).

Target sprite:
  - wl-w06-grove-van-jungle (80x64 px = 5x4 tiles, formClass=A, decal=False)
    Type-C orthographic 3/4 rusted delivery van hull (flat horizontal roof top
    plane!) half-buried under mutant trees and vines.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

HARNESS_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd, tex_cluster  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_canopy_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    hi_t: int,
    mid_t: int,
    sh_t: int,
    deep_t: int,
    seed: int,
    sunlit_crown: bool = True,
) -> None:
    """Sculpt a chunky 3D multi-tiered foliage volume lit from 45-deg top-left.

    Uses 3x2px macro-leaf clustering (zero 1px salt-and-pepper) and selective
    outlining: sunlit top-left crowns stay open/mid-toned, while lower-right
    overhangs carry deep crevice shade.
    """
    pts: set[tuple[int, int]] = set()
    vals: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x + 0.5 - cx) / max(rx, 0.1)
            dy = (y + 0.5 - cy) / max(ry, 0.1)
            # Chunky scalloped silhouette (2-3px macro bumps, never smooth lollipop circle)
            ang_bucket = int((math.atan2(dy, dx) + math.pi) * 3.2)
            bump = ((h32(ang_bucket, seed, 17) % 5) - 2) * 0.065
            d = dx * dx + dy * dy + bump
            if d <= 1.0:
                pts.add((x, y))
                vals[(x, y)] = (dx, dy, max(0.0, min(1.0, d)))

    for (x, y), (dx, dy, d) in vals.items():
        nz = math.sqrt(max(0.0, 1.0 - d * 0.88))
        # 45-deg top-left sun vector + 3x2px contiguous leaf-pad block offset
        bx, by = x // 3, y // 2
        pad_shift = (rnd(bx, by, seed + 5) - 0.5) * 0.34
        lit = (-0.62 * dx - 0.78 * dy) * 0.72 + nz * 0.36 + pad_shift
        if lit > 0.54:
            t = hi_t
        elif lit > 0.10:
            t = mid_t
        elif lit > -0.32:
            t = sh_t
        else:
            t = deep_t
        c.P(x, y, mat, t)

    # Selective outlining: ONLY shade lower/right overhang silhouette edges
    for (x, y) in pts:
        dx, dy, _ = vals[(x, y)]
        is_edge = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if not is_edge:
            continue
        if dy > 0.28 or (dx > 0.42 and dy > -0.10):
            c.P(x, y, mat, deep_t)
        elif not sunlit_crown and (dy > -0.15 or dx > 0.15):
            c.P(x, y, mat, sh_t)
        elif dx < -0.25 and dy < -0.25 and sunlit_crown:
            c.P(x, y, mat, mid_t)


def paint_chunky_branch(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    mat: str,
    *,
    radius: int = 2,
    lit_t: int = 4,
    mid_t: int = 3,
    sh_t: int = 1,
) -> None:
    """Paint a 3-5px thick gnarled root/limb/vine with top-left light and bottom-right shadow."""
    stamped: set[tuple[int, int]] = set()
    centers: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = x0 + (x1 - x0) * k / steps
            py = y0 + (y1 - y0) * k / steps
            centers.append((px, py))

    for cx, cy in centers:
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius + (1 if radius >= 2 else 0):
                    stamped.add((int(round(cx)) + dx, int(round(cy)) + dy))

    for (x, y) in stamped:
        up_in = (x, y - 1) in stamped
        lf_in = (x - 1, y) in stamped
        dn_in = (x, y + 1) in stamped
        rt_in = (x + 1, y) in stamped
        if (not up_in or not lf_in) and dn_in:
            c.P(x, y, mat, lit_t)
        elif not dn_in or not rt_in:
            c.P(x, y, mat, sh_t)
        else:
            c.P(x, y, mat, mid_t)


def paint_bracket_fungus(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Chunky 3/4 glowing amber shelf fungus with bright top cap and dark underside lip."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            if (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry) <= 1.05:
                if dy < 0:
                    c.P(cx + dx, cy + dy, "orange", 5 if dx <= 0 else 4)
                elif dy == 0:
                    c.P(cx + dx, cy + dy, "red", 4 if dx <= 0 else 3)
                else:
                    c.P(cx + dx, cy + dy, "cha", 2)


def draw_van_hull_34(c: MaterialCanvas) -> None:
    """Draw a Type-C orthographic 3/4 rusted delivery van hull (facing right).

    Strictly 0-deg horizontal roof/beltline/sill edges with a 38% visible flat
    horizontal roof top plane (y=25..34) + 3/4 cab nose hood top plane (y=36..40),
    side cargo body (y=35..51), cracked 3/4 windshield, rust patches, and wheels.
    """
    # 1. Rear & cargo box flat horizontal 3/4 ROOF TOP PLANE (x=14..55, y=25..34 -> 10px tall!)
    c.F(
        14,
        25,
        42,
        10,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "coolwhite", 4, s=31, scale=4, amt=0.30),
    )
    # Far-side roof back rim (sel-out steel/coolwhite, NOT pure black)
    c.HL(15, 25, 40, "steel", 2)
    c.VL(14, 26, 9, "coolwhite", 3)
    # Two horizontal 3D roof ribs across the top plane (proves flat horizontal 3/4 roof!)
    for ry in (28, 31):
        c.HL(17, ry, 36, "coolwhite", 5)
        c.HL(17, ry + 1, 35, "steel", 3)
    # Contiguous 4-8px oxidized rust patches on the roof top plane
    for rx, ry, rw, rh, t in (
        (19, 26, 7, 3, 4),
        (22, 29, 5, 2, 5),
        (36, 26, 8, 3, 4),
        (39, 29, 6, 3, 3),
        (48, 31, 6, 3, 4),
    ):
        c.R(rx, ry, rw, rh, "cha", t)
        c.HL(rx + 1, ry, max(2, rw - 2), "orange", min(5, t))
    # Roof cargo vent hatch (mini 3/4 box3 sitting on the roof top plane)
    c.box3(30, 27, 6, 3, 2, "steel", tt=5, ft=2, back=True, edge=True, grain=False)
    # Bright 1px front roof bevel along y=34 (broken only where rust eats the edge)
    c.HL(15, 34, 41, "coolwhite", 5)
    c.HL(38, 34, 6, "orange", 4)

    # 2. 3/4 Sloped Cab Windshield & Cab Roof Transition (x=54..63, y=26..36)
    for row in range(11):
        wy = 26 + row
        x_left = 54 + (row // 3)
        x_right = 58 + int(row * 0.55)
        w_span = max(3, x_right - x_left + 1)
        # Pillar frame on left & right of windshield
        c.P(x_left, wy, "coolwhite", 4 if row < 8 else 3)
        c.P(x_right, wy, "steel", 1)
        for gx in range(x_left + 1, x_right):
            # Cracked dark slate-teal windshield glass with diagonal sky reflection
            diag = (gx - x_left + row) % 7
            gt = 5 if diag in (1, 2) and row < 8 else (2 if row < 5 else 1)
            c.P(gx, wy, "glass", gt)
    # Windshield top header & bottom wiper cowl
    c.HL(54, 26, 5, "steel", 2)
    c.HL(57, 36, 7, "kuro", 2)

    # 3. Cab Short Nose / Hood 3/4 Horizontal TOP PLANE (x=60..68, y=36..40 -> 5px deep!)
    c.F(
        60,
        36,
        8,
        4,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "coolwhite", 4, s=43, scale=3, amt=0.25),
    )
    c.R(63, 37, 4, 2, "cha", 4)  # rusted hood blister
    c.HL(60, 40, 9, "coolwhite", 5)  # 1px bright hood front bevel!

    # 4. Van Side Body & Cab Side + Front Nose Grille (x=14..69, y=35..51)
    c.F(
        14,
        35,
        47,
        16,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "coolwhite", 2, s=59, scale=4, amt=0.32),
    )
    # 1px roof overhang lip shadow directly below y=34 bevel
    c.HL(14, 35, 42, "steel", 1)
    # Faded blue-teal delivery stripe along mid-body (strictly 0-deg horizontal!)
    c.HL(15, 43, 45, "tile", 3)
    c.HL(15, 44, 45, "tile", 2)
    # Lower rocker sill & rusted skirt
    c.R(14, 48, 53, 3, "steel", 1)
    c.R(15, 49, 49, 2, "kuro", 1)

    # Recessed cargo panel seams, rear pillar & sliding door track
    c.VL(14, 35, 15, "steel", 2)
    c.VL(15, 36, 13, "coolwhite", 3)
    c.VL(28, 36, 13, "steel", 1)  # rear panel vertical seam
    c.VL(39, 36, 14, "steel", 1)  # sliding door left seam
    c.VL(51, 36, 14, "steel", 1)  # sliding door right / B-pillar seam
    c.HL(29, 42, 11, "kuro", 2)   # sliding door horizontal rail track

    # Broken/open cargo window cavity (x=41..49, y=37..42) -> dark interior depth
    c.R(41, 37, 9, 6, "kuro", 1)
    c.HL(41, 37, 9, "steel", 0)
    c.VL(41, 37, 6, "steel", 1)
    # Jagged broken glass shards at top-left corner of cargo opening
    c.R(42, 38, 3, 2, "glass", 3)
    c.P(43, 38, "glass", 5)

    # Cab side door window (x=53..59, y=36..42) + side mirror
    c.window(53, 36, 7, 7, frame=("steel", 2), glass_mat="glass", mullion=False, s=3)
    c.R(59, 39, 2, 3, "kuro", 2)  # chunky side mirror
    c.HL(54, 44, 2, "kuro", 1)    # cab door handle

    # Cab front lower face + grille + rusted amber headlight + bumper (x=61..69, y=41..51)
    c.R(61, 41, 8, 9, "coolwhite", 2)
    c.HL(61, 41, 8, "steel", 1)   # lip under hood bevel
    c.R(65, 42, 4, 5, "kuro", 1)  # dark front radiator grille
    c.HL(65, 43, 3, "steel", 3)
    c.HL(65, 45, 3, "steel", 2)
    c.R(63, 42, 2, 2, "yellow", 4)  # weathered headlamp lens
    c.R(63, 45, 2, 2, "orange", 4)  # amber turn indicator
    # Chunky steel front bumper jutting at y=48..50
    c.R(62, 48, 8, 3, "steel", 3)
    c.HL(62, 48, 8, "steel", 5)
    c.HL(62, 50, 8, "kuro", 1)

    # Contiguous 3-7px oxidized rust corrosion patches on side panels
    for rx, ry, rw, rh, mat, t in (
        (16, 45, 6, 4, "cha", 3),
        (18, 46, 4, 2, "aka", 3),
        (29, 36, 5, 3, "cha", 3),
        (31, 45, 7, 4, "cha", 2),
        (33, 46, 4, 2, "orange", 3),
        (48, 45, 5, 4, "cha", 3),
        (61, 46, 3, 3, "cha", 3),
    ):
        c.R(rx, ry, rw, rh, mat, t)

    # 5. Wheel Arches & Half-Sunk 3/4 Tires (rear cx=23, front cx=57, cy=51)
    for wx in (23, 57):
        # Dark wheel well cutout
        c.ell(wx, 50, 6.2, 5.2, lambda x, y, dx, dy, d: ("kuro", 0) if dy < 0.55 else None)
        # Chunky rubber tire with top-left tread highlight + steel hubcap
        for dy in range(-4, 5):
            for dx in range(-5, 6):
                r2 = dx * dx + dy * dy
                if r2 <= 22:
                    if r2 <= 6:
                        c.P(wx + dx, 51 + dy, "steel", 4 if (dx <= 0 and dy <= 0) else 2)
                    else:
                        tt = 3 if (dx < -1 and dy < 0) else (2 if dy < 1 else 1)
                        c.P(wx + dx, 51 + dy, "asphalt", tt)


def generate_grove_van_jungle(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(80, 64, ramps)

    # ── LAYER 1: Back Mutant Jungle Undergrowth & Twin Tree Trunks ──
    # Deep background foliage silhouette behind trees & van (adds forest depth)
    paint_canopy_lobe(c, 37, 21, 14, 8, "foliage", hi_t=3, mid_t=2, sh_t=1, deep_t=0, seed=11, sunlit_crown=False)
    paint_canopy_lobe(c, 54, 23, 11, 7, "foliage", hi_t=3, mid_t=2, sh_t=1, deep_t=0, seed=19, sunlit_crown=False)

    # Main giant mutant banyan trunk rising at left-center (x=18..31, y=14..36)
    paint_chunky_branch(c, [(24, 34), (23, 25), (21, 16), (17, 11)], "wood", radius=4, lit_t=5, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(27, 30), (29, 21), (34, 15)], "wood", radius=3, lit_t=5, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(20, 29), (14, 23), (10, 18)], "cedar", radius=2, lit_t=4, mid_t=2, sh_t=1)
    # Bark vertical ridge clusters on main trunk
    c.R(21, 19, 2, 7, "cedar", 4)
    c.R(25, 20, 2, 8, "darkwood", 2)

    # Secondary leaning mutant tree trunk on right behind cab (x=60..69, y=16..37)
    paint_chunky_branch(c, [(62, 36), (64, 26), (66, 18)], "wood", radius=3, lit_t=4, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(63, 25), (58, 19)], "cedar", radius=2, lit_t=4, mid_t=2, sh_t=1)

    # ── LAYER 2: Multi-Lobed 3/4 Mutant Forest Canopy (7 overlapping 3D clay masses!) ──
    # Lower/back shaded canopy lobes first
    paint_canopy_lobe(c, 12, 21, 9.5, 6.5, "midori", hi_t=5, mid_t=3, sh_t=2, deep_t=1, seed=23, sunlit_crown=False)
    paint_canopy_lobe(c, 43, 16, 10.5, 6.5, "midori", hi_t=5, mid_t=4, sh_t=2, deep_t=1, seed=29, sunlit_crown=True)
    paint_canopy_lobe(c, 68, 20, 9.5, 6.5, "foliage", hi_t=4, mid_t=3, sh_t=2, deep_t=1, seed=37, sunlit_crown=False)
    # Mid & upper sunlit crown lobes (45-deg top-left lit, open sel-out crowns!)
    paint_canopy_lobe(c, 60, 14, 10.5, 6.5, "midori", hi_t=6, mid_t=4, sh_t=2, deep_t=1, seed=41, sunlit_crown=True)
    paint_canopy_lobe(c, 31, 13, 11.5, 7.2, "midori", hi_t=6, mid_t=4, sh_t=2, deep_t=1, seed=47, sunlit_crown=True)
    paint_canopy_lobe(c, 16, 13, 10.5, 6.8, "moss", hi_t=5, mid_t=3, sh_t=2, deep_t=1, seed=53, sunlit_crown=True)
    paint_canopy_lobe(c, 24, 8, 10.5, 6.2, "midori", hi_t=6, mid_t=5, sh_t=3, deep_t=1, seed=61, sunlit_crown=True)

    # ── LAYER 3: Type-C Orthographic 3/4 Rusted Delivery Van Hull ──
    draw_van_hull_34(c)

    # ── LAYER 4: Crushing Aerial Roots, Creeping Vines & Canopy Overhang on Van ──
    # Thick 3-4px mutant banyan roots clamping OVER the rear-left van roof & down rear wall
    paint_chunky_branch(c, [(22, 23), (22, 28), (25, 32), (26, 39), (24, 48), (20, 55)], "wood", radius=2, lit_t=5, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(18, 24), (16, 30), (14, 39), (11, 49), (8, 56)], "wood", radius=2, lit_t=4, mid_t=3, sh_t=1)
    # Chunky 2px mutant green vines creeping over rear roof & spilling from broken cargo window
    paint_chunky_branch(c, [(28, 22), (29, 27), (33, 30), (35, 36), (34, 41)], "green", radius=1, lit_t=4, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(44, 39), (45, 44), (43, 49), (41, 54)], "foliage", radius=1, lit_t=5, mid_t=3, sh_t=1)
    paint_chunky_branch(c, [(58, 21), (56, 26), (54, 31)], "green", radius=1, lit_t=4, mid_t=2, sh_t=1)
    # Moss cushion growing atop the rear-left corner of the flat horizontal roof
    paint_canopy_lobe(c, 19, 27, 5.5, 3.0, "moss", hi_t=4, mid_t=3, sh_t=2, deep_t=1, seed=71, sunlit_crown=True)

    # ── LAYER 5: Half-Buried Mutant Forest Floor, Ferns, Cracked Asphalt & Amber Fungi ──
    # Mossy earth & cracked road debris burying the bottom of the van (y=49..58)
    paint_canopy_lobe(c, 14, 54, 10.5, 4.5, "soil", hi_t=3, mid_t=2, sh_t=1, deep_t=0, seed=79, sunlit_crown=False)
    paint_canopy_lobe(c, 36, 54, 13.5, 4.2, "moss", hi_t=4, mid_t=3, sh_t=2, deep_t=1, seed=83, sunlit_crown=True)
    paint_canopy_lobe(c, 51, 55, 8.5, 3.8, "soil", hi_t=3, mid_t=2, sh_t=1, deep_t=0, seed=89, sunlit_crown=False)
    paint_canopy_lobe(c, 69, 53, 8.5, 4.8, "midori", hi_t=5, mid_t=3, sh_t=2, deep_t=1, seed=97, sunlit_crown=True)

    # Tilted 3/4 cracked asphalt/concrete road chunk wedged at left & front-right base
    c.box3(5, 52, 8, 3, 3, "pavement", tt=4, ft=2, seed=7)
    c.box3(63, 53, 7, 3, 3, "concrete", tt=4, ft=2, seed=13)

    # Lush foreground mutant fern rosette & scrub clumps half-burying rocker panel
    paint_canopy_lobe(c, 18, 51, 6.5, 4.2, "foliage", hi_t=5, mid_t=3, sh_t=2, deep_t=1, seed=103, sunlit_crown=True)
    for tip_x, tip_y in ((11, 46), (15, 44), (21, 46), (25, 48)):
        paint_chunky_branch(c, [(18, 52), (tip_x, tip_y)], "foliage", radius=1, lit_t=5, mid_t=3, sh_t=1)
    paint_canopy_lobe(c, 45, 53, 6.8, 3.8, "midori", hi_t=5, mid_t=4, sh_t=2, deep_t=1, seed=109, sunlit_crown=True)

    # Glowing amber-orange mutant shelf fungi on banyan root buttress & broken cargo sill
    paint_bracket_fungus(c, 24, 45, 3, 2)
    paint_bracket_fungus(c, 21, 48, 2, 1)
    paint_bracket_fungus(c, 47, 42, 2, 1)
    # Amber mutant berry/spore clusters on right-side scrub bush (2x2px chunky pods)
    for bx, by in ((68, 50), (72, 52), (35, 52)):
        c.R(bx, by, 2, 2, "orange", 4)
        c.P(bx, by, "yellow", 5)

    # ── LAYER 6: Grounded 2px Opaque Contact Shadow (strictly on transparent base pixels) ──
    for x in range(4, 77):
        col_ys = [y for y in range(44, 61) if c.on(x, y)]
        if not col_ys:
            continue
        by = max(col_ys)
        for dy in (1, 2):
            sy = by + dy
            if sy < c.h and not c.on(x, sy):
                c.P(x, sy, "ink", 0 if dy == 1 else 1)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wl-w06-grove-van-jungle.png"
    canvas = generate_grove_van_jungle(ramps)
    canvas.save(target)
    print(f"Generated {target} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
