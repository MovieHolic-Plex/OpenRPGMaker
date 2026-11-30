#!/usr/bin/env python3
"""Pack B (20 specs): 3/4 top-down Nocturnal v7 Cyberpunk alley grime, trash bags,
barricades, chainlink enclosures, AC/gas machinery & micro-vehicles.

Strict v7 Carbon rules:
  - Palette: ONLY R(ramp, idx) from cyberpunk-fable-night.json (pv=0)
  - Binary alpha (0 or 255, av=0)
  - Zero pure black (#000000 = 0px; darkest silhouette is ink[0] = #0e0a1c)
  - Zero 4x4 Bayer checkerboard dither; crisp 3/4 top planes, curved specular glints,
    1px ink[0] outlines, and grounded contact bases.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable
from PIL import Image, ImageDraw

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
elif str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ALLOWED_RGB, Canvas, R, RAMPS, hash2d  # noqa: E402

SpecTuple = tuple[str, str, int, int, str, None, Callable[[], Image.Image]]


# ---------------------------------------------------------------------------
# Shared 3/4 Nocturnal Sculpting Helpers (Zero Checkerboard, Crisp Outlines)
# ---------------------------------------------------------------------------
def _shadow_rect(c: Canvas, x0: int, y0: int, x1: int, y1: int, shift_r: int = 1) -> None:
    """Grounded 2-tone wet-slate contact & cast shadow."""
    for y in range(y0, y1 + 1):
        inset_l = 2 if y in (y0, y1) else (1 if y == y0 + 1 else 0)
        inset_r = 2 if y == y0 else (1 if y == y1 else 0)
        xl = x0 + inset_l
        xr = x1 - inset_r + shift_r
        for x in range(xl, xr + 1):
            edge = (y in (y0, y1)) or (x in (xl, xr))
            c.set(x, y, R("wetslate", 1 if edge else 0))


def _shadow_ellipse(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Grounded 2-tone elliptical wet-slate contact shadow."""
    x0, x1 = int(cx - rx - 1), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 0.66:
                c.set(x, y, R("wetslate", 0))
            elif d <= 1.0:
                c.set(x, y, R("wetslate", 1))


