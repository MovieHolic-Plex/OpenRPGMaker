#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c14_b08 (식물원·온실·정원·농장·양봉 10종)
Blank-slate 1-Pass Carbon Medium pixel-art generator locked 100% to fable-city.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        c_outer = PAL["pavement"][0]
        c_inner = PAL["asphalt"][0]
        self.ellipse(cx, cy, rx, ry, c_outer)
        if rx > 2 and ry > 1:
            self.ellipse(cx, cy, rx - 1.2, max(0.8, ry - 0.8), c_inner)

    def leaf_cluster(
        self,
        cx: int,
        cy: int,
        tone: int = 3,
        ramp: str = "foliage",
        size: int = 2,
    ) -> None:
        """Organic irregular pixel leaf cluster (never smooth circular balls)."""
        r = PAL[ramp]
        hi = r[min(len(r) - 1, tone + 1)]
        mid = r[min(len(r) - 1, max(0, tone))]
        lo = r[max(0, tone - 1)]
        deep = r[max(0, tone - 2)]
        if size == 1:
            self.set(cx, cy, hi)
            self.set(cx + 1, cy, mid)
            self.set(cx, cy + 1, lo)
        elif size == 2:
            self.set(cx, cy - 1, hi)
            self.set(cx - 1, cy, hi)
            self.set(cx, cy, mid)
            self.set(cx + 1, cy, mid)
            self.set(cx - 1, cy + 1, lo)
            self.set(cx, cy + 1, lo)
            self.set(cx + 1, cy + 1, deep)
        else:
            # 3px ragged botanical cluster
            for dx, dy, col in [
                (-1, -1, hi), (0, -1, hi), (1, -1, mid),
                (-2, 0, hi), (-1, 0, hi), (0, 0, mid), (1, 0, mid), (2, 0, lo),
                (-1, 1, mid), (0, 1, lo), (1, 1, deep), (2, 1, deep),
                (0, 2, deep),
            ]:
                self.set(cx + dx, cy + dy, col)

    def rose_bloom(self, cx: int, cy: int, ramp: str = "red", large: bool = True) -> None:
        r = PAL[ramp]
        if not large:
            self.set(cx, cy, r[4])
            self.set(cx + 1, cy, r[3])
            self.set(cx, cy + 1, r[2])
            self.set(cx + 1, cy + 1, r[1])
            return
        # 3x3 swirled rose blossom with bright petal rim and deep ruby heart
        self.set(cx - 1, cy - 1, r[4])
        self.set(cx, cy - 1, r[5])
        self.set(cx + 1, cy - 1, r[3])
        self.set(cx - 1, cy, r[5])
        self.set(cx, cy, r[1])
        self.set(cx + 1, cy, r[3])
        self.set(cx - 1, cy + 1, r[3])
        self.set(cx, cy + 1, r[2])
        self.set(cx + 1, cy + 1, r[1])


