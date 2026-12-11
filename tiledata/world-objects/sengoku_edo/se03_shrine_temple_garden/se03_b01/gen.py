#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b01.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b01
Title: 신사 도리이·배전·새전함·오미쿠지·에마 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


def paint_moss_cluster(c: Canvas, cx: int, cy: int, lobes: list[tuple[int, int, float, float]]) -> None:
    """Paint an organic multi-lobed mossy puff with top-left illumination."""
    mos = R["moss"]
    mid = R["midori"]
    for dx, dy, rx, ry in lobes:
        lx, ly = cx + dx, cy + dy
        for y in range(int(ly - ry - 1), int(ly + ry + 2)):
            for x in range(int(lx - rx - 1), int(lx + rx + 2)):
                nx = (x - lx) / max(rx, 0.4)
                ny = (y - ly) / max(ry, 0.4)
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if nx + ny < -0.35:
                        col = mos[4] if (x + y) % 2 == 0 else mid[5]
                    elif nx + ny < 0.25:
                        col = mos[3] if (x * 3 + y) % 3 != 0 else mid[4]
                    else:
                        col = mos[1] if d2 > 0.72 else mos[2]
                    c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w03-shr-tori (4x4 = 64x64, Class A)
# 신사 주홍빛 대형 목재 도리이(신사 문)
# Iconic vermilion-lacquered Japanese shrine torii gate with dark curved top kasagi beam.
# ---------------------------------------------------------------------------
def make_shr_tori() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    brk = R["brick"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows & Kamebara Stone/Black-Nemaki Pillar Bases ---
    # Open transparent walkthrough portal between pillars (x=22..41)
    for px_c in (16, 47):
        # Contact shadow around base collar
        c.ellipse(px_c + 0.5, 60.0, 6.2, 2.5, asp[0])
        c.ellipse(px_c + 0.5, 59.5, 5.2, 2.0, asp[1])

        # Carved granite plinth disk (kamebara, y=56..60)
        c.rect(px_c - 4, 57, px_c + 5, 60, stn[1])
        c.hline(px_c - 3, px_c + 4, 56, stn[4])
        c.hline(px_c - 3, px_c + 2, 57, stn[5])
        c.hline(px_c - 3, px_c + 4, 60, stn[0])
        c.px(px_c - 4, 57, stn[2])
        c.px(px_c + 5, 57, stn[0])

        # Black-lacquered protective lower pillar sleeve (nemaki, y=49..57)
        for y in range(49, 58):
            c.px(px_c - 3, y, kur[0])
            c.px(px_c - 2, y, kur[3])
            c.px(px_c - 1, y, kur[4] if y < 53 else kur[3])
            c.px(px_c, y, kur[2])
            c.px(px_c + 1, y, kur[2])
            c.px(px_c + 2, y, kur[1])
            c.px(px_c + 3, y, kur[0])
            c.px(px_c + 4, y, kur[0])
        # Top 3/4 rim bevel of black nemaki sleeve + brass collar band
        c.hline(px_c - 2, px_c + 3, 49, cha[6])
        c.px(px_c - 1, 49, yel[5])

    # --- 2) Twin Cylindrical Vermilion Hashira Pillars (y=12..48) ---
    for side_idx, px_c in enumerate((16, 47)):
        for y in range(12, 49):
            # Subtle upper-beam cast shadow under kasagi/shimaki (y=12..15) and under nuki (y=26..28)
            in_shadow = (y <= 15) or (26 <= y <= 28)
            c.px(px_c - 3, y, mapl[0])
            if in_shadow:
                c.px(px_c - 2, y, mapl[2])
                c.px(px_c - 1, y, red[2])
                c.px(px_c, y, mapl[2])
                c.px(px_c + 1, y, mapl[1])
                c.px(px_c + 2, y, mapl[1])
            else:
                c.px(px_c - 2, y, aka[4])
                c.px(px_c - 1, y, red[4] if (y % 7 != 0) else aka[5])  # cylindrical urushi highlight
                c.px(px_c, y, red[3])
                c.px(px_c + 1, y, mapl[3])
                c.px(px_c + 2, y, red[1])
            c.px(px_c + 3, y, mapl[0])

    # --- 3) Nuki Lower Tie-Beam & Wedged Kusabi Keys (x=7..56, y=21..26) ---
    # 3/4 top plane of nuki beam (y=21..22) + front vermilion plane (y=23..25) + dark bottom arris (y=26)
    c.hline(7, 56, 21, mapl[0])
    c.hline(8, 55, 22, red[4])       # crisp 3/4 sunlit top plane
    c.hline(8, 55, 23, aka[4])
    c.hline(8, 55, 24, red[2])
    c.hline(8, 55, 25, mapl[2])
    c.hline(7, 56, 26, mapl[0])
    # End caps on left (x=7..8) & right (x=55..56)
    c.vline(7, 22, 25, mapl[0])
    c.vline(8, 22, 25, aka[5])
    c.vline(55, 22, 25, mapl[1])
    c.vline(56, 22, 25, kur[0])

    # Dark wooden Kusabi wedges locking the nuki where it pierces each pillar
    for wx in (12, 20, 43, 51):
        c.rect(wx, 20, wx + 1, 22, kur[1])
        c.px(wx, 20, kur[4])
        c.px(wx, 26, kur[0])

    # --- 4) Braided Shimenawa Sacred Straw Rope & 4 White Zig-Zag Shide Streamers (y=27..35) ---
    for x in range(19, 45):
        norm = (x - 31.5) / 13.0
        sag = int(round(27.2 + 1.8 * (1.0 - norm * norm)))
        twist = (x // 2) % 2
        c.px(x, sag - 1, yel[2])
        c.px(x, sag, yel[4] if twist == 0 else cha[6])
        c.px(x, sag + 1, cha[5] if twist == 0 else yel[3])
    # Rope knots tied around inner pillar faces
    for kx in (18, 19, 44, 45):
        c.rect(kx, 26, kx, 29, cha[6])
        c.px(kx, 27, yel[4])
    # 4 crisp white zig-zag paper shide lightning pendants hanging from shimenawa
    for sx in (22, 28, 35, 41):
        sy0 = 29 if sx in (22, 41) else 30
        c.px(sx, sy0, whi[6])
        c.px(sx - 1, sy0 + 1, whi[6])
        c.px(sx, sy0 + 1, crm[5])
        c.px(sx, sy0 + 2, whi[6])
        c.px(sx + 1, sy0 + 2, whi[5])
        c.px(sx - 1, sy0 + 3, whi[6])
        c.px(sx, sy0 + 3, crm[4])
        c.px(sx, sy0 + 4, whi[5])

    # --- 5) Central Gakuzuka Strut & Framed Gilded Shrine Nameplate (Shinmei-gaku, x=28..35, y=12..22) ---
    c.rect(28, 12, 35, 22, kur[0])
    c.frame(28, 12, 35, 22, cha[6])
    # Corner gold studs on frame
    for gx, gy in ((28, 12), (35, 12), (28, 22), (35, 22)):
        c.px(gx, gy, yel[5])
    # Deep glossy black-blue urushi plaque field
    c.rect(29, 13, 34, 21, kur[1])
    # Vertical golden shrine kanji calligraphy strokes inside plaque
    for gy, gx_off in ((14, 0), (15, 1), (16, 0), (18, 0), (19, -1), (20, 0)):
        c.px(31 + gx_off, gy, yel[5])
        c.px(32, gy, org[4])

    # --- 6) Sweeping Curved Myojin Kasagi Dark Cap Beam & Vermilion Shimaki Sub-Beam (x=2..61, y=3..14) ---
    def kasagi_curve(x: int) -> int:
        # Authentic Myojin upward curve (sori): center around y=7, wingtips sweeping up to y=3 at x=2, 61
        d = abs(x - 31.5) / 29.5
        return int(round(7.4 - 4.2 * (d ** 2.1)))

    # First draw vermilion Shimaki sub-lintel (x=6..57, tucked directly beneath Kasagi)
    for x in range(6, 58):
        ky = kasagi_curve(x)
        # Bevelled angled ends of shimaki
        if x in (6, 57) and ky + 5 > 12:
            continue
        c.px(x, ky + 4, aka[5] if x < 38 else red[3])
        c.px(x, ky + 5, red[3] if x < 42 else red[2])
        c.px(x, ky + 6, mapl[2])
        c.px(x, ky + 7, mapl[0])

    # Now draw iconic dark copper/charcoal Kasagi upper beam (x=2..61) with clear 3/4 top roof slope!
    for x in range(2, 62):
        ky = kasagi_curve(x)
        # Slanted wingtip cut (nosaki) so tips taper inward cleanly downward
        if x in (2, 61):
            c.px(x, ky, kur[0])
            c.px(x, ky + 1, cha[6])   # gilded bronze end-cap trim
            continue
        if x in (3, 60):
            c.px(x, ky, kur[0])
            c.px(x, ky + 1, kur[4] if x == 3 else kur[2])
            c.px(x, ky + 2, cha[6])
            continue

        # 3/4 Top plane of curved kasagi roof (3px visible depth)
        c.px(x, ky, kur[0])
        c.px(x, ky + 1, ibu[5] if x < 34 else ibu[4])  # sunlit top-left copper/charcoal ridge slope
        c.px(x, ky + 2, kur[4] if x < 40 else kur[3])  # 3/4 top deck
        # Front vertical face of kasagi beam + dark underside overhang
        c.px(x, ky + 3, kur[2] if (x % 8 != 0) else kur[3])
        c.px(x, ky + 4, kur[0])

    # Decorative golden kanagu end-plates on kasagi wingtips & center crest dot
    c.px(4, kasagi_curve(4) + 2, cha[7])
    c.px(59, kasagi_curve(59) + 2, cha[6])
    c.rect(31, kasagi_curve(31) + 2, 32, kasagi_curve(31) + 3, cha[6])
    c.px(31, kasagi_curve(31) + 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-shr-box (3x2 = 48x32, Class A)
# 격자 뚜껑 목재 새전함(사이센바코)·방울줄
# Heavy slatted cedar shrine offering box fronted by a braided red-white bell rope.
# ---------------------------------------------------------------------------
def make_shr_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Sturdy Bracketed Base Feet ---
    c.rect(4, 28, 43, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # Outer box silhouette (x=5..42, y=7..29)
    c.rect(5, 7, 42, 28, dwd[0])
    # Cut out center underneath skirt (y=28) so box stands on solid left/right timber legs
    c.rect(12, 28, 35, 29, asp[0])
    c.rect(6, 27, 11, 29, dwd[1])
    c.rect(36, 27, 41, 29, dwd[1])
    c.hline(6, 10, 28, wod[3])
    c.hline(37, 41, 28, wod[2])

    # --- 2) 3/4 Slatted Coin-Grate Top Plane (y=7..16, x=5..42) ---
    # Thick bevelled cedar outer top rim
    c.rect(6, 8, 41, 16, ced[4])
    c.hline(6, 39, 8, ced[6])        # sunlit rear-top bevel
    c.vline(6, 8, 16, ced[5])        # sunlit left rim
    c.vline(41, 8, 16, ced[2])       # shaded right rim
    c.hline(6, 41, 16, flw[5])       # crisp front arris separating top grate from front wall

    # Recessed slatted offering grate inside rim (x=9..38, y=9..15)
    c.rect(9, 9, 38, 15, kur[0])
    for sy in (10, 12, 14):
        # Angled triangular cedar slats catching top-left light with deep coin slots between them
        for sx in range(9, 39):
            c.px(sx, sy, flw[4] if sx < 30 else ced[3])
            if sx in (17, 30):
                # Vertical cross-brace holding slats
                c.px(sx, sy - 1, ced[2])
                c.px(sx, sy, ced[4])
    # Two tiny gleaming brass 5-yen coin glints resting on the slats!
    c.px(15, 12, yel[5])
    c.px(16, 12, org[4])
    c.px(33, 14, cha[7])

    # Black-iron corner reinforcements (kanagu) on top corners
    for kx0, ky0 in ((5, 7), (40, 7), (5, 15), (40, 15)):
        c.rect(kx0, ky0, kx0 + 2, ky0 + 1, kur[1])
        c.px(kx0 + 1, ky0, stl[3])

    # --- 3) Front Cedar Panelled Chest Face & Carved Shrine Medallion (y=17..27) ---
    c.rect(6, 17, 41, 27, wod[3])
    c.hline(6, 41, 17, dwd[1])       # lip shadow directly under overhanging top rim
    # Three recessed keyaki/cedar front panels: left (8..17), center (19..28), right (30..39)
    for px0, px1 in ((8, 17), (19, 28), (30, 39)):
        c.rect(px0, 18, px1, 25, flw[2])
        c.hline(px0, px1, 18, dwd[2])
        c.vline(px0, 18, 25, dwd[2])
        c.hline(px0 + 1, px1, 25, ced[4])
        # Subtle horizontal cedar woodgrain
        for gx in range(px0 + 1, px1):
            if (gx * 3) % 5 == 0:
                c.px(gx, 20, flw[3])
                c.px(gx, 23, wod[4])

    # Gold-and-black carved Jozai / Shrine Crest plaque on left & right panels + iron strap bands
    for ix in (7, 18, 29, 40):
        c.vline(ix, 17, 27, kur[1])
        for iy in (19, 22, 25):
            c.px(ix, iy, stl[4])
    # Gilded Mitsudomoe shrine crest on left (x=12..13, y=21..22) & right (x=34..35, y=21..22) panels
    for mx in (12, 34):
        c.rect(mx, 21, mx + 1, 22, cha[6])
        c.px(mx, 21, yel[5])
        c.px(mx + 1, 22, org[4])

    # --- 4) Overhead Brass Suzu Shrine Bell & Braided Red-White Rope in Front (x=21..26, y=0..26) ---
    # Shadow cast by hanging bell rope onto front center panel
    c.vline(26, 17, 25, dwd[1])

    # Top rope mount & gleaming spherical gilded-brass Suzu bell (x=21..26, y=0..6)
    c.vline(23, 0, 1, red[3])
    c.vline(24, 0, 1, whi[5])
    c.ellipse(23.5, 3.8, 3.1, 2.7, kur[0])
    c.ellipse(23.5, 3.8, 2.3, 2.0, org[4])
    # Specular brass shine on top-left of bell + horizontal seam + dark bottom resonator slit
    c.px(22, 2, yel[5])
    c.px(23, 2, yel[5])
    c.px(22, 3, cha[7])
    c.hline(21, 25, 4, cha[6])
    c.hline(22, 25, 5, dwd[0])       # bell resonator mouth slit
    c.px(23, 5, org[5])              # inner clapper glint

    # Thick braided red-and-white Suzu-no-o hemp rope hanging down y=7..23
    for ry in range(7, 23):
        # Gentle organic S-sway of heavy braided rope
        sx = 23 if ry < 19 else 22
        phase = (ry // 2) % 2
        c.px(sx - 1, ry, kur[0])
        if phase == 0:
            c.px(sx, ry, red[4])
            c.px(sx + 1, ry, red[2])
            c.px(sx + 2, ry, whi[5])
        else:
            c.px(sx, ry, whi[6])
            c.px(sx + 1, ry, crm[4])
            c.px(sx + 2, ry, red[3])
        c.px(sx + 3, ry, kur[0])

    # Golden binding collar at y=22 & flared straw/white-red tassel fringe at y=23..26
    c.hline(22, 24, 22, cha[7])
    for tx, ty, tc in (
        (21, 23, red[3]), (22, 23, whi[6]), (23, 23, cha[6]), (24, 23, red[2]), (25, 23, crm[4]),
        (21, 24, red[4]), (22, 24, crm[5]), (23, 24, whi[6]), (24, 24, red[3]), (25, 24, crm[3]),
        (21, 25, red[2]), (23, 25, whi[5]), (24, 25, crm[4]),
    ):
        c.px(tx, ty, tc)

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-shr-chz (4x3 = 64x48, Class A)
# 대나무 국자 놓인 지붕 달린 데미즈야(약수터)
# Tile-roofed timber shrine purification pavilion over a mossy granite water trough and ladles.
# ---------------------------------------------------------------------------
def make_shr_chz() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kaw = R["kawara"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    tel = R["teal"]
    mid = R["midori"]
    grn = R["green"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- 1) Flagstone Sump Apron & Wet Stone Drainage Base (x=4..59, y=36..46) ---
    c.rect(4, 45, 59, 46, asp[0])
    c.rect(5, 36, 58, 45, flg[0])
    c.rect(6, 37, 57, 44, flg[3])
    c.hline(6, 55, 37, stn[5])
    # Cut stone joints & dark wet splash zone around granite basin
    for sx in (16, 28, 40, 50):
        c.vline(sx, 37, 44, flg[1])
    c.rect(14, 38, 49, 44, flg[1])   # wet damp stone apron around trough
    c.hline(6, 57, 44, flg[2])

    # Rear corner timber pillars glimpsed behind water trough (x=11..13, x=50..52, y=20..37)
    for rx0 in (11, 50):
        c.rect(rx0, 20, rx0 + 2, 36, dwd[1])
        c.vline(rx0 + 1, 21, 35, wod[3])
        c.rect(rx0, 35, rx0 + 2, 37, stn[2])

    # --- 2) Heavy Carved Mossy Granite Water Trough (Chozubachi, x=16..47, y=25..42) ---
    # Trough outer granite block
    c.rect(16, 25, 47, 42, stn[0])
    # 3/4 Top granite rim around water pool (y=25..33)
    c.rect(17, 26, 46, 33, stn[4])
    c.hline(17, 44, 26, stn[6])      # sunlit rear-top stone edge
    c.vline(17, 26, 33, stn[5])      # sunlit left rim
    c.vline(46, 26, 33, stn[2])      # shaded right rim

    # Clear brimming spring-water pool inside rim (x=19..44, y=27..32)
    c.rect(19, 27, 44, 32, gls[2])
    c.hline(19, 44, 27, stn[1])      # submerged inner back wall shadow
    for wy in range(28, 33):
        for wx in range(19, 45):
            if (wx + wy * 2) % 5 == 0:
                c.px(wx, wy, tel[4] if wy < 31 else gls[4])
            else:
                c.px(wx, wy, gls[3] if wx < 35 else tel[2])
    # Concentric sparkling water ripples under bamboo spout on left (cx=24, cy=30)
    c.ellipse(24.0, 30.0, 3.8, 1.7, gls[5])
    c.ellipse(24.0, 30.0, 2.2, 1.0, tel[3])
    c.px(24, 30, whi[6])
    c.px(21, 29, whi[5])

    # Front chiselled granite basin face (y=33..41) with carved "洗心" (purify heart) panel
    c.hline(17, 46, 33, stn[6])      # crisp front top rim highlight
    c.rect(17, 34, 46, 41, stn[2])
    c.rect(18, 34, 27, 40, stn[3])   # top-left sunlit granite face
    # Recessed carved stone cartouche in front center (x=28..35, y=35..40)
    c.rect(28, 35, 35, 40, stn[1])
    c.frame(28, 35, 35, 40, stn[3])
    c.px(30, 37, stn[5])
    c.px(31, 38, stn[4])
    c.px(33, 37, stn[5])
    c.px(33, 38, stn[4])

    # Organic multi-lobed velvet moss clusters clinging to granite corners & damp base!
    paint_moss_cluster(c, 18, 40, [(0, 0, 2.4, 1.8), (3, 1, 2.0, 1.4), (-1, -2, 1.6, 1.5)])
    paint_moss_cluster(c, 44, 40, [(0, 0, 2.5, 1.8), (-3, 1, 2.1, 1.3), (1, -2, 1.5, 1.6)])
    paint_moss_cluster(c, 22, 34, [(0, 0, 1.8, 1.1), (2, 0, 1.4, 1.0)])

    # --- 3) Green Bamboo Water Spout (Kakei) & Three Hishaku Bamboo Ladles ---
    # Upright & horizontal jointed green bamboo water pipe on left of basin (x=18..25, y=21..28)
    c.vline(19, 21, 26, mid[1])
    c.vline(20, 21, 26, grn[4])
    c.vline(21, 21, 26, mid[3])
    c.hline(19, 25, 23, grn[4])
    c.hline(19, 25, 24, mid[2])
    c.px(22, 23, grn[5])             # bamboo node ring
    # Pouring sparkling water stream from spout tip (x=24..25, y=24..30)
    c.vline(24, 25, 29, whi[6])
    c.vline(25, 25, 29, gls[5])

    # Twin bamboo rest bars spanning right side of basin (x=31..45, y=27 and y=32)
    c.hline(31, 45, 27, yel[4])
    c.hline(31, 45, 32, cha[6])
    # 3 wooden Hishaku water ladles (cups at y=27..29, slender handles extending forward to y=35)
    for lx in (33, 37, 41):
        # Cylindrical wooden ladle cup
        c.rect(lx, 27, lx + 2, 29, cha[5])
        c.hline(lx, lx + 1, 27, yel[5])
        c.px(lx + 1, 28, dwd[2])     # hollow cup interior
        # Slender ladle handle projecting forward over front rim
        c.vline(lx + 1, 30, 35, yel[4] if lx < 40 else cha[6])
        c.px(lx + 1, 35, cha[4])

    # --- 4) Front Cedar Pavilion Pillars & Hanging Shimenawa/Shide Under Eaves ---
    for px0 in (7, 53):
        # Carved granite foundation stone (tsuka-ishi, y=38..43)
        c.rect(px0 - 1, 39, px0 + 4, 43, stn[1])
        c.hline(px0, px0 + 3, 38, stn[5])
        c.hline(px0, px0 + 2, 39, stn[4])
        # Sturdy warm cedar pillar (y=19..39)
        c.vline(px0, 19, 39, dwd[0])
        c.vline(px0 + 1, 19, 39, flw[4])
        c.vline(px0 + 2, 19, 39, ced[3])
        c.vline(px0 + 3, 19, 39, wod[1])
        # Upper eave cast shadow on pillar top (y=19..21)
        c.rect(px0 + 1, 19, px0 + 2, 21, wod[2])

    # Tie beam (koryo) & sacred paper shide hanging under pavilion eave (y=18..22)
    c.hline(10, 53, 18, dwd[1])
    c.hline(10, 53, 19, flw[3])
    for sx in (18, 27, 36, 45):
        c.px(sx, 20, whi[6])
        c.px(sx - 1, 21, whi[6])
        c.px(sx, 21, crm[4])
        c.px(sx, 22, whi[5])

    # --- 5) 3/4 Tile-Roofed Irimoya Canopy (x=2..61, y=1..18) ---
    # Main pitched roof trapezoid from ridge (x=15..48, y=3) flaring down to eaves (x=2..61, y=16)
    for y in range(4, 17):
        t = (y - 4) / 12.0
        xl = int(round(14 - 12 * t))
        xr = int(round(49 + 12 * t))
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            # Ribbed hon-gawara roof tile courses with top-left illumination
            rib = (x + (y // 3)) % 4
            on_left_hip = (x < 16 - int(5 * t))
            on_right_hip = (x > 47 + int(5 * t))
            if on_left_hip:
                col = kaw[5] if rib in (0, 1) else kaw[4]
            elif on_right_hip:
                col = kaw[2] if rib == 0 else kaw[1]
            else:
                if rib == 0:
                    col = ibu[5] if x < 34 else ibu[4]  # raised round maru-gawara tile rib
                elif rib == 1:
                    col = kaw[3]
                else:
                    col = kaw[2] if y % 3 != 0 else kaw[1]  # concave hira-gawara pan + course line
            c.px(x, y, col)

    # Diagonal hip ridges (kudari-mune) radiating from ridge ends to front eave corners
    c.line(15, 4, 3, 16, ibu[5])
    c.line(16, 4, 4, 16, kaw[2])
    c.line(48, 4, 60, 16, ibu[4])
    c.line(47, 4, 59, 16, kaw[1])

    # Top main ridge (oomune, x=14..49, y=2..4) & sculpted Onigawara ridge-end finials
    c.hline(15, 48, 2, ibu[6])
    c.hline(15, 48, 3, ibu[3])
    c.hline(15, 48, 4, kur[1])
    for ox in (13, 49):
        c.rect(ox, 1, ox + 1, 4, ibu[2])
        c.px(ox, 1, ibu[6])
        c.px(ox + 1, 2, cha[7])      # golden shrine crest on onigawara

    # Scalloped front eave drip tiles (nokimaru-gawara, y=16..17) & exposed wooden rafter tails (y=18)
    c.hline(2, 61, 16, kur[1])
    for x in range(3, 61):
        if x % 3 == 1:
            c.px(x, 16, ibu[6] if x < 36 else ibu[5])
            c.px(x, 17, cha[5] if x % 9 == 1 else ibu[3])
        else:
            c.px(x, 17, kur[0])
        if 6 <= x <= 57 and x % 3 == 0:
            c.px(x, 18, ced[4])      # wooden taruki rafter tail glints

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-shr-ema (3x3 = 48x48, Class A)
# 소원 적은 나무 패(에마) 빼곡히 걸린 거치대
# Cedar shrine prayer-plaque rack hung with dozens of painted pentagonal wooden ema.
# ---------------------------------------------------------------------------
def make_shr_ema() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    ink = R["ink"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    mid = R["midori"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows & 3/4 Angled Timber T-Feet (y=38..46) ---
    for fx0 in (4, 37):
        c.rect(fx0 - 1, 43, fx0 + 7, 45, asp[0])
        c.hline(fx0, fx0 + 6, 46, asp[1])
        # 3/4 sleeper foot block projecting front-to-back (y=39..44)
        c.rect(fx0, 39, fx0 + 6, 44, dwd[0])
        c.rect(fx0 + 1, 40, fx0 + 5, 42, flw[4])
        c.hline(fx0 + 1, fx0 + 4, 39, ced[5])   # sunlit top face of sleeper foot
        c.hline(fx0 + 1, fx0 + 5, 43, wod[2])   # front face of foot
        # Angled diagonal knee braces anchoring upright post to foot
        c.px(fx0 + 1, 38, wod[3])
        c.px(fx0 + 5, 38, wod[2])

    # Lower horizontal tie stretcher bar (x=9..38, y=40..41)
    c.hline(9, 38, 40, flw[3])
    c.hline(9, 38, 41, dwd[1])

    # --- 2) Sturdy Cedar Upright Posts & Back Hanging Board Rails ---
    for px0 in (6, 39):
        c.vline(px0, 11, 42, dwd[0])
        c.vline(px0 + 1, 11, 42, flw[4] if px0 == 6 else flw[3])
        c.vline(px0 + 2, 11, 42, wod[2])

    # Open slatted cedar backing rails at 3 tiers (y=14..15, y=23..24, y=32..33)
    # Keeping gaps between tiers crisp so silhouette reads unmistakably as an open hanging rack!
    for ry in (14, 23, 32):
        c.hline(9, 38, ry, ced[5])
        c.hline(9, 38, ry + 1, wod[2])
        c.hline(9, 38, ry + 2, dwd[0])

    # --- 3) Dozens of Overlapping Pentagonal Wooden Ema Plaques in 3 Dense Rows ---
    def draw_ema(ex: int, ey: int, variant: int) -> None:
        """Draw one 5x6 pentagonal wooden ema plaque hung by a crimson cord at (ex..ex+4, ey..ey+6)."""
        # Brass hook & red hanging cord on rail
        c.px(ex + 2, ey - 1, cha[7])
        c.px(ex + 2, ey, red[3])

        # Drop shadow cast onto rail/neighbouring plaque on right/bottom
        c.vline(ex + 5, ey + 2, ey + 6, dwd[0])
        c.hline(ex + 1, ex + 4, ey + 7, dwd[0])

        # Plaque wood tone selection (natural hinoki, warm keyaki, vermilion-rimmed, white-painted)
        if variant % 5 == 0:
            roof_c, body_hi, body_lo = red[3], yel[5], cha[7]      # vermilion-roofed celebration ema
        elif variant % 5 == 1:
            roof_c, body_hi, body_lo = cha[5], yel[5], yel[4]      # pale hinoki cypress ema
        elif variant % 5 == 2:
            roof_c, body_hi, body_lo = org[3], cha[7], cha[6]      # warm cedar ema
        elif variant % 5 == 3:
            roof_c, body_hi, body_lo = red[2], whi[6], whi[4]      # white Inari fox / horse ema
        else:
            roof_c, body_hi, body_lo = wod[3], ced[6], ced[5]      # weathered natural wood ema

        # Pointed pentagonal roof peak: row ey+1 (3px) -> row ey+2 (5px)
        c.hline(ex + 1, ex + 3, ey + 1, roof_c)
        c.px(ex + 2, ey + 1, red[4] if roof_c in (red[2], red[3]) else cha[7])
        c.hline(ex, ex + 4, ey + 2, roof_c)
        c.rect(ex, ey + 3, ex + 4, ey + 6, body_lo)
        c.rect(ex, ey + 3, ex + 3, ey + 5, body_hi)

        # Miniature painted auspicious motif or ink wish calligraphy on the 5x4 plaque face!
        m = variant % 6
        if m == 0:
            # Tiny painted red Torii motif
            c.hline(ex + 1, ex + 3, ey + 4, red[3])
            c.px(ex + 1, ey + 5, red[2])
            c.px(ex + 3, ey + 5, red[2])
        elif m == 1:
            # Vertical sumi-ink prayer calligraphy + red seal
            c.vline(ex + 1, ey + 3, ey + 5, ink[1])
            c.vline(ex + 3, ey + 4, ey + 5, ink[2])
            c.px(ex + 3, ey + 6, red[3])
        elif m == 2:
            # Pink sakura plum blossom motif
            c.px(ex + 2, ey + 4, pnk[3])
            c.px(ex + 1, ey + 5, pnk[4])
            c.px(ex + 3, ey + 5, pnk[3])
            c.px(ex + 2, ey + 5, yel[5])
        elif m == 3:
            # White fox face with red ears (Inari ema)
            c.px(ex + 1, ey + 4, red[3])
            c.px(ex + 3, ey + 4, red[3])
            c.px(ex + 2, ey + 5, ink[1])
        elif m == 4:
            # Blue wave / Fuji mountain motif
            c.hline(ex + 1, ex + 3, ey + 5, blu[3])
            c.px(ex + 2, ey + 4, whi[6])
        else:
            # Golden gourd (hyotan) & pine sprig
            c.px(ex + 2, ey + 4, org[4])
            c.px(ex + 2, ey + 5, org[5])
            c.px(ex + 1, ey + 4, mid[3])

    # Paint back layer then slightly offset overlapping front plaques across all 3 rails!
    for row_idx, base_y in enumerate((14, 23, 32)):
        # Back layer of hung plaques
        for idx, ex in enumerate((10, 16, 22, 28, 33)):
            draw_ema(ex, base_y + 1, row_idx * 7 + idx * 2)
        # Overlapping front layer hung slightly thicker on thick hooks (like real crowded shrine racks!)
        for idx, ex in enumerate((13, 19, 25, 31)):
            dy = 0 if (idx + row_idx) % 2 == 0 else 1
            draw_ema(ex, base_y + 1 + dy, row_idx * 5 + idx * 3 + 1)

    # --- 4) Small Pitched Cypress-Bark & Copper Canopy Roof (x=2..45, y=2..12) ---
    # 3/4 sloped canopy protecting the ema plaques from rain
    c.hline(5, 42, 2, kur[0])
    c.hline(5, 42, 3, cha[6])        # gilded copper ridge cap
    c.hline(4, 43, 4, kur[3])
    for y in range(5, 11):
        inset = max(0, (9 - y) // 2)
        xl, xr = 2 + inset, 45 - inset
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            # Layered hiwadabuki cypress-bark shingle texture lit from top-left
            if y % 2 == 1:
                col = wod[4] if x < 28 else wod[3]
            else:
                col = dwd[3] if (x + y) % 4 != 0 else dwd[2]
            c.px(x, y, col)
    # Front copper drip edge & eave shadow onto top of posts (y=11..12)
    c.hline(2, 45, 11, cha[5])
    c.hline(3, 44, 12, dwd[0])
    # Golden ridge studs
    for gx in (8, 24, 39):
        c.px(gx, 3, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-shr-miku (3x2 = 48x32, Class A)
# 흰 종이 점괘(오미쿠지) 묶인 매듭 거치대
# Wooden shrine frame strung with rows of tightly knotted white paper fortune strips.
# ---------------------------------------------------------------------------
def make_shr_miku() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    pnk = R["pink"]
    strw = R["straw"]
    asp = R["asphalt"]

    # --- 1) Ground Shadows & 3/4 Wooden T-Base Feet (y=24..30) ---
    for fx0 in (3, 38):
        c.rect(fx0, 28, fx0 + 6, 30, asp[0])
        c.rect(fx0, 24, fx0 + 6, 28, dwd[0])
        c.hline(fx0 + 1, fx0 + 5, 24, ced[5])   # 3/4 sunlit top face of sleeper foot
        c.rect(fx0 + 1, fx0 + 5 if False else 25, fx0 + 5, 27, flw[3])
        c.hline(fx0 + 1, fx0 + 5, 25, flw[4])
        c.hline(fx0 + 1, fx0 + 5, 27, wod[2])

    # Lower wooden tie beam at y=26..27
    c.hline(9, 38, 26, flw[3])
    c.hline(9, 38, 27, dwd[1])

    # --- 2) Vermilion-Accented Cedar Upright Posts & 3/4 Narrow Canopy Header ---
    for px0 in (5, 40):
        c.vline(px0, 6, 27, dwd[0])
        c.vline(px0 + 1, 6, 27, flw[4] if px0 == 5 else flw[3])
        c.vline(px0 + 2, 6, 27, ced[3])
        # Vermilion shrine accent collar near top & bottom of post
        c.hline(px0 + 1, px0 + 2, 7, red[3])
        c.hline(px0 + 1, px0 + 2, 23, red[2])

    # 3/4 Top wooden canopy bar (x=3..44, y=2..6) with small shrine sign plate in center
    c.rect(3, 2, 44, 6, dwd[0])
    c.hline(4, 43, 3, ced[6])        # sunlit 3/4 top plane
    c.hline(4, 43, 4, flw[4])
    c.hline(4, 43, 5, red[3])        # vermilion trim strip under header
    # Brass corner caps & small central "みくじ" wooden header label (x=20..27, y=2..5)
    c.px(4, 3, cha[7])
    c.px(43, 3, cha[6])
    c.rect(20, 2, 27, 5, kur[1])
    c.frame(20, 2, 27, 5, cha[6])
    c.px(22, 3, whi[6])
    c.px(24, 4, whi[5])
    c.px(25, 3, whi[6])

    # --- 3) Four Taut Horizontal Wires Strung with Organic Knotted White Paper Omikuji ---
    wire_ys = (9, 14, 19, 23)
    for wy in wire_ys:
        # Taut hemp/brass cord across x=8..39
        c.hline(8, 39, wy, strw[2])
        c.px(8, wy, cha[6])
        c.px(39, wy, cha[5])

    # Deterministic varied paper knots along each wire so rows stay airy with transparent gaps between wires!
    for r_idx, wy in enumerate(wire_ys):
        x = 9 + (r_idx % 2)
        k_idx = 0
        while x <= 37:
            h_seed = (r_idx * 13 + k_idx * 7) % 11
            is_sakura = (h_seed == 9)  # occasional pale-pink sakura縁結び omikuji knot!
            hi = pnk[5] if is_sakura else whi[6]
            mid_c = pnk[4] if is_sakura else crm[5]
            shd = pnk[3] if is_sakura else cwh[2]

            if h_seed % 3 == 0:
                # X-bow fluttering paper fortune knot (width 2..3, height 3)
                c.px(x, wy - 1, hi)
                c.px(x + 1, wy - 1, mid_c)
                c.px(x, wy, mid_c)
                c.px(x + 1, wy, hi)
                c.px(x, wy + 1, hi)
                c.px(x + 1, wy + 1, shd)
                step = 3
            elif h_seed % 3 == 1:
                # Dense double-tied cluster with dangling 2px paper tail
                c.px(x, wy - 1, hi)
                c.px(x + 2, wy - 1, hi)
                c.hline(x, x + 2, wy, mid_c)
                c.px(x + 1, wy, hi)
                c.px(x, wy + 1, mid_c)
                c.px(x + 1, wy + 1, shd)
                c.px(x + 2, wy + 1, hi)
                if wy < 23:
                    c.px(x + 1, wy + 2, crm[4])
                step = 4
            else:
                # Crisp single vertical twist knot
                c.px(x, wy - 1, hi)
                c.px(x, wy, mid_c)
                c.px(x + 1, wy, hi)
                c.px(x + 1, wy + 1, shd)
                step = 3

            x += step
            k_idx += 1

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-shr-fox (2x3 = 32x48, Class A)
# 붉은 턱받이 두른 이나리 여우 석상(키츠네)
# Carved pale-granite Inari guardian fox statue wearing a bright red cloth bib on a plinth.
# ---------------------------------------------------------------------------
def make_shr_fox() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # --- 1) Ground Shadow & Tiered Carved Granite Plinth (x=5..26, y=31..45) ---
    c.rect(5, 44, 26, 45, asp[0])
    c.hline(7, 24, 46, asp[1])

    # Bottom wide foundation slab (x=5..26, y=39..44)
    c.rect(5, 39, 26, 44, stn[0])
    c.hline(6, 25, 39, stn[5])       # 3/4 top ledge of lower plinth
    c.rect(6, 40, 25, 43, stn[3])
    c.rect(6, 40, 14, 42, stn[4])
    # Recessed middle waist block (x=8..23, y=35..38)
    c.rect(8, 35, 23, 38, stn[1])
    c.rect(9, 36, 22, 38, stn[2])
    c.frame(10, 36, 21, 37, stn[1])
    # Upper 3/4 statue pedestal cap (x=6..25, y=31..35)
    c.rect(6, 31, 25, 35, stn[0])
    c.rect(7, 32, 24, 33, stn[5])    # sunlit 3/4 top platform surface
    c.hline(7, 21, 32, stn[6])
    c.hline(7, 24, 34, stn[3])

    # Organic moss tufts clinging to plinth corners
    paint_moss_cluster(c, 7, 42, [(0, 0, 1.8, 1.3), (2, 1, 1.4, 1.0)])
    paint_moss_cluster(c, 23, 34, [(0, 0, 1.7, 1.1), (-2, 1, 1.3, 1.0)])

    # --- 2) Magnificent Upright Flame-Shaped Bushy Stone Fox Tail (Right-Rear, x=20..27, y=10..31) ---
    tail_rows = [
        (10, 23, 24),
        (11, 22, 25),
        (12, 21, 26),
        (13, 21, 26),
        (14, 20, 27),
        (15, 20, 27),
        (16, 20, 27),
        (17, 20, 27),
        (18, 20, 27),
        (19, 20, 26),
        (20, 20, 26),
        (21, 19, 25),
        (22, 19, 25),
        (23, 19, 24),
        (24, 19, 24),
        (25, 19, 23),
        (26, 18, 23),
        (27, 18, 22),
    ]
    for ty, tx0, tx1 in tail_rows:
        c.px(tx0, ty, stn[1])
        c.px(tx1, ty, stn[0])
        for tx in range(tx0 + 1, tx1):
            if ty <= 13 or tx <= tx0 + 2:
                c.px(tx, ty, crm[6] if ty <= 14 else con[6])  # pale granite flame-tip sheen
            elif tx >= tx1 - 1:
                c.px(tx, ty, stn[3])
            else:
                c.px(tx, ty, con[5])

    # --- 3) Seated Pale-Granite Kitsune Haunches, Torso & Taut Forelegs (x=8..22, y=15..32) ---
    # Seated right haunch & tucked hind paw (x=16..22, y=22..32)
    c.ellipse(18.8, 27.2, 3.6, 4.5, stn[1])
    c.ellipse(18.5, 27.0, 2.7, 3.6, con[4])
    c.rect(18, 30, 22, 32, stn[1])
    c.hline(18, 21, 31, con[5])

    # Upright slender sculpted fox chest & back (x=10..18, y=16..28)
    c.rect(10, 16, 18, 28, stn[1])
    c.rect(11, 17, 17, 27, con[5])
    c.vline(11, 17, 27, crm[6])      # top-left lit pale granite edge

    # Twin straight alert forelegs planted on front of pedestal (x=10..13 and x=15..18, y=23..32)
    for lx in (10, 15):
        c.rect(lx, 23, lx + 3, 32, stn[1])
        c.vline(lx + 1, 24, 31, crm[6] if lx == 10 else con[5])
        c.vline(lx + 2, 24, 31, con[4])
        c.hline(lx + 1, lx + 2, 31, crm[5])  # carved stone paw toes

    # Sacred golden Hoju wish-jewel resting beneath left forepaw (x=8..11, y=29..32)
    c.rect(8, 29, 10, 32, cha[4])
    c.px(9, 29, yel[5])
    c.px(8, 30, org[5])
    c.px(9, 30, cha[7])
    c.px(9, 31, org[4])

    # --- 4) Bright Vermilion Votive Cloth Bib (Yodarekake, x=9..19, y=15..24) ---
    # Tied red collar ribbon with knot bow on right side of neck (x=18..20, y=15..17)
    c.hline(10, 19, 15, mapl[1])
    c.hline(10, 18, 16, red[4])
    c.px(19, 16, red[3])
    c.px(20, 17, red[2])             # ribbon tail flutter
    # Triangular/apron bright red cloth bib draping over chest (y=17..23)
    for by, bx0, bx1 in ((17, 9, 18), (18, 9, 18), (19, 10, 18), (20, 10, 17), (21, 11, 17), (22, 11, 16), (23, 12, 15)):
        c.px(bx0, by, mapl[1])
        c.px(bx1, by, mapl[0])
        for bx in range(bx0 + 1, bx1):
            c.px(bx, by, red[4] if bx <= 13 and by <= 19 else (aka[4] if bx == 14 else red[3]))
    # Tiny golden Inari grain/jewel crest embroidered in center of red bib
    c.px(13, 19, yel[5])
    c.px(14, 19, org[4])
    c.px(13, 20, cha[7])

    # --- 5) Sculpted Lupine Fox Head, Pointed Muzzle & Tall Triangular Ears (x=8..19, y=3..15) ---
    # Tall pointed ears: left ear (x=9..12, y=3..9) & right ear (x=15..18, y=3..9)
    for ex0, is_left in ((9, True), (15, False)):
        c.px(ex0 + 1, 3, stn[1])
        c.hline(ex0 + 1, ex0 + 2, 4, crm[6] if is_left else con[5])
        c.rect(ex0, 5, ex0 + 3, 8, stn[1])
        c.vline(ex0 + 1, 5, 8, crm[6] if is_left else con[5])
        c.vline(ex0 + 2, 6, 8, aka[3] if is_left else stn[3])  # subtle carved inner ear hollow

    # Angular fox cranium & cheeks (x=9..18, y=8..14)
    c.rect(9, 8, 18, 14, stn[1])
    c.rect(10, 9, 17, 13, con[5])
    c.hline(10, 16, 9, crm[6])       # sunlit brow plane
    # Narrow watchful slit guardian eyes
    c.hline(10, 11, 11, stn[0])
    c.hline(15, 16, 11, stn[0])
    # Pointed projecting 3/4 fox snout/muzzle aiming slightly forward-left (x=8..14, y=12..15)
    c.rect(8, 12, 14, 15, stn[1])
    c.rect(9, 12, 13, 14, whi[5])
    c.px(8, 13, stn[0])              # sharp carved nose tip
    # Sacred rolled scroll / key held in fox's mouth (x=7..13, y=14..15)
    c.px(7, 14, cha[7])
    c.px(8, 14, whi[6])
    c.px(12, 14, whi[6])
    c.px(13, 14, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-shr-lion (2x3 = 32x48, Class A)
# 신사 입구 화강암 고마이누(해태/사자) 석상
# Weathered carved granite komainu shrine guardian lion perched on a mossy stone base.
# ---------------------------------------------------------------------------
def make_shr_lion() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    pav = R["pavement"]
    con = R["concrete"]
    whi = R["white"]
    cha = R["cha"]
    asp = R["asphalt"]

    # --- 1) Ground Shadow & Rugged Mossy Granite Pedestal (x=4..27, y=31..45) ---
    c.rect(4, 44, 27, 45, asp[0])
    c.hline(6, 25, 46, asp[1])

    # Heavy chamfered lower granite base (x=4..27, y=39..44)
    c.rect(4, 39, 27, 44, stn[0])
    c.hline(5, 26, 39, stn[4])
    c.rect(5, 40, 26, 43, pav[2])
    c.rect(5, 40, 14, 42, stn[3])
    # Carved lotus-panel waist (x=7..24, y=35..38)
    c.rect(7, 35, 24, 38, stn[0])
    c.rect(8, 36, 23, 38, pav[2])
    for lx in (10, 14, 18, 21):
        c.vline(lx, 36, 37, stn[4])
    # Upper 3/4 pedestal platform slab (x=5..26, y=31..35)
    c.rect(5, 31, 26, 35, stn[0])
    c.rect(6, 32, 25, 33, stn[4])
    c.hline(6, 21, 32, stn[5])       # sunlit 3/4 top face
    c.hline(6, 25, 34, pav[3])

    # Multi-lobed moss puffs growing over weathered stone pedestal
    paint_moss_cluster(c, 7, 34, [(0, 0, 2.2, 1.3), (3, 1, 1.6, 1.0)])
    paint_moss_cluster(c, 24, 41, [(0, 0, 2.3, 1.6), (-3, 1, 1.9, 1.2), (0, -2, 1.4, 1.2)])

    # --- 2) Tightly Curled Flame-Scroll Tail & Muscular Lion Hindquarters (x=17..26, y=15..32) ---
    # Ornate comma-curled carved stone tail rising behind right haunch (x=21..26, y=15..27)
    c.ellipse(23.5, 20.5, 2.8, 5.2, stn[0])
    c.ellipse(23.3, 20.5, 1.9, 4.2, pav[4])
    # Spiral curl volute on tail
    c.px(23, 16, stn[6])
    c.px(24, 16, stn[5])
    c.px(24, 19, stn[1])
    c.px(23, 20, stn[5])
    c.px(24, 23, stn[1])

    # Muscular seated hindquarters (x=16..23, y=22..32)
    c.ellipse(19.5, 27.0, 3.8, 4.5, stn[0])
    c.ellipse(19.2, 26.8, 2.9, 3.6, pav[3])
    c.px(19, 25, stn[5])             # carved hip-curl highlight
    c.px(20, 26, stn[1])
    c.rect(18, 30, 23, 32, stn[0])
    c.hline(19, 22, 31, pav[4])

    # --- 3) Broad Muscular Chest, Braced Lion Forelegs & Carved Temari Stone Ball (x=7..21, y=17..32) ---
    # Barrel chest & swirling shoulder mane curls
    c.rect(9, 17, 20, 28, stn[0])
    c.rect(10, 18, 19, 27, pav[3])
    c.rect(10, 18, 15, 24, stn[4])

    # Right foreleg planted firmly (x=16..19, y=23..32)
    c.rect(16, 23, 19, 32, stn[0])
    c.vline(17, 24, 31, stn[4])
    c.vline(18, 24, 31, pav[2])
    c.hline(16, 18, 31, stn[5])      # thick lion claws

    # Carved openwork stone brocade ball (temari) under raised left paw (x=7..12, y=27..32)
    c.ellipse(9.5, 29.5, 2.8, 2.5, stn[0])
    c.ellipse(9.5, 29.5, 2.0, 1.7, stn[4])
    c.px(9, 28, stn[6])
    c.px(10, 30, stn[1])
    # Left muscular foreleg resting atop the carved stone ball (x=9..13, y=22..28)
    c.rect(9, 22, 13, 28, stn[0])
    c.vline(10, 23, 27, stn[5])
    c.vline(11, 23, 27, pav[3])
    c.hline(9, 11, 27, stn[6])       # paw gripping top of ball

    # --- 4) Fierce Broad Roaring Komainu Head & Swirling Curly Stone Mane (x=7..22, y=5..19) ---
    # Voluminous curly stone mane framing head & shoulders ( spiral curls with top-left light + dark recesses )
    mane_curls = [
        (9, 7), (12, 6), (15, 6), (18, 7),
        (8, 10), (20, 10), (8, 14), (20, 14),
        (11, 18), (14, 19), (18, 18),
    ]
    for mcx, mcy in mane_curls:
        c.ellipse(mcx, mcy, 2.1, 1.9, stn[0])
        c.px(mcx - 1, mcy - 1, stn[5])
        c.px(mcx, mcy - 1, stn[6] if mcx < 16 else stn[4])
        c.px(mcx, mcy, pav[3])
        c.px(mcx + 1, mcy + 1, stn[1])

    # Swept guardian ears at upper corners (x=7..9, x=20..22, y=7..9)
    c.rect(7, 7, 8, 9, stn[0])
    c.px(7, 8, stn[5])
    c.rect(20, 7, 21, 9, stn[0])
    c.px(20, 8, pav[3])

    # Broad fierce lion-dog face (x=9..19, y=8..17)
    c.rect(9, 8, 19, 17, stn[0])
    c.rect(10, 9, 18, 16, pav[4])
    # Heavy furrowed guardian eyebrows (y=9..10)
    c.hline(10, 13, 9, stn[6])
    c.hline(15, 18, 9, stn[5])
    # Bulging fierce round guardian eyes (x=11, x=16, y=10..11)
    c.rect(10, 10, 12, 11, stn[0])
    c.px(11, 10, whi[5])             # gleaming stone eye pupil highlight
    c.px(14, 10, stn[5])             # central forehead curl / horn nub
    c.rect(16, 10, 18, 11, stn[0])
    c.px(16, 10, whi[5])

    # Wide snub lion nose (x=12..16, y=12..13)
    c.rect(12, 12, 16, 13, stn[5])
    c.px(13, 12, con[6])
    c.px(12, 13, stn[1])
    c.px(16, 13, stn[1])

    # Open roaring A-gyo mouth cavity with carved stone fangs (x=10..18, y=14..16)
    c.rect(11, 14, 17, 16, stn[0])
    c.px(11, 14, whi[5])             # upper left fang
    c.px(17, 14, whi[4])             # upper right fang
    c.px(11, 16, whi[4])             # lower left fang
    c.px(17, 16, whi[4])             # lower right fang
    c.hline(13, 15, 15, cha[4])      # weathered stone tongue inside mouth
    c.hline(11, 17, 17, stn[4])      # heavy carved chin

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-shr-cnt (4x2 = 64x32, Class A)
# 부적(오마모리)·주인장 수여소(사무쇼) 창구
# Tidy timber shrine office counter displaying brocade omamori charms and fortune boxes.
# ---------------------------------------------------------------------------
def make_shr_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    ink = R["ink"]
    whi = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    stn = R["stone"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Stone Foundation Sill (x=3..60, y=28..30) ---
    c.rect(3, 29, 60, 30, asp[0])
    c.hline(5, 58, 31, asp[1])
    c.rect(4, 27, 59, 29, stn[1])
    c.hline(5, 58, 28, stn[4])

    # --- 2) Front Shrine Reception Knee-Wall: White Shikkui Plaster & Hinoki Lattice (y=18..27) ---
    c.rect(4, 18, 59, 27, dwd[0])
    # Shadow cast directly under overhanging hinoki counter lip (y=18)
    c.hline(5, 58, 18, dwd[1])
    # Three recessed panels framed by cedar stiles at x=5..7, 22..23, 40..41, 56..58
    for sx0, sx1 in ((5, 7), (22, 23), (40, 41), (56, 58)):
        c.rect(sx0, 18, sx1, 27, flw[3])
        c.vline(sx0, 19, 27, flw[4])
    # Left & Right bays: crisp white lime-plaster (shikkui) dado panels with lower cedar kickboard
    for bx0, bx1 in ((8, 21), (42, 55)):
        c.rect(bx0, 19, bx1, 25, whi[5])
        c.hline(bx0, bx1, 19, crm[3])
        c.hline(bx0, bx1, 20, whi[6])
        c.hline(bx0, bx1, 26, wod[3])
    # Center bay (x=24..39): vertical hinoki koshi lattice screen + small hanging "授与所" wooden plaque
    c.rect(24, 19, 39, 26, dwd[1])
    for lx in range(25, 39, 2):
        c.vline(lx, 19, 26, ced[4])
    c.rect(29, 20, 34, 25, ced[6])
    c.frame(29, 20, 34, 25, dwd[2])
    c.vline(31, 21, 24, ink[0])
    c.vline(32, 21, 23, ink[1])

    # --- 3) Rear Booth Posts, Overhead Beam & Indigo-White Shrine Makumaku Curtain (y=1..11) ---
    # Rear dark interior backdrop behind counter items so bright charms & arrows pop cleanly!
    c.rect(7, 5, 56, 11, dwd[0])
    c.rect(8, 6, 55, 10, dwd[1])

    # Corner hinoki posts rising to support the counter window eave (x=4..7, x=56..59, y=2..11)
    for px0 in (4, 56):
        c.rect(px0, 2, px0 + 3, 11, dwd[0])
        c.vline(px0 + 1, 2, 11, flw[4])
        c.vline(px0 + 2, 2, 11, ced[3])

    # Top header beam (y=1..2) & formal purple/indigo shrine valence curtain (makumaku, y=2..6)
    c.hline(3, 60, 1, dwd[0])
    c.hline(4, 59, 2, ced[5])
    # Scalloped indigo shrine curtain with white vertical stripes & golden shrine crests
    for x in range(8, 56):
        drape_b = 6 if ((x - 8) // 8) % 2 == 0 else 5
        for y in range(3, drape_b + 1):
            if x % 12 in (5, 6):
                col = whi[5] if y < drape_b else crm[3]
            else:
                col = nav[3] if y == 3 else (nav[2] if y == 4 else nav[1])
            c.px(x, y, col)
        c.px(x, drape_b + 1, kur[0])
    # Three tiny golden Mitsudomoe shrine crests along the indigo curtain panels
    for mcx in (17, 31, 46):
        c.px(mcx, 4, yel[5])
        c.px(mcx + 1, 4, cha[6])
        c.px(mcx, 5, org[4])

    # --- 4) Wide Polished 3/4 Hinoki Counter Tabletop (x=2..61, y=10..17) ---
    c.rect(2, 10, 61, 17, dwd[0])
    c.rect(3, 11, 60, 15, flw[4])
    c.hline(3, 58, 11, ced[6])       # sunlit rear-top bevel
    # Subtle clean cypress plank seam at y=13
    c.hline(4, 59, 13, flw[3])
    c.hline(3, 60, 16, ced[6])       # crisp sunlit front counter arris
    c.hline(3, 60, 17, flw[2])       # front thickness of counter slab

    # --- 5) Displayed Shrine Goods on 3/4 Counter: Omamori Tray, Goshuin Book, Omikuji Box & Hamaya ---
    # (A) Left (x=7..25, y=8..15): Tiered wooden tray filled with 2 rows of colorful brocade Omamori pouches!
    c.rect(7, 8, 25, 15, wod[1])
    c.rect(8, 9, 24, 14, dwd[2])
    c.hline(7, 25, 15, flw[3])
    omamori_cols = [
        (red[4], red[2]),      # crimson luck charm
        (blu[4], nav[2]),      # indigo academic charm
        (yel[5], org[4]),      # golden wealth charm
        (pnk[4], pnk[2]),      # sakura love/matchmaking charm
        (tel[4], tel[2]),      # emerald health charm
    ]
    for row_off, oy in enumerate((8, 11)):
        for idx, (c_hi, c_lo) in enumerate(omamori_cols):
            ox = 9 + idx * 3
            # Miniature brocade pouch (2x3px) with white/gold top knot tie!
            c.px(ox, oy, whi[6] if (idx + row_off) % 2 == 0 else yel[5])
            c.px(ox + 1, oy, c_hi)
            c.px(ox, oy + 1, c_hi)
            c.px(ox + 1, oy + 1, c_lo)
            c.px(ox, oy + 2, c_lo)
            c.px(ox + 1, oy + 2, dwd[1])

    # (B) Center (x=27..39, y=10..15): Open Goshuincho Stamp Book + Inkstone & Brush!
    # Open white accordion pages (x=28..35, y=11..15) on red-gold brocade cover
    c.rect(27, 11, 36, 15, red[2])
    c.rect(28, 11, 35, 14, whi[6])
    c.vline(31, 11, 14, crm[3])      # center book fold
    # Vermilion shrine stamp seal + black brush calligraphy on open pages!
    c.rect(29, 12, 30, 13, red[3])   # red vermilion seal stamp left page
    c.px(33, 12, red[4])             # red seal stamp right page
    c.vline(30, 11, 13, ink[1])
    c.vline(34, 11, 13, ink[0])
    # Black suzuri inkstone & resting calligraphy brush on right of book (x=37..39, y=11..15)
    c.rect(37, 12, 39, 15, kur[1])
    c.px(38, 13, kur[0])
    c.line(37, 10, 39, 14, cha[6])   # bamboo brush handle resting across inkstone

    # (C) Right (x=42..57, y=6..15): Hexagonal Omikuji Shaker Cylinder, Fortune Drawer Box & White Hamaya Arrows!
    # Wooden omikuji fortune drawer box (x=42..48, y=8..14)
    c.rect(42, 8, 48, 14, dwd[1])
    c.hline(43, 47, 8, ced[5])
    for dy in (10, 12):
        c.hline(43, 47, dy, flw[4])
        c.px(44, dy, cha[7])
        c.px(46, dy, cha[7])
    # Upright hexagonal wooden omikuji shaking cylinder (x=49..51, y=9..15)
    c.rect(49, 9, 51, 15, dwd[1])
    c.vline(50, 9, 14, yel[4])
    c.px(50, 9, cha[7])
    # White ceramic stand holding 2 sacred feathered Hamaya ritual arrows (x=52..57, y=5..15)
    c.rect(53, 11, 56, 15, crm[3])
    c.vline(54, 11, 14, whi[6])
    c.vline(55, 11, 14, crm[5])
    # Two diagonal white-fletched sacred arrows with red shafts & golden bells
    c.line(52, 6, 54, 11, red[3])
    c.px(52, 5, whi[6])
    c.px(53, 5, whi[6])
    c.px(52, 6, whi[5])
    c.px(53, 8, yel[5])              # tiny gold suzu charm on arrow
    c.line(57, 6, 55, 11, red[3])
    c.px(57, 5, whi[6])
    c.px(56, 5, whi[5])
    c.px(56, 8, cha[7])

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-shr-lnt (2x3 = 32x48, Class A)
# 신사 참배로 화강암 대형 이시도로 석등롱
# Tall mossy carved granite shrine lantern glowing warmly with inner oil-lamp flame.
# ---------------------------------------------------------------------------
def make_shr_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    pav = R["pavement"]
    con = R["concrete"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Hexagonal Carved Granite Base (Kiso, x=6..25, y=35..45) ---
    c.ellipse(15.5, 44.8, 10.5, 2.2, asp[0])
    c.hline(8, 23, 46, asp[1])

    # Lower broad granite plinth slab (x=6..25, y=39..44)
    c.rect(6, 39, 25, 44, stn[0])
    c.hline(7, 24, 39, stn[5])       # 3/4 top rim of base slab
    c.rect(7, 40, 24, 43, stn[3])
    c.rect(7, 40, 14, 43, stn[4])    # sunlit left facet
    c.rect(19, 40, 24, 43, stn[2])   # shaded right facet

    # Inverted lotus-petal collar (kaeribana, x=9..22, y=35..38)
    c.rect(9, 35, 22, 38, stn[0])
    c.hline(10, 21, 35, stn[5])
    for lx in range(10, 22):
        c.px(lx, 36, stn[5] if lx % 2 == 0 and lx < 18 else stn[3])
        c.px(lx, 37, stn[3] if lx < 16 else stn[2])
    c.hline(9, 22, 38, stn[1])

    # --- 2) Cylindrical Carved Granite Shaft (Sao) & Nodal Ring (Fushi, x=11..20, y=22..35) ---
    for y in range(22, 35):
        in_eave_shd = (y <= 23)
        c.px(11, y, stn[0])
        c.px(12, y, stn[3] if in_eave_shd else stn[4])
        c.px(13, y, stn[4] if in_eave_shd else stn[5])
        c.px(14, y, stn[3] if in_eave_shd else con[5])
        c.px(15, y, stn[3])
        c.px(16, y, stn[2])
        c.px(17, y, pav[2])
        c.px(18, y, stn[1])
        c.px(19, y, stn[1])
        c.px(20, y, stn[0])

    # Projecting central carved ring (fushi) around shaft at y=28..29
    c.rect(10, 28, 21, 29, stn[0])
    c.hline(11, 18, 28, stn[5])
    c.hline(11, 20, 29, stn[2])

    # --- 3) Flared Lotus Platform (Chudai, x=7..24, y=18..22) ---
    c.rect(8, 20, 23, 22, stn[0])
    c.hline(9, 22, 21, stn[3])
    c.rect(7, 18, 24, 20, stn[0])
    c.hline(8, 23, 18, stn[5])
    # Warm golden lantern glow spilling onto the top ledge of the chudai!
    c.hline(11, 20, 18, cha[7])
    c.hline(12, 19, 19, org[4])
    c.hline(8, 11, 19, stn[4])
    c.hline(20, 23, 19, stn[2])

    # --- 4) Glowing Fire-Box Chamber (Hibukuro, x=9..22, y=11..18) ---
    c.rect(9, 11, 22, 18, stn[0])
    # Left & right carved stone corner pillars of fire-box
    c.vline(10, 11, 17, stn[4])
    c.vline(11, 11, 17, stn[3])
    c.vline(20, 11, 17, stn[2])
    c.vline(21, 11, 17, stn[1])

    # Warm luminous amber-gold inner window (x=12..19, y=12..17) with wooden lattice & dancing flame!
    c.rect(12, 12, 19, 17, org[3])
    c.rect(13, 12, 18, 16, org[4])
    c.rect(14, 13, 17, 16, org[5])
    # Bright oil-lamp wick & flickering flame core in center
    c.hline(14, 17, 17, stn[1])      # tiny iron saucer inside chamber
    c.px(15, 16, red[3])
    c.px(16, 16, org[5])
    c.px(15, 14, whi[6])             # hottest white-gold flame core
    c.px(16, 14, yel[5])
    c.px(15, 15, yel[5])
    c.px(16, 15, yel[5])
    c.px(15, 13, yel[5])
    # Delicate stone/wood lattice mullion bar across upper window
    c.hline(12, 19, 12, cha[5])

    # --- 5) Sweeping Hexagonal Stone Umbrella Roof (Kasa) & Hoju Finial (x=4..27, y=1..11) ---
    # 3/4 sloped hexagonal stone cap from collar (x=12..19, y=5) flaring out to eave scrolls (x=4..27, y=10)
    for y in range(5, 11):
        t = (y - 5) / 5.0
        xl = int(round(12 - 7 * t))
        xr = int(round(19 + 7 * t))
        c.px(xl, y, stn[0])
        c.px(xr, y, stn[0])
        for x in range(xl + 1, xr):
            if x < 14:
                col = stn[5] if (x + y) % 3 != 0 else con[6]   # sunlit left facet
            elif x <= 18:
                col = stn[4] if y < 9 else stn[5]              # front-facing facet
            else:
                col = stn[2] if x < xr - 2 else stn[1]         # shaded right facet
            c.px(x, y, col)

    # Hip rib lines dividing the 3 visible hexagonal roof facets
    c.line(13, 5, 9, 10, con[6])
    c.line(18, 5, 22, 10, stn[3])

    # Upturned Warabite scroll curls at outer roof wingtips (x=4..5, x=26..27, y=8..10)
    c.px(4, 9, stn[5])
    c.px(4, 10, stn[0])
    c.px(5, 8, con[6])
    c.px(27, 9, stn[2])
    c.px(27, 10, stn[0])
    c.px(26, 8, stn[3])
    # Crisp bottom drip shadow under kasa eave (y=11)
    c.hline(5, 26, 11, stn[0])
    c.hline(7, 23, 10, stn[4])

    # Sacred Hoju lotus-bud finial crowning the apex (x=13..18, y=1..5)
    c.hline(13, 18, 5, stn[1])
    c.hline(13, 18, 4, stn[4])
    c.rect(14, 2, 17, 3, stn[4])
    c.px(14, 2, con[6])
    c.px(15, 2, whi[5])              # top-left finial highlight
    c.px(15, 1, stn[5])
    c.px(16, 1, stn[2])

    # Velvet green moss clusters settled naturally on stone roof slope & base plinth!
    paint_moss_cluster(c, 10, 8, [(0, 0, 2.2, 1.2), (2, 1, 1.5, 1.0)])
    paint_moss_cluster(c, 9, 41, [(0, 0, 2.1, 1.5), (3, 1, 1.7, 1.1)])
    paint_moss_cluster(c, 22, 42, [(0, 0, 1.8, 1.3)])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-shr-path (4x2 = 64x32, Class C, decal=True)
# 신사 참배로 자갈·중앙 화강암 판석길(바닥)
# Walkable raked shrine gravel path centered with clean pale granite paving stones.
# ---------------------------------------------------------------------------
def make_shr_path() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    kin = R["kinari"]
    cwh = R["coolwhite"]
    whi = R["white"]
    mos = R["moss"]

    # Class C walkable decal: NO drop shadow, seamless horizontal tiling x=0..63,
    # organic irregular gravel outer edges along y=1..2 and y=29..30.
    for x in range(64):
        # Periodic modulo-64 edge wave so horizontal tiling at x=0 / x=63 matches seamlessly!
        top_y = 1 if ((x * 5 + 3) % 16) in (2, 3, 4, 9, 10, 14) else 2
        bot_y = 30 if ((x * 7 + 5) % 16) in (1, 2, 6, 7, 8, 13) else 29

        # --- 1) Upper & Lower Raked White-Grey Shrine Gravel Borders (Tamajari) ---
        for y in range(top_y, 7):
            h = (x * 17 + y * 31) % 13
            if y == top_y:
                col = flg[2] if h % 2 == 0 else stn[3]
            elif y % 2 == 0:
                # Subtle horizontal rake ridge in pale shrine gravel
                col = kin[4] if h < 5 else (con[5] if h < 10 else stn[4])
            else:
                # Rake furrow pebble shadow
                col = stn[3] if h < 6 else (kin[2] if h < 11 else flg[3])
            c.px(x, y, col)

        for y in range(25, bot_y + 1):
            h = (x * 19 + y * 29 + 7) % 13
            if y == bot_y:
                col = flg[2] if h % 2 == 0 else stn[2]
            elif y % 2 == 1:
                col = kin[4] if h < 5 else (con[5] if h < 10 else stn[4])
            else:
                col = stn[3] if h < 6 else (kin[2] if h < 11 else flg[3])
            c.px(x, y, col)

    # --- 2) Chiseled Dark Granite Border Curbstones (Kazura-ishi, y=7..8 and y=23..24) ---
    # 16px-repeating cut curbstones seamlessly tiled across x=0..63
    for cy0 in (7, 23):
        for x in range(64):
            if x % 16 == 0:
                c.px(x, cy0, flg[1])
                c.px(x, cy0 + 1, flg[0])
            else:
                c.px(x, cy0, stn[4] if (x % 16) < 13 else stn[3])
                c.px(x, cy0 + 1, flg[2])

    # --- 3) Central Ceremonial Pale-Granite Ashlar Paving Walkway (Shikishi, y=9..22, x=0..63) ---
    # Fill mortar bed
    c.rect(0, 9, 63, 22, flg[1])

    # Traditional Japanese staggered rectangular cut-granite ashlar bond (repeating cleanly modulo 64!)
    # Row A: y=9..13 (height 5), joints at x = 0, 16, 32, 48
    # Row B: y=14..18 (height 5), staggered joints at x = 8, 24, 40, 56 (wraps 56..63 + 0..7 seamlessly!)
    # Row C: y=19..22 (height 4), staggered joints at x = 4, 20, 36, 52 (wraps 52..63 + 0..3 seamlessly!)
    def fill_slab(xs: list[int], y0: int, y1: int, tone_bias: int) -> None:
        n = len(xs)
        for idx, x in enumerate(xs):
            for y in range(y0, y1 + 1):
                is_top = (y == y0)
                is_left = (idx == 0)
                is_bot = (y == y1)
                is_right = (idx == n - 1)
                speck = (x * 11 + y * 23 + tone_bias) % 17
                if is_top or is_left:
                    col = whi[5] if (is_top and idx < n - 2) else con[6]
                elif is_bot or is_right:
                    col = stn[4] if tone_bias % 2 == 0 else con[4]
                else:
                    if speck == 0:
                        col = whi[5]
                    elif speck in (1, 2):
                        col = stn[4]
                    else:
                        col = cwh[4] if tone_bias % 2 == 0 else con[5]
                c.px(x, y, col)

    # Row A slabs: [1..15], [17..31], [33..47], [49..63]
    for s_idx, x_start in enumerate((0, 16, 32, 48)):
        xs = [(x_start + k) % 64 for k in range(1, 16)]
        fill_slab(xs, 9, 13, s_idx)

    # Row B slabs (seamlessly wrapping across x=63->0): joints at 8, 24, 40, 56
    for s_idx, x_start in enumerate((8, 24, 40, 56)):
        xs = [(x_start + k) % 64 for k in range(1, 16)]
        fill_slab(xs, 15, 18, s_idx + 1)

    # Row C slabs (seamlessly wrapping across x=63->0): joints at 4, 20, 36, 52
    for s_idx, x_start in enumerate((4, 20, 36, 52)):
        xs = [(x_start + k) % 64 for k in range(1, 16)]
        fill_slab(xs, 20, 22, s_idx)

    # Subtle tiny moss flecks tucked into a few curbstone & flagstone mortar corners
    for mx, my in ((15, 8), (16, 9), (39, 14), (40, 14), (52, 22), (20, 23), (21, 23)):
        c.px(mx, my, mos[3] if (mx + my) % 2 == 0 else mos[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-shr-tori", 4, 4, "Class A", make_shr_tori),
    ("se-w03-shr-box", 3, 2, "Class A", make_shr_box),
    ("se-w03-shr-chz", 4, 3, "Class A", make_shr_chz),
    ("se-w03-shr-ema", 3, 3, "Class A", make_shr_ema),
    ("se-w03-shr-miku", 3, 2, "Class A", make_shr_miku),
    ("se-w03-shr-fox", 2, 3, "Class A", make_shr_fox),
    ("se-w03-shr-lion", 2, 3, "Class A", make_shr_lion),
    ("se-w03-shr-cnt", 4, 2, "Class A", make_shr_cnt),
    ("se-w03-shr-lnt", 2, 3, "Class A", make_shr_lnt),
    ("se-w03-shr-path", 4, 2, "Class C (decal)", make_shr_path),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 320
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b01 Shinto Shrine & Torii (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
