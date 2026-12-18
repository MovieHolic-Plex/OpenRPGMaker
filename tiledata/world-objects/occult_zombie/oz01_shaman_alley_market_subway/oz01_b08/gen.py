#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b08.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b08
Title: 낡은 아파트 복도·옥상·경비실·관리실 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front vertical face, moody overcast top-left light)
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
# 1. oz-w01-apt-grd — 48x32px (3x2, Class A)
# 아파트 경비실 창문·CCTV 모니터 책상 — Cramped security guard desk with
# four-split static CCTV monitor and key rack.
# ---------------------------------------------------------------------------
def make_apt_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    cha = R["cha"]
    grn = R["green"]

    # Ground contact shadow (y=28..30)
    c.ellipse(23.5, 29.0, 21.5, 2.2, kur[0])
    c.rect(4, 28, 43, 29, ink[0])

    # --- Back Guardroom Sliding Aluminum Sash Window & Wall Partition (x=3..44, y=1..14) ---
    # 3/4 top sill/lintel depth of guardroom partition wall (y=1..3)
    c.rect(3, 1, 44, 3, ink[0])
    c.hline(4, 43, 2, con[4])
    c.hline(4, 29, 3, stl[5])  # aluminum window top frame highlight
    c.hline(30, 43, 3, con[3])

    # Sliding aluminum window frame on left/center (x=3..29, y=3..14)
    c.rect(3, 4, 29, 14, ink[0])
    c.frame(4, 4, 28, 13, stl[4])
    c.vline(16, 4, 13, stl[3])  # center sliding sash mullion
    c.vline(17, 4, 13, ink[0])

    # Left glass pane (x=5..15, y=5..12) with blue "경비실" sign plate & overcast glare
    c.rect(5, 5, 15, 12, gls[1])
    c.line(6, 11, 11, 6, gls[3])
    c.line(8, 11, 13, 6, gls[4])
    # Small blue-and-white "경비실" acrylic sign taped inside glass (x=6..13, y=6..9)
    c.rect(6, 6, 13, 9, blu[2])
    c.hline(7, 12, 7, wht[5])
    c.px(8, 8, wht[4])
    c.px(10, 8, wht[4])
    c.px(12, 8, yel[4])

    # Right glass pane (x=18..27, y=5..12) slightly slid open with X masking tape over crack
    c.rect(18, 5, 27, 12, gls[0])
    c.rect(18, 5, 24, 12, gls[2])
    c.vline(24, 5, 12, stl[4])  # inner sliding sash bar
    c.line(19, 6, 23, 10, yel[4])  # tape on cracked glass
    c.line(23, 6, 19, 10, yel[3])

    # Right back wall section with Wooden Key Rack Cabinet ("열쇠함", x=30..44, y=3..14)
    c.rect(30, 4, 44, 14, con[2])
    c.vline(44, 2, 14, ink[0])
    # Wooden open key rack board (x=31..42, y=4..12)
    c.rect(31, 4, 42, 12, dwd[0])
    c.frame(31, 4, 42, 12, wod[3])
    c.hline(32, 41, 4, wod[5])
    c.rect(32, 5, 41, 11, dwd[2])
    # Two rows of hanging apartment master keys with colored plastic number tags
    for kx, tag_col in ((33, red[3]), (35, blu[4]), (37, yel[4]), (39, grn[4]), (40, cwh[4])):
        c.px(kx, 6, stl[5])     # hook
        c.px(kx, 7, tag_col)    # plastic room tag
        c.px(kx, 8, cha[6])     # brass key shaft
    for kx, tag_col in ((33, yel[4]), (36, red[4]), (38, blu[3]), (40, grn[3])):
        c.px(kx, 9, stl[4])
        c.px(kx, 10, tag_col)
        c.px(kx, 11, stl[5])

    # --- Cramped Steel & Formica Guard Desk (x=3..44, y=12..28) ---
    # 3/4 Top plane of desk (x=3..44, y=12..18)
    c.rect(3, 12, 44, 18, ink[0])
    for y in range(13, 18):
        tone = ced[5] if y == 13 else (ced[4] if y <= 15 else ced[3])
        c.hline(4, 43, y, tone)
    c.hline(4, 43, 18, wod[2])  # desktop front lip bevel
    c.hline(4, 43, 19, ink[0])

    # Desk Front Vertical Face (x=4..43, y=20..28) — classic Korean grey steel office desk
    c.rect(4, 20, 43, 28, ink[0])
    # Left modesty panel & kneehole recess (x=5..28, y=20..27)
    c.rect(5, 20, 15, 27, stl[2])
    c.hline(5, 15, 20, stl[3])
    c.vline(5, 20, 27, stl[4])
    # Taped yellow/red "외부인 출입통제" warning sign on front left panel (x=7..13, y=21..25)
    c.rect(7, 21, 13, 25, wht[4])
    c.hline(7, 13, 21, red[3])
    c.hline(8, 12, 23, kur[2])
    c.hline(8, 11, 24, red[2])

    # Dark kneehole space under center of desk with guard stool leg peeking out (x=16..28, y=20..28)
    c.rect(16, 20, 28, 28, kur[0])
    c.rect(17, 20, 27, 22, ink[1])
    # Tucked-in blue vinyl guard stool under kneehole (x=19..25, y=22..28)
    c.rect(19, 22, 25, 24, blu[2])
    c.hline(20, 24, 22, blu[4])
    c.vline(20, 25, 28, stl[3])
    c.vline(24, 25, 28, stl[2])

    # Right 3-drawer dented steel pedestal (x=29..42, y=20..27)
    c.rect(29, 20, 42, 27, stl[3])
    c.vline(29, 20, 27, stl[1])
    c.vline(42, 20, 27, stl[2])
    for dy in (22, 25):
        c.hline(30, 41, dy, ink[0])
    for hy in (21, 23, 26):
        c.hline(34, 37, hy, stl[5])  # chrome drawer pulls
    # Rust scuff at bottom drawer corner
    c.px(40, 26, cha[3])
    c.px(41, 27, cha[4])
    # Desk corner legs touching floor (y=28)
    c.px(5, 28, stl[3])
    c.px(15, 28, stl[2])
    c.px(29, 28, stl[2])
    c.px(42, 28, stl[3])

    # --- 4-Split Static CCTV Monitor on Left-Center of Desk (x=7..21, y=6..17) ---
    # Monitor stand base on desktop
    c.ellipse(14.0, 16.5, 4.2, 1.4, ink[0])
    c.hline(11, 17, 16, kur[3])
    c.rect(13, 14, 15, 16, kur[2])
    # Chunky dark housing with 3/4 top hood (x=7..21, y=6..15)
    c.rect(7, 6, 21, 15, ink[0])
    c.hline(8, 20, 6, kur[4])   # 3/4 top bezel plane highlight
    c.hline(8, 20, 7, kur[3])
    c.frame(8, 8, 20, 14, kur[2])
    # 2x2 Quad-split static CCTV feeds inside screen (x=9..19, y=8..13)
    # Top-left cam 1 (corridor static)
    c.rect(9, 8, 13, 10, gls[2])
    c.px(10, 9, cwh[4])
    c.px(12, 8, gls[5])
    c.px(11, 10, gls[0])
    # Top-right cam 2 (elevator static noise)
    c.rect(15, 8, 19, 10, gls[1])
    c.px(16, 8, wht[5])
    c.px(18, 9, gls[4])
    c.px(17, 10, cwh[3])
    # Bottom-left cam 3 (parking lot dark feed)
    c.rect(9, 12, 13, 13, gls[0])
    c.px(10, 12, gls[4])
    c.px(12, 13, cwh[4])
    # Bottom-right cam 4 (signal lost red/snow)
    c.rect(15, 12, 19, 13, gls[2])
    c.px(16, 12, red[3])
    c.px(18, 13, wht[5])
    # Crosshair quad-split grid dividers
    c.vline(14, 8, 13, kur[0])
    c.hline(9, 19, 11, kur[0])
    # Tiny glowing green power LED & red REC LED on bottom bezel
    c.px(19, 14, grn[4])
    c.px(17, 14, red[4])

    # --- Open Visitor Logbook ("출입일지"), Intercom Phone & Paper Cup on Desk ---
    # Open white logbook (x=23..31, y=13..17)
    c.rect(23, 13, 31, 17, ink[0])
    c.rect(24, 14, 26, 16, wht[5])
    c.rect(28, 14, 30, 16, crm[4])
    c.vline(27, 14, 16, crm[2])  # spine crease
    c.px(25, 15, kur[3])         # handwritten ink line
    c.px(29, 15, red[3])         # red approval stamp mark

    # Guardhouse grey intercom phone + red emergency flashlight on right (x=33..42, y=12..17)
    c.rect(33, 12, 38, 16, ink[0])
    c.rect(34, 13, 37, 15, stl[4])
    c.rect(34, 12, 35, 15, kur[2])  # handset
    c.px(36, 14, cwh[4])            # keypad glint
    # Red emergency signal baton / flashlight lying on right edge (x=39..43, y=14..16)
    c.hline(39, 42, 15, red[4])
    c.px(39, 15, kur[2])
    c.px(42, 15, red[5])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-apt-mail — 48x32px (3x2, Class A)