# ==============================================================================
# 1. mo2k-c14-greenhouse-mini (3x3 = 48x48, Class A)
# Charming Victorian-modern white-framed glass garden greenhouse packed inside
# with blooming terracotta pots and ferns
# ==============================================================================
def gen_greenhouse_mini() -> Image.Image:
    cv = Canvas(3, 3)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    GL = PAL["glass"]
    BR = PAL["brick"]
    RT = PAL["rooftile"]
    ST = PAL["stone"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    MD = PAL["midori"]
    CD = PAL["cedar"]
    PK = PAL["pink"]
    RD = PAL["red"]
    YL = PAL["yellow"]

    # Ground contact shadow (bottom-right weighted)
    cv.rect(5, 44, 46, 46, PAL["pavement"][0])
    cv.rect(6, 43, 45, 45, PAL["asphalt"][0])

    # --- 1) Class A 3/4 Sloped Glass Roof Plane (y=4..17, 14px deep!) ---
    # Strict vertical outer edges x=3..44 (zero trapezoid, zero side walls)
    # Victorian ornamental roof ridge cresting (y=1..4)
    cv.hline(3, 44, 4, W[6])
    cv.hline(4, 43, 3, CW[4])
    for rx in range(6, 43, 4):
        cv.set(rx, 2, W[6])
        cv.set(rx, 3, W[5])
    # End gable finials
    for fx in (4, 23, 24, 43):
        cv.set(fx, 1, W[6])
        cv.set(fx, 2, W[5])
        cv.set(fx, 3, CW[4])

    # Roof glass body y=5..16
    cv.rect(3, 5, 44, 16, GL[2])
    # Subtle gradient + botanical green glow through roof glass
    for y in range(5, 17):
        base_gl = GL[3] if y < 9 else (GL[2] if y < 14 else GL[1])
        cv.hline(4, 43, y, base_gl)
    # Faint warm foliage silhouettes glowing under glass roof
    for bx, by, c in [
        (7, 11, MD[3]), (8, 12, MD[2]), (9, 13, FL[3]), (10, 14, MD[2]),
        (16, 10, MD[3]), (17, 12, FL[3]), (18, 13, MD[2]),
        (28, 11, MD[3]), (29, 12, MD[2]), (30, 14, FL[2]),
        (37, 11, MD[3]), (38, 13, FL[3]), (39, 14, MD[2]),
    ]:
        cv.rect(bx, by, bx + 2, by + 1, c)

    # Diagonal crisp sky reflections across each roof pane bay
    bays = [(5, 13), (15, 22), (25, 32), (34, 42)]
    for bx0, bx1 in bays:
        cv.line(bx0 + 1, 14, bx0 + 7, 6, GL[5])
        cv.line(bx0 + 2, 14, bx0 + 7, 7, GL[6])
        cv.line(bx0 + 5, 15, bx1 - 1, 10, GL[4])
        cv.set(bx0 + 5, 8, W[6])
        cv.set(bx0 + 6, 7, W[6])

    # Roof rafters & outer frame borders
    cv.vline(3, 4, 17, CW[1])
    cv.vline(4, 5, 16, W[5])
    cv.vline(43, 5, 16, CW[3])
    cv.vline(44, 4, 17, CW[0])
    for mx in (14, 23, 24, 33):
        cv.vline(mx, 5, 16, W[5] if mx != 24 else CW[3])
    # Horizontal roof purlin muntin bar
    for bx0, bx1 in bays:
        cv.hline(bx0, bx1, 10, CW[4])

    # Central Victorian gable pediment triangle peak over double doorway (x=16..31)
    for dy, hw in enumerate([1, 3, 5, 7]):
        py = 13 + dy
        cv.hline(23 - hw, 24 + hw, py, CW[2])
    for dy, hw in enumerate([0, 2, 4, 6]):
        py = 14 + dy
        cv.hline(23 - hw, 24 + hw, py, W[5])
    cv.set(23, 12, W[6])
    cv.set(24, 12, W[6])
    cv.rect(22, 15, 25, 16, GL[4])
    cv.set(23, 15, GL[6])

    # Crisp horizontal roof eave cornice + 2px eave shadow
    cv.hline(2, 45, 17, W[6])
    cv.hline(2, 45, 18, CW[3])
    cv.hline(3, 44, 19, GL[0])

    # --- 2) Front Vertical Elevation (y=20..44) ---
    # Outer vertical white pilasters
    cv.vline(3, 19, 44, CW[0])
    cv.vline(4, 19, 44, W[5])
    cv.vline(43, 19, 44, CW[3])
    cv.vline(44, 19, 44, CW[0])

    # Left & Right Window Bays (x=5..15, x=32..42)
    for bx0, bx1 in [(5, 15), (32, 42)]:
        # Deep glass interior backdrop
        cv.rect(bx0, 20, bx1, 36, GL[1])
        cv.hline(bx0, bx1, 20, GL[0])

        # Upper wooden seedling shelf (y=27) & lower bench (y=34)
        cv.hline(bx0, bx1, 27, CD[4])
        cv.hline(bx0, bx1, 28, CD[2])
        cv.hline(bx0, bx1, 35, CD[4])

    # Populate Left Bay shelves with terracotta pots, ferns & blooms
    # Top shelf left: 2 terracotta pots + trailing fern + pink geraniums
    cv.rect(6, 24, 8, 26, RT[4])
    cv.hline(6, 8, 24, RT[5])
    cv.leaf_cluster(7, 22, 4, "foliage", 2)
    cv.set(6, 21, PK[4])
    cv.set(8, 22, PK[5])

    cv.rect(11, 24, 13, 26, BR[5])
    cv.hline(11, 13, 24, RT[5])
    cv.leaf_cluster(12, 22, 3, "green", 2)
    cv.set(13, 21, YL[4])

    # Lower shelf left: lush fern bush + red blooming pot
    cv.rect(6, 32, 9, 35, RT[3])
    cv.hline(6, 9, 32, RT[5])
    cv.leaf_cluster(7, 30, 4, "foliage", 2)
    cv.leaf_cluster(9, 31, 3, "green", 2)
    cv.rect(11, 33, 14, 35, BR[4])
    cv.hline(11, 14, 33, BR[6])
    cv.leaf_cluster(12, 31, 3, "foliage", 2)
    cv.set(12, 30, RD[4])
    cv.set(14, 30, RD[5])
    cv.set(13, 29, RD[3])

    # Populate Right Bay shelves with terracotta pots, tall monstera/fern & blooms
    cv.rect(33, 24, 35, 26, BR[5])
    cv.hline(33, 35, 24, RT[5])
    cv.leaf_cluster(34, 22, 4, "green", 2)
    cv.set(34, 21, YL[5])

    cv.rect(38, 24, 40, 26, RT[4])
    cv.hline(38, 40, 24, RT[5])
    cv.leaf_cluster(39, 22, 4, "foliage", 2)
    cv.set(38, 21, PK[5])
    cv.set(40, 22, PK[3])

    cv.rect(33, 32, 36, 35, RT[4])
    cv.hline(33, 36, 32, RT[5])
    cv.leaf_cluster(34, 30, 4, "foliage", 2)
    cv.set(33, 29, PK[4])
    cv.set(35, 29, PK[5])

    cv.rect(38, 32, 41, 35, BR[4])
    cv.hline(38, 41, 32, RT[5])
    cv.leaf_cluster(39, 30, 5, "foliage", 2)
    cv.leaf_cluster(40, 31, 3, "green", 1)

    # Glass mullions & crisp diagonal reflection streaks over left/right bays
    for bx0, bx1 in [(5, 15), (32, 42)]:
        mid_x = (bx0 + bx1) // 2
        # Diagonal glass glint
        cv.line(bx0 + 1, 25, bx0 + 4, 22, GL[5])
        cv.set(bx0 + 3, 22, W[6])
        cv.line(mid_x + 1, 33, mid_x + 4, 30, GL[5])
        cv.set(mid_x + 3, 30, GL[6])
        # White muntin bars
        cv.vline(mid_x, 20, 36, CW[4])
        cv.hline(bx0, bx1, 28, CW[4])

    # Lower Brick/Terracotta Knee-Wall on Left & Right Bays (y=37..44)
    for bx0, bx1 in [(4, 15), (32, 43)]:
        cv.hline(bx0, bx1, 37, W[5])  # White stone/wood window sill
        cv.hline(bx0, bx1, 38, CW[2])
        cv.rect(bx0 + 1, 39, bx1 - 1, 43, BR[3])
        # Coursed brick pattern with warm mortar accents
        for row_i, by in enumerate(range(39, 44, 2)):
            cv.hline(bx0 + 1, bx1 - 1, by, BR[4] if row_i % 2 == 0 else BR[3])
            if by + 1 <= 43:
                cv.hline(bx0 + 1, bx1 - 1, by + 1, BR[2])
            off = 2 if row_i % 2 else 0
            for jx in range(bx0 + 2 + off, bx1 - 1, 4):
                cv.set(jx, by, PAL["kinari"][2])
                cv.set(jx - 1, by, BR[5])
        cv.hline(bx0, bx1, 44, ST[1])

    # --- 3) Central Victorian Double Glass Doorway (x=16..31, y=19..43) ---
    # Main white door jambs
    cv.vline(16, 18, 43, CW[1])
    cv.vline(17, 18, 43, W[6])
    cv.vline(30, 18, 43, W[5])
    cv.vline(31, 18, 43, CW[1])

    # Interior dark glass cavity
    cv.rect(18, 19, 29, 42, GL[0])
    cv.rect(18, 20, 29, 38, GL[1])

    # Arched Victorian fanlight transom (y=19..23)
    cv.hline(18, 29, 23, W[5])
    cv.set(18, 20, W[5])
    cv.set(19, 19, W[5])
    cv.set(29, 20, W[5])
    cv.set(28, 19, W[5])
    cv.vline(23, 19, 22, CW[4])
    cv.vline(24, 19, 22, CW[3])
    cv.line(20, 22, 22, 20, GL[5])

    # Lush interior plants visible through double glass doors
    # Hanging fern basket in center doorway
    cv.rect(22, 25, 25, 26, RT[4])
    cv.leaf_cluster(23, 25, 4, "foliage", 2)
    cv.leaf_cluster(25, 26, 3, "green", 1)
    # Tall potted ferns & blooming plants flanking doorway interior
    cv.rect(19, 37, 21, 40, RT[4])
    cv.hline(19, 21, 37, RT[5])
    cv.leaf_cluster(20, 34, 4, "foliage", 2)
    cv.leaf_cluster(19, 32, 5, "foliage", 2)
    cv.set(20, 31, RD[4])
    cv.set(21, 32, RD[5])

    cv.rect(26, 37, 28, 40, BR[5])
    cv.hline(26, 28, 37, RT[5])
    cv.leaf_cluster(27, 34, 4, "green", 2)
    cv.leaf_cluster(27, 32, 4, "foliage", 2)
    cv.set(26, 31, PK[5])
    cv.set(28, 32, YL[5])

    # Center double-door meeting stiles, lower kick panels, brass handles & glass glint
    cv.vline(23, 24, 42, W[5])
    cv.vline(24, 24, 42, CW[2])
    cv.hline(18, 29, 31, CW[4])
    cv.rect(18, 39, 22, 42, W[4])
    cv.rect(19, 40, 21, 41, CW[3])
    cv.rect(25, 39, 29, 42, W[4])
    cv.rect(26, 40, 28, 41, CW[3])
    # Brass door handles
    cv.vline(22, 33, 35, YL[4])
    cv.vline(25, 33, 35, YL[3])
    # Door glass glint
    cv.line(19, 29, 21, 27, GL[5])
    cv.line(26, 36, 28, 34, GL[5])

    # Welcoming stone threshold step + flanking exterior terracotta flower pots!
    cv.rect(15, 43, 32, 45, ST[4])
    cv.hline(15, 32, 43, ST[6])
    cv.hline(15, 32, 45, ST[1])

    # Two cute exterior terracotta pots welcoming visitors beside the doorway
    # Left pot (x=11..15, y=39..45)
    cv.rect(11, 41, 14, 44, RT[4])
    cv.vline(14, 41, 44, RT[3])
    cv.hline(10, 15, 40, RT[5])
    cv.hline(11, 14, 45, BR[1])
    cv.leaf_cluster(12, 38, 4, "foliage", 2)
    cv.set(11, 37, PK[5])
    cv.set(13, 37, PK[4])
    # Right pot (x=33..37, y=39..45)
    cv.rect(33, 41, 36, 44, RT[4])
    cv.vline(36, 41, 44, RT[3])
    cv.hline(32, 37, 40, RT[5])
    cv.hline(33, 36, 45, BR[1])
    cv.leaf_cluster(34, 38, 5, "foliage", 2)
    cv.set(34, 37, YL[5])
    cv.set(36, 38, PAL["orange"][4])

    return cv.img


# ==============================================================================
# 2. mo2k-c14-raised-veggie-bed (3x2 = 48x32, Class A)
# Raised cedar community-garden planter box thriving with staked red cherry
# tomatoes, leafy lettuce, and marigolds
# ==============================================================================
def gen_raised_veggie_bed() -> Image.Image:
    cv = Canvas(3, 2)
    CD = PAL["cedar"]
    WD = PAL["wood"]
    SL = PAL["soil"]
    EA = PAL["earth"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    LW = PAL["lawn"]
    RD = PAL["red"]
    OR = PAL["orange"]
    YL = PAL["yellow"]
    SW = PAL["straw"]
    ST = PAL["steel"]
    CR = PAL["cream"]

    # Ground contact shadow
    cv.rect(4, 28, 46, 30, PAL["pavement"][0])
    cv.rect(5, 28, 45, 29, PAL["asphalt"][0])

    # --- 1) Class A Rectangular Raised Cedar Box (x=2..44, vertical walls!) ---
    # 3/4 Top rim & deep soil bed (y=10..19 -> 10px deep rectangular top plane!)
    cv.rect(2, 10, 44, 19, CD[4])
    cv.box_outline(2, 10, 44, 19, WD[1])
    # Top cedar board highlights
    cv.hline(3, 43, 11, CD[5])
    cv.vline(3, 11, 18, CD[5])
    cv.vline(43, 11, 18, CD[3])

    # Inside dark fertile soil bed (x=5..41, y=12..17)
    cv.rect(5, 12, 41, 17, SL[1])
    cv.hline(5, 41, 12, SL[0])  # inner back rim shadow
    # Furrowed soil texture rows & rich humus crumbs
    for sy in (13, 15, 17):
        for sx in range(6, 41, 3):
            cv.set(sx, sy, SL[2])
            cv.set(sx + 1, sy, EA[1])
    for sx in range(7, 40, 5):
        cv.set(sx, 14, SL[0])
        cv.set(sx + 2, 16, SL[3])

    # 4 corner 3x3 cedar post caps + dark steel corner brackets
    for px0, py0 in [(2, 10), (42, 10), (2, 17), (42, 17)]:
        cv.rect(px0, py0, px0 + 2, py0 + 2, CD[5])
        cv.box_outline(px0, py0, px0 + 2, py0 + 2, WD[1])
        cv.set(px0 + 1, py0 + 1, CD[6])

    # Crisp 1px front rim lip (y=19) + 1px under-lip eave shadow (y=20)
    cv.hline(3, 43, 18, CD[5])
    cv.hline(3, 43, 19, CD[6])
    cv.set(2, 19, WD[1])
    cv.set(44, 19, WD[1])
    cv.hline(2, 44, 20, WD[1])

    # Front vertical planked cedar wall (y=21..28, 8px tall, strict vertical sides!)
    cv.rect(2, 21, 44, 28, CD[3])
    cv.vline(2, 20, 28, WD[0])
    cv.vline(44, 20, 28, WD[0])
    cv.hline(2, 44, 28, WD[0])

    # 3 horizontal cedar boards with wood grain & plank seams
    cv.hline(3, 43, 21, CD[4])
    cv.hline(3, 43, 23, WD[2])
    cv.hline(3, 43, 24, CD[4])
    cv.hline(3, 43, 26, WD[2])
    cv.hline(3, 43, 27, CD[2])
    for gx, gy in [(10, 22), (18, 25), (27, 22), (35, 25), (14, 27), (31, 27)]:
        cv.hline(gx, gx + 3, gy, CD[5] if gy < 26 else CD[3])
    # Center vertical support batten & corner steel L-brackets
    cv.rect(22, 21, 24, 27, CD[4])
    cv.vline(22, 21, 27, WD[2])
    cv.vline(24, 21, 27, WD[2])
    for bx in (3, 42):
        cv.rect(bx, 21, bx + 1, 27, ST[1])
        cv.set(bx, 22, ST[4])
        cv.set(bx, 26, ST[4])

    # --- 2) Lush Thriving Crops Rising Out of Soil Bed ---
    # Zone A (Left x=6..19): Staked Cherry Tomato Vines!
    # Three bamboo stakes + top cross-tie bar
    for sx in (8, 13, 18):
        cv.vline(sx, 2, 15, SW[3])
        cv.vline(sx - 1 if sx == 18 else sx, 2, 5, SW[4])
        cv.set(sx, 1, SW[5])
    cv.hline(7, 19, 4, SW[4])

    # Layered organic tomato vine foliage clusters
    tomato_leaves = [
        (8, 12, 2), (11, 13, 2), (15, 13, 2), (18, 12, 2),
        (7, 9, 3), (10, 10, 3), (13, 9, 4), (16, 10, 3), (19, 9, 2),
        (8, 6, 4), (12, 6, 5), (15, 7, 4), (17, 6, 3),
        (10, 4, 5), (14, 4, 4),
    ]
    for lx, ly, tone in tomato_leaves:
        cv.leaf_cluster(lx, ly, tone, "foliage", 2)

    # Plump glossy red & orange-ripe cherry tomatoes (2x2 with specular dot!)
    tomatoes = [
        (6, 10, True), (10, 11, True), (14, 12, True), (17, 10, False),
        (8, 7, True), (12, 8, True), (16, 7, True), (11, 5, False), (15, 4, True),
    ]
    for tx, ty, ripe_red in tomatoes:
        if ripe_red:
            cv.set(tx, ty, RD[4])
            cv.set(tx + 1, ty, RD[3])
            cv.set(tx, ty + 1, RD[3])
            cv.set(tx + 1, ty + 1, RD[1])
            cv.set(tx, ty, PAL["white"][6] if (tx + ty) % 3 == 0 else RD[5])
        else:
            cv.set(tx, ty, OR[5])
            cv.set(tx + 1, ty, OR[4])
            cv.set(tx, ty + 1, OR[3])
            cv.set(tx + 1, ty + 1, RD[2])

    # Zone B (Center x=21..31): Two rows of ruffled leafy butterhead/romaine lettuce!
    def draw_lettuce(cx: int, cy: int) -> None:
        # Outer dark ruffled leaves
        for dx, dy, col in [
            (-2, 0, FL[2]), (2, 0, FL[1]), (-2, 1, FL[1]), (2, 1, FL[0]),
            (-1, -2, FL[4]), (0, -2, LW[5]), (1, -2, GR[4]),
            (-2, -1, FL[5]), (-1, -1, FL[6]), (0, -1, GR[5]), (1, -1, LW[5]), (2, -1, FL[3]),
            (-1, 0, FL[5]), (0, 0, FL[6]), (1, 0, LW[4]),
            (-1, 1, LW[4]), (0, 1, FL[3]), (1, 1, FL[1]),
        ]:
            cv.set(cx + dx, cy + dy, col)

    # Back row (2 heads) & Front row (2 heads), keeping rich dark soil visible around front!
    draw_lettuce(23, 10)
    draw_lettuce(29, 10)
    draw_lettuce(22, 14)
    draw_lettuce(28, 14)

    # Zone C (Right x=32..41): Bushy golden-orange & sunny-yellow Marigolds + wooden plant tag!
    for lx, ly, tone in [
        (33, 14, 2), (36, 15, 2), (39, 14, 1),
        (33, 11, 3), (36, 11, 4), (39, 11, 3),
        (35, 9, 4), (38, 9, 3),
    ]:
        cv.leaf_cluster(lx, ly, tone, "foliage", 2)

    # Ruffled golden marigold blooms
    marigolds = [
        (33, 9, True), (37, 8, False), (40, 10, True),
        (34, 13, False), (38, 13, True),
    ]
    for mx, my, is_orange in marigolds:
        r = OR if is_orange else YL
        cv.set(mx, my - 1, r[5])
        cv.set(mx - 1, my, r[5])
        cv.set(mx, my, OR[3] if not is_orange else RD[3])
        cv.set(mx + 1, my, r[4])
        cv.set(mx, my + 1, r[3])
        cv.set(mx + 1, my + 1, r[2])

    # Small cream wooden plant label marker stuck in front-right soil
    cv.rect(40, 13, 41, 15, CR[6])
    cv.set(40, 14, FL[3])
    cv.set(40, 16, CD[3])

    return cv.img


# ==============================================================================
# 3. mo2k-c14-potting-bench-gd (3x2 = 48x32, Class A)
# Rustic wooden garden potting bench topped with stacked terracotta pots,
# potting-soil bag, trowel, and green watering can
# ==============================================================================
def gen_potting_bench_gd() -> Image.Image:
    cv = Canvas(3, 2)
    CD = PAL["cedar"]
    WD = PAL["wood"]
    RT = PAL["rooftile"]
    BR = PAL["brick"]
    SL = PAL["soil"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    MD = PAL["midori"]
    ST = PAL["steel"]
    CR = PAL["cream"]
    YL = PAL["yellow"]
    PK = PAL["pink"]

    # Ground contact shadow under bench & right watering can
    cv.rect(3, 28, 46, 30, PAL["pavement"][0])
    cv.rect(4, 28, 45, 29, PAL["asphalt"][0])

    # --- 1) Rustic Potting Bench Structure (x=2..35, strict vertical Class A) ---
    # Rear depth-offset back legs (x=5..6, x=31..32, y=17..27)
    cv.rect(5, 17, 6, 27, WD[1])
    cv.rect(31, 17, 32, 27, WD[1])

    # Lower slatted storage shelf (x=4..33, y=22..26)
    cv.rect(4, 22, 33, 25, CD[2])
    cv.hline(4, 33, 22, CD[3])
    cv.hline(4, 33, 25, WD[2])
    cv.hline(4, 33, 26, WD[0])
    for sx in range(7, 32, 4):
        cv.vline(sx, 22, 25, WD[1])

    # Potting-soil bag resting plumply on lower shelf (x=6..19, y=18..25)
    cv.rect(7, 19, 18, 24, CR[5])
    cv.hline(8, 17, 18, CR[6])
    cv.vline(6, 20, 24, CR[4])
    cv.vline(19, 20, 24, CR[3])
    cv.hline(7, 18, 24, CR[2])
    cv.hline(7, 18, 25, WD[1])
    # Green garden brand stripe & leaf icon on soil bag
    cv.rect(9, 20, 16, 22, GR[3])
    cv.hline(9, 16, 20, GR[4])
    cv.set(12, 21, CR[6])
    cv.set(13, 21, CR[6])
    cv.hline(10, 15, 23, SL[2])

    # Spare nested terracotta pots on right side of lower shelf (x=22..30, y=19..25)
    cv.rect(22, 21, 25, 24, RT[3])
    cv.hline(21, 26, 20, RT[4])
    cv.rect(27, 20, 30, 24, BR[4])
    cv.hline(26, 31, 19, RT[5])

    # Back hutch / slatted tool-hanging backboard rail (x=3..34, y=2..8)
    cv.rect(3, 2, 34, 8, WD[1])
    cv.rect(4, 3, 33, 5, CD[4])
    cv.hline(3, 34, 2, CD[5])
    cv.hline(4, 33, 5, WD[2])
    cv.hline(4, 33, 6, CD[3])
    cv.hline(4, 33, 7, WD[2])
    cv.vline(3, 2, 8, WD[0])
    cv.vline(4, 3, 7, CD[5])
    cv.vline(33, 3, 7, CD[2])
    cv.vline(34, 2, 8, WD[0])
    # Tiny hanging pruners & garden twine on back rail
    cv.vline(15, 4, 7, ST[4])
    cv.set(14, 7, ST[5])
    cv.set(16, 7, ST[3])
    cv.rect(29, 4, 30, 6, PAL["straw"][4])

    # Class A 3/4 Rectangular Tabletop (x=2..35, y=8..15 -> 8px deep flat worktop!)
    cv.rect(2, 8, 35, 14, CD[4])
    cv.box_outline(2, 8, 35, 14, WD[1])
    cv.hline(3, 34, 9, CD[5])
    cv.hline(3, 34, 11, CD[3])  # plank seam
    cv.hline(3, 34, 12, CD[5])
    # Crisp 1px bright front edge (y=15) + 2px front apron & eave shadow (y=16..17)
    cv.hline(2, 35, 15, CD[6])
    cv.set(2, 15, WD[1])
    cv.set(35, 15, WD[1])
    cv.hline(2, 35, 16, WD[2])
    cv.hline(3, 34, 17, WD[0])

    # Sturdy Front Vertical Legs (x=3..4 and x=33..34, y=16..29)
    for lx in (3, 33):
        cv.rect(lx, 16, lx + 2, 29, CD[4])
        cv.vline(lx, 16, 29, WD[1])
        cv.vline(lx + 1, 17, 28, CD[5])
        cv.vline(lx + 2, 16, 29, WD[2])
        cv.hline(lx, lx + 2, 29, WD[0])

    # --- 2) Props on Tabletop ---
    # Left (x=5..12): Stacked terracotta clay pots (2 nested tall stack + 1 small pot)
    cv.rect(6, 9, 10, 12, RT[3])
    cv.vline(6, 9, 12, RT[4])
    cv.hline(5, 11, 8, RT[5])
    cv.hline(5, 11, 6, RT[5])
    cv.rect(6, 7, 10, 7, BR[3])
    cv.hline(6, 10, 5, SL[1])  # dark hollow rim of top stacked pot

    cv.rect(12, 10, 14, 13, BR[5])
    cv.hline(11, 15, 10, RT[5])

    # Center (x=17..24): Freshly potted blooming herb/fern + spilled dark potting soil mound
    cv.ellipse(22, 12.5, 3.2, 1.5, SL[1])
    cv.set(20, 13, SL[2])
    cv.set(24, 12, SL[0])
    cv.rect(17, 9, 21, 12, RT[4])
    cv.vline(21, 9, 12, RT[2])
    cv.hline(16, 22, 8, RT[5])
    cv.leaf_cluster(18, 6, 4, "foliage", 2)
    cv.leaf_cluster(20, 6, 4, "green", 2)
    cv.leaf_cluster(19, 4, 5, "foliage", 2)
    cv.set(18, 4, PK[5])
    cv.set(21, 5, PK[4])

    # Right of tabletop (x=25..32): Steel hand trowel resting diagonally
    cv.line(25, 12, 28, 10, ST[5])
    cv.line(26, 13, 29, 11, ST[3])
    cv.set(25, 13, ST[6])
    cv.line(29, 10, 32, 8, PAL["red"][3])
    cv.set(32, 8, PAL["red"][4])

    # --- 3) Classic Forest-Green Metal Watering Can on Right (x=32..46, y=14..29) ---
    # Tapered 2px diagonal spout rising cleanly from lower front (x=37,y=25) to brass rose (x=32..34,y=17..19)
    for sx, sy in [(37, 25), (36, 23), (35, 21), (34, 19)]:
        cv.set(sx, sy, GR[4])
        cv.set(sx, sy + 1, GR[2])
        cv.set(sx + 1, sy + 1, MD[1])
    # Brass sprinkler rose head at tip (x=32..34, y=17..19)
    cv.rect(32, 17, 34, 19, YL[3])
    cv.set(32, 17, YL[5])
    cv.set(33, 17, YL[4])
    cv.set(33, 18, YL[4])
    cv.set(32, 19, YL[2])

    # Arched top & rear loop handle (x=38..46, y=14..25)
    cv.hline(39, 43, 14, GR[4])
    cv.set(38, 15, GR[3])
    cv.set(38, 16, GR[2])
    cv.set(44, 15, GR[3])
    cv.vline(45, 17, 24, GR[3])
    cv.vline(46, 18, 23, MD[1])
    cv.set(44, 25, MD[1])

    # Cylindrical watering can body (x=37..44, y=17..28) with 4px 3/4 elliptical top!
    cv.rect(37, 19, 44, 28, GR[2])
    cv.vline(37, 19, 28, MD[1])
    cv.vline(38, 19, 28, GR[3])
    cv.vline(39, 19, 28, GR[4])  # cylindrical highlight rib
    cv.vline(43, 19, 28, GR[1])
    cv.vline(44, 19, 28, MD[0])
    cv.hline(38, 43, 29, MD[0])
    # Brass accent band
    cv.hline(38, 43, 23, YL[3])
    cv.set(39, 23, YL[5])
    # 4px elliptical top cap (y=16..19) with half-shield & water opening
    cv.hline(38, 43, 16, GR[4])
    cv.hline(37, 44, 17, GR[5])
    cv.rect(38, 17, 40, 18, PAL["glass"][3])  # open water fill hole
    cv.rect(41, 17, 43, 18, GR[4])  # top splash hood
    cv.hline(38, 43, 19, GR[5])

    return cv.img


# ==============================================================================
# 4. mo2k-c14-botanical-cactus (3x3 = 48x48, Class C)
# Sculptural botanical-garden arid rock bed bursting with tall saguaro/columnar
# cacti, golden barrels, and blue agave
# ==============================================================================
def gen_botanical_cactus() -> Image.Image:
    cv = Canvas(3, 3)
    ST = PAL["stone"]
    FS = PAL["flagstone"]
    KN = PAL["kinari"]
    EA = PAL["earth"]
    CR = PAL["cream"]
    SW = PAL["straw"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    MD = PAL["midori"]
    TL = PAL["teal"]
    GL = PAL["glass"]
    YL = PAL["yellow"]
    OR = PAL["orange"]
    RD = PAL["red"]
    PK = PAL["pink"]

    # Ground contact shadow under irregular boulder ring
    cv.shadow_ellipse(24, 37, 21, 8.5)
    cv.shadow_ellipse(25, 39, 19, 7.0)

    # --- 1) Sculpted Arid Sandy Mound & Natural Sandstone Boulder Border ---
    # Raised warm desert sand & crushed gravel bed
    cv.ellipse(23.5, 34.0, 19.5, 9.0, EA[3])
    cv.ellipse(23.0, 33.0, 17.5, 7.8, EA[4])
    cv.ellipse(21.5, 32.0, 14.0, 6.2, CR[3])
    # Sand ripples & scattered desert pebbles
    for px, py, col in [
        (11, 33, EA[5]), (14, 36, SW[4]), (19, 35, EA[2]), (24, 37, CR[4]),
        (29, 34, EA[2]), (33, 36, SW[4]), (16, 31, CR[4]), (27, 30, EA[5]),
        (21, 39, ST[3]), (31, 38, ST[4]), (13, 37, FS[3]),
    ]:
        cv.set(px, py, col)
        cv.set(px + 1, py, col)

    def draw_boulder(cx: int, cy: int, w: int, h: int, warm: bool = False) -> None:
        r = KN if warm else ST
        # Faceted 3/4 boulder: bright top facet, mid front facet, dark base crevice
        cv.ellipse(cx, cy, w / 2, h / 2, r[2])
        cv.ellipse(cx - 0.4, cy - 0.7, max(1.2, w / 2 - 0.8), max(1.0, h / 2 - 1.0), r[4])
        cv.ellipse(cx - 0.8, cy - 1.3, max(1.0, w / 2 - 1.6), max(0.8, h / 3), r[5])
        # Bottom shadow rim
        for bx in range(int(cx - w // 2), int(cx + w // 2) + 1):
            cv.set(bx, int(cy + h // 2), ST[0])

    # Back-rim boulders (drawn before plants)
    for bx, by, bw, bh, wm in [
        (9, 27, 7, 5, False), (16, 25, 8, 5, True), (25, 25, 8, 5, False),
        (34, 26, 7, 5, True), (40, 29, 7, 5, False), (5, 31, 6, 5, True),
    ]:
        draw_boulder(bx, by, bw, bh, wm)

    # --- 2) Back-Right: Overlapping Prickly-Pear / Opuntia Paddle Cactus (x=27..42, y=9..31) ---
    def draw_paddle(cx: int, cy: int, rx: float, ry: float) -> None:
        cv.ellipse(cx, cy, rx, ry, MD[1])
        cv.ellipse(cx - 0.3, cy - 0.3, max(1.0, rx - 0.7), max(1.0, ry - 0.7), MD[3])
        cv.ellipse(cx - 0.8, cy - 0.8, max(0.8, rx - 1.4), max(0.8, ry - 1.4), MD[5])
        # Tiny pale spine tufts on paddle face
        cv.set(int(cx - 1), int(cy), CR[5])
        cv.set(int(cx + 1), int(cy + 1), CR[4])

    draw_paddle(32, 26, 4.2, 4.8)
    draw_paddle(37, 27, 3.6, 4.0)
    draw_paddle(30, 19, 3.6, 4.2)
    draw_paddle(36, 20, 3.8, 4.2)
    draw_paddle(33, 13, 3.0, 3.6)
    draw_paddle(39, 15, 2.8, 3.2)
    # Ruby-red & orange prickly-pear tunas/fruits perched along upper paddle rims!
    for fx, fy, col1, col2 in [
        (32, 9, RD[5], RD[3]), (34, 9, OR[5], RD[4]),
        (39, 11, RD[5], RD[2]), (28, 15, OR[5], RD[3]), (41, 17, RD[4], RD[2]),
    ]:
        cv.set(fx, fy, col1)
        cv.set(fx, fy + 1, col2)

    # --- 3) Center-Left Hero: Tall Ribbed Saguaro Columnar Cactus (x=10..26, y=2..33) ---
    # Main trunk x=16..21, y=3..33 (6px wide fluted column)
    for y in range(4, 34):
        cv.set(16, y, FL[1])
        cv.set(17, y, FL[5])  # sunlit left rib
        cv.set(18, y, GR[3])  # rib groove
        cv.set(19, y, FL[4])  # center-right rib
        cv.set(20, y, FL[2])  # shaded rib
        cv.set(21, y, FL[0])  # deep right outline
    # Rounded crown of main saguaro trunk
    cv.hline(17, 20, 3, FL[4])
    cv.set(17, 3, FL[5])
    cv.hline(17, 20, 33, FL[1])

    # Left upturned saguaro arm (elbow at y=20..22, rising x=11..14, y=10..21)
    cv.rect(13, 19, 16, 22, FL[3])
    cv.hline(13, 15, 19, FL[5])
    cv.hline(12, 16, 22, FL[1])
    for y in range(11, 22):
        cv.set(11, y, FL[1])
        cv.set(12, y, FL[5])
        cv.set(13, y, GR[3])
        cv.set(14, y, FL[1])
    cv.hline(12, 13, 10, FL[5])

    # Right upturned saguaro arm (elbow at y=23..25, rising x=23..26, y=14..24)
    cv.rect(21, 22, 24, 25, FL[2])
    cv.hline(22, 24, 22, FL[4])
    cv.hline(21, 25, 25, FL[0])
    for y in range(15, 25):
        cv.set(23, y, FL[4])
        cv.set(24, y, GR[2])
        cv.set(25, y, FL[2])
        cv.set(26, y, FL[0])
    cv.hline(24, 25, 14, FL[4])

    # Tiny pale spine glints along saguaro ribs + bright desert blossoms on crowns!
    for sy in range(6, 31, 4):
        cv.set(15, sy, CR[5])
        cv.set(19, sy + 1, FL[6])
    # Pink desert cactus flowers crowning main trunk & left arm
    cv.set(18, 1, PK[5])
    cv.set(19, 1, YL[5])
    cv.hline(17, 20, 2, PK[4])
    cv.set(12, 8, PK[5])
    cv.set(13, 9, PK[3])
    cv.set(24, 13, PK[4])

    # --- 4) Foreground-Left: Sculptural Spiky Blue Agave Rosette (x=4..16, y=23..37) ---
    agave_blades = [
        # (dx_end, dy_end, hi_tone)
        (0, -8, True), (-5, -6, True), (5, -5, True),
        (-7, -2, True), (6, -1, False),
        (-6, 3, True), (5, 3, False), (-2, 5, False), (2, 5, False),
    ]
    acx, acy = 11, 31
    cv.ellipse(acx, acy, 3.2, 2.5, TL[0])
    for dx, dy, bright in agave_blades:
        c_main = TL[4] if bright else TL[2]
        c_edge = GL[6] if bright else TL[3]
        cv.line(acx, acy, acx + dx, acy + dy, c_main)
        cv.line(acx, acy + 1, acx + int(dx * 0.7), acy + int(dy * 0.7) + 1, TL[1])
        cv.set(acx + dx, acy + dy, c_edge)
        cv.set(acx + dx // 2, acy + dy // 2, TL[5] if bright else TL[3])
    cv.set(acx, acy - 1, GL[6])
    cv.set(acx - 1, acy, TL[4])

    # --- 5) Foreground-Center/Right: Twin Plump Ribbed Golden Barrel Cacti ---
    def draw_golden_barrel(cx: int, cy: int, r_x: int, r_y: int) -> None:
        # Lush emerald-green spherical ribbed cactus body
        for oy in range(-r_y, r_y + 1):
            for ox in range(-r_x, r_x + 1):
                d2 = (ox * ox) / max(1.0, (r_x + 0.4) ** 2) + (oy * oy) / max(1.0, (r_y + 0.4) ** 2)
                if d2 <= 1.0:
                    if d2 > 0.78:
                        col = FL[1] if ox <= 0 and oy <= 0 else FL[0]
                    elif ox < 0 and oy <= 0:
                        col = FL[5] if (ox + oy) % 2 == 0 else FL[4]
                    elif ox <= 1:
                        col = FL[3] if oy < r_y - 1 else FL[2]
                    else:
                        col = FL[2] if oy <= 0 else FL[1]
                    cv.set(cx + ox, cy + oy, col)
        # Dotted golden-yellow spine nodes along curved vertical ribs (not solid barcode stripes!)
        for ox in range(-r_x + 1, r_x, 2):
            for oy in range(-r_y + 1, r_y, 2):
                d2 = (ox * ox) / max(1.0, r_x * r_x) + (oy * oy) / max(1.0, r_y * r_y)
                if d2 <= 0.75:
                    cv.set(cx + ox, cy + oy, YL[5] if ox <= 0 else YL[3])
        # Fuzzy golden wool crown at 3/4 top center
        cv.hline(cx - 1, cx + 1, cy - r_y + 1, YL[5])
        cv.set(cx, cy - r_y, YL[5])
        cv.set(cx, cy - r_y + 2, OR[4])

    draw_golden_barrel(22, 34, 4, 4)
    draw_golden_barrel(30, 35, 3, 3)

    # Front natural boulder ring + small botanical display plaque
    for bx, by, bw, bh, wm in [
        (7, 38, 7, 5, False), (14, 41, 8, 5, True), (23, 42, 9, 5, False),
        (32, 41, 8, 5, True), (39, 37, 7, 5, False), (42, 33, 6, 5, True),
    ]:
        draw_boulder(bx, by, bw, bh, wm)

    # Small dark-steel botanical nameplate plaque at front-right (x=34..39, y=35..41)
    cv.vline(36, 38, 42, PAL["steel"][1])
    cv.rect(34, 35, 39, 37, PAL["steel"][2])
    cv.rect(35, 35, 38, 36, CR[6])
    cv.set(36, 36, FL[3])

    return cv.img


# ==============================================================================
# 5. mo2k-c14-rose-arch-trellis (3x3 = 48x48, Class C)
# Romantic white wrought-iron botanical garden archway heavily garlanded with
# deep-crimson and pink climbing roses
# ==============================================================================
def gen_rose_arch_trellis() -> Image.Image:
    cv = Canvas(3, 3)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["stone"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    RD = PAL["red"]
    MP = PAL["maple"]
    PK = PAL["pink"]

    # Ground contact shadows under left and right trellis bases + faint arch cast shadow
    cv.shadow_ellipse(10.5, 43.0, 6.0, 2.6)
    cv.shadow_ellipse(37.5, 43.0, 6.0, 2.6)
    cv.hline(16, 32, 44, PAL["pavement"][0])

    # --- 1) Class C 3/4 White Wrought-Iron Lattice Archway ---
    # Depth-offset BACK posts & back arch rib first (darker coolwhite[1..3], shifted up 3px)
    # Left back post x=12..13, y=15..40; Right back post x=34..35, y=15..40
    for bx in (12, 34):
        cv.rect(bx, 15, bx + 1, 39, CW[2])
        cv.vline(bx, 15, 39, CW[3])
        # Back stone plinth block (3/4 cap)
        cv.rect(bx - 1, 39, bx + 2, 41, ST[3])
        cv.hline(bx - 1, bx + 2, 39, ST[5])

    # Back arch curve connecting x=12..35 (y=4..15)
    for deg in range(0, 181, 3):
        rad = math.radians(deg)
        ax = int(round(23.5 - 11.5 * math.cos(rad)))
        ay = int(round(15.0 - 11.0 * math.sin(rad)))
        cv.set(ax, ay, CW[2])
        cv.set(ax, ay + 1, CW[1])

    # Side trellis rungs connecting front & back posts (3/4 lattice depth!)
    for ry in range(18, 40, 4):
        # Left side lattice
        cv.line(7, ry + 2, 12, ry, CW[3])
        cv.line(7, ry, 12, ry + 1, CW[2])
        # Right side lattice
        cv.line(35, ry, 40, ry + 2, CW[3])
        cv.line(35, ry + 1, 40, ry, CW[2])

    # Overhead 3/4 vault lattice bars connecting back arch to front arch
    for deg in range(15, 170, 18):
        rad = math.radians(deg)
        bx = int(round(23.5 - 11.5 * math.cos(rad)))
        by = int(round(15.0 - 11.0 * math.sin(rad)))
        fx = int(round(23.5 - 16.5 * math.cos(rad)))
        fy = int(round(18.0 - 11.5 * math.sin(rad)))
        cv.line(bx, by, fx, fy, CW[3])

    # FRONT white wrought-iron posts (Left x=7..8, Right x=39..40, y=18..43)
    for fx in (7, 39):
        cv.vline(fx - 1, 18, 42, CW[0])
        cv.vline(fx, 18, 42, W[6])
        cv.vline(fx + 1, 18, 42, CW[4])
        cv.vline(fx + 2, 18, 42, CW[0])
        # Front 3/4 stone plinth base (y=41..44)
        cv.rect(fx - 1, 41, fx + 2, 44, ST[4])
        cv.hline(fx - 1, fx + 2, 41, ST[6])
        cv.hline(fx - 1, fx + 2, 44, ST[1])

    # FRONT arch curve (x=7..40, y=6..18) + inner scrolled wrought-iron trim
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        ax = int(round(23.5 - 16.5 * math.cos(rad)))
        ay = int(round(18.0 - 11.5 * math.sin(rad)))
        cv.set(ax, ay - 1, CW[1])
        cv.set(ax, ay, W[6])
        cv.set(ax, ay + 1, CW[4])
        # Inner dainty arch ring keeping center walkthrough x=15..32 clear!
        ix = int(round(23.5 - 11.5 * math.cos(rad)))
        iy = int(round(19.0 - 8.5 * math.sin(rad)))
        cv.set(ix, iy, W[5])

    # Victorian finial scroll at top apex (x=23..24, y=1..5)
    cv.vline(23, 2, 5, W[6])
    cv.vline(24, 2, 5, CW[4])
    cv.hline(22, 25, 3, W[6])
    cv.set(23, 1, W[6])

    # --- 2) Lush Climbing Rose Foliage Garlands (zero geometric circles!) ---
    # Wrapping organically up both columns and thickly draping the arch crown
    foliage_nodes = [
        # Left column climbing vine
        (8, 37, 2, 2), (10, 34, 3, 2), (7, 31, 3, 2), (11, 28, 2, 2),
        (8, 25, 4, 3), (11, 22, 3, 2), (7, 19, 4, 3), (10, 16, 4, 3),
        # Arch left shoulder
        (9, 13, 4, 3), (12, 10, 5, 3), (15, 8, 5, 3), (13, 13, 3, 2),
        # Arch crown & hanging tendrils
        (18, 6, 5, 3), (21, 5, 5, 3), (24, 6, 4, 3), (27, 5, 5, 3), (30, 7, 4, 3),
        (17, 10, 3, 2), (21, 9, 3, 2), (26, 9, 3, 2), (30, 10, 3, 2),
        # Arch right shoulder
        (33, 9, 4, 3), (36, 11, 4, 3), (38, 14, 3, 3), (35, 14, 2, 2),
        # Right column climbing vine
        (40, 18, 4, 3), (37, 21, 3, 2), (40, 24, 3, 3), (37, 28, 2, 2),
        (40, 31, 3, 2), (38, 35, 2, 2), (40, 38, 2, 2),
    ]
    for lx, ly, tone, sz in foliage_nodes:
        cv.leaf_cluster(lx, ly, tone, "foliage", sz)

    # Trailing emerald vine tendrils hanging delicately below the arch curve
    for tx, ty0, tlen in [(15, 12, 4), (20, 11, 3), (28, 11, 4), (33, 13, 4)]:
        for dy in range(tlen):
            cv.set(tx + (dy % 2), ty0 + dy, GR[3 if dy < 2 else 2])

    # --- 3) Abundant Deep-Crimson, Ruby & Blush-Pink Roses + Buds ---
    # Large 3x3 hero roses
    roses_large = [
        (8, 20, "red"), (11, 13, "maple"), (15, 9, "pink"),
        (19, 6, "red"), (23, 7, "pink"), (27, 6, "maple"),
        (31, 8, "red"), (35, 11, "pink"), (39, 16, "red"),
        (9, 29, "pink"), (39, 25, "maple"), (38, 33, "pink"),
    ]
    for rx, ry, rmp in roses_large:
        cv.rose_bloom(rx, ry, rmp, large=True)

    # Smaller 2x2 rosebuds & side blooms
    roses_small = [
        (7, 35, "red"), (11, 25, "red"), (6, 15, "pink"), (13, 7, "red"),
        (17, 11, "maple"), (21, 4, "pink"), (25, 10, "red"), (29, 10, "pink"),
        (34, 7, "maple"), (41, 20, "pink"), (36, 20, "red"), (40, 29, "red"),
        (39, 37, "red"), (10, 38, "pink"),
    ]
    for rx, ry, rmp in roses_small:
        cv.rose_bloom(rx, ry, rmp, large=False)

    # Romantic fallen rose petals on the ground around the plinths
    for px, py, c in [
        (13, 43, PK[4]), (15, 44, RD[4]), (12, 45, PK[5]),
        (33, 44, RD[4]), (35, 43, PK[4]), (32, 45, PK[5]),
    ]:
        cv.set(px, py, c)

    return cv.img


# ==============================================================================
# 6. mo2k-c14-garden-wheelbar (2x2 = 32x32, Class C)
# Classic forest-green metal garden wheelbarrow filled with rich soil and fresh
# saplings beside a rake and spade
# ==============================================================================
def gen_garden_wheelbar() -> Image.Image:
    cv = Canvas(2, 2)
    GR = PAL["green"]
    MD = PAL["midori"]
    FL = PAL["foliage"]
    SL = PAL["soil"]
    CD = PAL["cedar"]
    WD = PAL["wood"]
    SW = PAL["straw"]
    ST = PAL["steel"]
    AS = PAL["asphalt"]
    YL = PAL["yellow"]
    OR = PAL["orange"]
    RD = PAL["red"]
    RT = PAL["rooftile"]

    # Ground contact shadow
    cv.shadow_ellipse(16.5, 28.0, 13.0, 2.5)

    # --- 1) Background Leaning Garden Tools (Left x=2..14, y=2..28) ---
    # A) Long-handled Fanned Leaf Rake (separated tines up top at x=6..14, y=2..6!)
    cv.line(10, 7, 9, 25, SW[4])
    cv.line(11, 7, 10, 25, CD[3])
    # Crisp horizontal rake spreader bar + 5 separated 1px vertical tines (with air gaps!)
    cv.hline(6, 14, 6, OR[3])
    cv.hline(8, 12, 7, OR[2])
    for tx in (6, 8, 10, 12, 14):
        cv.vline(tx, 2, 5, OR[4] if tx <= 10 else OR[3])
        cv.set(tx, 2, YL[5] if tx <= 10 else YL[4])

    # B) D-Handle Steel Garden Spade (x=2..6, y=5..28)
    # Red D-grip top handle
    cv.hline(3, 5, 5, RD[4])
    cv.set(3, 6, RD[3])
    cv.set(5, 6, RD[2])
    cv.hline(3, 5, 7, RD[3])
    # Ash wood shaft
    cv.vline(4, 8, 20, CD[5])
    cv.vline(5, 8, 20, WD[3])
    # Gleaming tapered steel spade blade (x=2..6, y=21..28)
    cv.rect(2, 21, 6, 26, ST[4])
    cv.hline(2, 6, 21, ST[2])
    cv.vline(2, 22, 26, ST[6])
    cv.vline(6, 22, 26, ST[2])
    cv.hline(3, 5, 27, ST[4])
    cv.set(4, 28, ST[5])

    # --- 2) Forest-Green Metal Wheelbarrow (3/4 Top-Side View Facing Right) ---
    # Back steel V-support leg (higher & darker for Class C depth offset!)
    cv.line(12, 21, 13, 26, ST[1])
    cv.line(13, 26, 16, 22, ST[1])

    # Back wooden/steel handle (x=4..10, y=14..15)
    cv.line(5, 14, 11, 15, WD[3])
    cv.hline(4, 5, 14, RD[2])

    # Front pneumatic rubber wheel (x=23..30, y=20..28)
    cv.ellipse(26.5, 24.0, 3.5, 3.8, AS[0])
    cv.ellipse(26.5, 24.0, 2.6, 2.8, AS[2])
    cv.rect(26, 23, 27, 25, YL[4])  # bright yellow/brass wheel hub
    cv.set(26, 23, YL[5])
    # Axle bracket struts extending from frame to wheel hub
    cv.line(21, 22, 26, 24, GR[2])
    cv.line(21, 23, 26, 25, MD[0])

    # Sculpted Forest-Green Pressed-Steel Basin (x=9..26, y=12..24)
    # First draw the 3/4 open elliptical/rounded basin rim & rich soil interior (y=12..18, 7px deep!)
    for y in range(13, 24):
        # Sloped front nose & curved belly
        x_left = 9 + max(0, (y - 16) // 2)
        x_right = 26 - max(0, (y - 16) * 3 // 4)
        tone = GR[3] if y < 19 else (GR[2] if y < 22 else MD[1])
        cv.hline(x_left, x_right, y, tone)
        cv.set(x_left, y, MD[0])
        cv.set(x_right, y, MD[0])

    # Highlight along front-side steel cheek
    cv.hline(12, 22, 19, GR[4])
    cv.hline(13, 21, 23, MD[0])

    # 3/4 Open Tray Interior (x=10..25, y=12..18) filled with dark heaped soil!
    cv.ellipse(17.5, 15.2, 7.5, 3.2, GR[5])  # rolled pale-mint steel rim
    cv.ellipse(17.5, 15.2, 6.5, 2.4, SL[1])  # soil interior
    # Heaped dark potting soil mound rising above rim center
    cv.ellipse(17.5, 14.5, 5.5, 2.3, SL[2])
    cv.ellipse(16.8, 14.0, 4.0, 1.6, SL[3])
    cv.set(15, 15, SL[0])
    cv.set(19, 15, SL[0])
    cv.set(21, 14, SL[1])

    # Small tilted terracotta seedling pot + Two fresh leafy saplings in the soil!
    cv.rect(20, 12, 22, 14, RT[4])
    cv.hline(20, 22, 12, RT[5])
    # Sapling 1 (center-left, lush green leaves + yellow blossom)
    cv.vline(15, 10, 14, WD[4])
    cv.leaf_cluster(14, 9, 4, "foliage", 2)
    cv.leaf_cluster(16, 10, 5, "foliage", 2)
    cv.set(15, 7, FL[6])
    cv.set(13, 8, YL[5])
    # Sapling 2 (right-center, emerald sprout)
    cv.vline(20, 9, 12, FL[2])
    cv.leaf_cluster(20, 8, 4, "green", 2)
    cv.set(22, 8, PAL["pink"][5])

    # Front rolled rim lip overlapping bottom of soil (y=17..18) so tray encloses the soil!
    cv.hline(11, 24, 18, GR[5])
    cv.set(10, 17, GR[5])
    cv.set(25, 17, GR[4])

    # Front wooden/steel handle (x=4..12, y=17..19) & Front V-support leg (x=12..17, y=22..28)
    cv.line(5, 17, 13, 19, CD[5])
    cv.line(5, 18, 13, 20, WD[2])
    cv.rect(3, 17, 5, 18, RD[3])  # red grip
    cv.set(4, 17, RD[4])

    # Front steel V-leg (brighter & lower than back leg!)
    cv.line(12, 22, 14, 28, ST[4])
    cv.line(15, 28, 18, 23, ST[3])
    cv.set(14, 28, ST[2])

    return cv.img


# ==============================================================================
# 7. mo2k-c14-garden-hose-reel (2x2 = 32x32, Class C)
# Compact garden faucet post paired with a rolling bright-yellow coiled garden
# hose reel and brass spray nozzle
# ==============================================================================
def gen_garden_hose_reel() -> Image.Image:
    cv = Canvas(2, 2)
    ST = PAL["steel"]
    MD = PAL["midori"]
    GR = PAL["green"]
    SN = PAL["stone"]
    PV = PAL["pavement"]
    AS = PAL["asphalt"]
    YL = PAL["yellow"]
    OR = PAL["orange"]
    RD = PAL["red"]
    GL = PAL["glass"]

    # Ground contact shadows
    cv.rect(2, 28, 12, 29, PV[0])
    cv.shadow_ellipse(21.0, 28.0, 8.5, 2.4)

    # --- 1) Left: Compact Garden Faucet Post & Stone Splash Grate (x=2..11, y=5..28) ---
    # Stone drain splash pad (x=2..11, y=24..28)
    cv.rect(2, 24, 11, 27, SN[4])
    cv.hline(2, 11, 24, SN[6])
    cv.hline(2, 11, 28, SN[1])
    # Dark drain grate bars inside splash pad
    cv.rect(5, 25, 9, 26, AS[1])
    cv.set(6, 25, PV[3])
    cv.set(8, 25, PV[3])

    # Square cast-iron / stone standpipe post (x=3..7, y=5..25) with 3px 3/4 cap!
    cv.rect(3, 5, 7, 7, MD[4])
    cv.box_outline(3, 5, 7, 7, MD[0])
    cv.hline(4, 6, 6, MD[6])  # bright 3/4 post cap top
    cv.hline(3, 7, 7, MD[5])  # front cap edge
    cv.rect(3, 8, 7, 25, MD[2])
    cv.vline(3, 8, 25, MD[0])
    cv.vline(4, 8, 25, MD[4])
    cv.vline(7, 8, 25, MD[0])

    # Red star valve wheel + gleaming brass bib faucet tap (x=7..11, y=8..13)
    cv.hline(8, 10, 8, RD[4])
    cv.set(9, 7, RD[5])
    cv.set(9, 9, YL[3])
    cv.hline(7, 10, 10, YL[4])
    cv.set(8, 10, YL[5])
    cv.rect(10, 10, 11, 12, YL[3])
    cv.set(10, 11, YL[5])
    # Sparkling blue water drop beneath tap
    cv.set(10, 14, GL[6])
    cv.set(10, 15, GL[4])

    # Short yellow leader hose looping from lower post connection to reel hub
    cv.line(7, 19, 10, 22, YL[3])
    cv.line(10, 22, 14, 20, YL[4])

    # --- 2) Right: Rolling Bright-Yellow Coiled Hose Reel Cart (x=13..30, y=5..29) ---
    # Back wheel (depth-offset higher/darker at x=14..17, y=22..26)
    cv.rect(13, 22, 15, 26, AS[1])
    cv.set(14, 24, ST[4])

    # Tubular steel U-push-handle rising behind drum (x=16..26, y=5..14)
    cv.vline(16, 6, 14, ST[4])
    cv.vline(17, 6, 14, ST[2])
    cv.vline(25, 6, 14, ST[4])
    cv.vline(26, 6, 14, ST[1])
    # Green comfort-grip top handlebar (x=17..25, y=5..6)
    cv.hline(17, 25, 5, GR[4])
    cv.hline(17, 25, 6, GR[2])
    cv.set(16, 5, ST[5])
    cv.set(25, 5, ST[3])

    # Left & Right circular green/steel reel drum end-flanges + thick bright-yellow hose coils!
    # Left flange (x=14..15, y=12..23)
    cv.rect(14, 13, 15, 22, GR[2])
    cv.vline(14, 13, 22, MD[0])
    cv.set(15, 12, GR[4])
    cv.set(15, 23, MD[0])

    # Plump Cylindrical Drum of 5 distinct Bright-Yellow Coiled Hose wraps (x=16..25, y=12..23)
    for idx, hx in enumerate(range(16, 26, 2)):
        # Rounded top/bottom coil contour + bright cylindrical highlight & orange groove shadow!
        cv.vline(hx, 12, 23, YL[4])
        cv.vline(hx + 1, 13, 22, OR[3] if idx < 4 else YL[2])
        cv.set(hx, 12, YL[5])
        cv.set(hx + 1, 12, OR[2])  # notched top groove between coils!
        cv.set(hx, 13, YL[5])
        cv.set(hx, 14, YL[5])
        cv.set(hx + 1, 14, YL[3])
        cv.set(hx, 21, YL[3])
        cv.set(hx, 22, YL[2])
        cv.set(hx, 23, OR[2])
        cv.set(hx + 1, 23, AS[1])  # notched bottom shadow between coils!

    # Right drum flange (x=26..27, y=12..23) + hand crank (x=28..30, y=16..20)
    cv.rect(26, 13, 27, 22, GR[3])
    cv.vline(27, 13, 22, MD[0])
    cv.set(26, 12, GR[4])
    cv.set(26, 23, MD[0])
    # Side winding hand crank
    cv.hline(27, 29, 17, ST[4])
    cv.vline(29, 17, 20, ST[5])
    cv.rect(29, 19, 30, 20, RD[3])  # red crank knob

    # Front steel frame leg & right rubber cart wheel (lower/forward for 3/4 depth)
    cv.vline(17, 24, 28, ST[4])
    cv.hline(17, 19, 28, AS[1])
    cv.ellipse(26.0, 25.5, 2.5, 2.8, AS[0])
    cv.ellipse(26.0, 25.5, 1.5, 1.8, AS[2])
    cv.set(26, 25, ST[5])

    # Trailing bright-yellow hose loop on ground + Brass & Green trigger spray nozzle (x=11..23, y=26..30)
    for hx, hy, c in [
        (22, 25, YL[3]), (21, 26, YL[4]), (20, 27, YL[4]), (19, 28, YL[5]),
        (18, 28, YL[5]), (17, 28, YL[4]), (16, 28, YL[4]), (15, 27, YL[5]),
        (14, 27, YL[4]),
    ]:
        cv.set(hx, hy, c)
        cv.set(hx, hy + 1, OR[2])
    # Brass & green pistol-grip spray nozzle at x=11..13, y=26..28
    cv.rect(12, 26, 13, 27, GR[3])
    cv.set(13, 28, GR[1])  # pistol grip
    cv.set(11, 26, YL[5])  # brass spray tip
    cv.set(10, 26, YL[3])

    return cv.img


# ==============================================================================
# 8. mo2k-c14-beehive-box-eco (2x2 = 32x32, Class A)
# Pair of pastel-cream and mint stacked wooden eco-park Langstroth beehives
# with pitched tin roofs and tiny wildflowers
# ==============================================================================
def gen_beehive_box_eco() -> Image.Image:
    cv = Canvas(2, 2)
    CR = PAL["cream"]
    TL = PAL["teal"]
    ST = PAL["steel"]
    CW = PAL["coolwhite"]
    W = PAL["white"]
    CD = PAL["cedar"]
    WD = PAL["wood"]
    FL = PAL["foliage"]
    YL = PAL["yellow"]
    PK = PAL["pink"]
    IK = PAL["ink"]

    # Ground contact shadows under both hive stands
    cv.rect(2, 27, 16, 29, PAL["pavement"][0])
    cv.rect(16, 29, 30, 30, PAL["pavement"][0])
    cv.rect(3, 27, 15, 28, PAL["asphalt"][0])
    cv.rect(17, 28, 29, 29, PAL["asphalt"][0])

    def draw_langstroth_hive(
        x0: int,
        x1: int,
        y_top: int,
        supers: list[tuple[int, int]],
        body_ramp: list[tuple[int, int, int, int]],
    ) -> None:
        # 1) Class A Telescoping Pitched Galvanized Tin Roof (6px deep 3/4 roof plane!)
        rx0, rx1 = x0 - 1, x1 + 1
        # Sloped/gabled tin roof cap (y_top .. y_top+5)
        cv.hline(rx0 + 2, rx1 - 2, y_top, ST[3])
        cv.hline(rx0 + 1, rx1 - 1, y_top + 1, CW[5])
        cv.rect(rx0, y_top + 2, rx1, y_top + 4, CW[4])
        # Roof ridge & standing metal seams
        mid_x = (rx0 + rx1) // 2
        cv.hline(rx0 + 1, rx1 - 1, y_top + 2, W[6])
        for sx in (rx0 + 3, mid_x, rx1 - 3):
            cv.vline(sx, y_top + 2, y_top + 4, CW[2])
        cv.vline(rx0, y_top + 2, y_top + 5, ST[1])
        cv.vline(rx1, y_top + 2, y_top + 5, ST[1])
        # Crisp 1px bright front roof lip + 1px dark under-eave shadow
        cv.hline(rx0 + 1, rx1 - 1, y_top + 5, W[6])
        cv.hline(x0, x1, y_top + 6, body_ramp[0])

        # 2) Stacked Vertical-Walled Wooden Super Boxes (strict vertical edges!)
        last_y = y_top + 6
        for idx, (sy0, sy1) in enumerate(supers):
            cv.rect(x0, sy0, x1, sy1, body_ramp[4])
            cv.vline(x0, sy0, sy1, body_ramp[0])
            cv.vline(x0 + 1, sy0, sy1, body_ramp[5])
            cv.vline(x1 - 1, sy0, sy1, body_ramp[3])
            cv.vline(x1, sy0, sy1, body_ramp[0])
            if idx > 0:
                cv.hline(x0 + 1, x1 - 1, sy0, body_ramp[5])
            cv.hline(x0, x1, sy1, body_ramp[1])
            # Recessed carved hand-grip slot centered on each super box
            gx0 = (x0 + x1) // 2 - 2
            gx1 = gx0 + 4
            gy = (sy0 + sy1) // 2
            cv.hline(gx0, gx1, gy, body_ramp[1])
            cv.hline(gx0, gx1, gy + 1, body_ramp[3])
            last_y = sy1

        # 3) Bottom Sloped Cedar Alighting Board + Dark Bee Entrance Slot + Timber Stand
        by = last_y + 1
        cv.hline(x0 - 1, x1 + 1, by, CD[5])
        cv.hline(x0 - 1, x1 + 1, by + 1, WD[2])
        # Dark horizontal bee entrance slot
        ex0 = (x0 + x1) // 2 - 2
        cv.hline(ex0, ex0 + 4, by, IK[0])
        # Stand legs
        cv.rect(x0 + 1, by + 2, x0 + 2, by + 3, WD[2])
        cv.vline(x0 + 1, by + 2, by + 3, WD[0])
        cv.rect(x1 - 2, by + 2, x1 - 1, by + 3, WD[1])

    # Left Hive: Pastel-Cream 3-Super Stack (x=2..14, y_top=2)
    draw_langstroth_hive(
        2, 14, 2,
        supers=[(9, 13), (14, 18), (19, 23)],
        body_ramp=CR,
    )

    # Right Hive: Eco-Park Pastel-Mint 2-Super Stack (x=17..29, y_top=6, staggered forward)
    draw_langstroth_hive(
        17, 29, 6,
        supers=[(13, 18), (19, 24)],
        body_ramp=TL,
    )

    # --- 4) Wildflower Tufts & Tiny Buzzing Honeybees ---
    # Grass & clover/dandelion wildflowers around base stands
    for fx, fy, fcol in [
        (1, 27, YL[5]), (6, 28, PK[5]), (14, 28, YL[4]),
        (16, 29, PK[4]), (22, 29, YL[5]), (30, 28, PK[5]),
    ]:
        cv.set(fx, fy + 1, FL[3])
        cv.set(fx + 1 if fx < 30 else fx - 1, fy + 1, FL[4])
        cv.set(fx, fy, fcol)

    # 3 tiny golden honeybees (yellow pixel + dark stripe pixel + 1px white wing glint!)
    for bx, by in [(8, 21), (15, 11), (25, 22)]:
        cv.set(bx, by, YL[5])
        cv.set(bx + 1, by, IK[0])
        cv.set(bx, by - 1, W[6])

    return cv.img


# ==============================================================================
# 9. mo2k-c14-compost-rainbar (2x2 = 32x32, Class A)
# Eco-garden rain-harvesting oak/green barrel with brass spigot beside a
# ventilated slatted wooden compost bin
# ==============================================================================
def gen_compost_rainbar() -> Image.Image:
    cv = Canvas(2, 2)
    GR = PAL["green"]
    MD = PAL["midori"]
    CD = PAL["cedar"]
    WD = PAL["wood"]
    SL = PAL["soil"]
    FL = PAL["foliage"]
    ST = PAL["steel"]
    GL = PAL["glass"]
    YL = PAL["yellow"]
    OR = PAL["orange"]

    # Ground contact shadow
    cv.rect(2, 28, 30, 30, PAL["pavement"][0])
    cv.rect(3, 28, 29, 29, PAL["asphalt"][0])

    # --- 1) Left: Eco Rain-Harvesting Forest-Green/Oak Barrel (x=2..13, y=3..29) ---
    # Sturdy warm oak riser stand (x=2..13, y=24..29)
    cv.rect(2, 24, 13, 25, CD[5])
    cv.box_outline(2, 24, 13, 25, WD[1])
    cv.rect(3, 26, 4, 29, CD[3])
    cv.vline(3, 26, 29, WD[0])
    cv.rect(11, 26, 12, 29, WD[2])
    cv.vline(12, 26, 29, WD[0])

    # Cylindrical barrel body (x=2..13, y=7..23)
    for y in range(7, 24):
        cv.set(2, y, MD[0])
        cv.set(3, y, GR[2])
        cv.set(4, y, GR[3])
        cv.set(5, y, GR[4])  # sunlit cylindrical rib
        cv.set(6, y, GR[3])
        cv.set(7, y, GR[2])
        cv.set(8, y, GR[2])
        cv.set(9, y, GR[1])
        cv.set(10, y, MD[2])
        cv.set(11, y, MD[1])
        cv.set(12, y, GR[0])
        cv.set(13, y, MD[0])
    # Rounded bottom curve of barrel sitting on oak stand
    cv.hline(3, 12, 23, MD[1])
    cv.hline(4, 11, 24, MD[0])

    # Warm oak/iron barrel hoops at y=12 and y=18
    for hy in (12, 18):
        cv.hline(3, 12, hy, ST[2])
        cv.set(4, hy, ST[4])
        cv.set(5, hy, ST[5])

    # Class A Full Elliptical Top Cap (y=3..8 -> 6px tall ellipse top! Matches view34-guide OK barrel!)
    cv.ellipse(7.5, 5.5, 5.6, 2.7, MD[0])
    cv.ellipse(7.5, 5.5, 4.8, 2.1, GR[4])
    # Recessed rainwater mesh screen & shimmering blue water pool inside ellipse
    cv.ellipse(7.5, 5.4, 3.5, 1.3, GL[2])
    cv.hline(6, 9, 5, GL[4])
    cv.set(6, 5, GL[6])
    # Downspout diverter curved inlet pipe at top-left feeding into barrel mesh screen
    cv.rect(3, 2, 4, 4, ST[4])
    cv.vline(3, 2, 4, ST[5])
    cv.set(5, 4, ST[3])

    # Gleaming Brass Spigot at front (x=6..8, y=19..22) + dripping water drop + mini catch bucket!
    cv.set(7, 19, YL[5])  # T-handle
    cv.hline(6, 8, 19, YL[4])
    cv.rect(7, 20, 8, 21, YL[4])
    cv.set(7, 20, YL[5])
    cv.set(8, 22, GL[6])  # bright blue water droplet
    # Tiny galvanized catch cup resting on oak stand below spigot
    cv.rect(6, 25, 9, 28, ST[4])
    cv.hline(6, 9, 25, GL[5])
    cv.vline(9, 25, 28, ST[2])

    # --- 2) Right: Class A Ventilated Slatted Cedar Compost Bin (x=15..30, y=6..29) ---
    # Strict vertical left (x=15) & right (x=30) walls!
    # 6px deep 3/4 rectangular hinged wooden lid (y=6..11)
    cv.rect(15, 6, 30, 11, CD[4])
    cv.box_outline(15, 6, 30, 11, WD[1])
    cv.hline(16, 29, 7, CD[5])
    cv.hline(16, 29, 9, CD[3])  # lid plank seam
    cv.hline(16, 29, 10, CD[5])
    # Dark steel hinges at back of lid + front wooden lift handle
    cv.rect(17, 6, 18, 7, ST[2])
    cv.rect(27, 6, 28, 7, ST[2])
    cv.hline(21, 24, 10, WD[2])
    cv.hline(21, 24, 9, CD[6])
    # Crisp 1px bright front lid overhang lip (y=11) + 1px dark eave shadow (y=12)
    cv.hline(15, 30, 11, CD[6])
    cv.set(15, 11, WD[1])
    cv.set(30, 11, WD[1])
    cv.hline(15, 30, 12, WD[0])

    # Vertical cedar corner posts (x=15..16, x=29..30, y=13..29)
    cv.rect(15, 13, 16, 29, CD[3])
    cv.vline(15, 13, 29, WD[0])
    cv.vline(16, 13, 28, CD[4])
    cv.rect(29, 13, 30, 29, CD[2])
    cv.vline(30, 13, 29, WD[0])
    cv.hline(15, 30, 29, WD[0])

    # Ventilated slatted front face (x=17..28, y=13..22)
    # Dark rich compost interior visible through 1px ventilation gaps!
    cv.rect(17, 13, 28, 28, SL[0])
    for sy in (13, 16, 19):
        # 2px tall cedar slat
        cv.hline(17, 28, sy, CD[5])
        cv.hline(17, 28, sy + 1, CD[3])
    # Organic green/orange leaf & peel bits peeking inside the 1px dark air gaps (y=15, 18, 21)
    for gx, gy, col in [
        (19, 15, FL[3]), (23, 15, SL[2]), (26, 15, OR[3]),
        (18, 18, SL[2]), (21, 18, FL[4]), (25, 18, SL[3]),
        (20, 21, OR[2]), (24, 21, FL[3]), (27, 21, SL[2]),
    ]:
        cv.set(gx, gy, col)

    # Bottom Compost-Harvest Sliding Hatch Door (x=17..28, y=22..28)
    cv.rect(17, 22, 28, 28, CD[3])
    cv.box_outline(17, 22, 28, 28, WD[1])
    cv.hline(18, 27, 23, CD[4])
    cv.hline(18, 27, 25, WD[2])
    cv.hline(18, 27, 26, CD[4])
    # Steel turn-button latch at top of harvest hatch
    cv.rect(22, 22, 23, 23, ST[5])

    return cv.img


# ==============================================================================
# 10. mo2k-c14-garden-statue-top (2x3 = 32x48, Class C)
# Manicured sculpted spiral/double-tier evergreen boxwood topiary tree set in
# an ornate stone garden urn
# ==============================================================================
def gen_garden_statue_top() -> Image.Image:
    cv = Canvas(2, 3)
    ST = PAL["stone"]
    CN = PAL["concrete"]
    WD = PAL["wood"]
    SL = PAL["soil"]
    FL = PAL["foliage"]
    GR = PAL["green"]
    LW = PAL["lawn"]
    W = PAL["white"]
    PK = PAL["pink"]

    # Ground contact shadow
    cv.shadow_ellipse(16.5, 44.5, 9.5, 2.5)

    # --- 1) Ornate Carved Limestone Pedestal Garden Urn (x=5..26, y=29..45) ---
    # Square 3/4 stone plinth base (x=8..23, y=40..45)
    # 3px visible 3/4 plinth top shelf
    cv.rect(8, 40, 23, 41, ST[5])
    cv.hline(9, 22, 40, ST[6])
    cv.hline(8, 23, 41, CN[6])  # bright front edge
    # Vertical plinth front molding (y=42..45)
    cv.rect(8, 42, 23, 45, ST[3])
    cv.vline(8, 40, 45, ST[1])
    cv.vline(9, 42, 44, ST[4])
    cv.vline(22, 42, 44, ST[2])
    cv.vline(23, 40, 45, ST[0])
    cv.hline(9, 22, 43, ST[4])
    cv.hline(8, 23, 45, ST[0])

    # Classical carved urn stem / neck (x=11..20, y=37..39)
    cv.hline(12, 19, 37, ST[2])
    cv.hline(11, 20, 38, ST[4])
    cv.set(12, 38, ST[5])
    cv.hline(10, 21, 39, ST[3])

    # Fluted classical goblet urn bowl (x=7..24, y=31..36) + scrolled side handles!
    for y, hw in [(31, 9), (32, 9), (33, 8), (34, 7), (35, 6), (36, 4)]:
        x0, x1 = 15 - hw, 16 + hw
        for x in range(x0, x1 + 1):
            # Carved vertical fluting ribs shaded left-to-right
            rel = x - x0
            if x == x0 or x == x1:
                col = ST[1] if x == x0 else ST[0]
            elif rel < 4:
                col = ST[5] if x % 2 == 0 else ST[4]
            elif rel < (x1 - x0) - 3:
                col = ST[4] if x % 2 == 0 else ST[3]
            else:
                col = ST[2]
            cv.set(x, y, col)

    # Ornate scrolled ear-handles on left (x=5..6) & right (x=25..26)
    for hx, c_hi, c_lo in [(5, ST[6], ST[3]), (25, ST[4], ST[1])]:
        cv.set(hx, 31, c_hi)
        cv.set(hx + 1 if hx == 5 else hx - 1, 31, c_hi)
        cv.set(hx, 32, c_hi)
        cv.set(hx, 33, c_lo)
        cv.set(hx + 1 if hx == 5 else hx - 1, 34, c_lo)

    # 4px 3/4 Elliptical Stone Urn Rim (x=6..25, y=29..32) + Dark Soil & Trailing Alyssum Flowers
    cv.ellipse(15.5, 30.5, 9.5, 2.0, ST[1])
    cv.ellipse(15.5, 30.5, 8.6, 1.5, ST[6])
    cv.ellipse(15.5, 30.3, 7.0, 1.0, SL[1])
    cv.hline(9, 22, 32, CN[6])  # crisp front stone rim highlight
    # Dainty white & blush-pink border flowers spilling slightly over urn rim
    for fx, fy, fc in [
        (8, 30, W[6]), (9, 31, FL[4]), (11, 31, PK[5]), (12, 30, FL[3]),
        (19, 30, FL[4]), (20, 31, W[6]), (22, 31, PK[5]), (23, 30, FL[2]),
    ]:
        cv.set(fx, fy, fc)

    # --- 2) Woody Central Boxwood Stem (visible in gaps between sculpted tiers!) ---
    cv.rect(14, 7, 17, 30, WD[2])
    cv.vline(14, 7, 30, WD[1])
    cv.vline(15, 7, 30, WD[4])
    cv.vline(16, 7, 30, WD[3])
    cv.vline(17, 7, 30, WD[0])

    # --- 3) Sculpted Double-Tier + Spiral Finial Evergreen Boxwood Topiary ---
    # Built strictly from ragged micro-leaf clusters (ZERO smooth lollipop circles!)
    def sculpt_clipped_tier(y_top: int, y_bot: int, half_widths: list[int]) -> None:
        height = y_bot - y_top + 1
        for dy in range(height):
            y = y_top + dy
            hw = half_widths[min(dy, len(half_widths) - 1)]
            # Notched organic clipped leaf edge jitter
            j_left = 1 if (y * 3) % 4 == 0 else 0
            j_right = 1 if (y * 5 + 1) % 4 == 0 else 0
            x0 = 16 - hw - j_left
            x1 = 15 + hw + j_right
            v_norm = dy / max(1, height - 1)
            for x in range(x0, x1 + 1):
                h_norm = (x - x0) / max(1, x1 - x0)
                # Volumetric 3/4 top-left lighting + micro-leaf cluster modulation
                light = (1.0 - 0.55 * h_norm) * (1.0 - 0.65 * v_norm)
                micro = ((x * 7 + y * 13) % 5 - 2) * 0.07
                val = light + micro
                if x == x0 and v_norm < 0.6:
                    col = FL[5]
                elif x == x1 or dy == height - 1:
                    col = FL[0] if h_norm > 0.35 else FL[1]
                elif val > 0.76:
                    col = FL[6]
                elif val > 0.58:
                    col = FL[5] if (x + y) % 2 == 0 else LW[5]
                elif val > 0.42:
                    col = FL[4] if (x + y) % 3 != 0 else GR[3]
                elif val > 0.27:
                    col = FL[3] if (x * y) % 2 == 0 else GR[2]
                elif val > 0.14:
                    col = FL[2]
                else:
                    col = FL[1]
                cv.set(x, y, col)

        # Stamp crisp 2px leaf-pocket highlights & deep tucked shadows so foliage reads lush!
        mid_y = (y_top + y_bot) // 2
        hw_mid = half_widths[len(half_widths) // 2]
        cv.leaf_cluster(16 - hw_mid // 2 - 1, y_top + 2, 5, "foliage", 2)
        cv.leaf_cluster(15, y_top + 3, 4, "foliage", 2)
        cv.leaf_cluster(15 + hw_mid // 2, mid_y, 3, "green", 2)

    # Lower Broad Manicured Cushion Tier (y=19..27, leaving trunk visible at y=28..30)
    sculpt_clipped_tier(19, 27, [6, 8, 9, 10, 10, 10, 10, 9, 8])

    # Middle Manicured Cushion Tier (y=11..17, leaving woody stem gap at y=18!)
    sculpt_clipped_tier(11, 17, [4, 6, 7, 7, 7, 7, 6])

    # Upper Sculpted Spiral-Cone Finial Crown (y=2..9, leaving stem gap at y=10!)
    cone_hw = [1, 1, 2, 3, 3, 4, 5, 4]
    for dy, hw in enumerate(cone_hw):
        y = 2 + dy
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            h_norm = (x - x0) / max(1, x1 - x0)
            # Diagonal spiral ribbon groove wrapping down-right across the cone!
            spiral_groove = ((x + y * 2) % 6 == 0) and (0 < dy < 7)
            if spiral_groove:
                col = FL[1] if h_norm < 0.6 else FL[0]
            elif dy == 7 or x == x1:
                col = FL[1] if h_norm < 0.4 else FL[0]
            elif h_norm < 0.38 and dy < 6:
                col = FL[6] if (x + y) % 2 == 0 else FL[5]
            elif h_norm < 0.72:
                col = FL[4] if (x + y) % 2 == 0 else LW[4]
            else:
                col = FL[2]
            cv.set(x, y, col)
    # Crisp manicured tip at y=2
    cv.set(15, 2, FL[6])
    cv.set(16, 2, FL[4])

    return cv.img


GENERATORS = {
    "mo2k-c14-greenhouse-mini": gen_greenhouse_mini,
    "mo2k-c14-raised-veggie-bed": gen_raised_veggie_bed,
    "mo2k-c14-potting-bench-gd": gen_potting_bench_gd,
    "mo2k-c14-botanical-cactus": gen_botanical_cactus,
    "mo2k-c14-rose-arch-trellis": gen_rose_arch_trellis,
    "mo2k-c14-garden-wheelbar": gen_garden_wheelbar,
    "mo2k-c14-garden-hose-reel": gen_garden_hose_reel,
    "mo2k-c14-beehive-box-eco": gen_beehive_box_eco,
    "mo2k-c14-compost-rainbar": gen_compost_rainbar,
    "mo2k-c14-garden-statue-top": gen_garden_statue_top,
}


def assert_craft_rules(item_id: str, img: Image.Image, w_tiles: int, h_tiles: int) -> None:
    assert img.size == (w_tiles * 16, h_tiles * 16), f"{item_id}: bad size {img.size}"
    px = img.load()
    pv = 0
    av = 0
    black = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a > 0:
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1
    assert pv == 0 and av == 0 and black == 0, (
        f"{item_id} failed self-check: pv={pv}, av={av}, pure_black={black}"
    )


def build_preview_4x(items: list[dict], sprites: dict[str, Image.Image]) -> Image.Image:
    cols = 5
    rows = 2
    card_w = 300
    card_h = 310
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg = (22, 26, 34, 255)
    card_bg = (31, 37, 47, 255)
    card_border = (64, 74, 92, 255)
    checker_a = (41, 48, 61, 255)
    checker_b = (48, 56, 70, 255)
    frame_border = (92, 108, 132, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c14_b08 (Botanical Garden, Greenhouse, Veggie Bed & Beekeeping) @ 4x QA",
        fill=(232, 238, 246, 255),
        font=font,
    )

    for idx, it in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * (card_w + pad)
        cy0 = header_h + pad + row * (card_h + pad)
        cx1 = cx0 + card_w
        cy1 = cy0 + card_h

        draw.rectangle([cx0, cy0, cx1, cy1], fill=card_bg, outline=card_border)
        short_id = it["id"].replace("mo2k-c14-", "")
        draw.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {short_id}", fill=(240, 244, 250, 255), font=font)
        meta = f"{it['w']}x{it['h']} ({it['w']*16}x{it['h']*16}px) Class {it['formClass']}"
        draw.text((cx0 + 10, cy0 + 23), meta, fill=(138, 206, 186, 255), font=font)

        sp = sprites[it["id"]]
        up_w, up_h = sp.width * 4, sp.height * 4
        up = sp.resize((up_w, up_h), Image.Resampling.NEAREST)

        # Center inside lower card area
        avail_top = cy0 + 44
        avail_h = card_h - 54
        sx = cx0 + (card_w - up_w) // 2
        sy = avail_top + (avail_h - up_h) // 2

        # 16px (=64px @ 4x) tile grid checkerboard backdrop inside sprite bounds
        for ty in range(it["h"]):
            for tx in range(it["w"]):
                c_tile = checker_a if (tx + ty) % 2 == 0 else checker_b
                gx0 = sx + tx * 64
                gy0 = sy + ty * 64
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=c_tile)
        draw.rectangle([sx - 1, sy - 1, sx + up_w, sy + up_h], outline=frame_border)
        sheet.alpha_composite(up, (sx, sy))

    return sheet


def main() -> None:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    batch_items = catalog["batches"]["c14_b08"]["items"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, Image.Image] = {}

    for it in batch_items:
        item_id = it["id"]
        fn = GENERATORS[item_id]
        img = fn()
        assert_craft_rules(item_id, img, it["w"], it["h"])
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        sprites[item_id] = img
        print(f"[gen] wrote {out_path.name} ({img.width}x{img.height})")

    preview = build_preview_4x(batch_items, sprites)
    preview.save(PREVIEW_PATH)
    print(f"[gen] wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
