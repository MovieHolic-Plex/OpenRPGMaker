#!/usr/bin/env python3
"""Shard 3: Steampunk City v2 — 42 Landmarks, Airships, Trains, Street Props & Victorian Trees.

Outputs:
  - 42 PNGs in tiledata/steampunk-ogv2-v2/props/
  - Metadata manifest in tiledata/steampunk-ogv2-v2/props_manifest.json
  - 2x contact preview sheet in /tmp/sp_v2_props_preview.png
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from typing import Callable
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from common import (  # noqa: E402
    BUNDLE_DIR,
    PROPS_DIR,
    TRANSPARENT,
    Canvas,
    R,
    RGBA,
    hash2d,
    save_png,
)

# ---------------------------------------------------------------------------
# Material 7-step Ramps (0 = outline, 1 = deep shadow .. 6 = bright highlight)
# Zero #000000 guaranteed via common.R()
# ---------------------------------------------------------------------------
IRON = [R("kuro", 0), R("kuro", 1), R("kuro", 2), R("steel", 2), R("steel", 3), R("steel", 4), R("steel", 5)]
STEEL = [R("steel", 0), R("steel", 1), R("steel", 2), R("steel", 3), R("steel", 4), R("steel", 5), R("steel", 6)]
BRASS = [R("pewter_zinc", 0), R("pewter_zinc", 2), R("pewter_zinc", 4), R("pewter_zinc", 6), R("tarnished_silver", 9), R("tarnished_silver", 11), R("tarnished_silver", 13)]
COPPER = [R("burnished_copper", 0), R("burnished_copper", 2), R("burnished_copper", 4), R("burnished_copper", 6), R("burnished_copper", 8), R("burnished_copper", 10), R("burnished_copper", 11)]
PATINA = [R("teal", 0), R("midori", 1), R("teal", 1), R("teal", 2), R("teal", 3), R("teal", 4), R("teal", 5)]
BRICK = [R("brick", 0), R("brick", 1), R("brick", 2), R("brick", 3), R("brick", 4), R("brick", 5), R("brick", 6)]
STONE = [R("stone", 0), R("stone", 1), R("stone", 2), R("stone", 3), R("stone", 4), R("stone", 5), R("stone", 6)]
COBBLE = [R("pavement", 0), R("pavement", 1), R("pavement", 2), R("pavement", 3), R("pavement", 4), R("pavement", 5), R("pavement", 6)]
CRIMSON = [R("maple", 0), R("red", 1), R("maple", 2), R("red", 2), R("red", 3), R("red", 4), R("red", 5)]
MAHOGANY = [R("darkwood", 0), R("darkwood", 2), R("wood", 2), R("wood", 3), R("wood", 4), R("wood", 5), R("wood", 6)]
OAK = [R("wood", 0), R("cedar", 1), R("cedar", 2), R("cedar", 3), R("cedar", 4), R("cedar", 5), R("cedar", 6)]
CANVAS = [R("portland_ivory", 0), R("portland_ivory", 2), R("portland_ivory", 4), R("portland_ivory", 6), R("portland_ivory", 8), R("portland_ivory", 10), R("portland_ivory", 11)]
GLASS_R = [R("glass", 0), R("glass", 1), R("glass", 2), R("glass", 3), R("glass", 4), R("glass", 5), R("glass", 6)]
STEAM = [R("coolwhite", 0), R("coolwhite", 1), R("coolwhite", 2), R("coolwhite", 3), R("coolwhite", 4), R("coolwhite", 5), R("white", 6)]
COAL_R = [R("kuro", 0), R("asphalt", 0), R("kuro", 1), R("asphalt", 2), R("kuro", 3), R("steel", 3), R("steel", 4)]
MOSS_R = [R("foliage", 0), R("moss", 0), R("moss", 1), R("moss", 2), R("moss", 3), R("moss", 4), R("moss", 5)]
LEAF_R = [R("foliage", 0), R("foliage", 1), R("foliage", 2), R("foliage", 3), R("foliage", 4), R("foliage", 5), R("foliage", 6)]
AUTUMN_R = [R("maple", 0), R("maple", 2), R("brick", 3), R("terracotta_ornament", 4), R("terracotta_ornament", 6), R("terracotta_ornament", 8), R("terracotta_ornament", 10)]

SHADOW_CORE = R("kuro", 0)
SHADOW_RIM = R("asphalt", 0)
GLOW_CORE = R("gaslight_amber", 13)
GLOW_MID = R("gaslight_amber", 9)
GLOW_WARM = R("furnace_ember", 8)

# Zero-yellow full-spectrum ramps for de-yellowed outdoor landmarks, vehicles & street props
PRUSSIAN = [R("prussian_iron", 0), R("prussian_iron", 1), R("prussian_iron", 2), R("prussian_iron", 4), R("prussian_iron", 6), R("prussian_iron", 8), R("prussian_iron", 10)]
SILVER = [R("pewter_zinc", 0), R("pewter_zinc", 2), R("pewter_zinc", 4), R("pewter_zinc", 6), R("tarnished_silver", 9), R("tarnished_silver", 11), R("tarnished_silver", 13)]
RED_COPPER = [R("burnished_copper", 0), R("burnished_copper", 2), R("burnished_copper", 4), R("burnished_copper", 6), R("burnished_copper", 8), R("burnished_copper", 10), R("burnished_copper", 11)]
VERDIGRIS = [R("verdigris_mint", 0), R("verdigris_mint", 2), R("verdigris_mint", 4), R("verdigris_mint", 6), R("verdigris_mint", 8), R("verdigris_mint", 10), R("verdigris_mint", 11)]
WALNUT_W = [R("walnut_burl", 0), R("walnut_burl", 2), R("walnut_burl", 4), R("walnut_burl", 5), R("walnut_burl", 7), R("walnut_burl", 9), R("walnut_burl", 10)]
TEAK_W = [R("teak_varnish", 0), R("teak_varnish", 2), R("teak_varnish", 4), R("teak_varnish", 6), R("teak_varnish", 8), R("teak_varnish", 9), R("teak_varnish", 10)]
ROSEWOOD = [R("walnut_burl", 0), R("brick", 1), R("walnut_burl", 3), R("brick", 3), R("walnut_burl", 6), R("brick", 5), R("walnut_burl", 8)]
DOVE_LINEN = [R("lavender_ashlar", 0), R("lavender_ashlar", 3), R("lavender_ashlar", 6), R("stone", 4), R("coolwhite", 3), R("coolwhite", 4), R("coolwhite", 5)]
IVORY_R = [R("portland_ivory", 0), R("portland_ivory", 2), R("portland_ivory", 4), R("portland_ivory", 6), R("portland_ivory", 8), R("portland_ivory", 10), R("portland_ivory", 11)]
CRIMSON_E = [R("crimson_enamel", 0), R("crimson_enamel", 2), R("crimson_enamel", 4), R("crimson_enamel", 6), R("crimson_enamel", 8), R("crimson_enamel", 10), R("crimson_enamel", 11)]
COBALT_E = [R("cobalt_enamel", 0), R("cobalt_enamel", 2), R("cobalt_enamel", 4), R("cobalt_enamel", 6), R("cobalt_enamel", 8), R("cobalt_enamel", 10), R("cobalt_enamel", 11)]
NAVY_CLOTH = [R("royal_navy_cloth", 0), R("royal_navy_cloth", 2), R("royal_navy_cloth", 4), R("royal_navy_cloth", 6), R("royal_navy_cloth", 8), R("royal_navy_cloth", 9), R("royal_navy_cloth", 10)]
AETHER_CORE = R("coolwhite", 5)
AETHER_MID = R("aether_cyan", 10)
AETHER_RIM = R("aether_cyan", 7)
EMBER_CORE = R("furnace_ember", 10)
EMBER_MID = R("furnace_ember", 7)


# ---------------------------------------------------------------------------
# Reusable Pixel-Art Primitives
# ---------------------------------------------------------------------------
def set_if_empty(c: Canvas, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < c.w and 0 <= y < c.h and c.get(x, y)[3] == 0:
        c.set(x, y, col)


def draw_ground_shadow(c: Canvas, x0: int, y0: int, x1: int, y1: int, taper: int = 2) -> None:
    """Opaque crisp ground shadow (alpha=255) drawn under objects."""
    for y in range(y0, y1 + 1):
        dy = min(y - y0, y1 - y)
        inset = max(0, taper - dy)
        for x in range(x0 + inset, x1 - inset + 1):
            is_edge = (x == x0 + inset or x == x1 - inset or y == y0 or y == y1)
            set_if_empty(c, x, y, SHADOW_RIM if is_edge else SHADOW_CORE)


def draw_ellipse_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 1.0:
                set_if_empty(c, x, y, SHADOW_RIM if d > 0.72 else SHADOW_CORE)


def draw_line(c: Canvas, x0: int, y0: int, x1: int, y1: int, col: RGBA, thick: int = 1) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        if thick <= 1:
            c.set(x, y, col)
        else:
            r = thick // 2
            for oy in range(-r, thick - r):
                for ox in range(-r, thick - r):
                    c.set(x + ox, y + oy, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def draw_brick_wall(
    c: Canvas, x0: int, y0: int, w: int, h: int, ramp: list[RGBA] = BRICK, seed: int = 7, quoins: bool = False
) -> None:
    for dy in range(h):
        y = y0 + dy
        row = dy // 3
        is_mortar_h = (dy % 3 == 2)
        shift = 3 if (row % 2 == 1) else 0
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1:
                c.set(x, y, ramp[0])
                continue
            if quoins and (dx <= 3 or dx >= w - 4):
                q_row = dy // 4
                is_wide = (q_row % 2 == 0)
                q_w = 4 if is_wide else 3
                if (dx < q_w) or (dx >= w - q_w):
                    if dy % 4 == 3:
                        c.set(x, y, STONE[1])
                    else:
                        shade = 4 if dx < w // 2 else 3
                        if dy % 4 == 0:
                            shade += 1
                        c.set(x, y, STONE[min(6, shade)])
                    continue
            is_mortar_v = ((dx + shift) % 6 == 0)
            if is_mortar_h or is_mortar_v:
                c.set(x, y, ramp[1])
            else:
                hv = hash2d(x // 3, row, seed) % 7
                idx = 3 + (1 if hv in (0, 1) else (-1 if hv == 6 else 0))
                if dx > w * 0.72:
                    idx = max(1, idx - 1)
                elif dx < w * 0.25:
                    idx = min(5, idx + 1)
                c.set(x, y, ramp[idx])


def draw_stone_plinth(c: Canvas, x0: int, y0: int, w: int, h: int, top_h: int = 3, seed: int = 11) -> None:
    for dy in range(h):
        y = y0 + dy
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1:
                c.set(x, y, STONE[0])
            elif dy < top_h:
                c.set(x, y, STONE[6 if dy == 1 and dx < w - 3 else 5])
            elif dy == top_h:
                c.set(x, y, STONE[1])
            else:
                blk = (dx + (4 if ((dy - top_h) // 4) % 2 else 0)) % 8 == 0
                hor = (dy - top_h) % 4 == 3
                if blk or hor:
                    c.set(x, y, STONE[1])
                else:
                    hv = hash2d(dx // 4, dy // 4, seed) % 4
                    idx = 3 + (1 if hv == 0 else (-1 if hv == 3 else 0))
                    if dx > w * 0.75:
                        idx = max(2, idx - 1)
                    c.set(x, y, STONE[idx])


def draw_cylinder_v(
    c: Canvas, x0: int, y0: int, w: int, h: int, ramp: list[RGBA], top_h: int = 3, rivets: bool = False
) -> None:
    """3/4 vertical cylinder with visible top plane (top_h px) and barrel shading."""
    for dy in range(h):
        y = y0 + dy
        for dx in range(w):
            x = x0 + dx
            # Slight corner rounding on top and bottom
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            if dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1:
                c.set(x, y, ramp[0])
                continue
            if dy < top_h:
                c.set(x, y, ramp[6 if (dx < w * 0.6 and dy == 1) else 5])
            elif dy == top_h:
                c.set(x, y, ramp[2])
            else:
                t = dx / max(1, w - 1)
                if t < 0.16:
                    idx = 2
                elif t < 0.36:
                    idx = 5
                elif t < 0.56:
                    idx = 4
                elif t < 0.78:
                    idx = 3
                else:
                    idx = 1
                if rivets and ((dy - top_h) % 6 == 0) and (dx % 3 == 1):
                    idx = min(6, idx + 1) if t < 0.5 else max(1, idx - 1)
                c.set(x, y, ramp[idx])


def draw_cylinder_h(c: Canvas, x0: int, y0: int, w: int, h: int, ramp: list[RGBA]) -> None:
    """Horizontal cylinder / pipe / boiler barrel shaded from top-left."""
    for dy in range(h):
        y = y0 + dy
        t = dy / max(1, h - 1)
        for dx in range(w):
            x = x0 + dx
            if (dx == 0 or dx == w - 1) and (dy == 0 or dy == h - 1):
                continue
            if dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1:
                c.set(x, y, ramp[0])
                continue
            if t < 0.22:
                idx = 4
            elif t < 0.42:
                idx = 6 if dx < w * 0.85 else 5
            elif t < 0.65:
                idx = 4
            elif t < 0.84:
                idx = 2
            else:
                idx = 1
            c.set(x, y, ramp[idx])


def draw_box_34(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    top_h: int,
    ramp_top: list[RGBA],
    ramp_front: list[RGBA],
    seed: int = 3,
) -> None:
    """True 3/4 box with visible top plane (top_h px) and front elevation."""
    c.fill_rect(x0, y0, w, h, ramp_front[0])
    for dy in range(1, top_h):
        for dx in range(1, w - 1):
            hv = hash2d(x0 + dx, y0 + dy, seed) % 5
            idx = 5 if hv != 0 else 6
            if dx > w * 0.75:
                idx = 4
            c.set(x0 + dx, y0 + dy, ramp_top[idx])
    c.hline(x0 + 1, x0 + w - 2, y0 + top_h, ramp_front[5])
    for dy in range(top_h + 1, h - 1):
        for dx in range(1, w - 1):
            hv = hash2d(x0 + dx, y0 + dy, seed + 19) % 6
            idx = 3 + (1 if hv == 0 else (-1 if hv == 5 else 0))
            if dx > w * 0.78:
                idx = max(1, idx - 1)
            c.set(x0 + dx, y0 + dy, ramp_front[idx])


def draw_gear(
    c: Canvas, cx: int, cy: int, r_out: int, r_in: int, ramp: list[RGBA] = BRASS, teeth: int = 8
) -> None:
    for y in range(cy - r_out - 1, cy + r_out + 2):
        for x in range(cx - r_out - 1, cx + r_out + 2):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            if dist > r_out + 1.1:
                continue
            ang = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
            tooth_phase = (ang * teeth) % 1.0
            in_tooth = (0.18 <= tooth_phase <= 0.68)
            lim = r_out if in_tooth else (r_out - 1.7)
            if dist <= lim:
                if dist >= lim - 0.95:
                    c.set(x, y, ramp[0])
                elif dist >= r_in:
                    lit = (dx + dy) < 0
                    c.set(x, y, ramp[5 if lit else 3])
                elif dist <= 1.6:
                    c.set(x, y, ramp[6 if (dx <= 0 and dy <= 0) else 2])
                elif abs(dx) <= 0.9 or abs(dy) <= 0.9:
                    c.set(x, y, ramp[4 if (dx + dy) <= 0 else 2])


def draw_spoked_wheel(
    c: Canvas,
    cx: int,
    cy: int,
    r: int,
    tire_ramp: list[RGBA] = IRON,
    spoke_ramp: list[RGBA] = CRIMSON,
    hub_ramp: list[RGBA] = BRASS,
) -> None:
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > r + 0.45:
                continue
            if d >= r - 0.85:
                c.set(x, y, tire_ramp[0 if dy > 0 else 2])
            elif d >= r - 1.75:
                c.set(x, y, tire_ramp[4 if (dx + dy) < 0 else 2])
            elif d <= 1.4:
                c.set(x, y, hub_ramp[5 if dx <= 0 else 3])
            elif abs(dx) <= 0.75 or abs(dy) <= 0.75 or abs(abs(dx) - abs(dy)) <= 0.65:
                c.set(x, y, spoke_ramp[4 if dy <= 0 else 2])
            else:
                c.set(x, y, SHADOW_CORE)


def draw_arched_door(
    c: Canvas, cx: int, y_bot: int, w: int, h: int, frame_ramp: list[RGBA] = STONE, cool: bool = False
) -> None:
    """Victorian arched double boarding/building entrance door centered on cx."""
    x0 = cx - w // 2
    y0 = y_bot - h + 1
    r = w // 2
    trim_ramp = SILVER if cool else BRASS
    fan_core = AETHER_CORE if cool else GLOW_CORE
    fan_mid = AETHER_MID if cool else GLOW_MID
    # Stone / iron surround
    for dy in range(-2, h):
        y = y0 + dy
        for dx in range(-2, w + 2):
            x = x0 + dx
            if dy < r:
                dist = math.hypot(x - cx + 0.5, y - (y0 + r))
                if dist <= r + 2.2:
                    if dist >= r + 1.1:
                        c.set(x, y, frame_ramp[0])
                    elif dist >= r - 0.3:
                        c.set(x, y, frame_ramp[5 if x < cx else 3])
                    else:
                        c.set(x, y, fan_core if dist < r * 0.45 else (fan_mid if dy < r - 1 else trim_ramp[2]))
            else:
                if dx in (-2, w + 1):
                    c.set(x, y, frame_ramp[0])
                elif dx in (-1, w):
                    c.set(x, y, frame_ramp[4 if dx == -1 else 2])
                elif dy == r:
                    c.set(x, y, trim_ramp[3])
                else:
                    # Double mahogany & iron door leaves
                    wood_r = WALNUT_W if cool else MAHOGANY
                    if dx == 0 or dx == w - 1 or dy == h - 1:
                        c.set(x, y, wood_r[0])
                    elif x == cx - 1 or x == cx:
                        c.set(x, y, wood_r[1 if x == cx - 1 else 0])
                    else:
                        panel = (r + 2 <= dy <= h - 4) and (dx not in (1, w - 2))
                        c.set(x, y, wood_r[2 if panel else 4])
    # Door handles & threshold step
    c.set(cx - 2, y_bot - h // 2 + 2, trim_ramp[5])
    c.set(cx + 1, y_bot - h // 2 + 2, trim_ramp[5])
    c.fill_rect(x0 - 3, y_bot - 1, w + 6, 2, STONE[4])
    c.hline(x0 - 3, x0 + w + 2, y_bot, STONE[2])


def draw_gas_lantern_head(c: Canvas, cx: int, y_top: int, small: bool = False, cool: bool = False) -> None:
    cap_r = RED_COPPER if cool else COPPER
    fin_r = SILVER if cool else BRASS
    g_core = AETHER_CORE if cool else GLOW_CORE
    g_mid = AETHER_MID if cool else GLOW_MID
    g_rim = AETHER_RIM if cool else GLOW_WARM
    if small:
        c.set(cx, y_top, cap_r[0])
        c.hline(cx - 2, cx + 2, y_top + 1, cap_r[4])
        c.hline(cx - 2, cx + 2, y_top + 2, cap_r[0])
        for yy in range(y_top + 3, y_top + 6):
            c.set(cx - 2, yy, IRON[0])
            c.set(cx - 1, yy, g_core if yy == y_top + 4 else g_mid)
            c.set(cx, yy, g_core)
            c.set(cx + 1, yy, g_rim)
            c.set(cx + 2, yy, IRON[0])
        c.hline(cx - 1, cx + 1, y_top + 6, IRON[1])
    else:
        c.set(cx, y_top, fin_r[4])
        c.hline(cx - 1, cx + 1, y_top + 1, cap_r[4])
        c.hline(cx - 3, cx + 3, y_top + 2, cap_r[5])
        c.hline(cx - 3, cx + 3, y_top + 3, IRON[0])
        for yy in range(y_top + 4, y_top + 9):
            inset = 1 if yy >= y_top + 7 else 0
            xL, xR = cx - 3 + inset, cx + 3 - inset
            c.set(xL, yy, IRON[0])
            c.set(xR, yy, IRON[0])
            for xx in range(xL + 1, xR):
                d = abs(xx - cx) + abs(yy - (y_top + 5))
                c.set(xx, yy, g_core if d <= 1 else (g_mid if d <= 2 else g_rim))
        c.hline(cx - 2, cx + 2, y_top + 9, IRON[0])
        c.set(cx, y_top + 10, fin_r[3])


# ---------------------------------------------------------------------------
# GROUP 1: Iconic Landmarks & Heavy Structures (6)
# ---------------------------------------------------------------------------
def gen_bld_airship_mooring_tower() -> Image.Image:
    """4x8 (64x128): Riveted iron lattice spire, silver/copper docking ring, spiral stair & sky-platform."""
    c = Canvas(64, 128)
    draw_ground_shadow(c, 4, 121, 59, 126, taper=3)

    # 1. Heavy octagonal stone & brick base (y=92..125)
    draw_stone_plinth(c, 6, 114, 52, 12, top_h=3, seed=21)
    draw_brick_wall(c, 8, 92, 48, 23, BRICK, seed=22, quoins=True)
    c.fill_rect(7, 89, 50, 4, IRON[0])
    c.hline(8, 55, 90, STONE[5])
    c.hline(8, 55, 91, STONE[3])
    for bx in (8, 50):
        draw_cylinder_v(c, bx, 89, 6, 36, PRUSSIAN, top_h=2, rivets=True)
    draw_cylinder_v(c, 45, 88, 4, 34, RED_COPPER, top_h=2)
    draw_arched_door(c, 32, 125, 14, 21, STONE, cool=True)
    draw_gas_lantern_head(c, 19, 102, small=True, cool=True)
    draw_gas_lantern_head(c, 44, 102, small=True, cool=True)

    # 2. Tapered iron lattice tower & central silver/copper shaft + mahogany spiral stair (y=38..89)
    for y in range(38, 90):
        t = (y - 38) / 52.0
        half_w = int(11 + t * 9)
        xL, xR = 32 - half_w, 32 + half_w - 1
        if (y % 7) in (0, 1):
            c.hline(xL + 2, xR - 2, y, PRUSSIAN[1])
        # Central silver-steel & copper elevator / steam mast core
        draw_line(c, 29, y, 29, y, PRUSSIAN[0])
        c.set(30, y, SILVER[5 if y % 4 != 0 else 3])
        c.set(31, y, RED_COPPER[5 if y % 6 == 0 else 4])
        c.set(32, y, SILVER[3])
        c.set(33, y, SILVER[1])
        c.set(34, y, PRUSSIAN[0])
        # Spiral staircase wrapping around shaft!
        phase = (y - 38) % 16
        ang = (phase / 16.0) * 2.0 * math.pi
        sx = int(32 + math.sin(ang) * (half_w - 3))
        in_front = math.cos(ang) >= -0.15
        if in_front:
            c.hline(sx - 3, sx + 3, y, TEAK_W[4])
            c.hline(sx - 3, sx + 3, y + 1, WALNUT_W[1])
            c.set(sx + (3 if math.sin(ang) > 0 else -3), y - 2, SILVER[5])
            c.set(sx + (3 if math.sin(ang) > 0 else -3), y - 1, PRUSSIAN[2])
        # Outer riveted steel corner girders (3px each)
        for gx, shade in ((xL, 4), (xR - 2, 2)):
            c.set(gx, y, PRUSSIAN[0])
            c.set(gx + 1, y, STEEL[shade + (1 if y % 4 == 1 else 0)])
            c.set(gx + 2, y, PRUSSIAN[0])
        if (y - 38) % 13 in (0, 1):
            c.hline(xL, xR, y, PRUSSIAN[0 if (y - 38) % 13 == 0 else 4])
        else:
            rel = ((y - 38) % 13) / 13.0
            d1 = int(xL + 2 + rel * (xR - xL - 4))
            d2 = int(xR - 2 - rel * (xR - xL - 4))
            c.set(d1, y, STEEL[3])
            c.set(d1 + 1, y, PRUSSIAN[0])
            c.set(d2, y, PRUSSIAN[2])
            c.set(d2 - 1, y, PRUSSIAN[0])

    # 3. Sky Boarding Platform (3/4 octagonal mahogany/teak plank deck + silver railing, y=28..42)
    for y in range(29, 40):
        dy = y - 29
        cut = max(0, 5 - dy) if dy < 5 else max(0, dy - 6)
        xL, xR = 6 + cut, 57 - cut
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (29, 39):
                c.set(x, y, PRUSSIAN[0])
            elif y <= 36:
                plank = WALNUT_W[4 + ((x // 4 + y // 2) % 2)]
                if y == 33 and 24 <= x <= 39:
                    plank = VERDIGRIS[3]  # central hatch plate
                c.set(x, y, PRUSSIAN[1] if x % 6 == 0 else plank)
            else:
                c.set(x, y, STEEL[4 if x % 4 == 1 else 2])
    draw_line(c, 9, 40, 20, 48, PRUSSIAN[2], 2)
    draw_line(c, 54, 40, 43, 48, PRUSSIAN[1], 2)
    c.hline(10, 53, 35, SILVER[5])
    for rx in range(10, 54, 4):
        c.vline(rx, 35, 38, PRUSSIAN[0])
    draw_box_34(c, 52, 31, 10, 6, 3, WALNUT_W, PRUSSIAN, seed=5)

    # 4. Upper Spire & 3/4 Tilted Silver-Steel & Copper Docking Ring (y=2..33)
    for y in range(6, 33):
        hw = max(1, int(1 + (y - 6) * 0.24))
        for x in range(32 - hw, 32 + hw + 1):
            if x in (32 - hw, 32 + hw):
                c.set(x, y, PRUSSIAN[0])
            else:
                c.set(x, y, RED_COPPER[5 if x < 32 else 3])
    for y in range(10, 27):
        for x in range(13, 51):
            dx = (x - 31.5) / 16.5
            dy = (y - 18.0) / 6.2
            d = math.hypot(dx, dy)
            if 0.72 <= d <= 1.06:
                if y < 18 and abs(x - 32) <= 3:
                    continue
                is_rim = d < 0.79 or d > 0.99
                c.set(x, y, PRUSSIAN[0] if is_rim else SILVER[6 if dy < 0 else 4])
    draw_line(c, 18, 18, 29, 18, RED_COPPER[4])
    draw_line(c, 35, 18, 46, 18, RED_COPPER[4])
    # Aether beacon lantern finial at very top
    c.vline(32, 2, 6, SILVER[5])
    c.fill_rect(30, 4, 5, 4, AETHER_MID)
    c.set(32, 5, AETHER_CORE)
    c.stroke_rect(30, 4, 5, 4, PRUSSIAN[0])
    return c.im


def gen_bld_grand_clocktower() -> Image.Image:
    """5x9 (80x144): Victorian brick & verdigris copper spire with illuminated opal clockface."""
    c = Canvas(80, 144)
    draw_ground_shadow(c, 6, 137, 73, 142, taper=3)

    # 1. Stepped Victorian Gothic stone plinth & brick shaft (y=76..141)
    draw_stone_plinth(c, 8, 126, 64, 16, top_h=3, seed=31)
    draw_brick_wall(c, 11, 76, 58, 51, BRICK, seed=32, quoins=True)
    for bx in (9, 65):
        draw_stone_plinth(c, bx, 80, 6, 61, top_h=3, seed=33)
    # Tall Gothic lancet windows on brick shaft (y=84..104)
    for wx in (22, 37, 52):
        c.fill_rect(wx, 85, 6, 18, IRON[0])
        c.fill_rect(wx + 1, 87, 4, 15, GLASS_R[2])
        c.vline(wx + 2, 88, 100, AETHER_MID)
        c.hline(wx - 1, wx + 6, 103, STONE[5])
    draw_cylinder_v(c, 61, 76, 4, 50, RED_COPPER, top_h=2)
    draw_arched_door(c, 40, 141, 16, 24, STONE, cool=True)
    draw_gas_lantern_head(c, 25, 118, small=True, cool=True)
    draw_gas_lantern_head(c, 54, 118, small=True, cool=True)

    # 2. Corbeled Clock Stage & 3/4 Ledge (y=38..76)
    draw_stone_plinth(c, 7, 71, 66, 6, top_h=3, seed=34)
    draw_brick_wall(c, 9, 40, 62, 32, BRICK, seed=35, quoins=True)
    draw_box_34(c, 6, 35, 68, 7, 4, STONE, IRON, seed=36)
    # Decorative silver & copper corner spandrel gears behind clock bezel
    for gx, gy in ((20, 46), (59, 46), (20, 66), (59, 66)):
        draw_gear(c, gx, gy, 5, 2, SILVER, teeth=6)

    # Giant Illuminated Clockface (cx=40, cy=56, r=14)
    cx, cy = 40, 56
    for y in range(cy - 16, cy + 17):
        for x in range(cx - 16, cx + 17):
            d = math.hypot(x - cx, y - cy)
            if d <= 15.8:
                if d >= 14.6:
                    c.set(x, y, PRUSSIAN[0])
                elif d >= 12.6:
                    c.set(x, y, RED_COPPER[5 if (x - cx + y - cy) < 0 else 3])
                elif d >= 11.6:
                    c.set(x, y, PRUSSIAN[0])
                else:
                    if 5.2 <= d <= 6.6 and ((x + y) % 2 == 0):
                        c.set(x, y, SILVER[4])
                    elif d < 4.5:
                        c.set(x, y, AETHER_CORE)
                    else:
                        c.set(x, y, IVORY_R[6 if d < 9.0 else 5])
    for hr in range(12):
        ang = hr * (math.pi / 6.0)
        mx = int(round(cx + math.sin(ang) * 10.0))
        my = int(round(cy - math.cos(ang) * 10.0))
        c.set(mx, my, IRON[0])
    draw_line(c, cx, cy, cx - 6, cy - 4, IRON[0], 2)
    draw_line(c, cx, cy, cx + 7, cy - 6, IRON[0], 1)
    c.fill_rect(cx - 1, cy - 1, 3, 3, RED_COPPER[5])

    # 3. Open Belfry with Hanging Copper-Bronze Bell (y=22..35)
    c.fill_rect(16, 22, 48, 14, IRON[0])
    for bx in (17, 30, 46, 59):
        draw_stone_plinth(c, bx, 22, 4, 14, top_h=2, seed=37)
    c.fill_rect(22, 24, 8, 11, IRON[1])
    c.fill_rect(34, 23, 12, 12, IRON[1])
    c.fill_rect(50, 24, 8, 11, IRON[1])
    for by in range(25, 33):
        bw = 2 + (by - 25) // 2
        for bx in range(40 - bw, 40 + bw + 1):
            c.set(bx, by, RED_COPPER[5 if bx < 40 else 3])
    c.hline(36, 43, 33, RED_COPPER[4])
    c.set(40, 34, SILVER[6])

    # 4. Steep Verdigris Copper Spire + Corner Pinnacles (y=2..23)
    for px in (12, 63):
        for py in range(14, 23):
            pw = 1 + (py - 14) // 3
            c.hline(px - pw, px + pw, py, PATINA[4])
            c.set(px - pw, py, PATINA[0])
            c.set(px + pw, py, PATINA[0])
        c.set(px, 12, SILVER[6])
        c.set(px, 13, SILVER[4])
    for y in range(5, 23):
        hw = int(1 + (y - 5) * 1.28)
        xL, xR = 40 - hw, 40 + hw
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 22:
                c.set(x, y, PATINA[0])
            else:
                rel = (x - xL) / max(1, (xR - xL))
                if abs(x - 40) == 0 or (hw > 8 and abs(x - 40) == hw // 2):
                    c.set(x, y, PATINA[6 if x <= 40 else 2])
                elif rel < 0.35:
                    c.set(x, y, PATINA[5])
                elif rel < 0.68:
                    c.set(x, y, PATINA[4])
                else:
                    c.set(x, y, PATINA[2])
    c.vline(40, 1, 6, SILVER[5])
    c.hline(38, 42, 3, SILVER[6])
    c.set(40, 1, AETHER_CORE)
    return c.im


def gen_bld_rotunda_pump_house() -> Image.Image:
    """6x6 (96x96): Octagonal brick & verdigris copper dome steam-pumping station + steel flywheel."""
    c = Canvas(96, 96)
    draw_ground_shadow(c, 5, 89, 91, 94, taper=4)

    # 1. Octagonal 3/4 Red-Brick & Stone Body (x=8..74, y=44..91)
    for y in range(44, 91):
        bot_cut = max(0, y - 86)
        xL, xR = 8 + bot_cut, 73 - bot_cut
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 90:
                c.set(x, y, BRICK[0])
            elif y >= 82:
                c.set(x, y, STONE[5 if y == 82 else (2 if x >= 60 else 4)])
            elif x in (21, 22, 59, 60):
                c.set(x, y, STONE[5 if x < 40 else 3])
            else:
                row = y // 3
                mortar = (y % 3 == 2) or ((x + (3 if row % 2 else 0)) % 6 == 0)
                if x < 21:
                    c.set(x, y, BRICK[2 if mortar else 5])
                elif x <= 59:
                    hv = hash2d(x // 3, row, 41) % 5
                    c.set(x, y, BRICK[1 if mortar else (4 if hv == 0 else 3)])
                else:
                    c.set(x, y, BRICK[1 if mortar else 2])

    # Deep reddish furnace-ember & cool glass arched windows (zero yellow!)
    for wx in (14, 28, 53):
        w_w = 5 if wx == 14 else 6
        for wy in range(53, 69):
            for xx in range(wx, wx + w_w):
                if xx in (wx, wx + w_w - 1) or wy in (53, 68):
                    c.set(xx, wy, IRON[0])
                elif wy == 60 or xx == wx + w_w // 2:
                    c.set(xx, wy, IRON[2])
                else:
                    c.set(xx, wy, EMBER_CORE if wy < 59 else EMBER_MID)
        c.hline(wx - 1, wx + w_w, 69, STONE[5])

    # Riveted iron cornice ring (y=41..45)
    c.fill_rect(6, 41, 70, 5, IRON[0])
    c.hline(7, 74, 42, STEEL[5])
    c.hline(7, 74, 43, STEEL[3])
    for rx in range(9, 74, 4):
        c.set(rx, 43, SILVER[5])

    # 2. Huge 3/4 Verdigris Copper Octagonal Dome (y=10..41 — ~42% top plane!)
    cx_d = 41.0
    for y in range(11, 42):
        t = (41 - y) / 30.0
        hw = int(round(34.0 * math.sqrt(max(0.0, 1.0 - (t ** 1.75)))))
        xL, xR = int(cx_d - hw), int(cx_d + hw)
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 11:
                c.set(x, y, PATINA[0])
                continue
            u = (x - cx_d) / max(1, hw)
            rib = any(abs(u - ru) < 0.045 for ru in (-0.65, -0.25, 0.25, 0.65))
            if rib:
                c.set(x, y, RED_COPPER[4 if u < 0 else 2])
            else:
                light = -u * 0.6 + t * 0.45
                if light > 0.35:
                    idx = 6
                elif light > 0.08:
                    idx = 5
                elif light > -0.18:
                    idx = 4
                elif light > -0.42:
                    idx = 3
                else:
                    idx = 2
                if (x + y) % 7 == 0 and idx < 6:
                    idx += 1
                c.set(x, y, PATINA[idx])

    # Reddish-copper & silver cupola steam lantern on crown (x=34..47, y=2..14)
    draw_cylinder_v(c, 35, 5, 12, 9, RED_COPPER, top_h=3, rivets=True)
    c.fill_rect(37, 8, 8, 4, AETHER_MID)
    c.hline(34, 47, 5, SILVER[5])
    c.vline(41, 1, 5, SILVER[6])
    for sx, sy, sr in ((46, 4, 2), (50, 3, 3), (54, 4, 2)):
        for yy in range(sy - sr, sy + sr + 1):
            for xx in range(sx - sr, sx + sr + 1):
                if (xx - sx) ** 2 + (yy - sy) ** 2 <= sr * sr + 1:
                    c.set(xx, yy, STEAM[0 if yy == sy + sr else (6 if yy < sy else 4)])

    # 3. External Machined Steel Flywheel, Steam Cylinder & Reddish-Copper Intake Pipes on Right
    draw_stone_plinth(c, 68, 80, 24, 11, top_h=3, seed=44)
    draw_cylinder_h(c, 64, 64, 14, 9, STEEL)
    draw_gear(c, 81, 66, 13, 9, SILVER, teeth=16)
    draw_spoked_wheel(c, 81, 66, 11, PRUSSIAN, SILVER, hub_ramp=RED_COPPER)
    draw_line(c, 68, 68, 81, 63, STEEL[6], 2)
    draw_cylinder_h(c, 66, 49, 20, 6, RED_COPPER)
    draw_cylinder_v(c, 82, 50, 6, 31, RED_COPPER, top_h=2, rivets=True)
    draw_arched_door(c, 41, 90, 14, 21, STONE, cool=True)
    return c.im


def gen_prop_gantry_steam_crane() -> Image.Image:
    """5x5 (80x80): Dockside iron portal crane with brass boiler cab, chain hook & coal box."""
    c = Canvas(80, 80)
    # Portal leg shadows + hook drop shadow
    draw_ground_shadow(c, 5, 73, 25, 78, taper=2)
    draw_ground_shadow(c, 48, 73, 68, 78, taper=2)
    draw_ellipse_shadow(c, 70, 74, 6, 2.5)

    # 1. Rear portal legs (3/4 depth offset, y=44..73)
    for lx in (17, 57):
        draw_cylinder_v(c, lx, 44, 6, 30, IRON, top_h=2, rivets=True)
    # Portal arch cross-girder (open archway underneath y=52..76!)
    draw_box_34(c, 8, 43, 56, 9, 4, STEEL, IRON, seed=51)
    # Front portal legs on rail wheel bogies (y=46..76)
    for lx in (8, 51):
        draw_cylinder_v(c, lx, 46, 8, 28, STEEL, top_h=2, rivets=True)
        c.fill_rect(lx - 2, 72, 12, 4, IRON[0])
        c.fill_rect(lx - 1, 73, 4, 3, STEEL[4])
        c.fill_rect(lx + 5, 73, 4, 3, STEEL[4])
    # Curved knee braces under portal arch
    draw_line(c, 16, 56, 23, 51, IRON[2], 2)
    draw_line(c, 50, 56, 43, 51, IRON[2], 2)

    # 2. Revolving Turntable Deck (x=6..60, y=35..44, visible 3/4 top deck!)
    draw_gear(c, 34, 42, 14, 10, BRASS, teeth=14)
    draw_box_34(c, 6, 34, 54, 9, 4, STEEL, IRON, seed=52)

    # 3. Rear Coal Bunker Box brimming with coal (x=4..16, y=24..37)
    draw_box_34(c, 4, 25, 13, 12, 4, COAL_R, IRON, seed=53)
    for cx_p, cy_p in ((7, 24), (10, 23), (13, 24), (9, 25), (12, 25)):
        c.fill_rect(cx_p, cy_p, 3, 2, COAL_R[4 if cx_p % 2 else 2])
        c.set(cx_p, cy_p - 1, COAL_R[0])

    # 4. Vertical Brass-Banded Steam Boiler & Smokestack (x=15..29, y=8..36)
    draw_cylinder_v(c, 16, 16, 13, 20, IRON, top_h=3, rivets=True)
    # Gleaming brass boiler bands + pressure gauge
    for by in (21, 27, 32):
        c.hline(17, 27, by, BRASS[4])
        c.set(20, by, BRASS[6])
    c.fill_rect(21, 23, 3, 3, CANVAS[6])
    c.stroke_rect(20, 22, 5, 5, BRASS[2])
    # Boiler smokestack + steam puff
    draw_cylinder_v(c, 20, 5, 5, 12, COPPER, top_h=2)
    c.fill_rect(24, 3, 4, 3, STEAM[5])
    c.fill_rect(27, 2, 5, 3, STEAM[4])

    # 5. Operator Wooden/Iron Cab (x=28..49, y=17..36)
    draw_box_34(c, 28, 17, 21, 19, 5, COPPER, MAHOGANY, seed=54)
    # Front/side glass cab windows + brass control levers inside
    c.fill_rect(31, 24, 7, 7, GLASS_R[2])
    c.line_x = draw_line(c, 32, 29, 36, 25, GLASS_R[5])
    c.fill_rect(40, 24, 7, 7, GLASS_R[3])
    c.vline(43, 26, 30, BRASS[5])
    c.stroke_rect(30, 23, 9, 9, IRON[0])
    c.stroke_rect(39, 23, 9, 9, IRON[0])

    # 6. Angled Lattice Crane Jib Boom + Pulley + Chain Hook (x=46..76, y=4..63)
    draw_line(c, 45, 32, 72, 7, IRON[0], 4)
    draw_line(c, 45, 27, 70, 5, STEEL[4], 2)
    draw_line(c, 47, 33, 73, 9, STEEL[2], 2)
    # Lattice cross-ties along jib
    for step in range(5):
        jx = 49 + step * 5
        jy = 28 - step * 5
        draw_line(c, jx, jy - 3, jx + 3, jy + 1, BRASS[3])
    # Tension stay rod from cab top to jib tip
    draw_line(c, 36, 17, 70, 6, STEEL[3], 1)
    # Brass pulley sheave at boom tip
    draw_gear(c, 72, 8, 4, 2, BRASS, teeth=8)
    # Twin steel hoist cables & heavy forged hook block (x=66..75, y=11..62)
    for hy in range(12, 48):
        c.set(70, hy, IRON[0 if hy % 2 == 0 else 4])
        c.set(73, hy, IRON[0 if hy % 2 == 1 else 3])
    # Riveted brass-and-iron pulley block
    draw_box_34(c, 67, 47, 9, 8, 3, BRASS, IRON, seed=55)
    # Forged cargo hook
    draw_line(c, 71, 55, 71, 59, STEEL[5], 2)
    draw_line(c, 71, 60, 68, 62, STEEL[4], 2)
    draw_line(c, 67, 61, 67, 58, STEEL[5], 2)
    return c.im


def gen_prop_canal_iron_bridge() -> Image.Image:
    """6x4 (96x64): Walkable riveted arched iron & cobble bridge with corner Aether streetlamps."""
    c = Canvas(96, 64)
    draw_ground_shadow(c, 0, 58, 95, 62, taper=1)

    def arch_rise(x: int) -> int:
        u = (x - 47.5) / 48.0
        return int(round(4.0 * (1.0 - u * u)))

    # 1. Walkable Cambered Cobblestone Roadway Deck (y=16..42)
    for x in range(0, 96):
        rise = arch_rise(x)
        y_top = 18 - rise
        y_bot = 40 - rise
        for y in range(y_top, y_bot + 1):
            row = (y - y_top) // 4
            mortar = ((y - y_top) % 4 == 3) or ((x + (3 if row % 2 else 0)) % 6 == 0)
            if y in (y_top, y_bot):
                c.set(x, y, COBBLE[1])
            elif y in (y_top + 1, y_bot - 1):
                c.set(x, y, STEEL[4] if x % 8 < 6 else PRUSSIAN[1])  # steel curb drain strip
            elif mortar:
                c.set(x, y, COBBLE[2])
            else:
                hv = hash2d(x // 6, row, 61) % 5
                c.set(x, y, COBBLE[4 + (1 if hv == 0 else (-1 if hv == 4 else 0))])

    # 2. North Wrought-Iron Lattice Parapet (y=7..18)
    for x in range(12, 84):
        rise = arch_rise(x)
        rt = 9 - rise
        rb = 17 - rise
        c.set(x, rt, PRUSSIAN[0])
        c.set(x, rt + 1, RED_COPPER[5] if x % 12 in (0, 1) else STEEL[5])
        c.set(x, rb, PRUSSIAN[0])
        if x % 4 == 0 or ((x + rb) % 6 == 0):
            for yy in range(rt + 2, rb):
                c.set(x, yy, PRUSSIAN[2 if x % 4 == 0 else 1])

    # 3. South Parapet + Sweeping Riveted Cast-Iron Arch Girder & Masonry Abutments
    for x in range(14, 82):
        rise = arch_rise(x)
        u = (x - 47.5) / 35.0
        y_arch_under = int(round(47 + 12 * (u * u)))
        rt = 33 - rise
        rb = 41 - rise
        c.set(x, rt, PRUSSIAN[0])
        c.set(x, rt + 1, STEEL[5])
        if x % 4 == 0:
            c.vline(x, rt + 2, rb - 1, PRUSSIAN[1])
        for y in range(rb, min(61, y_arch_under + 1)):
            if y == rb or y == y_arch_under:
                c.set(x, y, PRUSSIAN[0])
            elif y >= y_arch_under - 3:
                c.set(x, y, STEEL[4 if y == y_arch_under - 2 else 3])
            else:
                is_rib = (x % 8 == 0)
                c.set(x, y, STEEL[4] if is_rib else PRUSSIAN[2])
                if x % 8 == 4 and y % 3 == 0:
                    c.set(x, y, RED_COPPER[4])  # copper spandrel rivet rosette

    # Machined silver-steel & verdigris keystone gear medallion at center of arch
    draw_gear(c, 48, 44, 5, 2, SILVER, teeth=8)

    # 4. Four Corner Stone Abutment Piers + Cool Aether Streetlamps on NW & NE corners
    for px in (2, 82):
        draw_stone_plinth(c, px, 11, 12, 10, top_h=3, seed=62)
        c.vline(px + 5, 8, 12, PRUSSIAN[0])
        c.vline(px + 6, 8, 12, STEEL[4])
        draw_gas_lantern_head(c, px + 6, 0, small=False, cool=True)
        draw_stone_plinth(c, px, 36, 13, 24, top_h=4, seed=63)
        draw_cylinder_v(c, px + 3, 30, 7, 8, PRUSSIAN, top_h=2)
        c.hline(px + 4, px + 8, 30, RED_COPPER[5])
    return c.im


def gen_prop_iron_arch_gate() -> Image.Image:
    """6x4 (96x64): Wrought-iron & brick factory/park entrance arch with silver/crimson gear crest."""
    c = Canvas(96, 64)
    draw_ground_shadow(c, 2, 58, 25, 62, taper=2)
    draw_ground_shadow(c, 70, 58, 93, 62, taper=2)

    # 1. Left & Right Red-Brick & Dressed Stone Gate Piers (x=4..20, x=75..91, y=16..60)
    for px in (4, 75):
        draw_stone_plinth(c, px - 1, 50, 19, 11, top_h=3, seed=71)
        draw_brick_wall(c, px, 22, 17, 29, BRICK, seed=72, quoins=True)
        draw_stone_plinth(c, px - 2, 16, 21, 7, top_h=4, seed=73)
        # Oxidized verdigris & silver factory crest plaque on front of each pier
        c.fill_rect(px + 4, 32, 9, 7, VERDIGRIS[3])
        c.stroke_rect(px + 4, 32, 9, 7, PRUSSIAN[0])
        c.hline(px + 5, px + 11, 34, SILVER[5])
        # Reddish-copper & verdigris finial urn atop pier
        draw_cylinder_v(c, px + 5, 10, 7, 7, RED_COPPER, top_h=2)

    # Open-swung wrought-iron side gate leaves hugging inner pier faces (leaving center x=28..67 passable)
    for gx0, gx1 in ((21, 28), (67, 74)):
        c.hline(gx0, gx1, 29, PRUSSIAN[0])
        c.hline(gx0, gx1, 54, PRUSSIAN[0])
        for x in range(gx0, gx1 + 1, 2):
            c.vline(x, 26, 57, PRUSSIAN[0 if x % 4 == 0 else 3])
            c.set(x, 25, SILVER[6])
    # Inner bracket Aether-arc lanterns flanking gateway
    draw_line(c, 21, 26, 25, 26, PRUSSIAN[0], 2)
    draw_gas_lantern_head(c, 25, 21, small=True, cool=True)
    draw_line(c, 70, 26, 74, 26, PRUSSIAN[0], 2)
    draw_gas_lantern_head(c, 70, 21, small=True, cool=True)

    # 2. Overhead Sweeping Wrought-Iron Archway (x=14..81, y=3..24)
    for x in range(15, 81):
        u = (x - 47.5) / 34.0
        y_low = int(round(14 + 9 * (u * u)))
        y_high = int(round(5 + 10 * (u * u)))
        c.set(x, y_high, PRUSSIAN[0])
        c.set(x, y_high + 1, STEEL[5])
        c.set(x, y_low - 1, STEEL[3])
        c.set(x, y_low, PRUSSIAN[0])
        if x % 3 == 0:
            c.vline(x, y_high + 2, y_low - 2, PRUSSIAN[1])
            c.set(x, y_high - 1, SILVER[5])
        elif (x + y_high) % 4 == 0 and y_low - y_high > 4:
            c.set(x, (y_high + y_low) // 2, RED_COPPER[4])

    # 3. Prominent Central Silver-Steel Gear & Winged Clockwork Crest (cx=48, cy=10)
    c.fill_rect(38, 7, 20, 8, PRUSSIAN[0])
    c.fill_rect(39, 8, 18, 6, CRIMSON_E[3])
    draw_gear(c, 48, 9, 8, 4, SILVER, teeth=10)
    c.fill_rect(46, 8, 4, 3, AETHER_MID)
    draw_line(c, 33, 10, 39, 8, SILVER[5], 2)
    draw_line(c, 56, 8, 62, 10, SILVER[4], 2)
    return c.im


# ---------------------------------------------------------------------------
# GROUP 2: Airships, Trains, Boats & Steam Vehicles (10)
# ---------------------------------------------------------------------------
def gen_prop_brass_airship_dirigible() -> Image.Image:
    """10x5 (160x80): Majestic cool silver-grey/dove-linen Imperial Airship, crimson/cobalt stripes, verdigris fins & mahogany gondola."""
    c = Canvas(160, 80)
    draw_ellipse_shadow(c, 82.0, 75.0, 58.0, 3.6)

    # 1. Top Dorsal Stabilizing Fin in Oxidized Verdigris-Mint & Steel (aft spine, x=14..52, y=2..14)
    for y in range(2, 15):
        x_start = 14 + (14 - y) // 2
        x_end = 52 - (14 - y) * 2
        if x_end < x_start:
            continue
        for x in range(x_start, x_end + 1):
            if y == 2 or x in (x_start, x_end):
                c.set(x, y, SILVER[4 if y == 2 else 0])
            elif (x - x_start) % 6 == 0:
                c.set(x, y, STEEL[5])
            else:
                c.set(x, y, VERDIGRIS[5 if y < 8 else 3])

    # 2. Main 3/4 Ribbed Silver-Grey / Dove-Linen Imperial Envelope (x=8..153, y=7..48)
    cx_e, cy_e = 82.0, 27.5
    for y in range(6, 50):
        for x in range(7, 155):
            u = (x - cx_e) / (71.0 if x >= cx_e else 74.0)
            if abs(u) > 1.0:
                continue
            shape_r = 20.5 * math.sqrt(max(0.0, 1.0 - u * u)) * (1.04 if u > 0 else (0.92 + 0.08 * (1.0 + u)))
            if shape_r < 1.2:
                continue
            v = (y - cy_e) / shape_r
            if abs(v) > 1.0:
                continue
            edge_dist = shape_r * (1.0 - abs(v))
            if edge_dist < 1.05:
                c.set(x, y, PRUSSIAN[0])
                continue

            # Riveted silver-steel & burnished-copper nose cone at bow (x >= 139) & tail cone (x <= 17)
            if x >= 139 or x <= 17:
                cone_r = RED_COPPER if (x >= 148 or x <= 12) else SILVER
                c.set(x, y, cone_r[6 if v < -0.15 else (4 if v < 0.35 else 2)])
                continue

            # 8 curved 3/4 circumferential silver-steel structural ribs!
            rib_hit = False
            for rx_base in (28, 43, 58, 74, 90, 106, 121, 134):
                curve = int(round(3.2 * (1.0 - v * v)))
                if abs(x - (rx_base + curve)) <= 1:
                    rib_hit = True
                    is_lead = (x == rx_base + curve)
                    c.set(x, y, SILVER[6 if (v < 0.15 and is_lead) else (4 if v < 0.5 else 2)])
                    break
            if rib_hit:
                continue

            # Longitudinal steel dorsal stringer girder (3/4 top-down cue!)
            if abs(v + 0.48) < 0.065:
                c.set(x, y, STEEL[6 if v < 0 else 3])
                continue

            # Bold Imperial Crimson & Cobalt Enamel longitudinal hull stripes along equator!
            if 0.08 <= v < 0.21:
                c.set(x, y, CRIMSON_E[5 if v < 0.15 else 3])
                continue
            if 0.21 <= v < 0.25:
                c.set(x, y, DOVE_LINEN[6])  # crisp coolwhite separating pinstripe!
                continue
            if 0.25 <= v <= 0.38:
                c.set(x, y, COBALT_E[5 if v < 0.32 else 3])
                continue

            # 3/4 top-down cool dove-linen / silver-grey envelope shading
            gore_seam = ((int((v + 1.0) * 6.0)) != (int((v + 0.94) * 6.0)))
            if v < -0.55:
                idx = 5
            elif v < -0.12:
                idx = 6  # bright coolwhite sunlit dorsal plane!
            elif v < 0.32:
                idx = 4
            elif v < 0.68:
                idx = 2  # lavender-ashlar mid-shadow
            else:
                idx = 1  # deep lavender-ashlar belly shade
            if gore_seam and idx > 1:
                idx -= 1
            c.set(x, y, DOVE_LINEN[idx])

    # Silver-steel bowsprit lance at nose (x=151..158, y=27..28)
    c.hline(151, 158, 27, SILVER[6])
    c.hline(151, 157, 28, PRUSSIAN[0])

    # Starboard 3/4 Horizontal Verdigris-Mint Tail Fin protruding toward viewer (x=10..36, y=26..35)
    for y in range(26, 35):
        x0 = 10 + abs(y - 30)
        x1 = 36 - abs(y - 30)
        for x in range(x0, x1 + 1):
            if y in (26, 34) or x in (x0, x1):
                c.set(x, y, PRUSSIAN[0])
            else:
                c.set(x, y, VERDIGRIS[5 if y < 30 else 3])

    # 3. Suspension Steel Cables & Dark Wrought-Iron + Mahogany Gondola with Cool Cyan Windows (x=44..116, y=45..68)
    for sx_top, sx_bot in ((50, 52), (66, 66), (82, 82), (98, 98), (112, 108)):
        draw_line(c, sx_top, 45, sx_bot, 52, PRUSSIAN[2], 1)

    for y in range(51, 68):
        taper = max(0, y - 63) * 2
        bow_cut = max(0, 55 - y) if y < 55 else 0
        xL = 46 + taper
        xR = 114 - taper - bow_cut
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (51, 67):
                c.set(x, y, WALNUT_W[0])
            elif y <= 54:
                c.set(x, y, RED_COPPER[5 if y == 52 else 3])  # 3/4 reddish-copper gondola roof deck
            elif y == 55:
                c.set(x, y, SILVER[5])
            elif 57 <= y <= 61 and x >= 101:
                # Forward panoramic cyan bridge glass
                c.set(x, y, AETHER_CORE if (x + y) % 4 == 0 else AETHER_MID)
            elif 57 <= y <= 61 and ((x - 52) % 9 in (1, 2, 3, 4)) and x < 98:
                # Cool Aether-cyan illuminated cabin portholes!
                c.set(x, y, AETHER_CORE if y == 58 else AETHER_MID)
            elif y >= 64:
                c.set(x, y, PRUSSIAN[3 if y == 64 else 1])
            else:
                c.set(x, y, WALNUT_W[4 if y < 60 else 2])

    # Rear gondola reddish-copper boiler exhaust stack
    draw_cylinder_v(c, 42, 46, 5, 14, RED_COPPER, top_h=2)

    # Twin Outboard Side Propeller Nacelles & Spinning Silver-Steel Blades (x=64 & x=92)
    for px in (64, 92):
        draw_line(c, px, 56, px + 2, 60, PRUSSIAN[0], 2)
        draw_cylinder_h(c, px - 4, 58, 9, 6, STEEL)
        for by in range(52, 70):
            dist = abs(by - 61)
            if dist >= 2:
                c.set(px + 4, by, PRUSSIAN[0])
                c.set(px + 3, by, SILVER[6 if by < 61 else 4])
                if dist in (3, 4, 5):
                    c.set(px + 5, by, STEAM[5])
        c.fill_rect(px + 2, 59, 4, 4, RED_COPPER[5])
        c.stroke_rect(px + 1, 58, 6, 6, PRUSSIAN[0])
    return c.im


def gen_prop_scout_steam_skiff() -> Image.Image:
    """6x3 (96x48): Compact copper-prow sky-skiff airship with cool silver-linen gas-pod & mahogany deck."""
    c = Canvas(96, 48)
    draw_ellipse_shadow(c, 48.0, 44.0, 35.0, 2.5)

    # 1. Compact Overhead Ribbed Dove-Linen Sky-Skiff Gasbag Pod + Verdigris Tail Fin (x=18..78, y=2..17)
    for y in range(2, 9):
        c.hline(18 + (8 - y) // 2, 32 - (8 - y), y, VERDIGRIS[5 if y < 6 else 3])
    c.vline(18, 3, 8, SILVER[4])
    for y in range(4, 17):
        v = (y - 10.0) / 6.2
        hw = int(29.0 * math.sqrt(max(0.0, 1.0 - v * v)))
        xL, xR = 48 - hw, 48 + hw
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (4, 16):
                c.set(x, y, PRUSSIAN[0])
            elif x >= 71 or x <= 24:
                c.set(x, y, RED_COPPER[5 if v < 0 else 3])
            elif (x - 28) % 9 == 0:
                c.set(x, y, SILVER[5 if v < 0.2 else 3])
            elif 0.12 <= v <= 0.34:
                c.set(x, y, COBALT_E[5 if v < 0.24 else 3])
            else:
                c.set(x, y, DOVE_LINEN[6 if v < -0.15 else (4 if v < 0.4 else 2)])
    # Steel rigging struts connecting upper gas-pod to open skiff deck!
    for sx in (30, 46, 62):
        draw_line(c, sx, 16, sx, 22, PRUSSIAN[0], 1)
        draw_line(c, sx + 1, 16, sx + 1, 22, SILVER[5], 1)

    # 2. Sleek 3/4 Boat Hull with Open Mahogany/Teak Deck & Hammered Reddish-Copper Prow (x=8..90, y=19..38)
    for y in range(19, 39):
        if y <= 28:
            dy = abs(y - 23.5) / 5.0
            xL = int(10 + dy * 5)
            xR = int(89 - dy * 13)
        else:
            dy = (y - 28) / 10.0
            xL = int(10 + dy * 8)
            xR = int(89 - dy * 12)
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (19, 38):
                c.set(x, y, WALNUT_W[0])
            elif x >= 74:
                c.set(x, y, RED_COPPER[6 if y < 26 else (4 if y < 32 else 2)])
            elif y <= 27:
                if y in (20, 27):
                    c.set(x, y, SILVER[4])
                else:
                    c.set(x, y, TEAK_W[5 if (y % 2 == 0) else 3])
            elif y == 28:
                c.set(x, y, SILVER[5])
            elif y >= 35:
                c.set(x, y, PRUSSIAN[3 if y == 35 else 1])
            else:
                c.set(x, y, WALNUT_W[4 if y < 32 else 2])
                if x % 6 == 0 and y == 31:
                    c.set(x, y, SILVER[5])

    # Aft Vertical Reddish-Copper Steam Boiler + Pusher Propeller
    draw_cylinder_v(c, 14, 15, 10, 12, RED_COPPER, top_h=3, rivets=True)
    c.hline(15, 22, 20, SILVER[5])
    draw_line(c, 7, 22, 7, 34, SILVER[5], 2)
    draw_line(c, 8, 22, 8, 34, PRUSSIAN[0], 1)
    c.fill_rect(6, 27, 4, 3, RED_COPPER[5])

    # Mid-deck Silver Helm Wheel & Angled Glass Windscreen (x=54..69)
    draw_spoked_wheel(c, 55, 24, 3, SILVER, SILVER, hub_ramp=RED_COPPER)
    draw_line(c, 65, 26, 70, 20, GLASS_R[6], 2)

    # Starboard Foreground Outrigger Winglet & Lift-Fan Pod (x=40..58, y=31..40)
    draw_ellipse_shadow(c, 49.0, 36.0, 9.0, 3.0)
    for y in range(33, 39):
        for x in range(40, 59):
            d = ((x - 49.0) / 9.0) ** 2 + ((y - 36.0) / 2.8) ** 2
            if d <= 1.0:
                if d >= 0.7:
                    c.set(x, y, SILVER[5 if y < 36 else 2])
                else:
                    blade = abs(x - 49) <= 2 or y == 36
                    c.set(x, y, STEEL[6] if blade else PRUSSIAN[1])
    return c.im


def gen_prop_steam_locomotive() -> Image.Image:
    """7x3 (112x48): True 3/4 Prussian-iron, silver-steel & copper steam locomotive with crimson wheels."""
    c = Canvas(112, 48)
    draw_ground_shadow(c, 4, 42, 109, 46, taper=2)

    # 1. Engineer's Cab at Rear (x=6..36, y=4..36) with wide 9px 3/4 crimson roof top plane & crisp eave
    for y in range(4, 13):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        for x in range(6 + inset, 36 - inset):
            if y == 4 or x in (6 + inset, 35 - inset):
                c.set(x, y, CRIMSON_E[0])
            elif y == 12:
                c.set(x, y, PRUSSIAN[0])  # crisp roof overhang crease!
            elif y == 11:
                c.set(x, y, SILVER[5])    # silver rain-gutter trim
            else:
                c.set(x, y, CRIMSON_E[6 if y <= 7 else 5])
    # 3/4 copper & glass cab roof ventilator hatch (x=15..26, y=6..9)
    c.stroke_rect(15, 6, 11, 4, RED_COPPER[3])
    c.fill_rect(16, 7, 9, 2, GLASS_R[4])
    c.hline(17, 23, 7, AETHER_CORE)

    # Shaded vertical cab side wall (y=13..34)
    c.fill_rect(8, 13, 27, 22, PRUSSIAN[0])
    c.hline(9, 33, 13, PRUSSIAN[1])  # under-eave cast shadow
    for y in range(14, 34):
        for x in range(9, 34):
            c.set(x, y, PRUSSIAN[3 if y < 23 else 2])
    # 3/4 raked front cab window on boiler shoulder (x=33..36, y=14..21)
    c.fill_rect(33, 15, 3, 6, GLASS_R[5])
    # Silver-rimmed arched cab side windows with cool cyan glass glint
    for wx in (11, 21):
        c.fill_rect(wx, 16, 8, 8, SILVER[4])
        c.fill_rect(wx + 1, 17, 6, 6, GLASS_R[3])
        c.set(wx + 2, 18, AETHER_CORE)
        c.set(wx + 3, 19, GLASS_R[5])
    c.hline(8, 34, 27, CRIMSON_E[4])
    c.hline(8, 34, 28, SILVER[5])

    # 2. Long Cylindrical 3/4 Boiler (x=34..96, y=9..31) with top walkway rail & elliptical front smokebox
    # Far-side top silver handrail along north edge of boiler
    c.hline(36, 90, 8, SILVER[4])
    for post_x in (38, 50, 64, 78):
        c.vline(post_x, 8, 10, SILVER[3])
    for y in range(10, 32):
        t = (y - 10) / 21.0
        for x in range(34, 95):
            if y in (10, 31):
                c.set(x, y, PRUSSIAN[0])
                continue
            if x in (46, 47, 63, 64, 79, 80):
                c.set(x, y, SILVER[6 if t < 0.42 else (4 if t < 0.72 else 2)])
                continue
            ramp = STEEL if x >= 81 else PRUSSIAN
            # Broad 3/4 top-plane highlight across upper 42% of cylinder!
            if t < 0.14:
                idx = 5
            elif t < 0.42:
                idx = 6
            elif t < 0.56:
                idx = 4
            elif t < 0.78:
                idx = 2
            else:
                idx = 1
            c.set(x, y, ramp[idx])

    # 3/4 Foreshortened Elliptical Front Smokebox Face (x=90..99, y=10..31)
    for y in range(10, 32):
        dy = (y - 20.5) / 10.5
        if abs(dy) <= 1.0:
            rx = int(round(4.2 * math.sqrt(max(0.0, 1.0 - dy * dy))))
            for x in range(94 - rx, 95 + rx + 1):
                edge = x in (94 - rx, 95 + rx) or abs(dy) > 0.88
                c.set(x, y, PRUSSIAN[0] if edge else SILVER[5 if x < 95 else 3])
    c.fill_rect(94, 19, 3, 3, RED_COPPER[5])  # central brass smokebox locking wheel

    # Boiler Top Fittings with 3/4 oval tops: Copper Steam Dome (x=51..60), Sand Dome (x=67..74), Smokestack (x=83..90)
    draw_cylinder_v(c, 51, 3, 10, 9, RED_COPPER, top_h=4)
    c.hline(53, 58, 4, RED_COPPER[6])
    draw_cylinder_v(c, 67, 5, 8, 7, SILVER, top_h=3)
    draw_cylinder_v(c, 83, 2, 8, 10, PRUSSIAN, top_h=3)
    c.hline(82, 91, 2, RED_COPPER[5])
    c.hline(83, 90, 3, RED_COPPER[6])
    for sx, sy, sw in ((75, 1, 6), (67, 1, 6), (59, 1, 5)):
        c.fill_rect(sx, sy, sw, 3, STEAM[5 if sy == 1 else 4])
        c.hline(sx, sx + sw - 1, sy + 3, STEAM[2])

    # Top-mounted Aether Headlamp on front of smokebox (x=95..101, y=11..16)
    draw_box_34(c, 95, 11, 6, 6, 2, RED_COPPER, SILVER, seed=80)
    c.fill_rect(99, 13, 3, 3, AETHER_CORE)
    c.set(100, 14, AETHER_MID)

    # 3. 3/4 Crimson Running Board Top Strip, Crimson Driving Wheels, Piston & Cowcatcher (y=29..44)
    c.hline(6, 98, 29, CRIMSON_E[6])   # 3/4 sunlit running-board top surface
    c.hline(6, 99, 30, CRIMSON_E[4])
    c.hline(6, 99, 31, PRUSSIAN[0])
    for wcx in (22, 40, 58):
        draw_spoked_wheel(c, wcx, 37, 6, STEEL, CRIMSON_E, hub_ramp=SILVER)
    for wcx in (75, 89):
        draw_spoked_wheel(c, wcx, 39, 4, STEEL, CRIMSON_E, hub_ramp=SILVER)
    draw_box_34(c, 76, 31, 13, 9, 3, SILVER, PRUSSIAN, seed=82)
    c.hline(77, 87, 34, PRUSSIAN[0])
    c.hline(21, 77, 37, STEEL[6])
    c.hline(21, 77, 38, PRUSSIAN[0])
    for dy in range(11):
        y = 32 + dy
        x_end = 98 + dy
        c.hline(96, x_end, y, PRUSSIAN[0 if dy in (0, 10) else (5 if dy < 3 else (4 if dy % 2 == 0 else 1))])
        c.set(x_end, y, STEEL[5])
    return c.im


def gen_prop_coal_tender_car() -> Image.Image:
    """4x3 (64x48): Riveted coal tender car showing heaped coal 3/4 top plane."""
    c = Canvas(64, 48)
    draw_ground_shadow(c, 3, 42, 60, 46, taper=2)

    # 1. 3/4 Rim & Heaped Anthracite Coal Top Plane (x=6..57, y=8..24)
    c.fill_rect(6, 12, 52, 12, PRUSSIAN[0])
    c.stroke_rect(7, 13, 50, 10, SILVER[4])
    c.fill_rect(8, 14, 11, 8, PRUSSIAN[3])
    draw_cylinder_v(c, 10, 11, 7, 6, RED_COPPER, top_h=2)
    for y in range(7, 23):
        arch = int(round(5.0 * math.sin(((y - 7) / 16.0) * math.pi)))
        xL = max(19, 25 - arch)
        xR = min(55, 50 + arch)
        for x in range(xL, xR + 1):
            if y == 7 or x in (xL, xR):
                c.set(x, y, COAL_R[0])
            else:
                hv = hash2d(x // 2, y // 2, 91) % 6
                idx = 4 if (hv == 0 and y < 16) else (3 if hv in (1, 2) else (2 if hv == 3 else 1))
                c.set(x, y, COAL_R[idx])

    # 2. Riveted Prussian-Iron & Crimson Tender Side Body (x=6..57, y=23..36)
    for y in range(23, 36):
        for x in range(6, 58):
            if x in (6, 57) or y in (23, 35):
                c.set(x, y, PRUSSIAN[0])
            elif y == 24 or y == 33:
                c.set(x, y, SILVER[5])
            elif 26 <= y <= 31 and 10 <= x <= 53 and x not in (24, 39):
                c.set(x, y, CRIMSON_E[4 if y < 29 else 2])
            else:
                rivet = (x % 4 == 0)
                c.set(x, y, STEEL[5] if rivet else PRUSSIAN[2])

    c.fill_rect(2, 33, 5, 4, PRUSSIAN[2])
    c.fill_rect(57, 33, 5, 4, PRUSSIAN[2])
    c.hline(8, 55, 36, PRUSSIAN[1])
    for wcx in (15, 25, 39, 49):
        draw_spoked_wheel(c, wcx, 39, 4, STEEL, PRUSSIAN, hub_ramp=SILVER)
    c.hline(12, 28, 39, STEEL[4])
    c.hline(36, 52, 39, STEEL[4])
    return c.im


def gen_prop_pullman_coach() -> Image.Image:
    """6x3 (96x48): True 3/4 Victorian crimson-and-ivory passenger railway carriage with clerestory roof deck."""
    c = Canvas(96, 48)
    draw_ground_shadow(c, 3, 42, 92, 46, taper=2)

    # 1. Wide 3/4 Lower Coach Roof Deck (y=11..21) + Raised 3/4 Clerestory Monitor Roof (y=4..13)
    for y in range(11, 22):
        inset = 2 if y == 11 else (1 if y == 12 else 0)
        for x in range(4 + inset, 92 - inset):
            if x in (4 + inset, 91 - inset) or y == 11:
                c.set(x, y, PRUSSIAN[0])
            elif y == 21:
                c.set(x, y, PRUSSIAN[0])  # crisp roof overhang shadow crease!
            elif y == 20:
                c.set(x, y, SILVER[5])    # silver drip gutter
            else:
                # Sunlit 3/4 Prussian roof top plane with transverse seam ribs every 14px
                rib = ((x - 8) % 14 == 0)
                c.set(x, y, PRUSSIAN[3 if rib else (6 if y <= 16 else 5)])
    # Raised 3/4 Clerestory Monitor Roof (x=12..84, y=4..13)
    for y in range(4, 14):
        inset = 1 if y == 4 else 0
        for x in range(12 + inset, 84 - inset):
            if x in (12 + inset, 83 - inset) or y in (4, 9, 13):
                c.set(x, y, PRUSSIAN[0])
            elif y < 9:
                c.set(x, y, CRIMSON_E[6 if y <= 6 else 5])  # bright 3/4 crimson monitor top plane!
            else:
                c.set(x, y, CRIMSON_E[2])                   # shaded vertical clerestory wall
    for vx in range(16, 80, 6):
        c.fill_rect(vx, 10, 4, 3, AETHER_MID)
        c.set(vx + 1, 10, AETHER_CORE)
    for lx in (26, 48, 70):
        draw_cylinder_v(c, lx - 2, 2, 5, 4, RED_COPPER, top_h=2)

    # 2. Vestibule End Platforms + Cool Portland-Ivory Window Fascia (y=22..30)
    c.fill_rect(5, 22, 86, 16, PRUSSIAN[0])
    c.hline(11, 84, 22, IVORY_R[3])  # under-eave cast shadow
    c.fill_rect(11, 23, 74, 7, IVORY_R[6])
    # 6 arched walnut-framed passenger windows with cool Aether carriage lighting
    for wx in range(14, 79, 11):
        c.fill_rect(wx, 23, 8, 6, WALNUT_W[2])
        c.fill_rect(wx + 1, 24, 6, 5, GLASS_R[3])
        c.fill_rect(wx + 2, 25, 2, 3, AETHER_MID)
        c.set(wx + 4, 24, AETHER_CORE)
    # Vestibule open ends with 3/4 walnut platform step & silver handrails
    for vx in (6, 85):
        c.fill_rect(vx, 22, 5, 14, WALNUT_W[2])
        c.fill_rect(vx + 1, 23, 3, 6, GLASS_R[3])
        c.vline(vx + (0 if vx < 50 else 4), 22, 38, SILVER[5])

    # 3. Rich Victorian Crimson Lower Waist with Silver Filigree Trim (y=30..37)
    c.hline(11, 84, 30, SILVER[5])
    for y in range(31, 37):
        for x in range(11, 85):
            panel = ((x - 12) % 12 in (0, 11)) or y == 36
            c.set(x, y, CRIMSON_E[2 if panel else (4 if y < 34 else 3)])
    c.hline(13, 82, 33, SILVER[4])

    c.fill_rect(1, 34, 4, 3, PRUSSIAN[2])
    c.fill_rect(91, 34, 4, 3, PRUSSIAN[2])
    c.hline(10, 85, 38, PRUSSIAN[1])
    for wcx in (17, 27, 69, 79):
        draw_spoked_wheel(c, wcx, 40, 4, STEEL, PRUSSIAN, hub_ramp=SILVER)
    c.hline(14, 30, 40, STEEL[4])
    c.hline(66, 82, 40, STEEL[4])
    return c.im


def gen_prop_steam_coupe_r() -> Image.Image:
    """4x2 (64x32): True 3/4 urban car-side standard matching steam-coupe-n (skylight hatch + brass hood spine)."""
    c = Canvas(64, 32)
    draw_ground_shadow(c, 5, 26, 59, 30, taper=2)

    # 1. Rear Vertical Copper/Brass Steam Boiler Trunk with 4px 3/4 Oval Top Cap (x=6..15, y=7..22)
    draw_cylinder_v(c, 6, 8, 10, 15, COPPER, top_h=4, rivets=True)
    c.hline(8, 13, 9, COPPER[6])
    c.hline(7, 14, 15, BRASS[5])
    draw_cylinder_v(c, 9, 3, 4, 6, BRASS, top_h=2)
    c.fill_rect(5, 2, 4, 2, STEAM[5])

    # 2. Enclosed Burgundy Coupe Cabin with Wide 8px 3/4 Roof Top Plane & Skylight Hatch (x=15..42, y=4..23)
    for y in range(4, 12):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        rx_end = 38 + max(0, (y - 5) // 2)
        for x in range(15 + inset, rx_end + 1):
            if y == 4 or x in (15 + inset, rx_end):
                c.set(x, y, CRIMSON[0])
            elif y == 11:
                c.set(x, y, IRON[0])      # Crisp 3/4 roof-eave overhang crease!
            else:
                c.set(x, y, CRIMSON[6 if y <= 7 else 5])
    # Brass-framed roof skylight hatch matching steam-coupe-n (x=21..32, y=6..9)!
    c.stroke_rect(21, 6, 11, 4, BRASS[4])
    c.fill_rect(22, 7, 9, 2, GLASS_R[4])
    c.hline(23, 28, 7, GLASS_R[6])
    # Brass drip-rail molding along roof eave
    c.hline(16, 39, 10, BRASS[5])

    # Wide 5px 3/4 Raked Front Windshield Glass Plane (x=37..44, y=6..14)
    for y in range(6, 15):
        wy = y - 6
        wx0 = 37 + wy // 2
        wx1 = wx0 + 3
        for wx in range(wx0, wx1 + 1):
            glint = (wx == wx0 + 1 and 1 <= wy <= 6)
            c.set(wx, y, GLASS_R[6 if glint else (4 if wx <= wx0 + 2 else 2)])
        c.set(wx1 + 1, y, IRON[0])

    # Shaded Vertical Burgundy Cabin Side Body & Side Windows (x=15..41, y=12..22)
    c.fill_rect(15, 12, 26, 11, IRON[0])
    for y in range(12, 22):
        for x in range(16, 40):
            c.set(x, y, CRIMSON[3 if y < 18 else 2])
    # Rear quarter window + front driver window
    c.fill_rect(18, 13, 6, 5, IRON[0])
    c.fill_rect(19, 14, 4, 3, GLASS_R[3])
    c.set(20, 14, GLASS_R[6])
    c.fill_rect(26, 13, 11, 5, IRON[0])
    c.fill_rect(27, 14, 9, 3, GLASS_R[2])
    draw_line(c, 28, 16, 31, 14, GLASS_R[6])
    c.hline(27, 29, 19, BRASS[5])  # brass door handle

    # 3. 3/4 Burgundy & Brass Hood Top Plane (y=12..16) + Shaded Louvered Side (y=17..22)
    for y in range(12, 17):
        for x in range(41, 56):
            if y == 12 or x == 55:
                c.set(x, y, CRIMSON[0])
            elif y == 14:
                c.set(x, y, BRASS[5])    # center brass hood spine matching steam-coupe-n!
            else:
                c.set(x, y, CRIMSON[5 if y <= 14 else 4])
    c.hline(41, 55, 17, IRON[0])         # crisp 3/4 hood shoulder crease!
    for y in range(18, 23):
        for x in range(41, 56):
            c.set(x, y, CRIMSON[2 if y < 21 else 1])
    for lx in range(43, 53, 2):
        c.vline(lx, 19, 21, BRASS[3])
    # 3/4 Brass radiator nose + twin Acetylene headlamps (far & near)
    draw_cylinder_v(c, 54, 12, 5, 11, BRASS, top_h=3)
    c.fill_rect(57, 12, 2, 2, GLOW_MID)   # far-side headlamp peeking in 3/4
    c.fill_rect(58, 15, 3, 4, GLOW_CORE)  # near-side headlamp
    c.stroke_rect(57, 14, 4, 5, BRASS[2])

    # Sweeping brass/iron running board & fenders + spoked wheels
    c.hline(11, 56, 23, IRON[0])
    c.hline(12, 55, 22, BRASS[4])
    draw_spoked_wheel(c, 18, 24, 5, IRON, BRASS)
    draw_spoked_wheel(c, 48, 24, 5, IRON, BRASS)
    return c.im


def gen_prop_steam_coupe_n() -> Image.Image:
    """2x3 (32x48): Urban car-nose standard. Parked front/nose 3/4 view of steam coupe."""
    c = Canvas(32, 48)
    draw_ground_shadow(c, 5, 42, 28, 46, taper=2)
    # Right-side 3/4 ground shadow strip (matching mc-c-campus-school-bus reference!)
    c.fill_rect(26, 14, 2, 30, SHADOW_CORE)

    # 1. Rear Copper Steam Boiler & Brass Flue peeking at north (x=9..22, y=3..10)
    draw_cylinder_h(c, 9, 4, 14, 7, COPPER)
    draw_cylinder_v(c, 14, 1, 4, 5, BRASS, top_h=2)

    # 2. Wide 3/4 Burgundy Roof Top Plane (x=6..25, y=9..23)
    c.fill_rect(6, 9, 20, 15, CRIMSON[0])
    for y in range(10, 23):
        for x in range(7, 25):
            c.set(x, y, CRIMSON[5 if x < 18 else 4])
    # Roof skylight hatch
    c.stroke_rect(11, 13, 10, 6, BRASS[3])
    c.fill_rect(12, 14, 8, 4, GLASS_R[3])

    # 3. Angled Front Windshield with Diagonal Reflections (x=6..25, y=23..30)
    c.fill_rect(6, 23, 20, 8, IRON[0])
    for y in range(24, 30):
        for x in range(7, 25):
            diag = (x + y) % 7
            c.set(x, y, GLASS_R[6 if diag in (0, 1) else (4 if diag == 2 else 2)])
    c.vline(15, 24, 29, BRASS[3])  # center brass split-windshield bar

    # 4. 3/4 Hood Top Plane + Brass Radiator Grille + Twin Headlamps + Front Tires (y=30..45)
    c.fill_rect(6, 30, 20, 7, CRIMSON[0])
    c.fill_rect(7, 31, 18, 5, CRIMSON[4])
    c.vline(15, 30, 36, BRASS[5])
    c.vline(16, 30, 36, BRASS[3])
    # Front flared fenders & tires
    c.fill_rect(4, 34, 4, 11, IRON[0])
    c.fill_rect(5, 35, 2, 9, IRON[2])
    c.fill_rect(24, 34, 4, 11, IRON[0])
    c.fill_rect(25, 35, 2, 9, IRON[1])
    # Brass radiator grille in center (x=10..21, y=36..42)
    c.fill_rect(10, 36, 12, 7, BRASS[4])
    for gx in range(12, 20, 2):
        c.vline(gx, 37, 41, IRON[1])
    # Twin round brass headlamps
    for hx in (6, 22):
        c.fill_rect(hx, 36, 4, 4, BRASS[3])
        c.fill_rect(hx + 1, 37, 2, 2, GLOW_CORE)
    # Brass front bumper
    c.hline(5, 26, 42, BRASS[5])
    c.hline(5, 26, 43, IRON[0])
    return c.im


def gen_prop_steam_lorry_r() -> Image.Image:
    """5x2 (80x32): True 3/4 urban truck-side standard matching steam-lorry-n (canopy top + verdigris cab roof + boiler top)."""
    c = Canvas(80, 32)
    draw_ground_shadow(c, 4, 26, 76, 30, taper=2)

    # 1. Rear Cargo Bed: Stacked Oak Crates + Ribbed Olive-Canvas Canopy with Crisp 3/4 Top Plane (x=4..48, y=3..24)
    draw_box_34(c, 5, 8, 7, 10, 3, OAK, MAHOGANY, seed=111)
    c.hline(6, 10, 11, IRON[0])
    draw_box_34(c, 11, 5, 9, 13, 4, OAK, OAK, seed=112)
    c.hline(12, 18, 9, IRON[0])
    # Ribbed olive-canvas tarp canopy: bright 7px 3/4 top plane (y=3..9) + crisp ridge seam (y=10) + shaded side (y=11..17)
    for y in range(3, 18):
        inset = 2 if y == 3 else (1 if y == 4 else 0)
        for x in range(19 + inset, 48 - inset):
            if x in (19 + inset, 47 - inset) or y == 3:
                c.set(x, y, MOSS_R[0])
            elif y == 10:
                c.set(x, y, MOSS_R[1])  # crisp 3/4 canopy ridge crease!
            elif (x - 20) % 7 == 0:
                c.set(x, y, OAK[5 if y < 10 else 2])
            else:
                c.set(x, y, MOSS_R[6 if y <= 6 else (5 if y < 10 else (3 if y < 14 else 2))])
    draw_line(c, 22, 16, 33, 11, BRASS[4])
    draw_line(c, 33, 11, 45, 16, BRASS[4])
    # Oak stake flatbed sideboards (x=4..48, y=17..23)
    draw_box_34(c, 4, 17, 45, 7, 2, OAK, MAHOGANY, seed=113)
    c.hline(5, 47, 19, IRON[0])
    for sx in range(8, 46, 8):
        c.vline(sx, 18, 22, IRON[3])
    c.fill_rect(4, 21, 2, 3, CRIMSON[4])  # tail lamp

    # 2. Riveted Verdigris Iron Cab with Bold 8px 3/4 Roof Top Plane & Raked Windshield (x=48..65, y=3..24)
    for y in range(3, 11):
        inset = 1 if y in (3, 4) else 0
        rx_end = 61 + max(0, (y - 4) // 2)
        for x in range(48 + inset, rx_end + 1):
            if y == 3 or x in (48 + inset, rx_end):
                c.set(x, y, PATINA[0])
            elif y == 10:
                c.set(x, y, IRON[0])    # crisp 3/4 cab roof overhang crease!
            else:
                c.set(x, y, PATINA[6 if y <= 6 else 5])
    c.hline(50, 60, 5, PATINA[6])
    c.hline(50, 60, 7, PATINA[4])
    # Brass roof hatch on cab top
    c.fill_rect(52, 5, 5, 3, BRASS[4])
    c.hline(53, 55, 6, BRASS[6])

    # Wide 4px 3/4 Raked Front Windshield (x=60..66, y=5..14)
    for y in range(5, 15):
        wy = y - 5
        wx0 = 60 + wy // 2
        wx1 = wx0 + 3
        for wx in range(wx0, wx1 + 1):
            glint = (wx == wx0 + 1 and 1 <= wy <= 6)
            c.set(wx, y, GLASS_R[6 if glint else (4 if wx <= wx0 + 2 else 2)])
        c.set(wx1 + 1, y, IRON[0])

    # Shaded Verdigris Cab Door & Side Window (x=48..64, y=11..23)
    c.fill_rect(48, 11, 16, 13, IRON[0])
    for y in range(11, 23):
        for x in range(49, 63):
            c.set(x, y, PATINA[3 if y < 18 else 2])
    c.fill_rect(50, 12, 9, 5, IRON[0])
    c.fill_rect(51, 13, 7, 3, GLASS_R[2])
    draw_line(c, 52, 15, 55, 13, GLASS_R[6])
    c.hline(50, 53, 18, BRASS[5])       # brass door handle
    c.fill_rect(61, 12, 2, 3, BRASS[4]) # side mirror matching steam-lorry-n!

    # 3. Forward Vertical Steam Boiler Nose with 4px 3/4 Oval Top Cap & Tall Brass Chimney (x=64..76, y=1..24)
    draw_cylinder_v(c, 64, 9, 12, 15, IRON, top_h=4, rivets=True)
    c.hline(66, 73, 10, STEEL[5])
    c.hline(65, 74, 14, BRASS[5])
    c.hline(65, 74, 19, BRASS[4])
    draw_cylinder_v(c, 68, 1, 4, 9, BRASS, top_h=2)
    c.fill_rect(64, 1, 4, 2, STEAM[5])
    # Front twin brass headlamps (far & near)
    c.fill_rect(74, 11, 2, 2, GLOW_MID)
    c.fill_rect(75, 15, 3, 4, GLOW_CORE)
    c.stroke_rect(74, 14, 4, 5, BRASS[2])

    # Chassis & heavy spoked truck wheels
    c.hline(8, 74, 24, IRON[0])
    draw_spoked_wheel(c, 20, 24, 5, IRON, STEEL)
    draw_spoked_wheel(c, 61, 24, 5, IRON, BRASS)
    return c.im


def gen_prop_steam_lorry_n() -> Image.Image:
    """2x3 (32x48): Urban truck-nose standard. Parked front/nose 3/4 view of 1-ton steam lorry."""
    c = Canvas(32, 48)
    draw_ground_shadow(c, 4, 42, 28, 46, taper=2)
    c.fill_rect(27, 10, 2, 34, SHADOW_CORE)

    # 1. High Ribbed Olive-Canvas Cargo Canopy Top Plane (x=4..26, y=3..20)
    c.fill_rect(4, 3, 23, 18, MOSS_R[0])
    for y in range(4, 20):
        rib = (y % 5 == 0)
        for x in range(5, 26):
            if rib:
                c.set(x, y, OAK[5 if x < 18 else 3])
            else:
                c.set(x, y, MOSS_R[6 if x < 17 else 4])

    # 2. Verdigris Iron Cab Roof Top Plane (x=5..25, y=20..27) + Side Mirrors
    c.fill_rect(5, 20, 21, 7, PATINA[0])
    c.fill_rect(6, 21, 19, 5, PATINA[5])
    c.hline(8, 22, 23, PATINA[6])
    c.fill_rect(2, 28, 3, 4, BRASS[4])
    c.fill_rect(26, 28, 3, 4, BRASS[3])

    # 3. Wide Front Glass Windshield (x=5..25, y=27..33)
    c.fill_rect(5, 27, 21, 7, IRON[0])
    for y in range(28, 33):
        for x in range(6, 25):
            diag = (x + y) % 6
            c.set(x, y, GLASS_R[6 if diag == 0 else (4 if diag == 1 else 2)])

    # 4. Forward Cylindrical Steam Boiler Nose, Brass Chimney & Headlamps (y=29..45)
    draw_cylinder_v(c, 13, 25, 5, 8, BRASS, top_h=2)  # brass chimney rising in front of glass
    draw_cylinder_v(c, 9, 32, 13, 11, IRON, top_h=3, rivets=True)
    c.hline(10, 20, 36, BRASS[5])
    c.hline(10, 20, 40, BRASS[4])
    # Front tires + brass headlamps + heavy steel bumper
    c.fill_rect(4, 35, 4, 10, IRON[0])
    c.fill_rect(23, 35, 4, 10, IRON[0])
    for hx in (5, 22):
        c.fill_rect(hx, 36, 4, 4, BRASS[3])
        c.fill_rect(hx + 1, 37, 2, 2, GLOW_CORE)
    c.hline(4, 26, 42, STEEL[4])
    c.hline(4, 26, 43, IRON[0])
    return c.im


def gen_prop_canal_steam_barge() -> Image.Image:
    """6x3 (96x48): Iron-hulled canal cargo steamboat with copper/iron funnel & mahogany/navy crates."""
    c = Canvas(96, 48)
    draw_ellipse_shadow(c, 48.0, 42.5, 44.0, 3.5)

    # 1. Broad-Beam 3/4 Riveted Iron Barge Hull (x=4..92, y=15..42)
    for y in range(15, 42):
        if y <= 29:
            dy = abs(y - 22.0) / 7.5
            xL = int(5 + dy * 4)
            xR = int(91 - dy * 15)
        else:
            dy = (y - 29) / 12.0
            xL = int(5 + dy * 6)
            xR = int(91 - dy * 13)
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (15, 41):
                c.set(x, y, PRUSSIAN[0])
            elif y <= 28:
                if y in (16, 28) or x < xL + 3 or x > xR - 4:
                    c.set(x, y, STEEL[4 if y == 16 else 3])
                else:
                    c.set(x, y, WALNUT_W[2 if (x + y) % 4 == 0 else 3])
            elif y == 29:
                c.set(x, y, RED_COPPER[4])  # reddish-copper gunwale rub-rail
            elif y >= 37:
                c.set(x, y, GLASS_R[5] if (y == 40 and x % 5 < 3) else BRICK[3])
            else:
                rivet = (x % 5 == 0 and y == 32)
                c.set(x, y, STEEL[5] if rivet else PRUSSIAN[3 if y < 34 else 2])

    # Rope/leather bow fender on right nose
    for fy in range(24, 33):
        c.fill_rect(88 - abs(fy - 28), fy, 3, 2, TEAK_W[4])

    # 2. Aft Mahogany Wheelhouse + Tall Crimson-Banded Iron/Copper Steam Funnel (x=9..33, y=2..28)
    draw_box_34(c, 9, 10, 17, 17, 5, RED_COPPER, WALNUT_W, seed=121)
    c.fill_rect(12, 16, 5, 5, GLASS_R[4])
    c.fill_rect(19, 16, 5, 5, GLASS_R[5])
    c.set(20, 17, AETHER_CORE)
    # Tall iron-and-copper steamboat funnel with crimson company band
    draw_cylinder_v(c, 26, 3, 7, 22, RED_COPPER, top_h=2, rivets=True)
    c.fill_rect(26, 3, 7, 4, PRUSSIAN[1])
    c.fill_rect(27, 8, 5, 4, CRIMSON_E[4])
    c.hline(26, 32, 3, PRUSSIAN[0])
    c.fill_rect(19, 1, 7, 3, STEAM[5])
    c.fill_rect(13, 2, 6, 2, STEAM[4])

    # 3. 3/4 Stacked Mahogany/Teak Cargo Crates, Navy Tarp & Silver-Hooped Barrel in Center Hold
    draw_box_34(c, 35, 11, 14, 15, 5, TEAK_W, WALNUT_W, seed=122)
    draw_line(c, 37, 17, 47, 24, WALNUT_W[2])
    draw_box_34(c, 50, 13, 13, 13, 4, NAVY_CLOTH, TEAK_W, seed=123)
    draw_cylinder_v(c, 64, 15, 8, 11, WALNUT_W, top_h=3)
    c.hline(65, 70, 19, SILVER[5])
    c.hline(65, 70, 23, SILVER[5])
    return c.im


# ---------------------------------------------------------------------------
# GROUP 3: Street Infrastructure, Market Stalls & Industrial Props (20)
# ---------------------------------------------------------------------------
def gen_prop_railway_track_h() -> Image.Image:
    """4x2 (64x32): Steel rails on timber sleepers & crushed ballast (horizontally tileable)."""
    c = Canvas(64, 32)
    for y in range(4, 28):
        jag = (hash2d(y, 13, 131) % 2)
        if (y == 4 and jag == 0) or (y == 27 and jag == 0):
            continue
        for x in range(64):
            if y in (4, 5, 26, 27):
                c.set(x, y, COBBLE[0 if y in (4, 27) else 2])
            else:
                hv = hash2d(x, y, 132) % 6
                c.set(x, y, COBBLE[3 + (1 if hv == 0 else (-1 if hv in (4, 5) else 0))])

    for sx in range(1, 64, 8):
        c.fill_rect(sx, 6, 5, 20, WALNUT_W[0])
        c.fill_rect(sx + 1, 7, 3, 17, WALNUT_W[4])
        c.vline(sx + 3, 7, 23, WALNUT_W[2])
        c.hline(sx + 1, sx + 3, 24, WALNUT_W[1])

    for ry in (9, 19):
        for sx in range(1, 64, 8):
            c.fill_rect(sx, ry - 1, 5, 6, PRUSSIAN[1])
            c.set(sx + 2, ry - 1, SILVER[4])
        c.hline(0, 63, ry, PRUSSIAN[0])
        c.hline(0, 63, ry + 1, STEEL[6])
        c.hline(0, 63, ry + 2, STEEL[4])
        c.hline(0, 63, ry + 3, PRUSSIAN[0])
    return c.im


def gen_prop_railway_buffer() -> Image.Image:
    """2x2 (32x32): Heavy iron & mahogany track buffer stop."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 2, 26, 29, 30, taper=2)

    c.fill_rect(0, 11, 24, 16, COBBLE[2])
    for sx in (2, 10, 18):
        c.fill_rect(sx, 12, 4, 14, WALNUT_W[3])
    for ry in (14, 22):
        c.hline(0, 22, ry, STEEL[6])
        c.hline(0, 22, ry + 1, PRUSSIAN[0])

    draw_line(c, 11, 9, 27, 25, PRUSSIAN[0], 3)
    draw_line(c, 11, 10, 26, 25, STEEL[4], 2)
    draw_line(c, 11, 24, 26, 24, PRUSSIAN[0], 3)
    draw_cylinder_v(c, 9, 7, 5, 20, STEEL, top_h=2, rivets=True)

    # Heavy transverse walnut & crimson warning buffer beam + twin sprung steel buffers
    draw_box_34(c, 6, 8, 6, 18, 4, CRIMSON_E, WALNUT_W, seed=141)
    for by in (12, 20):
        draw_cylinder_h(c, 2, by, 6, 4, SILVER)
        c.vline(2, by - 1, by + 4, PRUSSIAN[0])

    # Red stop lantern on top
    c.fill_rect(10, 3, 4, 4, CRIMSON_E[4])
    c.set(11, 4, CRIMSON_E[6])
    c.stroke_rect(9, 2, 6, 5, PRUSSIAN[0])
    return c.im


