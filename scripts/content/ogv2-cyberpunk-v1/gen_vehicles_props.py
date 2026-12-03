#!/usr/bin/env python3
"""Generate 44 signature Cyberpunk Neon City v1 landmarks, vehicles, night-market stalls,
street props, and bio-engineered street trees into tiledata/cyberpunk-ogv2-v1/props/,
emit tiledata/cyberpunk-ogv2-v1/props_manifest.json, and render a 2x contact preview sheet
at /tmp/cp_v1_props_preview.png.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    ALLOWED_RGB,
    BUNDLE_DIR,
    PROPS_DIR,
    RAMPS,
    TRANSPARENT,
    Canvas,
    R,
    RGBA,
    darken_px,
    hash2d,
    save_png,
)

PREVIEW_PATH = Path("/tmp/cp_v1_props_preview.png")
QA_VEHS_PATH = BUNDLE_DIR.parents[1] / ".cache" / "cyberpunk-v1" / "qa_cp_34_vehs.png"
MANIFEST_PATH = BUNDLE_DIR / "props_manifest.json"


# ---------------------------------------------------------------------------
# Shared 3/4 Pixel-Art Drawing Primitives
# ---------------------------------------------------------------------------
def draw_shadow_rect(c: Canvas, x0: int, y0: int, x1: int, y1: int, shift_r: int = 1) -> None:
    """Rounded opaque 2-tone asphalt contact & cast shadow (top-left light -> bottom-right cast)."""
    for y in range(y0, y1 + 1):
        inset_l = 2 if y in (y0, y1) else (1 if y == y0 + 1 else 0)
        inset_r = 2 if y == y0 else (1 if y == y1 else 0)
        xl = x0 + inset_l
        xr = x1 - inset_r + shift_r
        for x in range(xl, xr + 1):
            is_edge = (y in (y0, y1)) or (x in (xl, xr))
            c.set(x, y, R("asphalt", 1 if is_edge else 0))


def draw_shadow_ellipse(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Crisp 2-step opaque elliptical ground shadow."""
    x0, x1 = int(cx - rx - 1), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 0.68:
                c.set(x, y, R("asphalt", 0))
            elif d <= 1.0:
                c.set(x, y, R("asphalt", 1))


def draw_box34(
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
    out_idx: int = 0,
    seed: int = 1,
    bevel: bool = True,
) -> None:
    """True 3/4 box with visible top plane (top_h px) and front vertical face (front_h px)."""
    x1 = x0 + w - 1
    yt1 = y0 + top_h - 1
    yf1 = y0 + top_h + front_h - 1
    # Top plane
    for y in range(y0, yt1 + 1):
        for x in range(x0, x1 + 1):
            if bevel and y == y0 and (x == x0 or x == x1):
                continue
            if y == y0 or x in (x0, x1):
                c.set(x, y, R(ramp, out_idx + 1 if y == y0 and x0 + 1 < x < x1 - 1 else out_idx))
            elif y == y0 + 1:
                c.set(x, y, R(ramp, min(len(RAMPS[ramp]) - 1, top_idx + 1)))
            elif y == yt1:
                c.set(x, y, R(ramp, min(len(RAMPS[ramp]) - 1, top_idx + 1)))
            else:
                n = hash2d(x, y, seed)
                idx = top_idx if (n & 3) else max(out_idx + 1, top_idx - 1)
                if x > x0 + (w * 2) // 3:
                    idx = max(out_idx + 1, idx - 1)
                c.set(x, y, R(ramp, idx))
    # Front face
    for y in range(yt1 + 1, yf1 + 1):
        for x in range(x0, x1 + 1):
            if y == yf1 or x in (x0, x1):
                c.set(x, y, R(ramp, out_idx))
            elif x == x0 + 1 and w > 5:
                c.set(x, y, R(ramp, min(len(RAMPS[ramp]) - 1, front_idx + 1)))
            elif x == x1 - 1 and w > 5:
                c.set(x, y, R(ramp, max(out_idx + 1, front_idx - 1)))
            else:
                n = hash2d(x, y, seed + 17)
                idx = front_idx if (n % 5) else max(out_idx + 1, front_idx - 1)
                if y > yt1 + (front_h * 2) // 3:
                    idx = max(out_idx + 1, idx - 1)
                c.set(x, y, R(ramp, idx))


def draw_glass_pane(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, *, tint: str = "glass", bright: bool = False
) -> None:
    """3/4 glass pane with crisp diagonal sky/neon reflection bands."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            diag = (x - x0) + (y - y0)
            span = max(4, (x1 - x0 + y1 - y0) // 2)
            if diag in (2, 3) or diag == span + 2:
                c.set(x, y, R(tint, 6 if (diag == 2 and len(RAMPS[tint]) > 6) else min(len(RAMPS[tint]) - 1, 5)))
            elif diag == 4 or diag == span + 3:
                c.set(x, y, R(tint, min(len(RAMPS[tint]) - 1, 4)))
            else:
                base = 3 if bright else (2 if y < (y0 + y1) // 2 else 1)
                c.set(x, y, R(tint, min(len(RAMPS[tint]) - 1, base)))


def draw_cyber_wheel_side(
    c: Canvas, cx: int, cy: int, radius: int = 4, accent: str = "glass", hub_glow: bool = False
) -> None:
    """Side-view cyberpunk wheel with dark wheel-well arch, rubber tire, and turbine/glow rim."""
    for y in range(cy - radius - 1, cy + 2):
        for x in range(cx - radius - 1, cx + radius + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (radius + 1) ** 2 + 1 and y <= cy + 1:
                c.set(x, y, R("kuro", 0))
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > radius * radius + 1:
                continue
            if radius >= 3 and abs(dx) == radius and abs(dy) == radius:
                continue
            if d2 >= (radius - 1) ** 2 - (0 if radius == 3 else 1):
                if dy < 0 and dx <= 0:
                    c.set(x, y, R("kuro", 2))
                elif dy > 0:
                    c.set(x, y, R("kuro", 0))
                else:
                    c.set(x, y, R("kuro", 1))
            else:
                if dx == 0 and dy == 0:
                    c.set(x, y, R(accent, 5) if hub_glow else R("kuro", 1))
                elif hub_glow and abs(dx) + abs(dy) <= 2:
                    c.set(x, y, R(accent, 4 if dy <= 0 else 3))
                elif (dx + dy) % 2 == 0:
                    c.set(x, y, R("steel", 5 if dy <= 0 else 4))
                else:
                    c.set(x, y, R("steel", 2))


def draw_hazard_stripe(c: Canvas, x0: int, y0: int, x1: int, y1: int, period: int = 4) -> None:
    """Crisp diagonal yellow/dark-kuro industrial hazard stripe."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            band = ((x - x0) + (y - y0)) % period
            if band < period // 2:
                c.set(x, y, R("yellow", 4 if y == y0 else 3))
            else:
                c.set(x, y, R("kuro", 1))


