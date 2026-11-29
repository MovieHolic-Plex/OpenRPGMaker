#!/usr/bin/env python3
"""Generate Group C (4 16x48 doors/sidedoors) & Group D (3 wall hangings + 4 3/4 stairs)."""
from __future__ import annotations

from PIL import Image
from common import Canvas, RGBA, TRANSPARENT, hash2d, hx, save_png


# ==============================================================================
# GROUP C — 4 Partition Doors & Open Sidedoors (16x48)
# ==============================================================================

def gen_door_gothic_arch() -> Image.Image:
    """10. door-gothic-arch.png (16x48; lower 16x32 also staged as wz-v2-in-door-gothic.png): North-south pointed gothic stone partition doorway."""
    c_rim = hx("#1a1226")
    c_dk = hx("#2a2838")
    c_sh = hx("#434151")
    c_mid = hx("#565464")
    c_st0 = hx("#6f6a7c")
    c_st1 = hx("#85808d")
    c_hi0 = hx("#969199")
    c_hi1 = hx("#c4b8ac")

    cv = Canvas(16, 48, TRANSPARENT)

    # y=0..10: Left (0..2) and Right (13..15) wall-top cap jamb extensions; center (3..12) transparent
    for y in range(0, 11):
        joint = y in (5, 10)
        for x in (0, 1, 2):
            c = c_rim if (x == 0 or joint) else (c_hi0 if x == 1 else c_mid)
            cv.set(x, y, c)
        for x in (13, 14, 15):
            c = c_rim if (x == 15 or joint) else (c_hi0 if x == 13 else c_mid)
            cv.set(x, y, c)

    # y=11..15: Stone wall-top cap lintel + gothic arch crown across x=0..15
    cv.hline(0, 15, 11, c_rim)
    cv.hline(0, 15, 12, c_hi0)
    cv.set(0, 12, c_rim)
    cv.set(15, 12, c_rim)
    cv.hline(0, 15, 13, c_st0)
    cv.hline(6, 9, 13, c_hi1)  # keystone top highlight
    cv.hline(0, 15, 14, c_mid)
    cv.set(5, 13, c_dk)
    cv.set(10, 13, c_dk)
    cv.set(5, 14, c_dk)
    cv.set(10, 14, c_dk)
    cv.hline(0, 15, 15, c_rim)

    # y=16..31: Pointed gothic stone arch & jambs with open dark-rimmed passage center
    # Arch inner opening half-widths per row y=16..24 (pointed lancet apex at y=18..19)
    arch_open: dict[int, tuple[int, int]] = {
        19: (7, 8),
        20: (6, 9),
        21: (5, 10),
        22: (4, 11),
        23: (4, 11),
    }
    for y in range(16, 32):
        if y <= 18:
            # Solid spandrel & keystone masonry above pointed apex
            for x in range(16):
                if x in (0, 15):
                    c = c_dk
                elif y == 16:
                    c = c_hi1 if 6 <= x <= 9 else (c_hi0 if x % 4 != 0 else c_mid)
                elif y == 17:
                    c = c_hi0 if x in (7, 8) else (c_st1 if x not in (5, 10) else c_sh)
                else:
                    c = c_rim if x in (7, 8) else (c_st0 if x not in (4, 11) else c_sh)
                cv.set(x, y, c)
        elif y in arch_open:
            lo_x, hi_x = arch_open[y]
            for x in range(16):
                if lo_x < x < hi_x:
                    # Open passage center (transparent)
                    continue
                elif x in (lo_x, hi_x):
                    # Dark inner gothic arch soffit rim
                    cv.set(x, y, c_rim)
                elif x in (lo_x - 1, hi_x + 1):
                    # Carved stone arch voussoir bevel
                    cv.set(x, y, c_hi1 if x < 8 else c_st1)
                elif x in (0, 15):
                    cv.set(x, y, c_dk)
                else:
                    cv.set(x, y, c_st0 if (x + y) % 3 else c_mid)
        else:
            # y=24..31: 3px stone jambs + 1px dark inner reveal at x=3,12 on upper rows
            course_j = y in (26, 30)
            for x in (0, 1, 2):
                if course_j:
                    c = c_dk
                elif x == 0:
                    c = c_mid
                elif x == 1:
                    c = c_hi0
                else:
                    c = c_rim
                cv.set(x, y, c)
            for x in (13, 14, 15):
                if course_j:
                    c = c_dk
                elif x == 13:
                    c = c_rim
                elif x == 14:
                    c = c_hi0
                else:
                    c = c_dk
                cv.set(x, y, c)

    # y=32..47: Stone jamb bases on left/right 3px + walkable carved stone threshold sill at bottom
    for y in range(32, 48):
        course_j = y in (35, 40, 44)
        for x in (0, 1, 2):
            if y == 47:
                c = c_rim
            elif course_j:
                c = c_dk
            elif y >= 45:
                c = c_hi1 if x == 1 else c_mid  # moulded jamb plinth foot
            else:
                c = c_mid if x == 0 else (c_hi0 if x == 1 else c_rim)
            cv.set(x, y, c)
        for x in (13, 14, 15):
            if y == 47:
                c = c_rim
            elif course_j:
                c = c_dk
            elif y >= 45:
                c = c_hi0 if x == 14 else c_sh
            else:
                c = c_rim if x == 13 else (c_st1 if x == 14 else c_dk)
            cv.set(x, y, c)

    # Walkable carved stone threshold sill across center x=3..12 at y=43..47
    cv.hline(3, 12, 43, c_sh)
    for x in range(3, 13):
        joint = x in (6, 9)
        cv.set(x, 44, c_mid if joint else c_hi1)
        cv.set(x, 45, c_mid if joint else c_hi0)
        cv.set(x, 46, c_sh if joint else c_st1)
        cv.set(x, 47, c_dk)

    return cv.im