def gen_prop_overhead_pipe_arch() -> Image.Image:
    """4x3 (64x48): Elevated insulated verdigris/copper steam pipe bridge."""
    c = Canvas(64, 48)
    draw_ground_shadow(c, 2, 42, 16, 46, taper=2)
    draw_ground_shadow(c, 47, 42, 61, 46, taper=2)

    for px in (4, 49):
        draw_stone_plinth(c, px - 1, 38, 13, 8, top_h=3, seed=151)
        for y in range(14, 39):
            c.set(px, y, PRUSSIAN[0])
            c.set(px + 1, y, STEEL[4])
            c.set(px + 9, y, STEEL[3])
            c.set(px + 10, y, PRUSSIAN[0])
            if (y - 14) % 6 == 0:
                c.hline(px + 1, px + 9, y, PRUSSIAN[1])
            else:
                dx = ((y - 14) % 6) + 1
                c.set(px + dx, y, PRUSSIAN[2])
                c.set(px + 9 - dx, y, PRUSSIAN[2])

    draw_box_34(c, 2, 13, 60, 5, 2, STEEL, PRUSSIAN, seed=152)
    draw_cylinder_h(c, 1, 4, 62, 6, RED_COPPER)
    draw_cylinder_h(c, 1, 9, 62, 5, VERDIGRIS)
    for fx in (14, 26, 38, 50):
        c.fill_rect(fx, 4, 5, 6, IVORY_R[5])
        c.hline(fx, fx + 4, 8, IVORY_R[3])
        c.vline(fx - 1, 3, 14, SILVER[5])
        c.vline(fx + 5, 3, 14, PRUSSIAN[0])

    draw_spoked_wheel(c, 32, 10, 4, CRIMSON_E, CRIMSON_E, hub_ramp=SILVER)
    c.fill_rect(30, 1, 5, 4, IVORY_R[6])
    c.stroke_rect(29, 0, 7, 5, PRUSSIAN[1])
    return c.im


