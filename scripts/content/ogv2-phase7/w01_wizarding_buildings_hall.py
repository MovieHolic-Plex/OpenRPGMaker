#!/usr/bin/env python3
"""OGv2 Phase 7 Worker P7-01 — Wizarding World Buildings & Great Hall Landmarks (Pure 1-Pass).

Generates 6 authentic 16px-grid 3/4 top-down `wizarding_world` RPG pixel-art sprites
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(binary alpha 0/255, pv=0, av=0, pure_black=0, zero Latin text / Roman numerals):
  1. wz-ogv2-bld-wand-shop.png          (80x112, 5x7) — Crooked Tudor-stone & slate magic wand shop (dx=2)
  2. wz-ogv2-bld-apothecary-magic.png   (80x112, 5x7) — Verdigris-copper & purple-slate apothecary (dx=2)
  3. wz-ogv2-bld-owl-post-tower.png     (64x128, 4x8) — Conical-roofed ashlar owl post tower (dx=1..2)
  4. wz-ogv2-great-hall-feast-table.png (64x32,  4x2) — Wizard Great Hall oak feast table & benches
  5. wz-ogv2-house-hourglass-pedestal.png (48x48, 3x3) — Quadruple house point gem hourglasses on stone plinth
  6. wz-ogv2-sorting-lectern-owl.png    (48x48,  3x3) — Gilded spread-wing owl lectern on purple-carpeted dais
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Wizarding Architectural & Prop Helpers
# ---------------------------------------------------------------------------


def draw_contact_shadow(
    cv: Canvas,
    x0: int,
    y_base: int,
    x1: int,
    right_ext: int = 2,
    y_top_right: int | None = None,
) -> None:
    """Opaque bottom-right contact shadow cast by top-left daylight."""
    c_deep = rc("ink", 0)
    c_edge = rc("kuro", 1)
    cv.hline(x0 + 1, x1 + right_ext - 1, y_base, c_deep)
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, x1 + right_ext, y_base + 1, c_edge)
    if y_top_right is not None:
        for y in range(y_top_right, y_base + 1):
            span = 1 if y < y_top_right + 10 else right_ext
            for dx in range(1, span + 1):
                cv.px(x1 + dx, y, c_deep if dx == 1 else c_edge)


def draw_ashlar_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "stone",
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 31,
    cylindrical: bool = False,
) -> None:
    """Dressed castle/Tudor stone masonry with top-left light and staggered mortar."""
    span_w = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            rx = x - x0
            col_i = (rx + stagger) // block_w
            in_c = (rx + stagger) % block_w
            h = _hash2(col_i, row_i, seed)

            if cylindrical:
                nx = (x - x0) / span_w
                if nx < 0.28:
                    base = 5
                elif nx < 0.58:
                    base = 4
                elif nx < 0.82:
                    base = 3
                else:
                    base = 2
            else:
                base = 4 if (x - x0) < span_w * 0.62 else 3

            if h < 45:
                base -= 1
            elif h > 210:
                base += 1

            if in_r == course_h - 1 or in_c == block_w - 1:
                idx = max(1, base - 2)
            elif in_r == 0 and in_c > 0 and h > 90:
                idx = min(6, base + 1)
            else:
                idx = max(1, min(5, base))

            cv.px(x, y, rc(ramp, idx))


def draw_wall_lantern(cv: Canvas, cx: int, y_top: int) -> None:
    """Warm wrought-iron & brass wizard shop wall lantern."""
    cv.px(cx, y_top, rc("kuro", 0))
    cv.hline(cx - 1, cx + 1, y_top + 1, rc("kuro", 1))
    cv.px(cx, y_top + 1, rc("yellow", 3))
    cv.rect(cx - 1, y_top + 2, cx + 1, y_top + 5, rc("orange", 4))
    cv.vline(cx - 1, y_top + 2, y_top + 5, rc("kuro", 1))
    cv.vline(cx + 1, y_top + 2, y_top + 5, rc("kuro", 1))
    cv.px(cx, y_top + 3, rc("yellow", 5))
    cv.px(cx, y_top + 2, rc("white", 6))
    cv.px(cx, y_top + 6, rc("kuro", 1))


def draw_potion_flask(
    cv: Canvas,
    cx: int,
    y_bot: int,
    ramp: str,
    shape: str = "round",
) -> None:
    """Miniature glowing alchemical flask for shop windows (5x7 or 3x6)."""
    if shape == "round":
        # Cork + glass lip
        cv.px(cx, y_bot - 5, rc("cedar", 4))
        cv.hline(cx - 1, cx + 1, y_bot - 4, rc("glass", 5))
        # Glowing bulb
        cv.rect(cx - 2, y_bot - 2, cx + 2, y_bot - 1, rc(ramp, 3))
        cv.hline(cx - 1, cx + 1, y_bot - 3, rc(ramp, 4))
        cv.hline(cx - 1, cx + 1, y_bot, rc(ramp, 2))
        cv.px(cx - 1, y_bot - 2, rc(ramp, 5))
        cv.px(cx - 1, y_bot - 3, rc("white", 6))
        cv.px(cx + 2, y_bot - 1, rc(ramp, 1))
    else:
        # Tall slender crystal vial
        cv.px(cx, y_bot - 5, rc("cedar", 5))
        cv.px(cx, y_bot - 4, rc("glass", 5))
        cv.rect(cx - 1, y_bot - 3, cx + 1, y_bot, rc(ramp, 3))
        cv.vline(cx - 1, y_bot - 3, y_bot - 1, rc(ramp, 5))
        cv.px(cx - 1, y_bot - 3, rc("white", 6))
        cv.vline(cx + 1, y_bot - 2, y_bot, rc(ramp, 1))


# ---------------------------------------------------------------------------
# 1. wz-ogv2-bld-wand-shop.png (80x112, 5x7 tiles) — Entrance dx=2 (x=32..47)
# ---------------------------------------------------------------------------


def make_wz_bld_wand_shop() -> Canvas:
    cv = Canvas(80, 112)

    # Contact shadow at base & right side
    draw_contact_shadow(cv, 6, 108, 70, right_ext=3, y_top_right=74)

    # --- Crooked Tudor Brick-and-Stone Chimney on Left-Rear (x=12..20, y=2..17) ---
    for y in range(5, 17):
        tilt = 1 if y < 10 else 0
        bx0, bx1 = 13 + tilt, 19 + tilt
        cv.hline(bx0, bx1, y, rc("brick", 3))
        cv.px(bx0, y, rc("brick", 1))
        cv.px(bx0 + 1, y, rc("brick", 5) if y % 2 == 0 else rc("brick", 4))
        cv.px(bx1, y, rc("brick", 0))
    cv.hline(13, 21, 5, rc("stone", 5))
    cv.hline(13, 21, 6, rc("stone", 2))
    # Twin crooked terracotta chimney pots + faint silver magic wisps
    cv.rect(14, 2, 16, 4, rc("rooftile", 4))
    cv.px(14, 2, rc("rooftile", 5))
    cv.rect(18, 3, 20, 4, rc("rooftile", 3))
    cv.px(15, 0, rc("coolwhite", 4))
    cv.px(16, 1, rc("coolwhite", 5))

    # --- Main Steep 3/4 Slate Roof Slope (y=9..42, ~30% visible roof plane) ---
    for y in range(9, 43):
        t = (y - 9) / 33.0
        # Slight outward flare + crooked 1px sag in roof profile
        margin = int(round(7 - t * 4))
        lx = margin
        rx = 72 - margin
        for x in range(lx, rx + 1):
            sag = 1 if 24 <= x <= 50 and y in (9, 10) else 0
            course = (y + sag - 9) // 4
            in_c = (y + sag - 9) % 4
            stag = (course % 2) * 3
            shingle_x = (x + stag) % 6
            h = _hash2(x // 5, course, 71)

            sun = 1 if x < 42 else 0
            if y <= 10 + sag:
                # Lead & stone roof ridge cap
                c = rc("kawara", 6 if x % 4 != 0 else 4) if y == 9 + sag else rc("kawara", 3)
            elif in_c == 3 or shingle_x == 5:
                c = rc("kawara", 1 + (1 if x < 30 and h > 160 else 0))
            elif in_c == 0 and h > 80:
                c = rc("kawara", 5 if sun else 4)
            else:
                idx = 4 if sun else 3
                if h < 45:
                    idx -= 1
                elif h > 215:
                    idx += 1
                c = rc("kawara", idx)
            cv.px(x, y, c)
        # Soft slate roof side contours
        cv.px(lx, y, rc("ink", 0))
        cv.px(rx, y, rc("ink", 0))

    # Subtle weathered moss tufts on slate roof
    for mx, my in [(10, 29), (11, 30), (12, 29), (16, 36), (17, 36), (57, 34), (58, 35), (61, 38)]:
        cv.px(mx, my, rc("moss", 3 if (mx + my) % 2 == 0 else 4))

    # Moulded dark-oak roof eaves & gutter (y=41..43)
    cv.hline(3, 72, 41, rc("kawara", 5))
    cv.hline(2, 73, 42, rc("darkwood", 1))
    cv.hline(3, 72, 43, rc("darkwood", 0))

    # --- Central Crooked Tudor Gable Dormer (x=25..53, y=12..43) ---
    # Receding 3/4 ridge connecting dormer apex (39, 13) back to main ridge (39, 9)
    for ry in range(9, 14):
        half = (ry - 9) + 1
        cv.hline(39 - half, 39 + half, ry, rc("kawara", 5))
        cv.px(39, ry, rc("kawara", 6))

    # Pitched 3/4 dormer roof slopes + half-timbered plaster face
    for y in range(13, 42):
        span = min(15, (y - 12) * 3 // 4 + 2)
        gx0, gx1 = 39 - span, 39 + span
        # Outer 3px slate bargeboards & roof cheeks showing top planes
        cv.hline(gx0 - 2, gx0, y, rc("kawara", 5 if y % 3 != 0 else 3))
        cv.hline(gx1, gx1 + 2, y, rc("kawara", 2 if y % 3 != 0 else 1))
        cv.px(gx0 - 3, y, rc("darkwood", 1))
        cv.px(gx1 + 3, y, rc("darkwood", 0))
        # Lime-plaster Tudor gable face inside bargeboards
        if gx0 + 1 <= gx1 - 1 and y >= 16:
            cv.hline(gx0 + 1, gx1 - 1, y, rc("cream", 5 if y < 30 else 4))
            cv.px(gx0 + 1, y, rc("darkwood", 2))
            cv.px(gx1 - 1, y, rc("darkwood", 1))

    # Timber framing & glowing leaded attic lancet window inside gable
    cv.vline(39, 16, 24, rc("darkwood", 2))
    cv.hline(28, 50, 39, rc("darkwood", 2))
    cv.line(29, 38, 35, 25, rc("darkwood", 2))
    cv.line(49, 38, 43, 25, rc("darkwood", 2))
    # Pointed lancet window (x=35..43, y=24..37)
    cv.rect(35, 26, 43, 37, rc("darkwood", 1))
    cv.hline(36, 42, 25, rc("darkwood", 1))
    cv.hline(37, 41, 24, rc("darkwood", 1))
    cv.rect(36, 26, 42, 36, rc("orange", 3))
    cv.rect(37, 27, 41, 34, rc("yellow", 4))
    cv.px(38, 28, rc("yellow", 5))
    cv.vline(39, 25, 36, rc("darkwood", 1))
    cv.hline(36, 42, 31, rc("darkwood", 1))
    cv.hline(34, 44, 38, rc("stone", 4))
    # Brass star finial atop gable peak
    cv.vline(39, 10, 12, rc("yellow", 4))
    cv.px(39, 9, rc("yellow", 5))

    # --- Upper Overhanging Crooked Tudor Half-Timbered Jetty Story (x=4..71, y=44..69) ---
    for y in range(44, 68):
        crook = 1 if y < 55 else 0
        for x in range(4 + crook, 71 + crook):
            tone = 5 if x < 48 else 4
            if _hash2(x, y, 19) < 35:
                tone -= 1
            cv.px(x, y, rc("cream", tone))
        cv.vline(4 + crook, y, y, rc("darkwood", 0))
        cv.vline(5 + crook, y, y, rc("darkwood", 2))
        cv.vline(70 + crook, y, y, rc("darkwood", 0))
        cv.vline(69 + crook, y, y, rc("darkwood", 1))

    # Tudor timber studs & diagonal braces
    cv.hline(4, 71, 44, rc("darkwood", 1))
    cv.hline(5, 70, 45, rc("wood", 3))
    for tx in (26, 51):
        cv.vline(tx, 45, 67, rc("darkwood", 1))
        cv.vline(tx + 1, 45, 67, rc("wood", 2))
    # Decorative Tudor diagonal braces on outer bays
    cv.line(6, 66, 10, 46, rc("darkwood", 2))
    cv.line(68, 66, 64, 46, rc("darkwood", 2))
    cv.line(28, 46, 33, 66, rc("darkwood", 2))
    cv.line(50, 46, 45, 66, rc("darkwood", 2))

    # Upper left & right leaded windows showing floor-to-ceiling narrow wand-box racks!
    for wx0, wx1 in [(11, 24), (53, 66)]:
        cv.rect(wx0 - 1, 48, wx1 + 1, 63, rc("darkwood", 0))
        cv.frame(wx0, 49, wx1, 62, rc("wood", 3))
        cv.rect(wx0 + 1, 50, wx1 - 1, 61, rc("darkwood", 2))
        # Stacked narrow colored wand-box spines inside upper storeroom
        box_ramps = ["maple", "teal", "navy", "wood", "rooftile"]
        for ry in range(51, 61, 2):
            for bx in range(wx0 + 1, wx1 - 1, 3):
                br = box_ramps[(bx + ry) % len(box_ramps)]
                cv.hline(bx, min(wx1 - 1, bx + 1), ry, rc(br, 4))
                cv.px(min(wx1 - 1, bx + 2), ry, rc("yellow", 4))
        # Warm candlelight glow + leaded mullions
        cv.rect(wx0 + 4, 54, wx0 + 8, 59, rc("orange", 4))
        cv.rect(wx0 + 5, 55, wx0 + 7, 58, rc("yellow", 5))
        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 49, 62, rc("darkwood", 1))
        cv.hline(wx0, wx1, 55, rc("darkwood", 1))
        cv.px(wx0 + 2, 51, rc("glass", 6))
        # Carved wooden sill
        cv.hline(wx0 - 2, wx1 + 2, 63, rc("wood", 4))
        cv.hline(wx0 - 1, wx1 + 1, 64, rc("darkwood", 1))

    # Central Tudor medallion crest between braces (golden crossed wands — zero text)
    cv.rect(35, 50, 43, 60, rc("darkwood", 1))
    cv.rect(36, 51, 42, 59, rc("navy", 1))
    cv.line(37, 58, 41, 52, rc("yellow", 4))
    cv.line(37, 52, 41, 58, rc("cedar", 5))
    cv.px(39, 51, rc("yellow", 5))
    cv.px(42, 52, rc("white", 6))

    # Overhanging Jetty Bressummer Beam & Carved Corbels (y=67..70)
    cv.hline(4, 71, 67, rc("wood", 4))
    cv.hline(4, 71, 68, rc("darkwood", 2))
    cv.hline(5, 70, 69, rc("darkwood", 0))
    for cx_corb in (7, 25, 32, 47, 53, 68):
        cv.rect(cx_corb, 69, cx_corb + 1, 71, rc("darkwood", 1))
        cv.px(cx_corb, 69, rc("wood", 3))

    # --- Hanging Golden Wand-and-Spark Shop Sign on Right Iron Bracket (x=68..79, y=54..71) ---
    # Wrought-iron scroll arm extending from right Tudor post
    cv.hline(70, 78, 55, rc("kuro", 0))
    cv.hline(71, 77, 56, rc("steel", 2))
    cv.px(72, 54, rc("steel", 3))
    cv.px(76, 54, rc("steel", 3))
    # Chains
    cv.px(72, 57, rc("yellow", 3))
    cv.px(77, 57, rc("yellow", 3))
    # Shield plaque (x=70..79, y=58..69) — Midnight blue & brass frame with golden wand + sparks
    cv.rect(70, 58, 79, 68, rc("yellow", 3))
    cv.hline(71, 78, 69, rc("yellow", 2))
    cv.px(70, 58, rc("yellow", 5))
    cv.rect(71, 59, 78, 67, rc("navy", 1))
    cv.hline(72, 77, 68, rc("navy", 0))
    # Diagonal wand + luminous star-sparks (pure iconic pixel art, ZERO letters)
    cv.line(72, 66, 76, 62, rc("cedar", 5))
    cv.px(72, 67, rc("wood", 3))
    cv.px(76, 61, rc("yellow", 5))
    cv.px(77, 60, rc("white", 6))
    cv.px(75, 60, rc("yellow", 4))
    cv.px(78, 62, rc("yellow", 4))
    cv.px(73, 61, rc("orange", 4))

    # --- Ground-Floor Tudor Ashlar Stone Wall (x=6..69, y=70..107) ---
    draw_ashlar_masonry(cv, 6, 70, 69, 106, ramp="stone", course_h=5, block_w=8, seed=43)
    cv.vline(6, 70, 107, rc("stone", 0))
    cv.vline(69, 70, 107, rc("stone", 0))
    # Under-jetty shadow strip
    cv.hline(7, 68, 70, rc("stone", 1))
    cv.hline(7, 68, 71, rc("stone", 2))

    # --- Bowed Multipane Bay Display Window (Left: x=8..30, y=72..103) ---
    # Projecting 3/4 bowed lead/slate rooflet hood (y=71..75 — clear top plane!)
    cv.hline(10, 28, 71, rc("kawara", 5))
    cv.hline(9, 29, 72, rc("kawara", 6))
    cv.hline(8, 30, 73, rc("kawara", 4))
    cv.hline(8, 30, 74, rc("kawara", 2))
    cv.hline(8, 30, 75, rc("darkwood", 1))

    # Bowed 3-facet multipane wood-and-glass bay (x=8..30, y=76..97)
    cv.rect(8, 76, 30, 97, rc("darkwood", 0))
    cv.frame(9, 77, 29, 96, rc("wood", 3))
    cv.rect(10, 78, 28, 95, rc("ink", 1))
    # Warm interior backlight
    cv.rect(11, 79, 27, 94, rc("soil", 1))
    cv.rect(13, 80, 25, 89, rc("orange", 1))

    # Top shelf inside bay (y=80..85): stacked narrow wand boxes in jewel tones
    for bx, br in [(11, "teal"), (15, "maple"), (19, "navy"), (23, "rooftile")]:
        cv.rect(bx, 81, bx + 3, 82, rc(br, 4))
        cv.px(bx + 3, 81, rc("yellow", 4))
        cv.rect(bx, 83, bx + 3, 84, rc(br, 2))
        cv.px(bx, 83, rc("yellow", 4))
    cv.hline(10, 28, 85, rc("wood", 4))

    # Lower display stage (y=86..95): crimson velvet cushion + elder wand & spark!
    cv.rect(13, 90, 25, 94, rc("maple", 2))
    cv.hline(14, 24, 89, rc("red", 4))
    cv.hline(14, 24, 90, rc("red", 3))
    cv.px(13, 90, rc("yellow", 4))  # gold tassel left
    cv.px(25, 90, rc("yellow", 4))  # gold tassel right
    # Featured wand resting diagonally on velvet cushion
    cv.line(14, 91, 22, 87, rc("cedar", 5))
    cv.px(14, 91, rc("wood", 2))
    cv.px(23, 87, rc("yellow", 5))
    cv.px(24, 86, rc("white", 6))
    cv.px(22, 86, rc("yellow", 4))

    # Multipane bay mullions & glass specular glints (drawn over interior)
    for mx in (13, 19, 25):
        cv.vline(mx, 77, 96, rc("darkwood", 1))
    for my in (83, 90):
        cv.hline(9, 29, my, rc("darkwood", 1))
    cv.px(11, 79, rc("glass", 6))
    cv.px(12, 80, rc("glass", 5))
    cv.px(20, 79, rc("glass", 5))

    # Carved bowed wood & stone corbel apron under bay (y=98..104)
    cv.hline(7, 31, 97, rc("wood", 5))
    cv.hline(8, 30, 98, rc("darkwood", 2))
    cv.rect(9, 99, 29, 103, rc("wood", 2))
    for px_pan in (11, 17, 23):
        cv.rect(px_pan, 100, px_pan + 3, 102, rc("wood", 3))
    cv.hline(9, 29, 104, rc("stone", 2))

    # --- Right Smaller Bowed Wand-Box Window (x=49..67, y=74..99) ---
    cv.hline(50, 66, 73, rc("kawara", 5))
    cv.hline(49, 67, 74, rc("kawara", 3))
    cv.rect(49, 75, 67, 96, rc("darkwood", 0))
    cv.frame(50, 76, 66, 95, rc("wood", 3))
    cv.rect(51, 77, 65, 94, rc("soil", 1))
    # Stacked ribbon-tied wand boxes filling right window
    for ry, r1, r2 in [(79, "teal", "rooftile"), (83, "maple", "navy"), (88, "wood", "teal"), (92, "rooftile", "maple")]:
        cv.rect(51, ry, 57, ry + 1, rc(r1, 4))
        cv.px(54, ry, rc("yellow", 5))
        cv.rect(59, ry, 64, ry + 1, rc(r2, 3))
        cv.px(61, ry, rc("yellow", 4))
    cv.vline(58, 76, 95, rc("darkwood", 1))
    cv.hline(50, 66, 85, rc("darkwood", 1))
    cv.px(52, 78, rc("glass", 6))
    cv.hline(48, 68, 96, rc("stone", 5))
    cv.hline(49, 67, 97, rc("stone", 2))

    # --- Entrance Door at dx=2 (x=32..47, y=72..107) ---
    # Moulded Tudor stone door surround spanning x=32..47
    cv.rect(32, 73, 47, 106, rc("stone", 4))
    cv.vline(32, 74, 106, rc("stone", 5))
    cv.vline(47, 74, 106, rc("stone", 2))
    cv.hline(33, 46, 72, rc("stone", 5))
    cv.hline(32, 47, 73, rc("stone", 3))
    # Recessed dark-oak Tudor arched door (x=34..45, y=75..105)
    cv.rect(34, 76, 45, 105, rc("darkwood", 0))
    cv.hline(35, 44, 75, rc("darkwood", 0))
    cv.rect(35, 76, 44, 105, rc("wood", 2))
    # Arched multipane fanlight & warm shop glow (y=76..82)
    cv.rect(36, 77, 43, 82, rc("orange", 4))
    cv.rect(37, 78, 42, 81, rc("yellow", 5))
    cv.vline(39, 76, 82, rc("darkwood", 1))
    cv.vline(40, 76, 82, rc("darkwood", 1))
    cv.hline(35, 44, 83, rc("darkwood", 1))
    # Recessed oak door panels + brass ring handle
    cv.rect(36, 85, 39, 93, rc("wood", 3))
    cv.rect(40, 85, 43, 93, rc("wood", 1))
    cv.rect(36, 95, 39, 103, rc("wood", 3))
    cv.rect(40, 95, 43, 103, rc("wood", 1))
    cv.vline(39, 84, 105, rc("darkwood", 1))
    cv.rect(41, 93, 42, 94, rc("yellow", 4))
    cv.px(41, 93, rc("yellow", 5))

    # Warm shop wall lantern beside door (x=48, y=77)
    draw_wall_lantern(cv, 48, 76)

    # --- Stepped Stone Plinth & Doorstep at dx=2 (x=32..47, y=105..109) ---
    cv.hline(6, 69, 105, rc("flagstone", 4))
    cv.hline(6, 69, 106, rc("flagstone", 2))
    cv.hline(6, 69, 107, rc("pavement", 1))
    # Protruding 3/4 stone threshold step cleanly aligned to dx=2 (x=32..47)
    cv.rect(32, 106, 47, 108, rc("stone", 5))
    cv.hline(33, 46, 106, rc("stone", 6))
    cv.hline(32, 47, 108, rc("stone", 2))
    cv.hline(32, 47, 109, rc("pavement", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. wz-ogv2-bld-apothecary-magic.png (80x112, 5x7 tiles) — Entrance dx=2
# ---------------------------------------------------------------------------


def make_wz_bld_apothecary_magic() -> Canvas:
    cv = Canvas(80, 112)

    draw_contact_shadow(cv, 6, 108, 70, right_ext=3, y_top_right=74)

    # --- Right Alchemical Fume Pipe & Glowing Potion Bubbles (x=59..65, y=3..18) ---
    cv.rect(60, 7, 64, 18, rc("steel", 2))
    cv.vline(60, 7, 18, rc("steel", 4))
    cv.vline(64, 7, 18, rc("kuro", 0))
    cv.hline(59, 65, 7, rc("yellow", 3))
    cv.hline(59, 65, 8, rc("orange", 2))
    # Floating emerald & violet potion vapor bubbles
    cv.rect(61, 4, 62, 5, rc("green", 4))
    cv.px(61, 4, rc("green", 5))
    cv.px(64, 2, rc("pink", 4))
    cv.px(59, 1, rc("teal", 5))

    # --- Steep Purple-Slate Main 3/4 Roof Plane (y=10..42, ~30% visible top plane) ---
    for y in range(10, 43):
        t = (y - 10) / 32.0
        lx = int(round(8 - t * 4))
        rx = int(round(68 + t * 4))
        for x in range(lx, rx + 1):
            course = (y - 10) // 4
            in_c = (y - 10) % 4
            stag = (course % 2) * 3
            sx = (x + stag) % 6
            h = _hash2(x // 4, course, 109)

            if y <= 11:
                # Oxidized verdigris-copper ridge cresting!
                c = rc("teal", 5 if x % 3 == 0 else 4) if y == 10 else rc("teal", 2)
            elif in_c == 3 or sx == 5:
                c = rc("ink", 1 if x < 42 else 0)
            elif in_c == 0 and h > 95:
                c = rc("pink", 1) if x < 42 else rc("rooftile", 1)
            else:
                if x < 40:
                    c = rc("rooftile", 1) if h > 80 else rc("pavement", 2)
                else:
                    c = rc("ink", 2) if h > 100 else rc("pavement", 1)
            cv.px(x, y, c)
        cv.px(lx, y, rc("ink", 0))
        cv.px(rx, y, rc("ink", 0))

    # --- Left Verdigris-Copper Turret Spirelet (x=6..27, y=2..43) ---
    # Brass alembic finial at apex (16..17, y=2..6)
    cv.vline(16, 2, 5, rc("yellow", 4))
    cv.px(16, 2, rc("yellow", 5))
    cv.hline(15, 17, 5, rc("yellow", 3))
    # Steep standing-seam oxidized verdigris-copper cone (y=6..36)
    for y in range(6, 37):
        half = int(round(1 + (y - 6) * 9.5 / 30.0))
        tx0, tx1 = 16 - half, 17 + half
        span = max(1, tx1 - tx0)
        for x in range(tx0, tx1 + 1):
            nx = (x - tx0) / span
            seam = (x - tx0) % 4 == 0
            if seam and y > 9:
                c = rc("teal", 1 if nx > 0.5 else 2)
            elif nx < 0.25:
                c = rc("teal", 5) if y % 5 != 0 else rc("midori", 6)
            elif nx < 0.55:
                c = rc("teal", 4) if (x + y) % 3 != 0 else rc("midori", 5)
            elif nx < 0.80:
                c = rc("teal", 3)
            else:
                c = rc("teal", 1)
            cv.px(x, y, c)
        cv.px(tx0, y, rc("teal", 0))
        cv.px(tx1, y, rc("teal", 0))
    # Curved 3/4 copper turret eave lip
    cv.hline(6, 27, 36, rc("teal", 5))
    cv.hline(6, 27, 37, rc("teal", 2))
    cv.hline(7, 26, 38, rc("darkwood", 0))
    # Turret upper window niche (y=38..43)
    cv.rect(8, 39, 25, 43, rc("pavement", 2))
    cv.rect(13, 39, 20, 42, rc("green", 3))
    cv.rect(15, 40, 18, 41, rc("green", 5))

    # --- Right Verdigris-Copper Hooded Dormer (x=45..63, y=19..41) ---
    for y in range(19, 30):
        half = 2 + (y - 19) * 7 // 10
        cv.hline(54 - half, 54 + half, y, rc("teal", 4 if y < 25 else 3))
        cv.px(54 - half + 1, y, rc("teal", 5))
        cv.px(54 + half, y, rc("teal", 1))
    cv.rect(48, 30, 60, 40, rc("pavement", 2))
    cv.frame(50, 31, 58, 39, rc("darkwood", 1))
    cv.rect(51, 32, 57, 38, rc("pink", 1))
    cv.rect(52, 33, 55, 37, rc("pink", 4))
    cv.px(53, 34, rc("white", 6))

    # Main Verdigris-Copper Gutter & Cornice (y=42..44)
    cv.hline(4, 72, 42, rc("teal", 4))
    cv.hline(4, 72, 43, rc("teal", 1))
    cv.hline(5, 71, 44, rc("darkwood", 0))

    # --- Upper Story Plum-Stone & Dark-Timber Laboratory Facade (x=6..70, y=45..68) ---
    draw_ashlar_masonry(cv, 6, 45, 70, 68, ramp="pavement", course_h=5, block_w=8, seed=88)
    cv.vline(6, 45, 68, rc("ink", 0))
    cv.vline(70, 45, 68, rc("ink", 0))
    for tx in (29, 47):
        cv.vline(tx, 45, 68, rc("darkwood", 1))
        cv.vline(tx + 1, 45, 68, rc("wood", 2))

    # Upper laboratory arched windows with glowing retorts (left & right)
    for wx0, wx1, glow_ramp in [(11, 25, "green"), (51, 65, "pink")]:
        cv.rect(wx0, 48, wx1, 61, rc("darkwood", 0))
        cv.hline(wx0 + 1, wx1 - 1, 47, rc("darkwood", 0))
        cv.rect(wx0 + 1, 48, wx1 - 1, 60, rc("ink", 1))
        # Glowing alchemical alembic inside upper lab
        mid = (wx0 + wx1) // 2
        draw_potion_flask(cv, mid - 2, 59, glow_ramp, "round")
        draw_potion_flask(cv, mid + 3, 59, "yellow" if glow_ramp == "green" else "teal", "tall")
        cv.vline(mid, 48, 60, rc("darkwood", 1))
        cv.hline(wx0, wx1, 54, rc("darkwood", 1))
        cv.hline(wx0 - 1, wx1 + 1, 61, rc("stone", 4))

    # Central stone alchemical moon-and-mortar relief plaque (x=33..43, y=49..60 — zero text!)
    cv.rect(33, 49, 43, 60, rc("stone", 2))
    cv.frame(34, 50, 42, 59, rc("teal", 3))
    cv.rect(35, 51, 41, 58, rc("ink", 1))
    # Crescent moon + emerald star drop
    cv.px(38, 52, rc("yellow", 5))
    cv.px(37, 53, rc("yellow", 5))
    cv.px(36, 54, rc("yellow", 4))
    cv.px(37, 55, rc("yellow", 5))
    cv.px(38, 56, rc("yellow", 4))
    cv.px(40, 54, rc("green", 5))

    # --- Hanging Brass Cauldron Sign on Right Iron Bracket (x=68..79, y=52..70) ---
    cv.hline(70, 78, 53, rc("kuro", 0))
    cv.hline(71, 77, 54, rc("steel", 2))
    cv.px(72, 55, rc("yellow", 3))
    cv.px(77, 55, rc("yellow", 3))
    # Bubbling emerald potion froth rising from cauldron rim (y=56..59)
    cv.hline(72, 77, 58, rc("green", 4))
    cv.px(73, 57, rc("green", 5))
    cv.px(75, 56, rc("teal", 5))
    cv.px(76, 57, rc("green", 4))
    cv.px(74, 58, rc("white", 6))
    # Gilded brass cauldron belly, rim, side ears & 3 feet (x=70..79, y=59..68)
    cv.hline(71, 78, 59, rc("yellow", 5))
    cv.hline(71, 78, 60, rc("orange", 2))
    cv.rect(71, 61, 78, 66, rc("yellow", 3))
    cv.rect(72, 61, 75, 65, rc("yellow", 4))
    cv.px(72, 62, rc("yellow", 5))
    cv.px(70, 62, rc("yellow", 4))  # left handle ring
    cv.px(79, 62, rc("orange", 3))  # right handle ring
    cv.hline(72, 77, 67, rc("orange", 2))
    cv.px(72, 68, rc("yellow", 2))
    cv.px(75, 68, rc("yellow", 2))
    cv.px(77, 68, rc("orange", 1))

    # --- Shopfront Verdigris-Copper 3/4 Canopy & Dried Herb Bundles (y=65..76) ---
    # Sloped copper shopfront awning (y=67..72 — clear 3/4 top strip!)
    cv.hline(6, 70, 67, rc("darkwood", 1))
    cv.hline(5, 71, 68, rc("teal", 5))
    cv.hline(4, 72, 69, rc("teal", 4))
    cv.hline(4, 72, 70, rc("teal", 3))
    cv.hline(4, 72, 71, rc("teal", 1))
    # Hanging dried herb bundles suspended along left & right shopfront eaves!
    herb_specs = [
        (9, "midori"),
        (14, "pink"),
        (19, "moss"),
        (24, "red"),
        (28, "straw"),
        (50, "pink"),
        (55, "midori"),
        (60, "straw"),
        (65, "moss"),
    ]
    for hx, hramp in herb_specs:
        cv.px(hx, 72, rc("straw", 4))  # twine tie
        cv.hline(hx - 1, hx + 1, 73, rc(hramp, 4))
        cv.hline(hx - 1, hx + 1, 74, rc(hramp, 3))
        cv.px(hx - 1, 75, rc(hramp, 5))
        cv.px(hx + 1, 75, rc(hramp, 2))
        cv.px(hx, 76, rc(hramp, 4))

    # --- Ground-Floor Dark-Green Wood & Stone Apothecary Shopfront (x=6..69, y=72..107) ---
    draw_ashlar_masonry(cv, 6, 72, 69, 106, ramp="pavement", course_h=5, block_w=8, seed=57)
    cv.vline(6, 72, 107, rc("ink", 0))
    cv.vline(69, 72, 107, rc("ink", 0))

    # Left & Right Apothecary Display Windows with Glowing Emerald & Violet Flasks!
    for wx0, wx1, flasks in [
        (8, 30, [(12, "green", "round"), (19, "pink", "tall"), (25, "teal", "round")]),
        (49, 67, [(53, "pink", "round"), (59, "green", "tall"), (64, "yellow", "round")]),
    ]:
        cv.rect(wx0, 76, wx1, 98, rc("midori", 0))
        cv.frame(wx0 + 1, 77, wx1 - 1, 97, rc("midori", 3))
        cv.rect(wx0 + 2, 78, wx1 - 2, 96, rc("ink", 0))
        # Upper shelf of glowing potion flasks (y_bot=86)
        for fx, fr, fshape in flasks:
            draw_potion_flask(cv, fx, 85, fr, fshape)
        cv.hline(wx0 + 2, wx1 - 2, 86, rc("wood", 4))
        # Lower shelf of contrasting glowing potion flasks (y_bot=95)
        for i, (fx, fr, fshape) in enumerate(flasks):
            alt_r = "pink" if fr == "green" else ("green" if fr == "pink" else "teal")
            alt_s = "tall" if fshape == "round" else "round"
            draw_potion_flask(cv, fx, 95, alt_r, alt_s)
        # Subtle leaded mullion + specular glass glint
        cv.px(wx0 + 3, 79, rc("glass", 6))
        cv.px(wx0 + 4, 80, rc("glass", 5))
        # Carved dark-green wood wainscoting below window (y=99..104)
        cv.hline(wx0, wx1, 98, rc("midori", 4))
        cv.rect(wx0, 99, wx1, 104, rc("midori", 1))
        for px_p in range(wx0 + 2, wx1 - 3, 5):
            cv.rect(px_p, 100, px_p + 2, 103, rc("midori", 2))

    # --- Entrance Door at dx=2 (x=32..47, y=73..107) ---
    cv.rect(32, 73, 47, 106, rc("stone", 3))
    cv.vline(32, 74, 106, rc("stone", 4))
    cv.vline(47, 74, 106, rc("pavement", 1))
    cv.hline(33, 46, 73, rc("teal", 4))
    # Recessed apothecary door in deep forest-verdigris & dark oak (x=34..45, y=75..105)
    cv.rect(34, 75, 45, 105, rc("midori", 0))
    cv.rect(35, 76, 44, 105, rc("midori", 2))
    # Stained-glass potion-drop transom (y=76..82)
    cv.rect(36, 77, 43, 82, rc("ink", 1))
    cv.rect(37, 78, 39, 81, rc("green", 4))
    cv.px(38, 79, rc("green", 5))
    cv.rect(40, 78, 42, 81, rc("pink", 4))
    cv.px(41, 79, rc("pink", 5))
    cv.hline(35, 44, 83, rc("darkwood", 1))
    # Door panels + brass serpent-ring handle
    cv.rect(36, 85, 43, 93, rc("midori", 1))
    cv.frame(37, 86, 42, 92, rc("midori", 3))
    cv.rect(36, 95, 43, 103, rc("midori", 1))
    cv.rect(41, 93, 42, 95, rc("yellow", 4))
    cv.px(41, 93, rc("yellow", 5))

    # Exterior wooden herb crate & stoneware jar by left plinth (x=8..16, y=100..107)
    cv.rect(8, 102, 14, 107, rc("wood", 3))
    cv.hline(8, 14, 102, rc("cedar", 5))
    cv.frame(8, 102, 14, 107, rc("darkwood", 1))
    cv.hline(9, 13, 101, rc("foliage", 4))
    cv.px(10, 100, rc("foliage", 5))
    cv.px(12, 100, rc("pink", 4))
    # Glazed ceramic jar beside crate
    cv.rect(16, 103, 19, 107, rc("teal", 3))
    cv.px(17, 104, rc("teal", 5))
    cv.hline(16, 19, 102, rc("cedar", 4))

    # --- Flagstone Base & Centered Doorstep at dx=2 (x=32..47) ---
    cv.hline(6, 69, 105, rc("pavement", 3))
    cv.hline(6, 69, 106, rc("pavement", 1))
    cv.hline(6, 69, 107, rc("ink", 0))
    cv.rect(32, 106, 47, 108, rc("stone", 4))
    cv.hline(33, 46, 106, rc("stone", 5))
    cv.hline(32, 47, 108, rc("pavement", 1))
    cv.hline(32, 47, 109, rc("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 3. wz-ogv2-bld-owl-post-tower.png (64x128, 4x8 tiles) — Entrance dx=1..2
# ---------------------------------------------------------------------------


def _draw_perched_owl(cv: Canvas, cx: int, y_feet: int, kind: str = "snowy") -> None:
    """Crisp pixel owl perched in belfry arch (6x9 px)."""
    if kind == "snowy":
        body_hi, body_mid, body_sh = rc("white", 6), rc("white", 5), rc("coolwhite", 2)
        wing_sp = rc("kuro", 3)
    elif kind == "tawny":
        body_hi, body_mid, body_sh = rc("cedar", 5), rc("wood", 4), rc("wood", 2)
        wing_sp = rc("cream", 5)
    else:
        body_hi, body_mid, body_sh = rc("cha", 6), rc("cha", 4), rc("cha", 2)
        wing_sp = rc("cream", 4)

    # Plump body (y_feet-5 .. y_feet-1)
    cv.rect(cx - 2, y_feet - 5, cx + 2, y_feet - 1, body_mid)
    cv.vline(cx - 2, y_feet - 5, y_feet - 2, body_hi)
    cv.vline(cx + 2, y_feet - 5, y_feet - 1, body_sh)
    cv.px(cx - 1, y_feet - 3, wing_sp)
    cv.px(cx + 1, y_feet - 2, wing_sp)
    # Round head + ear tufts (y_feet-8 .. y_feet-6)
    cv.rect(cx - 2, y_feet - 7, cx + 2, y_feet - 6, body_hi if kind == "snowy" else body_mid)
    cv.px(cx - 2, y_feet - 8, body_mid)
    cv.px(cx + 2, y_feet - 8, body_sh)
    # Amber owl eyes + tiny hooked beak
    cv.px(cx - 1, y_feet - 6, rc("yellow", 5))
    cv.px(cx + 1, y_feet - 6, rc("yellow", 4))
    cv.px(cx, y_feet - 5, rc("orange", 3))
    # Talons on perch
    cv.px(cx - 1, y_feet, rc("orange", 4))
    cv.px(cx + 1, y_feet, rc("orange", 4))


def make_wz_bld_owl_post_tower() -> Canvas:
    cv = Canvas(64, 128)

    draw_contact_shadow(cv, 5, 124, 57, right_ext=3, y_top_right=96)

    # --- Brass Owl-and-Crescent Weathervane Finial (x=28..35, y=1..9) ---
    cv.vline(31, 1, 9, rc("yellow", 4))
    cv.px(31, 1, rc("yellow", 5))
    # Crossbar & tiny golden perched owl silhouette on weathervane
    cv.hline(28, 35, 5, rc("yellow", 3))
    cv.px(28, 5, rc("yellow", 5))
    cv.rect(30, 2, 32, 4, rc("yellow", 5))
    cv.px(33, 3, rc("orange", 3))
    cv.rect(30, 8, 32, 9, rc("orange", 2))

    # --- Tall Conical 3/4 Blue-Slate Spire Roof (y=9..44, ~30% height) ---
    for y in range(9, 43):
        t = (y - 9) / 33.0
        half = int(round(2 + (t ** 0.92) * 26))
        lx, rx = 31 - half, 32 + half
        span = max(1, rx - lx)
        course = (y - 9) // 4
        in_c = (y - 9) % 4
        for x in range(lx, rx + 1):
            nx = (x - lx) / span
            stag = (course % 2) * 2
            shingle = (x + stag) % 5 == 0
            h = _hash2(x // 3, course, 203)

            if in_c == 3 or (shingle and y > 13):
                idx = 2 if nx < 0.45 else 1
            elif nx < 0.22:
                idx = 6 if in_c == 0 else 5
            elif nx < 0.50:
                idx = 5 if h > 110 else 4
            elif nx < 0.78:
                idx = 3 if h > 80 else 2
            else:
                idx = 1
            cv.px(x, y, rc("kawara", idx))
        cv.px(lx, y, rc("ink", 0))
        cv.px(rx, y, rc("ink", 0))

    # Curved 3/4 elliptical cone eave lip dipping 3px lower in front!
    for x in range(3, 61):
        dx_norm = (x - 31.5) / 28.5
        dip = int(round((1.0 - dx_norm * dx_norm) * 3))
        ey = 41 + dip
        cv.px(x, ey - 1, rc("kawara", 6 if x < 34 else 4))
        cv.px(x, ey, rc("kawara", 3 if x < 34 else 2))
        cv.px(x, ey + 1, rc("ink", 0))

    # Gabled Lucarne Owl-Flight Dormer on Front Cone Slope (x=25..38, y=22..37)
    for y in range(22, 29):
        half = 1 + (y - 22)
        cv.hline(31 - half, 32 + half, y, rc("stone", 5 if y < 25 else 4))
        cv.px(31 - half, y, rc("kawara", 5))
        cv.px(32 + half, y, rc("kawara", 2))
    cv.rect(27, 29, 36, 36, rc("stone", 4))
    cv.rect(29, 30, 34, 35, rc("ink", 0))
    cv.hline(30, 33, 29, rc("ink", 0))
    cv.hline(28, 35, 36, rc("wood", 4))  # landing perch!

    # --- Open Belfry Owl Roost Arcade (x=8..55, y=45..72) ---
    draw_ashlar_masonry(cv, 8, 45, 55, 71, ramp="stone", course_h=5, block_w=7, seed=11, cylindrical=True)
    cv.vline(8, 45, 71, rc("stone", 0))
    cv.vline(55, 45, 71, rc("stone", 0))
    cv.hline(8, 55, 45, rc("stone", 1))

    # Three open pointed stone roost arches (left, center, right)
    arches = [
        (11, 20, "tawny", False),
        (25, 38, "snowy", False),
        (43, 52, "russet", True),
    ]
    for ax0, ax1, owl_kind, has_letter in arches:
        # Stone arch frame
        cv.frame(ax0 - 1, 49, ax1 + 1, 68, rc("stone", 5 if ax0 < 35 else 3))
        cv.rect(ax0, 50, ax1, 67, rc("ink", 0))
        cv.hline(ax0 + 1, ax1 - 1, 49, rc("ink", 0))
        cv.hline(ax0 + 2, ax1 - 2, 48, rc("ink", 0))
        # Deep indigo night-sky roost interior + wooden perch bar
        cv.rect(ax0 + 1, 51, ax1 - 1, 64, rc("navy", 0))
        cv.hline(ax0, ax1, 64, rc("wood", 4))
        cv.hline(ax0, ax1, 65, rc("darkwood", 1))
        # Perched Owl!
        ocx = (ax0 + ax1) // 2
        _draw_perched_owl(cv, ocx, 64, owl_kind)
        if has_letter:
            # Tiny parchment letter with crimson wax seal held by right post owl!
            cv.rect(ocx - 2, 60, ocx + 1, 62, rc("cream", 6))
            cv.px(ocx, 61, rc("red", 3))
        # Stone sill with faint white feather/roost marks
        cv.hline(ax0 - 1, ax1 + 1, 68, rc("concrete", 5))
        cv.px(ax0 + 1, 68, rc("white", 6))

    # Corbelled stone stringcourse ledge (y=70..74)
    cv.hline(6, 57, 70, rc("concrete", 6))
    cv.hline(6, 57, 71, rc("stone", 4))
    cv.hline(7, 56, 72, rc("stone", 2))
    for cx_c in range(9, 55, 6):
        cv.rect(cx_c, 73, cx_c + 1, 74, rc("stone", 1))

    # --- Middle Ashlar Tower Shaft & Brass Parcel Chute (x=7..56, y=73..95) ---
    draw_ashlar_masonry(cv, 7, 73, 56, 95, ramp="stone", course_h=5, block_w=8, seed=64, cylindrical=True)
    cv.vline(7, 73, 95, rc("stone", 0))
    cv.vline(56, 73, 95, rc("stone", 0))
    # Corner stone quoins
    for qy in range(74, 94, 5):
        cv.rect(8, qy, 11, qy + 2, rc("concrete", 5))
        cv.rect(52, qy, 55, qy + 2, rc("stone", 2))

    # Left Gothic lancet window (x=13..19, y=77..90)
    cv.rect(13, 78, 19, 89, rc("darkwood", 0))
    cv.hline(14, 18, 77, rc("darkwood", 0))
    cv.rect(14, 78, 18, 88, rc("orange", 4))
    cv.rect(15, 79, 17, 86, rc("yellow", 5))
    cv.vline(16, 78, 88, rc("darkwood", 1))
    cv.hline(13, 19, 83, rc("darkwood", 1))
    cv.hline(12, 20, 90, rc("concrete", 5))

    # Center Gilded Post-Horn & Wax-Sealed Envelope Emblem Plaque (x=24..39, y=77..88 — zero text!)
    cv.rect(24, 77, 39, 88, rc("stone", 2))
    cv.frame(25, 78, 38, 87, rc("yellow", 3))
    cv.rect(26, 79, 37, 86, rc("navy", 1))
    # Sealed parchment envelope + golden wings/horn motif
    cv.rect(29, 80, 34, 83, rc("cream", 6))
    cv.px(31, 81, rc("red", 3))
    cv.px(32, 81, rc("red", 4))
    cv.hline(27, 28, 81, rc("yellow", 5))
    cv.hline(35, 36, 81, rc("yellow", 4))
    # Curved golden post horn below envelope
    cv.hline(29, 34, 85, rc("yellow", 4))
    cv.px(28, 84, rc("yellow", 5))
    cv.px(35, 84, rc("yellow", 5))
    cv.px(35, 85, rc("orange", 3))

    # --- Brass Parcel Chute on Right Tower Wall (x=44..55, y=76..103) ---
    # Hooded upper brass intake mouth (y=76..82)
    cv.rect(45, 76, 54, 78, rc("yellow", 4))
    cv.hline(46, 53, 76, rc("yellow", 5))
    cv.rect(46, 79, 53, 82, rc("ink", 0))
    # Brown paper parcel tied with string + red wax seal sliding into chute!
    cv.rect(47, 79, 52, 82, rc("cedar", 4))
    cv.hline(47, 52, 79, rc("cedar", 5))
    cv.vline(49, 79, 82, rc("straw", 5))
    cv.px(50, 80, rc("red", 4))
    # Polished angled brass chute tube with riveted straps (y=83..95)
    for y in range(83, 96):
        cv.px(45, y, rc("orange", 1))
        cv.px(46, y, rc("yellow", 5))
        cv.px(47, y, rc("yellow", 4))
        cv.rect(48, y, 51, y, rc("yellow", 3))
        cv.px(52, y, rc("orange", 2))
        cv.px(53, y, rc("yellow", 1))
    for strap_y in (84, 89, 94):
        cv.hline(44, 54, strap_y, rc("steel", 2))
        cv.px(45, strap_y, rc("steel", 5))
        cv.px(53, strap_y, rc("steel", 4))
    # Lower 3/4 brass parcel receiving hopper box (x=45..55, y=95..103)
    cv.hline(45, 55, 95, rc("yellow", 5))
    cv.hline(45, 55, 96, rc("yellow", 4))  # visible 3/4 hopper top rim
    cv.rect(45, 97, 55, 102, rc("yellow", 3))
    cv.frame(45, 97, 55, 102, rc("orange", 1))
    cv.rect(47, 98, 53, 100, rc("cedar", 5))  # corner of delivered parcel peeking out

    # --- Ground-Floor Battered Stone Base & Arched Entrance at dx=1..2 (x=16..47) ---
    draw_ashlar_masonry(cv, 5, 96, 58, 123, ramp="stone", course_h=5, block_w=8, seed=92, cylindrical=True)
    cv.vline(5, 96, 123, rc("stone", 0))
    cv.vline(58, 96, 123, rc("stone", 0))
    cv.hline(5, 58, 95, rc("concrete", 5))
    cv.hline(5, 58, 96, rc("stone", 3))

    # Grand Moulded Stone Gothic Archway spanning dx=1..2 (x=16..47, y=97..122)
    cv.rect(17, 101, 46, 122, rc("concrete", 4))
    cv.hline(18, 45, 99, rc("concrete", 5))
    cv.hline(19, 44, 98, rc("concrete", 5))
    cv.hline(21, 42, 97, rc("concrete", 6))
    cv.vline(17, 101, 122, rc("concrete", 5))
    cv.vline(46, 101, 122, rc("stone", 2))

    # Recessed double studded oak post-office doors (x=20..43, y=100..122)
    cv.rect(20, 101, 43, 122, rc("darkwood", 0))
    cv.hline(21, 42, 100, rc("darkwood", 0))
    cv.hline(23, 40, 99, rc("darkwood", 0))
    # Arched leaded-glass fanlight (y=100..106)
    cv.rect(22, 101, 41, 106, rc("orange", 4))
    cv.rect(25, 102, 38, 105, rc("yellow", 5))
    cv.vline(31, 100, 106, rc("darkwood", 1))
    cv.vline(32, 100, 106, rc("darkwood", 1))
    cv.line(25, 106, 29, 101, rc("darkwood", 1))
    cv.line(38, 106, 34, 101, rc("darkwood", 1))
    cv.hline(20, 43, 107, rc("darkwood", 1))

    # Double oak door leaves (x=21..31 and x=32..42, y=108..122)
    cv.rect(21, 108, 31, 122, rc("wood", 3))
    cv.rect(32, 108, 42, 122, rc("wood", 2))
    cv.vline(31, 108, 122, rc("darkwood", 0))
    cv.vline(32, 108, 122, rc("darkwood", 1))
    # Iron strap hinges + brass mail slots + brass owl-ring knockers
    for hy in (110, 119):
        cv.hline(21, 26, hy, rc("kuro", 1))
        cv.hline(37, 42, hy, rc("kuro", 1))
    cv.rect(25, 114, 28, 115, rc("yellow", 4))  # left brass letter slot
    cv.rect(35, 114, 38, 115, rc("yellow", 3))  # right brass letter slot
    cv.px(29, 112, rc("yellow", 5))
    cv.px(34, 112, rc("yellow", 5))

    # Flanking warm brass lanterns on left stone pier
    draw_wall_lantern(cv, 12, 102)

    # --- Wide Stepped Stone Threshold across dx=1..2 (x=16..47, y=122..125) ---
    cv.hline(5, 58, 122, rc("flagstone", 3))
    cv.hline(5, 58, 123, rc("pavement", 1))
    cv.rect(16, 122, 47, 124, rc("concrete", 5))
    cv.hline(17, 46, 122, rc("concrete", 6))
    cv.hline(16, 47, 124, rc("stone", 2))
    cv.hline(16, 47, 125, rc("pavement", 0))

    return cv


# ---------------------------------------------------------------------------
# 4. wz-ogv2-great-hall-feast-table.png (64x32, 4x2 tiles)
# ---------------------------------------------------------------------------


def _draw_goblet(cv: Canvas, x: int, y_base: int) -> None:
    """2x3 golden goblet with ruby wine glint."""
    cv.hline(x, x + 1, y_base - 2, rc("yellow", 5))
    cv.px(x + 1, y_base - 2, rc("red", 3))
    cv.px(x, y_base - 1, rc("yellow", 4))
    cv.hline(x, x + 1, y_base, rc("orange", 3))


def _draw_candelabra(cv: Canvas, cx: int, y_base: int) -> None:
    """3-branch Great Hall gilded brass candelabra (7px wide, 9px tall)."""
    # Base foot & stem
    cv.hline(cx - 1, cx + 1, y_base, rc("orange", 2))
    cv.px(cx, y_base, rc("yellow", 4))
    cv.vline(cx, y_base - 5, y_base - 1, rc("yellow", 4))
    # Curved 3-branch arms
    cv.hline(cx - 3, cx + 3, y_base - 4, rc("yellow", 3))
    cv.px(cx - 3, y_base - 5, rc("yellow", 4))
    cv.px(cx + 3, y_base - 5, rc("yellow", 3))
    # 3 white wax tapers + golden flames
    for tx, ty in [(cx - 3, y_base - 6), (cx, y_base - 7), (cx + 3, y_base - 6)]:
        cv.px(tx, ty, rc("cream", 6))
        cv.px(tx, ty - 1, rc("yellow", 5))
        cv.px(tx, ty - 2, rc("orange", 4))


def make_wz_great_hall_feast_table() -> Canvas:
    cv = Canvas(64, 32)

    # Contact shadow under table & foreground bench (y=28..30)
    draw_contact_shadow(cv, 3, 29, 60, right_ext=2)
    cv.hline(5, 59, 25, rc("ink", 0))  # under-table deep floor shadow

    # --- Rear Oak Bench Peeking Above North Table Edge (x=5..58, y=3..6) ---
    cv.hline(6, 57, 3, rc("wood", 1))
    cv.hline(5, 58, 4, rc("cedar", 4))
    cv.hline(5, 58, 5, rc("wood", 3))
    cv.px(5, 4, rc("darkwood", 1))
    cv.px(58, 4, rc("darkwood", 1))

    # --- Long Great Hall Oak Tabletop 3/4 Plane (x=2..61, y=6..18 — 13px deep!) ---
    cv.frame(2, 6, 61, 18, rc("darkwood", 1))
    for y in range(7, 18):
        for x in range(3, 61):
            plank_seam = y in (10, 14)
            joint = (x + (y // 4) * 11) % 19 == 0
            h = _hash2(x, y, 401)
            if plank_seam:
                c = rc("wood", 3)
            elif joint:
                c = rc("wood", 4)
            elif y == 7:
                c = rc("cedar", 6 if x < 48 else 5)
            else:
                tone = 5 if (x < 45 and h > 70) else 4
                c = rc("cedar", tone)
            cv.px(x, y, c)
    # Thick carved front oak apron & bevel (y=18..20)
    cv.hline(2, 61, 18, rc("cedar", 5))
    cv.hline(2, 61, 19, rc("wood", 2))
    cv.hline(3, 60, 20, rc("darkwood", 1))
    # Heavy trestle legs visible at ends & gaps (y=20..26)
    for lx in (5, 29, 55):
        cv.rect(lx, 20, lx + 2, 26, rc("darkwood", 2))
        cv.vline(lx, 20, 26, rc("wood", 3))

    # --- Lavish Wizard Feast Spread on the 3/4 Tabletop ---
    # 1) Left Fruit Compote Bowl (x=6..12, y=9..15)
    cv.hline(6, 12, 14, rc("yellow", 3))
    cv.hline(7, 11, 15, rc("orange", 2))
    cv.rect(7, 11, 11, 13, rc("red", 3))
    cv.px(7, 11, rc("red", 5))       # ruby apple
    cv.px(9, 10, rc("green", 4))     # green grapes
    cv.px(10, 11, rc("green", 5))
    cv.px(11, 12, rc("pink", 2))     # damson plum
    cv.px(8, 12, rc("yellow", 5))    # golden pear

    # 2) Center Golden Roast Turkey Platter (x=26..37, y=8..15)
    cv.rect(26, 12, 37, 15, rc("steel", 5))
    cv.hline(27, 36, 11, rc("white", 5))
    cv.hline(27, 36, 15, rc("steel", 3))
    # Herb garnish bed
    cv.hline(27, 36, 14, rc("green", 3))
    cv.px(27, 13, rc("green", 4))
    cv.px(36, 13, rc("green", 4))
    # Plump glazed golden roast bird
    cv.rect(28, 9, 34, 13, rc("orange", 3))
    cv.rect(29, 9, 33, 11, rc("orange", 4))
    cv.hline(30, 32, 9, rc("yellow", 4))
    cv.px(30, 10, rc("yellow", 5))
    # Drumstick + white paper frill on right
    cv.hline(34, 35, 11, rc("orange", 4))
    cv.px(36, 11, rc("white", 6))

    # 3) Mid-left Crusted Shepherd's Pie / Bread Basket (x=19..24, y=10..15)
    cv.rect(19, 12, 24, 14, rc("wood", 3))
    cv.rect(19, 10, 24, 12, rc("cedar", 5))
    cv.px(20, 10, rc("yellow", 5))
    cv.px(22, 11, rc("orange", 3))

    # 4) Mid-right Glazed Roast Ham & Berry Pudding (x=39..45, y=10..15)
    cv.hline(39, 45, 14, rc("steel", 5))
    cv.rect(40, 10, 44, 13, rc("red", 3))
    cv.hline(41, 43, 10, rc("pink", 4))
    cv.px(41, 11, rc("red", 5))
    cv.px(43, 12, rc("yellow", 4))

    # 5) Right Golden Goblet Pitcher & Berry Tart (x=52..58, y=9..15)
    cv.rect(52, 11, 57, 14, rc("cedar", 5))
    cv.rect(53, 11, 56, 13, rc("maple", 3))
    cv.px(54, 11, rc("red", 5))
    cv.px(55, 12, rc("yellow", 5))

    # 6) Place-Setting Pewter Plates & Golden Goblets along North & South Edges
    for px_plate in (13, 23, 38, 50):
        cv.rect(px_plate, 15, px_plate + 2, 16, rc("white", 5))
        cv.px(px_plate + 1, 15, rc("cream", 6))
    for gx, gy in [(4, 10), (17, 9), (25, 9), (38, 9), (46, 16), (11, 16), (21, 16), (58, 15)]:
        _draw_goblet(cv, gx, gy)

    # 7) Twin Tall 3-Branch Brass Candelabras (drawn after table so tapers rise cleanly!)
    _draw_candelabra(cv, 15, 12)
    _draw_candelabra(cv, 48, 12)

    # --- Foreground Long Oak Bench in 3/4 View (x=4..59, y=21..29) ---
    # Clear 4px 3/4 plank seat top (y=21..24)
    cv.frame(4, 21, 59, 25, rc("darkwood", 1))
    cv.hline(5, 58, 21, rc("cedar", 6))
    cv.hline(5, 58, 22, rc("cedar", 5))
    cv.hline(5, 58, 23, rc("cedar", 4))
    cv.hline(5, 58, 24, rc("wood", 4))
    # Front bench apron (y=25..26)
    cv.hline(4, 59, 25, rc("wood", 2))
    cv.hline(5, 58, 26, rc("darkwood", 1))
    # Four sturdy bench legs + stretcher rail (y=26..29)
    cv.hline(8, 55, 27, rc("darkwood", 2))
    for blx in (7, 22, 39, 54):
        cv.rect(blx, 26, blx + 2, 29, rc("wood", 2))
        cv.vline(blx, 26, 28, rc("cedar", 4))
        cv.px(blx + 2, 29, rc("darkwood", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. wz-ogv2-house-hourglass-pedestal.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------


def _draw_gem_hourglass(
    cv: Canvas,
    cx: int,
    gem_ramp: str,
    accent_ramp: str,
    fill_rows: int,
) -> None:
    """7px-wide crystal house-point hourglass (x=cx-3..cx+3, y=13..33)."""
    # Gilded brass top & bottom 3/4 collars (y=13..14 and y=32..33)
    cv.hline(cx - 3, cx + 3, 13, rc("yellow", 5))
    cv.hline(cx - 3, cx + 3, 14, rc("orange", 2))
    cv.hline(cx - 3, cx + 3, 32, rc("yellow", 4))
    cv.hline(cx - 3, cx + 3, 33, rc("orange", 2))

    # Hourglass bulb half-widths from y=15..31 (pinched waist at y=23)
    widths = {
        15: 3, 16: 3, 17: 3, 18: 3, 19: 2, 20: 2, 21: 2, 22: 1,
        23: 1,
        24: 1, 25: 2, 26: 2, 27: 3, 28: 3, 29: 3, 30: 3, 31: 3,
    }
    for y, hw in widths.items():
        # Deep shadowed crystal interior
        cv.hline(cx - hw, cx + hw, y, rc("ink", 0))
        # Left sunlit crystal wall + right cool glass wall
        cv.px(cx - hw, y, rc("glass", 5 if y not in (22, 23, 24) else 4))
        cv.px(cx + hw, y, rc("glass", 2))

    # Upper bulb reserve gems (y=19..22 funneling into neck)
    for y in range(19, 23):
        hw = max(0, widths[y] - 1)
        for x in range(cx - hw, cx + hw + 1):
            tone = 4 if x <= cx else 2
            cv.px(x, y, rc(gem_ramp, tone))
    cv.px(cx - 1, 19, rc(gem_ramp, 5))

    # Falling gem stream through pinched waist (y=23..25)
    cv.px(cx, 23, rc(gem_ramp, 5))
    cv.px(cx, 25, rc(accent_ramp, 4))

    # Lower bulb heaped conical gem mound (height varies by house standings!)
    y_top_pile = 31 - fill_rows
    for y in range(y_top_pile, 32):
        hw_max = widths[y] - 1
        # Conical heap narrower at peak
        cone_hw = min(hw_max, 1 + (y - y_top_pile))
        for x in range(cx - cone_hw, cx + cone_hw + 1):
            h = _hash2(x, y, cx * 13)
            if x < cx:
                c = rc(gem_ramp, 5 if h > 130 else 4)
            elif x == cx:
                c = rc(accent_ramp, 4) if h > 170 else rc(gem_ramp, 3)
            else:
                c = rc(gem_ramp, 2 if h > 90 else 1)
            cv.px(x, y, c)
    # Crisp jewel facet glints & glass specular shine
    cv.px(cx - 1, y_top_pile + 1, rc("white", 6))
    cv.px(cx - 2, 16, rc("white", 6))
    cv.px(cx - 2, 17, rc("glass", 6))
    cv.px(cx - 2, 27, rc("glass", 6))


def make_wz_house_hourglass_pedestal() -> Canvas:
    cv = Canvas(48, 48)

    # Contact shadow along base & right plinth edge
    draw_contact_shadow(cv, 2, 46, 45, right_ext=2, y_top_right=40)

    # --- Top Carved Oak & Brass 3/4 Cornice + House Crest Finials (x=4..43, y=1..12) ---
    # Central Gothic pediment crest with 4-house diamond jewel motif (x=18..29, y=1..5)
    cv.hline(22, 25, 1, rc("yellow", 5))
    cv.hline(20, 27, 2, rc("darkwood", 2))
    cv.rect(19, 3, 28, 5, rc("wood", 2))
    cv.frame(19, 3, 28, 5, rc("yellow", 3))
    cv.px(22, 4, rc("red", 4))
    cv.px(23, 4, rc("green", 4))
    cv.px(24, 4, rc("blue", 4))
    cv.px(25, 4, rc("yellow", 5))

    # 4 Brass finial spires aligned over the 4 house hourglasses (cx=10, 19, 28, 37)
    for fcx in (10, 19, 28, 37):
        cv.px(fcx, 3, rc("yellow", 5))
        cv.hline(fcx - 1, fcx + 1, 4, rc("yellow", 4))
        cv.px(fcx, 5, rc("orange", 3))

    # Clear 3/4 Top Oak & Brass Entablature Roof Plane (x=4..43, y=6..12)
    cv.frame(4, 6, 43, 10, rc("darkwood", 1))
    cv.hline(5, 42, 6, rc("cedar", 5))
    cv.hline(5, 42, 7, rc("cedar", 4))
    cv.hline(5, 42, 8, rc("wood", 4))
    cv.hline(5, 42, 9, rc("wood", 3))
    # Gilded frieze & dentil moulding (y=10..12)
    cv.hline(4, 43, 10, rc("yellow", 4))
    cv.hline(4, 43, 11, rc("darkwood", 2))
    for dx_m in range(6, 42, 3):
        cv.px(dx_m, 11, rc("yellow", 3))
    cv.hline(5, 42, 12, rc("darkwood", 0))

    # --- Quadruple Hourglass Cabinet Frame (x=5..42, y=13..34) ---
    # Deep recessed oak backboard behind hourglasses
    cv.rect(5, 13, 42, 34, rc("darkwood", 0))
    # 5 Carved dark-oak & fluted brass colonnettes (2px wide each: 5..6, 14..15, 23..24, 32..33, 41..42)
    for px0 in (5, 14, 23, 32, 41):
        cv.vline(px0, 13, 34, rc("wood", 4))
        cv.vline(px0 + 1, 13, 34, rc("darkwood", 2))
        # Brass capitals & bases
        cv.hline(px0, px0 + 1, 13, rc("yellow", 4))
        cv.hline(px0, px0 + 1, 23, rc("yellow", 3))
        cv.hline(px0, px0 + 1, 33, rc("yellow", 3))

    # 4 Sparkling House Gem Hourglasses (Ruby, Emerald, Sapphire, Topaz)
    _draw_gem_hourglass(cv, 10, "red", "orange", fill_rows=5)
    _draw_gem_hourglass(cv, 19, "green", "teal", fill_rows=6)
    _draw_gem_hourglass(cv, 28, "blue", "navy", fill_rows=4)
    _draw_gem_hourglass(cv, 37, "yellow", "orange", fill_rows=5)

    # --- Carved Oak Base Cabinet & House Shield Plaques (x=4..43, y=34..38) ---
    cv.hline(4, 43, 34, rc("cedar", 5))  # 3/4 top ledge of lower cabinet
    cv.rect(4, 35, 43, 38, rc("wood", 2))
    cv.frame(4, 35, 43, 38, rc("darkwood", 1))
    for scx, sramp in [(10, "red"), (19, "green"), (28, "blue"), (37, "yellow")]:
        cv.rect(scx - 2, 36, scx + 2, 37, rc("yellow", 3))
        cv.rect(scx - 1, 36, scx + 1, 37, rc(sramp, 4))

    # --- Two-Tier Stepped Stone Plinth in 3/4 View (y=39..45) ---
    # Upper stone step: visible 2px top tread (y=39..40) + 2px riser (y=41..42)
    cv.hline(3, 44, 39, rc("concrete", 6))
    cv.hline(3, 44, 40, rc("concrete", 4))
    cv.hline(3, 44, 41, rc("concrete", 3))
    cv.hline(3, 44, 42, rc("pavement", 2))
    cv.vline(3, 39, 42, rc("pavement", 1))
    cv.vline(44, 39, 42, rc("pavement", 0))

    # Lower wider stone step: visible 2px top tread (y=42..43) + 2px riser (y=44..45)
    cv.hline(1, 45, 42, rc("concrete", 5))
    cv.hline(4, 43, 42, rc("pavement", 2))  # riser base seam
    cv.hline(1, 45, 43, rc("concrete", 4))
    cv.hline(1, 45, 44, rc("concrete", 2))
    cv.hline(1, 45, 45, rc("pavement", 1))
    # Stone mortar joints on front risers
    for mx in (11, 23, 35):
        cv.vline(mx, 44, 45, rc("pavement", 0))
    for mx in (16, 30):
        cv.px(mx, 41, rc("pavement", 1))

    return cv


# ---------------------------------------------------------------------------
# 6. wz-ogv2-sorting-lectern-owl.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------


def _draw_floating_candle(cv: Canvas, x: int, y_flame: int, wax_h: int) -> None:
    """Enchanted midair Great Hall wax candle with glowing flame & wax drip."""
    # Flame (3px tall)
    cv.px(x, y_flame, rc("orange", 4))
    cv.px(x, y_flame + 1, rc("yellow", 5))
    cv.px(x, y_flame + 2, rc("white", 6))
    # Cream wax body (2px wide) + floating drip tail
    cv.rect(x, y_flame + 3, x + 1, y_flame + 2 + wax_h, rc("cream", 6))
    cv.vline(x + 1, y_flame + 3, y_flame + 2 + wax_h, rc("cream", 4))
    cv.px(x, y_flame + 3 + wax_h, rc("cream", 5))


def make_wz_sorting_lectern_owl() -> Canvas:
    cv = Canvas(48, 48)

    # Contact shadow around stepped stone dais
    draw_contact_shadow(cv, 2, 45, 44, right_ext=2, y_top_right=39)

    # --- Stepped Stone Dais in Clear 3/4 Perspective (y=24..44) ---
    # Upper stone dais top plane (x=6..41, y=24..34 — 11px deep 3/4 platform!)
    cv.frame(6, 24, 41, 35, rc("pavement", 1))
    for y in range(25, 35):
        for x in range(7, 41):
            joint = (x % 8 == 0) or (y == 30)
            if joint:
                c = rc("concrete", 3)
            elif y == 25:
                c = rc("concrete", 6)
            else:
                c = rc("concrete", 5 if x < 28 else 4)
            cv.px(x, y, c)
    # Upper dais stone front riser (x=6..41, y=35..37)
    cv.hline(6, 41, 35, rc("concrete", 6))
    cv.hline(6, 41, 36, rc("concrete", 3))
    cv.hline(6, 41, 37, rc("pavement", 2))
    for jx in (13, 34):
        cv.vline(jx, 36, 37, rc("pavement", 1))

    # Lower wider stone dais step: 3/4 tread (x=3..44, y=38..41) + riser (y=42..44)
    cv.frame(3, 38, 44, 44, rc("pavement", 0))
    for y in range(38, 42):
        for x in range(4, 44):
            c = rc("concrete", 5 if (y == 38 or x < 28) else 4)
            if x % 9 == 0:
                c = rc("concrete", 3)
            cv.px(x, y, c)
    cv.hline(6, 41, 38, rc("pavement", 1))  # upper riser base shadow
    cv.hline(4, 43, 42, rc("concrete", 3))
    cv.hline(4, 43, 43, rc("concrete", 2))
    cv.hline(3, 44, 44, rc("pavement", 1))
    for jx in (11, 36):
        cv.vline(jx, 42, 43, rc("pavement", 0))

    # --- Royal Purple & Gold-Trimmed Carpet Runner Cascading Down Dais (x=15..32, y=24..44) ---
    for y in range(24, 45):
        is_riser = y in (36, 37, 42, 43)
        is_fold = y in (35, 38, 41)
        # Gold border braid on left & right edges (x=15..16 and x=31..32)
        gold_c = rc("yellow", 5 if is_fold else (3 if is_riser else 4))
        cv.px(15, y, rc("rooftile", 0))
        cv.px(16, y, gold_c)
        cv.px(31, y, gold_c)
        cv.px(32, y, rc("rooftile", 0))
        # Royal purple velvet pile (x=17..30)
        for x in range(17, 31):
            weave = (x + y) % 3 == 0
            if is_riser:
                c = rc("pink", 0) if weave else rc("rooftile", 0)
            elif is_fold:
                c = rc("pink", 2)
            else:
                c = rc("pink", 1) if (x < 25 and weave) else rc("rooftile", 1)
            cv.px(x, y, c)
    # Golden carpet fringe along bottom edge (y=44)
    for fx in range(16, 32):
        cv.px(fx, 44, rc("yellow", 5 if fx % 2 == 0 else 3))

    # Lectern contact shadow on upper dais carpet (x=17..31, y=31..33)
    cv.hline(17, 31, 32, rc("ink", 0))
    cv.hline(18, 30, 33, rc("ink", 0))

    # --- Gilded Brass Spread-Wing Owl Headmaster Lectern (x=9..38, y=6..32) ---
    # 1) Carved Dark-Oak & Fluted Brass Hexagonal Pedestal Base (x=18..29, y=26..32)
    cv.hline(18, 29, 31, rc("yellow", 3))
    cv.hline(17, 30, 32, rc("orange", 2))
    cv.rect(19, 28, 28, 30, rc("darkwood", 2))
    cv.vline(20, 28, 30, rc("wood", 4))
    cv.hline(19, 28, 28, rc("yellow", 4))
    # Sculpted golden orb & owl talons (x=20..27, y=24..27)
    cv.rect(21, 25, 26, 27, rc("yellow", 3))
    cv.rect(22, 25, 24, 26, rc("yellow", 5))
    cv.px(21, 26, rc("orange", 4))  # left talon
    cv.px(26, 26, rc("orange", 3))  # right talon

    # 2) Majestic Sweeping Gilded Brass Wings (x=9..20 left, x=27..38 right, y=10..23)
    # Wing silhouette rows: (y, outer_dx, inner_dx) relative to center 23..24
    wing_rows = [
        (10, 14, 10),
        (11, 14, 8),
        (12, 14, 6),
        (13, 13, 4),
        (14, 13, 4),
        (15, 12, 4),
        (16, 11, 4),
        (17, 10, 4),
        (18, 9, 4),
        (19, 8, 4),
        (20, 7, 3),
        (21, 6, 3),
        (22, 5, 3),
    ]
    for wy, out_d, in_d in wing_rows:
        # Left sunlit golden wing (x = 23 - out_d .. 23 - in_d)
        lx0, lx1 = 23 - out_d, 23 - in_d
        for x in range(lx0, lx1 + 1):
            feather = (x + wy) % 3
            if x == lx0 or wy == 10:
                c = rc("yellow", 5)
            elif feather == 0:
                c = rc("orange", 3)
            elif feather == 1:
                c = rc("yellow", 5)
            else:
                c = rc("yellow", 4)
            cv.px(x, wy, c)
        cv.px(lx0 - 1, wy, rc("yellow", 1) if wy > 11 else TRANSPARENT)

        # Right shaded sculpted brass wing (x = 24 + in_d .. 24 + out_d)
        rx0, rx1 = 24 + in_d, 24 + out_d
        for x in range(rx0, rx1 + 1):
            feather = (x + wy) % 3
            if wy == 10:
                c = rc("yellow", 4)
            elif feather == 0:
                c = rc("orange", 2)
            elif feather == 1:
                c = rc("yellow", 4)
            else:
                c = rc("yellow", 3)
            cv.px(x, wy, c)
        if wy > 11:
            cv.px(rx1 + 1, wy, rc("yellow", 0))

    # 3) Sculpted Brass Owl Torso & Head (x=20..27, y=13..25)
    cv.rect(20, 18, 27, 24, rc("yellow", 3))
    cv.rect(21, 18, 24, 23, rc("yellow", 4))
    # Scalloped breast feathers
    for fy in (19, 21, 23):
        for fx in (21, 23, 25):
            cv.px(fx, fy, rc("yellow", 5 if fx < 24 else 4))
            cv.px(fx, fy + 1, rc("orange", 2))
    # Noble brass owl head, ear tufts, gem eyes & hooked beak (y=13..18)
    cv.rect(20, 14, 27, 17, rc("yellow", 4))
    cv.px(20, 13, rc("yellow", 5))  # left ear tuft
    cv.px(27, 13, rc("yellow", 3))  # right ear tuft
    cv.hline(21, 26, 14, rc("yellow", 5))
    cv.px(21, 15, rc("white", 6))   # gleaming left eye
    cv.px(22, 15, rc("orange", 4))
    cv.px(25, 15, rc("orange", 4))
    cv.px(26, 15, rc("yellow", 5))  # gleaming right eye
    cv.hline(23, 24, 16, rc("yellow", 5))
    cv.hline(23, 24, 17, rc("orange", 3))  # hooked beak

    # 4) Slanted 3/4 Brass Book Rest & Open Spell Tome Atop Lectern (x=14..33, y=5..13)
    # Brass lectern desk tray (visible 3/4 top & front lip)
    cv.rect(14, 6, 33, 13, rc("orange", 2))
    cv.frame(14, 6, 33, 13, rc("yellow", 1))
    cv.hline(15, 32, 6, rc("yellow", 5))
    cv.hline(15, 32, 13, rc("yellow", 4))

    # Open burgundy-bound Spell Tome (x=16..31, y=6..12)
    cv.rect(16, 6, 31, 12, rc("maple", 2))
    # Left & right cream parchment pages + center spine crease
    cv.rect(17, 6, 23, 11, rc("cream", 6))
    cv.rect(24, 6, 30, 11, rc("cream", 5))
    cv.vline(23, 6, 11, rc("cream", 3))
    cv.vline(24, 6, 11, rc("cream", 2))
    cv.hline(17, 22, 11, rc("cream", 4))
    cv.hline(25, 30, 11, rc("cream", 3))
    # Abstract arcane star-diagram & sigil dots on pages (ZERO text!)
    cv.px(19, 8, rc("red", 3))
    cv.px(20, 7, rc("yellow", 4))
    cv.px(20, 9, rc("navy", 3))
    cv.px(18, 9, rc("navy", 3))
    cv.hline(26, 28, 8, rc("navy", 3))
    cv.px(27, 7, rc("teal", 3))
    cv.hline(26, 29, 10, rc("navy", 2))
    # Trailing crimson & gold bookmark ribbon hanging over front lip!
    cv.vline(23, 12, 15, rc("red", 4))
    cv.px(23, 16, rc("yellow", 5))

    # --- Enchanted Floating Wax Candles Flanking the Lectern ---
    _draw_floating_candle(cv, 6, 4, 6)
    _draw_floating_candle(cv, 10, 14, 5)
    _draw_floating_candle(cv, 40, 3, 6)
    _draw_floating_candle(cv, 37, 15, 5)
    # Tiny golden magic motes near candles
    for mx, my in [(4, 9), (12, 6), (43, 8), (35, 5)]:
        cv.px(mx, my, rc("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Verification
# ---------------------------------------------------------------------------


SPRITES = [
    ("wz-ogv2-bld-wand-shop.png", (80, 112), make_wz_bld_wand_shop),
    ("wz-ogv2-bld-apothecary-magic.png", (80, 112), make_wz_bld_apothecary_magic),
    ("wz-ogv2-bld-owl-post-tower.png", (64, 128), make_wz_bld_owl_post_tower),
    ("wz-ogv2-great-hall-feast-table.png", (64, 32), make_wz_great_hall_feast_table),
    ("wz-ogv2-house-hourglass-pedestal.png", (48, 48), make_wz_house_hourglass_pedestal),
    ("wz-ogv2-sorting-lectern-owl.png", (48, 48), make_wz_sorting_lectern_owl),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, builder in SPRITES:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {filename:36s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
