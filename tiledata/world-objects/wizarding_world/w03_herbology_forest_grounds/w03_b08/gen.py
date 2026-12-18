#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W03 batch w03_b08.

Slug: w03_herbology_forest_grounds / Batch: w03_b08
Title: 고대 룬 유적·스톤헨지·부유수정·제단 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        img = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(img).polygon(pts, fill=255)
        mask = np.array(img) > 128
        self.buf[mask] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_nonempty(self, dark_col: RGBA) -> None:
        """Soft 4-neighbor outer contour on transparent pixels bordering opaque pixels."""
        a = self.buf[:, :, 3] > 0
        out = np.zeros_like(a)
        out[1:, :] |= a[:-1, :]
        out[:-1, :] |= a[1:, :]
        out[:, 1:] |= a[:, :-1]
        out[:, :-1] |= a[:, 1:]
        ring = out & (~a)
        self.buf[ring] = dark_col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def scatter_moss(c: Canvas, patches: list[tuple[int, int, int]], vine_pts: list[tuple[int, int]] | None = None) -> None:
    mos = R["moss"]
    fol = R["foliage"]
    for x, y, r in patches:
        c.px(x, y, mos[min(5, r + 1)])
        if r >= 1:
            c.px(x - 1, y, mos[min(4, r)])
            c.px(x + 1, y, mos[max(1, r - 1)])
            c.px(x, y + 1, mos[1])
        if r >= 2:
            c.px(x, y - 1, mos[4])
            c.px(x - 1, y + 1, fol[2])
            c.px(x + 1, y - 1, mos[3])
    if vine_pts:
        for idx, (vx, vy) in enumerate(vine_pts):
            c.px(vx, vy, fol[1 if idx % 3 == 0 else 2])
            if idx % 2 == 0:
                c.px(vx + 1, vy, mos[2])


# ---------------------------------------------------------------------------
# 1. wz-w03-ruin-arch (4x3 = 64x48, Class A)
# Monumental weathered granite standing-stone trilithon arch carved with
# faint glowing runes.
# ---------------------------------------------------------------------------
def make_ruin_arch() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadows under left/right megaliths & threshold stones
    c.ellipse(14, 44, 10, 2.5, asp[0])
    c.ellipse(50, 44, 10, 2.5, asp[0])
    c.rect(22, 43, 42, 44, asp[1])

    # Recessed ancient threshold flagstones between the pillars (walkable portal floor)
    c.rect(20, 40, 43, 43, pav[2])
    c.hline(21, 42, 40, pav[4])
    c.hline(21, 42, 43, pav[0])
    for jx in (27, 35):
        c.vline(jx, 40, 43, pav[1])
    # Faint threshold rune glint
    c.hline(29, 33, 41, gls[3])
    c.px(31, 41, gls[5])

    # --- Left & Right Standing Megaliths (orthographic vertical pillars, rough-chipped flanks) ---
    def draw_upright(x0: int, x1: int, is_left: bool) -> None:
        # Outer dark stone contour with natural rock notches
        for y in range(17, 44):
            lx = x0 + (1 if y in (22, 23, 33) else 0)
            rx = x1 - (1 if y in (26, 27, 37) else 0)
            c.hline(lx, rx, y, stn[0])
            # Stone body gradient (top-left daylight)
            c.hline(lx + 1, rx - 1, y, stn[3])
            c.vline(lx + 1, y, y, stn[4] if is_left else stn[3])
            c.vline(lx + 2, y, y, stn[4])
            c.vline(rx - 2, y, y, pav[2])
            c.vline(rx - 1, y, y, pav[1])

        # Stepped heavy megalith foot / socket boulder (y=38..44)
        c.rect(x0 - 1, 39, x1 + 1, 44, stn[0])
        c.hline(x0, x1, 39, stn[4])  # 3/4 foot ledge highlight
        c.rect(x0, 40, x1, 43, stn[2])
        c.hline(x0, x1, 40, stn[3])
        c.vline(x0, 39, 43, stn[4])
        c.vline(x1, 40, 43, pav[1])

        # Granite strata fissures & weathered pits
        cx = (x0 + x1) // 2
        c.line(x0 + 2, 24, x0 + 5, 26, stn[1])
        c.line(x1 - 2, 31, x1 - 5, 33, stn[1])
        c.px(x0 + 3, 25, stn[5])
        c.px(x1 - 4, 34, stn[4])

        # Glowing ancient pale-cyan rune column etched into front granite face
        # Subtle cyan ambient aura on surrounding carved groove
        c.rect(cx - 2, 21, cx + 2, 36, pav[2])
        c.vline(cx, 22, 35, gls[5])
        # Top rune glyph (angular Fehu/Ansuz motif)
        c.px(cx - 1, 23, gls[6])
        c.px(cx + 1, 23, tel[4])
        c.px(cx - 2, 24, gls[4])
        c.px(cx + 2, 24, gls[4])
        c.px(cx, 24, gls[6])
        c.px(cx - 1, 26, tel[5])
        c.px(cx + 1, 26, gls[5])
        # Mid break
        c.px(cx, 28, pav[1])
        # Lower rune glyph (diamond Othala motif)
        c.px(cx, 29, gls[6])
        c.px(cx - 1, 30, gls[5])
        c.px(cx + 1, 30, tel[5])
        c.px(cx - 1, 31, tel[4])
        c.px(cx + 1, 31, gls[4])
        c.px(cx, 32, gls[6])
        c.px(cx - 1, 34, gls[4])
        c.px(cx + 1, 34, tel[4])

    draw_upright(6, 20, True)
    draw_upright(43, 57, False)

    # Deep 2px lintel overhang shadow cast across tops of both standing pillars
    c.rect(7, 18, 19, 19, stn[0])
    c.hline(7, 19, 20, stn[1])
    c.rect(44, 18, 56, 19, stn[0])
    c.hline(44, 56, 20, stn[1])

    # --- Monumental Horizontal Capstone Lintel (x=3..60, y=2..17) ---
    # Organic chipped megalith silhouette (not a sharp modern concrete beam)
    for y in range(2, 18):
        lx = 3
        rx = 60
        if y == 2:
            lx, rx = 7, 55
        elif y == 3:
            lx, rx = 5, 58
        elif y in (4, 17):
            lx, rx = 4, 59
        c.hline(lx, rx, y, stn[0])

    # 3/4 Top Plane of Lintel Slab (y=3..10 -> 8px deep sunlit granite top!)
    c.hline(6, 57, 3, stn[4])
    for y in range(4, 11):
        lx = 5 if y in (4, 10) else 4
        rx = 58 if y in (4, 10) else 59
        c.hline(lx, rx, y, stn[5] if y <= 7 else con[5])
    # Top-left bright daylight bevel & subtle granite surface variation
    c.hline(6, 42, 4, stn[6])
    c.vline(5, 5, 9, stn[6])
    for gx, gy, gc in [
        (11, 6, con[4]), (12, 6, con[4]), (18, 8, stn[4]), (24, 5, con[6]),
        (25, 5, con[6]), (30, 7, con[4]), (38, 6, stn[6]), (45, 8, con[4]),
        (46, 8, stn[3]), (52, 6, con[4]), (55, 9, stn[4]),
    ]:
        c.px(gx, gy, gc)

    # Transverse weathered crack cutting across the top slab & down the front face (x=34..36)
    c.line(33, 3, 35, 10, stn[2])
    c.line(34, 4, 36, 10, con[6])  # lit right lip of top crack
    c.vline(35, 11, 16, stn[0])
    c.vline(36, 12, 16, stn[5])

    # Crisp 1px front lip highlight separating top plane (y=3..10) from front elevation (y=12..17)
    c.hline(4, 59, 11, stn[6])
    c.hline(46, 59, 11, con[5])
    c.px(35, 11, stn[1])

    # Front elevation of Lintel Megalith (y=12..16)
    c.rect(4, 12, 59, 16, stn[3])
    c.hline(4, 58, 12, stn[4])
    c.hline(4, 59, 16, stn[1])
    c.vline(58, 12, 16, pav[2])
    c.vline(59, 12, 16, pav[1])
    # Recreate crack on front face
    c.vline(35, 12, 16, stn[0])
    c.vline(36, 12, 15, stn[4])

    # 5 Ancient glowing runes carved across the lintel fascia
    for rx in (13, 22, 30, 41, 50):
        c.rect(rx - 2, 13, rx + 2, 15, stn[1])
        c.hline(rx - 1, rx + 1, 14, gls[5])
        c.px(rx, 13, gls[6])
        c.px(rx - 1, 15, tel[4])
        c.px(rx + 1, 13, tel[5])

    # --- Moss cushions, creeping forest ivy, and fallen base boulders ---
    # Fallen 3D stone rubble chunks at outer left and inner right feet
    c.rect(2, 41, 6, 45, stn[0])
    c.rect(3, 42, 5, 43, stn[5])  # tiny 3/4 top
    c.hline(3, 5, 44, stn[2])

    c.rect(57, 41, 61, 45, stn[0])
    c.rect(58, 42, 60, 43, stn[4])
    c.hline(58, 60, 44, pav[1])

    scatter_moss(
        c,
        [
            # Lintel top moss cushions
            (8, 4, 2), (11, 5, 2), (14, 4, 1), (49, 4, 2), (52, 5, 1), (28, 9, 1),
            # Pillar joints & lower base moss
            (8, 20, 1), (18, 38, 2), (8, 41, 2), (11, 43, 1),
            (45, 39, 2), (55, 41, 2), (52, 43, 1), (22, 42, 1), (40, 42, 1),
        ],
        vine_pts=[
            (9, 11), (9, 12), (10, 13), (10, 14), (9, 15),
            (51, 11), (51, 12), (52, 13),
            (7, 35), (8, 36), (8, 37), (56, 34), (55, 35), (55, 36),
        ],
    )
    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-ruin-obelisk (2x3 = 32x48, Class A)
