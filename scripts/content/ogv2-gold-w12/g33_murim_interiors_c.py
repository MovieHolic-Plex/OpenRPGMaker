#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G33 (`murim-wuxia` Wuxia Interiors C)
===================================================================================
Generates the 5 assigned `murim-wuxia` Gold Standard 1x pixel-art interior sprites
anchored to `references/mc-c-campus-aid-counter.png` and
`references/mc-c-campus-scoreboard.png` using ONLY the locked `palettes/murim-wuxia.json`:

  1. mu-w12-in-demon-throne.png         (4x4 = 64x64px — 마교 교주 흑요 백골 보좌)
  2. mu-w12-in-tea-ceremony-mat.png     (3x2 = 48x32px — 다관 좌식 다도 평상)
  3. mu-w12-in-prison-bamboo-cage.png   (3x3 = 48x48px — 사파 지하감옥 철목 수감 우리)
  4. mu-w12-in-map-strategy-table.png   (4x2 = 64x32px — 무림맹 중원 지형 사판 작전탁)
  5. mu-w12-in-incense-brazier-tall.png (2x3 = 32x48px — 대전 학 모양 청동 장신 향로)

Strict Craft Guarantees:
  - palette_violations == 0 against palettes/murim-wuxia.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Material-colored [0] soft contours (kuro[0], wood[0], cedar[0], brass[0], steel[0], red[0])
  - Unmistakable 3/4 top-down perspective (30-60% visible horizontal top planes)
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g33"


