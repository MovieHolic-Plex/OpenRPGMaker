#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b10.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b10
Title: PC방·만화방·고시원·노래방 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front vertical face, moody CRT/neon glow)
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
# 1. oz-w01-pc-desk — 48x32px (3x2, Class A)
# PC방 모니터 2대·헤드셋 칸막이 좌석 — Partitioned Korean PC-bang gaming desk
# with flickering dual monitors and headsets.
# ---------------------------------------------------------------------------
def make_pc_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    wht = R["white"]

    # Grounded contact shadow beneath booth side legs & footwells
    c.ellipse(23.5, 28.5, 22.0, 2.8, ink[0])
    c.rect(3, 27, 44, 29, kur[0])

    # --- Back & Side Privacy Partition Dividers (y=2..16) ---
    # Outer booth frame
    c.rect(2, 2, 45, 29, ink[0])

    # Back partition top aluminum trim (3/4 top edge y=3)
    c.hline(3, 44, 3, stl[4])
    c.px(3, 3, stl[5])
    c.px(23, 3, stl[5])
    c.px(44, 3, stl[3])

    # Back acoustic partition wall (y=4..15)
    c.rect(3, 4, 22, 15, kur[1])
    c.rect(25, 4, 44, 15, kur[1])
    # Subtle fabric panel grooves & seat-number LED badges (No. 13 & No. 14)
    c.hline(4, 21, 5, kur[2])
    c.hline(26, 43, 5, kur[2])
    # Seat badge 13 (top-left of left bay)
    c.rect(4, 4, 7, 6, nav[1])
    c.px(5, 5, gls[5])
    c.px(6, 5, gls[6])
    # Seat badge 14 (top-left of right bay)
    c.rect(26, 4, 29, 6, nav[1])
    c.px(27, 5, pnk[4])
    c.px(28, 5, pnk[5])
    # Small food-order menu sticker on partition
    c.rect(20, 6, 22, 9, cha[6])
    c.px(21, 7, red[3])
    c.rect(42, 6, 44, 9, wht[4])
    c.px(43, 7, blu[3])

    # Left, Center, and Right 3/4 Side Partition Wings protruding forward (y=3..21)
    for px_x in (3, 23, 44):
        c.vline(px_x, 3, 21, stl[3] if px_x != 44 else stl[2])
    c.vline(24, 3, 21, kur[2])
    c.hline(23, 24, 3, stl[5])

    # --- Dual Widescreen Gaming Monitors (Left: Cyan/Blue Glitch, Right: Magenta/Red Emergency) ---
    # Left Monitor (x=7..19, y=5..13) + stand (x=12..14, y=13..15)
    c.rect(7, 5, 19, 13, ink[0])
    c.hline(7, 19, 5, kur[3])  # 3/4 monitor top edge
    c.rect(8, 6, 18, 12, gls[2])
    # Flickering game HUD + static scanlines
    c.hline(8, 18, 6, gls[5])
    c.hline(8, 15, 8, gls[4])
    c.hline(10, 18, 10, blu[4])
    c.rect(11, 7, 15, 10, gls[3])
    c.hline(12, 14, 8, wht[6])  # eerie bright popup
    c.px(9, 11, grn[4])
    c.px(17, 11, red[4])
    # Monitor neck & V-stand
    c.rect(12, 13, 14, 15, kur[2])
    c.hline(10, 16, 15, stl[3])

    # Right Monitor (x=28..40, y=5..13) + stand (x=33..35, y=13..15)
    c.rect(28, 5, 40, 13, ink[0])
    c.hline(28, 40, 5, kur[3])
    c.rect(29, 6, 39, 12, nav[1])
    # Flickering K-occult crimson/magenta emergency screen & diagonal tear
    c.rect(30, 7, 38, 11, red[1])
    c.hline(29, 39, 7, pnk[4])
    c.hline(31, 37, 9, red[4])
    c.px(33, 9, wht[5])
    c.px(34, 9, cha[7])
    c.line(30, 11, 38, 6, pnk[5])  # CRT/LCD glitch tear
    c.rect(33, 13, 35, 15, kur[2])
    c.hline(31, 37, 15, stl[3])

    # --- Hanging Gaming Headset on Left Partition Hook (x=4..6, y=8..13) ---
    c.px(4, 8, stl[4])  # metal hook
    c.vline(4, 9, 12, kur[3])
    c.vline(6, 9, 12, kur[2])
    c.hline(4, 6, 9, kur[4])  # headband arch
    c.rect(4, 11, 6, 13, kur[1])  # earcups
    c.px(5, 12, red[4])  # glowing red earcup ring

    # --- 3/4 Gaming Desk Tabletop Plane (y=15..20) ---
    c.rect(4, 15, 22, 20, kur[2])
    c.rect(25, 15, 43, 20, kur[2])
    c.hline(4, 22, 15, kur[3])
    c.hline(25, 43, 15, kur[3])
    # Ambient monitor glow cast onto tabletop
    c.hline(8, 18, 16, gls[2])
    c.hline(29, 39, 16, pnk[1])

    # Left Bay Extended Mousepad, RGB Mechanical Keyboard, Mouse & Energy Drink
    c.rect(6, 17, 19, 19, kur[1])
    c.frame(6, 17, 19, 19, red[2])  # red-stitched gaming deskmat
    # Backlit keyboard (x=7..14, y=17..19)
    c.rect(7, 17, 14, 18, kur[0])
    c.px(8, 18, gls[5])
    c.px(9, 18, gls[4])
    c.px(10, 18, pnk[4])
    c.px(11, 18, grn[4])
    c.px(12, 18, cha[7])
    c.px(13, 18, gls[5])
    # Gaming mouse (x=16..17, y=18)
    c.px(16, 18, kur[3])
    c.px(17, 18, gls[5])
    # Tall iced coffee / energy can on right corner of left desk (x=20..21, y=15..18)
    c.rect(20, 16, 21, 18, grn[3])
    c.px(20, 15, stl[5])

    # Right Bay Deskmat, RGB Keyboard, Mouse & Resting Headset
    c.rect(27, 17, 39, 19, kur[1])
    c.frame(27, 17, 39, 19, blu[2])
    # Backlit keyboard (x=28..35, y=17..18)
    c.rect(28, 17, 35, 18, kur[0])
    c.px(29, 18, pnk[4])
    c.px(30, 18, red[4])
    c.px(31, 18, pnk[5])
    c.px(32, 18, blu[4])
    c.px(33, 18, gls[5])
    c.px(34, 18, pnk[4])
    # Mouse
    c.px(37, 18, kur[3])
    c.px(38, 18, pnk[4])
    # Second gaming headset lying flat on right desk corner (x=40..43, y=16..19)
    c.hline(40, 42, 16, kur[4])
    c.rect(40, 17, 41, 19, kur[1])
    c.rect(42, 17, 43, 19, kur[1])
    c.px(40, 18, gls[5])  # cyan LED earcup
    c.px(43, 18, gls[5])

    # Desk Front Bevel Edge with Neon LED Underglow Trim (y=21)
    c.hline(3, 22, 21, gls[4])
    c.px(12, 21, gls[6])
    c.hline(23, 24, 21, stl[4])
    c.hline(25, 44, 21, pnk[3])
    c.px(34, 21, pnk[5])

    # --- Under-Desk Footwells, Leg Panels & RGB Mid-Tower PC Cases (y=22..28) ---
    # Side & center structural leg panels
    c.rect(3, 22, 5, 28, kur[2])
    c.vline(3, 22, 28, kur[3])
    c.rect(23, 22, 24, 28, kur[2])
    c.rect(42, 22, 44, 28, kur[1])

    # Dark recessed footwells
    c.rect(6, 22, 22, 28, ink[0])
    c.rect(25, 22, 41, 28, ink[0])

    # Under-desk PC Tower 1 (x=16..21, y=22..28)
    c.rect(16, 22, 21, 28, kur[1])
    c.vline(16, 22, 28, kur[3])
    c.px(18, 24, gls[5])  # front RGB cooling fan ring
    c.px(19, 24, gls[4])
    c.px(18, 26, gls[4])
    c.px(19, 26, blu[4])
    c.px(17, 23, grn[4])  # power LED
    # Dangling power/headset cord in left footwell
    c.line(8, 22, 11, 26, kur[2])
    c.line(11, 26, 15, 25, kur[1])

    # Under-desk PC Tower 2 (x=36..41, y=22..28)
    c.rect(36, 22, 41, 28, kur[1])
    c.vline(36, 22, 28, kur[3])
    c.px(38, 24, pnk[4])
    c.px(39, 24, red[4])
    c.px(38, 26, red[3])
    c.px(39, 26, pnk[4])
    c.line(27, 22, 30, 26, kur[2])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-pc-cnt — 48x32px (3x2, Class A)
