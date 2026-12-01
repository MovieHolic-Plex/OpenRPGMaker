#!/usr/bin/env python3
"""Steampunk City v4 (Wave 01): Grand Boiler Compound & Connected Copper Piping.

Generates 16 deterministic pixel-art sprites into:
  tiledata/steampunk-city/ogv2-v4-viaduct-boiler/pieces/

Strict constraints:
  - 100% locked palette via common.R(ramp, idx) -> pv=0, av=0, pure_black=0
  - Warm amber ramps (gaslight_amber, furnace_ember, gilded_brass) < 10% per sprite
  - Pixel-seamless copper piping interfaces (horizontal y=6..15, vertical x=9..18)
  - Horizontally tileable north perimeter factory wall & transparent tunnel archway
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
V2_SCRIPT_DIR = ROOT / "scripts" / "content" / "ogv2-steampunk-v2"
if str(V2_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(V2_SCRIPT_DIR))

from common import (  # noqa: E402
    ALLOWED_RGB,
    INV_RAMP,
    Canvas,
    R,
    RGBA,
    TRANSPARENT,
    darken_px,
    hash2d,
    save_png,
    verify_sprite,
)

OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v4-viaduct-boiler" / "pieces"

WARM_RAMPS = {"gaslight_amber", "furnace_ember", "gilded_brass"}
WARM_RGBS: set[tuple[int, int, int]] = set()
for _wr in WARM_RAMPS:
    for _idx in range(14):
        try:
            WARM_RGBS.add(R(_wr, _idx)[:3])
        except Exception:
            break

# Exact 10px cylindrical copper pipe profiles for 100% pixel-seamless connections
# Horizontal pipe spans dy = 0..9 (e.g. y = 6..15, or y = 70..79, or y = 38..47)
HP_COPPER_IDX = (0, 6, 10, 9, 7, 6, 4, 3, 5, 0)
# Vertical pipe spans dx = 0..9 (x = 9..18)
VP_COPPER_IDX = (0, 6, 10, 9, 7, 6, 4, 3, 5, 0)


# ---------------------------------------------------------------------------
# Shared Architectural & Material Primitives
# ---------------------------------------------------------------------------
def fill_brick_wall(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    seed: int = 101,
    tileable_w: int | None = None,
) -> None:
    """Victorian red/oxblood running-bond brickwork with soot-lime mortar."""
    for dy in range(h):
        y = y0 + dy
        if not (0 <= y < c.h):
            continue
        course = dy // 4
        cy = dy % 4
        shift = 0 if (course % 2 == 0) else 4
        for dx in range(w):
            x = x0 + dx
            if not (0 <= x < c.w):
                continue
            ux = (dx - shift) % tileable_w if tileable_w else (dx - shift)
            bidx = ux // 8
            bx = ux % 8
            bh = hash2d(bidx, course, seed)
            gh = hash2d(ux, dy, seed + 17)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    px = R("oxblood_brick", 1)
                elif cy == 3:
                    px = R("soot_mortar", 3) if (gh % 3 == 0) else R("brick", 1)
                else:
                    px = R("brick", 1) if cy > 0 else R("soot_mortar", 4)
            else:
                pick = bh % 12
                if pick == 0:
                    # Soot-darkened header brick
                    idx = 3 if cy == 0 else (2 if cy == 1 else 1)
                    px = R("oxblood_brick", idx + (1 if bx < 4 else 0))
                elif pick in (1, 2, 3, 4):
                    # Deep oxblood brick
                    base = 6 if (bh % 2 == 0) else 7
                    if cy == 0:
                        px = R("oxblood_brick", min(10, base + (2 if bx < 5 else 1)))
                    elif cy == 1:
                        px = R("oxblood_brick", base + (0 if gh % 4 else 1))
                    else:
                        px = R("oxblood_brick", max(3, base - 1))
                elif pick in (5, 6):
                    # Warm sandstone-terracotta brick accent
                    base = 5 if (bh % 2 == 0) else 6
                    if cy == 0:
                        px = R("red_sandstone", min(9, base + 2))
                    elif cy == 1:
                        px = R("red_sandstone", base)
                    else:
                        px = R("red_sandstone", max(3, base - 1))
                else:
                    # Classic Victorian red brick
                    base = 3 if (bh % 3 != 0) else 2
                    if cy == 0:
                        px = R("brick", min(5, base + (2 if bx < 5 else 1)))
                    elif cy == 1:
                        px = R("brick", base + 1 if gh % 3 != 0 else base)
                    else:
                        px = R("brick", max(1, base))
            c.set(x, y, px)


def fill_slate_roof(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    seed: int = 203,
    tileable_w: int | None = None,
    ridge_cap: bool = True,
    eave_lip: bool = True,
) -> None:
    """Pitched Welsh blue-slate shingle roof with optional stone ridge & iron eave."""
    ry0 = y0
    rh = h
    if ridge_cap and h >= 8:
        # 5px dressed stone ridge coping
        for dx in range(w):
            x = x0 + dx
            ux = dx % tileable_w if tileable_w else dx
            blk = ux // 16
            bx = ux % 16
            bh = hash2d(blk, 0, seed + 5)
            c.set(x, y0, R("welsh_blue_slate", 0))
            if bx == 15:
                c.set(x, y0 + 1, R("soot_mortar", 3))
                c.set(x, y0 + 2, R("soot_mortar", 2))
                c.set(x, y0 + 3, R("soot_mortar", 1))
            else:
                c.set(x, y0 + 1, R("stone", 6 if bh % 3 != 0 else 5))
                c.set(x, y0 + 2, R("stone", 4 if bh % 2 == 0 else 5))
                c.set(x, y0 + 3, R("stone", 2))
            c.set(x, y0 + 4, R("welsh_blue_slate", 1))
        ry0 += 5
        rh -= 5

    eave_h = 3 if (eave_lip and rh >= 6) else 0
    sh_h = rh - eave_h

    for dy in range(sh_h):
        y = ry0 + dy
        course = dy // 5
        cy = dy % 5
        shift = 0 if (course % 2 == 0) else 4
        # Slight top-to-bottom atmospheric shading
        pitch_lift = 1 if dy < sh_h // 3 else (0 if dy < (2 * sh_h) // 3 else -1)
        for dx in range(w):
            x = x0 + dx
            ux = (dx - shift) % tileable_w if tileable_w else (dx - shift)
            sidx = ux // 8
            sx = ux % 8
            sh = hash2d(sidx, course, seed + 31)
            base = 5 + (sh % 3) + pitch_lift
            base = max(3, min(9, base))
            if cy == 4:
                px = R("welsh_blue_slate", 1 if sx != 7 else 0)
            elif sx == 7:
                px = R("welsh_blue_slate", max(1, base - 3))
            elif cy == 0:
                px = R("welsh_blue_slate", min(11, base + 2))
            elif cy == 1:
                px = R("welsh_blue_slate", min(10, base + (1 if sx < 5 else 0)))
            elif cy == 2:
                px = R("welsh_blue_slate", base)
            else:
                px = R("welsh_blue_slate", max(2, base - 1))
            c.set(x, y, px)

    if eave_h:
        ey = ry0 + sh_h
        for dx in range(w):
            x = x0 + dx
            ux = dx % tileable_w if tileable_w else dx
            c.set(x, ey, R("gunmetal_blue", 6 if (ux % 8) < 6 else 4))
            c.set(x, ey + 1, R("gunmetal_blue", 3))
            c.set(x, ey + 2, R("welsh_blue_slate", 0))


def fill_stone_cornice(
    c: Canvas, x0: int, y0: int, w: int, tileable_w: int | None = None
) -> None:
    """4px dressed limestone cornice with subtle 8px corbel rhythm."""
    for dx in range(w):
        x = x0 + dx
        ux = dx % tileable_w if tileable_w else dx
        joint = (ux % 16) == 15
        dentil = (ux % 8) in (2, 3, 4, 5)
        c.set(x, y0, R("stone", 5 if not joint else 3))
        c.set(x, y0 + 1, R("stone", 4 if not joint else 2))
        c.set(x, y0 + 2, R("stone", 3 if dentil else 1))
        c.set(x, y0 + 3, R("oxblood_brick", 0))


def fill_stone_plinth(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    seed: int = 307,
    tileable_w: int | None = None,
) -> None:
    """Ashlar stone foundation plinth with beveled water-table lip."""
    for dy in range(h):
        y = y0 + dy
        for dx in range(w):
            x = x0 + dx
            ux = dx % tileable_w if tileable_w else dx
            if dy == 0:
                c.set(x, y, R("stone", 5 if (ux % 16) != 15 else 3))
            elif dy == h - 1:
                c.set(x, y, R("boiler_soot", 0))
            else:
                row = (dy - 1) // 3
                shift = 0 if row % 2 == 0 else 8
                su = (ux - shift) % tileable_w if tileable_w else (ux - shift)
                blk = su // 16
                bx = su % 16
                bh = hash2d(blk, row, seed)
                if bx == 15 or (dy - 1) % 3 == 2:
                    c.set(x, y, R("soot_mortar", 2))
                else:
                    idx = 4 if (dy == 1) else (3 if bh % 2 == 0 else 2)
                    c.set(x, y, R("stone", idx))


def draw_stone_quoins(
    c: Canvas, x_edge: int, y0: int, y1: int, side: str = "left"
) -> None:
    """Alternating long-and-short dressed limestone corner quoins."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        blk = dy // 6
        by = dy % 6
        qw = 6 if (blk % 2 == 0) else 4
        xs = (
            range(x_edge, x_edge + qw)
            if side == "left"
            else range(x_edge - qw + 1, x_edge + 1)
        )
        for x in xs:
            is_outer = (x == x_edge)
            is_inner = (x == (x_edge + qw - 1 if side == "left" else x_edge - qw + 1))
            if is_outer:
                c.set(x, y, R("boiler_soot", 1))
            elif by == 5 or is_inner:
                c.set(x, y, R("soot_mortar", 2))
            elif by == 0:
                c.set(x, y, R("stone", 5))
            else:
                c.set(x, y, R("stone", 4 if by < 3 else 3))


