#!/usr/bin/env python3
"""
Worker F06 — sky-island Bridges, Gates & Windmills (6 Gold Standard 3/4 Sprites)
Target palette: harness/object-gen-v2/palettes/sky-island.json (strict pv=0, av=0, zero #000000, zero text)

Sprites authored (16px grid):
  1. si-f18-str-marble-bridge-h.png    (6x3 = 96x48 px)  — Arched White-Marble Sky Bridge (horizontal)
  2. si-f18-str-rope-cloud-bridge-v.png (3x6 = 48x96 px)  — Swaying Cedar-Plank & Hemp-Rope Suspension Bridge (vertical)
  3. si-f18-str-wind-turbine-tower.png (5x7 = 80x112 px) — Tall Sky-Island Windmill Pylon
  4. si-f18-str-celeste-arch-gate.png  (6x5 = 96x80 px)  — Ancient Celeste Sanctuary Arch-Gate
  5. si-f18-str-balustrade-rail-h.png  (4x2 = 64x32 px)  — Seamless Carved Marble Cloud-Cliff Balustrade Fence
  6. si-f18-str-sky-stairway.png       (4x4 = 64x64 px)  — Grand White-Marble 3/4 Stepped Terrace Staircase
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/sky-island/ogv2-f180/pieces"


# =============================================================================
# Palette & Low-Level Pixel Canvas Primitives (No Flat Box Macros)
# =============================================================================


def load_palette(path: Path) -> Tuple[Palette, set[Tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    allowed: set[Tuple[int, int, int]] = set()
    for ramp_name, hex_list in data["ramps"].items():
        ramp_cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in palette ramp {ramp_name}")
            allowed.add(rgb)
            ramp_cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = ramp_cols
    return pal, allowed


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for subtle marble/wood grain."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hspan(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.px[x, y] = col

    def vspan(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def verify_canvas(
    canvas: PixelCanvas,
    allowed_rgb: set[Tuple[int, int, int]],
    sprite_id: str,
) -> Dict[str, int]:
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(canvas.h):
        for x in range(canvas.w):
            r, g, b, a = canvas.px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
                continue
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    if pv or av or pb or opaque == 0:
        raise RuntimeError(
            f"{sprite_id}: failed verification pv={pv} av={av} pb={pb} opaque={opaque}"
        )
    return {"pv": pv, "av": av, "pb": pb, "opaque": opaque}


# =============================================================================
# 1. si-f18-str-marble-bridge-h.png (6x3 = 96x48 px)
#    Arched White-Marble Sky Bridge (horizontal) — balustered top & bottom
#    parapets (ry=0 & ry=2) with passable 3/4 flagstone deck (ry=1) & glowing
#    cyan keystone crystals.
# =============================================================================


def build_marble_bridge_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 48)
    white = pal["white"]
    cool = pal["coolwhite"]
    cream = pal["cream"]
    stone = pal["stone"]
    concrete = pal["concrete"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]

    def camber_dy(x: int) -> int:
        """Gentle 3px bridge camber rising toward central keystone span."""
        dist = abs(x - 47.5)
        if dist < 13.0:
            return 0
        if dist < 26.0:
            return 1
        if dist < 38.0:
            return 2
        return 3

    def draw_cyan_gem(cx: int, cy: int, tall: bool = False) -> None:
        """Faceted glowing cyan aether crystal set in a gilt-bronze bezel."""
        ry_ext = 3 if tall else 2
        # Bronze bezel backing
        for dy in range(-ry_ext - 1, ry_ext + 2):
            span = max(0, 3 - abs(dy) // (2 if tall else 1))
            for dx in range(-span, span + 1):
                c.put(cx + dx, cy + dy, cha[2] if dx > 0 or dy > 0 else cha[5])
        # Crystal facets (top-left sunlit specular, bottom-right deep teal/glass)
        for dy in range(-ry_ext, ry_ext + 1):
            span = 2 if abs(dy) <= (1 if tall else 0) else 1
            if abs(dy) == ry_ext:
                span = 0
            for dx in range(-span, span + 1):
                if dx <= 0 and dy <= 0:
                    col = white[6] if (dx == -1 and dy == -1) or (dx == 0 and dy == -ry_ext) else glass[6]
                elif dx <= 0 or dy < 0:
                    col = teal[5] if (dx + dy) % 2 == 0 else glass[5]
                elif dx == span or dy == ry_ext:
                    col = glass[2]
                else:
                    col = glass[4]
                c.put(cx + dx, cy + dy, col)
        c.put(cx, cy, white[6])

    def draw_marble_pier(x0: int, x1: int, y_top: int, y_bot: int, has_gem: bool, is_center: bool) -> None:
        """Sculpted 3/4 marble bridge pier with beveled coping cap & fluted shaft."""
        w_p = x1 - x0 + 1
        # Soft outer contour on left/right/top
        c.hspan(x0 + 1, x1 - 1, y_top, stone[2])
        c.put(x0, y_top + 1, stone[2])
        c.put(x1, y_top + 1, stone[1])
        # 3/4 Top coping slab (4px visible top plane)
        for y in range(y_top + 1, y_top + 4):
            for x in range(x0 + 1, x1):
                if y == y_top + 1:
                    col = white[6]
                elif x < x0 + w_p // 2:
                    col = white[6] if (x + y) % 3 != 0 else cool[5]
                else:
                    col = white[5] if x < x1 - 1 else cool[4]
                c.put(x, y, col)
            c.put(x0, y, stone[2])
            c.put(x1, y, stone[1])
        # Coping front nosing + bronze fillet + shadow lip
        c.hspan(x0, x1, y_top + 4, white[4])
        c.put(x0, y_top + 4, stone[1])
        c.put(x1, y_top + 4, stone[0])
        c.hspan(x0 + 1, x1 - 1, y_top + 5, cha[5] if is_center else stone[2])
        c.put(x0 + 1, y_top + 5, cha[6] if is_center else stone[3])
        c.put(x0, y_top + 5, stone[1])
        c.put(x1, y_top + 5, stone[0])

        # Pier vertical body with recessed panel
        for y in range(y_top + 6, y_bot):
            c.put(x0, y, stone[1])
            c.put(x1, y, stone[0])
            for x in range(x0 + 1, x1):
                in_panel = (x0 + 2 <= x <= x1 - 2) and (y_top + 7 <= y <= y_bot - 3)
                if in_panel:
                    if x == x0 + 2 or y == y_top + 7:
                        col = cool[2]
                    elif x == x1 - 2 or y == y_bot - 3:
                        col = white[4]
                    else:
                        col = cool[3] if hnoise(x, y, 11) > 90 else white[2]
                else:
                    col = white[5] if x <= x0 + 2 else (white[3] if x >= x1 - 2 else white[4])
                c.put(x, y, col)
        # Pier base molding
        c.hspan(x0, x1, y_bot, stone[1])
        if y_bot - 1 > y_top + 6:
            c.hspan(x0 + 1, x1 - 1, y_bot - 1, white[2])

        # Bronze finial or cyan gem accent
        mid_x = (x0 + x1) // 2
        if is_center:
            # Twin bronze finial acorns on top of center pier
            c.hspan(mid_x - 2, mid_x + 2, y_top, cha[3])
            c.hspan(mid_x - 1, mid_x + 1, y_top - 1, cha[6])
            c.put(mid_x - 1, y_top - 1, yellow[5])
            c.put(mid_x + 2, y_top - 1, cha[2])
        else:
            c.hspan(mid_x - 1, mid_x + 1, y_top, cha[5])
            c.put(mid_x, y_top - 1, yellow[4])

        if has_gem and (y_bot - y_top) >= 10:
            draw_cyan_gem(mid_x, (y_top + 6 + y_bot - 1) // 2, tall=False)

    def draw_baluster(cx: int, y_top: int, y_bot: int) -> None:
        """Turned classical vase-profile marble baluster with 3D cylindrical shading."""
        h_b = y_bot - y_top + 1
        for i in range(h_b):
            y = y_top + i
            t = i / max(1, h_b - 1)
            # Classical profile: capital(0), narrow neck(0.22), wide belly(0.62), ankle(0.85), plinth(1.0)
            if i == 0 or i == h_b - 1:
                half = 1
            elif 0.16 <= t <= 0.34:
                half = 0
            elif 0.48 <= t <= 0.78:
                half = 2
            else:
                half = 1

            if half == 0:
                c.put(cx - 1, y, stone[2])
                c.put(cx, y, white[5])
                c.put(cx + 1, y, stone[1])
            elif half == 1:
                c.put(cx - 2, y, stone[2])
                c.put(cx - 1, y, white[5])
                c.put(cx, y, white[4])
                c.put(cx + 1, y, cool[2])
                c.put(cx + 2, y, stone[1])
            else:
                c.put(cx - 2, y, stone[2])
                c.put(cx - 1, y, white[6])
                c.put(cx, y, white[4])
                c.put(cx + 1, y, cool[2])
                c.put(cx + 2, y, stone[0])

    # -------------------------------------------------------------------------
    # A. Passable 3/4 Flagstone & Marble Deck (ry=1: y=15..32, low-contrast!)
    # -------------------------------------------------------------------------
    for x in range(0, 96):
        cdy = camber_dy(x)
        y_deck_n = 14 + cdy
        y_deck_s = 32 + cdy
        for y in range(y_deck_n, y_deck_s + 1):
            rel_y = y - y_deck_n
            # North curb shadow cast by north parapet onto deck top edge
            if rel_y == 0:
                c.put(x, y, cool[1])
                continue
            if rel_y == 1:
                c.put(x, y, cool[2])
                continue
            # Ornate inlaid bronze-and-azure runner borders at rel_y == 3 and rel_y == 14
            if rel_y in (3, 14):
                if x % 8 in (3, 4):
                    c.put(x, y, glass[5] if x % 8 == 3 else teal[4])
                else:
                    c.put(x, y, cha[6] if (x + rel_y) % 4 == 0 else cha[5])
                continue
            # Staggered low-contrast sky-marble ashlar flagstones (6px course height, 12px width)
            course = (rel_y - 2) // 4
            stag = 6 if (course % 2 == 1) else 0
            is_hjoint = ((rel_y - 2) % 4 == 0)
            is_vjoint = ((x + stag) % 12 == 0)
            if is_hjoint or is_vjoint:
                col = cool[2] if (x + y) % 5 == 0 else white[3]
            else:
                h = hnoise(x // 2, y // 2, 31)
                if rel_y in (8, 9) and (x % 16 in (7, 8)):
                    # Subtle celestial diamond medallion inlay along deck centerline
                    col = cool[5] if x % 16 == 7 else glass[5]
                elif h < 55:
                    col = cool[4]
                elif h < 165:
                    col = white[4]
                elif h < 225:
                    col = white[5]
                else:
                    col = cream[5]
            c.put(x, y, col)

    # -------------------------------------------------------------------------
    # B. North Parapet (ry=0: y=1..16) — Continuous arched coping + balusters + piers
    # -------------------------------------------------------------------------
    baluster_xs = [16, 23, 30, 37, 58, 65, 72, 79]
    # North plinth curb sitting along y = 12 + cdy .. 14 + cdy
    for x in range(10, 86):
        cdy = camber_dy(x)
        c.put(x, 12 + cdy, white[5])
        c.put(x, 13 + cdy, white[3])
        c.put(x, 14 + cdy, stone[1])

    # Carved north balusters with real air gaps between them
    for bx in baluster_xs:
        cdy = camber_dy(bx)
        draw_baluster(bx, 6 + cdy, 12 + cdy)

    # North 3/4 continuous arched marble coping rail (y = 2+cdy .. 6+cdy)
    for x in range(10, 86):
        cdy = camber_dy(x)
        yt = 2 + cdy
        c.put(x, yt, stone[2])
        c.put(x, yt + 1, white[6])
        c.put(x, yt + 2, white[5] if x % 12 != 0 else cool[3])
        c.put(x, yt + 3, white[4] if x % 12 != 0 else cool[2])
        c.put(x, yt + 4, stone[1])

    # Three North Piers: Left abutment (0..10), Center keystone pier (43..52), Right abutment (85..95)
    draw_marble_pier(1, 10, 3, 17, has_gem=True, is_center=False)
    draw_marble_pier(43, 52, 1, 14, has_gem=True, is_center=True)
    draw_marble_pier(85, 94, 3, 17, has_gem=True, is_center=False)

    # Flared stone wing-cheek steps at far left (x=0) and far right (x=95)
    for y in range(6, 36):
        c.put(0, y, stone[2] if y < 20 else stone[1])
        c.put(95, y, stone[1] if y < 20 else stone[0])

    # -------------------------------------------------------------------------
    # C. South Arched Spandrel, Vault Soffit & Keystone Crystals (ry=2: y=29..47)
    # -------------------------------------------------------------------------
    def arch_soffit_y(x: int) -> int:
        """Twin segmental arch cutouts under left span (13..41) & right span (54..82)."""
        if 13 <= x <= 41:
            u = (x - 27.0) / 14.5
            return int(round(41.5 + 5.5 * (u * u)))
        if 54 <= x <= 82:
            u = (x - 68.0) / 14.5
            return int(round(41.5 + 5.5 * (u * u)))
        return 47

    # Sculpt bridge masonry spandrel wall & arched voussoir rings below deck
    for x in range(1, 95):
        cdy = camber_dy(x)
        y_cornice = 36 + cdy
        y_arch = min(47, arch_soffit_y(x))
        for y in range(y_cornice, y_arch + 1):
            if y == y_cornice:
                col = stone[1]
            elif y == y_cornice + 1:
                col = cha[5] if x % 6 != 0 else yellow[4]
            elif y == y_arch and (13 <= x <= 41 or 54 <= x <= 82):
                # Dark vaulted arch soffit outline
                col = stone[0]
            elif y >= y_arch - 2 and (13 <= x <= 41 or 54 <= x <= 82):
                # Radial marble voussoir arch ring with joints
                joint = ((x - 13) % 5 == 0)
                col = cool[2] if joint else (white[5] if y == y_arch - 2 else white[3])
            else:
                # Ashlar spandrel masonry courses
                ash_joint = (y % 4 == 0) or ((x + (4 if (y // 4) % 2 else 0)) % 9 == 0)
                col = stone[3] if ash_joint else (concrete[5] if hnoise(x, y, 71) > 110 else white[2])
            c.put(x, y, col)

        # Deep 2px vaulted shadow soffit tucked under the arch lip (3/4 depth thickness!)
        if (15 <= x <= 39 or 56 <= x <= 80) and y_arch + 2 <= 47:
            if x < 27 or (54 <= x < 68):
                # Left inner vault thickness visible in 3/4 top-left view
                c.put(x, y_arch + 1, stone[1])
                if x < 24 or (56 <= x < 65):
                    c.put(x, y_arch + 2, stone[0])

    # South Parapet Rail & Balusters sitting atop the south deck edge (y = 28+cdy .. 36+cdy)
    for x in range(10, 86):
        cdy = camber_dy(x)
        c.put(x, 34 + cdy, white[4])
        c.put(x, 35 + cdy, white[2])
        c.put(x, 36 + cdy, stone[1])

    for bx in baluster_xs:
        cdy = camber_dy(bx)
        # Clear tiny shadow gap pockets on either side of south balusters so balustrade reads crisp
        for gy in range(31 + cdy, 34 + cdy):
            for gx in (bx - 3, bx + 3):
                c.put(gx, gy, stone[1])
        draw_baluster(bx, 30 + cdy, 35 + cdy)

    # South 3/4 Top Coping Rail
    for x in range(10, 86):
        cdy = camber_dy(x)
        yt = 27 + cdy
        c.put(x, yt, stone[2])
        c.put(x, yt + 1, white[6])
        c.put(x, yt + 2, white[5] if x % 12 != 0 else cool[3])
        c.put(x, yt + 3, white[3])
        c.put(x, yt + 4, stone[1])

    # South Piers extending down into full abutment pedestals + Central Arched Keystone Pier!
    draw_marble_pier(1, 10, 29, 46, has_gem=False, is_center=False)
    draw_marble_pier(43, 52, 26, 46, has_gem=False, is_center=True)
    draw_marble_pier(85, 94, 29, 46, has_gem=False, is_center=False)

    # Grounded pier base shadows at y=47 on left, center, right abutments
    c.hspan(1, 11, 47, stone[0])
    c.hspan(42, 53, 47, stone[0])
    c.hspan(84, 94, 47, stone[0])

    # Prominent Glowing Cyan Keystone Crystals on South Central Pier + Twin Abutments + Arch Crowns!
    draw_cyan_gem(47, 39, tall=True)
    draw_cyan_gem(5, 39, tall=False)
    draw_cyan_gem(90, 39, tall=False)
    # Smaller glowing cyan keystone prism at apex of each twin arch ring
    for ax in (27, 68):
        c.hspan(ax - 1, ax + 1, 38, cha[4])
        c.put(ax - 1, 39, glass[6])
        c.put(ax, 39, white[6])
        c.put(ax + 1, 39, teal[4])
        c.put(ax, 40, glass[4])

    # Subtle glowing cyan energy conduit line linking center keystone up to north keystone
    for wy in (36, 37):
        c.put(47, wy, glass[5])
        c.put(48, wy, teal[4])

    return c


# =============================================================================
# 2. si-f18-str-rope-cloud-bridge-v.png (3x6 = 48x96 px)
#    Swaying Cedar-Plank & Hemp-Rope Suspension Bridge (vertical) — brass
#    anchor posts, twin side ropes (rx=0, 2) & plank walkway (rx=1).
# =============================================================================


def build_rope_cloud_bridge_v(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 96)
    white = pal["white"]
    cool = pal["coolwhite"]
    stone = pal["stone"]
    cedar = pal["cedar"]
    floorwood = pal["floorwood"]
    wood = pal["wood"]
    straw = pal["straw"]
    earth = pal["earth"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    glass = pal["glass"]
    teal = pal["teal"]
    cream = pal["cream"]

    def sway_dx(y: int) -> int:
        """Subtle 1px windward sway & inward waist curve across the 96px span."""
        t = (y - 47.5) / 47.5
        if abs(t) < 0.32:
            return 1
        return 0

    def waist_inset(y: int) -> int:
        """Suspension bridge narrows slightly by 2px near mid-chasm."""
        dist = abs(y - 47.5)
        if dist < 20:
            return 2
        if dist < 34:
            return 1
        return 0

    def draw_stone_abutment_threshold(y0: int, y1: int, is_north: bool) -> None:
        """3/4 marble & sky-stone cliff-edge threshold sill at bridge ends."""
        for y in range(y0, y1 + 1):
            ry = y - y0
            for x in range(3, 45):
                if x in (3, 44) and (ry == 0 or ry == (y1 - y0)):
                    continue
                if x == 3 or y == y0:
                    col = stone[2]
                elif x == 44 or y == y1:
                    col = stone[0] if y == y1 else stone[1]
                elif ry in (1, 2):
                    col = white[6] if (x < 24 and ry == 1) else white[5]
                elif ry == (y1 - y0 - 1) and not is_north:
                    col = stone[2]
                else:
                    joint = (x % 10 == 0)
                    col = cool[2] if joint else (white[4] if hnoise(x, y, 17) > 95 else cool[4])
                c.put(x, y, col)
        # Central threshold bronze wear-plate welcoming footsteps onto rx=1
        plate_y = y1 - 2 if is_north else y0 + 2
        c.hspan(15, 32, plate_y - 1, cha[3])
        c.hspan(15, 32, plate_y, cha[6])
        c.hspan(15, 32, plate_y + 1, cha[4])
        for rx_bolt in (16, 20, 27, 31):
            c.put(rx_bolt, plate_y, yellow[5])

    def draw_brass_anchor_post(cx: int, y_base: int, tall: int = 13) -> Tuple[int, int]:
        """Cast-brass mooring bollard with marble plinth, tension drum & spherical finial."""
        y_top = y_base - tall
        # Square 3/4 marble & bronze base socket (9x5)
        for dy in range(-3, 2):
            for dx in range(-4, 5):
                px, py = cx + dx, y_base + dy
                if abs(dx) == 4 or dy == 1:
                    col = stone[0] if dy == 1 or dx == 4 else stone[2]
                elif dy == -3:
                    col = white[6] if dx <= 0 else white[4]
                else:
                    col = stone[4] if dx < 0 else stone[2]
                c.put(px, py, col)

        # Cylindrical cast-brass post shaft + coiled hemp rope collar
        for y in range(y_top + 4, y_base - 2):
            in_coil = (y_base - 6 <= y <= y_base - 3)
            if in_coil:
                c.put(cx - 3, y, straw[0])
                c.put(cx - 2, y, straw[4] if y % 2 == 0 else earth[4])
                c.put(cx - 1, y, straw[5] if y % 2 == 0 else straw[3])
                c.put(cx, y, straw[3] if y % 2 == 0 else earth[3])
                c.put(cx + 1, y, earth[2])
                c.put(cx + 2, y, straw[1])
                c.put(cx + 3, y, straw[0])
            else:
                c.put(cx - 3, y, cha[1])
                c.put(cx - 2, y, cha[6])
                c.put(cx - 1, y, yellow[4] if y % 3 != 0 else cha[7])
                c.put(cx, y, cha[5])
                c.put(cx + 1, y, cha[3])
                c.put(cx + 2, y, cha[2])
                c.put(cx + 3, y, cha[0])

        # Brass collar flange below orb
        c.hspan(cx - 3, cx + 3, y_top + 4, cha[2])
        c.hspan(cx - 2, cx + 2, y_top + 3, cha[6])

        # Gleaming 3/4 cast-brass orb finial + tiny cyan aether core pip
        orb_rows = [
            (-1, 1, [cha[2], cha[6], cha[2]]),
            (-2, 2, [cha[2], yellow[5], cha[7], cha[5], cha[1]]),
            (-2, 2, [cha[1], cha[7], glass[6], cha[4], cha[1]]),
            (-2, 2, [cha[1], cha[5], cha[4], cha[2], cha[0]]),
        ]
        for ry_i, (dx0, _dx1, cols) in enumerate(orb_rows):
            for i_c, col in enumerate(cols):
                c.put(cx + dx0 + i_c, y_top + ry_i - 1, col)
        return cx, y_top + 5

    # -------------------------------------------------------------------------
    # A. North & South Stone Abutment Sills (y=2..11 and y=85..94)
    # -------------------------------------------------------------------------
    draw_stone_abutment_threshold(2, 10, is_north=True)
    draw_stone_abutment_threshold(85, 94, is_north=False)

    # -------------------------------------------------------------------------
    # B. Twin Main Under-Deck Suspension Cables & 15 Cedar Walkway Planks (rx=1)
    # -------------------------------------------------------------------------
    for y in range(9, 87):
        sw = sway_dx(y)
        ins = waist_inset(y)
        lx_cab = 14 + ins + sw
        rx_cab = 33 - ins + sw
        # Braided hemp + dark iron core main load cables
        c.put(lx_cab - 1, y, straw[0])
        c.put(lx_cab, y, straw[4] if y % 2 == 0 else earth[3])
        c.put(lx_cab + 1, y, straw[1])

        c.put(rx_cab - 1, y, straw[0])
        c.put(rx_cab, y, straw[4] if y % 2 == 1 else earth[3])
        c.put(rx_cab + 1, y, straw[1])

    # 15 Transverse Cedar Planks (4px plank + 1px real sky gap between planks!)
    plank_ys = list(range(11, 84, 5))
    for p_idx, py in enumerate(plank_ys):
        sw = sway_dx(py)
        ins = waist_inset(py)
        jitter = ((p_idx * 5 + 1) % 3) - 1
        x_left = 11 + ins + sw + min(0, jitter)
        x_right = 36 - ins + sw + max(0, jitter)

        # Optional weathered notch on two mid-span planks for authentic hand-hewn feel
        notch_x = 24 if p_idx == 6 else (21 if p_idx == 10 else -1)

        # Top edge dark-wood soft contour
        c.hspan(x_left + 1, x_right - 1, py, wood[1])
        # 2px sunlit 3/4 cedar plank top face with wood grain & knot detail
        for dy in (1, 2):
            for x in range(x_left, x_right + 1):
                if x == notch_x and dy == 1:
                    c.put(x, py + dy, wood[1])
                    continue
                if x == x_left:
                    col = wood[1]
                elif x == x_right:
                    col = wood[0]
                else:
                    h = hnoise(x, p_idx * 7 + dy, 53)
                    if dy == 1 and x < x_left + 5:
                        col = cedar[6]
                    elif h < 45:
                        col = floorwood[3]
                    elif h < 140:
                        col = cedar[4]
                    elif h < 215:
                        col = cedar[5]
                    else:
                        col = floorwood[4]
                c.put(x, py + dy, col)

        # 1px front plank thickness shadow (3/4 depth)
        c.hspan(x_left + 1, x_right - 1, py + 3, wood[1])
        c.put(x_left, py + 3, wood[0])
        c.put(x_right, py + 3, wood[0])

        # Brass bolt heads + hemp lashing knots securing each plank to the twin load cables
        lx_knot = 14 + ins + sw
        rx_knot = 33 - ins + sw
        for kx in (lx_knot, rx_knot):
            c.put(kx, py + 1, yellow[4])
            c.put(kx, py + 2, cha[4])
            c.put(kx - 1, py + 1, straw[3])
            c.put(kx + 1, py + 2, earth[2])

    # -------------------------------------------------------------------------
    # C. Mid-Span Stanchions, Twin Braided Hemp Handrails & Rope X-Stays (rx=0, 2)
    # -------------------------------------------------------------------------
    # Anchor rope endpoints at North (y=12) and South (y=91) brass bollards
    nl_x, nl_y = draw_brass_anchor_post(8, 12, tall=10)
    nr_x, nr_y = draw_brass_anchor_post(39, 12, tall=10)

    def handrail_pos(t: float, is_left: bool) -> Tuple[int, int]:
        """Smooth catenary handrail curve in rx=0 (x=5..11) and rx=2 (x=36..42)."""
        y = int(round(nl_y + t * (80 - nl_y)))
        sag_in = int(round(3.0 * math.sin(math.pi * t)))
        sw = sway_dx(y)
        if is_left:
            x = 7 + sag_in + sw
        else:
            x = 40 - sag_in + sw
        return x, y

    # Vertical & diagonal hemp hanger ropes connecting handrail down to plank ends (drawn behind handrail)
    for step_i in range(1, 14):
        t = step_i / 14.0
        for is_left in (True, False):
            hx, hy = handrail_pos(t, is_left)
            deck_y = min(83, max(12, hy + 6))
            sw_d = sway_dx(deck_y)
            ins_d = waist_inset(deck_y)
            dx_end = (12 + ins_d + sw_d) if is_left else (35 - ins_d + sw_d)
            # Crisp 1px vertical/raking hemp stay rope
            c.line(hx, hy + 1, dx_end, deck_y, straw[3] if step_i % 2 == 0 else earth[3])
            # Subtle dark shadow companion pixel near top knot
            c.put(hx, hy + 2, straw[1])

    # Mid-span cedar-and-brass outrigger stanchions at y=36 and y=61
    for st_idx, st_y in enumerate((36, 61)):
        sw = sway_dx(st_y)
        ins = waist_inset(st_y)
        for is_left in (True, False):
            base_x = (11 + ins + sw) if is_left else (36 - ins + sw)
            top_x = base_x + (-2 if is_left else 2)
            top_y = st_y - 8
            for k in range(9):
                yk = st_y - k
                xk = int(round(base_x + (top_x - base_x) * (k / 8.0)))
                c.put(xk - 1, yk, wood[0])
                c.put(xk, yk, cedar[5] if is_left else cha[5])
                c.put(xk + 1, yk, wood[2] if is_left else cha[3])
            # Brass cap ring on stanchion
            c.hspan(top_x - 1, top_x + 1, top_y, yellow[4])
            c.hspan(top_x - 1, top_x + 1, top_y + 1, cha[4])

            # Fluttering sky-island cyan/cream wind pennant on alternating mid-span stanchions!
            if (st_idx == 0 and is_left) or (st_idx == 1 and not is_left):
                dir_p = -1 if is_left else 1
                for rp in range(1, 5):
                    px_f = top_x + dir_p * rp
                    py_f = top_y + 1 + (rp // 2)
                    c.put(px_f, py_f, glass[6] if rp <= 2 else teal[4])
                    if rp <= 3:
                        c.put(px_f, py_f + 1, cream[5] if rp == 1 else glass[3])

    # Draw thick 3px braided hemp handrail cables along left (rx=0) and right (rx=2)
    prev_pts: Dict[bool, Optional[Tuple[int, int]]] = {True: None, False: None}
    for i in range(76):
        t = i / 75.0
        for is_left in (True, False):
            hx, hy = handrail_pos(t, is_left)
            # Braided 3px rope cross-section with alternating diagonal strand highlights
            twist = (hy + (0 if is_left else 1)) % 3
            c.put(hx - 1, hy, straw[1] if twist != 0 else earth[1])
            c.put(hx, hy, straw[5] if twist == 0 else (yellow[4] if twist == 1 else straw[4]))
            c.put(hx + 1, hy, straw[0])
            prev_pts[is_left] = (hx, hy)

    # South Foreground Brass Anchor Posts (drawn last so foreground bollards overlap handrail ends cleanly!)
    draw_brass_anchor_post(8, 91, tall=11)
    draw_brass_anchor_post(39, 91, tall=11)

    return c


# =============================================================================
# 3. si-f18-str-wind-turbine-tower.png (5x7 = 80x112 px)
#    Tall Sky-Island Windmill Pylon — stone base, bronze gearhousing,
#    4-blade cream canvas sails & cyan power conduit.
# =============================================================================


def build_wind_turbine_tower(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 112)
    white = pal["white"]
    cool = pal["coolwhite"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    straw = pal["straw"]
    stone = pal["stone"]
    concrete = pal["concrete"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    glass = pal["glass"]
    teal = pal["teal"]
    steel = pal["steel"]

    cx_tower = 38
    hub_x, hub_y = 38, 38

    # -------------------------------------------------------------------------
    # A. Stepped 3/4 Octagonal Sky-Marble & Stone Foundation Plinth (y=86..110)
    # -------------------------------------------------------------------------
    # Soft bottom-right ground contact shadow
    for y in range(104, 111):
        dy = y - 104
        span_l = 24 - dy // 2
        span_r = 28 - dy // 2
        c.hspan(cx_tower - span_l, cx_tower + span_r, y, stone[0] if y < 110 else stone[1])

    # Lower & upper octagonal marble plinth steps (y=84..109)
    for y in range(99, 110):
        ry = y - 99
        x0, x1 = cx_tower - (22 if ry >= 2 else 20 + ry), cx_tower + (24 if ry >= 2 else 22 + ry)
        for x in range(x0, x1 + 1):
            if x == x0 or y == 99:
                col = stone[2] if x < cx_tower else stone[1]
            elif x == x1 or y == 109:
                col = stone[0]
            elif ry in (1, 2):
                col = white[6] if x < cx_tower else (white[5] if x < x1 - 4 else cool[3])
            elif ry == 3:
                col = cha[5] if x < cx_tower + 4 else cha[3]
            else:
                joint = ((x + (4 if ry > 6 else 0)) % 8 == 0) or (ry == 6)
                col = stone[2] if joint else (white[4] if x < cx_tower - 6 else (white[3] if x < cx_tower + 8 else stone[3]))
            c.put(x, y, col)

    for y in range(84, 101):
        ry = y - 84
        half_w = 17 + (ry // 6)
        x0, x1 = cx_tower - half_w, cx_tower + half_w
        for x in range(x0, x1 + 1):
            dx = x - cx_tower
            if x in (x0, x1):
                col = stone[1] if x == x0 else stone[0]
            elif ry == 0:
                col = stone[2]
            elif ry in (1, 2):
                col = white[6] if dx <= 0 else white[4]
            else:
                joint = (ry % 5 == 0) or ((x + (3 if (ry // 5) % 2 else 0)) % 7 == 0)
                col = (stone[2] if dx < 6 else stone[1]) if joint else (white[5] if dx < -7 else (white[4] if dx < 5 else stone[3]))
            c.put(x, y, col)

    # Arched Bronze Maintenance Doorway on front-left plinth (x=31..41, y=91..107)
    for y in range(91, 108):
        ry = y - 91
        arch_in = 2 if ry == 0 else (1 if ry == 1 else 0)
        dx0, dx1 = 31 + arch_in, 41 - arch_in
        for x in range(dx0, dx1 + 1):
            if x == dx0 or y == 91:
                col = stone[1]
            elif x == dx1 or y == 107:
                col = cha[1]
            elif x == dx0 + 1 or ry == 1:
                col = cha[6]
            elif x == dx1 - 1:
                col = cha[2]
            elif x == 36:
                col = cha[1]
            else:
                col = cha[4] if x < 36 else cha[3]
            c.put(x, y, col)
    # Glowing cyan porthole window + brass handle on turbine door
    for py in range(95, 98):
        for px in range(34, 38):
            c.put(px, py, glass[6] if (px == 35 and py == 95) else teal[4])
    c.put(38, 101, yellow[5])

    # -------------------------------------------------------------------------
    # B. Tapered Celeste Stone Pylon Shaft & Bronze Structural Bands (y=44..85)
    # -------------------------------------------------------------------------
    for y in range(44, 86):
        t = (y - 44) / 41.0
        half_w = int(round(11.0 + 4.5 * t))
        x0, x1 = cx_tower - half_w, cx_tower + half_w
        is_bronze_ring = y in (52, 53, 66, 67, 80, 81)
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if x == x0:
                col = cha[1] if is_bronze_ring else stone[1]
            elif x == x1:
                col = cha[0] if is_bronze_ring else stone[0]
            elif is_bronze_ring:
                is_rivet = (y in (52, 66, 80)) and ((x - x0) % 4 == 2)
                if is_rivet:
                    col = yellow[5] if u < 0.65 else cha[5]
                elif u < 0.28:
                    col = cha[6]
                elif u < 0.62:
                    col = cha[5]
                elif u < 0.85:
                    col = cha[3]
                else:
                    col = cha[2]
            else:
                joint = (y % 6 == 0) or ((x + (4 if (y // 6) % 2 else 0)) % 8 == 0)
                if joint:
                    col = cool[2] if u < 0.6 else stone[2]
                elif u < 0.25:
                    col = white[6] if hnoise(x, y, 41) > 120 else white[5]
                elif u < 0.58:
                    col = white[4] if hnoise(x, y, 42) > 90 else cool[4]
                elif u < 0.82:
                    col = cool[3]
                else:
                    col = stone[3]
            c.put(x, y, col)

    # Vertical slotted window louver on upper-left tower shaft (x=33..36, y=57..63)
    for wy in range(57, 64):
        c.put(33, wy, stone[1])
        c.put(34, wy, glass[5] if wy % 2 == 0 else glass[3])
        c.put(35, wy, teal[4] if wy % 2 == 0 else glass[2])
        c.put(36, wy, white[5])

    # -------------------------------------------------------------------------
    # C. Glowing Cyan Aether Power Conduit & Base Accumulator Pod (x=45..64, y=46..106)
    # -------------------------------------------------------------------------
    # Vertical glowing cyan conduit pipe clamped down right side of pylon (x=46..50, y=46..92)
    for y in range(46, 93):
        shift = (y - 46) // 11
        px = 45 + shift
        is_clamp = (y % 9 in (0, 1))
        if is_clamp:
            c.put(px - 1, y, cha[2])
            c.put(px, y, cha[6])
            c.put(px + 1, y, yellow[4])
            c.put(px + 2, y, cha[4])
            c.put(px + 3, y, cha[1])
        else:
            c.put(px - 1, y, glass[2])
            c.put(px, y, white[6] if y % 4 != 0 else glass[6])
            c.put(px + 1, y, teal[5] if y % 3 != 0 else glass[5])
            c.put(px + 2, y, glass[3])
            c.put(px + 3, y, stone[1])

    # Heavy Bronze & Cyan Crystal Accumulator Transformer Pod on right plinth (x=50..64, y=88..106)
    for y in range(88, 107):
        ry = y - 88
        for x in range(50, 64):
            if (ry == 0 or ry == 18) and (x in (50, 63)):
                continue
            if x == 50 or y == 88:
                col = cha[2]
            elif x == 63 or y == 106:
                col = cha[0]
            elif ry in (1, 2, 16, 17):
                col = cha[6] if x < 57 else cha[3]
            elif 53 <= x <= 60 and 4 <= ry <= 14:
                # Glowing cyan crystal core chamber with energy coils
                if ry in (7, 11):
                    col = cha[5] if x < 57 else cha[2]
                elif x <= 55:
                    col = white[6] if (x == 54 and ry in (5, 9, 13)) else glass[6]
                elif x <= 58:
                    col = teal[5]
                else:
                    col = glass[3]
            else:
                col = cha[5] if x < 56 else cha[2]
            c.put(x, y, col)
    # Finial terminal electrode atop accumulator pod
    c.hspan(55, 58, 86, cha[5])
    c.hspan(55, 58, 87, cha[3])
    c.put(56, 85, white[6])
    c.put(57, 85, glass[5])

    # -------------------------------------------------------------------------
    # D. 3/4 Riveted Bronze Gearhousing Nacelle, Side Gearwheel & Tail Vane (y=26..46)
    # -------------------------------------------------------------------------
    # Tail weather-vane fin extending right-back (x=53..70, y=27..39)
    for x in range(53, 71):
        t_v = (x - 53) / 17.0
        y_vt = int(round(32 - 5 * t_v))
        y_vb = int(round(36 + 2 * t_v))
        # Bronze vane boom
        c.put(x, 34, cha[5])
        c.put(x, 35, cha[2])
        if x >= 58:
            for y in range(y_vt, y_vb + 1):
                if y == y_vt or x == 70:
                    col = cha[2]
                elif y == y_vb:
                    col = cha[1]
                elif y == 34:
                    col = cha[6]
                else:
                    col = cream[5] if y < 34 else cream[3]
                c.put(x, y, col)

    # Exposed Toothed Brass Crown Gearwheel on right side of housing (cx=53, cy=39, r=6)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            dist2 = dx * dx + dy * dy
            if dist2 <= 38:
                ang_idx = int(round(math.atan2(dy, dx) * 12 / math.pi))
                if dist2 >= 26 and (ang_idx % 2 == 0):
                    continue
                if dist2 >= 22:
                    col = cha[1] if dx > 2 or dy > 2 else yellow[4]
                elif dist2 >= 9:
                    col = cha[5] if dx <= 0 else cha[3]
                else:
                    col = glass[5] if dist2 <= 4 else cha[2]
                c.put(53 + dx, 39 + dy, col)

    # Domed 3/4 Bronze Turbine Nacelle Body (x=24..53, y=26..45)
    for y in range(26, 46):
        ry = y - 26
        inset = 4 if ry == 0 else (2 if ry == 1 else (1 if ry in (2, 19) else 0))
        x0, x1 = 24 + inset, 53 - inset
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if x == x0 or ry == 0:
                col = cha[2]
            elif x == x1 or ry == 19:
                col = cha[0]
            elif ry in (1, 2):
                # Sunlit 3/4 curved bronze dome roof
                col = yellow[5] if (0.18 < u < 0.45 and ry == 1) else (cha[7] if u < 0.6 else cha[5])
            elif ry in (3, 4):
                col = cha[6] if u < 0.55 else cha[4]
            elif ry == 5:
                # Riveted bronze seam band
                col = yellow[5] if (x % 4 == 0 and u < 0.7) else cha[2]
            else:
                # Ribbed bronze housing side & front face
                if x in (30, 46):
                    col = cha[2]
                elif u < 0.3:
                    col = cha[6]
                elif u < 0.68:
                    col = cha[5] if hnoise(x, y, 61) > 70 else cha[4]
                else:
                    col = cha[3]
            c.put(x, y, col)

    # Top skylight dome / lightning finial atop bronze gearhousing (x=35..42, y=20..26)
    c.hspan(35, 42, 25, cha[4])
    c.hspan(36, 41, 24, glass[5])
    c.hspan(37, 40, 23, white[6])
    c.vspan(38, 18, 22, cha[6])
    c.put(38, 17, yellow[5])

    # -------------------------------------------------------------------------
    # E. 4-Blade Cream Canvas Windmill Sails (Diagonal X-Angle so all 4 fit crisp!)
    # -------------------------------------------------------------------------
    # Angles in radians: 4 diagonal blades (-132°, -42°, +48°, +138°)
    blade_angles = [
        math.radians(-132.0),
        math.radians(-42.0),
        math.radians(48.0),
        math.radians(138.0),
    ]
    # Compact inner bronze-and-hemp hub bracing ring connecting inner spars (r=11)
    brace_pts = [
        (int(round(hub_x + 11.0 * math.cos(a))), int(round(hub_y + 11.0 * math.sin(a))))
        for a in blade_angles
    ]
    for i_t in range(4):
        c.line(brace_pts[i_t][0], brace_pts[i_t][1], brace_pts[(i_t + 1) % 4][0], brace_pts[(i_t + 1) % 4][1], cha[4])

    # Render each of the 4 wooden-spar + billowing cream-canvas sails
    for b_idx, ang in enumerate(blade_angles):
        ux, uy = math.cos(ang), math.sin(ang)
        # Trailing perpendicular unit vector (clockwise rotation: canvas unfurls to one side of spar!)
        vx, vy = -uy, ux

        # Fill canvas sail cloth across r = 8.0 .. 33.5, trailing width w = 1.0 .. 9.5
        for py in range(2, 78):
            for px in range(2, 78):
                dx = px - hub_x
                dy = py - hub_y
                r_proj = dx * ux + dy * uy
                w_proj = dx * vx + dy * vy
                if 8.0 <= r_proj <= 33.5:
                    # Tapered trapezoid sail shape: narrow at root (7px), broad mid-tip (9.5px)
                    max_w = 6.5 + 3.0 * ((r_proj - 8.0) / 25.5)
                    if 0.6 <= w_proj <= max_w:
                        is_outer_edge = (w_proj >= max_w - 0.95) or (r_proj >= 32.6) or (r_proj <= 8.9)
                        is_batten = (abs((r_proj - 9.0) % 6.0) < 0.58)
                        is_seam = abs(w_proj - max_w * 0.52) < 0.45
                        if is_outer_edge:
                            col = wood[2] if is_batten else kinari[1]
                        elif is_batten:
                            col = cedar[2] if w_proj > max_w * 0.6 else cedar[4]
                        elif is_seam:
                            col = cream[3]
                        else:
                            # Top-left daylight makes upper blades brighter, lower blades gently shaded
                            sun = (-dx * 0.65 - dy * 0.75)
                            billow = math.sin(math.pi * (w_proj / max_w))
                            if sun > 4 and billow > 0.45:
                                col = white[6] if billow > 0.8 else cream[6]
                            elif billow > 0.35:
                                col = cream[5] if b_idx in (0, 1, 3) else kinari[4]
                            else:
                                col = cream[4] if sun > -6 else cream[3]
                        c.put(px, py, col)

        # Crisp Cedar & Bronze Main Spar Spine (r = 5 .. 35) drawn over leading edge of each sail
        for step in range(10, 72):
            r_s = step * 0.5
            sx = int(round(hub_x + r_s * ux))
            sy = int(round(hub_y + r_s * uy))
            # 2px thick sturdy wooden spar with bronze tip ferrule
            is_tip = r_s >= 33.0
            c.put(sx, sy, yellow[4] if is_tip else (cedar[5] if b_idx in (0, 3) else cedar[4]))
            c.put(
                int(round(sx - vx * 0.9)),
                int(round(sy - vy * 0.9)),
                cha[2] if is_tip else wood[1],
            )

    # Central Protruding Bronze Rotor Boss & Glowing Cyan Dynamo Core (cx=38, cy=38)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 <= 26:
                if d2 >= 18:
                    col = cha[1] if (dx > 1 or dy > 1) else cha[5]
                elif d2 >= 8:
                    col = yellow[5] if (dx < 0 and dy < 0) else (cha[6] if dx <= 0 else cha[3])
                elif d2 >= 3:
                    col = glass[6] if (dx <= 0 and dy <= 0) else teal[4]
                else:
                    col = white[6]
                c.put(hub_x + dx, hub_y + dy, col)

    return c


# =============================================================================
# 4. si-f18-str-celeste-arch-gate.png (6x5 = 96x80 px)
#    Ancient Celeste Sanctuary Arch-Gate — winged stone pillars, carved
#    sun-halo lintel & floating central sapphire prism.
# =============================================================================


def build_celeste_arch_gate(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(96, 80)
    white = pal["white"]
    cool = pal["coolwhite"]
    cream = pal["cream"]
    stone = pal["stone"]
    concrete = pal["concrete"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    navy = pal["navy"]

    # -------------------------------------------------------------------------
    # A. Carved Sun-Halo Crown Rising Above Lintel Apex (cx=47.5, cy=14, y=1..20)
    # -------------------------------------------------------------------------
    # Radiating gilt-bronze sun spikes around upper celestial arc
    ray_angles_deg = [-162, -140, -118, -98, -82, -62, -40, -18]
    for idx_r, deg in enumerate(ray_angles_deg):
        rad = math.radians(deg)
        r_inner = 11.5
        r_outer = 16.5 if idx_r in (1, 3, 4, 6) else 14.5
        for step in range(int(r_inner * 2), int(r_outer * 2) + 1):
            rr = step * 0.5
            rx_p = int(round(47.5 + rr * math.cos(rad)))
            ry_p = int(round(15.0 + rr * math.sin(rad) * 0.85))
            is_tip = rr >= r_outer - 0.8
            c.put(rx_p, ry_p, yellow[5] if is_tip else cha[6])
            c.put_if_empty(rx_p + 1, ry_p, cha[3])
            c.put_if_empty(rx_p - 1, ry_p, cha[4])

    # Sculpted annular marble-and-bronze Sun-Halo ring (outer rx=13, ry=10; open sky eye inside!)
    for py in range(3, 18):
        for px in range(32, 64):
            dx = (px - 47.5) / 13.0
            dy = (py - 15.0) / 10.5
            d = math.sqrt(dx * dx + dy * dy)
            if 0.62 <= d <= 1.02:
                if d >= 0.92 or d <= 0.70:
                    col = cha[2] if px > 48 else cha[5]
                elif d >= 0.82:
                    col = white[6] if px < 49 else white[4]
                else:
                    col = yellow[5] if py < 10 and px < 50 else cha[6]
                c.put(px, py, col)

    # Central zenith sun-disc medallion at top of halo (x=45..50, y=2..7)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                px, py = 47 + dx, 5 + dy
                if abs(dx) + abs(dy) == 3:
                    col = cha[3]
                elif dx <= 0 and dy <= 0:
                    col = white[6]
                else:
                    col = yellow[5] if dy <= 0 else orange[4]
                c.put(px, py, col)

    # -------------------------------------------------------------------------
    # B. Twin Sculpted Feathered Stone Wings on Left & Right Capitals (y=19..50)
    # -------------------------------------------------------------------------
    def draw_stone_wing(is_left: bool) -> None:
        anchor_x = 15 if is_left else 80
        dir_x = -1 if is_left else 1
        # 4 overlapping stepped feather pinions sweeping upward and outward
        pinions = [
            (20, 14, 5),  # Top longest primary feather
            (26, 13, 5),  # Second primary feather
            (32, 11, 5),  # Third secondary feather
            (38, 8, 5),   # Lower tertial feather curl
        ]
        for f_idx, (y_start, span_w, thick_h) in enumerate(pinions):
            for step in range(span_w + 1):
                px = anchor_x + dir_x * step
                rise = (step * (3 - min(2, f_idx))) // 4
                py_top = y_start - rise
                py_bot = py_top + thick_h - (step // 5)
                for py in range(py_top, py_bot + 1):
                    if step == span_w or py == py_top:
                        col = cha[5] if is_left else cha[4]
                        if py == py_top and step < span_w - 1:
                            col = white[6] if is_left else white[5]
                    elif py == py_bot:
                        col = stone[1] if is_left else stone[0]
                    elif py == py_top + 1:
                        col = white[6] if is_left else cool[5]
                    elif py == py_bot - 1:
                        col = cool[2] if is_left else stone[3]
                    else:
                        col = white[4] if (step + f_idx) % 3 != 0 else cool[4]
                    c.put(px, py, col)
                # Gilt bronze quill rachis line inside each pinion
                c.put(px, py_top + 1, yellow[4] if step < 4 else white[6])

        # Wing shoulder volute boss where feathers join pillar capital
        for dy in range(22, 42):
            for dx_w in range(0, 4):
                px = anchor_x + dir_x * dx_w
                if dy in (22, 41):
                    col = cha[2]
                elif dx_w == 0:
                    col = cha[6] if is_left else cha[4]
                else:
                    col = white[5] if is_left else white[3]
                c.put(px, dy, col)

    draw_stone_wing(is_left=True)
    draw_stone_wing(is_left=False)

    # -------------------------------------------------------------------------
    # C. Grand 3/4 Arched Marble Entablature & Cornice Lintel (x=10..85, y=13..37)
    # -------------------------------------------------------------------------
    def lintel_top_y(x: int) -> int:
        dist = abs(x - 47.5)
        if dist < 14:
            return 13
        if dist < 26:
            return 14
        if dist < 35:
            return 15
        return 16

    def arch_opening_y(x: int) -> int:
        """Vaulted sanctuary portal soffit spanning x=28..67."""
        if 28 <= x <= 67:
            u = (x - 47.5) / 20.0
            return int(round(27.0 + 10.0 * (u * u)))
        return 38

    for x in range(10, 86):
        yt = lintel_top_y(x)
        yb = arch_opening_y(x)
        for y in range(yt, yb + 1):
            ry = y - yt
            if x in (10, 85) and ry < 2:
                continue
            if x == 10 or y == yt:
                col = stone[2]
            elif x == 85:
                col = stone[0]
            elif ry in (1, 2, 3):
                # Broad 3/4 sunlit marble roof-table plane of the gate entablature!
                joint = ((x - 10) % 12 == 0)
                if joint and ry > 1:
                    col = cool[3]
                elif ry == 1:
                    col = white[6]
                else:
                    col = white[5] if x < 56 else cool[4]
            elif ry == 4:
                # Projecting upper bronze cornice molding
                col = yellow[5] if (x % 6 == 0 and x < 64) else (cha[6] if x < 55 else cha[4])
            elif ry == 5:
                col = stone[1]
            elif 6 <= ry <= 9:
                # Carved celeste frieze with golden sun-wave relief & cyan star pips
                wave = ((x + ry) % 8 in (0, 1))
                if ry in (7, 8) and (x % 16 == 8) and (20 <= x <= 76):
                    col = glass[6] if ry == 7 else teal[4]
                elif wave:
                    col = cha[6] if x < 52 else cha[4]
                else:
                    col = white[3] if hnoise(x, y, 81) > 90 else cool[2]
            elif ry == 10:
                col = cha[3]
            elif y == yb and 28 <= x <= 67:
                col = stone[0]
            elif y >= yb - 2 and 28 <= x <= 67:
                # Sculpted marble architrave voussoir ring around the portal opening
                v_joint = ((x - 28) % 5 == 0)
                col = stone[2] if v_joint else (white[5] if y == yb - 2 else white[3])
            else:
                ash = (y % 4 == 0) or ((x + 5) % 10 == 0)
                col = stone[2] if ash else white[4]
            c.put(x, y, col)

        # 3/4 Inner arch vault thickness visible on the left half of the arch (x=29..45)
        if 29 <= x <= 45:
            c.put(x, yb + 1, stone[1])
            if x <= 39:
                c.put(x, yb + 2, stone[0])

    # -------------------------------------------------------------------------
    # D. Twin Fluted Celeste Marble Pillars & Stepped Pedestals (rx=0..1 & rx=4..5)
    # -------------------------------------------------------------------------
    def draw_sanctuary_pillar(x_center: int, is_left_pillar: bool) -> None:
        # 1. Column Capital (y=29..34, width 18px: x_center-9 .. x_center+8)
        for y in range(29, 35):
            ry = y - 29
            expand = 2 if ry <= 1 else (1 if ry <= 3 else 0)
            x0 = x_center - 7 - expand
            x1 = x_center + 7 + expand
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = stone[1]
                elif x == x1:
                    col = stone[0]
                elif ry in (0, 4):
                    col = cha[6] if x < x_center + 2 else cha[3]
                elif ry == 1:
                    col = yellow[4] if (x - x0) % 3 == 1 else cha[5]
                else:
                    col = white[5] if x < x_center else cool[3]
                c.put(x, y, col)

        # 2. Fluted Marble Shaft with Glowing Cyan Rune Channel (y=35..61, width 15px)
        sx0, sx1 = x_center - 7, x_center + 7
        for y in range(35, 62):
            is_band = y in (47, 48)
            for x in range(sx0, sx1 + 1):
                dx = x - x_center
                if x == sx0:
                    col = cha[1] if is_band else stone[1]
                elif x == sx1:
                    col = cha[0] if is_band else stone[0]
                elif is_band:
                    col = yellow[5] if abs(dx) <= 1 else (cha[6] if dx < 0 else cha[3])
                elif abs(dx) <= 1 and (38 <= y <= 58) and y not in (46, 49):
                    # Recessed glowing cyan/sapphire sanctuary rune channel!
                    if dx == -1:
                        col = glass[6] if y % 4 != 0 else white[6]
                    elif dx == 0:
                        col = teal[5] if y % 3 != 0 else blue[4]
                    else:
                        col = blue[2]
                else:
                    # Classical vertical marble fluting
                    flute = dx in (-5, -3, 3, 5)
                    if dx < -2:
                        col = cool[3] if flute else white[6]
                    elif dx <= 2:
                        col = white[4]
                    elif dx <= 5:
                        col = stone[3] if flute else cool[3]
                    else:
                        col = stone[2]
                c.put(x, y, col)

        # 3. Stepped 3/4 Marble & Bronze Sanctuary Pedestal Base (y=62..78, width 22px)
        for y in range(62, 79):
            ry = y - 62
            step_out = 0 if ry < 3 else (2 if ry < 12 else 4)
            px0 = x_center - 8 - step_out
            px1 = x_center + 8 + step_out
            # Clamp gently so portal rx=2..3 (x=32..63) stays clear except 1px curb lip
            if is_left_pillar:
                px1 = min(31, px1)
                px0 = max(4, px0)
            else:
                px0 = max(64, px0)
                px1 = min(91, px1)
            for x in range(px0, px1 + 1):
                if x == px0:
                    col = stone[1]
                elif x == px1 or y == 78:
                    col = stone[0]
                elif ry in (0, 3, 12):
                    col = white[6] if x < x_center + 3 else white[4]
                elif ry in (1, 13):
                    col = white[5] if x < x_center else cool[3]
                elif ry == 4:
                    col = cha[5] if x < x_center + 2 else cha[3]
                else:
                    # Recessed bronze-framed relief panel on pedestal face
                    in_cartouche = (px0 + 4 <= x <= px1 - 4) and (6 <= ry <= 10)
                    if in_cartouche:
                        if x in (px0 + 4, px1 - 4) or ry in (6, 10):
                            col = cha[5] if x < x_center else cha[2]
                        elif abs(x - x_center) <= 1 and ry == 8:
                            col = glass[6]
                        else:
                            col = cool[2]
                    else:
                        col = white[4] if x < x_center else (cool[3] if x < px1 - 3 else stone[3])
                c.put(x, y, col)

    draw_sanctuary_pillar(20, is_left_pillar=True)
    draw_sanctuary_pillar(75, is_left_pillar=False)

    # Subtle inner portal threshold curbstones hugging pillar bases (x=31..33, x=62..64, y=73..78)
    for y in range(73, 79):
        for lx, rx_s in ((31, 62), (32, 63)):
            c.put(lx, y, white[5] if y == 73 else (stone[0] if y == 78 else cool[3]))
            c.put(rx_s, y, white[5] if y == 73 else (stone[0] if y == 78 else stone[3]))

    # -------------------------------------------------------------------------
    # E. Floating Central Multi-Faceted Sapphire Prism (cx=47.5, cy=29, y=19..39)
    # -------------------------------------------------------------------------
    # Golden keystone clasp at arch crown (x=45..50, y=17..20) emitting suspension beam
    c.hspan(45, 50, 18, cha[5])
    c.hspan(46, 49, 19, yellow[5])
    c.put(47, 20, glass[6])
    c.put(48, 20, glass[5])

    # Multi-faceted octahedral Sapphire & Cyan Aether Prism (height 18px: y=21..38, max width 12px)
    prism_cy = 29.5
    for py in range(21, 39):
        t_v = abs(py - prism_cy) / 9.0
        half_w = int(round(5.6 * (1.0 - t_v)))
        x0 = 47 - half_w
        x1 = 48 + half_w
        for px in range(x0, x1 + 1):
            is_border = (px == x0 or px == x1 or py in (21, 38))
            is_upper = py < prism_cy
            is_left_f = px <= 47
            if is_border:
                col = blue[2] if (is_upper and is_left_f) else navy[1]
            elif py == int(prism_cy):
                # Bright equatorial girdle facet
                col = white[6] if is_left_f else glass[5]
            elif is_upper and is_left_f:
                # Sunlit crown facet: brilliant starlight white + ice cyan + sky sapphire
                col = white[6] if (px >= 45 and py >= 25) else (glass[6] if (px + py) % 2 == 0 else blue[5])
            elif is_upper and not is_left_f:
                col = blue[4] if px <= 50 else blue[3]
            elif not is_upper and is_left_f:
                col = glass[5] if px >= 46 else blue[3]
            else:
                col = blue[2] if px <= 50 else navy[2]
            c.put(px, py, col)

    # Crisp central vertical ridge + 4 orbiting celestial starlight motes around the floating prism!
    for py in range(22, 38):
        c.put(47, py, white[6] if py <= 30 else glass[5])
    for mx, my, mcol in (
        (38, 27, glass[6]),
        (57, 27, glass[6]),
        (40, 34, yellow[5]),
        (55, 34, yellow[5]),
    ):
        c.put(mx, my, white[6])
        c.put(mx + 1, my, mcol)
        c.put(mx, my + 1, teal[4] if mcol == glass[6] else cha[5])

    return c


# =============================================================================
# 5. si-f18-str-balustrade-rail-h.png (4x2 = 64x32 px)
#    Seamless Carved Marble Cloud-Cliff Balustrade Fence (horizontal,
#    3/4 top coping rail + carved balusters, 100% tileable x=0 <-> x=63).
# =============================================================================


def build_balustrade_rail_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    white = pal["white"]
    cool = pal["coolwhite"]
    cream = pal["cream"]
    stone = pal["stone"]
    concrete = pal["concrete"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    glass = pal["glass"]
    teal = pal["teal"]

    # -------------------------------------------------------------------------
    # A. Continuous 3/4 Bottom Cloud-Cliff Plinth Curb (y=24..31, full x=0..63)
    # -------------------------------------------------------------------------
    for x in range(64):
        # 2px sunlit 3/4 top ledge of the lower plinth (y=24..25)
        joint_top = (x % 16 == 0)
        c.put(x, 24, stone[2])
        c.put(x, 25, cool[3] if joint_top else white[6])
        c.put(x, 26, cool[2] if joint_top else white[5])
        # Molded front curb face with ashlar block joints & bronze weep-bosses (y=27..29)
        ash_joint = ((x + 8) % 16 == 0)
        c.put(x, 27, stone[2] if ash_joint else white[4])
        if x in (15, 47):
            # Decorative gilt-bronze drainage boss set into lower curb
            c.put(x - 1, 28, cha[5])
            c.put(x, 28, yellow[4])
            c.put(x + 1, 28, cha[2])
        else:
            c.put(x, 28, stone[2] if ash_joint else (cool[3] if hnoise(x, 28, 91) > 95 else white[3]))
        c.put(x, 29, stone[3] if not ash_joint else stone[1])
        # Grounded cliff-lip base molding & dark stone contact line (y=30..31)
        c.put(x, 30, stone[1])
        c.put(x, 31, stone[0])

    # -------------------------------------------------------------------------
    # B. Six Carved Classical Vase-Turned Marble Balusters (y=12..24)
    #    3 in Left Bay (x=9, 16, 23) + 3 in Right Bay (x=40, 47, 54)
    #    Real transparent sky gaps between balusters!
    # -------------------------------------------------------------------------
    baluster_centers = (9, 16, 23, 40, 47, 54)
    for bx in baluster_centers:
        # Profile across 13 vertical rows (y=12..24):
        # 12: abacus cap (w=5)
        # 13: neck ring (w=3)
        # 14..15: slender neck (w=3)
        # 16: upper shoulder (w=5)
        # 17..20: sculpted pear belly with bronze/fluted band at y=18 (w=5)
        # 21..22: tapered ankle (w=3)
        # 23..24: square base torus sitting on plinth (w=5)
        for y in range(12, 25):
            ry = y - 12
            wide = ry in (0, 4, 5, 6, 7, 8, 11, 12)
            if not wide:
                c.put(bx - 1, y, stone[2] if ry != 1 else stone[1])
                c.put(bx, y, white[5] if ry != 1 else cool[3])
                c.put(bx + 1, y, stone[1])
            else:
                if ry == 0:
                    # Shadow right under top coping overhang
                    cols = [stone[2], cool[3], white[4], cool[2], stone[1]]
                elif ry == 6:
                    # Subtle gilt-bronze belly ring around each baluster!
                    cols = [cha[2], yellow[4], cha[6], cha[4], cha[1]]
                elif ry in (5, 7):
                    # Sunlit curved marble belly
                    cols = [stone[2], white[6], white[5], cool[3], stone[1]]
                elif ry in (11, 12):
                    # Base plinth cushion
                    cols = [stone[2], white[5], white[4], cool[2], stone[0]]
                else:
                    cols = [stone[2], white[5], white[4], cool[2], stone[1]]
                for dx_i, col in enumerate(cols):
                    c.put(bx - 2 + dx_i, y, col)

    # -------------------------------------------------------------------------
    # C. Continuous 3/4 Top Marble Coping Rail (y=5..12, full x=0..63)
    # -------------------------------------------------------------------------
    for x in range(64):
        slab_joint = ((x + 8) % 16 == 0)
        # Soft dark-stone upper contour
        c.put(x, 5, stone[2])
        # 4px sunlit 3/4 horizontal top plane of coping rail (y=6..9)
        c.put(x, 6, cool[4] if slab_joint else white[6])
        c.put(x, 7, cool[3] if slab_joint else (white[6] if hnoise(x, 7, 101) > 85 else cool[5]))
        c.put(x, 8, cool[3] if slab_joint else white[5])
        # Crisp sunlit front bullnose edge (y=9)
        c.put(x, 9, white[4] if slab_joint else white[6])
        # Front vertical fascia + bronze inlay strip + deep soffit shadow (y=10..12)
        c.put(x, 10, stone[3] if slab_joint else white[3])
        c.put(x, 11, cha[5] if (x % 4 != 0) else yellow[4])
        c.put(x, 12, stone[1])

    # -------------------------------------------------------------------------
    # D. Seamless Center Pier (x=27..36) & Wrap-Around Seam Pier (x=60..63 + x=0..3)
    #    Projecting 1px above rail (y=3..30) with Bronze Rosettes & Cyan Gems!
    # -------------------------------------------------------------------------
    def draw_pier_column(xs: Sequence[int], center_idx: float) -> None:
        n_w = len(xs)
        for idx, x in enumerate(xs):
            is_left_edge = (idx == 0)
            is_right_edge = (idx == n_w - 1)
            rel = idx - center_idx

            # Projecting 3/4 Pier Cap (y=3..11)
            c.put(x, 3, stone[2] if not is_right_edge else stone[1])
            for y in (4, 5, 6, 7):
                if is_left_edge:
                    col = stone[2]
                elif is_right_edge:
                    col = stone[1]
                elif y == 4 or rel < 0:
                    col = white[6]
                else:
                    col = white[5]
                c.put(x, y, col)
            c.put(x, 8, stone[1] if is_right_edge else (stone[2] if is_left_edge else white[4]))
            c.put(x, 9, cha[1] if is_right_edge else (cha[2] if is_left_edge else (yellow[5] if rel < 0 else cha[5])))
            c.put(x, 10, stone[0] if is_right_edge else stone[1])

            # Sculpted Pier Die Body (y=11..25)
            for y in range(11, 26):
                if is_left_edge:
                    col = stone[1]
                elif is_right_edge:
                    col = stone[0]
                elif 13 <= y <= 22 and (1 <= idx <= n_w - 2):
                    # Recessed sunken panel with gilt-bronze border & glowing cyan crystal heart
                    if idx in (1, n_w - 2) or y in (13, 22):
                        col = cha[5] if (idx == 1 or y == 13) else cha[2]
                    elif abs(rel) <= 1.1 and 16 <= y <= 19:
                        if rel < 0 and y <= 17:
                            col = white[6]
                        elif rel <= 0.6 and y <= 18:
                            col = glass[6]
                        else:
                            col = teal[4]
                    else:
                        col = cool[2] if rel > 0 else white[3]
                else:
                    col = white[5] if rel < 0 else white[3]
                c.put(x, y, col)

            # Projecting Pier Plinth Foot (y=26..31)
            c.put(x, 26, stone[1] if is_right_edge else white[6])
            c.put(x, 27, stone[0] if is_right_edge else (white[4] if rel < 0 else cool[3]))
            c.put(x, 28, stone[0] if is_right_edge else (cha[5] if rel < 0 else cha[3]))
            c.put(x, 29, stone[0] if is_right_edge else stone[2])
            c.put(x, 30, stone[1] if not is_right_edge else stone[0])
            c.put(x, 31, stone[0])

    # Full 10px center pier at x=27..36
    draw_pier_column(list(range(27, 37)), center_idx=4.5)
    # Seamless 8px wrap-around boundary pier split across x=60..63 (left half) + x=0..3 (right half)!
    draw_pier_column([60, 61, 62, 63, 0, 1, 2, 3], center_idx=3.5)

    # -------------------------------------------------------------------------
    # E. Sculpted Gilt-Bronze Finial Acorns on Piers & Cliff-Edge Corbel Modillions
    # -------------------------------------------------------------------------
    def draw_pier_finial_acorn(left_xs: Sequence[int], right_xs: Sequence[int]) -> None:
        # Bronze pedestal ring sitting on top of pier cap (y=2..3)
        for x in left_xs:
            c.put(x, 3, cha[5])
            c.put(x, 2, yellow[5])
        for x in right_xs:
            c.put(x, 3, cha[3])
            c.put(x, 2, cha[5])
        # Acorn/orb crown (y=0..1)
        if len(left_xs) >= 2 and len(right_xs) >= 2:
            c.put(left_xs[0], 2, cha[2])
            c.put(right_xs[-1], 2, cha[1])
            c.put(left_xs[1], 1, white[6])
            c.put(right_xs[0], 1, yellow[4])
            c.put(left_xs[0], 1, cha[5])
            c.put(right_xs[1], 1, cha[2])
            c.put(left_xs[1], 0, cha[6])
            c.put(right_xs[0], 0, cha[3])

    # Center pier finial (x=30..33) + wrap-around boundary pier finial (x=62..63 + x=0..1)
    draw_pier_finial_acorn([30, 31], [32, 33])
    draw_pier_finial_acorn([62, 63], [0, 1])

    # Carved Marble Cloud-Cliff Corbel Modillions along lower curb (under each baluster!)
    for bx in baluster_centers:
        # Sculpted bracket block projecting out of lower curb (y=27..30)
        c.put(bx - 2, 27, stone[2])
        c.put(bx - 1, 27, white[6])
        c.put(bx, 27, white[5])
        c.put(bx + 1, 27, cool[3])
        c.put(bx + 2, 27, stone[1])

        c.put(bx - 2, 28, stone[2])
        c.put(bx - 1, 28, white[5])
        c.put(bx, 28, cool[4])
        c.put(bx + 1, 28, stone[3])
        c.put(bx + 2, 28, stone[1])

        c.put(bx - 1, 29, stone[2])
        c.put(bx, 29, white[4])
        c.put(bx + 1, 29, stone[2])

        c.put(bx - 1, 30, stone[1])
        c.put(bx, 30, stone[2])
        c.put(bx + 1, 30, stone[0])

    # Subtle inlaid cyan aether navigation pips in the top coping rail midway across each bay
    for gx in (16, 47):
        c.put(gx - 1, 7, cha[5])
        c.put(gx, 7, glass[6])
        c.put(gx + 1, 7, teal[4])
        c.put(gx, 8, glass[4])

    # Carved inner bay spandrel corner brackets tucked beneath top rail next to piers
    for corner_x, dir_c in ((4, 1), (26, -1), (37, 1), (59, -1)):
        c.put(corner_x, 13, white[4] if dir_c > 0 else cool[2])
        c.put(corner_x + dir_c, 13, stone[2])
        c.put(corner_x, 14, cool[3] if dir_c > 0 else stone[2])
        c.put(corner_x, 15, stone[1])

    return c


# =============================================================================
# 6. si-f18-str-sky-stairway.png (4x4 = 64x64 px)
#    Grand White-Marble 3/4 Stepped Terrace Staircase with bronze orb newel posts.
# =============================================================================


def build_sky_stairway(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 64)
    white = pal["white"]
    cool = pal["coolwhite"]
    cream = pal["cream"]
    stone = pal["stone"]
    concrete = pal["concrete"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    navy = pal["navy"]

    # -------------------------------------------------------------------------
    # A. Upper Terrace Landing Sill (x=13..50, y=3..10) + 8 Stepped Marble Treads
    # -------------------------------------------------------------------------
    # Upper landing top apron (y=3..9)
    c.hspan(13, 50, 3, stone[2])
    for y in range(4, 10):
        for x in range(13, 51):
            if 25 <= x <= 38:
                # Ceremonial azure & bronze runner origin at upper landing
                if x in (25, 38):
                    col = cha[6] if x == 25 else cha[4]
                elif y == 4:
                    col = cha[5]
                elif 30 <= x <= 33 and 6 <= y <= 7:
                    col = white[6] if x == 30 else glass[6]
                else:
                    col = blue[4] if (x + y) % 3 != 0 else blue[5]
            else:
                joint = (x % 9 == 0)
                col = cool[3] if joint else (white[6] if y <= 5 else white[5])
            c.put(x, y, col)

    # 8 Grand 3/4 Marble Steps descending from y=10 down to y=61!
    # Each step has:
    #   - 4px horizontal sunlit tread (bright marble + azure/gold runner)
    #   - 1px crisp front nosing highlight
    #   - 2px vertical shaded riser (strong 3/4 step readability at 1x!)
    step_defs = [
        (10, 4, 2, 13, 50),  # Step 1 (y=10..15)
        (16, 4, 2, 13, 50),  # Step 2 (y=16..21)
        (22, 4, 2, 13, 50),  # Step 3 (y=22..27)
        (28, 4, 2, 13, 50),  # Step 4 (y=28..33)
        (34, 4, 2, 13, 50),  # Step 5 (y=34..39)
        (40, 4, 2, 13, 50),  # Step 6 (y=40..45)
        (46, 5, 2, 12, 51),  # Step 7 (y=46..52, begins gentle outward flare)
        (53, 6, 3, 10, 53),  # Step 8 (y=53..61, grand lower plaza apron step)
    ]

    for s_idx, (y0, tread_h, riser_h, sx0, sx1) in enumerate(step_defs):
        # 1. Horizontal Sunlit Tread + Front Nosing
        for dy in range(tread_h):
            y = y0 + dy
            is_nosing = (dy == tread_h - 1)
            is_back_crease = (dy == 0)
            for x in range(sx0, sx1 + 1):
                in_runner = (25 <= x <= 38)
                if in_runner:
                    if x in (25, 38):
                        col = yellow[5] if is_nosing else (cha[4] if is_back_crease else cha[6])
                    elif x in (26, 37):
                        col = cha[5] if not is_back_crease else cha[3]
                    elif is_nosing:
                        col = glass[6] if x in (31, 32) else blue[5]
                    elif is_back_crease:
                        col = blue[2]
                    else:
                        # Subtle geometric celestial diamond weave down central runner
                        weave = ((x + s_idx) % 4 == 0) and (dy == 2)
                        col = glass[5] if weave else (blue[4] if x < 34 else blue[3])
                else:
                    # Flanking white-marble step treads with subtle staggered block joints
                    joint = ((x + (4 if s_idx % 2 else 0)) % 11 == 0)
                    # Side shadow cast by left cheek wall onto left 2px of tread
                    if x <= sx0 + 1:
                        col = cool[3] if not is_nosing else white[5]
                    elif is_nosing:
                        col = cool[4] if joint else white[6]
                    elif is_back_crease:
                        col = cool[3]
                    elif joint:
                        col = cool[3]
                    else:
                        h = hnoise(x, y, 121 + s_idx)
                        col = white[6] if h > 170 else (white[5] if h > 55 else cool[5])
                c.put(x, y, col)

        # 2. Vertical Shaded Step Riser (creates unmistakable 3/4 staircase depth!)
        for r_dy in range(riser_h):
            y = y0 + tread_h + r_dy
            is_bottom_crease = (r_dy == riser_h - 1)
            for x in range(sx0, sx1 + 1):
                in_runner = (25 <= x <= 38)
                if in_runner:
                    if x in (25, 38):
                        col = cha[2] if is_bottom_crease else cha[3]
                    elif x in (26, 37):
                        col = cha[1] if is_bottom_crease else cha[2]
                    else:
                        col = navy[1] if is_bottom_crease else blue[1]
                else:
                    joint = ((x + (4 if s_idx % 2 else 0)) % 11 == 0)
                    if s_idx == 7 and is_bottom_crease:
                        col = stone[0]
                    elif is_bottom_crease:
                        col = stone[2] if x < 32 else stone[1]
                    elif joint:
                        col = stone[2]
                    else:
                        col = cool[2] if x < 36 else stone[3]
                c.put(x, y, col)

    # Ground contact shadow strip beneath bottom flared apron step (y=62)
    c.hspan(9, 54, 62, stone[0])

    # -------------------------------------------------------------------------
    # B. Raking 3/4 Marble Cheek Walls / Stringer Balustrades (rx=0 & rx=3, y=14..46)
    # -------------------------------------------------------------------------
    for is_left in (True, False):
        wx0, wx1 = (4, 13) if is_left else (50, 59)
        for y in range(13, 47):
            # Stepped/raking coping profile descending alongside the steps
            rake_top = 13 + ((y - 13) // 12) * 0  # Continuous raking wall from y=13..46
            # Diagonal raking coping top plane runs along y_cope(x) — sloped downward in y!
            pass

        # Sculpt 3 stepped balustrade stringer tiers connecting upper newel (y=16) to lower newel (y=40)
        tiers = [
            (15, 26, wx0 + (1 if is_left else 0), wx1 - (0 if is_left else 1)),
            (24, 36, wx0, wx1),
            (33, 46, wx0 - (1 if is_left else 0), wx1 + (0 if is_left else 1)),
        ]
        for t_idx, (ty0, ty1, tx0, tx1) in enumerate(tiers):
            for y in range(ty0, ty1 + 1):
                ry = y - ty0
                for x in range(tx0, tx1 + 1):
                    if x == tx0:
                        col = stone[1]
                    elif x == tx1:
                        col = stone[0] if not is_left else stone[2]
                    elif ry == 0:
                        col = stone[2]
                    elif ry in (1, 2, 3):
                        # Broad 3/4 sunlit marble stringer coping top!
                        col = white[6] if (ry == 1 or x < (tx0 + tx1) // 2) else white[5]
                    elif ry == 4:
                        col = cha[5] if x < (tx0 + tx1) // 2 + 1 else cha[3]
                    else:
                        # Sunken side relief panel with glowing cyan diamond pip
                        mid_tx = (tx0 + tx1) // 2
                        if (tx0 + 2 <= x <= tx1 - 2) and (6 <= ry <= ty1 - ty0 - 2):
                            if abs(x - mid_tx) <= 1 and ry == 8:
                                col = white[6] if x == mid_tx else glass[5]
                            else:
                                col = cool[2] if is_left else stone[3]
                        else:
                            col = white[4] if is_left else cool[3]
                    c.put(x, y, col)

    # -------------------------------------------------------------------------
    # C. Four Ornate Marble Newel Pedestals with Gleaming Bronze Orb Finials!
    #    2 Upper Terrace Newels (y=1..18) + 2 Grand Flared Lower Newels (y=37..62)
    # -------------------------------------------------------------------------
    def draw_newel_post_with_bronze_orb(
        x0: int,
        x1: int,
        y_ped_top: int,
        y_ped_bot: int,
        orb_radius: int,
    ) -> None:
        mid_x = (x0 + x1) // 2

        # 1. Sculpted 3/4 Marble Newel Pedestal Block
        for y in range(y_ped_top, y_ped_bot + 1):
            ry = y - y_ped_top
            h_ped = y_ped_bot - y_ped_top
            flare = 1 if ry >= h_ped - 3 else 0
            px0, px1 = max(1, x0 - flare), min(62, x1 + flare)
            for x in range(px0, px1 + 1):
                if x == px0:
                    col = stone[1]
                elif x == px1 or y == y_ped_bot:
                    col = stone[0]
                elif ry == 0:
                    col = stone[2]
                elif ry in (1, 2):
                    # 3/4 top cap slab of marble pedestal
                    col = white[6] if x <= mid_x else white[5]
                elif ry == 3:
                    col = cha[6] if x <= mid_x else cha[3]
                elif ry == h_ped - 3:
                    col = white[5] if x <= mid_x else white[4]
                else:
                    # Framed bronze-and-cyan medallion on front of newel pedestal
                    in_frame = (x0 + 2 <= x <= x1 - 2) and (5 <= ry <= h_ped - 5)
                    if in_frame:
                        if x in (x0 + 2, x1 - 2) or ry in (5, h_ped - 5):
                            col = cha[5] if (x == x0 + 2 or ry == 5) else cha[2]
                        elif abs(x - mid_x) <= 1 and abs(ry - h_ped // 2) <= 1:
                            col = white[6] if (x == mid_x and ry <= h_ped // 2) else glass[6]
                        else:
                            col = cool[2]
                    else:
                        col = white[5] if x < mid_x else (white[3] if x < x1 - 1 else stone[3])
                c.put(x, y, col)

        # 2. Gilt-Bronze Calyx Neck Collar supporting the Orb (y = y_ped_top - 2 .. y_ped_top + 1)
        c.hspan(mid_x - 2, mid_x + 2, y_ped_top, cha[2])
        c.hspan(mid_x - 3, mid_x + 3, y_ped_top - 1, cha[5])
        c.put(mid_x - 2, y_ped_top - 1, yellow[5])
        c.put(mid_x + 3, y_ped_top - 1, cha[1])

        # 3. Gleaming 3D Cast-Bronze Celestial Orb Finial (top-left specular + cyan equator pip!)
        orb_cy = y_ped_top - 1 - orb_radius
        r_sq = (orb_radius + 0.35) ** 2
        border_sq = (orb_radius - 0.65) ** 2
        for dy in range(-orb_radius, orb_radius + 1):
            for dx in range(-orb_radius, orb_radius + 1):
                d2 = dx * dx + dy * dy
                if d2 <= r_sq:
                    px, py = mid_x + dx, orb_cy + dy
                    if d2 >= border_sq:
                        col = cha[2] if (dx < 0 and dy < 0) else cha[0]
                    elif dy == 0 and abs(dx) <= orb_radius - 1:
                        # Subtle celestial bronze/cyan astrolabe band around orb equator
                        if dx == -1:
                            col = white[6]
                        elif dx == 0:
                            col = glass[6]
                        elif dx < 0:
                            col = yellow[5]
                        else:
                            col = cha[4]
                    else:
                        # Spherical Phong-like pixel cluster shading in locked cha/yellow/orange ramps
                        light = -dx * 0.68 - dy * 0.73
                        if light >= orb_radius * 0.55:
                            col = white[6] if (dx == -orb_radius // 2 and dy == -orb_radius // 2) else yellow[5]
                        elif light >= orb_radius * 0.22:
                            col = cha[7]
                        elif light >= -orb_radius * 0.15:
                            col = cha[6] if dy < 0 else cha[5]
                        elif light >= -orb_radius * 0.50:
                            col = cha[4]
                        else:
                            col = cha[2]
                    c.put(px, py, col)

        # Tiny apex finial pip on top of bronze orb
        c.put(mid_x, orb_cy - orb_radius - 1, yellow[4])

    # Upper Left & Right Terrace Newel Posts (x=4..13 and x=50..59, y=8..20, orb_radius=3)
    draw_newel_post_with_bronze_orb(4, 13, 8, 20, orb_radius=3)
    draw_newel_post_with_bronze_orb(50, 59, 8, 20, orb_radius=3)

    # Grand Foreground Left & Right Flared Newel Posts (x=2..12 and x=51..61, y=45..62, orb_radius=4)
    draw_newel_post_with_bronze_orb(2, 12, 45, 62, orb_radius=4)
    draw_newel_post_with_bronze_orb(51, 61, 45, 62, orb_radius=4)

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("si-f18-str-marble-bridge-h", (96, 48), build_marble_bridge_h),
    ("si-f18-str-rope-cloud-bridge-v", (48, 96), build_rope_cloud_bridge_v),
    ("si-f18-str-wind-turbine-tower", (80, 112), build_wind_turbine_tower),
    ("si-f18-str-celeste-arch-gate", (96, 80), build_celeste_arch_gate),
    ("si-f18-str-balustrade-rail-h", (64, 32), build_balustrade_rail_h),
    ("si-f18-str-sky-stairway", (64, 64), build_sky_stairway),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F06 sky-island bridges, gates & windmills (6 3/4 structure sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f06_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
            stage_png = stage_root / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            # Reload staged PNG from disk and re-verify palette/alpha/pure-black 100%
            reloaded = Image.open(stage_png).convert("RGBA")
            rpx = reloaded.load()
            for y in range(reloaded.height):
                for x in range(reloaded.width):
                    r, g, b, a = rpx[x, y]
                    if a == 0:
                        continue
                    if a != 255:
                        raise RuntimeError(f"{sprite_id}: disk reload alpha={a} at ({x},{y})")
                    if (r, g, b) == (0, 0, 0):
                        raise RuntimeError(f"{sprite_id}: disk reload #000000 at ({x},{y})")
                    if (r, g, b) not in allowed_rgb:
                        raise RuntimeError(
                            f"{sprite_id}: disk reload palette violation {(r, g, b)} at ({x},{y})"
                        )
            staged_files.append((sprite_id, stage_png, stats, expected_dim))

        # Copy verified 1x PNGs from tempfile staging directory to final destination
        for sprite_id, stage_png, stats, (w, h) in staged_files:
            dest_png = args.out / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            digest = hashlib.sha256(dest_png.read_bytes()).hexdigest()
            fill_pct = 100.0 * stats["opaque"] / (w * h)
            if args.preview_4x_dir is not None:
                im = Image.open(dest_png).convert("RGBA")
                im4 = im.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.preview_4x_dir / f"{sprite_id}_4x.png", format="PNG")
            print(
                f"[OK] {sprite_id}.png ({w}x{h}) "
                f"opaque={stats['opaque']} ({fill_pct:.1f}%) "
                f"pv={stats['pv']} av={stats['av']} pb={stats['pb']} sha256={digest}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