# PC방 선불 무인 정산기·카운터 — PC-cafe counter with credit kiosk,
# instant-ramen stack, and glowing price sign.
# ---------------------------------------------------------------------------
def make_pc_cnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    wht = R["white"]
    flw = R["floorwood"]
    drk = R["darkwood"]

    # Grounded contact shadow
    c.ellipse(24.0, 28.5, 22.0, 2.8, ink[0])
    c.rect(3, 27, 44, 29, kur[0])

    # --- Left: Korean PC-Bang Unmanned Prepaid Kiosk (선불 무인 정산기, x=3..16, y=2..29) ---
    c.rect(3, 2, 16, 29, ink[0])
    # 3/4 Top plane of kiosk cabinet (x=4..15, y=3..5)
    c.rect(4, 3, 15, 5, stl[4])
    c.hline(4, 15, 3, stl[5])
    c.vline(4, 3, 5, stl[5])
    # Illuminated kiosk header lightbox ("선불기" y=6..8)
    c.rect(4, 6, 15, 8, blu[2])
    c.hline(5, 14, 7, gls[6])
    c.px(7, 7, pnk[4])
    c.px(12, 7, gls[5])

    # Kiosk main front bezel (x=4..15, y=9..28)
    c.rect(4, 9, 15, 28, kur[2])
    c.vline(4, 9, 28, stl[3])
    c.vline(15, 9, 28, kur[1])

    # Glowing Touchscreen UI showing hourly rate buttons (x=5..14, y=10..16)
    c.rect(5, 10, 14, 16, nav[1])
    c.hline(6, 13, 11, gls[5])  # top banner
    # 2x2 rate selection tiles on screen (1시간 / 3시간 / 야간 / 회원)
    c.rect(6, 12, 9, 13, blu[4])
    c.rect(10, 12, 13, 13, gls[4])
    c.rect(6, 14, 9, 15, pnk[4])
    c.rect(10, 14, 13, 15, cha[6])
    c.px(7, 12, wht[6])
    c.px(11, 12, wht[6])

    # Bill acceptor, IC card reader & receipt slot (y=18..22)
    c.rect(5, 18, 14, 22, kur[1])
    c.hline(6, 9, 19, grn[4])   # glowing green 10,000-won bill slot
    c.rect(11, 18, 13, 20, stl[4])  # credit card reader
    c.px(12, 19, blu[4])
    c.hline(6, 9, 21, ink[0])   # receipt dispenser mouth
    c.rect(7, 21, 8, 22, wht[5])  # white paper receipt tongue

    # Lower locked steel cash-vault service door (y=23..28)
    c.rect(5, 23, 14, 27, stl[2])
    c.frame(5, 23, 14, 27, kur[1])
    c.px(12, 25, stl[5])  # cylinder lock

    # --- Right: PC-Cafe Service & Snack Counter (x=17..45, y=12..29) ---
    c.rect(17, 12, 45, 29, ink[0])
    # 3/4 Countertop Plane (x=18..44, y=13..17)
    c.rect(18, 13, 44, 17, kur[3])
    c.hline(18, 44, 13, stl[4])
    c.hline(18, 44, 18, stl[5])  # crisp front overhang lip

    # Neon cyan/magenta under-counter LED accent strip (y=19)
    c.hline(18, 31, 19, gls[5])
    c.hline(32, 44, 19, pnk[4])

    # Counter Front Vertical Face (x=18..44, y=20..28)
    c.rect(18, 20, 44, 28, drk[2])
    for vx in range(19, 44, 3):
        c.vline(vx, 20, 28, drk[3])

    # Glass-fronted snack display cubby built into counter front (x=21..35, y=21..27)
    c.rect(21, 21, 35, 27, ink[0])
    c.rect(22, 22, 34, 26, gls[1])
    # Mini chip bags & snack packs visible inside glass shelf
    c.rect(23, 23, 25, 25, red[3])
    c.rect(26, 23, 28, 25, cha[6])
    c.rect(29, 23, 31, 25, grn[3])
    c.rect(32, 23, 33, 25, blu[4])
    c.line(22, 25, 25, 22, gls[5])  # diagonal glass reflection

    # --- Props Arranged on Countertop (y=4..16) ---
    # 1) Stacked Pyramid of Korean Cup-Ramen Bowls on Left of Counter (x=19..28, y=6..15)
    # Bottom row of 3 cup-ramen tubs (y=11..15)
    for cx_r, body_col, band_col in ((19, red[3], kur[1]), (22, blu[4], wht[5]), (25, cha[5], grn[3])):
        c.rect(cx_r, 11, cx_r + 2, 15, ink[0])
        c.hline(cx_r, cx_r + 2, 11, wht[5])  # foil lid rim
        c.rect(cx_r, 12, cx_r + 2, 14, body_col)
        c.hline(cx_r, cx_r + 2, 13, band_col)
    # Second tier of 2 cup-ramen tubs (y=8..11)
    for cx_r, body_col in ((20, red[4]), (24, cha[6])):
        c.rect(cx_r, 8, cx_r + 2, 11, ink[0])
        c.hline(cx_r, cx_r + 2, 8, wht[6])
        c.rect(cx_r, 9, cx_r + 2, 10, body_col)
    # Top apex Shin-Ramyeon cup (x=22..24, y=5..8)
    c.rect(22, 5, 24, 8, ink[0])
    c.hline(22, 24, 5, wht[6])
    c.rect(22, 6, 24, 7, red[4])

    # 2) Counter Staff POS Monitor & Barcode Scanner in Center (x=29..35, y=8..15)
    c.rect(29, 8, 35, 13, ink[0])
    c.hline(29, 35, 8, kur[4])
    c.rect(30, 9, 34, 12, kur[2])
    c.px(32, 10, gls[5])  # rear brand LED dot
    c.rect(31, 13, 33, 15, stl[3])
    # Handheld barcode scanner on stand (x=35..36, y=12..15)
    c.px(36, 12, kur[2])
    c.px(36, 13, red[4])  # laser glow
    c.vline(36, 14, 15, kur[1])

    # 3) Glowing Acrylic LED Price & Menu Signboard on Right (x=37..44, y=4..15)
    c.rect(37, 4, 44, 15, ink[0])
    c.hline(37, 44, 4, stl[4])
    c.rect(38, 5, 43, 14, nav[0])
    # Neon menu header & price rows
    c.hline(39, 42, 6, pnk[4])
    c.px(39, 8, gls[5])
    c.px(40, 8, gls[5])
    c.px(42, 8, cha[7])
    c.px(39, 10, gls[5])
    c.px(40, 10, gls[4])
    c.px(42, 10, cha[7])
    c.px(39, 12, pnk[4])
    c.px(41, 12, wht[5])
    c.px(42, 12, cha[7])
    c.rect(38, 15, 43, 15, stl[4])  # chrome base stand

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-pc-kara — 64x48px (4x3, Class A)
# 노래방 소파·미러볼·반주기 테이블 — Dimly lit Korean noraebang room table
# with songbook, glowing karaoke machine, and sofa.
# ---------------------------------------------------------------------------
def make_pc_kara() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    brk = R["brick"]
    grn = R["green"]
    cha = R["cha"]
    wht = R["white"]

    # Broad grounded contact shadow beneath sofa, glass table, and karaoke rack
    c.ellipse(31.5, 42.5, 29.0, 4.2, ink[0])
    c.rect(5, 36, 59, 43, kur[0])

    # --- Top-Center Hanging Ceiling Disco Mirrorball (x=27..36, y=0..10) ---
    c.vline(31, 0, 2, ink[0])
    c.vline(32, 0, 2, stl[4])
    c.ellipse(31.5, 6.0, 4.6, 4.4, ink[0])
    c.ellipse(31.5, 6.0, 3.6, 3.5, stl[3])
    # Sparkling multicolored faceted mirror tiles on disco ball
    facets = [
        (30, 4, wht[6]),
        (32, 4, gls[5]),
        (29, 5, pnk[4]),
        (31, 5, stl[6]),
        (33, 5, blu[4]),
        (29, 6, gls[6]),
        (31, 6, pnk[5]),
        (33, 6, cha[7]),
        (34, 6, stl[4]),
        (30, 7, blu[5]),
        (32, 7, wht[5]),
        (31, 8, pnk[4]),
        (33, 8, gls[4]),
    ]
    for fx, fy, fcol in facets:
        c.px(fx, fy, fcol)

    # --- Back & L-Wrap Plush Tufted Burgundy Vinyl Noraebang Booth Sofa ---
    # Main back sofa body (x=4..54, y=11..28)
    c.rect(4, 11, 54, 28, ink[0])
    # 3/4 Top padded backrest roll (x=5..53, y=12..14)
    c.rect(5, 12, 53, 14, brk[4])
    c.hline(5, 53, 12, pnk[3])  # ambient neon rim highlight on vinyl crest
    # Colored disco-ball light flecks hitting sofa top
    c.hline(25, 28, 12, gls[5])
    c.hline(34, 37, 12, pnk[4])
    c.px(17, 13, pnk[4])
    c.px(43, 13, gls[4])

    # Diamond-tufted backrest vertical cushion face (x=5..53, y=15..21)
    c.rect(5, 15, 53, 21, red[1])
    for sy in range(16, 21, 2):
        offset = 2 if sy == 18 else 0
        for sx in range(8 + offset, 51, 5):
            c.px(sx, sy, ink[0])        # deep button tuft dimple
            c.px(sx - 1, sy - 1, red[3])  # leather pleat highlight
            c.px(sx + 1, sy - 1, brk[3])
    # Cushion section seams
    for div_x in (17, 30, 42):
        c.vline(div_x, 12, 25, red[0])

    # 3/4 Seat cushions plane (x=13..53, y=22..25)
    c.rect(13, 22, 53, 25, red[2])
    c.hline(13, 53, 22, red[3])
    c.hline(13, 53, 25, red[0])
    # Dark vinyl kickboard base under seat (y=26..27)
    c.rect(13, 26, 53, 27, kur[1])

    # Left Forward-Extending L-Sofa Wing (x=4..14, y=14..39)
    c.rect(4, 14, 14, 39, ink[0])
    # Left outer padded backrest top (x=5..8, y=14..37)
    c.rect(5, 14, 8, 37, brk[4])
    c.vline(5, 14, 37, pnk[3])
    # Left inner seat cushion (x=9..13, y=22..36)
    c.rect(9, 22, 13, 36, red[2])
    c.vline(9, 16, 36, red[1])
    c.hline(9, 13, 29, red[0])  # cushion seam
    # Front vertical end-face of left sofa arm (x=5..13, y=35..38)
    c.rect(5, 35, 13, 38, red[1])
    c.hline(5, 13, 35, brk[3])
    c.hline(5, 13, 38, kur[1])

    # --- Right: Glowing Karaoke Accompaniment Rack (반주기 & 앰프장, x=48..60, y=18..43) ---
    c.rect(48, 18, 60, 43, ink[0])
    # 3/4 Top wooden/metal rack top (x=49..59, y=19..23)
    c.rect(49, 19, 59, 23, kur[2])
    c.hline(49, 59, 19, kur[4])
    # Wireless mic receiver box + twin whip antennas on top of rack
    c.vline(51, 14, 19, stl[4])
    c.vline(58, 14, 19, stl[4])
    c.rect(52, 18, 57, 21, kur[1])
    c.px(53, 20, grn[4])
    c.px(56, 20, red[4])

    # Rack Front Bay: TJ/Kumyoung Glowing Karaoke Machine (반주기, y=24..31)
    c.rect(49, 24, 59, 42, kur[1])
    c.rect(50, 25, 58, 30, nav[0])
    # Bright LED song-number readout ("8319") & neon jog-wheel
    c.hline(51, 54, 26, red[4])
    c.hline(51, 53, 28, gls[5])
    c.rect(56, 26, 57, 28, stl[5])  # metallic shuttle dial
    c.px(55, 29, pnk[4])
    c.px(57, 29, grn[4])

    # Lower Power Amplifier & Equalizer VU Meters (y=32..41)
    c.rect(50, 32, 58, 36, kur[0])
    c.hline(51, 53, 33, grn[4])
    c.hline(54, 55, 33, cha[7])
    c.px(56, 33, red[4])
    c.hline(51, 54, 35, gls[5])
    # Bottom speaker grille mesh (y=37..41)
    c.rect(50, 37, 58, 41, kur[2])
    for gy in (38, 40):
        for gx in range(51, 58, 2):
            c.px(gx, gy, ink[0])

    # --- Center Foreground: Glossy Dark Glass Noraebang Table (x=16..45, y=27..44) ---
    c.rect(16, 27, 45, 39, ink[0])
    # Chrome table rim & 3/4 dark reflective tempered-glass tabletop (x=17..44, y=28..37)
    c.frame(17, 28, 44, 37, stl[4])
    c.hline(17, 44, 28, stl[5])
    c.rect(18, 29, 43, 36, nav[0])
    # Subtle neon disco reflections across dark glass
    c.line(19, 35, 25, 29, gls[2])
    c.line(35, 36, 41, 30, pnk[2])

    # 1) Thick Ring-Bound Korean Noraebang Songbook (노래방 책, x=19..27, y=29..35)
    c.rect(19, 29, 27, 35, ink[0])
    c.rect(20, 30, 23, 34, blu[3])  # open laminated left cover/page
    c.rect(24, 30, 26, 34, wht[5])  # dense white song-index page
    c.vline(23, 30, 34, stl[5])     # silver spiral binder spine
    c.hline(24, 26, 31, cha[6])     # yellow category tab
    c.hline(24, 25, 33, kur[2])     # tiny printed song rows

    # 2) Giant Korean Karaoke Remote Control (왕리모컨, x=29..34, y=31..35)
    c.rect(29, 31, 34, 35, kur[2])
    c.px(30, 32, gls[5])
    c.px(31, 32, gls[5])
    c.px(32, 32, pnk[4])
    c.px(33, 32, cha[7])
    c.px(30, 34, wht[5])
    c.px(31, 34, grn[4])
    c.px(32, 34, wht[5])
    c.px(33, 34, red[4])

    # 3) Two Wireless Microphones & Pink Tambourine + Snack Plate on Right of Table
    # Wireless mic 1 & 2 (x=35..39, y=29..32)
    c.line(35, 31, 37, 29, kur[3])
    c.px(38, 29, red[4])  # red foam mic cover
    c.line(37, 32, 39, 30, kur[3])
    c.px(40, 30, stl[6])  # silver mesh mic head
    # Plastic tambourine (x=39..43, y=33..36)
    c.ellipse_ring(41.0, 34.5, 2.2, 1.6, 0.9, 0.6, pnk[4])
    c.px(39, 34, stl[6])
    c.px(43, 34, stl[6])
    c.px(41, 33, stl[6])
    # Canned drink at back-center of table (x=31..32, y=28..30)
    c.rect(31, 28, 32, 30, cha[6])
    c.px(31, 28, stl[5])

    # Table front chrome apron (y=38) & twin pedestal legs + lower shelf (y=39..44)
    c.hline(17, 44, 38, stl[3])
    c.rect(19, 39, 21, 44, ink[0])
    c.vline(20, 39, 43, stl[3])
    c.rect(40, 39, 42, 44, ink[0])
    c.vline(41, 39, 43, stl[3])
    # Lower magazine/tissue shelf under glass table (x=21..40, y=41..42)
    c.rect(21, 41, 40, 42, kur[2])
    c.rect(28, 39, 32, 41, wht[5])  # white tissue pop-up box on under-shelf
    c.rect(28, 40, 32, 41, blu[3])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-pc-book — 48x48px (3x3, Class A)
