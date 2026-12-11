#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Farm Valley batch fm01_b03.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b03
Title: 과수원 과일나무·포도밭·수확 소품 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Orchard Tree Sculpting Primitives (Multi-Lobed 2-5px Leaf Tufts)
# ---------------------------------------------------------------------------
def stamp_leaf_tuft(
    c: Canvas,
    tx: int,
    ty: int,
    ramp: list[RGBA],
    ti: int,
    style: str,
    variant: int,
    canopy_mask: np.ndarray,
) -> None:
    """Stamp a discrete 3-5px wide x 3-4px tall scalloped leaf/blossom tuft.

    Overlapping tufts shingled bottom-to-top build notched outer silhouettes
    and crisp overlapping internal leaf clusters — never smooth ellipses.
    """
    max_i = len(ramp) - 1
    c_hi = ramp[min(max_i, ti + 1)]
    c_md = ramp[max(0, min(max_i, ti))]
    c_dk = ramp[max(1, min(max_i, ti - 1))]
    c_cr = ramp[max(0, min(max_i, ti - 2))]

    def put(dx: int, dy: int, col: RGBA, only_over_canopy: bool = False) -> None:
        px_x, px_y = tx + dx, ty + dy
        if 0 <= px_x < c.w and 0 <= px_y < c.h:
            if only_over_canopy and not canopy_mask[px_y, px_x]:
                return
            c.buf[px_y, px_x] = col
            canopy_mask[px_y, px_x] = True

    if style == "blossom":
        # Fluffy 5x3 / 4x4 multi-petal sakura cluster
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 2, c_cr, only_over_canopy=True)
            put(2, 1, c_cr, only_over_canopy=True)
        else:
            put(0, -2, c_hi)
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_md)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
    elif style == "pointed":
        # Pointed hanging pear-leaf tuft (3x4 / 4x4)
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_md)
            put(1, 1, c_dk)
            put(0, 2, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)
        else:
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(0, 1, c_md)
            put(1, 1, c_dk)
            put(-1, 1, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)
    elif style == "autumn":
        # Crisp notched 4x3 autumn persimmon leaf cluster
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(-2, 0, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_md)
            put(1, 1, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
        else:
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(0, 1, c_dk)
            put(-1, 1, c_md)
            put(1, 1, c_cr, only_over_canopy=True)
    else:
        # Glossy 4x3 / 5x3 citrus leaf tuft
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 1, c_cr, only_over_canopy=True)
        else:
            put(0, -1, c_hi)
            put(1, -1, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)


