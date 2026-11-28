#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 5 — Korean Drugstore (Olive/Daiso) & Academy (Hagwon) Venues.

Pure 1-pass procedural pixel-art generator locked strictly to `fable-city.json`.
Generates 6 1x RGBA sprites into `tiledata/modern-city/ogv2-wave2-venues/pieces/`:
  1. kr2-olive-island.png        (48x32, 3x2 floor)
  2. kr2-daiso-peg-rack.png      (48x32, 3x2 wall)
  3. kr2-self-checkout-duo.png   (32x32, 2x2 floor)
  4. kr2-hagwon-podium-board.png (64x32, 4x2 wall)
  5. kr2-art-easel-bust.png      (48x48, 3x3 floor)
  6. kr2-piano-booth.png         (32x48, 2x3 floor)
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave2-venues" / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Strict lookup over `fable-city.json` ramps with binary alpha 255."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for h in hex_list:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class Canvas:
    """Bounds-safe integer pixel canvas with crisp 3/4 drawing primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: RGBA,
        border: RGBA | None = None,
        cut: int = 2,
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx, rx = x0 + inset, x1 - inset
            for x in range(lx, rx + 1):
                if border is not None and (
                    y == y0 or y == y1 or x == lx or x == rx
                ):
                    self.px(x, y, border)
                else:
                    self.px(x, y, fill)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [col for row in self.buf for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. kr2-olive-island.png (48x32, 3x2 floor)
#    K-Beauty Cosmetics & Fragrance Tester Island (올리브영 색조·향수 테스트 매대)
# ---------------------------------------------------------------------------
def build_olive_island(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # Grounded chamfered contact shadow + recessed backlit plinth (y=27..30)
    cv.chamfer_rect(4, 28, 43, 30, p.c("pavement", 0), cut=2)
    cv.hline(6, 41, 29, p.c("steel", 0))
    # Warm-mint/champagne under-cabinet LED glow strip along recessed toe-kick
    cv.hline(6, 41, 28, p.c("teal", 4))
    for x in range(8, 40, 2):
        cv.px(x, 28, p.c("white", 6))
        cv.px(x + 1, 28, p.c("teal", 5))
    cv.px(5, 28, p.c("teal", 2))
    cv.px(42, 28, p.c("teal", 2))

    # Front vertical body of chamfered white-and-mint island (x=2..45, y=19..27)
    cv.chamfer_rect(2, 18, 45, 27, p.c("coolwhite", 4), border=p.c("coolwhite", 0), cut=2)
    # Chamfered side facets (left sunlit, right shaded)
    cv.vline(3, 19, 26, p.c("white", 5))
    cv.vline(4, 19, 26, p.c("coolwhite", 5))
    cv.vline(43, 19, 26, p.c("coolwhite", 2))
    cv.vline(44, 19, 26, p.c("coolwhite", 1))

    # Signature Olive Young mint-and-lime wrap trim under the counter lip (y=19..20)
    cv.hline(3, 44, 19, p.c("foliage", 5))
    cv.hline(3, 44, 20, p.c("teal", 4))
    cv.px(3, 19, p.c("foliage", 6))
    cv.px(4, 19, p.c("foliage", 6))
    cv.px(43, 20, p.c("teal", 2))
    cv.px(44, 20, p.c("teal", 2))

    # 3 front backlit cosmetic stock drawers (y=21..26)
    drawer_spans = [(5, 16), (18, 29), (31, 42)]
    for dx0, dx1 in drawer_spans:
        cv.box(dx0, 21, dx1, 26, p.c("coolwhite", 2), p.c("coolwhite", 5))
        cv.hline(dx0 + 1, dx1 - 1, 22, p.c("white", 6))
        cv.hline(dx0 + 1, dx1 - 1, 25, p.c("coolwhite", 3))
        # Sleek brushed-silver handle + category color dot
        mid = (dx0 + dx1) // 2
        cv.hline(mid - 2, mid + 2, 23, p.c("steel", 3))
        cv.hline(mid - 2, mid + 2, 24, p.c("steel", 5))

    # Broad 3/4 chamfered top counter deck (x=2..45, y=9..18 -> 10px deep 3/4 top!)
    cv.chamfer_rect(2, 9, 45, 18, p.c("white", 5), border=p.c("coolwhite", 1), cut=3)
    cv.chamfer_rect(3, 10, 44, 17, p.c("white", 6), border=None, cut=2)
    # Mint inner rim inlay on top plane
    cv.hline(5, 42, 10, p.c("teal", 5))
    cv.hline(4, 43, 18, p.c("coolwhite", 3))
    cv.hline(5, 42, 17, p.c("white", 6))

    # Central raised illuminated mirror spine (x=7..40, y=5..12)
    cv.box(7, 5, 40, 12, p.c("coolwhite", 1), p.c("coolwhite", 5))
    cv.hline(8, 39, 5, p.c("white", 6))  # 3/4 top thickness of mirror spine
    cv.hline(8, 39, 6, p.c("yellow", 5))  # Warm-white vanity LED strip
    # 3 Illuminated vanity mirror bays
    mirror_bays = [(9, 17), (19, 28), (30, 38)]
    for mx0, mx1 in mirror_bays:
        cv.box(mx0, 7, mx1, 11, p.c("coolwhite", 3), p.c("glass", 5))
        cv.hline(mx0 + 1, mx1 - 1, 8, p.c("glass", 6))
        cv.hline(mx0 + 1, mx1 - 1, 10, p.c("glass", 4))
        # Crisp diagonal mirror reflection streak
        cv.px(mx0 + 2, 8, p.c("white", 6))
        cv.px(mx0 + 3, 9, p.c("white", 6))
        cv.px(mx0 + 4, 10, p.c("glass", 6))

    # Mint accent wings flanking topper + Coral "BEST" promo topper (y=1..6)
    cv.rect(9, 4, 15, 5, p.c("foliage", 5))
    cv.hline(9, 15, 3, p.c("foliage", 3))
    cv.rect(32, 4, 38, 5, p.c("foliage", 5))
    cv.hline(32, 38, 3, p.c("foliage", 3))

    # Coral "BEST" badge (x=16..31, y=1..6)
    cv.chamfer_rect(16, 1, 31, 6, p.c("pink", 3), border=p.c("pink", 1), cut=1)
    cv.hline(17, 30, 2, p.c("pink", 4))
    # Tiny crisp pixel "BEST" glyph cue (4 micro letter columns at y=3..5)
    for lx in (18, 21, 24, 27):
        cv.vline(lx, 3, 5, p.c("white", 6))
        cv.px(lx + 1, 3, p.c("white", 6))
        cv.px(lx + 1, 5, p.c("yellow", 5))
    cv.px(29, 3, p.c("yellow", 5))  # Sparkle dot

    # --- LEFT ZONE (x=5..16, y=12..17): Tiered Lip Tints & Lipstick Testers ---
    cv.box(5, 12, 16, 17, p.c("glass", 4), p.c("coolwhite", 5))
    cv.hline(6, 15, 12, p.c("white", 6))
    tint_cols = [
        p.c("red", 3),
        p.c("pink", 3),
        p.c("red", 4),
        p.c("orange", 4),
        p.c("pink", 4),
    ]
    for i, tc in enumerate(tint_cols):
        tx = 6 + i * 2
        cv.px(tx, 12, p.c("white", 6))  # Applicator cap
        cv.px(tx, 13, tc)
        cv.px(tx, 14, tc)
        cv.px(tx, 15, p.c("pink", 2) if i % 2 == 0 else p.c("red", 2))
        cv.px(tx, 16, tc)
    # Tiny cotton-swab & blotter cup on front-left corner
    cv.rect(15, 14, 16, 16, p.c("white", 6))
    cv.px(15, 13, p.c("cream", 5))

    # --- CENTER ZONE (x=18..29, y=12..17): Cushion Compacts & 4-Pan Eyeshadow ---
    # Open pink cushion compact (x=18..21, y=13..16)
    cv.rect(18, 12, 20, 13, p.c("glass", 6))   # Raised round mirror lid
    cv.px(19, 12, p.c("white", 6))
    cv.rect(18, 14, 20, 16, p.c("pink", 4))    # Cushion base
    cv.px(19, 15, p.c("cream", 5))             # Foundation sponge center

    # Open ivory cushion compact (x=22..24, y=13..16)
    cv.rect(22, 12, 24, 13, p.c("glass", 5))
    cv.px(23, 12, p.c("white", 6))
    cv.rect(22, 14, 24, 16, p.c("cream", 6))
    cv.px(23, 15, p.c("kinari", 3))

    # Coral/brown 4-pan eyeshadow palette (x=26..29, y=13..16)
    cv.box(25, 13, 29, 16, p.c("pink", 2), p.c("coolwhite", 5))
    cv.px(26, 14, p.c("pink", 4))
    cv.px(28, 14, p.c("orange", 4))
    cv.px(26, 15, p.c("kinari", 4))
    cv.px(28, 15, p.c("cha", 5))

    # --- RIGHT ZONE (x=31..42, y=11..17): Crystal Perfume Tester Flacons ---
    cv.box(31, 13, 42, 17, p.c("glass", 4), p.c("coolwhite", 5))
    # Bottle 1: Aqua/mint eau fraîche (x=32..34)
    cv.px(33, 11, p.c("yellow", 5))            # Gold atomizer cap
    cv.rect(32, 12, 34, 15, p.c("teal", 5))
    cv.px(32, 13, p.c("white", 6))
    cv.px(34, 15, p.c("teal", 3))
    # Bottle 2: Amber gold parfum (x=36..38)
    cv.px(37, 11, p.c("steel", 6))             # Silver atomizer cap
    cv.rect(36, 12, 38, 15, p.c("yellow", 4))
    cv.px(36, 12, p.c("yellow", 5))
    cv.px(37, 13, p.c("white", 6))
    # Bottle 3: Rose blossom mist + scent blotter fan (x=39..41)
    cv.px(40, 11, p.c("yellow", 5))
    cv.rect(39, 12, 41, 15, p.c("pink", 4))
    cv.px(39, 13, p.c("white", 6))
    # White scent-testing paper strips on corner (x=42, y=14..16)
    cv.vline(42, 13, 15, p.c("white", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. kr2-daiso-peg-rack.png (48x32, 3x2 wall)
#    Daiso-Style Variety Pegboard & Basket Gondola (다이소 균일가 다단 진열대)
# ---------------------------------------------------------------------------
def build_daiso_peg_rack(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # Floor contact shadow & heavy steel gondola base feet (y=28..30)
    cv.rect(2, 29, 45, 30, p.c("pavement", 0))
    cv.rect(3, 27, 44, 29, p.c("steel", 1))
    cv.hline(3, 44, 28, p.c("red", 3))  # Signature Daiso red bottom kick-bumper
    for fx in (4, 16, 31, 43):
        cv.rect(fx, 28, fx + 1, 30, p.c("steel", 0))

    # Gondola back-frame & 3/4 canopy top plane (x=3..44, y=2..8)
    # Top 3/4 canopy depth (y=2..4)
    cv.chamfer_rect(3, 2, 44, 7, p.c("red", 3), border=p.c("red", 0), cut=1)
    cv.hline(4, 43, 3, p.c("red", 5))   # Sunlit 3/4 top deck of canopy
    cv.hline(4, 43, 4, p.c("red", 4))
    # White promo stripe bands on left & right wings of header (y=5..6)
    cv.rect(5, 5, 14, 6, p.c("white", 6))
    cv.hline(6, 13, 5, p.c("red", 3))
    cv.rect(33, 5, 42, 6, p.c("white", 6))
    cv.hline(34, 41, 5, p.c("red", 3))

    # Central stepped "1000 균일가" red-and-white promo badge (x=15..32, y=1..7)
    cv.chamfer_rect(15, 1, 32, 7, p.c("red", 2), border=p.c("red", 0), cut=1)
    cv.rect(16, 2, 31, 6, p.c("white", 6))
    cv.hline(16, 31, 2, p.c("red", 4))
    # Crisp red "1000" numeral strokes (x=18..27, y=3..5) + yellow star accent
    cv.vline(18, 3, 5, p.c("red", 3))              # '1'
    cv.box(20, 3, 22, 5, p.c("red", 3), p.c("white", 6))  # '0'
    cv.box(24, 3, 26, 5, p.c("red", 3), p.c("white", 6))  # '0'
    cv.box(28, 3, 30, 5, p.c("yellow", 4), p.c("yellow", 5))  # Gold coin badge

    # Upper 3-Bay Perforated Pegboard Wall (x=3..44, y=8..19)
    cv.box(3, 8, 44, 19, p.c("steel", 1), p.c("coolwhite", 5))
    # Shadow just under header lip
    cv.hline(4, 43, 8, p.c("coolwhite", 2))
    # Perforated pegboard pinholes across all 3 bays
    for py in range(9, 19, 2):
        for px_x in range(5, 43, 2):
            cv.px(px_x, py, p.c("coolwhite", 3))
    # Vertical steel gondola uprights dividing 3 bays (x=3, 16, 31, 44)
    for ux in (3, 16, 31, 44):
        cv.vline(ux, 7, 27, p.c("steel", 2))
        if ux not in (3, 44):
            cv.vline(ux + 1, 8, 27, p.c("steel", 4))

    # --- BAY 1 (x=5..15, y=9..18): Hanging Pastel Kitchen Utensils ---
    # Mint silicone spatula (x=5..6)
    cv.px(6, 9, p.c("steel", 3))
    cv.vline(6, 10, 13, p.c("white", 6))
    cv.rect(5, 14, 6, 17, p.c("teal", 4))
    cv.px(5, 14, p.c("teal", 5))
    # Coral soup ladle (x=8..9)
    cv.px(9, 9, p.c("steel", 3))
    cv.vline(9, 10, 14, p.c("pink", 4))
    cv.rect(8, 15, 9, 17, p.c("pink", 3))
    cv.px(8, 15, p.c("pink", 5))
    # Lemon whisk / tongs (x=11..12)
    cv.px(11, 9, p.c("steel", 3))
    cv.vline(11, 10, 13, p.c("yellow", 4))
    cv.rect(11, 14, 12, 17, p.c("steel", 5))
    cv.px(11, 15, p.c("white", 6))
    # Pastel pink silicone brush / mini pan (x=13..15)
    cv.px(14, 9, p.c("steel", 3))
    cv.vline(14, 10, 12, p.c("cream", 5))
    cv.rect(13, 13, 15, 16, p.c("orange", 4))
    cv.px(14, 14, p.c("orange", 5))

    # --- BAY 2 (x=18..30, y=9..18): Hanging Blister Stationery & Sticker Packs ---
    blisters = [
        (18, 20, p.c("blue", 4), p.c("blue", 5)),
        (21, 23, p.c("yellow", 4), p.c("yellow", 5)),
        (24, 26, p.c("pink", 3), p.c("pink", 5)),
        (27, 29, p.c("green", 4), p.c("green", 5)),
    ]
    for bx0, bx1, b_mid, b_hi in blisters:
        cv.hline(bx0, bx1, 9, p.c("white", 6))    # White hang-tab header
        cv.px((bx0 + bx1) // 2, 9, p.c("steel", 2))
        cv.rect(bx0, 10, bx1, 14, b_mid)
        cv.px(bx0, 10, b_hi)
        cv.px(bx0 + 1, 11, p.c("white", 6))
        # Second lower tier of mini tape/memo packs (y=15..18)
        cv.hline(bx0, bx1, 15, p.c("white", 6))
        cv.rect(bx0, 16, bx1, 18, b_hi)
        cv.px(bx1, 17, b_mid)

    # --- BAY 3 (x=33..43, y=9..18): Plush Sponges & Cloud Bath Puffs ---
    # Top row: 3 pastel mesh bath puffs
    puffs = [
        (33, 35, p.c("pink", 4), p.c("pink", 5)),
        (37, 39, p.c("teal", 4), p.c("teal", 5)),
        (41, 43, p.c("yellow", 4), p.c("yellow", 5)),
    ]
    for px0, px1, p_mid, p_hi in puffs:
        cv.px(px0 + 1, 9, p.c("steel", 3))
        cv.rect(px0, 10, px1, 13, p_mid)
        cv.px(px0, 10, p_hi)
        cv.px(px0 + 1, 11, p.c("white", 6))
    # Lower row: Stacked two-tone dish sponge packs (y=14..18)
    sponges = [
        (33, 36, p.c("green", 4), p.c("yellow", 5)),
        (38, 42, p.c("orange", 4), p.c("cream", 6)),
    ]
    for sx0, sx1, s_top, s_bot in sponges:
        cv.hline(sx0, sx1, 14, p.c("white", 6))
        cv.rect(sx0, 15, sx1, 16, s_top)
        cv.rect(sx0, 17, sx1, 18, s_bot)

    # --- PROJECTING 3/4 MID SHELF & LOWER WIRE BASKETS (x=2..45, y=19..28) ---
    # Gondola steps outward 1px each side (x=2..45) for true 3/4 lower shelf projection!
    cv.box(2, 19, 45, 22, p.c("steel", 1), p.c("coolwhite", 4))
    cv.hline(3, 44, 19, p.c("white", 6))
    # Colorful small organizer trays sitting on mid shelf (y=19..21)
    mid_bins = [
        (4, 9, p.c("teal", 4), p.c("teal", 5)),
        (10, 15, p.c("pink", 4), p.c("pink", 5)),
        (18, 23, p.c("yellow", 4), p.c("yellow", 5)),
        (24, 30, p.c("blue", 4), p.c("blue", 5)),
        (33, 38, p.c("orange", 4), p.c("orange", 5)),
        (39, 43, p.c("green", 4), p.c("green", 5)),
    ]
    for mx0, mx1, m_lo, m_hi in mid_bins:
        cv.rect(mx0, 19, mx1, 21, m_lo)
        cv.hline(mx0, mx1, 19, m_hi)

    # Red-and-white Daiso price-tag rail along y=22
    cv.hline(3, 44, 22, p.c("white", 6))
    for tx in (6, 12, 20, 27, 35, 41):
        cv.px(tx, 22, p.c("red", 3))
        cv.px(tx + 1, 22, p.c("yellow", 4))

    # Deep lower wire baskets brimming with household organizers (y=23..27)
    cv.box(2, 23, 45, 27, p.c("steel", 1), p.c("steel", 2))
    basket_fills = [
        (4, 15, [p.c("pink", 4), p.c("white", 6), p.c("teal", 4), p.c("yellow", 5)]),
        (18, 30, [p.c("blue", 4), p.c("cream", 6), p.c("green", 4), p.c("orange", 4)]),
        (33, 43, [p.c("yellow", 4), p.c("pink", 5), p.c("teal", 5), p.c("white", 5)]),
    ]
    for kx0, kx1, cols in basket_fills:
        for x in range(kx0, kx1 + 1):
            c_pick = cols[(x - kx0) // 3 % len(cols)]
            cv.vline(x, 23, 26, c_pick)
            # Chrome wire-mesh front bars crossing over colorful goods
            if (x - kx0) % 2 == 0:
                cv.px(x, 25, p.c("steel", 5))
                cv.px(x, 27, p.c("steel", 4))
        cv.hline(kx0, kx1, 24, p.c("steel", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. kr2-self-checkout-duo.png (32x32, 2x2 floor)
#    Retail Unmanned Self-Checkout Kiosks (셀프 바코드 결제대 2연속)
# ---------------------------------------------------------------------------
def _draw_single_self_checkout(cv: Canvas, p: PaletteBank, u0: int, is_busy: bool, unit_no: int) -> None:
    # u0..u0+12 (width 13px): main kiosk column u0..u0+8, side bagging shelf u0+8..u0+12
    # Floor contact shadow & recessed dark plinth (y=28..30)
    cv.chamfer_rect(u0, 28, u0 + 12, 30, p.c("pavement", 0), cut=1)
    cv.rect(u0 + 1, 27, u0 + 11, 29, p.c("kuro", 1))
    cv.hline(u0 + 2, u0 + 10, 29, p.c("kuro", 0))

    # Overhead status light pole rising at u0+9..u0+10 (y=1..8)
    cv.vline(u0 + 9, 4, 15, p.c("steel", 2))
    cv.vline(u0 + 10, 4, 15, p.c("steel", 4))
    # Beacon lamp housing (u0+8..u0+11, y=1..4)
    if not is_busy:
        # Left unit: AVAILABLE emerald green glow
        cv.box(u0 + 8, 1, u0 + 11, 4, p.c("green", 1), p.c("green", 4))
        cv.px(u0 + 9, 2, p.c("white", 6))
        cv.px(u0 + 10, 2, p.c("green", 5))
    else:
        # Right unit: IN-USE ruby red/coral glow
        cv.box(u0 + 8, 1, u0 + 11, 4, p.c("red", 1), p.c("red", 4))
        cv.px(u0 + 9, 2, p.c("white", 6))
        cv.px(u0 + 10, 2, p.c("orange", 5))

    # Tilted touchscreen head with 3/4 top cap (u0+1..u0+8, y=5..14)
    cv.box(u0 + 1, 5, u0 + 8, 14, p.c("kuro", 1), p.c("kuro", 2))
    cv.hline(u0 + 2, u0 + 7, 5, p.c("steel", 5))   # 3/4 top bezel plane
    cv.hline(u0 + 2, u0 + 7, 6, p.c("steel", 3))
    # Bright touchscreen UI (u0+2..u0+7, y=7..13)
    cv.rect(u0 + 2, 7, u0 + 7, 13, p.c("coolwhite", 5))
    cv.hline(u0 + 2, u0 + 7, 7, p.c("blue", 3) if not is_busy else p.c("teal", 3))
    cv.px(u0 + 3, 7, p.c("white", 6))
    # Itemized barcode scan list lines
    cv.hline(u0 + 2, u0 + 5, 9, p.c("steel", 3))
    cv.hline(u0 + 2, u0 + 4, 10, p.c("steel", 4))
    cv.hline(u0 + 2, u0 + 5, 11, p.c("steel", 3))
    # Prominent bottom-right "PAY" CTA button
    pay_col = p.c("green", 4) if not is_busy else p.c("orange", 4)
    cv.rect(u0 + 5, 12, u0 + 7, 13, pay_col)
    cv.px(u0 + 6, 12, p.c("white", 6))

    # Side NFC / Card reader & receipt printer pod (u0+9..u0+11, y=10..15)
    cv.box(u0 + 9, 10, u0 + 11, 14, p.c("kuro", 1), p.c("kuro", 3))
    cv.px(u0 + 10, 11, p.c("blue", 5))   # Glowing contactless tap pad
    cv.px(u0 + 10, 13, p.c("white", 6))  # Crisp white paper receipt tip

    # 3/4 Horizontal Barcode Scanner Bed (u0..u0+8, y=15..20 -> 6px deep top plane!)
    cv.box(u0, 15, u0 + 8, 20, p.c("steel", 1), p.c("steel", 5))
    cv.hline(u0 + 1, u0 + 7, 15, p.c("white", 6))
    # Recessed dark scanner glass + bright RED LASER BARCODE CROSSHAIR
    cv.rect(u0 + 2, 16, u0 + 6, 19, p.c("glass", 1))
    cv.hline(u0 + 2, u0 + 6, 17, p.c("red", 4))
    cv.vline(u0 + 4, 16, 19, p.c("red", 3))
    cv.px(u0 + 4, 17, p.c("orange", 5))  # Laser center hotspot
    cv.px(u0 + 2, 16, p.c("glass", 4))   # Corner glass specular

    # Side Shopping-Bag Scale Shelf (u0+8..u0+12, y=16..21)
    cv.box(u0 + 8, 16, u0 + 12, 21, p.c("steel", 1), p.c("coolwhite", 4))
    cv.hline(u0 + 9, u0 + 11, 16, p.c("steel", 5))  # Chrome bag rack rail
    if not is_busy:
        # Crisp white/mint plastic shopping bag ready on rack
        cv.rect(u0 + 9, 17, u0 + 11, 20, p.c("white", 6))
        cv.px(u0 + 10, 18, p.c("teal", 4))
        cv.px(u0 + 10, 19, p.c("foliage", 4))
    else:
        # Packed bag with pastel item peeking out
        cv.rect(u0 + 9, 17, u0 + 11, 20, p.c("cream", 5))
        cv.px(u0 + 9, 17, p.c("pink", 4))
        cv.px(u0 + 11, 17, p.c("teal", 4))

    # Front Cabinet Pedestal (u0..u0+8, y=21..27) + Side Scale Support (u0+8..u0+12, y=22..27)
    cv.box(u0, 21, u0 + 8, 27, p.c("coolwhite", 0), p.c("coolwhite", 4))
    cv.hline(u0 + 1, u0 + 7, 21, p.c("teal", 4) if unit_no == 1 else p.c("blue", 4))
    cv.vline(u0 + 1, 22, 26, p.c("white", 6))
    # Coupon / cash-recycle slot & unit badge
    cv.hline(u0 + 3, u0 + 6, 23, p.c("kuro", 1))
    cv.px(u0 + 2, 25, p.c("teal", 3))
    if unit_no == 2:
        cv.px(u0 + 3, 25, p.c("teal", 3))

    # Lower recessed support under side bag shelf
    cv.box(u0 + 8, 22, u0 + 11, 27, p.c("steel", 1), p.c("steel", 3))
    cv.vline(u0 + 9, 23, 26, p.c("steel", 4))


def build_self_checkout_duo(p: PaletteBank) -> Image.Image:
    cv = Canvas(32, 32)
    # Subtle shared rubber floor mat link across center aisle at y=29
    cv.rect(14, 29, 17, 30, p.c("pavement", 0))
    _draw_single_self_checkout(cv, p, u0=2, is_busy=False, unit_no=1)
    _draw_single_self_checkout(cv, p, u0=17, is_busy=True, unit_no=2)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. kr2-hagwon-podium-board.png (64x32, 4x2 wall)
#    Korean Cram-School Wide Chalkboard & Lecturer Podium (입시학원 대형 칠판 & 강단 교탁)
# ---------------------------------------------------------------------------
def build_hagwon_podium_board(p: PaletteBank) -> Image.Image:
    cv = Canvas(64, 32)

    # --- WIDE WOODEN RAISED PLATFORM STEP (교단, x=2..48, y=22..30) ---
    cv.rect(2, 29, 61, 30, p.c("pavement", 0))  # Continuous grounded floor shadow
    # 3/4 Top planked hardwood platform surface (x=2..47, y=22..26)
    cv.box(2, 22, 47, 26, p.c("wood", 1), p.c("floorwood", 4))
    cv.hline(3, 46, 22, p.c("floorwood", 5))
    # Subtle horizontal & vertical wood plank seams
    cv.hline(3, 46, 24, p.c("floorwood", 3))
    for px_x in range(9, 45, 8):
        cv.vline(px_x, 22, 25, p.c("wood", 3))
    # Anti-slip dark aluminum step nosing at y=26 + front wooden riser y=27..29
    cv.hline(2, 47, 26, p.c("steel", 3))
    for nx in range(4, 46, 3):
        cv.px(nx, 26, p.c("kuro", 2))
    cv.box(2, 27, 47, 29, p.c("wood", 0), p.c("wood", 2))
    cv.hline(3, 46, 27, p.c("wood", 3))

    # --- WIDE DARK-GREEN / SLATE CHALKBOARD (x=2..47, y=2..21) ---
    # Aluminum outer frame with 3/4 top molding (y=2..3)
    cv.box(2, 2, 47, 21, p.c("kuro", 1), p.c("steel", 4))
    cv.hline(3, 46, 2, p.c("steel", 6))  # Sunlit 3/4 top edge of frame
    # Two overhead chalkboard reflector lamps (x=11..16 & x=31..36, y=1..2)
    for lx0 in (11, 31):
        cv.rect(lx0, 1, lx0 + 5, 2, p.c("steel", 2))
        cv.hline(lx0 + 1, lx0 + 4, 2, p.c("yellow", 5))

    # Slate-green chalkboard surface (x=4..45, y=4..19)
    cv.rect(4, 4, 45, 19, p.c("midori", 1))
    cv.hline(4, 45, 4, p.c("midori", 0))  # Frame overhang shadow
    # Warm lamp light wash & subtle erased chalk haze
    for hx, hy in [
        (12, 5), (13, 5), (14, 5), (32, 5), (33, 5), (34, 5),
        (10, 10), (11, 11), (24, 9), (25, 10), (38, 12),
    ]:
        cv.px(hx, hy, p.c("midori", 2))

    # Panel 1 (Left, x=6..18, y=6..18): x/y Coordinate Axes + Yellow Parabola + Pink Tangent
    cv.vline(8, 6, 17, p.c("coolwhite", 4))     # y-axis
    cv.hline(6, 18, 15, p.c("coolwhite", 4))    # x-axis
    # Upward opening parabola y = a(x-13)^2 + vertex at (13, 16) -> inverted in screen y: vertex at (13, 16) rising to y=7
    parabola_pts = [
        (9, 7), (10, 10), (11, 13), (12, 15), (13, 16),
        (14, 15), (15, 13), (16, 10), (17, 7),
    ]
    for px_x, py_y in parabola_pts:
        cv.px(px_x, py_y, p.c("yellow", 5))
    # Pink secant/tangent line cutting across parabola
    cv.line(7, 16, 18, 8, p.c("pink", 4))
    cv.px(11, 13, p.c("white", 6))  # Intersection dot 1
    cv.px(16, 10, p.c("white", 6))  # Intersection dot 2
    # Tiny white "f(x)" header at top-left
    cv.px(6, 6, p.c("white", 6))
    cv.px(10, 6, p.c("white", 6))
    cv.px(11, 6, p.c("coolwhite", 5))

    # Panel 2 (Center, x=20..34, y=6..18): Integral Calculus Wave & Shaded Riemann Area
    # Integral sign ∫ at x=21, y=6..10 + white formula stroke
    cv.px(22, 6, p.c("white", 6))
    cv.vline(21, 7, 9, p.c("white", 6))
    cv.px(20, 10, p.c("white", 6))
    cv.hline(24, 29, 7, p.c("white", 6))
    cv.hline(24, 32, 9, p.c("coolwhite", 5))
    # Baseline & Riemann area bars + cyan cubic curve (y=11..17)
    cv.hline(20, 34, 17, p.c("coolwhite", 3))
    wave_heights = [15, 14, 12, 12, 13, 15, 16, 15, 13, 11, 12]
    for i, wy in enumerate(wave_heights):
        wx = 22 + i
        if 2 <= i <= 7:
            cv.vline(wx, wy + 1, 16, p.c("yellow", 3) if i % 2 == 0 else p.c("midori", 3))
        cv.px(wx, wy, p.c("glass", 6))

    # Panel 3 (Right, x=36..44, y=6..17): Highlighted Exam Key Point Box
    cv.box(36, 6, 44, 11, p.c("pink", 4), p.c("midori", 1))
    cv.px(37, 8, p.c("yellow", 5))
    cv.hline(39, 43, 8, p.c("white", 6))
    cv.hline(37, 42, 9, p.c("yellow", 4))
    # Lower step derivations
    cv.hline(36, 43, 13, p.c("white", 5))
    cv.hline(36, 41, 15, p.c("coolwhite", 4))
    cv.px(43, 15, p.c("pink", 4))

    # Projecting 3/4 Aluminum Chalk Ledge (x=2..45, y=20..21)
    cv.hline(2, 45, 20, p.c("steel", 6))
    cv.hline(2, 45, 21, p.c("steel", 3))
    # Chalk sticks (white, yellow, pink) + blue blackboard eraser
    cv.hline(9, 11, 20, p.c("white", 6))
    cv.hline(14, 15, 20, p.c("yellow", 5))
    cv.hline(17, 18, 20, p.c("pink", 4))
    cv.rect(28, 19, 31, 20, p.c("blue", 4))
    cv.hline(28, 31, 20, p.c("cream", 4))

    # --- RIGHT-SIDE LECTURER'S PODIUM (강단 교탁, x=46..61, y=6..29) ---
    # Gooseneck Microphone (x=48..51, y=6..11)
    cv.px(51, 6, p.c("kuro", 2))
    cv.px(50, 6, p.c("steel", 5))  # Mic capsule tip
    cv.px(49, 7, p.c("kuro", 2))
    cv.vline(48, 8, 11, p.c("steel", 3))

    # Digital Lecture Timer on top-right of podium (x=55..60, y=8..11)
    cv.box(55, 8, 60, 11, p.c("kuro", 0), p.c("kuro", 2))
    cv.px(56, 9, p.c("green", 5))
    cv.px(57, 9, p.c("green", 4))
    cv.px(59, 9, p.c("yellow", 5))
    cv.hline(56, 59, 10, p.c("green", 3))

    # Slanted 3/4 Walnut/Oak Podium Reading Top (x=46..61, y=10..16)
    cv.chamfer_rect(46, 10, 61, 16, p.c("cedar", 4), border=p.c("wood", 1), cut=1)
    cv.hline(47, 60, 11, p.c("cedar", 5))
    cv.hline(47, 60, 15, p.c("wood", 3))  # Book-stop lip along lower edge of slanted top
    # Open white exam workbook + red marker notes on lectern (x=49..55, y=11..14)
    cv.rect(49, 11, 51, 14, p.c("white", 6))
    cv.vline(52, 11, 14, p.c("coolwhite", 3))  # Book spine crease
    cv.rect(53, 11, 55, 14, p.c("cream", 6))
    cv.px(50, 12, p.c("red", 4))
    cv.px(54, 12, p.c("blue", 3))
    cv.px(54, 13, p.c("red", 3))
    # Takeout iced coffee / laser pointer on right corner (x=57..58, y=12..14)
    cv.rect(57, 12, 58, 14, p.c("cream", 5))
    cv.px(57, 11, p.c("white", 6))

    # Podium Vertical Body (x=47..60, y=16..27) + Wide Base Plinth (x=46..61, y=28..29)
    cv.box(47, 16, 60, 27, p.c("wood", 0), p.c("wood", 4))
    # Warm wood side cheeks (x=48..49 sunlit cedar, x=58..59 shaded wood)
    cv.vline(48, 17, 26, p.c("cedar", 5))
    cv.vline(49, 17, 26, p.c("wood", 5))
    cv.vline(58, 17, 26, p.c("wood", 3))
    cv.vline(59, 17, 26, p.c("wood", 2))
    # Recessed navy/slate academy modesty panel (x=50..57, y=17..26) + gold crest
    cv.box(50, 17, 57, 26, p.c("navy", 0), p.c("navy", 2))
    cv.hline(51, 56, 18, p.c("navy", 3))
    # Gold hagwon shield emblem (x=52..55, y=19..22)
    cv.rect(52, 19, 55, 21, p.c("yellow", 4))
    cv.px(53, 19, p.c("yellow", 5))
    cv.hline(53, 54, 22, p.c("yellow", 3))

    # Podium base plinth
    cv.box(46, 28, 61, 29, p.c("wood", 0), p.c("wood", 2))
    cv.hline(47, 60, 28, p.c("wood", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. kr2-art-easel-bust.png (48x48, 3x3 floor)
#    Art Hagwon Plaster Bust Pedestal & Dual Sketch Easels (미술학원 석고상 & 데생 이젤 세트)
# ---------------------------------------------------------------------------
def _draw_pine_easel(cv: Canvas, p: PaletteBank, x0: int, facing_right: bool) -> None:
    # x0..x0+14 (width 15px), y=11..44
    cx = x0 + 7
    # Ground contact shadows under tripod legs
    cv.rect(x0 + 1, 43, x0 + 4, 44, p.c("pavement", 0))
    cv.rect(x0 + 10, 43, x0 + 13, 44, p.c("pavement", 0))
    cv.rect(cx - 1, 41, cx + 1, 42, p.c("pavement", 1))

    # Rear support leg + central mast (darker pine behind front A-frame)
    cv.vline(cx, 11, 41, p.c("cedar", 3))
    cv.vline(cx + (1 if facing_right else -1), 29, 41, p.c("wood", 3))

    # Splayed pine front A-frame legs (y=13..43)
    cv.line(cx - 1, 13, x0 + 2, 43, p.c("cedar", 5))
    cv.line(cx - 2, 14, x0 + 1, 43, p.c("wood", 3))
    cv.line(cx + 1, 13, x0 + 12, 43, p.c("cedar", 4))
    cv.line(cx + 2, 14, x0 + 13, 43, p.c("wood", 2))
    # Horizontal lower cross-brace (y=36..37)
    cv.hline(x0 + 3, x0 + 11, 36, p.c("cedar", 4))
    cv.hline(x0 + 3, x0 + 11, 37, p.c("wood", 2))

    # Top mast clamp above drawing board (y=11..13)
    cv.rect(cx - 1, 11, cx + 1, 13, p.c("cedar", 5))
    cv.hline(cx - 2, cx + 2, 13, p.c("wood", 2))

    # Wooden 4-jeol Drawing Board + White Sketch Paper (x0+1..x0+13, y=14..28)
    cv.box(x0 + 1, 14, x0 + 13, 28, p.c("wood", 2), p.c("cedar", 4))
    # Crisp sketch paper sheet clipped to board
    cv.rect(x0 + 2, 15, x0 + 12, 27, p.c("white", 6))
    cv.vline(x0 + 12, 15, 27, p.c("coolwhite", 4))
    cv.hline(x0 + 2, x0 + 12, 27, p.c("coolwhite", 4))
    # Metal bulldog clip at top center
    cv.rect(cx - 1, 14, cx + 1, 15, p.c("steel", 5))
    cv.px(cx, 14, p.c("white", 6))

    # Charcoal portrait drawing of the classical plaster bust on the paper!
    sx = cx - (1 if facing_right else 0)
    # Shaded background tone marks around head
    cv.rect(sx - 3, 17, sx + 3, 25, p.c("white", 5))
    # Charcoal bust head & shoulder silhouette
    cv.rect(sx - 1, 17, sx + 1, 21, p.c("coolwhite", 2))
    cv.px(sx - 1 if facing_right else sx + 1, 18, p.c("white", 6))  # Lit forehead/nose plane
    cv.px(sx + (1 if facing_right else -1), 19, p.c("kuro", 3))      # Core shadow side of head
    cv.px(sx, 20, p.c("kuro", 4))                                    # Chin/jaw shadow
    cv.vline(sx, 21, 22, p.c("coolwhite", 2))                        # Neck
    cv.rect(sx - 2, 23, sx + 2, 25, p.c("coolwhite", 3))             # Classical bust shoulders
    cv.hline(sx - 2, sx + 2, 25, p.c("kuro", 4))                     # Plinth line in sketch
    # Diagonal charcoal hatching strokes
    cv.px(x0 + 3, 17, p.c("coolwhite", 3))
    cv.px(x0 + 11, 18, p.c("coolwhite", 3))

    # Projecting wooden easel shelf ledge (x0..x0+14, y=29..30) holding charcoal & eraser
    cv.hline(x0, x0 + 14, 29, p.c("cedar", 6))
    cv.hline(x0, x0 + 14, 30, p.c("wood", 3))
    cv.hline(x0 + 3, x0 + 5, 28, p.c("kuro", 2))   # Willow charcoal sticks
    cv.px(x0 + 10, 28, p.c("white", 5))             # Kneaded eraser


def build_art_easel_bust(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 48)

    # --- CENTRAL TALL FLUTED PEDESTAL PLINTH (x=18..29, y=15..30) ---
    cv.chamfer_rect(17, 29, 30, 31, p.c("pavement", 0), cut=1)  # Pedestal floor shadow
    # Stepped classical plinth base (x=18..29, y=27..29)
    cv.box(18, 27, 29, 29, p.c("coolwhite", 0), p.c("coolwhite", 3))
    cv.hline(19, 28, 27, p.c("white", 5))

    # Tall fluted column shaft (x=19..28, y=18..26)
    cv.box(19, 18, 28, 26, p.c("coolwhite", 0), p.c("coolwhite", 3))
    flute_cols = [
        p.c("white", 5),
        p.c("coolwhite", 3),
        p.c("white", 6),
        p.c("coolwhite", 2),
        p.c("white", 4),
        p.c("coolwhite", 2),
        p.c("coolwhite", 3),
        p.c("coolwhite", 1),
    ]
    for i, fc in enumerate(flute_cols):
        cv.vline(20 + i, 18, 26, fc)

    # Square 3/4 capital top of pedestal (x=18..29, y=15..17)
    cv.box(18, 15, 29, 17, p.c("coolwhite", 0), p.c("coolwhite", 4))
    cv.hline(19, 28, 15, p.c("white", 6))
    cv.hline(19, 28, 16, p.c("white", 5))

    # --- CENTRAL WHITE CLASSICAL PLASTER BUST (x=19..28, y=3..15) ---
    # Soft stone/slate silhouette contour (white[0] / coolwhite[0])
    # Sculpted classical curly hair crown (x=21..26, y=3..7)
    cv.chamfer_rect(20, 3, 27, 8, p.c("white", 5), border=p.c("coolwhite", 0), cut=1)
    cv.px(21, 4, p.c("white", 6))
    cv.px(22, 3, p.c("white", 6))
    cv.px(23, 4, p.c("white", 6))
    cv.px(25, 4, p.c("coolwhite", 3))
    cv.px(26, 5, p.c("coolwhite", 2))
    # Classical face planes: brow, nose bridge, sunlit left cheek, shaded right jaw (y=6..10)
    cv.rect(21, 6, 26, 10, p.c("white", 5))
    cv.vline(20, 6, 9, p.c("coolwhite", 1))
    cv.vline(27, 6, 9, p.c("coolwhite", 0))
    # Forehead & nose highlight
    cv.hline(21, 24, 6, p.c("white", 6))
    cv.vline(23, 6, 9, p.c("white", 6))
    # Eye socket shadow pockets (classic plaster cast brow shadow!)
    cv.px(22, 7, p.c("coolwhite", 2))
    cv.px(25, 7, p.c("coolwhite", 1))
    # Right side core shadow + reflected light
    cv.vline(25, 8, 10, p.c("coolwhite", 2))
    cv.vline(26, 7, 9, p.c("coolwhite", 3))
    # Chin & neck + round socle foot (y=10..15)
    cv.hline(22, 25, 10, p.c("white", 4))
    cv.px(22, 10, p.c("white", 6))
    cv.rect(22, 11, 25, 12, p.c("coolwhite", 3))
    cv.px(22, 11, p.c("white", 5))
    # Classical draped bust chest/shoulders (x=19..28, y=12..14)
    cv.chamfer_rect(19, 12, 28, 14, p.c("white", 5), border=p.c("coolwhite", 0), cut=1)
    cv.hline(20, 24, 12, p.c("white", 6))
    cv.hline(20, 23, 13, p.c("white", 6))
    cv.px(24, 13, p.c("coolwhite", 3))  # Drapery fold
    cv.hline(25, 27, 13, p.c("coolwhite", 2))
    # Round plaster socle disk on pedestal top (x=21..26, y=14..15)
    cv.hline(21, 26, 14, p.c("coolwhite", 3))
    cv.px(22, 14, p.c("white", 5))

    # --- TWO PINE A-FRAME WOODEN EASELS IN 3/4 SEMICIRCLE ---
    _draw_pine_easel(cv, p, x0=2, facing_right=True)
    _draw_pine_easel(cv, p, x0=31, facing_right=False)

    # --- FOREGROUND WOODEN TABORET STOOL WITH PAINT TUBES & BRUSH JAR (x=18..29, y=31..45) ---
    cv.chamfer_rect(18, 44, 29, 45, p.c("pavement", 0), cut=1)
    # 4 sturdy wooden taboret legs + lower supply shelf (y=38..44)
    cv.vline(19, 38, 44, p.c("wood", 2))
    cv.vline(20, 38, 44, p.c("cedar", 4))
    cv.vline(27, 38, 44, p.c("cedar", 3))
    cv.vline(28, 38, 44, p.c("wood", 1))
    # Lower shelf with rolled white sketch paper tubes (y=40..42)
    cv.hline(19, 28, 41, p.c("cedar", 4))
    cv.hline(19, 28, 42, p.c("wood", 2))
    cv.hline(21, 26, 40, p.c("white", 6))
    cv.px(21, 40, p.c("cream", 4))

    # 3/4 Wooden taboret top tray (x=18..29, y=34..38)
    cv.box(18, 34, 29, 38, p.c("wood", 1), p.c("cedar", 5))
    cv.hline(19, 28, 35, p.c("cedar", 6))
    cv.hline(19, 28, 37, p.c("wood", 3))
    # Glass brush-rinse jar + upright bristles (x=26..28, y=31..35)
    cv.rect(26, 33, 28, 35, p.c("glass", 5))
    cv.px(26, 33, p.c("white", 6))
    cv.vline(26, 31, 32, p.c("cedar", 4))
    cv.vline(28, 31, 32, p.c("red", 4))
    cv.px(26, 30, p.c("kuro", 2))  # Brush tip
    # Colorful paint tubes on taboret top (x=19..25, y=34..36)
    cv.hline(19, 20, 35, p.c("red", 4))
    cv.px(21, 35, p.c("white", 6))
    cv.hline(22, 23, 35, p.c("blue", 4))
    cv.hline(20, 21, 36, p.c("yellow", 5))
    cv.hline(23, 24, 36, p.c("teal", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. kr2-piano-booth.png (32x48, 2x3 floor)
#    Soundproof Music Academy Piano Practice Booth (피아노학원 방음 연습부스)
# ---------------------------------------------------------------------------
def build_piano_booth(p: PaletteBank) -> Image.Image:
    cv = Canvas(32, 48)

    # Grounded sound-isolation platform & floor contact shadow (x=1..30, y=43..46)
    cv.chamfer_rect(1, 45, 30, 46, p.c("pavement", 0), cut=1)
    cv.box(2, 43, 29, 45, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(3, 28, 43, p.c("steel", 4))
    cv.hline(7, 24, 43, p.c("steel", 6))  # Brushed aluminum acoustic door threshold

    # --- 3/4 ROOF PLANE & SILENCER HVAC DUCT (x=2..29, y=2..10) ---
    cv.chamfer_rect(2, 3, 29, 10, p.c("ibushi", 2), border=p.c("kuro", 0), cut=2)
    cv.chamfer_rect(3, 4, 28, 9, p.c("ibushi", 3), border=None, cut=1)
    cv.hline(4, 27, 4, p.c("steel", 4))
    # Raised acoustic ventilation muffler box on roof (x=9..22, y=2..6)
    cv.box(9, 2, 22, 6, p.c("kuro", 1), p.c("steel", 4))
    cv.hline(10, 21, 2, p.c("steel", 5))
    for vx in (11, 13, 15, 17, 19):
        cv.px(vx, 5, p.c("kuro", 1))

    # --- BOOTH MAIN OUTER CHASSIS (x=2..29, y=9..42) ---
    cv.box(2, 9, 29, 42, p.c("kuro", 0), p.c("kuro", 1))
    # Warm oak acoustic header fascia (x=3..28, y=9..12) + glowing "연습중 / ON AIR" lamp
    cv.rect(3, 9, 28, 12, p.c("cedar", 4))
    cv.hline(3, 28, 9, p.c("cedar", 5))
    cv.hline(3, 28, 12, p.c("wood", 2))
    # Lit studio indicator badge (x=11..20, y=10..11)
    cv.box(11, 10, 20, 11, p.c("kuro", 0), p.c("red", 4))
    cv.px(12, 10, p.c("yellow", 5))
    cv.hline(14, 18, 10, p.c("white", 6))
    cv.px(19, 10, p.c("orange", 5))

    # Acoustic Slatted-Wood Side Columns (Left x=3..6, Right x=25..28, y=13..41)
    for sx in (3, 5, 25, 27):
        cv.vline(sx, 13, 41, p.c("cedar", 4) if sx < 16 else p.c("cedar", 3))
        cv.vline(sx + 1, 13, 41, p.c("wood", 1))  # Sound-absorbing felt groove
    # Sunlit outer-left oak slat highlight
    cv.vline(3, 13, 41, p.c("cedar", 5))

    # --- LARGE DOUBLE-GLAZED ACOUSTIC WINDOW & DOOR FRAME (x=7..24, y=13..42) ---
    cv.box(7, 13, 24, 42, p.c("kuro", 0), p.c("glass", 1))
    cv.box(8, 14, 23, 41, p.c("steel", 2), p.c("kinari", 2))

    # --- INTERIOR SCENE THROUGH WINDOW (x=9..22, y=15..40) ---
    # 1) Acoustic perforated studio back wall (y=15..22) + warm ceiling downlight
    cv.rect(9, 15, 22, 22, p.c("stone", 3))
    for wy in range(16, 22, 2):
        for wx in range(10, 22, 2):
            cv.px(wx, wy, p.c("stone", 2))
    # Warm ceiling spotlight glow cone at top center (x=13..18, y=15..18)
    cv.hline(14, 17, 15, p.c("white", 6))
    cv.hline(13, 18, 16, p.c("yellow", 5))
    cv.hline(12, 19, 17, p.c("cream", 4))
    # Studio acoustic carpet floor (y=36..40)
    cv.rect(9, 36, 22, 40, p.c("navy", 1))
    for fx in range(10, 22, 2):
        cv.px(fx, 38, p.c("navy", 2))
        cv.px(fx + 1, 40, p.c("tile", 1))

    # 2) Glossy Mahogany / Ebony Upright Piano Inside (x=9..22, y=19..37)
    # Upper piano crown & front panel (x=9..22, y=19..26)
    cv.box(9, 19, 22, 36, p.c("darkwood", 0), p.c("darkwood", 2))
    cv.hline(10, 21, 19, p.c("aka", 3))       # Polished mahogany top lid gleam
    cv.hline(10, 21, 20, p.c("darkwood", 4))
    # Glossy vertical lacquer reflection on piano front panel
    cv.vline(10, 21, 25, p.c("aka", 2))
    cv.vline(11, 21, 24, p.c("cha", 5))
    cv.vline(21, 21, 25, p.c("darkwood", 1))

    # Open White Sheet-Music Book on Music Rest (x=12..19, y=21..25)
    cv.rect(12, 21, 15, 25, p.c("white", 6))
    cv.vline(15, 21, 25, p.c("coolwhite", 3))  # Center spine fold
    cv.rect(16, 21, 19, 25, p.c("cream", 6))
    # Tiny musical staff lines & notes
    cv.hline(13, 14, 22, p.c("kuro", 3))
    cv.hline(13, 14, 24, p.c("kuro", 4))
    cv.hline(17, 18, 22, p.c("kuro", 3))
    cv.hline(17, 18, 24, p.c("kuro", 4))

    # Visible 88-Keybed (x=9..22, y=26..30)
    cv.rect(9, 26, 22, 30, p.c("darkwood", 1))  # Cheek blocks framing keyboard
    cv.rect(10, 27, 21, 29, p.c("white", 6))    # Bright ivory natural keys
    cv.hline(10, 21, 29, p.c("coolwhite", 4))   # Key fronts
    # Rhythmic dark ebony sharp/flat keys (2-3-2 grouping at y=27..28)
    for kx in (11, 13, 16, 18, 20):
        cv.vline(kx, 27, 28, p.c("kuro", 0))

    # Lower Piano Kneeboard & 3 Gleaming Brass Pedals (y=31..36)
    cv.rect(10, 31, 21, 35, p.c("darkwood", 2))
    cv.vline(10, 31, 35, p.c("aka", 2))
    # 3 Brass pedals peeking out at bottom center (x=13, 15, 17, y=35..36)
    for px_p in (13, 15, 17):
        cv.px(px_p, 35, p.c("yellow", 5))
        cv.px(px_p, 36, p.c("yellow", 4))

    # 3) Padded Tufted Piano Bench in Foreground (x=11..20, y=33..40)
    cv.box(11, 33, 20, 36, p.c("darkwood", 0), p.c("aka", 2))
    cv.hline(12, 19, 33, p.c("aka", 4))  # Burgundy leather cushion highlight
    cv.px(14, 34, p.c("darkwood", 1))    # Tufted button 1
    cv.px(17, 34, p.c("darkwood", 1))    # Tufted button 2
    # Bench legs standing on studio carpet
    cv.vline(12, 37, 40, p.c("darkwood", 1))
    cv.vline(19, 37, 40, p.c("darkwood", 1))
    cv.vline(13, 37, 39, p.c("darkwood", 3))

    # Subtle diagonal acoustic-glass reflection streaks in window corners (never washing out piano!)
    cv.line(9, 15, 11, 17, p.c("glass", 5))
    cv.px(9, 16, p.c("glass", 6))
    cv.line(20, 38, 22, 40, p.c("glass", 4))

    # Heavy soundproof door handle on right window stile (x=22..23, y=26..31)
    cv.vline(23, 26, 31, p.c("steel", 6))
    cv.px(22, 27, p.c("steel", 4))
    cv.px(22, 30, p.c("steel", 4))

    return cv.to_image()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("kr2-olive-island.png", (48, 32), build_olive_island(pal)),
        ("kr2-daiso-peg-rack.png", (48, 32), build_daiso_peg_rack(pal)),
        ("kr2-self-checkout-duo.png", (32, 32), build_self_checkout_duo(pal)),
        ("kr2-hagwon-podium-board.png", (64, 32), build_hagwon_podium_board(pal)),
        ("kr2-art-easel-bust.png", (48, 48), build_art_easel_bust(pal)),
        ("kr2-piano-booth.png", (32, 48), build_piano_booth(pal)),
    ]

    print(f"| Sprite | Size | Opaque | Colors | pv | av | pure_black | Status |")
    print(f"|---|---:|---:|---:|---:|---:|---:|---|")
    all_ok = True
    for fname, expected_sz, img in specs:
        assert img.size == expected_sz, f"{fname}: expected {expected_sz}, got {img.size}"
        out_path = OUT_DIR / fname
        img.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"| `{fname}` | `{rep.width}x{rep.height}` | {rep.opaque_pixels} | "
            f"{rep.unique_colors} | {rep.palette_violations} | {rep.alpha_violations} | "
            f"{rep.pure_black_pixels} | {status} |"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