def gen_prop_steam_pipe_run_h() -> Image.Image:
    """3x2 (48x32): Ground-mounted twin copper pipes with pressure wheel."""
    c = Canvas(48, 32)
    draw_ground_shadow(c, 2, 25, 45, 29, taper=2)

    # Stone & iron saddle cradles (x=6..13, x=34..41)
    for sx in (6, 34):
        draw_stone_plinth(c, sx, 20, 8, 8, top_h=2, seed=161)

    # Upper thick copper steam pipe (y=9..16) + lower brass condensate pipe (y=16..22)
    draw_cylinder_h(c, 1, 9, 46, 8, COPPER)
    draw_cylinder_h(c, 1, 16, 46, 6, BRASS)
    for fx in (9, 23, 37):
        c.vline(fx, 8, 22, IRON[0])
        c.vline(fx + 1, 8, 22, BRASS[5])
        c.vline(fx + 2, 8, 22, BRASS[2])

    # Upright brass manometer dial (y=1..8) + crimson cast-iron pressure handwheel (cx=24, cy=14)
    c.vline(24, 6, 10, BRASS[4])
    c.fill_rect(22, 2, 5, 5, CANVAS[6])
    c.stroke_rect(21, 1, 7, 6, BRASS[2])
    c.set(24, 4, CRIMSON[3])
    draw_spoked_wheel(c, 24, 14, 5, CRIMSON, CRIMSON)
    return c.im