# Tall cracked monolith etched with shimmering pale-cyan ancient arcane glyphs.
# ---------------------------------------------------------------------------
def make_ruin_obelisk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.ellipse(17, 44, 12, 3, asp[0])
    c.hline(7, 27, 46, asp[1])

    # --- Stepped Square Stone Plinth Base (x=4..27, y=34..45) ---
    c.rect(4, 34, 27, 45, stn[0])
    # 3/4 Plinth Top Collar (y=35..38 -> 4px visible top shelf around shaft)
    c.rect(5, 35, 26, 38, con[4])
    c.hline(5, 25, 35, con[5])
    c.vline(5, 35, 38, con[5])
    # 1px front lip highlight + 1px molding shadow
    c.hline(5, 26, 39, con[6])
    c.hline(5, 26, 40, stn[1])
    # Front plinth riser (y=41..44) with carved recessed panel
    c.rect(5, 41, 26, 44, stn[2])
    c.rect(8, 41, 23, 43, pav[2])
    c.hline(8, 22, 43, stn[4])
    c.vline(25, 40, 44, pav[1])
    c.vline(26, 39, 44, pav[0])

    # --- Monolith Shaft (x=8..23, y=10..36) ---
    c.rect(8, 10, 23, 36, stn[0])
    c.rect(9, 11, 22, 36, con[3])
    # Left sunlit granite chamfer & right shaded flank
    c.vline(9, 11, 36, con[5])
    c.vline(10, 11, 36, con[4])
    c.vline(20, 11, 36, pav[2])
    c.vline(21, 11, 36, pav[1])
    c.vline(22, 11, 36, pav[0])
    # Shaft base socket shadow on plinth top
    c.hline(9, 23, 37, stn[1])

    # --- 3/4 Beveled Pyramidal Capstone Top Plane (y=2..10 -> 9px tall 3D top!) ---
    # Shows clear 3/4 foreshortened pyramidion facets from above-front
    apex_rows = [
        (2, 14, 17),
        (3, 13, 18),
        (4, 12, 19),
        (5, 11, 20),
        (6, 10, 21),
        (7, 9, 22),
        (8, 8, 23),
        (9, 8, 23),
    ]
    for y, lx, rx in apex_rows:
        c.hline(lx, rx, y, stn[0])
        if rx - lx >= 2:
            mid = (lx + rx) // 2
            # Sunlit top-left & front pyramidion slope
            c.hline(lx + 1, mid, y, con[6] if y <= 7 else stn[6])
            # Slightly cooler right-facing pyramidion slope
            c.hline(mid + 1, rx - 1, y, con[4])
    # Front triangle face of pyramidion base (y=8..10) + crisp front eave ridge at y=10
    c.hline(9, 21, 8, con[5])
    c.hline(9, 20, 9, con[6])
    c.hline(9, 21, 10, stn[6])  # crisp front ridge between top capstone & vertical shaft
    c.hline(9, 22, 11, stn[1])  # 1px bevel shadow under capstone ridge

    # Chipped broken notch on upper-right edge (x=21..23, y=13..16) with 3/4 fracture shelf
    c.px(23, 13, None)
    c.px(23, 14, None)
    c.px(22, 14, stn[0])
    c.hline(21, 22, 15, con[5])  # sunlit 3/4 horizontal chip shelf

    # Dramatic diagonal crack splitting mid-monolith (y=22..25)
    c.line(9, 22, 22, 24, stn[0])
    c.line(10, 23, 21, 25, con[5])  # sunlit lower fracture lip

    # --- Shimmering Pale-Cyan Ancient Arcane Glyphs (y=13..21 and y=26..34) ---
    # Recessed dark rune channel
    c.rect(13, 13, 18, 20, pav[1])
    c.rect(13, 26, 18, 34, pav[1])

    # Upper glyph: Celestial Star-Key Rune
    for gx, gy, gc in [
        (15, 13, gls[6]), (16, 13, tel[5]),
        (14, 14, gls[5]), (15, 14, gls[6]), (17, 14, tel[4]),
        (15, 15, gls[5]), (16, 15, gls[6]),
        (13, 16, tel[4]), (14, 16, gls[6]), (15, 16, gls[5]), (17, 16, gls[5]),
        (15, 17, tel[5]), (16, 17, gls[6]),
        (14, 18, gls[4]), (15, 18, gls[6]), (17, 18, tel[5]),
        (15, 19, gls[5]), (16, 19, tel[4]),
    ]:
        c.px(gx, gy, gc)

    # Lower glyph: Bound Crescent & Diamond Sigil
    for gx, gy, gc in [
        (15, 26, gls[6]), (16, 26, gls[5]),
        (14, 27, tel[5]), (17, 27, gls[5]),
        (13, 28, gls[4]), (15, 28, gls[6]), (16, 28, tel[5]), (18, 28, tel[4]),
        (14, 29, gls[5]), (17, 29, gls[5]),
        (15, 30, gls[6]), (16, 30, gls[6]),
        (15, 31, tel[5]), (14, 32, gls[5]), (16, 32, gls[6]), (17, 32, tel[4]),
        (15, 33, gls[5]),
    ]:
        c.px(gx, gy, gc)

    # Soft cyan edge glow bleeding 1px onto adjacent stone
    for ay in (14, 16, 18, 28, 30, 32):
        c.px(12, ay, R["tile"][5])
        c.px(19, ay, R["tile"][4])

    # Fallen stone chunk beside right plinth + lush ruin moss
    c.rect(25, 41, 29, 45, stn[0])
    c.rect(26, 42, 28, 43, con[5])
    c.hline(26, 28, 44, pav[2])

    scatter_moss(
        c,
        [
            (9, 34, 2), (11, 35, 1), (6, 38, 2), (7, 42, 2),
            (21, 35, 1), (24, 37, 2), (19, 43, 1), (10, 11, 1),
        ],
        vine_pts=[(9, 30), (10, 31), (10, 32), (9, 33), (22, 32), (21, 33)],
    )
    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-ruin-pillar-b (2x2 = 32x32, Class A)