def draw_brick_chimney(
    c: Canvas, x0: int, y0: int, w: int, h: int, copper_bands: bool = False
) -> None:
    """Victorian brick factory chimney with corbeled crown & terracotta pot."""
    # Optional chimney pot (top 3px)
    pot_w = max(4, w - 4)
    px0 = x0 + (w - pot_w) // 2
    for dy in range(3):
        for dx in range(pot_w):
            x = px0 + dx
            if dx == 0 or dx == pot_w - 1:
                c.set(x, y0 + dy, R("oxblood_brick", 0))
            elif dy == 0:
                c.set(x, y0 + dy, R("boiler_soot", 1))
            else:
                c.set(x, y0 + dy, R("chimney_terracotta", 8 if dx < pot_w // 2 else 5))

    # Stone/copper crown collar (y0+3 .. y0+6)
    for dy in range(3, 7):
        pad = 1 if dy in (3, 4) else 0
        for x in range(x0 - pad, x0 + w + pad):
            if x in (x0 - pad, x0 + w + pad - 1):
                c.set(x, y0 + dy, R("oxblood_brick", 0))
            elif copper_bands:
                rel = (x - x0) / max(1, w - 1)
                ci = 10 if rel < 0.35 else (7 if rel < 0.7 else 4)
                c.set(x, y0 + dy, R("burnished_copper" if dy != 3 else "gilded_brass", ci))
            else:
                c.set(x, y0 + dy, R("stone", 5 if dy == 3 else (4 if x < x0 + w // 2 else 2)))

    # Cylindrical shaded brick shaft
    for y in range(y0 + 7, y0 + h):
        cy = (y - y0) % 3
        is_band = copper_bands and ((y - y0) % 10 in (0, 1))
        for dx in range(w):
            x = x0 + dx
            rel = dx / max(1, w - 1)
            if dx == 0 or dx == w - 1:
                c.set(x, y, R("oxblood_brick", 0))
            elif is_band:
                bi = 9 if rel < 0.35 else (7 if rel < 0.7 else 4)
                c.set(x, y, R("burnished_copper", bi))
            elif cy == 2:
                c.set(x, y, R("oxblood_brick", 2 if rel < 0.5 else 1))
            else:
                bi = 5 if rel < 0.3 else (4 if rel < 0.65 else 2)
                c.set(x, y, R("brick", bi))


def draw_steam_plume(
    c: Canvas, puffs: list[tuple[int, int, int]]
) -> None:
    """Crisp pixel-art billowing white/blue-grey steam plume (binary alpha=255)."""
    mask: set[tuple[int, int]] = set()
    for cx, cy, r in puffs:
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                if 0 <= x < c.w and 0 <= y < c.h:
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 1:
                        mask.add((x, y))

    for x, y in mask:
        # Outline check
        edge = any((x + nx, y + ny) not in mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            top_left_edge = ((x - 1, y) not in mask) or ((x, y - 1) not in mask)
            c.set(x, y, R("coal_smoke_haze", 9 if top_left_edge else 4))
            continue
        # Find local lighting relative to nearest puff center
        best_score = -99.0
        for cx, cy, r in puffs:
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= (r + 1) ** 2:
                # Top-left lit, bottom-right shaded
                lit = (-(x - cx) * 0.55 - (y - cy) * 0.85) / max(1.0, r)
                best_score = max(best_score, lit)
        if best_score > 0.32:
            c.set(x, y, R("white", 6))
        elif best_score > 0.05:
            c.set(x, y, R("coolwhite", 5))
        elif best_score > -0.25:
            c.set(x, y, R("coolwhite", 3))
        else:
            c.set(x, y, R("coal_smoke_haze", 8))


def draw_arched_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    mullion_cols: int = 3,
    mullion_rows: int = 3,
    silhouette: bool = False,
    iron_hood: bool = False,
) -> None:
    """Warm glowing multi-pane arched window with iron mullions & stone sill."""
    cx = x0 + (w - 1) / 2.0
    arch_r = w / 2.0
    arch_cy = y0 + int(arch_r)

    # Outer brick/iron arch surround (1-2px outside window)
    for y in range(y0 - 2, y0 + h):
        for x in range(x0 - 2, x0 + w + 2):
            if y < arch_cy:
                dist = math.hypot(x - cx, (y - arch_cy) * 1.05)
                if arch_r - 0.3 <= dist <= arch_r + 1.8:
                    if iron_hood:
                        c.set(x, y, R("gunmetal_blue", 6 if y < y0 + 2 else 3))
                    else:
                        c.set(x, y, R("oxblood_brick", 7 if (x + y) % 2 == 0 else 4))
            else:
                if x in (x0 - 2, x0 - 1, x0 + w, x0 + w + 1):
                    if iron_hood:
                        c.set(x, y, R("gunmetal_blue", 4 if x < cx else 2))
                    else:
                        c.set(x, y, R("oxblood_brick", 5 if x < cx else 2))

    # Interior window aperture + iron sash + warm panes
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y < arch_cy:
                dist = math.hypot(x - cx, (y - arch_cy) * 1.05)
                if dist > arch_r - 0.2:
                    continue
                is_rim = dist >= arch_r - 1.35
            else:
                is_rim = x in (x0, x0 + w - 1) or y == y0 + h - 1

            if is_rim:
                c.set(x, y, R("boiler_soot", 1))
                continue

            # Mullion grid
            rel_x = x - (x0 + 1)
            in_w = max(1, w - 2)
            rel_y = y - (y0 + 1)
            in_h = max(1, h - 2)
            m_col = any(
                abs(rel_x - round(k * in_w / mullion_cols)) == 0
                for k in range(1, mullion_cols)
            )
            m_row = any(
                abs(rel_y - round(k * in_h / mullion_rows)) == 0
                for k in range(1, mullion_rows)
            )
            if m_col or m_row:
                c.set(x, y, R("boiler_soot", 2))
                continue

            # Optional workshop machinery silhouette in bottom row
            if silhouette and y >= y0 + h - 5:
                sh = hash2d(x, y, 991)
                if (x - x0) % 5 in (1, 2, 3) and (y >= y0 + h - 3 or sh % 2 == 0):
                    c.set(x, y, R("boiler_soot", 2))
                    continue

            # Warm furnace/gaslight glow gradient
            nd = math.hypot((x - cx) / max(1.0, w * 0.5), (y - (y0 + h * 0.52)) / max(1.0, h * 0.5))
            if nd > 0.78:
                c.set(x, y, R("furnace_ember", 8))
            elif nd > 0.52:
                c.set(x, y, R("gaslight_amber", 9))
            elif nd > 0.28:
                c.set(x, y, R("gaslight_amber", 11))
            else:
                c.set(x, y, R("gaslight_amber", 12))

    # Stone sill (2px tall, 1px overhang each side)
    for x in range(x0 - 1, x0 + w + 1):
        c.set(x, y0 + h, R("stone", 5 if x < cx else 4))
        c.set(x, y0 + h + 1, R("stone", 2))


def draw_rect_skylight(
    c: Canvas, x0: int, y0: int, w: int, h: int, panes: int = 6
) -> None:
    """Sloped roof skylight / clerestory strip with dark iron sash & warm panes."""
    c.fill_rect(x0 - 1, y0 - 1, w + 2, h + 2, R("welsh_blue_slate", 0))
    c.hline(x0, x0 + w - 1, y0 - 1, R("gunmetal_blue", 6))
    c.hline(x0 - 1, x0 + w, y0 + h, R("gunmetal_blue", 3))
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1):
                c.set(x, y, R("boiler_soot", 1))
                continue
            rx = x - (x0 + 1)
            iw = max(1, w - 2)
            is_bar = any(rx == round(k * iw / panes) for k in range(1, panes))
            if is_bar or (h >= 7 and y == y0 + h // 2):
                c.set(x, y, R("boiler_soot", 2))
            else:
                dy_norm = (y - y0) / max(1, h - 1)
                if dy_norm < 0.35:
                    c.set(x, y, R("furnace_ember", 8))
                elif dy_norm < 0.72:
                    c.set(x, y, R("gaslight_amber", 10))
                else:
                    c.set(x, y, R("gaslight_amber", 12))


def draw_wall_gaslamp(c: Canvas, cx: int, cy: int) -> None:
    """Compact wrought-iron bracket gaslamp with warm glowing lantern core."""
    # Top iron finial & hood
    c.set(cx, cy - 4, R("boiler_soot", 1))
    c.hline(cx - 2, cx + 2, cy - 3, R("gunmetal_blue", 5))
    c.hline(cx - 3, cx + 3, cy - 2, R("boiler_soot", 1))
    # Lantern glass (5x4)
    for dy in range(-1, 3):
        y = cy + dy
        c.set(cx - 2, y, R("boiler_soot", 1))
        c.set(cx + 2, y, R("boiler_soot", 1))
        for dx in (-1, 0, 1):
            if abs(dx) == 1 and dy in (-1, 2):
                c.set(cx + dx, y, R("furnace_ember", 9))
            elif dx == 0 and dy in (0, 1):
                c.set(cx + dx, y, R("gaslight_amber", 13))
            else:
                c.set(cx + dx, y, R("gaslight_amber", 10))
    # Bottom bowl & iron bracket stem
    c.hline(cx - 2, cx + 2, cy + 3, R("boiler_soot", 1))
    c.set(cx, cy + 4, R("gunmetal_blue", 4))
    c.set(cx, cy + 5, R("boiler_soot", 0))


def draw_pillar_gaslamp(c: Canvas, cx: int, y_top: int, y_bot: int) -> None:
    """Tall cast-iron bollard lamp post for boiler pit corners."""
    draw_wall_gaslamp(c, cx, y_top + 4)
    for y in range(y_top + 9, y_bot - 2):
        c.set(cx - 1, y, R("gunmetal_blue", 5))
        c.set(cx, y, R("gunmetal_blue", 2))
        c.set(cx + 1, y, R("boiler_soot", 0))
        if (y - y_top) % 6 == 0:
            c.hline(cx - 2, cx + 2, y, R("gunmetal_blue", 4))
    c.fill_rect(cx - 2, y_bot - 2, 5, 3, R("boiler_soot", 1))
    c.hline(cx - 2, cx + 2, y_bot - 2, R("gunmetal_blue", 5))


# ---------------------------------------------------------------------------
# Copper Piping & Brass Handwheel Valve Helpers
# ---------------------------------------------------------------------------
def draw_h_pipe_span(c: Canvas, x0: int, x1: int, y0: int = 6) -> None:
    """Draws 10px horizontal copper pipe (y0 .. y0+9) from x0 to x1 inclusive."""
    lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
    for x in range(lo, hi + 1):
        for dy, ci in enumerate(HP_COPPER_IDX):
            c.set(x, y0 + dy, R("burnished_copper", ci))


def draw_v_pipe_span(c: Canvas, x0: int, y0: int, y1: int) -> None:
    """Draws 10px vertical copper pipe (x0 .. x0+9) from y0 to y1 inclusive."""
    lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
    for y in range(lo, hi + 1):
        for dx, ci in enumerate(VP_COPPER_IDX):
            c.set(x0 + dx, y, R("burnished_copper", ci))


def draw_h_flange(c: Canvas, x0: int, y0: int = 6, w: int = 3) -> None:
    """Bolted vertical flange ring around a 10px horizontal pipe."""
    for dx in range(w):
        x = x0 + dx
        is_edge = (dx == 0 or dx == w - 1)
        c.set(x, y0 - 1, R("burnished_copper", 0))
        c.set(x, y0 + 10, R("burnished_copper", 0))
        for dy in range(10):
            y = y0 + dy
            if dy in (0, 9):
                c.set(x, y, R("burnished_copper", 1 if not is_edge else 0))
            elif is_edge:
                c.set(x, y, R("burnished_copper", 3 if dy > 4 else 5))
            else:
                ci = min(11, HP_COPPER_IDX[dy] + 1)
                c.set(x, y, R("burnished_copper", ci))
        # Rivet dots
        if w >= 3 and dx == 1:
            c.set(x, y0 + 2, R("burnished_copper", 11))
            c.set(x, y0 + 7, R("burnished_copper", 2))


def draw_v_flange(c: Canvas, x0: int, y0: int, h: int = 3) -> None:
    """Bolted horizontal flange ring around a 10px vertical pipe."""
    for dy in range(h):
        y = y0 + dy
        is_edge = (dy == 0 or dy == h - 1)
        c.set(x0 - 1, y, R("burnished_copper", 0))
        c.set(x0 + 10, y, R("burnished_copper", 0))
        for dx in range(10):
            x = x0 + dx
            if dx in (0, 9):
                c.set(x, y, R("burnished_copper", 1 if not is_edge else 0))
            elif is_edge:
                c.set(x, y, R("burnished_copper", 3 if dx > 4 else 5))
            else:
                ci = min(11, VP_COPPER_IDX[dx] + 1)
                c.set(x, y, R("burnished_copper", ci))
        if h >= 3 and dy == 1:
            c.set(x0 + 2, y, R("burnished_copper", 11))
            c.set(x0 + 7, y, R("burnished_copper", 2))


def draw_brass_handwheel(c: Canvas, cx: int, cy: int, r: int = 7) -> None:
    """Crisp circular 6-spoke gilded_brass / antique_bronze valve handwheel."""
    # Valve body collar behind wheel
    c.fill_rect(cx - 3, cy - 5, 7, 11, R("gunmetal_blue", 2))
    c.stroke_rect(cx - 3, cy - 5, 7, 11, R("boiler_soot", 0))

    angles = [k * math.pi / 3.0 for k in range(6)]
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r + 0.65:
                continue
            lit = (-dx * 0.6 - dy * 0.8) / max(1.0, r)
            # Outer dark crisp outline
            if d >= r - 0.35:
                c.set(x, y, R("boiler_soot", 0))
            # Brass wheel rim
            elif d >= r - 1.85:
                if lit > 0.15:
                    c.set(x, y, R("gilded_brass", 11))
                elif lit > -0.25:
                    c.set(x, y, R("gilded_brass", 8))
                else:
                    c.set(x, y, R("antique_bronze", 5))
            # Inner rim outline
            elif d >= r - 2.45:
                c.set(x, y, R("antique_bronze", 2))
            # Central hub nut
            elif d <= 1.8:
                if d <= 0.8:
                    c.set(x, y, R("gilded_brass", 12))
                else:
                    c.set(x, y, R("gilded_brass", 8) if lit >= 0 else R("antique_bronze", 4))
            else:
                # Check 6 spokes
                ang = math.atan2(dy, dx)
                on_spoke = False
                for a in angles:
                    da = abs((ang - a + math.pi) % (2 * math.pi) - math.pi)
                    if da * d <= 0.62:
                        on_spoke = True
                        break
                if on_spoke:
                    c.set(
                        x,
                        y,
                        R("gilded_brass", 9) if lit >= -0.1 else R("antique_bronze", 5),
                    )


def draw_thin_copper_pipe_path(
    c: Canvas, pts: list[tuple[int, int]], radius: int = 3
) -> None:
    """Draws a smooth rounded auxiliary copper pipe along orthogonal waypoints."""
    samples: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for s in range(steps + 1):
            t = s / steps
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

    mask: set[tuple[int, int]] = set()
    best_lit: dict[tuple[int, int], float] = {}
    for sx, sy in samples:
        for y in range(int(sy - radius - 1), int(sy + radius + 2)):
            for x in range(int(sx - radius - 1), int(sx + radius + 2)):
                if 0 <= x < c.w and 0 <= y < c.h:
                    d = math.hypot(x - sx, y - sy)
                    if d <= radius + 0.35:
                        mask.add((x, y))
                        lit = (-(x - sx) * 0.55 - (y - sy) * 0.82) / max(1.0, radius)
                        if (x, y) not in best_lit or lit > best_lit[(x, y)]:
                            best_lit[(x, y)] = lit

    for x, y in mask:
        edge = any(
            (x + nx, y + ny) not in mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            c.set(x, y, R("burnished_copper", 0))
        else:
            lit = best_lit[(x, y)]
            if lit > 0.38:
                c.set(x, y, R("burnished_copper", 10))
            elif lit > 0.08:
                c.set(x, y, R("burnished_copper", 8))
            elif lit > -0.25:
                c.set(x, y, R("burnished_copper", 6))
            else:
                c.set(x, y, R("burnished_copper", 4))


# ---------------------------------------------------------------------------
# 1. sp-v4-grand-copper-boiler (10x8 tiles = 160x128 px)
# ---------------------------------------------------------------------------
def build_grand_copper_boiler() -> Image.Image:
    c = Canvas(160, 128)

    # --- A. Lush billowing diagonal steam plumes drifting up-right (y=0..22) ---
    draw_steam_plume(
        c,
        [
            (54, 17, 4),
            (59, 14, 5),
            (65, 10, 6),
            (72, 7, 5),
            (78, 5, 4),
            (83, 4, 3),
        ],
    )
    draw_steam_plume(
        c,
        [
            (99, 9, 5),
            (106, 6, 6),
            (114, 4, 6),
            (122, 3, 5),
            (129, 2, 4),
        ],
    )

    # --- B. Twin tapered brick/copper smokestacks (y=9..46) ---
    # Left smokestack (x=45..61, y=17..46)
    draw_brick_chimney(c, 46, 17, 14, 22, copper_bands=True)
    for y in range(37, 48):
        pad = (y - 37) // 3
        for x in range(45 - pad, 61 + pad):
            rel = (x - (45 - pad)) / max(1, (61 + pad) - (45 - pad) - 1)
            if x in (45 - pad, 60 + pad):
                c.set(x, y, R("boiler_soot", 0))
            elif y in (37, 38):
                c.set(x, y, R("gilded_brass", 9 if rel < 0.45 else 6))
            else:
                gi = 8 if rel < 0.3 else (6 if rel < 0.65 else 3)
                c.set(x, y, R("gunmetal_blue", gi))

    # Right taller smokestack (x=89..107, y=9..46)
    draw_brick_chimney(c, 90, 9, 16, 29, copper_bands=True)
    for y in range(36, 48):
        pad = (y - 36) // 3
        for x in range(89 - pad, 107 + pad):
            rel = (x - (89 - pad)) / max(1, (107 + pad) - (89 - pad) - 1)
            if x in (89 - pad, 106 + pad):
                c.set(x, y, R("boiler_soot", 0))
            elif y in (36, 37):
                c.set(x, y, R("gilded_brass", 9 if rel < 0.45 else 6))
            else:
                gi = 8 if rel < 0.3 else (6 if rel < 0.65 else 3)
                c.set(x, y, R("gunmetal_blue", gi))

    # Overhead curved copper pressure jumper pipes (smooth rounded bends!)
    draw_thin_copper_pipe_path(c, [(67, 45), (67, 22), (78, 22), (78, 32)], radius=3)
    draw_thin_copper_pipe_path(c, [(38, 47), (38, 34), (14, 34), (14, 90)], radius=3)
    draw_thin_copper_pipe_path(c, [(14, 58), (28, 58)], radius=3)
    draw_thin_copper_pipe_path(c, [(14, 78), (28, 78)], radius=3)
    draw_thin_copper_pipe_path(c, [(108, 34), (143, 34), (143, 70)], radius=3)

    # Small left horizontal iron bracket collars
    c.fill_rect(8, 52, 12, 4, R("gunmetal_blue", 4))
    c.stroke_rect(8, 52, 12, 4, R("boiler_soot", 0))
    c.fill_rect(8, 72, 12, 4, R("gunmetal_blue", 4))
    c.stroke_rect(8, 72, 12, 4, R("boiler_soot", 0))

    # Gilded brass / antique bronze steam dome (x=70..85, y=28..47)
    for y in range(28, 47):
        dy = y - 28
        half_w = 7 if dy >= 5 else int(round(math.sqrt(max(1.0, 49.0 - (5 - dy) ** 2 * 1.8))))
        cx = 77
        for x in range(cx - half_w, cx + half_w + 1):
            rel = (x - (cx - half_w)) / max(1, 2 * half_w)
            if x in (cx - half_w, cx + half_w) or y == 28:
                c.set(x, y, R("boiler_soot", 0))
            elif dy in (6, 13):
                c.set(x, y, R("antique_bronze", 9 if rel < 0.45 else 5))
            else:
                if rel < 0.28:
                    c.set(x, y, R("gilded_brass", 11))
                elif rel < 0.58:
                    c.set(x, y, R("gilded_brass", 8))
                else:
                    c.set(x, y, R("antique_bronze", 5))

    # --- C. Base Iron Furnace Foundation (x=20..140, y=90..126) ---
    c.fill_rect(20, 90, 120, 36, R("gunmetal_blue", 2))
    c.stroke_rect(20, 90, 120, 36, R("boiler_soot", 0))
    # Riveted iron plate grid & subtle soot texture
    for y in range(91, 118):
        for x in range(21, 139):
            gh = hash2d(x, y, 505)
            if y in (91, 92):
                c.set(x, y, R("gunmetal_blue", 5 if y == 91 else 4))
            elif x in (32, 62, 97, 127):
                c.set(x, y, R("boiler_soot", 1))
            elif x in (33, 63, 98, 128):
                c.set(x, y, R("gunmetal_blue", 5))
            else:
                c.set(x, y, R("gunmetal_blue", 3 if gh % 4 != 0 else 2))
            if y % 6 == 2 and x in (24, 30, 60, 65, 95, 100, 130, 136):
                c.set(x, y, R("gunmetal_blue", 7))

    # 3 glowing arched multi-pane firebox windows (x=36..54, 71..89, 106..124)
    draw_arched_window(c, 36, 95, 18, 18, mullion_cols=3, mullion_rows=2, iron_hood=True)
    draw_arched_window(c, 71, 95, 18, 18, mullion_cols=3, mullion_rows=2, iron_hood=True)
    draw_arched_window(c, 106, 95, 18, 18, mullion_cols=3, mullion_rows=2, iron_hood=True)

    # Lower stone/iron stepped plinth & front iron catwalk grating (y=115..127)
    fill_stone_plinth(c, 18, 118, 124, 10, seed=551)
    # Iron safety railing on left (x=28..63) and right (x=96..131), leaving central door dx=4..5 (x=64..95) walkable!
    for rx0, rx1 in ((28, 63), (96, 131)):
        c.hline(rx0, rx1, 114, R("gunmetal_blue", 7))
        c.hline(rx0, rx1, 115, R("boiler_soot", 0))
        c.hline(rx0, rx1, 124, R("boiler_soot", 1))
        for x in range(rx0, rx1 + 1, 4):
            c.vline(x, 115, 125, R("boiler_soot", 1))
            c.vline(x + 1, 115, 124, R("gunmetal_blue", 4))

    # Central walkable threshold portal at dx=4..5 (x=64..95, y=114..127)
    c.fill_rect(64, 115, 32, 12, R("soot_mortar", 3))
    for y in range(116, 127):
        for x in range(66, 94):
            if (x - 66) % 7 == 0 or y in (119, 123):
                c.set(x, y, R("boiler_soot", 2))
            else:
                c.set(x, y, R("stone", 4 if y < 120 else 3))
    # Iron threshold bollards framing dx=4..5
    c.fill_rect(63, 113, 3, 14, R("gunmetal_blue", 5))
    c.stroke_rect(63, 113, 3, 14, R("boiler_soot", 0))
    c.fill_rect(94, 113, 3, 14, R("gunmetal_blue", 5))
    c.stroke_rect(94, 113, 3, 14, R("boiler_soot", 0))

    # --- D. Massive Horizontal Cylindrical Riveted Copper Boiler Drum (x=22..138, y=46..92) ---
    drum_y0, drum_y1 = 46, 92
    drum_h = drum_y1 - drum_y0 + 1  # 47px
    barrel_ramp = [
        0, 4, 6, 8, 9, 10, 11, 11, 10, 10, 9, 9, 8, 8, 8, 7, 7, 7, 7, 6,
        6, 6, 6, 5, 5, 5, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2, 3, 4, 4, 5,
        5, 4, 3, 2, 1, 1, 0,
    ]
    for dy in range(drum_h):
        y = drum_y0 + dy
        ny = (dy - (drum_h - 1) / 2.0) / ((drum_h - 1) / 2.0)
        end_curve = int(round((1.0 - math.sqrt(max(0.0, 1.0 - ny * ny))) * 10))
        xl = 22 + end_curve
        xr = 138 - end_curve
        base_ci = barrel_ramp[dy]
        for x in range(xl, xr + 1):
            if x in (xl, xr) or dy in (0, drum_h - 1):
                c.set(x, y, R("burnished_copper", 0))
                continue
            ci = base_ci
            # Subtle endcap curvature darkening on outer 10px
            if x < xl + 8:
                ci = max(1, ci - (xl + 8 - x) // 3)
            elif x > xr - 8:
                ci = max(1, ci - (x - (xr - 8)) // 2)
            # Subtle hammered copper plate grain
            if hash2d(x // 2, y // 2, 707) % 7 == 0 and 2 <= ci <= 9:
                ci += -1 if (x + y) % 2 == 0 else 1
            c.set(x, y, R("burnished_copper", ci))

    # Horizontal seam band + rivets around y=76..77
    for x in range(25, 136):
        if c.get(x, 76)[3] != 0 and c.get(x, 78)[3] != 0:
            c.set(x, 76, R("burnished_copper", 2))
            c.set(x, 77, R("burnished_copper", 6))
            if x % 5 == 0:
                c.set(x, 75, R("burnished_copper", 9))

    # Vertical riveted copper strap bands every 18px
    for bx in (36, 54, 72, 88, 106, 124):
        for dy in range(1, drum_h - 1):
            y = drum_y0 + dy
            if c.get(bx, y)[3] == 0 or c.get(bx + 3, y)[3] == 0:
                continue
            ci = barrel_ramp[dy]
            c.set(bx, y, R("burnished_copper", max(1, ci - 2)))
            c.set(bx + 1, y, R("burnished_copper", min(11, ci + 1)))
            c.set(bx + 2, y, R("burnished_copper", ci))
            c.set(bx + 3, y, R("burnished_copper", max(0, ci - 3)))
            if dy % 4 == 2:
                c.set(bx + 1, y, R("burnished_copper", min(11, ci + 2)))
                c.set(bx + 2, y, R("burnished_copper", max(1, ci - 2)))

    # --- E. Central White-Dial Pressure Clock Gauge (x=72..88, y=58..74, cx=80, cy=66) ---
    gcx, gcy, gr = 80, 66, 8
    for y in range(gcy - gr - 1, gcy + gr + 2):
        for x in range(gcx - gr - 1, gcx + gr + 2):
            d = math.hypot(x - gcx, y - gcy)
            if d > gr + 0.5:
                continue
            lit = (-(x - gcx) * 0.6 - (y - gcy) * 0.8) / gr
            if d >= gr - 0.5:
                c.set(x, y, R("boiler_soot", 0))
            elif d >= gr - 2.1:
                c.set(x, y, R("gilded_brass", 10) if lit > 0 else R("antique_bronze", 5))
            elif d >= gr - 2.8:
                c.set(x, y, R("portland_ivory", 5))
            else:
                c.set(x, y, R("portland_ivory", 11 if y <= gcy else 10))
    # Gauge ticks & clock/pressure hands
    for tx, ty in ((80, 61), (85, 66), (80, 71), (75, 66)):
        c.set(tx, ty, R("boiler_soot", 2))
    c.set(83, 62, R("crimson_enamel", 7))
    c.set(84, 63, R("crimson_enamel", 7))
    # Hands
    c.vline(80, 62, 66, R("boiler_soot", 0))
    c.set(81, 65, R("boiler_soot", 0))
    c.set(82, 64, R("boiler_soot", 0))
    c.set(80, 66, R("crimson_enamel", 6))

    # --- F. Right-Hand Main Steam Outlet Pipe at x=135..159, y=70..79 (ry=4, ly=6..15) ---
    draw_h_pipe_span(c, 134, 159, 70)
    # Heavy drum exit flange (x=135..139) & coupling ring (x=150..152), keeping x=156..159 pure HP_COPPER_IDX!
    draw_h_flange(c, 135, 70, w=4)
    draw_h_flange(c, 150, 70, w=3)

    # Secondary lower return pipe into boiler foundation (stays inside x=134..147)
    for x in range(134, 147):
        for dy, ci in enumerate((0, 6, 9, 7, 4, 0)):
            c.set(x, 83 + dy, R("burnished_copper", ci))
    for y in range(85, 95):
        for dx, ci in enumerate((0, 6, 9, 7, 4, 0)):
            c.set(142 + dx, y, R("burnished_copper", ci))

    # --- G. Twin Front Corner Gaslight Pillar Lamps (x=24, x=135) ---
    draw_pillar_gaslamp(c, 24, 96, 126)
    draw_pillar_gaslamp(c, 135, 96, 126)

    return c.im


# ---------------------------------------------------------------------------
# 2 & 3. sp-v4-pit-stairs-l & sp-v4-pit-stairs-r (2x4 tiles = 32x64 px)
# ---------------------------------------------------------------------------
def _build_pit_stairs(mirror: bool = False) -> Image.Image:
    c = Canvas(32, 64)
    rail_x0, rail_x1 = (23, 30) if mirror else (1, 8)
    step_x0, step_x1 = (0, 23) if mirror else (8, 31)

    # 10 carved stone steps descending north-to-south (y=4..63)
    num_steps = 10
    sy0 = 4
    sh = 6
    for s in range(num_steps):
        ty = sy0 + s * sh
        # Slight bright-to-deep pit lighting progression
        bright = 1 if s < 4 else (0 if s < 8 else -1)
        for dy in range(sh):
            y = ty + dy
            if y >= 64:
                break
            for x in range(step_x0, step_x1 + 1):
                joint = ((x + (s % 2) * 5) % 10 == 0)
                if dy == 0:
                    # Crisp beveled front nosing highlight
                    c.set(x, y, R("stone", min(6, 6 + bright if not joint else 4)))
                elif dy in (1, 2, 3):
                    # Tread surface
                    idx = max(2, min(5, 4 + bright - (1 if dy == 3 else 0)))
                    c.set(x, y, R("stone" if not joint else "soot_mortar", idx))
                elif dy == 4:
                    # Riser shadow
                    c.set(x, y, R("soot_mortar", 2))
                else:
                    c.set(x, y, R("boiler_soot", 1))
        # Outer open-side trim line
        outer_x = step_x0 if mirror else step_x1
        for dy in range(sh):
            if ty + dy < 64:
                c.set(outer_x, ty + dy, R("soot_mortar", 3 if dy < 4 else 1))

    # Wrought-iron handrail, balustrade pickets & square stone/iron newel posts
    c.fill_rect(rail_x0, 2, rail_x1 - rail_x0 + 1, 61, R("gunmetal_blue", 2))
    c.stroke_rect(rail_x0, 2, rail_x1 - rail_x0 + 1, 61, R("boiler_soot", 0))
    # Top coping rail along balustrade
    for y in range(4, 58):
        c.set(rail_x0 + 1, y, R("pewter_zinc", 7))
        c.set(rail_x0 + 2, y, R("gunmetal_blue", 5))
        if y % 5 == 0:
            c.hline(rail_x0 + 1, rail_x1 - 1, y, R("boiler_soot", 1))

    # Top newel post (y=1..14) & bottom newel post (y=46..63)
    for py0, py1 in ((1, 14), (46, 63)):
        c.fill_rect(rail_x0, py0, 8, py1 - py0 + 1, R("gunmetal_blue", 4))
        c.stroke_rect(rail_x0, py0, 8, py1 - py0 + 1, R("boiler_soot", 0))
        c.hline(rail_x0 + 1, rail_x0 + 6, py0 + 1, R("pewter_zinc", 8))
        c.vline(rail_x0 + 1, py0 + 1, py1 - 1, R("gunmetal_blue", 6))
        # Iron finial cap
        c.fill_rect(rail_x0 + 2, py0 - 1 if py0 > 1 else 0, 4, 2, R("pewter_zinc", 8))

    return c.im


# ---------------------------------------------------------------------------
# 4. sp-v4-sub-boiler-shed (7x5 tiles = 112x80 px)
# ---------------------------------------------------------------------------
def build_sub_boiler_shed() -> Image.Image:
    c = Canvas(112, 80)

    # Brick chimney (x=71..80, y=3..20) + diagonal white steam puff (y=0..6)
    draw_steam_plume(c, [(77, 4, 2), (81, 3, 3), (86, 2, 2)])
    draw_brick_chimney(c, 71, 4, 9, 17, copper_bands=False)

    # Pitched Welsh blue-slate roof (x=4..107, y=4..32)
    fill_slate_roof(c, 4, 5, 104, 27, seed=401, ridge_cap=True, eave_lip=True)
    # Re-draw chimney front overlap cleanly on roof
    draw_brick_chimney(c, 71, 4, 9, 15, copper_bands=False)
    c.hline(70, 80, 19, R("welsh_blue_slate", 1))
    # Roof left/right gable edge outlines
    c.vline(4, 5, 31, R("welsh_blue_slate", 0))
    c.vline(107, 5, 31, R("welsh_blue_slate", 0))

    # Warm glowing amber clerestory skylight strip (x=14..58, y=9..16)
    draw_rect_skylight(c, 14, 9, 45, 7, panes=7)

    # Victorian brick wall (x=6..105, y=32..79) + stone cornice + plinth + quoins
    fill_brick_wall(c, 6, 35, 100, 38, seed=409)
    fill_stone_cornice(c, 5, 32, 102)
    draw_stone_quoins(c, 6, 36, 72, side="left")
    draw_stone_quoins(c, 105, 36, 72, side="right")
    fill_stone_plinth(c, 5, 73, 102, 7, seed=419)

    # Left intake copper pipe collar at x=0..8, y=38..47 (ry=2, ly=6..15 -> seamless with tee/elbow!)
    # Wall iron/copper flange plate first (x=4..9, y=35..50)
    c.fill_rect(4, 35, 5, 16, R("gunmetal_blue", 4))
    c.stroke_rect(4, 35, 5, 16, R("boiler_soot", 0))
    c.set(6, 36, R("gunmetal_blue", 8))
    c.set(6, 49, R("gunmetal_blue", 8))
    # Horizontal copper pipe at x=0..6, y=38..47 (exact HP_COPPER_IDX at x=0!)
    draw_h_pipe_span(c, 0, 6, 38)
    draw_h_flange(c, 3, 38, w=3)

    # Left facade: large rectangular warm multi-pane workshop window (x=15..49, y=41..66) matching Image 1!
    wx0, wy0, ww, wh = 15, 41, 34, 26
    # Stone lintel & brick jambs
    c.fill_rect(wx0 - 1, wy0 - 3, ww + 2, 3, R("stone", 5))
    c.hline(wx0 - 1, wx0 + ww, wy0 - 1, R("stone", 3))
    c.fill_rect(wx0, wy0, ww, wh, R("boiler_soot", 1))
    for y in range(wy0 + 1, wy0 + wh - 1):
        for x in range(wx0 + 1, wx0 + ww - 1):
            rx = x - (wx0 + 1)
            ry = y - (wy0 + 1)
            # 4x3 sash grid
            if rx in (7, 15, 23) or ry in (7, 15):
                c.set(x, y, R("boiler_soot", 2))
                continue
            # Dark machinery & flywheel silhouettes in bottom row (ry >= 17)
            if ry >= 17:
                # Gear/pipe silhouette shapes
                in_gear = math.hypot(rx - 11, ry - 21) <= 3.6 or math.hypot(rx - 26, ry - 22) <= 3.2
                in_anvil = (3 <= rx <= 6 and ry >= 19) or (17 <= rx <= 21 and ry >= 20)
                if in_gear or in_anvil or ry == 23:
                    c.set(x, y, R("boiler_soot", 2 if ry < 22 else 1))
                    continue
            # Warm workshop glow
            nd = math.hypot((rx - 15.5) / 17.0, (ry - 11.5) / 13.0)
            if nd > 0.80:
                c.set(x, y, R("furnace_ember", 8))
            elif nd > 0.48:
                c.set(x, y, R("gaslight_amber", 10))
            else:
                c.set(x, y, R("gaslight_amber", 12))
    # Stone sill
    c.hline(wx0 - 1, wx0 + ww, wy0 + wh, R("stone", 5))
    c.hline(wx0 - 1, wx0 + ww, wy0 + wh + 1, R("stone", 3))

    # Right facade (dx=4..5, x=64..95, y=42..77): Arched riveted gunmetal_blue iron double doors
    dx0, dw, dy0, dh = 66, 28, 42, 35
    dcx = dx0 + (dw - 1) / 2.0
    arch_r = dw / 2.0
    arch_cy = dy0 + 8
    # Brick/stone arch surround
    for y in range(dy0 - 3, dy0 + dh):
        for x in range(dx0 - 3, dx0 + dw + 3):
            if y < arch_cy:
                dist = math.hypot(x - dcx, (y - arch_cy) * 1.35)
                if arch_r - 0.2 <= dist <= arch_r + 2.5:
                    c.set(x, y, R("stone", 5 if (x + y) % 3 != 0 else 3))
            elif x in (dx0 - 3, dx0 - 2, dx0 + dw + 1, dx0 + dw + 2):
                c.set(x, y, R("stone", 4 if x < dcx else 2))

    # Iron double door leaves
    for y in range(dy0, dy0 + dh):
        for x in range(dx0, dx0 + dw):
            if y < arch_cy:
                dist = math.hypot(x - dcx, (y - arch_cy) * 1.35)
                if dist > arch_r - 0.1:
                    continue
                is_rim = dist >= arch_r - 1.3
            else:
                is_rim = x in (dx0, dx0 + dw - 1) or y == dy0 + dh - 1

            if is_rim or x in (79, 80):
                c.set(x, y, R("boiler_soot", 0 if x == 79 else 1))
            else:
                # Recessed door panels + rivets
                in_panel = (x in range(70, 77) or x in range(83, 90)) and (y in range(59, 73))
                if in_panel:
                    c.set(x, y, R("gunmetal_blue", 2 if y > 60 else 1))
                else:
                    c.set(x, y, R("gunmetal_blue", 4 if y < 56 else 3))
                if y in (57, 74) and (x - dx0) % 4 == 2:
                    c.set(x, y, R("pewter_zinc", 7))

    # Twin porthole windows on door leaves (cx=73, 86, cy=52)
    for pcx in (73, 86):
        for py in range(49, 56):
            for px in range(pcx - 3, pcx + 4):
                d = math.hypot(px - pcx, py - 52)
                if d <= 1.7:
                    c.set(px, py, R("gaslight_amber", 11 if d < 1.0 else 8))
                elif d <= 2.9:
                    c.set(px, py, R("antique_bronze", 7 if py < 52 else 4))
    # Brass door handles & threshold
    c.vline(77, 62, 65, R("gilded_brass", 9))
    c.vline(82, 62, 65, R("gilded_brass", 9))
    c.fill_rect(64, 77, 32, 3, R("stone", 4))
    c.hline(64, 95, 79, R("boiler_soot", 0))

    # Two warm amber wall gaslamps flanking the double doors (x=57, x=99)
    draw_wall_gaslamp(c, 57, 50)
    draw_wall_gaslamp(c, 99, 50)

    return c.im


# ---------------------------------------------------------------------------
# 5. sp-v4-pipe-h-2w (2x2 tiles = 32x32 px)
# ---------------------------------------------------------------------------
def build_pipe_h_2w() -> Image.Image:
    c = Canvas(32, 32)
    draw_h_pipe_span(c, 0, 31, 6)
    # Bolted copper flange rings at x=1..3 and x=15..17 (keeping x=0 and x=31 pure HP_COPPER_IDX!)
    draw_h_flange(c, 1, 6, w=3)
    draw_h_flange(c, 15, 6, w=3)
    # Subtle dark cast-iron overhead hanger clamp collars at x=8..10 and x=24..26
    for cx in (8, 24):
        c.hline(cx, cx + 2, 5, R("boiler_soot", 1))
        c.set(cx + 1, 4, R("gunmetal_blue", 5))
        c.hline(cx, cx + 2, 16, R("boiler_soot", 1))
        c.hline(cx, cx + 2, 17, R("boiler_soot", 0))
    return c.im


# ---------------------------------------------------------------------------
# 6. sp-v4-pipe-v-2h (2x2 tiles = 32x32 px)
# ---------------------------------------------------------------------------
def build_pipe_v_2h() -> Image.Image:
    c = Canvas(32, 32)
    # Small dark cast-iron ground saddle bracket behind pipe (y=23..27, x=6..21)
    c.fill_rect(6, 23, 16, 5, R("gunmetal_blue", 3))
    c.stroke_rect(6, 23, 16, 5, R("boiler_soot", 0))
    c.set(7, 25, R("pewter_zinc", 8))
    c.set(20, 25, R("pewter_zinc", 8))

    # Seamless vertical copper manifold trunk spanning y=0..31 at x=9..18
    draw_v_pipe_span(c, 9, 0, 31)
    # Bolted horizontal flange collar at y=14..16
    draw_v_flange(c, 9, 14, h=3)
    return c.im


# ---------------------------------------------------------------------------
# 7. sp-v4-pipe-tee-valve (3x2 tiles = 48x32 px)
# ---------------------------------------------------------------------------
def build_pipe_tee_valve() -> Image.Image:
    c = Canvas(48, 32)
    # Iron saddle bracket on vertical leg
    c.fill_rect(6, 25, 16, 4, R("gunmetal_blue", 3))
    c.stroke_rect(6, 25, 16, 4, R("boiler_soot", 0))

    # Vertical trunk x=9..18, y=0..31 + horizontal branch x=14..47, y=6..15
    draw_v_pipe_span(c, 9, 0, 31)
    draw_h_pipe_span(c, 14, 47, 6)

    # Smooth copper T-intersection blend (x=10..18, y=7..14)
    for y in range(7, 15):
        for x in range(10, 19):
            ci = max(VP_COPPER_IDX[x - 9], HP_COPPER_IDX[y - 6])
            if x >= 17 and y in (6, 15):
                ci = 0
            c.set(x, y, R("burnished_copper", ci))
    # Restore left vertical outline x=9 across y=0..31
    c.vline(9, 0, 31, R("burnished_copper", 0))
    c.vline(18, 0, 6, R("burnished_copper", 0))
    c.vline(18, 15, 31, R("burnished_copper", 0))

    # Riveted T-flange collars (keeping y=0, y=31, x=47 pure pipe profiles!)
    draw_v_flange(c, 9, 2, h=3)
    draw_v_flange(c, 9, 18, h=3)
    draw_h_flange(c, 20, 6, w=3)
    draw_h_flange(c, 41, 6, w=3)

    # Crisp circular gilded_brass 6-spoke handwheel valve (cx=30, cy=11, r=7)
    draw_brass_handwheel(c, 30, 11, r=7)
    return c.im


# ---------------------------------------------------------------------------
# 8. sp-v4-pipe-elbow-se (2x2 tiles = 32x32 px)
# ---------------------------------------------------------------------------
def build_pipe_elbow_se() -> Image.Image:
    c = Canvas(32, 32)
    # Iron corner support bracket
    c.fill_rect(17, 15, 5, 6, R("gunmetal_blue", 3))
    c.stroke_rect(17, 15, 5, 6, R("boiler_soot", 0))

    # West leg x=0..13, y=6..15 + South leg x=9..18, y=11..31
    draw_h_pipe_span(c, 0, 12, 6)
    draw_v_pipe_span(c, 9, 13, 31)

    # Rounded 90-degree elbow quarter-torus centered at inner corner (9, 15)
    piv_x, piv_y = 9.0, 15.0
    for y in range(6, 17):
        for x in range(8, 19):
            if x < 9 and y > 15:
                continue
            dx = x - piv_x
            dy = piv_y - y
            if dx >= 0 and dy >= 0:
                r = math.hypot(dx, dy)
                if r > 9.6:
                    c.set(x, y, TRANSPARENT)
                elif r >= 8.55 or r <= 0.65:
                    c.set(x, y, R("burnished_copper", 0))
                else:
                    # Map radial offset 0..9 onto HP_COPPER_IDX (outer r=9 -> dy=0, inner r=0 -> dy=9)
                    idx = min(9, max(0, int(round(9.0 - r))))
                    c.set(x, y, R("burnished_copper", HP_COPPER_IDX[idx]))

    draw_h_flange(c, 3, 6, w=3)
    draw_v_flange(c, 9, 21, h=3)
    return c.im


# ---------------------------------------------------------------------------
# 9. sp-v4-pipe-elbow-ne (3x2 tiles = 48x32 px)
# ---------------------------------------------------------------------------
def build_pipe_elbow_ne() -> Image.Image:
    c = Canvas(48, 32)
    # Sturdy cast-iron pedestal foot anchored cleanly under the elbow (x=10..17, y=14..30)
    c.fill_rect(10, 14, 8, 15, R("gunmetal_blue", 3))
    c.vline(10, 14, 28, R("boiler_soot", 0))
    c.vline(11, 15, 27, R("gunmetal_blue", 5))
    c.vline(17, 14, 28, R("boiler_soot", 0))
    c.fill_rect(8, 27, 12, 4, R("gunmetal_blue", 4))
    c.stroke_rect(8, 27, 12, 4, R("boiler_soot", 0))
    c.hline(9, 18, 28, R("gunmetal_blue", 6))

    # North leg x=9..18, y=0..9 + East leg x=15..47, y=6..15
    draw_v_pipe_span(c, 9, 0, 8)
    draw_h_pipe_span(c, 16, 47, 6)

    # Rounded 90-degree elbow quarter-torus centered at inner corner (18, 6)
    piv_x, piv_y = 18.0, 6.0
    for y in range(5, 16):
        for x in range(9, 20):
            dx = piv_x - x
            dy = y - piv_y
            if dx >= 0 and dy >= 0:
                r = math.hypot(dx, dy)
                if r > 9.6:
                    continue
                elif r >= 8.55 or r <= 0.65:
                    c.set(x, y, R("burnished_copper", 0))
                else:
                    # Inner r=0 is top-right (lit side -> idx 1..2), outer r=9 is bottom-left (shadow -> idx 8)
                    idx = min(8, max(1, int(round(r))))
                    c.set(x, y, R("burnished_copper", HP_COPPER_IDX[idx]))

    draw_v_flange(c, 9, 2, h=3)
    draw_h_flange(c, 20, 6, w=3)
    draw_h_flange(c, 41, 6, w=3)
    draw_brass_handwheel(c, 30, 11, r=7)
    return c.im


# ---------------------------------------------------------------------------
# 10. sp-v4-perim-factory-seg (6x6 tiles = 96x96 px, horizontally tileable!)
# ---------------------------------------------------------------------------
def build_perim_factory_seg() -> Image.Image:
    c = Canvas(96, 96)
    # Continuous pitched Welsh blue-slate roof (x=0..95, y=4..46) with 8px/16px periodicity
    fill_slate_roof(c, 0, 4, 96, 43, seed=601, tileable_w=96, ridge_cap=True, eave_lip=True)

    # Two warm glowing multi-pane skylight dormers (x=12..37 and x=58..83, y=18..27)
    draw_rect_skylight(c, 12, 18, 26, 10, panes=4)
    draw_rect_skylight(c, 58, 18, 26, 10, panes=4)

    # Tall brick chimney (x=44..52, y=0..20)
    draw_brick_chimney(c, 44, 0, 9, 21, copper_bands=False)
    c.hline(43, 53, 21, R("welsh_blue_slate", 1))

    # Dressed stone cornice (y=47..50) + continuous brick wall (y=51..87) + stone plinth (y=88..95)
    fill_stone_cornice(c, 0, 47, 96, tileable_w=96)
    fill_brick_wall(c, 0, 51, 96, 37, seed=613, tileable_w=96)
    fill_stone_plinth(c, 0, 88, 96, 8, seed=619, tileable_w=96)

    # Subtle brick pilaster strips between the 3 window bays (x=31..32, 63..64, and split 0/95)
    for px in (0, 31, 32, 63, 64, 95):
        for y in range(51, 88):
            c.set(px, y, darken_px(c.get(px, y), 1))

    # 3 evenly spaced warm amber arched factory windows (y=58..78)
    for wx in (9, 41, 73):
        draw_arched_window(c, wx, 58, 14, 20, mullion_cols=2, mullion_rows=3, iron_hood=False)

    return c.im


# ---------------------------------------------------------------------------
# 11. sp-v4-perim-factory-arch (4x6 tiles = 64x96 px)
#     Joins perim-factory-seg seamlessly on left & right; x=16..47, y=64..95 = 100% transparent!
# ---------------------------------------------------------------------------
def build_perim_factory_arch() -> Image.Image:
    c = Canvas(64, 96)
    # Identical roof (y=4..46) & cornice (y=47..50) using the SAME seeds & 8px/16px period!
    fill_slate_roof(c, 0, 4, 64, 43, seed=601, tileable_w=64, ridge_cap=True, eave_lip=True)
    fill_stone_cornice(c, 0, 47, 64, tileable_w=64)

    # Brick wall & plinth across full width first, then carve out tunnel x=16..47
    fill_brick_wall(c, 0, 51, 64, 37, seed=613, tileable_w=64)
    fill_stone_plinth(c, 0, 88, 64, 8, seed=619, tileable_w=64)
    for px in (0, 63):
        for y in range(51, 88):
            c.set(px, y, darken_px(c.get(px, y), 1))

    # Stone pier pilasters framing the tunnel (x=12..15 and x=48..51, y=51..95)
    for px0 in (12, 48):
        for y in range(51, 95):
            blk = (y - 51) // 5
            for dx in range(4):
                x = px0 + dx
                if dx in (0, 3) or (y - 51) % 5 == 4:
                    c.set(x, y, R("soot_mortar", 2))
                else:
                    c.set(x, y, R("stone", 5 if (blk + dx) % 2 == 0 else 4))
        c.hline(px0, px0 + 3, 95, R("boiler_soot", 0))

    # Carve archway & stone-keystoned voussoir ring in x=16..47, y=51..95
    # Guarantee x=16..47, y=64..95 is 100% TRANSPARENT!
    c.fill_rect(16, 64, 32, 32, TRANSPARENT)

    acx, acy = 31.5, 64.0
    for y in range(51, 64):
        for x in range(16, 48):
            dx = (x - acx) / 16.0
            dy = (y - acy) / 9.0
            r = math.hypot(dx, dy)
            if r < 0.76:
                # Open arch crown above y=64 so it reads as a true semicircular tunnel!
                c.set(x, y, TRANSPARENT)
            elif r < 0.92:
                # Inner dark tunnel vault rim
                c.set(x, y, R("boiler_soot", 0))
            elif r <= 1.24:
                # Stone keystone & alternating stone/oxblood arch voussoirs
                if 29 <= x <= 34 and y <= 58:
                    c.set(x, y, R("stone", 6 if y < 54 else 4))
                else:
                    ang_slot = int((math.atan2(acy - y, x - acx) * 14.0 / math.pi))
                    if ang_slot % 2 == 0:
                        c.set(x, y, R("stone", 5 if y < 56 else 3))
                    else:
                        c.set(x, y, R("oxblood_brick", 7 if y < 56 else 5))

    # Warm wall gaslamps on left & right piers (x=7, y=63 and x=56, y=63)
    draw_wall_gaslamp(c, 7, 63)
    draw_wall_gaslamp(c, 56, 63)

    return c.im


# ---------------------------------------------------------------------------
# 12. sp-v4-perim-east-wing (5x10 tiles = 80x160 px)
# ---------------------------------------------------------------------------
def build_perim_east_wing() -> Image.Image:
    c = Canvas(80, 160)

    # Steep hipped Welsh blue-slate roof (x=2..77, y=4..54)
    for y in range(4, 55):
        dy = y - 4
        inset = max(0, (12 - dy) // 2) if dy < 12 else 0
        xl = 2 + inset
        xr = 77 - inset
        course = dy // 5
        cy = dy % 5
        shift = (course % 2) * 4
        # Converging hip ridges from bottom corners (3, 50) & (76, 50) up to apex (39.5, 10)
        hip_t = max(0.0, min(1.0, (50.0 - y) / 40.0))
        hip_lx = 3.0 + hip_t * 36.0
        hip_rx = 76.0 - hip_t * 36.5
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 4:
                c.set(x, y, R("welsh_blue_slate", 0))
            elif y in (5, 6, 7) and xl + 2 <= x <= xr - 2:
                c.set(x, y, R("stone", 5 if y == 5 else 3))
            elif y >= 10 and (abs(x - hip_lx) < 1.05 or abs(x - hip_rx) < 1.05):
                c.set(x, y, R("stone", 4))
            elif 8 <= y <= 41 and x in (39, 40):
                c.set(x, y, R("stone", 5 if x == 39 else 3))
            else:
                sx = (x - shift) % 8
                sh = hash2d((x - shift) // 8, course, 809)
                # Left hip slope slightly brighter than right hip slope for crisp 3D volume!
                side_lift = 1 if x < hip_lx else (-1 if x > hip_rx else 0)
                base = max(3, min(9, 5 + (sh % 3) + side_lift))
                if cy == 4 or sx == 7:
                    c.set(x, y, R("welsh_blue_slate", 2))
                elif cy == 0:
                    c.set(x, y, R("welsh_blue_slate", min(11, base + 2)))
                else:
                    c.set(x, y, R("welsh_blue_slate", base))

    # Tall brick chimney on upper-left roof (x=18..27, y=0..22)
    draw_brick_chimney(c, 18, 0, 10, 22, copper_bands=False)

    # Triangular stone-corniced brick gable pediment (y=42..59, centered at x=39..40)
    for y in range(42, 60):
        dy = y - 42
        hw = int(round(dy * 1.9))
        xl, xr = 40 - hw, 39 + hw
        for x in range(max(2, xl), min(77, xr) + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0:
                c.set(x, y, R("boiler_soot", 1))
            elif dist_edge <= 2:
                c.set(x, y, R("stone", 5 if dist_edge == 1 else 3))
            else:
                cy = y % 4
                c.set(x, y, R("brick", 4 if cy < 2 else (3 if cy == 2 else 1)))
    # Bullseye stone/slate roundel vent inside pediment (cx=40, cy=53)
    for py in range(50, 57):
        for px in range(37, 44):
            d = math.hypot(px - 40, py - 53)
            if d <= 1.8:
                c.set(px, py, R("gunmetal_blue", 2))
            elif d <= 3.1:
                c.set(px, py, R("stone", 5))

    # 3 stacked stories of Victorian brickwork (y=60..151) + stone quoins + stringcourses + plinth
    fill_brick_wall(c, 2, 60, 76, 92, seed=821)
    draw_stone_quoins(c, 2, 60, 151, side="left")
    draw_stone_quoins(c, 77, 60, 151, side="right")

    for sy in (59, 90, 121):
        fill_stone_cornice(c, 2, sy, 76)

    # Pairs of warm arched factory windows on each of the 3 stories
    for wy in (66, 97, 128):
        draw_arched_window(c, 15, wy, 16, 19, mullion_cols=2, mullion_rows=3)
        draw_arched_window(c, 49, wy, 16, 19, mullion_cols=2, mullion_rows=3)

    fill_stone_plinth(c, 2, 152, 76, 8, seed=829)
    return c.im


# ---------------------------------------------------------------------------
# 13. sp-v4-coal-hopper-conveyor (7x6 tiles = 112x96 px)
# ---------------------------------------------------------------------------
def _draw_coal_heap(
    c: Canvas, cx: int, y_peak: int, y_base: int, half_w: int, seed: int
) -> None:
    """Rounded natural-slump anthracite coal heap with crisp crystal glints (zero sharp cone tip!)."""
    h = max(1, y_base - y_peak)
    for y in range(y_peak, y_base + 1):
        t = (y - y_peak) / h
        # Rounded dome crest (4px+ flat/curved top) flaring smoothly into natural angle-of-repose base
        dome = math.sin(min(1.0, t) * (math.pi * 0.5)) ** 0.58
        wobble = (hash2d(cx, y // 2, seed) % 3 - 1) * (0.6 if t > 0.15 else 0.0)
        hw = max(3, int(round(half_w * dome + wobble)))
        # Subtle sagging front toe contour at bottom
        if y >= y_base - 2:
            hw = max(4, hw - (y - (y_base - 2)) * 2)
        for x in range(cx - hw, cx + hw + 1):
            edge = x in (cx - hw, cx + hw) or y == y_peak or y == y_base
            if edge:
                c.set(x, y, R("boiler_soot", 0))
                continue
            cell_x = (x + (y // 3) * 2) // 4
            cell_y = y // 3
            ch = hash2d(cell_x, cell_y, seed)
            lit = -(x - cx) / max(1.0, hw) * 0.45 + (0.42 - t) * 0.55
            if (x + y) % 7 == 0 and (ch % 5 == 0) and lit > -0.1:
                c.set(x, y, R("pewter_zinc", 7))
            elif lit + (ch % 5 - 2) * 0.12 > 0.20:
                c.set(x, y, R("boiler_soot", 4))
            elif lit + (ch % 5 - 2) * 0.12 > -0.05:
                c.set(x, y, R("boiler_soot", 2))
            else:
                c.set(x, y, R("kuro", 0 if ch % 2 == 0 else 1))


def build_coal_hopper_conveyor() -> Image.Image:
    c = Canvas(112, 96)

    # --- A. Diagonal Riveted Steel Conveyor Belt Chute (x=46..107, y=46..91) ---
    # Heavy A-frame steel/timber bent visibly clasping the underside of the conveyor at x=73..89, y=64..91
    for step in range(26):
        y = 65 + step
        spread = step // 5
        lx = 77 - spread
        rx = 84 + spread
        c.fill_rect(lx, y, 4, 1, R("gunmetal_blue", 5 if step % 4 else 3))
        c.fill_rect(rx, y, 4, 1, R("gunmetal_blue", 4 if step % 4 else 2))
        c.set(lx - 1, y, R("boiler_soot", 0))
        c.set(rx + 4, y, R("boiler_soot", 0))
    # Cross-tie collar & diagonal gusset under chute
    c.fill_rect(75, 76, 13, 3, R("gunmetal_blue", 5))
    c.stroke_rect(75, 76, 13, 3, R("boiler_soot", 0))
    c.fill_rect(70, 89, 23, 4, R("stone", 4))
    c.stroke_rect(70, 89, 23, 4, R("boiler_soot", 0))

    # Slanted chute from (46, 48) down-right to (105, 78)
    for x in range(46, 106):
        t = (x - 46) / 59.0
        yc = int(round(49 + t * 28))
        # Coal lumps riding on top of belt
        lump_h = 2 + (hash2d(x // 3, 1, 901) % 3)
        for ly in range(yc - 4 - lump_h, yc - 2):
            c.set(x, ly, R("boiler_soot", 0 if ly == yc - 4 - lump_h else (3 if x % 4 == 0 else 1)))
        if x % 6 == 2:
            c.set(x, yc - 4, R("pewter_zinc", 6))
        # Steel chute side rail (yc-2 .. yc+5)
        c.set(x, yc - 2, R("boiler_soot", 0))
        c.set(x, yc - 1, R("pewter_zinc", 8))
        c.set(x, yc, R("gunmetal_blue", 6))
        c.set(x, yc + 1, R("gunmetal_blue", 4))
        c.set(x, yc + 2, R("gunmetal_blue", 3))
        c.set(x, yc + 3, R("gunmetal_blue", 2))
        c.set(x, yc + 4, R("boiler_soot", 0))
        # Idler rollers every 6px
        if x % 6 in (0, 1):
            c.set(x, yc + 1, R("pewter_zinc", 7))
            c.set(x, yc + 2, R("boiler_soot", 1))

    # End pulley drum at (104, 78)
    for py in range(74, 83):
        for px in range(101, 109):
            d = math.hypot(px - 104.5, py - 78.0)
            if d <= 1.5:
                c.set(px, py, R("pewter_zinc", 8))
            elif d <= 3.6:
                c.set(px, py, R("gunmetal_blue", 5 if py < 78 else 2))
            elif d <= 4.5:
                c.set(px, py, R("boiler_soot", 0))

    # --- B. Timber Trestle Legs Supporting Hopper (x=6..56, y=46..92) ---
    for px0 in (8, 29, 50):
        for y in range(44, 91):
            c.set(px0, y, R("boiler_soot", 0))
            c.set(px0 + 1, y, R("walnut_burl", 7))
            c.set(px0 + 2, y, R("walnut_burl", 5))
            c.set(px0 + 3, y, R("walnut_burl", 4))
            c.set(px0 + 4, y, R("walnut_burl", 2))
            c.set(px0 + 5, y, R("boiler_soot", 0))
        # Stone footer block
        c.fill_rect(px0 - 1, 89, 8, 4, R("stone", 4))
        c.stroke_rect(px0 - 1, 89, 8, 4, R("boiler_soot", 0))

    # Horizontal cross-beams (y=48..52 and y=69..72)
    for by0, bh in ((48, 4), (69, 4)):
        c.fill_rect(7, by0, 49, bh, R("walnut_burl", 5))
        c.hline(7, 55, by0, R("boiler_soot", 0))
        c.hline(7, 55, by0 + 1, R("walnut_burl", 8))
        c.hline(7, 55, by0 + bh - 1, R("boiler_soot", 0))

    # Diagonal X-braces in left bay (x=13..29) & right bay (x=34..50), y=52..88
    for bx0, bx1 in ((13, 29), (34, 50)):
        for step in range(36):
            y = 52 + step
            t = step / 35.0
            xa = int(round(bx0 + t * (bx1 - bx0)))
            xb = int(round(bx1 - t * (bx1 - bx0)))
            for xx in (xa, xb):
                c.set(xx - 1, y, R("boiler_soot", 1))
                c.set(xx, y, R("walnut_burl", 6))
                c.set(xx + 1, y, R("walnut_burl", 4))

    # --- C. 3/4 Open-Top Iron Hopper Bin Brimming with Anthracite Coal (x=5..59, y=7..50) ---
    # 3/4 receding top rim of hopper (back edge y=9, x=12..58 -> front edge y=22, x=5..53)
    for y in range(9, 23):
        t = (y - 9) / 13.0
        xl = int(round(12 - t * 7))
        xr = int(round(58 - t * 5))
        for x in range(xl, xr + 1):
            if y in (9, 10) or x in (xl, xl + 1, xr - 1, xr):
                c.set(x, y, R("pewter_zinc", 8 if y == 9 or x == xl + 1 else 5))
                if x in (xl, xr) or y == 9:
                    c.set(x, y, R("boiler_soot", 0))
            else:
                # Interior bed of faceted black anthracite coal
                ch = hash2d(x // 3, y // 3, 919)
                if (x + y) % 7 == 0 and ch % 3 == 0:
                    c.set(x, y, R("pewter_zinc", 7))
                elif ch % 4 == 0:
                    c.set(x, y, R("boiler_soot", 4))
                elif ch % 2 == 0:
                    c.set(x, y, R("boiler_soot", 2))
                else:
                    c.set(x, y, R("kuro", 0))
    # Crown coal mound rising slightly above rim center
    _draw_coal_heap(c, 32, 6, 20, 19, seed=911)

    # Rectangular front iron hopper face (x=5..53, y=22..36) + right 3/4 side face (x=53..58)
    c.fill_rect(5, 22, 49, 15, R("gunmetal_blue", 3))
    c.stroke_rect(5, 22, 49, 15, R("boiler_soot", 0))
    c.hline(6, 52, 23, R("pewter_zinc", 8))
    c.hline(6, 52, 24, R("gunmetal_blue", 6))
    for x in range(6, 53):
        for y in range(25, 36):
            if x in (17, 29, 41):
                c.set(x, y, R("boiler_soot", 1))
            elif x in (18, 30, 42):
                c.set(x, y, R("gunmetal_blue", 6))
            else:
                c.set(x, y, R("gunmetal_blue", 4 if y < 30 else 3))
            if y in (25, 34) and x % 4 == 0:
                c.set(x, y, R("pewter_zinc", 7))
    # Right 3/4 side wall of hopper (receding up-right from x=53..58)
    for dx in range(1, 6):
        x = 53 + dx
        yt = 22 - int(round(dx * 2.4))
        yb = 36 - dx
        for y in range(yt, yb + 1):
            c.set(x, y, R("boiler_soot", 0) if (dx == 5 or y in (yt, yb)) else R("gunmetal_blue", 2))

    # Tapered funnel chute beneath box (y=36..50)
    for dy in range(14):
        y = 36 + dy
        inset = int(round(dy * 1.08))
        xl, xr = 7 + inset, 52 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or dy == 13:
                c.set(x, y, R("boiler_soot", 0))
            elif x in (xl + 1, xr - 1):
                c.set(x, y, R("gunmetal_blue", 6 if x == xl + 1 else 2))
            else:
                c.set(x, y, R("gunmetal_blue", 3 if dy < 7 else 2))

    return c.im


# ---------------------------------------------------------------------------
# 14. sp-v4-coal-mound-pair (4x3 tiles = 64x48 px)
# ---------------------------------------------------------------------------
def build_coal_mound_pair() -> Image.Image:
    c = Canvas(64, 48)
    # Dark ash & cinder rim on ground (y=36..45)
    for y in range(36, 46):
        for x in range(3, 61):
            d_l = ((x - 22) / 21.0) ** 2 + ((y - 40) / 6.0) ** 2
            d_r = ((x - 44) / 18.0) ** 2 + ((y - 41) / 5.5) ** 2
            if min(d_l, d_r) <= 1.0:
                h = hash2d(x, y, 1009)
                c.set(x, y, R("cinder_clinker", 2 if h % 3 else 4))

    # Back-right mound first, then overlapping larger front-left mound
    _draw_coal_heap(c, 44, 12, 42, 16, seed=1013)
    _draw_coal_heap(c, 22, 7, 43, 19, seed=1021)

    # Loose coal chunks scattered along front base
    for lx, ly in ((8, 43), (15, 44), (31, 44), (36, 43), (51, 44), (57, 42)):
        c.fill_rect(lx, ly, 3, 2, R("boiler_soot", 1))
        c.set(lx, ly, R("pewter_zinc", 6))
    return c.im


# ---------------------------------------------------------------------------
# 15. sp-v4-foreman-canteen (7x5 tiles = 112x80 px)
# ---------------------------------------------------------------------------
def build_foreman_canteen() -> Image.Image:
    c = Canvas(112, 80)

    # Twin short brick chimneys (x=20..27, x=84..91) + diagonal steam wisps
    draw_steam_plume(c, [(25, 4, 2), (29, 3, 2), (33, 2, 2)])
    draw_steam_plume(c, [(89, 4, 2), (93, 3, 2), (97, 2, 2)])
    draw_brick_chimney(c, 20, 3, 8, 12, copper_bands=False)
    draw_brick_chimney(c, 84, 3, 8, 12, copper_bands=False)

    # Stepped Welsh blue-slate monitor roof:
    # Upper monitor hood (x=15..96, y=7..15)
    fill_slate_roof(c, 15, 7, 82, 8, seed=1103, ridge_cap=True, eave_lip=False)
    c.vline(15, 7, 14, R("welsh_blue_slate", 0))
    c.vline(96, 7, 14, R("welsh_blue_slate", 0))

    # Warm glowing clerestory window band (x=22..89, y=15..20): discrete 9 mini-panes like Image 1!
    c.fill_rect(17, 14, 78, 8, R("gunmetal_blue", 2))
    c.stroke_rect(17, 14, 78, 8, R("boiler_soot", 0))
    for i in range(9):
        px0 = 23 + i * 7
        c.fill_rect(px0, 16, 4, 4, R("boiler_soot", 1))
        c.fill_rect(px0 + 1, 16, 3, 3, R("gaslight_amber", 11))
        c.set(px0 + 1, 16, R("furnace_ember", 8))

    # Lower main flared slate roof (x=4..107, y=22..36)
    fill_slate_roof(c, 4, 22, 104, 14, seed=1109, ridge_cap=False, eave_lip=True)
    c.hline(4, 107, 22, R("gunmetal_blue", 6))
    c.vline(4, 22, 35, R("welsh_blue_slate", 0))
    c.vline(107, 22, 35, R("welsh_blue_slate", 0))

    # Red brick facade (x=6..105, y=36..79) + cornice + quoins + plinth
    fill_stone_cornice(c, 5, 36, 102)
    fill_brick_wall(c, 6, 40, 100, 33, seed=1117)
    draw_stone_quoins(c, 6, 40, 72, side="left")
    draw_stone_quoins(c, 105, 40, 72, side="right")
    fill_stone_plinth(c, 5, 73, 102, 7, seed=1123)

    # Central arched timber door at dx=3 (x=48..63, y=46..77)
    dx0, dw, dy0, dh = 48, 16, 47, 30
    dcx = 55.5
    # Stone/brick door arch surround
    for y in range(44, 77):
        for x in range(45, 67):
            if y < 53:
                d = math.hypot(x - dcx, (y - 53) * 1.2)
                if 7.8 <= d <= 10.5:
                    c.set(x, y, R("stone", 5 if (x + y) % 2 == 0 else 3))
            elif x in (45, 46, 47, 64, 65, 66):
                c.set(x, y, R("stone", 4 if x < dcx else 2))

    # Timber double door leaves (walnut_burl / teak_varnish)
    for y in range(dy0, dy0 + dh):
        for x in range(dx0, dx0 + dw):
            if y < 53 and math.hypot(x - dcx, (y - 53) * 1.2) > 7.9:
                continue
            if x in (dx0, dx0 + dw - 1, 55, 56) or y in (dy0, dy0 + dh - 1):
                c.set(x, y, R("walnut_burl", 1))
            elif 51 <= y <= 57 and x in (50, 51, 52, 53, 58, 59, 60, 61):
                # Cozy warm glazed upper door panes
                c.set(x, y, R("gaslight_amber", 11 if y > 52 else 9))
            else:
                in_rec = (x in (50, 51, 52, 53, 58, 59, 60, 61)) and (61 <= y <= 72)
                c.set(x, y, R("teak_varnish", 5 if in_rec else 7))
    c.set(54, 64, R("gilded_brass", 10))
    c.set(57, 64, R("gilded_brass", 10))
    c.fill_rect(46, 77, 20, 3, R("stone", 5))
    c.hline(46, 65, 79, R("boiler_soot", 0))

    # Warm wall gaslamp centered above door (cx=55, cy=42)
    draw_wall_gaslamp(c, 55, 42)

    # Two wide warm glowing multi-pane arched windows (x=15..37 and x=74..96, y=46..66)
    draw_arched_window(c, 16, 47, 22, 19, mullion_cols=4, mullion_rows=3)
    draw_arched_window(c, 74, 47, 22, 19, mullion_cols=4, mullion_rows=3)

    return c.im


# ---------------------------------------------------------------------------
# 16. sp-v4-green-notice-board (3x3 tiles = 48x48 px)
# ---------------------------------------------------------------------------
def build_green_notice_board() -> Image.Image:
    c = Canvas(48, 48)

    # Two sturdy timber posts (x=6..10 and x=37..41, y=14..45)
    for px0 in (6, 37):
        for y in range(14, 45):
            c.set(px0, y, R("boiler_soot", 0))
            c.set(px0 + 1, y, R("walnut_burl", 7))
            c.set(px0 + 2, y, R("walnut_burl", 5))
            c.set(px0 + 3, y, R("walnut_burl", 3))
            c.set(px0 + 4, y, R("boiler_soot", 0))
        # Iron/stone post shoe
        c.fill_rect(px0 - 1, 41, 7, 4, R("gunmetal_blue", 4))
        c.stroke_rect(px0 - 1, 41, 7, 4, R("boiler_soot", 0))

    # Framed dark wood backing board (x=9..38, y=15..35)
    c.fill_rect(9, 15, 30, 21, R("walnut_burl", 3))
    c.stroke_rect(9, 15, 30, 21, R("boiler_soot", 0))
    c.stroke_rect(10, 16, 28, 19, R("teak_varnish", 6))
    # Recessed cork/wood board interior
    for y in range(17, 34):
        for x in range(11, 37):
            c.set(x, y, R("wood", 3 if y < 19 else (4 if (x + y) % 3 else 5)))

    # 4 pinned parchment_linen notice sheets
    sheets = [
        (12, 19, 6, 8, "crimson_enamel"),
        (20, 18, 7, 7, "gilded_brass"),
        (29, 19, 6, 9, "crimson_enamel"),
        (18, 26, 8, 6, "gilded_brass"),
    ]
    for sx, sy, sw, sh, pin_ramp in sheets:
        # Subtle 1px drop shadow on board
        c.fill_rect(sx + 1, sy + 1, sw, sh, R("wood", 2))
        for dy in range(sh):
            for dx in range(sw):
                if dy >= 2 and dy % 2 == 0 and 1 <= dx <= sw - 2 and not (dy == sh - 1):
                    c.set(sx + dx, sy + dy, R("parchment_linen", 5))
                else:
                    c.set(sx + dx, sy + dy, R("parchment_linen", 12 if dy < sh - 1 else 10))
        c.set(sx + sw // 2, sy, R(pin_ramp, 8))

    # Oxidized verdigris_mint pitched corrugated rooflet (x=2..45, y=6..16)
    for y in range(6, 17):
        dy = y - 6
        inset = max(0, 3 - dy // 2)
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (6, 16):
                c.set(x, y, R("verdigris_mint", 0))
            elif y == 7:
                c.set(x, y, R("verdigris_mint", 10 if (x % 4) != 0 else 7))
            else:
                # Corrugated standing-seam ribs every 3px
                rib = x % 3
                base = 7 if dy < 6 else 5
                ci = base + (2 if rib == 0 else (0 if rib == 1 else -2))
                c.set(x, y, R("verdigris_mint", max(2, min(10, ci))))

    return c.im


# ---------------------------------------------------------------------------
# Main Build, Warm-Ratio Audit, Seamless Check & 2x Contact Sheet
# ---------------------------------------------------------------------------
BUILDERS: list[tuple[str, tuple[int, int], object]] = [
    ("sp-v4-grand-copper-boiler.png", (160, 128), build_grand_copper_boiler),
    ("sp-v4-pit-stairs-l.png", (32, 64), lambda: _build_pit_stairs(mirror=False)),
    ("sp-v4-pit-stairs-r.png", (32, 64), lambda: _build_pit_stairs(mirror=True)),
    ("sp-v4-sub-boiler-shed.png", (112, 80), build_sub_boiler_shed),
    ("sp-v4-pipe-h-2w.png", (32, 32), build_pipe_h_2w),
    ("sp-v4-pipe-v-2h.png", (32, 32), build_pipe_v_2h),
    ("sp-v4-pipe-tee-valve.png", (48, 32), build_pipe_tee_valve),
    ("sp-v4-pipe-elbow-se.png", (32, 32), build_pipe_elbow_se),
    ("sp-v4-pipe-elbow-ne.png", (48, 32), build_pipe_elbow_ne),
    ("sp-v4-perim-factory-seg.png", (96, 96), build_perim_factory_seg),
    ("sp-v4-perim-factory-arch.png", (64, 96), build_perim_factory_arch),
    ("sp-v4-perim-east-wing.png", (80, 160), build_perim_east_wing),
    ("sp-v4-coal-hopper-conveyor.png", (112, 96), build_coal_hopper_conveyor),
    ("sp-v4-coal-mound-pair.png", (64, 48), build_coal_mound_pair),
    ("sp-v4-foreman-canteen.png", (112, 80), build_foreman_canteen),
    ("sp-v4-green-notice-board.png", (48, 48), build_green_notice_board),
]


def audit_sprite(name: str, im: Image.Image, expected_size: tuple[int, int]) -> None:
    if im.size != expected_size:
        raise RuntimeError(f"{name}: size {im.size} != expected {expected_size}")
    px = im.load()
    assert px is not None
    w, h = im.size
    opaque = 0
    warm = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 255:
                opaque += 1
                if (r, g, b) in WARM_RGBS:
                    warm += 1
    pct_opaque = (100.0 * warm / max(1, opaque))
    pct_canvas = (100.0 * warm / (w * h))
    if pct_opaque >= 10.0 or pct_canvas >= 10.0:
        raise RuntimeError(
            f"{name}: warm amber ratio too high! opaque={pct_opaque:.2f}%, canvas={pct_canvas:.2f}%"
        )
    print(
        f"  [OK] {name:<32s} {w:3d}x{h:<3d} opaque={opaque:5d} warm={pct_opaque:4.1f}% (canvas {pct_canvas:4.1f}%)"
    )


def verify_connections(built: dict[str, Image.Image]) -> None:
    """Asserts pixel-exact pipe & archway invariants across sprites."""
    boiler = built["sp-v4-grand-copper-boiler.png"]
    pipe_h = built["sp-v4-pipe-h-2w.png"]
    pipe_v = built["sp-v4-pipe-v-2h.png"]
    tee = built["sp-v4-pipe-tee-valve.png"]
    elb_se = built["sp-v4-pipe-elbow-se.png"]
    elb_ne = built["sp-v4-pipe-elbow-ne.png"]
    shed = built["sp-v4-sub-boiler-shed.png"]
    arch = built["sp-v4-perim-factory-arch.png"]

    # Check horizontal pipe 10px seam profile
    hp_ref = [pipe_h.getpixel((0, 6 + dy)) for dy in range(10)]
    assert [boiler.getpixel((159, 70 + dy)) for dy in range(10)] == hp_ref, "Boiler right exit mismatch"
    assert [pipe_h.getpixel((31, 6 + dy)) for dy in range(10)] == hp_ref, "pipe-h right exit mismatch"
    assert [elb_se.getpixel((0, 6 + dy)) for dy in range(10)] == hp_ref, "elbow-se left entry mismatch"
    assert [tee.getpixel((47, 6 + dy)) for dy in range(10)] == hp_ref, "tee right exit mismatch"
    assert [elb_ne.getpixel((47, 6 + dy)) for dy in range(10)] == hp_ref, "elbow-ne right exit mismatch"
    assert [shed.getpixel((0, 38 + dy)) for dy in range(10)] == hp_ref, "shed left collar mismatch"

    # Check vertical pipe 10px seam profile
    vp_ref = [pipe_v.getpixel((9 + dx, 0)) for dx in range(10)]
    assert [pipe_v.getpixel((9 + dx, 31)) for dx in range(10)] == vp_ref, "pipe-v bottom mismatch"
    assert [elb_se.getpixel((9 + dx, 31)) for dx in range(10)] == vp_ref, "elbow-se bottom mismatch"
    assert [tee.getpixel((9 + dx, 0)) for dx in range(10)] == vp_ref, "tee top mismatch"
    assert [tee.getpixel((9 + dx, 31)) for dx in range(10)] == vp_ref, "tee bottom mismatch"
    assert [elb_ne.getpixel((9 + dx, 0)) for dx in range(10)] == vp_ref, "elbow-ne top mismatch"

    # Check arch transparency invariant: x=16..47, y=64..95 == 100% alpha=0
    for y in range(64, 96):
        for x in range(16, 48):
            assert arch.getpixel((x, y))[3] == 0, f"Arch tunnel pixel ({x},{y}) not transparent!"

    print("  [OK] All horizontal/vertical copper pipe seams & tunnel transparency verified!")


def build_contact_sheet(built: dict[str, Image.Image], out_path: Path) -> None:
    """Builds a 2x contact sheet + live connected assembly preview in /tmp/v4_w01_sheet.png."""
    sheet_w, sheet_h = 620, 560
    bg = Image.new("RGBA", (sheet_w, sheet_h), (38, 36, 52, 255))

    # Top half: Assembled mini-scene testing seamless perimeter + boiler + pipe manifold + 2 sheds!
    # Perimeter row: seg (0, 8), arch (96, 8), seg (160, 8), east-wing (256, 8)
    bg.alpha_composite(built["sp-v4-perim-factory-seg.png"], (8, 8))
    bg.alpha_composite(built["sp-v4-perim-factory-arch.png"], (104, 8))
    bg.alpha_composite(built["sp-v4-perim-factory-seg.png"], (168, 8))
    bg.alpha_composite(built["sp-v4-perim-factory-seg.png"], (264, 8))
    bg.alpha_composite(built["sp-v4-perim-east-wing.png"], (524, 8))

    # Boiler at (40, 80) + pit stairs left (8, 144) & right (200, 144)
    bx, by = 40, 80
    bg.alpha_composite(built["sp-v4-pit-stairs-l.png"], (bx - 32, by + 64))
    bg.alpha_composite(built["sp-v4-grand-copper-boiler.png"], (bx, by))
    bg.alpha_composite(built["sp-v4-pit-stairs-r.png"], (bx + 160, by + 64))

    # Pipe run from (bx+160, by+64): pipe-h (200, 144), pipe-h (232, 144), elbow-se (264, 144)
    # Wait: let's place pipe-h over pit-stairs-r just like Image 1!
    bg.alpha_composite(built["sp-v4-pipe-h-2w.png"], (bx + 160, by + 64))
    bg.alpha_composite(built["sp-v4-pipe-h-2w.png"], (bx + 192, by + 64))
    bg.alpha_composite(built["sp-v4-pipe-elbow-se.png"], (bx + 224, by + 64))
    # Vertical down to tee + shed 1 + pipe-v + elbow-ne + shed 2!
    mx = bx + 224
    bg.alpha_composite(built["sp-v4-pipe-v-2h.png"], (mx, by + 96))
    bg.alpha_composite(built["sp-v4-pipe-tee-valve.png"], (mx, by + 128))
    bg.alpha_composite(built["sp-v4-sub-boiler-shed.png"], (mx + 48, by + 96))
    bg.alpha_composite(built["sp-v4-pipe-v-2h.png"], (mx, by + 160))
    bg.alpha_composite(built["sp-v4-pipe-v-2h.png"], (mx, by + 192))
    bg.alpha_composite(built["sp-v4-pipe-elbow-ne.png"], (mx, by + 224))
    bg.alpha_composite(built["sp-v4-sub-boiler-shed.png"], (mx + 48, by + 192))

    # Bottom half: Remaining props (coal hopper, coal mound, canteen, notice board, plus individual pipes)
    bg.alpha_composite(built["sp-v4-coal-hopper-conveyor.png"], (12, 240))
    bg.alpha_composite(built["sp-v4-coal-mound-pair.png"], (24, 344))
    bg.alpha_composite(built["sp-v4-foreman-canteen.png"], (12, 412))
    bg.alpha_composite(built["sp-v4-green-notice-board.png"], (136, 436))

    # Individual pipe & stair pieces on bottom right for crisp inspection
    bg.alpha_composite(built["sp-v4-pipe-h-2w.png"], (208, 430))
    bg.alpha_composite(built["sp-v4-pipe-v-2h.png"], (252, 430))
    bg.alpha_composite(built["sp-v4-pipe-elbow-se.png"], (296, 430))
    bg.alpha_composite(built["sp-v4-pipe-tee-valve.png"], (208, 476))
    bg.alpha_composite(built["sp-v4-pipe-elbow-ne.png"], (272, 476))
    bg.alpha_composite(built["sp-v4-pit-stairs-l.png"], (340, 430))
    bg.alpha_composite(built["sp-v4-pit-stairs-r.png"], (382, 430))

    sheet_2x = bg.resize((sheet_w * 2, sheet_h * 2), Image.Resampling.NEAREST)
    sheet_2x.save(out_path, format="PNG")
    print(f"  [OK] Saved 2x contact & assembly sheet -> {out_path}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    built: dict[str, Image.Image] = {}
    for filename, expected_size, fn in BUILDERS:
        im = fn()  # type: ignore[operator]
        audit_sprite(filename, im, expected_size)
        path = save_png(im, filename, out_dir=OUT_DIR)
        rep = verify_sprite(path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok:
            raise RuntimeError(f"verify_sprite failed for {filename}: {rep}")
        built[filename] = im

    verify_connections(built)
    build_contact_sheet(built, Path("/tmp/v4_w01_sheet.png"))


if __name__ == "__main__":
    main()
