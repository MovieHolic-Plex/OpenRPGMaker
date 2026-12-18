#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V26) — Hunter-Gate Dungeon Expedition & Monster Lair Props.

Handcrafted 16px-grid 3/4 top-down pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` with zero pure-black pixels
(`#000000 = 0`), binary alpha (`av = 0`), material-specific `ramp[0]` contours,
crisp top-left lighting, clear 3/4 top planes, 2-tone opaque contact shadows,
and ZERO letters/numbers/text.

Generates 10 Hunter-Gate Dungeon & Lair Pieces:
  1. hg-f18-dng-crystal-weigh-station.png (2x2 = 32x32, low_furniture)
  2. hg-f18-dng-dynamite-detonator.png    (2x2 = 32x32, small_prop)
  3. hg-f18-dng-bone-pile-relic.png       (2x2 = 32x32, small_prop)
  4. hg-f18-dng-ancient-stele-tablet.png  (2x3 = 32x48, tall_furniture)
  5. hg-f18-dng-frozen-hunter-camp.png    (3x2 = 48x32, low_furniture)
  6. hg-f18-dng-charred-watchtower.png    (3x4 = 48x64, structure)
  7. hg-f18-dng-chitin-egg-cluster.png    (2x2 = 32x32, low_furniture)
  8. hg-f18-dng-webbed-supply-pod.png     (2x2 = 32x32, low_furniture)
  9. hg-f18-dng-void-lantern-post.png     (1x3 = 16x48, tall_furniture)
 10. hg-f18-dng-broken-golem-core.png     (3x2 = 48x32, low_furniture)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v26.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_ellipse_shadow(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float,
    inner_c: Color | None = None, outer_c: Color | None = None
) -> None:
    ic = inner_c or C("asphalt", 0)
    oc = outer_c or C("pavement", 0)
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry)))
    x0 = max(0, int(math.floor(cx - rx)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / max(0.5, ry)
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.5, rx)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.p_under(x, y, ic if d2 <= 0.58 else oc)


def draw_rect_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) and y in (y0, y1):
                continue
            edge = min(x - x0, x1 - x, y1 - y)
            cv.p_under(
                x, y,
                C("asphalt", 0) if (y <= y0 + 1 and edge >= 2) else C("pavement", 0),
            )