def render_bough_lobe(
    c: Canvas,
    canopy_mask: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    bias: float,
    ramp: list[RGBA],
    style: str,
    seed: int,
    alt_ramp: list[RGBA] | None = None,
) -> None:
    """Sculpt one 3D bough lobe out of shingled 2-5px leaf-tuft clusters."""
    # 1. Carve inter-bough overhang crease onto any already-drawn lower canopy pixels
    for y in range(max(0, int(cy + ry * 0.25)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - (cy + 1.5)) / max(ry, 0.5)
            if 0.65 <= dx * dx + dy * dy <= 1.22 and canopy_mask[y, x]:
                c.buf[y, x] = ramp[0] if (x + y) % 3 != 0 else ramp[1]

    # 2. Collect staggered tuft anchors inside lobe
    anchors: list[tuple[int, int, int]] = []
    y_start = int(cy - ry)
    y_end = int(cy + ry)
    row_idx = 0
    for base_y in range(y_start, y_end + 1, 3):
        x_off = (row_idx % 2) * 2
        row_idx += 1
        for base_x in range(int(cx - rx) + x_off, int(cx + rx) + 1, 3):
            hval = (base_x * 73 + base_y * 31 + seed * 19) & 0xFF
            jx = (hval % 3) - 1
            jy = ((hval >> 3) % 3) - 1
            tx = base_x + jx
            ty = base_y + jy
            ndx = (tx - cx) / max(rx, 0.5)
            ndy = (ty - cy) / max(ry, 0.5)
            # Scalloped harmonic lobe boundary so lobe shape itself isn't an oval
            ang_mod = 0.08 * (((tx * 13 + ty * 7 + seed) % 5) - 2)
            if ndx * ndx + ndy * ndy <= 0.90 + ang_mod:
                anchors.append((ty, tx, hval))

    # Shingle bottom-to-top so upper tufts overlap lower tufts cleanly
    anchors.sort(key=lambda item: (-item[0], -item[1]))
    max_i = len(ramp) - 1

    for ty, tx, hval in anchors:
        g_light = -0.50 * ((tx - 23.0) / 19.0) - 0.64 * ((ty - 21.0) / 19.0)
        l_light = -0.44 * ((tx - cx) / max(rx, 1.0)) - 0.56 * ((ty - cy) / max(ry, 1.0))
        val = 0.54 * g_light + 0.46 * l_light + bias
        # Map [-0.85 .. +0.85] -> [1 .. max_i - 1]
        norm = max(0.0, min(1.0, (val + 0.78) / 1.52))
        ti = 1 + int(round(norm * (max_i - 2)))
        use_ramp = alt_ramp if (alt_ramp is not None and (hval % 4 == 0)) else ramp
        ti_clamped = max(1, min(len(use_ramp) - 2, ti))
        stamp_leaf_tuft(c, tx, ty, use_ramp, ti_clamped, style, hval, canopy_mask)


def finalize_canopy_outline(
    c: Canvas,
    canopy_mask: np.ndarray,
    ramp: list[RGBA],
    preserve_gaps: bool = False,
) -> None:
    """Apply selective material-colored dark-ramp outline & seal tiny 1px pinholes."""
    # Seal isolated 1px transparent pinholes (all 4 orthogonal neighbors are canopy)
    if not preserve_gaps:
        for y in range(1, c.h - 1):
            for x in range(1, c.w - 1):
                if not canopy_mask[y, x] and c.buf[y, x, 3] == 0:
                    if (
                        canopy_mask[y - 1, x]
                        and canopy_mask[y + 1, x]
                        and canopy_mask[y, x - 1]
                        and canopy_mask[y, x + 1]
                    ):
                        c.buf[y, x] = ramp[1]
                        canopy_mask[y, x] = True

    # Selective outline on outer canopy pixels (never pure black, sel-out by light direction)
    edge_updates: list[tuple[int, int, RGBA]] = []
    for y in range(c.h):
        for x in range(c.w):
            if not canopy_mask[y, x]:
                continue
            emp_up = y == 0 or c.buf[y - 1, x, 3] == 0
            emp_dn = y == c.h - 1 or c.buf[y + 1, x, 3] == 0
            emp_lt = x == 0 or c.buf[y, x - 1, 3] == 0
            emp_rt = x == c.w - 1 or c.buf[y, x + 1, 3] == 0
            if not (emp_up or emp_dn or emp_lt or emp_rt):
                continue
            if emp_dn and y >= 28:
                edge_updates.append((x, y, ramp[0]))
            elif emp_rt and x >= 31 and y >= 18:
                edge_updates.append((x, y, ramp[0]))
            elif emp_dn or emp_rt:
                edge_updates.append((x, y, ramp[1]))
            elif x <= 25 and y <= 17:
                edge_updates.append((x, y, ramp[2]))
            else:
                edge_updates.append((x, y, ramp[1]))

    for x, y, col in edge_updates:
        c.buf[y, x] = col


def draw_furrowed_trunk(
    c: Canvas,
    bark: list[RGBA],
    dark_bark: list[RGBA],
    center_x: int = 24,
    lean: int = 0,
    cherry_lenticels: bool = False,
) -> None:
    """Draw a textured furrowed trunk with flaring surface roots & moss pockets."""
    mos = R["moss"]
    soi = R["soil"]

    # Soft layered ground contact shadow (shifted +2px bottom-right for top-left sun)
    c.shadow_ellipse(center_x + 2, 58, 14.5, 4.2, soi[0])
    c.shadow_ellipse(center_x + 1, 57, 10.5, 3.0, dark_bark[0])

    # Trunk column y=35..55 with subtle organic taper and optional lean
    for y in range(35, 56):
        t = (y - 35) / 20.0
        cx = center_x + int(round(lean * (1.0 - t)))
        half_w = 4 if y < 44 else (5 if y < 51 else 6)
        x0 = cx - half_w
        x1 = cx + half_w - 1
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = bark[1]
            elif rel == span:
                col = dark_bark[0]
            elif rel == 1:
                col = bark[4]
            elif rel == 2:
                col = bark[5] if (y + x) % 4 != 0 else bark[3]
            elif rel >= span - 1:
                col = bark[1]
            else:
                # Diagonal/vertical bark furrow ridges
                furrow = (x * 2 + (y // 2)) % 4
                if furrow == 0:
                    col = bark[1]
                elif furrow == 1:
                    col = bark[4]
                elif furrow == 2:
                    col = bark[3]
                else:
                    col = bark[2]
            # Under-canopy cast shadow band at top of trunk (y=35..39)
            if y <= 38:
                col = dark_bark[1] if rel > 1 else bark[1]
            elif y <= 40 and col in (bark[4], bark[5]):
                col = bark[2]
            c.px(x, y, col)

        if cherry_lenticels and y in (42, 45, 48, 52):
            c.px(cx - 2, y, bark[5])
            c.px(cx - 1, y, bark[4])
            c.px(cx + 1, y, bark[3])

    # Bark knot hole around y=46..48
    kx = center_x + (1 if lean >= 0 else -1)
    c.px(kx, 47, dark_bark[0])
    c.px(kx - 1, 46, bark[4])
    c.px(kx, 48, bark[2])

    # Root flare: 3 gnarled surface roots spreading onto ground (y=54..60)
    # Left sunlit root
    for i, (rx, ry) in enumerate([(center_x - 5, 55), (center_x - 7, 56), (center_x - 9, 57), (center_x - 10, 58)]):
        c.px(rx, ry, bark[4] if i < 3 else bark[3])
        c.px(rx, ry + 1, bark[2])
        c.px(rx + 1, ry + 1, dark_bark[1])
    # Center-front root toe
    for rx, ry, rc in [
        (center_x - 2, 56, bark[4]),
        (center_x - 1, 56, bark[3]),
        (center_x - 2, 57, bark[3]),
        (center_x - 1, 57, bark[2]),
        (center_x - 2, 58, bark[1]),
        (center_x + 1, 56, dark_bark[1]),
        (center_x + 1, 57, bark[2]),
        (center_x + 2, 58, bark[1]),
    ]:
        c.px(rx, ry, rc)
    # Right shaded root
    for i, (rx, ry) in enumerate([(center_x + 4, 55), (center_x + 6, 56), (center_x + 8, 57), (center_x + 9, 58)]):
        c.px(rx, ry, bark[2] if i < 2 else bark[1])
        c.px(rx, ry + 1, dark_bark[0])
        c.px(rx - 1, ry, bark[3])

    # Tiny moss & grass tufts nestled between flaring roots
    for mx, my, mc in [
        (center_x - 6, 58, mos[3]),
        (center_x - 5, 58, mos[4]),
        (center_x - 4, 57, mos[2]),
        (center_x + 4, 58, mos[2]),
        (center_x + 5, 58, mos[3]),
        (center_x + 3, 55, mos[2]),
    ]:
        c.px(mx, my, mc)


# ---------------------------------------------------------------------------
# 1. fm-w01-orc-orange (3x4 = 48x64, Class B)
# Sunlit orchard citrus tree with glossy emerald foliage dotted with bright orange fruits.
# ---------------------------------------------------------------------------
def make_orc_orange() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    grn = R["green"]
    wod = R["wood"]
    dkw = R["darkwood"]
    aka = R["aka"]
    cha = R["cha"]
    mpl = R["maple"]
    yel = R["yellow"]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back/lower skirt boughs (drawn behind trunk fork)
    render_bough_lobe(c, mask, 13, 33, 9.5, 7.5, -0.22, fol, "citrus", seed=11)
    render_bough_lobe(c, mask, 35, 34, 9.5, 7.5, -0.30, fol, "citrus", seed=23)

    # Furrowed citrus trunk + Y-branches reaching into crown
    draw_furrowed_trunk(c, wod, dkw, center_x=24, lean=0)
    c.line(22, 36, 15, 30, wod[2])
    c.line(23, 36, 16, 30, wod[3])
    c.line(26, 36, 33, 31, dkw[2])
    c.line(25, 36, 32, 31, wod[2])

    # Mid-tier & sunlit 3/4 top-plane dome boughs
    citrus_alt = [fol[0], fol[1], grn[2], grn[3], fol[5], grn[5], fol[6]]
    render_bough_lobe(c, mask, 24, 34, 11.5, 8.0, -0.18, fol, "citrus", seed=37)
    render_bough_lobe(c, mask, 12, 23, 9.5, 8.5, 0.05, fol, "citrus", seed=41, alt_ramp=citrus_alt)
    render_bough_lobe(c, mask, 35, 24, 9.5, 8.5, -0.10, fol, "citrus", seed=53)
    render_bough_lobe(c, mask, 24, 24, 12.0, 9.0, 0.08, fol, "citrus", seed=67, alt_ramp=citrus_alt)
    # Visible 3/4 sunlit top crown lobes (y=3..21)
    render_bough_lobe(c, mask, 30, 14, 9.5, 7.5, 0.14, fol, "citrus", seed=79)
    render_bough_lobe(c, mask, 18, 13, 10.5, 8.0, 0.34, fol, "citrus", seed=83, alt_ramp=citrus_alt)
    render_bough_lobe(c, mask, 24, 10, 9.5, 6.8, 0.30, fol, "citrus", seed=97, alt_ramp=citrus_alt)

    finalize_canopy_outline(c, mask, fol, preserve_gaps=False)

    # Sculpt 14 plump 3x3 / 4x3 bright citrus oranges nestled among leaf tufts
    oranges = [
        (14, 13, True), (23, 10, True), (31, 14, False),
        (9, 21, True), (18, 19, True), (27, 18, True), (37, 22, False),
        (13, 28, True), (22, 26, True), (32, 27, False),
        (9, 34, False), (17, 35, True), (28, 34, False), (37, 33, False),
    ]
    for ox, oy, bright in oranges:
        # Subtle dark leaf-pocket behind top-right of orange so fruit pops in 3D
        c.px(ox + 1, oy - 1, fol[0])
        c.px(ox + 2, oy, fol[1])
        c.px(ox + 1, oy + 2, fol[0])
        # 3x3 plump orange body
        c.rect(ox - 1, oy - 1, ox + 1, oy + 1, aka[5] if bright else aka[4])
        c.px(ox - 1, oy - 1, yel[5] if bright else aka[7])  # crisp top-left glossy citrus highlight
        c.px(ox, oy - 1, grn[3])                            # tiny green citrus calyx stem dot
        c.px(ox - 1, oy, aka[6] if bright else cha[6])
        c.px(ox, oy, aka[6] if bright else aka[5])
        c.px(ox + 1, oy, mpl[4])
        c.px(ox - 1, oy + 1, aka[5])
        c.px(ox, oy + 1, mpl[4])
        c.px(ox + 1, oy + 1, mpl[3])

    # 1 fallen bright orange at root base
    c.px(16, 58, aka[6])
    c.px(17, 58, mpl[4])
    c.px(16, 59, mpl[3])
    c.px(17, 59, fol[0])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-orc-cherry (3x4 = 48x64, Class B)
# Graceful orchard cherry tree crowned with billowy pale-pink spring blossom clusters.
# ---------------------------------------------------------------------------
def make_orc_cherry() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    pnk = R["pink"]
    wht = R["white"]
    grn = R["green"]
    wod = R["wood"]
    dkw = R["darkwood"]
    sakura = [pnk[0], pnk[1], pnk[2], pnk[3], pnk[4], pnk[5], wht[6]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back lower blossom clouds (wide, graceful horizontal tiers)
    render_bough_lobe(c, mask, 11, 32, 9.0, 6.8, -0.18, sakura, "blossom", seed=13)
    render_bough_lobe(c, mask, 36, 33, 9.0, 6.8, -0.26, sakura, "blossom", seed=29)

    # Dark banded cherry trunk with wide spreading sakura limbs peeking in gaps
    draw_furrowed_trunk(c, wod, dkw, center_x=24, lean=-1, cherry_lenticels=True)
    # Spreading dark cherry branches visible in airy lower/mid gaps
    for bx0, by0, bx1, by1, bc in [
        (22, 37, 13, 29, dkw[2]),
        (23, 37, 14, 29, wod[3]),
        (25, 37, 35, 30, dkw[1]),
        (24, 37, 34, 30, dkw[3]),
        (23, 35, 22, 26, dkw[2]),
    ]:
        c.line(bx0, by0, bx1, by1, bc)

    # Mid & upper billowy sakura tiers
    render_bough_lobe(c, mask, 24, 34, 9.5, 6.5, -0.12, sakura, "blossom", seed=31)
    render_bough_lobe(c, mask, 10, 22, 8.8, 7.2, 0.10, sakura, "blossom", seed=43)
    render_bough_lobe(c, mask, 37, 23, 8.8, 7.2, -0.06, sakura, "blossom", seed=59)
    render_bough_lobe(c, mask, 24, 23, 11.5, 8.0, 0.12, sakura, "blossom", seed=71)
    # Sunlit 3/4 top-plane billowy blossom crown
    render_bough_lobe(c, mask, 31, 13, 9.5, 7.0, 0.18, sakura, "blossom", seed=89)
    render_bough_lobe(c, mask, 17, 12, 10.5, 7.5, 0.36, sakura, "blossom", seed=101)
    render_bough_lobe(c, mask, 24, 9, 9.5, 6.2, 0.34, sakura, "blossom", seed=113)

    finalize_canopy_outline(c, mask, sakura, preserve_gaps=True)

    # Delicate 5-petal star blossom highlights & tiny emerald spring leaf shoots
    star_blooms = [
        (14, 9), (21, 7), (27, 11), (11, 18), (19, 16),
        (29, 18), (36, 20), (15, 26), (25, 27), (33, 28),
    ]
    for sx, sy in star_blooms:
        c.px(sx, sy, pnk[2])      # warm flower heart
        c.px(sx - 1, sy, wht[6])  # sunlit left petal
        c.px(sx, sy - 1, wht[6])  # sunlit top petal
        c.px(sx + 1, sy, pnk[5])
        c.px(sx, sy + 1, pnk[4])

    # Tiny fresh spring leaf shoots peeking at bough tips
    for lx, ly in [(5, 24), (9, 35), (20, 38), (30, 37), (41, 25), (38, 35)]:
        c.px(lx, ly, grn[3])
        c.px(lx + 1, ly, grn[4])
        c.px(lx, ly + 1, grn[1])

    # Scattered fallen pink sakura petals around root flare
    for px_x, px_y, pc in [
        (13, 57, pnk[5]), (14, 57, pnk[4]), (17, 59, wht[6]),
        (21, 60, pnk[5]), (29, 59, pnk[4]), (33, 57, pnk[5]), (35, 58, pnk[3]),
    ]:
        c.px(px_x, px_y, pc)

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-orc-pear (3x4 = 48x64, Class B)
# Full-canopy orchard pear tree hung with golden teardrop pears over a sturdy trunk.
# ---------------------------------------------------------------------------
def make_orc_pear() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]

    pear_leaf = [grn[0], mid[1], grn[2], grn[3], grn[4], grn[5], mid[7]]
    pear_alt = [mid[0], mid[1], mid[2], mid[4], grn[4], mid[6], yel[5]]
    mask = np.zeros((c.h, c.w), dtype=bool)

    # Stately pyramidal-domed pear crown: wide lower skirt -> mid tier -> taller apex crown
    render_bough_lobe(c, mask, 12, 34, 9.5, 7.5, -0.24, pear_leaf, "pointed", seed=17)
    render_bough_lobe(c, mask, 36, 34, 9.5, 7.5, -0.32, pear_leaf, "pointed", seed=27)

    draw_furrowed_trunk(c, wod, dkw, center_x=24, lean=0)
    c.line(22, 36, 16, 30, wod[3])
    c.line(26, 36, 32, 30, dkw[2])

    render_bough_lobe(c, mask, 24, 35, 11.5, 8.0, -0.18, pear_leaf, "pointed", seed=39)
    render_bough_lobe(c, mask, 13, 24, 9.2, 8.2, 0.04, pear_leaf, "pointed", seed=51, alt_ramp=pear_alt)
    render_bough_lobe(c, mask, 35, 25, 9.2, 8.2, -0.10, pear_leaf, "pointed", seed=63)
    render_bough_lobe(c, mask, 24, 24, 11.0, 8.8, 0.08, pear_leaf, "pointed", seed=77, alt_ramp=pear_alt)
    # Pyramidal upper 3/4 top dome (reaching y=2..19)
    render_bough_lobe(c, mask, 29, 14, 8.5, 7.2, 0.14, pear_leaf, "pointed", seed=85)
    render_bough_lobe(c, mask, 19, 13, 9.0, 7.5, 0.32, pear_leaf, "pointed", seed=95, alt_ramp=pear_alt)
    render_bough_lobe(c, mask, 24, 8, 8.0, 6.2, 0.34, pear_leaf, "pointed", seed=107, alt_ramp=pear_alt)

    finalize_canopy_outline(c, mask, pear_leaf, preserve_gaps=False)

    # 13 unmistakable golden teardrop pears (narrow 2px neck + stem, plump 3px golden belly)
    pears = [
        (17, 13, True), (27, 12, True),
        (11, 21, True), (21, 19, True), (31, 20, False), (37, 25, False),
        (14, 29, True), (24, 27, True), (33, 29, False),
        (9, 36, True), (18, 37, True), (29, 36, False), (38, 36, False),
    ]
    for px_x, px_y, bright in pears:
        # Recessed dark foliage shadow behind pear neck & right edge
        c.px(px_x + 1, px_y - 2, fol[0])
        c.px(px_x + 2, px_y, fol[0])
        c.px(px_x + 1, px_y + 2, grn[0])
        # Tiny brown stem
        c.px(px_x, px_y - 2, dkw[2])
        # Narrow 2px teardrop neck
        c.px(px_x, px_y - 1, yel[5] if bright else cha[7])
        c.px(px_x + 1, px_y - 1, cha[5] if bright else cha[4])
        # Plump 3px wide x 2px tall pear belly
        c.px(px_x - 1, px_y, yel[5] if bright else cha[7])
        c.px(px_x, px_y, cha[7] if bright else cha[6])
        c.px(px_x + 1, px_y, cha[5] if bright else cha[4])
        c.px(px_x - 1, px_y + 1, cha[6] if bright else cha[5])
        c.px(px_x, px_y + 1, cha[5] if bright else cha[4])
        c.px(px_x + 1, px_y + 1, cha[3])
        # Rounded bottom calyx base
        c.px(px_x, px_y + 2, cha[4])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-orc-fig (3x4 = 48x64, Class B)
# Autumn orchard persimmon tree with russet leaves and bright vermilion persimmons.
# ---------------------------------------------------------------------------
def make_orc_fig() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mpl = R["maple"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    wod = R["wood"]
    dkw = R["darkwood"]

    # Deep russet-burgundy & warm autumn leaf ramps so bright vermilion persimmons glow like lanterns
    russet = [mpl[0], mpl[1], brk[2], mpl[3], aka[3], cha[4], cha[5]]
    russet_alt = [dkw[0], mpl[1], mpl[2], brk[3], mpl[4], aka[4], cha[6]]
    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back autumn bough pads (leaving picturesque open branch gaps)
    render_bough_lobe(c, mask, 11, 32, 8.2, 6.5, -0.20, russet, "autumn", seed=19)
    render_bough_lobe(c, mask, 37, 33, 8.5, 6.5, -0.28, russet, "autumn", seed=33)

    # Gnarled leaning persimmon trunk + crooked dark branches visible inside airy autumn crown
    draw_furrowed_trunk(c, wod, dkw, center_x=23, lean=2)
    branches = [
        (24, 36, 14, 27, dkw[2]),
        (25, 36, 15, 27, wod[3]),
        (26, 36, 36, 28, dkw[1]),
        (25, 35, 35, 28, wod[2]),
        (25, 34, 21, 20, dkw[2]),
        (26, 34, 31, 21, dkw[1]),
    ]
    for bx0, by0, bx1, by1, bc in branches:
        c.line(bx0, by0, bx1, by1, bc)

    # Distinct multi-pad autumn boughs
    render_bough_lobe(c, mask, 24, 34, 8.5, 6.0, -0.14, russet, "autumn", seed=47)
    render_bough_lobe(c, mask, 11, 21, 8.5, 7.0, 0.08, russet, "autumn", seed=61, alt_ramp=russet_alt)
    render_bough_lobe(c, mask, 36, 22, 8.8, 7.2, -0.06, russet, "autumn", seed=73)
    render_bough_lobe(c, mask, 23, 23, 9.2, 7.0, 0.10, russet, "autumn", seed=87, alt_ramp=russet_alt)
    # Upper 3/4 sunlit autumn crown pads
    render_bough_lobe(c, mask, 31, 12, 8.8, 6.6, 0.18, russet, "autumn", seed=99)
    render_bough_lobe(c, mask, 17, 11, 9.5, 7.0, 0.34, russet, "autumn", seed=109, alt_ramp=russet_alt)
    render_bough_lobe(c, mask, 24, 8, 8.2, 5.8, 0.30, russet, "autumn", seed=121, alt_ramp=russet_alt)

    finalize_canopy_outline(c, mask, russet, preserve_gaps=True)

    # 15 glowing vermilion persimmons (squat 4x3 plump fruit + signature 3px green-brown 4-lobed calyx cap)
    persimmons = [
        (14, 10), (23, 8), (32, 12),
        (8, 20), (17, 18), (27, 17), (38, 21),
        (13, 27), (23, 25), (33, 26),
        (9, 34), (17, 34), (26, 35), (35, 34), (40, 32),
    ]
    for fx, fy in persimmons:
        # Crisp dark russet shadow halo on right/bottom so vermilion fruit pops clearly
        c.px(fx + 2, fy, mpl[0])
        c.px(fx + 2, fy + 1, mpl[0])
        c.px(fx, fy + 2, mpl[0])
        c.px(fx + 1, fy + 2, mpl[0])
        # Signature 3px persimmon leafy star calyx cap on top
        c.px(fx - 1, fy - 1, mid[3])
        c.px(fx, fy - 1, mid[1])
        c.px(fx + 1, fy - 1, mid[2])
        # Squat plump 4x2 vermilion-orange persimmon body
        c.px(fx - 1, fy, yel[5])    # bright glossy highlight
        c.px(fx, fy, aka[6])
        c.px(fx + 1, fy, aka[5])
        c.px(fx - 1, fy + 1, aka[6])
        c.px(fx, fy + 1, aka[5])
        c.px(fx + 1, fy + 1, mpl[4])

    # Fallen autumn russet leaves & 1 ripe persimmon at base
    for lx, ly, lc in [
        (12, 58, aka[4]), (13, 58, mpl[3]), (19, 60, cha[5]),
        (31, 58, mpl[4]), (32, 59, mpl[2]),
    ]:
        c.px(lx, ly, lc)
    c.rect(28, 57, 29, 58, aka[6])
    c.px(29, 58, mpl[4])
    c.px(28, 56, mid[2])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-orc-vine-r (4x2 = 64x32, Class B)
# Vineyard timber post-and-wire trellis laden with heavy purple grape clusters.
# ---------------------------------------------------------------------------
def make_orc_vine_r() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    soi = R["soil"]
    mos = R["moss"]
    grn = R["green"]
    fol = R["foliage"]
    rft = R["rooftile"]
    nav = R["navy"]
    pnk = R["pink"]

    # Tilled vineyard earth strip & bottom-right ground shadow (y=25..30)
    c.shadow_under(4, 61, 27, 30, soi[0])
    for x in range(4, 60):
        top_y = 25 + ((x * 7) % 2)
        c.px(x, top_y, soi[3] if x % 3 != 0 else soi[4])
        c.px(x, top_y + 1, soi[2])
        c.px(x, 28, soi[1])
        c.px(x, 29, soi[0])
    # Tiny grass tufts along row base
    for gx in (7, 15, 27, 37, 49, 56):
        c.px(gx, 26, mos[3])
        c.px(gx + 1, 25, grn[3])

    # Two horizontal galvanized trellis wires across posts (y=10 and y=19)
    c.hline(7, 57, 10, stl[4])
    c.hline(7, 57, 11, stl[2])
    c.hline(7, 57, 19, stl[4])
    c.hline(7, 57, 20, stl[1])

    # Two gnarled woody grapevine trunks (x=18..20 and x=43..45) climbing to cordon wire
    for vx in (19, 44):
        for vy in range(12, 27):
            off = ((vy // 3) % 2) - 1
            c.px(vx + off, vy, wod[3])
            c.px(vx + off + 1, vy, wod[2])
            c.px(vx + off + 2, vy, dkw[1])
        # Horizontal woody cordon arms along upper wire
        c.hline(vx - 7, vx + 7, 11, wod[3])
        c.hline(vx - 7, vx + 7, 12, dkw[2])

    # 3 sturdy 3/4 vineyard timber posts (left x=4..8, center x=30..34, right x=55..59)
    for px0 in (4, 30, 55):
        px1 = px0 + 4
        c.rect(px0, 4, px1, 28, dkw[1])
        # Visible 3/4 flat square post top cap (y=4..6)
        c.rect(px0 + 1, 5, px1 - 1, 6, flw[5])
        c.hline(px0 + 1, px1 - 1, 4, wod[2])
        c.hline(px0 + 1, px1 - 1, 7, flw[4])
        # Post front elevation with wood grain
        for py in range(8, 28):
            c.px(px0 + 1, py, flw[4] if py % 4 != 0 else flw[3])
            c.px(px0 + 2, py, flw[3])
            c.px(px0 + 3, py, wod[2])
        # Iron wire staples on posts
        c.px(px0 + 2, 10, stl[5])
        c.px(px0 + 2, 19, stl[5])

    # Diagonal timber brace struts on outer posts
    c.line(9, 13, 13, 26, wod[3])
    c.line(9, 14, 12, 26, dkw[2])
    c.line(54, 13, 50, 26, wod[2])
    c.line(54, 14, 51, 26, dkw[1])

    # Lush 3/4 scalloped grapevine leaf canopy along upper trellis (y=4..18)
    vine_mask = np.zeros((c.h, c.w), dtype=bool)
    vine_ramp = [grn[0], fol[1], grn[2], grn[3], grn[4], grn[5]]
    for lx, ly, rx, ry, sd in [
        (14, 11, 5.5, 4.8, 11),
        (23, 10, 6.2, 5.2, 23),
        (39, 10, 6.2, 5.2, 37),
        (48, 11, 5.8, 4.8, 51),
    ]:
        render_bough_lobe(c, vine_mask, lx, ly, rx, ry, 0.16, vine_ramp, "pointed", seed=sd)
    finalize_canopy_outline(c, vine_mask, vine_ramp, preserve_gaps=True)

    # Curled green vine tendrils gripping the wires
    for tx in (10, 28, 35, 53):
        c.px(tx, 9, grn[4])
        c.px(tx + 1, 8, grn[5])
        c.px(tx + 1, 18, grn[3])

    # 7 heavy conical purple grape clusters hanging prominently below vine leaves (y=14..24)
    def draw_grape_bunch(gx: int, gy: int, large: bool = True) -> None:
        rows = (
            [(-2, 2), (-2, 2), (-1, 2), (-1, 1), (0, 1), (0, 0)]
            if large
            else [(-1, 2), (-1, 2), (-1, 1), (0, 1), (0, 0)]
        )
        # Stem connecting to vine
        c.px(gx, gy - 1, wod[3])
        for ry_i, (rx0, rx1) in enumerate(rows):
            yy = gy + ry_i
            for xx in range(gx + rx0, gx + rx1 + 1):
                # Individual round berry shading inside cluster
                berry = ((xx - gx) + ry_i) % 3
                if xx == gx + rx1 or ry_i == len(rows) - 1:
                    col = nav[0] if ry_i > 2 else rft[0]
                elif berry == 0 and xx <= gx:
                    col = nav[4] if ry_i <= 2 else rft[3]  # dusty lavender grape bloom glint
                elif berry == 1:
                    col = rft[2]
                else:
                    col = pnk[1] if ry_i < 3 else rft[1]
                c.px(xx, yy, col)

    for bx, by, big in [
        (13, 15, False), (18, 16, True), (24, 15, True), (28, 16, False),
        (38, 15, True), (44, 16, True), (49, 15, False),
    ]:
        draw_grape_bunch(bx, by, large=big)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-orc-ladder (2x3 = 32x48, Class A)
# Sturdy wooden orchard picking stepladder with a wicker fruit basket on top.
# ---------------------------------------------------------------------------
def make_orc_ladder() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    flw = R["floorwood"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    strw = R["straw"]
    stl = R["steel"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]
    soi = R["soil"]

    # Ground contact shadows under front & rear ladder legs + subtle shadow bar
    c.shadow_ellipse(16, 44, 11.5, 2.6, soi[0])
    c.shadow_ellipse(19, 39, 8.5, 2.0, soi[0])

    # 1. Rear A-frame support legs (x converges upward from 11 & 25 at y=39 to 12 & 22 at y=16)
    for y in range(16, 40):
        t = (y - 16) / 23.0
        lx = int(round(12 - 1.0 * t))
        rx = int(round(22 + 3.0 * t))
        c.px(lx, y, wod[2])
        c.px(lx + 1, y, wod[3])
        c.px(lx + 2, y, dkw[1])
        c.px(rx, y, wod[2])
        c.px(rx + 1, y, wod[1])
        c.px(rx + 2, y, dkw[0])

    # Rear cross-brace dowel & folding iron spreader arms
    c.hline(12, 25, 28, wod[2])
    c.hline(12, 25, 29, dkw[1])
    c.line(9, 26, 13, 26, stl[3])
    c.line(21, 26, 25, 26, stl[2])
    c.px(11, 26, stl[5])
    c.px(23, 26, stl[4])

    # 2. Front stepped ladder side stiles (y=16..45, tapering slightly narrower toward top)
    for y in range(16, 45):
        t = (y - 16) / 28.0
        flx = int(round(8 - 3.0 * t))   # x=8 at top -> x=5 at bottom
        frx = int(round(19 + 2.0 * t))  # x=19 at top -> x=21 at bottom
        # Left stile (3px wide + 1px dark edge)
        c.px(flx, y, dkw[2])
        c.px(flx + 1, y, flw[5])
        c.px(flx + 2, y, flw[3])
        c.px(flx + 3, y, wod[2])
        # Right stile
        c.px(frx, y, wod[2])
        c.px(frx + 1, y, flw[4])
        c.px(frx + 2, y, flw[2])
        c.px(frx + 3, y, dkw[1])
    # Rubber/iron foot caps at bottom of front stiles
    c.hline(5, 8, 45, dkw[0])
    c.hline(21, 24, 45, dkw[0])

    # 3. Four flat 3/4 wooden step treads (2px sunlit top plane + 1px front fascia + shadow)
    for sy in (21, 27, 33, 39):
        t = (sy - 16) / 28.0
        sx0 = int(round(8 - 3.0 * t)) + 1
        sx1 = int(round(19 + 2.0 * t)) + 2
        c.hline(sx0, sx1, sy - 1, wod[1])       # back edge contour
        c.hline(sx0, sx1, sy, flw[5])           # sunlit 3/4 flat tread top
        c.hline(sx0, sx1, sy + 1, cha[6])       # front tread lip highlight
        c.hline(sx0, sx1, sy + 2, wod[2])       # front tread thickness
        c.hline(sx0 + 1, sx1 - 1, sy + 3, dkw[1])  # cast shadow under step
        # Steel tie-rod bolt heads on outer stiles
        c.px(sx0 - 1, sy + 1, stl[5])
        c.px(sx1 + 1, sy + 1, stl[3])

    # 4. Top 3/4 plank cap platform (x=7..23, y=12..17)
    c.rect(7, 12, 23, 17, dkw[1])
    c.rect(8, 13, 22, 15, flw[5])   # 3px visible flat top plane
    c.hline(8, 22, 13, flw[4])
    c.hline(8, 22, 15, cha[7])      # crisp front edge highlight
    c.hline(8, 22, 16, flw[2])      # front apron fascia
    # Iron hinge brackets on platform corners
    c.rect(7, 15, 8, 17, stl[3])
    c.px(8, 15, stl[5])
    c.rect(22, 15, 23, 17, stl[2])

    # 5. Woven wicker harvest basket sitting on top platform (x=9..21, y=2..14)
    # Bent-willow arched handle (y=2..8)
    for hx, hy, hc in [
        (11, 7, strw[3]), (11, 5, strw[4]), (11, 4, cha[6]),
        (12, 3, strw[5]), (13, 2, strw[5]), (14, 2, cha[7]), (15, 2, strw[5]), (16, 2, strw[4]), (17, 3, cha[5]),
        (18, 4, cha[5]), (18, 5, cha[4]), (18, 7, cha[3]),
        (13, 3, cha[4]), (14, 3, cha[4]), (15, 3, cha[3]), (16, 3, dkw[2]),
    ]:
        c.px(hx, hy, hc)

    # Shiny red & golden apples heaped inside basket opening (y=5..9)
    for ax, ay, is_red in [(12, 7, True), (15, 6, False), (17, 7, True), (14, 8, True)]:
        c.rect(ax - 1, ay - 1, ax + 1, ay, red[3] if is_red else cha[6])
        c.px(ax - 1, ay - 1, red[5] if is_red else yel[5])
        c.px(ax + 1, ay, red[1] if is_red else cha[4])
    c.px(15, 5, grn[4])  # fresh green apple leaf

    # Basket braided rim (x=9..20, y=8..9) & tapered woven body (x=10..19, y=10..14)
    c.hline(9, 20, 8, cha[6])
    for bx in range(9, 21):
        c.px(bx, 9, strw[4] if bx % 2 == 0 else cha[4])
    c.px(9, 8, wod[1])
    c.px(20, 8, dkw[1])
    c.px(20, 9, dkw[1])
    for by in range(10, 15):
        for bx in range(10, 20):
            if bx == 10:
                col = wod[2]
            elif bx == 19 or by == 14:
                col = dkw[1]
            else:
                weave = (bx + by) % 2 == 0
                if bx <= 13:
                    col = strw[4] if weave else cha[5]
                elif bx <= 16:
                    col = cha[5] if weave else cha[3]
                else:
                    col = cha[3] if weave else wod[2]
            c.px(bx, by, col)

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-orc-crate-a (2x2 = 32x32, Class A)
# Slatted timber orchard crates overflowing with shiny red and green apples.
# ---------------------------------------------------------------------------
def make_orc_crate_a() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    flw = R["floorwood"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    grn = R["green"]
    yel = R["yellow"]
    wht = R["white"]
    soi = R["soil"]

    def stamp_apple(ax: int, ay: int, kind: str) -> None:
        if kind == "red":
            c.rect(ax - 1, ay - 1, ax + 1, ay + 1, red[3])
            c.px(ax - 1, ay - 1, wht[6])
            c.px(ax, ay - 1, red[4])
            c.px(ax + 1, ay - 1, red[2])
            c.px(ax - 1, ay, red[4])
            c.px(ax + 1, ay, mpl[2])
            c.px(ax - 1, ay + 1, red[2])
            c.px(ax, ay + 1, mpl[2])
            c.px(ax + 1, ay + 1, red[0])
        else:
            c.rect(ax - 1, ay - 1, ax + 1, ay + 1, grn[3])
            c.px(ax - 1, ay - 1, yel[5])
            c.px(ax, ay - 1, grn[4])
            c.px(ax + 1, ay - 1, grn[2])
            c.px(ax - 1, ay, grn[4])
            c.px(ax + 1, ay, grn[1])
            c.px(ax - 1, ay + 1, grn[2])
            c.px(ax, ay + 1, grn[1])
            c.px(ax + 1, ay + 1, grn[0])

    # Ground contact shadow
    c.shadow_under(3, 21, 24, 27, soi[0])
    c.shadow_under(13, 30, 27, 30, soi[0])

    # --- Crate 1: Taller back-left slatted timber orchard crate (x=2..20, y=4..25) ---
    c.rect(2, 5, 20, 25, dkw[1])
    # 3/4 Open top rim frame (y=5..12 -> 8px deep 3/4 top opening)
    c.rect(3, 6, 19, 11, dkw[0])  # dark crate interior
    c.hline(3, 19, 5, ced[5])     # back top rim rail
    c.vline(3, 5, 12, ced[5])     # left top rim rail
    c.vline(19, 5, 12, flw[3])    # right top rim rail

    # Overflowing mound of shiny crimson apples heaped above back crate rim!
    for ax, ay, k in [
        (7, 5, "red"), (11, 4, "red"), (15, 5, "red"),
        (6, 8, "red"), (10, 7, "red"), (14, 8, "green"), (17, 8, "red"),
        (7, 10, "red"), (11, 10, "red"), (15, 10, "red"),
    ]:
        stamp_apple(ax, ay, k)
    c.px(12, 3, grn[4])  # little orchard leaf on top apple
    c.px(13, 3, grn[3])

    # Front rim bar of Crate 1 (y=12..13)
    c.hline(3, 19, 12, ced[6])
    c.hline(3, 19, 13, flw[3])

    # Slatted front elevation of Crate 1 (y=14..24): 3 slats with 1px dark gaps peeking red apples
    for sy in (14, 18, 22):
        c.hline(3, 19, sy, flw[4])
        c.hline(3, 19, sy + 1, flw[3])
        if sy < 22:
            c.hline(3, 19, sy + 2, cha[4])
            # Dark 1px slat gap showing red apple glints inside
            c.hline(4, 18, sy + 3, dkw[0])
            for gx in (7, 11, 15):
                c.px(gx, sy + 3, red[2])
    # Corner vertical cleats & iron nails on Crate 1
    for cx0 in (3, 18):
        c.vline(cx0, 12, 24, ced[4] if cx0 == 3 else flw[3])
        c.vline(cx0 + 1, 12, 24, flw[3] if cx0 == 3 else wod[2])
        for ny in (15, 19, 23):
            c.px(cx0, ny, stl[3])

    # --- Crate 2: Front-right half-bushel crate brimming with green & red apples (x=12..29, y=11..28) ---
    c.rect(12, 12, 29, 28, dkw[1])
    c.rect(13, 13, 28, 18, dkw[0])
    c.hline(13, 28, 12, ced[5])
    c.vline(13, 12, 19, ced[5])
    c.vline(28, 12, 19, flw[3])

    for ax, ay, k in [
        (17, 12, "green"), (21, 11, "green"), (25, 12, "red"),
        (16, 15, "green"), (20, 14, "red"), (24, 15, "green"), (26, 16, "green"),
        (17, 17, "green"), (22, 17, "green"),
    ]:
        stamp_apple(ax, ay, k)
    c.px(22, 10, grn[5])

    # Front rim & 2 horizontal timber slats of Crate 2 (y=19..27)
    c.hline(13, 28, 19, ced[6])
    c.hline(13, 28, 20, flw[4])
    c.hline(13, 28, 21, flw[3])
    c.hline(14, 27, 22, dkw[0])
    for gx in (17, 21, 25):
        c.px(gx, 22, grn[2])
    c.hline(13, 28, 23, flw[4])
    c.hline(13, 28, 24, flw[3])
    c.hline(14, 27, 25, dkw[0])
    c.hline(13, 28, 26, flw[3])
    c.hline(13, 28, 27, wod[2])
    for cx0 in (13, 27):
        c.vline(cx0, 19, 27, ced[4] if cx0 == 13 else flw[3])
        c.px(cx0, 20, stl[3])
        c.px(cx0, 26, stl[2])

    # Loose shiny red apple resting on ground at front-left corner (x=8..10, y=26..28)
    c.shadow_under(8, 11, 28, 29, soi[0])
    stamp_apple(9, 27, "red")

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-orc-crate-p (2x2 = 32x32, Class A)
# Woven willow harvest baskets brimming with blush peaches and purple grapes.
# ---------------------------------------------------------------------------
def make_orc_crate_p() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    strw = R["straw"]
    cha = R["cha"]
    wod = R["wood"]
    dkw = R["darkwood"]
    pnk = R["pink"]
    aka = R["aka"]
    cre = R["cream"]
    grn = R["green"]
    rft = R["rooftile"]
    nav = R["navy"]
    soi = R["soil"]

    def draw_peach(px_x: int, px_y: int) -> None:
        # Plump 4x3 blush-pink & golden peach with vertical cleft & soft fuzz glint
        c.rect(px_x - 1, px_y - 1, px_x + 2, px_y + 1, pnk[3])
        c.px(px_x - 1, px_y - 1, cre[6])   # velvety highlight
        c.px(px_x, px_y - 1, pnk[5])
        c.px(px_x + 1, px_y - 1, aka[6])   # golden-peach blush shoulder
        c.px(px_x + 2, px_y - 1, pnk[2])
        c.px(px_x - 1, px_y, pnk[4])
        c.px(px_x, px_y, pnk[2])           # characteristic vertical peach cleft crease
        c.px(px_x + 1, px_y, aka[5])
        c.px(px_x + 2, px_y, pnk[1])
        c.px(px_x - 1, px_y + 1, pnk[2])
        c.px(px_x, px_y + 1, pnk[1])
        c.px(px_x + 1, px_y + 1, pnk[1])
        c.px(px_x + 2, px_y + 1, pnk[0])

    def draw_wicker_body(cx: int, y_rim: int, y_bot: int, top_hw: int, bot_hw: int) -> None:
        # Tapered cylindrical woven willow basket front elevation
        for y in range(y_rim + 2, y_bot + 1):
            t = (y - (y_rim + 2)) / max(1, y_bot - (y_rim + 2))
            hw = int(round(top_hw * (1.0 - t) + bot_hw * t))
            x0, x1 = cx - hw, cx + hw
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = wod[2]
                elif x == x1 or y == y_bot:
                    col = dkw[1]
                elif y == y_bot - 1:
                    col = cha[3] if x < cx else wod[2]
                else:
                    # Alternating rib & horizontal willow weave pattern
                    weave = ((x * 2 + y) % 3) == 0
                    rel = (x - x0) / max(1, x1 - x0)
                    if rel < 0.35:
                        col = strw[5] if weave else cha[6]
                    elif rel < 0.70:
                        col = strw[3] if weave else cha[4]
                    else:
                        col = cha[3] if weave else wod[2]
                c.px(x, y, col)

    # Soft ground shadows under both round baskets
    c.shadow_ellipse(11, 25, 8.5, 2.8, soi[0])
    c.shadow_ellipse(21, 28, 8.5, 2.6, soi[0])

    # --- Basket 1: Tall round willow bushel basket of blush peaches (center x=10, y=5..25) ---
    # Back rim arc (y=6..11)
    c.ellipse(10, 10, 8.2, 4.2, dkw[1])
    c.ellipse(10, 10, 7.2, 3.3, cha[2])
    # Mound of blush-pink peaches + fresh green leaves overflowing top
    for px_x, px_y in [(7, 7), (12, 6), (9, 8), (6, 10), (13, 9), (10, 10)]:
        draw_peach(px_x, px_y)
    c.px(10, 5, grn[4])
    c.px(11, 5, grn[5])
    c.px(5, 8, grn[3])
    c.px(15, 7, grn[2])

    # Woven willow body & front braided rim of Basket 1
    draw_wicker_body(cx=10, y_rim=11, y_bot=25, top_hw=7, bot_hw=5)
    for bx in range(3, 18):
        ry = 12 if 5 <= bx <= 15 else 11
        c.px(bx, ry, strw[5] if bx % 2 == 0 else cha[5])
        c.px(bx, ry + 1, cha[3] if bx < 12 else wod[2])
    # Little braided side rope handles on Basket 1
    c.vline(2, 11, 13, cha[5])
    c.px(2, 14, wod[2])
    c.vline(18, 11, 13, cha[3])

    # --- Basket 2: Wide oval willow harvest basket brimming with purple grapes & peaches (center x=21, y=13..28) ---
    # Arched willow carry handle over Basket 2 (y=8..15)
    for hx, hy, hc in [
        (15, 14, cha[5]), (15, 11, strw[4]), (16, 9, strw[5]), (18, 8, strw[5]),
        (19, 8, cha[7]), (20, 8, strw[5]), (22, 8, strw[4]), (24, 9, cha[5]),
        (26, 11, cha[4]), (26, 14, wod[2]),
    ]:
        c.px(hx, hy, hc)

    c.ellipse(21, 17, 8.5, 4.2, dkw[1])
    c.ellipse(21, 17, 7.5, 3.2, dkw[0])

    # 2 blush peaches on left of Basket 2 + heavy purple grape clusters spilling over right rim!
    draw_peach(17, 15)
    draw_peach(18, 17)
    c.px(15, 16, grn[4])
    c.px(25, 14, grn[4])
    c.px(26, 14, grn[3])

    draw_wicker_body(cx=21, y_rim=18, y_bot=28, top_hw=8, bot_hw=6)
    for bx in range(13, 30):
        ry = 19 if 15 <= bx <= 27 else 18
        c.px(bx, ry, strw[5] if bx % 2 == 0 else cha[5])
        c.px(bx, ry + 1, cha[4] if bx < 22 else wod[2])

    # Spillover heavy purple grape clusters filling right half & draping over front rim (y=14..24)
    berries = [
        (21, 15), (23, 14), (25, 15), (27, 16),
        (20, 17), (22, 16), (24, 17), (26, 17),
        (22, 18), (24, 19), (26, 19),
        (23, 20), (25, 21), (24, 22),
    ]
    for gx, gy in berries:
        c.rect(gx, gy, gx + 1, gy + 1, rft[2])
        c.px(gx, gy, nav[4] if (gx + gy) % 2 == 0 else rft[4])  # grape bloom specular
        c.px(gx + 1, gy + 1, nav[0] if gy >= 19 else rft[0])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-orc-press (2x2 = 32x32, Class A)
# Traditional wooden slatted cider press with iron screw handle and jug below.
# ---------------------------------------------------------------------------
def make_orc_press() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    flw = R["floorwood"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    yel = R["yellow"]
    cre = R["cream"]
    soi = R["soil"]

    # Ground contact shadow under press legs & cider jug
    c.shadow_under(4, 24, 27, 29, soi[0])
    c.shadow_ellipse(26, 29, 4.2, 1.8, soi[0])

    # 1. Sturdy H-frame timber legs (y=22..29) & uprights (x=3..6 and x=20..23, y=5..28)
    for lx0, shaded in ((3, False), (20, True)):
        c.rect(lx0, 5, lx0 + 3, 28, dkw[1])
        c.vline(lx0 + 1, 6, 27, flw[4] if not shaded else flw[3])
        c.vline(lx0 + 2, 6, 27, flw[3] if not shaded else wod[2])

    # 2. Top 3/4 heavy oak crossbeam (x=2..24, y=5..9)
    c.rect(2, 5, 24, 9, dkw[1])
    c.hline(3, 23, 6, ced[6])     # sunlit 3/4 flat top plane of beam
    c.hline(3, 23, 7, flw[5])     # front top bevel
    c.hline(3, 23, 8, flw[3])     # beam front elevation
    # Iron corner bolt plates on crossbeam
    for bx in (4, 21):
        c.px(bx, 7, stl[5])
        c.px(bx + 1, 8, stl[2])

    # 3. Cast-iron screw T-handle & threaded central spindle (x=13..14, y=1..12)
    # Horizontal iron T-bar turn handle (x=7..19, y=2..3) with turned wood/brass end knobs
    c.hline(8, 18, 2, stl[5])
    c.hline(8, 18, 3, stl[2])
    c.rect(6, 1, 7, 3, cha[6])
    c.px(6, 1, yel[5])
    c.px(7, 3, wod[2])
    c.rect(19, 1, 20, 3, cha[5])
    c.px(19, 1, cha[7])
    c.px(20, 3, dkw[1])
    # Threaded vertical iron screw shaft & crossbeam collar nut
    c.rect(11, 4, 15, 6, kur[2])
    c.hline(12, 14, 5, stl[5])
    for sy in range(1, 13):
        if sy not in (5,):
            c.px(13, sy, stl[5] if sy % 2 == 0 else stl[3])
            c.px(14, sy, kur[1] if sy % 2 == 0 else stl[2])

    # 4. Slatted cylindrical oak press cage/tub (x=7..19, y=10..21)
    # 3/4 Elliptical open tub top showing crushed red/gold apples & wooden press plate
    c.rect(7, 10, 19, 21, dkw[0])
    c.hline(8, 18, 10, flw[4])
    for ax, ac in [(9, red[4]), (10, red[3]), (11, yel[4]), (15, red[3]), (16, cha[6]), (17, red[2])]:
        c.px(ax, 11, ac)
    # Wooden pressing disc under screw inside tub
    c.hline(10, 16, 12, ced[5])

    # Vertical oak slats (2px slats with 1px dark juice gaps between them, y=12..20)
    slats = [(8, cha[6], cha[5]), (11, cha[7], cha[6]), (14, cha[6], cha[4]), (17, cha[4], wod[2])]
    for sx, c_lt, c_rt in slats:
        c.vline(sx, 12, 20, c_lt)
        c.vline(sx + 1, 12, 20, c_rt)
    # Red/amber crushed pomace glinting inside slat gaps
    for gy in (13, 16, 17):
        c.px(10, gy, red[2])
        c.px(13, gy, cha[5])
        c.px(16, gy, red[1])

    # Two wrought-iron barrel hoops binding the slats (y=14 and y=19)
    for hy in (14, 19):
        c.hline(7, 19, hy, kur[1])
        c.hline(8, 15, hy, kur[3])
        c.px(9, hy, stl[5])   # iron rivet glint
        c.px(15, hy, stl[4])

    # 5. Juice catch tray bed & drain spout (x=5..23, y=21..23)
    c.rect(5, 21, 22, 23, dkw[1])
    c.hline(6, 21, 21, ced[5])   # 3/4 flat tray rim catching golden juice
    c.hline(8, 19, 21, cha[6])   # shimmering cider channel
    c.hline(6, 21, 22, flw[3])
    # Extending wooden spout on right (x=21..24, y=21..22) + dripping golden cider stream!
    c.hline(21, 24, 21, ced[5])
    c.hline(21, 24, 22, wod[2])
    c.px(25, 22, yel[5])         # bright golden cider stream pouring into jug
    c.px(25, 23, cha[6])

    # 6. Plump stoneware & amber-glazed cider jug below spout (x=22..29, y=22..29)
    c.rect(24, 22, 26, 23, dkw[1])
    c.px(24, 22, cre[5])         # stoneware mouth lip
    c.px(25, 22, cha[6])         # cider entering mouth
    # Jug loop handle on right (x=28..29, y=23..26)
    c.px(28, 23, cre[4])
    c.vline(29, 24, 25, wod[2])
    c.px(28, 26, wod[2])
    # Plump rounded jug body ( two-tone traditional country cream-top / honey-brown lower glaze )
    c.ellipse(25.5, 26.2, 3.4, 2.8, dkw[1])
    c.rect(23, 24, 27, 25, cre[5])
    c.px(23, 24, cre[6])         # glossy ceramic highlight
    c.px(27, 25, cre[2])
    c.rect(23, 26, 27, 28, cha[5])
    c.px(23, 26, cha[7])
    c.px(24, 26, cha[6])
    c.px(27, 27, wod[2])
    c.hline(24, 26, 28, wod[2])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-orc-fall-dc (2x2 = 32x32, Class C, decal=True)
# Walkable orchard ground decal of fallen red apples and scattered green leaves.
# ---------------------------------------------------------------------------
def make_orc_fall_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    wod = R["wood"]
    wht = R["white"]

    # Flat walkable orchard floor scatter (transparent ground, calm contrast, 2px clear outer border)
    # 1. Tiny fallen orchard twig (x=11..17, y=15..17)
    for tx, ty, tc in [
        (11, 15, wod[4]), (12, 15, wod[3]), (13, 16, wod[3]),
        (14, 16, wod[2]), (15, 17, wod[2]), (16, 17, wod[1]),
        (14, 15, wod[4]), (15, 14, grn[3]),
    ]:
        c.px(tx, ty, tc)

    # 2. Scattered flat green & golden-russet fallen orchard leaves (3x2 / 4x2 flat angles)
    leaves = [
        (5, 6, grn[4], grn[3], grn[1], True),
        (15, 5, mid[5], mid[4], mid[2], False),
        (25, 11, grn[4], grn[2], grn[1], True),
        (6, 18, mid[5], grn[3], mid[2], False),
        (18, 12, cha[6], cha[5], cha[3], True),     # warm turning golden leaf
        (11, 21, grn[4], grn[3], grn[1], True),
        (24, 24, mid[5], mid[3], mid[1], False),
        (8, 26, cha[5], mpl[4], mpl[2], True),      # russet orchard leaf
        (19, 27, grn[4], grn[2], mos[1], False),
    ]
    for lx, ly, c_hi, c_md, c_dk, dir_r in leaves:
        if dir_r:
            c.px(lx, ly, c_hi)
            c.px(lx + 1, ly, c_md)
            c.px(lx + 1, ly + 1, c_md)
            c.px(lx + 2, ly + 1, c_dk)
        else:
            c.px(lx + 1, ly, c_hi)
            c.px(lx + 2, ly, c_md)
            c.px(lx, ly + 1, c_md)
            c.px(lx + 1, ly + 1, c_dk)

    # 3. Four fallen orchard apples resting gently on ground with 1px soft contact shadow
    # Fallen red apple 1 (top-left quadrant: x=8..10, y=9..11)
    c.hline(8, 11, 12, mos[0])
    c.rect(8, 9, 10, 11, red[3])
    c.px(8, 9, wht[6])
    c.px(9, 9, red[4])
    c.px(9, 8, wod[2])  # tiny stem
    c.px(10, 10, mpl[2])
    c.px(9, 11, mpl[2])
    c.px(10, 11, red[1])

    # Fallen smaller red apple 2 (upper-right: x=22..24, y=7..8)
    c.hline(22, 24, 9, mos[0])
    c.rect(22, 7, 24, 8, red[3])
    c.px(22, 7, red[5])
    c.px(24, 8, mpl[2])

    # Fallen plump red apple 3 (lower-right quadrant: x=20..22, y=18..20)
    c.hline(20, 23, 21, mos[0])
    c.rect(20, 18, 22, 20, red[3])
    c.px(20, 18, wht[6])
    c.px(21, 18, red[4])
    c.px(22, 18, grn[4])  # attached green leaf
    c.px(23, 18, grn[3])
    c.px(22, 19, mpl[2])
    c.px(21, 20, mpl[2])
    c.px(22, 20, red[1])

    # Fallen golden-blush apple 4 (lower-center: x=13..15, y=23..25)
    c.hline(13, 16, 26, mos[0])
    c.rect(13, 23, 15, 25, cha[6])
    c.px(13, 23, yel[5])
    c.px(15, 23, red[4])  # rosy sun-blush cheek
    c.px(15, 24, red[3])
    c.px(14, 25, cha[4])
    c.px(15, 25, cha[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-orc-orange", 3, 4, "Class B", make_orc_orange),
    ("fm-w01-orc-cherry", 3, 4, "Class B", make_orc_cherry),
    ("fm-w01-orc-pear", 3, 4, "Class B", make_orc_pear),
    ("fm-w01-orc-fig", 3, 4, "Class B", make_orc_fig),
    ("fm-w01-orc-vine-r", 4, 2, "Class B", make_orc_vine_r),
    ("fm-w01-orc-ladder", 2, 3, "Class A", make_orc_ladder),
    ("fm-w01-orc-crate-a", 2, 2, "Class A", make_orc_crate_a),
    ("fm-w01-orc-crate-p", 2, 2, "Class A", make_orc_crate_p),
    ("fm-w01-orc-press", 2, 2, "Class A", make_orc_press),
    ("fm-w01-orc-fall-dc", 2, 2, "Class C (decal)", make_orc_fall_dc),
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
    cell_w, cell_h = 316, 344
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "FM01 Farm Valley - Batch fm01_b03 Orchard Fruit Trees, Vineyard & Harvest Props (4x QA + 1x | farm-valley.json)",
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
        stage_y = y0 + 12 + (264 - sp4.height) // 2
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

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