# Fractured stone temple column base surrounded by mossy marble rubble.
# ---------------------------------------------------------------------------
def make_ruin_pillar_b() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cwh = R["coolwhite"]
    whi = R["white"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16, 28, 13, 3, asp[0])
    c.hline(5, 28, 30, asp[1])

    # --- Moulded Gothic Marble Square Plinth (x=5..23, y=21..29) ---
    c.rect(5, 21, 23, 29, con[0])
    # 3/4 Top surface of square plinth visible at corners around circular torus
    c.rect(6, 22, 22, 25, cwh[3])
    c.hline(6, 21, 22, cwh[4])
    c.vline(6, 22, 25, cwh[4])
    # Crisp plinth front lip & vertical face
    c.hline(6, 22, 26, cwh[5])
    c.rect(6, 27, 22, 28, cwh[1])
    c.hline(6, 17, 27, cwh[2])
    c.vline(22, 26, 28, con[1])

    # --- Elliptical Moulded Torus Base Ring (cx=14, cy=22) ---
    c.ellipse(14, 22, 8.2, 3.3, con[0])
    c.ellipse(14, 21.8, 7.2, 2.5, cwh[2])
    c.ellipse(13.5, 21.3, 6.4, 2.0, cwh[4])

    # --- Cylindrical Fluted Marble Column Stump (x=8..20, y=6..22) ---
    c.rect(7, 8, 21, 21, con[0])
    # Vertical fluting channels across curved cylinder (lit from top-left)
    flute_cols = [
        (8, cwh[4]),
        (9, whi[5]),
        (10, cwh[2]),   # groove 1
        (11, whi[5]),
        (12, cwh[4]),
        (13, cwh[1]),   # groove 2
        (14, cwh[4]),
        (15, cwh[3]),
        (16, cwh[0]),   # groove 3
        (17, cwh[2]),
        (18, cwh[1]),
        (19, con[1]),   # shaded right cylinder curve
        (20, con[0]),
    ]
    for fx, fcol in flute_cols:
        c.vline(fx, 9, 21, fcol)
    # Rounded bottom of flutes meeting torus collar
    c.hline(9, 19, 22, con[1])
    c.hline(10, 17, 21, cwh[3])

    # --- 3/4 Fractured Elliptical Marble Cross-Section Top (y=4..12 -> 8px deep ellipse!) ---
    # Stepped diagonal break: higher spire on back-left, lower sheared shelf on front-right
    c.ellipse(14, 8.5, 7.2, 4.0, con[0])
    c.ellipse(14, 8.5, 6.2, 3.2, cwh[4])
    # Upper jagged fracture crest on back-left (x=8..15, y=4..8)
    c.poly([(8, 8), (9, 5), (12, 4), (15, 5), (16, 8)], con[0])
    c.poly([(9, 8), (10, 6), (12, 5), (14, 6), (15, 8)], whi[5])
    # Bright sunlit broken crystalline marble core + stepped shear line
    c.hline(10, 17, 7, whi[6])
    c.hline(9, 18, 8, whi[5])
    c.hline(9, 19, 9, cwh[5])
    c.hline(10, 18, 10, cwh[4])
    c.line(15, 6, 18, 9, cwh[2])  # diagonal shear ridge across broken top
    # Ancient square dowel socket hole in center of column core
    c.rect(13, 8, 15, 9, con[1])
    c.px(14, 9, cwh[3])
    # Crisp 1px front fracture rim separating top ellipse from vertical flutes
    c.hline(10, 18, 11, whi[6])
    c.px(9, 10, whi[6])
    c.px(19, 10, cwh[3])

    # --- Fallen Mossy Marble Drum Rubble Chunks around Base ---
    # Large fallen fluted marble wedge on bottom-right (x=21..29, y=21..29)
    c.rect(21, 22, 29, 29, con[0])
    c.rect(22, 23, 28, 25, cwh[4])  # 3px 3/4 top face
    c.hline(22, 27, 23, whi[5])
    c.hline(22, 28, 26, whi[6])     # crisp front edge
    c.rect(22, 27, 28, 28, cwh[1])  # shaded front face with flute notch
    c.px(25, 27, con[1])

    # Smaller marble fragment on bottom-left (x=2..6, y=24..28)
    c.rect(2, 24, 6, 28, con[0])
    c.rect(3, 25, 5, 26, cwh[4])
    c.hline(3, 5, 27, cwh[2])

    scatter_moss(
        c,
        [
            (7, 22, 2), (9, 25, 1), (19, 21, 2), (23, 23, 1),
            (27, 28, 1), (4, 24, 1), (9, 14, 1),
        ],
        vine_pts=[(8, 15), (9, 16), (9, 17), (20, 23), (21, 24)],
    )
    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-ruin-altar (3x2 = 48x32, Class A)
# Moss-covered carved stone altar slab glowing softly at its etched lunar crest.
# ---------------------------------------------------------------------------
def make_ruin_altar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # --- Stepped Stone Dais Plinth (x=2..45, y=23..29) ---
    c.rect(2, 23, 45, 29, stn[0])
    # Visible 3/4 dais top step ledge (y=24..25)
    c.rect(3, 24, 44, 25, con[4])
    c.hline(3, 44, 26, con[5])  # front step lip
    c.rect(3, 27, 44, 28, pav[2])
    c.vline(43, 24, 28, pav[1])
    c.vline(44, 24, 28, pav[0])
    for jx in (14, 25, 35):
        c.vline(jx, 26, 28, stn[0])
        c.px(jx + 1, 26, con[6])

    # --- Carved Altar Pedestal Body (x=6..41, y=16..25) ---
    c.rect(6, 16, 41, 25, stn[0])
    c.rect(7, 17, 40, 24, con[2])
    c.vline(7, 17, 24, con[4])
    c.vline(8, 17, 24, con[3])
    c.vline(39, 17, 24, pav[1])
    c.vline(40, 17, 24, pav[0])

    # 3 Gothic recessed front panels + central glowing crescent relief
    for px0, px1 in [(10, 16), (31, 37)]:
        c.rect(px0, 18, px1, 23, pav[1])
        c.hline(px0 + 1, px1 - 1, 23, con[4])
        c.vline(px1, 18, 23, con[3])
    # Central lunar sanctuary niche on front face (x=19..28, y=18..24)
    c.rect(19, 18, 28, 23, pav[0])
    c.frame(19, 18, 28, 23, pav[2])
    c.hline(20, 27, 23, con[4])
    # Glowing crescent relief on front pedestal
    c.px(23, 19, gls[5])
    c.px(22, 20, gls[6])
    c.px(22, 21, gls[6])
    c.px(23, 22, gls[5])
    c.px(24, 22, tel[4])
    c.px(25, 20, gls[5])  # tiny star dot

    # 2px deep under-slab eave shadow cast by overhanging mensa slab!
    c.rect(7, 16, 40, 17, stn[0])

    # --- Monumental Overhanging Mensa Altar Slab (x=4..43, y=3..15) ---
    c.rect(4, 3, 43, 15, stn[0])
    # Chipped ancient corner notches
    c.px(4, 3, None)
    c.px(43, 3, None)
    c.px(5, 3, stn[0])
    c.px(42, 3, stn[0])

    # 3/4 Top Plane of Altar Slab (y=4..12 -> 9px deep flat top surface!)
    c.rect(5, 4, 42, 12, con[4])
    c.hline(6, 40, 4, con[5])
    c.vline(5, 4, 12, con[5])
    # Recessed carved ritual border groove on top slab (x=8..39, y=5..11)
    c.frame(8, 5, 39, 11, con[2])
    c.hline(9, 38, 11, cwh[4])  # sunlit south inner bevel of groove
    c.rect(9, 6, 38, 10, con[4])

    # Crack running across right side of top slab
    c.line(32, 4, 30, 12, stn[1])
    c.line(33, 5, 31, 12, cwh[4])

    # --- Luminous Etched Lunar Crest in Center of Top Plane (x=18..29, y=5..11) ---
    # Soft arcane glow halo on surrounding limestone
    c.ellipse(23.5, 8.0, 6.0, 3.0, R["tile"][5])
    c.ellipse(23.5, 8.0, 4.8, 2.3, gls[3])
    # Crisp glowing pale-cyan crescent moon + evening star
    lunar_pixels = [
        (22, 6, gls[6]), (23, 6, gls[5]), (24, 6, tel[4]),
        (20, 7, gls[5]), (21, 7, gls[6]), (22, 7, cwh[5]),
        (20, 8, gls[6]), (21, 8, cwh[5]),
        (20, 9, gls[5]), (21, 9, gls[6]), (22, 9, gls[5]),
        (22, 10, gls[5]), (23, 10, gls[6]), (24, 10, tel[5]), (25, 10, gls[4]),
        # Inner star point inside crescent
        (25, 8, cwh[5]), (24, 8, gls[5]), (26, 8, gls[5]), (25, 7, tel[5]), (25, 9, tel[5]),
    ]
    for lx, ly, lc in lunar_pixels:
        c.px(lx, ly, lc)

    # Flanking small rune channels on left & right of top slab
    for rx in (12, 14, 34, 36):
        c.px(rx, 8, gls[5])
        c.px(rx, 9, tel[4])

    # Crisp 1px front lip highlight of altar slab (y=13) + 2px carved slab edge (y=14..15)
    c.hline(5, 42, 13, cwh[4])
    c.hline(19, 28, 13, gls[5])  # lunar glow spilling onto front lip
    c.hline(5, 42, 14, con[3])
    c.hline(5, 42, 15, pav[2])
    c.vline(42, 13, 15, pav[1])
    # Carry crack through front slab edge
    c.vline(30, 13, 15, stn[0])
    c.px(31, 13, cwh[5])

    # Thick emerald moss & draping forest ivy over top-left & back-right of altar
    scatter_moss(
        c,
        [
            (6, 5, 2), (9, 4, 2), (12, 5, 1), (38, 4, 2), (41, 5, 2),
            (6, 24, 2), (9, 27, 1), (39, 25, 2), (35, 28, 1), (17, 25, 1),
        ],
        vine_pts=[
            (6, 12), (6, 13), (7, 14), (7, 15), (6, 16), (7, 17), (7, 18),
            (41, 12), (40, 13), (40, 14), (41, 15),
        ],
    )
    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-ruin-waystone (2x3 = 32x48, Class A)
