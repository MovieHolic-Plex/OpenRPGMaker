#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V24) — Hunter-Gate Monarch Dungeon Architecture & Boss Arena.

Handcrafted 16px-grid 3/4 top-down pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
featuring material-specific `ramp[0]` contours (`kuro[0]`, `ink[0]`, `navy[0]`,
`kawara[0]`, `cha[0]`), distinct sunlit 3/4 top planes + sculpted south elevations,
top-left directional lighting, 2-tone ground contact shadows, and ZERO text/letters.

Generates 12 S-Rank Monarch Dungeon & Boss Chamber Assets:
  1.  hg-f18-dng-obsidian-wall-h.png        (3x2 = 48x32px, structure)
  2.  hg-f18-dng-obsidian-gate-arch.png     (5x4 = 80x64px, structure, doorway={dx:2,dy:3})
  3.  hg-f18-dng-grand-stairs-up.png        (3x3 = 48x48px, structure, place="ground")
  4.  hg-f18-dng-grand-stairs-down.png      (3x3 = 48x48px, structure, place="ground")
  5.  hg-f18-dng-cracked-pillar-ruin.png    (2x3 = 32x48px, tall_furniture)
  6.  hg-f18-dng-stone-bridge-v.png         (3x5 = 48x80px, structure, place="ground")
  7.  hg-f18-dng-summoning-magic-circle.png (4x4 = 64x64px, ground_deco, place="ground")
  8.  hg-f18-dng-chained-titan-sword.png    (3x4 = 48x64px, landmark)
  9.  hg-f18-dng-soul-brazier-trio.png      (3x2 = 48x32px, low_furniture)
  10. hg-f18-dng-sarcophagus-monarch.png    (3x2 = 48x32px, low_furniture)
  11. hg-f18-dng-gargoyle-sentinel.png      (2x3 = 32x48px, tall_furniture)
  12. hg-f18-dng-blood-font-chalice.png     (2x2 = 32x32px, low_furniture)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v24.json"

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
    """Pixel-exact RGBA canvas with locked-palette shading helpers."""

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

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: Color
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path)


