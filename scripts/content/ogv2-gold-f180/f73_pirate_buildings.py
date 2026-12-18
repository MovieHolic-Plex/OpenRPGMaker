#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F73) — Pirate-Isles Hero Buildings (5 Hero Buildings).

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/pirate-isles.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
crisp bleached Caribbean coral-limestone whitewash (`white` & `coolwhite` + `stone`,
ZERO yellow cast!), weathered ship-teak & tarred galleon hull timbers (`darkwood`,
`wood`, `cedar`, `cha`), luminous turquoise lagoon accents (`teal`, `foliage`, `glass`),
crimson pirate sailcloth (`red`), and strict Mode-1 (`방식 1`) Pirate/Nautical
Pictogram Plaques (ZERO text/letters anywhere).

Generates 5 Hero Buildings (250-360 lines per sprite):
  1. pi-f18-bld-shipwreck-rum-tavern.png   (8x6 = 128x96px,  signSlot: dx=2, dy=3, w=4, h=1)
  2. pi-f18-bld-governor-bastion-fort.png  (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  3. pi-f18-bld-smuggler-cove-warehouse.png(7x6 = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  4. pi-f18-bld-cartographer-compass-shop.png (6x6 = 96x96px, signSlot: dx=1, dy=3, w=4, h=1)
  5. pi-f18-bld-lagoon-voodoo-stilt-hut.png(6x6 = 96x96px,   building)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "meta_f73.json"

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
    """Pixel-exact RGBA canvas locked to `pirate-isles.json` material ramps."""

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

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_caribbean_contact_shadow(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Soft 2-step cool harbour-slate contact shadow anchored beneath plinths."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x - x0 + y - y0 < 2) or (x1 - x + y1 - y < 2):
                continue
            edge = min(x - x0, x1 - x, y1 - y)
            tone = 0 if (y <= y0 + 2 and edge >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_coral_whitewash_wall(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, sun_limit_x: int, seed: int = 11
) -> None:
    """Bleached Caribbean coral-limestone whitewash (pure coolwhite/white, ZERO yellow cast)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            sun = x < sun_limit_x
            n = _hnoise(x // 2, y // 2, seed)
            if y == y0:
                cv.p(x, y, C("coolwhite", 1))
            elif y == y0 + 1:
                cv.p(x, y, C("coolwhite", 2 if sun else 1))
            elif n < 26:
                # Subtle flaking whitewash revealing cool coral-limestone beneath
                cv.p(x, y, C("stone", 5 if sun else 4))
            elif n > 218:
                cv.p(x, y, C("white", 6 if sun else 5))
            else:
                if sun:
                    cv.p(x, y, C("white", 5 if (x + y) % 5 != 0 else 6))
                else:
                    cv.p(x, y, C("coolwhite", 4 if (x + y) % 4 != 0 else 3))


def draw_rum_barrel(cv: Canvas, bx: int, by: int, w: int = 10, h: int = 12) -> None:
    """3/4 standing oak rum barrel with top lid ellipse, iron hoops & brass bung."""
    for y in range(by, by + h):
        bulge = 1 if (2 <= y - by <= h - 3) else 0
        lx = bx - bulge
        rx = bx + w - 1 + bulge
        for x in range(lx, rx + 1):
            rel = x - lx
            span = max(1, rx - lx)
            if x in (lx, rx) or y in (by, by + h - 1):
                cv.p(x, y, C("darkwood", 0))
            elif y - by <= 2:
                cv.p(x, y, C("cha", 6 if rel < span * 0.6 else 5))
            elif y - by in (4, h - 4):
                # Forged steel barrel hoops
                sh = 5 if rel < span * 0.45 else (3 if rel < span * 0.78 else 1)
                cv.p(x, y, C("steel", sh))
            else:
                stave = (x - bx) % 3 == 0
                if rel < span * 0.35:
                    cv.p(x, y, C("cha", 4 if stave else 5))
                elif rel < span * 0.72:
                    cv.p(x, y, C("cha", 3 if stave else 4))
                else:
                    cv.p(x, y, C("wood", 1 if stave else 2))
    # Brass spigot on front belly
    cv.p(bx + w // 2, by + h - 5, C("orange", 4))
    cv.p(bx + w // 2, by + h - 6, C("orange", 5))


def draw_turquoise_shutter_window(
    cv: Canvas, wx: int, wy: int, ww: int, wh: int, warm_glow: bool = True
) -> None:
    """Caribbean turquoise louvered shutters flanking a mullioned nautical window."""
    sw = 4
    # Left shutter
    cv.rect(wx - sw, wy, wx - 1, wy + wh - 1, C("teal", 0))
    for y in range(wy + 1, wy + wh - 1):
        louver = (y - wy) % 2 == 0
        for x in range(wx - sw + 1, wx - 1):
            cv.p(x, y, C("teal", 4 if louver else 2))
        cv.p(wx - sw + 1, y, C("teal", 5 if louver else 3))
    # Right shutter
    cv.rect(wx + ww, wy, wx + ww + sw - 1, wy + wh - 1, C("teal", 0))
    for y in range(wy + 1, wy + wh - 1):
        louver = (y - wy) % 2 == 0
        for x in range(wx + ww + 1, wx + ww + sw - 1):
            cv.p(x, y, C("teal", 3 if louver else 1))
    # Window frame & panes
    cv.rect(wx, wy, wx + ww - 1, wy + wh - 1, C("darkwood", 1))
    for y in range(wy + 1, wy + wh - 1):
        for x in range(wx + 1, wx + ww - 1):
            if warm_glow:
                dist = abs(x - (wx + ww // 2)) + abs(y - (wy + wh // 2))
                if dist <= 2:
                    cv.p(x, y, C("orange", 5))
                elif dist <= 5:
                    cv.p(x, y, C("orange", 4))
                else:
                    cv.p(x, y, C("orange", 2))
            else:
                refl = (x - wx + y - wy) in (2, 3)
                cv.p(x, y, C("glass", 5 if refl else (3 if y < wy + wh // 2 else 1)))
    # Mullion crossbars
    mx = wx + ww // 2
    my = wy + wh // 2
    cv.vline(mx, wy + 1, wy + wh - 2, C("wood", 2))
    cv.hline(wx + 1, wx + ww - 2, my, C("wood", 2))
    # Bleached coral-stone sill
    cv.hline(wx - sw, wx + ww + sw - 1, wy + wh, C("white", 5))
    cv.hline(wx - sw, wx + ww + sw - 1, wy + wh + 1, C("stone", 2))


# ==============================================================================
# 1. `pi-f18-bld-shipwreck-rum-tavern.png` (8x6 = 128x96px, building)
#    Inverted Galleon-Hull & Palm-Thatch Pirate Tavern
#    signSlot: {"dx": 2, "dy": 3, "w": 4, "h": 1} -> x=32..95, y=48..63
# ==============================================================================
def build_shipwreck_rum_tavern() -> Canvas:
    cv = Canvas(128, 96)

    # 1. Contact shadow & raised ship-deck porch foundation (`y=88..95`)
    draw_caribbean_contact_shadow(cv, 6, 90, 123, 95)
    for y in range(86, 94):
        for x in range(7, 121):
            if x in (7, 120) or y == 93:
                cv.p(x, y, C("stone", 0))
            elif y == 86:
                cv.p(x, y, C("cedar", 5 if x < 84 else 4))
            elif y == 87:
                cv.p(x, y, C("wood", 3 if x % 8 != 0 else 1))
            else:
                # Coral-limestone foundation blocks under timber deck
                joint = (x + (4 if y >= 90 else 0)) % 9 == 0 or y == 90
                if joint:
                    cv.p(x, y, C("stone", 1))
                else:
                    cv.p(x, y, C("stone", 4 if x < 82 else 3))
                    if y == 92 and _hnoise(x, y, 3) < 60:
                        cv.p(x, y, C("moss", 2))

    # Central timber welcome steps (`dx=3..4 -> x=48..79, y=88..95`)
    for step_i, sy in enumerate((88, 90, 92, 94)):
        sx0 = 47 - step_i
        sx1 = 80 + step_i
        cv.hline(sx0, sx1, sy, C("cedar", 5 - (step_i // 2)))
        if sy + 1 < 96:
            cv.hline(sx0, sx1, sy + 1, C("darkwood", 1))
        cv.p(sx0, sy, C("darkwood", 0))
        cv.p(sx1, sy, C("darkwood", 0))

    # 2. Coral-whitewash & ship-teak timber-framed facade (`x=9..118, y=46..85`)
    cv.rect(9, 46, 118, 85, C("darkwood", 0))
    draw_coral_whitewash_wall(cv, 11, 48, 116, 85, sun_limit_x=82, seed=19)

    # Heavy weathered ship-teak vertical posts, corner beams & mid-floor girder
    for px in (9, 10, 30, 31, 46, 47, 80, 81, 96, 97, 117, 118):
        for y in range(47, 86):
            if px in (9, 118):
                cv.p(px, y, C("darkwood", 0))
            else:
                left_hi = px in (10, 30, 46, 80, 96)
                grain = _hnoise(px, y // 3, 23) > 150
                cv.p(px, y, C("wood", (4 if grain else 3) if left_hi else 2))
    # Horizontal timber belt beam (`y=63..65`)
    cv.hline(10, 117, 63, C("darkwood", 1))
    cv.hline(10, 117, 64, C("wood", 4))
    cv.hline(10, 117, 65, C("darkwood", 0))
    # Shipwright diagonal knee-braces on 2F corners
    for k in range(6):
        cv.p(11 + k, 53 - k, C("wood", 3))
        cv.p(29 - k, 53 - k, C("wood", 2))
        cv.p(98 + k, 53 - k, C("wood", 3))
        cv.p(116 - k, 53 - k, C("wood", 2))

    # Upper mezzanine turquoise-shuttered windows (`y=50..60`)
    draw_turquoise_shutter_window(cv, 16, 50, 9, 10, warm_glow=True)
    draw_turquoise_shutter_window(cv, 103, 50, 9, 10, warm_glow=True)

    # 3. Mode-1 Pictogram Signboard (`signSlot: dx=2, dy=3, w=4, h=1` -> `x=32..95, y=48..63`)
    #    Foaming Rum Tankard & Crossed Silver Cutlasses (ZERO text/letters!)
    sx0, sy0, sx1, sy1 = 33, 49, 94, 62
    cv.rect(sx0, sy0, sx1, sy1, C("darkwood", 0))
    cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("cha", 6))
    cv.hline(sx0 + 1, sx1 - 1, sy1 - 1, C("cha", 3))
    cv.vline(sx0 + 1, sy0 + 1, sy1 - 1, C("cha", 5))
    cv.vline(sx1 - 1, sy0 + 1, sy1 - 1, C("cha", 2))
    # Brass corner rivets
    for rx, ry in ((sx0 + 2, sy0 + 2), (sx1 - 2, sy0 + 2), (sx0 + 2, sy1 - 2), (sx1 - 2, sy1 - 2)):
        cv.p(rx, ry, C("orange", 5))
    # Deep midnight-navy sign backing
    for y in range(sy0 + 2, sy1 - 1):
        for x in range(sx0 + 2, sx1 - 1):
            cv.p(x, y, C("navy", 1 if (x + y) % 5 != 0 else 0))

    # Left & Right Crossed Pirate Cutlasses arcing behind & flanking the tankard
    for step in range(20):
        # Left saber blade sweeping from bottom-left hilt (`x=39, y=59`) toward upper-right (`x=58, y=52`)
        bx_l = 39 + step
        by_l = 59 - (step * 7) // 19
        cv.p(bx_l, by_l, C("steel", 6))
        cv.p(bx_l, by_l + 1, C("steel", 4))
        # Right saber blade sweeping from bottom-right hilt (`x=88, y=59`) toward upper-left (`x=69, y=52`)
        bx_r = 88 - step
        by_r = 59 - (step * 7) // 19
        cv.p(bx_r, by_r, C("steel", 6))
        cv.p(bx_r, by_r + 1, C("steel", 3))
    # Golden brass basket hilts & pommels on both cutlasses
    for hx, dir_s in ((39, 1), (88, -1)):
        cv.rect(hx - 1, 57, hx + 1, 60, C("orange", 4))
        cv.p(hx, 58, C("orange", 5))
        cv.p(hx - 2 * dir_s, 59, C("cha", 5))
        cv.p(hx + dir_s, 56, C("orange", 5))

    # Center Foaming Golden Rum Tankard (`x=58..69, y=51..60`)
    cv.rect(59, 53, 67, 60, C("darkwood", 0))
    for y in range(54, 60):
        for x in range(60, 67):
            band = y in (55, 58)
            if band:
                cv.p(x, y, C("orange", 5 if x < 64 else 3))
            else:
                cv.p(x, y, C("cha", 6 if x < 63 else (5 if x < 65 else 3)))
    # Tankard handle on right (`x=68..70, y=54..58`)
    cv.hline(67, 69, 54, C("orange", 4))
    cv.vline(69, 54, 58, C("orange", 4))
    cv.hline(67, 69, 58, C("orange", 3))
    # Frothy white rum/ale foam head spilling over left rim (`y=51..54`)
    for fx, fy, fc in (
        (59, 52, 5), (60, 51, 6), (61, 51, 6), (62, 50, 6), (63, 51, 6),
        (64, 51, 6), (65, 51, 5), (66, 52, 5), (67, 52, 4),
        (59, 53, 6), (60, 52, 6), (61, 52, 6), (62, 52, 6), (63, 52, 5),
        (64, 52, 6), (65, 52, 5), (66, 53, 4), (59, 54, 5), (60, 53, 6),
    ):
        cv.p(fx, fy, C("white", fc))

    # 4. 1F Crimson Sailcloth Porch Awnings, Central Cabin Doors & Tavern Windows (`y=66..86`)
    # Left & Right striped crimson pirate sailcloth awnings (`x=10..45` and `x=82..117, y=65..71`)
    for ax0, ax1 in ((10, 45), (82, 117)):
        for y in range(65, 72):
            dy_a = y - 65
            for x in range(ax0, ax1 + 1):
                stripe = ((x - ax0) // 4) % 2 == 0
                if y == 71:
                    # Scalloped awning fringe
                    if (x % 4) != 3:
                        cv.p(x, y, C("red", 2) if stripe else C("coolwhite", 3))
                elif x in (ax0, ax1):
                    cv.p(x, y, C("red", 0))
                else:
                    if stripe:
                        cv.p(x, y, C("red", 4 if dy_a <= 2 else (3 if dy_a <= 4 else 1)))
                    else:
                        cv.p(x, y, C("white", 6 if dy_a <= 2 else (5 if dy_a <= 4 else 3)))

    # 1F Tavern Windows behind porch (`y=72..81`)
    draw_turquoise_shutter_window(cv, 17, 72, 10, 8, warm_glow=True)
    draw_turquoise_shutter_window(cv, 101, 72, 10, 8, warm_glow=True)

    # Central Arched Galleon-Cabin Double Entrance (`dx=3..4 -> x=48..79, y=66..87`)
    cv.rect(49, 67, 78, 87, C("darkwood", 0))
    # Carved ship-timber arch lintel & rope molding
    for x in range(49, 79):
        arch = 0 if 53 <= x <= 74 else 1
        cv.p(x, 66 + arch, C("cha", 5 if x < 66 else 3))
        cv.p(x, 67 + arch, C("darkwood", 1))
    # Double mahogany saloon doors (`x=52..63` and `x=64..75`)
    for y in range(69, 87):
        for x in range(52, 76):
            if x in (52, 63, 64, 75):
                cv.p(x, y, C("darkwood", 0))
            else:
                sun = x < 64
                plank = (x % 3) == 0
                cv.p(x, y, C("cha", (4 if plank else 5) if sun else (3 if plank else 4)))
    # Glowing brass-rimmed porthole windows set into each tavern door leaf
    for dcx in (57, 69):
        cv.disc(dcx, 75, 3.2, C("orange", 3))
        cv.disc(dcx, 75, 2.1, C("orange", 5))
        cv.p(dcx, 75, C("rooftile", 6))
        # Brass ring pull
        cv.p(dcx + (3 if dcx == 57 else -3), 80, C("orange", 5))
    # Flanking wrought-iron hanging ship lanterns (`x=44, 83, y=70..76`)
    for lx in (44, 83):
        cv.hline(lx - 1, lx + 1, 70, C("kuro", 1))
        cv.rect(lx - 1, 71, lx + 1, 74, C("orange", 4))
        cv.p(lx, 72, C("orange", 5))
        cv.p(lx, 73, C("rooftile", 6))
        cv.hline(lx - 1, lx + 1, 75, C("kuro", 1))

    # 5. Porch Props: Oak Rum Barrels, Turquoise Glass Demijohn & Coiled Hemp Rope (`y=75..87`)
    draw_rum_barrel(cv, 12, 76, 9, 11)
    draw_rum_barrel(cv, 22, 77, 9, 10)
    draw_rum_barrel(cv, 17, 69, 8, 9)  # Stacked top cask
    # Turquoise wicker-wrapped rum demijohn bottle (`x=34..39, y=80..86`)
    cv.disc(36.5, 83.5, 2.6, C("teal", 3))
    cv.p(36, 82, C("teal", 5))
    cv.p(36, 80, C("teal", 4))
    cv.p(36, 79, C("cha", 5))
    # Right porch: rum barrel + tavern bench + coiled hawser rope + leaning iron anchor
    draw_rum_barrel(cv, 87, 76, 9, 11)
    # Coiled hemp hawser (`x=99..106, y=82..86`)
    for y in range(82, 87):
        for x in range(99, 107):
            ring = abs(x - 102.5) + abs(y - 84)
            if ring <= 4.2:
                cv.p(x, y, C("straw", 4 if (x + y) % 2 == 0 else 2))
    # Leaning iron kedge anchor against right post (`x=110..116, y=75..86`)
    cv.vline(113, 75, 85, C("kuro", 3))
    cv.hline(111, 115, 77, C("wood", 4))
    cv.line(110, 83, 113, 86, C("kuro", 4))
    cv.line(116, 83, 113, 86, C("kuro", 2))

    # 6. 3/4 Roof: Woven Palm-Thatch Side Eaves + Inverted Tarred Galleon Hull (`y=10..48`)
    # First paint flared left & right woven palm-thatch veranda roofs (`y=23..48`)
    for y in range(23, 49):
        t = (y - 23) / 25.0
        lx0 = int(round(13 - t * 9))
        lx1 = 28
        rx0 = 99
        rx1 = int(round(114 + t * 9))
        for seg_x0, seg_x1, is_left in ((lx0, lx1, True), (rx0, rx1, False)):
            for x in range(seg_x0, seg_x1 + 1):
                tier = (y - 23) % 5
                frond = (x + (y // 2)) % 4
                if y == 48:
                    # Scalloped palm-frond eave tips
                    if (x % 3) != 0:
                        cv.p(x, y, C("straw", 1))
                elif x == seg_x0 and is_left:
                    cv.p(x, y, C("straw", 0))
                elif x == seg_x1 and not is_left:
                    cv.p(x, y, C("straw", 0))
                elif tier == 0:
                    cv.p(x, y, C("straw", 1 if not is_left else 2))
                else:
                    # Interleave golden-tan sun-cured palm straw with fresh tropical green palm fronds
                    fresh = _hnoise(x // 3, y // 4, 41) < 62
                    if fresh:
                        cv.p(x, y, C("foliage", (4 if frond == 0 else 3) if is_left else 2))
                    else:
                        base_s = 4 if is_left else 3
                        cv.p(x, y, C("straw", min(5, base_s + (1 if frond == 0 else -1 if frond == 2 else 0))))

    # Central Upturned Tarred Galleon Hull Roof (`x=14..113, y=10..47`)
    for y in range(11, 48):
        v = (y - 11) / 36.0
        # Bowed ship-hull beam curvature: tapered stem/stern at ridge, swelling tumblehome midships
        arch_spread = int(round(math.sin(v * math.pi * 0.68) * 12))
        hx0 = 22 - arch_spread
        hx1 = 105 + arch_spread
        for x in range(hx0, hx1 + 1):
            sun = x < 74
            plank_row = (y - 11) % 4
            rib = (x - 20) % 12 in (0, 1)
            if x in (hx0, hx1) or y == 47:
                cv.p(x, y, C("darkwood", 0))
            elif y >= 44:
                # Heavy carved gunwale rail with oxidized turquoise copper sheathing accents
                if y == 44:
                    cv.p(x, y, C("cha", 5 if sun else 3))
                elif (x // 6) % 3 == 1:
                    cv.p(x, y, C("teal", 3 if sun else 2))
                else:
                    cv.p(x, y, C("darkwood", 2 if sun else 1))
            elif rib:
                # Exposed curved galleon hull futtock ribs + iron/brass bolts
                bolt = (y - 11) % 6 == 2 and (x - 20) % 12 == 0
                if bolt:
                    cv.p(x, y, C("orange", 4 if sun else 3))
                else:
                    cv.p(x, y, C("wood", (4 if (x - 20) % 12 == 0 else 3) if sun else 2))
            elif plank_row == 0:
                # Clinker plank lap shadow
                cv.p(x, y, C("darkwood", 1 if sun else 0))
            elif plank_row == 1:
                cv.p(x, y, C("wood", 3 if sun else 2))
            else:
                tar = _hnoise(x // 3, y // 2, 57) < 85
                if tar:
                    cv.p(x, y, C("kuro", 2 if sun else 1))
                else:
                    cv.p(x, y, C("darkwood", (4 if sun else 2) if plank_row == 2 else (3 if sun else 1)))

    # Upturned Central Oak Keel Spine along the ridge (`x=20..107, y=9..14`)
    for x in range(20, 108):
        iron_band = (x % 12) in (0, 1)
        cv.p(x, 9, C("darkwood", 0))
        cv.p(x, 10, C("steel", 5) if iron_band else C("cedar", 5 if x < 76 else 4))
        cv.p(x, 11, C("steel", 3) if iron_band else C("wood", 4 if x < 76 else 3))
        cv.p(x, 12, C("darkwood", 1))
    # Carved dragon/scroll stempost & sternpost horns at keel ends (`x=16..21` and `x=106..111`)
    for dx_k, base_x in ((-1, 20), (1, 107)):
        for k in range(1, 5):
            cv.p(base_x + dx_k * k, 10 - k // 2, C("cha", 5 if dx_k < 0 else 4))
            cv.p(base_x + dx_k * k, 11 - k // 2, C("darkwood", 1))

    # Two Projecting Brass-Rimmed Porthole Dormers (`cx=39, cy=30` and `cx=88, cy=30`)
    for dcx in (39, 88):
        # Gabled ship-timber dormer hood
        for dy_d in range(-8, 7):
            half_w = min(8, 3 + (dy_d + 8) // 2) if dy_d < -1 else 7
            for dx_d in range(-half_w, half_w + 1):
                px, py = dcx + dx_d, 30 + dy_d
                if abs(dx_d) == half_w or dy_d in (-8, 6):
                    cv.p(px, py, C("darkwood", 0))
                elif dy_d <= -2:
                    cv.p(px, py, C("cha", 5 if dx_d < 0 else 3))
                else:
                    cv.p(px, py, C("wood", 3 if dx_d < 0 else 2))
        # Brass porthole ring + warm rum-lantern interior glow
        cv.disc(dcx, 31, 4.6, C("darkwood", 0))
        cv.disc(dcx, 31, 3.8, C("orange", 3))
        cv.disc(dcx, 31, 2.6, C("orange", 5))
        cv.p(dcx - 1, 30, C("rooftile", 6))
        cv.vline(dcx, 29, 33, C("darkwood", 2))
        cv.hline(dcx - 2, dcx + 2, 31, C("darkwood", 2))

    # Galley Copper-and-Brick Stovepipe Chimney (`x=96..103, y=3..19`)
    cv.rect(96, 6, 102, 18, C("brick", 0))
    for y in range(7, 18):
        for x in range(97, 102):
            if y in (7, 8, 12):
                cv.p(x, y, C("kuro", 4 if x < 100 else 2))
            else:
                cv.p(x, y, C("brick", 5 if x < 99 else (4 if x < 101 else 2)))
    cv.hline(95, 103, 6, C("kuro", 3))
    cv.hline(96, 102, 5, C("kuro", 5))
    # Drifting cool-white hearth smoke puff
    for sx_p, sy_p, sc in ((100, 3, 4), (101, 2, 5), (103, 2, 4), (104, 1, 3)):
        cv.p(sx_p, sy_p, C("coolwhite", sc))

    # Rooftop Jolly Roger Weathervane (`x=59..75, y=1..10`) — ZERO letters!
    cv.vline(63, 1, 10, C("kuro", 2))
    cv.p(63, 1, C("orange", 5))
    # Iron wind arrow pointer (`x=58..68, y=9` — pure arrow fletching & spearhead, zero letters)
    cv.hline(58, 68, 8, C("steel", 4))
    cv.p(57, 8, C("orange", 5))
    cv.p(58, 7, C("orange", 4))
    cv.p(58, 9, C("orange", 4))
    # Tattered black Jolly Roger pennant (`x=64..75, y=2..7`) with tiny skull & crossbones
    for y in range(2, 8):
        rx_end = 75 - (1 if y in (4, 7) else 0)
        for x in range(64, rx_end + 1):
            cv.p(x, y, C("kuro", 0 if x == rx_end or y in (2, 7) else 1))
    # Crisp 3x3 white skull + crossed bone pixels on flag
    for fx, fy in ((68, 3), (69, 3), (70, 3), (68, 4), (70, 4), (69, 5), (67, 6), (71, 6), (67, 3), (71, 3)):
        cv.p(fx, fy, C("white", 6))

    return cv


# ==============================================================================
# 2. `pi-f18-bld-governor-bastion-fort.png` (8x7 = 128x112px, building)
#    Bleached Coral-Limestone Colonial Naval Bastion Fort
#    signSlot: {"dx": 2, "dy": 4, "w": 4, "h": 1} -> x=32..95, y=64..79
# ==============================================================================
def build_governor_bastion_fort() -> Canvas:
    cv = Canvas(128, 112)

    # 1. Contact shadow & broad fortress flagstone apron (`y=103..111`)
    draw_caribbean_contact_shadow(cv, 4, 105, 124, 111)
    for y in range(103, 110):
        for x in range(5, 123):
            if x in (5, 122) or y == 109:
                cv.p(x, y, C("stone", 0))
            elif y == 103:
                cv.p(x, y, C("white", 5 if x < 86 else 4))
            else:
                joint = (x + (5 if y >= 106 else 0)) % 10 == 0 or y == 106
                cv.p(x, y, C("stone", 2 if joint else (5 if x < 82 else 4)))
    # Central gateway flagstone ramp (`dx=3..4 -> x=48..79, y=104..111`)
    for y in range(104, 111):
        for x in range(46, 82):
            if x in (46, 81) or y == 110:
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("coolwhite", 4 if (x + y) % 7 != 0 else 3))

    # 2. Battered Bleached Coral-Limestone Bastion Wall (`y=58..103`)
    #    Sloped colonial `escarpa` batter widens from `x=9..118` at cordon (`y=58`) to `x=6..121` at base (`y=103`)
    for y in range(58, 104):
        batter = (y - 58) // 14
        bx0 = 9 - batter
        bx1 = 118 + batter
        course = (y - 58) // 5
        mortar_h = (y - 58) % 5 == 0
        for x in range(bx0, bx1 + 1):
            sun = x < 84
            quoin = (x - bx0 < 6) or (bx1 - x < 6)
            mortar_v = ((x + (5 if course % 2 else 0)) % 11 == 0)
            if x in (bx0, bx1):
                cv.p(x, y, C("stone", 0))
            elif quoin:
                # Alternating dressed coral-limestone corner quoins
                q_long = (course % 2 == 0) or (x - bx0 < 4) or (bx1 - x < 4)
                if mortar_h:
                    cv.p(x, y, C("stone", 2))
                elif q_long:
                    cv.p(x, y, C("white", 6 if sun else 4))
                else:
                    cv.p(x, y, C("coolwhite", 4 if sun else 3))
            elif mortar_h or mortar_v:
                cv.p(x, y, C("coolwhite", 2 if sun else 1))
            else:
                n = _hnoise(x // 2, y // 2, 71)
                if y >= 99 and n < 55:
                    # Sea-spray dampness & emerald sea-moss along fortress foot
                    cv.p(x, y, C("moss", 2))
                elif n < 38:
                    cv.p(x, y, C("stone", 5 if sun else 4))
                elif n > 210:
                    cv.p(x, y, C("white", 6 if sun else 5))
                else:
                    cv.p(x, y, C("white", 5) if sun else C("coolwhite", 4))

    # Rounded Colonial Stone Cordon Molding (`Cordón`, `y=56..59`)
    cv.hline(8, 119, 56, C("stone", 1))
    for x in range(8, 120):
        sun = x < 86
        cv.p(x, 57, C("white", 6 if sun else 5))
        cv.p(x, 58, C("coolwhite", 4 if sun else 3))
        cv.p(x, 59, C("stone", 2 if sun else 1))
    cv.p(7, 57, C("stone", 0))
    cv.p(120, 57, C("stone", 0))

    # 3. Flanking Casemate Cannon Embrasures (`x=14..28` & `x=99..113, y=66..77`)
    for ex0 in (15, 100):
        ex1 = ex0 + 12
        # Bevelled coral-stone embrasure splay
        cv.rect(ex0 - 1, 65, ex1 + 1, 77, C("stone", 2))
        cv.hline(ex0 - 1, ex1 + 1, 77, C("white", 5))
        cv.rect(ex0 + 1, 67, ex1 - 1, 75, C("ink", 0))
        # Iron casemate bars + protruding cast-iron cannon muzzle
        for bx_bar in range(ex0 + 2, ex1 - 1, 3):
            cv.vline(bx_bar, 67, 75, C("steel", 2))
        mcx = (ex0 + ex1) // 2
        cv.disc(mcx, 72, 3.2, C("kuro", 3))
        cv.disc(mcx, 72, 2.2, C("kuro", 5))
        cv.disc(mcx, 72, 1.2, C("ink", 0))
        cv.p(mcx - 1, 70, C("kuro", 7))

    # 4. Mode-1 Pictogram Plaque (`signSlot: dx=2, dy=4, w=4, h=1` -> `x=32..95, y=64..79`)
    #    Iron-Cannon & Crowned-Anchor Royal Naval Relief Plaque (ZERO letters!)
    px0, py0, px1, py1 = 33, 65, 94, 78
    cv.rect(px0, py0, px1, py1, C("stone", 1))
    # Molded bleached coral-stone & gilded bronze border
    cv.hline(px0 + 1, px1 - 1, py0 + 1, C("white", 6))
    cv.hline(px0 + 1, px1 - 1, py1 - 1, C("stone", 3))
    cv.rect(px0 + 2, py0 + 2, px1 - 2, py1 - 2, C("orange", 3))
    cv.hline(px0 + 2, px1 - 2, py0 + 2, C("orange", 5))
    # Royal Navy deep-blue enamel field
    for y in range(py0 + 3, py1 - 2):
        for x in range(px0 + 3, px1 - 2):
            cv.p(x, y, C("navy", 1 if (x + y) % 4 != 0 else 2))

    # Center Pictogram: Golden Crowned Fouled Anchor (`x=59..68, y=67..76`)
    # 3-point naval crown (`y=67..69`)
    for cx_pt in (61, 64, 67):
        cv.p(cx_pt, 67, C("orange", 5))
    cv.hline(61, 67, 68, C("orange", 5))
    cv.hline(61, 67, 69, C("red", 3))  # Crimson velvet crown cushion
    # Golden anchor shank, stock & flukes (`y=70..76`)
    cv.vline(64, 70, 76, C("orange", 5))
    cv.hline(61, 67, 71, C("orange", 4))
    cv.line(60, 74, 64, 76, C("orange", 5))
    cv.line(68, 74, 64, 76, C("orange", 4))
    cv.p(60, 73, C("orange", 5))
    cv.p(68, 73, C("orange", 4))
    # White fouled hawser twist across shank
    cv.p(63, 72, C("white", 6))
    cv.p(65, 73, C("white", 5))
    cv.p(63, 74, C("white", 6))

    # Left & Right Opposing Cast-Iron Naval Cannons + Cannonball Triads (`x=38..55` & `x=72..89`)
    # Left cannon barrel aiming left (`x=39..53, y=70..73`)
    cv.rect(40, 70, 52, 72, C("kuro", 4))
    cv.hline(40, 52, 70, C("steel", 6))
    cv.vline(39, 69, 73, C("kuro", 6))  # Muzzle swell
    cv.p(53, 71, C("orange", 4))  # Cascabel knob
    # Wooden naval gun carriage & brass wheel (`x=44..51, y=73..75`)
    cv.rect(44, 73, 51, 74, C("cha", 4))
    cv.disc(46, 75, 1.3, C("orange", 4))
    cv.disc(50, 75, 1.3, C("orange", 4))
    # Right cannon barrel aiming right (`x=75..88, y=70..73`)
    cv.rect(75, 70, 87, 72, C("kuro", 4))
    cv.hline(75, 87, 70, C("steel", 6))
    cv.vline(88, 69, 73, C("kuro", 6))
    cv.p(74, 71, C("orange", 4))
    cv.rect(76, 73, 83, 74, C("cha", 4))
    cv.disc(77, 75, 1.3, C("orange", 4))
    cv.disc(81, 75, 1.3, C("orange", 4))

    # 5. Rusticated Fortress Gateway Arch, Portcullis & Bastion Forecourt Props (`y=80..104`)
    # Projecting rusticated stone portal (`x=43..84, y=80..104`, centered on `dx=3..4 -> x=48..79`)
    for y in range(80, 104):
        for x in range(43, 85):
            if x in (43, 84) or y == 80:
                cv.p(x, y, C("stone", 1))
            elif (y - 80) % 4 == 0:
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("white", 6 if x < 64 else 5))
    # Semi-circular arched gateway opening (`x=50..77, y=83..104`)
    for y in range(83, 104):
        for x in range(50, 78):
            in_arch = True
            if y < 91:
                if (x - 63.5) ** 2 + ((y - 91) * 1.65) ** 2 > 14.2 ** 2:
                    in_arch = False
            if in_arch:
                if y < 91 and (x - 63.5) ** 2 + ((y - 91) * 1.65) ** 2 > 12.2 ** 2:
                    # Rusticated stone arch voussoirs
                    cv.p(x, y, C("stone", 3 if (x + y) % 3 == 0 else 5))
                elif y <= 92:
                    # Raised spiked iron portcullis grate in upper arch
                    grid = (x % 4 == 0) or (y in (86, 89, 91))
                    if y == 92 and x % 4 == 0:
                        cv.p(x, y, C("steel", 5))  # Iron portcullis teeth
                    elif grid:
                        cv.p(x, y, C("kuro", 4 if x % 4 == 0 else 2))
                    else:
                        cv.p(x, y, C("ink", 0))
                else:
                    # Iron-studded double fortress oak doors (`y=93..103`)
                    if x in (50, 63, 64, 77):
                        cv.p(x, y, C("darkwood", 0))
                    elif (y in (95, 100)) and (x % 3 == 1):
                        cv.p(x, y, C("steel", 5))  # Iron door studs
                    else:
                        cv.p(x, y, C("wood", 3 if x < 64 else 2))

    # Flanking brass garrison lanterns + stacked iron cannonball pyramids + turquoise copper scuppers
    for lx in (46, 81):
        cv.rect(lx - 1, 88, lx + 1, 92, C("orange", 4))
        cv.p(lx, 90, C("orange", 5))
        cv.p(lx, 87, C("kuro", 2))
    # Turquoise verdigris copper drainage scuppers (`x=21, 106, y=82..86`)
    for sx_sc in (21, 106):
        cv.rect(sx_sc, 82, sx_sc + 2, 84, C("teal", 3))
        cv.p(sx_sc + 1, 83, C("ink", 0))
        cv.vline(sx_sc + 1, 85, 89, C("teal", 4))
    # Stacked cast-iron cannonball pyramids on stone plinths (`x=16..27` & `x=100..111, y=95..103`)
    for cbx in (17, 101):
        cv.rect(cbx - 1, 101, cbx + 10, 103, C("stone", 3))
        for row_i, count in enumerate((4, 3, 2, 1)):
            for bi in range(count):
                bx_ball = cbx + bi * 3 + row_i * 1
                by_ball = 100 - row_i * 2
                cv.disc(bx_ball + 0.5, by_ball, 1.3, C("kuro", 2))
                cv.p(bx_ball, by_ball - 1, C("steel", 5))

    # 6. 3/4 Crenellated Cannon Parapet Deck & Corner Garita Sentry Turrets (`y=21..55`)
    # Paved 3/4 top gundeck (`x=10..117, y=22..55`)
    for y in range(22, 56):
        t = (y - 22) / 33.0
        gx0 = int(round(16 - t * 6))
        gx1 = int(round(111 + t * 6))
        for x in range(gx0, gx1 + 1):
            if x in (gx0, gx1) or y == 22:
                cv.p(x, y, C("stone", 0))
            else:
                joint = (x % 8 == 0) or ((y - 22) % 6 == 0)
                if joint:
                    cv.p(x, y, C("stone", 2))
                else:
                    sun = (x + y) < 126
                    cv.p(x, y, C("stone", 5 if sun else 4))

    # North parapet wall (`y=21..26`) with merlons
    for x in range(16, 112):
        in_merlon = ((x - 16) % 12) < 8
        if in_merlon:
            cv.vline(x, 19, 24, C("white", 5 if x < 76 else 4))
            cv.p(x, 19, C("stone", 1))
            cv.p(x, 20, C("white", 6))
        else:
            cv.vline(x, 22, 24, C("coolwhite", 3))

    # Gundeck Ordnance on the 3/4 roof (`y=33..52`): Four Cast-Iron Naval Cannons on Red/Teak Garrison Carriages!
    for cx_gun in (26, 44, 83, 101):
        # Garrison wooden carriage (`y=38..47`)
        cv.rect(cx_gun - 4, 39, cx_gun + 4, 46, C("red", 2))
        cv.hline(cx_gun - 4, cx_gun + 4, 39, C("red", 4))
        # Cast-iron cannon barrel pointing south toward front embrasure (`y=36..54`)
        for y in range(36, 54):
            bw = 2 if y < 48 else 1
            for x in range(cx_gun - bw, cx_gun + bw + 1):
                if x == cx_gun - bw:
                    cv.p(x, y, C("steel", 5))
                elif x == cx_gun + bw:
                    cv.p(x, y, C("kuro", 1))
                else:
                    cv.p(x, y, C("kuro", 3 if y % 5 != 0 else 5))
        cv.p(cx_gun, 35, C("orange", 4))  # Brass cascabel

    # South Front Crenellated Parapet (`y=48..55`) with bevelled embrasure cutouts around the 4 cannons!
    for x in range(9, 119):
        in_embrasure = any(abs(x - cg) <= 3 for cg in (26, 44, 83, 101))
        top_y = 52 if in_embrasure else 47
        for y in range(top_y, 56):
            if y == top_y:
                cv.p(x, y, C("stone", 1))
            elif y == top_y + 1:
                cv.p(x, y, C("white", 6 if x < 84 else 5))
            else:
                cv.p(x, y, C("coolwhite", 4 if x < 84 else 3))
        if in_embrasure:
            # Redraw cannon muzzle tip protruding cleanly over south embrasure sill!
            for cg in (26, 44, 83, 101):
                if abs(x - cg) <= 1:
                    cv.p(x, 52, C("kuro", 4 if x <= cg else 2))
                    cv.p(x, 53, C("ink", 0) if x == cg else C("kuro", 3))

    # Projecting Circular Corner Sentry Turrets (`Garitas`, `cx=9, cy=48` and `cx=118, cy=48`)
    for gcx in (9, 118):
        sun_g = gcx < 64
        # Corbelled stone base cone (`y=52..62`)
        for dy_g in range(0, 10):
            hw = max(1, 5 - dy_g // 2)
            for x in range(gcx - hw, gcx + hw + 1):
                cv.p(x, 53 + dy_g, C("stone", 4 if x <= gcx else 2))
        # Cylindrical whitewash sentry turret (`y=41..53`)
        cv.rect(gcx - 5, 42, gcx + 5, 52, C("stone", 0))
        for y in range(43, 53):
            for x in range(gcx - 4, gcx + 5):
                cv.p(x, y, C("white", 6 if x < gcx + (2 if sun_g else 0) else 4))
        # Vertical musket loophole slit
        cv.vline(gcx, 45, 49, C("ink", 0))
        # Domed coral-stone cupola cap (`y=36..42`)
        for dy_c in range(6):
            hw = 5 - dy_c // 2
            cv.hline(gcx - hw, gcx + hw, 42 - dy_c, C("white", 6 - dy_c // 2))
        cv.p(gcx, 35, C("orange", 5))

    # 7. Central Red-Tile Colonial Watch Cupola & Naval Ensign Mast (`x=47..80, y=1..38`)
    # Octagonal bleached coral-limestone watchtower drum (`x=49..78, y=17..37`)
    cv.rect(49, 17, 78, 37, C("stone", 0))
    for y in range(18, 37):
        for x in range(50, 78):
            sun = x < 68
            if x in (55, 72):
                cv.p(x, y, C("coolwhite", 2))
            elif y == 36:
                cv.p(x, y, C("stone", 3))
            else:
                cv.p(x, y, C("white", 6 if sun else 4))
    # Three arched belfry openings (`y=21..30`) with gleaming bronze fort bell in center arch
    for acx in (54, 64, 73):
        aw = 2 if acx != 64 else 3
        cv.rect(acx - aw, 22, acx + aw, 30, C("ink", 0))
        cv.hline(acx - aw + 1, acx + aw - 1, 21, C("ink", 0))
        cv.hline(acx - aw, acx + aw, 31, C("white", 6))
    # Bronze fort bell inside center arch (`cx=64, y=23..28`)
    cv.hline(63, 65, 24, C("orange", 5))
    cv.rect(62, 25, 66, 27, C("orange", 4))
    cv.vline(63, 25, 27, C("orange", 5))
    cv.p(64, 28, C("rooftile", 6))

    # Spanish-Colonial Terracotta Barrel-Tile Cupola Roof (`x=46..81, y=8..18`)
    for y in range(8, 19):
        t = (y - 8) / 10.0
        rx0 = int(round(58 - t * 12))
        rx1 = int(round(69 + t * 12))
        for x in range(rx0, rx1 + 1):
            flute = (x - rx0) % 3
            sun = x < 66
            if x in (rx0, rx1) or y == 8:
                cv.p(x, y, C("brick", 0))
            elif y == 18:
                # Scalloped Spanish barrel-tile eaves
                cv.p(x, y, C("aka", 6 if flute == 1 else 2))
            else:
                if flute == 1:
                    cv.p(x, y, C("aka", 5 if sun else 4))
                elif flute == 0:
                    cv.p(x, y, C("brick", 4 if sun else 3))
                else:
                    cv.p(x, y, C("brick", 2 if sun else 1))

    # Brass spire finial & fluttering Crimson-and-White Colonial Ensign (`x=63..78, y=1..8`)
    cv.vline(64, 1, 8, C("orange", 4))
    cv.p(64, 1, C("orange", 5))
    for y in range(2, 7):
        for x in range(65, 77):
            fy = y + (1 if (x - 65) >= 6 else 0)
            # Crisp crimson-and-white colonial naval ensign cross (ZERO letters!)
            cross = (x - 65) in (3, 4) or y == 4
            cv.p(x, fy, C("red", 3 if x < 72 else 2) if cross else C("white", 6 if x < 72 else 4))

    return cv


# ==============================================================================
# 3. `pi-f18-bld-smuggler-cove-warehouse.png` (7x6 = 112x96px, building)
#    Waterfront Teak-and-Stone Contraband Boathouse
#    signSlot: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_smuggler_cove_warehouse() -> Canvas:
    cv = Canvas(112, 96)

    # 1. Waterfront dock apron, pilings & cool harbour contact shadow (`y=87..95`)
    draw_caribbean_contact_shadow(cv, 5, 90, 108, 95)
    # Timber wharf deck & coral sea-wall apron (`x=6..105, y=87..94`)
    for y in range(87, 94):
        for x in range(6, 106):
            if x in (6, 105) or y == 93:
                cv.p(x, y, C("darkwood", 0))
            elif y == 87:
                plank = (x % 6) == 0
                cv.p(x, y, C("darkwood", 2) if plank else C("cedar", 5 if x < 72 else 4))
            elif y == 88:
                cv.p(x, y, C("wood", 3 if x < 72 else 2))
            else:
                # Damp coral-stone wharf foundation with emerald tide-moss
                joint = (x % 9 == 0) or y == 90
                if joint:
                    cv.p(x, y, C("stone", 1))
                elif y >= 91 and _hnoise(x, y, 83) < 90:
                    cv.p(x, y, C("foliage", 2 if (x + y) % 2 == 0 else 1))
                else:
                    cv.p(x, y, C("stone", 3 if x < 70 else 2))

    # Timber dock pilings along front wharf edge (`x=10, 31, 64, 100, y=86..95`)
    for px_pile in (9, 30, 64, 100):
        cv.rect(px_pile, 86, px_pile + 3, 94, C("darkwood", 0))
        for y in range(87, 94):
            cv.p(px_pile + 1, y, C("wood", 4 if y < 91 else 2))
            cv.p(px_pile + 2, y, C("wood", 2 if y < 91 else 1))
            if y >= 92:
                cv.p(px_pile + 1, y, C("teal", 2))
        # Rope mooring wrap + bleached cap
        cv.hline(px_pile + 1, px_pile + 2, 86, C("cedar", 5))
        cv.hline(px_pile, px_pile + 3, 89, C("straw", 4))

    # 2. Lower 1F Coral-Limestone Sea-Wall + Upper 2F Weathered Teak Clapboard (`y=46..86`)
    cv.rect(7, 46, 104, 86, C("darkwood", 0))
    # Lower 1F (`y=65..86`): Heavy dressed coral-limestone blocks
    for y in range(65, 87):
        course = (y - 65) // 5
        mh = (y - 65) % 5 == 0
        for x in range(8, 104):
            sun = x < 72
            mv = ((x + (5 if course % 2 else 0)) % 10 == 0)
            if mh or mv:
                cv.p(x, y, C("stone", 2 if sun else 1))
            else:
                n = _hnoise(x // 2, y // 2, 91)
                if y >= 83 and n < 70:
                    cv.p(x, y, C("moss", 2))
                elif n > 195:
                    cv.p(x, y, C("white", 5 if sun else 4))
                else:
                    cv.p(x, y, C("stone", 5 if sun else 4))

    # Heavy ship-teak belt timber (`y=63..65`) & vertical framing posts
    cv.hline(8, 103, 63, C("darkwood", 1))
    cv.hline(8, 103, 64, C("cha", 4))
    cv.hline(8, 103, 65, C("darkwood", 0))

    # Upper 2F (`y=47..62`): Horizontal weathered ship-teak clapboard planking
    for y in range(47, 63):
        board = (y - 47) % 4
        for x in range(8, 104):
            sun = x < 74
            seam = ((x + (y // 4) * 13) % 19 == 0)
            if board == 0 or seam:
                cv.p(x, y, C("darkwood", 1))
            elif board == 1:
                cv.p(x, y, C("wood", 5 if sun else 3))
            else:
                cv.p(x, y, C("wood", 4 if sun else 2))
    for vx in (8, 9, 30, 31, 80, 81, 102, 103):
        cv.vline(vx, 47, 86, C("darkwood", 1 if vx in (8, 103) else 2))

    # Flanking 2F Turquoise-Rimmed Porthole Loft Windows (`cx=19, cy=55` & `cx=91, cy=55`)
    for pcx in (19, 91):
        cv.disc(pcx, 55, 5.0, C("darkwood", 0))
        cv.disc(pcx, 55, 4.0, C("teal", 3))
        cv.disc(pcx, 55, 2.7, C("orange", 4))
        cv.p(pcx - 1, 54, C("orange", 5))
        cv.vline(pcx, 52, 58, C("darkwood", 1))
        cv.hline(pcx - 3, pcx + 3, 55, C("darkwood", 1))

    # 3. Mode-1 Pictogram Plaque (`signSlot: dx=2, dy=3, w=3, h=1` -> `x=32..79, y=48..63`)
    #    Golden Skull-Doubloon Coin & Twin Steel Smuggler Cargo Hooks (ZERO text!)
    sx0, sy0, sx1, sy1 = 33, 49, 78, 62
    cv.rect(sx0, sy0, sx1, sy1, C("darkwood", 0))
    # Iron-strapped driftwood frame with steel corner bolts
    cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("cha", 5))
    cv.hline(sx0 + 1, sx1 - 1, sy1 - 1, C("cha", 2))
    cv.vline(sx0 + 1, sy0 + 1, sy1 - 1, C("cha", 4))
    cv.vline(sx1 - 1, sy0 + 1, sy1 - 1, C("cha", 2))
    for rx, ry in ((sx0 + 2, sy0 + 2), (sx1 - 2, sy0 + 2), (sx0 + 2, sy1 - 2), (sx1 - 2, sy1 - 2)):
        cv.p(rx, ry, C("steel", 6))
    for y in range(sy0 + 2, sy1 - 1):
        for x in range(sx0 + 2, sx1 - 1):
            cv.p(x, y, C("kuro", 1 if (x + y) % 5 != 0 else 0))

    # Center Golden Skull-Doubloon Coin (`cx=55.5, cy=55.5, r=4.8`)
    cv.disc(55.5, 55.5, 4.8, C("orange", 3))
    cv.disc(55.5, 55.5, 3.8, C("orange", 5))
    cv.disc(55.5, 55.5, 2.8, C("orange", 4))
    # Crisp skull relief inside golden doubloon
    for kx, ky in ((55, 53), (56, 53), (54, 54), (55, 54), (56, 54), (57, 54), (55, 56), (56, 56)):
        cv.p(kx, ky, C("rooftile", 6))
    cv.p(54, 55, C("orange", 1))  # Left eye socket
    cv.p(57, 55, C("orange", 1))  # Right eye socket

    # Left & Right Curved Steel Contraband Cargo Hooks (`x=38..47` & `x=64..73`)
    # Left cargo hook: wooden T-handle at top-left, gleaming curved steel hook below
    cv.hline(39, 43, 52, C("cha", 6))
    cv.vline(41, 53, 56, C("steel", 5))
    for hx, hy in ((41, 57), (42, 58), (43, 59), (45, 59), (46, 58), (46, 56), (45, 55)):
        cv.p(hx, hy, C("steel", 6))
        cv.p(hx, hy + 1, C("steel", 3))
    # Right cargo hook mirrored
    cv.hline(68, 72, 52, C("cha", 6))
    cv.vline(70, 53, 56, C("steel", 5))
    for hx, hy in ((70, 57), (69, 58), (68, 59), (66, 59), (65, 58), (65, 56), (66, 55)):
        cv.p(hx, hy, C("steel", 6))
        cv.p(hx, hy + 1, C("steel", 3))

    # 4. 1F Main Contraband Double Cargo Doors (`dx=2..3 -> x=32..63`) & Right Boathouse Sea-Gate Arch
    # Main Double Cargo Doors (`x=33..62, y=66..87`)
    cv.rect(33, 66, 62, 87, C("darkwood", 0))
    cv.hline(33, 62, 66, C("stone", 5))  # Heavy stone lintel
    for y in range(68, 87):
        for x in range(35, 61):
            if x in (35, 47, 48, 60):
                cv.p(x, y, C("darkwood", 0))
            elif y in (71, 82):
                # Forged iron strap hinges
                cv.p(x, y, C("steel", 4 if x < 48 else 3))
            else:
                # Diagonal cross-braced teak warehouse doors
                brace = abs((x - 36) - (y - 68) * 11 // 18) <= 1 or abs((60 - x) - (y - 68) * 11 // 18) <= 1
                if brace:
                    cv.p(x, y, C("cha", 5 if x < 48 else 4))
                else:
                    cv.p(x, y, C("wood", 3 if x < 48 else 2))
    # Heavy brass padlock on center hasp (`x=47..49, y=76..79`)
    cv.hline(46, 50, 76, C("steel", 5))
    cv.rect(47, 77, 49, 79, C("orange", 5))

    # Right Boathouse Arched Iron-Grated Sea-Canal Slipway (`x=70..97, y=68..87`)
    for y in range(68, 87):
        for x in range(70, 98):
            in_arch = True
            if y < 76 and (x - 83.5) ** 2 + ((y - 76) * 1.6) ** 2 > 13.5 ** 2:
                in_arch = False
            if in_arch:
                if y < 76 and (x - 83.5) ** 2 + ((y - 76) * 1.6) ** 2 > 11.4 ** 2:
                    cv.p(x, y, C("stone", 4 if (x + y) % 3 else 2))
                elif y >= 83:
                    # Turquoise lagoon canal water lapping inside slipway + prow of hidden skiff!
                    ripple = (x + y) % 5 == 0
                    cv.p(x, y, C("teal", 4 if ripple else (2 if y == 83 else 1)))
                else:
                    bar = (x % 4 == 0) or (y == 75)
                    cv.p(x, y, C("steel", 3) if bar else C("ink", 0))
    # Hidden smuggler skiff bow peeking inside slipway (`x=80..88, y=80..85`)
    for dy_b in range(5):
        cv.hline(83 - dy_b, 84 + dy_b, 80 + dy_b, C("cha", 4 if dy_b < 2 else 3))
    # Glowing turquoise smuggler signal lantern beside sea-gate (`x=67, y=71..75`)
    cv.rect(66, 71, 68, 74, C("teal", 4))
    cv.p(67, 72, C("foliage", 6))
    cv.p(67, 70, C("kuro", 2))

    # 5. Netted Contraband Rum/Gunpowder Crates on Left Wharf (`x=10..30, y=72..87`)
    # Wooden contraband crates (`x=11..23, y=74..86`) wrapped in criss-cross hemp cargo net
    cv.rect(11, 75, 22, 86, C("darkwood", 0))
    for y in range(76, 86):
        for x in range(12, 22):
            net = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            frame = x in (12, 21) or y in (76, 85)
            if net:
                cv.p(x, y, C("straw", 5 if x < 18 else 4))
            elif frame:
                cv.p(x, y, C("cedar", 4))
            else:
                cv.p(x, y, C("cha", 3))
    # Black-iron Gunpowder Keg with crimson danger band (`x=22..29, y=78..86`, ZERO letters!)
    cv.rect(22, 78, 29, 86, C("kuro", 0))
    for y in range(79, 86):
        for x in range(23, 29):
            if y in (81, 82):
                cv.p(x, y, C("red", 4 if x < 26 else 2))
            elif y == 79:
                cv.p(x, y, C("kuro", 4))
            else:
                cv.p(x, y, C("kuro", 3 if x < 26 else 1))
    cv.p(25, 81, C("orange", 5))  # Tiny golden spark dot on crimson band

    # 6. 3/4 Weathered Ship-Teak Shingle Roof, Crimson Sailcloth Patch & Projecting Pulley Loft (`y=2..47`)
    for y in range(10, 48):
        t = (y - 10) / 37.0
        rx0 = int(round(13 - t * 9))
        rx1 = int(round(98 + t * 9))
        shingle_row = (y - 10) % 5
        for x in range(rx0, rx1 + 1):
            sun = x < 68
            if x in (rx0, rx1) or y == 47:
                cv.p(x, y, C("darkwood", 0))
            elif y in (10, 11):
                # Heavy weathered driftwood ridge beam with iron straps
                strap = (x % 14) in (0, 1)
                cv.p(x, y, C("steel", 4) if strap else C("cedar", 5 if y == 10 else 3))
            elif 14 <= x <= 33 and 18 <= y <= 35:
                # Lashed Crimson Sailcloth Tarpaulin Patch over roof leak!
                edge_p = x in (14, 33) or y in (18, 35)
                stitch = (x in (15, 32) and y % 4 == 0) or (y in (19, 34) and x % 4 == 0)
                fold = (x + y) % 7 == 0
                if edge_p:
                    cv.p(x, y, C("red", 0))
                elif stitch:
                    cv.p(x, y, C("straw", 5))
                else:
                    cv.p(x, y, C("red", 2 if fold else (4 if x < 26 else 3)))
            else:
                joint = ((x + (shingle_row // 1) * 3 + (y // 5) * 4) % 7 == 0)
                if shingle_row == 0 or joint:
                    cv.p(x, y, C("darkwood", 1))
                elif y >= 43 and _hnoise(x, y, 97) < 75:
                    # Damp coastal sea-moss near eaves
                    cv.p(x, y, C("moss", 3 if sun else 2))
                else:
                    tone = 5 if (sun and shingle_row == 1) else (4 if sun else 3)
                    cv.p(x, y, C("cedar" if (x + y) % 9 == 0 else "wood", tone))

    # Sloped Sea-Glass Warehouse Skylight on right roof (`x=77..92, y=21..34`)
    cv.rect(77, 21, 92, 34, C("darkwood", 0))
    cv.rect(78, 22, 91, 33, C("wood", 4))
    for px_g in (79, 85):
        for y in range(23, 33):
            for x in range(px_g, px_g + 5):
                glint = (x - px_g + y - 23) in (2, 3)
                cv.p(x, y, C("glass", 6 if glint else (4 if y < 28 else 2)))

    # Central Projecting Cargo Pulley Loft Gable & Hanging Contraband Keg (`x=40..71, y=2..45`)
    for y in range(6, 28):
        dy_g = y - 6
        hw = min(16, 4 + (dy_g * 12) // 14)
        gx0, gx1 = 55 - hw, 56 + hw
        for x in range(gx0, gx1 + 1):
            if x in (gx0, gx1):
                cv.p(x, y, C("darkwood", 0))
            elif dy_g <= 2 or abs(x - 55.5) >= hw - 2:
                cv.p(x, y, C("cha", 5 if x < 56 else 3))
            elif y >= 15 and 48 <= x <= 63:
                # Open dark loft hoist alcove
                cv.p(x, y, C("ink", 0))
            else:
                cv.p(x, y, C("wood", 3 if x < 56 else 2))
    # Projecting heavy oak hoist cathead beam (`x=54..57, y=2..16`) + iron pulley wheel + rope sling
    cv.rect(54, 2, 57, 16, C("darkwood", 0))
    cv.rect(55, 3, 56, 15, C("cha", 5))
    # Iron pulley block & tackle (`x=53..58, y=15..20`)
    cv.disc(55.5, 18, 2.6, C("steel", 2))
    cv.disc(55.5, 18, 1.6, C("steel", 5))
    cv.vline(55, 20, 29, C("straw", 4))
    cv.vline(56, 20, 29, C("steel", 4))
    # Suspended rope-netted contraband rum keg mid-hoist (`x=50..61, y=29..38`)
    cv.rect(50, 30, 61, 37, C("darkwood", 0))
    for y in range(31, 37):
        for x in range(51, 61):
            net = ((x + y) % 3 == 0)
            hoop = x in (53, 58)
            if net:
                cv.p(x, y, C("straw", 5))
            elif hoop:
                cv.p(x, y, C("steel", 5))
            else:
                cv.p(x, y, C("cha", 5 if y < 34 else 3))

    return cv


# ==============================================================================
# 4. `pi-f18-bld-cartographer-compass-shop.png` (6x6 = 96x96px, building)
#    Port Navigator & Shipwright Instrument Shop
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_cartographer_compass_shop() -> Canvas:
    cv = Canvas(96, 96)

    # 1. Contact shadow & bleached coral-limestone storefront terrace (`y=87..95`)
    draw_caribbean_contact_shadow(cv, 4, 90, 92, 95)
    for y in range(87, 94):
        for x in range(5, 91):
            if x in (5, 90) or y == 93:
                cv.p(x, y, C("stone", 0))
            elif y == 87:
                cv.p(x, y, C("white", 6 if x < 62 else 5))
            elif y == 88:
                cv.p(x, y, C("coolwhite", 4 if x < 62 else 3))
            else:
                joint = (x % 8 == 0) or y == 90
                cv.p(x, y, C("stone", 2 if joint else (5 if x < 62 else 4)))

    # Central stepped coral-stone entrance threshold (`dx=2..3 -> x=32..63, y=89..95`)
    for step_i, sy in enumerate((89, 91, 93)):
        sx0, sx1 = 33 - step_i, 62 + step_i
        cv.hline(sx0, sx1, sy, C("white", 6 - step_i))
        cv.hline(sx0, sx1, sy + 1, C("stone", 2))
        cv.p(sx0, sy, C("stone", 0))
        cv.p(sx1, sy, C("stone", 0))
    # Tiny inlaid brass compass star on front threshold step (`x=47..48, y=91`)
    cv.p(47, 91, C("orange", 5))
    cv.p(48, 91, C("orange", 4))

    # 2. Bleached Coral-Plaster Facade with Dressed Stone Corner Quoins (`x=6..89, y=46..86`)
    cv.rect(6, 46, 89, 86, C("stone", 0))
    draw_coral_whitewash_wall(cv, 8, 48, 87, 86, sun_limit_x=62, seed=107)

    # Dressed coral-limestone corner quoins (`x=7..12` & `x=83..88`)
    for y in range(47, 87):
        course = (y - 47) // 5
        mh = (y - 47) % 5 == 0
        long_q = (course % 2 == 0)
        lw = 6 if long_q else 4
        for x in range(7, 7 + lw):
            cv.p(x, y, C("stone", 2) if mh else C("coolwhite", 5 if x < 10 else 4))
        for x in range(89 - lw, 89):
            cv.p(x, y, C("stone", 2) if mh else C("coolwhite", 4 if x < 87 else 3))

    # Carved shipwright mahogany cornice & mid-wall molding (`y=46..48` & `y=63..65`)
    cv.hline(7, 88, 47, C("cha", 5))
    cv.hline(7, 88, 63, C("darkwood", 1))
    cv.hline(7, 88, 64, C("cha", 5))
    cv.hline(7, 88, 65, C("darkwood", 0))
    # Decorative turquoise ceramic sea-wave frieze tiles flanking signboard (`x=11..14` & `x=81..84, y=52..59`)
    for tx0 in (11, 81):
        cv.rect(tx0, 52, tx0 + 3, 59, C("teal", 1))
        for y in range(53, 59):
            cv.p(tx0 + 1, y, C("teal", 4 if y % 2 == 0 else 2))
            cv.p(tx0 + 2, y, C("teal", 5 if y % 2 == 1 else 3))

    # 3. Mode-1 Pictogram Signboard (`signSlot: dx=1, dy=3, w=4, h=1` -> `x=16..79, y=48..63`)
    #    8-Pointed Brass Compass Rose + Nautical Brass Sextant & Sea-Chart Scroll (ZERO letters!)
    sx0, sy0, sx1, sy1 = 16, 49, 79, 62
    cv.rect(sx0, sy0, sx1, sy1, C("darkwood", 0))
    # Polished shipwright mahogany frame with gleaming brass corner L-brackets
    cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("cha", 6))
    cv.hline(sx0 + 1, sx1 - 1, sy1 - 1, C("cha", 3))
    cv.vline(sx0 + 1, sy0 + 1, sy1 - 1, C("cha", 5))
    cv.vline(sx1 - 1, sy0 + 1, sy1 - 1, C("cha", 2))
    for bx_c in (sx0 + 1, sx1 - 3):
        for by_c in (sy0 + 1, sy1 - 3):
            cv.rect(bx_c, by_c, bx_c + 2, by_c + 2, C("orange", 5))
    # Midnight celestial-chart navy field with subtle silver star dots
    for y in range(sy0 + 2, sy1 - 1):
        for x in range(sx0 + 2, sx1 - 1):
            cv.p(x, y, C("navy", 1 if (x + y) % 5 != 0 else 0))
    for st_x, st_y in ((21, 52), (45, 51), (46, 59), (74, 52), (73, 59)):
        cv.p(st_x, st_y, C("coolwhite", 5))

    # Left-Center Pictogram: 8-Pointed Brass & Ivory Compass Rose (`cx=32, cy=55.5`, ZERO N/E/S/W letters!)
    ccx, ccy = 32, 55
    cv.disc(ccx, ccy + 0.5, 4.6, C("teal", 2))
    cv.disc(ccx, ccy + 0.5, 3.6, C("navy", 2))
    # Diagonal ordinal rays (`orange[4]`)
    for d in (-3, -2, 2, 3):
        cv.p(ccx + d, ccy + d, C("orange", 4))
        cv.p(ccx + d, ccy - d + 1, C("orange", 4))
    # Cardinal points (`N/S/E/W` pure spear tips in white & golden brass — zero letters!)
    cv.vline(ccx, 50, 61, C("orange", 5))
    cv.hline(ccx - 5, ccx + 5, ccy, C("orange", 5))
    cv.vline(ccx, 50, 53, C("white", 6))  # Bright North needle tip
    cv.p(ccx, ccy, C("teal", 5))  # Turquoise jewel pivot

    # Right-Center Pictogram: Gleaming Brass Nautical Sextant + Rolled Parchment Chart (`x=49..73`)
    # Sextant A-frame (`apex=(57, 51)`, curved graduated arc `y=58..60`)
    cv.line(57, 51, 51, 58, C("orange", 5))
    cv.line(57, 51, 63, 58, C("orange", 4))
    cv.line(57, 51, 59, 60, C("orange", 5))  # Movable index arm
    for x in range(50, 65):
        arc_y = 59 if 53 <= x <= 61 else 58
        cv.p(x, arc_y, C("orange", 5))
        cv.p(x, arc_y + 1, C("orange", 3))
    # Horizon sighting telescope across sextant (`x=52..63, y=54`)
    cv.hline(52, 62, 54, C("steel", 5))
    cv.p(63, 54, C("glass", 6))
    cv.p(57, 51, C("orange", 5))
    # Rolled Parchment Sea-Chart Scroll tied with crimson ribbon (`x=67..72, y=52..59`)
    for y in range(52, 60):
        cv.p(67, y, C("kinari", 5))
        cv.p(68, y, C("white", 6))
        cv.p(69, y, C("kinari", 4))
        cv.p(70, y, C("kinari", 2))
    cv.hline(67, 70, 55, C("red", 4))
    cv.p(71, 56, C("red", 3))

    # 4. 1F Storefront: Turquoise-Shuttered Display Windows & Shipwright Door (`dx=2..3 -> x=32..63`)
    # Central Arched Shipwright Door (`x=36..59, y=66..87`)
    cv.rect(36, 66, 59, 87, C("darkwood", 0))
    cv.hline(36, 59, 66, C("white", 6))
    for y in range(68, 87):
        for x in range(38, 58):
            if x in (38, 47, 48, 57):
                cv.p(x, y, C("darkwood", 0))
            else:
                sun = x < 48
                cv.p(x, y, C("cha", 5 if sun else 4) if (x % 3) else C("cha", 4 if sun else 3))
    # Brass ship's helm / turquoise compass window set into upper door (`cx=47.5, cy=74`)
    cv.disc(47.5, 74, 4.0, C("orange", 4))
    cv.disc(47.5, 74, 2.8, C("teal", 4))
    cv.p(47, 73, C("glass", 6))
    cv.p(45, 80, C("orange", 5))
    cv.p(50, 80, C("orange", 5))

    # Left & Right Turquoise-Shuttered Navigator Showcase Windows (`x=10..33` & `x=62..85, y=67..81`)
    for wx0, is_left_win in ((14, True), (66, False)):
        ww, wh = 15, 13
        # Open turquoise louvered shutters (`4px` wide each side)
        for sx_sh, sh_hi in ((wx0 - 4, 4), (wx0 + ww, 3)):
            cv.rect(sx_sh, 67, sx_sh + 3, 67 + wh - 1, C("teal", 0))
            for y in range(68, 67 + wh - 1):
                lv = (y % 2 == 0)
                for x in range(sx_sh + 1, sx_sh + 3):
                    cv.p(x, y, C("teal", sh_hi if lv else sh_hi - 2))
        # Showcase frame & dark maritime interior
        cv.rect(wx0, 67, wx0 + ww - 1, 67 + wh - 1, C("darkwood", 0))
        for y in range(68, 67 + wh - 1):
            for x in range(wx0 + 1, wx0 + ww - 1):
                refl = (x - wx0 + y - 68) in (3, 4)
                cv.p(x, y, C("glass", 4) if refl else C("glass", 1 if y < 74 else 0))
        if is_left_win:
            # Terrestrial Lagoon Globe inside left window (`cx=21, cy=74`)
            cv.disc(21, 74, 3.4, C("teal", 3))
            cv.p(20, 73, C("foliage", 5))
            cv.p(21, 74, C("foliage", 4))
            cv.p(22, 75, C("foliage", 3))
            # Brass meridian ring & stand
            for rx_g, ry_g in ((18, 73), (19, 71), (21, 70), (24, 73), (23, 77), (21, 78)):
                cv.p(rx_g, ry_g, C("orange", 5))
        else:
            # Brass hourglass & binnacle compass inside right window (`x=69..78, y=71..78`)
            cv.hline(69, 73, 71, C("orange", 5))
            cv.hline(69, 73, 77, C("orange", 4))
            cv.p(70, 72, C("glass", 5))
            cv.p(72, 72, C("glass", 5))
            cv.p(71, 74, C("orange", 5))
            cv.hline(70, 72, 76, C("rooftile", 6))
            # Brass ship chronometer box (`x=75..79, y=73..77`)
            cv.rect(75, 73, 79, 77, C("cha", 4))
            cv.disc(77, 75, 1.4, C("white", 6))
        # Bleached coral window sill
        cv.hline(wx0 - 4, wx0 + ww + 3, 67 + wh, C("white", 6))
        cv.hline(wx0 - 4, wx0 + ww + 3, 67 + wh + 1, C("stone", 2))

    # 5. Storefront Apron Props: Brass Harbor Spyglass on Tripod + Rolled Sea-Chart Barrel (`y=77..89`)
    # Left: Brass Telescope on teak tripod (`x=11..22, y=77..88`)
    cv.line(16, 81, 12, 88, C("wood", 3))
    cv.line(16, 81, 16, 88, C("wood", 4))
    cv.line(16, 81, 20, 88, C("wood", 2))
    # Tilted brass telescope barrel pointing skyward-left (`x=11..21, y=76..81`)
    for k in range(10):
        tx, ty = 20 - k, 81 - (k // 2)
        cv.p(tx, ty, C("orange", 5))
        cv.p(tx, ty + 1, C("orange", 3))
    cv.p(10, 76, C("glass", 6))  # Objective lens glint
    # Right: Mahogany Sea-Chart Barrel stuffed with rolled parchment maps (`x=73..83, y=76..88`)
    draw_rum_barrel(cv, 74, 79, 8, 9)
    for sx_m, sh_m in ((75, 75), (77, 74), (79, 76), (80, 75)):
        cv.vline(sx_m, sh_m, 80, C("white", 6 if sx_m % 2 else 5))
        cv.p(sx_m, sh_m + 2, C("red", 3))

    # 6. 3/4 Atlantic Slate & Verdigris Copper Roof + Spinning Copper Astrolabe Weathervane (`y=1..46`)
    for y in range(14, 47):
        t = (y - 14) / 32.0
        rx0 = int(round(14 - t * 10))
        rx1 = int(round(81 + t * 10))
        row_s = (y - 14) % 4
        for x in range(rx0, rx1 + 1):
            sun = x < 58
            hip_edge = (x - rx0 <= 2) or (rx1 - x <= 2)
            if x in (rx0, rx1) or y == 46:
                cv.p(x, y, C("tile", 0))
            elif y in (14, 15) or hip_edge:
                # Oxidized turquoise verdigris copper ridge & hip rolls!
                cv.p(x, y, C("teal", 4 if (sun or y == 14) else 3))
            elif y == 45:
                # Copper eave gutter
                cv.p(x, y, C("teal", 3 if (x % 4 != 0) else 5))
            else:
                joint = ((x + (y // 4) * 3) % 6 == 0)
                if row_s == 0 or joint:
                    cv.p(x, y, C("tile", 1))
                elif row_s == 1:
                    cv.p(x, y, C("tile", 5 if sun else 4))
                else:
                    cv.p(x, y, C("tile", 4 if sun else 2))

    # Left Roof: Brass-Framed Starlight Observatory Skylight (`x=15..33, y=23..38`)
    cv.rect(15, 23, 33, 38, C("darkwood", 0))
    cv.rect(16, 24, 32, 37, C("orange", 4))
    for py_s in (25, 31):
        for px_s in (17, 23, 28):
            pw = 4 if px_s < 28 else 3
            for y in range(py_s, py_s + 5):
                for x in range(px_s, px_s + pw):
                    gl = (x - px_s + y - py_s) == 2
                    cv.p(x, y, C("glass", 6 if gl else (4 if y < py_s + 3 else 2)))

    # Right Roof: Copper Telescope Dormer (`x=63..77, y=22..36`)
    for y in range(22, 36):
        hw = min(7, 2 + (y - 22) // 2)
        for x in range(70 - hw, 70 + hw + 1):
            if abs(x - 70) == hw or y == 22:
                cv.p(x, y, C("teal", 0))
            elif y <= 27:
                cv.p(x, y, C("teal", 4 if x < 70 else 2))
            else:
                cv.p(x, y, C("white", 5 if x < 70 else 3))
    cv.disc(70, 31, 3.0, C("orange", 4))
    cv.disc(70, 31, 1.8, C("glass", 5))
    # Brass roof spyglass barrel jutting slightly from dormer (`x=71..76, y=30..32`)
    cv.hline(71, 75, 31, C("orange", 5))
    cv.p(76, 31, C("glass", 6))

    # Center Rooftop Octagonal Verdigris Cupola & Copper Astrolabe Weathervane (`x=39..56, y=1..20`)
    cv.rect(40, 13, 55, 20, C("teal", 0))
    for y in range(14, 20):
        for x in range(41, 55):
            if y == 14:
                cv.p(x, y, C("teal", 5 if x < 49 else 3))
            elif x in (43, 47, 51):
                cv.p(x, y, C("orange", 4))
            else:
                cv.p(x, y, C("glass", 5 if y < 17 else 3))
    # Spinning Copper Armillary Sphere / Astrolabe Weathervane (`cx=47.5, cy=7, r=5.5`, ZERO letters!)
    cv.vline(47, 1, 13, C("orange", 4))
    cv.vline(48, 1, 13, C("orange", 3))
    # Outer copper meridian ring + diagonal ecliptic band + turquoise verdigris highlights
    for y in range(2, 13):
        for x in range(42, 54):
            d = math.hypot(x - 47.5, y - 7.0)
            if 4.3 <= d <= 5.4:
                cv.p(x, y, C("orange", 5 if x < 48 else 3))
            elif 2.4 <= d <= 3.3 and (x + y) % 2 == 0:
                cv.p(x, y, C("teal", 4))
    # Diagonal astrolabe alidade sight-rule (`x=43..52, y=10..4`) + central golden sun bead
    cv.line(43, 10, 52, 4, C("orange", 5))
    cv.disc(47.5, 7.0, 1.4, C("rooftile", 6))
    cv.p(47, 1, C("orange", 5))

    return cv


# ==============================================================================
# 5. `pi-f18-bld-lagoon-voodoo-stilt-hut.png` (6x6 = 96x96px, building)
#    Mystic Mangrove Stilt Witch-Hut
# ==============================================================================
def build_lagoon_voodoo_stilt_hut() -> Canvas:
    cv = Canvas(96, 96)

    # 1. Lagoon Pier Shadow, Mangrove Stilt Pilings & Prop Roots (`y=76..95`)
    draw_caribbean_contact_shadow(cv, 8, 89, 88, 95)
    # Subtle turquoise lagoon water shimmer rings around the bottom of the outer pilings
    for pcx in (16, 27, 68, 79):
        cv.hline(pcx - 4, pcx + 5, 93, C("teal", 2))
        cv.hline(pcx - 3, pcx + 4, 94, C("teal", 3))
        cv.p(pcx - 2, 94, C("teal", 5))

    # Sturdy barnacle-encrusted mangrove stilt pilings (`y=78..93`)
    for px_s in (14, 25, 67, 78):
        cv.rect(px_s, 78, px_s + 4, 93, C("darkwood", 0))
        for y in range(79, 93):
            cv.p(px_s + 1, y, C("wood", 4 if y < 88 else 2))
            cv.p(px_s + 2, y, C("wood", 3 if y < 88 else 1))
            cv.p(px_s + 3, y, C("darkwood", 2))
            if y >= 89:
                # Bioluminescent turquoise barnacles & lagoon algae at waterline
                cv.p(px_s + 1 + (y % 2), y, C("teal", 4 if y == 91 else 2))
        # Rope cross-lashings under stilt deck (`y=80..81`)
        cv.hline(px_s, px_s + 4, 80, C("straw", 4))

    # Gnarled curving mangrove prop-roots arching outward from outer pilings (`x=7..14` & `x=82..89`)
    for k in range(7):
        cv.p(14 - k, 82 + k, C("darkwood", 1))
        cv.p(14 - k, 83 + k, C("wood", 3))
        cv.p(82 + k, 82 + k, C("darkwood", 1))
        cv.p(82 + k, 83 + k, C("wood", 2))
    # Crossed under-deck bracing timbers
    cv.line(18, 81, 25, 89, C("wood", 2))
    cv.line(25, 81, 18, 89, C("darkwood", 2))
    cv.line(71, 81, 78, 89, C("wood", 2))
    cv.line(78, 81, 71, 89, C("darkwood", 2))

    # 2. Woven Reed & Salt-Bleached Driftwood Witch-Hut Cabin (`x=17..78, y=46..75`)
    cv.rect(17, 46, 78, 75, C("darkwood", 0))
    for y in range(47, 75):
        for x in range(18, 78):
            sun = x < 56
            if x in (18, 19, 34, 35, 60, 61, 76, 77):
                # Vertical driftwood log posts lashed with rope
                lash = (y % 8) in (0, 1)
                if lash:
                    cv.p(x, y, C("straw", 4))
                else:
                    cv.p(x, y, C("wood", 4 if (sun and x % 2 == 0) else 2))
            else:
                # Woven tropical split-bamboo / palm-mat herringbone wall texture
                weave = ((x + y) % 4 < 2)
                if weave:
                    cv.p(x, y, C("straw", 4 if sun else 3))
                else:
                    cv.p(x, y, C("cedar", 3 if sun else 2))

    # Left & Right Round Mystic Potion Windows (`cx=26, cy=58` & `cx=69, cy=58`)
    for wcx in (26, 69):
        cv.disc(wcx, 58, 4.8, C("darkwood", 0))
        cv.disc(wcx, 58, 3.8, C("wood", 4))
        cv.disc(wcx, 58, 2.7, C("teal", 3))
        cv.p(wcx - 1, 57, C("foliage", 6))  # Bioluminescent voodoo potion glow
        cv.p(wcx, 58, C("teal", 5))
        # Hanging spiral conch shell & dried crimson starfish charm below each window (`y=64..67`)
        cv.p(wcx, 64, C("straw", 4))
        cv.p(wcx - 1, 65, C("white", 6))
        cv.p(wcx, 65, C("pink", 4))
        cv.p(wcx + 1, 65, C("white", 5))
        cv.p(wcx, 66, C("pink", 3))

    # Central Beaded & Crimson-Cloth Witch-Hut Doorway (`x=37..58, y=59..75`)
    cv.rect(37, 59, 58, 75, C("darkwood", 0))
    for y in range(60, 75):
        for x in range(38, 58):
            # Parted crimson sailcloth & turquoise shell-bead curtains revealing warm cauldron firelight!
            curtain_w = max(2, 9 - (y - 60) // 2)
            in_left_drape = (x - 38) < curtain_w
            in_right_drape = (57 - x) < curtain_w
            if in_left_drape or in_right_drape:
                bead_col = (x % 3 == 0)
                if bead_col:
                    cv.p(x, y, C("teal", 5 if y % 2 == 0 else 3))
                else:
                    cv.p(x, y, C("red", 4 if x < 48 else 3))
            else:
                # Mystic cauldron glow inside doorway
                dist_glow = abs(x - 47.5) + abs(y - 70)
                if dist_glow <= 3:
                    cv.p(x, y, C("foliage", 6))
                elif dist_glow <= 6:
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("ink", 0))

    # 3. Foreground Elevated Driftwood Veranda Deck, Railings, Ritual Props & Wooden Pier Steps (`y=63..95`)
    # Veranda deck platform (`x=10..85, y=75..80`)
    cv.rect(10, 75, 85, 80, C("darkwood", 0))
    for x in range(11, 85):
        plank_gap = (x % 5 == 0)
        cv.p(x, 76, C("darkwood", 1) if plank_gap else C("cedar", 5 if x < 60 else 4))
        cv.p(x, 77, C("darkwood", 1) if plank_gap else C("wood", 4 if x < 60 else 3))
        cv.p(x, 78, C("darkwood", 2))
        cv.p(x, 79, C("darkwood", 1))

    # Bubbling Cast-Iron Voodoo Potion Cauldron on Left Veranda (`x=19..28, y=69..75`)
    cv.disc(23.5, 72.5, 3.6, C("kuro", 1))
    cv.disc(23.5, 72.5, 2.7, C("kuro", 3))
    cv.hline(21, 26, 70, C("kuro", 5))
    cv.hline(21, 26, 71, C("foliage", 5))  # Glowing emerald-turquoise brew!
    cv.p(23, 70, C("foliage", 6))
    cv.p(25, 69, C("teal", 5))

    # Giant Spiral Pink-Lipped Queen Conch Shell on Right Veranda (`x=68..78, y=70..75`)
    for y in range(70, 76):
        for x in range(68, 79):
            d = abs(x - 73) + abs(y - 73)
            if d <= 4:
                if x >= 74 and y >= 72:
                    cv.p(x, y, C("pink", 4 if y == 73 else 3))  # Rosy conch aperture lip!
                elif (x + y) % 3 == 0:
                    cv.p(x, y, C("kinari", 4))
                else:
                    cv.p(x, y, C("white", 6 if y <= 72 else 5))
    cv.p(67, 73, C("kinari", 5))  # Conch spire tip

    # Foreground rope-lashed driftwood veranda railings (`x=11..33` & `x=62..84, y=68..75`)
    for rx0, rx1 in ((11, 33), (62, 84)):
        for post_x in (rx0, rx1):
            cv.rect(post_x, 68, post_x + 2, 75, C("darkwood", 0))
            cv.vline(post_x + 1, 69, 75, C("cedar", 4))
        # Sagging hemp rope rails spanning in front of deck props
        for x in range(rx0 + 2, rx1):
            sag = 1 if 6 <= (x - rx0) <= 15 else 0
            cv.p(x, 70 + sag, C("straw", 5))
            cv.p(x, 73 + sag, C("straw", 3))

    # Left veranda corner post glowing turquoise spirit-jar lantern (`x=10..14, y=63..68`)
    cv.rect(10, 64, 13, 67, C("teal", 3))
    cv.p(11, 65, C("foliage", 6))
    cv.p(12, 65, C("white", 6))
    cv.hline(10, 13, 63, C("darkwood", 1))

    # Central Wooden Pier Steps descending from veranda (`dx=2..3 -> x=32..63, y=77..95`)
    for step_i, sy in enumerate(range(78, 95, 3)):
        sx0 = 35 - (step_i // 3)
        sx1 = 60 + (step_i // 3)
        for x in range(sx0, sx1 + 1):
            plank_seam = (x == 47)
            cv.p(x, sy, C("darkwood", 1) if plank_seam else C("cedar", 5 if x < 50 else 4))
            if sy + 1 < 96:
                cv.p(x, sy + 1, C("wood", 3 if x < 50 else 2))
            if sy + 2 < 96:
                cv.p(x, sy + 2, C("darkwood", 0))
    # Sloped rope handrails & bottom driftwood mooring newels (`x=32..35` & `x=60..63`)
    cv.line(33, 69, 32, 89, C("straw", 5))
    cv.line(62, 69, 63, 89, C("straw", 4))
    cv.rect(31, 88, 33, 94, C("darkwood", 0))
    cv.vline(32, 89, 93, C("cedar", 4))
    cv.rect(62, 88, 64, 94, C("darkwood", 0))
    cv.vline(63, 89, 93, C("wood", 3))

    # 4. Sea-Turtle Carapace Shield Totem Mounted Over Doorway (`cx=47.5, cy=52`, ZERO letters!)
    # Flanking crimson/turquoise macaw feathers & spiral conch horns (`x=36..59, y=47..58`)
    for dx_f in (-8, -7, 7, 8):
        cv.p(47 + dx_f, 51, C("red", 4))
        cv.p(47 + dx_f, 52, C("teal", 5))
        cv.p(47 + dx_f, 53, C("foliage", 5))
    # Oval Sea-Turtle Shell (`Carapace`, `x=41..54, y=46..58`)
    for y in range(46, 59):
        for x in range(41, 55):
            nx = (x - 47.5) / 6.5
            ny = (y - 52.0) / 6.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.74:
                    # Notched ivory marginal rim plates of turtle shell
                    cv.p(x, y, C("white", 6 if (x + y) % 2 == 0 else 4))
                else:
                    # Hexagonal emerald-and-amber sea-turtle scute plates!
                    scute_line = (abs(x - 47) in (0, 3)) or ((y - 47) % 4 == 0)
                    if scute_line:
                        cv.p(x, y, C("cha", 5 if y < 53 else 3))
                    else:
                        cv.p(x, y, C("foliage", 4 if x < 48 else 3))

    # 5. Steep Curved Woven Palm-Frond Witch-Hut Roof + Hanging Glowing Turquoise Glass Floats (`y=2..48`)
    # Crooked stovepipe/mangrove incense chimney venting mystic turquoise wisps (`x=65..71, y=7..23`)
    cv.rect(65, 11, 70, 23, C("darkwood", 0))
    for y in range(12, 23):
        cv.p(66, y, C("wood", 4))
        cv.p(67, y, C("wood", 3))
        cv.p(68, y, C("darkwood", 2))
    cv.hline(64, 71, 11, C("wood", 4))
    for wx_s, wy_s, wc in ((68, 9, 4), (69, 7, 5), (71, 6, 5), (72, 4, 3)):
        cv.p(wx_s, wy_s, C("teal", wc))

    # Steep witch-hat curved woven palm-frond roof (`y=5..48`)
    for y in range(5, 49):
        t = (y - 5) / 43.0
        # Concave swooping tropical witch-hut roof curve (`t ** 0.84` flares wide at eaves!)
        half_w = int(round(3 + (t ** 0.84) * 38))
        rx0 = 47 - half_w
        rx1 = 48 + half_w
        tier = (y - 5) % 6
        for x in range(rx0, rx1 + 1):
            # Organic frond-jag sunlit transition instead of a straight vertical split
            sun = (x + ((y * 5) % 7) - 3) < 52
            rib_frond = ((x - 47) + (y // 3)) % 5
            if y == 48:
                # Shaggy layered palm-frond eave tassels
                if (x % 3) != 1:
                    cv.p(x, y, C("foliage", 2) if (x % 6 == 0) else C("straw", 1))
            elif x in (rx0, rx1):
                cv.p(x, y, C("foliage", 0) if tier < 3 else C("straw", 0))
            elif tier == 0:
                # Deep layered palm-tier overlap shadow
                cv.p(x, y, C("straw", 1 if sun else 0))
            else:
                # Rich 2-5px clustered weave of golden-tan dried palm & lush emerald mangrove fronds
                cluster = _hnoise((x + tier) // 3, y // 4, 131)
                if cluster < 82:
                    # Lush tropical green fan-palm frond cluster & mangrove creeper vine
                    shade = 5 if (sun and rib_frond == 0 and tier <= 2) else (4 if sun else (3 if rib_frond < 3 else 2))
                    cv.p(x, y, C("foliage", shade))
                elif cluster < 120:
                    cv.p(x, y, C("moss", 4 if sun else 2))
                else:
                    shade_s = 5 if (sun and rib_frond == 0) else (4 if sun else (3 if rib_frond < 3 else 2))
                    cv.p(x, y, C("straw", shade_s))

    # Crossed Bleached Driftwood Ridge Horns & Turquoise Spirit Crystal at Apex (`x=41..54, y=1..9`)
    cv.line(42, 2, 50, 9, C("cedar", 6))
    cv.line(53, 2, 45, 9, C("cedar", 5))
    cv.line(42, 3, 50, 10, C("wood", 3))
    cv.line(53, 3, 45, 10, C("wood", 3))
    # Glowing turquoise lagoon talisman suspended between apex horns (`cx=47.5, y=3..6`)
    cv.p(47, 3, C("white", 6))
    cv.rect(47, 4, 48, 6, C("teal", 5))
    cv.p(47, 5, C("foliage", 6))

    # Four Hanging Luminous Turquoise Glass Fishing Floats in Rope Nets along Roof Eaves!
    for fcx, fcy in ((11, 51), (23, 50), (72, 50), (84, 51)):
        # Hemp suspension cord from eave
        cv.vline(fcx, 46, fcy - 3, C("straw", 4))
        # Glowing turquoise glass orb (`r=2.8`) with knotted rope net & bright specular star
        cv.disc(fcx, fcy, 2.9, C("teal", 1))
        cv.disc(fcx, fcy, 2.2, C("teal", 4))
        cv.p(fcx, fcy, C("foliage", 6))
        cv.p(fcx - 1, fcy - 1, C("white", 6))  # Crisp sea-glass glint
        # Rope macramé net knot at bottom
        cv.p(fcx, fcy + 3, C("straw", 4))

    return cv


# ==============================================================================
# METADATA (`meta_f73.json`) & CLI VERIFICATION PIPELINE
# ==============================================================================
METADATA_F73 = [
    {
        "id": "pi-f18-bld-shipwreck-rum-tavern",
        "name": "난파 갈레온 선체 럼주 선술집",
        "type": "building",
        "w": 8,
        "h": 6,
        "signSlot": {
            "dx": 2,
            "dy": 3,
            "w": 4,
            "h": 1,
            "note": "다국어 간판 오버레이 슬롯 (거품 럼주 조끼·교차 커틀라스 해적 픽토그램 현판 내장)",
        },
        "tags": [
            "pirate-isles",
            "pirate",
            "caribbean",
            "building",
            "tavern",
            "inn",
            "shipwreck",
            "rum",
        ],
        "description": "뒤집힌 타르 칠 갈레온 선체 지붕과 야자 초가 처마, 황동 현창 다락창과 해골 풍향계, 진홍 범포 차양과 럼주 오크통 데크 및 거품 럼주잔·교차 커틀라스 픽토그램 현판을 갖춘 해적 선술집",
    },
    {
        "id": "pi-f18-bld-governor-bastion-fort",
        "name": "총독부 산호석 해군 요새 보루",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {
            "dx": 2,
            "dy": 4,
            "w": 4,
            "h": 1,
            "note": "다국어 간판 오버레이 슬롯 (주철 함포·왕관 닻 식민 해군 픽토그램 석판 명판 내장)",
        },
        "tags": [
            "pirate-isles",
            "pirate",
            "colonial",
            "building",
            "fort",
            "bastion",
            "governor",
            "cannon",
        ],
        "description": "눈부신 백색 산호 석회암 경사 성벽과 포안 총안 흉벽·모서리 감시초소 가리타, 붉은 스페인 기와 종탑 큐폴라와 주철 함포 포대, 왕관 닻·쌍함포 픽토그램 석판 명판을 갖춘 식민 총독 요새",
    },
    {
        "id": "pi-f18-bld-smuggler-cove-warehouse",
        "name": "밀수꾼 암초만 보트하우스 창고",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {
            "dx": 2,
            "dy": 3,
            "w": 3,
            "h": 1,
            "note": "다국어 간판 오버레이 슬롯 (황금 해골 금화·쌍갈고리 밀수꾼 픽토그램 현판 내장)",
        },
        "tags": [
            "pirate-isles",
            "pirate",
            "smuggler",
            "building",
            "warehouse",
            "boathouse",
            "dock",
            "contraband",
        ],
        "description": "해풍에 바랜 선박 티크 널지붕과 진홍 범포 보수 천막, 다락 도르래 기중기와 그물에 묶인 밀수 럼주·화약통 더미, 수로 철창 보트 슬립웨이와 해골 금화·갈고리 픽토그램 현판을 갖춘 밀수 창고",
    },
    {
        "id": "pi-f18-bld-cartographer-compass-shop",
        "name": "항해사 해도·나침반 공방 상점",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {
            "dx": 1,
            "dy": 3,
            "w": 4,
            "h": 1,
            "note": "다국어 간판 오버레이 슬롯 (8방위 나침반 장미·황동 육분의와 해도 두루마리 픽토그램 현판 내장)",
        },
        "tags": [
            "pirate-isles",
            "pirate",
            "harbor",
            "building",
            "shop",
            "cartographer",
            "compass",
            "navigator",
        ],
        "description": "청록 루버 덧창이 달린 순백 산호 회벽 상점과 청동 녹청 테두리 슬레이트 지붕, 회전 구리 혼천의·아스트롤라베 풍향계와 삼각대 망원경·지구본 쇼윈도, 나침반 장미·육분의 픽토그램 현판을 갖춘 항해 도구점",
    },
    {
        "id": "pi-f18-bld-lagoon-voodoo-stilt-hut",
        "name": "맹그로브 라군 수상 주술 오두막",
        "type": "building",
        "w": 6,
        "h": 6,
        "tags": [
            "pirate-isles",
            "pirate",
            "lagoon",
            "building",
            "hut",
            "voodoo",
            "witch-hut",
            "stilt",
        ],
        "description": "가파르게 엮은 야자수 잎 고깔지붕 처마마다 발광 청록 유리 부표 구슬이 매달리고, 바다거북 등껍질 방패 토템과 분홍 소라 고둥, 맹그로브 수상 말뚝과 중앙 목조 잔교 계단을 갖춘 신비로운 라군 주술 오두막",
    },
]

BUILDERS = [
    ("pi-f18-bld-shipwreck-rum-tavern.png", build_shipwreck_rum_tavern, (128, 96)),
    ("pi-f18-bld-governor-bastion-fort.png", build_governor_bastion_fort, (128, 112)),
    ("pi-f18-bld-smuggler-cove-warehouse.png", build_smuggler_cove_warehouse, (112, 96)),
    ("pi-f18-bld-cartographer-compass-shop.png", build_cartographer_compass_shop, (96, 96)),
    ("pi-f18-bld-lagoon-voodoo-stilt-hut.png", build_lagoon_voodoo_stilt_hut, (96, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_f73.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f73_pi_bld_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F73, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F73)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
