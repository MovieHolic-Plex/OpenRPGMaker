#!/usr/bin/env python3
"""wf03_b21 generator: mossy fallen trunk bridges (EW 80x32 & NS 32x80) in OPRN v5 + Derek Yu v3.1."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
PIECES_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b21/pieces"
)


def paint_moss_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    mat: str = "moss",
    accent_mat: str = "foliage",
    bright: int = 4,
    variant: int = 0,
) -> None:
    """Paint a stepped Keyaki-style pixel moss tuft lobe (2-5px blocky leaf/moss steps, 45-deg top-left lit).

    Avoids smooth radial circles; uses notched stepped rows with sunlit top-left crown
    and shaded bottom-right overhang crease.
    """
    n_main = mc.ramp_len(mat)
    n_acc = mc.ramp_len(accent_mat)
    hi_t = min(n_main - 1, bright + 1)
    mid_t = min(n_main - 1, bright)
    low_t = max(2, bright - 1)
    crevice_t = max(1, bright - 2)

    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        # Stepped horizontal span with blocky tuft notches (never smooth ellipse!)
        edge_trim = 0
        if dy == 0:
            edge_trim = max(1, w // 4)
        elif dy == h - 1:
            edge_trim = max(1, w // 5)
        lx0 = edge_trim + (1 if (dy == 1 and variant % 2 == 1 and w >= 7) else 0)
        lx1 = w - edge_trim - (1 if (dy == h - 2 and variant % 3 == 0 and w >= 7) else 0)
        if dy == 0 and w >= 8:
            # Split crown notch for Keyaki double-tuft silhouette
            notch_x = w // 2 + ((variant % 3) - 1)
        else:
            notch_x = -99

        for dx in range(lx0, max(lx0 + 2, lx1)):
            if dx == notch_x and (dx - lx0) >= 2 and (lx1 - dx) >= 3:
                continue
            px, py = x0 + dx, y0 + dy
            # 45-deg top-left stepped zones in 3-4px contiguous chunks
            zone = (dx * 2) // max(1, w) + (dy * 2) // max(1, h)
            if dy == h - 1 and dx >= w // 3:
                mc.P(px, py, accent_mat, min(n_acc - 1, crevice_t))
            elif dx == lx1 - 1 and dy >= h // 2:
                mc.P(px, py, mat, crevice_t)
            elif zone == 0:
                mc.P(px, py, mat, hi_t)
            elif zone == 1:
                use_hi = dy <= 1 and dx < (w * 2) // 3
                mc.P(px, py, mat, hi_t if use_hi else mid_t)
            elif zone == 2:
                # Contiguous 3px leaf shadow tuck
                in_tuck = (dx // 3 + variant) % 3 == 0 and dy >= h // 2
                mc.P(px, py, accent_mat if in_tuck else mat, (low_t + 1) if in_tuck else low_t)
            else:
                mc.P(px, py, accent_mat, min(n_acc - 1, low_t))


def paint_shelf_fungus(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    *,
    cap_mat: str = "orange",
    rim_mat: str = "cream",
    gill_mat: str = "wood",
) -> None:
    """Paint a chunky 3/4 bracket/shelf fungus (>=3px thick) with bright 3/4 top cap, pale lip, and dark gill underside."""
    w = max(4, w)
    top_h = max(2, top_h)
    # Lit 3/4 top plane (stepped fan)
    mc.HL(x + 1, y, w - 2, cap_mat, 4)
    if w >= 6:
        mc.HL(x + 1, y, (w - 2) // 2 + 1, cap_mat, 5)
    for ty in range(1, top_h):
        mc.HL(x, y + ty, w, cap_mat, 4 if ty < top_h - 1 else 3)
        mc.HL(x, y + ty, max(2, w // 2), cap_mat, 5 if ty == 1 else 4)
    # Pale front pore/rim bevel (1px)
    mc.HL(x, y + top_h - 1, w - 1, rim_mat, 5)
    mc.P(x + w - 1, y + top_h - 1, cap_mat, 3)
    # Shaded gill underside + cast tuck onto bark
    mc.HL(x + 1, y + top_h, w - 1, gill_mat, 1)
    if w >= 6:
        mc.HL(x + 2, y + top_h + 1, w - 3, gill_mat, 0)


def apply_directional_selout(mc: MaterialCanvas) -> None:
    """Selective outlining (Law #2): never wrap sunlit top-left crowns in dark 0..1 rings;
    ground only bottom/right overhang silhouette edges in material darks."""
    snap_m = [row[:] for row in mc.m_grid]
    snap_t = [row[:] for row in mc.t_grid]
    for y in range(mc.h):
        for x in range(mc.w):
            mi = snap_m[y][x]
            if mi < 0:
                continue
            mat = mc.mats[mi]
            if mat == "ink":
                continue
            t = snap_t[y][x]
            up = y == 0 or snap_m[y - 1][x] < 0
            dn = y == mc.h - 1 or snap_m[y + 1][x] < 0
            lf = x == 0 or snap_m[y][x - 1] < 0
            rt = x == mc.w - 1 or snap_m[y][x + 1] < 0

            if dn:
                # Grounded bottom silhouette overhang
                mc.P(x, y, mat, min(t, 1))
            elif rt and not up:
                # Shaded right silhouette flank
                mc.P(x, y, mat, min(t, 1 if mat in ("wood", "darkwood", "cha") else 2))
            elif (up or lf) and mat in ("wood", "cha", "cedar", "soil"):
                # Sunlit top-left bark edge stays mid-value (never dark 0..1 ring!)
                mc.P(x, y, mat, max(2, min(t, 3 if up else 4)))


def build_log_moss_bridge_ew(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-moss-bridge-ew (80x32 px = 5x2 tiles):
    Massive 3/4 fallen trunk bridge spanning east-west with flattened bark/heartwood top walk,
    multi-lobed Keyaki moss pads, flared bank roots, semi-hollow east cut, and shelf fungi.
    """
    mc = MaterialCanvas(80, 32, ramps)

    # 1. Main 3/4 cylindrical trunk span (x=4..75) with natural gentle camber (1px rise at center)
    for x in range(4, 76):
        arch = 0 if (20 <= x <= 58) else (1 if (10 <= x <= 68) else 2)
        y_back = 5 + arch
        y_walk_top = 7 + arch
        y_walk_bot = 14 + (arch // 2)
        y_lip = y_walk_bot + 1
        y_bot = 26 - (1 if 28 <= x <= 50 else 0)
        if x < 9:
            y_bot = 25 + (9 - x) // 3
        elif x > 70:
            y_bot = 26

        # Back bark shoulder ridge (2px thick)
        b_mat, b_t = tex_cluster(x, y_back, "wood", 3, s=11, scale=4, amt=0.35)
        mc.P(x, y_back, b_mat, max(2, b_t))
        mc.P(x, y_back + 1, "wood", 4 if (x // 5) % 2 == 0 else 3)

        # Flattened top walkway (~8px deep = ~38% of trunk height -> unmistakable 3/4 top plane!)
        for y in range(y_walk_top, y_walk_bot + 1):
            plank_row = (y - y_walk_top) // 2
            seg = (x + plank_row * 7) // 6
            # Split heartwood walkway planks in center, weathered bark transition at edges
            if y == y_walk_top:
                mc.P(x, y, "cedar", 3 if seg % 3 == 0 else 4)
            elif y == y_walk_bot:
                # 1px sunlit front bevel of flattened walkway
                mc.P(x, y, "cedar", 5 if (x // 4) % 3 != 0 else 4)
            else:
                base_t = 5 if (plank_row in (1, 2) and seg % 4 == 1) else (3 if seg % 5 == 0 else 4)
                # Longitudinal plank split seam (contiguous 6-10px run, >=2px wood boards between seams)
                if y == y_walk_top + 3 and 12 <= x <= 66 and ((x // 9) % 2 == 0):
                    mc.P(x, y, "wood", 3)
                else:
                    mc.P(x, y, "cedar", base_t)

        # 1px overhang lip crease beneath flattened top walk
        mc.P(x, y_lip, "wood", 2 if (x // 4) % 3 != 0 else 1)

        # Curved 3/4 front bark wall (y_lip+1 .. y_bot) with chunky 4-8px longitudinal bark plates
        wall_h = max(1, y_bot - y_lip)
        for dy in range(1, wall_h + 1):
            y = y_lip + dy
            plate_row = dy // 3
            plate_id = (x + plate_row * 5) // 6
            frac = dy / float(wall_h)
            if frac < 0.36:
                bt = 4 if plate_id % 3 == 1 else 3
            elif frac < 0.74:
                bt = 3 if plate_id % 2 == 0 else 2
            else:
                bt = 2 if (plate_id % 3 == 0 and dy < wall_h) else 1

            # Deep horizontal bark fissures (contiguous 4-6px grooves, never 1px noise!)
            is_fissure = (dy in (3, 7) and (x // 5 + dy) % 3 == 0)
            if is_fissure:
                bt = max(1, bt - 1)
            bark_mat = "cha" if (plate_id % 4 == 2) else "wood"
            mc.P(x, y, bark_mat, bt)

    # 2. West (left) bank buttress root spurs & tapered step-on ramp (x=1..10)
    # Upper-left root spur (3px thick, lit top, shaded bottom)
    for dx in range(0, 6):
        rx = 2 + dx
        mc.HL(rx, 8 + dx // 3, 2, "wood", 4)
        mc.HL(rx, 9 + dx // 3, 2, "wood", 3)
        mc.HL(rx, 10 + dx // 3, 2, "wood", 2)
    # Lower-left heavy root buttress gripping stream bank (solidly fused to trunk base)
    for dx in range(0, 9):
        rx = 2 + dx
        ry = 23 - dx // 2
        mc.P(rx, ry, "wood", 4)
        mc.P(rx, ry + 1, "wood", 3)
        mc.P(rx, ry + 2, "cha", 2)
        for fill_y in range(ry + 3, 27):
            mc.P(rx, fill_y, "wood", 1)
    # Heartwood ramp steps at west entry (x=5..10, y=9..15)
    mc.R(5, 10, 4, 3, "cedar", 4)
    mc.HL(5, 12, 4, "cedar", 5)
    mc.HL(5, 13, 4, "wood", 2)

    # 3. East (right) broken semi-hollow trunk end in 3/4 view (x=70..78, staggered front vs back!)
    # Outer bark collar + thick sapwood ring (3-4px thick, showing 3/4 oval cross-section)
    for y in range(8, 26):
        for x in range(71, 78):
            dx = (x - 74.0) / 3.4
            dy = (y - 17.0) / 8.5
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.52:
                    # Thick sapwood cut face (top-left lit cedar[5], lower-right cedar[3])
                    st = 5 if (x <= 74 and y <= 15) else (4 if y <= 20 else 3)
                    mc.P(x, y, "cedar", st)
                else:
                    # Staggered 3/4 hollow interior: visible inner far-wall thickness + dark cavity
                    if x >= 75 and y >= 14:
                        mc.P(x, y, "darkwood", 3)  # inner far-right wall catching light
                    elif y <= 14:
                        mc.P(x, y, "darkwood", 0)  # deep upper soffit shadow
                    else:
                        mc.P(x, y, "darkwood", 1)
    # East root spur anchoring lower-right bank (x=72..78, y=23..27, 4px chunky)
    mc.R(72, 24, 6, 2, "wood", 3)
    mc.HL(72, 23, 5, "wood", 4)
    mc.HL(73, 26, 5, "wood", 1)

    # 4. Gnarled knot & stub branch on front bark wall (x=34..39, y=18..23, >=4px chunky)
    mc.R(34, 18, 5, 4, "wood", 3)
    mc.HL(34, 18, 4, "wood", 4)
    mc.R(35, 19, 3, 2, "darkwood", 1)
    mc.HL(34, 22, 5, "wood", 1)

    # 5. Multi-lobed stepped Keyaki moss pads (8 distinct overlapping 3D clusters, zero blob()!)
    moss_lobes = [
        # (cx, cy, w, h, bright, variant)
        (13, 7, 9, 5, 4, 0),
        (19, 8, 8, 5, 3, 1),
        (28, 6, 10, 5, 4, 2),
        (35, 7, 9, 5, 4, 0),
        (42, 15, 9, 6, 3, 1),   # front lip draping moss cushion
        (48, 16, 7, 5, 4, 2),   # overlapping front lobe
        (56, 6, 10, 5, 4, 1),
        (64, 8, 9, 5, 3, 0),
        (69, 15, 7, 5, 3, 2),   # east lip moss pad
    ]
    for cx, cy, mw, mh, mb, mv in moss_lobes:
        paint_moss_lobe(mc, cx, cy, mw, mh, mat="moss", accent_mat="foliage", bright=mb, variant=mv)

    # Soft cast shadow tuck directly below overhanging front moss pads onto bark
    mc.HL(39, 18, 12, "wood", 1)
    mc.HL(66, 18, 6, "wood", 1)

    # 6. Staggered 3/4 shelf/bracket fungi clusters on shaded front bark wall & east buttress
    paint_shelf_fungus(mc, 18, 19, 7, 3, cap_mat="orange", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 23, 22, 6, 2, cap_mat="rooftile", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 54, 18, 8, 3, cap_mat="orange", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 60, 21, 6, 2, cap_mat="rooftile", rim_mat="cream", gill_mat="darkwood")

    # 7. Selective outlining + grounded 2px opaque foot_shadow along trunk & root bases
    apply_directional_selout(mc)
    mc.foot_shadow(2, 27, 10, h=2, mat="ink", t=0)
    mc.foot_shadow(11, 26, 59, h=2, mat="ink", t=0)
    mc.foot_shadow(69, 27, 9, h=2, mat="ink", t=0)
    return mc


def build_log_moss_bridge_ns(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-moss-bridge-ns (32x80 px = 2x5 tiles):
    Massive 3/4 fallen trunk bridge spanning north-south with mossy bark walkways,
    shaded east flank with bracket fungi, and staggered 3/4 south hollow end showing inner wall depth.
    """
    mc = MaterialCanvas(32, 80, ramps)

    # 1. North root anchor & entry collar (y=2..9)
    # Left north root spur (4px thick)
    for dy in range(0, 6):
        mc.HL(4 + dy // 2, 3 + dy, 4, "wood", 4 if dy < 3 else 3)
    # Right north root spur (4px thick, shaded side)
    for dy in range(0, 6):
        mc.HL(22 - dy // 2, 4 + dy, 4, "wood", 3 if dy < 2 else 2)
    # North bevel sill stepping onto walkway
    mc.R(8, 3, 14, 5, "cedar", 4)
    mc.HL(8, 3, 13, "wood", 3)
    mc.HL(9, 4, 11, "cedar", 5)

    # 2. Main north-south 3/4 trunk body (y=7..65, x=5..26)
    # Left shoulder (x=5..8): sunlit bark rim
    # Center-left flattened top walkway (x=9..21): 13px wide 3/4 top plane!
    # Right flank (x=22..26): curved shaded 3/4 east bark side-wall
    for y in range(7, 66):
        sway = 0 if (18 <= y <= 52) else (-1 if y < 18 and y % 9 < 4 else 0)
        x_left = 5 + sway
        x_walk_l = 8 + sway
        x_walk_r = 20 + sway
        x_right = 26 + sway

        # Sunlit west (left) bark ridge (3px wide, chunky longitudinal plates)
        plate_l = (y // 6) % 3
        mc.P(x_left, y, "wood", 3 if plate_l == 0 else 4)
        mc.P(x_left + 1, y, "wood", 5 if plate_l == 1 else 4)
        mc.P(x_left + 2, y, "cha", 4 if (y // 5) % 2 == 0 else 3)

        # Flattened mossy bark & adzed heartwood walkway (x_walk_l .. x_walk_r)
        for x in range(x_walk_l, x_walk_r + 1):
            col_band = (x - x_walk_l) // 3
            seg = (y + col_band * 5) // 7
            if x == x_walk_l:
                # Inner left lip highlight catching 45-deg top-left sun
                mc.P(x, y, "cedar", 5 if seg % 3 != 0 else 4)
            elif x == x_walk_r:
                # Right bevel edge before trunk drops down east side-wall
                mc.P(x, y, "cedar", 4 if seg % 2 == 0 else 3)
            elif x == x_walk_l + 6 and 12 <= y <= 58 and ((y // 8) % 2 == 0):
                # Longitudinal heartwood split check (contiguous 8px seam)
                mc.P(x, y, "wood", 3)
            else:
                wt = 5 if (col_band in (0, 1) and seg % 3 == 1) else (3 if seg % 4 == 0 else 4)
                mc.P(x, y, "cedar", wt)

        # Shaded 3/4 east (right) bark side-wall (x_walk_r+1 .. x_right, 6px wide)
        for dx in range(1, (x_right - x_walk_r) + 1):
            x = x_walk_r + dx
            plate_r = (y + dx * 3) // 6
            if dx == 1:
                rt = 3 if plate_r % 2 == 0 else 2
            elif dx <= 3:
                rt = 2 if plate_r % 3 != 0 else 3
            elif dx == 4:
                rt = 2 if plate_r % 2 == 0 else 1
            else:
                rt = 1
            # Deep vertical bark crevice groove (contiguous 5-6px run)
            if dx == 3 and (y // 6) % 3 == 1:
                rt = 1
            mc.P(x, y, "cha" if plate_r % 3 == 1 else "wood", rt)

    # 3. South front end (y=61..75): Staggered 3/4 hollow trunk mouth + asymmetric root buttresses
    # Solid darkwood/bark base apron so root spurs & hollow rim fuse with zero trapped pinholes
    mc.R(7, 64, 18, 11, "wood", 2)
    # Left flared root buttress (extends further south to y=75 for staggered 3/4 asymmetry!)
    for dy in range(0, 12):
        ry = 64 + dy
        lx = max(3, 5 - dy // 3)
        rw = 7 if dy < 9 else 6
        mc.HL(lx, ry, rw, "wood", 4 if dy < 4 else 3)
        mc.P(lx, ry, "wood", 4)
        mc.P(lx + rw - 1, ry, "wood", 2)
    # Right flared root buttress (shorter y=63..73, shaded east side)
    for dy in range(0, 11):
        ry = 63 + dy
        rx = 20 + dy // 4
        rw = 7 if dy < 8 else 6
        mc.HL(rx, ry, rw, "wood", 2 if dy < 6 else 1)
        mc.P(rx, ry, "wood", 3 if dy < 5 else 2)

    # 3/4 Broken upper bark overhang & thick sapwood cross-section arch (y=61..75, x=7..23)
    # Jagged asymmetric top rim (left crest higher at y=61, right dips to y=63 — NEVER flat 0-deg arch!)
    for y in range(61, 75):
        for x in range(7, 24):
            # Asymmetric organic outer sapwood boundary
            cx = 15.2
            cy = 68.2 + (0.9 if x > 15 else -0.6)
            nx = (x - cx) / 7.8
            ny = (y - cy) / 6.8
            d_out = nx * nx + ny * ny
            if d_out > 1.04:
                continue
            # Inner hollow opening offset slightly bottom-left so inner left wall & upper soffit thickness show!
            ih_x = (x - 15.0) / 4.6
            ih_y = (y - 69.5) / 4.4
            d_in = ih_x * ih_x + ih_y * ih_y
            if d_in > 1.0:
                # Thick 3-4px cut heartwood/sapwood face + outer bark lip
                if y <= 63 and d_out > 0.72:
                    mc.P(x, y, "wood", 3 if x < 16 else 2)
                else:
                    ct = 5 if (x <= 14 and y <= 67) else (4 if x <= 18 and y <= 71 else 3)
                    mc.P(x, y, "cedar", ct)
            else:
                # Inside the hollow log cavity: show 3/4 inner side-wall thickness & deep soffit!
                if y <= 67:
                    # Deep upper soffit shadow under overarching top timber
                    mc.P(x, y, "darkwood", 0)
                elif x >= 17:
                    # Inner east wall facing slightly toward top-left mouth opening
                    mc.P(x, y, "darkwood", 3 if y >= 70 else 2)
                elif y >= 72:
                    # Damp mossy/rotted wood floor lip inside hollow mouth
                    mc.P(x, y, "moss" if x <= 14 else "soil", 2)
                else:
                    mc.P(x, y, "darkwood", 1)

    # 4. Multi-lobed stepped Keyaki moss clusters along both walkway shoulders (9 overlapping lobes!)
    ns_moss_lobes = [
        (8, 8, 8, 6, 4, 0),
        (21, 12, 7, 6, 3, 1),
        (7, 20, 8, 7, 4, 2),
        (9, 25, 7, 5, 4, 0),
        (21, 30, 8, 6, 3, 2),
        (7, 38, 8, 7, 4, 1),
        (8, 44, 7, 5, 3, 0),
        (20, 49, 8, 6, 3, 1),
        (8, 57, 8, 6, 4, 2),
        (12, 62, 7, 4, 4, 0),  # moss tuft draping over south hollow brow
    ]
    for cx, cy, mw, mh, mb, mv in ns_moss_lobes:
        paint_moss_lobe(mc, cx, cy, mw, mh, mat="moss", accent_mat="foliage", bright=mb, variant=mv)

    # 5. Staggered 3/4 bracket/shelf fungi protruding from shaded east bark flank & hollow cheek
    paint_shelf_fungus(mc, 22, 18, 7, 3, cap_mat="orange", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 23, 22, 6, 2, cap_mat="rooftile", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 22, 41, 7, 3, cap_mat="orange", rim_mat="cream", gill_mat="darkwood")
    paint_shelf_fungus(mc, 22, 58, 7, 3, cap_mat="rooftile", rim_mat="cream", gill_mat="darkwood")

    # 6. Selective outlining + grounded 2px opaque foot_shadow under south base & shaded east contact
    apply_directional_selout(mc)
    for y in range(10, 64):
        # 1-2px grounded east contact shadow tuck only on transparent pixels
        for sx in (27, 28):
            if not mc.on(sx, y) and mc.on(sx - 1, y) and (sx == 27 or (16 <= y <= 58)):
                mc.P(sx, y, "ink", 0)
    mc.foot_shadow(3, 76, 8, h=2, mat="ink", t=0)
    mc.foot_shadow(9, 75, 13, h=2, mat="ink", t=0)
    mc.foot_shadow(21, 74, 7, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "wf-w03-log-moss-bridge-ew": build_log_moss_bridge_ew,
        "wf-w03-log-moss-bridge-ns": build_log_moss_bridge_ns,
    }
    for piece_id, builder in targets.items():
        out_path = PIECES_DIR / f"{piece_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
