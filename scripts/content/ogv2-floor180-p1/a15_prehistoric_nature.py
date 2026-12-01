#!/usr/bin/env python3
"""Worker A15 — Prehistoric Megafauna Fossils, Volcanic & Primeval Flora (21 pieces).

Authors 21 authentic 3/4 top-down pixel-art sprites strictly locked to `fable-city.json`
(`palette_violations == 0`, `alpha_violations == 0`, `pure_black == 0`) and publishes via
`_pal.verify_and_publish("a15", "prehistoric", items)`.
"""
from __future__ import annotations

import math
from pathlib import Path

from _pal import TRANSPARENT, Canvas, c, verify_and_publish


# ---------------------------------------------------------------------------
# Shared 3/4 Prehistoric Pixel-Sculpting Primitives
# ---------------------------------------------------------------------------

def shadow_oval(cv: Canvas, cx: float, cy: float, rx: float, ry: float, col_ramp: str = "asphalt", idx: int = 0) -> None:
    """Crisp scalloped ground contact shadow (only fills currently transparent pixels)."""
    sc = c(col_ramp, idx)
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if cv.get(x, y) != TRANSPARENT:
                continue
            jagged = (((x * 7 + y * 13) % 5) - 2) * 0.045
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 1.0 + jagged:
                cv.px(x, y, sc)


def draw_line_px(cv: Canvas, x0: float, y0: float, x1: float, y1: float, col: tuple[int, int, int, int], r: float = 0.0) -> None:
    """Pixel-stepped line with optional brush radius."""
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2.0))
    ir = int(math.ceil(r))
    for s in range(steps + 1):
        t = s / steps
        px_x = int(round(x0 + (x1 - x0) * t))
        px_y = int(round(y0 + (y1 - y0) * t))
        if r <= 0.4:
            cv.px(px_x, px_y, col)
        else:
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r + 0.25:
                        cv.px(px_x + dx, px_y + dy, col)


