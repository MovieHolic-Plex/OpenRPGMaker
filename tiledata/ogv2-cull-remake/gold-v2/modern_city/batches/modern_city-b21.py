#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b21 (10 items, hunter-gate palette).

Zero shared box34/framed_rect templates. Every item is individually sculpted in 3/4
top-down orthographic projection with distinct non-boxy silhouettes, upper-left lighting,
rich material grain/reflections, and grounded opaque contact shadows.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b21_out"


def _hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Canvas:
    """Minimal raw pixel canvas locked to hunter-gate ramps."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = color

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.pix[x, y] = color

    def span(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = color

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, vals in data["ramps"].items():
        ramps[k] = [_hex_rgba(v) for v in vals]
    return ramps


# ---------------------------------------------------------------------------
# 1. mc-in-r11-shop-flower-cooler (32x48) — 꽃 냉장 쇼케이스
# ---------------------------------------------------------------------------
def draw_flower_cooler(ramps: dict) -> Image.Image:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # Grounded contact shadow (bottom-right bias, stepped under leveling feet)
    cv.span(3, 45, 30, 46, c("ink", 0))
    cv.hline(4, 29, 47, c("ink", 0))
    cv.vline(30, 12, 45, c("ink", 0))

    # Top condenser turret & little wooden floral price chalkboard sitting on top
    # Condenser housing (raised center-left block y=1..4)
    cv.span(5, 2, 16, 4, c("steel", 3))
    cv.hline(5, 16, 1, c("steel", 1))
    cv.hline(6, 15, 2, c("steel", 5))
    for gx in (7, 9, 11, 13):
        cv.px(gx, 3, c("steel", 1))
    cv.px(15, 3, c("green", 4))  # condenser status LED

    # Tiny floral specials easel sign + bud vase on right of cooler roof (y=1..5)
    cv.span(21, 2, 26, 5, c("cha", 3))
    cv.span(22, 3, 25, 4, c("midori", 2))
    cv.px(22, 3, c("white", 6))
    cv.px(24, 4, c("pink", 4))

    # 3/4 Top plane of stainless commercial cooler (y=4..10, 6px deep top plane)
    cv.hline(3, 28, 4, c("steel", 1))
    cv.span(3, 5, 28, 9, c("steel", 4))
    cv.hline(3, 27, 5, c("steel", 6))
    cv.hline(4, 26, 6, c("steel", 5))
    cv.vline(2, 5, 10, c("steel", 1))
    cv.vline(29, 5, 10, c("steel", 0))
    # Brushed steel top seam & digital thermostat header strip
    cv.hline(2, 29, 10, c("steel", 6))  # overhanging cornice highlight
    cv.hline(2, 29, 11, c("steel", 2))
    cv.span(12, 11, 19, 12, c("kuro", 0))
    cv.px(14, 11, c("teal", 5))
    cv.px(15, 11, c("teal", 4))
    cv.px(17, 11, c("green", 4))

    # Main double-door cabinet body (y=12..39, x=2..29)
    cv.span(2, 12, 29, 39, c("steel", 1))
    cv.vline(2, 12, 39, c("steel", 0))
    cv.vline(3, 12, 39, c("steel", 4))
    cv.vline(28, 12, 39, c("steel", 3))
    cv.vline(29, 12, 39, c("steel", 0))
    # Side door hinge knuckles breaking straight vertical edges
    for hy in (15, 35):
        cv.vline(1, hy, hy + 2, c("steel", 3))
        cv.vline(30, hy, hy + 2, c("steel", 2))

    # Twin glass panes: left door (x=4..14, y=13..37), right door (x=17..27, y=13..37)
    for x0, x1 in ((4, 14), (17, 27)):
        cv.span(x0, 13, x1, 37, c("glass", 1))
        # Inner chilled backwall & LED top light wash
        cv.hline(x0, x1, 13, c("glass", 5))
        cv.hline(x0, x1, 14, c("glass", 3))
        cv.span(x0 + 1, 15, x1 - 1, 36, c("glass", 0))

    # Upper shelf inside cooler (y=24..25)
    cv.hline(4, 14, 24, c("steel", 5))
    cv.hline(17, 27, 24, c("steel", 5))
    cv.hline(4, 14, 25, c("glass", 2))
    cv.hline(17, 27, 25, c("glass", 2))

    # --- Upper tier flower buckets (lush rounded bouquets + compact 3px buckets) ---
    # Left upper 1: Crimson roses in white enamel bucket (x=5..8)
    cv.span(5, 21, 8, 23, c("white", 4))
    cv.vline(8, 21, 23, c("white", 2))
    cv.hline(5, 8, 21, c("white", 6))
    cv.span(5, 16, 8, 20, c("foliage", 2))
    cv.span(5, 16, 8, 19, c("foliage", 3))
    for rx, ry, ri in (
        (5, 16, 3), (6, 15, 5), (7, 15, 4), (8, 16, 3),
        (5, 18, 4), (6, 17, 5), (7, 18, 2), (8, 18, 4), (6, 19, 3),
    ):
        cv.px(rx, ry, c("red", ri))

    # Left upper 2: Pink tulips in galvanized bucket (x=10..13)
    cv.span(10, 21, 13, 23, c("steel", 4))
    cv.vline(13, 21, 23, c("steel", 2))
    cv.hline(10, 13, 21, c("steel", 6))
    cv.span(10, 17, 13, 20, c("green", 3))
    for tx, ty, ti in (
        (10, 16, 4), (11, 15, 5), (12, 16, 3), (13, 15, 5),
        (10, 18, 3), (11, 17, 4), (12, 18, 5), (13, 17, 3),
    ):
        cv.px(tx, ty, c("pink", ti))

    # Right upper 1: Golden sunflowers bucket (x=18..21)
    cv.span(18, 21, 21, 23, c("white", 4))
    cv.vline(21, 21, 23, c("white", 2))
    cv.hline(18, 21, 21, c("white", 6))
    cv.span(18, 16, 21, 20, c("foliage", 3))
    for sx, sy in ((19, 16), (20, 18)):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(sx + dx, sy + dy, c("orange", 5))
        cv.px(sx + 1, sy + 1, c("orange", 4))
        cv.px(sx, sy, c("cha", 1))

    # Right upper 2: Blue & white hydrangeas bucket (x=23..26)
    cv.span(23, 21, 26, 23, c("teal", 2))
    cv.hline(23, 26, 21, c("teal", 4))
    cv.span(23, 17, 26, 20, c("foliage", 3))
    for bx, by, bi in (
        (23, 16, 4), (24, 15, 5), (25, 16, 4), (26, 17, 3),
        (23, 18, 5), (25, 18, 5),
    ):
        cv.px(bx, by, c("blue", bi))
    cv.px(24, 17, c("white", 6))
    cv.px(26, 15, c("white", 5))

    # --- Lower tier larger flower buckets (y=26..36) ---
    cv.hline(4, 14, 36, c("steel", 4))
    cv.hline(17, 27, 36, c("steel", 4))

    # Lower left 1: Lush red rose dome (x=5..8)
    cv.span(5, 33, 8, 35, c("steel", 5))
    cv.vline(8, 33, 35, c("steel", 3))
    cv.hline(5, 8, 33, c("white", 6))
    cv.span(5, 27, 8, 32, c("foliage", 3))
    for rx, ry, ri in (
        (5, 27, 4), (6, 26, 5), (7, 27, 4), (8, 28, 3),
        (5, 29, 5), (6, 28, 3), (7, 29, 5), (8, 30, 2), (6, 30, 4),
    ):
        cv.px(rx, ry, c("red", ri))

    # Lower left 2: Orange/yellow tulips & marigolds (x=10..13)
    cv.span(10, 33, 13, 35, c("white", 5))
    cv.vline(13, 33, 35, c("white", 2))
    cv.span(10, 28, 13, 32, c("green", 3))
    for ox, oy, oi in (
        (10, 28, 5), (11, 27, 5), (12, 27, 4), (13, 28, 5),
        (10, 30, 4), (11, 29, 3), (12, 30, 5), (13, 30, 3),
    ):
        cv.px(ox, oy, c("orange", oi))

    # Lower right 1: Pink & white lilies bouquet (x=18..21)
    cv.span(18, 33, 21, 35, c("white", 4))
    cv.vline(21, 33, 35, c("white", 2))
    cv.span(18, 28, 21, 32, c("foliage", 4))
    for lx, ly, lr, li in (
        (18, 27, "pink", 4), (19, 26, "white", 6), (20, 27, "pink", 5), (21, 28, "white", 5),
        (18, 29, "white", 6), (19, 28, "pink", 3), (20, 29, "white", 6), (21, 30, "pink", 4),
    ):
        cv.px(lx, ly, c(lr, li))

    # Lower right 2: Big golden sunflowers bouquet (x=23..26)
    cv.span(23, 33, 26, 35, c("steel", 4))
    cv.vline(26, 33, 35, c("steel", 2))
    cv.span(23, 27, 26, 32, c("foliage", 3))
    for sx, sy in ((24, 27), (25, 30)):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(sx + dx, sy + dy, c("orange", 5))
        cv.px(sx, sy, c("cha", 1))
    cv.px(26, 27, c("orange", 4))

    # Center mullion & twin chrome door handles
    cv.span(15, 12, 16, 39, c("steel", 2))
    cv.vline(15, 12, 39, c("steel", 4))
    cv.vline(13, 22, 28, c("steel", 6))
    cv.vline(18, 22, 28, c("steel", 6))
    cv.px(13, 22, c("white", 6))
    cv.px(18, 22, c("white", 6))

    # Delicate frosted glass condensation mist framed at pane corners (keeps flower blooms crisp!)
    for fx, fy in (
        (4, 13), (5, 13), (4, 14), (14, 14),
        (4, 35), (4, 36), (5, 36), (13, 36), (14, 35),
        (17, 13), (18, 13), (17, 14), (27, 14),
        (17, 35), (17, 36), (18, 36), (26, 36), (27, 35),
    ):
        cv.px(fx, fy, c("glass", 6))
    cv.px(4, 15, c("white", 6))
    cv.px(17, 15, c("white", 6))

    # Lower compressor base & louvred intake grille (recessed slightly at bottom)
    cv.span(2, 39, 29, 44, c("kuro", 2))
    cv.hline(2, 29, 39, c("steel", 4))
    cv.vline(2, 39, 44, c("kuro", 0))
    cv.vline(29, 39, 44, c("kuro", 0))
    for ly in (41, 43):
        cv.hline(5, 22, ly, c("kuro", 0))
        cv.hline(5, 22, ly - 1, c("kuro", 3))
    # Drain cap & power badge on lower right
    cv.span(24, 41, 26, 42, c("steel", 4))
    # Sturdy leveling feet
    cv.span(4, 44, 6, 45, c("kuro", 1))
    cv.span(25, 44, 27, 45, c("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mc-in-r11-shop-stationery-rack (32x48) — 문구 진열대
# ---------------------------------------------------------------------------
def draw_stationery_rack(ramps: dict) -> Image.Image:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # Contact shadow
    cv.span(3, 45, 30, 46, c("ink", 0))
    cv.hline(4, 29, 47, c("ink", 0))

    # Top POP header sign + pen cup & tape cutter perched on top shelf (non-boxy skyline!)
    # Pastel header signboard ("STATIONERY" plaque, x=7..20, y=1..5)
    cv.span(7, 1, 20, 5, c("teal", 1))
    cv.span(8, 2, 19, 4, c("teal", 4))
    cv.hline(9, 18, 3, c("white", 6))
    cv.px(10, 3, c("pink", 3))
    cv.px(14, 3, c("orange", 4))
    # Small desktop tape dispenser on top right (x=22..26, y=3..6)
    cv.span(22, 4, 26, 6, c("pink", 3))
    cv.px(23, 3, c("orange", 5))
    cv.px(24, 4, c("white", 6))

    # Stepped wooden display gondola: narrower upper cabinet (x=4..27, y=5..19),
    # wider angled middle/lower tiers (x=2..29, y=20..36), storage drawer base (x=3..28, y=37..44)
    # 3/4 Top wood plane (y=5..10, 6px deep warm birch/cha wood with subtle grain)
    cv.hline(4, 27, 5, c("cha", 1))
    cv.span(4, 6, 27, 9, c("cha", 6))
    cv.hline(5, 26, 6, c("cha", 7))
    for gx, gy in ((8, 8), (9, 8), (15, 7), (16, 7), (21, 8)):
        cv.px(gx, gy, c("cha", 5))
    cv.hline(4, 27, 10, c("cha", 4))
    cv.vline(4, 5, 19, c("cha", 1))
    cv.vline(27, 5, 19, c("cha", 0))

    # Tier 1: Pen & marker cups + scissors/rulers shelf (y=11..19, x=5..26)
    cv.span(5, 11, 26, 18, c("cha", 2))
    cv.hline(5, 26, 11, c("cha", 1))  # eave shadow under top shelf
    # 4 colorful pen cups with bristling pens, rulers & scissors
    cups = [
        (6, "pink", [("blue", 4), ("orange", 5), ("white", 6)]),
        (11, "teal", [("red", 4), ("orange", 4), ("green", 4)]),
        (16, "blue", [("orange", 5), ("pink", 4), ("steel", 6)]),
        (21, "orange", [("teal", 4), ("navy", 3), ("red", 3)]),
    ]
    for cx, cup_r, nibs in cups:
        # Pen stems sticking up at varied heights
        cv.vline(cx, 12, 14, c(*nibs[0]))
        cv.vline(cx + 1, 11, 14, c(*nibs[1]))
        cv.vline(cx + 2, 12, 14, c(*nibs[2]))
        # Cylindrical cup
        cv.span(cx, 15, cx + 3, 18, c(cup_r, 3))
        cv.vline(cx, 15, 18, c(cup_r, 5))
        cv.vline(cx + 3, 15, 18, c(cup_r, 1))
    # Tier 1 front lip
    cv.hline(4, 27, 19, c("cha", 6))

    # Step outward to wider angled Tier 2 (x=2..29, y=20..28): Pastel notebook stacks
    cv.hline(2, 29, 20, c("cha", 5))
    cv.span(3, 21, 28, 27, c("cha", 2))
    cv.vline(2, 20, 37, c("cha", 1))
    cv.vline(29, 20, 37, c("cha", 0))

    # Tilted 3/4 pastel notebook stacks (4 stacks with white cover labels & elastic bands)
    nb_stacks = [
        (4, 8, "pink"),
        (10, 14, "teal"),
        (16, 20, "orange"),
        (22, 27, "blue"),
    ]
    for nx0, nx1, nr in nb_stacks:
        # Top angled cover face (4px tall)
        cv.span(nx0, 21, nx1, 24, c(nr, 4))
        cv.hline(nx0, nx1, 21, c(nr, 5))
        # White title sticker on cover
        cv.hline(nx0 + 1, nx1 - 1, 22, c("white", 6))
        # Stacked paper page edges + lower notebook spines
        cv.hline(nx0, nx1, 25, c("white", 5))
        cv.hline(nx0, nx1, 26, c(nr, 2))
        cv.hline(nx0, nx1, 27, c("white", 4))
    # Tier 2 wood lip + price tag strip
    cv.hline(2, 29, 28, c("cha", 7))
    for tx in (6, 12, 18, 24):
        cv.hline(tx, tx + 1, 28, c("white", 6))

    # Tier 3 (y=29..36, x=3..28): Masking tape rolls & vermilion stamp ink pads (인주)
    cv.span(3, 29, 28, 35, c("cha", 2))
    # Left half: Washi / masking tape rolls standing & flat (x=4..15)
    for rx, rr in ((4, "orange"), (7, "teal"), (10, "pink"), (13, "green")):
        cv.span(rx, 31, rx + 2, 34, c(rr, 4))
        cv.px(rx + 1, 32, c("cha", 1))  # hollow roll core
        cv.px(rx, 31, c(rr, 5))
    # Right half: Red vermilion stamp ink pads (인주, round open/closed cases x=17..27) + glue sticks
    # Open round ink pad showing bright vermilion pad + white porcelain rim
    cv.span(17, 31, 20, 34, c("white", 5))
    cv.span(18, 32, 19, 33, c("red", 3))
    cv.px(18, 32, c("red", 4))
    # Second red lacquer stamp case + upright wooden seal (도장)
    cv.span(22, 32, 24, 34, c("red", 2))
    cv.hline(22, 24, 32, c("red", 4))
    cv.vline(26, 30, 34, c("cha", 5))
    cv.px(26, 30, c("cha", 7))
    cv.px(27, 32, c("blue", 4))  # glue stick cap
    cv.vline(27, 33, 34, c("white", 5))

    # Tier 3 projecting counter rail
    cv.hline(2, 29, 36, c("cha", 6))
    cv.hline(2, 29, 37, c("cha", 3))

    # Lower storage drawer base (x=3..28, y=38..44) with twin drawers & recessed feet
    cv.span(3, 38, 28, 43, c("cha", 4))
    cv.vline(3, 38, 44, c("cha", 1))
    cv.vline(28, 38, 44, c("cha", 0))
    cv.span(5, 39, 14, 42, c("cha", 5))
    cv.span(17, 39, 26, 42, c("cha", 5))
    cv.hline(5, 14, 42, c("cha", 2))
    cv.hline(17, 26, 42, c("cha", 2))
    # Brass drawer pulls
    cv.hline(9, 10, 40, c("orange", 5))
    cv.hline(21, 22, 40, c("orange", 5))
    # Bottom skirt & corner feet (open gap in center y=44)
    cv.hline(3, 28, 43, c("cha", 1))
    cv.span(4, 44, 7, 45, c("cha", 2))
    cv.span(24, 44, 27, 45, c("cha", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 3. mc-in-r11-svc-salon-mirror (32x48) — 미용실 거울대
# ---------------------------------------------------------------------------
def draw_salon_mirror(ramps: dict) -> Image.Image:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # Grounded shadow under left cabinet, footrest, and right cubby
    cv.span(3, 45, 29, 46, c("ink", 0))
    cv.hline(11, 21, 44, c("ink", 0))

    # Upper arched vanity mirror (x=6..25, y=2..24) — distinct narrow arched top silhouette!
    # Arch crown (y=2..5)
    cv.hline(10, 21, 2, c("darkwood", 1))
    cv.hline(8, 23, 3, c("darkwood", 2))
    cv.hline(9, 22, 3, c("cha", 5))
    cv.hline(7, 24, 4, c("darkwood", 1))
    cv.hline(8, 23, 4, c("cha", 6))
    # Main mirror wood/brass frame (x=6..25, y=5..24)
    cv.span(6, 5, 25, 24, c("darkwood", 2))
    cv.vline(6, 5, 24, c("darkwood", 1))
    cv.vline(25, 5, 24, c("darkwood", 0))
    cv.vline(7, 5, 24, c("cha", 5))
    cv.vline(24, 5, 24, c("cha", 3))

    # Reflective mirror glass interior (x=8..23, y=5..23)
    cv.span(8, 5, 23, 23, c("glass", 3))
    cv.span(9, 5, 22, 10, c("glass", 4))
    # Subtle salon interior reflection (pendant lamp + chair back silhouette)
    cv.span(14, 7, 17, 8, c("orange", 5))
    cv.vline(15, 5, 6, c("glass", 2))
    cv.span(12, 18, 19, 23, c("glass", 2))
    cv.hline(13, 18, 18, c("glass", 1))
    # Crisp diagonal mirror gleam lines
    cv.line(9, 13, 16, 6, c("white", 6))
    cv.line(10, 14, 17, 7, c("glass", 6))
    cv.line(16, 21, 21, 16, c("glass", 6))

    # Hollywood vanity LED bulbs along left & right frame rails
    for by in (6, 10, 14, 18, 22):
        cv.px(7, by, c("orange", 5))
        cv.px(24, by, c("orange", 5))
    cv.px(12, 3, c("orange", 5))
    cv.px(19, 3, c("orange", 5))

    # Projecting 3/4 Styling Counter Shelf (x=2..28, y=24..32 — 6px deep cool stone top so chrome scissors & comb pop!)
    cv.hline(2, 28, 24, c("darkwood", 1))
    cv.span(2, 25, 28, 29, c("concrete", 3))
    cv.hline(3, 27, 25, c("concrete", 5))
    cv.hline(3, 27, 29, c("concrete", 5))
    for mx, my in ((6, 27), (14, 26), (20, 28)):
        cv.px(mx, my, c("concrete", 4))
    cv.vline(2, 25, 32, c("darkwood", 1))
    cv.vline(28, 25, 32, c("darkwood", 0))
    # Front thick walnut counter fascia (y=30..32)
    cv.hline(2, 28, 30, c("cha", 6))
    cv.hline(2, 28, 31, c("cha", 3))
    cv.hline(2, 28, 32, c("darkwood", 1))

    # --- Salon tools arranged on the 3/4 counter top! ---
    # 1) Tall aerosol hairspray & pump serum bottles on left (x=4..8, y=20..27)
    cv.span(4, 22, 5, 27, c("teal", 4))
    cv.vline(5, 22, 27, c("teal", 2))
    cv.px(4, 21, c("white", 6))
    cv.span(7, 23, 8, 27, c("pink", 4))
    cv.px(7, 22, c("kuro", 2))

    # 2) Silver barber scissors lying diagonally on counter (x=10..15, y=26..28)
    cv.px(10, 26, c("steel", 2))  # finger ring 1
    cv.px(10, 28, c("steel", 2))  # finger ring 2
    cv.px(11, 27, c("white", 6))  # bright pivot screw
    cv.hline(12, 15, 26, c("white", 6))  # upper gleaming blade
    cv.hline(12, 14, 28, c("steel", 6))  # lower gleaming blade

    # 3) Fine-tooth styling comb & round brush (x=17..26, y=26..28)
    cv.hline(17, 21, 27, c("pink", 4))
    for tx in (17, 19, 21):
        cv.px(tx, 28, c("pink", 5))
    # Round blow-dry brush
    cv.hline(23, 25, 27, c("kuro", 1))
    cv.px(24, 26, c("kuro", 3))
    cv.px(26, 27, c("cha", 6))

    # 4) Side-holstered Hair Dryer hanging on right bracket (x=28..31, y=27..35 — great silhouette break!)
    cv.px(29, 28, c("steel", 4))  # chrome holster ring
    cv.span(28, 29, 30, 31, c("red", 3))  # dryer barrel
    cv.px(29, 29, c("red", 5))
    cv.px(31, 30, c("kuro", 1))  # concentrator nozzle pointing right
    cv.vline(29, 32, 34, c("kuro", 2))  # pistol grip handle
    cv.px(28, 35, c("kuro", 1))  # looped power cord
    cv.px(27, 36, c("kuro", 1))

    # Lower console structure (y=33..45):
    # Left tool drawer pedestal (x=3..10) + Open knee bay with chrome footrest (x=11..19) + Right towel cubby (x=20..27)
    # Left drawer pedestal
    cv.span(3, 33, 10, 44, c("darkwood", 2))
    cv.vline(3, 33, 45, c("darkwood", 1))
    cv.vline(10, 33, 45, c("darkwood", 0))
    for dy in (34, 38, 41):
        cv.span(4, dy, 9, dy + 2, c("cha", 3))
        cv.hline(6, 7, dy + 1, c("steel", 6))

    # Center open knee recess + chrome U-shaped salon footrest bar on floor
    cv.span(11, 33, 19, 36, c("darkwood", 0))
    cv.vline(13, 40, 43, c("steel", 3))
    cv.vline(17, 40, 43, c("steel", 3))
    cv.hline(12, 18, 43, c("steel", 6))
    cv.hline(12, 18, 44, c("steel", 2))

    # Right open cubby holding rolled white salon towels
    cv.span(20, 33, 27, 44, c("darkwood", 2))
    cv.vline(20, 33, 45, c("darkwood", 1))
    cv.vline(27, 33, 45, c("darkwood", 0))
    cv.span(21, 34, 26, 42, c("darkwood", 0))
    cv.hline(21, 26, 38, c("cha", 3))
    # Rolled towels on two shelves
    for tx in (21, 24):
        cv.span(tx, 35, tx + 1, 37, c("white", 5))
        cv.px(tx, 35, c("white", 6))
        cv.span(tx, 39, tx + 1, 41, c("teal", 5))
        cv.px(tx, 39, c("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 4. mc-in-r11-tr-bus-bay (32x48) — 버스 승강장 쉼터(2×2)
# ---------------------------------------------------------------------------
def draw_bus_bay(ramps: dict) -> Image.Image:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # Grounded platform apron & contact shadow
    cv.span(1, 45, 30, 46, c("ink", 0))
    cv.span(1, 36, 29, 44, c("pavement", 2))
    cv.hline(2, 28, 36, c("pavement", 3))

    # Front platform curb with bold yellow safety bumper / tactile hazard strip (y=42..44)
    cv.span(1, 42, 29, 43, c("orange", 5))
    cv.hline(1, 29, 44, c("orange", 3))
    for hx in range(2, 29, 4):
        cv.px(hx, 42, c("kuro", 1))
        cv.px(hx + 1, 43, c("kuro", 1))

    # Tall Transit Route Sign Totem standing on right side (x=25..30, y=2..41 — asymmetric architectural silhouette!)
    cv.span(25, 2, 30, 41, c("steel", 1))
    cv.hline(26, 29, 2, c("steel", 5))  # 3/4 top cap of pylon
    cv.hline(26, 29, 3, c("steel", 6))
    # Blue bus pictogram header badge (y=5..10)
    cv.span(26, 5, 29, 10, c("blue", 3))
    cv.span(27, 6, 28, 8, c("white", 6))  # mini bus icon front
    cv.px(27, 7, c("blue", 2))
    cv.px(28, 7, c("blue", 2))
    cv.px(27, 9, c("orange", 5))
    cv.px(28, 9, c("orange", 5))
    # Route color bands (green, red, blue lines) + digital arrival LED
    cv.span(26, 12, 29, 14, c("kuro", 0))
    cv.px(27, 13, c("orange", 5))
    cv.px(28, 13, c("green", 4))
    cv.span(26, 16, 29, 28, c("white", 5))
    cv.hline(26, 29, 17, c("green", 3))
    cv.hline(26, 29, 20, c("blue", 4))
    cv.hline(26, 29, 23, c("red", 3))
    cv.hline(26, 29, 26, c("orange", 4))
    cv.span(26, 29, 29, 40, c("steel", 3))
    cv.vline(26, 29, 40, c("steel", 4))

    # 3/4 Glass & Steel Canopy Roof over shelter (x=1..25, y=4..14 — 8px deep 3/4 pitched glass roof!)
    cv.hline(2, 24, 4, c("steel", 2))
    cv.span(1, 5, 24, 11, c("glass", 4))
    cv.hline(2, 24, 5, c("glass", 6))
    cv.hline(2, 24, 6, c("glass", 5))
    # Structural roof ribs across the glass top plane
    for rx in (2, 9, 16, 23):
        cv.vline(rx, 5, 11, c("steel", 4))
        cv.px(rx + 1, 5, c("steel", 6))
    # Diagonal sky highlight across glass roof panels
    cv.line(4, 10, 7, 7, c("white", 6))
    cv.line(11, 10, 14, 7, c("white", 6))
    cv.line(18, 10, 21, 7, c("glass", 6))
    # Front cantilevered aluminum fascia beam + eave shadow
    cv.hline(1, 25, 12, c("steel", 6))
    cv.hline(1, 25, 13, c("steel", 3))
    cv.hline(2, 24, 14, c("steel", 0))

    # Rear glass windscreen & steel support columns (x=2..24, y=15..36)
    cv.span(3, 15, 23, 34, c("glass", 2))
    cv.hline(3, 23, 15, c("glass", 1))
    # Steel vertical pillars
    for px_x in (2, 13, 23):
        cv.vline(px_x, 14, 38, c("steel", 2))
        cv.vline(px_x + 1, 14, 38, c("steel", 4))

    # Illuminated transit route map & timetable case mounted on left glass bay (x=4..12, y=17..27)
    cv.span(4, 17, 12, 27, c("steel", 1))
    cv.span(5, 18, 11, 26, c("white", 5))
    cv.hline(5, 11, 18, c("blue", 3))  # map header
    cv.line(6, 24, 9, 21, c("green", 3))
    cv.line(7, 21, 10, 24, c("red", 3))
    cv.px(8, 22, c("orange", 4))

    # Right glass bay reflection
    cv.line(16, 25, 20, 21, c("glass", 5))
    cv.line(17, 26, 21, 22, c("glass", 4))

    # 3/4 Slatted Wooden/Steel Waiting Bench inside shelter (x=4..22, y=28..39)
    # Backrest wood slats (y=28..29) + 1px open air gap showing dark frame at y=30
    cv.hline(5, 21, 28, c("cha", 6))
    cv.hline(5, 21, 29, c("cha", 4))
    cv.vline(6, 28, 30, c("kuro", 1))
    cv.vline(20, 28, 30, c("kuro", 1))
    # 3/4 horizontal seat plane (4px deep: y=31..34) + 1px front lip (y=35) + cast-iron armrests
    cv.span(4, 31, 22, 34, c("cha", 5))
    cv.hline(5, 21, 31, c("cha", 7))
    cv.hline(5, 21, 33, c("cha", 3))  # wood slat gap
    cv.hline(4, 22, 35, c("cha", 2))
    cv.vline(4, 30, 35, c("kuro", 2))   # left armrest loop
    cv.vline(22, 30, 35, c("kuro", 1))  # right armrest loop
    # Cast-iron bench legs + shadow on platform
    cv.span(5, 36, 21, 39, c("pavement", 0))
    for lx in (5, 13, 21):
        cv.vline(lx, 36, 39, c("kuro", 1))
        cv.px(lx + 1, 36, c("steel", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mc-in-r11-tr-fuel-pump (32x48) — 주유기 섬(2×2)
# ---------------------------------------------------------------------------
def draw_fuel_pump(ramps: dict) -> Image.Image:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # Grounded contact shadow around rounded concrete island
    cv.hline(3, 29, 46, c("ink", 0))
    cv.span(2, 44, 30, 45, c("ink", 0))

    # Raised Concrete Fuel Island Base (chamfered pill shape x=1..30, y=34..44)
    cv.span(3, 34, 28, 41, c("concrete", 4))
    cv.span(2, 35, 29, 40, c("concrete", 4))
    cv.span(1, 36, 30, 39, c("concrete", 3))
    cv.hline(4, 27, 34, c("concrete", 2))
    cv.hline(4, 27, 35, c("concrete", 5))
    # Front 3/4 vertical concrete curb face (y=41..44) with yellow-black caution paint marks
    cv.span(2, 41, 29, 43, c("concrete", 2))
    cv.hline(3, 28, 41, c("concrete", 6))
    cv.hline(3, 28, 44, c("concrete", 0))

    # Yellow Protective Steel Bollards flanking left (x=2..5) & right (x=26..29) ends!
    for bx in (2, 26):
        # Shadow on island concrete
        cv.span(bx + 1, 38, bx + 4, 39, c("concrete", 1))
        # Cylindrical shaft (y=26..38)
        cv.span(bx, 26, bx + 3, 38, c("orange", 4))
        cv.vline(bx, 26, 38, c("orange", 3))
        cv.vline(bx + 1, 26, 38, c("orange", 5))
        cv.vline(bx + 3, 26, 38, c("orange", 1))
        # Dark hazard band around bollard
        cv.hline(bx, bx + 3, 30, c("kuro", 1))
        cv.hline(bx, bx + 3, 31, c("kuro", 0))
        # 3/4 Elliptical dome top cap (y=24..26)
        cv.hline(bx + 1, bx + 2, 24, c("orange", 5))
        cv.hline(bx, bx + 3, 25, c("orange", 5))
        cv.px(bx + 1, 25, c("white", 6))

    # Twin Red-and-White Fuel Dispensers side by side:
    # Pump A (left: x=7..14, y=6..38) & Pump B (right: x=17..24, y=6..38)
    for idx, px0 in enumerate((7, 17)):
        px1 = px0 + 7
        # Overhead rounded red brand header & 5px 3/4 top plane (y=6..12)
        cv.hline(px0 + 1, px1 - 1, 6, c("red", 1))
        cv.span(px0, 7, px1, 10, c("red", 3))
        cv.hline(px0 + 1, px1 - 1, 7, c("red", 5))
        cv.hline(px0, px1, 8, c("red", 4))
        cv.hline(px0 + 2, px1 - 2, 10, c("white", 6))  # crisp white gas brand badge on crown
        cv.hline(px0, px1, 11, c("red", 5))  # front top edge
        cv.hline(px0, px1, 12, c("red", 1))  # eave shadow

        # Upper white meter cabinet (y=13..24)
        cv.span(px0, 13, px1, 24, c("white", 5))
        cv.vline(px0, 13, 24, c("white", 6))
        cv.vline(px1, 13, 24, c("white", 2))

        # Digital price/volume LCD display window (y=14..18)
        cv.span(px0 + 1, 14, px1 - 1, 18, c("kuro", 0))
        cv.hline(px0 + 2, px1 - 2, 15, c("orange", 5))  # price digits
        cv.hline(px0 + 2, px1 - 3, 17, c("teal", 5))    # liter digits

        # Octane / Fuel grade selector badges (y=20..22)
        if idx == 0:
            # Gasoline pump: Red & Orange grade pads
            cv.span(px0 + 1, 20, px0 + 3, 22, c("red", 3))
            cv.span(px0 + 4, 20, px0 + 6, 22, c("orange", 4))
        else:
            # Diesel / Premium pump: Green & Blue grade pads
            cv.span(px0 + 1, 20, px0 + 3, 22, c("green", 3))
            cv.span(px0 + 4, 20, px0 + 6, 22, c("blue", 3))
        cv.hline(px0 + 1, px1 - 1, 23, c("steel", 3))

        # Lower red dispenser skirt (y=25..38)
        cv.span(px0, 25, px1, 37, c("red", 3))
        cv.vline(px0, 25, 37, c("red", 4))
        cv.vline(px1, 25, 37, c("red", 1))
        cv.hline(px0, px1, 25, c("white", 6))  # crisp white trim stripe
        cv.hline(px0, px1, 26, c("red", 4))
        # Recessed lower inspection panel
        cv.span(px0 + 2, 29, px1 - 2, 35, c("red", 2))
        cv.hline(px0 + 2, px1 - 2, 29, c("red", 1))
        # Dark steel plinth mounting flange on concrete
        cv.hline(px0, px1, 38, c("kuro", 1))

    # Nozzle holsters & looping black rubber fuel hoses on outer/inner flanks!
    # Left pump nozzle & curved hose (x=5..7, y=18..34)
    cv.span(6, 20, 7, 23, c("kuro", 2))
    cv.px(6, 19, c("red", 4))  # nozzle handle grip
    cv.vline(5, 22, 32, c("kuro", 0))
    cv.px(6, 33, c("kuro", 0))
    cv.vline(6, 13, 18, c("kuro", 1))  # high-hang hose retraction mast

    # Center gap between twin pumps (x=15..16): hose + small blue wiper-bucket/trash bin
    cv.vline(15, 20, 32, c("kuro", 0))
    cv.px(15, 19, c("orange", 4))
    cv.span(15, 33, 16, 37, c("blue", 3))
    cv.hline(15, 16, 33, c("white", 5))

    # Right pump nozzle & curved hose (x=24..25, y=18..34)
    cv.span(24, 20, 25, 23, c("kuro", 2))
    cv.px(25, 19, c("green", 4))  # green diesel nozzle grip
    cv.vline(25, 23, 32, c("kuro", 0))
    cv.px(24, 33, c("kuro", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mc-in-r11-train-cab-front-w (32x128) — 운전실 앞면(서향 유리·제어대)
# ---------------------------------------------------------------------------
def draw_train_cab_front_w(ramps: dict) -> Image.Image:
    cv = Canvas(32, 128, ramps)
    c = cv.c

    # Aerodynamic West-facing (-x) train nose profile!
    # Left nose contour curves smoothly inward at top (y=2..22) and bottom (y=106..126),
    # reaching x=1 along the panoramic central windshield (y=24..104).
    def nose_x(y: int) -> int:
        if y < 8:
            return 7 - (y - 2) // 2
        if y < 18:
            return 4 - (y - 8) // 4
        if y < 26:
            return 2
        if y <= 102:
            return 1
        if y < 112:
            return 2 + (y - 102) // 4
        return min(7, 4 + (y - 112) // 4)

    # 1) Ribbed cab interior floor on east half (x=14..31, y=22..114)
    for y in range(22, 115):
        nx = nose_x(y)
        cv.hline(nx + 8, 31, y, c("asphalt", 1 if y % 3 == 0 else 2))
    # Yellow-orange cab threshold warning stripe along eastern boundary (x=30..31)
    for y in range(24, 112):
        cv.px(30, y, c("orange", 4 if (y // 3) % 2 == 0 else 2))
        cv.px(31, y, c("asphalt", 0))

    # 2) North Cab Wall / Upper Bulkhead (y=2..26, 3/4 top-down architectural cutaway)
    # 3/4 Top structural roof/wall cap (y=2..9)
    for y in range(2, 10):
        nx = nose_x(y)
        tone = 5 if y in (3, 4) else (6 if y == 9 else 4)
        cv.hline(nx, 31, y, c("steel", tone))
        cv.px(nx, y, c("steel", 1))
    cv.hline(6, 31, 2, c("steel", 1))
    # Headlight/destination housing bump at northwest nose corner
    cv.span(3, 10, 6, 15, c("orange", 5))
    cv.vline(2, 10, 15, c("steel", 1))

    # Interior face of North Cab Wall (y=10..25, x=6..31)
    cv.span(6, 10, 31, 25, c("coolwhite", 2))
    cv.hline(6, 31, 10, c("steel", 1))  # eave shadow under wall cap
    cv.hline(7, 31, 25, c("steel", 1))  # baseboard
    # North cab side window (x=8..17, y=12..20) showing dark tunnel motion streaks
    cv.span(8, 12, 17, 20, c("kuro", 1))
    cv.span(9, 13, 16, 19, c("glass", 1))
    cv.hline(10, 15, 15, c("orange", 4))  # passing tunnel light streak
    cv.line(10, 18, 13, 15, c("glass", 5))
    # Breaker panel & timetable clipboard on north wall (x=19..29, y=12..22)
    cv.span(19, 12, 24, 21, c("steel", 2))
    cv.px(20, 14, c("green", 4))
    cv.px(22, 14, c("green", 4))
    cv.px(20, 16, c("orange", 5))
    cv.px(22, 16, c("red", 4))
    # Timetable clipboard
    cv.span(26, 13, 29, 20, c("white", 5))
    cv.hline(26, 29, 13, c("cha", 4))
    cv.hline(27, 28, 15, c("steel", 3))
    cv.hline(27, 28, 17, c("steel", 3))

    # 3) Panoramic West-Facing Front Windshield (x=1..13, y=22..106)
    # Heavy aerodynamic front nose shell & panoramic tinted glass frame
    for y in range(22, 107):
        nx = nose_x(y)
        cv.px(nx, y, c("steel", 1))
        cv.px(nx + 1, y, c("steel", 4))
        cv.hline(nx + 2, 12, y, c("glass", 1))  # dark blue-tinted panoramic cab windshield
        cv.px(13, y, c("kuro", 1))

    # --- Scene visible through the West Windshield: Tracks converging into a Tunnel Portal! ---
    # Upper glass (y=25..58): concrete tunnel portal headwall & arched tunnel mouth!
    cv.span(3, 26, 12, 46, c("glass", 2))       # night sky / elevated cut above tunnel portal
    cv.hline(4, 11, 30, c("glass", 4))          # distant night clouds / glass sheen
    # Concrete tunnel portal facade (y=38..68, x=3..12) with dark rounded tunnel arch inside!
    cv.span(3, 39, 12, 68, c("concrete", 2))
    cv.hline(3, 12, 39, c("concrete", 4))       # portal coping cornice
    # Dark rounded tunnel mouth arch (x=4..10, y=45..69) where tracks enter!
    cv.span(5, 45, 9, 47, c("ink", 0))
    cv.span(4, 48, 10, 69, c("ink", 0))
    # Concrete arch ring highlight around tunnel mouth
    cv.hline(5, 9, 44, c("concrete", 4))
    cv.vline(3, 48, 67, c("concrete", 3))
    cv.vline(11, 48, 67, c("concrete", 1))
    # Tunnel interior ceiling lights receding deeper into tunnel + green railway signal!
    cv.px(7, 49, c("coolwhite", 5))
    cv.px(6, 53, c("coolwhite", 4))
    cv.px(5, 57, c("coolwhite", 3))
    cv.px(4, 51, c("green", 5))                 # green aspect block signal inside portal
    cv.px(4, 52, c("orange", 5))

    # Lower/mid glass (y=68..103): Gravel track ballast bed + sleepers + twin steel rails
    # converging from bottom-right foreground up-and-westward into the dark tunnel mouth!
    cv.span(3, 69, 12, 103, c("pavement", 0))
    # Horizontal/angled sleepers across track bed
    for sy, sx0, sx1 in ((72, 5, 9), (77, 5, 10), (83, 6, 11), (89, 6, 12), (95, 7, 12), (100, 8, 12)):
        cv.hline(sx0, sx1, sy, c("pavement", 2))
    # Left/West rail & Right/East rail converging smoothly into tunnel arch at (5,64) and (8,64)!
    cv.line(9, 102, 5, 64, c("steel", 6))
    cv.line(8, 102, 4, 65, c("steel", 3))
    cv.line(12, 98, 8, 64, c("white", 6))
    cv.line(12, 95, 7, 65, c("steel", 4))

    # Slim structural windshield mullion bars + parked wiper blades & crisp diagonal glass glint
    for my in (37, 86):
        cv.hline(2, 13, my, c("kuro", 2))
    cv.line(4, 34, 9, 29, c("glass", 5))
    cv.line(4, 94, 8, 90, c("glass", 5))
    cv.line(11, 61, 8, 56, c("kuro", 3))        # upper wiper blade

    # 4) Wrap-Around Driver's Control Desk (제어대, x=11..23, y=28..102) facing West!
    # Glare-shield hood top surface (x=11..15, y=29..101)
    cv.span(11, 29, 15, 101, c("kuro", 2))
    cv.vline(11, 29, 101, c("kuro", 4))
    cv.vline(15, 29, 101, c("kuro", 0))

    # Sloped 3/4 Instrument Console Deck (x=16..22, y=28..102 — brushed steel/light grey console)
    cv.span(16, 28, 22, 102, c("steel", 4))
    cv.vline(16, 28, 102, c("steel", 5))
    cv.vline(22, 28, 102, c("steel", 2))
    cv.vline(23, 30, 100, c("kuro", 0))  # console shadow onto floor/knee bay
    # L-curved north & south wing extensions of control desk (x=22..26)
    cv.span(16, 28, 25, 36, c("steel", 4))
    cv.hline(16, 25, 28, c("steel", 6))
    cv.span(16, 94, 25, 102, c("steel", 3))
    cv.hline(16, 25, 102, c("kuro", 0))

    # --- Console Instruments (facing driver on the East side, looking West): ---
    # A) Dual ATS / TCMS Monitors (north wing y=31..43 & upper-center y=46..56)
    # Monitor 1: ATS block & speed curve screen
    cv.span(16, 31, 21, 42, c("kuro", 0))
    cv.span(17, 32, 20, 41, c("glass", 1))
    cv.vline(18, 33, 40, c("teal", 5))     # track block bar
    cv.px(19, 34, c("green", 5))           # ATS normal lamp
    cv.px(19, 37, c("orange", 5))          # speed limit marker
    cv.px(17, 32, c("white", 6))

    # Monitor 2: Train status & car occupancy LCD
    cv.span(16, 45, 21, 55, c("kuro", 0))
    cv.span(17, 46, 20, 54, c("blue", 1))
    cv.hline(17, 20, 48, c("glass", 5))
    cv.hline(17, 19, 51, c("green", 4))
    cv.px(20, 52, c("orange", 4))

    # B) Analog Speedometer & Brake Air-Pressure Dials (center y=58..69, directly ahead of seat!)
    # Large white speedometer dial
    cv.span(17, 58, 20, 62, c("white", 6))
    cv.px(18, 60, c("red", 3))  # red speed needle
    cv.px(19, 59, c("red", 4))
    # Twin pressure gauges
    cv.span(17, 64, 18, 66, c("white", 5))
    cv.px(18, 65, c("red", 3))
    cv.span(19, 64, 20, 66, c("white", 5))
    cv.px(20, 65, c("green", 3))
    # Pilot indicator lamps row
    cv.px(21, 59, c("green", 4))
    cv.px(21, 61, c("green", 4))
    cv.px(21, 63, c("orange", 5))
    cv.px(21, 65, c("red", 4))

    # C) Mascon (Master Controller) T-Handle & Brake Lever Quadrants (마스콘 손잡이!)
    # Left-hand Power/Mascon T-handle (driver's left = south side when facing West! y=71..81)
    cv.span(17, 71, 21, 80, c("kuro", 1))   # notched quadrant gate
    cv.vline(19, 72, 79, c("steel", 5))     # chrome lever slot
    # T-bar horizontal grip + shaft
    cv.span(20, 74, 22, 77, c("kuro", 0))
    cv.vline(21, 74, 77, c("kuro", 3))
    cv.hline(18, 20, 75, c("steel", 6))

    # Right-hand Brake Handle & Red Emergency Brake Mushroom Button (y=83..92)
    cv.span(17, 83, 21, 90, c("kuro", 1))
    cv.hline(18, 21, 86, c("steel", 6))     # chrome brake lever
    cv.span(21, 85, 22, 87, c("cha", 4))    # wooden/resin brake grip
    # Red EB mushroom button + yellow horn button
    cv.span(18, 93, 20, 95, c("red", 4))
    cv.px(18, 93, c("red", 5))
    cv.span(22, 96, 23, 97, c("orange", 5))
    # Train radio handset on south wing (x=22..24, y=99..101)
    cv.hline(21, 24, 99, c("kuro", 1))

    # 5) Ergonomic Driver's Pedestal Seat (x=24..30, y=58..76, facing West toward console!)
    # Seat shadow & steel pedestal base
    cv.span(24, 74, 30, 77, c("ink", 0))
    cv.span(26, 72, 28, 75, c("steel", 2))
    # 3/4 Seat cushion (x=24..28, y=61..72)
    cv.span(24, 61, 28, 72, c("navy", 3))
    cv.hline(24, 28, 61, c("navy", 5))
    cv.vline(24, 61, 72, c("navy", 4))
    # High contoured backrest + headrest on east edge (x=28..30, y=58..73)
    cv.span(28, 58, 30, 73, c("navy", 2))
    cv.vline(28, 58, 73, c("navy", 5))
    cv.vline(30, 58, 73, c("navy", 0))
    # Fold-down armrests (north y=60, south y=72)
    cv.hline(24, 28, 60, c("kuro", 2))
    cv.hline(24, 28, 72, c("kuro", 1))

    # 6) South Cab Lower Bulkhead Wall & Fire Extinguisher Niche (y=106..126)
    # 3/4 Top plane of south cab wall (y=106..113, 7px deep)
    for y in range(106, 114):
        nx = nose_x(y)
        tone = 6 if y in (107, 113) else 4
        cv.hline(nx, 31, y, c("steel", tone))
        cv.px(nx, y, c("steel", 1))
    cv.hline(2, 31, 106, c("steel", 1))

    # Front exterior/cutaway south face (y=114..125)
    for y in range(114, 126):
        nx = nose_x(y)
        cv.hline(nx, 31, y, c("steel", 2 if y > 121 else 3))
        cv.px(nx, y, c("steel", 0))
    cv.hline(5, 31, 114, c("steel", 1))
    # Blue commuter train livery stripe across exterior nose flank!
    cv.hline(5, 22, 118, c("blue", 4))
    cv.hline(5, 22, 119, c("blue", 3))
    cv.hline(6, 22, 120, c("white", 6))
    # Red fire extinguisher mounted in cab corner niche (x=25..28, y=115..123)
    cv.span(24, 115, 29, 124, c("kuro", 1))
    cv.span(25, 117, 27, 123, c("red", 3))
    cv.vline(25, 117, 123, c("red", 4))
    cv.px(26, 116, c("steel", 5))
    cv.hline(25, 27, 120, c("white", 5))

    # Grounded contact shadow at bottom (y=125..127)
    cv.hline(6, 31, 125, c("steel", 0))
    cv.span(7, 126, 31, 127, c("ink", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 7. mc-in-r11-school-blackboard (48x32) — 칠판(3칸)
# ---------------------------------------------------------------------------
def draw_school_blackboard(ramps: dict) -> Image.Image:
    cv = Canvas(48, 32, ramps)
    c = cv.c

    # Wall drop shadow under projecting chalk tray & chalk-dust box
    cv.hline(3, 46, 29, c("ink", 0))
    cv.hline(40, 46, 30, c("ink", 0))
    cv.vline(46, 7, 29, c("ink", 0))

    # Classic octagonal/round school wall clock perched above top center frame (x=21..26, y=0..5)
    # Breaks rectangular silhouette & screams "classroom"!
    cv.span(22, 0, 25, 5, c("darkwood", 2))
    cv.span(21, 1, 26, 4, c("cha", 3))
    cv.span(22, 1, 25, 4, c("white", 6))
    cv.px(23, 2, c("kuro", 1))  # clock hands (10:10 / 2:00)
    cv.px(23, 1, c("kuro", 1))
    cv.px(24, 2, c("red", 3))

    # Small PA speaker box mounted at top-left of frame (x=5..9, y=2..4)
    cv.span(5, 2, 9, 4, c("coolwhite", 3))
    cv.hline(5, 9, 2, c("coolwhite", 5))
    cv.px(6, 3, c("steel", 2))
    cv.px(8, 3, c("steel", 2))

    # 3/4 Top Wooden Frame Cornice (x=2..45, y=3..8 — 5px deep 3/4 top wood ledge with wood grain!)
    cv.hline(2, 20, 3, c("darkwood", 1))
    cv.hline(27, 45, 3, c("darkwood", 1))
    cv.span(2, 4, 20, 7, c("cha", 5))
    cv.span(27, 4, 45, 7, c("cha", 5))
    cv.hline(3, 20, 4, c("cha", 7))
    cv.hline(27, 44, 4, c("cha", 7))
    for gx, gy in ((11, 6), (12, 6), (33, 5), (34, 5), (40, 6)):
        cv.px(gx, gy, c("cha", 4))
    cv.hline(2, 45, 8, c("cha", 3))  # front bevel of upper wood frame

    # Left & Right vertical wooden frame stiles (x=2..4 and x=43..45, y=5..25)
    cv.span(2, 8, 4, 25, c("cha", 4))
    cv.vline(2, 5, 25, c("darkwood", 1))
    cv.vline(4, 8, 24, c("darkwood", 2))
    cv.span(43, 8, 45, 25, c("cha", 3))
    cv.vline(43, 8, 24, c("cha", 5))
    cv.vline(45, 5, 25, c("darkwood", 0))

    # Deep Green Slate Chalkboard Surface (x=5..42, y=9..23)
    cv.span(5, 9, 42, 23, c("midori", 2))
    cv.hline(5, 42, 9, c("midori", 0))   # 1px cornice overhang shadow on slate
    cv.vline(5, 9, 23, c("midori", 1))
    # Subtle dusty erased chalk clouds on central slate
    cv.span(16, 12, 26, 17, c("midori", 3))
    cv.span(19, 14, 24, 16, c("midori", 4))
    cv.span(8, 15, 13, 19, c("midori", 3))

    # --- Crisp Chalk Writing & Diagrams on the Board ---
    # 1) Left section (x=7..15): Geometry right-triangle + coordinate axes
    cv.vline(7, 12, 20, c("white", 4))
    cv.hline(7, 15, 20, c("white", 4))
    cv.line(8, 19, 13, 13, c("orange", 5))  # yellow chalk hypotenuse
    cv.vline(13, 13, 19, c("white", 6))
    cv.px(12, 19, c("pink", 4))             # right-angle mark

    # 2) Center section (x=17..32): Title box + chalk equations / text lines
    cv.hline(18, 28, 11, c("pink", 5))      # pink chalk header underline
    for cx in (19, 21, 24, 26, 28):
        cv.px(cx, 10, c("white", 6))
    # Chalk handwriting lines
    cv.hline(17, 22, 14, c("white", 6))
    cv.px(24, 14, c("orange", 5))
    cv.hline(26, 30, 14, c("white", 5))

    cv.hline(17, 20, 17, c("white", 5))
    cv.hline(22, 27, 17, c("glass", 6))     # light blue chalk highlight
    cv.px(29, 17, c("white", 6))

    # Highlighted formula box at lower center
    cv.span(18, 19, 27, 21, c("midori", 1))
    cv.hline(18, 27, 19, c("orange", 5))
    cv.hline(18, 27, 21, c("orange", 4))
    cv.hline(20, 25, 20, c("white", 6))

    # 3) Right section (x=34..41): Classroom vertical duty/date schedule grid + magnets
    cv.vline(34, 10, 22, c("white", 4))
    cv.hline(35, 41, 13, c("white", 4))
    cv.px(36, 11, c("white", 6))
    cv.px(39, 11, c("white", 6))
    cv.hline(36, 40, 15, c("white", 5))
    cv.hline(36, 39, 18, c("pink", 4))
    cv.px(36, 20, c("red", 4))   # red round magnet holding white notice memo!
    cv.span(36, 21, 39, 22, c("white", 6))

    # Projecting 3/4 Chalk Tray Ledge (분필받이, x=1..46, y=24..28 — wider than frame!)
    cv.hline(1, 46, 24, c("cha", 2))
    cv.hline(1, 46, 25, c("cha", 6))  # 3/4 tray floor
    cv.hline(1, 46, 26, c("cha", 7))  # bright front lip
    cv.hline(1, 46, 27, c("cha", 4))  # tray front fascia
    cv.hline(1, 46, 28, c("darkwood", 1))

    # Chalkboard eraser, colored chalk sticks & wooden pointer on the tray!
    # Blue/cream felt eraser (x=9..13, y=23..25)
    cv.span(9, 23, 13, 24, c("blue", 4))
    cv.hline(9, 13, 25, c("white", 5))
    # Loose chalk sticks
    cv.hline(16, 18, 25, c("white", 6))
    cv.hline(20, 21, 25, c("pink", 5))
    cv.hline(23, 24, 25, c("orange", 5))
    # Teacher's bamboo pointer resting on right side of tray
    cv.hline(28, 38, 25, c("cha", 5))
    cv.px(38, 25, c("red", 4))  # red pointer tip

    # Hanging metal chalk-dust collector box under right end (x=41..45, y=27..30)
    cv.span(41, 27, 45, 29, c("steel", 4))
    cv.vline(45, 27, 29, c("steel", 2))
    cv.hline(41, 45, 30, c("steel", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 8. mc-in-r11-amuse-pool-table (48x48) — 당구대(3×2)
# ---------------------------------------------------------------------------
def draw_pool_table(ramps: dict) -> Image.Image:
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # Grounded floor shadow beneath table & four turned legs
    cv.span(5, 43, 44, 45, c("ink", 0))
    cv.span(4, 44, 10, 46, c("ink", 0))
    cv.span(38, 44, 44, 46, c("ink", 0))
    cv.span(7, 38, 42, 43, c("asphalt", 0))  # under-table recessed shadow

    # Four heavy turned mahogany legs + brass leveling feet (distinct furniture silhouette!)
    # Subtle rear leg peeks at outer back/middle
    for lx in (5, 38):
        cv.span(lx, 36, lx + 4, 43, c("darkwood", 2))
        cv.vline(lx, 36, 43, c("darkwood", 1))
        cv.vline(lx + 1, 36, 43, c("cha", 3))
        cv.vline(lx + 2, 36, 42, c("cha", 4))
        cv.vline(lx + 4, 36, 43, c("darkwood", 0))
        # Brass foot ferrule at bottom of leg
        cv.hline(lx, lx + 4, 43, c("orange", 4))
        cv.px(lx + 1, 43, c("orange", 5))
        cv.hline(lx, lx + 4, 44, c("cha", 2))

    # Center ball-return pedestal / cross stretcher under apron (x=18..29, y=36..40)
    cv.span(18, 36, 29, 39, c("darkwood", 1))
    cv.span(20, 37, 27, 38, c("kuro", 1))
    cv.px(21, 38, c("red", 3))     # returned balls visible in tray!
    cv.px(23, 38, c("orange", 5))
    cv.px(25, 38, c("blue", 4))

    # Front Carved Mahogany Table Apron (x=3..44, y=30..36)
    cv.span(3, 30, 44, 35, c("cha", 2))
    cv.hline(2, 45, 30, c("cha", 5))       # bright front edge of rail
    cv.hline(3, 44, 31, c("darkwood", 1))  # eave shadow under overhanging rail
    cv.hline(3, 44, 36, c("darkwood", 0))
    # Recessed decorative panels on apron
    cv.span(7, 32, 21, 34, c("darkwood", 2))
    cv.hline(7, 21, 34, c("cha", 3))
    cv.span(26, 32, 40, 34, c("darkwood", 2))
    cv.hline(26, 40, 34, c("cha", 3))
    # Brass builder nameplate in center
    cv.hline(23, 24, 33, c("orange", 5))

    # 3/4 Top Playing Surface & Chamfered Mahogany Rails (x=2..45, y=7..29 — 23px deep!)
    # Chamfered outer perimeter
    cv.hline(4, 43, 7, c("darkwood", 1))
    cv.span(3, 8, 44, 29, c("cha", 3))
    cv.vline(2, 9, 29, c("darkwood", 1))
    cv.vline(45, 9, 29, c("darkwood", 0))
    # Polished upper wood rail highlight & diamond sight inlays
    cv.hline(4, 43, 8, c("cha", 5))
    cv.hline(4, 43, 9, c("cha", 4))
    cv.hline(4, 43, 28, c("cha", 4))
    cv.hline(3, 44, 29, c("cha", 6))
    cv.vline(3, 9, 28, c("cha", 5))
    cv.vline(4, 9, 28, c("cha", 4))
    cv.vline(43, 9, 28, c("cha", 2))
    cv.vline(44, 9, 28, c("cha", 3))

    # White diamond sights on top & bottom rails
    for dx in (11, 17, 30, 36):
        cv.px(dx, 8, c("cream", 6))
        cv.px(dx, 28, c("cream", 6))
    for dy in (14, 22):
        cv.px(3, dy, c("cream", 6))
        cv.px(44, dy, c("cream", 6))

    # Blue billiard chalk cube sitting on top rail (x=14..15, y=7..8)
    cv.span(14, 7, 15, 8, c("blue", 4))
    cv.px(14, 7, c("blue", 5))

    # Emerald Green Tournament Baize Cloth (x=6..41, y=10..27)
    cv.span(6, 10, 41, 27, c("green", 3))
    # Inner cushion bank bevels (3D sunken playing bed!)
    cv.hline(6, 41, 10, c("green", 1))     # top cushion shadow
    cv.hline(6, 41, 11, c("foliage", 3))   # top cushion nose
    cv.vline(6, 10, 27, c("green", 1))     # left cushion shadow
    cv.vline(7, 11, 26, c("foliage", 3))
    cv.hline(6, 41, 27, c("green", 4))     # lit inner south cushion nose
    cv.vline(41, 11, 26, c("green", 4))
    # Subtle center baize highlight & head-string line
    cv.span(10, 13, 35, 24, c("green", 3))
    for hy in range(12, 27, 2):
        cv.px(15, hy, c("foliage", 4))

    # 6 Brass/Chrome Pocket Plates + Dark Drop Pockets (4 corners + 2 side middle pockets)
    corners = [
        (3, 8, 5, 10),
        (42, 8, 44, 10),
        (3, 27, 5, 29),
        (42, 27, 44, 29),
    ]
    for x0, y0, x1, y1 in corners:
        cv.span(x0, y0, x1, y1, c("steel", 5))
    for px0, py0 in ((5, 9), (41, 9), (5, 26), (41, 26)):
        cv.span(px0, py0, px0 + 1, py0 + 1, c("ink", 0))
    # Middle side pockets (x=23..24)
    cv.span(23, 7, 24, 8, c("steel", 5))
    cv.span(23, 9, 24, 10, c("ink", 0))
    cv.span(23, 28, 24, 29, c("steel", 5))
    cv.span(23, 26, 24, 27, c("ink", 0))

    # --- Billiard Balls & Triangle Rack on the Felt ---
    # 1) Gleaming White Cue Ball on left head-spot (x=13..14, y=18..19)
    cv.px(14, 20, c("green", 1))  # ball contact shadow
    cv.span(13, 18, 14, 19, c("white", 5))
    cv.px(13, 18, c("white", 6))

    # 2) Wooden Triangle Rack packed with colorful object balls on right (apex at x=29, y=18..19 -> base x=37)
    # Outer wooden triangle rack lines
    cv.line(28, 18, 37, 13, c("cha", 5))
    cv.line(28, 19, 37, 24, c("cha", 2))
    cv.vline(38, 13, 24, c("cha", 4))
    # Packed colorful balls inside triangle:
    balls = [
        (30, 18, ("orange", 5)),   # 1-ball yellow apex
        (32, 17, ("blue", 4)),     # 2-ball blue
        (32, 19, ("red", 4)),      # 3-ball red
        (34, 16, ("pink", 3)),     # 4-ball purple/pink
        (34, 18, ("kuro", 0)),     # 8-ball black center!
        (34, 20, ("orange", 3)),   # 5-ball orange
        (36, 15, ("teal", 4)),
        (36, 17, ("maple", 3)),    # 7-ball maroon
        (36, 19, ("white", 6)),    # stripe highlight
        (36, 21, ("red", 3)),
    ]
    for bx, by, bc in balls:
        cv.span(bx, by, bx + 1, by + 1, c(*bc))
    cv.px(34, 18, c("white", 6))  # tiny white number spot on 8-ball!

    # 3) Wooden Pool Cue resting diagonally across lower-left corner rail onto the felt
    # (tip at 21,21 -> butt extending past lower-left rail at 1,35 for clean asymmetric silhouette!)
    cv.line(12, 27, 21, 21, c("cha", 7))   # maple shaft on felt
    cv.px(21, 21, c("blue", 4))            # blue chalked tip
    cv.px(20, 21, c("white", 6))           # white ferrule
    cv.line(1, 35, 11, 28, c("kuro", 1))   # dark Irish-linen grip butt extending past rail!
    cv.px(1, 35, c("orange", 5))           # brass butt bumper

    return cv.im


# ---------------------------------------------------------------------------
# 9. mc-in-r11-clinic-herb-cabinet (48x48) — 한약 서랍장(3칸)
# ---------------------------------------------------------------------------
def draw_herb_cabinet(ramps: dict) -> Image.Image:
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # Grounded shadow under carved bracket feet
    cv.hline(3, 45, 46, c("ink", 0))
    cv.span(2, 44, 7, 45, c("ink", 0))
    cv.span(21, 44, 26, 45, c("ink", 0))
    cv.span(41, 44, 46, 45, c("ink", 0))
    cv.span(7, 43, 41, 44, c("ink", 0))

    # --- Dried Medicinal Herbs, Baskets & Porcelain Jars atop the Cabinet (y=1..10) ---
    # 3/4 Top Rosewood Plank Surface (x=2..45, y=6..12 — 7px deep rich wood top!)
    cv.hline(2, 45, 6, c("darkwood", 1))
    cv.span(2, 7, 45, 11, c("cha", 3))
    cv.hline(3, 44, 7, c("cha", 5))
    cv.hline(3, 44, 8, c("cha", 4))
    # Overhanging traditional cornice molding (x=1..46, y=12..13)
    cv.hline(1, 46, 12, c("cha", 6))
    cv.hline(1, 46, 13, c("darkwood", 1))

    # Top Left (x=5..15, y=2..10): Woven bamboo winnowing basket heaped with ginseng roots & red jujubes!
    cv.span(5, 6, 15, 10, c("cha", 5))
    cv.hline(6, 14, 5, c("cha", 6))
    cv.hline(5, 15, 10, c("darkwood", 1))
    # Pale dried ginseng/astragalus slices & crimson jujubes inside basket
    for gx, gy in ((7, 6), (8, 7), (9, 6), (10, 8), (8, 8), (11, 7)):
        cv.px(gx, gy, c("cha", 7))
    for jx, jy in ((12, 7), (13, 8), (12, 9), (6, 8), (14, 7)):
        cv.px(jx, jy, c("red", 3))
    cv.px(12, 7, c("red", 4))

    # Top Center (x=18..29, y=1..10): Two blue-and-white porcelain herb jars with red cloth stoppers + brass mortar!
    for jx in (18, 24):
        cv.span(jx, 4, jx + 4, 9, c("white", 5))
        cv.vline(jx, 4, 9, c("white", 6))
        cv.vline(jx + 4, 4, 9, c("white", 2))
        cv.hline(jx, jx + 4, 6, c("blue", 3))
        cv.px(jx + 2, 7, c("blue", 4))
        cv.hline(jx + 1, jx + 3, 10, c("darkwood", 1))
        # Red cloth lid tied over jar mouth
        cv.hline(jx + 1, jx + 3, 2, c("red", 4))
        cv.hline(jx, jx + 4, 3, c("red", 3))
    # Small brass mortar & pestle (약연/약절구) at x=30..32, y=6..10
    cv.span(30, 7, 32, 10, c("orange", 4))
    cv.px(30, 7, c("orange", 5))
    cv.line(31, 7, 33, 4, c("orange", 5))  # brass pestle sticking up!

    # Top Right (x=34..43, y=3..10): Tied bundles of dried green mugwort/medicinal herbs & paper packets
    cv.span(35, 5, 42, 9, c("moss", 3))
    cv.hline(36, 41, 4, c("moss", 4))
    cv.px(34, 7, c("midori", 4))
    cv.px(43, 8, c("moss", 2))
    # Hemp twine ties around herb bundles
    cv.vline(38, 5, 9, c("cha", 7))
    cv.vline(39, 5, 9, c("cha", 5))

    # --- Main Apothecary Cabinet Front (3 bays: x=2..45, y=14..41) ---
    cv.span(2, 14, 45, 41, c("darkwood", 1))
    cv.vline(2, 14, 42, c("darkwood", 0))
    cv.vline(3, 14, 41, c("cha", 3))
    cv.vline(44, 14, 41, c("cha", 2))
    cv.vline(45, 14, 42, c("darkwood", 0))
    # Two vertical structural bay dividers creating 3 distinct bays (3칸: x=16, x=31)
    cv.vline(16, 14, 41, c("cha", 3))
    cv.vline(31, 14, 41, c("cha", 3))

    # Helper for individual herb drawer (width 5, height 5) with bevel, white paper label & brass pull
    def herb_drawer(dx: int, dy: int, slightly_open: bool = False) -> None:
        if slightly_open:
            # One drawer pulled out 1px in 3/4 view showing green/brown herbs inside!
            cv.hline(dx, dx + 4, dy, c("moss", 4))
            cv.span(dx, dy + 1, dx + 4, dy + 5, c("cha", 4))
            cv.hline(dx, dx + 4, dy + 1, c("cha", 6))
            cv.px(dx + 1, dy + 2, c("kinari", 5))
            cv.px(dx + 2, dy + 3, c("orange", 5))
            return
        cv.span(dx, dy, dx + 4, dy + 5, c("cha", 2))
        cv.hline(dx, dx + 4, dy, c("cha", 4))
        cv.vline(dx, dy, dy + 5, c("cha", 3))
        cv.hline(dx, dx + 4, dy + 5, c("darkwood", 0))
        # Tiny white Hanja label tag in upper-left corner
        cv.hline(dx + 1, dx + 2, dy + 1, c("kinari", 5))
        # Gleaming brass ring pull in center-bottom
        cv.px(dx + 2, dy + 3, c("orange", 5))
        cv.px(dx + 3, dy + 3, c("cha", 6))

    # Left Bay (x=4..15): 2 cols × 4 rows = 8 herb drawers
    for r_idx, ry in enumerate((15, 22, 29, 35)):
        for c_idx, cx in enumerate((4, 10)):
            herb_drawer(cx, ry, slightly_open=(r_idx == 1 and c_idx == 1))

    # Right Bay (x=33..43): 2 cols × 4 rows = 8 herb drawers
    for r_idx, ry in enumerate((15, 22, 29, 35)):
        for c_idx, cx in enumerate((33, 39)):
            herb_drawer(cx, ry, slightly_open=(r_idx == 2 and c_idx == 0))

    # Center Bay (x=18..29): Upper 2×2 drawers + Central Brass-Medallion Double Cupboard + Lower wide drawer!
    # (Authentic Korean 한의원 약장 focal point!)
    for cx in (18, 24):
        herb_drawer(cx, 15)
    # Central double-door precious-herb lock cupboard (x=18..29, y=22..33)
    cv.span(18, 22, 29, 33, c("cha", 3))
    cv.hline(18, 29, 22, c("cha", 5))
    cv.vline(23, 22, 33, c("darkwood", 1))
    cv.vline(24, 22, 33, c("cha", 4))
    # Round engraved brass lock medallion (경첩·자물쇠 장식) in center
    cv.span(22, 26, 25, 29, c("orange", 4))
    cv.px(22, 26, c("orange", 5))
    cv.px(23, 27, c("orange", 5))
    cv.px(24, 28, c("darkwood", 1))  # brass padlock pin
    # Lower 2 drawers under center cupboard
    herb_drawer(18, 35)
    herb_drawer(24, 35)

    # Traditional carved bracket apron & 3 sturdy legs (y=42..45, open cutouts between feet!)
    cv.hline(2, 45, 42, c("cha", 4))
    for fx0, fx1 in ((2, 6), (21, 26), (41, 45)):
        cv.span(fx0, 43, fx1, 44, c("cha", 2))
        cv.vline(fx0, 43, 44, c("cha", 4))
        cv.hline(fx0, fx1, 45, c("darkwood", 0))
    # Carved cloud-scroll apron brackets beside feet
    for bx in (7, 20, 27, 40):
        cv.px(bx, 43, c("cha", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 10. mc-in-r11-clinic-pharmacy-shelf (48x48) — 약국 약장(3칸)
# ---------------------------------------------------------------------------
def draw_pharmacy_shelf(ramps: dict) -> Image.Image:
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # Grounded clinical plinth shadow
    cv.span(3, 45, 46, 46, c("ink", 0))
    cv.vline(46, 10, 45, c("ink", 0))

    # Raised Illuminated Green Cross Header Sign centered on top (x=15..32, y=1..8 — unmistakable pharmacy silhouette!)
    cv.span(15, 2, 32, 8, c("steel", 2))
    cv.hline(16, 31, 1, c("coolwhite", 5))
    cv.span(16, 2, 31, 7, c("white", 6))
    # Glowing emerald Green Cross (+) centered at x=22..25, y=2..7
    cv.span(23, 2, 24, 7, c("green", 4))
    cv.span(21, 4, 26, 5, c("green", 4))
    cv.px(23, 3, c("green", 5))
    cv.px(22, 4, c("green", 5))
    # Flanking teal/green clinical stripes on header sign
    cv.hline(17, 19, 4, c("teal", 4))
    cv.hline(17, 19, 5, c("teal", 3))
    cv.hline(28, 30, 4, c("teal", 4))
    cv.hline(28, 30, 5, c("teal", 3))

    # Small sanitizer pump & cotton jar sitting on left/right corners of top plane (y=4..9)
    cv.span(6, 5, 8, 9, c("glass", 5))
    cv.px(7, 4, c("white", 6))
    cv.span(39, 6, 42, 9, c("white", 6))
    cv.hline(39, 42, 6, c("green", 4))

    # 3/4 Top Plane of Clinical White Pharmacy Unit (x=2..45, y=7..12 — 6px deep!)
    cv.hline(2, 14, 7, c("coolwhite", 1))
    cv.hline(33, 45, 7, c("coolwhite", 1))
    cv.span(2, 8, 45, 11, c("coolwhite", 4))
    cv.hline(3, 14, 8, c("white", 6))
    cv.hline(33, 44, 8, c("white", 6))
    cv.hline(3, 44, 11, c("coolwhite", 3))
    # Green accent fascia band across upper cornice (y=12..13)
    cv.hline(2, 45, 12, c("white", 6))
    cv.hline(2, 45, 13, c("green", 4))

    # Main 3-Bay Open Shelving Body (x=2..45, y=14..35)
    cv.span(2, 14, 45, 35, c("coolwhite", 4))
    cv.vline(2, 8, 44, c("coolwhite", 1))
    cv.vline(45, 8, 44, c("coolwhite", 0))
    # Three recessed clinical bays: Bay 1 (x=4..15), Bay 2 (x=18..29), Bay 3 (x=32..43)
    for bx0, bx1 in ((4, 15), (18, 29), (32, 43)):
        cv.span(bx0, 14, bx1, 34, c("tile", 6))
        cv.hline(bx0, bx1, 14, c("tile", 3))  # top inner shadow
        # Shelf planks at y=20, y=27, y=34 with thin green price-rail edge
        for sy in (20, 27, 34):
            cv.hline(bx0, bx1, sy, c("white", 6))
            cv.hline(bx0, bx1, sy + 1, c("teal", 3))

    # --- Bay 1 (Left, x=4..15): Colorful OTC Medicine Boxes ---
    # Row 1 (y=15..19): Red fever boxes, blue cold box, orange vitamin box
    cv.span(5, 16, 7, 19, c("red", 4))
    cv.hline(5, 7, 17, c("white", 6))
    cv.span(8, 15, 11, 19, c("blue", 4))
    cv.hline(9, 10, 16, c("white", 6))
    cv.span(12, 16, 14, 19, c("orange", 4))
    cv.px(13, 17, c("white", 6))
    # Row 2 (y=22..26): Green allergy packs, pink digestive box, white box with red cross
    cv.span(5, 22, 8, 26, c("green", 4))
    cv.hline(6, 7, 23, c("white", 6))
    cv.span(9, 23, 11, 26, c("pink", 4))
    cv.hline(9, 11, 24, c("white", 6))
    cv.span(12, 22, 14, 26, c("white", 6))
    cv.px(13, 24, c("red", 4))
    # Row 3 (y=29..33): Stacked horizontal plaster/patch boxes
    cv.span(5, 29, 9, 31, c("blue", 3))
    cv.span(5, 32, 9, 33, c("white", 6))
    cv.span(10, 29, 14, 33, c("orange", 5))
    cv.hline(11, 13, 31, c("red", 3))

    # --- Bay 2 (Center, x=18..29): Amber Syrup Bottles, Supplement Jars & First-Aid Kit ---
    # Row 1 (y=15..19): 3 sturdy dark amber glass syrup bottles with white caps & labels
    for ax in (19, 23, 27):
        cv.span(ax, 16, ax + 1, 19, c("cha", 2))
        cv.vline(ax, 16, 19, c("cha", 4))
        cv.px(ax, 15, c("white", 6))
        cv.hline(ax, ax + 1, 17, c("white", 6))
    # Row 2 (y=22..26): White plastic pill jars with colored label bands
    for jx, jr in ((19, "teal"), (23, "orange"), (27, "blue")):
        cv.span(jx, 23, jx + 1, 26, c("white", 6))
        cv.hline(jx, jx + 1, 22, c(jr, 4))
        cv.hline(jx, jx + 1, 24, c(jr, 4))
    # Row 3 (y=29..33): First-aid kit box (white + green cross) & tall saline bottles
    cv.span(19, 29, 24, 33, c("white", 6))
    cv.vline(21, 30, 32, c("green", 4))
    cv.hline(20, 22, 31, c("green", 4))
    cv.span(26, 29, 28, 33, c("glass", 5))
    cv.hline(26, 28, 29, c("blue", 4))

    # --- Bay 3 (Right, x=32..43): Pastel Dermocosmetics, Ointment Tubes & Gauze Rolls ---
    # Row 1 (y=15..19): Teal & pink boxes + upright spray canisters
    cv.span(33, 15, 36, 19, c("teal", 4))
    cv.hline(34, 35, 17, c("white", 6))
    cv.span(37, 16, 39, 19, c("pink", 4))
    cv.vline(41, 15, 19, c("white", 6))
    cv.px(41, 15, c("blue", 4))
    cv.vline(42, 16, 19, c("white", 5))
    # Row 2 (y=22..26): Neat row of colorful ointment/eye-drop boxes
    for ox, orc in ((33, "blue"), (35, "green"), (37, "red"), (39, "orange"), (41, "teal")):
        cv.span(ox, 22, ox + 1, 26, c(orc, 4))
        cv.px(ox, 23, c("white", 6))
    # Row 3 (y=29..33): White cotton/gauze packs with blue cross trim
    cv.span(33, 29, 37, 33, c("white", 6))
    cv.hline(33, 37, 30, c("blue", 4))
    cv.span(39, 29, 43, 33, c("white", 5))
    cv.hline(39, 43, 31, c("green", 4))

    # Projecting mid-counter lip (y=35..36, x=1..46)
    cv.hline(1, 46, 35, c("white", 6))
    cv.hline(1, 46, 36, c("coolwhite", 2))

    # Lower Sliding Under-Counter Storage Doors (x=2..45, y=37..43) + Dark Steel Plinth (y=44)
    cv.span(2, 37, 45, 43, c("coolwhite", 3))
    for dx0, dx1 in ((4, 15), (18, 29), (32, 43)):
        cv.span(dx0, 38, dx1, 42, c("coolwhite", 5))
        cv.vline(dx1, 38, 42, c("coolwhite", 2))
        cv.hline(dx0 + 4, dx0 + 7, 40, c("steel", 3))  # recessed stainless finger pull
    # Recessed dark steel toe-kick plinth
    cv.span(3, 43, 44, 44, c("steel", 1))
    cv.hline(3, 44, 43, c("steel", 0))

    return cv.im


BUILDERS = {
    "mc-in-r11-shop-flower-cooler": draw_flower_cooler,
    "mc-in-r11-shop-stationery-rack": draw_stationery_rack,
    "mc-in-r11-svc-salon-mirror": draw_salon_mirror,
    "mc-in-r11-tr-bus-bay": draw_bus_bay,
    "mc-in-r11-tr-fuel-pump": draw_fuel_pump,
    "mc-in-r11-train-cab-front-w": draw_train_cab_front_w,
    "mc-in-r11-school-blackboard": draw_school_blackboard,
    "mc-in-r11-amuse-pool-table": draw_pool_table,
    "mc-in-r11-clinic-herb-cabinet": draw_herb_cabinet,
    "mc-in-r11-clinic-pharmacy-shelf": draw_pharmacy_shelf,
}


def main() -> None:
    ramps = load_ramps()
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for item in spec["items"]:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        im = BUILDERS[item_id](ramps)
        assert im.size == (exp_w, exp_h), f"{item_id}: got {im.size}, expected {(exp_w, exp_h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        im.save(out_path)
        print(f"Generated {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    main()
