#!/usr/bin/env python3
"""Worker W14 — Pack H (『괴물 사냥꾼 연대기』 Battlefield Grave, Barricade, Pyre, tavern_cards Table & norse_isles Longship).

Produces 5 locked-palette (`fable-city.json`, `pv=0, av=0, #000000=0`) 3/4 pixel-art kits:
1. `bd-v4-battlefield-swords`     (2x2 = 32x32, 8f, land)
2. `bd-v4-siege-barricade`        (3x2 = 48x32, 1f, land)
3. `bd-v4-pyre-stakes`            (2x3 = 32x48, 8f, land)
4. `bd-v4-tavern-card-table`     (2x2 = 32x32, 8f, land, ZERO text)
5. `bd-v4-norse-longship-prow` (4x2 = 64x32, 8f, water — NO dark land shadow!)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    Color,
    draw_flame,
    draw_ground_shadow,
    draw_sparkle,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# 1. bd-v4-battlefield-swords (2x2 = 32x32px, 8 frames, land)
# ==============================================================================


def _draw_battlefield_cairn_base() -> Canvas:
    """Static base for mireland/White Orchard battlefield cairn: churned mud, cairn stones,
    splintered quartered roundshield, fallen dented steel kettle-helm, broken arrows,
    planted steel greatsword, and upright ash spear shaft.
    """
    cv = Canvas(32, 32)

    # Grounded 2-step contact shadows beneath mound, shield & fallen kettle-helm
    draw_ground_shadow(cv, 15.0, 25.5, 13.0, 5.0, outer=rc("pavement", 1), inner=rc("soil", 0))
    draw_ground_shadow(cv, 22.0, 27.0, 6.5, 3.0, outer=rc("pavement", 1), inner=rc("soil", 0))

    # Churned mireland earth & mud mound (x=2..28, y=19..29)
    for y in range(19, 30):
        for x in range(2, 29):
            dx = (x - 14.5) / 13.0
            dy = (y - 24.8) / 5.2
            d = dx * dx + dy * dy
            h = hash2d(x, y, 401)
            jitter = ((h % 7) - 3) * 0.045
            if d + jitter > 0.96:
                continue
            if d + jitter > 0.80:
                cv.px(x, y, rc("soil", 0 if y >= 25 else 1))
                continue
            # Top-left lit clods vs damp mud ruts
            light = -(x - 14.0) * 0.09 - (y - 24.0) * 0.22
            idx = 3 + int(round(light))
            if (h & 7) == 0:
                idx += 1
            elif (h & 5) == 0:
                idx -= 1
            cv.px(x, y, rc("soil", max(1, min(4, idx))))

    # Cairn fieldstones piled around sword & spear roots
    cairn_stones = [
        (7, 23, 3.2, 2.1, "flagstone", 3),
        (12, 21, 3.5, 2.3, "stone", 3),
        (16, 20, 3.4, 2.2, "flagstone", 4),
        (20, 22, 3.2, 2.0, "stone", 3),
        (15, 24, 3.8, 2.3, "flagstone", 3),
        (9, 26, 3.0, 1.8, "flagstone", 2),
        (13, 27, 3.2, 1.8, "stone", 2),
        (18, 26, 2.8, 1.7, "flagstone", 2),
    ]
    for sx, sy, rx, ry, ramp, base_i in cairn_stones:
        for y in range(int(sy - ry - 1), int(sy + ry + 2)):
            for x in range(int(sx - rx - 1), int(sx + rx + 2)):
                nd = ((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2
                if nd > 1.0:
                    continue
                if nd > 0.72:
                    cv.px(x, y, rc(ramp, 0 if (x > sx or y > sy) else 1))
                else:
                    li = base_i + (1 if (x <= sx and y <= sy) else (-1 if y > sy else 0))
                    cv.px(x, y, rc(ramp, max(1, min(5, li))))

    # Sparse dry battlefield grass & moss tufts around base
    for gx, gy, ci in [
        (4, 24, 3), (5, 23, 4), (5, 25, 2),
        (26, 23, 3), (27, 22, 4),
        (7, 28, 2), (8, 27, 3),
        (16, 28, 3), (17, 29, 2),
    ]:
        cv.px(gx, gy, rc("straw", ci))
    for mx, my in [(10, 22), (17, 21), (14, 25)]:
        cv.px(mx, my, rc("moss", 2))

    # Broken arrow #1 stuck diagonally on far-left of mound
    cv.line(4, 17, 7, 22, rc("wood", 3))
    cv.px(4, 16, rc("cream", 5))
    cv.px(3, 17, rc("white", 5))
    cv.px(5, 17, rc("cream", 3))
    cv.px(7, 23, rc("soil", 0))

    # Upright ash spear shaft & leaf-bladed iron spearhead (x=19..20, y=1..22)
    # Planted behind shield/helm, in front of background sky
    for y in range(5, 22):
        cv.px(19, y, rc("wood", 4 if y < 14 else 3))
        cv.px(20, y, rc("wood", 1 if y < 16 else 0))
    # Iron socket collar (y=5..6) & sharp steel leaf-spearhead (y=1..4)
    cv.px(19, 5, rc("steel", 4))
    cv.px(20, 5, rc("steel", 1))
    cv.px(19, 4, rc("steel", 5))
    cv.px(20, 4, rc("steel", 2))
    cv.hline(18, 21, 3, rc("steel", 3))
    cv.px(18, 3, rc("steel", 1))
    cv.px(19, 3, rc("steel", 6))
    cv.px(20, 3, rc("steel", 4))
    cv.px(21, 3, rc("steel", 0))
    cv.px(19, 2, rc("steel", 6))
    cv.px(20, 2, rc("steel", 3))
    cv.px(19, 1, rc("steel", 5))
    cv.px(20, 22, rc("soil", 0))

    # Planted angled two-handed steel greatsword (blade plunged at x=12..14, hilt top-left x=7..15)
    # Blade runs from crossguard (11, 9) slightly angled down-right to cairn (13, 21)
    for step in range(12):
        by = 10 + step
        bx = 11 + (step // 5)
        if step >= 10:
            # Blade buried into earth/stones with dark slot shadow
            cv.px(bx - 1, by, rc("soil", 0))
            cv.px(bx, by, rc("steel", 2))
            cv.px(bx + 1, by, rc("soil", 0))
            continue
        # Left bevel sunlit steel, central fuller, right dark steel contour
        cv.px(bx - 1, by, rc("steel", 1))
        cv.px(bx, by, rc("steel", 6 if step < 5 else 5))
        cv.px(bx + 1, by, rc("steel", 3 if step != 4 else 1))  # battle nick at step=4
        if step != 4:
            cv.px(bx + 2, by, rc("steel", 0))

    # Wide flared monster_hunter/Redanian steel crossguard (y=8..10, x=7..15)
    cv.line(7, 10, 15, 8, rc("steel", 0))
    cv.line(7, 9, 15, 7, rc("steel", 5))
    cv.px(7, 8, rc("steel", 6))
    cv.px(8, 9, rc("steel", 4))
    cv.px(11, 8, rc("yellow", 4))  # brass ecusson block at center of guard
    cv.px(11, 9, rc("yellow", 2))
    cv.px(15, 7, rc("steel", 4))
    cv.px(16, 7, rc("steel", 1))

    # Leather-wrapped two-handed grip & faceted brass pommel (y=3..7, x=9..11)
    cv.px(10, 7, rc("darkwood", 3))
    cv.px(11, 7, rc("darkwood", 1))
    cv.px(10, 6, rc("wood", 4))
    cv.px(11, 6, rc("darkwood", 1))
    cv.px(9, 5, rc("darkwood", 3))
    cv.px(10, 5, rc("wood", 3))
    cv.px(11, 5, rc("darkwood", 0))
    # Heavy scent-stopper pommel
    cv.rect(9, 3, 10, 4, rc("yellow", 4))
    cv.px(9, 3, rc("yellow", 5))
    cv.px(11, 3, rc("yellow", 2))
    cv.px(11, 4, rc("yellow", 1))
    cv.px(8, 3, rc("yellow", 1))

    # Splintered wooden roundshield leaning on front-left of cairn (cx=10.5, cy=21.5, rx=5.6, ry=4.6)
    scx, scy, srx, sry = 10.5, 21.5, 5.6, 4.6
    for y in range(16, 27):
        for x in range(4, 17):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            # Jagged battle-axe wedge splintered out of upper-right shield rim!
            if x >= 12 and y <= 20 and (x - 11) + (20 - y) >= 3:
                if (x - 11) + (20 - y) == 3:
                    cv.px(x, y, rc("cedar", 5))  # pale splintered wood edge
                continue
            # Iron shield rim & rivets
            if d >= 0.72:
                if x < scx and y < scy:
                    cv.px(x, y, rc("steel", 5 if (x + y) % 3 == 0 else 3))
                elif y >= scy + 2.5:
                    cv.px(x, y, rc("steel", 0))
                else:
                    cv.px(x, y, rc("steel", 2 if (x + y) % 2 == 0 else 1))
                continue
            # Quartered faded crimson & cream heraldic paint over oak planks
            q_red = (x < scx and y < scy) or (x >= scx and y >= scy)
            lit = 1 if (x < scx and y < scy + 1) else (0 if y < scy + 2 else -1)
            # Horizontal plank seam across shield face
            if y == 21:
                cv.px(x, y, rc("wood", 2))
            elif q_red:
                cv.px(x, y, rc("red", max(1, min(4, 3 + lit))))
            else:
                # Mud spatter on lower cream quarter
                if x <= 8 and y >= 23:
                    cv.px(x, y, rc("soil", 2))
                else:
                    cv.px(x, y, rc("cream", max(2, min(5, 4 + lit))))

    # Shield central iron umbo boss (cx=10..11, cy=21..22)
    cv.rect(9, 20, 11, 22, rc("steel", 3))
    cv.px(9, 20, rc("steel", 6))
    cv.px(10, 20, rc("white", 6))
    cv.px(11, 20, rc("steel", 4))
    cv.px(9, 22, rc("steel", 1))
    cv.px(10, 22, rc("steel", 1))
    cv.px(11, 21, rc("steel", 2))
    cv.px(11, 22, rc("steel", 0))
    # Raw splintered cedar fibers along the broken notch
    cv.px(12, 18, rc("cedar", 5))
    cv.px(11, 19, rc("cedar", 4))
    cv.px(13, 20, rc("cedar", 5))
    cv.px(12, 20, rc("wood", 2))

    # Fallen dented steel kettle-helm resting in mud at bottom-right (x=18..26, y=22..28)
    # Flared kettle brim ellipse
    for y in range(24, 29):
        for x in range(18, 27):
            bd = ((x - 22.0) / 4.3) ** 2 + ((y - 26.2) / 2.1) ** 2
            if bd <= 1.0:
                if y >= 27:
                    cv.px(x, y, rc("steel", 0 if x >= 22 else 1))
                elif x <= 20:
                    cv.px(x, y, rc("steel", 5))
                else:
                    cv.px(x, y, rc("steel", 3 if x <= 24 else 2))
    # Dark interior shadow under tilted brim edge
    cv.hline(20, 24, 27, rc("kuro", 0))
    cv.hline(19, 25, 28, rc("soil", 0))
    # Domed steel bowl of kettle-helm (x=19..25, y=21..25) with crisp dark steel separation contour
    cv.hline(20, 24, 21, rc("steel", 0))
    cv.px(19, 22, rc("steel", 0))
    cv.px(25, 22, rc("steel", 0))
    for y in range(22, 26):
        for x in range(19, 26):
            hd = ((x - 22.0) / 3.2) ** 2 + ((y - 24.3) / 2.5) ** 2
            if hd <= 1.0:
                if hd > 0.74:
                    cv.px(x, y, rc("steel", 1 if x < 22 else 0))
                elif x <= 21 and y <= 23:
                    cv.px(x, y, rc("steel", 6))
                elif x <= 23 and y <= 24:
                    cv.px(x, y, rc("steel", 4))
                else:
                    cv.px(x, y, rc("steel", 2))
    # Deep sword-dent gash across right crown of kettle-helm
    cv.px(23, 23, rc("steel", 0))
    cv.px(22, 24, rc("steel", 1))
    cv.px(21, 22, rc("white", 6))  # crisp helmet crown specular

    # Broken arrow #2 protruding near helm
    cv.line(25, 19, 23, 22, rc("wood", 3))
    cv.px(26, 18, rc("cream", 5))
    cv.px(25, 18, rc("white", 6))
    cv.px(26, 19, rc("cream", 3))

    return cv


def build_battlefield_swords() -> list[Canvas]:
    """8-frame mireland battlefield cairn with briskly whipping tattered crimson pennant."""
    base = _draw_battlefield_cairn_base()
    frames: list[Canvas] = []
    n_frames = 8

    # Mast ties attach to spear shaft x=20 at y=6..12
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Leather binding loops around spear shaft (x=19..20, y=6, 9, 12)
        for ty in (6, 9, 12):
            cv.px(19, ty, rc("darkwood", 2))
            cv.px(20, ty, rc("red", 2))

        # Stream a 10px-long forked tattered crimson pennant (dx = 1..10 -> x = 21..30)
        for dx in range(1, 11):
            x = 20 + dx
            t = dx / 10.0
            # Brisk traveling wind wave increasing in amplitude toward forked tips
            wave_f = math.sin(phase - dx * 0.72) * (0.45 + 1.45 * t)
            vy = int(round(wave_f))
            # Slope derivative controls sunlit crest vs shaded fold trough!
            slope = math.cos(phase - dx * 0.72)
            fold_lit = 1 if slope > 0.32 else (-1 if slope < -0.32 else 0)

            # Pennant tapers from 7px tall at hoist (dx=1) to forked swallowtail ribbons (dx=7..10)
            top_y = 6 + vy + (dx // 5)
            bot_y = 12 + vy - (dx // 7)

            if dx <= 6:
                for y in range(top_y, bot_y + 1):
                    if y == top_y:
                        cv.px(x, y, rc("red", max(2, min(5, 4 + fold_lit))))
                    elif y == bot_y:
                        cv.px(x, y, rc("maple", 0 if fold_lit < 0 else 1))
                    elif y == top_y + 2 and dx in (2, 3, 4):
                        # Faded golden heraldic stripe (zero letters!)
                        cv.px(x, y, rc("yellow", max(2, min(5, 4 + fold_lit))))
                    else:
                        cv.px(x, y, rc("red", max(1, min(5, 3 + fold_lit))))
            else:
                # Forked swallowtail & battle-torn ribbons whipping independently
                upper_tip_len = 10
                lower_tip_len = 9 if (f % 2 == 0) else 10
                if dx <= upper_tip_len:
                    uy = top_y + (1 if dx == 10 and slope < 0 else 0)
                    cv.px(x, uy, rc("red", max(2, min(5, 4 + fold_lit))))
                    if dx <= 8:
                        cv.px(x, uy + 1, rc("maple", 1 if fold_lit >= 0 else 0))
                if dx <= lower_tip_len:
                    ly = bot_y + (1 if dx >= 9 and math.sin(phase + 1.1) > 0 else 0)
                    cv.px(x, ly, rc("red", max(1, min(4, 3 + fold_lit))))
                    if dx == 7:
                        cv.px(x, ly - 1, rc("maple", 1))

        # Detached tiny crimson thread / wind-blown leaf mote on gust frames
        gust_x = 27 + ((f * 2) % 4)
        gust_y = 7 + int(round(math.sin(phase) * 1.5))
        if f in (1, 2, 5, 6) and gust_x < 31:
            cv.px(gust_x, gust_y, rc("maple", 2))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. bd-v4-siege-barricade (3x2 = 48x32px, 1 frame static, land)
# ==============================================================================


def _draw_thick_stake(
    cv: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    tip_at_end: bool = True,
    scorch_tip: bool = False,
) -> None:
    """Sculpt a heavy 3/4 pine log stake from `(x0, y0)` to `(x1, y1)` with bark shading,
    material-native `wood[0]` contour, and a freshly hewn pale `cedar[4..6]` conical spike point.
    """
    steps = max(int(abs(x1 - x0)), int(abs(y1 - y0))) * 3 + 1
    for i in range(steps + 1):
        t = i / max(1, steps)
        fx = x0 + (x1 - x0) * t
        fy = y0 + (y1 - y0) * t
        ix = int(round(fx))
        iy = int(round(fy))

        is_tip_zone = (t > 0.72) if tip_at_end else (t < 0.28)
        tip_prog = ((t - 0.72) / 0.28) if (tip_at_end and t > 0.72) else (
            ((0.28 - t) / 0.28) if (not tip_at_end and t < 0.28) else 0.0
        )

        if is_tip_zone:
            if tip_prog > 0.72:
                # Razor-sharp conical spike apex
                c_apex = rc("darkwood", 2) if scorch_tip else rc("cream", 4)
                c_edge = rc("wood", 1) if scorch_tip else rc("cedar", 5)
                cv.px(ix, iy, c_apex)
                cv.px(ix + 1, iy, c_edge)
            else:
                # Faceted axe-hewn pale pine heartwood cone
                c_top = rc("wood", 3) if scorch_tip else rc("cedar", 6)
                c_mid = rc("wood", 2) if scorch_tip else rc("cedar", 4)
                c_shd = rc("darkwood", 1) if scorch_tip else rc("wood", 1)
                cv.px(ix - 1, iy, c_top)
                cv.px(ix, iy, c_mid)
                cv.px(ix + 1, iy, c_shd)
        else:
            # Rough pine bark cylinder (sunlit top-left edge, mid bark, dark right/under contour)
            h = hash2d(ix, iy, 509)
            c_hi = rc("wood", 4 if (h & 3) != 0 else 5)
            c_mid = rc("wood", 3 if (h & 5) != 0 else 2)
            c_lo = rc("darkwood", 1)
            c_out = rc("wood", 0)
            cv.px(ix - 1, iy, c_hi)
            cv.px(ix, iy, c_mid)
            cv.px(ix + 1, iy, c_lo)
            cv.px(ix + 2, iy, c_out)


def build_siege_barricade() -> list[Canvas]:
    """Static 1-frame Redanian/Nilfgaardian chevaux-de-frise spiked log barricade (48x32px)."""
    cv = Canvas(48, 32)

    stations = [8, 16, 24, 32, 40]

    # 1. Grounded contact shadows under spine beam & all 5 front/rear stake feet
    draw_ground_shadow(cv, 24.0, 27.0, 21.0, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    for xc in stations:
        draw_ground_shadow(cv, xc - 4.0, 28.2, 3.4, 1.6, outer=rc("pavement", 1), inner=rc("ink", 0))
        draw_ground_shadow(cv, xc + 4.0, 25.2, 3.0, 1.5, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Grounded fieldstones wedging the barricade feet
    for sx, sy in [(11, 27), (20, 28), (29, 27), (37, 28)]:
        cv.px(sx, sy, rc("flagstone", 4))
        cv.px(sx + 1, sy, rc("flagstone", 2))
        cv.px(sx + 1, sy + 1, rc("flagstone", 0))

    # 2. Painter's Pass A: Rear-grounded lower legs + upper-rear spikes (behind ridge beam)
    for idx_s, xc in enumerate(stations):
        jitter = idx_s % 2
        # Rear lower leg: from rear foot (xc+4, 25) to ridge beam center (xc, 17)
        _draw_thick_stake(cv, xc + 4, 25, xc, 17, tip_at_end=False)
        # Upper-rear spike: from ridge beam (xc, 16) up-right to sharp point (xc+5, 4 + jitter)
        _draw_thick_stake(
            cv,
            xc,
            16,
            xc + 5,
            4 + jitter,
            tip_at_end=True,
            scorch_tip=(idx_s == 3),
        )
        # Grounded foot cap on rear leg
        cv.hline(xc + 3, xc + 5, 25, rc("darkwood", 0))

    # 3. Painter's Pass B: Heavy horizontal oak ridge/spine beam (x=2..45, y=14..19)
    for y in range(14, 20):
        for x in range(4, 44):
            h = hash2d(x, y, 521)
            if y == 14:
                cv.px(x, y, rc("wood", 0))
            elif y == 15:
                # Sunlit top bevel of thick horizontal ridge timber
                cv.px(x, y, rc("cedar", 5) if (h & 3) == 0 else rc("wood", 5))
            elif y == 16:
                cv.px(x, y, rc("wood", 4 if (h & 7) != 0 else 5))
            elif y == 17:
                # Bark furrow streak along middle of spine log
                cv.px(x, y, rc("wood", 2 if (x + h) % 6 == 0 else 3))
            elif y == 18:
                cv.px(x, y, rc("darkwood", 2 if (h & 3) != 0 else 1))
            else:
                cv.px(x, y, rc("darkwood", 0))

    # Forged iron end-bands & visible sawn end-grain on left (x=2..5) & right (x=42..45) of beam
    for y in range(15, 19):
        cv.px(2, y, rc("wood", 0))
        cv.px(3, y, rc("cedar", 5 if y in (15, 16) else 4))
        cv.px(4, y, rc("cedar", 3 if y == 17 else 5))
        cv.px(5, y, rc("steel", 4 if y <= 16 else 1))
    cv.px(3, 14, rc("wood", 1))
    cv.px(4, 14, rc("wood", 1))
    cv.px(5, 14, rc("steel", 2))
    cv.px(3, 19, rc("darkwood", 0))
    cv.px(4, 19, rc("darkwood", 0))
    cv.px(5, 19, rc("steel", 0))
    cv.px(3, 17, rc("wood", 2))

    for y in range(15, 19):
        cv.px(42, y, rc("steel", 4 if y <= 16 else 1))
        cv.px(43, y, rc("wood", 3 if y <= 16 else 1))
        cv.px(44, y, rc("cedar", 3 if y in (16, 17) else 2))
        cv.px(45, y, rc("wood", 0))
    cv.px(42, 14, rc("steel", 2))
    cv.px(43, 14, rc("wood", 0))
    cv.px(44, 14, rc("wood", 0))
    cv.px(42, 19, rc("steel", 0))
    cv.px(43, 19, rc("darkwood", 0))

    # Low horizontal bracing pole tying rear/front legs at y=22..23
    for x in range(6, 42):
        cv.px(x, 22, rc("wood", 3 if x % 5 != 0 else 4))
        cv.px(x, 23, rc("darkwood", 1))

    # 4. Painter's Pass C: Front-grounded lower legs + bold wide-angled upper-front spikes!
    for idx_s, xc in enumerate(stations):
        jitter = 1 if idx_s in (1, 4) else 0
        # Front lower leg: from front foot (xc-4, 28) up-right into ridge beam (xc, 18)
        _draw_thick_stake(cv, xc - 4, 28, xc, 18, tip_at_end=False)
        # Upper-front spike: from ridge beam (xc, 16) up-left toward viewer (xc-5, 6 + jitter)
        _draw_thick_stake(
            cv,
            xc,
            16,
            xc - 5,
            6 + jitter,
            tip_at_end=True,
            scorch_tip=(idx_s == 1),
        )
        # Crisp grounded foot bevel
        cv.hline(xc - 5, xc - 3, 28, rc("darkwood", 0))
        cv.px(xc - 5, 27, rc("wood", 2))

        # Mid-height forward-jutting iron-shod anti-cavalry spike at stations 1 & 3
        if idx_s in (1, 3):
            cv.px(xc - 1, 19, rc("steel", 3))
            cv.px(xc - 2, 20, rc("steel", 5))
            cv.px(xc - 3, 20, rc("white", 5))

    # 5. Painter's Pass D: Hemp rope X-lashings & forged iron chains binding the X-stations
    for idx_s, xc in enumerate(stations):
        # Crossed hemp rope bindings (`straw[2..5]`) + iron spike bracket (`steel[1..5]`)
        cv.line(xc - 2, 15, xc + 1, 18, rc("straw", 4))
        cv.line(xc - 2, 18, xc + 1, 15, rc("straw", 3))
        cv.px(xc - 1, 15, rc("straw", 5))
        cv.px(xc, 18, rc("straw", 1))
        # Iron staple / rivet head locking joint
        cv.px(xc, 16, rc("steel", 5))
        cv.px(xc + 1, 17, rc("steel", 1))

    # Draped iron chain links slung between stations 0->1->2->3->4 (`steel[1..5]`)
    for seg_i in range(len(stations) - 1):
        xa = stations[seg_i] + 1
        xb = stations[seg_i + 1] - 2
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1.0, xb - xa)
            sag = int(round(math.sin(t * math.pi) * 2.2))
            cy = 18 + sag
            if (x % 2) == 0:
                cv.px(x, cy, rc("steel", 4))
                cv.px(x, cy + 1, rc("steel", 0))
            else:
                cv.px(x, cy, rc("steel", 2))

    return [cv]


# ==============================================================================
# 3. bd-v4-pyre-stakes (2x3 = 32x48px, 8 frames, land)
# ==============================================================================


def _draw_cordwood_log_side(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    *,
    charred: bool = False,
    seed: int = 601,
) -> None:
    """Draw a 3px-tall horizontal split cordwood log on the grand_city pyre."""
    xa, xb = min(x0, x1), max(x0, x1)
    for x in range(xa, xb + 1):
        h = hash2d(x, y_top, seed)
        if x in (xa, xb):
            cv.px(x, y_top, rc("darkwood", 0))
            cv.px(x, y_top + 1, rc("darkwood", 1))
            cv.px(x, y_top + 2, rc("darkwood", 0))
            continue
        if charred or ((h & 3) == 0 and y_top >= 35):
            cv.px(x, y_top, rc("asphalt", 2 if (h & 1) else 3))
            cv.px(x, y_top + 1, rc("kuro", 1 if (h & 2) else 2))
            cv.px(x, y_top + 2, rc("darkwood", 0))
        else:
            cv.px(x, y_top, rc("cedar", 4) if (h % 5 == 0) else rc("wood", 4))
            cv.px(x, y_top + 1, rc("wood", 3 if (h & 1) else 2))
            cv.px(x, y_top + 2, rc("darkwood", 1))


def _draw_log_endgrain(cv: Canvas, cx: int, cy: int, *, charred: bool = False) -> None:
    """Draw a crisp 3x3 round/split cordwood end-grain face jutting toward the viewer."""
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if abs(dx) == 1 and abs(dy) == 1:
                cv.px(cx + dx, cy + dy, rc("darkwood", 0))
            elif dx == 0 and dy == 0:
                cv.px(cx, cy, rc("wood", 2) if charred else rc("cedar", 3))
            elif dy == -1 or dx == -1:
                cv.px(cx + dx, cy + dy, rc("stone", 3) if charred else rc("cedar", 5))
            else:
                cv.px(cx + dx, cy + dy, rc("darkwood", 2) if charred else rc("cedar", 4))


def _draw_pyre_base() -> tuple[Canvas, list[tuple[int, int, int]]]:
    """Static base for grand_city Hierarch Square execution pyre (32x48px) plus coal crevice coords."""
    cv = Canvas(32, 48)

    # Sooty ground contact shadow & ash-strewn cobble skirt (y=41..46, x=2..29)
    draw_ground_shadow(cv, 15.5, 43.2, 13.8, 3.6, outer=rc("pavement", 1), inner=rc("ink", 0))
    for y in range(41, 46):
        for x in range(3, 29):
            d = ((x - 15.5) / 13.0) ** 2 + ((y - 43.0) / 3.0) ** 2
            if d <= 0.92:
                h = hash2d(x, y, 613)
                if d > 0.72:
                    cv.px(x, y, rc("asphalt", 0))
                else:
                    cv.px(x, y, rc("asphalt", 1 + (h % 2)) if (h & 3) else rc("pavement", 2))

    # Dark interior core of stacked cordwood pile (x=4..27, y=28..43)
    for y in range(28, 44):
        spread = int((y - 27) * 0.35)
        xa = max(3, 7 - spread)
        xb = min(28, 24 + spread)
        for x in range(xa, xb + 1):
            cv.px(x, y, rc("darkwood", 0 if (x + y) % 2 == 0 else 1))

    # Tier 1 (bottom, widest: y=40..42): lengthwise split logs + end-grain butts
    _draw_cordwood_log_side(cv, 3, 15, 40, charred=True, seed=620)
    _draw_cordwood_log_side(cv, 16, 28, 40, charred=False, seed=621)
    for ex in (5, 9, 22, 26):
        _draw_log_endgrain(cv, ex, 41, charred=(ex in (9, 22)))

    # Tier 2 (y=37..39): cross-stacked end-grains across middle + flanking bark logs
    _draw_cordwood_log_side(cv, 4, 12, 37, charred=False, seed=622)
    _draw_cordwood_log_side(cv, 19, 27, 37, charred=True, seed=623)
    for ex in (7, 11, 15, 19, 24):
        _draw_log_endgrain(cv, ex, 38, charred=(ex in (11, 15, 19)))

    # Tier 3 (y=34..36): heavy split oak logs spanning front
    _draw_cordwood_log_side(cv, 5, 16, 34, charred=True, seed=624)
    _draw_cordwood_log_side(cv, 15, 26, 34, charred=False, seed=625)
    for ex in (6, 10, 21, 25):
        _draw_log_endgrain(cv, ex, 35, charred=(ex in (10, 21)))

    # Tier 4 (y=31..33): narrower upper crib around stake base
    _draw_cordwood_log_side(cv, 6, 14, 31, charred=False, seed=626)
    _draw_cordwood_log_side(cv, 17, 25, 31, charred=True, seed=627)
    for ex in (8, 12, 19, 23):
        _draw_log_endgrain(cv, ex, 32, charred=(ex in (12, 19)))

    # Tier 5 (y=28..30): top platform of split kindling & dry straw bundles around stake
    for x in range(7, 25):
        h = hash2d(x, 29, 631)
        cv.px(x, 28, rc("straw", 3 if (h & 1) else 2) if x not in (7, 24) else rc("wood", 1))
        cv.px(x, 29, rc("cedar", 4 if (h % 3 == 0) else 3))
        cv.px(x, 30, rc("darkwood", 1))
    # Jutting diagonal kindling sticks
    cv.line(5, 29, 8, 31, rc("wood", 3))
    cv.line(26, 29, 23, 31, rc("cedar", 4))
    cv.line(9, 27, 12, 29, rc("straw", 4))
    cv.line(22, 27, 19, 29, rc("straw", 3))

    # Central heavy square-hewn oak execution stake (x=13..18, y=4..30)
    # 3/4 top bevel cap of post (y=4..5)
    cv.hline(14, 17, 4, rc("wood", 0))
    cv.px(13, 5, rc("wood", 1))
    cv.px(14, 5, rc("cedar", 5))
    cv.px(15, 5, rc("cedar", 5))
    cv.px(16, 5, rc("wood", 5))
    cv.px(17, 5, rc("wood", 4))
    cv.px(18, 5, rc("wood", 0))

    # Vertical post shaft (y=6..30): transitions from weathered oak at top to charred black-brown below y=18
    for y in range(6, 31):
        h = hash2d(15, y, 641)
        char_zone = y >= 19
        semi_char = 15 <= y < 19
        cv.px(13, y, rc("darkwood", 0) if char_zone else rc("wood", 1))
        cv.px(18, y, rc("darkwood", 0))
        for x in range(14, 18):
            sun = 1 if x == 14 else (0 if x == 15 else -1)
            if char_zone:
                # Cracked carbonized oak bark with glowing ember fissures
                if (x, y) in ((14, 24), (16, 26), (15, 28)):
                    cv.px(x, y, rc("red", 3))
                else:
                    ci = max(0, min(3, 1 + sun + (1 if (h & 3) == 0 else 0)))
                    cv.px(x, y, rc("kuro", ci) if (x + y) % 2 == 0 else rc("darkwood", ci))
            elif semi_char:
                ci = max(1, min(4, 2 + sun - (1 if (h & 3) == 0 else 0)))
                cv.px(x, y, rc("darkwood", ci))
            else:
                # Grain streaks & vertical split crack at x=16, y=8..11
                if x == 16 and 8 <= y <= 11:
                    cv.px(x, y, rc("darkwood", 1))
                else:
                    ci = max(2, min(5, 4 + sun - (1 if (h & 7) == 0 else 0)))
                    cv.px(x, y, rc("wood", ci))

    # Iron spike collar near top of post (y=8..9, x=12..19)
    cv.hline(13, 18, 8, rc("steel", 4))
    cv.px(12, 8, rc("steel", 5))
    cv.px(19, 8, rc("steel", 1))
    cv.px(14, 8, rc("steel", 6))
    cv.hline(13, 18, 9, rc("steel", 1))
    cv.px(15, 9, rc("steel", 3))

    # Heavy iron chains coiled diagonally 3 times around post (y=12..23) + hanging shackle rings
    for pass_y in (12, 16, 20):
        for dx, sx in enumerate(range(12, 20)):
            cy = pass_y + (dx // 3)
            if sx in (12, 19):
                cv.px(sx, cy, rc("steel", 1 if sx == 19 else 3))
                cv.px(sx, cy + 1, rc("steel", 0))
            else:
                lit = 5 if sx in (13, 14) and (dx % 2 == 0) else (3 if (dx % 2 == 0) else 2)
                cv.px(sx, cy, rc("steel", lit))
                cv.px(sx, cy + 1, rc("steel", 0 if sx >= 16 else 1))

    # Left iron manacle ring dangling at x=10..12, y=18..21
    cv.frame(10, 18, 12, 20, rc("steel", 3))
    cv.px(10, 18, rc("steel", 5))
    cv.px(11, 19, rc("TRANSPARENT", 0) if False else TRANSPARENT)
    cv.px(12, 20, rc("steel", 0))
    # Right iron manacle ring dangling at x=19..21, y=21..23
    cv.frame(19, 21, 21, 23, rc("steel", 2))
    cv.px(19, 21, rc("steel", 4))
    cv.px(20, 22, TRANSPARENT)
    cv.px(21, 23, rc("steel", 0))

    # Coordinates `(x, y, phase_seed)` of deep coal crevices across the cordwood stack
    crevices: list[tuple[int, int, int]] = [
        (13, 31, 0), (14, 31, 1), (15, 31, 2), (16, 31, 3),
        (11, 33, 2), (14, 33, 0), (15, 34, 1), (16, 33, 4), (20, 33, 3),
        (8, 36, 5), (12, 36, 1), (13, 36, 2), (17, 36, 0), (18, 36, 3), (22, 36, 4),
        (10, 39, 3), (13, 39, 0), (14, 39, 2), (15, 39, 1), (16, 39, 4), (20, 39, 5),
        (12, 42, 1), (15, 42, 3), (18, 42, 0),
    ]
    return cv, crevices


def build_pyre_stakes() -> list[Canvas]:
    """8-frame Eternal Fire execution pyre with pulsing coals, flames, rising smoke & sparks."""
    base, crevices = _draw_pyre_base()
    frames: list[Canvas] = []
    n_frames = 8

    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # 1. Pulsing red-orange-gold Eternal Fire coals inside wood crevices
        for cx, cy, cseed in crevices:
            wave = math.sin(phase + cseed * 0.9)
            if wave > 0.55:
                col = rc("yellow", 4)
            elif wave > 0.05:
                col = rc("orange", 4)
            elif wave > -0.45:
                col = rc("red", 4)
            else:
                col = rc("red", 2)
            cv.px(cx, cy, col)
            # Warm bounce glow on adjacent lower log lip
            if wave > 0.35 and cy + 1 < 44:
                cv.px(cx, cy + 1, rc("maple", 2))

        # Glowing ember fissures on charred lower stake
        stake_glow = 4 if math.sin(phase) > 0 else 3
        cv.px(14, 24, rc("orange", stake_glow))
        cv.px(16, 26, rc("red", stake_glow))
        cv.px(15, 28, rc("yellow", 4) if f % 2 == 0 else rc("orange", 4))

        # 2. Licking pyre flames emerging around base of stake (y=23..31)
        draw_flame(cv, 15, 30, width=7, height=8, frame_idx=f, n_frames=n_frames, style="fire", seed=651)
        draw_flame(cv, 11, 31, width=4, height=5, frame_idx=(f + 3) % n_frames, n_frames=n_frames, style="fire", seed=657)
        draw_flame(cv, 19, 31, width=4, height=5, frame_idx=(f + 5) % n_frames, n_frames=n_frames, style="fire", seed=663)

        # Re-anchor front iron chain & charred stake core snippet where center flame licks behind/around
        cv.px(15, 21, rc("steel", 4))
        cv.px(16, 21, rc("steel", 2))

        # 3. 8-frame rising wisps of grey-white smoke curling past the upper stake (y=1..22)
        for puff_i in range(4):
            prog = ((f / n_frames) + puff_i * 0.25) % 1.0
            py = int(round(21 - prog * 19.0))
            sway = math.sin(phase + prog * 4.5 + puff_i * 1.4) * (1.8 + prog * 2.8)
            px = int(round(15.5 + sway))
            if py < 1 or py > 22:
                continue
            if prog < 0.35:
                # Warm soot-tinted smoke puff emerging above flames
                cv.px(px, py, rc("pavement", 5))
                cv.px(px - 1, py, rc("pavement", 4))
                cv.px(px + 1, py, rc("pavement", 3))
                cv.px(px, py + 1, rc("asphalt", 3))
            elif prog < 0.72:
                # Expanding curled pale smoke wisp
                cv.px(px, py, rc("coolwhite", 4))
                cv.px(px - 1, py, rc("coolwhite", 3))
                cv.px(px - 1, py + 1, rc("pavement", 4))
                cv.px(px + 1, py + 1, rc("pavement", 3))
            else:
                # Dissipating high wisp near top of frame
                cv.px(px, py, rc("coolwhite", 3))
                cv.px(px - 1, py + 1, rc("pavement", 4))
                if prog < 0.86 and py >= 2:
                    cv.px(px + 1, py - 1, rc("pavement", 3))

        # 4. Crisp rising Eternal Fire ember sparks
        for sp_i in range(3):
            sprog = ((f / n_frames) + sp_i * 0.33 + 0.11) % 1.0
            sy = int(round(26 - sprog * 22.0))
            sx = int(round(15.0 + math.sin(phase * 1.0 + sp_i * 2.1 + sprog * 3.0) * 4.2))
            if 2 <= sy <= 26 and 5 <= sx <= 26 and sprog < 0.85:
                cv.px(sx, sy, rc("yellow", 5) if sprog < 0.35 else (rc("orange", 4) if sprog < 0.65 else rc("red", 4)))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v4-tavern-card-table (2x2 = 32x32px, 8 frames, land, ZERO text)
# ==============================================================================


def _draw_gwent_card(cv: Canvas, x: int, y: int, faction: str, *, hero: bool = False) -> None:
    """Draw a miniature 2x3px tavern_cards unit card on the parchment mat (ZERO text!)."""
    if hero:
        # Gold Hero card border + faction jewel center
        cv.px(x, y, rc("yellow", 5))
        cv.px(x + 1, y, rc("yellow", 4))
        cv.px(x, y + 1, rc(faction, 4))
        cv.px(x + 1, y + 1, rc("cream", 6))
        cv.px(x, y + 2, rc("yellow", 3))
        cv.px(x + 1, y + 2, rc("yellow", 2))
    else:
        cv.px(x, y, rc(faction, 5))
        cv.px(x + 1, y, rc(faction, 3))
        cv.px(x, y + 1, rc("cream", 6))
        cv.px(x + 1, y + 1, rc(faction, 4))
        cv.px(x, y + 2, rc("cream", 4))
        cv.px(x + 1, y + 2, rc("cream", 3))


def _draw_gwent_table_base() -> Canvas:
    """Static base for heavy chamfered oak tavern table laid out for tavern_cards (32x32px)."""
    cv = Canvas(32, 32)

    # 1. Grounded contact shadow beneath four sturdy oak legs & stretcher
    draw_ground_shadow(cv, 15.5, 27.8, 13.5, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Rear legs glimpsed under table apron + horizontal stretcher beam (y=22..26)
    cv.rect(6, 21, 8, 25, rc("darkwood", 1))
    cv.px(6, 25, rc("darkwood", 0))
    cv.rect(23, 21, 25, 25, rc("darkwood", 1))
    cv.px(25, 25, rc("darkwood", 0))
    # Low H-stretcher crossbar connecting legs
    cv.hline(6, 25, 24, rc("wood", 2))
    cv.hline(6, 25, 25, rc("darkwood", 0))

    # Front-left & front-right thick chamfered oak legs (y=20..29)
    for lx0 in (3, 25):
        for y in range(20, 29):
            cv.px(lx0, y, rc("wood", 0))
            cv.px(lx0 + 1, y, rc("wood", 4 if y < 26 else 3))
            cv.px(lx0 + 2, y, rc("wood", 2 if y < 26 else 1))
            cv.px(lx0 + 3, y, rc("darkwood", 0))
        # Turned ankle ring detail at y=26
        cv.px(lx0 + 1, 26, rc("cedar", 4))
        cv.px(lx0 + 2, 26, rc("wood", 3))
        cv.hline(lx0, lx0 + 3, 29, rc("darkwood", 0))

    # Heavy front apron / skirt under tabletop overhang (x=4..27, y=19..21)
    for x in range(4, 28):
        cv.px(x, 19, rc("darkwood", 1))  # cast shadow directly under lip
        cv.px(x, 20, rc("wood", 3 if 7 <= x <= 20 else 2))
        cv.px(x, 21, rc("darkwood", 0))
    # Forged iron corner L-brackets & rivets on apron
    for bx in (4, 5, 26, 27):
        cv.px(bx, 19, rc("steel", 2))
        cv.px(bx, 20, rc("steel", 4 if bx in (4, 26) else 2))

    # 2. Chamfered Solid Oak Tabletop (`x=2..29, y=5..18` — generous 14px 3/4 top plane!)
    fill_wood_planks(cv, 3, 5, 28, 17, ramp="floorwood", base=3, plank_size=3, vertical=False, seed=701, contour=False)
    # Soften/enrich floorwood with warm `wood`/`cedar` oak bevels & chamfered corners
    for y in range(5, 18):
        for x in range(3, 29):
            h = hash2d(x, y, 709)
            if (y - 5) % 3 == 0 and y > 5:
                cv.px(x, y, rc("wood", 2))
            else:
                base_c = 4 if (x + y < 30) else 3
                if (h & 7) == 0:
                    cv.px(x, y, rc("cedar", base_c + 1))
                elif (h & 5) == 0:
                    cv.px(x, y, rc("wood", base_c))

    # Chamfered tabletop outer contour & front thickness lip (y=17..18)
    cv.hline(3, 28, 4, rc("wood", 0))
    cv.hline(3, 28, 5, rc("cedar", 5))  # sunlit back-top bevel
    for y in range(5, 18):
        cv.px(2, y, rc("wood", 1 if y < 13 else 0))
        cv.px(3, y, rc("cedar", 5) if y < 14 else rc("wood", 4))
        cv.px(28, y, rc("wood", 2))
        cv.px(29, y, rc("wood", 0))
    # Chamfer cut on 4 corners so tabletop isn't a sharp box
    for cx, cy in ((2, 5), (29, 5), (2, 18), (29, 18)):
        cv.px(cx, cy, TRANSPARENT)
    cv.px(3, 5, rc("wood", 1))
    cv.px(28, 5, rc("wood", 0))
    # Crisp 2px front tabletop edge thickness (y=17 sunlit lip, y=18 vertical bevel)
    cv.hline(3, 28, 17, rc("cedar", 5))
    cv.px(28, 17, rc("wood", 3))
    for x in range(3, 29):
        cv.px(x, 18, rc("wood", 3 if x < 20 else 2))
    cv.px(3, 18, rc("wood", 1))
    cv.px(28, 18, rc("wood", 0))

    # 3. Two-Zone tavern_cards Parchment & Inlaid Wood Game Mat (x=8..22, y=6..16)
    # Dark wood inlaid frame around board
    cv.frame(8, 6, 22, 16, rc("darkwood", 2))
    cv.hline(9, 21, 6, rc("wood", 2))
    # Parchment playfield (`cream[3..5]`)
    for y in range(7, 16):
        for x in range(9, 22):
            if y == 11:
                # Center battlefield dividing line
                cv.px(x, y, rc("wood", 2 if x % 2 == 0 else 3))
            else:
                lit = 5 if (x + y) < 28 else 4
                if (x + y) % 5 == 0:
                    lit -= 1
                cv.px(x, y, rc("cream", lit))

    # Top Player (Northern Realms Blue): 3 cards in ranged/melee rows (y=7..9) + top draw deck
    _draw_gwent_card(cv, 10, 7, "blue", hero=False)
    _draw_gwent_card(cv, 13, 7, "blue", hero=True)   # Golden Hero card!
    _draw_gwent_card(cv, 16, 8, "blue", hero=False)
    # Top player's small blue-backed draw deck at x=19..20, y=7..9
    cv.rect(19, 7, 20, 9, rc("navy", 3))
    cv.px(19, 7, rc("blue", 4))
    cv.px(20, 9, rc("darkwood", 1))

    # Bottom Player (Redania / Nilfgaard Crimson): 3 cards in melee/siege rows (y=12..14) + deck
    _draw_gwent_card(cv, 10, 12, "red", hero=True)   # Golden Hero card!
    _draw_gwent_card(cv, 13, 12, "red", hero=False)
    _draw_gwent_card(cv, 16, 13, "red", hero=False)
    # Bottom player's stacked crimson-backed draw deck at x=19..20, y=12..15
    cv.rect(19, 12, 20, 14, rc("maple", 3))
    cv.px(19, 12, rc("red", 4))
    cv.px(20, 13, rc("yellow", 4))  # tiny gold sun/crest dot (zero letters!)
    cv.hline(19, 20, 15, rc("cream", 3))  # visible card stack thickness!

    # Two Round Score Gem Tokens on left track (x=6..7, y=8..9 & y=13..14)
    # Brass bezel sockets
    cv.rect(6, 8, 7, 9, rc("yellow", 2))
    cv.px(6, 8, rc("glass", 6))  # Top player's lit cyan/crystal round gem
    cv.px(7, 8, rc("glass", 4))
    cv.rect(6, 13, 7, 14, rc("yellow", 2))
    cv.px(6, 13, rc("red", 5))   # Bottom player's lit ruby life gem
    cv.px(7, 13, rc("red", 3))

    # 4. Stack of Wagered Gold Crowns at front-left (x=4..6, y=13..16)
    cv.px(6, 16, rc("wood", 2))  # contact shadow on table
    cv.rect(4, 14, 5, 16, rc("yellow", 3))
    cv.px(4, 14, rc("yellow", 5))
    cv.px(5, 14, rc("yellow", 4))
    cv.px(5, 16, rc("orange", 2))
    # Second loose gold coin beside stack
    cv.px(6, 15, rc("yellow", 5))
    cv.px(7, 15, rc("yellow", 3))

    # 5. Frothy Pewter Ale Tankard at front-right (x=23..27, y=11..16)
    # Contact shadow on tabletop
    cv.hline(24, 27, 16, rc("wood", 1))
    # Cylindrical pewter body (x=23..26, y=12..16) + side handle (x=27, y=13..15)
    for y in range(12, 16):
        cv.px(23, y, rc("steel", 5 if y < 15 else 4))
        cv.px(24, y, rc("steel", 4 if y != 14 else 5))
        cv.px(25, y, rc("steel", 2))
        cv.px(26, y, rc("steel", 1))
    cv.hline(23, 26, 16, rc("steel", 0))
    # Pewter hoop bands
    cv.hline(23, 25, 13, rc("steel", 3))
    cv.px(23, 13, rc("steel", 6))
    # Handle on right
    cv.px(27, 13, rc("steel", 3))
    cv.px(27, 14, rc("steel", 2))
    cv.px(27, 15, rc("steel", 1))
    # Snowy overflowing tavern ale foam head (x=23..26, y=10..12)
    cv.hline(23, 26, 11, rc("white", 6))
    cv.px(24, 10, rc("white", 6))
    cv.px(25, 10, rc("cream", 6))
    cv.px(26, 11, rc("cream", 5))
    cv.px(24, 12, rc("white", 5))  # 1px foam drip over rim!

    # 6. Brass Candle Saucer & Melted Wax Stub at upper-left (x=4..6, y=6..9)
    # Placed at upper-left so candle & frothy pewter tankard (front-right) each read cleanly!
    cv.hline(4, 6, 9, rc("yellow", 2))
    cv.px(4, 9, rc("yellow", 4))
    cv.px(6, 9, rc("wood", 1))
    # Cream beeswax candle column (x=5, y=6..8) + melted wax drip
    cv.px(5, 8, rc("cream", 4))
    cv.px(5, 7, rc("cream", 5))
    cv.px(5, 6, rc("cream", 6))
    cv.px(4, 8, rc("cream", 5))  # wax drip

    # Small folded tavern napkin / wooden dice cup at upper-right (x=24..26, y=6..8)
    cv.rect(24, 6, 26, 8, rc("darkwood", 2))
    cv.px(24, 6, rc("cedar", 4))
    cv.px(25, 6, rc("wood", 4))
    cv.px(26, 8, rc("wood", 0))

    return cv


def build_gwent_tavern_table() -> list[Canvas]:
    """8-frame tavern_cards tavern table with warmly flickering brass candle, gem pulse & coin glint."""
    base = _draw_gwent_table_base()
    frames: list[Canvas] = []
    n_frames = 8

    # Subtle 8-frame candle tip sway & height pattern above wick at (5, 5)
    sway_dx = [0, 0, 1, 0, 0, -1, 0, 0]
    tall_f = [1, 1, 0, 1, 2, 1, 0, 1]

    for f in range(n_frames):
        cv = base.clone()
        dx = sway_dx[f]
        extra = tall_f[f]

        # Warm flickering candle flame above wick at (5, 5)
        cv.px(5, 5, rc("yellow", 5))
        cv.px(5 + dx, 4, rc("yellow", 4 if extra == 0 else 5))
        cv.px(5 + dx, 3, rc("orange", 4 if extra >= 1 else 3))
        if extra == 2:
            cv.px(5 + dx, 2, rc("red", 3))
        # Soft warm halo pixel beside flame base on wide flicker frames
        if f in (1, 4):
            cv.px(4, 5, rc("orange", 4))
        elif f in (2, 6):
            cv.px(6, 5, rc("orange", 3))

        # Warm golden bounce-light breathing on nearby oak tabletop & left board edge
        if f in (0, 1, 4, 5):
            cv.px(7, 6, rc("cedar", 6))
            cv.px(7, 7, rc("cedar", 5))
            cv.px(9, 7, rc("cream", 6))  # warm catchlight on upper-left parchment corner

        # Subtle magical/crystalline pulse on the two tavern_cards round gems
        if f in (2, 3):
            cv.px(6, 8, rc("white", 6))
        elif f in (6, 7):
            cv.px(6, 13, rc("pink", 5))

        # Brief crisp coin glint on the wagered grand_city gold crowns on frame 5
        if f == 5:
            draw_sparkle(cv, 4, 14, 1, core=rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. bd-v4-norse-longship-prow (4x2 = 64x32px, 8 frames, WATER SURFACE!)
#    CRITICAL: NO dark land shadow! Transparent outside hull & water ripples!
# ==============================================================================


def _draw_skellige_shield(
    cv: Canvas,
    cx: int,
    cy: int,
    ramp_a: str,
    ramp_b: str,
    *,
    pattern: str = "quartered",
) -> None:
    """Draw a 7x7 painted Norse roundshield hung on the longship gunwale with iron boss."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 > 11:
                continue
            x, y = cx + dx, cy + dy
            if d2 >= 8:
                # Riveted iron/wood shield rim (sunlit top-left, dark steel/wood bottom-right)
                if dx <= 0 and dy <= 0:
                    cv.px(x, y, rc("steel", 4))
                elif dy >= 2:
                    cv.px(x, y, rc("wood", 0))
                else:
                    cv.px(x, y, rc("steel", 1))
            elif d2 <= 1:
                # Central domed iron umbo boss
                if dx <= 0 and dy <= 0:
                    cv.px(x, y, rc("white", 6) if (dx == 0 and dy == -1) else rc("steel", 5))
                else:
                    cv.px(x, y, rc("steel", 2))
            else:
                lit = 1 if (dx + dy < 0) else (0 if dy <= 1 else -1)
                if pattern == "quartered":
                    use_a = (dx < 0 and dy < 0) or (dx >= 0 and dy >= 0)
                else:
                    use_a = (dx + dy) % 2 == 0 if pattern == "gyronny" else (dy <= 0)
                rmp = ramp_a if use_a else ramp_b
                cv.px(x, y, rc(rmp, max(2, min(5, 4 + lit))))