# ==============================================================================
# Shared Dungeon Stonework & Shadow Helpers
# ==============================================================================
def draw_contact_shadow(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, power: float = 1.65
) -> None:
    """2-tone opaque dungeon contact shadow (`kuro[0]` core, `pavement[0]` penumbra)."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = max(1.0, (x1 - x0) * 0.5)
    ry = max(1.0, (y1 - y0) * 0.5)
    for y in range(max(0, y0), min(cv.h - 1, y1) + 1):
        for x in range(max(0, x0), min(cv.w - 1, x1) + 1):
            dx = abs(x - cx) / rx
            dy = abs(y - cy) / ry
            d = dx**power + dy**power
            if d <= 1.06:
                cv.p_under(x, y, C("kuro", 0) if d <= 0.72 else C("pavement", 0))


def fill_obsidian_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 17,
    bright_bias: int = 0,
) -> None:
    """Carved indigo-black obsidian masonry with top-left light bevels."""
    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // course_h
        cy_in = ry % course_h
        stagger = (block_w // 2) if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            cx_in = (x - x0 + stagger) % block_w
            n = _hnoise(x, y, seed)
            use_kawara = ((x // block_w + course) % 2 == 0)
            rmp = "kawara" if use_kawara else "kuro"
            if cy_in == 0 or cx_in == 0:
                cv.p(x, y, C("kuro", 0 if cy_in == 0 else 1))
            elif cy_in == 1 and cx_in < block_w - 1:
                cv.p(x, y, C(rmp, min(6, 3 + bright_bias + (1 if cx_in == 1 else 0))))
            elif cx_in == block_w - 1 or cy_in == course_h - 1:
                cv.p(x, y, C(rmp, max(1, 1 + bright_bias)))
            else:
                base = 2 + bright_bias + (1 if (n % 5 == 0) else 0)
                cv.p(x, y, C(rmp, max(1, min(5, base))))


def draw_mana_crystal_cluster(
    cv: Canvas, cx: int, y_base: int, height: int, violet: bool = False
) -> None:
    """Faceted 3/4 mana crystal shard jutting from stone (`glass`/`blue` or `pink`/`navy`)."""
    w_half = max(2, height // 3)
    for dy in range(height + 1):
        y = y_base - dy
        t = dy / max(1.0, float(height))
        hw = max(0, int(round(w_half * (1.0 - t * 0.78))))
        for dx in range(-hw - 1, hw + 2):
            x = cx + dx
            if abs(dx) == hw + 1 or dy == height:
                cv.p(x, y, C("navy" if violet else "ink", 0))
            elif dx < 0:
                # Sunlit left crystal facet
                if dy >= height - 2 and dx == -hw:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C("pink" if violet else "glass", 4 if dy < 3 else 5))
            elif dx == 0:
                cv.p(x, y, C("white", 6) if dy > height // 2 else C("pink" if violet else "glass", 6))
            else:
                # Shaded right crystal facet
                cv.p(x, y, C("navy" if violet else "blue", 4 if dy > 2 else 3))


# ==============================================================================
# 1. `hg-f18-dng-obsidian-wall-h` (3x2 = 48x32px, structure)
#    군주 신전 흑요석 부조 벽 — Horizontally tileable carved obsidian temple wall
#    with top coping ledge (y=0..9), recessed arcane geometric reliefs with
#    cyan/violet mana veins, and heavy stone plinth.
# ==============================================================================
def build_obsidian_wall_h() -> Canvas:
    cv = Canvas(48, 32)

    # ------------------------------------------------------------------
    # A. Top 3/4 Obsidian Coping Ledge (`y=0..9`), seamlessly wrapping x=0..47
    #    Period = 24px (2 full bays across 48px) so x=0 and x=47 connect seamlessly!
    # ------------------------------------------------------------------
    cv.hline(0, 47, 0, C("kuro", 0))
    for y in range(1, 8):
        for x in range(48):
            xm = x % 24
            is_joint = (xm == 11)
            is_cap_pier = xm in (0, 1, 22, 23)
            n = _hnoise(xm, y, 2401)
            if is_joint:
                cv.p(x, y, C("kuro", 1 if y < 6 else 0))
            elif is_cap_pier:
                # Slightly raised pilaster capstones at x=22..23,0..1 (seamless wrap!)
                if y == 1:
                    cv.p(x, y, C("ibushi", 6 if xm in (22, 23) else 5))
                elif y <= 5:
                    cv.p(x, y, C("kawara", 5 if xm == 22 else 4))
                else:
                    cv.p(x, y, C("kawara", 3))
            else:
                # Broad 3/4 bevelled obsidian coping slabs
                if y == 1:
                    cv.p(x, y, C("ibushi", 5 if xm < 11 else 4))
                elif y == 2:
                    cv.p(x, y, C("kawara", 4 if (n % 4 != 0) else 5))
                elif y <= 5:
                    cv.p(x, y, C("kawara" if (n % 2 == 0) else "kuro", 3))
                elif y == 6:
                    # Inlaid thin violet-cyan arcane groove along top coping front
                    cv.p(x, y, C("navy", 4) if (xm % 4 != 0) else C("glass", 5))
                else:
                    cv.p(x, y, C("ibushi", 4))

    # Projecting cornice nose (`y=8`) + deep soffit shadow (`y=9..10`)
    for x in range(48):
        xm = x % 24
        cv.p(x, 8, C("kawara", 5 if xm in (22, 23, 0, 1) else 4))
        cv.p(x, 9, C("kuro", 0))
        cv.p(x, 10, C("ink", 0))

    # ------------------------------------------------------------------
    # B. Main Wall Body (`y=11..24`): Fluted Obsidian Pilasters & Twin Recessed
    #    Arcane Geometric Relief Panels with Cyan & Violet Mana Veins
    # ------------------------------------------------------------------
    fill_obsidian_ashlar(cv, 0, 11, 47, 24, course_h=5, block_w=8, seed=2402)

    # Fluted pilasters at seamless boundary (x=45..47 + x=0..2) and center (x=21..26)
    pilaster_cols = [
        (45, C("kuro", 0)),
        (46, C("ibushi", 4)),
        (47, C("kawara", 3)),
        (0, C("kawara", 4)),
        (1, C("kuro", 2)),
        (2, C("kuro", 0)),
        (21, C("kuro", 0)),
        (22, C("ibushi", 4)),
        (23, C("kawara", 3)),
        (24, C("kawara", 4)),
        (25, C("kuro", 2)),
        (26, C("kuro", 0)),
    ]
    for px, col in pilaster_cols:
        for y in range(10, 25):
            if y in (10, 24):
                cv.p(px, y, C("kuro", 0))
            elif y == 11 and col != C("kuro", 0):
                cv.p(px, y, C("ibushi", 5))
            else:
                cv.p(px, y, col)

    # Gold/Bronze Monarch Ring Brackets on pilasters (`y=16..18`) + continuous mana vein (`y=17`)
    for y in (16, 18):
        cv.p(46, y, C("cha", 5))
        cv.p(0, y, C("cha", 6))
        cv.p(22, y, C("cha", 6))
        cv.p(24, y, C("cha", 5))
    # Horizontal mana conduit linking reliefs seamlessly across x=0..47 at y=17!
    for x in range(48):
        cv.p(x, 17, C("blue", 3) if (x % 2 == 0) else C("navy", 4))

    # Twin Recessed Arcane Relief Panels: Panel L (`x=3..20`), Panel R (`x=27..44`), `y=11..23`
    for idx, (bx0, bx1) in enumerate(((3, 20), (27, 44))):
        # Bevelled recess frame: dark top/left inner shadow, sunlit bottom/right stone lip
        cv.rect(bx0, 11, bx1, 23, C("kuro", 1))
        cv.hline(bx0, bx1, 11, C("kuro", 0))
        cv.vline(bx0, 11, 23, C("kuro", 0))
        cv.hline(bx0 + 1, bx1, 23, C("kawara", 4))
        cv.vline(bx1, 12, 23, C("kawara", 3))
        cv.rect(bx0 + 1, 12, bx1 - 1, 22, C("ink", 0))

        # Carved obsidian bas-relief chevrons inside recess
        mcx = (bx0 + bx1) * 0.5  # 11.5 and 35.5
        mcy = 17.0
        for y in range(12, 23):
            for x in range(bx0 + 1, bx1):
                dx = abs(x - mcx)
                dy = abs(y - mcy)
                md = dx + dy * 1.35
                if 5.6 <= md <= 7.1:
                    # Outer carved stone chevron frame
                    cv.p(x, y, C("kawara", 4 if (x < mcx and y < mcy) else 2))
                elif 3.3 <= md < 4.6:
                    # Glowing violet/cyan mana vein circuit diamond!
                    is_cyan = (idx == 0 and dy <= 2.2) or (idx == 1 and dx <= 2.2)
                    if is_cyan:
                        cv.p(x, y, C("glass", 5 if y <= mcy else 4))
                    else:
                        cv.p(x, y, C("pink", 4 if y <= mcy else 3))
                elif md < 2.2:
                    # Radiant central sovereign mana core diamond
                    if md < 1.1:
                        cv.p(x, y, C("white", 6))
                    else:
                        cv.p(x, y, C("glass", 6) if idx == 0 else C("pink", 4))
                elif int(round(dy)) == 0:
                    # Horizontal glowing mana vein extending to panel edges
                    cv.p(x, y, C("teal", 4) if abs(x - mcx) < 6.5 else C("blue", 4))

        # Corner geometric bronze studs inside relief panel
        for sx in (bx0 + 2, bx1 - 2):
            for sy in (13, 21):
                cv.p(sx, sy, C("cha", 6 if sy == 13 else 4))

    # ------------------------------------------------------------------
    # C. Heavy Projecting Stone Plinth (`y=25..31`), seamless across x=0..47
    # ------------------------------------------------------------------
    cv.hline(0, 47, 24, C("kuro", 0))
    for x in range(48):
        xm = x % 24
        joint = xm in (7, 16)
        # 3/4 plinth top chamfer (`y=25..26`)
        cv.p(x, 25, C("kuro", 2) if joint else C("ibushi", 5))
        cv.p(x, 26, C("kuro", 1) if joint else C("kawara", 4))
        # Plinth vertical ashlar blocks (`y=27..29`)
        cv.p(x, 27, C("kuro", 1) if joint else C("kuro", 3))
        cv.p(x, 28, C("kuro", 0) if joint else C("kawara", 2))
        cv.p(x, 29, C("kuro", 1))
        # Ground contact shadow strip (`y=30..31`)
        cv.p(x, 30, C("kuro", 0))
        cv.p(x, 31, C("pavement", 0) if (xm % 3 != 0) else C("kuro", 0))

    return cv


# ==============================================================================
# 2. `hg-f18-dng-obsidian-gate-arch` (5x4 = 80x64px, structure, doorway={dx:2,dy:3})
#    보스방 이중 흑요석 대문 — Monumental double boss-chamber archway with carved
#    horned architrave top face, glowing crimson/violet seal ring, twin flanking
#    obelisk jambs, and dark stone threshold (`dx=2` central doorway).
# ==============================================================================
def build_obsidian_gate_arch() -> Canvas:
    cv = Canvas(80, 64)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Shadow & Central Dark Stone Threshold (`dx=2, dy=3`: x=32..47, y=48..63)
    # ------------------------------------------------------------------
    draw_contact_shadow(cv, 3, 56, 76, 63)

    # Broad stepped dark-stone boss threshold spanning x=22..57, y=54..62
    for step_i, (sx0, sx1, sy0, sy1) in enumerate(
        ((24, 55, 54, 57), (21, 58, 57, 60), (19, 60, 60, 62))
    ):
        cv.rect(sx0, sy0, sx1, sy1, C("kuro", 0))
        for x in range(sx0 + 1, sx1):
            is_j = (x in (31, 40, 48))
            cv.p(x, sy0 + 1, C("kuro", 2) if is_j else C("ibushi", 5 - step_i))
            if sy1 - sy0 >= 3:
                cv.p(x, sy0 + 2, C("flagstone", 1 if is_j else (3 - min(2, step_i))))
        # Faint crimson-violet mana seam along central doorway (`x=33..46`)
        cv.hline(33, 46, 56 + step_i * 2, C("brick", 3 if step_i < 2 else 2))

    # ------------------------------------------------------------------
    # B. Twin Flanking Carved Obelisk Jambs (`x=5..25` & `x=54..74`, `y=19..60`)
    # ------------------------------------------------------------------
    for side_idx, (jx0, jx1) in enumerate(((6, 24), (55, 73))):
        is_left = (side_idx == 0)
        # Battered/stepped heavy plinth base (`y=49..60`)
        bx0, bx1 = jx0 - 2, jx1 + 2
        cv.rect(bx0, 49, bx1, 60, C("kuro", 0))
        # 3/4 plinth top bevel (`y=50..52`)
        for y in range(50, 53):
            for x in range(bx0 + 1, bx1):
                cv.p(
                    x,
                    y,
                    C("ibushi", 6 if (y == 50 and x < (bx0 + bx1) // 2) else 4),
                )
        fill_obsidian_ashlar(cv, bx0 + 1, 53, bx1 - 1, 59, course_h=4, block_w=6, seed=250 + side_idx)
        cv.frame(bx0, 49, bx1, 60, C("kuro", 0))

        # Main Obelisk Shaft (`jx0..jx1, y=19..49`)
        cv.rect(jx0, 19, jx1, 49, C("kuro", 0))
        fill_obsidian_ashlar(
            cv,
            jx0 + 1,
            20,
            jx1 - 1,
            48,
            course_h=5,
            block_w=6,
            seed=260 + side_idx,
            bright_bias=1 if is_left else 0,
        )
        # Sunlit left vertical bevel & shaded right edge on each obelisk
        cv.vline(jx0 + 1, 20, 48, C("ibushi", 5 if is_left else 4))
        cv.vline(jx0 + 2, 20, 48, C("kawara", 4 if is_left else 3))
        cv.vline(jx1 - 1, 20, 48, C("kuro", 1))

        # Recessed Vertical Sovereign Mana Channel inside each obelisk (`mcx = (jx0+jx1)//2`)
        mcx = (jx0 + jx1) // 2
        cv.rect(mcx - 3, 24, mcx + 3, 45, C("kuro", 0))
        cv.frame(mcx - 3, 24, mcx + 3, 45, C("cha", 5))
        cv.hline(mcx - 3, mcx + 3, 24, C("orange", 4))
        for y in range(25, 45):
            pulse = (y % 4 == 0)
            cv.p(mcx - 2, y, C("brick", 2))
            cv.p(mcx - 1, y, C("pink", 4 if pulse else 3))
            cv.p(mcx, y, C("white", 6) if (y in (29, 35, 41)) else C("red", 4))
            cv.p(mcx + 1, y, C("red", 3 if pulse else 2))
            cv.p(mcx + 2, y, C("navy", 2))

        # Projecting bronze/obsidian horned sconce bracket mid-shaft (`y=33..37`)
        cv.hline(jx0 - 1, jx1 + 1, 34, C("cha", 5))
        cv.hline(jx0, jx1, 35, C("cha", 3))

    # ------------------------------------------------------------------
    # C. Recessed Double Obsidian Boss Doors & Glowing Crimson/Violet Seal Ring
    #    (`x=24..55, y=20..56`, centered on `dx=2`: `x=32..47`)
    # ------------------------------------------------------------------
    # Deep stepped arch surround (`x=24..55, y=20..55`)
    cv.rect(24, 20, 55, 55, C("kuro", 0))
    # Pointed Gothic-Monarch stone arch voussoirs (`y=21..33`)
    acx = 39.5
    for y in range(21, 55):
        for x in range(25, 55):
            dx = abs(x - acx)
            # Pointed arch profile above y=34
            if y < 34:
                t = (34 - y) / 13.0
                max_dx = 14.2 * (1.0 - 0.58 * (t**1.35))
            else:
                max_dx = 14.2
            if dx > max_dx + 1.8:
                # Spandrel masonry corner
                cv.p(x, y, C("kawara", 2 if x < acx else 1))
            elif dx > max_dx - 0.6:
                # Carved gold-and-obsidian arch voussoir ring!
                is_joint = ((x + y) % 4 == 0)
                cv.p(x, y, C("kuro", 0) if is_joint else C("cha", 6 if x < acx else 4))
            else:
                # Double Sealed Obsidian Valve Doors (`x=26..53, y=23..54`)
                if x in (39, 40):
                    # Glowing crimson-violet central door seam!
                    cv.p(x, y, C("red", 4) if x == 39 else C("pink", 3))
                else:
                    # Coffered dark obsidian door leaves with iron ribs
                    rib_y = (y in (28, 46, 53))
                    rib_x = (x in (27, 38, 41, 52))
                    if rib_y or rib_x:
                        cv.p(x, y, C("steel", 3 if x < acx else 2))
                    else:
                        cv.p(x, y, C("kuro", 2 if (x < acx and (x + y) % 3 == 0) else 1))

    # Glowing Crimson/Violet Boss Seal Ring (`cx=39.5, cy=39.0, radius=9.2`)
    scx, scy = 39.5, 39.0
    # Radial mana sealing chains/bars extending horizontally into jamb locks (`y=38..40`)
    for x in range(25, 55):
        cv.p(x, 38, C("pink", 4) if x % 2 == 0 else C("cha", 5))
        cv.p(x, 39, C("red", 5) if x % 2 == 0 else C("red", 3))
        cv.p(x, 40, C("brick", 2))

    for y in range(29, 50):
        for x in range(29, 51):
            dx = x - scx
            dy = y - scy
            r = math.hypot(dx, dy)
            ang_oct = (abs(dx) < 1.1) or (abs(dy) < 1.1) or (abs(abs(dx) - abs(dy)) < 1.1)
            if 7.8 <= r <= 9.4:
                # Outer crimson-violet arcane seal ring
                cv.p(x, y, C("pink", 4) if (x + y) % 2 == 0 else C("red", 4))
            elif 5.8 <= r < 7.8:
                # Dark ring channel with 8 geometric star spokes
                if ang_oct:
                    cv.p(x, y, C("orange", 5) if r < 6.8 else C("red", 5))
                else:
                    cv.p(x, y, C("navy", 1))
            elif 3.4 <= r < 5.8:
                # Inner violet-magenta geometric star ring
                cv.p(x, y, C("pink", 5 if ang_oct else 3))
            elif r < 3.4:
                # Blazing crimson-white sovereign boss seal core!
                if r < 1.5:
                    cv.p(x, y, C("white", 6))
                elif r < 2.5:
                    cv.p(x, y, C("orange", 5))
                else:
                    cv.p(x, y, C("red", 5))

    # ------------------------------------------------------------------
    # D. Carved Horned Architrave Top Face (`y=1..20`, broad 3/4 top plane!)
    # ------------------------------------------------------------------
    # Main Entablature Block (`x=3..76, y=7..20`):
    #   y=7..14  -> 3/4 Sunlit Obsidian-Granite Top Deck (8px deep top plane!)
    #   y=15..20 -> Sculpted Architrave Cornice & Frieze casting shadow onto jambs
    cv.rect(3, 7, 76, 20, C("kuro", 0))
    for y in range(8, 15):
        for x in range(4, 76):
            is_j = (x % 12 == 0)
            if y == 8:
                cv.p(x, y, C("ibushi", 6 if x < 50 else 5))
            elif is_j:
                cv.p(x, y, C("kuro", 1))
            elif y <= 10:
                cv.p(x, y, C("ibushi", 5 if x < 45 else 4))
            elif y == 11 and 12 <= x <= 67:
                # Inlaid violet/cyan mana channel recessed in the 3/4 roof slab!
                cv.p(x, y, C("pink", 4) if abs(x - 39.5) < 14 else C("blue", 4))
            else:
                cv.p(x, y, C("kawara", 4 if x < 48 else 3))

    # Stepped front cornice & frieze (`y=15..20`)
    cv.hline(4, 75, 15, C("cha", 6))
    cv.hline(4, 75, 16, C("orange", 4))
    for x in range(4, 76):
        dentil = (x % 3 == 0)
        cv.p(x, 17, C("kuro", 1) if dentil else C("kawara", 4))
        cv.p(x, 18, C("kawara", 3 if not dentil else 2))
        cv.p(x, 19, C("kuro", 1))
    cv.hline(3, 76, 20, C("kuro", 0))

    # Sweeping Carved Obsidian Monarch Horns on Left (`x=4..20, y=1..12`),
    # Right (`x=59..75, y=1..12`), and Sovereign Central Crest (`x=29..50, y=1..16`)
    for side in (-1, 1):
        # Outer curved sovereign horns sweeping upward and inward/outward
        for step in range(12):
            y = 12 - step
            t = step / 11.0
            cx_h = 39.5 + side * (25.0 + 7.5 * (t**1.3))
            hw = max(1.0, 4.2 * (1.0 - 0.68 * t))
            hx0 = int(round(cx_h - hw))
            hx1 = int(round(cx_h + hw))
            for x in range(hx0, hx1 + 1):
                if x in (hx0, hx1) or step == 11:
                    cv.p(x, y, C("kuro", 0))
                elif x == hx0 + 1:
                    cv.p(x, y, C("ibushi", 6 if side < 0 else 5))
                elif x == hx1 - 1:
                    cv.p(x, y, C("kuro", 2))
                else:
                    cv.p(x, y, C("kawara", 4 if step > 4 else 3))

    # Central Horned Sovereign Crown Pediment (`x=29..50, y=1..17`)
    for y in range(2, 18):
        dy = y - 2
        half = min(10, 3 + dy // 2)
        x0 = 39 - half
        x1 = 40 + half
        for x in range(x0, x1 + 1):
            # Carve twin crown prongs at top (`y=2..6`)
            if y <= 6 and abs(x - 39.5) < (6 - y) * 1.1:
                continue
            if x in (x0, x1) or y in (2, 17):
                cv.p(x, y, C("kuro", 0))
            elif x in (x0 + 1, x1 - 1):
                cv.p(x, y, C("cha", 6 if x < 40 else 4))
            else:
                cv.p(x, y, C("kawara", 4 if y < 9 else 2))

    # Glowing Crimson Eye-Gem set into the Crown Pediment (`x=37..42, y=9..14`)
    for y in range(9, 15):
        for x in range(37, 43):
            md = abs(x - 39.5) + abs(y - 11.5) * 1.1
            if md <= 1.3:
                cv.p(x, y, C("white", 6))
            elif md <= 2.4:
                cv.p(x, y, C("red", 5))
            elif md <= 3.3:
                cv.p(x, y, C("cha", 6))

    return cv


# ==============================================================================
# 3. `hg-f18-dng-grand-stairs-up` (3x3 = 48x48px, structure, place="ground")
#    신전 상층 흑요석 대계단 — 3/4 top-down ascending stone staircase with carved
#    flanking balustrades, distinct stepped treads catching top-left light, and
#    cyan mana trim.
# ==============================================================================
def build_grand_stairs_up() -> Canvas:
    cv = Canvas(48, 48)

    draw_contact_shadow(cv, 2, 42, 45, 47)

    # ------------------------------------------------------------------
    # A. Top Obsidian Landing Slab (`x=9..38, y=2..9`) in 3/4 view
    # ------------------------------------------------------------------
    cv.rect(8, 2, 39, 9, C("kuro", 0))
    for y in range(3, 9):
        for x in range(9, 39):
            is_j = x in (16, 24, 31)
            if y == 3:
                cv.p(x, y, C("stone", 5 if x < 28 else 4))
            elif y == 5 and 12 <= x <= 35:
                # Recessed glowing cyan mana inlay bar across top landing
                cv.p(x, y, C("glass", 6 if 18 <= x <= 29 else 4))
            elif is_j:
                cv.p(x, y, C("flagstone", 1))
            else:
                cv.p(x, y, C("ibushi", 4 if y < 7 else 3))

    # ------------------------------------------------------------------
    # B. Seven Ascending 3/4 Stone Steps (`y=9..43`, `x=10..37`)
    #    Each 5px step = 3px sunlit horizontal tread + 2px dark vertical riser!
    # ------------------------------------------------------------------
    for step in range(7):
        ty = 9 + step * 5
        # Slight perspective widening toward bottom (x0=10->9, x1=37->38)
        sx0 = 10
        sx1 = 37
        for dy in range(5):
            y = ty + dy
            for x in range(sx0, sx1 + 1):
                joint_x = ((x + step * 5) % 9 == 0)
                is_runner_trim = x in (12, 13, 34, 35)
                if dy == 0:
                    # Crisp sunlit front-top nosing catching top-left light!
                    if is_runner_trim:
                        cv.p(x, y, C("glass", 6 if x < 24 else 5))
                    elif joint_x:
                        cv.p(x, y, C("flagstone", 2))
                    else:
                        cv.p(x, y, C("stone", 5 if x < 26 else 4))
                elif dy in (1, 2):
                    # Flat 3/4 horizontal stone tread surface
                    if is_runner_trim:
                        cv.p(x, y, C("teal" if dy == 1 else "blue", 4))
                    elif joint_x:
                        cv.p(x, y, C("flagstone", 1))
                    else:
                        sun = 1 if x < 22 else 0
                        cv.p(x, y, C("ibushi", 3 + sun if dy == 1 else 2 + sun))
                elif dy == 3:
                    # Upper riser shadow under nosing
                    if is_runner_trim:
                        cv.p(x, y, C("blue", 2))
                    else:
                        cv.p(x, y, C("kuro", 1))
                else:
                    # Lower vertical riser face (`dy == 4`)
                    cv.p(x, y, C("kawara", 2 if not joint_x else 1))

        # Subtle left balustrade cast shadow onto left edge of treads (`x=10..11`)
        for dy in (1, 2):
            cv.p(10, ty + dy, C("kawara", 2))
            cv.p(11, ty + dy, C("ibushi", 2))

    # Bottom floor threshold lip (`x=8..39, y=44..45`)
    cv.hline(8, 39, 44, C("ibushi", 4))
    cv.hline(8, 39, 45, C("kuro", 0))

    # ------------------------------------------------------------------
    # C. Flanking Carved Obsidian Balustrades (`x=2..9` & `x=38..45`)
    #    Upper newel piers (`y=1..12`), sloped 3/4 stringer rail (`y=10..36`),
    #    and heavy lower newel piers (`y=32..45`) with glowing cyan mana orbs!
    # ------------------------------------------------------------------
    for side_idx, (bx0, bx1) in enumerate(((2, 9), (38, 45))):
        is_left = (side_idx == 0)
        # Sloped Balustrade Wall (`y=8..38`)
        cv.rect(bx0, 8, bx1, 39, C("kuro", 0))
        for y in range(9, 38):
            # Stepped diagonal top rail bevel + carved side masonry
            for x in range(bx0 + 1, bx1):
                if x == bx0 + 1:
                    cv.p(x, y, C("ibushi", 6 if is_left else 5))
                elif x in (bx0 + 2, bx0 + 3):
                    # Glowing cyan mana channel running down center of balustrade rail!
                    if x == bx0 + 3 and (y % 3 != 0):
                        cv.p(x, y, C("glass", 5 if (y % 6 < 3) else 4))
                    else:
                        cv.p(x, y, C("kawara", 4))
                elif x == bx1 - 1:
                    cv.p(x, y, C("kuro", 2))
                else:
                    cv.p(x, y, C("ibushi", 4 if (y % 5 != 0) else 2))

        # Upper & Lower Carved Newel Piers (`y_top=1` and `y_top=31`)
        for py0, py1, has_orb in ((1, 12, False), (31, 45, True)):
            cv.rect(bx0, py0, bx1, py1, C("kuro", 0))
            # 3/4 flat pier capstone (`py0+1 .. py0+3`)
            cv.rect(bx0 + 1, py0 + 1, bx1 - 1, py0 + 3, C("ibushi", 5))
            cv.hline(bx0 + 1, bx1 - 1, py0 + 1, C("stone", 6 if is_left else 5))
            cv.hline(bx0 + 1, bx1 - 1, py0 + 4, C("cha", 5))
            # Pier front face with recessed cyan glyph dot
            fill_obsidian_ashlar(cv, bx0 + 1, py0 + 5, bx1 - 1, py1 - 1, course_h=4, block_w=6, seed=310 + py0)
            mcx = (bx0 + bx1) // 2
            cv.rect(mcx - 1, py0 + 6, mcx + 1, py1 - 3, C("teal", 4))
            cv.p(mcx, py0 + 7, C("white", 6))

            if has_orb:
                # Faceted glowing cyan mana lantern finial atop bottom newel posts (`y=26..31`)
                cv.rect(mcx - 2, 26, mcx + 2, 31, C("kuro", 0))
                cv.rect(mcx - 1, 27, mcx + 1, 30, C("glass", 5))
                cv.p(mcx - 1, 27, C("white", 6))
                cv.p(mcx, 28, C("white", 6))
                cv.hline(mcx - 2, mcx + 2, 31, C("cha", 6))

    return cv


# ==============================================================================
# 4. `hg-f18-dng-grand-stairs-down` (3x3 = 48x48px, structure, place="ground")
#    심층 던전 하강 석계단 — 48x48 descending stone stairwell into the abyss with
#    recessed dark steps, stone parapet curb on north/east/west, and eerie violet
#    glow from below.
# ==============================================================================
def build_grand_stairs_down() -> Canvas:
    cv = Canvas(48, 48)

    draw_contact_shadow(cv, 1, 4, 46, 45)

    # ------------------------------------------------------------------
    # A. Outer 3/4 Parapet Curb on North (`y=2..10`), West (`x=2..9`), East (`x=38..45`)
    #    Open at South (`x=10..37, y=41..47`) where the player steps down into the pit!
    # ------------------------------------------------------------------
    # Fill stairwell footprint (`x=2..45, y=2..45`)
    cv.rect(2, 2, 45, 45, C("kuro", 0))

    # Inner North Pit Headwall (`x=10..37, y=9..21`) — seen in 3/4 perspective above the abyss!
    fill_obsidian_ashlar(cv, 10, 9, 37, 21, course_h=4, block_w=7, seed=401)
    # Darken lower rows of north headwall + illuminate bottom with eerie violet glow from below!
    for y in range(15, 22):
        for x in range(10, 38):
            dist_c = abs(x - 23.5)
            if y >= 19 and dist_c < 11:
                cv.p(x, y, C("pink", 3) if y == 21 else C("navy", 3))
            elif y >= 17:
                cv.p(x, y, C("kawara", 1) if (x + y) % 2 == 0 else C("navy", 1))

    # Carved Gothic Blind-Arch Relief on North Pit Headwall (`x=17..30, y=10..20`)
    cv.frame(17, 10, 30, 20, C("kuro", 0))
    cv.rect(18, 11, 29, 20, C("navy", 0))
    # Eerie violet portal glow rising from beneath the north headwall arch (`y=15..22`)
    for y in range(14, 23):
        for x in range(18, 30):
            d = math.hypot((x - 23.5) / 5.5, (y - 21.5) / 6.5)
            if d < 0.42:
                cv.p(x, y, C("white", 6))
            elif d < 0.68:
                cv.p(x, y, C("pink", 4))
            elif d < 0.95:
                cv.p(x, y, C("navy", 4))
            else:
                cv.p(x, y, C("navy", 1))

    # ------------------------------------------------------------------
    # B. Recessed Descending Steps (`x=10..37, y=22..46`)
    #    South threshold at `y=43..46` is floor-level; steps descend northward
    #    (`y=39..42` -> `35..38` -> `31..34` -> `27..30` -> `22..26`) into the violet abyss!
    # ------------------------------------------------------------------
    # Abyssal throat (`y=21..25`) with rising violet/magenta mana wisps
    for y in range(21, 26):
        for x in range(10, 38):
            dx = abs(x - 23.5)
            if dx < 5.0 and y <= 23:
                cv.p(x, y, C("pink", 5 if dx < 2.2 else 4))
            elif dx < 9.5:
                cv.p(x, y, C("navy", 4 if (x + y) % 2 == 0 else 3))
            else:
                cv.p(x, y, C("kuro", 0) if x < 14 or x > 33 else C("navy", 1))

    # 5 Descending Stone Steps (from deep north `s=0` at `y=26..29` up to south threshold `s=4` at `y=42..46`)
    step_bands = [
        (26, 29, 0),  # deepest step bathed in violet underglow
        (30, 33, 1),
        (34, 37, 2),
        (38, 41, 3),
        (42, 46, 4),  # top south entry threshold
    ]
    for sy0, sy1, depth_idx in step_bands:
        for y in range(sy0, sy1 + 1):
            for x in range(10, 38):
                joint_x = ((x + depth_idx * 4) % 8 == 0)
                in_center_glow = abs(x - 23.5) < (8.5 - depth_idx * 1.1)
                if y == sy0:
                    # North drop-off nosing edge of each step catching eerie violet rim light from abyss!
                    if in_center_glow and depth_idx <= 3:
                        cv.p(x, y, C("pink", 4 if depth_idx <= 1 else 3))
                    else:
                        cv.p(x, y, C("ibushi", 2 + depth_idx // 2))
                elif y == sy1 and depth_idx < 4:
                    # Crisp shadow cast by the higher step immediately south of this tread
                    cv.p(x, y, C("kuro", 0))
                elif joint_x:
                    cv.p(x, y, C("kuro", 1 if depth_idx < 3 else 2))
                else:
                    if depth_idx == 0:
                        cv.p(x, y, C("navy", 3 if in_center_glow else 2))
                    elif depth_idx == 1:
                        cv.p(x, y, C("kawara", 3 if in_center_glow else 2))
                    elif depth_idx == 2:
                        cv.p(x, y, C("kawara", 3) if x > 13 else C("kuro", 2))
                    elif depth_idx == 3:
                        cv.p(x, y, C("ibushi", 3 if x > 12 else 2))
                    else:
                        # Top south threshold slab (`y=42..46`)
                        cv.p(x, y, C("flagstone", 4 if y == 43 else 3))

        # Cast shadow from West parapet wall (`x=10..12`) inside stairwell
        for y in range(sy0 + 1, sy1 + 1):
            cv.p(10, y, C("kuro", 0))
            cv.p(11, y, C("kuro", 1))

    # South threshold front bevel (`x=9..38, y=46..47`)
    cv.hline(9, 38, 46, C("ibushi", 2))
    cv.hline(9, 38, 47, C("kuro", 0))

    # ------------------------------------------------------------------
    # C. Stone Parapet Curb on North (`y=2..9`), West (`x=2..9`), East (`x=38..45`)
    # ------------------------------------------------------------------
    # North Parapet Top Coping (`x=2..45, y=2..8`)
    cv.rect(2, 2, 45, 9, C("kuro", 0))
    for y in range(3, 8):
        for x in range(3, 45):
            joint = x in (11, 20, 28, 36)
            if y == 3:
                cv.p(x, y, C("stone", 5 if x < 30 else 4))
            elif joint:
                cv.p(x, y, C("kuro", 1))
            elif y == 5 and 9 <= x <= 38:
                cv.p(x, y, C("navy", 4) if (x % 3 != 0) else C("pink", 3))
            else:
                cv.p(x, y, C("ibushi", 4 if y < 6 else 3))

    # West (`x=2..9`) & East (`x=38..45`) Parapet Curbs (`y=3..45`)
    for side_idx, (wx0, wx1) in enumerate(((2, 9), (38, 45))):
        is_west = (side_idx == 0)
        for y in range(8, 42):
            joint_y = (y % 8 == 0)
            for x in range(wx0 + 1, wx1):
                if joint_y:
                    cv.p(x, y, C("kuro", 1))
                elif x == wx0 + 1:
                    cv.p(x, y, C("stone", 5 if is_west else 4))
                elif x == wx1 - 1:
                    cv.p(x, y, C("kuro", 2))
                elif x == (wx0 + wx1) // 2 and 12 <= y <= 36 and (y % 2 == 0):
                    cv.p(x, y, C("pink", 3) if y < 24 else C("navy", 4))
                else:
                    cv.p(x, y, C("ibushi", 4 if x < (wx0 + wx1) // 2 else 3))

        # South-end parapet corner bollards (`y=35..45`) with violet sentinel braziers/gems
        cv.rect(wx0, 35, wx1, 45, C("kuro", 0))
        cv.rect(wx0 + 1, 36, wx1 - 1, 38, C("stone", 5))
        cv.hline(wx0 + 1, wx1 - 1, 39, C("cha", 5))
        fill_obsidian_ashlar(cv, wx0 + 1, 40, wx1 - 1, 44, course_h=3, block_w=5, seed=430 + side_idx)
        mcx = (wx0 + wx1) // 2
        cv.rect(mcx - 1, 37, mcx + 1, 38, C("pink", 4))
        cv.p(mcx, 37, C("white", 6))

    # Spark motes rising out of the abyss (`y=15..28`)
    for mx, my, mc in (
        (20, 17, C("white", 6)),
        (27, 19, C("pink", 5)),
        (22, 24, C("pink", 4)),
        (26, 28, C("orange", 5)),
    ):
        cv.p(mx, my, mc)

    return cv


# ==============================================================================
# 5. `hg-f18-dng-cracked-pillar-ruin` (2x3 = 32x48px, tall_furniture)
#    부서진 고대 신전 석주 — 32x48 shattered fluted obsidian-granite column in
#    3/4 view showing broken stone cross-section top plane, glowing mana fissures,
#    and fallen rubble at base.
# ==============================================================================
def build_cracked_pillar_ruin() -> Canvas:
    cv = Canvas(32, 48)

    draw_contact_shadow(cv, 1, 37, 30, 46)

    # ------------------------------------------------------------------
    # A. Molded Square Obsidian-Granite Plinth Base (`x=5..25, y=32..43`)
    # ------------------------------------------------------------------
    cv.rect(5, 34, 25, 43, C("kuro", 0))
    # 3/4 plinth top torus/chamfer (`y=33..36`)
    cv.hline(6, 24, 33, C("kuro", 0))
    cv.hline(6, 24, 34, C("stone", 5))
    cv.hline(6, 24, 35, C("ibushi", 4))
    cv.hline(6, 24, 36, C("cha", 5))
    # Plinth front elevation (`y=37..42`)
    fill_obsidian_ashlar(cv, 6, 37, 24, 42, course_h=3, block_w=6, seed=501, bright_bias=1)
    cv.vline(6, 34, 42, C("stone", 5))
    cv.vline(24, 34, 42, C("kuro", 1))

    # ------------------------------------------------------------------
    # B. Fluted Obsidian-Granite Column Shaft (`x=7..23, y=10..34`)
    # ------------------------------------------------------------------
    # Diagonal fracture cut across top of shaft: higher on left (`y~7`), sheared lower on right (`y~15`)
    def fracture_top_y(x: int) -> int:
        base = 7 + (x - 7) * 0.45
        jag = (-1 if x in (11, 12, 18) else (1 if x in (14, 15, 21) else 0))
        return int(round(base + jag))

    for x in range(7, 24):
        yt = fracture_top_y(x) + 5  # vertical fluted face starts below 3/4 broken cross-section
        for y in range(yt, 34):
            if x in (7, 23):
                cv.p(x, y, C("kuro", 0))
                continue
            # Cylindrical shading + 5 vertical flutes across x=8..22
            rel = x - 8  # 0..14
            is_ridge = rel in (0, 3, 6, 9, 12, 14)
            if rel <= 3:
                col = C("stone", 5) if is_ridge else C("ibushi", 4)
            elif rel <= 8:
                col = C("ibushi", 4) if is_ridge else C("kawara", 3)
            elif rel <= 11:
                col = C("kawara", 3) if is_ridge else C("kuro", 2)
            else:
                col = C("kuro", 2) if is_ridge else C("kuro", 1)
            # Horizontal drum joint at y=24
            if y == 24:
                col = C("kuro", 1 if rel < 10 else 0)
            cv.p(x, y, col)

    # Collar molding at bottom of column shaft (`x=6..24, y=32..33`)
    cv.hline(6, 24, 32, C("kuro", 0))
    cv.hline(7, 23, 33, C("ibushi", 5))

    # ------------------------------------------------------------------
    # C. Jagged 3/4 Broken Stone Cross-Section Top Plane (`x=7..23, y=5..19`)
    #    Clearly visible angled top cross-section with glowing cyan-violet mana core!
    # ------------------------------------------------------------------
    for x in range(7, 24):
        yt = fracture_top_y(x)
        yb = yt + 5
        cv.p(x, yt - 1, C("kuro", 0))
        for y in range(yt, yb + 1):
            if x in (7, 23):
                cv.p(x, y, C("kuro", 0))
            elif y == yb:
                # Jagged front rim lip of the broken cross-section
                cv.p(x, y, C("stone", 6 if x < 15 else 4))
            else:
                # Rough fractured interior granite & glowing central mana conduit!
                d_core = math.hypot((x - 15.0) / 3.2, (y - (yt + 2.2)) / 2.0)
                if d_core <= 0.55:
                    cv.p(x, y, C("white", 6))
                elif d_core <= 1.05:
                    cv.p(x, y, C("glass", 6 if x <= 15 else 5))
                elif d_core <= 1.45:
                    cv.p(x, y, C("blue", 4) if (x + y) % 2 == 0 else C("pink", 4))
                else:
                    n = _hnoise(x, y, 509)
                    cv.p(x, y, C("stone", 5 if (n % 3 == 0) else 4) if x < 17 else C("ibushi", 3))

    # Jagged Glowing Cyan & Violet Mana Fissures Cracking Down the Shaft (`y=13..32`)
    fissure_pts = [
        (15, 13, "white", 6),
        (15, 14, "glass", 6),
        (14, 15, "glass", 5),
        (14, 16, "teal", 5),
        (13, 17, "glass", 6),
        (14, 18, "blue", 5),
        (15, 19, "pink", 4),
        (16, 20, "glass", 5),
        (16, 21, "white", 6),
        (17, 22, "blue", 5),
        (17, 23, "teal", 4),
        (18, 25, "pink", 4),
        (18, 26, "blue", 4),
        (19, 27, "glass", 5),
        (12, 19, "pink", 4),
        (11, 20, "navy", 4),
        (11, 21, "glass", 4),
    ]
    for fx, fy, rmp, idx in fissure_pts:
        cv.p(fx, fy, C(rmp, idx))
        if cv.get(fx + 1, fy) != C("kuro", 0):
            cv.p(fx + 1, fy, C("kuro", 1))

    # ------------------------------------------------------------------
    # D. Fallen Shattered Fluted Drum & Angular Stone Rubble at Base (`y=35..46`)
    # ------------------------------------------------------------------
    # Tilted chipped fluted drum chunk on bottom-right (`x=18..30, y=36..45`)
    for y in range(36, 45):
        x0_d = 19 + (1 if y in (36, 44) else 0)
        x1_d = 29 - (2 if y == 36 else (1 if y in (37, 44) else 0))
        for x in range(x0_d, x1_d + 1):
            if x in (x0_d, x1_d) or y in (36, 44):
                cv.p(x, y, C("kuro", 0))
            elif y <= 39:
                # Fractured 3/4 top face of fallen drum with glowing mana vein
                if (x, y) in ((23, 38), (24, 39)):
                    cv.p(x, y, C("glass", 5))
                else:
                    cv.p(x, y, C("stone", 5 if y == 37 or x < 24 else 4))
            else:
                # Curved fluted side of fallen drum
                flute = (x % 2 == 0)
                cv.p(x, y, C("ibushi", 4 if flute else 2))

    # Angular rubble chunks on bottom-left (`x=2..13, y=39..45`)
    for rx0, ry0, rx1, ry1 in ((2, 40, 8, 44), (8, 42, 13, 45)):
        for y in range(ry0, ry1 + 1):
            for x in range(rx0, rx1 + 1):
                if (x == rx0 and y == ry0) or (x == rx1 and y == ry0):
                    continue
                if x in (rx0, rx1) or y in (ry0, ry1):
                    cv.p(x, y, C("kuro", 0))
                elif y == ry0 + 1:
                    cv.p(x, y, C("stone", 5 if x < (rx0 + rx1) // 2 else 4))
                else:
                    cv.p(x, y, C("kawara", 2))

    return cv


# ==============================================================================
# 6. `hg-f18-dng-stone-bridge-v` (3x5 = 48x80px, structure, place="ground")
#    심연 횡단 고대 석교 — 48x80 vertical 3/4 stone bridge span: outer columns
#    `dx=0` and `dx=2` have low carved stone parapets with mana lanterns, while
#    central lane `dx=1` is wide walkable flagstone deck.
# ==============================================================================
def build_stone_bridge_v() -> Canvas:
    cv = Canvas(48, 80)

    # ------------------------------------------------------------------
    # A. Abyssal Side Corbel Arches (`x=2..5` & `x=42..45`, `y=0..79`)
    #    Leaves `x=0..1` and `x=46..47` scalloped/transparent over the chasm
    #    except at heavy buttress piers (`y=2..15`, `y=33..46`, `y=64..77`)!
    # ------------------------------------------------------------------
    for y in range(80):
        # Corbel arch profile between piers (`y=16..32` and `y=47..63`)
        in_span1 = 16 <= y <= 32
        in_span2 = 47 <= y <= 63
        if in_span1:
            t = abs(y - 24.0) / 8.0
            inset = int(round(3.0 * (1.0 - t * t)))
        elif in_span2:
            t = abs(y - 55.0) / 8.0
            inset = int(round(3.0 * (1.0 - t * t)))
        else:
            inset = 0

        lx0 = 1 + inset
        rx1 = 46 - inset
        for x in range(lx0, rx1 + 1):
            if x in (lx0, rx1):
                cv.p(x, y, C("kuro", 0))
            elif x < 6:
                cv.p(x, y, C("kawara", 2 if (y % 4 != 0) else 1))
            elif x > 41:
                cv.p(x, y, C("kuro", 2 if (y % 4 != 0) else 1))

    # ------------------------------------------------------------------
    # B. Central Walkable Flagstone Deck (`dx=1` = `x=16..31`, full deck `x=13..34, y=0..79`)
    #    Low-contrast carved dungeon flagstones seamlessly tileable north-to-south!
    # ------------------------------------------------------------------
    for y in range(80):
        course = y // 8  # 10 courses of 8px = exact seamless wrap at y=0 / y=79!
        cy_in = y % 8
        stagger = 6 if (course % 2 == 1) else 0
        for x in range(13, 35):
            if x in (13, 34):
                # Recessed curb gutter + glowing cyan-blue mana guide line
                cv.p(x, y, C("blue", 3) if (y % 4 != 0) else C("glass", 4))
                continue
            cx_in = (x - 14 + stagger) % 10
            n = _hnoise(x, y % 80, 601)
            if cy_in == 0 or cx_in == 0:
                cv.p(x, y, C("flagstone", 1))
            elif cy_in == 1 and cx_in < 9:
                cv.p(x, y, C("flagstone", 4 if x < 28 else 3))
            elif cy_in == 7 or cx_in == 9:
                cv.p(x, y, C("flagstone", 2))
            else:
                rmp = "ibushi" if ((course + (x // 10)) % 2 == 0) else "flagstone"
                cv.p(x, y, C(rmp, 3 if (n % 4 != 0) else 4))

        # Subtle cast shadow of left parapet onto left edge of deck (`x=14`)
        cv.p(14, y, C("flagstone", 1) if (y % 8 == 0) else C("kawara", 2))

    # Subtle inlaid geometric diamond center-medallions on deck (`y=24` and `y=55`, flat low-contrast)
    for mcy in (24, 55):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                md = abs(dx) + abs(dy)
                if md == 3:
                    cv.p(23 + dx, mcy + dy, C("kawara", 3))
                elif md == 2:
                    cv.p(23 + dx, mcy + dy, C("blue", 3))

    # ------------------------------------------------------------------
    # C. Outer Carved Stone Parapets (`dx=0`: `x=5..12`, `dx=2`: `x=35..42`, `y=0..79`)
    # ------------------------------------------------------------------
    for side_idx, (px0, px1) in enumerate(((5, 12), (35, 42))):
        is_left = (side_idx == 0)
        for y in range(80):
            joint_y = (y % 8 == 0)
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    cv.p(x, y, C("kuro", 0))
                elif joint_y:
                    cv.p(x, y, C("kuro", 1))
                elif x == px0 + 1:
                    cv.p(x, y, C("stone", 5 if is_left else 4))
                elif x == px1 - 1:
                    cv.p(x, y, C("kawara", 2))
                elif x == (px0 + px1) // 2:
                    # Carved violet/cyan groove along top center of parapet coping
                    cv.p(x, y, C("navy", 4) if (y % 2 == 0) else C("kawara", 4))
                else:
                    cv.p(x, y, C("ibushi", 4 if x < (px0 + px1) // 2 else 3))

    # ------------------------------------------------------------------
    # D. Six Carved Buttress Piers with Glowing Cyan/Violet Mana Lanterns
    #    (`y_centers = 8, 39, 70` on both `dx=0` and `dx=2`)
    # ------------------------------------------------------------------
    for py0 in (3, 34, 65):
        py1 = py0 + 11
        for side_idx, (bx0, bx1) in enumerate(((3, 13), (34, 44))):
            is_left = (side_idx == 0)
            # Stone pier block (`bx0..bx1, py0+3..py1`)
            cv.rect(bx0, py0 + 3, bx1, py1, C("kuro", 0))
            cv.rect(bx0 + 1, py0 + 4, bx1 - 1, py0 + 6, C("stone", 5 if is_left else 4))
            cv.hline(bx0 + 1, bx1 - 1, py0 + 4, C("white", 4))
            cv.hline(bx0 + 1, bx1 - 1, py0 + 7, C("cha", 5))
            cv.rect(bx0 + 1, py0 + 8, bx1 - 1, py1 - 1, C("kawara", 3 if is_left else 2))

            # Wrought-iron & bronze 3/4 Mana Lantern mounted atop each pier (`py0-1 .. py0+5`)
            mcx = (bx0 + bx1) // 2
            # Pointed lantern cap (`py0-1 .. py0`)
            cv.hline(mcx - 1, mcx + 1, py0 - 1, C("kuro", 0))
            cv.hline(mcx - 2, mcx + 2, py0, C("cha", 6))
            # Glowing cyan-soul glass cage (`py0+1 .. py0+3`)
            cv.rect(mcx - 2, py0 + 1, mcx + 2, py0 + 4, C("kuro", 0))
            cv.rect(mcx - 1, py0 + 1, mcx + 1, py0 + 3, C("glass", 5))
            cv.p(mcx - 1, py0 + 1, C("white", 6))
            cv.p(mcx, py0 + 2, C("white", 6))
            cv.p(mcx + 1, py0 + 3, C("teal", 4))
            cv.hline(mcx - 2, mcx + 2, py0 + 4, C("cha", 5))

    return cv


# ==============================================================================
# 7. `hg-f18-dng-summoning-magic-circle` (4x4 = 64x64px, ground_deco, place="ground")
#    군주 소환 마법진 — 64x64 flat floor-inlaid concentric arcane summoning circle
#    with geometric star rings, glowing cyan/magenta mana conduits, and stone slab
#    inlays (ZERO readable text/letters, pure geometric glyphs).
# ==============================================================================
def build_summoning_magic_circle() -> Canvas:
    cv = Canvas(64, 64)
    cx, cy = 31.5, 31.5

    # ------------------------------------------------------------------
    # A. Floor-Inlaid Carved Obsidian Octagonal/Circular Medallion Slab (`r <= 29.5`)
    # ------------------------------------------------------------------
    for y in range(64):
        for x in range(64):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            # Subtle 8-fold octagram anchor tabs at cardinal + diagonal directions
            ang = math.atan2(dy, dx)
            spoke8 = abs(math.cos(4.0 * ang))
            outer_r = 28.4 + 1.5 * (spoke8**6)

            if r > outer_r + 1.0:
                continue
            if r >= outer_r - 0.1:
                cv.p(x, y, C("kuro", 0))
            elif r >= outer_r - 1.3:
                # 3/4 bevelled stone curb rim (sunlit top-left, shaded bottom-right)
                sun = (-dx - dy) > 0
                cv.p(x, y, C("ibushi", 5 if sun else 2))
            else:
                # Inlaid dark obsidian-slate floor slab with radial & concentric joints
                is_radial_joint = (
                    (abs(dx) < 0.55 or abs(dy) < 0.55 or abs(abs(dx) - abs(dy)) < 0.65)
                    and r > 9.0
                )
                n = _hnoise(x, y, 701)
                if is_radial_joint:
                    cv.p(x, y, C("kuro", 0))
                else:
                    rmp = "kawara" if ((int(r) // 6 + (n % 2)) % 2 == 0) else "kuro"
                    cv.p(x, y, C(rmp, 2 if (n % 4 == 0) else 1))

    # ------------------------------------------------------------------
    # B. Concentric Glowing Cyan & Magenta Arcane Conduit Rings + Pure Geometric Glyphs
    # ------------------------------------------------------------------
    for y in range(3, 61):
        for x in range(3, 61):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            # Outer double cyan conduit ring (`r = 24.5` and `r = 20.5`)
            if 24.1 <= r <= 25.1:
                cv.p(x, y, C("glass", 6 if (x + y) % 3 == 0 else 5))
            elif 20.0 <= r <= 21.0:
                cv.p(x, y, C("blue", 5 if (x + y) % 2 == 0 else 4))
            # Middle magenta/violet containment ring (`r = 13.8`)
            elif 13.3 <= r <= 14.3:
                cv.p(x, y, C("pink", 4 if (x + y) % 2 == 0 else 3))
            # Inner golden-bronze clasp ring (`r = 7.5`)
            elif 7.0 <= r <= 8.0:
                cv.p(x, y, C("orange", 5) if (-dx - dy > 0) else C("cha", 5))

    # Pure Geometric Star-of-8 (Octagram: Upright Square + 45-deg Diamond) inside `r=20.5`
    # Square 1: vertices at `(+/-14, +/-14)` -> lines `|x - cx| = 14` and `|y - cy| = 14`
    cv.frame(18, 18, 45, 45, C("glass", 5))
    cv.frame(19, 19, 44, 44, C("blue", 3))
    # Square 2 (45-deg Diamond): vertices at `(31.5, 11.5)`, `(51.5, 31.5)`, `(31.5, 51.5)`, `(11.5, 31.5)`
    for y in range(11, 53):
        for x in range(11, 53):
            md = abs(x - cx) + abs(y - cy)
            if 19.3 <= md <= 20.3:
                cv.p(x, y, C("pink", 4))
            elif 18.5 <= md < 19.3:
                cv.p(x, y, C("navy", 4))

    # 8 Radial Mana Conduits connecting outer nodes to central core
    for step in range(8, 25):
        # Cardinal cyan conduits
        for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            px = int(round(cx + sx * step))
            py = int(round(cy + sy * step))
            cv.p(px, py, C("glass", 6 if step % 3 == 0 else 4))
        # Diagonal violet-magenta conduits
        diag_s = int(round(step * 0.7071))
        if 6 <= diag_s <= 17:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cv.p(int(round(cx + sx * diag_s)), int(round(cy + sy * diag_s)), C("pink", 4))

    # 16 Pure Geometric Diamond/Dot Nodes in the outer ring band (`r = 22.5`, ZERO letters/numbers!)
    for i in range(16):
        ang = i * (math.pi / 8.0)
        nx = int(round(cx + 22.5 * math.cos(ang)))
        ny = int(round(cy + 22.5 * math.sin(ang)))
        if i % 2 == 0:
            # 3x3 diamond crystal node (alternating cyan and magenta)
            is_cardinal = (i % 4 == 0)
            core_c = C("white", 6)
            rim_c = C("glass", 5) if is_cardinal else C("pink", 4)
            cv.p(nx, ny, core_c)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.p(nx + ox, ny + oy, rim_c)
        else:
            # Single symmetrical golden/teal pip dot!
            cv.p(nx, ny, C("orange", 5) if (i % 4 == 1) else C("teal", 5))

    # Central Sovereign Core Seal (`r < 7.0`) — Concentric Octagonal Star Gem
    for y in range(25, 39):
        for x in range(25, 39):
            dx = abs(x - cx)
            dy = abs(y - cy)
            r = math.hypot(dx, dy)
            md = dx + dy
            if r <= 6.8:
                if md <= 2.2:
                    cv.p(x, y, C("white", 6))
                elif md <= 4.0:
                    cv.p(x, y, C("glass", 6))
                elif dx < 1.2 or dy < 1.2:
                    cv.p(x, y, C("teal", 5))
                elif r <= 5.5:
                    cv.p(x, y, C("pink", 4))
                else:
                    cv.p(x, y, C("navy", 3))

    return cv


# ==============================================================================
# 8. `hg-f18-dng-chained-titan-sword` (3x4 = 48x64px, landmark)
#    사슬에 봉인된 거신 대검 — 48x64 colossal ancient greatsword plunged diagonally
#    into a cracked obsidian altar slab, bound by heavy iron chains and pulsing
#    blue/violet mana crystals.
# ==============================================================================
def build_chained_titan_sword() -> Canvas:
    cv = Canvas(48, 64)

    draw_contact_shadow(cv, 2, 54, 45, 62)

    # ------------------------------------------------------------------
    # A. Stepped Cracked 3/4 Obsidian Altar Pedestal (`x=3..44, y=38..60`)
    # ------------------------------------------------------------------
    # Lower stepped altar plinth (`x=3..44, y=50..60`)
    for y in range(38, 61):
        for x in range(3, 45):
            # Octagonal chamfered 3/4 altar silhouette
            dx = abs(x - 23.5)
            if y < 48:
                # 3/4 Top slab of altar (`y=38..47`)
                dy_top = abs(y - 43.0)
                if dx + dy_top * 1.8 > 23.5 or dx > 19.5:
                    continue
                if dx + dy_top * 1.8 >= 22.0 or dx >= 18.5 or y == 38:
                    cv.p(x, y, C("kuro", 0))
                elif y == 39:
                    cv.p(x, y, C("stone", 5 if x < 28 else 4))
                else:
                    n = _hnoise(x, y, 801)
                    cv.p(x, y, C("ibushi", 4 if (x < 24 and n % 3 != 0) else 3))
            else:
                # Vertical front faces of stepped obsidian altar (`y=48..60`)
                max_dx = 19.5 if y < 54 else 21.0
                if dx > max_dx:
                    continue
                if dx >= max_dx - 0.8 or y in (48, 54, 60):
                    cv.p(x, y, C("kuro", 0))
                elif y in (49, 55):
                    cv.p(x, y, C("ibushi", 5 if x < 26 else 3))
                else:
                    joint = ((x + (4 if y >= 54 else 0)) % 7 == 0)
                    cv.p(x, y, C("kuro", 1) if joint else C("kawara", 3 if x < 24 else 2))

    # Molten Blue & Violet Impact Crater + Radiating Fissures on Altar Top (`cx=25, cy=44`)
    for y in range(39, 49):
        for x in range(11, 38):
            d = math.hypot((x - 25.0) / 6.5, (y - 44.0) / 3.0)
            if d <= 0.55:
                cv.p(x, y, C("white", 6))
            elif d <= 0.92:
                cv.p(x, y, C("glass", 6 if (x + y) % 2 == 0 else 5))
            elif d <= 1.22:
                cv.p(x, y, C("blue", 4) if x < 25 else C("pink", 4))
    # Jagged glowing fissures running down altar front (`y=48..58`)
    for fx, fy, col in (
        (23, 48, C("glass", 6)),
        (22, 49, C("glass", 5)),
        (22, 50, C("blue", 5)),
        (21, 51, C("teal", 4)),
        (28, 48, C("pink", 4)),
        (29, 49, C("pink", 4)),
        (30, 50, C("navy", 4)),
    ):
        cv.p(fx, fy, col)

    # Flanking Pulsing Mana Crystal Clusters (`left=cyan/blue`, `right=violet/pink`)
    draw_mana_crystal_cluster(cv, 11, 45, 9, violet=False)
    draw_mana_crystal_cluster(cv, 15, 47, 6, violet=True)
    draw_mana_crystal_cluster(cv, 36, 45, 10, violet=True)
    draw_mana_crystal_cluster(cv, 32, 47, 7, violet=False)

    # ------------------------------------------------------------------
    # B. Colossal Diagonal Ancient Titan Greatsword (`y=2..45`)
    #    Axis runs from Pommel `(18.0, 3.0)` -> Guard `(20.8, 16.5)` -> Crater `(25.5, 44.5)`
    # ------------------------------------------------------------------
    ux, uy = 0.165, 0.986  # unit vector along sword axis
    nx, ny = 0.986, -0.165  # unit normal across blade width
    ox, oy = 18.0, 3.0

    for y in range(1, 46):
        for x in range(6, 42):
            rx, ry = x - ox, y - oy
            s = rx * ux + ry * uy  # axial coordinate: 0..42
            w = rx * nx + ry * ny  # lateral coordinate across sword

            # 1) Faceted Pommel (`0.0 <= s < 4.5`)
            if 0.0 <= s < 4.5:
                hw = 3.2 - abs(s - 2.2) * 0.65
                if abs(w) <= hw + 0.8:
                    if abs(w) >= hw - 0.3 or s < 0.8:
                        cv.p(x, y, C("cha", 0))
                    elif abs(w) < 1.1 and 1.3 <= s <= 3.1:
                        cv.p(x, y, C("glass", 6))
                    else:
                        cv.p(x, y, C("orange", 5) if w < 0 else C("cha", 5))

            # 2) Wrapped Two-Handed Grip (`4.5 <= s < 12.2`)
            elif 4.5 <= s < 12.2:
                if abs(w) <= 2.3:
                    if abs(w) >= 1.5:
                        cv.p(x, y, C("kuro", 0))
                    else:
                        wrap = int(s * 1.2) % 2 == 0
                        cv.p(x, y, C("brick", 4 if w < 0 else 2) if wrap else C("cha", 5))

            # 3) Sweeping Horned Monarch Crossguard (`12.2 <= s < 16.8`)
            elif 12.2 <= s < 16.8:
                # Winged crossguard flares slightly upward toward tips (`|w| <= 12.5`)
                s_adj = s + abs(w) * 0.16
                if 12.6 <= s_adj <= 16.8 and abs(w) <= 12.5:
                    if abs(w) >= 11.4 or s_adj <= 13.3 or s_adj >= 16.1:
                        cv.p(x, y, C("cha", 0))
                    elif abs(w) <= 2.4:
                        # Central sovereign violet-crimson guard jewel!
                        cv.p(x, y, C("white", 6) if abs(w) < 0.9 else C("pink", 4))
                    else:
                        cv.p(x, y, C("orange", 5) if (w < 0 and s_adj < 14.8) else C("cha", 6 if w < 0 else 4))

            # 4) Colossal Broad Fuller Greatsword Blade (`16.5 <= s <= 42.0`)
            elif 16.5 <= s <= 42.0:
                # Blade width = 5.6 half-width with ricasso notches near s=19, tapering slightly near altar crater
                notch = 0.9 if (18.5 <= s <= 20.5) else 0.0
                taper = max(0.0, (s - 34.0) * 0.25)
                hw = 5.6 - notch - taper
                if abs(w) <= hw + 0.7:
                    if abs(w) >= hw - 0.35:
                        cv.p(x, y, C("steel", 0))
                    elif abs(w) <= 1.35:
                        # Deep dark fuller blood-groove inlaid with glowing cyan rune-diamonds!
                        is_rune = (int(round(s)) in (21, 25, 29, 33, 37)) and abs(w) < 0.9
                        if is_rune:
                            cv.p(x, y, C("white", 6) if int(round(s)) in (25, 33) else C("glass", 6))
                        else:
                            cv.p(x, y, C("kawara", 2 if w < 0 else 1))
                    elif w < -1.35:
                        # Sunlit left bevel of colossal steel blade!
                        cv.p(x, y, C("white", 5) if w < -hw + 1.8 else C("steel", 6))
                    else:
                        # Shaded right bevel of colossal steel blade!
                        cv.p(x, y, C("steel", 4 if w < hw - 1.8 else 3))

    # ------------------------------------------------------------------
    # C. Heavy Iron Sealing Chains Binding the Greatsword to Four Altar Anchor Rings
    # ------------------------------------------------------------------
    def draw_heavy_chain(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            t = i / max(1, steps)
            sag = math.sin(t * math.pi) * 1.4
            cx_i = int(round(x0 + (x1 - x0) * t))
            cy_i = int(round(y0 + (y1 - y0) * t + sag))
            link_hi = (i % 3 != 0)
            cv.p(cx_i, cy_i + 1, C("kuro", 0))
            cv.p(cx_i, cy_i - 1, C("steel", 1))
            cv.p(cx_i, cy_i, C("steel", 6 if (i % 3 == 1) else (4 if link_hi else 2)))

    # Anchor rings on altar corners
    for ax, ay in ((6, 44), (41, 44), (8, 50), (39, 50)):
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, C("kuro", 0))
        cv.p(ax, ay, C("cha", 6))

    # Taut outer suspension chains from crossguard wings to altar corner bollards + X-chains!
    draw_heavy_chain(6, 44, 12, 18)
    draw_heavy_chain(41, 44, 30, 16)
    draw_heavy_chain(8, 50, 26, 27)
    draw_heavy_chain(39, 50, 19, 25)
    # Chain wrap collars around blade (`y=25..27` and `y=33..35`)
    for wy, wx0, wx1 in ((26, 17, 27), (34, 19, 29)):
        for x in range(wx0, wx1 + 1):
            cv.p(x, wy - 1, C("kuro", 0))
            cv.p(x, wy, C("steel", 6 if x % 2 == 0 else 3))
            cv.p(x, wy + 1, C("kuro", 0))

    return cv


# ==============================================================================
# 9. `hg-f18-dng-soul-brazier-trio` (3x2 = 48x32px, low_furniture)
#    푸른 영혼 불꽃 화로대 — 48x32 wrought-iron & obsidian ceremonial brazier stand
#    holding three bowls of roaring cyan-violet soul fire with visible bowl rims
#    in 3/4 view.
# ==============================================================================
def build_soul_brazier_trio() -> Canvas:
    cv = Canvas(48, 32)

    draw_contact_shadow(cv, 2, 26, 45, 31)

    # ------------------------------------------------------------------
    # A. Ceremonial Obsidian & Wrought-Iron Stand Frame (`x=3..44, y=19..29`)
    # ------------------------------------------------------------------
    # Low carved obsidian plinth bar (`x=4..43, y=25..29`)
    cv.rect(4, 25, 43, 29, C("kuro", 0))
    cv.hline(5, 42, 26, C("ibushi", 5))
    cv.hline(5, 42, 27, C("kawara", 3))
    cv.hline(5, 42, 28, C("kuro", 2))
    # Bronze clawed iron feet (`x=5..8`, `x=22..25`, `x=39..42`)
    for fx in (5, 22, 39):
        cv.rect(fx, 27, fx + 3, 30, C("kuro", 0))
        cv.hline(fx + 1, fx + 2, 28, C("cha", 6))
        cv.hline(fx + 1, fx + 2, 29, C("cha", 4))

    # Wrought-iron horizontal crossbar & gothic arches linking the 3 braziers (`y=20..25`)
    cv.rect(7, 21, 40, 23, C("kuro", 0))
    cv.hline(8, 39, 22, C("steel", 4))
    for rx in (12, 17, 30, 35):
        cv.p(rx, 22, C("orange", 5))
        cv.vline(rx, 23, 25, C("steel", 2))

    # ------------------------------------------------------------------
    # B. Three 3/4 Ceremonial Iron Brazier Bowls + Visible Elliptical Rims + Embers
    #    Left (`cx=10, ry_rim=16`), Center Elevated (`cx=23.5, ry_rim=14`), Right (`cx=37, ry_rim=16`)
    # ------------------------------------------------------------------
    bowls = [
        (10.0, 16, 6.2),
        (23.5, 14, 7.2),
        (37.0, 16, 6.2),
    ]
    for bcx, rim_y, brx in bowls:
        ix0 = int(round(bcx - brx))
        ix1 = int(round(bcx + brx))
        # Supporting wrought-iron stem under bowl (`rim_y+5 .. 26`)
        scx = int(round(bcx))
        cv.rect(scx - 2, rim_y + 5, scx + 2, 25, C("kuro", 0))
        cv.vline(scx - 1, rim_y + 5, 25, C("steel", 5))
        cv.vline(scx, rim_y + 5, 25, C("steel", 3))
        cv.hline(scx - 2, scx + 2, 24, C("cha", 5))

        # Rounded 3/4 iron cauldron belly (`y = rim_y+1 .. rim_y+6`)
        for y in range(rim_y + 1, rim_y + 7):
            t = (y - rim_y) / 6.0
            hw = brx * math.sqrt(max(0.15, 1.0 - 0.65 * (t * t)))
            bx0 = int(round(bcx - hw))
            bx1 = int(round(bcx + hw))
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1) or y == rim_y + 6:
                    cv.p(x, y, C("kuro", 0))
                elif y == rim_y + 3:
                    # Gilded bronze rib + rivets around brazier bowl
                    cv.p(x, y, C("orange", 5) if (x - bx0) % 3 == 1 else C("cha", 5))
                else:
                    rel = (x - bcx) / max(1.0, hw)
                    if rel < -0.35:
                        cv.p(x, y, C("steel", 5))
                    elif rel < 0.25:
                        cv.p(x, y, C("steel", 3))
                    else:
                        cv.p(x, y, C("steel", 1))

        # Clearly Visible 3/4 Elliptical Bowl Rim (`cx=bcx, cy=rim_y, rx=brx, ry=2.6`)
        # showing glowing cyan-violet soul coals inside the open top!
        for y in range(rim_y - 2, rim_y + 3):
            for x in range(ix0 - 1, ix1 + 2):
                dx = (x - bcx) / brx
                dy = (y - rim_y) / 2.5
                r = math.hypot(dx, dy)
                if r > 1.12:
                    continue
                if r >= 0.92:
                    cv.p(x, y, C("kuro", 0))
                elif r >= 0.70:
                    # Sunlit 3/4 iron/bronze bowl lip!
                    cv.p(x, y, C("cha", 6) if dy > 0 else C("steel", 6 if dx < 0 else 4))
                else:
                    # Glowing cyan-white & violet soul-coals brimming inside bowl top!
                    cv.p(x, y, C("white", 6) if r < 0.35 else C("teal", 5 if (x + y) % 2 == 0 else 4))

    # ------------------------------------------------------------------
    # C. Roaring Multi-Tongued Cyan-Violet Soul Flames (`y=1..16`)
    # ------------------------------------------------------------------
    flame_specs = [
        (10.0, 15, 11, 5.2, 91),
        (23.5, 13, 12, 6.2, 97),
        (37.0, 15, 11, 5.2, 103),
    ]
    for bcx, base_y, fh, fw, fseed in flame_specs:
        for dy in range(fh + 1):
            y = base_y - dy
            if y < 1:
                continue
            t = dy / float(fh)
            # Multi-tongue swaying soul-flame silhouette
            sway = math.sin(t * 4.2 + fseed) * 1.1
            hw = fw * (1.0 - (t**1.25) * 0.85)
            fx0 = int(round(bcx + sway - hw - 1))
            fx1 = int(round(bcx + sway + hw + 1))
            for x in range(fx0, fx1 + 1):
                u = abs(x - (bcx + sway)) / max(0.8, hw)
                # Carve twin side flame-tongues near upper half
                tongue_dip = (0.42 < t < 0.75) and (0.48 < u < 0.72)
                if u > 1.05 or tongue_dip:
                    continue
                if u >= 0.82 or dy == fh:
                    # Outer eerie violet-indigo soul aura contour (never #000000!)
                    cv.p(x, y, C("navy", 2 if t > 0.6 else 3))
                elif u >= 0.58:
                    # Violet-magenta / deep sapphire outer flame
                    cv.p(x, y, C("pink", 4) if ((x + y) % 3 == 0) else C("blue", 4))
                elif u >= 0.30:
                    # Luminous cyan-teal soul flame body
                    cv.p(x, y, C("glass", 6) if t < 0.45 else C("teal", 5))
                else:
                    # Blazing white-hot soul core
                    cv.p(x, y, C("white", 6) if t < 0.65 else C("glass", 6))

    # Floating cyan & violet soul-sparks above the 3 bowls (`y=1..5`)
    for sx, sy, sc in (
        (8, 3, C("teal", 5)),
        (13, 2, C("pink", 4)),
        (21, 1, C("white", 6)),
        (26, 2, C("glass", 6)),
        (35, 2, C("teal", 5)),
        (40, 4, C("pink", 4)),
    ):
        cv.p(sx, sy, sc)

    return cv


# ==============================================================================
# 10. `hg-f18-dng-sarcophagus-monarch` (3x2 = 48x32px, low_furniture)
#     고대 군주의 석관 — 48x32 heavy 3/4 stone sarcophagus with sculpted
#     knight-crest lid top plane, golden clasps, and glowing purple mana seam
#     under the slightly shifted lid.
# ==============================================================================
def build_sarcophagus_monarch() -> Canvas:
    cv = Canvas(48, 32)

    draw_contact_shadow(cv, 1, 25, 46, 31)

    # ------------------------------------------------------------------
    # A. Stepped Obsidian Plinth & Carved Sarcophagus Chest (`x=3..43, y=15..29`)
    # ------------------------------------------------------------------
    # Plinth base (`x=3..44, y=25..29`)
    cv.rect(3, 25, 44, 29, C("kuro", 0))
    cv.hline(4, 43, 26, C("ibushi", 5))
    cv.hline(4, 43, 27, C("kawara", 3))
    cv.hline(4, 43, 28, C("kuro", 2))

    # Main Coffin Chest (`x=4..42, y=15..25`)
    cv.rect(4, 15, 42, 25, C("kuro", 0))
    fill_obsidian_ashlar(cv, 5, 16, 41, 24, course_h=4, block_w=7, seed=1001, bright_bias=1)

    # Three Recessed Gothic Relief Panels along the South Front Face (`y=18..24`)
    for px0, px1 in ((8, 16), (19, 27), (30, 38)):
        cv.frame(px0, 18, px1, 24, C("kuro", 0))
        cv.rect(px0 + 1, 19, px1 - 1, 23, C("kawara", 1))
        mcx = (px0 + px1) // 2
        cv.hline(px0 + 2, px1 - 2, 21, C("kawara", 4))
        cv.p(mcx, 20, C("pink", 4))
        cv.p(mcx, 21, C("white", 5))

    # Heavy Antique-Gold Clasps on Chest Corners & Broken Seal Straps (`x=5..7`, `x=17..18`, `x=28..29`, `x=40..42`)
    for gx in (5, 17, 28, 40):
        cv.rect(gx, 17, gx + 1, 25, C("cha", 0))
        cv.vline(gx, 18, 24, C("orange", 5 if gx < 30 else 4))
        cv.vline(gx + 1, 18, 24, C("cha", 5))

    # ------------------------------------------------------------------
    # B. Glowing Purple-Magenta Mana Seam Peeking Out Under the Shifted Lid!
    #    The lid (`x=6..45, y=4..16`) is shifted +2px right & +1px forward,
    #    exposing the dark interior gap at left (`x=5..8, y=12..16`) and
    #    a blazing purple mana seam all along `y=16..17`!
    # ------------------------------------------------------------------
    # Open dark interior crack at top-left where lid slid right (`x=4..9, y=9..16`)
    cv.rect(4, 9, 9, 16, C("kuro", 0))
    cv.rect(5, 10, 8, 15, C("navy", 1))
    cv.vline(6, 11, 15, C("pink", 5))
    cv.vline(7, 10, 15, C("white", 6))
    cv.p(5, 13, C("pink", 4))

    # Glowing purple/violet mana seam radiating from beneath the shifted lid (`x=5..42, y=16..17`)
    for x in range(5, 43):
        bright = (x < 22) or (x % 3 == 0)
        cv.p(x, 16, C("white", 6) if x in (7, 8, 14, 23) else C("pink", 5 if bright else 4))
        cv.p(x, 17, C("navy", 4) if (x % 2 == 0) else C("pink", 3))

    # ------------------------------------------------------------------
    # C. Slightly Shifted Heavy 3/4 Stone Lid (`x=7..45, y=4..15`)
    #    with Sculpted Knight-Crest Top Plane (`y=5..13` = 9px tall 3/4 top surface!)
    # ------------------------------------------------------------------
    cv.rect(7, 4, 45, 15, C("kuro", 0))
    # Chamfered 3/4 Lid Top Surface (`x=8..44, y=5..13`)
    for y in range(5, 14):
        for x in range(8, 45):
            if y == 5 or x == 8:
                cv.p(x, y, C("stone", 5 if x < 34 else 4))
            elif y == 13 or x == 44:
                cv.p(x, y, C("ibushi", 2))
            else:
                cv.p(x, y, C("ibushi", 4 if y < 10 else 3))

    # Lid front overhang bevel (`x=8..44, y=14`) + shifted golden lid clasps (`x=19..20`, `x=30..31`)
    cv.hline(8, 44, 14, C("kawara", 4))
    for lx in (9, 19, 30, 42):
        cv.rect(lx, 13, lx + 1, 15, C("orange", 5))
        cv.p(lx + 1, 14, C("cha", 5))

    # Sculpted High-Relief Knight-Crest (Shield + Sovereign Sword + Winged Helm) on Lid Top (`x=12..40, y=6..12`)
    # Recessed dark border around top effigy panel
    cv.frame(11, 6, 41, 12, C("kawara", 2))
    # Horizontal greatsword relief running from hilt (`x=13..18`) across shield (`x=21..31`) to tip (`x=39`)
    cv.hline(14, 39, 9, C("white", 5))
    cv.hline(14, 38, 10, C("stone", 3))
    # Crossguard (`x=17..18, y=7..11`) & golden pommel (`x=13, y=9`)
    cv.vline(17, 7, 11, C("orange", 5))
    cv.vline(18, 7, 11, C("cha", 5))
    cv.p(13, 9, C("orange", 5))

    # Carved Heraldic Knight Shield + Crowned Helm Relief centered at `x=23..32, y=6..12`
    for y in range(6, 13):
        for x in range(23, 33):
            dx = abs(x - 27.5)
            dy = abs(y - 9.0)
            if dx <= 4.5 - max(0.0, (dy - 1.5) * 1.2):
                if dx >= 3.3 or y in (6, 12):
                    cv.p(x, y, C("cha", 6 if y <= 9 else 4))
                else:
                    cv.p(x, y, C("stone", 6 if y <= 8 else 5))
    # Glowing cyan-violet monarch gem set into the center of the shield crest (`27..28, 9`)
    cv.p(27, 9, C("white", 6))
    cv.p(28, 9, C("glass", 5))
    cv.p(27, 8, C("orange", 5))

    return cv


# ==============================================================================
# 11. `hg-f18-dng-gargoyle-sentinel` (2x3 = 32x48px, tall_furniture)
#     석조 가고일 파수꾼 석상 — 32x48 menacing winged stone gargoyle sentinel
#     crouched atop a carved dungeon plinth in 3/4 top-down view, glowing
#     ruby/amber eyes, folded stone wings.
# ==============================================================================
def build_gargoyle_sentinel() -> Canvas:
    cv = Canvas(32, 48)

    draw_contact_shadow(cv, 3, 41, 29, 47)

    # ------------------------------------------------------------------
    # A. Carved Dungeon Obsidian-Granite Plinth (`x=5..26, y=29..45`)
    # ------------------------------------------------------------------
    # Plinth base step (`x=4..27, y=41..45`)
    cv.rect(4, 41, 27, 45, C("kuro", 0))
    cv.hline(5, 26, 42, C("ibushi", 5))
    cv.hline(5, 26, 43, C("kawara", 3))
    cv.hline(5, 26, 44, C("kuro", 2))

    # Plinth shaft (`x=6..25, y=33..41`) + 3/4 Top Cornice Ledge (`x=5..26, y=29..33`)
    cv.rect(6, 33, 25, 41, C("kuro", 0))
    fill_obsidian_ashlar(cv, 7, 34, 24, 40, course_h=4, block_w=6, seed=1101, bright_bias=1)
    # Recessed dark shield niche on plinth front (`x=11..20, y=35..40`) with violet gem
    cv.frame(11, 35, 20, 40, C("kuro", 0))
    cv.rect(12, 36, 19, 39, C("kawara", 1))
    cv.rect(15, 37, 16, 38, C("pink", 4))
    cv.p(15, 37, C("white", 5))

    # 3/4 Top Cornice Cap (`x=5..26, y=29..33`)
    cv.rect(5, 29, 26, 33, C("kuro", 0))
    cv.hline(6, 25, 30, C("stone", 5))
    cv.hline(6, 25, 31, C("ibushi", 4))
    cv.hline(6, 25, 32, C("cha", 5))

    # ------------------------------------------------------------------
    # B. Folded Bat-Like Stone Wings Framing the Crouched Gargoyle (`x=2..29, y=3..28`)
    # ------------------------------------------------------------------
    for side in (-1, 1):
        is_left = (side < 0)
        for y in range(3, 29):
            t = (y - 3) / 25.0
            # Wing arches out from shoulder (`y=3..9`) then sweeps down inward (`y=10..28`)
            outer_span = 13.5 * math.sin(min(1.0, t * 1.35) * math.pi * 0.72) + 4.5
            inner_span = 5.5 if y > 9 else (2.5 + (9 - y) * 0.5)
            xa = int(round(15.5 + side * inner_span))
            xb = int(round(15.5 + side * outer_span))
            x0, x1 = min(xa, xb), max(xa, xb)
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (3, 28):
                    cv.p(x, y, C("kuro", 0))
                elif y <= 6:
                    # Sunlit 3/4 upper stone wing-ridge & clawed wing-thumb!
                    cv.p(x, y, C("stone", 6 if is_left else 5))
                else:
                    # Ribbed bat-wing stone membrane
                    rib = ((x + y * side) % 4 == 0)
                    if is_left:
                        cv.p(x, y, C("stone", 5) if rib else C("ibushi", 4 if y < 18 else 3))
                    else:
                        cv.p(x, y, C("ibushi", 4) if rib else C("kawara", 2 if y > 16 else 3))

        # Clawed stone wing-thumb spike at top peak (`x=8` and `x=23`, `y=2..4`)
        tx = 8 if is_left else 23
        cv.p(tx, 2, C("kuro", 0))
        cv.p(tx, 3, C("white", 5) if is_left else C("stone", 5))

    # ------------------------------------------------------------------
    # C. Crouched Muscular Stone Torso, Haunches, Grasping Talons & Tail (`y=11..33`)
    # ------------------------------------------------------------------
    for y in range(13, 30):
        hw = 6 if y < 22 else 7
        for x in range(16 - hw, 16 + hw):
            if x in (16 - hw, 15 + hw):
                cv.p(x, y, C("kuro", 0))
            else:
                # Sculpted stone pectoral & abdominal plates + crouched knees
                rel = x - 15.5
                if y in (19, 23) and abs(rel) < 4.2:
                    cv.p(x, y, C("kuro", 2))
                elif abs(rel) < 0.8 and 16 <= y <= 25:
                    cv.p(x, y, C("kawara", 2))
                elif rel < -1.5:
                    cv.p(x, y, C("stone", 5 if y < 21 else 4))
                elif rel < 2.0:
                    cv.p(x, y, C("ibushi", 4 if y < 20 else 3))
                else:
                    cv.p(x, y, C("kawara", 3 if y < 19 else 2))

    # Four Heavy Stone Talons Gripping Over the Front Cornice Ledge (`y=28..33`)
    for tx0 in (8, 12, 17, 21):
        cv.rect(tx0, 28, tx0 + 2, 32, C("kuro", 0))
        cv.vline(tx0 + 1, 28, 31, C("stone", 5 if tx0 < 16 else 4))
        cv.p(tx0 + 1, 32, C("white", 4) if tx0 < 16 else C("ibushi", 4))

    # Whipping Spaded Stone Tail Curling Around Right Side of Plinth (`x=24..29, y=28..38`)
    tail_pts = [(24, 28), (26, 29), (27, 31), (28, 33), (27, 35), (25, 37)]
    for tx, ty in tail_pts:
        cv.rect(tx - 1, ty - 1, tx + 1, ty + 1, C("kuro", 0))
    for idx_t, (tx, ty) in enumerate(tail_pts):
        cv.p(tx, ty, C("ibushi", 4 if idx_t < 3 else 3))

    # ------------------------------------------------------------------
    # D. Horned 3/4 Gargoyle Head (`x=10..21, y=4..18`) with Glowing Ruby/Amber Eyes!
    # ------------------------------------------------------------------
    # Swept-back curved stone horns (`x=9..12` and `x=19..22`, `y=4..10`)
    for step in range(6):
        hy = 9 - step
        lx = 12 - step // 2
        rx = 19 + step // 2
        cv.rect(lx - 1, hy - 1, lx + 1, hy + 1, C("kuro", 0))
        cv.rect(rx - 1, hy - 1, rx + 1, hy + 1, C("kuro", 0))
        cv.p(lx, hy, C("stone", 6 if step < 4 else 5))
        cv.p(rx, hy, C("ibushi", 5 if step < 4 else 4))

    # Gargoyle Cranium (sunlit 3/4 top brow `y=8..11`) + Snarling Maw (`y=12..18`)
    for y in range(8, 19):
        hw = 5 if 10 <= y <= 15 else (4 if y < 10 else 3)
        for x in range(16 - hw, 16 + hw):
            if x in (16 - hw, 15 + hw) or y in (8, 18):
                cv.p(x, y, C("kuro", 0))
            elif y in (9, 10):
                # 3/4 sunlit stone cranium top plane!
                cv.p(x, y, C("stone", 6 if x < 16 else 5))
            elif y == 11:
                # Heavy furrowed stone brow ridge
                cv.p(x, y, C("ibushi", 5 if x < 16 else 3))
            else:
                cv.p(x, y, C("ibushi", 4 if x < 16 else 3))

    # Piercing Glowing Ruby & Amber Eyes (`y=12..13`)!
    # Left eye (`x=12..14, y=12..13`) & Right eye (`x=17..19, y=12..13`)
    cv.p(12, 12, C("red", 4))
    cv.p(13, 12, C("orange", 5))
    cv.p(14, 13, C("red", 5))
    cv.p(13, 13, C("white", 6))

    cv.p(19, 12, C("red", 4))
    cv.p(18, 12, C("orange", 5))
    cv.p(17, 13, C("red", 5))
    cv.p(18, 13, C("white", 6))

    # Snarling stone fangs (`y=16..17, x=13..18`)
    cv.hline(13, 18, 16, C("kuro", 0))
    cv.p(13, 16, C("white", 5))
    cv.p(18, 16, C("stone", 5))
    cv.p(15, 17, C("red", 3))
    cv.p(16, 17, C("red", 3))

    return cv


# ==============================================================================
# 12. `hg-f18-dng-blood-font-chalice` (2x2 = 32x32px, low_furniture)
#     진홍 마력 성배 제단 — 32x32 octagonal dark-stone pedestal basin brimming
#     with luminous crimson-magenta mana liquid (top liquid surface clearly
#     visible in 3/4 view).
# ==============================================================================
def build_blood_font_chalice() -> Canvas:
    cv = Canvas(32, 32)

    draw_contact_shadow(cv, 2, 24, 29, 31)

    # ------------------------------------------------------------------
    # A. Stepped Octagonal Dark-Stone Pedestal Base (`x=4..27, y=21..29`)
    # ------------------------------------------------------------------
    for y in range(21, 30):
        hw = 10 if y < 25 else 12
        # Chamfered octagonal corners
        if y in (21, 25):
            hw -= 2
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (21, 25, 29):
                cv.p(x, y, C("kuro", 0))
            elif y in (22, 26):
                # 3/4 sunlit octagonal step top edge
                cv.p(x, y, C("ibushi", 5 if x < 17 else 4))
            else:
                # Faceted octagonal front faces (left sunlit, center mid, right shaded)
                if x < 11:
                    cv.p(x, y, C("ibushi", 4))
                elif x <= 20:
                    cv.p(x, y, C("kawara", 3))
                else:
                    cv.p(x, y, C("kuro", 2))

    # Antique-gold corner rivets on base (`y=27`)
    cv.p(8, 27, C("orange", 5))
    cv.p(23, 27, C("cha", 5))

    # ------------------------------------------------------------------
    # B. Fluted Pedestal Stem & Golden Collar (`x=10..21, y=16..22`)
    # ------------------------------------------------------------------
    cv.rect(10, 16, 21, 22, C("kuro", 0))
    for y in range(17, 22):
        for x in range(11, 21):
            if y == 18:
                # Burnished golden chalice knop/collar ring!
                cv.p(x, y, C("orange", 5) if x < 16 else C("cha", 5))
            elif x in (12, 15, 18):
                cv.p(x, y, C("ibushi", 5 if x == 12 else 3))
            else:
                cv.p(x, y, C("kawara", 2 if x < 17 else 1))

    # ------------------------------------------------------------------
    # C. Wide Octagonal Dark-Stone Chalice Basin (`x=3..28, y=3..17`)
    #    with Large Clearly Visible 3/4 Top Crimson-Magenta Mana Liquid Surface!
    # ------------------------------------------------------------------
    # Lower octagonal stone basin facets (`y=11..17`)
    for y in range(11, 18):
        t = (y - 11) / 6.0
        hw = int(round(12.0 - t * 4.5))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 17:
                cv.p(x, y, C("kuro", 0))
            elif y == 13 and abs(x - 15.5) < hw - 1:
                # Gold filigree band + front ruby gem (`x=15..16`)
                if x in (15, 16):
                    cv.p(x, y, C("red", 5))
                else:
                    cv.p(x, y, C("cha", 6 if x < 16 else 4))
            else:
                # 3 octagonal visible south facets: SW (`x<11`), S (`11<=x<=20`), SE (`x>20`)
                if x == 11 or x == 20:
                    cv.p(x, y, C("kuro", 1))
                elif x < 11:
                    cv.p(x, y, C("ibushi", 5))
                elif x <= 20:
                    cv.p(x, y, C("kawara", 3))
                else:
                    cv.p(x, y, C("kuro", 2))

    # Broad 3/4 Octagonal Rim & Brimming Luminous Crimson-Magenta Liquid (`y=3..13, x=3..28`)
    bcx, bcy = 15.5, 8.2
    rx, ry = 12.2, 5.2
    for y in range(3, 14):
        for x in range(3, 29):
            dx = (x - bcx) / rx
            dy = (y - bcy) / ry
            # Octagonal-ellipse norm (`max(L2, L1_scaled)`) for crisp octagonal chalice rim!
            r_oct = max(
                math.hypot(dx, dy),
                (abs(dx) + abs(dy)) * 0.76,
            )
            if r_oct > 1.04:
                continue
            if r_oct >= 0.91:
                cv.p(x, y, C("kuro", 0))
            elif r_oct >= 0.74:
                # 3/4 Sunlit Octagonal Stone & Gold Rim Lip!
                sun = (-dx - dy) > 0.0
                if abs(r_oct - 0.77) < 0.05:
                    cv.p(x, y, C("orange", 5) if sun else C("cha", 5))
                else:
                    cv.p(x, y, C("stone", 5) if sun else C("ibushi", 3))
            else:
                # Brimming Luminous Crimson-Magenta Mana Liquid (`x=6..25, y=5..11`)!
                # Concentric ripples + bright specular fountain core + mana bubbles
                r_liq = math.hypot(dx / 0.74, dy / 0.74)
                if r_liq < 0.22:
                    cv.p(x, y, C("white", 6))
                elif r_liq < 0.42:
                    cv.p(x, y, C("pink", 5) if (x + y) % 2 == 0 else C("orange", 5))
                elif 0.56 <= r_liq <= 0.68:
                    # Luminous magenta ripple ring!
                    cv.p(x, y, C("pink", 4) if dy < 0 else C("red", 5))
                elif dy < -0.25:
                    # Inner north rim shadow & deep blood-crimson pool
                    cv.p(x, y, C("maple", 3) if r_liq > 0.8 else C("red", 4))
                else:
                    cv.p(x, y, C("red", 4 if (x + y) % 3 != 0 else 3))

    # Tiny rising crimson-magenta mana motes above the brimming chalice (`y=1..4`)
    cv.p(14, 2, C("pink", 5))
    cv.p(17, 1, C("red", 4))
    cv.p(16, 3, C("white", 6))
    cv.p(12, 4, C("orange", 5))

    return cv


# ==============================================================================
# Metadata (`meta_v24.json`) & Strict Verification Pipeline
# ==============================================================================
METADATA_V24: list[dict[str, object]] = [
    {
        "id": "hg-f18-dng-obsidian-wall-h",
        "name": "군주 신전 흑요석 부조 벽",
        "type": "structure",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "structure",
            "wall",
            "obsidian",
            "relief",
            "monarch",
            "horizontal",
        ],
        "description": "48px 수평 무이음 반복 구조를 갖춘 3/4 흑요석 상부 두겁석(y=0..9)과 시안·바이올렛 마력 맥이 흐르는 매입 기하학 부조 패널, 묵직한 석조 기단으로 이루어진 군주 신전 흑요석 부조 벽.",
    },
    {
        "id": "hg-f18-dng-obsidian-gate-arch",
        "name": "보스방 이중 흑요석 대문",
        "type": "structure",
        "w": 5,
        "h": 4,
        "doorway": {"dx": 2, "dy": 3},
        "tags": [
            "hunter-gate",
            "dungeon",
            "boss",
            "structure",
            "gate",
            "arch",
            "obsidian",
            "doorway",
        ],
        "description": "뿔 장식 아키트레이브 3/4 상판과 진홍·자색 마력 봉인 고리가 새겨진 이중 흑요석 문짝, 좌우 쌍둥이 오벨리스크 문설주 및 중앙 출입 문지방(dx=2, dy=3)을 갖춘 보스방 이중 흑요석 대문.",
    },
    {
        "id": "hg-f18-dng-grand-stairs-up",
        "name": "신전 상층 흑요석 대계단",
        "type": "structure",
        "w": 3,
        "h": 3,
        "place": "ground",
        "tags": [
            "hunter-gate",
            "dungeon",
            "structure",
            "stairs",
            "stairs-up",
            "obsidian",
            "ground",
        ],
        "description": "시안 마나 등불이 얹힌 좌우 조각 흑요석 난간과 좌상단 광원을 받는 7단 디딤판·챌판 대비, 청록 마력 장식선이 조화된 3/4 상향 흑요석 대계단.",
    },
    {
        "id": "hg-f18-dng-grand-stairs-down",
        "name": "심층 던전 하강 석계단",
        "type": "structure",
        "w": 3,
        "h": 3,
        "place": "ground",
        "tags": [
            "hunter-gate",
            "dungeon",
            "structure",
            "stairs",
            "stairs-down",
            "abyss",
            "ground",
        ],
        "description": "북·동·서 3면을 두른 3/4 석조 파라펫 연석 안쪽으로 심연을 향해 단계적으로 어두워지며 내려가는 매입 석계단과 심층에서 피어오르는 보랏빛 마력 광휘를 표현한 하강 석계단.",
    },
    {
        "id": "hg-f18-dng-cracked-pillar-ruin",
        "name": "부서진 고대 신전 석주",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "pillar",
            "column",
            "ruin",
            "cracked",
            "mana-fissure",
        ],
        "description": "사선으로 파단된 3/4 석재 단면 상판과 기둥 몸통을 갈라 흐르는 시안·자색 마력 균열, 기단 주변에 무너져 내린 세로홈 석주 파편을 갖춘 부서진 고대 신전 석주.",
    },
    {
        "id": "hg-f18-dng-stone-bridge-v",
        "name": "심연 횡단 고대 석교",
        "type": "structure",
        "w": 3,
        "h": 5,
        "place": "ground",
        "tags": [
            "hunter-gate",
            "dungeon",
            "structure",
            "bridge",
            "vertical",
            "abyss",
            "ground",
        ],
        "description": "좌우 외측 열(dx=0, dx=2)의 낮은 조각 석조 난간과 시안 마나 석등 교각 사이로 넓은 중앙 보행 판석 차선(dx=1)이 남북으로 이어지는 심연 횡단 고대 석교.",
    },
    {
        "id": "hg-f18-dng-summoning-magic-circle",
        "name": "군주 소환 마법진",
        "type": "ground_deco",
        "w": 4,
        "h": 4,
        "place": "ground",
        "tags": [
            "hunter-gate",
            "dungeon",
            "boss",
            "magic-circle",
            "summoning",
            "arcane",
            "ground",
        ],
        "description": "팔각 흑요석 바닥 상감 석판 위에 순수 기하학 팔각성 고리와 시안·마젠타 마력 도관, 중심 코어 보석이 무문자 문양으로 정교하게 새겨진 군주 소환 마법진.",
    },
    {
        "id": "hg-f18-dng-chained-titan-sword",
        "name": "사슬에 봉인된 거신 대검",
        "type": "landmark",
        "w": 3,
        "h": 4,
        "tags": [
            "hunter-gate",
            "dungeon",
            "boss",
            "landmark",
            "sword",
            "chained",
            "altar",
        ],
        "description": "푸른빛과 보랏빛 마력 수정이 솟구치는 균열 흑요석 제단 한복판에 사선으로 꽂힌 채 굵은 쇠사슬에 칭칭 묶여 봉인된 고대 거신 대검.",
    },
    {
        "id": "hg-f18-dng-soul-brazier-trio",
        "name": "푸른 영혼 불꽃 화로대",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "brazier",
            "soul-fire",
            "cyan-flame",
            "lighting",
        ],
        "description": "단조 강철과 흑요석 의식용 받침대 위에 3/4 타원형 화로 테두리가 선명한 세 개의 화구가 놓이고 시안·바이올렛 영혼 불꽃이 타오르는 3연장 화로대.",
    },
    {
        "id": "hg-f18-dng-sarcophagus-monarch",
        "name": "고대 군주의 석관",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "boss",
            "sarcophagus",
            "tomb",
            "monarch",
        ],
        "description": "기사 방패와 대검 문장이 양각된 3/4 석관 덮개가 살짝 어긋나 열리며 황금 걸쇠 사이로 보랏빛 군주 마력이 새어 나오는 고대 군주의 석관.",
    },
    {
        "id": "hg-f18-dng-gargoyle-sentinel",
        "name": "석조 가고일 파수꾼 석상",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "statue",
            "gargoyle",
            "sentinel",
            "guardian",
        ],
        "description": "조각된 흑요석 좌대 위에서 거대한 박쥐형 석조 날개를 접고 웅크린 채 루비·호박빛 안광을 번뜩이는 3/4 시점 석조 가고일 파수꾼 석상.",
    },
    {
        "id": "hg-f18-dng-blood-font-chalice",
        "name": "진홍 마력 성배 제단",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "boss",
            "chalice",
            "blood-font",
            "altar",
        ],
        "description": "황금 테두리가 장식된 팔각 암석 대좌 성배 수반 위로 진홍·마젠타빛 발광 마력 용액의 3/4 상부 수면과 파문이 선명하게 차오른 진홍 마력 성배 제단.",
    },
]

BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int]]] = [
    ("hg-f18-dng-obsidian-wall-h.png", build_obsidian_wall_h, (48, 32)),
    ("hg-f18-dng-obsidian-gate-arch.png", build_obsidian_gate_arch, (80, 64)),
    ("hg-f18-dng-grand-stairs-up.png", build_grand_stairs_up, (48, 48)),
    ("hg-f18-dng-grand-stairs-down.png", build_grand_stairs_down, (48, 48)),
    ("hg-f18-dng-cracked-pillar-ruin.png", build_cracked_pillar_ruin, (32, 48)),
    ("hg-f18-dng-stone-bridge-v.png", build_stone_bridge_v, (48, 80)),
    ("hg-f18-dng-summoning-magic-circle.png", build_summoning_magic_circle, (64, 64)),
    ("hg-f18-dng-chained-titan-sword.png", build_chained_titan_sword, (48, 64)),
    ("hg-f18-dng-soul-brazier-trio.png", build_soul_brazier_trio, (48, 32)),
    ("hg-f18-dng-sarcophagus-monarch.png", build_sarcophagus_monarch, (48, 32)),
    ("hg-f18-dng-gargoyle-sentinel.png", build_gargoyle_sentinel, (32, 48)),
    ("hg-f18-dng-blood-font-chalice.png", build_blood_font_chalice, (32, 32)),
]


def _assert_structural_invariants(filename: str, cv: Canvas) -> None:
    if filename == "hg-f18-dng-obsidian-wall-h.png":
        # Horizontally tileable wall must be 100% opaque across 48x32
        opaque = sum(1 for y in range(cv.h) for x in range(cv.w) if cv.get(x, y)[3] == 255)
        assert opaque == 48 * 32, f"{filename}: expected 1536 opaque px, got {opaque}"
    elif filename == "hg-f18-dng-stone-bridge-v.png":
        # Central walkable lane dx=1 (x=16..31, y=0..79) must be 100% solid walkable deck
        deck_opaque = sum(
            1 for y in range(80) for x in range(16, 32) if cv.get(x, y)[3] == 255
        )
        assert deck_opaque == 16 * 80, (
            f"{filename}: central walkable lane dx=1 incomplete ({deck_opaque}/1280)"
        )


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
        help="Destination path for meta_v24.json",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage inside out_dir.parent so os.replace is strictly atomic on the same filesystem!
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v24_dng_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_structural_invariants(filename, cv)

            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            fill_pct = 100.0 * rep.opaque_pixels / (rep.width * rep.height)
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
                or rep.unique_colors < 14
            ):
                raise RuntimeError(
                    f"[FAIL] {filename}: errors={rep.errors} colors={rep.unique_colors} "
                    f"pv={rep.palette_violations} av={rep.alpha_violations} "
                    f"pb={rep.pure_black_pixels}"
                )
            staged_pngs.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V24, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic replace into pieces/ and meta_v24.json
        for src_p, dst_p in staged_pngs:
            os.replace(src_p, dst_p)
            final_rep = verify_sprite(dst_p, allowed, forbid_pure_black=True)
            assert final_rep.ok and final_rep.unique_colors >= 14
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[PASS] {dst_p.name:38s} {final_rep.width:2d}x{final_rep.height:<2d} "
                f"fill={fill_pct:5.1f}% colors={final_rep.unique_colors:2d} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha={final_rep.pixel_sha256[:12]}"
            )

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V24)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