def gen_prop_tesla_transformer() -> Image.Image:
    """3x4 (48x64): Fenced brass high-voltage coil & ceramic insulators."""
    c = Canvas(48, 64)
    draw_ground_shadow(c, 3, 57, 44, 62, taper=2)

    # 1. Concrete Equipment Pad + Rear Safety Fence (y=36..60)
    draw_stone_plinth(c, 4, 47, 40, 13, top_h=5, seed=171)
    c.hline(5, 42, 37, IRON[0])
    for fx in range(6, 43, 4):
        c.vline(fx, 36, 47, IRON[2])

    # 2. Heavy Steel Transformer Tank (x=10..37, y=33..51)
    draw_box_34(c, 10, 33, 28, 18, 5, STEEL, IRON, seed=172)
    for rx in range(13, 35, 3):
        c.vline(rx, 40, 48, STEEL[4])  # cooling radiator fins

    # 3. Twin Ribbed Cyan-Porcelain High-Voltage Insulator Bushings (x=11..16, x=31..36, y=18..34)
    for ix in (11, 31):
        for iy in range(19, 34):
            shed = (iy % 3 != 2)
            w_i = 6 if shed else 4
            ox = ix if shed else ix + 1
            for xx in range(ox, ox + w_i):
                if xx in (ox, ox + w_i - 1):
                    c.set(xx, iy, GLASS_R[0])
                else:
                    c.set(xx, iy, GLASS_R[6 if xx < ox + 3 else 4])
        c.hline(ix + 1, ix + 4, 18, BRASS[5])

    # 4. Central Wound Copper/Brass Spiral Tesla Solenoid + 3/4 Brass Toroid Crown (y=5..34)
    for y in range(13, 34):
        winding = (y % 2 == 0)
        c.set(19, y, COPPER[0])
        c.set(28, y, COPPER[0])
        for x in range(20, 28):
            if winding:
                c.set(x, y, BRASS[6 if x < 24 else 4])
            else:
                c.set(x, y, COPPER[4 if x < 24 else 2])

    # 3/4 Brass Toroid Ring at top (x=13..34, y=5..13)
    for y in range(5, 14):
        for x in range(13, 35):
            d = ((x - 23.5) / 10.5) ** 2 + ((y - 9.0) / 4.2) ** 2
            if 0.18 <= d <= 1.0:
                if d > 0.82 or d < 0.28:
                    c.set(x, y, BRASS[0])
                else:
                    c.set(x, y, BRASS[6 if (y < 9 and x < 26) else 4])

    # Crisp Cyan-White Electric Corona Arcs jumping from toroid to insulator tips!
    draw_line(c, 15, 10, 12, 14, GLASS_R[6])
    draw_line(c, 12, 14, 13, 18, STEAM[6])
    draw_line(c, 32, 10, 35, 14, GLASS_R[6])
    draw_line(c, 35, 14, 33, 18, STEAM[6])
    c.set(24, 2, STEAM[6])
    c.set(23, 3, GLASS_R[5])
    c.set(25, 4, GLASS_R[6])

    # 5. Front Wrought-Iron Hazard Fence & Brass Lightning Warning Sign (y=46..60)
    c.hline(4, 43, 49, IRON[0])
    c.hline(4, 43, 58, IRON[0])
    for fx in (4, 10, 16, 22, 26, 32, 38, 43):
        c.vline(fx, 47, 59, IRON[0 if fx in (4, 43) else 3])
        c.set(fx, 46, BRASS[5])
    c.fill_rect(20, 50, 8, 6, BRASS[4])
    c.stroke_rect(20, 50, 8, 6, IRON[0])
    c.set(24, 52, CRIMSON[4])
    c.set(23, 53, CRIMSON[4])
    return c.im