def gen_door_oak_frame() -> Image.Image:
    """11. door-oak-frame.png (16x48): North-south carved oak timber partition doorway."""
    c_rim = hx("#140c14")
    c_dk = hx("#22141c")
    c_sh = hx("#331e22")
    c_oak0 = hx("#462a28")
    c_oak1 = hx("#5c3a30")
    c_oak2 = hx("#7e5536")
    c_hi0 = hx("#9b6f44")
    c_hi1 = hx("#b88c5c")
    c_iron = hx("#484a58")

    cv = Canvas(16, 48, TRANSPARENT)

    # y=0..10: Left/right 3px oak top-cap jambs
    for y in range(0, 11):
        joint = y == 6
        for x in (0, 1, 2):
            c = c_rim if (x == 0 or joint) else (c_hi0 if x == 1 else c_oak1)
            cv.set(x, y, c)
        for x in (13, 14, 15):
            c = c_rim if (x == 15 or joint) else (c_hi0 if x == 13 else c_oak1)
            cv.set(x, y, c)

    # y=11..15: Heavy oak lintel beam cap across x=0..15
    cv.hline(0, 15, 11, c_rim)
    cv.hline(0, 15, 12, c_hi0)
    cv.set(0, 12, c_rim)
    cv.set(15, 12, c_rim)
    cv.hline(0, 15, 13, c_oak2)
    cv.set(3, 13, c_hi1)
    cv.set(12, 13, c_hi1)  # wooden dowel pins
    cv.hline(0, 15, 14, c_oak0)
    cv.hline(0, 15, 15, c_rim)

    # y=16..20: Carved oak lintel frieze across x=0..15
    cv.hline(0, 15, 16, c_hi1)
    cv.set(0, 16, c_dk)
    cv.set(15, 16, c_dk)
    for x in range(16):
        cv.set(x, 17, c_dk if x in (0, 15) else (c_hi0 if x in (4, 11) else c_oak2))
        cv.set(x, 18, c_dk if x in (0, 15) else c_oak1)
        cv.set(x, 19, c_rim)

    # y=20..22: Angled oak corner corbel brackets + jambs
    corbels = {20: (5, 10), 21: (4, 11), 22: (3, 12)}
    for y, (lx, rx) in corbels.items():
        for x in range(0, lx + 1):
            c = c_dk if x == 0 else (c_rim if x == lx else (c_hi0 if x == 1 else c_oak2))
            cv.set(x, y, c)
        for x in range(rx, 16):
            c = c_dk if x == 15 else (c_rim if x == rx else (c_hi0 if x == 14 else c_oak1))
            cv.set(x, y, c)

    # y=23..47: Carved oak posts (left/right 3px) + wrought-iron hinge pintles + plinth bases
    for y in range(23, 48):
        hinge = y in (26, 39)
        plinth = y >= 44
        for x in (0, 1, 2):
            if y == 47:
                c = c_rim
            elif hinge and x == 2:
                c = c_iron
            elif plinth:
                c = c_oak0 if x == 0 else (c_hi1 if (x == 1 and y == 44) else c_oak2)
            else:
                c = c_oak0 if x == 0 else (c_hi0 if x == 1 else c_rim)
            cv.set(x, y, c)
        for x in (13, 14, 15):
            if y == 47:
                c = c_rim
            elif plinth:
                c = c_oak0 if x == 15 else (c_hi0 if (x == 14 and y == 44) else c_oak1)
            else:
                c = c_rim if x == 13 else (c_oak2 if x == 14 else c_dk)
            cv.set(x, y, c)

    # Walkable wooden threshold sill at y=43..47 across x=3..12
    cv.hline(3, 12, 43, c_sh)
    for x in range(3, 13):
        pin = x in (4, 11)
        cv.set(x, 44, c_hi1)
        cv.set(x, 45, c_iron if pin else c_hi0)
        cv.set(x, 46, c_oak1)
        cv.set(x, 47, c_dk)

    return cv.im


def gen_sidedoor_stone() -> Image.Image:
    """12. sidedoor-stone.png (16x48): Open 3/4 east-west stone partition doorway (NO door leaf)."""
    c_rim = hx("#1a1226")
    c_dk = hx("#2a2838")
    c_sh = hx("#434151")
    c_mid = hx("#565464")
    c_st0 = hx("#6f6a7c")
    c_st1 = hx("#85808d")
    c_hi0 = hx("#969199")
    c_hi1 = hx("#c4b8ac")

    cv = Canvas(16, 48, TRANSPARENT)

    # y=0..7: 8px stone wall-top end-cap matching edge-stone
    for y in range(8):
        for x in range(16):
            if y == 0 or x == 0 or x == 15:
                c = c_rim
            elif y == 7:
                c = c_rim
            elif y == 1 or x == 1:
                c = c_hi0 if (x < 14 and y < 6) else c_mid
            elif y == 6 or x == 14:
                c = c_dk
            elif x in (6, 10) and 2 <= y <= 5:
                c = c_dk  # cap masonry joint
            else:
                c = c_mid if ((x + y) % 3 == 0) else c_st0
            cv.set(x, y, c)

    # y=8..31: Dressed stone partition wall end-cap pillar cross-section
    courses = [
        (8, 5, [(0, 9), (9, 7)]),
        (13, 5, [(0, 6), (6, 10)]),
        (18, 5, [(0, 10), (10, 6)]),
        (23, 5, [(0, 7), (7, 9)]),
    ]
    cv.fill_rect(0, 8, 16, 24, c_dk)
    for r_i, (ry, rh, segs) in enumerate(courses):
        for s_i, (sx, sw) in enumerate(segs):
            for dy in range(rh - 1):
                for dx in range(sw):
                    xp = sx + dx
                    yp = ry + dy
                    if xp == 0:
                        c = c_mid
                    elif xp == 15 or (dx == sw - 1 and xp < 15):
                        c = c_dk
                    elif dy == 0:
                        c = c_hi1 if dx <= sw // 2 else c_hi0
                    elif dx == 0 or (xp == 1 and sx == 0):
                        c = c_hi0
                    elif dy == rh - 2:
                        c = c_st0
                    else:
                        c = c_st1 if ((xp + yp + r_i + s_i) % 4 != 0) else c_hi0
                    cv.set(xp, yp, c)

    # Molded plinth base of stone partition end-cap (y=28..31)
    cv.hline(0, 15, 28, c_hi1)
    cv.set(0, 28, c_mid)
    cv.set(15, 28, c_dk)
    cv.hline(0, 15, 29, c_st0)
    cv.set(8, 29, c_dk)
    cv.hline(0, 15, 30, c_mid)
    cv.set(8, 30, c_dk)
    cv.hline(0, 15, 31, c_rim)

    # y=32..33: Crisp dithered binary contact shadow under wall end-cap (matching sidedoor-iron.png)
    for x in range(0, 16, 2):
        cv.set(x, 32, c_dk)
    for x in range(1, 16, 2):
        if 3 <= x <= 12:
            cv.set(x, 33, c_dk)

    # y=32..47, x=4..11 (8px centered strip): Walkable flat stone threshold strip across floor
    for y in range(32, 48):
        joint = y in (37, 42, 47)
        for x in range(4, 12):
            if x == 4:
                c = c_sh
            elif x == 11:
                c = c_dk
            elif y == 32:
                c = c_dk
            elif y == 33:
                c = c_sh
            elif joint:
                c = c_mid
            elif x == 5 or y in (38, 43):
                c = c_hi1 if x < 9 else c_hi0
            else:
                c = c_st1 if ((x + y) % 5 != 0) else c_st0
            cv.set(x, y, c)

    return cv.im


