#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b06.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b06
Title: 오컬트 서점·골동품점·퇴마 사무소 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult paranormal detective office RPG top-down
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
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
# 1. oz-w02-occ-desk — 48x32px (3x2, Class A)
# 퇴마사·탐정 사건 파일·부적 집무 책상 — Cluttered mahogany investigator desk
# piled with red-string case files, lamp, and charms.
# ---------------------------------------------------------------------------
def make_occ_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    mpl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    mid = R["midori"]
    grn = R["green"]
    kur = R["kuro"]
    stl = R["steel"]

    # Grounded contact shadow beneath twin drawer pedestals & kneehole
    c.hline(3, 44, 30, ink[0])
    c.rect(2, 28, 16, 29, ink[0])
    c.rect(31, 28, 45, 29, ink[0])
    c.hline(17, 30, 28, kur[0])

    # Deep kneehole recess (x=16..31, y=17..27)
    c.rect(16, 17, 31, 27, dwd[0])
    c.rect(17, 18, 30, 25, dwd[1])
    c.hline(17, 30, 18, ink[0])  # cast shadow under center drawer
    c.vline(17, 18, 26, dwd[0])  # inner pedestal wall shadows
    c.vline(30, 18, 26, dwd[2])

    # Left & Right Mahogany Pedestals (Front vertical face y=17..28)
    for px0, px1 in ((3, 16), (31, 44)):
        c.rect(px0, 17, px1, 28, dwd[0])
        c.rect(px0 + 1, 17, px1 - 1, 27, mpl[1])
        # Vertical bevel pilasters
        c.vline(px0 + 1, 17, 27, mpl[2])
        c.vline(px1 - 1, 17, 27, dwd[2])
        # 3 drawer faces per pedestal
        for dy in (18, 21, 24):
            c.rect(px0 + 2, dy, px1 - 2, dy + 1, mpl[2])
            c.hline(px0 + 2, px1 - 2, dy, aka[3])
            c.hline(px0 + 2, px1 - 2, dy + 2, dwd[1])
            # Brass pull hardware
            mx = (px0 + px1) // 2
            c.px(mx - 1, dy + 1, cha[5])
            c.px(mx, dy + 1, cha[7])
        # Carved bracket feet at y=28..29
        c.rect(px0 + 1, 28, px0 + 3, 29, mpl[1])
        c.px(px0 + 1, 28, aka[2])
        c.rect(px1 - 3, 28, px1 - 1, 29, mpl[1])

    # Top-right drawer slightly ajar with a yellow sealing talisman peeking out!
    c.rect(33, 18, 42, 20, dwd[0])
    c.rect(33, 19, 42, 20, mpl[3])
    c.px(37, 20, cha[7])
    c.px(38, 20, cha[6])
    # Talisman strip hanging from ajar drawer
    c.vline(40, 18, 22, cha[7])
    c.vline(41, 18, 21, cha[6])
    c.px(40, 19, red[2])
    c.px(40, 21, red[3])

    # Center lap drawer under desktop apron (x=17..30, y=17..19)
    c.rect(17, 17, 30, 19, mpl[1])
    c.hline(17, 30, 17, mpl[2])
    c.hline(17, 30, 19, dwd[0])
    c.px(23, 18, cha[7])  # brass keyhole escutcheon
    c.px(24, 18, cha[5])

    # --- 3/4 Mahogany Desktop Plane (x=2..45, y=5..16) ---
    c.rect(2, 5, 45, 16, dwd[0])
    c.rect(3, 6, 44, 14, mpl[2])
    # Woodgrain polish & warm top-left lamp falloff on mahogany
    for y in range(6, 15):
        for x in range(3, 45):
            if (x + y * 3) % 7 == 0:
                c.px(x, y, mpl[3])
            elif (x * 2 + y) % 11 == 0:
                c.px(x, y, mpl[1])
    # Warm pool of amber light on left desktop around banker's lamp
    c.ellipse(12.5, 10.0, 7.5, 3.8, aka[3])
    c.ellipse(12.5, 10.0, 5.0, 2.5, aka[4])

    # Beveled front desktop molding overhang (y=15..16)
    c.hline(3, 44, 5, aka[3])
    c.hline(3, 44, 15, aka[4])
    c.hline(3, 44, 16, mpl[1])
    c.hline(2, 45, 17, dwd[0])

    # Dark green leather desk blotter pad in center (x=14..33, y=7..13)
    c.rect(14, 7, 33, 13, dwd[1])
    c.rect(15, 8, 32, 12, mid[2])
    c.hline(15, 32, 8, mid[3])
    # Leather corner pockets in mahogany/gold
    for cx0, cy0 in ((15, 8), (31, 8), (15, 12), (31, 12)):
        c.px(cx0, cy0, cha[5])

    # --- Cluttered Occult Investigator Props on Desktop ---
    # 1) Emerald & Brass Banker's Lamp on top-left (x=5..12, y=2..11)
    c.ellipse(8.5, 10.5, 2.6, 1.4, dwd[0])
    c.hline(7, 10, 10, cha[6])
    c.px(8, 10, cha[7])
    c.vline(8, 5, 9, cha[6])
    c.vline(9, 6, 9, cha[4])
    # Glowing green glass banker's shade (x=5..12, y=2..5)
    c.rect(5, 2, 12, 5, ink[0])
    c.rect(6, 3, 11, 4, grn[3])
    c.hline(6, 10, 3, grn[5])
    c.px(7, 3, crm[6])  # specular glass glint
    # Warm bulb glow spilling beneath shade
    c.hline(6, 11, 5, cha[7])
    c.hline(7, 10, 6, aka[7])

    # 2) Stacked Manila Case Files tied with Red String (x=16..27, y=7..13)
    # Bottom open case folder
    c.rect(16, 8, 25, 12, yel[3])
    c.rect(17, 8, 24, 11, crm[5])
    c.hline(18, 22, 9, stl[2])   # typed investigation lines
    c.hline(18, 23, 10, stl[3])
    c.rect(22, 8, 24, 9, kur[2])  # clipped black-and-white spirit photo
    c.px(23, 8, crm[5])
    # Angled manila folder on right with red string tie
    c.rect(24, 9, 31, 13, cha[5])
    c.hline(24, 30, 9, cha[6])
    c.hline(24, 31, 11, red[2])  # red string wrap
    c.px(27, 11, red[4])         # figure-8 string clasp knot
    c.px(28, 12, red[3])

    # 3) Yellow Korean Exorcism Talismans (부적) scattered on desk & overhang
    # Talisman 1 on left near lamp
    c.rect(11, 11, 13, 14, cha[7])
    c.px(12, 12, red[2])
    c.px(12, 13, red[3])
    # Talisman 2 draped slightly over front desk lip (x=19..21, y=13..16)
    c.rect(19, 13, 21, 16, cha[7])
    c.vline(21, 13, 16, cha[6])
    c.px(20, 14, red[2])
    c.px(20, 15, red[3])

    # 4) Vintage Black Rotary Phone & Brass Bell / Coffee Mug on Right (x=34..43)
    # Rotary phone (x=35..41, y=6..10)
    c.rect(35, 6, 41, 10, ink[0])
    c.rect(36, 7, 40, 9, kur[2])
    c.hline(35, 41, 6, kur[3])  # handset across cradle
    c.px(36, 6, kur[5])
    c.px(38, 8, crm[5])         # white rotary dial face
    c.px(39, 8, stl[4])
    # White porcelain coffee mug + dark coffee & brass handbell (x=34..43, y=11..14)
    c.rect(40, 11, 42, 13, crm[5])
    c.px(41, 11, dwd[2])        # black coffee inside
    c.px(43, 12, crm[3])        # mug handle
    # Ritual brass exorcist bell
    c.px(35, 12, cha[7])
    c.hline(34, 36, 13, cha[6])
    c.px(36, 13, cha[4])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-occ-shelf — 48x48px (3x3, Class A)
