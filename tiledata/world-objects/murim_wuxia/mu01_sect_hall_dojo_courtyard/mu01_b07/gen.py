#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b07.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b07
Title: 사파·마교 대전·혈옥 제단·해골 화로 (10)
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_non_black(self, outline_col: RGBA) -> None:
        """Ensure opaque silhouette pixels exposed to alpha=0 have crisp dark non-black borders where needed."""
        snap = self.buf.copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x, 3] == 0:
                    continue
                # keep intentional bright flame/mist edge pixels if caller skips this helper
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or snap[ny, nx, 3] == 0:
                        self.buf[y, x] = outline_col
                        break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w01-dmn-thrn — 64x48px (4x3, Class A)
# 마교 교주 흑철·붉은 비단 옥좌 — Menacing jagged black-iron throne
# draped in deep crimson silk on a dark stone dais.
# ---------------------------------------------------------------------------
def make_dmn_thrn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadow under wide hexagonal basalt dais
    c.ellipse(31.5, 44.5, 29.5, 3.0, kur[0])
    c.hline(5, 58, 46, kur[0])

    # --- Tier 1 Lower Dark Obsidian/Basalt Dais (x=3..60, y=35..46) ---
    # 3/4 angled top plane of lower dais
    c.polygon([(8, 35), (55, 35), (60, 41), (3, 41)], kur[0])
    c.polygon([(9, 36), (54, 36), (59, 40), (4, 40)], ibu[2])
    # Top-left directional bevel highlight & ashlar joints
    c.hline(9, 54, 36, ibu[3])
    c.line(8, 36, 4, 40, ibu[4])
    c.hline(4, 59, 40, ibu[4])  # front lip bevel
    for jx in (14, 22, 41, 49):
        c.vline(jx, 36, 40, kur[1])

    # Lower dais front vertical riser (y=41..45)
    c.rect(3, 41, 60, 45, kur[0])
    c.rect(4, 41, 59, 44, kur[1])
    c.hline(4, 21, 41, ibu[2])
    c.hline(42, 59, 41, ibu[1])
    # Carved demonic fang & blood-rune panels on lower riser
    for rx0 in (7, 14, 45, 52):
        c.rect(rx0, 42, rx0 + 4, 44, kur[0])
        c.hline(rx0 + 1, rx0 + 3, 43, mpl[3])
        c.px(rx0 + 2, 42, red[3])

    # --- Tier 2 Upper Dais Step (x=9..54, y=29..38) ---
    c.polygon([(13, 29), (50, 29), (54, 34), (9, 34)], kur[0])
    c.polygon([(14, 30), (49, 30), (53, 33), (10, 33)], ibu[3])
    c.hline(14, 49, 30, ibu[4])
    c.hline(10, 53, 34, ibu[4])
    # Front riser of upper step (y=35..37)
    c.rect(9, 35, 54, 38, kur[0])
    c.rect(10, 35, 53, 37, kur[2])
    for rx0 in (12, 48):
        c.rect(rx0, 35, rx0 + 3, 37, ibu[2])
        c.px(rx0 + 1, 36, red[3])

    # --- Cascading Blood-Crimson Silk Runner down Dais Steps (x=23..40, y=31..46) ---
    c.rect(23, 33, 40, 46, mpl[0])
    c.rect(24, 33, 39, 45, mpl[2])
    # Step highlights & step riser shadows on carpet folds
    c.hline(24, 39, 34, red[3])   # upper step lip catchlight
    c.rect(24, 35, 39, 37, mpl[1])  # upper riser drop
    c.hline(24, 39, 38, mpl[2])
    c.hline(24, 39, 40, red[3])   # lower step lip catchlight
    c.rect(24, 41, 39, 44, mpl[1])  # lower riser drop
    c.hline(25, 38, 45, cha[5])   # bronze fringed hem
    for tx in range(25, 39, 2):
        c.px(tx, 46, org[4])
    # Gold-bronze flame border strips along carpet edges
    for y in range(33, 45):
        col_trim = org[4] if y in (34, 40) else cha[5]
        c.px(25, y, col_trim)
        c.px(38, y, col_trim)
    # Embroidered crimson emblem on lower step tread
    c.hline(29, 34, 39, red[4])
    c.px(31, 38, org[4])
    c.px(32, 38, org[4])

    # --- Jagged Splayed Black-Iron Wing Blades Behind Throne (x=8..55, y=2..28) ---
    # Outer lower iron scythe-blades
    c.polygon([(19, 22), (8, 15), (12, 20), (19, 26)], kur[0])
    c.line(9, 16, 18, 22, stl[5])
    c.line(10, 17, 18, 23, stl[3])

    c.polygon([(44, 22), (55, 15), (51, 20), (44, 26)], kur[0])
    c.line(54, 16, 45, 22, stl[4])
    c.line(53, 17, 45, 23, stl[2])

    # Mid jagged iron war-blades
    c.polygon([(20, 17), (10, 8), (15, 9), (21, 14)], kur[0])
    c.line(11, 9, 19, 15, stl[5])
    c.line(13, 9, 20, 14, stl[3])

    c.polygon([(43, 17), (53, 8), (48, 9), (42, 14)], kur[0])
    c.line(52, 9, 44, 15, stl[4])
    c.line(50, 9, 43, 14, stl[2])

    # Upper tall horned iron halberd-spires flanking crest
    c.polygon([(23, 12), (16, 2), (20, 4), (25, 10)], kur[0])
    c.line(17, 3, 23, 10, stl[6])
    c.line(19, 4, 24, 10, stl[3])

    c.polygon([(40, 12), (47, 2), (43, 4), (38, 10)], kur[0])
    c.line(46, 3, 40, 10, stl[4])
    c.line(44, 4, 39, 10, stl[2])

    # --- Main Black-Iron Throne Backrest Frame (x=18..45, y=1..28) ---
    c.polygon([(24, 5), (31, 1), (32, 1), (39, 5), (44, 11), (44, 28), (19, 28), (19, 11)], kur[0])
    c.polygon([(25, 6), (31, 2), (32, 2), (38, 6), (43, 11), (43, 27), (20, 27), (20, 11)], stl[1])
    # Top-left forged steel bevels on outer frame
    c.line(20, 11, 25, 6, stl[5])
    c.line(25, 6, 31, 2, stl[6])
    c.line(32, 2, 38, 6, stl[4])
    c.line(38, 6, 43, 11, stl[3])
    c.vline(20, 11, 26, stl[4])
    c.vline(21, 11, 26, stl[2])
    c.vline(43, 11, 26, kur[2])

    # Central Demon-Skull & Blood-Jade Crest at Crown of Throne (x=28..35, y=4..11)
    c.rect(29, 5, 34, 10, kur[0])
    c.rect(30, 5, 33, 8, crm[3])  # pale bone demon skull emblem
    c.hline(30, 32, 5, crm[5])
    c.px(30, 7, red[4])  # glowing demon eye left
    c.px(33, 7, red[4])  # glowing demon eye right
    c.px(30, 9, crm[4])  # fangs
    c.px(32, 9, crm[4])
    # Huge faceted blood-jade cabochon right above skull
    c.rect(30, 2, 33, 4, red[2])
    c.px(31, 3, red[4])
    c.px(32, 3, red[3])
    c.px(31, 2, pnk[5])

    # --- Deep Crimson Silk Upholstered Backrest & Draped Shoulder Capes (x=22..41, y=11..26) ---
    c.rect(22, 11, 41, 26, mpl[0])
    c.rect(23, 12, 40, 25, mpl[2])
    # Tufted diamond crimson silk padding with top-left silk sheen
    for ty in range(13, 25):
        for tx in range(23, 41):
            d = (tx + ty) % 4
            if tx < 31 and d == 0:
                c.px(tx, ty, red[3])
            elif d == 2:
                c.px(tx, ty, mpl[1])
            elif tx < 27 and ty < 18:
                c.px(tx, ty, red[2])
    # Golden-bronze tufted studs & inner flame trim
    c.frame(23, 12, 40, 25, cha[4])
    c.hline(23, 39, 12, org[4])
    c.vline(23, 12, 24, org[4])
    for sy in (15, 19, 23):
        for sx in (27, 31, 36):
            c.px(sx, sy, org[4])
            c.px(sx + 1, sy + 1, mpl[0])

    # Draped crimson silk swags hanging over top-left & top-right iron horns
    c.polygon([(17, 12), (22, 11), (21, 19), (16, 17)], mpl[1])
    c.line(17, 12, 21, 12, red[3])
    c.line(17, 13, 20, 17, red[2])
    c.px(16, 18, org[4])

    c.polygon([(41, 11), (46, 12), (47, 17), (42, 19)], mpl[1])
    c.line(42, 12, 46, 12, red[2])
    c.px(47, 18, cha[5])

    # --- 3/4 Seat Cushion & Front Crimson Valance (x=20..43, y=24..35) ---
    # 3/4 Top plane of plush crimson seat cushion (y=24..29)
    c.polygon([(21, 24), (42, 24), (44, 29), (19, 29)], mpl[0])
    c.polygon([(22, 25), (41, 25), (43, 28), (20, 28)], red[2])
    c.hline(22, 38, 25, red[3])
    c.hline(21, 35, 26, red[3])
    c.hline(20, 43, 28, red[4])  # rounded cushion front roll highlight
    # Front draped crimson silk skirt/valance with gold embroidery (y=29..34)
    c.rect(20, 29, 43, 34, mpl[0])
    c.rect(21, 29, 42, 33, mpl[1])
    # Pleated vertical folds
    for fx in range(22, 42, 3):
        c.vline(fx, 29, 32, red[2])
        c.vline(fx + 1, 29, 33, mpl[2])
    c.hline(21, 42, 33, cha[5])
    c.px(31, 31, org[4])
    c.px(32, 31, org[4])

    # --- Heavy Black-Iron Claw Armrests (Left x=14..21, Right x=42..49, y=20..35) ---
    for ax0, is_left in ((14, True), (43, False)):
        ax1 = ax0 + 6
        # 3/4 Top rail of iron armrest angling forward (y=20..25)
        c.rect(ax0, 20, ax1, 26, kur[0])
        c.rect(ax0 + 1, 21, ax1 - 1, 24, stl[4] if is_left else stl[3])
        c.hline(ax0 + 1, ax1 - 1, 21, stl[5] if is_left else stl[4])
        # Draped crimson velvet arm-pad on top of iron rail
        c.rect(ax0 + 2, 21, ax1 - 2, 23, red[3] if is_left else red[2])
        # Spiked demon-claw front finial & vertical front iron leg (y=24..35)
        c.rect(ax0, 25, ax1, 35, kur[0])
        c.rect(ax0 + 1, 25, ax1 - 1, 34, stl[2] if is_left else stl[1])
        c.vline(ax0 + 1, 25, 33, stl[4] if is_left else stl[3])
        # Horned iron knuckle & glowing blood-gem in claw
        c.px(ax0 - 1 if is_left else ax1 + 1, 24, kur[0])
        c.px(ax0 if is_left else ax1, 23, stl[5])
        c.rect(ax0 + 2, 26, ax0 + 4, 28, red[2])
        c.px(ax0 + 3, 27, red[4])
        c.px(ax0 + 2, 26, pnk[4])
        # Three iron talons gripping upper dais at y=34..35
        for cx_off in (1, 3, 5):
            c.px(ax0 + cx_off, 34, stl[4])
            c.px(ax0 + cx_off, 35, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-dmn-braz — 32x48px (2x3, Class A)
# 청록 도깨비불 타오르는 대형 철제 화로 — Spiked dark-iron pedestal brazier
# blazing with eerie emerald-cyan spiritual fire.
# ---------------------------------------------------------------------------
def make_dmn_braz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    crm = R["cream"]
    fol = R["foliage"]
    tel = R["teal"]
    grn = R["green"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 12.0, 2.5, kur[0])
    c.hline(6, 25, 46, kur[0])

    # --- Dark Octagonal Basalt Base & Splayed Iron Claw Tripod Legs (y=37..46) ---
    c.ellipse(15.5, 42.0, 10.5, 3.2, kur[0])
    c.ellipse(15.5, 41.2, 9.5, 2.4, ibu[2])
    c.hline(9, 19, 39, ibu[3])
    # Front stone step riser
    c.rect(7, 42, 24, 44, kur[1])
    c.hline(8, 23, 42, ibu[2])

    # Three forged-iron demon-claw feet gripping plinth (left x=4..8, center x=14..17, right x=23..27)
    # Left claw foot
    c.polygon([(9, 36), (4, 41), (4, 44), (8, 44), (11, 39)], kur[0])
    c.line(9, 37, 5, 41, stl[4])
    c.line(10, 38, 6, 43, stl[2])
    c.px(5, 43, stl[5])
    # Right claw foot
    c.polygon([(22, 36), (27, 41), (27, 44), (23, 44), (20, 39)], kur[0])
    c.line(22, 37, 26, 41, stl[3])
    c.line(21, 38, 25, 43, stl[1])
    c.px(26, 43, stl[4])
    # Front-center claw foot
    c.rect(13, 38, 18, 45, kur[0])
    c.rect(14, 39, 17, 44, stl[2])
    c.vline(14, 39, 43, stl[4])
    c.px(14, 44, stl[5])
    c.px(17, 44, stl[3])

    # --- Central Black-Iron Pedestal Column with Bleached Skull Relief (x=10..21, y=28..39) ---
    c.rect(10, 29, 21, 39, kur[0])
    for y in range(30, 39):
        c.px(11, y, stl[3])
        c.px(12, y, stl[4])
        c.px(13, y, stl[2])
        c.px(18, y, stl[1])
        c.px(19, y, kur[2])
        c.px(20, y, stl[1])

    # Sculpted bone skull emblem mounted on front of pedestal shaft (x=13..18, y=31..37)
    c.rect(13, 31, 18, 35, crm[2])
    c.hline(13, 17, 31, crm[5])  # skull cranium highlight (cyan-tinted top)
    c.hline(13, 18, 32, crm[4])
    c.px(14, 31, tel[5])  # eerie cyan reflection from fire above
    # Hollow dark eye sockets with tiny emerald-cyan spark
    c.rect(13, 33, 14, 34, kur[0])
    c.rect(17, 33, 18, 34, kur[0])
    c.px(14, 33, tel[4])
    c.px(17, 33, tel[4])
    # Nasal cavity & skull teeth
    c.px(15, 34, kur[0])
    c.px(16, 34, kur[0])
    c.hline(14, 17, 36, crm[3])
    c.px(15, 36, kur[1])
    c.px(17, 36, kur[1])

    # --- Heavy Spiked Forged-Iron Fire Basin (x=1..30, y=18..30) ---
    # Outward-curving jagged iron horns/spikes on left & right of bowl
    # Upper-left horn
    c.polygon([(5, 22), (1, 17), (2, 21), (5, 25)], kur[0])
    c.line(2, 18, 5, 22, tel[4])  # cyan rim light on upper horn edge!
    c.line(2, 20, 4, 23, stl[3])
    # Lower-left spike
    c.polygon([(6, 26), (2, 26), (4, 28), (7, 28)], kur[0])
    c.hline(3, 6, 27, stl[4])

    # Upper-right horn
    c.polygon([(26, 22), (30, 17), (29, 21), (26, 25)], kur[0])
    c.line(29, 18, 26, 22, tel[3])
    c.line(29, 20, 27, 23, stl[2])
    # Lower-right spike
    c.polygon([(25, 26), (29, 26), (27, 28), (24, 28)], kur[0])
    c.hline(25, 28, 27, stl[2])

    # Main hemispherical/octagonal forged-iron fire bowl (x=4..27, y=20..30)
    c.ellipse(15.5, 24.5, 11.5, 5.5, kur[0])
    for y in range(22, 30):
        half_w = int(math.sqrt(max(0.0, 1.0 - ((y - 24.0) / 5.8) ** 2)) * 10.8)
        x0, x1 = 15 - half_w, 16 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                c.px(x, y, kur[0])
            elif x < x0 + 3:
                c.px(x, y, stl[4])
            elif x < 15:
                c.px(x, y, stl[3])
            elif x < 20:
                c.px(x, y, stl[2])
            else:
                c.px(x, y, stl[1])

    # Forged iron band & rivets + front spiked teeth around basin waist (y=25..26)
    c.hline(5, 26, 25, kur[1])
    for rx in (7, 11, 15, 20, 24):
        c.px(rx, 25, stl[5] if rx < 16 else stl[4])
        c.px(rx, 26, kur[0])
    # Front vertical iron fang spike
    c.polygon([(14, 24), (17, 24), (16, 29), (15, 29)], kur[0])
    c.vline(15, 24, 28, stl[5])
    c.vline(16, 24, 28, tel[3])

    # 3/4 Elliptical Top Rim & Spirit-Ash Ember Bed (cx=15.5, cy=21.0, rx=11.0, ry=3.5)
    c.ellipse(15.5, 21.0, 11.2, 3.6, kur[0])
    c.ellipse(15.5, 21.0, 10.0, 2.8, tel[2])  # cyan-lit inner iron rim
    c.ellipse(15.5, 21.2, 8.8, 2.2, fol[1])   # dark spirit-charcoal bed
    # Glowing emerald-cyan coal embers across basin bed
    for ex, ey, ecol in (
        (9, 21, fol[4]), (11, 22, tel[4]), (13, 21, fol[5]), (15, 22, tel[5]),
        (17, 22, fol[5]), (19, 21, tel[4]), (21, 21, fol[3]), (14, 20, cwh[5]),
    ):
        c.px(ex, ey, ecol)
    # Front iron rim lip catching eerie cyan down-glow
    c.hline(8, 23, 23, tel[3])
    c.hline(11, 20, 24, stl[4])

    # --- Blazing Eerie Emerald-Cyan Spiritual Fire (`청록 도깨비불`, y=1..22) ---
    # Outer dark-emerald ghostly aura silhouette (non-black deep foliage/teal border)
    c.polygon([(7, 21), (5, 16), (7, 11), (10, 13), (11, 7), (15, 2), (18, 6), (20, 10), (23, 8), (26, 14), (24, 21)], fol[1])
    c.ellipse(15.5, 17.5, 8.5, 4.2, fol[2])

    # Mid swirling emerald & spectral teal flame tongues
    c.polygon([(8, 21), (7, 16), (8, 12), (11, 15), (12, 8), (15, 3), (17, 7), (19, 12), (22, 10), (24, 15), (22, 21)], fol[3])
    c.polygon([(9, 21), (8, 17), (9, 14), (12, 16), (13, 9), (15, 5), (17, 9), (18, 14), (22, 12), (22, 17), (21, 21)], tel[3])

    # Bright emerald-cyan inner tongues
    c.polygon([(10, 21), (10, 16), (13, 11), (15, 6), (17, 11), (20, 15), (20, 21)], fol[5])
    c.polygon([(11, 21), (12, 16), (14, 11), (15, 8), (17, 13), (18, 17), (19, 21)], tel[4])

    # Luminous spectral cyan-mint & white-hot spirit core at heart of brazier
    c.polygon([(12, 21), (13, 16), (15, 10), (16, 14), (17, 18), (18, 21)], fol[6])
    c.polygon([(13, 21), (14, 17), (15, 13), (16, 17), (17, 21)], tel[5])
    c.vline(15, 15, 20, gls[6])
    c.vline(14, 18, 21, cwh[5])
    c.px(15, 19, cwh[5])
    c.px(16, 19, gls[6])

    # Secondary left & right dancing flame licks
    c.line(8, 13, 9, 17, fol[5])
    c.px(8, 15, tel[5])
    c.line(22, 11, 21, 16, fol[5])
    c.px(21, 14, tel[5])

    # Floating detached will-o'-wisp embers (`도깨비불 불티`)
    for wx, wy, c_in, c_out in (
        (5, 10, tel[5], fol[2]),
        (9, 5, gls[6], tel[2]),
        (20, 3, tel[5], fol[2]),
        (25, 8, fol[6], fol[2]),
        (15, 1, tel[4], fol[1]),
    ):
        c.px(wx, wy, c_out)
        c.px(wx, wy + 1, c_in)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-dmn-alt — 64x32px (4x2, Class A)
# 혈옥 마공 의식용 검은 석조 제단 — Carved obsidian ritual altar
# inlaid with glowing crimson runes and bronze goblets.
# ---------------------------------------------------------------------------
def make_dmn_alt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(31.5, 29.0, 30.0, 2.2, kur[0])
    c.hline(3, 60, 30, kur[0])

    # --- Grounded Stepped Dark Basalt Plinth (x=2..61, y=22..30) ---
    # 3/4 Top step ledge of plinth
    c.polygon([(6, 22), (57, 22), (61, 26), (2, 26)], kur[0])
    c.polygon([(7, 23), (56, 23), (60, 25), (3, 25)], ibu[2])
    c.hline(3, 60, 25, ibu[3])
    # Plinth vertical front riser (y=26..29)
    c.rect(2, 26, 61, 29, kur[0])
    c.rect(3, 26, 60, 28, kur[1])
    for jx in (11, 20, 43, 52):
        c.vline(jx, 26, 28, kur[0])
        c.px(jx + 1, 26, ibu[2])

    # --- Main Carved Obsidian Altar Body Front Face (x=6..57, y=15..26) ---
    c.rect(6, 15, 57, 26, kur[0])
    c.rect(7, 16, 56, 25, kur[1])

    # Corner Horned Demon-Mask Stone Pilasters (left x=6..13, right x=50..57)
    for px0, is_left in ((6, True), (50, False)):
        c.rect(px0, 15, px0 + 7, 26, kur[0])
        c.rect(px0 + 1, 16, px0 + 6, 25, ibu[2] if is_left else ibu[1])
        c.vline(px0 + 1, 16, 24, ibu[4] if is_left else ibu[3])
        # Carved demon brow & horns
        c.hline(px0 + 1, px0 + 6, 17, ibu[4])
        c.px(px0 + 1, 16, ibu[5])
        c.px(px0 + 6, 16, ibu[4])
        # Glowing crimson gem eyes in stone pilaster mask
        c.px(px0 + 2, 19, red[4])
        c.px(px0 + 5, 19, red[4])
        c.px(px0 + 2, 20, mpl[1])
        c.px(px0 + 5, 20, mpl[1])
        # Carved stone fangs
        c.px(px0 + 2, 22, ibu[4])
        c.px(px0 + 5, 22, ibu[4])
        c.hline(px0 + 2, px0 + 5, 24, kur[0])

    # Recessed obsidian rune panels left (x=15..24) & right (x=39..48) of center runner
    for rx0 in (15, 39):
        c.rect(rx0, 17, rx0 + 9, 24, kur[0])
        c.frame(rx0, 17, rx0 + 9, 24, ibu[1])
        # Glowing crimson demonic runes chiselled into front obsidian face
        c.hline(rx0 + 2, rx0 + 7, 19, red[3])
        c.vline(rx0 + 4, 18, 23, red[4])
        c.px(rx0 + 2, 21, red[4])
        c.px(rx0 + 7, 21, red[3])
        c.hline(rx0 + 3, rx0 + 6, 22, mpl[3])
        c.px(rx0 + 4, 20, pnk[4])

    # --- 3/4 Overhanging Polished Obsidian Altar Top Slab (x=4..59, y=5..16) ---
    c.polygon([(8, 5), (55, 5), (59, 14), (4, 14)], kur[0])
    c.polygon([(9, 6), (54, 6), (58, 13), (5, 13)], asp[1])
    # Subtle obsidian specular sheen & stone block seams
    c.polygon([(9, 6), (30, 6), (26, 13), (5, 13)], kur[2])
    c.hline(9, 54, 6, ibu[4])    # top-back bevel highlight
    c.line(8, 6, 5, 13, ibu[5])  # top-left bevel highlight
    c.hline(5, 58, 13, ibu[4])   # sharp front slab edge catchlight
    # Overhanging front cornice thickness (y=14..16)
    c.rect(4, 14, 59, 16, kur[0])
    c.hline(5, 58, 14, ibu[2])
    c.hline(5, 58, 15, kur[1])
    # Notched crimson blood-drip grooves along cornice molding
    for gx in range(9, 56, 6):
        c.px(gx, 15, red[3])

    # --- Inlaid Glowing Blood-Jade Ritual Array on Top Obsidian Surface (x=17..46, y=7..13) ---
    # Outer elliptical blood-channel ring on 3/4 slab
    for x in range(17, 47):
        for y in range(7, 13):
            dx = (x - 31.5) / 13.5
            dy = (y - 9.8) / 2.7
            r2 = dx * dx + dy * dy
            if 0.72 <= r2 <= 1.05:
                c.px(x, y, red[3] if y <= 9 else red[4])
    # Cross blood-channels feeding central blood-jade core
    c.hline(16, 47, 10, red[3])
    c.hline(20, 43, 9, mpl[3])
    # Central Faceted Blood-Jade (`혈옥`) Core Inlay (cx=31.5, cy=9.8)
    c.ellipse(31.5, 9.8, 5.2, 2.2, mpl[0])
    c.ellipse(31.5, 9.8, 4.2, 1.6, red[3])
    c.hline(29, 33, 9, red[4])
    c.hline(30, 32, 10, red[5])
    c.px(30, 9, pnk[5])  # bright gem specular glint
    c.px(31, 9, pnk[4])

    # --- Draped Torn Crimson Silk Altar Cloth Hanging Down Center Front (x=25..38, y=13..28) ---
    c.polygon([(26, 13), (37, 13), (38, 25), (35, 28), (32, 26), (29, 28), (25, 25)], mpl[0])
    c.polygon([(27, 13), (36, 13), (37, 24), (35, 27), (32, 25), (29, 27), (26, 24)], mpl[2])
    c.hline(27, 36, 13, red[3])  # top fold over slab edge
    c.hline(27, 36, 14, red[4])
    # Vertical silk folds & gold-embroidered blood-cult talisman sigil
    c.vline(28, 15, 25, red[2])
    c.vline(35, 15, 25, mpl[1])
    # Bronze/gold demonic flame emblem on hanging banner
    c.vline(31, 17, 23, org[4])
    c.vline(32, 17, 23, cha[6])
    c.hline(29, 34, 19, org[4])
    c.px(30, 18, red[4])
    c.px(33, 18, red[4])
    c.px(29, 27, org[4])
    c.px(35, 27, org[4])

    # --- Ornate Bronze Ritual Goblets Filled with Blood-Wine (Left x=10..14, Right x=49..53, y=3..12) ---
    for gx0 in (10, 49):
        # Goblet shadow on obsidian slab
        c.hline(gx0, gx0 + 4, 12, kur[0])
        # Flared bronze foot (y=10..11)
        c.hline(gx0 + 1, gx0 + 3, 11, cha[5])
        c.px(gx0, 11, kur[0])
        c.px(gx0 + 4, 11, kur[0])
        # Stem (y=8..10)
        c.vline(gx0 + 1, 8, 10, kur[0])
        c.vline(gx0 + 2, 8, 10, org[4])
        c.vline(gx0 + 3, 8, 10, cha[3])
        # Chalice bowl (y=4..7)
        c.rect(gx0, 4, gx0 + 4, 7, kur[0])
        c.vline(gx0 + 1, 5, 7, org[5])
        c.vline(gx0 + 2, 5, 7, cha[5])
        c.vline(gx0 + 3, 5, 7, cha[3])
        # 3/4 rim & dark crimson blood-wine meniscus at y=4
        c.hline(gx0 + 1, gx0 + 3, 3, cha[6])
        c.hline(gx0 + 1, gx0 + 3, 4, red[4])
        c.px(gx0 + 1, 4, pnk[4])

    # Small pale ritual skull & curved sacrificial blood-dagger on slab top
    # Bleached mini offering skull on back-left (x=17..20, y=5..8)
    c.rect(17, 5, 20, 8, kur[0])
    c.rect(18, 5, 19, 7, crm[4])
    c.px(18, 5, crm[6])
    c.px(18, 7, red[4])
    c.px(19, 7, kur[0])

    # Curved sacrificial dagger (`혈단검`) on front-right slab (x=40..48, y=11..12)
    c.hline(40, 42, 11, cha[5])  # bronze hilt
    c.px(42, 11, org[4])         # guard
    c.hline(43, 47, 11, stl[5])  # curved steel blade
    c.px(48, 10, stl[6])         # upturned wicked tip
    c.hline(44, 47, 12, red[3])  # blood stain along edge

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-dmn-flag — 32x48px (2x3, Class A)
# 검붉은 화염 문양 마교 깃발 기둥 — Tattered crimson-and-black war banner
# flying from a jagged iron halberd mast.
# ---------------------------------------------------------------------------
def make_dmn_flag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    cha = R["cha"]

    # Ground contact shadow centered under heavy mast pedestal + subtle banner overhang
    c.ellipse(11.5, 44.5, 8.5, 2.5, kur[0])
    c.hline(5, 18, 46, kur[0])

    # --- Weighted Obsidian & Spiked Iron Mast Pedestal (x=4..18, y=37..45) ---
    # 3/4 Top plane of octagonal dark-stone drum pedestal
    c.polygon([(7, 37), (15, 37), (18, 40), (4, 40)], kur[0])
    c.polygon([(8, 38), (14, 38), (17, 40), (5, 40)], ibu[3])
    c.hline(8, 14, 38, ibu[4])
    c.hline(5, 17, 40, ibu[4])
    # Front stone face (y=41..44)
    c.rect(4, 41, 18, 45, kur[0])
    c.rect(5, 41, 17, 44, kur[1])
    c.vline(6, 41, 44, ibu[2])
    c.vline(7, 41, 44, ibu[2])
    # Spiked dark-iron bracing straps clamping mast into stone
    c.rect(9, 36, 13, 44, kur[0])
    c.vline(10, 37, 43, stl[4])
    c.vline(11, 37, 43, stl[3])
    c.vline(12, 37, 43, stl[1])
    c.px(3, 43, kur[0])
    c.px(4, 42, stl[4])
    c.px(19, 43, kur[0])
    c.px(18, 42, stl[3])

    # --- Jagged Forged Black-Iron Halberd Mast (x=10..12, y=1..38) ---
    c.rect(10, 8, 12, 37, kur[0])
    c.vline(10, 9, 37, kur[0])
    c.vline(11, 9, 37, stl[4])  # top-left metallic highlight along iron pole
    c.vline(12, 9, 37, kur[2])
    # Riveted iron collar rings along pole
    for ry in (15, 23, 31):
        c.hline(9, 13, ry, kur[0])
        c.px(10, ry, stl[5])
        c.px(11, ry, stl[4])
        c.px(12, ry, stl[2])

    # --- Menacing Halberd Spearhead & Crescent Blade Finial at Top (x=6..16, y=1..10) ---
    # Central spear tip (y=1..8)
    c.polygon([(11, 1), (13, 6), (11, 8), (9, 6)], kur[0])
    c.vline(11, 2, 7, stl[6])
    c.vline(10, 4, 6, stl[5])
    c.vline(12, 4, 6, stl[3])
    # Left wicked crescent halberd axe-blade (x=5..9, y=3..9)
    c.polygon([(9, 5), (5, 3), (6, 6), (5, 9), (9, 8)], kur[0])
    c.line(6, 4, 6, 8, stl[5])
    c.px(7, 6, stl[3])
    # Crimson blood-dyed horsehair tassel below spearhead
    c.polygon([(9, 8), (11, 8), (8, 13), (7, 11)], mpl[1])
    c.line(9, 9, 8, 12, red[3])

    # --- Spiked Iron Banner Crossbar Extending Right (x=8..29, y=9..12) ---
    c.rect(8, 10, 29, 12, kur[0])
    c.hline(9, 28, 10, stl[5])
    c.hline(9, 28, 11, stl[2])
    # Jagged spear-hook finial on right end of crossbar
    c.polygon([(27, 9), (30, 10), (30, 11), (27, 13)], kur[0])
    c.px(28, 10, stl[6])
    c.px(29, 10, stl[5])
    # Forged iron suspension rings along crossbar
    for rx in (14, 18, 22, 26):
        c.px(rx, 11, cha[5])
        c.px(rx, 12, kur[0])

    # --- Tattered Crimson-and-Black Demonic Flame War Banner (x=13..29, y=12..41) ---
    # Billowing cloth body with wind-rippled right edge & 3 jagged battle-torn tails
    for y in range(12, 34):
        wave = int(round(math.sin((y - 12) * 0.35) * 1.0))
        x_left = 13
        x_right = 27 + wave
        for x in range(x_left, x_right + 1):
            # Outer non-black charred border
            if x == x_left or x == x_right or y == 12:
                c.px(x, y, kur[0])
            # Charred obsidian-black war border frame (2px wide)
            elif x <= x_left + 2 or x >= x_right - 2 or y <= 14:
                c.px(x, y, asp[1] if (x + y) % 3 != 0 else asp[2])
            else:
                # Deep crimson silk field with diagonal wind-ripple fold shading
                fold = (x - 14) + (y - 13) // 2
                if fold % 6 in (0, 1):
                    c.px(x, y, red[2])
                elif fold % 6 in (2, 3):
                    c.px(x, y, mpl[2])
                else:
                    c.px(x, y, mpl[1])

    # Jagged Tattered Streamer Tails at Bottom (y=33..41)
    # Left tail (x=13..17, y=33..40)
    c.polygon([(13, 33), (18, 33), (16, 40), (14, 38)], kur[0])
    c.polygon([(14, 33), (17, 33), (15, 38)], mpl[1])
    c.vline(15, 33, 37, red[2])
    # Center longest tail (x=18..23, y=33..41)
    c.polygon([(18, 33), (23, 33), (21, 41), (19, 39)], kur[0])
    c.polygon([(19, 33), (22, 33), (20, 39)], mpl[2])
    c.vline(20, 33, 38, red[3])
    # Right torn tail (x=23..28, y=33..39)
    c.polygon([(23, 33), (28, 33), (27, 39), (25, 36)], kur[0])
    c.polygon([(24, 33), (27, 33), (26, 37)], asp[1])
    c.px(25, 34, mpl[2])

    # Battle-tattered notches on right edge
    c.px(28, 21, None)
    c.px(27, 21, kur[0])
    c.px(27, 28, None)
    c.px(26, 28, kur[0])

    # --- Emblazoned Blazing Demon-Cult Flame & Crescent Sigil on Banner (x=16..25, y=16..30) ---
    # Golden-crimson crescent cradle at y=25..29
    for x in range(17, 25):
        c.px(x, 28, org[4])
        c.px(x, 29, red[4])
    c.px(16, 26, org[4])
    c.px(16, 27, org[4])
    c.px(25, 26, org[4])
    c.px(25, 27, org[4])

    # Three-pronged blazing sacred demon flame rising inside crescent (y=17..27)
    c.polygon([(18, 27), (17, 22), (19, 24), (20, 17), (22, 22), (24, 20), (23, 27)], red[4])
    c.polygon([(19, 26), (20, 19), (22, 24), (22, 26)], org[4])
    c.vline(20, 21, 26, org[5])
    c.px(20, 23, pnk[5])
    c.px(21, 25, org[5])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-dmn-cage — 32x48px (2x3, Class A)
# 지하 감옥 쇠사슬 매달린 철창 감방 — Heavy riveted iron dungeon hanging cage
# with rusted lock and chain.
# ---------------------------------------------------------------------------
def make_dmn_cage() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    stw = R["straw"]

    # Ground contact shadow directly beneath suspended cage (hovering 3px above floor)
    c.ellipse(15.5, 45.0, 10.5, 2.0, kur[0])
    c.hline(8, 23, 46, kur[1])

    # --- Overhead Heavy Forged-Iron Ceiling Chain & Spreader Hook (y=0..13) ---
    # Heavy vertical chain links descending from y=0..8
    for ly in (0, 3, 6):
        c.rect(14, ly, 17, ly + 2, kur[0])
        c.px(15, ly, stl[5])
        c.px(15, ly + 1, cha[4])  # rusted iron patina
        c.px(16, ly + 1, stl[3])
    # Heavy iron swivel ring at y=8..10
    c.frame(13, 8, 18, 10, kur[0])
    c.hline(14, 17, 8, stl[5])
    c.px(14, 9, cha[5])
    c.px(17, 9, stl[3])

    # Four diagonal iron suspension chains from swivel ring to cage crown (y=10..14)
    c.line(13, 10, 7, 14, kur[0])
    c.line(13, 9, 8, 13, stl[4])
    c.line(18, 10, 24, 14, kur[0])
    c.line(18, 9, 23, 13, stl[3])
    c.vline(15, 10, 13, stl[4])
    c.vline(16, 10, 13, kur[0])

    # --- 3/4 Back Interior of Iron Cage (drawn first for true 3D depth!) ---
    # Top back hoop arc (y=12..15)
    c.ellipse(15.5, 14.5, 10.5, 2.8, kur[0])
    c.ellipse(15.5, 14.5, 9.5, 2.0, kur[2])
    # Back vertical iron bars (darker receded steel inside cage, y=14..38)
    for bx in (8, 12, 16, 20, 23):
        c.vline(bx, 15, 37, kur[0])
        c.vline(bx + 1, 15, 37, kur[2])
    # Back middle iron hoop at y=25
    c.hline(6, 25, 25, kur[1])

    # --- Cage Floor Pan (3/4 Elliptical Riveted Iron Bottom Plate, y=35..41) ---
    c.ellipse(15.5, 38.0, 10.8, 3.2, kur[0])
    c.ellipse(15.5, 37.8, 9.6, 2.4, ibu[1])
    # Mouldering dungeon straw & bleached prisoner skull/bones on cage floor!
    c.hline(9, 21, 38, stw[1])
    c.px(10, 37, stw[2])
    c.px(19, 38, stw[2])
    c.px(20, 37, cha[3])
    # Small bleached skull inside cage (x=12..15, y=35..38)
    c.rect(12, 35, 15, 37, crm[3])
    c.hline(12, 14, 35, crm[5])
    c.px(13, 36, kur[0])
    c.px(15, 36, kur[0])
    # Dangling broken iron shackle hanging under cage floor at x=17..18, y=41..43
    c.vline(17, 41, 43, kur[0])
    c.px(18, 42, cha[4])
    c.px(17, 43, stl[4])
    # Underneath iron spikes along bottom ring
    for sx in (8, 12, 16, 20, 23):
        c.px(sx, 41, kur[0])
        c.px(sx, 40, stl[3])

    # --- Front 3/4 Riveted Iron Bars & Hoops (x=5..26, y=13..40) ---
    # Left & right outermost heavy frame bars (x=5..6 and x=25..26)
    for ox, hi_col, sh_col in ((5, stl[4], kur[0]), (25, stl[3], kur[0])):
        c.vline(ox, 14, 39, sh_col)
        c.vline(ox + 1 if ox == 5 else ox - 1, 14, 39, hi_col)

    # Front vertical bars across front curvature (x=9, 13, 18, 22)
    for fx in (9, 13, 18, 22):
        c.vline(fx, 15, 39, stl[4] if fx < 16 else stl[3])
        c.vline(fx + 1, 15, 39, kur[0])
        # Patches of reddish-brown dungeon rust along bars
        c.px(fx, 21 + (fx % 3), cha[4])
        c.px(fx, 32 - (fx % 2), aka[3])

    # Upper front riveted iron hoop band (y=14..17)
    c.hline(6, 25, 15, kur[0])
    c.hline(6, 25, 16, stl[3])
    c.hline(7, 18, 16, stl[4])
    c.hline(6, 25, 17, kur[0])
    for rx in (7, 11, 15, 20, 24):
        c.px(rx, 16, stl[6] if rx < 16 else cha[5])

    # Middle front riveted iron hoop & rusted door crossbar (y=26..28)
    c.hline(5, 26, 26, kur[0])
    c.hline(6, 25, 27, stl[3])
    c.hline(6, 16, 27, stl[4])
    c.hline(5, 26, 28, kur[0])
    for rx in (7, 11, 15, 24):
        c.px(rx, 27, cha[5])

    # Lower front riveted iron rim band (y=38..40)
    c.hline(6, 25, 38, kur[0])
    c.hline(7, 24, 39, stl[3])
    c.hline(8, 17, 39, stl[4])
    c.hline(7, 24, 40, kur[0])
    for rx in (8, 12, 16, 20, 23):
        c.px(rx, 39, stl[5])

    # --- Heavy Rusted Iron Padlock & Binding Chain on Front Cage Door (x=17..22, y=25..33) ---
    # Diagonal rusted lock-chain wrapping door bar
    c.line(16, 26, 20, 28, cha[4])
    c.px(17, 27, org[4])
    # Padlock shackle loop (y=27..28)
    c.hline(19, 21, 27, stl[5])
    c.px(19, 28, stl[4])
    c.px(21, 28, kur[0])
    # Heavy rusted iron/bronze padlock body (x=18..22, y=29..33)
    c.rect(18, 29, 22, 33, kur[0])
    c.rect(19, 29, 21, 32, cha[4])
    c.hline(19, 21, 29, org[4])  # top highlight on rusted lock
    c.px(19, 30, aka[4])
    c.px(20, 31, kur[0])         # dark keyhole

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-dmn-stat — 48x64px (3x4, Class A)
# 눈 붉게 빛나는 아수라·야차 석상 — Weathered dark basalt multi-armed
# demon guardian statue with crimson gem eyes.
# ---------------------------------------------------------------------------
def make_dmn_stat() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    stn = R["stone"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    mos = R["moss"]
    cha = R["cha"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(23.5, 60.5, 20.5, 2.8, kur[0])
    c.hline(6, 41, 62, kur[0])

    # --- Stepped Weathered Basalt Pedestal (x=5..42, y=45..61) ---
    # Tier 1 wide plinth (x=5..42, y=54..61)
    c.polygon([(9, 54), (38, 54), (42, 57), (5, 57)], kur[0])
    c.polygon([(10, 55), (37, 55), (41, 56), (6, 56)], ibu[3])
    c.hline(6, 41, 56, ibu[4])
    c.rect(5, 57, 42, 61, kur[0])
    c.rect(6, 57, 41, 60, kur[1])
    # Carved skull/fang reliefs & moss patches on lower plinth
    for fx in (9, 15, 30, 36):
        c.rect(fx, 58, fx + 2, 59, ibu[2])
    c.px(7, 59, mos[1])
    c.px(8, 60, mos[2])
    c.px(39, 60, mos[1])

    # Tier 2 upper altar-throne pedestal (x=9..38, y=44..55)
    c.polygon([(12, 44), (35, 44), (38, 48), (9, 48)], kur[0])
    c.polygon([(13, 45), (34, 45), (37, 47), (10, 47)], ibu[3])
    c.hline(10, 37, 48, ibu[4])
    c.rect(9, 49, 38, 55, kur[0])
    c.rect(10, 49, 37, 54, ibu[1])
    c.vline(10, 49, 54, ibu[3])
    # Recessed front demonic blood-sigil plaque on pedestal
    c.rect(15, 50, 32, 53, kur[0])
    c.hline(17, 30, 51, mpl[3])
    c.px(23, 51, red[4])
    c.px(24, 51, red[4])
    c.px(23, 52, red[3])
    c.px(24, 52, red[3])
    # Weathered moss on upper pedestal left corner
    c.px(11, 47, mos[2])
    c.px(12, 48, mos[1])

    # --- Jagged Stone Flame Mandorla / Backing Halo (`석조 화염 광배`, x=10..37, y=3..28) ---
    c.polygon([
        (23, 2), (28, 6), (33, 5), (35, 11), (38, 14), (35, 22),
        (33, 28), (14, 28), (12, 22), (9, 14), (12, 11), (14, 5), (19, 6)
    ], kur[0])
    c.polygon([
        (23, 4), (28, 7), (32, 7), (34, 12), (36, 15), (34, 21),
        (32, 27), (15, 27), (13, 21), (11, 15), (13, 12), (15, 7), (19, 7)
    ], kur[2])
    # Carved inner flame ridges on stone mandorla
    c.line(15, 8, 18, 13, ibu[3])
    c.line(12, 15, 16, 18, ibu[3])
    c.line(32, 8, 29, 13, ibu[2])
    c.line(35, 15, 31, 18, ibu[2])
    c.px(23, 4, ibu[4])

    # --- Six/Four Splayed Multi-Arms of the Asura Guardian (`아수라 다수 팔`) ---
    # 1) Upper-Left Raised Stone Arm gripping Curved Stone Demon-Cleaver (x=2..17, y=4..23)
    c.polygon([(17, 19), (10, 17), (5, 11), (8, 9), (12, 14), (17, 16)], kur[0])
    c.line(16, 17, 11, 15, ibu[4])
    c.line(11, 15, 7, 10, ibu[4])
    c.line(15, 18, 10, 16, ibu[2])
    # Stone Demon Cleaver / Broad Halberd held aloft (x=2..11, y=2..12)
    c.polygon([(6, 11), (2, 6), (4, 2), (10, 4), (8, 8)], kur[0])
    c.polygon([(6, 10), (3, 6), (5, 3), (9, 4), (7, 8)], stn[3])
    c.line(3, 6, 5, 3, stn[5])  # top-left stone blade edge highlight
    c.px(6, 5, red[3])          # crimson rune dot on stone blade

    # 2) Upper-Right Raised Stone Arm holding Blazing Blood-Wheel Orb (x=30..45, y=5..23)
    c.polygon([(30, 19), (37, 17), (42, 11), (39, 9), (35, 14), (30, 16)], kur[0])
    c.line(31, 17, 36, 15, ibu[3])
    c.line(36, 15, 40, 10, ibu[3])
    # Spiked Stone Dharma-Skull Wheel with glowing crimson core (cx=41, cy=8)
    c.ellipse(41.0, 8.0, 4.2, 4.2, kur[0])
    c.ellipse(41.0, 8.0, 3.0, 3.0, ibu[3])
    c.px(41, 3, ibu[4])
    c.px(45, 8, ibu[3])
    c.rect(40, 7, 42, 9, red[3])
    c.px(41, 8, red[5])
    c.px(40, 7, pnk[4])

    # 3) Lower-Left Outstretched Wrathful Arm clutching Iron Chain (x=4..17, y=23..35)
    c.polygon([(17, 23), (9, 25), (5, 30), (8, 32), (12, 28), (17, 26)], kur[0])
    c.line(16, 24, 9, 26, ibu[4])
    c.line(9, 26, 6, 30, ibu[3])
    # Dangling dark-iron chain links from left stone fist (x=6..8, y=31..41)
    for cy in range(32, 42, 2):
        c.px(6, cy, kur[0])
        c.px(7, cy, stl[4])
        c.px(7, cy + 1, kur[0])

    # 4) Lower-Right Outstretched Wrathful Arm gripping Ritual Vajra Spike (x=30..43, y=23..35)
    c.polygon([(30, 23), (38, 25), (42, 30), (39, 32), (35, 28), (30, 26)], kur[0])
    c.line(31, 24, 38, 26, ibu[3])
    c.line(38, 26, 41, 30, ibu[2])
    # Stone ritual vajra/spike pointing down-right
    c.vline(41, 27, 36, kur[0])
    c.vline(40, 28, 35, stn[4])
    c.px(40, 26, stn[5])

    # --- Seated / Armored Demon Guardian Torso & Greaves (x=12..35, y=19..47) ---
    # Heavy basalt armored knees & demon war-skirt seated/planted on pedestal (x=12..35, y=33..47)
    c.polygon([(15, 33), (32, 33), (36, 42), (34, 47), (13, 47), (11, 42)], kur[0])
    c.polygon([(16, 34), (31, 34), (35, 42), (33, 46), (14, 46), (12, 42)], ibu[2])
    # Left & right sculpted demon-lion knee guards
    c.ellipse(15.5, 41.5, 3.5, 3.5, kur[0])
    c.ellipse(15.5, 41.5, 2.5, 2.5, ibu[4])
    c.px(14, 40, ibu[5])
    c.ellipse(31.5, 41.5, 3.5, 3.5, kur[0])
    c.ellipse(31.5, 41.5, 2.5, 2.5, ibu[2])
    c.px(31, 40, ibu[3])
    # Draped weathered crimson offering sash across waist & lap (x=18..29, y=34..47)
    c.polygon([(19, 34), (28, 34), (27, 46), (20, 46)], mpl[0])
    c.polygon([(20, 35), (27, 35), (26, 45), (21, 45)], mpl[2])
    c.vline(21, 35, 44, red[2])
    c.hline(21, 26, 45, cha[4])

    # Muscular Carved Dark Basalt Chest & Belly Demon-Mask (`귀면 갑주`, x=15..32, y=19..34)
    c.rect(16, 19, 31, 34, kur[0])
    c.rect(17, 20, 30, 33, ibu[2])
    # Pectoral stone slabs with top-left directional highlight & weathered crack
    c.rect(18, 20, 22, 24, ibu[4])
    c.hline(18, 22, 20, ibu[5])
    c.rect(25, 20, 29, 24, ibu[3])
    c.vline(23, 20, 26, kur[1])
    c.line(26, 21, 28, 24, kur[0])  # stone crack on right chest
    # Belly demon-buckle with crimson blood-stone
    c.rect(20, 27, 27, 32, kur[1])
    c.frame(20, 27, 27, 32, ibu[3])
    c.rect(22, 29, 25, 30, red[3])
    c.px(23, 29, red[5])
    # Stone skull necklace around neck (y=19..21)
    for sx in (18, 21, 24, 27, 29):
        c.rect(sx, 19, sx + 1, 20, stn[4])

    # --- Wrathful Horned Yaksha / Asura Head with 3 Blazing Crimson Gem Eyes (x=14..33, y=4..19) ---
    # Sweeping curved basalt bull-horns (left x=13..18, right x=29..34, y=4..12)
    c.polygon([(18, 10), (14, 8), (13, 4), (15, 4), (17, 7), (19, 8)], kur[0])
    c.line(14, 5, 17, 8, ibu[6])
    c.px(14, 4, ibu[5])

    c.polygon([(29, 10), (33, 8), (34, 4), (32, 4), (30, 7), (28, 8)], kur[0])
    c.line(33, 5, 30, 8, ibu[4])
    c.px(33, 4, ibu[3])

    # Sculpted stone crown & snarling face block (x=17..30, y=6..18)
    c.rect(17, 7, 30, 18, kur[0])
    c.rect(18, 8, 29, 17, ibu[2])
    # Jagged stone crown peaks (y=5..8)
    for cx_p in (19, 23, 28):
        c.rect(cx_p, 5, cx_p + 1, 7, kur[0])
        c.px(cx_p, 6, ibu[5] if cx_p <= 23 else ibu[3])
    # Heavy furrowed stone brow ridge
    c.hline(18, 23, 10, ibu[4])
    c.hline(24, 29, 10, ibu[3])

    # THREE BLAZING CRIMSON GEM EYES (left, right, and third forehead eye!)
    # Third forehead eye
    c.rect(23, 8, 24, 9, red[4])
    c.px(23, 8, pnk[5])
    # Left & right demon eyes (deep dark sockets + intense red[4..5] + pink[5] glint + red cheek glow)
    c.rect(19, 11, 22, 13, mpl[0])
    c.rect(20, 11, 21, 12, red[4])
    c.px(20, 11, pnk[5])
    c.px(19, 13, red[2])  # eerie red spill on stone cheek

    c.rect(25, 11, 28, 13, mpl[0])
    c.rect(26, 11, 27, 12, red[4])
    c.px(26, 11, pnk[5])
    c.px(28, 13, red[2])

    # Snarling fanged stone jaw (y=14..17)
    c.rect(19, 15, 28, 17, kur[0])
    c.hline(20, 27, 14, ibu[3])
    # Bared stone tusks & fangs
    c.px(19, 15, crm[4])
    c.px(19, 14, crm[5])
    c.px(22, 15, stn[5])
    c.px(25, 15, stn[5])
    c.px(28, 15, crm[4])
    c.px(28, 14, crm[4])
    c.hline(21, 26, 17, ibu[2])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-dmn-rack — 48x32px (3x2, Class A)
# 마교 사파 기문병기(구절편·혈도) 거치대 — Dark iron stand displaying
# curved scimitars, chain-whips, and hooked blades.
# ---------------------------------------------------------------------------
def make_dmn_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.0, 2.2, kur[0])
    c.hline(4, 43, 30, kur[0])

    # --- 3/4 Splayed Forged-Iron & Bloodwood Trestle Feet (Left x=4..10, Right x=37..43, y=21..29) ---
    for sx, is_left in ((4, True), (37, False)):
        c.rect(sx, 22, sx + 6, 29, kur[0])
        # 3/4 top face of iron-shod sleeper foot (y=22..25)
        c.rect(sx + 1, 23, sx + 5, 25, stl[3] if is_left else stl[2])
        c.hline(sx + 1, sx + 5, 23, stl[4] if is_left else stl[3])
        # Front vertical end with spiked iron claw cap (y=26..28)
        c.rect(sx + 1, 26, sx + 5, 28, kur[1])
        c.px(sx + 1, 27, stl[5])
        c.px(sx + 5, 27, stl[4])

    # --- Lower 3/4 Base Tray Inlaid with Crimson Felt (x=9..38, y=22..27) ---
    c.rect(9, 22, 38, 27, kur[0])
    c.rect(10, 23, 37, 25, mpl[1])  # 3/4 crimson tray bed
    c.hline(10, 37, 23, mpl[2])
    c.hline(10, 37, 26, dwd[2])     # front darkwood rail

    # --- Left & Right Vertical Black-Iron Uprights with Horned Brackets (x=6..9 & x=38..41, y=4..26) ---
    for ux, is_left in ((6, True), (38, False)):
        c.rect(ux, 5, ux + 3, 26, kur[0])
        c.vline(ux + 1, 6, 25, stl[4] if is_left else stl[3])
        c.vline(ux + 2, 6, 25, stl[1])
        # Spiked crescent iron finial at top of upright (y=3..6)
        c.px(ux - 1, 4, kur[0])
        c.px(ux, 3, stl[5])
        c.px(ux + 3, 3, stl[4])
        c.px(ux + 4, 4, kur[0])
        c.px(ux + 1, 4, red[3])  # blood-lacquer rivet

    # Horizontal Darkwood & Iron Crossbars (Upper y=9..11, Mid y=16..18)
    for cy in (9, 16):
        c.rect(9, cy, 38, cy + 2, dwd[0])
        c.hline(10, 37, cy, dwd[4])
        c.hline(10, 37, cy + 1, dwd[2])
        for rx in (12, 24, 35):
            c.px(rx, cy + 1, cha[5])

    # --- WEAPON 1 (Top Tier): Massive Wicked Blood-Sabre (`혈도 / 마교 대환도`, x=8..42, y=3..10) ---
    # Crimson-wrapped two-handed hilt & demon-fang bronze guard on left (x=8..16, y=5..8)
    c.rect(8, 6, 14, 8, kur[0])
    for hx in range(9, 14):
        c.px(hx, 7, red[3] if hx % 2 == 0 else dwd[2])
    c.px(8, 7, cha[6])  # pommel ring
    c.vline(15, 4, 9, kur[0])
    c.vline(15, 5, 8, org[4])  # ornate bronze demon-fang guard

    # Heavy curved cleaver blade sweeping up on right with serrated spine & blood fuller (x=16..42, y=2..9)
    c.polygon([(16, 5), (33, 4), (41, 2), (42, 4), (37, 8), (16, 8)], kur[0])
    c.polygon([(16, 6), (33, 5), (40, 3), (36, 7), (16, 7)], stl[4])
    # Razor edge top-left highlight & serrated dorsal barbs
    c.hline(16, 32, 5, stl[6])
    c.line(33, 5, 40, 3, stl[6])
    for bx in (19, 23, 27, 31):
        c.px(bx, 3, kur[0])
        c.px(bx + 1, 4, stl[5])
    # Glowing crimson blood-fuller groove (`혈조`) running along blade belly!
    c.hline(18, 34, 6, red[3])
    c.px(22, 6, red[4])
    c.px(29, 6, red[4])
    # Iron suspension rings along blade back
    for rx in (21, 26, 30):
        c.px(rx, 4, cha[5])

    # --- WEAPON 2 (Mid Tier): Unorthodox Twin Hook-Blade (`호구쌍검 / 사파 쌍구`, x=10..35, y=12..17) ---
    # Hilt with crescent moon knuckle-bow guard (x=10..16, y=13..17)
    c.hline(10, 14, 14, red[2])
    # Crescent hand-guard blade curving forward under hilt
    c.hline(11, 16, 16, stl[5])
    c.px(10, 15, stl[6])
    c.px(17, 15, stl[5])
    # Straight steel shaft ending in wicked upturned hook tip at x=31..35
    c.hline(15, 31, 13, kur[0])
    c.hline(15, 31, 14, stl[5])
    c.hline(15, 30, 15, kur[0])
    # Upturned raptor hook tip (x=31..35, y=11..15)
    c.polygon([(31, 14), (34, 11), (35, 13), (33, 15)], kur[0])
    c.px(32, 13, stl[6])
    c.px(33, 12, stl[6])
    c.px(34, 12, stl[4])

    # --- WEAPON 3 (Lower Tray Left): Wicked Curved Scorpion Scimitar (`만월 사파도`, x=11..25, y=19..25) ---
    c.hline(11, 14, 21, cha[5])  # bronze grip
    c.px(14, 20, org[4])
    c.polygon([(15, 20), (22, 20), (25, 22), (22, 24), (15, 22)], kur[0])
    c.hline(15, 22, 21, stl[5])
    c.hline(17, 23, 22, stl[3])
    c.px(24, 22, stl[6])
    c.px(19, 22, red[3])

    # --- WEAPON 4 (Draped Over Right Bar & Mid-Right): Nine-Section Chain-Whip (`구절편`, x=26..42, y=12..27) ---
    # Crimson silk whip-pennant & bronze handle resting over mid-right crossbar (x=27..31, y=13..18)
    c.rect(27, 13, 29, 17, kur[0])
    c.vline(28, 13, 17, cha[5])
    # Flowing crimson wrist-cloth flag (`채찍 혈포`)
    c.polygon([(26, 15), (28, 15), (27, 20), (25, 19)], red[3])
    c.px(26, 17, red[4])

    # Articulated steel rod segments & bright iron chain-rings draping down & looping up right post!
    # Loop 1 descending (x=29..33, y=17..25)
    c.line(29, 17, 30, 21, stl[5])
    c.line(30, 17, 31, 21, kur[0])
    c.px(30, 22, cha[6])  # swivel ring
    c.line(31, 23, 33, 25, stl[4])
    c.px(34, 25, cha[6])  # swivel ring
    # Loop 2 rising to right upright hook (x=35..38, y=16..24)
    c.line(35, 24, 37, 19, stl[5])
    c.line(36, 24, 38, 19, kur[0])
    c.px(37, 18, cha[6])  # swivel ring over right bar
    # Dangling weighted steel dart head hanging outside right upright (x=41..43, y=17..24)
    c.vline(42, 17, 24, kur[0])
    c.vline(41, 18, 22, stl[5])
    c.px(41, 23, red[4])  # crimson tuft before dart tip
    c.px(41, 24, stl[6])  # sharp weighted dart point
    c.px(41, 25, stl[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-dmn-caul — 32x32px (2x2, Class A)
# 독공·고독 배양 검붉은 청동 독단지 — Ornate black-bronze venom cauldron
# bubbling with eerie purple-green mist.
# ---------------------------------------------------------------------------
def make_dmn_caul() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    tmc = R["tarmac"]
    lwn = R["lawn"]
    grn = R["green"]
    fol = R["foliage"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 11.5, 2.2, kur[0])
    c.hline(6, 25, 30, kur[0])

    # --- Three Squat Beast-Claw Black-Bronze Tripod Feet (y=24..29) ---
    # Left foot (x=5..9)
    c.polygon([(8, 24), (5, 27), (5, 29), (8, 29), (10, 26)], kur[0])
    c.line(8, 25, 6, 28, cha[5])
    c.px(7, 28, aka[3])
    # Right foot (x=22..26)
    c.polygon([(23, 24), (26, 27), (26, 29), (23, 29), (21, 26)], kur[0])
    c.line(23, 25, 25, 28, cha[3])
    c.px(24, 28, aka[2])
    # Front-center foot (x=14..17)
    c.rect(14, 25, 17, 30, kur[0])
    c.vline(15, 26, 29, cha[4])
    c.vline(16, 26, 29, aka[2])

    # Left & Right Forged Bronze Ring-Handles on Vessel Ears (x=2..5 & x=26..29, y=14..20)
    for hx, hi in ((2, cha[5]), (27, cha[4])):
        c.rect(hx, 14, hx + 2, 20, kur[0])
        c.vline(hx + 1, 15, 19, hi)
        c.px(hx + 1, 17, kur[0])

    # --- Globular Ornate Black-Bronze & Blood-Lacquer Cauldron Belly (x=4..27, y=10..27) ---
    for y in range(11, 28):
        dy = (y - 18.8) / 8.2
        if abs(dy) > 1.0:
            continue
        half_w = int(round(math.sqrt(1.0 - dy * dy) * 11.2))
        x0, x1 = 15 - half_w, 16 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                c.px(x, y, kur[0])
                continue
            # Radial + top-left metallic black-bronze & blood-red lacquer shading
            nx = (x - 15.5) / max(half_w, 1)
            if y in (15, 22):
                # Crimson blood-lacquer incised bands around vessel
                col = red[3] if nx < -0.2 else (mpl[2] if nx < 0.4 else mpl[0])
            elif nx < -0.55:
                col = cha[3]
            elif nx < -0.2 and y < 20:
                col = cha[5]  # top-left metallic bronze sheen
            elif nx < 0.15:
                col = aka[2]
            elif nx < 0.55:
                col = aka[1]
            else:
                col = cha[0]
            c.px(x, y, col)

    # Specular hot spot on top-left bronze shoulder
    c.px(9, 16, cha[6])
    c.px(10, 16, org[4])
    c.px(9, 17, cha[5])

    # Embossed Centipede / Taotie Venom-Beast Relief across Front Belly (x=10..21, y=17..21)
    c.hline(11, 20, 18, kur[0])
    c.hline(11, 20, 19, cha[4])
    for lx in range(11, 21, 2):
        c.px(lx, 17, cha[5])  # centipede dorsal legs
        c.px(lx, 20, cha[3])  # centipede ventral legs
    # Glowing crimson venom-beast eyes in center of relief
    c.px(14, 18, red[4])
    c.px(17, 18, red[4])

    # --- 3/4 Rolled Bronze Mouth Rim & Bubbling Purple-Green Venom Brew (x=5..26, y=8..14) ---
    c.ellipse(15.5, 11.0, 10.2, 3.6, kur[0])
    c.ellipse(15.5, 11.0, 9.2, 2.9, cha[3])
    c.hline(8, 20, 8, cha[5])  # top-back bronze rim edge

    # Toxic Gu-Venom Brew surface (cx=15.5, cy=11.2, rx=8.0, ry=2.2)
    c.ellipse(15.5, 11.2, 8.0, 2.2, pnk[0])
    # Swirling purple-violet & luminous acid-green venom
    c.ellipse(15.5, 11.2, 6.8, 1.7, pnk[1])
    c.hline(10, 20, 11, lwn[3])
    c.hline(12, 18, 10, grn[4])
    c.hline(13, 19, 12, pnk[2])
    # Glossy venom bubbles popping on surface
    c.rect(11, 10, 12, 11, grn[5])
    c.px(11, 10, fol[6])
    c.rect(18, 11, 19, 12, pnk[3])
    c.px(18, 11, pnk[4])
    c.px(15, 11, grn[5])

    # Front rolled bronze lip & viscous acid-green venom drip oozing down front-left!
    c.hline(8, 23, 13, cha[4])
    c.hline(10, 21, 14, kur[0])
    # Toxic green-purple drip oozing over front-left lip (x=11..12, y=13..17)
    c.vline(11, 13, 16, lwn[4])
    c.px(11, 17, grn[5])
    c.px(12, 14, pnk[2])

    # --- Eerie Rising Purple-Green Venom Mist (`독무`, y=1..9, x=7..24) ---
    # Left curling purple-violet & jade-green mist wisp
    c.polygon([(10, 9), (8, 7), (8, 4), (11, 2), (12, 4), (10, 6), (12, 9)], pnk[1])
    c.line(9, 7, 9, 4, pnk[2])
    c.px(10, 3, pnk[3])
    c.px(10, 5, grn[4])

    # Central bright toxic-green & plum S-curling vapour plume
    c.polygon([(14, 9), (13, 6), (15, 3), (17, 1), (18, 3), (16, 6), (17, 9)], grn[2])
    c.line(14, 8, 15, 4, grn[4])
    c.line(15, 4, 17, 2, grn[5])
    c.px(16, 5, pnk[3])

    # Right curling violet-green wisp
    c.polygon([(19, 9), (21, 7), (23, 5), (22, 3), (20, 4), (20, 7)], pnk[1])
    c.line(20, 8, 22, 5, grn[4])
    c.px(22, 4, pnk[3])

    # Detached floating toxic spore droplets (100% opaque pixels)
    c.px(7, 3, grn[4])
    c.px(13, 1, pnk[3])
    c.px(24, 2, grn[5])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-dmn-pill — 32x64px (2x4, Class A)
# 쇠사슬 감긴 검은 용조각 석주 — Carved obsidian dragon hall pillar
# bound in heavy iron chains.
# ---------------------------------------------------------------------------
def make_dmn_pill() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    stn = R["stone"]
    stl = R["steel"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(15.5, 60.5, 13.0, 2.5, kur[0])
    c.hline(5, 26, 62, kur[0])

    # --- Octagonal Carved Dark-Obsidian Pedestal Base (`주초석`, x=4..27, y=50..61) ---
    # 3/4 Top octagonal collar plane around pillar base (y=50..54)
    c.polygon([(8, 50), (23, 50), (27, 54), (4, 54)], kur[0])
    c.polygon([(9, 51), (22, 51), (26, 53), (5, 53)], ibu[3])
    c.hline(5, 26, 54, ibu[4])
    # Carved demon-lotus waist & lower stone block (y=55..61)
    c.rect(4, 55, 27, 61, kur[0])
    c.rect(5, 55, 26, 60, kur[1])
    c.hline(5, 26, 55, ibu[2])
    c.hline(6, 25, 57, ibu[3])
    for lx in (7, 12, 18, 23):
        c.rect(lx, 58, lx + 2, 59, ibu[2])
    # Dark crimson ritual stain on plinth corner
    c.px(9, 54, mpl[2])
    c.px(10, 55, mpl[1])

    # --- Tall Cylindrical Polished Dark-Obsidian Pillar Shaft (x=7..24, y=10..52) ---
    for y in range(10, 52):
        c.px(7, y, kur[0])
        c.px(8, y, ibu[2])
        c.px(9, y, ibu[3])   # top-left polished obsidian highlight strip
        c.px(10, y, ibu[4] if y % 7 != 0 else ibu[3])
        c.px(11, y, ibu[2])
        c.px(12, y, kur[2])
        c.px(13, y, asp[1])
        c.px(14, y, asp[1])
        c.px(15, y, kur[1])
        c.px(16, y, kur[1])
        c.px(17, y, kur[1])
        c.px(18, y, kur[0])  # deep core shadow
        c.px(19, y, kur[1])
        c.px(20, y, kur[1])
        c.px(21, y, kur[2])
        c.px(22, y, ibu[1])  # subtle right bounce light
        c.px(23, y, kur[1])
        c.px(24, y, kur[0])

    # --- 3/4 Stepped Hall Capital & Top Cut-Stone Plane (`주두`, x=4..27, y=2..11) ---
    # Stepped bracket collar under capital (y=7..11)
    c.rect(5, 7, 26, 11, kur[0])
    c.rect(6, 8, 25, 10, ibu[2])
    c.hline(6, 20, 8, ibu[4])
    c.hline(7, 24, 10, mpl[2])  # crimson lacquer necking band
    c.px(10, 10, red[3])
    c.px(11, 10, red[3])

    # 3/4 Top octagonal cut-obsidian capital plane (visible top plane! x=4..27, y=2..7)
    c.polygon([(8, 2), (23, 2), (27, 6), (4, 6)], kur[0])
    c.polygon([(9, 3), (22, 3), (26, 5), (5, 5)], ibu[3])
    c.hline(9, 22, 3, ibu[5])
    c.line(8, 3, 5, 5, ibu[5])
    c.hline(5, 26, 6, ibu[4])   # sharp front top-plane edge
    # Square dowel mortise socket carved in center of top plane
    c.rect(13, 4, 18, 5, kur[1])
    c.hline(13, 18, 5, ibu[4])

    # --- High-Relief Coiled Black-Dragon Sculpture Winding Around Shaft (`흑룡 조각`, y=14..49) ---
    # Lower dragon tail coiling from back-left across front to right (y=41..49)
    for step, y in enumerate(range(42, 49)):
        cx_d = 9 + step * 2
        c.rect(cx_d - 1, y - 1, cx_d + 2, y + 1, kur[0])
        c.hline(cx_d, cx_d + 1, y - 1, ibu[4])
        c.hline(cx_d, cx_d + 1, y, ibu[2])
    # Protruding dragon tail-fin breaking left silhouette at y=41..43
    c.px(6, 41, kur[0])
    c.px(6, 42, ibu[4])
    c.px(6, 43, kur[0])

    # Mid dragon torso winding right-to-left across front of shaft (y=26..37)
    for step, y in enumerate(range(27, 36)):
        cx_d = 22 - int(step * 1.6)
        c.rect(cx_d - 2, y - 1, cx_d + 2, y + 2, kur[0])
        c.hline(cx_d - 1, cx_d + 1, y - 1, ibu[4])  # dorsal ridge scales
        c.hline(cx_d - 1, cx_d + 1, y, ibu[3])
        c.hline(cx_d - 1, cx_d + 1, y + 1, ibu[1])
        if step % 2 == 0:
            c.px(cx_d, y - 2, stn[5])  # spiky dragon dorsal fin
    # Protruding dragon coil & 3-clawed stone talon gripping right edge (x=23..26, y=27..31)
    c.rect(24, 27, 26, 30, kur[0])
    c.px(25, 28, ibu[3])
    c.px(25, 29, ibu[2])
    # Sculpted dragon claw gripping front-left of pillar at x=6..11, y=32..36
    c.px(6, 33, kur[0])
    c.px(6, 34, ibu[5])
    c.px(6, 35, kur[0])
    c.px(9, 36, stn[5])
    c.px(11, 36, stn[5])

    # Upper Snarling Horned Black-Dragon Head Facing Front-Left (`용두`, x=6..20, y=15..24)
    c.polygon([(8, 16), (18, 15), (20, 19), (18, 23), (8, 23), (6, 19)], kur[0])
    c.polygon([(9, 17), (17, 16), (19, 19), (17, 22), (9, 22), (7, 19)], ibu[3])
    # Swept-back stone dragon horns (x=15..22, y=13..17)
    c.line(15, 16, 21, 13, stn[5])
    c.line(16, 17, 22, 14, ibu[3])
    # Sculpted snout, brow & bared stone fangs
    c.hline(8, 15, 17, stn[5])  # top-left snout & brow highlight
    c.px(8, 21, crm[5])         # front dragon canine fang
    c.px(10, 21, crm[4])
    c.px(12, 21, crm[4])
    c.hline(8, 13, 22, kur[0])  # open roaring mouth shadow
    # Glowing crimson ruby dragon eye at (12..13, 18)
    c.px(12, 18, red[5])
    c.px(13, 18, red[3])
    c.px(12, 17, pnk[5])

    # --- Heavy Forged-Iron Chains Bound Criss-Crossing Around Dragon Pillar (`쇠사슬`) ---
    # Helper to stamp a diagonal chain of alternating steel/rusted iron links across pillar
    def draw_chain_band(y_left: int, y_right: int) -> None:
        steps = 18
        for i in range(steps + 1):
            x = 6 + i
            y = int(round(y_left + (y_right - y_left) * (i / steps)))
            # Drop shadow beneath chain on obsidian
            c.px(x, y + 2, kur[0])
            c.px(x, y - 1, kur[0])
            if i % 3 in (0, 1):
                # Open oval link face
                c.px(x, y, stl[6] if x < 14 else (cha[5] if i % 6 == 0 else stl[4]))
                c.px(x, y + 1, stl[2] if x < 16 else kur[2])
            else:
                # Connecting link edge
                c.px(x, y, kur[1])
                c.px(x, y + 1, stl[5] if x < 15 else stl[3])

    # Three heavy binding chain wraps clamping the carved dragon!
    draw_chain_band(13, 16)
    draw_chain_band(25, 29)
    draw_chain_band(39, 35)
    draw_chain_band(45, 49)

    # Heavy iron padlock / shackle ring & dangling chain tail on right side (x=23..27, y=34..45)
    c.frame(23, 34, 26, 37, kur[0])
    c.px(24, 34, stl[5])
    c.px(25, 35, cha[5])
    for dy in range(38, 45, 2):
        c.rect(24, dy, 26, dy + 1, kur[0])
        c.px(25, dy, stl[5] if dy % 4 == 2 else cha[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-dmn-sig — 48x48px (3x3, Class C, decal)
# 바닥 음각 혈색 마진 문양(바닥) — Walkable dark flagstone engraved
# with a faint crimson circular demonic formation.
# ---------------------------------------------------------------------------
def make_dmn_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    flg = R["flagstone"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]

    cx, cy = 23.5, 23.5
    r_outer_stone = 22.2

    # --- 1. Shaped Walkable Dark Basalt Flagstone Medallion (Flat Class C Decal, NO vertical drop wall) ---
    for y in range(48):
        for x in range(48):
            dx = x - cx
            dy = y - cy
            # Octagonal-circular temple floor inlaid medallion metric
            oct_r = max(
                math.hypot(dx, dy),
                (abs(dx) + abs(dy)) * 0.735,
            )
            if oct_r > r_outer_stone:
                continue

            # Outer beveled mortar seam (1px flat dark border flush with floor)
            if oct_r > r_outer_stone - 1.2:
                c.px(x, y, kur[0])
                continue
            elif oct_r > r_outer_stone - 2.2:
                # Top-left lit stone curb bevel vs bottom-right recessed curb
                c.px(x, y, flg[2] if (dx + dy) < 0 else kur[1])
                continue

            # Radial + ashlar dark basalt flagstone slab courses
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Mortar joints between fitted basalt slabs
            is_ring_joint = abs(dist - 11.8) < 0.45
            sector_idx = int(round((ang + math.pi) / (math.pi / 4.0)))
            ang_diff = abs(((ang + math.pi) % (math.pi / 4.0)) - (math.pi / 8.0))
            is_spoke_joint = dist > 11.8 and ang_diff < (0.55 / max(dist, 1.0))

            if is_ring_joint or is_spoke_joint:
                col = kur[0]
            else:
                # Subtle dark basalt texture variation so walkable floor stays subdued
                checker = ((x // 4) + (y // 4) + sector_idx) % 3
                grain = (x * 7 + y * 13) % 11
                if grain == 0:
                    col = flg[2]
                elif grain == 1:
                    col = kur[1]
                elif checker == 0:
                    col = flg[1]
                elif checker == 1:
                    col = asp[1]
                else:
                    col = kur[2]
            c.px(x, y, col)

    # Subtle 1px stone lip highlight beside mortar joints (top-left light on flat floor)
    for y in range(3, 45):
        for x in range(3, 45):
            if c.get_alpha(x, y) == 255 and tuple(c.buf[y, x]) == kur[0]:
                if c.get_alpha(x + 1, y + 1) == 255 and tuple(c.buf[y + 1, x + 1]) != kur[0]:
                    c.px(x + 1, y + 1, flg[2])

    # Helper to engrave a recessed crimson blood-channel pixel (groove + subtle stone rim)
    def engrave(x: int, y: int, col: RGBA, bright_rim: bool = False) -> None:
        if 2 <= x < 46 and 2 <= y < 46 and c.get_alpha(x, y) == 255:
            c.px(x, y, col)
            if bright_rim and c.get_alpha(x + 1, y + 1) == 255:
                cur = tuple(c.buf[y + 1, x + 1])
                if cur not in (mpl[1], mpl[2], mpl[3], mpl[4], red[2], red[3], red[4], pnk[3]):
                    c.px(x + 1, y + 1, ibu[3])

    # --- 2. Engraved Faint-Crimson Circular Demonic Formation (`음각 혈색 마진`) ---
    # Double concentric blood-channel rings (r_out = 18.0, r_in = 14.5)
    for y in range(3, 45):
        for x in range(3, 45):
            dist = math.hypot(x - cx, y - cy)
            if 17.4 <= dist <= 18.5:
                # Faint outer crimson rune groove
                col = mpl[3] if (x + y) % 3 == 0 else mpl[2]
                engrave(x, y, col, bright_rim=True)
            elif 14.0 <= dist <= 15.0:
                col = red[2] if (x * 3 + y) % 4 == 0 else mpl[3]
                engrave(x, y, col, bright_rim=True)
            elif 5.8 <= dist <= 6.7:
                # Inner sanctum blood circle
                engrave(x, y, mpl[3] if (x + y) % 2 == 0 else red[2])

    # --- 3. Interlocking 6-Pointed Demonic Hexagram / Forbidden Star Inside r=14.3 ---
    def engrave_segment(x0: float, y0: float, x1: float, y1: float, col_main: RGBA, col_edge: RGBA) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for s in range(steps + 1):
            t = s / max(steps, 1)
            px_i = int(round(x0 + (x1 - x0) * t))
            py_i = int(round(y0 + (y1 - y0) * t))
            engrave(px_i, py_i, col_main, bright_rim=True)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px_i + ox, py_i + oy
                if 0 <= nx < 48 and 0 <= ny < 48 and c.get_alpha(nx, ny) == 255:
                    cur = tuple(c.buf[ny, nx])
                    if cur not in (col_main, red[3], red[4], mpl[4], pnk[3]):
                        if (ox + oy) < 0:
                            c.px(nx, ny, mpl[1])

    r_star = 14.2
    for tri_offset in (0.0, math.pi / 3.0):
        verts = [
            (
                cx + math.cos(-math.pi / 2.0 + tri_offset + k * 2.0 * math.pi / 3.0) * r_star,
                cy + math.sin(-math.pi / 2.0 + tri_offset + k * 2.0 * math.pi / 3.0) * r_star,
            )
            for k in range(3)
        ]
        for k in range(3):
            x0, y0 = verts[k]
            x1, y1 = verts[(k + 1) % 3]
            engrave_segment(x0, y0, x1, y1, mpl[3], mpl[1])

    # 12 Demonic Rune Ticks in the Annular Band Between r=15.0 and r=17.4
    for k in range(12):
        ang = k * (math.pi / 6.0)
        rx0 = cx + math.cos(ang) * 15.2
        ry0 = cy + math.sin(ang) * 15.2
        rx1 = cx + math.cos(ang) * 17.3
        ry1 = cy + math.sin(ang) * 17.3
        engrave(int(round(rx0)), int(round(ry0)), mpl[2])
        engrave(int(round((rx0 + rx1) * 0.5)), int(round((ry0 + ry1) * 0.5)), red[2])
        engrave(int(round(rx1)), int(round(ry1)), mpl[2])

    # 6 Glowing Blood-Rune Nodes at the 6 Star Vertices
    for k in range(6):
        ang = -math.pi / 2.0 + k * (math.pi / 3.0)
        vx = int(round(cx + math.cos(ang) * 14.3))
        vy = int(round(cy + math.sin(ang) * 14.3))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            engrave(vx + ox, vy + oy, mpl[3])
        engrave(vx, vy, red[3])

    # --- 4. Central Demonic Flame-Crescent Sigil Core (`마교 화염월 심장`, x=20..27, y=20..27) ---
    # Engraved crimson crescent cradle
    for dx_i in range(-3, 4):
        engrave(24 + dx_i, 26, red[2])
    engrave(20, 24, red[2])
    engrave(20, 25, mpl[3])
    engrave(27, 24, red[2])
    engrave(27, 25, mpl[3])
    # Central 3-tongued blood-flame glyph
    for fx, fy, fcol in (
        (23, 21, red[3]), (24, 20, red[3]),
        (23, 22, red[3]), (24, 22, red[4]),
        (22, 23, mpl[3]), (23, 23, red[4]), (24, 23, pnk[3]), (25, 23, mpl[3]),
        (22, 24, red[2]), (23, 24, red[3]), (24, 24, red[3]), (25, 24, red[2]),
        (23, 25, mpl[3]), (24, 25, mpl[3]),
    ):
        engrave(fx, fy, fcol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-dmn-thrn", 4, 3, "Class A", make_dmn_thrn),
    ("mu-w01-dmn-braz", 2, 3, "Class A", make_dmn_braz),
    ("mu-w01-dmn-alt", 4, 2, "Class A", make_dmn_alt),
    ("mu-w01-dmn-flag", 2, 3, "Class A", make_dmn_flag),
    ("mu-w01-dmn-cage", 2, 3, "Class A", make_dmn_cage),
    ("mu-w01-dmn-stat", 3, 4, "Class A", make_dmn_stat),
    ("mu-w01-dmn-rack", 3, 2, "Class A", make_dmn_rack),
    ("mu-w01-dmn-caul", 2, 2, "Class A", make_dmn_caul),
    ("mu-w01-dmn-pill", 2, 4, "Class A", make_dmn_pill),
    ("mu-w01-dmn-sig", 3, 3, "Class C (decal)", make_dmn_sig),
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
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b07 Demonic Cult Hall & Blood-Jade Altar (4x QA + 1x | murim-wuxia.json)",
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
        stage_y = y0 + 12 + (256 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 10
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