# Ringed rune stone base levitating a faceted glowing turquoise mana crystal.
# ---------------------------------------------------------------------------
def make_ruin_waystone() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16, 44, 12, 3, asp[0])
    c.hline(6, 27, 46, asp[1])

    # --- Lower Stepped Octagonal Rune-Stone Plinth & Ringed Basin (y=28..45) ---
    # Bottom octagonal stone step (x=4..27, y=40..45)
    c.poly([(6, 40), (25, 40), (27, 42), (27, 45), (4, 45), (4, 42)], stn[0])
    c.hline(7, 24, 41, con[4])
    c.rect(5, 42, 26, 44, stn[2])
    c.hline(5, 25, 42, con[5])  # front octagonal step lip
    c.vline(25, 42, 44, pav[1])
    c.vline(26, 42, 44, pav[0])

    # Cylindrical carved rune-stone pedestal drum (x=6..25, y=32..42)
    c.rect(6, 32, 25, 41, stn[0])
    for x in range(7, 25):
        if x <= 10:
            col = con[4]
        elif x <= 17:
            col = con[3]
        elif x <= 21:
            col = pav[2]
        else:
            col = pav[1]
        c.vline(x, 34, 40, col)
    c.hline(8, 23, 41, stn[1])

    # Etched glowing turquoise runes around front drum (y=36..39)
    for rx in (10, 15, 20):
        c.rect(rx - 1, 36, rx + 1, 39, pav[0])
        c.vline(rx, 36, 39, tel[5] if rx == 15 else gls[5])
        c.px(rx - 1, 37, gls[6] if rx == 15 else tel[4])
        c.px(rx + 1, 38, tel[4])

    # 3/4 Elliptical Ringed Stone Basin Top Plane (y=28..35 -> 8px tall ellipse!)
    c.ellipse(15.5, 31.5, 9.8, 3.8, stn[0])
    c.ellipse(15.5, 31.5, 8.8, 3.0, con[4])
    c.hline(9, 21, 29, con[5])
    # Crisp sunlit front outer stone rim
    c.hline(9, 22, 34, con[6])
    c.px(8, 33, con[5])
    c.px(23, 33, con[3])
    # Glowing mana-well vortex socket recessed in center of top ellipse
    c.ellipse(15.5, 31.5, 5.5, 1.9, tel[1])
    c.ellipse(15.5, 31.5, 4.2, 1.4, tel[4])
    c.hline(13, 18, 31, gls[6])
    c.hline(14, 17, 32, cwh[5])
    # Turquoise upward bounce light on inner back stone rim
    c.hline(12, 19, 30, gls[5])

    # --- Unmistakable Transparent Levitation Air Gap (y=24..27) ---
    # Only 3 tiny floating mana sparks in open air between crystal tip (y=23) and base (y=28)
    c.px(11, 25, gls[6])
    c.px(20, 26, tel[5])
    c.px(15, 26, cwh[5])

    # --- Levitating Faceted Turquoise Mana Crystal (x=9..22, y=3..23) ---
    # Outer dark-teal crystal contour (octagonal/hexagonal bipyramid prism)
    crystal_poly = [
        (15, 3), (16, 3),
        (21, 8), (21, 16),
        (16, 23), (15, 23),
        (10, 16), (10, 8),
    ]
    c.poly(crystal_poly, tel[0])

    # Upper 3/4 Crown Facets (y=4..10 -> clearly visible 7px upper faceted crown!)
    # Left sunlit crown facet
    c.poly([(15, 4), (11, 8), (13, 10), (15, 8)], gls[6])
    # Center top diamond table facet
    c.poly([(15, 4), (16, 4), (18, 9), (15, 10), (13, 9)], tel[5])
    c.hline(14, 16, 6, whi[6])
    c.hline(14, 17, 7, gls[6])
    # Right upper crown facet
    c.poly([(16, 4), (20, 8), (18, 10), (16, 8)], tel[4])

    # Vertical Prism Body Facets (y=10..16)
    c.rect(11, 10, 13, 16, gls[5])   # bright sunlit left prism face
    c.rect(14, 10, 17, 16, tel[4])   # rich turquoise center prism face
    c.rect(18, 10, 20, 16, tel[2])   # deep shaded right prism face
    c.vline(19, 9, 16, tel[1])
    # Crisp specular facet ridges (1px crystalline highlights)
    c.vline(13, 9, 16, whi[6])
    c.hline(13, 17, 10, gls[6])
    c.vline(17, 10, 16, tel[5])
    # Internal diagonal refraction gleam
    c.line(12, 13, 16, 11, whi[6])
    c.line(14, 15, 17, 13, gls[6])

    # Lower Inverted Pyramid Point Facets (y=17..22)
    c.poly([(11, 16), (14, 16), (15, 22)], tel[5])
    c.poly([(14, 16), (17, 16), (16, 22), (15, 22)], tel[3])
    c.poly([(17, 16), (20, 16), (16, 22)], tel[1])
    c.line(13, 16, 15, 21, gls[6])
    c.px(15, 22, gls[6])

    # Tiny orbiting levitating crystal shards & arcane motes
    # Left mini shard
    c.vline(6, 13, 15, tel[0])
    c.vline(5, 14, 14, tel[0])
    c.vline(7, 14, 14, tel[0])
    c.px(6, 14, gls[6])
    # Right mini shard
    c.vline(25, 10, 12, tel[0])
    c.px(24, 11, tel[0])
    c.px(26, 11, tel[0])
    c.px(25, 11, tel[5])
    # Sparkle pixels
    c.px(8, 6, gls[6])
    c.px(23, 18, tel[5])

    # Moss on stone base
    scatter_moss(
        c,
        [(6, 41, 2), (8, 43, 1), (23, 42, 2), (7, 34, 1)],
        vine_pts=[(7, 35), (7, 36), (24, 39), (24, 40)],
    )
    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-ruin-wall (4x2 = 64x32, Class A)