def gen_prop_water_tower_rivet() -> Image.Image:
    """3x5 (48x80): Elevated riveted iron water tank on steel trestle."""
    c = Canvas(48, 80)
    draw_ground_shadow(c, 5, 73, 42, 78, taper=3)

    # 1. Steel Trestle Legs, X-Bracing, Frost-Pipe & Ladder (y=42..76)
    draw_cylinder_v(c, 21, 42, 6, 33, COPPER, top_h=2, rivets=True)  # central standpipe
    for y in range(42, 75):
        t = (y - 42) / 33.0
        xL = int(12 - t * 5)
        xR = int(35 + t * 5)
        # Rear legs
        c.set(xL + 4, y, IRON[1])
        c.set(xR - 4, y, IRON[1])
        # Front battered steel legs
        c.fill_rect(xL, y, 3, 1, STEEL[4])
        c.set(xL, y, IRON[0])
        c.fill_rect(xR - 2, y, 3, 1, STEEL[3])
        c.set(xR, y, IRON[0])
        if (y - 42) % 10 == 0:
            c.hline(xL, xR, y, IRON[0])
        else:
            rel = ((y - 42) % 10) / 10.0
            bx1 = int(xL + 2 + rel * (xR - xL - 4))
            bx2 = int(xR - 2 - rel * (xR - xL - 4))
            c.set(bx1, y, IRON[2])
            c.set(bx2, y, IRON[2])
    # Stone pier footings + iron access ladder up right side
    draw_stone_plinth(c, 5, 72, 8, 5, top_h=2, seed=181)
    draw_stone_plinth(c, 35, 72, 8, 5, top_h=2, seed=182)
    for ly in range(20, 72, 3):
        c.hline(39, 42, ly, IRON[2])
    c.vline(39, 19, 72, IRON[0])
    c.vline(42, 19, 72, IRON[0])

    # 2. Catwalk Ring + Cylindrical Riveted Iron Tank (x=7..40, y=17..44)
    c.fill_rect(5, 41, 38, 4, IRON[0])
    c.hline(6, 41, 42, STEEL[5])
    c.hline(6, 41, 38, BRASS[4])  # catwalk handrail
    draw_cylinder_v(c, 8, 18, 32, 24, STEEL, top_h=3, rivets=True)
    # Horizontal iron hoop bands & brass water-level gauge board
    for hy in (24, 30, 36):
        c.hline(9, 38, hy, IRON[1])
    c.fill_rect(22, 21, 4, 16, CANVAS[5])
    c.stroke_rect(21, 20, 6, 18, MAHOGANY[1])
    c.fill_rect(23, 27, 2, 3, CRIMSON[4])  # red water-level indicator

    # 3. 3/4 Conical Riveted Roof & Brass Finial (y=2..19)
    for y in range(5, 19):
        hw = int(1 + (y - 5) * 1.28)
        xL, xR = 24 - hw, 24 + hw
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 18:
                c.set(x, y, IRON[0])
            else:
                c.set(x, y, PATINA[5 if x < 24 else 3])
    c.vline(24, 1, 5, BRASS[5])
    c.set(24, 1, BRASS[6])
    return c.im


