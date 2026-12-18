#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b09.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b09
Title: 표국·마방·호송 마차·금고창고 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Wuxia Escort-Agency (표국) Motif Helpers
# ---------------------------------------------------------------------------
def draw_spoked_wheel(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    n_spokes: int = 8,
    angle_offset: float = 0.0,
    solid_back: RGBA | None = None,
) -> None:
    """Draw a crisp 3/4 iron-rimmed spoked wooden wagon wheel."""
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    dwd = R["darkwood"]
    org = R["orange"]

    if solid_back is not None:
        c.ellipse(cx, cy, rx - 1.2, ry - 1.2, solid_back)

    # Spokes first (so rim and hub cleanly cap spoke ends)
    for i in range(n_spokes):
        ang = angle_offset + (2.0 * math.pi * i) / n_spokes
        sx = int(round(cx + math.cos(ang) * (rx - 1.8)))
        sy = int(round(cy + math.sin(ang) * (ry - 1.8)))
        hx = int(round(cx + math.cos(ang) * 1.4))
        hy = int(round(cy + math.sin(ang) * 1.4))
        light_spoke = (math.cos(ang) + math.sin(ang)) < 0.2
        c.line(hx, hy, sx, sy, cha[5] if light_spoke else cha[3])

    # Outer forged-iron tyre + hardwood felloe ring
    x_min = max(0, int(cx - rx - 1))
    x_max = min(c.w - 1, int(cx + rx + 1))
    y_min = max(0, int(cy - ry - 1))
    y_max = min(c.h - 1, int(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.hypot(nx, ny)
            light = -nx * 0.7 - ny * 0.7
            if 0.88 <= d <= 1.03:
                # Forged iron tyre rim
                if d > 0.96:
                    c.px(x, y, kur[0])
                else:
                    c.px(x, y, stl[5] if light > 0.25 else (stl[3] if light > -0.2 else kur[2]))
            elif 0.70 <= d < 0.88:
                # Wooden felloe ring
                if d < 0.74:
                    c.px(x, y, dwd[1])
                else:
                    c.px(x, y, cha[6] if light > 0.25 else (cha[4] if light > -0.25 else cha[2]))

    # Iron-banded wooden axle hub
    c.ellipse(cx, cy, 2.7, 2.6, kur[0])
    c.ellipse(cx, cy, 1.9, 1.8, stl[3])
    c.px(int(round(cx - 1)), int(round(cy - 1)), stl[5])
    c.px(int(round(cx)), int(round(cy)), org[4])  # brass linchpin cap
    c.px(int(round(cx + 1)), int(round(cy + 1)), kur[2])


def draw_triangular_banner(
    c: Canvas,
    pole_x: int,
    y_top: int,
    y_bot: int,
    width: int,
    field_ramp: list[RGBA],
    gold_border: bool = True,
    emblem: bool = True,
) -> None:
    """Draw a fluttering right-pointing triangular silk escort banner (표기)."""
    org = R["orange"]
    dwd = R["darkwood"]
    red = R["red"]

    h = max(3, y_bot - y_top)
    tip_y = y_top + int(h * 0.44)

    for dx in range(1, width + 1):
        t = dx / float(width)
        # Subtle silk wave flutter
        wave = int(round(math.sin(dx * 0.65) * 0.85))
        top_edge = int(round(y_top + (tip_y - y_top) * t)) + wave
        bot_edge = int(round(y_bot - (y_bot - tip_y) * t)) + wave
        if top_edge > bot_edge:
            continue
        x = pole_x + dx
        for y in range(top_edge, bot_edge + 1):
            is_edge = (y == top_edge) or (y == bot_edge) or (dx == width)
            is_inner_gold = gold_border and (
                (y == top_edge + 1) or (y == bot_edge - 1) or (dx == 1)
            )
            # Serrated flame teeth on top/bottom gold border
            if is_edge:
                if gold_border:
                    tooth = (dx % 3 == 0)
                    c.px(x, y, org[5] if (y == top_edge and tooth) else org[3])
                    if tooth and y == top_edge and y - 1 >= 0:
                        c.px(x, y - 1, org[4])
                else:
                    c.px(x, y, dwd[1])
            elif is_inner_gold:
                c.px(x, y, org[5] if y <= tip_y else org[4])
            else:
                # Silk fold shading
                fold = math.sin(dx * 0.8 + (y - y_top) * 0.25)
                if fold > 0.35:
                    c.px(x, y, field_ramp[4])
                elif fold > -0.25:
                    c.px(x, y, field_ramp[3])
                else:
                    c.px(x, y, field_ramp[2])

    # Central gold-embroidered escort medallion emblem (鏢)
    if emblem and width >= 9 and h >= 9:
        ecx = pole_x + max(4, int(width * 0.36))
        ecy = y_top + int(h * 0.48)
        c.ellipse(ecx, ecy, 2.4, 2.4, org[4])
        c.ellipse(ecx, ecy, 1.5, 1.5, field_ramp[1])
        c.px(ecx - 1, ecy - 1, org[5])
        c.px(ecx, ecy, org[5])
        c.px(ecx, ecy - 1, org[4])
        c.px(ecx, ecy + 1, org[4])
    elif emblem and width >= 6:
        ecx = pole_x + 3
        ecy = y_top + h // 2
        c.px(ecx, ecy, org[5])
        c.px(ecx + 1, ecy, org[4])
        c.px(ecx, ecy - 1, org[4])

    # Crimson silk tassel hanging at banner throat below top finial
    c.px(pole_x - 1, y_top + 1, red[3])
    c.px(pole_x - 1, y_top + 2, red[2])


def draw_sycee(c: Canvas, cx: int, cy: int, gold: bool = False) -> None:
    """Draw a miniature 3/4 boat-shaped East Asian sycee ingot (원보: 은자/금괴, ~5x3px)."""
    if gold:
        org = R["orange"]
        crm = R["cream"]
        c.hline(cx - 2, cx + 2, cy, org[3])
        c.hline(cx - 1, cx + 1, cy + 1, org[2])
        c.px(cx - 2, cy - 1, org[5])  # upturned left boat ear
        c.px(cx + 2, cy - 1, org[4])  # upturned right boat ear
        c.px(cx, cy - 1, crm[6])      # central oval boss glint
        c.px(cx - 1, cy, org[4])
    else:
        wht = R["white"]
        cwh = R["coolwhite"]
        stl = R["steel"]
        c.hline(cx - 2, cx + 2, cy, cwh[3])
        c.hline(cx - 1, cx + 1, cy + 1, stl[3])
        c.px(cx - 2, cy - 1, wht[6])  # upturned left boat ear
        c.px(cx + 2, cy - 1, cwh[4])  # upturned right boat ear
        c.px(cx, cy - 1, wht[6])      # central silver boss
        c.px(cx - 1, cy, wht[5])


# ---------------------------------------------------------------------------
# 1. mu-w01-esc-cart — 64x48px (4x3, Class A)
# 표기 꽂힌 철갑 호송 표차(짐마차) — Sturdy reinforced wooden escort-agency
# cargo wagon flying a triangular silk banner.
# ---------------------------------------------------------------------------
def make_esc_cart() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    org = R["orange"]
    red = R["red"]
    til = R["tile"]

    # Ground contact shadow under wagon chassis, wheel, and front prop-stand
    c.ellipse(35.0, 42.5, 22.0, 3.8, kur[0])
    c.ellipse(11.0, 42.0, 5.5, 2.2, kur[0])
    c.hline(14, 54, 44, kur[1])

    # Far-side rear wheel upper rim peeking behind the back wagon rail (3/4 depth cue)
    draw_spoked_wheel(c, 37.0, 15.0, 7.5, 6.0, n_spokes=8, angle_offset=0.25, solid_back=dwd[1])

    # --- Front-Left Hitch Draft Shafts (끌채, x=2..17) & Folding Prop Leg ---
    # Far draft shaft (higher in 3/4 space: y=25..28)
    c.line(4, 26, 17, 24, dwd[0])
    c.line(4, 27, 17, 25, cha[4])
    c.line(4, 28, 17, 26, dwd[1])
    c.px(3, 27, stl[4])  # iron yoke ring tip

    # Cross-brace bar & parked wooden prop-stand leg (x=10..12, y=28..42)
    c.vline(10, 26, 33, dwd[1])
    c.vline(11, 26, 33, cha[3])
    c.rect(10, 33, 12, 42, dwd[0])
    c.vline(11, 34, 41, cha[4])
    c.hline(9, 13, 42, kur[1])  # iron foot shoe

    # Near draft shaft (lower in 3/4 space: y=32..35)
    c.line(2, 33, 17, 31, dwd[0])
    c.line(2, 34, 17, 32, cha[6])
    c.line(2, 35, 17, 33, cha[3])
    c.line(3, 36, 17, 34, dwd[0])
    # Iron hitch collar & chain ring at front tip
    c.rect(2, 33, 3, 35, kur[1])
    c.px(2, 34, stl[5])
    c.px(3, 36, stl[3])
    c.px(3, 37, stl[4])

    # --- Main Reinforced Escort Wagon Bed (x=15..56, y=12..37) ---
    # Outer dark silhouette box
    c.rect(15, 12, 56, 37, dwd[0])

    # 1) 3/4 Top Plane of Cargo Wagon (x=16..55, y=13..24)
    # Interior recessed floor bed
    c.rect(17, 14, 54, 23, dwd[2])

    # Back wooden side-rail top edge (y=12..14) with iron corner caps
    c.hline(16, 55, 12, dwd[0])
    c.hline(16, 55, 13, cha[5])
    c.hline(17, 54, 14, cha[3])

    # Cargo Item A (left-back, x=18..31, y=13..22): Heavy iron-strapped escort strongbox (표함)
    c.rect(18, 13, 31, 22, kur[0])
    # Strongbox 3/4 top lid (y=14..18)
    c.rect(19, 14, 30, 18, cha[4])
    c.hline(19, 30, 14, cha[6])
    # Iron bands across strongbox lid
    for bx in (19, 24, 29):
        c.vline(bx, 14, 22, stl[3])
        c.px(bx, 14, stl[5])
    # Crossed crimson wax-paper seal strips (봉인 부적) on top of strongbox
    c.line(21, 14, 28, 18, red[3])
    c.line(28, 14, 21, 18, red[4])
    c.px(24, 16, red[2])
    c.px(25, 16, org[4])
    # Strongbox front strip peeking above rail (y=19..22)
    c.rect(19, 19, 30, 22, cha[2])
    c.rect(24, 19, 25, 21, org[4])  # brass padlock

    # Cargo Item B (center-right, x=32..48, y=11..23): Oiled indigo tarpaulin bullion bundle roped tight
    c.rect(32, 12, 48, 22, kur[0])
    c.px(32, 12, None)
    c.px(48, 12, None)
    c.rect(32, 12, 48, 22, til[1])
    c.rect(33, 12, 47, 18, til[3])
    c.hline(34, 45, 12, til[5])
    c.hline(33, 46, 13, til[4])
    c.rect(33, 19, 47, 22, til[2])
    # Criss-cross hemp tie-down ropes over tarpaulin
    c.line(34, 12, 42, 22, ced[5])
    c.line(40, 12, 47, 21, ced[5])
    c.line(45, 12, 35, 22, ced[4])
    c.hline(33, 47, 16, ced[5])

    # Cargo Item C (right end, x=48..54, y=14..22): Small red-lacquered dispatch coffer
    c.rect(48, 14, 54, 22, dwd[0])
    c.rect(49, 15, 53, 18, red[3])
    c.hline(49, 53, 15, red[4])
    c.rect(49, 19, 53, 21, red[1])
    c.px(51, 19, org[4])

    # Left & Right 3/4 side-rail top rims (x=15..17 and x=54..56, y=13..25)
    c.vline(16, 13, 24, cha[6])
    c.vline(17, 14, 24, cha[4])
    c.vline(54, 14, 24, cha[3])
    c.vline(55, 13, 24, cha[4])

    # Near Front Rail Top Ledge (x=15..56, y=23..25) — bright 3/4 plane boundary!
    c.hline(15, 56, 23, dwd[0])
    c.hline(16, 55, 24, cha[6])
    c.hline(16, 55, 25, cha[4])

    # 2) Front Vertical Armored Sideboard Face (x=15..56, y=26..36)
    for y in range(26, 36):
        plank_col = flw[3] if y in (26, 27, 30, 31) else (flw[2] if y not in (29, 33) else dwd[2])
        c.hline(16, 55, y, plank_col)
    # Lower heavy timber chassis sill beam (y=35..37)
    c.hline(15, 56, 35, dwd[1])
    c.hline(16, 55, 36, cha[2])
    c.hline(15, 56, 37, kur[0])

    # Heavy vertical forged-iron armor straps & riveted corner brackets across front face
    strap_xs = (16, 23, 30, 43, 50, 54)
    for sx in strap_xs:
        w_s = 2 if sx in (16, 54) else 1
        c.rect(sx, 23, sx + w_s, 37, kur[1])
        c.vline(sx, 24, 36, stl[4] if sx < 45 else stl[3])
        c.px(sx, 24, stl[6])  # top-corner iron bevel glint
        # Brass/iron rivets
        for ry in (27, 31, 35):
            c.px(sx, ry, org[4] if ry == 27 else stl[5])

    # Forged iron escort-chain tie rings hanging on front panel (x=20, x=47)
    for rx in (20, 47):
        c.px(rx, 30, kur[0])
        c.px(rx, 31, stl[5])
        c.px(rx + 1, 31, stl[3])
        c.px(rx, 32, stl[4])

    # Decorative brass escort plaque mounted on left-front panel (x=25..28, y=28..31)
    c.rect(25, 28, 28, 31, dwd[0])
    c.rect(26, 29, 27, 30, org[4])
    c.px(26, 29, org[5])

    # Rear undercarriage iron brace / tail corner support (x=51..54, y=38..40)
    c.rect(51, 38, 53, 39, ibu[2])

    # --- Large Foreground Spoked Iron-Rimmed Wagon Wheel (cx=36.5, cy=35.5, r=9.5) ---
    draw_spoked_wheel(
        c, 36.5, 35.5, 9.5, 9.5, n_spokes=10, angle_offset=0.12, solid_back=kur[1]
    )

    # --- Tall Escort Standard Pole & Fluttering Triangular Silk Banner (표기, x=19..34 or front-right x=48..62) ---
    # Mounted in heavy iron socket at front-right corner of wagon (pole x=48, rising y=27..2)
    px_pole = 48
    c.rect(px_pole - 1, 22, px_pole + 1, 27, kur[1])  # iron pole socket clamp
    c.px(px_pole, 23, stl[5])
    c.vline(px_pole, 4, 25, dwd[0])
    c.vline(px_pole - 1, 5, 22, cha[5])  # bamboo/hardwood highlight edge
    # Gleaming brass spearhead finial at top of pole (y=1..4)
    c.px(px_pole, 1, org[5])
    c.hline(px_pole - 1, px_pole + 1, 2, org[5])
    c.px(px_pole + 1, 2, org[4])
    c.hline(px_pole - 1, px_pole + 1, 3, red[3])  # red horsehair throat tuft
    c.px(px_pole - 2, 4, red[4])

    # Large gold-bordered crimson triangular silk escort banner flying right (x=49..62, y=3..17)
    draw_triangular_banner(c, px_pole, 3, 17, 14, red, gold_border=True, emblem=True)

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-esc-box — 48x32px (3x2, Class A)
# 봉인 붉은 종이 붙은 철제 표물함 더미 — Stacked iron-banded wooden treasure
# crates sealed with crimson wax paper strips.
# ---------------------------------------------------------------------------
def make_esc_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadow beneath crate cluster
    c.ellipse(24.0, 28.5, 21.5, 2.5, kur[0])
    c.hline(4, 44, 29, kur[1])

    def draw_seal_strip(x0: int, y0: int, x1: int, y1: int) -> None:
        """Draw a crimson-vermilion paper seal talisman strip with dark brush marks & red wax dot."""
        c.line(x0, y0, x1, y1, red[4])
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        c.px(x0, y0, crm[5])  # paper edge glint
        c.px(mx, my, red[2])   # red wax stamp
        if abs(x1 - x0) >= 3:
            c.px((x0 + mx) // 2, (y0 + my) // 2, dwd[1])  # ink brush seal glyph

    # --- Crate 1 (Bottom-Left Large Iron-Banded Oak Escort Trunk: x=2..26, y=10..28) ---
    c.rect(2, 10, 26, 28, kur[0])
    # 3/4 Top Lid Plane (x=3..25, y=11..17)
    c.rect(3, 11, 25, 17, cha[4])
    c.hline(3, 25, 11, cha[6])
    c.hline(4, 24, 14, cha[3])  # plank seam
    c.hline(3, 25, 17, cha[5])  # front lid bevel highlight
    # Lid perimeter & cross iron strapping
    c.frame(3, 11, 25, 17, ibu[3])
    c.hline(4, 24, 11, stl[5])
    for sx in (3, 9, 19, 25):
        c.vline(sx, 11, 17, stl[4] if sx < 20 else ibu[3])
        c.px(sx, 11, stl[6])

    # Front Vertical Face of Crate 1 (x=3..25, y=18..27)
    c.hline(3, 25, 18, dwd[0])  # lid overhang seam
    for y in range(19, 28):
        c.hline(3, 25, y, cha[3] if y in (19, 20, 23, 24) else (cha[2] if y != 22 else dwd[2]))
    # Vertical iron straps + rivets on front face
    for sx in (3, 9, 19, 25):
        c.vline(sx, 19, 27, stl[3] if sx < 20 else ibu[2])
        c.px(sx, 20, stl[5])
        c.px(sx, 25, stl[4])
    # Central iron hasp & gleaming brass padlock (x=13..15, y=18..23)
    c.rect(13, 18, 15, 23, kur[1])
    c.rect(13, 20, 15, 22, org[4])
    c.px(13, 20, org[5])
    # Crossed crimson paper seal strips across lid & front seam!
    draw_seal_strip(11, 12, 17, 16)
    draw_seal_strip(17, 12, 11, 16)
    # Front lid-seam vertical paper seal talismans flanking the lock
    c.vline(7, 16, 22, red[3])
    c.px(7, 17, red[4])
    c.px(7, 19, dwd[1])
    c.px(7, 21, red[2])

    # --- Crate 2 (Bottom-Right Armored Dark-Iron Bullion Coffer: x=25..45, y=13..29) ---
    c.rect(25, 13, 45, 29, kur[0])
    # 3/4 Top Lid Plane (x=26..44, y=14..19)
    c.rect(26, 14, 44, 19, ibu[3])
    c.hline(26, 44, 14, stl[5])
    c.hline(27, 43, 15, ibu[4])
    c.hline(26, 44, 19, stl[4])
    for sx in (26, 31, 39, 44):
        c.vline(sx, 14, 19, stl[4])
        c.px(sx, 14, stl[6])
    # Front Vertical Armored Face (x=26..44, y=20..28)
    c.hline(26, 44, 20, kur[0])
    c.rect(26, 21, 44, 28, ibu[2])
    c.hline(27, 43, 21, ibu[3])
    c.hline(27, 43, 25, kur[1])
    for sx in (26, 31, 39, 44):
        c.vline(sx, 21, 28, stl[3])
        c.px(sx, 22, org[4])  # brass rivets on iron armor
        c.px(sx, 27, org[3])
    # Iron side handle ring on right end (x=45, y=22..24)
    c.px(45, 23, stl[4])
    # Brass lock escutcheon + twin diagonal crimson seal strips over the lid seam!
    c.rect(34, 20, 36, 24, org[4])
    c.px(34, 20, org[5])
    c.px(35, 22, dwd[0])
    # Twin crimson seal paper strips crossing top & front of iron coffer
    c.vline(29, 16, 24, red[4])
    c.px(29, 18, dwd[1])
    c.px(29, 20, red[2])
    c.vline(41, 16, 24, red[3])
    c.px(41, 17, red[4])
    c.px(41, 19, dwd[1])
    c.px(41, 21, red[2])
    draw_seal_strip(32, 15, 38, 18)

    # --- Crate 3 (Top-Stacked Lacquered Mahogany VIP Escort Casket: x=11..32, y=2..15) ---
    # Cast shadow of top casket onto lower crates
    c.hline(12, 33, 15, kur[0])
    c.hline(26, 33, 16, kur[1])

    c.rect(11, 2, 32, 14, dwd[0])
    # 3/4 Top Lid Plane (x=12..31, y=3..8)
    c.rect(12, 3, 31, 8, wod[4])
    c.hline(12, 31, 3, flw[4])
    c.hline(13, 30, 4, wod[5])
    c.hline(12, 31, 8, flw[4])
    # Corner brass/iron mounts on top casket
    for bx in (12, 17, 26, 31):
        c.vline(bx, 3, 8, stl[4])
        c.px(bx, 3, stl[6])
    # Front Vertical Face of Top Casket (x=12..31, y=9..13)
    c.hline(12, 31, 9, dwd[0])
    c.rect(12, 10, 31, 13, wod[2])
    c.hline(13, 30, 10, wod[3])
    for bx in (12, 17, 26, 31):
        c.vline(bx, 10, 13, stl[3])
    # Central brass clasp
    c.rect(21, 9, 22, 12, org[4])
    c.px(21, 9, org[5])
    # Prominent X-crossed crimson wax paper seal across top lid + front seal!
    draw_seal_strip(18, 4, 25, 7)
    draw_seal_strip(25, 4, 18, 7)
    c.vline(15, 7, 12, red[4])
    c.px(15, 9, red[2])
    c.px(15, 10, dwd[1])
    c.vline(28, 7, 12, red[3])
    c.px(28, 8, red[4])
    c.px(28, 10, red[2])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-esc-desk — 48x32px (3x2, Class A)
# 표국 장부·주판·인장 계약 데스크 — Heavy oak bureau desk with wooden abacus,
# ledger book, and jade stamp box.
# ---------------------------------------------------------------------------
def make_esc_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    crm = R["cream"]
    kin = R["kinari"]
    fol = R["foliage"]
    tel = R["teal"]
    stl = R["steel"]

    # Ground contact shadow beneath twin desk pedestals
    c.ellipse(23.5, 28.5, 21.5, 2.4, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- Kneehole Recess & Rear Footrest Stretcher (x=15..32, y=18..27) ---
    c.rect(15, 18, 32, 25, dwd[0])
    c.rect(16, 19, 31, 24, dwd[1])
    # Footrest stretcher bar connecting left & right pedestals
    c.rect(15, 25, 32, 27, dwd[0])
    c.hline(16, 31, 25, cha[4])
    c.hline(16, 31, 26, cha[2])

    # --- Left & Right Heavy Oak Drawer Pedestals (x=4..15 and x=32..43, y=17..29) ---
    for px0, is_left in ((4, True), (32, False)):
        c.rect(px0, 17, px0 + 11, 29, dwd[0])
        # Corner pillar legs
        c.vline(px0 + 1, 18, 28, cha[4] if is_left else cha[3])
        c.vline(px0 + 10, 18, 28, wod[2])
        # Two stacked drawer faces (upper y=18..22, lower y=24..27)
        for dy0, dy1 in ((18, 22), (24, 27)):
            c.rect(px0 + 2, dy0, px0 + 9, dy1, wod[3])
            c.hline(px0 + 2, px0 + 9, dy0, cha[4])
            c.hline(px0 + 2, px0 + 9, dy1, dwd[2])
            # Brass bail pull / lockplate
            cx_d = px0 + 5
            c.hline(cx_d, cx_d + 1, dy0 + 2, org[4])
            c.px(cx_d, dy0 + 1, org[5] if not is_left and dy0 == 18 else dwd[1])
        c.hline(px0 + 2, px0 + 9, 23, dwd[0])  # rail between drawers
        # Brass foot caps at bottom of corner posts
        c.px(px0 + 1, 28, org[3])
        c.px(px0 + 10, 28, org[3])

    # Central Carved Modesty Apron under kneehole (x=16..31, y=17..21)
    c.rect(16, 17, 31, 20, dwd[0])
    c.hline(16, 31, 18, wod[3])
    c.hline(17, 30, 19, cha[3])
    # Brass central cloud-medallion boss on front apron
    c.rect(22, 18, 25, 19, org[4])
    c.px(23, 18, org[5])

    # --- Wide 3/4 Solid Oak Desktop Surface (x=2..45, y=4..17) ---
    c.rect(2, 4, 45, 17, dwd[0])
    c.px(2, 4, None)
    c.px(45, 4, None)

    # Outer mitered hardwood molding frame (y=5..15)
    c.rect(3, 5, 44, 15, cha[4])
    c.hline(3, 44, 5, cha[6])   # top-left bright bevel highlight
    c.vline(3, 5, 15, cha[6])
    c.hline(3, 44, 15, cha[5])  # front lip top highlight
    c.hline(3, 44, 16, cha[3])  # front desktop thickness edge
    # Brass corner brackets on bureau top corners
    for cx_b, cy_b in ((3, 5), (43, 5), (3, 15), (43, 15)):
        c.rect(cx_b, cy_b, cx_b + 1, cy_b, org[4])
        c.px(cx_b, cy_b, org[5])

    # Recessed dark-polished hardwood writing panel (x=5..42, y=6..14)
    c.rect(5, 6, 42, 14, wod[2])
    c.hline(5, 42, 6, dwd[2])
    for gy in (8, 11, 13):
        c.hline(6, 41, gy, wod[3])

    # --- Prop 1 (Left, x=6..12, y=8..13): Wooden Abacus (주판 / 算盤) ---
    c.rect(6, 8, 12, 13, dwd[0])
    c.frame(6, 8, 12, 13, cha[3])
    c.hline(6, 12, 8, cha[5])
    c.hline(7, 11, 10, cha[4])  # horizontal reckoning divider bar
    # Columns of tiny golden-wood abacus beads
    for bx in range(7, 12):
        c.px(bx, 9, org[5] if bx % 2 == 1 else dwd[1])
        c.px(bx, 11, org[4] if bx != 9 else dwd[1])
        c.px(bx, 12, cha[6] if bx % 2 == 0 else org[4])

    # --- Prop 2 (Center, x=15..27, y=6..14): Open Escort Contract Ledger Book (표국 장부) ---
    c.rect(15, 6, 27, 14, nav[1])  # indigo cloth cover border
    # Left & right open cream rice-paper pages
    c.rect(16, 7, 20, 13, crm[5])
    c.rect(22, 7, 26, 13, crm[6])
    c.vline(21, 7, 13, kin[2])  # center binding gutter crease
    c.hline(16, 20, 7, crm[6])
    # Vertical ink columns on ledger pages
    for lx in (17, 19, 23, 25):
        for ly in range(8, 13):
            if (lx + ly) % 2 == 0:
                c.px(lx, ly, kin[1])
    # Bright square vermilion official escort seal stamped on contract page!
    c.rect(17, 11, 18, 12, red[3])
    c.px(17, 11, red[4])
    c.px(23, 11, red[3])

    # --- Prop 3 (Right-Center, x=29..35, y=6..12): Jade Stamp Box & Official Jade Seal (옥인장·인주함) ---
    # Open vermilion cinnabar inkpad box (x=29..32, y=8..12)
    c.rect(29, 8, 32, 12, dwd[0])
    c.rect(30, 9, 31, 11, red[3])
    c.px(30, 9, red[4])
    # Carved celadon-jade official seal block standing beside box (x=33..35, y=6..11)
    c.rect(33, 7, 35, 11, fol[1])
    c.rect(33, 8, 35, 10, tel[3])
    c.hline(33, 35, 7, tel[5])  # top-left jade bevel highlight
    c.px(34, 6, tel[5])         # carved jade lion/knob finial
    c.px(34, 7, fol[5])
    c.hline(33, 35, 11, red[3])  # red cinnabar ink trace at base of jade seal!

    # --- Prop 4 (Far Right, x=37..42, y=7..13): Inkstone & Calligraphy Brush (벼루·붓) ---
    c.rect(37, 7, 40, 11, kur[0])
    c.rect(38, 8, 39, 10, kur[2])
    c.px(38, 8, stl[4])   # stone rim highlight
    c.px(39, 9, kur[0])   # wet black-ink pool
    # Bamboo brush resting horizontally below/beside inkstone
    c.hline(37, 41, 13, cha[6])
    c.px(41, 13, crm[6])  # white goat-hair brush tip
    c.px(42, 13, kur[1])  # ink-dipped point

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-esc-flag — 32x48px (2x3, Class A)
# 천하제일 표국 깃발·창 거치대 — Stand displaying multiple gold-embroidered
# triangular escort-agency flags.
# ---------------------------------------------------------------------------
def make_esc_flag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    stn = R["stone"]

    # Ground contact shadow beneath heavy rack base
    c.ellipse(15.5, 44.0, 13.5, 2.8, kur[0])
    c.hline(4, 27, 45, kur[1])

    # --- Heavy 3/4 Carved Wood & Stone-Weighted Flag Stand Base (x=3..28, y=29..45) ---
    # Left & right 3/4 trestle shoe feet extending back-to-front (x=3..7 and x=24..28)
    for fx, is_left in ((3, True), (24, False)):
        c.rect(fx, 37, fx + 4, 45, dwd[0])
        c.px(fx, 37, None)
        c.px(fx + 4, 37, None)
        # 3/4 top face of foot (y=38..41)
        c.rect(fx + 1, 38, fx + 3, 41, cha[5] if is_left else cha[4])
        c.hline(fx + 1, fx + 3, 38, cha[6])
        # Front cut end of foot (y=42..44)
        c.rect(fx + 1, 42, fx + 3, 44, cha[2])
        c.px(fx + 2, 43, org[4])  # brass end stud

    # Stone counterweight plinth & lower socket beam (x=7..24, y=38..43)
    c.rect(7, 38, 24, 43, kur[0])
    c.hline(7, 24, 38, stn[4])  # carved granite socket block top plane
    c.hline(7, 24, 39, stn[3])
    c.rect(7, 40, 24, 42, dwd[2])
    c.hline(7, 24, 40, cha[4])
    c.hline(7, 24, 41, wod[2])

    # Left & right upright rack side-pillars (x=5..7 and x=24..26, y=28..39)
    for px0 in (5, 24):
        c.rect(px0, 28, px0 + 2, 39, dwd[0])
        c.vline(px0 + 1, 29, 38, cha[4])
        c.px(px0 + 1, 28, org[4])  # brass pillar finial

    # Upper collar cross-rail with brass pole guide rings (x=5..26, y=30..33)
    c.rect(5, 30, 26, 33, dwd[0])
    c.hline(6, 25, 31, cha[5])  # 3/4 top edge
    c.hline(6, 25, 32, wod[2])  # front face

    # --- Three Vertical Poles (Left Escort Pennant, Center Grand Flag, Right Spear-Pennant) ---
    pole_xs = (8, 14, 21)
    pole_tops = (8, 3, 10)
    for px_p, y_t in zip(pole_xs, pole_tops):
        c.vline(px_p, y_t, 41, cha[5])
        c.vline(px_p + 1, y_t, 41, dwd[0])
        # Brass guide collars at upper rail (y=30) & base socket (y=38)
        c.rect(px_p, 30, px_p + 1, 31, org[4])
        c.rect(px_p, 38, px_p + 1, 39, org[3])

    # 1) Left Pole (x=8, y=5..41): Indigo-Navy Gold-Embroidered Escort Dispatch Flag
    # Brass spear tip (y=5..8)
    c.px(8, 5, org[5])
    c.hline(8, 9, 6, org[4])
    c.hline(7, 9, 7, red[3])
    # Triangular indigo-navy & gold pennant (x=9..18, y=9..19)
    draw_triangular_banner(c, 9, 9, 19, 9, nav, gold_border=True, emblem=True)

    # 3) Right Pole (x=21, y=6..41): Gleaming Steel Escort Halberd-Spear + Secondary Crimson Pennant
    # Forged steel spearhead (y=6..11)
    c.px(21, 6, stl[6])
    c.hline(21, 22, 7, stl[5])
    c.hline(20, 22, 8, stl[5])
    c.px(22, 8, stl[3])
    c.hline(20, 22, 9, stl[4])
    c.hline(21, 22, 10, org[4])  # brass ferrule
    # Crimson horsehair spear tassel
    c.hline(20, 22, 11, red[3])
    c.px(20, 12, red[4])
    c.px(22, 12, red[2])
    # Secondary gold-trimmed crimson triangular convoy pennant lower on right pole (x=22..30, y=16..26)
    draw_triangular_banner(c, 22, 16, 26, 8, red, gold_border=True, emblem=True)

    # 2) Center Main Tallest Pole (x=14, y=1..41): Drawn LAST so Grand "천하제일" Banner overlaps cleanly in foreground!
    c.vline(14, 3, 29, cha[6])
    c.vline(15, 3, 29, dwd[0])
    # Ornate golden dragon-flame spearhead finial at apex (y=1..4)
    c.px(14, 1, org[5])
    c.hline(14, 15, 2, org[5])
    c.hline(13, 16, 3, org[4])
    c.px(14, 3, org[5])
    c.hline(13, 15, 4, red[3])
    # Grand crimson & gold-embroidered triangular escort flag (x=15..29, y=4..19)
    draw_triangular_banner(c, 15, 4, 19, 14, red, gold_border=True, emblem=True)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-esc-gold — 32x32px (2x2, Class A)
# 은자·금괴·엽전 꾸러미 개방 보물궤 — Open iron-clasped dark chest gleaming
# with silver sycee ingots and strung coins.
# ---------------------------------------------------------------------------
def make_esc_gold() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]

    # Ground contact shadow beneath heavy bullion chest
    c.ellipse(15.5, 28.0, 13.5, 2.5, kur[0])
    c.hline(4, 27, 29, kur[1])

    # --- Open Raised Hinged Chest Lid (Back, x=4..27, y=2..12) ---
    c.rect(4, 2, 27, 12, kur[0])
    c.px(4, 2, None)
    c.px(27, 2, None)
    # Top arched iron-strapped rim of raised lid (y=2..4)
    c.hline(5, 26, 2, kur[0])
    c.hline(5, 26, 3, stl[5])
    c.hline(5, 26, 4, dwd[3])
    # Iron vertical straps over lid top
    for sx in (5, 11, 20, 26):
        c.vline(sx, 3, 11, stl[3] if sx < 22 else ibu[2])
        c.px(sx, 3, stl[6])
    # Recessed crimson-velvet lined underside of open lid (x=6..25, y=5..11)
    c.rect(6, 5, 25, 11, mpl[1])
    c.frame(6, 5, 25, 11, dwd[2])
    c.hline(7, 24, 6, mpl[2])
    c.rect(14, 6, 17, 8, org[3])  # upper brass latch catch inside lid
    c.px(15, 7, org[5])

    # Iron lid-stay chains on left & right (x=7, x=24, y=8..14)
    for cx_ch in (7, 24):
        c.vline(cx_ch, 8, 14, stl[4])
        c.px(cx_ch, 10, stl[5])
        c.px(cx_ch, 12, stl[5])

    # --- Open Chest Rim & Treasure Cavity (x=3..28, y=12..19) ---
    c.rect(3, 12, 28, 19, kur[0])
    # Thick iron-reinforced chest side walls (3/4 top rim)
    c.rect(4, 12, 27, 18, dwd[1])
    c.vline(4, 12, 18, stl[4])
    c.vline(27, 12, 18, ibu[3])

    # Base layer of gleaming gold & silver coins filling cavity floor
    for y in range(12, 18):
        for x in range(6, 26):
            c.px(x, y, org[3] if (x + y) % 2 == 0 else stl[4])

    # Left cluster: Gleaming Boat-Shaped Silver Sycee Ingots (은자 / 銀元寶)
    draw_sycee(c, 9, 13, gold=False)
    draw_sycee(c, 14, 12, gold=False)
    draw_sycee(c, 8, 16, gold=False)
    draw_sycee(c, 13, 15, gold=False)
    # Extra crisp silver sparkle highlights
    c.px(11, 14, wht[6])
    c.px(7, 15, cwh[5])

    # Right-Center cluster: Gleaming Gold Ingots & Rectangular Imperial Gold Bars (금괴)
    # Stacked gold bars
    c.rect(17, 12, 22, 14, org[4])
    c.hline(17, 21, 12, org[5])
    c.px(18, 12, crm[6])
    draw_sycee(c, 23, 13, gold=True)
    draw_sycee(c, 18, 16, gold=True)
    draw_sycee(c, 23, 16, gold=True)

    # Front rim of open chest box (y=18..19)
    c.hline(4, 27, 18, cha[5])
    c.hline(4, 27, 19, kur[0])
    for sx in (4, 10, 21, 27):
        c.px(sx, 18, stl[5])

    # --- Chest Lower Front Vertical Armored Face (x=3..28, y=20..28) ---
    c.rect(3, 20, 28, 28, kur[0])
    for y in range(20, 28):
        c.hline(4, 27, y, dwd[3] if y in (20, 21, 24) else dwd[2])
    # Heavy vertical forged-iron clasps & corner armor plates
    for sx in (4, 5, 10, 21, 26, 27):
        c.vline(sx, 20, 27, stl[3] if sx < 22 else ibu[2])
    c.vline(4, 20, 27, stl[4])
    # Rivets along bottom iron band (y=27)
    c.hline(4, 27, 27, ibu[2])
    for rx in (5, 8, 12, 19, 23, 26):
        c.px(rx, 27, stl[5])

    # Side iron carrying ring handles (x=2, x=29, y=22..24)
    c.vline(2, 22, 24, stl[4])
    c.px(2, 22, stl[5])
    c.vline(29, 22, 24, ibu[3])

    # Central heavy brass & iron lock escutcheon plate (x=13..18, y=19..25)
    c.rect(13, 19, 18, 25, kur[0])
    c.rect(14, 20, 17, 24, org[4])
    c.hline(14, 17, 20, org[5])
    c.vline(15, 21, 23, kur[0])  # keyhole slot
    c.px(16, 21, org[3])

    # Strung Brass Cash Coins tied on Crimson Cord (엽전 꾸러미) draping over front-right lip! (x=20..25, y=17..24)
    c.line(21, 17, 23, 23, red[3])  # crimson binding cord
    coin_centers = ((21, 18), (23, 19), (22, 21), (24, 22))
    for ccx, ccy in coin_centers:
        c.rect(ccx - 1, ccy - 1, ccx + 1, ccy + 1, org[3])
        c.px(ccx - 1, ccy - 1, org[5])
        c.px(ccx, ccy - 1, org[5])
        c.px(ccx, ccy, dwd[0])  # square hole in center of cash coin
    c.px(23, 24, red[3])  # red tassel knot below coin string
    c.px(24, 24, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-esc-stab — 48x32px (3x2, Class A)
# 마방 건초 구유·안장 거치 목재 틀 — Stable tack rack holding leather saddles,
# bridles, and a timber hay manger.
# ---------------------------------------------------------------------------
def make_esc_stab() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    brk = R["brick"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    ear = R["earth"]

    # Ground contact shadows under hay manger (left) & saddle tack rack (right)
    c.ellipse(13.5, 28.5, 12.0, 2.3, kur[0])
    c.ellipse(36.0, 28.5, 10.5, 2.3, kur[0])

    # =========================================================================
    # LEFT HALF (x=2..24, y=10..29): Timber Hay Manger / Fodder Trough (건초 구유)
    # =========================================================================
    # Four sturdy corner timber posts of manger (x=2..4 and x=22..24, y=11..29)
    for px0, is_left in ((2, True), (22, False)):
        c.rect(px0, 11, px0 + 2, 29, dwd[0])
        c.vline(px0 + 1, 12, 28, cha[4] if is_left else cha[3])
        c.px(px0 + 1, 11, cha[6])  # post top end-grain highlight

    # Manger trough main box (x=4..22, y=11..26)
    c.rect(4, 11, 22, 26, dwd[0])
    # 3/4 Top Opening Rim of Trough (y=11..18)
    c.hline(4, 22, 11, cha[5])  # back wooden rim
    c.rect(5, 12, 21, 17, dwd[2])  # dark interior cavity

    # Golden-tan Dry Hay / Fodder Mound piled inside manger (x=5..21, y=9..18)
    for y in range(10, 19):
        for x in range(5, 22):
            dx = (x - 13.0) / 9.0
            dy = (y - 14.5) / 4.8
            if dx * dx + dy * dy <= 1.05:
                h_val = (x * 7 + y * 13) % 7
                if y <= 12 or h_val in (0, 1):
                    col = cha[7] if (x + y) % 2 == 0 else org[5]
                elif h_val in (2, 3, 4):
                    col = aka[6] if x < 16 else cha[5]
                else:
                    col = ear[3]
                c.px(x, y, col)
    # Crisp crisscrossing golden hay stalks & wisps spilling over front rim!
    c.line(7, 12, 12, 10, org[5])
    c.line(11, 13, 17, 10, cha[7])
    c.line(15, 11, 20, 14, aka[7])
    c.line(8, 15, 14, 13, cha[7])
    c.line(13, 16, 19, 14, org[5])
    # Spilling hay wisps draping over front lip (y=18..20)
    for wx in (8, 9, 13, 14, 18):
        c.px(wx, 18, cha[7])
        c.px(wx, 19, org[4] if wx % 2 == 0 else cha[6])
    c.px(13, 20, cha[6])

    # Near Front Rim & Planked Front Vertical Wall of Trough (x=4..22, y=18..26)
    for x in range(4, 23):
        if x not in (8, 13, 14, 18):
            c.px(x, 18, cha[6])
    for y in range(19, 26):
        plank = flw[3] if y in (19, 20, 23) else (flw[2] if y != 22 else dwd[2])
        for x in range(5, 22):
            if not (y <= 20 and x in (8, 13, 14, 18) and c.buf[y, x, 3] == 255 and y == 19 and x == 13):
                c.px(x, y, plank)
    # Re-touch spilling hay wisps cleanly on top of front plank lip
    c.px(8, 19, cha[6])
    c.px(13, 19, org[5])
    c.px(13, 20, cha[5])
    c.px(18, 19, cha[6])

    # Forged iron reinforcing bands on trough corners & center
    for ix in (5, 13, 21):
        c.vline(ix, 19, 25, stl[3])
        c.px(ix, 20, stl[5])
        c.px(ix, 24, stl[4])
    # Lower cross-stretcher tie bar under trough (y=27)
    c.hline(5, 21, 27, dwd[1])

    # =========================================================================
    # RIGHT HALF (x=26..46, y=4..29): Timber Tack Rack with Saddle & Bridles
    # =========================================================================
    # Trestle A-frame legs (left leg pair x=27..29, right leg pair x=42..44, y=8..29)
    for lx, is_left in ((27, True), (42, False)):
        # 3/4 rear leg offset slightly up/inner
        c.rect(lx + 1, 9, lx + 2, 26, dwd[1])
        # Foreground trestle post + shoe foot
        c.rect(lx, 8, lx + 2, 29, dwd[0])
        c.vline(lx + 1, 9, 28, cha[4] if is_left else cha[3])
        c.hline(lx - 1, lx + 3, 28, dwd[0])
        c.hline(lx, lx + 2, 27, cha[4])

    # Lower slatted tack shelf bar (x=29..42, y=24..26) holding grooming brush / horseshoes
    c.rect(29, 24, 42, 26, dwd[0])
    c.hline(29, 42, 24, cha[4])
    c.hline(29, 42, 25, wod[2])
    # Pair of forged iron horseshoes resting on lower shelf (x=31..34, x=37..39, y=23..24)
    c.hline(31, 33, 23, stl[5])
    c.px(31, 24, stl[3])
    c.px(33, 24, stl[4])

    # Upper Horizontal Saddle Ridge Beam (x=26..45, y=8..11)
    c.rect(26, 8, 45, 11, dwd[0])
    c.hline(27, 44, 8, cha[6])
    c.hline(27, 44, 9, cha[4])

    # --- Ornate East Asian Leather Riding Saddle Draped Over Ridge Beam (x=29..40, y=5..21) ---
    # Crimson-and-gold brocade saddle blanket underneath leather flaps (x=29..40, y=10..18)
    c.rect(29, 10, 40, 18, dwd[0])
    c.rect(30, 11, 39, 17, red[2])
    c.hline(30, 39, 17, org[4])  # gold brocade trim along bottom of saddle cloth
    c.vline(30, 11, 17, org[4])
    c.vline(39, 11, 17, org[3])

    # Oiled russet-brown leather saddle seat & side flaps (x=30..39, y=6..16)
    c.rect(31, 7, 38, 16, dwd[0])
    # Saddle seat 3/4 top hollow (y=7..10)
    c.rect(32, 7, 37, 10, brk[4])
    c.hline(32, 36, 7, brk[5])
    # Raised high pommel arch (전교, left x=30..32, y=5..9) & cantle arch (후교, right x=37..39, y=5..9)
    c.rect(30, 5, 32, 9, dwd[0])
    c.vline(31, 6, 8, brk[5])
    c.px(31, 5, org[4])  # brass pommel cap
    c.rect(37, 5, 39, 9, dwd[0])
    c.vline(38, 6, 8, brk[4])
    c.px(38, 5, org[4])  # brass cantle cap

    # Tooled leather side skirt flap hanging down front (x=31..38, y=11..16)
    c.rect(31, 11, 38, 15, brk[3])
    c.hline(32, 37, 11, brk[4])
    c.px(32, 13, org[4])  # brass saddle concho rivet
    c.px(37, 13, org[4])

    # Hanging leather stirrup leather + gleaming steel stirrup iron (등자, x=34..36, y=14..22)
    c.vline(35, 13, 19, dwd[1])
    c.px(35, 15, org[4])  # brass buckle
    # Steel stirrup loop (y=19..22)
    c.hline(34, 36, 19, stl[5])
    c.px(34, 20, stl[5])
    c.px(36, 20, stl[3])
    c.hline(34, 36, 21, stl[4])
    c.hline(34, 36, 22, kur[0])

    # --- Leather Bridle, Reins & Brass Bit Rings Hanging on Right Peg (x=42..46, y=9..21) ---
    c.hline(44, 46, 9, cha[5])  # wooden peg projecting right
    # Coiled leather headstall & reins loop
    c.vline(44, 10, 19, brk[3])
    c.vline(45, 11, 18, dwd[1])
    c.vline(43, 12, 18, brk[4])
    c.hline(44, 45, 19, brk[2])
    # Brass bridle bit ring & cheek buckle glints
    c.px(43, 14, org[5])
    c.px(45, 15, org[4])
    c.rect(43, 19, 44, 20, stl[5])  # steel snaffle bit ring

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-esc-whip — 32x32px (2x2, Class A)
# 마차 수리용 예비 수레바퀴·공구함 — Two spoked iron-rimmed wagon wheels
# leaning against a carpenter's repair chest.
# ---------------------------------------------------------------------------
def make_esc_whip() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    org = R["orange"]
    brk = R["brick"]
    red = R["red"]

    # Ground contact shadow beneath chest & leaning spare wheels
    c.ellipse(16.0, 28.0, 14.0, 2.5, kur[0])
    c.hline(3, 29, 29, kur[1])

    # --- Rear/Upper Spare Wagon Wheel Leaning Behind Chest (cx=15.0, cy=11.5, r=8.5) ---
    draw_spoked_wheel(c, 15.0, 11.5, 8.5, 8.0, n_spokes=8, angle_offset=0.38, solid_back=None)

    # --- Carpenter's Wooden Repair Chest (Left-Foreground, x=2..20, y=14..28) ---
    c.rect(2, 14, 20, 28, dwd[0])
    # 3/4 Top Plane of Repair Chest (x=3..19, y=15..19)
    c.rect(3, 15, 19, 19, flw[3])
    c.hline(3, 19, 15, cha[6])
    c.hline(3, 19, 17, flw[2])  # lid plank seam
    c.hline(3, 19, 19, cha[5])
    # Iron corner cleats on chest lid
    for cx_c in (3, 19):
        c.px(cx_c, 15, stl[5])
        c.px(cx_c, 19, stl[4])

    # Wheelwright mallet / iron wrench & coiled leather driver's whip resting on chest top!
    # Iron wrench/hammer head + handle (x=5..11, y=16..17)
    c.hline(5, 10, 17, cha[6])
    c.rect(4, 16, 6, 17, stl[5])
    c.px(5, 18, stl[3])
    # Coiled russet leather carriage whip handle + red tassel on lid (x=12..17, y=15..18)
    c.frame(12, 16, 16, 18, brk[2])
    c.px(13, 16, brk[4])
    c.px(11, 16, red[3])  # red whip stock binding

    # Front Vertical Plank Face of Repair Chest (x=3..19, y=20..27)
    c.hline(3, 19, 20, dwd[0])
    for y in range(21, 28):
        c.hline(3, 19, y, cha[3] if y in (21, 22, 25) else (cha[2] if y != 24 else dwd[2]))
    # Iron corner straps & center iron latch on repair chest
    c.vline(3, 21, 27, stl[3])
    c.vline(19, 21, 27, ibu[2])
    c.rect(10, 20, 12, 23, stl[4])
    c.px(11, 21, org[4])  # brass pin

    # Cast shadow of foreground wheel onto chest right corner
    c.vline(12, 20, 27, dwd[1])

    # --- Foreground Leaning Spoked Iron-Rimmed Wagon Wheel (cx=20.5, cy=19.0, r=9.0) ---
    draw_spoked_wheel(c, 20.5, 19.0, 9.0, 9.0, n_spokes=8, angle_offset=0.0, solid_back=None)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-esc-map — 48x32px (3x2, Class A)
# 강호 표행 노선도 대형 목재 지도탁자 — Wide wooden table spread with a painted
# silk trade-route map weighted by brass tokens.
# ---------------------------------------------------------------------------
def make_esc_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    aka = R["aka"]
    ear = R["earth"]
    crm = R["cream"]
    org = R["orange"]
    red = R["red"]
    mid = R["midori"]
    gls = R["glass"]
    til = R["tile"]

    # Ground contact shadow beneath four heavy map-table legs
    c.ellipse(23.5, 28.5, 21.5, 2.3, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- Rear Table Legs & Lower Cross-Stretchers (3/4 depth under tabletop) ---
    for rx_l in (7, 38):
        c.rect(rx_l, 22, rx_l + 2, 26, dwd[0])
        c.vline(rx_l + 1, 22, 25, dwd[2])
    # Side & long stretchers connecting legs (y=25..26)
    c.rect(6, 25, 41, 26, dwd[0])
    c.hline(7, 40, 25, cha[3])

    # --- Front Vertical Carved Apron & Heavy Corner Pillar Legs (y=19..29) ---
    # Front carved apron rail (x=5..42, y=19..22)
    c.rect(5, 19, 42, 22, dwd[0])
    c.hline(6, 41, 20, wod[3])
    c.hline(6, 41, 21, wod[2])
    # Brass studs & central brass escort plaque along front apron
    for sx in (11, 17, 30, 36):
        c.px(sx, 20, org[4])
    c.rect(22, 20, 25, 21, org[4])
    c.px(23, 20, org[5])

    # Front-Left (x=4..7) & Front-Right (x=40..43) sturdy square hardwood legs (y=19..29)
    for lx, is_left in ((4, True), (40, False)):
        c.rect(lx, 19, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 20, 28, cha[4] if is_left else cha[3])
        c.vline(lx + 2, 20, 28, wod[2])
        c.hline(lx + 1, lx + 2, 28, org[3])  # brass foot ferrule

    # --- Wide 3/4 Raised-Rim Wooden Map Tabletop (x=2..45, y=3..19) ---
    c.rect(2, 3, 45, 19, dwd[0])
    c.px(2, 3, None)
    c.px(45, 3, None)

    # Mitered hardwood border molding (x=3..44, y=4..18)
    c.rect(3, 4, 44, 17, cha[4])
    c.hline(3, 44, 4, cha[6])   # top-left bright bevel
    c.vline(3, 4, 17, cha[6])
    c.hline(3, 44, 17, cha[5])  # front rim top highlight
    c.hline(3, 44, 18, cha[3])  # front rim vertical thickness
    # Recessed dark tabletop bed around map (x=5..42, y=5..16)
    c.rect(5, 5, 42, 16, dwd[2])

    # --- Unrolled Painted Silk Jianghu Trade-Route Map (강호 표행 노선도, x=7..40, y=5..16) ---
    # Left & right red-sandalwood scroll roller dowels with brass end knobs (x=7..8, x=39..40)
    for sx, is_l in ((7, True), (39, False)):
        c.vline(sx, 5, 16, red[1] if not is_l else red[2])
        c.vline(sx + (1 if is_l else -1), 5, 16, cha[4])
        c.px(sx, 5, org[5])   # top brass scroll knob
        c.px(sx, 16, org[4])  # bottom brass scroll knob

    # Aged warm silk parchment field (x=9..38, y=5..16)
    for y in range(5, 17):
        for x in range(9, 39):
            edge_shade = (y == 5 or y == 16 or x == 9 or x == 38)
            grain = (x * 5 + y * 9) % 7
            if edge_shade:
                col = ear[4]
            elif grain == 0:
                col = crm[5]
            elif grain in (1, 2):
                col = aka[7]
            else:
                col = cha[7]
            c.px(x, y, col)
    # Silk brocade mounting border lines at top/bottom of scroll
    c.hline(9, 38, 5, til[4])
    c.hline(9, 38, 16, til[3])

    # 1) Meandering Azure Jianghu River (장강/황하 물길) flowing across map
    river_pts = [
        (10, 14), (12, 13), (14, 13), (16, 12), (18, 11), (20, 11),
        (22, 12), (24, 13), (26, 13), (28, 12), (30, 10), (32, 9), (35, 8), (37, 7),
    ]
    for i in range(len(river_pts) - 1):
        x0, y0 = river_pts[i]
        x1, y1 = river_pts[i + 1]
        c.line(x0, y0, x1, y1, gls[4])
        c.px(x0, min(15, y0 + 1), gls[5])

    # 2) Blue-Green Ink Mountain Ranges (청록산수 산맥)
    peaks = [(13, 8), (16, 7), (19, 8), (27, 8), (33, 13), (35, 12)]
    for px_m, py_m in peaks:
        c.px(px_m, py_m - 1, mid[2])
        c.hline(px_m - 1, px_m + 1, py_m, mid[4])
        c.px(px_m - 1, py_m, mid[5])
        c.hline(px_m - 2, px_m + 2, py_m + 1, mid[3])

    # 3) Crimson Escort Trade Route & Stronghold Waypoint Flags (붉은 표행 노선·거점)
    route_pts = [(11, 11), (15, 10), (21, 9), (25, 11), (30, 12), (36, 10)]
    for i in range(len(route_pts) - 1):
        rx0, ry0 = route_pts[i]
        rx1, ry1 = route_pts[i + 1]
        # Dotted/dashed crimson route
        steps = max(abs(rx1 - rx0), abs(ry1 - ry0))
        for s in range(0, steps + 1, 2):
            px_r = rx0 + int(round((rx1 - rx0) * s / max(1, steps)))
            py_r = ry0 + int(round((ry1 - ry0) * s / max(1, steps)))
            c.px(px_r, py_r, red[2])

    # Tiny crimson triangular escort waypoint markers at major cities (x=15,y=10 & x=30,y=12)
    for wx, wy in ((15, 10), (25, 11), (30, 12)):
        c.vline(wx, wy - 2, wy, dwd[0])
        c.px(wx + 1, wy - 2, red[3])
        c.px(wx + 2, wy - 2, red[4])
        c.px(wx + 1, wy - 1, red[2])

    # 4) Four Heavy Round Brass Map-Weight Tokens (놋쇠 진지/패) pinning corners + compass token!
    for tx, ty in ((10, 7), (36, 7), (10, 14), (36, 14)):
        c.rect(tx, ty, tx + 1, ty + 1, dwd[1])
        c.px(tx, ty, org[5])
        c.px(tx + 1, ty, org[4])
        c.px(tx, ty + 1, org[3])

    # Brass feng-shui / route compass disk near bottom-center of map (x=21..23, y=13..15)
    c.rect(21, 13, 23, 15, org[3])
    c.px(21, 13, org[5])
    c.px(22, 13, org[5])
    c.px(22, 14, red[2])  # red south-pointing needle!

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-esc-scale — 32x32px (2x2, Class A)
# 은량 무게 재는 놋쇠 대저울·추 — Tall brass beam balance scale on a timber
# counter with graduated weights.
# ---------------------------------------------------------------------------
def make_esc_scale() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    org = R["orange"]
    crm = R["cream"]
    red = R["red"]

    # Ground contact shadow beneath bullion weighing counter
    c.ellipse(15.5, 29.0, 13.5, 2.0, kur[0])
    c.hline(4, 27, 30, kur[1])

    # --- Sturdy Waist-High Timber Weighing Counter Pedestal (x=3..28, y=18..29) ---
    c.rect(3, 18, 28, 29, dwd[0])
    # 3/4 Top Counter Plane (x=4..27, y=19..23)
    c.rect(4, 19, 27, 23, flw[3])
    c.hline(4, 27, 19, cha[6])
    c.vline(4, 19, 23, cha[5])
    c.hline(5, 26, 21, flw[2])
    c.hline(4, 27, 23, cha[5])  # front lip bevel
    # Front Vertical Counter Cabinet Face (x=4..27, y=24..28)
    c.hline(4, 27, 24, dwd[0])
    c.rect(4, 25, 27, 28, wod[2])
    c.hline(5, 26, 25, wod[3])
    # Iron corner straps & small assay drawer pull
    for sx in (4, 27):
        c.vline(sx, 25, 28, stl[3])
        c.px(sx, 25, stl[5])
    c.frame(9, 25, 22, 28, dwd[1])
    c.hline(15, 16, 26, org[4])  # brass drawer pull

    # --- Tall Brass Beam Balance Scale (놋쇠 대저울 / 天平, y=2..21) ---
    # Stepped brass plinth mounted on center-back of counter top (x=12..19, y=19..21)
    c.rect(12, 20, 19, 21, dwd[0])
    c.hline(12, 19, 20, org[4])
    c.hline(13, 18, 19, org[5])

    # Central turned brass column rising from y=4..19 (x=15..16)
    c.vline(15, 4, 19, org[5])
    c.vline(16, 4, 19, org[3])
    c.vline(14, 13, 18, dwd[0])
    c.vline(17, 13, 18, dwd[0])
    # Turned brass collars along pillar
    for ky in (10, 15):
        c.hline(14, 17, ky, org[4])
        c.px(14, ky, org[5])

    # Top pointer arch & finial (x=14..17, y=2..6)
    c.hline(15, 16, 2, org[5])
    c.px(15, 2, crm[6])  # specular brass apex
    c.frame(14, 3, 17, 6, org[4])
    c.px(15, 4, red[3])  # balance equilibrium indicator tip

    # Sculpted Horizontal Brass Balance Beam (x=5..26, y=5..6)
    c.hline(6, 25, 5, org[5])
    c.hline(5, 26, 6, org[3])
    c.px(5, 5, org[5])   # upturned swan-neck beam tips
    c.px(26, 5, org[4])
    c.px(10, 5, crm[6])  # metallic highlight along left beam arm

    # --- Left & Right Suspended Brass Weighing Pans (cx=7.5 and cx=23.5, y=6..17) ---
    # Left Pan (x=4..11, pan at y=15..17) — holding gleaming silver sycee ingot!
    c.line(6, 7, 4, 15, stl[4])
    c.line(6, 7, 8, 15, stl[3])
    c.vline(6, 7, 15, org[3])
    # Silver sycee ingot sitting in left pan (x=5..9, y=13..15)
    draw_sycee(c, 7, 14, gold=False)
    # Dished brass scale pan (x=3..10, y=15..17)
    c.hline(3, 10, 15, org[5])
    c.hline(4, 9, 16, org[4])
    c.hline(5, 8, 17, dwd[0])

    # Right Pan (x=21..28, pan at y=15..17) — holding tall brass master weight!
    c.line(25, 7, 22, 15, stl[4])
    c.line(25, 7, 27, 15, stl[3])
    c.vline(25, 7, 15, org[3])
    # Cylindrical brass counterweight inside right pan (x=24..26, y=12..15)
    c.rect(24, 13, 26, 15, org[3])
    c.vline(24, 13, 14, org[5])
    c.px(25, 12, org[5])  # brass weight knob
    # Dished brass scale pan (x=21..28, y=15..17)
    c.hline(21, 28, 15, org[5])
    c.hline(22, 27, 16, org[4])
    c.hline(23, 26, 17, dwd[0])

    # --- Graduated Set of 3 Brass Assay Weights Lined Along Front Counter Top (y=20..22) ---
    # Weight 1 (large, x=19..21, y=20..22)
    c.rect(19, 21, 21, 22, org[3])
    c.px(19, 21, org[5])
    c.px(20, 20, org[5])
    # Weight 2 (medium, x=23..24, y=21..22)
    c.rect(23, 21, 24, 22, org[4])
    c.px(23, 20, org[5])
    # Weight 3 (small, x=26, y=21..22) + tiny assay silver bead on left (x=7..8, y=21)
    c.px(26, 21, org[5])
    c.px(26, 22, org[3])
    c.px(7, 21, R["white"][6])
    c.px(8, 21, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-esc-trk — 48x32px (3x2, Class C, decal)
# 표국 앞마당 마차 바퀴 자국 돌길(바닥) — Walkable worn courtyard flagstones
# grooved with double wagon wheel ruts.
# ---------------------------------------------------------------------------
def make_esc_trk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    sol = R["soil"]
    ear = R["earth"]
    mos = R["moss"]

    # Class C ground decal: zero height extrusion, zero drop shadow.
    # Staggered worn courtyard granite/bluestone flagstones with ragged organic outer slab edges
    # so the road section blends cleanly over courtyard surfaces, deeply scored by two parallel
    # iron-tyred escort-wagon wheel ruts (centered near y=9.5 and y=21.5).

    # Define irregular organic left/right & top/bottom stone boundary per slab row
    # 4 horizontal courses of flagstones: y=2..8, y=9..15, y=16..22, y=23..29
    row_bounds = [
        (2, 8, 3, 44, [13, 25, 36]),
        (9, 15, 1, 46, [9, 20, 31, 40]),
        (16, 22, 2, 45, [12, 24, 35]),
        (23, 29, 3, 44, [10, 22, 33]),
    ]

    for ry0, ry1, rx0, rx1, joints in row_bounds:
        for y in range(ry0, ry1 + 1):
            # Subtle organic stone edge taper at slab corners
            trim_l = 1 if (y in (ry0, ry1) and ((y * 3) % 2 == 0)) else 0
            trim_r = 1 if (y in (ry0, ry1) and ((y * 5) % 2 == 1)) else 0
            x_start = rx0 + trim_l
            x_end = rx1 - trim_r

            for x in range(x_start, x_end + 1):
                is_perimeter = (
                    y == 2
                    or y == 29
                    or x == x_start
                    or x == x_end
                    or (y == ry0 and (x < 4 or x > 43))
                    or (y == ry1 and (x < 4 or x > 43))
                )
                is_h_joint = (y == ry0) and (ry0 > 2)
                is_v_joint = any(x == jx for jx in joints)

                # Top-left slab bevel right below horizontal joint or right of vertical joint
                is_tl_bevel = ((y == ry0 + 1 and ry0 > 2) or (y == 3)) or any(x == jx + 1 for jx in joints)

                # Deterministic slab tone variation & surface granite speckle
                slab_idx = sum(1 for jx in joints if x > jx) + (ry0 // 7) * 3
                speck = ((x * 11 + y * 17) % 13) == 0
                moss_dot = (is_h_joint or is_v_joint) and ((x * 7 + y * 5) % 19 == 0) and (y < 6 or y > 25)

                if is_perimeter:
                    col = flg[1]
                elif moss_dot:
                    col = mos[2]
                elif is_h_joint or is_v_joint:
                    col = flg[1] if (x + y) % 3 != 0 else stn[1]
                elif is_tl_bevel and not speck:
                    col = stn[5] if slab_idx % 2 == 0 else flg[5]
                else:
                    base = flg[4] if slab_idx % 3 == 0 else (stn[4] if slab_idx % 3 == 1 else flg[3])
                    col = flg[3] if (speck and base == flg[4]) else (stn[3] if speck else base)

                c.px(x, y, col)

    # Subtle weathered diagonal hairline cracks on two heavily stressed flagstones
    c.line(15, 5, 18, 8, flg[1])
    c.line(27, 17, 29, 20, flg[1])

    # --- Carve Double Parallel Wagon Wheel Ruts (마차 바퀴 자국 두 줄) ---
    # Slight gentle S-drift (+0.6px) across 48px so tracks feel alive and hand-worn
    for x in range(1, 47):
        drift = math.sin(x * 0.11) * 0.65
        for rut_cy in (10.2 + drift, 21.2 + drift):
            cy_i = int(round(rut_cy))
            # Only carve inside existing opaque flagstone pixels
            # y_trough - 2: upper shadow rim of worn stone channel
            if c.get_alpha(x, cy_i - 2) == 255:
                c.px(x, cy_i - 2, flg[2])
            # y_trough - 1: recessed crushed grit & dark stone wall (shaded from top-left light)
            if c.get_alpha(x, cy_i - 1) == 255:
                c.px(x, cy_i - 1, flg[1] if x % 4 != 0 else sol[2])
            # y_trough: deepest iron-wheel groove (compacted dark earth & worn granite trough)
            if c.get_alpha(x, cy_i) == 255:
                c.px(x, cy_i, sol[1] if (x % 3 != 0) else stn[1])
            # y_trough + 1: lower inner slope catching top-left directional light + compacted dust
            if c.get_alpha(x, cy_i + 1) == 255:
                c.px(x, cy_i + 1, ear[3] if (x % 5 == 0) else pav[3])
            # y_trough + 2: polished granite lower lip catching bright top-left highlight!
            if c.get_alpha(x, cy_i + 2) == 255 and (2 < x < 45):
                c.px(x, cy_i + 2, stn[5] if x % 6 != 0 else flg[4])

    # Subtle horse-hoof scuff indentations & scattered dust grit along center track (y=14..18)
    hoof_marks = [(8, 15), (16, 17), (23, 15), (31, 17), (39, 15)]
    for hx, hy in hoof_marks:
        if c.get_alpha(hx, hy) == 255:
            c.px(hx, hy, ear[2])
            c.px(hx + 1, hy, flg[2])
            c.px(hx, hy + 1, flg[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-esc-cart", 4, 3, "Class A", make_esc_cart),
    ("mu-w01-esc-box", 3, 2, "Class A", make_esc_box),
    ("mu-w01-esc-desk", 3, 2, "Class A", make_esc_desk),
    ("mu-w01-esc-flag", 2, 3, "Class A", make_esc_flag),
    ("mu-w01-esc-gold", 2, 2, "Class A", make_esc_gold),
    ("mu-w01-esc-stab", 3, 2, "Class A", make_esc_stab),
    ("mu-w01-esc-whip", 2, 2, "Class A", make_esc_whip),
    ("mu-w01-esc-map", 3, 2, "Class A", make_esc_map),
    ("mu-w01-esc-scale", 2, 2, "Class A", make_esc_scale),
    ("mu-w01-esc-trk", 3, 2, "Class C (decal)", make_esc_trk),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b09 Escort Agency, Stable & Vault (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