# Jagged ruined castle wall section overgrown with dark ivy and scattered stones.
# ---------------------------------------------------------------------------
def make_ruin_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow along ruined base & fallen stones
    c.rect(4, 28, 60, 29, asp[0])
    c.hline(6, 59, 30, asp[1])

    # Jagged broken castle wall profile across 3 distinct stepped zones:
    # - Zone L (x=3..24): tall intact parapet wall (top plane y=3..9, front y=10..27)
    # - Zone M1 (x=25..31): stepped breach tier (top plane y=7..12, front y=13..27)
    # - Zone M2 (x=32..38): deep collapsed saddle (top plane y=11..16, front y=17..27)
    # - Zone M3 (x=39..43): rising broken step (top plane y=8..13, front y=14..27)
    # - Zone R (x=44..59): weathered right bastion merlon (top plane y=5..11, front y=12..27)
    zones = [
        (3, 24, 3, 9),
        (25, 31, 7, 12),
        (32, 38, 11, 16),
        (39, 43, 8, 13),
        (44, 59, 5, 11),
    ]

    # Fill outer dark stone outline & ashlar front masonry first
    for zx0, zx1, ty0, ty1 in zones:
        c.rect(zx0, ty0, zx1, 28, stn[0])
        # Front elevation fill (ty1+2 .. 27)
        c.rect(zx0 + 1, ty1 + 2, zx1 - 1, 27, stn[3])
        # Base footing course
        c.hline(zx0 + 1, zx1 - 1, 26, pav[2])
        c.hline(zx0 + 1, zx1 - 1, 27, pav[1])

    # Remove sharp corner pixels for weathered organic stone silhouette
    for cx, cy in [(3, 3), (24, 3), (59, 5), (44, 5)]:
        c.px(cx, cy, None)
    c.px(4, 3, stn[0])
    c.px(23, 3, stn[0])
    c.px(45, 5, stn[0])
    c.px(58, 5, stn[0])

    # Coursed ashlar masonry mortar lines & individual stone block shading on front face
    for cy in (15, 19, 23):
        for x in range(4, 59):
            if c.get_a(x, cy) > 0:
                c.px(x, cy, stn[0])
                if c.get_a(x, cy + 1) > 0:
                    c.px(x, cy + 1, stn[4])

    # Staggered vertical stone block joints
    for row_idx, (y0, y1, offset) in enumerate([(11, 14, 0), (16, 18, 5), (20, 22, 2), (24, 27, 7)]):
        for jx in range(8 + offset, 58, 9):
            for y in range(y0, y1 + 1):
                if c.get_a(jx, y) > 0:
                    c.px(jx, y, stn[0])
                    if jx + 1 < 59 and c.get_a(jx + 1, y) > 0:
                        c.px(jx + 1, y, stn[4])
                    if jx - 1 > 3 and c.get_a(jx - 1, y) > 0:
                        c.px(jx - 1, y, pav[2])

    # Right end shaded vertical corner bevel
    c.vline(57, 12, 27, pav[2])
    c.vline(58, 12, 27, pav[1])
    # Left end sunlit vertical corner bevel
    c.vline(4, 10, 27, stn[5])

    # --- Render True 3/4 Top Planes on Every Wall Section & Broken Breach Step! ---
    for zx0, zx1, ty0, ty1 in zones:
        ix0 = zx0 + 1
        ix1 = zx1 - 1
        # Sunlit horizontal stone wall thickness (6-7px deep top plane!)
        c.rect(ix0, ty0 + 1, ix1, ty1, stn[5])
        c.hline(ix0, ix1, ty0 + 1, stn[4])  # back edge bevel
        # Double-wythe stone joints & rubble core texture on top plane
        mid_y = (ty0 + 1 + ty1) // 2
        c.hline(ix0 + 1, ix1 - 1, mid_y, con[4])
        for tx in range(ix0 + 4, ix1 - 1, 6):
            c.vline(tx, ty0 + 1, ty1, stn[3])
            c.px(tx + 1, ty0 + 2, stn[6])
        # Crisp 1px front lip highlight + 1px overhang shadow below lip
        c.hline(ix0, ix1, ty1 + 1, stn[6])
        c.hline(ix0, ix1, ty1 + 2, stn[1])
        # Step vertical drop outline where high tier meets lower breach tier
        c.vline(zx0, ty0 + 1, ty1 + 1, stn[0])
        c.vline(zx1, ty0 + 1, ty1 + 1, stn[0])

    # --- Scattered Fallen 3D Ashlar Stone Blocks in Foreground (y=24..30) ---
    fallen_blocks = [
        (25, 25, 30, 29),
        (33, 26, 39, 30),
        (54, 25, 60, 29),
    ]
    for bx0, by0, bx1, by1 in fallen_blocks:
        c.rect(bx0, by0, bx1, by1, stn[0])
        c.rect(bx0 + 1, by0 + 1, bx1 - 1, by0 + 2, stn[5])  # 2px 3/4 top face
        c.hline(bx0 + 1, bx1 - 2, by0 + 1, stn[6])
        c.hline(bx0 + 1, bx1 - 1, by0 + 3, pav[2])          # front face

    # --- Thick Overgrown Dark Forest Ivy & Creeping Moss ---
    fol = R["foliage"]
    mos = R["moss"]
    # Dense cascading dark-emerald ivy blanket over left-center wall (x=11..23, y=4..24)
    ivy_blobs = [
        (13, 5, 3), (16, 6, 3), (19, 5, 2),
        (14, 9, 3), (18, 10, 3), (15, 13, 3), (19, 14, 2),
        (16, 17, 2), (14, 20, 2), (17, 22, 1),
        # Right wall ivy drape (x=46..53, y=6..21)
        (48, 7, 2), (51, 8, 2), (49, 11, 3), (50, 15, 2), (48, 18, 2),
    ]
    for ix, iy, ir in ivy_blobs:
        c.ellipse(ix, iy, ir + 0.5, ir * 0.8 + 0.4, fol[0])
        c.ellipse(ix, iy, ir - 0.2, ir * 0.6 + 0.2, fol[2])
        c.px(ix - 1, iy - 1, fol[4])
        c.px(ix, iy, fol[3])
        c.px(ix + 1, iy + 1, fol[1])

    scatter_moss(
        c,
        [
            (6, 5, 2), (28, 9, 2), (35, 13, 1), (41, 10, 1),
            (7, 26, 2), (22, 27, 2), (32, 27, 1), (44, 26, 2), (56, 26, 1),
        ],
        vine_pts=[(12, 16), (12, 18), (20, 16), (20, 18), (47, 19), (47, 21)],
    )
    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-ruin-statue (2x3 = 32x48, Class A)