def sculpt_boulder(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: str = "stone",
    seed: int = 3,
    top_ratio: float = 0.42,
) -> None:
    """3/4 faceted prehistoric rock with clear sunlit top plane, vertical front crags, and material outline."""
    x_min = max(0, int(cx - rx - 2))
    x_max = min(cv.w, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(cv.h, int(cy + ry + 3))

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max):
        for x in range(x_min, x_max):
            ang = int((math.atan2(y - cy, x - cx) + math.pi) * 3.5)
            wob = (((ang * 11 + seed * 7) % 7) - 3) * 0.055
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            # Flatten bottom slightly so rock sits solidly on ground
            if ny > 0.25:
                ny *= 1.08
            if nx * nx + ny * ny <= 1.0 + wob:
                mask.add((x, y))

    top_split_y = cy - ry + (2.0 * ry * top_ratio)
    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Top-left rim gets mid-dark contour; bottom-right gets deepest ramp outline
            ei = 1 if (x < cx and y < cy) else 0
            cv.px(x, y, c(ramp, ei))
            continue

        facet = ((x // 3) * 5 + (y // 3) * 9 + seed) % 5
        if y <= top_split_y + ((x - cx) * 0.12):
            # 3/4 sunlit top plane
            if x < cx + rx * 0.25 and facet != 0:
                ci = 6 if (x < cx - rx * 0.15 and y < top_split_y - 2 and facet >= 2) else 5
            else:
                ci = 4
            cv.px(x, y, c(ramp, ci))
        else:
            # Vertical front/side rock face with craggy strata
            if abs(y - int(top_split_y + ((x - cx) * 0.12) + 1)) <= 0 and (x + seed) % 4 != 0:
                ci = 5  # Crisp ridge lip between top plane and front cliff
            elif x < cx - rx * 0.15:
                ci = 3 if facet != 0 else 4
            elif x > cx + rx * 0.30 or y > cy + ry * 0.55:
                ci = 1 if facet in (0, 1) else 2
            else:
                ci = 2 if facet in (0, 1) else 3
            # Occasional vertical rock fissure
            if (x + seed * 3) % 9 == 0 and (y + seed) % 4 != 0:
                ci = max(1, ci - 1)
            cv.px(x, y, c(ramp, ci))


def draw_moss_cap(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 5) -> None:
    """2-4px clustered moss cushion for ancient stones & logs."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            wob = ((dx * 7 + dy * 11 + seed) % 5) * 0.08
            nd = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if nd > 1.0 - wob:
                continue
            x, y = cx + dx, cy + dy
            if nd > 0.72:
                cv.px(x, y, c("moss", 1 if dy >= 0 else 2))
            else:
                cl = ((x // 2) * 3 + (y // 2) * 7 + seed) % 5
                ci = 5 if (dx + dy < -1 and cl >= 3) else (4 if cl >= 2 else 3)
                cv.px(x, y, c("moss", ci))


def draw_fern_frond(
    cv: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float = 0.22,
    width: float = 4.5,
    ramp: str = "foliage",
    bright_bias: int = 0,
) -> None:
    """Radiating pinnate prehistoric fern frond with central rachis & paired leaflets."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    # Perpendicular vector for leaflets
    px_v, py_v = -uy, ux

    steps = max(8, int(length * 1.4))
    pts: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        bx = x0 + ux * length * t
        by = y0 + uy * length * t + (t * t) * length * droop
        pts.append((bx, by, t))

    # 1) Dark outline pass around leaflets
    for i in range(1, len(pts) - 1, 2):
        bx, by, t = pts[i]
        lw = width * math.sin(math.pi * (0.12 + 0.82 * t)) * (1.0 - 0.35 * t)
        if lw < 1.0:
            continue
        for side in (-1.0, 1.0):
            tx = bx + px_v * side * lw + ux * 1.2
            ty = by + py_v * side * lw + uy * 1.2
            draw_line_px(cv, bx, by, tx, ty, c(ramp, max(0, 1 + bright_bias)), r=0.6)

    # 2) Crisp pinnate leaflet blades
    for i in range(1, len(pts) - 1, 2):
        bx, by, t = pts[i]
        lw = width * math.sin(math.pi * (0.12 + 0.82 * t)) * (1.0 - 0.35 * t)
        if lw < 0.8:
            continue
        for side in (-1.0, 1.0):
            tx = bx + px_v * side * (lw - 0.5) + ux * 1.0
            ty = by + py_v * side * (lw - 0.5) + uy * 1.0
            # Upper/sunlit side of frond gets brighter green
            sunlit = (py_v * side < 0) or (uy < -0.2 and t < 0.65)
            li = (5 if t < 0.6 else 4) if sunlit else (3 if t < 0.7 else 2)
            li = max(1, min(6, li + bright_bias))
            draw_line_px(cv, bx, by, tx, ty, c(ramp, li), r=0.35)

    # 3) Central rachis rib
    for bx, by, t in pts:
        ri = 6 if (t < 0.55 and uy <= 0.2) else (5 if t < 0.8 else 4)
        ri = max(2, min(6, ri + bright_bias))
        cv.px(int(round(bx)), int(round(by)), c("lawn" if ramp == "foliage" and ri >= 5 else ramp, min(5, ri)))


def draw_bone_curve(
    cv: Canvas,
    pts: list[tuple[float, float]],
    thickness: float = 2.2,
    ramp: str = "cream",
) -> None:
    """Sculpted curved megafauna bone segment with dark contour, shaded underside & sunlit ridge."""
    dense: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        st = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(st + (1 if i == len(pts) - 2 else 0)):
            t = s / st
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

    ir = int(math.ceil(thickness + 1.2))
    # Pass 1: Material dark outline
    for bx, by in dense:
        ix, iy = int(round(bx)), int(round(by))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if dx * dx + dy * dy <= (thickness + 0.85) ** 2:
                    cv.px(ix + dx, iy + dy, c(ramp, 0 if dy > 0 else 1))

    # Pass 2: Shaded bone body & sunlit upper-left bevel
    for bx, by in dense:
        ix, iy = int(round(bx)), int(round(by))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                d2 = dx * dx + dy * dy
                if d2 <= (thickness - 0.15) ** 2:
                    if dx + dy <= -thickness * 0.45:
                        ci = 6
                    elif dx + dy <= 0.2:
                        ci = 5
                    elif dy >= thickness * 0.4:
                        ci = 2
                    else:
                        ci = 4
                    cv.px(ix + dx, iy + dy, c(ramp, ci))


# ---------------------------------------------------------------------------
# 1. ph-f18-nat-giant-tree-fern (4x4 = 64x64)
# ---------------------------------------------------------------------------
def make_giant_tree_fern() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    shadow_oval(cv, 34, 57, 17, 5)

    # Mossy ground fern tufts & flared fibrous root buttress
    draw_moss_cap(cv, 26, 56, 7, 3, seed=2)
    draw_moss_cap(cv, 37, 56, 7, 3, seed=9)
    draw_fern_frond(cv, 28, 55, 195, 11, droop=0.15, width=2.8, ramp="foliage", bright_bias=-1)
    draw_fern_frond(cv, 36, 55, -15, 11, droop=0.15, width=2.8, ramp="foliage", bright_bias=-1)

    # Scaly fibrous trunk (y=24..58) in darkwood + wood diamond leaf-scar armor
    for y in range(24, 59):
        t = (y - 24) / 34.0
        half_w = int(round(3.6 + t * 1.4 + (2.6 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0.0)))
        cx = 32 + int(round(math.sin(t * 2.6) * 1.2))
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w:
                cv.px(x, y, c("darkwood", 0 if dx > 0 else 1))
                continue
            # Diamond cross-hatched leaf scar pattern
            scar = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            under_canopy = y < 31
            if under_canopy:
                col = c("darkwood", 1 if scar or dx > 0 else 2)
            elif scar:
                col = c("darkwood", 1 if dx >= 0 else 2)
            else:
                if dx <= -1:
                    col = c("wood", 4 if (y % 4 == 1) else 3)
                elif dx <= 1:
                    col = c("darkwood", 4 if (y % 4 == 2) else 3)
                else:
                    col = c("darkwood", 2)
            cv.px(x, y, col)

    # Back-tier radiating fronds (darker canopy depth)
    back_angles = [(-135, 22), (-102, 20), (-74, 20), (-42, 22), (168, 23), (12, 23)]
    for ang, ln in back_angles:
        draw_fern_frond(cv, 32, 23, ang, ln, droop=0.22, width=4.8, ramp="foliage", bright_bias=-1)

    # Upper/main 3/4 radiating spiral crown fronds (vivid foliage + lawn rachis)
    main_fronds = [
        (-155, 26, 0.26, 5.4, 0),
        (-118, 22, 0.18, 5.0, 1),
        (-62, 22, 0.18, 5.0, 0),
        (-24, 26, 0.26, 5.4, 0),
        (192, 25, 0.30, 5.2, 0),
        (-12, 25, 0.30, 5.2, -1),
        (146, 22, 0.25, 4.8, 0),
        (36, 22, 0.25, 4.8, -1),
        (96, 17, 0.18, 4.4, 0),
    ]
    for ang, ln, drp, wd, bb in main_fronds:
        draw_fern_frond(cv, 32, 23, ang, ln, droop=drp, width=wd, ramp="foliage", bright_bias=bb)

    # Coiled fiddlehead crosiers unfurling right in the 3/4 crown heart!
    for fcx, fcy, dir_x in ((29, 20, -1), (35, 20, 1), (32, 18, 1)):
        for sy in range(0, 6):
            cv.px(fcx, fcy + sy, c("lawn", 4))
            cv.px(fcx + dir_x, fcy + sy, c("foliage", 2))
        # Spiral coil head
        cv.rect(fcx - 1, fcy - 2, fcx + 2, fcy + 1, c("foliage", 6))
        cv.px(fcx, fcy - 1, c("yellow", 4))
        cv.px(fcx + dir_x, fcy, c("foliage", 3))

    return cv


# ---------------------------------------------------------------------------
# 2. ph-f18-nat-cycad-palm-clump (3x3 = 48x48)
# ---------------------------------------------------------------------------
def _draw_cycad_bulb(cv: Canvas, cx: int, y_top: int, y_bot: int, max_rx: int) -> None:
    """Pineapple-textured imbricated scale bulb trunk in wood & earth."""
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        rx = max(2, int(round(max_rx * (0.72 + 0.34 * math.sin(math.pi * (0.15 + 0.75 * t))))))
        for dx in range(-rx, rx + 1):
            x = cx + dx
            if abs(dx) == rx:
                cv.px(x, y, c("wood", 0 if dx > 0 else 1))
                continue
            # Imbricated diamond pineapple bracts (3x3 diamond cells)
            row = (y - y_top) // 3
            ry_in = (y - y_top) % 3
            off = 2 if (row % 2 == 1) else 0
            rx_in = (dx + rx + off) % 4
            is_crevice = (ry_in == 2) or (rx_in == 0 and ry_in == 1)
            if is_crevice:
                cv.px(x, y, c("wood", 1 if dx < 0 else 0))
            elif ry_in == 0 and rx_in in (1, 2) and dx <= 1:
                cv.px(x, y, c("earth", 4 if dx < 0 else 3))
            else:
                if dx < -rx * 0.25:
                    cv.px(x, y, c("earth", 3))
                elif dx <= rx * 0.25:
                    cv.px(x, y, c("wood", 4))
                else:
                    cv.px(x, y, c("wood", 2))


def make_cycad_palm_clump() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    shadow_oval(cv, 25, 42, 16, 4)

    # Soil & root collar
    cv.ellipse_fill(23, 42, 13, 3, c("earth", 0))
    cv.ellipse_fill(22, 41, 11, 2, c("earth", 2))

    # Back stiff cycad leaves for main plant (cx=20, cy=22)
    for ang, ln in ((-148, 17), (-115, 15), (-65, 15), (-32, 17), (175, 17)):
        draw_fern_frond(cv, 20, 22, ang, ln, droop=0.14, width=3.6, ramp="foliage", bright_bias=-1)

    # Main pineapple-textured bulb trunk
    _draw_cycad_bulb(cv, 20, 23, 41, 7)

    # Secondary smaller offset cycad pup on lower-right (cx=33, y=30..42)
    for ang, ln in ((-130, 11), (-75, 11), (-25, 12), (20, 11), (150, 10)):
        draw_fern_frond(cv, 33, 29, ang, ln, droop=0.16, width=2.8, ramp="foliage", bright_bias=0)
    _draw_cycad_bulb(cv, 33, 30, 41, 5)
    # Small orange cone bud on pup
    cv.ellipse_fill(33, 28, 2, 3, c("orange", 2))
    cv.rect(32, 26, 34, 29, c("orange", 4))
    cv.px(32, 26, c("yellow", 4))

    # Front & side stiff rosette leaves around main bulb crown
    for ang, ln, bb in ((202, 17, 0), (156, 15, 0), (115, 12, 0), (68, 12, 0), (22, 15, -1), (-8, 16, 0)):
        draw_fern_frond(cv, 20, 22, ang, ln, droop=0.18, width=3.8, ramp="foliage", bright_bias=bb)

    # Vivid central orange prehistoric cycad seed cone (strobilus)
    for dy in range(-7, 2):
        t = (dy + 7) / 8.0
        crx = max(1, int(round(3.6 * math.sin(math.pi * (0.15 + 0.78 * t)))))
        y = 21 + dy
        for dx in range(-crx, crx + 1):
            x = 20 + dx
            if abs(dx) == crx:
                cv.px(x, y, c("orange", 1 if dx > 0 else 2))
            elif (dx + dy) % 2 == 0 and dx <= 0:
                cv.px(x, y, c("yellow", 4) if dy < -2 else c("orange", 5))
            else:
                cv.px(x, y, c("orange", 4 if dx <= 0 else 3))

    return cv


# ---------------------------------------------------------------------------
# 3. ph-f18-nat-araucaria-tall (4x5 = 64x80)
# ---------------------------------------------------------------------------
def _araucaria_pad(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 1, tier_bright: int = 0) -> None:
    """Spiky scaly monkey-puzzle foliage pad with crisp upper plane & dark needle fringe."""
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 2, rx + 3):
            # Spiky imbricated edge teeth
            spike = (((dx * 5 + dy * 3 + seed) % 4) - 1.5) * 0.12
            nd = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if nd > 1.0 + spike:
                continue
            x, y = cx + dx, cy + dy
            if nd > 0.76 + spike * 0.5:
                ei = 2 if (dy < 0 and dx < rx // 2) else (0 if dy > 0 and dx > 0 else 1)
                cv.px(x, y, c("foliage", ei))
            else:
                cl = ((x // 2) * 7 + (y // 2) * 11 + seed) % 6
                if dy < -ry * 0.18 and dx < rx * 0.35:
                    ci = min(6, 5 + tier_bright if cl >= 3 else 4 + tier_bright)
                    cv.px(x, y, c("foliage" if cl % 2 == 0 else "midori", min(6, ci)))
                elif dy > ry * 0.28:
                    cv.px(x, y, c("foliage", 1 if cl < 2 else 2))
                else:
                    ci = min(5, max(2, 3 + tier_bright + (1 if cl >= 4 else 0)))
                    cv.px(x, y, c("foliage" if cl != 2 else "midori", ci))


def make_araucaria_tall() -> Canvas:
    cv = Canvas(4, 5)  # 64x80
    shadow_oval(cv, 34, 73, 18, 5)

    # Flared ancient buttress roots & mossy base (y=64..75)
    draw_moss_cap(cv, 24, 73, 6, 2, seed=4)
    draw_moss_cap(cv, 39, 73, 6, 2, seed=8)
    for y in range(18, 75):
        t = max(0.0, (y - 18) / 56.0)
        flare = 4.5 * ((t - 0.78) / 0.22) ** 2 if t > 0.78 else 0.0
        hw = int(round(3.2 + t * 1.3 + flare))
        cx = 32 + int(round(math.sin(t * 2.0) * 0.8))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                cv.px(x, y, c("wood", 0 if dx > 0 else 1))
                continue
            # Characteristic horizontal ring-scars of Araucaria trunk
            ring = (y % 5 == 0)
            if ring:
                cv.px(x, y, c("wood", 1 if dx >= 0 else 2))
            elif y % 5 == 1 and dx <= 0:
                cv.px(x, y, c("wood", 5 if dx < 0 else 4))
            else:
                ci = 4 if dx <= -1 else (3 if dx <= 1 else 2)
                cv.px(x, y, c("wood", ci))

    # Root claw ridges
    draw_line_px(cv, 29, 68, 24, 74, c("wood", 3), r=0.8)
    draw_line_px(cv, 35, 68, 40, 74, c("wood", 2), r=0.8)
    draw_line_px(cv, 32, 69, 31, 75, c("wood", 4), r=0.6)

    # Lower prehistoric branch whorl (y=46..52) — upturned candelabra limbs + pad tips
    draw_line_px(cv, 30, 50, 14, 46, c("wood", 2), r=1.1)
    draw_line_px(cv, 30, 49, 14, 45, c("wood", 4), r=0.5)
    draw_line_px(cv, 34, 50, 50, 46, c("wood", 1), r=1.1)
    draw_line_px(cv, 34, 49, 50, 45, c("wood", 3), r=0.5)
    _araucaria_pad(cv, 13, 44, 9, 4, seed=2, tier_bright=-1)
    _araucaria_pad(cv, 50, 44, 9, 4, seed=5, tier_bright=-1)
    _araucaria_pad(cv, 25, 47, 7, 3, seed=7, tier_bright=-1)
    _araucaria_pad(cv, 39, 47, 7, 3, seed=9, tier_bright=-1)

    # Middle umbrella whorl (y=31..38)
    draw_line_px(cv, 30, 37, 10, 32, c("wood", 2), r=1.1)
    draw_line_px(cv, 34, 37, 54, 32, c("wood", 1), r=1.1)
    _araucaria_pad(cv, 12, 30, 10, 5, seed=11, tier_bright=0)
    _araucaria_pad(cv, 52, 30, 10, 5, seed=14, tier_bright=0)
    _araucaria_pad(cv, 24, 33, 9, 4, seed=17, tier_bright=0)
    _araucaria_pad(cv, 40, 33, 9, 4, seed=19, tier_bright=0)

    # Broad iconic 3/4 umbrella crown at top (y=5..25)
    draw_line_px(cv, 31, 24, 15, 17, c("wood", 2), r=1.0)
    draw_line_px(cv, 33, 24, 49, 17, c("wood", 1), r=1.0)
    _araucaria_pad(cv, 15, 16, 12, 6, seed=21, tier_bright=0)
    _araucaria_pad(cv, 49, 16, 12, 6, seed=23, tier_bright=0)
    _araucaria_pad(cv, 32, 11, 16, 6, seed=29, tier_bright=1)
    _araucaria_pad(cv, 24, 18, 11, 5, seed=31, tier_bright=1)
    _araucaria_pad(cv, 40, 18, 11, 5, seed=37, tier_bright=0)
    _araucaria_pad(cv, 32, 14, 11, 5, seed=41, tier_bright=1)

    # Globular spiny Araucaria seed cones perched on upper pads
    for ccx, ccy in ((21, 14), (42, 16), (28, 31)):
        cv.ellipse_fill(ccx, ccy, 2, 2, c("cedar", 1))
        cv.rect(ccx - 1, ccy - 1, ccx + 1, ccy + 1, c("cedar", 4))
        cv.px(ccx - 1, ccy - 1, c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. ph-f18-nat-glowing-cave-shroom (3x3 = 48x48)
# ---------------------------------------------------------------------------
def _draw_glow_shroom(
    cv: Canvas,
    cx: int,
    cap_y: int,
    rx: int,
    ry: int,
    stalk_bot: int,
    stalk_lean: int,
    cap_ramp: str,
    rim_ramp: str,
    gill_ramp: str,
    spot_ramp: str,
) -> None:
    """Single 3/4 bioluminescent mushroom with curved cream stalk, gill underside, and spotted dome."""
    # Curved fleshy stalk in cream + kinari
    for y in range(cap_y + ry - 1, stalk_bot + 1):
        t = (y - (cap_y + ry - 1)) / max(1, stalk_bot - (cap_y + ry - 1))
        scx = cx + int(round(math.sin(t * math.pi * 0.85) * stalk_lean))
        sw = max(2, int(round(rx * 0.28 * (0.85 + 0.35 * t))))
        for dx in range(-sw, sw + 1):
            x = scx + dx
            if abs(dx) == sw:
                cv.px(x, y, c("cream", 0 if dx > 0 else 1))
            elif y <= cap_y + ry + 1:
                # Subtle cast glow/shadow directly under gills
                cv.px(x, y, c(gill_ramp, 2 if dx > 0 else 3))
            else:
                ci = 5 if dx < 0 else (4 if dx == 0 else 2)
                cv.px(x, y, c("cream", ci))

    # Visible 3/4 underside gill ring along front-bottom of cap
    for dx in range(-rx + 1, rx):
        gy_bot = cap_y + int(round(ry * 0.85 * math.sqrt(max(0.0, 1.0 - (dx / rx) ** 2)))) + 2
        gy_top = gy_bot - 3
        for y in range(gy_top, gy_bot + 1):
            if y == gy_bot:
                cv.px(cx + dx, y, c(cap_ramp, 0))
            else:
                # Radial luminous gills
                gi = 4 if (dx % 2 == 0) else 2
                cv.px(cx + dx, y, c(gill_ramp, gi))

    # Domed 3/4 luminous cap
    for dy in range(-ry - 2, ry + 1):
        for dx in range(-rx - 1, rx + 2):
            # Umbrella dome profile: taller curve on top, flatter 3/4 ellipse on bottom
            ny = dy / (ry * 1.25 if dy < 0 else ry * 0.78)
            nx = dx / max(1.0, rx)
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            x, y = cx + dx, cap_y + dy
            if d > 0.80:
                # Bioluminescent outer rim glow!
                if dy >= 0:
                    cv.px(x, y, c(rim_ramp, 5 if dx < 0 else 4))
                else:
                    cv.px(x, y, c(cap_ramp, 1 if dx > 0 else 2))
            else:
                dist_light = math.hypot((dx + rx * 0.3) / rx, (dy + ry * 0.35) / ry)
                if dist_light < 0.45:
                    cv.px(x, y, c(cap_ramp, 5))
                elif dist_light < 0.85:
                    cv.px(x, y, c(cap_ramp, 4))
                elif dist_light < 1.25:
                    cv.px(x, y, c(cap_ramp, 3))
                else:
                    cv.px(x, y, c(cap_ramp, 2))

    # Glowing spots scattered on upper dome
    spots = [(-rx // 2, -ry // 3, 2), (rx // 3, -ry // 2, 2), (0, -ry + 2, 1), (-rx // 4, ry // 5, 2), (rx // 2, 0, 1)]
    for sdx, sdy, sr in spots:
        sx, sy = cx + sdx, cap_y + sdy
        if sr >= 2:
            cv.rect(sx, sy, sx + 2, sy + 2, c(spot_ramp, 5))
            cv.px(sx, sy, c("coolwhite", 5))
        else:
            cv.px(sx, sy, c(spot_ramp, 5))


def make_glowing_cave_shroom() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    shadow_oval(cv, 24, 42, 17, 4)

    # Damp cave stone & moss base
    sculpt_boulder(cv, 24, 40, 15, 4, ramp="stone", seed=6, top_ratio=0.45)
    draw_moss_cap(cv, 15, 40, 5, 2, seed=3)
    draw_moss_cap(cv, 32, 41, 5, 2, seed=7)

    # Back-right medium violet-blue shroom
    _draw_glow_shroom(
        cv, cx=32, cap_y=16, rx=9, ry=6, stalk_bot=39, stalk_lean=-2,
        cap_ramp="blue", rim_ramp="pink", gill_ramp="pink", spot_ramp="pink",
    )

    # Dominant hero turquoise shroom (center-left)
    _draw_glow_shroom(
        cv, cx=18, cap_y=14, rx=12, ry=8, stalk_bot=40, stalk_lean=2,
        cap_ramp="teal", rim_ramp="teal", gill_ramp="blue", spot_ramp="teal",
    )

    # Smaller front-right pink-violet & teal shroom
    _draw_glow_shroom(
        cv, cx=30, cap_y=29, rx=8, ry=5, stalk_bot=41, stalk_lean=-1,
        cap_ramp="pink", rim_ramp="teal", gill_ramp="teal", spot_ramp="teal",
    )

    # Floating bioluminescent spore motes (strict binary alpha 255)
    for mx, my, mramp, mi in ((7, 18, "teal", 5), (11, 7, "teal", 4), (27, 6, "pink", 5), (41, 13, "blue", 5), (40, 24, "teal", 5)):
        cv.px(mx, my, c(mramp, mi))

    return cv


# ---------------------------------------------------------------------------
# 5. ph-f18-nat-lava-fumarole-vent (3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_lava_fumarole_vent() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    shadow_oval(cv, 25, 42, 19, 5)

    # Jagged black basalt volcanic cone (y=12..43)
    for y in range(12, 44):
        t = (y - 12) / 31.0
        half_w = int(round(10.5 + t * 9.5 + math.sin(y * 0.9) * 1.1))
        cx = 24 + int(round(math.sin(t * 3.1) * 0.8))
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            jagged_bot = y >= 41 + int((math.sin(x * 0.8) + 1) * 1.2)
            if jagged_bot:
                continue
            if abs(dx) == half_w or y == 42:
                cv.px(x, y, c("kuro", 0 if dx >= 0 else 1))
                continue

            # Stepped craggy basalt ribs
            rib = ((dx + int(t * 6)) // 3 + (y // 4)) % 5
            if dx < -half_w * 0.3:
                col = c("tarmac", 4 if rib >= 3 else 3)
            elif dx < half_w * 0.25:
                col = c("asphalt", 3 if rib >= 2 else 2)
            else:
                col = c("asphalt", 1 if rib >= 2 else 0)
            cv.px(x, y, col)

    # Yellow sulfur mineral crusts around upper rim flanks
    for sx, sy in ((13, 19), (14, 20), (34, 18), (35, 19), (12, 26), (36, 28)):
        cv.rect(sx, sy, sx + 2, sy + 2, c("yellow", 3))
        cv.px(sx, sy, c("yellow", 4))

    # 3/4 basalt crater rim lip & sunken glowing magma cauldron (cx=24, cy=16)
    cv.ellipse_fill(24, 16, 12, 6, c("kuro", 0))
    cv.ellipse_fill(24, 16, 11, 5, c("tarmac", 3))
    # Inner vertical crater wall (visible along north/back wall of crater in 3/4 view)
    cv.ellipse_fill(24, 16, 9, 4, c("red", 1))
    cv.ellipse_fill(24, 17, 8, 3.3, c("red", 3))
    cv.ellipse_fill(24, 17, 6.5, 2.5, c("orange", 3))
    cv.ellipse_fill(24, 17, 4.5, 1.8, c("orange", 5))
    cv.ellipse_fill(23, 17, 2.5, 1.1, c("yellow", 5))

    # Jagged cooled basalt crust rafts floating on magma + sunlit rim highlights
    for rx_x, rx_y in ((16, 12), (20, 11), (25, 11), (29, 12)):
        cv.rect(rx_x, rx_y, rx_x + 3, rx_y + 1, c("tarmac", 5))
    cv.rect(26, 16, 28, 17, c("red", 2))

    # Glowing molten lava fissure & trickle down front-left flank
    lava_path = [(21, 20), (20, 23), (19, 26), (20, 29), (18, 33), (18, 36), (19, 39)]
    for i in range(len(lava_path) - 1):
        x0, y0 = lava_path[i]
        x1, y1 = lava_path[i + 1]
        draw_line_px(cv, x0, y0, x1, y1, c("red", 2), r=1.5)
        draw_line_px(cv, x0, y0, x1, y1, c("orange", 4), r=0.7)
        if i < 4:
            draw_line_px(cv, x0, y0, x1, y1, c("yellow", 4), r=0.2)

    # Secondary glowing crack on right slope
    draw_line_px(cv, 29, 22, 32, 28, c("red", 2), r=0.9)
    draw_line_px(cv, 29, 22, 32, 28, c("orange", 3), r=0.3)

    # Erupting sparks & volcanic smoke puffs above vent
    for sx, sy, sr, si in ((21, 8, "orange", 5), (26, 6, "yellow", 5), (23, 4, "orange", 4), (28, 10, "red", 4), (18, 10, "orange", 4)):
        cv.px(sx, sy, c(sr, si))
    cv.rect(22, 6, 25, 8, c("asphalt", 3))
    cv.px(23, 5, c("asphalt", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. ph-f18-nat-bubbling-tar-pit (4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_bubbling_tar_pit() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    shadow_oval(cv, 33, 27, 29, 17)

    # Rugged stone-and-mud rim enclosing the pit
    rim_stones = [
        (14, 16, 8, 5, 2), (26, 12, 9, 5, 5), (39, 12, 9, 5, 8), (50, 17, 8, 6, 11),
        (54, 26, 7, 6, 14), (48, 35, 9, 6, 17), (35, 38, 10, 5, 20), (21, 37, 9, 5, 23),
        (10, 32, 8, 6, 26), (8, 23, 7, 6, 29),
    ]
    # Mud embankment base first
    cv.ellipse_fill(32, 25, 28, 16, c("soil", 0))
    cv.ellipse_fill(32, 24, 27, 15, c("soil", 2))
    for scx, scy, srx, sry, sd in rim_stones:
        sculpt_boulder(cv, scx, scy, srx, sry, ramp="stone", seed=sd, top_ratio=0.46)

    # Sunken tar pit inner wall (north bank visible in 3/4 view) & pitch-black bitumen pool
    cv.ellipse_fill(32, 25, 22, 11, c("asphalt", 0))
    cv.ellipse_fill(32, 24, 21, 10, c("stone", 1))  # Inner rock lip
    cv.ellipse_fill(32, 26, 20, 9, c("kuro", 0))
    cv.ellipse_fill(32, 26, 18, 7.8, c("kuro", 1))

    # Concentric glossy viscous tar ripples
    for rx_r, ry_r, col_i in ((16, 6.5, 2), (11, 4.5, 2)):
        for deg in range(0, 360, 4):
            if (deg // 20) % 2 == 0:
                rad = math.radians(deg)
                px_x = int(round(32 + math.cos(rad) * rx_r))
                px_y = int(round(26 + math.sin(rad) * ry_r))
                cv.px(px_x, px_y, c("asphalt", col_i))

    # Glossy hemispherical tar bubbles with crisp specular arcs!
    bubbles = [(20, 25, 4), (42, 28, 3), (34, 21, 2), (27, 31, 3)]
    for bx, by, br in bubbles:
        cv.ellipse_fill(bx, by + 1, br + 1, max(1, br - 1), c("asphalt", 2))  # Ripple ring
        cv.ellipse_fill(bx, by, br, br, c("kuro", 0))
        cv.ellipse_fill(bx, by, max(1, br - 1), max(1, br - 1), c("kuro", 2))
        # Upper-left glossy specular highlight
        cv.px(bx - max(1, br // 2), by - max(1, br // 2), c("coolwhite", 5))
        if br >= 3:
            cv.px(bx - max(1, br // 2) + 1, by - max(1, br // 2), c("steel", 5))
            cv.px(bx + br // 2, by + br // 2, c("asphalt", 3))

    # Half-sinking bleached megafauna femur/rib bone & horn sticking out of the tar!
    draw_bone_curve(cv, [(26, 26), (29, 20), (33, 15)], thickness=1.8, ramp="cream")
    # Femur condyle joint knobs at top end
    cv.ellipse_fill(33, 14, 2.2, 1.8, c("cream", 1))
    cv.rect(32, 13, 34, 15, c("cream", 5))
    cv.px(32, 13, c("cream", 6))
    cv.ellipse_fill(35, 16, 2.0, 1.6, c("cream", 1))
    cv.rect(34, 15, 36, 17, c("cream", 5))
    # Sticky black tar strands clinging around submerged bone base
    cv.ellipse_fill(26, 27, 4, 1.8, c("kuro", 0))
    draw_line_px(cv, 25, 26, 27, 22, c("kuro", 0), r=0.5)
    draw_line_px(cv, 28, 27, 29, 23, c("kuro", 1), r=0.4)

    return cv


# ---------------------------------------------------------------------------
# 7. ph-f18-prop-trex-skull-shrine (4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_trex_skull_shrine() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    shadow_oval(cv, 33, 39, 27, 7)

    # Tiered mossy prehistoric stone altar mound (y=26..44)
    sculpt_boulder(cv, 19, 36, 12, 7, ramp="stone", seed=4, top_ratio=0.45)
    sculpt_boulder(cv, 45, 36, 12, 7, ramp="stone", seed=9, top_ratio=0.45)
    sculpt_boulder(cv, 32, 35, 18, 8, ramp="stone", seed=12, top_ratio=0.48)
    draw_moss_cap(cv, 15, 34, 5, 2, seed=2)
    draw_moss_cap(cv, 48, 34, 5, 2, seed=6)
    draw_moss_cap(cv, 26, 40, 6, 2, seed=11)

    # Tribal red-ochre hand/chevron markings painted on front altar slab
    for ox in (28, 32, 36):
        cv.vline(ox, 37, 41, c("red", 3))
        cv.px(ox, 37, c("red", 4))
    cv.hline(27, 38, 36, c("red", 2))

    # Colossal 3/4 T-Rex Skull facing front-right (x=14..50, y=6..34)
    # Lower heavy mandible first (partially open jaw)
    draw_bone_curve(cv, [(19, 24), (27, 29), (38, 31), (47, 29)], thickness=2.4, ramp="cream")
    # Lower jaw serrated teeth pointing up
    for tx, ty in ((33, 28), (37, 29), (41, 29), (45, 28)):
        cv.vline(tx, ty - 2, ty + 1, c("cream", 6))
        cv.px(tx + 1, ty - 1, c("cream", 2))

    # Dark mouth interior shadow
    cv.rect(28, 22, 46, 28, c("ink", 0))

    # Main upper cranium & deep box-like snout in 3/4 view
    for y in range(7, 26):
        t = (y - 7) / 18.0
        # Back cranium wider/taller on left (x=15..32), massive snout extending right (x=32..49)
        x_left = 15 + int(round(max(0, (t - 0.55) * 8)))
        x_right = 49 - int(round(abs(t - 0.52) * 7))
        for x in range(x_left, x_right + 1):
            # Tapered snout top profile
            snout_top = 7 + int(round(max(0, (x - 28) * 0.24)))
            snout_bot = 24 - int(round(max(0, (42 - x) * 0.08))) if x > 28 else 25
            if y < snout_top or y > snout_bot:
                continue
            on_edge = (x == x_left or x == x_right or y == snout_top or y == snout_bot)
            if on_edge:
                cv.px(x, y, c("cream", 0 if (y == snout_bot or x == x_right) else 1))
                continue
            # 3/4 dorsal nasal/cranial roof plane (top 35%)
            if y <= snout_top + 4:
                ci = 6 if (y <= snout_top + 2 and x < 42) else 5
                cv.px(x, y, c("cream", ci))
            else:
                # Lateral maxilla & jugal bone with fossil stone mottling
                mot = ((x // 2) * 5 + (y // 2) * 7) % 6
                if mot == 0:
                    cv.px(x, y, c("stone", 4))
                else:
                    cv.px(x, y, c("cream", 4 if y < snout_bot - 3 else 3))

    # Brow ridge crest & nasal rugosity bumps
    for bx in range(24, 45, 3):
        by = 8 + int((bx - 24) * 0.20)
        cv.rect(bx, by, bx + 2, by + 2, c("cream", 6))

    # Iconic T-Rex cranial fenestrae (temporal, keyhole orbit, large antorbital, external naris)
    # Lateral temporal fenestra
    cv.ellipse_fill(19, 17, 2.3, 3.8, c("ink", 0))
    cv.px(18, 14, c("cream", 2))
    # Orbit (eye socket) with fierce overhanging brow boss
    cv.ellipse_fill(26, 16, 2.8, 3.8, c("ink", 0))
    cv.hline(24, 29, 12, c("cream", 6))
    cv.px(26, 16, c("red", 3))  # Subtle eerie shrine ember glint inside socket
    # Antorbital fenestra
    cv.ellipse_fill(35, 17, 3.6, 3.0, c("ink", 0))
    # Nostril (naris)
    cv.ellipse_fill(45, 16, 1.8, 1.4, c("ink", 0))

    # Colossal serrated maxillary teeth hanging down over dark jaw gap!
    teeth = [(30, 24, 4), (33, 24, 5), (36, 24, 4), (39, 24, 5), (42, 24, 4), (45, 23, 4), (47, 23, 3)]
    for tx, ty, th in teeth:
        for dy in range(th):
            cv.px(tx, ty + dy, c("cream", 6 if dy < th - 1 else 5))
            if dy < th - 2:
                cv.px(tx + 1, ty + dy, c("cream", 3))
            cv.px(tx - 1, ty + dy, c("cream", 0))

    # Twin lit bone-stalk ritual torches flanking front corners (x=9 & x=55)
    for tcx in (9, 55):
        # Bone pole lashed with wood/fiber
        for y in range(23, 42):
            cv.px(tcx - 1, y, c("cream", 1))
            cv.px(tcx, y, c("cream", 5))
            cv.px(tcx + 1, y, c("cream", 3))
            cv.px(tcx + 2, y, c("cream", 0))
        # Torch brazier cup
        cv.rect(tcx - 2, 21, tcx + 3, 24, c("wood", 1))
        cv.hline(tcx - 2, tcx + 3, 21, c("wood", 4))
        # Blazing tribal flame
        cv.ellipse_fill(tcx, 17, 3.2, 4.2, c("red", 3))
        cv.ellipse_fill(tcx, 17, 2.3, 3.2, c("orange", 4))
        cv.ellipse_fill(tcx, 18, 1.4, 2.0, c("yellow", 5))
        cv.px(tcx, 12, c("orange", 5))
        cv.px(tcx + 1, 13, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. ph-f18-prop-mammoth-ribcage-arch (5x3 = 80x48)
# ---------------------------------------------------------------------------
def make_mammoth_ribcage_arch() -> Canvas:
    cv = Canvas(5, 3)  # 80x48
    shadow_oval(cv, 40, 34, 35, 10)

    # Savanna earth & mossy turf mound where skeleton is half-buried
    cv.ellipse_fill(40, 35, 36, 9, c("earth", 0))
    cv.ellipse_fill(40, 34, 34, 8, c("earth", 2))
    cv.ellipse_fill(38, 33, 29, 6, c("earth", 3))
    # Dark interior hollow shadow under the ribcage arch
    cv.ellipse_fill(39, 33, 23, 5, c("asphalt", 0))

    # Small savanna grass & prehistoric fern tufts at the base
    draw_fern_frond(cv, 12, 35, -145, 9, droop=0.2, width=2.6, ramp="foliage")
    draw_fern_frond(cv, 14, 35, -45, 8, droop=0.2, width=2.4, ramp="lawn")
    draw_fern_frond(cv, 67, 35, -35, 9, droop=0.2, width=2.6, ramp="foliage")

    # Back-side mammoth ribs (receding north into earth, slightly darker kinari ramp)
    rib_stations = [20, 28, 36, 44, 52, 60]
    for i, rx_x in enumerate(rib_stations):
        spine_y = int(round(12 + ((i - 2.5) ** 2) * 0.7))
        arch_h = 15 - abs(i - 2.5) * 1.1
        # Back/north rib curving up-left then plunging into north bank
        draw_bone_curve(
            cv,
            [(rx_x, spine_y), (rx_x - 3, spine_y + 4), (rx_x - 5, int(spine_y + arch_h))],
            thickness=1.6,
            ramp="kinari",
        )

    # Heavy segmented vertebral spine arching from left (x=15) to right (x=64)
    for i in range(11):
        vx = 16 + i * 4.8
        vy = 12 + ((i - 5.0) ** 2) * 0.22
        ix, iy = int(round(vx)), int(round(vy))
        # Neural spine dorsal process sticking up-back
        cv.rect(ix - 1, iy - 5, ix + 2, iy, c("cream", 1))
        cv.vline(ix, iy - 4, iy, c("cream", 5))
        # Vertebral centrum block
        cv.ellipse_fill(ix, iy, 3.0, 2.4, c("cream", 0))
        cv.ellipse_fill(ix, iy, 2.2, 1.6, c("cream", 5))
        cv.px(ix - 1, iy - 1, c("cream", 6))

    # Front-side colossal curved mammoth ribs arching forward & plunging into savanna dirt!
    for i, rx_x in enumerate(rib_stations):
        spine_y = int(round(12 + ((i - 2.5) ** 2) * 0.7))
        end_y = int(round(37 + (1.5 - abs(i - 2.5) * 0.5)))
        bulge_x = rx_x + 4 - i // 3
        draw_bone_curve(
            cv,
            [(rx_x, spine_y + 1), (bulge_x, spine_y + 11), (bulge_x - 1, end_y)],
            thickness=2.0,
            ramp="cream",
        )
        # Displaced soil clod around embedded rib tip
        cv.ellipse_fill(bulge_x - 1, end_y + 1, 3.2, 1.5, c("earth", 1))
        cv.hline(bulge_x - 3, bulge_x + 2, end_y, c("earth", 4))

    # Weathered curved mammoth tusk fragment half-buried at right front (x=62..76)
    draw_bone_curve(cv, [(61, 29), (68, 32), (74, 27), (76, 20)], thickness=2.1, ramp="cream")
    cv.px(76, 19, c("cream", 6))

    # Foreground fern tuft overlapping middle rib base for lush 3/4 depth
    draw_fern_frond(cv, 41, 39, -120, 8, droop=0.2, width=2.5, ramp="foliage")
    draw_fern_frond(cv, 42, 39, -55, 8, droop=0.2, width=2.5, ramp="foliage")

    return cv


# ---------------------------------------------------------------------------
# 9. ph-f18-prop-triceratops-crest (3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_triceratops_crest() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    shadow_oval(cv, 25, 41, 18, 5)

    # Mossy stone & earth pedestal
    sculpt_boulder(cv, 24, 38, 16, 6, ramp="stone", seed=15, top_ratio=0.45)
    draw_moss_cap(cv, 14, 39, 5, 2, seed=4)
    draw_moss_cap(cv, 34, 39, 5, 2, seed=9)

    # Iconic wide scalloped bony neck frill (parietosquamosal shield) at x=7..35, y=6..29
    frill_cx, frill_cy = 20, 19
    for dy in range(-13, 12):
        for dx in range(-13, 14):
            # Tilted 3/4 shield ellipse
            nx = (dx + dy * 0.22) / 12.5
            ny = (dy - dx * 0.12) / 11.5
            ang = math.atan2(ny, nx)
            # Scalloped epoccipital rim osteoderms
            scallop = math.cos(ang * 9.0) * 0.075
            d = nx * nx + ny * ny
            if d > 1.0 + scallop or (dx > 5 and dy > 5):
                continue
            x, y = frill_cx + dx, frill_cy + dy
            if d > 0.82 + scallop:
                # Epoccipital hornlets & rim outline
                if scallop > 0.03 and dy < 4:
                    cv.px(x, y, c("cream", 6))
                else:
                    cv.px(x, y, c("cream", 0 if (dx + dy > 3) else 1))
            elif d > 0.68:
                cv.px(x, y, c("cream", 5 if (dx + dy < 0) else 4))
            else:
                # Concave dish of frill with vascular bone grooves
                groove = ((x + y * 2) % 6 == 0)
                cv.px(x, y, c("stone", 3) if groove else c("cream", 4 if dx + dy < 2 else 3))

    # Dual parietal fenestrae (classic fenestrated Triceratops frill openings)
    cv.ellipse_fill(15, 16, 2.4, 3.0, c("stone", 1))
    cv.ellipse_fill(24, 14, 2.4, 2.8, c("stone", 1))

    # Snout, nasal bridge & hooked parrot-like rostral beak projecting front-right (x=19..38, y=20..38)
    for y in range(20, 38):
        t = (y - 20) / 17.0
        xl = 18 + int(t * 4)
        xr = 34 + int(math.sin(t * math.pi * 0.85) * 5)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 37:
                cv.px(x, y, c("cream", 0 if x == xr or y == 37 else 1))
            elif y < 25 or x < xl + 4:
                cv.px(x, y, c("cream", 5))
            else:
                cv.px(x, y, c("cream", 4 if (x + y) % 5 != 0 else 3))

    # Hooked rostral beak tip & nostril
    draw_bone_curve(cv, [(33, 31), (38, 34), (36, 38)], thickness=1.8, ramp="stone")
    cv.ellipse_fill(33, 30, 1.5, 1.5, c("ink", 0))
    # Deep dark orbit (eye socket) under brow
    cv.ellipse_fill(24, 24, 2.2, 2.5, c("ink", 0))

    # Three iconic horns!
    # 1) Back/left brow horn sweeping forward-right
    draw_bone_curve(cv, [(19, 19), (23, 12), (29, 7)], thickness=1.8, ramp="cream")
    cv.px(30, 6, c("cream", 6))
    # 2) Front/right brow horn sweeping boldly forward-right
    draw_bone_curve(cv, [(26, 21), (33, 16), (41, 11)], thickness=2.0, ramp="cream")
    cv.px(42, 10, c("cream", 6))
    # 3) Upward nasal horn above beak
    draw_bone_curve(cv, [(34, 28), (38, 24), (40, 21)], thickness=1.5, ramp="cream")
    cv.px(40, 20, c("cream", 6))

    # Lush vine garlands & prehistoric crimson blooms draped across frill & horn bases
    vine_pts = [(11, 21), (16, 24), (22, 22), (28, 20), (31, 25)]
    for i in range(len(vine_pts) - 1):
        x0, y0 = vine_pts[i]
        x1, y1 = vine_pts[i + 1]
        draw_line_px(cv, x0, y0, x1, y1, c("foliage", 1), r=1.3)
        draw_line_px(cv, x0, y0, x1, y1, c("foliage", 4), r=0.5)
    # Red jungle blossoms along the garland
    for fx, fy in ((15, 23), (23, 21), (29, 22)):
        cv.ellipse_fill(fx, fy, 2.1, 2.1, c("red", 2))
        cv.rect(fx - 1, fy - 1, fx + 1, fy + 1, c("red", 4))
        cv.px(fx, fy, c("yellow", 5))
        cv.px(fx - 2, fy + 1, c("foliage", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. ph-f18-prop-dino-egg-clutch (3x2 = 48x32)
# ---------------------------------------------------------------------------
def _draw_dino_egg(cv: Canvas, cx: int, cy: int, rx: int, ry: int, base_ramp: str, spot_ramp: str, seed: int) -> None:
    """Plump ovoid speckled dinosaur egg with 3/4 upper-left specular sheen."""
    for dy in range(-ry - 1, ry + 1):
        for dx in range(-rx - 1, rx + 2):
            # Ovoid taper: narrower at top pole, fuller at bottom
            taper = 0.82 + 0.28 * ((dy + ry) / max(1.0, 2.0 * ry))
            nx = dx / max(1.0, rx * taper)
            ny = dy / max(1.0, ry)
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            x, y = cx + dx, cy + dy
            if d > 0.78:
                cv.px(x, y, c(base_ramp, 1 if (dx + dy < 0) else 0))
                continue
            # Speckled camouflage blotches
            sp = ((x * 5 + y * 9 + seed * 3) % 13)
            light_d = math.hypot((dx + rx * 0.32) / rx, (dy + ry * 0.35) / ry)
            if sp in (0, 1):
                cv.px(x, y, c(spot_ramp, 4 if light_d < 0.8 else 2))
            elif light_d < 0.38:
                cv.px(x, y, c(base_ramp, 6 if base_ramp == "cream" else 5))
            elif light_d < 0.85:
                cv.px(x, y, c(base_ramp, 5 if base_ramp == "cream" else 4))
            elif light_d < 1.30:
                cv.px(x, y, c(base_ramp, 4 if base_ramp == "cream" else 3))
            else:
                cv.px(x, y, c(base_ramp, 2))


def make_dino_egg_clutch() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    shadow_oval(cv, 25, 22, 20, 8)

    # Mud-and-woven-twig volcano-shaped nest mound (cx=24, cy=20, rx=19, ry=8)
    for y in range(11, 29):
        for x in range(4, 44):
            nx = (x - 24) / 19.5
            ny = (y - 20) / 8.5
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            if d > 0.84:
                cv.px(x, y, c("wood", 0 if y > 20 else 1))
                continue
            # Woven horizontal twigs & mud texture on outer nest wall
            weave = ((x + (y // 2) * 5) % 7)
            if y > 21:
                col = c("wood", 2 if weave < 3 else 3) if weave != 0 else c("straw", 2)
            else:
                col = c("straw", 4 if weave < 3 else 3) if weave != 0 else c("wood", 3)
            cv.px(x, y, col)

    # Warm recessed straw bowl interior
    cv.ellipse_fill(24, 18, 14, 5.5, c("wood", 1))
    cv.ellipse_fill(24, 19, 13, 4.6, c("straw", 1))
    for i in range(18):
        sx = 13 + (i * 7) % 22
        sy = 16 + (i * 3) % 6
        cv.hline(sx, sx + 3, sy, c("straw", 3 if i % 2 == 0 else 4))

    # 4 Giant speckled turquoise & cream dinosaur eggs nestled upright!
    _draw_dino_egg(cv, 19, 12, 4, 6, "teal", "cream", seed=2)
    _draw_dino_egg(cv, 28, 12, 4, 6, "cream", "teal", seed=5)
    _draw_dino_egg(cv, 15, 16, 4, 6, "cream", "teal", seed=8)
    _draw_dino_egg(cv, 24, 16, 5, 6, "teal", "cream", seed=11)

    # Overlapping front nest rim twigs so eggs sit deeply cradled inside the crater!
    for y in range(21, 25):
        for x in range(11, 38):
            arc_y = 21 + int(round(2.4 * math.sqrt(max(0.0, 1.0 - ((x - 24) / 14.0) ** 2))))
            if arc_y <= y <= arc_y + 2:
                if y == arc_y:
                    cv.px(x, y, c("straw", 4 if (x % 4 != 0) else 5))
                elif (x + y) % 3 == 0:
                    cv.px(x, y, c("wood", 3))
                else:
                    cv.px(x, y, c("straw", 2))

    # Protruding twig ends around nest perimeter
    for x0, y0, x1, y1 in ((7, 22, 4, 24), (40, 22, 43, 24), (13, 26, 10, 28), (35, 26, 38, 28)):
        draw_line_px(cv, x0, y0, x1, y1, c("wood", 2), r=0.5)

    return cv


# ---------------------------------------------------------------------------
# 11. ph-f18-nat-obsidian-glass-spire (3x4 = 48x64)
# ---------------------------------------------------------------------------
def _draw_obsidian_shard(
    cv: Canvas,
    apex_x: int,
    apex_y: int,
    base_y: int,
    left_w: int,
    right_w: int,
    ridge_offset: int,
) -> None:
    """Razor-faceted volcanic obsidian glass crystal with 3/4 top bevel & mirror glints."""
    h = max(1, base_y - apex_y)
    bevel_h = max(5, int(h * 0.24))
    for y in range(apex_y, base_y + 1):
        dy = y - apex_y
        if dy <= bevel_h:
            bt = dy / bevel_h
            xl = apex_x - int(round(left_w * bt))
            xr = apex_x + int(round(right_w * bt))
        else:
            bt = (dy - bevel_h) / max(1, h - bevel_h)
            xl = apex_x - left_w - int(round(bt * 1.5))
            xr = apex_x + right_w + int(round(bt * 1.5))
        rx_mid = apex_x + ridge_offset + int(round((dy / h) * 1.5))

        for x in range(xl, xr + 1):
            # Jagged stepped basal embedment
            if y >= base_y - int(((x * 5) % 3)):
                continue
            on_edge = (x == xl or x == xr or y == apex_y)
            if on_edge:
                cv.px(x, y, c("kuro", 0 if x >= rx_mid else 1))
                continue

            if dy <= bevel_h:
                # 3/4 razor top bevel plane (catches bright sky reflection!)
                if x < rx_mid:
                    cv.px(x, y, c("navy", 4 if (x + y) % 5 != 0 else 5))
                elif x == rx_mid:
                    cv.px(x, y, c("coolwhite", 5))
                else:
                    cv.px(x, y, c("navy", 2))
            else:
                # Vertical conchoidal glass faces
                conch = ((y - apex_y) % 9 in (0, 1)) and ((x + y) % 3 == 0)
                if x == rx_mid:
                    # Razor central arris edge glint
                    cv.px(x, y, c("coolwhite", 4 if dy < h * 0.65 else 2))
                elif x < rx_mid:
                    # Sunlit left obsidian plane with diagonal glass specular streaks
                    diag_glint = ((x + y) % 13 in (0, 1)) and dy < h * 0.78
                    if diag_glint:
                        cv.px(x, y, c("coolwhite", 5 if (x + y) % 13 == 0 else 3))
                    elif conch:
                        cv.px(x, y, c("navy", 3))
                    else:
                        cv.px(x, y, c("navy", 2 if x < rx_mid - 3 else 1))
                else:
                    # Deep pitch-dark mirror right plane
                    diag_sub = ((x - y) % 15 == 0) and dy < h * 0.7
                    if diag_sub:
                        cv.px(x, y, c("kuro", 4))
                    elif conch:
                        cv.px(x, y, c("kuro", 2))
                    else:
                        cv.px(x, y, c("kuro", 1 if x < xr - 2 else 0))


def make_obsidian_glass_spire() -> Canvas:
    cv = Canvas(3, 4)  # 48x64
    shadow_oval(cv, 26, 56, 19, 5)

    # Volcanic basalt rubble base
    sculpt_boulder(cv, 24, 54, 17, 6, ramp="asphalt", seed=7, top_ratio=0.45)

    # Back-left subsidiary obsidian blade
    _draw_obsidian_shard(cv, apex_x=14, apex_y=21, base_y=54, left_w=5, right_w=5, ridge_offset=-1)
    # Towering central razor spire
    _draw_obsidian_shard(cv, apex_x=25, apex_y=5, base_y=56, left_w=7, right_w=8, ridge_offset=-1)
    # Front-right angled shard
    _draw_obsidian_shard(cv, apex_x=35, apex_y=27, base_y=56, left_w=5, right_w=6, ridge_offset=0)
    # Small foreground dagger flake at front-left
    _draw_obsidian_shard(cv, apex_x=17, apex_y=39, base_y=57, left_w=4, right_w=4, ridge_offset=0)

    # Starburst glint right at hero apex
    cv.px(25, 5, c("coolwhite", 5))
    cv.px(24, 6, c("coolwhite", 5))

    return cv


# ---------------------------------------------------------------------------
# 12. ph-f18-nat-amber-resin-boulder (3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_amber_resin_boulder() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    shadow_oval(cv, 25, 40, 19, 6)

    # Split boulder halves (left lobe & right lobe separated by glowing amber seam)
    sculpt_boulder(cv, 16, 27, 11, 13, ramp="stone", seed=3, top_ratio=0.42)
    sculpt_boulder(cv, 32, 28, 11, 12, ramp="stone", seed=11, top_ratio=0.42)

    # Lush prehistoric moss caps on upper boulder shoulders
    draw_moss_cap(cv, 14, 16, 6, 3, seed=5)
    draw_moss_cap(cv, 34, 18, 6, 3, seed=9)
    draw_moss_cap(cv, 12, 38, 4, 2, seed=13)

    # Bulging translucent golden-orange fossilized amber core filling the split cleft (cx=24, cy=27)
    for y in range(15, 40):
        t = (y - 15) / 24.0
        cx = 24 + int(round(math.sin(t * 3.5) * 1.4))
        hw = int(round(1.8 + 4.8 * math.sin(math.pi * (0.08 + 0.85 * t))))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                cv.px(x, y, c("orange", 0 if dx > 0 else 1))
                continue
            # Internal golden refraction & backlit subsurface glow!
            core_d = math.hypot((dx - 0.5) / max(1.0, hw), (t - 0.52) / 0.42)
            if dx <= -hw + 2 and 0.18 < t < 0.50:
                # Upper-left glassy gem highlight
                cv.px(x, y, c("yellow", 5))
            elif core_d < 0.52:
                # Glowing golden backlit heart
                cv.px(x, y, c("yellow", 4))
            elif core_d < 0.85:
                cv.px(x, y, c("orange", 4))
            else:
                cv.px(x, y, c("orange", 3 if dx < 0 else 2))

    # Branching amber resin veins radiating across the stone faces
    veins = [
        [(21, 22), (16, 24), (12, 27)],
        [(27, 25), (33, 27), (37, 31)],
        [(23, 18), (19, 15)],
        [(26, 33), (31, 36)],
    ]
    for vpts in veins:
        for i in range(len(vpts) - 1):
            x0, y0 = vpts[i]
            x1, y1 = vpts[i + 1]
            draw_line_px(cv, x0, y0, x1, y1, c("orange", 1), r=1.0)
            draw_line_px(cv, x0, y0, x1, y1, c("orange", 4), r=0.35)
            cv.px((x0 + x1) // 2, (y0 + y1) // 2, c("yellow", 4))

    # Tiny prehistoric insect fossilized inside the central amber nodule + crisp white gem glint!
    cv.px(24, 27, c("darkwood", 0))
    cv.px(25, 28, c("darkwood", 1))
    cv.px(23, 26, c("orange", 2))  # Delicate wing silhouette
    cv.px(26, 26, c("orange", 2))
    # Crisp specular sparkle on glassy surface
    cv.rect(21, 20, 23, 22, c("white", 6))
    cv.px(23, 22, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 13. ph-f18-nat-petrified-hollow-log (4x2 = 64x32)
# ---------------------------------------------------------------------------
def make_petrified_hollow_log() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    shadow_oval(cv, 33, 25, 28, 5)

    # Cylindrical fallen petrified trunk running x=6..57, y=7..26 with 3/4 slight downward tilt
    for x in range(6, 57):
        tx = (x - 6) / 50.0
        cy = int(round(15.5 + tx * 2.5 + math.sin(tx * math.pi * 2.0) * 0.7))
        # Slight root flare at left end (tx < 0.16)
        ry = int(round(7.5 + (2.2 * (1.0 - tx / 0.16) if tx < 0.16 else 0.0)))
        for dy in range(-ry, ry + 1):
            y = cy + dy
            # Jagged broken bark silhouette at left end
            if x < 9 + ((dy * 3) % 3):
                continue
            if abs(dy) == ry:
                cv.px(x, y, c("wood", 0 if dy > 0 else 1))
                continue

            # Mineralized petrified wood-stone bands along length
            band = ((x // 4) + dy) % 6
            stone_zone = ((x + dy * 2) % 11 < 4)
            if dy <= -ry + 3:
                # 3/4 rounded sunlit top plane of trunk
                if stone_zone:
                    cv.px(x, y, c("stone", 5 if dy <= -ry + 2 else 4))
                else:
                    cv.px(x, y, c("cedar", 5 if band >= 2 else 4))
            elif dy <= 1:
                # Mid-flank bark fissures & mineralized stone grain
                fissure = ((y * 3 + x // 5) % 4 == 0)
                if fissure:
                    cv.px(x, y, c("wood", 1))
                elif stone_zone:
                    cv.px(x, y, c("stone", 3 if band >= 2 else 4))
                else:
                    cv.px(x, y, c("wood", 4 if band >= 3 else 3))
            else:
                # Shaded lower belly of fallen trunk
                cv.px(x, y, c("wood", 1 if dy >= ry - 2 else 2))

    # Gnarled broken root stubs on left end
    draw_line_px(cv, 9, 10, 4, 7, c("wood", 3), r=1.1)
    draw_line_px(cv, 9, 21, 4, 24, c("wood", 2), r=1.2)

    # Open 3/4 cross-section at right end (cx=55, cy=18) showing agatized mineral rings & hollow core!
    cv.ellipse_fill(55, 18, 5, 8, c("wood", 0))
    cv.ellipse_fill(55, 18, 4.2, 7.0, c("stone", 5))
    cv.ellipse_fill(55, 18, 3.4, 5.6, c("rooftile", 4))  # Agatized red-amber petrified ring!
    cv.ellipse_fill(55, 18, 2.5, 4.2, c("ink", 0))       # Deep hollow interior cavity
    cv.px(54, 15, c("rooftile", 6))

    # Hollow split knot-hole on top-front of trunk (cx=31, cy=15)
    cv.ellipse_fill(31, 15, 4.5, 2.6, c("wood", 1))
    cv.ellipse_fill(31, 15, 3.3, 1.7, c("ink", 0))
    cv.hline(28, 35, 17, c("cedar", 5))

    # Lush moss blankets & orange bracket fungi growing along top & flank
    draw_moss_cap(cv, 18, 10, 7, 3, seed=3)
    draw_moss_cap(cv, 43, 12, 8, 3, seed=8)
    draw_moss_cap(cv, 26, 23, 5, 2, seed=12)
    for fx, fy in ((22, 18), (47, 19)):
        cv.rect(fx, fy, fx + 3, fy + 2, c("orange", 4))
        cv.px(fx, fy, c("yellow", 4))
        cv.hline(fx, fx + 3, fy + 2, c("orange", 1))

    return cv


# ---------------------------------------------------------------------------
# 14. ph-f18-nat-steam-geyser-pool (4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_steam_geyser_pool() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    shadow_oval(cv, 33, 30, 29, 14)

    # Terraced silica sinter mineral rim (outer stepped ledges in cream/kinari)
    for step_rx, step_ry, cy_off, ci_top, ci_front in (
        (29, 13.5, 30, 4, 2),
        (26, 11.8, 29, 5, 3),
    ):
        for y in range(13, 46):
            for x in range(2, 62):
                wob = (((x * 5 + y * 7) % 5) - 2) * 0.035
                d = ((x - 32) / step_rx) ** 2 + ((y - cy_off) / step_ry) ** 2
                if d > 1.0 + wob:
                    continue
                if d > 0.88 + wob:
                    cv.px(x, y, c("cream", 0 if y > cy_off else 1))
                elif y > cy_off + step_ry * 0.45:
                    # Terraced vertical sinter travertine flutes on front rim
                    flute = (x % 3 == 0)
                    cv.px(x, y, c("cream", ci_front - (1 if flute else 0)))
                else:
                    cv.px(x, y, c("cream", ci_top + (1 if (x + y) % 5 == 0 and ci_top < 6 else 0)))

    # Thermophilic orange-and-gold bacterial mat ring lining the hot spring edge!
    cv.ellipse_fill(32, 29, 22.5, 9.5, c("orange", 3))
    cv.ellipse_fill(32, 29, 21.0, 8.6, c("yellow", 4))

    # Vivid emerald-turquoise geothermal water basin (teal + green depth gradient)
    cv.ellipse_fill(32, 29, 19.5, 7.8, c("teal", 5))
    cv.ellipse_fill(32, 29, 16.5, 6.5, c("teal", 4))
    cv.ellipse_fill(32, 29, 12.5, 4.8, c("teal", 3))
    cv.ellipse_fill(32, 29, 8.0, 3.2, c("teal", 2))
    cv.ellipse_fill(32, 29, 4.5, 1.8, c("teal", 0))  # Deep geyser vent throat

    # Sparkling concentric thermal water ripples & boiling center froth
    for rx_r, ry_r in ((14.5, 5.5), (9.5, 3.7)):
        for deg in range(0, 360, 6):
            if (deg // 30) % 2 == 0:
                rad = math.radians(deg)
                cv.px(int(round(32 + math.cos(rad) * rx_r)), int(round(29 + math.sin(rad) * ry_r)), c("teal", 5))

    # Boiling white foam ring right at the erupting center (cx=32, cy=28)
    cv.ellipse_fill(32, 28, 5.5, 2.2, c("coolwhite", 4))
    cv.ellipse_fill(32, 28, 3.8, 1.4, c("white", 6))

    # Rising billowing white steam plume (y=3..27) — narrow waist at water so bright teal pool shines clearly!
    puffs = [
        (32, 25, 3.5, 2.5),
        (31, 21, 4.5, 3.2),
        (34, 17, 5.2, 3.6),
        (29, 13, 5.8, 4.0),
        (35, 10, 5.0, 3.5),
        (31, 6, 4.5, 3.0),
    ]
    # Soft coolwhite contour first
    for pcx, pcy, prx, pry in puffs:
        cv.ellipse_fill(pcx, pcy, prx + 0.9, pry + 0.8, c("coolwhite", 2))
    for pcx, pcy, prx, pry in puffs:
        cv.ellipse_fill(pcx, pcy, prx, pry, c("coolwhite", 4))
        cv.ellipse_fill(pcx - 0.8, pcy - 0.6, prx * 0.72, pry * 0.72, c("white", 5))
        cv.ellipse_fill(pcx - 1.2, pcy - 1.0, prx * 0.42, pry * 0.42, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 15. ph-f18-nat-carnivore-pitcher-plant (2x3 = 32x48)
# ---------------------------------------------------------------------------
def _draw_pitcher_trap(cv: Canvas, cx: int, top_y: int, rx: int, h: int, flip: int = 1) -> None:
    """Spotted crimson-and-green carnivorous Nepenthes pitcher with ribbed peristome & lid."""
    # Swollen pitcher body
    for dy in range(0, h + 1):
        t = dy / max(1, h)
        # Narrow neck near top, plump swollen digestive belly in lower half
        profile = 0.72 + 0.36 * math.sin(math.pi * (0.12 + 0.82 * t))
        hw = max(1, int(round(rx * profile)))
        y = top_y + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw or dy == h:
                cv.px(x, y, c("red" if t < 0.55 else "foliage", 0 if dx > 0 else 1))
                continue
            # Gradient from green lower belly -> spotted crimson/pink upper trap
            spot = ((x * 5 + y * 7) % 6 in (0, 1))
            sunlit = (dx * flip <= 0)
            if t > 0.68:
                if spot:
                    cv.px(x, y, c("red", 3 if sunlit else 2))
                else:
                    cv.px(x, y, c("foliage", 5 if sunlit else 3))
            elif t > 0.35:
                if spot:
                    cv.px(x, y, c("foliage", 4 if sunlit else 3))
                else:
                    cv.px(x, y, c("pink" if sunlit else "red", 4 if sunlit else 3))
            else:
                cv.px(x, y, c("red", 4 if sunlit else 2))

    # Fringed ventral wings down front of pitcher
    for dy in range(3, h - 2, 2):
        cv.px(cx - flip * max(1, rx // 2), top_y + dy, c("pink", 4))

    # 3/4 dark digestive mouth opening & striped glossy peristome collar at top_y
    cv.ellipse_fill(cx, top_y, rx + 0.8, 2.4, c("red", 1))
    for dx in range(-rx, rx + 1):
        stripe_col = c("yellow", 4) if (dx % 2 == 0) else c("red", 4)
        cv.px(cx + dx, top_y - 1, c("red", 2))
        cv.px(cx + dx, top_y + 1, stripe_col)
        cv.px(cx + dx, top_y + 2, c("red", 3) if (dx % 2 == 0) else c("pink", 4))
    cv.ellipse_fill(cx, top_y, max(1.2, rx - 1.0), 1.2, c("maple", 0))

    # Overhanging veined operculum lid arched above mouth
    lid_cx = cx + flip * 1
    lid_cy = top_y - 4
    cv.ellipse_fill(lid_cx, lid_cy, rx, 2.4, c("red", 1))
    cv.ellipse_fill(lid_cx, lid_cy, max(1.5, rx - 0.8), 1.6, c("red", 4))
    cv.px(lid_cx - 1, lid_cy - 1, c("pink", 5))
    cv.vline(cx + flip * (rx - 1), top_y - 3, top_y, c("red", 3))


def make_carnivore_pitcher_plant() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    shadow_oval(cv, 16, 42, 12, 4)

    # Lush basal rosette of broad jungle leaves
    for ang, ln in ((-145, 13), (-35, 13), (170, 12), (10, 12), (125, 10), (55, 10)):
        draw_fern_frond(cv, 16, 36, ang, ln, droop=0.22, width=3.4, ramp="foliage", bright_bias=0)

    # Coiled tendrils looping out from leaf tips to suspend the pitchers!
    tendrils = [
        [(14, 35), (6, 36), (4, 30), (8, 25)],
        [(18, 35), (27, 35), (28, 27), (24, 21)],
        [(16, 36), (13, 42), (16, 34)],
    ]
    for tpts in tendrils:
        for i in range(len(tpts) - 1):
            x0, y0 = tpts[i]
            x1, y1 = tpts[i + 1]
            draw_line_px(cv, x0, y0, x1, y1, c("foliage", 1), r=0.9)
            draw_line_px(cv, x0, y0, x1, y1, c("lawn", 4), r=0.3)

    # Secondary upper-left pitcher
    _draw_pitcher_trap(cv, cx=9, top_y=15, rx=4, h=12, flip=1)
    # Secondary mid-right pitcher
    _draw_pitcher_trap(cv, cx=23, top_y=13, rx=4, h=11, flip=-1)
    # Hero large front-center spotted crimson pitcher
    _draw_pitcher_trap(cv, cx=16, top_y=21, rx=5, h=16, flip=1)

    return cv


# ---------------------------------------------------------------------------
# 16. ph-f18-str-megalith-trilithon (5x4 = 80x64)
# ---------------------------------------------------------------------------
def _sculpt_monolith_block(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    taper_top: int = 0,
    seed: int = 1,
) -> None:
    """Rough-hewn 3/4 megalithic stone block with chiseled top plane, side facet, and front face."""
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / h
        inset = int(round(taper_top * (1.0 - t)))
        wob_l = ((y * 5 + seed) % 3) // 2
        wob_r = ((y * 7 + seed * 3) % 3) // 2
        xl = x0 + inset + wob_l
        xr = x1 - inset - wob_r
        if xl >= xr:
            continue
        for x in range(xl, xr):
            on_edge = (x == xl or x == xr - 1 or y == y0 or y == y1 - 1)
            if on_edge:
                cv.px(x, y, c("stone", 0 if (x == xr - 1 or y == y1 - 1) else 1))
                continue

            grain = ((x // 3) * 7 + (y // 3) * 11 + seed) % 6
            if y < y0 + top_h:
                # 3/4 flat chiseled upper surface
                ci = 6 if (x < (xl + xr) // 2 and grain >= 2) else (5 if grain != 0 else 4)
                cv.px(x, y, c("stone", ci))
            elif y == y0 + top_h:
                # Sharp sunlit front arris edge
                cv.px(x, y, c("stone", 6 if (x + seed) % 5 != 0 else 4))
            else:
                # Vertical megalithic front & right-side bevel
                right_bevel = x >= xr - max(4, (xr - xl) // 5)
                left_chamfer = x <= xl + 2
                if right_bevel:
                    cv.px(x, y, c("stone", 1 if grain < 3 else 2))
                elif left_chamfer:
                    cv.px(x, y, c("stone", 5 if grain >= 2 else 4))
                else:
                    ci = 4 if grain == 5 else (2 if grain == 0 else 3)
                    cv.px(x, y, c("stone", ci))


def make_megalith_trilithon() -> Canvas:
    cv = Canvas(5, 4)  # 80x64
    # Cast shadows for left pillar, right pillar, and overhead lintel bridge
    shadow_oval(cv, 22, 56, 13, 5)
    shadow_oval(cv, 59, 56, 13, 5)
    cv.rect(28, 54, 54, 58, c("asphalt", 0))

    # Twin upright monolith orthostats (left x=12..30, right x=50..68, y=22..57)
    _sculpt_monolith_block(cv, 12, 22, 30, 57, top_h=4, taper_top=2, seed=4)
    _sculpt_monolith_block(cv, 50, 22, 68, 57, top_h=4, taper_top=2, seed=11)

    # Deep contact shadow directly beneath lintel on top of the two uprights
    cv.rect(14, 27, 29, 30, c("stone", 0))
    cv.rect(51, 27, 66, 30, c("stone", 0))
    cv.rect(14, 30, 29, 32, c("stone", 1))
    cv.rect(51, 30, 66, 32, c("stone", 1))

    # Colossal horizontal capstone lintel boulder (x=6..74, y=5..28, clear 11px 3/4 top plane!)
    _sculpt_monolith_block(cv, 6, 5, 74, 28, top_h=11, taper_top=2, seed=19)

    # Weather cracks on monoliths
    draw_line_px(cv, 24, 5, 22, 14, c("stone", 2), r=0.3)
    draw_line_px(cv, 58, 17, 60, 26, c("stone", 1), r=0.3)
    draw_line_px(cv, 18, 38, 21, 47, c("stone", 1), r=0.3)

    # Sacred prehistoric sun-spiral petroglyph carved & ochre-inlaid on center of lintel front face (cx=40, cy=22)
    for deg in range(0, 760, 12):
        rad = math.radians(deg)
        r_sp = 0.6 + (deg / 760.0) * 4.4
        sx = int(round(40 + math.cos(rad) * r_sp * 1.25))
        sy = int(round(22 + math.sin(rad) * r_sp * 0.85))
        cv.px(sx, sy + 1, c("stone", 1))  # Chiselled shadow groove
        cv.px(sx, sy, c("yellow" if deg < 360 else "orange", 4))
    # Radiating sun ticks flanking the spiral
    for rx_off in (-9, -7, 7, 9):
        cv.px(40 + rx_off, 22, c("orange", 4))

    # Ancient moss cushions on capstone shoulders & base wedging stones
    draw_moss_cap(cv, 16, 9, 7, 3, seed=2)
    draw_moss_cap(cv, 63, 10, 6, 3, seed=7)
    sculpt_boulder(cv, 11, 55, 5, 3, ramp="flagstone", seed=3)
    sculpt_boulder(cv, 29, 56, 4, 3, ramp="flagstone", seed=6)
    sculpt_boulder(cv, 50, 56, 4, 3, ramp="flagstone", seed=9)
    sculpt_boulder(cv, 68, 55, 5, 3, ramp="flagstone", seed=12)
    draw_moss_cap(cv, 21, 56, 5, 2, seed=15)
    draw_moss_cap(cv, 59, 56, 5, 2, seed=18)

    return cv


# ---------------------------------------------------------------------------
# 17. ph-f18-prop-sundial-menhir (2x4 = 32x64)
# ---------------------------------------------------------------------------
def make_sundial_menhir() -> Canvas:
    cv = Canvas(2, 4)  # 32x64
    # Long angled sundial gnomon shadow cast to the bottom-right!
    shadow_oval(cv, 18, 56, 12, 5)
    draw_line_px(cv, 19, 55, 29, 51, c("asphalt", 0), r=2.2)

    # Ring of small alignment dial cobbles around base
    for bx, by in ((6, 54), (10, 58), (16, 59), (22, 58), (26, 54)):
        sculpt_boulder(cv, bx, by, 3, 2, ramp="flagstone", seed=bx)
    draw_moss_cap(cv, 13, 57, 4, 2, seed=4)

    # Tall tapered standing menhir monolith (y=6..57)
    for y in range(6, 58):
        t = (y - 6) / 51.0
        hw = int(round(4.2 + t * 4.5))
        cx = 15
        for dx in range(-hw, hw + 1):
            x = cx + dx
            # Pointed/chamfered 3/4 pyramidal apex at y=6..13
            if y < 13 and abs(dx) > (y - 5) * 0.85:
                continue
            on_edge = (abs(dx) == hw or y == 6 or y == 57 or (y < 13 and abs(dx) >= int((y - 5) * 0.85)))
            if on_edge:
                cv.px(x, y, c("stone", 0 if (dx > 0 or y == 57) else 1))
                continue

            grain = ((x // 2) * 5 + (y // 3) * 9) % 6
            if y <= 13:
                # 3/4 chamfered apex top plane
                cv.px(x, y, c("stone", 6 if dx <= 0 else 4))
            elif dx < -hw + 3:
                # Sunlit left facet
                cv.px(x, y, c("stone", 5 if grain != 0 else 6))
            elif dx > hw - 3:
                # Shaded right facet with calendar tally notches!
                notch = (20 <= y <= 46) and (y % 4 == 0)
                cv.px(x, y, c("stone", 0 if notch else (1 if grain < 3 else 2)))
            else:
                # Broad front face
                cv.px(x, y, c("stone", 4 if grain >= 4 else 3))

    # Bold prehistoric red-ochre & yellow-ochre sun-ray painting on front face (cx=15, cy=27)
    scx, scy = 15, 27
    # Radiating ochre sun rays
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        x0 = scx + math.cos(rad) * 3.2
        y0 = scy + math.sin(rad) * 3.2
        x1 = scx + math.cos(rad) * 6.5
        y1 = scy + math.sin(rad) * 7.2
        draw_line_px(cv, x0, y0, x1, y1, c("red", 3), r=0.5)
        if deg % 60 == 0:
            draw_line_px(cv, x0, y0, (x0 + x1) / 2, (y0 + y1) / 2, c("yellow", 4), r=0.2)

    # Concentric ochre sun disc
    cv.ellipse_fill(scx, scy, 3.6, 3.8, c("red", 2))
    cv.ellipse_fill(scx, scy, 2.5, 2.6, c("orange", 4))
    cv.ellipse_fill(scx, scy, 1.4, 1.4, c("yellow", 5))

    # Lower wave/horizon petroglyph band in red ochre
    for x in range(10, 21):
        wy = 42 + ((x // 2) % 2)
        cv.px(x, wy, c("red", 3))
        cv.px(x, wy + 1, c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 18. ph-f18-str-cliff-vine-ladder (2x4 = 32x64)
# ---------------------------------------------------------------------------
def make_cliff_vine_ladder() -> Canvas:
    cv = Canvas(2, 4)  # 32x64
    shadow_oval(cv, 16, 59, 13, 3)

    # Stepped prehistoric cliff-face rock backing + 3/4 top cliff ledge lip (y=3..60)
    for y in range(3, 61):
        wob_l = ((y * 7) % 4) // 2
        wob_r = ((y * 5 + 2) % 4) // 2
        xl, xr = 3 + wob_l, 29 - wob_r
        for x in range(xl, xr):
            if x == xl or x == xr - 1 or y == 3 or y == 60:
                cv.px(x, y, c("stone", 0 if (x == xr - 1 or y == 60) else 1))
                continue
            if y < 11:
                # 3/4 walkable cliff top ledge plane
                cv.px(x, y, c("stone", 5 if (x + y) % 4 != 0 else 6))
            elif y == 11:
                cv.px(x, y, c("stone", 6))
            else:
                # Craggy horizontal rock strata
                strata = ((y // 5) + (x // 6)) % 4
                crevice = (y % 8 == 0 and (x + y) % 3 != 0)
                if crevice:
                    cv.px(x, y, c("stone", 1))
                else:
                    cv.px(x, y, c("stone", 3 if strata >= 2 else 2))

    # Moss tufts tucked into cliff ledges + driven wooden anchor stakes on top ledge
    draw_moss_cap(cv, 7, 10, 4, 2, seed=2)
    draw_moss_cap(cv, 25, 10, 4, 2, seed=6)
    for sx in (10, 21):
        cv.rect(sx - 1, 4, sx + 2, 10, c("wood", 1))
        cv.vline(sx, 5, 10, c("wood", 5))
        cv.px(sx, 4, c("cedar", 6))

    # Two thick braided green jungle vine side-rails (x=10 and x=21) from top stakes to bottom
    for vx in (10, 21):
        for y in range(8, 60):
            sway = int(round(math.sin(y * 0.25) * 0.7))
            rx_x = vx + sway
            # Cast shadow onto cliff rock 2px right-down
            cv.px(rx_x + 2, min(60, y + 1), c("stone", 0))
            # Braided vine twist
            twist = (y % 3 == 0)
            cv.px(rx_x - 1, y, c("foliage", 1))
            cv.px(rx_x, y, c("foliage", 5 if not twist else 3))
            cv.px(rx_x + 1, y, c("foliage", 2 if not twist else 4))
            # Sprouting small vine leaflets
            if y % 11 == (3 if vx == 10 else 8):
                leaf_dir = -1 if vx == 10 else 1
                cv.rect(rx_x + leaf_dir * 2, y - 1, rx_x + leaf_dir * 4, y + 1, c("foliage", 5))
                cv.px(rx_x + leaf_dir * 2, y + 1, c("foliage", 2))

    # 6 Sturdy rough-barked wooden rungs lashed across the vines!
    for ry in (14, 22, 30, 38, 46, 54):
        # Drop shadow on cliff wall under rung
        cv.hline(8, 25, ry + 3, c("stone", 0))
        # Cylindrical wooden rung with 3/4 sunlit top edge
        for x in range(7, 25):
            if x in (7, 24):
                cv.px(x, ry, c("wood", 1))
                cv.px(x, ry + 1, c("cedar", 4))
                cv.px(x, ry + 2, c("wood", 0))
            else:
                cv.px(x, ry, c("cedar", 5 if (x % 5 != 0) else 4))
                cv.px(x, ry + 1, c("wood", 4 if (x % 4 != 0) else 3))
                cv.px(x, ry + 2, c("wood", 1))
        # Crisscross fiber lashings at both vine joints!
        for lx in (10, 21):
            cv.rect(lx - 1, ry - 1, lx + 2, ry + 3, c("straw", 2))
            cv.px(lx - 1, ry - 1, c("straw", 5))
            cv.px(lx + 1, ry + 1, c("straw", 4))
            cv.px(lx, ry, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 19. ph-f18-prop-boulder-deadfall-trap (3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_boulder_deadfall_trap() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    # Menacing ground shadow right over the kill/bait zone!
    shadow_oval(cv, 25, 38, 17, 5)

    # Flat anchor pivot stone on left & trigger base rock on right
    sculpt_boulder(cv, 11, 39, 6, 3, ramp="flagstone", seed=2)
    sculpt_boulder(cv, 35, 39, 5, 3, ramp="flagstone", seed=8)

    # Green vine trip-snare loop & raw meat-on-bone bait in the center trap zone!
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        vx = int(round(23 + math.cos(rad) * 7.5))
        vy = int(round(39 + math.sin(rad) * 2.5))
        cv.px(vx, vy, c("foliage", 4 if deg < 180 else 2))
    # Meat-on-bone bait
    draw_line_px(cv, 19, 39, 26, 38, c("cream", 5), r=0.6)
    cv.ellipse_fill(23, 38, 3.0, 2.0, c("red", 1))
    cv.ellipse_fill(23, 38, 2.2, 1.3, c("red", 4))
    cv.px(22, 37, c("pink", 4))

    # Figure-4 wooden trigger stick mechanism propping up the right side (x=31..39, y=22..38)
    # Upright post
    draw_line_px(cv, 35, 21, 35, 38, c("wood", 0), r=1.4)
    draw_line_px(cv, 35, 21, 35, 38, c("cedar", 4), r=0.5)
    # Angled brace stick
    draw_line_px(cv, 27, 25, 39, 32, c("wood", 1), r=1.1)
    draw_line_px(cv, 27, 25, 39, 32, c("cedar", 5), r=0.4)
    # Horizontal bait trigger bar connected to vine cord
    draw_line_px(cv, 25, 32, 38, 32, c("wood", 1), r=1.0)
    draw_line_px(cv, 25, 32, 38, 32, c("straw", 4), r=0.3)
    draw_line_px(cv, 26, 32, 24, 37, c("foliage", 4), r=0.3)

    # Tilted wooden deadfall cradle beams under boulder (hinged at left x=9, y=37 -> raised right x=37, y=21)
    draw_line_px(cv, 8, 37, 38, 21, c("wood", 0), r=2.0)
    draw_line_px(cv, 8, 36, 38, 20, c("wood", 4), r=0.9)
    draw_line_px(cv, 8, 35, 38, 19, c("cedar", 5), r=0.3)

    # Heavy crushed-stone deadfall boulder tilted at ~30° atop the log frame!
    bcx, bcy = 22, 19
    ang_b = math.radians(-26)
    ca, sa = math.cos(ang_b), math.sin(ang_b)
    for y in range(5, 35):
        for x in range(6, 39):
            dx, dy = x - bcx, y - bcy
            rx_l = (dx * ca + dy * sa) / 14.0
            ry_l = (-dx * sa + dy * ca) / 9.5
            wob = (((int((rx_l + 2) * 5) * 7 + int((ry_l + 2) * 5) * 11) % 5) - 2) * 0.05
            d = rx_l * rx_l + ry_l * ry_l
            if d > 1.0 + wob:
                continue
            if d > 0.82 + wob:
                cv.px(x, y, c("stone", 0 if ry_l > 0 else 1))
            elif ry_l < -0.10:
                # Broad sunlit 3/4 top plane of tilted boulder
                cv.px(x, y, c("stone", 6 if (rx_l < 0.2 and (x + y) % 4 != 0) else 5))
            elif ry_l < 0.05:
                cv.px(x, y, c("stone", 6))  # Facet ridge
            else:
                cv.px(x, y, c("stone", 3 if rx_l < 0 else 2))

    # Thick fiber/vine ropes lashing the boulder tightly onto the deadfall log frame!
    for l_off in (-5, 5):
        lx0, ly0 = bcx + l_off - 3, bcy - int(l_off * 0.45) - 9
        lx1, ly1 = bcx + l_off + 3, bcy - int(l_off * 0.45) + 9
        draw_line_px(cv, lx0, ly0, lx1, ly1, c("straw", 1), r=1.2)
        draw_line_px(cv, lx0, ly0, lx1, ly1, c("straw", 4), r=0.4)

    return cv


# ---------------------------------------------------------------------------
# 20. ph-f18-veh-dugout-log-canoe (5x2 = 80x32)
# ---------------------------------------------------------------------------
def make_dugout_log_canoe() -> Canvas:
    cv = Canvas(5, 2)  # 80x32
    shadow_oval(cv, 41, 23, 35, 6)

    # Fire-hollowed dugout canoe hull (x=5..75) with gracefully upturned tapered prow & stern
    for x in range(5, 76):
        nx = (x - 40.0) / 35.0  # -1.0 .. +1.0
        if abs(nx) > 1.0:
            continue
        hull_half = 6.8 * math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        sheer_lift = (nx * nx) ** 2 * 4.5  # Upturned bow & stern sheer!
        cy = 16.5 - sheer_lift * 0.45
        y_top = int(round(cy - hull_half * 0.65))
        y_hollow_bot = int(round(cy + hull_half * 0.35))
        y_keel = int(round(cy + hull_half * 1.05))

        for y in range(y_top, y_keel + 1):
            if y == y_top or y == y_keel or abs(nx) > 0.96:
                cv.px(x, y, c("darkwood", 0 if y >= cy else 1))
            elif y == y_top + 1:
                # Far/north gunwale rim sunlit top edge
                cv.px(x, y, c("cedar", 5 if abs(nx) < 0.8 else 4))
            elif y < y_hollow_bot and abs(nx) < 0.78:
                # 3/4 fire-hollowed charred interior cavity!
                if y == y_top + 2:
                    cv.px(x, y, c("darkwood", 2))  # Charred north inner wall
                else:
                    plank = ((x // 4 + y) % 4 == 0)
                    cv.px(x, y, c("darkwood", 0 if not plank else 1))
            elif y == y_hollow_bot and abs(nx) < 0.80:
                # Near/south thick carved gunwale rim top plane!
                cv.px(x, y, c("cedar", 5 if (x % 6 != 0) else 4))
            elif abs(nx) >= 0.78 and y < y_hollow_bot + 1:
                # Solid carved bow & stern decks
                cv.px(x, y, c("wood", 5 if y < cy else 4))
            else:
                # Exterior adze-carved log hull side with wood grain
                grain = ((x // 5 + y) % 4)
                if y >= y_keel - 2:
                    cv.px(x, y, c("darkwood", 2 if grain else 1))
                else:
                    cv.px(x, y, c("wood", 4 if (grain >= 2 and y < y_hollow_bot + 3) else 3))

    # Two carved wooden cross-thwart seats inside the hollow hull (x=28 and x=52)
    for tx in (28, 52):
        for y in range(12, 18):
            cv.rect(tx - 2, y, tx + 2, y + 1, c("cedar", 4 if y < 16 else 2))
        cv.vline(tx - 2, 12, 18, c("wood", 1))
        cv.vline(tx + 2, 12, 18, c("wood", 1))
        cv.hline(tx - 1, tx + 2, 12, c("cedar", 6))

    # Coiled fiber mooring rope tucked in stern (left, x=15..20)
    cv.ellipse_fill(18, 15, 2.5, 1.8, c("straw", 2))
    cv.px(17, 14, c("straw", 5))
    cv.px(18, 15, c("straw", 4))

    # Tribal red-and-cream ochre chevron & spirit-eye warpaint on right prow (x=63..72)
    for dx, dy in ((65, 17), (66, 18), (67, 19), (68, 17), (69, 18)):
        cv.px(dx, dy, c("red", 4))
    cv.rect(69, 14, 71, 16, c("cream", 6))
    cv.px(70, 15, c("red", 3))

    # Carved single-blade wooden paddle resting diagonally across the canoe gunwale!
    # Shaft from (34, 9) -> (54, 25)
    draw_line_px(cv, 33, 9, 51, 23, c("wood", 0), r=1.3)
    draw_line_px(cv, 33, 9, 51, 23, c("cedar", 5), r=0.45)
    # T-grip handle at top-left (32, 8)
    draw_line_px(cv, 31, 10, 34, 7, c("cedar", 5), r=0.8)
    # Leaf-shaped paddle blade at bottom-right (50, 22 -> 59, 29)
    for s in range(11):
        t = s / 10.0
        bx = 49 + t * 10.0
        by = 22 + t * 6.5
        bw = 2.6 * math.sin(math.pi * (0.15 + 0.78 * t))
        draw_line_px(cv, bx - bw * 0.6, by + bw * 0.8, bx + bw * 0.6, by - bw * 0.8, c("wood", 0), r=0.9)
        draw_line_px(cv, bx - bw * 0.4, by + bw * 0.5, bx + bw * 0.4, by - bw * 0.5, c("cedar", 4), r=0.5)
        cv.px(int(round(bx)), int(round(by - 0.5)), c("cedar", 6))

    return cv


# ---------------------------------------------------------------------------
# 21. ph-f18-veh-lashed-bamboo-raft (4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_lashed_bamboo_raft() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    shadow_oval(cv, 33, 36, 27, 8)

    # 6 Thick buoyant logs / giant bamboo poles laid side-by-side in 3/4 view (y=24..43)
    log_ys = [25, 28, 31, 34, 37, 40]
    for idx, ly in enumerate(log_ys):
        # Slight parallelogram skew & staggered natural log lengths for authentic 3/4 raft feel
        skew = (idx - 2) * 1
        x0 = 7 + skew + (idx % 2) * 2
        x1 = 56 + skew - ((idx + 1) % 2) * 2
        for x in range(x0, x1):
            if x == x0:
                # Left cut log end
                cv.vline(x, ly, ly + 3, c("cedar", 1))
                cv.px(x + 1, ly + 1, c("straw", 5))
                continue
            if x == x1 - 1:
                # Right cut end face showing rings
                cv.vline(x, ly, ly + 3, c("cedar", 0))
                cv.px(x - 1, ly + 1, c("straw", 4))
                continue
            # Segmented giant bamboo / peeled cedar nodes every 11px
            node = ((x + idx * 4) % 11 == 0)
            if node:
                cv.px(x, ly, c("cedar", 2))
                cv.px(x, ly + 1, c("straw", 5))
                cv.px(x, ly + 2, c("cedar", 1))
            else:
                cv.px(x, ly, c("straw" if idx % 2 == 0 else "cedar", 5))      # Rounded sunlit top
                cv.px(x, ly + 1, c("cedar", 4 if idx % 2 == 0 else 3))       # Mid cylinder
                cv.px(x, ly + 2, c("cedar", 1 if idx < 5 else 0))            # Crevice / water line

    # Two sturdy transverse cross-beams lashed across the raft deck (x=17 and x=46)
    for bx_top in (16, 45):
        draw_line_px(cv, bx_top, 24, bx_top + 4, 42, c("wood", 1), r=1.5)
        draw_line_px(cv, bx_top, 24, bx_top + 4, 42, c("cedar", 4), r=0.6)
        # Crisscross straw/vine lashings at every log intersection!
        for idx, ly in enumerate(log_ys):
            lx = bx_top + int(round((idx / 5.0) * 4.0))
            cv.rect(lx - 1, ly, lx + 2, ly + 2, c("straw", 4))
            cv.px(lx, ly, c("straw", 5))
            cv.px(lx + 1, ly + 2, c("straw", 1))

    # Steering sweep oar lashed at stern-left (x=3..16, y=31..39)
    draw_line_px(cv, 16, 32, 4, 38, c("wood", 0), r=1.1)
    draw_line_px(cv, 16, 32, 4, 38, c("cedar", 5), r=0.4)
    cv.ellipse_fill(5, 38, 3.2, 1.8, c("wood", 1))
    cv.ellipse_fill(5, 38, 2.2, 1.0, c("cedar", 4))

    # Mast step & shadow on deck
    shadow_oval(cv, 34, 33, 6, 2)
    cv.rect(29, 30, 35, 34, c("wood", 1))
    cv.hline(30, 34, 30, c("cedar", 5))

    # Guy-ropes anchoring mast to bow & stern corners
    draw_line_px(cv, 32, 8, 17, 26, c("straw", 2), r=0.35)
    draw_line_px(cv, 32, 8, 49, 28, c("straw", 3), r=0.35)

    # Sturdy wooden mast & top/bottom horizontal spars
    for y in range(5, 32):
        cv.px(31, y, c("wood", 1))
        cv.px(32, y, c("cedar", 5))
        cv.px(33, y, c("wood", 3))
        cv.px(34, y, c("wood", 0))

    # Short billowed patched animal-hide square sail (`cha` ramp, x=19..46, y=7..25)
    for y in range(7, 26):
        t = (y - 7) / 18.0
        # Forward wind-belly curve to the right!
        belly = int(round(math.sin(t * math.pi) * 3.0))
        xl = 20 + belly - int(abs(t - 0.5) * 2)
        xr = 45 + belly - int(abs(t - 0.5) * 2)
        for x in range(xl, xr + 1):
            # Scalloped raw-hide edge cutouts at bottom hem
            if y == 25 and ((x // 3) % 2 == 1):
                continue
            on_edge = (x == xl or x == xr or y == 7 or y >= 24)
            if on_edge:
                cv.px(x, y, c("cha", 1 if (x == xl or y == 7) else 0))
                continue

            # Patched stitched animal hides (vertical seam at x=32+belly, horizontal seam at y=16)
            seam_v = (x == 32 + belly)
            seam_h = (y == 16 and x > 28 + belly)
            if seam_v or seam_h:
                stitch = ((x + y) % 2 == 0)
                cv.px(x, y, c("cream", 4) if stitch else c("cha", 2))
                continue

            # Billowed 3D wind-shading across the hide sail
            nx = (x - (xl + xr) * 0.44) / max(1.0, (xr - xl) * 0.5)
            patch_offset = -1 if (x > 32 + belly and y > 16) else 0
            if nx < -0.35:
                ci = 6 + patch_offset
            elif nx < 0.20:
                ci = 5 + patch_offset
            elif nx < 0.65:
                ci = 4 + patch_offset
            else:
                ci = 3 + patch_offset
            cv.px(x, y, c("cha", max(2, min(7, ci))))

    # Tribal red-ochre sun-hand emblem painted on center of hide sail
    cv.ellipse_fill(28, 15, 2.5, 2.5, c("red", 3))
    cv.ellipse_fill(28, 15, 1.3, 1.3, c("yellow", 4))

    # Top wooden yardarm spar & rawhide sail lacings along top!
    for x in range(18, 47):
        cv.px(x, 6, c("cedar", 5))
        cv.px(x, 7, c("wood", 3))
        cv.px(x, 8, c("wood", 1))
        if x % 4 == 0 and 20 <= x <= 44:
            cv.vline(x, 6, 9, c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# Entry point: Build & Verify all 21 Prehistoric Nature / Fossil / Watercraft pieces
# ---------------------------------------------------------------------------
def main() -> None:
    items = [
        {
            "id": "ph-f18-nat-giant-tree-fern",
            "name": "원시 거대 고사리 나무",
            "type": "organic",
            "w": 4,
            "h": 4,
            "tags": ["prehistoric", "flora", "tree-fern", "jungle", "organic"],
            "description": "비늘 섬유질 줄기 위로 나선형 태엽 새순과 거대 양치류 잎이 방사형으로 뻗은 원시 고사리 거목",
            "canvas": make_giant_tree_fern(),
        },
        {
            "id": "ph-f18-nat-cycad-palm-clump",
            "name": "소철 원시 야자 군락",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "flora", "cycad", "palm", "cone"],
            "description": "파인애플 비늘 구경 줄기와 뻣뻣한 로제트 잎 한가운데 주황색 구과가 맺힌 원시 소철 군락",
            "canvas": make_cycad_palm_clump(),
        },
        {
            "id": "ph-f18-nat-araucaria-tall",
            "name": "원시 아라우카리아 침엽 거목",
            "type": "organic",
            "w": 4,
            "h": 5,
            "tags": ["prehistoric", "flora", "araucaria", "conifer", "tree"],
            "description": "고리 무늬 기둥 줄기와 우산처럼 층진 가시 비늘 가지 수관을 지닌 원시 아라우카리아 침엽 거목",
            "canvas": make_araucaria_tall(),
        },
        {
            "id": "ph-f18-nat-glowing-cave-shroom",
            "name": "발광 거대 동굴 버섯 군락",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "cave", "mushroom", "bioluminescent", "organic"],
            "description": "청록빛과 보라·분홍 생물발광 갓과 크림색 대가 어둠을 밝히는 원시 동굴 거대 버섯 3송이 군락",
            "canvas": make_glowing_cave_shroom(),
        },
        {
            "id": "ph-f18-nat-lava-fumarole-vent",
            "name": "분출 화산 용암 분기공",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "volcanic", "lava", "fumarole", "vent"],
            "description": "검은 현무암 화산구 꼭대기에서 시뻘건 마그마가 끓어오르고 용암 줄기가 흘러내리는 분기공",
            "canvas": make_lava_fumarole_vent(),
        },
        {
            "id": "ph-f18-nat-bubbling-tar-pit",
            "name": "보글거리는 역청 타르 웅덩이",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "tar-pit", "bitumen", "bone", "hazard"],
            "description": "바위 테두리 안 칠흑 같은 역청 거품이 보글거리며 거대 짐승의 흰 뼈가 가라앉는 타르 웅덩이",
            "canvas": make_bubbling_tar_pit(),
        },
        {
            "id": "ph-f18-prop-trex-skull-shrine",
            "name": "티라노 두개골 화석 제단",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "fossil", "trex", "skull", "shrine"],
            "description": "이끼 낀 돌무더기 제단 위에 안치된 날카로운 이빨의 거대 티라노 두개골과 한 쌍의 뼈 횃불",
            "canvas": make_trex_skull_shrine(),
        },
        {
            "id": "ph-f18-prop-mammoth-ribcage-arch",
            "name": "거대 매머드 골격 잔해",
            "type": "prop",
            "w": 5,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "fossil", "mammoth", "ribcage", "skeleton"],
            "description": "사바나 흙과 원시 양치류 사이에 반쯤 파묻힌 채 거대한 아치를 이루는 매머드 척추와 갈비뼈 잔해",
            "canvas": make_mammoth_ribcage_arch(),
        },
        {
            "id": "ph-f18-prop-triceratops-crest",
            "name": "트리케라톱스 삼각뿔 화석",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "fossil", "triceratops", "skull", "horns"],
            "description": "덩굴 화환과 붉은 원시 꽃이 걸린 부채꼴 프릴과 세 뿔의 트리케라톱스 두개골 화석",
            "canvas": make_triceratops_crest(),
        },
        {
            "id": "ph-f18-prop-dino-egg-clutch",
            "name": "거대 공룡 둥지와 알 무더기",
            "type": "prop",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "dino", "egg", "nest", "clutch"],
            "description": "나뭇가지와 진흙으로 엮은 분화구 둥지 안에 청록·크림 반점 거대 공룡 알 4개가 담긴 둥지",
            "canvas": make_dino_egg_clutch(),
        },
        {
            "id": "ph-f18-nat-obsidian-glass-spire",
            "name": "흑요석 칼날 바위 기둥",
            "type": "prop",
            "w": 3,
            "h": 4,
            "passage": "blocked",
            "tags": ["prehistoric", "volcanic", "obsidian", "spire", "mineral"],
            "description": "면도날처럼 예리한 파단면과 차가운 유리 반사광이 번뜩이는 화산 흑요석 바위 기둥",
            "canvas": make_obsidian_glass_spire(),
        },
        {
            "id": "ph-f18-nat-amber-resin-boulder",
            "name": "고대 호박 보석 바위",
            "type": "prop",
            "w": 3,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "amber", "resin", "boulder", "gem"],
            "description": "갈라진 이끼 바위 틈으로 고대 곤충이 갇힌 황금빛 반투명 호박 수지 맥이 빛나는 바위",
            "canvas": make_amber_resin_boulder(),
        },
        {
            "id": "ph-f18-nat-petrified-hollow-log",
            "name": "이끼 낀 거대 규화목 통나무",
            "type": "prop",
            "w": 4,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "petrified-wood", "log", "moss", "flora"],
            "description": "돌처럼 광물화된 단면 고리와 푸른 이끼·버섯이 덮인 쓰러진 원시 거대 규화목 통나무",
            "canvas": make_petrified_hollow_log(),
        },
        {
            "id": "ph-f18-nat-steam-geyser-pool",
            "name": "간헐천 에메랄드 열수 웅덩이",
            "type": "prop",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "geyser", "hot-spring", "steam", "volcanic"],
            "description": "주황빛 광물 침전 테두리 안 에메랄드 열수가 끓어오르며 하얀 수증기 기둥이 피어오르는 간헐천",
            "canvas": make_steam_geyser_pool(),
        },
        {
            "id": "ph-f18-nat-carnivore-pitcher-plant",
            "name": "식충 거대 벌레잡이통풀",
            "type": "organic",
            "w": 2,
            "h": 3,
            "tags": ["prehistoric", "flora", "carnivorous", "pitcher-plant", "jungle"],
            "description": "감긴 덩굴손 끝에 붉은 반점 포충낭과 줄무늬 입술·덮개가 매달린 원시 식충 벌레잡이통풀",
            "canvas": make_carnivore_pitcher_plant(),
        },
        {
            "id": "ph-f18-str-megalith-trilithon",
            "name": "고대 거석 삼석탑 환상열석",
            "type": "structure",
            "w": 5,
            "h": 4,
            "tags": ["prehistoric", "megalith", "trilithon", "stonehenge", "structure"],
            "description": "두 거석 기둥 위에 태양 나선 암각화가 새겨진 수평 덮개돌을 얹은 고대 삼석탑 유적",
            "canvas": make_megalith_trilithon(),
        },
        {
            "id": "ph-f18-prop-sundial-menhir",
            "name": "태양력 선돌 멘히르",
            "type": "prop",
            "w": 2,
            "h": 4,
            "passage": "blocked",
            "tags": ["prehistoric", "menhir", "sundial", "monolith", "ochre"],
            "description": "황토·적토 안료로 태양 광선 문양을 그리고 눈금을 새긴 고대 태양력 선돌 멘히르",
            "canvas": make_sundial_menhir(),
        },
        {
            "id": "ph-f18-str-cliff-vine-ladder",
            "name": "절벽 등반 덩굴 사다리",
            "type": "structure",
            "w": 2,
            "h": 4,
            "tags": ["prehistoric", "cliff", "vine", "ladder", "structure"],
            "description": "가파른 암벽을 따라 굵은 푸른 덩굴 줄기에 통나무 가로대를 동여맨 절벽 등반 사다리",
            "canvas": make_cliff_vine_ladder(),
        },
        {
            "id": "ph-f18-prop-boulder-deadfall-trap",
            "name": "사냥용 통나무·바위 함정",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "hunting", "trap", "deadfall", "boulder"],
            "description": "4자형 방아쇠 막대와 덩굴 올가미·고기 미끼 위에 무거운 바위 통나무 틀을 괴어 놓은 사냥 함정",
            "canvas": make_boulder_deadfall_trap(),
        },
        {
            "id": "ph-f18-veh-dugout-log-canoe",
            "name": "통나무 속파기 카누와 노",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": ["prehistoric", "vehicle", "canoe", "boat", "dugout"],
            "description": "거목을 불로 태우고 깎아 속을 파낸 뒤 뱃머리에 부족 문양을 칠한 통나무 카누와 나무 노",
            "canvas": make_dugout_log_canoe(),
        },
        {
            "id": "ph-f18-veh-lashed-bamboo-raft",
            "name": "원시 뗏목과 가죽 돛",
            "type": "vehicle",
            "w": 4,
            "h": 3,
            "tags": ["prehistoric", "vehicle", "raft", "sail", "watercraft"],
            "description": "섬유 밧줄로 엮은 통나무·대나무 뗏목 위에 기운 짐승 가죽 돛과 방향타 노를 단 원시 수상 탈것",
            "canvas": make_lashed_bamboo_raft(),
        },
    ]

    verify_and_publish("a15", "prehistoric", items)


if __name__ == "__main__":
    main()
