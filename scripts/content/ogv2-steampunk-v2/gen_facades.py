#!/usr/bin/env python3
"""Track 3: 18 Swappable Steampunk Façade & Roof Addon Stamps for steampunk-ogv2-v2.

Outputs into tiledata/steampunk-ogv2-v2/modular/:
  Windows (4):
    1. sp-v2-win-factory-arch.png      (16x32, y=0..3 & y=24..31 transparent -> plinth & eave safe!)
    2. sp-v2-win-victorian-sash.png    (16x32, y=0..3 & y=24..31 transparent -> plinth & eave safe!)
    3. sp-v2-win-brass-clock.png       (32x32, y=0..3 & y=24..31 transparent -> astronomical gear clock!)
    4. sp-v2-win-brass-porthole.png    (16x16, y=0..4 transparent, y=5..15 riveted brass porthole!)
  Shop Bays (4):
    5. sp-v2-bay-clockmaker.png        (32x32, gears, pocket-watches & escapement)
    6. sp-v2-bay-automaton.png         (32x32, brass automaton bust & cyan blueprints)
    7. sp-v2-bay-apothecary.png        (32x32, sparking Tesla coil & glowing alchemical vials)
    8. sp-v2-bay-bakery.png            (32x32, warm Victorian pie & copper steam coffee urn shopfront)
  Doors (4):
    9. sp-v2-door-iron-double.png      (32x32, riveted factory/station double doors)
   10. sp-v2-door-victorian-pub.png    (32x32, carved mahogany & etched-glass double pub doors)
   11. sp-v2-door-shop-brass.png       (16x32, single shop door with brass fanlight transom)
   12. sp-v2-door-arcade-glass.png     (32x32, full wrought-copper spandrel glass double doors)
  Roof/Wall Mechanical Addons (6):
   13. sp-v2-roof-dormer.png           (16x32, 3/4 copper/slate steampunk dormer)
   14. sp-v2-roof-smokestack-brick.png (16x32, tall banded brick chimney + dark smoke puff collar)
   15. sp-v2-roof-exhaust-brass.png    (16x32, twin brass/copper steam exhaust pipes)
   16. sp-v2-wall-steam-pipe.png       (16x32, vertical copper steam pipe + brass pressure gauge)
   17. sp-v2-turret-belfry-copper.png  (48x64, 3-face octagonal Gothic-Victorian clock/bell turret)
   18. sp-v2-sign-gear-hanging.png     (16x16, flush-mounted wrought-iron & brass gear pub/guild sign)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RAMPS, RGBA, TRANSPARENT, hash2d, save_png  # noqa: E402


def _tex(x: int, y: int, base_idx: int, seed: int = 1, ramp: str = "stone") -> RGBA:
    h = hash2d(x, y, seed)
    max_i = len(RAMPS[ramp]) - 1
    delta = 1 if (h & 15) == 0 else (-1 if (h & 15) == 1 else 0)
    return R(ramp, max(0, min(max_i, base_idx + delta)))


def _draw_stone_threshold(cv: Canvas, x0: int, x1: int, y0: int = 29, metal_lip: bool = False) -> None:
    """Grounded 3/4 stone/steel threshold step spanning [x0..x1] across y0..y0+2."""
    w = x1 - x0 + 1
    cv.set(x0, y0, R("kuro", 0))
    cv.set(x1, y0, R("kuro", 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / max(1, w - 1)
        if metal_lip and (x % 4 == 1):
            cv.set(x, y0, R("yellow", 4 if u < 0.6 else 3))
        else:
            cv.set(x, y0, R("stone", 6 if u < 0.45 else (5 if u < 0.82 else 4)))
    cv.set(x0, y0 + 1, R("kuro", 0))
    cv.set(x1, y0 + 1, R("kuro", 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / max(1, w - 1)
        idx = 4 if u < 0.55 else (3 if u < 0.85 else 2)
        if (x - x0) in (w // 3, (2 * w) // 3):
            idx = max(1, idx - 2)
        cv.set(x, y0 + 1, R("pavement" if metal_lip else "stone", idx))
    for x in range(x0, x1 + 1):
        cv.set(x, y0 + 2, R("kuro", 0))


# =============================================================================
# 1. sp-v2-win-factory-arch.png (16x32)
#    CRITICAL: y=0..3 transparent (eave shadow), y=4..23 window+sill (clears plinth!)
# =============================================================================
def gen_win_factory_arch() -> Canvas:
    cv = Canvas(16, 32)
    arch_bounds: dict[int, tuple[int, int]] = {
        4: (5, 10),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
    }
    for y in range(8, 22):
        arch_bounds[y] = (3, 12)

    # Riveted cast-iron & brick segmental arch surround
    for y, (xl, xr) in arch_bounds.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 4:
                cv.set(x, y, R("kuro", 0))
            elif y <= 6:
                # Brick/stone arch voussoirs + brass keystone at x=7..8
                if x in (7, 8):
                    cv.set(x, y, R("yellow", 4 if x == 7 else 3))
                else:
                    cv.set(x, y, R("steel", 4 if x < 8 else 2))
            else:
                cv.set(x, y, R("steel", 4 if x == 4 else 2))

    # 3x3 iron-mullioned glowing factory glass (x=5..10, y=7..21)
    for y in range(7, 22):
        gl, gr = (6, 9) if y == 7 else (5, 10)
        for x in range(gl, gr + 1):
            if x in (7, 8) and y == 7:
                c = R("kuro", 1)
            elif x == 7 or y in (11, 16):
                # Crisp dark cast-iron muntin bars
                c = R("kuro", 1)
            else:
                # Warm amber workshop/furnace glow + upper specular glint
                if (x, y) in ((5, 8), (6, 8), (5, 9)):
                    c = R("cream", 6)
                elif y <= 10:
                    c = R("yellow", 5 if x < 7 else 4)
                elif y <= 15:
                    c = R("yellow", 5) if (x in (6, 9)) else R("orange", 4)
                else:
                    c = R("orange", 4 if x < 8 else 3)
            cv.set(x, y, c)

    # Riveted stone & steel sill at y=22..23, x=2..13 (ends cleanly at y=23!)
    cv.set(2, 22, R("kuro", 0))
    cv.set(13, 22, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 22, R("stone", 6 if x < 9 else 4))
    cv.set(2, 23, R("kuro", 0))
    cv.set(13, 23, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 23, R("pavement", 3 if x < 9 else 1))
    return cv


# =============================================================================
# 2. sp-v2-win-victorian-sash.png (16x32)
#    CRITICAL: y=0..3 transparent, y=4..23 brass-trimmed sash + sill (clears plinth!)
# =============================================================================
def gen_win_victorian_sash() -> Canvas:
    cv = Canvas(16, 32)
    # Moulded stone & brass cornice hood (y=4..6, x=2..13)
    cv.set(2, 4, R("kuro", 0))
    cv.set(13, 4, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 4, R("stone", 6 if x < 9 else 5))
    for x in range(2, 14):
        if x in (2, 13):
            cv.set(x, 5, R("kuro", 0))
            cv.set(x, 6, R("kuro", 0))
        else:
            cv.set(x, 5, R("yellow", 5 if x in (7, 8) else 4) if x < 10 else R("orange", 3))
            cv.set(x, 6, R("darkwood", 1))

    # Polished mahogany & brass outer sash casing (x=3..12, y=7..21)
    cv.fill_rect(3, 7, 10, 15, R("darkwood", 1))
    cv.vline(3, 7, 21, R("kuro", 0))
    cv.vline(12, 7, 21, R("kuro", 0))
    cv.vline(4, 7, 21, R("yellow", 4))
    cv.vline(11, 7, 21, R("orange", 3))

    # Double-hung glazed panes (x=5..10, y=7..13 upper sash, y=15..21 lower sash)
    for y in range(7, 22):
        if y == 14:
            # Brass meeting rail + central sash latch
            for x in range(4, 12):
                cv.set(x, y, R("yellow", 5 if x in (7, 8) else 4))
            continue
        for x in range(5, 11):
            if x == 7 and y < 14:
                cv.set(x, y, R("darkwood", 2))
                continue
            if (x, y) in ((5, 8), (6, 8), (5, 9)):
                c = R("coolwhite", 5)
            elif y < 14:
                c = R("glass", 5 if x < 8 else 4) if y < 11 else R("yellow", 4)
            else:
                c = R("cream", 6) if (x == 6 and y == 17) else (R("yellow", 5) if y < 19 else R("orange", 4))
            cv.set(x, y, c)

    # Projecting 3/4 carved stone sill (y=22..23, x=2..13 — stops at y=23!)
    cv.set(2, 22, R("kuro", 0))
    cv.set(13, 22, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 22, R("stone", 6 if x < 9 else 4))
    cv.set(2, 23, R("kuro", 0))
    cv.set(13, 23, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 23, R("stone", 3 if x < 9 else 1))
    return cv


# =============================================================================
# 3. sp-v2-win-brass-clock.png (32x32)
#    Illuminated Victorian astronomical gear clockface!
#    CRITICAL: Centered at (15.5, 13.5), r <= 9.8 -> x=5..26, y=4..23 (clears eave & plinth!)
# =============================================================================
def gen_win_brass_clock() -> Canvas:
    cv = Canvas(32, 32)
    cx, cy = 15.5, 13.5

    for y in range(4, 24):
        for x in range(5, 27):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 9.9:
                continue

            light_dot = (-dx * 0.72 - dy * 0.69) / max(0.001, r)

            if r >= 8.9:
                cv.set(x, y, R("kuro", 0))
            elif r >= 7.1:
                # Heavy riveted brass bezel ring
                ang = math.atan2(dy, dx)
                rivet = abs(((ang / math.pi) * 4.0) - round((ang / math.pi) * 4.0)) < 0.12 and 7.6 <= r <= 8.4
                if rivet:
                    cv.set(x, y, R("white", 6) if light_dot > 0 else R("yellow", 5))
                elif light_dot > 0.35:
                    cv.set(x, y, R("yellow", 5))
                elif light_dot > -0.2:
                    cv.set(x, y, R("yellow", 4))
                else:
                    cv.set(x, y, R("orange", 3 if light_dot > -0.6 else 2))
            elif r >= 6.3:
                # Inner dark iron shadow rim
                cv.set(x, y, R("kuro", 1 if light_dot > 0 else 0))
            else:
                # Illuminated warm opal-glass astronomical dial
                if 3.2 <= r <= 4.1:
                    # Concentric inner brass astronomical gear ring
                    ang = math.atan2(dy, dx)
                    tooth = int(((ang + math.pi) / (2 * math.pi)) * 12) % 2 == 0
                    cv.set(x, y, R("orange", 4 if tooth else 3))
                elif r >= 5.2 and (abs(dx) < 0.7 or abs(dy) < 0.7 or abs(abs(dx) - abs(dy)) < 0.65):
                    # Crisp dark hour tick marks (zero text/digits!)
                    cv.set(x, y, R("kuro", 2))
                else:
                    cv.set(x, y, R("cream", 6) if light_dot > 0.15 else (R("yellow", 5) if r < 3.2 else R("cream", 5)))

    # Crisp dark iron clock hands (~10:10 Victorian watchmaker angle) + gleaming brass center hub
    for hx, hy in ((14, 13), (13, 12), (12, 11)):  # Hour hand (upper-left)
        cv.set(hx, hy, R("kuro", 0))
    for mx, my in ((17, 13), (18, 12), (19, 11), (20, 10)):  # Minute hand (upper-right)
        cv.set(mx, my, R("kuro", 0))
    cv.vline(15, 9, 12, R("orange", 3))  # Delicate astronomical meridian pointer
    cv.fill_rect(15, 13, 2, 2, R("yellow", 5))
    cv.set(16, 14, R("orange", 4))
    return cv


# =============================================================================
# 4. sp-v2-win-brass-porthole.png (16x16)
#    CRITICAL: y=0..4 transparent, y=5..15 round riveted brass porthole!
# =============================================================================
def gen_win_brass_porthole() -> Canvas:
    cv = Canvas(16, 16)
    cx, cy = 7.5, 10.0
    for y in range(5, 16):
        for x in range(2, 14):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 5.35:
                continue
            if r >= 4.45:
                cv.set(x, y, R("kuro", 0))
            elif r >= 3.15:
                rivet = (x in (5, 10) and y in (6, 14)) or (x in (3, 12) and y == 10)
                if rivet:
                    cv.set(x, y, R("cream", 6) if x <= 7 else R("yellow", 5))
                elif dx + dy < 0:
                    cv.set(x, y, R("yellow", 5 if dx < 0 else 4))
                else:
                    cv.set(x, y, R("orange", 3 if dy < 2 else 2))
            else:
                if x == 7 or y == 10:
                    cv.set(x, y, R("kuro", 1))
                elif x <= 6 and y <= 9:
                    cv.set(x, y, R("cream", 6))
                else:
                    cv.set(x, y, R("yellow", 5 if y < 10 else 4))
    return cv


# =============================================================================
# Shared 3/4 Projecting Steampunk Bay Shopfront Shell (32x32) for all 6 Shop Bays
#   - y=0..3: 100% transparent (preserves 4px roof eave shadow!)
#   - y=4..7: 3/4 sloped enameled/copper/striped-awning bay hood
#   - y=8..9: Entablature / valance & gilded_brass bosses
#   - y=10..22: Angled 3/4 side panes + central showcase window (x=7..24)
#   - y=23..28: Carved sill & panelled wainscoting skirt
#   - y=29..31: Grounded 3/4 stone & brass threshold step
# =============================================================================
def _draw_bay_shell(
    cv: Canvas,
    *,
    hood_ramp: str,
    hood_rib_ramp: str,
    hood_rib_idx: tuple[int, int],
    frame_ramp: str,
    frame_idxs: tuple[int, int, int, int],
    skirt_panel_ramp: str,
    skirt_panel_idxs: tuple[int, int, int],
    sill_ramp: str = "portland_ivory",
    valance_color: RGBA | None = None,
    brass_accents: bool = True,
    stripe_hood_ramp: str | None = None,
    metal_threshold: bool = True,
) -> None:
    f_out, f_dark, f_mid, f_lit = frame_idxs
    max_hood = len(RAMPS[hood_ramp]) - 1
    max_stripe = (len(RAMPS[stripe_hood_ramp]) - 1) if stripe_hood_ramp else 0

    hood_spans = {4: (4, 27), 5: (3, 28), 6: (2, 29), 7: (1, 30)}
    for y, (xl, xr) in hood_spans.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 4:
                if y == 4 and xl < x < xr:
                    cv.set(x, y, R(hood_ramp, min(max_hood, max(2, max_hood - (3 if x < 18 else 5)))))
                else:
                    cv.set(x, y, R(frame_ramp, f_out))
                continue
            u = (x - xl) / max(1, xr - xl)
            use_stripe = stripe_hood_ramp is not None and ((x // 3) % 2 == 1)
            active_ramp = stripe_hood_ramp if use_stripe else hood_ramp
            rmax = max_stripe if use_stripe else max_hood
            hi = (
                min(rmax, rmax - (1 if y < 7 else 2)) if u < 0.22
                else min(rmax, rmax - 2) if u < 0.56
                else max(1, rmax - 4) if u < 0.82
                else max(1, rmax - 6)
            )
            c = R(active_ramp, hi)  # type: ignore[arg-type]
            if stripe_hood_ramp is None and x in (6, 11, 16, 20, 25) and y >= 5:
                c = R(hood_rib_ramp, hood_rib_idx[0] if x < 17 else hood_rib_idx[1])
            elif y == 7:
                c = R(active_ramp, max(1, hi - 1))  # type: ignore[arg-type]
            cv.set(x, y, c)

    for x in range(1, 31):
        if x in (1, 30):
            cv.set(x, 8, R(frame_ramp, f_out))
            cv.set(x, 9, R(frame_ramp, f_out))
            continue
        if x < 6:
            cv.set(x, 8, R(frame_ramp, f_lit))
            cv.set(x, 9, R(frame_ramp, f_mid))
        elif x > 25:
            cv.set(x, 8, R(frame_ramp, f_mid))
            cv.set(x, 9, R(frame_ramp, f_dark))
        else:
            cv.set(x, 8, valance_color if (valance_color and x % 2 == 0) else R(frame_ramp, f_lit))
            cv.set(x, 9, R(frame_ramp, f_dark if x in (2, 29) else f_mid))

    if brass_accents:
        for bx in (6, 15, 16, 25):
            cv.set(bx, 8, R("gilded_brass", 12 if bx < 20 else 9))

    for y in range(10, 23):
        cv.set(2, y, R(frame_ramp, f_out))
        cv.set(29, y, R(frame_ramp, f_out))
        cv.set(5, y, R(frame_ramp, f_lit))
        cv.set(6, y, R(frame_ramp, f_dark))
        cv.set(25, y, R(frame_ramp, f_mid))
        cv.set(26, y, R(frame_ramp, f_dark))
        cv.set(3, y, R("gaslight_amber", 11 if y > 12 else 9))
        cv.set(4, y, R("gilded_brass", 9 if y > 13 else 7))
        cv.set(27, y, R("gilded_brass", 7 if y > 12 else 5))
        cv.set(28, y, R("gilded_brass", 5 if y > 13 else 3))
        if y == 13:
            for sx, fi in ((3, f_mid), (4, f_mid), (27, f_dark), (28, f_dark)):
                cv.set(sx, y, R(frame_ramp, fi))

    cv.set(1, 23, R(sill_ramp, 2))
    cv.set(30, 23, R(sill_ramp, 0))
    max_sill = len(RAMPS[sill_ramp]) - 1
    for x in range(2, 30):
        idx = max_sill - 1 if x < 20 else (max_sill - 2 if x < 26 else max(2, max_sill - 5))
        cv.set(x, 23, R(sill_ramp, idx))

    p_sh, p_mid, p_hi = skirt_panel_idxs
    for y in range(24, 29):
        for x in range(2, 30):
            if x in (2, 29) or y == 28:
                cv.set(x, y, R(frame_ramp, f_out))
            elif x in (5, 6, 25, 26) or y == 24:
                cv.set(x, y, R(frame_ramp, f_lit if x == 5 else (f_mid if x < 25 else f_dark)))
            elif x in (3, 4):
                cv.set(x, y, R(skirt_panel_ramp, p_hi if y == 25 else p_mid))
            elif x in (27, 28):
                cv.set(x, y, R(skirt_panel_ramp, p_sh))
            elif x in (7, 15, 16, 24):
                cv.set(x, y, R(frame_ramp, f_mid if x < 20 else f_dark))
            else:
                cv.set(x, y, R(skirt_panel_ramp, p_hi if y == 25 else (p_mid if y == 26 else p_sh)))

    if brass_accents:
        for bx in (5, 15, 16, 25):
            cv.set(bx, 24, R("gilded_brass", 10 if bx < 20 else 8))

    _draw_stone_threshold(cv, 2, 29, 29, metal_lip=metal_threshold)


# =============================================================================
# 5. sp-v2-bay-clockmaker.png (32x32)
#    Royal cobalt_enamel + gilded_brass horologist bay with escapement gears & watches!
# =============================================================================
def gen_bay_clockmaker() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="cobalt_enamel",
        hood_rib_ramp="gilded_brass",
        hood_rib_idx=(11, 8),
        frame_ramp="cobalt_enamel",
        frame_idxs=(0, 3, 6, 9),
        skirt_panel_ramp="cobalt_enamel",
        skirt_panel_idxs=(4, 6, 8),
        sill_ramp="gilded_brass",
        valance_color=R("gilded_brass", 12),
        brass_accents=True,
    )
    # Warm walnut_burl & velvet horologist backdrop (x=7..24, y=10..22)
    for y in range(10, 23):
        for x in range(7, 25):
            if y == 10:
                cv.set(x, y, R("cobalt_enamel", 1))
            elif y >= 21:
                cv.set(x, y, R("walnut_burl", 8 if y == 21 else 5))
            else:
                cv.set(x, y, R("walnut_burl", 3 if (x + y) % 3 else 2))
    cv.set(8, 11, R("portland_ivory", 11))
    cv.set(9, 11, R("aether_cyan", 9))

    # LEFT (x=8..14, y=13..20): Large interlocking gilded_brass & burnished_copper gear wheels!
    gear_pts = [
        (10, 13), (11, 13),
        (9, 14), (10, 14), (11, 14), (12, 14),
        (8, 15), (9, 15), (12, 15), (13, 15),
        (8, 16), (9, 16), (12, 16), (13, 16),
        (9, 17), (10, 17), (11, 17), (12, 17),
        (10, 18), (11, 18),
    ]
    for gx, gy in gear_pts:
        cv.set(gx, gy, R("gilded_brass", 12 if gx <= 11 and gy <= 16 else 9))
    cv.fill_rect(10, 15, 2, 2, R("burnished_copper", 8))
    for gx in range(12, 16):
        for gy in range(17, 21):
            if gx in (12, 15) and gy in (17, 20):
                continue
            cv.set(gx, gy, R("burnished_copper", 9 if gy < 19 else 6))
    cv.set(13, 18, R("cobalt_enamel", 2))

    # CENTER (x=16..19, y=11..19): Two hanging gilded_brass pocket-watches on golden chains!
    for wx, wy_c in ((16, 15), (19, 17)):
        for cy_ch in range(11, wy_c - 1):
            cv.set(wx, cy_ch, R("gilded_brass", 8))
        cv.fill_rect(wx - 1, wy_c - 1, 3, 3, R("gilded_brass", 11))
        cv.set(wx, wy_c, R("gaslight_amber", 13))

    # RIGHT (x=21..23, y=12..20): Miniature teak grandfather clock & swinging gilded pendulum
    cv.fill_rect(21, 12, 3, 4, R("teak_varnish", 8))
    cv.set(22, 13, R("gaslight_amber", 13))
    cv.vline(22, 16, 19, R("gilded_brass", 9))
    cv.fill_rect(21, 19, 3, 2, R("gilded_brass", 12))
    return cv


# =============================================================================
# 6. sp-v2-bay-automaton.png (32x32)
#    Gleaming burnished_copper + aether_cyan inventor showcase!
# =============================================================================
def gen_bay_automaton() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="burnished_copper",
        hood_rib_ramp="gilded_brass",
        hood_rib_idx=(12, 8),
        frame_ramp="prussian_iron",
        frame_idxs=(0, 2, 5, 8),
        skirt_panel_ramp="burnished_copper",
        skirt_panel_idxs=(4, 6, 8),
        sill_ramp="pewter_zinc",
        valance_color=R("aether_cyan", 9),
        brass_accents=True,
    )
    # Tinted aether_cyan side panes
    for y in range(10, 23):
        if y != 13:
            cv.set(3, y, R("aether_cyan", 9 if y < 16 else 7))
            cv.set(4, y, R("aether_cyan", 6))
            cv.set(27, y, R("aether_cyan", 5))
            cv.set(28, y, R("prussian_iron", 3))

    # Deep Prussian inventor's workshop interior (x=7..24, y=10..22)
    for y in range(10, 23):
        for x in range(7, 25):
            cv.set(x, y, R("pewter_zinc", 6) if y >= 21 else R("prussian_iron", 2 if (x + y) % 4 == 0 else 1))
    cv.set(8, 11, R("aether_cyan", 11))

    # LEFT (x=8..10, y=12..20): Rolled luminous aether_cyan blueprint & copper tube
    cv.fill_rect(8, 12, 3, 6, R("stained_sapphire", 7))
    cv.vline(8, 12, 17, R("aether_cyan", 8))
    cv.set(9, 14, R("aether_cyan", 11))
    cv.set(10, 15, R("aether_cyan", 10))
    cv.set(9, 16, R("aether_cyan", 9))
    cv.fill_rect(8, 18, 3, 3, R("burnished_copper", 8))

    # CENTER (x=12..19, y=11..20): Burnished-Copper & Gilded-Brass Automaton Bust!
    cv.hline(14, 17, 11, R("gilded_brass", 12))
    cv.fill_rect(13, 12, 6, 4, R("burnished_copper", 9))
    cv.vline(13, 12, 14, R("gilded_brass", 11))
    cv.vline(18, 12, 15, R("burnished_copper", 5))
    cv.set(14, 13, R("aether_cyan", 11))
    cv.set(17, 13, R("aether_cyan", 11))
    cv.hline(15, 16, 15, R("burnished_copper", 4))
    cv.fill_rect(12, 16, 8, 4, R("burnished_copper", 8))
    cv.hline(12, 14, 16, R("gilded_brass", 11))
    cv.vline(19, 16, 19, R("burnished_copper", 4))
    cv.fill_rect(15, 17, 2, 2, R("aether_cyan", 10))  # glowing aether chest core!
    cv.hline(13, 18, 20, R("prussian_iron", 4))

    # RIGHT (x=21..23, y=14..20): Gilded flywheel & precision caliper on stand
    cv.stroke_rect(21, 14, 3, 4, R("gilded_brass", 10))
    cv.set(22, 15, R("aether_cyan", 9))
    cv.vline(22, 18, 20, R("pewter_zinc", 8))
    return cv


# =============================================================================
# 7. sp-v2-bay-apothecary.png (32x32)
#    british_racing_green + alchem_emerald + voltaic_violet glowing alchemical bay!
# =============================================================================
def gen_bay_apothecary() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="british_racing_green",
        hood_rib_ramp="gilded_brass",
        hood_rib_idx=(11, 8),
        frame_ramp="british_racing_green",
        frame_idxs=(0, 2, 5, 8),
        skirt_panel_ramp="glazed_emerald",
        skirt_panel_idxs=(4, 6, 8),
        sill_ramp="honey_bathstone",
        valance_color=R("alchem_emerald", 9),
        brass_accents=True,
    )
    for y in range(10, 23):
        for x in range(7, 25):
            cv.set(x, y, R("walnut_burl", 6) if y in (16, 22) else R("british_racing_green", 1 if y > 10 else 0))
    # Tinted alchem_emerald & voltaic_violet side panes
    for y in range(10, 23):
        if y != 13:
            cv.set(3, y, R("alchem_emerald", 9 if y < 16 else 7))
            cv.set(4, y, R("glazed_emerald", 7))
            cv.set(27, y, R("voltaic_violet", 7))
            cv.set(28, y, R("british_racing_green", 3))

    # CENTER (x=14..18, y=11..21): Sparking Burnished-Copper Tesla Coil!
    cv.fill_rect(14, 19, 5, 3, R("walnut_burl", 5))
    cv.hline(14, 18, 19, R("gilded_brass", 10))
    for cy_coil in range(14, 19):
        cv.hline(15, 17, cy_coil, R("burnished_copper", 9 if cy_coil % 2 == 0 else 7))
    cv.hline(15, 17, 13, R("gilded_brass", 12))
    cv.set(16, 12, R("aether_cyan", 11))
    for ax, ay, ac in (
        (14, 12, R("voltaic_violet", 10)), (13, 11, R("aether_cyan", 11)),
        (18, 12, R("aether_cyan", 10)), (19, 11, R("voltaic_violet", 9)),
        (16, 11, R("aether_cyan", 10)),
    ):
        cv.set(ax, ay, ac)

    # LEFT SHELVES (x=8..11): Luminous alchem_emerald & voltaic_violet glowing bottles
    cv.hline(9, 10, 11, R("gilded_brass", 9))
    cv.fill_rect(8, 12, 4, 4, R("alchem_emerald", 7))
    cv.set(9, 13, R("alchem_emerald", 10))
    cv.set(8, 12, R("alchem_emerald", 11))

    cv.hline(9, 10, 17, R("gilded_brass", 9))
    cv.fill_rect(8, 18, 4, 4, R("voltaic_violet", 7))
    cv.set(9, 19, R("voltaic_violet", 10))
    cv.set(8, 18, R("voltaic_violet", 11))

    # RIGHT SHELVES (x=20..23): Aether cyan flask & ruby/amber elixir retorts
    cv.hline(21, 22, 11, R("gilded_brass", 9))
    cv.fill_rect(20, 12, 4, 4, R("aether_cyan", 8))
    cv.set(21, 13, R("aether_cyan", 10))
    cv.set(20, 12, R("portland_ivory", 11))

    cv.hline(21, 22, 17, R("gilded_brass", 9))
    cv.fill_rect(20, 18, 4, 4, R("stained_ruby", 9))
    cv.vline(23, 18, 21, R("crimson_enamel", 5))
    cv.set(20, 18, R("gaslight_amber", 12))
    return cv


# =============================================================================
# 8. sp-v2-bay-bakery.png (32x32)
#    crimson_enamel + marigold_awning striped canopy + honey_bathstone warm pies!
# =============================================================================
def gen_bay_bakery() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="crimson_enamel",
        hood_rib_ramp="marigold_awning",
        hood_rib_idx=(10, 8),
        frame_ramp="crimson_enamel",
        frame_idxs=(0, 3, 6, 8),
        skirt_panel_ramp="honey_bathstone",
        skirt_panel_idxs=(6, 8, 10),
        sill_ramp="honey_bathstone",
        valance_color=R("marigold_awning", 10),
        brass_accents=True,
        stripe_hood_ramp="marigold_awning",
        metal_threshold=False,
    )
    for y in range(10, 23):
        for x in range(7, 25):
            cv.set(x, y, R("teak_varnish", 5 if (x + y) % 3 == 0 else 4))
    cv.hline(7, 24, 15, R("honey_bathstone", 9))
    cv.hline(7, 24, 22, R("honey_bathstone", 9))

    # LEFT (x=8..13): Golden-crust honey_bathstone & marigold Victorian berry pies
    cv.hline(8, 12, 13, R("honey_bathstone", 10))
    cv.hline(8, 12, 14, R("marigold_awning", 8))
    cv.set(10, 12, R("crimson_enamel", 8))

    cv.hline(8, 13, 19, R("honey_bathstone", 11))
    cv.hline(8, 13, 20, R("marigold_awning", 9))
    cv.hline(8, 13, 21, R("oiled_leather", 8))

    # CENTER (x=14..18, y=11..21): Gleaming Burnished-Copper Steam Coffee/Tea Urn!
    cv.set(16, 11, R("portland_ivory", 11))
    cv.hline(15, 17, 12, R("gilded_brass", 12))
    cv.fill_rect(14, 13, 5, 6, R("burnished_copper", 8))
    cv.vline(14, 13, 18, R("gilded_brass", 11))
    cv.vline(18, 13, 18, R("burnished_copper", 4))
    cv.set(16, 15, R("gaslight_amber", 13))
    cv.set(13, 16, R("gilded_brass", 10))
    cv.vline(15, 19, 21, R("gilded_brass", 10))
    cv.vline(17, 19, 21, R("burnished_copper", 6))

    # RIGHT (x=19..23): Tiered rose-berry tarts & golden brioche loaves
    cv.fill_rect(20, 12, 4, 3, R("marigold_awning", 8))
    cv.hline(20, 23, 12, R("honey_bathstone", 11))
    cv.hline(19, 23, 19, R("portland_ivory", 11))
    cv.hline(19, 23, 20, R("rose_petal", 8))
    cv.hline(20, 22, 21, R("honey_bathstone", 9))
    return cv


# =============================================================================
# 8b. sp-v2-bay-bookshop.png (32x32)
#     walnut_burl + burgundy_velvet + gilded_brass antiquarian book & celestial globe bay!
# =============================================================================
def gen_bay_bookshop() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="burgundy_velvet",
        hood_rib_ramp="gilded_brass",
        hood_rib_idx=(11, 8),
        frame_ramp="walnut_burl",
        frame_idxs=(0, 3, 6, 9),
        skirt_panel_ramp="burgundy_velvet",
        skirt_panel_idxs=(4, 6, 8),
        sill_ramp="honey_bathstone",
        valance_color=R("gilded_brass", 11),
        brass_accents=True,
        metal_threshold=True,
    )
    # Warm walnut library interior with burgundy_velvet display cloth (x=7..24, y=10..22)
    for y in range(10, 23):
        for x in range(7, 25):
            if y >= 21:
                cv.set(x, y, R("burgundy_velvet", 7 if y == 21 else 5))
            else:
                cv.set(x, y, R("walnut_burl", 2 if (x + y) % 3 else 1))
    cv.hline(7, 14, 16, R("walnut_burl", 7))
    cv.set(8, 11, R("gaslight_amber", 12))

    # LEFT (x=8..14): Leather-bound & gilded folio volumes in crimson, cobalt, emerald & brass
    book_spines = [
        (8, 12, 4, "crimson_enamel", 8),
        (9, 11, 5, "cobalt_enamel", 8),
        (10, 12, 4, "gilded_brass", 10),
        (11, 11, 5, "british_racing_green", 8),
        (12, 13, 3, "plum_slate", 8),
        (13, 12, 4, "oiled_leather", 9),
    ]
    for bx, by0, bh, bramp, bidx in book_spines:
        cv.vline(bx, by0, by0 + bh - 1, R(bramp, bidx))
        cv.set(bx, by0 + 1, R("gilded_brass", 12))  # gold-leaf spine band!

    # Open illuminated parchment quarto on brass lectern (x=8..13, y=18..20)
    cv.fill_rect(8, 18, 6, 2, R("parchment_linen", 12))
    cv.vline(11, 18, 19, R("walnut_burl", 4))
    cv.set(9, 18, R("crimson_enamel", 8))  # illuminated rubric initial
    cv.hline(9, 12, 20, R("gilded_brass", 9))

    # RIGHT/CENTER (x=16..23, y=12..20): Gilded-Brass Armillary Celestial Globe!
    cv.stroke_rect(17, 13, 5, 5, R("gilded_brass", 11))
    cv.fill_rect(18, 14, 3, 3, R("cobalt_enamel", 8))
    cv.set(18, 14, R("aether_cyan", 10))
    cv.set(19, 15, R("gilded_brass", 12))  # ecliptic brass meridian band
    cv.set(20, 15, R("gilded_brass", 10))
    cv.vline(19, 18, 20, R("gilded_brass", 9))
    cv.hline(17, 21, 20, R("walnut_burl", 8))
    # Tall brass oil reading lamp at x=23
    cv.set(23, 14, R("gaslight_amber", 13))
    cv.set(23, 15, R("gaslight_amber", 10))
    cv.vline(23, 16, 20, R("gilded_brass", 10))
    return cv


# =============================================================================
# 8c. sp-v2-bay-haberdasher.png (32x32)
#     royal_navy_cloth + rose_petal + portland_ivory Victorian tailor & millinery showcase!
# =============================================================================
def gen_bay_haberdasher() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="royal_navy_cloth",
        hood_rib_ramp="gilded_brass",
        hood_rib_idx=(12, 9),
        frame_ramp="royal_navy_cloth",
        frame_idxs=(0, 3, 6, 9),
        skirt_panel_ramp="portland_ivory",
        skirt_panel_idxs=(6, 8, 10),
        sill_ramp="portland_ivory",
        valance_color=R("rose_petal", 9),
        brass_accents=True,
        stripe_hood_ramp="portland_ivory",
        metal_threshold=True,
    )
    # Crisp salon interior with portland_ivory & rose_petal draped backdrop (x=7..24, y=10..22)
    for y in range(10, 23):
        for x in range(7, 25):
            if y >= 21:
                cv.set(x, y, R("royal_navy_cloth", 6 if y == 21 else 4))
            elif x in (7, 8, 23, 24):
                cv.set(x, y, R("rose_petal", 6 if x < 16 else 4))
            else:
                cv.set(x, y, R("royal_navy_cloth", 2 if (x + y) % 3 else 1))

    # LEFT (x=9..13): Silk Victorian Top Hat with brass buckle & rose_petal millinery bonnet!
    # Silk top hat on brass hat-stand (y=12..16)
    cv.fill_rect(10, 12, 3, 3, R("boiler_soot", 4))
    cv.vline(10, 12, 14, R("boiler_soot", 7))
    cv.hline(10, 12, 14, R("crimson_enamel", 8))
    cv.set(11, 14, R("gilded_brass", 12))
    cv.hline(9, 13, 15, R("boiler_soot", 5))
    # Rose-petal ribboned bonnet below (y=18..20)
    cv.fill_rect(9, 18, 4, 2, R("rose_petal", 9))
    cv.hline(9, 12, 18, R("rose_petal", 11))
    cv.set(11, 20, R("portland_ivory", 11))

    # CENTER (x=14..18, y=11..20): Tailored Victorian Dress Form / Waistcoat Mannequin!
    cv.set(16, 11, R("gilded_brass", 12))  # brass neck finial
    cv.fill_rect(14, 12, 5, 4, R("rose_petal", 8))
    cv.vline(16, 12, 15, R("portland_ivory", 11))  # ivory lace jabot / shirtfront
    cv.vline(14, 12, 15, R("rose_petal", 10))
    cv.fill_rect(15, 16, 3, 2, R("gilded_brass", 10))  # corseted brass-buckled waist
    cv.fill_rect(14, 18, 5, 3, R("rose_petal", 7))
    cv.vline(14, 18, 20, R("rose_petal", 10))

    # RIGHT (x=20..22, y=12..20): Gleaming Brass Tailoring Shears & Lavender Silk Bolts!
    cv.set(20, 12, R("gilded_brass", 12))
    cv.set(22, 12, R("gilded_brass", 11))
    cv.set(21, 13, R("gilded_brass", 10))
    cv.vline(21, 14, 16, R("tarnished_silver", 12))
    cv.fill_rect(20, 18, 3, 3, R("lavender_bloom", 9))
    cv.hline(20, 22, 18, R("portland_ivory", 11))
    return cv


# =============================================================================
# 9. sp-v2-door-iron-double.png (32x32)
#    Heavy riveted boiler-iron & brass factory/station double doors!
# =============================================================================
def gen_door_iron_double() -> Canvas:
    cv = Canvas(32, 32)

    def outer_hw(y: int) -> int:
        table = {1: 4, 2: 7, 3: 9, 4: 11, 5: 12, 6: 13, 7: 13}
        return table.get(y, 14)

    def inner_hw(y: int) -> int:
        if y < 5:
            return 0
        table = {5: 4, 6: 7, 7: 9, 8: 10}
        return table.get(y, 10)

    # Riveted stone & cast-iron industrial portal arch (y=1..28)
    for y in range(1, 29):
        hw = outer_hw(y)
        xl, xr = 16 - hw, 15 + hw
        dhw = inner_hw(y)
        dxl, dxr = 16 - dhw, 15 + dhw
        for x in range(xl, xr + 1):
            if dhw > 0 and dxl <= x <= dxr:
                continue
            if x in (xl, xr) or y == 1:
                cv.set(x, y, R("kuro", 0))
            elif y <= 5 and x in (15, 16):
                # Brass keystone boss
                cv.set(x, y, R("yellow", 5 if x == 15 else 4))
            elif x < 16:
                riv = (y % 4 == 2) and (x == xl + 2)
                cv.set(x, y, R("yellow", 4) if riv else R("ibushi", 5 if x == xl + 1 else 4))
            else:
                riv = (y % 4 == 2) and (x == xr - 2)
                cv.set(x, y, R("orange", 3) if riv else R("ibushi", 3 if x < xr - 1 else 1))

    # Twin riveted boiler-iron double doors (x=6..25, y=5..28)
    for y in range(5, 29):
        dhw = inner_hw(y)
        dxl, dxr = 16 - dhw, 15 + dhw
        for x in range(dxl, dxr + 1):
            if x in (15, 16):
                cv.set(x, y, R("yellow", 4) if (x == 15 and y % 4 == 0) else R("kuro", 0 if x == 16 else 2))
            elif x == dxl or y <= 6:
                cv.set(x, y, R("kuro", 0))
            elif y in (15, 25):
                # Horizontal riveted brass reinforcement straps
                cv.set(x, y, R("yellow", 5 if x % 3 == 0 else 4) if x < 15 else R("orange", 4 if x % 3 == 0 else 3))
            elif x in (7, 14, 17, 24) and (y % 3 == 1):
                cv.set(x, y, R("steel", 5 if x < 15 else 4))
            else:
                cv.set(x, y, R("steel", 3 if x < 15 else 2) if y < 22 else R("kuro", 2 if x < 15 else 1))

    # Twin round brass-rimmed illuminated porthole windows on upper leaves (cx=10.5 & 20.5, cy=10.5)
    for pcx in (10, 20):
        for py in range(8, 14):
            for px in range(pcx - 2, pcx + 4):
                d = abs(px - (pcx + 0.5)) + abs(py - 10.5)
                if d > 3.2:
                    continue
                if d >= 2.2:
                    cv.set(px, py, R("yellow", 5 if px <= pcx else 4))
                else:
                    cv.set(px, py, R("cream", 6) if (px == pcx and py == 9) else R("yellow", 5))

    # Brass valve-wheel / lever latches at center (y=18..20)
    for lx, col in ((12, 5), (13, 4), (18, 4), (19, 3)):
        cv.set(lx, 19, R("yellow", col))
        cv.set(lx, 20, R("orange", max(2, col - 1)))

    _draw_stone_threshold(cv, 1, 30, 29, metal_lip=True)
    return cv


# =============================================================================
# 10. sp-v2-door-victorian-pub.png (32x32)
#     Carved mahogany & warm etched-glass double Victorian pub/hotel doors!
# =============================================================================
def gen_door_victorian_pub() -> Canvas:
    cv = Canvas(32, 32)
    # Moulded mahogany & brass entablature cornice (y=2..6, x=1..30)
    for x in range(1, 31):
        cv.set(x, 2, R("darkwood", 0))
        cv.set(x, 3, R("darkwood", 0) if x in (1, 30) else R("yellow", 5 if x < 20 else 4))
        cv.set(x, 4, R("darkwood", 0) if x in (1, 30) else R("cha", 5 if x < 18 else 3))
        cv.set(x, 5, R("darkwood", 1 if x % 2 == 0 else 0))

    # Outer carved mahogany pilasters (x=2..5 and x=26..29, y=6..28)
    for y in range(6, 29):
        cv.set(2, y, R("darkwood", 0))
        cv.set(3, y, R("cha", 5 if y % 6 != 0 else 6))
        cv.set(4, y, R("cha", 4))
        cv.set(5, y, R("darkwood", 1))
        cv.set(26, y, R("cha", 3))
        cv.set(27, y, R("cha", 2))
        cv.set(28, y, R("darkwood", 1))
        cv.set(29, y, R("darkwood", 0))

    # Warm stained/etched glass transom fanlight (x=6..25, y=6..10)
    for y in range(6, 10):
        for x in range(6, 26):
            if x in (11, 15, 16, 20):
                cv.set(x, y, R("yellow", 4))
            else:
                cv.set(x, y, R("yellow", 5) if (10 <= x <= 21 and y in (7, 8)) else R("orange", 4))
    cv.hline(5, 26, 10, R("darkwood", 0))
    cv.hline(6, 25, 11, R("cha", 4))

    # Twin mahogany pub leaves (x=6..15 & x=16..25, y=12..28)
    for y in range(12, 29):
        for x in range(6, 26):
            if x in (15, 16):
                cv.set(x, y, R("darkwood", 0 if x == 16 else 2))
            elif y >= 26:
                # Gleaming brass kickplates at bottom of pub doors!
                cv.set(x, y, R("yellow", 5 if (x < 15 and y == 26) else 4) if x < 22 else R("orange", 3))
            elif 13 <= y <= 20 and (8 <= x <= 13 or 18 <= x <= 23):
                # Warm glowing amber etched-glass pub panes
                etched = (x in (10, 11, 20, 21) and y in (15, 16, 17))
                cv.set(x, y, R("cream", 6) if etched else (R("yellow", 5) if y < 18 else R("orange", 4)))
            elif 22 <= y <= 25 and (8 <= x <= 13 or 18 <= x <= 23):
                cv.set(x, y, R("cha", 5 if y == 22 else 3))
            else:
                cv.set(x, y, R("cha", 4 if x < 15 else 3))

    # Twin vertical brass push-plates (x=14 & x=17, y=18..22)
    for py in range(18, 23):
        cv.set(14, py, R("yellow", 5))
        cv.set(17, py, R("yellow", 4))

    _draw_stone_threshold(cv, 1, 30, 29)
    return cv


# =============================================================================
# 11. sp-v2-door-shop-brass.png (16x32)
#     Single Victorian shop door with brass fanlight transom!
# =============================================================================
def gen_door_shop_brass() -> Canvas:
    cv = Canvas(16, 32)
    # Brass-trimmed mahogany cornice lintel (y=2..5, x=1..14)
    for x in range(1, 15):
        cv.set(x, 2, R("darkwood", 0))
        cv.set(x, 3, R("darkwood", 0) if x in (1, 14) else R("yellow", 5 if x < 10 else 4))
        cv.set(x, 4, R("darkwood", 0) if x in (1, 14) else R("cha", 4 if x < 10 else 3))
        cv.set(x, 5, R("darkwood", 1))

    # Door casing (x=2..13, y=6..28) + brass-spoked transom window (y=6..9)
    for y in range(6, 29):
        cv.set(2, y, R("darkwood", 0))
        cv.set(3, y, R("yellow", 4) if y in (6, 10, 27) else R("cha", 5))
        cv.set(12, y, R("cha", 2))
        cv.set(13, y, R("darkwood", 0))

    for y in range(6, 10):
        for x in range(4, 12):
            if x in (7, 8) or (y == 8 and x in (5, 10)):
                cv.set(x, y, R("yellow", 4))
            else:
                cv.set(x, y, R("yellow", 5) if y in (7, 8) else R("orange", 4))
    cv.hline(3, 12, 10, R("darkwood", 1))

    # Mahogany door leaf (x=4..11, y=11..28) with upper glass + lower brass/wood panel
    for y in range(11, 29):
        for x in range(4, 12):
            if y >= 27:
                cv.set(x, y, R("yellow", 4 if x < 9 else 3))
            elif 12 <= y <= 18 and 5 <= x <= 10:
                if x == 7 or y == 15:
                    cv.set(x, y, R("yellow", 3))
                else:
                    cv.set(x, y, R("cream", 6) if (x == 6 and y == 13) else R("yellow", 5 if y < 16 else 4))
            elif 21 <= y <= 25 and 5 <= x <= 10:
                cv.set(x, y, R("cha", 5 if y == 21 or x == 5 else 3))
            else:
                cv.set(x, y, R("cha", 4 if x < 9 else 2))

    # Brass lever handle at x=9..10, y=19..20
    cv.set(10, 19, R("yellow", 5))
    cv.set(9, 19, R("yellow", 5))
    cv.set(10, 20, R("orange", 4))

    _draw_stone_threshold(cv, 1, 14, 29)
    return cv


# =============================================================================
# 12. sp-v2-door-arcade-glass.png (32x32)
#     Full wrought-copper & brass spandrel glass double doors for copper-arcade!
# =============================================================================
def gen_door_arcade_glass() -> Canvas:
    cv = Canvas(32, 32)

    def arch_hw(y: int) -> int:
        table = {1: 2, 2: 5, 3: 8, 4: 10, 5: 11, 6: 12, 7: 13, 8: 13}
        return table.get(y, 14)

    for y in range(1, 29):
        hw = arch_hw(y)
        xl, xr = 16 - hw, 15 + hw
        for x in range(xl, xr + 1):
            in_glass = (y >= 4) and (xl + 3 <= x <= xr - 3)
            if not in_glass:
                if x in (xl, xr) or y == 1:
                    cv.set(x, y, R("kuro", 0))
                elif y >= 24 and (x <= 4 or x >= 27):
                    cv.set(x, y, R("stone", 5 if x <= 4 else 3))
                elif x < 16:
                    cv.set(x, y, R("yellow", 4) if x == xl + 1 else R("orange", 3))
                else:
                    cv.set(x, y, R("cha", 3 if x < xr - 1 else 1))
                continue

            if y == 11:
                cv.set(x, y, R("yellow", 5) if x in (8, 15, 16, 23) else R("cha", 2))
                continue
            if x in (15, 16) and y >= 12:
                cv.set(x, y, R("yellow", 4) if x == 15 else R("kuro", 1))
                continue
            if y >= 25:
                cv.set(x, y, R("yellow", 4 if x < 16 else 3) if y == 25 else R("cha", 2 if x < 16 else 1))
                continue

            if y < 11:
                dx = x - 15.5
                dy = y - 11.0
                ang = math.atan2(dy, dx)
                spoke = abs(((ang / math.pi) * 6.0) - round((ang / math.pi) * 6.0)) < 0.08
                if spoke:
                    c = R("orange", 3)
                elif abs(dx) < 4 and y >= 7:
                    c = R("yellow", 5)
                else:
                    c = R("glass", 6 if x < 15 else 5)
            else:
                if (x in (10, 21)) or (y in (16, 21)):
                    c = R("orange", 3 if x < 16 else 2)
                elif (x + y) % 5 == 0 and y < 19:
                    c = R("white", 6)
                elif 12 <= x <= 19 and 13 <= y <= 19:
                    c = R("glass", 6) if (x + y) % 2 == 0 else R("teal", 4)
                else:
                    c = R("glass", 5 if x < 16 else 4)
            cv.set(x, y, c)

    # Full-width wrought-copper & verdigris spandrel frame (x=0..31, y=0..10) so copper-arcade arches NEVER bleed!
    for y in range(0, 11):
        hw = 0 if y == 0 else arch_hw(y)
        xl, xr = (99, -1) if y == 0 else (16 - hw, 15 + hw)
        for x in range(0, 32):
            if xl <= x <= xr:
                continue
            if y in (0, 1):
                cv.set(x, y, R("teal", 3) if (x % 8 in (2, 3)) else R("kuro", 1 if y == 0 else 2))
            elif x in (0, 31) or y == 2:
                cv.set(x, y, R("kuro", 1))
            elif (x in (4, 27) and 4 <= y <= 8) or (y == 5 and x in (3, 5, 26, 28)):
                cv.set(x, y, R("yellow", 4 if x < 16 else 3))
            else:
                cv.set(x, y, R("cha", 2) if (x + y) % 2 == 0 else R("kuro", 1))

    for hx0, hi in ((13, 5), (17, 4)):
        cv.set(hx0, 18, R("yellow", hi))
        cv.set(hx0, 19, R("yellow", hi))
        cv.set(hx0 + 1, 19, R("orange", 4))

    _draw_stone_threshold(cv, 1, 30, 29)
    return cv


# =============================================================================
# 13. sp-v2-roof-dormer.png (16x32)
# =============================================================================
def gen_roof_dormer() -> Canvas:
    cv = Canvas(16, 32)
    for y in range(3, 15):
        roof_hw = min(7, 2 + (y - 3) * 5 // 9)
        rxl, rxr = 8 - roof_hw, 7 + roof_hw
        for x in range(rxl, rxr + 1):
            if x in (rxl, rxr):
                cv.set(x, y, R("kuro", 0))
            elif x < 8:
                cv.set(x, y, R("kawara", 4 if (y % 3 == 0) else 6))
            else:
                cv.set(x, y, R("kawara", 1 if (y % 3 == 0) else 3))

    for ry in range(3, 7):
        cv.set(7, ry, R("yellow", 4))
        cv.set(8, ry, R("orange", 3))
    cv.set(7, 2, R("yellow", 5))
    cv.set(8, 2, R("orange", 4))

    # Riveted brass/iron front gable bargeboards & cream/stone tympanum (y=6..14)
    for y in range(6, 15):
        ghw = min(6, 1 + (y - 6) * 5 // 8)
        gxl, gxr = 8 - ghw, 7 + ghw
        for x in range(gxl, gxr + 1):
            d = min(x - gxl, gxr - x)
            if d == 0:
                cv.set(x, y, R("kuro", 0))
            elif d == 1:
                cv.set(x, y, R("yellow", 4) if x < 8 else R("orange", 2))
            else:
                cv.set(x, y, R("cream", 5 if x < 8 else 4))

    # Dormer cheeks & warm gaslit window (y=15..26, x=2..13)
    for y in range(15, 27):
        cv.set(2, y, R("kuro", 0 if y == 15 else 2))
        cv.set(3, y, R("steel", 4))
        cv.set(12, y, R("steel", 2))
        cv.set(13, y, R("kuro", 0))

        if y == 15:
            cv.hline(4, 11, y, R("kuro", 1))
        elif y == 26:
            for sx in range(3, 13):
                cv.set(sx, y, R("stone", 6 if sx < 9 else 4))
        elif y == 20:
            cv.hline(4, 11, y, R("kuro", 1))
        else:
            for x in range(4, 12):
                if x in (7, 8):
                    cv.set(x, y, R("kuro", 2 if x == 7 else 1))
                else:
                    cv.set(x, y, R("cream", 6) if (x == 5 and y == 17) else R("yellow", 5 if y < 22 else 4))

    cv.hline(2, 13, 27, R("stone", 3))
    cv.set(2, 27, R("kuro", 0))
    cv.set(13, 27, R("kuro", 0))
    for x in range(1, 15):
        if x in (1, 14):
            cv.set(x, 28, R("kuro", 1))
            cv.set(x, 29, R("kuro", 0))
        else:
            cv.set(x, 28, R("ibushi", 5 if x < 9 else 3))
            cv.set(x, 29, R("ibushi", 4 if x < 9 else 2))
    for x in range(2, 14):
        cv.set(x, 30, R("kuro", 1) if (x % 3 != 0) else R("ibushi", 2))
    return cv


# =============================================================================
# 14. sp-v2-roof-smokestack-brick.png (16x32)
#     Tall banded industrial brick smokestack with dark coal-smoke puff collar!
# =============================================================================
def gen_roof_smokestack_brick() -> Canvas:
    cv = Canvas(16, 32)
    # Crisp pixel-art dark coal-smoke puff rising from flue (y=0..4, binary alpha!)
    smoke_pts = [
        (7, 0, R("ibushi", 4)), (8, 0, R("ibushi", 3)), (9, 0, R("kuro", 3)),
        (6, 1, R("ibushi", 5)), (7, 1, R("ibushi", 4)), (8, 1, R("kuro", 4)), (9, 1, R("kuro", 3)), (10, 1, R("kuro", 2)),
        (5, 2, R("ibushi", 4)), (6, 2, R("kuro", 4)), (7, 2, R("kuro", 3)), (8, 2, R("kuro", 2)), (9, 2, R("kuro", 1)),
        (6, 3, R("kuro", 3)), (7, 3, R("kuro", 2)), (8, 3, R("kuro", 1)),
        (6, 4, R("ink", 0)), (7, 4, R("ink", 0)), (8, 4, R("ink", 0)), (9, 4, R("kuro", 0)),
    ]
    for sx, sy, sc in smoke_pts:
        cv.set(sx, sy, sc)

    # Heavy cast-iron & brass oversailing smokestack crown (y=5..8, x=2..13)
    for x in range(2, 14):
        cv.set(x, 5, R("kuro", 0) if x in (2, 13) else R("steel", 5 if x < 9 else 3))
        cv.set(x, 6, R("kuro", 0) if x in (2, 13) else R("yellow", 4 if x < 9 else 3))
        cv.set(x, 7, R("kuro", 0) if x in (2, 13) else R("kuro", 2 if x < 9 else 1))
    for x in range(3, 13):
        cv.set(x, 8, R("kuro", 0) if x in (3, 12) else R("brick", 2))

    # Tall 3/4 Victorian brick shaft with riveted iron & brass tension bands (y=9..26, x=3..12)
    for y in range(9, 27):
        is_band = y in (13, 19, 24)
        row = (y - 9) // 2
        for x in range(3, 13):
            if x in (3, 12):
                cv.set(x, y, R("kuro", 0))
            elif is_band:
                riv = x in (5, 8, 10)
                if x <= 8:
                    cv.set(x, y, R("yellow", 5) if riv else R("steel", 4))
                else:
                    cv.set(x, y, R("orange", 3) if riv else R("kuro", 2))
            elif x <= 8:
                mortar = (y % 2 == 1 and x == (6 if row % 2 == 0 else 5))
                cv.set(x, y, R("stone", 3) if mortar else R("brick", 5 if x == 4 else 4))
            else:
                cv.set(x, y, R("brick", 2 if x == 9 else 1))

    # Bolted iron roof flashing base (y=27..30, x=2..13)
    for y in range(27, 30):
        for x in range(2, 14):
            if x in (2, 13):
                cv.set(x, y, R("kuro", 0))
            else:
                cv.set(x, y, R("steel", 4 if y == 27 else 3) if x < 9 else R("kuro", 2 if y < 29 else 1))
    for x in range(3, 13):
        cv.set(x, 30, R("kuro", 1 if x < 9 else 0))
    return cv


# =============================================================================
# 15. sp-v2-roof-exhaust-brass.png (16x32)
#     Twin polished brass & copper steam exhaust pipes with crisp steam wisps!
# =============================================================================
def gen_roof_exhaust_brass() -> Canvas:
    cv = Canvas(16, 32)
    # Crisp white/coolwhite steam wisps above both pipe mouths (binary alpha!)
    for sx, sy, sc in (
        (4, 0, R("white", 6)), (5, 0, R("coolwhite", 5)),
        (3, 1, R("white", 6)), (4, 1, R("coolwhite", 4)), (5, 2, R("coolwhite", 3)),
        (10, 4, R("white", 6)), (11, 4, R("coolwhite", 4)), (10, 5, R("coolwhite", 5)),
    ):
        cv.set(sx, sy, sc)

    # Left taller brass pipe (x=2..7, y=3..26) with flared cowl at y=3..5
    for x in range(2, 8):
        cv.set(x, 3, R("kuro", 0) if x in (2, 7) else R("yellow", 5 if x < 5 else 4))
        cv.set(x, 4, R("kuro", 0) if x in (2, 7) else R("ink", 0))
        cv.set(x, 5, R("kuro", 0) if x in (2, 7) else R("orange", 4 if x < 5 else 3))
    for y in range(6, 27):
        collar = y in (11, 18, 24)
        cv.set(2, y, R("kuro", 0) if collar else TRANSPARENT)
        cv.set(3, y, R("kuro", 0))
        cv.set(4, y, R("yellow", 5))
        cv.set(5, y, R("yellow", 4) if not collar else R("yellow", 5))
        cv.set(6, y, R("orange", 3))
        cv.set(7, y, R("kuro", 0))

    # Right shorter copper pipe (x=8..13, y=7..26) with flared cowl at y=7..9
    for x in range(8, 14):
        cv.set(x, 7, R("kuro", 0) if x in (8, 13) else R("orange", 5 if x < 11 else 4))
        cv.set(x, 8, R("kuro", 0) if x in (8, 13) else R("ink", 0))
        cv.set(x, 9, R("kuro", 0) if x in (8, 13) else R("cha", 5 if x < 11 else 3))
    for y in range(10, 27):
        collar = y in (14, 21)
        cv.set(8, y, R("kuro", 0))
        cv.set(9, y, R("orange", 5 if collar else 4))
        cv.set(10, y, R("orange", 4 if collar else 3))
        cv.set(11, y, R("cha", 3))
        cv.set(12, y, R("kuro", 0))

    # Iron cross-clamp uniting both pipes at y=18
    cv.hline(3, 12, 18, R("steel", 3))
    cv.set(3, 18, R("kuro", 0))
    cv.set(12, 18, R("kuro", 0))

    # Bolted steel roof flange base (y=27..30, x=2..13)
    for y in range(27, 30):
        for x in range(2, 14):
            if x in (2, 13):
                cv.set(x, y, R("kuro", 0))
            elif y == 28 and x in (4, 7, 10, 11):
                cv.set(x, y, R("yellow", 4))
            else:
                cv.set(x, y, R("steel", 4 if x < 8 else 2))
    for x in range(3, 13):
        cv.set(x, 30, R("kuro", 0))
    return cv


# =============================================================================
# 16. sp-v2-wall-steam-pipe.png (16x32)
#     Vertical copper steam pipe + round brass pressure gauge + shutoff valve!
#     CRITICAL: x=0..3 and x=12..15 100% transparent -> zero quoin/pilaster hits!
# =============================================================================
def gen_wall_steam_pipe() -> Canvas:
    cv = Canvas(16, 32)
    # Top wall-entry elbow at y=3..5, x=5..10 (keeps y=0..2 transparent!)
    for x in range(5, 11):
        cv.set(x, 3, R("kuro", 0))
        cv.set(x, 4, R("kuro", 0) if x in (5, 10) else R("yellow", 5 if x < 8 else 3))

    # Vertical copper conduit shaft (x=6..9, y=5..28)
    for y in range(5, 29):
        cv.set(5, y, R("kuro", 0) if y in (7, 23, 27, 28) else TRANSPARENT)
        if y in (7, 23):
            # Bolted iron wall mounting clamp
            cv.hline(4, 11, y, R("steel", 4))
            cv.set(4, y, R("kuro", 0))
            cv.set(11, y, R("kuro", 0))
            cv.set(5, y, R("yellow", 5))
            cv.set(10, y, R("orange", 3))
            continue
        cv.set(6, y, R("kuro", 0))
        cv.set(7, y, R("yellow", 4) if (y % 5 == 0) else R("orange", 4))
        cv.set(8, y, R("orange", 3))
        cv.set(9, y, R("kuro", 0))

    # Round Brass Pressure Gauge at x=4..11, y=10..17!
    for y in range(10, 18):
        for x in range(4, 12):
            if (x in (4, 11) and y in (10, 11, 16, 17)) or (x in (5, 10) and y in (10, 17)):
                continue
            on_rim = (x in (4, 11)) or (y in (10, 17)) or (x in (5, 10) and y in (11, 16))
            if on_rim:
                cv.set(x, y, R("kuro", 0) if (x == 11 or y == 17) else R("yellow", 5 if x <= 7 else 4))
            else:
                cv.set(x, y, R("white", 6) if (x <= 7 and y <= 13) else R("cream", 5))
    # Red/dark pressure needle inside dial
    cv.set(7, 14, R("kuro", 0))
    cv.set(8, 13, R("red", 4))
    cv.set(9, 12, R("red", 4))

    # Red-enamel & brass shutoff handwheel at x=5..10, y=19..21
    cv.hline(6, 9, 19, R("red", 4))
    cv.hline(5, 10, 20, R("red", 5))
    cv.set(7, 20, R("yellow", 5))
    cv.hline(6, 9, 21, R("red", 2))

    # Grounded steel base flange at y=27..29, x=5..10
    for x in range(5, 11):
        cv.set(x, 28, R("kuro", 0) if x in (5, 10) else R("steel", 4 if x < 8 else 2))
        cv.set(x, 29, R("kuro", 0))
    return cv


# =============================================================================
# 17. sp-v2-turret-belfry-copper.png (48x64)
#     3-face planar octagonal Gothic-Victorian clock/bell turret — NO smooth cylinder!
# =============================================================================
def gen_turret_belfry_copper() -> Canvas:
    cv = Canvas(48, 64)

    # 1. Brass lightning-rod & cogwheel weathervane finial (y=0..4)
    cv.set(23, 0, R("coolwhite", 5))
    cv.set(23, 1, R("yellow", 5))
    cv.set(24, 1, R("orange", 4))
    for wx, wc in ((21, 5), (22, 4), (23, 5), (24, 4), (25, 3), (26, 2)):
        cv.set(wx, 2, R("yellow" if wc >= 4 else "orange", wc))
    cv.set(23, 3, R("yellow", 5))
    cv.set(24, 3, R("orange", 3))
    cv.hline(22, 25, 4, R("yellow", 4))

    # 2. Steep 3-face planar octagonal oxidized verdigris-copper spire (y=5..32) + brass hip ribs!
    for y in range(5, 33):
        hw = 22 if y >= 30 else min(22, 2 + (y - 5) * 20 // 24)
        xl = max(1, int(24 - hw))
        xr = min(46, int(23 + hw))
        span = max(1, xr - xl)
        f1 = xl + span // 4
        f2 = xr - span // 4
        in_seam = (y % 5) == 4
        for x in range(xl, xr + 1):
            on_l_hip = (y < 30) and (x - xl <= 1)
            on_r_hip = (y < 30) and (xr - x <= 1)
            on_arris = (y > 9 and y < 30) and (x in (f1, f2))
            if y == 32 or (x in (xl, xr)):
                cv.set(x, y, R("kuro", 0))
            elif on_l_hip:
                cv.set(x, y, R("yellow", 5))
            elif on_r_hip:
                cv.set(x, y, R("orange", 3))
            elif on_arris:
                cv.set(x, y, R("yellow", 4) if x == f1 else R("orange", 3))
            else:
                # 3 planar copper facets: left sunlit (teal 4..5), center mid (teal 3..4), right shaded (teal 1..2)
                idx = 5 if x < f1 else (3 if x <= f2 else 1)
                if in_seam and y > 8:
                    idx = max(0, idx - 1)
                cv.set(x, y, R("teal", idx))

    # 3. Faceted 3-face Octagonal Brick/Ashlar & Brass-Quoin Belfry + Stepped Corbel Base (y=33..63)
    for y in range(33, 64):
        if y <= 54:
            hw_d = 18
        else:
            hw_d = max(3, 18 - (y - 54) * 2)
        xl = int(24 - hw_d)
        xr = int(23 + hw_d)
        f1 = max(xl + 2, 14)
        f2 = min(xr - 2, 33)

        for x in range(xl, xr + 1):
            if cv.get(x, y) != TRANSPARENT:
                continue
            if x in (xl, xr) or y == 63:
                cv.set(x, y, R("kuro", 0))
                continue
            if y in (33, 34):
                cv.set(x, y, R("kuro", 0 if y == 33 else 1))
                continue
            base = 5 if x < f1 else (4 if x <= f2 else 2)
            if y in (35, 36):
                dentil = ((x // 2) % 2 == 0)
                cv.set(x, y, R("yellow", 5 if x < f2 else 3) if dentil else R("ibushi", max(1, base - 2)))
                continue
            if y >= 55:
                ring_hi = y in (55, 57, 59, 61)
                cv.set(x, y, R("yellow", 4) if (ring_hi and y == 55 and x < f2) else R("ibushi", min(6, base + 1) if ring_hi else max(1, base - 2)))
                continue
            if x in (f1, f2):
                # Crisp vertical brass/stone octagonal arris seam!
                cv.set(x, y, R("yellow", 5 if (y % 4 == 0) else 4) if x == f1 else R("orange", 3))
                continue
            s_course = y // 4
            mortar = (y % 4 == 3) or ((x + (s_course % 2) * 3) % 6 == 0)
            if mortar:
                cv.set(x, y, R("ibushi", max(1, base - 2)))
            else:
                cv.set(x, y, _tex(x, y, base, seed=171, ramp="ibushi"))

    # Illuminated brass clockface (y=38..45, x=20..27) + arched bell louver below (y=47..52) on central facet!
    for y in range(38, 46):
        for x in range(20, 28):
            if (x in (20, 27) and y in (38, 45)):
                continue
            if x in (20, 27) or y in (38, 45):
                cv.set(x, y, R("yellow", 5 if x < 24 else 3))
            elif (x, y) in ((23, 41), (22, 40), (24, 41), (25, 40)):
                cv.set(x, y, R("kuro", 0))
            else:
                cv.set(x, y, R("cream", 6 if x < 24 else 5))

    for y in range(47, 53):
        for x in range(21, 27):
            if y == 52:
                cv.set(x, y, R("yellow", 4))
            elif x in (21, 26):
                cv.set(x, y, R("kuro", 0))
            else:
                cv.set(x, y, R("kuro", 1) if y % 2 == 0 else R("yellow", 4))

    # Side facet narrow vertical slit louvers (x=9..10 and x=37..38, y=41..49)
    for y in range(41, 50):
        cv.set(9, y, R("kuro", 1))
        cv.set(10, y, R("yellow", 4 if y == 49 else 3) if y % 3 == 0 else R("kuro", 0))
        cv.set(37, y, R("kuro", 0))
        cv.set(38, y, R("kuro", 1))

    return cv


# =============================================================================
# 18. sp-v2-sign-gear-hanging.png (16x16)
#     Flush-mounted wrought-iron & brass cogwheel pub/guild sign (ZERO text!)
# =============================================================================
def gen_sign_gear_hanging() -> Canvas:
    cv = Canvas(16, 16)
    # Flush left-edge wrought-iron wall mounting backplate (x=0..1, y=1..10)
    for y in range(1, 11):
        cv.set(0, y, R("kuro", 0))
        cv.set(1, y, R("yellow", 4) if y in (2, 9) else R("steel", 3))

    # Horizontal wrought-iron arm (x=2..14, y=2..3) + curled scroll finial
    for x in range(2, 14):
        cv.set(x, 2, R("steel", 4 if x < 11 else 3))
        cv.set(x, 3, R("kuro", 1))
    cv.set(13, 1, R("yellow", 4))
    cv.set(14, 1, R("kuro", 2))
    cv.set(14, 2, R("kuro", 0))

    # Diagonal S-brace under arm (x=2..6, y=4..7)
    for bx, by, bc in (
        (2, 7, R("kuro", 1)),
        (3, 6, R("steel", 3)),
        (4, 5, R("kuro", 2)),
        (5, 4, R("steel", 3)),
    ):
        cv.set(bx, by, bc)

    # Twin short brass/iron chains (x=5 and x=11, y=4..5)
    for cx_ch in (5, 11):
        cv.set(cx_ch, 4, R("yellow", 4))
        cv.set(cx_ch, 5, R("kuro", 1))

    # Gleaming 8-tooth Brass Cogwheel Emblem (centered at 8.5, 10.5, x=4..13, y=6..15, ZERO text!)
    cx, cy = 8.5, 10.5
    for y in range(6, 16):
        for x in range(4, 14):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 4.8:
                continue
            ang = math.atan2(dy, dx)
            tooth = (abs(dx) < 1.1 or abs(dy) < 1.1 or abs(abs(dx) - abs(dy)) < 0.85)
            if r >= 3.85 and not tooth:
                continue
            if r >= 4.15:
                cv.set(x, y, R("kuro", 0) if (dx > 0.5 or dy > 0.5) else R("yellow", 5))
            elif r <= 1.3:
                cv.set(x, y, R("kuro", 0))  # open center axle bore
            elif r <= 2.3:
                cv.set(x, y, R("orange", 4 if dx < 0 else 3))  # warm copper inner collar
            else:
                cv.set(x, y, R("white", 6) if (x == 6 and y == 8) else R("yellow", 5 if (dx + dy < 0.5) else 4))
    return cv


def verify_facade_rules(stem: str, cv: Canvas) -> None:
    px = cv.px
    if stem in ("sp-v2-win-factory-arch", "sp-v2-win-victorian-sash", "sp-v2-win-brass-clock"):
        for y in (0, 1, 2, 3):
            for x in range(cv.w):
                assert px[x, y][3] == 0, f"{stem}: y={y} must be transparent to preserve 4px eave shadow!"
        for y in range(24, 32):
            for x in range(cv.w):
                assert px[x, y][3] == 0, f"{stem}: y={y} must be transparent to clear 8px foundation plinth!"
    elif stem == "sp-v2-win-brass-porthole":
        for y in range(0, 5):
            for x in range(cv.w):
                assert px[x, y][3] == 0, f"{stem}: y={y} must be transparent!"
    elif stem == "sp-v2-wall-steam-pipe":
        for y in range(cv.h):
            for x in (0, 1, 2, 3, 12, 13, 14, 15):
                assert px[x, y][3] == 0, f"{stem}: x={x} must stay transparent to avoid quoin/pilaster collisions!"


def main() -> None:
    specs: list[tuple[str, Canvas]] = [
        ("sp-v2-win-factory-arch.png", gen_win_factory_arch()),
        ("sp-v2-win-victorian-sash.png", gen_win_victorian_sash()),
        ("sp-v2-win-brass-clock.png", gen_win_brass_clock()),
        ("sp-v2-win-brass-porthole.png", gen_win_brass_porthole()),
        ("sp-v2-bay-clockmaker.png", gen_bay_clockmaker()),
        ("sp-v2-bay-automaton.png", gen_bay_automaton()),
        ("sp-v2-bay-apothecary.png", gen_bay_apothecary()),
        ("sp-v2-bay-bakery.png", gen_bay_bakery()),
        ("sp-v2-bay-bookshop.png", gen_bay_bookshop()),
        ("sp-v2-bay-haberdasher.png", gen_bay_haberdasher()),
        ("sp-v2-door-iron-double.png", gen_door_iron_double()),
        ("sp-v2-door-victorian-pub.png", gen_door_victorian_pub()),
        ("sp-v2-door-shop-brass.png", gen_door_shop_brass()),
        ("sp-v2-door-arcade-glass.png", gen_door_arcade_glass()),
        ("sp-v2-roof-dormer.png", gen_roof_dormer()),
        ("sp-v2-roof-smokestack-brick.png", gen_roof_smokestack_brick()),
        ("sp-v2-roof-exhaust-brass.png", gen_roof_exhaust_brass()),
        ("sp-v2-wall-steam-pipe.png", gen_wall_steam_pipe()),
        ("sp-v2-turret-belfry-copper.png", gen_turret_belfry_copper()),
        ("sp-v2-sign-gear-hanging.png", gen_sign_gear_hanging()),
    ]
    assert len(specs) == 20

    for filename, cv in specs:
        stem = filename[:-4]
        verify_facade_rules(stem, cv)
        out = save_png(cv.im, filename)
        print(f"OK {out.name:34s} {cv.w:2d}x{cv.h:<2d} (pv=0, av=0, black=0)")


if __name__ == "__main__":
    main()