# Ancient moss-streaked stone guardian statue missing half a wing on a cracked plinth.
# ---------------------------------------------------------------------------
def make_ruin_statue() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    con = R["concrete"]
    pav = R["pavement"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow under plinth and fallen wing rubble
    c.ellipse(16, 44, 13, 3, asp[0])
    c.hline(5, 29, 46, asp[1])

    # --- Cracked Stone Plinth (x=5..24, y=33..45) ---
    c.rect(5, 33, 24, 45, con[0])
    # 6px deep 3/4 plinth top platform (y=34..38)
    c.rect(6, 34, 23, 38, con[4])
    c.hline(6, 22, 34, con[5])
    c.vline(6, 34, 38, con[5])
    # Crisp 1px front edge highlight + 1px overhang shadow
    c.hline(6, 23, 39, con[6])
    c.hline(6, 23, 40, con[1])
    # Front carved plinth elevation (y=41..44) with diagonal crack & chipped right corner
    c.rect(6, 41, 23, 44, con[2])
    c.rect(8, 41, 20, 43, pav[2])
    c.hline(8, 19, 43, con[4])
    c.line(15, 39, 18, 44, con[0])  # crack across plinth lip & front
    c.px(16, 40, con[5])
    # Chipped missing lower-right plinth corner
    c.px(24, 44, asp[0])
    c.px(23, 44, con[0])
    c.vline(23, 40, 43, pav[1])

    # --- Fallen Broken Stone Wing Fragment on Ground at Right (x=23..30, y=39..45) ---
    c.poly([(23, 41), (28, 39), (30, 41), (30, 44), (24, 45), (23, 43)], con[0])
    c.poly([(24, 41), (28, 40), (29, 41), (25, 42)], con[5])  # 3/4 top feather surface
    c.hline(24, 29, 43, pav[2])
    c.px(26, 41, cwh[4])
    c.px(27, 42, con[2])

    # --- Intact Left Stone Wing (viewer's left, x=2..11, y=4..27) ---
    left_wing_pts = [
        (11, 14), (9, 8), (6, 4), (4, 4), (2, 7),
        (2, 14), (3, 20), (5, 25), (8, 27), (10, 24),
    ]
    c.poly(left_wing_pts, con[0])
    # Thick 3/4 sunlit upper wing arch top plane (y=5..10)
    c.poly([(5, 5), (6, 5), (9, 9), (10, 14), (8, 14), (5, 9), (3, 7)], con[5])
    c.px(5, 5, cwh[5])
    c.px(6, 6, cwh[5])
    c.px(4, 6, cwh[4])
    # Layered carved stone primary feathers (y=9..25)
    for fy, fx0, fx1 in [(11, 3, 8), (14, 3, 9), (17, 4, 9), (20, 5, 9), (23, 6, 9)]:
        c.hline(fx0, fx1, fy, con[4])
        c.hline(fx0, fx1, fy + 1, con[3])
        c.hline(fx0 + 1, fx1, fy + 2, pav[1])  # carved feather groove

    # --- Fractured Half-Missing Right Wing Stump (viewer's right, x=19..27, y=15..25) ---
    c.poly([(19, 15), (25, 15), (27, 18), (26, 23), (23, 25), (19, 23)], con[0])
    # Exposed 3/4 broken cross-section top plane where upper wing snapped off!
    c.rect(20, 16, 25, 18, con[5])
    c.hline(20, 24, 16, con[4])
    c.hline(20, 25, 18, cwh[4])  # crisp front fracture edge
    c.px(23, 17, con[2])         # rough stone core pit
    # Remaining 2 lower carved stone feathers below fracture
    c.hline(20, 25, 20, con[3])
    c.hline(20, 25, 21, pav[1])
    c.hline(20, 24, 22, con[3])
    c.hline(21, 23, 23, pav[1])

    # --- Central Hooded Stone Guardian Figure (x=9..20, y=6..36) ---
    # Statue base contact shadow on plinth top
    c.hline(10, 20, 36, con[1])
    # Draped stone robe & armoured torso silhouette
    c.poly([(11, 13), (18, 13), (20, 17), (19, 35), (10, 35), (9, 17)], con[0])
    # Robe vertical folds (top-left sunlit, right shaded)
    c.rect(10, 15, 18, 34, con[3])
    c.vline(10, 15, 34, con[5])
    c.vline(11, 15, 34, con[4])
    c.vline(13, 21, 34, pav[2])  # left robe fold shadow
    c.vline(17, 16, 34, pav[2])
    c.vline(18, 16, 34, pav[1])

    # Broad 3/4 Carved Stone Pauldrons / Shoulders (y=12..16)
    c.rect(9, 13, 13, 16, con[5])
    c.hline(10, 12, 13, cwh[4])
    c.rect(16, 13, 19, 16, con[3])
    c.hline(16, 18, 13, con[4])

    # 3/4 Hooded Head (x=12..17, y=6..13 -> visible 4px top dome of stone hood!)
    c.rect(12, 6, 17, 13, con[0])
    c.rect(13, 7, 16, 9, con[5])   # 3/4 top of stone hood
    c.hline(13, 15, 7, cwh[5])
    c.hline(13, 16, 10, cwh[4])   # hood brow ridge
    c.rect(13, 11, 16, 12, pav[0])  # deep shadowed face beneath hood

    # Clasped stone hands & vertical carved guardian broadsword (x=14..16, y=18..35)
    c.hline(12, 17, 19, con[5])   # crossguard top highlight
    c.hline(12, 17, 20, pav[1])   # crossguard underside shadow
    c.rect(14, 17, 15, 18, cwh[4])  # clasped gauntlets / pommel
    c.vline(14, 21, 34, cwh[4])   # sunlit left sword fuller
    c.vline(15, 21, 34, pav[2])   # shaded right sword bevel
    # Boots / robe hem resting on plinth top
    c.hline(11, 13, 35, con[4])
    c.hline(16, 18, 35, con[3])

    # Moss streaks across wing ridge, shoulder, and cracked plinth
    scatter_moss(
        c,
        [
            (5, 6, 1), (7, 9, 2), (10, 14, 1), (22, 16, 1),
            (8, 35, 2), (19, 37, 1), (7, 43, 1), (26, 41, 1),
        ],
        vine_pts=[(9, 15), (9, 16), (10, 17), (8, 39), (8, 40), (9, 41)],
    )
    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-ruin-brazier (2x2 = 32x32, Class A)
# Weathered stone pedestal basin burning with eternal pale-cyan mystical fire.
# ---------------------------------------------------------------------------
def make_ruin_brazier() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16, 28, 11, 2.8, asp[0])
    c.hline(7, 26, 30, asp[1])

    # --- Stepped Stone Pedestal Foot & Stem (x=7..24, y=21..29) ---
    c.poly([(8, 24), (23, 24), (25, 26), (25, 29), (6, 29), (6, 26)], stn[0])
    c.hline(9, 22, 25, con[4])   # 3/4 top ledge of pedestal base
    c.hline(7, 24, 26, con[5])   # front base lip
    c.rect(7, 27, 24, 28, pav[2])
    c.hline(8, 17, 27, con[3])
    c.vline(23, 26, 28, pav[1])
    c.vline(24, 26, 28, pav[0])

    # Short fluted stone pedestal stem (x=10..21, y=21..25)
    c.rect(10, 21, 21, 25, stn[0])
    c.rect(11, 22, 20, 24, con[3])
    c.vline(11, 22, 24, con[4])
    c.vline(19, 22, 24, pav[1])
    c.vline(20, 22, 24, pav[0])
    c.hline(11, 20, 22, stn[0])  # bowl overhang shadow on stem

    # --- Wide Carved Stone Brazier Bowl (x=4..27, y=12..22) ---
    # Bowl lower belly elevation (y=16..21)
    c.poly([(4, 15), (27, 15), (25, 19), (22, 21), (9, 21), (6, 19)], stn[0])
    for y, lx, rx in [(17, 5, 26), (18, 6, 25), (19, 7, 24), (20, 10, 21)]:
        c.hline(lx, rx, y, con[3])
        c.hline(lx, lx + 4, y, con[4])
        c.hline(rx - 4, rx, y, pav[2])
        c.px(rx, y, pav[1])
    # Carved glowing rune notches on front stone bowl belly
    for rx in (11, 16, 20):
        c.px(rx, 19, gls[4])
        c.px(rx, 20, pav[1])

    # 3/4 Elliptical Stone Rim Top Plane (y=12..18 -> 7px tall wide ellipse!)
    c.ellipse(15.5, 15.0, 11.2, 3.4, stn[0])
    c.ellipse(15.5, 15.0, 10.2, 2.7, con[4])
    # Inner stone rim lit by intense pale-cyan mystical firelight
    c.ellipse(15.5, 15.0, 8.4, 2.0, gls[4])
    # Dark glowing arcane coal bed inside basin
    c.ellipse(15.5, 15.2, 7.2, 1.5, nav[1])
    c.hline(10, 21, 15, gls[2])
    c.hline(12, 19, 16, tel[4])
    # Crisp 1px front outer stone rim highlight (y=17..18)
    c.hline(9, 22, 17, con[6])
    c.hline(12, 19, 17, gls[5])  # cyan firelight reflection on front rim!
    c.px(6, 16, con[5])
    c.px(7, 16, con[5])
    c.px(24, 16, con[3])

    # --- Eternal Pale-Cyan Mystical Fire (x=8..23, y=1..16) ---
    # Outer deep arcane sapphire/teal flame silhouette (soft dark-blue/teal ramp outline, zero black!)
    outer_flame = [
        (15, 2), (16, 3), (17, 5), (19, 4), (20, 6), (22, 8), (22, 12), (21, 15),
        (10, 15), (9, 12), (9, 9), (11, 6), (12, 7), (14, 4),
    ]
    c.poly(outer_flame, gls[2])
    # Left & right curling outer flame licks
    c.line(9, 11, 8, 8, blu[3])
    c.px(8, 7, gls[3])
    c.line(22, 11, 23, 8, tel[2])
    c.px(23, 7, tel[3])

    # Mid turquoise/cyan swirling tongues (y=4..15)
    mid_flame = [
        (15, 4), (16, 5), (18, 8), (20, 7), (20, 12), (19, 15),
        (12, 15), (11, 11), (13, 8), (14, 5),
    ]
    c.poly(mid_flame, tel[4])
    for fx, fy in [
        (14, 5), (15, 5), (14, 6), (15, 6), (16, 7), (13, 8), (14, 8), (17, 8), (19, 8),
        (12, 9), (13, 9), (15, 9), (16, 9), (18, 9), (12, 10), (18, 10), (19, 11),
    ]:
        c.px(fx, fy, gls[5])
    for fx, fy in [(15, 7), (16, 8), (13, 10), (17, 10), (12, 12), (19, 12), (11, 13), (20, 13)]:
        c.px(fx, fy, tel[5])

    # Incandescent white-cyan inner flame heart inside the brazier bowl (y=9..15)
    c.poly([(15, 8), (17, 11), (18, 14), (13, 14), (14, 10)], gls[6])
    for wx, wy in [
        (15, 10), (14, 11), (15, 11), (16, 11),
        (14, 12), (15, 12), (16, 12), (17, 12),
        (13, 13), (14, 13), (15, 13), (16, 13), (17, 13),
        (14, 14), (15, 14), (16, 14),
    ]:
        c.px(wx, wy, whi[6] if (wx in (15, 16) and wy in (12, 13, 14)) else cwh[5])

    # Detached rising mystical embers & sparks at top (y=1..5)
    c.px(15, 1, gls[6])
    c.px(11, 3, tel[5])
    c.px(11, 4, gls[4])
    c.px(20, 2, gls[5])
    c.px(22, 5, tel[4])

    # Moss on lower pedestal corners (cooled by cyan glow above)
    scatter_moss(c, [(8, 26, 2), (10, 28, 1), (22, 27, 1)])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-ruin-chest (2x2 = 32x32, Class A)
