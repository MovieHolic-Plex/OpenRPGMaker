#!/usr/bin/env python3
"""1-Pass pixel-art generator for OZ04 batch oz04_b02.

World: occult_zombie / Pack: oz04_exorcism_bunker_nightmarket / Batch: oz04_b02
Title: 생존자 비밀 은신처·무전기·보급선반·좀비 경보장치 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult & urban survivor bunker RPG top-down (top-left lighting)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "occult-zombie.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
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
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w04-bnk-rad (3x2 = 48x32px, formClass B)
# 배터리 연결된 생존자 비상 단파 무전기 테이블
# Cluttered folding table holding a glowing green military HAM radio, hand mic,
# walkie-talkies, and city map.
# ---------------------------------------------------------------------------
def make_bnk_rad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]
    crm = R["cream"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]

    # 3/4 Folding Utility Table (x=3..44, y=11..28)
    # Tubular steel folding legs & diagonal wishbone struts (y=20..28)
    for lx in (5, 41):
        c.rect(lx, 20, lx + 1, 28, stl[2])
        c.vline(lx, 20, 28, stl[4])
    for blx in (9, 37):
        c.vline(blx, 21, 26, stl[1])
    c.line(7, 21, 13, 25, stl[2])
    c.line(40, 21, 34, 25, stl[2])

    # 12V Lead-Acid Car Battery under table on left (x=10..19, y=22..28) + jumper cables
    c.rect(10, 23, 19, 28, kur[2])
    c.hline(10, 19, 22, kur[3])
    c.hline(10, 19, 23, red[2])  # red battery cap band
    c.px(12, 22, red[4])         # + terminal
    c.px(17, 22, stl[5])         # - terminal
    # Red & dark power cables snaking up to rear of HAM radio
    c.line(12, 21, 8, 17, red[3])
    c.line(17, 21, 10, 18, kur[1])

    # 3/4 Laminated Utility Tabletop (x=3..44, y=11..19) + steel front rim (y=20)
    c.rect(3, 11, 44, 19, con[3])
    c.hline(3, 44, 11, con[5])
    c.vline(3, 11, 19, con[4])
    c.hline(3, 44, 19, con[4])
    c.hline(3, 44, 20, stl[2])

    # A) Left-Center: Heavy Olive-Steel Military Shortwave HAM Transceiver (x=6..23, y=5..16)
    # Whip & telescopic antenna rising at back-left (x=7, y=1..6)
    c.vline(7, 1, 6, stl[5])
    c.px(7, 1, red[3])
    # 3/4 Radio Top Casing (x=6..23, y=5..9) with cooling vents
    c.rect(6, 5, 23, 9, mid[3])
    c.hline(6, 23, 5, mid[5])
    for vx in range(9, 21, 2):
        c.hline(vx, vx, 7, mid[1])
    # Front Radio Control Faceplate (x=6..23, y=10..16)
    c.rect(6, 10, 23, 16, kur[2])
    c.frame(6, 10, 23, 16, mid[2])
    # Frequency screen housing (x=8..16, y=11..14) + speaker grille & tuning dials
    c.rect(8, 11, 16, 14, grn[1])
    c.rect(18, 11, 21, 14, stl[3])  # big VFO tuning knob
    c.px(19, 12, stl[5])
    # Coiled cord & push-to-talk hand mic resting in front of transceiver (x=17..24, y=16..18)
    c.hline(14, 18, 17, kur[1])
    c.rect(19, 16, 22, 18, kur[3])
    c.px(20, 16, stl[4])

    # B) Right: Unfolded City Evacuation Map + Two Walkie-Talkies & Mug (x=25..42, y=7..18)
    c.rect(25, 12, 37, 18, crm[5])
    c.hline(25, 37, 12, crm[6])
    c.line(26, 15, 36, 14, gls[4])  # river across map
    c.frame(29, 13, 32, 16, red[3])  # red circled sector
    # Two upright tactical walkie-talkies with stub antennas (x=37..42, y=7..16)
    for wx in (37, 40):
        c.vline(wx + 1, 6, 9, kur[2])
        c.rect(wx, 9, wx + 2, 15, kur[2])
        c.px(wx + 1, 10, mid[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 43, 29, 30, ink[0])

    # POST-OUTLINE EMISSIVE HAM RADIO GREEN SCREEN & STATUS LEDS
    c.rect(9, 12, 15, 13, grn[4])
    c.hline(10, 13, 12, grn[5])
    c.px(11, 13, fol[6])
    c.px(7, 11, red[4])    # TX red LED
    c.px(7, 13, grn[5])    # RX green LED
    c.px(38, 10, grn[5])   # Walkie LED
    c.px(41, 10, yel[5])   # Standby amber LED

    return c


# ---------------------------------------------------------------------------
# 2. oz-w04-bnk-shf (3x3 = 48x48px, formClass B)
# 생수·라면·통조림·구급함 가득한 생존 보급 선반
# Steel wire warehouse shelf stacked with blue water jugs, instant noodle boxes,
# canned food, and medkits.
# ---------------------------------------------------------------------------
def make_bnk_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    gls = R["glass"]
    blu = R["blue"]
    mid = R["midori"]

    # Rear steel corner uprights (x=8, x=39, y=3..41)
    c.vline(8, 3, 41, stl[2])
    c.vline(39, 3, 41, stl[1])

    def wire_deck(y_top: int) -> None:
        """Draw a 3/4 chrome wire-mesh warehouse shelf deck (5px 3/4 depth + 2px front truss)."""
        c.poly([(8, y_top), (39, y_top), (42, y_top + 4), (5, y_top + 4)], stl[2])
        c.hline(8, 39, y_top, stl[4])
        for gx in range(8, 41, 3):
            c.px(gx, y_top + 2, stl[4])
        c.hline(5, 42, y_top + 4, stl[5])
        c.hline(5, 42, y_top + 5, stl[2])
        for tx in range(6, 42, 2):
            c.px(tx, y_top + 5, stl[4])

    # --- Bottom Shelf (y=36..41) + Heavy Bottled Water Jugs (y=27..39) ---
    wire_deck(36)
    # Three 18.9L translucent blue polycarbonate water jugs (x=8..15, 17..24, 26..33)
    for jx in (8, 17, 26):
        c.rect(jx, 29, jx + 6, 38, gls[3])
        c.rect(jx + 1, 29, jx + 4, 38, gls[4])
        c.vline(jx + 1, 30, 37, gls[5])
        # Molded horizontal ribs on jug + white neck cap
        c.hline(jx, jx + 6, 32, gls[2])
        c.hline(jx, jx + 6, 35, gls[2])
        c.rect(jx + 2, 27, jx + 4, 28, gls[4])
        c.hline(jx + 2, jx + 4, 27, wht[6])
    # Rolled silver duct tape stack on bottom-right (x=35..40, y=33..38)
    c.rect(35, 34, 40, 38, stl[3])
    c.hline(35, 40, 34, stl[5])
    c.rect(37, 34, 38, 35, kur[1])

    # --- Middle Shelf (y=22..27) + Korean Ramyeon Cartons & Canned Rations ---
    wire_deck(22)
    # Two stacked/side-by-side Korean instant noodle cardboard boxes (x=8..24, y=15..24)
    for bx, bw, col_lbl in ((8, 8, red[3]), (17, 7, aka[5])):
        c.rect(bx, 16, bx + bw, 24, cha[5])
        c.hline(bx, bx + bw, 16, cha[7])  # 3/4 cardboard top flap
        c.hline(bx, bx + bw, 18, cha[3])  # top-to-front crease
        c.rect(bx + 1, 19, bx + bw - 1, 22, col_lbl)  # bold red/orange ramyeon band
        c.hline(bx + 2, bx + bw - 2, 20, wht[5])
    # Stacked tin food cans & olive MRE ration pouch on middle-right (x=26..39, y=17..24)
    for cx_can, cy_can, lcol in ((26, 20, blu[3]), (30, 20, red[3]), (28, 16, yel[4])):
        c.rect(cx_can, cy_can, cx_can + 3, cy_can + 3, stl[4])
        c.hline(cx_can, cx_can + 3, cy_can, stl[6])
        c.hline(cx_can, cx_can + 3, cy_can + 2, lcol)
    c.rect(35, 17, 39, 24, mid[3])
    c.vline(35, 17, 24, mid[5])

    # --- Top Shelf (y=9..14) + White First-Aid Medkits, Battery Lantern & Cans ---
    wire_deck(9)
    # White hard-case First-Aid Medkit with crisp red cross (x=8..17, y=4..11)
    c.rect(8, 4, 17, 11, cwh[4])
    c.hline(8, 17, 4, wht[6])
    c.hline(8, 17, 6, cwh[2])
    c.hline(11, 14, 8, red[3])
    c.vline(12, 7, 10, red[3])
    c.vline(13, 7, 10, red[3])
    # Green ammo/supply tin box in center (x=19..28, y=5..11)
    c.rect(19, 5, 28, 11, mid[2])
    c.hline(19, 28, 5, mid[4])
    c.hline(21, 26, 8, yel[4])
    # Yellow emergency camp lantern & spare batteries on top-right (x=30..38, y=3..11)
    c.rect(30, 5, 35, 11, cha[6])
    c.rect(31, 6, 34, 9, gls[5])
    c.hline(31, 34, 4, kur[2])
    c.rect(36, 7, 39, 11, red[2])
    c.hline(36, 39, 7, cha[6])

    # Front steel corner uprights drawn over shelf edges for true 3/4 depth (x=5..6, x=41..42, y=5..44)
    for fx in (5, 41):
        c.rect(fx, 5, fx + 1, 44, stl[3])
        c.vline(fx, 5, 44, stl[5])
        for ny in range(7, 44, 4):
            c.px(fx + 1, ny, stl[1])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 43, 45, 46, ink[0])

    # Post-outline lantern & water jug specular glints
    c.rect(32, 7, 33, 8, yel[5])
    for jx in (8, 17, 26):
        c.px(jx + 2, 31, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w04-bnk-bar (4x2 = 64x32px, formClass B)
# 책상·철조망·모래주머니 엮은 실내 좀비 방어 바리케이드
# Reinforced improvised zombie barricade built from overturned desks, barbed wire, and sandbags.
# ---------------------------------------------------------------------------
def make_bnk_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    stl = R["steel"]
    stw = R["straw"]
    yel = R["yellow"]
    ert = R["earth"]
    brk = R["brick"]
    mpl = R["maple"]

    # Rear steel tubular legs of two overturned school/office desks jutting behind (y=6..18)
    for lx in (12, 26, 37, 51):
        c.line(lx, 17, lx - 2, 7, stl[2])
        c.line(lx + 1, 17, lx - 1, 7, stl[4])
        c.rect(lx - 3, 6, lx, 7, kur[2])  # rubber leg feet up in air!

    # Two Overturned 3/4 Wooden School/Office Desks Tilted Forward as Shield Wall (x=8..55, y=8..24)
    # Left desk slab (x=8..31, y=8..23)
    c.poly([(10, 8), (30, 9), (31, 23), (8, 23)], wod[2])
    c.hline(10, 30, 8, flw[4])  # 3/4 top edge thickness of upturned desktop
    c.hline(10, 30, 9, flw[3])
    c.frame(11, 11, 28, 21, dwd[2])
    # Right desk slab (x=32..55, y=8..23) angled slightly
    c.poly([(33, 9), (53, 8), (55, 23), (32, 23)], flw[2])
    c.hline(33, 53, 8, flw[4])
    c.hline(33, 53, 9, ced[4])
    c.frame(35, 11, 52, 21, wod[2])

    # Nailed Diagonal & Horizontal Scrap Planks Reinforcing the Two Desks (x=6..57, y=11..21)
    c.poly([(6, 14), (57, 12), (57, 15), (6, 17)], ced[4])
    c.hline(6, 57, 13, ced[5])
    c.hline(6, 57, 16, wod[1])
    c.poly([(15, 10), (47, 20), (46, 22), (14, 12)], flw[3])
    # Gleaming nail heads & dark dried zombie blood splatter on front planks
    for nx in (9, 19, 30, 34, 45, 54):
        c.px(nx, 14, stl[6])
    for bx, by in ((22, 14), (23, 15), (23, 16), (41, 13), (42, 14)):
        c.px(bx, by, mpl[2])
        c.px(bx + 1, by + 1, brk[1])

    # Coils of Razor/Barbed Wire Strung Along the Top Crest of the Barricade (x=9..54, y=3..10)
    for cx_coil in range(11, 53, 6):
        c.ellipse_ring_approx = [
            (cx_coil - 2, 6), (cx_coil - 1, 4), (cx_coil + 1, 4), (cx_coil + 2, 6),
            (cx_coil + 1, 8), (cx_coil - 1, 8),
        ]
        for k in range(len(c.ellipse_ring_approx)):
            p0 = c.ellipse_ring_approx[k]
            p1 = c.ellipse_ring_approx[(k + 1) % len(c.ellipse_ring_approx)]
            c.line(p0[0], p0[1], p1[0], p1[1], stl[3] if k >= 3 else stl[5])
        c.px(cx_coil, 3, stl[6])  # sharp razor barb glint
        c.px(cx_coil + 2, 5, stl[6])
    c.hline(9, 54, 6, stl[4])

    # Stacked Bank of Plump Burlap Sandbags Anchoring the Front Base (x=4..59, y=19..28)
    def sandbag(sx: int, sy: int, sw: int) -> None:
        c.rect(sx, sy + 1, sx + sw, sy + 4, ert[2])
        c.hline(sx + 1, sx + sw - 1, sy, yel[3])
        c.hline(sx + 1, sx + sw - 2, sy + 1, stw[4])
        c.hline(sx, sx + sw, sy + 4, ert[0])
        c.vline(sx + sw - 1, sy + 1, sy + 3, yel[2])  # tied sack neck crease

    # Upper sandbag course
    for sx in (8, 19, 31, 43):
        sandbag(sx, 19, 10)
    # Lower foreground sandbag course
    for sx in (4, 15, 26, 37, 48):
        sandbag(sx, 23, 10)

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 60, 29, 30, ink[0])

    # Post-outline razor-wire specular glints
    for gx in range(11, 53, 6):
        c.px(gx, 4, R["white"][6])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w04-bnk-bed (3x2 = 48x32px, formClass B)
# 야전 침대·침낭·손전등 놓인 생존자 휴식 구역
# Olive canvas folding camp cot with rumpled sleeping bag, baseball bat, and glowing flashlight.
# ---------------------------------------------------------------------------
def make_bnk_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    nav = R["navy"]
    til = R["tile"]
    crm = R["cream"]
    ced = R["cedar"]
    wod = R["wood"]
    yel = R["yellow"]
    cha = R["cha"]
    wht = R["white"]

    # Three Folding Aluminum X-Legs Under the Camp Cot (x=6..10, 21..25, 36..40, y=18..26)
    for lx in (6, 21, 36):
        c.line(lx, 18, lx + 4, 26, stl[3])
        c.line(lx + 4, 18, lx, 26, stl[4])
        c.px(lx + 2, 22, stl[6])  # center pivot rivet
        c.px(lx, 26, kur[2])
        c.px(lx + 4, 26, kur[2])

    # 3/4 Olive Canvas Camp Cot Frame & Stretched Deck (x=3..44, y=8..19)
    c.rect(3, 8, 44, 18, mid[2])
    c.hline(3, 44, 8, stl[5])   # rear aluminum rail
    c.vline(3, 8, 18, stl[4])   # left end bar
    c.vline(44, 8, 18, stl[3])  # right end bar
    c.rect(5, 9, 42, 17, mos[2])
    c.hline(5, 42, 9, mos[3])
    # Front aluminum rail & canvas tension cutouts (y=18..19)
    c.hline(3, 44, 18, stl[5])
    c.hline(3, 44, 19, stl[2])
    for gx in (14, 29):
        c.hline(gx, gx + 2, 18, mid[1])

    # Grey Camp Pillow on Left End of Cot (x=5..12, y=8..15)
    c.rect(5, 8, 12, 15, crm[3])
    c.rect(6, 9, 11, 13, crm[5])
    c.hline(6, 10, 9, crm[6])

    # Rumpled Quilted Navy-Blue Survivor Sleeping Bag Draped Across Cot (x=13..42, y=8..19)
    c.poly([(13, 8), (41, 8), (42, 18), (15, 19), (12, 15)], nav[2])
    c.poly([(14, 9), (40, 9), (41, 16), (14, 16)], til[3])
    # Folded-back pale inner liner collar near pillow + quilted baffle seams
    c.rect(13, 9, 16, 16, til[5])
    c.vline(13, 9, 16, crm[5])
    for qx in (20, 25, 30, 35):
        c.vline(qx, 9, 17, nav[1])
        c.vline(qx + 1, 9, 15, til[4])

    # Wooden Baseball Bat Resting on Floor in Front-Left of Cot (x=8..24, y=24..26)
    c.hline(8, 13, 25, kur[2])    # taped grip handle
    c.px(8, 25, ced[5])           # pommel knob
    c.hline(14, 24, 25, ced[4])   # tapered ash barrel
    c.hline(17, 24, 24, ced[5])

    # Heavy Tactical Flashlight Resting on Floor at Front-Right Casting Warm Beam (x=31..38, y=24..26)
    c.rect(31, 24, 36, 26, kur[2])
    c.hline(31, 36, 24, stl[4])
    c.vline(37, 24, 26, stl[5])   # bezel head

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 43, 27, 28, ink[0])

    # POST-OUTLINE GLOWING FLASHLIGHT LENS & BEAM CONE GLINT
    c.vline(38, 24, 26, wht[6])
    c.px(39, 25, wht[6])
    c.vline(40, 24, 26, yel[5])
    c.px(41, 24, cha[7])
    c.px(41, 26, cha[7])
    c.px(42, 25, yel[4])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w04-bnk-wep (2x2 = 32x32px, formClass B)
# 야구방망이·빠루·산탄총 정돈된 생존자 무기대
# Improvised wooden crate rack holding barbed-wire bat, red crowbar, fire axe, and shotgun.
# ---------------------------------------------------------------------------
def make_bnk_wep() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    wht = R["white"]

    # Rear Rim of Wooden Crate Weapon Stand (x=5..26, y=14..17)
    c.rect(5, 14, 26, 17, dwd[1])
    c.hline(5, 26, 14, flw[3])

    # --- Four Upright Survivor Weapons Standing in Notched Crate Slots (y=2..18) ---
    # 1) Left: Ash Baseball Bat Wrapped in Barbed Wire (x=6..9, y=3..17)
    c.rect(7, 3, 9, 11, ced[4])
    c.vline(7, 3, 11, ced[5])
    c.vline(8, 12, 17, ced[3])
    # Criss-crossed steel barbed wire around bat barrel
    for wy in (4, 6, 8, 10):
        c.hline(6, 9, wy, stl[4])
        c.px(6 if wy % 4 == 0 else 9, wy, stl[6])

    # 2) Mid-Left: Crimson-Red Steel Gooseneck Crowbar (빠루: x=11..15, y=4..17)
    c.vline(12, 5, 17, red[3])
    c.vline(13, 6, 17, mpl[2])
    c.hline(12, 14, 4, red[4])   # curved gooseneck hook top
    c.px(15, 5, stl[5])          # split nail-puller claw tip!

    # 3) Mid-Right: Tactical 12-Gauge Pump-Action Shotgun (산탄총: x=17..20, y=2..17)
    c.vline(18, 2, 16, stl[4])   # barrel
    c.vline(19, 3, 16, kur[2])   # magazine tube
    c.px(18, 2, stl[6])          # front sight muzzle
    c.rect(17, 8, 19, 12, cha[4])  # ribbed walnut pump forend
    c.vline(17, 8, 12, cha[6])
    c.rect(17, 13, 20, 17, kur[3])  # steel receiver

    # 4) Right: Red-Headed Emergency Fire Axe (소방도끼: x=22..27, y=3..17)
    c.vline(23, 4, 17, ced[4])
    c.vline(24, 4, 17, flw[2])
    # Broad fire-axe head at y=4..8: red steel body + gleaming silver bit on right + pick spike on left
    c.rect(22, 5, 26, 7, red[3])
    c.px(21, 6, red[4])          # rear breach spike
    c.vline(26, 4, 8, stl[5])    # curved cutting blade
    c.vline(27, 4, 8, stl[6])

    # --- Foreground 3/4 Nailed Pine Supply Crate Body (x=4..27, y=17..28) ---
    # 3/4 Front lip of open crate divider + front horizontal slats
    c.hline(4, 27, 17, flw[4])
    c.rect(4, 18, 27, 28, wod[2])
    c.hline(5, 26, 18, flw[3])
    c.hline(5, 26, 21, dwd[1])   # plank seam 1
    c.hline(5, 26, 22, flw[3])
    c.hline(5, 26, 25, dwd[1])   # plank seam 2
    c.hline(5, 26, 26, flw[2])
    # Vertical corner battens & stenciled red hazard stripe + spare red shotgun shells on ledge
    c.rect(4, 18, 6, 28, flw[3])
    c.rect(25, 18, 27, 28, wod[1])
    c.rect(11, 23, 20, 24, red[2])  # stenciled red ammo marking
    for nx, ny in ((5, 19), (5, 27), (26, 19), (26, 27)):
        c.px(nx, ny, stl[5])

    c.outline_silhouette(dwd[0])
    c.shadow_under(4, 27, 29, 30, ink[0])

    # Post-outline metallic blade & barbed-wire specular glints
    c.px(27, 5, wht[6])
    c.px(18, 3, wht[6])
    c.px(6, 4, wht[6])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w04-bnk-gen (2x2 = 32x32px, formClass B)
# 전선 이어 붙인 은신처 소형 휴대용 가솔린 발전기
# Compact red-and-black portable emergency fuel generator wired to a glowing worklight strip.
# ---------------------------------------------------------------------------
def make_bnk_gen() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Heavy Portable Roll-Cage Generator Body (x=3..24, y=6..26)
    # Rear tubular roll-cage bar in 3/4 depth (x=5..23, y=6..8)
    c.hline(5, 23, 6, kur[3])
    c.vline(5, 6, 12, kur[3])
    c.vline(23, 6, 12, kur[2])

    # Crimson-Red 3/4 Top Gasoline Fuel Tank (x=5..22, y=8..14)
    c.rect(5, 8, 22, 14, red[2])
    c.rect(6, 8, 21, 11, red[3])
    c.hline(6, 21, 8, red[4])
    # Black knurled fuel cap & fuel-level sight glass on top plane
    c.rect(11, 8, 14, 10, kur[1])
    c.hline(11, 14, 8, stl[4])
    c.px(17, 9, yel[5])
    c.hline(5, 22, 14, mpl[1])

    # Lower Engine Block (Left) & AC Control Panel (Right) inside Roll Cage (y=15..25)
    c.rect(4, 15, 23, 25, kur[1])
    # Left: Silver aluminum OHV cylinder head, recoil pull-cord handle & exhaust grille (x=5..13, y=15..24)
    c.rect(5, 16, 12, 23, stl[3])
    for fy in (17, 19, 21):
        c.hline(6, 11, fy, stl[1])  # cooling fins
    c.rect(7, 19, 10, 22, mpl[3])   # red recoil starter housing
    c.px(6, 18, cha[6])             # T-pull cord handle
    # Right: Black AC Breaker & Dual 220V Outlet Panel (x=14..22, y=15..24)
    c.rect(14, 16, 22, 24, kur[2])
    c.rect(15, 17, 17, 18, cwh[5])  # analog voltmeter gauge
    c.rect(15, 20, 17, 22, kur[0])  # covered AC socket 1
    c.rect(19, 20, 21, 22, kur[0])  # covered AC socket 2

    # Foreground Tubular Steel Roll-Cage Frame & Rubber Anti-Vibration Feet (x=3..24, y=10..26)
    c.hline(4, 23, 11, kur[4])
    c.vline(3, 11, 25, kur[4])
    c.vline(24, 11, 25, kur[2])
    c.hline(3, 24, 25, kur[3])
    c.rect(4, 26, 6, 26, kur[1])
    c.rect(21, 26, 23, 26, kur[1])

    # Thick Power Cord Snaking from Socket to Portable Yellow LED Worklight Strip (x=20..29, y=21..28)
    c.line(20, 22, 25, 24, kur[2])
    c.rect(21, 25, 29, 28, cha[6])  # yellow worklight housing on floor

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 29, 27, 29, ink[0])

    # POST-OUTLINE GREEN POWER LED & BRIGHT WORKLIGHT STRIP GLOW
    c.px(19, 17, grn[5])            # active green AC output LED
    c.px(21, 17, red[4])            # oil indicator LED
    c.hline(22, 28, 26, wht[6])     # brilliant white LED strip core
    c.hline(22, 28, 25, yel[5])
    c.hline(23, 27, 27, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w04-bnk-map (3x2 = 48x32px, formClass B, hang: true)
# 감염 구역·탈출로 표시된 벽걸이 서울 지도 보드
# Wall-mounted city district map pinned with red yarn quarantine lines and yellow evacuation notes.
# ---------------------------------------------------------------------------
def make_bnk_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — hang: true (NO floor contact shadow!)
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    kin = R["kinari"]
    pav = R["pavement"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    pnk = R["pink"]

    # Steel Wall Hanging Tabs at Top (x=10, x=37, y=1..3)
    for hx in (10, 37):
        c.rect(hx, 1, hx + 1, 3, stl[4])
        c.px(hx, 1, stl[6])

    # 3/4 Aluminum-Framed Cork & Map Board (x=3..44, y=3..28)
    # 3/4 top aluminum rail bevel (y=3..4)
    c.rect(3, 3, 44, 28, stl[3])
    c.hline(3, 44, 3, stl[6])
    c.vline(3, 3, 28, stl[5])
    c.hline(3, 44, 28, stl[1])
    # Exposed warm corkboard border inside aluminum frame (x=5..42, y=5..26)
    c.rect(5, 5, 42, 26, ced[3])
    c.hline(5, 42, 5, wod[1])

    # Large Pinned Paper Map of Seoul Districts (x=7..37, y=6..25)
    c.rect(7, 6, 37, 25, crm[5])
    c.hline(7, 37, 6, crm[6])
    # Subtle fold grid & urban highway arterial lines
    for gx in (14, 22, 30):
        c.vline(gx, 7, 24, kin[3])
    for gy in (11, 20):
        c.hline(8, 36, gy, kin[3])
    c.line(9, 7, 28, 24, pav[4])
    c.line(18, 7, 35, 22, pav[4])

    # Winding Blue-Teal Han River (한강) Cutting Horizontally Across Map (y=14..17) + Bridges
    for x in range(7, 38):
        ry = 15 + int(round(1.4 * math.sin((x - 7) / 5.2)))
        c.px(x, ry, gls[4])
        c.px(x, ry + 1, gls[3])
        if x in (12, 18, 24, 31):
            c.vline(x, ry - 1, ry + 2, pav[3])  # Han River bridges!

    # Crimson Shaded Zombie Quarantine / Biohazard Zones on Map
    c.rect(10, 8, 15, 12, pnk[3])
    c.frame(10, 8, 15, 12, red[3])
    c.rect(23, 18, 29, 23, pnk[3])
    c.frame(23, 18, 29, 23, red[3])
    # Green Safe Extraction Zone Circle at Upper-Right (x=31..35, y=8..11)
    c.frame(31, 8, 35, 11, grn[3])

    # Taut Red Yarn Lines Connecting Pushpins Across Quarantine Sectors!
    c.line(12, 10, 26, 20, red[3])
    c.line(26, 20, 33, 9, red[3])
    c.line(12, 10, 20, 14, mpl[3])

    # Pinned Yellow Evacuation Sticky Notes & Site Photo Along Right Cork Margin (x=37..41)
    c.rect(38, 7, 41, 10, cha[7])
    c.hline(39, 40, 9, wod[2])
    c.rect(38, 12, 41, 15, yel[5])
    c.hline(39, 40, 14, red[3])
    # Mini Polaroid photo pinned at bottom-right (x=37..41, y=18..23)
    c.rect(37, 18, 41, 23, R["white"][6])
    c.rect(38, 19, 40, 21, stl[1])
    # Yellow sticky note at bottom-left corner of map
    c.rect(6, 21, 9, 24, cha[7])

    c.outline_silhouette(ink[0])

    # Post-outline bright red/green/yellow pushpin heads
    for px_p, py_p, pcol in ((12, 10, red[4]), (26, 20, red[4]), (20, 14, cha[7]), (33, 9, grn[5])):
        c.px(px_p, py_p, pcol)

    return c


# ---------------------------------------------------------------------------
# 8. oz-w04-bnk-trp (3x1 = 48x16px, formClass A)
# 빈 깡통·줄 연결한 좀비 침입 경보 트립와이어
# Low wooden stakes strung with taut wire and dangling tin cans for zombie perimeter alert.
# ---------------------------------------------------------------------------
def make_bnk_trp() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    stl = R["steel"]
    red = R["red"]
    blu = R["blue"]
    cha = R["cha"]
    wht = R["white"]

    # Left & Right Rubble/Gravel Anchors + Driven Wooden Stakes (x=4..8 and x=39..43, y=2..13)
    for sx in (5, 40):
        # Crushed stone/dirt mound around stake base
        c.rect(sx - 2, 11, sx + 3, 13, stn[2])
        c.hline(sx - 1, sx + 2, 11, stn[3])
        # Wooden stake post with bevel-cut top & red warning cloth tie
        c.rect(sx, 2, sx + 2, 12, wod[3])
        c.vline(sx, 2, 12, ced[5])
        c.hline(sx, sx + 2, 4, red[3])

    # Taut Steel Tripwire Stretched Across Corridor Between Stakes (x=7..40, y=5..6)
    c.line(7, 5, 23, 6, stl[5])
    c.line(24, 6, 40, 5, stl[5])

    # Five Dangling Salvaged Tin Cans Suspended Along the Tripwire (x=11, 17, 23, 29, 35)
    cans = [
        (11, 7, red[3]),
        (17, 8, blu[3]),
        (23, 8, cha[6]),
        (29, 8, red[2]),
        (35, 7, stl[4]),
    ]
    for cx_c, cy_c, lbl_col in cans:
        c.px(cx_c + 1, cy_c - 1, stl[4])  # short wire loop
        c.rect(cx_c, cy_c, cx_c + 2, cy_c + 4, stl[4])
        c.vline(cx_c, cy_c, cy_c + 4, stl[6])
        c.hline(cx_c, cx_c + 2, cy_c, dwd[1])  # open dark tin mouth
        c.hline(cx_c, cx_c + 2, cy_c + 2, lbl_col)  # torn food label band

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 44, 14, 14, ink[0])

    # Post-outline taut wire & tin-can rim glints
    for gx in (10, 16, 24, 32, 38):
        c.px(gx, 5 if gx in (10, 38) else 6, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w04-bnk-med (2x2 = 32x32px, formClass B)
# 항바이러스 주사기·붕대·소독약 놓인 응급 처치 카트
# Rolling stainless emergency trolley holding green vaccine vials, gauze rolls,
# and alcohol bottles.
# ---------------------------------------------------------------------------
def make_bnk_med() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    fol = R["foliage"]
    red = R["red"]

    # Rear tubular uprights & rear swivel caster wheels (y=6..27)
    c.vline(7, 6, 25, stl[3])
    c.vline(24, 6, 25, stl[2])
    c.rect(7, 25, 8, 27, kur[2])
    c.rect(23, 25, 24, 27, kur[2])

    # Lower 3/4 Stainless Shelf (x=5..26, y=19..24) + Trauma Medkit & Sterile Packs
    c.poly([(7, 19), (24, 19), (26, 23), (5, 23)], stl[3])
    c.hline(7, 24, 19, stl[5])
    # White & Red First-Aid Box + Blue Sterile Glove Box on lower shelf (y=16..23)
    c.rect(8, 17, 15, 22, cwh[4])
    c.hline(8, 15, 17, wht[6])
    c.hline(10, 13, 20, red[3])
    c.vline(11, 19, 21, red[3])
    c.rect(17, 18, 23, 22, blu[3])
    c.hline(17, 23, 18, blu[5])
    # Front stainless lip of lower shelf
    c.hline(5, 26, 23, stl[6])
    c.hline(5, 26, 24, stl[3])

    # Upper 3/4 Rimmed Stainless Trolley Tray (x=5..26, y=8..14)
    c.poly([(7, 8), (24, 8), (26, 13), (5, 13)], stl[4])
    c.hline(7, 24, 8, stl[6])
    c.hline(5, 26, 13, wht[6])
    c.hline(5, 26, 14, stl[3])

    # Medical Props on Upper Tray (y=3..12):
    # 1) Left: Steel Vial Rack Holding 3 Glowing Green Antivirus Vaccine Vials (x=7..13, y=5..11)
    c.rect(7, 9, 13, 11, stl[2])
    for vx in (8, 10, 12):
        c.rect(vx, 6, vx, 10, grn[3])
        c.px(vx, 5, stl[5])  # crimp cap
    # 2) Center: Stainless Kidney Dish with Antivirus Syringe & White Gauze Rolls (x=14..19, y=7..12)
    c.rect(14, 10, 19, 12, stl[5])
    c.hline(15, 18, 10, grn[4])   # loaded green vaccine syringe!
    c.rect(15, 7, 17, 9, wht[5])  # rolled sterile gauze bandage
    c.hline(15, 17, 7, wht[6])
    # 3) Right: Tall Blue Ethanol Disinfectant Bottle & Red Biohazard Cup (x=20..24, y=4..12)
    c.rect(20, 6, 22, 11, gls[4])
    c.vline(20, 6, 11, gls[5])
    c.px(21, 4, wht[6])
    c.px(21, 5, blu[4])
    c.rect(23, 8, 24, 11, red[3])

    # Foreground Tubular Stainless Side Push-Handles & Front Caster Wheels (x=4..5, 26..27, y=5..29)
    for fx, wx in ((5, 5), (26, 25)):
        c.hline(fx - 1, fx + 1, 5, stl[5])
        c.vline(fx, 5, 26, stl[5])
        c.rect(wx, 27, wx + 1, 29, kur[2])
        c.px(wx, 27, stl[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 27, 30, 30, ink[0])

    # POST-OUTLINE EMERALD ANTIVIRUS VACCINE VIAL GLINTS & STAINLESS SHEEN
    for vx in (8, 10, 12):
        c.px(vx, 7, grn[5])
        c.px(vx, 8, fol[6])
    c.px(16, 10, grn[5])
    c.px(6, 13, wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w04-bnk-bld (3x2 = 48x32px, formClass B, decal: true)
# 은신처 복도 바닥 붉은 경고 스프레이·발자국 자국
# Flat gritty dark-concrete stain with faded crimson spray-painted DANGER warning and bootprints.
# ---------------------------------------------------------------------------
def make_bnk_bld() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — decal: true (flat ragged concrete floor stain, zero vertical wall!)
    asp = R["asphalt"]
    pav = R["pavement"]
    brk = R["brick"]
    mpl = R["maple"]
    red = R["red"]

    # Ragged irregular dark-concrete grime & scuffed corridor stain patch (no rectangular border!)
    cx, cy = 23.5, 15.5
    for y in range(2, 30):
        for x in range(2, 46):
            dx = (x - cx) / 21.0
            dy = (y - cy) / 13.0
            d2 = dx * dx + dy * dy
            noise = ((x * 53 + y * 97) % 19 - 9) * 0.025
            if d2 + noise <= 0.96:
                if d2 > 0.72:
                    col = pav[1] if (x + y) % 2 == 0 else asp[2]
                else:
                    col = asp[1] if (x * 7 + y * 3) % 5 != 0 else pav[0]
                c.px(x, y, col)

    # Faded Crimson Spray-Painted "DANGER" Stencil Letters Across Upper Floor Patch (y=7..13)
    # 4x7 crisp stencil glyphs spaced across x=7..38
    glyphs: dict[str, list[str]] = {
        "D": ["###.", "#..#", "#..#", "#..#", "###."],
        "A": [".##.", "#..#", "####", "#..#", "#..#"],
        "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
        "G": [".###", "#...", "#.##", "#..#", ".###"],
        "E": ["####", "#...", "###.", "#...", "####"],
        "R": ["###.", "#..#", "###.", "#.#.", "#..#"],
    }
    word = "DANGER"
    for idx_ch, ch in enumerate(word):
        gx0 = 7 + idx_ch * 6
        gy0 = 7 + (idx_ch % 2)  # slight hand-sprayed jitter
        rows = glyphs[ch]
        for ry_i, row_s in enumerate(rows):
            for rx_i, cell in enumerate(row_s):
                if cell == "#":
                    col = red[3] if (rx_i + ry_i) % 3 != 0 else mpl[3]
                    c.px(gx0 + rx_i, gy0 + ry_i, col)
    # Spray-paint underline slash & realistic overspray splatter droplets
    c.hline(7, 39, 14, mpl[3])
    c.hline(9, 35, 15, mpl[2])
    for sx, sy in ((6, 9), (12, 16), (19, 6), (27, 16), (34, 6), (41, 12), (40, 15)):
        c.px(sx, sy, mpl[2] if sx % 2 == 0 else red[2])

    # Trail of 4 Blood-Tracked Tactical Lug-Sole Bootprints Trudging Rightward (y=17..27)
    bootprints = [
        (9, 21),
        (17, 24),
        (26, 20),
        (35, 23),
    ]
    for bx, by in bootprints:
        # Separate boot heel (left 2x2) + lugged sole forefoot (right 4x3)
        c.rect(bx, by, bx + 1, by + 1, mpl[1])
        c.px(bx, by, brk[2])
        c.rect(bx + 3, by - 1, bx + 6, by + 1, mpl[2])
        c.px(bx + 4, by, red[2])
        c.px(bx + 6, by, brk[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w04-bnk-rad", 3, 2, "Class B", make_bnk_rad),
    ("oz-w04-bnk-shf", 3, 3, "Class B", make_bnk_shf),
    ("oz-w04-bnk-bar", 4, 2, "Class B", make_bnk_bar),
    ("oz-w04-bnk-bed", 3, 2, "Class B", make_bnk_bed),
    ("oz-w04-bnk-wep", 2, 2, "Class B", make_bnk_wep),
    ("oz-w04-bnk-gen", 2, 2, "Class B", make_bnk_gen),
    ("oz-w04-bnk-map", 3, 2, "Class B (hang)", make_bnk_map),
    ("oz-w04-bnk-trp", 3, 1, "Class A", make_bnk_trp),
    ("oz-w04-bnk-med", 2, 2, "Class B", make_bnk_med),
    ("oz-w04-bnk-bld", 3, 2, "Class B (decal)", make_bnk_bld),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 328, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "OZ04 Exorcism, Bunker & Nightmarket - Batch oz04_b02 Survivor Bunker, HAM Radio & Zombie Defenses (4x QA | occult-zombie.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 244
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 54, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("oz04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
