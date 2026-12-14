#!/usr/bin/env python3
"""
Blank-slate Fresh Redraw of beodeul_city 3/4 RPG sprite:
  bd-eco-grove-boulder-copse (80x64 px = 5x4 tiles)

Sculpture:
  - Bold 2-tier beveled 3/4 mossy slate rock outcrop across lower center/right
    (broad sunlit flat horizontal slate top planes + crisp 1-2px bright bevel lips +
    angular shaded vertical cliff facets, zero 1px noise).
  - Tall jagged-tuft oak perched behind/atop the upper rock ledge with thick
    3-4px cylindrical 45-deg lit roots splaying organically over the rock bevels.
  - Medium jagged-tuft broadleaf flanking on the left with V-branches & 3/4 root toes.
  - 3-tiered serrated evergreen conifer sapling flanking on the right with pointed
    hanging needle-tuft bough tips.
  - Every leafy lobe is built strictly from overlapping stepped 2-5px jagged leaf-tuft
    sub-clusters (ZERO ellipses, ZERO radial blobs, ZERO concentric pillow rings),
    with open top-left sel-out and 2px dark base contact shadow.
  - 100% locked to palette_oak_ecosystem_24.json, binary alpha 0|255, zero #000000.
"""

from __future__ import annotations

import json
from collections import Counter, deque
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT_PNG = HERE / "pieces" / "bd-eco-grove-boulder-copse.png"
PALETTE_JSON = HERE.parent / "palette_oak_ecosystem_24.json"

W, H = 80, 64

# Exact colors from palette_oak_ecosystem_24.json
F_HI = "#94b353"   # Sunlit top-left foliage tuft highlight
F_LIT = "#587937"  # Upper-mid bright olive green & open top-left sel-out
F_MID = "#366324"  # Core mid forest green
F_SHD = "#254d2c"  # Shaded lower-right foliage plane
F_DP = "#133120"   # Deep inter-lobe crevice pocket
F_INK = "#071d1b"  # Bottom-right overhang edge & 2px grounded contact shadow

B_HI = "#967042"   # Lit top-left cylindrical bark ridge
B_MID = "#70502e"  # Mid warm brown bark core
B_SHD = "#4c3620"  # Shaded right cylindrical bark & diagonal furrow
B_INK = "#2e2016"  # Deep right bark sel-out & under-canopy trunk shadow

S_HI = "#d9d2be"   # Sunlit slate bevel lip & bright top highlight slab
S_TOP = "#b4c8b0"  # Broad sunlit flat horizontal 3/4 slate top plane
S_MID = "#929491"  # Upper/left angled vertical slate facet
S_SHD = "#6f7c78"  # Shaded front/right vertical slate cliff facet
S_INK = "#2b3934"  # Deep rock cleft seam, overhang shadow & right-bottom sel-out

M_STM = "#fff0c0"  # Cream mushroom stem cluster
M_CAP = "#dc9f5c"  # Warm amber mushroom cap cluster
M_SHD = "#a25a30"  # Russet mushroom cap underside


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class PixelCanvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x: int, y: int, hx: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(hx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, hx: str) -> None:
        """Inclusive axis-aligned rectangle [x0..x1] x [y0..y1]."""
        rgba = hex_to_rgba(hx)
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = rgba

    def hspan(self, y: int, x0: int, x1: int, hx: str) -> None:
        if 0 <= y < self.h and x0 <= x1:
            self.rect(x0, y, x1, y, hx)

    def spans(self, y0: int, row_spans: list[tuple[int, int]], hx: str) -> None:
        for dy, (x0, x1) in enumerate(row_spans):
            self.hspan(y0 + dy, x0, x1, hx)


def draw_ground_and_base_shadow(c: PixelCanvas) -> None:
    """Organic mossy forest floor pads + crisp 2px dark base contact shadow."""
    # Left broadleaf mossy mound (x=9..26, y=54..60)
    c.spans(54, [
        (13, 25),
        (10, 26),
        (9, 26),
        (9, 26),
        (10, 25),
    ], F_MID)
    c.rect(11, 54, 15, 55, F_LIT)
    c.rect(10, 55, 13, 56, F_HI)
    c.rect(18, 56, 24, 57, F_SHD)
    c.hspan(58, 11, 25, F_DP)
    # 2px grounded foot contact shadow (organic stepped contour)
    c.hspan(59, 10, 25, F_INK)
    c.hspan(60, 13, 23, F_INK)

    # Right conifer mossy mound (x=59..73, y=54..60)
    c.spans(54, [
        (60, 70),
        (59, 72),
        (59, 73),
        (59, 73),
        (60, 71),
    ], F_SHD)
    c.rect(60, 54, 63, 55, F_MID)
    c.rect(67, 55, 71, 56, F_MID)
    c.hspan(58, 60, 71, F_DP)
    c.hspan(59, 60, 72, F_INK)
    c.hspan(60, 62, 69, F_INK)

    # Central boulder 2px grounded base contact shadow (organic stepped rock footprint)
    c.hspan(58, 24, 63, F_INK)
    c.hspan(59, 24, 62, F_INK)
    c.hspan(60, 26, 44, F_INK)
    c.hspan(60, 47, 59, F_INK)
    c.hspan(61, 29, 41, F_INK)