# Ancient rusted-iron and oak chest half-buried in moss with glowing rune clasp.
# ---------------------------------------------------------------------------
def make_ruin_chest() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    stl = R["steel"]
    cha = R["cha"]
    brk = R["brick"]
    sol = R["soil"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow beneath moss-buried base
    c.ellipse(16, 27.5, 14, 3.2, asp[0])
    c.hline(4, 29, 30, asp[1])

    # Back forest earth & stone bed behind half-buried chest
    c.ellipse(15, 25, 13, 4.2, sol[0])
    c.ellipse(15, 24.8, 12, 3.4, sol[2])

    # --- Ancient Oak & Rusted-Iron Relic Chest (x=5..26, y=6..26) ---
    c.rect(5, 7, 26, 25, dkw[0])
    # Slightly arched top lid silhouette at y=6
    c.hline(7, 24, 6, dkw[0])

    # 3/4 Vaulted Oak Lid Top Plane (y=7..14 -> 8px deep 3/4 top surface!)
    c.rect(6, 7, 25, 14, wod[3])
    c.hline(7, 24, 7, wod[2])    # rear curve shading
    c.hline(6, 25, 8, wod[4])    # sunlit upper vault
    c.hline(6, 25, 9, wod[5])    # brightest top-left daylight highlight strip
    c.hline(6, 25, 10, wod[4])
    c.hline(6, 25, 11, dkw[4])   # plank seam groove on top plane
    c.hline(6, 25, 12, wod[4])
    c.hline(6, 25, 13, wod[3])
    c.hline(6, 25, 14, dkw[4])

    # Crisp 1px front lid lip (y=15) + 1px lid overhang shadow seam (y=16)
    c.hline(6, 25, 15, wod[5])
    c.hline(6, 25, 16, dkw[0])

    # Front Chest Box Elevation (y=17..24)
    c.rect(6, 17, 25, 24, dkw[3])
    c.hline(6, 24, 17, wod[3])
    c.hline(6, 25, 20, dkw[1])   # horizontal front oak plank joint
    c.hline(6, 24, 21, dkw[4])
    c.vline(24, 17, 24, dkw[2])
    c.vline(25, 17, 24, dkw[1])

    # --- Heavy Weathered Iron & Rust-Patinated Straps (Left x=6..8, Mid x=14..17, Right x=23..25) ---
    for sx0, sx1 in [(6, 8), (14, 17), (23, 25)]:
        # Across 3/4 top lid plane (y=7..14)
        c.rect(sx0, 7, sx1, 14, stl[2])
        c.hline(sx0, sx1, 8, stl[4])
        c.hline(sx0, sx1, 9, stl[5] if sx0 < 20 else stl[4])
        # Rust patina flecks on iron bands
        c.px(sx0 + 1, 11, cha[3])
        c.px(sx0, 13, brk[3])
        # Front lid rim iron lip (y=15)
        c.hline(sx0, sx1, 15, stl[5] if sx0 < 20 else cha[4])
        # Down front vertical chest wall (y=17..24)
        c.rect(sx0, 17, sx1, 24, stl[1])
        c.vline(sx0, 17, 24, stl[3])
        c.px(sx0 + 1, 19, cha[2])
        c.px(sx0 + 1, 22, stl[4])  # iron rivet glint

    # --- Ornate Glowing Arcane Rune Clasp Plate in Center (x=13..18, y=14..21) ---
    c.rect(13, 14, 18, 21, stl[0])
    c.rect(14, 15, 17, 20, stl[2])
    c.hline(14, 17, 15, stl[4])
    # Glowing pale-cyan rune seal etched into lock plate
    c.px(15, 16, gls[6])
    c.px(16, 16, tel[5])
    c.px(14, 17, tel[4])
    c.px(15, 17, R["white"][6])
    c.px(16, 17, gls[6])
    c.px(17, 17, gls[4])
    c.px(15, 18, gls[5])
    c.px(16, 18, gls[6])
    c.px(15, 19, tel[4])

    # --- Half-Buried Forest Moss, Damp Soil & Creeping Ivy Encroaching Over Lower Chest ---
    # Thick uneven moss & earth banking up around bottom-left (y=20..28) and bottom-right (y=22..28)
    buried_mounds = [
        (5, 25, 3.8, 2.5),
        (9, 26, 4.2, 2.3),
        (15, 26.5, 4.5, 2.0),
        (22, 26, 4.5, 2.4),
        (26, 25, 3.5, 2.3),
    ]
    for mx, my, mrx, mry in buried_mounds:
        c.ellipse(mx, my, mrx, mry, mos[0])
        c.ellipse(mx, my - 0.3, mrx - 0.7, mry - 0.5, mos[2])
        c.px(int(mx - 1), int(my - 1), mos[4])
        c.px(int(mx), int(my - 1), mos[3])
        c.px(int(mx + 1), int(my), fol[2])

    # Damp soil & small ruin pebble accents tucked into moss bank
    for sx, sy, sc in [
        (12, 27, sol[2]), (13, 27, sol[3]), (14, 28, sol[1]),
        (19, 27, R["stone"][3]), (20, 27, R["stone"][4]), (20, 28, R["stone"][1]),
    ]:
        c.px(sx, sy, sc)

    # Moss blanket creeping across top-left corner of chest lid!
    scatter_moss(
        c,
        [
            (7, 7, 2), (10, 8, 2), (8, 10, 1),
            (6, 22, 2), (9, 24, 2), (24, 23, 2), (18, 25, 1),
        ],
        vine_pts=[(8, 14), (8, 15), (9, 16), (9, 17), (23, 14), (23, 15)],
    )
    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-ruin-slab-dc (3x2 = 48x32, Class C, decal=true)
# Walkable cracked ancient floor flagstones with faint recessed rune grooves.
# ---------------------------------------------------------------------------
def make_ruin_slab_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    lan = R["lane"]
    con = R["concrete"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]

    # Irregular broken ancient flagstone cluster (transparent outer margins so it sits
    # naturally as a walkable ground decal without a boxy 48x32 border!)
    slab_polys = [
        # Top-left weathered slab
        ([(5, 4), (20, 3), (22, 13), (13, 15), (4, 12)], lan[2], lan[4]),
        # Top-right slab
        ([(22, 4), (41, 4), (44, 11), (36, 15), (24, 13)], lan[1], lan[3]),
        # Center-left slab
        ([(3, 14), (13, 16), (22, 15), (20, 26), (7, 27), (2, 21)], lan[2], lan[3]),
        # Center-right large rune slab
        ([(24, 15), (37, 16), (45, 13), (44, 24), (35, 28), (22, 27)], lan[1], lan[3]),
    ]

    # 1px dark stone bedding / thin 1px southern slab edge thickness
    for pts, body_col, hi_col in slab_polys:
        shifted = [(px, py + 1) for px, py in pts]
        c.poly(shifted, pav[1])
    for pts, body_col, hi_col in slab_polys:
        c.poly(pts, body_col)
        # Subtle top-left slab edge highlight (low-contrast walkable stone harmony)
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            if y0 <= 16 and y1 <= 16 and x0 < x1:
                c.line(x0 + 1, y0 + 1, x1 - 1, y1 + 1, hi_col)

    # Detached small broken corner flagstone chips around perimeter
    chips = [
        (2, 8, 3, 10),
        (43, 6, 45, 8),
        (13, 28, 16, 29),
        (41, 26, 44, 28),
    ]
    for cx0, cy0, cx1, cy1 in chips:
        c.rect(cx0, cy0, cx1, cy1, pav[2])
        c.hline(cx0, cx1, cy0, lan[3])
        c.hline(cx0, cx1, cy1, pav[1])

    # Subtle weathered stone surface mottling (strictly soft low-contrast walkable tones)
    mottle = [
        (8, 7, lan[3]), (9, 7, lan[3]), (15, 9, pav[3]), (16, 9, pav[3]),
        (29, 7, lan[2]), (30, 7, lan[2]), (37, 9, pav[2]), (38, 8, lan[3]),
        (7, 19, lan[1]), (8, 19, lan[1]), (14, 23, lan[3]), (15, 23, lan[3]),
        (28, 22, lan[2]), (29, 22, lan[2]), (38, 20, pav[2]), (39, 20, pav[2]),
    ]
    for mx, my, mc in mottle:
        c.px(mx, my, mc)

    # --- Faint Recessed Ancient Arcane Circle & Rune Grooves Across Center Slabs ---
    # Engraved arcane circle centered around (23, 16), broken naturally by slab joints!
    rx, ry = 11.5, 7.2
    cx_c, cy_c = 23.5, 15.5
    for y in range(6, 26):
        for x in range(10, 38):
            if c.get_a(x, y) == 0:
                continue
            d = (((x - cx_c) / rx) ** 2 + ((y - cy_c) / ry) ** 2) ** 0.5
            if 0.90 <= d <= 1.04:
                c.px(x, y, gls[3] if (x + y) % 3 != 0 else tel[2])

    # Inner recessed runic sigil lines & faint cyan intersection nodes
    rune_grooves = [
        # Cardinal & central arcane glyph lines
        (23, 10, 23, 21),
        (16, 15, 31, 15),
        (19, 12, 23, 15),
        (28, 12, 24, 15),
        (19, 19, 23, 16),
        (28, 19, 24, 16),
    ]
    for x0, y0, x1, y1 in rune_grooves:
        c.line(x0, y0, x1, y1, gls[3])
    # Faint shimmering rune nodes inside recessed grooves
    for gx, gy, gc in [
        (23, 15, gls[5]), (24, 15, tel[4]),
        (23, 9, tel[4]), (23, 22, tel[3]),
        (12, 15, gls[4]), (35, 15, gls[4]),
        (19, 12, tel[4]), (28, 19, tel[4]),
    ]:
        if c.get_a(gx, gy) > 0:
            c.px(gx, gy, gc)

    # --- Jagged Fracture Cracks & Tiny Crevice Moss Tufts ---
    cracks = [
        (21, 4, 23, 14),
        (23, 14, 21, 26),
        (5, 13, 22, 14),
        (23, 14, 43, 12),
        (14, 7, 11, 13),
        (34, 16, 38, 24),
    ]
    for x0, y0, x1, y1 in cracks:
        c.line(x0, y0, x1, y1, pav[1])

    # Tiny walkable moss specks tucked inside stone cracks
    for mx, my, mi in [
        (21, 6, 2), (22, 7, 3), (13, 14, 3), (14, 14, 2),
        (32, 13, 2), (33, 13, 3), (22, 22, 2), (21, 23, 3),
        (36, 20, 2), (7, 25, 2),
    ]:
        if c.get_a(mx, my) > 0:
            c.px(mx, my, mos[mi])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-ruin-arch", 4, 3, "Class A", make_ruin_arch),
    ("wz-w03-ruin-obelisk", 2, 3, "Class A", make_ruin_obelisk),
    ("wz-w03-ruin-pillar-b", 2, 2, "Class A", make_ruin_pillar_b),
    ("wz-w03-ruin-altar", 3, 2, "Class A", make_ruin_altar),
    ("wz-w03-ruin-waystone", 2, 3, "Class A", make_ruin_waystone),
    ("wz-w03-ruin-wall", 4, 2, "Class A", make_ruin_wall),
    ("wz-w03-ruin-statue", 2, 3, "Class A", make_ruin_statue),
    ("wz-w03-ruin-brazier", 2, 2, "Class A", make_ruin_brazier),
    ("wz-w03-ruin-chest", 2, 2, "Class A", make_ruin_chest),
    ("wz-w03-ruin-slab-dc", 3, 2, "Class C (decal)", make_ruin_slab_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W03 Herbology, Forest & Grounds - Batch w03_b08 Ancient Rune Ruins, Trilithon & Altar (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
