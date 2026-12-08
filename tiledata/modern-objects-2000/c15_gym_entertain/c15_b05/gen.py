#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c15_b05 (PC방·코인노래방·보드게임카페 10종)
Blank-slate 1-Pass pixel-art generator for object-gen-v2 (Carbon Medium).

Enforces:
- 100% locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Strict binary alpha: 0 or 255 (av=0)
- Zero #000000 pixels (0px), material-colored soft contours
- Form-Class A/B/C 3/4 orthographic physical depth (no 1pt trapezoid, no iso side face)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, cols in data["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in cols]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            assert (r, g, b) != (0, 0, 0), f"Pure black found in ramp {name}"
            allowed.add((r, g, b))
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked integer pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Inclusive filled rectangle [x0..x1] x [y0..y1]."""
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)


def verify_image(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    assert img.size == (expected_w, expected_h), f"{sprite_id}: size {img.size} != {(expected_w, expected_h)}"
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{sprite_id}: binary alpha violation at ({x},{y}) a={a}"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{sprite_id}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{sprite_id}: palette violation {(r,g,b)} at ({x},{y})"


# ---------------------------------------------------------------------------
# 1. mo2k-c15-pcbang-seat-2p (64x32, 4x2, Class B)
#    한국 PC방 게이밍 좌석 2연석(RGB)
# ---------------------------------------------------------------------------
def gen_pcbang_seat_2p() -> Image.Image:
    c = Canvas(64, 32)
    ku = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    pk = P["pink"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    gr = P["green"]
    wh = P["white"]
    gl = P["glass"]
    wd = P["darkwood"]
    cd = P["cedar"]

    # Ground contact shadow (top-left light -> bottom-right shadow)
    c.rect(3, 29, 62, 30, P["asphalt"][0])
    c.hline(5, 61, 31, P["asphalt"][0])

    # Back acoustic/partition board across both booths (x=2..61, y=6..28)
    c.box(2, 6, 61, 28, ku[1], ku[0])
    c.hline(3, 60, 7, ku[2])

    # Deep 3/4 carbon-walnut desk slab: y=11..18 (8px deep!), front RGB trim y=19, eave y=20
    c.rect(3, 11, 60, 18, ku[2])
    for y in range(12, 18):
        c.hline(4, 59, y, ku[3] if y < 14 else ku[2])
    c.hline(3, 60, 11, ku[0])
    # Front bullnose desk edge with glowing dual-zone RGB LED strip!
    c.hline(3, 60, 19, ku[4])
    for x in range(4, 30):
        c.set(x, 19, tl[4] if (x % 5 != 0) else pk[4])
    for x in range(33, 59):
        c.set(x, 19, pk[4] if (x % 5 != 0) else tl[4])
    c.hline(3, 60, 20, ku[0])  # under-desk eave shadow

    # Under-desk recessed knee wells + steel footrest bars
    c.rect(4, 21, 29, 28, P["asphalt"][0])
    c.rect(33, 21, 59, 28, P["asphalt"][0])
    c.hline(5, 22, 26, st[2])
    c.hline(34, 51, 26, st[2])

    # Side & center booth privacy dividers (vertical straight sides, 3px top depth)
    for px0 in (2, 31, 60):
        c.rect(px0, 5, px0 + 1, 29, ku[1])
        c.rect(px0, 5, px0 + 1, 7, ku[3])
        c.set(px0, 5, ku[0])
        c.vline(px0, 8, 29, ku[0])
        c.vline(px0 + 1, 9, 18, tl[3] if px0 != 31 else pk[3])

    # Mid-tower RGB Tempered-Glass Gaming PCs under right side of each booth
    for tx in (23, 52):
        c.box(tx, 20, tx + 6, 29, ku[1], ku[0])
        c.hline(tx + 1, tx + 5, 20, ku[3])
        c.rect(tx + 1, 21, tx + 4, 28, gl[0])
        c.rect(tx + 2, 22, tx + 3, 23, tl[4] if tx == 23 else pk[4])
        c.set(tx + 2, 22, wh[6])
        c.rect(tx + 2, 25, tx + 3, 26, pk[4] if tx == 23 else gr[4])
        c.set(tx + 2, 25, wh[6])
        c.vline(tx + 5, 22, 27, tl[4])

    # Class B Upper Monitors: Slim 1px bezel curved 32" monitors (NO 5px brick forehead!)
    # Monitor 1 (Booth 17: MOBA / LoL Summoner's Rift) — x=5..22, y=2..11
    c.rect(12, 11, 15, 13, st[2])
    c.hline(10, 17, 13, st[3])
    c.box(5, 2, 22, 11, gl[1], ku[0])
    c.hline(8, 19, 2, ku[1])
    c.rect(6, 3, 21, 10, P["foliage"][2])
    c.line(7, 3, 19, 10, tl[4])
    c.line(8, 3, 20, 10, gl[4])
    c.line(7, 9, 19, 4, P["earth"][2])
    c.set(12, 6, rd[4])
    c.hline(11, 13, 5, rd[5])
    c.set(15, 7, bl[4])
    c.hline(14, 16, 6, tl[5])
    c.rect(19, 8, 21, 10, ku[0])
    c.set(20, 9, gr[4])
    c.hline(10, 17, 10, ku[1])
    for sx, scol in ((11, yl[4]), (13, tl[4]), (15, rd[4]), (16, gr[4])):
        c.set(sx, 10, scol)
    c.rect(5, 1, 8, 3, yl[4])
    c.set(6, 2, ku[0])
    c.set(7, 2, ku[0])

    # Monitor 2 (Booth 18: Competitive FPS Arena) — x=34..51, y=2..11
    c.rect(41, 11, 44, 13, st[2])
    c.hline(39, 46, 13, st[3])
    c.box(34, 2, 51, 11, gl[1], ku[0])
    c.hline(37, 48, 2, ku[1])
    c.rect(35, 3, 50, 6, gl[4])
    c.rect(35, 7, 50, 10, P["pavement"][3])
    c.rect(36, 4, 39, 8, or_[3])
    c.rect(46, 5, 49, 8, bl[3])
    c.set(42, 6, tl[5])
    c.set(43, 6, wh[6])
    c.line(45, 10, 48, 8, ku[1])
    c.set(44, 8, yl[5])
    c.hline(35, 38, 10, gr[4])
    c.rect(34, 1, 37, 3, tl[4])
    c.set(35, 2, ku[0])
    c.set(36, 2, ku[0])

    # Hanging Over-Ear Gaming Headsets on desk stands (right of monitors)
    for hx, hcol in ((25, rd[3]), (54, tl[4])):
        c.vline(hx + 2, 6, 13, st[3])
        c.hline(hx + 1, hx + 3, 13, ku[1])
        c.hline(hx + 1, hx + 3, 5, ku[1])
        c.rect(hx, 6, hx + 1, 9, hcol)
        c.rect(hx + 3, 6, hx + 4, 9, hcol)
        c.set(hx, 7, wh[5])

    # Desk Top Props on 8px surface (y=12..18): Mousepads, RGB Keyboards, Mice
    for bx in (5, 34):
        c.rect(bx, 14, bx + 16, 17, ku[0])
        rgb_cols = [pk[4], rd[4], or_[4], yl[4], gr[4], tl[4], bl[4], pk[4]]
        for kx in range(8):
            c.set(bx + 1 + kx, 15, rgb_cols[kx])
            c.set(bx + 1 + kx, 16, rgb_cols[(kx + 2) % 8])
        c.rect(bx + 12, 15, bx + 13, 16, ku[3])
        c.set(bx + 12, 16, tl[5] if bx == 5 else pk[4])

    # Booth 1 iconic Korean Shin-Ramyun Cup Noodle + chopsticks (x=23..29, y=12..18)
    c.rect(23, 14, 27, 17, rd[3])
    c.hline(23, 27, 15, rd[2])
    c.set(25, 15, ku[0])
    c.hline(23, 27, 13, wh[5])
    c.hline(24, 26, 14, or_[4])
    c.line(25, 12, 29, 13, cd[5])

    # Booth 2 Iced Americano takeout cup + yellow seat card stand (x=52..58, y=11..18)
    c.rect(52, 14, 55, 17, wd[3])
    c.hline(52, 55, 13, gl[5])
    c.set(53, 15, cd[5])
    c.set(54, 15, cd[5])
    c.vline(54, 11, 13, gr[4])
    c.rect(57, 14, 58, 17, yl[4])

    # Tucked 3/4 Racing Bucket Gaming Chairs (y=18..30 so RGB keyboards stay 100% clear!)
    for cx0, stripe in ((7, rd), (36, tl)):
        # 5-star caster base & wheels at y=28..30
        c.hline(cx0 + 1, cx0 + 9, 29, ku[2])
        for wx in (cx0 + 1, cx0 + 5, cx0 + 9):
            c.set(wx, 30, st[3])
        c.vline(cx0 + 5, 27, 29, st[4])
        # Padded 3/4 armrests
        c.rect(cx0 - 1, 22, cx0, 26, ku[2])
        c.set(cx0 - 1, 22, ku[4])
        c.rect(cx0 + 10, 22, cx0 + 11, 26, ku[2])
        c.set(cx0 + 10, 22, ku[4])
        # Sculpted racing bucket backrest (winged shoulders + 2px top pillow + racing bolsters)
        c.box(cx0 + 1, 18, cx0 + 9, 27, ku[2], ku[0])
        c.hline(cx0 + 2, cx0 + 8, 18, ku[4])
        c.hline(cx0 + 3, cx0 + 7, 19, stripe[4])
        c.vline(cx0 + 2, 20, 26, stripe[3])
        c.vline(cx0 + 8, 20, 26, stripe[2])
        c.set(cx0 + 4, 20, P["asphalt"][0])
        c.set(cx0 + 6, 20, P["asphalt"][0])
        c.rect(cx0 + 3, 21, cx0 + 7, 26, ku[1])
        c.vline(cx0 + 4, 21, 25, ku[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c15-pcbang-kiosk-pay (32x48, 2x3, Class B)
#    PC방 무인 선불결제 충전기
# ---------------------------------------------------------------------------
def gen_pcbang_kiosk_pay() -> Image.Image:
    c = Canvas(32, 48)
    ku = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    wh = P["white"]

    # Ground contact shadow
    c.rect(5, 45, 29, 46, P["asphalt"][0])
    c.hline(7, 28, 47, P["asphalt"][0])

    # Flared heavy steel base plate (x=4..27, y=43..46)
    c.box(4, 43, 27, 46, ku[2], ku[0])
    c.hline(5, 26, 44, ku[4])
    c.hline(5, 26, 45, tl[3])

    # Main upright matte-black kiosk body (x=5..26, y=2..43)
    c.box(5, 2, 26, 43, ku[1], ku[0])
    c.vline(6, 9, 42, tl[4])
    c.vline(25, 9, 42, tl[3])

    # Class B Top Cabinet Hood: 6px deep 3/4 rectangular top plane (y=2..7) + front lip y=8 + eave y=9
    c.rect(6, 3, 25, 7, ku[3])
    c.hline(6, 25, 3, ku[5])
    c.vline(6, 3, 7, ku[4])
    c.vline(25, 3, 7, ku[2])
    c.rect(10, 4, 21, 6, ku[2])
    c.hline(5, 26, 8, tl[5])
    c.hline(6, 25, 9, ku[0])

    # Illuminated Header Fascia (y=10..14): "PC" + Coin/Clock emblem
    c.box(7, 10, 24, 14, nv[1], ku[0])
    c.vline(9, 11, 13, tl[5])
    c.set(10, 11, tl[5])
    c.set(10, 12, tl[5])
    c.vline(12, 11, 13, wh[6])
    c.set(13, 11, wh[6])
    c.set(13, 13, wh[6])
    c.rect(19, 11, 22, 13, yl[4])
    c.set(20, 12, wh[6])

    # Large Touchscreen Display (Class B flush 1px slim frame, x=7..24, y=15..28)
    c.box(7, 15, 24, 28, gl[0], ku[0])
    c.line(8, 25, 14, 19, gl[1])  # subtle glass reflection
    c.hline(8, 23, 16, tl[3])
    cards = [
        (8, 18, 12, 20, tl[3], wh[6]),
        (14, 18, 18, 20, bl[3], wh[6]),
        (19, 18, 23, 20, or_[4], yl[5]),
        (8, 22, 12, 24, bl[4], wh[6]),
        (14, 22, 18, 24, P["pink"][3], wh[6]),
        (19, 22, 23, 24, gr[3], wh[6]),
    ]
    for x0, y0, x1, y1, bg, fg in cards:
        c.rect(x0, y0, x1, y1, bg)
        c.hline(x0 + 1, x1 - 1, y0 + 1, fg)
    c.rect(9, 26, 15, 27, tl[4])
    c.rect(17, 26, 22, 27, yl[4])

    # Stepped-out 2px 3/4 Payment Ledge (y=29..30)
    c.hline(6, 25, 29, ku[4])
    c.hline(6, 25, 30, ku[2])

    # Payment Module Bay (x=7..24, y=31..38)
    c.rect(7, 31, 24, 38, st[1])
    # Korean 10,000-won Bill Acceptor + Receipt dispenser
    c.box(8, 32, 14, 35, ku[0], gr[4])
    c.rect(10, 34, 12, 36, gr[5])
    c.hline(8, 14, 37, ku[0])
    c.rect(10, 37, 12, 38, wh[6])
    # IC Card slot + QR laser reader + NFC tap pad
    c.rect(16, 32, 20, 34, ku[0])
    c.hline(17, 19, 33, yl[4])
    c.rect(21, 32, 23, 34, rd[3])
    c.set(22, 33, rd[5])
    c.rect(16, 36, 23, 38, tl[2])
    c.hline(18, 21, 37, tl[5])

    # Lower Locked Service Vault Door (y=39..42)
    c.box(7, 39, 24, 42, ku[1], ku[0])
    c.set(22, 40, st[5])
    for vx in range(9, 18, 2):
        c.set(vx, 41, ku[0])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c15-pcbang-snack-bar (48x32, 3x2, Class A)
#    PC방 즉석 먹거리·라면·소떡 카운터
# ---------------------------------------------------------------------------
def gen_pcbang_snack_bar() -> Image.Image:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ku = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    tl = P["teal"]
    gr = P["green"]
    wh = P["white"]
    gl = P["glass"]

    # Ground contact shadow
    c.rect(3, 29, 46, 30, P["asphalt"][0])
    c.hline(5, 45, 31, P["asphalt"][0])

    # Class A Rectangular Counter Body (x=2..45, y=9..29)
    c.box(2, 9, 45, 29, dw[2], dw[0])

    # 8px deep 3/4 Dark-Slate Countertop (y=9..16) + oak bullnose y=17 + LED eave y=18
    for y in range(10, 17):
        c.hline(3, 44, y, ku[3] if y < 13 else ku[2])
    # Countertop drop shadows under appliances (grounds every prop on the 3/4 top!)
    c.rect(5, 15, 16, 16, ku[1])
    c.rect(19, 15, 32, 16, ku[1])
    c.rect(33, 15, 43, 16, ku[1])

    c.hline(2, 45, 17, cd[5])
    c.set(2, 17, dw[0])
    c.set(45, 17, dw[0])
    c.hline(3, 44, 18, dw[0])
    for x in range(4, 44, 2):
        c.set(x, 18, or_[4] if x < 24 else tl[4])

    # Front Vertical Face (y=19..28): Dark-wood slats + 2 illuminated menu lightboxes!
    for x in range(3, 45):
        c.vline(x, 19, 28, dw[2] if x % 2 == 0 else wd[2])
    c.hline(3, 44, 29, ku[0])

    # Left front menu lightbox: Steaming Ramen Bowl
    c.box(6, 20, 19, 27, ku[1], dw[0])
    c.rect(7, 21, 18, 26, dw[1])
    c.rect(9, 23, 14, 25, rd[3])
    c.hline(9, 14, 22, yl[4])
    c.set(11, 21, wh[5])
    c.hline(15, 17, 22, yl[5])

    # Right front menu lightbox: Sotteok Skewer & Iced Drink Combo
    c.box(27, 20, 41, 27, ku[1], dw[0])
    c.rect(28, 21, 40, 26, dw[1])
    c.line(30, 25, 34, 22, or_[4])
    c.line(31, 25, 35, 22, wh[5])
    c.rect(37, 22, 39, 25, tl[4])
    c.set(38, 21, wh[6])

    # --- Countertop Equipment & Korean PC-bang Food (y=3..15) ---
    # 1) Left: Illuminated Glass Hotdog / 소떡소떡 Warmer Showcase (x=4..15, y=3..15)
    c.box(4, 3, 15, 15, yl[3], dw[0])
    c.rect(5, 3, 14, 5, rd[3])
    c.hline(5, 14, 5, rd[4])
    c.rect(5, 6, 14, 13, yl[5])
    c.hline(5, 14, 10, st[4])
    for sx in (6, 9, 12):
        c.set(sx, 7, rd[3])
        c.set(sx + 1, 7, wh[6])
        c.set(sx, 8, wh[6])
        c.set(sx + 1, 8, or_[4])
        c.rect(sx, 11, sx + 1, 12, or_[3])
        c.set(sx, 11, rd[4])
    c.hline(5, 14, 14, st[3])

    # 2) Center: Stacked Korean Cup-Ramen Pyramid & Iced Peach-Tea Cups (x=18..31, y=4..15)
    cups = [
        (18, 7, rd[3], rd[4]),
        (22, 7, yl[4], or_[4]),
        (26, 7, P["pink"][3], P["pink"][4]),
        (20, 4, rd[4], yl[4]),
        (24, 4, ku[2], rd[4]),
    ]
    for cx0, cy0, body_c, rim_c in cups:
        c.rect(cx0, cy0 + 1, cx0 + 2, cy0 + 3, body_c)
        c.hline(cx0, cx0 + 2, cy0, wh[5])
        c.set(cx0 + 1, cy0 + 2, rim_c)

    c.rect(18, 13, 28, 15, st[2])
    for dx, dcol, scol in ((19, or_[3], gr[4]), (23, wd[3], rd[4])):
        c.rect(dx, 12, dx + 2, 14, dcol)
        c.hline(dx, dx + 2, 11, gl[5])
        c.set(dx + 1, 10, scol)
    c.rect(29, 10, 31, 14, cd[4])
    c.hline(29, 31, 9, cd[6])

    # 3) Right: Sleek PC-Bang Food Order POS Screen & Card Terminal (x=33..43, y=5..15)
    c.rect(35, 13, 41, 15, ku[3])
    c.hline(36, 40, 14, ku[4])
    c.box(34, 5, 43, 12, gl[0], ku[0])
    c.hline(35, 42, 5, ku[2])
    c.rect(35, 6, 38, 8, tl[4])
    c.rect(39, 6, 42, 8, or_[4])
    c.hline(35, 40, 9, wh[6])
    c.hline(35, 42, 10, yl[4])
    c.rect(32, 13, 34, 15, ku[1])
    c.set(33, 13, tl[5])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c15-coin-karaoke-st (32x48, 2x3, Class B)
#    코인노래방 반주기·모니터·마이크대
# ---------------------------------------------------------------------------
def gen_coin_karaoke_st() -> Image.Image:
    c = Canvas(32, 48)
    ku = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    pk = P["pink"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]
    gl = P["glass"]
    mp = P["maple"]

    # Ground contact shadow
    c.rect(4, 45, 29, 46, P["asphalt"][0])
    c.hline(6, 28, 47, P["asphalt"][0])

    # Booth Acoustic Wall Unit (x=2..29, y=2..45)
    c.box(2, 2, 29, 45, nv[0], ku[0])

    # Class B Top Acoustic Soffit Cap: 5px deep 3/4 top plane (y=2..6) + neon front rim y=7
    c.rect(3, 2, 28, 6, ku[2])
    c.hline(3, 28, 3, ku[3])
    c.hline(3, 28, 7, pk[4])

    # Padded burgundy/navy acoustic foam wall tiles behind TV (y=8..23)
    for y in range(8, 24):
        for x in range(3, 29):
            c.set(x, y, mp[1] if ((x // 3 + y // 3) % 2 == 0) else nv[1])
    c.vline(3, 8, 44, tl[4])
    c.vline(28, 8, 44, pk[4])

    # Hanging Glittering Mini Mirrorball at top center (x=13..18, y=4..9) + light sparkles!
    c.vline(15, 2, 4, st[4])
    c.ellipse(15.5, 6.5, 2.6, 2.5, st[4])
    c.set(14, 5, wh[6])
    c.set(15, 6, tl[5])
    c.set(16, 6, st[6])
    c.set(17, 7, pk[5])
    c.set(15, 8, st[2])
    for sx, sy, scol in ((7, 9, tl[5]), (10, 8, pk[5]), (21, 8, yl[5]), (24, 9, tl[5])):
        c.set(sx, sy, scol)

    # Class B Wall-Mounted Lyrics TV (1px slim bezel, x=5..26, y=10..21)
    c.box(5, 10, 26, 21, nv[2], ku[0])
    c.rect(6, 11, 25, 13, pk[2])
    c.rect(6, 14, 25, 16, nv[3])
    for bx, bh in ((7, 13), (10, 12), (14, 14), (18, 12), (22, 13)):
        c.rect(bx, bh, bx + 2, 16, nv[1])
        c.set(bx + 1, bh + 1, yl[4])
    c.hline(7, 10, 11, yl[5])
    c.rect(22, 11, 24, 12, rd[4])
    c.set(23, 11, wh[6])
    # 2-line Korean Karaoke Lyrics at bottom of TV (y=17..20)
    c.rect(6, 17, 25, 20, nv[0])
    c.hline(7, 15, 18, tl[5])
    c.hline(16, 23, 18, wh[6])
    c.hline(9, 22, 19, yl[4])

    # Deep 3/4 Lower Console Shelf: 6px deep 3/4 top surface (y=23..28) + chrome front lip y=29
    c.rect(3, 23, 28, 28, ku[3])
    c.hline(4, 27, 24, ku[4])
    c.hline(3, 28, 29, st[5])
    c.hline(3, 28, 30, ku[0])

    # Front AV Rack & Speaker Cabinet (y=31..45)
    c.rect(4, 31, 27, 44, ku[1])

    # Iconic Korean TJ / KY Karaoke Machine (반주기) + Coin Box (x=9..22, y=25..36)
    c.box(9, 25, 22, 36, ku[2], ku[0])
    c.hline(10, 21, 26, st[4])
    c.rect(10, 28, 16, 30, gl[0])
    c.hline(11, 15, 29, tl[5])
    c.set(11, 32, st[6])
    c.set(13, 32, st[6])
    c.set(15, 32, pk[4])
    c.hline(10, 16, 34, yl[4])
    # Coin Acceptor Module (500원 / 1000원 coin slot + red LED song count)
    c.box(17, 28, 21, 35, st[2], ku[0])
    c.set(19, 29, rd[5])
    c.vline(19, 31, 32, ku[0])
    c.set(19, 34, rd[4])

    # Twin Upright Karaoke Microphones in Side Cradles with Pink & Yellow Hygienic Covers!
    for mx, cover_col, hi_col, rim_col in (
        (4, pk[4], pk[5], pk[1]),
        (24, yl[4], yl[5], yl[1]),
    ):
        c.vline(mx + 1, 33, 36, ku[0])       # coiled cord
        c.rect(mx + 1, 26, mx + 2, 32, ku[1])  # handle
        c.set(mx + 1, 28, gr[4])             # mic ON LED
        c.hline(mx, mx + 3, 29, st[4])       # holder ring
        # Crisp contoured sponge mic head
        c.box(mx, 21, mx + 3, 25, cover_col, rim_col)
        c.hline(mx + 1, mx + 2, 22, hi_col)
        c.hline(mx, mx + 3, 25, st[5])       # chrome grill collar

    # Bottom Twin Karaoke Woofer Speakers (y=37..44)
    for wx in (5, 17):
        c.box(wx, 37, wx + 9, 44, ku[0], ku[2])
        c.ellipse(wx + 4.5, 40.5, 3.0, 2.6, st[2])
        c.ellipse(wx + 4.5, 40.5, 1.5, 1.3, ku[1])
        c.set(wx + 4, 40, st[4])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c15-karaoke-sofa-tbl (48x32, 3x2, Class A)
#    노래방 소파·유리테이블·탬버린·책자
# ---------------------------------------------------------------------------
def gen_karaoke_sofa_tbl() -> Image.Image:
    c = Canvas(48, 32)
    rd = P["red"]
    mp = P["maple"]
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    pk = P["pink"]
    tl = P["teal"]
    yl = P["yellow"]
    bl = P["blue"]
    wh = P["white"]
    or_ = P["orange"]

    # Ground contact shadows
    c.rect(3, 20, 46, 22, P["asphalt"][0])
    c.rect(10, 29, 40, 30, P["asphalt"][0])
    c.hline(12, 39, 31, P["asphalt"][0])

    # --- Rear Class A Red Vinyl Karaoke Booth Sofa (x=2..45, y=2..21) ---
    c.box(2, 2, 45, 21, mp[2], mp[0])
    for x in range(3, 45):
        c.set(x, 2, pk[4] if (x // 4) % 2 == 0 else tl[4])

    # 5px deep 3/4 Backrest Top Plane (y=3..7) + bright piping y=8 + 1px overhang crease y=9
    c.rect(3, 3, 44, 7, rd[3])
    c.hline(3, 44, 4, rd[4])
    c.hline(3, 44, 8, rd[5])
    c.hline(8, 39, 9, mp[1])

    # Vertical Channel-Tufted Backrest Face (y=10..13) + deep seat-tuck crease y=13
    c.rect(8, 10, 39, 12, mp[3])
    for tx in range(12, 38, 5):
        c.vline(tx, 9, 12, mp[0])
        c.vline(tx + 1, 10, 12, rd[3])
        c.set(tx, 11, mp[0])
    c.hline(8, 39, 13, mp[0])

    # 5px deep 3/4 Cushioned Vinyl Seat Plane (y=14..18)
    c.rect(8, 14, 39, 17, rd[3])
    c.hline(8, 39, 14, rd[4])
    for sx in (18, 29):
        c.vline(sx, 14, 17, mp[1])
    c.hline(8, 39, 18, mp[4])
    c.rect(8, 19, 39, 20, ku[1])

    # Left & Right Boxy Padded Armrests (each with 6px deep 3/4 flat top y=6..11!)
    for ax0 in (2, 40):
        c.box(ax0, 6, ax0 + 5, 21, mp[2], mp[0])
        c.rect(ax0 + 1, 6, ax0 + 4, 11, rd[3])
        c.hline(ax0 + 1, ax0 + 4, 7, rd[4])
        c.hline(ax0 + 1, ax0 + 4, 12, rd[5])
        c.hline(ax0 + 1, ax0 + 4, 13, mp[0])
        c.rect(ax0 + 1, 14, ax0 + 4, 19, mp[2])
        c.hline(ax0 + 1, ax0 + 4, 20, ku[1])

    # --- Front Class A Smoked-Glass Karaoke Table (x=9..38, y=15..29) ---
    c.box(12, 24, 35, 29, ku[1], ku[0])
    c.hline(13, 34, 28, pk[4])
    for x in range(18, 30, 2):
        c.set(x, 28, tl[4])

    # 8px deep 3/4 Smoked-Glass Tabletop (y=15..22) + chrome front edge y=23 + eave y=24
    c.box(9, 15, 38, 23, gl[0], ku[0])
    c.hline(10, 37, 15, st[4])
    c.vline(9, 15, 22, st[4])
    c.vline(38, 15, 22, st[3])
    c.rect(10, 16, 37, 22, gl[1])
    c.line(11, 21, 16, 16, gl[2])
    c.line(12, 21, 17, 16, gl[3])
    c.hline(9, 38, 23, st[5])
    c.hline(10, 37, 24, ku[0])

    # --- Noraebang Tabletop Props (y=15..21) ---
    # 1) Thick Songbook (가요 반주곡집)
    c.rect(11, 16, 17, 20, bl[3])
    c.hline(12, 16, 17, yl[4])
    c.hline(11, 17, 21, wh[5])
    c.vline(18, 17, 21, wh[4])
    c.set(18, 17, pk[4])
    c.set(18, 19, yl[4])

    # 2) Wide Korean Karaoke Keypad Remote
    c.box(20, 16, 26, 20, ku[2], ku[0])
    c.hline(21, 25, 17, tl[5])
    for rx, rcol in ((21, yl[4]), (22, wh[5]), (23, pk[4]), (24, tl[4]), (25, or_[4])):
        c.set(rx, 18, rcol)
        c.set(rx, 19, wh[4] if rx % 2 == 0 else yl[5])

    # 3) Bright Yellow Half-Moon Tambourine + Silver Jingles
    c.hline(29, 32, 16, yl[4])
    c.set(28, 17, yl[5])
    c.set(33, 17, yl[4])
    c.set(28, 18, yl[4])
    c.set(33, 18, yl[3])
    c.hline(29, 32, 19, rd[4])
    for jx, jy in ((29, 15), (32, 15), (27, 17), (34, 17)):
        c.set(jx, jy, st[6])

    # 4) Chilled Beverage Can
    c.rect(35, 17, 36, 20, tl[4])
    c.hline(35, 36, 16, st[6])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c15-boardgame-shelf (48x48, 3x3, Class A)
#    보드게임카페 대용량 보드게임 서가
# ---------------------------------------------------------------------------
def gen_boardgame_shelf() -> Image.Image:
    c = Canvas(48, 48)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    ku = P["kuro"]

    # Ground contact shadow
    c.rect(4, 45, 46, 46, P["asphalt"][0])
    c.hline(6, 45, 47, P["asphalt"][0])

    # Main Warm-Oak Bookcase Outer Body (x=2..45, y=2..45)
    c.box(2, 2, 45, 45, wd[1], dw[0])

    # Class A Top Plane (7px deep 3/4 solid oak top y=2..8 + front lip y=9 + eave shadow y=10..11)
    for y in range(3, 9):
        c.hline(3, 44, y, cd[5] if y < 5 else cd[4])
    c.hline(3, 44, 5, fw[4])
    for gx, gy in ((9, 4), (21, 7), (33, 4), (39, 6)):
        c.hline(gx, gx + 3, gy, cd[3])
    c.hline(2, 45, 9, cd[6])
    c.set(2, 9, dw[0])
    c.set(45, 9, dw[0])
    c.hline(3, 44, 10, wd[1])
    c.hline(3, 44, 11, dw[0])

    # Vertical oak frame pillars
    for px0 in (2, 16, 30, 44):
        c.rect(px0, 10, px0 + 1, 45, cd[4])
        c.vline(px0, 10, 45, dw[0] if px0 == 2 else wd[2])
        if px0 == 44:
            c.vline(45, 10, 45, dw[0])

    # Horizontal oak shelf planks + base plinth
    for sy in (21, 32, 43):
        c.hline(3, 44, sy, cd[5])
        c.hline(3, 44, sy + 1, wd[2])
    c.hline(2, 45, 45, dw[0])

    bays_x = [4, 18, 32]
    tiers_y = [12, 23, 34]

    def draw_cubby(tier: int, bay: int) -> None:
        x0 = bays_x[bay]
        y0 = tiers_y[tier]
        c.rect(x0, y0, x0 + 11, y0 + 8, dw[0])

        if (tier, bay) == (0, 0):
            c.rect(x0, y0 + 6, x0 + 7, y0 + 8, rd[3])
            c.hline(x0 + 1, x0 + 5, y0 + 7, yl[4])
            c.rect(x0, y0 + 3, x0 + 7, y0 + 5, bl[3])
            c.hline(x0 + 2, x0 + 6, y0 + 4, gr[4])
            c.rect(x0 + 1, y0 + 1, x0 + 6, y0 + 2, or_[4])
            c.rect(x0 + 8, y0 + 1, x0 + 11, y0 + 8, tl[3])
            c.vline(x0 + 9, y0 + 2, y0 + 6, wh[6])
        elif (tier, bay) == (0, 1):
            c.rect(x0, y0 + 1, x0 + 3, y0 + 8, nv[2])
            c.rect(x0 + 1, y0 + 2, x0 + 2, y0 + 4, yl[5])
            c.rect(x0 + 4, y0 + 1, x0 + 7, y0 + 8, wh[5])
            c.set(x0 + 5, y0 + 3, tl[4])
            c.set(x0 + 6, y0 + 4, or_[4])
            c.set(x0 + 5, y0 + 5, bl[4])
            c.rect(x0 + 8, y0 + 2, x0 + 11, y0 + 8, pk[3])
            c.hline(x0 + 9, x0 + 10, y0 + 4, yl[5])
        elif (tier, bay) == (0, 2):
            c.rect(x0 + 4, y0 + 6, x0 + 11, y0 + 8, cr[4])
            c.hline(x0 + 5, x0 + 10, y0 + 7, bl[3])
            c.rect(x0 + 4, y0 + 3, x0 + 11, y0 + 5, or_[3])
            c.hline(x0 + 5, x0 + 9, y0 + 4, wh[5])
            c.rect(x0 + 5, y0 + 1, x0 + 10, y0 + 2, gr[3])
            c.rect(x0, y0 + 1, x0 + 3, y0 + 8, rd[2])
            c.vline(x0 + 1, y0 + 2, y0 + 7, yl[4])
        elif (tier, bay) == (1, 0):
            c.rect(x0, y0 + 1, x0 + 3, y0 + 8, yl[4])
            c.set(x0 + 1, y0 + 3, rd[4])
            c.set(x0 + 2, y0 + 5, gr[4])
            c.rect(x0 + 4, y0 + 5, x0 + 11, y0 + 8, nv[3])
            c.hline(x0 + 5, x0 + 9, y0 + 6, wh[6])
            c.set(x0 + 10, y0 + 6, rd[4])
            c.rect(x0 + 4, y0 + 2, x0 + 10, y0 + 4, tl[4])
            c.hline(x0 + 5, x0 + 8, y0 + 3, yl[5])
        elif (tier, bay) == (1, 1):
            c.box(x0, y0 + 1, x0 + 6, y0 + 8, rd[3], dw[0])
            c.ellipse(x0 + 3, y0 + 4.5, 2.0, 2.0, yl[4])
            c.hline(x0 + 1, x0 + 5, y0 + 2, wh[6])
            c.rect(x0 + 7, y0 + 1, x0 + 9, y0 + 8, gr[3])
            c.vline(x0 + 8, y0 + 2, y0 + 7, cr[5])
            c.rect(x0 + 10, y0 + 2, x0 + 11, y0 + 8, or_[4])
        elif (tier, bay) == (1, 2):
            cols = [bl[4], wh[5], pk[4], yl[4]]
            for i, bc in enumerate(cols):
                yy = y0 + 1 + i * 2
                c.rect(x0, yy, x0 + 7, yy + 1, bc)
                c.set(x0 + 2 + i, yy, ku[1])
            c.rect(x0 + 8, y0 + 1, x0 + 11, y0 + 8, P["brick"][3])
            c.rect(x0 + 9, y0 + 3, x0 + 10, y0 + 6, yl[5])
        elif (tier, bay) == (2, 0):
            c.rect(x0, y0 + 1, x0 + 4, y0 + 8, ku[2])
            c.vline(x0 + 2, y0 + 2, y0 + 7, or_[4])
            c.rect(x0 + 5, y0 + 1, x0 + 8, y0 + 8, cd[5])
            c.hline(x0 + 6, x0 + 7, y0 + 3, rd[4])
            c.rect(x0 + 9, y0 + 1, x0 + 11, y0 + 8, bl[3])
            c.vline(x0 + 10, y0 + 2, y0 + 7, wh[6])
        elif (tier, bay) == (2, 1):
            c.rect(x0, y0 + 6, x0 + 8, y0 + 8, wh[5])
            c.hline(x0 + 1, x0 + 7, y0 + 7, rd[4])
            c.rect(x0, y0 + 3, x0 + 8, y0 + 5, gr[2])
            c.hline(x0 + 2, x0 + 6, y0 + 4, yl[4])
            c.rect(x0 + 1, y0 + 1, x0 + 7, y0 + 2, pk[3])
            c.rect(x0 + 9, y0 + 1, x0 + 11, y0 + 8, tl[3])
            c.set(x0 + 10, y0 + 4, wh[6])
        else:
            c.rect(x0, y0 + 1, x0 + 3, y0 + 8, or_[3])
            c.vline(x0 + 1, y0 + 2, y0 + 6, yl[5])
            c.rect(x0 + 4, y0 + 1, x0 + 6, y0 + 8, ku[1])
            c.vline(x0 + 5, y0 + 3, y0 + 6, wh[6])
            c.rect(x0 + 7, y0 + 5, x0 + 11, y0 + 8, rd[4])
            c.hline(x0 + 8, x0 + 10, y0 + 6, yl[5])
            c.rect(x0 + 7, y0 + 2, x0 + 11, y0 + 4, bl[4])

    for t in range(3):
        for b in range(3):
            draw_cubby(t, b)

    # Shelf Genre/Difficulty Clips ('초급' green, '파티' yellow, '전략' red)
    c.rect(7, 21, 10, 22, gr[4])
    c.rect(22, 21, 25, 22, yl[4])
    c.rect(36, 21, 39, 22, rd[4])
    c.rect(8, 32, 11, 33, tl[4])
    c.rect(23, 32, 26, 33, pk[4])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c15-boardgame-table (48x32, 3x2, Class A)
#    보드게임카페 4인 게임 플레이 테이블
# ---------------------------------------------------------------------------
def gen_boardgame_table() -> Image.Image:
    c = Canvas(48, 32)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    md = P["midori"]
    pk = P["pink"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    tl = P["teal"]
    wh = P["white"]
    cr = P["cream"]
    st = P["steel"]
    gl = P["glass"]
    ku = P["kuro"]

    # Ground contact shadow under stools & table legs
    c.rect(2, 24, 7, 26, P["asphalt"][0])
    c.rect(41, 24, 46, 26, P["asphalt"][0])
    c.rect(8, 28, 41, 30, P["asphalt"][0])
    c.hline(10, 40, 31, P["asphalt"][0])

    # Tucked North-Side 2 Chair Backrests peeking behind table (completes 4-player seating!)
    for nx0, nacc in ((13, yl[4]), (29, tl[4])):
        c.box(nx0, 1, nx0 + 5, 3, cd[4], dw[0])
        c.hline(nx0 + 1, nx0 + 4, 2, nacc)

    # Left & Right Tucked Cushioned Cafe Stools (Class A 5px 3/4 cushion top + wooden legs)
    for sx0, cush in ((1, tl), (41, or_)):
        c.vline(sx0 + 1, 18, 25, wd[2])
        c.vline(sx0 + 4, 18, 25, wd[2])
        c.hline(sx0 + 1, sx0 + 4, 22, wd[1])
        c.box(sx0, 11, sx0 + 5, 17, cush[3], dw[0])
        c.rect(sx0 + 1, 12, sx0 + 4, 15, cush[4])
        c.hline(sx0 + 1, sx0 + 4, 16, cush[2])
        c.hline(sx0 + 1, sx0 + 4, 17, cd[4])

    # --- Central 4-Person Oak Board-Game Table (x=6..41, y=3..29) ---
    c.rect(10, 22, 11, 27, wd[1])
    c.rect(36, 22, 37, 27, wd[1])
    for lx in (7, 38):
        c.rect(lx, 22, lx + 2, 29, cd[3])
        c.vline(lx, 22, 29, dw[0])
        c.vline(lx + 1, 22, 28, cd[4])
        c.vline(lx + 2, 22, 29, wd[1])

    c.hline(7, 40, 21, wd[1])
    c.hline(10, 37, 22, dw[0])

    # Wide 17px deep 3/4 Oak Tabletop (x=6..41, y=3..19) + bright front bullnose y=20
    c.box(6, 3, 41, 20, cd[4], dw[0])
    c.hline(7, 40, 4, cd[5])
    c.hline(7, 40, 19, cd[5])
    c.hline(6, 41, 20, cd[6])
    c.set(6, 20, dw[0])
    c.set(41, 20, dw[0])

    # Recessed Emerald Felt Play-Mat Vault (x=9..38, y=5..18)
    c.rect(9, 5, 38, 18, md[1])
    c.hline(9, 38, 5, dw[0])
    c.vline(9, 5, 18, md[0])
    c.rect(10, 6, 37, 18, md[2])

    # --- Crisp Hexagonal Catan-Style Strategy Island Board (x=16..31, y=6..17) ---
    hex_rows = [
        (20, 27, 7, bl[3]),
        (18, 29, 8, bl[4]),
        (17, 30, 9, bl[4]),
        (16, 31, 10, bl[4]),
        (16, 31, 11, bl[4]),
        (16, 31, 12, bl[4]),
        (17, 30, 13, bl[4]),
        (18, 29, 14, bl[3]),
        (20, 27, 15, bl[3]),
    ]
    for hx0, hx1, hy, bcol in hex_rows:
        c.hline(hx0, hx1, hy, bcol)

    hexes = [
        (19, 8, P["foliage"][4]),
        (22, 8, yl[4]),
        (25, 8, P["brick"][4]),
        (18, 10, P["lawn"][5]),
        (21, 10, cr[4]),
        (24, 10, P["concrete"][3]),
        (27, 10, P["foliage"][3]),
        (19, 12, or_[4]),
        (22, 12, yl[5]),
        (25, 12, P["lawn"][4]),
        (21, 14, P["concrete"][4]),
        (24, 14, yl[4]),
    ]
    for hx, hy, hcol in hexes:
        c.rect(hx, hy, hx + 2, hy + 1, hcol)
    # Wooden settlements, roads & desert robber pawn
    c.set(21, 9, rd[4])
    c.set(22, 9, rd[5])
    c.set(24, 11, wh[6])
    c.set(26, 11, or_[5])
    c.set(20, 13, rd[4])
    c.set(23, 13, wh[6])
    c.set(22, 10, ku[0])

    # Resource card decks & Wooden Dice Tray with 2 dice
    c.rect(11, 7, 13, 8, yl[4])
    c.rect(11, 10, 13, 11, or_[4])
    c.box(11, 13, 15, 17, fw[2], dw[0])
    c.set(12, 14, wh[6])
    c.set(14, 15, rd[5])

    # Player cards & Silver Bell + Meeple Token Bank
    for px in (20, 23, 26):
        c.rect(px, 17, px + 1, 18, wh[6])
        c.set(px + 1, 6, wh[5])
    c.rect(33, 11, 35, 12, st[5])
    c.set(34, 10, st[6])
    c.rect(33, 14, 36, 16, pk[4])

    # Two Iced Cafe Drinks on Oak Rails
    c.rect(7, 5, 9, 8, wd[3])
    c.hline(7, 9, 4, gl[5])
    c.set(8, 3, gr[4])
    c.rect(38, 14, 40, 17, or_[4])
    c.hline(38, 40, 13, gl[5])
    c.set(39, 12, pk[4])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c15-manga-cafe-booth (48x48, 3x3, Class A)
#    만화카페 복층 다락방 쿠션 부스
# ---------------------------------------------------------------------------
def gen_manga_cafe_booth() -> Image.Image:
    c = Canvas(48, 48)
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]
    md = P["midori"]
    ku = P["kuro"]
    fl = P["foliage"]

    # Ground contact shadow
    c.rect(4, 45, 46, 46, P["asphalt"][0])
    c.hline(6, 45, 47, P["asphalt"][0])

    # Main 2-Story Birch-Wood Honeycomb Booth Structure (x=2..45, y=2..45)
    c.box(2, 2, 45, 45, cr[4], wd[1])

    # Class A Top Roof Slab: 7px deep 3/4 birch wood top plane (y=2..8) + front lip y=9 + eave y=10
    for y in range(3, 9):
        c.hline(3, 44, y, cr[5] if y < 6 else cr[4])
    c.vline(34, 3, 8, cr[3])
    c.hline(2, 45, 9, cr[6])
    c.set(2, 9, wd[1])
    c.set(45, 9, wd[1])
    c.hline(3, 44, 10, wd[2])

    # Mid-floor Birch Structural Deck (y=25..27) & Bottom Threshold (y=44..45)
    c.hline(3, 34, 25, cr[6])
    c.hline(3, 34, 26, cd[5])
    c.hline(3, 34, 27, wd[2])
    c.hline(3, 44, 44, cd[5])
    c.hline(2, 45, 45, dw[0])

    # --- Upper 2F Loft Cubby Cave ('201', x=5..32, y=11..24) ---
    c.box(5, 11, 32, 24, cd[3], wd[1])
    c.rect(6, 12, 31, 20, cr[3])
    c.rect(6, 12, 8, 20, cd[4])
    for dx in range(3):
        c.hline(5, 7 - dx, 11 + dx, cr[4])
        c.hline(30 + dx, 32, 11 + dx, cr[4])
    # Warm glowing wall lamp inside 2F cave
    c.rect(10, 13, 14, 16, yl[4])
    c.rect(11, 13, 13, 15, wh[6])
    # 4px deep 3/4 Mint/Tatami Padded Floor Deck (y=21..24)
    c.rect(6, 21, 31, 24, md[4])
    c.hline(6, 31, 21, md[5])
    # Plush pastel cushions + low birch mini bed-desk + open manga + stack
    c.rect(8, 17, 13, 22, pk[4])
    c.hline(9, 12, 17, pk[5])
    c.rect(12, 19, 15, 22, tl[4])
    c.hline(17, 24, 20, cd[5])
    c.vline(18, 21, 23, wd[2])
    c.vline(23, 21, 23, wd[2])
    c.rect(18, 18, 22, 19, wh[6])
    c.set(20, 18, ku[2])
    c.set(23, 19, or_[4])
    for my, mcol in ((21, rd[4]), (20, bl[4]), (19, yl[4]), (18, wh[5]), (17, pk[4])):
        c.hline(26, 30, my, mcol)

    c.rect(2, 12, 4, 14, ku[1])
    c.set(3, 13, yl[5])

    # --- Lower 1F Cozy Den Cave ('101', x=5..32, y=28..43) ---
    c.box(5, 28, 32, 43, wd[2], dw[0])
    c.rect(6, 29, 31, 38, cd[3])
    c.rect(6, 29, 8, 38, wd[3])
    for dx in range(3):
        c.hline(5, 7 - dx, 28 + dx, cr[4])
        c.hline(30 + dx, 32, 28 + dx, cr[4])
    c.rect(11, 30, 13, 32, yl[4])
    c.set(12, 31, wh[6])
    # 5px deep 3/4 Quilted Navy Lounge Mat (y=39..43)
    c.rect(6, 39, 31, 43, nv[3])
    c.hline(6, 31, 39, bl[4])
    # Fluffy mustard & orange beanbag cushions + tall manga piles
    c.ellipse(11.5, 38.0, 3.6, 3.0, or_[4])
    c.ellipse(11.0, 37.5, 2.5, 2.0, yl[4])
    c.rect(14, 37, 17, 41, bl[4])
    for my, mcol in ((41, tl[4]), (40, wh[5]), (39, rd[4]), (38, yl[4]), (37, nv[4]), (36, pk[4])):
        c.hline(25, 29, my, mcol)
    for my, mcol in ((41, or_[4]), (40, wh[6]), (39, gr[4]), (38, bl[4])):
        c.hline(20, 23, my, mcol)

    c.rect(2, 29, 4, 31, ku[1])
    c.set(3, 30, tl[5])

    # --- Right Built-in Stepped Bookcase Staircase & 2F Landing Nook (x=34..44, y=11..43) ---
    c.vline(34, 11, 44, wd[2])
    c.rect(35, 11, 44, 43, cr[3])
    # Upper 2F landing nook (y=11..19): cozy '만화' wooden sign + potted ivy + birch safety balusters!
    c.box(36, 12, 40, 14, wd[2], dw[0])
    c.hline(37, 39, 13, yl[5])
    c.rect(42, 13, 43, 14, or_[3])    # small terracotta pot
    c.set(42, 12, fl[4])
    c.set(43, 12, fl[5])
    c.set(41, 13, fl[3])              # trailing ivy leaf
    c.hline(35, 44, 15, cd[5])        # 2F landing guardrail top bar
    for bx in (36, 38, 40, 42):
        c.vline(bx, 16, 19, wd[2])    # birch safety balusters

    steps = [
        (35, 38, 44, [rd[4], yl[4], bl[4], gr[4], pk[4], tl[4], or_[4]]),
        (36, 32, 37, [bl[4], wh[5], rd[4], yl[4], tl[4], pk[4]]),
        (37, 26, 31, [yl[4], gr[4], or_[4], bl[4], wh[5]]),
        (38, 20, 25, [pk[4], tl[4], rd[4], yl[4]]),
    ]
    for sx0, sy0, sy1, spines in steps:
        c.hline(sx0, 44, sy0, cr[6])
        c.hline(sx0, 44, sy0 + 1, cd[5])
        c.rect(sx0, sy0 + 2, 43, sy1, dw[0])
        for i, sc in enumerate(spines):
            if sx0 + 1 + i <= 43:
                c.vline(sx0 + 1 + i, sy0 + 3, sy1, sc)
    c.line(35, 37, 38, 20, wd[3])

    # Pastel slippers parked at 1F threshold
    c.rect(15, 45, 16, 46, pk[4])
    c.rect(18, 45, 19, 46, pk[4])
    c.set(15, 45, wh[6])
    c.set(18, 45, wh[6])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c15-vr-zone-pod (48x48, 3x3, Class C)
#    도심 VR 테마파크 체감형 어트랙션 포드
# ---------------------------------------------------------------------------
def gen_vr_zone_pod() -> Image.Image:
    c = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    gl = P["glass"]
    nv = P["navy"]
    or_ = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow under circular platform
    c.ellipse(24.5, 41.0, 20.5, 6.0, P["asphalt"][0])

    # --- Foreshortened 3/4 Motion Platform Ring Base (x=4..43, y=33..46) ---
    c.ellipse(23.5, 40.0, 19.5, 5.8, ku[0])
    c.ellipse(23.5, 39.5, 18.8, 5.2, tl[4])
    c.ellipse(23.5, 39.3, 18.0, 4.6, gl[5])
    c.ellipse(23.5, 38.8, 16.5, 4.0, ku[2])
    c.ellipse(23.5, 38.5, 13.5, 3.0, ku[1])

    # Front Boarding Step Plate with yellow/black safety stripes
    c.box(17, 42, 30, 46, ku[2], ku[0])
    for sx in range(18, 30):
        c.set(sx, 43, yl[4] if (sx // 2) % 2 == 0 else ku[1])
    c.hline(18, 29, 45, tl[5])

    # --- Class C 6-DOF Hydraulic Motion Pistons (Front/Back Depth Offset!) ---
    c.rect(22, 27, 25, 36, ku[1])
    c.vline(23, 28, 35, st[2])
    for px0 in (12, 32):
        c.rect(px0, 28, px0 + 3, 32, ku[1])
        c.vline(px0 + 1, 28, 32, st[3])
        c.vline(px0, 33, 38, ku[0])
        c.vline(px0 + 1, 33, 38, st[6])
        c.vline(px0 + 2, 33, 38, st[4])
        c.vline(px0 + 3, 33, 38, st[1])
        c.hline(px0 - 1, px0 + 4, 38, ku[3])

    # --- Futuristic White-and-Cyan Twin-Seat Egg-Pod Shell (x=5..42, y=3..30) ---
    c.ellipse(23.5, 17.0, 18.5, 13.5, cw[0])
    c.ellipse(23.5, 16.7, 17.5, 12.5, cw[2])
    c.ellipse(23.0, 15.2, 15.8, 10.8, wh[5])
    # Underside hull shadow separating pod cleanly above pistons
    c.hline(13, 34, 29, cw[0])
    c.hline(15, 32, 28, cw[1])

    # Top 3/4 Curved Egg Canopy Hood (y=4..11) + cyan power ribs + VR sensor bar
    c.ellipse(22.5, 8.0, 12.5, 4.0, wh[6])
    c.hline(14, 33, 5, tl[4])
    c.hline(16, 31, 6, gl[5])
    c.box(19, 8, 28, 10, ku[1], ku[0])
    c.hline(20, 27, 9, tl[5])

    # Left & Right Aerodynamic Outer Pod Wings with Glowing Cyan LED Gill Vents
    for wx0, side in ((6, -1), (37, 1)):
        c.vline(wx0 + (1 if side < 0 else 2), 13, 24, cw[4])
        for gy in (15, 18, 21):
            c.hline(wx0 + 1, wx0 + 2, gy, tl[5])
            c.hline(wx0 + 1, wx0 + 2, gy + 1, gl[3])

    # Open Recessed Cockpit Interior Cavity (x=11..36, y=11..27)
    c.box(11, 11, 36, 27, nv[0], ku[0])
    c.rect(12, 12, 35, 26, ku[1])
    c.vline(23, 13, 26, ku[2])
    c.vline(24, 13, 26, tl[3])

    # Twin Bucket Motion Seats + Safety Harnesses + Tethered VR Headsets!
    for sx0 in (13, 26):
        c.box(sx0, 12, sx0 + 8, 26, nv[2], ku[0])
        c.hline(sx0 + 1, sx0 + 7, 13, tl[4])
        c.rect(sx0 + 1, 23, sx0 + 7, 25, nv[3])
        c.hline(sx0 + 1, sx0 + 7, 26, cw[4])

        # Tethered White-and-Cyan VR Headset (HMD)
        c.vline(sx0 + 4, 11, 13, st[3])
        c.rect(sx0 + 2, 14, sx0 + 6, 16, wh[6])
        c.hline(sx0 + 2, sx0 + 6, 15, tl[5])

        # Over-the-Shoulder Twin Safety Harness Y-Straps + Orange Buckle
        c.vline(sx0 + 2, 17, 22, st[4])
        c.vline(sx0 + 6, 17, 22, st[4])
        c.hline(sx0 + 3, sx0 + 5, 20, ku[0])
        c.set(sx0 + 4, 20, or_[4])

        # Dual side ride joysticks
        c.set(sx0 + 1, 22, tl[5])
        c.set(sx0 + 7, 22, tl[5])

    # Suspended Class C Tubular Chrome Footrest Stirrup Bar (x=13..34, y=28..31)
    c.vline(14, 27, 30, st[3])
    c.vline(33, 27, 30, st[3])
    c.hline(13, 34, 30, st[5])
    c.hline(13, 34, 31, ku[1])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c15-escape-room-prop (32x32, 2x2, Class A)
#     방탈출카페 자물쇠·단서 보관함
# ---------------------------------------------------------------------------
def gen_escape_room_prop() -> Image.Image:
    c = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    st = P["steel"]
    ku = P["kuro"]
    cr = P["cream"]
    wh = P["white"]
    nv = P["navy"]
    pk = P["pink"]
    tl = P["teal"]

    # Ground contact shadow
    c.rect(4, 29, 30, 30, P["asphalt"][0])
    c.hline(6, 29, 31, P["asphalt"][0])

    # Class A Vintage Mahogany & Brass Mystery Chest Body (x=3..28, y=6..29)
    c.box(3, 6, 28, 29, dw[2], dw[0])

    # 8px deep 3/4 Dark-Mahogany Top Plane (y=6..13) + brass-bound front lip y=14 + eave y=15
    for y in range(7, 14):
        c.hline(4, 27, y, wd[3] if y < 10 else wd[2])
    c.hline(4, 27, 10, dw[3])
    for bx in (3, 26):
        for by in (6, 12):
            c.rect(bx, by, bx + 2, by + 1, yl[3])
            c.set(bx + 1, by, yl[5])
    c.hline(3, 28, 14, yl[4])
    c.hline(6, 25, 14, cd[5])
    c.set(15, 14, yl[5])
    c.set(16, 14, yl[5])
    c.hline(4, 27, 15, dw[0])

    # Front Vertical Locked Chest / Desk Drawers (y=16..28)
    c.vline(4, 16, 28, yl[2])
    c.vline(27, 16, 28, yl[2])
    c.rect(3, 27, 5, 29, yl[3])
    c.rect(26, 27, 28, 29, yl[3])
    c.box(5, 16, 26, 21, wd[2], dw[1])
    c.box(5, 22, 26, 28, dw[3], dw[0])

    # Heavy Iron Link Chain draped diagonally across lower chest
    c.line(6, 23, 15, 26, st[3])
    c.line(16, 26, 25, 23, st[4])

    # --- 3 Distinct Escape-Room Padlocks on Front Hasps ---
    # 1) Gold Brass Key Padlock
    c.hline(8, 9, 18, st[5])
    c.set(8, 19, st[4])
    c.set(9, 19, st[4])
    c.rect(7, 20, 10, 23, yl[4])
    c.set(7, 20, yl[5])
    c.vline(8, 21, 22, dw[0])

    # 2) Red Directional Escape-Room Padlock
    c.hline(15, 16, 20, st[5])
    c.set(15, 21, st[4])
    c.set(16, 21, st[4])
    c.rect(14, 22, 17, 26, rd[3])
    c.hline(14, 17, 22, rd[4])
    c.hline(15, 16, 24, wh[6])
    c.vline(15, 23, 25, wh[5])

    # 3) Brushed-Silver 4-Dial Combination Lock
    c.hline(22, 23, 18, st[5])
    c.rect(21, 19, 24, 23, st[4])
    c.hline(22, 23, 20, ku[0])
    c.hline(22, 23, 22, ku[0])

    # --- Escape-Room Props on the 8px 3/4 Chest Top (y=2..13) ---
    # 1) Digital Red LED Countdown Timer Box ('59:42', x=5..13, y=2..9)
    c.box(5, 2, 13, 9, ku[1], ku[0])
    c.rect(6, 2, 12, 4, ku[3])
    c.hline(6, 12, 4, ku[4])
    c.rect(6, 5, 12, 8, dw[0])
    for dx in (7, 8, 10, 11):
        c.vline(dx, 6, 7, rd[4])
    c.set(7, 6, or_[5])
    c.set(9, 6, yl[5])
    c.set(11, 6, or_[5])

    # 2) Concentric Brass Cipher Wheel (x=14..17, y=9..12) — distinct 1px separation!
    c.box(14, 9, 17, 12, yl[4], yl[1])
    c.set(14, 9, yl[5])
    c.set(15, 10, dw[0])  # dark center rivet
    c.set(16, 11, yl[5])

    # 3) Parchment Clue Note (x=18..21, y=8..12) + UV Flashlight casting glowing secret mark!
    c.rect(18, 8, 21, 12, cr[5])
    c.set(19, 9, nv[5])
    c.set(20, 10, pk[5])  # glowing UV secret rune on parchment!
    c.set(19, 11, tl[5])

    c.rect(23, 8, 26, 10, ku[2])   # matte-black UV flashlight barrel
    c.hline(23, 26, 8, st[3])
    c.vline(22, 8, 10, tl[5])      # glowing UV lens
    c.set(21, 9, nv[4])            # UV light beam hitting parchment

    return c.img


GENERATORS = [
    ("mo2k-c15-pcbang-seat-2p", 4, 2, "B", "한국 PC방 게이밍 좌석 2연석(RGB)", gen_pcbang_seat_2p),
    ("mo2k-c15-pcbang-kiosk-pay", 2, 3, "B", "PC방 무인 선불결제 충전기", gen_pcbang_kiosk_pay),
    ("mo2k-c15-pcbang-snack-bar", 3, 2, "A", "PC방 즉석 먹거리·라면·소떡 카운터", gen_pcbang_snack_bar),
    ("mo2k-c15-coin-karaoke-st", 2, 3, "B", "코인노래방 반주기·모니터·마이크대", gen_coin_karaoke_st),
    ("mo2k-c15-karaoke-sofa-tbl", 3, 2, "A", "노래방 소파·유리테이블·탬버린·책자", gen_karaoke_sofa_tbl),
    ("mo2k-c15-boardgame-shelf", 3, 3, "A", "보드게임카페 대용량 보드게임 서가", gen_boardgame_shelf),
    ("mo2k-c15-boardgame-table", 3, 2, "A", "보드게임카페 4인 게임 플레이 테이블", gen_boardgame_table),
    ("mo2k-c15-manga-cafe-booth", 3, 3, "A", "만화카페 복층 다락방 쿠션 부스", gen_manga_cafe_booth),
    ("mo2k-c15-vr-zone-pod", 3, 3, "C", "도심 VR 테마파크 체감형 어트랙션 포드", gen_vr_zone_pod),
    ("mo2k-c15-escape-room-prop", 2, 2, "A", "방탈출카페 자물쇠·단서 보관함", gen_escape_room_prop),
]


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_preview_4x(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 270
    pad = 20
    header_h = 56
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)

    font_title = _load_font(
        [
            "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        ],
        18,
    )
    font_label = _load_font(
        [
            "/home/main/.local/share/fonts/NanumSquareRoundR.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        ],
        13,
    )
    font_mono = _load_font(
        [
            "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ],
        12,
    )

    draw.text(
        (pad, 16),
        "Modern Objects 2000 — c15_b05 (PC방·코인노래방·보드게임카페 10종) · 4x QA Sheet (fable-city)",
        fill=(238, 242, 242, 255),
        font=font_title,
    )

    for idx, (sid, tw, th, fcls, name_ko, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        draw.rounded_rectangle(
            [cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6],
            radius=8,
            fill=(38, 38, 52, 255),
            outline=(72, 74, 94, 255),
            width=1,
        )

        up_w, up_h = img.width * scale, img.height * scale
        sx = cx0 + (cell_w - up_w) // 2
        sy = cy0 + 22 + (196 - up_h) // 2

        for gy in range(0, up_h, 16):
            for gx in range(0, up_w, 16):
                chk = (52, 52, 68, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (45, 45, 60, 255)
                draw.rectangle(
                    [sx + gx, sy + gy, min(sx + up_w - 1, sx + gx + 15), min(sy + up_h - 1, sy + gy + 15)],
                    fill=chk,
                )
        for tx in range(tw + 1):
            gx = sx + tx * 16 * scale
            draw.line([(gx, sy), (gx, sy + up_h)], fill=(86, 90, 112, 255), width=1)
        for ty in range(th + 1):
            gy = sy + ty * 16 * scale
            draw.line([(sx, gy), (sx + up_w, gy)], fill=(86, 90, 112, 255), width=1)

        up_img = img.resize((up_w, up_h), resample=Image.NEAREST)
        sheet.alpha_composite(up_img, (sx, sy))

        # 1x native thumbnail in top-right of card
        sheet.alpha_composite(img, (cx0 + cell_w - 16 - img.width, cy0 + 14))

        badge = f"[{fcls}] {tw}x{th} ({img.width}x{img.height}px)"
        draw.text((cx0 + 14, cy0 + 12), badge, fill=(108, 188, 160, 255), font=font_mono)
        draw.text((cx0 + 14, cy0 + cell_h - 44), sid, fill=(196, 202, 214, 255), font=font_mono)
        draw.text((cx0 + 14, cy0 + cell_h - 26), name_ko, fill=(242, 238, 234, 255), font=font_label)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in catalog["batches"]["c15_b05"]["items"]}
    assert len(cat_items) == len(GENERATORS) == 10

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []

    for sid, tw, th, fcls, name_ko, fn in GENERATORS:
        meta = cat_items[sid]
        assert (meta["w"], meta["h"], meta["formClass"]) == (tw, th, fcls), f"Catalog mismatch for {sid}"
        img = fn()
        verify_image(img, tw * 16, th * 16, sid)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, tw, th, fcls, name_ko, img))
        print(f"OK  {sid:28s}  {tw}x{th} ({img.width:2d}x{img.height:2d})  Class {fcls}")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