# ---------------------------------------------------------------------------
# Locked Palette Loader & Deterministic Texture Hash
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Strict locked palette accessor mapped 100% to murim-wuxia.json."""

    ALIASES: Dict[str, str] = {
        "brass": "yellow",
        "slate": "kawara",
        "purple": "ink",
        "tan": "cedar",
    }

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black detected in ramp {name}")
                self.allowed_rgb.add((r, g, b))
        for alias, target in self.ALIASES.items():
            if alias not in self.ramps and target in self.ramps:
                self.ramps[alias] = self.ramps[target]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for crisp wood/stone/weave grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Binary-Alpha 1x Pixel Canvas & Sculptural Primitives
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Exact 1x RGBA pixel canvas enforcing binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: List[List[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y][x]

    def is_empty(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 0

    def px(self, x: int, y: int, color: RGBA) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.buf[y][x] = CLEAR
        else:
            self.buf[y][x] = (color[0], color[1], color[2], 255)

    def px_if_empty(self, x: int, y: int, color: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.px(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def fill_bevel_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: RGBA,
        top_hi: RGBA,
        bot_sh: RGBA,
        contour: RGBA,
        cut_corners: bool = True,
    ) -> None:
        """Draw a soft-contoured 3/4 horizontal plane with top-left sunlit bevel."""
        self.fill_rect(x0, y0, x1, y1, fill)
        self.hline(x0 + 1, x1 - 1, y0 + 1, top_hi)
        self.vline(x0 + 1, y0 + 1, y1 - 1, top_hi)
        self.hline(x0 + 1, x1 - 1, y1 - 1, bot_sh)
        self.vline(x1 - 1, y0 + 2, y1 - 1, bot_sh)
        self.stroke_rect(x0, y0, x1, y1, contour)
        if cut_corners:
            for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                self.px(cx, cy, CLEAR)
            for cx, cy in (
                (x0 + 1, y0 + 1),
                (x1 - 1, y0 + 1),
                (x0 + 1, y1 - 1),
                (x1 - 1, y1 - 1),
            ):
                self.px(cx, cy, contour)

    def drop_shadow_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: RGBA,
        cut_corners: bool = True,
    ) -> None:
        """Cast a crisp bottom-right contact shadow onto empty ground pixels."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if cut_corners and (x in (x0, x1) and y in (y0, y1)):
                    continue
                self.px_if_empty(x, y, color)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: List[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def verify_strict(self, pb: PaletteBank) -> Tuple[int, int, int, int]:
        """Return (palette_violations, alpha_violations, pure_black_px, opaque_px)."""
        pv = 0
        av = 0
        blk = 0
        opaque = 0
        for row in self.buf:
            for r, g, b, a in row:
                if a not in (0, 255):
                    av += 1
                if a == 255:
                    opaque += 1
                    if (r, g, b) == (0, 0, 0):
                        blk += 1
                    if (r, g, b) not in pb.allowed_rgb:
                        pv += 1
        return pv, av, blk, opaque


# ---------------------------------------------------------------------------
# Sprite 1: mu-w12-in-demon-throne.png (4x4 = 64x64px)
# 마교 교주 흑요 백골 보좌 — Heavenly Demon Cult Leader's Obsidian & Bone Throne
# ---------------------------------------------------------------------------


def build_demon_throne(pb: PaletteBank) -> PixelCanvas:
    """
    64x64 3/4 grand Demon Cult Leader's throne:
      - 2-stepped dark volcanic-stone & obsidian dais (y=40..61) with wide 3/4 top decks
      - Gold-trimmed crimson silk damask runner cascading down the center steps + tassels
      - Jagged sculpted obsidian backrest (y=2..28) with purple-slate facets & bone wing-ribs
      - Horned demon-dragon skull crest at crown (y=2..14) with sweeping curved bone horns
      - Unmistakable 3/4 horizontal plush blood-red velvet seat plane (y=28..36)
      - Twin 3D bronze-and-bone demon skull armrests (left x=15..21, right x=42..48)
      - Twin tall bronze flame-braziers on upper dais wings (x=4..14, x=49..59) with roaring fire
    """
    cv = PixelCanvas(64, 64)
    c = pb.c

    # --- 1. Ground Contact Shadow (Bottom-right weighted) ---
    cv.drop_shadow_rect(5, 58, 61, 62, c("kuro", 0), cut_corners=True)
    cv.hline(8, 59, 63, c("kuro", 0))
    cv.px(5, 62, CLEAR)
    cv.px(61, 58, CLEAR)

    # --- 2. Lower Dais Tier (x=3..60, y=49..61) ---
    # 3/4 Horizontal Top Plane of Lower Dais (y=49..56)
    for y in range(49, 57):
        inset = max(0, 52 - y)  # chamfered octagonal front-side bevel
        x0 = 3 + inset
        x1 = 60 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 49:
                cv.px(x, y, c("kuro", 0))
            elif y == 50:
                cv.px(x, y, c("pavement", 3) if x < 34 else c("pavement", 2))
            elif y == 56:
                cv.px(x, y, c("pavement", 1))
            else:
                h = dhash(x, y, 101)
                tone = 2 if (x + y < 86 and h > 70) else (1 if h < 190 else 3)
                cv.px(x, y, c("pavement", tone))

    # Chiseled flagstone joint lines on lower dais top
    for jx in (11, 18, 45, 52):
        cv.vline(jx, 51, 55, c("asphalt", 1))
        cv.vline(jx + 1, 51, 54, c("pavement", 3))
    cv.hline(6, 21, 53, c("asphalt", 1))
    cv.hline(42, 57, 53, c("asphalt", 1))

    # Lower Dais Front Vertical Riser (y=57..61)
    for y in range(57, 62):
        for x in range(3, 61):
            if x in (3, 60) and y == 61:
                continue
            if y == 61 or x in (3, 60):
                cv.px(x, y, c("kuro", 0))
            elif y == 57:
                cv.px(x, y, c("kuro", 3) if x < 32 else c("kuro", 2))
            elif y == 60:
                cv.px(x, y, c("asphalt", 0))
            else:
                # Recessed carved stone panels on left/right of stair runner
                in_left_panel = 7 <= x <= 19 and y in (58, 59)
                in_right_panel = 44 <= x <= 56 and y in (58, 59)
                if in_left_panel or in_right_panel:
                    cv.px(x, y, c("ink", 1) if (x + y) % 3 == 0 else c("asphalt", 1))
                else:
                    cv.px(x, y, c("kuro", 2) if x < 30 else c("kuro", 1))

    # Brass demon-stud bosses on lower riser panels
    for bx in (9, 17, 46, 54):
        cv.px(bx, 58, c("brass", 3))
        cv.px(bx, 59, c("brass", 1))

    # --- 3. Upper Dais Tier (x=7..56, y=39..51) ---
    # Cast shadow of upper tier onto lower tier top
    cv.hline(8, 57, 52, c("asphalt", 0))

    # 3/4 Horizontal Top Plane of Upper Dais (y=39..46)
    for y in range(39, 47):
        inset = max(0, 42 - y)
        x0 = 7 + inset
        x1 = 56 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 39:
                cv.px(x, y, c("kuro", 0))
            elif y == 40:
                cv.px(x, y, c("kawara", 3) if x < 34 else c("kawara", 2))
            elif y == 46:
                cv.px(x, y, c("pavement", 1))
            else:
                h = dhash(x, y, 202)
                if h > 215:
                    cv.px(x, y, c("kawara", 3))
                elif h < 55:
                    cv.px(x, y, c("asphalt", 2))
                else:
                    cv.px(x, y, c("pavement", 2 if x < 36 else 1))

    # Obsidian floor tile joints on upper dais wings
    for jx in (14, 49):
        cv.vline(jx, 41, 45, c("asphalt", 1))
    cv.hline(9, 20, 43, c("asphalt", 1))
    cv.hline(43, 54, 43, c("asphalt", 1))

    # Upper Dais Front Riser (y=47..51)
    for y in range(47, 52):
        for x in range(7, 57):
            if y == 51 or x in (7, 56):
                cv.px(x, y, c("kuro", 0))
            elif y == 47:
                cv.px(x, y, c("kawara", 3) if x < 32 else c("kawara", 2))
            else:
                in_relief = (10 <= x <= 20 or 43 <= x <= 53) and y in (48, 49)
                if in_relief:
                    cv.px(x, y, c("ink", 1) if x % 2 == 0 else c("kuro", 2))
                else:
                    cv.px(x, y, c("kuro", 1))
    for bx in (12, 18, 45, 51):
        cv.px(bx, 48, c("brass", 3))
        cv.px(bx, 49, c("brass", 1))

    # --- 4. Gold-Trimmed Crimson Silk Carpet Runner (x=22..41, y=40..62) ---
    for y in range(40, 62):
        is_riser = y in (47, 48, 49, 50, 51, 57, 58, 59, 60, 61)
        is_step_lip = y in (46, 56)
        for x in range(22, 42):
            if x in (22, 41):
                # Outer soft dark crimson-bronze edge
                cv.px(x, y, c("red", 0) if is_riser else c("brass", 1))
            elif x in (23, 40):
                # Gleaming gold brocade border
                gold_idx = 4 if is_step_lip else (2 if is_riser else 3)
                cv.px(x, y, c("brass", gold_idx))
            elif x in (24, 39):
                cv.px(x, y, c("maple", 1) if is_riser else c("red", 1))
            else:
                # Crimson silk damask field
                if is_step_lip:
                    cv.px(x, y, c("red", 4) if x < 34 else c("red", 3))
                elif is_riser:
                    base = 1 if y in (50, 51, 60, 61) else 2
                    cv.px(x, y, c("red", base) if (x + y) % 2 == 0 else c("maple", base))
                else:
                    # Horizontal silk step top plane
                    damask = ((x - 25) + (y * 2)) % 5 == 0
                    if damask:
                        cv.px(x, y, c("red", 4))
                    else:
                        cv.px(x, y, c("red", 3 if x < 34 else 2))

    # Embroidered Golden Heavenly Demon Flame Medallion on Lower Carpet Top (y=52..55)
    for dx, dy, gi in (
        (31, 52, 4), (32, 52, 4),
        (30, 53, 3), (31, 53, 5), (32, 53, 5), (33, 53, 3),
        (29, 54, 2), (30, 54, 4), (31, 54, 3), (32, 54, 3), (33, 54, 4), (34, 54, 2),
        (31, 55, 3), (32, 55, 3),
    ):
        cv.px(dx, dy, c("brass", gi))

    # Gold Carpet Fringe Tassels at Bottom Hem (y=62)
    for x in range(23, 41):
        cv.px(x, 62, c("brass", 3 if x % 2 == 1 else 1))

    # --- 5. Jagged Sculpted Obsidian Backrest & Dragon-Bone Wing Ribs (y=2..30) ---
    # Outer jagged volcanic obsidian silhouette (symmetrical dramatic flare)
    wing_spans: Dict[int, Tuple[int, int]] = {
        4: (29, 34),
        5: (28, 35),
        6: (27, 36),
        7: (25, 38),
        8: (24, 39),
        9: (22, 41),
        10: (20, 43),
        11: (18, 45),
        12: (17, 46),
        13: (16, 47),
        14: (15, 48),
        15: (16, 47),
        16: (15, 48),
        17: (14, 49),
        18: (15, 48),
        19: (16, 47),
        20: (15, 48),
        21: (14, 49),
        22: (15, 48),
        23: (16, 47),
        24: (17, 46),
        25: (17, 46),
        26: (18, 45),
        27: (18, 45),
        28: (18, 45),
    }
    for y, (lx, rx) in wing_spans.items():
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.px(x, y, c("kuro", 0))
            elif x in (lx + 1, rx - 1):
                # Sunlit obsidian bevel on left wing, purple-slate glint on right
                cv.px(x, y, c("kawara", 4 if x < 32 else 2))
            else:
                # Faceted volcanic obsidian with mystic dark-amethyst veins
                dist = abs(x - 31.5)
                if int(dist + y) % 5 == 0:
                    cv.px(x, y, c("rooftile", 1))
                elif x < 31:
                    cv.px(x, y, c("kuro", 2 if (x + y) % 3 else 3))
                else:
                    cv.px(x, y, c("ink", 1 if (x + y) % 2 else 2))

    # Central Obsidian Spire Finial (y=1..5)
    cv.hline(31, 32, 1, c("kuro", 0))
    cv.px(30, 2, c("kuro", 0))
    cv.px(31, 2, c("kawara", 4))
    cv.px(32, 2, c("kuro", 2))
    cv.px(33, 2, c("kuro", 0))
    for y in (3, 4):
        cv.px(29, y, c("kuro", 0))
        cv.px(30, y, c("kawara", 4))
        cv.px(31, y, c("rooftile", 1))
        cv.px(32, y, c("ink", 2))
        cv.px(33, y, c("kuro", 1))
        cv.px(34, y, c("kuro", 0))

    # Twin Secondary Obsidian Side Spikes (y=6..11)
    for sx, dir_sign in ((22, -1), (41, 1)):
        cv.px(sx + dir_sign, 6, c("kuro", 0))
        cv.px(sx, 7, c("kuro", 0))
        cv.px(sx + dir_sign, 7, c("kawara", 4 if dir_sign < 0 else 2))
        cv.px(sx, 8, c("kawara", 3))
        cv.px(sx - dir_sign, 8, c("kuro", 1))

    # Carved Pale Demon-Bone Wing Ribs Clasping the Obsidian Flanks (3 pairs)
    for rib_y in (13, 17, 21):
        # Left curved bone rib
        cv.px(15, rib_y - 1, c("cream", 5))
        cv.px(16, rib_y - 1, c("cream", 4))
        cv.px(16, rib_y, c("cream", 2))
        cv.px(17, rib_y, c("cream", 5))
        cv.px(18, rib_y, c("cream", 3))
        cv.px(19, rib_y + 1, c("cream", 4))
        cv.px(20, rib_y + 1, c("cream", 2))
        cv.px(15, rib_y, c("cream", 0))
        # Right curved bone rib
        cv.px(48, rib_y - 1, c("cream", 4))
        cv.px(47, rib_y - 1, c("cream", 3))
        cv.px(47, rib_y, c("cream", 1))
        cv.px(46, rib_y, c("cream", 4))
        cv.px(45, rib_y, c("cream", 2))
        cv.px(44, rib_y + 1, c("cream", 3))
        cv.px(43, rib_y + 1, c("cream", 1))
        cv.px(48, rib_y, c("cream", 0))

    # --- 6. Horned Demon / Dragon Crest at Crown (x=21..42, y=3..13) ---
    # Sweeping Curved Demon Horns Arcing Outward-Upward
    left_horn = [
        (27, 7, 3), (26, 6, 4), (25, 6, 5), (24, 5, 5),
        (23, 4, 5), (22, 3, 6), (21, 2, 6),
    ]
    for hx, hy, ci in left_horn:
        cv.px(hx, hy, c("cream", ci))
        cv.px(hx, hy + 1, c("cream", max(1, ci - 3)))
        cv.px_if_empty(hx - 1, hy, c("cream", 0))
    right_horn = [
        (36, 7, 3), (37, 6, 3), (38, 6, 4), (39, 5, 4),
        (40, 4, 5), (41, 3, 5), (42, 2, 6),
    ]
    for hx, hy, ci in right_horn:
        cv.px(hx, hy, c("cream", ci))
        cv.px(hx, hy + 1, c("cream", max(1, ci - 3)))
        cv.px_if_empty(hx + 1, hy, c("cream", 0))

    # Central Sculpted Bone & Gold Demon-Dragon Skull Mask (x=28..35, y=6..12)
    cv.fill_rect(28, 6, 35, 11, c("cream", 4))
    cv.hline(29, 34, 6, c("cream", 6))
    cv.vline(28, 7, 10, c("cream", 2))
    cv.vline(35, 7, 10, c("cream", 1))
    # Golden brow diadem on demon crest
    cv.hline(29, 34, 7, c("brass", 4))
    cv.px(31, 6, c("red", 4))
    cv.px(32, 6, c("red", 3))
    # Glowing crimson eye sockets
    cv.px(29, 8, c("ink", 0))
    cv.px(30, 8, c("red", 4))
    cv.px(33, 8, c("red", 4))
    cv.px(34, 8, c("ink", 0))
    cv.hline(29, 34, 9, c("cream", 3))
    cv.px(31, 9, c("ink", 0))
    cv.px(32, 9, c("ink", 0))
    # Jagged fangs along y=11..12
    for fx in range(28, 36):
        cv.px(fx, 11, c("cream", 5) if fx % 2 == 0 else c("ink", 0))
        if fx in (28, 30, 33, 35):
            cv.px(fx, 12, c("cream", 3))

    # --- 7. Gold-Framed Crimson Velvet Backrest Cushion (x=22..41, y=13..28) ---
    cv.stroke_rect(22, 13, 41, 28, c("brass", 1))
    cv.hline(23, 40, 13, c("brass", 4))
    cv.vline(22, 14, 27, c("brass", 3))
    cv.vline(41, 14, 27, c("brass", 2))
    for y in range(14, 28):
        for x in range(23, 41):
            if y == 14 or x == 23:
                cv.px(x, y, c("maple", 1))
            elif y == 27:
                cv.px(x, y, c("red", 0))
            else:
                # Tufted diamond velvet shading
                dx = (x - 25) % 4
                dy = (y - 16) % 4
                if dx == 0 and dy == 0 and 25 <= x <= 38 and 16 <= y <= 25:
                    cv.px(x, y, c("brass", 4))
                elif dx == 1 and dy == 1 and 25 <= x <= 38 and 16 <= y <= 25:
                    cv.px(x, y, c("red", 0))
                else:
                    cv.px(x, y, c("red", 3 if (x + y < 48) else 2))

    # --- 8. Unmistakable 3/4 Horizontal Plush Blood-Red Seat Plane (y=28..36) ---
    # Deep horizontal top plane (9px tall: y=28..36) proving clear 3/4 view!
    for y in range(28, 37):
        for x in range(21, 43):
            if y == 28:
                # Rear crease under backrest
                cv.px(x, y, c("red", 0))
            elif y == 29:
                cv.px(x, y, c("red", 4) if x < 35 else c("red", 3))
            elif y in (30, 31, 32, 33):
                # Plush horizontal blood-silk cushion surface with sunlit sheen
                tuft = y == 32 and x in (26, 31, 37)
                if tuft:
                    cv.px(x, y, c("maple", 1))
                    cv.px(x, y - 1, c("red", 5))
                elif x < 33 and y <= 31:
                    cv.px(x, y, c("red", 4))
                else:
                    cv.px(x, y, c("red", 3 if x < 37 else 2))
            elif y == 34:
                # Rounded front cushion crown highlight
                cv.px(x, y, c("red", 4) if x < 36 else c("red", 3))
            elif y == 35:
                # Gold corded piping along front lip of seat cushion
                cv.px(x, y, c("brass", 4 if x % 2 == 0 else 2))
            else:
                # Front cushion underside shadow
                cv.px(x, y, c("red", 0))

    # Throne Under-Seat Carved Obsidian Apron & Hanging Bone Fang Fringe (y=37..43)
    cv.fill_rect(21, 37, 42, 43, c("kuro", 1))
    cv.hline(21, 42, 37, c("kuro", 0))
    cv.hline(22, 41, 43, c("kuro", 0))
    for fx in range(23, 41, 3):
        cv.px(fx, 38, c("brass", 3))
        cv.px(fx, 39, c("cream", 5))
        cv.px(fx, 40, c("cream", 3))
        cv.px(fx + 1, 38, c("brass", 2))
        cv.px(fx + 1, 39, c("cream", 2))
    # Central golden demon-eye clasp on apron
    cv.fill_rect(30, 40, 33, 42, c("brass", 3))
    cv.px(31, 41, c("red", 4))
    cv.px(32, 41, c("red", 3))

    # --- 9. Twin Obsidian Armrest Piers & 3D Bronze/Bone Demon Skulls (y=24..44) ---
    for ax0, is_left in ((15, True), (42, False)):
        ax1 = ax0 + 6  # 7px wide sturdy armrest pier
        # 3/4 Horizontal Armrest Top Pad (y=24..29)
        cv.fill_bevel_rect(
            ax0, 24, ax1, 29,
            fill=c("kawara", 2 if is_left else 1),
            top_hi=c("kawara", 4 if is_left else 3),
            bot_sh=c("kuro", 1),
            contour=c("kuro", 0),
        )
        # Gold trim inlay down center of armrest top
        cv.vline(ax0 + 3, 25, 28, c("brass", 3))

        # Lower Obsidian Pier Body (y=30..44)
        cv.fill_rect(ax0, 30, ax1, 44, c("kuro", 2 if is_left else 1))
        cv.vline(ax0, 30, 44, c("kuro", 0))
        cv.vline(ax1, 30, 44, c("kuro", 0))
        cv.hline(ax0, ax1, 44, c("kuro", 0))
        cv.hline(ax0 + 1, ax1 - 1, 43, c("brass", 2))
        cv.hline(ax0 + 1, ax1 - 1, 38, c("brass", 3))
        cv.hline(ax0 + 1, ax1 - 1, 39, c("kuro", 0))

        # Sculpted 3D Bronze-and-Bone Demon Skull on Front of Armrest (y=29..36)
        sx0 = ax0 + 1  # 5px wide skull (sx0..sx0+4)
        # Cranium dome
        cv.hline(sx0 + 1, sx0 + 3, 29, c("brass", 4))
        cv.hline(sx0, sx0 + 4, 30, c("cream", 4))
        cv.px(sx0 + 1, 30, c("cream", 6))
        cv.hline(sx0, sx0 + 4, 31, c("brass", 3))
        # Hollow dark eye sockets + red glint
        cv.hline(sx0, sx0 + 4, 32, c("cream", 3))
        cv.px(sx0 + 1, 32, c("ink", 0))
        cv.px(sx0 + 3, 32, c("ink", 0))
        # Cheekbones & nasal cavity
        cv.hline(sx0, sx0 + 4, 33, c("brass", 3))
        cv.px(sx0 + 2, 33, c("ink", 0))
        # Skull teeth / maxilla
        for tx in range(sx0 + 1, sx0 + 4):
            cv.px(tx, 34, c("cream", 5) if (tx - sx0) % 2 == 1 else c("brass", 1))
        cv.hline(sx0 + 1, sx0 + 3, 35, c("brass", 0))

    # --- 10. Twin Tall Bronze Flame-Braziers on Upper Dais Wings (y=11..45) ---
    for bcx in (9, 54):
        # Contact shadow on upper dais stone top
        cv.hline(bcx - 3, bcx + 4, 45, c("kuro", 0))
        cv.hline(bcx - 2, bcx + 3, 46, c("asphalt", 0))

        # Stepped Bronze Tripod Pedestal (y=41..44)
        cv.hline(bcx - 3, bcx + 3, 44, c("brass", 0))
        cv.hline(bcx - 3, bcx + 3, 43, c("brass", 2))
        cv.px(bcx - 2, 43, c("brass", 4))
        cv.hline(bcx - 2, bcx + 2, 42, c("brass", 3))
        cv.hline(bcx - 2, bcx + 2, 41, c("brass", 0))

        # Tall Fluted Bronze & Dark-Iron Column Shaft (y=28..40)
        for y in range(28, 41):
            cv.px(bcx - 2, y, c("kuro", 0))
            cv.px(bcx - 1, y, c("kuro", 3))
            cv.px(bcx, y, c("brass", 2) if y % 2 == 0 else c("kuro", 2))
            cv.px(bcx + 1, y, c("kuro", 1))
            cv.px(bcx + 2, y, c("kuro", 0))

        # Ornate Golden Collar Ring & Dragon-Fin Hooks at Mid-Shaft (y=34..35)
        cv.hline(bcx - 3, bcx + 3, 34, c("brass", 4))
        cv.hline(bcx - 3, bcx + 3, 35, c("brass", 1))
        cv.px(bcx - 3, 33, c("brass", 3))
        cv.px(bcx + 3, 33, c("brass", 2))

        # Wide 3/4 Clawed Bronze Fire Bowl (y=22..27)
        cv.hline(bcx - 3, bcx + 3, 27, c("brass", 0))
        cv.hline(bcx - 4, bcx + 4, 26, c("brass", 1))
        cv.px(bcx - 3, 26, c("brass", 3))
        cv.hline(bcx - 5, bcx + 5, 25, c("brass", 2))
        cv.px(bcx - 4, 25, c("brass", 4))
        cv.px(bcx + 5, 25, c("brass", 0))
        # 3/4 Elliptical Rim & Glowing Coal Bed (y=22..24)
        cv.hline(bcx - 5, bcx + 5, 24, c("brass", 4))
        cv.px(bcx - 5, 24, c("brass", 0))
        cv.px(bcx + 5, 24, c("brass", 0))
        cv.px(bcx - 5, 23, c("brass", 5))
        cv.px(bcx + 5, 23, c("brass", 3))
        cv.hline(bcx - 4, bcx + 4, 23, c("red", 3))
        cv.hline(bcx - 3, bcx + 3, 22, c("brass", 1))

        # Roaring Multi-Tongued Cult Fire (y=11..23)
        flame_pixels = [
            # Outer crimson flame licks
            (-4, 22, "red", 3), (4, 22, "red", 3),
            (-4, 21, "red", 4), (4, 21, "red", 3),
            (-3, 20, "red", 4), (4, 20, "red", 3),
            (-4, 19, "red", 3), (3, 19, "red", 4),
            (-3, 18, "red", 4), (3, 18, "red", 3),
            (-2, 17, "red", 4), (2, 17, "red", 4),
            (-2, 16, "red", 3), (2, 16, "orange", 3),
            (-1, 15, "red", 4), (1, 15, "red", 3),
            (0, 13, "red", 4),
            # Mid-layer blazing orange tongues
            (-3, 22, "orange", 3), (3, 22, "orange", 3),
            (-3, 21, "orange", 4), (3, 21, "orange", 3),
            (-2, 20, "orange", 4), (2, 20, "orange", 4), (3, 20, "orange", 3),
            (-2, 19, "orange", 4), (2, 19, "orange", 4),
            (-2, 18, "orange", 5), (1, 18, "orange", 4), (2, 18, "orange", 3),
            (-1, 17, "orange", 5), (1, 17, "orange", 4),
            (-1, 16, "orange", 4), (0, 16, "orange", 5), (1, 16, "orange", 3),
            (0, 15, "orange", 5),
            (0, 14, "orange", 4), (-1, 14, "red", 3),
            # White-hot golden core
            (-2, 23, "yellow", 4), (-1, 23, "yellow", 5), (0, 23, "cream", 6), (1, 23, "yellow", 5), (2, 23, "orange", 4),
            (-2, 22, "yellow", 4), (-1, 22, "cream", 6), (0, 22, "cream", 6), (1, 22, "yellow", 5), (2, 22, "yellow", 4),
            (-1, 21, "yellow", 5), (0, 21, "cream", 6), (1, 21, "yellow", 5), (2, 21, "orange", 4),
            (-1, 20, "yellow", 5), (0, 20, "yellow", 5), (1, 20, "yellow", 4),
            (-1, 19, "yellow", 4), (0, 19, "yellow", 5), (1, 19, "orange", 4),
            (0, 18, "yellow", 5), (-1, 18, "yellow", 4),
            (0, 17, "yellow", 4),
            # Detached rising ember sparks
            (-2, 13, "orange", 4),
            (2, 14, "orange", 3),
            (0, 11, "yellow", 4),
        ]
        mirror = 1 if bcx < 32 else -1
        for dx, fy, rname, ridx in flame_pixels:
            cv.px(bcx + dx * mirror, fy, c(rname, ridx))

    return cv


# ---------------------------------------------------------------------------
# Sprite 2: mu-w12-in-tea-ceremony-mat.png (3x2 = 48x32px)
# 다관 좌식 다도 평상 — Raised 3/4 Wooden & Woven-Bamboo Tea Platform
# ---------------------------------------------------------------------------


def build_tea_ceremony_mat(pb: PaletteBank) -> PixelCanvas:
    """
    48x32 3/4 Wuxia teahouse raised sitting platform (다도 평상):
      - Raised low cedar & floorwood platform (x=2..45, y=3..29) with carved scroll apron & legs
      - Generous 3/4 horizontal woven-bamboo mat surface (y=5..21) + jade brocade runner strip
      - 2 plush embroidered brocade floor cushions (방석, left crimson, right celadon-jade + tassels)
      - Dark rosewood draining tea tray (차판, center x=16..31, y=6..19) holding:
          * Reddish-brown Yixing 자사호 clay teapot
          * 3 luminous celadon teacups (청자 찻잔)
          * Dainty plate of pink/white cherry-blossom 화과자 sweets
          * Miniature tripod bronze incense burner with delicate sandalwood wisp
    """
    cv = PixelCanvas(48, 32)
    c = pb.c

    # --- 1. Ground Contact Shadow under Raised Platform & Legs ---
    cv.drop_shadow_rect(4, 27, 46, 30, c("kuro", 0), cut_corners=True)
    cv.hline(8, 39, 30, c("kuro", 0))

    # --- 2. Raised Wooden Frame & Woven-Bamboo Top Plane (x=2..45, y=3..22) ---
    # Outer cedar timber frame with mitred corners & brass corner brackets
    cv.fill_bevel_rect(
        2, 3, 45, 22,
        fill=c("cedar", 3), top_hi=c("cedar", 5), bot_sh=c("cedar", 1), contour=c("cedar", 0),
    )
    # Second inner frame molding (2px wide timber rail around top perimeter)
    cv.stroke_rect(4, 5, 43, 20, c("cedar", 2))
    cv.hline(4, 43, 4, c("cedar", 4))
    cv.hline(4, 43, 21, c("floorwood", 2))

    # Antique Brass Corner Plates on all 4 corners of platform frame
    for bx, by in ((3, 4), (43, 4), (3, 20), (43, 20)):
        cv.px(bx, by, c("brass", 4))
        cv.px(bx + (1 if bx < 24 else -1), by, c("brass", 3))
        cv.px(bx, by + (1 if by < 12 else -1), c("brass", 2))

    # Inner Woven-Bamboo & Rush Mat Surface (돗자리, x=5..42, y=5..20)
    for y in range(5, 21):
        for x in range(5, 43):
            if y == 5 or x == 5:
                # Subtle 1px inner recess shadow inside cedar rail
                cv.px(x, y, c("straw", 2))
            else:
                # Authentic bamboo-slat horizontal weave with vertical rush binding threads
                bind_col = x in (13, 23, 24, 34)
                if bind_col:
                    cv.px(x, y, c("moss", 2 if y % 2 == 0 else 3))
                else:
                    slat = (y + (x // 4)) % 2
                    sunlit = x + y < 38
                    if slat == 0:
                        cv.px(x, y, c("straw", 5 if sunlit else 4))
                    else:
                        cv.px(x, y, c("cream", 4 if sunlit else 3))

    # Central Woven Jade-Silk Table Runner under the Tea Tray (x=15..32, y=5..20)
    for y in range(5, 21):
        cv.px(15, y, c("brass", 3 if y % 2 == 0 else 2))
        cv.px(32, y, c("brass", 3 if y % 2 == 0 else 2))
        for x in range(16, 32):
            cv.px(x, y, c("midori", 2 if (x + y) % 2 == 0 else 3))

    # --- 3. Carved Front Apron & Sturdy Corner/Center Legs (y=22..29) ---
    # Front lip molding under tabletop (y=22..23)
    cv.hline(2, 45, 22, c("cedar", 0))
    cv.hline(3, 44, 23, c("floorwood", 3))
    cv.px(2, 23, c("wood", 0))
    cv.px(45, 23, c("wood", 0))

    # Carved Apron Waist & Scroll Cutouts (y=24..26)
    for y in range(24, 27):
        for x in range(3, 45):
            if x in (3, 44):
                cv.px(x, y, c("wood", 0))
            elif y == 24:
                cv.px(x, y, c("wood", 3 if x < 26 else 2))
            elif y == 25:
                # Fretwork scroll reliefs + center brass cloud clasp
                if 22 <= x <= 25:
                    cv.px(x, y, c("brass", 4 if x in (23, 24) else 2))
                elif x in (11, 12, 16, 17, 30, 31, 35, 36):
                    cv.px(x, y, c("floorwood", 3))
                else:
                    cv.px(x, y, c("wood", 1))
            else:
                # Open arch under-cutouts between legs (y=26)
                in_leg = (3 <= x <= 8) or (21 <= x <= 26) or (39 <= x <= 44)
                if in_leg:
                    cv.px(x, y, c("wood", 2 if x % 3 else 1))
                else:
                    cv.px(x, y, c("kuro", 0))

    # Carved Corner & Center Platform Feet (y=27..29)
    for lx0, lx1 in ((3, 8), (22, 25), (39, 44)):
        for y in range(27, 29):
            cv.px(lx0, y, c("wood", 0))
            cv.px(lx1, y, c("wood", 0))
            for x in range(lx0 + 1, lx1):
                cv.px(x, y, c("floorwood", 2 if x == lx0 + 1 else 1))
        cv.hline(lx0 + 1, lx1 - 1, 29, c("wood", 0))

    # --- 4. Embroidered Brocade Floor Cushions (방석, Left & Right) ---
    # Left Cushion: Plush Crimson-Scarlet Brocade (x=6..14, y=8..17)
    cv.hline(7, 15, 18, c("straw", 1))  # soft mat contact shadow
    cv.fill_bevel_rect(
        6, 8, 14, 16,
        fill=c("red", 3), top_hi=c("red", 4), bot_sh=c("red", 1), contour=c("red", 0),
    )
    # Plump 3D front bolster thickness of left cushion (y=16..17)
    cv.hline(7, 13, 16, c("red", 2))
    cv.hline(7, 13, 17, c("red", 0))
    # Central golden embroidered lotus stitch + corner gold tassels
    cv.px(10, 12, c("brass", 5))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        cv.px(10 + dx, 12 + dy, c("brass", 3))
    for tx, ty in ((6, 8), (14, 8), (6, 17), (14, 17)):
        cv.px(tx, ty, c("brass", 4))

    # Right Cushion: Plush Jade-Celadon Brocade (x=33..41, y=8..17)
    cv.hline(34, 42, 18, c("straw", 1))  # soft mat contact shadow
    cv.fill_bevel_rect(
        33, 8, 41, 16,
        fill=c("teal", 3), top_hi=c("teal", 4), bot_sh=c("teal", 1), contour=c("teal", 0),
    )
    # Plump 3D front bolster thickness of right cushion (y=16..17)
    cv.hline(34, 40, 16, c("teal", 2))
    cv.hline(34, 40, 17, c("teal", 0))
    # Central golden knot embroidery + crimson-gold corner tassels
    cv.px(37, 12, c("brass", 5))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        cv.px(37 + dx, 12 + dy, c("brass", 3))
    for tx, ty in ((33, 8), (41, 8), (33, 17), (41, 17)):
        cv.px(tx, ty, c("red", 4) if ty == 17 else c("brass", 4))

    # --- 5. Low Rosewood Tea Tray (차판, x=16..31, y=7..19) ---
    cv.hline(17, 32, 20, c("midori", 0))  # tray cast shadow on runner
    cv.vline(32, 8, 19, c("midori", 0))
    # Outer rosewood tray rim
    cv.fill_rect(16, 7, 31, 19, c("darkwood", 2))
    cv.stroke_rect(16, 7, 31, 19, c("darkwood", 0))
    cv.hline(17, 30, 7, c("wood", 4))
    cv.vline(16, 8, 18, c("wood", 3))
    cv.hline(17, 30, 18, c("wood", 3))
    # Slotted warm-wood inner drain bed (x=18..29, y=9..17)
    for y in range(9, 18):
        for x in range(18, 30):
            slotted = y in (11, 14, 16) and x % 2 == 0
            cv.px(x, y, c("darkwood", 1) if slotted else c("wood", 2))

    # --- 6. Tea Ceremony Micro-Props ---
    # (A) Miniature Tripod Bronze Incense Burner near North Rim (x=22..25, y=3..7)
    # Curling pale sandalwood smoke wisp rising to y=1
    cv.px(23, 5, c("brass", 0))
    cv.px(24, 5, c("brass", 0))
    cv.hline(22, 25, 6, c("brass", 2))
    cv.px(23, 6, c("brass", 4))
    cv.px(24, 4, c("red", 4))       # glowing incense tip
    cv.px(23, 4, c("brass", 3))
    cv.px(24, 3, c("cream", 5))     # smoke curl
    cv.px(25, 2, c("coolwhite", 4))
    cv.px(24, 1, c("coolwhite", 5))

    # (B) Reddish-Brown Yixing 자사호 Clay Teapot (x=18..23, y=9..13)
    # Loop handle on left (x=18), plump clay belly (x=19..22), spout on right (x=23)
    cv.px(18, 10, c("aka", 3))
    cv.px(18, 11, c("aka", 1))
    cv.fill_rect(19, 9, 22, 12, c("brick", 4))
    cv.px(19, 9, c("aka", 5))       # sunlit clay shoulder
    cv.px(20, 9, c("aka", 6))       # lid rim highlight
    cv.px(20, 8, c("brass", 4))     # tiny golden lid finial knob
    cv.px(21, 8, c("brick", 2))
    cv.hline(19, 22, 12, c("brick", 2))
    cv.hline(19, 22, 13, c("darkwood", 0))
    cv.px(23, 10, c("aka", 4))      # curved pouring spout
    cv.px(23, 9, c("aka", 5))

    # (C) 3 Luminous Celadon Teacups (청자 찻잔, 3x3 each with amber tea inside)
    for cx, cy in ((26, 8), (27, 12), (25, 15)):
        cv.px(cx, cy, c("teal", 4))
        cv.px(cx + 1, cy, c("glass", 6))      # porcelain-celadon rim glint
        cv.px(cx + 2, cy, c("teal", 3))
        cv.px(cx, cy + 1, c("teal", 3))
        cv.px(cx + 1, cy + 1, c("orange", 3)) # warm golden-amber oolong tea
        cv.px(cx + 2, cy + 1, c("teal", 2))
        cv.px(cx, cy + 2, c("teal", 0))
        cv.px(cx + 1, cy + 2, c("teal", 1))
        cv.px(cx + 2, cy + 2, c("teal", 0))

    # (D) Dainty Lacquer Plate of Pink & White Blossom 화과자 Sweets (x=18..23, y=14..18)
    cv.fill_rect(18, 14, 23, 17, c("kuro", 1))
    cv.hline(19, 22, 14, c("kuro", 3))
    cv.hline(19, 22, 18, c("darkwood", 0))
    # Pink cherry-blossom wagashi (left)
    cv.px(19, 15, c("pink", 5))
    cv.px(20, 15, c("pink", 4))
    cv.px(19, 16, c("pink", 3))
    cv.px(20, 16, c("red", 3))
    # Snowy white plum-blossom wagashi + green matcha leaf (right)
    cv.px(21, 15, c("white", 6))
    cv.px(22, 15, c("foliage", 4))
    cv.px(21, 16, c("white", 4))
    cv.px(22, 16, c("white", 5))

    return cv


# ---------------------------------------------------------------------------
# Sprite 3: mu-w12-in-prison-bamboo-cage.png (3x3 = 48x48px)
# 사파 지하감옥 철목 수감 우리 — Unorthodox Dungeon Iron-Bound Timber & Bamboo Cage
# ---------------------------------------------------------------------------


def build_prison_bamboo_cage(pb: PaletteBank) -> PixelCanvas:
    """
    48x48 3/4 sinister unorthodox-sect dungeon holding cage:
      - Unmistakable 3/4 top cross-grid grating roof (y=3..18, ~35% of height!)
      - Heavy iron-reinforced dark timber corner posts & perimeter beams
      - Raised damp stone dungeon slab inside (y=29..44) with scattered prisoner straw
      - Recessed dark back-wall bars + hanging forged-iron chains & open wrist shackles
      - Alternating thick cured-bamboo poles (jointed) & forged-iron bars on south face
      - Padlock-bolted central iron gate door (x=17..30) with blood-talisman seal
    """
    cv = PixelCanvas(48, 48)
    c = pb.c

    # --- 1. Ground Contact Shadow under Stone Sill Plinth ---
    cv.drop_shadow_rect(5, 44, 45, 46, c("kuro", 0), cut_corners=True)
    cv.hline(7, 43, 47, c("kuro", 0))

    # --- 2. Interior Dungeon Stone Floor Slab & Sill Plinth (x=4..43, y=29..45) ---
    # 3/4 Interior Stone Floor Plane (y=29..41)
    for y in range(29, 42):
        inset = max(0, (33 - y) // 2)
        x0 = 5 + inset
        x1 = 42 - inset
        for x in range(x0, x1 + 1):
            h = dhash(x, y, 303)
            # Flagstone course mortar joints
            mortar = (y in (33, 37)) or (x in (14, 24, 34) and y % 4 != 0)
            if mortar:
                cv.px(x, y, c("asphalt", 0))
            elif (x < 13 or x > 35) and y < 35 and h > 165:
                # Damp dungeon moss in shadowed corners
                cv.px(x, y, c("moss", 1 if h < 215 else 2))
            else:
                cv.px(x, y, c("pavement", 2 if (h > 130 and y > 34) else 1))

    # Scattered Prisoner Straw Clusters & Cracked Wooden Bowl Inside Cage
    straw_clusters = [
        # Left-rear straw bedding pile
        (9, 34, 3), (10, 34, 4), (11, 34, 5), (12, 34, 3), (13, 34, 2),
        (8, 35, 2), (9, 35, 5), (10, 35, 4), (11, 35, 3), (12, 35, 5), (14, 35, 3),
        (8, 36, 4), (9, 36, 3), (10, 36, 5), (11, 36, 4), (12, 36, 2), (13, 36, 4),
        (9, 37, 2), (10, 37, 3), (11, 37, 5), (12, 37, 3), (15, 37, 4),
        (10, 38, 4), (11, 38, 2), (13, 38, 3), (14, 38, 5),
        # Right-front sparse straw wisps
        (31, 36, 3), (32, 36, 4), (34, 36, 2),
        (30, 37, 4), (31, 37, 5), (32, 37, 3), (33, 37, 4), (35, 37, 3),
        (29, 38, 2), (31, 38, 3), (32, 38, 5), (34, 38, 4), (36, 38, 2),
        (32, 39, 3), (33, 39, 4),
    ]
    for sx, sy, si in straw_clusters:
        cv.px(sx, sy, c("straw", si))

    # Chipped wooden prisoner ration bowl on right floor (x=28..31, y=34..36)
    cv.hline(28, 30, 34, c("wood", 4))
    cv.hline(28, 30, 35, c("wood", 2))
    cv.px(29, 34, c("darkwood", 1))
    cv.hline(28, 30, 36, c("darkwood", 0))

    # --- 3. Recessed Back-Wall Timber Posts & Shadowed Rear Bars (y=6..31) ---
    # Back-left and back-right inner corner posts seen in 3/4 depth (x=7..9, x=38..40)
    for bx in (7, 38):
        cv.fill_rect(bx, 6, bx + 2, 31, c("darkwood", 2))
        cv.vline(bx, 6, 31, c("darkwood", 0))
        cv.vline(bx + 2, 6, 31, c("darkwood", 0))
    # Horizontal rear waist cross-rail (y=21..22)
    cv.hline(8, 39, 21, c("darkwood", 2))
    cv.hline(8, 39, 22, c("darkwood", 0))

    # Parallax-offset rear vertical bars (darker tones so front bars pop in 3D!)
    for rx in (12, 16, 20, 24, 28, 32, 36):
        is_bamboo = rx in (12, 24, 36)
        for y in range(6, 31):
            if is_bamboo:
                joint = y % 6 == 0
                cv.px(rx, y, c("darkwood", 1) if joint else c("moss", 1))
                cv.px(rx + 1, y, c("darkwood", 0))
            else:
                cv.px(rx, y, c("kuro", 2))
                cv.px(rx + 1, y, c("kuro", 0))

    # --- 4. Hanging Iron Chains & Open Wrist Shackles Inside Cage ---
    for chx, chy_end in ((14, 29), (33, 27)):
        for cy in range(18, chy_end):
            # Alternating chain link silhouette
            if cy % 2 == 0:
                cv.px(chx, cy, c("steel", 4))
                cv.px(chx + 1, cy, c("steel", 1))
            else:
                cv.px(chx, cy, c("steel", 2))
        # Curved open iron wrist manacle ring at bottom of chain
        my = chy_end
        cv.px(chx - 1, my, c("steel", 3))
        cv.px(chx, my, c("steel", 5))
        cv.px(chx + 1, my, c("steel", 3))
        cv.px(chx - 1, my + 1, c("steel", 4))
        cv.px(chx + 1, my + 1, c("steel", 2))
        cv.px(chx - 1, my + 2, c("steel", 1))
        cv.px(chx + 1, my + 2, c("steel", 1))

    # --- 5. Unmistakable 3/4 Top Cross-Grid Grating Roof (y=3..18, ~35% height!) ---
    # Rear Roof Timber Header Beam (x=6..41, y=3..5)
    cv.fill_rect(6, 3, 41, 5, c("wood", 3))
    cv.hline(6, 41, 3, c("wood", 0))
    cv.hline(7, 40, 4, c("wood", 5))
    cv.hline(6, 41, 5, c("darkwood", 1))

    # Left & Right Receding 3/4 Roof Side Beams (y=4..17)
    for y in range(4, 18):
        shift = (17 - y) // 5  # subtle 3/4 perspective taper toward north
        lx = 4 + shift
        rx = 43 - shift
        # Left roof side beam (3px wide)
        cv.px(lx, y, c("wood", 0))
        cv.px(lx + 1, y, c("wood", 5))
        cv.px(lx + 2, y, c("wood", 3))
        cv.px(lx + 3, y, c("darkwood", 0))
        # Right roof side beam (3px wide)
        cv.px(rx - 3, y, c("darkwood", 0))
        cv.px(rx - 2, y, c("wood", 4))
        cv.px(rx - 1, y, c("wood", 2))
        cv.px(rx, y, c("wood", 0))

    # Cross-Grid Roof Grating Bars (Longitudinal cured-bamboo & iron + lateral tie rods)
    # Lateral forged-iron roof tie bars at y=8, y=12
    for ty in (8, 12):
        cv.hline(8, 39, ty, c("steel", 4))
        cv.hline(8, 39, ty + 1, c("kuro", 0))

    # Longitudinal North-to-South Roof Bars (y=5..16)
    roof_bars = [
        (10, "bamboo"),
        (14, "iron"),
        (18, "bamboo"),
        (22, "iron"),
        (25, "iron"),
        (29, "bamboo"),
        (33, "iron"),
        (37, "bamboo"),
    ]
    for rbx, kind in roof_bars:
        for y in range(5, 16):
            if kind == "bamboo":
                node = y in (7, 11, 15)
                cv.px(rbx, y, c("cedar", 2) if node else c("straw", 4))
                cv.px(rbx + 1, y, c("wood", 1) if node else c("moss", 3))
            else:
                cv.px(rbx, y, c("steel", 4 if y < 11 else 3))
                cv.px(rbx + 1, y, c("steel", 1))

    # Heavy Iron Suspension / Anchor Ring Bolted on Center of Roof (x=21..26, y=1..7)
    cv.fill_rect(21, 5, 26, 7, c("steel", 2))
    cv.stroke_rect(21, 5, 26, 7, c("steel", 0))
    cv.px(22, 6, c("steel", 5))
    cv.px(25, 6, c("steel", 4))
    cv.hline(22, 25, 2, c("steel", 4))
    cv.hline(22, 25, 1, c("steel", 0))
    cv.vline(22, 2, 5, c("steel", 5))
    cv.vline(25, 2, 5, c("steel", 2))
    cv.px(23, 3, CLEAR)
    cv.px(24, 3, CLEAR)

    # Front Top Timber Header Beam (x=4..43, y=16..18)
    cv.fill_rect(4, 16, 43, 18, c("wood", 3))
    cv.hline(4, 43, 16, c("wood", 5))
    cv.hline(4, 43, 15, c("wood", 0))
    cv.hline(4, 43, 18, c("darkwood", 0))

    # --- 6. Heavy South Front Timber Corner Posts & Sill Beam ---
    # Front-Left & Front-Right Thick Timber Corner Posts (x=4..7 and x=40..43, y=16..44)
    for px0 in (4, 40):
        for y in range(16, 45):
            cv.px(px0, y, c("wood", 0))
            cv.px(px0 + 1, y, c("wood", 4 if dhash(px0, y, 7) > 60 else 3))
            cv.px(px0 + 2, y, c("wood", 2))
            cv.px(px0 + 3, y, c("darkwood", 0))
        # Forged iron reinforcement straps + bright steel rivets at y=16..18, 29..31, 41..43
        for sy in (16, 29, 41):
            cv.fill_rect(px0, sy, px0 + 3, sy + 2, c("steel", 2))
            cv.hline(px0, px0 + 3, sy, c("steel", 0))
            cv.hline(px0, px0 + 3, sy + 2, c("steel", 0))
            cv.px(px0 + 1, sy + 1, c("steel", 5))
            cv.px(px0 + 2, sy + 1, c("steel", 3))

    # Bolted Iron Roof-Rear Corner Gusset Plates (top-left & top-right of roof)
    for gx0 in (5, 39):
        cv.fill_rect(gx0, 3, gx0 + 3, 5, c("steel", 2))
        cv.stroke_rect(gx0, 3, gx0 + 3, 5, c("steel", 0))
        cv.px(gx0 + 1, 4, c("steel", 5))

    # Front Bottom Timber & Iron-Clad Stone Sill Plinth (x=4..43, y=41..45)
    cv.fill_rect(4, 41, 43, 44, c("wood", 2))
    cv.hline(4, 43, 41, c("wood", 4))
    cv.hline(4, 43, 40, c("darkwood", 0))
    cv.hline(4, 43, 44, c("kuro", 1))
    cv.hline(4, 43, 45, c("kuro", 0))
    for rx in (11, 18, 29, 36):
        cv.fill_rect(rx, 41, rx + 1, 43, c("steel", 3))
        cv.px(rx, 42, c("steel", 5))

    # --- 7. South Front Fixed Cured-Bamboo & Forged-Iron Bars (Left & Right Bays) ---
    front_side_bars = [
        (9, "bamboo"),
        (13, "iron"),
        (33, "iron"),
        (37, "bamboo"),
    ]
    for fbx, kind in front_side_bars:
        for y in range(19, 41):
            if kind == "bamboo":
                # Thick 2px cured green-gold bamboo pole with dark node rings every 6px
                is_node = y in (22, 28, 34, 39)
                if is_node:
                    cv.px(fbx, y, c("cedar", 3))
                    cv.px(fbx + 1, y, c("wood", 1))
                else:
                    cv.px(fbx, y, c("straw", 5 if y < 32 else 4))
                    cv.px(fbx + 1, y, c("moss", 3 if y < 32 else 2))
                cv.px_if_empty(fbx - 1, y, c("wood", 0))
            else:
                cv.px(fbx, y, c("steel", 4 if y < 30 else 3))
                cv.px(fbx + 1, y, c("steel", 1))
                cv.px_if_empty(fbx - 1, y, c("steel", 0))

    # --- 8. Padlock-Bolted Central Iron Gate Door (x=17..30, y=19..42) ---
    # Heavy forged-iron outer door frame
    cv.vline(17, 19, 42, c("steel", 0))
    cv.vline(18, 19, 42, c("steel", 4))
    cv.vline(29, 19, 42, c("steel", 3))
    cv.vline(30, 19, 42, c("steel", 0))
    cv.hline(17, 30, 19, c("steel", 4))
    cv.hline(17, 30, 20, c("steel", 1))
    cv.hline(17, 30, 41, c("steel", 3))
    cv.hline(17, 30, 42, c("steel", 0))

    # Left door iron hinges (y=23, y=37)
    for hy in (23, 37):
        cv.fill_rect(16, hy, 19, hy + 1, c("steel", 3))
        cv.px(17, hy, c("steel", 5))

    # Inner vertical iron & cured-bamboo door bars (x=21, x=24, x=27)
    for dbx in (21, 24, 27):
        for y in range(21, 41):
            if dbx == 24:
                is_node = y in (25, 32, 38)
                cv.px(dbx, y, c("cedar", 3) if is_node else c("straw", 4))
                cv.px(dbx + 1, y, c("wood", 1) if is_node else c("moss", 3))
            else:
                cv.px(dbx, y, c("steel", 4))
                cv.px(dbx + 1, y, c("steel", 1))

    # Horizontal Mid-Door Iron Lock-Bar (y=29..31)
    cv.fill_rect(18, 29, 29, 31, c("steel", 2))
    cv.hline(18, 29, 29, c("steel", 4))
    cv.hline(18, 29, 31, c("steel", 0))

    # Sinister Unorthodox Crimson Sealing Talisman (혈부/봉인부) on Left Door Bar (x=19..20, y=22..27)
    cv.fill_rect(19, 22, 20, 27, c("red", 3))
    cv.px(19, 22, c("red", 4))
    cv.px(19, 24, c("brass", 4))
    cv.px(20, 25, c("brass", 5))
    cv.px(19, 26, c("brass", 3))

    # Heavy Brass & Forged-Iron Padlock Clamped on Right Latch (x=27..31, y=28..35)
    # Curved steel shackle loop (y=28..30)
    cv.hline(28, 30, 28, c("steel", 5))
    cv.px(28, 29, c("steel", 4))
    cv.px(30, 29, c("steel", 3))
    # Heavy antique-brass padlock body (x=27..31, y=30..34)
    cv.fill_rect(27, 30, 31, 34, c("brass", 3))
    cv.stroke_rect(27, 30, 31, 34, c("brass", 0))
    cv.hline(28, 30, 31, c("brass", 5))
    cv.px(29, 32, c("kuro", 0))  # keyhole slot
    cv.px(29, 33, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# Sprite 4: mu-w12-in-map-strategy-table.png (4x2 = 64x32px)
# 무림맹 중원 지형 사판 작전탁 — Murim Alliance War-Room Terrain Sand-Table
# ---------------------------------------------------------------------------


def build_map_strategy_table(pb: PaletteBank) -> PixelCanvas:
    """
    64x32 3/4 heavy carved rosewood Murim Alliance war-room sand-table:
      - ~58% visible horizontal 3/4 tabletop & deep recessed sand basin (y=3..20)
      - Mitred rosewood rails + ornate antique-brass corner brackets & Alliance crest
      - Miniature Central Plains sculpted mountain ranges (NW Songshan/Huashan & NE pass)
      - Winding Yangtze & Yellow rivers in teal/blue with tiny wooden ford bridge
      - Miniature grey-stone walled stronghold & pass gatehouse models
      - Crisp Red vs Blue faction command flags (깃발 말) planted in the terrain
      - Right-side command ledge holding rolled war scroll & golden tiger-tally (호부 영패)
    """
    cv = PixelCanvas(64, 32)
    c = pb.c

    # --- 1. Ground Contact Shadow under Heavy War Table ---
    cv.drop_shadow_rect(4, 27, 61, 30, c("kuro", 0), cut_corners=True)
    cv.hline(7, 58, 30, c("kuro", 0))

    # --- 2. Heavy Carved Rosewood Tabletop Frame (x=2..61, y=3..20) ---
    cv.fill_bevel_rect(
        2, 3, 61, 20,
        fill=c("wood", 3), top_hi=c("wood", 5), bot_sh=c("darkwood", 2), contour=c("darkwood", 0),
    )
    # Rich polished rosewood rail grain along outer rim
    cv.hline(5, 58, 4, c("wood", 5))
    cv.hline(5, 58, 19, c("wood", 4))
    cv.hline(4, 59, 20, c("darkwood", 0))
    # Divider rail between Sand Basin (x=6..49) and Command Ledge (x=51..58)
    cv.vline(50, 4, 19, c("wood", 4))
    cv.vline(51, 5, 18, c("darkwood", 1))

    # Ornate L-Shaped Antique Brass Corner Brackets (4 corners of tabletop)
    corners = [
        (3, 3, 1, 1),
        (60, 3, -1, 1),
        (3, 19, 1, -1),
        (60, 19, -1, -1),
    ]
    for cx, cy, sx, sy in corners:
        cv.px(cx, cy, c("brass", 5 if sy > 0 else 4))
        cv.px(cx + sx, cy, c("brass", 4))
        cv.px(cx + 2 * sx, cy, c("brass", 3))
        cv.px(cx, cy + sy, c("brass", 4))
        cv.px(cx, cy + 2 * sy, c("brass", 2))
        cv.px(cx + sx, cy + sy, c("brass", 2))

    # --- 3. Deep Recessed 3/4 Topographic Sand Basin (x=6..49, y=5..18) ---
    # Inner north & west recessed wood basin walls (2px shadow drop proving depth!)
    cv.hline(6, 49, 5, c("darkwood", 0))
    cv.hline(6, 49, 6, c("darkwood", 2))
    cv.vline(6, 5, 18, c("darkwood", 1))
    cv.hline(6, 49, 18, c("darkwood", 1))

    # Sculpted Central Plains Topographic Sand Bed (x=7..49, y=7..17)
    for y in range(7, 18):
        for x in range(7, 50):
            # Smooth organic elevation contour bands (zero checkerboard!)
            elev = math.sin(x * 0.19 + y * 0.25) + math.cos(x * 0.11 - y * 0.31)
            if elev > 0.85:
                cv.px(x, y, c("straw", 4))
            elif elev > 0.15:
                cv.px(x, y, c("earth", 4))
            elif elev > -0.55:
                cv.px(x, y, c("earth", 3))
            else:
                cv.px(x, y, c("earth", 2))

    # Lush Lowland Forest & Valley Patches on Sand-Table
    forest_cells = [
        (17, 14, 3), (18, 14, 4), (19, 14, 3), (20, 14, 2),
        (16, 15, 2), (17, 15, 4), (18, 15, 3), (19, 15, 2), (21, 15, 3),
        (33, 14, 3), (34, 14, 4), (35, 14, 3), (36, 14, 2),
        (34, 15, 2), (35, 15, 3), (36, 15, 4), (37, 15, 2),
        (26, 8, 3), (27, 8, 4), (28, 8, 2),
    ]
    for fx, fy, fi in forest_cells:
        cv.px(fx, fy, c("moss", fi))

    # --- 4. Winding Yangtze & Yellow Rivers + Tiny Wooden Ford Bridge ---
    # Sinuous main river channel snaking SW -> center ford -> branching NE & SE
    river_main = [
        (8, 16), (9, 16), (10, 15), (11, 15), (12, 14), (13, 14),
        (14, 13), (15, 13), (16, 13), (17, 12), (18, 12), (19, 12),
        (20, 12), (21, 12), (22, 12), (23, 12), (24, 12), (25, 12),
        (26, 12), (27, 12), (28, 11), (29, 11), (30, 11), (31, 11),
        (32, 11), (33, 11), (34, 10), (35, 10), (36, 10), (37, 10),
        (38, 10), (39, 10), (40, 11), (41, 11), (42, 12), (43, 13),
        (44, 13), (45, 14), (46, 14), (47, 15), (48, 15),
    ]
    for rx, ry in river_main:
        # Pale sandy shoal / foam edge on north bank, deep teal-blue channel below
        cv.px(rx, ry - 1, c("teal", 4) if (rx + ry) % 3 else c("glass", 5))
        cv.px(rx, ry, c("blue", 4) if rx % 2 == 0 else c("teal", 3))
        if ry + 1 <= 17:
            cv.px(rx, ry + 1, c("blue", 2))

    # Northern Yellow River tributary joining at (23, 12)
    for tx, ty in ((8, 9), (9, 9), (10, 10), (21, 9), (22, 10), (23, 11)):
        cv.px(tx, ty, c("teal", 4))
        cv.px(tx + 1, ty, c("blue", 3))

    # Tiny Arched Wooden Ford Bridge at Strategic Crossing (x=25..27, y=11..13)
    cv.hline(25, 27, 11, c("cedar", 5))
    cv.hline(25, 27, 12, c("wood", 4))
    cv.hline(25, 27, 13, c("darkwood", 1))

    # --- 5. Miniature Sculpted Central Plains Mountain Ranges ---
    # (A) Grand NW Mountain Range (Mount Hua / Songshan, x=9..21, y=2..11)
    # Rises 2px proudly above the north rim in sculpted 3/4 rocky facets (zero ugly outline!)
    nw_mtn_rows = [
        # (y, [(x, ramp, idx), ...])
        (2, [(14, "stone", 5), (15, "stone", 2)]),
        (3, [(13, "stone", 5), (14, "stone", 6), (15, "stone", 3), (16, "stone", 1), (18, "stone", 5), (19, "stone", 2)]),
        (4, [(12, "stone", 4), (13, "stone", 6), (14, "stone", 5), (15, "stone", 3), (16, "stone", 2), (17, "stone", 4), (18, "stone", 5), (19, "stone", 3), (20, "stone", 1)]),
        (5, [(11, "moss", 3), (12, "stone", 5), (13, "stone", 5), (14, "stone", 4), (15, "stone", 2), (16, "stone", 1), (17, "stone", 5), (18, "stone", 4), (19, "stone", 2), (20, "stone", 1)]),
        (6, [(10, "moss", 3), (11, "moss", 4), (12, "stone", 4), (13, "stone", 4), (14, "stone", 3), (15, "stone", 2), (16, "moss", 2), (17, "stone", 4), (18, "stone", 3), (19, "stone", 2), (20, "moss", 2)]),
        (7, [(9, "moss", 2), (10, "moss", 4), (11, "moss", 4), (12, "moss", 3), (13, "stone", 3), (14, "stone", 2), (15, "moss", 2), (16, "moss", 3), (17, "moss", 4), (18, "stone", 3), (19, "moss", 2), (20, "moss", 1)]),
        (8, [(9, "moss", 3), (10, "moss", 4), (11, "foliage", 3), (12, "moss", 3), (13, "moss", 2), (14, "moss", 2), (16, "moss", 3), (17, "moss", 3), (18, "moss", 2), (19, "moss", 1)]),
        (9, [(10, "moss", 2), (11, "moss", 3), (12, "moss", 2), (17, "moss", 2), (18, "moss", 1)]),
    ]
    for my, cells in nw_mtn_rows:
        for mx, mr, mi in cells:
            cv.px(mx, my, c(mr, mi))
    # Subtle soft stone[0] outer contour ONLY on the tips rising above tabletop y=2..3
    for sx, sy in ((13, 2), (16, 2), (18, 2), (20, 3)):
        cv.px_if_empty(sx, sy, c("stone", 0))

    # (B) NE Strategic Pass Ridge (x=34..42, y=3..9)
    ne_mtn_rows = [
        (3, [(37, "stone", 5), (38, "stone", 2)]),
        (4, [(36, "stone", 5), (37, "stone", 6), (38, "stone", 3), (39, "stone", 1)]),
        (5, [(35, "moss", 3), (36, "stone", 5), (37, "stone", 4), (38, "stone", 2), (39, "stone", 2), (40, "moss", 2)]),
        (6, [(34, "moss", 3), (35, "moss", 4), (36, "stone", 4), (37, "stone", 3), (38, "moss", 2), (39, "moss", 3), (40, "moss", 1)]),
        (7, [(34, "moss", 2), (35, "moss", 3), (36, "moss", 3), (37, "moss", 2), (39, "moss", 2), (40, "moss", 1)]),
    ]
    for my, cells in ne_mtn_rows:
        for mx, mr, mi in cells:
            cv.px(mx, my, c(mr, mi))
    cv.px_if_empty(36, 3, c("stone", 0))
    cv.px_if_empty(39, 3, c("stone", 0))

    # --- 6. Miniature Walled Stronghold & Pass Gatehouse Models ---
    # Eastern Murim Alliance Walled Citadel (x=42..48, y=7..11)
    # Tiled pavilion gatehouse roof (kawara blue-grey tiles) + stone courtyard walls
    cv.hline(43, 47, 7, c("kawara", 5))
    cv.hline(42, 48, 8, c("kawara", 3))
    cv.px(42, 8, c("kawara", 5))
    cv.fill_rect(43, 9, 47, 11, c("stone", 4))
    cv.vline(47, 9, 11, c("stone", 2))
    cv.px(45, 10, c("kuro", 0))  # arched citadel gate portal
    cv.px(45, 11, c("kuro", 0))

    # Western Mountain Pass Watchtower (x=21..24, y=8..10)
    cv.hline(21, 23, 8, c("rooftile", 3))
    cv.fill_rect(21, 9, 23, 10, c("stone", 4))
    cv.px(22, 10, c("kuro", 0))

    # --- 7. Red vs Blue Faction Command Flags (깃발 말, 4 crisp markers) ---
    # Helper: brass stand disk at (fx, fy), white pole 4px tall, fluttering 3x2 pennant
    flags = [
        # (pole_x, base_y, color_ramp, dir_dx)
        (29, 10, "blue", 1),   # Righteous Alliance vanguard flag North of river
        (40, 17, "blue", 1),   # Righteous Alliance flank flag on SE sandy bank
        (15, 15, "red", 1),    # Unorthodox/Demon assault flag in SW valley
        (32, 16, "red", -1),   # Unorthodox/Demon river-crossing spearhead
    ]
    for fx, fby, framp, fdir in flags:
        cv.px(fx - 1, fby, c("brass", 3))
        cv.px(fx, fby, c("brass", 5))
        cv.px(fx + 1, fby, c("brass", 2))
        for py in range(fby - 4, fby):
            cv.px(fx, py, c("white", 6))
        # Pennant cloth (2 rows)
        cv.px(fx + fdir, fby - 4, c(framp, 4))
        cv.px(fx + 2 * fdir, fby - 4, c(framp, 5))
        cv.px(fx + fdir, fby - 3, c(framp, 3))
        cv.px(fx + 2 * fdir, fby - 3, c(framp, 2))

    # --- 8. Right-Side Command Ledge: Rolled War Scroll & Golden Tiger-Tally (x=52..59) ---
    # Dark lacquered tray bed on right rim (x=52..59, y=5..18)
    cv.fill_rect(52, 5, 59, 18, c("darkwood", 1))
    cv.hline(52, 59, 5, c("darkwood", 0))

    # (A) Rolled Parchment Military Scroll (두루마리 군략도, x=53..58, y=6..10)
    cv.px(52, 7, c("teal", 4))  # jade scroll roller knob left
    cv.px(59, 7, c("teal", 3))  # jade scroll roller knob right
    cv.hline(53, 58, 6, c("cream", 6))
    cv.hline(53, 58, 7, c("cream", 5))
    cv.hline(53, 58, 8, c("cream", 3))
    cv.hline(53, 58, 9, c("darkwood", 0))
    # Crimson silk tie ribbon around center of scroll
    cv.vline(55, 6, 8, c("red", 4))
    cv.px(56, 8, c("red", 3))

    # (B) Golden Tiger-Tally Command Token (호부 영패, x=53..58, y=12..17)
    cv.fill_rect(53, 12, 57, 16, c("brass", 4))
    cv.stroke_rect(53, 12, 57, 16, c("brass", 1))
    cv.px(54, 12, c("brass", 5))
    cv.px(54, 13, c("brass", 5))
    cv.px(55, 14, c("red", 3))    # inlaid cinnabar seal glyph
    cv.px(56, 14, c("orange", 4))
    # Crimson silk cord tassel trailing from tiger-tally
    cv.px(58, 15, c("red", 4))
    cv.px(58, 16, c("red", 3))
    cv.px(57, 17, c("red", 2))

    # --- 9. Heavy Carved Rosewood Front Apron, Medallion & Pillar Legs (y=21..29) ---
    # Recessed apron waist with carved lattice panels (y=21..25)
    for y in range(21, 26):
        for x in range(3, 61):
            if x in (3, 60):
                cv.px(x, y, c("darkwood", 0))
            elif 4 <= x <= 7 or 56 <= x <= 59:
                # Corner pillar leg upper blocks
                cv.px(x, y, c("wood", 4 if x in (4, 56) else 2))
            elif y == 21:
                cv.px(x, y, c("wood", 3))
            elif y == 25:
                cv.px(x, y, c("darkwood", 0))
            else:
                # Carved sunken fretwork panels along front apron
                in_panel = ((10 <= x <= 17) or (20 <= x <= 27) or (36 <= x <= 43) or (46 <= x <= 53)) and y in (22, 23)
                if in_panel:
                    cv.px(x, y, c("darkwood", 1) if (x + y) % 2 == 0 else c("wood", 1))
                else:
                    cv.px(x, y, c("wood", 2))

    # Central Gilt-Brass Murim Alliance Medallion Plaque on Front Apron (x=29..34, y=21..25)
    cv.fill_rect(29, 21, 34, 24, c("brass", 3))
    cv.stroke_rect(29, 21, 34, 24, c("brass", 1))
    cv.px(30, 22, c("brass", 5))
    cv.px(31, 22, c("brass", 5))
    cv.px(32, 23, c("brass", 4))

    # Thick Corner Rosewood Legs + Brass Foot Caps + Cross Stretcher (y=26..29)
    # Horizontal lower stretcher rail in shadowed depth (y=26..27)
    cv.hline(8, 55, 26, c("darkwood", 2))
    cv.hline(8, 55, 27, c("darkwood", 0))
    for lx0 in (3, 56):
        for y in range(26, 28):
            cv.px(lx0, y, c("darkwood", 0))
            cv.px(lx0 + 1, y, c("wood", 4))
            cv.px(lx0 + 2, y, c("wood", 2))
            cv.px(lx0 + 3, y, c("wood", 1))
            cv.px(lx0 + 4, y, c("darkwood", 0))
        # Gleaming brass foot ferrules (y=28..29)
        cv.px(lx0, 28, c("brass", 0))
        cv.px(lx0 + 1, 28, c("brass", 5))
        cv.px(lx0 + 2, 28, c("brass", 4))
        cv.px(lx0 + 3, 28, c("brass", 2))
        cv.px(lx0 + 4, 28, c("brass", 0))
        cv.hline(lx0 + 1, lx0 + 3, 29, c("brass", 0))

    return cv


# ---------------------------------------------------------------------------
# Sprite 5: mu-w12-in-incense-brazier-tall.png (2x3 = 32x48px)
# 대전 학 모양 청동 장신 향로 — Grand Sect-Hall Standing Bronze Crane Censer
# ---------------------------------------------------------------------------


def build_incense_brazier_tall(pb: PaletteBank) -> PixelCanvas:
    """
    32x48 3/4 grand sect-hall standing gilt-bronze crane incense burner (선학향로):
      - Stepped octagonal carved stone & verdigris-patinated bronze lotus pedestal (y=37..45)
      - Sacred bronze tortoise (귀부, y=32..37) crouching on the lotus base
      - Slender intertwined bronze cloud-scroll & crane-leg pillar stem (y=24..32)
      - Sculpted crowned crane (단정학, y=8..25):
          * Graceful S-curved white neck & breast (white/coolwhite) + black throat band
          * Vivid vermilion-red crown (단정, red[3..5]) & long golden beak
          * Layered gilt-bronze wing coverts + black primary tail feathers
          * Ornate 3/4 open gilt-bronze lotus incense bowl on back + beak lotus pendant
      - Delicate rising pale-cyan / cream sandalwood smoke wisps (y=1..13, binary alpha!)
    """
    cv = PixelCanvas(32, 48)
    c = pb.c

    # --- 1. Ground Contact Shadow under Octagonal Pedestal ---
    cv.drop_shadow_rect(6, 44, 27, 46, c("kuro", 0), cut_corners=True)
    cv.hline(9, 25, 47, c("kuro", 0))

    # --- 2. Stepped Carved Stone & Patinated Bronze Lotus Pedestal (y=37..45) ---
    # Bottom Carved Dark-Stone Plinth (x=5..26, y=42..45) with 3/4 bevel top
    cv.hline(7, 24, 41, c("stone", 0))
    cv.hline(6, 25, 42, c("stone", 4))
    cv.px(5, 42, c("stone", 0))
    cv.px(26, 42, c("stone", 0))
    for x in range(5, 27):
        if x in (5, 26):
            cv.px(x, 43, c("stone", 0))
            cv.px(x, 44, c("stone", 0))
        else:
            cv.px(x, 43, c("stone", 3 if x < 17 else 2))
            # Carved stone arch niches along front plinth riser
            niche = x in (9, 10, 15, 16, 21, 22)
            cv.px(x, 44, c("stone", 1) if niche else c("stone", 2))
    cv.hline(6, 25, 45, c("stone", 0))

    # Inverted Gilt-Bronze & Verdigris Lotus Pedestal (x=7..24, y=37..41)
    # 3/4 elliptical lotus petal collar in antique brass + aged teal/moss patina
    cv.hline(9, 22, 37, c("brass", 0))
    cv.hline(8, 23, 38, c("midori", 3))
    cv.px(7, 38, c("brass", 0))
    cv.px(24, 38, c("brass", 0))
    for x in range(8, 24):
        # Sculpted lotus petals alternating gilt-gold crowns & verdigris recesses
        petal_peak = (x - 8) % 3 == 1
        cv.px(x, 38, c("brass", 4) if petal_peak else c("teal", 2))
        cv.px(x, 39, c("brass", 5 if x < 16 else 3) if petal_peak else c("moss", 2))
        cv.px(x, 40, c("brass", 2) if petal_peak else c("midori", 1))
    cv.px(7, 39, c("brass", 0))
    cv.px(24, 39, c("brass", 0))
    cv.px(7, 40, c("brass", 0))
    cv.px(24, 40, c("brass", 0))
    cv.hline(8, 23, 41, c("brass", 1))

    # --- 3. Sacred Bronze Tortoise (귀부, x=8..22, y=32..37) ---
    # Domed hexagonal bronze carapace resting on the lotus throne
    cv.hline(12, 20, 32, c("brass", 0))
    cv.hline(11, 21, 33, c("brass", 4))
    cv.px(10, 33, c("brass", 0))
    cv.px(22, 33, c("brass", 0))
    for y in (34, 35):
        cv.px(10, y, c("brass", 0))
        cv.px(22, y, c("brass", 0))
        for x in range(11, 22):
            hex_pat = (x + y) % 3 == 0
            if hex_pat:
                cv.px(x, y, c("midori", 3 if x < 17 else 2))
            else:
                cv.px(x, y, c("brass", 3 if x < 17 else 2))
    # Tortoise raised head gazing forward-left (x=8..10, y=33..35)
    cv.px(8, 33, c("brass", 4))
    cv.px(9, 33, c("brass", 5))
    cv.px(8, 34, c("brass", 2))
    cv.px(9, 34, c("kuro", 0))  # tortoise eye
    cv.px(10, 34, c("brass", 3))
    cv.px(8, 35, c("brass", 0))
    cv.px(9, 35, c("brass", 0))
    # Tortoise clawed bronze feet gripping pedestal (y=36..37)
    for fx in (11, 12, 19, 20):
        cv.px(fx, 36, c("brass", 3))
        cv.px(fx, 37, c("brass", 1))
    cv.hline(13, 18, 36, c("brass", 1))

    # --- 4. Slender Bronze Cloud-Scroll & Crane-Leg Stem (x=12..19, y=24..32) ---
    for y in range(24, 33):
        # Twin slender bronze crane legs flanking central verdigris cloud-scroll spine
        cv.px(13, y, c("brass", 0))
        cv.px(14, y, c("brass", 4 if y % 3 != 0 else 5))
        cv.px(15, y, c("midori", 3 if y % 2 == 0 else 2))
        cv.px(16, y, c("brass", 3))
        cv.px(17, y, c("brass", 1))
        cv.px(18, y, c("brass", 0))
    # Sculpted auspicious bronze cloud curls (운문) at y=27..29
    cv.px(12, 27, c("teal", 3))
    cv.px(12, 28, c("brass", 4))
    cv.px(11, 28, c("brass", 2))
    cv.px(12, 29, c("brass", 0))
    cv.px(19, 26, c("teal", 3))
    cv.px(19, 27, c("brass", 3))
    cv.px(20, 27, c("brass", 1))
    cv.px(19, 28, c("brass", 0))

    # --- 5. Sculpted Crowned Crane Body & Wings (단정학, x=7..26, y=8..25) ---
    # Plump 3/4 Avian Breast & Lower Belly (x=9..23, y=19..24)
    body_rows: Dict[int, Tuple[int, int]] = {
        19: (9, 23),
        20: (8, 24),
        21: (8, 25),
        22: (9, 25),
        23: (10, 23),
        24: (12, 19),
    }
    for y, (bx0, bx1) in body_rows.items():
        for x in range(bx0, bx1 + 1):
            if x == bx0 or (y == 24 and x in (bx0, bx1)):
                cv.px(x, y, c("coolwhite", 0))
            elif x >= 22:
                # Classic Manchurian crane black primary tail/wing tips (kuro[0..2])
                cv.px(x, y, c("kuro", 2 if y <= 21 else 0))
            elif 14 <= x <= 21 and y <= 22:
                # Layered gilt-bronze sculpted wing feathers clasping the censer
                feather = (x + y) % 2 == 0
                cv.px(x, y, c("brass", 4 if feather else 2))
            else:
                # Luminous porcelain-white crane breast plumage + soft slate-silver contour
                if y == 23 or (y == 19 and x <= 12):
                    cv.px(x, y, c("coolwhite", 2))
                else:
                    sunlit = x <= 12 and y <= 21
                    cv.px(x, y, c("white", 6 if sunlit else 4))
    cv.hline(12, 19, 24, c("coolwhite", 0))

    # Upcurved Gilt-Bronze & Black Tail Plumes on Right (x=23..26, y=18..21)
    cv.px(24, 19, c("brass", 4))
    cv.px(25, 18, c("brass", 5))
    cv.px(26, 18, c("brass", 2))
    cv.px(25, 19, c("kuro", 2))
    cv.px(26, 19, c("kuro", 0))
    cv.px(25, 20, c("kuro", 1))
    cv.px(26, 20, c("kuro", 0))

    # Graceful S-Curved Crane Neck Rising on Left (x=7..12, y=10..19)
    neck_pts = [
        # (y, left_white_x, right_stripe_x)
        (18, 8, 11),
        (17, 7, 10),
        (16, 7, 10),
        (15, 7, 9),
        (14, 7, 9),
        (13, 8, 10),
        (12, 8, 10),
        (11, 9, 11),
        (10, 9, 11),
    ]
    for ny, lx, rx in neck_pts:
        cv.px(lx - 1, ny, c("coolwhite", 0))
        cv.px(lx, ny, c("white", 6))
        for mx in range(lx + 1, rx):
            cv.px(mx, ny, c("white", 5))
        # Classic black throat/nape stripe of the red-crowned crane
        cv.px(rx, ny, c("kuro", 1))

    # Sculpted Crowned Crane Head, Vermilion Red Crown & Golden Beak (y=6..10)
    # Soft red[0] & coolwhite[0] crown contour so crane head pops on both light & dark floors
    cv.hline(10, 11, 6, c("red", 0))
    cv.px(9, 7, c("red", 0))
    cv.px(10, 7, c("red", 4))
    cv.px(11, 7, c("red", 5))
    cv.px(12, 7, c("coolwhite", 0))
    cv.px(8, 8, c("red", 0))
    cv.px(9, 8, c("red", 3))
    cv.px(10, 8, c("red", 4))
    cv.px(11, 8, c("white", 6))
    cv.px(12, 8, c("white", 5))
    cv.px(13, 8, c("coolwhite", 0))
    # Crane cheek, crisp dark eye, and long golden beak reaching right (x=9..17, y=9)
    cv.px(8, 9, c("coolwhite", 0))
    cv.px(9, 9, c("white", 6))
    cv.px(10, 9, c("kuro", 0))      # crane eye
    cv.px(11, 9, c("white", 5))
    cv.px(12, 9, c("coolwhite", 3))
    # Long slender gilt-bronze beak holding lotus censer stem (x=13..17, y=8..10)
    cv.hline(14, 17, 8, c("brass", 0))
    cv.hline(13, 17, 9, c("brass", 5))
    cv.hline(13, 16, 10, c("brass", 1))
    # Hanging golden lotus-pearl pendant suspended from beak tip above main censer
    cv.px(17, 10, c("brass", 4))
    cv.px(17, 11, c("brass", 3))
    cv.px(16, 12, c("brass", 4))
    cv.px(17, 12, c("red", 4))      # glowing ruby/ember pearl bead
    cv.px(18, 12, c("brass", 3))

    # --- 6. Ornate 3/4 Open Gilt-Bronze Lotus Incense Bowl on Crane's Back (y=13..19) ---
    # Top brass contour along back rim + 3/4 Elliptical Ash/Ember Bed (x=13..23, y=13..16)
    cv.hline(14, 18, 13, c("brass", 1))
    cv.hline(21, 22, 13, c("brass", 1))
    cv.hline(14, 22, 14, c("brass", 4))
    cv.px(13, 14, c("brass", 0))
    cv.px(23, 14, c("brass", 0))
    cv.px(13, 15, c("brass", 5))
    cv.px(23, 15, c("brass", 2))
    # White sandalwood ash bed + glowing red-orange incense core inside 3/4 rim!
    cv.hline(14, 22, 15, c("cream", 5))
    cv.px(17, 15, c("orange", 4))
    cv.px(18, 15, c("red", 4))
    cv.px(19, 15, c("yellow", 5))
    # Front Lotus Petal Rim & Bowl Belly (y=16..18)
    for x in range(13, 24):
        if x in (13, 23):
            cv.px(x, 16, c("brass", 0))
        else:
            petal = (x - 14) % 2 == 0
            cv.px(x, 16, c("brass", 5 if petal else 3))
            cv.px(x, 17, c("brass", 3 if petal else 1))
    cv.hline(14, 22, 18, c("teal", 2))  # verdigris bronze lotus calyx base
    cv.hline(15, 21, 19, c("brass", 0))

    # --- 7. Delicate Rising Pale-Cyan & Cream Sandalwood Smoke Wisps (y=1..13) ---
    # Strictly binary alpha (255), graceful S-curve tapering into aromatic motes
    smoke_pixels = [
        # Dense warm-cream smoke rising directly from glowing incense core (y=11..13)
        (19, 13, "cream", 6),
        (20, 13, "cream", 5),
        (19, 12, "cream", 5),
        (20, 12, "coolwhite", 5),
        (20, 11, "coolwhite", 5),
        (21, 11, "glass", 6),
        # Graceful right-curving pale-cyan ribbon (y=7..10)
        (21, 10, "coolwhite", 5),
        (22, 10, "glass", 6),
        (22, 9, "glass", 6),
        (23, 9, "coolwhite", 4),
        (22, 8, "coolwhite", 5),
        (21, 8, "glass", 5),
        (20, 7, "glass", 6),
        (21, 7, "coolwhite", 4),
        # Upper left-curving ethereal wisp & detached fragrant motes (y=1..6)
        (19, 6, "coolwhite", 5),
        (18, 5, "glass", 6),
        (19, 5, "coolwhite", 4),
        (18, 4, "glass", 5),
        (19, 3, "coolwhite", 5),
        (21, 2, "glass", 6),
        (20, 1, "coolwhite", 4),
    ]
    for sx, sy, sramp, sidx in smoke_pixels:
        cv.px(sx, sy, c(sramp, sidx))

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestrator & Strict Programmatic Verification
# ---------------------------------------------------------------------------


SPRITE_BUILDERS = [
    ("mu-w12-in-demon-throne.png", (64, 64), build_demon_throne),
    ("mu-w12-in-tea-ceremony-mat.png", (48, 32), build_tea_ceremony_mat),
    ("mu-w12-in-prison-bamboo-cage.png", (48, 48), build_prison_bamboo_cage),
    ("mu-w12-in-map-strategy-table.png", (64, 32), build_map_strategy_table),
    ("mu-w12-in-incense-brazier-tall.png", (32, 48), build_incense_brazier_tall),
]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate 5 Gold Standard murim-wuxia Wuxia Interiors C sprites (Worker G33)."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output staging directory for 1x PNGs.",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked murim-wuxia.json palette.",
    )
    args = parser.parse_args()

    pb = PaletteBank(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)

    print(f"[G33] Generating 5 Gold Standard sprites -> {args.out}")
    total_pv = 0
    total_av = 0
    total_blk = 0

    for filename, expected_dim, builder_fn in SPRITE_BUILDERS:
        cv = builder_fn(pb)
        if (cv.w, cv.h) != expected_dim:
            raise RuntimeError(
                f"Dimension mismatch for {filename}: got {(cv.w, cv.h)}, expected {expected_dim}"
            )
        pv, av, blk, opaque = cv.verify_strict(pb)
        total_pv += pv
        total_av += av
        total_blk += blk

        out_path = args.out / filename
        cv.to_image().save(out_path, format="PNG")
        cov = (opaque / float(cv.w * cv.h)) * 100.0
        print(
            f"  - {filename:<34s} {cv.w:2d}x{cv.h:2d}  "
            f"opaque={opaque:4d} ({cov:5.1f}%)  pv={pv}  av={av}  blk={blk}"
        )

    if total_pv != 0 or total_av != 0 or total_blk != 0:
        raise SystemExit(
            f"[G33] FAIL: pv={total_pv}, av={total_av}, pure_black={total_blk}"
        )
    print("[G33] ALL 5 SPRITES PASSED INTERNAL STRICT CHECK (pv=0, av=0, blk=0).")


if __name__ == "__main__":
    main()