def draw_boulder_outcrop(c: PixelCanvas) -> None:
    """
    Bold 2-tier beveled 3/4 mossy slate rock outcrop across lower center/right:
      - Upper Tier (Tier 2): x=27..58, y=32..46
      - Lower Tier (Tier 1A left bench + Tier 1B right stepped slab): x=23..65, y=44..58
    Natural stepped rock facet silhouettes (zero ruler-straight box walls, zero 1px noise).
    """
    # =========================================================
    # TIER 2 (UPPER SLATE LEDGE): x=27..58, y=32..46
    # =========================================================
    # Broad sunlit flat horizontal 3/4 top plane (y=32..38)
    c.spans(32, [
        (32, 52),  # y=32
        (29, 55),  # y=33
        (28, 57),  # y=34
        (27, 58),  # y=35
        (27, 58),  # y=36
        (28, 57),  # y=37
        (29, 55),  # y=38
    ], S_TOP)
    # Open top-left stone bevel rim
    c.hspan(32, 32, 36, S_MID)
    c.rect(28, 33, 30, 34, S_MID)
    c.rect(27, 35, 28, 36, S_MID)

    # Crisp sunlit front-left bevel lip & top highlight plates (S_HI)
    c.rect(34, 35, 44, 37, S_HI)
    c.rect(46, 35, 53, 36, S_HI)
    c.hspan(38, 30, 44, S_HI)
    c.hspan(37, 46, 54, S_HI)

    # Lush 3/4 moss cap draping upper-left rock shoulder (x=27..33, y=33..38)
    c.rect(28, 33, 33, 35, F_LIT)
    c.rect(29, 33, 32, 34, F_HI)
    c.rect(27, 35, 32, 37, F_MID)
    c.rect(28, 37, 31, 38, F_SHD)

    # Angular vertical cliff facets of Tier 2 (y=38..46)
    # Left-facing lit slate facet (stepped rock contour, x=27..35)
    c.spans(38, [
        (27, 33),  # y=38
        (27, 34),  # y=39
        (28, 34),  # y=40
        (28, 34),  # y=41
        (28, 33),  # y=42
        (29, 33),  # y=43
        (29, 33),  # y=44
    ], S_MID)
    # Center shaded vertical cliff block (x=34..46, y=39..45)
    c.rect(34, 39, 46, 45, S_SHD)
    # Angled diagonal rock step inside center cliff (natural slate cleavage, not a brick!)
    c.spans(40, [
        (36, 40),
        (37, 42),
    ], S_MID)
    # Bold 2px vertical cleft seam separating center & right cliff blocks
    c.rect(45, 38, 46, 45, S_INK)
    # Right receding cliff facet (x=47..58, y=38..46)
    c.spans(38, [
        (47, 57),
        (47, 58),
        (47, 58),
        (47, 57),
        (47, 57),
        (47, 56),
        (47, 55),
        (47, 54),
    ], S_SHD)
    c.spans(38, [
        (53, 57),
        (53, 58),
        (52, 58),
        (52, 57),
        (51, 57),
        (51, 56),
        (51, 55),
    ], S_INK)

    # =========================================================
    # TIER 1A (LOWER-LEFT SLATE BENCH): x=23..43, y=44..58
    # =========================================================
    # Broad horizontal 3/4 top plane (y=44..49) with natural stepped left rock edge
    c.spans(44, [
        (27, 43),  # y=44
        (25, 43),  # y=45
        (24, 43),  # y=46
        (23, 43),  # y=47
        (23, 42),  # y=48
        (25, 41),  # y=49
    ], S_TOP)
    # Rear step shadow where Tier 2 rises
    c.hspan(44, 29, 43, S_MID)
    c.hspan(45, 35, 43, S_MID)
    # Open left stone bevel
    c.rect(23, 47, 24, 48, S_MID)
    # Crisp 1-2px sunlit front bevel lip (S_HI)
    c.rect(27, 47, 39, 48, S_HI)
    c.hspan(49, 26, 40, S_HI)

    # Shaded vertical cliff facets of Tier 1A (y=49..58) with stepped left contour
    c.spans(49, [
        (23, 28),  # y=49
        (23, 29),  # y=50
        (24, 29),  # y=51
        (24, 30),  # y=52
        (24, 30),  # y=53
        (25, 29),  # y=54
        (25, 28),  # y=55
    ], S_MID)
    # Main front vertical slate facet (x=28..41, y=50..58)
    c.spans(50, [
        (29, 41),  # y=50
        (29, 41),  # y=51
        (30, 41),  # y=52
        (30, 41),  # y=53
        (29, 41),  # y=54
        (28, 41),  # y=55
        (27, 41),  # y=56
        (27, 41),  # y=57
        (28, 41),  # y=58
    ], S_SHD)
    # Angled slate facet plane on left-front cliff
    c.spans(51, [
        (30, 34),
        (31, 36),
    ], S_MID)
    # Under-bevel shadow & grounded lower cliff shade
    c.hspan(50, 35, 41, S_INK)
    c.spans(56, [
        (34, 41),
        (30, 41),
        (28, 41),
    ], S_INK)
    # Bold 3px vertical cleft step between Tier 1A and Tier 1B
    c.rect(41, 48, 43, 58, S_INK)

    # =========================================================
    # TIER 1B (LOWER-RIGHT STEPPED SLATE SLAB): x=44..65, y=46..58
    # =========================================================
    # Broad horizontal 3/4 top plane (y=46..51)
    c.spans(46, [
        (44, 60),  # y=46
        (44, 62),  # y=47
        (44, 64),  # y=48
        (44, 65),  # y=49
        (44, 64),  # y=50
        (45, 61),  # y=51
    ], S_TOP)
    c.hspan(46, 45, 55, S_MID)
    # Crisp sunlit front bevel lip on Tier 1B
    c.rect(46, 49, 57, 50, S_HI)
    c.hspan(51, 45, 58, S_HI)

    # Shaded vertical front & right facets of Tier 1B (y=51..58)
    c.spans(52, [
        (44, 57),  # y=52
        (44, 57),  # y=53
        (44, 56),  # y=54
        (44, 56),  # y=55
        (44, 55),  # y=56
        (44, 54),  # y=57
    ], S_SHD)
    c.spans(53, [
        (45, 49),
        (46, 51),
    ], S_MID)
    # Right-facing shaded vertical slate wall (stepped outer contour, x=56..65)
    c.spans(50, [
        (61, 65),  # y=50
        (59, 65),  # y=51
        (57, 64),  # y=52
        (57, 64),  # y=53
        (56, 63),  # y=54
        (56, 63),  # y=55
        (55, 62),  # y=56
        (54, 61),  # y=57
        (45, 60),  # y=58
    ], S_INK)

    # =========================================================
    # CLEAN MOSS CUSHIONS & FOREST MUSHROOM ACCENT
    # =========================================================
    # Stepped moss cushion nestled at Tier 2 / Tier 1B shelf corner (x=43..51, y=44..47)
    c.rect(44, 44, 50, 46, F_MID)
    c.rect(44, 44, 48, 45, F_LIT)
    c.rect(45, 44, 47, 44, F_HI)
    c.rect(48, 46, 51, 47, F_SHD)

    # Moss patch bridging lower-left rock toe into earth mound (x=22..27, y=54..57)
    c.rect(22, 54, 26, 56, F_MID)
    c.rect(22, 54, 24, 55, F_LIT)
    c.rect(23, 57, 27, 57, F_DP)

    # Crisp amber forest mushroom tucked in boulder cleft base (x=40..43, y=54..58)
    c.rect(40, 54, 43, 55, M_CAP)
    c.hspan(56, 40, 43, M_SHD)
    c.rect(41, 57, 42, 58, M_STM)