def gen_prop_gaslight_double() -> Image.Image:
    """1x3 (16x48): Ornate Victorian twin warm-amber gas streetlamp."""
    c = Canvas(16, 48)
    draw_ground_shadow(c, 3, 44, 12, 46, taper=1)

    # Fluted octagonal cast-iron plinth (y=36..45)
    draw_cylinder_v(c, 4, 38, 8, 7, IRON, top_h=2)
    draw_cylinder_v(c, 5, 33, 6, 6, IRON, top_h=2)
    # Slender post + brass collar + lamplighter ladder rest bar
    for y in range(13, 34):
        c.set(7, y, STEEL[4])
        c.set(8, y, IRON[0])
    c.hline(6, 9, 24, BRASS[4])
    c.hline(4, 11, 19, IRON[0])
    c.set(4, 19, BRASS[5])
    c.set(11, 19, BRASS[5])
    # Ornate wrought-iron S-scroll twin arms (x=2..13, y=11..16)
    draw_line(c, 3, 12, 7, 15, IRON[0])
    draw_line(c, 12, 12, 8, 15, IRON[0])
    c.set(5, 12, BRASS[4])
    c.set(10, 12, BRASS[4])
    # Twin glowing hexagonal copper & glass lanterns + central finial
    draw_gas_lantern_head(c, 3, 4, small=True)
    draw_gas_lantern_head(c, 12, 4, small=True)
    c.vline(7, 8, 13, BRASS[4])
    c.set(7, 7, BRASS[6])
    return c.im


def gen_prop_gaslight_single() -> Image.Image:
    """1x3 (16x48): Single cast-iron gas streetlamp."""
    c = Canvas(16, 48)
    draw_ground_shadow(c, 3, 44, 12, 46, taper=1)

    draw_cylinder_v(c, 4, 38, 8, 7, IRON, top_h=2)
    draw_cylinder_v(c, 5, 33, 6, 6, IRON, top_h=2)
    for y in range(13, 34):
        c.set(7, y, STEEL[4])
        c.set(8, y, IRON[0])
    c.hline(6, 9, 25, BRASS[4])
    c.hline(4, 11, 16, IRON[0])
    c.set(4, 16, BRASS[5])
    c.set(11, 16, BRASS[5])
    draw_gas_lantern_head(c, 8, 3, small=False)
    return c.im


def gen_prop_pillar_postbox() -> Image.Image:
    """1x2 (16x32): Crimson Victorian cast-iron pillar box & brass plate."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 2, 27, 13, 30, taper=1)

    # Black cast-iron base skirt (y=24..28)
    draw_cylinder_v(c, 3, 24, 10, 5, IRON, top_h=1)
    # Royal Crimson cylindrical body (x=3..12, y=8..25)
    draw_cylinder_v(c, 3, 8, 10, 17, CRIMSON, top_h=3)
    # Overhanging fluted domed cap + brass acorn finial (y=3..9)
    draw_cylinder_v(c, 2, 5, 12, 4, CRIMSON, top_h=2)
    c.hline(4, 11, 4, CRIMSON[5])
    c.fill_rect(7, 2, 2, 2, BRASS[5])
    # Brass-lipped letter aperture + white collection card + brass VR crown cipher
    c.hline(5, 10, 11, BRASS[4])
    c.hline(5, 10, 12, IRON[0])
    c.fill_rect(6, 14, 4, 3, CANVAS[6])
    c.stroke_rect(5, 14, 6, 4, IRON[1])
    c.fill_rect(6, 19, 4, 3, BRASS[5])
    return c.im


def gen_prop_newsstand_kiosk() -> Image.Image:
    """3x3 (48x48): Octagonal copper-roofed Victorian newspaper & ticket kiosk."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 4, 42, 43, 46, taper=3)

    # 1. Octagonal Mahogany & Brass Kiosk Body (x=7..40, y=20..44)
    draw_stone_plinth(c, 6, 40, 36, 5, top_h=2, seed=191)
    c.fill_rect(7, 20, 34, 21, MAHOGANY[0])
    # Angled side facets (x=8..13, x=34..39) + center service front (x=14..33)
    c.fill_rect(8, 21, 6, 19, MAHOGANY[4])
    c.fill_rect(34, 21, 6, 19, MAHOGANY[2])
    c.fill_rect(14, 21, 20, 19, MAHOGANY[3])
    # Open illuminated service window + brass ticket counterledge (x=15..32, y=22..33)
    c.fill_rect(15, 22, 18, 10, IRON[1])
    c.fill_rect(17, 23, 14, 6, GLOW_WARM)
    c.fill_rect(21, 24, 6, 4, GLOW_CORE)
    # Stacked newspapers on counter
    c.fill_rect(16, 29, 6, 3, CANVAS[6])
    c.fill_rect(25, 29, 6, 3, CANVAS[5])
    c.hline(13, 34, 32, BRASS[5])
    c.hline(13, 34, 33, BRASS[2])
    # Hanging broadsheets & posters on side panels + wainscot below
    c.fill_rect(9, 23, 4, 7, CANVAS[6])
    c.hline(9, 12, 24, CRIMSON[4])
    c.fill_rect(35, 23, 4, 7, CANVAS[5])
    c.hline(35, 38, 24, GLASS_R[3])
    for px in (16, 24, 30):
        c.stroke_rect(px, 35, 5, 5, BRASS[3])

    # 2. 3/4 Tiered Verdigris Copper Octagonal Pagoda Dome (x=3..44, y=2..21)
    for y in range(6, 21):
        t = (y - 6) / 14.0
        hw = int(4 + (t ** 0.82) * 17)
        xL, xR = 24 - hw, 24 + hw
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 20:
                c.set(x, y, PATINA[0])
            elif abs(x - 24) == hw // 2:
                c.set(x, y, BRASS[4 if x < 24 else 2])
            else:
                c.set(x, y, PATINA[5 if x < 22 else (4 if x < 28 else 2)])
    # Scalloped brass cornice valance + globe finial
    for x in range(5, 43, 3):
        c.set(x, 21, BRASS[4])
    draw_cylinder_v(c, 22, 2, 5, 5, BRASS, top_h=2)
    return c.im


def gen_prop_market_gear_stall() -> Image.Image:
    """3x3 (48x48): Striped awning street stall selling brass goggles & clockwork parts."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 3, 42, 44, 46, taper=2)

    # Corner iron/brass support poles
    for px in (5, 41):
        c.vline(px, 18, 43, IRON[0])
        c.vline(px + 1, 18, 43, BRASS[4])

    # 1. 3/4 Pitched Crimson-and-Cream Striped Canvas Awning (x=3..44, y=3..22)
    c.hline(5, 42, 3, BRASS[4])  # ridge bar
    for y in range(4, 20):
        inset = max(0, (12 - y) // 3)
        xL, xR = 3 + inset, 44 - inset
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y == 4:
                c.set(x, y, CRIMSON[0])
                continue
            stripe = ((x - 4) // 5) % 2
            shade = 5 if y < 12 else 4
            c.set(x, y, CRIMSON[shade] if stripe == 0 else CANVAS[shade + 1])
    # Scalloped front valance (y=20..23)
    for x in range(3, 45):
        stripe = ((x - 4) // 5) % 2
        drop = 23 if ((x % 5) in (1, 2, 3)) else 21
        for y in range(20, drop + 1):
            c.set(x, y, IRON[0] if y == drop else (CRIMSON[3] if stripe == 0 else CANVAS[4]))

    # 2. Display Counter with 3/4 Tabletop + Brass Goggles & Clockwork Gears (x=5..42, y=26..44)
    draw_box_34(c, 5, 26, 38, 18, 7, MAHOGANY, OAK, seed=201)
    # Green baize cloth runner on 3/4 counter top (x=8..39, y=27..32)
    c.fill_rect(8, 27, 32, 5, PATINA[2])
    # Merchandise 1: Two pairs of Brass Aviator Goggles with cyan glass lenses!
    for gx in (10, 18):
        c.fill_rect(gx, 28, 6, 3, BRASS[5])
        c.set(gx + 1, 29, GLASS_R[6])
        c.set(gx + 4, 29, GLASS_R[6])
    # Merchandise 2: Golden clockwork gears & pocket-watch stand on right
    draw_gear(c, 30, 29, 3, 1, BRASS, teeth=6)
    draw_gear(c, 36, 29, 3, 1, COPPER, teeth=6)
    # Wooden parts drawers on counter front + spare gear crate on right
    for dx in (8, 19, 30):
        c.stroke_rect(dx, 35, 9, 6, MAHOGANY[1])
        c.set(dx + 4, 37, BRASS[5])
    return c.im


def gen_prop_market_roast_stall() -> Image.Image:
    """3x3 (48x48): Steam-kettle roasted chestnut & hot pie vendor cart."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 4, 42, 43, 46, taper=2)

    # 1. Green-and-Gold Hood Canopy (x=6..35, y=4..16) + Tall Copper Chimney Stack (x=35..40)
    draw_box_34(c, 7, 5, 28, 9, 4, PATINA, PATINA, seed=211)
    c.hline(7, 34, 13, BRASS[5])
    for px in (9, 32):
        c.vline(px, 14, 23, BRASS[4])
    # Tall copper chimney puffing crisp white steam
    draw_cylinder_v(c, 35, 4, 5, 20, COPPER, top_h=2)
    c.fill_rect(39, 1, 5, 3, STEAM[6])
    c.fill_rect(42, 3, 4, 2, STEAM[4])

    # 2. Wheeled Pushcart Body + Glowing Firebox + Copper Kettle & Hot Pies (y=21..41)
    # Wooden push handles on left
    c.hline(2, 9, 27, OAK[4])
    c.hline(2, 9, 28, MAHOGANY[0])
    draw_box_34(c, 8, 22, 34, 16, 6, OAK, MAHOGANY, seed=212)
    # Left 3/4 counter: tray of golden meat pies/chestnuts + gleaming copper steam urn
    c.fill_rect(10, 23, 10, 4, IRON[2])
    for px, py in ((11, 24), (14, 24), (17, 24), (12, 25), (15, 25)):
        c.fill_rect(px, py, 2, 2, BRASS[5])
    draw_cylinder_v(c, 21, 17, 6, 9, COPPER, top_h=2)
    # Right side: Riveted Cast-Iron Roasting Drum & Glowing Coal Firebox Grate!
    draw_cylinder_h(c, 28, 19, 12, 8, IRON)
    c.fill_rect(30, 30, 9, 5, IRON[0])
    for fx in range(31, 38, 2):
        c.vline(fx, 31, 33, GLOW_WARM)
        c.set(fx, 32, GLOW_CORE)

    # Large spoked wooden & brass vendor cart wheel in foreground (cx=23, cy=38, r=6) + rear leg
    c.vline(11, 37, 43, IRON[0])
    c.vline(12, 37, 43, OAK[3])
    draw_spoked_wheel(c, 25, 38, 6, IRON, BRASS)
    return c.im


def gen_prop_automaton_sentinel() -> Image.Image:
    """2x3 (32x48): Brass clockwork steam-knight statue on stone plinth."""
    c = Canvas(32, 48)
    draw_ground_shadow(c, 3, 43, 28, 46, taper=2)

    # 1. Stepped Dressed-Limestone Pedestal with Brass Plaque (x=5..26, y=31..45)
    draw_stone_plinth(c, 4, 40, 24, 6, top_h=2, seed=221)
    draw_stone_plinth(c, 6, 31, 20, 10, top_h=3, seed=222)
    c.fill_rect(11, 36, 10, 3, BRASS[4])
    c.stroke_rect(10, 35, 12, 5, BRASS[0])

    # 2. Standing Brass & Steel Clockwork Sentinel (y=2..31)
    # Twin copper dorsal steam exhaust pipes behind shoulders
    draw_cylinder_v(c, 8, 4, 3, 9, COPPER, top_h=1)
    draw_cylinder_v(c, 19, 4, 3, 9, COPPER, top_h=1)
    # Armored steel & brass greaves / legs (y=23..31)
    draw_cylinder_v(c, 10, 23, 5, 9, BRASS, top_h=1)
    draw_cylinder_v(c, 16, 23, 5, 9, BRASS, top_h=1)
    # Riveted torso cuirass with glowing chest furnace & gear heart (x=9..21, y=12..23)
    draw_box_34(c, 9, 12, 13, 12, 3, BRASS, BRASS, seed=223)
    c.fill_rect(13, 15, 5, 5, IRON[0])
    c.fill_rect(14, 16, 3, 3, GLOW_WARM)
    c.set(15, 17, GLOW_CORE)
    # Broad domed pauldrons (shoulders)
    draw_cylinder_v(c, 5, 12, 5, 7, BRASS, top_h=2)
    draw_cylinder_v(c, 21, 12, 5, 7, BRASS, top_h=2)
    # Crested Visored Brass Helm with glowing cyan optic slit (x=11..19, y=4..12)
    draw_cylinder_v(c, 11, 5, 9, 8, BRASS, top_h=2)
    c.vline(15, 3, 6, CRIMSON[4])  # helm crest
    c.hline(12, 18, 9, IRON[0])
    c.hline(13, 17, 9, GLASS_R[6])
    # Left hand resting on a Toothed Brass Cog-Shield (x=4..11, y=19..28)
    draw_gear(c, 8, 23, 4, 2, STEEL, teeth=8)
    c.fill_rect(7, 22, 3, 3, BRASS[5])
    # Right gauntlet holding upright Steam-Halberd Polearm (x=24..28, y=1..32)
    c.vline(25, 2, 32, IRON[0])
    c.vline(24, 2, 32, STEEL[5])
    c.fill_rect(25, 5, 4, 6, STEEL[6])
    c.stroke_rect(25, 5, 4, 6, IRON[0])
    c.set(24, 1, BRASS[6])
    return c.im


