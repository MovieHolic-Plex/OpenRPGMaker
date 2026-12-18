#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c15_b04 (오락실 아케이드·리듬·레이싱·인형뽑기 10종)
Blank-slate 1-Pass Carbon Medium (gemini-4-carbon, medium) pixel-art generator.
Locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hv = h.lstrip("#")
            rgb = (int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
        hi: tuple[int, int, int, int] | None = None,
        sh: tuple[int, int, int, int] | None = None,
        round_top: bool = False,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)
        if hi is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi)
        if sh is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.vline(x1 - 1, y0 + 1, y1 - 1, sh)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh)
        if round_top:
            self.px[x0, y0] = (0, 0, 0, 0)
            self.px[x1, y0] = (0, 0, 0, 0)
            self.set(x0 + 1, y0 + 1, outline)
            self.set(x1 - 1, y0 + 1, outline)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or C("asphalt", 0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = sc


def draw_digit_3x5(cv: Canvas, x: int, y: int, ch: str, col: tuple[int, int, int, int]) -> None:
    glyphs = {
        "0": ["111", "101", "101", "101", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"],
        "3": ["111", "001", "011", "001", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"],
        "7": ["111", "001", "010", "010", "010"],
        "8": ["111", "101", "111", "101", "111"],
        "9": ["111", "101", "111", "001", "111"],
    }
    pat = glyphs.get(ch)
    if not pat:
        return
    for dy, row in enumerate(pat):
        for dx, b in enumerate(row):
            if b == "1":
                cv.set(x + dx, y + dy, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c15-arcade-candy-cab (3x3 = 48x48, Class A)
# Pair of white Japanese Astro/Vewlix sit-down candy cabinets + fighting screens + stools
# ---------------------------------------------------------------------------
def gen_arcade_candy_cab() -> Image.Image:
    cv = Canvas(48, 48)

    # Bottom-right opaque contact shadow behind twin cabs & stools
    cv.rect(4, 41, 46, 45, C("asphalt", 0))
    cv.rect(8, 45, 20, 46, C("asphalt", 0))
    cv.rect(30, 45, 42, 46, C("asphalt", 0))

    def draw_one_candy(x0: int, is_p2: bool) -> None:
        x1 = x0 + 19  # 20px wide each: [3..22] and [25..44]
        out = C("coolwhite", 0)

        # Class A 3/4 Top Plane (y=2..8, 7px deep!)
        cv.rect(x0, 2, x1, 8, C("white", 5))
        cv.hline(x0 + 1, x1 - 1, 2, out)
        cv.vline(x0, 3, 41, out)
        cv.vline(x1, 3, 41, out)
        cv.px[x0, 2] = (0, 0, 0, 0)
        cv.px[x1, 2] = (0, 0, 0, 0)
        cv.set(x0 + 1, 3, out)
        cv.set(x1 - 1, 3, out)
        # Sunlit top-left highlight & recessed Astro top vent/marquee cartridge
        cv.hline(x0 + 2, x1 - 2, 3, C("white", 6))
        cv.rect(x0 + 3, 4, x1 - 3, 6, C("coolwhite", 3))
        badge_col = C("teal", 4) if not is_p2 else C("pink", 4)
        cv.rect(x0 + 5, 4, x1 - 5, 5, badge_col)
        cv.set(x0 + 6, 4, C("white", 6))
        # Crisp 1px front roof edge + 1px under-hood eave shadow
        cv.hline(x0 + 1, x1 - 1, 8, C("white", 6))
        cv.hline(x0 + 1, x1 - 1, 9, C("coolwhite", 1))

        # Speaker & Astro neon header strip (y=10..11)
        cv.rect(x0 + 1, 10, x1 - 1, 11, C("white", 4))
        for sx in (x0 + 3, x0 + 5, x1 - 5, x1 - 3):
            cv.set(sx, 10, C("kuro", 1))
        cv.hline(x0 + 7, x1 - 7, 10, C("pink", 4))
        cv.hline(x0 + 7, x1 - 7, 11, C("teal", 4))

        # White side pillars flanking recessed CRT bezel (y=12..24)
        cv.rect(x0 + 1, 12, x1 - 1, 24, C("white", 4))
        cv.vline(x0 + 1, 12, 24, C("white", 6))
        cv.vline(x1 - 1, 12, 24, C("coolwhite", 2))

        # Angled CRT Bezel & crisp 2D Fighting-Game Screen (x0+3..x1-3, y=12..23)
        cv.rect(x0 + 2, 12, x1 - 2, 23, C("kuro", 1))
        cv.rect(x0 + 3, 13, x1 - 3, 22, C("navy", 2))
        # Sky & dojo stage floor inside CRT
        cv.rect(x0 + 3, 13, x1 - 3, 19, C("blue", 3))
        cv.hline(x0 + 3, x1 - 3, 18, C("teal", 3))
        cv.rect(x0 + 3, 20, x1 - 3, 22, C("cedar", 3))
        cv.hline(x0 + 3, x1 - 3, 20, C("cedar", 5))
        # Fighting HUD health bars + KO timer
        cv.hline(x0 + 4, x0 + 8, 14, C("yellow", 4))
        cv.set(x0 + 4, 14, C("red", 3))
        cv.set(x0 + 9, 14, C("white", 6))
        cv.hline(x0 + 10, x1 - 4, 14, C("yellow", 4))
        cv.set(x1 - 4, 14, C("red", 3))
        # Pixel fighters: P1 white gi + cyan fireball vs P2 crimson gi
        # P1 fighter (left)
        cv.set(x0 + 6, 16, C("kinari", 4))
        cv.set(x0 + 6, 15, C("red", 4))  # headband
        cv.rect(x0 + 5, 17, x0 + 7, 19, C("white", 6))
        cv.set(x0 + 5, 20, C("white", 5))
        cv.set(x0 + 7, 20, C("white", 5))
        # Glowing Hadouken fireball
        fx = x0 + 9 if not is_p2 else x0 + 10
        cv.rect(fx, 17, fx + 1, 18, C("glass", 6))
        cv.set(fx - 1, 17, C("teal", 4))
        cv.set(fx + 2, 18, C("teal", 5))
        # P2 fighter (right)
        cv.set(x1 - 6, 16, C("kinari", 4))
        cv.rect(x1 - 7, 17, x1 - 5, 19, C("red", 3))
        cv.set(x1 - 6, 18, C("yellow", 4))
        cv.set(x1 - 7, 20, C("red", 2))
        cv.set(x1 - 5, 20, C("red", 2))
        # CRT glass top-left glint
        cv.set(x0 + 4, 13, C("glass", 5))
        cv.set(x0 + 5, 13, C("glass", 4))

        # Projecting 3/4 Control Panel Shelf (y=24..29, 6px deep Class A deck!)
        px0, px1 = x0 - 1, x1 + 1
        cv.rect(px0, 24, px1, 29, C("white", 5))
        cv.hline(px0, px1, 24, C("coolwhite", 1))
        cv.vline(px0, 24, 29, out)
        cv.vline(px1, 24, 29, out)
        # Astro green/pink control overlay strip
        cv.rect(px0 + 2, 25, px1 - 2, 27, C("coolwhite", 4))
        cv.hline(px0 + 2, px1 - 2, 25, C("teal", 4) if not is_p2 else C("pink", 4))
        # 1P & 2P ball-top joysticks + 6 candy arcade buttons
        jcol = C("pink", 4) if not is_p2 else C("teal", 4)
        cv.set(px0 + 4, 27, C("steel", 2))
        cv.set(px0 + 4, 26, jcol)
        cv.set(px0 + 6, 26, C("red", 4))
        cv.set(px0 + 7, 26, C("yellow", 4))
        cv.set(px0 + 8, 26, C("blue", 4))
        cv.set(px0 + 6, 27, C("green", 4))
        cv.set(px0 + 7, 27, C("pink", 4))
        cv.set(px0 + 8, 27, C("teal", 4))
        # Right-side 2P mini stick/buttons on wide panel
        cv.set(px0 + 12, 27, C("steel", 2))
        cv.set(px0 + 12, 26, C("green", 4) if not is_p2 else C("yellow", 4))
        cv.set(px0 + 14, 26, C("red", 4))
        cv.set(px0 + 15, 26, C("yellow", 4))
        cv.set(px0 + 16, 26, C("blue", 4))
        # Crisp front lip + overhang shadow
        cv.hline(px0 + 1, px1 - 1, 28, C("white", 6))
        cv.hline(px0, px1, 29, out)
        cv.hline(x0 + 1, x1 - 1, 30, C("coolwhite", 1))

        # Lower White Candy Cabinet Base + Coin Door (y=31..41)
        cv.rect(x0 + 1, 31, x1 - 1, 40, C("white", 4))
        cv.vline(x0 + 1, 31, 40, C("white", 5))
        cv.vline(x1 - 1, 31, 40, C("coolwhite", 2))
        # Astro diagonal side stripe accents
        cv.vline(x0 + 2, 32, 38, C("teal", 4))
        cv.vline(x0 + 3, 33, 39, C("pink", 4))
        # Central Steel Coin Box & glowing 100-yen reject button
        cx0, cx1 = x0 + 8, x0 + 13
        cv.box(cx0, 32, cx1, 39, C("steel", 3), C("steel", 1), C("steel", 4), C("steel", 2))
        cv.set(cx0 + 2, 34, C("red", 4))
        cv.set(cx0 + 3, 34, C("kuro", 0))
        cv.rect(cx0 + 2, 37, cx0 + 3, 38, C("kuro", 1))
        cv.hline(x0, x1, 41, out)

    draw_one_candy(3, False)
    draw_one_candy(25, True)
    # Recessed dark shadow gap between the two separate candy cabinets (keeps twin top hoods distinct!)
    cv.rect(23, 9, 24, 41, C("kuro", 1))
    cv.vline(23, 10, 40, C("coolwhite", 0))

    # Two Iconic Japanese Arcade Velvet Round Stools in front (cx=13, cx=35)
    for scx, v_ramp in ((13, "red"), (35, "pink")):
        # Rear legs (higher & darker for 3/4 depth)
        cv.vline(scx - 3, 39, 43, C("steel", 1))
        cv.vline(scx + 3, 39, 43, C("steel", 1))
        cv.hline(scx - 3, scx + 3, 42, C("steel", 2))
        # Front legs (lower & brighter chrome)
        cv.vline(scx - 4, 39, 45, C("steel", 4))
        cv.vline(scx - 3, 40, 45, C("steel", 2))
        cv.vline(scx + 4, 39, 45, C("steel", 3))
        cv.set(scx - 4, 45, C("kuro", 1))
        cv.set(scx + 4, 45, C("kuro", 1))
        # 5px tall 3/4 elliptical velvet cushion cap (y=35..39)
        cv.rect(scx - 4, 36, scx + 4, 39, C(v_ramp, 1))
        cv.rect(scx - 5, 36, scx + 5, 38, C(v_ramp, 2))
        cv.rect(scx - 4, 35, scx + 4, 37, C(v_ramp, 3))
        cv.hline(scx - 3, scx + 2, 35, C(v_ramp, 4))
        cv.hline(scx - 2, scx + 1, 36, C(v_ramp, 5))
        # Outline rim of cushion
        cv.hline(scx - 4, scx + 4, 34, C(v_ramp, 0))
        cv.set(scx - 5, 35, C(v_ramp, 0))
        cv.set(scx + 5, 35, C(v_ramp, 0))
        cv.set(scx - 5, 38, C(v_ramp, 0))
        cv.set(scx + 5, 38, C(v_ramp, 0))
        cv.hline(scx - 4, scx + 4, 39, C(v_ramp, 0))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c15-arcade-upright-r (2x3 = 32x48, Class A)
# Classic 80s/90s upright neon arcade cabinet with marquee, space-shooter screen & twin sticks
# ---------------------------------------------------------------------------
def gen_arcade_upright_r() -> Image.Image:
    cv = Canvas(32, 48)
    cv.rect(6, 43, 29, 46, C("asphalt", 0))

    x0, x1 = 4, 27
    out = C("navy", 0)

    # Class A 3/4 Top Roof Plane (y=2..7, 6px deep!) with bright cyan neon T-molding side rails
    cv.rect(x0, 2, x1, 7, C("navy", 2))
    cv.hline(x0 + 1, x1 - 1, 2, out)
    cv.rect(x0 + 2, 3, x1 - 2, 6, C("navy", 3))
    cv.hline(x0 + 2, x1 - 6, 3, C("navy", 4))
    # Roof exhaust fan grille
    cv.rect(12, 4, 19, 5, C("kuro", 1))
    # Neon cyan T-molding running down both vertical edges of the cabinet!
    cv.vline(x0, 3, 44, out)
    cv.vline(x1, 3, 44, out)
    cv.vline(x0 + 1, 3, 43, C("teal", 5))
    cv.vline(x1 - 1, 3, 43, C("teal", 3))
    # Crisp roof front edge
    cv.hline(x0 + 1, x1 - 1, 7, C("teal", 5))

    # Illuminated Colorful Retro Marquee (y=8..13)
    cv.rect(x0 + 2, 8, x1 - 2, 13, C("pink", 2))
    cv.rect(x0 + 3, 9, x1 - 3, 12, C("pink", 4))
    # Pixel logo "GALAXY" starburst in bright yellow/orange/white
    cv.hline(8, 23, 10, C("yellow", 5))
    cv.hline(9, 22, 11, C("orange", 4))
    for gx in (9, 12, 15, 18, 21):
        cv.set(gx, 9, C("white", 6))
        cv.set(gx + 1, 11, C("yellow", 4))
    cv.hline(x0 + 2, x1 - 2, 13, C("kuro", 0))

    # Under-marquee overhang shadow & stereo speaker slots (y=14..15)
    cv.rect(x0 + 2, 14, x1 - 2, 15, C("kuro", 1))
    for sx in (8, 10, 12, 19, 21, 23):
        cv.set(sx, 14, C("kuro", 0))

    # Recessed Vertical Space-Shooter CRT Screen (y=16..27)
    cv.rect(x0 + 2, 16, x1 - 2, 27, C("kuro", 2))
    cv.rect(x0 + 4, 17, x1 - 4, 26, C("navy", 0))
    # Twinkling starfield
    for sx, sy, sc in ((9, 18, "white"), (21, 18, "teal"), (12, 22, "yellow"), (22, 24, "white"), (9, 25, "pink")):
        cv.set(sx, sy, C(sc, 5))
    # Alien invader rows
    for ax in (10, 14, 18, 21):
        cv.hline(ax, ax + 1, 18, C("pink", 4))
        cv.hline(ax, ax + 1, 20, C("green", 4))
    # Boss UFO at top center
    cv.hline(14, 17, 17, C("yellow", 5))
    # Twin laser shots & player starfighter at bottom
    cv.vline(15, 21, 23, C("teal", 5))
    cv.vline(16, 20, 22, C("red", 4))
    cv.hline(14, 17, 25, C("white", 6))
    cv.set(15, 24, C("white", 6))
    cv.set(16, 24, C("blue", 4))
    cv.set(13, 25, C("red", 4))
    cv.set(18, 25, C("red", 4))
    # Bezel instruction card strip + CRT glass reflection
    cv.set(x0 + 5, 17, C("glass", 5))
    cv.hline(x0 + 4, x1 - 4, 27, C("yellow", 3))

    # Projecting 3/4 Control Panel Deck (x=3..28, y=28..33, 6px deep Class A shelf!)
    cv.rect(3, 28, 28, 33, C("navy", 2))
    cv.hline(3, 28, 28, C("navy", 0))
    cv.vline(3, 28, 33, out)
    cv.vline(28, 28, 33, out)
    cv.vline(4, 29, 32, C("teal", 5))
    cv.vline(27, 29, 32, C("teal", 4))
    cv.rect(5, 29, 26, 31, C("navy", 3))
    # 1P Red Stick + buttons & 2P Yellow/Pink Stick + buttons
    cv.set(8, 30, C("steel", 4))
    cv.set(8, 29, C("red", 4))
    cv.set(11, 29, C("yellow", 5))
    cv.set(13, 29, C("pink", 4))
    cv.set(11, 30, C("teal", 5))
    cv.set(17, 30, C("steel", 4))
    cv.set(17, 29, C("yellow", 5))
    cv.set(20, 29, C("red", 4))
    cv.set(22, 29, C("green", 4))
    cv.set(20, 30, C("blue", 4))
    # Crisp neon front edge + under-deck shadow
    cv.hline(4, 27, 32, C("pink", 4))
    cv.hline(3, 28, 33, out)
    cv.hline(x0 + 2, x1 - 2, 34, C("kuro", 0))

    # Lower Cabinet Front + Neon Lightning Side Trim + Twin Coin Door (y=35..44)
    cv.rect(x0 + 2, 35, x1 - 2, 43, C("navy", 1))
    # Retro magenta/orange side art chevrons on front apron corners
    cv.vline(x0 + 2, 35, 43, C("pink", 3))
    cv.vline(x1 - 2, 35, 43, C("navy", 0))
    cv.set(x0 + 3, 37, C("orange", 4))
    cv.set(x0 + 3, 38, C("yellow", 4))
    cv.set(x1 - 3, 37, C("orange", 3))
    # Heavy Steel Dual Coin-Mech Door (x=10..21, y=35..42)
    cv.box(10, 35, 21, 42, C("steel", 2), C("kuro", 0), C("steel", 3), C("steel", 1))
    # Two glowing orange "25¢ / COIN" reject buttons + coin return pockets
    cv.rect(12, 37, 13, 38, C("orange", 4))
    cv.set(12, 37, C("yellow", 5))
    cv.rect(18, 37, 19, 38, C("orange", 4))
    cv.set(18, 37, C("yellow", 5))
    cv.rect(12, 40, 13, 41, C("kuro", 0))
    cv.rect(18, 40, 19, 41, C("kuro", 0))
    cv.hline(x0, x1, 44, out)

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c15-rhythm-dance-pad (3x3 = 48x48, Class B)
# Vibrant Pump/DDR dance-rhythm arcade machine: top canopy + neon screen + side speakers + glowing arrow dance stage
# ---------------------------------------------------------------------------
def gen_rhythm_dance_pad() -> Image.Image:
    cv = Canvas(48, 48)
    # Ground contact shadow for tower & dance floor stage
    cv.rect(4, 43, 46, 46, C("asphalt", 0))
    cv.rect(7, 27, 43, 30, C("asphalt", 0))

    # --- Upper Dance Machine Cabinet (x=5..42, y=2..28) ---
    out = C("kuro", 0)
    # Class B Top Header Canopy (y=2..6, 5px deep 3/4 top cap!)
    cv.rect(5, 2, 42, 6, C("kuro", 3))
    cv.hline(6, 41, 2, out)
    cv.vline(5, 3, 28, out)
    cv.vline(42, 3, 28, out)
    cv.hline(7, 40, 3, C("steel", 5))
    # Top bass lights & strobe pods on canopy
    cv.rect(8, 4, 13, 5, C("pink", 4))
    cv.rect(34, 4, 39, 5, C("teal", 4))
    cv.rect(18, 4, 29, 5, C("kuro", 1))
    cv.hline(6, 41, 6, C("pink", 4))

    # Glowing Neon Marquee Header (y=7..11)
    cv.rect(6, 7, 41, 11, C("navy", 1))
    cv.rect(7, 8, 40, 10, C("pink", 3))
    cv.hline(9, 38, 9, C("yellow", 5))
    for mx in (10, 14, 18, 23, 28, 32, 36):
        cv.set(mx, 8, C("white", 6))
        cv.set(mx + 1, 10, C("teal", 5))
    cv.hline(6, 41, 11, out)

    # Left & Right Speaker Towers (x=6..13 and x=34..41, y=12..28)
    for sx0, ring_ramp in ((6, "teal"), (34, "pink")):
        sx1 = sx0 + 7
        cv.rect(sx0, 12, sx1, 28, C("kuro", 2))
        cv.vline(sx0, 12, 28, C(ring_ramp, 4))
        cv.vline(sx1, 12, 28, C("kuro", 1))
        # Upper woofer cone with glowing LED ring
        cv.rect(sx0 + 2, 13, sx1 - 2, 17, C(ring_ramp, 4))
        cv.rect(sx0 + 3, 14, sx1 - 3, 16, C("kuro", 0))
        cv.set(sx0 + 3, 14, C(ring_ramp, 5))
        # Lower subwoofer + equalizer bars
        cv.rect(sx0 + 2, 19, sx1 - 2, 23, C(ring_ramp, 3))
        cv.rect(sx0 + 3, 20, sx1 - 3, 22, C("kuro", 0))
        for bx, bc in ((sx0 + 2, "green"), (sx0 + 3, "yellow"), (sx0 + 4, "orange"), (sx0 + 5, "red")):
            cv.vline(bx, 25, 27, C(bc, 4))

    # Central Slim-Bezel Widescreen Rhythm Display (x=14..33, y=12..23 — Class B slim monitor bezel!)
    cv.rect(14, 12, 33, 23, C("kuro", 1))
    cv.rect(15, 13, 32, 22, C("navy", 0))
    # Target receptor row at top of screen
    for ax, ac in ((17, "pink"), (20, "teal"), (23, "yellow"), (27, "teal"), (30, "pink")):
        cv.set(ax, 14, C(ac, 5))
        cv.vline(ax, 15, 21, C("navy", 1))
    # Falling glowing dance arrows + "MAX 573!" combo burst
    cv.rect(16, 17, 18, 18, C("pink", 4))
    cv.rect(20, 19, 21, 20, C("teal", 5))
    cv.rect(26, 16, 28, 17, C("green", 5))
    cv.rect(29, 20, 31, 21, C("yellow", 5))
    cv.hline(21, 26, 17, C("yellow", 5))
    cv.hline(22, 25, 18, C("white", 6))

    # Selection Button Bar & Coin Console under screen (x=14..33, y=24..28)
    cv.rect(14, 24, 33, 28, C("kuro", 2))
    cv.hline(14, 33, 24, C("steel", 5))
    for bx, bc in ((16, "green"), (18, "yellow"), (23, "red"), (28, "yellow"), (30, "green")):
        cv.set(bx, 25, C(bc, 4))
    cv.rect(21, 26, 26, 28, C("steel", 2))
    cv.set(22, 27, C("red", 4))

    # --- Extended Foreground 3/4 Dance Stage Platform (x=3..44, y=29..45) ---
    # Deep 14px 3/4 horizontal floor deck (y=29..42) + 3px front steel bevel skirt (y=43..45)
    cv.rect(3, 29, 44, 42, C("steel", 2))
    cv.hline(3, 44, 29, C("steel", 4))
    cv.vline(3, 29, 45, out)
    cv.vline(44, 29, 45, out)
    cv.vline(23, 29, 42, C("kuro", 1))
    cv.vline(24, 29, 42, C("kuro", 1))

    # Twin Chrome Rear Safety Grab-Bars (thin 2px tubular steel arches at back of 1P/2P pads)
    for gx0 in (8, 28):
        gx1 = gx0 + 11
        cv.hline(gx0 + 1, gx1 - 1, 26, C("steel", 6))
        cv.hline(gx0 + 1, gx1 - 1, 27, C("steel", 3))
        cv.vline(gx0, 27, 30, C("steel", 5))
        cv.vline(gx1, 27, 30, C("steel", 4))

    # 1P (left: x=5..21) & 2P (right: x=26..42) 3x3 Dance Arrow Grids!
    def draw_pad_grid(px0: int) -> None:
        # 3 cols x 3 rows of 5x4 px floor panels inside steel dividers
        panel_specs = [
            # (col, row, ramp, lit_level, dir_kind)
            (0, 0, "pink", 4, "ul"),     # Up-Left neon magenta
            (1, 0, "red", 4, "up"),      # Up red/pink
            (2, 0, "pink", 4, "ur"),     # Up-Right neon magenta
            (0, 1, "teal", 5, "left"),   # Left electric cyan
            (1, 1, "yellow", 4, "mid"),  # Center gold stomp pad
            (2, 1, "teal", 5, "right"),  # Right electric cyan
            (0, 2, "blue", 4, "dl"),     # Down-Left blue
            (1, 2, "teal", 4, "down"),   # Down cyan/blue pad
            (2, 2, "blue", 4, "dr"),     # Down-Right blue
        ]
        for gc, gr, ramp, lvl, dkind in panel_specs:
            bx = px0 + gc * 6
            by = 30 + gr * 4
            cv.rect(bx, by, bx + 4, by + 3, C(ramp, lvl))
            cv.hline(bx, bx + 4, by, C(ramp, min(5, lvl + 1)))
            w6, w5 = C("white", 6), C("white", 5)
            if dkind == "up":
                cv.set(bx + 2, by + 1, w6)
                cv.hline(bx + 1, bx + 3, by + 2, w5)
            elif dkind == "down":
                cv.hline(bx + 1, bx + 3, by + 1, w6)
                cv.set(bx + 2, by + 2, w5)
            elif dkind == "left":
                cv.set(bx + 1, by + 1, w6)
                cv.set(bx + 2, by + 1, w5)
                cv.set(bx + 2, by + 2, w5)
            elif dkind == "right":
                cv.set(bx + 3, by + 1, w6)
                cv.set(bx + 2, by + 1, w5)
                cv.set(bx + 2, by + 2, w5)
            elif dkind in ("ul", "dl"):
                cv.set(bx + 1, by + (1 if dkind == "ul" else 2), w6)
                cv.set(bx + 2, by + 1, w5)
                cv.set(bx + 2, by + 2, w5)
            elif dkind in ("ur", "dr"):
                cv.set(bx + 3, by + (1 if dkind == "ur" else 2), w6)
                cv.set(bx + 2, by + 1, w5)
                cv.set(bx + 2, by + 2, w5)
            else:
                cv.rect(bx + 1, by + 1, bx + 3, by + 2, C("yellow", 5))
                cv.set(bx + 2, by + 1, w6)

    draw_pad_grid(5)
    draw_pad_grid(26)

    # Front Steel Bevel Skirt with Yellow/Black Arcade Stage Caution Stripes (y=43..45)
    cv.hline(4, 43, 42, C("steel", 5))
    cv.rect(4, 43, 43, 44, C("kuro", 1))
    for hx in range(5, 42, 4):
        cv.set(hx, 43, C("yellow", 4))
        cv.set(hx + 1, 43, C("yellow", 4))
        cv.set(hx + 1, 44, C("yellow", 3))
        cv.set(hx + 2, 44, C("yellow", 3))
    cv.hline(3, 44, 45, out)

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c15-racing-sit-cab (3x3 = 48x48, Class A)
# Red-and-black sit-in arcade racing simulator: canopy + track screen + wheel & shifter + bucket seat
# ---------------------------------------------------------------------------
def gen_racing_sit_cab() -> Image.Image:
    cv = Canvas(48, 48)
    cv.rect(7, 42, 43, 46, C("asphalt", 0))

    out = C("kuro", 0)
    r_out = C("red", 0)

    # --- Upper Crimson Racing Monitor & Dashboard Tower (x=7..40, y=2..30) ---
    # Class A 3/4 Top Canopy Roof (y=2..7, 6px deep!)
    cv.rect(7, 2, 40, 7, C("red", 3))
    cv.hline(8, 39, 2, r_out)
    cv.vline(7, 3, 31, r_out)
    cv.vline(40, 3, 31, r_out)
    cv.hline(8, 38, 3, C("red", 5))
    # Central dark carbon scoop & checkered racing stripe on roof
    cv.rect(16, 3, 31, 6, C("kuro", 2))
    for cx in range(17, 31, 2):
        cv.set(cx, 4, C("white", 6))
        cv.set(cx + 1, 5, C("white", 5))
    cv.hline(8, 39, 7, C("red", 4))

    # Glowing "TURBO GP" Checkered Marquee (y=8..11)
    cv.rect(8, 8, 39, 11, C("kuro", 1))
    cv.rect(10, 9, 37, 10, C("yellow", 4))
    for mx in (11, 14, 18, 22, 26, 30, 34):
        cv.set(mx, 9, C("red", 4))
        cv.set(mx + 1, 10, C("white", 6))
    cv.hline(8, 39, 11, out)

    # Widescreen Racing Track Display (x=9..38, y=12..22)
    cv.rect(8, 12, 39, 23, C("kuro", 1))
    # Sky & horizon mountains
    cv.rect(10, 13, 37, 16, C("blue", 4))
    cv.hline(10, 37, 13, C("blue", 5))
    cv.hline(10, 37, 16, C("green", 4))
    cv.set(15, 15, C("tile", 5))
    cv.set(16, 15, C("white", 6))
    cv.set(30, 15, C("tile", 5))
    # Perspective asphalt race track + red/white apex rumble curbs!
    cv.rect(10, 17, 37, 22, C("lawn", 3))
    for ry, lx, rx in ((17, 20, 27), (18, 18, 29), (19, 16, 31), (20, 14, 33), (21, 12, 35), (22, 11, 36)):
        cv.hline(lx, rx, ry, C("asphalt", 3))
        curb_c = C("red", 4) if ry % 2 == 0 else C("white", 6)
        cv.set(lx, ry, curb_c)
        cv.set(rx, ry, curb_c)
        if ry % 2 == 1:
            cv.set(23, ry, C("white", 6))
    # Rival yellow race car ahead + player red hood & '1ST' HUD
    cv.rect(22, 18, 25, 19, C("yellow", 5))
    cv.set(22, 19, C("red", 4))
    cv.set(25, 19, C("red", 4))
    cv.rect(11, 14, 13, 15, C("yellow", 5))
    cv.hline(33, 36, 14, C("teal", 5))

    # Projecting 3/4 Carbon Dashboard, Circular Steering Wheel & 4-Speed Shifter (y=23..30)
    cv.rect(8, 23, 39, 29, C("kuro", 2))
    cv.hline(8, 39, 23, C("kuro", 4))
    # Glowing digital tachometer & speed cluster behind wheel
    cv.hline(17, 20, 24, C("green", 4))
    cv.hline(21, 23, 24, C("yellow", 5))
    cv.hline(24, 26, 24, C("red", 4))
    cv.rect(11, 25, 14, 27, C("teal", 4))
    cv.set(12, 26, C("white", 6))
    # Sculpted Round 9x6 Racing Steering Wheel Ring (cx=22, cy=27) — open upper rim + T-spokes!
    cv.hline(19, 25, 25, C("kuro", 0))
    cv.hline(19, 25, 30, C("kuro", 0))
    cv.vline(18, 26, 29, C("kuro", 0))
    cv.vline(26, 26, 29, C("kuro", 0))
    cv.vline(19, 26, 29, C("kuro", 3))
    cv.vline(25, 26, 29, C("kuro", 2))
    cv.hline(20, 24, 28, C("steel", 4))  # horizontal metal spokes
    cv.vline(22, 28, 29, C("steel", 4))  # lower vertical spoke
    cv.set(22, 25, C("red", 5))          # red rally top center marker
    cv.set(22, 28, C("red", 4))          # center horn badge
    # Right-side H-Gate Gear Shifter Pod (x=30..36, y=25..30)
    cv.box(30, 25, 36, 30, C("steel", 2), out)
    cv.vline(33, 25, 28, C("steel", 5))
    cv.rect(32, 23, 34, 25, C("red", 4))
    cv.set(32, 23, C("red", 5))

    # Footwell with gleaming Chrome Gas/Brake/Clutch Pedals (y=30..33)
    cv.rect(12, 30, 35, 34, C("kuro", 0))
    for px in (15, 28, 31):
        cv.rect(px, 31, px + 1, 32, C("steel", 5))

    # --- Lower Simulator Sled Side-Pods (Class A 6px 3/4 top fenders y=31..36 + vertical skirt y=37..44) ---
    for sx0, sx1 in ((5, 13), (34, 42)):
        # 6px 3/4 Top Fender Plane!
        cv.rect(sx0, 31, sx1, 36, C("red", 4))
        cv.hline(sx0, sx1, 31, r_out)
        cv.vline(sx0, 31, 44, r_out)
        cv.vline(sx1, 31, 44, r_out)
        cv.hline(sx0 + 1, sx1 - 1, 32, C("red", 5))
        # White racing number stripe on top plane
        cv.hline(sx0 + 2, sx1 - 2, 34, C("white", 6))
        cv.hline(sx0 + 1, sx1 - 1, 36, C("red", 5))
        # Front vertical skirt (y=37..44)
        cv.rect(sx0 + 1, 37, sx1 - 1, 43, C("red", 2))
        cv.hline(sx0 + 2, sx1 - 2, 39, C("yellow", 4))
        cv.hline(sx0 + 1, sx1 - 1, 43, C("kuro", 1))
        cv.hline(sx0, sx1, 44, out)

    # Connecting dark steel floor sled rails
    cv.rect(14, 41, 33, 44, C("kuro", 1))
    cv.hline(14, 33, 44, out)

    # --- Contoured Recaro-Style Red/Black Sport Bucket Seat (cx=22, y=31..45) ---
    # Tapered Headrest Top Cap (x=19..26, y=31..33)
    cv.rect(19, 31, 26, 33, C("red", 4))
    cv.hline(19, 26, 31, r_out)
    cv.hline(20, 25, 32, C("red", 5))
    cv.vline(18, 32, 33, r_out)
    cv.vline(27, 32, 33, r_out)
    # Flared Shoulder Bolster Wings + Twin Racing Harness Slots (x=16..29, y=34..37)
    cv.rect(16, 34, 29, 37, C("red", 3))
    cv.vline(16, 34, 38, r_out)
    cv.vline(29, 34, 38, r_out)
    cv.hline(17, 28, 34, C("red", 4))
    cv.rect(19, 35, 21, 36, C("steel", 5))
    cv.set(20, 35, C("kuro", 0))
    cv.rect(24, 35, 26, 36, C("steel", 5))
    cv.set(25, 35, C("kuro", 0))
    # Contoured Waist & Deep Cushion Base (x=17..28 -> x=16..29, y=38..45)
    cv.rect(17, 38, 28, 41, C("kuro", 2))
    cv.vline(17, 38, 41, r_out)
    cv.vline(28, 38, 41, r_out)
    cv.vline(18, 38, 41, C("red", 4))
    cv.vline(27, 38, 41, C("red", 2))
    # Ribbed dark alcantara center spine
    cv.hline(20, 25, 39, C("kuro", 3))
    cv.hline(20, 25, 41, C("kuro", 1))
    # Lower bucket seat base shell (y=42..45)
    cv.rect(16, 42, 29, 44, C("red", 2))
    cv.vline(16, 42, 44, r_out)
    cv.vline(29, 42, 44, r_out)
    cv.hline(18, 27, 42, C("red", 4))
    cv.rect(19, 43, 26, 44, C("kuro", 2))
    cv.hline(17, 28, 45, out)

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c15-claw-crane-twin (3x3 = 48x48, Class A)
# Illuminated pink-and-cyan dual UFO-catcher claw machine packed with pastel plushies & steel claws
# ---------------------------------------------------------------------------
def gen_claw_crane_twin() -> Image.Image:
    cv = Canvas(48, 48)
    cv.rect(5, 42, 46, 46, C("asphalt", 0))

    x0, x1 = 3, 44
    p_out = C("pink", 0)
    t_out = C("teal", 0)

    # Class A 3/4 Top Roof Canopy (y=2..7, 6px deep!)
    cv.rect(x0, 2, x1, 7, C("pink", 4))
    cv.hline(x0 + 1, x1 - 1, 2, p_out)
    cv.vline(x0, 3, 44, p_out)
    cv.vline(x1, 3, 44, p_out)
    cv.hline(x0 + 2, x1 - 2, 3, C("pink", 5))
    # Cyan skylight accent panels on top plane
    cv.rect(7, 4, 21, 6, C("teal", 4))
    cv.hline(7, 21, 4, C("teal", 5))
    cv.rect(26, 4, 40, 6, C("teal", 4))
    cv.hline(26, 40, 4, C("teal", 5))
    cv.hline(x0 + 1, x1 - 1, 7, C("white", 6))

    # Illuminated Dual UFO Catcher Marquee (y=8..12)
    cv.rect(x0 + 1, 8, x1 - 1, 12, C("pink", 3))
    cv.rect(6, 9, 21, 11, C("white", 6))
    cv.rect(26, 9, 41, 11, C("white", 6))
    # Cute pixel stars & pink/cyan lettering inside dual marquee signs
    for sx in (8, 12, 16, 19, 28, 32, 36, 39):
        cv.set(sx, 10, C("pink", 4) if sx % 2 == 0 else C("teal", 4))
    cv.rect(22, 9, 25, 11, C("yellow", 5))
    cv.hline(x0 + 1, x1 - 1, 12, p_out)

    # Brightly Lit Twin Glass Showcase Chambers (y=13..30)
    # Left Bay: x=5..22, Center LED Pillar: x=23..24, Right Bay: x=25..42
    cv.rect(x0 + 1, 13, x1 - 1, 30, C("white", 5))
    for bx0, bx1 in ((5, 22), (25, 42)):
        cv.rect(bx0, 13, bx1, 30, C("glass", 1))
        # Illuminated pastel back wall & vertical LED strips
        cv.rect(bx0 + 1, 14, bx1 - 1, 29, C("glass", 2))
        cv.vline(bx0, 13, 30, C("teal", 5))
        cv.vline(bx1, 13, 30, C("pink", 5))
        # Overhead gantry steel rail
        cv.hline(bx0 + 1, bx1 - 1, 14, C("steel", 4))
        # Diagonal glass reflection sparkle
        cv.set(bx0 + 2, 16, C("glass", 6))
        cv.set(bx0 + 3, 15, C("glass", 6))
        cv.set(bx1 - 3, 18, C("glass", 5))

    # Left UFO Claw (cx=14, lowered toward plushies!)
    cv.vline(14, 14, 17, C("steel", 5))
    cv.rect(12, 17, 16, 18, C("pink", 4))
    cv.hline(13, 15, 17, C("pink", 5))
    cv.set(11, 19, C("steel", 5))
    cv.set(11, 20, C("steel", 6))
    cv.set(12, 21, C("steel", 5))
    cv.set(17, 19, C("steel", 5))
    cv.set(17, 20, C("steel", 4))
    cv.set(16, 21, C("steel", 5))
    cv.vline(14, 19, 20, C("steel", 4))

    # Right UFO Claw (cx=34, poised high!)
    cv.vline(34, 14, 15, C("steel", 5))
    cv.rect(32, 15, 36, 16, C("teal", 4))
    cv.hline(33, 35, 15, C("teal", 5))
    cv.set(31, 17, C("steel", 6))
    cv.set(31, 18, C("steel", 5))
    cv.set(37, 17, C("steel", 5))
    cv.set(37, 18, C("steel", 4))
    cv.set(34, 17, C("steel", 4))

    # Adorable Pastel Plushie Heap inside Left & Right Bays (y=21..29)
    def draw_plush(cx: int, cy: int, ramp: str, ears: str = "round") -> None:
        cv.rect(cx - 2, cy - 1, cx + 2, cy + 2, C(ramp, 4))
        cv.hline(cx - 1, cx + 1, cy - 2, C(ramp, 5))
        if ears == "bunny":
            cv.vline(cx - 1, cy - 4, cy - 2, C(ramp, 4))
            cv.vline(cx + 1, cy - 4, cy - 2, C(ramp, 5))
        elif ears == "cat":
            cv.set(cx - 2, cy - 2, C(ramp, 5))
            cv.set(cx + 2, cy - 2, C(ramp, 4))
        # Cute tiny pixel eyes & blush/belly
        cv.set(cx - 1, cy, C("ink", 0))
        cv.set(cx + 1, cy, C("ink", 0))
        cv.set(cx, cy + 1, C("white", 6))

    # Left bay plushies (prize drop chute at x=6..9, plush mountain at x=10..21)
    draw_plush(12, 24, "yellow", "cat")
    draw_plush(18, 24, "teal", "round")
    draw_plush(15, 27, "pink", "bunny")
    draw_plush(20, 27, "cream", "cat")
    # Prize drop chute acrylic box (front-left of left bay)
    cv.rect(6, 25, 9, 29, C("glass", 0))
    cv.hline(6, 9, 25, C("glass", 5))
    cv.vline(9, 25, 29, C("glass", 5))

    # Right bay plushies (plush mountain at x=26..37, prize drop chute at x=38..41)
    draw_plush(28, 24, "pink", "bunny")
    draw_plush(34, 24, "blue", "round")
    draw_plush(30, 27, "yellow", "cat")
    draw_plush(35, 27, "teal", "cat")
    cv.rect(38, 25, 41, 29, C("glass", 0))
    cv.hline(38, 41, 25, C("glass", 5))
    cv.vline(38, 25, 29, C("glass", 5))

    # Central vertical divider pillar
    cv.rect(23, 13, 24, 30, C("white", 5))

    # Projecting 3/4 Control Button Deck (x=2..45, y=31..35, 5px deep Class A shelf!)
    cv.rect(2, 31, 45, 35, C("teal", 4))
    cv.hline(2, 45, 31, t_out)
    cv.vline(2, 31, 35, t_out)
    cv.vline(45, 31, 35, t_out)
    cv.hline(3, 44, 32, C("teal", 5))
    # Glowing round 1P & 2P "① MOVE" and "② CATCH" dome buttons!
    for bx in (11, 16, 31, 36):
        b_ramp = "pink" if bx in (11, 31) else "yellow"
        cv.rect(bx, 32, bx + 2, 33, C(b_ramp, 4))
        cv.set(bx + 1, 32, C("white", 6))
    cv.hline(3, 44, 34, C("white", 6))
    cv.hline(2, 45, 35, t_out)

    # Lower Pastel Pink-and-White Cabinet Base + Prize Flap Doors + Coin Slot (y=36..44)
    cv.rect(x0 + 1, 36, x1 - 1, 43, C("white", 5))
    cv.hline(x0 + 1, x1 - 1, 36, C("pink", 2))
    cv.rect(x0 + 1, 41, x1 - 1, 43, C("pink", 4))
    # Two dark recessed Prize Retrieval Doors
    for dx0 in (6, 35):
        cv.box(dx0, 37, dx0 + 6, 42, C("kuro", 1), C("pink", 1), C("kuro", 2), C("kuro", 0))
        cv.hline(dx0 + 2, dx0 + 4, 39, C("teal", 5))
    # Central Coin / Bill Acceptor Panel
    cv.box(21, 37, 26, 42, C("steel", 3), C("steel", 1), C("steel", 5), C("steel", 2))
    cv.set(22, 38, C("red", 4))
    cv.set(24, 38, C("green", 4))
    cv.hline(x0, x1, 44, p_out)

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c15-basketball-arc (2x3 = 32x48, Class C)
# Tall cage-netted arcade street-basketball hoop machine with red countdown scoreboard & mini basketballs
# ---------------------------------------------------------------------------
def gen_basketball_arc() -> Image.Image:
    cv = Canvas(32, 48)
    cv.rect(5, 42, 29, 46, C("asphalt", 0))

    # --- Rear Backboard & LED Scoreboard Tower (x=5..26, y=2..23) ---
    # Tubular top steel arch & compact LED Scoreboard box (Class C thin steel frame + 3px cap)
    cv.rect(6, 2, 25, 4, C("kuro", 3))
    cv.hline(7, 24, 2, C("kuro", 0))
    cv.hline(7, 23, 3, C("steel", 4))
    # Glowing Red Countdown & High-Score Board (y=5..10)
    cv.box(6, 5, 25, 11, C("kuro", 0), C("kuro", 2))
    # Left timer "28" in bright red LED, Right score "94" in bright yellow LED
    draw_digit_3x5(cv, 8, 6, "2", C("red", 4))
    draw_digit_3x5(cv, 12, 6, "8", C("red", 4))
    cv.set(16, 7, C("teal", 5))
    cv.set(16, 9, C("teal", 5))
    draw_digit_3x5(cv, 18, 6, "9", C("yellow", 5))
    draw_digit_3x5(cv, 22, 6, "4", C("yellow", 5))

    # Classic White & Crimson Basketball Backboard (x=7..24, y=12..20)
    cv.box(7, 12, 24, 20, C("white", 5), C("red", 3), C("white", 6), C("coolwhite", 3))
    # Red shooter's target square behind rim
    cv.box(12, 14, 19, 18, C("white", 5), C("red", 4))

    # Sloped dark tarp/rubber ball-return ramp (y=21..35) — drawn BEFORE hoop net so net hangs in front!
    for ry in range(21, 36):
        inset = 6 if ry < 26 else (5 if ry < 30 else 4)
        tone = 1 if ry < 25 else (2 if ry < 31 else 3)
        cv.hline(inset, 31 - inset, ry, C("kuro", tone))
        # Yellow lane guide stripes along ramp
        cv.set(inset + 2, ry, C("yellow", 3 if ry < 28 else 4))
        cv.set(29 - inset, ry, C("yellow", 3 if ry < 28 else 4))

    # Projecting 3/4 Orange Steel Hoop Rim + Crisscross White Cord Net hanging cleanly over dark chute!
    cv.hline(12, 19, 18, C("orange", 4))
    cv.hline(11, 20, 19, C("orange", 5))
    cv.hline(12, 19, 20, C("orange", 2))
    for ny, nx0, nx1 in ((21, 12, 19), (22, 13, 18), (23, 13, 18), (24, 14, 17)):
        for nx in range(nx0, nx1 + 1, 2):
            px_x = min(nx1, nx + (ny % 2))
            cv.set(px_x, ny, C("white", 6) if ny < 23 else C("coolwhite", 4))

    # --- Rear vertical tubular frame posts (x=5..6 and x=25..26, darker steel for 3/4 depth) ---
    cv.vline(5, 4, 34, C("kuro", 1))
    cv.vline(6, 4, 30, C("steel", 2))
    cv.vline(25, 4, 30, C("steel", 1))
    cv.vline(26, 4, 34, C("kuro", 1))

    # Open Diamond Wire Cage Mesh along left (x=3..6) & right (x=25..28) wings (y=13..35)
    for my in range(13, 35):
        # Diagonal step from rear post (x=5/26 at y=13) to front post (x=3/28 at y=23)
        fx_l = 5 if my < 16 else (4 if my < 20 else 3)
        fx_r = 26 if my < 16 else (27 if my < 20 else 28)
        for mx in range(fx_l, 7):
            if (mx + my) % 2 == 0:
                cv.set(mx, my, C("steel", 3))
        for mx in range(25, fx_r + 1):
            if (mx + my) % 2 == 0:
                cv.set(mx, my, C("steel", 2))

    # Front Tubular Steel Posts (x=3..4 and x=27..28, y=21..45 — brighter forward steel!)
    for px, hi, sh in ((3, "steel", "kuro"), (27, "steel", "kuro")):
        cv.vline(px, 21, 45, C(sh, 0))
        cv.vline(px + 1 if px == 3 else px, 21, 45, C(hi, 4 if px == 3 else 3))
        cv.set(px, 45, C("kuro", 1))
    cv.vline(3, 21, 45, C("kuro", 0))
    cv.vline(4, 21, 45, C("steel", 4))
    cv.vline(27, 21, 45, C("steel", 3))
    cv.vline(28, 21, 45, C("kuro", 0))

    # Mini Orange Basketballs! (1 rolling mid-ramp + 3 queued at front stopper tray!)
    def draw_bball(cx: int, cy: int) -> None:
        cv.rect(cx - 1, cy - 2, cx + 1, cy + 2, C("orange", 3))
        cv.rect(cx - 2, cy - 1, cx + 2, cy + 1, C("orange", 3))
        cv.set(cx - 1, cy - 1, C("orange", 5))
        cv.set(cx, cy - 1, C("orange", 4))
        # Crisp dark basketball rib seam
        cv.hline(cx - 1, cx + 1, cy, C("orange", 1))
        cv.set(cx, cy + 1, C("orange", 1))
        cv.set(cx + 1, cy + 2, C("orange", 0))

    draw_bball(19, 27)  # mid-roll down the chute
    draw_bball(8, 33)
    draw_bball(14, 33)
    draw_bball(21, 33)

    # Front Padded Crimson-and-Yellow Ball Stopper Rail (x=3..28, y=35..37, 3px bar)
    cv.rect(3, 35, 28, 37, C("red", 3))
    cv.hline(4, 27, 35, C("red", 5))
    cv.hline(4, 27, 37, C("red", 0))
    for sx in (7, 11, 15, 19, 23):
        cv.set(sx, 36, C("yellow", 5))

    # Open Lower Tubular Base Frame + Central Coin-Mech Box (y=38..45)
    # Rear horizontal stretcher bar (higher y=41, darker) & front lower stretcher (y=43)
    cv.hline(5, 26, 41, C("steel", 1))
    cv.hline(4, 27, 43, C("steel", 3))
    cv.box(11, 38, 20, 44, C("red", 2), C("kuro", 0), C("red", 3), C("red", 1))
    cv.rect(14, 39, 17, 42, C("steel", 3))
    cv.set(15, 40, C("yellow", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c15-punch-machine-ar (2x3 = 32x48, Class A)
# Bold crimson-and-yellow boxing-punch power machine with leather speed-ball & glowing '999' high score
# ---------------------------------------------------------------------------
def gen_punch_machine_ar() -> Image.Image:
    cv = Canvas(32, 48)
    cv.rect(6, 43, 28, 46, C("asphalt", 0))

    r_out = C("red", 0)
    k_out = C("kuro", 0)

    # --- Heavy Overhanging Upper Score & Punch-Arm Head (x=5..26, y=2..17) ---
    # Class A 3/4 Top Roof Plane (y=2..7, 6px deep!)
    cv.rect(5, 2, 26, 7, C("red", 3))
    cv.hline(6, 25, 2, r_out)
    cv.vline(5, 3, 17, r_out)
    cv.vline(26, 3, 17, r_out)
    cv.hline(6, 24, 3, C("red", 5))
    # Yellow hazard/champion stripe across top roof
    cv.rect(8, 4, 23, 6, C("yellow", 4))
    for hx in range(9, 23, 3):
        cv.vline(hx, 4, 6, C("kuro", 1))
    cv.hline(6, 25, 7, C("yellow", 5))

    # Glowing '999' High-Score LED Face (y=8..17)
    cv.rect(6, 8, 25, 16, C("red", 3))
    cv.vline(6, 8, 16, C("yellow", 4))
    cv.vline(25, 8, 16, C("yellow", 3))
    cv.box(8, 8, 23, 16, C("kuro", 0), C("kuro", 2))
    # Horizontal LED power gauge arc at top of scoreboard (green -> yellow -> orange -> red!)
    cv.hline(10, 12, 9, C("green", 5))
    cv.hline(13, 15, 9, C("yellow", 5))
    cv.hline(16, 18, 9, C("orange", 4))
    cv.hline(19, 21, 9, C("red", 5))
    # Centered blazing "999" in 3x5 LED digits (x=10..20, y=11..15) — crystal clear '999'!
    draw_digit_3x5(cv, 10, 11, "9", C("red", 4))
    draw_digit_3x5(cv, 14, 11, "9", C("red", 5))
    draw_digit_3x5(cv, 18, 11, "9", C("yellow", 5))
    cv.hline(5, 26, 17, r_out)

    # --- Recessed Target Arch & Suspended Leather Pear Speed-Ball (y=18..29) ---
    # Rear upright spine column (x=7..24, y=18..29)
    cv.rect(7, 18, 24, 29, C("kuro", 1))
    cv.vline(7, 18, 29, r_out)
    cv.vline(24, 18, 29, r_out)
    cv.vline(8, 18, 29, C("red", 3))
    cv.vline(23, 18, 29, C("red", 2))
    # Yellow impact chevrons on dark cushioned recess
    for cy in (20, 24, 27):
        cv.set(10, cy, C("yellow", 4))
        cv.set(21, cy, C("yellow", 3))

    # Heavy Steel Pivot Bracket + Pear-Shaped Crimson Leather Speed-Ball (cx=15, y=18..28)
    cv.rect(13, 18, 18, 19, C("steel", 4))
    cv.hline(14, 17, 18, C("steel", 6))
    # Neck of punching bag
    cv.rect(14, 20, 17, 21, C("brick", 3))
    # Round pear belly of punching bag (x=12..19, y=22..27)
    cv.rect(12, 22, 19, 26, C("red", 3))
    cv.rect(13, 21, 18, 27, C("red", 3))
    # Left highlight, vertical leather stitch seam, right deep maroon shadow
    cv.vline(13, 22, 25, C("red", 4))
    cv.set(13, 22, C("red", 5))
    cv.set(14, 22, C("red", 5))
    cv.vline(16, 21, 27, C("red", 1))
    cv.vline(18, 22, 26, C("red", 1))
    cv.vline(19, 22, 26, C("red", 0))
    cv.hline(13, 18, 28, C("red", 0))

    # --- Lower Waist Deck (Class A 5px 3/4 shelf y=29..33) + Pedestal & Steel Step Plate ---
    cv.rect(6, 29, 25, 33, C("yellow", 4))
    cv.hline(6, 25, 29, k_out)
    cv.vline(6, 29, 43, r_out)
    cv.vline(25, 29, 43, r_out)
    cv.hline(7, 24, 30, C("yellow", 5))
    # Glowing crimson "DROP BAG" start button on waist deck
    cv.rect(14, 31, 17, 32, C("red", 4))
    cv.set(15, 31, C("white", 6))
    cv.hline(7, 24, 33, C("orange", 4))

    # Lower Crimson Cabinet Body & Coin Door (y=34..42)
    cv.rect(7, 34, 24, 42, C("red", 3))
    cv.vline(7, 34, 42, C("red", 4))
    cv.vline(24, 34, 42, C("red", 1))
    # Yellow lightning / star trim on sides
    cv.vline(9, 35, 41, C("yellow", 4))
    cv.vline(22, 35, 41, C("yellow", 3))
    cv.box(12, 35, 19, 41, C("steel", 2), k_out, C("steel", 4), C("steel", 1))
    cv.set(14, 37, C("red", 4))
    cv.rect(14, 39, 17, 40, C("kuro", 0))

    # Extending Diamond-Plate Steel Foot Step Mat (x=4..27, y=42..45)
    cv.rect(4, 42, 27, 44, C("steel", 3))
    cv.hline(4, 27, 42, C("steel", 5))
    for dx in range(6, 26, 3):
        cv.set(dx, 43, C("steel", 5))
        cv.set(dx + 1, 44, C("steel", 1))
    cv.hline(4, 27, 45, k_out)

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c15-taiko-drum-arc (3x3 = 48x48, Class A)
# Cheerful red-and-yellow festival Taiko drum rhythm arcade machine with twin white drums & bachi sticks
# ---------------------------------------------------------------------------
def gen_taiko_drum_arc() -> Image.Image:
    cv = Canvas(48, 48)
    cv.rect(5, 42, 46, 46, C("asphalt", 0))

    r_out = C("red", 0)
    k_out = C("kuro", 0)

    # --- Festival Roof Canopy (Class A 6px 3/4 Top Plane y=2..7) + Chochin Lanterns ---
    cv.rect(6, 2, 41, 7, C("red", 3))
    cv.hline(7, 40, 2, r_out)
    cv.vline(6, 3, 26, r_out)
    cv.vline(41, 3, 26, r_out)
    cv.hline(7, 39, 3, C("red", 5))
    # Gold festival ridge & tile ribs on top plane
    cv.rect(10, 4, 37, 6, C("yellow", 4))
    for rx in range(12, 37, 4):
        cv.vline(rx, 4, 6, C("red", 3))
    cv.hline(7, 40, 7, C("yellow", 5))

    # Twin Hanging Red-and-White Festival Lanterns (Chochin) at upper sides (x=3..5 and x=42..44)
    for lx in (3, 42):
        cv.hline(lx, lx + 2, 8, k_out)
        cv.rect(lx, 9, lx + 2, 12, C("red", 4))
        cv.hline(lx, lx + 2, 10, C("white", 6))
        cv.set(lx, 9, C("red", 5))
        cv.hline(lx, lx + 2, 13, C("yellow", 4))

    # Kohaku Red-and-White Striped Festival Marquee + Gold Crest (y=8..12)
    cv.rect(7, 8, 40, 12, C("white", 6))
    for sx in range(7, 40, 4):
        cv.rect(sx, 8, min(40, sx + 1), 11, C("red", 4))
    # Central gold taiko marquee badge
    cv.box(18, 8, 29, 12, C("yellow", 4), r_out, C("yellow", 5), C("orange", 4))
    cv.hline(21, 26, 10, C("red", 4))
    cv.hline(7, 40, 12, r_out)

    # Vibrant Festival Rhythm Screen (x=9..38, y=13..25)
    cv.rect(7, 13, 40, 25, C("red", 3))
    cv.rect(9, 13, 38, 24, C("kuro", 1))
    # Upper festival sky & fireworks
    cv.rect(10, 14, 37, 18, C("blue", 4))
    for fx, fy, fc in ((14, 15, "yellow"), (25, 15, "pink"), (33, 16, "teal")):
        cv.set(fx, fy, C(fc, 5))
        cv.set(fx - 1, fy, C("white", 6))
        cv.set(fx + 1, fy, C(fc, 4))
    # Cute cheering drum mascot on upper-left of screen
    cv.rect(11, 15, 13, 17, C("orange", 4))
    cv.set(12, 16, C("white", 6))
    # Horizontal Taiko Note Highway (y=19..23) with scrolling Red (Don) & Cyan (Ka) drum notes!
    cv.rect(10, 19, 37, 23, C("kuro", 2))
    cv.hline(10, 37, 19, C("yellow", 4))
    # Target hit ring
    cv.rect(12, 20, 14, 22, C("white", 5))
    cv.set(13, 21, C("kuro", 1))
    # Scrolling Don (red) and Ka (cyan) notes!
    for nx, nramp in ((17, "red"), (21, "teal"), (25, "red"), (28, "red"), (32, "teal"), (35, "yellow")):
        cv.rect(nx, 20, nx + 2, 22, C("white", 6))
        cv.rect(nx, 20, nx + 1, 21, C(nramp, 4))
        cv.set(nx + 1, 21, C(nramp, 5))

    # --- Projecting 3/4 Drum Pedestal Deck & Twin Tilted White Taiko Drums (y=26..45) ---
    # Class A 3/4 Yellow-and-Red Drum Stand Shelf (x=4..43, y=26..33)
    cv.rect(4, 26, 43, 33, C("yellow", 4))
    cv.hline(4, 43, 26, r_out)
    cv.vline(4, 26, 44, r_out)
    cv.vline(43, 26, 44, r_out)
    cv.hline(5, 42, 27, C("yellow", 5))

    # Wooden Bachi Drumsticks holstered on outer left (1P red) & outer right (2P blue)!
    # Left holster (x=5..7)
    cv.rect(5, 29, 7, 35, C("red", 3))
    cv.vline(5, 25, 29, C("cedar", 6))
    cv.vline(7, 25, 29, C("cedar", 5))
    cv.set(5, 29, C("red", 5))
    cv.set(7, 29, C("red", 5))
    # Right holster (x=40..42)
    cv.rect(40, 29, 42, 35, C("blue", 3))
    cv.vline(40, 25, 29, C("cedar", 6))
    cv.vline(42, 25, 29, C("cedar", 5))
    cv.set(40, 29, C("blue", 5))
    cv.set(42, 29, C("blue", 5))

    # Twin Mounted 3/4 Barrel Taiko Drums! (1P cx=15, 2P cx=32, y=26..37)
    for dcx, badge_ramp in ((15, "red"), (32, "blue")):
        # Crimson barrel body behind/below angled white drumhead
        cv.ellipse(dcx, 33, 6.2, 4.2, r_out)
        cv.ellipse(dcx, 32.5, 5.4, 3.6, C("red", 2))
        cv.ellipse(dcx - 0.5, 32, 5.0, 3.2, C("red", 3))
        # Gold tack studs (byou) & white festival rope accents around barrel skirt
        for tx in (dcx - 4, dcx - 2, dcx, dcx + 2, dcx + 4):
            cv.set(tx, 35, C("yellow", 5))
        # Crisp 3/4 Tilted Cream-White Taiko Drumhead Face (y=26..33)!
        cv.ellipse(dcx, 30, 5.8, 3.8, C("coolwhite", 2))
        cv.ellipse(dcx, 30, 5.0, 3.1, C("white", 6))
        cv.ellipse(dcx, 30, 3.4, 2.0, C("cream", 6))
        # Ka/Don rim division ring + subtle player badge dot
        cv.set(dcx - 2, 29, C("white", 6))
        cv.set(dcx, 34, C(badge_ramp, 4))

    # Lower Red-and-Gold Festival Base Cabinet + Coin Door (y=36..44)
    cv.rect(5, 36, 42, 43, C("red", 3))
    cv.hline(5, 42, 36, C("yellow", 5))
    # Festive gold & white panels under each drum
    cv.box(7, 38, 18, 42, C("yellow", 4), C("red", 1), C("yellow", 5), C("orange", 4))
    cv.box(29, 38, 40, 42, C("yellow", 4), C("red", 1), C("yellow", 5), C("orange", 4))
    # Central Steel Coin Box
    cv.box(21, 36, 26, 43, C("steel", 3), k_out, C("steel", 4), C("steel", 1))
    cv.set(22, 38, C("red", 4))
    cv.rect(22, 40, 25, 41, C("kuro", 0))
    cv.hline(4, 43, 44, r_out)

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c15-pinball-neon (2x3 = 32x48, Class B)
# Classic tilted glass-top neon pinball table with bumpers, ramps, flippers, plunger & tall backglass
# ---------------------------------------------------------------------------
def gen_pinball_neon() -> Image.Image:
    cv = Canvas(32, 48)
    # Shadow underneath elevated pinball table on 4 legs
    cv.rect(6, 41, 28, 46, C("asphalt", 0))

    n_out = C("navy", 0)
    k_out = C("kuro", 0)

    # --- Tall Backbox Head (x=4..27, y=2..17) ---
    # Class B 5px 3/4 Top Roof Plane (y=2..6) — crisp sunlit navy top slab + pink neon front molding
    cv.rect(4, 2, 27, 6, C("navy", 3))
    cv.hline(5, 26, 2, n_out)
    cv.vline(4, 3, 17, n_out)
    cv.vline(27, 3, 17, n_out)
    cv.hline(5, 25, 3, C("navy", 5))
    cv.rect(8, 4, 23, 5, C("navy", 4))
    cv.hline(5, 26, 6, C("pink", 4))

    # Illustrated Neon Sci-Fi Backglass (y=7..13) + Orange DMD Score Strip (y=14..16)
    cv.rect(5, 7, 26, 13, C("navy", 1))
    # Retro synthwave sun, lightning bolt & neon planet
    cv.rect(12, 8, 19, 11, C("pink", 4))
    cv.hline(13, 18, 9, C("yellow", 5))
    cv.hline(14, 17, 10, C("orange", 4))
    cv.set(8, 8, C("teal", 5))
    cv.set(9, 9, C("teal", 4))
    cv.set(22, 9, C("yellow", 5))
    cv.set(23, 8, C("white", 6))
    cv.hline(7, 24, 12, C("teal", 5))
    # Orange Dot-Matrix Display (DMD) speaker/score panel (y=14..16)
    cv.rect(5, 14, 26, 16, C("kuro", 0))
    for dx in (11, 13, 15, 16, 18, 20):
        cv.set(dx, 15, C("orange", 5))
    cv.set(7, 15, C("steel", 3))
    cv.set(24, 15, C("steel", 3))
    cv.hline(4, 27, 17, k_out)

    # --- Long Tilted 3/4 Glass-Top Playfield Body (x=4..27, y=18..39) ---
    # Vertical straight brushed-chrome side rails (zero trapezoid!)
    cv.vline(4, 18, 39, k_out)
    cv.vline(5, 18, 34, C("steel", 5))
    cv.vline(26, 18, 34, C("steel", 4))
    cv.vline(27, 18, 39, k_out)

    # Yellow arcade flipper buttons jutting out on left & right cabinet sides!
    cv.set(3, 33, C("yellow", 5))
    cv.set(3, 34, C("orange", 4))
    cv.set(28, 33, C("yellow", 4))
    cv.set(28, 34, C("orange", 3))

    # Deep Glowing Playfield Under Glass (x=6..25, y=18..33)
    cv.rect(6, 18, 25, 33, C("navy", 0))
    # Right-hand ball shooter lane (x=24..25)
    cv.vline(23, 19, 33, C("steel", 3))
    cv.vline(24, 20, 33, C("navy", 1))
    # Neon curved wire ramps (top-left cyan & mid-right magenta)
    cv.vline(7, 19, 26, C("teal", 4))
    cv.hline(7, 11, 19, C("teal", 5))
    cv.vline(21, 20, 27, C("pink", 4))
    # Three Glowing Round Pop-Bumpers (pink, gold, cyan!)
    for bx, by, br in ((13, 20, "pink"), (18, 21, "yellow"), (15, 24, "teal")):
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, C(br, 4))
        cv.set(bx, by, C("white", 6))
    # Lit bonus multiplier inserts down center lane
    cv.set(14, 27, C("green", 5))
    cv.set(16, 27, C("orange", 5))
    cv.set(15, 29, C("pink", 5))
    # Slingshot triangles above flippers
    cv.vline(9, 28, 30, C("teal", 5))
    cv.set(10, 30, C("teal", 4))
    cv.vline(20, 28, 30, C("teal", 5))
    cv.set(19, 30, C("teal", 4))
    # Gleaming Silver Pinball mid-table!
    cv.set(12, 26, C("white", 6))
    # Twin Yellow/Red Flippers at bottom of playfield (y=31..32)
    cv.hline(10, 13, 31, C("yellow", 5))
    cv.set(13, 32, C("red", 4))
    cv.hline(16, 19, 31, C("yellow", 5))
    cv.set(16, 32, C("red", 4))
    # Subtle diagonal glass sheen streak
    cv.set(8, 22, C("glass", 5))
    cv.set(9, 21, C("glass", 5))
    cv.set(10, 20, C("glass", 4))

    # Chrome Front Lockdown Bar (y=34) + Front Coin Apron & Ball-Shooter Plunger (y=35..39)
    cv.hline(5, 26, 34, C("steel", 6))
    cv.rect(5, 35, 26, 38, C("navy", 2))
    # Neon lightning side-art corner flashes
    cv.rect(5, 35, 9, 38, C("pink", 3))
    cv.set(7, 36, C("yellow", 5))
    cv.rect(21, 35, 26, 38, C("navy", 1))
    # Central Steel Coin Door
    cv.box(11, 35, 18, 38, C("steel", 2), k_out)
    cv.set(13, 36, C("red", 4))
    cv.set(16, 36, C("orange", 4))
    # Classic Spring Ball-Shooter Plunger Rod sticking out on right (x=23..24)!
    cv.rect(23, 36, 24, 37, C("steel", 5))
    cv.rect(23, 38, 24, 39, C("red", 4))
    cv.hline(4, 27, 39, k_out)

    # --- Four Tubular Chrome Pinball Legs with 3/4 Depth Offset (y=39..45) ---
    # Rear legs peeking slightly inward & darker (x=8, x=23, y=40..42)
    cv.vline(8, 40, 42, C("steel", 1))
    cv.vline(23, 40, 42, C("steel", 1))
    # Front chrome legs at corners (x=5..6 and x=25..26, y=40..45)
    for lx in (5, 25):
        cv.vline(lx, 40, 44, C("steel", 5))
        cv.vline(lx + 1, 40, 44, C("steel", 2))
        cv.hline(lx, lx + 1, 45, C("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c15-coin-changer-arc (2x3 = 32x48, Class A)
# Glowing arcade token/coin bill changer machine beside illuminated glass redemption prize display
# ---------------------------------------------------------------------------
def gen_coin_changer_arc() -> Image.Image:
    cv = Canvas(32, 48)
    cv.rect(4, 42, 30, 46, C("asphalt", 0))

    k_out = C("kuro", 0)
    r_out = C("red", 0)
    t_out = C("teal", 0)

    # === Left Unit: Arcade Bill & Token Changer Machine (x=2..15, y=3..44) ===
    # Class A 3/4 Top Roof Plane (y=3..8, 6px deep unobstructed crimson roof!)
    cv.rect(2, 3, 15, 8, C("red", 3))
    cv.hline(3, 14, 3, r_out)
    cv.vline(2, 4, 44, r_out)
    cv.vline(15, 4, 44, k_out)
    cv.hline(3, 14, 4, C("red", 5))
    cv.rect(4, 5, 13, 7, C("red", 4))
    cv.hline(3, 14, 8, C("yellow", 5))

    # Glowing Golden "COIN ¥" Header Fascia (y=9..12) + Steel Exchange Face (y=13..27)
    cv.rect(3, 9, 14, 12, C("yellow", 4))
    cv.hline(4, 13, 10, C("yellow", 5))
    for cx in (5, 8, 11):
        cv.set(cx, 11, C("red", 4))
    cv.hline(3, 14, 12, r_out)

    cv.rect(3, 13, 14, 27, C("steel", 4))
    cv.vline(3, 13, 27, C("red", 4))
    cv.vline(14, 13, 27, C("steel", 2))
    # Cyan Digital Counter Display ("100")
    cv.box(5, 14, 12, 17, C("kuro", 0), C("steel", 2))
    cv.hline(6, 11, 15, C("teal", 5))
    cv.set(7, 15, C("white", 6))
    # Green-Lit Bill Acceptor Slot + Coin Insert
    cv.rect(5, 19, 10, 21, C("kuro", 1))
    cv.hline(6, 9, 20, C("green", 5))
    cv.set(12, 20, C("red", 4))
    # Exchange rate sticker plaque ("1000 -> 10")
    cv.rect(5, 23, 12, 26, C("white", 6))
    cv.hline(5, 12, 23, C("red", 4))
    cv.hline(6, 11, 25, C("blue", 4))

    # Recessed Dark Coin Payout Cup Glinting with Brass Tokens (y=28..32)
    cv.rect(3, 28, 14, 32, C("steel", 2))
    cv.rect(5, 28, 12, 31, C("kuro", 0))
    cv.hline(6, 10, 30, C("yellow", 5))
    cv.set(11, 30, C("orange", 4))

    # Lower Heavy Vault Door (y=33..44)
    cv.rect(3, 33, 14, 43, C("red", 3))
    cv.box(4, 34, 13, 42, C("steel", 3), C("steel", 1), C("steel", 4), C("steel", 2))
    cv.vline(11, 37, 39, C("kuro", 1))  # T-lock handle
    cv.hline(2, 15, 44, k_out)

    # === Right Unit: Illuminated Glass Ticket-Redemption Prize Display (x=16..29, y=5..44) ===
    # Class A 3/4 Top Roof Plane (y=5..10, 6px deep!)
    cv.rect(16, 5, 29, 10, C("teal", 3))
    cv.hline(17, 28, 5, t_out)
    cv.vline(16, 6, 44, t_out)
    cv.vline(29, 6, 44, t_out)
    cv.hline(17, 28, 6, C("teal", 5))
    cv.rect(18, 7, 27, 9, C("white", 5))
    cv.hline(17, 28, 10, C("white", 6))

    # Pink-and-Gold "PRIZE" Header Fascia (y=11..13)
    cv.rect(17, 11, 28, 13, C("pink", 4))
    for px in (18, 20, 22, 24, 26):
        cv.set(px, 12, C("yellow", 5))
    cv.hline(17, 28, 13, t_out)

    # 3-Shelf Brightly Lit Glass Prize Showcase (y=14..35)
    cv.rect(17, 14, 28, 35, C("glass", 1))
    cv.rect(18, 15, 27, 34, C("glass", 2))
    # Glass edge LEDs & shelves
    cv.vline(17, 14, 35, C("teal", 5))
    cv.vline(28, 14, 35, C("teal", 3))
    cv.hline(18, 27, 21, C("glass", 5))
    cv.hline(18, 27, 28, C("glass", 5))

    # Top Shelf (y=15..20): Cute Pink Bear Plush + Gold Trophy Cup
    cv.rect(19, 17, 22, 20, C("pink", 4))
    cv.set(19, 16, C("pink", 5))
    cv.set(22, 16, C("pink", 5))
    cv.set(20, 18, C("ink", 0))
    cv.set(21, 19, C("white", 6))
    cv.rect(24, 17, 26, 19, C("yellow", 5))
    cv.set(25, 20, C("orange", 4))

    # Middle Shelf (y=22..27): Handheld Game Console Box + Cyan Headphone Box
    cv.rect(19, 23, 22, 27, C("blue", 4))
    cv.set(19, 24, C("red", 4))
    cv.rect(20, 24, 21, 25, C("white", 6))
    cv.rect(24, 24, 26, 27, C("white", 6))
    cv.hline(24, 26, 24, C("pink", 4))
    cv.set(25, 26, C("teal", 4))

    # Bottom Shelf (y=29..34): Coiled Orange/Yellow Arcade Ticket Rolls & Gacha Capsules
    cv.rect(19, 30, 22, 33, C("orange", 4))
    cv.rect(20, 31, 21, 32, C("yellow", 5))
    cv.rect(24, 31, 26, 33, C("yellow", 4))
    cv.set(24, 31, C("teal", 5))
    cv.set(26, 32, C("pink", 4))
    # Glass reflection diagonal glint
    cv.set(18, 16, C("glass", 6))
    cv.set(19, 15, C("glass", 6))

    # Lower White & Cyan Ticket-Eater Base Drawer (y=36..44)
    cv.rect(17, 36, 28, 43, C("white", 5))
    cv.hline(17, 28, 36, C("teal", 4))
    cv.rect(17, 41, 28, 43, C("teal", 3))
    # Ticket-eater slot & green LED
    cv.rect(19, 38, 24, 39, C("kuro", 1))
    cv.hline(20, 23, 38, C("yellow", 5))
    cv.set(26, 38, C("green", 5))
    cv.hline(16, 29, 44, t_out)

    return cv.im


SPECS = [
    ("mo2k-c15-arcade-candy-cab", "3x3", "Class A", "Candy Cab 2P", gen_arcade_candy_cab),
    ("mo2k-c15-arcade-upright-r", "2x3", "Class A", "Neon Upright", gen_arcade_upright_r),
    ("mo2k-c15-rhythm-dance-pad", "3x3", "Class B", "Dance Rhythm", gen_rhythm_dance_pad),
    ("mo2k-c15-racing-sit-cab", "3x3", "Class A", "Racing Sim", gen_racing_sit_cab),
    ("mo2k-c15-claw-crane-twin", "3x3", "Class A", "Twin UFO Claw", gen_claw_crane_twin),
    ("mo2k-c15-basketball-arc", "2x3", "Class C", "Street Hoop", gen_basketball_arc),
    ("mo2k-c15-punch-machine-ar", "2x3", "Class A", "Power Punch", gen_punch_machine_ar),
    ("mo2k-c15-taiko-drum-arc", "3x3", "Class A", "Taiko Drum", gen_taiko_drum_arc),
    ("mo2k-c15-pinball-neon", "2x3", "Class B", "Neon Pinball", gen_pinball_neon),
    ("mo2k-c15-coin-changer-arc", "2x3", "Class A", "Changer+Prize", gen_coin_changer_arc),
]


def assert_strict_qa(sprite_id: str, im: Image.Image, expected_tile_str: str) -> None:
    tw, th = (int(v) for v in expected_tile_str.split("x"))
    assert im.size == (tw * 16, th * 16), f"{sprite_id}: size {im.size} != {(tw * 16, th * 16)}"
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{sprite_id}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{sprite_id}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{sprite_id}: off-palette RGB {(r,g,b)} at ({x},{y})"


def build_preview_4x(generated: list[tuple[str, str, str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w = 244
    card_h = 282
    pad = 16
    header_h = 46
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 36, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 15),
        "Modern Objects 2000 - c15_b04 (Arcade / Rhythm / Racing / Claw 10) | 4x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, dim_s, fclass, short_title, im) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * (card_w + pad)
        cy0 = header_h + r * (card_h + pad)
        cx1 = cx0 + card_w
        cy1 = cy0 + card_h

        dr.rectangle([cx0, cy0, cx1, cy1], fill=(38, 36, 54, 255), outline=(84, 76, 104, 255), width=1)

        # Checkerboard stage box for 4x sprite + 16px tile grid lines (never overlapped by thumbnail!)
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        sx0 = cx0 + (card_w - up.width) // 2
        sy0 = cy0 + 12 + (196 - up.height) // 2

        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                chk = (52, 50, 68, 255) if ((gx // 16) + (gy // 16)) % 2 == 0 else (44, 42, 58, 255)
                dr.rectangle([sx0 + gx, sy0 + gy, sx0 + gx + 15, sy0 + gy + 15], fill=chk)

        sheet.alpha_composite(up, (sx0, sy0))

        # Subtle 16px*4 = 64px tile grid frame around sprite
        for gx in range(0, up.width + 1, 64):
            dr.line([(sx0 + gx, sy0), (sx0 + gx, sy0 + up.height)], fill=(112, 106, 128, 110), width=1)
        for gy in range(0, up.height + 1, 64):
            dr.line([(sx0, sy0 + gy), (sx0 + up.width, sy0 + gy)], fill=(112, 106, 128, 110), width=1)

        # 1x thumbnail neatly placed in bottom-right footer beside label!
        tx0 = cx1 - im.width - 10
        ty0 = cy1 - im.height - 10
        dr.rectangle([tx0 - 2, ty0 - 2, tx0 + im.width + 1, ty0 + im.height + 1], fill=(28, 26, 44, 255), outline=(96, 90, 116, 255))
        sheet.alpha_composite(im, (tx0, ty0))

        label_y = cy1 - 50
        dr.text((cx0 + 10, label_y), f"{sid}", fill=(252, 250, 244, 255), font=font)
        dr.text(
            (cx0 + 10, label_y + 16),
            f"{short_title} | {dim_s} | {fclass}",
            fill=(164, 220, 192, 255),
            font=font,
        )
        dr.text(
            (cx0 + 10, label_y + 31),
            f"{im.width}x{im.height}px | pv=0 av=0",
            fill=(160, 155, 177, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, str, str, Image.Image]] = []
    for sid, dim_s, fclass, short_title, fn in SPECS:
        im = fn()
        assert_strict_qa(sid, im, dim_s)
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        generated.append((sid, dim_s, fclass, short_title, im))
        print(f"Generated {out_p.name} ({im.width}x{im.height})")

    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