# 만화방 천장까지 쌓인 만화책 서가 — Dense wooden comic-cafe bookshelf
# overflowing with colorful numbered paperbacks.
# ---------------------------------------------------------------------------
def make_pc_book() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    flw = R["floorwood"]
    drk = R["darkwood"]
    cha = R["cha"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    pnk = R["pink"]
    grn = R["green"]
    org = R["orange"]
    mapl = R["maple"]
    yel = R["yellow"]

    # Grounded contact shadow beneath bookcase & step-stool
    c.ellipse(24.0, 44.5, 22.0, 2.8, ink[0])
    c.rect(3, 43, 44, 45, drk[0])

    # --- Main Ceiling-Height Wooden Comic Bookcase (x=3..43, y=6..44) ---
    c.rect(3, 6, 43, 44, drk[0])

    # 3/4 Top Wooden Crown Plane (x=4..42, y=7..10)
    c.rect(4, 7, 42, 10, flw[3])
    c.hline(4, 42, 7, flw[4])
    c.vline(4, 7, 10, flw[4])
    c.hline(4, 42, 10, wod[3])

    # --- Overflowing Comic Stacks & Archive Box Piled on Top of Bookcase (y=1..9) ---
    # Left: Tied bundle of horizontal manga stacks (x=6..16, y=3..9)
    c.rect(6, 3, 16, 9, ink[0])
    c.rect(7, 4, 15, 5, wht[4])
    c.hline(7, 15, 4, red[3])
    c.rect(7, 6, 15, 7, yel[4])
    c.hline(7, 15, 6, blu[3])
    c.rect(7, 8, 15, 8, wht[3])
    c.vline(11, 4, 8, cha[7])  # yellow plastic packing twine

    # Center: Brown cardboard archive box ("완결/무협", x=18..30, y=1..9)
    c.rect(18, 1, 30, 9, drk[0])
    c.rect(19, 2, 29, 4, cha[6])  # 3/4 box lid top
    c.hline(19, 29, 2, cha[7])
    c.rect(19, 5, 29, 8, cha[4])  # box front
    c.rect(21, 6, 26, 7, wht[5])  # white handwritten label
    c.px(22, 6, red[3])
    c.px(24, 6, ink[1])

    # Right: Leaning overflow comic stack on top (x=32..40, y=4..9)
    c.rect(32, 4, 40, 9, ink[0])
    c.rect(33, 5, 39, 6, pnk[4])
    c.rect(33, 7, 39, 8, gls[5])

    # --- Bookcase Vertical Side Walls, 2 Inner Dividers & 5 Shelf Planks ---
    # Outer vertical stiles (x=4..5, x=41..42) and inner dividers (x=17, x=29)
    c.rect(4, 11, 5, 43, wod[3])
    c.vline(4, 11, 43, flw[3])
    c.rect(41, 11, 42, 43, wod[2])
    c.vline(17, 11, 43, wod[3])
    c.vline(29, 11, 43, wod[3])

    # 5 Shelf bays: (y=11..16), (y=18..23), (y=25..30), (y=32..37), (y=39..43)
    shelf_planks_y = [17, 24, 31, 38, 44]
    for py in shelf_planks_y:
        c.hline(4, 42, py, flw[2] if py < 44 else wod[1])
        if py < 44:
            # Genre/alphabet shelf tags ("무협", "공포", "순정", "신간") stuck to wooden shelf edge
            c.hline(8, 10, py, wht[5])
            c.px(8, py, red[3])
            c.hline(21, 23, py, cha[7])
            c.hline(34, 36, py, wht[5])
            c.px(34, py, blu[4])

    # Palette of multi-volume Korean rental comic series (spine color, top header color, bottom rental number sticker)
    series_sets = [
        (wht[5], red[3], cha[7]),
        (blu[3], wht[5], wht[5]),
        (red[3], cha[7], wht[5]),
        (yel[4], mapl[4], red[4]),
        (kur[2], red[4], wht[5]),
        (pnk[4], wht[6], cha[7]),
        (gls[4], nav[2], wht[5]),
        (org[4], drk[1], wht[5]),
        (grn[3], cha[7], wht[5]),
        (cha[6], blu[2], red[3]),
    ]

    bays = [(6, 16), (18, 28), (30, 40)]
    tiers = [(11, 16), (18, 23), (25, 30), (32, 37), (39, 43)]

    for t_idx, (ty0, ty1) in enumerate(tiers):
        for b_idx, (bx0, bx1) in enumerate(bays):
            # Dark recessed shelf back-wall shadow
            c.rect(bx0, ty0, bx1, ty1, drk[0])

            # Special storytelling slot: Tier 2, Bay 1 (middle shelf) has a pulled-out gap + leaning volume!
            if t_idx == 2 and b_idx == 1:
                for sx in range(bx0, bx0 + 5):
                    body_c, hdr_c, num_c = series_sets[(sx + t_idx) % len(series_sets)]
                    top_y = ty0 + (1 if sx % 3 == 0 else 0)
                    c.vline(sx, top_y + 1, ty1, body_c)
                    c.px(sx, top_y + 1, hdr_c)
                    c.px(sx, ty1 - 1, num_c)
                # Diagonal leaning manga volume across the gap (x=23..27)
                c.line(23, ty0 + 1, 26, ty1, cha[6])
                c.line(24, ty0 + 1, 27, ty1, red[3])
                c.px(27, ty1 - 1, wht[5])
                continue

            # Pack tight multi-volume comic series across the bay (2-4 volumes per series!)
            x_cur = bx0
            s_seed = t_idx * 3 + b_idx * 2
            while x_cur <= bx1:
                run_len = 3 if (x_cur + t_idx) % 2 == 0 else 2
                body_c, hdr_c, num_c = series_sets[s_seed % len(series_sets)]
                s_seed += 1
                tall_drop = 1 if (s_seed % 3 == 0 and (ty1 - ty0) >= 5) else 0
                for k in range(run_len):
                    if x_cur > bx1:
                        break
                    # Slight shade alternation between adjacent books in the same series so individual volumes read crisply
                    v_col = body_c if k % 2 == 0 else (wht[3] if body_c == wht[5] else body_c)
                    c.vline(x_cur, ty0 + 1 + tall_drop, ty1, v_col)
                    if k % 2 == 1 and body_c != wht[5]:
                        c.px(x_cur, ty0 + 2 + tall_drop, drk[2])  # subtle spine groove
                    c.px(x_cur, ty0 + 1 + tall_drop, hdr_c)
                    # Classic Korean rental shop volume sticker near bottom of spine
                    c.px(x_cur, ty1 - 1, num_c)
                    x_cur += 1

    # --- Foreground Detail: Wooden Step-Stool & Stack of Returned Comics in Front (y=39..46) ---
    # Small stack of 3 returned comics on floor at front-left (x=7..14, y=41..46)
    c.rect(7, 41, 14, 46, ink[0])
    c.rect(8, 42, 13, 43, gls[5])  # top comic cover
    c.px(9, 42, wht[6])
    c.px(11, 42, red[4])
    c.hline(8, 13, 44, wht[4])
    c.hline(8, 13, 45, cha[6])

    # Low wooden comic-shop step-stool at front-right (x=31..42, y=39..46)
    c.rect(31, 39, 42, 46, ink[0])
    c.rect(32, 40, 41, 42, flw[4])  # 3/4 stool top plank
    c.hline(32, 41, 40, flw[5])
    c.hline(32, 41, 43, flw[2])     # front apron
    c.rect(32, 44, 33, 45, wod[2])  # left leg
    c.rect(40, 44, 41, 45, wod[2])  # right leg
    c.rect(34, 44, 39, 45, drk[0])  # under-stool hollow

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-pc-bed — 48x32px (3x2, Class A)
# 고시원 초소형 침대·책상 일체형 방 — Cramped Korean goshiwon single cot
# squeezed beside a tiny study desk and mini-fridge.
# ---------------------------------------------------------------------------
def make_pc_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    drk = R["darkwood"]
    til = R["tile"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    mid = R["midori"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Grounded contact shadow beneath modular cot, study desk & mini-fridge
    c.ellipse(24.0, 28.5, 22.5, 2.6, ink[0])
    c.rect(2, 27, 45, 29, kur[0])

    # --- Left: Cramped Goshiwon Built-in Single Cot with Under-Bed Drawers (x=2..28, y=7..29) ---
    # Wooden headboard on far left (x=2..5, y=7..28)
    c.rect(2, 7, 5, 28, drk[0])
    c.rect(3, 8, 4, 11, flw[4])   # 3/4 top edge of headboard
    c.rect(3, 12, 4, 27, flw[2])
    c.vline(3, 8, 27, flw[3])

    # Cot frame & mattress box (x=5..28, y=11..29)
    c.rect(5, 11, 28, 29, drk[0])

    # 3/4 Mattress Top Surface (x=6..27, y=12..20): faded blue-grey checkered goshiwon sheet
    for my in range(12, 21):
        for mx in range(6, 28):
            chk = ((mx // 2) + (my // 2)) % 2 == 0
            c.px(mx, my, til[5] if chk else til[4])
    c.hline(6, 27, 12, cwh[4])  # mattress top highlight

    # Flattened white pillow against left headboard (x=6..11, y=13..18)
    c.rect(6, 13, 11, 18, cwh[2])
    c.rect(6, 13, 10, 17, wht[5])
    c.hline(7, 9, 14, wht[6])

    # Rumpled olive-green / burgundy goshiwon quilt bunched on right half of bed (x=14..27, y=12..20)
    c.rect(14, 12, 27, 20, mid[2])
    c.rect(15, 13, 26, 19, mid[4])
    # Quilt folds & highlights
    c.line(15, 19, 18, 13, mid[5])
    c.line(19, 20, 22, 13, mid[3])
    c.line(23, 19, 25, 14, mid[5])
    # Open civil-service cram book left face-down on bed sheet (x=11..14, y=16..19)
    c.rect(11, 16, 14, 19, wht[5])
    c.vline(12, 16, 19, red[3])

    # Wooden bed rail & twin under-bed pull-out storage drawers (x=5..27, y=21..28)
    c.hline(5, 27, 21, flw[4])
    c.rect(5, 22, 27, 28, flw[2])
    # Left drawer (x=6..15, y=23..27)
    c.frame(6, 23, 15, 27, wod[1])
    c.hline(9, 12, 24, kur[1])  # recessed drawer pull
    # Right drawer slightly ajar showing blue hoodie sleeve (x=17..26, y=23..27)
    c.frame(17, 23, 26, 27, wod[1])
    c.hline(18, 25, 23, blu[3])
    c.hline(20, 23, 25, kur[1])

    # --- Right: Squeezed-In Tiny Study Desk + Overhead Hutch + Mini-Fridge (x=28..45, y=2..29) ---
    c.rect(28, 2, 45, 29, drk[0])
    # Partition side panel between bed and desk
    c.vline(28, 3, 28, wod[2])
    c.vline(29, 3, 28, flw[3])

    # Overhead Bookshelf Hutch (x=29..44, y=3..11)
    c.rect(29, 3, 44, 5, flw[4])  # 3/4 hutch top plane
    c.hline(29, 44, 3, flw[5])
    # Cram-school thick exam binders & books ("9급 공무원", y=6..10)
    c.rect(30, 6, 43, 10, drk[0])
    exam_spines = [
        (30, blu[3]), (31, blu[4]), (32, wht[5]), (33, red[3]),
        (34, red[4]), (35, cha[6]), (36, wht[4]), (37, gls[4]),
        (38, kur[3]), (39, cha[7]),
    ]
    for sx, scol in exam_spines:
        c.vline(sx, 6, 10, scol)
        c.px(sx, 7, wht[6] if scol != wht[5] else red[3])
    # Small instant coffee jar / alarm clock on right of hutch (x=41..43, y=7..10)
    c.rect(41, 8, 43, 10, gls[5])
    c.hline(41, 43, 7, red[3])
    c.hline(29, 44, 11, flw[3])  # hutch shelf plank

    # Back wall strip with gooseneck LED desk lamp & wall outlet (y=12..14)
    c.rect(30, 12, 43, 14, wod[2])
    c.px(42, 10, stl[5])  # lamp shade peeking down
    c.vline(43, 10, 14, stl[4])
    c.px(41, 11, cha[7])  # warm bulb glow

    # Tiny Study Desk 3/4 Tabletop (x=29..44, y=14..17)
    c.rect(29, 14, 44, 17, flw[3])
    c.hline(29, 44, 14, flw[4])
    c.hline(29, 44, 18, flw[2])
    # Open compact study laptop on desk (x=31..37, y=12..16)
    c.rect(31, 12, 36, 15, kur[1])
    c.rect(32, 13, 35, 14, gls[5])  # glowing lecture screen
    c.hline(31, 36, 16, stl[4])     # laptop keyboard base
    # Yellow memo pad & mug (x=39..41, y=15..16)
    c.rect(39, 15, 40, 16, cha[7])
    c.px(42, 15, wht[6])

    # Under-Desk Left Narrow Leg Cavity with Blue Plastic Slippers (x=30..35, y=19..28)
    c.rect(30, 19, 35, 28, ink[0])
    c.rect(31, 26, 32, 28, blu[4])  # left slipper
    c.rect(33, 26, 34, 28, blu[3])  # right slipper

    # Under-Desk Right Squeezed White Cube Mini-Fridge (소형 냉장고, x=36..44, y=19..28)
    c.rect(36, 19, 44, 28, ink[0])
    c.rect(37, 19, 43, 27, cwh[4])
    c.hline(37, 43, 19, wht[6])     # fridge top bevel
    c.vline(37, 19, 27, wht[5])
    c.vline(43, 19, 27, cwh[2])     # right door edge shade
    c.hline(38, 40, 20, cwh[1])     # recessed pocket handle
    c.px(42, 21, blu[4])            # energy-efficiency blue sticker

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-pc-chair — 32x32px (2x2, Class A)
# 넘어진 빨간 게이밍 의자·키보드 — Black-and-red racing-style PC-bang swivel
# chair beside scattered energy cans.
# ---------------------------------------------------------------------------
def make_pc_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    brk = R["brick"]
    gls = R["glass"]
    pnk = R["pink"]
    grn = R["green"]
    blu = R["blue"]
    cha = R["cha"]
    wht = R["white"]

    # Grounded contact shadow beneath toppled racing chair, keyboard & cans
    c.ellipse(16.5, 22.5, 13.5, 6.0, ink[0])
    c.ellipse(11.5, 27.0, 9.0, 2.5, kur[0])

    # --- Left: Tilted 5-Star Swivel Caster Base & Gas Cylinder (x=2..14, y=11..24) ---
    # 5 radiating black nylon legs tilted sideways on floor
    spokes = [
        (7, 17, 3, 12),   # upper-left spoke
        (7, 17, 10, 11),  # upper spoke
        (7, 17, 2, 19),   # mid-left spoke
        (7, 17, 5, 23),   # lower-left spoke
        (7, 17, 11, 22),  # lower-right spoke
    ]
    for x0, y0, x1, y1 in spokes:
        c.line(x0, y0, x1, y1, ink[0])
        c.line(x0, y0 - 1, x1, y1 - 1, kur[2])
        # Twin caster wheel at tip with red sport hub
        c.rect(x1 - 1, y1 - 1, x1 + 1, y1 + 1, kur[0])
        c.px(x1, y1, red[3])

    # Center hub & horizontal chrome hydraulic gas-lift piston pointing right into seat bottom
    c.rect(6, 16, 8, 18, kur[3])
    c.rect(9, 16, 13, 18, ink[0])
    c.hline(9, 13, 17, stl[5])

    # --- Center-Right: Toppled Black-and-Red Racing Gaming Chair Body (x=11..29, y=5..23) ---
    # Bucket Seat Cushion tilted on its side (x=11..19, y=12..22)
    c.ellipse(15.5, 17.0, 4.8, 5.4, ink[0])
    c.ellipse(15.5, 17.0, 3.8, 4.4, kur[1])
    # Red racing side bolsters framing black seat pad
    c.hline(12, 18, 13, red[4])
    c.hline(12, 18, 14, red[3])
    c.hline(13, 18, 20, red[2])
    c.rect(13, 15, 18, 19, kur[2])
    # Top & bottom 4D black armrests sticking out
    c.rect(13, 9, 18, 11, ink[0])
    c.hline(14, 17, 10, kur[4])
    c.rect(14, 21, 19, 23, ink[0])
    c.hline(15, 18, 22, kur[3])

    # Tall Winged Racing Backrest Sprawled Diagonally Upper-Right (x=17..30, y=5..20)
    c.ellipse(23.5, 13.0, 6.6, 6.8, ink[0])
    c.ellipse(23.5, 13.0, 5.6, 5.8, red[2])
    # Bright red upper-left 3/4 bolster wing highlight
    c.ellipse(22.5, 10.0, 4.4, 2.5, red[4])
    c.hline(20, 26, 8, red[5])
    # Quilted black carbon-leather center spine panel
    c.rect(19, 11, 27, 16, kur[1])
    c.hline(20, 26, 12, kur[2])
    c.hline(20, 25, 14, kur[2])
    # Red lumbar cushion & red headrest neck pillow
    c.rect(18, 12, 20, 15, red[3])
    c.px(19, 13, red[4])
    c.rect(25, 11, 27, 15, red[4])
    c.px(26, 12, wht[5])  # embroidered white racing logo dot
    # Twin racing harness pass-through grommet holes near headrest
    c.px(24, 11, ink[0])
    c.px(24, 15, ink[0])
    # Lower red bolster shadow
    c.hline(20, 27, 17, red[1])

    # --- Foreground: Knocked-Off RGB Mechanical Keyboard & Scattered Energy Cans (y=23..30) ---
    # Snaking detached black USB keyboard cord
    c.line(2, 25, 5, 27, kur[1])
    c.px(2, 25, stl[5])  # silver USB-A plug tip

    # Angled fallen TKL mechanical keyboard (x=5..17, y=24..29)
    c.rect(5, 24, 17, 29, ink[0])
    c.rect(6, 25, 16, 28, kur[2])
    c.hline(6, 16, 25, kur[3])  # top bevel
    # Glowing RGB keycap rows
    for kx, kcol in (
        (7, red[4]), (8, red[3]), (9, cha[7]), (10, grn[4]), (11, gls[5]),
        (12, gls[5]), (13, blu[4]), (14, pnk[4]), (15, red[4]),
    ):
        c.px(kx, 26, kcol)
        c.px(kx, 27, kur[0] if kx % 2 == 0 else kcol)

    # Scattered Energy Can 1: Black/Neon-Green claw energy can (x=20..24, y=25..28)
    c.rect(20, 25, 24, 28, ink[0])
    c.rect(21, 26, 23, 27, kur[1])
    c.px(22, 26, grn[5])  # neon green claw mark
    c.px(23, 26, stl[5])  # aluminum rim

    # Scattered Energy Can 2: Blue/Gold Korean Hot6 energy can (x=25..29, y=22..25)
    c.rect(25, 22, 29, 25, ink[0])
    c.rect(26, 23, 28, 24, blu[3])
    c.px(27, 23, cha[7])  # fiery phoenix emblem
    c.px(26, 23, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-pc-mic — 16x32px (1x2, Class A)
# 노래방 스탠드 마이크·탬버린 거치대 — Chrome microphone stand with foam cover
# beside a colorful plastic tambourine.
# ---------------------------------------------------------------------------
def make_pc_mic() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]
    grn = R["green"]
    gls = R["glass"]

    # Grounded contact shadow beneath round iron base
    c.ellipse(7.5, 28.5, 6.2, 2.3, ink[0])

    # Coiled black XLR microphone cable looping beside base (x=2..13, y=26..30)
    c.line(2, 28, 5, 30, kur[0])
    c.line(5, 30, 11, 30, kur[1])
    c.line(11, 30, 13, 28, kur[0])
    c.px(3, 28, kur[3])

    # Heavy Weighted Round Cast-Iron Base (cx=7.5, cy=27.0, rx=4.8, ry=2.0)
    c.ellipse(7.5, 27.0, 4.8, 2.1, ink[0])
    c.ellipse(7.5, 26.8, 3.8, 1.4, kur[2])
    c.hline(5, 8, 26, kur[4])  # 3/4 top rim sheen
    c.rect(6, 24, 9, 26, ink[0])
    c.rect(7, 24, 8, 26, stl[3])  # base collar nut

    # Vertical Chrome Telescopic Stand Pole (x=7..8, y=7..24)
    for y in range(7, 25):
        c.px(6, y, ink[0])
        c.px(7, y, stl[5])  # bright chrome left highlight
        c.px(8, y, stl[3])  # right cylinder shade
        c.px(9, y, ink[0])

    # Black height-adjustment clutch collar at y=14..15 & y=21
    c.rect(6, 14, 9, 15, kur[1])
    c.px(7, 14, kur[3])
    c.rect(6, 21, 9, 21, kur[1])

    # --- Mid-Stand Rack Hook + Colorful Plastic Noraebang Tambourine (x=5..14, y=14..22) ---
    # Wire holder hook extending right at y=15
    c.hline(9, 11, 15, stl[4])
    # Molded vibrant pink/magenta crescent tambourine hanging on hook (cx=10.5, cy=18.5)
    c.ellipse(10.5, 18.5, 3.8, 3.8, ink[0])
    c.ellipse_ring(10.5, 18.5, 3.0, 3.0, 1.4, 1.4, pnk[4])
    c.px(9, 16, pnk[5])
    c.px(10, 16, pnk[5])
    # Dark hollow center of tambourine showing pole/background cleanly
    c.px(10, 18, ink[0])
    c.px(11, 18, ink[0])
    c.px(10, 19, ink[0])
    # Glinting silver metal jingle pairs around tambourine frame
    for jx, jy in ((12, 16), (13, 18), (12, 21), (9, 21)):
        c.px(jx, jy, stl[6])
    # Yellow grip handle at top of tambourine
    c.hline(9, 11, 16, cha[7])

    # --- Top Swivel Boom Clamp & Microphone with Hygienic Red Foam Windscreen (y=1..9) ---
    # Swivel mic clip at top of pole (x=6..9, y=6..8)
    c.rect(6, 6, 9, 8, kur[1])
    c.px(7, 7, stl[4])

    # Angled dark wireless/corded vocal microphone body (x=3..11, y=2..8)
    c.rect(3, 5, 7, 8, ink[0])
    c.rect(4, 6, 7, 7, kur[2])
    c.px(5, 6, kur[4])
    c.px(6, 6, grn[4])  # tiny green ON indicator LED
    # Chrome collar ring between mic body and foam head
    c.vline(8, 4, 7, stl[6])

    # Puffy Bright Red/Pink Disposable Noraebang Hygienic Sponge Cover (마이크 커버, x=8..13, y=1..6)
    c.ellipse(10.5, 4.0, 3.0, 2.6, ink[0])
    c.ellipse(10.5, 4.0, 2.1, 1.8, red[3])
    c.px(9, 3, red[4])
    c.px(10, 3, red[5])  # top-left bright sponge highlight
    c.px(11, 3, pnk[4])
    c.px(10, 4, red[4])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-pc-ramen — 32x32px (2x2, Class A)
# PC방 라면 조리기·음료 컵 디스펜서 — Self-serve instant noodle induction
# cooker station with stacked paper bowls.
# ---------------------------------------------------------------------------
def make_pc_ramen() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    grn = R["green"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Grounded contact shadow beneath self-serve station cabinet
    c.ellipse(15.5, 28.5, 13.8, 2.6, ink[0])
    c.rect(3, 27, 28, 29, kur[0])

    # --- Lower Self-Serve Stainless & Dark Cabinet Counter (x=2..29, y=12..29) ---
    c.rect(2, 12, 29, 29, ink[0])
    # 3/4 Brushed Stainless Countertop Plane (x=3..28, y=13..16)
    c.rect(3, 13, 28, 16, stl[4])
    c.hline(3, 28, 13, stl[5])
    c.hline(3, 28, 17, stl[6])  # bright stainless front lip

    # Cabinet Front Face (x=3..28, y=18..28)
    c.rect(3, 18, 28, 28, kur[2])
    c.vline(16, 18, 28, ink[0])  # cabinet door divider

    # Left bay: Wooden chopsticks & napkin cubby slot + lower door (x=4..15, y=19..27)
    c.rect(4, 19, 15, 22, ink[0])
    c.rect(5, 20, 9, 21, cha[6])   # bundled wooden chopsticks
    c.hline(5, 9, 20, cha[7])
    c.rect(11, 20, 14, 21, wht[5])  # white paper napkins
    c.rect(4, 23, 15, 27, kur[1])
    c.hline(8, 11, 24, stl[4])

    # Right bay: Bowl waste drop-chute flap ("퇴식구/휴지통", x=17..27, y=19..27)
    c.rect(17, 19, 27, 27, kur[1])
    c.rect(18, 20, 26, 23, stl[2])  # stainless swing waste flap
    c.hline(19, 25, 21, stl[4])
    c.px(22, 25, red[3])            # recycling sticker

    # --- Left on Countertop: Korean Automatic Induction Ramyeon Cooker (x=4..16, y=4..16) ---
    c.rect(4, 4, 16, 15, ink[0])
    # 3/4 Top head of Hauscook/PC-bang ramyeon machine (x=5..15, y=5..7)
    c.rect(5, 5, 15, 7, kur[2])
    c.hline(5, 15, 5, stl[4])
    # Glowing orange/red LED countdown timer ("02:15") & water/cook buttons
    c.rect(6, 6, 9, 7, kur[0])
    c.px(6, 6, red[4])
    c.px(7, 6, cha[7])
    c.px(8, 6, red[4])
    c.px(11, 6, grn[4])  # start button
    c.px(13, 6, blu[4])  # water button

    # Recessed water-nozzle spine & induction plate base (x=5..15, y=8..14)
    c.rect(5, 8, 15, 14, stl[2])
    c.rect(9, 8, 11, 9, stl[5])  # overhead hot-water spout
    c.px(10, 9, gls[6])          # hot water droplet

    # White Foil-Lined Paper Ramyeon Bowl Simmering on Glowing Red Induction Ring (x=6..14, y=10..15)
    c.hline(6, 14, 14, red[4])   # glowing red induction heating halo under bowl
    c.rect(6, 10, 14, 13, wht[5])
    c.hline(6, 14, 10, wht[6])
    # Spicy bubbling red Shin-ramyeon broth, golden noodles & green scallions visible in 3/4 bowl top!
    c.rect(7, 10, 13, 11, red[3])
    c.px(8, 10, cha[7])   # curly yellow noodles
    c.px(9, 11, cha[6])
    c.px(11, 10, cha[7])
    c.px(10, 10, grn[4])  # chopped green onion
    c.px(12, 11, red[4])
    # Tiny wisp of hot steam above bowl (y=3, x=9,11 — strictly opaque crisp pixel wisps or on machine face)
    c.px(8, 8, cwh[5])
    c.px(12, 8, cwh[4])

    # --- Center-Right: Tall Nested Stack of Paper Ramyeon Bowls (x=17..22, y=6..15) ---
    c.rect(17, 6, 22, 15, ink[0])
    for by in range(7, 15):
        # Alternating white rim & subtle red band for stacked paper bowls
        if by % 2 == 1:
            c.hline(18, 21, by, wht[6])
        else:
            c.hline(18, 21, by, red[3] if by in (8, 12) else cwh[3])
    c.hline(18, 21, 7, wht[5])  # top upside-down bowl dome

    # --- Far-Right: Vertical Smoked-Acrylic Beverage Cup Dispenser Tube (x=23..28, y=2..15) ---
    c.rect(23, 2, 28, 15, ink[0])
    # Top stainless cap (y=3)
    c.hline(24, 27, 3, stl[5])
    # Translucent cyan-tinted dispenser cylinder showing stacked white cups inside (y=4..13)
    for cy in range(4, 14):
        c.px(24, cy, gls[4])
        c.px(25, cy, wht[5] if cy % 2 == 0 else gls[3])
        c.px(26, cy, cwh[4] if cy % 2 == 0 else gls[2])
        c.px(27, cy, gls[1])
    # Bottom stainless pull-collar & mounting base (y=14..15)
    c.rect(24, 14, 27, 15, stl[4])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-pc-sign — 32x32px (2x2, Class A)
# 노래방·PC방 깜빡이는 실내 네온 간판 — Compact flickering magenta-and-blue
# indoor Korean room signboard.
# ---------------------------------------------------------------------------
def make_pc_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    cha = R["cha"]
    wht = R["white"]

    # Grounded contact shadow + subtle colored neon reflection on base shadow
    c.ellipse(15.5, 28.5, 13.0, 2.5, ink[0])
    c.hline(6, 14, 29, blu[0])
    c.hline(16, 24, 29, red[0])

    # --- Heavy Indoor Steel Pedestal Feet & Power Transformer Brick (y=24..29) ---
    # Left & Right weighted steel T-feet
    for fx in (5, 22):
        c.rect(fx, 25, fx + 4, 29, ink[0])
        c.hline(fx + 1, fx + 3, 26, stl[4])  # 3/4 top foot bevel
        c.hline(fx + 1, fx + 3, 27, kur[2])
        c.hline(fx + 1, fx + 3, 28, kur[1])
    # Crossbar & black power adapter brick + cord on floor (x=10..29, y=26..29)
    c.rect(9, 25, 22, 27, kur[1])
    c.rect(26, 27, 29, 29, ink[0])
    c.rect(27, 27, 28, 28, kur[2])
    c.px(27, 27, red[4])  # adapter power LED

    # --- Compact Indoor Freestanding Neon Lightbox Cabinet (x=3..28, y=3..25) ---
    c.rect(3, 3, 28, 25, ink[0])

    # 3/4 Top Metal Housing Plane (x=4..27, y=4..6)
    c.rect(4, 4, 27, 6, kur[3])
    c.hline(4, 27, 4, stl[4])
    c.vline(4, 4, 6, stl[4])
    # Top mounting eye-bolts & corner rivets
    c.px(7, 3, stl[5])
    c.px(24, 3, stl[5])
    c.px(5, 5, kur[1])
    c.px(26, 5, kur[1])

    # Front Metallic Bezel & Deep Midnight Acrylic Neon Backing (x=4..27, y=7..24)
    c.hline(4, 27, 7, stl[3])
    c.rect(4, 8, 27, 24, nav[0])
    c.vline(4, 8, 24, kur[2])
    c.vline(27, 8, 24, kur[1])
    c.hline(4, 27, 24, kur[2])

    # Outer Dual-Color Neon Border Tube (x=5..26, y=8..23)
    # Top/Left active bright electric blue-cyan neon tube
    c.hline(5, 19, 8, gls[5])
    c.vline(5, 8, 15, gls[5])
    c.px(6, 8, wht[6])
    # Top-Right section flickering / dying out (dark burnt-out glass tube!)
    c.hline(20, 26, 8, kur[2])
    c.vline(26, 8, 14, kur[2])
    c.px(20, 8, cha[7])  # loose spark point at flicker break!
    # Bottom/Right active vivid magenta-pink neon tube
    c.vline(5, 16, 23, pnk[4])
    c.vline(26, 15, 23, pnk[4])
    c.hline(5, 26, 23, pnk[4])
    c.px(15, 23, pnk[5])

    # --- Upper Tier (y=10..15): Electric Cyan-Blue "PC" + Monitor Icon ---
    # Soft blue glow halo behind letters
    c.rect(7, 10, 17, 14, blu[1])
    # Crisp pixel "P" (x=7..10, y=10..14)
    c.vline(7, 10, 14, gls[6])
    c.hline(7, 9, 10, gls[6])
    c.hline(7, 9, 12, gls[5])
    c.px(10, 11, gls[6])
    # Crisp pixel "C" (x=12..15, y=10..14)
    c.vline(12, 11, 13, gls[6])
    c.hline(13, 15, 10, gls[6])
    c.hline(13, 15, 14, gls[5])
    # Flickering mini CRT/headset neon glyph on right (x=19..24, y=10..14)
    c.frame(19, 10, 24, 13, blu[3])  # dimmed flickering blue icon
    c.hline(20, 23, 14, blu[2])
    c.px(21, 11, gls[5])

    # Center horizontal neon divider bar (y=16)
    c.hline(7, 24, 16, nav[2])

    # --- Lower Tier (y=17..22): Glowing Magenta-Pink Korean "노래" / Music Note + "24" ---
    # Soft crimson-magenta halo
    c.rect(7, 18, 24, 21, red[0])
    # Eighth-note neon icon "♪" (x=7..10, y=18..21)
    c.rect(7, 20, 8, 21, pnk[5])
    c.vline(8, 18, 21, pnk[5])
    c.hline(8, 10, 18, wht[6])
    c.px(10, 19, pnk[4])
    # Compact pixel Hangul "노래" neon strokes (x=12..19, y=18..21)
    # "노" (x=12..15)
    c.vline(12, 18, 19, pnk[5])
    c.hline(12, 14, 19, pnk[5])
    c.px(13, 20, pnk[4])
    c.hline(12, 15, 21, pnk[5])
    # "래" (x=17..20)
    c.hline(17, 18, 18, pnk[5])
    c.px(17, 19, pnk[4])
    c.hline(17, 18, 20, pnk[5])
    c.vline(19, 18, 21, pnk[4])
    c.vline(20, 18, 21, wht[6])
    # Warm amber-gold "24" neon badge on bottom-right (x=22..24, y=18..21)
    c.px(22, 18, cha[7])
    c.px(23, 19, cha[6])
    c.px(22, 20, cha[7])
    c.vline(24, 18, 21, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-pc-flr — 48x32px (3x2, Class C, decal)
# PC방 밟힌 전선·엎질러진 컵 바닥(바닥) — Walkable dark patterned cafe carpet
# with spilled soda cup and tangled mouse cord.
# ---------------------------------------------------------------------------
def make_pc_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    nav = R["navy"]
    kaw = R["kawara"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    tel = R["teal"]
    cha = R["cha"]
    drk = R["darkwood"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # --- Walkable Flat Dark Patterned Commercial PC-Bang Carpet Mat (NO drop shadow!) ---
    # Irregular scuffed/frayed perimeter (x=2..45, y=2..29) so it sits flush on indoor floor
    for y in range(2, 30):
        for x in range(2, 46):
            # Organic notched corners & frayed border cutoffs
            if (x + y < 7) or (x + (31 - y) < 7) or ((47 - x) + y < 7) or ((47 - x) + (31 - y) < 7):
                continue
            if y == 2 and (x % 5 == 0):
                continue
            if y == 29 and (x % 4 == 1):
                continue
            if x == 2 and (y % 4 == 0):
                continue
            if x == 45 and (y % 5 == 2):
                continue

            # Classic Korean dark arcade/PC-bang carpet tile weave (16x16 carpet squares with subtle neon-thread flecks)
            tile_alt = ((x // 12) + (y // 10)) % 2 == 0
            base = nav[0] if tile_alt else kur[1]
            if (x + y) % 4 == 0:
                base = kaw[1] if tile_alt else kur[2]
            # Woven arcade carpet micro-flecks (muted burgundy & teal geometric dots)
            if x % 6 == 2 and y % 5 == 1:
                base = red[1]
            elif x % 7 == 4 and y % 6 == 3:
                base = tel[1]
            c.px(x, y, base)

    # Carpet tile seam lines & dusty shoe scuff tracks across walkable middle
    c.hline(4, 43, 15, kur[0])
    c.vline(23, 3, 28, kur[0])
    # Muddy/dusty shoe tread scuffs
    for sx, sy in ((8, 19), (9, 19), (10, 20), (31, 8), (32, 8), (33, 9)):
        c.px(sx, sy, kur[3])

    # --- Peeling Yellow/Black Floor Cable-Tape Strip & Bundled LAN/Power Cords (y=8..13) ---
    # Blue Cat-6 LAN cable & grey power cord running across carpet
    c.hline(3, 44, 10, blu[3])
    c.hline(3, 44, 11, kur[0])
    # Diagonal hazard gaffer tape strip holding cables down in center (x=8..35, y=9..12)
    for ty in range(9, 13):
        for tx in range(8, 35):
            stripe = ((tx + ty) // 2) % 2 == 0
            c.px(tx, ty, cha[6] if stripe else kur[1])
    # Curled/peeled torn tape end on right (x=35..37, y=8..11)
    c.px(35, 9, cha[7])
    c.px(36, 8, cha[5])
    c.px(35, 10, cha[4])

    # --- Tangled Braided Gaming Mouse Cord & Broken Overturned Mouse (x=22..42, y=12..25) ---
    # Looping tangled mouse cord snaking across right side of carpet
    c.line(25, 12, 29, 17, kur[0])
    c.line(29, 17, 35, 15, kur[2])
    c.line(35, 15, 39, 19, kur[0])
    c.line(39, 19, 33, 22, kur[1])
    c.line(33, 22, 37, 23, kur[0])
    # Loose unplugged USB connector branch
    c.line(29, 17, 26, 20, kur[1])
    c.px(25, 21, stl[5])  # silver USB plug on floor
    # Overturned gaming mouse at end of cord (x=37..41, y=21..24)
    c.rect(37, 21, 41, 24, ink[0])
    c.rect(38, 22, 40, 23, kur[2])
    c.px(39, 22, red[4])  # exposed glowing red optical sensor dot!

    # --- Spilled Soda Cup, Sticky Dark Cola Puddle & Melting Ice Cubes (x=9..30, y=16..27) ---
    # Spreading sticky dark cola puddle on carpet (x=15..27, y=17..26)
    c.ellipse(21.0, 21.5, 6.2, 4.0, drk[0])
    c.ellipse(21.5, 21.5, 4.8, 3.0, drk[1])
    c.ellipse(20.5, 21.0, 3.0, 1.8, cha[1])
    # Wet cola specular highlights reflecting overhead neon
    c.hline(18, 20, 20, gls[4])
    c.px(22, 22, pnk[3])
    # Three tiny translucent half-melted ice cubes sitting in spilled soda
    for ix, iy in ((18, 22), (23, 20), (25, 23)):
        c.px(ix, iy, gls[6])
        c.px(ix + 1, iy, gls[4])

    # Toppled White-and-Red PC-Bang Paper/Plastic Soda Cup on its Side (x=9..16, y=17..22)
    c.rect(9, 18, 15, 22, ink[0])
    c.rect(10, 19, 14, 21, wht[5])
    c.hline(10, 14, 19, wht[6])
    c.vline(12, 19, 21, red[3])  # classic red cup stripe
    c.vline(13, 19, 21, red[4])
    # Popped-off translucent plastic lid & bent pink drinking straw
    c.vline(15, 18, 22, cwh[4])
    c.line(15, 20, 19, 18, pnk[4])

    # Damp crumpled paper napkin dropped near puddle edge (x=27..30, y=24..26)
    c.rect(27, 24, 30, 26, cwh[2])
    c.px(28, 24, wht[5])
    c.px(29, 25, cwh[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-pc-desk", 3, 2, "Class A", make_pc_desk),
    ("oz-w01-pc-cnt", 3, 2, "Class A", make_pc_cnt),
    ("oz-w01-pc-kara", 4, 3, "Class A", make_pc_kara),
    ("oz-w01-pc-book", 3, 3, "Class A", make_pc_book),
    ("oz-w01-pc-bed", 3, 2, "Class A", make_pc_bed),
    ("oz-w01-pc-chair", 2, 2, "Class A", make_pc_chair),
    ("oz-w01-pc-mic", 1, 2, "Class A", make_pc_mic),
    ("oz-w01-pc-ramen", 2, 2, "Class A", make_pc_ramen),
    ("oz-w01-pc-sign", 2, 2, "Class A", make_pc_sign),
    ("oz-w01-pc-flr", 3, 2, "Class C (decal)", make_pc_flr),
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
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b10 PC-Bang/Comic/Goshiwon/Noraebang (4x QA + 1x | occult-zombie.json)",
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