def gen_prop_gear_fountain() -> Image.Image:
    """4x4 (64x64): Stone plaza fountain with rotating brass astrolabe/gear centerpiece."""
    c = Canvas(64, 64)
    draw_ellipse_shadow(c, 32.0, 48.0, 29.0, 12.5)

    # 1. Wide 3/4 Octagonal/Elliptical Stone Basin & Shimmering Cyan Water (x=4..59, y=26..60)
    cx, cy = 31.5, 43.5
    for y in range(26, 61):
        for x in range(4, 60):
            dx = (x - cx) / 27.5
            dy = (y - cy) / 15.5
            d = math.hypot(dx, dy)
            if d > 1.0:
                continue
            # Lower stone basin outer wall (south rim thickness)
            d_top = math.hypot(dx, (y - (cy - 3.0)) / 13.0)
            if d_top > 1.0:
                c.set(x, y, STONE[0 if d > 0.93 else (4 if x < 32 else 2)])
            elif d_top > 0.82:
                # 3/4 Stone coping rim top surface!
                c.set(x, y, STONE[0 if d_top > 0.95 else (6 if y < cy else 5)])
            elif d_top > 0.76:
                c.set(x, y, STONE[1])
            else:
                # Animated-look shimmering cyan water ripples!
                rip = int(d_top * 14.0) % 3
                c.set(x, y, GLASS_R[5 if rip == 0 else (4 if rip == 1 else 3)])

    # 2. Central Stone Pedestal + Interlocking Brass Astrolabe Rings & Gear Wheel (y=4..44)
    draw_cylinder_v(c, 26, 26, 12, 18, STONE, top_h=3)
    # White foam ring around pedestal base in water
    for fx in range(24, 40, 2):
        c.set(fx, 43, STEAM[6])
    # Outer brass armillary ring + inner vertical toothed cogwheel (cx=32, cy=16)
    for y in range(4, 29):
        for x in range(19, 45):
            d = math.hypot(x - 32, y - 16)
            if 10.2 <= d <= 12.2:
                c.set(x, y, BRASS[0 if d > 11.4 else (5 if x < 32 else 3)])
    # Tilted cross-band of astrolabe
    draw_line(c, 21, 20, 43, 12, BRASS[5], 2)
    draw_gear(c, 32, 16, 8, 4, BRASS, teeth=10)
    c.fill_rect(31, 2, 3, 3, BRASS[6])

    # 3. Four Arcing Water Jets splashing into basin!
    for jx0, jx1 in ((25, 15), (38, 48)):
        draw_line(c, jx0, 29, jx1, 38, GLASS_R[6], 1)
        draw_line(c, jx0, 30, jx1, 41, STEAM[6], 1)
        c.fill_rect(jx1 - 1, 40, 3, 2, STEAM[6])
    return c.im


def gen_prop_park_iron_bench() -> Image.Image:
    """2x2 (32x32): Dark wrought-iron & mahogany/rosewood slat Victorian park bench."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 3, 25, 28, 28, taper=1)

    # Rear/side dark wrought-iron legs & backrest standards
    for lx in (4, 15, 26):
        c.vline(lx, 7, 26, PRUSSIAN[0])
        c.vline(lx + 1, 8, 26, STEEL[4])
        c.set(lx, 6, SILVER[5])  # silver-steel finial knob

    # 3 Deep Mahogany / Rosewood Backrest Slats (x=5..26, y=8..16 — 0% yellow!)
    for sy in (8, 11, 14):
        c.hline(5, 26, sy, WALNUT_W[5])
        c.hline(5, 26, sy + 1, ROSEWOOD[3])
        c.hline(5, 26, sy + 2, WALNUT_W[0])

    # Deep 3/4 Horizontal Mahogany / Rosewood Seat Plane (x=3..28, y=17..22 — 6px visible top seat!)
    c.fill_rect(3, 17, 26, 6, WALNUT_W[0])
    c.hline(4, 27, 18, WALNUT_W[6])
    c.hline(4, 27, 19, ROSEWOOD[4])
    c.hline(4, 27, 20, WALNUT_W[4])
    c.hline(4, 27, 21, ROSEWOOD[1])

    # Ornate Scrolled Wrought-Iron Front Armrests & Curved Feet (x=3..6, x=25..28)
    for ax in (3, 25):
        c.fill_rect(ax, 13, 3, 2, PRUSSIAN[0])
        c.set(ax + 1, 13, STEEL[5])
        c.vline(ax + 1, 14, 26, PRUSSIAN[0])
        c.set(ax + 2, 25, SILVER[4])
    return c.im


def gen_prop_coal_ore_cart() -> Image.Image:
    """2x2 (32x32): Riveted iron mine/foundry cart brimming with coal."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 4, 26, 27, 29, taper=2)

    # 1. Heaped 3/4 Anthracite Coal Top Plane (x=5..26, y=5..14)
    for y in range(5, 15):
        arch = int(round(4.0 * math.sin(((y - 5) / 10.0) * math.pi)))
        xL, xR = max(5, 10 - arch), min(26, 21 + arch)
        for x in range(xL, xR + 1):
            if y == 5 or x in (xL, xR):
                c.set(x, y, COAL_R[0])
            else:
                hv = hash2d(x, y, 231) % 6
                c.set(x, y, COAL_R[4 if hv == 0 else (3 if hv in (1, 2) else 2)])

    # 2. Trapezoidal Riveted Iron Tub Body (x=4..27, y=12..24)
    for y in range(12, 24):
        taper = (y - 12) // 4
        xL, xR = 4 + taper, 27 - taper
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (12, 23):
                c.set(x, y, IRON[0])
            elif y == 13:
                c.set(x, y, BRASS[4])  # brass rim reinforcement
            elif x == 15 or x == 16:
                c.set(x, y, STEEL[4 if y % 2 == 0 else 2])  # center rivet strap
            else:
                c.set(x, y, STEEL[4 if x < 15 else 2])

    # Chassis & twin flanged cast-iron rail wheels
    c.hline(6, 25, 24, IRON[1])
    draw_spoked_wheel(c, 10, 26, 3, STEEL, BRASS)
    draw_spoked_wheel(c, 21, 26, 3, STEEL, BRASS)
    return c.im


def gen_prop_crate_barrel_cluster() -> Image.Image:
    """3x2 (48x32): Stenciled wooden cargo crates & brass-hooped barrels."""
    c = Canvas(48, 32)
    draw_ground_shadow(c, 2, 26, 45, 30, taper=2)

    # 1. Large Diagonal-Braced Shipping Crate at Back-Left (x=3..23, y=4..26, 7px 3/4 top lid!)
    draw_box_34(c, 3, 4, 21, 22, 7, OAK, OAK, seed=241)
    c.stroke_rect(5, 13, 17, 11, MAHOGANY[2])
    draw_line(c, 6, 14, 20, 22, OAK[5])
    # Iron corner plates + dark cargo stencil
    for cx_p, cy_p in ((3, 4), (22, 4), (3, 11), (22, 11), (3, 24), (22, 24)):
        c.fill_rect(cx_p, cy_p, 2, 2, IRON[2])
    c.hline(9, 15, 16, IRON[0])

    # 2. Upright Oak Barrel with Gleaming Brass Hoops on Right (x=31..44, y=7..27)
    draw_cylinder_v(c, 31, 7, 14, 20, MAHOGANY, top_h=5)
    # Recessed top wooden head inside chime
    c.fill_rect(33, 8, 10, 3, OAK[4])
    for hy in (12, 17, 23):
        c.hline(32, 43, hy, BRASS[5])
        c.set(42, hy, BRASS[2])

    # 3. Foreground Brass-Clasped Gear Box overlapping center (x=17..33, y=15..29)
    draw_box_34(c, 17, 15, 17, 14, 5, OAK, MAHOGANY, seed=242)
    c.fill_rect(21, 20, 2, 3, BRASS[5])
    c.fill_rect(28, 20, 2, 3, BRASS[5])
    return c.im


def gen_prop_steam_vent_grate() -> Image.Image:
    """2x2 (32x32): Street brass grate with crisp opaque white/grey steam plume."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 3, 27, 28, 29, taper=2)

    # 1. 3/4 Stone Curb Collar + Slotted Brass Street Grate (x=3..28, y=17..28)
    draw_box_34(c, 3, 17, 26, 11, 8, STONE, STONE, seed=251)
    c.fill_rect(6, 19, 20, 6, BRASS[4])
    c.stroke_rect(6, 19, 20, 6, BRASS[0])
    for sx in range(8, 24, 3):
        c.vline(sx, 20, 23, IRON[0])
        c.set(sx, 22, GLOW_WARM)  # subtle warm boiler glow beneath grate!

    # 2. Crisp Multi-Lobed 100% Opaque Pixel-Art Steam Plume (y=2..21, av=0!)
    puffs = [
        (15, 18, 5, 3),
        (13, 14, 6, 4),
        (18, 11, 6, 4),
        (12, 8, 5, 4),
        (17, 5, 5, 3),
    ]
    # Outline pass
    for px, py, rx, ry in puffs:
        for y in range(py - ry - 1, py + ry + 2):
            for x in range(px - rx - 1, px + rx + 2):
                d = ((x - px) / (rx + 0.8)) ** 2 + ((y - py) / (ry + 0.8)) ** 2
                if d <= 1.0:
                    c.set(x, y, STEAM[0])
    # Shaded opaque billow interior pass
    for px, py, rx, ry in puffs:
        for y in range(py - ry, py + ry + 1):
            for x in range(px - rx, px + rx + 1):
                d = ((x - px) / max(1.0, rx)) ** 2 + ((y - py) / max(1.0, ry)) ** 2
                if d <= 0.92:
                    lit = (x - px) * -0.4 + (y - py) * -0.7
                    idx = 6 if lit > 1.2 else (5 if lit > -0.3 else (4 if lit > -1.5 else 2))
                    c.set(x, y, STEAM[idx])
    return c.im


def gen_prop_iron_railing_h() -> Image.Image:
    """3x1 (48x16): Wrought-iron & stone bollard canal/park fence."""
    c = Canvas(48, 16)
    draw_ground_shadow(c, 0, 14, 47, 15, taper=0)

    # Low stone curb along full 48px span (y=12..14)
    c.fill_rect(0, 12, 48, 3, STONE[0])
    c.hline(0, 47, 12, STONE[5])
    c.hline(0, 47, 13, STONE[3])

    # Horizontal wrought-iron rails + spearhead vertical pickets
    c.hline(0, 47, 5, IRON[0])
    c.hline(0, 47, 6, STEEL[4])
    c.hline(0, 47, 10, IRON[0])
    for px in range(2, 47, 3):
        c.vline(px, 3, 12, IRON[0 if px % 6 == 2 else 2])
        c.set(px, 2, BRASS[5])

    # Dressed Stone Bollards with 3/4 Caps at x=2..7 and x=40..45 + brass center post
    for bx in (1, 40):
        draw_stone_plinth(c, bx, 2, 7, 13, top_h=3, seed=261)
        c.hline(bx + 1, bx + 5, 6, BRASS[4])
        c.fill_rect(bx + 2, 1, 3, 2, BRASS[5])
    draw_cylinder_v(c, 22, 2, 4, 12, IRON, top_h=2)
    c.fill_rect(23, 1, 2, 2, BRASS[5])
    return c.im


def gen_prop_brass_hydrant_meter() -> Image.Image:
    """1x2 (16x32): Brass pressure hydrant & street gauge."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 3, 27, 12, 29, taper=1)

    # Bolted iron sidewalk flange (y=24..28)
    draw_cylinder_v(c, 3, 24, 10, 5, IRON, top_h=2)
    # Cast-brass & copper ribbed hydrant body (x=4..11, y=11..25)
    draw_cylinder_v(c, 4, 11, 8, 14, BRASS, top_h=3, rivets=True)
    # Side hose nozzles (x=2..4, x=11..13, y=15..19)
    c.fill_rect(1, 15, 4, 4, COPPER[4])
    c.stroke_rect(1, 15, 4, 4, IRON[0])
    c.fill_rect(11, 15, 4, 4, COPPER[3])
    c.stroke_rect(11, 15, 4, 4, IRON[0])
    # Top round white-faced pressure manometer gauge (x=4..11, y=2..10)
    c.fill_rect(4, 3, 8, 7, BRASS[0])
    c.fill_rect(5, 4, 6, 5, CANVAS[6])
    c.set(7, 6, CRIMSON[4])
    c.set(8, 5, CRIMSON[4])
    c.hline(5, 10, 2, BRASS[5])
    return c.im


