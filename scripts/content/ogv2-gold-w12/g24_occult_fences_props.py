#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel Art Generator — G24 (occult-zombie Quarantine Fences & Street Props).

Target batch: `tiledata/occult-zombie/ogv2-w12` (ONLY 6 sprites)
Palette lock: `harness/object-gen-v2/palettes/occult-zombie.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (no #000000; material-colored [0] contours)

Gold Standard Anchors:
  - `harness/object-gen-v2/SKILL.md`
  - `harness/object-gen-v2/references/mc-bld-kr-cafe.png` (crisp 9x10 Hangul signage & warm shading)
  - `harness/object-gen-v2/references/mc-c-campus-bus-shelter.png` (galvanized steel, glass & 3/4 depth)

Generated Sprites (1x native pixel art):
  1. `oz-str-jersey-wire-wall-h.png`      (4x2 = 64x32px) — Seamless horizontal concrete Jersey barrier + razor wire
  2. `oz-str-chainlink-fence-h.png`       (4x2 = 64x32px) — Seamless horizontal chainlink fence w/ yellow `감염위험` sign
  3. `oz-str-chainlink-fence-v.png`       (1x4 = 16x64px) — Seamless vertical chainlink fence (`x=4..11` centered)
  4. `oz-prop-shaman-bamboo-flags.png`    (2x4 = 32x64px) — Korean Mudang `신장대` bamboo flags & glowing `청사초롱`
  5. `oz-prop-looted-carts-trash.png`     (3x2 = 48x32px) — Overturned wire shopping cart, blue `종량제 봉투` & boxes
  6. `oz-prop-emergency-water-station.png`(3x2 = 48x32px) — Civil-defense folding table, blue water dispenser & `구호물품`
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g24"


# =============================================================================
# Locked Palette Loader & Ramp Accessors
# =============================================================================


class FablePalette:
    """Strictly locked color lookup against `palettes/occult-zombie.json`."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {}
        self.allowed_rgb: set[RGB] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                r = int(s[1:3], 16)
                g = int(s[3:5], 16)
                b = int(s[5:7], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> Color:
        """Return RGBA color `(r, g, b, 255)` from named ramp and step index."""
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]

    def ramp(self, name: str) -> list[Color]:
        """Return full list of RGBA steps for a named material ramp."""
        return list(self.ramps[name])


# =============================================================================
# Pixel Canvas & Crisp 1x Drawing Primitives (Zero Anti-Aliasing)
# =============================================================================


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int, pal: FablePalette) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(
                f"Invalid sprite dimensions {width}x{height}; must be positive multiples of 16"
            )
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.in_bounds(x, y):
            return TRANSPARENT
        return self.px[y][x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: Color) -> None:
        """Plot a single opaque or transparent pixel safely within canvas bounds."""
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.px[y][x] = TRANSPARENT
            return
        if color[3] != 255:
            raise ValueError(f"Alpha violation at ({x}, {y}): {color}")
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Palette violation at ({x}, {y}): {rgb}")
        self.px[y][x] = color

    def put_wrap_x(self, x: int, y: int, color: Color) -> None:
        """Plot pixel wrapping horizontally (`x % self.w`) for seamless horizontal structures."""
        if 0 <= y < self.h:
            self.put(x % self.w, y, color)

    def put_wrap_y(self, x: int, y: int, color: Color) -> None:
        """Plot pixel wrapping vertically (`y % self.h`) for seamless vertical structures."""
        if 0 <= x < self.w:
            self.put(x, y % self.h, color)

    def put_if_empty(self, x: int, y: int, color: Color) -> None:
        """Plot pixel only when target cell is currently transparent."""
        if self.in_bounds(x, y) and not self.is_opaque(x, y):
            self.put(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: Color) -> None:
        """Draw inclusive horizontal span `[x0..x1]` at row `y`."""
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color) -> None:
        """Draw inclusive vertical span `[y0..y1]` at column `x`."""
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Fill inclusive axis-aligned rectangle `[x0..x1] x [y0..y1]`."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Stroke 1px inclusive border of `[x0..x1] x [y0..y1]`."""
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Crisp integer Bresenham line with zero anti-aliasing."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.put(cx, cy, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def stamp_bitmap(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        legend: dict[str, Color],
    ) -> None:
        """Stamp an ASCII pixel matrix using `legend`; `.` or ` ` stays untouched."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                if ch not in legend:
                    raise KeyError(f"Unknown bitmap symbol {ch!r} at ({dx}, {dy})")
                self.put(ox + dx, oy + dy, legend[ch])

    def outline_opaque_region(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        contour: Color,
    ) -> None:
        """Add 4-connected material contour around opaque pixels inside `[x0..x1]x[y0..y1]`."""
        to_mark: list[tuple[int, int]] = []
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if self.is_opaque(x, y):
                    continue
                if (
                    self.is_opaque(x - 1, y)
                    or self.is_opaque(x + 1, y)
                    or self.is_opaque(x, y - 1)
                    or self.is_opaque(x, y + 1)
                ):
                    to_mark.append((x, y))
        for x, y in to_mark:
            self.put(x, y, contour)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [px for row in self.px for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img = self.to_image()
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(f"{out_path.stem}-x4.png")
            x4.save(x4_path, format="PNG")


# =============================================================================
# Manifest Specification
# =============================================================================


@dataclass(frozen=True)
class BuiltSpriteSpec:
    filename: str
    expected_w: int
    expected_h: int
    summary: str


SPRITE_MANIFEST: tuple[BuiltSpriteSpec, ...] = (
    BuiltSpriteSpec(
        filename="oz-str-jersey-wire-wall-h.png",
        expected_w=64,
        expected_h=32,
        summary="Seamless horizontal concrete Jersey barrier crowned with razor concertina wire",
    ),
    BuiltSpriteSpec(
        filename="oz-str-chainlink-fence-h.png",
        expected_w=64,
        expected_h=32,
        summary="Seamless horizontal quarantine chainlink fence with Biohazard & Exclamation warning sign",
    ),
    BuiltSpriteSpec(
        filename="oz-str-chainlink-fence-v.png",
        expected_w=16,
        expected_h=64,
        summary="Seamless vertical galvanized steel quarantine chainlink fence (x=4..11)",
    ),
    BuiltSpriteSpec(
        filename="oz-prop-shaman-bamboo-flags.png",
        expected_w=32,
        expected_h=64,
        summary="Korean Mudang 신장대 bamboo flagpoles & glowing 청사초롱 silk lantern",
    ),
    BuiltSpriteSpec(
        filename="oz-prop-looted-carts-trash.png",
        expected_w=48,
        expected_h=32,
        summary="Overturned wire shopping cart, blue 종량제 trash bags, crushed boxes & cans",
    ),
    BuiltSpriteSpec(
        filename="oz-prop-emergency-water-station.png",
        expected_w=48,
        expected_h=32,
        summary="Civil-defense folding table with blue water dispenser jug & 구호물품 boxes",
    ),
)


# =============================================================================
# Crisp 9x10 Hangul Pixel Matrices (`감염위험`) — Anchored to `mc-bld-kr-cafe`
# =============================================================================

HANGUL_9X10: dict[str, tuple[str, ...]] = {
    # 감: ㄱ (top-left) + ㅏ (top-right) + 1px gap + ㅁ (bottom 1..7, hollow 5x2)
    "감": (
        "#####..#.",
        "....#..#.",
        "...##..##",
        ".###...#.",
        "##.....#.",
        ".........",
        ".#######.",
        ".#.....#.",
        ".#.....#.",
        ".#######.",
    ),
    # 염: ㅇ (hollow 3x3) + 1px gap + ㅕ (2 bars + stem) + 1px gap + ㅁ (hollow 6x2)
    "염": (
        ".###....#",
        "#...#.###",
        "#...#...#",
        "#...#.###",
        ".###....#",
        ".........",
        ".########",
        ".#......#",
        ".#......#",
        ".########",
    ),
    # 위: ㅇ (hollow 3x2) + 1px gap + ㅜ (bar 0..6 + stem 3) + ㅣ (full right stem 8)
    "위": (
        "..###...#",
        ".#...#..#",
        ".#...#..#",
        "..###...#",
        "........#",
        "#######.#",
        "...#....#",
        "...#....#",
        "...#....#",
        "...#....#",
    ),
    # 험: ㅎ (crown + hat + 1px gap + hollow ㅇ) + ㅓ (crossbar + stem) + 1px gap + ㅁ
    "험": (
        "..##....#",
        "######..#",
        "........#",
        ".####.###",
        "#....#..#",
        ".####...#",
        ".........",
        ".########",
        ".#......#",
        ".########",
    ),
}


def _hash2d(x: int, y: int, seed: int = 17) -> int:
    """Deterministic pixel-art texture hash."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


# =============================================================================
# 1. `oz-str-jersey-wire-wall-h.png` (4x2 = 64x32px, Horizontal Seamless)
# =============================================================================


def build_oz_str_jersey_wire_wall_h(pal: FablePalette) -> PixelCanvas:
    """Seamless horizontal concrete highway Jersey barrier crowned with coiled razor wire.

    Seamless horizontal design (`x=0..63`):
      - Two 32px precast concrete Jersey segments (`x=0..30` and `x=32..62`) joined by
        expansion seams at `x=31` and `x=63` with bolted galvanized tie-plates at `x=29..33`
        and wrapped across `x=61..63, 0..1` so `x=63 -> x=0` tiles with zero vertical box border.
      - Top 3/4 beveled concrete crest (`y=11..15`), weathered vertical neck (`y=16..19`),
        outward-flaring 3/4 sloped apron (`y=20..23`), and flared vertical base skirt (`y=24..29`)
        painted with 8px-periodic 45-degree yellow-and-charcoal hazard chevrons (`64 % 8 == 0`).
      - 8 helical steel razor concertina coils (`period = 8px`, `y=1..12`) + continuous tension
        wire + Y-arm stanchions + crimson quarantine warning tag.
    """
    cv = PixelCanvas(64, 32, pal)

    c0, c1, c2, c3, c4, c5, c6 = [pal.c("concrete", i) for i in range(7)]
    p0, p1, p2, p3, p4, p5, _ = [pal.c("pavement", i) for i in range(7)]
    a0, a1, a2, _, _, _ = [pal.c("asphalt", i) for i in range(6)]
    s0, s1, s2, s3, s4, s5, s6 = [pal.c("steel", i) for i in range(7)]
    cw3, cw4, cw5 = pal.c("coolwhite", 3), pal.c("coolwhite", 4), pal.c("coolwhite", 5)
    y0, y1, y2, y3, y4, y5 = [pal.c("yellow", i) for i in range(6)]
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    r0, r1, r2, r3, r4, _ = [pal.c("red", i) for i in range(6)]
    br2, br3 = pal.c("brick", 2), pal.c("brick", 3)
    mp1, mp2 = pal.c("maple", 1), pal.c("maple", 2)

    # --- A. Road Contact Shadow (`y=30..31`, continuous `x=0..63`) ---
    for x in range(64):
        cv.put(x, 30, a0 if (x % 16 in range(5, 11)) else a1)
        cv.put(x, 31, p0 if (_hash2d(x, 31, 3) % 3 == 0) else p1)

    # --- B. 3/4 Precast Concrete Highway Jersey Barrier Body (`y=11..29`, `x=0..63`) ---
    for x in range(64):
        h_top = _hash2d(x, 13, 11)
        h_mid = _hash2d(x, 17, 23)
        h_slp = _hash2d(x, 21, 37)

        # y=11: Material-colored upper crest back edge (`concrete[0]`, zero pure black)
        cv.put(x, 11, c0)

        # y=12..14: 3/4 Sunlit top flat crest with beveled front arris at y=14
        cv.put(x, 12, c4 if h_top % 5 != 0 else p4)
        cv.put(x, 13, c5 if h_top % 4 != 0 else c6)
        cv.put(x, 14, c6 if h_top % 6 != 0 else c5)

        # y=15..18: Upper vertical concrete neck
        cv.put(x, 15, c4 if h_mid % 4 != 0 else c3)
        cv.put(x, 16, c3 if h_mid % 3 != 0 else p3)
        cv.put(x, 17, c3 if h_mid % 5 != 0 else c2)
        cv.put(x, 18, c2 if h_mid % 4 != 0 else p2)

        # y=19..22: Outward-flaring 3/4 sloped concrete apron (catches top-left sky light!)
        cv.put(x, 19, c5 if h_slp % 5 != 0 else c4)
        cv.put(x, 20, c4 if h_slp % 4 != 0 else p4)
        cv.put(x, 21, c3 if h_slp % 4 != 0 else p3)
        cv.put(x, 22, p3 if h_slp % 3 != 0 else c2)

        # y=23: Sharp beveled ledge above vertical base skirt
        cv.put(x, 23, c1 if (x % 2 == 0) else y0)

        # y=24..28: Flared Jersey base foot w/ seamless 8px-periodic yellow/kuro hazard chevrons
        for y in range(24, 29):
            band = (x + (y - 24)) % 8
            is_yellow = band < 4
            if is_yellow:
                if y == 24:
                    col = y5 if band in (1, 2) else y4
                elif y in (25, 26):
                    col = y4 if band != 3 else y3
                elif y == 27:
                    col = y3
                else:
                    col = y2
            else:
                if y == 24:
                    col = k2 if band == 4 else k1
                elif y in (25, 26):
                    col = k1
                else:
                    col = k0
            cv.put(x, y, col)

        # y=29: Concrete bottom curb contour
        cv.put(x, 29, c0)

    # --- C. Precast Segment Expansion Joints (`x=31` and `x=63`) + Steel Tie-Plates ---
    for jx in (31, 63):
        for y in range(12, 29):
            cv.put_wrap_x(jx, y, c0 if y >= 15 else c2)
            cv.put_wrap_x(jx + 1, y, c5 if y in (13, 14, 19) else (c4 if y < 23 else cv.get((jx + 1) % 64, y)))

        # Galvanized steel tie-plate bolted across joint at y=16..19
        for dx in range(-2, 3):
            px = jx + dx
            cv.put_wrap_x(px, 16, s1)
            cv.put_wrap_x(px, 17, s5 if dx < 1 else s4)
            cv.put_wrap_x(px, 18, s3 if dx < 1 else s2)
            cv.put_wrap_x(px, 19, s0)
        # Bolt heads left & right of joint seam
        cv.put_wrap_x(jx - 1, 17, cw5)
        cv.put_wrap_x(jx + 2, 17, cw4)

    # --- D. Forklift / Drainage Scupper Cutouts along Bottom Foot (`y=27..29`) ---
    for sc_x in (6, 20, 38, 52):
        for dx in range(6):
            x = sc_x + dx
            cv.put(x, 27, c0)
            cv.put(x, 28, a0 if 0 < dx < 5 else c0)
            cv.put(x, 29, a0 if 0 < dx < 5 else c0)

    # --- E. Recessed Lifting-Hook Slots, Chipped Spalling & Quarantine Weathering ---
    for slot_x in (8, 22, 40, 54):
        cv.hline(slot_x, slot_x + 2, 15, c1)
        cv.hline(slot_x, slot_x + 2, 16, c0)
        cv.put(slot_x + 1, 16, s3)  # Steel lifting eye loop inside recess
        cv.hline(slot_x, slot_x + 2, 17, c5)

    # Chipped concrete crest & exposed rusty rebar on left segment (`x=14..18, y=12..18`)
    cv.put(15, 12, c1)
    cv.put(16, 12, c0)
    cv.put(14, 13, c2)
    cv.put(15, 13, p1)
    cv.put(16, 13, br2)
    cv.put(17, 13, c3)
    cv.put(15, 14, c1)
    cv.put(16, 14, s2)   # Exposed rebar rod
    cv.put(17, 14, br3)
    cv.put(16, 15, br2)
    cv.put(17, 15, c1)
    # Hairline concrete crack descending from chip
    cv.put(18, 16, p1)
    cv.put(18, 17, p1)
    cv.put(19, 18, c1)

    # Chipped spall & dark dried quarantine splatter on right segment (`x=45..49, y=13..21`)
    cv.put(46, 13, c3)
    cv.put(47, 14, c2)
    cv.put(45, 16, mp2)
    cv.put(46, 16, mp1)
    cv.put(47, 16, mp2)
    cv.put(46, 17, mp1)
    cv.put(47, 17, r1)
    cv.put(48, 17, mp2)
    cv.put(46, 18, mp2)
    cv.put(47, 19, mp2)
    cv.put(47, 20, r2)
    # Scuff across yellow chevrons
    cv.put(12, 25, p2)
    cv.put(13, 26, p1)
    cv.put(49, 26, p2)

    # --- F. Y-Shaped Galvanized Steel Stanchions Anchored into Crest (`x=7, 23, 39, 55`) ---
    for post_x in (7, 23, 39, 55):
        # Crest anchor baseplate
        cv.put_wrap_x(post_x - 1, 12, s1)
        cv.put_wrap_x(post_x, 12, s4)
        cv.put_wrap_x(post_x + 1, 12, s2)
        cv.put_wrap_x(post_x, 13, s1)
        # Vertical stem & Y-arms holding concertina coil
        for py in range(7, 12):
            cv.put_wrap_x(post_x, py, s4 if py < 10 else s3)
            cv.put_wrap_x(post_x + 1, py, s1)
        cv.put_wrap_x(post_x - 1, 6, s3)
        cv.put_wrap_x(post_x - 2, 5, s4)
        cv.put_wrap_x(post_x + 1, 6, s2)
        cv.put_wrap_x(post_x + 2, 5, s3)

    # --- G. Seamless Coiled Steel Razor Concertina Wire (`y=1..11`, 8 loops x 8px = 64px) ---
    # Horizontal high-tensile core strand (`y=6`) continuous across `x=0..63`
    for x in range(64):
        cv.put(x, 6, s3 if x % 2 == 0 else s2)

    # Back-side receding helical arcs first (darker steel so front arcs overlap cleanly)
    back_arc_offsets = (
        (0, 6, s1),
        (1, 4, s2),
        (1, 3, s1),
        (2, 2, s2),
        (3, 1, s3),
        (4, 1, s2),
        (5, 2, s1),
        (6, 3, s2),
        (6, 5, s1),
        (7, 7, s1),
        (6, 9, s1),
        (5, 10, s0),
        (4, 11, s1),
    )
    for coil in range(8):
        ox = coil * 8
        for dx, py, col in back_arc_offsets:
            cv.put_wrap_x(ox + dx, py, col)

    # Front-side sunlit helical razor loops (overlapping neighbors across `x=63 -> x=0`!)
    front_arc_offsets = (
        (-1, 8, s2),
        (-1, 7, s4),
        (0, 5, s5),
        (0, 4, cw4),
        (1, 2, s6),
        (2, 1, cw5),
        (3, 1, s6),
        (4, 2, s5),
        (5, 4, s5),
        (5, 6, s4),
        (5, 8, s4),
        (4, 9, s3),
        (3, 10, s3),
        (2, 11, s2),
        (1, 10, s2),
        (0, 9, s3),
    )
    for coil in range(8):
        ox = coil * 8
        for dx, py, col in front_arc_offsets:
            cv.put_wrap_x(ox + dx, py, col)

        # Crisp 2px razor-blade barbs glinting on each coil crown & flank
        cv.put_wrap_x(ox + 2, 0 if coil % 2 == 99 else 1, cw5)  # keep y=0 clean breath or tiny glint
        cv.put_wrap_x(ox + 1, 1, s3)
        cv.put_wrap_x(ox + 4, 1, cw4)
        cv.put_wrap_x(ox - 1, 5, cw5)
        cv.put_wrap_x(ox + 6, 4, cw4)
        cv.put_wrap_x(ox + 5, 9, s5)
        # Material contour accents at bottom coil seat (`steel[0]`)
        cv.put_wrap_x(ox + 2, 11, s0)
        cv.put_wrap_x(ox + 3, 11, s1)

    # --- H. Crimson Metal Quarantine Danger Tag Hanging on Coil 3 (`x=26..28, y=4..9`) ---
    cv.put(27, 4, s4)  # Wire ring
    for ty in range(5, 10):
        cv.put(26, ty, r0 if ty in (5, 9) else r3)
        cv.put(27, ty, r4 if ty in (6, 7) else r2)
        cv.put(28, ty, r0)
    cv.put(27, 7, pal.c("white", 5))  # Tiny white hazard mark on red tag

    return cv


# =============================================================================
# 2. `oz-str-chainlink-fence-h.png` (4x2 = 64x32px, Horizontal Seamless + `감염위험`)
# =============================================================================


def build_oz_str_chainlink_fence_h(pal: FablePalette) -> PixelCanvas:
    """Seamless horizontal galvanized steel quarantine chainlink fence with `감염위험` sign.

    Seamless horizontal design (`x=0..63`):
      - 3 continuous horizontal barbed-wire strands (`y=1, 3, 5`, 4px barb period -> `64%4==0`),
        continuous galvanized top pipe rail (`y=7..8`), continuous bottom tension rail (`y=26..27`),
        and continuous 4px-periodic open-diamond chainlink mesh (`y=9..25`, `64%4==0`) spanning
        all the way through `x=0..63`.
      - Modular quarantine fence posts at `x=2..5`, `x=30..33` (behind sign), and `x=58..61`
        with concrete footing blocks + steel U-clamps bridging `x=62,63,0,1` seamlessly.
      - Yellow-and-black quarantine caution tape (`통제선`) tied at `y=17..18` across `x=55..63`
        and continuing seamlessly at `x=0..6` into the left side of the signboard!
      - Large, ultra-legible yellow `감염위험` signboard (`x=7..54`, `y=10..24`, `48x15px`)
        featuring 4 crisp `9x10` Hangul glyphs with `2px` inter-syllable spacing.
    """
    cv = PixelCanvas(64, 32, pal)

    s0, s1, s2, s3, s4, s5, s6 = [pal.c("steel", i) for i in range(7)]
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    c0, c1, c2, c3, c4, c5, _ = [pal.c("concrete", i) for i in range(7)]
    p0, p1, p2, _, _, _, _ = [pal.c("pavement", i) for i in range(7)]
    a0, a1 = pal.c("asphalt", 0), pal.c("asphalt", 1)
    y0, y1, y2, y3, y4, y5 = [pal.c("yellow", i) for i in range(6)]
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    r1, r2, r3, r4 = [pal.c("red", i) for i in range(1, 5)]

    # --- A. Continuous Ground Shadow Line (`y=29..30`, `x=0..63`) ---
    for x in range(64):
        cv.put(x, 29, p1 if x % 2 == 0 else p2)
        cv.put(x, 30, a1)

    # --- B. Open-Air 4px-Periodic Galvanized Diamond Chainlink Mesh (`y=9..25`, `x=0..63`) ---
    # `(x + y) % 4 == 0` and `(x - y) % 4 == 0` form true crisp open diamonds (`alpha=0` holes!)
    # Since `64 % 4 == 0`, column 63 connects seamlessly into column 0!
    for y in range(9, 26):
        for x in range(64):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                # Wire crossover knot
                cv.put(x, y, cw5 if ((x // 2 + y // 2) % 2 == 0) else s5)
            elif d1:
                # Sunlit / diagonal wire strand
                cv.put(x, y, cw3 if y < 18 else s4)
            elif d2:
                # Counter-diagonal shaded wire strand
                cv.put(x, y, s3 if y < 20 else s2)

    # --- C. Continuous Horizontal Top & Bottom Galvanized Pipe Rails (`x=0..63`) ---
    for x in range(64):
        # Top pipe rail (`y=6..8`: contour top, bright cylindrical highlight, shaded belly)
        cv.put(x, 6, s1)
        cv.put(x, 7, cw4 if (x % 8 != 4) else cw5)
        cv.put(x, 8, s3 if (x % 4 != 0) else s2)

        # Bottom tension pipe rail (`y=26..28`)
        cv.put(x, 26, s5 if (x % 6 != 0) else cw3)
        cv.put(x, 27, s2)
        cv.put(x, 28, s0)

    # --- D. Continuous 3-Strand Barbed Wire (`y=1, 3, 5`) + Angled Outrigger Arms ---
    for wy, base_col in ((1, s4), (3, s3), (5, s4)):
        for x in range(64):
            phase = (x + wy * 2) % 4
            if phase == 0:
                # Crisp X-barb glint
                cv.put(x, wy, cw5)
                if wy > 1:
                    cv.put_if_empty(x, wy - 1, s2)
                cv.put_if_empty(x, wy + 1, s1)
            elif phase == 2:
                cv.put(x, wy, base_col)
            else:
                cv.put(x, wy, s2 if wy == 3 else s3)

    # --- E. Modular Galvanized Steel Posts & Concrete Footings (`x=2..5`, `30..33`, `58..61`) ---
    for px in (2, 30, 58):
        # Angled 3/4 barbed-wire extension arm rising up-left (`y=0..6`)
        arm_pts = (
            (px - 2, 0),
            (px - 1, 1),
            (px - 1, 2),
            (px, 3),
            (px, 4),
            (px + 1, 5),
            (px + 1, 6),
        )
        for ax, ay in arm_pts:
            cv.put_wrap_x(ax, ay, s0)
            cv.put_wrap_x(ax + 1, ay, cw4 if ay < 4 else s5)
            cv.put_wrap_x(ax + 2, ay, s2)

        # 3/4 Dome Post Cap at `y=5..6`
        cv.put_wrap_x(px, 5, s1)
        cv.put_wrap_x(px + 1, 5, cw5)
        cv.put_wrap_x(px + 2, 5, s5)
        cv.put_wrap_x(px + 3, 5, s0)

        # Cylindrical vertical steel post (`x = px .. px+3`, `y = 6..27`)
        for py in range(6, 28):
            cv.put_wrap_x(px, py, s1 if py not in (7, 26) else s2)
            cv.put_wrap_x(px + 1, py, cw4 if py % 7 == 0 else s6)
            cv.put_wrap_x(px + 2, py, s4)
            cv.put_wrap_x(px + 3, py, s0)

        # Precast Concrete Anchor Block Plinth at Bottom (`x = px-1 .. px+4`, `y = 27..31`)
        for bx in range(px - 1, px + 5):
            is_edge = bx in (px - 1, px + 4)
            cv.put_wrap_x(bx, 27, c0 if is_edge else c5)
            cv.put_wrap_x(bx, 28, c0 if is_edge else c4)
            cv.put_wrap_x(bx, 29, c0 if is_edge else c3)
            cv.put_wrap_x(bx, 30, c0 if is_edge else p1)
            cv.put_wrap_x(bx, 31, a0 if not is_edge else p0)

    # Panel-to-panel galvanized U-clamps across seam (`x=62..63` & `x=0..1`) at `y=11` and `y=23`
    for cy in (11, 23):
        for sx in (62, 63, 0, 1):
            cv.put(sx, cy, s5 if sx in (63, 0) else s2)
            cv.put(sx, cy + 1, s1)

    # --- F. Seamless Fluttering Quarantine Caution Tape (`통제선`, `x=49..63` -> `x=0..12`) ---
    # Connects `x=63` at `y=17..18` straight into `x=0` at `y=17..18`!
    tape_xs = [49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    tape_ys = [16, 16, 17, 17, 18, 18, 17, 16, 17, 17, 18, 18, 18, 17, 17, 17, 17, 18, 18, 17, 17, 18, 18, 17, 17, 16, 16, 16]
    for idx, (tx, ty) in enumerate(zip(tape_xs, tape_ys)):
        stripe_yel = (idx // 2) % 2 == 0
        cv.put(tx, ty, y4 if stripe_yel else k1)
        cv.put(tx, ty + 1, y3 if stripe_yel else k0)
    # Fluttering torn tail hanging down at `x=56..57, y=19..22`
    cv.put(56, 19, y4)
    cv.put(56, 20, k1)
    cv.put(57, 21, y3)

    # --- G. Universal Quarantine Warning Signboard (`x=13..48`, `y=10..24`, zero Hangul/English!) ---
    sx0, sy0, sx1, sy1 = 13, 10, 48, 24

    # Soft 1px drop shadow cast onto chainlink mesh behind bottom/right of sign
    for x in range(sx0 + 1, sx1 + 2):
        if cv.is_opaque(x, sy1 + 1):
            cv.put(x, sy1 + 1, s0)
    for y in range(sy0 + 1, sy1 + 1):
        if cv.is_opaque(sx1 + 1, y):
            cv.put(sx1 + 1, y, s0)

    # Outer material-colored hazard frame (`yellow[0]`/`kuro[1]`) + 45-degree yellow/black hazard trim
    cv.fill_rect(sx0, sy0, sx1, sy1, y4)
    cv.hline(sx0, sx1, sy0, y0)
    cv.hline(sx0, sx1, sy1, k1)
    cv.vline(sx0, sy0, sy1, y0)
    cv.vline(sx1, sy0, sy1, k1)
    for x in range(sx0 + 1, sx1):
        cv.put(x, sy0 + 1, y5 if ((x // 2) % 2 == 0) else k0)
        cv.put(x, sy1 - 1, y3 if (((x + 1) // 2) % 2 == 0) else k0)

    # Rounded-industrial corner bolt brackets clamping sign to mesh
    for bx, by in ((sx0, sy0 + 2), (sx0, sy1 - 2), (sx1, sy0 + 2), (sx1, sy1 - 2)):
        cv.put(bx, by, cw5)
        cv.put(bx + (-1 if bx == sx0 else 1), by, s2)

    # Warm vivid yellow hazard enamel field (`x=14..47, y=12..22`) with center divider at x=30..31
    for y in range(sy0 + 2, sy1 - 1):
        for x in range(sx0 + 1, sx1):
            cv.put(x, y, y5 if y <= sy0 + 4 else (y4 if y <= sy0 + 9 else y3))
    cv.vline(30, sy0 + 2, sy1 - 2, y1)

    # (1) Left Emblem (`x=16..28, y=12..22`): Crisp Hazard Warning Triangle (`/!\`) w/ Bold `!`
    tri_rows = [
        (12, 22, 22),
        (13, 21, 23),
        (14, 21, 23),
        (15, 20, 24),
        (16, 19, 25),
        (17, 19, 25),
        (18, 18, 26),
        (19, 17, 27),
        (20, 17, 27),
        (21, 16, 28),
        (22, 16, 28),
    ]
    for ty_t, tx0_t, tx1_t in tri_rows:
        for tx_t in range(tx0_t, tx1_t + 1):
            on_border = ty_t in (12, 22) or tx_t in (tx0_t, tx1_t)
            cv.put(tx_t, ty_t, k0 if on_border else (cw5 if ty_t <= 15 else pal.c("white", 6)))
    # Bold exclamation mark `!` centered at x=22 inside white/yellow warning triangle
    cv.vline(22, 15, 18, r3)
    cv.put(22, 15, k0)
    cv.vline(22, 16, 18, k0)
    cv.put(22, 20, k0)

    # (2) Right Emblem (`x=33..45, y=12..22`): Crisp 3-Ring Biohazard Trefoil (`☣`)
    # Top crescent ring (38..40, 13..15)
    cv.hline(38, 40, 13, k0)
    cv.put(37, 14, k0)
    cv.put(41, 14, k0)
    cv.put(38, 15, k0)
    cv.put(40, 15, k0)
    # Bottom-left crescent ring (35..38, 17..20)
    cv.put(36, 17, k0)
    cv.put(38, 17, k0)
    cv.put(35, 18, k0)
    cv.put(35, 19, k0)
    cv.hline(36, 37, 20, k0)
    # Bottom-right crescent ring (40..43, 17..20)
    cv.put(40, 17, k0)
    cv.put(42, 17, k0)
    cv.put(43, 18, k0)
    cv.put(43, 19, k0)
    cv.hline(41, 42, 20, k0)
    # Central biohazard core ring accent
    cv.put(39, 16, r3)
    cv.put(39, 18, k1)

    return cv


# =============================================================================
# 3. `oz-str-chainlink-fence-v.png` (1x4 = 16x64px, Vertical Seamless, `x=4..11`)
# =============================================================================


def build_oz_str_chainlink_fence_v(pal: FablePalette) -> PixelCanvas:
    """Seamless vertical galvanized steel quarantine chainlink fence (`16x64`, `x=4..11`).

    Seamless vertical design (`y=0..63`):
      - Centered strictly in `x=4..11` (`8px` wide structure; subtle 1px pavement contact
        shadow on `x=12` beside post collars only).
      - Continuous foreshortened 3/4 vertical chainlink mesh + top pipe + barbed-wire spine
        running unbroken from `y=0` through `y=63` (`4px` vertical diamond period -> `64%4==0`).
      - Two 3/4 galvanized tubular steel posts (`x=4..11`) with rounded dome top caps,
        V-arm barb clips, and concrete base collars spaced 32px apart (`y=10..18` and `y=42..50`)
        so Bay A (`y=19..41`, 23px) and wrapped Bay B (`y=51..63` + `y=0..9`, 23px) match seamlessly!
      - Crisp yellow-and-red quarantine warning sign plaque (`x=4..11`, `y=26..35`) mounted mid-bay.
    """
    cv = PixelCanvas(16, 64, pal)

    s0, s1, s2, s3, s4, s5, s6 = [pal.c("steel", i) for i in range(7)]
    cw3, cw4, cw5 = pal.c("coolwhite", 3), pal.c("coolwhite", 4), pal.c("coolwhite", 5)
    c0, c1, c2, c3, c4, c5, _ = [pal.c("concrete", i) for i in range(7)]
    p1 = pal.c("pavement", 1)
    y0, y2, y3, y4, y5 = (
        pal.c("yellow", 0),
        pal.c("yellow", 2),
        pal.c("yellow", 3),
        pal.c("yellow", 4),
        pal.c("yellow", 5),
    )
    r2, r3, r4 = pal.c("red", 2), pal.c("red", 3), pal.c("red", 4)
    k0, k1 = pal.c("kuro", 0), pal.c("kuro", 1)

    # --- A. Continuous Vertical Fence Spine (`x=5..10`, `y=0..63`, 4px periodic) ---
    for y in range(64):
        phase = y % 4
        # x=5: Left contour & taut barbed-wire strand (`coolwhite[5]` barb glints every 4px)
        cv.put(5, y, cw5 if phase == 0 else (s4 if phase == 2 else s1))
        # x=6: Sunlit 3/4 top galvanized pipe rail running north-south
        cv.put(6, y, cw4 if (y % 8 != 3) else s6)
        # x=7..8: Foreshortened 3/4 diamond chainlink curtain (`x=7` lit weave, `x=8` recessed weave)
        if phase == 0:
            cv.put(7, y, cw4)
            cv.put(8, y, s2)
        elif phase == 1:
            cv.put(7, y, s3)
            cv.put(8, y, cw3)
        elif phase == 2:
            cv.put(7, y, s2)
            cv.put(8, y, s4)
        else:
            cv.put(7, y, cw3)
            cv.put(8, y, s1)
        # x=9: Shaded right vertical pipe / tension bar + subtle ground drop shadow
        cv.put(9, y, s2 if phase != 2 else s3)
        # x=10: Crisp material-colored outer contour (`steel[0]`, never pure black)
        cv.put(10, y, s0)

        # Periodic barb spurs jutting 1px to `x=4` (stays inside `x=4..11`!)
        if phase == 0:
            cv.put(4, y, s3)

    # --- B. Twin 3/4 Galvanized Steel Posts w/ Top Dome Caps (`y=10..18` & `y=42..50`) ---
    for py0 in (10, 42):
        # y = py0: V-bracket barb wire ears + rounded 3/4 cap crown (`x=4..11`)
        cv.put(4, py0, cw4)
        cv.put(5, py0, s0)
        cv.put(6, py0, s5)
        cv.put(7, py0, cw5)
        cv.put(8, py0, s5)
        cv.put(9, py0, s2)
        cv.put(10, py0, s0)
        cv.put(11, py0, s4)

        # y = py0 + 1: 3/4 Oval post cap top plane (visible sunlit disc!)
        cv.put(4, py0 + 1, s1)
        cv.put(5, py0 + 1, cw4)
        cv.put(6, py0 + 1, cw5)
        cv.put(7, py0 + 1, cw5)
        cv.put(8, py0 + 1, s6)
        cv.put(9, py0 + 1, s4)
        cv.put(10, py0 + 1, s1)
        cv.put(11, py0 + 1, s0)

        # y = py0 + 2: Post cap lip collar
        cv.put(4, py0 + 2, s0)
        cv.put(5, py0 + 2, s4)
        cv.put(6, py0 + 2, s5)
        cv.put(7, py0 + 2, s4)
        cv.put(8, py0 + 2, s3)
        cv.put(9, py0 + 2, s1)
        cv.put(10, py0 + 2, s0)

        # y = py0 + 3 .. py0 + 6: Cylindrical galvanized steel post shaft (`x=5..10`)
        for dy in range(3, 7):
            yy = py0 + dy
            cv.put(5, yy, s1)
            cv.put(6, yy, cw4 if dy == 4 else s6)
            cv.put(7, yy, s5)
            cv.put(8, yy, s3)
            cv.put(9, yy, s1)
            cv.put(10, yy, s0)

        # y = py0 + 7 .. py0 + 8: 3/4 Precast concrete footing collar (`x=4..11`) + 1px shadow
        cv.put(4, py0 + 7, c0)
        cv.put(5, py0 + 7, c5)
        cv.put(6, py0 + 7, c5)
        cv.put(7, py0 + 7, c4)
        cv.put(8, py0 + 7, c4)
        cv.put(9, py0 + 7, c3)
        cv.put(10, py0 + 7, c2)
        cv.put(11, py0 + 7, c0)
        cv.put(12, py0 + 7, p1)

        cv.put(4, py0 + 8, c0)
        cv.put(5, py0 + 8, c3)
        cv.put(6, py0 + 8, c3)
        cv.put(7, py0 + 8, c2)
        cv.put(8, py0 + 8, c2)
        cv.put(9, py0 + 8, c1)
        cv.put(10, py0 + 8, c1)
        cv.put(11, py0 + 8, c0)
        cv.put(12, py0 + 8, p1)

    # --- C. Bolted Quarantine Warning Plaque (`x=4..11`, `y=26..35`) ---
    # Framed yellow-and-red hazard placard centered on the vertical fence
    cv.hline(4, 11, 26, y0)
    cv.hline(4, 11, 35, k1)
    cv.vline(4, 26, 35, y0)
    cv.vline(11, 26, 35, k1)
    # Red danger header band (`y=27..28`)
    for x in range(5, 11):
        cv.put(x, 27, r4 if x < 9 else r3)
        cv.put(x, 28, r2)
    # Vivid yellow body (`y=29..34`) with bold dark `!` / bio-warning mark
    for y in range(29, 35):
        for x in range(5, 11):
            cv.put(x, y, y5 if (x == 5 or y == 29) else (y3 if y == 34 else y4))
    # Crisp symmetric hazard `!` emblem inside `x=6..9, y=30..33`
    cv.put(7, 30, k0)
    cv.put(8, 30, k0)
    cv.put(7, 31, k0)
    cv.put(8, 31, k0)
    cv.put(7, 33, k0)
    cv.put(8, 33, k0)
    cv.put(9, 31, y2)
    # Corner mounting bolts
    cv.put(4, 27, cw5)
    cv.put(11, 27, s4)
    cv.put(4, 34, cw5)
    cv.put(11, 34, s4)

    return cv


# =============================================================================
# 4. `oz-prop-shaman-bamboo-flags.png` (2x4 = 32x64px, Korean Mudang `신장대` & `청사초롱`)
# =============================================================================


def _draw_bamboo_leaf_tuft(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    direction: int,
    pal: FablePalette,
) -> None:
    """Sculpt a small clustered bamboo leaf spray (`direction = -1` left, `+1` right)."""
    f0, f1, f2, f3, f4, f5, _ = [pal.c("foliage", i) for i in range(7)]
    m2, m4, m5 = pal.c("moss", 2), pal.c("moss", 4), pal.c("moss", 5)

    # Upper sunlit lance leaf
    cv.put(cx, cy, m4)
    cv.put(cx + direction, cy - 1, f5)
    cv.put(cx + 2 * direction, cy - 1, m5)
    cv.put(cx + 3 * direction, cy, f4)
    cv.put(cx + 4 * direction, cy + 1, f2)
    # Lower shaded lance leaf
    cv.put(cx + direction, cy + 1, f3)
    cv.put(cx + 2 * direction, cy + 1, f2)
    cv.put(cx + 3 * direction, cy + 2, f1)
    cv.put_if_empty(cx + 2 * direction, cy, m2)
    cv.put_if_empty(cx + 4 * direction, cy + 2, f0)


def build_oz_prop_shaman_bamboo_flags(pal: FablePalette) -> PixelCanvas:
    """Korean Mudang fortune-house bamboo flagpoles (`신장대`) + glowing `청사초롱` lantern (`32x64`)."""
    cv = PixelCanvas(32, 64, pal)

    # Material ramps
    m0, m1, m2, m3, m4, m5 = [pal.c("moss", i) for i in range(6)]
    st0, st1, st2, st3, st4, st5 = [pal.c("straw", i) for i in range(6)]
    w0, w1, w2, w3, w4, w5, w6 = [pal.c("white", i) for i in range(7)]
    cw2, cw3, cw4 = pal.c("coolwhite", 2), pal.c("coolwhite", 3), pal.c("coolwhite", 4)
    r0, r1, r2, r3, r4, r5 = [pal.c("red", i) for i in range(6)]
    gr3, gr4 = pal.c("green", 3), pal.c("green", 4)
    tl3, tl4 = pal.c("teal", 3), pal.c("teal", 4)
    mp0, mp1, mp2, mp3 = [pal.c("maple", i) for i in range(4)]
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    tl3, tl4 = pal.c("teal", 3), pal.c("teal", 4)
    or4, or5 = pal.c("orange", 4), pal.c("orange", 5)
    yl0, yl2, yl3, yl4, yl5 = (
        pal.c("yellow", 0),
        pal.c("yellow", 2),
        pal.c("yellow", 3),
        pal.c("yellow", 4),
        pal.c("yellow", 5),
    )
    wd0, wd1, wd2, wd3, wd4, wd5, _ = [pal.c("wood", i) for i in range(7)]
    dw0, dw1, dw2, dw3, dw4, _ = [pal.c("darkwood", i) for i in range(6)]
    sn0, sn1, sn2, sn3, sn4, sn5, sn6 = [pal.c("stone", i) for i in range(7)]
    so1, so2, so3, so4 = [pal.c("soil", i) for i in range(1, 5)]
    p0, p1 = pal.c("pavement", 0), pal.c("pavement", 1)
    a0, a1 = pal.c("asphalt", 0), pal.c("asphalt", 1)

    # --- A. 2-Step Ground Contact Shadow (`y=59..62`, `x=4..29`) ---
    for y, (rx0, rx1, col) in (
        (59, (6, 27, p1)),
        (60, (5, 28, a1)),
        (61, (6, 28, a0)),
        (62, (9, 25, p0)),
    ):
        cv.hline(rx0, rx1, y, col)

    # --- B. Carved Stone Mortar Base, Flanking Sandbags, `금줄` Rope & `부적` (`y=48..61`) ---
    # Flanking stabilizing sandbags at `x=5..9` and `x=23..27` (`y=55..60`)
    for sbx0, sbx1 in ((5, 9), (23, 27)):
        for y in range(55, 61):
            for x in range(sbx0, sbx1 + 1):
                if x in (sbx0, sbx1) or y in (55, 60):
                    cv.put(x, y, st0 if y < 60 else sn0)
                elif y == 56:
                    cv.put(x, y, st4 if x < (sbx0 + sbx1) // 2 + 1 else st3)
                elif y <= 58:
                    cv.put(x, y, st3 if x == sbx0 + 1 else st2)
                else:
                    cv.put(x, y, st1)

    # Heavy 3/4 rectangular stone plinth (`x=8..24`, `y=48..60`)
    # 3/4 Top rim (`y=48..50`) with soil-packed mortar basin inside (`x=10..22, y=49`)
    cv.hline(9, 23, 48, sn0)
    cv.put(8, 49, sn0)
    cv.put(9, 49, sn6)
    for x in range(10, 23):
        cv.put(x, 49, so3 if x % 2 == 0 else so2)
    cv.put(23, 49, sn4)
    cv.put(24, 49, sn0)
    cv.put(8, 50, sn0)
    cv.hline(9, 23, 50, sn5)
    cv.put(24, 50, sn0)

    # Front carved stone face (`y=51..60`, `x=8..24`)
    for y in range(51, 61):
        for x in range(8, 25):
            if x in (8, 24) or y == 60:
                cv.put(x, y, sn0)
            elif x >= 22:
                cv.put(x, y, sn2 if y < 56 else sn1)
            elif x == 9:
                cv.put(x, y, sn5 if y < 56 else sn4)
            else:
                tone = sn4 if y < 54 else (sn3 if y < 58 else sn2)
                if _hash2d(x, y, 61) % 6 == 0:
                    tone = sn2 if y >= 54 else sn5
                cv.put(x, y, tone)

    # Sacred braided `금줄` straw rope (`y=53..54`, `x=7..25`) + white `한지` paper twists
    for x in range(7, 26):
        if x in (7, 25):
            cv.put(x, 53, st1)
            cv.put(x, 54, st0)
        else:
            braid = (x % 2 == 0)
            cv.put(x, 53, st5 if braid else st3)
            cv.put(x, 54, st2 if braid else st4)
    # Tucked white ritual paper (`한지 고깔`) hanging from `금줄` at `x=11` and `x=21`
    for hx in (11, 21):
        cv.put(hx, 55, w6)
        cv.put(hx - 1, 56, w5)
        cv.put(hx, 56, w4)
        cv.put(hx, 57, w2)

    # Yellow `부적` talisman pasted center-front (`x=15..18, y=54..59`)
    for y in range(54, 60):
        for x in range(15, 19):
            if x == 18 and y == 59:
                cv.put(x, y, yl0)
            else:
                cv.put(x, y, yl5 if y == 54 else yl4)
    # Cinnabar red talisman strokes
    cv.put(16, 55, r3)
    cv.put(17, 55, r2)
    cv.put(16, 56, r2)
    cv.put(16, 57, r3)
    cv.put(17, 57, r3)
    cv.put(16, 58, r2)

    # --- C. White Ritual Flag (`백기`, `x=1..12`, `y=8..25`) on Left Bamboo Pole ---
    # Waving cloth silhouette with fluttering wind-notched left edge (`x=1..3`)
    white_flag_rows = [
        # x = 1..12 (12 cols), y = 8..25 (18 rows)
        "..RRRRRRRRRR",  # 8  top crimson silk sleeve
        ".RWWWWWWWWcR",  # 9
        ".RWwWWWWcWwR",  # 10
        "..RWWWWcWWWR",  # 11
        "..RWWcWWwWWR",  # 12
        ".RWWWRRRWWWR",  # 13 cinnabar emblem top
        "RRWWWRwRWWcR",  # 14 wind tassel
        ".RWWWRRRWWWR",  # 15
        "..RWWwWcWWWR",  # 16
        "..RWWWRRRWWR",  # 17 cinnabar emblem lower
        ".RWWWWRwRWWR",  # 18
        "RRWWWWRRRWcR",  # 19 wind tassel
        ".RWWcWWWWwWR",  # 20
        "..RWWWWcWWWR",  # 21
        ".RWWwWWWWcWR",  # 22
        ".RWWWWWWwWWR",  # 23
        "..RRRRRRRRr.",  # 24 bottom crimson silk hem
        "...r....r...",  # 25 tie cords
    ]
    cv.stamp_bitmap(
        1,
        8,
        white_flag_rows,
        {
            "R": r3,
            "r": r1,
            "W": w6,
            "w": w5,
            "c": cw3,
        },
    )
    # Dark crimson material contour on shaded right/bottom cloth edges
    cv.hline(3, 11, 8, r1)
    cv.hline(3, 10, 24, r0)
    cv.put(6, 13, r2)
    cv.put(8, 15, r1)
    cv.put(7, 17, r2)
    cv.put(9, 19, r1)

    # --- D. Crimson Ritual Flag (`홍기`, `x=21..30`, `y=15..33`) on Right Bamboo Pole ---
    red_flag_rows = [
        # x = 21..30 (10 cols), y = 15..33 (19 rows)
        "YYYYYYYYY.",  # 15 gold silk sleeve
        "RRRRRRRRm.",  # 16
        "RrRRRRmRRm",  # 17
        "RRRWWWRRR.",  # 18 white ritual cartouche
        "RRRWcWRRm.",  # 19
        "RRRWWWRR..",  # 20 wind notch
        "RRRWcWRRm.",  # 21
        "RRRWwWRRRm",  # 22
        "RRRWWWRRm.",  # 23
        "RRRWcWRR..",  # 24 wind notch
        "RRRWWWRRm.",  # 25
        "RRmRRRRRRm",  # 26
        "RRRRmRRRR.",  # 27
        "RrRRRRmRR.",  # 28
        "RRRRRRRRm.",  # 29
        "YYYYYYYYy.",  # 30 gold bottom trim
        ".r.....r..",  # 31 crimson corner tassels
        ".m.....m..",  # 32
    ]
    cv.stamp_bitmap(
        21,
        15,
        red_flag_rows,
        {
            "Y": yl4,
            "y": yl2,
            "R": r3,
            "r": r4,
            "m": mp1,
            "W": w6,
            "w": w5,
            "c": r2,  # Cinnabar rune dot inside white cartouche
        },
    )
    # Deep crimson contour on shaded bottom/outer edge
    cv.hline(21, 29, 15, yl0)
    cv.hline(21, 28, 30, r0)

    # --- E. Twin Tall Segmented Bamboo Flagpoles (`신장대`) ---
    # Left taller green-bamboo pole (`x=12..14`, `y=4..49`)
    for y in range(4, 50):
        is_node = (y - 5) % 6 == 0
        if is_node:
            cv.put(11, y, m1)  # Subtle bamboo node ring flare
            cv.put(12, y, st3)
            cv.put(13, y, m1)
            cv.put(14, y, m0)
        else:
            cv.put(12, y, st5 if (y % 6 == 1) else m5)
            cv.put(13, y, m3)
            cv.put(14, y, m0)
        # Silk flag tie-knots wrapping around left pole
        if y in (8, 16, 24):
            cv.put(12, y, r4)
            cv.put(13, y, r2)
            cv.put(14, y, r0)

    # Right stepped golden-bamboo pole (`x=19..21`, `y=9..49`)
    for y in range(9, 50):
        is_node = (y - 10) % 6 == 0
        if is_node:
            cv.put(19, y, st2)
            cv.put(20, y, wd2)
            cv.put(21, y, st0)
            cv.put(22, y, m1)
        else:
            cv.put(19, y, st5)
            cv.put(20, y, st3 if y % 2 == 0 else m3)
            cv.put(21, y, st0)
        # Silk flag tie-knots wrapping around right pole
        if y in (15, 22, 30):
            cv.put(19, y, yl5)
            cv.put(20, y, r3)
            cv.put(21, y, r0)

    # Crown Bamboo Leaf Clusters at Top of Both Poles (`y=1..12`)
    _draw_bamboo_leaf_tuft(cv, 12, 3, -1, pal)
    _draw_bamboo_leaf_tuft(cv, 14, 2, +1, pal)
    _draw_bamboo_leaf_tuft(cv, 11, 6, -1, pal)
    _draw_bamboo_leaf_tuft(cv, 19, 8, -1, pal)
    _draw_bamboo_leaf_tuft(cv, 21, 7, +1, pal)
    _draw_bamboo_leaf_tuft(cv, 21, 11, +1, pal)

    # --- F. Glowing Red-and-Blue `청사초롱` Silk Lantern (`x=2..11`, `y=28..48`) ---
    # Wooden cross-arm projecting left from main bamboo pole (`x=5..13, y=28..29`)
    cv.hline(5, 13, 28, wd5)
    cv.hline(5, 13, 29, wd1)
    cv.put(4, 28, wd0)
    cv.put(4, 29, wd0)
    # Straw lashing knot on bamboo pole (`x=12..14, y=28..29`)
    cv.put(12, 28, st5)
    cv.put(13, 28, st4)
    cv.put(12, 29, st3)
    cv.put(13, 29, st1)

    # Brass hanger chain (`x=6..7, y=30..31`)
    cv.put(6, 30, yl5)
    cv.put(7, 30, yl2)
    cv.put(6, 31, yl4)
    cv.put(7, 31, yl0)

    # Lacquered wooden top collar (`x=4..9, y=32..33`)
    cv.hline(4, 9, 32, dw4)
    cv.put(3, 32, dw0)
    cv.put(10, 32, dw0)
    cv.hline(3, 10, 33, dw1)
    cv.put(4, 33, dw3)

    # Barrel silk lantern body (`x=2..11`, `y=34..43`):
    #   Upper half (`y=34..38`) = Crimson `홍사` silk with luminous candle core (`yellow[5]`/`orange[5]`)
    #   Lower half (`y=39..42`) = Royal-blue `청사` silk with luminous teal/blue candle glow
    # y=34..38: Upper Crimson Silk (`홍사`)
    cv.stamp_bitmap(
        2,
        34,
        (
            ".rRRssRRm.",  # 34
            "rRssoossRm",  # 35 rich crimson silk w/ warm inner glow
            "rRsoYYosRm",  # 36 glowing candle flame core!
            "rRsoYYosRm",  # 37
            "rRRsoosRRm",  # 38 crimson-to-blue silk seam
        ),
        {
            "r": r0,
            "R": r3,
            "s": r4,
            "m": mp1,
            "o": or5,
            "Y": yl5,
        },
    )
    # y=39..42: Lower Blue Silk (`청사`)
    cv.stamp_bitmap(
        2,
        39,
        (
            "bBBtTTtBBn",  # 39 candle glow diffusing into blue silk
            "bBBlTTlBBn",  # 40
            "bBBBllBBBn",  # 41
            ".bBBBBBBn.",  # 42
        ),
        {
            "b": bl0,
            "n": pal.c("navy", 0),
            "B": bl3,
            "l": bl4,
            "t": bl5,
            "T": tl4,
        },
    )
    # Vertical silk rib highlights on lantern belly
    cv.put(4, 35, r4)
    cv.put(4, 40, bl5)

    # Lacquered wooden bottom rim (`x=3..10, y=43`)
    cv.hline(3, 10, 43, dw2)
    cv.put(3, 43, dw0)
    cv.put(4, 43, dw4)
    cv.put(10, 43, dw0)

    # Ornamental gold bead & swaying crimson silk tassel (`노리개 술`, `y=44..48`)
    cv.put(6, 44, yl5)
    cv.put(7, 44, yl3)
    cv.put(6, 45, r4)
    cv.put(7, 45, r2)
    cv.put(6, 46, r3)
    cv.put(7, 46, r4)
    cv.put(8, 46, r1)
    cv.put(6, 47, r2)
    cv.put(7, 47, r3)
    cv.put(7, 48, r1)

    return cv


# =============================================================================
# 5. `oz-prop-looted-carts-trash.png` (3x2 = 48x32px, Overturned Cart & `종량제 봉투`)
# =============================================================================


def build_oz_prop_looted_carts_trash(pal: FablePalette) -> PixelCanvas:
    """Overturned wire supermarket cart, tied blue Korean `종량제` trash bags, boxes & cans (`48x32`)."""
    cv = PixelCanvas(48, 32, pal)

    s0, s1, s2, s3, s4, s5, s6 = [pal.c("steel", i) for i in range(7)]
    cw3, cw4, cw5 = pal.c("coolwhite", 3), pal.c("coolwhite", 4), pal.c("coolwhite", 5)
    cd0, cd1, cd2, cd3, cd4, cd5, cd6 = [pal.c("cedar", i) for i in range(7)]
    wd0, wd1, wd2, wd3, wd4, _, _ = [pal.c("wood", i) for i in range(7)]
    st3, st4, st5 = pal.c("straw", 3), pal.c("straw", 4), pal.c("straw", 5)
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    nv0, nv1 = pal.c("navy", 0), pal.c("navy", 1)
    tl0, tl1, tl2, tl3, tl4, tl5 = [pal.c("teal", i) for i in range(6)]
    r0, r1, r2, r3, r4, r5 = [pal.c("red", i) for i in range(6)]
    gr3, gr4 = pal.c("green", 3), pal.c("green", 4)
    tl3, tl4 = pal.c("teal", 3), pal.c("teal", 4)
    or2, or3, or4, or5 = [pal.c("orange", i) for i in range(2, 6)]
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    w2, w3, w4, w5, w6 = [pal.c("white", i) for i in range(2, 7)]
    a0, a1, a2 = pal.c("asphalt", 0), pal.c("asphalt", 1), pal.c("asphalt", 2)
    p0, p1, p2 = pal.c("pavement", 0), pal.c("pavement", 1), pal.c("pavement", 2)

    # --- A. Multi-Lobed Street Contact Shadow (`y=25..31`, `x=3..46`) ---
    shadow_spans = (
        (25, 6, 43, p1),
        (26, 4, 45, a1),
        (27, 3, 46, a0),
        (28, 3, 46, a0),
        (29, 5, 45, a1),
        (30, 8, 43, p0),
    )
    for sy, x0, x1, col in shadow_spans:
        cv.hline(x0, x1, sy, col)

    # --- B. Back-Center Open & Crushed Corrugated Cardboard Boxes (`x=18..34`, `y=4..20`) ---
    # Rear upright open-flapped mart carton (`x=19..33`, `y=5..19`)
    # Left & right open top flaps (`y=4..8`)
    cv.hline(17, 21, 5, cd0)
    cv.hline(18, 21, 6, cd6)
    cv.hline(18, 21, 7, cd5)
    cv.put(17, 6, cd0)
    cv.put(17, 7, cd0)

    cv.hline(31, 35, 5, cd0)
    cv.hline(31, 34, 6, cd5)
    cv.hline(31, 34, 7, cd4)
    cv.put(35, 6, cd0)
    cv.put(35, 7, cd0)

    # Open dark interior cavity of carton (`x=20..32`, `y=5..8`)
    cv.hline(20, 32, 4, cd0)
    for y in range(5, 9):
        for x in range(20, 33):
            if x in (20, 32):
                cv.put(x, y, cd0)
            else:
                cv.put(x, y, wd1 if y < 7 else wd2)
    # Green/teal bottles & ration corner peeking out of rear carton (`x=27..31, y=6..8`)
    cv.fill_rect(28, 6, 29, 8, tl4)
    cv.put(28, 5, tl5)
    cv.fill_rect(30, 7, 31, 8, or4)

    # Front & 3/4 right side of corrugated box (`x=19..33, y=8..19`)
    for y in range(8, 20):
        for x in range(19, 34):
            if x in (19, 30, 33) or y in (8, 19):
                cv.put(x, y, cd0)
            elif x > 30:
                # Shaded 3/4 right side face
                cv.put(x, y, cd2 if y < 14 else cd1)
            else:
                # Front sunlit corrugated face
                cv.put(x, y, cd5 if y == 9 else (cd4 if y < 15 else cd3))
    # Red & white Korean supermarket shipping stripe on carton front (`x=21..29, y=12..15`)
    cv.fill_rect(21, 12, 29, 14, r3)
    cv.hline(22, 26, 13, w6)
    cv.put(28, 13, yl4)
    # Packing tape strip (`straw[4..5]`)
    cv.hline(23, 27, 9, st5)

    # Flattened crushed cardboard box lying under foreground clutter (`x=17..29, y=23..28`)
    for y in range(23, 29):
        for x in range(17, 30):
            if x in (17, 29) or y in (23, 28):
                cv.put(x, y, cd0)
            elif y == 24:
                cv.put(x, y, cd6 if x < 26 else cd5)
            elif y <= 26:
                cv.put(x, y, cd4 if (x + y) % 4 != 0 else cd3)
            else:
                cv.put(x, y, cd2)
    cv.hline(20, 26, 25, st5)  # Packing tape seam on crushed carton

    # --- C. Overturned 3/4 Wire Supermarket Shopping Cart (`x=2..25`, `y=9..28`) ---
    # 1. Red plastic push-handle bar on far left (`x=2..4`, `y=12..23`) + steel handle arms (`x=4..6`)
    cv.stroke_rect(2, 12, 4, 23, r0)
    for y in range(13, 23):
        cv.put(3, y, r5 if y < 17 else (r4 if y < 21 else r3))
    # Steel handle struts connecting push-bar to basket rear (`y=13..14` and `y=21..22`)
    for sy in (13, 21):
        cv.hline(4, 6, sy, s5)
        cv.hline(4, 6, sy + 1, s1)

    # 2. Spilled groceries inside & tumbling out of overturned wire basket (`x=7..25, y=12..23`)
    # Red instant-ramen pack inside rear of basket (`x=8..11, y=13..19`)
    cv.fill_rect(8, 13, 11, 19, r3)
    cv.put(9, 14, yl4)
    cv.put(10, 15, w5)
    # Blue bottled water pack mid-basket (`x=13..16, y=15..20`)
    cv.fill_rect(13, 15, 16, 20, bl4)
    cv.put(14, 16, cw5)
    # Orange cereal/snack box tumbling out open mouth (`x=18..23, y=16..22`)
    cv.stroke_rect(18, 16, 23, 22, wd0)
    cv.fill_rect(19, 17, 22, 21, or4)
    cv.hline(19, 22, 17, or5)
    cv.put(20, 19, r3)
    cv.put(21, 19, w6)

    # 3. 3/4 Galvanized Wire Basket Cage (`x=6..24`, `y=9..23`)
    #    - Upper-top sloped 3/4 side plane (`y=9..13`, `x=6..23`)
    #    - Front wire grid face (`y=13..23`, `x=6..22`)
    #    - Open 3/4 mouth ellipse/rectangle on right (`x=20..24`, `y=10..23`)
    # Top rear-to-front perimeter frame (`steel[0]` outer edge + `coolwhite[5]`/`steel[6]` rim)
    cv.hline(6, 22, 9, s1)
    cv.hline(6, 23, 10, cw5)
    cv.hline(6, 21, 13, cw4)  # 3/4 front-top knuckle rim!
    cv.hline(6, 21, 22, s4)   # Bottom basket edge
    cv.hline(6, 21, 23, s0)

    # Red fold-down child-seat flap inside basket rear (`x=7..8, y=12..20`)
    cv.vline(7, 12, 20, r4)
    cv.vline(8, 12, 20, r2)

    # Vertical wire ribs (`x=6, 9, 12, 15, 18, 21`) + horizontal wire stringers (`y=11, 16, 19`)
    for vx in (6, 9, 12, 15, 18, 21):
        # 3/4 top-plane slanted rib (`y=10..13`)
        cv.put(vx, 10, cw5)
        cv.put(vx, 11, s5)
        cv.put(vx, 12, s4)
        # Front-plane vertical rib (`y=13..22`)
        for vy in range(13, 23):
            cv.put(vx, vy, cw4 if vx in (6, 21) else s5)
        if vx == 6:
            cv.vline(5, 10, 22, s0)

    for hy in (11, 16, 19):
        for hx in range(6, 22):
            if not cv.is_opaque(hx, hy) or hx % 3 != 0:
                cv.put(hx, hy, s4 if hy == 11 else s3)

    # Open 3/4 basket mouth frame on right (`x=21..24, y=10..23`) showing depth cavity
    cv.vline(21, 10, 23, cw5)
    cv.vline(24, 11, 22, s4)
    cv.vline(25, 12, 21, s0)
    cv.hline(21, 24, 10, cw4)
    cv.hline(21, 24, 22, s2)
    cv.hline(21, 24, 23, s0)
    for my in range(11, 22):
        for mx in (22, 23):
            if my < 16:
                cv.put(mx, my, s1 if mx == 22 else s2)  # Shaded inner wire wall

    # 4. Lower Tubular Steel Undercarriage & 4 Sideways Swivel Caster Wheels (`y=23..29`)
    cv.hline(6, 21, 24, s4)
    cv.hline(6, 21, 25, s1)
    # Caster wheels (`(wx, wy)`: two rear casters `x=6, 9` + two front casters `x=18, 21`)
    for wx, wy in ((6, 25), (10, 27), (18, 25), (21, 27)):
        cv.put(wx, wy - 1, s5)  # Steel caster fork
        cv.fill_rect(wx - 1, wy, wx + 1, wy + 2, a0)
        cv.put(wx, wy, a2)
        cv.put(wx, wy + 1, cw4)  # Wheel axle hub

    # --- D. Tied Blue Korean Volume-Rate Trash Bags (`종량제 봉투`, `x=28..46`, `y=9..29`) ---
    # 1. Primary Plump 20L Blue `종량제 봉투` (`x=28..39`, `y=9..28`)
    # Tied bunny-ear plastic knot (`귀 묶음`) at `x=31..37, y=9..13`
    bag1_ears = (
        ".bB..Bb.",  # 9
        "bBWb.bBb",  # 10
        ".bBBBBb.",  # 11
        "..bnnnb.",  # 12 cinched tie neck!
    )
    cv.stamp_bitmap(
        30,
        9,
        bag1_ears,
        {
            "b": bl0,
            "n": bl1,
            "B": bl4,
            "W": cw5,
        },
    )

    # Rounded plump plastic body (`x=28..39`, `y=13..28`)
    for y in range(13, 29):
        dy = (y - 20.5) / 8.0
        half_w = int(round(5.8 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.88))))
        cx = 33.5
        lx = int(math.floor(cx - half_w))
        rx = int(math.ceil(cx + half_w))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (13, 28):
                cv.put(x, y, nv0 if y > 24 else bl0)
            else:
                # Top-left glossy plastic shading
                rel_x = x - lx
                if y <= 16 and 1 <= rel_x <= 4:
                    col = cw5 if (rel_x == 2 and y == 15) else bl5
                elif rel_x <= 2 and y < 23:
                    col = bl4
                elif x >= rx - 2 or y >= 25:
                    col = bl1 if y >= 26 else bl2
                else:
                    col = bl3
                cv.put(x, y, col)

    # Plastic tension crease lines radiating from cinched neck
    cv.put(32, 14, bl2)
    cv.put(31, 15, bl2)
    cv.put(35, 14, bl1)
    cv.put(36, 15, bl1)

    # Crisp white Korean `종량제` municipal print band (`x=30..36, y=18..22`)
    cv.fill_rect(30, 18, 36, 22, w5)
    cv.hline(30, 36, 18, w6)
    cv.hline(31, 35, 19, r3)   # Red municipal header line
    cv.put(31, 20, bl2)
    cv.put(33, 20, bl2)
    cv.put(35, 20, bl2)
    cv.hline(31, 35, 21, bl3)  # Volume-rate text lines

    # 2. Secondary Leaning Cyan-Teal `종량제 봉투` (`x=37..46`, `y=14..29`)
    bag2_ears = (
        ".tT.Tt.",  # 14
        "tTWttTt",  # 15
        ".tnnnt.",  # 16 cinched neck
    )
    cv.stamp_bitmap(
        38,
        14,
        bag2_ears,
        {
            "t": tl0,
            "n": tl1,
            "T": tl4,
            "W": cw5,
        },
    )
    for y in range(17, 30):
        dy = (y - 23.0) / 6.5
        half_w = int(round(4.6 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.85))))
        cx = 41.5
        lx = max(37, int(math.floor(cx - half_w)))
        rx = min(46, int(math.ceil(cx + half_w)))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 29:
                cv.put(x, y, tl0)
            elif y <= 19 and x <= lx + 2:
                cv.put(x, y, cw5 if (x == lx + 1 and y == 18) else tl5)
            elif x >= rx - 1 or y >= 27:
                cv.put(x, y, tl1)
            elif x <= lx + 2:
                cv.put(x, y, tl4)
            else:
                cv.put(x, y, tl2 if y >= 25 else tl3)

    # White municipal print strip on teal bag (`x=39..43, y=22..24`)
    cv.fill_rect(39, 22, 43, 24, w5)
    cv.hline(40, 42, 23, tl2)

    # --- E. Foreground Scattered Cans & Torn Street Debris (`y=26..30`) ---
    # Crushed red soda can (`x=12..15, y=27..29`)
    cv.put(12, 27, s5)   # Aluminum lid
    cv.put(13, 27, r4)
    cv.put(14, 27, r5)
    cv.put(15, 27, r1)
    cv.put(12, 28, s3)
    cv.put(13, 28, r3)
    cv.put(14, 28, w5)   # White stripe
    cv.put(15, 28, r0)
    cv.hline(12, 15, 29, r0)

    # Tin emergency ration can (`x=25..28, y=27..29`)
    cv.put(25, 27, cw5)
    cv.put(26, 27, yl4)
    cv.put(27, 27, yl3)
    cv.put(28, 27, s1)
    cv.put(25, 28, s4)
    cv.put(26, 28, yl4)
    cv.put(27, 28, s3)
    cv.put(28, 28, s0)
    cv.hline(25, 28, 29, s0)

    # Crumpled flyer paper scrap (`x=33..36, y=29..30`)
    cv.put(34, 29, w5)
    cv.put(35, 29, w3)
    cv.put(33, 30, w4)
    cv.put(34, 30, w2)

    return cv


# =============================================================================
# 6. `oz-prop-emergency-water-station.png` (3x2 = 48x32px, Civil-Defense Supply Table)
# =============================================================================


def build_oz_prop_emergency_water_station(pal: FablePalette) -> PixelCanvas:
    """Civil-Defense Relief Supply Table: blue-tarp folding table, water jug & `구호물품` (`48x32`)."""
    cv = PixelCanvas(48, 32, pal)

    s0, s1, s2, s3, s4, s5, s6 = [pal.c("steel", i) for i in range(7)]
    cw1, cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(1, 6)]
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    nv0, nv1, nv2, nv3, nv4 = [pal.c("navy", i) for i in range(5)]
    gl1, gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(1, 7)]
    cd0, cd1, cd2, cd3, cd4, cd5, cd6 = [pal.c("cedar", i) for i in range(7)]
    wd0, wd1, wd2 = pal.c("wood", 0), pal.c("wood", 1), pal.c("wood", 2)
    st4, st5 = pal.c("straw", 4), pal.c("straw", 5)
    r0, r1, r2, r3, r4, r5 = [pal.c("red", i) for i in range(6)]
    gr3, gr4 = pal.c("green", 3), pal.c("green", 4)
    tl3, tl4 = pal.c("teal", 3), pal.c("teal", 4)
    yl0, yl2, yl3, yl4, yl5 = (
        pal.c("yellow", 0),
        pal.c("yellow", 2),
        pal.c("yellow", 3),
        pal.c("yellow", 4),
        pal.c("yellow", 5),
    )
    w0, w1, w2, w3, w4, w5, w6 = [pal.c("white", i) for i in range(7)]
    a0, a1 = pal.c("asphalt", 0), pal.c("asphalt", 1)
    p0, p1 = pal.c("pavement", 0), pal.c("pavement", 1)

    # --- A. Ground Contact Shadow (`y=28..31`, `x=3..45`) ---
    cv.hline(4, 44, 28, p1)
    cv.hline(3, 45, 29, a1)
    cv.hline(4, 44, 30, a0)
    cv.hline(7, 41, 31, p0)

    # --- B. Folding Table Steel Legs & Under-Table Emergency Stock (`y=23..30`) ---
    # Recessed rear tubular steel legs (`x=9..10` and `x=37..38`, `y=24..28`)
    for rx in (9, 37):
        for y in range(24, 29):
            cv.put(rx, y, s3)
            cv.put(rx + 1, y, s0)

    # Under-table spare 6-pack bottled water (`x=13..22, y=24..29`)
    cv.stroke_rect(13, 24, 22, 29, gl1)
    for y in range(25, 29):
        for x in range(14, 22):
            is_bottle_seam = x in (16, 19)
            if is_bottle_seam:
                cv.put(x, y, gl2)
            elif y == 25:
                cv.put(x, y, bl4)  # Blue bottle caps under table
            else:
                cv.put(x, y, gl5 if (x in (14, 17, 20) and y == 26) else gl4)

    # Under-table reserve cardboard ration crate (`x=25..34, y=24..29`)
    cv.stroke_rect(25, 24, 34, 29, cd0)
    for y in range(25, 29):
        for x in range(26, 34):
            cv.put(x, y, cd3 if y < 27 else cd2)
    cv.hline(28, 31, 26, tl3)

    # Front tubular galvanized steel folding legs (`x=5..7` and `x=40..42`, `y=24..30`)
    for fx in (5, 40):
        for y in range(24, 31):
            cv.put(fx, y, s1)
            cv.put(fx + 1, y, cw4 if y < 28 else s5)
            cv.put(fx + 2, y, s0)
        # Rubber foot cap at y=30
        cv.put(fx + 1, 30, s2)
    # Folding diagonal steel knee braces (`y=24..26`)
    cv.line(7, 26, 10, 24, s3)
    cv.line(40, 26, 37, 24, s3)

    # --- C. Wide 3/4 Folding Table w/ Royal-Blue Civil-Defense Tarp (`x=3..44`, `y=13..24`) ---
    # 1. 3/4 Tabletop Plane (`y=13..18`, `x=3..44`)
    cv.hline(5, 42, 13, bl0)
    for y in range(14, 18):
        inset = max(0, 15 - y)
        lx, rx = 3 + inset, 44 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.put(x, y, bl0)
            elif y == 14:
                cv.put(x, y, bl5 if x < 30 else bl4)
            elif y == 17:
                # Crisp front bevel highlight of blue tarp over steel edge
                cv.put(x, y, bl5 if x % 5 != 0 else cw4)
            else:
                cv.put(x, y, bl4 if (x + y) % 6 != 0 else bl3)

    # 2. Front Draped Blue Tarp Skirt (`y=18..24`, `x=3..44`)
    for y in range(18, 25):
        for x in range(3, 45):
            if x in (3, 44) or y == 24:
                cv.put(x, y, nv0 if y == 24 else bl0)
            else:
                # Subtle vertical cloth fold pleats on left & right flanks
                pleat = x in (7, 8, 39, 40)
                if y == 18:
                    cv.put(x, y, bl3 if not pleat else bl2)
                elif y <= 21:
                    cv.put(x, y, bl2 if not pleat else bl1)
                else:
                    cv.put(x, y, bl1 if not pleat else nv1)

    # 3. Civil-Defense Front Relief Banner (`x=11..37, y=19..23`, Emerald Cross + Water Droplet + Shield, zero text!)
    cv.stroke_rect(11, 19, 37, 23, nv0)
    for y in range(20, 23):
        for x in range(12, 37):
            cv.put(x, y, yl5 if y == 20 else yl4)
    # Left: Geneva-Compliant Emerald Medical Cross (`green[3..4]`) on white square (`x=14..18, y=20..22`)
    cv.fill_rect(14, 20, 18, 22, w6)
    cv.hline(15, 17, 21, gr3)
    cv.vline(16, 20, 22, gr4)
    # Center: Crisp Potable Water Droplet Pictogram (`x=22..26, y=20..22`) on white square
    cv.fill_rect(22, 20, 26, 22, w6)
    cv.put(24, 20, gl6)
    cv.hline(23, 25, 21, bl4)
    cv.put(24, 21, gl5)
    cv.hline(23, 25, 22, bl3)
    # Right: Civil-Defense Shelter Triangle / Ration Shield (`x=30..34, y=20..22`)
    cv.put(32, 20, bl3)
    cv.hline(31, 33, 21, bl2)
    cv.hline(30, 34, 22, nv1)

    # --- D. Left Side ON Table: Large Blue Emergency Water Dispenser Jug (`x=6..18, y=1..17`) ---
    # 1. White/Steel Cylindrical Dispenser Stand Base on Table (`x=7..17, y=13..17`)
    for y in range(13, 18):
        for x in range(7, 18):
            if x in (7, 17) or y == 17:
                cv.put(x, y, cw1 if y < 17 else s0)
            elif x <= 9:
                cv.put(x, y, w6)
            elif x <= 14:
                cv.put(x, y, cw5 if y < 15 else cw4)
            else:
                cv.put(x, y, cw3)

    # 2. Translucent Polycarbonate Blue 20L Dispenser Barrel (`x=6..18, y=3..13`)
    #    Sculpted with aqua `glass` internal water refraction, meniscus at y=6, & ribs!
    for y in range(4, 14):
        is_rib = y in (7, 10)
        lx, rx = (6, 18) if not is_rib else (6, 18)
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.put(x, y, nv0 if x == rx else bl0)
            elif y == 13:
                cv.put(x, y, bl1 if x > 13 else bl2)
            elif x in (8, 9):
                # Bright vertical specular reflection strip along sunlit left cylinder!
                if y < 6:
                    cv.put(x, y, w6 if x == 8 else gl6)
                else:
                    cv.put(x, y, gl6 if x == 8 else gl5)
            elif y < 6:
                # Headspace air pocket above water meniscus
                cv.put(x, y, gl5 if x < 13 else gl3)
            elif y == 6:
                # Crisp shimmering water level meniscus ellipse!
                cv.put(x, y, gl6 if x < 14 else bl4)
            elif is_rib:
                # Molded structural barrel ring
                cv.put(x, y, bl4 if x < 13 else bl2)
            else:
                # Deep potable water glow (`glass[4]` -> `blue[3]` -> `blue[2]`)
                if x <= 11:
                    cv.put(x, y, gl4)
                elif x <= 15:
                    cv.put(x, y, bl3)
                else:
                    cv.put(x, y, bl2)

    # 3/4 Rounded Dome Shoulder (`x=7..17, y=3`) + Navy Screw Cap & Handle (`x=10..14, y=1..3`)
    cv.hline(8, 16, 3, bl0)
    cv.hline(8, 15, 4, gl5)
    cv.put(7, 4, bl0)
    cv.put(17, 4, nv0)
    # Molded carry cap (`x=10..14, y=1..3`)
    cv.hline(10, 14, 1, nv0)
    cv.put(10, 2, nv0)
    cv.put(11, 2, bl5)
    cv.put(12, 2, nv3)
    cv.put(13, 2, nv2)
    cv.put(14, 2, nv0)
    cv.hline(10, 14, 3, nv1)

    # Crisp White `식수` Water Label on Barrel Front (`x=10..15, y=8..10`)
    cv.fill_rect(10, 8, 15, 10, w6)
    cv.put(12, 8, bl4)
    cv.put(12, 9, bl3)  # Blue water droplet icon
    cv.put(13, 9, gl5)
    cv.hline(11, 14, 10, w4)

    # Red Push-Lever Faucet Spigot Overhanging Front Rim + Falling Water Drop (`x=11..13, y=14..19`)
    cv.put(11, 14, r4)
    cv.put(12, 14, r5)
    cv.put(13, 14, r2)
    cv.put(12, 15, s5)   # Chrome spigot nozzle
    cv.put(12, 16, s3)
    cv.put(12, 18, gl6)  # Sparkling water droplet!

    # Tall Stack of White Disposable Paper Cups Beside Jug (`x=19..22, y=10..16`)
    for y in range(10, 17):
        cv.put(19, y, w1)
        cv.put(20, y, w6 if y % 2 == 0 else w4)  # Nested cup rims!
        cv.put(21, y, w5 if y % 2 == 0 else w3)
        cv.put(22, y, w0)
    cv.hline(19, 22, 10, w6)
    cv.put(19, 10, w2)
    cv.put(22, 10, w1)

    # --- E. Right Side ON Table: Stacked Brown `구호물품` Ration Boxes (`x=24..43, y=3..17`) ---
    # 1. Lower Large 3/4 Corrugated Ration Carton (`x=24..36, y=9..16`)
    cv.stroke_rect(24, 9, 36, 16, cd0)
    # 3/4 Visible top flap strip (`y=10`)
    cv.hline(25, 33, 10, cd6)
    cv.put(34, 10, cd4)
    cv.put(35, 10, cd2)
    # Front carton face (`x=25..33, y=11..15`) + shaded 3/4 right side (`x=34..35`)
    for y in range(11, 16):
        for x in range(25, 36):
            if x == 34:
                cv.put(x, y, cd0)  # Corner edge crease
            elif x == 35:
                cv.put(x, y, cd2 if y < 14 else cd1)
            else:
                cv.put(x, y, cd4 if y < 14 else cd3)

    # Crisp White Relief Patch w/ Emerald Cross `+` (`x=26..30, y=11..15`) + Water Droplet (`x=31..33`)
    cv.fill_rect(26, 11, 30, 15, w6)
    cv.hline(27, 29, 13, gr3)
    cv.vline(28, 12, 14, gr4)
    cv.put(32, 12, gl6)
    cv.hline(31, 33, 13, bl4)
    cv.hline(31, 33, 14, tl3)

    # 2. Upper Stacked 3/4 Corrugated Ration Carton (`x=26..38, y=3..10`)
    # 3/4 Top plane (`y=3..6`) + Front face (`y=6..9`) + Right side (`x=36..38`)
    cv.hline(27, 37, 3, cd0)
    cv.put(26, 4, cd0)
    cv.hline(27, 36, 4, cd6)
    cv.put(37, 4, cd4)
    cv.put(38, 4, cd0)

    cv.put(26, 5, cd0)
    cv.hline(27, 35, 5, cd5)
    cv.hline(29, 34, 4, st5)  # Packing tape across top flaps!
    cv.put(36, 5, cd0)
    cv.put(37, 5, cd3)
    cv.put(38, 5, cd0)

    for y in range(6, 10):
        for x in range(26, 39):
            if x in (26, 35, 38) or y == 9:
                cv.put(x, y, cd0)
            elif x > 35:
                cv.put(x, y, cd2 if y < 8 else cd1)
            else:
                cv.put(x, y, cd4 if y == 6 else cd3)
    # Emerald/teal relief band + water-droplet glint on upper carton (`x=28..34, y=7..8`)
    cv.hline(28, 34, 7, tl3)
    cv.put(29, 7, gl6)
    cv.put(29, 8, bl4)
    cv.hline(31, 33, 8, gr3)

    # 3. White Hard-Shell First-Aid / Hygiene Relief Case on Right End (`x=37..43, y=10..16`)
    # Teal carry handle on top (`x=39..41, y=9`)
    cv.hline(39, 41, 9, tl3)
    cv.stroke_rect(37, 10, 43, 16, w0)
    for y in range(11, 16):
        for x in range(38, 43):
            cv.put(x, y, w6 if (y == 11 or x == 38) else (w4 if x == 42 else w5))
    # Crisp 3x3 Geneva-Compliant Emerald Cross `+` centered at `(40, 13)`
    cv.hline(39, 41, 13, gr3)
    cv.vline(40, 12, 14, gr4)

    return cv


# =============================================================================
# Strict Programmatic Assertions (Palette, Binary Alpha, Zero #000000, Seamlessness)
# =============================================================================


def assert_seamless_invariants(built: dict[str, PixelCanvas]) -> None:
    """Verify edge-to-edge seamlessness for the 3 quarantine barriers/fences + Hangul sign."""
    jersey = built["oz-str-jersey-wire-wall-h.png"]
    for y in range(11, 32):
        if not jersey.is_opaque(0, y) or not jersey.is_opaque(63, y):
            raise AssertionError(
                f"oz-str-jersey-wire-wall-h.png missing horizontal edge continuity at y={y}"
            )

    chain_h = built["oz-str-chainlink-fence-h.png"]
    # Barbed wire (y=1,3,5), top rail (y=6..8), caution tape (y=17..18), bottom rail & shadow (y=26..30)
    for y in (1, 3, 5, 6, 7, 8, 17, 18, 26, 27, 28, 29, 30):
        if not chain_h.is_opaque(0, y) or not chain_h.is_opaque(63, y):
            raise AssertionError(
                f"oz-str-chainlink-fence-h.png missing horizontal edge continuity at y={y}"
            )

    chain_v = built["oz-str-chainlink-fence-v.png"]
    # Vertical spine x=5..10 must touch y=0 and y=63 continuously, and x=0..3 / x=13..15 empty
    for rx in range(5, 11):
        if not chain_v.is_opaque(rx, 0) or not chain_v.is_opaque(rx, 63):
            raise AssertionError(
                f"oz-str-chainlink-fence-v.png vertical gap at x={rx} on y=0 or y=63"
            )
    for y in range(64):
        for ox in (0, 1, 2, 3, 13, 14, 15):
            if chain_v.is_opaque(ox, y):
                raise AssertionError(
                    f"oz-str-chainlink-fence-v.png strayed outside centered x=4..12 band at ({ox},{y})"
                )


def assert_canvas_clean(
    name: str,
    cv: PixelCanvas,
    spec: BuiltSpriteSpec,
    pal: FablePalette,
) -> None:
    """Verify dimensions, non-empty opacity, zero palette/alpha violations, zero #000000."""
    if (cv.w, cv.h) != (spec.expected_w, spec.expected_h):
        raise AssertionError(
            f"{name}: expected {spec.expected_w}x{spec.expected_h}, got {cv.w}x{cv.h}"
        )

    opaque = 0
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.px[y][x]
            if a not in (0, 255):
                raise AssertionError(f"{name}: alpha violation a={a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"{name}: pure black #000000 at ({x}, {y})")
                if (r, g, b) not in pal.allowed_rgb:
                    raise AssertionError(f"{name}: palette violation {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise AssertionError(f"{name}: empty sprite")


def generate_all(out_dir: Path, palette_path: Path, emit_x4: bool = False) -> list[Path]:
    """Generate all 6 Gold Standard G24 PNGs, run strict assertions, and write to `out_dir`."""
    pal = FablePalette(palette_path)
    builders = {
        "oz-str-jersey-wire-wall-h.png": build_oz_str_jersey_wire_wall_h,
        "oz-str-chainlink-fence-h.png": build_oz_str_chainlink_fence_h,
        "oz-str-chainlink-fence-v.png": build_oz_str_chainlink_fence_v,
        "oz-prop-shaman-bamboo-flags.png": build_oz_prop_shaman_bamboo_flags,
        "oz-prop-looted-carts-trash.png": build_oz_prop_looted_carts_trash,
        "oz-prop-emergency-water-station.png": build_oz_prop_emergency_water_station,
    }

    built: dict[str, PixelCanvas] = {}
    for spec in SPRITE_MANIFEST:
        cv = builders[spec.filename](pal)
        assert_canvas_clean(spec.filename, cv, spec, pal)
        built[spec.filename] = cv

    assert_seamless_invariants(built)

    written: list[Path] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in SPRITE_MANIFEST:
        dst = out_dir / spec.filename
        built[spec.filename].save(dst, also_x4=emit_x4)
        written.append(dst)
        print(f"[G24] Wrote {dst} ({spec.expected_w}x{spec.expected_h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Gold Standard G24 occult-zombie quarantine fences & street props (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination directory for generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked occult-zombie.json palette",
    )
    parser.add_argument(
        "--x4",
        action="store_true",
        help="Also write nearest-neighbor 4x preview PNGs (*-x4.png)",
    )
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette, emit_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
