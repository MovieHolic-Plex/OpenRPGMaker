#!/usr/bin/env python3
"""Deterministic pixel-art builder for Wave 3B masonry structures:
1. wz-v2-wall-cloister-h.png (64x48)
2. wz-v2-wall-cloister-v.png (32x64)
3. wz-v2-prop-viaduct-bridge.png (64x48)
4. wz-v2-gate-boar-arch.png (96x80)
6. wz-v2-prop-courtyard-fountain.png (64x64)
"""

from __future__ import annotations

import math
from palette import Canvas, C, TRANSPARENT, ashlar_stone_color, hash2d


def build_cloister_h() -> Canvas:
    """64x48 (4x3 tiles), horizontally tileable E-W Gothic cloister walkway wall."""
    cv = Canvas(64, 48)

    # 1. y=0..20: 3/4 pitched blue-grey slate roof plane + connected stone ridge coping
    # y=0: low connected carved stone ridge blocks (4px wide every 8px, sitting solidly on y=1)
    for x in range(64):
        rx = x % 8
        if rx in (2, 3, 4, 5):
            cv.set(x, 0, C("pavement", 1) if rx in (2, 5) else C("stone", 5))

    # y=1..2: continuous stone ridge cresting beam (zero disconnected pixels)
    for x in range(64):
        h = hash2d(x % 16, 1, 101)
        cv.set(x, 1, C("stone", 6 if (x % 8 in (3, 4)) else 5))
        cv.set(x, 2, C("pavement", 3 if h % 4 else 2))

    # y=3..18: 3/4 pitched slate shingles (4 staggered courses of 4px each)
    for y in range(3, 19):
        course = (y - 3) // 4  # 0..3
        cy = (y - 3) % 4
        stag = 4 if (course % 2 == 1) else 0
        for x in range(64):
            sx = (x + stag) % 8
            shingle_id = ((x + stag) // 8) % 8
            h = hash2d(shingle_id, course, 202)
            # Overall slope darkens gently toward eaves while keeping crisp course overlaps
            base = 5 - (course // 2)  # 5, 5, 4, 4
            if h % 5 == 0:
                base -= 1
            ramp = "kawara" if (h % 3 != 0) else "tile"
            if cy == 0:
                col = C("kawara", max(1, base - 2))
            elif sx == 0:
                col = C("kawara", max(1, base - 2))
            elif cy == 3:
                # Bottom edge overlap shadow of slate course
                col = C("kawara", 1 if course >= 2 else 2)
            elif cy == 1 and sx in (1, 2, 3):
                col = C(ramp, min(6, base + 1))
            else:
                col = C(ramp, max(2, base))
            # Subtle weathered moss fleck near eaves
            if course == 3 and cy == 2 and (h % 11 == 0) and sx in (3, 4):
                col = C("moss", 2)
            cv.set(x, y, col)

    # y=19..21: Carved limestone cornice, corbel dentils, and under-eave drip shadow
    for x in range(64):
        cv.set(x, 19, C("stone", 6 if (x % 4 != 0) else 5))
        if (x % 4) in (1, 2):
            cv.set(x, 20, C("stone", 4))
        else:
            cv.set(x, 20, C("pavement", 2))
        cv.set(x, 21, C("pavement", 1))

    # 2. y=22..47: Gothic pointed-arch limestone arcade (4 bays of 16px: piers on seams)
    for y in range(22, 48):
        for x in range(64):
            cv.set(x, y, ashlar_stone_color(x, y, course_h=4, block_w=8, wrap_w=64))

    # Carve 4 pointed Gothic arches (each 16px bay: bx=0..15, arch opening bx=3..12)
    for bay in range(4):
        ox = bay * 16
        # Buttress piers occupy bx=0..2 and bx=13..15 (joining into 6px piers across seams)
        for y in range(22, 45):
            # West sunlit bevel on bx=14, pier face bx=15,0,1, east shaded bevel bx=2
            if y in (28, 36):
                # Stepped stone weatherings (sloped buttress caps)
                for bx, idx in [(14, 6), (15, 6), (0, 5), (1, 5), (2, 3)]:
                    cv.set((ox + bx) % 64, y, C("stone", idx))
                for bx in (14, 15, 0, 1, 2):
                    cv.set((ox + bx) % 64, y + 1, C("pavement", 2))
            elif y not in (29, 37):
                cv.set((ox + 14) % 64, y, C("stone", 5))
                cv.set((ox + 15) % 64, y, C("stone", 4 if (y % 4 != 0) else 3))
                cv.set((ox + 0) % 64, y, C("pavement", 4 if (y % 4 != 0) else 2))
                cv.set((ox + 1) % 64, y, C("pavement", 3))
                cv.set((ox + 2) % 64, y, C("pavement", 1))

        # Pointed Gothic arch opening: apex at bx=7..8, y=24; springing at y=31; floor at y=43
        for y in range(24, 44):
            dy = y - 24
            if dy == 0:
                half_w = 1
            elif dy == 1:
                half_w = 2
            elif dy == 2:
                half_w = 3
            elif dy <= 4:
                half_w = 4
            else:
                half_w = 5  # bx = 3..12 (10px wide opening)

            left_x = 8 - half_w
            right_x = 7 + half_w

            # Carved archivolt stone voussoir border around arch
            if left_x - 1 >= 2:
                cv.set(ox + left_x - 1, y, C("stone", 5 if dy < 7 else 4))
            if right_x + 1 <= 13:
                cv.set(ox + right_x + 1, y, C("pavement", 2))

            for bx in range(left_x, right_x + 1):
                if bx == left_x and dy >= 2:
                    # Inner sunlit left reveal of arch depth (shows wall thickness in 3/4!)
                    cv.set(ox + bx, y, C("pavement", 3 if y < 39 else 2))
                elif y < 38:
                    # Shaded vaulted interior ceiling & rear wall
                    if y < 29:
                        cv.set(ox + bx, y, C("ink", 0))
                    elif y < 34:
                        cv.set(ox + bx, y, C("ink", 1 if (bx + y) % 3 else 0))
                    else:
                        cv.set(ox + bx, y, C("tarmac", 0 if (bx % 4 == 0) else 1))
                elif y == 38:
                    # Rear cloister dado / shadow base
                    cv.set(ox + bx, y, C("ink", 1))
                else:
                    # y=39..43: recessed cloister flagstone walkway visible inside arch
                    fl_idx = 1 if ((bx + y) % 4 == 0) else (2 if y >= 41 else 0)
                    cv.set(ox + bx, y, C("lane", fl_idx))

        # Keystone highlight at apex of pointed arch
        cv.set(ox + 7, 23, C("stone", 6))
        cv.set(ox + 8, 23, C("stone", 5))

        # Subtle warm iron sconce on rear cloister wall in bays 1 & 3 (non-neon!)
        if bay in (1, 3):
            cv.set(ox + 8, 31, C("kuro", 1))
            cv.set(ox + 8, 32, C("orange", 4))
            cv.set(ox + 8, 33, C("yellow", 3))
            cv.set(ox + 7, 32, C("cha", 3))
            cv.set(ox + 9, 32, C("cha", 2))

    # y=44..47: Grounded continuous dressed limestone plinth base (no floating shadow!)
    for x in range(64):
        is_pier = (x % 16) in (0, 1, 2, 13, 14, 15)
        cv.set(x, 44, C("stone", 5 if is_pier else 4))
        h = hash2d(x, 45, 303)
        cv.set(x, 45, C("flagstone", 3 if (x % 8 != 0) else 1))
        if h % 6 == 0:
            cv.set(x, 46, C("moss", 1))
        else:
            cv.set(x, 46, C("flagstone", 2 if is_pier else 1))
        cv.set(x, 47, C("pavement", 0))

    return cv


def build_cloister_v() -> Canvas:
    """32x64 (2x4 tiles), TRUE 3/4 N-S receding castle cloister wing with south gable arch."""
    cv = Canvas(32, 64)

    # 1. y=0..48: Continuous N-S pitched slate roof (x=4..27) + stepping side buttresses (x=1..4, 27..30)
    # Rows y=0..15, 16..31, 32..47 follow an exact 16px vertical cadence for seamless vertical tiling!
    for y in range(0, 49):
        ry16 = y % 16
        shingle_row = (y % 4)
        for x in range(4, 28):
            if x == 4:
                cv.set(x, y, C("pavement", 1 if shingle_row == 3 else 2))
            elif x == 27:
                cv.set(x, y, C("kawara", 0))
            elif x in (15, 16):
                # Central N-S stone ridge cresting spine
                if ry16 % 4 == 0:
                    cv.set(x, y, C("pavement", 2 if x == 16 else 3))
                else:
                    cv.set(x, y, C("stone", 5 if x == 15 else 3))
            elif x < 15:
                # West slope: sunlit blue-grey slate (3/4 pitched plane)
                dist = 14 - x  # 0 near ridge .. 9 near eave
                h = hash2d(x, y // 4, 401)
                ramp = "tile" if (h % 3 == 0) else "kawara"
                if shingle_row == 3 and ((x + (y // 4) * 3) % 5 != 0):
                    col = C("kawara", 2)
                elif (x + (y // 4) * 2) % 4 == 0 and shingle_row in (1, 2):
                    col = C("kawara", 3)
                else:
                    idx = 5 if dist < 4 else (4 if dist < 8 else 3)
                    if shingle_row == 0 and dist < 6:
                        idx = min(6, idx + 1)
                    col = C(ramp, idx)
                cv.set(x, y, col)
            else:
                # East slope: shaded kawara slate
                dist = x - 17  # 0 near ridge .. 9 near eave
                h = hash2d(x, y // 4, 409)
                if shingle_row == 3 and ((x + (y // 4) * 3) % 5 != 0):
                    col = C("kawara", 0)
                elif (x + (y // 4) * 2) % 4 == 0 and shingle_row in (1, 2):
                    col = C("kawara", 1)
                else:
                    idx = 3 if dist < 4 else (2 if dist < 8 else 1)
                    if h % 5 == 0 and idx > 1:
                        idx -= 1
                    col = C("kawara", idx)
                cv.set(x, y, col)

        # Side stone wall cornice glimpse & regular stepping stone buttresses every 16px
        if 3 <= ry16 <= 12:
            # West buttress (x=1..4) — sunlit 3/4 sloped top cap + south face
            if ry16 == 3:
                cv.hline(1, 4, y, C("pavement", 1))
            elif ry16 in (4, 5):
                # Sloped 3/4 top cap plane of buttress!
                cv.set(1, y, C("pavement", 2))
                cv.set(2, y, C("stone", 6 if ry16 == 4 else 5))
                cv.set(3, y, C("stone", 6 if ry16 == 4 else 5))
                cv.set(4, y, C("stone", 4))
            elif ry16 < 12:
                cv.set(1, y, C("pavement", 1))
                cv.set(2, y, C("stone", 4 if ry16 % 3 else 3))
                cv.set(3, y, C("stone", 3))
                cv.set(4, y, C("pavement", 2))
            else:
                cv.hline(1, 4, y, C("pavement", 0))

            # East buttress (x=27..30) — shaded 3/4 sloped top cap + south face
            if ry16 == 3:
                cv.hline(27, 30, y, C("kawara", 0))
            elif ry16 in (4, 5):
                cv.set(27, y, C("pavement", 3))
                cv.set(28, y, C("stone", 4 if ry16 == 4 else 3))
                cv.set(29, y, C("pavement", 3 if ry16 == 4 else 2))
                cv.set(30, y, C("pavement", 0))
            elif ry16 < 12:
                cv.set(27, y, C("pavement", 2))
                cv.set(28, y, C("pavement", 2 if ry16 % 3 else 1))
                cv.set(29, y, C("pavement", 1))
                cv.set(30, y, C("pavement", 0))
            else:
                cv.hline(27, 30, y, C("pavement", 0))
        else:
            # Recessed side wall edge between buttresses
            cv.set(3, y, C("pavement", 2))
            cv.set(28, y, C("pavement", 0))

    # 2. Clean 3/4 south gable end & arch termination strictly in the bottom 16px (y=48..63)
    # so y=0..47 (ry=0..2) are 100% periodic 16px N-S roof+buttress tiles!
    for y in range(48, 54):
        dy = y - 48  # 0..5
        # Raking gable widens 2px per row from ridge (15..16) at y=48 to eaves (5..26) at y=53
        lx = max(4, 14 - dy * 2)
        rx = min(27, 17 + dy * 2)
        # Continue west & east pitched slate roof outside the raking gable down to eaves!
        for x in range(4, lx):
            cv.set(x, y, C("pavement", 2) if x == 4 else C("kawara", 4 if x > 8 else 3))
        for x in range(rx + 1, 28):
            cv.set(x, y, C("kawara", 0) if x == 27 else C("kawara", 2 if x < 23 else 1))
        # Stone gable coping & tympanum masonry
        for x in range(lx, rx + 1):
            if x in (lx, lx + 1):
                cv.set(x, y, C("pavement", 1) if x == lx else C("stone", 6))
            elif x in (rx - 1, rx):
                cv.set(x, y, C("stone", 4) if x == rx - 1 else C("pavement", 0))
            else:
                cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=6, wrap_w=32))

    # Small Gothic lancet/quatrefoil vent inside gable tympanum (x=15..16, y=50..52)
    cv.hline(15, 16, 50, C("pavement", 2))
    cv.hline(15, 16, 51, C("ink", 0))
    cv.hline(14, 17, 52, C("stone", 5))

    # Horizontal gable stringcourse / cornice at y=54
    cv.hline(2, 29, 54, C("stone", 5))
    cv.set(2, 54, C("pavement", 1))
    cv.set(29, 54, C("pavement", 0))

    # y=55..63: South cloister facade with corner buttress piers & pointed Gothic archway
    for y in range(55, 64):
        for x in range(2, 30):
            if x == 2 or x == 29:
                cv.set(x, y, C("pavement", 1 if x == 2 else 0))
            elif y == 55:
                cv.set(x, y, C("pavement", 2))
            else:
                cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=6, wrap_w=32))

    # Corner buttress piers (x=3..7 and x=24..28)
    for y in range(55, 62):
        cv.set(3, y, C("stone", 5))
        cv.set(7, y, C("pavement", 2))
        cv.set(24, y, C("stone", 4))
        cv.set(28, y, C("pavement", 1))

    # Pointed Gothic cloister portal arch (x=9..22, y=55..63)
    for y in range(55, 64):
        dy = y - 55
        if dy == 0:
            hw = 2
        elif dy == 1:
            hw = 4
        elif dy == 2:
            hw = 5
        else:
            hw = 6  # x=10..21 opening, stone jambs at 9 and 22
        lx = 16 - hw
        rx = 15 + hw
        cv.set(lx - 1, y, C("stone", 5))
        cv.set(rx + 1, y, C("pavement", 2))
        for x in range(lx, rx + 1):
            if x == lx and dy >= 2:
                # 3/4 inner west reveal of portal jamb
                cv.set(x, y, C("pavement", 3))
            elif y < 60:
                cv.set(x, y, C("ink", 0 if y < 58 else 1))
            else:
                # Walkable cloister stone floor continuing inside portal
                cv.set(x, y, C("lane", 1 if (x + y) % 3 == 0 else 2))

    # Plinth base on flanking piers (y=61..63), leaving portal floor flush
    for x in list(range(2, 10)) + list(range(22, 30)):
        cv.set(x, 61, C("stone", 5 if x < 16 else 4))
        cv.set(x, 62, C("flagstone", 2 if (x % 3) else 1))
        cv.set(x, 63, C("pavement", 0))
    # Subtle threshold step across portal mouth at y=63
    for x in range(10, 22):
        cv.set(x, 63, C("tarmac", 2 if (x % 4 == 0) else 3))

    return cv


def build_viaduct_bridge() -> Canvas:
    """64x48 (4x3 tiles), horizontally repeatable across Black Lake water."""
    cv = Canvas(64, 48)

    def is_pilaster(x: int) -> bool:
        # 8px wide pilaster refuges every 32px: x=60..63 + 0..3 and x=28..35
        return (x < 4) or (x >= 60) or (28 <= x <= 35)

    # 1. y=0..15 (ry=0): North 3/4 dressed-stone crenellated parapet (8px top plane + 8px inner face)
    for x in range(64):
        pil = is_pilaster(x)
        y_top = 0 if pil else 1
        cv.set(x, y_top, C("pavement", 0))
        # Horizontal 3/4 top stone coping plane (down to y=7)
        for y in range(y_top + 1, 8):
            joint = (x % 8 == 0) and not (pil and (x % 32 in (1, 2, 29, 30, 31, 61, 62)))
            if y == y_top + 1:
                cv.set(x, y, C("stone", 6 if not joint else 4))
            elif y == 7:
                cv.set(x, y, C("stone", 5 if pil else 4))
            else:
                h = hash2d(x // 8, y, 501)
                if joint:
                    cv.set(x, y, C("pavement", 3))
                else:
                    cv.set(x, y, C("stone" if h % 2 == 0 else "pavement", 5 if y < 5 else 4))

        # y=8..14: Inner south-facing parapet wall face (7px) + y=15 deck shadow (1px)
        cv.set(x, 8, C("pavement", 1))  # crisp cornice under-lip
        for y in range(9, 15):
            if pil:
                # Slightly proud pilaster face
                is_west_edge = x in (60, 28)
                is_east_edge = x in (3, 35)
                if is_west_edge:
                    cv.set(x, y, C("stone", 4))
                elif is_east_edge:
                    cv.set(x, y, C("pavement", 1))
                else:
                    cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=8, wrap_w=64))
            else:
                # Recessed blind gothic panel rhythm every 8px
                rx8 = x % 8
                if y in (10, 11, 12) and rx8 in (2, 3, 4, 5):
                    cv.set(x, y, C("pavement", 1 if (y == 10 or rx8 == 2) else 2))
                elif y == 14 and (hash2d(x, y, 509) % 5 == 0):
                    cv.set(x, y, C("moss", 1))
                else:
                    cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=8, tone_shift=-1, wrap_w=64))

        # Subtle parapet cast shadow onto walkable deck edge
        cv.set(x, 15, C("tarmac", 1 if not pil else 0))

    # 2. y=16..31 (ry=1): LOWER WALKABLE DECK — 100% opaque 4x1 tiles matching wz-v3-ter-flagstone-road
    # Exact lane[0..4] + tarmac[3..4] curb courses, horizontally seamless across 64px!
    for y in range(16, 32):
        for x in range(64):
            if y == 16:
                cv.set(x, y, C("tarmac", 4 if (x % 8 != 0) else 3))
            elif y == 31:
                cv.set(x, y, C("tarmac", 3 if (x % 8 != 4) else 2))
            else:
                # 5px-tall staggered dressed limestone road flagstones matching v3 flagstone-road
                row = (y - 17) // 5  # 0, 1, 2
                cy = (y - 17) % 5
                stag = 8 if (row % 2 == 1) else 0
                bx = (x + stag) % 16
                stone_w = 9 if bx < 9 else 7
                local_x = bx if bx < 9 else (bx - 9)
                stone_id = ((x + stag) // 8) % 8
                h = hash2d(stone_id, row, 521)
                if cy == 0 or local_x == 0:
                    # Low-contrast mortar joint
                    cv.set(x, y, C("lane", 0))
                elif (cy == 1 and local_x == 1) or (cy == 4 and local_x == stone_w - 1):
                    # Rounded stone corner matching wz-v3-ter-flagstone-road
                    cv.set(x, y, C("lane", 1))
                elif cy == 1:
                    cv.set(x, y, C("lane", 4 if (h % 3 == 0) else 3))
                elif cy == 4:
                    cv.set(x, y, C("lane", 1 if (h % 2 == 0) else 2))
                else:
                    cv.set(x, y, C("lane", 3 if (h % 2 == 0) else 2))

    # 3. y=32..47 (ry=2): South 3/4 parapet top plane + gothic arch spandrels & stone cutwater piers
    for x in range(64):
        pil = is_pilaster(x)
        # y=32..36: South parapet 3/4 horizontal top plane
        cv.set(x, 32, C("pavement", 1))
        for y in range(33, 37):
            joint = (x % 8 == 0) and not pil
            if y == 33:
                cv.set(x, y, C("stone", 6 if not joint else 4))
            elif y == 36:
                cv.set(x, y, C("stone", 5 if pil else 4))
            else:
                cv.set(x, y, C("pavement", 3) if joint else C("stone", 5 if (x + y) % 3 else 4))
        # y=37: South cornice overhang shadow
        cv.set(x, 37, C("pavement", 1 if not pil else 2))

    # Fill spandrel masonry y=38..47 first, then carve 2 pointed Gothic water arches & sculpt 3D cutwaters
    for y in range(38, 48):
        for x in range(64):
            cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=8, tone_shift=-1, wrap_w=64))

    # Sculpt 3D triangular stone cutwater piers centered at x=0 (wrapping 58..63 & 0..5) and x=32 (26..37)
    for center_x in (0, 32):
        for dx in range(-5, 6):
            x = (center_x + dx) % 64
            for y in range(38, 48):
                if dx == -5:
                    cv.set(x, y, C("pavement", 1))
                elif dx < 0:
                    # Sunlit west cutwater facet
                    cv.set(x, y, C("stone", 5 if (y % 3 != 0) else 3))
                elif dx == 0:
                    # Crisp prow ridge of triangular cutwater!
                    cv.set(x, y, C("stone", 6 if y < 45 else 4))
                elif dx < 5:
                    # Shaded east cutwater facet
                    cv.set(x, y, C("pavement", 2 if (y % 3 != 0) else 1))
                else:
                    cv.set(x, y, C("kawara", 0))
                # Mossy waterline weathering at bottom of cutwater piers (y=45..47)
                if y == 45 and abs(dx) in (1, 2, 3):
                    cv.set(x, y, C("moss", 2 if dx <= 0 else 1))
                elif y == 46 and abs(dx) <= 4:
                    cv.set(x, y, C("moss", 1 if dx <= 0 else 0))
                elif y == 47:
                    cv.set(x, y, C("kawara", 0))

    # Carve two pointed Gothic viaduct arches centered at x=16 and x=48
    for arch_cx in (16, 48):
        for y in range(39, 48):
            dy = y - 39  # 0..8
            if dy == 0:
                hw = 2
            elif dy == 1:
                hw = 4
            elif dy == 2:
                hw = 6
            elif dy == 3:
                hw = 7
            else:
                hw = 8  # open water span: 16px wide (e.g. x=8..23), stone voussoirs at 7 & 24

            lx = arch_cx - hw
            rx = arch_cx + hw - 1

            # Carved Gothic arch ring (voussoirs)
            cv.set(lx - 1, y, C("stone", 5 if dy < 4 else 4))
            if lx - 2 >= arch_cx - 10:
                cv.set(lx - 2, y, C("pavement", 2))
            cv.set(rx + 1, y, C("pavement", 3 if dy < 4 else 2))

            if dy == 0:
                # Underside of arch crown shadow
                for x in range(lx, rx + 1):
                    cv.set(x, y, C("kawara", 0))
            else:
                for x in range(lx, rx + 1):
                    if x in (lx, lx + 1) and dy >= 2:
                        # 3/4 inner vault barrel thickness visible on west side of arch!
                        cv.set(x, y, C("kawara", 1 if x == lx + 1 else 2))
                    else:
                        # Open alpha=0 so Black Lake water flows cleanly under viaduct arches!
                        cv.set(x, y, TRANSPARENT)

    return cv


def _draw_winged_boar(cv: Canvas, ox: int, oy: int, facing_right: bool) -> None:
    """Sculpted tarnished-bronze winged boar statue (18x20) perched on gate pier."""
    # Art grid 18w x 20h, facing right; mirrored horizontally if not facing_right
    rows = [
        "..BB..............",
        ".BllBB............",
        ".BlhllB...........",
        "..BlhlBB..........",
        "..BmlhllB.........",
        "...BmllhlB........",
        "...BdmllhlB.......",
        "....BdmmllB..bB...",
        ".....BddmmBBbhlB..",
        ".....BbhhhllhhmbB.",
        "....BbhllllhhlmmbB",
        "....Bbhlmmmmhlmmt.",
        "....BbhmmddmmhmbT.",
        "....BbdmddddmmbB..",
        ".....BbddBBddbb...",
        ".....BdbB..BdbB...",
        ".....BdbB..BdbB...",
        "....BhhhbBBhhhbB..",
        "...BddddddddddddB.",
        "...BBBBBBBBBBBBBB.",
    ]
    cmap = {
        "B": C("darkwood", 1),
        "d": C("cha", 2),
        "b": C("cha", 3),
        "m": C("cha", 4),
        "l": C("yellow", 2),
        "h": C("yellow", 3),
        "t": C("cream", 5),  # gleaming ivory tusk
        "T": C("yellow", 4),
    }
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch == ".":
                continue
            px = (ox + rx) if facing_right else (ox + 17 - rx)
            py = oy + ry
            col = cmap[ch]
            # Adjust NW sunlight slightly when mirrored so west side stays bright
            if not facing_right and ch in ("h", "d") and ry >= 9:
                col = C("yellow", 2) if ch == "h" else C("cha", 3)
            cv.set(px, py, col)
    # Bright eye glint
    eye_x = (ox + 14) if facing_right else (ox + 3)
    cv.set(eye_x, oy + 10, C("yellow", 5))


def build_boar_gate() -> Canvas:
    """96x80 (6x5 tiles): Grand Hogwarts winged-boar gate.
    CRITICAL: ry=2..4 (y=32..79) keeps x=34..61 strictly alpha=0 transparent!
    """
    cv = Canvas(96, 80)

    # 1. Left & Right massive 3/4 rusticated limestone gate piers
    # Left pier body: x=11..31, Right pier body: x=64..84
    for side, (px0, px1) in enumerate([(11, 31), (64, 84)]):
        # Square 3/4 stone cornice top plane: y=21..29 (projects 1px wider: px0-1 .. px1+1)
        cx0, cx1 = px0 - 1, px1 + 1
        cv.hline(cx0, cx1, 21, C("pavement", 1))
        for y in range(22, 28):
            for x in range(cx0, cx1 + 1):
                if x == cx0:
                    cv.set(x, y, C("pavement", 1))
                elif x == cx1:
                    cv.set(x, y, C("pavement", 0))
                elif y == 22:
                    cv.set(x, y, C("stone", 6))
                elif y == 27:
                    cv.set(x, y, C("stone", 5))
                else:
                    joint = ((x - cx0) % 6 == 0)
                    cv.set(x, y, C("pavement", 3) if joint else C("stone", 5 if y < 25 else 4))
        # Molded cornice front fascia & dentil shadow (y=28..30)
        cv.hline(cx0, cx1, 28, C("stone", 4))
        for x in range(cx0 + 1, cx1):
            cv.set(x, 29, C("stone", 5) if (x % 3 != 0) else C("pavement", 2))
        cv.hline(px0, px1, 30, C("pavement", 1))

        # Rusticated ashlar pillar shaft: y=31..69
        for y in range(31, 70):
            quoin_row = ((y - 31) // 5) % 2
            for x in range(px0, px1 + 1):
                if x == px0:
                    cv.set(x, y, C("pavement", 1))
                elif x == px1:
                    cv.set(x, y, C("pavement", 0))
                elif x in (px0 + 1, px0 + 2) and (quoin_row == 0 or x == px0 + 1):
                    # Sunlit rusticated west quoin blocks
                    cv.set(x, y, C("stone", 5 if (y - 31) % 5 != 0 else 3))
                elif x in (px1 - 2, px1 - 1) and (quoin_row == 1 or x == px1 - 1):
                    # Shaded east quoin blocks
                    cv.set(x, y, C("pavement", 2 if (y - 31) % 5 != 0 else 1))
                else:
                    cv.set(x, y, ashlar_stone_color(x, y, course_h=5, block_w=7, wrap_w=96))

        # Recessed Gothic niche & warm iron pier lantern (centered on pier)
        mid_x = (px0 + px1) // 2  # 21 on left, 74 on right
        for y in range(38, 62):
            hw = 2 if y == 38 else (3 if y == 39 else 4)
            for x in range(mid_x - hw, mid_x + hw + 1):
                if x == mid_x - hw:
                    cv.set(x, y, C("pavement", 2))
                elif x == mid_x + hw:
                    cv.set(x, y, C("stone", 4))
                else:
                    cv.set(x, y, C("tarmac", 1 if y > 41 else 0))
        # Niche stone sill at y=62..63
        cv.hline(mid_x - 5, mid_x + 5, 62, C("stone", 5))
        cv.hline(mid_x - 5, mid_x + 5, 63, C("pavement", 1))

        # Wrought-iron lantern inside niche (mid_x-2 .. mid_x+2, y=44..54)
        cv.vline(mid_x, 42, 44, C("kuro", 1))
        cv.hline(mid_x - 2, mid_x + 2, 45, C("kuro", 1))
        for ly in range(46, 52):
            cv.set(mid_x - 2, ly, C("kuro", 2))
            cv.set(mid_x + 2, ly, C("kuro", 1))
            for lx in range(mid_x - 1, mid_x + 2):
                if lx == mid_x and ly in (48, 49):
                    cv.set(lx, ly, C("yellow", 5))
                elif ly in (47, 48, 49, 50):
                    cv.set(lx, ly, C("orange", 4 if lx <= mid_x else 3))
                else:
                    cv.set(lx, ly, C("yellow", 3))
        cv.hline(mid_x - 2, mid_x + 2, 52, C("kuro", 1))
        cv.set(mid_x, 53, C("kuro", 1))
        # Subtle warm glow on niche stone around lantern
        for gy in range(46, 53):
            cv.set(mid_x - 3, gy, C("cha", 4))
            cv.set(mid_x + 3, gy, C("cha", 3))

        # Heavy stepped mossy limestone pier plinth (y=70..79, flush within pier bounds)
        bx0 = max(0, px0 - 1) if side == 0 else px0  # keep right pier >=64, left pier <=31!
        bx1 = px1 if side == 0 else min(95, px1 + 1)
        cv.hline(bx0, bx1, 70, C("stone", 5))
        for y in range(71, 79):
            for x in range(bx0, bx1 + 1):
                if x == bx0 or x == bx1:
                    cv.set(x, y, C("pavement", 0))
                elif (y - 71) % 4 == 0 or (x % 6 == 0):
                    cv.set(x, y, C("flagstone", 1))
                elif y >= 76 and hash2d(x, y, 601) % 3 == 0:
                    cv.set(x, y, C("moss", 1 if y == 77 else 2))
                else:
                    cv.set(x, y, C("flagstone", 3 if x < mid_x else 2))
        cv.hline(bx0, bx1, 79, C("pavement", 0))

    # Perched bronze winged-boar statues atop left & right piers (ry=0..1, y=3..22)
    _draw_winged_boar(cv, 13, 3, facing_right=True)
    _draw_winged_boar(cv, 65, 3, facing_right=False)

    # 2. Side wrought-iron fencing & dwarf stone walls at ry=3..4 (x=0..10 and x=85..95, y=48..79)
    for fx0, fx1 in [(0, 10), (85, 95)]:
        # Dwarf stone wall base y=67..79
        cv.hline(fx0, fx1, 67, C("stone", 5))
        cv.hline(fx0, fx1, 68, C("stone", 4))
        cv.hline(fx0, fx1, 69, C("pavement", 1))
        for y in range(70, 79):
            for x in range(fx0, fx1 + 1):
                if y % 4 == 2 or x % 5 == 0:
                    cv.set(x, y, C("flagstone", 1))
                elif y >= 76 and (x + y) % 3 == 0:
                    cv.set(x, y, C("moss", 1))
                else:
                    cv.set(x, y, C("flagstone", 3 if y < 74 else 2))
        cv.hline(fx0, fx1, 79, C("pavement", 0))

        # Horizontal wrought-iron rails at y=52 and y=64
        cv.hline(fx0, fx1, 52, C("kuro", 2))
        cv.hline(fx0, fx1, 64, C("kuro", 1))
        # Vertical iron spear-pickets with bronze finials
        for x in range(fx0 + 1, fx1 + 1, 3):
            cv.set(x, 48, C("yellow", 3))
            cv.set(x, 49, C("cha", 4))
            cv.vline(x, 50, 66, C("kuro", 1 if x % 2 else 2))

    # 3. Folded-open wrought-iron gate leaves tucked tightly against inner pier jambs
    # Left leaf at x=30..33 (keeping x=34..61 100% alpha=0!), Right leaf at x=62..65
    for lx0, lx1, is_left in [(30, 33, True), (62, 65, False)]:
        # Perspective folded gate top rail sloping slightly from y=34 to y=36
        cv.hline(lx0, lx1, 35, C("kuro", 2))
        cv.hline(lx0, lx1, 54, C("kuro", 2))
        cv.hline(lx0, lx1, 74, C("kuro", 1))
        # Finials above top rail (y=32..34)
        for x in (lx0 + 1, lx1):
            if 34 <= x <= 61:
                continue
            cv.set(x, 32, C("yellow", 3))
            cv.set(x, 33, C("cha", 4))
            cv.vline(x, 34, 77, C("kuro", 2 if x == lx0 + 1 else 1))
        # Hinge brackets into stone pier
        hinge_x = 31 if is_left else 64
        for hy in (38, 56, 72):
            cv.set(hinge_x, hy, C("kuro", 1))
            cv.set(32 if is_left else 63, hy, C("steel", 3))

    # 4. Overhead wrought-iron & heraldic arch across center passage (x=32..63, strictly y=2..31!)
    for x in range(32, 64):
        dx = (x - 47.5) / 16.5  # -1..+1
        outer_y = int(round(6 + 16 * (dx * dx)))   # 6 at crown .. 22 at piers
        inner_y = int(round(13 + 16 * (dx * dx)))  # 13 at crown .. 29 at piers
        inner_y = min(30, inner_y)

        # Outer & inner forged iron arch ribs
        cv.set(x, outer_y, C("kuro", 1))
        cv.set(x, outer_y + 1, C("steel", 3))
        cv.set(x, min(31, inner_y), C("kuro", 1))
        cv.set(x, max(outer_y + 1, min(31, inner_y - 1)), C("kuro", 2))

        # Vertical gothic iron scrollwork bars between outer & inner arch ribs
        if x % 3 == 0:
            for y in range(outer_y + 2, min(31, inner_y - 1)):
                cv.set(x, y, C("kuro", 2 if (y % 2 == 0) else 3))

    # Central Hogwarts heraldic stone & bronze crest shield at crown (x=42..53, y=2..17)
    # Bronze finial crest at y=2..4
    cv.hline(47, 48, 2, C("yellow", 4))
    cv.hline(46, 49, 3, C("cha", 5))
    cv.hline(44, 51, 4, C("yellow", 3))
    for y in range(5, 17):
        hw = 5 if y < 12 else max(1, 5 - (y - 11))
        lx, rx = 48 - hw, 47 + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 5 or y >= 15:
                cv.set(x, y, C("yellow", 3 if x <= 47 else 2))
            elif x in (47, 48) or y == 10:
                # Gold cross divider of 4-house escutcheon
                cv.set(x, y, C("straw", 3))
            elif x < 47 and y < 10:
                cv.set(x, y, C("brick", 3))   # muted crimson quarter
            elif x > 48 and y < 10:
                cv.set(x, y, C("midori", 3))  # muted emerald quarter
            elif x < 47 and y > 10:
                cv.set(x, y, C("yellow", 2))  # muted ochre quarter
            else:
                cv.set(x, y, C("tile", 3))    # muted slate-blue quarter

    # Hanging wrought-iron arch lantern below shield (x=45..50, y=17..29 — strictly <= 31!)
    cv.hline(47, 48, 17, C("kuro", 1))
    cv.hline(47, 48, 18, C("kuro", 2))
    cv.hline(45, 50, 19, C("kuro", 1))
    for y in range(20, 26):
        cv.set(45, y, C("kuro", 2))
        cv.set(50, y, C("kuro", 1))
        for x in range(46, 50):
            if x in (47, 48) and y in (22, 23):
                cv.set(x, y, C("yellow", 5))
            elif y in (21, 22, 23, 24):
                cv.set(x, y, C("orange", 4 if x <= 47 else 3))
            else:
                cv.set(x, y, C("yellow", 3))
    cv.hline(45, 50, 26, C("kuro", 1))
    cv.hline(46, 49, 27, C("cha", 3))
    cv.hline(47, 48, 28, C("kuro", 1))

    # Enforce strict alpha=0 guarantee on x=34..61, y=32..79
    cv.clear_rect(34, 32, 61, 79)
    return cv


def build_courtyard_fountain() -> Canvas:
    """64x64 (4x4 tiles): 3/4 octagonal carved limestone courtyard fountain (NO black pancake!)."""
    cv = Canvas(64, 64)

    def oct_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
        dx = abs(x - cx) / rx
        dy = abs(y - cy) / ry
        # Octagonal norm: max(|dx|, |dy|, (|dx|+|dy|)*0.72)
        return max(dx, dy, (dx + dy) * 0.72)

    cx, cy_top = 31.5, 34.5
    cy_base = cy_top + 13.0  # 47.5 — exact ground plane of the 13px basin wall!

    # 1. Grounded carved octagonal stone step plinth hugging cy_base (NO side ears, NO dark oval!)
    for y in range(34, 63):
        for x in range(4, 60):
            d_step_top = oct_dist(x, y, cx, cy_base, 26.2, 13.6)
            if d_step_top <= 1.0:
                if d_step_top > 0.92:
                    cv.set(x, y, C("pavement", 1 if x < 32 else 2))
                else:
                    cv.set(x, y, C("stone", 5 if x < 32 else 4))
            else:
                in_riser = False
                for extr in (1, 2):
                    if oct_dist(x, y - extr, cx, cy_base, 26.2, 13.6) <= 1.0:
                        in_riser = True
                        break
                if in_riser and y >= cy_base - 4:
                    d_bot = oct_dist(x, y - 2, cx, cy_base, 26.2, 13.6)
                    if d_bot > 0.92 or x <= 6 or x >= 57:
                        cv.set(x, y, C("pavement", 0))
                    elif hash2d(x, y, 701) % 4 == 0:
                        cv.set(x, y, C("moss", 1))
                    else:
                        cv.set(x, y, C("flagstone", 3 if x < 32 else 2))

    # 2. Vertical octagonal carved stone basin wall (extruded from cy_top=34.5 down by 13px to 47.5)
    for y in range(22, 58):
        for x in range(7, 57):
            # Check if (x, y) lies in vertical extrusion of outer rim octagon (rx=23.5, ry=12.5)
            in_wall = False
            for extr in range(1, 14):
                if oct_dist(x, y - extr, cx, cy_top, 23.5, 12.5) <= 1.0:
                    in_wall = True
                    break
            if in_wall and oct_dist(x, y, cx, cy_top, 23.5, 12.5) > 1.0:
                # Front / angled south octagonal basin walls!
                dx = x - cx
                if abs(dx) > 22.0:
                    cv.set(x, y, C("pavement", 1 if dx < 0 else 0))
                else:
                    # Threefacets: SW sunlit (dx < -9), S mid (-9 <= dx <= 9), SE shaded (dx > 9)
                    tone = 1 if dx < -9 else (0 if dx <= 9 else -1)
                    col = ashlar_stone_color(x, y, course_h=4, block_w=6, tone_shift=tone, wrap_w=64)
                    # Recessed blind gothic panels on the 3 visible south facets
                    in_panel_x = (
                        (-19 <= dx <= -12)
                        or (-7 <= dx <= -2)
                        or (2 <= dx <= 7)
                        or (12 <= dx <= 19)
                    )
                    # Local wall height below rim at column x
                    rim_y = cy_top + 12.5 * min(1.0, max(0.38, 1.38 - abs(dx) / 23.5))
                    rel_y = y - int(rim_y)
                    if in_panel_x and 3 <= rel_y <= 9:
                        col = C("pavement", 2 if dx < 0 else 1)
                    elif rel_y == 1:
                        col = C("pavement", 1)  # crisp shadow directly under rim overhang
                    elif rel_y >= 11 and hash2d(x, y, 709) % 4 == 0:
                        col = C("moss", 1)
                    cv.set(x, y, col)

    # 3. 3/4 Horizontal octagonal stone rim ledge + inner basin drop + calm blue-slate water
    for y in range(20, 49):
        for x in range(7, 57):
            d_out = oct_dist(x, y, cx, cy_top, 24.2, 13.0)
            d_in = oct_dist(x, y, cx, cy_top, 20.2, 10.2)
            if d_out <= 1.0 and d_in > 1.0:
                # Wide 3/4 flat top stone rim plane!
                if d_out > 0.93:
                    cv.set(x, y, C("pavement", 1 if y < cy_top else 2))
                elif d_in < 1.08:
                    cv.set(x, y, C("stone", 6 if y > cy_top else 4))
                else:
                    joint = ((int(x) + int(y)) % 9 == 0)
                    cv.set(x, y, C("pavement", 4) if joint else C("stone", 6 if x < 34 else 5))
            elif d_in <= 1.0:
                # Inside octagon: top 4px reveals the inner north limestone basin wall, below is water!
                d_water = oct_dist(x, y - 4, cx, cy_top, 20.2, 10.2)
                if d_water > 1.0:
                    # Visible inner stone wall drop on north half (locks 3/4 perspective!)
                    cv.set(x, y, C("pavement", 2 if x > 31 else 3))
                else:
                    # Calm deep blue-slate Scottish water surface (kawara / tile — NO neon cyan!)
                    r = math.hypot((x - cx) / 18.0, (y - (cy_top + 2.0)) / 9.0)
                    h = hash2d(x, y, 719)
                    if oct_dist(x, y - 4, cx, cy_top, 20.2, 10.2) > 0.90:
                        # Deep water edge shadow under inner stone wall
                        cv.set(x, y, C("kawara", 1))
                    elif 0.52 <= r <= 0.60 and (x + y) % 2 == 0:
                        cv.set(x, y, C("tile", 4))
                    else:
                        cv.set(x, y, C("tile", 2 if (h % 3 == 0) else 1))

    # 4. Tiered Gothic central limestone spire + upper bowl + 3 carved eagle/gargoyle water spouts
    # Lower octagonal pedestal emerging from water (x=25..38, y=24..39)
    for y in range(25, 40):
        for x in range(25, 39):
            if y == 39 and (x in (25, 38)):
                continue
            if x == 25:
                cv.set(x, y, C("pavement", 2))
            elif x == 38:
                cv.set(x, y, C("pavement", 1))
            elif x < 30:
                cv.set(x, y, C("stone", 5 if y % 4 != 0 else 4))
            elif x <= 34:
                # Pointed gothic lancet niche on front of pedestal
                if x in (31, 32) and 28 <= y <= 34:
                    cv.set(x, y, C("pavement", 1))
                else:
                    cv.set(x, y, C("stone", 4 if y % 4 != 0 else 3))
            else:
                cv.set(x, y, C("pavement", 3 if y % 4 != 0 else 2))

    # White-slate ripple collar where pedestal meets water (y=39..40)
    for x in range(24, 40):
        cv.set(x, 39, C("tile", 5 if x % 2 == 0 else 4))
        if 26 <= x <= 37:
            cv.set(x, 40, C("coolwhite", 3) if x % 3 == 0 else C("tile", 4))

    # Upper scalloped 3/4 stone basin bowl (x=21..42, y=18..25)
    for y in range(18, 26):
        for x in range(21, 43):
            d_u = math.hypot((x - cx) / 10.5, (y - 20.5) / 3.5)
            d_ub = math.hypot((x - cx) / 8.5, (y - 23.0) / 3.0)
            if d_u <= 1.0:
                if d_u > 0.76:
                    cv.set(x, y, C("stone", 6 if y >= 21 else 5))
                else:
                    # Upper bowl blue-slate water surface!
                    cv.set(x, y, C("tile", 4 if (x + y) % 3 == 0 else 3))
            elif y >= 21 and d_ub <= 1.0:
                # Underside of upper stone bowl
                cv.set(x, y, C("stone", 4) if x < 31 else C("pavement", 2))

    # Slender carved Gothic spire & bronze finial rising from upper bowl (y=3..20)
    cv.hline(31, 32, 3, C("yellow", 4))
    cv.hline(31, 32, 4, C("cha", 4))
    cv.hline(30, 33, 5, C("yellow", 3))
    for y in range(6, 21):
        hw = 1 if y < 9 else (2 if y < 14 else 3)
        lx, rx = 32 - hw, 31 + hw
        for x in range(lx, rx + 1):
            if x == lx:
                cv.set(x, y, C("stone", 6 if (y % 3 != 0) else 4))
            elif x == rx:
                cv.set(x, y, C("pavement", 2))
            else:
                cv.set(x, y, C("stone", 5 if x <= 31 else 4))
        # Gothic crocket buds every 4px along spire edges
        if y in (9, 13, 17):
            cv.set(lx - 1, y, C("stone", 5))
            cv.set(rx + 1, y, C("pavement", 3))

    # Three carved stone spouts (west, south, east) + gracefulslate-silver water arcs & ripples
    # West spout & water arc -> lands around (18, 37)
    cv.hline(23, 25, 29, C("stone", 5))
    for ax, ay in [(22, 29), (20, 30), (19, 31), (18, 33), (18, 35), (18, 36)]:
        cv.set(ax, ay, C("coolwhite", 3) if ay % 2 == 0 else C("tile", 5))
    # East spout & water arc -> lands around (45, 37)
    cv.hline(38, 40, 29, C("pavement", 3))
    for ax, ay in [(41, 29), (43, 30), (44, 31), (45, 33), (45, 35), (45, 36)]:
        cv.set(ax, ay, C("coolwhite", 3) if ay % 2 == 0 else C("tile", 5))
    # South spout & water stream -> lands around (31..32, 43)
    cv.hline(31, 32, 33, C("stone", 6))
    for ay in range(34, 43):
        cv.set(31, ay, C("coolwhite", 3 if ay % 2 == 0 else 4))
        cv.set(32, ay, C("tile", 5 if ay % 2 == 0 else 4))

    # Calm elliptical splash ripple rings around the 3 landing points
    for rcx, rcy in [(18.0, 37.0), (45.0, 37.0), (31.5, 43.0)]:
        for y in range(int(rcy) - 2, int(rcy) + 3):
            for x in range(int(rcx) - 4, int(rcx) + 5):
                d = math.hypot((x - rcx) / 3.8, (y - rcy) / 1.8)
                if 0.72 <= d <= 1.08:
                    cv.set(x, y, C("coolwhite", 3) if (x + y) % 2 == 0 else C("tile", 5))

    return cv


def build_all_masonry() -> list[str]:
    saved = []
    for name, fn in [
        ("wz-v2-wall-cloister-h.png", build_cloister_h),
        ("wz-v2-wall-cloister-v.png", build_cloister_v),
        ("wz-v2-prop-viaduct-bridge.png", build_viaduct_bridge),
        ("wz-v2-gate-boar-arch.png", build_boar_gate),
        ("wz-v2-prop-courtyard-fountain.png", build_courtyard_fountain),
    ]:
        p = fn().save(name)
        saved.append(str(p))
    return saved


if __name__ == "__main__":
    for p in build_all_masonry():
        print("Built:", p)