# ---------------------------------------------------------------------------
# GROUP 4: Soot-Tolerant Victorian Trees & Planters (6)
# ---------------------------------------------------------------------------
def draw_multi_lobed_canopy(
    c: Canvas,
    lobes: list[tuple[float, float, float, float, int]],
    ramp: list[RGBA],
    accent_hi: RGBA,
    seed: int = 301,
) -> None:
    """Multi-lobed urban tree canopy (5~9 lobes, 2~4px leaf-tuft silhouette, zero circular lollipops)."""
    inside: set[tuple[int, int]] = set()
    lobe_owner: dict[tuple[int, int], int] = {}

    # 1. Assign pixels to overlapping jagged leaf lobes (front lobes later in list override earlier)
    for li, (lx, ly, rx, ry, _bias) in enumerate(lobes):
        for y in range(max(1, int(ly - ry - 3)), min(c.h - 2, int(ly + ry + 4))):
            for x in range(max(1, int(lx - rx - 3)), min(c.w - 2, int(lx + rx + 4))):
                dx = (x - lx) / rx
                dy = (y - ly) / ry
                ang = math.atan2(dy, dx)
                # Deterministic 2~4px multi-tuft leaf silhouette modulation
                tuft = (
                    0.13 * math.sin(ang * 7.0 + li * 1.7)
                    + 0.08 * math.cos(ang * 11.0 + seed * 0.3)
                )
                d = math.hypot(dx, dy)
                if d <= 1.0 + tuft:
                    inside.add((x, y))
                    lobe_owner[(x, y)] = li

    # 2. Shade 2x2 leaf clusters per lobe + inter-lobe shadow creases + crisp dark outline
    for (x, y) in inside:
        is_outline = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            c.set(x, y, ramp[0])
            continue
        li = lobe_owner[(x, y)]
        lx, ly, rx, ry, bias = lobes[li]
        # Check if an overlapping upper-front lobe sits immediately above/left casting a lobe crease
        in_crease = False
        for oy in (-2, -1):
            for ox in (-1, 0, 1):
                nb = lobe_owner.get((x + ox, y + oy))
                if nb is not None and nb > li:
                    in_crease = True
                    break
            if in_crease:
                break
        if in_crease:
            c.set(x, y, ramp[1])
            continue

        # 2~3px leaf cluster cell lighting (directional top-left sun)
        ux = (x - lx) / rx
        uy = (y - ly) / ry
        cell_h = (hash2d(x // 2, y // 2, seed + li * 13) % 5) - 2
        sun = (-ux * 0.55 - uy * 0.72) * 2.4 + bias * 0.45 + cell_h * 0.32
        if sun > 1.55:
            c.set(x, y, accent_hi)
        elif sun > 0.85:
            c.set(x, y, ramp[6])
        elif sun > 0.15:
            c.set(x, y, ramp[5])
        elif sun > -0.55:
            c.set(x, y, ramp[4])
        elif sun > -1.25:
            c.set(x, y, ramp[2])
        else:
            c.set(x, y, ramp[1])


def gen_nat_london_plane_tree() -> Image.Image:
    """3x4 (48x64): Multi-lobed olive/moss boulevard tree in octagonal cast-iron sidewalk grate."""
    c = Canvas(48, 64)
    draw_ellipse_shadow(c, 24.0, 57.5, 16.5, 4.5)

    # 1. 3/4 Octagonal Cast-Iron Sidewalk Tree Grate (x=8..39, y=52..62)
    for y in range(52, 62):
        dy = abs(y - 56.5)
        cut = int(max(0, dy - 1.5) * 2)
        xL, xR = 8 + cut, 39 - cut
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (52, 61):
                c.set(x, y, IRON[0])
            elif (x - 24) % 3 == 0 or y == 57:
                c.set(x, y, STEEL[4])
            else:
                c.set(x, y, IRON[1])
    for bx, by in ((11, 54), (36, 54), (11, 59), (36, 59)):
        c.set(bx, by, BRASS[4])

    # 2. Mottled Peeling London Plane Trunk & Exposed Root Flare (x=19..28, y=36..57)
    for y in range(37, 58):
        flare = max(0, (y - 51) // 2)
        xL, xR = 20 - flare, 27 + flare
        for x in range(xL, xR + 1):
            if x in (xL, xR):
                c.set(x, y, MAHOGANY[0])
            else:
                # Signature London plane patchy pale cream/stone bark exfoliation!
                patch = hash2d(x // 2, y // 3, 311) % 5
                if patch == 0 and x < 26:
                    c.set(x, y, CANVAS[4])
                elif patch == 1:
                    c.set(x, y, STONE[4])
                else:
                    c.set(x, y, OAK[4 if x < 24 else 2])
    # V-branches peeking under lower lobes
    draw_line(c, 22, 40, 14, 33, MAHOGANY[2], 2)
    draw_line(c, 25, 40, 33, 34, MAHOGANY[1], 2)

    # 3. 8 Overlapping Multi-Lobed Olive/Moss Canopy Clusters (y=2..43)
    lobes = [
        (12.0, 31.0, 9.0, 7.5, -1),   # lower-left lobe
        (36.0, 32.0, 9.0, 7.5, -2),   # lower-right shaded lobe
        (24.0, 34.0, 9.5, 7.0, -1),   # lower-center lobe
        (11.5, 20.0, 9.5, 8.5, +1),   # mid-left sunlit lobe
        (35.5, 21.0, 9.5, 8.5, -1),   # mid-right lobe
        (24.0, 10.5, 10.0, 8.0, +1),  # top crown lobe
        (18.0, 23.0, 9.5, 8.0, +2),   # front-left sunlit boss
        (29.5, 24.5, 9.0, 7.5, 0),    # front-right boss
    ]
    draw_multi_lobed_canopy(c, lobes, MOSS_R, R("foliage", 6), seed=312)
    return c.im


def gen_nat_autumn_elm_tree() -> Image.Image:
    """3x4 (48x64): Warm russet/amber autumn boulevard tree in dressed stone curb."""
    c = Canvas(48, 64)
    draw_ellipse_shadow(c, 24.0, 58.0, 17.0, 4.5)

    # 1. Raised Dressed-Stone Curb Planter Ring + Soil & Fallen Autumn Leaves (x=9..38, y=52..61)
    draw_stone_plinth(c, 9, 52, 30, 9, top_h=3, seed=321)
    c.fill_rect(12, 53, 24, 3, R("soil", 2))
    for lx, ly in ((14, 54), (18, 53), (29, 54), (33, 53), (7, 59), (39, 58)):
        c.fill_rect(lx, ly, 2, 1, AUTUMN_R[5])

    # 2. Furrowed Dark Elm Trunk & Vase-Shaped Forking Boughs (y=35..56)
    for y in range(37, 56):
        flare = max(0, (y - 50) // 2)
        xL, xR = 20 - flare, 27 + flare
        for x in range(xL, xR + 1):
            if x in (xL, xR):
                c.set(x, y, MAHOGANY[0])
            else:
                furrow = (x % 2 == 0)
                c.set(x, y, MAHOGANY[4 if (x < 24 and not furrow) else 2])
    draw_line(c, 21, 39, 12, 30, MAHOGANY[1], 2)
    draw_line(c, 26, 39, 35, 31, MAHOGANY[1], 2)

    # 3. 8 Asymmetric Vase-Crown Russet/Amber Multi-Lobed Leaf Clusters
    lobes = [
        (11.0, 29.5, 8.5, 7.0, 0),
        (36.5, 30.5, 8.5, 7.0, -2),
        (23.5, 33.0, 9.0, 6.5, -1),
        (10.0, 18.0, 9.5, 8.0, +2),
        (37.0, 19.0, 9.5, 8.0, -1),
        (21.0, 10.0, 10.0, 7.5, +2),
        (30.0, 12.0, 9.0, 7.5, 0),
        (20.0, 22.0, 10.0, 8.0, +1),
    ]
    draw_multi_lobed_canopy(c, lobes, AUTUMN_R, R("terracotta_ornament", 11), seed=322)
    return c.im


def gen_nat_sidewalk_sapling() -> Image.Image:
    """2x3 (32x48): Urban sidewalk tree standard (2x3) in ornate wrought-iron tree-guard."""
    c = Canvas(32, 48)
    draw_ellipse_shadow(c, 16.0, 43.5, 10.5, 3.0)

    # 1. Small Sidewalk Curb Frame + Slender Trunk + Ornate Wrought-Iron Corset Guard (y=26..45)
    draw_stone_plinth(c, 7, 41, 18, 5, top_h=2, seed=331)
    for y in range(26, 43):
        c.set(14, y, MAHOGANY[0])
        c.set(15, y, OAK[4])
        c.set(16, y, OAK[2])
        c.set(17, y, MAHOGANY[0])

    # Flared Victorian wrought-iron tree-guard cage around trunk (x=9..22, y=29..42)
    c.hline(9, 22, 31, BRASS[4])
    c.hline(10, 21, 36, IRON[0])
    for gx in (9, 12, 15, 19, 22):
        c.vline(gx, 30, 42, IRON[0 if gx in (9, 22) else 3])
        c.set(gx, 29, BRASS[5])  # scrolled brass spear tips

    # 2. 6 Compact Multi-Lobed Leaf Clusters (x=3..28, y=2..28)
    lobes = [
        (9.5, 20.5, 6.5, 5.5, 0),
        (22.5, 21.0, 6.5, 5.5, -2),
        (16.0, 22.5, 6.5, 5.0, -1),
        (10.5, 12.5, 6.8, 6.0, +2),
        (21.5, 13.0, 6.8, 6.0, 0),
        (16.0, 8.5, 7.0, 6.0, +1),
    ]
    draw_multi_lobed_canopy(c, lobes, LEAF_R, R("foliage", 6), seed=332)
    return c.im


def gen_nat_victorian_hedge() -> Image.Image:
    """3x2 (48x32): Clipped boxwood hedge in dressed limestone planter."""
    c = Canvas(48, 32)
    draw_ground_shadow(c, 2, 27, 45, 30, taper=2)

    # 1. Dressed Limestone Planter Trough with Recessed Panels & Brass Rosettes (x=3..44, y=18..29)
    draw_stone_plinth(c, 3, 18, 42, 11, top_h=3, seed=341)
    for px in (7, 19, 31):
        c.stroke_rect(px, 22, 10, 5, STONE[2])
        c.set(px + 5, 24, BRASS[4])

    # 2. Manicured 3/4 Topiary Boxwood Hedge with Leaf-Cluster Texture & Corner Finials (x=5..42, y=3..19)
    for y in range(5, 19):
        jag_l = hash2d(y, 1, 342) % 2
        jag_r = hash2d(y, 2, 342) % 2
        xL, xR = 5 + jag_l, 42 - jag_r
        for x in range(xL, xR + 1):
            if x in (xL, xR) or y in (5, 18):
                c.set(x, y, LEAF_R[0])
            elif y <= 10:
                # 3/4 sunlit flat clipped top plane!
                hv = hash2d(x // 2, y // 2, 343) % 4
                c.set(x, y, LEAF_R[6 if hv == 0 else (5 if hv in (1, 2) else 4)])
            else:
                # Shaded vertical front foliage face with 2px leaf-cluster dabs
                hv = hash2d(x // 2, y // 2, 344) % 5
                c.set(x, y, LEAF_R[4 if hv == 0 else (3 if hv in (1, 2) else (2 if hv == 3 else 1))])

    # Twin sculpted round topiary pom-pom finials on ends (cx=10 & cx=37, cy=5)
    for fcx in (10, 37):
        draw_multi_lobed_canopy(c, [(float(fcx), 5.0, 3.8, 3.2, +1)], LEAF_R, R("foliage", 6), seed=345 + fcx)
    return c.im


def gen_nat_brass_conservatory_urn() -> Image.Image:
    """1x2 (16x32): Cast-brass floral urn planter."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 3, 27, 12, 30, taper=1)

    # Stone base plinth + Fluted Cast-Brass Medici Urn with Scrolled Side Handles (y=14..29)
    draw_stone_plinth(c, 4, 25, 8, 4, top_h=1, seed=351)
    c.fill_rect(6, 22, 4, 3, BRASS[3])
    draw_cylinder_v(c, 3, 14, 10, 9, BRASS, top_h=2, rivets=True)
    # Scrolled handles
    c.vline(2, 15, 19, BRASS[4])
    c.vline(13, 15, 19, BRASS[2])

    # Lush Conservatory Fern Fronds + Crimson & Rose Victorian Blooms (y=3..15)
    draw_multi_lobed_canopy(
        c,
        [(5.5, 11.0, 4.0, 3.5, 0), (10.5, 11.0, 4.0, 3.5, -1), (8.0, 7.5, 4.5, 4.5, +1)],
        LEAF_R,
        R("teal", 4),
        seed=352,
    )
    # Crisp 2x2 crimson & pink roses
    for rx, ry, col in ((6, 6, CRIMSON[4]), (9, 8, R("pink", 4)), (5, 10, R("pink", 5)), (10, 5, GLOW_MID)):
        c.fill_rect(rx, ry, 2, 2, col)
    return c.im


def gen_nat_soot_dead_tree() -> Image.Image:
    """3x4 (48x64): Gnarled industrial wasteland/foundry bare oak."""
    c = Canvas(48, 64)
    draw_ellipse_shadow(c, 24.0, 58.0, 15.5, 4.0)

    # Cracked slag/cinder stones around roots (y=54..60)
    for sx, sy, sw in ((10, 56, 6), (31, 55, 7), (19, 58, 9)):
        c.fill_rect(sx, sy, sw, 3, COBBLE[2])
        c.hline(sx, sx + sw - 1, sy, COBBLE[4])

    def branch(x0: int, y0: int, x1: int, y1: int, w: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            hw = max(1, w // 2)
            for oy in range(-hw, hw + 1):
                for ox in range(-hw, hw + 1):
                    px, py = cx + ox, cy + oy
                    if ox in (-hw, hw) or oy == hw:
                        c.set(px, py, MAHOGANY[0])
                    elif oy == -hw or ox == -hw + 1:
                        # Crisp ash-grey soot & weathered oak highlight on sunlit bark ridge
                        c.set(px, py, STONE[5] if (px + py) % 4 == 0 else OAK[4])
                    elif ox <= 0:
                        c.set(px, py, MAHOGANY[4])
                    else:
                        c.set(px, py, MAHOGANY[2])

    # Sprawling surface roots
    branch(22, 52, 11, 57, 3)
    branch(25, 52, 36, 57, 3)
    branch(23, 53, 20, 59, 3)

    # Twisted gnarled main trunk (y=28..54)
    branch(24, 53, 22, 39, 7)
    branch(22, 39, 25, 28, 6)
    # Dark hollow knot in trunk (x=22..24, y=41..45)
    c.fill_rect(22, 41, 3, 4, IRON[0])
    c.stroke_rect(21, 40, 5, 6, OAK[3])

    # Primary gnarled boughs & secondary jagged foundry twigs (y=4..32)
    branch(23, 33, 12, 22, 4)
    branch(12, 22, 5, 14, 3)
    branch(12, 22, 14, 10, 3)
    draw_line(c, 5, 14, 3, 9, OAK[3])
    draw_line(c, 4, 14, 2, 9, MAHOGANY[0])
    draw_line(c, 14, 10, 10, 5, OAK[3])
    draw_line(c, 14, 10, 18, 6, MAHOGANY[3])

    branch(25, 29, 22, 14, 3)
    draw_line(c, 22, 14, 19, 6, OAK[3])
    draw_line(c, 22, 14, 26, 4, OAK[3])

    branch(26, 31, 37, 20, 4)
    branch(37, 20, 43, 12, 3)
    branch(37, 20, 34, 9, 3)
    draw_line(c, 43, 12, 45, 7, OAK[3])
    draw_line(c, 34, 9, 39, 4, OAK[3])

    # Wrought-iron foundry lantern hanging from right bough!
    c.vline(37, 21, 25, IRON[0])
    c.fill_rect(36, 25, 3, 4, GLOW_WARM)
    c.set(37, 26, GLOW_CORE)
    c.stroke_rect(35, 24, 5, 6, IRON[0])
    c.hline(36, 38, 24, BRASS[4])
    return c.im


# ---------------------------------------------------------------------------
# Exact 42 Asset Manifest Registry
# ---------------------------------------------------------------------------
SpecEntry = tuple[str, str, int, int, str, list[int], dict[str, int] | None, Callable[[], Image.Image]]

SPECS: list[SpecEntry] = [
    # 1. Iconic Landmarks & Heavy Structures (6)
    ("sp-v2-bld-airship-mooring-tower", "비행선 계류 철골 첨탑", 4, 8, "building", [0, 1, 2], {"x": 1, "y": 7, "w": 2}, gen_bld_airship_mooring_tower),
    ("sp-v2-bld-grand-clocktower", "빅토리아 대시계탑", 5, 9, "building", [0, 1, 2], {"x": 2, "y": 8, "w": 1}, gen_bld_grand_clocktower),
    ("sp-v2-bld-rotunda-pump-house", "청록 돔 증기 펌프장 로툰다", 6, 6, "building", [0, 1], {"x": 2, "y": 5, "w": 2}, gen_bld_rotunda_pump_house),
    ("sp-v2-prop-gantry-steam-crane", "부두 문형 증기 크레인", 5, 5, "prop", [0, 1], None, gen_prop_gantry_steam_crane),
    ("sp-v2-prop-canal-iron-bridge", "운하 리벳 아치 철교", 6, 4, "prop", [1, 2], None, gen_prop_canal_iron_bridge),
    ("sp-v2-prop-iron-arch-gate", "태엽 문장 연철 아치 정문", 6, 4, "prop", [0, 1, 2], None, gen_prop_iron_arch_gate),

    # 2. Airships, Trains, Boats & Steam Vehicles (10)
    ("sp-v2-prop-brass-airship-dirigible", "황동 늑골 대형 비행선", 10, 5, "prop", [0, 1], None, gen_prop_brass_airship_dirigible),
    ("sp-v2-prop-scout-steam-skiff", "동판 선수 정찰 증기 쾌속정", 6, 3, "prop", [0], None, gen_prop_scout_steam_skiff),
    ("sp-v2-prop-steam-locomotive", "흑철·황동 증기 기관차", 7, 3, "prop", [0], None, gen_prop_steam_locomotive),
    ("sp-v2-prop-coal-tender-car", "리벳 석탄 탄수차", 4, 3, "prop", [0], None, gen_prop_coal_tender_car),
    ("sp-v2-prop-pullman-coach", "진홍·크림 풀먼 객차", 6, 3, "prop", [0], None, gen_prop_pullman_coach),
    ("sp-v2-prop-steam-coupe-r", "황동·버건디 증기 쿠페(측면)", 4, 2, "prop", [0], None, gen_prop_steam_coupe_r),
    ("sp-v2-prop-steam-coupe-n", "황동·버건디 증기 쿠페(정면)", 2, 3, "prop", [0], None, gen_prop_steam_coupe_n),
    ("sp-v2-prop-steam-lorry-r", "1톤 증기 보일러 화물트럭(측면)", 5, 2, "prop", [0], None, gen_prop_steam_lorry_r),
    ("sp-v2-prop-steam-lorry-n", "1톤 증기 보일러 화물트럭(정면)", 2, 3, "prop", [0], None, gen_prop_steam_lorry_n),
    ("sp-v2-prop-canal-steam-barge", "운하 화물 증기 바지선", 6, 3, "prop", [0], None, gen_prop_canal_steam_barge),

    # 3. Street Infrastructure, Market Stalls & Industrial Props (20)
    ("sp-v2-prop-railway-track-h", "침목 자갈 강철 선로(가로)", 4, 2, "prop", [0, 1], None, gen_prop_railway_track_h),
    ("sp-v2-prop-railway-buffer", "강철·침목 선로 차막이", 2, 2, "prop", [0], None, gen_prop_railway_buffer),
    ("sp-v2-prop-overhead-pipe-arch", "고가 보온 증기 배관교", 4, 3, "prop", [0, 1], None, gen_prop_overhead_pipe_arch),
    ("sp-v2-prop-steam-pipe-run-h", "지상 이중 동관·압력밸브", 3, 2, "prop", [0], None, gen_prop_steam_pipe_run_h),
    ("sp-v2-prop-tesla-transformer", "고압 황동 테슬라 변압기", 3, 4, "prop", [0, 1], None, gen_prop_tesla_transformer),
    ("sp-v2-prop-water-tower-rivet", "철골 리벳 고가 급수탑", 3, 5, "prop", [0, 1, 2], None, gen_prop_water_tower_rivet),
    ("sp-v2-prop-gaslight-double", "빅토리아 쌍등 가스 가로등", 1, 3, "prop", [0, 1], None, gen_prop_gaslight_double),
    ("sp-v2-prop-gaslight-single", "주물 단등 가스 가로등", 1, 3, "prop", [0, 1], None, gen_prop_gaslight_single),
    ("sp-v2-prop-pillar-postbox", "진홍 주물 원통 우체통", 1, 2, "prop", [0], None, gen_prop_pillar_postbox),
    ("sp-v2-prop-newsstand-kiosk", "팔각 동판지붕 신문·매표 가판대", 3, 3, "prop", [0], None, gen_prop_newsstand_kiosk),
    ("sp-v2-prop-market-gear-stall", "황동 고글·태엽 노점 가판대", 3, 3, "prop", [0], None, gen_prop_market_gear_stall),
    ("sp-v2-prop-market-roast-stall", "증기 솥 군밤·파이 노점 수레", 3, 3, "prop", [0], None, gen_prop_market_roast_stall),
    ("sp-v2-prop-automaton-sentinel", "황동 태엽 기사 동상", 2, 3, "prop", [0, 1], None, gen_prop_automaton_sentinel),
    ("sp-v2-prop-gear-fountain", "황동 혼천의·기어 광장 분수", 4, 4, "prop", [0], None, gen_prop_gear_fountain),
    ("sp-v2-prop-park-iron-bench", "연철·참나무 공원 벤치", 2, 2, "prop", [0], None, gen_prop_park_iron_bench),
    ("sp-v2-prop-coal-ore-cart", "석탄 만재 주철 광차", 2, 2, "prop", [0], None, gen_prop_coal_ore_cart),
    ("sp-v2-prop-crate-barrel-cluster", "화물 나무상자·황동테 오크통 더미", 3, 2, "prop", [0], None, gen_prop_crate_barrel_cluster),
    ("sp-v2-prop-steam-vent-grate", "황동 환기구·증기 분출구", 2, 2, "prop", [0], None, gen_prop_steam_vent_grate),
    ("sp-v2-prop-iron-railing-h", "연철 창살·석주 가로 난간", 3, 1, "fence", [], None, gen_prop_iron_railing_h),
    ("sp-v2-prop-brass-hydrant-meter", "황동 압력 소화전·계량기", 1, 2, "prop", [0], None, gen_prop_brass_hydrant_meter),

    # 4. Soot-Tolerant Victorian Trees & Planters (6)
    ("sp-v2-nat-london-plane-tree", "주물 보호판 런던 플라타너스 가로수", 3, 4, "nature", [0, 1, 2], None, gen_nat_london_plane_tree),
    ("sp-v2-nat-autumn-elm-tree", "석재 연석 단풍 느릅나무 가로수", 3, 4, "nature", [0, 1, 2], None, gen_nat_autumn_elm_tree),
    ("sp-v2-nat-sidewalk-sapling", "연철 보호대 보도 어린 가로수", 2, 3, "nature", [0, 1], None, gen_nat_sidewalk_sapling),
    ("sp-v2-nat-victorian-hedge", "석회암 화분 정형 회양목 생울타리", 3, 2, "nature", [0], None, gen_nat_victorian_hedge),
    ("sp-v2-nat-brass-conservatory-urn", "황동 주물 온실 꽃항아리 화분", 1, 2, "nature", [0], None, gen_nat_brass_conservatory_urn),
    ("sp-v2-nat-soot-dead-tree", "그을린 제철소 고목", 3, 4, "nature", [0, 1, 2], None, gen_nat_soot_dead_tree),
]


def render_preview_sheet(saved_paths: list[tuple[str, int, int, Path]], out_path: Path) -> None:
    """Render a crisp 2x nearest-neighbor contact sheet at /tmp/sp_v2_props_preview.png."""
    scale = 2
    pad = 14
    label_h = 14
    max_row_w = 1040

    rows: list[list[tuple[str, Image.Image]]] = []
    cur_row: list[tuple[str, Image.Image]] = []
    cur_x = pad
    for pid, _w, _h, p in saved_paths:
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cell_w = max(up.width, 72) + pad
        if cur_row and cur_x + cell_w > max_row_w:
            rows.append(cur_row)
            cur_row = []
            cur_x = pad
        cur_row.append((pid.replace("sp-v2-", ""), up))
        cur_x += cell_w
    if cur_row:
        rows.append(cur_row)

    total_h = pad + sum(max(im.height for _, im in r) + label_h + pad for r in rows)
    sheet = Image.new("RGBA", (max_row_w, total_h), (34, 32, 46, 255))
    dr = ImageDraw.Draw(sheet)

    y = pad
    for r in rows:
        row_h = max(im.height for _, im in r)
        x = pad
        for short_id, up in r:
            cell_w = max(up.width, 72)
            # Subtle checker backing under sprite to make alpha & dark outlines obvious
            bx0 = x + (cell_w - up.width) // 2
            by0 = y + (row_h - up.height)
            for cy in range(0, up.height, 8):
                for cx in range(0, up.width, 8):
                    chk = (48, 46, 62, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (41, 39, 54, 255)
                    dr.rectangle(
                        [bx0 + cx, by0 + cy, min(bx0 + up.width - 1, bx0 + cx + 7), min(by0 + up.height - 1, by0 + cy + 7)],
                        fill=chk,
                    )
            sheet.alpha_composite(up, (bx0, by0))
            dr.text((x, y + row_h + 2), short_id[:16], fill=(224, 218, 200, 255))
            x += cell_w + pad
        y += row_h + label_h + pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    if len(SPECS) != 42:
        raise RuntimeError(f"Expected exactly 42 specs, got {len(SPECS)}")

    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    manifest_items: list[dict[str, object]] = []
    saved_for_preview: list[tuple[str, int, int, Path]] = []

    for pid, ko, tw, th, role, passable_rows, door, fn in SPECS:
        im = fn()
        exp_w, exp_h = tw * 16, th * 16
        if (im.width, im.height) != (exp_w, exp_h):
            raise RuntimeError(f"{pid}: size {(im.width, im.height)} != expected {(exp_w, exp_h)}")
        filename = f"{pid}.png"
        out_png = save_png(im, filename, out_dir=PROPS_DIR)
        saved_for_preview.append((pid, tw, th, out_png))
        manifest_items.append(
            {
                "id": pid,
                "file": filename,
                "ko": ko,
                "w": tw,
                "h": th,
                "role": role,
                "passable_rows": passable_rows,
                "door": door,
            }
        )

    manifest_path = BUNDLE_DIR / "props_manifest.json"
    manifest_doc = {
        "bundle": "steampunk-ogv2-v2",
        "category": "props",
        "count": len(manifest_items),
        "items": manifest_items,
    }
    tmp_manifest = manifest_path.with_name(f".props_manifest.json.tmp-{os.getpid()}")
    tmp_manifest.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_manifest, manifest_path)

    preview_path = Path("/tmp/sp_v2_props_preview.png")
    render_preview_sheet(saved_for_preview, preview_path)

    role_counts: dict[str, int] = {}
    for it in manifest_items:
        r = str(it["role"])
        role_counts[r] = role_counts.get(r, 0) + 1
    print(f"Generated {len(manifest_items)} PNGs in {PROPS_DIR}")
    print(f"Wrote manifest: {manifest_path} (roles={role_counts})")
    print(f"Wrote 2x preview: {preview_path}")


if __name__ == "__main__":
    main()