def _render_longship_hull(prow_dy: int, stern_dy: int) -> tuple[Canvas, list[int]]:
    """Sculpt the 3/4 norse_isles raid longship (`64x32`) with smooth pitch interpolation
    between `prow_dy` (left) and `stern_dy` (right). Returns `(hull_canvas, waterline_by_x)`.
    Strictly ZERO land shadow — transparent everywhere outside ship timber!
    """
    cv = Canvas(64, 32)
    waterline_y = [-1] * 64

    def y_shift(x: int) -> int:
        t = max(0.0, min(1.0, (x - 10) / 46.0))
        return int(round(prow_dy * (1.0 - t) + stern_dy * t))

    # 1. Sweeping 3/4 Hull Geometry (`x=11..56`):
    #    - Far (starboard) gunwale rail (`far_y`, visible behind interior deck!)
    #    - Interior planked deck & thwarts (`far_y+1 .. near_y-1`)
    #    - Near (port) gunwale & 4 overlapping clinker oak strakes (`near_y .. keel_y`)
    for x in range(11, 57):
        u = (x - 34.0) / 23.0  # -1.0 at bow -> +1.0 at stern
        curve = u * u
        ys = y_shift(x)

        far_y = int(round(12.2 - 2.8 * curve)) + ys
        near_y = int(round(16.6 - 2.2 * curve)) + ys
        keel_y = int(round(24.6 - 3.6 * (u ** 4))) + ys
        waterline_y[x] = keel_y

        # Far (starboard) gunwale rail (sunlit oak cap + dark inner shadow)
        cv.px(x, far_y - 1, rc("wood", 1))
        cv.px(x, far_y, rc("cedar", 5 if x < 42 else 4))

        # Recessed 3/4 interior deck & rowing thwarts (benches every 7px)
        is_thwart = (x in (20, 21, 27, 28, 34, 35, 41, 42)) and (18 <= x <= 45)
        for y in range(far_y + 1, near_y):
            if is_thwart and y <= far_y + 3:
                cv.px(x, y, rc("cedar", 4 if y == far_y + 1 else 3))
            elif y == far_y + 1:
                cv.px(x, y, rc("darkwood", 1))  # interior shadow under far rail
            else:
                cv.px(x, y, rc("darkwood", 3 if (x + y) % 3 != 0 else 2))

        # Near (port) gunwale cap rail
        cv.px(x, near_y, rc("cedar", 5 if x < 45 else 4))

        # Overlapping clinker-built oak hull strakes (`near_y + 1 .. keel_y`)
        hull_h = max(1, keel_y - near_y)
        for dy_s in range(1, hull_h + 1):
            y = near_y + dy_s
            if y == keel_y:
                # Material-native dark wet oak waterline contour (NO black #000000!)
                cv.px(x, y, rc("wood", 0))
                continue
            strake_idx = dy_s // 2
            strake_rem = dy_s % 2
            # Sunlit strake upper bevel vs lap-joint shadow + iron clinker rivets
            shade_bias = -1 if x > 46 else (1 if x < 24 else 0)
            if strake_rem == 1:
                ci = max(2, min(5, 4 + shade_bias - (strake_idx // 2)))
                if x % 4 == 0:
                    cv.px(x, y, rc("steel", 3 if ci >= 4 else 2))  # clinker rivet dot!
                else:
                    cv.px(x, y, rc("wood", ci))
            else:
                ci = max(1, min(4, 2 + shade_bias - (strake_idx // 3)))
                cv.px(x, y, rc("darkwood", ci))

    # 2. Interior Deck Props: Stowed Mast + Furled Striped Sail & Jarl's Shaggy Fur Pelt
    for x in range(21, 47):
        ys = y_shift(x)
        # Horizontal ash mast & spar stowed along centerline (`y = 13..14 + ys`)
        if 23 <= x <= 44:
            # Rolled red-and-cream Norse sail lashed to spar
            stripe_red = ((x - 23) // 3) % 2 == 0
            rmp = "red" if stripe_red else "cream"
            cv.px(x, 13 + ys, rc(rmp, 4 if stripe_red else 5))
            cv.px(x, 14 + ys, rc(rmp, 2 if stripe_red else 3))
            if (x - 23) % 6 == 2:
                cv.px(x, 13 + ys, rc("straw", 4))  # rope tie
        else:
            cv.px(x, 13 + ys, rc("cedar", 5))
            cv.px(x, 14 + ys, rc("wood", 3))

    # Shaggy bear/wolf fur pelt draped over aft bench (`x=46..52`)
    for x in range(46, 53):
        ys = y_shift(x)
        for dy_f in range(0, 4):
            h = hash2d(x, dy_f, 811)
            fy = 12 + dy_f + ys
            if dy_f == 0:
                cv.px(x, fy, rc("cha", 5 if (h & 1) else 4))
            elif dy_f <= 2:
                cv.px(x, fy, rc("cha", 3 + (h % 2)))
            else:
                cv.px(x, fy, rc("cha", 1))

    # 3. Sweeping S-Curved Oak Stempost & Fierce Carved Dragon-Head Figurehead (`x=3..15, y=2..24`)
    bp = prow_dy
    # Curved oak stempost rising from forward keel (12, 23+bp) up through neck (9..11, 8..16+bp)
    stem_pts = [
        (13, 23, 3), (12, 22, 3), (11, 20, 3), (10, 18, 3),
        (9, 16, 3), (9, 14, 3), (9, 12, 3), (10, 10, 3), (10, 8, 3),
    ]
    for sx, sy0, w_s in stem_pts:
        for wy in range(sy0 - 1, sy0 + 2):
            yy = wy + bp
            cv.px(sx - 1, yy, rc("wood", 1))
            cv.px(sx, yy, rc("cedar", 5))
            cv.px(sx + 1, yy, rc("wood", 4))
            cv.px(sx + 2, yy, rc("darkwood", 1))
            if sy0 >= 19:
                waterline_y[sx] = max(waterline_y[sx], yy)
                waterline_y[sx - 1] = max(waterline_y[sx - 1], yy)

    # Brass/gold Norse rune-band collar at dragon throat (x=9..12, y=10+bp)
    cv.hline(9, 12, 10 + bp, rc("yellow", 4))
    cv.px(9, 10 + bp, rc("yellow", 5))
    cv.px(12, 10 + bp, rc("yellow", 2))

    # Serrated dorsal neck crest spines along back of dragon neck (x=12..13, y=5..13+bp)
    for cy_sp in (5, 7, 9, 11, 13):
        cv.px(12, cy_sp + bp, rc("cedar", 5))
        cv.px(13, cy_sp + bp, rc("wood", 3))
        cv.px(13, cy_sp + 1 + bp, rc("wood", 0))

    # Carved Dragon Head facing LEFT (`x=3..12, y=2..9 + bp`)
    # Swept-back horns / ear-crest (`x=9..14, y=2..4 + bp`)
    cv.line(9, 4 + bp, 13, 2 + bp, rc("cedar", 5))
    cv.line(10, 5 + bp, 14, 3 + bp, rc("wood", 3))
    cv.px(14, 2 + bp, rc("cedar", 6))
    cv.px(13, 3 + bp, rc("wood", 1))

    # Upper snout, brow ridge & glaring golden eye (`x=4..11, y=4..6 + bp`)
    cv.hline(6, 11, 4 + bp, rc("wood", 1))
    cv.hline(5, 11, 5 + bp, rc("cedar", 5))
    cv.px(4, 5 + bp, rc("cedar", 6))   # upturned snout tip
    cv.px(3, 6 + bp, rc("wood", 2))
    cv.hline(4, 11, 6 + bp, rc("wood", 4))
    cv.px(8, 5 + bp, rc("yellow", 5))  # glaring amber-gold dragon eye!
    cv.px(9, 5 + bp, rc("red", 3))

    # Open snarling jaws, sturdy jaw hinge, sharp white fangs & crimson tongue (`x=4..11, y=7..9 + bp`)
    cv.rect(9, 7 + bp, 11, 9 + bp, rc("wood", 4))
    cv.px(11, 7 + bp, rc("wood", 2))
    cv.px(5, 7 + bp, rc("cream", 6))   # upper fang
    cv.px(7, 7 + bp, rc("cream", 5))   # rear fang
    cv.px(4, 7 + bp, rc("red", 4))     # forked crimson tongue flickering out!
    cv.px(3, 7 + bp, rc("red", 3))
    cv.px(6, 8 + bp, rc("cream", 6))   # lower fang
    # Carved lower jawbone
    cv.hline(5, 10, 8 + bp, rc("cedar", 4))
    cv.hline(5, 11, 9 + bp, rc("wood", 1))
    cv.px(4, 8 + bp, rc("cedar", 5))

    # 4. High Upswept Carved Dragon-Tail Sternpost & Steerboard Rudder (`x=53..60, y=5..24`)
    sp = stern_dy
    stern_pts = [
        (54, 22), (55, 20), (56, 18), (57, 16), (58, 14),
        (58, 12), (58, 10), (57, 8), (56, 7), (55, 7), (55, 8),
    ]
    for idx_p, (sx, sy0) in enumerate(stern_pts):
        yy = sy0 + sp
        cv.px(sx - 1, yy, rc("cedar", 5 if idx_p >= 4 else 4))
        cv.px(sx, yy, rc("wood", 4 if idx_p < 7 else 5))
        cv.px(sx + 1, yy, rc("wood", 0))
        if sy0 >= 19:
            waterline_y[sx] = max(waterline_y[sx], yy)
    # Spiral carved finial highlight on sternpost curl (`x=54..57, y=6..9 + sp`)
    cv.px(56, 6 + sp, rc("wood", 1))
    cv.px(55, 6 + sp, rc("cedar", 6))
    cv.px(54, 7 + sp, rc("cedar", 5))
    cv.px(54, 8 + sp, rc("yellow", 4))  # gilded spiral center boss

    # Quarter rudder (*steerboard*) strapped to aft-right hull (`x=52..56, y=15..25 + sp`)
    cv.line(52, 15 + sp, 55, 24 + sp, rc("cedar", 4))
    cv.line(53, 15 + sp, 56, 24 + sp, rc("wood", 2))
    cv.line(54, 16 + sp, 57, 23 + sp, rc("wood", 0))
    cv.hline(52, 54, 18 + sp, rc("steel", 4))  # iron rudder strap

    # 5. Stowed Diagonal Oar Blades/Shafts & 5 Overlapping Painted norse_isles Roundshields!
    shield_specs = [
        (19, "red", "cream", "quartered"),
        (26, "blue", "yellow", "quartered"),
        (33, "teal", "white", "quartered"),
        (40, "red", "yellow", "gyronny"),
        (47, "blue", "cream", "quartered"),
    ]
    # Angled ash oars extending slightly down-right below the shield line
    for ox in (22, 29, 36, 43):
        oys = y_shift(ox)
        cv.line(ox, 18 + oys, ox + 3, 22 + oys, rc("cedar", 4))
        cv.line(ox, 19 + oys, ox + 3, 23 + oys, rc("wood", 1))

    # Hung painted shields along near gunwale
    for scx, rmp_a, rmp_b, pat in shield_specs:
        sys_off = y_shift(scx)
        u = (scx - 34.0) / 23.0
        scy = int(round(17.5 - 2.0 * (u * u))) + sys_off
        _draw_skellige_shield(cv, scx, scy, rmp_a, rmp_b, pattern=pat)

    return cv, waterline_y


def build_skellige_longship_prow() -> list[Canvas]:
    """8-frame norse_isles Norse dragon longship on WATER SURFACE (NO dark land shadow!)."""
    frames: list[Canvas] = []
    n_frames = 8

    # Gentle 0..1px Norse sea swell rocking between prow and stern across 8 frames
    prow_pitch = [0, 0, 1, 1, 1, 0, 0, 0]
    stern_pitch = [1, 0, 0, 0, 1, 1, 1, 1]

    for f in range(n_frames):
        p_dy = prow_pitch[f]
        s_dy = stern_pitch[f]
        ship_cv, waterline_y = _render_longship_hull(p_dy, s_dy)

        cv = Canvas(64, 32)
        phase = 2.0 * math.pi * (f / n_frames)

        # 1. Behind-hull far wake & bow-spray mist (water colors ONLY: white / glass / teal)
        bow_splash_up = 1 if p_dy == 1 else 0
        # Crisp curling whitecap bow wave ahead of & hugging the cutwater (x=3..14)
        bow_base_y = 23 + p_dy
        for bx in range(4, 14):
            t_b = (13 - bx) / 9.0
            wy = bow_base_y + int(round(math.sin(phase - bx * 0.6) * 0.8)) - (1 if bx in (8, 9, 10) else 0)
            if bx >= 7:
                cv.px(bx, wy, rc("white", 6))
                cv.px(bx, wy + 1, rc("glass", 6))
                cv.px(bx, wy + 2, rc("teal", 3))
            elif (bx + f) % 3 != 0:
                # Forward-breaking foam tongue on water surface
                cv.px(bx, wy + 1, rc("glass", 5 if bx > 5 else 4))
                if bx >= 5 and f in (2, 3, 4):
                    cv.px(bx, wy, rc("white", 5))

        # 2. Blit the crisp clinker oak longship hull
        cv.blit(ship_cv, 0, 0)

        # 3. Animated foamy waterline collar & traveling hull wave crests (`x=11..57`)
        for x in range(11, 57):
            wy = waterline_y[x]
            if wy < 0:
                continue
            wave_v = math.sin(phase - x * 0.34)
            if wave_v > 0.42:
                # Foamy whitecap crest lapping against lower oak strake
                cv.px(x, wy, rc("white", 6 if wave_v > 0.75 else 5))
                cv.px(x, wy + 1, rc("glass", 5))
                if (x + f) % 2 == 0 and wy + 2 < 31:
                    cv.px(x, wy + 2, rc("teal", 3))
            elif wave_v > -0.25:
                cv.px(x, wy + 1, rc("glass", 6 if wave_v > 0.1 else 5))
                cv.px(x, wy + 2, rc("teal", 4 if wave_v > 0.1 else 3))
            else:
                # Turquoise water trough hugging keel (still crisp binary alpha, zero shadow!)
                cv.px(x, wy + 1, rc("teal", 3))

        # Extra energetic bow-wave curl & sea-spray droplets when prow dips into wave (`f=2,3,4`)
        cv.px(9, 22 + p_dy, rc("white", 6))
        cv.px(10, 22 + p_dy, rc("white", 6))
        cv.px(11, 23 + p_dy, rc("glass", 6))
        if bow_splash_up:
            cv.px(7, 20 + p_dy, rc("white", 6))
            cv.px(8, 21 + p_dy, rc("glass", 6))
            if f == 3:
                cv.px(6, 19 + p_dy, rc("glass", 5))

        # 4. V-shaped trailing stern wake ripples (`x=55..62, y=22..28`)
        stern_wy = 22 + s_dy
        for dx_w in range(1, 8):
            wx = 55 + dx_w
            if wx >= 63:
                break
            rip = math.sin(phase - dx_w * 0.85)
            uy = stern_wy - (dx_w // 3)
            ly = stern_wy + 2 + (dx_w // 3)
            if rip > 0.15:
                cv.px(wx, uy, rc("glass", 6 if dx_w <= 3 else 5))
                cv.px(wx, ly, rc("white", 5) if dx_w <= 3 else rc("glass", 5))
            elif rip > -0.35 and dx_w <= 5:
                cv.px(wx, ly, rc("teal", 4))
                cv.px(wx, uy + 1, rc("teal", 3))

        # Detached shimmering wake ripple dashes below hull (`y=27..29`)
        for rx_base in (18, 30, 44):
            rx = rx_base + ((f // 2) % 3)
            ry = 27 + ((rx_base // 14) % 2)
            cv.px(rx, ry, rc("glass", 5))
            cv.px(rx + 1, ry, rc("white", 5) if (f + rx_base) % 2 == 0 else rc("glass", 6))
            cv.px(rx + 2, ry, rc("teal", 3))

        frames.append(cv)

    return frames


# ==============================================================================
# Entry Point
# ==============================================================================


def build_all() -> None:
    save_png_kit("bd-v4-battlefield-swords", build_battlefield_swords(), rep_frame=2)
    save_png_kit("bd-v4-siege-barricade", build_siege_barricade(), rep_frame=0)
    save_png_kit("bd-v4-pyre-stakes", build_pyre_stakes(), rep_frame=2)
    save_png_kit("bd-v4-tavern-card-table", build_gwent_tavern_table(), rep_frame=2)
    save_png_kit("bd-v4-norse-longship-prow", build_skellige_longship_prow(), rep_frame=2)


if __name__ == "__main__":
    build_all()