def draw_trunks_and_roots(c: PixelCanvas) -> None:
    """
    Cylindrical 45-deg top-left shaded bark trunks, V-limbs & organically splayed 3-4px roots.
    Drawn BEFORE canopies so jagged lower boughs drape naturally over upper V-forks (zero flat T-bars!).
    """
    # =========================================================
    # 1. TALL HERO OAK TRUNK & SPLAYED ROCK-GRIPPING ROOTS
    # =========================================================
    # Sturdy trunk core perched atop Tier 2 (x=38..45, y=23..34)
    c.rect(38, 24, 45, 34, B_MID)
    # Splayed V-branches reaching up into oak canopy (y=21..27)
    c.spans(21, [
        (33, 36),
        (34, 38),
        (35, 39),
        (36, 40),
    ], B_MID)
    c.spans(21, [
        (46, 49),
        (45, 48),
        (44, 47),
        (43, 46),
    ], B_SHD)
    # Cylindrical 45-deg top-left bark shading on trunk
    c.rect(38, 27, 39, 33, B_HI)     # Sunlit left ridge
    # Diagonal bark furrow (2px wide stepped furrow, zero square holes!)
    c.rect(41, 28, 42, 30, B_SHD)
    c.rect(40, 30, 41, 32, B_SHD)
    # Shaded right side of trunk cylinder
    c.rect(43, 26, 44, 34, B_SHD)
    c.rect(45, 25, 45, 33, B_INK)
    # Canopy overhang shadow on upper trunk/fork (y=23..26)
    c.hspan(24, 36, 46, B_INK)
    c.hspan(25, 38, 46, B_INK)
    c.hspan(26, 40, 45, B_SHD)

    # --- ROOT A: Splays diagonally down-left across Tier-2 top, grips over front bevel onto Tier-1A! ---
    # Diagonal reach across Tier-2 top (y=33..38) -> 4px wide ribbon
    c.spans(33, [
        (36, 39),  # y=33
        (35, 38),  # y=34
        (34, 37),  # y=35
        (33, 36),  # y=36
        (33, 36),  # y=37
        (32, 35),  # y=38 (bends over S_HI front bevel lip!)
    ], B_MID)
    # Lit top-left ridge on Root A upper reach
    c.spans(33, [
        (36, 37),
        (35, 36),
        (34, 35),
        (33, 34),
        (33, 33),
        (32, 33),
    ], B_HI)
    # Gripping diagonally down Tier-2 cliff face & splaying onto Tier-1A bench (y=39..48)
    c.spans(39, [
        (32, 35),  # y=39
        (32, 35),  # y=40
        (31, 34),  # y=41
        (31, 34),  # y=42
        (31, 34),  # y=43
        (30, 34),  # y=44
        (29, 33),  # y=45 (onto Tier-1A sunlit top!)
        (28, 32),  # y=46
        (28, 31),  # y=47
    ], B_MID)
    # Lit 1px left ridge + shaded 1px right edge + cast shadow on rock
    for ry, lx in [(39, 32), (40, 32), (41, 31), (42, 31), (43, 31), (44, 30), (45, 29), (46, 28), (47, 28)]:
        c.set_px(lx, ry, B_HI)
        c.set_px(lx + 2, ry, B_SHD)
        c.set_px(lx + 3, ry, B_INK)
    c.rect(35, 39, 36, 43, S_INK)    # Clean root cast shadow on cliff
    c.hspan(48, 28, 31, B_INK)       # Grounded root toe tip on Tier-1A slate

    # --- ROOT B: Center-front 4px root curving slightly right-then-down over central bevel ---
    c.spans(34, [
        (40, 43),  # y=34
        (40, 43),  # y=35
        (39, 42),  # y=36
        (39, 42),  # y=37
        (39, 42),  # y=38 (over bevel lip)
        (39, 42),  # y=39
        (39, 42),  # y=40
        (39, 42),  # y=41
        (39, 42),  # y=42
        (38, 41),  # y=43
        (38, 41),  # y=44
        (37, 41),  # y=45 (anchors into Tier-1 shelf corner)
        (37, 40),  # y=46
    ], B_MID)
    for ry in range(34, 47):
        lx = 40 if ry <= 35 else (39 if ry <= 42 else (38 if ry <= 44 else 37))
        c.set_px(lx, ry, B_HI)
        c.set_px(lx + 2, ry, B_SHD)
        c.set_px(lx + 3, ry, B_INK)
    c.hspan(47, 37, 40, B_INK)

    # --- ROOT C: Splays diagonally down-right across upper-right slate shoulder & clamps right facet! ---
    c.spans(33, [
        (44, 47),  # y=33
        (45, 49),  # y=34
        (47, 51),  # y=35
        (48, 52),  # y=36
        (49, 53),  # y=37 (over right bevel lip)
        (50, 53),  # y=38
        (50, 53),  # y=39
        (51, 54),  # y=40
        (51, 54),  # y=41
        (51, 54),  # y=42
        (51, 54),  # y=43
        (52, 55),  # y=44
    ], B_SHD)
    # Lit upper-left ridge on Root C
    c.spans(33, [
        (44, 46),
        (45, 47),
        (47, 49),
        (48, 50),
    ], B_HI)
    c.spans(37, [
        (49, 50),
        (50, 51),
        (50, 51),
        (51, 52),
        (51, 52),
        (51, 52),
    ], B_MID)
    # Dark underside/right edge on Root C
    for ry, rx in [(35, 51), (36, 52), (37, 53), (38, 53), (39, 53), (40, 54), (41, 54), (42, 54), (43, 54), (44, 55)]:
        c.set_px(rx, ry, B_INK)
    c.hspan(45, 52, 55, B_INK)

    # =========================================================
    # 2. LEFT MEDIUM BROADLEAF TRUNK, V-FORK & SPLAYED 3/4 ROOT TOES
    # =========================================================
    # Natural diagonal V-branches rising deep into canopy (NO horizontal T-bar!)
    c.spans(34, [
        (11, 14),  # y=34 left V-limb inside canopy
        (12, 15),  # y=35
        (13, 16),  # y=36
        (14, 17),  # y=37
        (14, 18),  # y=38
        (15, 19),  # y=39
    ], B_MID)
    c.spans(34, [
        (21, 24),  # y=34 right V-limb inside canopy
        (20, 23),  # y=35
        (19, 22),  # y=36
        (19, 21),  # y=37
        (18, 21),  # y=38
        (18, 20),  # y=39
    ], B_SHD)
    # Main cylindrical trunk (x=15..20, y=39..54)
    c.rect(15, 39, 20, 54, B_MID)
    c.rect(15, 41, 16, 53, B_HI)     # Lit left cylindrical ridge
    c.rect(18, 45, 18, 48, B_SHD)    # Subtle diagonal bark furrow
    c.rect(17, 48, 17, 50, B_SHD)
    c.rect(19, 40, 19, 54, B_SHD)    # Shaded right cylinder side
    c.rect(20, 40, 20, 54, B_INK)    # Right bark sel-out
    # Canopy overhang shadow ONLY on the trunk/branch pixels at y=37..40
    c.hspan(38, 14, 21, B_INK)
    c.hspan(39, 15, 20, B_INK)
    c.hspan(40, 16, 20, B_SHD)

    # Splayed 3/4 root toes (y=53..58)
    c.spans(53, [
        (13, 16),
        (12, 15),
        (11, 14),
        (10, 13),
    ], B_MID)
    c.spans(53, [
        (13, 14),
        (12, 13),
        (11, 12),
        (10, 11),
    ], B_HI)
    c.hspan(57, 10, 13, B_SHD)

    # Center-front root toe
    c.rect(16, 54, 18, 57, B_MID)
    c.rect(16, 54, 16, 56, B_HI)
    c.rect(18, 55, 18, 57, B_SHD)
    c.hspan(58, 15, 18, B_INK)

    # Right splayed root toe anchoring against boulder moss flank
    c.spans(53, [
        (19, 22),
        (20, 23),
        (21, 25),
    ], B_SHD)
    c.rect(19, 53, 20, 54, B_MID)
    c.hspan(56, 21, 25, B_INK)

    # =========================================================
    # 3. RIGHT CONIFER SAPLING TRUNK & SPLAYED ROOT TOES
    # =========================================================
    c.rect(62, 45, 66, 55, B_MID)
    c.rect(62, 49, 63, 54, B_HI)
    c.rect(65, 48, 65, 55, B_SHD)
    c.rect(66, 48, 66, 55, B_INK)
    c.rect(62, 46, 66, 48, B_INK)
    # Splayed root toes
    c.rect(60, 55, 63, 57, B_MID)
    c.rect(60, 55, 61, 56, B_HI)
    c.hspan(57, 60, 63, B_SHD)
    c.rect(65, 55, 68, 57, B_SHD)
    c.hspan(57, 66, 69, B_INK)


