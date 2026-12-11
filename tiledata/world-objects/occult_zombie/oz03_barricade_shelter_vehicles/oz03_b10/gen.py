#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b10.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b10
Title: 도심 아파트·주택 실내 생활 가구 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult modern Korean apartment survival RPG top-down
             (distinct top plane + front vertical face, moody night indoor lighting)
"""
from __future__ import annotations

import json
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
# 1. oz-w03-hom-sofa — 48x32px (3x2, Class A)
# 어지럽혀진 거실 회색 패브릭 소파 — Modern Korean apartment grey fabric sofa
# with skewed cushions and thrown blanket.
# ---------------------------------------------------------------------------
def make_hom_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    wod = R["wood"]
    fwd = R["floorwood"]
    tel = R["teal"]
    nav = R["navy"]
    crm = R["cream"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]

    # Grounded contact shadow beneath sofa frame and legs (y=28..30)
    c.rect(3, 28, 44, 30, kur[0])
    c.hline(5, 42, 30, ink[0])
    c.px(3, 28, None)
    c.px(44, 28, None)

    # Short tapered wooden apartment sofa legs (front left, center support, front right)
    for lx in (5, 41):
        c.rect(lx, 27, lx + 2, 30, ink[0])
        c.px(lx + 1, 27, fwd[3])
        c.px(lx + 1, 28, fwd[2])
        c.px(lx + 1, 29, wod[2])
    c.rect(23, 27, 24, 29, wod[1])

    # --- Backrest Frame & 3 Tufted Grey Fabric Back Cushions (y=3..15, x=4..43) ---
    c.rect(4, 3, 43, 15, ink[0])
    # Top 3/4 thickness plane of backrest (y=4..6)
    for x in range(5, 43):
        c.px(x, 4, stn[5] if x < 34 else stn[4])
        c.px(x, 5, ibu[5] if (x + 1) % 3 != 0 else stn[4])
        c.px(x, 6, ibu[4])
    # Cushion divider seams at x=17 and x=30
    for sx in (17, 30):
        c.vline(sx, 4, 15, ink[1])
        c.px(sx, 3, None)  # slight dip between plump back cushions
    c.px(4, 3, None)
    c.px(43, 3, None)

    # Front vertical planes of 3 back cushions (y=7..14)
    for idx_c, (cx0, cx1) in enumerate([(5, 16), (18, 29), (31, 42)]):
        for y in range(7, 15):
            for x in range(cx0, cx1 + 1):
                weave = ((x + y) % 2 == 0)
                if y == 7:
                    col = stn[5] if x < cx1 - 2 else stn[4]
                elif y <= 11:
                    col = ibu[4] if weave else stn[3]
                else:
                    col = ibu[3] if weave else pav[2]
                if x == cx0:
                    col = stn[4]
                elif x == cx1:
                    col = pav[1]
                c.px(x, y, col)
        # Button tuft indentation in center of each back cushion
        tx = (cx0 + cx1) // 2
        c.px(tx, 10, ink[1])
        c.px(tx + 1, 10, pav[1])
        c.px(tx, 11, stn[4])

    # --- Lower Sofa Base Rail / Skirt (y=22..27, x=3..44) ---
    c.rect(3, 22, 44, 27, ink[0])
    for y in range(23, 27):
        for x in range(4, 44):
            if y == 23:
                col = ibu[3]
            elif y <= 25:
                col = pav[2] if (x + y) % 2 == 0 else ibu[2]
            else:
                col = pav[1]
            c.px(x, y, col)
    # Wood trim strip along bottom rail (y=26)
    c.hline(4, 43, 26, wod[3])
    c.hline(6, 22, 26, fwd[2])

    # --- Three Seat Cushions (x=7..40, y=14..23) - middle one pulled slightly forward! ---
    seat_spans = [
        (7, 17, 0),   # left seat normal
        (18, 29, 1),  # center seat pulled 1px forward in haste
        (30, 40, 0),  # right seat normal
    ]
    for sx0, sx1, dy in seat_spans:
        c.rect(sx0, 14 + dy, sx1, 22 + dy, ink[0])
        # Top seat plane (y=14+dy .. 18+dy)
        for y in range(14 + dy, 19 + dy):
            for x in range(sx0 + 1, sx1):
                weave = (x * 3 + y) % 4 == 0
                if y == 14 + dy:
                    col = pav[2]  # tuck shadow under backrest
                elif y == 18 + dy:
                    col = stn[5]  # front piping highlight
                else:
                    col = ibu[5] if not weave else stn[4]
                c.px(x, y, col)
        # Front cushion bullnose face (y=19+dy .. 21+dy)
        for y in range(19 + dy, 22 + dy):
            for x in range(sx0 + 1, sx1):
                col = ibu[3] if y == 19 + dy else (pav[2] if y == 20 + dy else pav[1])
                c.px(x, y, col)

    # --- Left & Right Wide Padded Armrests (x=2..7 and x=40..45, y=10..26) ---
    for side, (ax0, ax1) in enumerate([(2, 7), (40, 45)]):
        c.rect(ax0, 10, ax1, 26, ink[0])
        c.px(ax0, 10, None)
        c.px(ax1, 10, None)
        # 3/4 Top armrest plane (y=11..15)
        for y in range(11, 16):
            for x in range(ax0 + 1, ax1):
                if y == 11:
                    col = stn[5] if side == 0 else stn[4]
                elif y == 15:
                    col = stn[5]
                else:
                    col = ibu[5] if x <= ax0 + 2 else ibu[4]
                c.px(x, y, col)
        # Front vertical armrest face (y=16..25)
        for y in range(16, 26):
            for x in range(ax0 + 1, ax1):
                if y == 16:
                    col = ibu[4]
                elif y <= 22:
                    col = ibu[3] if x <= ax0 + 2 else pav[2]
                else:
                    col = pav[1]
                c.px(x, y, col)

    # --- Lived-in Messy Details: Skewed Throw Pillows & Thrown Plaid Blanket ---
    # 1) Skewed muted-teal throw pillow tossed against left armrest (x=8..15, y=9..16)
    c.rect(8, 10, 15, 16, ink[0])
    c.hline(9, 14, 9, ink[0])
    for y in range(10, 16):
        for x in range(9, 15):
            if x + y <= 20:
                col = tel[4]
            elif x + y <= 23:
                col = tel[3]
            else:
                col = tel[2]
            c.px(x, y, col)
    c.px(10, 11, tel[5])  # plump corner highlight
    c.px(12, 13, tel[1])  # diagonal crease

    # 2) Fallen/askew warm rust-terracotta cushion on right seat (x=32..39, y=10..17)
    for y in range(10, 18):
        for x in range(32, 40):
            # Tilted diamond/square pillow mask
            dx = (x - 35.5) * 0.9 + (y - 13.5) * 0.3
            dy = -(x - 35.5) * 0.3 + (y - 13.5) * 1.0
            if abs(dx) <= 3.3 and abs(dy) <= 3.1:
                if abs(dx) >= 2.5 or abs(dy) >= 2.3:
                    c.px(x, y, ink[0])
                elif dx + dy < -1.0:
                    c.px(x, y, aka[6])
                elif dx + dy < 1.2:
                    c.px(x, y, aka[5])
                else:
                    c.px(x, y, aka[3])

    # 3) Thrown crumpled cream/navy/red check blanket cascading over center-right seat & front skirt (x=23..35, y=12..27)
    blanket_rows = [
        (12, 26, 32),
        (13, 25, 33),
        (14, 24, 34),
        (15, 24, 34),
        (16, 23, 35),
        (17, 23, 35),
        (18, 24, 34),
        (19, 24, 34),
        (20, 25, 34),
        (21, 25, 33),
        (22, 26, 33),
        (23, 26, 32),
        (24, 27, 32),
        (25, 27, 31),
        (26, 28, 30),
    ]
    for y, bx0, bx1 in blanket_rows:
        c.px(bx0 - 1, y, ink[0])
        c.px(bx1 + 1, y, ink[0])
        for x in range(bx0, bx1 + 1):
            shade = 0 if y in (15, 16, 17) else (1 if y <= 21 else 2)
            # Fold shadow trough along diagonal x - y == 10
            if (x - y) in (10, 11):
                shade = min(2, shade + 1)
            # Subtle Korean apartment knit plaid stripe
            if x % 4 == 0:
                col = nav[3 - shade]
            elif y % 4 == 0:
                col = red[3 - shade]
            else:
                col = crm[5 - shade]
            c.px(x, y, col)
    c.hline(26, 32, 11, ink[0])
    c.hline(28, 30, 27, cha[6])  # blanket fringe tassel tips
    c.hline(27, 31, 28, ink[0])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-hom-tv — 48x32px (3x2, Class A)
# 재난 문자 떠 있는 거실 벽걸이 TV 장 — Warm-wood media console under a
# flat-screen TV displaying an emergency alert banner.
# ---------------------------------------------------------------------------
def make_hom_tv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    nav = R["navy"]
    red = R["red"]
    cha = R["cha"]
    wht = R["white"]
    wod = R["wood"]
    fwd = R["floorwood"]
    dwd = R["darkwood"]
    brk = R["brick"]
    grn = R["green"]
    tel = R["teal"]

    # Grounded contact shadow beneath console (y=29..30, x=2..45)
    c.rect(3, 29, 44, 30, kur[0])
    c.hline(5, 42, 30, ink[0])

    # Console short walnut feet (y=28..30)
    for lx in (5, 16, 31, 41):
        c.rect(lx, 28, lx + 1, 30, ink[0])
        c.px(lx, 28, wod[3])
        c.px(lx, 29, dwd[2])

    # --- Wall-Mounted / Bracketed Flat-Screen Smart TV (x=9..38, y=1..16) ---
    # Dark rear wall-mount neck / cable conduit behind TV (x=22..25, y=15..18)
    c.rect(22, 15, 25, 18, ink[0])
    c.vline(23, 15, 17, kur[2])
    c.vline(24, 15, 17, kur[1])

    # Outer TV chassis with 3/4 top edge thickness (y=1..15, x=9..38)
    c.rect(9, 1, 38, 15, ink[0])
    c.hline(10, 37, 1, stl[4])   # crisp 3/4 top metallic bezel plane
    c.hline(10, 37, 2, kur[2])   # upper bezel rim
    c.hline(10, 37, 15, kur[1])  # lower chin bezel
    c.px(36, 15, red[4])         # glowing red power indicator LED

    # --- Emergency Broadcast TV Screen (x=10..37, y=3..14) ---
    # Moody dark night emergency broadcast background
    for y in range(3, 15):
        for x in range(10, 38):
            col = nav[1] if (x + y) < 34 else nav[0]
            if x in (10, 37) or y == 14:
                col = gls[0]
            c.px(x, y, col)

    # Top flashing crimson emergency header banner ("긴급재난문자 / EMERGENCY ALERT", y=3..6, x=11..36)
    c.rect(11, 3, 36, 6, red[2])
    c.hline(11, 36, 3, red[4])
    # Yellow warning triangle icon on left of banner (x=12..15, y=4..6)
    c.px(13, 4, cha[7])
    c.px(14, 4, cha[7])
    c.hline(12, 15, 5, cha[7])
    c.px(13, 5, red[1])  # "!" inside warning icon
    # Crisp white pixel headline blocks across red alert bar
    for tx0, tx1 in [(17, 21), (23, 28), (30, 34)]:
        c.hline(tx0, tx1, 4, wht[6])
        c.hline(tx0, tx1 - 1, 5, red[5])

    # Central emergency alert modal box (x=13..34, y=8..13)
    c.rect(13, 8, 34, 13, gls[1])
    c.frame(13, 8, 34, 13, cha[6])
    # Alert text rows inside modal (Korean civil defense alert typography feel)
    c.hline(15, 22, 9, cha[7])
    c.hline(24, 31, 9, wht[5])
    c.hline(15, 32, 11, wht[6])
    c.hline(15, 27, 12, gls[5])
    # Diagonal screen glass reflection glint
    c.px(11, 7, gls[4])
    c.px(12, 6, red[5])

    # --- Lower Warm-Wood Korean Living-Room Media Console (x=2..45, y=17..28) ---
    c.rect(2, 17, 45, 28, ink[0])

    # 3/4 Horizontal Wood Console Top Plane (y=18..21, x=3..44)
    for y in range(18, 22):
        for x in range(3, 45):
            grain = (x // 4 + y) % 3 == 0
            base = fwd[4] if y == 21 else (fwd[3] if not grain else cha[5])
            # Subtle crimson/blue screen glow reflecting onto center console surface!
            if 13 <= x <= 34 and y in (18, 19):
                base = brk[4] if (x + y) % 2 == 0 else fwd[4]
            c.px(x, y, base)
    c.hline(3, 44, 21, cha[6])  # crisp front wood edge highlight

    # Front Cabinet Doors & Center Open AV Shelf (y=22..27, x=3..44)
    for y in range(22, 28):
        for x in range(3, 45):
            col = fwd[2] if (x + y * 2) % 5 != 0 else wod[3]
            if y == 27:
                col = dwd[2]
            c.px(x, y, col)

    # Left drawer (x=4..15, y=23..26) & Right drawer (x=32..43, y=23..26)
    for dx0, dx1 in [(4, 15), (32, 43)]:
        c.frame(dx0, 23, dx1, 26, dwd[2])
        c.hline(dx0 + 1, dx1 - 1, 23, fwd[3])
        c.hline(dx0 + 4, dx1 - 4, 24, stl[4])  # sleek brushed metal handle

    # Center recessed dark AV compartment with set-top box (x=17..30, y=23..26)
    c.rect(17, 23, 30, 26, ink[0])
    c.rect(19, 24, 28, 25, kur[2])  # IPTV set-top box
    c.px(20, 24, tel[4])            # digital clock / status LED
    c.px(21, 24, tel[5])
    c.px(27, 24, grn[4])

    # --- Props on Console Top: Dual-Antenna Wi-Fi Router (left) & Remote (right) ---
    # Black Korean apartment Wi-Fi router (x=4..9, y=13..19)
    c.vline(5, 13, 17, kur[1])      # left antenna
    c.vline(8, 13, 17, kur[2])      # right antenna
    c.rect(4, 17, 9, 19, ink[0])
    c.hline(5, 8, 17, kur[3])
    c.px(5, 18, grn[4])             # blinking LAN LEDs
    c.px(6, 18, tel[5])
    c.px(8, 18, cha[7])

    # Black TV remote control & small emergency candle/cup on right (x=37..42, y=18..20)
    c.rect(37, 18, 41, 20, kur[1])
    c.px(38, 19, red[4])            # red power button on remote
    c.px(39, 19, stl[5])
    c.px(40, 19, stl[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-hom-frid — 32x48px (2x3, Class A)
# 자석·메모 붙은 양문형 가정용 냉장고 — Silver double-door apartment
# refrigerator dotted with delivery magnets and notes.
# ---------------------------------------------------------------------------
def make_hom_frid() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    blu = R["blue"]
    pnk = R["pink"]
    grn = R["green"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]

    # Grounded base shadow & leveling feet (y=44..46, x=3..28)
    c.rect(3, 45, 28, 46, kur[0])
    c.hline(5, 26, 46, ink[0])

    # --- Main Brushed-Silver Double-Door Fridge Body (x=4..27, y=4..45) ---
    c.rect(4, 4, 27, 45, ink[0])

    # 3/4 Top Plane of Refrigerator (y=5..10, x=5..26)
    for y in range(5, 11):
        for x in range(5, 27):
            if y == 5:
                col = stl[4]
            elif y == 10:
                col = wht[5]  # crisp 3/4 top-front bevel highlight
            else:
                col = cwh[4] if x < 18 else cwh[3]
            c.px(x, y, col)
    # Top door hinge covers at left & right corners
    c.rect(5, 9, 7, 10, stl[3])
    c.rect(24, 9, 26, 10, stl[2])

    # Household items stored atop fridge: emergency ramyeon/cereal box + kimchi container
    # Left: Warm orange/brown cardboard snack/ramyeon box (x=7..13, y=2..7)
    c.rect(7, 2, 13, 7, ink[0])
    c.hline(8, 12, 3, cha[7])   # box top plane
    c.hline(8, 12, 4, aka[6])
    c.rect(8, 5, 12, 6, aka[4]) # box front face
    c.px(9, 5, red[4])
    c.px(10, 5, wht[5])
    # Right: Translucent container with red airtight lid (x=16..22, y=4..8)
    c.rect(16, 4, 22, 8, ink[0])
    c.hline(17, 21, 5, brk[4])  # red-brown kimchi container lid
    c.rect(17, 6, 21, 7, cwh[4])

    # --- Front Vertical Brushed-Stainless Double Doors (y=11..43) ---
    # Left Freezer Door (x=5..15) and Right Fridge Door (x=17..26), seam at x=16
    for y in range(11, 44):
        for x in range(5, 27):
            if x == 16:
                c.px(x, y, ink[0])  # crisp center vertical split
                continue
            # Brushed metallic diagonal sheen across silver doors
            diag = x + (y // 2)
            if 18 <= diag <= 23:
                col = cwh[5]
            elif 15 <= diag <= 27:
                col = cwh[4]
            elif diag < 15:
                col = stl[5]
            else:
                col = stl[4]
            # Subtle side edge shading on each door
            if x in (5, 17):
                col = wht[5] if y < 28 else cwh[4]
            elif x in (15, 26):
                col = stl[3]
            if y == 43:
                col = stl[2]
            c.px(x, y, col)

    # Bottom dark kickplate vent grille (y=44, x=5..26)
    c.hline(5, 26, 44, kur[1])
    for vx in range(7, 25, 3):
        c.px(vx, 44, stl[3])

    # Recessed center vertical pocket handles (x=14..15 and x=17..18, y=19..33)
    c.rect(14, 19, 15, 33, stl[2])
    c.vline(15, 19, 33, kur[1])
    c.rect(17, 19, 18, 33, stl[2])
    c.vline(17, 19, 33, kur[1])
    c.vline(18, 19, 33, stl[4])

    # Left Door Digital Temperature LED Display & Water/Ice Dispenser Recess (x=7..12, y=16..25)
    c.rect(7, 16, 12, 25, kur[1])
    c.frame(7, 16, 12, 25, stl[2])
    # Glowing cyan/teal digital temperature readout ("-18" / " 3")
    c.px(8, 17, tel[5])
    c.px(9, 17, tel[4])
    c.px(11, 17, gls[5])
    # Dispenser recess cavity (y=20..24)
    c.rect(8, 20, 11, 24, ink[0])
    c.hline(8, 11, 24, stl[4])  # drip tray
    c.px(9, 20, stl[5])         # water nozzle

    # --- Delivery Magnets, Emergency Notes & Stickers ---
    # 1) Upper-left round red magnet holding small white pharmacy/clinic card (x=8..11, y=12..14)
    c.rect(8, 12, 11, 14, wht[5])
    c.px(9, 12, red[3])

    # 2) Right door: Yellow sticky emergency memo with red magnet pin (x=19..23, y=13..17)
    c.rect(19, 13, 23, 17, cha[7])
    c.hline(19, 23, 17, cha[6])
    c.px(21, 13, red[4])        # red round magnet
    c.hline(20, 22, 15, ink[2]) # handwritten note line
    c.hline(20, 21, 16, ink[2])

    # 3) Right door: Korean chicken/Chinese delivery flyer magnet (x=20..25, y=20..25)
    c.rect(20, 20, 25, 25, wht[6])
    c.hline(20, 25, 20, blu[3]) # blue flyer header banner
    c.hline(21, 24, 22, red[3]) # bold phone number print
    c.hline(21, 23, 24, stl[3])

    # 4) Right door: Skewed pink reminder note + green clover magnet (x=19..22, y=28..31)
    c.rect(19, 28, 22, 31, pnk[4])
    c.px(20, 28, grn[3])        # green magnet
    c.hline(20, 21, 30, pnk[2])

    # 5) Standalone blue round magnet lower right (x=24, y=30)
    c.px(24, 29, blu[4])
    c.px(24, 30, blu[2])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-hom-sink — 64x32px (4x2, Class A)
# 설거지 쌓인 아파트 주방 싱크대·가스레인지 — Compact modern Korean kitchen
# counter with stainless sink, two-burner stove, and pot.
# ---------------------------------------------------------------------------
def make_hom_sink() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    tel = R["teal"]
    red = R["red"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    fwd = R["floorwood"]
    til = R["tile"]

    # Grounded contact shadow along 4-tile base (y=29..30, x=2..61)
    c.rect(2, 29, 61, 30, kur[0])
    c.hline(4, 59, 30, ink[0])

    # --- Main Kitchen Counter Silhouette (x=2..61, y=4..29) ---
    c.rect(2, 4, 61, 29, ink[0])

    # Low rear backsplash tile lip along north edge (y=5..6, x=3..60)
    for x in range(3, 61):
        c.px(x, 5, til[5] if (x // 6) % 2 == 0 else cwh[4])
        c.px(x, 6, til[3])

    # 3/4 Engineered Quartz / Cream Countertop Plane (y=7..16, x=3..60)
    for y in range(7, 17):
        for x in range(3, 61):
            speck = (x * 5 + y * 3) % 11 == 0
            if y == 16:
                col = wht[6]  # crisp front countertop bullnose highlight
            elif y == 15:
                col = crm[5]
            else:
                col = crm[5] if not speck else kin[3]
            c.px(x, y, col)

    # --- Left Drying Zone (x=4..10, y=6..14): Dish Soap, Sponge & Stacked Plates ---
    c.rect(4, 8, 9, 14, stl[3])  # grey draining mat
    # White stacked plates leaning in rack (x=4..7, y=6..12)
    c.rect(4, 6, 7, 11, ink[0])
    c.vline(5, 7, 10, wht[6])
    c.vline(6, 7, 10, cwh[4])
    # Green dish soap pump bottle (x=8..9, y=5..9) & yellow sponge (x=6..8, y=12..13)
    c.rect(8, 6, 9, 9, grn[3])
    c.px(8, 5, wht[6])
    c.px(9, 7, grn[4])
    c.rect(6, 12, 8, 13, cha[7])

    # --- Recessed Stainless-Steel Sink Basin Packed with Unwashed Dishes (x=11..29, y=7..15) ---
    c.rect(11, 7, 29, 15, stl[2])
    c.frame(11, 7, 29, 15, stl[1])
    # Inner stainless wall & soapy standing water (x=12..28, y=8..14)
    c.rect(12, 8, 28, 10, stl[4])
    c.rect(12, 10, 28, 14, gls[3])
    c.hline(13, 27, 8, stl[5])

    # Sleek Chrome Gooseneck Faucet rising above sink center (x=18..22, y=1..8)
    c.vline(19, 2, 7, ink[0])
    c.vline(20, 1, 7, stl[5])
    c.px(20, 1, wht[6])
    c.hline(20, 22, 2, stl[6])
    c.px(22, 3, stl[4])         # downward spout tip
    c.px(17, 6, stl[5])         # single-lever mixer handle

    # Stacked Dirty Dishes inside Sink Basin!
    # 1) Tilted white ceramic rice bowls (x=13..17, y=9..13)
    c.ellipse(15.0, 11.0, 2.4, 1.8, ink[0])
    c.ellipse(15.0, 11.0, 1.6, 1.1, wht[5])
    c.px(14, 10, wht[6])
    # 2) Chili-broth stained Korean ramyeon bowl + wooden chopsticks sticking out (x=18..24, y=10..14)
    c.ellipse(21.0, 12.0, 3.0, 2.0, ink[0])
    c.ellipse(21.0, 12.0, 2.2, 1.3, wht[4])
    c.hline(20, 22, 12, aka[5])  # leftover red tteokbokki/ramyeon sauce stain
    c.line(21, 11, 25, 7, fwd[3])  # chopstick 1
    c.line(22, 12, 26, 8, fwd[2])  # chopstick 2
    # 3) Overturned blue coffee mug & soap bubbles (x=24..27, y=11..13)
    c.rect(24, 11, 27, 13, blu[4])
    c.px(25, 11, blu[5])
    c.px(13, 13, wht[6])         # white soap suds
    c.px(17, 13, gls[6])

    # --- Center Prep Space: Wood Cutting Board & Chef Knife (x=31..38, y=8..14) ---
    c.rect(31, 8, 37, 14, fwd[3])
    c.hline(31, 37, 14, fwd[1])
    c.hline(32, 36, 9, cha[6])
    # Steel kitchen knife resting diagonally across board
    c.hline(32, 35, 11, stl[6])
    c.hline(33, 35, 12, stl[4])
    c.rect(36, 11, 37, 12, kur[1])  # black knife handle
    c.px(33, 10, red[3])            # food prep trace

    # --- Right 2-Burner Built-In Gas Stove + Golden Korean Ramyeon Pot (x=40..59, y=7..15) ---
    c.rect(40, 7, 59, 15, kur[1])
    c.frame(40, 7, 59, 15, stl[2])

    # Left Burner (cx=45, cy=11) topped with classic Korean golden 양은냄비 (aluminum pot)!
    c.px(42, 11, kur[3])  # cast iron grate tips peeking out
    c.px(48, 11, kur[3])
    # Golden pot body & slightly askew lid (x=42..49, y=6..13)
    c.ellipse(45.5, 10.5, 3.8, 2.8, ink[0])
    c.ellipse(45.5, 10.5, 2.9, 2.0, cha[5])
    # Simmering red ramyeon broth peeking under tilted lid edge
    c.hline(44, 47, 10, red[3])
    # Golden aluminum lid shifted 1px top-left (cx=45.2, cy=8.8)
    c.ellipse(45.2, 8.8, 3.4, 2.1, ink[0])
    c.ellipse(45.2, 8.8, 2.6, 1.4, cha[6])
    c.hline(44, 46, 8, cha[7])
    c.px(45, 8, kur[2])   # black lid knob
    c.px(41, 10, cha[6])  # left pot loop handle
    c.px(49, 10, cha[5])  # right pot loop handle

    # Right Burner (cx=54, cy=11): exposed 4-prong cast-iron gas grate + blue pilot ring
    c.ellipse(54.0, 11.0, 3.2, 2.2, kur[0])
    c.ellipse_ring(54.0, 11.0, 2.2, 1.5, 1.0, 0.6, gls[5])  # subtle blue gas flame ring
    c.px(54, 11, kur[2])
    for gx, gy in [(51, 9), (57, 9), (51, 13), (57, 13), (54, 9), (54, 13)]:
        c.px(gx, gy, stl[4])

    # --- Front Modern Apartment Lower Cabinets, Drawers & Stove Knobs (y=17..28, x=3..60) ---
    # Recessed dark toe-kick along bottom (y=27..28)
    c.rect(3, 27, 60, 28, kur[1])
    c.hline(3, 60, 27, ink[0])

    # Matte cool-white cabinet front panels (y=17..26, x=3..60)
    for y in range(17, 27):
        for x in range(3, 61):
            col = cwh[3] if y == 17 else (cwh[4] if y <= 23 else cwh[2])
            c.px(x, y, col)

    # Vertical cabinet dividers at x=16, 29, 39
    for dx in (16, 29, 39):
        c.vline(dx, 17, 26, stl[2])

    # Under-sink door handles (x=14, 18, y=19..22) + hanging teal dish towel (x=21..25, y=18..24)
    c.vline(14, 19, 22, stl[4])
    c.vline(18, 19, 22, stl[4])
    c.hline(20, 26, 18, stl[4])  # towel bar on right sink door
    c.rect(21, 18, 25, 24, ink[0])
    for y in range(19, 24):
        c.px(22, y, tel[4])
        c.px(23, y, tel[5] if y < 22 else tel[4])
        c.px(24, y, tel[3])

    # Center 3 utensil drawers (x=30..38, horizontal seams at y=20, 23)
    c.hline(30, 38, 20, stl[2])
    c.hline(30, 38, 23, ink[0])  # middle drawer slightly ajar!
    for hy in (18, 21, 25):
        c.hline(33, 35, hy, stl[4])

    # Under-stove dark control panel strip with rotary gas ignition knobs (x=40..59, y=17..19)
    c.rect(40, 17, 59, 19, kur[2])
    for kx in (45, 54):
        c.rect(kx, 18, kx + 1, 19, stl[5])
        c.px(kx, 18, wht[6])
    c.px(50, 18, red[4])  # stove safety indicator dot
    # Pot storage cabinet seam below stove
    c.vline(49, 20, 26, stl[2])
    c.hline(44, 47, 21, stl[4])
    c.hline(51, 54, 21, stl[4])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-hom-tbl — 48x32px (3x2, Class A)
# 거실 원목 4인 식탁·비상 라디오·생수 — Apartment dining table laid with
# bottled water, flashlight, canned food, and radio.
# ---------------------------------------------------------------------------
def make_hom_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    fwd = R["floorwood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    grn = R["green"]
    yel = R["yellow"]
    mos = R["moss"]

    # Grounded contact shadow clusters beneath table legs and chairs (y=27..30)
    c.rect(5, 28, 38, 30, kur[0])
    c.rect(38, 25, 45, 28, kur[0])
    c.hline(6, 37, 29, ink[0])

    # --- Two North Dining Chairs Tucked Behind Table (x=9..17 & x=26..34, y=2..7) ---
    for cx0, cx1 in [(9, 17), (26, 34)]:
        c.rect(cx0, 2, cx1, 7, ink[0])
        c.hline(cx0 + 1, cx1 - 1, 3, cha[6])  # top wooden backrest rail
        c.hline(cx0 + 1, cx1 - 1, 4, fwd[3])
        # Open slat cutouts
        c.px(cx0 + 3, 5, None)
        c.px(cx1 - 3, 5, None)
        c.vline(cx0 + 1, 4, 6, fwd[3])
        c.vline(cx1 - 1, 4, 6, wod[3])

    # --- Right Side Dining Chair Pulled Out Skewed (x=37..45, y=11..28) ---
    # Seat plane (x=37..44, y=16..20)
    c.rect(37, 16, 44, 21, ink[0])
    c.rect(38, 17, 43, 19, crm[4])  # padded fabric seat cushion
    c.hline(38, 43, 20, fwd[2])
    # Chair backrest rising on outer right (x=42..45, y=10..18)
    c.rect(42, 10, 45, 19, ink[0])
    c.vline(43, 11, 17, cha[5])
    c.vline(44, 11, 17, fwd[2])
    # Chair legs (y=21..27)
    c.vline(38, 21, 27, dwd[2])
    c.vline(43, 21, 27, wod[2])
    c.px(44, 21, ink[0])

    # --- Rear & Front Tapered Oak Table Legs ---
    # Rear legs in shadow (y=20..25)
    c.rect(8, 20, 9, 25, dwd[1])
    c.rect(33, 20, 34, 25, dwd[1])

    # --- 4-Person Warm Oak Tabletop (x=4..38, y=6..20) ---
    c.rect(4, 6, 38, 20, ink[0])
    # 3/4 Horizontal Wood Plank Surface (y=7..17, x=5..37)
    for y in range(7, 18):
        for x in range(5, 38):
            plank_seam = y in (10, 14)
            grain = (x // 5 + y) % 4 == 0
            if y == 7:
                col = cha[6] if x < 28 else fwd[4]
            elif y == 17:
                col = cha[7]  # crisp front tabletop bevel highlight
            elif plank_seam:
                col = fwd[2]
            else:
                col = fwd[4] if not grain else cha[5]
            c.px(x, y, col)

    # Front vertical wood apron thickness (y=18..19, x=5..37)
    c.hline(5, 37, 18, fwd[2])
    c.hline(5, 37, 19, wod[2])

    # Sturdy front oak table legs (x=5..7 and x=35..37, y=20..29)
    for lx in (5, 35):
        c.rect(lx, 20, lx + 2, 29, ink[0])
        c.vline(lx + 1, 20, 28, fwd[3] if lx == 5 else fwd[2])

    # --- Survival Supplies Laid Out Across Tabletop ---
    # 1) Emergency Crank/Portable Radio on left (x=7..14, y=8..13) + angled silver antenna
    c.line(8, 8, 12, 4, stl[5])   # telescoping metal antenna reaching above table edge!
    c.px(12, 4, wht[6])
    c.rect(7, 8, 14, 13, ink[0])
    c.hline(8, 13, 9, mos[3])     # olive-drab survival radio top
    c.rect(8, 10, 13, 12, kur[2]) # front speaker & tuner face
    c.rect(11, 10, 12, 11, cha[7])  # illuminated analog tuning window
    c.px(9, 10, red[4])           # red power/alert LED
    c.px(9, 11, grn[4])           # battery charge LED

    # 2) Bottled Drinking Water (생수): tall 2L PET bottle standing + 500ml lying flat (x=17..26, y=4..14)
    # Standing 2L clear water bottle (x=17..20, y=4..13)
    c.rect(18, 4, 19, 5, blu[3])  # iconic blue plastic screw cap
    c.rect(17, 6, 20, 13, ink[0])
    for y in range(6, 13):
        c.px(18, y, gls[5] if y != 9 else wht[6])
        c.px(19, y, gls[3] if y != 9 else blu[4])  # blue mineral water brand band at y=9
    c.px(18, 7, wht[6])           # bright water specular glint
    # Sideways 500ml bottle (x=21..26, y=11..13)
    c.rect(21, 11, 25, 13, gls[4])
    c.hline(22, 24, 11, gls[6])
    c.px(26, 12, blu[3])          # blue cap pointing right

    # 3) Stacked Canned Food (참치/스팸 통조림, x=28..33, y=7..12)
    # Lower & upper yellow-red tuna cans
    c.rect(28, 7, 32, 12, ink[0])
    c.hline(29, 31, 8, stl[5])    # silver pull-tab lid
    c.hline(29, 31, 9, cha[7])    # yellow Korean tuna can label
    c.hline(29, 31, 10, red[3])
    c.hline(29, 31, 11, cha[6])
    # Second small blue/silver spam can beside it (x=33..36, y=9..12)
    c.rect(33, 9, 36, 12, ink[0])
    c.hline(34, 35, 10, stl[5])
    c.hline(34, 35, 11, blu[3])

    # 4) Heavy Duty Flashlight Switched ON + Unfolded Paper Evacuation Map (y=13..16)
    # Flashlight body (x=11..17, y=14..16) pointing right
    c.rect(11, 14, 17, 16, ink[0])
    c.hline(12, 15, 15, kur[3])
    c.px(16, 15, yel[5])          # bright glowing lens
    # Warm golden flashlight cone washing across wood tabletop (x=18..25, y=14..16)
    for y in range(14, 17):
        for x in range(18, 25):
            if abs(y - 15) <= (x - 17) // 3 + 1:
                c.px(x, y, yel[5] if x <= 20 else cha[7])

    # Unfolded emergency shelter map sheet on lower-right corner (x=27..35, y=13..16)
    c.rect(27, 13, 35, 16, crm[5])
    c.hline(27, 35, 16, crm[3])
    c.line(29, 15, 33, 14, red[3])  # red evacuation route marker
    c.px(33, 14, blu[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-hom-bed — 48x48px (3x3, Class A)
# 침실 헝클어진 퀸 침대·협탁 스탠드 — Modern dark-wood bed with rumpled grey
# duvet beside a glowing bedside lamp.
# ---------------------------------------------------------------------------
def make_hom_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    ibu = R["ibushi"]
    stn = R["stone"]
    pav = R["pavement"]
    stl = R["steel"]
    gls = R["glass"]

    # Grounded contact shadows beneath queen bed & right nightstand (y=25..46)
    c.rect(2, 43, 35, 46, kur[0])
    c.hline(4, 33, 46, ink[0])
    c.rect(36, 25, 46, 27, kur[0])

    # --- Right Side: Matching Dark-Wood Nightstand & Warm Glowing Lamp (x=36..45, y=8..26) ---
    # Nightstand cabinet (x=36..45, y=16..26)
    c.rect(36, 16, 45, 26, ink[0])
    # Top plane brightly lit by warm lamp (y=17..19)
    for y in range(17, 20):
        for x in range(37, 45):
            c.px(x, y, cha[6] if (39 <= x <= 43) else fwd[3])
    c.hline(37, 44, 19, cha[5])
    # Front drawer & open lower cubby (y=20..25)
    c.rect(37, 20, 44, 22, dwd[3])
    c.px(40, 21, stl[5])          # silver drawer knob
    c.px(41, 21, stl[4])
    c.rect(37, 23, 44, 25, dwd[1])
    c.hline(38, 41, 24, crm[4])   # paperback book in cubby

    # Smartphone face-up on nightstand top with glowing cyan alert screen (x=37..38, y=18..19)
    c.px(37, 18, gls[6])
    c.px(38, 18, gls[4])

    # Glowing Bedside Stand Lamp (x=39..44, y=8..18)
    # Round brass/wood base & stem (y=14..18)
    c.rect(40, 16, 43, 18, ink[0])
    c.hline(41, 42, 17, cha[6])
    c.vline(41, 14, 16, cha[5])
    c.vline(42, 14, 16, wod[3])
    # Warm glowing drum lampshade (x=39..44, y=8..14)
    c.rect(39, 8, 44, 14, ink[0])
    c.hline(40, 43, 8, cha[6])
    for y in range(9, 14):
        for x in range(40, 44):
            dist = abs(x - 41.5) + abs(y - 11.5) * 0.6
            if dist <= 1.3:
                col = yel[5]      # hot warm filament core
            elif dist <= 2.2:
                col = cha[7]      # golden shade glow
            else:
                col = aka[6]      # warm amber edge
            c.px(x, y, col)

    # --- Queen Bed: Modern Dark-Wood Headboard (x=3..34, y=4..14) ---
    c.rect(3, 4, 34, 14, ink[0])
    # 3/4 Top walnut ledge of headboard (y=5..6)
    for x in range(4, 34):
        warm_edge = x >= 28
        c.px(x, 5, cha[5] if warm_edge else wod[5])
        c.px(x, 6, fwd[3] if warm_edge else dwd[4])
    # Paneled dark espresso headboard face (y=7..13)
    for y in range(7, 14):
        for x in range(4, 34):
            if x in (13, 23):
                col = dwd[1]
            elif x >= 29:
                col = fwd[2] if y <= 10 else dwd[4]  # warm lamp light grazing right headboard!
            else:
                col = dwd[3] if y <= 9 else dwd[2]
            c.px(x, y, col)

    # --- Bed Platform Frame, Mattress Sheet, Skewed Pillows & Rumpled Grey Duvet (y=12..45) ---
    # Outer dark-wood bed frame & footboard (x=3..34, y=13..45)
    c.rect(3, 13, 34, 45, ink[0])
    # Sturdy dark-wood front corner legs (y=43..45)
    c.rect(4, 43, 6, 45, dwd[2])
    c.rect(31, 43, 33, 45, dwd[2])
    # Front dark-wood footboard rail & side rails (y=40..43)
    c.hline(4, 33, 40, wod[4])
    c.rect(4, 41, 33, 43, dwd[3])
    c.hline(4, 33, 43, dwd[1])

    # Crisp Cream/Cool-White Fitted Mattress Sheet underneath (x=4..33, y=13..39)
    for y in range(13, 40):
        for x in range(4, 34):
            warm = (x >= 26 and y <= 26)
            if warm:
                col = cha[7] if x >= 30 else crm[5]
            else:
                col = crm[5] if x < 22 else cwh[4]
            c.px(x, y, col)

    # Two Pillows: Left neat plump pillow (x=6..17, y=11..17), Right skewed dented pillow (x=19..31, y=12..18)
    # Left pillow
    c.rect(6, 11, 17, 17, ink[0])
    for y in range(12, 17):
        for x in range(7, 17):
            col = wht[6] if y <= 13 else (wht[5] if y <= 15 else cwh[3])
            if x in (11, 12) and y == 14:
                col = cwh[3]  # subtle head dent
            c.px(x, y, col)
    # Right pillow (pushed askew + warm lamp rim on right!)
    for y in range(12, 19):
        shift = (y - 12) // 3
        px0, px1 = 19 + shift, 30 + shift
        c.px(px0, y, ink[0])
        c.px(px1, y, ink[0])
        if y in (12, 18):
            c.hline(px0, px1, y, ink[0])
        else:
            for x in range(px0 + 1, px1):
                if x >= px1 - 2:
                    col = cha[7]  # warm bedside lamp glow on pillow edge!
                elif y <= 14:
                    col = wht[5]
                else:
                    col = cwh[4] if (x + y) % 3 != 0 else cwh[3]
                c.px(x, y, col)

    # --- Rumpled Charcoal-Grey Duvet Thrown Back Diagonally on Right! ---
    # Someone threw back the right corner (x=21..33, y=18..27) when getting out of bed!
    for y in range(18, 41):
        # Diagonal fold-back boundary on upper right: top edge starts at y=18 on left (x=4..19),
        # then drops diagonally down to y=26 on right (x=33)
        for x in range(4, 34):
            top_edge = 18 if x <= 18 else 18 + (x - 18) * 8 // 15
            # Left corner drapes slightly over front rail at y=40..41 (x=5..16)
            bot_edge = 41 if (6 <= x <= 16) else 39
            if y < top_edge or y > bot_edge:
                continue
            if y == top_edge or y == bot_edge:
                c.px(x, y, ink[0])
                continue

            # Folded-back pale inner duvet lining band right along the diagonal turnback!
            if x > 18 and y <= top_edge + 3:
                col = cha[6] if x >= 29 else (crm[6] if y == top_edge + 1 else cwh[4])
                c.px(x, y, col)
                continue

            # Organic diagonal rumple ridges & valleys across grey cotton duvet
            wave = (x * 2 + y * 3) % 13
            warm_rim = (x >= 30 and y <= 31)
            if warm_rim:
                col = cha[5] if wave < 6 else stn[4]
            elif y >= bot_edge - 2:
                col = pav[1] if y == bot_edge - 1 else ibu[2]  # front vertical hang of duvet
            elif wave in (0, 1):
                col = pav[2]  # deep rumple crease valley
            elif wave in (2, 3, 4):
                col = ibu[3]
            elif wave in (5, 6, 7, 8):
                col = ibu[4]
            else:
                col = stn[5]  # raised soft duvet fold highlight
            c.px(x, y, col)

    # Extra crisp fold crease lines inside rumpled duvet for unmistakable cloth volume
    c.line(8, 24, 18, 29, pav[1])
    c.line(9, 23, 18, 28, stn[5])
    c.line(14, 32, 26, 35, pav[1])
    c.line(14, 31, 26, 34, stn[5])
    c.line(19, 19, 32, 26, ink[1])  # crisp seam under folded-back flap

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-hom-desk — 48x32px (3x2, Class A)
# 방 안 컴퓨터 책상·스탠드 조명 — Home study desk with laptop, textbook stack,
# and warm-lit desk lamp.
# ---------------------------------------------------------------------------
def make_hom_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    grn = R["green"]

    # Grounded contact shadow beneath desk legs, drawer pedestal, and study chair (y=28..30)
    c.rect(3, 28, 44, 30, kur[0])
    c.ellipse(21.5, 29.0, 7.5, 1.8, ink[0])

    # --- Study Desk Frame: Left Dark Metal Frame + Right 3-Drawer Pedestal (x=3..44, y=8..29) ---
    # Left tubular charcoal steel legs (x=4..6 and rear x=8..9, y=18..29)
    c.rect(4, 18, 6, 29, ink[0])
    c.vline(5, 18, 28, kur[3])
    c.rect(8, 18, 9, 25, kur[1])
    c.hline(6, 16, 21, kur[1])  # under-desk modesty / support crossbar

    # Right 3-drawer storage pedestal (x=32..43, y=18..29)
    c.rect(32, 18, 43, 29, ink[0])
    for y in range(19, 29):
        for x in range(33, 43):
            c.px(x, y, cwh[3] if y <= 25 else cwh[2])
    c.hline(33, 42, 21, stl[2])
    c.hline(33, 42, 24, stl[2])
    for hy in (19, 22, 26):
        c.hline(36, 39, hy, stl[4])

    # 3/4 Birch/Oak Desktop Plane (x=3..44, y=8..18)
    c.rect(3, 8, 44, 18, ink[0])
    for y in range(9, 17):
        for x in range(4, 44):
            grain = (x // 5 + y) % 3 == 0
            # Warm lamp pool on right (x=31..42), cool blue laptop glow in center (x=17..28)
            if 32 <= x <= 42 and 10 <= y <= 15:
                col = cha[7] if (34 <= x <= 39 and 11 <= y <= 14) else cha[6]
            elif 17 <= x <= 28 and 11 <= y <= 15:
                col = ced[5] if not grain else cwh[4]
            else:
                col = ced[4] if not grain else fwd[3]
            if y == 16:
                col = cha[6]  # crisp front bevel
            c.px(x, y, col)
    c.hline(4, 43, 17, wod[3])  # desktop front thickness edge

    # --- Left Prop: Stack of 3 Korean Textbooks & Open Spiral Notebook (x=5..15, y=5..15) ---
    # 3 stacked books (x=5..12, y=5..11)
    c.rect(5, 5, 12, 11, ink[0])
    c.rect(6, 6, 11, 7, blu[4])    # top blue textbook cover
    c.px(7, 6, wht[6])             # title label on cover
    c.px(8, 6, wht[5])
    c.hline(6, 11, 8, wht[5])      # white paper page block
    c.hline(6, 11, 9, red[3])      # middle red book spine
    c.hline(6, 11, 10, grn[3])     # bottom green book spine
    # Small open notebook & pen below stack (x=8..15, y=12..15)
    c.rect(8, 12, 14, 15, wht[6])
    c.vline(11, 12, 15, stl[3])    # center spiral binding
    c.hline(9, 10, 13, ink[2])
    c.hline(12, 13, 14, ink[2])
    c.line(15, 12, 15, 15, blu[3]) # ballpoint pen

    # --- Center Prop: Open Glowing Laptop + Wireless Mouse (x=17..31, y=3..15) ---
    # Angled dark laptop display lid (x=17..28, y=3..10)
    c.rect(17, 3, 28, 10, ink[0])
    c.hline(18, 27, 3, stl[4])     # thin metallic lid top edge
    # Illuminated cool-blue laptop screen (x=18..27, y=4..9)
    c.rect(18, 4, 27, 9, gls[2])
    c.rect(19, 5, 25, 8, gls[4])   # active browser/news window
    c.hline(19, 25, 5, red[3])     # emergency breaking-news banner bar!
    c.hline(20, 24, 6, wht[6])
    c.hline(20, 23, 7, gls[6])
    # Silver/dark keyboard deck flat on desk (x=17..28, y=11..15)
    c.rect(17, 11, 28, 15, ink[0])
    c.rect(18, 11, 27, 14, stl[4])
    c.rect(19, 11, 26, 12, kur[1]) # dark chiclet key matrix
    c.rect(22, 13, 23, 14, stl[3]) # trackpad
    # Wireless mouse at x=30, y=12..13
    c.rect(30, 12, 31, 13, kur[1])
    c.px(30, 12, stl[4])

    # --- Right Prop: Ceramic Coffee Mug & Articulated Warm Study Lamp (x=33..43, y=2..14) ---
    # White coffee mug (x=33..35, y=11..13)
    c.rect(33, 11, 35, 13, wht[5])
    c.px(34, 11, dwd[1])           # black coffee inside
    c.px(36, 12, wht[4])           # mug handle

    # Articulated Architect Desk Lamp (x=35..43, y=2..14)
    # Weighted circular dark base on right corner (x=39..42, y=12..14)
    c.rect(39, 12, 42, 14, ink[0])
    c.hline(40, 41, 13, kur[4])
    # Articulated arm rising right then angling up-left
    c.line(41, 12, 43, 6, stl[4])
    c.line(43, 6, 38, 2, stl[5])
    c.px(43, 6, red[3])            # tension joint knob
    # Angled cone lampshade & warm glowing bulb underside (x=34..38, y=2..6)
    c.rect(34, 3, 38, 5, kur[2])
    c.hline(35, 37, 2, kur[4])
    c.hline(34, 37, 5, yel[5])     # glowing warm bulb face
    c.hline(35, 36, 6, cha[7])

    # --- Partially Tucked Swivel Mesh Study Chair Facing Desk (x=16..27, y=14..30) ---
    # Seat edge peeking under desk (x=17..26, y=18..22)
    c.rect(17, 18, 26, 22, ink[0])
    c.rect(18, 19, 25, 21, kur[2])
    # Curved ergonomic dark-navy backrest facing north (viewer sees back of chair! x=17..26, y=14..23)
    c.rect(17, 14, 26, 23, ink[0])
    c.px(17, 14, None)
    c.px(26, 14, None)
    c.hline(18, 25, 14, ink[0])
    c.hline(18, 25, 15, kur[5])    # top plastic frame highlight of chair back
    for y in range(16, 23):
        for x in range(18, 26):
            mesh = (x + y) % 2 == 0
            col = nav[2] if mesh else nav[1]
            if x in (18, 25):
                col = kur[3]
            c.px(x, y, col)
    c.vline(21, 16, 23, kur[2])    # center spine support rib on chair back
    c.vline(22, 16, 23, kur[1])
    # Center gas cylinder & 5-star rolling caster base (y=24..30)
    c.rect(21, 24, 22, 28, kur[2])
    c.line(21, 27, 16, 29, kur[3]) # left caster leg
    c.line(22, 27, 27, 29, kur[3]) # right caster leg
    c.vline(21, 27, 30, kur[4])    # front caster leg
    for wx, wy in [(16, 30), (21, 30), (27, 30)]:
        c.px(wx, wy, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-hom-wash — 48x32px (3x2, Class A)
# 베란다 드럼 세탁기·빨래 건조대 — Front-loading white apartment washer beside
# a folding metal laundry rack.
# ---------------------------------------------------------------------------
def make_hom_wash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    cha = R["cha"]
    brk = R["brick"]
    crm = R["cream"]

    # Grounded contact shadows beneath washer (left) and folding rack legs (right)
    c.rect(2, 28, 24, 30, kur[0])
    c.hline(4, 22, 30, ink[0])
    c.rect(26, 28, 45, 30, kur[0])

    # =========================================================================
    # LEFT: Modern Korean White Front-Loading Drum Washer (x=3..23, y=4..29)
    # =========================================================================
    c.rect(3, 4, 23, 29, ink[0])
    c.px(3, 4, None)
    c.px(23, 4, None)
    c.hline(4, 22, 4, ink[0])

    # 3/4 Top Plane of Washer (y=5..9, x=4..22)
    for y in range(5, 10):
        for x in range(4, 23):
            if y == 9:
                col = wht[6]  # crisp front top bevel
            else:
                col = wht[5] if x < 16 else cwh[4]
            c.px(x, y, col)

    # Laundry detergent bottle & folded pink towel sitting atop washer!
    # Blue liquid detergent bottle with white dosing cap (x=5..9, y=1..7)
    c.rect(6, 1, 7, 2, wht[6])
    c.rect(5, 2, 9, 7, ink[0])
    for y in range(3, 7):
        c.px(6, y, blu[5] if y <= 4 else blu[4])
        c.px(7, y, blu[4])
        c.px(8, y, blu[3])
    c.px(8, 4, blu[2])  # molded bottle handle cutout
    # Folded pink laundry towel stack (x=12..18, y=4..7)
    c.rect(12, 4, 18, 7, ink[0])
    c.hline(13, 17, 5, pnk[5])
    c.hline(13, 17, 6, pnk[3])

    # Control Panel Fascia (y=10..13, x=4..22)
    c.rect(4, 10, 22, 13, cwh[3])
    c.hline(4, 22, 13, stl[3])
    # Left detergent drawer seam (x=4..9, y=10..12)
    c.frame(4, 10, 9, 12, stl[3])
    c.hline(5, 8, 11, wht[5])
    # Center chrome rotary program dial (x=12..13, y=11..12)
    c.rect(12, 11, 13, 12, stl[5])
    c.px(12, 11, wht[6])
    # Right dark LED status screen (x=15..21, y=10..12)
    c.rect(15, 10, 21, 12, kur[1])
    c.px(16, 11, tel[5])
    c.px(17, 11, tel[4])
    c.px(19, 11, grn[4])

    # Front White Enamel Washer Body (y=14..28, x=4..22)
    for y in range(14, 29):
        for x in range(4, 23):
            if y == 28:
                col = stl[3]
            elif x in (4, 5):
                col = wht[5]
            elif x >= 21:
                col = cwh[2]
            else:
                col = wht[4] if y < 24 else cwh[3]
            c.px(x, y, col)
    # Lower-right drain filter access hatch (x=18..21, y=25..27)
    c.frame(18, 25, 21, 27, stl[3])

    # Iconic Circular Front-Loading Glass Drum Door (cx=13.0, cy=20.5, r=5.4)
    c.ellipse(13.0, 20.5, 5.6, 5.6, ink[0])
    c.ellipse(13.0, 20.5, 4.7, 4.7, kur[2])   # dark chrome outer bezel
    c.ellipse_ring(13.0, 20.5, 4.6, 4.6, 3.5, 3.5, stl[5])  # metallic inner rim
    c.ellipse(13.0, 20.5, 3.4, 3.4, gls[1])   # deep tinted drum glass
    # Wet clothes tumbling inside drum + curved glass specular reflection!
    c.px(12, 21, pnk[4])
    c.px(13, 22, wht[5])
    c.px(14, 21, blu[4])
    c.px(11, 18, gls[6])
    c.px(12, 18, wht[6])
    c.px(11, 19, gls[5])
    c.rect(17, 19, 18, 21, kur[1])            # right door latch handle

    # =========================================================================
    # RIGHT: Folding Veranda Metal Laundry Drying Rack (x=25..46, y=6..29)
    # =========================================================================
    # Rear X-frame silver support legs (drawn first, behind hanging clothes)
    c.line(28, 12, 41, 28, stl[3])
    c.line(42, 12, 29, 28, stl[3])

    # Top Horizontal Stainless-Steel Drying Wing Frame (x=25..45, y=6..12)
    c.hline(26, 44, 6, stl[4])   # back rail
    c.hline(25, 45, 11, stl[6])  # front rail
    c.hline(25, 45, 12, ink[0])
    c.line(26, 6, 25, 11, stl[5])
    c.line(44, 6, 45, 11, stl[4])
    # Parallel drying rods across top rack
    for ry in (8, 9):
        c.hline(26, 44, ry, stl[4])
    # Iconic Korean drying-rack blue plastic corner hinges!
    for jx, jy in [(26, 6), (44, 6), (25, 11), (45, 11), (35, 20)]:
        c.rect(jx, jy, jx + 1, jy + 1, blu[3])
        c.px(jx, jy, blu[4])

    # --- Hanging Laundry Draped Down From Rack Rods ---
    # 1) Crisp white cotton shirt/towel on left (x=27..32, y=8..22)
    c.rect(27, 8, 32, 22, ink[0])
    for y in range(8, 22):
        for x in range(28, 32):
            col = wht[6] if x == 28 else (wht[5] if x != 30 else cwh[3])
            if y == 21:
                col = cwh[3]
            c.px(x, y, col)
    c.px(28, 7, red[4])  # red clothespin
    c.px(31, 7, red[4])

    # 2) Dark navy/denim pants hanging in middle (x=33..38, y=8..24)
    c.rect(33, 8, 38, 24, ink[0])
    for y in range(8, 24):
        for x in range(34, 38):
            col = blu[3] if x == 34 else (nav[3] if x != 36 else nav[1])
            c.px(x, y, col)
    c.vline(36, 17, 23, ink[0])  # split between trouser legs
    c.px(34, 7, cha[7])          # yellow clothespin
    c.px(37, 7, cha[7])

    # 3) Striped terracotta/cream hand towel on right (x=39..43, y=8..19)
    c.rect(39, 8, 43, 19, ink[0])
    for y in range(8, 19):
        stripe = (y in (10, 14, 17))
        for x in range(40, 43):
            if stripe:
                col = brk[4] if x < 42 else brk[3]
            else:
                col = crm[5] if x < 42 else crm[3]
            c.px(x, y, col)
    c.px(40, 7, blu[4])          # blue clothespin

    # Front X-frame tubular steel legs & floor stabilizer bars (drawn in front at edges)
    c.line(27, 12, 32, 28, stl[5])
    c.line(43, 12, 38, 28, stl[5])
    c.hline(28, 33, 28, stl[4])  # left foot tube
    c.hline(37, 42, 28, stl[4])  # right foot tube
    c.px(28, 28, blu[3])         # blue plastic end caps
    c.px(42, 28, blu[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-hom-shoe — 32x48px (2x3, Class A)
# 현관 신발장·우산꽂이·방어용 야구방망이 — Tall white entryway shoe cabinet
# with an aluminum baseball bat leaning ready beside it.
# ---------------------------------------------------------------------------
def make_hom_shoe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    wod = R["wood"]
    fwd = R["floorwood"]

    # Grounded contact shadow beneath cabinet, umbrella stand, and bat tip (y=44..46)
    c.rect(2, 44, 29, 46, kur[0])
    c.hline(4, 28, 46, ink[0])

    # --- Tall Korean Apartment Matte-White Entryway Shoe Cabinet (x=3..22, y=4..44) ---
    c.rect(3, 4, 22, 44, ink[0])

    # 3/4 Top Plane of Cabinet (y=5..9, x=4..21)
    for y in range(5, 10):
        for x in range(4, 22):
            col = wht[6] if y == 9 else (crm[5] if x < 16 else crm[4])
            c.px(x, y, col)

    # Entryway survival items on top of shoe cabinet: KF94 mask box & brass key tray
    # Blue/white KF94 mask dispenser box (x=5..11, y=2..7)
    c.rect(5, 2, 11, 7, ink[0])
    c.hline(6, 10, 3, wht[6])     # tissue/mask pull-out top
    c.rect(6, 4, 10, 6, blu[4])
    c.hline(7, 9, 5, wht[5])
    # Small wooden key tray with silver house key (x=14..19, y=5..7)
    c.rect(14, 5, 19, 7, wod[3])
    c.hline(15, 18, 6, cha[6])
    c.px(16, 6, stl[6])

    # Front Tall Double Cabinet Doors (y=10..38, x=4..21, split seam at x=12..13)
    for y in range(10, 39):
        for x in range(4, 22):
            if x == 12:
                c.px(x, y, stl[2])  # crisp center vertical door seam
                continue
            # Clean warm-white Korean apartment melamine door shading
            diag = x + (y // 3)
            if 10 <= diag <= 16:
                col = wht[6]
            elif diag < 10:
                col = crm[5]
            elif diag <= 22:
                col = crm[4]
            else:
                col = cwh[3]
            if x in (4, 13):
                col = wht[5]
            elif x in (11, 21):
                col = crm[3]
            if y == 38:
                col = stl[3]
            c.px(x, y, col)

    # Subtle horizontal decorative waist groove & minimalist black vertical handles
    c.hline(4, 11, 23, crm[3])
    c.hline(13, 21, 23, crm[3])
    c.vline(10, 20, 25, kur[1])   # left door sleek black handle
    c.vline(14, 20, 25, kur[1])   # right door sleek black handle

    # Small emergency evacuation checklist taped to left cabinet door (x=6..9, y=14..17)
    c.rect(6, 14, 9, 17, cha[7])
    c.px(7, 14, red[3])
    c.hline(7, 8, 16, ink[2])

    # --- Open Bottom Recessed Shoe Cubby ("하부 띄움" Korean Entryway Feature, y=39..44) ---
    c.rect(4, 39, 21, 44, ink[0])
    c.hline(4, 21, 44, kur[1])
    # Pair of white/blue running sneakers tucked ready on left (x=5..11, y=41..43)
    c.rect(5, 41, 7, 43, wht[5])
    c.px(6, 42, blu[4])
    c.rect(9, 41, 11, 43, wht[5])
    c.px(10, 42, blu[4])
    # Pair of brown leather boots/loafers on right (x=14..19, y=41..43)
    c.rect(14, 41, 16, 43, fwd[2])
    c.px(15, 41, cha[5])
    c.rect(17, 41, 19, 43, wod[3])

    # --- Right Side: Cylindrical Umbrella Stand (x=23..29, y=23..44) ---
    # Folded Blue Umbrella & Bright Yellow Umbrella sticking out of stand (y=23..32)
    # Blue umbrella with curved wooden J-handle (x=24..26, y=23..32)
    c.hline(24, 25, 23, fwd[3])
    c.px(24, 24, fwd[2])
    c.vline(25, 24, 32, blu[4])
    c.vline(26, 26, 32, blu[3])
    # Yellow umbrella angled slightly right (x=27..28, y=25..32)
    c.px(28, 25, kur[2])
    c.vline(27, 26, 32, cha[7])
    c.vline(28, 27, 32, cha[6])

    # Perforated Dark-Steel Umbrella Stand Cylinder (x=23..29, y=31..44)
    c.rect(23, 31, 29, 44, ink[0])
    c.hline(24, 28, 31, stl[4])   # 3/4 elliptical metal top rim
    c.hline(24, 28, 32, ink[0])   # dark hollow opening
    for y in range(33, 44):
        c.px(24, y, kur[3])
        c.px(25, y, stl[3] if y % 2 == 0 else kur[2])
        c.px(26, y, kur[2] if y % 2 == 0 else ink[0])  # perforated mesh holes
        c.px(27, y, kur[2])
        c.px(28, y, kur[1])

    # --- Leaning Aluminum Defense Baseball Bat (방어용 야구방망이, x=20..25, y=18..45) ---
    # Positioned leaning diagonally against the front-right corner of the shoe cabinet!
    # Thick metallic silver barrel at top (y=18..29) tapering to black taped handle & knob at bottom (y=30..45)
    for y in range(18, 46):
        t = (y - 18) / 27.0
        cx = 20.5 + t * 3.5  # leans from x~20.5 at y=18 down to x~24.0 at y=45
        if y <= 29:
            # Thick brushed aluminum barrel (width ~3px + dark outline)
            x0 = int(round(cx - 1.2))
            x1 = x0 + 2
            c.px(x0 - 1, y, ink[0])
            c.px(x1 + 1, y, ink[0])
            if y == 18:
                c.hline(x0, x1, y, stl[5])
                c.hline(x0, x1, y - 1, ink[0])
            elif y in (23, 24):
                # Red athletic brand band / dried crimson survival streak on barrel!
                c.px(x0, y, red[4])
                c.px(x0 + 1, y, red[3])
                c.px(x1, y, red[2])
            else:
                c.px(x0, y, wht[6])      # bright specular metallic highlight
                c.px(x0 + 1, y, stl[5])
                c.px(x1, y, stl[3])
        else:
            # Tapered shaft & black athletic grip tape (y=30..45)
            xh = int(round(cx))
            c.px(xh - 1, y, ink[0])
            c.px(xh + 1, y, ink[0])
            if y <= 34:
                c.px(xh, y, stl[4])
            elif y == 45:
                c.hline(xh - 1, xh + 1, y, stl[5])  # aluminum pommel knob on floor
            else:
                c.px(xh, y, kur[2] if y % 2 == 0 else kur[1])  # spiral black grip tape

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-hom-rug — 48x32px (3x2, Class C, decal)
# 거실 바닥 낡은 베이지 패턴 러그(바닥) — Walkable soft woven beige living-room
# floor rug slightly rumpled at one corner.
# ---------------------------------------------------------------------------
def make_hom_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    # Class C walkable decal: flat floor rug, zero cast drop shadow, crisp woven border,
    # slightly rumpled/turned-up corner at bottom-right.
    sol = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    crm = R["cream"]
    brk = R["brick"]
    aka = R["aka"]
    kaw = R["kawara"]
    ear = R["earth"]

    # Main flat rug bounds: x=3..44, y=3..28 (with bottom-right corner folded inward for x + y > 65)
    for y in range(3, 29):
        for x in range(3, 45):
            # Cut away bottom-right corner where rug is kicked/flipped up (x + y > 65)
            if x + y > 65:
                continue

            # Outer flat woven binding border (non-black muted warm soil/wood outline)
            is_border = (x == 3 or x == 44 or y == 3 or y == 28 or (x + y == 65))
            if is_border:
                c.px(x, y, sol[1] if (x + y) % 2 == 0 else wod[2])
                continue

            # Base woven oat-beige wool field with subtle horizontal kilim weft texture
            weft = (x + y * 2) % 3 == 0
            col = yel[4] if not weft else ced[5]

            # Subtle worn/dusty foot-traffic scuff patches
            if (13 <= x <= 19 and 18 <= y <= 23) or (29 <= x <= 34 and 8 <= y <= 12):
                col = ear[3] if (x + y) % 2 == 0 else ced[4]

            # Outer geometric Greek-key / kilim frame (x=6..41, y=6..25)
            in_outer_frame = (
                (x in (6, 41) and 6 <= y <= 25)
                or (y in (6, 25) and 6 <= x <= 41)
            )
            in_inner_frame = (
                (x in (8, 39) and 8 <= y <= 23)
                or (y in (8, 23) and 8 <= x <= 39)
            )
            if in_outer_frame:
                col = kaw[3] if (x + y) % 2 == 0 else kaw[4]  # muted slate-navy border
            elif in_inner_frame:
                col = brk[4] if (x + y) % 3 != 0 else aka[5]  # warm terracotta inner line
            elif (x in (7, 40) and 7 <= y <= 24) or (y in (7, 24) and 7 <= x <= 40):
                col = crm[5] if (x + y) % 2 == 0 else yel[5]

            # Corner geometric accent squares inside frame
            for cx, cy in [(11, 11), (36, 11), (11, 20), (36, 20)]:
                if abs(x - cx) + abs(y - cy) == 2:
                    col = kaw[4]
                elif abs(x - cx) + abs(y - cy) <= 1:
                    col = aka[5] if (x == cx and y == cy) else crm[5]

            # Center woven diamond medallion (cx=23.5, cy=15.5)
            md = abs(x - 23.5) * 0.65 + abs(y - 15.5) * 1.05
            if 4.6 <= md <= 5.6:
                col = kaw[3]
            elif 3.3 <= md < 4.6:
                col = crm[5] if (x + y) % 2 == 0 else yel[5]
            elif 1.8 <= md < 3.3:
                col = brk[3] if (x + y) % 2 == 0 else aka[5]
            elif md < 1.8:
                col = yel[5]

            # Gentle rumple wave ripple near lower-right before the folded corner
            if 31 <= x <= 38 and 18 <= y <= 25:
                if (x + y) == 56:
                    col = yel[5]  # slight raised fabric ridge
                elif (x + y) == 57:
                    col = sol[3]  # soft shallow fabric valley

            c.px(x, y, col)

    # --- Short Woven Fringe Tassels on Left (x=1..2) & Right (x=45..46) Ends ---
    for y in range(4, 28):
        if y % 2 == 0:
            # Left fringe strand
            c.px(1, y, crm[4] if (y // 2) % 2 == 0 else yel[4])
            c.px(2, y, ced[4])
        else:
            c.px(2, y, sol[2])
        # Right fringe stops above the turned-up bottom-right corner (y <= 19)
        if y <= 19:
            if y % 2 == 0:
                c.px(45, y, ced[4])
                c.px(46, y, crm[4] if (y // 2) % 2 == 0 else yel[4])
            else:
                c.px(45, y, sol[2])

    # --- Slightly Rumpled / Flipped-Back Triangular Corner Flap (bottom-right, x+y <= 65) ---
    # Mirror triangle across fold line x + y = 65: spans roughly x=36..43, y=20..27 where x + y >= 59
    for y in range(19, 28):
        for x in range(35, 45):
            s = x + y
            if 59 <= s <= 64 and x >= 36 and y >= 20:
                if s == 59 or x == 36 or y == 20:
                    c.px(x, y, sol[2])  # crisp flap edge & contact crease on rug
                elif s == 64:
                    c.px(x, y, yel[5])  # bright fold ridge highlight
                else:
                    # Muted pale canvas/jute backing underside of woven rug
                    c.px(x, y, ced[5] if (x + y) % 2 == 0 else ear[4])
            elif s == 58 and x >= 36 and y >= 20:
                c.px(x, y, sol[1])      # 1px soft crease shadow right under flipped flap

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-hom-sofa", 3, 2, "Class A", make_hom_sofa),
    ("oz-w03-hom-tv", 3, 2, "Class A", make_hom_tv),
    ("oz-w03-hom-frid", 2, 3, "Class A", make_hom_frid),
    ("oz-w03-hom-sink", 4, 2, "Class A", make_hom_sink),
    ("oz-w03-hom-tbl", 3, 2, "Class A", make_hom_tbl),
    ("oz-w03-hom-bed", 3, 3, "Class A", make_hom_bed),
    ("oz-w03-hom-desk", 3, 2, "Class A", make_hom_desk),
    ("oz-w03-hom-wash", 3, 2, "Class A", make_hom_wash),
    ("oz-w03-hom-shoe", 2, 3, "Class A", make_hom_shoe),
    ("oz-w03-hom-rug", 3, 2, "Class C (decal)", make_hom_rug),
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
    cell_w, cell_h = 310, 320
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b10 Apartment Interior Furniture (4x QA + 1x | occult-zombie.json)",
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
        stage_y = y0 + 12 + (244 - sp4.height) // 2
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

        short_id = item_id.replace("oz-w03-", "")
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
