#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku-Edo batch se01_b03.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b03
Title: 전국시대 본진 군막·노보리 깃발·공성 방벽 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "sengoku-edo.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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


# ---------------------------------------------------------------------------
# 1. se-w01-war-maku (4x3 = 64x48, Class A)
# 가문 문장 진막(진마쿠)·장수 야전 의자
# Stretched indigo-and-white clan camp curtain framing a folding samurai camp stool.
# ---------------------------------------------------------------------------
def make_war_maku() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows for U-Shaped Jinmaku Curtain & Camp Stool ---
    c.rect(10, 30, 53, 32, asp[0])
    for wx in range(5, 11):
        wy = 38 - (wx - 5)
        c.hline(wx - 1, wx + 2, wy, asp[0])
    for wx in range(53, 59):
        wy = 32 + (wx - 52)
        c.hline(wx - 2, wx + 1, wy, asp[0])
    c.rect(22, 43, 41, 46, asp[0])
    c.hline(24, 39, 47, asp[1])
    c.rect(13, 42, 21, 44, asp[0])

    # Helper to compute horizontal 5-band Jinmaku cloth pixel (Indigo / White stripes)
    def cloth_band_color(rel_y: int, h_span: int, fold_shade: int) -> tuple[int, int, int, int]:
        # 5 classic sewn horizontal strips (no): Indigo - White - White(crest zone) - White - Indigo
        # Or classic 5-stripe alternating Indigo / White / Indigo / White / Indigo
        b = (rel_y * 5) // max(1, h_span)
        is_seam = (rel_y in (h_span // 5, (2 * h_span) // 5, (3 * h_span) // 5, (4 * h_span) // 5))
        if b in (0, 2, 4):
            if is_seam:
                return nav[0]
            idx = max(0, min(4, 2 + fold_shade))
            return nav[idx]
        else:
            if is_seam:
                return crm[2]
            idx = max(2, min(6, 5 + fold_shade))
            return whi[idx] if idx >= 5 else crm[idx]

    # --- 2) Rear Stretched Jinmaku Curtain Span (3 Bays: x=11..25, 25..38, 38..52) ---
    rear_posts = [11, 25, 38, 52]
    for bay in range(3):
        xa, xb = rear_posts[bay], rear_posts[bay + 1]
        mid_x = (xa + xb) / 2.0
        for x in range(xa + 1, xb):
            # Subtle catenary cloth sag between posts
            dist = abs(x - mid_x) / max(1.0, (xb - xa) / 2.0)
            sag = 1 if dist < 0.55 else 0
            yt = 6 + sag
            yb = 28 + sag
            # Top braided hemp cord + white cloth loops (chichi)
            c.px(x, yt - 1, yel[3] if x % 2 == 0 else cha[5])
            if (x - xa) % 3 == 1:
                c.px(x, yt - 1, whi[6])
                c.px(x, yt, crm[4])

            # Vertical cloth drape fold shading (top-left light)
            fold = 1 if (x - xa) in (2, 3, 7, 8) else (-1 if (x - xa) in (5, 11, 12) else 0)
            c.px(x, yt, nav[0])
            for y in range(yt + 1, yb):
                col = cloth_band_color(y - (yt + 1), yb - yt - 1, fold)
                if y == yt + 1 and fold >= 0:
                    col = nav[3]
                c.px(x, y, col)
            c.px(x, yb, nav[0])  # weighted bottom hem

    # Three Bold Clan Kamon Medallions across the 3 Rear Curtain Bays!
    # Center Bay (cx=31.5, cy=17.5): Large White Circle with Indigo-and-Gold Takeda-Bishi 4-Diamond Crest
    for bay_cx, is_center in [(18, False), (31, True), (45, False)]:
        cy_m = 18
        c.ellipse(bay_cx + 0.5, cy_m, 4.4, 4.4, nav[0])
        c.ellipse(bay_cx + 0.5, cy_m, 3.6, 3.6, whi[6])
        c.ellipse(bay_cx + 0.5, cy_m, 2.7, 2.7, nav[1])
        c.ellipse(bay_cx + 0.5, cy_m, 2.0, 2.0, whi[5])
        if is_center:
            # 4-Diamond Takeda Wari-Bishi crest in deep indigo & gold center
            for dx, dy in [(0, -1), (1, -1), (-1, 0), (2, 0), (0, 1), (1, 1)]:
                c.px(bay_cx + dx, cy_m + dy, nav[1])
            c.px(bay_cx, cy_m, org[4])
            c.px(bay_cx + 1, cy_m, cha[7])
        else:
            # Flanking circular Maru-ni-Jumonji / Crossed-Crest mon
            c.hline(bay_cx - 1, bay_cx + 2, cy_m, nav[1])
            c.vline(bay_cx, cy_m - 1, cy_m + 1, nav[1])
            c.vline(bay_cx + 1, cy_m - 1, cy_m + 1, nav[1])

    # --- 3) Left & Right 3/4 Angled Jinmaku Side Wings (x=5..11 and x=52..58) ---
    # Left wing (lit outer-left angle, x=6..10)
    for x in range(6, 11):
        off = 11 - x  # 1..5 advancing forward-down
        yt = 6 + off
        yb = 28 + off
        c.px(x, yt - 1, yel[4])
        c.px(x, yt, nav[0])
        for y in range(yt + 1, yb):
            c.px(x, y, cloth_band_color(y - (yt + 1), yb - yt - 1, 0 if x % 2 == 0 else 1))
        c.px(x, yb, nav[0])

    # Right wing (inner shaded 3/4 face, x=53..57)
    for x in range(53, 58):
        off = x - 52  # 1..5 advancing forward-down
        yt = 6 + off
        yb = 28 + off
        c.px(x, yt - 1, yel[2])
        c.px(x, yt, nav[0])
        for y in range(yt + 1, yb):
            c.px(x, y, cloth_band_color(y - (yt + 1), yb - yt - 1, -1 if x % 2 == 1 else 0))
        c.px(x, yb, nav[0])

    # --- 4) Tensioned Hemp Guy Ropes & Driven Wooden Ground Pegs (x=1..4 & x=59..62) ---
    c.line(5, 13, 2, 37, yel[3])
    c.line(5, 14, 2, 38, cha[5])
    c.rect(1, 36, 3, 39, dwd[0])
    c.vline(2, 36, 38, cha[6])  # left wooden peg
    c.line(58, 13, 61, 37, yel[2])
    c.line(58, 14, 61, 38, cha[4])
    c.rect(60, 36, 62, 39, dwd[0])
    c.vline(61, 36, 38, cha[5])  # right wooden peg

    # --- 5) Six Black-Lacquered Makugushi Curtain Stakes with Golden Finials ---
    stake_specs = [
        (5, 10, 38, True),
        (11, 4, 31, True),
        (25, 4, 31, True),
        (38, 4, 31, False),
        (52, 4, 31, False),
        (58, 10, 38, False),
    ]
    for sx, sy0, sy1, lit_s in stake_specs:
        # Gilded brass spear/onion finial
        c.px(sx, sy0 - 1, org[5] if lit_s else org[4])
        c.hline(sx - 1, sx, sy0, cha[7] if lit_s else cha[5])
        # Lacquered cylindrical pole + iron foot ferrule
        c.vline(sx - 1, sy0 + 1, sy1, kur[0])
        c.vline(sx, sy0 + 1, sy1, kur[3] if lit_s else kur[2])
        c.px(sx, sy0 + 4, yel[4])  # top rope knot around pole
        c.px(sx, sy1 - 1, stl[4])

    # --- 6) Low Lacquered Field Stand & General's Crimson Gunbai War Fan (x=13..21, y=34..43) ---
    c.rect(13, 35, 21, 42, dwd[0])
    c.rect(14, 36, 20, 38, kur[2])       # 3/4 top lacquer tray
    c.hline(14, 19, 36, kur[4])
    c.hline(14, 20, 38, cha[6])          # gold trim lip
    c.rect(14, 39, 20, 41, dwd[2])       # front stand apron
    # Crimson-and-gold gourd-shaped Gunbai war fan resting on tray
    c.ellipse(17.0, 36.5, 2.6, 1.8, red[3])
    c.px(16, 36, red[4])
    c.px(17, 36, org[5])                 # golden sun disc on gunbai
    c.line(18, 37, 20, 39, cha[6])       # handle + tassel
    c.px(20, 40, red[4])

    # --- 7) General's Folding Samurai Camp Stool (Shogi 床几, x=23..40, y=26..45) ---
    # Rear X-frame crossed legs (drawn behind front legs for 3/4 depth)
    c.line(25, 31, 37, 42, kur[0])
    c.line(26, 31, 38, 42, dwd[2])
    c.line(38, 31, 26, 42, kur[0])
    c.line(37, 31, 25, 42, dwd[1])
    # Rear horizontal floor runner bar
    c.rect(25, 41, 38, 42, dwd[0])
    c.hline(26, 37, 41, wod[3])

    # Front horizontal floor runner bar (y=43..45)
    c.rect(23, 43, 40, 45, dwd[0])
    c.hline(24, 39, 44, kur[2])
    c.px(24, 44, cha[6])
    c.px(39, 44, cha[5])

    # Front X-frame crossed black-lacquer legs (y=33..43)
    c.line(24, 33, 38, 43, kur[0])
    c.line(25, 33, 39, 43, kur[3])
    c.line(39, 33, 25, 43, kur[0])
    c.line(38, 33, 24, 43, kur[2])
    # Golden brass pivot pin at X intersection
    c.rect(31, 37, 32, 38, org[5])
    c.px(31, 37, cha[7])

    # Upper 3/4 Seat Rails & Prestige Tiger-Pelt / Crimson Brocade Sling Seat (x=23..40, y=26..34)
    c.rect(23, 26, 40, 34, dwd[0])
    # Left & Right angled lacquered seat rails (3/4 perspective!)
    c.rect(24, 27, 25, 33, kur[3])
    c.px(24, 33, cha[7])                 # front-left gold rail end-cap
    c.px(24, 27, cha[6])                 # rear-left gold rail end-cap
    c.rect(38, 27, 39, 33, kur[2])
    c.px(39, 33, org[4])                 # front-right gold rail end-cap
    c.px(39, 27, cha[5])

    # Taut 3/4 curved sling seat top plane (x=26..37, y=27..33): crimson silk border + golden tiger-fur pelt!
    c.rect(26, 27, 37, 33, red[2])
    c.hline(26, 37, 27, red[4])
    c.hline(26, 37, 33, mapl[2])
    c.rect(27, 28, 36, 32, cha[6])
    c.hline(27, 35, 28, cha[7])
    c.hline(28, 35, 31, org[4])
    # Crisp tiger-pelt dark stripes across the golden fur seat
    for tx, ty in [(28, 29), (29, 30), (31, 28), (32, 29), (32, 31), (34, 29), (35, 30)]:
        c.px(tx, ty, dwd[1])
    for tx, ty in [(29, 28), (30, 30), (33, 30)]:
        c.px(tx, ty, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-war-nobo (3x4 = 48x64, Class A)
# 전국시대 세로 깃발 노보리 3기 묶음
# Trio of tall vertical crimson and gold clan nobori war banners planted in stone sockets.
# ---------------------------------------------------------------------------
def make_war_nobo() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows beneath Staggered Trio of Stone Banner Sockets ---
    c.rect(2, 57, 16, 59, asp[0])
    c.rect(32, 58, 46, 60, asp[0])
    c.rect(15, 60, 33, 62, asp[0])
    c.hline(17, 31, 63, asp[1])

    # Helper to draw a heavy carved granite Hata-ishi stone banner socket in 3/4 perspective
    def draw_stone_socket(x0: int, x1: int, y_top: int, y_bot: int, pole_x: int) -> None:
        mid_y = y_top + 4
        c.rect(x0, y_top, x1, y_bot, stn[0])
        c.px(x0, y_top, None)
        c.px(x1, y_top, None)
        # 3/4 Top carved stone plane (y_top+1 .. mid_y)
        c.rect(x0 + 1, y_top + 1, x1 - 1, mid_y, stn[4])
        c.hline(x0 + 2, x1 - 2, y_top + 1, stn[6])
        c.vline(x0 + 1, y_top + 1, mid_y, stn[5])
        c.vline(x1 - 1, y_top + 1, mid_y, stn[2])
        c.hline(x0 + 1, x1 - 1, mid_y, stn[5])  # crisp front stone bevel
        # Front vertical chiseled granite face (mid_y+1 .. y_bot-1)
        c.hline(x0 + 1, x1 - 1, mid_y + 1, stn[1])
        c.rect(x0 + 1, mid_y + 2, x1 - 1, y_bot - 1, stn[2])
        c.vline(x0 + 1, mid_y + 2, y_bot - 1, stn[3])
        c.vline(x1 - 1, mid_y + 2, y_bot - 1, flg[1])
        # Iron reinforcement band & hemp lashing collar around pole socket
        c.hline(x0 + 1, x1 - 1, y_bot - 2, flg[2])
        c.rect(pole_x - 2, y_top + 1, pole_x + 2, y_top + 3, dwd[1])
        c.hline(pole_x - 1, pole_x + 1, y_top + 2, yel[4])  # wooden wedge & rope collar

    # Draw rear-left & rear-right stone sockets first, then horizontal timber tie-beam
    draw_stone_socket(2, 15, 49, 58, 4)
    draw_stone_socket(33, 46, 50, 59, 35)
    # Heavy cedar stabilizing cross-beam linking the three sockets in 3/4 camp assembly
    c.rect(6, 53, 41, 56, dwd[0])
    c.hline(7, 40, 54, wod[4])
    c.hline(7, 40, 55, wod[2])

    # Helper to draw tall bamboo/lacquered nobori pole + top horizontal maneki arm + cloth loops
    def draw_nobori_frame(px0: int, arm_x1: int, y_tip: int, y_arm: int, y_cloth_bot: int, y_pole_bot: int) -> None:
        # Brass spearhead / golden finial at top of vertical pole
        c.px(px0, y_tip, whi[6])
        c.px(px0, y_tip + 1, org[5])
        c.hline(px0 - 1, px0 + 1, y_tip + 2, cha[7])
        c.px(px0, y_tip + 3, red[3])  # red neck tuft
        # Tall vertical seasoned bamboo/lacquered pole
        for py in range(y_tip + 4, y_pole_bot + 1):
            c.px(px0 - 1, py, dwd[0])
            is_node = (py - y_tip) % 7 == 0
            c.px(px0, py, cha[6] if is_node else ced[4])
        # Horizontal top crossbar (maneki-egi)
        c.hline(px0, arm_x1, y_arm - 1, dwd[0])
        c.hline(px0, arm_x1, y_arm, ced[5])
        c.px(arm_x1 + 1, y_arm, cha[6])  # brass arm tip
        # Cloth chichi tie loops along top arm & vertical pole
        for lx in range(px0 + 2, arm_x1, 3):
            c.px(lx, y_arm, whi[6])
            c.px(lx, y_arm + 1, crm[4])
        for ly in range(y_arm + 3, y_cloth_bot, 5):
            c.px(px0 + 1, ly, whi[6])

    # --- 2) Left Nobori Banner (x=3..15, y=6..51) ---
    draw_nobori_frame(4, 14, 6, 9, 46, 51)
    for y in range(11, 47):
        flutter = 1 if ((y // 5) % 2 == 1) else 0
        rx1 = 14 + flutter
        for x in range(6, rx1 + 1):
            # Wind ripple shading
            shade = 1 if (x - 6) in (1, 2, 6) else (-1 if (x - 6) in (4, 8) else 0)
            if x == 6 or x == rx1 or y in (11, 46):
                c.px(x, y, mapl[0])
            elif 28 <= (y + (x - 6) // 2) <= 30 or 33 <= (y + (x - 6) // 2) <= 35:
                # Bold diagonal golden battle stripes!
                c.px(x, y, cha[7] if shade >= 0 else org[4])
            elif y >= 43:
                c.px(x, y, nav[1] if shade < 0 else nav[2])
            else:
                c.px(x, y, red[max(1, min(4, 2 + shade))])
    # Golden Sun-Ring Mon Crest on upper Left Banner (cx=10, cy=18)
    c.ellipse(10.0, 18.0, 2.8, 2.8, cha[7])
    c.ellipse(10.0, 18.0, 1.8, 1.8, red[2])
    c.rect(10, 18, 10, 18, yel[5])

    # --- 3) Right Nobori Banner (x=34..46, y=7..52) ---
    draw_nobori_frame(35, 45, 7, 10, 47, 52)
    for y in range(12, 48):
        flutter = 1 if (((y + 3) // 5) % 2 == 1) else 0
        rx1 = 45 + flutter
        for x in range(37, rx1 + 1):
            shade = 1 if (x - 37) in (1, 5) else (-1 if (x - 37) in (3, 7) else 0)
            if x == 37 or x == rx1 or y in (12, 47):
                c.px(x, y, dwd[0])
            elif y <= 24:
                # Upper golden-brocade field
                c.px(x, y, cha[7] if shade > 0 else (cha[6] if shade == 0 else org[4]))
            elif y in (25, 38, 41):
                c.px(x, y, whi[6] if shade >= 0 else crm[4])
            else:
                # Lower deep crimson-vermilion field
                c.px(x, y, brk[4] if shade > 0 else (red[2] if shade == 0 else mapl[1]))
    # Bold Crimson Circular Crest on Right Banner's golden upper half (cx=41, cy=18)
    c.ellipse(41.0, 18.0, 2.8, 2.8, red[1])
    c.ellipse(41.0, 18.0, 1.9, 1.9, cha[7])
    c.px(41, 17, red[2])
    c.px(40, 18, red[2])
    c.px(42, 19, red[2])

    # --- 4) Center Flagship Stone Socket & Tallest Daimyo Nobori (x=16..33, y=1..61) ---
    draw_stone_socket(16, 32, 51, 61, 18)
    draw_nobori_frame(18, 30, 1, 5, 49, 53)
    for y in range(7, 50):
        flutter = 1 if (((y + 1) // 6) % 2 == 1) else 0
        rx1 = 30 + flutter
        for x in range(20, rx1 + 1):
            shade = 1 if (x - 20) in (1, 2, 7) else (-1 if (x - 20) in (4, 5, 9) else 0)
            if x == 20 or x == rx1 or y in (7, 49):
                c.px(x, y, mapl[0])
            elif x in (21, rx1 - 1) or y in (8, 48):
                # Rich gold brocade border around flagship banner
                c.px(x, y, cha[7] if shade >= 0 else org[4])
            else:
                c.px(x, y, red[3] if shade > 0 else (red[2] if shade == 0 else mapl[2]))

    # Upper Flagship Golden Four-Diamond Takeda-Bishi Clan Crest (cx=25.5, cy=14.5)
    c.ellipse(25.5, 14.5, 3.5, 3.5, cha[7])
    c.ellipse(25.5, 14.5, 2.6, 2.6, red[1])
    for dx, dy, dc in [
        (25, 13, yel[5]), (26, 13, cha[7]),
        (24, 14, yel[5]), (25, 14, org[5]), (26, 14, org[5]), (27, 14, cha[6]),
        (24, 15, cha[7]), (25, 15, org[5]), (26, 15, org[4]), (27, 15, org[4]),
        (25, 16, cha[7]), (26, 16, org[4]),
    ]:
        c.px(dx, dy, dc)

    # Vertical Deep-Indigo Battle Motto Cartouche ("風林火山" calligraphic gold strokes, x=23..28, y=21..44)
    c.rect(23, 21, 28, 44, cha[6])
    c.rect(24, 22, 27, 43, nav[0])
    # 4 crisp golden kanji-like character glyph clusters stacked vertically
    kanji_rows = [
        [(25, 24), (26, 24), (24, 25), (26, 25), (25, 26), (27, 26)],
        [(24, 29), (26, 29), (25, 30), (26, 30), (24, 31), (27, 31)],
        [(25, 34), (25, 35), (26, 35), (24, 36), (27, 36)],
        [(25, 39), (24, 40), (25, 40), (26, 40), (24, 41), (27, 41)],
    ]
    for glyph in kanji_rows:
        for gx, gy in glyph:
            c.px(gx, gy, yel[5] if gx <= 25 else cha[7])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-war-shld (4x2 = 64x32, Class A)
# 화살 막는 나무 타테(대형 이동 방패) 3열
# Row of angled iron-banded heavy wooden battlefield arrow shields propped by struts.
# ---------------------------------------------------------------------------
def make_war_shld() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mapl = R["maple"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    asp = R["asphalt"]

    shields = [(3, 20), (23, 40), (43, 60)]

    # --- 1) Ground Shadows & Rear Diagonal Wooden Prop Struts + Ballast Stones (3/4 Depth!) ---
    for sx0, sx1 in shields:
        c.rect(sx0, 27, sx1 + 1, 29, asp[0])
        c.hline(sx0 + 2, sx1 - 1, 30, asp[1])
    # Narrow 2px archer gaps (x=21..22, x=41..42) and outer right flank show rear diagonal timber struts!
    for gap_x in (20, 40, 60):
        # Rear angled strut foot & stone ballast peeking behind right side of each tilted pavise
        c.rect(gap_x, 19, gap_x + 2, 25, dwd[0])
        c.vline(gap_x + 1, 14, 24, wod[2])
        c.rect(gap_x, 23, gap_x + 2, 26, stn[2])  # ballast stone anchoring rear strut
        c.px(gap_x + 1, 23, stn[4])

    # --- 2) Three Heavy Tilted Oak Siege Shields (Tate / Kaidate) ---
    for idx, (sx0, sx1) in enumerate(shields):
        # Rear prop hinge knuckles visible peeking 2px above the top plank edge!
        for hx in (sx0 + 4, sx1 - 4):
            c.rect(hx - 1, 2, hx + 1, 4, kur[0])
            c.px(hx, 2, stl[5])
            c.px(hx, 3, wod[3])

        # Outer dark timber silhouette (x=sx0..sx1, y=4..28)
        c.rect(sx0, 4, sx1, 28, dwd[0])

        # A) 3/4 Top Beveled Timber Thickness Plane (y=4..7, 4px deep showing heavy oak thickness!)
        c.rect(sx0 + 1, 5, sx1 - 1, 7, ced[4])
        c.hline(sx0 + 1, sx1 - 2, 5, flw[5])   # top-left sunlit oak bevel
        c.hline(sx0 + 1, sx1 - 1, 7, flw[4])   # crisp front-top plank lip
        # Plank end-grain seams across top thickness + forged iron U-clamps
        for p_off in (4, 8, 12):
            c.vline(sx0 + p_off, 5, 7, wod[2])
        for clamp_x in (sx0 + 2, sx1 - 2):
            c.vline(clamp_x, 4, 8, kur[1])
            c.px(clamp_x, 5, stl[6])

        # B) Broad Front Vertical Oak Plank Shield Face (y=8..27)
        c.hline(sx0 + 1, sx1 - 1, 8, dwd[1])
        for x in range(sx0 + 1, sx1):
            rel_x = x - (sx0 + 1)  # 0..15 across 4 thick 4px planks
            plank_idx = rel_x // 4
            in_plank = rel_x % 4
            if in_plank == 3 and plank_idx < 3:
                col_base = dwd[0]  # deep vertical oak plank seam
            elif in_plank == 0:
                col_base = ced[4] if plank_idx <= 1 else ced[3]
            elif in_plank == 1:
                col_base = wod[4] if plank_idx <= 2 else wod[3]
            else:
                col_base = wod[3] if plank_idx <= 1 else wod[2]
            c.vline(x, 9, 27, col_base)
            # Subtle vertical oak wood-grain streaks
            if in_plank == 1 and (plank_idx + idx) % 2 == 0:
                c.vline(x, 14, 21, ced[4])

        # C) Painted Clan Stencil Band & War Crest across middle of each shield (y=15..21)
        c.rect(sx0 + 2, 15, sx1 - 2, 21, kur[1])
        c.hline(sx0 + 2, sx1 - 2, 15, red[2])
        c.hline(sx0 + 2, sx1 - 2, 21, red[2])
        cx_s = (sx0 + sx1) // 2
        # Golden/white diamond clan crest stenciled on dark band
        for dx, dy, dc in [
            (0, -2, cha[7]), (-1, -1, yel[5]), (0, -1, org[5]), (1, -1, cha[6]),
            (-2, 0, cha[7]), (-1, 0, whi[6]), (0, 0, org[5]), (1, 0, cha[7]), (2, 0, org[4]),
            (-1, 1, cha[6]), (0, 1, org[5]), (1, 1, org[4]), (0, 2, cha[5]),
        ]:
            c.px(cx_s + dx, 18 + dy, dc)

        # D) Heavy Forged-Iron Horizontal Reinforcement Straps & Rivets (y=10..12 & y=23..25)
        for band_y in (10, 23):
            c.hline(sx0, sx1, band_y, kur[0])
            c.hline(sx0 + 1, sx1 - 1, band_y + 1, stl[3])
            c.hline(sx0 + 1, sx0 + 9, band_y + 1, stl[4])
            c.hline(sx0, sx1, band_y + 2, kur[1])
            # Gleaming iron rivets on every plank!
            for r_off in (2, 6, 10, 14):
                c.px(sx0 + r_off, band_y + 1, stl[6])

        # Bottom iron-shod ground shoe plate (y=27..28)
        c.hline(sx0 + 1, sx1 - 1, 27, kur[2])
        c.px(sx0 + 2, 27, stl[5])
        c.px(sx1 - 2, 27, stl[4])

    # --- 3) Incoming Enemy Arrows Stuck into the Heavy Oak Planks! ---
    stuck_arrows = [
        (10, 17, -4, -3),   # Shield 1 center-left hit
        (29, 14, -4, -3),   # Shield 2 upper plank hit
        (35, 20, -4, -2),   # Shield 2 lower plank hit
        (51, 16, -4, -3),   # Shield 3 center hit
    ]
    for ax_hit, ay_hit, dx, dy in stuck_arrows:
        c.px(ax_hit, ay_hit, dwd[0])              # dark iron arrowhead puncture hole
        c.px(ax_hit + 1, ay_hit + 1, asp[0])      # tiny cast shadow on oak plank
        c.line(ax_hit - 1, ay_hit - 1, ax_hit + dx, ay_hit + dy, yel[4])
        # Crisp white & crimson feather fletching at tail end
        fx, fy = ax_hit + dx, ay_hit + dy
        c.px(fx, fy - 1, whi[6])
        c.px(fx - 1, fy, whi[5])
        c.px(fx, fy + 1, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-war-uma (4x2 = 64x32, Class A)
# 기병 저지용 대나무·목재 우마보세키(목책)
# Crossed sharpened bamboo and pine anti-cavalry palisade fence lashed with hemp rope.
# ---------------------------------------------------------------------------
def make_war_uma() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    mid = R["midori"]
    mos = R["moss"]
    soil = R["soil"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows & Driven Earth Anchor Mounds (3/4 Front-to-Back Volume) ---
    c.rect(3, 25, 60, 29, asp[0])
    c.hline(5, 58, 30, asp[1])
    # Small packed earth/mud anchor mounds around stake bases
    for mx in range(6, 59, 8):
        c.rect(mx - 2, 24, mx + 3, 26, soil[1])
        c.hline(mx - 1, mx + 2, 28, soil[0])

    # --- 2) Four Rear-Slanting Pine Trestle Brace Legs (planted back at y=24, rising forward to y=6) ---
    rear_trestles = [10, 24, 38, 52]
    for rx in rear_trestles:
        # Rear leg tilts slightly rightward/backward into the ground at y=24
        for step in range(18):
            py = 7 + step
            px_r = rx + (step // 3)
            c.px(px_r - 1, py, dwd[0])
            c.px(px_r, py, wod[3] if step < 8 else wod[2])
            c.px(px_r + 1, py, dwd[1])
        # Sharpened rear counter-tip peeking at y=4..6
        c.px(rx - 1, 5, yel[3])
        c.px(rx, 6, cha[5])

    # --- 3) Lower Horizontal Split-Bamboo & Pine Cross-Rail (x=2..61, y=19..22) ---
    c.rect(2, 19, 61, 22, mid[0])
    c.hline(3, 60, 20, mid[4])      # 3/4 top-lit green bamboo cylinder
    c.hline(3, 60, 21, mid[2])
    # Bamboo joint nodes every 7px
    for nx in range(6, 59, 7):
        c.vline(nx, 19, 22, dwd[1])
        c.px(nx + 1, 20, mid[6])

    # --- 4) Seven Front-Leaning Sharpened Bamboo & Pine Palisade Stakes (y=2..29) ---
    # Alternating thick green Moso bamboo stakes and peeled red-pine log stakes!
    front_stakes = [
        (6, "bamboo"),
        (14, "pine"),
        (22, "bamboo"),
        (30, "pine"),
        (38, "bamboo"),
        (46, "pine"),
        (54, "bamboo"),
    ]
    for sx_base, kind in front_stakes:
        # Slants from front ground base (sx_base+3, y=28) upward-left toward incoming cavalry (sx_base-2, y=3)!
        for step in range(25):
            py = 28 - step
            px_s = sx_base + 3 - (step // 5)
            if kind == "bamboo":
                is_node = (step % 6 == 3)
                c.px(px_s - 1, py, mid[0])
                c.px(px_s, py, mid[6] if is_node else mid[5])
                c.px(px_s + 1, py, mos[4] if not is_node else mid[3])
                c.px(px_s + 2, py, mid[1])
            else:
                c.px(px_s - 1, py, dwd[0])
                c.px(px_s, py, ced[5])
                c.px(px_s + 1, py, cha[5])
                c.px(px_s + 2, py, wod[2])

        # Razor-sharp diagonally whittled spear-cut tip at top (y=2..5)
        tx_top = sx_base + 3 - (24 // 5)  # sx_base - 1
        c.px(tx_top, 2, crm[6])
        c.hline(tx_top, tx_top + 1, 3, yel[5])
        c.hline(tx_top, tx_top + 2, 4, yel[4])
        c.px(tx_top - 1, 3, dwd[0])

    # --- 5) Upper Horizontal Peeled-Pine & Green-Bamboo Double Cross-Bar (x=1..62, y=10..13) ---
    c.rect(1, 10, 62, 13, dwd[0])
    c.hline(2, 61, 11, ced[5])      # bright sunlit top of upper pine cross-pole
    c.hline(2, 61, 12, cha[5])
    # End grain cut faces at x=1..2 and x=61..62
    c.rect(1, 11, 2, 12, yel[5])
    c.rect(61, 11, 62, 12, cha[4])

    # --- 6) Tight Criss-Crossed Golden Hemp Rope Lashings (Nawa-musubi) at Every Joint ---
    for sx_base, _ in front_stakes:
        # Upper intersection lashing (around y=10..13)
        ux = sx_base + 3 - (17 // 5)  # ~sx_base
        c.rect(ux - 1, 10, ux + 2, 13, yel[1])
        c.px(ux - 1, 10, yel[5])
        c.px(ux, 11, cha[7])
        c.px(ux + 1, 12, yel[4])
        c.px(ux + 1, 10, yel[5])
        c.px(ux - 1, 12, cha[6])
        # Lower intersection lashing (around y=19..22)
        lx = sx_base + 3 - (8 // 5)   # ~sx_base + 2
        c.rect(lx - 1, 19, lx + 2, 22, yel[1])
        c.px(lx - 1, 19, yel[5])
        c.px(lx, 20, cha[7])
        c.px(lx + 1, 21, yel[4])
        c.px(lx + 1, 19, cha[6])
        c.px(lx - 1, 21, cha[6])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-war-map (4x2 = 64x32, Class A)
# 합전 지형도·가문 말 놓인 작전 나무탁자
# Field command timber table spread with a painted castle siege map and lacquered tokens.
# ---------------------------------------------------------------------------
def make_war_map() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Sturdy Camp Trestle Table Legs (y=20..30) ---
    c.rect(5, 28, 58, 29, asp[0])
    c.hline(7, 56, 30, asp[1])

    # Rear legs & X-stretcher crossbar visible under table in 3/4 depth (y=21..27)
    for rlx in (11, 50):
        c.rect(rlx, 21, rlx + 2, 26, dwd[0])
        c.vline(rlx + 1, 22, 25, wod[2])
    c.hline(9, 54, 25, dwd[0])
    c.hline(9, 54, 26, wod[2])

    # Front timber tabletop slab edge & carved apron (x=3..60, y=19..22)
    c.rect(3, 19, 60, 22, dwd[0])
    c.hline(4, 59, 19, ced[4])      # crisp 3/4 front lip
    c.hline(4, 59, 20, wod[3])
    c.hline(5, 58, 21, dwd[2])
    for rivet_x in (14, 24, 39, 49):
        c.px(rivet_x, 20, cha[6])

    # Front left & right heavy square field-table legs with iron brackets (y=21..29)
    for flx, lit_leg in [(6, True), (54, False)]:
        c.rect(flx, 21, flx + 3, 29, dwd[0])
        c.vline(flx + 1, 21, 28, wod[4] if lit_leg else wod[3])
        c.vline(flx + 2, 21, 28, wod[2])
        c.hline(flx + 1, flx + 2, 21, stl[4])  # iron leg bracket
        c.hline(flx + 1, flx + 2, 28, stl[3])  # iron foot shoe

    # --- 2) Broad 3/4 Timber Tabletop Deck (x=3..60, y=3..18 -> 16px deep top plane!) ---
    c.rect(3, 3, 60, 18, dwd[0])
    c.rect(4, 4, 59, 18, flw[2])
    c.hline(4, 56, 4, flw[4])       # top-left lit wooden table rim
    c.vline(4, 4, 18, flw[4])
    c.vline(59, 4, 18, wod[2])
    # Horizontal cedar plank seams across tabletop
    for py in (8, 13):
        c.hline(5, 58, py, wod[2])
    # Forged iron corner L-plates on all 4 tabletop corners
    for cx0, cy0 in [(4, 4), (57, 4), (4, 16), (57, 16)]:
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, stl[4])
        c.px(cx0, cy0, stl[6])

    # --- 3) Unrolled Washi Parchment Castle Siege Map (x=9..52, y=5..17) ---
    # Rolled scroll cylinders on left (x=9..11) and right (x=50..52) with wooden roller knobs
    for scx in (10, 51):
        c.px(scx, 4, red[3])        # upper roller knob
        c.px(scx, 18, red[3])       # lower roller knob
        c.vline(scx - 1, 5, 17, yel[2])
        c.vline(scx, 5, 17, crm[6])
        c.vline(scx + 1, 5, 17, yel[4])

    # Flat parchment map field (x=12..49, y=5..17)
    c.rect(12, 5, 49, 17, yel[2])
    c.rect(12, 6, 49, 16, yel[5])
    for my in range(6, 17):
        for mx in range(12, 50):
            if (mx + my * 2) % 7 == 0:
                c.px(mx, my, yel[4])
            elif (mx * 3 + my) % 11 == 0:
                c.px(mx, my, crm[5])

    # A) Painted Mountain Ridges & Pine Forests on upper-left & upper-right of map
    for mx, my, mc in [
        (14, 7, mos[3]), (15, 6, mid[4]), (16, 7, mos[4]), (17, 8, mid[3]),
        (19, 7, mos[3]), (20, 6, mid[4]), (21, 7, mos[4]),
        (42, 7, mos[3]), (43, 6, mid[4]), (44, 7, mid[3]), (46, 8, mos[4]), (47, 7, mid[4]),
    ]:
        c.px(mx, my, mc)

    # B) Winding Azure River cutting diagonally across the valley + wooden bridge
    river_pts = [
        (15, 9), (16, 9), (17, 10), (18, 10), (19, 11), (20, 11), (21, 11),
        (22, 12), (23, 12), (24, 12), (25, 13), (26, 13), (27, 13), (28, 14),
        (29, 14), (30, 14), (31, 15), (32, 15), (33, 15), (34, 16), (35, 16),
    ]
    for rx, ry in river_pts:
        c.px(rx, ry, gls[4])
        if ry < 16:
            c.px(rx, ry + 1, blu[3])
    # Tiny painted wooden siege bridge across the river at x=25..26, y=12..14
    c.rect(25, 12, 26, 14, cha[6])

    # C) Target Sengoku Castle Keep Diagram at upper-center-right (x=31..37, y=6..10)
    c.rect(31, 7, 37, 10, stn[2])   # outer ishigaki stone moat/wall ring
    c.rect(32, 7, 36, 9, whi[6])    # white tenshu castle walls
    c.hline(33, 35, 6, kur[2])      # dark kawara castle roof peak
    c.px(34, 8, kur[3])

    # D) 3D Miniature Lacquered Clan Army Tokens (Koma): Crimson Attackers vs Indigo Defenders!
    def token(tx: int, ty: int, top_c: tuple[int, int, int, int], base_c: tuple[int, int, int, int]) -> None:
        c.rect(tx, ty, tx + 1, ty + 1, base_c)
        c.px(tx, ty, top_c)

    # Crimson attacking clan formations (west & south of river, converging on bridge!)
    for ax, ay in [(14, 12), (17, 14), (21, 14), (23, 9), (28, 11)]:
        token(ax, ay, aka[5], red[1])
    # Indigo defending clan formations (guarding castle gates & east flank)
    for dx_t, dy_t in [(31, 11), (35, 12), (39, 9), (40, 13), (44, 11)]:
        token(dx_t, dy_t, blu[4], nav[0])

    # Four heavy bronze corner scroll-weights holding the map taut
    for wx, wy in [(13, 6), (48, 6), (13, 16), (48, 16)]:
        c.px(wx, wy, org[5])
        c.px(wx + 1, wy, cha[5])

    # --- 4) General's Iron Folding Command Fan (Gunsen) & Ink Box on Right Wood Margin (x=54..58) ---
    c.rect(54, 6, 57, 9, kur[1])    # black lacquer suzuribako inkbox
    c.px(55, 7, cha[7])
    c.line(54, 15, 57, 12, cha[7])  # folded gold-ribbed iron war fan
    c.line(55, 15, 58, 12, kur[1])
    c.px(54, 16, red[4])            # crimson silk fan tassel

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-war-braz (2x3 = 32x48, Class A)
# 야간 군영 철제 바구니 카가리비 횃불 화로
# Tall three-legged iron basket cresset blazing bright orange with crackling pinewood.
# ---------------------------------------------------------------------------
def make_war_braz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    mapl = R["maple"]
    brk = R["brick"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # --- 1) Ground Shadow & Warm Fallen-Ember Glow on Battlefield Earth (y=42..46) ---
    c.ellipse(15.5, 44.0, 10.5, 2.3, asp[0])
    c.ellipse(15.5, 43.8, 5.5, 1.4, mapl[0])
    c.px(14, 44, org[4])
    c.px(17, 43, red[3])

    # --- 2) Tall Wrought-Iron Tripod Legs & Suspended Ash/Cinder Pan (y=28..45) ---
    # Rear-center third iron leg (higher Y base for true 3/4 tripod depth: y=29..41)
    c.rect(15, 29, 16, 41, kur[0])
    c.vline(15, 30, 40, kur[2])
    c.hline(14, 17, 41, kur[1])

    # Mid-height wrought-iron collar ring & suspended cinder tray (x=9..22, y=33..37)
    c.rect(9, 34, 22, 37, kur[0])
    c.hline(10, 21, 34, stl[3])
    c.hline(10, 21, 35, kin[2])     # grey pine ash bed in drip pan
    c.px(13, 35, org[5])            # glowing fallen coal
    c.px(16, 35, red[4])
    c.px(18, 35, org[4])
    c.hline(10, 21, 36, kur[2])

    # Splayed Front-Left Iron Leg (x=5..12, y=28..45, lit from top-left)
    for step in range(17):
        py = 28 + step
        lx = 11 - (step * 5) // 16
        c.px(lx - 1, py, kur[0])
        c.px(lx, py, stl[4] if step < 10 else stl[3])
        c.px(lx + 1, py, kur[1])
    c.rect(4, 44, 7, 45, kur[0])
    c.hline(5, 6, 44, stl[4])       # flared forged iron foot pad left

    # Splayed Front-Right Iron Leg (x=19..26, y=28..45)
    for step in range(17):
        py = 28 + step
        rx = 20 + (step * 5) // 16
        c.px(rx - 1, py, kur[0])
        c.px(rx, py, kur[3] if step < 10 else kur[2])
        c.px(rx + 1, py, kur[0])
    c.rect(24, 44, 27, 45, kur[0])
    c.hline(25, 26, 44, stl[3])     # flared forged iron foot pad right

    # Riveted forged-iron neck collar beneath basket (x=11..20, y=28..30)
    c.rect(11, 28, 20, 30, kur[0])
    c.hline(12, 19, 29, stl[3])
    c.px(13, 29, stl[6])
    c.px(18, 29, stl[5])

    # --- 3) Flared 3/4 Open-Cage Iron Cresset Basket & Split Pinewood Fuel (x=4..27, y=17..28) ---
    # Rear upper iron hoop arc (y=17..18, behind the roaring flames)
    c.hline(6, 25, 17, kur[0])
    c.hline(7, 24, 18, kur[2])

    # Criss-crossed charred pinewood billets & incandescent red-orange coals inside basket (x=7..24, y=19..27)
    c.rect(8, 20, 23, 27, mapl[1])
    # Glowing coal core inside basket
    c.rect(10, 21, 21, 26, red[3])
    c.rect(11, 21, 19, 25, org[4])
    c.hline(13, 18, 22, org[5])
    # Crossed dark charred pine log ends sticking through the glowing coals
    c.line(8, 20, 21, 26, dwd[0])
    c.line(9, 20, 22, 26, dwd[2])
    c.line(23, 20, 10, 26, dwd[0])
    c.line(22, 20, 9, 26, wod[2])
    # Re-ignite bright ember cracks across the crossed pine logs
    for ex, ey, ec in [(13, 22, yel[5]), (15, 23, whi[6]), (16, 23, org[5]), (18, 24, org[4]), (12, 25, red[4])]:
        c.px(ex, ey, ec)

    # Lower iron basket ring (x=9..22, y=27..28)
    c.hline(9, 22, 27, stl[3])
    c.hline(9, 22, 28, kur[0])

    #Roaring Crackling Pinewood Bonfire (drawn BEFORE front basket bars/rim so front iron overlaps base of fire!)
    flame_layers = [
        # Outer crimson-vermilion flame licks
        (8, 19, red[3]), (9, 17, red[3]), (8, 15, mapl[4]), (10, 13, red[3]), (9, 11, brk[4]),
        (23, 19, red[3]), (22, 17, red[3]), (23, 15, mapl[3]), (21, 12, red[3]), (22, 10, brk[3]),
        (13, 6, red[3]), (14, 4, brk[4]), (18, 6, red[3]), (19, 5, mapl[4]),
    ]
    # Solid layered flame tongue silhouette (y=5..20)
    flame_spans = {
        20: (8, 23, org[3], org[5], whi[6]),
        19: (8, 23, red[3], org[4], yel[5]),
        18: (9, 22, red[3], org[5], whi[6]),
        17: (9, 22, brk[4], org[5], whi[6]),
        16: (9, 22, red[3], org[4], yel[5]),
        15: (10, 21, red[3], org[5], whi[6]),
        14: (10, 21, brk[4], org[4], yel[5]),
        13: (11, 20, red[3], org[4], org[5]),
        12: (11, 20, mapl[4], org[4], yel[5]),
        11: (11, 19, red[3], org[4], org[5]),
        10: (12, 19, red[3], org[3], org[5]),
        9:  (12, 18, mapl[4], org[4], org[5]),
        8:  (13, 18, red[3], org[3], org[4]),
        7:  (13, 16, red[3], org[4], org[5]),
        6:  (14, 15, brk[4], org[4], org[4]),
    }
    for fy, (fx0, fx1, c_out, c_mid, c_core) in flame_spans.items():
        for fx in range(fx0, fx1 + 1):
            if fx in (fx0, fx1):
                c.px(fx, fy, c_out)
            elif fx in (fx0 + 1, fx1 - 1):
                c.px(fx, fy, c_mid)
            else:
                c.px(fx, fy, c_core)
    # Asymmetric secondary right flame tongue (x=18..20, y=7..10) & left lick (x=9..11, y=12..14)
    c.px(19, 8, org[4])
    c.px(19, 7, red[3])
    c.px(20, 9, red[3])
    c.px(10, 12, org[3])
    c.px(9, 13, red[3])
    for fx, fy, fc in flame_layers:
        c.px(fx, fy, fc)

    # Rising detached crackling pine sparks (y=1..8)
    for spx, spy, spc in [
        (14, 2, yel[5]), (15, 3, org[5]), (11, 4, org[4]),
        (20, 3, red[4]), (22, 7, org[5]), (8, 8, org[4]), (7, 11, red[3]),
    ]:
        c.px(spx, spy, spc)

    # --- 4) Front Splayed Iron Cage Ribs & Front 3/4 Elliptical Rim Hoop (overlapping fire base!) ---
    # 5 upward-flaring wrought-iron ribs around the front half of the cresset basket
    rib_specs = [
        (5, 19, 9, 27, stl[4]),
        (10, 20, 12, 27, kur[2]),
        (15, 21, 15, 27, kur[1]),
        (21, 20, 19, 27, kur[2]),
        (26, 19, 22, 27, kur[1]),
    ]
    for x_top, y_top, x_bot, y_bot, rib_col in rib_specs:
        c.line(x_top, y_top, x_bot, y_bot, kur[0])
        if rib_col != kur[1]:
            c.line(x_top + 1, y_top, x_bot + 1, y_bot, rib_col)

    # Front arc of the 3/4 upper iron hoop + decorative upward iron prongs
    c.hline(4, 7, 19, kur[0])
    c.hline(24, 27, 19, kur[0])
    c.hline(6, 25, 20, kur[0])
    c.hline(7, 24, 21, stl[3])
    c.hline(9, 17, 21, org[3])      # warm firelight reflection on inner front iron rim!
    for prong_x, prong_y in [(4, 17), (10, 19), (21, 19), (27, 17)]:
        c.vline(prong_x, prong_y, prong_y + 1, stl[4] if prong_x < 16 else kur[2])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-war-drum (3x2 = 48x32, Class A)
# 출진 신호 진다이코(진영 북)·소라고둥
# Field battle drum resting beside a woven-cord horagai conch war horn and banner.
# ---------------------------------------------------------------------------
def make_war_drum() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows ---
    c.rect(4, 28, 27, 29, asp[0])
    c.hline(6, 25, 30, asp[1])
    c.rect(29, 28, 45, 29, asp[0])
    c.hline(31, 43, 30, asp[1])

    # --- 2) Right Rear: Compact Upright Crimson-and-Gold Signal Sashimono Banner (x=38..45, y=1..28) ---
    # Banner pole at x=44
    c.px(44, 1, org[5])
    c.vline(44, 2, 28, dwd[0])
    c.vline(45, 2, 28, ced[4])
    c.hline(38, 44, 2, ced[5])      # top arm
    # Signal pennant cloth (x=38..43, y=3..16)
    c.rect(38, 3, 43, 16, mapl[0])
    c.rect(39, 4, 42, 15, red[3])
    c.hline(39, 42, 13, cha[7])     # golden battle stripe
    c.hline(39, 42, 14, org[4])
    # Tiny golden diamond mon on pennant
    c.rect(40, 7, 41, 8, yel[5])
    c.px(40, 6, cha[7])
    c.px(41, 9, org[4])

    # --- 3) Left-Center: Sengoku Jindaiko Battle Drum & Lacquered Field Stand (x=3..27, y=3..29) ---
    # Rear upright posts of field drum frame (x=8, x=23)
    c.rect(7, 8, 9, 26, dwd[0])
    c.vline(8, 9, 25, wod[3])
    c.rect(22, 8, 24, 26, dwd[0])
    c.vline(23, 9, 25, dwd[3])
    # Top arched timber suspension crossbeam (x=6..25, y=4..6)
    c.rect(6, 4, 25, 6, dwd[0])
    c.hline(7, 24, 4, cha[6])       # brass top trim
    c.hline(7, 24, 5, kur[3])
    c.px(6, 4, org[5])
    c.px(25, 4, org[4])
    # Iron suspension shackle at center of crossbeam (x=15..16, y=6..7)
    c.rect(15, 6, 16, 7, stl[5])

    # Angled 3/4 Barrel Body of Vermilion-Lacquered Jindaiko Drum (x=7..24, y=7..22)
    # Right-rear curved vermilion barrel staves
    c.ellipse(17.5, 14.5, 6.5, 7.2, mapl[0])
    c.ellipse(17.2, 14.5, 5.6, 6.3, red[2])
    # Sunlit top-left vermilion lacquer sheen & golden cloud lacquer scroll on barrel
    c.ellipse(16.5, 11.5, 4.2, 2.5, red[3])
    c.hline(14, 20, 9, aka[5])
    for gx, gy, gc in [(17, 13, cha[7]), (18, 13, org[5]), (19, 14, cha[6]), (20, 15, org[4]), (18, 17, cha[5])]:
        c.px(gx, gy, gc)

    # Front-left 3/4 Elliptical Taut Rawhide Drumhead (cx=12.0, cy=14.8, rx=5.2, ry=6.8)
    c.ellipse(12.0, 14.8, 5.5, 7.1, dwd[0])
    c.ellipse(12.0, 14.8, 4.6, 6.2, crm[5])
    c.ellipse(11.6, 14.2, 3.4, 4.8, crm[6])
    # Ring of black iron byo tack studs around rawhide rim
    for bx, by in [
        (11, 9), (13, 9), (9, 11), (15, 11), (8, 14), (16, 14),
        (8, 17), (16, 17), (10, 19), (14, 19), (12, 20),
    ]:
        c.px(bx, by, kur[0])
    # Swirling Crimson-and-Gold Mitsudomoe (三つ巴) War Crest painted on drumhead center!
    for mx, my, mc in [
        (11, 13, red[3]), (12, 12, red[2]), (13, 13, org[4]),
        (10, 15, red[2]), (11, 15, cha[7]), (12, 15, red[3]), (13, 15, red[2]),
        (11, 16, org[4]), (12, 17, red[2]), (13, 16, kur[1]),
    ]:
        c.px(mx, my, mc)

    # Front lower X-cradle, base runner & resting pair of hardwood Bachi drumsticks (y=21..29)
    c.rect(4, 25, 27, 28, dwd[0])
    c.hline(5, 26, 26, kur[3])
    c.px(5, 26, cha[6])
    c.px(26, 26, cha[5])
    # Front left & right short vertical cradle posts (x=5..7, x=24..26, y=18..28)
    c.rect(5, 19, 7, 28, dwd[0])
    c.vline(6, 20, 27, kur[3])
    c.px(6, 19, org[5])
    c.rect(24, 19, 26, 28, dwd[0])
    c.vline(25, 20, 27, kur[2])
    c.px(25, 19, org[4])
    # Pair of turned wooden Bachi drumsticks resting on front rack pegs (x=9..21, y=23..24)
    c.hline(9, 20, 23, yel[5])
    c.hline(10, 21, 24, cha[6])
    c.hline(9, 11, 23, red[3])      # crimson grip wrap
    c.hline(10, 12, 24, red[2])

    # --- 4) Right Foreground: 3/4 Signal Chest & Woven-Cord Horagai Conch War Horn (x=29..43, y=11..28) ---
    # Low 3/4 lacquered wooden signal stand/chest (x=29..43, y=18..28)
    c.rect(29, 18, 43, 28, dwd[0])
    # 3/4 Top plane (y=19..22)
    c.rect(30, 19, 42, 22, flw[3])
    c.hline(30, 41, 19, flw[5])
    c.hline(30, 42, 22, flw[4])
    # Front chest elevation (y=23..27)
    c.hline(30, 42, 23, dwd[0])
    c.rect(30, 24, 42, 27, wod[2])
    c.rect(35, 24, 37, 25, cha[6])  # brass lock plate

    # Large Spiral Horagai (法螺貝) Conch Shell War Horn resting on top plane (x=29..41, y=12..20)
    # Bronze blowing mouthpiece on left tip (x=29..31, y=15..16)
    c.rect(29, 15, 31, 16, org[5])
    c.px(29, 15, cha[7])
    # Conical spiral shell body widening rightward (x=31..41, y=12..19)
    c.ellipse(36.0, 15.8, 5.0, 3.6, dwd[0])
    c.ellipse(36.2, 15.8, 4.2, 2.8, crm[5])
    c.ellipse(35.8, 15.0, 3.2, 1.9, whi[6])
    # Mottled brown-gold natural conch spiral ribs
    for sx, sy, sc in [
        (33, 15, cha[5]), (34, 14, yel[4]), (35, 16, cha[5]),
        (37, 14, cha[6]), (38, 15, yel[4]), (39, 16, aka[5]), (40, 15, aka[6]),
    ]:
        c.px(sx, sy, sc)
    # Criss-crossed Crimson Silk Carrying Net (Ami) & Hanging Battle Tassel!
    for nx, ny in [(34, 15), (36, 14), (36, 17), (38, 16)]:
        c.px(nx, ny, red[3])
    # Crimson-and-gold braided cord hanging down front of chest (x=33..34, y=19..25)
    c.vline(33, 19, 24, red[3])
    c.px(33, 21, cha[7])            # gold knot bead
    c.px(32, 24, red[4])
    c.px(34, 24, red[2])
    c.px(33, 25, red[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-war-spear (2x3 = 32x48, Class A)
# 아시가루 장창(야리) 묶음 원뿔형 거치대
# Stacked tepee bundle of long ashigaru spears with gleaming steel tips and red tassels.
# ---------------------------------------------------------------------------
def make_war_spear() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & 3/4 Octagonal Timber Base Rack Collar (x=3..28, y=35..46) ---
    c.ellipse(15.5, 43.5, 12.5, 3.0, asp[0])
    c.hline(7, 24, 46, asp[1])

    # 3/4 Low timber ring rack preventing spear butts from sliding in mud
    c.ellipse(15.5, 40.5, 12.2, 4.6, dwd[0])
    c.ellipse(15.5, 40.0, 11.2, 3.7, wod[3])
    c.ellipse(15.5, 39.8, 8.8, 2.5, asp[0])   # hollow dark ground center inside timber ring!
    # Sunlit top-left wooden bevel & forged iron corner straps on ground ring
    c.hline(8, 21, 36, flw[4])
    c.hline(8, 23, 43, ced[4])
    c.hline(7, 24, 44, dwd[1])
    for ix, iy in [(5, 39), (26, 39), (10, 43), (21, 43)]:
        c.rect(ix, iy, ix + 1, iy + 1, stl[4])

    # --- 2) Rear Layer of Converging Ashigaru Spear Shafts (3/4 Cone Depth: y=17..40) ---
    rear_shafts = [
        (9, 39, 18, 9),
        (16, 38, 16, 8),
        (22, 39, 13, 9),
    ]
    for bx, by, tx, ty in rear_shafts:
        c.line(bx, by, tx, ty, dwd[0])
        c.line(bx + 1, by, tx + 1, ty, wod[2])
        c.rect(bx, by - 1, bx + 1, by, stl[2])  # rear iron ishizuki butt-cap

    # --- 3) Front Layer of Converging Seasoned-Oak & Lacquered Spear Shafts (y=11..43) ---
    front_shafts = [
        (6, 42, 22, 9, ced[4]),
        (11, 43, 19, 8, cha[5]),
        (20, 43, 12, 8, ced[3]),
        (25, 42, 9, 9, wod[4]),
    ]
    for bx, by, tx, ty, sh_col in front_shafts:
        c.line(bx - 1, by, tx - 1, ty, dwd[0])
        c.line(bx, by, tx, ty, sh_col)
        # Gleaming forged-iron ishizuki butt ferrule anchored inside the wooden base ring
        c.rect(bx - 1, by - 1, bx, by, stl[4])
        c.px(bx, by - 1, stl[6])

    # Center flagship command Jumonji-Yari vertical shaft rising straight up the middle!
    c.vline(15, 8, 42, dwd[0])
    c.vline(16, 8, 42, kur[3])      # black-lacquered command shaft with gold lacquer rings!
    for ry in (23, 28, 34):
        c.px(16, ry, cha[7])

    # --- 4) Tight Hemp-Rope & Red-Lacquer Collar Throat Binding (x=11..20, y=15..19) ---
    # Small fluttering crimson-and-gold unit identification tag hanging left of collar (x=6..10, y=15..20)
    c.rect(7, 16, 10, 20, mapl[0])
    c.rect(8, 16, 9, 19, red[3])
    c.px(8, 17, yel[5])

    c.rect(11, 15, 20, 19, dwd[0])
    c.hline(12, 19, 15, red[3])     # upper crimson silk cord wrap
    c.hline(12, 19, 16, yel[5])     # sunlit golden hemp rope coil
    c.hline(12, 19, 17, cha[6])
    c.hline(12, 19, 18, yel[3])
    c.hline(12, 19, 19, red[2])     # lower crimson cord knot
    # Trailing crimson tie cord ends
    c.px(20, 20, red[3])
    c.px(21, 21, red[4])

    # --- 5) Splayed Bouquet of Gleaming Forged-Steel Yari Blades & Red Aka-guma Tassels (y=1..14) ---
    def draw_su_yari(tip_x: int, tip_y: int, neck_x: int, neck_y: int) -> None:
        # Crimson horsehair aka-guma tassel flaring around socket neck
        c.rect(neck_x - 1, neck_y - 1, neck_x + 1, neck_y + 1, red[2])
        c.px(neck_x - 1, neck_y, red[4])
        c.px(neck_x + 1, neck_y + 1, aka[5])
        c.px(neck_x, neck_y - 1, cha[7])  # brass habaki collar
        # Forged diamond-section steel spear blade
        c.line(neck_x, neck_y - 2, tip_x, tip_y, stl[5])
        c.line(neck_x + (1 if tip_x >= 16 else -1), neck_y - 2, tip_x, tip_y + 1, stl[2])
        c.px(tip_x, tip_y, whi[6])        # razor tip glint

    # 6 Flanking splayed Su-Yari blades
    draw_su_yari(6, 5, 9, 10)
    draw_su_yari(9, 2, 11, 8)
    draw_su_yari(12, 4, 13, 9)
    draw_su_yari(19, 4, 18, 9)
    draw_su_yari(22, 2, 20, 8)
    draw_su_yari(25, 5, 22, 10)

    # Central Tallest Cross-Bladed Jumonji-Yari (十文字槍) Command Spearhead (x=13..18, y=1..9)
    c.rect(14, 7, 17, 9, red[3])    # lush crimson plume tuft
    c.px(14, 8, aka[5])
    c.hline(15, 16, 6, cha[7])      # gold collar
    # Vertical central steel spear blade (y=1..5)
    c.vline(15, 1, 5, whi[6])
    c.vline(16, 2, 5, stl[3])
    # Upturned crescent cross-guards (x=13..18, y=3..5)
    c.px(13, 3, whi[6])
    c.px(14, 4, stl[5])
    c.px(17, 4, stl[4])
    c.px(18, 3, stl[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-war-box (3x2 = 48x32, Class A)
# 갑옷·군량미 수송 구소쿠비츠(갑옷 궤짝)
# Lacquered clan-crested wooden armor storage chest fitted with iron carrying pole rings.
# ---------------------------------------------------------------------------
def make_war_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow beneath Skid Feet (x=7..40, y=27..30) ---
    c.rect(7, 27, 40, 29, asp[0])
    c.hline(9, 38, 30, asp[1])

    # --- 2) Heavy Lacquered Gusokubitsu Armor Chest Body & Skid Feet (x=9..38, y=14..28) ---
    # Raised wooden moisture-barrier skid feet (left x=10..14, right x=33..37, y=26..28)
    c.rect(10, 26, 14, 28, dwd[0])
    c.hline(11, 13, 27, kur[2])
    c.rect(33, 26, 37, 28, dwd[0])
    c.hline(34, 36, 27, kur[1])

    # Main chest box elevation (x=9..38, y=14..26)
    c.rect(9, 14, 38, 26, kur[0])
    c.rect(10, 15, 37, 25, kur[1])
    # Subtle glossy urushi lacquer vertical edge highlight on front-left corner
    c.vline(12, 15, 25, kur[2])
    # Forged-iron vertical corner straps & rivets at left (x=10..11) and right (x=36..37)
    for bx, lit_b in [(10, True), (36, False)]:
        c.rect(bx, 15, bx + 1, 25, stl[3] if lit_b else stl[2])
        for ry in (16, 20, 24):
            c.px(bx, ry, stl[6] if lit_b else stl[4])
    # Bottom vermilion-and-gold lacquer trim moulding (y=25)
    c.hline(12, 35, 25, mapl[2])

    # --- 3) Overhanging Beveled 3/4 Lacquered Chest Lid (x=8..39, y=5..14) ---
    c.rect(8, 5, 39, 14, kur[0])
    c.px(8, 5, None)
    c.px(39, 5, None)
    # 3/4 Top plane of overhanging lid (x=9..38, y=6..12)
    c.rect(9, 6, 38, 12, kur[2])
    # Vermilion & gold mitered inner frame on lid top
    c.frame(10, 7, 37, 11, mapl[3])
    c.hline(11, 36, 7, red[3])
    c.rect(11, 8, 36, 10, kur[1])
    # Glossy top-left diagonal lacquer specular sheen across lid!
    c.hline(9, 32, 6, kur[4])
    c.hline(12, 19, 8, kur[3])
    c.hline(14, 17, 9, kur[4])
    # Overhanging front lid lip (y=13..14) with gold edge fillet & iron corner clasps
    c.hline(9, 38, 12, cha[6])
    c.hline(9, 38, 13, kur[2])
    for cx0 in (9, 37):
        c.rect(cx0, 12, cx0 + 1, 13, stl[5])

    # --- 4) Heavy Wrought-Iron Side Pole Rings & Stout Cedar Carrying Pole (x=1..46) ---
    # Left & right forged-iron ring brackets bolted to chest sides (x=5..8 and x=39..42, y=10..18)
    for side, rx0 in [("L", 5), ("R", 39)]:
        c.rect(rx0 + 1, 14, rx0 + 3, 18, kur[0])
        c.px(rx0 + 2, 16, stl[5] if side == "L" else stl[4])
        # Large circular forged-iron pole ring loop rising at y=8..14
        c.frame(rx0, 8, rx0 + 3, 14, kur[0])
        c.vline(rx0 + (0 if side == "L" else 3), 9, 13, stl[5] if side == "L" else stl[3])
        c.hline(rx0 + 1, rx0 + 2, 8, stl[6] if side == "L" else stl[4])

    # Stout seasoned-cedar shoulder carrying pole (Kakibo, x=1..46, y=9..12) threaded right through both iron rings!
    c.rect(1, 9, 46, 12, dwd[0])
    c.hline(2, 45, 10, ced[5])      # sunlit upper wood grain of carrying pole
    c.hline(2, 45, 11, cha[5])
    # Forged-iron end caps on carrying pole tips (x=1..3 & x=44..46)
    c.rect(1, 10, 3, 11, stl[4])
    c.px(2, 10, stl[6])
    c.rect(44, 10, 46, 11, stl[3])
    c.px(45, 10, stl[5])
    # Re-stamp outer vertical bars of the iron rings in front of the pole so it clearly threads THROUGH the rings!
    c.vline(6, 9, 13, stl[5])
    c.vline(41, 9, 13, stl[4])

    # Braided Crimson Silk Transport Cord lashed over lid & knotted around front lock (x=16, 31)
    for cord_x in (16, 31):
        c.vline(cord_x, 6, 25, red[3])
        c.vline(cord_x + 1, 6, 25, mapl[2])
        c.px(cord_x, 10, aka[5])    # cord crossing OVER the cedar carrying pole!
        c.px(cord_x, 16, red[4])

    # --- 5) Central Brass Lock Plate & Gleaming Golden Clan Mon Crest on Front (x=19..28, y=14..24) ---
    # Forged brass hasp lock at lid seam (x=22..25, y=13..16)
    c.rect(22, 13, 25, 16, org[4])
    c.hline(22, 24, 13, cha[7])
    c.px(23, 15, kur[0])            # keyhole

    # Bold Golden Circle-and-Four-Diamond Clan Crest (cx=23.5, cy=20.5)
    c.ellipse(23.5, 20.5, 3.6, 3.6, org[4])
    c.ellipse(23.5, 20.5, 2.9, 2.9, cha[7])
    c.ellipse(23.5, 20.5, 2.1, 2.1, kur[1])
    for dx, dy, dc in [
        (23, 19, yel[5]), (24, 19, cha[7]),
        (22, 20, yel[5]), (23, 20, org[5]), (24, 20, org[5]), (25, 20, cha[6]),
        (23, 21, cha[7]), (24, 21, org[4]),
    ]:
        c.px(dx, dy, dc)

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-war-mud (3x2 = 48x32, Class C, decal)
# 전장 꽂힌 부러진 화살·진흙 자국(바닥)
# Walkable churned dark battlefield mud marked with wheel ruts and snapped fletched arrows.
# ---------------------------------------------------------------------------
def make_war_mud() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soil = R["soil"]
    ear = R["earth"]
    wod = R["wood"]
    dwd = R["darkwood"]
    kaw = R["kawara"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    stl = R["steel"]

    # Class C flat walkable floor decal: organic scalloped mud contour, NO box border, NO drop shadow!
    # --- 1) Organic Churned Mud Patch Silhouette (x=2..45, y=2..29) ---
    for y in range(2, 30):
        # Scalloped natural mud patch left/right bounds
        dy_norm = abs(y - 15.5) / 14.0
        inset = int(dy_norm * dy_norm * 9) + ((y * 3) % 2)
        x_left = 2 + inset
        x_right = 45 - inset + ((y + 1) % 2)
        for x in range(x_left, x_right + 1):
            # Calm low-contrast churned wet earth base
            h = (x * 5 + y * 7) % 11
            if x in (x_left, x_right) or y in (2, 29):
                col = soil[2] if (x + y) % 2 == 0 else ear[0]
            elif h in (0, 1):
                col = soil[2]
            elif h == 2:
                col = ear[1]
            elif h in (3, 4):
                col = wod[2]
            else:
                col = soil[1]
            c.px(x, y, col)

    # Extra organic mud splatter lobes around perimeter
    for lx, ly, rx_l, ry_l in [(7, 7, 3.2, 2.0), (40, 8, 3.0, 2.2), (8, 24, 3.5, 2.0), (39, 23, 3.4, 2.2)]:
        c.ellipse(lx, ly, rx_l, ry_l, soil[1])

    # --- 2) Paired Supply-Cart Wheel Ruts Pressed Across the Mud (y~9..11 and y~20..22) ---
    for x in range(5, 43):
        # Gentle S-curve drift across the 48px patch
        curve = 0 if x < 16 else (1 if x < 33 else 2)
        for base_ry in (8, 19):
            ry = base_ry + curve
            # Raised displaced mud ridges flanking each wheel track
            c.px(x, ry - 1, soil[3] if x % 2 == 0 else ear[1])
            # Deep pressed wheel rut trough + transverse wooden rim marks + subtle puddle sheen
            if x % 4 == 0:
                c.px(x, ry, soil[1])        # wooden wheel cleat ridge
                c.px(x, ry + 1, soil[0])
            elif 19 <= x <= 26 and base_ry == 8:
                c.px(x, ry, kaw[1])         # muddy rainwater puddle glint inside upper rut
                c.px(x, ry + 1, soil[0])
            elif 25 <= x <= 31 and base_ry == 19:
                c.px(x, ry, soil[0])
                c.px(x, ry + 1, kaw[1])     # rainwater glint inside lower rut
            else:
                c.px(x, ry, soil[0])
                c.px(x, ry + 1, dwd[2])
            c.px(x, ry + 2, soil[2] if x % 3 != 0 else ear[1])

    # Trampled warhorse hoofprints / ashigaru sandal impressions in center strip (y=13..17)
    for hx, hy in [(13, 14), (21, 15), (29, 14), (36, 16)]:
        c.px(hx, hy, soil[0])
        c.px(hx + 1, hy, soil[0])
        c.px(hx, hy + 1, soil[2])

    # --- 3) Snapped Fletched Battlefield Arrows Planted & Broken in the Mud ---
    # Arrow 1 (upper-left: planted at (13, 12), angled shaft up-left to (8, 7))
    c.px(13, 12, dwd[0])                    # mud puncture shadow
    c.line(12, 11, 9, 8, yel[3])
    c.px(8, 7, whi[4])                      # white feather fletching
    c.px(9, 7, crm[5])
    c.px(8, 8, red[3])                      # crimson feather cock-vane

    # Arrow 2 (center-right: planted at (32, 15), angled shaft up-left to (27, 10))
    c.px(32, 15, dwd[0])
    c.line(31, 14, 28, 11, cha[5])
    c.px(27, 10, crm[5])
    c.px(28, 10, whi[4])
    c.px(27, 11, red[2])

    # Arrow 3 (lower-left: snapped arrow half lying flat across mud rut, x=14..21, y=22..23)
    c.px(14, 22, stl[3])                    # steel arrowhead half-buried in mud
    c.px(15, 22, stl[4])
    c.hline(16, 20, 22, yel[3])             # splintered bamboo shaft
    c.px(21, 23, cha[5])

    # Arrow 4 (lower-right: short snapped feathered tail stub sticking out at (38, 22) -> (40, 18))
    c.px(38, 22, dwd[0])
    c.line(38, 21, 40, 19, yel[3])
    c.px(40, 18, crm[4])
    c.px(41, 18, red[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-war-maku", 4, 3, "Class A", make_war_maku),
    ("se-w01-war-nobo", 3, 4, "Class A", make_war_nobo),
    ("se-w01-war-shld", 4, 2, "Class A", make_war_shld),
    ("se-w01-war-uma", 4, 2, "Class A", make_war_uma),
    ("se-w01-war-map", 4, 2, "Class A", make_war_map),
    ("se-w01-war-braz", 2, 3, "Class A", make_war_braz),
    ("se-w01-war-drum", 3, 2, "Class A", make_war_drum),
    ("se-w01-war-spear", 2, 3, "Class A", make_war_spear),
    ("se-w01-war-box", 3, 2, "Class A", make_war_box),
    ("se-w01-war-mud", 3, 2, "Class C (decal)", make_war_mud),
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
    cell_w, cell_h = 312, 352
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku-Edo se01_castle_dojo_warfare - Batch se01_b03 War Camp, Nobori & Siege Barricades (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 28, 38, 255), outline=(76, 66, 86, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(58, 54, 70, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(108, 96, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 40, 54, 255), outline=(104, 94, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: verify_sprite failed: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