# 금서·고서적·무속 연구서 4단 책장 — Dark timber bookcase crammed with leather
# grimoires, scrolls, and occult journals.
# ---------------------------------------------------------------------------
def make_occ_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    mpl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    nav = R["navy"]
    til = R["tile"]
    mid = R["midori"]
    brk = R["brick"]
    stl = R["steel"]
    gls = R["glass"]
    kur = R["kuro"]

    # Grounded base shadow (y=45..47)
    c.hline(3, 44, 47, ink[0])
    c.rect(2, 45, 45, 46, ink[0])

    # Main Bookcase Outer Silhouette (x=3..44, y=3..45)
    c.rect(3, 3, 44, 45, dwd[0])

    # 3/4 Top Plane of Bookcase Crown (x=3..44, y=3..8)
    c.rect(4, 4, 43, 7, wod[3])
    c.hline(4, 43, 4, wod[4])
    c.hline(4, 43, 7, wod[2])
    # Moulded cornice front lip (y=8..9)
    c.hline(3, 44, 8, wod[4])
    c.hline(3, 44, 9, dwd[2])

    # Clutter on top of bookcase: rolled scroll bundles, skull/incense & stacked tome
    # Flat leather tome stack on top-left (x=7..15, y=2..6)
    c.rect(7, 3, 15, 6, dwd[0])
    c.rect(8, 3, 14, 4, mpl[3])
    c.hline(8, 14, 5, crm[4])  # book pages edge
    # Pale ritual skull / porcelain jar in top-center (x=20..24, y=1..6)
    c.rect(20, 2, 24, 6, ink[0])
    c.rect(21, 2, 23, 5, crm[4])
    c.px(21, 2, crm[6])
    c.px(21, 4, ink[0])        # eye sockets
    c.px(23, 4, ink[0])
    # Rolled scroll cases on top-right (x=31..40, y=2..6)
    c.rect(31, 3, 40, 6, dwd[0])
    c.hline(32, 39, 4, cha[5])
    c.hline(32, 39, 5, cha[3])
    c.px(32, 4, crm[5])        # scroll end cap
    c.px(35, 4, red[2])        # red silk tie

    # Side Stiles & Central Vertical Divider Post (y=10..43)
    c.rect(4, 10, 5, 43, wod[2])
    c.vline(4, 10, 43, wod[3])
    c.rect(42, 10, 43, 43, wod[1])
    c.vline(42, 10, 43, wod[2])
    c.rect(23, 10, 24, 43, wod[2])
    c.vline(23, 10, 43, wod[3])

    # Plinth Base Apron & Carved Feet (y=43..45)
    c.hline(4, 43, 43, wod[3])
    c.rect(4, 44, 43, 45, dwd[2])
    c.rect(8, 45, 39, 45, ink[0])  # kick cutout shadow

    # 4 Deep Recessed Shelf Cavities:
    # Shelf 1: y=10..16 (plank y=17..18)
    # Shelf 2: y=19..25 (plank y=26..27)
    # Shelf 3: y=28..34 (plank y=35..36)
    # Shelf 4: y=37..42
    shelf_spans = [(10, 16, 17), (19, 25, 26), (28, 34, 35), (37, 42, None)]
    book_palettes = [
        (mpl[2], mpl[4], cha[6]),
        (nav[1], nav[3], cha[7]),
        (mid[1], mid[3], crm[4]),
        (brk[1], brk[3], cha[6]),
        (wod[2], wod[4], cha[5]),
        (red[1], red[3], cha[7]),
        (til[1], til[3], stl[5]),
        (cha[2], cha[4], red[3]),
    ]

    for s_idx, (sy0, sy1, plank_y) in enumerate(shelf_spans):
        # Dark recessed back panel
        c.rect(6, sy0, 22, sy1, dwd[0])
        c.rect(25, sy0, 41, sy1, dwd[0])
        c.hline(6, 22, sy0, ink[0])
        c.hline(25, 41, sy0, ink[0])
        if plank_y is not None:
            c.hline(6, 41, plank_y, wod[3])
            c.hline(6, 41, plank_y + 1, dwd[2])
            c.px(23, plank_y, wod[4])

        # Populate left bay (x=6..22) and right bay (x=25..41)
        # Shelf 0 right bay has honeycomb cubbies of rolled hanji scrolls!
        if s_idx == 0:
            # Left bay: thick tall grimoires
            bx = 6
            k = 0
            while bx <= 20:
                bw = 2 if (k % 3 != 1) else 3
                if bx + bw - 1 > 22:
                    bw = 22 - bx + 1
                top_y = sy0 + 1 + (k % 2)
                c_dark, c_mid, c_trim = book_palettes[(k + s_idx * 3) % len(book_palettes)]
                c.rect(bx, top_y, bx + bw - 1, sy1, c_mid)
                c.vline(bx + bw - 1, top_y, sy1, c_dark)
                c.hline(bx, bx + bw - 1, top_y + 1, c_trim)
                if sy1 - top_y >= 4:
                    c.hline(bx, bx + bw - 1, sy1 - 1, c_trim)
                bx += bw
                k += 1
            # Right bay: cubby grid of rolled shamanic scrolls (end-on circles!)
            c.vline(33, sy0, sy1, dwd[2])
            c.hline(25, 41, sy0 + 3, dwd[2])
            scroll_Ends = [
                (26, sy0 + 1, crm[5], red[3]), (29, sy0 + 1, yel[4], cha[4]), (31, sy0 + 1, crm[4], nav[3]),
                (35, sy0 + 1, yel[5], red[2]), (38, sy0 + 1, crm[5], red[3]), (40, sy0 + 1, yel[3], cha[3]),
                (26, sy0 + 4, yel[4], red[2]), (28, sy0 + 4, crm[5], cha[5]), (31, sy0 + 4, yel[5], red[3]),
                (34, sy0 + 4, crm[4], mid[3]), (37, sy0 + 4, yel[4], red[2]), (39, sy0 + 4, crm[5], cha[4]),
            ]
            for sx, sy, pcol, ccol in scroll_Ends:
                c.rect(sx, sy, min(41, sx + 1), min(sy1, sy + 1), pcol)
                c.px(sx, sy, ccol)

        elif s_idx == 1:
            # Left bay: "금서" Forbidden Grimoires sealed behind criss-cross red string & hanging talismans!
            bx = 6
            k = 2
            while bx <= 21:
                bw = 3 if (k % 2 == 0) else 2
                if bx + bw - 1 > 22:
                    bw = 22 - bx + 1
                top_y = sy0 + 1
                c_dark, c_mid, c_trim = book_palettes[k % len(book_palettes)]
                c.rect(bx, top_y, bx + bw - 1, sy1, c_mid)
                c.vline(bx + bw - 1, top_y, sy1, c_dark)
                c.px(bx, top_y + 2, c_trim)
                bx += bw
                k += 1
            # Red sealing cord + two yellow paper talismans taped across left bay!
            c.line(6, sy0 + 2, 22, sy1 - 1, red[3])
            c.line(6, sy1 - 1, 22, sy0 + 2, red[2])
            c.rect(12, sy0 + 2, 14, sy1 + 1, cha[7])  # hanging talisman overlapping shelf lip!
            c.px(13, sy0 + 3, red[2])
            c.px(13, sy0 + 5, red[3])

            # Right bay: occult books + glowing spirit jar curio
            for bx, bw, pal_i in ((25, 3, 1), (28, 2, 5), (30, 3, 0)):
                cd, cm, ct = book_palettes[pal_i]
                c.rect(bx, sy0 + 1, bx + bw - 1, sy1, cm)
                c.vline(bx + bw - 1, sy0 + 1, sy1, cd)
                c.hline(bx, bx + bw - 1, sy0 + 2, ct)
            # Sealed spirit glass jar on right (x=35..39, y=sy0+1..sy1)
            c.rect(35, sy0 + 2, 39, sy1, gls[2])
            c.vline(36, sy0 + 2, sy1 - 1, gls[5])
            c.px(37, sy0 + 4, gls[6])  # eerie wisp inside jar
            c.hline(35, 39, sy0 + 1, red[2])  # red cloth lid seal

        else:
            # Shelves 2 & 3: Dense leather books, leaning volumes, horizontal stack of case binders
            for bay_x0, bay_x1 in ((6, 22), (25, 41)):
                if s_idx == 3 and bay_x0 == 25:
                    # Horizontal stack of bulky archival binders & wooden talisman box
                    c.rect(25, sy0 + 3, 33, sy1, nav[2])
                    c.hline(25, 33, sy0 + 4, crm[4])
                    c.rect(26, sy0 + 1, 32, sy0 + 2, mpl[3])
                    c.hline(26, 32, sy0 + 2, crm[5])
                    # Lacquered wooden box with brass clasp
                    c.rect(35, sy0 + 2, 41, sy1, dwd[2])
                    c.rect(35, sy0 + 2, 41, sy0 + 3, aka[3])
                    c.px(38, sy0 + 3, cha[7])
                else:
                    bx = bay_x0
                    k = s_idx * 5 + bay_x0
                    while bx <= bay_x1 - 1:
                        bw = 2 if (k % 3 != 0) else 3
                        if bx + bw - 1 > bay_x1:
                            bw = bay_x1 - bx + 1
                        top_y = sy0 + 1 + (k % 2)
                        cd, cm, ct = book_palettes[k % len(book_palettes)]
                        c.rect(bx, top_y, bx + bw - 1, sy1, cm)
                        c.vline(bx + bw - 1, top_y, sy1, cd)
                        c.px(bx, top_y + 1, ct)
                        if sy1 - top_y >= 4:
                            c.px(bx, sy1 - 1, ct)
                        bx += bw
                        k += 1

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-occ-board — 48x48px (3x3, Class A)
# 실종 사건·악령 추적 빨간 실 증거 보드 — Corkboard covered in grainy photos,
# newspaper clippings, and criss-crossing red yarn.
# ---------------------------------------------------------------------------
def make_occ_board() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    sol = R["soil"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    yel = R["yellow"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    nav = R["navy"]
    tea = R["teal"]

    # Grounded shadows under freestanding rolling investigation board legs (y=44..47)
    c.ellipse(9.5, 45.5, 5.5, 1.6, ink[0])
    c.ellipse(38.5, 45.5, 5.5, 1.6, ink[0])
    c.hline(10, 38, 45, kur[0])

    # Rolling Iron/Wood Trestle Stand Legs (y=35..46)
    for lx in (8, 38):
        # Vertical post
        c.rect(lx, 35, lx + 2, 44, ink[0])
        c.vline(lx + 1, 35, 43, stl[3])
        # 3/4 Stabilizer foot bar + locking caster wheels
        c.rect(lx - 3, 43, lx + 5, 45, ink[0])
        c.hline(lx - 2, lx + 4, 44, stl[2])
        c.px(lx - 2, 46, kur[1])
        c.px(lx + 4, 46, kur[1])
    # Lower horizontal crossbar shelf holding rolled blueprints & evidence box (y=40..42)
    c.rect(10, 40, 38, 42, ink[0])
    c.hline(11, 37, 41, stl[2])
    # Small evidence archive box on lower rack (x=18..27, y=37..41)
    c.rect(18, 37, 27, 41, dwd[0])
    c.rect(19, 38, 26, 40, cha[4])
    c.hline(19, 26, 37, crm[4])  # white lid
    c.hline(21, 24, 39, red[2])  # red evidence label

    # --- Main 3/4 Framed Corkboard (x=3..44, y=3..35) ---
    c.rect(3, 3, 44, 35, dwd[0])
    # Visible 3/4 top edge of oak frame (y=3..4)
    c.hline(4, 43, 3, wod[5])
    c.hline(4, 43, 4, wod[3])
    # Front oak frame bevels
    c.vline(4, 4, 33, wod[4])
    c.vline(43, 4, 33, wod[2])
    c.hline(4, 43, 33, wod[3])
    # Protruding chalk/evidence tray ledge at bottom of board (x=2..45, y=34..36)
    c.rect(2, 34, 45, 36, dwd[0])
    c.hline(3, 44, 34, wod[5])
    c.hline(3, 44, 35, wod[2])
    # Tiny items on tray: cassette tape, red yarn spool, yellow chalk
    c.rect(11, 33, 14, 34, kur[2])
    c.px(12, 33, crm[5])
    c.rect(29, 32, 31, 34, red[3])  # red yarn spool
    c.px(30, 32, red[4])
    c.hline(35, 37, 34, crm[6])     # white chalk stick

    # Textured Cork Surface (x=5..42, y=5..32)
    for y in range(5, 33):
        for x in range(5, 43):
            h = (x * 13 + y * 29) % 11
            if h < 2:
                col = cha[2]
            elif h < 7:
                col = cha[3]
            elif h < 10:
                col = org[2]
            else:
                col = cha[4]
            c.px(x, y, col)
    # Recessed inner frame shadow on top & left of cork
    c.hline(5, 42, 5, dwd[1])
    c.vline(5, 5, 32, dwd[1])

    # --- Pinned Clues, Grainy Photos, Clippings & Talismans ---
    # Clue A (Top-Left, x=7..15, y=7..14): Newspaper Clipping ("실종...")
    c.rect(7, 7, 15, 14, kin[4])
    c.hline(8, 14, 8, kur[1])   # bold headline
    c.rect(8, 10, 10, 12, stl[2])  # news photo thumbnail
    for ny in (10, 11, 13):
        c.hline(12, 14, ny, stl[3])
    c.hline(8, 11, 13, stl[3])

    # Clue B (Center-Focal, x=18..28, y=8..18): Eerie Dark Polaroid Spirit Photo!
    c.rect(18, 8, 28, 18, wht[5])
    c.rect(19, 9, 27, 15, ink[0])  # dark night hospital photo
    # Eerie pale ghost silhouette & cyan paranormal ectoplasm aura inside Polaroid
    c.vline(23, 10, 14, gls[4])
    c.vline(22, 11, 14, gls[3])
    c.vline(24, 11, 14, gls[2])
    c.px(23, 10, gls[6])           # glowing spirit face
    c.px(21, 12, tea[4])
    c.hline(20, 25, 17, stl[3])    # handwritten Polaroid caption

    # Clue C (Top-Right, x=31..40, y=7..15): Quarantine Ward Floorplan / Map
    c.rect(31, 7, 40, 15, yel[4])
    c.frame(32, 8, 39, 14, stl[3])
    c.vline(35, 8, 14, gls[4])     # blue corridor/river line
    c.hline(32, 39, 11, stl[4])
    c.frame(36, 10, 38, 12, red[3])  # red target mark on map!

    # Clue D (Bottom-Left, x=7..13, y=18..26): 2 Mugshot / Victim ID Cards
    c.rect(7, 18, 12, 24, wht[4])
    c.rect(8, 19, 11, 21, kur[2])
    c.px(9, 19, crm[4])            # tiny face
    c.hline(8, 11, 23, stl[2])

    # Clue E (Bottom-Center-Left, x=15..22, y=21..29): Handwritten Occult Sigil Note
    c.rect(15, 21, 22, 29, crm[5])
    c.ellipse_ring(18.5, 25.0, 2.5, 2.5, 1.3, 1.3, red[2])  # drawn blood pentagram/ward circle
    c.px(18, 25, red[3])

    # Clue F (Bottom-Center-Right, x=25..32, y=21..28): Grainy CCTV Printout
    c.rect(25, 21, 32, 28, kin[3])
    c.rect(26, 22, 31, 26, kur[1])
    c.px(28, 23, gls[5])
    c.hline(27, 29, 24, stl[4])

    # Clue G (Bottom-Right, x=35..39, y=19..28): Yellow Korean Sealing Talisman pinned to board
    c.rect(35, 19, 39, 28, cha[7])
    c.vline(39, 19, 28, cha[6])
    for ty in (21, 23, 25, 27):
        c.hline(36, 38, ty, red[2])
    c.px(37, 22, red[3])
    c.px(37, 26, red[3])

    # --- Criss-Crossing Crimson Red Yarn Investigation Web ---
    pins = [
        (11, 7),   # Clue A newspaper
        (23, 8),   # Clue B spirit Polaroid
        (37, 11),  # Clue C red map circle
        (10, 18),  # Clue D victim card
        (19, 21),  # Clue E sigil note
        (28, 21),  # Clue F CCTV
        (37, 19),  # Clue G talisman
    ]
    yarn_edges = [
        (0, 1, red[3]),
        (1, 2, red[3]),
        (0, 3, red[2]),
        (1, 4, red[4]),  # bright central thread from spirit photo
        (1, 5, red[3]),
        (3, 4, red[2]),
        (4, 5, red[3]),
        (2, 6, red[2]),
        (5, 6, red[3]),
    ]
    for i0, i1, ycol in yarn_edges:
        x0, y0 = pins[i0]
        x1, y1 = pins[i1]
        c.line(x0, y0, x1, y1, ycol)

    # Crisp colored pushpin heads on top of yarn intersections
    for idx, (px, py) in enumerate(pins):
        pcol = red[4] if idx in (1, 2, 4) else (cha[7] if idx in (0, 6) else tea[4])
        c.px(px, py, pcol)
        c.px(px, py + 1, ink[0])  # tiny pin shadow

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-occ-case — 48x32px (3x2, Class A)
# 저주받은 유물·부적 봉인 유리 진열장 — Locked oak-and-glass curio cabinet
# holding sealed talisman masks, bells, and mirrors.
# ---------------------------------------------------------------------------
def make_occ_case() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    gls = R["glass"]
    tea = R["teal"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]

    # Grounded floor contact shadow (y=28..30)
    c.hline(3, 44, 30, ink[0])
    c.rect(2, 28, 45, 29, ink[0])

    # Main 3/4 Curio Vitrine Counter Box (x=3..44, y=4..28)
    c.rect(3, 4, 44, 28, dwd[0])

    # --- 3/4 Top Glass Lid & Oak Frame (x=3..44, y=4..11) ---
    c.frame(4, 5, 43, 11, wod[3])
    c.hline(4, 43, 4, wod[4])
    # Top glass window looking down into crimson velvet display bed (x=6..41, y=6..10)
    c.rect(6, 6, 41, 10, gls[2])
    c.hline(6, 41, 6, gls[1])
    # Diagonal top glass sheen lines
    c.line(8, 10, 12, 6, gls[5])
    c.line(10, 10, 14, 6, gls[4])
    c.line(31, 10, 35, 6, gls[5])
    # Brass corner brackets on top oak frame
    for bx, by in ((4, 5), (43, 5), (4, 11), (43, 11)):
        c.px(bx, by, cha[6])

    # --- Front Glass Vitrine Face (x=4..43, y=12..21) ---
    # Oak vertical corner posts & center mullion
    c.rect(4, 12, 5, 21, wod[3])
    c.rect(42, 12, 43, 21, wod[2])
    c.rect(23, 12, 24, 21, wod[3])

    # Interior crimson velvet shelf floor + dark glass depth (x=6..22 & x=25..41, y=12..21)
    for vx0, vx1 in ((6, 22), (25, 41)):
        c.rect(vx0, 12, vx1, 17, gls[0])
        c.rect(vx0, 18, vx1, 21, brk[1])  # deep burgundy velvet floor inside case
        c.hline(vx0, vx1, 18, red[1])

    # --- Cursed Artifacts Displayed Inside ---
    # 1) Left Artifact (x=8..14, y=13..19): Warded Korean Hahoe/Shaman Mask bound with red thread!
    c.ellipse(11.0, 16.0, 2.8, 3.2, crm[4])
    c.px(10, 14, crm[6])
    c.px(10, 15, ink[0])  # hollow mask eyes
    c.px(12, 15, ink[0])
    c.hline(10, 12, 18, dwd[2])  # eerie grin
    c.line(8, 16, 14, 16, red[3])  # red sealing cord across mask
    c.px(11, 13, red[3])

    # 2) Center-Left Artifact (x=16..21, y=15..20): Shamanic Bronze Bell Tree (무당 칠성방울)
    c.rect(17, 19, 20, 20, red[2])  # velvet pillow
    c.vline(18, 16, 19, cha[5])
    for bx, by in ((17, 15), (19, 15), (18, 14), (20, 17)):
        c.px(bx, by, cha[7])

    # 3) Right-Left Artifact (x=27..33, y=13..19): Eerie Bronze & Jade Bagua Spirit Mirror (명두)
    c.ellipse(30.0, 16.0, 3.0, 3.0, cha[5])
    c.ellipse(30.0, 16.0, 1.8, 1.8, tea[4])
    c.px(29, 15, cwh[5])  # haunted mirror glint
    c.px(30, 19, cha[4])  # mirror stand

    # 4) Far-Right Artifact (x=35..40, y=14..19): Black Cursed Effigy / Sealed Jar
    c.rect(36, 15, 39, 19, kur[1])
    c.hline(36, 39, 14, red[3])   # crimson cloth seal cap
    c.vline(37, 15, 18, cha[7])   # tiny talisman pasted on jar
    c.px(37, 16, red[2])

    # Front glass specular reflections & Yellow Paper Sealing Talismans on outside of glass!
    c.line(7, 20, 10, 13, gls[5])
    c.line(26, 20, 29, 13, gls[4])
    # Double cross-sealed yellow talismans over center mullion seam + brass padlock!
    c.rect(21, 14, 22, 19, cha[7])
    c.px(21, 15, red[2])
    c.px(22, 17, red[3])
    c.rect(25, 15, 26, 20, cha[7])
    c.px(25, 16, red[3])
    c.px(26, 18, red[2])

    # --- Lower Carved Oak Cabinet Base & Brass Padlock (y=22..28) ---
    c.hline(4, 43, 22, wod[4])
    c.rect(4, 23, 43, 27, wod[1])
    # Twin recessed carved oak panels
    c.frame(6, 24, 21, 26, dwd[2])
    c.hline(7, 20, 25, wod[2])
    c.frame(26, 24, 41, 26, dwd[2])
    c.hline(27, 40, 25, wod[2])
    # Heavy brass padlock securing the center cabinet hasp (x=23..24, y=22..25)
    c.hline(23, 24, 22, stl[5])
    c.rect(23, 23, 24, 25, cha[6])
    c.px(23, 23, cha[7])
    # Oak bracket feet (y=28)
    c.rect(4, 28, 8, 28, wod[2])
    c.rect(39, 28, 43, 28, wod[2])
    c.rect(9, 28, 38, 28, ink[0])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-occ-tape — 48x32px (3x2, Class A)
# 심령 음성 녹음 릴 테이프·EMF 측정기대 — Vintage reel-to-reel audio recorder
# beside paranormal EMF meters and CRT monitor.
# ---------------------------------------------------------------------------
def make_occ_tape() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kin = R["kinari"]
    con = R["concrete"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    grn = R["green"]
    tea = R["teal"]
    fol = R["foliage"]
    crm = R["cream"]
    yel = R["yellow"]

    # Grounded contact shadow beneath AV equipment table legs & lower rack (y=28..30)
    c.hline(3, 44, 30, ink[0])
    c.rect(3, 28, 44, 29, kur[0])

    # --- 3/4 Steel & Formica Equipment Console Table (x=3..44, y=13..29) ---
    # Steel legs (x=4..5 & x=42..43, y=19..29)
    for lx in (4, 42):
        c.rect(lx, 19, lx + 1, 29, ink[0])
        c.vline(lx, 19, 28, stl[3])
    # Lower storage shelf (x=5..42, y=24..26) holding magnetic tape archive boxes & cable coil
    c.rect(5, 24, 42, 26, ink[0])
    c.hline(6, 41, 25, ibu[3])
    # Stacked 7-inch reel tape archive boxes on lower shelf (x=8..19, y=21..24)
    for bx, bcol in ((8, cha[4]), (10, crm[4]), (12, red[2]), (14, cha[5]), (16, kin[3])):
        c.rect(bx, 21, bx + 1, 24, bcol)
        c.px(bx, 21, crm[5])
    # Coiled black XLR microphone cord & power strip on lower right shelf (x=28..39, y=22..25)
    c.ellipse_ring(31.0, 23.5, 3.2, 1.5, 1.5, 0.6, kur[2])
    c.rect(36, 23, 40, 24, kin[3])
    c.px(37, 23, red[4])  # glowing power switch LED

    # Console Table Top Plane (x=2..45, y=13..19)
    c.rect(2, 13, 45, 19, ink[0])
    c.rect(3, 14, 44, 17, ibu[3])  # cool grey laminate tabletop
    c.hline(3, 44, 14, ibu[4])
    c.hline(3, 44, 18, stl[2])     # brushed steel front edge band
    c.px(6, 18, stl[5])

    # --- 1) Vintage Reel-to-Reel EVP Magnetic Tape Deck (Left: x=4..21, y=2..16) ---
    # Walnut side cheeks & brushed aluminum front chassis
    c.rect(4, 3, 21, 16, ink[0])
    c.vline(5, 4, 15, wod[3])      # left walnut cheek
    c.vline(20, 4, 15, wod[2])     # right walnut cheek
    c.rect(6, 4, 19, 11, stl[4])   # upper brushed silver reel face
    c.rect(6, 12, 19, 15, kur[2])  # lower dark transport & VU control panel
    c.hline(5, 20, 3, wod[4])      # 3/4 top edge of deck

    # Twin 7-inch Magnetic Tape Reels (left cx=9.0,cy=7.5; right cx=16.0,cy=7.5)
    for rcx in (9.0, 16.0):
        c.ellipse(rcx, 7.5, 3.2, 3.2, kur[1])
        c.ellipse(rcx, 7.5, 2.3, 2.3, dwd[2])  # brown oxide magnetic tape wound on spool
        # 3-spoke silver aluminum reel flange
        c.px(int(rcx), 7, stl[6])
        c.px(int(rcx) - 2, 6, stl[5])
        c.px(int(rcx) + 2, 6, stl[5])
        c.px(int(rcx), 9, stl[5])
    # Tape path threading under central head block (y=10..12)
    c.line(7, 9, 11, 12, dwd[1])
    c.line(18, 9, 14, 12, dwd[1])
    c.rect(11, 11, 14, 12, stl[5])  # silver playback/record head shield

    # Glowing Amber Dual VU Meters & Red Record Indicator (y=13..15)
    c.rect(7, 13, 9, 14, cha[7])
    c.px(8, 13, red[3])            # VU needle peaking
    c.rect(11, 13, 13, 14, cha[7])
    c.px(12, 13, red[3])
    c.px(15, 13, red[4])           # red REC lamp
    c.px(17, 14, stl[5])           # rotary gain knobs
    c.px(18, 14, stl[5])

    # --- 2) Paranormal EMF Meter + Whip Antenna & Coiled Headphones (Center: x=22..31) ---
    # Telescoping silver whip antenna rising up (x=25, y=2..9)
    c.vline(25, 2, 9, stl[5])
    c.px(25, 2, red[4])            # antenna tip cap
    # Benchtop/Handheld EMF Detector Unit (x=23..29, y=9..16)
    c.rect(23, 9, 29, 16, ink[0])
    c.rect(24, 10, 28, 15, kur[3])
    # Spiking 5-LED K-II EMF bar (green -> yellow -> red paranormal spike!)
    c.px(24, 11, grn[4])
    c.px(25, 11, grn[5])
    c.px(26, 11, cha[7])
    c.px(27, 11, red[3])
    c.px(28, 11, red[4])
    # Analog needle window below LEDs
    c.rect(25, 13, 27, 14, crm[5])
    c.px(27, 13, red[3])
    # Studio monitor headphones resting at front edge (x=21..26, y=15..17)
    c.hline(21, 24, 16, kur[1])
    c.px(21, 15, kur[3])
    c.px(24, 15, kur[3])

    # --- 3) Boxy 3/4 CRT EVP Oscilloscope / Waveform Monitor (Right: x=31..43, y=4..16) ---
    c.rect(31, 4, 43, 16, ink[0])
    # Visible 3/4 beige-grey CRT casing top plane (y=4..6)
    c.rect(32, 5, 42, 6, kin[3])
    c.hline(32, 42, 5, kin[4])
    # Front CRT bezel (x=32..42, y=7..15)
    c.rect(32, 7, 42, 15, kin[2])
    # Dark phosphor CRT screen (x=33..40, y=8..13)
    c.rect(33, 8, 40, 13, fol[0])
    c.hline(33, 40, 11, fol[2])    # faint graticule baseline
    # Eerie glowing cyan-green EVP ghost voice waveform spike!
    wave_pts = [(33, 11), (34, 11), (35, 9), (36, 12), (37, 8), (38, 13), (39, 10), (40, 11)]
    for wx, wy in wave_pts:
        c.px(wx, wy, tea[5] if wy in (8, 9) else grn[5])
    c.px(34, 8, crm[5])            # curved CRT glass corner glint
    # Side dials & green power LED on CRT bezel
    c.px(41, 9, stl[4])
    c.px(41, 11, stl[4])
    c.px(41, 14, grn[4])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-occ-tbl — 32x32px (2x2, Class A)
# 타로카드·수정구·촛불 점술 원탁 — Velvet-draped round table displaying
# spread tarot cards, glowing crystal ball, and candle.
# ---------------------------------------------------------------------------
def make_occ_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    tea = R["teal"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    kur = R["kuro"]

    # Grounded elliptical floor shadow beneath round table (y=26..30)
    c.ellipse(15.5, 28.0, 11.5, 2.8, ink[0])
    c.ellipse(15.5, 28.0, 8.5, 1.8, kur[0])

    # Carved dark wood pedestal claw feet peeking under velvet drape (y=25..29)
    for fx in (8, 15, 22):
        c.rect(fx, 26, fx + 1, 29, dwd[0])
        c.px(fx, 27, wod[3])
        c.px(fx, 28, cha[5])  # brass claw toe

    # --- Velvet Tablecloth Skirt Hanging in Scalloped Folds (x=3..28, y=13..26) ---
    for x in range(3, 29):
        dx = (x - 15.5) / 13.0
        if abs(dx) > 1.0:
            continue
        # Scalloped bottom hem curve
        arch = int(round(2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        scallop = (x % 4 == 1)
        y_bot = 23 + arch + (1 if scallop else 0)
        y_top = 13
        # Vertical velvet pleat shading (deep indigo-plum & crimson shadow folds)
        fold = (x + 1) % 4
        for y in range(y_top, y_bot + 1):
            if x == 3 or x == 28 or y == y_bot:
                c.px(x, y, ink[0])
            elif y == y_bot - 1:
                # Gold bullion fringe & tassels along hem!
                c.px(x, y, cha[7] if (x % 2 == 0) else cha[5])
            else:
                if fold == 0:
                    col = nav[0]
                elif fold == 1:
                    col = pnk[1] if x < 18 else nav[1]
                elif fold == 2:
                    col = pnk[2] if x < 15 else pnk[1]
                else:
                    col = nav[1]
                c.px(x, y, col)

    # --- 3/4 Elliptical Velvet Tabletop (cx=15.5, cy=12.5, rx=13.0, ry=7.2) ---
    c.ellipse(15.5, 12.5, 13.2, 7.4, ink[0])
    c.ellipse(15.5, 12.5, 12.2, 6.5, nav[1])
    c.ellipse(15.5, 12.2, 11.2, 5.7, pnk[1])
    # Gold embroidered mystic border ring & inner star lines on cloth
    c.ellipse_ring(15.5, 12.2, 11.4, 5.9, 10.3, 5.0, cha[5])
    # Mystic cyan-white ambient glow pool on cloth around crystal ball
    c.ellipse(16.5, 10.5, 5.2, 2.7, nav[3])
    c.ellipse(16.5, 10.5, 3.5, 1.8, tea[2])

    # --- 1) Glowing Crystal Ball on Brass Claw Stand (cx=16.5, cy=8.0) ---
    # Brass tripod claw stand (x=14..19, y=10..12)
    c.rect(14, 10, 19, 11, cha[5])
    c.px(14, 11, cha[7])
    c.px(16, 11, cha[4])
    c.px(19, 11, cha[6])
    # Crystal sphere (cx=16.5, cy=7.5, r=3.6)
    c.ellipse(16.5, 7.5, 3.8, 3.8, gls[1])
    c.ellipse(16.5, 7.5, 3.0, 3.0, gls[4])
    c.ellipse(16.2, 7.2, 2.0, 2.0, tea[4])
    # Swirling inner astral mist & crisp white specular highlight
    c.px(16, 7, tea[5])
    c.px(17, 8, gls[6])
    c.px(15, 6, wht[6])
    c.px(16, 6, wht[6])
    c.px(15, 7, gls[6])

    # --- 2) Melting Wax Ritual Candle in Brass Holder (Left: x=6..10, y=4..12) ---
    # Warm amber glow halo on left cloth
    c.ellipse(8.0, 11.5, 2.8, 1.5, aka[3])
    # Brass saucer base
    c.hline(7, 9, 11, cha[6])
    c.px(8, 11, cha[7])
    # Ivory dripping wax column (x=8, y=7..10)
    c.vline(8, 7, 10, crm[5])
    c.vline(9, 8, 10, crm[3])
    c.px(7, 9, crm[4])  # wax drip
    # Teardrop candle flame (y=4..6)
    c.px(8, 4, aka[6])
    c.px(8, 5, cha[7])
    c.px(8, 6, wht[6])
    c.px(9, 5, aka[5])

    # --- 3) Five-Card Tarot Arc Spread Across Front Tabletop (y=12..17) ---
    # Each tarot card is 2x3 or 3x3 crisp cream card with arcana color motif!
    tarot_cards = [
        (7, 13, red[3]),    # The Devil / Tower
        (11, 14, blu[4]),   # The Moon
        (15, 14, cha[6]),   # The Sun / Wheel (face-up focal)
        (19, 14, tea[4]),   # The Hermit
        (23, 13, pnk[3]),   # Death / Lovers
    ]
    for tx, ty, acol in tarot_cards:
        c.rect(tx, ty, tx + 2, ty + 2, crm[5])
        c.px(tx + 1, ty + 1, acol)
        c.px(tx + 2, ty + 2, crm[3])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-occ-cab — 32x48px (2x3, Class A)
# 오래된 사건 기록 철제 서류 캐비닛 — Dented olive-grey filing cabinet with
# one drawer spilling yellowed case folders.
# ---------------------------------------------------------------------------
def make_occ_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mos = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    dwd = R["darkwood"]

    # Grounded contact shadow (y=44..46)
    c.hline(5, 26, 46, ink[0])
    c.rect(4, 44, 27, 45, ink[0])

    # --- Main Olive-Grey Steel Cabinet Body (x=5..26, y=5..44) ---
    c.rect(5, 5, 26, 44, ink[0])

    # 3/4 Top Plane of Steel Cabinet (x=6..25, y=6..10)
    c.rect(6, 6, 25, 10, mos[3])
    c.hline(6, 25, 6, mos[4])
    c.hline(6, 25, 10, mos[2])

    # Clutter stacked on top of filing cabinet: Cardboard Archive Banker's Box + Rolled Tube (y=2..9)
    c.rect(7, 2, 19, 8, dwd[0])
    c.rect(8, 4, 18, 7, cha[4])
    c.vline(8, 4, 7, cha[5])
    # Overhanging white/tan cardboard box lid (y=2..3)
    c.rect(7, 2, 19, 3, crm[4])
    c.hline(8, 18, 2, crm[5])
    # White archive label + red "폐기/극비" stamp on box front
    c.rect(11, 5, 15, 6, wht[5])
    c.px(12, 5, red[3])
    c.px(14, 6, stl[2])
    # Rolled case map resting beside box on right top (x=20..24, y=6..9)
    c.rect(20, 6, 24, 8, ink[0])
    c.hline(21, 23, 7, yel[4])
    c.px(22, 7, red[3])

    # Front Steel Cabinet Frame & Vertical Side Bevels (y=11..43)
    c.rect(6, 11, 25, 43, mos[2])
    c.vline(6, 11, 43, mos[3])   # left highlight rim
    c.vline(25, 11, 43, mos[1])  # right shaded edge

    # Helper for closed steel drawers (Drawer 1: y=12..18, Drawer 3: y=29..35, Drawer 4: y=36..42)
    for d_idx, dy0 in enumerate((12, 29, 36)):
        dy1 = dy0 + 5
        c.frame(7, dy0, 24, dy1, mos[0])
        c.rect(8, dy0 + 1, 23, dy1 - 1, mos[2])
        c.hline(8, 23, dy0 + 1, mos[3])
        # Chrome index card holder frame (x=13..18, y=dy0+1..dy0+2)
        c.rect(13, dy0 + 1, 18, dy0 + 2, stl[5])
        c.hline(14, 17, dy0 + 1, wht[5])
        # Chrome pull handle below card holder
        c.hline(14, 17, dy0 + 4, stl[5])
        c.hline(14, 17, dy0 + 5, mos[0])

    # Taped yellow Korean sealing talisman on Drawer 1 ("봉인")
    c.rect(19, 13, 21, 17, cha[7])
    c.px(20, 14, red[2])
    c.px(20, 16, red[3])

    # Dents, rust streaks & chipped paint on Drawers 3 & 4
    c.px(9, 31, mos[0])
    c.px(10, 31, mos[4])         # dented steel crease highlight
    c.vline(22, 32, 34, aka[3])  # rust drip
    c.px(22, 35, cha[3])
    c.hline(8, 12, 42, ibu[1])   # scuffed kick marks

    # --- Drawer 2 PULLED OPEN in 3/4 Projection Spilling Yellowed Case Folders! (y=19..29) ---
    # Dark open drawer cavity inside cabinet (x=7..24, y=19..24)
    c.rect(7, 19, 24, 24, ink[0])
    # Protruding steel drawer box pulled forward toward viewer (x=4..25, y=21..29)
    c.rect(4, 21, 25, 29, ink[0])
    # Left steel side wall of open drawer showing depth
    c.rect(5, 20, 6, 26, mos[1])
    # Crammed vertical yellowed manila folders & red-tabbed occult case files inside drawer (x=7..23, y=18..24)
    folder_rows = [
        (18, yel[3], red[3]),
        (19, crm[5], yel[4]),
        (20, cha[6], red[2]),
        (21, yel[4], crm[4]),
        (22, cha[5], yel[5]),
        (23, crm[4], red[3]),
    ]
    for fy, fcol, tabcol in folder_rows:
        c.hline(7, 23, fy, fcol)
        c.px(8 + (fy * 3) % 12, fy, tabcol)
        c.px(10 + (fy * 5) % 11, fy, stl[3])

    # Front steel face of the pulled-out drawer (x=5..24, y=24..28)
    c.rect(5, 24, 24, 28, mos[2])
    c.hline(5, 24, 24, mos[4])
    c.vline(5, 24, 28, mos[3])
    # Chrome label holder & pull on protruding drawer front
    c.rect(12, 25, 17, 26, stl[5])
    c.hline(13, 16, 25, red[3])  # red urgent case tag
    c.hline(13, 16, 27, stl[6])

    # Spilling dog-eared yellow case sheet & Polaroid hanging over the left lip of the open drawer!
    c.rect(6, 22, 10, 27, crm[5])
    c.vline(10, 23, 27, yel[3])
    c.hline(7, 9, 24, stl[2])
    c.hline(7, 9, 26, red[2])    # red "CONFIDENTIAL" stamp on spilling page

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-occ-sofa — 48x32px (3x2, Class A)
# 손님 상담용 낡은 갈색 가죽 소파 — Worn dark-brown tufted leather office sofa
# beside a brass floor lamp.
# ---------------------------------------------------------------------------
def make_occ_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    sol = R["soil"]
    red = R["red"]
    brk = R["brick"]
    yel = R["yellow"]
    crm = R["cream"]
    kur = R["kuro"]

    # Grounded contact shadows beneath sofa & brass floor lamp base (y=27..30)
    c.rect(2, 28, 35, 30, ink[0])
    c.hline(4, 33, 27, kur[0])
    c.ellipse(41.5, 28.5, 4.8, 1.8, ink[0])

    # --- 1) Worn Dark-Brown Tufted Chesterfield Leather Sofa (x=2..35, y=8..29) ---
    # Turned mahogany stub legs at corners (y=26..29)
    for lx in (4, 32):
        c.rect(lx, 26, lx + 2, 29, dwd[0])
        c.px(lx + 1, 27, wod[3])
        c.px(lx + 1, 28, cha[5])  # brass caster cap

    # Main Sofa Outer Outline Block
    c.rect(4, 8, 33, 26, dwd[0])
    c.rect(2, 13, 35, 25, dwd[0])

    # 3/4 Top Roll of Tufted Leather Backrest (x=5..32, y=8..11)
    c.rect(5, 9, 32, 11, cha[3])
    c.hline(6, 31, 9, cha[4])
    # Warm lamp glow warming the right end of the sofa backrest!
    c.hline(25, 32, 9, cha[5])
    c.hline(28, 32, 10, aka[5])

    # Front Tufted Backrest Face (x=6..31, y=12..17)
    c.rect(6, 12, 31, 17, cha[2])
    # Chesterfield diamond button-tufting indentations & leather highlight ridges
    for tx in range(8, 30, 4):
        c.px(tx, 13, dwd[0])      # deep button pit row 1
        c.px(tx + 1, 12, cha[4])  # upper leather fold catchlight
        c.px(tx + 2, 15, dwd[0])  # staggered button pit row 2
        c.px(tx + 3, 14, cha[3])
    # Scuffed lighter worn leather patch on right seatback
    c.px(26, 13, cha[4])
    c.px(27, 14, aka[4])

    # Twin Plump Worn Leather Seat Cushions (Left: x=8..18, Right: x=19..29, y=17..22)
    for cx0, cx1, warm_bias in ((8, 18, False), (19, 29, True)):
        c.rect(cx0, 17, cx1, 22, dwd[1])
        c.rect(cx0, 18, cx1, 21, cha[3] if not warm_bias else cha[4])
        # Top plane of seat cushion catching overhead + floor-lamp glow
        c.hline(cx0 + 1, cx1 - 1, 18, cha[4] if not warm_bias else cha[5])
        # Worn scuffed center patina & crease cracks on leather cushions
        mx = (cx0 + cx1) // 2
        c.hline(mx - 2, mx + 2, 19, org[3] if not warm_bias else cha[6])
        c.px(mx - 1, 20, dwd[2])  # age crackle line
        c.px(mx + 2, 20, cha[2])
        # Rounded front bullnose of cushion (y=21..22)
        c.hline(cx0, cx1, 22, dwd[1])
    c.vline(18, 17, 22, dwd[0])   # center seam shadow between cushions

    # Front Lower Leather Apron & Brass Nailhead Stud Trim (x=7..30, y=23..25)
    c.rect(7, 23, 30, 25, dwd[2])
    for nx in range(8, 30, 2):
        c.px(nx, 24, cha[6])      # brass tacks along lower rail

    # Rolled Scroll Armrests (Left: x=2..7, Right: x=30..35, y=13..25)
    for ax0, ax1, is_right in ((2, 7, False), (30, 35, True)):
        c.rect(ax0, 13, ax1, 25, dwd[0])
        # 3/4 Top surface of rolled arm (y=13..16)
        c.rect(ax0 + 1, 14, ax1 - 1, 16, cha[4] if not is_right else cha[6])
        if is_right:
            c.hline(ax0 + 1, ax1 - 1, 14, cha[7])  # bright warm floor-lamp rim!
        # Front spiral pleat & brass nailhead ring on arm face (y=17..24)
        c.rect(ax0 + 1, 17, ax1 - 1, 24, cha[2] if not is_right else cha[3])
        c.px(ax0 + 2, 18, cha[5])
        c.px(ax0 + 3, 18, cha[6])
        c.px(ax0 + 2, 20, dwd[1])
        c.px(ax0 + 3, 22, cha[5])

    # Cozy burgundy/tartan client throw blanket draped over left backrest & arm (x=5..11, y=9..17)
    c.rect(6, 9, 10, 15, brk[1])
    c.rect(7, 9, 9, 14, red[2])
    c.vline(8, 9, 14, cha[5])     # woven gold stripe
    c.hline(6, 10, 12, brk[3])

    # --- 2) Antique Brass Floor Lamp Beside Sofa (Right: x=37..46, y=2..29) ---
    # Stepped weighted circular brass base (cx=41.5, cy=27.5)
    c.ellipse(41.5, 27.5, 3.8, 1.6, dwd[0])
    c.ellipse(41.5, 27.2, 2.8, 1.1, cha[5])
    c.px(40, 27, cha[7])
    # Slender turned brass pole with decorative collars (x=41..42, y=10..26)
    c.vline(41, 10, 26, cha[6])
    c.vline(42, 10, 26, dwd[1])
    for ky in (13, 19, 24):
        c.px(40, ky, cha[5])
        c.px(41, ky, cha[7])
        c.px(42, ky, cha[4])
    # Pull-chain tassel dangling beneath lampshade (x=39, y=10..13)
    c.vline(39, 10, 12, cha[5])
    c.px(39, 13, cha[7])

    # Pleated Warm Amber Parchment Lampshade in 3/4 view (x=37..46, y=2..10)
    # Finial knob at top (y=2)
    c.px(41, 2, cha[7])
    c.px(42, 2, dwd[1])
    # Trapezoid pleated shade (y=3..9)
    for sy in range(3, 10):
        span = 2 + (sy - 3) // 2  # widens from top to bottom
        sx0 = 41 - span
        sx1 = 42 + span
        c.px(sx0 - 1, sy, dwd[0])
        c.px(sx1 + 1, sy, dwd[0])
        for sx in range(sx0, sx1 + 1):
            pleat = (sx + sy) % 2 == 0
            if sy <= 4:
                col = cha[6] if pleat else aka[5]
            elif sy <= 7:
                col = cha[7] if pleat else aka[6]
            else:
                col = crm[5] if (40 <= sx <= 42) else (cha[7] if pleat else aka[6])
            c.px(sx, sy, col)
    # Dark burgundy fringe trim along lampshade bottom rim (y=9..10)
    c.hline(37, 46, 9, red[2])
    for fx in range(38, 46, 2):
        c.px(fx, 10, cha[6])
    # Warm glowing bulb core peeking under shade
    c.hline(40, 42, 10, crm[6])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-occ-safe — 32x32px (2x2, Class A)
# 성수·은탄·귀중 부적 보관 철제 금고 — Heavy dial-combination steel safe marked
# with a faint chalk protective ward.
# ---------------------------------------------------------------------------
def make_occ_safe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded heavy contact shadow beneath iron caster feet (y=28..30)
    c.hline(4, 27, 30, ink[0])
    c.rect(3, 28, 28, 29, ink[0])

    # Four Heavy Cast-Iron Block/Wheel Feet (y=27..29)
    for fx in (5, 24):
        c.rect(fx, 27, fx + 2, 29, ink[0])
        c.px(fx + 1, 28, kur[3])

    # --- Heavy Riveted Gunmetal Safe Body (x=4..27, y=4..27) ---
    c.rect(4, 4, 27, 27, ink[0])

    # 3/4 Top Plane of Cast-Steel Safe (x=5..26, y=5..10)
    c.rect(5, 5, 26, 10, kur[3])
    c.hline(5, 26, 5, kur[5])
    c.hline(5, 26, 10, kur[2])
    # Corner rivets along top steel plate
    for rx, ry in ((6, 6), (25, 6), (6, 9), (25, 9), (15, 6), (16, 9)):
        c.px(rx, ry, stl[5])

    # Small Exorcist Supplies Resting on Top of Safe: Holy Water Vial & Silver Bullets!
    # Stoppered blue-glass holy water vial on top-left (x=8..11, y=2..8)
    c.rect(8, 3, 11, 8, ink[0])
    c.rect(9, 4, 10, 7, gls[4])
    c.px(9, 5, gls[6])            # glowing holy water glint
    c.px(9, 2, cha[6])            # cork/brass stopper
    c.px(10, 6, wht[6])           # tiny silver cross charm on bottle
    # Two gleaming silver bullets resting beside vial (x=13..16, y=7..8)
    c.hline(13, 15, 7, stl[6])
    c.px(13, 7, cha[6])           # brass casing base
    c.hline(14, 16, 8, stl[5])
    c.px(14, 8, cha[5])

    # --- Front Steel Safe Chassis & Recessed Vault Door (y=11..26) ---
    c.rect(5, 11, 26, 26, kur[2])
    c.vline(5, 11, 26, kur[4])    # beveled left steel highlight
    c.vline(26, 11, 26, kur[1])   # right shadow edge
    c.hline(5, 26, 11, kur[4])
    # Rivets around outer front chassis
    for ry in (12, 16, 21, 25):
        c.px(6, ry, stl[4])

    # Recessed Thick Vault Door Slab (x=8..23, y=13..24)
    c.frame(7, 12, 24, 25, ink[0])
    c.rect(8, 13, 23, 24, kur[2])
    c.hline(8, 23, 13, kur[3])
    c.vline(8, 13, 24, kur[3])
    # Gold pinstripe border painted inside vintage safe door
    c.frame(9, 14, 22, 23, cha[3])

    # Heavy External Barrel Hinges on Right Edge (x=24..26, y=14..16 & 21..23)
    for hy in (14, 21):
        c.rect(24, hy, 25, hy + 2, stl[3])
        c.px(24, hy, stl[6])
        c.px(25, hy + 2, ink[0])

    # --- Faint White Chalk Protective Ward Drawn Across Safe Door! ---
    # Hand-drawn chalk circle + diagonal salt-cross ward lines around combination dial
    c.ellipse_ring(16.0, 18.5, 4.3, 4.3, 3.1, 3.1, cwh[3])
    # Chalk cardinal runes / ward ticks outside ring
    c.px(16, 13, cwh[5])
    c.px(16, 24, cwh[4])
    c.px(10, 18, cwh[4])
    c.px(22, 18, cwh[5])
    c.px(13, 15, cwh[5])
    c.px(19, 15, cwh[4])
    c.px(13, 22, cwh[4])
    c.px(19, 22, cwh[5])

    # --- Rotary Combination Dial (cx=17, cy=18) & 3-Spoke Drop Handle (x=11, y=18) ---
    # Rotary dial
    c.rect(16, 17, 18, 19, ink[0])
    c.rect(16, 17, 18, 19, stl[3])
    c.px(17, 18, cha[7])          # brass center spindle
    c.px(16, 17, wht[5])          # dial tick glint
    # Chrome L/T vault handle on left of dial
    c.px(11, 18, stl[6])
    c.vline(11, 19, 21, stl[5])
    c.px(12, 18, ink[0])

    # Yellow paper talisman pasted across upper-left door gap as secondary seal!
    c.rect(7, 13, 8, 16, cha[7])
    c.px(7, 14, red[2])
    c.px(8, 15, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-occ-rug — 48x32px (3x2, Class C, decal)
# 낡은 자주색 문양 사무실 카펫(바닥) — Walkable worn deep-burgundy vintage
# woven rug under dusty floorboards.
# ---------------------------------------------------------------------------
def make_occ_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (Class C flat walkable decal — NO 3D elevation or drop shadow!)
    mpl = R["maple"]
    brk = R["brick"]
    red = R["red"]
    pnk = R["pink"]
    nav = R["navy"]
    cha = R["cha"]
    sol = R["soil"]
    ear = R["earth"]
    kin = R["kinari"]
    tea = R["teal"]
    dwd = R["darkwood"]

    # --- Woven Fringe Tassels on Left (x=1..3) and Right (x=44..46) Short Ends (y=3..28) ---
    for y in range(3, 29):
        # Natural irregular worn fringe strands (some shorter or missing!)
        h_l = (y * 7 + 3) % 5
        if h_l != 0:
            fcol_l = kin[3] if (y % 2 == 0) else sol[4]
            x_start = 1 if h_l >= 3 else 2
            c.hline(x_start, 3, y, fcol_l)
            c.px(3, y, sol[2])  # knot header
        h_r = (y * 11 + 1) % 5
        if h_r != 0:
            fcol_r = kin[3] if (y % 2 == 1) else sol[4]
            x_end = 46 if h_r >= 3 else 45
            c.hline(44, x_end, y, fcol_r)
            c.px(44, y, sol[2])

    # --- Flat Woven Rug Outer Binding Edge (x=4..43, y=2..29) ---
    c.rect(4, 2, 43, 29, mpl[0])  # dark wine bound selvage (non-black #2c1024)
    c.rect(5, 3, 42, 28, brk[1])

    # --- Guard Border 1: Gold & Navy Geometric Scroll Band (x=6..41, y=4..27) ---
    c.frame(6, 4, 41, 27, nav[0])
    for x in range(7, 41):
        motif = cha[5] if (x % 3 == 0) else (brk[3] if (x % 3 == 1) else nav[1])
        c.px(x, 5, motif)
        c.px(x, 26, motif)
    for y in range(5, 27):
        motif = cha[5] if (y % 3 == 0) else (brk[3] if (y % 3 == 1) else nav[1])
        c.px(7, y, motif)
        c.px(40, y, motif)
    c.frame(8, 6, 39, 25, cha[4])

    # --- Inner Deep-Burgundy Woven Field (x=9..38, y=7..24) ---
    for y in range(7, 25):
        for x in range(9, 39):
            # Subtle woven pile texture alternating brick/maple/plum
            weave = (x + y) % 4
            if weave == 0:
                col = brk[1]
            elif weave == 1:
                col = mpl[1]
            elif weave == 2:
                col = brk[2]
            else:
                col = red[0]
            c.px(x, y, col)

    # Four Corner Spandrel Motifs inside Field
    for cx0, cy0, sx, sy in ((9, 7, 1, 1), (38, 7, -1, 1), (9, 24, 1, -1), (38, 24, -1, -1)):
        for dy in range(5):
            for dx in range(6 - dy):
                px, py = cx0 + sx * dx, cy0 + sy * dy
                if dx + dy == 5:
                    c.px(px, py, cha[5])
                elif (dx + dy) % 2 == 0:
                    c.px(px, py, nav[1])
                else:
                    c.px(px, py, tea[1])

    # Small Symmetrical Floral/Star Rosettes Flanking Center Medallion (x=14 & x=33, y=15..16)
    for rx in (14, 33):
        c.rect(rx - 1, 15, rx + 1, 16, nav[1])
        c.px(rx, 14, cha[5])
        c.px(rx, 17, cha[5])
        c.px(rx - 2, 15, cha[4])
        c.px(rx + 2, 16, cha[4])
        c.px(rx, 15, red[3])

    # --- Central Stepped Oriental-Occult Diamond Medallion (cx=23.5, cy=15.5) ---
    for y in range(9, 23):
        for x in range(16, 32):
            md = abs(x - 23.5) * 0.85 + abs(y - 15.5) * 1.15
            if md <= 2.0:
                c.px(x, y, cha[6] if ((x + y) % 2 == 0) else red[3])
            elif md <= 3.6:
                c.px(x, y, tea[2] if ((x + y) % 2 == 0) else nav[2])
            elif md <= 5.2:
                c.px(x, y, red[2])
            elif md <= 6.4:
                c.px(x, y, cha[5] if ((x + y) % 2 == 0) else nav[1])
    # Extended axial finial pendants left & right of medallion
    for px in (16, 31):
        c.hline(px, px, 15, cha[6])
        c.hline(px, px, 16, cha[5])

    # --- Worn Vintage Footpath Distress, Dusty Threadbare Patches & Frayed Edge ---
    # Diagonal scuffed wear path from dusty office boots & desk chair casters
    worn_zones = [
        (12, 10, 4, 2),
        (27, 18, 5, 3),
        (19, 21, 4, 2),
        (33, 9, 3, 2),
    ]
    for wx0, wy0, ww, wh in worn_zones:
        for wy in range(wy0, wy0 + wh):
            for wx in range(wx0, wx0 + ww):
                if (wx + wy) % 2 == 0:
                    c.px(wx, wy, sol[3])  # exposed dusty warp threads
                else:
                    c.px(wx, wy, brk[4])  # sun/boot-faded burgundy pile

    # Subtle frayed edge nick on bottom selvage (x=29..30, y=29)
    c.px(29, 29, None)
    c.px(30, 28, sol[3])
    c.px(15, 2, None)
    c.px(15, 3, sol[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-occ-desk", 3, 2, "Class A", make_occ_desk),
    ("oz-w02-occ-shelf", 3, 3, "Class A", make_occ_shelf),
    ("oz-w02-occ-board", 3, 3, "Class A", make_occ_board),
    ("oz-w02-occ-case", 3, 2, "Class A", make_occ_case),
    ("oz-w02-occ-tape", 3, 2, "Class A", make_occ_tape),
    ("oz-w02-occ-tbl", 2, 2, "Class A", make_occ_tbl),
    ("oz-w02-occ-cab", 2, 3, "Class A", make_occ_cab),
    ("oz-w02-occ-sofa", 3, 2, "Class A", make_occ_sofa),
    ("oz-w02-occ-safe", 2, 2, "Class A", make_occ_safe),
    ("oz-w02-occ-rug", 3, 2, "Class C (decal)", make_occ_rug),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b06 Occult Bookshop, Curio & Exorcist Office (4x QA + 1x)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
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
