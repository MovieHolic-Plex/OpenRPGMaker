#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b02.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b02
Title: 객잔 2층 객실·기루·풍류 연회장 (10)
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


def draw_peony_blossom(
    c: Canvas,
    cx: int,
    cy: int,
    radius: int,
    outer: RGBA,
    mid: RGBA,
    inner: RGBA,
    core: RGBA,
) -> None:
    """Draw a compact layered wuxia peony blossom centered at (cx, cy)."""
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            d2 = dx * dx + dy * dy
            if d2 <= radius * radius + 1:
                if (abs(dx) == radius and abs(dy) == radius):
                    continue
                if d2 <= 1:
                    c.px(cx + dx, cy + dy, core)
                elif d2 <= max(2, (radius - 1) * (radius - 1)):
                    # Ruffled inner petals with top-left light bias
                    c.px(cx + dx, cy + dy, inner if (dx + dy <= 0 or (dx + dy) % 2 == 0) else mid)
                else:
                    c.px(cx + dx, cy + dy, mid if (dx + dy < 0) else outer)


# ---------------------------------------------------------------------------
# 1. mu-w02-rm-bed — 48x48px (3x3, Class A)
# 비단 휘장 쳐진 고급 가자침대(상방) — Canopy carved dark-wood inn guest bed
# draped with sheer crimson and cream silk.
# ---------------------------------------------------------------------------
def make_rm_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    pnk = R["pink"]
    crm = R["cream"]
    wht = R["white"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow under bed legs and front step stool (taji)
    c.rect(4, 44, 43, 46, kur[0])
    c.hline(5, 42, 43, kur[0])
    c.px(4, 46, None)
    c.px(43, 46, None)
    c.rect(12, 46, 35, 47, kur[0])

    # --- Back Canopy Posts (x=6..8, x=39..41, y=9..24) ---
    for px0 in (6, 39):
        c.rect(px0, 9, px0 + 2, 24, dwd[0])
        c.vline(px0 + 1, 10, 23, dwd[3])

    # --- Back Openwork Rosewood Lattice Headboard / Railing (y=15..22, x=8..39) ---
    c.rect(8, 15, 39, 22, dwd[0])
    c.hline(9, 38, 15, wod[4])  # 3/4 top edge of back rail
    c.hline(9, 38, 16, dwd[3])
    for x in range(9, 39):
        for y in range(17, 22):
            if (x + y) % 3 == 0 or x in (9, 23, 24, 38):
                c.px(x, y, dwd[3] if y < 19 else dwd[2])
            else:
                # Sheer cream back drape visible behind lattice
                c.px(x, y, crm[3] if y > 19 else crm[4])
    # Gilded floral medallion in center of back lattice
    c.rect(22, 17, 25, 20, org[3])
    c.px(23, 18, org[5])
    c.px(24, 18, org[4])

    # --- Plush 3/4 Mattress Plane & Embroidered Silk Bedding (x=5..42, y=22..35) ---
    c.rect(5, 22, 42, 35, dwd[0])
    # Cream/ivory silk fitted bottom sheet (visible especially on left pillow zone)
    for y in range(23, 35):
        for x in range(6, 42):
            tone = crm[6] if (x + y < 44) else (crm[5] if y < 32 else crm[4])
            if (x + y) % 7 == 0 and y < 33:
                tone = wht[6]
            c.px(x, y, tone)
    # Subtle front mattress bevel at y=35
    c.hline(6, 41, 35, crm[3])

    # Pair of plump silk bolster pillows on left head side (x=8..15, y=23..28 & y=29..34)
    for py0 in (23, 29):
        c.rect(8, py0, 15, py0 + 4, mp[1])
        c.rect(9, py0, 14, py0 + 3, crm[6])
        c.hline(9, 14, py0, wht[6])
        c.hline(9, 14, py0 + 3, crm[4])
        # Crimson & gold embroidered bolster end-caps
        c.vline(8, py0 + 1, py0 + 3, red[3])
        c.vline(15, py0 + 1, py0 + 3, red[2])
        c.px(8, py0 + 2, org[4])
        c.px(15, py0 + 2, org[4])
        # Tiny pink floral stitch in center of pillow
        c.px(11, py0 + 1, pnk[4])
        c.px(12, py0 + 2, pnk[3])

    # Rich crimson & peony-pink brocade silk quilt folded over right 2/3 (x=17..41, y=23..35)
    c.rect(17, 23, 41, 35, mp[0])
    # Crisp folded cream-gold silk turn-down collar along x=17..19
    for y in range(23, 35):
        c.px(17, y, mp[1])
        c.px(18, y, org[5] if y % 2 == 0 else cha[7])
        c.px(19, y, crm[6] if y < 32 else crm[5])
        c.px(20, y, org[4])
    # Crimson silk quilt body with soft diagonal drape folds & embroidered peonies
    for y in range(23, 35):
        for x in range(21, 41):
            fold = (x - 21) + (y - 23) * 2
            if y == 34:
                col = mp[2]
            elif fold % 9 in (0, 1):
                col = red[4]
            elif fold % 9 in (2, 3, 4):
                col = red[3]
            elif fold % 9 in (5, 6):
                col = red[2]
            else:
                col = mp[3]
            c.px(x, y, col)
    # Embroidered peony motifs & golden threads on quilt top plane
    draw_peony_blossom(c, 27, 28, 2, red[2], pnk[4], pnk[5], org[5])
    draw_peony_blossom(c, 35, 30, 2, red[2], pnk[3], pnk[5], org[5])
    c.px(25, 29, R["midori"][4])
    c.px(30, 27, R["midori"][5])
    c.px(33, 31, R["midori"][4])

    # --- Carved Rosewood Bed Frame, Apron, and Corner Cabriole Legs (y=36..45) ---
    # 3/4 bed rail lip (y=36)
    c.hline(4, 43, 36, dwd[0])
    c.hline(5, 42, 36, wod[4])
    c.hline(6, 25, 36, wod[5])
    # Front carved rosewood bed box & waisted apron (y=37..41)
    c.rect(4, 37, 43, 41, dwd[0])
    c.rect(5, 37, 42, 40, dwd[2])
    c.hline(5, 42, 37, dwd[4])
    # Recessed vermilion & gilt scroll panels on front bed rail
    for sx0, sx1 in ((8, 21), (26, 39)):
        c.rect(sx0, 38, sx1, 39, mp[1])
        for xx in range(sx0 + 1, sx1, 3):
            c.px(xx, 38, org[4])
            c.px(xx + 1, 39, red[3])
    # Brass central auspicious plate
    c.rect(23, 38, 24, 39, org[4])
    c.px(23, 38, org[5])

    # Four sturdy corner horse-hoof legs (front left x=4..7, front right x=40..43)
    for lx in (4, 40):
        c.rect(lx, 40, lx + 3, 45, dwd[0])
        c.rect(lx + 1, 40, lx + 2, 44, dwd[3] if lx == 4 else dwd[2])
        c.px(lx + 1, 41, wod[4])
        c.hline(lx + 1, lx + 2, 44, org[3])  # brass foot ferrule

    # Low carved rosewood step footrest (taji 踏几) centered in front (x=13..34, y=41..46)
    c.rect(13, 41, 34, 46, dwd[0])
    # 3/4 step top plank (y=41..43)
    c.hline(14, 33, 41, flw[4])
    c.hline(14, 33, 42, flw[3])
    c.hline(15, 28, 41, flw[5])
    # Step front face & tiny scroll feet (y=43..45)
    c.hline(14, 33, 43, dwd[1])
    c.hline(14, 33, 44, dwd[2])
    c.px(16, 44, org[4])
    c.px(31, 44, org[4])
    c.rect(17, 45, 30, 46, kur[0])  # hollow arch shadow under footrest

    # --- Front Canopy Posts & Sheer Tied-Back Crimson/Cream Silk Curtains (y=12..36) ---
    # Left & right front rosewood posts (x=4..6 and x=41..43)
    for px0, is_left in ((4, True), (41, False)):
        c.rect(px0, 10, px0 + 2, 36, dwd[0])
        c.vline(px0 + 1, 11, 35, wod[4] if is_left else dwd[3])
        if is_left:
            c.vline(px0 + 1, 11, 24, wod[5])

    # Gathered sheer cream inner veil + rich crimson outer silk curtains tied at y=25
    # Left curtain swag (x=6..14, y=13..35)
    for y in range(13, 36):
        # Taper waist near tie-back at y=25, flare slightly above and below
        dist = abs(y - 25)
        w_curt = 4 + (dist * 4) // 12
        x_end = min(14, 6 + w_curt)
        for x in range(6, x_end + 1):
            if x == x_end:
                # Translucent cream silk edge trim
                c.px(x, y, crm[5] if y < 26 else crm[4])
            elif x == x_end - 1:
                c.px(x, y, pnk[4] if (x + y) % 2 == 0 else red[4])
            elif (x + y) % 3 == 0:
                c.px(x, y, red[4] if y < 27 else red[3])
            elif x == 6:
                c.px(x, y, mp[1])
            else:
                c.px(x, y, red[2] if y < 28 else mp[2])
    # Golden tie-back cord & hanging silk tassel on left curtain (y=25..31)
    c.hline(6, 11, 25, org[4])
    c.px(7, 25, org[5])
    c.px(10, 26, org[5])
    c.vline(10, 27, 30, org[4])
    c.px(10, 31, red[4])

    # Right curtain swag (x=33..41, y=13..35)
    for y in range(13, 36):
        dist = abs(y - 25)
        w_curt = 4 + (dist * 4) // 12
        x_start = max(33, 41 - w_curt)
        for x in range(x_start, 42):
            if x == x_start:
                c.px(x, y, crm[4] if y < 26 else crm[3])
            elif x == x_start + 1:
                c.px(x, y, red[4] if (x + y) % 2 == 0 else red[3])
            elif (x + y) % 3 == 0:
                c.px(x, y, red[3])
            elif x == 41:
                c.px(x, y, mp[0])
            else:
                c.px(x, y, red[1] if y > 26 else red[2])
    # Golden tie-back cord & tassel on right curtain
    c.hline(36, 41, 25, org[4])
    c.px(37, 25, org[5])
    c.px(37, 26, org[4])
    c.vline(37, 27, 30, org[3])
    c.px(37, 31, red[3])

    # --- 3/4 Upper Canopy Roof Tester & Carved Valance Frieze (x=3..44, y=1..14) ---
    # Stepped 3/4 roof frame: back edge slightly inset (x=6..41 at y=1..2) widening to front (x=3..44 at y=8..9)
    for y in range(1, 10):
        inset = max(0, (9 - y) // 3)
        x0, x1 = 3 + inset, 44 - inset
        c.hline(x0, x1, y, dwd[0])
        if y == 1:
            c.hline(x0 + 1, x1 - 1, y, wod[4])
        elif y == 9:
            c.hline(x0 + 1, x1 - 1, y, wod[5])
        else:
            # Rosewood outer rafters + warm cream/silk coffered ceiling grid
            c.px(x0 + 1, y, wod[5] if y < 6 else wod[4])
            c.px(x1 - 1, y, dwd[2])
            for x in range(x0 + 2, x1 - 1):
                if x in (15, 23, 24, 32) or y in (2, 5, 8):
                    c.px(x, y, dwd[3] if x < 28 else dwd[2])
                else:
                    # Translucent warm silk canopy roof panel
                    c.px(x, y, cha[7] if (x + y < 30) else crm[4])

    # Front carved rosewood & scalloped crimson silk valance (y=10..14, x=4..43)
    c.rect(4, 10, 43, 12, dwd[0])
    c.hline(5, 42, 10, dwd[3])
    for x in range(6, 42, 3):
        c.px(x, 11, org[4])
        c.px(x + 1, 11, red[3])
    # Scalloped crimson silk pelmet with golden bead fringe along y=12..14
    for x in range(6, 42):
        wave = (x - 6) % 6
        c.px(x, 12, red[3] if wave in (1, 2, 3) else red[2])
        if wave in (1, 2, 3, 4):
            c.px(x, 13, red[4] if wave in (2, 3) else mp[2])
        if wave in (2, 3):
            c.px(x, 14, org[4])
    # Corner gilded lantern-tassels hanging from front canopy corners
    for tx in (4, 43):
        c.px(tx, 9, org[5])
        c.px(tx, 10, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-rm-van — 32x48px (2x3, Class A)
# 청동 거울·화장함 놓인 경대 화장대 — Lacquered dressing table topped with a
# round polished bronze mirror and comb box.
# ---------------------------------------------------------------------------
def make_rm_van() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    pnk = R["pink"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadow beneath vanity legs & tucked pouf stool
    c.ellipse(15.5, 43.5, 13.0, 2.8, kur[0])
    c.rect(9, 44, 22, 46, kur[0])

    # --- Back Legs visible inside knee-hole (x=6..7, x=24..25, y=33..41) ---
    for bx in (6, 24):
        c.rect(bx, 33, bx + 1, 41, dwd[0])
        c.vline(bx + 1, 34, 40, dwd[1])

    # --- Tall Front Cabriole Vanity Legs (x=3..5 and x=26..28, y=32..44) ---
    for lx, is_left in ((3, True), (26, False)):
        c.rect(lx, 32, lx + 2, 44, dwd[0])
        c.vline(lx + 1, 32, 43, dwd[3] if is_left else dwd[2])
        if is_left:
            c.vline(lx + 1, 33, 38, wod[4])
        c.px(lx + 1, 43, org[4])  # brass foot tip

    # --- Petite Silk-Cushioned Dressing Stool tucked partially in front (x=10..21, y=36..46) ---
    # Stool wooden legs & open ring frame
    c.rect(10, 38, 21, 45, dwd[0])
    c.rect(12, 41, 19, 45, kur[0])  # dark space between stool legs
    c.vline(11, 39, 45, dwd[3])
    c.vline(20, 39, 45, dwd[2])
    c.hline(11, 20, 42, dwd[2])
    # Plush crimson silk round/oval cushion top on stool (y=36..39)
    c.ellipse(15.5, 37.5, 5.8, 2.2, mp[0])
    c.ellipse(15.5, 37.3, 4.8, 1.5, red[3])
    c.hline(12, 17, 36, red[4])
    c.px(13, 36, pnk[4])
    c.px(15, 37, org[5])  # central gold tuft button
    c.px(16, 37, org[4])

    # --- Lacquered Vanity Table Body & Twin Drawers (x=3..28, y=20..34) ---
    # 3/4 Tabletop plane (x=2..29, y=19..26)
    c.rect(2, 19, 29, 26, dwd[0])
    c.px(2, 19, None)
    c.px(29, 19, None)
    for y in range(20, 26):
        for x in range(3, 29):
            if y == 20 or x == 3:
                col = wod[5] if x < 22 else wod[4]
            elif y == 25:
                col = wod[4]
            elif 5 <= x <= 26 and 21 <= y <= 24:
                # Lustrous dark vermilion-brown lacquer inlay surface
                col = aka[3] if (x + y < 38) else aka[2]
            else:
                col = dwd[3]
            c.px(x, y, col)

    # Front table rim & twin carved drawers (x=3..28, y=27..33)
    c.rect(3, 27, 28, 33, dwd[0])
    c.hline(4, 27, 27, dwd[4])
    # Left drawer (x=5..14, y=28..31) & Right drawer (x=17..26, y=28..31)
    for dx0, dx1 in ((5, 14), (17, 26)):
        c.rect(dx0, 28, dx1, 31, mp[1])
        c.hline(dx0, dx1, 28, aka[3])
        c.hline(dx0 + 1, dx1 - 1, 29, mp[2])
        # Brass flower pull handle
        mx = (dx0 + dx1) // 2
        c.px(mx, 29, org[5])
        c.px(mx + 1, 29, org[4])
        c.px(mx, 30, org[3])
    # Center divider & scalloped knee-hole apron at y=32..34
    c.vline(15, 28, 32, dwd[3])
    c.vline(16, 28, 32, dwd[2])
    c.hline(4, 8, 34, dwd[0])
    c.hline(23, 27, 34, dwd[0])
    c.px(5, 33, org[4])
    c.px(26, 33, org[4])

    # --- Carved Rosewood Mirror Stand (jingjia 鏡架) on Tabletop (x=8..23, y=14..22) ---
    # 3/4 stand base feet resting on tabletop
    c.rect(9, 19, 22, 22, dwd[0])
    c.hline(10, 21, 20, dwd[3])
    c.hline(10, 21, 21, dwd[2])
    c.px(11, 21, org[4])
    c.px(20, 21, org[4])
    # Upward-scrolling cloud/dragon side brackets (x=7..9 and x=22..24, y=12..20)
    for sx, is_l in ((7, True), (23, False)):
        c.vline(sx, 13, 19, dwd[0])
        c.vline(sx + (1 if is_l else -1), 12, 20, dwd[3] if is_l else dwd[2])
        c.px(sx, 12, org[4])  # gilt scroll tip

    # --- Round Polished Bronze Mirror (청동 거울, cx=15.5, cy=10.5, r=7.5) ---
    cx, cy = 15.5, 10.5
    # Top carved finial crown above bronze mirror (x=13..18, y=1..3)
    c.rect(14, 1, 17, 3, dwd[0])
    c.px(15, 1, org[5])
    c.px(16, 1, org[4])
    c.hline(14, 17, 2, dwd[3])

    for y in range(3, 19):
        for x in range(7, 25):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= 7.6:
                if dist >= 6.5:
                    # Outer darkwood & antique bronze rim outline
                    c.px(x, y, dwd[0] if (dx + dy > 1) else cha[2])
                elif dist >= 5.3:
                    # Beveled cast bronze bezel ring with top-left metallic gleam
                    if dx + dy < -3:
                        c.px(x, y, org[5])
                    elif dx + dy < 2:
                        c.px(x, y, cha[6])
                    else:
                        c.px(x, y, cha[4])
                else:
                    # Highly polished warm silver-bronze mirror surface + diagonal reflection
                    diag = dx * 0.8 + dy * 1.1
                    if -3.2 <= diag <= -1.2:
                        c.px(x, y, wht[6])  # bright specular streak
                    elif -4.8 <= diag < -3.2 or (-1.2 < diag <= 0.6):
                        c.px(x, y, cha[7])  # warm pale bronze reflection
                    elif 1.8 <= diag <= 3.0:
                        c.px(x, y, crm[5])  # secondary gleam
                    elif dx + dy > 4.0:
                        c.px(x, y, cha[5])  # lower-right warm bronze depth
                    else:
                        c.px(x, y, crm[4] if dx < 0 else cha[6])

    # --- Tiered Vermilion Lacquer Comb Box (화장함) on Left Tabletop (x=3..9, y=18..24) ---
    c.rect(3, 18, 9, 24, mp[0])
    # 3/4 lid top plane (y=18..20)
    c.rect(4, 18, 8, 20, red[3])
    c.hline(4, 7, 18, red[4])
    c.px(5, 19, org[5])  # gold floral inlay on lid
    c.px(6, 19, pnk[4])
    # Front face of comb box with tiny gold clasp (y=21..23)
    c.rect(4, 21, 8, 23, red[2])
    c.hline(4, 8, 21, mp[1])  # lid seam
    c.px(6, 22, org[5])
    # Wooden comb peeking slightly beside box (x=9..11, y=23..24)
    c.hline(9, 11, 23, cha[6])
    c.px(10, 24, cha[5])

    # --- Porcelain Rouge Jar & Jade Hairpin on Right Tabletop (x=22..27, y=19..24) ---
    # Tiny white porcelain rouge pot with crimson lid (x=23..26, y=19..23)
    c.rect(23, 20, 26, 23, dwd[1])
    c.rect(24, 21, 25, 22, wht[6])
    c.px(25, 22, crm[4])
    c.hline(24, 25, 19, red[4])  # crimson rouge cover
    c.px(24, 20, red[3])
    c.px(25, 20, mp[2])
    # Jade hairpin lying diagonally at front-right (x=21..25, y=24)
    c.px(21, 24, org[5])
    c.px(22, 24, mid[5])
    c.px(23, 24, mid[6])
    c.px(24, 23, mid[4])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-rm-pipa — 48x32px (3x2, Class A)
# 비파·피리 놓인 기루 연주 좌식 평상 — Silk-cushioned low performance dais
# holding a carved wooden pipa lute and flute.
# ---------------------------------------------------------------------------
def make_rm_pipa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadow under low dais platform and four curved feet
    c.rect(3, 27, 44, 29, kur[0])
    c.px(3, 29, None)
    c.px(44, 29, None)

    # --- Low Carved Rosewood Performance Dais (평상 / 榻, x=2..45, y=7..28) ---
    # 3/4 Top frame & woven rattan/heartwood mat plane (x=2..45, y=7..21)
    c.rect(2, 7, 45, 22, dwd[0])
    c.px(2, 7, None)
    c.px(45, 7, None)
    # Outer rosewood mitered border around top plane
    c.frame(3, 8, 44, 21, dwd[3])
    c.hline(4, 43, 8, wod[5])
    c.vline(3, 8, 20, wod[4])
    c.hline(4, 43, 21, wod[4])
    # Fine woven bamboo/heartwood mat inlay inside dais top (x=5..42, y=9..20)
    c.frame(4, 9, 43, 20, dwd[1])
    for y in range(10, 20):
        for x in range(5, 43):
            weave = ((x // 2) + y) % 3
            if weave == 0:
                col = cha[6] if (x + y < 38) else cha[5]
            elif weave == 1:
                col = flw[4]
            else:
                col = cha[5] if x < 30 else flw[3]
            c.px(x, y, col)

    # Front carved waist, crimson lacquer panels, and four scroll feet (y=22..28)
    c.hline(3, 44, 22, dwd[0])
    c.rect(3, 23, 44, 25, dwd[2])
    # Three recessed vermilion & gilt scroll panels along front apron
    for px0, px1 in ((7, 16), (19, 28), (31, 40)):
        c.rect(px0, 23, px1, 24, mp[1])
        for xx in range(px0 + 1, px1, 3):
            c.px(xx, 23, org[4])
            c.px(xx + 1, 24, red[3])
    c.hline(3, 44, 25, dwd[0])
    # Hollow under-dais clearance with 4 sculpted tiger-claw/scroll feet (x=3..7, 16..18, 29..31, 40..44)
    c.rect(7, 26, 40, 27, kur[0])
    for fx0, fx1 in ((3, 6), (41, 44)):
        c.rect(fx0, 25, fx1, 28, dwd[0])
        c.rect(fx0 + 1, 25, fx1 - 1, 27, dwd[3] if fx0 < 10 else dwd[2])
        c.px(fx0 + 1, 26, org[4])  # brass corner bracket

    # --- Plush Embroidered Crimson Silk Performer Cushion on Left (x=6..21, y=9..19) ---
    # Soft cushion cast shadow on woven mat
    c.hline(7, 21, 19, dwd[1])
    c.vline(21, 11, 19, dwd[1])
    c.rect(6, 9, 20, 18, mp[0])
    for y in range(10, 18):
        for x in range(7, 20):
            if y == 10 or x == 7:
                col = red[4]
            elif y == 17 or x == 19:
                col = mp[2]
            else:
                col = red[3] if (x + y) % 4 != 0 else red[2]
            c.px(x, y, col)
    # Gold brocade inner border & central peony medallion on cushion
    c.frame(8, 11, 18, 16, org[4])
    c.px(8, 11, org[5])
    draw_peony_blossom(c, 13, 13, 2, red[2], pnk[4], pnk[5], org[5])
    # Four golden silk corner tassels on cushion
    for tx, ty in ((6, 9), (20, 9), (6, 18), (20, 18)):
        c.px(tx, ty, org[5])

    # --- Carved Wooden Pipa Lute (비파 琵琶) Resting Diagonally on Silk Stand (x=22..43, y=4..18) ---
    # Low darkwood cradle block under pipa body (x=25..31, y=15..17)
    c.rect(25, 15, 31, 17, dwd[0])
    c.hline(26, 30, 16, dwd[3])

    # Pear-shaped pipa soundboard tilted diagonally (body center ~ (28.5, 12.5), neck up-right to (42, 5))
    # First draw darkwood back shell / 3/4 rim thickness shifted +1px down-right
    for y in range(5, 19):
        for x in range(21, 43):
            # Rotate coordinates along -26 deg axis from body center (28.5, 12.5)
            dx = x - 28.5
            dy = y - 12.5
            u = dx * 0.89 - dy * 0.45   # along neck (+u = up-right)
            v = dx * 0.45 + dy * 0.89   # perpendicular width
            # Pear profile: wider rounded belly at u in [-6.0..1.5], tapering smoothly to neck u in [1.5..8.5]
            if -6.2 <= u <= 8.5:
                if u < 1.5:
                    t = (u + 6.2) / 7.7  # 0 at bottom bout, 1 at shoulder
                    half_w = 4.3 * math.sin(math.pi * (0.18 + 0.74 * (1.0 - t * 0.55)))
                else:
                    t = (u - 1.5) / 7.0
                    half_w = max(1.15, 2.7 * (1.0 - 0.58 * t))
                if abs(v) <= half_w + 0.85:
                    c.px(x, y, dwd[0])
                    if y + 1 <= 18:
                        c.px(x, y + 1, dwd[0])  # 3/4 lower body thickness

    # Fill warm golden-amber wutong/pearwood pipa soundboard & fretted neck
    for y in range(5, 18):
        for x in range(22, 43):
            dx = x - 28.5
            dy = y - 12.5
            u = dx * 0.89 - dy * 0.45
            v = dx * 0.45 + dy * 0.89
            if -5.5 <= u <= 8.2:
                if u < 1.5:
                    t = (u + 5.5) / 7.0
                    half_w = 3.6 * math.sin(math.pi * (0.20 + 0.72 * (1.0 - t * 0.55)))
                else:
                    t = (u - 1.5) / 6.7
                    half_w = max(0.8, 2.1 * (1.0 - 0.55 * t))
                if abs(v) <= half_w:
                    if u >= 2.2:
                        # Rosewood fretted neck with ivory/bamboo fret ridges
                        col = dwd[3] if int(round(u)) % 2 == 0 else cha[6]
                    else:
                        # Warm golden soundboard shaded top-left to bottom-right
                        if v < -1.0:
                            col = cha[7]
                        elif v < 1.2:
                            col = org[5] if u < -1.0 else cha[6]
                        else:
                            col = cha[5]
                    c.px(x, y, col)

    # Curved pipa pegbox (곡항 曲項) & 4 ivory tuning pegs at upper-right (x=39..43, y=4..8)
    c.line(39, 7, 42, 5, dwd[0])
    c.line(40, 8, 43, 6, dwd[2])
    c.px(40, 4, crm[6])
    c.px(42, 4, crm[6])
    c.px(43, 7, crm[5])
    c.px(41, 8, crm[5])
    # Dark rosewood string bridge (fushou 覆手) on lower belly + fine taut strings
    c.line(25, 13, 27, 16, dwd[1])
    c.px(26, 14, org[4])
    c.line(27, 14, 38, 8, wht[5])
    c.line(26, 13, 37, 7, cha[7])
    # Decorative crimson silk knot hanging from pipa headstock
    c.px(42, 8, red[4])
    c.px(42, 9, red[3])

    # --- Transverse Bamboo Flute (피리 / 笛子) & Celadon Tea Cup at Front (y=17..20) ---
    # Bamboo dizi resting along x=19..34, y=19..20
    c.hline(19, 34, 20, dwd[1])  # subtle contact shadow on mat
    for x in range(19, 35):
        if x in (22, 27, 32):
            c.px(x, 19, dwd[1])  # dark silk binding rings
        elif x == 24:
            c.px(x, 19, dwd[0])  # embouchure blow-hole
        else:
            c.px(x, 19, cha[7] if x < 28 else cha[6])
    # Crimson tassel hanging off left end of flute
    c.px(18, 19, red[4])
    c.px(17, 20, red[3])
    c.px(18, 20, mp[2])

    # Small celadon jade tea cup at upper-right corner of dais (x=37..40, y=14..17)
    c.rect(37, 14, 40, 17, mid[1])
    c.rect(38, 14, 39, 16, mid[6])
    c.px(38, 14, wht[6])
    c.px(39, 15, mid[4])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-rm-lamp — 32x48px (2x3, Class A)
# 오색 비단 수술 달린 대형 궁등 스탠드 — Ornate hexagonal painted-silk palace
# lantern on a tall carved rosewood stand.
# ---------------------------------------------------------------------------
def make_rm_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    fol = R["foliage"]
    blu = R["blue"]
    pnk = R["pink"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadow under carved cross-base stand
    c.ellipse(15.5, 44.0, 10.5, 2.5, kur[0])

    # --- Carved Rosewood Cross-Footed Floor Base (x=6..25, y=38..45) ---
    # Back-to-front & left-to-right scrolled bracket feet
    c.rect(6, 41, 25, 44, dwd[0])
    c.px(6, 41, None)
    c.px(25, 41, None)
    # 3/4 top edge of horizontal scrolled base arms
    c.hline(7, 24, 41, wod[4])
    c.hline(8, 15, 41, wod[5])
    c.hline(7, 24, 42, dwd[3])
    c.hline(7, 24, 43, dwd[2])
    # Center stepped lotus plinth & forward foot (x=12..19, y=38..45)
    c.rect(12, 38, 19, 45, dwd[0])
    c.rect(13, 38, 18, 40, dwd[3])
    c.hline(13, 17, 38, org[4])  # brass lotus collar
    c.px(14, 38, org[5])
    c.rect(14, 41, 17, 44, wod[4])
    c.px(14, 42, wod[5])
    # Small hollow arch cutouts under left/right feet
    c.rect(9, 44, 12, 44, kur[0])
    c.rect(19, 44, 22, 44, kur[0])

    # --- Tall Turned Rosewood Stand Column (x=14..17, y=24..38) ---
    c.rect(14, 24, 17, 38, dwd[0])
    for y in range(25, 38):
        c.px(15, y, wod[4] if y % 4 != 0 else org[4])
        c.px(16, y, dwd[2] if y % 4 != 0 else org[3])
    # Carved cloud-scroll cradle arms supporting lantern base (x=10..21, y=24..27)
    c.line(10, 24, 14, 27, dwd[0])
    c.line(11, 24, 14, 26, dwd[3])
    c.line(21, 24, 17, 27, dwd[0])
    c.line(20, 24, 17, 26, dwd[2])

    # --- Grand Hexagonal Painted-Silk Palace Lantern (궁등 宮燈, x=4..27, y=2..25) ---
    # Top carved gilded finial & 3/4 hexagonal canopy cap (y=2..9)
    c.rect(14, 2, 17, 4, dwd[0])
    c.px(15, 2, org[5])
    c.px(16, 2, org[4])
    c.hline(14, 17, 3, red[3])

    # Sloped 3/4 hexagonal darkwood-and-vermilion lantern roof (y=4..8, widening x=11..20 -> x=5..26)
    for idx_r, y in enumerate(range(4, 9)):
        half = 4 + int(idx_r * 1.6)
        x0, x1 = 15 - half, 16 + half
        c.hline(x0, x1, y, dwd[0])
        for x in range(x0 + 1, x1):
            if x in (11, 20):
                c.px(x, y, dwd[3])  # hexagonal roof ridge ribs
            elif x < 16:
                c.px(x, y, red[3] if y < 7 else red[4])
            else:
                c.px(x, y, red[2] if y < 7 else mp[2])
    # Upturned dragon-horn eaves tips at y=7..9 (x=3..5 and x=26..28)
    c.px(3, 7, org[5])
    c.px(4, 8, org[4])
    c.px(28, 7, org[4])
    c.px(27, 8, org[3])
    c.hline(4, 27, 9, dwd[0])
    c.hline(6, 25, 9, org[4])  # upper gilt fretwork band

    # Three visible 3/4 Hexagonal Painted-Silk Faces (y=10..21):
    # Left angled facet: x=6..10 | Center wide front facet: x=11..20 | Right angled facet: x=21..25
    c.rect(5, 10, 26, 21, dwd[0])
    for y in range(10, 22):
        # Vertical carved rosewood corner struts at x=5, 11, 20, 26
        c.px(5, y, dwd[0])
        c.px(11, y, dwd[2])
        c.px(20, y, dwd[1])
        c.px(26, y, dwd[0])

        # Left silk facet (x=6..10): warm amber-cream silk glow
        for x in range(6, 11):
            c.px(x, y, cha[7] if (12 <= y <= 18 and x >= 8) else cha[6])
        # Center front silk facet (x=12..19): bright glowing candle-lit cream-gold silk
        for x in range(12, 20):
            dist_c = math.hypot(x - 15.5, y - 15.5)
            if dist_c < 2.3:
                col = wht[6]  # inner warm flame core glow through silk
            elif dist_c < 4.5:
                col = org[5]
            elif y in (10, 21):
                col = red[2]  # tiny lattice silk border top & bottom
            else:
                col = cha[7]
            c.px(x, y, col)
        # Right silk facet (x=21..25): slightly shaded warm amber silk
        for x in range(21, 26):
            c.px(x, y, cha[6] if (13 <= y <= 18 and x <= 23) else cha[5])

    # Delicate hand-painted crimson plum blossom branch on the silk panels!
    c.line(13, 19, 17, 13, dwd[3])
    c.px(14, 14, red[4])
    c.px(15, 13, pnk[4])
    c.px(17, 15, red[3])
    c.px(18, 14, pnk[5])
    c.px(16, 17, mid[4])
    # Tiny painted blossom hint on left & right silk panels
    c.px(8, 15, red[3])
    c.px(9, 14, pnk[4])
    c.px(23, 16, red[2])
    c.px(22, 15, mid[3])

    # Lower hexagonal carved rosewood & gilt base collar of lantern (y=22..24, x=6..25)
    c.rect(6, 22, 25, 23, dwd[0])
    c.hline(7, 24, 22, org[4])
    c.hline(8, 23, 23, red[2])
    c.hline(9, 22, 24, dwd[0])

    # --- Five-Colored Silk Tassels (오색 비단 수술) ---
    # 1) Short eaves corner tassels hanging from upper eaves (x=4 and x=27, y=9..15)
    c.px(4, 9, org[5])
    c.vline(4, 10, 14, red[4])
    c.px(4, 15, red[3])
    c.px(27, 9, org[4])
    c.vline(27, 10, 14, fol[5])
    c.px(27, 15, fol[4])

    # 2) Five rich multi-colored silk tassels hanging below lantern base ribs (y=24..34)
    # Left-outer (crimson), Left-inner (jade green), Center-front (imperial gold), Right-inner (azure blue), Right-outer (peony pink)
    tassels = [
        (7, 31, red[4], red[3]),
        (11, 33, fol[5], fol[4]),
        (15, 34, org[5], org[4]),
        (20, 33, blu[4], blu[3]),
        (24, 31, pnk[4], pnk[3]),
    ]
    for tx, y_end, hi_col, lo_col in tassels:
        if tx == 15:
            # Offset center tassel 1px left of column highlight so it drapes visibly in front!
            c.px(15, 24, wht[6])  # jade bead knot
            for ty in range(25, y_end + 1):
                c.px(15, ty, hi_col if ty < 30 else lo_col)
        else:
            c.px(tx, 24, org[5])  # gold bead knot
            c.px(tx, 25, wht[5])  # pearl spacer
            for ty in range(26, y_end + 1):
                c.px(tx, ty, hi_col if ty < (y_end - 2) else lo_col)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-rm-tbl — 48x32px (3x2, Class A)
# 술상 차려진 난간 옆 2인 풍류 찻상 — Intimate carved tea table with porcelain
# wine flask, peaches, and two cushioned stools.
# ---------------------------------------------------------------------------
def make_rm_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    mid = R["midori"]
    fol = R["foliage"]
    kur = R["kuro"]

    # Ground contact shadows under left stool, center wine table, and right stool
    c.ellipse(6.5, 26.5, 5.2, 2.2, kur[0])
    c.ellipse(40.5, 26.5, 5.2, 2.2, kur[0])
    c.rect(13, 26, 34, 29, kur[0])
    c.px(13, 29, None)
    c.px(34, 29, None)

    # --- Helper for Left & Right Carved Rosewood Drum Stools (좌돈 坐墩) ---
    for sx0, is_left_stool in ((2, True), (36, False)):
        cx_s = sx0 + 4.5
        # Barrel-shaped carved wood drum body (y=15..26, width 10px)
        for y in range(15, 27):
            bulge = 1 if 18 <= y <= 23 else 0
            x_l = sx0 + 1 - bulge
            x_r = sx0 + 8 + bulge
            c.hline(x_l, x_r, y, dwd[0])
            if y in (15, 26):
                continue
            for x in range(x_l + 1, x_r):
                # Openwork coin/window cutouts in middle band (y=19..22)
                if 19 <= y <= 22 and x in (sx0 + 3, sx0 + 6):
                    c.px(x, y, kur[0])
                elif y in (17, 24):
                    # Brass stud band around drum stool
                    c.px(x, y, org[4] if (x % 2 == 0) else dwd[3])
                else:
                    c.px(x, y, wod[4] if x < cx_s else dwd[2])
        # Plush 3/4 Crimson Embroidered Silk Cushion on top of drum stool (y=12..16)
        c.ellipse(cx_s, 14.3, 4.8, 2.4, mp[0])
        c.ellipse(cx_s, 14.1, 3.9, 1.7, red[3] if is_left_stool else red[2])
        c.hline(int(cx_s - 2), int(cx_s + 1), 13, red[4])
        c.px(int(cx_s - 1), 13, pnk[4])
        c.px(int(cx_s), 14, org[5])  # golden silk button tuft

    # --- Central Intimate Carved Rosewood Tea & Wine Table (x=12..35, y=6..28) ---
    # Back table legs visible behind stretcher (x=15..16, x=31..32, y=20..26)
    for bx in (15, 31):
        c.rect(bx, 20, bx + 1, 26, dwd[0])
        c.vline(bx + 1, 20, 25, dwd[1])

    # Lower horizontal stretcher rail connecting table legs (y=24..25)
    c.rect(15, 24, 32, 25, dwd[0])
    c.hline(16, 31, 24, dwd[3])

    # Front table legs with carved cloud knees (x=13..15 and x=32..34, y=18..28)
    for lx, is_l in ((13, True), (32, False)):
        c.rect(lx, 18, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 19, 27, wod[4] if is_l else dwd[2])
        c.px(lx + 1, 27, org[4])

    # Carved openwork waisted front apron (x=14..33, y=18..21)
    c.rect(14, 18, 33, 21, dwd[0])
    c.hline(15, 32, 18, dwd[3])
    c.rect(16, 19, 31, 20, mp[1])
    for xx in range(17, 31, 3):
        c.px(xx, 19, org[4])
        c.px(xx + 1, 20, red[3])
    c.px(23, 19, org[5])
    c.px(24, 19, org[4])

    # 3/4 Rectangular Tabletop with mitered rosewood frame & warm burled wood panel (x=12..35, y=6..17)
    c.rect(12, 6, 35, 17, dwd[0])
    c.px(12, 6, None)
    c.px(35, 6, None)
    c.frame(13, 7, 34, 16, wod[4])
    c.hline(14, 33, 7, wod[5])
    c.vline(13, 7, 15, wod[5])
    for y in range(8, 16):
        for x in range(14, 34):
            if x in (14, 33) or y in (8, 15):
                col = dwd[3]
            else:
                col = flw[4] if (x + y < 38) else flw[3]
                if (x * 3 + y) % 7 == 0:
                    col = cha[6] if x < 25 else flw[2]
            c.px(x, y, col)

    # --- Banquet Spread on Tabletop: Porcelain Wine Flask, Cups & Peaches ---
    # 1) Blue-and-white porcelain wine flask (청화백자 주병, x=20..25, y=2..12)
    c.hline(20, 25, 12, dwd[1])  # contact shadow on tabletop
    # Pear-bellied porcelain body (x=20..25, y=6..11)
    c.rect(20, 6, 25, 11, blu[1])
    c.rect(21, 6, 24, 10, wht[6])
    c.vline(24, 6, 10, crm[4])
    # Slender neck & flared spout/crimson silk cork (x=22..23, y=2..5)
    c.rect(21, 3, 24, 5, blu[1])
    c.vline(22, 3, 5, wht[6])
    c.vline(23, 3, 5, crm[5])
    c.hline(22, 23, 2, red[4])  # crimson cloth stopper
    # Cobalt-blue floral belly motifs + arched handle on right (x=25..26, y=5..9)
    c.px(21, 8, blu[4])
    c.px(22, 9, blu[3])
    c.px(23, 8, blu[4])
    c.px(22, 6, blu[3])
    c.vline(26, 5, 8, blu[2])
    c.px(25, 5, wht[5])
    c.px(25, 9, blu[2])

    # 2) Two tiny porcelain wine cups filled with amber wine (left x=15..18, y=10..13; right x=29..32, y=8..11)
    for cx0, cy0 in ((15, 10), (29, 8)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, blu[1])
        c.hline(cx0 + 1, cx0 + 2, cy0, org[5])      # golden wine meniscus
        c.hline(cx0 + 1, cx0 + 2, cy0 + 1, wht[6])  # white porcelain cup wall
        c.px(cx0 + 2, cy0 + 1, blu[4])              # tiny blue glaze dot

    # 3) Celadon dish of plump rosy peaches (복숭아 안주 접시, x=24..32, y=11..15)
    c.ellipse(28.0, 13.5, 4.2, 2.0, mid[1])
    c.ellipse(28.0, 13.3, 3.3, 1.3, mid[5])
    # Three plump rosy-cream longevity peaches piled on dish
    for px_c, py_c in ((26, 12), (29, 12), (28, 13)):
        c.rect(px_c, py_c, px_c + 1, py_c + 1, pnk[4])
        c.px(px_c, py_c, crm[6])      # creamy highlight
        c.px(px_c + 1, py_c, red[4])  # rosy peach tip
    # Crisp green peach leaf accent
    c.px(30, 13, fol[5])
    c.px(25, 13, fol[4])

    # 4) Folded ivory chopsticks / small jade snack saucer at front-left (x=16..19, y=14)
    c.hline(16, 19, 14, cha[7])
    c.hline(16, 19, 15, dwd[2])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-rm-ward — 48x48px (3x3, Class A)
# 자개 상감 고급 의류 장롱 — Dark lacquered wardrobe cabinet decorated with
# delicate floral trim and brass plates.
# ---------------------------------------------------------------------------
def make_rm_ward() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    mid = R["midori"]
    pnk = R["pink"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]

    # Ground contact shadow beneath four cabinet legs & apron
    c.rect(5, 44, 42, 46, kur[0])
    c.px(5, 46, None)
    c.px(42, 46, None)

    # --- 3/4 Top Overhanging Cornice & Lacquered Cabinet Roof Plane (x=4..43, y=2..10) ---
    # Stepped back-to-front 3/4 top rectangle
    for y in range(2, 10):
        inset = 1 if y < 4 else 0
        x0, x1 = 4 + inset, 43 - inset
        c.hline(x0, x1, y, dwd[0])
        if y == 2:
            c.hline(x0 + 1, x1 - 1, y, wod[4])
        elif y == 9:
            # Bright front cornice edge molding
            c.hline(x0 + 1, x1 - 1, y, wod[5])
            c.hline(x0 + 2, 26, y, R["cedar"][4])
        else:
            # Polished dark lacquer top plane with subtle top-left reflection sheen
            for x in range(x0 + 1, x1):
                if x == x0 + 1:
                    col = wod[4]
                elif x == x1 - 1:
                    col = dwd[2]
                elif x + y * 2 < 34:
                    col = asp[3]
                elif x + y * 2 < 46:
                    col = asp[2]
                else:
                    col = asp[1]
                c.px(x, y, col)
    # Brass corner caps on top cornice
    for cx0 in (5, 41):
        c.rect(cx0, 9, cx0 + 1, 10, org[4])
    c.px(5, 9, org[5])

    # --- Main Dark-Lacquered Wardrobe Body (x=5..42, y=10..40) ---
    c.rect(5, 10, 42, 40, dwd[0])
    # Outer darkwood stiles (left x=6..7, right x=40..41) & top/mid/bottom rails
    c.rect(6, 10, 41, 39, dwd[2])
    c.vline(6, 10, 39, wod[3])
    c.hline(6, 41, 10, dwd[1])  # cornice shadow under overhang

    # Upper Twin Lacquered Doors: Left door (x=8..23, y=12..33) & Right door (x=24..39, y=12..33)
    for dx0, dx1, is_left in ((8, 23, True), (24, 39, False)):
        c.rect(dx0, 12, dx1, 33, kur[0])
        for y in range(13, 33):
            for x in range(dx0 + 1, dx1):
                # Deep mirror-polished black-plum lacquer with subtle diagonal gloss
                gloss = (x - dx0) + (y - 13)
                if gloss in (4, 5, 6) and is_left:
                    col = asp[2]
                elif gloss in (3, 4):
                    col = asp[1]
                else:
                    col = kur[1] if (x + y < 52) else asp[0]
                c.px(x, y, col)
        # Delicate gold/mother-of-pearl inner hairline fillet frame inside each door
        c.frame(dx0 + 1, 13, dx1 - 1, 32, asp[2])
        # Iridescent floral scroll corner accents on each door
        for cx_c, cy_c in ((dx0 + 2, 14), (dx1 - 2, 14), (dx0 + 2, 31), (dx1 - 2, 31)):
            c.px(cx_c, cy_c, tel[5])
            c.px(cx_c + (1 if cx_c < (dx0 + dx1) // 2 else -1), cy_c, pnk[4])

    # Center vertical door seam at x=23..24
    c.vline(23, 12, 33, dwd[0])
    c.vline(24, 12, 33, asp[1])

    # --- Iridescent Mother-of-Pearl Inlay (자개 상감: Plum/Peony Tree & Cranes) ---
    # Flowing pearlescent tree trunk & branches curving up left door & across right door
    branch_pts = [
        # Left door blossoming branch rising from bottom-left toward center
        (11, 30, tel[4]), (12, 29, tel[5]), (13, 28, gls[5]), (14, 26, tel[4]),
        (14, 25, gls[6]), (15, 23, tel[5]), (16, 21, mid[5]), (15, 19, tel[5]),
        (13, 18, gls[5]), (12, 17, tel[4]), (17, 20, gls[5]), (18, 18, tel[5]),
        # Right door cascading branch & crane motif
        (29, 30, tel[4]), (30, 28, gls[5]), (31, 27, tel[5]), (32, 25, mid[5]),
        (33, 23, gls[6]), (34, 21, tel[4]), (35, 19, mid[5]), (32, 20, tel[5]),
        (30, 18, gls[5]),
    ]
    for bx, by, bcol in branch_pts:
        c.px(bx, by, bcol)

    # Shimmering nacreous peony/plum blossoms (pink + ice-blue + pure white pearl)
    nacre_flowers = [
        (12, 16, pnk[5], wht[6], gls[6]),
        (18, 17, gls[6], wht[6], pnk[4]),
        (14, 23, pnk[4], pnk[5], wht[6]),
        (35, 18, pnk[5], wht[6], gls[6]),
        (30, 17, gls[6], wht[6], tel[5]),
        (34, 25, pnk[4], wht[6], mid[6]),
    ]
    for fx, fy, c1, c2, c3 in nacre_flowers:
        c.px(fx, fy, c2)
        c.px(fx - 1, fy, c1)
        c.px(fx + 1, fy, c3)
        c.px(fx, fy - 1, c1)
        c.px(fx, fy + 1, tel[5])

    # Pair of miniature mother-of-pearl flying cranes (upper-left & upper-right)
    # Left crane at (15, 15)
    c.px(15, 15, wht[6])
    c.px(14, 14, gls[6])
    c.px(16, 14, crm[6])
    c.px(17, 15, tel[5])
    # Right crane at (33, 15)
    c.px(33, 15, wht[6])
    c.px(32, 14, gls[6])
    c.px(34, 14, pnk[5])
    c.px(35, 15, crm[6])

    # --- Large Circular Engraved Brass Medallion Lockplate (x=19..28, y=18..27) ---
    for y in range(18, 28):
        for x in range(19, 29):
            dist = math.hypot(x - 23.5, y - 22.5)
            if dist <= 4.3:
                if dist >= 3.5:
                    c.px(x, y, org[2] if (x + y > 46) else org[4])
                elif (x - 23) + (y - 22) < -1:
                    c.px(x, y, org[5])
                elif (x - 23) + (y - 22) <= 2:
                    c.px(x, y, cha[6])
                else:
                    c.px(x, y, org[3])
    # Vertical brass latch bar & twin drop pulls on center medallion
    c.vline(23, 20, 25, dwd[1])
    c.px(22, 23, wht[6])
    c.px(25, 23, org[5])
    c.px(22, 24, org[4])
    c.px(25, 24, org[4])

    # Brass outer hinge plates on left (x=7..8) and right (x=39..40) door stiles
    for hy in (15, 29):
        c.rect(7, hy, 8, hy + 2, org[4])
        c.px(7, hy, org[5])
        c.rect(39, hy, 40, hy + 2, org[3])
        c.px(39, hy, org[4])

    # --- Lower Twin Drawers & Carved Base Apron + Corner Legs (y=34..45) ---
    c.hline(6, 41, 34, dwd[3])
    # Left drawer (x=8..22, y=35..38) & Right drawer (x=25..39, y=35..38)
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 35, dx1, 38, kur[1])
        c.frame(dx0, 35, dx1, 38, asp[2])
        # Mother-of-pearl vine sprig + brass bail pull in drawer center
        mx = (dx0 + dx1) // 2
        c.px(mx - 3, 36, tel[5])
        c.px(mx + 3, 37, pnk[4])
        c.hline(mx - 1, mx + 1, 36, org[5])
        c.px(mx, 37, org[3])

    # Carved base molding & cloud-scroll apron with four corner feet (y=40..45)
    c.hline(5, 42, 40, dwd[0])
    c.rect(6, 41, 41, 42, dwd[2])
    c.px(23, 41, org[4])
    c.px(24, 41, org[4])
    # Hollow floor gap in center (x=10..37, y=43..45)
    c.rect(10, 43, 37, 45, kur[0])
    c.hline(12, 35, 43, dwd[0])
    # Four sturdy corner cabinet feet (x=5..9 and x=38..42, y=40..45)
    for fx0, is_l in ((5, True), (38, False)):
        c.rect(fx0, 40, fx0 + 4, 45, dwd[0])
        c.rect(fx0 + 1, 41, fx0 + 3, 44, dwd[3] if is_l else dwd[2])
        c.hline(fx0 + 1, fx0 + 3, 44, org[4] if is_l else org[3])  # brass foot cuff

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-rm-scrn — 48x48px (3x3, Class A)
# 모란 자수 원형 반투명 비단 병풍 — Round rosewood-framed translucent silk
# embroidery screen depicting blooming peonies.
# ---------------------------------------------------------------------------
def make_rm_scrn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    mp = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    mid = R["midori"]
    fol = R["foliage"]
    blu = R["blue"]
    kur = R["kuro"]

    # Ground contact shadow beneath wide 3/4 trestle shoe feet
    c.rect(6, 43, 41, 45, kur[0])
    c.ellipse(10.0, 44.0, 5.0, 2.0, kur[0])
    c.ellipse(37.0, 44.0, 5.0, 2.0, kur[0])

    # --- Carved Rosewood Trestle Stand & Scroll Cradle Brackets (x=6..41, y=28..45) ---
    # Horizontal lower carved lattice stretcher (x=12..35, y=38..42)
    c.rect(12, 38, 35, 42, dwd[0])
    c.hline(13, 34, 38, wod[4])  # 3/4 top edge of stretcher beam
    c.rect(13, 39, 34, 41, dwd[2])
    # Openwork ruyi cutouts & central gilded medallion on stand apron
    for xx in range(15, 33, 4):
        c.px(xx, 40, kur[0])
        c.px(xx + 1, 40, org[4])
    c.rect(22, 39, 25, 40, org[4])
    c.px(23, 39, org[5])

    # Left & Right 3/4 Trestle Shoe Feet extending back-to-front (x=7..12 and x=35..40, y=37..45)
    for fx0, is_l in ((7, True), (35, False)):
        c.rect(fx0, 37, fx0 + 5, 45, dwd[0])
        c.px(fx0, 37, None)
        c.px(fx0 + 5, 37, None)
        # 3/4 top surface of shoe foot (y=38..41)
        c.rect(fx0 + 1, 38, fx0 + 4, 41, flw[4] if is_l else flw[3])
        c.hline(fx0 + 1, fx0 + 4, 38, flw[5] if is_l else flw[4])
        # Front scrolled end of shoe foot (y=42..44)
        c.rect(fx0 + 1, 42, fx0 + 4, 44, dwd[3] if is_l else dwd[2])
        c.px(fx0 + 2, 43, org[4])
        # Vertical socket post rising to cradle hoop (y=31..38)
        px_s = fx0 + (3 if is_l else 1)
        c.rect(px_s, 31, px_s + 2, 38, dwd[0])
        c.vline(px_s + 1, 32, 37, wod[4] if is_l else dwd[3])

    # Curved cloud-scroll spandrel brackets embracing lower circular hoop (y=29..38)
    for dy_b in range(7):
        c.rect(11 + dy_b, 32 + dy_b // 2, 13 + dy_b, 35 + dy_b // 2, dwd[0])
        c.px(12 + dy_b, 33 + dy_b // 2, dwd[3])
        c.rect(34 - dy_b, 32 + dy_b // 2, 36 - dy_b, 35 + dy_b // 2, dwd[0])
        c.px(35 - dy_b, 33 + dy_b // 2, dwd[2])

    # --- Large Circular Rosewood Frame & Translucent Silk Disc (cx=23.5, cy=19.5, r=17.5) ---
    cx, cy = 23.5, 19.5
    for y in range(2, 38):
        for x in range(5, 43):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= 17.6:
                if dist >= 16.5:
                    # Outer dark rosewood outline (with 3/4 thickness on bottom/right)
                    c.px(x, y, dwd[0])
                elif dist >= 14.5:
                    # Carved rounded rosewood hoop frame shaded with top-left light
                    if dx + dy < -8:
                        col = wod[5]
                    elif dx + dy < 4:
                        col = wod[4] if dx < 4 else dwd[3]
                    else:
                        col = dwd[2]
                    c.px(x, y, col)
                elif dist >= 13.6:
                    # Delicate gilt-bronze / pale bamboo inner tension ring holding taut silk
                    c.px(x, y, org[5] if (dx + dy < -2) else org[3])
                else:
                    # Translucent taut silk embroidery ground: luminous sheer cream-ivory gauze!
                    # Subtle diagonal light falloff + fine woven silk shimmer
                    light = dx * 0.7 + dy * 0.9
                    weave = (x + y) % 2 == 0
                    if light < -6.0:
                        col = wht[6] if weave else crm[6]
                    elif light < 2.0:
                        col = crm[6] if weave else kin[5]
                    elif light < 9.0:
                        col = crm[5] if weave else kin[4]
                    else:
                        col = crm[4] if weave else kin[3]
                    c.px(x, y, col)

    # Top carved auspicious bat/cloud finial clasp at crown of hoop (x=21..26, y=1..3)
    c.rect(21, 2, 26, 3, dwd[0])
    c.hline(22, 25, 2, org[4])
    c.px(23, 2, org[5])

    # Brass bracket clasps where side stand posts meet the hoop (y=29..31)
    c.rect(9, 29, 11, 31, org[4])
    c.px(9, 29, org[5])
    c.rect(36, 29, 38, 31, org[3])
    c.px(36, 29, org[4])

    # --- Exquisite Peony Silk Embroidery (모란 자수) Inside the Translucent Screen ---
    # Graceful curving jade-green stems & serrated peony leaves rising from lower-left
    stem_pixels = [
        (16, 29), (17, 28), (18, 26), (19, 25), (20, 23), (21, 22),
        (23, 23), (25, 22), (27, 21), (28, 19), (20, 19), (19, 17), (18, 15),
    ]
    for sx, sy in stem_pixels:
        c.px(sx, sy, mid[3])
        c.px(sx, sy - 1, mid[4])

    # Embroidered serrated peony leaf clusters
    leaf_clusters = [
        (15, 26, -1, 0), (16, 22, -1, -1), (24, 25, 1, 1),
        (29, 23, 1, 0), (25, 16, 1, -1), (15, 18, -1, 0),
    ]
    for lx, ly, ux, uy in leaf_clusters:
        c.px(lx, ly, fol[4])
        c.px(lx + ux, ly + uy, mid[5])
        c.px(lx + ux, ly, mid[4])
        c.px(lx, ly + 1, mid[3])

    # 1) Grand main crimson-rose blooming peony at center-left (cx=20, cy=20, r=4)
    draw_peony_blossom(c, 20, 20, 4, red[2], red[4], pnk[4], org[5])
    c.px(19, 19, pnk[5])
    c.px(21, 20, org[4])
    c.px(18, 21, red[3])

    # 2) Secondary soft rose-pink peony blossom at center-right (cx=28, cy=19, r=3)
    draw_peony_blossom(c, 28, 19, 3, pnk[2], pnk[4], pnk[5], org[5])
    c.px(27, 18, wht[6])

    # 3) Delicate half-opened crimson peony bud at upper-left (cx=18, cy=13, r=2)
    draw_peony_blossom(c, 18, 13, 2, red[3], pnk[4], pnk[5], org[4])
    c.px(18, 15, fol[4])
    c.px(19, 15, mid[4])

    # 4) Embroidered azure-and-gold silk butterfly hovering at upper-right (x=28..31, y=11..13)
    c.px(29, 12, dwd[2])  # body
    c.px(28, 11, blu[5])  # upper-left wing
    c.px(28, 12, blu[4])
    c.px(30, 11, blu[4])  # upper-right wing
    c.px(30, 13, org[5])  # golden wing tail

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-rm-pot — 32x32px (2x2, Class A)
# 향 피우는 도자기 옥수수 모양 화로 — Celadon ceramic room warmer resting on
# a carved tripod stand.
# ---------------------------------------------------------------------------
def make_rm_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    mid = R["midori"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    kur = R["kuro"]

    # Ground contact shadow beneath tripod stand
    c.ellipse(15.5, 28.0, 9.5, 2.3, kur[0])

    # --- Carved Rosewood Tripod Stand (x=6..25, y=21..29) ---
    # Circular wooden cradle ring (y=21..24)
    c.ellipse(15.5, 22.8, 7.8, 2.2, dwd[0])
    c.ellipse(15.5, 22.5, 6.8, 1.5, dwd[3])
    c.hline(10, 16, 22, wod[4])
    # Three sculpted cabriole tripod legs: Left (x=6..9), Center-Front (x=14..17), Right (x=22..25)
    # Left leg
    c.rect(6, 23, 9, 28, dwd[0])
    c.vline(7, 23, 27, wod[4])
    c.vline(8, 24, 27, dwd[3])
    # Right leg
    c.rect(22, 23, 25, 28, dwd[0])
    c.vline(23, 24, 27, dwd[3])
    c.vline(24, 23, 27, dwd[2])
    # Front-center leg (slightly lower in 3/4 view: y=24..29)
    c.rect(14, 24, 17, 29, dwd[0])
    c.vline(15, 24, 28, wod[4])
    c.vline(16, 24, 28, dwd[2])
    c.px(15, 25, org[4])  # tiny brass inlay dot on front knee

    # --- Cob-Shaped Celadon Ceramic Room Warmer / Incense Brazier (옥수수 모양 청자 화로) ---
    # Plump ovoid/cob ceramic body (cx=15.5, y=10..22)
    for y in range(10, 23):
        t = (y - 10) / 12.0  # 0 at shoulder collar, 1 at base sitting in stand
        rx = 5.2 + 3.4 * math.sin(math.pi * (0.14 + 0.78 * t))
        x_l = int(round(15.5 - rx))
        x_r = int(round(15.5 + rx))
        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r or y == 22:
                # Deep celadon-ink ceramic outline (non-black)
                c.px(x, y, mid[0] if x < 16 else dwd[0])
            else:
                # Sculpted corn-cob kernel relief lobes (3px wide x 2px tall rows, staggered!)
                row_k = (y - 11) // 2
                stag = (row_k % 2)
                col_phase = (x + stag) % 3
                is_groove = ((y - 11) % 2 == 1 and col_phase == 2) or (col_phase == 2 and y > 12)
                norm_x = (x - 15.5) / max(rx, 1.0)

                if y == 10:
                    # Smooth celadon lip ring below lid
                    col = mid[6] if norm_x < -0.1 else (mid[4] if norm_x < 0.4 else mid[2])
                elif is_groove:
                    # Glaze pooled deeper jade-green inside cob kernel crevices
                    col = mid[3] if norm_x < -0.2 else (mid[2] if norm_x < 0.35 else mid[1])
                else:
                    # Raised glossy celadon kernel domes with crisp top-left specular gleam
                    if norm_x < -0.35 and y <= 16 and col_phase == 0:
                        col = wht[6]  # crisp ceramic glaze specular dot
                    elif norm_x < -0.15:
                        col = mid[6] if y < 18 else mid[5]
                    elif norm_x < 0.35:
                        col = mid[5] if col_phase == 0 else mid[4]
                    else:
                        col = mid[3] if col_phase == 0 else mid[2]
                c.px(x, y, col)

    # Molded celadon calyx leaf collar at bottom of cob body (y=21, x=10..21)
    for x in range(10, 22):
        if x % 2 == 0:
            c.px(x, 21, tel[3] if x < 17 else tel[2])

    # --- 3/4 Pierced Celadon Dome Lid & Warm Ember Glow + Fragrant Incense Wisp (y=1..10) ---
    # Elliptical lid rim collar at y=10 (x=9..22)
    c.hline(9, 22, 10, mid[1])
    c.hline(10, 16, 10, mid[6])
    c.hline(17, 21, 10, mid[4])

    # Tapered cob-husk / lotus-petal pierced dome lid (y=6..9)
    for y in range(6, 10):
        half = 3 + (y - 5)
        x0, x1 = 15 - half, 16 + half
        c.hline(x0, x1, y, mid[0])
        for x in range(x0 + 1, x1):
            if x < 15:
                col = mid[6] if (x == x0 + 2 and y <= 8) else mid[5]
            elif x <= 17:
                col = mid[4]
            else:
                col = mid[3] if x < x1 - 1 else mid[2]
            c.px(x, y, col)

    # Pierced openwork smoke vents revealing subtle warm charcoal/incense glow inside!
    c.px(13, 8, mid[0])
    c.px(14, 8, org[5])  # warm glowing incense ember peeking through lattice vent
    c.px(17, 8, mid[0])
    c.px(18, 8, org[4])
    c.px(15, 7, mid[0])
    c.px(16, 7, org[4])

    # Sculpted celadon finial knob at lid crown (x=14..17, y=4..5)
    c.rect(14, 4, 17, 5, mid[1])
    c.px(15, 4, wht[6])
    c.px(16, 4, mid[6])
    c.px(15, 5, mid[5])
    c.px(16, 5, mid[3])

    # Delicate curling wisp of pale fragrant incense smoke above finial (y=1..3)
    c.px(16, 3, crm[5])
    c.px(17, 2, wht[6])
    c.px(16, 1, crm[4])
    c.px(14, 2, crm[4])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-rm-rail — 48x16px (3x1, Class A)
# 2층 회랑 붉은 조각 목재 난간 구간 — Carved vermilion second-story tavern
# balcony balustrade.
# ---------------------------------------------------------------------------
def make_rm_rail() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    dwd = R["darkwood"]
    red = R["red"]
    mp = R["maple"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow along balcony floor sill at y=15
    c.hline(0, 47, 15, kur[0])

    # --- Continuous 3/4 Top Vermilion Handrail (fushou 扶手, y=2..5, x=4..43) ---
    c.hline(4, 43, 2, mp[0])
    c.hline(4, 43, 3, aka[5])  # bright 3/4 top surface of handrail
    # Top-left directional specular highlights along rail top
    for x in range(4, 44):
        if x % 6 != 5:
            c.px(x, 3, aka[6] if x < 28 else aka[5])
    c.hline(4, 43, 4, red[3])  # upper front bevel
    c.hline(4, 43, 5, mp[1])   # underside handrail shadow molding

    # --- Lower Sill Beam & Carved Skirt Apron (y=12..14, x=4..43) ---
    c.hline(4, 43, 12, aka[4])  # 3/4 top ledge of lower sill
    c.hline(4, 43, 13, red[2])  # front face of lower sill
    c.hline(4, 43, 14, mp[0])   # darkwood/vermilion base outline

    # --- Openwork Carved Lattice Panels (卍/亞 Wuxia Tavern Fretwork, y=6..11) ---
    # Two symmetric bays: Left bay (x=5..21) and Right bay (x=26..42)
    for bx0, bx1 in ((5, 21), (26, 42)):
        mid_x = (bx0 + bx1) // 2  # 13 and 34
        # Outer inner-frame molding inside bay
        c.vline(bx0, 6, 11, mp[1])
        c.vline(bx1, 6, 11, mp[1])

        # Central carved circular/octagonal auspicious plaque (x=mid_x-2..mid_x+2, y=6..11)
        c.rect(mid_x - 2, 7, mid_x + 2, 10, mp[0])
        c.rect(mid_x - 1, 7, mid_x + 1, 10, red[2])
        c.px(mid_x, 8, org[5])
        c.px(mid_x, 9, org[4])
        c.px(mid_x - 1, 8, org[4])
        c.px(mid_x + 1, 9, red[3])
        c.vline(mid_x, 6, 6, red[3])
        c.vline(mid_x, 11, 11, mp[2])

        # Left sub-lattice (bx0+1 .. mid_x-3) & Right sub-lattice (mid_x+3 .. bx1-1)
        # Leave crisp transparent cutouts so 2nd-story floor/void shows cleanly through!
        for sx0, sx1 in ((bx0 + 1, mid_x - 3), (mid_x + 3, bx1 - 1)):
            # Horizontal interlocking fret bars at y=8 and y=9 with stepped vertical struts
            c.hline(sx0, sx1, 8, aka[4])
            c.hline(sx0, sx1, 9, mp[1])
            # Upper vertical fret teeth at sx0+1 and sx1-1 (y=6..8)
            c.vline(sx0 + 1, 6, 8, red[3])
            c.vline(sx0 + 2, 6, 8, mp[0])
            # Lower vertical fret teeth at sx1-1 (y=9..11)
            c.vline(sx1 - 1, 9, 11, red[3])
            c.vline(sx1 - 2, 9, 11, mp[0])

        # Gilded floral boss on lower sill center
        c.px(mid_x, 13, org[5])
        c.px(mid_x - 1, 13, org[3])
        c.px(mid_x + 1, 13, org[3])

    # --- Three Sculpted Vermilion Newel Posts (왕주 望柱): Left (0..4), Center (22..25), Right (43..47) ---
    post_specs = [
        (0, 4, True),    # Left terminal post (5px wide)
        (22, 25, False), # Center intermediate post (4px wide)
        (43, 47, True),  # Right terminal post (5px wide)
    ]
    for px0, px1, is_end in post_specs:
        # Sculpted lotus/cloud post finial cap at y=0..3
        c.rect(px0, 1, px1, 15, mp[0])
        c.hline(px0 + 1, px1 - 1, 0, mp[0])
        # 3/4 top cap of post finial (y=1..2)
        c.hline(px0 + 1, px1 - 1, 1, aka[6])
        c.px(px0 + 1, 1, org[5])  # gilded tip highlight
        # Brass neck collar under finial at y=3
        c.hline(px0 + 1, px1 - 1, 3, org[4])
        c.px(px0 + 1, 3, org[5])
        # Vertical vermilion post shaft (y=4..13)
        for y in range(4, 14):
            c.px(px0 + 1, y, aka[4] if px0 < 30 else red[3])
            c.px(px0 + 2, y, red[3] if is_end else red[2])
            if is_end:
                c.px(px0 + 3, y, mp[2])
        # Molded stone/darkwood post plinth foot at y=14..15
        c.hline(px0, px1, 14, dwd[2])
        c.px(px0 + 1, 14, dwd[4])
        c.hline(px0, px1, 15, kur[0])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-rm-rug — 48x32px (3x2, Class C, decal)
# 모란 무늬 비단 객실 원형 양탄자(바닥) — Walkable plush crimson-and-cream
# floral silk guestroom rug.
# ---------------------------------------------------------------------------
def make_rm_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    # Class C walkable decal: completely flat on floor plane, ZERO cast shadow,
    # foreshortened 3/4 ellipse (rx=22.0, ry=14.5) centered at (23.5, 15.5).
    red = R["red"]
    mp = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    mid = R["midori"]
    fol = R["foliage"]

    cx, cy = 23.5, 15.5
    rx, ry = 21.5, 14.2

    for y in range(0, 32):
        for x in range(0, 48):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)

            if r > 1.03:
                continue

            # Subtle woven silk pile micro-texture
            pile = (x + y) % 2 == 0

            if r >= 0.96:
                # Short ivory-gold silk fringe tufts around outer perimeter (no shadow!)
                spoke = int(round((ang + math.pi) / (2 * math.pi) * 44))
                if spoke % 2 == 0:
                    c.px(x, y, cha[7] if (nx + ny < 0.3) else crm[4])
                elif r <= 0.99:
                    c.px(x, y, mp[1])
            elif r >= 0.91:
                # Dark crimson woven binding selvedge (non-black outline)
                c.px(x, y, mp[1] if (nx + ny < 0.2) else mp[0])
            elif r >= 0.75:
                # Outer crimson brocade border with golden key-scroll dots
                ring_wave = int(round((ang + math.pi) / (2 * math.pi) * 32))
                if 0.81 <= r <= 0.86 and ring_wave % 2 == 0:
                    col = cha[7] if (nx + ny < 0) else org[4]
                else:
                    col = red[2] if (pile and nx + ny < 0.4) else mp[2]
                c.px(x, y, col)
            elif r >= 0.71:
                # Golden-pearl inner border cord
                c.px(x, y, org[5] if pile else cha[6])
            elif r >= 0.43:
                # Plush warm ivory-cream silk floral field
                if nx + ny < -0.4:
                    col = wht[6] if pile else crm[6]
                elif nx + ny < 0.4:
                    col = crm[6] if pile else kin[5]
                else:
                    col = crm[5] if pile else kin[4]
                c.px(x, y, col)
            elif r >= 0.38:
                # Inner golden-crimson medallion ring
                c.px(x, y, org[4] if pile else red[3])
            else:
                # Central deep crimson silk lotus-medallion field
                c.px(x, y, red[3] if (pile and nx + ny < 0.2) else red[2])

    # --- Woven Peony & Vine Motifs on the Flat Silk Carpet ---
    # 1) Four diagonal peony floral sprays on the wide cream silk ring
    spray_centers = [
        (12, 10, -1, 1),   # NW spray
        (35, 10, 1, 1),    # NE spray
        (12, 21, -1, -1),  # SW spray
        (35, 21, 1, -1),   # SE spray
    ]
    for sx, sy, leaf_dx, leaf_dy in spray_centers:
        # Curling sage-jade leaves flanking each woven peony
        c.px(sx - 3, sy + leaf_dy, mid[4])
        c.px(sx - 2, sy + leaf_dy, mid[5])
        c.px(sx + 3, sy - leaf_dy, mid[4])
        c.px(sx + 2, sy - leaf_dy, fol[4])
        c.px(sx + leaf_dx * 2, sy, mid[3])
        draw_peony_blossom(c, sx, sy, 2, red[2], red[4], pnk[4], org[5])

    # 2) North, South, East, West small rose-bud & leaf medallions on the cream band
    for bx, by, horiz in ((23, 7, True), (24, 24, True), (8, 15, False), (39, 16, False)):
        c.px(bx, by, red[3])
        c.px(bx + (1 if horiz else 0), by + (0 if horiz else 1), pnk[4])
        if horiz:
            c.px(bx - 2, by, mid[4])
            c.px(bx + 3, by, mid[4])
        else:
            c.px(bx, by - 2, mid[4])
            c.px(bx, by + 2, mid[4])

    # 3) Grand 8-petaled Imperial Peony Blossom in the very center (cx=23.5, cy=15.5)
    # Outer sage-jade sepal tips at N/S/E/W of center medallion
    for lx, ly in ((18, 15), (29, 15), (23, 12), (24, 19)):
        c.px(lx, ly, mid[5])
    # Lush layered peony petals (foreshortened 3/4: rx=4.5, ry=3.0)
    for dy in range(-3, 4):
        for dx in range(-5, 6):
            d_ell = (dx / 4.6) ** 2 + (dy / 3.1) ** 2
            if d_ell <= 1.0:
                if d_ell <= 0.16:
                    col = org[5] if (dx + dy <= 0) else org[4]
                elif d_ell <= 0.52:
                    col = wht[6] if (dx + dy < 0) else pnk[5]
                else:
                    col = pnk[4] if ((dx + dy) % 2 == 0) else red[4]
                c.px(23 + dx, 15 + dy, col)
    c.px(24, 16, org[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-rm-bed", 3, 3, "Class A", make_rm_bed),
    ("mu-w02-rm-van", 2, 3, "Class A", make_rm_van),
    ("mu-w02-rm-pipa", 3, 2, "Class A", make_rm_pipa),
    ("mu-w02-rm-lamp", 2, 3, "Class A", make_rm_lamp),
    ("mu-w02-rm-tbl", 3, 2, "Class A", make_rm_tbl),
    ("mu-w02-rm-ward", 3, 3, "Class A", make_rm_ward),
    ("mu-w02-rm-scrn", 3, 3, "Class A", make_rm_scrn),
    ("mu-w02-rm-pot", 2, 2, "Class A", make_rm_pot),
    ("mu-w02-rm-rail", 3, 1, "Class A", make_rm_rail),
    ("mu-w02-rm-rug", 3, 2, "Class C (decal)", make_rm_rug),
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
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b02 Upper Inn Guestroom & Banquet Hall (4x QA + 1x | murim-wuxia.json)",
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

        short_id = item_id.replace("mu-w02-", "")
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