def stamp_leaf_tuft(
    c: PixelCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    tone: str,
    *,
    notch_seed: int = 0,
) -> None:
    """
    Stamp a single jagged stepped leaf-tuft polygon/block (4-9px wide, 3-6px tall)
    with serrated top teeth & hanging bottom leaf fingers — NEVER a smooth circle!
    """
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        y = y0 + dy
        # Serrated top & bottom row trims (stepped 2-3px notches)
        if dy == 0:
            trim_l = 1 + (notch_seed % 2)
            trim_r = 1 + ((notch_seed + 1) % 2)
        elif dy == h - 1:
            trim_l = 1 + ((notch_seed + 1) % 2)
            trim_r = 1
        else:
            # Side jag notch on middle rows
            trim_l = 1 if (dy + notch_seed) % 3 == 1 and w >= 6 else 0
            trim_r = 1 if (dy + notch_seed + 1) % 3 == 2 and w >= 6 else 0
        lx = x0 + trim_l
        rx = x0 + w - 1 - trim_r
        if lx <= rx:
            c.hspan(y, lx, rx, tone)


def sculpt_foliage_shelf(
    c: PixelCanvas,
    tufts: list[tuple[int, int, int, int, int]],
    *,
    shade_shift: int = 0,
    bottom_ink: bool = True,
    right_ink: bool = True,
) -> None:
    """
    Build one multi-tuft jagged Keyaki/Beodeul foliage shelf from overlapping
    irregular tuft blocks [(cx, cy, w, h, seed), ...]:
      1. Stamp silhouette mask from overlapping jagged sub-tufts (creates organic
         serrated notches on top, sides, AND bottom skirt!).
      2. Shade the composite mask directionally from 45-deg top-left into crisp
         stepped 2-5px value planes (F_HI -> F_LIT -> F_MID -> F_SHD -> F_DP -> F_INK)
         with open top-left F_LIT sel-out (ZERO dark outline ring on top/left!).
    """
    mask: set[tuple[int, int]] = set()
    for cx, cy, tw, th, seed in tufts:
        x0 = cx - tw // 2
        y0 = cy - th // 2
        for dy in range(th):
            if dy == 0:
                tl, tr = 1 + (seed % 2), 1 + ((seed + 1) % 2)
            elif dy == th - 1:
                tl, tr = 1 + ((seed + 1) % 2), 1
            else:
                tl = 1 if (dy + seed) % 3 == 1 and tw >= 6 else 0
                tr = 1 if (dy + seed + 1) % 3 == 2 and tw >= 6 else 0
            for x in range(x0 + tl, x0 + tw - tr):
                y = y0 + dy
                if 0 <= x < c.w and 0 <= y < c.h:
                    mask.add((x, y))

    if not mask:
        return

    min_x = min(x for x, _ in mask)
    max_x = max(x for x, _ in mask)
    min_y = min(y for _, y in mask)
    max_y = max(y for _, y in mask)
    span_w = max(1, max_x - min_x)
    span_h = max(1, max_y - min_y)

    # Stepped 3px-wide jagged leaf finger wave (creates serrated internal plane boundaries!)
    step_wave = [0.0, 0.0, 0.08, 0.08, 0.08, -0.05, -0.05, 0.04, 0.04]

    for (x, y) in mask:
        u = (x - min_x) / span_w
        v = (y - min_y) / span_h
        col_step = step_wave[(x // 3) % len(step_wave)]
        diag = 0.60 * v + 0.40 * u + col_step + 0.12 * shade_shift

        up_out = (x, y - 1) not in mask
        dn_out = (x, y + 1) not in mask
        lf_out = (x - 1, y) not in mask
        rt_out = (x + 1, y) not in mask

        # Open top-left sel-out: 1px F_LIT rim on sunlit top/left border (never dark!)
        if (up_out or lf_out) and diag < 0.58:
            col = F_LIT if shade_shift <= 0 else F_MID
        elif dn_out and bottom_ink and (v > 0.62 or u > 0.42):
            col = F_INK
        elif rt_out and right_ink and v > 0.36:
            col = F_INK if v > 0.64 else F_DP
        else:
            if diag < 0.43:
                col = F_HI
            elif diag < 0.58:
                col = F_LIT
            elif diag < 0.72:
                col = F_MID
            elif diag < 0.85:
                col = F_SHD
            else:
                col = F_DP

        c.set_px(x, y, col)


def draw_canopies(c: PixelCanvas) -> None:
    """
    Sculpt all 3 tree crowns from multi-tuft serrated shelves (ZERO smooth ovals!):
      1. Tall Jagged-Tuft Hero Oak (center-back, x=21..61, y=2..29)
      2. Medium Jagged-Tuft Broadleaf (front-left, x=3..33, y=14..39)
      3. 3-Tiered Serrated Evergreen Conifer (front-right, x=53..77, y=17..48)
    """
    # =========================================================
    # 1. TALL HERO OAK CROWN (x=21..61, y=2..29)
    # =========================================================
    # Shelf O1: Rear-Right Upper-Mid Jagged Bough (x=45..61, y=8..21)
    sculpt_foliage_shelf(c, [
        (51, 12, 10, 7, 1),
        (56, 15, 10, 7, 2),
        (50, 17, 10, 7, 0),
        (57, 18, 8, 6, 3),
    ], shade_shift=1)

    # Shelf O2: Rear-Left Sunlit Jagged Shoulder (x=21..38, y=7..21)
    sculpt_foliage_shelf(c, [
        (31, 10, 10, 6, 0),
        (26, 13, 10, 7, 2),
        (24, 16, 8, 6, 1),
        (31, 16, 11, 7, 3),
    ], shade_shift=0)

    # Shelf O3: Lower-Right Overhanging Oak Bough (x=43..59, y=18..29)
    sculpt_foliage_shelf(c, [
        (49, 21, 10, 6, 1),
        (54, 23, 10, 7, 0),
        (48, 25, 10, 7, 2),
        (53, 26, 8, 5, 3),
    ], shade_shift=1)

    # Deep interior canopy pocket before front-lower & apex oak shelves
    c.rect(28, 14, 48, 19, F_DP)

    # Shelf O4: Lower-Center Front Jagged Bough Over Trunk Fork (x=27..47, y=16..27)
    sculpt_foliage_shelf(c, [
        (33, 19, 10, 6, 2),
        (40, 19, 10, 6, 0),
        (30, 22, 9, 6, 1),
        (37, 23, 11, 7, 3),
        (43, 23, 9, 6, 2),
    ], shade_shift=0)

    # Shelf O5: Majestic Multi-Notched Apex Oak Crown (x=30..52, y=2..15)
    # 5 offset sub-tufts give distinct stepped notches along the top & bottom!
    sculpt_foliage_shelf(c, [
        (41, 5, 10, 6, 0),   # Highest central crest tuft (y=2..7)
        (35, 7, 10, 6, 1),   # Left-upper stepped tuft (y=4..9)
        (47, 8, 9, 6, 2),    # Right-upper stepped tuft (y=5..10)
        (33, 10, 8, 6, 3),   # Outer-left apex tooth (y=7..12)
        (39, 11, 11, 7, 0),  # Front hanging apex tuft (y=8..14)
        (46, 11, 10, 6, 1),  # Right-lower apex tuft (y=8..13)
    ], shade_shift=0, bottom_ink=False)

    # Crisp jagged crevice shadow under Apex O5 + sunlit tuft dimples & branch peeks
    c.hspan(14, 34, 41, F_DP)
    c.hspan(15, 36, 40, F_INK)
    c.rect(42, 13, 47, 14, F_DP)
    c.rect(36, 4, 38, 4, F_LIT)      # Crisp 3x1 leaf dimple inside bright F_HI cap
    c.rect(40, 7, 42, 7, F_LIT)      # Crisp 3x1 leaf dimple
    c.rect(34, 15, 35, 16, B_MID)    # Warm 2x2 branch peek in deep oak crevice
    c.rect(44, 16, 45, 17, B_SHD)    # Second 2x2 branch knuckle peek

    # =========================================================
    # 2. LEFT MEDIUM BROADLEAF CROWN (x=3..33, y=14..39)
    #    Overlaps cleanly in front of Tall Oak's lower-left edge!
    # =========================================================
    # Deep depth-separation shadow on Tall Oak behind Left Broadleaf overlap
    c.rect(23, 18, 31, 26, F_INK)
    c.rect(28, 22, 33, 28, F_DP)
    # Solid deep interior foliage core so zero transparent pinholes appear between shelves
    c.rect(9, 21, 25, 33, F_DP)

    # Shelf L1: Right/Inner Overlapping Broadleaf Bough (x=19..33, y=20..33)
    sculpt_foliage_shelf(c, [
        (25, 23, 10, 6, 1),
        (29, 26, 9, 7, 2),
        (24, 28, 10, 7, 0),
    ], shade_shift=0)

    # Shelf L2: Wide Sweeping Lower-Left Jagged Bough (x=3..19, y=25..38)
    sculpt_foliage_shelf(c, [
        (11, 28, 10, 6, 0),
        (6, 31, 8, 6, 2),
        (13, 32, 10, 7, 1),
        (9, 34, 8, 6, 3),
    ], shade_shift=0)

    # Shelf L3: Front-Center Hanging Tuft Over Left V-Fork (x=12..27, y=28..38)
    sculpt_foliage_shelf(c, [
        (17, 31, 9, 6, 2),
        (22, 32, 9, 6, 0),
        (18, 35, 9, 6, 1),
    ], shade_shift=0)

    # Shelf L4: Multi-Notched Upper Crest of Left Broadleaf (x=6..26, y=14..26)
    sculpt_foliage_shelf(c, [
        (17, 17, 9, 6, 1),   # Top notched peak (y=14..19)
        (11, 19, 9, 6, 0),   # Stepped upper-left tuft (y=16..21)
        (22, 20, 9, 6, 2),   # Stepped upper-right tuft (y=17..22)
        (9, 22, 7, 5, 3),    # Left jagged notch tooth
        (16, 22, 11, 7, 0),  # Center lower crest tuft
    ], shade_shift=0, bottom_ink=False)

    # Crisp inter-lobe crevice under L4 + branch peek + sunlit leaf dimple
    c.hspan(25, 11, 21, F_DP)
    c.hspan(26, 14, 19, F_INK)
    c.rect(19, 26, 20, 27, B_MID)    # 2x2 branch peek
    c.rect(14, 17, 16, 17, F_LIT)    # 3x1 leaf dimple inside sunlit cap

    # =========================================================
    # 3. RIGHT 3-TIERED SERRATED CONIFER / SAPLING (x=53..77, y=17..49)
    #    Built with pointed hanging evergreen bough fingers (NO rounded buns, NO pinholes!)
    # =========================================================
    # Separation shadow behind conifer's upper-left edge
    c.rect(54, 21, 58, 28, F_INK)

    # --- TIER C3 (Wide Lower Conifer Skirt with 4 hanging sawtooth bough tips, y=35..48) ---
    sculpt_foliage_shelf(c, [
        (65, 38, 15, 7, 0),  # Upper skirt core
        (65, 41, 17, 6, 1),  # Solid middle skirt bridge (eliminates interior pinholes!)
        (58, 41, 9, 6, 1),   # Left flared bough wing
        (71, 41, 9, 6, 2),   # Right flared bough wing
        (55, 43, 6, 5, 0),   # Outer-left pointed bough tip (y=41..45)
        (60, 44, 7, 6, 2),   # Inner-left hanging bough finger (y=41..46)
        (65, 45, 7, 7, 1),   # Center-front lowest hanging bough finger (y=42..48)
        (70, 44, 7, 6, 3),   # Inner-right hanging bough finger (y=41..46)
        (75, 43, 6, 5, 1),   # Outer-right pointed bough tip (y=41..45)
    ], shade_shift=0)
    # Deep sawtooth notches between hanging bough tips so it reads unmistakably as a conifer!
    c.rect(57, 45, 58, 46, F_INK)
    c.rect(62, 46, 63, 47, F_INK)
    c.rect(68, 46, 69, 47, F_INK)

    # --- TIER C2 (Middle Flared Conifer Tier with 4 sawtooth bough tips, y=26..37) ---
    # Scalloped shadow cast by Tier C2 onto Tier C3 first
    c.spans(35, [
        (58, 71),
        (59, 70),
        (62, 67),
    ], F_INK)
    sculpt_foliage_shelf(c, [
        (64, 29, 12, 6, 1),  # Upper middle core
        (64, 32, 14, 5, 0),  # Solid middle tier bridge (eliminates interior pinholes!)
        (59, 31, 9, 5, 0),   # Left flared wing
        (70, 31, 9, 5, 2),   # Right flared wing
        (56, 33, 6, 4, 2),   # Outer-left needle tip (y=31..34)
        (61, 34, 7, 5, 0),   # Left-center hanging finger (y=32..36)
        (67, 34, 7, 5, 1),   # Right-center hanging finger (y=32..36)
        (72, 33, 6, 4, 3),   # Outer-right needle tip (y=31..34)
    ], shade_shift=0)

    # --- TIER C1 (Pointed Evergreen Spire Tier with serrated lower skirt, y=17..27) ---
    c.spans(26, [
        (59, 69),
        (61, 68),
    ], F_INK)
    sculpt_foliage_shelf(c, [
        (64, 19, 5, 4, 0),   # Crisp spire top leader (x=62..65, y=17..20)
        (64, 22, 9, 5, 1),   # Mid spire flare
        (60, 24, 6, 5, 2),   # Left spire bough tip (y=22..26)
        (65, 24, 6, 5, 0),   # Center spire hanging finger (y=22..26)
        (69, 24, 6, 5, 1),   # Right spire bough tip (y=22..26)
    ], shade_shift=0)
    # Reinforce crisp 2px conifer spire tip with open top-left F_LIT/F_HI
    c.rect(63, 17, 64, 18, F_LIT)
    c.rect(63, 19, 64, 20, F_HI)


def eliminate_single_pixel_orphans(c: PixelCanvas) -> None:
    """
    Deterministic craft cleanup: absorb any accidental 4-connected 1px color
    speckle into its most frequent same-family neighbor (or most frequent
    opaque neighbor), guaranteeing crisp 2-5px clusters and zero 1px hash noise.
    """
    ramps = [
        {hex_to_rgba(h) for h in [F_HI, F_LIT, F_MID, F_SHD, F_DP, F_INK]},
        {hex_to_rgba(h) for h in [B_HI, B_MID, B_SHD, B_INK]},
        {hex_to_rgba(h) for h in [S_HI, S_TOP, S_MID, S_SHD, S_INK]},
        {hex_to_rgba(h) for h in [M_STM, M_CAP, M_SHD]},
    ]

    def same_family(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
        return any((a in r and b in r) for r in ramps)

    for _ in range(8):
        changed = False
        visited = [[False] * c.w for _ in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                col = c.px[x, y]
                if col[3] == 0 or visited[y][x]:
                    continue
                q = deque([(x, y)])
                visited[y][x] = True
                comp = [(x, y)]
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < c.w and 0 <= ny < c.h and not visited[ny][nx]:
                            if c.px[nx, ny] == col:
                                visited[ny][nx] = True
                                q.append((nx, ny))
                                comp.append((nx, ny))
                if len(comp) == 1:
                    ox, oy = comp[0]
                    nbrs = []
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = ox + dx, oy + dy
                        if 0 <= nx < c.w and 0 <= ny < c.h and c.px[nx, ny][3] == 255:
                            nbrs.append(c.px[nx, ny])
                    if nbrs:
                        fam_nbrs = [n for n in nbrs if same_family(col, n)]
                        pool = fam_nbrs if fam_nbrs else nbrs
                        c.px[ox, oy] = Counter(pool).most_common(1)[0][0]
                        changed = True
        if not changed:
            break


def verify_palette_and_alpha(c: PixelCanvas) -> None:
    pal_data = json.loads(PALETTE_JSON.read_text(encoding="utf-8"))
    allowed = {hex_to_rgba(hx.lower()) for hx in pal_data["colors"]}
    for y in range(c.h):
        for x in range(c.w):
            rgba = c.px[x, y]
            if rgba[3] == 0:
                if rgba != (0, 0, 0, 0):
                    c.px[x, y] = (0, 0, 0, 0)
                continue
            assert rgba[3] == 255, f"Non-binary alpha at ({x},{y}): {rgba}"
            assert rgba[:3] != (0, 0, 0), f"Pure black forbidden at ({x},{y})"
            assert rgba in allowed, f"Off-palette color at ({x},{y}): {rgba}"


def main() -> None:
    canvas = PixelCanvas(W, H)
    draw_ground_and_base_shadow(canvas)
    draw_boulder_outcrop(canvas)
    draw_trunks_and_roots(canvas)
    draw_canopies(canvas)
    eliminate_single_pixel_orphans(canvas)
    verify_palette_and_alpha(canvas)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    canvas.img.save(OUT_PNG, format="PNG")
    print(f"Wrote {OUT_PNG} ({W}x{H})")


if __name__ == "__main__":
    main()