def gen_sidedoor_oak() -> Image.Image:
    """13. sidedoor-oak.png (16x48): Open 3/4 east-west oak partition doorway (NO door leaf)."""
    c_rim = hx("#140c14")
    c_dk = hx("#22141c")
    c_sh = hx("#331e22")
    c_oak0 = hx("#462a28")
    c_oak1 = hx("#5c3a30")
    c_oak2 = hx("#7e5536")
    c_hi0 = hx("#9b6f44")
    c_hi1 = hx("#b88c5c")
    c_pl_lo = hx("#857466")
    c_pl_md = hx("#ab9a78")
    c_pl_hi = hx("#d6c4b4")
    c_iron = hx("#484a58")

    cv = Canvas(16, 48, TRANSPARENT)

    # y=0..7: 8px dark aged oak wall-top end-cap matching edge-oak
    for y in range(8):
        for x in range(16):
            if y in (0, 7) or x in (0, 15):
                c = c_rim
            elif y == 1 or x == 1:
                c = c_oak2 if x < 14 else c_oak0
            elif y == 6 or x == 14:
                c = c_dk
            elif (x in (4, 11) and y in (3, 4)):
                c = c_hi0  # mortise pegs
            else:
                c = c_oak1 if (y % 2 == 0) else c_oak0
            cv.set(x, y, c)

    # y=8..17: Upper carved dark-oak wainscoting end-post panel
    cv.hline(0, 15, 8, c_hi0)
    cv.set(0, 8, c_dk)
    cv.set(15, 8, c_dk)
    cv.hline(0, 15, 9, c_sh)
    for y in range(10, 18):
        for x in range(16):
            if x in (0, 15):
                c = c_dk
            elif x in (1, 2):
                c = c_hi0 if x == 1 else c_oak2
            elif x in (13, 14):
                c = c_oak2 if x == 13 else c_oak0
            elif y == 10 or x == 3:
                c = c_sh
            elif y == 17 or x == 12:
                c = c_hi0
            else:
                c = c_oak2 if ((x + y) % 3 != 0) else c_oak1
            cv.set(x, y, c)

    # y=18..19: Molded oak middle rail
    cv.hline(0, 15, 18, c_hi1)
    cv.set(0, 18, c_dk)
    cv.set(15, 18, c_dk)
    cv.hline(0, 15, 19, c_sh)

    # y=20..29: Recessed dark-oak wainscoting end-post panel
    for y in range(20, 30):
        for x in range(16):
            if x in (0, 15):
                c = c_dk
            elif x in (1, 2):
                c = c_hi0 if x == 1 else c_oak2
            elif x in (13, 14):
                c = c_oak2 if x == 13 else c_oak0
            elif y == 20 or x == 3:
                c = c_sh  # recessed panel inner shadow
            elif y == 29 or x == 12:
                c = c_hi0  # recessed panel bottom/right catchlight
            else:
                c = c_oak1 if ((x + y) % 3 != 0) else c_oak2
            cv.set(x, y, c)

    # y=30..31: Oak baseboard plinth
    cv.hline(0, 15, 30, c_hi0)
    cv.set(0, 30, c_dk)
    cv.set(15, 30, c_dk)
    cv.hline(0, 15, 31, c_rim)

    # y=32..33: Binary contact shadow dots
    for x in range(0, 16, 2):
        cv.set(x, 32, c_dk)

    # y=32..47, x=4..11: Walkable oak threshold strip across the floor (8px wide)
    for y in range(32, 48):
        for x in range(4, 12):
            if x == 4:
                c = c_sh
            elif x == 11:
                c = c_dk
            elif y == 32:
                c = c_rim
            elif y == 33:
                c = c_sh
            elif y == 47:
                c = c_oak0
            elif (x == 6 and y in (35, 44)) or (x == 9 and y in (36, 45)):
                c = c_iron  # iron floor nail heads
            elif x == 5:
                c = c_hi1
            elif x == 8:
                c = c_oak1  # subtle center plank seam
            elif x == 9:
                c = c_hi0
            else:
                c = c_oak2 if ((y + x) % 4 != 0) else c_hi0
            cv.set(x, y, c)

    return cv.im


# ==============================================================================
# GROUP D — 3 Wall-Hung Focal Accents & 4 Grounded 3/4 Stairs
# ==============================================================================

def gen_gothic_window() -> Image.Image:
    """14. wz-v4-in-gothic-window.png (32x32): Pointed gothic stone lancet window + blue/amber tracery."""
    c_lead = hx("#1a1226")
    c_st_dk = hx("#3a3848")
    c_st_sh = hx("#565464")
    c_st_md = hx("#7c7786")
    c_st_lt = hx("#969199")
    c_st_hi = hx("#c4b8ac")

    c_bl_dp = hx("#101a40")
    c_bl_dk = hx("#1c3068")
    c_bl_md = hx("#2c4c90")
    c_bl_lt = hx("#4470b0")
    c_bl_hi = hx("#86b8c8")

    c_am_dk = hx("#a85420")
    c_am_md = hx("#d07a2c")
    c_am_lt = hx("#ecd060")
    c_am_hi = hx("#f8eca0")

    cv = Canvas(32, 32, TRANSPARENT)

    # Pointed gothic arch half-width profile from y=1 (apex) down to y=27
    def half_w(y: int) -> int:
        if y == 1:
            return 2
        if y == 2:
            return 4
        if y == 3:
            return 6
        if y == 4:
            return 7
        if y == 5:
            return 8
        if y == 6:
            return 9
        if y == 7:
            return 10
        if y in (8, 9):
            return 11
        return 12  # x = 4 .. 27 (width 24px)

    # Outer stone surround & inner stained glass area (y=1..27)
    for y in range(1, 28):
        hw = half_w(y)
        xl = 15 - hw + 1
        xr = 16 + hw - 1
        glass_l = xl + 3
        glass_r = xr - 3
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 1:
                c = c_st_dk
            elif x == xl + 1 or (y <= 4 and x < 16 and x <= xl + 2):
                c = c_st_hi if (y % 5 != 0) else c_st_md  # left-lit stone hood-mold & jamb
            elif x == xr - 1:
                c = c_st_sh if (y % 5 != 0) else c_st_dk
            elif x == xl + 2 or x == xr - 2:
                c = c_st_lt if x < 16 else c_st_md
            elif x == glass_l - 1 or x == glass_r + 1:
                c = c_lead
            else:
                # Inside gothic glass cavity
                # Central stone mullion (x=15..16) from y=13..27, Y-tracery split at y=11..12
                if y >= 13 and x in (15, 16):
                    c = c_st_lt if x == 15 else c_st_sh
                elif y == 12 and x in (14, 15, 16, 17):
                    c = c_lead if x in (15, 16) else c_st_md
                elif y == 11 and x in (13, 18):
                    c = c_st_md
                else:
                    # Upper rose medallion (center at 15.5, 8.0, radius ~3.5)
                    dx_r = x - 15.5
                    dy_r = y - 8.0
                    dist2 = dx_r * dx_r + dy_r * dy_r
                    if y <= 12 and 8.5 <= dist2 <= 15.5:
                        c = c_lead
                    elif y <= 12 and dist2 < 8.5:
                        if dist2 < 2.2:
                            c = c_am_hi
                        elif dist2 < 5.0:
                            c = c_am_lt if (x + y) % 2 == 0 else c_am_md
                        else:
                            c = c_bl_lt
                    else:
                        # Twin pointed lancet lights (left center x=10.5, right center x=20.5)
                        lcx = 10.5 if x < 15 else 20.5
                        # Horizontal lead saddle bars at y=17, 22
                        if y in (17, 22):
                            c = c_lead
                        # Warm amber diamond quarries at y=14..16 and y=19..21 and y=24..26
                        elif abs(x - lcx) + abs(y - 15) <= 1.6 or abs(x - lcx) + abs(y - 20) <= 1.6:
                            if abs(x - lcx) <= 0.6 and y in (15, 20):
                                c = c_am_hi
                            else:
                                c = c_am_lt if y in (14, 19) else c_am_md
                        elif (x + y) % 6 == 0:
                            c = c_lead  # diagonal diamond lead came hint
                        else:
                            # Calm deep blue stained glass gradient + diagonal sky glint
                            sheen = (x + y) in (24, 25, 34, 35)
                            if sheen:
                                c = c_bl_hi if (x + y) in (24, 34) else c_bl_lt
                            elif y >= 23:
                                c = c_bl_dp if (x % 2 == 0) else c_bl_dk
                            elif y >= 17:
                                c = c_bl_dk if ((x + y) % 3 == 0) else c_bl_md
                            else:
                                c = c_bl_md if ((x + y) % 2 == 0) else c_bl_lt
            cv.set(x, y, c)

    # Splayed carved stone window sill & corbel brackets (y=28..30, x=3..28)
    cv.hline(3, 28, 28, c_st_hi)
    cv.set(3, 28, c_st_dk)
    cv.set(28, 28, c_st_dk)
    cv.hline(3, 28, 29, c_st_md)
    cv.set(3, 29, c_st_dk)
    cv.set(28, 29, c_st_dk)
    cv.hline(4, 27, 30, c_st_dk)
    # Two carved stone corbels under jambs
    for cx0 in (5, 24):
        cv.hline(cx0, cx0 + 2, 30, c_st_sh)
        cv.hline(cx0, cx0 + 2, 31, c_st_dk)

    return cv.im