# 벽부형 낡은 아파트 우편함 뭉치 — Grid of dented beige apartment mailboxes
# stuffed with overdue flyers and bills.
# ---------------------------------------------------------------------------
def make_apt_mail() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    stl = R["steel"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    cha = R["cha"]
    aka = R["aka"]
    grn = R["green"]

    # Ground contact shadow & fallen junk mail at foot (y=28..30)
    c.ellipse(23.5, 29.0, 21.0, 2.0, kur[0])
    c.rect(5, 28, 42, 29, ink[0])

    # Stubby steel wall-stand legs under cabinet (y=26..28)
    for lx in (7, 23, 40):
        c.rect(lx, 26, lx + 1, 28, ink[0])
        c.px(lx, 27, stl[3])

    # --- Main Beige Sheet-Metal Mailbox Bank (x=4..43, y=3..26) ---
    # 3/4 Sloped Metal Top Hood Plane (x=4..43, y=3..7)
    c.rect(4, 3, 43, 7, ink[0])
    c.hline(5, 42, 4, crm[5])  # bright overcast top-left highlight
    c.hline(5, 42, 5, crm[4])
    c.hline(5, 42, 6, kin[3])
    c.hline(4, 43, 7, ink[0])  # overhanging hood lip shadow
    # Dust & rust streaks on top hood + abandoned damp parcel/newspaper roll on top-right
    c.px(11, 5, cha[4])
    c.px(12, 5, kin[2])
    # Abandoned small cardboard parcel & flyer bundle left on top of mailbox bank (x=31..40, y=1..5)
    c.rect(31, 1, 39, 5, ink[0])
    c.hline(32, 38, 2, cha[7])  # box top
    c.rect(32, 3, 38, 4, cha[5])
    c.px(35, 2, yel[5])         # packing tape
    c.px(35, 3, wht[5])         # waybill label

    # Front Cabinet Body (x=4..43, y=8..26) — 6 cols x 3 rows = 18 apartment mailboxes
    c.rect(4, 8, 43, 26, ink[0])
    c.frame(5, 8, 42, 25, kin[2])

    col_xs = [6, 12, 18, 24, 30, 36]
    row_ys = [8, 14, 20]

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            # Cell outer border & beige door face (5px wide x 5px tall inside grid)
            base_col = crm[3] if (r_idx + c_idx) % 2 == 0 else kin[3]
            hi_col = crm[4] if r_idx == 0 else kin[4]
            sh_col = crm[1]
            c.rect(cx, ry, cx + 4, ry + 4, base_col)
            c.hline(cx, cx + 4, ry, hi_col)
            c.hline(cx, cx + 4, ry + 4, sh_col)
            c.vline(cx + 5, ry, ry + 5, ink[0])
            # Dark horizontal mail slot
            c.hline(cx + 1, cx + 3, ry + 1, ink[0])
            # Tiny blue/green Korean apartment unit number plate (101, 102...)
            c.px(cx + 1, ry + 3, blu[3] if r_idx < 2 else grn[2])
            c.px(cx + 3, ry + 3, stl[2])  # tiny latch

        c.hline(5, 42, ry + 5, ink[0])

    # --- Stuffed Overdue Bills, Red Quarantine Notices & Dents ---
    # Box (0,1) x=12, y=8: Pink loan flyer & white bill jutting from slot
    c.px(13, 9, pnk[4])
    c.px(14, 9, wht[5])
    c.px(14, 10, wht[4])

    # Box (0,3) x=24, y=8: Red overdue utility notice ("단수예고/독촉") sticking out
    c.px(25, 9, red[4])
    c.px(26, 9, red[3])
    c.px(26, 10, wht[5])

    # Box (0,5) x=36, y=8: Yellow flyer hanging down
    c.px(37, 9, yel[5])
    c.px(38, 10, yel[4])

    # Box (1,2) x=18, y=14: Broken/bent-open mailbox door overflowing with piled letters!
    c.rect(18, 14, 22, 18, ink[0])     # dark open cavity
    c.rect(19, 15, 21, 17, wht[5])     # crammed white envelopes
    c.px(20, 16, red[3])               # red overdue stamp
    c.px(18, 17, pnk[3])               # pink flyer spilling out
    c.rect(17, 15, 18, 19, crm[2])     # bent metal door hanging askew on left hinge

    # Box (1,4) x=30, y=14: Dented door + white/blue bill tuft
    c.px(31, 15, wht[5])
    c.px(32, 15, blu[4])
    c.px(33, 17, crm[1])               # dent crease

    # Box (2,0) x=6, y=20: Stuffed yellow & white bills
    c.px(7, 21, wht[5])
    c.px(8, 21, yel[4])
    c.px(8, 22, wht[4])

    # Box (2,3) x=24, y=20: Red quarantine tag & rust streak dripping below
    c.px(25, 21, red[3])
    c.px(27, 24, cha[3])
    c.px(27, 25, cha[2])

    # Rust stains at lower cabinet corners
    c.px(6, 24, cha[4])
    c.px(6, 25, aka[3])
    c.px(41, 24, cha[3])
    c.px(41, 25, cha[2])

    # Scattered fallen flyers on floor in front of mailboxes (y=27..30)
    c.rect(11, 28, 14, 29, wht[4])
    c.px(12, 28, red[3])
    c.rect(19, 27, 22, 29, pnk[4])
    c.px(20, 28, wht[5])
    c.rect(32, 28, 35, 29, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-apt-elvd — 48x48px (3x3, Class A)
# 고장 경고 테이프 붙은 엘리베이터 문 — Brushed-steel apartment elevator
# doors criss-crossed with yellow out-of-order tape.
# ---------------------------------------------------------------------------
def make_apt_elvd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow & grooved aluminum elevator threshold sill (y=42..46)
    c.ellipse(23.5, 44.5, 21.5, 2.2, kur[0])
    c.rect(4, 42, 43, 45, ink[0])
    c.hline(10, 37, 43, stl[4])  # grooved metal elevator sill track
    c.hline(10, 37, 44, stl[2])
    for sx in range(12, 36, 3):
        c.px(sx, 43, stl[1])

    # --- Concrete/Stone Elevator Portal Frame with 3/4 Top Lintel Plane (x=4..43, y=2..43) ---
    c.rect(4, 2, 43, 43, ink[0])
    # Visible 3/4 top wall header plane (y=3..6, x=5..42)
    c.hline(5, 42, 3, con[5])
    c.hline(5, 42, 4, con[4])
    c.hline(5, 42, 5, con[3])
    c.hline(5, 42, 6, ink[0])

    # Front header transom wall (y=7..12, x=5..42)
    c.rect(5, 7, 42, 12, pav[3])
    c.hline(5, 42, 7, con[4])

    # Digital Hall Floor Indicator Box above doors (x=17..30, y=8..11)
    c.rect(17, 8, 30, 11, ink[0])
    c.frame(17, 8, 30, 11, stl[4])
    c.rect(18, 9, 29, 10, kur[0])
    # Glowing red error display "E -" + down arrow
    c.px(20, 9, red[4])
    c.px(20, 10, red[4])
    c.px(21, 9, red[3])
    c.px(21, 10, red[3])
    c.hline(24, 25, 9, red[4])
    c.px(28, 10, red[2])

    # Left & Right Concrete Portal Jamb Pilasters with 3/4 inner depth return (y=7..42)
    # Left jamb (x=5..10)
    c.rect(5, 7, 9, 42, pav[3])
    c.vline(5, 7, 42, con[4])   # outer highlight
    c.vline(9, 12, 42, pav[2])
    c.vline(10, 12, 42, pav[1]) # 3/4 inner jamb depth return
    # Right jamb (x=37..42)
    c.rect(38, 7, 42, 42, pav[2])
    c.vline(37, 12, 42, pav[0]) # inner jamb shadow return
    c.vline(42, 7, 42, pav[3])

    # Inner recessed top soffit above steel doors (x=10..37, y=12..13)
    c.hline(10, 37, 12, ink[0])
    c.hline(11, 36, 13, pav[0])

    # --- Brushed Stainless-Steel Bi-Parting Elevator Doors (x=11..36, y=14..42) ---
    # Left door panel (x=11..22) & Right door panel (x=25..36) with eerie pried dark gap (x=23..24)!
    for y in range(14, 43):
        # Left door brushed vertical metallic sheen
        for x in range(11, 23):
            if x in (11,):
                col = stl[2]
            elif x in (13, 14):
                col = cwh[4] if y < 32 else stl[5]
            elif x in (15, 16, 17):
                col = stl[4]
            elif x in (18, 19, 20):
                col = stl[3]
            else:
                col = stl[2]
            # Subtle horizontal brushed-steel micro-grain
            if (x + y * 3) % 11 == 0 and x in (14, 15, 16):
                col = stl[5]
            c.px(x, y, col)

        # Center door seam — jammed slightly apart in lower half revealing pitch-dark shaft
        if y < 26:
            c.px(23, y, kur[1])
            c.px(24, y, ink[0])
        else:
            c.px(23, y, ink[0])
            c.px(24, y, kur[0])

        # Right door brushed vertical metallic sheen
        for x in range(25, 37):
            if x in (25, 26):
                col = stl[3]
            elif x in (27, 28, 29):
                col = stl[5] if y < 28 else stl[4]
            elif x in (30, 31, 32):
                col = stl[3]
            elif x in (33, 34):
                col = stl[2]
            else:
                col = stl[1]
            if (x + y * 5) % 13 == 0 and x in (28, 29):
                col = cwh[4]
            c.px(x, y, col)

    # Pry-bar dent marks & dried dark rust/blood smudge near pried lower gap (y=31..41)
    c.px(22, 33, stl[5])
    c.px(25, 34, stl[5])
    c.px(22, 39, aka[2])
    c.px(21, 40, aka[1])
    c.px(25, 41, aka[2])
    c.px(23, 42, aka[1])

    # Hall Call Button Panel on right concrete jamb (x=39..41, y=24..30)
    c.rect(39, 24, 41, 30, ink[0])
    c.rect(39, 25, 40, 29, stl[4])
    c.px(40, 26, cwh[4])  # UP button
    c.px(40, 28, red[3])  # jammed lit DOWN button

    # --- Criss-Crossed Yellow-and-Black Out-of-Order Hazard Tape ("출입금지") ---
    def draw_hazard_tape(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            tx = round(x0 + (x1 - x0) * (i / max(steps, 1)))
            ty = round(y0 + (y1 - y0) * (i / max(steps, 1)))
            is_yellow = (i // 2) % 2 == 0
            col_top = cha[7] if is_yellow else kur[0]
            col_bot = cha[6] if is_yellow else kur[1]
            c.px(tx, ty, col_top)
            c.px(tx, ty + 1, col_bot)

    # Diagonal tape 1 (top-left jamb to bottom-right jamb)
    draw_hazard_tape(8, 17, 39, 37)
    # Diagonal tape 2 (bottom-left jamb to top-right jamb)
    draw_hazard_tape(8, 36, 39, 17)
    # Horizontal reinforcing tape strip across lower doors
    draw_hazard_tape(9, 27, 38, 27)

    # Official White & Red "고장 / 운행중지" Paper Notice pasted over center X (x=19..28, y=21..29)
    c.rect(19, 21, 28, 29, ink[0])
    c.rect(20, 22, 27, 28, wht[5])
    c.hline(20, 27, 22, red[3])  # red header banner "운행중지"
    c.hline(20, 27, 23, red[2])
    c.hline(21, 26, 25, kur[2])  # text lines
    c.hline(21, 25, 27, kur[3])
    c.px(26, 27, red[3])         # management stamp
    # Yellow tape corners holding notice
    c.px(20, 22, yel[4])
    c.px(27, 22, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-apt-hyd — 32x48px (2x3, Class A)
# 복도 벽면 빨간 옥내 소화전·방화문 — Red Korean corridor fire-hydrant box
# next to a dented steel fire-exit door.
# ---------------------------------------------------------------------------
def make_apt_hyd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    til = R["tile"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    grn = R["green"]
    fol = R["foliage"]
    yel = R["yellow"]
    cha = R["cha"]
    gls = R["glass"]

    # Ground contact shadow & corridor concrete threshold (y=43..46)
    c.ellipse(15.5, 44.8, 14.0, 2.0, kur[0])
    c.rect(2, 43, 29, 45, ink[0])
    c.hline(14, 28, 44, con[3])  # fire-door concrete threshold sill

    # --- Corridor Wall Section & Steel Fire-Exit Door Frame (x=2..29, y=3..43) ---
    # 3/4 Top plane of corridor wall & fire-door lintel (y=3..6, x=2..29)
    c.rect(2, 3, 29, 6, ink[0])
    c.hline(3, 28, 4, con[5])
    c.hline(3, 28, 5, con[3])

    # Left corridor wall behind hydrant box (x=2..13, y=7..43)
    c.rect(2, 7, 13, 43, ink[0])
    c.rect(3, 7, 12, 32, con[4])  # upper painted plaster wall
    c.hline(3, 12, 33, pav[2])    # corridor chair-rail dado line
    c.rect(3, 34, 12, 42, pav[3]) # lower scuff-painted dado wall

    # Round Red Fire-Alarm Bell & Lamp ("소화전 발신기") on upper wall (x=6..10, y=8..13)
    c.ellipse(8.0, 10.0, 2.3, 2.3, ink[0])
    c.ellipse(8.0, 10.0, 1.5, 1.5, red[3])
    c.px(7, 9, red[5])  # glowing red indicator lens glint
    c.px(8, 12, stl[4]) # push-button bezel

    # --- Wall-Mounted Red Korean Fire-Hydrant Cabinet ("옥내소화전", x=3..12, y=14..35) ---
    # 3/4 protruding steel cabinet top plane (y=14..16)
    c.rect(3, 14, 12, 35, ink[0])
    c.hline(4, 11, 15, red[4])
    c.hline(4, 11, 16, mpl[3])
    # Red steel door front face (x=4..11, y=17..34)
    c.rect(4, 17, 11, 34, red[2])
    c.vline(4, 17, 34, red[3])   # left highlight edge
    c.vline(11, 17, 34, mpl[1])  # right shadow edge
    # White Korean stencil title bar "옥내소화전" (x=5..10, y=19..20)
    c.px(5, 19, wht[5])
    c.px(7, 19, wht[5])
    c.px(9, 19, wht[5])
    c.hline(5, 10, 21, red[1])
    # Frosted inspection window showing coiled white canvas fire-hose inside (x=5..10, y=23..29)
    c.rect(5, 23, 10, 29, ink[0])
    c.rect(6, 24, 9, 28, gls[1])
    c.hline(6, 8, 25, wht[4])    # coiled white hose loops
    c.hline(7, 9, 27, wht[3])
    c.px(9, 26, cha[6])          # brass hose nozzle glint
    # Chrome door handle & rust drip
    c.vline(10, 25, 27, stl[5])
    c.px(5, 34, cha[3])

    # Portable Red Fire Extinguisher ("소화기") standing on floor at bottom-left (x=3..7, y=34..44)
    c.rect(3, 36, 7, 44, ink[0])
    c.px(5, 34, kur[2])          # squeeze lever & gauge
    c.px(6, 35, yel[4])          # safety pin tag
    c.px(4, 35, stl[5])          # pressure gauge
    c.rect(4, 37, 6, 43, red[3])
    c.vline(4, 37, 43, red[4])
    c.hline(4, 6, 40, wht[5])    # white instruction band
    c.vline(3, 38, 42, kur[1])   # black rubber discharge hose

    # --- Dented Steel Fire-Exit Door ("방화문", x=13..29, y=6..43) ---
    # Green Glowing Korean Emergency Exit Sign ("비상구") mounted above door (x=17..25, y=4..8)
    c.rect(17, 4, 25, 8, ink[0])
    c.hline(18, 24, 4, stl[5])   # 3/4 top casing of exit light
    c.rect(18, 5, 24, 7, grn[3])
    c.rect(19, 5, 22, 7, grn[4])
    c.px(20, 6, wht[6])          # running-person exit pictogram pixel
    c.px(21, 5, wht[6])
    c.px(23, 6, grn[5])

    # Recessed steel doorframe jambs (x=13..29, y=9..43)
    c.rect(13, 9, 29, 43, ink[0])
    c.vline(14, 9, 43, stl[2])   # 3/4 left inner jamb depth
    c.vline(28, 9, 43, stl[3])   # right frame
    c.hline(14, 28, 9, stl[2])

    # Heavy grey-blue steel fire door leaf (x=15..27, y=10..43)
    for y in range(10, 44):
        for x in range(15, 28):
            base = til[4] if x <= 18 else (til[3] if x <= 24 else til[2])
            if y >= 35:
                base = til[2] if x <= 21 else til[1]
            c.px(x, y, base)

    # Hydraulic overhead door-closer mechanism at top (x=16..23, y=10..12)
    c.rect(16, 11, 20, 12, stl[4])
    c.line(20, 11, 24, 10, stl[2])

    # Stamped recessed fire-door panel groove & yellow/red "방화문 상시닫힘" sticker (y=16..23)
    c.frame(17, 15, 25, 24, til[2])
    c.hline(18, 24, 24, til[5])
    c.rect(19, 18, 23, 21, wht[5])
    c.hline(19, 23, 18, red[3])
    c.hline(20, 22, 20, yel[4])

    # Steel lever handle on left-opening side (x=16..19, y=27..29)
    c.rect(16, 26, 17, 29, stl[2])
    c.hline(16, 19, 27, stl[5])
    c.px(19, 28, til[1])

    # Dents, Diagonal Zombie/Crowbar Scrape Marks & Bottom Rust on Fire Door
    c.line(18, 30, 23, 34, stl[5])
    c.line(18, 31, 23, 35, til[1])
    c.line(21, 32, 25, 36, til[1])
    c.px(16, 41, cha[3])
    c.px(17, 42, cha[2])
    c.px(26, 42, aka[2])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-apt-bike — 48x32px (3x2, Class A)
# 복도 난간에 묶인 낡은 자전거·유모차 — Dusty chained commuter bicycle parked
# beside a folded stroller in a hallway.
# ---------------------------------------------------------------------------
def make_apt_bike() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    tea = R["teal"]
    nav = R["navy"]
    blu = R["blue"]
    brk = R["brick"]
    red = R["red"]
    wod = R["wood"]
    cha = R["cha"]
    wht = R["white"]
    yel = R["yellow"]

    # Ground contact shadows beneath railing curb, bicycle tires & folded stroller (y=27..30)
    c.ellipse(17.0, 28.5, 13.5, 2.0, kur[0])
    c.ellipse(37.5, 28.5, 7.5, 2.0, kur[0])

    # --- Back Open-Corridor Parapet Curb & Painted Iron Railing ("복도 난간", x=2..45, y=3..22) ---
    # Low concrete corridor railing curb (x=2..45, y=18..22)
    c.rect(2, 18, 45, 22, ink[0])
    c.hline(3, 44, 19, con[4])  # 3/4 top ledge of concrete curb
    c.hline(3, 44, 20, pav[3])
    c.hline(3, 44, 21, pav[2])

    # Weathered sage-green painted steel railing top bar (3/4 top + front face, y=3..6)
    c.rect(2, 3, 45, 6, ink[0])
    c.hline(3, 44, 4, mos[4])   # 3/4 top face of handrail
    c.hline(3, 44, 5, mos[2])   # front face of handrail
    # Horizontal mid-rail bar (y=12)
    c.hline(3, 44, 12, mos[2])
    c.hline(3, 44, 13, ink[0])
    # Vertical iron balusters every 4px (y=6..18)
    for bx in range(4, 45, 4):
        c.vline(bx, 6, 18, ink[0])
        c.vline(bx + 1, 6, 18, mos[3] if bx % 8 == 4 else mos[2])
    # Flaking rust spots on old corridor railing
    c.px(13, 4, cha[4])
    c.px(29, 5, cha[3])

    # --- Dusty Chained Commuter Bicycle Parked in Front of Railing (x=4..30, y=9..29) ---
    # Rear wheel (cx=9.5, cy=23.0, rx=4.8, ry=5.2)
    c.ellipse_ring(9.5, 23.0, 5.0, 5.2, 3.3, 3.5, kur[0])
    c.ellipse_ring(9.5, 23.0, 4.1, 4.3, 3.1, 3.3, stl[4])
    # Spokes & rear hub
    c.px(9, 23, stl[5])
    c.px(10, 23, cha[3])
    c.px(7, 21, stl[3])
    c.px(12, 25, stl[3])
    c.px(7, 25, stl[3])
    c.px(12, 21, stl[3])
    # Rear rusted steel mudguard & rear luggage rack (x=5..14, y=16..19)
    c.hline(6, 12, 17, stl[4])
    c.hline(5, 13, 16, ink[0])
    c.hline(6, 13, 16, stl[5])  # flat 3/4 rear carrier rack

    # Front wheel (cx=24.5, cy=23.0, rx=4.8, ry=5.2)
    c.ellipse_ring(24.5, 23.0, 5.0, 5.2, 3.3, 3.5, kur[0])
    c.ellipse_ring(24.5, 23.0, 4.1, 4.3, 3.1, 3.3, stl[4])
    c.px(24, 23, stl[5])
    c.px(22, 21, stl[3])
    c.px(27, 25, stl[3])
    c.px(22, 25, stl[3])
    c.px(27, 21, stl[3])
    # Front mudguard
    c.hline(22, 27, 17, stl[4])

    # Dusty faded-teal commuter bike frame + rusted chain-guard
    c.line(10, 23, 16, 23, cha[4])  # rusted chainstay / chain guard
    c.line(10, 22, 14, 15, tea[3])  # seatstay
    c.line(16, 23, 14, 14, tea[4])  # seat tube
    c.line(16, 23, 22, 15, tea[3])  # down tube
    c.line(14, 15, 22, 14, tea[4])  # top bar
    c.line(22, 12, 24, 23, stl[4])  # front fork
    # Crankset & pedal
    c.ellipse(16.0, 23.0, 1.8, 1.8, stl[2])
    c.px(16, 23, cha[3])
    c.px(16, 25, kur[1])            # bottom pedal

    # Brown vinyl bike saddle (x=12..16, y=12..14)
    c.rect(12, 12, 15, 13, ink[0])
    c.hline(12, 15, 12, wod[4])
    c.hline(13, 15, 13, wod[2])

    # Swept-back commuter handlebars (x=20..24, y=9..12)
    c.line(21, 10, 23, 12, stl[5])
    c.px(19, 10, kur[1])            # left rubber grip
    c.px(20, 10, kur[2])
    c.px(23, 9, kur[1])             # right rubber grip

    # Front wire commuter basket with dusty white flyer inside (x=23..29, y=11..16)
    c.rect(23, 11, 29, 16, ink[0])
    c.frame(23, 11, 29, 16, stl[3])
    c.hline(23, 29, 11, stl[5])     # 3/4 basket rim
    c.rect(25, 13, 27, 15, wht[4])  # crumpled flyer inside basket
    c.px(26, 14, red[3])

    # Coiled Blue Vinyl Cable Lock chaining bicycle frame to corridor railing! (x=15..18, y=6..15)
    for ly in (7, 9, 11, 13):
        c.px(16, ly, blu[4])
        c.px(17, ly + 1, blu[2])
    c.px(16, 6, red[3])             # lock cylinder head hooked over top rail

    # --- Folded Baby Stroller Parked/Leaning Beside Bike (x=31..44, y=8..29) ---
    # Twin foam push handles leaning up at top-left of stroller (x=31..35, y=8..11)
    c.line(32, 8, 35, 14, stl[5])
    c.line(35, 9, 38, 14, stl[4])
    c.px(31, 8, kur[1])
    c.px(32, 8, kur[2])
    c.px(34, 9, kur[1])

    # Folded dusty navy-and-burgundy fabric canopy & seat bundle (x=33..43, y=11..24)
    c.rect(34, 11, 42, 23, ink[0])
    # 3/4 top fold of stroller canopy hood (y=11..14)
    c.hline(35, 41, 12, nav[4])
    c.hline(35, 42, 13, nav[3])
    # Folded vertical fabric body & maroon pocket accent (y=14..23)
    c.rect(35, 14, 41, 22, nav[2])
    c.vline(35, 14, 22, nav[3])
    c.rect(37, 16, 40, 20, brk[3])  # faded burgundy storage pouch
    c.hline(37, 40, 16, yel[4])     # reflective safety piping strip
    # Diagonal aluminum folding X-frame struts across side
    c.line(34, 14, 42, 25, stl[5])
    c.line(41, 15, 34, 25, stl[4])

    # Twin compact double caster wheels at bottom of folded stroller (y=25..29)
    for wx in (34, 41):
        c.ellipse(wx + 0.5, 27.0, 2.0, 2.0, kur[0])
        c.px(wx, 27, stl[4])
        c.px(wx + 1, 27, stl[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-apt-noti — 32x32px (2x2, Class A)
# 아파트 승강기 옆 관리 공고·대피 안내판 — Glass-fronted apartment notice
# board pinned with quarantine evacuation orders.
# ---------------------------------------------------------------------------
def make_apt_noti() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    mos = R["moss"]
    mid = R["midori"]
    red = R["red"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    cha = R["cha"]

    # Ground contact shadow & twin steel corridor stand legs (y=25..30)
    c.ellipse(15.5, 29.0, 13.0, 1.8, kur[0])
    c.rect(5, 28, 26, 29, ink[0])
    # Sturdy floor-mounted aluminum stand posts & base feet
    for lx in (6, 24):
        c.rect(lx, 24, lx + 1, 29, ink[0])
        c.vline(lx, 24, 28, stl[4])
        c.vline(lx + 1, 24, 28, stl[2])
        c.hline(lx - 1, lx + 2, 28, stl[3])

    # --- Brushed-Aluminum Glass-Fronted Notice Board Cabinet (x=3..28, y=2..25) ---
    c.rect(3, 2, 28, 25, ink[0])
    # 3/4 Top aluminum overhang canopy plane (y=3..5, x=4..27)
    c.hline(4, 27, 3, cwh[5])
    c.hline(4, 27, 4, stl[5])
    c.hline(4, 27, 5, stl[3])

    # Green Header Signboard Bar ("관리사무소 공고", y=6..8, x=4..27)
    c.rect(4, 6, 27, 8, mid[2])
    c.hline(4, 27, 6, mid[3])
    # Crisp pixel Hangul-like header title strokes
    for tx in (8, 10, 13, 15, 18, 20, 22):
        c.px(tx, 7, wht[6])
    c.px(6, 7, yel[4])   # apartment crest emblem dot
    c.hline(4, 27, 9, stl[4])

    # Outer brushed aluminum cabinet frame (x=4..27, y=9..24)
    c.frame(4, 9, 27, 24, stl[4])
    c.vline(4, 9, 24, stl[5])
    c.vline(27, 9, 24, stl[2])
    c.hline(4, 27, 24, stl[3])

    # Dark green felt notice-board interior (x=5..26, y=10..23)
    c.rect(5, 10, 26, 23, mos[0])
    c.rect(5, 10, 14, 22, mos[1])
    c.rect(17, 10, 26, 22, mos[1])

    # --- Pinned Quarantine Evacuation Orders & Floor Notices Inside ---
    # 1) Main Emergency Quarantine Evacuation Order ("긴급 대피 명령", x=6..13, y=11..19)
    c.rect(6, 11, 13, 19, wht[5])
    c.hline(6, 13, 11, red[3])   # bold red emergency banner
    c.hline(6, 13, 12, red[4])
    c.hline(7, 12, 14, kur[2])   # official text rows
    c.hline(7, 11, 16, kur[3])
    c.hline(7, 10, 18, kur[3])
    c.rect(11, 17, 12, 18, red[3])  # square red official seal ("직인")
    c.px(9, 11, yel[5])             # pushpin

    # 2) Small yellow disinfection/water-cut slip below left (x=7..13, y=20..22)
    c.rect(7, 20, 13, 22, yel[4])
    c.hline(8, 12, 21, cha[3])

    # 3) Right pane top: Apartment Evacuation Route Floor Map ("비상대피안내도", x=18..25, y=11..16)
    c.rect(18, 11, 25, 16, cwh[5])
    c.hline(18, 25, 11, blu[3])
    c.rect(19, 13, 24, 15, gls[4])  # blueprint floor diagram
    c.px(21, 14, red[4])            # "현위치" You-Are-Here red dot
    c.hline(22, 24, 14, mid[4])     # green exit arrow

    # 4) Right pane bottom: Skewed/torn pink emergency contact sheet (x=18..24, y=18..22)
    c.rect(18, 18, 24, 22, pnk[4])
    c.hline(19, 23, 19, red[2])
    c.hline(19, 22, 21, wht[5])
    c.px(24, 22, mos[0])            # torn corner

    # --- Sliding Glass Door Mullion, Keyhole & Glass Reflections ---
    c.vline(15, 10, 23, stl[4])
    c.vline(16, 10, 23, ink[0])
    c.px(15, 17, cwh[5])            # silver showcase lock cylinder
    # Diagonal specular glass reflection streaks across panes
    c.line(6, 15, 10, 11, cwh[5])
    c.line(19, 21, 25, 15, gls[5])
    # Spiderweb crack on lower-right glass pane
    c.px(25, 21, wht[6])
    c.px(24, 20, gls[5])
    c.px(26, 20, gls[5])
    c.px(25, 22, gls[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-apt-tank — 48x48px (3x3, Class A)
# 옥상 대형 파란색 플라스틱 물탱크 — Iconic Korean rooftop ribbed blue
# polyethylene water storage tank with PVC pipes.
# ---------------------------------------------------------------------------
def make_apt_tank() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    cha = R["cha"]
    mos = R["moss"]
    kin = R["kinari"]

    # Ground contact shadow across rooftop slab (y=41..46)
    c.ellipse(23.5, 43.2, 20.5, 3.0, kur[0])
    c.ellipse(23.5, 43.5, 17.5, 2.2, ink[0])

    # --- Concrete Rooftop Pad & Rusted Steel H-Beam Skid Cradle (x=7..39, y=36..44) ---
    c.rect(7, 38, 39, 43, ink[0])
    # 3/4 top edge of concrete pad
    c.hline(8, 38, 38, con[4])
    # Front concrete pad + rusted steel I-beam cross-members
    c.rect(8, 39, 38, 42, pav[2])
    c.hline(8, 38, 39, con[3])
    for bx in (11, 22, 33):
        c.rect(bx, 38, bx + 2, 42, stl[2])
        c.px(bx, 39, cha[4])    # rust on steel I-beam flange
        c.px(bx + 1, 41, cha[3])
    # Damp green rooftop moss around wet base edge
    c.hline(32, 37, 42, mos[2])
    c.px(35, 41, mos[3])

    # --- Iconic Ribbed Blue Polyethylene Cylindrical Water Tank (x=9..37, y=6..38) ---
    cx = 23.0
    rx = 14.2

    # Tank lower rounded base rim sitting in steel cradle (y=35..38)
    c.ellipse(cx, 36.5, rx + 0.8, 3.2, nav[0])
    c.ellipse(cx, 36.2, rx, 2.5, nav[1])

    # Main cylindrical body (y=10..36, x=9..37)
    for y in range(10, 37):
        for x in range(9, 38):
            nx = (x - cx) / rx  # -1.0 (left) .. +1.0 (right)
            if abs(nx) > 1.0:
                continue
            if x == 9 or x == 37:
                col = nav[0]
            elif nx < -0.68:
                col = blu[2]    # left bounce edge
            elif nx < -0.22:
                col = blu[4]    # broad top-left overcast highlight band
            elif nx < 0.22:
                col = blu[3]    # mid-blue polyethylene body
            elif nx < 0.62:
                col = blu[2]    # right curve shade
            elif nx < 0.86:
                col = blu[1]    # deep core shadow
            else:
                col = nav[2]    # subtle right rim bounce
            c.px(x, y, col)

    # Specular vertical cool highlight sheen along left-front curve (x=15..17)
    for y in range(12, 35):
        c.px(15, y, blu[5])
        c.px(16, y, blu[4])

    # --- 4 Iconic Circumferential Molded Reinforcement Ribs (3/4 curved bands!) ---
    for rib_y in (16, 21, 26, 31):
        for x in range(9, 38):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            # Slight downward 3/4 elliptical curve (+0..+2px in front center)
            dy = int(round(1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            ry = rib_y + dy
            if x in (9, 37):
                c.px(x, ry, nav[0])
                c.px(x, ry + 1, nav[0])
            else:
                # Upper bright ridge of rib
                top_c = blu[5] if nx < 0.15 else (blu[4] if nx < 0.6 else blu[2])
                # Lower dark underside crease of rib
                bot_c = blu[1] if nx < 0.15 else (nav[1] if nx < 0.7 else nav[0])
                c.px(x, ry, top_c)
                c.px(x, ry + 1, bot_c)
        # Protruding 1px rib silhouette bumps on left & right tank profile!
        c.px(8, rib_y, nav[0])
        c.px(9, rib_y, blu[3])
        c.px(38, rib_y, nav[0])
        c.px(37, rib_y, nav[1])

    # --- 3/4 Domed Stepped Polyethylene Tank Top Plane & Manhole Lid (y=3..12) ---
    # Outer shoulder ellipse (y=7..13)
    c.ellipse(cx, 10.0, rx + 0.4, 3.8, nav[0])
    c.ellipse(cx, 10.0, rx - 0.5, 3.0, blu[3])
    c.ellipse(cx - 1.5, 9.6, rx - 3.0, 2.2, blu[4])
    # Inner stepped top ring
    c.ellipse(cx, 8.2, 9.5, 2.3, blu[2])
    c.ellipse(cx - 0.5, 8.0, 8.5, 1.8, blu[5])
    # Raised central screw-on circular inspection manhole hatch (x=19..27, y=3..7)
    c.ellipse(cx, 5.8, 4.4, 1.8, nav[0])
    c.rect(19, 4, 27, 6, nav[0])
    c.ellipse(cx, 4.5, 4.2, 1.5, nav[0])
    c.ellipse(cx, 4.5, 3.3, 1.0, blu[5])
    c.hline(20, 25, 5, blu[3])
    c.px(21, 4, cwh[5])  # specular top highlight on lid

    # Faded white stencil capacity plate on front face ("2000L", x=18..24, y=18..20)
    c.rect(18, 18, 24, 20, blu[2])
    c.px(19, 19, cwh[4])
    c.px(21, 19, cwh[4])
    c.px(23, 19, cwh[4])

    # --- Grey PVC Plumbing Inlet/Overflow Pipe on Left (x=4..10, y=9..41) ---
    # Top elbow entering upper left shoulder of tank (y=9..12)
    c.rect(5, 9, 10, 11, ink[0])
    c.hline(6, 10, 10, stl[5])
    # Vertical grey PVC standpipe running down left side (x=5..7, y=11..41)
    c.rect(5, 11, 7, 41, ink[0])
    c.vline(6, 11, 40, stl[4])
    c.vline(7, 11, 40, stl[3])
    # PVC coupling collars & red ball-valve handle (y=24..27)
    c.hline(5, 8, 18, stl[5])
    c.hline(5, 8, 32, stl[5])
    c.rect(3, 24, 5, 26, red[3])  # red PVC shutoff lever
    c.px(3, 24, red[5])

    # --- Lower Right Insulated Outlet PVC Pipe & Steel Maintenance Ladder ---
    # Thin galvanized steel ladder bolted to right-front of tank (x=28..32, y=11..41)
    c.vline(28, 11, 41, stl[2])
    c.vline(29, 11, 41, stl[5])
    c.vline(32, 11, 41, stl[4])
    for ly in range(14, 40, 4):
        c.hline(29, 32, ly, stl[5])
        c.hline(29, 32, ly + 1, nav[0])

    # Lower right outlet pipe wrapped in grey foam freeze-insulation tape (x=36..44, y=31..42)
    c.rect(36, 32, 43, 35, ink[0])
    c.hline(36, 42, 33, kin[4])
    c.hline(36, 42, 34, kin[2])
    c.rect(41, 34, 44, 42, ink[0])
    c.vline(42, 34, 41, kin[4])
    c.vline(43, 34, 41, kin[2])
    # Red circular gate-valve handwheel at tank outlet (x=38..40, y=30..32)
    c.rect(38, 30, 40, 32, red[3])
    c.px(39, 30, red[5])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-apt-ant — 32x48px (2x3, Class A)
# 옥상 낡은 공청 TV 안테나·위성접시 — Rusted rooftop steel antenna mast with
# bent aluminum elements and cables.
# ---------------------------------------------------------------------------
def make_apt_ant() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    mos = R["moss"]
    red = R["red"]

    # Ground contact shadow on rooftop (y=43..46)
    c.ellipse(15.5, 44.5, 12.5, 2.0, kur[0])
    c.rect(5, 43, 25, 45, ink[0])

    # --- Weathered Concrete Rooftop Anchor Block (x=7..23, y=37..44) ---
    c.rect(7, 37, 23, 44, ink[0])
    # 3/4 Top plane of concrete ballast block (y=38..39)
    c.hline(8, 22, 38, con[5])
    c.hline(8, 22, 39, con[4])
    # Front vertical face of concrete block (y=40..43)
    c.rect(8, 40, 22, 43, pav[2])
    c.hline(8, 22, 40, con[3])
    c.px(9, 42, mos[2])          # rooftop moss corner
    c.px(10, 43, mos[1])
    c.px(21, 42, cha[3])         # rust drip from anchor bolt

    # Diagonal rusted steel tripod brace struts (y=31..39)
    c.line(14, 31, 9, 38, ink[0])
    c.line(14, 32, 10, 38, stl[3])
    c.line(16, 31, 21, 38, ink[0])
    c.line(16, 32, 20, 38, cha[4])  # rusted right strut

    # --- Central Vertical Galvanized/Rusted Steel Mast (x=14..16, y=3..39) ---
    for y in range(3, 40):
        c.px(14, y, ink[0])
        c.px(15, y, stl[5] if y % 7 not in (3, 4) else cha[5])
        c.px(16, y, stl[2] if y % 5 != 0 else cha[3])
        c.px(17, y, ink[0] if y >= 20 else None)
    # Mast top cap
    c.hline(14, 16, 2, ink[0])
    c.px(15, 3, cwh[5])

    # Weatherproof grey RF amplifier / splitter box on lower mast (x=11..15, y=30..35)
    c.rect(11, 30, 15, 35, ink[0])
    c.rect(12, 31, 14, 34, con[4])
    c.px(12, 31, cwh[4])
    c.px(13, 33, cha[3])

    # --- Rusted Offset Satellite Dish on Mid-Right Mast (x=16..28, y=20..32) ---
    # Mounting bracket behind dish
    c.hline(16, 19, 26, stl[2])
    # 3/4 Concave elliptical dish bowl (cx=22.5, cy=25.5, rx=5.2, ry=6.0)
    c.ellipse(22.5, 25.5, 5.4, 6.2, ink[0])
    c.ellipse(22.5, 25.5, 4.5, 5.3, con[3])
    c.ellipse(23.0, 25.8, 3.6, 4.3, con[5])   # inner concave bowl catchlight
    c.ellipse(21.5, 24.8, 2.2, 2.8, cwh[4])
    # Rust streaks & faded red telecom dot on dish face
    c.px(22, 23, red[3])
    c.px(23, 28, cha[4])
    c.px(23, 29, cha[3])
    c.px(20, 27, aka[3])
    # Protruding LNB feedhorn arm extending forward-left from lower rim (x=18..23, y=26..29)
    c.line(23, 30, 18, 26, stl[3])
    c.rect(17, 25, 19, 27, kur[2])
    c.px(18, 25, cwh[5])         # LNB cap

    # --- Upper Multi-Element Yagi-Uda VHF/UHF Rooftop Aerial Array (y=4..20) ---
    # Upper UHF small Yagi boom (tilted in 3/4 perspective: (7,7) -> (24,11))
    c.line(7, 7, 24, 11, stl[3])
    c.line(7, 8, 24, 12, ink[0])
    # Cross dipole aluminum elements across upper boom
    for bx, by, half_len in ((9, 7, 3), (12, 8, 4), (15, 9, 4), (19, 10, 5), (23, 11, 5)):
        c.line(bx - half_len, by + 2, bx + half_len, by - 2, stl[5])
        c.px(bx - half_len, by + 2, cwh[5])

    # Lower larger VHF master Yagi boom ((4,15) -> (27,19)) with one bent broken element!
    c.line(4, 15, 27, 19, cha[4])
    c.line(4, 16, 27, 20, ink[0])
    # Intact aluminum cross-elements
    for bx, by, half_len in ((6, 15, 4), (11, 16, 5), (20, 18, 6), (25, 19, 6)):
        c.line(bx - half_len, by + 3, bx + half_len, by - 3, stl[4])
        c.px(bx + half_len, by - 3, cwh[5])
    # Visibly BENT / storm-damaged drooping element near center (x=15, y=17)
    c.line(15, 17, 20, 14, stl[5])
    c.line(15, 17, 10, 19, stl[4])
    c.line(10, 19, 8, 24, cha[5])  # kinked downward bend!
    c.px(8, 24, stl[5])

    # Loose black coaxial cables spiralling down mast & looping onto rooftop (y=12..43)
    c.px(13, 13, kur[1])
    c.px(14, 19, kur[0])
    c.px(16, 23, kur[1])
    c.line(18, 27, 14, 32, kur[1])  # coax from dish LNB to splitter box
    # Slack dangling cable loop hanging off lower junction box
    c.line(12, 35, 9, 39, kur[1])
    c.line(9, 39, 6, 43, kur[0])
    c.px(5, 43, kur[1])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-apt-gate — 48x32px (3x2, Class A)
# 아파트 주차장 부러진 자동 차단기 — Yellow-and-black striped apartment
# parking boom gate bent sharply upward.
# ---------------------------------------------------------------------------
def make_apt_gate() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]

    # Ground contact shadow under pedestal island + shattered boom debris on right (y=27..30)
    c.ellipse(11.0, 28.5, 9.0, 2.0, kur[0])
    c.ellipse(31.5, 28.5, 9.5, 1.5, kur[0])

    # --- Raised Concrete Parking Island Curb with Hazard Stripes (x=2..19, y=24..29) ---
    c.rect(2, 24, 19, 29, ink[0])
    c.hline(3, 18, 25, con[5])   # 3/4 top curb slab
    c.hline(3, 18, 26, con[4])
    # Yellow & black painted concrete curb front face (y=27..28)
    for x in range(3, 19):
        is_yel = ((x // 2) % 2) == 0
        c.px(x, 27, cha[7] if is_yel else kur[1])
        c.px(x, 28, cha[5] if is_yel else kur[0])

    # --- Automatic Parking Barrier Housing Pedestal ("주차차단기", x=5..16, y=8..25) ---
    c.rect(5, 8, 16, 25, ink[0])
    # 3/4 Top metal cap of barrier pillar (y=9..11, industrial ochre-orange)
    c.hline(6, 15, 9, cha[7])
    c.hline(6, 15, 10, cha[6])
    c.hline(6, 15, 11, org[2])

    # Left/Front face (x=6..12, y=12..24) + 3/4 Right face (x=13..15, y=12..24)
    for y in range(12, 25):
        for x in range(6, 13):
            c.px(x, y, cha[6] if x <= 8 else cha[5])
        for x in range(13, 16):
            c.px(x, y, cha[4] if x == 13 else org[1])
    # Dark LED ticket/plate status window on front face (x=7..11, y=13..16)
    c.rect(7, 13, 11, 16, kur[0])
    c.px(8, 14, red[4])          # flickering red fault LED
    c.px(10, 14, gls[4])
    # Lower maintenance service door panel seam & keyhole (x=7..11, y=18..23)
    c.frame(7, 18, 11, 23, org[2])
    c.px(10, 20, stl[5])
    # Base mounting flange & rust/impact scrape
    c.hline(6, 15, 24, stl[3])
    c.px(12, 22, kur[2])
    c.px(13, 23, kur[1])

    # Circular Mechanical Boom Clamp Hub on right face (x=13..18, y=15..19)
    c.ellipse(15.5, 17.0, 2.5, 2.5, ink[0])
    c.ellipse(15.5, 17.0, 1.6, 1.6, stl[4])
    c.px(15, 16, cwh[5])

    # --- Yellow-and-Black Striped Boom Gate Arm — BENT SHARPLY UPWARD! ---
    # Segment A: Horizontal stub from hub to violent crash kink (x=17..28, y=16..18)
    c.rect(17, 15, 28, 19, ink[0])
    for x in range(17, 29):
        band = ((x - 17) // 3) % 2 == 0
        top_c = yel[5] if band else kur[1]
        bot_c = cha[6] if band else kur[0]
        c.px(x, 16, top_c)
        c.px(x, 17, bot_c)
        c.px(x, 18, red[3] if x in (21, 22, 26, 27) else stl[3])  # underside LED/rubber trim

    # Violent metal buckle / crease joint at x=27..30, y=15..18 (exposed aluminum tear)
    c.px(28, 15, cwh[5])
    c.px(29, 16, stl[5])
    c.px(28, 18, stl[2])

    # Segment B: Boom arm bent sharply upward at ~45° from (28, 16) up to (44, 2)!
    steps = 17
    for i in range(steps + 1):
        bx = 28 + i
        by = 16 - int(round(i * 13.0 / steps))
        band = (i // 3) % 2 == 0
        hi_c = yel[5] if band else kur[2]
        lo_c = cha[6] if band else kur[0]
        # Dark non-black outline border around angled bar
        c.px(bx, by - 2, ink[0])
        c.px(bx - 1, by - 1, ink[0])
        c.px(bx + 1, by + 1, ink[0])
        c.px(bx, by + 2, ink[0])
        # Striped aluminum bar core (2px thick) + red reflector tip at end
        if i >= steps - 1:
            c.px(bx, by - 1, red[4])
            c.px(bx, by, red[3])
        else:
            c.px(bx, by - 1, hi_c)
            c.px(bx, by, lo_c)
            if i in (5, 11):
                c.px(bx, by + 1, red[3])  # red reflector sticker along boom

    # Torn Dangling Power/LED Strip Wire & Bent Rubber Cushion Strip hanging from kink (x=28..33, y=19..25)
    c.line(28, 19, 30, 24, kur[1])
    c.px(30, 25, red[3])         # sparking/dead red LED end
    c.line(32, 14, 34, 19, stl[3])

    # Shattered Red/Yellow Reflector Shards & Broken End-Cap on Asphalt Below (x=26..37, y=27..29)
    c.rect(28, 28, 31, 29, cha[6])
    c.px(27, 28, kur[1])
    c.px(33, 28, red[4])
    c.px(34, 29, red[2])
    c.px(36, 28, wht[5])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-apt-mat — 32x32px (2x2, Class C, decal)
# 현관 앞 낡은 고무 발판·택배 상자(바닥) — Walkable faded brown apartment
# doormat with an unopened damp cardboard parcel.
# ---------------------------------------------------------------------------
def make_apt_mat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    sol = R["soil"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]

    # Class C walkable decal: flat floor-hugging silhouette (no detached drop shadow)
    # --- Half-tucked Wet Yellow City-Gas / Quarantine Flyer under Lower-Left Corner (x=3..11, y=22..28) ---
    c.rect(3, 22, 10, 28, ink[0])
    c.rect(4, 23, 9, 27, yel[4])
    c.hline(5, 8, 24, red[3])
    c.hline(5, 8, 26, cha[3])

    # --- Faded Brown Ribbed Rubber & Coir Apartment Doormat ("현관 고무발판", x=3..27, y=8..26) ---
    c.rect(3, 8, 27, 26, dwd[0])
    # Molded dark rubber outer bevel border with notched corners
    c.px(3, 8, None)
    c.px(27, 8, None)
    c.px(3, 26, None)
    c.px(27, 26, None)
    c.frame(4, 9, 26, 25, kur[1])
    c.hline(4, 26, 9, kur[2])    # subtle top-left floor rim light

    # Inner faded brown coir/rubber scraper surface (x=5..25, y=10..24)
    for y in range(10, 25):
        for x in range(5, 26):
            # Horizontal scraper ribs alternating with recessed grooves
            if y % 2 == 0:
                col = wod[3] if (x + y) % 5 != 0 else wod[4]
            else:
                col = dwd[2]
            # Worn dusty shoe-traffic scuff zone in center of doormat
            if 10 <= x <= 18 and 14 <= y <= 21:
                col = sol[3] if y % 2 == 0 else wod[2]
            # Damp dark leak/stain patch on right half under wet parcel
            if x >= 16 and y <= 18:
                col = dwd[1] if y % 2 == 1 else dwd[2]
            c.px(x, y, col)

    # Molded rubber drainage holes / waffle nibs along left & right edges of mat
    for ry in range(11, 24, 3):
        c.px(5, ry, dwd[0])
        c.px(25, ry, dwd[0])

    # Frayed / slightly scuffed bottom-right rubber edge + mud footprint dots
    c.px(12, 18, sol[4])
    c.px(13, 19, sol[4])
    c.px(15, 16, sol[4])

    # --- Low Unopened Damp Corrugated Cardboard Parcel on Upper-Right Corner (x=17..29, y=5..17) ---
    # Kept compact & low-profile (5px front height) so the 2x2 tile reads as a walkable doorstep decal
    c.rect(17, 5, 29, 17, dwd[0])
    # 3/4 Top plane of cardboard parcel box (x=18..28, y=6..12)
    for y in range(6, 13):
        for x in range(18, 29):
            # Damp darkened water-soaked right/bottom corner vs dry cardboard top-left
            if x + y >= 38:
                col = cha[4]
            elif y == 6 or x == 18:
                col = cha[7]
            else:
                col = cha[6]
            c.px(x, y, col)

    # Tan packing tape seam running across center of box top (x=18..28, y=9)
    c.hline(18, 28, 9, yel[4])
    c.vline(23, 10, 15, yel[3])  # tape flap folding down front face

    # Korean Courier Waybill Sticker ("택배 운송장", x=19..23, y=6..8) + Red Fragile Sticker
    c.rect(19, 6, 22, 8, wht[5])
    c.px(20, 7, blu[3])          # courier logo header
    c.px(21, 7, kur[2])          # barcode pixels
    c.px(26, 7, red[3])          # red "취급주의" fragile sticker

    # Low front vertical face of cardboard parcel (x=18..28, y=13..16) — damp bottom edge!
    c.hline(18, 28, 12, cha[5])
    for x in range(18, 29):
        c.px(x, 13, cha[4] if x < 24 else cha[3])
        c.px(x, 14, cha[4] if x < 23 else cha[2])
        # Water-wicked sodden dark cardboard base
        c.px(x, 15, cha[2] if x < 22 else cha[1])
        c.px(x, 16, dwd[2] if x < 22 else dwd[1])
    # Small white side barcode sticker on parcel front
    c.px(20, 14, wht[4])
    c.px(21, 14, wht[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-apt-grd", 3, 2, "Class A", make_apt_grd),
    ("oz-w01-apt-mail", 3, 2, "Class A", make_apt_mail),
    ("oz-w01-apt-elvd", 3, 3, "Class A", make_apt_elvd),
    ("oz-w01-apt-hyd", 2, 3, "Class A", make_apt_hyd),
    ("oz-w01-apt-bike", 3, 2, "Class A", make_apt_bike),
    ("oz-w01-apt-noti", 2, 2, "Class A", make_apt_noti),
    ("oz-w01-apt-tank", 3, 3, "Class A", make_apt_tank),
    ("oz-w01-apt-ant", 2, 3, "Class A", make_apt_ant),
    ("oz-w01-apt-gate", 3, 2, "Class A", make_apt_gate),
    ("oz-w01-apt-mat", 2, 2, "Class C (decal)", make_apt_mat),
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
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b08 Old Korean Apartment Props (4x QA + 1x | occult-zombie.json)",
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

        short_id = item_id.replace("oz-w01-", "")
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