def draw_foliage_cluster_crown(
    c: Canvas,
    lobes: list[tuple[int, int, int, int]],
    ramp_main: str,
    ramp_alt: str,
    *,
    tip_ramp: str | None = None,
    seed: int = 7,
) -> None:
    """Multi-lobed Beodeul/Keyaki-style 2~5px leaf clusters (never smooth circles)."""
    # Pass 1: Dark canopy silhouette & deep interior shadow pockets
    mask: set[tuple[int, int]] = set()
    lobe_owner: dict[tuple[int, int], int] = {}
    for li, (lx, ly, rx, ry) in enumerate(lobes):
        for y in range(ly - ry - 1, ly + ry + 2):
            for x in range(lx - rx - 1, lx + rx + 2):
                if not (0 <= x < c.w and 0 <= y < c.h):
                    continue
                n = hash2d(x // 2, y // 2, seed + li * 13)
                jag = ((n & 7) - 3) * 0.06
                d = ((x - lx) / max(1.0, rx)) ** 2 + ((y - ly) / max(1.0, ry)) ** 2 + jag
                if d <= 1.0:
                    mask.add((x, y))
                    # Later (front/upper) lobes override earlier back lobes
                    lobe_owner[(x, y)] = li

    max_m = len(RAMPS[ramp_main]) - 1
    max_a = len(RAMPS[ramp_alt]) - 1
    for (x, y) in mask:
        # Check outer contour
        is_border = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        li = lobe_owner[(x, y)]
        lx, ly, rx, ry = lobes[li]
        rel_x = (x - lx) / max(1.0, rx)
        rel_y = (y - ly) / max(1.0, ry)
        if is_border:
            # Sunlit top-left edge gets dark-mid leaf tone; bottom-right gets deep shadow
            c.set(x, y, R(ramp_main, 1 if (rel_x < 0.0 and rel_y < 0.0) else 0))
            continue

        # 2x2 / 3x2 leaf cluster cells
        cn = hash2d(x // 2, (y + (x & 1)) // 2, seed + li * 29)
        light = -0.55 * rel_x - 0.65 * rel_y + ((cn & 15) - 7) * 0.045
        # Deep crease between overlapping lobes if close to lower edge of an upper lobe
        below_diff = (x, y + 2) in lobe_owner and lobe_owner[(x, y + 2)] != li and rel_y > 0.35
        if below_diff:
            c.set(x, y, R(ramp_main, 0 if (cn & 1) else 1))
            continue

        use_alt = (cn % 5 == 0)
        if light > 0.42:
            if tip_ramp and (cn % 7 == 0):
                c.set(x, y, R(tip_ramp, min(len(RAMPS[tip_ramp]) - 1, 5)))
            else:
                c.set(x, y, R(ramp_alt if use_alt else ramp_main, (max_a if use_alt else max_m)))
        elif light > 0.14:
            c.set(x, y, R(ramp_alt if use_alt else ramp_main, max(1, (max_a if use_alt else max_m) - 1)))
        elif light > -0.15:
            c.set(x, y, R(ramp_alt if use_alt else ramp_main, max(1, (max_a if use_alt else max_m) - 2)))
        elif light > -0.42:
            c.set(x, y, R(ramp_main, 2 if max_m >= 5 else 1))
        else:
            c.set(x, y, R(ramp_main, 1))


# ===========================================================================
# 1. SIGNATURE CYBERPUNK LANDMARKS & OVERPASSES (5)
# ===========================================================================
def build_holo_obelisk_tower() -> Image.Image:
    """cp-v1-bld-holo-obelisk-tower.png (4x8, 64x128), door at bottom center (dx=1, dy=7, w=2, h=1)."""
    c = Canvas(64, 128)
    draw_shadow_rect(c, 5, 118, 59, 126, shift_r=2)

    # Stepped plaza podium base (y=98..124, x=6..57)
    draw_box34(c, 6, 98, 52, 8, 18, "kuro", top_idx=4, front_idx=2, seed=11)
    # Cyan LED step trim along podium
    c.hline(8, 55, 106, R("glass", 5))
    c.hline(8, 55, 122, R("teal", 3))
    # Corner hazard & security bollards on podium
    for bx in (9, 53):
        c.fill_rect(bx, 110, 2, 12, R("steel", 2))
        c.set(bx, 110, R("pink", 4))
        c.set(bx + 1, 110, R("pink", 5))

    # Back halves of two 3/4 floating holo-rings (drawn BEHIND monolith shaft)
    for ry_mid, ramp_ring in ((46, "glass"), (76, "pink")):
        for ang_deg in range(180, 361, 2):
            rad = math.radians(ang_deg)
            rx = int(round(31.5 + 27.0 * math.cos(rad)))
            ry = int(round(ry_mid + 6.5 * math.sin(rad)))
            c.set(rx, ry, R(ramp_ring, 4))
            c.set(rx, ry - 1, R(ramp_ring, 2))

    # Main tapered dark-polymer megacorp obelisk shaft (x=14..49, y=14..102)
    # 3/4 roof deck & stepped crown at top (y=12..30 -> 19px visible top crown + antenna!)
    draw_box34(c, 16, 14, 32, 12, 76, "kuro", top_idx=4, front_idx=1, seed=23)
    # Recessed rooftop penthouse cooling deck & twin comms spires (y=2..23)
    draw_box34(c, 21, 10, 22, 8, 6, "steel", top_idx=4, front_idx=2, seed=29)
    c.fill_rect(24, 12, 6, 4, R("glass", 4))
    c.fill_rect(34, 12, 6, 4, R("pink", 4))
    # Central spire & cyan beacon
    c.vline(31, 2, 11, R("steel", 5))
    c.vline(32, 3, 11, R("steel", 3))
    c.fill_rect(30, 2, 4, 2, R("glass", 6))
    c.set(31, 4, R("pink", 5))
    # Secondary side antenna
    c.vline(23, 5, 11, R("steel", 4))
    c.set(23, 4, R("red", 5))

    # Side buttress fins on shaft (x=12..15 and x=48..51, y=30..100)
    for y in range(30, 101):
        c.set(13, y, R("kuro", 0))
        c.set(14, y, R("kuro", 3 if y < 65 else 2))
        c.set(15, y, R("glass", 5 if (y % 8 < 5) else 2))
        c.set(48, y, R("pink", 4 if (y % 8 < 5) else 2))
        c.set(49, y, R("kuro", 2))
        c.set(50, y, R("kuro", 0))

    # Central dark-glass curtain channel & megacorp geometric diamond crest (x=20..43, y=28..96)
    for y in range(28, 97):
        for x in range(20, 44):
            if x in (20, 43) or y in (28, 96):
                c.set(x, y, R("navy", 1))
            elif y % 12 == 0:
                c.set(x, y, R("kuro", 2))
            else:
                diag = (x - 20 + y - 28) % 19
                col = R("glass", 4 if diag == 0 else (3 if diag == 1 else 1))
                if x in (31, 32) and 34 <= y <= 92:
                    col = R("teal", 4 if (y % 4) else 5)
                c.set(x, y, col)

    # Glowing geometric corporate diamond-hex emblem (x=26..37, y=33..43)
    for dy in range(-5, 6):
        span = 5 - abs(dy)
        for dx in range(-span, span + 1):
            if abs(dx) + abs(dy) == 5:
                c.set(31 + dx, 38 + dy, R("yellow", 5))
            elif abs(dx) + abs(dy) <= 2:
                c.set(31 + dx, 38 + dy, R("pink", 5))
            else:
                c.set(31 + dx, 38 + dy, R("kuro", 1))

    # Front halves of the two 3/4 floating holo-rings (in FRONT of monolith shaft!)
    for ry_mid, ramp_ring, hi_ramp in ((46, "glass", "coolwhite"), (76, "pink", "white")):
        for ang_deg in range(0, 181, 1):
            rad = math.radians(ang_deg)
            rx = int(round(31.5 + 27.5 * math.cos(rad)))
            ry = int(round(ry_mid + 6.5 * math.sin(rad)))
            c.set(rx, ry - 1, R(ramp_ring, 3))
            c.set(rx, ry, R(hi_ramp, 5) if (ang_deg % 18 < 6) else R(ramp_ring, 5))
            c.set(rx, ry + 1, R(ramp_ring, 4 if ang_deg < 120 else 2))

    # Bottom-center entrance airlock door (dx=1..2 -> x=18..45, y=104..124)
    c.fill_rect(18, 103, 28, 22, R("kuro", 0))
    c.fill_rect(19, 104, 26, 3, R("steel", 4))
    c.hline(20, 43, 105, R("glass", 6))  # bright cyan lintel scanner
    # Twin sliding armored glass doors
    draw_glass_pane(c, 21, 108, 30, 122, tint="glass", bright=True)
    draw_glass_pane(c, 33, 108, 42, 122, tint="glass", bright=True)
    c.vline(31, 108, 123, R("kuro", 0))
    c.vline(32, 108, 123, R("teal", 4))
    draw_hazard_stripe(c, 19, 123, 44, 124, period=4)
    return c.im


def build_subway_neon_entrance() -> Image.Image:
    """cp-v1-bld-subway-neon-entrance.png (4x4, 64x64), door at bottom center (dx=1, dy=3, w=2, h=1)."""
    c = Canvas(64, 64)
    draw_shadow_rect(c, 4, 54, 59, 62, shift_r=2)

    # Broad 3/4 steel & skylight glass metro canopy roof (x=5..58, y=4..24 -> 21px = 33% height!)
    for y in range(4, 25):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        x0, x1 = 5 + inset, 58 - inset
        for x in range(x0, x1 + 1):
            if y == 4 or x in (x0, x1):
                c.set(x, y, R("steel", 0))
            elif y in (5, 24):
                c.set(x, y, R("steel", 5 if y == 5 else 4))
            else:
                c.set(x, y, R("steel", 3 if (x + y) % 4 else 2))

    # 3 recessed skylight glass bays on the 3/4 canopy roof
    for gx in (9, 25, 41):
        c.stroke_rect(gx - 1, 7, 14, 14, R("kuro", 1))
        draw_glass_pane(c, gx, 8, gx + 11, 19, tint="glass", bright=False)
        c.hline(gx, gx + 11, 13, R("steel", 3))

    # Illuminated Metro Front Fascia Band (x=5..58, y=25..33)
    c.fill_rect(5, 25, 54, 9, R("kuro", 0))
    c.fill_rect(6, 26, 52, 7, R("navy", 1))
    c.hline(6, 57, 26, R("glass", 5))
    c.hline(6, 57, 32, R("pink", 4))
    # Left cyan Metro chevron icon box (x=8..15, y=27..31)
    c.fill_rect(8, 27, 8, 5, R("teal", 4))
    c.vline(9, 28, 30, R("white", 6))
    c.vline(14, 28, 30, R("white", 6))
    c.set(10, 28, R("white", 6))
    c.set(13, 28, R("white", 6))
    c.set(11, 29, R("white", 6))
    c.set(12, 29, R("white", 6))
    # Route & Korean micro-bars (clean pixel blocks, zero broken English)
    c.fill_rect(19, 28, 20, 3, R("glass", 6))
    for sx in (22, 27, 32, 36):
        c.vline(sx, 28, 30, R("navy", 1))
    # Line number badge "2" / green-pink indicator on right
    c.fill_rect(43, 27, 5, 5, R("green", 4))
    c.fill_rect(44, 28, 3, 3, R("white", 6))
    c.fill_rect(50, 28, 5, 3, R("pink", 5))

    # Flanking steel & glass wing walls (left x=6..15, right x=48..57, y=34..59)
    for wx in (6, 48):
        draw_box34(c, wx, 34, 10, 3, 23, "kuro", top_idx=3, front_idx=2, seed=31)
        draw_glass_pane(c, wx + 2, 38, wx + 7, 50, tint="glass", bright=False)
        # Yellow tactile bollard at front corner
        bx = wx + 3
        c.fill_rect(bx, 53, 4, 7, R("yellow", 4))
        c.hline(bx, bx + 3, 55, R("kuro", 1))
        c.hline(bx, bx + 3, 58, R("kuro", 1))

    # Center Descending Stairwell Portal (x=16..47, y=34..60 -> door dx=1, dy=3, w=2, h=1)
    c.fill_rect(16, 34, 32, 26, R("kuro", 0))
    # Descending concrete stairs from street level (bottom y=59) down into metro shadow (top y=36)
    for step in range(7):
        sy = 58 - step * 3
        depth_shade = max(0, 4 - step // 2)
        c.hline(18, 45, sy, R("pavement", depth_shade + 1))
        c.hline(18, 45, sy + 1, R("pavement", max(0, depth_shade - 1)))
        c.hline(18, 45, sy + 2, R("kuro", 1 if step < 4 else 0))
        # Glowing cyan LED stair-nose safety dots on left/right/center
        c.set(19, sy, R("glass", 5))
        c.set(31, sy, R("glass", 4))
        c.set(32, sy, R("glass", 4))
        c.set(44, sy, R("glass", 5))

    # Left, center, and right stainless handrails descending into stairwell
    for hx in (17, 31, 46):
        c.vline(hx, 36, 59, R("steel", 5))
        c.set(hx, 59, R("steel", 2))
    # Tactile yellow warning strip at street threshold (y=60..61)
    for x in range(16, 48):
        c.set(x, 60, R("yellow", 4 if (x % 2 == 0) else 3))
        c.set(x, 61, R("yellow", 2))
    return c.im


def build_skybridge_gantry() -> Image.Image:
    """cp-v1-prop-skybridge-gantry.png (6x4, 96x64), walkable overhead steel & neon pipe sky-arch."""
    c = Canvas(96, 64)
    # Shadows ONLY under left & right support piers so center road stays clear!
    draw_shadow_rect(c, 2, 55, 19, 62, shift_r=2)
    draw_shadow_rect(c, 76, 55, 93, 62, shift_r=2)

    # Left & Right heavy steel support piers (x=3..17 and x=78..92, y=16..60)
    for px in (3, 78):
        draw_box34(c, px, 18, 15, 4, 39, "steel", top_idx=4, front_idx=2, seed=41 + px)
        # Recessed dark vertical I-beam channel + glowing cyan conduit
        c.fill_rect(px + 4, 24, 7, 28, R("kuro", 1))
        c.vline(px + 7, 24, 51, R("glass", 5))
        c.vline(px + 8, 24, 51, R("teal", 3))
        for ry in range(26, 52, 6):
            c.hline(px + 2, px + 12, ry, R("steel", 4))
        # Yellow/black hazard footing bumper at bottom (y=53..59)
        draw_hazard_stripe(c, px + 1, 53, px + 13, 58, period=4)
        c.hline(px, px + 14, 59, R("kuro", 0))

    # Broad 3/4 Overhead Skybridge Walkway Top Deck (x=2..93, y=3..18 -> 16px visible top deck!)
    draw_box34(c, 2, 4, 92, 14, 15, "kuro", top_idx=3, front_idx=1, seed=53)
    # Grated steel catwalk floor inside top deck (y=6..15)
    for y in range(7, 16):
        for x in range(5, 91):
            c.set(x, y, R("steel", 3 if ((x + y) % 2 == 0) else 2))
    # North & South safety railings + heavy overhead neon coolant pipes along top deck
    c.hline(4, 91, 4, R("steel", 5))
    c.hline(4, 91, 5, R("kuro", 1))
    # Twin colorful industrial pipes running across top rear edge
    c.hline(4, 91, 6, R("teal", 4))
    c.hline(4, 91, 7, R("teal", 2))
    c.hline(4, 91, 8, R("orange", 4))
    # Near-edge safety handrail & pipe joints (y=16..17)
    c.hline(3, 92, 16, R("steel", 6))
    for post_x in range(6, 92, 10):
        c.vline(post_x, 14, 17, R("steel", 4))
        c.vline(post_x, 5, 8, R("steel", 5))

    # Compact AC / transformer box perched on left-top of gantry
    draw_box34(c, 12, 2, 14, 5, 6, "steel", top_idx=5, front_idx=3, seed=59)
    c.fill_rect(14, 9, 4, 3, R("kuro", 1))

    # Front Truss Girder, Neon Lane Matrix & Hanging Cables (y=18..32)
    c.hline(2, 93, 18, R("glass", 5))
    # Diagonal steel truss bays on left/right + central electronic gantry sign
    for tx in range(5, 88, 8):
        if 30 <= tx <= 62:
            continue
        for i in range(7):
            c.set(tx + i, 20 + i, R("steel", 3))
            c.set(tx + 7 - i, 20 + i, R("steel", 2))
    # Central dark LED traffic/sector matrix board (x=28..67, y=19..30)
    c.fill_rect(28, 19, 40, 12, R("kuro", 0))
    c.stroke_rect(29, 20, 38, 10, R("steel", 3))
    # Glowing cyan/green downward lane arrows & pink warning bars
    for ax in (35, 47, 59):
        c.vline(ax, 22, 27, R("teal", 5) if ax != 47 else R("pink", 5))
        c.set(ax - 1, 26, R("teal", 5) if ax != 47 else R("pink", 5))
        c.set(ax + 1, 26, R("teal", 5) if ax != 47 else R("pink", 5))
    c.hline(2, 93, 31, R("pink", 4))
    c.hline(2, 93, 32, R("kuro", 0))
    # Angled knee-braces into piers (y=33..39) keeping center x=22..73 completely transparent!
    for i in range(7):
        c.hline(18, 24 - i, 33 + i, R("steel", 2 if i < 5 else 0))
        c.hline(71 + i, 77, 33 + i, R("steel", 2 if i < 5 else 0))
    return c.im


def build_checkpoint_gate() -> Image.Image:
    """cp-v1-prop-checkpoint-gate.png (6x3, 96x48), armored corporate sector security gate."""
    c = Canvas(96, 48)
    draw_shadow_rect(c, 3, 38, 38, 45, shift_r=2)
    draw_shadow_rect(c, 36, 39, 92, 44, shift_r=1)

    # 1. Left Armored Security Guard Booth (x=3..33, y=4..43)
    draw_box34(c, 3, 6, 30, 11, 26, "kuro", top_idx=4, front_idx=2, seed=67)
    # Rooftop radar sensor + amber/cyan strobe bar
    draw_box34(c, 8, 3, 10, 4, 4, "steel", top_idx=5, front_idx=3, seed=71)
    c.fill_rect(21, 5, 8, 3, R("kuro", 0))
    c.fill_rect(22, 5, 3, 2, R("red", 5))
    c.fill_rect(25, 5, 3, 2, R("glass", 6))
    # Armored ballistic wrap-around window (y=19..29)
    c.stroke_rect(6, 19, 24, 11, R("kuro", 0))
    draw_glass_pane(c, 7, 20, 21, 28, tint="glass", bright=True)
    draw_glass_pane(c, 23, 20, 28, 28, tint="glass", bright=False)
    # Yellow/black hazard skirt along booth bottom (y=36..41)
    draw_hazard_stripe(c, 4, 37, 31, 40, period=4)
    c.hline(3, 32, 42, R("kuro", 0))

    # 2. Motorized Boom Pivot Housing (x=34..45, y=19..42)
    draw_box34(c, 34, 19, 11, 7, 17, "steel", top_idx=4, front_idx=2, seed=73)
    c.fill_rect(37, 28, 5, 5, R("yellow", 4))
    c.set(39, 30, R("kuro", 1))
    c.fill_rect(36, 35, 7, 3, R("red", 4))

    # 3. Extended Hazard Boom Arm + Glowing Laser Curtain (x=44..82, y=25..31)
    # 3/4 top edge of boom arm (2px) + front hazard face (3px) + glowing red laser bar below
    for x in range(44, 83):
        c.set(x, 25, R("steel", 0))
        c.set(x, 26, R("coolwhite", 5) if (x % 6 < 3) else R("yellow", 5))
        band = (x // 3) % 2
        c.set(x, 27, R("yellow", 4) if band == 0 else R("kuro", 1))
        c.set(x, 28, R("yellow", 3) if band == 0 else R("kuro", 0))
        c.set(x, 29, R("kuro", 0))
        # Suspended red/pink laser stop-beam underneath
        if x % 2 == 0:
            c.set(x, 31, R("red", 5))
            c.set(x, 32, R("pink", 4))

    # 4. Right Receiver Bollard & Biometric Holo-Scanner Post (x=81..92, y=14..42)
    draw_box34(c, 81, 20, 11, 6, 17, "kuro", top_idx=4, front_idx=2, seed=79)
    # Floating cyan biometric scanner screen above bollard (x=83..90, y=12..20)
    c.stroke_rect(82, 11, 9, 10, R("teal", 2))
    c.fill_rect(83, 12, 7, 8, R("glass", 5))
    c.hline(84, 88, 15, R("white", 6))
    c.hline(84, 88, 17, R("teal", 4))
    draw_hazard_stripe(c, 82, 37, 90, 40, period=4)
    return c.im


def build_holo_koi_fountain() -> Image.Image:
    """cp-v1-prop-holo-koi-fountain.png (4x4, 64x64), octagonal plaza fountain + holo koi/lotus."""
    c = Canvas(64, 64)
    draw_shadow_ellipse(c, 32.5, 49.0, 28.0, 12.5)

    # Octagonal 3/4 dark-slate fountain basin:
    # Top water & stone coping ellipse (cx=31.5, cy=41.5, rx=26, ry=11) + 9px stone front wall
    for y in range(29, 60):
        for x in range(4, 60):
            # Check front wall extrusion from upper coping
            dx = abs(x - 31.5)
            # Octagonal coping bounds at any y_top in [29..52]
            dy_top = y - 40.5
            in_top_outer = (dx / 26.5) ** 2 + (dy_top / 11.5) ** 2 <= 1.0 and (dx + abs(dy_top) * 2.1 <= 33.5)
            in_water = (dx / 21.5) ** 2 + (dy_top / 8.2) ** 2 <= 1.0 and (dx + abs(dy_top) * 2.1 <= 27.5)
            if in_water and y <= 49:
                # Glowing 3/4 cyan water surface with concentric holo-ripples
                ring = int(math.hypot(dx / 2.2, dy_top) * 1.4) % 4
                if ring == 0:
                    c.set(x, y, R("glass", 6 if dy_top < 0 else 5))
                elif ring == 1:
                    c.set(x, y, R("teal", 4))
                else:
                    c.set(x, y, R("glass", 3 if dy_top < 2 else 2))
            elif in_top_outer and y <= 52:
                # Sunlit 3/4 octagonal dark-slate rim
                edge = ((dx / 26.5) ** 2 + (dy_top / 11.5) ** 2 > 0.84)
                c.set(x, y, R("kuro", 0 if (edge and y < 35) else (4 if dy_top < 0 else 3)))
            elif y > 41:
                # Check if directly below front coping edge (stone vertical apron, 8px tall)
                for up in range(1, 9):
                    dy_u = (y - up) - 40.5
                    was_outer = (dx / 26.5) ** 2 + (dy_u / 11.5) ** 2 <= 1.0 and (dx + abs(dy_u) * 2.1 <= 33.5)
                    if was_outer:
                        if up == 8:
                            c.set(x, y, R("kuro", 0))
                        elif up == 6:
                            c.set(x, y, R("glass", 5 if dx < 16 else 4))  # cyan underglow strip!
                        else:
                            shade = 2 if x < 30 else 1
                            c.set(x, y, R("kuro", shade))
                        break

    # Central dark-metal holo projector pedestal inside water (x=25..38, y=33..44)
    draw_box34(c, 25, 34, 14, 5, 6, "steel", top_idx=5, front_idx=2, seed=83)
    c.fill_rect(27, 35, 10, 3, R("glass", 6))

    # Glowing Cyan Holo-Lotus Petals at emitter base (x=19..44, y=28..37)
    lotus_pts = [
        (-9, 2), (-8, 1), (-7, 2), (-5, 0), (-4, -1), (-3, 1),
        (0, -2), (1, -2), (3, 1), (4, -1), (5, 0), (7, 2), (8, 1), (9, 2),
    ]
    for dx, dy in lotus_pts:
        c.fill_rect(31 + dx, 33 + dy, 2, 3, R("teal", 5 if dy <= 0 else 4))

    # Vertical Hologram Beam & Swirling Neon Pink/Magenta Pixel Koi Column (y=4..33)
    # Crisp opaque scanline beam core + sculpted S-curve swimming koi ascending!
    for y in range(7, 33):
        beam_w = 5 if y % 3 else 4
        for x in range(32 - beam_w, 32 + beam_w):
            if (x + y) % 2 == 0:
                c.set(x, y, R("glass", 4 if abs(x - 32) > 2 else 5))

    # Sculpted S-curve Holo-Koi body (ascending toward top-left, y=5..29)
    for y in range(6, 29):
        t = (y - 6) / 22.0
        kx = 31.5 + 5.5 * math.sin(t * math.pi * 1.65)
        body_r = 4.2 * math.sin(math.pi * (0.18 + 0.72 * (1.0 - t)))
        if y >= 25:
            body_r = (y - 23) * 1.3  # flared twin tail fin at bottom!
        for x in range(int(kx - body_r - 2), int(kx + body_r + 3)):
            dist = abs(x - kx)
            if dist <= body_r:
                if y >= 25 and dist < 1.2:
                    continue  # forked koi tail notch
                if dist > body_r - 1.0:
                    c.set(x, y, R("maple", 2))
                elif x < kx - 0.5:
                    c.set(x, y, R("white", 6) if (y in (11, 12, 17)) else R("pink", 5))
                elif (x + y) % 4 == 0:
                    c.set(x, y, R("orange", 5))  # golden-pink koi markings
                else:
                    c.set(x, y, R("pink", 4 if y < 18 else 3))
        # Flowing pectoral fins around y=13..17
        if 13 <= y <= 16:
            c.hline(int(kx - body_r - 3), int(kx - body_r), y, R("pink", 5 if y == 13 else 4))
            c.hline(int(kx + body_r), int(kx + body_r + 3), y + 1, R("pink", 4))
    # Bright koi eyes & whisker sparkles at head (y=7..9)
    c.set(29, 8, R("glass", 6))
    c.set(34, 8, R("glass", 6))
    for sx, sy in ((21, 10), (41, 12), (22, 21), (42, 23), (31, 3)):
        c.fill_rect(sx, sy, 2, 2, R("glass", 6) if sx % 2 else R("pink", 5))
    return c.im


# ===========================================================================
# 2. CYBERPUNK VEHICLES & TRANSIT (12 — TRUE 3/4 TOP-DOWN URBAN FLEET!)
# ===========================================================================
def _veh_shadow(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    shift_r: int = 1,
    glow_spans: tuple[tuple[int, int, str], ...] = (),
) -> None:
    """Grounded 2-tone wet-slate contact shadow with optional wet-asphalt neon underglow."""
    for y in range(y0, y1 + 1):
        inset_l = 2 if y in (y0, y1) else (1 if y == y0 + 1 else 0)
        inset_r = 2 if y == y0 else (1 if y == y1 else 0)
        xl = x0 + inset_l
        xr = x1 - inset_r + shift_r
        for x in range(xl, xr + 1):
            is_edge = (y in (y0, y1)) or (x in (xl, xr))
            c.set(x, y, R("wetslate", 1 if is_edge else 0))
    for gx0, gx1, gramp in glow_spans:
        if y0 + 1 <= y1:
            c.hline(gx0, gx1, y0 + 1, R(gramp, 4))
        if y0 + 2 <= y1:
            c.hline(gx0 + 1, gx1 - 1, y0 + 2, R(gramp, 2))


def _draw_veh_wheel(
    c: Canvas, cx: int, cy: int, radius: int = 4, rim_ramp: str = "cyan"
) -> None:
    """Crisp 3/4 wheel with concave ink[0] wheel-well arch, wetslate tire sheen & glowing neon rim."""
    for y in range(cy - radius - 1, cy + 2):
        for x in range(cx - radius - 1, cx + radius + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (radius + 1) ** 2 + 1 and y <= cy + 1:
                c.set(x, y, R("ink", 0))
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > radius * radius + 1:
                continue
            if radius >= 3 and abs(dx) == radius and abs(dy) == radius:
                continue
            if d2 >= (radius - 1) ** 2:
                # Vulcanized rubber tire tread (sunlit top-left shoulder)
                if dy < 0 and dx <= 0:
                    c.set(x, y, R("wetslate", 3))
                elif dy <= 0:
                    c.set(x, y, R("wetslate", 1))
                else:
                    c.set(x, y, R("ink", 0))
            else:
                # Glowing neon outer rim ring + metallic center hub
                if dx == 0 and dy == 0:
                    c.set(x, y, R("vsteel", 7))
                elif abs(dx) + abs(dy) == 1:
                    c.set(x, y, R(rim_ramp, 6 if dy <= 0 else 5))
                else:
                    c.set(x, y, R(rim_ramp, 5 if dy <= 0 else 3))


def _draw_hubless_wheel(
    c: Canvas, cx: int, cy: int, radius: int = 5, rim_ramp: str = "cyan"
) -> None:
    """Wide cyberpunk hubless orbital motorcycle tire with hollow dark center & electric neon rim."""
    for y in range(cy - radius - 1, cy + 1):
        for x in range(cx - radius - 1, cx + radius + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (radius + 1) ** 2 and y <= cy:
                c.set(x, y, R("ink", 0))
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > radius * radius + 1:
                continue
            if abs(dx) == radius and abs(dy) >= radius - 1:
                continue
            if abs(dy) == radius and abs(dx) >= radius - 1:
                continue
            if d2 >= 14:
                # Wide fat superbike tire rubber
                if dy < 0 and dx <= 0:
                    c.set(x, y, R("wetslate", 3))
                elif dy <= 0:
                    c.set(x, y, R("wetslate", 1))
                else:
                    c.set(x, y, R("ink", 0))
            elif d2 >= 5:
                # Bright glowing orbital neon rim ring!
                c.set(x, y, R(rim_ramp, 7 if (dx + dy <= 0) else 5))
            else:
                # Hollow hubless center void!
                c.set(x, y, R("wetslate", 0) if (dx == 0 and dy == 0) else R("ink", 0))


def _draw_spinner_hover_pod(c: Canvas, x0: int, y0: int, w: int = 12) -> None:
    """3/4 shrouded Blade-Runner vectored hover-thruster nacelle with cyan louver glow."""
    x1 = x0 + w - 1
    # 1. 3/4 Angled Top Armor Shoulder of Hover Pod (y0 .. y0+2)
    for y in range(y0, y0 + 3):
        inset = 1 if y == y0 else 0
        for x in range(x0 + inset, x1 - inset + 1):
            if y == y0 or x in (x0 + inset, x1 - inset):
                c.set(x, y, R("ink", 0))
            elif y == y0 + 2:
                c.set(x, y, R("vsteel", 6))  # crisp 3/4 pod chine bevel
            else:
                c.set(x, y, R("vibushi", 5 if x < x0 + w // 2 else 4))
    # 2. Shrouded Vectored Thruster Face & Glowing Cyan Louvers (y0+3 .. y0+8)
    for y in range(y0 + 3, y0 + 9):
        inset = 1 if y == y0 + 8 else 0
        for x in range(x0 + inset, x1 - inset + 1):
            if x in (x0 + inset, x1 - inset) or y == y0 + 8:
                c.set(x, y, R("ink", 0))
            elif y == y0 + 4 and x0 + 2 <= x <= x1 - 2:
                c.set(x, y, R("white", 7) if x % 3 == 0 else R("cyan", 7))
            elif y == y0 + 5 and x0 + 2 <= x <= x1 - 2:
                c.set(x, y, R("cyan", 5) if (x - x0) % 2 == 0 else R("ink", 1))
            elif y == y0 + 6 and x0 + 2 <= x <= x1 - 2:
                c.set(x, y, R("teal", 4))
            else:
                c.set(x, y, R("wetslate", 2 if y == y0 + 3 else 1))


def build_spinner_police_r() -> Image.Image:
    """cp-v1-prop-spinner-police-r.png (4x2, 64x32): 3/4 right-facing NCPD hover-spinner."""
    c = Canvas(64, 32)
    _veh_shadow(
        c, 3, 26, 60, 30, shift_r=1,
        glow_spans=((8, 18, "cyan"), (44, 54, "cyan")),
    )

    # 1. 5px 3/4 Rear Turbine Deck Top Plane (x=4..16, y=10..14) + Sloped Rear Louver Glass (x=14..18, y=4..13)
    for y in range(10, 15):
        xl = 5 if y == 10 else 4
        for x in range(xl, 17):
            if y == 10 or x == xl:
                c.set(x, y, R("ink", 0))
            elif y == 14:
                c.set(x, y, R("wetslate", 6))  # crisp 3/4 top-to-side chine bevel
            elif 7 <= x <= 12 and y in (11, 12):
                c.set(x, y, R("cyan", 5) if (x == 7 and y == 12) else R("ink", 1))
            else:
                c.set(x, y, R("vblue", 4 if y <= 12 else 3))
    c.set(4, 11, R("red", 5))  # far-side rear corner strobe peek

    # Sloped 3/4 rear armored louver backlight (x=14..18, y=4..13)
    for y in range(4, 14):
        xl = max(13, 17 - (y - 4) // 2)
        xr = 18
        for x in range(xl, xr + 1):
            if x == xl or y == 4:
                c.set(x, y, R("ink", 0))
            elif y % 2 == 0:
                c.set(x, y, R("vglass", 4 if x == xl + 1 else 2))
            else:
                c.set(x, y, R("wetslate", 2))

    # 2. 8px 3/4 White Armored Canopy / Roof Top Plane (x=17..41, y=3..10 -> exact 8px!)
    for y in range(3, 11):
        xl = 18 if y == 3 else 17
        xr = 40 if y == 3 else 41
        for x in range(xl, xr + 1):
            if y == 3 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 10:
                c.set(x, y, R("white", 7))  # crisp near-side roof drip-rail bevel!
            elif y == 4:
                c.set(x, y, R("white", 6))
            elif x in (23, 36) and 5 <= y <= 8:
                c.set(x, y, R("coolwhite", 4))  # armored roof panel seam
            else:
                c.set(x, y, R("coolwhite", 6 if (x < 34 and y <= 7) else 5))

    # 3D Transverse Red / White / Cyan Holo-Beacon Bar ON the 3/4 Roof Top Plane (x=26..33, y=2..9)
    # Matches -n 1:1 (90-deg CCW rotation of -n's left=RED, center=WHITE, right=CYAN -> north=CYAN, mid=WHITE, south=RED)
    c.stroke_rect(27, 2, 6, 8, R("ink", 0))
    # Far/North pod: glowing Cyan holo-beacon (y=3..4)
    c.fill_rect(28, 3, 4, 2, R("cyan", 6))
    c.hline(28, 30, 3, R("cyan", 7))
    # Center flash core: bright White + chrome bridge (y=5)
    c.hline(28, 31, 5, R("vsteel", 5))
    c.hline(29, 30, 5, R("white", 7))
    # Near/South pod: glowing Red holo-beacon (y=6..8)
    c.fill_rect(28, 6, 4, 3, R("red", 5))
    c.hline(28, 30, 6, R("red", 6))
    c.set(29, 7, R("white", 7))

    # 3. 3/4 Raked Panoramic Ballistic Windshield (x=41..49, y=4..15)
    for y in range(4, 16):
        wx0 = 41 + max(0, (y - 10))
        wx1 = min(49, 42 + (y - 4))
        for x in range(wx0, wx1 + 1):
            if x == wx1 or (y == 4 and x >= 41) or (x == wx0 and y >= 11):
                c.set(x, y, R("ink", 0))
            else:
                diag = (x - 41) + (y - 4)
                c.set(x, y, R("vglass", 7 if diag in (4, 5) else (5 if diag in (6, 10) else 2)))

    # 4. 5px 3/4 Twin Front Spinner Nose Prongs / Hood Top Plane (x=46..61, y=11..15 -> exact 5px!)
    # Far (north) spinner prong top plane (y=10 outline, y=11..12 top surface, x=48..59)
    c.hline(48, 58, 10, R("ink", 0))
    for y in range(11, 13):
        for x in range(48, 60):
            if x == 59:
                c.set(x, y, R("ink", 0))
            elif x == 57 and y == 11:
                c.set(x, y, R("cyan", 7))  # north prong sensor tip
            else:
                c.set(x, y, R("vblue", 5 if y == 11 else 4))
    # Central recessed split-spinner intake channel (y=13, x=48..58)
    for x in range(48, 59):
        c.set(x, 13, R("cyan", 6) if x in (53, 54) else R("ink", 0 if x >= 56 else 1))
    c.hline(58, 60, 13, R("ink", 0))

    # Near (south) spinner prong top plane (y=14..15, x=46..61)
    for x in range(46, 62):
        if x == 61:
            c.set(x, 14, R("ink", 0))
            c.set(x, 15, R("ink", 0))
        else:
            c.set(x, 14, R("vblue", 5 if x < 58 else 6))
            c.set(x, 15, R("wetslate", 6) if x < 56 else R("vsteel", 6))  # crisp 3/4 prong bevel!

    # 5. Near-Side Armored Greenhouse Windows (x=17..46, y=11..16)
    c.hline(17, 46, 11, R("ink", 0))
    for y in range(12, 17):
        for x in range(17, 47):
            if x in (17, 30, 31, 46):
                c.set(x, y, R("ink", 0 if x in (17, 46) else 1))
            else:
                diag = (x - 17) + (y - 12)
                c.set(x, y, R("vglass", 6 if diag in (4, 15) else (4 if diag in (5, 16) else 1)))
    # Side thruster mirror
    c.fill_rect(44, 15, 3, 2, R("vsteel", 5))

    # 6. Lower Armored Chassis, White NCPD Door Livery & Twin Head/Tail Lamps (x=3..61, y=15..25)
    for y in range(15, 26):
        xl = 3
        xr = 60 if y == 25 else 61
        for x in range(xl, xr + 1):
            if y == 15 and x >= 17:
                continue
            if y == 16 and 17 <= x <= 46:
                continue
            if x in (xl, xr) or y == 25:
                c.set(x, y, R("ink", 0))
            elif 22 <= x <= 43 and 17 <= y <= 23:
                # High-contrast white police door livery matching -n!
                if x in (22, 43):
                    c.set(x, y, R("ink", 0))
                elif x == 31:
                    c.set(x, y, R("coolwhite", 2))
                elif y == 17:
                    c.set(x, y, R("white", 7))
                else:
                    c.set(x, y, R("coolwhite", 5 if y <= 20 else 4))
            elif y == 17:
                c.set(x, y, R("wetslate", 5))
            elif y == 24 and 20 <= x <= 43:
                c.set(x, y, R("cyan", 4))  # subtle police sill conduit glow
            else:
                c.set(x, y, R("vblue", 2) if y <= 20 else R("wetslate", 1))

    # Gold & Cobalt NCPD Shield Star on front white door (x=34..37, y=19..22)
    c.fill_rect(34, 19, 4, 4, R("vblue", 4))
    c.fill_rect(35, 20, 2, 2, R("amber", 6))
    c.set(35, 20, R("yellow", 7))

    # Rear crimson/magenta LED tail-bar + Front twin cyan/white laser headlamps
    c.fill_rect(3, 16, 3, 4, R("red", 5))
    c.set(4, 17, R("magenta", 6))
    c.fill_rect(58, 17, 3, 3, R("cyan", 7))
    c.set(59, 18, R("white", 7))
    c.hline(57, 60, 22, R("cyan", 5))

    # 7. Front & Rear Shrouded Vectored Hover-Thruster Pods (matching -n 1:1!)
    _draw_spinner_hover_pod(c, 7, 18, w=12)
    _draw_spinner_hover_pod(c, 44, 18, w=12)
    return c.im


def build_spinner_police_n() -> Image.Image:
    """cp-v1-prop-spinner-police-n.png (2x3, 32x48): 3/4 south-facing NCPD hover-spinner."""
    c = Canvas(32, 48)
    _veh_shadow(
        c, 2, 41, 29, 46, shift_r=1,
        glow_spans=((3, 9, "cyan"), (22, 28, "cyan")),
    )

    # 1. 3/4 Rear Turbine Deck Top Plane peeking at top (x=4..27, y=4..10)
    for y in range(4, 11):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        xl, xr = 4 + inset, 27 - inset
        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y in (6, 8) and (7 <= x <= 11 or 20 <= x <= 24):
                c.set(x, y, R("ink", 1))
            elif y == 7 and x in (8, 23):
                c.set(x, y, R("cyan", 5))
            else:
                c.set(x, y, R("vblue", 4 if x < 18 else 3))

    # 2. Broad 3/4 White Armored Canopy Roof Plane (x=3..28, y=11..22 -> 12px!)
    for y in range(11, 23):
        for x in range(3, 29):
            if y == 11 or x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y in (12, 22):
                c.set(x, y, R("white", 7 if y == 22 else 6))
            else:
                c.set(x, y, R("coolwhite", 6 if x < 19 else 5))

    # Full-width 3D Red / White / Cyan Police Holo-Beacon Bar on Roof (x=6..25, y=14..18)
    c.stroke_rect(6, 14, 20, 5, R("ink", 0))
    c.fill_rect(7, 15, 7, 3, R("red", 5))
    c.hline(8, 12, 15, R("red", 6))
    c.set(8, 16, R("white", 7))
    c.fill_rect(14, 15, 4, 3, R("white", 7))
    c.fill_rect(18, 15, 7, 3, R("cyan", 6))
    c.hline(19, 23, 15, R("cyan", 7))

    # 3. Raked Panoramic Ballistic Windshield + White Shoulder Cheeks (y=23..30)
    c.stroke_rect(3, 23, 26, 8, R("ink", 0))
    draw_glass_pane(c, 5, 24, 26, 29, tint="vglass", bright=True)
    c.vline(4, 24, 29, R("coolwhite", 5))
    c.vline(27, 24, 29, R("coolwhite", 4))
    # Side mirrors
    c.fill_rect(1, 26, 2, 3, R("vsteel", 5))
    c.fill_rect(29, 26, 2, 3, R("vsteel", 4))

    # 4. Twin Split Spinner Nose Prongs & Flared Vectored Hover Pods (y=31..43)
    for y in range(31, 41):
        for x in range(3, 29):
            if 14 <= x <= 17:
                # Deep central split spinner intake channel!
                if y == 31:
                    c.set(x, y, R("ink", 0))
                elif y in (34, 36) and x in (15, 16):
                    c.set(x, y, R("cyan", 5))
                else:
                    c.set(x, y, R("ink", 0 if y >= 38 else 1))
            elif x in (3, 13, 18, 28):
                c.set(x, y, R("ink", 0))
            elif y == 31:
                c.set(x, y, R("wetslate", 6))
            elif y == 39:
                c.set(x, y, R("vsteel", 6))  # prong nose bevel
            else:
                c.set(x, y, R("vblue", 4 if x < 14 else 3))

    # NCPD Gold/Blue nose badge on left prong
    c.fill_rect(9, 34, 3, 2, R("amber", 6))

    # Flared Left & Right Vectored Hover-Thruster Pods (x=1..8 and x=23..30, y=34..43)
    for px0 in (1, 23):
        c.stroke_rect(px0, 34, 8, 9, R("ink", 0))
        c.hline(px0 + 1, px0 + 6, 35, R("vibushi", 5))
        c.hline(px0 + 1, px0 + 6, 36, R("vsteel", 6))
        c.fill_rect(px0 + 1, 37, 6, 5, R("wetslate", 1))
        c.hline(px0 + 1, px0 + 6, 38, R("cyan", 7))
        c.set(px0 + 2, 38, R("white", 7))
        c.hline(px0 + 1, px0 + 6, 40, R("cyan", 6))

    # Center recessed chin splitter & twin headlamps (y=40..43)
    c.fill_rect(9, 40, 14, 4, R("ink", 0))
    c.fill_rect(9, 40, 4, 2, R("cyan", 7))
    c.set(10, 40, R("white", 7))
    c.fill_rect(19, 40, 4, 2, R("cyan", 7))
    c.set(20, 40, R("white", 7))
    c.fill_rect(14, 41, 4, 2, R("coolwhite", 6))
    c.hline(10, 21, 42, R("cyan", 5))
    return c.im


def build_cyber_taxi_r() -> Image.Image:
    """cp-v1-prop-cyber-taxi-r.png (4x2, 64x32): 3/4 right-facing checker neon cyber-taxi."""
    c = Canvas(64, 32)
    _veh_shadow(
        c, 3, 26, 60, 30, shift_r=1,
        glow_spans=((20, 43, "cyan"),),
    )

    # 1. 5px 3/4 Yellow Trunk Top Plane (x=4..16, y=11..15 -> exact 5px!)
    for y in range(11, 16):
        xl = 5 if y == 11 else 4
        for x in range(xl, 17):
            if y == 11 or x == xl:
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("yellow", 6))  # crisp 3/4 trunk chine bevel!
            else:
                c.set(x, y, R("yellow", 5 if y <= 13 else 4))
    c.set(4, 12, R("red", 5))  # far-side rear taillight corner peek

    # Sloped 3/4 Rear Windshield (x=14..18, y=5..14)
    for y in range(5, 15):
        xl = max(14, 18 - (y - 5) // 2)
        for x in range(xl, 19):
            if x == xl or y == 5:
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, R("vglass", 5 if x == xl + 1 else 2))

    # 2. 8px 3/4 Yellow Roof Top Plane (x=17..41, y=4..11 -> exact 8px!)
    for y in range(4, 12):
        xl = 18 if y == 4 else 17
        xr = 40 if y == 4 else 41
        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 11:
                c.set(x, y, R("yellow", 7))  # crisp near-side roof drip-rail bevel!
            elif y == 5:
                c.set(x, y, R("yellow", 6))
            elif y == 8 and 20 <= x <= 38:
                c.set(x, y, R("yellow", 4))  # subtle stamped roof rib
            else:
                c.set(x, y, R("yellow", 5 if x < 34 else 4))

    # 3D Glowing Cyan/White/Magenta Holo-Taxi Roof Sign (x=24..35, y=1..6, seated onto 3/4 roof!)
    c.fill_rect(24, 5, 12, 2, R("ink", 0))
    c.hline(25, 34, 6, R("vsteel", 4))  # 3/4 roof mounting plinth
    c.stroke_rect(25, 1, 10, 5, R("ink", 0))
    c.hline(26, 33, 2, R("cyan", 7))    # 3/4 top holo bevel
    c.fill_rect(26, 3, 8, 2, R("cyan", 6))
    c.hline(27, 32, 3, R("white", 7))   # crisp glowing TAXI core bar
    c.vline(25, 3, 4, R("magenta", 6))  # neon magenta end pips matching -n!
    c.vline(34, 3, 4, R("magenta", 6))

    # 3. 3/4 Raked Panoramic Front Windshield (x=41..49, y=5..15)
    for y in range(5, 16):
        wx0 = 41 + max(0, (y - 11))
        wx1 = min(49, 42 + (y - 5))
        for x in range(wx0, wx1 + 1):
            if x == wx1 or (y == 5 and x >= 41) or (x == wx0 and y >= 12):
                c.set(x, y, R("ink", 0))
            else:
                diag = (x - 41) + (y - 5)
                c.set(x, y, R("vglass", 7 if diag in (3, 4) else (5 if diag in (5, 9) else 2)))

    # 4. 5px 3/4 Yellow Hood Top Plane (x=46..60, y=11..15 -> exact 5px!)
    for y in range(11, 16):
        xl = 48 if y <= 13 else 46
        xr = 58 if y == 11 else (59 if y in (12, 13) else 60)
        for x in range(xl, xr + 1):
            if y == 11 or x == xr:
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("yellow", 7 if x < 57 else 6))  # crisp 3/4 hood chine bevel!
            elif y == 13 and 51 <= x <= 56:
                c.set(x, y, R("yellow", 4))  # subtle hood power crease
            else:
                c.set(x, y, R("yellow", 6 if y == 12 else 5))
    c.set(59, 12, R("cyan", 6))  # far-side headlamp corner peek

    # 5. Near-Side Greenhouse Windows (x=17..46, y=12..16)
    c.hline(17, 46, 12, R("ink", 0))
    for y in range(13, 17):
        for x in range(17, 47):
            if x in (17, 30, 31, 46):
                c.set(x, y, R("ink", 0 if x in (17, 46) else 1))
            else:
                diag = (x - 17) + (y - 13)
                c.set(x, y, R("vglass", 6 if diag in (4, 14) else (4 if diag == 5 else 1)))
    c.fill_rect(44, 15, 3, 2, R("yellow", 5))  # yellow side mirror

    # 6. Lower Taxi Body, Black/Yellow Checker Beltline & Bumpers (x=3..60, y=16..25)
    for y in range(16, 26):
        for x in range(3, 61):
            if y == 16 and 17 <= x <= 46:
                continue
            if x in (3, 60) or y == 25:
                c.set(x, y, R("ink", 0))
            elif y == 17 and 11 <= x <= 49:
                c.set(x, y, R("ink", 0) if ((x // 2) % 2 == 0) else R("white", 7))
            elif y == 18 and 11 <= x <= 49:
                c.set(x, y, R("yellow", 6) if ((x // 2) % 2 == 0) else R("ink", 0))
            elif y == 24 and 21 <= x <= 42:
                c.set(x, y, R("cyan", 5))  # neon cyan rocker accent!
            else:
                c.set(x, y, R("yellow", 4 if y <= 20 else (3 if y <= 22 else 2)))

    # Door shutlines, handle, rugged black bumper guards, headlamps & amber fog lamp
    c.vline(30, 19, 23, R("yellow", 1))
    c.vline(45, 19, 23, R("yellow", 1))
    c.hline(32, 34, 20, R("ink", 0))
    c.fill_rect(3, 20, 4, 5, R("vibushi", 1))
    c.fill_rect(57, 20, 4, 5, R("vibushi", 1))
    c.fill_rect(3, 17, 3, 3, R("red", 5))
    c.set(4, 18, R("magenta", 6))
    c.fill_rect(57, 17, 3, 3, R("cyan", 7))
    c.set(58, 18, R("white", 7))
    c.set(58, 21, R("amber", 6))  # amber fog lamp matching -n!

    # Neon Cyan Rim Accents on Both Wheels!
    _draw_veh_wheel(c, cx=15, cy=25, radius=4, rim_ramp="cyan")
    _draw_veh_wheel(c, cx=48, cy=25, radius=4, rim_ramp="cyan")
    return c.im


def build_cyber_taxi_n() -> Image.Image:
    """cp-v1-prop-cyber-taxi-n.png (2x3, 32x48): 3/4 south-facing checker neon cyber-taxi."""
    c = Canvas(32, 48)
    _veh_shadow(
        c, 3, 41, 28, 46, shift_r=1,
        glow_spans=((9, 22, "cyan"),),
    )

    # 1. 3/4 Yellow Rear Trunk Deck peeking at top (x=4..27, y=4..10)
    for y in range(4, 11):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        xl, xr = 4 + inset, 27 - inset
        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, R("yellow", 5 if x < 18 else 4))

    # 2. Broad 3/4 Yellow Roof Top Plane (x=3..28, y=11..22)
    for y in range(11, 23):
        for x in range(3, 29):
            if y == 11 or x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y in (12, 22):
                c.set(x, y, R("yellow", 7 if y == 22 else 6))
            else:
                c.set(x, y, R("yellow", 5 if x < 19 else 4))

    # 3D Glowing Cyan/White/Magenta Holo-Taxi Sign on Roof (x=9..22, y=13..18 -> matches -r 1:1!)
    c.stroke_rect(9, 13, 14, 6, R("ink", 0))
    c.hline(10, 21, 14, R("cyan", 7))
    c.fill_rect(10, 15, 12, 3, R("cyan", 6))
    c.hline(12, 19, 16, R("white", 7))
    c.vline(10, 15, 17, R("magenta", 6))
    c.vline(21, 15, 17, R("magenta", 6))

    # 3. Raked Panoramic Front Windshield + Yellow Mirrors (y=23..30)
    c.stroke_rect(4, 23, 24, 8, R("ink", 0))
    draw_glass_pane(c, 5, 24, 26, 29, tint="vglass", bright=True)
    c.fill_rect(1, 26, 3, 3, R("yellow", 5))
    c.fill_rect(28, 26, 3, 3, R("yellow", 4))

    # 4. 3/4 Yellow Hood Top Plane + 2-Row Black/White/Yellow Checker Brow (x=3..28, y=31..38)
    for y in range(31, 39):
        for x in range(3, 29):
            if x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y == 31:
                c.set(x, y, R("yellow", 6))
            elif y == 37 and 5 <= x <= 26:
                c.set(x, y, R("ink", 0) if ((x // 2) % 2 == 0) else R("white", 7))
            elif y == 38 and 5 <= x <= 26:
                c.set(x, y, R("yellow", 6) if ((x // 2) % 2 == 0) else R("ink", 0))
            else:
                c.set(x, y, R("yellow", 5 if x < 18 else 4))

    # 5. Rugged Front Bumper, Twin Cyan Headlamps, Amber Fog Lamps & Cyan-Rimmed Tires (y=39..44)
    c.fill_rect(3, 39, 26, 5, R("vibushi", 1))
    c.hline(3, 28, 43, R("ink", 0))
    c.fill_rect(5, 39, 5, 2, R("cyan", 7))
    c.set(6, 39, R("white", 7))
    c.fill_rect(22, 39, 5, 2, R("cyan", 7))
    c.set(23, 39, R("white", 7))
    c.set(6, 41, R("amber", 6))
    c.set(25, 41, R("amber", 6))
    c.fill_rect(13, 40, 6, 2, R("white", 6))
    c.hline(10, 21, 42, R("cyan", 5))
    # Front tires with neon cyan outer rim glints
    c.fill_rect(3, 41, 4, 4, R("ink", 0))
    c.vline(3, 41, 43, R("cyan", 6))
    c.fill_rect(25, 41, 4, 4, R("ink", 0))
    c.vline(28, 41, 43, R("cyan", 6))
    return c.im


def build_neon_coupe_r() -> Image.Image:
    """cp-v1-prop-neon-coupe-r.png (4x2, 64x32): 3/4 right-facing crimson street coupe."""
    c = Canvas(64, 32)
    _veh_shadow(
        c, 2, 26, 61, 30, shift_r=1,
        glow_spans=((10, 54, "magenta"),),
    )

    # 1. 5px 3/4 Louvered Rear Engine Deck (x=3..17, y=11..15) + 3D Transverse GT Wing (x=3..9, y=6..13)
    for y in range(11, 16):
        xl = 4 if y == 11 else 3
        for x in range(xl, 18):
            if y == 11 or x == xl:
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("red", 6))
            elif x in (9, 12, 15) and y <= 14:
                c.set(x, y, R("ink", 1))
            else:
                c.set(x, y, R("red", 5 if y <= 13 else 4))

    # 3D Transverse Crimson GT Spoiler Wing spanning across rear deck (x=3..9, y=6..13)
    c.vline(5, 9, 12, R("ink", 0))
    c.vline(8, 10, 14, R("ink", 0))
    c.stroke_rect(2, 6, 8, 5, R("ink", 0))
    c.fill_rect(3, 7, 6, 3, R("red", 5))
    c.hline(3, 8, 9, R("red", 6))

    # 2. 7px 3/4 Dark-Carbon Targa Roof Top Plane (x=17..40, y=5..11)
    for y in range(5, 12):
        xl = 18 if y == 5 else 17
        xr = 39 if y == 5 else 40
        for x in range(xl, xr + 1):
            if y == 5 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 11:
                c.set(x, y, R("vibushi", 6))
            elif y == 6:
                c.set(x, y, R("vibushi", 5))
            else:
                c.set(x, y, R("vibushi", 4 if x < 32 else 3))

    # 3. 3/4 Raked Front Windshield (x=40..50, y=6..15)
    for y in range(6, 16):
        wx0 = 40 + max(0, (y - 11))
        wx1 = min(50, 41 + (y - 6))
        for x in range(wx0, wx1 + 1):
            if x == wx1 or (y == 6 and x >= 40):
                c.set(x, y, R("ink", 0))
            else:
                diag = (x - 40) + (y - 6)
                c.set(x, y, R("vglass", 7 if diag in (3, 4) else (5 if diag == 8 else 2)))

    # 4. 5px 3/4 Sculpted Crimson NACA-Duct Hood Top Plane (x=46..61, y=11..15)
    for y in range(11, 16):
        xl = 48 if y <= 13 else 46
        xr = 59 if y == 11 else (60 if y in (12, 13) else 61)
        for x in range(xl, xr + 1):
            if y == 11 or x == xr:
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("red", 6))
            elif x in (53, 56) and y in (12, 13):
                c.set(x, y, R("ink", 0))  # twin NACA hood ducts matching -n!
            else:
                c.set(x, y, R("red", 5 if y <= 13 else 4))

    # 5. Side Slit Windows (x=18..46, y=12..16) & Crimson Side Body + Magenta Neon Sill (y=16..25)
    c.hline(17, 46, 12, R("ink", 0))
    for y in range(13, 17):
        for x in range(18, 47):
            if x in (18, 32, 46):
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, R("vglass", 5 if (x + y) % 7 == 0 else 2))

    for y in range(16, 26):
        for x in range(2, 62):
            if y == 16 and 18 <= x <= 45:
                continue
            if x in (2, 61) or y == 25:
                c.set(x, y, R("ink", 0))
            elif y == 18 and 25 <= x <= 57:
                c.set(x, y, R("magenta", 5))  # hot magenta racing pinstripe
            elif 21 <= x <= 24 and 18 <= y <= 22:
                c.set(x, y, R("magenta", 6) if x == 21 else R("ink", 0))  # side air-intake scoop
            elif y == 24 and 8 <= x <= 56:
                c.set(x, y, R("magenta", 6))  # neon pink underglow sill!
            else:
                c.set(x, y, R("red", 5 if y == 17 else (4 if y <= 20 else 2)))

    c.fill_rect(2, 17, 3, 3, R("magenta", 6))
    c.fill_rect(58, 17, 3, 3, R("cyan", 7))
    c.set(59, 18, R("white", 7))

    _draw_veh_wheel(c, cx=15, cy=25, radius=4, rim_ramp="magenta")
    _draw_veh_wheel(c, cx=48, cy=25, radius=4, rim_ramp="magenta")
    return c.im


def build_neon_coupe_n() -> Image.Image:
    """cp-v1-prop-neon-coupe-n.png (2x3, 32x48): 3/4 south-facing crimson street coupe."""
    c = Canvas(32, 48)
    _veh_shadow(
        c, 2, 41, 29, 46, shift_r=1,
        glow_spans=((7, 24, "magenta"),),
    )

    # 1. Wide GT Rear Spoiler Wing + Louvered Crimson Rear Engine Deck (x=3..28, y=3..11)
    c.stroke_rect(3, 3, 26, 3, R("ink", 0))
    c.hline(4, 27, 4, R("red", 6))
    for y in range(6, 12):
        for x in range(4, 28):
            if x in (4, 27):
                c.set(x, y, R("ink", 0))
            elif y in (7, 9) and 7 <= x <= 24:
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, R("red", 5 if x < 18 else 4))

    # 2. 3/4 Dark-Carbon Roof Top Plane (x=3..28, y=11..22)
    for y in range(11, 23):
        for x in range(3, 29):
            if y == 11 or x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y in (12, 22):
                c.set(x, y, R("vibushi", 6 if y == 22 else 5))
            else:
                c.set(x, y, R("vibushi", 4 if x < 19 else 3))

    # 3. Raked Front Windshield + Crimson Aero Mirrors (y=23..30)
    c.stroke_rect(3, 23, 26, 8, R("ink", 0))
    draw_glass_pane(c, 5, 24, 26, 29, tint="vglass", bright=True)
    c.fill_rect(1, 26, 2, 3, R("red", 5))
    c.fill_rect(29, 26, 2, 3, R("red", 4))

    # 4. 3/4 Crimson NACA-Duct Wedge Hood Plane (x=3..28, y=31..38)
    for y in range(31, 39):
        for x in range(3, 29):
            if x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y in (31, 38):
                c.set(x, y, R("red", 6))
            elif x in (8, 9, 22, 23) and y in (34, 35):
                c.set(x, y, R("ink", 0))
            else:
                c.set(x, y, R("red", 5 if x < 18 else 4))

    # 5. Laser Visor Lightbar, Splitter & Magenta-Rimmed Tires (y=39..44)
    c.fill_rect(3, 39, 26, 5, R("ink", 1))
    c.hline(4, 27, 39, R("magenta", 6))
    c.hline(5, 10, 40, R("cyan", 7))
    c.hline(21, 26, 40, R("cyan", 7))
    c.hline(6, 25, 42, R("magenta", 6))
    c.fill_rect(3, 41, 4, 4, R("ink", 0))
    c.vline(3, 41, 43, R("magenta", 6))
    c.fill_rect(25, 41, 4, 4, R("ink", 0))
    c.vline(28, 41, 43, R("magenta", 6))
    return c.im


def build_cyber_bike_r() -> Image.Image:
    """cp-v1-prop-cyber-bike-r.png (2x2, 32x32): 3/4 crimson superbike with hubless cyan-rimmed tires."""
    c = Canvas(32, 32)
    _veh_shadow(
        c, 2, 25, 29, 29, shift_r=1,
        glow_spans=((5, 11, "cyan"), (21, 27, "cyan")),
    )

    # 1. Wide Hubless Neon-Rimmed Superbike Tires (matching -n!)
    _draw_hubless_wheel(c, cx=7, cy=22, radius=5, rim_ramp="cyan")
    _draw_hubless_wheel(c, cx=24, cy=22, radius=5, rim_ramp="cyan")

    # 2. 4px 3/4 Crimson Rear Tail Cowling Top Plane (x=2..10, y=10..13) + Twin Exhausts
    for y in range(10, 18):
        xl = 3 if y in (10, 17) else 2
        xr = 10
        for x in range(xl, xr + 1):
            if y == 10 or x == xl:
                c.set(x, y, R("ink", 0))
            elif y == 13:
                c.set(x, y, R("crimson", 6))  # crisp 3/4 tail top-plane bevel!
            elif y < 13:
                c.set(x, y, R("red", 6 if y == 11 else 5))
            else:
                c.set(x, y, R("red", 4 if y <= 15 else 2))
    c.fill_rect(2, 12, 2, 2, R("magenta", 6))  # glowing tail LED
    c.hline(2, 5, 17, R("vsteel", 6))         # twin chrome exhaust pipe

    # 3. 4px 3/4 Contoured Dark Saddle Top Plane (x=10..16, y=13..17 — clearly visible from above!)
    c.stroke_rect(10, 12, 7, 6, R("ink", 0))
    c.hline(11, 15, 13, R("vibushi", 5))      # sunlit 3/4 seat top pad
    c.hline(11, 15, 14, R("vibushi", 4))
    c.hline(11, 15, 15, R("vibushi", 6))      # near-side seat bolster bevel!
    c.hline(11, 15, 16, R("wetslate", 2))

    # 4. 5px 3/4 Crimson Aerodynamic Fuel-Tank & Cowling Top Plane (x=16..28, y=9..14)
    for y in range(9, 15):
        xl = 17 if y == 9 else 16
        xr = min(28, 24 + (y - 9))
        for x in range(xl, xr + 1):
            if y == 9 or x == xr or (x == xl and y <= 11):
                c.set(x, y, R("ink", 0))
            elif y == 14:
                c.set(x, y, R("crimson", 6))  # crisp 3/4 tank/cowl chine bevel!
            elif x in (17, 18) and y == 11:
                c.set(x, y, R("cyan", 6))     # recessed tank-top digital HUD gauge (matches -n!)
            else:
                c.set(x, y, R("red", 6 if y <= 11 else 5))

    # 3/4 Clip-On Handlebars & Grips spanning north-to-south at cockpit neck (x=17..20)
    c.set(18, 8, R("ink", 0))
    c.set(19, 8, R("vsteel", 6))  # far handlebar grip
    c.set(19, 13, R("vsteel", 7)) # near handlebar bar-end
    c.set(18, 13, R("ink", 0))

    # 5. Raked 3/4 Cyan Bubble Windscreen (x=19..26, y=5..10)
    for y in range(5, 11):
        wx0 = 19 + (y - 5) // 2
        wx1 = min(26, 21 + (y - 5))
        for x in range(wx0, wx1 + 1):
            if x == wx1 or y == 5:
                c.set(x, y, R("ink", 0))
            elif x == wx0:
                c.set(x, y, R("cyan", 7))
            else:
                c.set(x, y, R("vglass", 6 if y <= 7 else 4))

    # 6. Lower Sculpted Crimson Fairing, Hub-Steer Swingarm & Laser Headlamp (x=10..29, y=15..21)
    for y in range(15, 22):
        xl = 10 if y >= 18 else 16
        xr = min(29, 27 + (y - 15))
        for x in range(xl, xr + 1):
            if x == xr or y == 21 or (x == xl and y >= 18):
                c.set(x, y, R("ink", 0))
            elif y == 20 and 12 <= x <= 21:
                c.set(x, y, R("vsteel", 5))   # hub-center steering arm!
            else:
                c.set(x, y, R("red", 4 if y <= 17 else 3))

    # Iconic capsule racing decals + twin cyan/white front headlamp + solid kickstand strut
    c.fill_rect(20, 16, 3, 2, R("amber", 6))
    c.fill_rect(23, 17, 2, 2, R("white", 7))
    c.fill_rect(27, 15, 3, 3, R("cyan", 7))
    c.set(28, 16, R("white", 7))
    for kx, ky in ((15, 22), (14, 23), (14, 24), (13, 25), (13, 26)):
        c.set(kx, ky, R("vsteel", 5))
        c.set(kx + 1, ky, R("ink", 0))
    return c.im


def build_cyber_bike_n() -> Image.Image:
    """cp-v1-prop-cyber-bike-n.png (1x2, 16x32): 3/4 south-facing crimson superbike."""
    c = Canvas(16, 32)
    _veh_shadow(
        c, 3, 26, 12, 30, shift_r=1,
        glow_spans=((5, 10, "cyan"),),
    )

    # 1. 3/4 Crimson Rear Tail Fin & Twin Exhausts peeking at top (x=4..11, y=3..7)
    c.stroke_rect(5, 3, 6, 5, R("ink", 0))
    c.fill_rect(6, 4, 4, 3, R("red", 5))
    c.hline(6, 9, 4, R("red", 6))
    c.set(4, 6, R("vsteel", 6))
    c.set(11, 6, R("vsteel", 6))

    # 2. 3/4 Contoured Dark Saddle Top Plane (x=4..11, y=7..10)
    c.stroke_rect(4, 7, 8, 4, R("ink", 0))
    c.fill_rect(5, 8, 6, 2, R("vibushi", 5))
    c.hline(5, 10, 9, R("vibushi", 4))

    # 3. 3/4 Crimson Fuel-Tank Top Crown + Wide Clip-On Handlebars (x=1..14, y=10..14)
    c.stroke_rect(4, 10, 8, 4, R("ink", 0))
    c.fill_rect(5, 11, 6, 2, R("red", 6))
    c.hline(7, 8, 11, R("cyan", 6))  # tank-top digital HUD gauge matching -r!
    c.hline(1, 14, 12, R("vsteel", 6))
    c.fill_rect(1, 11, 2, 3, R("ink", 0))
    c.fill_rect(13, 11, 2, 3, R("ink", 0))

    # 4. Raked Cyan Bubble Windscreen (x=4..11, y=14..18)
    c.stroke_rect(4, 14, 8, 5, R("ink", 0))
    draw_glass_pane(c, 5, 15, 10, 17, tint="vglass", bright=True)
    c.hline(5, 10, 15, R("cyan", 6))

    # 5. Sculpted Crimson Nose Cowling + Decals + Twin Cyan Headlamp (x=3..12, y=18..24)
    for y in range(18, 25):
        inset = 1 if y == 24 else 0
        for x in range(3 + inset, 13 - inset):
            if x in (3 + inset, 12 - inset) or y == 24:
                c.set(x, y, R("ink", 0))
            elif y == 18:
                c.set(x, y, R("crimson", 6))
            else:
                c.set(x, y, R("red", 6 if y <= 20 else 4))
    c.set(4, 20, R("amber", 6))
    c.set(11, 20, R("amber", 6))
    c.fill_rect(5, 21, 6, 2, R("cyan", 7))
    c.hline(6, 9, 21, R("white", 7))

    # 6. Wide Fat Hubless Neon-Cyan-Rimmed Front Tire + Crimson Fork Shrouds (x=3..12, y=23..29)
    c.fill_rect(4, 23, 8, 6, R("ink", 0))
    c.hline(5, 10, 29, R("ink", 0))
    c.fill_rect(6, 24, 4, 5, R("wetslate", 2))
    c.hline(6, 9, 24, R("wetslate", 3))
    c.vline(5, 24, 28, R("cyan", 7))
    c.vline(10, 24, 28, R("cyan", 6))
    # Sculpted crimson hub-steer side fork cheeks clasping wheel!
    c.vline(3, 23, 26, R("ink", 0))
    c.vline(4, 23, 26, R("red", 5))
    c.vline(11, 23, 26, R("red", 4))
    c.vline(12, 23, 26, R("ink", 0))
    return c.im


def build_trauma_van_r() -> Image.Image:
    """cp-v1-prop-trauma-van-r.png (5x2, 80x32): 3/4 armored med-evac van with roof crimson cross & beacons."""
    c = Canvas(80, 32)
    _veh_shadow(
        c, 4, 26, 77, 30, shift_r=1,
        glow_spans=((15, 23, "teal"), (57, 65, "teal")),
    )

    # 1. 10px 3/4 Armored White Roof Top Plane (x=5..60, y=2..11 -> exact 10px!)
    for y in range(2, 12):
        xl = 6 if y == 2 else 5
        xr = 59 if y == 2 else 60
        for x in range(xl, xr + 1):
            if y == 2 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 11:
                c.set(x, y, R("white", 7))  # crisp 1px near-side roof cant-rail bevel!
            elif y == 3:
                c.set(x, y, R("white", 6))
            else:
                c.set(x, y, R("coolwhite", 6 if (x < 46 and y <= 7) else 5))

    # Compact 3/4 Cryo-Filtration Roof Hatch behind cross (x=13..21, y=4..9 — matches -n roof peek!)
    c.stroke_rect(13, 4, 9, 6, R("coolwhite", 3))
    c.fill_rect(14, 5, 7, 4, R("vsteel", 5))
    c.hline(14, 20, 5, R("vsteel", 6))
    c.set(15, 7, R("teal", 5))

    # Foreshortened Crimson Medical Cross Painted ON the 10px 3/4 Roof Top Plane (x=25..39, y=3..10)
    # Matches trauma-van-n's roof medical cross 1:1!
    c.fill_rect(25, 3, 15, 7, R("white", 7))
    # Transverse vertical arm of cross (x=30..34, y=4..9 -> 5x6)
    c.fill_rect(30, 4, 5, 6, R("red", 4))
    # Longitudinal horizontal arm of cross (x=26..38, y=6..7 -> 13x2)
    c.fill_rect(26, 6, 13, 2, R("red", 4))
    c.hline(30, 33, 4, R("red", 5))
    c.hline(26, 37, 6, R("red", 5))

    # Red / White / Cyan Emergency Beacons ON the Roof Top Plane (matching -n 1:1!)
    # Front-brow full-width transverse strobe bar (x=53..59, y=1..10)
    c.stroke_rect(53, 1, 7, 10, R("ink", 0))
    c.fill_rect(54, 2, 5, 3, R("cyan", 6))    # north half: cyan
    c.hline(55, 57, 2, R("cyan", 7))
    c.hline(54, 58, 5, R("white", 7))         # center: white flash
    c.fill_rect(54, 6, 5, 4, R("red", 5))     # south half: red
    c.hline(55, 57, 6, R("red", 6))
    c.set(55, 7, R("white", 7))
    # Rear corner emergency beacons (x=6..10: north cyan y=2..4, south red y=8..10)
    c.stroke_rect(6, 1, 5, 4, R("ink", 0))
    c.fill_rect(7, 2, 3, 2, R("cyan", 7))
    c.stroke_rect(6, 7, 5, 4, R("ink", 0))
    c.fill_rect(7, 8, 3, 2, R("red", 5))

    # 2. 3/4 Sloped Armored Cab Windshield (x=60..70, y=3..12) & 5px Teal Armored Hood Top Plane (x=65..76, y=11..15)
    for y in range(3, 13):
        wx0 = 60 + max(0, (y - 9))
        wx1 = min(70, 61 + (y - 3))
        for x in range(wx0, wx1 + 1):
            if x == wx1 or (y == 3 and x >= 60):
                c.set(x, y, R("ink", 0))
            elif x == (wx0 + wx1) // 2 and 5 <= y <= 11:
                c.set(x, y, R("ink", 1))  # armored center windshield mullion
            else:
                diag = (x - 60) + (y - 3)
                c.set(x, y, R("vglass", 7 if diag in (4, 5) else (5 if diag in (6, 10) else 2)))

    # 5px 3/4 Sloped Teal Armored Hood Top Plane + Red Brow Pinstripe (x=65..76, y=11..15 -> matches -n!)
    c.hline(65, 72, 11, R("ink", 0))
    for y in range(12, 16):
        xl = 65
        xr = min(76, 73 + (y - 11))
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("red", 5))   # vermilion front nose pinstripe matching -n y=36!
            else:
                c.set(x, y, R("teal", 6 if y == 12 else 5))

    # 3. Side Trauma Med-Bay, Double Sliding Doors, Cab Window & Medical Livery (x=5..76, y=12..25)
    c.hline(5, 64, 12, R("ink", 0))
    for y in range(13, 26):
        xr = 76
        for x in range(5, xr + 1):
            if y <= 15 and x >= 65:
                continue
            if x in (5, xr) or y == 25:
                c.set(x, y, R("ink", 0))
            elif 52 <= x <= 62 and 13 <= y <= 17:
                # Armored cab door window separated from hood by crisp white A-pillar at x=63..64!
                if x in (52, 62) or y in (13, 17):
                    c.set(x, y, R("ink", 0))
                else:
                    c.set(x, y, R("vglass", 6 if (x + y) % 7 == 0 else 2))
            elif y == 19:
                c.set(x, y, R("red", 5) if (x % 7 < 5) else R("white", 7))
            elif y in (20, 21):
                c.set(x, y, R("teal", 5 if y == 20 else 4))
            elif y >= 23:
                c.set(x, y, R("wetslate", 2 if y == 23 else 1))
            else:
                c.set(x, y, R("coolwhite", 5 if y <= 15 else 4))

    # Side Red/White Medical Cross Emblem on rear med-bay panel (x=12..20, y=13..19)
    c.fill_rect(12, 13, 9, 6, R("white", 7))
    c.fill_rect(15, 14, 3, 5, R("red", 5))
    c.fill_rect(13, 15, 7, 2, R("red", 5))

    # Double Armored Trauma Bay Doors + Ballistic Viewports + Med-Ready LED (x=28..49, y=13..23)
    c.stroke_rect(28, 13, 22, 11, R("coolwhite", 2))
    c.vline(38, 13, 23, R("ink", 1))
    c.vline(39, 13, 23, R("coolwhite", 6))
    c.hline(32, 45, 13, R("emerald", 6))
    for vx in (31, 41):
        c.stroke_rect(vx, 14, 6, 4, R("ink", 0))
        c.fill_rect(vx + 1, 15, 4, 2, R("vglass", 4))
        c.set(vx + 1, 15, R("vglass", 6))

    # Cab side mirror, heavy front steel bull-bar, twin cyan headlamps, amber fog light & rear strobes
    c.fill_rect(64, 15, 3, 3, R("wetslate", 3))
    c.fill_rect(72, 16, 3, 3, R("cyan", 7))
    c.set(73, 17, R("white", 7))
    c.set(73, 21, R("amber", 6))
    c.stroke_rect(74, 17, 4, 8, R("ink", 0))
    c.vline(75, 18, 23, R("vsteel", 6))
    c.vline(76, 18, 23, R("vsteel", 4))
    c.fill_rect(5, 14, 2, 5, R("red", 5))

    _draw_veh_wheel(c, cx=19, cy=25, radius=4, rim_ramp="teal")
    _draw_veh_wheel(c, cx=61, cy=25, radius=4, rim_ramp="teal")
    return c.im


def build_trauma_van_n() -> Image.Image:
    """cp-v1-prop-trauma-van-n.png (2x3, 32x48): 3/4 south-facing armored med-evac van."""
    c = Canvas(32, 48)
    _veh_shadow(
        c, 2, 42, 29, 46, shift_r=1,
        glow_spans=((8, 23, "teal"),),
    )

    # Rear Cryo-Filtration Roof Hatch peeking at very top (x=11..20, y=2..4 — matches -r!)
    c.stroke_rect(11, 2, 10, 3, R("ink", 0))
    c.hline(12, 19, 3, R("vsteel", 6))

    # 1. Clean 3/4 Armored White Roof Top Plane (x=3..28, y=4..21 — zero noisy speckles!)
    for y in range(4, 22):
        for x in range(3, 29):
            if y == 4 or x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y == 5:
                c.set(x, y, R("white", 7))
            else:
                c.set(x, y, R("coolwhite", 6 if x < 19 else 5))

    # Bold Crimson Medical Cross on White Roof Pad (x=10..21, y=6..16)
    c.fill_rect(10, 6, 12, 11, R("white", 7))
    c.fill_rect(14, 7, 4, 9, R("red", 4))
    c.fill_rect(11, 10, 10, 3, R("red", 4))
    c.hline(14, 17, 7, R("red", 5))
    c.hline(11, 19, 10, R("red", 5))

    # Full-width Red / White / Cyan Emergency Strobe Bar at Roof Brow (x=4..27, y=18..21)
    c.stroke_rect(4, 18, 24, 4, R("ink", 0))
    c.fill_rect(5, 19, 8, 2, R("red", 5))
    c.hline(6, 11, 19, R("red", 6))
    c.fill_rect(13, 19, 6, 2, R("white", 7))
    c.fill_rect(19, 19, 8, 2, R("cyan", 6))
    c.hline(20, 25, 19, R("cyan", 7))

    # 2. Armored Ballistic Cab Windshield + Center Mullion + Side Floodlight Mirrors (y=22..30)
    c.stroke_rect(3, 22, 26, 9, R("ink", 0))
    draw_glass_pane(c, 5, 23, 26, 29, tint="vglass", bright=True)
    c.vline(15, 23, 29, R("ink", 1))
    c.vline(4, 23, 29, R("coolwhite", 5))
    c.vline(27, 23, 29, R("coolwhite", 4))
    c.fill_rect(1, 25, 2, 5, R("wetslate", 3))
    c.fill_rect(29, 25, 2, 5, R("wetslate", 2))

    # 3. 3/4 Sloped Teal Armored Hood + Vermilion Pinstripe (x=3..28, y=31..36 — matches -r!)
    for y in range(31, 37):
        for x in range(3, 29):
            if x in (3, 28):
                c.set(x, y, R("ink", 0))
            elif y == 31:
                c.set(x, y, R("teal", 6))
            elif y == 36:
                c.set(x, y, R("red", 5))
            else:
                c.set(x, y, R("teal", 5 if x < 18 else 4))

    # 4. Heavy Steel Bull-Bar, Twin Cyan Headlamps, Amber Fog Lights & Tires (y=37..44)
    c.fill_rect(3, 37, 26, 7, R("wetslate", 1))
    c.hline(3, 28, 43, R("ink", 0))
    c.fill_rect(4, 37, 5, 3, R("cyan", 7))
    c.set(5, 37, R("white", 7))
    c.fill_rect(23, 37, 5, 3, R("cyan", 7))
    c.set(24, 37, R("white", 7))
    c.stroke_rect(9, 37, 14, 6, R("vsteel", 5))
    c.hline(10, 21, 37, R("vsteel", 7))
    c.hline(10, 21, 40, R("vsteel", 4))
    c.set(6, 41, R("amber", 6))
    c.set(25, 41, R("amber", 6))
    c.fill_rect(3, 41, 4, 4, R("ink", 0))
    c.vline(3, 41, 43, R("teal", 5))
    c.fill_rect(25, 41, 4, 4, R("ink", 0))
    c.vline(28, 41, 43, R("teal", 5))
    return c.im


def build_corp_apc_r() -> Image.Image:
    """cp-v1-prop-corp-apc-r.png (5x2, 80x32): 3/4 matte stealth corporate tactical 6x6 APC."""
    c = Canvas(80, 32)
    _veh_shadow(c, 4, 26, 78, 30, shift_r=1)

    # 1. 9px 3/4 Faceted Stealth Slate Roof Deck (x=4..61, y=4..12)
    for y in range(4, 13):
        xl = 6 if y == 4 else (5 if y == 5 else 4)
        xr = 59 + (y - 4) // 3
        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                c.set(x, y, R("ink", 0))
            elif y == 12:
                c.set(x, y, R("vsteel", 5))  # crisp 3/4 armor roof-edge chine!
            elif y == 5:
                c.set(x, y, R("wetslate", 6))
            else:
                c.set(x, y, R("wetslate", 5 if (x < 46 and (x // 10) % 2 == 0) else 4))

    # Twin recessed troop hatches on 3/4 roof plane (x=12..22 and x=25..35, y=6..10)
    for hx in (12, 25):
        c.stroke_rect(hx, 6, 10, 5, R("ink", 1))
        c.fill_rect(hx + 1, 7, 8, 3, R("wetslate", 3))
        c.hline(hx + 1, hx + 8, 7, R("vsteel", 4))

    # 3D Remote Optical/Autocannon Turret seated ON the 3/4 roof deck (x=40..52, y=2..9)
    c.stroke_rect(40, 2, 11, 7, R("ink", 0))
    c.fill_rect(41, 3, 9, 3, R("vsteel", 5))
    c.hline(41, 49, 5, R("vsteel", 6))
    c.fill_rect(41, 6, 9, 2, R("wetslate", 3))
    c.hline(51, 57, 5, R("vsteel", 5))  # autocannon barrel
    c.hline(51, 57, 6, R("ink", 0))
    c.set(49, 6, R("red", 6))            # red laser targeter eye

    # 2. 3/4 Sloped Ballistic Glacis Nose & Armored Cyan HUD Visor (x=60..77, y=6..25)
    for y in range(6, 26):
        xr = min(77, 62 + (y - 6))
        for x in range(60, xr + 1):
            if x == xr or y == 25 or (y == 6 and x >= 60):
                c.set(x, y, R("ink", 0))
            elif 9 <= y <= 13 and 61 <= x <= xr - 2:
                c.set(x, y, R("cyan", 6 if y == 10 else 4))
            elif y <= 15:
                c.set(x, y, R("wetslate", 5 if x >= xr - 3 else 4))  # 3/4 sloped glacis top sheen
            else:
                c.set(x, y, R("wetslate", 2 if y < 21 else 1))

    # 3. Faceted Lower Side Armor Hull (x=4..60, y=13..25)
    c.hline(4, 60, 13, R("ink", 0))
    for y in range(14, 26):
        for x in range(4, 61):
            if x == 4 or y == 25:
                c.set(x, y, R("ink", 0))
            elif y == 18:
                c.set(x, y, R("vsteel", 4))  # armored mid-hull chine ridge
            elif y < 18:
                c.set(x, y, R("wetslate", 3))
            else:
                c.set(x, y, R("wetslate", 2 if y <= 22 else 1))

    # Glowing cyan sensor ports, side airlock door, yellow chevron & front battering-ram hazard teeth
    for sx in (14, 24, 34):
        c.fill_rect(sx, 15, 5, 2, R("cyan", 5))
    c.stroke_rect(43, 14, 12, 10, R("ink", 0))
    c.hline(45, 48, 19, R("vsteel", 5))
    for i in range(4):
        c.set(8 + i, 16 + i, R("amber", 6))
        c.set(8 + i, 23 - i, R("amber", 6))
    draw_hazard_stripe(c, 73, 20, 77, 24, period=4)
    c.fill_rect(73, 17, 3, 2, R("red", 6))
    c.fill_rect(4, 16, 2, 4, R("red", 5))

    _draw_veh_wheel(c, cx=15, cy=25, radius=4, rim_ramp="red")
    _draw_veh_wheel(c, cx=27, cy=25, radius=4, rim_ramp="red")
    _draw_veh_wheel(c, cx=61, cy=25, radius=4, rim_ramp="red")
    return c.im


def build_maglev_car() -> Image.Image:
    """cp-v1-prop-maglev-car.png (7x3, 112x48): 3/4 sleek cool-silver & cyan bullet maglev car."""
    c = Canvas(112, 48)
    _veh_shadow(
        c, 2, 42, 109, 46, shift_r=1,
        glow_spans=((10, 100, "cyan"),),
    )

    # 1. 3/4 Elevated Dark-Steel Maglev Guideway Beam + Glowing Cyan Stator Coils (x=1..110, y=37..44)
    for y in range(37, 45):
        for x in range(1, 111):
            if y in (37, 44) or x in (1, 110):
                c.set(x, y, R("ink", 0))
            elif y == 38:
                c.set(x, y, R("vsteel", 5))  # 3/4 guideway top flange!
            elif y == 39:
                c.set(x, y, R("vsteel", 3))
            elif y == 41 and (x % 6 in (1, 2, 3, 4)):
                c.set(x, y, R("cyan", 7 if (x % 6 in (2, 3)) else 5))  # glowing linear-induction coils!
            elif y == 42 and (x % 6 in (1, 2, 3, 4)):
                c.set(x, y, R("teal", 4))
            else:
                c.set(x, y, R("wetslate", 2 if y == 40 else 1))

    # 2. Left Inter-Car Accordion Gangway with 3/4 Ribbed Top Plane (x=2..7, y=7..36)
    for y in range(7, 37):
        for x in range(2, 8):
            if y in (7, 36) or x == 2:
                c.set(x, y, R("ink", 0))
            elif y <= 15:
                # 3/4 top bellows plane matching car roof depth!
                c.set(x, y, R("vibushi", 5 if (x % 2 == 1) else 3))
            else:
                c.set(x, y, R("vibushi", 2) if (x % 2 == 1) else R("ink", 1))

    # 3. 12px 3/4 Cool-Silver Aerodynamic Roof Top Deck (x=7..98, y=5..16 -> exact 12px!)
    for y in range(5, 17):
        xr = 90 + (y - 5) // 2 + (2 if y >= 11 else 0)
        for x in range(7, xr + 1):
            if y == 5 or x == 7 or x == xr:
                c.set(x, y, R("ink", 0))
            elif y == 6:
                # Far-side cyan power-conduit cant-rail!
                c.set(x, y, R("vsteel", 6) if (x % 12 == 0) else R("cyan", 5))
            elif y == 15:
                # Near-side glowing electric-cyan power-conduit cant-rail!
                c.set(x, y, R("cyan", 7 if (x % 8 < 3) else 6))
            elif y == 16:
                # Crisp 1px specular roof-shoulder bevel above side windows!
                c.set(x, y, R("white", 7))
            elif x in (14, 43, 77, 87) and 7 <= y <= 14:
                # Curved 3/4 barrel-vault aerodynamic panel seams
                c.set(x, y, R("vsteel", 4))
            elif y == 10 and x < 87:
                # Longitudinal rooftop HV power conduit spine connecting capacitor pods
                c.set(x, y, R("cyan", 5) if (x % 4 != 0) else R("vsteel", 6))
            elif y in (7, 8):
                c.set(x, y, R("coolwhite", 5))
            elif y in (9, 10, 11):
                c.set(x, y, R("white", 6) if x < 82 else R("coolwhite", 6))
            else:
                c.set(x, y, R("coolwhite", 5 if y == 12 else 4))

    # Two Recessed Dark HVAC / Superconducting Capacitor Pods INSET into the 12px Roof Deck (y=7..13)
    for px0 in (17, 51):
        pw = 22
        px1 = px0 + pw - 1
        # Recessed 3/4 roof well bezel (dark north/west shadow, bright south/east catch-light)
        c.hline(px0, px1, 7, R("ink", 0))
        c.vline(px0, 7, 13, R("ink", 0))
        c.hline(px0 + 1, px1, 13, R("white", 6))
        c.vline(px1, 8, 13, R("vsteel", 5))
        c.fill_rect(px0 + 1, 8, pw - 2, 5, R("wetslate", 1))
        # Left & Right recessed dark HVAC louver grilles
        for lx in range(px0 + 2, px0 + 8, 2):
            c.vline(lx, 9, 11, R("vsteel", 4))
            c.vline(lx + 12, 9, 11, R("vsteel", 4))
        # Central glowing cyan superconducting capacitor bank + amber HV insulator studs
        c.stroke_rect(px0 + 8, 8, 6, 5, R("ink", 0))
        c.fill_rect(px0 + 9, 9, 4, 3, R("cyan", 6))
        c.hline(px0 + 9, px0 + 12, 9, R("cyan", 7))
        c.set(px0 + 8, 10, R("amber", 6))
        c.set(px0 + 13, 10, R("amber", 6))

    # 4. 3/4 Aerodynamic Bullet Nose (x=89..109, y=11..37) & Sleek Side Body (x=7..89, y=17..37)
    c.hline(7, 89, 17, R("ink", 0))
    for y in range(11, 38):
        if y <= 16:
            x_start = 93 + (y - 11) // 2
        else:
            x_start = 7
        nose_t = max(0.0, (y - 8) / 21.0)
        xr = min(109, int(round(92 + 17 * math.sin(min(1.0, nose_t) * (math.pi / 2)))))
        if y >= 33:
            xr = 109 - (y - 33)
        for x in range(x_start, xr + 1):
            if x in (7, xr) or y == 37:
                c.set(x, y, R("ink", 0))
            elif x >= 90 and 12 <= y <= 24 and x <= xr - 2:
                # 3/4 Wrap-around aerodynamic bullet cockpit canopy glass!
                if x == 90 or y in (12, 24):
                    c.set(x, y, R("ink", 0))
                else:
                    diag = (x - 90) + (y - 12)
                    c.set(x, y, R("vglass", 7 if diag in (4, 5) else (5 if diag in (6, 11) else 2)))
            elif 19 <= y <= 26 and x < 89:
                # Sleek flush tinted passenger windows + 2 double-leaf sliding pocket doors
                if 25 <= x <= 38 or 58 <= x <= 71:
                    if x in (25, 31, 32, 38, 58, 64, 65, 71):
                        c.set(x, y, R("ink", 0) if x in (31, 64) else R("vsteel", 4))
                    elif y <= 24:
                        c.set(x, y, R("vglass", 6 if (x + y) % 6 == 0 else 2))
                    else:
                        c.set(x, y, R("coolwhite", 5))
                elif x in (16, 48, 80, 88):
                    c.set(x, y, R("ink", 1))
                else:
                    diag = (x + y) % 13
                    c.set(x, y, R("vglass", 6 if diag in (0, 1) else (4 if diag == 2 else 1)))
            elif y == 18 and x < 90:
                c.set(x, y, R("coolwhite", 6))
            elif x >= 90 and 25 <= y <= 26:
                # 3/4 Sunlit silver bullet nose-cone top ridge!
                c.set(x, y, R("white", 7 if y == 25 else 6))
            elif y == 27:
                c.set(x, y, R("cyan", 6))   # bright electric-cyan livery stripe
            elif y == 28:
                c.set(x, y, R("teal", 4))
            elif y == 29:
                c.set(x, y, R("vblue", 2))
            elif y >= 34:
                # Shrouded maglev levitation bogie skirts clasping the guideway beam
                c.set(x, y, R("wetslate", 2 if y == 34 else 1))
            else:
                c.set(x, y, R("coolwhite", 5 if y <= 31 else 4))

    # Door boarding-ready emerald LED headers + bullet-nose twin laser headlamp
    c.hline(27, 36, 18, R("emerald", 6))
    c.hline(60, 69, 18, R("emerald", 6))
    c.fill_rect(104, 27, 4, 3, R("white", 7))
    c.set(103, 27, R("cyan", 7))
    c.set(102, 28, R("magenta", 6))
    return c.im


# ===========================================================================
# 3. NIGHT-MARKET STALLS, KIOSKS, VENDING & STREET TECH (21)
# ===========================================================================
def _draw_yatai_canopy(c: Canvas, ramp_a: str, ramp_b: str, seed: int) -> None:
    """Shared 3x3 (48x48) 3/4 sloped street-stall tarp canopy (y=3..18 -> 16px top plane!)."""
    for y in range(3, 19):
        inset = max(0, (9 - y) // 2) if y < 9 else 0
        x0, x1 = 3 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                c.set(x, y, R(ramp_a, 0))
            elif y == 4:
                c.set(x, y, R(ramp_a, min(len(RAMPS[ramp_a]) - 1, 5)))
            else:
                stripe = ((x - 4) // 5) % 2
                rp = ramp_a if stripe == 0 else ramp_b
                hi = min(len(RAMPS[rp]) - 1, 4 if y < 13 else 3)
                if (x - 4) % 5 == 0:
                    hi = max(1, hi - 1)
                c.set(x, y, R(rp, hi))
        # Scalloped front valance at y=17..18
    for x in range(3, 45):
        dip = ((x // 3) % 2 == 0)
        c.set(x, 18, R(ramp_a, 1 if dip else 0))
        if dip:
            c.set(x, 19, R(ramp_b, 4))
    # Corner steel/wood support poles
    for px in (5, 42):
        c.vline(px, 18, 41, R("steel", 2))
        c.vline(px + 1, 18, 41, R("steel", 4))


def build_yatai_ramen_stall() -> Image.Image:
    """cp-v1-prop-yatai-ramen-stall.png (3x3, 48x48), glowing red/amber tarp street noodle cart."""
    c = Canvas(48, 48)
    draw_shadow_rect(c, 4, 39, 44, 46, shift_r=1)
    _draw_yatai_canopy(c, "red", "orange", seed=131)

    # Interior dark stall backdrop + glowing warm lanterns & vermilion noren curtains (y=19..27)
    c.fill_rect(7, 19, 34, 9, R("kuro", 1))
    # 3 noren flaps (y=19..24)
    for nx in (8, 18, 28):
        c.fill_rect(nx, 19, 8, 5, R("red", 3))
        c.hline(nx + 2, nx + 5, 21, R("cream", 5))
        c.hline(nx + 1, nx + 6, 23, R("red", 4))
    # Warm glowing paper lanterns under eaves
    for lx in (15, 35):
        c.fill_rect(lx, 20, 3, 4, R("yellow", 5))
        c.hline(lx, lx + 2, 20, R("red", 4))

    # 3/4 Wood & Stainless Counter + Simmering Broth Pot + Steam + Bowls (y=26..39)
    draw_box34(c, 5, 26, 38, 5, 10, "cedar", top_idx=5, front_idx=3, seed=137)
    # Simmering steel stockpot on left (x=9..17, y=22..28) + crisp opaque steam puffs
    c.fill_rect(9, 24, 8, 5, R("steel", 4))
    c.hline(10, 15, 24, R("cream", 6))
    for sx, sy in ((11, 21), (12, 20), (13, 21), (12, 18), (14, 19)):
        c.set(sx, sy, R("white", 5))
    # Ramen bowls & condiment bottles on counter
    for bx in (21, 28):
        c.fill_rect(bx, 26, 4, 2, R("white", 6))
        c.hline(bx, bx + 3, 27, R("red", 4))
    c.fill_rect(35, 24, 5, 4, R("glass", 5))  # neon cyan mini-menu tablet
    # Cart wheel on side + 3 round customer stools in front (y=38..45)
    draw_cyber_wheel_side(c, cx=9, cy=39, radius=3, accent="orange", hub_glow=False)
    for sx in (16, 25, 34):
        c.fill_rect(sx, 38, 5, 2, R("red", 4))
        c.hline(sx + 1, sx + 3, 38, R("orange", 5))
        c.vline(sx + 1, 40, 44, R("steel", 3))
        c.vline(sx + 3, 40, 44, R("steel", 2))
    return c.im


def build_yatai_cyberware_stall() -> Image.Image:
    """cp-v1-prop-yatai-cyberware-stall.png (3x3, 48x48), black-market cyberware canopy stall."""
    c = Canvas(48, 48)
    draw_shadow_rect(c, 4, 39, 44, 46, shift_r=1)
    _draw_yatai_canopy(c, "kuro", "teal", seed=139)
    # Glowing pink neon tube under front canopy eave + rooftop antenna
    c.hline(6, 41, 18, R("pink", 5))
    c.vline(38, 1, 6, R("steel", 4))
    c.set(38, 1, R("glass", 6))

    # Dark tech backdrop with pegboard cables, chrome prosthetic arm & oscilloscope (y=19..27)
    c.fill_rect(7, 19, 34, 9, R("kuro", 0))
    # Chrome cyber-arm on stand (x=10..15, y=20..26)
    c.vline(12, 20, 26, R("steel", 5))
    c.hline(11, 14, 21, R("steel", 6))
    c.set(14, 22, R("glass", 6))
    # Green/cyan diagnostic monitor (x=19..27, y=20..25)
    c.stroke_rect(19, 20, 9, 6, R("steel", 3))
    c.fill_rect(20, 21, 7, 4, R("teal", 1))
    c.hline(21, 25, 22, R("green", 5))
    c.set(23, 23, R("pink", 5))
    # Bundled orange/cyan power cables on right
    for y in range(19, 28):
        c.set(33 + (y % 2), y, R("orange", 4))
        c.set(36 - (y % 2), y, R("glass", 5))

    # 3/4 Dark Steel Counter with Illuminated Cyber-Optic & Neural Chip Cases (y=27..41)
    draw_box34(c, 5, 27, 38, 6, 9, "kuro", top_idx=4, front_idx=2, seed=149)
    # Lit cyan & pink display cases on 3/4 counter top
    c.stroke_rect(8, 27, 13, 5, R("steel", 4))
    c.fill_rect(9, 28, 11, 3, R("glass", 5))
    c.set(11, 29, R("white", 6))
    c.set(16, 29, R("pink", 5))
    c.stroke_rect(24, 27, 14, 5, R("steel", 4))
    c.fill_rect(25, 28, 12, 3, R("pink", 4))
    c.hline(27, 34, 29, R("yellow", 5))
    # Front hazard battery crate & glowing cyan logo strip
    c.hline(8, 39, 35, R("glass", 5))
    draw_box34(c, 35, 36, 9, 3, 6, "yellow", top_idx=4, front_idx=3, seed=151)
    return c.im


def build_yatai_skewer_stall() -> Image.Image:
    """cp-v1-prop-yatai-skewer-stall.png (3x3, 48x48), neon synth-skewer & bubble-tea stall."""
    c = Canvas(48, 48)
    draw_shadow_rect(c, 4, 39, 44, 46, shift_r=1)
    _draw_yatai_canopy(c, "navy", "pink", seed=157)

    # Rooftop glowing neon bubble-tea cup sign on left eave (x=6..12, y=2..9)
    c.fill_rect(7, 4, 5, 6, R("pink", 5))
    c.hline(6, 12, 4, R("glass", 6))
    c.vline(9, 1, 4, R("yellow", 5))  # straw!

    # Interior stall backdrop + glowing menu boards (y=19..26)
    c.fill_rect(7, 19, 34, 8, R("ink", 0))
    c.fill_rect(10, 20, 12, 4, R("glass", 4))
    c.hline(11, 20, 21, R("white", 6))
    c.fill_rect(26, 20, 12, 4, R("pink", 4))
    c.hline(27, 36, 21, R("yellow", 5))

    # 3/4 Tiled/Stainless Counter + Glowing Orange Skewer Grill + Boba Dispenser (y=26..41)
    draw_box34(c, 5, 26, 38, 6, 10, "tile", top_idx=4, front_idx=2, seed=163)
    # Electric charcoal skewer grill on left (x=8..21, y=25..30)
    c.fill_rect(8, 25, 14, 5, R("kuro", 1))
    for gx in range(9, 21, 2):
        c.set(gx, 27, R("orange", 5))
        c.set(gx, 28, R("red", 4))
        c.vline(gx, 25, 26, R("cedar", 5))  # synth-meat skewers!
    # Bubble-tea dispenser cylinders & colorful syrup jars on right (x=26..40, y=22..29)
    c.fill_rect(27, 22, 5, 7, R("pink", 4))
    c.hline(27, 31, 22, R("steel", 5))
    c.fill_rect(34, 22, 5, 7, R("teal", 4))
    c.hline(34, 38, 22, R("steel", 5))
    # Front neon trim & condiment tray
    c.hline(7, 40, 33, R("pink", 5))
    c.hline(7, 40, 38, R("glass", 5))
    return c.im


def build_vending_trio() -> Image.Image:
    """cp-v1-prop-vending-trio.png (3x2, 48x32), bank of 3 glowing smart vending machines."""
    c = Canvas(48, 32)
    draw_shadow_rect(c, 2, 27, 45, 30, shift_r=1)

    configs = [
        (3, "glass", "teal", "blue"),     # Left: Cyan/Blue Cyber-Drink Machine
        (17, "pink", "maple", "yellow"),  # Mid: Pink/Magenta Capsule/Snack Machine
        (31, "yellow", "orange", "red"),  # Right: Yellow Hot Synth-Noodle/Coffee Machine
    ]
    for x0, glow, body, can_col in configs:
        # 3/4 Top metal housing (y=3..9 -> 7px = 26% of machine height!)
        draw_box34(c, x0, 3, 14, 6, 20, "kuro", top_idx=4, front_idx=1, seed=170 + x0)
        # Colored side trim & top marquee header
        c.hline(x0 + 2, x0 + 11, 9, R(glow, 5))
        # Illuminated showcase glass (y=11..20)
        c.fill_rect(x0 + 2, 11, 7, 10, R(glow, 5 if glow != "yellow" else 4))
        c.hline(x0 + 2, x0 + 8, 11, R("white", 6))
        # Rows of tiny colorful cans/items inside window
        for ry in (13, 16, 19):
            for cx in range(x0 + 3, x0 + 9, 2):
                c.set(cx, ry, R(can_col, 4))
                c.set(cx + 1, ry, R(body, 3))
        # Touch payment pad on right column (x0+10..x0+11)
        c.fill_rect(x0 + 10, 12, 2, 4, R("glass", 6))
        c.set(x0 + 10, 17, R("green", 5))
        # Glowing pickup slot at bottom (y=23..26)
        c.fill_rect(x0 + 3, 23, 8, 3, R("kuro", 0))
        c.hline(x0 + 4, x0 + 9, 24, R(glow, 4))
    return c.im


def build_vending_single() -> Image.Image:
    """cp-v1-prop-vending-single.png (1x2, 16x32), compact neon drink dispenser."""
    c = Canvas(16, 32)
    draw_shadow_rect(c, 2, 27, 14, 30, shift_r=1)
    draw_box34(c, 2, 3, 12, 6, 20, "navy", top_idx=4, front_idx=2, seed=181)
    c.hline(3, 12, 9, R("pink", 5))
    c.fill_rect(3, 11, 7, 10, R("glass", 5))
    c.hline(3, 9, 11, R("white", 6))
    for ry, rp in ((13, "red"), (16, "teal"), (19, "yellow")):
        c.set(4, ry, R(rp, 5))
        c.set(6, ry, R("pink", 4))
        c.set(8, ry, R(rp, 4))
    c.fill_rect(11, 12, 2, 4, R("pink", 5))
    c.set(11, 18, R("green", 5))
    c.fill_rect(4, 23, 8, 3, R("kuro", 0))
    c.hline(5, 10, 24, R("glass", 5))
    return c.im


def build_data_terminal_booth() -> Image.Image:
    """cp-v1-prop-data-terminal-booth.png (2x3, 32x48), hooded public net-access & payphone kiosk."""
    c = Canvas(32, 48)
    draw_shadow_rect(c, 5, 40, 27, 46, shift_r=1)

    # Lower armored steel pedestal & floor plate (x=8..23, y=29..44)
    draw_box34(c, 7, 39, 18, 3, 3, "kuro", top_idx=4, front_idx=2, seed=191)
    draw_box34(c, 9, 28, 14, 3, 10, "steel", top_idx=3, front_idx=2, seed=193)
    c.vline(15, 31, 39, R("glass", 5))
    c.vline(16, 31, 39, R("teal", 3))

    # Broad 3/4 Curved Acoustic Polycarbonate & Dark-Steel Privacy Hood (x=4..27, y=4..29)
    # Visible 3/4 top hood dome (y=4..15 -> 12px!)
    for y in range(4, 16):
        inset = 3 if y == 4 else (2 if y == 5 else (1 if y == 6 else 0))
        for x in range(4 + inset, 28 - inset):
            if y == 4 or x in (4 + inset, 27 - inset):
                c.set(x, y, R("kuro", 0))
            elif y in (5, 15):
                c.set(x, y, R("glass", 5 if 9 <= x <= 22 else 3))
            else:
                c.set(x, y, R("kuro", 4 if y < 10 else 3))

    # Hooded interior recess + side tinted glass shields (y=16..29)
    c.fill_rect(5, 16, 22, 14, R("kuro", 0))
    draw_glass_pane(c, 5, 16, 7, 28, tint="glass", bright=False)
    draw_glass_pane(c, 24, 16, 26, 28, tint="glass", bright=False)
    # Glowing cyan ultrawide net-screen (x=10..22, y=17..23) + angled keyboard deck + handset
    c.fill_rect(10, 17, 13, 7, R("glass", 5))
    c.hline(11, 21, 18, R("white", 6))
    c.hline(11, 18, 20, R("teal", 4))
    c.set(20, 21, R("pink", 5))
    # Armored handset on left + angled 3/4 keyboard shelf (y=25..28)
    c.fill_rect(8, 18, 2, 6, R("red", 4))
    c.fill_rect(10, 25, 12, 3, R("steel", 4))
    for kx in range(11, 21, 2):
        c.set(kx, 26, R("glass", 6))
    return c.im


def _build_holo_totem(c: Canvas, main_ramp: str, sub_ramp: str, seed: int) -> Image.Image:
    draw_shadow_rect(c, 4, 40, 27, 46, shift_r=1)
    # Heavy 3/4 dark-polymer projector pedestal at bottom (x=5..26, y=33..44)
    draw_box34(c, 5, 33, 22, 5, 7, "kuro", top_idx=4, front_idx=2, seed=seed)
    c.fill_rect(9, 34, 14, 3, R(main_ramp, 5))
    c.hline(7, 24, 41, R(main_ramp, 4))

    # Vertical Holographic Display Slab with 3/4 Emitter Top Bar (x=6..25, y=4..34)
    draw_box34(c, 6, 4, 20, 4, 3, "steel", top_idx=5, front_idx=2, seed=seed + 3)
    for y in range(10, 34):
        for x in range(7, 25):
            if x in (7, 24):
                c.set(x, y, R(main_ramp, 5 if (y % 3) else 3))
            else:
                scan = 4 if (y % 2 == 0) else 3
                c.set(x, y, R(main_ramp, scan if x < 20 else max(1, scan - 1)))

    # Crisp Stylized Cyber Geometric Artwork inside Holo-Screen (no text)
    # Glowing sun/ring + horizon grid
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 18:
                c.set(16 + dx, 18 + dy, R("white", 6) if dy < -1 else R(sub_ramp, 5 if dy < 2 else 4))
    c.hline(9, 22, 19, R(main_ramp, 2))
    c.hline(9, 22, 26, R("white", 6))
    c.hline(10, 20, 29, R(sub_ramp, 5))
    c.hline(10, 17, 31, R("white", 5))
    return c.im


def build_holo_ad_totem_cyan() -> Image.Image:
    """cp-v1-prop-holo-ad-totem-cyan.png (2x3, 32x48)."""
    return _build_holo_totem(Canvas(32, 48), "glass", "teal", seed=211)


def build_holo_ad_totem_pink() -> Image.Image:
    """cp-v1-prop-holo-ad-totem-pink.png (2x3, 32x48)."""
    return _build_holo_totem(Canvas(32, 48), "pink", "yellow", seed=223)


def build_neon_streetlamp_l() -> Image.Image:
    """cp-v1-prop-neon-streetlamp-l.png (1x3, 16x48), angled steel pole with cyan LED arm."""
    c = Canvas(16, 48)
    draw_shadow_rect(c, 6, 42, 14, 46, shift_r=1)
    # Bolted 3/4 steel base pedestal (x=7..14, y=38..45)
    draw_box34(c, 7, 38, 7, 3, 5, "kuro", top_idx=4, front_idx=2, seed=231)
    # Vertical steel shaft on right (x=9..12, y=7..38) with cyan strip
    for y in range(8, 39):
        c.set(9, y, R("steel", 1))
        c.set(10, y, R("steel", 5))
        c.set(11, y, R("glass", 5 if (y % 4 != 0) else 3))
        c.set(12, y, R("steel", 0))
    # Cantilevered 3/4 solar/heat-sink luminaire head extending left (x=1..12, y=4..10)
    draw_box34(c, 1, 4, 12, 4, 3, "steel", top_idx=5, front_idx=2, seed=233)
    c.hline(2, 9, 9, R("white", 6))
    c.hline(2, 10, 10, R("glass", 6))
    # Small security camera pod at y=16
    c.fill_rect(7, 15, 3, 2, R("kuro", 2))
    c.set(7, 16, R("red", 5))
    return c.im


def build_neon_streetlamp_r() -> Image.Image:
    """cp-v1-prop-neon-streetlamp-r.png (1x3, 16x48), twin magenta/cyan pedestrian light column."""
    c = Canvas(16, 48)
    draw_shadow_rect(c, 3, 42, 13, 46, shift_r=1)
    # Sleek 3/4 dark-polymer rectangular bollard base & twin-wing head
    draw_box34(c, 4, 38, 8, 3, 5, "kuro", top_idx=4, front_idx=2, seed=239)
    for y in range(13, 39):
        c.set(5, y, R("kuro", 1))
        c.set(6, y, R("pink", 5 if y < 32 else 3))
        c.set(7, y, R("kuro", 3))
        c.set(8, y, R("kuro", 2))
        c.set(9, y, R("glass", 5 if y < 32 else 3))
        c.set(10, y, R("kuro", 0))
    # Twin cantilevered luminaire head (x=1..14, y=5..13) with 3/4 top cap
    draw_box34(c, 1, 5, 14, 4, 4, "kuro", top_idx=4, front_idx=2, seed=241)
    c.hline(2, 6, 11, R("pink", 5))
    c.hline(2, 6, 12, R("white", 6))
    c.hline(9, 13, 11, R("glass", 6))
    c.hline(9, 13, 12, R("white", 6))
    return c.im


def build_crosswalk_signal() -> Image.Image:
    """cp-v1-prop-crosswalk-signal.png (1x3, 16x48), futuristic pedestrian signal post."""
    c = Canvas(16, 48)
    draw_shadow_rect(c, 4, 42, 13, 46, shift_r=1)
    draw_box34(c, 5, 39, 6, 3, 4, "steel", top_idx=4, front_idx=2, seed=251)
    for y in range(21, 40):
        c.set(6, y, R("steel", 1))
        c.set(7, y, R("steel", 4))
        c.set(8, y, R("steel", 3))
        c.set(9, y, R("steel", 0))
    # Tactile yellow push-button module at waist height (x=5..10, y=28..33)
    c.fill_rect(5, 28, 6, 5, R("yellow", 4))
    c.set(7, 30, R("glass", 6))
    c.set(8, 30, R("glass", 6))

    # 3/4 Hooded Dual Signal Housing (x=3..12, y=5..21)
    draw_box34(c, 3, 5, 10, 4, 13, "kuro", top_idx=4, front_idx=1, seed=257)
    # Upper red stop timer bar
    c.fill_rect(5, 10, 6, 3, R("red", 2))
    c.hline(6, 9, 11, R("red", 5))
    # Lower glowing emerald/teal walking-person pixel icon (y=14..19)
    c.fill_rect(5, 14, 6, 6, R("green", 1))
    c.set(8, 15, R("green", 5))
    c.hline(7, 9, 16, R("green", 5))
    c.set(8, 17, R("green", 5))
    c.set(7, 18, R("green", 5))
    c.set(9, 18, R("green", 5))
    return c.im


def build_security_mech_turret() -> Image.Image:
    """cp-v1-prop-security-mech-turret.png (2x2, 32x32), quadruped corporate security turret."""
    c = Canvas(32, 32)
    draw_shadow_ellipse(c, 16.0, 26.0, 12.5, 4.0)

    # Four articulated spider-mech legs planted wide (left-back, right-back, left-front, right-front)
    legs = [
        [(10, 14), (6, 12), (4, 17), (4, 23)],
        [(21, 14), (25, 12), (27, 17), (27, 23)],
        [(11, 18), (7, 19), (6, 24), (6, 28)],
        [(20, 18), (24, 19), (25, 24), (25, 28)],
    ]
    for pts in legs:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            steps = max(abs(bx - ax), abs(by - ay), 1)
            for s in range(steps + 1):
                px = int(round(ax + (bx - ax) * s / steps))
                py = int(round(ay + (by - ay) * s / steps))
                c.fill_rect(px - 1, py - 1, 3, 3, R("kuro", 1))
                c.set(px, py, R("steel", 4))
        fx, fy = pts[-1]
        c.fill_rect(fx - 2, fy - 1, 4, 2, R("kuro", 0))
        c.set(fx - 1, fy - 1, R("yellow", 4))

    # Central 3/4 Armored Carapace Dome & Turret Body (x=9..22, y=5..20)
    draw_box34(c, 9, 5, 14, 7, 9, "coolwhite", top_idx=5, front_idx=3, seed=263)
    # Top radar sensor puck + yellow tactical stripe
    c.fill_rect(13, 4, 6, 3, R("steel", 3))
    c.hline(14, 17, 4, R("glass", 5))
    c.hline(10, 21, 11, R("yellow", 4))
    # Crimson optical cyclops visor + twin rotary pulse barrels
    c.fill_rect(11, 13, 10, 4, R("kuro", 0))
    c.fill_rect(14, 14, 4, 2, R("red", 5))
    c.set(15, 14, R("white", 6))
    # Twin front barrels
    c.fill_rect(10, 18, 3, 4, R("steel", 2))
    c.set(11, 21, R("glass", 5))
    c.fill_rect(19, 18, 3, 4, R("steel", 2))
    c.set(20, 21, R("glass", 5))
    return c.im


def build_delivery_drone_pad() -> Image.Image:
    """cp-v1-prop-delivery-drone-pad.png (2x2, 32x32), sidewalk cargo drone landing pad + quadcopter."""
    c = Canvas(32, 32)
    draw_shadow_rect(c, 2, 25, 29, 30, shift_r=1)

    # Low beveled 3/4 Octagonal Landing Pad (x=2..29, y=15..28)
    for y in range(15, 29):
        cut = max(0, 18 - y) if y < 18 else (max(0, y - 25) if y > 25 else 0)
        x0, x1 = 2 + cut, 29 - cut
        for x in range(x0, x1 + 1):
            if y == 15 or x in (x0, x1) or y >= 27:
                c.set(x, y, R("kuro", 0 if y == 28 else 2))
            elif y == 26:
                c.set(x, y, R("yellow", 4) if ((x // 2) % 2 == 0) else R("kuro", 1))
            else:
                c.set(x, y, R("asphalt", 2 if (x + y) % 5 else 3))

    # Glowing Cyan Landing Circle & "H" Pad Marking on 3/4 pad top
    c.stroke_rect(8, 17, 16, 7, R("glass", 5))
    c.vline(13, 18, 22, R("teal", 4))
    c.vline(18, 18, 22, R("teal", 4))
    c.hline(13, 18, 20, R("teal", 4))

    # Perched Quadcopter Cargo Drone + Orange Polymer Parcel Pod (y=3..20)
    # 4 Rotor Shroud Rings in 3/4 perspective
    for rx, ry in ((8, 7), (23, 7), (7, 13), (24, 13)):
        c.fill_rect(rx - 3, ry - 1, 7, 3, R("kuro", 1))
        c.hline(rx - 2, rx + 2, ry, R("glass", 6))
        c.set(rx, ry, R("steel", 5))
    # Cross arms & white/teal drone fuselage + orange cargo box underneath
    c.hline(8, 23, 9, R("steel", 4))
    c.hline(8, 23, 12, R("steel", 3))
    draw_box34(c, 12, 6, 8, 4, 4, "coolwhite", top_idx=5, front_idx=3, seed=271)
    c.fill_rect(13, 13, 6, 4, R("orange", 4))
    c.hline(14, 17, 14, R("white", 6))
    # Landing skids
    c.vline(11, 14, 19, R("kuro", 1))
    c.vline(20, 14, 19, R("kuro", 1))
    return c.im


def build_power_transformer_box() -> Image.Image:
    """cp-v1-prop-power-transformer-box.png (2x3, 32x48), sticker-tagged high-voltage cabinet."""
    c = Canvas(32, 48)
    draw_shadow_rect(c, 3, 39, 29, 45, shift_r=1)

    # Concrete curb plinth (x=3..25, y=38..44)
    draw_box34(c, 3, 38, 23, 2, 5, "concrete", top_idx=4, front_idx=2, seed=277)
    # Heavy Steel/Midori Utility Transformer Cabinet (x=4..24, y=9..38)
    draw_box34(c, 4, 9, 21, 8, 22, "midori", top_idx=4, front_idx=2, seed=281)
    # Porcelain/steel HV bushings on 3/4 roof top
    for bx in (8, 14, 20):
        c.fill_rect(bx, 6, 3, 5, R("steel", 5))
        c.hline(bx, bx + 2, 7, R("glass", 5))

    # Cabinet twin door seam, louver vents, HV yellow warning triangle & cyberpunk stickers
    c.vline(14, 18, 37, R("midori", 0))
    for vy in range(20, 27, 2):
        c.hline(6, 12, vy, R("midori", 0))
    # Yellow High-Voltage warning badge on right door
    c.fill_rect(17, 20, 5, 4, R("yellow", 4))
    c.set(19, 21, R("kuro", 0))
    c.set(19, 22, R("red", 4))
    # Colorful street stickers (pink/cyan/orange) & digital smart-meter window
    c.fill_rect(7, 29, 4, 3, R("pink", 5))
    c.fill_rect(10, 31, 3, 2, R("glass", 6))
    c.fill_rect(16, 26, 6, 4, R("kuro", 0))
    c.hline(17, 20, 27, R("green", 5))
    c.fill_rect(18, 32, 3, 3, R("orange", 4))

    # Thick ribbed orange & black HV power conduits snaking down right side (x=25..29, y=16..42)
    for y in range(16, 43):
        c.set(25, y, R("kuro", 1))
        c.set(26, y, R("kuro", 3 if y % 2 else 1))
        c.set(27, y, R("orange", 4 if y % 3 else 2))
        c.set(28, y, R("glass", 4 if y % 4 == 0 else 2))
    return c.im


def build_cyber_dumpster() -> Image.Image:
    """cp-v1-prop-cyber-dumpster.png (3x2, 48x32), heavy angled steel industrial dumpster + bags."""
    c = Canvas(48, 32)
    draw_shadow_rect(c, 3, 25, 45, 30, shift_r=1)

    # Main heavy teal/steel dumpster body (x=3..37, y=5..27)
    # 3/4 Top Lids (y=5..13 -> 9px!): Left lid ribbed dark polymer closed, Right lid open with scrap
    draw_box34(c, 4, 5, 16, 8, 1, "kuro", top_idx=3, front_idx=1, seed=283)
    for rx in (7, 11, 15):
        c.vline(rx, 6, 12, R("kuro", 1))
    # Right open hopper cavity with polymer trash bag & glowing cyber-scrap
    c.fill_rect(20, 6, 17, 8, R("kuro", 0))
    c.fill_rect(22, 7, 8, 5, R("navy", 3))
    c.set(25, 8, R("navy", 5))
    c.fill_rect(30, 8, 5, 4, R("glass", 5))
    c.set(32, 9, R("pink", 5))

    # Dumpster front armored wall with vertical steel ribs & forklift sleeves (y=14..27)
    for y in range(14, 28):
        for x in range(3, 38):
            if x in (3, 37) or y == 27:
                c.set(x, y, R("teal", 0))
            elif y == 14:
                c.set(x, y, R("steel", 5))
            elif x in (11, 20, 29):
                c.set(x, y, R("teal", 3))
            else:
                c.set(x, y, R("teal", 2 if y < 22 else 1))
    # Forklift pockets & yellow hazard code stencil
    c.fill_rect(2, 19, 3, 3, R("steel", 3))
    c.fill_rect(36, 19, 3, 3, R("steel", 3))
    draw_hazard_stripe(c, 13, 17, 18, 19, period=4)

    # Two glossy dark-polymer trash bags leaning on the right (x=37..45, y=17..28)
    for bx, by, bw, bh, rp in ((37, 18, 6, 10, "kuro"), (40, 20, 6, 8, "navy")):
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                if (x in (bx, bx + bw - 1) and y in (by, by + bh - 1)):
                    continue
                c.set(x, y, R(rp, 4 if (x == bx + 1 and y < by + 4) else (2 if y < by + 6 else 1)))
        c.hline(bx + 2, bx + 3, by - 1, R("orange", 4))  # tied neck!
    return c.im


def build_plastic_crate_stack() -> Image.Image:
    """cp-v1-prop-plastic-crate-stack.png (2x2, 32x32), polymer cargo crates & coolant canisters."""
    c = Canvas(32, 32)
    draw_shadow_rect(c, 2, 25, 29, 30, shift_r=1)

    # Dark polymer skid pallet at bottom (x=2..29, y=24..28)
    draw_box34(c, 2, 24, 27, 2, 3, "kuro", top_idx=4, front_idx=1, seed=293)
    for gx in (6, 15, 23):
        c.fill_rect(gx, 26, 3, 2, R("asphalt", 0))

    # Bottom heavy navy polymer crate (x=3..19, y=13..24) + Stacked top orange/kuro crate (x=4..17, y=5..15)
    draw_box34(c, 3, 13, 17, 5, 7, "navy", top_idx=4, front_idx=2, seed=307)
    c.fill_rect(6, 19, 4, 2, R("glass", 6))  # cyan barcode label
    draw_box34(c, 4, 5, 14, 5, 5, "orange", top_idx=5, front_idx=3, seed=311)
    c.hline(5, 16, 10, R("kuro", 1))
    c.fill_rect(12, 11, 3, 2, R("white", 6))

    # Two glowing cyan/teal pressurized cryo-coolant canisters on right (x=20..28, y=10..25)
    for cx in (20, 25):
        c.fill_rect(cx, 11, 4, 14, R("steel", 2))
        c.hline(cx, cx + 3, 10, R("steel", 5))  # 3/4 cap
        c.fill_rect(cx, 14, 4, 8, R("glass", 5 if cx == 20 else 4))
        c.vline(cx + 1, 14, 21, R("white", 6))
        c.hline(cx, cx + 3, 17, R("kuro", 1))
    return c.im


def build_alley_pipe_arch() -> Image.Image:
    """cp-v1-prop-alley-pipe-arch.png (3x3, 48x48), overhead tangled cable & HVAC duct alley arch."""
    c = Canvas(48, 48)
    draw_shadow_rect(c, 2, 41, 11, 46, shift_r=1)
    draw_shadow_rect(c, 36, 41, 45, 46, shift_r=1)

    # Left & Right vertical pipe stanchions (x=3..10 and x=37..44, y=12..45)
    for px in (3, 37):
        draw_box34(c, px, 14, 8, 3, 29, "steel", top_idx=4, front_idx=2, seed=313 + px)
        c.vline(px + 2, 16, 43, R("orange", 3))
        c.vline(px + 5, 16, 43, R("teal", 3))
        draw_hazard_stripe(c, px + 1, 40, px + 6, 44, period=4)
    # Red valve wheel on left stanchion
    c.fill_rect(9, 28, 3, 4, R("red", 4))
    c.set(10, 29, R("red", 5))

    # Overhead 3/4 Galvanized HVAC Duct + Neon Conduit Bundle (x=2..45, y=3..18 -> 16px overhead!)
    draw_box34(c, 2, 3, 44, 7, 7, "steel", top_idx=5, front_idx=3, seed=317)
    for sx in range(10, 40, 8):
        c.vline(sx, 4, 15, R("steel", 4))
        c.vline(sx + 1, 10, 15, R("steel", 1))
    # Louver vent grille in middle of duct
    c.fill_rect(19, 11, 10, 4, R("kuro", 1))
    c.hline(20, 27, 12, R("steel", 3))
    c.hline(20, 27, 14, R("steel", 3))

    # Sagging colorful cyber-cables & glowing neon bar slung beneath arch (y=17..22), center clear below y=22!
    for x in range(9, 39):
        sag = int(2.5 * math.sin(((x - 9) / 29.0) * math.pi))
        c.set(x, 17 + sag, R("kuro", 1))
        c.set(x, 18 + sag, R("glass", 5) if (x % 3) else R("pink", 5))
    return c.im


def build_steam_manhole() -> Image.Image:
    """cp-v1-prop-steam-manhole.png (2x2, 32x32), utility grate venting crisp opaque steam plume."""
    c = Canvas(32, 32)

    # 3/4 Cast-iron octagonal manhole collar & glowing slotted grate on ground (x=4..27, y=18..29)
    draw_shadow_ellipse(c, 16.0, 24.5, 12.0, 5.5)
    for y in range(19, 29):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.5) ** 2 + ((y - 23.5) / 4.5) ** 2
            if d <= 1.0:
                if d > 0.72:
                    c.set(x, y, R("yellow", 3) if ((x + y) % 3 == 0) else R("steel", 2))
                elif y % 2 == 0 and (x % 3 != 0):
                    c.set(x, y, R("orange", 4 if x < 16 else 3))  # warm subterranean glow in grate slots!
                else:
                    c.set(x, y, R("kuro", 2))

    # Crisp 100% Opaque Multi-Puff Steam Plume rising diagonally up-right (y=2..22)
    puffs = [
        (15, 20, 4, 3),
        (17, 16, 6, 4),
        (13, 14, 5, 4),
        (20, 11, 6, 4),
        (15, 8, 6, 4),
        (22, 6, 5, 3),
    ]
    steam_mask: set[tuple[int, int]] = set()
    for px, py, rx, ry in puffs:
        for y in range(py - ry, py + ry + 1):
            for x in range(px - rx, px + rx + 1):
                if 0 <= x < 32 and 0 <= y < 32:
                    if ((x - px) / rx) ** 2 + ((y - py) / ry) ** 2 <= 1.0:
                        steam_mask.add((x, y))
    for (x, y) in steam_mask:
        border = any((x + dx, y + dy) not in steam_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if border:
            c.set(x, y, R("coolwhite", 2 if y > 14 else 3))
        elif x < 17 and y < 13:
            c.set(x, y, R("white", 6))
        elif (x + y) % 3 == 0:
            c.set(x, y, R("coolwhite", 4))
        else:
            c.set(x, y, R("coolwhite", 5))
    return c.im


def build_concrete_bench_led() -> Image.Image:
    """cp-v1-prop-concrete-bench-led.png (2x2, 32x32), brutalist concrete bench + cyan underglow."""
    c = Canvas(32, 32)
    draw_shadow_rect(c, 3, 25, 29, 29, shift_r=1)

    # Recessed dark plinth + bright cyan LED underglow strip (y=23..26)
    c.fill_rect(5, 25, 22, 2, R("kuro", 1))
    c.hline(4, 27, 23, R("white", 6))
    c.hline(4, 27, 24, R("glass", 6))

    # Monolithic 3/4 Brutalist Concrete Bench Block (x=3..28, y=11..23 -> 7px top plane!)
    draw_box34(c, 3, 11, 26, 7, 6, "concrete", top_idx=5, front_idx=3, seed=331)
    # Warm dark-polymer / composite wood slat inlay on 3/4 top seat plane
    c.fill_rect(6, 13, 20, 3, R("darkwood", 4))
    c.hline(6, 25, 14, R("cedar", 4))
    return c.im


def build_hazard_bollard_row() -> Image.Image:
    """cp-v1-prop-hazard-bollard-row.png (3x1, 48x16), retractable yellow/black & cyan LED bollards."""
    c = Canvas(48, 16)
    for bx in (8, 24, 40):
        draw_shadow_ellipse(c, bx + 0.5, 13.0, 5.0, 2.0)
        # Floor socket collar
        c.fill_rect(bx - 4, 11, 9, 3, R("kuro", 1))
        c.hline(bx - 3, bx + 3, 11, R("steel", 3))
        # Cylindrical 3/4 bollard post (x=bx-3..bx+3, y=2..12)
        c.fill_rect(bx - 2, 2, 5, 2, R("steel", 5))  # 3/4 cap top plane
        c.hline(bx - 3, bx + 3, 3, R("steel", 4))
        c.hline(bx - 3, bx + 3, 4, R("glass", 6))  # cyan LED ring!
        c.set(bx - 1, 4, R("white", 6))
        draw_hazard_stripe(c, bx - 3, 5, bx + 3, 10, period=4)
        c.vline(bx - 3, 3, 11, R("kuro", 0))
        c.vline(bx + 3, 3, 11, R("kuro", 0))
    return c.im


def build_chainlink_fence_h() -> Image.Image:
    """cp-v1-prop-chainlink-fence-h.png (3x2, 48x32), alley security rail/barrier with warning stripe."""
    c = Canvas(48, 32)
    draw_shadow_rect(c, 1, 27, 46, 30, shift_r=1)

    # Heavy 3/4 Concrete Jersey Curb Base with Hazard Stripe (x=1..46, y=20..28)
    draw_box34(c, 1, 20, 46, 4, 5, "concrete", top_idx=4, front_idx=2, seed=347)
    draw_hazard_stripe(c, 3, 25, 44, 27, period=6)

    # Top security rail + diamond chainlink mesh (y=5..20)
    c.hline(2, 45, 5, R("steel", 5))
    c.hline(2, 45, 6, R("steel", 2))
    for y in range(7, 20):
        for x in range(4, 44):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.set(x, y, R("steel", 3 if (x + y) % 8 == 0 else 2))

    # Three heavy vertical steel posts with cyan sensor tips (x=2, 23, 43)
    for px in (2, 23, 43):
        c.fill_rect(px, 4, 3, 17, R("kuro", 1))
        c.vline(px + 1, 4, 20, R("steel", 4))
        c.set(px + 1, 4, R("red", 5) if px == 23 else R("glass", 5))

    # Central crimson/cyan security warning sign plate (x=17..30, y=10..16)
    c.stroke_rect(17, 10, 14, 7, R("kuro", 0))
    c.fill_rect(18, 11, 12, 5, R("red", 4))
    c.hline(19, 28, 12, R("white", 6))
    c.hline(20, 27, 14, R("yellow", 5))
    return c.im


# ===========================================================================
# 4. BIO-ENGINEERED CYBER STREET TREES & PLANTERS (6)
# ===========================================================================
def _draw_tree_trunk(c: Canvas, cx: int, y_top: int, y_bot: int, half_w: int = 3) -> None:
    """Textured gnarled bark trunk with sunlit left bark & root flare."""
    for y in range(y_top, y_bot + 1):
        flare = 1 if y >= y_bot - 3 else 0
        for x in range(cx - half_w - flare, cx + half_w + flare + 1):
            if x == cx - half_w - flare or x == cx + half_w + flare:
                c.set(x, y, R("darkwood", 0))
            elif x < cx:
                c.set(x, y, R("wood", 4 if (y % 3) else 3))
            else:
                c.set(x, y, R("darkwood", 2 if (x + y) % 3 else 1))


def build_neon_sakura_tree() -> Image.Image:
    """cp-v1-nat-neon-sakura-tree.png (3x4, 48x64), multi-lobed pink/magenta blossom canopy."""
    c = Canvas(48, 64)
    draw_shadow_ellipse(c, 24.5, 56.5, 16.5, 5.0)

    # Sleek 3/4 Dark-Steel Plaza Planter Box with Pink/Cyan Uplight Ring (x=11..36, y=47..59)
    draw_box34(c, 11, 47, 26, 5, 7, "kuro", top_idx=4, front_idx=2, seed=353)
    c.fill_rect(14, 48, 20, 3, R("soil", 2))
    c.hline(13, 34, 48, R("glass", 5))  # glowing uplight collar!
    c.hline(13, 34, 56, R("pink", 5))
    # Fallen pink blossom petals on planter rim
    for px, py in ((15, 50), (29, 50), (32, 49), (18, 58), (31, 58)):
        c.set(px, py, R("pink", 5))

    _draw_tree_trunk(c, cx=24, y_top=34, y_bot=50, half_w=3)
    # Branch forks peeking under canopy
    for i in range(5):
        c.fill_rect(21 - i, 35 - i, 2, 2, R("darkwood", 2))
        c.fill_rect(26 + i, 36 - i, 2, 2, R("darkwood", 1))

    # 8-lobed Keyaki-style Multi-Cluster Sakura Crown (NEVER lollipop circle!)
    lobes = [
        (13, 28, 9, 8),
        (35, 29, 9, 8),
        (24, 31, 11, 7),
        (11, 19, 9, 8),
        (36, 19, 9, 8),
        (24, 10, 10, 8),
        (17, 15, 10, 8),
        (30, 16, 10, 8),
    ]
    draw_foliage_cluster_crown(c, lobes, "pink", "maple", tip_ramp="white", seed=359)
    return c.im


def build_bio_ginkgo_tree() -> Image.Image:
    """cp-v1-nat-bio-ginkgo-tree.png (3x4, 48x64), multi-lobed emerald/teal street tree."""
    c = Canvas(48, 64)
    draw_shadow_ellipse(c, 24.5, 56.5, 16.0, 5.0)

    # 3/4 Concrete Curb & Cast-Iron Tree Grate with Teal Bio-Sensor LEDs (x=11..36, y=49..58)
    draw_box34(c, 11, 49, 26, 5, 4, "concrete", top_idx=4, front_idx=2, seed=367)
    for gx in range(14, 34, 2):
        c.vline(gx, 50, 52, R("kuro", 1))
    c.set(14, 51, R("teal", 5))
    c.set(33, 51, R("teal", 5))

    _draw_tree_trunk(c, cx=24, y_top=35, y_bot=52, half_w=3)
    lobes = [
        (13, 29, 9, 7),
        (35, 30, 9, 7),
        (24, 32, 10, 7),
        (12, 19, 9, 8),
        (35, 20, 9, 8),
        (24, 9, 9, 7),
        (18, 16, 10, 8),
        (30, 17, 9, 8),
    ]
    draw_foliage_cluster_crown(c, lobes, "green", "teal", tip_ramp="foliage", seed=373)
    return c.im


def build_sidewalk_cybertree() -> Image.Image:
    """cp-v1-nat-sidewalk-cybertree.png (2x3, 32x48), compact sidewalk tree with cyan uplight ring."""
    c = Canvas(32, 48)
    draw_shadow_ellipse(c, 16.5, 42.0, 11.5, 4.0)

    # 3/4 Square Dark-Steel Sidewalk Grate + Bright Cyan Uplight Ring (x=5..26, y=36..44)
    draw_box34(c, 5, 36, 22, 5, 3, "kuro", top_idx=3, front_idx=1, seed=379)
    c.stroke_rect(8, 37, 16, 3, R("glass", 6))

    _draw_tree_trunk(c, cx=16, y_top=25, y_bot=39, half_w=2)
    # Protective steel tree-guard cage bars around lower trunk
    c.vline(12, 31, 38, R("steel", 4))
    c.vline(19, 31, 38, R("steel", 3))
    c.hline(12, 19, 32, R("steel", 4))

    lobes = [
        (9, 20, 6, 6),
        (22, 21, 6, 6),
        (16, 22, 7, 5),
        (11, 12, 7, 6),
        (20, 13, 7, 6),
        (16, 8, 6, 5),
    ]
    draw_foliage_cluster_crown(c, lobes, "foliage", "teal", tip_ramp="glass", seed=383)
    return c.im


def build_hydroponic_planter() -> Image.Image:
    """cp-v1-nat-hydroponic-planter.png (3x2, 48x32), concrete & glowing glass bio-shrub planter."""
    c = Canvas(48, 32)
    draw_shadow_rect(c, 2, 26, 45, 30, shift_r=1)

    # Sleek 3/4 Corporate Concrete & Dark-Steel Trough (x=3..44, y=13..28)
    draw_box34(c, 3, 13, 42, 5, 10, "kuro", top_idx=4, front_idx=2, seed=389)
    # Illuminated Hydroponic Cyan/Teal Nutrient Glass Strip across front wall (x=6..41, y=19..24)
    draw_glass_pane(c, 6, 19, 41, 24, tint="teal", bright=True)
    for mx in (15, 24, 33):
        c.vline(mx, 19, 24, R("kuro", 1))
    c.hline(6, 41, 20, R("glass", 6))

    # Multi-clustered bio-shrubs & magenta/yellow cyber-blossoms rising from trough (y=4..16)
    shrub_lobes = [
        (10, 12, 6, 5),
        (18, 10, 7, 6),
        (27, 11, 7, 5),
        (36, 12, 6, 5),
        (23, 9, 6, 5),
    ]
    draw_foliage_cluster_crown(c, shrub_lobes, "green", "foliage", seed=397)
    for fx, fy, col in ((9, 9, "pink"), (17, 7, "yellow"), (26, 8, "pink"), (35, 9, "glass"), (31, 11, "pink")):
        c.fill_rect(fx, fy, 2, 2, R(col, 5))
    return c.im


def build_bamboo_led_box() -> Image.Image:
    """cp-v1-nat-bamboo-led-box.png (2x3, 32x48), architectural bamboo cluster in dark polymer trough."""
    c = Canvas(32, 48)
    draw_shadow_rect(c, 3, 41, 28, 46, shift_r=1)

    # 3/4 Dark-Polymer Trough Box with White River Pebbles & Cyan Uplight (x=4..27, y=32..44)
    draw_box34(c, 4, 32, 24, 5, 8, "kuro", top_idx=4, front_idx=2, seed=401)
    for x in range(6, 26):
        c.set(x, 34, R("coolwhite", 5 if x % 2 == 0 else 3))
        c.set(x, 35, R("glass", 5 if x % 3 == 0 else 4))  # recessed LED uplight!
    c.hline(6, 25, 41, R("teal", 4))

    # 5 Segmented Emerald Bamboo Culms + Layered Leaf Sprays (y=3..34)
    culms = [(8, 7), (12, 4), (16, 6), (20, 4), (23, 8)]
    for bx, top_y in culms:
        for y in range(top_y, 35):
            if (y - top_y) % 6 == 0:
                c.hline(bx - 1, bx + 1, y, R("foliage", 6))  # bamboo node ring
            else:
                c.set(bx, y, R("green", 5))
                c.set(bx + 1, y, R("foliage", 2))
    # Crisp pointed bamboo leaf clusters around upper & mid culms
    leaf_clusters = [
        (8, 10, 5, 3), (13, 6, 5, 3), (20, 7, 5, 3),
        (24, 12, 5, 3), (11, 17, 5, 3), (21, 19, 5, 3), (15, 24, 5, 3),
    ]
    draw_foliage_cluster_crown(c, leaf_clusters, "foliage", "green", seed=409)
    return c.im


def build_alley_weed_drums() -> Image.Image:
    """cp-v1-nat-alley-weed-drums.png (2x2, 32x32), rusted chemical drums & hardy urban ferns."""
    c = Canvas(32, 32)
    draw_shadow_ellipse(c, 16.5, 26.5, 13.0, 4.0)

    # Left Upright Rusted 3/4 Steel Chemical Drum (x=4..16, y=6..26)
    draw_box34(c, 5, 6, 11, 4, 16, "brick", top_idx=5, front_idx=3, seed=419)
    c.hline(6, 14, 14, R("yellow", 4))  # faded hazard band
    c.hline(6, 14, 15, R("kuro", 1))
    c.hline(5, 15, 19, R("steel", 3))  # drum rib
    c.set(8, 7, R("kuro", 1))  # bung cap

    # Right Dented Teal/Steel Chemical Drum (x=15..26, y=10..27)
    draw_box34(c, 15, 10, 11, 4, 13, "teal", top_idx=4, front_idx=2, seed=421)
    c.hline(16, 24, 18, R("brick", 4))  # rust streak
    c.set(22, 11, R("yellow", 5))
    # Glowing bio-sludge drip
    c.vline(19, 14, 18, R("green", 5))

    # Hardy Urban Ferns, Moss & Glowing Bio-Weeds around base & between drums
    fern_lobes = [
        (6, 24, 4, 3),
        (14, 24, 5, 4),
        (25, 24, 4, 3),
        (15, 19, 3, 3),
    ]
    draw_foliage_cluster_crown(c, fern_lobes, "foliage", "moss", tip_ramp="green", seed=431)
    return c.im


# ===========================================================================
# 5. WALKABLE WET-GROUND NEON REFLECTIONS & SUNKEN MIRROR PUDDLES (5)
# ===========================================================================
def _build_wet_neon_reflection_decal(rmp: str, wash_rmp: str, seed: int) -> Image.Image:
    """32x32 (2x2 walkable) authentic stone-crown horizontal wet neon glints (preserves 8x4 cobble mortar!)."""
    c = Canvas(32, 32)
    for cy in range(7):
        y0 = 1 + cy * 4
        if y0 + 2 >= 31:
            break
        ty = cy / 6.0
        row_off = (cy % 2) * 4
        for bx in range(-1, 5):
            sx0 = bx * 8 - row_off
            hv = (hash2d(bx + 7, cy + 3, seed) & 0xFF) / 255.0
            # Center bias with organic irregular lateral spread (no V-cone!)
            mid_x = sx0 + 4
            if mid_x < 2 or mid_x > 29:
                continue
            dist_x = abs(mid_x - 15.5) / 14.5
            energy = (1.0 - dist_x * 0.68) * (1.0 - ty * 0.58) * (0.55 + hv * 0.65)
            if energy < 0.30:
                continue
            # Paint only inside the 6x2 crown of this individual stone (`lx=1..6, ly=1..2`), leaving mortar untouched!
            x_a = max(1, sx0 + 1)
            x_b = min(30, sx0 + 6)
            if x_b - x_a < 2:
                continue
            if energy > 0.66:
                c.hline(x_a, x_b, y0 + 1, R(rmp, 5 if ty < 0.35 else 4))
                if x_b - x_a >= 3:
                    c.hline(x_a + 1, x_b - 1, y0 + 1, R(rmp, 6 if ty < 0.25 else 5))
                c.hline(x_a, x_b, y0 + 2, R(wash_rmp, 4 if ty < 0.4 else 3))
            elif energy > 0.45:
                c.hline(x_a, x_b, y0 + 1, R(rmp, 4 if ty < 0.5 else 3))
                if (bx + cy + seed) % 2 == 0:
                    c.hline(x_a + 1, x_b - 1, y0 + 2, R(wash_rmp, 3))
            else:
                c.hline(x_a + 1, x_b - 1, y0 + 1, R(wash_rmp, 3 if ty < 0.5 else 2))
    return c.im


def build_decal_refl_pink() -> Image.Image:
    return _build_wet_neon_reflection_decal("magenta", "pinkwash", 17)


def build_decal_refl_cyan() -> Image.Image:
    return _build_wet_neon_reflection_decal("cyan", "cyanwash", 31)


def build_decal_refl_amber() -> Image.Image:
    return _build_wet_neon_reflection_decal("amber", "rust", 53)


def _build_sunken_mirror_puddle_decal(rim_rmp: str, refl_rmp: str, seed: int) -> Image.Image:
    """48x32 (3x2 walkable) subtle two-lobe rain puddle blended calmly into dark slate with broken 1px neon rim."""
    c = Canvas(48, 32)
    lobes = (
        [(19, 16, 12.5, 7.5), (31, 18, 9.5, 6.0)]
        if seed % 2 == 1
        else [(27, 15, 13.0, 7.2), (15, 18, 8.8, 5.8)]
    )
    inside: set[tuple[int, int]] = set()
    for y in range(3, 29):
        for x in range(4, 44):
            for lx, ly, rx, ry in lobes:
                ang = math.atan2(y - ly, x - lx)
                wob = 1.0 + 0.12 * math.sin(ang * 3.0 + seed)
                if ((x - lx) / (rx * wob)) ** 2 + ((y - ly) / (ry * wob)) ** 2 <= 1.0:
                    inside.add((x, y))
                    break

    for (x, y) in inside:
        is_rim = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        hv = hash2d(x, y, seed + 5) & 0xFF
        if is_rim:
            if y >= 16 and hv > 125:
                c.set(x, y, R(rim_rmp, 5 if hv > 205 else 3))
            elif y <= 11 and hv > 155:
                c.set(x, y, R("wetslate", 0))
            else:
                c.set(x, y, R("wetslate", 1))
        else:
            # Calm shallow mirror water (`wetslate[1]` + subtle horizontal neon sky shimmer bars)
            if y in (13, 16, 19) and 14 <= x <= 33 and ((x // 3 + y + seed) % 3 == 0):
                c.set(x, y, R(refl_rmp, 4 if y == 16 else 3))
            elif y in (14, 17) and 16 <= x <= 31 and ((x // 2 + seed) % 3 == 0):
                c.set(x, y, R("cyanwash" if refl_rmp == "cyan" else "pinkwash", 2))
            else:
                c.set(x, y, R("wetslate", 1 if ((x // 2 + y // 2) % 3 != 0) else 0))
    return c.im


def build_decal_puddle_cyan() -> Image.Image:
    return _build_sunken_mirror_puddle_decal("cyan", "cyan", 11)


def build_decal_puddle_pink() -> Image.Image:
    return _build_sunken_mirror_puddle_decal("magenta", "magenta", 29)


# ===========================================================================
# REGISTRY OF ALL 49 PIECES & MANIFEST BUILDER
# ===========================================================================
SPECS = [
    # 1. Signature Cyberpunk Landmarks & Overpasses (5)
    ("cp-v1-bld-holo-obelisk-tower", "메가코프 홀로그램 오벨리스크 기념탑", 4, 8, "building", {"dx": 1, "dy": 7, "w": 2, "h": 1}, build_holo_obelisk_tower),
    ("cp-v1-bld-subway-neon-entrance", "네온 지하철 유리 캐노피 출입구", 4, 4, "building", {"dx": 1, "dy": 3, "w": 2, "h": 1}, build_subway_neon_entrance),
    ("cp-v1-prop-skybridge-gantry", "사이버 네온 배관 육교 아치", 6, 4, "prop", None, build_skybridge_gantry),
    ("cp-v1-prop-checkpoint-gate", "기업 구역 장갑 검문소 차단 게이트", 6, 3, "prop", None, build_checkpoint_gate),
    ("cp-v1-prop-holo-koi-fountain", "홀로그램 비단잉어·연꽃 팔각 분수대", 4, 4, "prop", None, build_holo_koi_fountain),
    # 2. Cyberpunk Vehicles & Transit (12)
    ("cp-v1-prop-spinner-police-r", "치안국 스피너 순찰차 (측면)", 4, 2, "prop", None, build_spinner_police_r),
    ("cp-v1-prop-spinner-police-n", "치안국 스피너 순찰차 (정면)", 2, 3, "prop", None, build_spinner_police_n),
    ("cp-v1-prop-cyber-taxi-r", "체커 네온 사이버 택시 (측면)", 4, 2, "prop", None, build_cyber_taxi_r),
    ("cp-v1-prop-cyber-taxi-n", "체커 네온 사이버 택시 (정면)", 2, 3, "prop", None, build_cyber_taxi_n),
    ("cp-v1-prop-neon-coupe-r", "크림슨 네온 스트리트 쿠페 (측면)", 4, 2, "prop", None, build_neon_coupe_r),
    ("cp-v1-prop-neon-coupe-n", "크림슨 네온 스트리트 쿠페 (정면)", 2, 3, "prop", None, build_neon_coupe_n),
    ("cp-v1-prop-cyber-bike-r", "진홍 레이싱 사이버 바이크 (측면)", 2, 2, "prop", None, build_cyber_bike_r),
    ("cp-v1-prop-cyber-bike-n", "진홍 레이싱 사이버 바이크 (정면)", 1, 2, "prop", None, build_cyber_bike_n),
    ("cp-v1-prop-trauma-van-r", "트라우마 응급 장갑 구급밴 (측면)", 5, 2, "prop", None, build_trauma_van_r),
    ("cp-v1-prop-trauma-van-n", "트라우마 응급 장갑 구급밴 (정면)", 2, 3, "prop", None, build_trauma_van_n),
    ("cp-v1-prop-corp-apc-r", "기업 전술 장갑 수송차 APC (측면)", 5, 2, "prop", None, build_corp_apc_r),
    ("cp-v1-prop-maglev-car", "자기부상 모노레일 전동차", 7, 3, "prop", None, build_maglev_car),
    # 3. Night-Market Stalls, Kiosks, Vending & Street Tech (21)
    ("cp-v1-prop-yatai-ramen-stall", "야시장 네온 라멘 포장마차", 3, 3, "prop", None, build_yatai_ramen_stall),
    ("cp-v1-prop-yatai-cyberware-stall", "암시장 사이버웨어 노점 부스", 3, 3, "prop", None, build_yatai_cyberware_stall),
    ("cp-v1-prop-yatai-skewer-stall", "네온 합성꼬치·버블티 야시장 노점", 3, 3, "prop", None, build_yatai_skewer_stall),
    ("cp-v1-prop-vending-trio", "네온 스마트 자판기 3연속 뱅크", 3, 2, "prop", None, build_vending_trio),
    ("cp-v1-prop-vending-single", "소형 네온 음료 자판기", 1, 2, "prop", None, build_vending_single),
    ("cp-v1-prop-data-terminal-booth", "방음 후드 공중 넷 접속 단말 부스", 2, 3, "prop", None, build_data_terminal_booth),
    ("cp-v1-prop-holo-ad-totem-cyan", "시안 홀로그램 광고 토템", 2, 3, "prop", None, build_holo_ad_totem_cyan),
    ("cp-v1-prop-holo-ad-totem-pink", "마젠타 홀로그램 광고 토템", 2, 3, "prop", None, build_holo_ad_totem_pink),
    ("cp-v1-prop-neon-streetlamp-l", "시안 LED 절곡 가로등 (좌향)", 1, 3, "prop", None, build_neon_streetlamp_l),
    ("cp-v1-prop-neon-streetlamp-r", "마젠타·시안 트윈 보행자 조명주", 1, 3, "prop", None, build_neon_streetlamp_r),
    ("cp-v1-prop-crosswalk-signal", "미래형 보행자 횡단 신호등", 1, 3, "prop", None, build_crosswalk_signal),
    ("cp-v1-prop-security-mech-turret", "4족 보행 기업 경비 드론 포탑", 2, 2, "prop", None, build_security_mech_turret),
    ("cp-v1-prop-delivery-drone-pad", "화물 드론 착륙 패드와 쿼드콥터", 2, 2, "prop", None, build_delivery_drone_pad),
    ("cp-v1-prop-power-transformer-box", "스티커 고압 변압기 배전함", 2, 3, "prop", None, build_power_transformer_box),
    ("cp-v1-prop-cyber-dumpster", "산업용 강철 대형 쓰레기 수거함", 3, 2, "prop", None, build_cyber_dumpster),
    ("cp-v1-prop-plastic-crate-stack", "폴리머 화물 상자·냉각수 통 적재물", 2, 2, "prop", None, build_plastic_crate_stack),
    ("cp-v1-prop-alley-pipe-arch", "골목 공조 덕트·케이블 오버헤드 아치", 3, 3, "prop", None, build_alley_pipe_arch),
    ("cp-v1-prop-steam-manhole", "증기 분출 도로 맨홀 배수구", 2, 2, "prop", None, build_steam_manhole),
    ("cp-v1-prop-concrete-bench-led", "시안 언더글로 브루탈리즘 벤치", 2, 2, "prop", None, build_concrete_bench_led),
    ("cp-v1-prop-hazard-bollard-row", "가변형 해저드·시안 LED 볼라드 열", 3, 1, "fence", None, build_hazard_bollard_row),
    ("cp-v1-prop-chainlink-fence-h", "골목 경고 철망 보안 펜스", 3, 2, "fence", None, build_chainlink_fence_h),
    # 4. Bio-Engineered Cyber Street Trees & Planters (6)
    ("cp-v1-nat-neon-sakura-tree", "네온 사쿠라 광장 플랜터 가로수", 3, 4, "nature", None, build_neon_sakura_tree),
    ("cp-v1-nat-bio-ginkgo-tree", "바이오 에메랄드 은행나무 가로수", 3, 4, "nature", None, build_bio_ginkgo_tree),
    ("cp-v1-nat-sidewalk-cybertree", "시안 업라이트 보도 소형 사이버수", 2, 3, "nature", None, build_sidewalk_cybertree),
    ("cp-v1-nat-hydroponic-planter", "수경재배 발광 유리 바이오 화단", 3, 2, "nature", None, build_hydroponic_planter),
    ("cp-v1-nat-bamboo-led-box", "LED 업라이트 대나무 플랜터 박스", 2, 3, "nature", None, build_bamboo_led_box),
    ("cp-v1-nat-alley-weed-drums", "녹슨 화학 드럼통과 골목 양치식물", 2, 2, "nature", None, build_alley_weed_drums),
    # 5. Walkable Wet-Ground Neon Reflections & Sunken Mirror Puddles (5)
    ("cp-v1-decal-refl-pink", "젖은 노면 마젠타 네온 반사광", 2, 2, "ground_decal", None, build_decal_refl_pink),
    ("cp-v1-decal-refl-cyan", "젖은 노면 시안 네온 반사광", 2, 2, "ground_decal", None, build_decal_refl_cyan),
    ("cp-v1-decal-refl-amber", "젖은 노면 황금 텅스텐 반사광", 2, 2, "ground_decal", None, build_decal_refl_amber),
    ("cp-v1-decal-puddle-cyan", "시안 윤곽 음각 거울 물웅덩이", 3, 2, "ground_decal", None, build_decal_puddle_cyan),
    ("cp-v1-decal-puddle-pink", "마젠타 윤곽 음각 거울 물웅덩이", 3, 2, "ground_decal", None, build_decal_puddle_pink),
]

from props_pack_storefront_hawker import PACK_A_SPECS  # noqa: E402
from props_pack_alley_industrial import PACK_B_SPECS  # noqa: E402
from props_pack_overhead_decals import PACK_C_SPECS  # noqa: E402

SPECS.extend(PACK_A_SPECS)
SPECS.extend(PACK_B_SPECS)
SPECS.extend(PACK_C_SPECS)


def render_preview_sheet(saved_images: list[tuple[str, int, int, Image.Image]]) -> None:
    """Render a clean 2x contact sheet to /tmp/cp_v1_props_preview.png."""
    scale = 2
    cols = 6
    cell_w = 240
    cell_h = 285
    rows = (len(saved_images) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (24, 22, 36, 255))
    dr = ImageDraw.Draw(sheet)

    for idx, (pid, tw, th, im) in enumerate(saved_images):
        r, c_idx = divmod(idx, cols)
        ox = 8 + c_idx * cell_w
        oy = 8 + r * cell_h
        dr.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(38, 36, 54, 255), outline=(72, 74, 96, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px = ox + (cell_w - up.width) // 2
        py = oy + 12 + (cell_h - 42 - up.height) // 2
        # Subtle 16px*2 tile grid behind sprite
        for gy in range(0, up.height + 1, 16 * scale):
            dr.line([(px, py + gy), (px + up.width, py + gy)], fill=(52, 50, 72, 255))
        for gx in range(0, up.width + 1, 16 * scale):
            dr.line([(px + gx, py), (px + gx, py + up.height)], fill=(52, 50, 72, 255))
        sheet.alpha_composite(up, (px, py))
        short = pid.replace("cp-v1-", "")
        dr.text((ox + 8, oy + cell_h - 24), f"{short} ({tw}x{th})", fill=(196, 224, 228, 255))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH, format="PNG")


def render_qa_vehicles_sheet(saved_images: list[tuple[str, int, int, Image.Image]]) -> None:
    """Render a crisp 3x vehicle-only QA comparison sheet (-r next to -n) to .cache/cyberpunk-v1/qa_cp_34_vehs.png."""
    by_id = {pid: (tw, th, im) for pid, tw, th, im in saved_images}
    rows_layout: list[list[str]] = [
        [
            "cp-v1-prop-spinner-police-r",
            "cp-v1-prop-spinner-police-n",
            "cp-v1-prop-cyber-taxi-r",
            "cp-v1-prop-cyber-taxi-n",
        ],
        [
            "cp-v1-prop-trauma-van-r",
            "cp-v1-prop-trauma-van-n",
            "cp-v1-prop-cyber-bike-r",
            "cp-v1-prop-cyber-bike-n",
        ],
        [
            "cp-v1-prop-neon-coupe-r",
            "cp-v1-prop-neon-coupe-n",
            "cp-v1-prop-corp-apc-r",
        ],
        [
            "cp-v1-prop-maglev-car",
            "cp-v1-prop-scooter-delivery-box",
            "cp-v1-prop-scooter-row-3",
        ],
    ]

    scale = 3
    pad = 16
    card_pad_x = 14
    row_h = 212
    # Compute required width
    max_row_w = 0
    for r_ids in rows_layout:
        rw = pad
        for pid in r_ids:
            tw, th, im = by_id[pid]
            cw = max(im.width * scale + card_pad_x * 2, 168)
            rw += cw + 12
        max_row_w = max(max_row_w, rw + pad)

    sheet_h = pad + len(rows_layout) * row_h + 12
    sheet = Image.new("RGBA", (max_row_w, sheet_h), (18, 20, 34, 255))
    dr = ImageDraw.Draw(sheet)

    for r_idx, r_ids in enumerate(rows_layout):
        oy = pad + r_idx * row_h
        ox = pad
        for pid in r_ids:
            tw, th, im = by_id[pid]
            up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
            cw = max(up.width + card_pad_x * 2, 168)
            ch = row_h - 12
            dr.rectangle(
                [ox, oy, ox + cw, oy + ch],
                fill=(28, 32, 52, 255),
                outline=(72, 82, 118, 255),
            )
            px = ox + (cw - up.width) // 2
            py = oy + 12 + (ch - 42 - up.height) // 2
            # Crisp 16px*3 tile grid behind sprite
            dr.rectangle(
                [px - 1, py - 1, px + up.width, py + up.height],
                fill=(21, 24, 42, 255),
                outline=(52, 60, 92, 255),
            )
            for gy in range(0, up.height + 1, 16 * scale):
                dr.line([(px, py + gy), (px + up.width, py + gy)], fill=(42, 49, 76, 255))
            for gx in range(0, up.width + 1, 16 * scale):
                dr.line([(px + gx, py), (px + gx, py + up.height)], fill=(42, 49, 76, 255))
            sheet.alpha_composite(up, (px, py))
            short = pid.replace("cp-v1-prop-", "")
            dr.text(
                (ox + 8, oy + ch - 22),
                f"{short} ({tw}x{th} = {im.width}x{im.height})",
                fill=(206, 236, 248, 255),
            )
            ox += cw + 12

    QA_VEHS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(QA_VEHS_PATH, format="PNG")


def main() -> None:
    if len(SPECS) != 105:
        raise RuntimeError(f"Expected 105 specs, got {len(SPECS)}")

    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    expected_files = {f"{pid}.png" for pid, *_ in SPECS}
    for old in PROPS_DIR.glob("*.png"):
        if old.name not in expected_files:
            old.unlink()

    manifest_items: list[dict[str, object]] = []
    saved_images: list[tuple[str, int, int, Image.Image]] = []

    for pid, ko, tw, th, role, door, fn in SPECS:
        im = fn()
        if im.size != (tw * 16, th * 16):
            raise RuntimeError(f"Size mismatch for {pid}: expected {(tw * 16, th * 16)}, got {im.size}")
        fname = f"{pid}.png"
        save_png(im, fname, out_dir=PROPS_DIR)
        manifest_items.append(
            {
                "id": pid,
                "file": fname,
                "ko": ko,
                "w": tw,
                "h": th,
                "role": role,
                "door": door,
            }
        )
        saved_images.append((pid, tw, th, im))

    manifest_doc = {
        "version": 1,
        "count": len(manifest_items),
        "items": manifest_items,
    }
    tmp_manifest = MANIFEST_PATH.with_name(f".{MANIFEST_PATH.name}.tmp-{os.getpid()}")
    tmp_manifest.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_manifest, MANIFEST_PATH)

    render_preview_sheet(saved_images)
    render_qa_vehicles_sheet(saved_images)
    print(f"Generated {len(manifest_items)} cyberpunk props into {PROPS_DIR}")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Preview : {PREVIEW_PATH}")
    print(f"Veh QA  : {QA_VEHS_PATH}")


if __name__ == "__main__":
    main()