def gen_portrait_cluster() -> Image.Image:
    """15. wz-v4-in-portrait-cluster.png (48x32): Asymmetric gallery of 3 distinct wizard paintings."""
    c_out = hx("#140c14")
    # Ornate gold frame ramp
    g_dk = hx("#7a5420")
    g_md = hx("#aa8024")
    g_lt = hx("#d4ac38")
    g_hi = hx("#f8eca0")
    # Dark walnut frame ramp
    w_dk = hx("#22141c")
    w_md = hx("#462a28")
    w_lt = hx("#7e5536")
    w_hi = hx("#b88c5c")
    # Antique bronze/mahogany frame ramp
    b_dk = hx("#3d1f30")
    b_md = hx("#77423a")
    b_lt = hx("#b47a4c")
    b_hi = hx("#e8c890")

    cv = Canvas(48, 32, TRANSPARENT)

    # ------------------------------------------------------------------
    # Painting 1 (Left, tall baroque gilded wizard portrait: x=2..19, y=2..29)
    # ------------------------------------------------------------------
    x0, y0, pw, ph = 2, 2, 18, 28
    cv.fill_rect(x0, y0, pw, ph, c_out)
    # Outer ornate gold molding + corner ear scrolls
    for dy in range(ph):
        for dx in range(pw):
            px, py = x0 + dx, y0 + dy
            if dx in (0, pw - 1) or dy in (0, ph - 1):
                # Corner scrollwork bosses stick out visually with bright gold
                if (dx in (0, 1, pw - 2, pw - 1)) and (dy in (0, 1, ph - 2, ph - 1)):
                    cv.set(px, py, g_hi if (dx + dy) < 4 else g_md)
                else:
                    cv.set(px, py, c_out)
            elif dx == 1 or dy == 1:
                cv.set(px, py, g_hi if (dx + dy) % 3 != 0 else g_lt)
            elif dx == pw - 2 or dy == ph - 2:
                cv.set(px, py, g_dk)
            elif dx == 2 or dy == 2 or dx == pw - 3 or dy == ph - 3:
                cv.set(px, py, g_md if (dx == 2 or dy == 2) else c_out)

    # Canvas interior of Painting 1: x=5..16 (12px), y=5..26 (22px)
    bg1_dk = hx("#1a1226")
    bg1_md = hx("#2b203f")
    robe_dk = hx("#641a30")
    robe_md = hx("#8e2a30")
    robe_hi = hx("#b84434")
    skin_hi = hx("#f6ead8")
    skin_md = hx("#d6c4b4")
    beard_hi = hx("#dde2e8")
    beard_md = hx("#a4acbe")
    hat_dk = hx("#181c4c")
    hat_md = hx("#262e6c")

    for py in range(y0 + 3, y0 + ph - 3):
        for px in range(x0 + 3, x0 + pw - 3):
            cv.set(px, py, bg1_md if ((px + py) % 4 == 0 and py < 16) else bg1_dk)

    # Pointed wizard hat (y=6..11)
    cv.hline(10, 11, 6, hat_md)
    cv.hline(9, 12, 7, hat_md)
    cv.hline(9, 12, 8, hat_dk)
    cv.hline(7, 14, 9, hat_md)
    cv.hline(6, 15, 10, hat_dk)
    cv.hline(9, 12, 9, g_lt)  # gold hatband buckle

    # Head & long silver beard (y=11..19)
    cv.fill_rect(9, 11, 4, 3, skin_hi)
    cv.set(12, 12, skin_md)
    cv.set(9, 12, bg1_dk)  # gaze
    cv.set(11, 12, bg1_dk)
    cv.hline(8, 13, 14, beard_hi)
    cv.hline(8, 13, 15, beard_hi)
    cv.hline(9, 12, 16, beard_md)
    cv.hline(9, 12, 17, beard_hi)
    cv.hline(10, 11, 18, beard_md)

    # Crimson velvet robes & gold clasp + wand hand (y=15..26)
    for ry in range(15, 27):
        half = min(5, 2 + (ry - 15) // 2)
        for rx in range(11 - half, 11 + half):
            if 5 <= rx <= 16:
                if cv.get(rx, ry) in (beard_hi, beard_md):
                    continue
                c = robe_hi if rx < 10 else (robe_md if rx < 13 else robe_dk)
                cv.set(rx, ry, c)
    cv.set(10, 19, g_hi)
    cv.set(11, 21, g_lt)
    cv.set(14, 22, skin_md)  # hand holding wand
    cv.vline(14, 17, 21, w_hi)

    # ------------------------------------------------------------------
    # Painting 2 (Upper-Right, wide carved walnut Highland landscape: x=22..45, y=1..14)
    # ------------------------------------------------------------------
    lx0, ly0, lw, lh = 22, 1, 24, 14
    cv.fill_rect(lx0, ly0, lw, lh, w_dk)
    cv.stroke_rect(lx0 + 1, ly0 + 1, lw - 2, lh - 2, w_lt)
    cv.hline(lx0 + 1, lx0 + lw - 2, ly0 + 1, w_hi)
    cv.vline(lx0 + 1, ly0 + 1, ly0 + lh - 2, w_hi)
    cv.stroke_rect(lx0 + 2, ly0 + 2, lw - 4, lh - 4, w_md)

    # Landscape canvas: x=25..42 (18px), y=4..11 (8px)
    sky_dk = hx("#181c4c")
    sky_md = hx("#262e6c")
    moon_c = hx("#faf3dc")
    mtn_dk = hx("#2a2c4a")
    mtn_md = hx("#3b4263")
    hill_dk = hx("#204c2c")
    hill_lt = hx("#3d6a5a")
    loch_dk = hx("#1e2440")
    loch_lt = hx("#5490a8")

    for py in range(4, 12):
        for px in range(25, 43):
            if py <= 6:
                c = sky_dk if py == 4 else sky_md
            elif py <= 8:
                c = mtn_md if ((px + py) % 5 == 0) else mtn_dk
            elif py == 9:
                c = hill_lt if (px < 33) else hill_dk
            else:
                c = loch_lt if (37 <= px <= 40 and py == 10) else loch_dk
            cv.set(px, py, c)
    # Crescent moon & stars + silhouetted castle spires on left crag
    cv.fill_rect(38, 4, 2, 2, moon_c)
    cv.set(27, 4, moon_c)
    cv.set(33, 5, g_hi)
    # Castle silhouette on crag (x=28..32, y=5..8)
    cv.vline(29, 4, 8, c_out)
    cv.vline(30, 5, 8, c_out)
    cv.vline(32, 5, 8, c_out)
    cv.set(29, 6, g_hi)  # tiny warm lit tower window

    # ------------------------------------------------------------------
    # Painting 3 (Lower-Right, offset arched antique-bronze scholar portrait: x=25..42, y=16..30)
    # ------------------------------------------------------------------
    sx0, sy0, sw, sh = 25, 16, 18, 15
    for dy in range(sh):
        for dx in range(sw):
            # Chamfered arched top corners (cut 2px at dy=0, 1px at dy=1)
            if dy == 0 and dx in (0, 1, sw - 2, sw - 1):
                continue
            if dy == 1 and dx in (0, sw - 1):
                continue
            px, py = sx0 + dx, sy0 + dy
            is_edge = (
                dy == 0
                or dy == sh - 1
                or dx == 0
                or dx == sw - 1
                or (dy == 1 and dx in (1, sw - 2))
                or (dy == 2 and dx in (0, sw - 1))
            )
            if is_edge:
                cv.set(px, py, b_dk)
            elif dy == 1 or dx == 1 or (dy == 2 and dx in (2, sw - 3)):
                cv.set(px, py, b_hi if (dx + dy < 16) else b_lt)
            elif dy == sh - 2 or dx == sw - 2:
                cv.set(px, py, b_md)
            else:
                # Warm ochre/umber studio backdrop + emerald-robed scholar holding open tome
                bg3 = hx("#3c3020") if ((px + py) % 3) else hx("#4a3020")
                cv.set(px, py, bg3)

    # Painterly 3/4 scholar bust inside x=28..39, y=19..28
    em_dk = hx("#164838")
    em_md = hx("#247048")
    em_hi = hx("#3c9858")
    cap_c = hx("#22141c")
    # Velvet scholar beret/cap (y=19..20)
    cv.hline(31, 36, 19, cap_c)
    cv.hline(32, 35, 20, cap_c)
    # Warm 3/4 face & collar (y=21..23)
    cv.hline(32, 35, 21, skin_hi)
    cv.set(35, 21, skin_md)
    cv.hline(32, 35, 22, skin_hi)
    cv.set(33, 21, b_dk)  # subtle 1px eye
    cv.set(35, 22, skin_md)
    cv.hline(33, 34, 23, beard_hi)  # crisp white scholar collar
    # Sloped emerald robes (y=24..28)
    for ry, (rx0, rx1) in ((24, (31, 36)), (25, (30, 37)), (26, (29, 38)), (27, (29, 38)), (28, (29, 38))):
        for rx in range(rx0, rx1 + 1):
            cv.set(rx, ry, em_hi if rx <= 32 else (em_md if rx <= 35 else em_dk))
    # Illuminated parchment tome & hand (x=32..36, y=26..27)
    cv.fill_rect(32, 26, 4, 2, g_hi)
    cv.set(34, 26, b_md)
    cv.set(31, 26, skin_md)

    return cv.im


def gen_wall_sconce_pair() -> Image.Image:
    """16. wz-v4-in-wall-sconce-pair.png (32x32): Pair of wrought-iron sconces + amber/emerald flames."""
    ir_out = hx("#14121f")
    ir_dk = hx("#30303f")
    ir_md = hx("#484a58")
    ir_lt = hx("#646874")
    ir_hi = hx("#848a92")

    wd_dk = hx("#331e22")
    wd_lt = hx("#7e5536")

    fl_core = hx("#f8eca0")
    fl_yl = hx("#ecd060")
    fl_am = hx("#e8a448")
    fl_or = hx("#d07a2c")
    fl_dp = hx("#a85420")

    em_hi = hx("#a0dca0")
    em_md = hx("#68bc74")
    em_dk = hx("#247048")
    em_tl = hx("#20706c")

    cv = Canvas(32, 32, TRANSPARENT)

    def draw_sconce(cx: int, variant: int) -> None:
        # Hammered wrought-iron shield backplate on wall (x=cx-2..cx+2, y=13..24)
        for dy, hw in enumerate((1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 0)):
            py = 13 + dy
            for dx in range(-hw, hw + 1):
                px = cx + dx
                if abs(dx) == hw or dy in (0, 11):
                    c = ir_out
                elif dx == -hw + 1 and dy in (2, 8):
                    c = ir_hi  # iron rivet heads
                elif dx < 0:
                    c = ir_lt
                else:
                    c = ir_dk
                cv.set(px, py, c)

        # Curled iron bracket arm & flared cresset basket (y=13..18)
        cv.hline(cx - 4, cx + 4, 14, ir_out)
        cv.hline(cx - 3, cx + 3, 14, ir_lt)
        cv.set(cx - 4, 13, ir_md)
        cv.set(cx + 4, 13, ir_dk)
        cv.hline(cx - 3, cx + 3, 15, ir_md)
        cv.set(cx - 3, 15, ir_hi)
        cv.set(cx + 3, 15, ir_out)
        cv.hline(cx - 2, cx + 2, 16, ir_dk)
        # Curled scroll struts left/right
        cv.set(cx - 4, 16, ir_md)
        cv.set(cx - 3, 17, ir_dk)
        cv.set(cx + 4, 16, ir_out)
        cv.set(cx + 3, 17, ir_out)

        # Pitch-wood torch shaft & iron bottom ring finial (y=17..27)
        for ty in range(17, 26):
            cv.set(cx - 1, ty, wd_lt if ty % 3 != 0 else wd_dk)
            cv.set(cx, ty, wd_dk)
            cv.set(cx + 1, ty, ir_out)
        cv.hline(cx - 1, cx + 1, 26, ir_lt)
        cv.set(cx, 27, ir_out)

        # Flickering warm amber + emerald-kissed flame (y=4..13, binary alpha!)
        if variant == 0:
            flame_rows = [
                (4, [(0, em_hi)]),
                (5, [(-1, em_md), (0, em_hi)]),
                (6, [(-1, em_tl), (0, fl_yl), (1, em_md)]),
                (7, [(-2, em_dk), (-1, fl_am), (0, fl_core), (1, fl_yl)]),
                (8, [(-2, fl_dp), (-1, fl_yl), (0, fl_core), (1, fl_am), (2, em_tl)]),
                (9, [(-3, em_dk), (-2, fl_or), (-1, fl_core), (0, fl_core), (1, fl_yl), (2, fl_or)]),
                (10, [(-3, fl_dp), (-2, fl_am), (-1, fl_core), (0, fl_core), (1, fl_am), (2, fl_dp)]),
                (11, [(-2, fl_or), (-1, fl_yl), (0, fl_core), (1, fl_yl), (2, fl_or)]),
                (12, [(-2, fl_dp), (-1, fl_am), (0, fl_yl), (1, fl_or), (2, fl_dp)]),
                (13, [(-1, fl_dp), (0, fl_or), (1, fl_dp)]),
            ]
        else:
            flame_rows = [
                (4, [(1, em_hi)]),
                (5, [(0, em_hi), (1, em_md)]),
                (6, [(-1, em_md), (0, fl_yl), (1, em_tl)]),
                (7, [(-1, fl_yl), (0, fl_core), (1, fl_am), (2, em_dk)]),
                (8, [(-2, em_tl), (-1, fl_am), (0, fl_core), (1, fl_yl), (2, fl_dp)]),
                (9, [(-2, fl_or), (-1, fl_yl), (0, fl_core), (1, fl_core), (2, fl_or), (3, em_dk)]),
                (10, [(-2, fl_dp), (-1, fl_am), (0, fl_core), (1, fl_core), (2, fl_am), (3, fl_dp)]),
                (11, [(-2, fl_or), (-1, fl_yl), (0, fl_core), (1, fl_yl), (2, fl_or)]),
                (12, [(-2, fl_dp), (-1, fl_or), (0, fl_yl), (1, fl_am), (2, fl_dp)]),
                (13, [(-1, fl_dp), (0, fl_or), (1, fl_dp)]),
            ]
        for fy, pts in flame_rows:
            for dx, col in pts:
                cv.set(cx + dx, fy, col)

    draw_sconce(7, 0)
    draw_sconce(24, 1)
    return cv.im


def gen_stair_stone_up() -> Image.Image:
    """17. wz-v4-stair-stone-up.png (32x48): Crisp 3/4 stone staircase ascending north."""
    c_void = hx("#1a1226")
    c_dk = hx("#2a2838")
    c_sh = hx("#434151")
    c_rs = hx("#565464")
    c_st0 = hx("#6f6a7c")
    c_st1 = hx("#85808d")
    c_st2 = hx("#969199")
    c_hi0 = hx("#a09ba1")
    c_hi1 = hx("#c4b8ac")

    cv = Canvas(32, 48, c_void)

    # Top upper-corridor header molding (y=0..2) & deep shadowed upper landing (y=3..7)
    cv.hline(0, 31, 0, c_dk)
    cv.hline(0, 31, 1, c_st2)
    cv.hline(0, 31, 2, c_sh)
    for y in range(3, 8):
        for x in range(5, 27):
            cv.set(x, y, c_void if y <= 5 else c_dk)

    # 8 ascending stone steps across x=5..26, y=8..47 (each step = 3px top tread + 2px front riser)
    joints_per_step = [
        (11, 20),
        (9, 17, 23),
        (13, 21),
        (8, 16, 22),
        (12, 19),
        (9, 17, 23),
        (11, 20),
        (10, 18, 23),
    ]
    for s_idx in range(8):
        sy = 8 + s_idx * 5
        j_cols = joints_per_step[s_idx]
        # Progressively slightly brighter on foreground steps
        nose_c = c_hi0 if s_idx < 2 else c_hi1
        tread_c = c_st1 if s_idx < 2 else (c_st2 if s_idx < 5 else c_hi0)
        back_c = c_st0 if s_idx >= 3 else c_rs
        riser_top = c_rs if s_idx >= 2 else c_sh
        riser_bot = c_sh if s_idx >= 2 else c_dk

        for x in range(5, 27):
            side_sh = x in (5, 26)
            is_j = x in j_cols
            # Row +0: back of tread tucked under riser above
            cv.set(x, sy, c_sh if (side_sh or is_j) else back_c)
            # Row +1: mid tread surface
            cv.set(x, sy + 1, c_rs if side_sh else (c_st0 if is_j else tread_c))
            # Row +2: crisp sunlit front nose of stone tread
            cv.set(x, sy + 2, c_st0 if side_sh else (c_st1 if is_j else nose_c))
            # Row +3: vertical riser upper
            cv.set(x, sy + 3, c_dk if side_sh else (c_sh if is_j else riser_top))
            # Row +4: vertical riser base / shadow crease
            cv.set(x, sy + 4, c_void if (s_idx == 7 and y == 47) else (c_dk if is_j else riser_bot))
        if s_idx == 7:
            cv.hline(5, 26, 47, c_dk)

    # Carved stone side balustrades (left x=0..4, right x=27..31) + bottom newel piers (y=34..47)
    for y in range(0, 48):
        step_notch = (y % 8) == 0
        # Left balustrade (x=0..4)
        for dx in range(5):
            if y >= 34:
                # Carved gothic newel post at foot of stairs
                if y == 34:
                    c = c_dk if dx in (0, 4) else c_hi1
                elif y == 35:
                    c = c_hi1 if dx in (1, 2, 3) else c_st1
                elif y == 36:
                    c = c_sh
                elif y == 47:
                    c = c_void
                elif dx == 0:
                    c = c_dk
                elif dx == 4:
                    c = c_dk
                elif dx == 1:
                    c = c_hi1 if y < 45 else c_hi0
                elif dx == 2 and 39 <= y <= 43:
                    c = c_rs  # carved recessed gothic panel on newel post
                else:
                    c = c_st2 if dx == 2 else c_st0
            else:
                if dx == 0:
                    c = c_dk
                elif dx == 4:
                    c = c_dk
                elif step_notch:
                    c = c_rs
                elif dx == 1:
                    c = c_hi1
                elif dx == 2:
                    c = c_st2
                else:
                    c = c_st0
            cv.set(dx, y, c)

        # Right balustrade (x=27..31)
        for dx in range(5):
            px = 27 + dx
            if y >= 34:
                if y == 34:
                    c = c_dk if dx in (0, 4) else c_hi1
                elif y == 35:
                    c = c_hi1 if dx in (1, 2, 3) else c_st1
                elif y == 36:
                    c = c_sh
                elif y == 47:
                    c = c_void
                elif dx in (0, 4):
                    c = c_dk
                elif dx == 1:
                    c = c_hi0
                elif dx == 2 and 39 <= y <= 43:
                    c = c_rs
                else:
                    c = c_st1 if dx == 2 else c_sh
            else:
                if dx in (0, 4):
                    c = c_dk
                elif step_notch:
                    c = c_rs
                elif dx == 1:
                    c = c_hi0
                elif dx == 2:
                    c = c_st1
                else:
                    c = c_rs
            cv.set(px, y, c)

    return cv.im


def gen_stair_stone_down() -> Image.Image:
    """18. wz-v4-stair-stone-down.png (32x32): 3/4 stone stairwell opening descending into shadow."""
    c_void = hx("#1a1226")
    c_pit = hx("#201e30")
    c_dk = hx("#2a2838")
    c_sh = hx("#434151")
    c_rs = hx("#565464")
    c_st0 = hx("#6f6a7c")
    c_st1 = hx("#85808d")
    c_st2 = hx("#969199")
    c_hi0 = hx("#a09ba1")
    c_hi1 = hx("#c4b8ac")
    c_gl0 = hx("#d07a2c")
    c_gl1 = hx("#f8eca0")

    cv = Canvas(32, 32, TRANSPARENT)

    # Fill stairwell footprint x=1..30, y=0..31 with deep stairwell void
    cv.fill_rect(1, 0, 30, 32, c_void)

    # North parapet top cap (x=1..30, y=0..4) + inner north wall drop into pit (x=6..25, y=5..9)
    for y in range(0, 5):
        for x in range(1, 31):
            joint = x in (8, 16, 23)
            if y == 0 or x in (1, 30):
                c = c_dk
            elif y == 4:
                c = c_dk
            elif joint:
                c = c_rs
            elif y == 1:
                c = c_hi1
            elif y == 2:
                c = c_st2
            else:
                c = c_st0
            cv.set(x, y, c)

    # Inner vertical north headwall inside the pit (y=5..10)
    for y in range(5, 11):
        for x in range(6, 26):
            if y <= 6:
                c = c_sh if (x % 6 != 0) else c_dk
            elif y <= 8:
                c = c_dk if (x % 6 != 3) else c_pit
            else:
                c = c_void
            cv.set(x, y, c)

    # Tiny warm iron sconce lantern on inner right stairwell wall (x=23..25, y=8..11)
    cv.set(24, 8, c_st0)
    cv.set(23, 9, c_gl0)
    cv.set(24, 9, c_gl1)
    cv.set(23, 10, c_dk)
    cv.set(24, 10, c_gl0)

    # 5 visible stone steps descending from South (y=28..31, flush bright) northward into shadow (y=11..27)
    # Going north (smaller y) = deeper down = darker & slightly inset by inner wall perspective!
    steps = [
        # (y_top, h, x_left, x_right, nose_c, body_c, shadow_c)
        (12, 3, 8, 23, c_sh, c_dk, c_pit),
        (15, 3, 7, 24, c_rs, c_sh, c_dk),
        (18, 3, 7, 24, c_st0, c_rs, c_sh),
        (21, 4, 6, 25, c_st2, c_st1, c_rs),
        (25, 3, 6, 25, c_hi0, c_st2, c_st0),
        (28, 4, 6, 25, c_hi1, c_hi0, c_st1),  # South entry threshold flush with room floor
    ]
    for sy, sh_h, xl, xr, nose_c, body_c, sh_c in steps:
        for dy in range(sh_h):
            yp = sy + dy
            for x in range(xl, xr + 1):
                joint = x in (12, 19)
                if dy == 0:
                    c = body_c if joint else nose_c
                elif dy == sh_h - 1:
                    c = c_dk if (yp == 31) else sh_c
                else:
                    c = sh_c if joint else body_c
                cv.set(x, yp, c)

    # West (x=1..5) and East (x=26..30) stone parapet side walls + mitered corner posts at NW/NE/SW/SE
    for y in range(0, 32):
        joint = y in (8, 15, 22)
        is_post = y <= 4 or y >= 27
        # West parapet (x=1..5)
        for dx in range(5):
            px = 1 + dx
            if y in (0, 31) or dx in (0, 4):
                c = c_dk
            elif is_post and y in (4, 27):
                c = c_rs
            elif joint and not is_post:
                c = c_rs
            elif dx == 1 or (is_post and y in (1, 28)):
                c = c_hi1
            elif dx == 2:
                c = c_st2
            else:
                c = c_st0
            cv.set(px, y, c)

        # East parapet (x=26..30)
        for dx in range(5):
            px = 26 + dx
            if y in (0, 31) or dx in (0, 4):
                c = c_dk
            elif is_post and y in (4, 27):
                c = c_rs
            elif joint and not is_post:
                c = c_rs
            elif dx == 1 or (is_post and y in (1, 28)):
                c = c_hi0
            elif dx == 2:
                c = c_st1
            else:
                c = c_rs
            cv.set(px, y, c)

    return cv.im


def gen_stair_oak_up() -> Image.Image:
    """19. wz-v4-stair-oak-up.png (32x48): Crisp 3/4 warm oak staircase ascending north."""
    c_void = hx("#140c14")
    c_dk = hx("#22141c")
    c_sh = hx("#331e22")
    c_ok0 = hx("#462a28")
    c_ok1 = hx("#5c3a30")
    c_ok2 = hx("#7e5536")
    c_ok3 = hx("#9b6f44")
    c_hi0 = hx("#b88c5c")
    c_hi1 = hx("#dcb070")
    c_brass = hx("#d4ac38")

    cv = Canvas(32, 48, c_void)

    # Top carved oak header beam (y=0..2) & dark upper landing passage (y=3..7)
    cv.hline(0, 31, 0, c_dk)
    cv.hline(0, 31, 1, c_ok3)
    cv.hline(0, 31, 2, c_sh)
    for y in range(3, 8):
        for x in range(5, 27):
            cv.set(x, y, c_void if y <= 5 else c_dk)

    # 8 warm oak steps across x=5..26, y=8..47 (3px polished oak tread + 2px darkwood riser)
    for s_idx in range(8):
        sy = 8 + s_idx * 5
        nose_c = c_hi0 if s_idx < 3 else c_hi1
        tread_c = c_ok2 if s_idx < 2 else (c_ok3 if s_idx < 6 else c_hi0)
        back_c = c_ok1 if s_idx >= 3 else c_ok0
        riser_top = c_ok0 if s_idx >= 2 else c_sh
        riser_bot = c_sh if s_idx >= 2 else c_dk

        for x in range(5, 27):
            side_sh = x in (5, 26)
            plank_seam = x == (15 if s_idx % 2 == 0 else 17)
            brass_pin = x in (7, 24)
            # Row +0: back of tread + subtle brass stair-rod glint
            cv.set(x, sy, c_brass if (brass_pin and s_idx >= 2) else (c_sh if side_sh else back_c))
            # Row +1: warm oak tread surface
            cv.set(x, sy + 1, c_ok0 if side_sh else (c_ok1 if plank_seam else tread_c))
            # Row +2: rounded oak nosing highlight
            cv.set(x, sy + 2, c_ok1 if side_sh else (c_ok2 if plank_seam else nose_c))
            # Row +3: recessed dark-oak riser upper
            cv.set(x, sy + 3, c_dk if side_sh else riser_top)
            # Row +4: riser base shadow
            cv.set(x, sy + 4, c_dk if s_idx == 7 else riser_bot)
        if s_idx == 7:
            cv.hline(5, 26, 47, c_dk)

    # Turned oak newel posts (top y=0..8, bottom y=33..47) & handrail + balusters (y=9..32)
    for y in range(0, 48):
        # Left oak handrail & newel assembly (x=0..4)
        for dx in range(5):
            if y >= 33:
                # Turned acorn-finial newel post at foot
                if y in (33, 34):
                    c = c_void if dx in (0, 4) else (c_hi1 if dx == 1 else c_ok3)  # acorn finial ball
                elif y == 35:
                    c = c_dk if dx in (0, 4) else c_sh  # turned neck ring
                elif y == 36:
                    c = c_dk if dx in (0, 4) else c_hi1  # post cap collar
                elif y == 47:
                    c = c_void
                elif dx in (0, 4):
                    c = c_dk
                elif dx == 1:
                    c = c_hi0
                elif dx == 2 and 39 <= y <= 43:
                    c = c_ok1  # carved recessed flute
                else:
                    c = c_ok3 if dx == 2 else c_ok1
            elif y <= 7:
                # Upper newel post
                if dx in (0, 4) or y in (0, 7):
                    c = c_dk
                elif dx == 1:
                    c = c_hi0
                else:
                    c = c_ok2
            else:
                # Sloped handrail cap + turned spindle hints every 4px
                spindle_gap = (y % 4 == 2) and dx in (2, 3)
                if dx in (0, 4):
                    c = c_dk
                elif dx == 1:
                    c = c_hi1 if (y % 4 != 0) else c_hi0  # polished oak handrail top
                elif spindle_gap:
                    c = c_sh
                elif dx == 2:
                    c = c_ok3
                else:
                    c = c_ok1
            cv.set(dx, y, c)

        # Right oak handrail & newel assembly (x=27..31)
        for dx in range(5):
            px = 27 + dx
            if y >= 33:
                if y in (33, 34):
                    c = c_void if dx in (0, 4) else (c_hi0 if dx == 1 else c_ok2)
                elif y == 35:
                    c = c_dk if dx in (0, 4) else c_sh
                elif y == 36:
                    c = c_dk if dx in (0, 4) else c_hi0
                elif y == 47:
                    c = c_void
                elif dx in (0, 4):
                    c = c_dk
                elif dx == 1:
                    c = c_ok3
                elif dx == 2 and 39 <= y <= 43:
                    c = c_ok0
                else:
                    c = c_ok2 if dx == 2 else c_ok0
            elif y <= 7:
                if dx in (0, 4) or y in (0, 7):
                    c = c_dk
                elif dx == 1:
                    c = c_ok3
                else:
                    c = c_ok1
            else:
                spindle_gap = (y % 4 == 2) and dx in (2, 3)
                if dx in (0, 4):
                    c = c_dk
                elif dx == 1:
                    c = c_hi0
                elif spindle_gap:
                    c = c_sh
                elif dx == 2:
                    c = c_ok2
                else:
                    c = c_ok0
            cv.set(px, y, c)

    return cv.im


def gen_stair_oak_down() -> Image.Image:
    """20. wz-v4-stair-oak-down.png (32x32): 3/4 warm oak stairwell opening descending into cellar."""
    c_void = hx("#140c14")
    c_pit = hx("#1a1226")
    c_dk = hx("#22141c")
    c_sh = hx("#331e22")
    c_ok0 = hx("#462a28")
    c_ok1 = hx("#5c3a30")
    c_ok2 = hx("#7e5536")
    c_ok3 = hx("#9b6f44")
    c_hi0 = hx("#b88c5c")
    c_hi1 = hx("#dcb070")

    cv = Canvas(32, 32, TRANSPARENT)

    # Cellar stairwell interior void (x=1..30, y=0..31)
    cv.fill_rect(1, 0, 30, 32, c_void)

    # North oak balustrade (x=6..25, y=0..5: top handrail + turned spindles + floor curb)
    cv.hline(6, 25, 0, c_dk)
    cv.hline(6, 25, 1, c_hi1)  # polished oak north handrail
    for x in range(6, 26):
        is_spindle = (x % 3) != 0
        cv.set(x, 2, c_ok3 if is_spindle else c_void)
        cv.set(x, 3, c_ok1 if is_spindle else c_void)
    cv.hline(6, 25, 4, c_hi0)  # floor-level oak curb header
    cv.hline(6, 25, 5, c_sh)

    # Inner cellar timber headwall dropping into darkness (y=6..10)
    for y in range(6, 11):
        for x in range(6, 26):
            if y <= 7:
                c = c_ok0 if (x % 5 != 0) else c_dk
            elif y <= 9:
                c = c_dk if (x % 5 != 2) else c_pit
            else:
                c = c_void
            cv.set(x, y, c)

    # 5 warm oak steps descending from South threshold (y=28..31) northward into cellar shadow (y=12..27)
    steps = [
        (12, 3, 8, 23, c_ok0, c_sh, c_dk),
        (15, 3, 7, 24, c_ok1, c_ok0, c_sh),
        (18, 3, 7, 24, c_ok2, c_ok1, c_ok0),
        (21, 4, 6, 25, c_ok3, c_ok2, c_ok1),
        (25, 3, 6, 25, c_hi0, c_ok3, c_ok1),
        (28, 4, 6, 25, c_hi1, c_hi0, c_ok2),  # South flush oak floor nosing
    ]
    for sy, sh_h, xl, xr, nose_c, body_c, sh_c in steps:
        for dy in range(sh_h):
            yp = sy + dy
            for x in range(xl, xr + 1):
                seam = x == 16
                if dy == 0:
                    c = body_c if seam else nose_c
                elif dy == sh_h - 1:
                    c = c_dk if yp == 31 else sh_c
                else:
                    c = sh_c if seam else body_c
                cv.set(x, yp, c)

    # West (x=1..5) and East (x=26..30) oak balustrade rails + 4 turned corner newel posts
    for y in range(0, 32):
        is_post = y <= 5 or y >= 26
        spindle_gap = (not is_post) and (y % 3 == 1)
        # West oak rail & posts (x=1..5)
        for dx in range(5):
            px = 1 + dx
            if y in (0, 31) or dx in (0, 4):
                c = c_dk
            elif is_post and y in (5, 26):
                c = c_sh
            elif is_post and y in (1, 27) and dx in (1, 2, 3):
                c = c_hi1  # turned newel finial cap
            elif dx == 1:
                c = c_hi1 if not spindle_gap else c_hi0
            elif spindle_gap and dx in (2, 3):
                c = c_sh
            elif dx == 2:
                c = c_ok3
            else:
                c = c_ok1
            cv.set(px, y, c)

        # East oak rail & posts (x=26..30)
        for dx in range(5):
            px = 26 + dx
            if y in (0, 31) or dx in (0, 4):
                c = c_dk
            elif is_post and y in (5, 26):
                c = c_sh
            elif is_post and y in (1, 27) and dx in (1, 2, 3):
                c = c_hi0
            elif dx == 1:
                c = c_hi0
            elif spindle_gap and dx in (2, 3):
                c = c_sh
            elif dx == 2:
                c = c_ok2
            else:
                c = c_ok0
            cv.set(px, y, c)

    return cv.im


def build_doors_props_stairs() -> list[tuple[str, tuple[int, int], str]]:
    items = [
        ("door-gothic-arch.png", (16, 48), "door", gen_door_gothic_arch()),
        ("door-oak-frame.png", (16, 48), "door", gen_door_oak_frame()),
        ("sidedoor-stone.png", (16, 48), "sidedoor", gen_sidedoor_stone()),
        ("sidedoor-oak.png", (16, 48), "sidedoor", gen_sidedoor_oak()),
        ("wz-v4-in-gothic-window.png", (32, 32), "hang", gen_gothic_window()),
        ("wz-v4-in-portrait-cluster.png", (48, 32), "hang", gen_portrait_cluster()),
        ("wz-v4-in-wall-sconce-pair.png", (32, 32), "hang", gen_wall_sconce_pair()),
        ("wz-v4-stair-stone-up.png", (32, 48), "stair", gen_stair_stone_up()),
        ("wz-v4-stair-stone-down.png", (32, 32), "stair", gen_stair_stone_down()),
        ("wz-v4-stair-oak-up.png", (32, 48), "stair", gen_stair_oak_up()),
        ("wz-v4-stair-oak-down.png", (32, 32), "stair", gen_stair_oak_down()),
    ]
    out: list[tuple[str, tuple[int, int], str]] = []
    for fname, sz, grp, im in items:
        save_png(im, fname)
        out.append((fname, sz, grp))
    return out