def draw_box_34(
    cv: Canvas,
    x0: int, y0: int, x1: int, y1: int,
    top_h: int,
    ramp: str,
    top_idx: int = 4,
    front_idx: int = 2,
    outline: Color | None = None,
) -> None:
    """Crisp 3/4 rectangular prism with top-left bevel lighting and soft contour."""
    out_c = outline or C(ramp, 0)
    ym = y0 + top_h
    # Outer contour (clipped top corners by 1px for crisp 3/4 silhouette if wide)
    cv.rect(x0, y0, x1, y1, out_c)
    # Top 3/4 surface
    for y in range(y0 + 1, ym):
        for x in range(x0 + 1, x1):
            hi = 1 if (y == y0 + 1 or x == x0 + 1) else (0 if x < (x0 + x1) // 2 + 2 else -1)
            cv.p(x, y, C(ramp, top_idx + hi))
    # Front lip ridge
    cv.hline(x0 + 1, x1 - 1, ym, C(ramp, top_idx + 1))
    # Front vertical face
    for y in range(ym + 1, y1):
        for x in range(x0 + 1, x1):
            shade = 0 if x < x1 - 2 else -1
            if y == y1 - 1:
                shade -= 1
            cv.p(x, y, C(ramp, max(1, front_idx + shade)))


def draw_crystal_shard(
    cv: Canvas, cx: int, y_bot: int, w: int, h: int, ramp: str, tilt: int = 0
) -> None:
    """Faceted 3/4 mana crystal prism with bright left facet and crisp outline."""
    y_top = y_bot - h + 1
    for dy in range(h):
        y = y_top + dy
        shift = (tilt * (h - 1 - dy)) // max(1, h - 1)
        half = min(w // 2, (dy + 1) if dy < 3 else w // 2)
        lx = cx + shift - half
        rx = cx + shift + (w - 1 - half if dy >= 2 else half)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (y_top, y_bot):
                cv.p(x, y, C(ramp, 1))
            elif x <= cx + shift:
                cv.p(x, y, C("white", 6) if (dy <= 2 and x == lx + 1) else C(ramp, 5))
            else:
                cv.p(x, y, C(ramp, 3 if dy > h // 2 else 4))


# ==============================================================================
# 1. hg-f18-dng-crystal-weigh-station (2x2 = 32x32, low_furniture)
# ==============================================================================
def build_crystal_weigh_station() -> Canvas:
    cv = Canvas(32, 32)
    draw_rect_shadow(cv, 2, 26, 30, 30)

    # Under-table folding steel legs & lower shelf (x=3..28, y=18..29)
    # Left & right tubular legs
    for lx in (3, 26):
        cv.rect(lx, 18, lx + 2, 28, C("steel", 0))
        cv.vline(lx + 1, 19, 27, C("steel", 3 if lx == 3 else 2))
        # Rubber leveling foot
        cv.hline(lx, lx + 2, 28, C("kuro", 1))
    # Back inner legs
    for lx in (6, 23):
        cv.vline(lx, 19, 25, C("steel", 1))
        cv.vline(lx + 1, 19, 25, C("steel", 2))

    # Lower cross-shelf (x=6..25, y=22..25) with stowed blue sample case
    cv.rect(6, 22, 25, 25, C("steel", 0))
    cv.hline(7, 24, 23, C("steel", 3))
    cv.hline(7, 24, 24, C("steel", 1))
    # Stowed rugged blue mana-core case on lower shelf (x=9..19, y=19..24)
    draw_box_34(cv, 9, 19, 19, 24, top_h=2, ramp="blue", top_idx=3, front_idx=2, outline=C("navy", 0))
    cv.p(11, 22, C("steel", 5))
    cv.p(17, 22, C("steel", 5))
    cv.hline(13, 15, 22, C("glass", 5))

    # Rugged Portable Field Table Deck (x=2..29, y=8..19, 8px deep 3/4 top!)
    draw_box_34(cv, 2, 8, 29, 19, top_h=7, ramp="steel", top_idx=4, front_idx=2, outline=C("steel", 0))
    # Brushed steel panel seams & rubberized corner bumpers on table deck
    for bx, by in ((2, 8), (28, 8), (2, 15), (28, 15)):
        cv.rect(bx, by, bx + 1, by + 1, C("kuro", 1))
    cv.vline(16, 9, 14, C("steel", 3))
    # Tactical hazard trim on front apron (y=17, alternating orange/dark chevrons, NO text)
    for x in range(4, 28):
        cv.p(x, 17, C("orange", 4) if ((x // 2) % 2 == 0) else C("kuro", 1))
    cv.p(5, 16, C("steel", 6))
    cv.p(26, 16, C("steel", 5))

    # --- LEFT SIDE: Digital Mana-Crystal Scale + Glowing Shard Heap (x=4..17, y=1..15) ---
    # Scale body housing (x=4..17, y=9..15)
    draw_box_34(cv, 4, 9, 17, 15, top_h=3, ramp="ibushi", top_idx=4, front_idx=2, outline=C("kuro", 0))
    # Angled dark glass bar-graph indicator window (x=6..15, y=12..14) — pure LED bars, ZERO digits!
    cv.rect(5, 12, 16, 14, C("glass", 0))
    cv.p(6, 13, C("teal", 4))
    cv.p(7, 13, C("teal", 5))
    cv.p(8, 13, C("glass", 6))
    cv.p(10, 13, C("orange", 4))
    cv.p(11, 13, C("orange", 5))
    cv.p(13, 13, C("white", 6))
    cv.p(15, 13, C("red", 4))

    # Concave stainless weighing pan (x=5..16, y=6..10)
    cv.rect(5, 7, 16, 10, C("steel", 1))
    cv.hline(6, 15, 7, C("steel", 5))
    cv.hline(6, 15, 8, C("steel", 3))
    cv.hline(6, 15, 9, C("steel", 6))

    # Heaped glowing cyan & amber mana shards on pan (y=1..8)
    draw_crystal_shard(cv, 8, 8, 3, 6, "glass", tilt=-1)
    draw_crystal_shard(cv, 11, 8, 4, 8, "teal", tilt=0)
    draw_crystal_shard(cv, 14, 8, 3, 6, "orange", tilt=1)
    # Extra small gem splinters & white core glints
    cv.p(7, 7, C("orange", 5))
    cv.p(6, 8, C("orange", 4))
    cv.p(11, 2, C("white", 6))
    cv.p(10, 4, C("white", 6))
    cv.p(14, 4, C("orange", 5))
    cv.p(15, 7, C("glass", 6))

    # --- RIGHT SIDE: Open Armored Sample Case & Assay Tools (x=19..28, y=4..14) ---
    # Raised open lid at back (x=19..27, y=4..8)
    cv.rect(19, 4, 27, 8, C("kuro", 0))
    cv.rect(20, 5, 26, 7, C("navy", 2))
    cv.hline(20, 26, 4, C("kuro", 3))
    # Case base tray on tabletop (x=19..27, y=8..14)
    cv.rect(19, 8, 27, 14, C("kuro", 0))
    cv.rect(20, 9, 26, 12, C("navy", 1))
    cv.hline(20, 26, 13, C("kuro", 3))
    # Sorted sample crystals nestled in foam slots
    cv.rect(20, 9, 21, 10, C("glass", 5))
    cv.p(20, 9, C("white", 6))
    cv.rect(23, 9, 24, 10, C("orange", 5))
    cv.p(23, 9, C("white", 6))
    cv.rect(25, 10, 26, 11, C("pink", 4))
    cv.p(21, 11, C("teal", 5))
    return cv


# ==============================================================================
# 2. hg-f18-dng-dynamite-detonator (2x2 = 32x32, small_prop)
# ==============================================================================
def build_dynamite_detonator() -> Canvas:
    cv = Canvas(32, 32)
    # Dual contact shadows for plunger box + crate + cable
    draw_rect_shadow(cv, 2, 25, 14, 29)
    draw_rect_shadow(cv, 15, 25, 30, 29)
    cv.hline(12, 17, 29, C("pavement", 0))

    # --- LEFT: Tactical Blasting Plunger Box (x=2..13, y=3..28) ---
    # Raised T-handle plunger (x=4..11, y=3..11)
    cv.rect(4, 3, 11, 6, C("kuro", 0))
    cv.hline(5, 10, 4, C("orange", 4))
    cv.hline(5, 10, 5, C("kuro", 2))
    # Chrome plunger rod
    cv.vline(7, 6, 11, C("steel", 6))
    cv.vline(8, 6, 11, C("steel", 2))

    # Plunger box body (x=2..13, y=10..27, 5px 3/4 top plane!)
    draw_box_34(cv, 2, 10, 13, 27, top_h=5, ramp="orange", top_idx=4, front_idx=3, outline=C("cha", 0))
    # Reinforced dark armored corner bumpers & crimson lower skirt
    cv.rect(3, 20, 12, 26, C("red", 2))
    cv.hline(3, 12, 20, C("red", 4))
    for bx in (2, 12):
        cv.vline(bx + (1 if bx == 2 else 0), 11, 26, C("kuro", 1))
    # Brass/insulated terminal posts on top right of box
    cv.rect(10, 11, 11, 12, C("red", 4))
    cv.rect(10, 13, 11, 14, C("blue", 4))
    cv.p(5, 12, C("teal", 5))  # armed mana-capacitor lamp
    cv.p(5, 11, C("white", 6))

    # Geometric high-voltage diamond hazard icon on front face (NO letters/text)
    cv.p(7, 17, C("white", 6))
    cv.hline(6, 8, 18, C("orange", 5))
    cv.hline(5, 9, 19, C("orange", 5))
    cv.p(7, 19, C("red", 1))
    cv.hline(6, 8, 20, C("orange", 4))
    cv.p(7, 21, C("orange", 4))
    # Recessed armored vents at bottom
    cv.hline(5, 10, 24, C("red", 0))
    cv.hline(5, 10, 25, C("red", 3))

    # --- RIGHT: Rugged Ordnance Crate + Bundled Mana-Charge Canisters (x=15..30, y=7..28) ---
    # Slatted wooden/steel ordnance crate (x=15..30, y=14..27)
    draw_box_34(cv, 15, 14, 30, 27, top_h=5, ramp="wood", top_idx=5, front_idx=3, outline=C("darkwood", 0))
    # Crate slat lines & steel corner brackets
    cv.hline(16, 29, 22, C("darkwood", 1))
    cv.hline(16, 29, 25, C("darkwood", 1))
    for cx_b in (16, 29):
        cv.vline(cx_b, 15, 26, C("steel", 3))
        cv.p(cx_b, 19, C("steel", 5))
        cv.p(cx_b, 26, C("steel", 2))
    # Diagonal crate brace
    cv.line(18, 20, 27, 26, C("wood", 4))

    # Bundled Mana-Charge Blasting Canisters on crate top (x=17..29, y=7..17)
    # 3 front-to-back horizontal crimson cylinders with glowing cyan mana windows!
    canister_rows = [(8, 11), (11, 14), (13, 16)]
    for idx, (cy0, cy1) in enumerate(canister_rows):
        x_start = 17 + (1 if idx == 0 else 0)
        x_end = 28 + (0 if idx == 0 else 1)
        cv.rect(x_start, cy0, x_end, cy1, C("red", 0))
        cv.hline(x_start + 1, x_end - 1, cy0 + 1, C("red", 4 if idx < 2 else 3))
        cv.hline(x_start + 1, x_end - 1, cy1 - 1, C("red", 2))
        # Steel end-caps
        cv.vline(x_start + 1, cy0 + 1, cy1 - 1, C("steel", 5))
        cv.vline(x_end - 1, cy0 + 1, cy1 - 1, C("steel", 3))
        # Glowing cyan mana-charge core window in middle of each stick
        cv.hline(22, 25, cy0 + 1, C("glass", 6) if idx == 1 else C("teal", 5))
        if idx == 1:
            cv.p(23, cy0 + 1, C("white", 6))

    # Black tactical binding straps & digital primer cap on bundle
    for sx in (20, 26):
        cv.vline(sx, 8, 16, C("kuro", 1))
        cv.p(sx, 9, C("steel", 5))
    # Blinking amber primer cap on top
    cv.rect(22, 6, 24, 8, C("kuro", 1))
    cv.p(23, 6, C("orange", 5))
    cv.p(23, 7, C("red", 4))

    # --- Coiled Dual Firing Cables Linking Plunger to Canisters ---
    cable_pts_red = [(11, 12), (13, 14), (14, 18), (14, 24), (13, 27), (15, 28), (17, 27), (18, 22), (18, 15)]
    for (ax, ay), (bx, by) in zip(cable_pts_red, cable_pts_red[1:]):
        cv.line(ax, ay, bx, by, C("red", 3))
    cv.p(14, 28, C("orange", 4))
    cv.p(16, 28, C("orange", 4))
    cv.p(13, 26, C("kuro", 1))
    return cv


# ==============================================================================
# 3. hg-f18-dng-bone-pile-relic (2x2 = 32x32, small_prop)
# ==============================================================================
def build_bone_pile_relic() -> Canvas:
    cv = Canvas(32, 32)
    draw_ellipse_shadow(cv, 16.0, 25.0, 14.2, 5.5)

    # Cavern rubble & dirt mound base (x=2..29, y=17..29)
    for y in range(17, 30):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 24.0) / 6.2
            d = dx * dx + dy * dy + (_hnoise(x, y, 31) % 18) / 100.0
            if d <= 1.02:
                n = _hnoise(x, y, 77)
                if d > 0.84:
                    cv.p(x, y, C("stone", 0))
                elif n % 5 == 0:
                    cv.p(x, y, C("soil", 3 if y < 23 else 2))
                elif n % 3 == 0:
                    cv.p(x, y, C("flagstone", 3 if x < 16 else 2))
                else:
                    cv.p(x, y, C("stone", 2 if y < 24 else 1))

    # Individual angular rock chunks in rubble
    for rx, ry, rw in ((4, 24, 4), (10, 26, 5), (23, 25, 5)):
        cv.rect(rx, ry, rx + rw - 1, ry + 2, C("stone", 0))
        cv.hline(rx + 1, rx + rw - 2, ry + 1, C("stone", 4))
        cv.p(rx + 1, ry + 1, C("stone", 5))

    # Dark thoracic cavity hollow under ribs
    draw_ellipse_shadow(cv, 11.5, 19.5, 6.5, 3.8, C("ink", 0), C("darkwood", 1))
    cv.rect(6, 16, 16, 22, C("ink", 0))

    # 4 Giant Curved Bleached Monster Ribs (x=3..18, y=9..24)
    rib_x_list = [4, 7, 10, 13]
    for i, rx in enumerate(rib_x_list):
        top_y = 10 + (i % 2)
        bot_y = 23 + (1 if i in (1, 2) else 0)
        # Rib dark contour + ivory bone highlight
        cv.line(rx, bot_y, rx - 1, top_y + 4, C("wood", 0))
        cv.line(rx - 1, top_y + 4, rx + 2, top_y, C("wood", 0))
        cv.line(rx + 2, top_y, rx + 4, top_y + 3, C("wood", 0))
        # Thick ivory shaft
        cv.line(rx + 1, bot_y - 1, rx, top_y + 4, C("cream", 4))
        cv.line(rx, top_y + 3, rx + 2, top_y + 1, C("cream", 6))
        cv.p(rx + 1, top_y + 1, C("white", 6))
        cv.p(rx + 3, top_y + 2, C("kinari", 2))
        cv.p(rx + 1, bot_y, C("cha", 5))

    # Spine ridge connecting ribs along back-top
    cv.line(4, 14, 15, 12, C("kinari", 2))
    for vx in range(5, 15, 3):
        cv.rect(vx, 11, vx + 1, 13, C("cream", 5))

    # --- Giant Horned Beast Skull in 3/4 View (x=11..25, y=4..22) ---
    # Left sweeping curved horn (arching up-left x=8..15, y=3..10)
    horn_l = [(15, 9), (13, 8), (11, 6), (9, 4), (8, 3)]
    for hx, hy in horn_l:
        cv.rect(hx, hy, hx + 2, hy + 2, C("darkwood", 0))
        cv.p(hx + 1, hy + 1, C("cha", 5 if hx > 9 else 6))
    cv.p(8, 3, C("cream", 6))

    # Right sweeping curved horn (arching up-right x=21..28, y=3..10)
    horn_r = [(21, 9), (23, 8), (25, 6), (26, 4), (27, 3)]
    for hx, hy in horn_r:
        cv.rect(hx, hy, hx + 2, hy + 2, C("darkwood", 0))
        cv.p(hx + 1, hy + 1, C("cha", 4 if hx < 26 else 6))
    cv.p(28, 3, C("cream", 5))

    # Skull cranium & snout (3/4 angled forward-left, x=11..23, y=8..21)
    for y in range(8, 22):
        half_l = 5 if y < 15 else max(2, 8 - (y - 13))
        half_r = 6 if y < 16 else max(2, 7 - (y - 14))
        lx = 17 - half_l
        rx = 17 + half_r
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (8, 21):
                cv.p(x, y, C("wood", 0))
            elif y <= 12:
                # Broad sunlit cranium dome
                cv.p(x, y, C("white", 6) if (x <= 16 and y <= 10) else C("cream", 5 if x < 19 else 3))
            elif y <= 17:
                cv.p(x, y, C("cream", 4 if x < 18 else 2))
            else:
                # Snout & jagged upper fangs
                cv.p(x, y, C("cream", 5) if (x % 2 == 0) else C("kinari", 2))

    # Cranial suture crack
    cv.line(17, 9, 16, 13, C("kinari", 1))
    cv.p(15, 12, C("kinari", 1))

    # Deep dark eye sockets + faint residual cyan mana wisp in right orbit!
    cv.rect(13, 13, 15, 15, C("ink", 0))
    cv.rect(19, 13, 21, 15, C("ink", 0))
    cv.p(20, 14, C("teal", 4))
    cv.p(14, 14, C("glass", 3))
    # Nasal cavity & sharp fangs at jaw tip
    cv.rect(16, 17, 17, 18, C("ink", 0))
    for fx in (13, 15, 18, 20):
        cv.p(fx, 21, C("white", 6))
        cv.p(fx, 22, C("wood", 0))

    # --- Dropped Hunter Greatsword Impaled in Rubble (x=20..30, y=10..28) ---
    # Angled broad steel blade stuck into rubble (x=21..26, y=18..27)
    for step in range(9):
        bx = 25 - step // 2
        by = 18 + step
        cv.p(bx - 2, by, C("steel", 1))
        cv.p(bx - 1, by, C("steel", 6) if step < 5 else C("steel", 5))
        cv.p(bx, by, C("steel", 3))
        cv.p(bx + 1, by, C("steel", 0))
    cv.p(24, 19, C("white", 6))
    cv.p(23, 21, C("white", 6))

    # Ornate golden crossguard (slanted perpendicular to blade around (25, 17))
    cv.line(22, 15, 29, 19, C("cha", 1))
    cv.line(22, 16, 28, 19, C("orange", 5))
    cv.p(21, 15, C("orange", 4))
    cv.p(29, 18, C("orange", 4))
    # Glowing cyan mana core gem set into crossguard center
    cv.p(25, 17, C("glass", 6))
    cv.p(26, 17, C("teal", 4))

    # Wrapped navy hunter grip & golden pommel jutting up-right (x=26..30, y=11..16)
    cv.line(26, 16, 29, 12, C("navy", 1))
    cv.line(27, 16, 29, 13, C("navy", 4))
    cv.rect(28, 10, 30, 12, C("cha", 1))
    cv.p(29, 11, C("orange", 5))
    cv.p(28, 10, C("white", 6))
    return cv


# ==============================================================================
# 4. hg-f18-dng-ancient-stele-tablet (2x3 = 32x48, tall_furniture)
# ==============================================================================
def build_ancient_stele_tablet() -> Canvas:
    cv = Canvas(32, 48)
    draw_rect_shadow(cv, 2, 42, 30, 47)

    # --- Stepped 3/4 Stone Altar Pedestal (x=2..29, y=33..45) ---
    # Lower wide plinth (x=2..29, y=38..45, 3px 3/4 top ledge)
    draw_box_34(cv, 2, 38, 29, 45, top_h=3, ramp="stone", top_idx=4, front_idx=2, outline=C("stone", 0))
    for jx in (9, 16, 23):
        cv.vline(jx, 42, 44, C("stone", 0))
        cv.p(jx + 1, 42, C("stone", 3))
    # Moss & cyan mana dust in pedestal crevices
    cv.hline(4, 7, 44, C("moss", 2))
    cv.p(5, 43, C("moss", 3))
    cv.p(25, 44, C("moss", 2))

    # Upper socket plinth (x=5..26, y=33..39, 3px 3/4 top bevel)
    draw_box_34(cv, 5, 33, 26, 39, top_h=3, ramp="stone", top_idx=5, front_idx=3, outline=C("stone", 0))
    cv.vline(15, 36, 38, C("stone", 1))

    # --- Weathered Arched 3/4 Stone Monolith Slab (x=6..25, y=3..35) ---
    # Notice: x=6..22 is front width, x=23..25 is 3px 3/4 right thickness,
    # and y=3..8 has visible 3/4 top arch thickness!
    for y in range(3, 35):
        # Arched crown profile
        if y == 3:
            lx, rx = 11, 20
        elif y == 4:
            lx, rx = 9, 22
        elif y == 5:
            lx, rx = 8, 23
        elif y in (6, 7):
            lx, rx = 7, 24
        else:
            lx, rx = 6, 25

        # Battle-chipped stone notches on outer edges (NO text, pure rock chips)
        if y in (15, 16):
            lx += 1
        if y in (24, 25):
            rx -= 1

        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 3 or y == 34:
                cv.p(x, y, C("kuro", 0))
            elif y <= 7 and x < rx - 1:
                # 3/4 Top arched rim thickness (sunlit top-left!)
                cv.p(x, y, C("stone", 6 if x < 16 else 4))
            elif x >= rx - 2:
                # 3/4 Right-hand slab thickness in shadow
                cv.p(x, y, C("stone", 1 if x == rx - 1 else 2))
            else:
                # Front stone border around recessed tablet face
                n = _hnoise(x, y, 44) % 7
                base_idx = 4 if x <= 10 else 3
                if n == 0:
                    base_idx = max(2, base_idx - 1)
                cv.p(x, y, C("stone", base_idx))

    # Crisp front arch ridge separating 3/4 top rim from front face
    cv.hline(9, 21, 7, C("stone", 5))
    cv.p(8, 8, C("stone", 5))
    cv.vline(7, 9, 33, C("stone", 5))

    # Recessed Dark Obsidian-Slate Tablet Face (x=9..21, y=9..32)
    for y in range(9, 33):
        alx = 10 if y == 9 else 9
        arx = 20 if y == 9 else 21
        for x in range(alx, arx + 1):
            if x == alx or y == 9:
                cv.p(x, y, C("kawara", 0))
            else:
                cv.p(x, y, C("tile", 0 if (x + y) % 3 else 1))

    # --- Glowing Blue/Cyan Sacred Geometric Diagrams (STRICTLY ZERO LETTERS/TEXT!) ---
    # 1) Upper Solar/Eye Mandala Circle (center x=15, y=14)
    ring_pts = [
        (14, 11), (15, 11), (16, 11),
        (12, 13), (18, 13),
        (12, 14), (18, 14),
        (12, 15), (18, 15),
        (14, 17), (15, 17), (16, 17),
        (13, 12), (17, 12), (13, 16), (17, 16),
    ]
    for gx, gy in ring_pts:
        cv.p(gx, gy, C("blue", 4))
    # Bright cyan diamond core inside mandala
    cv.p(15, 13, C("glass", 5))
    cv.p(14, 14, C("glass", 5))
    cv.p(16, 14, C("glass", 5))
    cv.p(15, 15, C("glass", 5))
    cv.p(15, 14, C("white", 6))

    # 2) Central Interlocking Geometric Rhombus & Symmetry Axis (y=19..30, x=10..20)
    # Central vertical axis with geometric nodes (pure lines/diamonds, NO text!)
    cv.vline(15, 18, 30, C("blue", 3))
    # Outer diamond polygon centered at (15, 24)
    cv.line(15, 19, 11, 24, C("blue", 4))
    cv.line(15, 19, 19, 24, C("blue", 4))
    cv.line(11, 24, 15, 29, C("blue", 4))
    cv.line(19, 24, 15, 29, C("blue", 4))
    # Horizontal balance bar across diamond mid-plane with twin triangle nodes
    cv.hline(11, 19, 24, C("glass", 4))
    for nx, ny in ((15, 19), (11, 24), (19, 24), (15, 29)):
        cv.p(nx, ny, C("glass", 6))
    cv.p(15, 24, C("white", 6))
    # Symmetrical corner star-dots
    for sx, sy in ((11, 20), (19, 20), (11, 28), (19, 28)):
        cv.p(sx, sy, C("blue", 5))

    # Subtle weathered stone crack cutting across right molding
    cv.line(22, 19, 20, 21, C("kuro", 0))

    # Small glowing cyan mana crystal offerings on left/right of pedestal step
    draw_crystal_shard(cv, 4, 38, 2, 4, "glass", tilt=0)
    draw_crystal_shard(cv, 27, 38, 2, 4, "teal", tilt=0)
    return cv


# ==============================================================================
# 5. hg-f18-dng-frozen-hunter-camp (3x2 = 48x32, low_furniture)
# ==============================================================================
def build_frozen_hunter_camp() -> Canvas:
    cv = Canvas(48, 32)
    # Snow-drift & tent contact shadow
    draw_ellipse_shadow(cv, 19.0, 25.0, 17.0, 5.5, C("asphalt", 0), C("coolwhite", 0))
    draw_ellipse_shadow(cv, 39.5, 25.5, 7.0, 4.5, C("asphalt", 0), C("coolwhite", 0))

    # Packed snow drift skirt around tent & stove (y=21..29)
    for y in range(21, 30):
        for x in range(2, 46):
            d_tent = ((x - 18.0) / 16.5) ** 2 + ((y - 24.5) / 5.2) ** 2
            d_gear = ((x - 39.0) / 6.8) ** 2 + ((y - 25.0) / 4.2) ** 2
            if min(d_tent, d_gear) <= 1.0:
                if y >= 28:
                    cv.p(x, y, C("coolwhite", 1))
                elif x < 24 and y < 26:
                    cv.p(x, y, C("white", 5))
                else:
                    cv.p(x, y, C("coolwhite", 3 if (x + y) % 3 else 4))

    # --- 3/4 Snow-Covered Dome Expedition Tent (x=3..33, y=3..27) ---
    cx, cy = 18.0, 19.0
    rx, ry_up, ry_dn = 15.0, 15.5, 7.5
    for y in range(3, 28):
        for x in range(3, 34):
            dx = (x - cx) / rx
            dy = (y - cy) / (ry_up if y <= cy else ry_dn)
            # Flatten bottom skirt slightly in 3/4 view
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Edge contour
                dx_n = ((x - cx) / (rx - 1.0)) ** 2 + ((y - cy) / ((ry_up if y <= cy else ry_dn) - 1.0)) ** 2
                if dx_n > 1.0 or y == 27:
                    cv.p(x, y, C("navy", 0))
                    continue

                # Heavy snow cap blanketing upper 3/4 crown & windward left slope!
                snow_line = 14.5 - 2.2 * dx + 1.4 * math.sin(x * 0.65)
                if y <= snow_line:
                    if y <= 7 and x <= 20:
                        cv.p(x, y, C("white", 6))
                    elif x <= 19:
                        cv.p(x, y, C("coolwhite", 5))
                    else:
                        cv.p(x, y, C("coolwhite", 3 if x > 25 else 4))
                elif y <= snow_line + 1.2:
                    # Frost overhang shadow lip
                    cv.p(x, y, C("glass", 5) if x < 18 else C("coolwhite", 2))
                else:
                    # Tactical expedition navy-cobalt ripstop tent fabric
                    shade = 4 if x < 14 else (3 if x < 24 else 2)
                    cv.p(x, y, C("blue", shade))

    # External crossed geodesic exo-poles over dome
    for x in range(6, 31):
        py1 = int(round(6 + ((x - 18.0) ** 2) * 0.085))
        if 4 <= py1 <= 25:
            cv.p(x, py1, C("steel", 4 if x < 19 else 2))
    for y in range(6, 26):
        px_rib = int(round(11 + (y - 6) * 0.25))
        if cv.get(px_rib, y)[3] == 255:
            cv.p(px_rib, y, C("steel", 5 if y < 14 else 3))

    # --- Warm Amber Lantern-Lit Tent Entrance Vestibule (front-right x=14..28, y=14..26) ---
    # High-vis orange-trimmed arched doorway opening
    for y in range(15, 27):
        half_w = min(6, max(2, (y - 13) // 2 + 2))
        lx, rx_d = 21 - half_w, 21 + half_w
        for x in range(lx, rx_d + 1):
            if x in (lx, rx_d) or y == 15:
                # Rolled-back high-vis storm flap
                cv.p(x, y, C("orange", 3 if x > 21 else 4))
            elif y == 26:
                cv.p(x, y, C("cha", 5))
            else:
                # Warm glowing amber tent interior!
                dist_lamp = math.hypot(x - 21.0, (y - 18.5) * 1.2)
                if dist_lamp <= 1.6:
                    cv.p(x, y, C("white", 6))  # Hanging lantern core!
                elif dist_lamp <= 3.5:
                    cv.p(x, y, C("orange", 5))
                elif dist_lamp <= 5.5:
                    cv.p(x, y, C("orange", 4))
                else:
                    cv.p(x, y, C("orange", 2))

    # Lantern hook & warm amber bounce glow spilled onto snow outside doorway!
    cv.p(21, 16, C("kuro", 1))
    for y in range(26, 29):
        for x in range(17, 26):
            if abs(x - 21) <= (29 - y) + 2:
                cv.p(x, y, C("aka", 7 if y == 26 else 6))

    # Guy-rope & snow stake on left
    cv.line(5, 21, 2, 26, C("steel", 4))
    cv.vline(2, 25, 27, C("orange", 4))

    # --- RIGHT CAMP GEAR: Frost-Rimmed Supply Pack (x=33..41, y=10..22) ---
    draw_box_34(cv, 33, 11, 41, 22, top_h=4, ramp="midori", top_idx=4, front_idx=2, outline=C("kuro", 0))
    # Frost/snow dusting on pack top flap + bedroll
    cv.hline(34, 40, 10, C("coolwhite", 4))
    cv.hline(34, 39, 11, C("white", 6))
    cv.hline(35, 39, 12, C("coolwhite", 4))
    # Pack buckles & side pouch
    cv.vline(35, 15, 20, C("cha", 4))
    cv.vline(39, 15, 20, C("cha", 3))
    cv.p(35, 17, C("steel", 5))
    cv.p(39, 17, C("steel", 5))

    # --- Portable Mana Stove with Glowing Burner & Camp Pot (x=37..45, y=17..28) ---
    # Tripod legs on snow
    cv.line(38, 25, 37, 28, C("kuro", 1))
    cv.line(41, 25, 41, 28, C("kuro", 1))
    cv.line(44, 25, 45, 28, C("kuro", 1))
    # Mana burner base & glowing cyan-amber flame ring (y=23..26)
    cv.rect(38, 24, 44, 26, C("steel", 1))
    cv.hline(39, 43, 25, C("orange", 4))
    cv.hline(39, 43, 23, C("teal", 5))
    cv.p(40, 23, C("white", 6))
    cv.p(42, 23, C("orange", 5))
    # Stainless steel camp pot on burner (x=38..44, y=17..22)
    draw_box_34(cv, 38, 17, 44, 22, top_h=2, ramp="steel", top_idx=5, front_idx=3, outline=C("steel", 0))
    cv.p(41, 16, C("kuro", 2))  # pot lid knob
    # Tiny rising warm steam puff
    cv.p(40, 14, C("coolwhite", 4))
    cv.p(42, 13, C("white", 5))
    return cv


# ==============================================================================
# 6. hg-f18-dng-charred-watchtower (3x4 = 48x64, structure)
# ==============================================================================
def build_charred_watchtower() -> Canvas:
    cv = Canvas(48, 64)
    draw_ellipse_shadow(cv, 24.0, 58.0, 21.0, 5.0)

    # --- Rocky Rubble Footing & Outward Iron/Charred Cheval-de-Frise Spikes (y=50..61) ---
    for bx, by, bw, bh in ((5, 54, 9, 6), (15, 55, 17, 6), (33, 54, 10, 6)):
        draw_box_34(cv, bx, by, bx + bw, by + bh, top_h=2, ramp="stone", top_idx=3, front_idx=1, outline=C("kuro", 0))

    # Jagged outward defense spikes at tower base (left & right)
    spike_defs = [
        (8, 55, 2, 49), (11, 56, 4, 52),
        (39, 55, 45, 49), (36, 56, 43, 52),
    ]
    for sx0, sy0, sx1, sy1 in spike_defs:
        cv.line(sx0, sy0, sx1, sy1, C("darkwood", 0))
        cv.line(sx0, sy0 - 1, sx1, sy1, C("wood", 3))
        cv.p(sx1, sy1, C("steel", 5))

    # --- Charred Timber Scaffold Frame (x=8..39, y=24..57) ---
    # Back X-brace logs (darker depth layer)
    cv.line(12, 27, 35, 48, C("darkwood", 1))
    cv.line(12, 28, 35, 49, C("darkwood", 2))
    cv.line(35, 27, 12, 48, C("darkwood", 1))
    cv.line(35, 28, 12, 49, C("darkwood", 2))

    # Back corner posts (x=12..14, x=33..35)
    for px in (12, 33):
        cv.rect(px, 25, px + 2, 54, C("darkwood", 0))
        cv.vline(px + 1, 26, 53, C("darkwood", 2))

    # Mid-level horizontal tie beam (y=40..42)
    cv.rect(9, 40, 38, 42, C("darkwood", 0))
    cv.hline(10, 37, 41, C("wood", 3))

    # Front X-brace logs (x=11..36, y=28..54)
    for off, col in ((0, C("darkwood", 0)), (1, C("wood", 3)), (2, C("wood", 2))):
        cv.line(11, 28 + off, 36, 40 + off, col)
        cv.line(36, 28 + off, 11, 40 + off, col)
        cv.line(11, 42 + off, 36, 53 + off, col)
        cv.line(36, 42 + off, 11, 53 + off, col)

    # 2 Thick Charred Front Tree-Trunk Corner Posts (x=8..11 and x=36..39, y=23..58)
    for px in (8, 36):
        cv.rect(px, 23, px + 3, 58, C("darkwood", 0))
        for y in range(24, 58):
            # Charred soot patches towards top & base, rough bark grain in middle
            charred = (y < 30) or (y > 52) or (_hnoise(px, y, 91) % 6 == 0)
            cv.p(px + 1, y, C("kuro", 2) if charred else C("wood", 4))
            cv.p(px + 2, y, C("kuro", 1) if charred else C("wood", 2))
        # Rope lashings at joints
        for ry in (27, 40, 52):
            cv.hline(px, px + 3, ry, C("cha", 4))
            cv.hline(px, px + 3, ry + 1, C("cha", 2))

    # Crude Wooden Rung Ladder climbing center-front (x=19..26, y=28..60)
    for lx in (19, 25):
        cv.rect(lx, 28, lx + 1, 60, C("darkwood", 0))
        cv.vline(lx, 29, 59, C("cedar", 3 if lx == 19 else 2))
    for ry in range(31, 59, 4):
        cv.hline(20, 24, ry, C("cedar", 4))
        cv.hline(20, 24, ry + 1, C("darkwood", 1))

    # --- Upper 3/4 Lookout Platform & Spiked Palisade (x=4..43, y=8..28) ---
    # Heavy under-platform support corbels (y=24..27)
    cv.rect(5, 24, 42, 27, C("darkwood", 0))
    cv.hline(6, 41, 25, C("wood", 3))
    cv.hline(6, 41, 26, C("darkwood", 2))

    # Back palisade log fence (x=6..41, y=8..14) with charred iron-tipped stakes
    for sx in range(6, 41, 3):
        top_s = 8 + (_hnoise(sx, 8, 12) % 3)
        cv.rect(sx, top_s + 1, sx + 2, 15, C("darkwood", 0))
        cv.vline(sx + 1, top_s + 2, 14, C("wood", 3 if sx < 24 else 2))
        # Iron spike cap
        cv.p(sx + 1, top_s, C("steel", 5))
        cv.p(sx + 1, top_s + 1, C("steel", 3))

    # Visible 3/4 Planked Lookout Deck Floor (x=6..41, y=13..23 — 11px deep top plane!)
    cv.rect(5, 13, 42, 24, C("darkwood", 0))
    for y in range(14, 24):
        for x in range(6, 41):
            if y % 3 == 0:
                cv.p(x, y, C("darkwood", 1))
            else:
                char_spot = (x > 31 and y < 19) or (_hnoise(x, y, 53) % 9 == 0)
                cv.p(x, y, C("kuro", 1) if char_spot else C("floorwood", 3 if x < 26 else 2))
    # Ladder hatch opening in deck floor (x=19..26, y=18..22)
    cv.rect(19, 18, 26, 22, C("ink", 0))
    cv.hline(19, 26, 18, C("wood", 4))

    # Left & Right 3/4 side palisade walls
    for sy_i, lx in enumerate((5, 40)):
        cv.rect(lx, 11, lx + 2, 24, C("darkwood", 0))
        cv.vline(lx + 1, 12, 23, C("wood", 4 if sy_i == 0 else 2))

    # Front notched palisade parapet (left wing x=5..18, right wing x=27..42, y=18..25)
    for seg_x0, seg_x1 in ((5, 18), (27, 42)):
        for sx in range(seg_x0, seg_x1, 3):
            top_s = 18 + (sx % 2)
            cv.rect(sx, top_s + 1, sx + 2, 25, C("darkwood", 0))
            cv.vline(sx + 1, top_s + 2, 24, C("wood", 4 if sx < 24 else 2))
            cv.p(sx + 1, top_s, C("steel", 5))
    cv.hline(6, 18, 22, C("cha", 3))
    cv.hline(27, 41, 22, C("cha", 3))

    # Tattered crimson orc war-rag hanging on left-front parapet (x=12..16, y=23..33, NO text)
    for y in range(23, 33):
        w_rag = 4 if y < 29 else max(1, 33 - y)
        for dx in range(w_rag):
            if (y >= 30 and dx == 2):
                continue
            cv.p(12 + dx, y, C("maple", 4 if dx < 2 else 2))
    cv.hline(12, 16, 23, C("kuro", 1))

    # Horned Bone Skull Trophy mounted on front-left post (x=6..12, y=19..25)
    cv.line(5, 19, 7, 21, C("cha", 5))
    cv.line(13, 19, 11, 21, C("cha", 5))
    cv.rect(7, 20, 11, 24, C("wood", 0))
    cv.rect(8, 21, 10, 23, C("cream", 5))
    cv.p(8, 22, C("ink", 0))
    cv.p(10, 22, C("ink", 0))
    cv.p(9, 21, C("white", 6))

    # --- Blazing Iron Torch Brazier on Right Tower Corner (x=33..43, y=2..19) ---
    # Iron pole & spiked fire basket (x=35..42, y=11..19)
    cv.rect(35, 12, 42, 16, C("kuro", 0))
    cv.hline(35, 42, 13, C("kuro", 3))
    for kx in (35, 38, 41):
        cv.vline(kx, 11, 15, C("steel", 3))
    cv.rect(37, 16, 40, 19, C("kuro", 1))
    # Glowing coal bed
    cv.hline(36, 41, 12, C("red", 4))
    cv.hline(37, 40, 11, C("orange", 5))
    # Roaring multi-tongue orange-gold fire & rising embers (y=2..11)
    flame_rows = [
        (10, 36, 41, "orange", 4),
        (9,  36, 41, "orange", 5),
        (8,  37, 41, "orange", 5),
        (7,  37, 40, "orange", 4),
        (6,  38, 40, "orange", 5),
        (5,  38, 39, "red",    4),
        (4,  39, 39, "orange", 4),
    ]
    for fy, fx0, fx1, framp, fidx in flame_rows:
        cv.hline(fx0 - 1, fx1 + 1, fy, C("red", 2) if fy >= 7 else TRANSPARENT)
        cv.hline(fx0, fx1, fy, C(framp, fidx))
    # White-hot flame core & floating sparks
    cv.rect(38, 9, 39, 10, C("white", 6))
    cv.p(36, 5, C("orange", 5))
    cv.p(41, 4, C("orange", 4))
    cv.p(38, 2, C("red", 4))
    return cv


# ==============================================================================
# 7. hg-f18-dng-chitin-egg-cluster (2x2 = 32x32, low_furniture)
# ==============================================================================
def _draw_chitin_egg(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 0
) -> None:
    """3/4 glistening violet-chitin & emerald-bioluminescent insectoid egg."""
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        # Slightly narrower apex (ovoid egg shape)
        w_scale = 0.82 + 0.24 * ((dy + 1.0) * 0.5)
        for x in range(x0, x1 + 1):
            dx = (x - cx) / (rx * w_scale)
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            # Outer soft chitin contour
            if d2 > 0.78:
                cv.p(x, y, C("brick", 0) if dy < 0.2 else C("foliage", 0))
                continue

            # Lighting vector from top-left (-0.42, -0.45)
            lit = math.hypot(dx + 0.38, dy + 0.42)
            # Upper chitinous cap vs glowing emerald embryonic belly/veins
            chitin_cap = (dy < -0.18 + 0.15 * math.cos(dx * 2.8))
            if lit < 0.28:
                cv.p(x, y, C("white", 6))  # Wet specular highlight!
            elif chitin_cap:
                cv.p(x, y, C("pink", 4 if lit < 0.62 else (3 if lit < 0.95 else 1)))
            else:
                # Bioluminescent emerald-cyan translucent core!
                core_d = math.hypot(dx + 0.08, dy - 0.12)
                if core_d < 0.36:
                    cv.p(x, y, C("foliage", 6))
                elif core_d < 0.62:
                    cv.p(x, y, C("foliage", 5) if (x + y + seed) % 2 == 0 else C("teal", 4))
                elif dx < 0.2:
                    cv.p(x, y, C("foliage", 3))
                else:
                    cv.p(x, y, C("pink", 1) if dy < 0.35 else C("foliage", 1))


def build_chitin_egg_cluster() -> Canvas:
    cv = Canvas(32, 32)
    draw_ellipse_shadow(cv, 16.0, 25.0, 14.5, 5.5, C("asphalt", 0), C("foliage", 0))

    # Organic bioluminescent resin & hive mucus webbing bed (x=2..29, y=16..29)
    for y in range(16, 30):
        for x in range(2, 30):
            dx = (x - 15.8) / 13.8
            dy = (y - 24.0) / 5.8
            wobble = 0.12 * math.sin(x * 0.9 + y * 0.5)
            d = dx * dx + dy * dy + wobble
            if d <= 1.0:
                if d > 0.82:
                    cv.p(x, y, C("foliage", 0))
                elif (x * 3 + y * 5) % 7 == 0:
                    cv.p(x, y, C("teal", 4 if y < 26 else 3))
                elif (x + y) % 3 == 0:
                    cv.p(x, y, C("pink", 1))
                else:
                    cv.p(x, y, C("foliage", 2 if x < 17 else 1))

    # Back row eggs (3/4 depth layering)
    _draw_chitin_egg(cv, 10.5, 12.5, 4.6, 6.2, seed=1)
    _draw_chitin_egg(cv, 21.0, 12.0, 4.8, 6.5, seed=2)
    # Tall central queen-brood egg
    _draw_chitin_egg(cv, 15.8, 13.5, 5.6, 8.2, seed=3)
    # Front-left & front-right eggs nestled forward
    _draw_chitin_egg(cv, 8.5, 19.5, 4.8, 6.2, seed=4)
    _draw_chitin_egg(cv, 22.5, 19.5, 4.8, 6.0, seed=5)
    # Small front embryo egg
    _draw_chitin_egg(cv, 15.5, 22.0, 3.8, 4.8, seed=6)

    # Sticky organic resin webbing strands stretched between eggs & ground!
    strands = [
        (4, 25, 8, 18), (6, 27, 12, 22), (27, 25, 23, 18),
        (25, 27, 19, 22), (11, 8, 14, 7), (18, 7, 21, 8),
        (13, 25, 16, 27), (18, 25, 15, 27),
    ]
    for x0, y0, x1, y1 in strands:
        cv.line(x0, y0, x1, y1, C("teal", 3))
    # Glowing bioluminescent resin droplets
    for gx, gy in ((5, 24), (12, 26), (20, 26), (26, 23), (15, 27)):
        cv.p(gx, gy, C("foliage", 6))
    return cv


# ==============================================================================
# 8. hg-f18-dng-webbed-supply-pod (2x2 = 32x32, low_furniture)
# ==============================================================================
def build_webbed_supply_pod() -> Canvas:
    cv = Canvas(32, 32)
    draw_ellipse_shadow(cv, 16.0, 25.5, 14.2, 5.0)

    # Cavern stone slab base fragments (x=2..29, y=22..29)
    for rx, ry, rw in ((2, 24, 7), (22, 24, 8), (9, 26, 13)):
        cv.rect(rx, ry, rx + rw, ry + 2, C("stone", 0))
        cv.hline(rx + 1, rx + rw - 1, ry + 1, C("stone", 2))

    # --- Metallic Blue Hunter Supply Drop Container (x=4..27, y=7..26) ---
    # 3/4 Top armored lid (y=7..15, 9px deep!) + Front beveled hull (y=16..26)
    draw_box_34(cv, 4, 7, 27, 26, top_h=8, ramp="blue", top_idx=4, front_idx=2, outline=C("navy", 0))

    # Brushed steel structural ribs on lid & front
    for rx in (9, 15, 21):
        cv.vline(rx, 8, 14, C("steel", 4))
        cv.vline(rx + 1, 8, 14, C("steel", 2))
    # Glowing cyan locator beacon bar across lid center (x=11..19, y=10..11, NO text)
    cv.rect(10, 10, 20, 12, C("kuro", 1))
    cv.hline(11, 19, 11, C("glass", 6))
    cv.p(13, 11, C("white", 6))

    # Tactical amber-yellow shock-absorber corner bumpers!
    for bx0, bx1 in ((4, 6), (25, 27)):
        cv.rect(bx0, 7, bx1, 9, C("cha", 1))
        cv.p(bx0 + 1, 8, C("orange", 5))
        cv.rect(bx0, 14, bx1, 17, C("cha", 1))
        cv.hline(bx0 + (1 if bx0 == 4 else 0), bx1 - (0 if bx0 == 4 else 1), 15, C("orange", 4))
        cv.rect(bx0, 24, bx1, 26, C("cha", 1))
        cv.p(bx0 + 1, 25, C("orange", 3))

    # Recessed front steel latch panel & glowing cyan lock indicator (x=11..19, y=18..23)
    cv.rect(11, 18, 19, 23, C("steel", 1))
    cv.rect(12, 19, 18, 22, C("steel", 3))
    cv.hline(13, 15, 20, C("teal", 5))
    cv.p(13, 20, C("white", 6))

    # --- Pale Arachnid Silk Webbing Cocooning Right Half & Lower-Left ---
    # Dense silk blanket draped over upper-right & lower-right of pod (x=16..29, y=6..28)
    for y in range(6, 29):
        for x in range(15, 30):
            # Organic curved diagonal shroud boundary leaving left half & center latch visible
            edge_x = 18 + int(3.2 * math.sin(y * 0.45)) - (y - 6) // 4
            if x >= edge_x and (x - 23) ** 2 / 48.0 + (y - 18) ** 2 / 145.0 <= 1.05:
                if x == edge_x:
                    cv.p(x, y, C("kinari", 1))
                elif (x + y) % 5 == 0:
                    cv.p(x, y, C("kinari", 2))
                elif x < 23 and y < 16:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C("coolwhite", 4 if (x * 2 + y) % 3 else 3))

    # Secondary smaller silk patch anchoring bottom-left corner (x=2..11, y=20..28)
    for y in range(20, 29):
        max_x = 4 + (y - 19)
        for x in range(2, min(12, max_x + 1)):
            if (x - 5) ** 2 + (y - 25) ** 2 <= 28:
                cv.p(x, y, C("coolwhite", 4 if y < 25 else 2))

    # Taut stretched silk anchor strands crisscrossing pod & ground!
    web_lines = [
        (18, 8, 9, 15), (20, 11, 7, 21), (17, 16, 8, 25),
        (26, 12, 30, 24), (24, 18, 29, 27), (21, 22, 13, 28),
        (6, 17, 2, 25), (9, 22, 15, 27),
    ]
    for x0, y0, x1, y1 in web_lines:
        cv.line(x0, y0, x1, y1, C("white", 5))
    # Cross-filament web rings on right cocoon
    cv.line(21, 9, 27, 21, C("white", 6))
    cv.line(19, 14, 28, 17, C("kinari", 3))
    return cv


# ==============================================================================
# 9. hg-f18-dng-void-lantern-post (1x3 = 16x48, tall_furniture)
# ==============================================================================
def build_void_lantern_post() -> Canvas:
    cv = Canvas(16, 48)
    draw_ellipse_shadow(cv, 8.0, 44.5, 6.8, 2.8)

    # --- Stepped Obsidian Pedestal Base (x=2..13, y=36..45) ---
    # Lower octagonal stone base (x=2..13, y=40..45)
    draw_box_34(cv, 2, 40, 13, 45, top_h=2, ramp="kuro", top_idx=4, front_idx=2, outline=C("kuro", 0))
    # Upper collar plinth (x=4..11, y=36..40)
    draw_box_34(cv, 4, 36, 11, 40, top_h=2, ramp="kuro", top_idx=4, front_idx=2, outline=C("kuro", 0))
    cv.hline(7, 8, 43, C("glass", 4))  # glowing cyan rune notch on plinth

    # --- Slender Carved Obsidian Pillar Shaft (x=5..10, y=20..36) ---
    for y in range(20, 37):
        cv.p(5, y, C("kuro", 0))
        cv.p(6, y, C("kuro", 4))
        cv.p(7, y, C("kawara", 3))
        cv.p(8, y, C("kuro", 2))
        cv.p(9, y, C("kuro", 1))
        cv.p(10, y, C("kuro", 0))
    # Carved vertical cyan mana vein down pillar center
    for y in range(23, 34, 2):
        cv.p(7, y, C("glass", 5))
        cv.p(7, y + 1, C("teal", 3))
    # Brushed steel/obsidian astragal rings at top & bottom of shaft
    for ry in (21, 34):
        cv.hline(4, 11, ry, C("kuro", 0))
        cv.hline(5, 10, ry, C("steel", 4))
        cv.p(6, ry, C("steel", 6))

    # --- 3/4 Lantern Tray & Wrought-Iron Mana-Flame Cage (x=2..13, y=2..20) ---
    # Stone lantern tray catching cyan bounce light (x=3..12, y=18..20)
    cv.rect(3, 18, 12, 20, C("kuro", 0))
    cv.hline(4, 11, 18, C("teal", 4))
    cv.hline(4, 11, 19, C("kuro", 3))

    # Lantern cage interior ambient glow + cyan mana flame (x=3..12, y=9..17)
    cv.rect(3, 9, 12, 17, C("blue", 0))
    for y in range(10, 17):
        for x in range(4, 12):
            cv.p(x, y, C("glass", 2 if x > 7 else 3))

    # Roaring Cyan-Teal Mana Flame inside cage!
    cv.rect(6, 13, 9, 17, C("teal", 4))
    cv.rect(6, 11, 9, 14, C("teal", 5))
    cv.rect(7, 10, 8, 12, C("glass", 6))
    cv.rect(7, 14, 8, 16, C("white", 6))
    cv.p(8, 9, C("teal", 4))

    # Wrought-iron vertical cage bars in front/sides (framing the flame cleanly)
    for bx in (3, 12):
        cv.vline(bx, 9, 17, C("kuro", 0))
    cv.vline(4, 9, 17, C("kuro", 2))
    cv.vline(11, 9, 17, C("kuro", 1))
    # Delicate front central cross-mullion at top/bottom of cage
    cv.p(7, 9, C("kuro", 1))
    cv.p(8, 17, C("kuro", 1))

    # 3/4 Sloped Pagoda/Cap Obsidian Roof (x=1..14, y=2..9 — distinct 3/4 roof plane!)
    # Pointed finial spire (y=2..4)
    cv.vline(7, 2, 4, C("steel", 5))
    cv.vline(8, 2, 4, C("kuro", 1))
    cv.p(7, 2, C("white", 6))
    # 3/4 stepped roof slopes (y=5..8)
    roof_spans = [(5, 5, 10), (6, 3, 12), (7, 2, 13), (8, 1, 14)]
    for ry, lx, rx in roof_spans:
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, ry, C("kuro", 0))
            elif x <= 7:
                cv.p(x, ry, C("kuro", 5 if ry <= 6 else 4))
            else:
                cv.p(x, ry, C("kuro", 2 if x <= 10 else 1))
    # Eave underside rim with cyan upward reflection
    cv.hline(2, 13, 9, C("kuro", 0))
    cv.hline(5, 10, 9, C("glass", 4))
    return cv


# ==============================================================================
# 10. hg-f18-dng-broken-golem-core (3x2 = 48x32, low_furniture)
# ==============================================================================
def build_broken_golem_core() -> Canvas:
    cv = Canvas(48, 32)
    draw_ellipse_shadow(cv, 23.5, 24.5, 21.5, 6.2)

    # Shattered cavern stone & golem masonry fragments around perimeter
    rubble_boxes = [(2, 23, 7, 28), (11, 26, 19, 30), (33, 25, 44, 29)]
    for rx0, ry0, rx1, ry1 in rubble_boxes:
        draw_box_34(cv, rx0, ry0, rx1, ry1, top_h=2, ramp="stone", top_idx=3, front_idx=1, outline=C("kuro", 0))

    # --- LEFT: Massive Detached 3/4 Armored Stone Pauldron (x=3..16, y=6..24) ---
    for y in range(6, 25):
        for x in range(3, 17):
            dx = (x - 10.0) / 6.8
            dy = (y - 15.0) / 9.2
            if dx * dx + dy * dy <= 1.0:
                edge = ((x - 10.0) / 5.7) ** 2 + ((y - 15.0) / 8.0) ** 2 > 1.0
                if edge or y == 24:
                    cv.p(x, y, C("kuro", 0))
                elif x in (5, 14) or y in (8, 22):
                    # Ancient gold-bronze armor trim around pauldron!
                    cv.p(x, y, C("cha", 6 if x < 10 else 4))
                elif y < 16:
                    cv.p(x, y, C("stone", 5 if x < 10 else 4))
                else:
                    cv.p(x, y, C("stone", 3 if x < 10 else 2))
    # Glowing blue geometric groove & moss patch on pauldron
    cv.vline(9, 10, 19, C("blue", 4))
    cv.hline(7, 11, 14, C("glass", 5))
    cv.p(9, 14, C("white", 6))
    cv.rect(6, 19, 8, 21, C("moss", 3))

    # --- RIGHT: Fallen Ancient Golem Helmeted Head & Forearm Shard (x=34..45, y=7..25) ---
    # Tilted faceted monolith head (x=35..45, y=7..20)
    draw_box_34(cv, 35, 7, 45, 20, top_h=5, ramp="stone", top_idx=5, front_idx=2, outline=C("kuro", 0))
    # Ancient gold brow crest (NO text)
    cv.hline(37, 43, 12, C("cha", 5))
    cv.vline(40, 9, 12, C("cha", 6))
    # Dark T-visor slit with one flickering cyan-gold eye!
    cv.hline(37, 43, 14, C("ink", 0))
    cv.vline(40, 14, 18, C("ink", 0))
    cv.p(38, 14, C("teal", 5))
    cv.p(39, 14, C("white", 6))
    # Broken stone forearm block in front-right (x=36..44, y=20..26)
    draw_box_34(cv, 36, 20, 44, 26, top_h=3, ramp="ibushi", top_idx=4, front_idx=2, outline=C("kuro", 0))
    cv.hline(38, 42, 21, C("cha", 5))

    # --- CENTER: Fallen Colossal Guardian Torso in 3/4 View (x=13..36, y=4..27) ---
    for y in range(4, 28):
        # Broad trapezoidal guardian chest tapering toward shattered waist
        lx = 13 + max(0, (y - 18) // 2)
        rx = 36 - max(0, (8 - y) // 2)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (4, 27):
                cv.p(x, y, C("kuro", 0))
            elif y <= 18:
                # Broad 3/4 top chest armor plane!
                n = _hnoise(x, y, 65) % 8
                idx = 5 if (x < 24 and y < 12) else (4 if x < 29 else 3)
                if n == 0:
                    idx -= 1
                cv.p(x, y, C("stone", idx))
            elif y == 19:
                # Crisp 3/4 chest plate front bevel ridge
                cv.p(x, y, C("stone", 5 if x < 26 else 4))
            else:
                # Front broken stone rib/abdomen wall
                cv.p(x, y, C("stone", 2 if x < 26 else 1))

    # Ancient bronze-gold pectoral trim bands & weathered moss
    cv.hline(15, 34, 6, C("cha", 5))
    cv.hline(15, 19, 18, C("cha", 4))
    cv.hline(31, 35, 18, C("cha", 3))
    cv.rect(15, 8, 17, 10, C("moss", 3))
    cv.p(16, 9, C("moss", 4))
    cv.rect(32, 21, 34, 23, C("moss", 2))

    # --- Exposed Cracked Chest Cavity + Pulsing Golden-Cyan Mana Core (x=19..31, y=8..21) ---
    # Jagged dark obsidian cavity rim
    for y in range(8, 22):
        for x in range(19, 32):
            dx = (x - 25.0) / 6.2
            dy = (y - 14.5) / 6.5
            d = dx * dx + dy * dy + (_hnoise(x, y, 19) % 15) / 100.0
            if d <= 1.0:
                if d > 0.72:
                    cv.p(x, y, C("kuro", 1 if y < 14 else 2))
                else:
                    cv.p(x, y, C("ink", 0))

    # Glowing golden & cyan energy cracks radiating across stone chest!
    cracks = [
        [(19, 13), (17, 12), (15, 13)],
        [(31, 14), (33, 13), (34, 15)],
        [(23, 20), (22, 23), (20, 25)],
        [(27, 20), (28, 23), (30, 24)],
    ]
    for pts in cracks:
        for i, (cx_p, cy_p) in enumerate(pts):
            cv.p(cx_p, cy_p, C("orange", 5) if i == 0 else C("teal", 4))

    # Faceted Pulsing Golden-Cyan Mana Core Crystal suspended in chest cavity (center 25, 14)
    # Outer golden energy halo ring
    for gx, gy in (
        (23, 11), (27, 11), (22, 14), (28, 14),
        (23, 17), (27, 17), (25, 10), (25, 18),
    ):
        cv.p(gx, gy, C("orange", 5))
    # Faceted cyan mana crystal diamond (x=23..27, y=11..17)
    for y in range(11, 18):
        span = 2 - abs(y - 14) // 2
        for x in range(25 - span, 25 + span + 1):
            dist = abs(x - 25) + abs(y - 14)
            if dist == 0:
                cv.p(x, y, C("white", 6))
            elif dist == 1:
                cv.p(x, y, C("glass", 6) if x <= 25 else C("orange", 5))
            else:
                cv.p(x, y, C("teal", 5 if y <= 14 else 4))
    cv.p(24, 13, C("white", 6))
    cv.p(26, 15, C("orange", 4))
    return cv


# ==============================================================================
# Build Registry & Metadata V26
# ==============================================================================
BUILDERS = [
    ("hg-f18-dng-crystal-weigh-station.png", build_crystal_weigh_station, (32, 32)),
    ("hg-f18-dng-dynamite-detonator.png",    build_dynamite_detonator,    (32, 32)),
    ("hg-f18-dng-bone-pile-relic.png",       build_bone_pile_relic,       (32, 32)),
    ("hg-f18-dng-ancient-stele-tablet.png",  build_ancient_stele_tablet,  (32, 48)),
    ("hg-f18-dng-frozen-hunter-camp.png",    build_frozen_hunter_camp,    (48, 32)),
    ("hg-f18-dng-charred-watchtower.png",    build_charred_watchtower,    (48, 64)),
    ("hg-f18-dng-chitin-egg-cluster.png",    build_chitin_egg_cluster,    (32, 32)),
    ("hg-f18-dng-webbed-supply-pod.png",     build_webbed_supply_pod,     (32, 32)),
    ("hg-f18-dng-void-lantern-post.png",     build_void_lantern_post,     (16, 48)),
    ("hg-f18-dng-broken-golem-core.png",     build_broken_golem_core,     (48, 32)),
]

METADATA_V26 = [
    {
        "id": "hg-f18-dng-crystal-weigh-station",
        "name": "채굴팀 마정석 계량대",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "mining", "mana-crystal", "scale", "table"],
        "description": "접이식 야전 강철 테이블 위에 청록·호박빛 마정석 파편이 수북이 담긴 전자 계량 접시와 정렬된 샘플 케이스가 놓인 채굴팀 마정석 계량대.",
    },
    {
        "id": "hg-f18-dng-dynamite-detonator",
        "name": "마력 폭약 발파기 세트",
        "type": "small_prop",
        "w": 2,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "mining", "detonator", "explosive", "crate"],
        "description": "T자 플런저가 달린 황색·진홍 전술 발파기 박스와 나무 탄약 상자 위 청색 마력 코어 폭약 묶음이 발파선으로 연결된 마력 폭약 발파기 세트.",
    },
    {
        "id": "hg-f18-dng-bone-pile-relic",
        "name": "거대 마수 유골 더미",
        "type": "small_prop",
        "w": 2,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "bones", "skull", "relic", "greatsword"],
        "description": "던전 잔해에 반쯤 파묻힌 거대 뿔 마수 두개골·갈비뼈 유골 더미와 그 곁에 꽂힌 채 빛나는 헌터 대검 자루.",
    },
    {
        "id": "hg-f18-dng-ancient-stele-tablet",
        "name": "고대 계율의 비석",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": ["hunter-gate", "dungeon", "stele", "tablet", "monolith", "ancient"],
        "description": "계단식 석재 좌대 위에 세워진 풍화된 아치형 석판 전면에 순수 기하학 청광 문양(문자 없음)이 발광하는 고대 계율의 비석.",
    },
    {
        "id": "hg-f18-dng-frozen-hunter-camp",
        "name": "레드게이트 설원 조난 텐트",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": ["hunter-gate", "red-gate", "snow", "tent", "camp", "stove"],
        "description": "두꺼운 눈이 덮인 3/4 원정 돔 텐트 내부에서 따뜻한 호박색 랜턴 불빛이 새어 나오고 서리 낀 배낭과 휴대용 마력 버너가 놓인 레드게이트 설원 조난 텐트.",
    },
    {
        "id": "hg-f18-dng-charred-watchtower",
        "name": "불탄 오크 요새 망루",
        "type": "structure",
        "w": 3,
        "h": 4,
        "tags": ["hunter-gate", "dungeon", "orc", "watchtower", "fortress", "brazier"],
        "description": "그을린 통나무 기둥과 철제 가시 방책, 사다리, 해골 전리품, 타오르는 화로가 설치된 3/4 상부 감시대를 갖춘 불탄 오크 요새 망루.",
    },
    {
        "id": "hg-f18-dng-chitin-egg-cluster",
        "name": "여왕 개미 생체 알 군락",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "insectoid", "egg", "lair", "bioluminescent"],
        "description": "생체 발광 점액 거미줄 둥지 속에 보랏빛 키틴 껍질과 에메랄드 배아 광채가 맥동하는 여왕 개미 생체 알 군락.",
    },
    {
        "id": "hg-f18-dng-webbed-supply-pod",
        "name": "거미줄에 감긴 보급 컨테이너",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "spider-web", "supply-pod", "container", "lair"],
        "description": "동굴 암반 위에서 창백한 거미줄 고치에 반쯤 휘감긴 채 청색 비콘이 깜빡이는 금속 블루 헌터 보급 컨테이너.",
    },
    {
        "id": "hg-f18-dng-void-lantern-post",
        "name": "던전 청염 석등 기둥",
        "type": "tall_furniture",
        "w": 1,
        "h": 3,
        "tags": ["hunter-gate", "dungeon", "lantern", "pillar", "obsidian", "cyan-flame"],
        "description": "조각된 흑요석 기둥과 3/4 석등 지붕 아래 철제 등롱 속에서 푸른 마력 불꽃이 타오르는 던전 청염 석등 기둥.",
    },
    {
        "id": "hg-f18-dng-broken-golem-core",
        "name": "파괴된 수호 골렘 동체",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": ["hunter-gate", "dungeon", "golem", "ruins", "mana-core", "guardian"],
        "description": "무너진 고대 석재 수호 골렘의 흉갑과 견갑 사이 갈라진 가슴 공동에서 황금·청록 마력 코어 결정이 맥동하는 파괴된 수호 골렘 동체.",
    },
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_PIECES_DIR)
    ap.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage inside meta_out.parent so os.replace is guaranteed same-filesystem atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v26_", dir=str(meta_out.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
            )
            stage_png = stage_dir / filename
            cv.save(stage_png)
            rep = verify_sprite(stage_png, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:2d}x{rep.height:<2d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_png, out_dir / filename))

        stage_meta = stage_dir / "meta_v26.json"
        stage_meta.write_text(
            json.dumps(METADATA_V26, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for src, dst in staged_pngs:
            os.replace(src, dst)
        os.replace(stage_meta, meta_out)

    print(f"[DONE] Atomically replaced {len(staged_pngs)} PNGs -> {out_dir} and {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