def _box34(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    top_idx: int = 5,
    front_idx: int = 3,
    seed: int = 1,
    bevel_corners: bool = True,
) -> None:
    """Crisp 3/4 box with 1px ink[0] silhouette, visible top plane, bright front lip, and cluster-shaded face."""
    x1 = x0 + w - 1
    yt1 = y0 + top_h - 1
    yf1 = y0 + top_h + front_h - 1
    rmax = len(RAMPS[ramp]) - 1

    # Top plane (y0 .. yt1)
    for y in range(y0, yt1 + 1):
        for x in range(x0, x1 + 1):
            if bevel_corners and y == y0 and x in (x0, x1):
                continue
            if y == y0 or x in (x0, x1):
                c.set(x, y, R("ink", 0))
            elif bevel_corners and y == y0 + 1 and x in (x0 + 1, x1 - 1):
                c.set(x, y, R("ink", 0))
            elif y == yt1:
                c.set(x, y, R(ramp, min(rmax, top_idx + 1)))
            elif y == y0 + 1:
                c.set(x, y, R(ramp, max(1, top_idx - 1)))
            else:
                hv = hash2d(x // 2, y // 2, seed) & 7
                idx = top_idx if hv != 0 else max(1, top_idx - 1)
                if x > x0 + (w * 2) // 3:
                    idx = max(1, idx - 1)
                c.set(x, y, R(ramp, min(rmax, idx)))

    # Front vertical face (yt1 + 1 .. yf1)
    for y in range(yt1 + 1, yf1 + 1):
        for x in range(x0, x1 + 1):
            if bevel_corners and y == yf1 and x in (x0, x1):
                continue
            if y == yf1 or x in (x0, x1):
                c.set(x, y, R("ink", 0))
            elif bevel_corners and y == yf1 - 1 and x in (x0 + 1, x1 - 1):
                c.set(x, y, R("ink", 0))
            elif x == x0 + 1 and w > 5:
                c.set(x, y, R(ramp, min(rmax, front_idx + 1)))
            elif x == x1 - 1 and w > 5:
                c.set(x, y, R(ramp, max(1, front_idx - 1)))
            else:
                hv = hash2d(x // 2, y // 2, seed + 19) & 7
                idx = front_idx if hv != 0 else max(1, front_idx - 1)
                if y > yt1 + (front_h * 2) // 3:
                    idx = max(1, idx - 1)
                c.set(x, y, R(ramp, min(rmax, idx)))


def _hazard_band(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, period: int = 5, hi_ramp: str = "amber", hi_idx: int = 5
) -> None:
    """Crisp 45-degree diagonal yellow/black hazard stripes (not dither)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % period
            if phase < (period + 1) // 2:
                c.set(x, y, R(hi_ramp, hi_idx if y == y0 else max(2, hi_idx - 1)))
            else:
                c.set(x, y, R("ink", 0 if y == y1 else 1))


def _draw_glossy_bag(
    c: Canvas,
    cx: int,
    y_bot: int,
    rx: int,
    ry: int,
    *,
    ramp: str = "vibushi",
    tie_ramp: str = "lantern",
    knot_dx: int = 0,
) -> None:
    """Plump tied glossy dark plastic garbage bag with curved wet specular crescent & ruffled knot."""
    cy = y_bot - ry
    mask: set[tuple[int, int]] = set()
    for y in range(cy - ry, y_bot + 1):
        # Pear-shaped plumpness: wider toward bottom, pinched toward neck
        t = (y - (cy - ry)) / max(1.0, 2.0 * ry)
        w_scale = 0.72 + 0.36 * math.sin(min(1.0, t * 1.15) * math.pi * 0.82)
        eff_rx = max(2.0, rx * w_scale)
        dy = (y - cy) / max(1.0, ry)
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / eff_rx
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        outline = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if outline:
            c.set(x, y, R("ink", 0))
            continue
        rel_x = x - cx
        rel_y = y - cy
        # Bottom heavy contact fold
        if y >= y_bot - 2 or rel_x >= rx - 2:
            c.set(x, y, R("ink", 1))
        elif rel_x <= -1 and rel_y <= 0:
            c.set(x, y, R(ramp, 3))
        elif rel_y < 1:
            c.set(x, y, R(ramp, 2))
        else:
            c.set(x, y, R(ramp, 1))

    # Curved glossy wet-plastic specular crescent on upper-left shoulder + lower fold glint
    gx = cx - max(2, rx // 2)
    gy = cy - max(1, ry // 2)
    c.set(gx, gy, R("vsteel", 7))
    c.set(gx + 1, gy - 1, R("wetslate", 7))
    c.set(gx, gy + 1, R("wetslate", 7))
    if ry >= 4:
        c.set(gx + 1, gy + 2, R(ramp, 5))
        c.set(cx + 1, cy + 1, R(ramp, 4))  # diagonal tension crease

    # Tied neck collar & ruffled plastic ears connected seamlessly to bag top
    kx = cx + knot_dx
    ky = cy - ry + 1
    c.fill_rect(kx - 2, ky - 2, 5, 3, R("ink", 0))
    c.hline(kx - 1, kx + 1, ky, R(ramp, 2))
    c.hline(kx - 1, kx + 1, ky - 1, R(tie_ramp, 5))
    c.set(kx - 2, ky - 3, R("ink", 0))
    c.set(kx + 2, ky - 3, R("ink", 0))
    c.set(kx - 1, ky - 2, R(ramp, 5))
    c.set(kx, ky - 2, R("ink", 0))
    c.set(kx + 1, ky - 2, R(ramp, 3))
    c.set(kx - 1, ky - 3, R(ramp, 4))
    c.set(kx + 1, ky - 3, R(ramp, 3))


def _draw_traffic_cone(c: Canvas, cx: int, y_bot: int, height: int = 11) -> None:
    """Crisp 3/4 orange road safety cone with square vulcanized rubber base & white reflective collar."""
    # Square 3/4 dark rubber base (width 10, height 4)
    bx0, bx1 = cx - 5, cx + 4
    by0 = y_bot - 3
    for y in range(by0, y_bot + 1):
        for x in range(bx0, bx1 + 1):
            if (x in (bx0, bx1) and y in (by0, y_bot)):
                continue
            if y in (by0, y_bot) or x in (bx0, bx1):
                c.set(x, y, R("ink", 0))
            elif y == by0 + 1:
                c.set(x, y, R("wetslate", 3 if x < cx else 2))
            else:
                c.set(x, y, R("ink", 1))

    # Tapered orange cone body rising from y_bot - 2 up to y_top
    y_top = y_bot - 2 - height
    collar_y0 = y_top + (height * 2) // 5
    collar_y1 = collar_y0 + 2
    for y in range(y_top, y_bot - 1):
        t = (y - y_top) / max(1.0, float(height))
        half = 1 + int(round(t * 2.8))
        xl, xr = cx - half, cx + half - 1
        for x in range(xl - 1, xr + 2):
            if x in (xl - 1, xr + 1):
                c.set(x, y, R("ink", 0))
            elif y == y_top:
                c.set(x, y, R("lantern", 6 if x <= cx else 4))
            elif collar_y0 <= y <= collar_y1:
                # Reflective white/silver safety sleeve
                if x == xl:
                    c.set(x, y, R("vsteel", 7))
                elif x < cx + 1:
                    c.set(x, y, R("vsteel", 6))
                else:
                    c.set(x, y, R("vsteel", 4))
            else:
                if x == xl:
                    c.set(x, y, R("lantern", 6))
                elif x <= cx:
                    c.set(x, y, R("lantern", 5))
                elif x == xr:
                    c.set(x, y, R("lantern", 2))
                else:
                    c.set(x, y, R("lantern", 4))
    # Top outline cap
    c.hline(cx - 1, cx, y_top - 1, R("ink", 0))


def _draw_steel_drum(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    body_h: int,
    *,
    ramp: str = "vibushi",
    band_ramp: str | None = None,
    rusty: bool = True,
    seed: int = 7,
) -> None:
    """3/4 ribbed 200L industrial steel drum with elliptical chime lid, bung caps & horizontal rolling hoops."""
    x1 = x0 + w - 1
    yt1 = y0 + top_h - 1
    yb1 = yt1 + body_h
    cx = (x0 + x1) / 2.0
    cy_top = (y0 + yt1) / 2.0
    rx = (w - 1) / 2.0
    ry = max(1.5, (top_h - 1) / 2.0)

    # Cylindrical body first
    rib1 = yt1 + body_h // 3
    rib2 = yt1 + (body_h * 2) // 3
    for y in range(yt1 - 1, yb1 + 1):
        curve_drop = 1 if (y == yb1 and (x0 + 2 <= int(cx) <= x1 - 2)) else 0
        for x in range(x0, x1 + 1):
            if y == yb1 and (x in (x0, x1)):
                continue
            if y == yb1 - 1 and (x in (x0, x1)):
                c.set(x, y, R("ink", 0))
                continue
            if x in (x0, x1) or y == yb1:
                c.set(x, y, R("ink", 0))
                continue

            # Cylindrical specular light column at x0+2..x0+3
            dx_rel = (x - x0) / max(1.0, float(w - 1))
            use_ramp = band_ramp if (band_ramp and rib1 < y < rib2) else ramp
            rmax = len(RAMPS[use_ramp]) - 1
            if dx_rel < 0.20:
                tone = 3
            elif dx_rel < 0.38:
                tone = 5
            elif dx_rel < 0.64:
                tone = 3
            elif dx_rel < 0.84:
                tone = 2
            else:
                tone = 1

            # Raised horizontal rolling ribs
            if y in (rib1, rib2):
                c.set(x, y, R("vsteel", min(7, tone + 1)))
                continue
            if y in (rib1 + 1, rib2 + 1):
                c.set(x, y, R("ink", 1 if tone <= 2 else 2))
                continue

            if rusty and ((hash2d(x, y, seed) % 11 == 0) or (y >= yb1 - 2 and (x + y) % 3 == 0)):
                c.set(x, y, R("rust", min(5, max(2, tone))))
            else:
                c.set(x, y, R(use_ramp, min(rmax, tone)))
        _ = curve_drop

    # 3/4 Elliptical top chime ring & recessed drum head
    for y in range(y0, yt1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy_top) / max(1.0, ry)) ** 2
            if d > 1.12:
                continue
            if d > 0.76 or y == y0 or y == yt1 or x in (x0, x1):
                if y == y0 or (x in (x0, x1) and y <= y0 + 1):
                    c.set(x, y, R("ink", 0))
                elif y == yt1:
                    c.set(x, y, R("vsteel", 6 if x < cx else 4))
                else:
                    c.set(x, y, R("vsteel", 5 if x < cx else 3))
            else:
                c.set(x, y, R(ramp, 4 if x < cx else 3))

    # Dual bung plugs on recessed lid
    c.set(x0 + 3, y0 + top_h // 2, R("ink", 0))
    c.set(x0 + 4, y0 + top_h // 2, R("vsteel", 7))
    c.set(x1 - 3, y0 + top_h // 2, R("amber", 5))


def _draw_wheel_34(c: Canvas, cx: int, cy: int, r: int = 3, glow_ramp: str | None = None) -> None:
    """Compact 3/4 wheel with ink[0] tire tread and metallic/neon hub."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r + 1:
                continue
            if r >= 3 and abs(dx) == r and abs(dy) == r:
                continue
            if dx == 0 and dy == 0:
                c.set(x, y, R(glow_ramp, 6) if glow_ramp else R("vsteel", 6))
            elif abs(dx) <= 1 and abs(dy) <= 1 and r >= 3:
                c.set(x, y, R("vsteel", 4 if dx + dy <= 0 else 2))
            elif dy < 0 and dx <= 0:
                c.set(x, y, R("wetslate", 3))
            else:
                c.set(x, y, R("ink", 0))


# ===========================================================================
# 20 PACK B BUILDERS
# ===========================================================================
def build_trash_bags_pile() -> Image.Image:
    """1. cp-v1-prop-trash-bags-pile (2x1, 32x16): 2 plump tied glossy bags + crushed soda can."""
    c = Canvas(32, 16)
    _shadow_ellipse(c, 15.0, 13.0, 12.5, 2.4)

    # Rear-right plump dark-indigo garbage bag
    _draw_glossy_bag(c, cx=18, y_bot=13, rx=5, ry=4, ramp="vibushi", tie_ramp="cyan", knot_dx=1)
    # Front-left larger wet-slate glossy garbage bag
    _draw_glossy_bag(c, cx=10, y_bot=14, rx=6, ry=5, ramp="wetslate", tie_ramp="lantern", knot_dx=-1)

    # Crushed cyan/pink neon soda can beside bags (x=24..29, y=10..14)
    c.stroke_rect(24, 10, 6, 5, R("ink", 0))
    c.set(25, 11, R("vsteel", 7))  # pull-tab glint
    c.set(26, 11, R("cyan", 6))
    c.set(27, 11, R("magenta", 5))
    c.set(28, 11, R("vsteel", 5))
    c.set(25, 12, R("cyan", 4))
    c.set(26, 12, R("ink", 1))  # crushed crease dent!
    c.set(27, 12, R("magenta", 4))
    c.set(28, 12, R("crimson", 3))
    c.hline(25, 28, 13, R("wetslate", 2))
    return c.im


def build_trash_bags_cone() -> Image.Image:
    """2. cp-v1-prop-trash-bags-cone (2x2, 32x32): 3 glossy bags + traffic cone + cracked CRT casing."""
    c = Canvas(32, 32)
    _shadow_ellipse(c, 16.0, 26.5, 13.5, 4.2)

    # Discarded cracked CRT monitor casing in rear-left (x=2..14, y=5..18)
    _box34(c, 2, 5, 13, 4, 9, "sconcrete", top_idx=5, front_idx=3, seed=11)
    # Recessed dark curved glass CRT screen with jagged crack
    c.stroke_rect(4, 10, 9, 6, R("ink", 0))
    c.fill_rect(5, 11, 7, 4, R("vglass", 1))
    c.set(5, 11, R("vglass", 5))
    c.set(6, 11, R("vglass", 4))
    # Crack lines
    for cx_p, cy_p in ((8, 11), (8, 12), (9, 13), (7, 13), (10, 14)):
        c.set(cx_p, cy_p, R("ink", 0))
    c.set(9, 12, R("vglass", 6))
    # Dangling copper/cyan ribbon cord from CRT
    c.set(14, 15, R("rust", 5))
    c.set(15, 16, R("cyan", 5))

    # 3 stacked plump tied glossy garbage bags
    _draw_glossy_bag(c, cx=20, y_bot=20, rx=6, ry=5, ramp="vkawara", tie_ramp="magenta", knot_dx=0)
    _draw_glossy_bag(c, cx=9, y_bot=28, rx=6, ry=5, ramp="wetslate", tie_ramp="lantern", knot_dx=-1)
    _draw_glossy_bag(c, cx=17, y_bot=29, rx=5, ry=5, ramp="vibushi", tie_ramp="cyan", knot_dx=1)

    # Bright orange/white reflective traffic cone on front-right
    _draw_traffic_cone(c, cx=25, y_bot=29, height=11)
    return c.im


def build_traffic_cone_pair() -> Image.Image:
    """3. cp-v1-prop-traffic-cone-pair (2x1, 32x16): pair of 3/4 orange reflective safety cones."""
    c = Canvas(32, 16)
    _shadow_ellipse(c, 9.5, 13.0, 5.8, 1.8)
    _shadow_ellipse(c, 22.5, 14.0, 5.8, 1.8)

    _draw_traffic_cone(c, cx=9, y_bot=14, height=9)
    _draw_traffic_cone(c, cx=22, y_bot=15, height=9)
    return c.im


def build_neon_barricade_h() -> Image.Image:
    """4. cp-v1-prop-neon-barricade-h (3x2, 48x32): 3/4 A-frame hazard barricade + twin crimson beacons."""
    c = Canvas(48, 32)
    _shadow_rect(c, 3, 26, 44, 30, shift_r=1)

    # Splayed 3/4 steel A-frame legs (left x=5..11, right x=36..42)
    for lx in (6, 37):
        # Rear A-leg strut (darker steel for 3/4 depth)
        for dy in range(12):
            rx = lx + 3 + (dy // 4)
            ry = 15 + dy
            c.fill_rect(rx, ry, 3, 1, R("vsteel", 2))
            c.set(rx - 1, ry, R("ink", 0))
            c.set(rx + 3, ry, R("ink", 0))
        c.fill_rect(lx + 4, 26, 4, 2, R("ink", 0))

        # Front A-leg strut
        for dy in range(14):
            fx = lx - (dy // 5)
            fy = 15 + dy
            c.set(fx - 1, fy, R("ink", 0))
            c.set(fx, fy, R("vsteel", 5))
            c.set(fx + 1, fy, R("vsteel", 3))
            c.set(fx + 2, fy, R("ink", 0))
        # Rubber foot pad
        c.stroke_rect(lx - 3, 28, 5, 3, R("ink", 0))
        c.hline(lx - 2, lx, 29, R("wetslate", 3))

    # Lower horizontal steel tie-bar (x=7..40, y=21..24)
    c.stroke_rect(7, 21, 34, 4, R("ink", 0))
    c.hline(8, 39, 22, R("vsteel", 4))
    c.hline(8, 39, 23, R("vsteel", 2))
    # Small digital caution tag in center of lower bar
    c.stroke_rect(20, 20, 8, 5, R("ink", 0))
    c.fill_rect(21, 21, 6, 3, R("crimson", 4))
    c.hline(22, 25, 22, R("vsteel", 7))

    # Main 3/4 upper hazard rail (x=2..45, y=9..18: 3px top plane + 6px diagonal hazard face)
    _box34(c, 2, 9, 44, 3, 7, "amber", top_idx=5, front_idx=4, seed=41, bevel_corners=False)
    _hazard_band(c, 3, 12, 44, 17, period=6, hi_ramp="amber", hi_idx=6)
    c.hline(3, 44, 11, R("amber", 7))  # crisp 3/4 top-front bevel edge!

    # Warm beacon light wash on top rail adjacent to beacons
    for bx in (10, 36):
        c.hline(bx - 3, bx + 4, 10, R("lantern", 5))

    # Twin glowing crimson/lantern warning beacons on top (x=8..13 and x=34..39, y=3..9)
    for bx in (8, 34):
        # Mounting collar
        c.stroke_rect(bx, 7, 6, 3, R("ink", 0))
        c.hline(bx + 1, bx + 4, 8, R("vsteel", 4))
        # Glowing domed warning beacon lens
        c.stroke_rect(bx, 3, 6, 5, R("ink", 0))
        c.set(bx, 3, R("TRANSPARENT", 0) if False else R("ink", 0))
        c.fill_rect(bx + 1, 4, 4, 3, R("crimson", 5))
        c.set(bx + 1, 4, R("lantern", 7))
        c.set(bx + 2, 4, R("crimson", 7))
        c.set(bx + 2, 5, R("lantern", 6))
        c.set(bx + 3, 5, R("crimson", 6))
    return c.im


def build_concrete_jersey_barrier() -> Image.Image:
    """5. cp-v1-prop-concrete-jersey-barrier (3x2, 48x32): tapered Jersey barrier + cyan/magenta tag."""
    c = Canvas(48, 32)
    _shadow_rect(c, 2, 26, 45, 30, shift_r=1)

    # Steel lifting eye loops on top ridge
    for lx in (11, 36):
        c.stroke_rect(lx, 6, 4, 3, R("ink", 0))
        c.hline(lx + 1, lx + 2, 7, R("vsteel", 5))

    # Narrow 3/4 flat top ridge plane (x=4..43, y=8..12)
    _box34(c, 4, 8, 40, 4, 2, "sconcrete", top_idx=5, front_idx=4, seed=53)

    # Tapered sloped middle concrete wall (y=12..21, widening from x=4..43 to x=2..45)
    for y in range(12, 22):
        flare = (y - 11) // 4
        xl = 4 - flare
        xr = 43 + flare
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif x == xl + 1:
                c.set(x, y, R("sconcrete", 5))
            elif x == 24:
                # Center vertical precast concrete seam
                c.set(x, y, R("sconcrete", 2))
            else:
                hv = hash2d(x // 2, y // 2, 59) & 7
                tone = 4 if y < 16 else 3
                if hv == 0:
                    tone -= 1
                c.set(x, y, R("sconcrete", tone))

    # Heavy vertical flared base skirt (x=2..45, y=22..28) with drainage/forklift slots
    for y in range(22, 29):
        for x in range(2, 46):
            if y == 28 or x in (2, 45):
                c.set(x, y, R("ink", 0))
            elif y == 22:
                c.set(x, y, R("sconcrete", 5))
            elif y >= 25 and (10 <= x <= 15 or 32 <= x <= 37):
                # Forklift / storm-drain cutouts
                c.set(x, y, R("ink", 0 if y == 25 else 1))
            else:
                c.set(x, y, R("sconcrete", 2 if y > 24 else 3))

    # Weathered dark chip & rust stain on right side
    c.fill_rect(38, 14, 3, 2, R("sconcrete", 1))
    c.vline(39, 16, 20, R("rust", 2))

    # Crisp cyan & magenta street graffiti tag across center-left face (x=9..33, y=13..21)
    cyan_pts = [
        (10, 18), (11, 17), (12, 16), (13, 15), (14, 14), (15, 15), (15, 16), (15, 17),
        (16, 16), (17, 15), (18, 14), (19, 15), (20, 17), (21, 16), (22, 15), (23, 14),
    ]
    for gx, gy in cyan_pts:
        c.set(gx, gy + 1, R("ink", 0))
        c.set(gx, gy, R("cyan", 6 if gy <= 15 else 5))
    pink_pts = [
        (25, 15), (26, 14), (27, 14), (28, 15), (27, 16), (26, 17), (27, 18), (28, 18),
        (30, 14), (31, 15), (30, 16), (31, 17), (32, 17), (26, 19), (26, 20),  # spray drip!
    ]
    for gx, gy in pink_pts:
        c.set(gx, gy + 1, R("crimson", 2))
        c.set(gx, gy, R("magenta", 6 if gy <= 15 else 5))

    # Amber highway reflectors mounted along upper bevel
    for rx in (7, 23, 40):
        c.fill_rect(rx, 11, 2, 2, R("amber", 6))
        c.set(rx, 11, R("amber", 7))
    return c.im


def build_chainlink_fence_v() -> Image.Image:
    """6. cp-v1-prop-chainlink-fence-v (1x3, 16x48): vertical steel post & diamond wire-mesh fence."""
    c = Canvas(16, 48)
    _shadow_rect(c, 5, 42, 11, 46, shift_r=1)

    # Outer frame rails (x=5..10, y=2..46) enclosing open see-through diamond wire mesh!
    for y in range(3, 45):
        c.set(5, y, R("ink", 0))
        c.set(10, y, R("ink", 0))
        # Open diamond wire-mesh weave on x=6..9 (non-wire pixels stay transparent!)
        for x in range(6, 10):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.set(x, y, R("vsteel", 6 if (x + y) % 8 == 0 else 4))
            elif (x + y) % 4 == 1 and x in (6, 9):
                c.set(x, y, R("vibushi", 2))

    # Left-lit 3/4 tubular side rail highlight along x=6
    for y in range(4, 42, 2):
        c.set(6, y, R("vsteel", 5))

    # Top, middle, and bottom steel stanchion posts + yellow/black hazard footing blocks
    # Top post (y=2..7)
    c.stroke_rect(5, 2, 6, 6, R("ink", 0))
    c.fill_rect(6, 3, 4, 4, R("vsteel", 4))
    c.hline(6, 9, 3, R("cyan", 6))
    c.vline(6, 4, 6, R("vsteel", 6))

    # Mid-span stanchion collar & yellow/black footing tie (y=20..25)
    c.stroke_rect(5, 20, 6, 6, R("ink", 0))
    c.hline(6, 9, 21, R("vsteel", 6))
    _hazard_band(c, 6, 22, 9, 24, period=4, hi_ramp="amber", hi_idx=5)

    # Front-bottom concrete footing & yellow/black hazard base (x=5..10, y=38..46) so L-corners align!
    c.stroke_rect(5, 38, 6, 9, R("ink", 0))
    c.hline(6, 9, 39, R("crimson", 6))  # front post sensor cap
    c.fill_rect(6, 40, 4, 2, R("vsteel", 5))
    _hazard_band(c, 6, 42, 9, 45, period=4, hi_ramp="amber", hi_idx=5)
    return c.im


def build_chainlink_yard_l() -> Image.Image:
    """7. cp-v1-prop-chainlink-yard-l (3x3, 48x48): L-shaped chainlink fence + stacked red/olive crates + cone."""
    c = Canvas(48, 48)
    _shadow_rect(c, 3, 21, 44, 25, shift_r=1)
    _shadow_rect(c, 38, 24, 45, 45, shift_r=1)
    _shadow_rect(c, 5, 36, 36, 43, shift_r=1)

    # --- 1. Top Horizontal Chainlink Fence Run (x=2..43, y=3..23) ---
    _box34(c, 2, 16, 41, 3, 5, "sconcrete", top_idx=4, front_idx=2, seed=71)
    _hazard_band(c, 4, 20, 41, 22, period=6, hi_ramp="amber", hi_idx=5)
    # Top rail
    c.hline(3, 42, 4, R("ink", 0))
    c.hline(3, 42, 5, R("vsteel", 6))
    c.hline(3, 42, 6, R("vsteel", 3))
    c.hline(3, 42, 7, R("ink", 0))
    # Diamond mesh
    for y in range(8, 16):
        for x in range(5, 40):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.set(x, y, R("vsteel", 5 if (x + y) % 8 == 0 else 3))
    # Posts along top run (left x=2, mid x=21, L-corner x=39)
    for px, cap in ((2, "cyan"), (21, "amber"), (39, "cyan")):
        c.stroke_rect(px, 3, 4, 15, R("ink", 0))
        c.vline(px + 1, 4, 16, R("vsteel", 5))
        c.vline(px + 2, 4, 16, R("vsteel", 3))
        c.hline(px + 1, px + 2, 4, R(cap, 6))

    # Small red warning sign on top mesh
    c.stroke_rect(11, 9, 8, 5, R("ink", 0))
    c.fill_rect(12, 10, 6, 3, R("crimson", 4))
    c.hline(13, 16, 11, R("vsteel", 7))

    # --- 2. Enclosed Stacked Cargo Crates (Olive + Redvend) ---
    # Wooden/polymer skid pallet under crates
    _box34(c, 4, 36, 31, 2, 3, "vdarkwood", top_idx=4, front_idx=2, seed=73)
    # Bottom-left large olive/moss industrial crate (x=5..20, y=24..36)
    _box34(c, 5, 24, 16, 5, 8, "vmoss", top_idx=4, front_idx=3, seed=79)
    c.vline(9, 29, 34, R("vmoss", 1))
    c.vline(16, 29, 34, R("vmoss", 1))
    c.fill_rect(11, 30, 4, 2, R("vsteel", 6))  # shipping stencil

    # Bottom-right crimson/redvend crate (x=21..34, y=26..37)
    _box34(c, 21, 26, 14, 4, 7, "redvend", top_idx=5, front_idx=3, seed=83)
    c.hline(23, 32, 32, R("ink", 1))
    c.fill_rect(24, 33, 3, 2, R("cyan", 6))

    # Stacked upper redvend cargo crate on left (x=7..19, y=14..25)
    _box34(c, 7, 14, 13, 4, 7, "redvend", top_idx=5, front_idx=4, seed=89)
    c.hline(8, 18, 19, R("ink", 0))
    c.fill_rect(14, 20, 3, 2, R("amber", 6))

    # --- 3. Right-Edge Vertical Chainlink Return Arm (x=39..44, y=6..44) ---
    for y in range(7, 39):
        c.set(39, y, R("ink", 0))
        c.set(44, y, R("ink", 0))
        for x in range(40, 44):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.set(x, y, R("vsteel", 6 if (x + y) % 8 == 0 else 4))
    for y in range(8, 38, 2):
        c.set(40, y, R("vsteel", 5))
    # Mid-span collar on right arm (y=21..25)
    c.stroke_rect(39, 21, 6, 5, R("ink", 0))
    c.hline(40, 43, 22, R("vsteel", 5))
    _hazard_band(c, 40, 23, 43, 24, period=4, hi_ramp="amber", hi_idx=5)
    # Front-bottom terminal steel post & hazard footing (x=39..44, y=36..44)
    c.stroke_rect(39, 36, 6, 9, R("ink", 0))
    c.hline(40, 43, 37, R("crimson", 6))
    c.fill_rect(40, 38, 4, 2, R("vsteel", 5))
    _hazard_band(c, 40, 40, 43, 43, period=4, hi_ramp="amber", hi_idx=5)

    # --- 4. Bright Orange Reflective Traffic Cone at Front-Right Corner ---
    _shadow_ellipse(c, 32.0, 44.0, 5.5, 1.8)
    _draw_traffic_cone(c, cx=32, y_bot=45, height=10)
    return c.im


def build_rusty_drum_trio() -> Image.Image:
    """8. cp-v1-prop-rusty-drum-trio (2x2, 32x32): 3 ribbed 200L steel drums with 3/4 tops & rust."""
    c = Canvas(32, 32)
    _shadow_ellipse(c, 16.0, 27.0, 13.5, 4.0)

    # Rear-center dark indigo/vibushi industrial drum
    _draw_steel_drum(c, 9, 3, 14, 5, 16, ramp="vibushi", rusty=True, seed=101)
    # Front-left weathered steel + cyanwash chemical stripe drum
    _draw_steel_drum(c, 2, 9, 14, 5, 16, ramp="vsteel", band_ramp="cyanwash", rusty=True, seed=107)
    # Front-right corroded rust & dark-slate drum
    _draw_steel_drum(c, 16, 10, 14, 5, 16, ramp="rust", band_ramp="vibushi", rusty=True, seed=113)
    # Tiny amber hazmat diamond sticker on front-right drum
    c.fill_rect(21, 19, 3, 3, R("amber", 6))
    c.set(22, 20, R("ink", 0))
    return c.im


def build_gas_cylinder_rack() -> Image.Image:
    """9. cp-v1-prop-gas-cylinder-rack (2x2, 32x32): steel safety cage with 4 high-pressure cylinders."""
    c = Canvas(32, 32)
    _shadow_rect(c, 2, 26, 29, 30, shift_r=1)

    # Rear & side welded steel cage frame (x=3..28, y=4..29)
    _box34(c, 3, 25, 26, 2, 3, "vsteel", top_idx=4, front_idx=2, seed=127)
    _hazard_band(c, 4, 27, 27, 28, period=5, hi_ramp="amber", hi_idx=5)
    # Back cage top rail & side uprights
    c.stroke_rect(3, 6, 26, 3, R("ink", 0))
    c.hline(4, 27, 7, R("vsteel", 4))
    for ux in (3, 27):
        c.stroke_rect(ux, 6, 2, 20, R("ink", 0))
        c.vline(ux, 7, 24, R("vsteel", 5 if ux == 3 else 3))

    # 4 tall slim high-pressure gas cylinders (cyanwash, vpipe, emerald, rust)
    cyl_specs = [
        (5, "cyanwash"),
        (10, "vpipe"),
        (16, "emerald"),
        (21, "rust"),
    ]
    for cx0, cramp in cyl_specs:
        # Domed cylinder body (width 5, y=8..26)
        c.stroke_rect(cx0, 9, 5, 17, R("ink", 0))
        c.hline(cx0 + 1, cx0 + 3, 8, R("ink", 0))
        c.vline(cx0 + 1, 9, 25, R(cramp, 5))
        c.vline(cx0 + 2, 9, 25, R(cramp, 4))
        c.vline(cx0 + 3, 9, 25, R(cramp, 2))
        c.hline(cx0 + 1, cx0 + 3, 9, R(cramp, 6))  # 3/4 shoulder highlight
        c.hline(cx0 + 1, cx0 + 3, 12, R("vsteel", 6))  # neck stencil band

        # Brass top valve stem & round pressure regulator gauge (y=4..8)
        c.fill_rect(cx0 + 1, 5, 3, 3, R("ink", 0))
        c.set(cx0 + 2, 5, R("amber", 6))
        c.set(cx0 + 2, 6, R("amber", 5))
        c.set(cx0 + 3, 5, R("vsteel", 7))  # miniature dial face
        c.set(cx0 + 1, 4, R("crimson" if cramp == "rust" else "cyan", 5))

    # Center divider post + taut galvanized safety chain strap across y=17..18
    c.vline(15, 7, 26, R("vsteel", 4))
    for x in range(4, 28):
        if x % 2 == 0:
            c.set(x, 17, R("vsteel", 6))
            c.set(x, 18, R("ink", 0))
        else:
            c.set(x, 17, R("ink", 0))
            c.set(x, 18, R("vsteel", 4))
    return c.im


def build_twin_ac_ground() -> Image.Image:
    """10. cp-v1-prop-twin-ac-ground (2x2, 32x32): twin ground HVAC condenser boxes + 6-blade fans + pipe."""
    c = Canvas(32, 32)
    _shadow_rect(c, 2, 26, 30, 30, shift_r=1)

    # Concrete mounting pads beneath twin AC units
    for px in (3, 9, 16, 22):
        c.stroke_rect(px, 27, 4, 3, R("ink", 0))
        c.hline(px + 1, px + 2, 28, R("sconcrete", 4))

    # Shared/twin 3/4 sheet-metal condenser box (x=2..26, top lid y=6..12, front y=13..28)
    _box34(c, 2, 6, 25, 7, 16, "sconcrete", top_idx=5, front_idx=3, seed=139, bevel_corners=False)
    # Center vertical unit division seam at x=14
    c.vline(14, 6, 27, R("ink", 0))
    c.vline(13, 7, 11, R("sconcrete", 6))
    # Top inspection panel seams & bolts
    c.stroke_rect(4, 8, 8, 3, R("sconcrete", 3))
    c.stroke_rect(16, 8, 8, 3, R("sconcrete", 3))
    c.hline(3, 25, 12, R("vsteel", 6))  # crisp front drip-lip bevel!

    # Twin circular recessed 6-blade fan grilles (left cx=8, cy=20; right cx=20, cy=20)
    for fcx in (8, 20):
        fcy = 20
        for y in range(14, 27):
            for x in range(fcx - 5, fcx + 6):
                dx, dy = x - fcx, y - fcy
                d2 = dx * dx + dy * dy
                if d2 > 26:
                    continue
                if d2 >= 19:
                    c.set(x, y, R("ink", 0 if dy < 0 else 2))
                else:
                    c.set(x, y, R("ink", 0))
        # 6-blade swept fan rotor + central steel hub inside dark shroud
        blades = [
            (0, -3), (0, -4), (3, -2), (3, -1), (3, 2), (2, 3),
            (0, 3), (0, 4), (-3, 2), (-3, 1), (-3, -2), (-2, -3),
            (-1, -2), (2, -1), (1, 2), (-2, 1),
        ]
        for bdx, bdy in blades:
            c.set(fcx + bdx, fcy + bdy, R("vsteel", 4 if bdy <= 0 else 2))
        # Subtle protective wire cross-bars + bright center cap
        c.hline(fcx - 4, fcx + 4, fcy, R("wetslate", 3))
        c.fill_rect(fcx - 1, fcy - 1, 3, 3, R("vsteel", 5))
        c.set(fcx, fcy, R("vsteel", 7))

    # Manufacturer badge & cyan status LED on upper-right corner of each unit
    c.fill_rect(11, 14, 2, 1, R("amber", 5))
    c.fill_rect(23, 14, 2, 1, R("cyan", 6))

    # Side copper coolant manifold & foam-insulated pipes (x=26..30, y=11..28)
    c.stroke_rect(26, 12, 4, 4, R("ink", 0))
    c.fill_rect(27, 13, 2, 2, R("amber", 5))  # brass service valve
    for y in range(15, 29):
        c.set(27, y, R("rust", 5 if y % 3 else 4))     # copper high-pressure line
        c.set(28, y, R("amber", 6 if y % 4 == 0 else 4))
        c.set(29, y, R("wetslate", 4 if y % 2 else 2))  # insulated suction line
        c.set(30, y, R("ink", 0))
    return c.im


def build_cooling_chiller_skid() -> Image.Image:
    """11. cp-v1-prop-cooling-chiller-skid (3x2, 48x32): cryo frost tank + copper manifold + louver box."""
    c = Canvas(48, 32)
    _shadow_rect(c, 2, 26, 45, 30, shift_r=1)

    # Heavy welded steel I-beam skid base (x=2..45, y=24..29)
    _box34(c, 2, 24, 44, 2, 4, "vsteel", top_idx=4, front_idx=2, seed=151, bevel_corners=False)
    for fx in (8, 22, 36):
        c.fill_rect(fx, 26, 4, 2, R("ink", 0))
    _hazard_band(c, 3, 26, 6, 27, period=4)
    _hazard_band(c, 41, 26, 44, 27, period=4)

    # Horizontal cylindrical liquid-nitrogen frost tank (x=3..29, y=6..23)
    # Dual dark steel saddle cradles under tank
    for sx in (8, 21):
        c.fill_rect(sx, 21, 4, 4, R("ink", 0))
        c.vline(sx + 1, 21, 24, R("vsteel", 3))
    for y in range(6, 23):
        dy = (y - 14.0) / 8.0
        inset = 2 if abs(dy) > 0.85 else (1 if abs(dy) > 0.65 else 0)
        xl, xr = 3 + inset, 29 - inset
        for x in range(xl, xr + 1):
            if y in (6, 22) or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y <= 9:
                # Frosted top highlight plane!
                c.set(x, y, R("vsteel", 7 if (y == 8 and 6 < x < 25) else 6))
            elif y <= 13:
                c.set(x, y, R("cyanwash", 6 if y <= 11 else 5))
            elif y <= 18:
                c.set(x, y, R("vsteel", 4 if y <= 16 else 3))
            else:
                c.set(x, y, R("vsteel", 2))
    # Tank circumferential weld bands + glowing cyan cryo level sight-glass & gauge
    for wx in (10, 22):
        c.vline(wx, 7, 21, R("vsteel", 3))
    c.stroke_rect(14, 11, 5, 8, R("ink", 0))
    c.vline(15, 12, 17, R("cyan", 7))
    c.vline(16, 12, 17, R("cyan", 5))
    c.vline(17, 12, 17, R("holoblue", 4))
    # Top pressure relief stack
    c.stroke_rect(15, 3, 4, 4, R("ink", 0))
    c.fill_rect(16, 4, 2, 2, R("cyan", 6))

    # Right-side louvered chiller compressor cabinet (x=32..44, y=8..24)
    _box34(c, 32, 8, 13, 5, 11, "vibushi", top_idx=4, front_idx=2, seed=157)
    for ly in range(15, 22, 2):
        c.hline(34, 42, ly, R("ink", 0))
        c.hline(34, 42, ly + 1, R("vsteel", 3))
    c.set(35, 13, R("emerald", 6))
    c.set(37, 13, R("cyan", 6))
    c.set(41, 13, R("crimson", 5))

    # Copper manifold & brass valves bridging tank to chiller box (x=28..33, y=12..21)
    c.fill_rect(28, 13, 5, 3, R("rust", 5))
    c.hline(28, 32, 13, R("amber", 6))
    c.fill_rect(28, 18, 5, 3, R("rust", 4))
    c.hline(28, 32, 18, R("amber", 5))
    c.fill_rect(29, 11, 3, 3, R("crimson", 5))  # red shutoff wheel
    return c.im


def build_cable_spool_wooden() -> Image.Image:
    """12. cp-v1-prop-cable-spool-wooden (2x2, 32x32): 3/4 wooden cable reel + cyan-striped fiber coil."""
    c = Canvas(32, 32)
    _shadow_ellipse(c, 15.5, 27.0, 12.8, 3.8)

    # 1) Rear/Left circular 3/4 timber flange rim (cx=8.5, cy=16.0, rx=5.5, ry=11.0)
    for y in range(4, 29):
        for x in range(2, 15):
            d = ((x - 8.5) / 5.5) ** 2 + ((y - 16.0) / 11.0) ** 2
            if d > 1.08:
                continue
            if d > 0.80:
                c.set(x, y, R("ink", 0))
            elif x <= 6 or y <= 7 or y >= 25:
                rmp = "amber" if (y // 3) % 2 == 0 else "vwood"
                tone = 4 if y < 12 else (3 if y < 20 else 2)
                c.set(x, y, R(rmp, tone))
            else:
                c.set(x, y, R("vdarkwood", 2))

    # 2) Thick coiled dark fiber-optic cable bundle wrapped around core (x=8..21, y=7..25)
    for y in range(7, 26):
        dy = abs(y - 16.0) / 9.0
        inset = 1 if dy > 0.78 else 0
        for x in range(8 + inset, 22):
            if y in (7, 25):
                c.set(x, y, R("ink", 0))
                continue
            strand = (x - 8) % 3
            if strand == 0:
                c.set(x, y, R("ink", 0))
            elif strand == 1:
                if 9 <= y <= 13:
                    c.set(x, y, R("cyan", 6 if y <= 10 else 4))
                elif 14 <= y <= 18:
                    c.set(x, y, R("wetslate", 5 if y <= 15 else 3))
                else:
                    c.set(x, y, R("ink", 1))
            else:
                c.set(x, y, R("wetslate", 4 if y < 13 else 2))

    # 3) Front/Right broad circular 3/4 wooden flange face (cx=22.0, cy=16.0, rx=6.2, ry=11.0)
    for y in range(4, 29):
        for x in range(15, 29):
            d = ((x - 22.0) / 6.2) ** 2 + ((y - 16.0) / 11.0) ** 2
            if d > 1.06:
                continue
            if d > 0.80:
                c.set(x, y, R("ink", 0))
            elif d > 0.64 and x < 22:
                # 3/4 plank rim bevel highlight!
                c.set(x, y, R("amber", 5 if y < 15 else 3))
            else:
                # Horizontal timber planks with dark plank seams at y=10, 16, 22
                if y in (10, 21):
                    c.set(x, y, R("vdarkwood", 2))
                else:
                    rmp = "vwood" if ((y // 5) % 2 == 0) else "rust"
                    tone = 5 if (y < 13 and x < 24) else (4 if y < 20 else 3)
                    c.set(x, y, R(rmp, tone))

    # Iron center axle hub & perimeter tie-bolts on front flange
    c.stroke_rect(20, 14, 5, 5, R("ink", 0))
    c.fill_rect(21, 15, 3, 3, R("vsteel", 5))
    c.set(22, 16, R("ink", 0))  # spindle bore!
    for bx, by in ((22, 7), (22, 24), (18, 12), (26, 12), (18, 20), (26, 20)):
        c.set(bx, by, R("vsteel", 6))

    # Wooden wedge chock blocks wedged at base (y=26..29)
    for wx in (4, 19):
        c.stroke_rect(wx, 26, 6, 4, R("ink", 0))
        c.hline(wx + 1, wx + 4, 27, R("amber", 5))
        c.hline(wx + 1, wx + 4, 28, R("rust", 3))

    # Loose fiber-optic cable tail snaking onto ground with cyan/amber connector
    for tx, ty in ((14, 25), (15, 26), (16, 27), (17, 28), (25, 28), (26, 29), (27, 29), (28, 29)):
        c.set(tx, ty, R("ink", 0))
    c.set(28, 28, R("cyan", 6))
    c.set(29, 28, R("amber", 6))
    return c.im


def build_scrap_cyber_cart() -> Image.Image:
    """13. cp-v1-prop-scrap-cyber-cart (2x2, 32x32): 3/4 metal pushcart + CRT + droid arm + wires."""
    c = Canvas(32, 32)
    _shadow_rect(c, 3, 26, 28, 30, shift_r=1)

    # Tall tubular push-handle on left (x=2..6, y=6..22)
    c.stroke_rect(2, 6, 4, 3, R("ink", 0))
    c.hline(3, 4, 7, R("crimson", 4))  # rubber grip!
    for y in range(8, 22):
        c.set(3, y, R("ink", 0))
        c.set(4, y, R("vpipe", 5))
        c.set(5, y, R("ink", 0))

    # Scrap payload piled on flatbed BEFORE front siderail:
    # 1) Cracked CRT monitor on left of bed (x=6..16, y=8..19)
    _box34(c, 6, 8, 11, 4, 8, "sconcrete", top_idx=5, front_idx=3, seed=173)
    c.stroke_rect(8, 13, 7, 5, R("ink", 0))
    c.fill_rect(9, 14, 5, 3, R("vglass", 2))
    c.set(9, 14, R("vglass", 6))
    c.set(11, 14, R("ink", 0))
    c.set(11, 15, R("ink", 0))
    c.set(12, 16, R("ink", 0))

    # 2) Salvaged white/steel cyber-droid mechanical arm on right (x=16..29, y=7..19)
    # Shoulder servo block
    _box34(c, 16, 11, 8, 3, 5, "vsteel", top_idx=6, front_idx=4, seed=179)
    c.set(19, 15, R("cyan", 6))  # power core LED
    # Articulated forearm boom & amber hydraulic piston angling up-right
    for i in range(6):
        ax, ay = 20 + i, 12 - (i // 2)
        c.stroke_rect(ax, ay, 3, 3, R("ink", 0))
        c.set(ax + 1, ay + 1, R("vsteel", 7 if i % 2 == 0 else 5))
    c.hline(19, 23, 13, R("amber", 5))  # hydraulic actuator!
    # 3-fingered mechanical claw overhanging right edge (x=25..29, y=8..13)
    c.fill_rect(26, 8, 3, 2, R("ink", 0))
    c.set(27, 8, R("vsteel", 6))
    c.fill_rect(26, 11, 3, 2, R("ink", 0))
    c.set(27, 12, R("vsteel", 5))

    # 3) Tangled copper wires & neon ribbon cables draped over load
    for wx, wy, wr in ((14, 17, "rust"), (15, 18, "amber"), (16, 18, "cyan"), (17, 19, "magenta"), (15, 20, "rust")):
        c.set(wx, wy, R(wr, 5))

    # Welded steel & rusty flatbed deck (x=4..27, y=19..24)
    _box34(c, 4, 19, 24, 2, 4, "vpipe", top_idx=4, front_idx=2, seed=181, bevel_corners=False)
    for rx in (8, 15, 22):
        c.set(rx, 21, R("rust", 4))
        c.set(rx + 1, 21, R("rust", 3))

    # Twin spoked rubber pushcart wheels (y=23..29)
    _draw_wheel_34(c, cx=9, cy=26, r=3, glow_ramp=None)
    _draw_wheel_34(c, cx=22, cy=26, r=3, glow_ramp=None)
    return c.im


def build_portable_generator() -> Image.Image:
    """14. cp-v1-prop-portable-generator (2x2, 32x32): tubular-frame street generator + cyan meter + cord."""
    c = Canvas(32, 32)
    _shadow_rect(c, 3, 26, 29, 30, shift_r=1)

    # Rubber anti-vibration feet
    for fx in (5, 23):
        c.fill_rect(fx, 27, 4, 3, R("ink", 0))
        c.hline(fx + 1, fx + 2, 28, R("wetslate", 3))

    # Recessed dark engine/inverter block (x=5..25, y=13..26)
    _box34(c, 5, 13, 21, 2, 12, "wetslate", top_idx=3, front_idx=2, seed=191)
    # Finned air-cooled engine head & muffler on left (x=6..13, y=16..24)
    for fy in range(16, 24, 2):
        c.hline(7, 12, fy, R("vsteel", 4))
        c.hline(7, 12, fy + 1, R("ink", 0))
    c.fill_rect(6, 17, 2, 4, R("rust", 3))  # hot exhaust manifold tint!

    # Right-side inverter control faceplate: glowing cyan LED meter + twin covered AC sockets
    c.stroke_rect(14, 15, 10, 9, R("ink", 0))
    c.fill_rect(15, 16, 8, 7, R("vibushi", 2))
    # Cyan LED digital readout
    c.fill_rect(16, 17, 5, 2, R("ink", 0))
    c.set(16, 17, R("cyan", 7))
    c.set(17, 17, R("cyan", 6))
    c.set(18, 17, R("cyan", 5))
    c.set(22, 17, R("emerald", 6))  # power-good LED
    # Covered yellow/red industrial twist-lock outlets
    c.fill_rect(16, 20, 3, 2, R("amber", 5))
    c.fill_rect(20, 20, 3, 2, R("crimson", 4))

    # Broad 3/4 amber/rust top fuel & battery pack plane (x=5..25, y=7..14)
    _box34(c, 5, 7, 21, 5, 3, "amber", top_idx=5, front_idx=4, seed=193)
    # Knurled black/steel fuel cap on 3/4 top plane
    c.stroke_rect(9, 6, 5, 4, R("ink", 0))
    c.hline(10, 12, 7, R("vsteel", 5))
    c.hline(17, 22, 9, R("rust", 4))

    # Heavy outer tubular steel roll-cage bars framing left, right & top-front
    for rx in (3, 25):
        c.stroke_rect(rx, 6, 3, 22, R("ink", 0))
        c.vline(rx + 1, 7, 26, R("vsteel", 5 if rx == 3 else 4))
    c.hline(4, 26, 6, R("ink", 0))
    c.hline(4, 26, 26, R("vsteel", 3))

    # Coiled black/orange heavy-duty power cable hung on right side hook (x=27..30, y=14..25)
    for y in range(15, 25):
        c.set(27, y, R("ink", 0))
        c.set(28, y, R("lantern", 5) if y % 3 == 0 else R("ink", 2))
        c.set(29, y, R("ink", 0))
    return c.im


def build_fire_hydrant_valve() -> Image.Image:
    """15. cp-v1-prop-fire-hydrant-valve (1x2, 16x32): chunky crimson/amber twin street hydrant."""
    c = Canvas(16, 32)
    _shadow_ellipse(c, 8.0, 28.0, 6.2, 2.2)

    # Bolted cast-iron street flange base (x=3..12, y=25..29)
    _box34(c, 3, 25, 10, 2, 3, "vsteel", top_idx=4, front_idx=2, seed=197)
    for bx in (4, 7, 10):
        c.set(bx, 26, R("vsteel", 6))

    # Stout fluted crimson hydrant barrel (x=4..11, y=11..25)
    for y in range(11, 26):
        for x in range(4, 12):
            if x in (4, 11) or y == 25:
                c.set(x, y, R("ink", 0))
            elif y in (12, 13):
                # High-visibility amber reflective neck collar!
                c.set(x, y, R("amber", 6 if x <= 7 else 4))
            elif x == 5:
                c.set(x, y, R("redvend", 6))
            elif x <= 7:
                c.set(x, y, R("redvend", 4))
            elif x == 8:
                c.set(x, y, R("crimson", 3))
            else:
                c.set(x, y, R("redvend", 2))

    # Domed 3/4 hydrant bonnet & brass pentagon operating nut (y=5..11)
    c.stroke_rect(4, 8, 8, 4, R("ink", 0))
    c.hline(5, 10, 9, R("redvend", 5))
    c.hline(5, 10, 10, R("crimson", 4))
    c.stroke_rect(5, 6, 6, 3, R("ink", 0))
    c.hline(6, 9, 7, R("redvend", 6))
    # Brass top operating nut
    c.stroke_rect(6, 4, 4, 3, R("ink", 0))
    c.hline(7, 8, 5, R("amber", 7))

    # Left & Right protruding brass twin hose nozzle caps (x=1..4 and x=11..14, y=15..19)
    for nx in (1, 11):
        c.stroke_rect(nx, 15, 4, 5, R("ink", 0))
        c.fill_rect(nx + 1, 16, 2, 3, R("amber", 6 if nx == 1 else 5))
        c.set(nx + 1, 16, R("amber", 7))

    # Center front pumper steamer cap + hanging steel retention chain + smart sensor LED
    c.stroke_rect(6, 16, 4, 4, R("ink", 0))
    c.fill_rect(7, 17, 2, 2, R("amber", 6))
    c.set(7, 14, R("cyan", 6))  # smart municipal water-pressure telemetry LED!
    for cx_p, cy_p in ((4, 20), (5, 21), (6, 21), (9, 21), (10, 21), (11, 20)):
        c.set(cx_p, cy_p, R("vsteel", 5))
    return c.im


def build_utility_pole_trans() -> Image.Image:
    """16. cp-v1-prop-utility-pole-trans (2x4, 32x64): Kowloon concrete pole + transformer + 'ネ' placard."""
    c = Canvas(32, 64)
    _shadow_ellipse(c, 15.0, 59.5, 7.5, 2.8)

    # Concrete curb collar at base (x=10..19, y=56..61)
    _box34(c, 10, 56, 10, 2, 4, "sconcrete", top_idx=4, front_idx=2, seed=211)

    # Main tapered concrete utility pole shaft (y=2..57)
    for y in range(2, 58):
        xl = 11 if y >= 36 else 12
        xr = 18 if y >= 36 else 17
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 2:
                c.set(x, y, R("ink", 0))
            elif 46 <= y <= 54:
                # Yellow/black Kowloon lower hazard wrap!
                phase = (x + y) % 5
                c.set(x, y, R("amber", 6 if x <= 14 else 4) if phase < 3 else R("ink", 0))
            elif x == xl + 1:
                c.set(x, y, R("sconcrete", 6))
            elif x <= 14:
                c.set(x, y, R("sconcrete", 4))
            elif x == 15:
                c.set(x, y, R("sconcrete", 3))
            else:
                c.set(x, y, R("sconcrete", 2))
    # Pole top cap & climbing step bolts
    c.hline(13, 16, 3, R("vsteel", 6))
    for sy in range(22, 44, 5):
        c.hline(10, 11, sy, R("vsteel", 4))
        c.hline(18, 19, sy + 2, R("vsteel", 3))

    # Twin galvanized steel crossarms near top (y=6..9 and y=13..16, x=2..29)
    for ay in (6, 13):
        c.stroke_rect(2, ay, 28, 4, R("ink", 0))
        c.hline(3, 28, ay + 1, R("vsteel", 6))
        c.hline(3, 28, ay + 2, R("vsteel", 3))
        # Diagonal V-brace struts under crossarm
        c.set(10, ay + 4, R("vsteel", 4))
        c.set(11, ay + 5, R("vsteel", 4))
        c.set(19, ay + 4, R("vsteel", 3))
        c.set(18, ay + 5, R("vsteel", 3))
        # White/cyan ceramic pin insulators along top of crossarm
        for ix in (4, 8, 21, 25):
            c.stroke_rect(ix, ay - 3, 3, 4, R("ink", 0))
            c.set(ix + 1, ay - 2, R("vsteel", 7))
            c.set(ix + 1, ay - 1, R("cyanwash", 6))

    # Pole-mounted grey cylindrical high-voltage transformer drum on right (x=18..28, y=19..34)
    _draw_steel_drum(c, 18, 19, 11, 4, 11, ramp="sconcrete", rusty=False, seed=223)
    # Twin HV porcelain bushings on top of transformer + warning badge
    for bx in (20, 24):
        c.stroke_rect(bx, 16, 3, 4, R("ink", 0))
        c.set(bx + 1, 17, R("vsteel", 7))
        c.set(bx + 1, 18, R("rust", 4))
    c.fill_rect(22, 26, 3, 3, R("amber", 6))
    c.set(23, 27, R("ink", 0))

    # Coiled dark telecom cable bundle & sagging service loops (x=4..27, y=16..26 & riser conduit)
    for i in range(9):
        sag = int(2.5 * math.sin((i / 8.0) * math.pi))
        c.set(5 + i, 16 + sag, R("ink", 0))
        c.set(18 + i, 16 + sag, R("ink", 0))
    # Circular slack fiber coil strapped at x=5..10, y=18..24
    c.stroke_rect(5, 18, 6, 6, R("ink", 0))
    c.stroke_rect(6, 19, 4, 4, R("wetslate", 3))
    # Vertical steel conduit riser along pole
    c.vline(17, 34, 56, R("vpipe", 4))

    # Glowing vertical 'ネ' mini-placard mounted on left side of pole (x=3..11, y=28..41)
    c.hline(10, 11, 30, R("vsteel", 4))
    c.hline(10, 11, 38, R("vsteel", 4))
    c.stroke_rect(3, 27, 8, 14, R("ink", 0))
    c.fill_rect(4, 28, 6, 12, R("neonpurp", 1))
    c.stroke_rect(4, 28, 6, 12, R("magenta", 4))
    # Crisp 5x7 pixel katakana 'ネ' in bright cyan/white neon inside placard (x=5..9, y=30..37)
    ne_rows = [
        "..#..",
        "#####",
        "...#.",
        "..##.",
        ".###.",
        "#.#.#",
        "..#..",
    ]
    for ry, row in enumerate(ne_rows):
        for rx, ch in enumerate(row):
            if ch == "#":
                c.set(5 + rx, 30 + ry, R("cyan", 7 if ry < 3 else 6))
    return c.im


def _draw_single_scooter(c: Canvas, ox: int, oy: int, body_ramp: str) -> None:
    """Angled 3/4 electric moped/scooter (~13x23px footprint) facing front-left."""
    _shadow_ellipse(c, ox + 6.5, oy + 20.5, 5.5, 2.2)

    # Rear hub-motor wheel (back-right) & Front steerable wheel (front-left)
    _draw_wheel_34(c, cx=ox + 10, cy=oy + 17, r=3, glow_ramp=body_ramp)
    _draw_wheel_34(c, cx=ox + 3, cy=oy + 20, r=3, glow_ramp=None)

    # Kickstand
    c.set(ox + 7, oy + 21, R("ink", 0))
    c.set(ox + 6, oy + 22, R("vsteel", 4))

    # Low step-through battery floorboard connecting front shield to rear cowling
    c.stroke_rect(ox + 4, oy + 16, 6, 4, R("ink", 0))
    c.hline(ox + 5, ox + 8, oy + 17, R("wetslate", 3))
    c.hline(ox + 5, ox + 8, oy + 18, R(body_ramp, 5))

    # Painted rear cowling + dark 3/4 contoured saddle seat (ox+6..ox+12, oy+9..oy+17)
    c.stroke_rect(ox + 6, oy + 12, 7, 5, R("ink", 0))
    c.fill_rect(ox + 7, oy + 13, 5, 3, R(body_ramp, 5))
    c.hline(ox + 7, ox + 11, oy + 13, R(body_ramp, 6))
    c.set(ox + 12, oy + 13, R("crimson", 6))  # glowing LED tail-lamp!
    # Padded 3/4 top seat plane
    c.stroke_rect(ox + 6, oy + 9, 6, 4, R("ink", 0))
    c.hline(ox + 7, ox + 10, oy + 10, R("vibushi", 4))
    c.hline(ox + 7, ox + 10, oy + 11, R("ink", 2))

    # Angled front leg-shield fairing, front fender & handlebar stem (ox+1..ox+6, oy+3..oy+18)
    for dy in range(9):
        fx = ox + 2 + (dy // 4)
        fy = oy + 8 + dy
        c.stroke_rect(fx, fy, 4, 2, R("ink", 0))
        c.set(fx + 1, fy, R(body_ramp, 6 if dy < 4 else 5))
        c.set(fx + 2, fy, R(body_ramp, 4))
    # Front LED headlamp & cyan smart-dock QR dash
    c.fill_rect(ox + 1, oy + 9, 2, 2, R("cyan", 7))
    # Handlebar crossbar, grips & tiny mirror stalks (oy+3..oy+7)
    c.hline(ox + 1, ox + 6, oy + 5, R("ink", 0))
    c.hline(ox + 2, ox + 5, oy + 6, R("vsteel", 6))
    c.set(ox + 1, oy + 4, R("vsteel", 7))  # left mirror
    c.set(ox + 6, oy + 4, R("vsteel", 5))  # right mirror
    c.set(ox + 4, oy + 6, R("cyan", 6))    # speedometer screen


def build_scooter_row_3() -> Image.Image:
    """17. cp-v1-prop-scooter-row-3 (3x2, 48x32): 3 angled 3/4 electric scooters in cyan, magenta, amber."""
    c = Canvas(48, 32)
    # Subtle curbside smart-dock wheel stop strip along back
    _box34(c, 3, 25, 42, 2, 2, "sconcrete", top_idx=4, front_idx=2, seed=229)
    for dx in (10, 24, 38):
        c.set(dx, 25, R("cyan", 6))

    _draw_single_scooter(c, ox=2, oy=5, body_ramp="cyan")
    _draw_single_scooter(c, ox=17, oy=5, body_ramp="magenta")
    _draw_single_scooter(c, ox=32, oy=5, body_ramp="amber")
    return c.im


def build_cyber_rickshaw() -> Image.Image:
    """18. cp-v1-prop-cyber-rickshaw (3x2, 48x32): 3/4 neon-canopy 3-wheeled cyberpunk tuk-tuk."""
    c = Canvas(48, 32)
    _shadow_rect(c, 3, 25, 44, 30, shift_r=1)
    # Neon cyan/magenta street underglow beneath chassis!
    c.hline(12, 33, 27, R("cyan", 6))
    c.hline(15, 30, 28, R("magenta", 5))

    # Far-side rear wheel peeking out at back-right for unmistakable 3-wheel stance
    _draw_wheel_34(c, cx=41, cy=22, r=3, glow_ramp="magenta")

    # Lower chassis tub, passenger floorboard & rear engine cowling (x=8..43, y=16..26)
    _box34(c, 13, 20, 22, 2, 5, "wetslate", top_idx=4, front_idx=2, seed=233)
    # Rear engine/battery bay cowling (x=32..43, y=13..25)
    _box34(c, 32, 13, 12, 4, 9, "vblue", top_idx=5, front_idx=3, seed=239)
    c.hline(33, 42, 18, R("magenta", 5))  # neon livery stripe!
    c.hline(33, 42, 19, R("cyan", 5))
    c.fill_rect(42, 17, 2, 3, R("crimson", 6))  # rear brake lamp
    for vy in (21, 23):
        c.hline(35, 40, vy, R("ink", 0))

    # Open passenger cabin interior: warm cushioned bench seat & rear roof pillar
    _box34(c, 24, 15, 8, 3, 5, "amber", top_idx=5, front_idx=4, seed=241)
    c.vline(32, 10, 20, R("vsteel", 4))
    c.vline(21, 11, 21, R("vsteel", 5))  # B-pillar grab bar

    # Sculpted curved front cowl, raked panoramic windshield & single front fork/fender (x=4..17)
    for y in range(10, 20):
        slope = (19 - y) // 2
        xl = 7 + slope
        xr = 16
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 10:
                c.set(x, y, R("ink", 0))
            else:
                diag = (x - xl) + (y - 10)
                c.set(x, y, R("vglass", 7 if diag == 3 else (5 if diag in (2, 4) else 3)))
    # Front vblue nose cone & cyclops LED headlamp
    _box34(c, 5, 18, 11, 3, 5, "vblue", top_idx=5, front_idx=4, seed=251)
    c.fill_rect(4, 19, 2, 3, R("cyan", 7))
    c.hline(3, 10, 21, R("magenta", 5))  # front fender arch

    # Broad 3/4 Neon Roof Canopy (x=11..42, y=4..12 -> 7px top plane!)
    _box34(c, 11, 4, 32, 6, 3, "vblue", top_idx=5, front_idx=3, seed=257)
    # Glowing magenta neon roof-edge tubing + illuminated 'TAXI' roof sign box
    c.hline(12, 41, 9, R("magenta", 6))
    c.hline(12, 41, 10, R("magenta", 4))
    c.stroke_rect(13, 2, 8, 4, R("ink", 0))
    c.fill_rect(14, 3, 6, 2, R("amber", 7))
    c.set(16, 3, R("crimson", 5))

    # Near-side Front Wheel (single center fork) + Near-side Rear Wheel
    _draw_wheel_34(c, cx=8, cy=25, r=4, glow_ramp="cyan")
    _draw_wheel_34(c, cx=36, cy=25, r=4, glow_ramp="magenta")
    return c.im


def build_cargo_trike_r() -> Image.Image:
    """19. cp-v1-prop-cargo-trike-r (3x2, 48x32): right-facing 3/4 industrial cargo trike + stacked crates."""
    c = Canvas(48, 32)
    _shadow_rect(c, 3, 25, 44, 30, shift_r=1)

    # Far-side rear axle wheel peeking out behind flatbed
    _draw_wheel_34(c, cx=8, cy=22, r=3, glow_ramp=None)

    # Stacked Olive & Cyan Cargo Crates on rear flatbed (x=4..25, y=6..19)
    # Bottom-left olive industrial crate
    _box34(c, 4, 11, 12, 4, 6, "vmoss", top_idx=4, front_idx=3, seed=263)
    # Bottom-right cyan cryo-polymer crate
    _box34(c, 15, 12, 11, 4, 5, "cyanwash", top_idx=5, front_idx=3, seed=269)
    c.fill_rect(18, 17, 5, 1, R("cyan", 6))
    # Upper stacked crate + orange ratchet tie-down strap!
    _box34(c, 7, 5, 12, 4, 5, "crate", top_idx=5, front_idx=3, seed=271)
    c.vline(12, 5, 19, R("lantern", 5))
    c.vline(13, 5, 19, R("ink", 0))

    # Heavy steel rear flatbed deck & hazard siderail (x=3..28, y=19..25)
    _box34(c, 3, 19, 26, 2, 5, "vsteel", top_idx=5, front_idx=3, seed=277, bevel_corners=False)
    _hazard_band(c, 4, 21, 27, 23, period=6, hi_ramp="amber", hi_idx=5)

    # Right-facing semi-enclosed operator cab & front fork (x=27..44, y=5..25)
    # Rider saddle & dark leg-well
    c.fill_rect(27, 15, 6, 8, R("ink", 1))
    c.stroke_rect(27, 14, 5, 3, R("ink", 0))
    c.hline(28, 30, 15, R("vibushi", 4))
    c.hline(30, 34, 13, R("vsteel", 6))  # handlebar!

    # Raked front windshield & amber cab nose facing RIGHT (x=32..43, y=9..23)
    for y in range(9, 18):
        slope = (17 - y) // 2
        xl = 32
        xr = 41 - slope
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 9:
                c.set(x, y, R("ink", 0))
            else:
                diag = (x - xl) + (y - 9)
                c.set(x, y, R("vglass", 7 if diag == 3 else (5 if diag in (2, 4) else 3)))
    # Amber armored front nose cowl & twin LED work-headlights on right
    _box34(c, 32, 17, 12, 3, 5, "amber", top_idx=6, front_idx=4, seed=281)
    c.fill_rect(43, 18, 2, 3, R("cyan", 7))
    # 3/4 Cab roof canopy hood (x=27..38, y=5..9)
    _box34(c, 27, 5, 12, 3, 2, "amber", top_idx=6, front_idx=4, seed=283)
    c.set(36, 4, R("amber", 7))  # cab roof beacon!

    # Near-side Rear Wheel + Front Drive Wheel
    _draw_wheel_34(c, cx=13, cy=25, r=4, glow_ramp="amber")
    _draw_wheel_34(c, cx=39, cy=25, r=4, glow_ramp="cyan")
    return c.im


def build_police_drone_dock() -> Image.Image:
    """20. cp-v1-prop-police-drone-dock (2x2, 32x32): armored vblue bollard dock + perched quad-rotor drone."""
    c = Canvas(32, 32)
    _shadow_ellipse(c, 16.0, 27.5, 12.0, 3.4)

    # Armored octagonal base plinth (x=5..26, y=25..29)
    _box34(c, 5, 25, 22, 2, 3, "sconcrete", top_idx=4, front_idx=2, seed=293)
    _hazard_band(c, 7, 27, 24, 28, period=5, hi_ramp="amber", hi_idx=5)

    # Stout armored police bollard pedestal (x=8..23, y=14..26)
    _box34(c, 8, 14, 16, 4, 9, "vblue", top_idx=5, front_idx=3, seed=307)
    # Inductive wireless charging ring on 3/4 top pad!
    c.hline(10, 21, 15, R("cyan", 7))
    c.hline(10, 21, 16, R("holoblue", 5))
    # High-contrast white/silver police livery band & telemetry panel on front face
    c.hline(9, 22, 19, R("vsteel", 7))
    c.hline(9, 22, 20, R("vsteel", 5))
    c.stroke_rect(12, 21, 8, 4, R("ink", 0))
    c.fill_rect(13, 22, 6, 2, R("ink", 1))
    c.set(14, 22, R("cyan", 6))
    c.set(17, 22, R("crimson", 6))

    # --- Perched Quad-Rotor Autonomous Police Drone (x=2..29, y=3..15) ---
    # 4 diagonal carbon-steel rotor arms
    for dx in range(5):
        c.fill_rect(8 + dx, 5 + (dx // 2), 2, 2, R("ink", 0))
        c.fill_rect(22 - dx, 5 + (dx // 2), 2, 2, R("ink", 0))
        c.fill_rect(8 + dx, 12 - (dx // 2), 2, 2, R("ink", 0))
        c.fill_rect(22 - dx, 12 - (dx // 2), 2, 2, R("ink", 0))

    # 4 3/4 elliptical ducted rotor shrouds (back-left, back-right, front-left, front-right)
    rotors = [
        (3, 3, 8, 4, "cyan"),
        (21, 3, 8, 4, "crimson"),
        (2, 10, 8, 5, "cyan"),
        (22, 10, 8, 5, "crimson"),
    ]
    for rx0, ry0, rw, rh, tip_rmp in rotors:
        c.stroke_rect(rx0, ry0, rw, rh, R("ink", 0))
        c.set(rx0, ry0, R("ink", 0))
        c.fill_rect(rx0 + 1, ry0 + 1, rw - 2, rh - 2, R("wetslate", 2))
        c.hline(rx0 + 1, rx0 + rw - 2, ry0 + 1, R("vsteel", 6))  # spinning blade blur glint
        c.set(rx0 + rw // 2, ry0 + rh // 2, R(tip_rmp, 6))       # rotor hub strobe

    # Central armored police drone fuselage & optical gimbal eye (x=10..21, y=5..14)
    _box34(c, 10, 5, 12, 5, 4, "vblue", top_idx=5, front_idx=3, seed=311)
    c.hline(12, 19, 7, R("vsteel", 7))  # police white top crest
    # Twin alternating red/blue police strobe beacons on upper carapace!
    c.fill_rect(11, 6, 2, 2, R("crimson", 6))
    c.set(11, 6, R("lantern", 7))
    c.fill_rect(19, 6, 2, 2, R("cyan", 7))
    # Front underslung red/cyan tactical scanner lens + landing skids
    c.stroke_rect(14, 10, 4, 4, R("ink", 0))
    c.fill_rect(15, 11, 2, 2, R("crimson", 6))
    c.set(15, 11, R("vsteel", 7))
    c.vline(11, 13, 15, R("vsteel", 5))
    c.vline(20, 13, 15, R("vsteel", 5))
    return c.im


# ===========================================================================
# EXPORTED PACK_B_SPECS (Exact 20 Tuples)
# ===========================================================================
PACK_B_SPECS: list[SpecTuple] = [
    ("cp-v1-prop-trash-bags-pile", "묵직한 검은 쓰레기봉투 묶음", 2, 1, "prop", None, build_trash_bags_pile),
    ("cp-v1-prop-trash-bags-cone", "골목 쓰레기봉투 더미와 주황 라바콘", 2, 2, "prop", None, build_trash_bags_cone),
    ("cp-v1-prop-traffic-cone-pair", "주황 반사띠 도로 안전 라바콘 쌍", 2, 1, "prop", None, build_traffic_cone_pair),
    ("cp-v1-prop-neon-barricade-h", "적색 경광등 공사 해저드 바리케이드", 3, 2, "fence", None, build_neon_barricade_h),
    ("cp-v1-prop-concrete-jersey-barrier", "그래피티 콘크리트 방호벽 바리케이드", 3, 2, "fence", None, build_concrete_jersey_barrier),
    ("cp-v1-prop-chainlink-fence-v", "골목 철망 보안 펜스 (세로형)", 1, 3, "fence", None, build_chainlink_fence_v),
    ("cp-v1-prop-chainlink-yard-l", "철망 펜스 화물·라바콘 야적 코너", 3, 3, "prop", None, build_chainlink_yard_l),
    ("cp-v1-prop-rusty-drum-trio", "구룡 골목 200L 철제 드럼통 3단 묶음", 2, 2, "prop", None, build_rusty_drum_trio),
    ("cp-v1-prop-gas-cylinder-rack", "고압 냉매·LP 가스통 결속 랙", 2, 2, "prop", None, build_gas_cylinder_rack),
    ("cp-v1-prop-twin-ac-ground", "노상 트윈 대형 실외기 팬 유닛", 2, 2, "prop", None, build_twin_ac_ground),
    ("cp-v1-prop-cooling-chiller-skid", "액화질소 냉각 탱크·배관 스키드", 3, 2, "prop", None, build_cooling_chiller_skid),
    ("cp-v1-prop-cable-spool-wooden", "대형 목재 광케이블 드럼 보빈", 2, 2, "prop", None, build_cable_spool_wooden),
    ("cp-v1-prop-scrap-cyber-cart", "고물 CRT·드로이드 부품 손수레", 2, 2, "prop", None, build_scrap_cyber_cart),
    ("cp-v1-prop-portable-generator", "야시장 휴대용 디젤·배터리 발전기", 2, 2, "prop", None, build_portable_generator),
    ("cp-v1-prop-fire-hydrant-valve", "고압 트윈 소화전과 배관 밸브", 1, 2, "prop", None, build_fire_hydrant_valve),
    ("cp-v1-prop-utility-pole-trans", "변압기·전선다발 구룡 콘크리트 전신주", 2, 4, "prop", None, build_utility_pole_trans),
    ("cp-v1-prop-scooter-row-3", "공유 전동 스쿠터·모페드 3대 주차열", 3, 2, "prop", None, build_scooter_row_3),
    ("cp-v1-prop-cyber-rickshaw", "네온 캐노피 3륜 사이버 툭툭 인력거", 3, 2, "prop", None, build_cyber_rickshaw),
    ("cp-v1-prop-cargo-trike-r", "화물 상자 적재 전동 3륜 카고바이크", 3, 2, "prop", None, build_cargo_trike_r),
    ("cp-v1-prop-police-drone-dock", "치안국 자율 순찰드론 충전 스테이션", 2, 2, "prop", None, build_police_drone_dock),
]


def _render_preview(items: list[tuple[str, int, int, Image.Image]], out_path: Path) -> None:
    scale = 2
    cols = 5
    cell_w = 180
    cell_h = 185
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (20, 18, 34, 255))
    dr = ImageDraw.Draw(sheet)

    for idx, (pid, tw, th, im) in enumerate(items):
        r_idx, c_idx = divmod(idx, cols)
        ox = 8 + c_idx * cell_w
        oy = 8 + r_idx * cell_h
        dr.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(34, 31, 52, 255), outline=(70, 68, 98, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px = ox + (cell_w - up.width) // 2
        py = oy + 10 + (cell_h - 36 - up.height) // 2
        for gy in range(0, up.height + 1, 16 * scale):
            dr.line([(px, py + gy), (px + up.width, py + gy)], fill=(48, 45, 70, 255))
        for gx in range(0, up.width + 1, 16 * scale):
            dr.line([(px + gx, py), (px + gx, py + up.height)], fill=(48, 45, 70, 255))
        sheet.alpha_composite(up, (px, py))
        short = pid.replace("cp-v1-prop-", "")
        dr.text((ox + 6, oy + cell_h - 22), f"{short} ({tw}x{th})", fill=(205, 228, 240, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


if __name__ == "__main__":
    assert len(PACK_B_SPECS) == 20, f"Expected 20 specs, got {len(PACK_B_SPECS)}"
    rendered: list[tuple[str, int, int, Image.Image]] = []
    seen_ids: set[str] = set()

    for pid, ko, tw, th, role, door, fn in PACK_B_SPECS:
        assert pid not in seen_ids, f"Duplicate pid: {pid}"
        seen_ids.add(pid)
        im = fn()
        exp_size = (tw * 16, th * 16)
        assert im.mode == "RGBA", f"{pid}: mode {im.mode} != RGBA"
        assert im.size == exp_size, f"{pid}: size {im.size} != {exp_size}"

        opaque = 0
        semi = 0
        pure_black = 0
        off_pal = 0
        px = im.load()
        assert px is not None
        for y in range(im.height):
            for x in range(im.width):
                r_c, g_c, b_c, a_c = px[x, y]
                if a_c == 0:
                    continue
                if a_c != 255:
                    semi += 1
                else:
                    opaque += 1
                if (r_c, g_c, b_c) == (0, 0, 0):
                    pure_black += 1
                if (r_c, g_c, b_c) not in ALLOWED_RGB:
                    off_pal += 1

        assert opaque > 0, f"{pid}: empty sprite!"
        assert semi == 0, f"{pid}: semi-transparent pixels={semi}"
        assert pure_black == 0, f"{pid}: #000000 pixels={pure_black}"
        assert off_pal == 0, f"{pid}: off-palette pixels={off_pal}"
        rendered.append((pid, tw, th, im))
        print(f"OK {pid:36s} {im.width:2d}x{im.height:2d} ({role:5s}) opaque={opaque:4d} pv=0 av=0 black=0")

    preview_file = Path("/tmp/cp_pack_b_preview.png")
    _render_preview(rendered, preview_file)
    print(f"\nVerified all {len(rendered)} PACK_B_SPECS! Preview saved to {preview_file}")
