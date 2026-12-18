#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V20) — Hunter-Gate Hero Buildings B.

Handcrafted 3/4 modern-fantasy RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
featuring true 3/4 rooftop decks & equipment/domes (35-39% height), rich
stone/brick/glass/armored facades, centered south entrances, 2-tone ground
contact shadows, material-specific `ramp[0]` soft contours, and strict Mode-1
(`방식 1`) pure Pixel-Art Pictogram Signboards at `signSlot` (ZERO Hangul/English
letters; all medical crosses strictly emerald/teal `green[4]`/`teal[4]`, NEVER red).

Generates 4 Hero Buildings -> `tiledata/hunter-gate/ogv2-f180/pieces/`:
  1. hg-f18-bld-black-market-den.png       (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  2. hg-f18-bld-gate-monitoring-center.png (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  3. hg-f18-bld-hunter-med-center.png      (7x7 = 112x112px, signSlot: dx=2, dy=4, w=3, h=1)
  4. hg-f18-bld-mercenary-pub-lounge.png   (7x6 = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v20.json"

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
    """Pixel-exact RGBA canvas locked to `hunter-gate.json` material ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


# ==============================================================================
# Shared Architectural & Material Helpers
# ==============================================================================
def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque contact shadow anchored beneath south plinth & side depth."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            edge_dist = min(x - x0, x1 - x, y1 - y)
            tone = 0 if (y <= y0 + 1 and edge_dist >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_side_depth_wall(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: str = "kuro"
) -> None:
    """Right-hand 3/4 receding east wall slice + cast shadow for solid volume."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x1 or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
            elif x == x0:
                cv.p(x, y, C(ramp, 2 if (y % 6 != 0) else 1))
            else:
                cv.p(x, y, C(ramp, 1))
    # Soft opaque ground shadow cast to the bottom-right
    for y in range(y0 + 4, min(cv.h - 1, y1 + 2)):
        cv.p_under(x1 + 1, y, C("asphalt", 1))
        if y > y0 + 8:
            cv.p_under(x1 + 2, y, C("pavement", 1))


def draw_brick_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "brick",
    mortar_ramp: str = "kuro",
    course_h: int = 4,
    brick_w: int = 8,
    base_idx: int = 2,
    seed: int = 17,
) -> None:
    """Running-bond brick masonry with top-left sunlight & ramp[0] contour."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (brick_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
                continue
            bx = (x - x0 + stagger) // brick_w
            rx = (x - x0 + stagger) % brick_w
            n = _hnoise(bx, cy, seed)
            sun = 1 if (x < mid_x + 6 and y < (y0 + y1) // 2 + 4) else 0
            shade = -1 if x > x1 - 10 else 0
            if ry == 0:
                cv.p(x, y, C(mortar_ramp, 1))
            elif rx == 0:
                cv.p(x, y, C(mortar_ramp, 2 if sun else 1))
            elif ry == 1 and rx > 1:
                cv.p(x, y, C(ramp, min(len(R[ramp]) - 1, base_idx + 1 + sun + shade)))
            else:
                jitter = 1 if (n % 5 == 0) else (-1 if n % 7 == 0 else 0)
                cv.p(
                    x,
                    y,
                    C(
                        ramp,
                        max(1, min(len(R[ramp]) - 1, base_idx + sun + shade + jitter)),
                    ),
                )


def draw_panel_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "concrete",
    alt_ramp: str = "steel",
    course_h: int = 6,
    panel_w: int = 14,
    base_idx: int = 3,
    seed: int = 31,
) -> None:
    """Modern architectural stone / armor / cladding wall with expansion seams."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (panel_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
                continue
            bx = (x - x0 + stagger) // panel_w
            rx = (x - x0 + stagger) % panel_w
            n = _hnoise(bx + x // 7, cy, seed)
            sun = 1 if (x < mid_x + 8 and y < (y0 + y1) // 2 + 6) else 0
            shade = -1 if x > x1 - 12 else 0
            if ry == 0:
                cv.p(x, y, C(ramp, max(1, base_idx - 2 + sun + shade)))
            elif rx == 0:
                cv.p(x, y, C(ramp, max(1, base_idx - 1 + shade)))
            elif ry == 1 and rx > 1:
                cv.p(x, y, C(ramp, min(len(R[ramp]) - 1, base_idx + 1 + sun + shade)))
            else:
                use_r = alt_ramp if (n % 4 == 0) else ramp
                jitter = 1 if (n % 9 == 0) else (-1 if n % 13 == 0 else 0)
                cv.p(
                    x,
                    y,
                    C(
                        use_r,
                        max(1, min(len(R[use_r]) - 1, base_idx + sun + shade + jitter)),
                    ),
                )


def draw_rooftop_hvac(
    cv: Canvas, x0: int, y0: int, w: int, h: int, body_ramp: str = "steel"
) -> None:
    """3/4 rooftop chiller/HVAC unit (top plane + south front grille/fan + SE shadow)."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    top_h = max(4, (h * 45) // 100)
    # Cast shadow onto roof slab
    cv.darken_rect(x0 + 2, y0 + 2, x1 + 2, y1 + 2, steps=2)
    # Outer contour
    cv.rect(x0, y0, x1, y1, C(body_ramp, 0))
    # 3/4 Top plane
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + top_h, C(body_ramp, 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(body_ramp, 6))
    cv.hline(x0 + 1, x1 - 1, y0 + top_h, C(body_ramp, 3))
    # Circular fan exhaust on top or front depending on size
    if w >= 12 and top_h >= 5:
        fx0, fx1 = x0 + 2, x0 + min(7, w // 2)
        cv.rect(fx0, y0 + 2, fx1, y0 + top_h - 1, C("kuro", 1))
        cv.p(fx0 + 1, y0 + 2, C("kuro", 4))
        cv.p(fx1 - 1, y0 + top_h - 1, C("kuro", 3))
    # Front face
    fy0 = y0 + top_h + 1
    cv.rect(x0 + 1, fy0, x1 - 1, y1 - 1, C(body_ramp, 3))
    cv.vline(x1 - 1, fy0, y1 - 1, C(body_ramp, 2))
    # Fan grille on left of front face + louver slots on right
    if w >= 11 and (y1 - fy0) >= 4:
        gx1 = x0 + min(6, w // 2)
        cv.rect(x0 + 2, fy0 + 1, gx1, y1 - 2, C("kuro", 0))
        cx = (x0 + 2 + gx1) // 2
        cy = (fy0 + 1 + y1 - 2) // 2
        cv.p(cx, cy, C(body_ramp, 5))
        cv.p(cx - 1, cy - 1, C(body_ramp, 4))
        cv.p(cx + 1, cy + 1, C(body_ramp, 4))
        cv.p(cx + 1, cy - 1, C(body_ramp, 3))
        cv.p(cx - 1, cy + 1, C(body_ramp, 3))
        for ly in range(fy0 + 1, y1 - 1, 2):
            cv.hline(gx1 + 2, x1 - 2, ly, C("kuro", 1))
        cv.p(x1 - 2, fy0 + 1, C("teal", 4))


# ==============================================================================
# 1. Shadow Black-Market Broker Den — `hg-f18-bld-black-market-den.png` (96x96)
# ==============================================================================
def build_black_market_den() -> Canvas:
    """6x6 tiles (96x96px): Shadowy dark-brick & gunmetal back-alley shopfront.
    - 3/4 Roof top plane: y=2..35 (34px / 92px = 37.0% height) with parapet,
      contraband skylight hatch, bulkhead, encrypted mana-scrambler dish & vents.
    - Mode-1 Pictogram at signSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63):
      Hooded-Mask + Dagger & Gold Coin Stacks (ZERO Hangul/English letters).
    """
    cv = Canvas(96, 96)

    # A. Ground Contact Shadow & Dark Alley Flagstone Plinth (y=89..95)
    draw_ground_shadow(cv, 4, 91, 93, 95)
    draw_ground_shadow(cv, 33, 92, 62, 95)
    draw_side_depth_wall(cv, 89, 7, 92, 91, ramp="kuro")

    # Stepped granite & gunmetal foundation plinth
    cv.rect(4, 89, 89, 92, C("kuro", 0))
    cv.hline(5, 88, 90, C("flagstone", 3))
    cv.hline(5, 88, 91, C("flagstone", 1))
    for jx in range(13, 86, 12):
        cv.p(jx, 90, C("kuro", 1))

    # B. Main Dark-Brick & Gunmetal Facade Body (y=36..89)
    draw_brick_masonry(
        cv,
        5,
        36,
        89,
        89,
        ramp="brick",
        mortar_ramp="kuro",
        course_h=4,
        brick_w=8,
        base_idx=2,
        seed=41,
    )

    # Vertical riveted gunmetal corner & bay pilasters
    for px0 in (5, 34, 59, 86):
        pw = 3
        cv.rect(px0, 36, px0 + pw - 1, 89, C("kuro", 0))
        cv.vline(px0 + 1, 37, 88, C("kuro", 3 if px0 < 70 else 2))
        if px0 in (5, 86):
            cv.vline(px0 + (2 if px0 == 5 else 0), 37, 88, C("kuro", 4 if px0 == 5 else 1))
        for ry in range(39, 88, 6):
            cv.p(px0 + 1, ry, C("cha", 5))

    # C. 3/4 Rooftop Parapet & Clandestine Smuggler Roof Deck (y=2..35, 37.0% height)
    # Outer parapet shell
    cv.rect(4, 4, 90, 35, C("kuro", 0))
    # Corner armored piers rising 2px higher
    for cx0, cx1 in ((3, 10), (84, 91)):
        cv.rect(cx0, 2, cx1, 6, C("kuro", 0))
        cv.hline(cx0 + 1, cx1 - 1, 3, C("kuro", 6))
        cv.hline(cx0 + 1, cx1 - 1, 4, C("kuro", 4))
        cv.hline(cx0 + 1, cx1 - 1, 5, C("kuro", 2))

    # North parapet top coping & inner brick/steel wall visible in 3/4 view (y=4..10)
    cv.hline(10, 84, 5, C("kuro", 5))
    cv.hline(10, 84, 6, C("kuro", 3))
    draw_brick_masonry(
        cv, 8, 7, 86, 11, ramp="brick", mortar_ramp="kuro", course_h=3, brick_w=7, base_idx=1, seed=9
    )
    # Left & right side parapet coping tops (x=5..7 and x=87..89)
    for y in range(6, 33):
        cv.p(5, y, C("kuro", 5))
        cv.p(6, y, C("kuro", 3))
        cv.p(7, y, C("kuro", 1))
        cv.p(87, y, C("kuro", 4))
        cv.p(88, y, C("kuro", 2))
        cv.p(89, y, C("kuro", 1))

    # Horizontal 3/4 tarred-slate & steel deck floor (x=8..86, y=11..31)
    for y in range(11, 32):
        for x in range(8, 87):
            n = _hnoise(x // 2, y // 2, 73)
            if x < 42:
                tone = 2 if (y % 4 == 0) else (3 if (n % 3 == 0) else 1)
                cv.p(x, y, C("tarmac", tone))
            else:
                tone = 2 if ((x + y) % 7 == 0) else (1 if n % 4 == 0 else 3)
                cv.p(x, y, C("asphalt", tone))
        if y % 5 == 0:
            cv.hline(8, 86, y, C("asphalt", 1))

    # 1) Barred Neon-Blue Contraband Vault Skylight on left deck (x=11..29, y=13..26)
    cv.darken_rect(12, 14, 31, 28, steps=2)
    cv.rect(11, 13, 29, 26, C("kuro", 0))
    cv.frame(12, 14, 28, 25, C("kuro", 4))
    cv.hline(12, 28, 14, C("kuro", 5))
    for y in range(15, 25):
        for x in range(13, 28):
            dist = abs(x - 20) + abs(y - 19)
            if dist <= 3:
                cv.p(x, y, C("glass", 6))
            elif dist <= 6:
                cv.p(x, y, C("blue", 5))
            elif (x + y) % 5 == 0:
                cv.p(x, y, C("glass", 4))
            else:
                cv.p(x, y, C("navy", 2 if y > 20 else 3))
    # Iron security bars across skylight
    for bx in (16, 20, 24):
        cv.vline(bx, 15, 24, C("kuro", 1))
        cv.vline(bx + 1, 15, 24, C("kuro", 4))

    # Smuggled crate & tarp bundle beside skylight (x=31..40, y=18..28)
    cv.darken_rect(32, 20, 42, 29, steps=2)
    cv.rect(31, 18, 40, 28, C("darkwood", 0))
    cv.rect(32, 19, 39, 22, C("cha", 5))
    cv.hline(32, 39, 19, C("cha", 6))
    cv.rect(32, 23, 39, 27, C("cha", 3))
    cv.line(32, 23, 39, 27, C("cha", 4))
    cv.p(35, 21, C("blue", 5))  # stenciled mana seal

    # 2) Armored Stairhead Bulkhead + Encrypted Mana-Scrambler Mast (x=43..64, y=2..28)
    cv.darken_rect(45, 11, 66, 30, steps=2)
    cv.rect(43, 9, 61, 27, C("kuro", 0))
    # Sloped 3/4 bulkhead roof
    cv.rect(44, 10, 60, 15, C("kuro", 4))
    cv.hline(44, 60, 10, C("kuro", 6))
    cv.hline(44, 60, 15, C("kuro", 2))
    # Bulkhead south face + heavy iron door
    cv.rect(44, 16, 60, 26, C("kuro", 2))
    cv.rect(48, 17, 55, 26, C("kuro", 0))
    cv.rect(49, 18, 54, 25, C("steel", 2))
    cv.rect(50, 19, 53, 21, C("blue", 4))
    cv.p(51, 20, C("glass", 6))
    cv.p(53, 23, C("cha", 5))

    # Scrambler dish & dark-mana antenna mast rising above bulkhead (x=54..68, y=2..16)
    cv.vline(61, 2, 15, C("kuro", 0))
    cv.vline(62, 3, 15, C("steel", 5))
    cv.p(61, 2, C("blue", 5))
    cv.p(62, 2, C("glass", 6))
    # Tilted black-market interceptor dish
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if dx * dx + dy * dy * 2 <= 16:
                tone = 5 if (dx + dy < 0) else (3 if dx + dy < 2 else 1)
                cv.p(61 + dx, 7 + dy, C("steel", tone))
    cv.frame(57, 4, 65, 10, C("kuro", 0))
    cv.p(60, 7, C("blue", 5))
    cv.p(61, 7, C("glass", 6))

    # 3) Twin Gunmetal Exhaust Chillers on right roof deck (x=68..84, y=12..29)
    draw_rooftop_hvac(cv, 68, 12, 16, 8, body_ramp="steel")
    draw_rooftop_hvac(cv, 68, 21, 16, 9, body_ramp="kuro")
    # Copper contraband distillery pipe linking bulkhead to chiller
    cv.hline(61, 68, 23, C("cha", 5))
    cv.hline(61, 68, 24, C("cha", 2))

    # South parapet wall & protruding riveted gunmetal cornice (y=31..35)
    cv.hline(6, 88, 31, C("kuro", 5))
    cv.hline(6, 88, 32, C("kuro", 2))
    for rx in range(10, 86, 6):
        cv.p(rx, 31, C("steel", 6))  # security spikes / coping joints
    cv.rect(3, 33, 91, 35, C("kuro", 0))
    cv.hline(4, 90, 34, C("steel", 5))
    cv.hline(4, 72, 34, C("steel", 6))
    cv.hline(4, 90, 35, C("kuro", 2))
    # Cast shadow directly beneath cornice
    cv.darken_rect(5, 36, 88, 37, steps=1)

    # D. 2nd-Story Security-Grated Broker Gallery Windows (y=37..46)
    for wx0, wx1, seed_w in ((10, 31, 1), (38, 56, 2), (63, 84, 3)):
        cv.rect(wx0 - 1, 37, wx1 + 1, 46, C("kuro", 0))
        cv.hline(wx0, wx1, 46, C("stone", 4))  # stone sill
        for y in range(38, 46):
            for x in range(wx0, wx1 + 1):
                cv.p(x, y, C("navy", 1 if y < 42 else 2))
        # Glowing contraband mana artifacts inside 2nd-floor vault
        mid_wx = (wx0 + wx1) // 2
        cv.rect(mid_wx - 2, 41, mid_wx + 2, 44, C("blue", 4))
        cv.rect(mid_wx - 1, 42, mid_wx + 1, 43, C("glass", 6))
        cv.hline(wx0 + 2, wx1 - 2, 44, C("cha", 4))
        # Diagonal glass sheen
        cv.line(wx0 + 1, 41, wx0 + 4, 38, C("glass", 4))
        # Heavy vertical iron security bars + horizontal crossbar
        cv.hline(wx0, wx1, 41, C("kuro", 2))
        for bx in range(wx0 + 3, wx1 - 1, 4):
            cv.vline(bx, 38, 45, C("kuro", 0))
            cv.vline(bx + 1, 38, 45, C("kuro", 4))

    # E. Mode-1 (`방식 1`) Pictogram Signboard Band at `signSlot`
    #    signSlot: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63 (ZERO letters!)
    cv.rect(4, 48, 90, 63, C("kuro", 0))
    cv.hline(5, 89, 49, C("steel", 5))
    cv.hline(5, 89, 62, C("kuro", 3))
    # Flanking side boss panels (x=6..14 and x=81..88)
    for sx0, sx1 in ((6, 14), (81, 88)):
        cv.rect(sx0, 50, sx1, 61, C("kuro", 1))
        cv.frame(sx0, 50, sx1, 61, C("cha", 4))
        mx = (sx0 + sx1) // 2
        cv.p(mx, 54, C("blue", 4))
        cv.hline(mx - 1, mx + 1, 55, C("blue", 5))
        cv.p(mx, 55, C("glass", 6))
        cv.p(mx, 56, C("blue", 4))

    # Central `signSlot` frame (x=16..79, y=48..63)
    cv.rect(16, 48, 79, 63, C("kuro", 0))
    cv.frame(16, 48, 79, 63, C("cha", 5))
    cv.hline(17, 78, 49, C("cha", 6))
    cv.hline(17, 78, 62, C("cha", 3))
    cv.rect(17, 50, 78, 61, C("navy", 0))
    # Subtle dark diamond grid texture inside sign background
    for y in range(50, 62):
        for x in range(17, 79):
            if (x + y) % 6 == 0:
                cv.p(x, y, C("ink", 1))
    # Brass corner rivets
    for rx, ry in ((18, 51), (77, 51), (18, 60), (77, 60)):
        cv.p(rx, ry, C("cha", 6))

    # Pictogram Part 1 (x=22..40, y=50..61): Shadowed Hooded-Mask Broker Emblem
    # Outer cowl silhouette
    hood_rows = [
        (29, 33, 50),
        (27, 35, 51),
        (25, 37, 52),
        (24, 38, 53),
        (23, 39, 54),
        (23, 39, 55),
        (23, 39, 56),
        (24, 38, 57),
        (24, 38, 58),
        (23, 39, 59),
        (22, 40, 60),
    ]
    for hx0, hx1, hy in hood_rows:
        cv.hline(hx0, hx1, hy, C("navy", 3 if hy < 56 else 2))
        cv.p(hx0, hy, C("navy", 5 if hy < 57 else 4))
        cv.p(hx1, hy, C("navy", 1))
    # Deep shadow cavity under hood + silver-gunmetal lower face mask
    cv.rect(26, 53, 36, 56, C("kuro", 0))
    cv.rect(27, 56, 35, 59, C("steel", 4))
    cv.hline(28, 34, 57, C("steel", 6))
    cv.vline(31, 56, 59, C("steel", 2))
    # Glowing neon-blue assassin/broker eyes under cowl
    cv.hline(27, 29, 54, C("blue", 5))
    cv.p(28, 54, C("glass", 6))
    cv.hline(33, 35, 54, C("blue", 5))
    cv.p(34, 54, C("glass", 6))

    # Subtle cyan separator dot at x=43, y=55
    cv.p(43, 55, C("blue", 4))
    cv.p(43, 56, C("blue", 3))

    # Pictogram Part 2 (x=46..61, y=50..61): Gleaming Ritual Dagger (angled NE->SW)
    # Blade tip at (59, 50) down to crossguard at (51, 58)
    for step in range(9):
        bx = 59 - step
        by = 50 + step
        cv.p(bx, by, C("white", 6))
        cv.p(bx + 1, by, C("steel", 5))
        if step >= 1:
            cv.p(bx, by + 1, C("blue", 4))  # glowing mana fuller
            cv.p(bx + 1, by + 1, C("steel", 3))
    # Brass crossguard & dark-wrapped grip + gold pommel
    cv.line(48, 56, 53, 61, C("cha", 6))
    cv.line(49, 56, 53, 60, C("orange", 5))
    cv.line(47, 60, 50, 57, C("wood", 3))
    cv.p(46, 61, C("cha", 7))
    cv.p(47, 61, C("orange", 4))

    # Pictogram Part 3 (x=62..75, y=51..60): Embossed Gold Coin & Coin Stack
    # Stacked gold coins on right (x=70..75, y=53..60)
    for cy in (53, 55, 57, 59):
        cv.hline(70, 75, cy, C("cha", 7))
        cv.hline(70, 75, cy + 1, C("orange", 4))
        cv.p(75, cy + 1, C("cha", 4))
    # Front large broker gold coin emblem (x=61..70, y=52..60)
    for y in range(52, 61):
        for x in range(61, 71):
            dx = x - 65.5
            dy = y - 56.0
            d2 = dx * dx + dy * dy
            if d2 <= 19.5:
                if d2 >= 12.5:
                    cv.p(x, y, C("cha", 7 if (dx + dy < 0) else 5))
                else:
                    cv.p(x, y, C("orange", 4 if (dx + dy < 1) else 3))
    # Cyan mana diamond stamped in center of gold coin
    cv.p(65, 55, C("glass", 6))
    cv.p(66, 55, C("blue", 5))
    cv.p(65, 56, C("blue", 5))
    cv.p(66, 56, C("blue", 4))

    # F. Ground Floor Shadowy Shopfront, Neon Relic Displays & Vault Door (y=64..91)
    # Shadow under fascia
    cv.darken_rect(5, 64, 88, 65, steps=1)

    # Left Contraband Relic Showcase Window (x=9..32, y=67..86)
    cv.rect(8, 66, 33, 87, C("kuro", 0))
    cv.frame(9, 67, 32, 86, C("kuro", 4))
    cv.hline(8, 33, 87, C("stone", 4))
    cv.rect(10, 68, 31, 85, C("navy", 0))
    # Top neon-blue display tube
    cv.hline(12, 29, 69, C("blue", 5))
    cv.hline(14, 27, 70, C("glass", 6))
    # Floating sapphire mana relic crystal on velvet pedestal
    cv.rect(16, 82, 25, 85, C("brick", 3))
    cv.hline(16, 25, 82, C("cha", 5))
    # Faceted glowing crystal
    for dy, hw in ((-4, 1), (-3, 2), (-2, 3), (-1, 3), (0, 2), (1, 1)):
        cy = 77 + dy
        cv.hline(20 - hw, 21 + hw, cy, C("blue", 5 if dy <= -1 else 4))
    cv.rect(20, 75, 21, 77, C("glass", 6))
    cv.p(20, 76, C("white", 6))
    # Half-drawn iron scissor security grate on left edge of window
    for gx in (10, 12):
        cv.vline(gx, 68, 85, C("kuro", 3))
    for gy in range(70, 85, 4):
        cv.line(10, gy, 13, gy + 2, C("kuro", 4))

    # Right Contraband Relic Showcase Window (x=63..85, y=67..86)
    cv.rect(62, 66, 86, 87, C("kuro", 0))
    cv.frame(63, 67, 85, 86, C("kuro", 4))
    cv.hline(62, 86, 87, C("stone", 4))
    cv.rect(64, 68, 84, 85, C("navy", 0))
    cv.hline(66, 82, 69, C("blue", 5))
    # Soul-lantern & gold ingot display pedestals
    cv.rect(66, 82, 72, 85, C("kuro", 3))
    cv.hline(66, 72, 82, C("cha", 5))
    cv.rect(68, 76, 70, 81, C("teal", 4))
    cv.p(69, 78, C("glass", 6))
    cv.frame(67, 75, 71, 81, C("cha", 5))
    # Gold ingot stack on right pedestal
    cv.rect(75, 82, 82, 85, C("kuro", 3))
    cv.hline(76, 81, 80, C("orange", 4))
    cv.hline(77, 80, 79, C("cha", 7))
    # Iron security bars on right edge
    for gx in (82, 84):
        cv.vline(gx, 68, 85, C("kuro", 3))

    # Centered Recessed South Security Vault Doorway (x=36..58, y=65..92)
    # Armored hood awning
    cv.rect(35, 65, 59, 69, C("kuro", 0))
    cv.hline(36, 58, 66, C("steel", 5))
    cv.hline(36, 58, 67, C("kuro", 3))
    cv.hline(37, 57, 68, C("blue", 4))  # recessed neon-blue strip under hood

    # Door frame & half-rolled corrugated steel shutter at top
    cv.rect(37, 69, 57, 91, C("kuro", 0))
    cv.frame(38, 70, 56, 90, C("steel", 3))
    for sy in range(70, 75):
        cv.hline(39, 55, sy, C("steel", 4 if sy % 2 == 0 else 2))
    # Heavy double gunmetal vault doors (x=39..55, y=75..90)
    cv.rect(39, 75, 46, 90, C("kuro", 2))
    cv.rect(48, 75, 55, 90, C("kuro", 2))
    cv.vline(47, 75, 90, C("kuro", 0))  # center seam
    # Peep-slot slider & glowing rune lock
    cv.rect(41, 78, 45, 80, C("cha", 5))
    cv.hline(42, 44, 79, C("blue", 5))
    cv.rect(49, 78, 53, 80, C("cha", 5))
    cv.hline(50, 52, 79, C("blue", 5))
    # Brass wheel/bolt handles & armored kickplates
    cv.rect(44, 83, 45, 85, C("cha", 6))
    cv.rect(49, 83, 50, 85, C("cha", 6))
    cv.hline(39, 46, 88, C("steel", 4))
    cv.hline(48, 55, 88, C("steel", 4))

    # South entrance stone steps
    cv.rect(35, 90, 59, 93, C("kuro", 0))
    cv.hline(36, 58, 91, C("stone", 5))
    cv.hline(36, 58, 92, C("stone", 3))

    # Alleyway smuggler steel drum prop at right corner (x=82..90, y=81..92)
    cv.rect(82, 81, 89, 91, C("kuro", 0))
    cv.hline(83, 88, 82, C("steel", 5))
    cv.rect(83, 83, 88, 90, C("navy", 2))
    cv.vline(84, 83, 90, C("navy", 4))
    cv.hline(83, 88, 85, C("cha", 5))
    cv.hline(83, 88, 88, C("cha", 4))
    cv.p(86, 86, C("blue", 5))

    return cv


# ==============================================================================
# 2. Gate Monitoring Control Center — `hg-f18-bld-gate-monitoring-center.png` (128x112)
# ==============================================================================
def build_gate_monitoring_center() -> Canvas:
    """8x7 tiles (128x112px): Armored modern bunker-office crowned by a rotating
    3/4 mana-radar dish & sensor array.
    - 3/4 Roof top plane: y=2..43 (42px / 108px = 38.9% height) with armored
      parapet, 3/4 parabolic mana-radar dish, sensor pylons & cupola dome.
    - Mode-1 Pictogram at signSlot (dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79):
      Parabolic Radar Dish + Signal Waves & Dimensional Portal Ring (ZERO text).
    """
    cv = Canvas(128, 112)

    # A. Ground Contact Shadow & Armored Concrete Bunker Plinth (y=104..111)
    draw_ground_shadow(cv, 5, 107, 124, 111)
    draw_ground_shadow(cv, 44, 108, 83, 111)
    draw_side_depth_wall(cv, 120, 12, 123, 107, ramp="concrete")

    cv.rect(5, 104, 120, 108, C("concrete", 0))
    cv.hline(6, 119, 105, C("concrete", 5))
    cv.hline(6, 119, 106, C("concrete", 3))
    cv.hline(6, 119, 107, C("concrete", 1))
    for jx in range(14, 116, 14):
        cv.vline(jx, 105, 106, C("concrete", 2))

    # B. Armored Reinforced Concrete & Titanium Facade (y=44..104)
    draw_panel_wall(
        cv,
        6,
        44,
        120,
        104,
        ramp="concrete",
        alt_ramp="ibushi",
        course_h=6,
        panel_w=14,
        base_idx=3,
        seed=53,
    )

    # Sloped bunker armor buttress piers (4 piers across facade)
    for px0 in (6, 41, 82, 116):
        pw = 4
        cv.rect(px0, 44, px0 + pw - 1, 104, C("kuro", 0))
        cv.vline(px0 + 1, 45, 103, C("ibushi", 5 if px0 < 90 else 4))
        cv.vline(px0 + 2, 45, 103, C("steel", 3 if px0 < 90 else 2))
        for by in range(49, 102, 10):
            cv.hline(px0 + 1, px0 + 2, by, C("kuro", 1))
            cv.p(px0 + 1, by + 1, C("blue", 4))

    # C. 3/4 Armored Bunker Roof Deck, Rotating Mana-Radar Dish & Sensor Array
    #    (y=2..43 = 42px / 108px = 38.9% height)
    cv.rect(6, 10, 120, 43, C("kuro", 0))
    # Corner armored bastions
    for bx0, bx1 in ((5, 14), (112, 121)):
        cv.rect(bx0, 8, bx1, 14, C("kuro", 0))
        cv.hline(bx0 + 1, bx1 - 1, 9, C("ibushi", 6))
        cv.hline(bx0 + 1, bx1 - 1, 10, C("concrete", 4))
        cv.hline(bx0 + 1, bx1 - 1, 11, C("concrete", 2))
        cv.p((bx0 + bx1) // 2, 10, C("blue", 5))

    # North parapet coping & inner wall (y=10..15)
    cv.hline(14, 112, 10, C("ibushi", 6))
    cv.hline(14, 112, 11, C("concrete", 4))
    cv.rect(10, 12, 116, 15, C("concrete", 2))
    cv.hline(10, 116, 15, C("kuro", 1))
    # Side parapet copings
    for y in range(12, 39):
        cv.p(7, y, C("ibushi", 5))
        cv.p(8, y, C("concrete", 3))
        cv.p(9, y, C("kuro", 1))
        cv.p(117, y, C("concrete", 4))
        cv.p(118, y, C("concrete", 2))
        cv.p(119, y, C("kuro", 1))

    # 3/4 Reinforced roof deck plates (x=10..116, y=16..38)
    for y in range(16, 39):
        for x in range(10, 117):
            gx = (x - 10) % 12
            gy = (y - 16) % 8
            if gx == 0 or gy == 0:
                cv.p(x, y, C("tarmac", 1))
            else:
                n = _hnoise(x // 3, y // 3, 29)
                cv.p(x, y, C("tarmac", 3 if (n % 3 == 0) else 2))
    # Glowing blue mana conduit trunk across roof deck feeding the central radar
    cv.hline(26, 94, 29, C("kuro", 0))
    cv.hline(26, 94, 30, C("blue", 4))
    cv.hline(26, 94, 31, C("kuro", 0))

    # 1) Left Roof Bay: 3-Mast Dimensional Sensor Array & Transformer (x=13..42, y=11..36)
    cv.darken_rect(14, 26, 31, 37, steps=2)
    cv.rect(13, 24, 29, 35, C("kuro", 0))
    cv.rect(14, 25, 28, 28, C("steel", 5))
    cv.hline(14, 28, 25, C("steel", 6))
    cv.rect(14, 29, 28, 34, C("steel", 3))
    for vx in (16, 20, 24):
        cv.vline(vx, 30, 33, C("blue", 4))
        cv.p(vx, 30, C("glass", 6))

    # Sensor masts rising at x=18, 27, 36
    for mx, top_y in ((18, 12), (27, 9), (36, 13)):
        cv.vline(mx, top_y, 26 if mx < 30 else 34, C("kuro", 0))
        cv.vline(mx + 1, top_y + 1, 26 if mx < 30 else 34, C("steel", 5))
        # Horizontal mana-wave crossbars / rings
        for ry in (top_y + 3, top_y + 7):
            cv.hline(mx - 3, mx + 4, ry, C("steel", 4))
            cv.p(mx - 3, ry, C("blue", 5))
            cv.p(mx + 4, ry, C("blue", 5))
        cv.rect(mx - 1, top_y - 1, mx + 2, top_y + 1, C("blue", 5))
        cv.p(mx, top_y, C("white", 6))
    # Base pedestal for 3rd mast
    cv.rect(33, 31, 40, 35, C("kuro", 0))
    cv.rect(34, 32, 39, 34, C("steel", 4))

    # 2) Center Crown: Rotating 3/4 Parabolic Mana-Radar Dish & Turret (x=44..82, y=2..37)
    cv.darken_rect(47, 25, 84, 38, steps=2)
    # Octagonal armored turret ring on roof deck (x=47..79, y=23..36)
    for y in range(23, 37):
        inset = max(0, 26 - y) + max(0, y - 34)
        x_a, x_b = 47 + inset * 2, 79 - inset * 2
        cv.hline(x_a, x_b, y, C("kuro", 0))
        if 24 <= y <= 28:
            cv.hline(x_a + 1, x_b - 1, y, C("ibushi", 6 if y == 24 else 4))
        elif y == 29:
            cv.hline(x_a + 1, x_b - 1, y, C("blue", 5))  # glowing azimuth ring
        elif 30 <= y <= 35:
            cv.hline(x_a + 1, x_b - 1, y, C("steel", 3 if y < 33 else 2))
    # Heavy gimbal yoke arms supporting the radar dish
    cv.rect(57, 18, 69, 26, C("kuro", 0))
    cv.rect(58, 19, 68, 25, C("steel", 4))

    # Large 3/4 Parabolic Mana-Radar Dish tilted NW (center=(62, 13), rx=16, ry=10)
    dish_cx, dish_cy = 62.0, 13.0
    for y in range(2, 25):
        for x in range(44, 81):
            # Slightly rotated elliptical dish coordinates for dynamic 3/4 radar tilt
            ux = (x - dish_cx) * 0.94 + (y - dish_cy) * 0.34
            uy = -(x - dish_cx) * 0.28 + (y - dish_cy) * 1.15
            r2 = (ux / 15.5) ** 2 + (uy / 10.2) ** 2
            if r2 <= 1.0:
                if r2 >= 0.84:
                    # Outer armored titanium rim
                    cv.p(x, y, C("kuro", 0) if r2 >= 0.93 else C("ibushi", 7 if ux + uy < 0 else 4))
                else:
                    # Concave parabolic interior with concentric mana-grid rings
                    ring = int(math.sqrt(r2) * 7.5)
                    shade = 6 if (ux + uy < -3) else (5 if (ux + uy < 3) else 3)
                    if ring in (2, 5):
                        cv.p(x, y, C("blue", 5 if ux < 2 else 4))
                    elif abs(ux) < 0.8 or abs(uy) < 0.8:
                        cv.p(x, y, C("steel", 4))  # radial dish ribs
                    else:
                        cv.p(x, y, C("ibushi", shade))

    # Focal Mana-Core Receiver & Tripod Feed-Horn Struts (projecting to (57, 8))
    fx, fy = 57, 8
    cv.line(49, 13, fx, fy, C("steel", 6))
    cv.line(66, 4, fx, fy, C("steel", 6))
    cv.line(73, 18, fx, fy, C("steel", 4))
    # Blazing sapphire-cyan focal sensor crystal
    cv.rect(fx - 2, fy - 2, fx + 2, fy + 2, C("navy", 1))
    cv.rect(fx - 1, fy - 1, fx + 1, fy + 1, C("blue", 5))
    cv.p(fx, fy, C("white", 6))
    cv.p(fx - 1, fy, C("glass", 6))
    cv.p(fx, fy - 1, C("glass", 6))

    # 3) Right Roof Bay: Observation Cupola Dome & Dual HVAC Chillers (x=84..115, y=13..36)
    cv.darken_rect(85, 16, 101, 31, steps=2)
    # Armored glass sensor cupola dome (x=84..99, y=14..29)
    for y in range(14, 30):
        for x in range(84, 100):
            dx = (x - 91.5) / 7.5
            dy = (y - 22.0) / 7.5
            d2 = dx * dx + dy * dy
            if y >= 25 and abs(x - 91.5) <= 7.5:
                cv.p(x, y, C("kuro", 0) if (x in (84, 99) or y == 29) else C("steel", 3))
            elif d2 <= 1.0:
                if d2 >= 0.80:
                    cv.p(x, y, C("kuro", 0))
                elif dx + dy < -0.35:
                    cv.p(x, y, C("glass", 6))
                elif dx + dy < 0.25:
                    cv.p(x, y, C("blue", 4))
                else:
                    cv.p(x, y, C("navy", 2))
    draw_rooftop_hvac(cv, 101, 15, 14, 9, body_ramp="steel")
    draw_rooftop_hvac(cv, 101, 26, 14, 9, body_ramp="steel")

    # South parapet coping & overhanging armored bunker cornice (y=39..43)
    cv.hline(8, 118, 39, C("ibushi", 6))
    cv.hline(8, 118, 40, C("blue", 4))  # continuous mana perimeter strip
    cv.rect(4, 41, 122, 43, C("kuro", 0))
    cv.hline(5, 121, 42, C("ibushi", 6))
    cv.hline(5, 121, 43, C("concrete", 2))
    cv.darken_rect(6, 44, 119, 45, steps=1)

    # D. Upper Command Deck Ribbon Windows (y=47..61)
    # Left & Right Telemetry Windows (x=12..38 and x=88..113)
    for wx0, wx1 in ((12, 38), (88, 113)):
        cv.rect(wx0 - 1, 47, wx1 + 1, 61, C("kuro", 0))
        cv.frame(wx0, 48, wx1, 60, C("steel", 4))
        cv.hline(wx0 - 1, wx1 + 1, 61, C("concrete", 5))
        cv.rect(wx0 + 1, 49, wx1 - 1, 59, C("glass", 0))
        # Multi-monitor server racks & wave graphs inside
        for sx in range(wx0 + 3, wx1 - 4, 7):
            cv.rect(sx, 51, sx + 4, 57, C("navy", 2))
            cv.hline(sx + 1, sx + 3, 52, C("blue", 5))
            cv.hline(sx + 1, sx + 3, 54, C("teal", 4))
            cv.p(sx + 1, 56, C("orange", 4))
        cv.hline(wx0 + 2, wx1 - 2, 58, C("steel", 3))
        cv.vline((wx0 + wx1) // 2, 48, 60, C("steel", 3))
        cv.line(wx0 + 2, 53, wx0 + 6, 49, C("glass", 5))

    # Center Panoramic Gate-Command Bridge Window (x=47..79, y=47..61)
    cv.rect(46, 47, 80, 61, C("kuro", 0))
    cv.frame(47, 48, 79, 60, C("steel", 5))
    cv.hline(46, 80, 61, C("concrete", 5))
    cv.rect(48, 49, 78, 59, C("glass", 0))
    # Big holographic Gate Rift tactical screen inside command center
    cv.rect(53, 50, 73, 57, C("navy", 1))
    cv.frame(53, 50, 73, 57, C("blue", 3))
    # Glowing circular rift radar on tactical wall
    for a_dx, a_dy in ((-3, 0), (3, 0), (0, -2), (0, 2), (-2, -1), (2, -1), (-2, 1), (2, 1)):
        cv.p(63 + a_dx, 53 + a_dy, C("blue", 5))
    cv.p(63, 53, C("white", 6))
    cv.hline(55, 58, 52, C("teal", 4))
    cv.hline(68, 71, 55, C("orange", 4))
    # Operator desk console & window mullions
    cv.hline(50, 76, 58, C("ibushi", 4))
    cv.vline(57, 48, 60, C("steel", 3))
    cv.vline(69, 48, 60, C("steel", 3))

    # E. Mode-1 (`방식 1`) Pictogram Signboard Band at `signSlot`
    #    signSlot: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79 (ZERO letters!)
    cv.rect(5, 64, 121, 79, C("kuro", 0))
    cv.hline(6, 120, 65, C("ibushi", 6))
    cv.hline(6, 120, 78, C("steel", 2))

    # Flanking telemetry gauge bays (x=8..29 and x=98..118)
    for fx0, fx1 in ((8, 29), (98, 118)):
        cv.rect(fx0, 67, fx1, 76, C("navy", 0))
        cv.frame(fx0, 67, fx1, 76, C("steel", 4))
        # Pure graphic signal level bars (no letters/digits)
        for bi, bx in enumerate(range(fx0 + 3, fx1 - 3, 3)):
            bh = 2 + (bi % 4)
            col = C("teal", 4) if bi < 4 else C("blue", 5)
            cv.rect(bx, 74 - bh, bx + 1, 74, col)

    # Central `signSlot` frame (x=32..95, y=64..79)
    cv.rect(32, 64, 95, 79, C("kuro", 0))
    cv.frame(32, 64, 95, 79, C("ibushi", 6))
    cv.hline(33, 94, 65, C("white", 5))
    cv.hline(33, 94, 78, C("steel", 3))
    cv.rect(33, 66, 94, 77, C("navy", 0))
    for y in range(66, 78):
        for x in range(33, 95):
            if (x % 8 == 0) or (y == 72):
                cv.p(x, y, C("ink", 1))

    # Pictogram Part 1 (x=37..61, y=67..77): Parabolic Radar Dish + Signal Arcs
    # Angled tripod base (x=39..45, y=74..77)
    cv.line(42, 73, 39, 76, C("steel", 4))
    cv.line(42, 73, 45, 76, C("steel", 5))
    cv.hline(38, 46, 76, C("ibushi", 5))
    # Curved dish reflector facing upper-right toward the portal emblem
    dish_pts = [
        (39, 69), (39, 70), (39, 71), (40, 72), (41, 73),
        (42, 74), (43, 74), (44, 74), (40, 68), (41, 68),
    ]
    for dx_p, dy_p in dish_pts:
        cv.p(dx_p, dy_p, C("white", 6))
        cv.p(dx_p - 1, dy_p + 1, C("steel", 4))
    # Feed horn needle pointing NE to (46, 69)
    cv.line(41, 72, 46, 69, C("ibushi", 6))
    cv.p(46, 69, C("white", 6))
    # 3 Concentric cyan/sapphire radar wave arcs propagating right (x=49..60)
    for arc_x, half_h, col in (
        (50, 2, C("glass", 6)),
        (54, 3, C("blue", 5)),
        (58, 4, C("blue", 4)),
    ):
        for ay in range(71 - half_h, 72 + half_h):
            off = 1 if abs(ay - 71) == half_h else 0
            cv.p(arc_x - off, ay, col)

    # Pictogram Part 2 (x=66..89, y=66..77): Dimensional Gate Portal Ring Emblem
    pcx, pcy = 77.5, 71.5
    for y in range(66, 78):
        for x in range(66, 90):
            dx = (x - pcx) / 9.5
            dy = (y - pcy) / 5.5
            r2 = dx * dx + dy * dy
            if 0.62 <= r2 <= 1.05:
                # Glowing outer dimensional gate ring
                cv.p(x, y, C("glass", 6) if ((x + y) % 4 == 0) else C("blue", 5))
            elif 0.25 <= r2 < 0.62:
                # Swirling inner indigo-cyan event horizon
                swirl = ((x - 77) * (y - 71)) >= 0
                cv.p(x, y, C("navy", 4 if swirl else 2))
            elif r2 < 0.25:
                # Bright rift singularity core
                cv.p(x, y, C("white", 6) if r2 < 0.08 else C("glass", 6))
    # 4 Cardinal rune nodes on the portal ring
    for nx, ny in ((77, 66), (78, 77), (67, 71), (88, 72)):
        cv.p(nx, ny, C("white", 6))

    # F. Ground Floor Security Windows & Armored South Blast-Portal (y=80..107)
    cv.darken_rect(6, 80, 119, 81, steps=1)

    # Left & Right Ground-Floor Containment/Security Windows (x=13..38, x=88..113, y=83..101)
    for wx0, wx1, side in ((13, 38, 0), (88, 113, 1)):
        cv.rect(wx0 - 1, 83, wx1 + 1, 101, C("kuro", 0))
        cv.frame(wx0, 84, wx1, 100, C("steel", 4))
        cv.hline(wx0 - 1, wx1 + 1, 101, C("concrete", 5))
        cv.rect(wx0 + 1, 85, wx1 - 1, 99, C("glass", 0))
        if side == 0:
            # Dimensional core containment cylinders
            for cx0 in (wx0 + 4, wx0 + 14):
                cv.rect(cx0, 87, cx0 + 6, 98, C("steel", 4))
                cv.rect(cx0 + 1, 89, cx0 + 5, 96, C("blue", 4))
                cv.vline(cx0 + 2, 89, 96, C("glass", 6))
        else:
            # Gate alert threat-rank matrix board & security desk
            cv.rect(wx0 + 4, 87, wx1 - 4, 94, C("navy", 1))
            cv.hline(wx0 + 6, wx1 - 6, 89, C("teal", 4))
            cv.hline(wx0 + 6, wx1 - 9, 91, C("blue", 5))
            cv.hline(wx0 + 6, wx0 + 11, 93, C("orange", 4))
            cv.rect(wx0 + 3, 96, wx1 - 3, 98, C("steel", 3))
        cv.line(wx0 + 2, 90, wx0 + 6, 86, C("glass", 5))

    # Centered Armored South Security Entrance (x=45..81, y=80..108)
    # Cantilevered bunker blast canopy
    cv.rect(44, 80, 82, 85, C("kuro", 0))
    cv.hline(45, 81, 81, C("ibushi", 6))
    cv.hline(45, 81, 82, C("concrete", 4))
    cv.hline(46, 80, 83, C("blue", 5))  # security scanner beam strip
    cv.hline(45, 81, 84, C("kuro", 2))

    # Heavy steel portal surround & sliding armored glass airlock doors
    cv.rect(47, 85, 79, 105, C("kuro", 0))
    cv.frame(48, 86, 78, 104, C("ibushi", 5))
    cv.vline(51, 86, 104, C("steel", 3))
    cv.vline(75, 86, 104, C("steel", 3))
    # Left & right sliding airlock doors (x=52..62 and x=64..74)
    for dx0, dx1 in ((52, 62), (64, 74)):
        cv.rect(dx0, 87, dx1, 104, C("steel", 3))
        cv.rect(dx0 + 1, 88, dx1 - 1, 98, C("glass", 2))
        cv.line(dx0 + 2, 93, dx0 + 6, 89, C("glass", 5))
        cv.hline(dx0 + 1, dx1 - 1, 94, C("blue", 5))
        cv.rect(dx0 + 1, 100, dx1 - 1, 103, C("kuro", 2))
    cv.vline(63, 87, 104, C("kuro", 0))

    # Entrance security bollards & wide concrete steps
    for bx in (45, 81):
        cv.rect(bx, 99, bx + 2, 106, C("kuro", 0))
        cv.vline(bx + 1, 100, 105, C("steel", 4))
        cv.p(bx + 1, 101, C("orange", 4))
    cv.rect(44, 105, 82, 108, C("concrete", 0))
    cv.hline(45, 81, 106, C("concrete", 6))
    cv.hline(45, 81, 107, C("concrete", 4))

    return cv


# ==============================================================================
# 3. Hunter Awakening & Trauma Med Center — `hg-f18-bld-hunter-med-center.png` (112x112)
# ==============================================================================
def build_hunter_med_center() -> Canvas:
    """7x7 tiles (112x112px): Gleaming white-and-teal trauma center.
    - STRICT RULE: Every medical cross (rooftop helipad, tanks, windows, signSlot)
      is strictly EMERALD/TEAL (`green[3..5]` / `teal[3..5]`), ZERO red pixels!
    - 3/4 Roof top plane: y=3..43 (41px / 108px = 38.0% height) with ambulance
      helipad emerald cross, sterile stairhead & twin cryo-mana elixir tanks.
    - Mode-1 Pictogram at signSlot (dx=2, dy=4, w=3, h=1 -> x=32..79, y=64..79):
      Emerald Green Cross + Mana ECG Pulse Waveform (ZERO Hangul/English letters).
    """
    cv = Canvas(112, 112)

    # A. Ground Contact Shadow & Sterile White Granite Plinth (y=105..111)
    draw_ground_shadow(cv, 5, 107, 108, 111)
    draw_ground_shadow(cv, 37, 108, 75, 111)
    draw_side_depth_wall(cv, 104, 10, 107, 107, ramp="coolwhite")

    cv.rect(5, 104, 104, 108, C("coolwhite", 0))
    cv.hline(6, 103, 105, C("white", 6))
    cv.hline(6, 103, 106, C("coolwhite", 4))
    cv.hline(6, 103, 107, C("coolwhite", 2))

    # B. Gleaming White & Teal Architectural Cladding (y=44..104)
    draw_panel_wall(
        cv,
        6,
        44,
        104,
        104,
        ramp="white",
        alt_ramp="coolwhite",
        course_h=6,
        panel_w=14,
        base_idx=5,
        seed=67,
    )

    # Vertical emerald-teal architectural accent fins on left & right bays
    for fx0 in (8, 99):
        cv.rect(fx0, 44, fx0 + 3, 104, C("teal", 0))
        cv.vline(fx0 + 1, 45, 103, C("teal", 4))
        cv.vline(fx0 + 2, 45, 103, C("green", 3))
        for ly in range(47, 103, 4):
            cv.p(fx0 + 1, ly, C("teal", 5))

    # C. 3/4 Rooftop Parapet, Ambulance Helipad Cross & Cryo-Mana Tanks
    #    (y=3..43 = 41px / 108px = 38.0% height)
    cv.rect(6, 7, 104, 43, C("coolwhite", 0))
    # Corner parapet caps
    for cx0, cx1 in ((5, 12), (98, 105)):
        cv.rect(cx0, 6, cx1, 10, C("coolwhite", 0))
        cv.hline(cx0 + 1, cx1 - 1, 7, C("white", 6))
        cv.hline(cx0 + 1, cx1 - 1, 8, C("teal", 4))
        cv.hline(cx0 + 1, cx1 - 1, 9, C("coolwhite", 3))

    # North parapet top & inner wall (y=7..12)
    cv.hline(12, 98, 7, C("white", 6))
    cv.hline(12, 98, 8, C("teal", 4))
    cv.rect(9, 9, 101, 12, C("coolwhite", 3))
    cv.hline(9, 101, 12, C("coolwhite", 1))
    # Left & right parapet rims
    for y in range(10, 40):
        cv.p(7, y, C("white", 6))
        cv.p(8, y, C("coolwhite", 4))
        cv.p(102, y, C("white", 5))
        cv.p(103, y, C("coolwhite", 3))

    # Clean rooftop slab surface (x=9..101, y=13..39)
    for y in range(13, 40):
        for x in range(9, 102):
            if (x - 9) % 10 == 0 or (y - 13) % 7 == 0:
                cv.p(x, y, C("pavement", 3))
            else:
                cv.p(x, y, C("pavement", 5 if ((x + y) % 5 == 0) else 4))

    # 1) Rooftop Trauma Helipad Deck with EMERALD-TEAL Medical Cross (x=13..63, y=13..38)
    hcx, hcy = 38.0, 25.5
    for y in range(13, 39):
        for x in range(13, 64):
            dx = (x - hcx) / 22.0
            dy = (y - hcy) / 11.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.84:
                    cv.p(x, y, C("white", 6) if ((x + y) % 3 != 0) else C("teal", 4))
                elif r2 >= 0.72:
                    cv.p(x, y, C("teal", 3))
                else:
                    cv.p(x, y, C("tarmac", 2 if ((x + y) % 4 == 0) else 1))
    # Helipad perimeter emerald landing beacons
    for bx, by in ((16, 25), (60, 25), (38, 14), (38, 37), (22, 17), (54, 17), (22, 34), (54, 34)):
        cv.p(bx, by, C("green", 5))
    # Bold 3/4 Emerald-Green Medical Cross at center of helipad (ZERO letters, ZERO red!)
    # White outline + emerald/teal cross body
    cv.rect(35, 19, 41, 32, C("white", 6))
    cv.rect(30, 23, 46, 28, C("white", 6))
    cv.rect(36, 20, 40, 31, C("green", 4))
    cv.rect(31, 24, 45, 27, C("green", 4))
    cv.hline(36, 40, 20, C("green", 5))
    cv.hline(31, 45, 24, C("green", 5))
    cv.rect(37, 25, 39, 26, C("teal", 5))

    # 2) Sterile Elevator Stairhead + Twin Cryo-Mana Elixir Tanks (x=66..100, y=3..37)
    cv.darken_rect(67, 8, 82, 26, steps=2)
    cv.rect(66, 4, 80, 24, C("coolwhite", 0))
    cv.rect(67, 5, 79, 9, C("white", 6))
    cv.hline(67, 79, 8, C("teal", 4))
    cv.rect(67, 10, 79, 23, C("coolwhite", 4))
    cv.rect(71, 13, 76, 23, C("coolwhite", 0))
    cv.rect(72, 14, 75, 22, C("teal", 2))
    cv.rect(73, 15, 74, 17, C("glass", 5))

    # Laminar-flow clean air unit in front of stairhead
    draw_rooftop_hvac(cv, 67, 27, 14, 9, body_ramp="coolwhite")

    # Twin cylindrical Cryo-Mana Oxygen/Elixir Tanks (x=83..99, y=5..35)
    cv.darken_rect(84, 10, 101, 36, steps=2)
    for tx0 in (83, 92):
        cv.rect(tx0, 6, tx0 + 7, 34, C("coolwhite", 0))
        # Domed teal cap
        cv.hline(tx0 + 2, tx0 + 5, 5, C("teal", 0))
        cv.hline(tx0 + 1, tx0 + 6, 6, C("teal", 5))
        cv.hline(tx0 + 1, tx0 + 6, 7, C("green", 4))
        # Gleaming white cylinder body with highlight & emerald band
        for y in range(8, 33):
            cv.p(tx0 + 1, y, C("coolwhite", 4))
            cv.p(tx0 + 2, y, C("white", 6))
            cv.p(tx0 + 3, y, C("white", 6))
            cv.p(tx0 + 4, y, C("white", 5))
            cv.p(tx0 + 5, y, C("coolwhite", 4))
            cv.p(tx0 + 6, y, C("coolwhite", 2))
        cv.hline(tx0 + 1, tx0 + 6, 15, C("teal", 4))
        cv.hline(tx0 + 1, tx0 + 6, 16, C("green", 4))
        # Tiny 3x3 emerald medical cross on tank
        cv.p(tx0 + 3, 21, C("green", 4))
        cv.hline(tx0 + 2, tx0 + 4, 22, C("green", 4))
        cv.p(tx0 + 3, 23, C("green", 4))
        cv.hline(tx0 + 1, tx0 + 6, 33, C("steel", 3))
    # Manifold pipe connecting twin tanks
    cv.hline(80, 93, 12, C("teal", 4))
    cv.hline(80, 93, 13, C("steel", 3))

    # Overhanging gleaming white + emerald-teal cornice (y=40..43)
    cv.rect(4, 40, 106, 43, C("coolwhite", 0))
    cv.hline(5, 105, 41, C("white", 6))
    cv.hline(5, 105, 42, C("teal", 4))
    cv.hline(5, 80, 42, C("green", 4))
    cv.darken_rect(6, 44, 103, 45, steps=1)

    # D. Upper Trauma ICU & Mana-Scanner Ward Windows (y=47..61)
    for wi, (wx0, wx1) in enumerate(((15, 38), (44, 67), (73, 95))):
        cv.rect(wx0 - 1, 47, wx1 + 1, 61, C("coolwhite", 0))
        cv.frame(wx0, 48, wx1, 60, C("white", 6))
        cv.hline(wx0 - 1, wx1 + 1, 61, C("teal", 4))
        cv.rect(wx0 + 1, 49, wx1 - 1, 59, C("glass", 2))
        cv.rect(wx0 + 1, 49, wx1 - 1, 53, C("glass", 1))
        if wi in (0, 2):
            # ICU Bed + Vitals Monitor with EMERALD ECG wave
            cv.rect(wx0 + 3, 56, wx0 + 11, 59, C("white", 6))
            cv.rect(wx0 + 6, 56, wx0 + 11, 58, C("teal", 4))
            # Vitals monitor screen
            cv.rect(wx1 - 9, 51, wx1 - 3, 55, C("kuro", 0))
            cv.p(wx1 - 8, 53, C("green", 4))
            cv.p(wx1 - 7, 52, C("green", 5))
            cv.p(wx1 - 6, 54, C("green", 4))
            cv.p(wx1 - 5, 52, C("green", 5))
            cv.p(wx1 - 4, 53, C("teal", 5))
        else:
            # Circular Mana-MRI Awakening Ring Scanner
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    d2 = dx * dx + dy * dy
                    if 9 <= d2 <= 18:
                        cv.p(55 + dx, 54 + dy, C("white", 6 if dx + dy < 0 else 4))
                    elif 4 <= d2 < 9:
                        cv.p(55 + dx, 54 + dy, C("teal", 5))
            cv.hline(49, 62, 58, C("white", 5))
            cv.p(55, 54, C("green", 5))
        cv.vline((wx0 + wx1) // 2, 48, 60, C("coolwhite", 5))
        cv.line(wx0 + 2, 53, wx0 + 6, 49, C("glass", 6))

    # E. Mode-1 (`방식 1`) Pictogram Signboard Band at `signSlot`
    #    signSlot: dx=2, dy=4, w=3, h=1 -> x=32..79, y=64..79 (ZERO letters, ZERO red!)
    cv.rect(5, 64, 105, 79, C("teal", 0))
    cv.hline(6, 104, 65, C("teal", 5))
    cv.hline(6, 104, 78, C("teal", 2))

    # Flanking emerald bio-capsule side panels (x=8..29 and x=82..102)
    for sx0, sx1 in ((8, 29), (82, 102)):
        cv.rect(sx0, 67, sx1, 76, C("ink", 0))
        cv.frame(sx0, 67, sx1, 76, C("teal", 4))
        mx = (sx0 + sx1) // 2
        # Horizontal glowing healing capsule icon
        cv.rect(mx - 5, 70, mx + 5, 73, C("teal", 4))
        cv.rect(mx - 5, 70, mx - 1, 73, C("white", 6))
        cv.rect(mx, 70, mx + 5, 73, C("green", 4))
        cv.hline(mx - 4, mx + 4, 70, C("teal", 5))

    # Central `signSlot` frame (x=32..79, y=64..79)
    cv.rect(32, 64, 79, 79, C("teal", 0))
    cv.frame(32, 64, 79, 79, C("white", 6))
    cv.frame(33, 65, 78, 78, C("teal", 4))
    cv.rect(34, 66, 77, 77, C("ink", 0))
    for y in range(66, 78):
        for x in range(34, 78):
            if (x % 6 == 0) or (y == 72):
                cv.p(x, y, C("teal", 0))

    # Pictogram Part 1 (x=37..49, y=67..76): Gleaming Beveled EMERALD Medical Cross
    # Vertical bar (x=41..45, y=67..76) + Horizontal bar (x=38..48, y=70..73)
    cv.rect(41, 67, 45, 76, C("green", 3))
    cv.rect(38, 70, 48, 73, C("green", 3))
    cv.rect(42, 68, 44, 75, C("green", 4))
    cv.rect(39, 71, 47, 72, C("green", 4))
    # Top-left bright emerald highlights + crisp white/mint center core
    cv.hline(41, 44, 67, C("green", 5))
    cv.hline(38, 41, 70, C("green", 5))
    cv.hline(45, 48, 70, C("green", 5))
    cv.vline(38, 70, 72, C("green", 5))
    cv.rect(42, 71, 44, 72, C("teal", 5))
    cv.p(43, 71, C("white", 6))

    # Pictogram Part 2 (x=51..75, y=67..76): Glowing Mana ECG Pulse Waveform + Sparkle
    pulse_pts = [
        (51, 72),
        (54, 72),
        (56, 70),
        (58, 75),
        (61, 67),  # tall main life-pulse spike
        (64, 76),
        (66, 71),
        (68, 73),
        (71, 69),  # secondary mana resonance peak
        (73, 72),
        (75, 72),
    ]
    for i in range(len(pulse_pts) - 1):
        x_a, y_a = pulse_pts[i]
        x_b, y_b = pulse_pts[i + 1]
        # Subtle teal glow 1px below line
        cv.line(x_a, min(76, y_a + 1), x_b, min(76, y_b + 1), C("teal", 2))
        cv.line(x_a, y_a, x_b, y_b, C("green", 5 if i in (3, 4, 7) else 4))
    # Bright white/cyan mana sparkle at primary spike crest & endpoint
    cv.p(61, 67, C("white", 6))
    cv.p(61, 68, C("teal", 5))
    cv.p(71, 69, C("white", 6))
    cv.p(75, 72, C("teal", 5))

    # F. Ground Floor Glowing Healing-Pod Wards & South Trauma Entrance (y=80..107)
    cv.darken_rect(6, 80, 103, 81, steps=1)

    # Helper to draw a vertical glowing cylindrical bio-mana healing pod
    def draw_healing_pod(px0: int, py0: int, py1: int) -> None:
        cv.rect(px0, py0, px0 + 6, py1, C("coolwhite", 0))
        cv.hline(px0 + 1, px0 + 5, py0 + 1, C("white", 6))
        cv.hline(px0 + 1, px0 + 5, py1 - 1, C("white", 6))
        for y in range(py0 + 2, py1 - 1):
            cv.p(px0 + 1, y, C("teal", 3))
            cv.p(px0 + 2, y, C("green", 4))
            cv.p(px0 + 3, y, C("teal", 5))
            cv.p(px0 + 4, y, C("green", 4))
            cv.p(px0 + 5, y, C("teal", 2))
        # Rising healing mana bubbles
        cv.p(px0 + 3, py0 + 4, C("white", 6))
        cv.p(px0 + 2, py0 + 7, C("green", 5))
        cv.p(px0 + 4, py0 + 9, C("white", 6))

    # Left Ground Showcase: Twin Glowing Mana-Healing Pods (x=14..35, y=83..102)
    cv.rect(13, 82, 36, 102, C("coolwhite", 0))
    cv.frame(14, 83, 35, 101, C("white", 6))
    cv.rect(15, 84, 34, 100, C("glass", 0))
    draw_healing_pod(17, 85, 99)
    draw_healing_pod(26, 85, 99)

    # Right Ground Showcase: Reception Desk + Single Healing Pod (x=76..97, y=83..102)
    cv.rect(75, 82, 98, 102, C("coolwhite", 0))
    cv.frame(76, 83, 97, 101, C("white", 6))
    cv.rect(77, 84, 96, 100, C("glass", 1))
    # Triage counter + emerald wall cross on left half
    cv.rect(78, 94, 86, 99, C("white", 6))
    cv.hline(78, 86, 96, C("teal", 4))
    cv.p(82, 87, C("green", 5))
    cv.hline(81, 83, 88, C("green", 5))
    cv.p(82, 89, C("green", 5))
    draw_healing_pod(88, 85, 99)

    # Centered South Trauma Emergency Double Doors (x=39..72, y=80..108)
    # Illuminated Teal-and-White Ambulance Canopy
    cv.rect(38, 80, 73, 85, C("teal", 0))
    cv.hline(39, 72, 81, C("white", 6))
    cv.hline(39, 72, 82, C("teal", 5))
    cv.hline(39, 72, 83, C("green", 4))
    cv.hline(39, 72, 84, C("teal", 2))

    # Automatic sliding glass double doors
    cv.rect(41, 85, 70, 105, C("coolwhite", 0))
    cv.frame(42, 86, 69, 104, C("white", 6))
    for dx0, dx1 in ((44, 54), (57, 67)):
        cv.rect(dx0, 87, dx1, 104, C("glass", 3))
        cv.rect(dx0 + 1, 98, dx1 - 1, 103, C("teal", 4))
        cv.line(dx0 + 1, 92, dx0 + 5, 88, C("glass", 6))
        cv.hline(dx0 + 1, dx1 - 1, 96, C("white", 6))
        # Small emerald cross safety decal on each door leaf (ZERO red!)
        mx = (dx0 + dx1) // 2
        cv.p(mx, 92, C("green", 5))
        cv.hline(mx - 1, mx + 1, 93, C("green", 5))
        cv.p(mx, 94, C("green", 5))
    cv.vline(55, 87, 104, C("white", 6))
    cv.vline(56, 87, 104, C("coolwhite", 1))

    # Accessible hospital entrance ramp & threshold
    cv.rect(39, 105, 72, 108, C("coolwhite", 0))
    cv.hline(40, 71, 106, C("white", 6))
    cv.hline(40, 71, 107, C("teal", 4))

    return cv


# ==============================================================================
# 4. Hunter Mercenary Pub & Lounge — `hg-f18-bld-mercenary-pub-lounge.png` (112x96)
# ==============================================================================
def build_mercenary_pub_lounge() -> Canvas:
    """7x6 tiles (112x96px): Warm dark-stone & brass pub with outdoor patio barrels,
    glowing amber windows & 3/4 rooftop beer-garden terrace.
    - 3/4 Roof top plane: y=2..35 (34px / 90px = 37.8% height) with parapet,
      timber beer-garden patio tables, smokehouse chimney/kettle & amber skylight.
    - Mode-1 Pictogram at signSlot (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63):
      Frothy Brass Tankard + Crossed Mercenary Daggers (ZERO Hangul/English letters).
    """
    cv = Canvas(112, 96)

    # A. Ground Contact Shadow & Flagstone Pub Apron (y=88..95)
    draw_ground_shadow(cv, 4, 91, 108, 95)
    draw_ground_shadow(cv, 38, 92, 74, 95)
    draw_side_depth_wall(cv, 104, 8, 107, 91, ramp="kawara")

    cv.rect(5, 89, 104, 92, C("stone", 0))
    cv.hline(6, 103, 90, C("flagstone", 4))
    cv.hline(6, 103, 91, C("flagstone", 2))
    for jx in range(12, 100, 10):
        cv.p(jx, 90, C("stone", 1))

    # B. Warm Dark-Stone & Antique Brass Facade Body (y=36..89)
    draw_panel_wall(
        cv,
        6,
        36,
        104,
        89,
        ramp="kawara",
        alt_ramp="stone",
        course_h=5,
        panel_w=10,
        base_idx=2,
        seed=89,
    )

    # Mahogany & brushed-brass pilasters framing the 3 bays
    for px0 in (6, 38, 71, 101):
        cv.rect(px0, 36, px0 + 3, 89, C("darkwood", 0))
        cv.vline(px0 + 1, 37, 88, C("cha", 5))
        cv.vline(px0 + 2, 37, 88, C("cha", 3))
        for ry in range(40, 88, 8):
            cv.p(px0 + 1, ry, C("cha", 7))

    # C. 3/4 Rooftop Beer-Garden Terrace, Brew Chimney & Amber Skylight
    #    (y=2..35 = 34px / 90px = 37.8% height)
    cv.rect(6, 5, 104, 35, C("kuro", 0))
    # Corner stone-and-brass piers
    for cx0, cx1 in ((5, 12), (98, 105)):
        cv.rect(cx0, 3, cx1, 8, C("kuro", 0))
        cv.hline(cx0 + 1, cx1 - 1, 4, C("cha", 6))
        cv.hline(cx0 + 1, cx1 - 1, 5, C("kawara", 4))
        cv.hline(cx0 + 1, cx1 - 1, 6, C("kawara", 2))

    # North parapet coping + warm lantern string along north rail (y=5..11)
    cv.hline(12, 98, 5, C("cha", 5))
    cv.hline(12, 98, 6, C("kawara", 3))
    cv.rect(9, 7, 101, 10, C("kawara", 1))
    for lx in range(15, 54, 7):
        cv.p(lx, 8, C("orange", 5))
        cv.p(lx, 9, C("cha", 7))
    # Side parapet copings
    for y in range(8, 32):
        cv.p(7, y, C("cha", 5))
        cv.p(8, y, C("kawara", 3))
        cv.p(102, y, C("cha", 4))
        cv.p(103, y, C("kawara", 2))

    # Rooftop floor: warm timber beer-garden deck on left (x=9..56), slate on right (x=57..101)
    for y in range(11, 32):
        for x in range(9, 102):
            if x <= 56:
                plank = 3 if (y % 3 != 0) else 1
                if (x + (y // 3) * 5) % 11 == 0:
                    plank = 2
                cv.p(x, y, C("floorwood", plank))
            else:
                cv.p(x, y, C("tarmac", 2 if ((x + y) % 5 != 0) else 3))

    # Lush rooftop planter hedge on upper-left deck (x=11..28, y=10..15)
    cv.rect(11, 12, 28, 15, C("darkwood", 0))
    cv.hline(12, 27, 13, C("cha", 4))
    cv.hline(12, 27, 14, C("wood", 2))
    for x in range(12, 28):
        cv.p(x, 10, C("foliage", 5 if x % 3 == 0 else 4))
        cv.p(x, 11, C("foliage", 6 if (x % 4 == 1) else 3))
        cv.p(x, 12, C("foliage", 2))

    # Two 3/4 Rooftop Patio Parasol Tables + Stools (centers x=21 & x=43, y=22)
    for tx in (21, 43):
        cv.darken_rect(tx - 7, 23, tx + 8, 29, steps=1)
        # Stools flanking table
        for sx in (tx - 7, tx + 5):
            cv.rect(sx, 23, sx + 2, 26, C("darkwood", 0))
            cv.hline(sx, sx + 2, 23, C("cha", 5))
        # Table base & parasol canopy in 3/4 view
        cv.vline(tx, 21, 27, C("darkwood", 1))
        cv.hline(tx - 4, tx + 4, 24, C("cha", 6))
        for py, hw in ((16, 3), (17, 5), (18, 6), (19, 7), (20, 7)):
            for x in range(tx - hw, tx + hw + 1):
                stripe = ((x - tx) // 2) % 2 == 0
                if stripe:
                    cv.p(x, py, C("cream", 6 if py <= 18 else 4))
                else:
                    cv.p(x, py, C("brick", 5 if py <= 18 else 3))
        cv.p(tx, 15, C("cha", 7))

    # Smokehouse Brick Chimney & Copper Brew-Kettle Vent (x=58..76, y=2..28)
    cv.darken_rect(60, 10, 78, 29, steps=2)
    draw_brick_masonry(
        cv, 58, 4, 68, 26, ramp="brick", mortar_ramp="darkwood", course_h=3, brick_w=5, base_idx=3, seed=12
    )
    cv.rect(57, 2, 69, 5, C("kuro", 0))
    cv.hline(58, 68, 3, C("cha", 6))
    cv.hline(58, 68, 4, C("cha", 4))
    # Copper brew-kettle dome beside chimney (x=69..77, y=14..27)
    cv.rect(69, 15, 77, 27, C("darkwood", 0))
    cv.hline(71, 75, 14, C("aka", 6))
    for y in range(16, 26):
        cv.hline(70, 76, y, C("aka", 5 if y < 20 else 3))
        cv.p(71, y, C("aka", 7))
    cv.hline(70, 76, 21, C("cha", 6))

    # Glowing Warm Amber Lounge Skylight on right deck (x=80..98, y=13..28)
    cv.darken_rect(81, 15, 100, 30, steps=2)
    cv.rect(80, 13, 98, 28, C("kuro", 0))
    cv.frame(81, 14, 97, 27, C("cha", 5))
    for y in range(15, 27):
        for x in range(82, 97):
            dist = abs(x - 89) + abs(y - 20)
            cv.p(x, y, C("orange", 5 if dist < 4 else (4 if dist < 8 else 2)))
    for bx in (85, 89, 93):
        cv.vline(bx, 15, 26, C("kuro", 1))
    cv.hline(82, 96, 20, C("kuro", 1))

    # South parapet balustrade & protruding brass-trimmed cornice (y=31..35)
    cv.hline(8, 102, 31, C("cha", 6))
    cv.hline(8, 102, 32, C("kawara", 2))
    cv.rect(4, 33, 106, 35, C("darkwood", 0))
    cv.hline(5, 105, 34, C("cha", 6))
    cv.hline(5, 80, 34, C("cha", 7))
    cv.hline(5, 105, 35, C("cha", 3))
    cv.darken_rect(6, 36, 103, 37, steps=1)

    # D. 2nd-Floor VIP Mercenary Lounge Amber Windows (y=38..46)
    for wx0, wx1 in ((12, 35), (43, 68), (76, 98)):
        cv.rect(wx0 - 1, 38, wx1 + 1, 46, C("darkwood", 0))
        cv.hline(wx0 - 1, wx1 + 1, 46, C("cha", 5))
        for y in range(39, 46):
            for x in range(wx0, wx1 + 1):
                cv.p(x, y, C("orange", 3 if y < 42 else 4))
        # Hanging brass chandelier glow & bottle shelf inside
        mid_x = (wx0 + wx1) // 2
        cv.hline(mid_x - 2, mid_x + 2, 40, C("orange", 5))
        cv.p(mid_x, 40, C("white", 6))
        cv.hline(wx0 + 2, wx1 - 2, 44, C("darkwood", 2))
        cv.vline(mid_x, 39, 45, C("cha", 4))

    # E. Mode-1 (`방식 1`) Pictogram Signboard Band at `signSlot`
    #    signSlot: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63 (ZERO letters!)
    cv.rect(5, 48, 105, 63, C("darkwood", 0))
    cv.hline(6, 104, 49, C("cha", 6))
    cv.hline(6, 104, 62, C("cha", 3))

    # Flanking mahogany & amber-lantern side fascia panels (x=8..29 and x=82..102)
    for sx0, sx1 in ((8, 29), (82, 102)):
        cv.rect(sx0, 50, sx1, 61, C("darkwood", 1))
        cv.frame(sx0, 50, sx1, 61, C("cha", 5))
        mx = (sx0 + sx1) // 2
        cv.rect(mx - 2, 53, mx + 2, 58, C("orange", 4))
        cv.rect(mx - 1, 54, mx + 1, 57, C("orange", 5))
        cv.hline(mx - 3, mx + 3, 52, C("cha", 6))
        cv.hline(mx - 2, mx + 2, 59, C("cha", 4))

    # Central `signSlot` frame (x=32..79, y=48..63)
    cv.rect(32, 48, 79, 63, C("darkwood", 0))
    cv.frame(32, 48, 79, 63, C("cha", 6))
    cv.hline(33, 78, 49, C("cha", 7))
    cv.hline(33, 78, 62, C("cha", 4))
    cv.rect(33, 50, 78, 61, C("darkwood", 1))
    for rx, ry in ((35, 51), (76, 51), (35, 60), (76, 60)):
        cv.p(rx, ry, C("cha", 7))

    # Pictogram Part 1 (x=38..53, y=50..61): Frothy Brass-Banded Ale Tankard
    # Creamy overflowing beer foam head (x=38..49, y=50..53)
    cv.hline(40, 47, 50, C("white", 6))
    cv.hline(39, 48, 51, C("white", 6))
    cv.hline(38, 49, 52, C("cream", 5))
    cv.p(41, 53, C("white", 6))  # foam drip over rim
    cv.p(42, 54, C("cream", 5))
    cv.p(46, 53, C("white", 6))
    # Sturdy mug handle on right (x=49..52, y=54..59)
    cv.hline(49, 52, 54, C("cha", 6))
    cv.vline(52, 54, 59, C("cha", 6))
    cv.hline(49, 52, 59, C("cha", 5))
    # Glowing amber-gold tankard body with vertical flutes & brass bands (x=39..48, y=53..60)
    for y in range(53, 61):
        for x in range(39, 49):
            if y in (53, 60):
                cv.p(x, y, C("cha", 7 if x < 44 else 5))
            elif x in (41, 44):
                cv.p(x, y, C("orange", 5))
            elif x > 46:
                cv.p(x, y, C("orange", 2))
            else:
                cv.p(x, y, C("orange", 4))

    # Pictogram Part 2 (x=57..74, y=50..61): Crossed Mercenary Daggers (`X`)
    # Dagger 1: tip at (58, 50) -> hilt at (73, 61)
    # Dagger 2: tip at (73, 50) -> hilt at (58, 61)
    for step in range(9):
        # Blade 1 (NW -> SE)
        x1_d, y1_d = 59 + step, 50 + step
        cv.p(x1_d, y1_d, C("white", 6))
        cv.p(x1_d + 1, y1_d, C("steel", 5))
        # Blade 2 (NE -> SW)
        x2_d, y2_d = 72 - step, 50 + step
        cv.p(x2_d, y2_d, C("white", 6))
        cv.p(x2_d - 1, y2_d, C("steel", 4))
    # Bright glint where blades cross
    cv.rect(65, 54, 66, 55, C("white", 6))
    # Brass crossguards & pommels at bottom corners
    cv.line(68, 59, 71, 56, C("cha", 7))
    cv.line(70, 58, 73, 60, C("wood", 4))
    cv.p(73, 61, C("cha", 7))

    cv.line(60, 56, 63, 59, C("cha", 7))
    cv.line(61, 58, 58, 60, C("wood", 4))
    cv.p(58, 61, C("cha", 7))

    # F. Ground Floor Glowing Amber Windows, Pub Entrance & Patio Barrels (y=64..92)
    cv.darken_rect(6, 64, 103, 65, steps=1)

    # Left & Right Warm Amber Pub Lounge Windows (x=13..36 and x=75..98, y=67..84)
    for wx0, wx1, side in ((13, 36, 0), (75, 98, 1)):
        cv.rect(wx0 - 1, 66, wx1 + 1, 85, C("darkwood", 0))
        cv.frame(wx0, 67, wx1, 84, C("cha", 5))
        cv.hline(wx0 - 1, wx1 + 1, 85, C("cha", 6))
        for y in range(68, 84):
            for x in range(wx0 + 1, wx1):
                cv.p(x, y, C("orange", 2 if y > 79 else (4 if y < 74 else 3)))
        # Hanging brass tavern lamp
        mx = (wx0 + wx1) // 2
        cv.vline(mx, 68, 70, C("darkwood", 1))
        cv.rect(mx - 2, 71, mx + 2, 73, C("orange", 5))
        cv.p(mx, 72, C("white", 6))
        if side == 0:
            # Back-bar bottle shelves & brass beer taps
            cv.hline(wx0 + 2, wx1 - 2, 76, C("darkwood", 2))
            for bx in range(wx0 + 3, wx1 - 3, 3):
                cv.vline(bx, 74, 75, C("teal" if bx % 2 == 0 else "brick", 4))
            cv.rect(wx0 + 2, 80, wx1 - 2, 83, C("darkwood", 1))
            cv.vline(wx0 + 6, 78, 80, C("cha", 7))
            cv.vline(wx0 + 9, 78, 80, C("cha", 7))
        else:
            # Hunter mercenary bounty board & round pub table
            cv.rect(wx0 + 3, 73, wx0 + 11, 79, C("wood", 3))
            cv.rect(wx0 + 4, 74, wx0 + 6, 76, C("cream", 5))
            cv.rect(wx0 + 8, 75, wx0 + 10, 77, C("cream", 4))
            cv.hline(wx1 - 9, wx1 - 3, 80, C("cha", 6))
        cv.vline(mx, 67, 84, C("darkwood", 2))
        cv.hline(wx0 + 1, wx1 - 1, 76, C("darkwood", 2))

    # Centered South Pub Entrance with Striped Awning & Brass Lanterns (x=41..70, y=64..92)
    # Striped burgundy & brass awning (y=64..69)
    cv.rect(40, 64, 71, 70, C("darkwood", 0))
    for y in range(65, 69):
        for x in range(41, 71):
            stripe = ((x - 41) // 3) % 2 == 0
            cv.p(x, y, C("brick", 5 if y < 67 else 3) if stripe else C("cha", 7 if y < 67 else 5))
    for x in range(41, 71):
        if ((x - 41) // 3) % 2 == 0:
            cv.p(x, 69, C("brick", 2))
        else:
            cv.p(x, 69, C("cha", 4))

    # Flanking warm brass coaching lanterns (x=39..42 and x=69..72, y=71..76)
    for lx in (40, 70):
        cv.rect(lx - 1, 71, lx + 1, 75, C("darkwood", 0))
        cv.rect(lx, 72, lx, 74, C("orange", 5))
        cv.p(lx, 71, C("cha", 6))

    # Double mahogany & brass pub doors (x=43..68, y=70..90)
    cv.rect(43, 70, 68, 90, C("darkwood", 0))
    cv.frame(44, 71, 67, 89, C("cha", 5))
    for dx0, dx1 in ((45, 55), (56, 66)):
        cv.rect(dx0, 72, dx1, 89, C("wood", 2))
        cv.frame(dx0 + 1, 73, dx1 - 1, 80, C("wood", 4))
        # Warm glowing amber bullseye window in each door
        cv.rect(dx0 + 2, 74, dx1 - 2, 79, C("orange", 4))
        cv.rect(dx0 + 3, 75, dx1 - 3, 78, C("orange", 5))
        cv.p((dx0 + dx1) // 2, 76, C("white", 6))
        # Brass kickplate at bottom of door
        cv.rect(dx0 + 1, 86, dx1 - 1, 88, C("cha", 5))
    cv.vline(55, 72, 89, C("darkwood", 0))
    cv.p(53, 83, C("cha", 7))
    cv.p(57, 83, C("cha", 7))

    # Pub stone welcome steps
    cv.rect(41, 89, 70, 92, C("stone", 0))
    cv.hline(42, 69, 90, C("flagstone", 5))
    cv.hline(42, 69, 91, C("flagstone", 3))

    # Outdoor Patio Oak Ale Barrels & Mini-Tankard Props on Both Corners
    def draw_oak_barrel(bx0: int, by0: int, with_mug: bool = False) -> None:
        # 3/4 standing barrel (9px wide x 11px tall)
        cv.rect(bx0 + 1, by0, bx0 + 7, by0 + 10, C("darkwood", 0))
        cv.rect(bx0, by0 + 2, bx0 + 8, by0 + 8, C("darkwood", 0))
        # Elliptical 3/4 top lid
        cv.hline(bx0 + 2, bx0 + 6, by0 + 1, C("cha", 6))
        cv.hline(bx0 + 1, bx0 + 7, by0 + 2, C("cha", 5))
        # Curved wooden staves + iron hoops
        for y in range(by0 + 3, by0 + 10):
            if y in (by0 + 4, by0 + 8):
                cv.hline(bx0 + 1, bx0 + 7, y, C("kuro", 3))
                cv.p(bx0 + 2, y, C("steel", 5))
            else:
                for x in range(bx0 + 1, bx0 + 8):
                    tone = 5 if x in (bx0 + 2, bx0 + 3) else (4 if x < bx0 + 6 else 2)
                    cv.p(x, y, C("cha", tone))
        if with_mug:
            # Tiny frothy ale mug resting on barrel lid
            cv.rect(bx0 + 3, by0 - 2, bx0 + 5, by0, C("orange", 4))
            cv.hline(bx0 + 3, bx0 + 5, by0 - 2, C("white", 6))
            cv.p(bx0 + 6, by0 - 1, C("cha", 6))

    draw_oak_barrel(7, 81, with_mug=True)
    draw_oak_barrel(16, 82, with_mug=False)
    draw_oak_barrel(95, 81, with_mug=True)

    return cv


# ==============================================================================
# Metadata & CLI Entry Point
# ==============================================================================
METADATA_V20 = [
    {
        "id": "hg-f18-bld-black-market-den",
        "name": "그림자 암시장 브로커 하우스",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "black-market",
            "broker",
            "alley",
            "relic",
            "smuggler",
        ],
        "description": "어두운 벽돌과 건메탈 장갑 외벽, 철제 보안 창살 너머 네온 블루 마나 유물 진열창, 두건 가면·단검 금화 픽토그램 현판을 갖춘 그림자 암시장 브로커 하우스",
    },
    {
        "id": "hg-f18-bld-gate-monitoring-center",
        "name": "차원 게이트 관측 통제국",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "monitoring",
            "control-center",
            "radar",
            "bunker",
            "gate",
        ],
        "description": "회전식 3/4 대형 마나 레이더 접시와 차원 파장 센서 어레이가 옥상을 장식하고 레이더·포털 링 픽토그램 현판이 달린 강화 벙커형 차원 게이트 관측 통제국",
    },
    {
        "id": "hg-f18-bld-hunter-med-center",
        "name": "이능력 응급 의료원",
        "type": "building",
        "w": 7,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 3, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "hospital",
            "clinic",
            "med-center",
            "healing-pod",
            "helipad",
        ],
        "description": "옥상 응급 헬리패드 에메랄드 십자 표식과 크라이오 마나 탱크, 발광 바이오 힐링 포드 병실, 에메랄드 그린 십자·마나 펄스 픽토그램 현판이 있는 이능력 응급 의료원",
    },
    {
        "id": "hg-f18-bld-mercenary-pub-lounge",
        "name": "헌터 용병 라운지 펍",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "pub",
            "tavern",
            "lounge",
            "mercenary",
            "barrels",
        ],
        "description": "옥상 비어가든 테라스와 브루 케틀 굴뚝, 야외 오크통 파티오와 호박빛 쇼윈도, 거품 맥주잔·교차 단검 픽토그램 현판이 어우러진 헌터 용병 라운지 펍",
    },
]

BUILDERS = [
    ("hg-f18-bld-black-market-den.png", build_black_market_den, (96, 96)),
    ("hg-f18-bld-gate-monitoring-center.png", build_gate_monitoring_center, (128, 112)),
    ("hg-f18-bld-hunter-med-center.png", build_hunter_med_center, (112, 112)),
    ("hg-f18-bld-mercenary-pub-lounge.png", build_mercenary_pub_lounge, (112, 96)),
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
        help="Destination path for meta_v20.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v20_hunter_bld_b_") as tmp_str:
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
                f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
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
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                pdest = pdir / stage_path.name
                if not pdest.name.endswith("-x4.png"):
                    with Image.open(dest) as im:
                        im4 = im.resize(
                            (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                        )
                        im4.save(pdest)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V20, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V20)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
