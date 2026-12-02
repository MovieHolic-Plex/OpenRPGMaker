#!/usr/bin/env python3
"""
OGv2 Gold Standard Wave 3 (V28) — Hunter Gate Guild HQ & Raid Briefing Room Interior.

Generates 12 authentic 16px-grid 3/4 top-down pixel-art sprites strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0`, `av=0`, `#000000=0`, ZERO text):

  1. hg-f18-in-guild-emblem-carpet    (4x3 = 64x48, ground_deco, place="ground") — 길드 마스터 황금 문장 카펫
  2. hg-f18-in-trophy-monster-head    (3x2 = 48x32, wall_mounted, hang=True)     — S급 마수 박제 트로피 현판
  3. hg-f18-in-vip-contract-table     (3x2 = 48x32, low_furniture)               — 길드 스카우트 계약 테이블
  4. hg-f18-in-executive-bookshelf    (3x3 = 48x48, tall_furniture)              — 길드장 흑단 서가·성유물장
  5. hg-f18-in-espresso-wet-bar       (3x2 = 48x32, low_furniture)               — 길드 VIP 라운지 에스프레소 바
  6. hg-f18-in-armored-vault-door     (3x3 = 48x48, structure)                   — 길드 금고 티타늄 원형 방폭문
  7. hg-f18-in-world-gate-wallmap     (4x2 = 64x32, wall_mounted, hang=True)     — 전세계 게이트 변이 상황판
  8. hg-f18-in-tactical-briefing-rows (4x2 = 64x32, low_furniture)               — 공격대 전술 브리핑 데스크열
  9. hg-f18-in-squad-gear-lockers     (3x3 = 48x48, tall_furniture)              — 공격대 전술 장비 락커장
 10. hg-f18-in-server-mainframe-rack  (3x3 = 48x48, tall_furniture)              — 게이트 파장 연산 서버랙
 11. hg-f18-in-drone-feed-monitors    (3x2 = 48x32, tall_furniture)              — 정찰 드론 멀티 모니터 스탠드
 12. hg-f18-in-command-podium         (2x2 = 32x32, low_furniture)               — 공격대장 작전 지휘 연단
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v28.json"


# =============================================================================
# Locked Palette Loader & Crisp Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255 for woodgrain, brushed steel & weave."""
    n = ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) & 0xFFFFFFFF
    n = (((n >> 13) ^ n) * 1274126177) & 0xFFFFFFFF
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def put_under(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        lo_x, hi_x = (x0, x1) if x0 <= x1 else (x1, x0)
        lo_y, hi_y = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo_y), min(self.h, hi_y + 1)):
            for x in range(max(0, lo_x), min(self.w, hi_x + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        x0 = max(0, int(math.floor(cx - rx)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = col


def draw_ground_shadow(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int, pal: Palette
) -> None:
    """2-tone opaque 3/4 ground contact shadow shifted slightly down-right."""
    outer = pal["asphalt"][1]
    inner = pal["kuro"][0]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded corner cutout
            if (x == x0 or x == x1) and (y == y0 or y == y1):
                continue
            cv.put_under(x, y, outer)
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            cv.put_under(x, y, inner)


# =============================================================================
# 1. hg-f18-in-guild-emblem-carpet (4x3 = 64x48, ground_deco, place="ground")
# =============================================================================


def build_guild_emblem_carpet(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 48)
    navy = pal["navy"]
    red = pal["red"]
    maple = pal["maple"]
    cha = pal["cha"]
    orange = pal["orange"]
    steel = pal["steel"]
    glass = pal["glass"]
    cream = pal["cream"]
    darkwood = pal["darkwood"]

    # Carpet main footprint x=4..59, y=2..45, plus side golden fringes at x=1..3 and x=60..62
    # Subtle 1px pile backing edge at bottom & right
    cv.hline(5, 60, 46, darkwood[1])
    cv.vline(60, 3, 46, darkwood[1])

    # Side woven fringes (gold & cream alternating knots + tassels)
    for y in range(3, 46):
        if y % 2 == 0:
            cv.put(3, y, cha[5])
            cv.put(2, y, cha[6])
            cv.put(1, y, cream[4] if (y % 4 == 0) else cha[4])
            cv.put(60, y, cha[5])
            cv.put(61, y, cha[6])
            cv.put(62, y, cream[4] if (y % 4 == 0) else cha[3])
        else:
            cv.put(3, y, cha[3])
            cv.put(2, y, darkwood[2])
            cv.put(60, y, cha[3])
            cv.put(61, y, darkwood[2])

    # Outer navy trim & gold piping
    cv.fill_rect(4, 2, 59, 45, navy[1])
    cv.stroke_rect(4, 2, 59, 45, navy[0])
    cv.hline(5, 58, 3, cha[5])
    cv.hline(5, 58, 44, cha[4])
    cv.vline(5, 3, 44, cha[5])
    cv.vline(58, 3, 44, cha[4])

    # Crimson woven border band (width 4px)
    cv.fill_rect(6, 4, 57, 43, red[1])
    for y in range(4, 44):
        for x in range(6, 58):
            if 10 <= x <= 53 and 8 <= y <= 39:
                continue
            n = hnoise(x, y, 11)
            base = red[2] if (x + y < 52) else maple[2]
            if (x + y) % 2 == 0 and n > 150:
                base = red[3]
            elif n < 55:
                base = maple[1]
            cv.put(x, y, base)

            # Repeating geometric diamond-chain filigree inside crimson border
            if (y in (5, 6, 41, 42) and (x % 4 in (0, 1))) and 11 <= x <= 52:
                if (x + y) % 2 == 0:
                    cv.put(x, y, cha[5])
            if (x in (7, 8, 55, 56) and (y % 4 in (0, 1))) and 10 <= y <= 37:
                if (x + y) % 2 == 0:
                    cv.put(x, y, cha[5])

    # Inner gold border frame
    cv.stroke_rect(10, 8, 53, 39, cha[5])
    cv.hline(11, 52, 8, orange[4])
    cv.vline(10, 9, 38, orange[4])

    # Royal Navy inner field with subtle woven jacquard diamond lattice
    for y in range(9, 39):
        for x in range(11, 53):
            dx = abs(x - 31.5)
            dy = abs(y - 23.5)
            # Subtle vignette + weave
            n = hnoise(x, y, 29)
            c = navy[2]
            if ((x % 6 == 0 and y % 4 == 0) or (x % 6 == 3 and y % 4 == 2)):
                c = navy[3]
            elif dx + dy * 1.3 > 26:
                c = navy[1]
            elif n > 215:
                c = navy[3]
            cv.put(x, y, c)

    # Four ornate gold corner flourishes inside the navy field
    corners = [(12, 10, 1, 1), (51, 10, -1, 1), (12, 37, 1, -1), (51, 37, -1, -1)]
    for cx, cy, sx, sy in corners:
        for d in range(5):
            cv.put(cx + sx * d, cy, orange[4] if d < 3 else cha[5])
            cv.put(cx, cy + sy * d, orange[4] if d < 3 else cha[5])
        cv.put(cx + sx * 1, cy + sy * 1, orange[5])
        cv.put(cx + sx * 2, cy + sy * 2, cha[6])
        cv.put(cx + sx * 3, cy + sy * 1, cha[4])
        cv.put(cx + sx * 1, cy + sy * 3, cha[4])
        cv.put(cx - sx * 2, cy - sy * 2, orange[5])  # outer border corner jewel
        cv.put(cx - sx * 3, cy - sy * 2, red[3])
        cv.put(cx - sx * 2, cy - sy * 3, red[3])

    # Subtle octagonal crimson-and-gold medallion ring behind the crest
    for y in range(12, 36):
        for x in range(20, 44):
            dx = (x - 31.5) / 11.5
            dy = (y - 23.5) / 10.5
            r2 = dx * dx + dy * dy
            if 0.78 <= r2 <= 1.02:
                cv.put(x, y, cha[4] if (x + y) % 2 == 0 else navy[3])
            elif r2 < 0.78:
                cv.put(x, y, maple[1] if (x + y) % 3 == 0 else navy[1])

    # Crossed Ceremonial Blades behind the Golden Shield (ZERO letters/text!)
    # Blade 1: top-left (19,12) -> bottom-right (44,35)
    # Blade 2: top-right (44,12) -> bottom-left (19,35)
    for i in range(-11, 12):
        # Blade 1
        bx1, by1 = 31 + i, 23 + i
        cv.put(bx1, by1, steel[6] if i < 0 else steel[5])
        cv.put(bx1 + 1, by1, steel[4])
        cv.put(bx1, by1 + 1, navy[0])
        # Blade 2
        bx2, by2 = 32 - i, 23 + i
        cv.put(bx2, by2, steel[6] if i < 0 else steel[5])
        cv.put(bx2 - 1, by2, steel[4])
        cv.put(bx2, by2 + 1, navy[0])

    # Sword hilts/pommels at top-left & top-right, blade tips at bottom-left & bottom-right
    for hx, hy, sx in ((20, 13, 1), (43, 13, -1)):
        cv.put(hx - sx, hy - 1, orange[5])  # pommel
        cv.put(hx - sx * 2, hy - 2, orange[4])
        # Crossguard perpendicular
        cv.put(hx + sx, hy - 1, orange[5])
        cv.put(hx + sx * 2, hy - 2, cha[6])
        cv.put(hx - sx, hy + 1, orange[4])
        cv.put(hx - sx * 2, hy + 2, cha[5])

    # Winged laurels flanking the shield
    for wy, span in ((19, 10), (21, 11), (23, 11), (25, 10), (27, 9)):
        cv.put(31 - span, wy, orange[4] if wy <= 23 else cha[5])
        cv.put(31 - span + 1, wy, cha[6] if wy <= 21 else cha[4])
        cv.put(32 + span, wy, cha[5] if wy <= 23 else cha[4])
        cv.put(32 + span - 1, wy, orange[4] if wy <= 21 else cha[3])

    # Central Ornate Golden Heraldic Shield (x=25..38, y=15..32)
    for y in range(15, 33):
        t = (y - 15) / 17.0
        half_w = 7 if t < 0.45 else int(round(7 * (1.0 - (t - 0.45) / 0.58)))
        half_w = max(1, half_w)
        lx = 31 - half_w + 1
        rx = 32 + half_w - 1
        for x in range(lx, rx + 1):
            on_edge = (x == lx or x == rx or y == 15 or (y >= 31 and abs(x - 31.5) <= 1.5))
            on_inner_rim = (x == lx + 1 or x == rx - 1 or y == 16)
            if on_edge:
                cv.put(x, y, navy[0] if (x > 32 or y > 26) else cha[2])
            elif on_inner_rim:
                if x <= 31 and y <= 24:
                    cv.put(x, y, orange[5])
                else:
                    cv.put(x, y, orange[4] if y < 27 else cha[5])
            else:
                # Quartered royal crimson & deep sapphire shield field
                quad_top_left = (x <= 31 and y <= 23)
                quad_bot_right = (x >= 32 and y >= 24)
                if x in (31, 32) or y in (23, 24):
                    # Golden vertical/horizontal cross divider on shield
                    cv.put(x, y, orange[5] if (x == 31 and y <= 23) else orange[4])
                elif quad_top_left or quad_bot_right:
                    cv.put(x, y, red[3] if y < 23 else red[2])
                else:
                    cv.put(x, y, navy[3] if y < 23 else navy[2])

    # Central glowing cyan/sapphire guild core jewel at (31..32, 23..24)
    cv.fill_rect(30, 22, 33, 25, orange[4])
    cv.fill_rect(31, 22, 32, 25, glass[5])
    cv.fill_rect(30, 23, 33, 24, glass[4])
    cv.put(31, 23, glass[6])
    cv.put(32, 23, glass[5])
    cv.put(31, 24, glass[5])
    cv.put(32, 24, glass[3])

    # Small golden crown/chevron crest peak atop shield (y=13..15)
    cv.hline(29, 34, 14, orange[4])
    cv.put(29, 13, orange[5])
    cv.put(31, 12, orange[5])
    cv.put(32, 12, cha[7])
    cv.put(34, 13, orange[4])

    return cv


# =============================================================================
# 2. hg-f18-in-trophy-monster-head (3x2 = 48x32, wall_mounted, hang=True)
# =============================================================================


def build_trophy_monster_head(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32)
    darkwood = pal["darkwood"]
    wood = pal["wood"]
    maple = pal["maple"]
    cha = pal["cha"]
    orange = pal["orange"]
    red = pal["red"]
    steel = pal["steel"]
    white = pal["white"]
    cedar = pal["cedar"]
    cream = pal["cream"]
    kuro = pal["kuro"]
    ink = pal["ink"]

    # Crossed Ceremonial Hunter Spears behind the plaque
    # Spear A: top-left (5, 3) -> bottom-right (42, 29)
    # Spear B: top-right (42, 3) -> bottom-left (5, 29)
    cv.line(9, 6, 42, 29, wood[3])
    cv.line(9, 7, 41, 29, darkwood[2])
    cv.line(10, 7, 42, 30, ink[0])  # wall drop shadow

    cv.line(38, 6, 5, 29, wood[3])
    cv.line(38, 7, 6, 29, darkwood[2])
    cv.line(39, 7, 6, 30, ink[0])

    # Leaf-shaped steel spearheads at top-left (3..10, 2..7) and top-right (37..44, 2..7)
    # Top-left spearhead
    spear_tl = [
        (3, 2, white[6]), (4, 2, steel[6]), (5, 3, steel[6]), (6, 3, steel[5]),
        (4, 3, steel[5]), (5, 4, white[5]), (6, 4, steel[5]), (7, 4, steel[4]),
        (5, 5, steel[3]), (6, 5, steel[4]), (7, 5, steel[5]), (8, 5, steel[3]),
        (7, 6, orange[5]), (8, 6, orange[4]), (9, 6, cha[4]),
        # Crimson ceremonial tassel hanging from collar
        (7, 7, red[3]), (7, 8, red[4]), (8, 8, red[2]), (7, 9, red[2]),
    ]
    for x, y, c in spear_tl:
        cv.put(x, y, c)
    # Outline around TL spearhead
    for x, y in ((2, 2), (3, 3), (4, 4), (4, 5), (6, 6)):
        cv.put_under(x, y, steel[0])

    # Top-right spearhead
    spear_tr = [
        (44, 2, steel[6]), (43, 2, white[6]), (42, 3, steel[6]), (41, 3, steel[5]),
        (43, 3, steel[4]), (42, 4, white[5]), (41, 4, steel[5]), (40, 4, steel[4]),
        (42, 5, steel[3]), (41, 5, steel[4]), (40, 5, steel[5]), (39, 5, steel[3]),
        (40, 6, orange[5]), (39, 6, orange[4]), (38, 6, cha[4]),
        # Crimson ceremonial tassel
        (40, 7, red[3]), (40, 8, red[4]), (39, 8, red[2]), (40, 9, red[2]),
    ]
    for x, y, c in spear_tr:
        cv.put(x, y, c)
    for x, y in ((45, 2), (44, 3), (43, 4), (43, 5), (41, 6)):
        cv.put_under(x, y, steel[0])

    # Brass butt-caps at bottom ends of spears
    for bx, by in ((41, 28), (42, 29), (6, 28), (5, 29)):
        cv.put(bx, by, orange[4])

    # Polished Dark-Wood Shield Plaque (cx=23.5, y=3..29) + wall shadow
    for y in range(4, 30):
        t = (y - 4) / 25.0
        if t < 0.12:
            hw = 11 + int(t * 16)
        elif t < 0.55:
            hw = 13
        else:
            hw = int(round(13 * (1.0 - ((t - 0.55) / 0.48) ** 1.35)))
        hw = max(2, hw)
        lx = 24 - hw
        rx = 23 + hw
        # Wall drop shadow shifted (+2, +1)
        cv.put_under(rx + 1, y + 1, ink[0])
        cv.put_under(rx + 2, y + 1, ink[1])
        for x in range(lx, rx + 1):
            edge = (x == lx or x == rx or y == 4 or y == 29)
            brass_rim = (x == lx + 1 or x == rx - 1 or y == 5 or (y >= 27 and abs(x - 23.5) <= hw - 1))
            bevel = (x == lx + 2 or x == rx - 2 or y == 6)
            if edge:
                cv.put(x, y, darkwood[0])
            elif brass_rim:
                cv.put(x, y, orange[4] if (x + y < 44) else cha[4])
            elif bevel:
                cv.put(x, y, darkwood[1])
            else:
                # Polished dark mahogany grain
                g = hnoise(x // 2, y, 71)
                if x + y < 42 and g > 120:
                    cv.put(x, y, maple[2] if g > 190 else wood[3])
                else:
                    cv.put(x, y, darkwood[3] if g > 100 else darkwood[2])

    # Brass mounting rivets on plaque corners
    for rx, ry in ((14, 7), (33, 7), (14, 18), (33, 18), (23, 27)):
        cv.put(rx, ry, orange[5])

    # Swept-back S-Rank Wyvern/Drake Curved Horns (projecting wide from temples!)
    # Left horn curving from temple (17, 11) out to (7, 6) and tip up to (6, 2)
    left_horn = [
        (17, 11, 3), (15, 10, 3), (13, 9, 3), (11, 8, 2), (9, 6, 2), (8, 4, 2), (7, 2, 1), (8, 1, 1)
    ]
    for hx, hy, rad in left_horn:
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad:
                    px, py = hx + dx, hy + dy
                    ring = (hx + hy) % 3 == 0
                    if dy == -rad or dx == -rad:
                        col = cha[6] if py < 6 else kuro[4]
                    elif dy == rad:
                        col = kuro[0]
                    else:
                        col = cha[5] if py < 5 else (kuro[2] if ring else kuro[3])
                    cv.put(px, py, col)

    # Right horn curving from temple (30, 11) out to (40, 6) and tip up to (40, 1)
    right_horn = [
        (30, 11, 3), (32, 10, 3), (34, 9, 3), (36, 8, 2), (38, 6, 2), (39, 4, 2), (40, 2, 1), (39, 1, 1)
    ]
    for hx, hy, rad in right_horn:
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad:
                    px, py = hx + dx, hy + dy
                    ring = (hx + hy) % 3 == 0
                    if dy == -rad:
                        col = cha[6] if py < 6 else kuro[4]
                    elif dy == rad or dx == rad:
                        col = kuro[0]
                    else:
                        col = cha[5] if py < 5 else (kuro[2] if ring else kuro[3])
                    cv.put(px, py, col)

    # Cast shadow of projecting skull onto wooden plaque below snout (y=22..28)
    for y in range(21, 28):
        hw = max(2, 8 - (y - 21))
        for x in range(24 - hw, 25 + hw):
            if cv.get(x, y) != darkwood[0]:
                cv.put(x, y, darkwood[1])

    # Sculpted S-Rank Wyvern Skull & Armored Brow (x=15..32, y=8..26)
    for y in range(8, 26):
        dy = y - 8
        if dy < 4:
            hw = 6 + dy  # cranium widens to brow ridges
        elif dy < 9:
            hw = 9 - (dy - 4) // 2  # zygomatic arches
        elif dy < 14:
            hw = 6 - (dy - 9) // 2  # tapered snout
        else:
            hw = max(2, 4 - (dy - 14))  # fang tip
        lx = 24 - hw
        rx = 23 + hw
        for x in range(lx, rx + 1):
            on_outline = (x == lx or x == rx or y == 8 or y == 25)
            if on_outline:
                cv.put(x, y, darkwood[0] if y > 10 else kuro[1])
                continue
            # Central nasal crest ridge
            dist_c = abs(x - 23.5)
            if dist_c <= 1.2 and 9 <= y <= 22:
                cv.put(x, y, cream[6] if x <= 23 else cream[4])
            elif x < 23:
                # Top-left lit bone plate
                cv.put(x, y, cream[5] if y < 16 else cedar[5])
            else:
                # Shaded right bone plate
                cv.put(x, y, cedar[5] if y < 14 else cedar[3])

    # Central forehead horn spike
    cv.vline(23, 5, 9, cream[6])
    cv.vline(24, 6, 9, cedar[4])
    cv.put(23, 4, white[6])

    # Deep orbital sockets with BLAZING AMBER EYES (left x=17..21, right x=26..30, y=13..16)
    # Left eye socket (angled fierce scowl)
    for x, y in ((17, 13), (18, 13), (19, 14), (20, 14), (21, 15), (17, 14), (18, 15), (19, 15), (20, 15)):
        cv.put(x, y, darkwood[0])
    cv.put(18, 14, orange[4])
    cv.put(19, 14, orange[5])
    cv.put(20, 15, orange[3])
    cv.put(19, 15, orange[4])
    # Fierce bone brow ridge over left eye
    cv.line(16, 12, 21, 14, cream[6])

    # Right eye socket
    for x, y in ((30, 13), (29, 13), (28, 14), (27, 14), (26, 15), (30, 14), (29, 15), (28, 15), (27, 15)):
        cv.put(x, y, darkwood[0])
    cv.put(29, 14, orange[4])
    cv.put(28, 14, orange[5])
    cv.put(27, 15, orange[3])
    cv.put(28, 15, orange[4])
    cv.line(31, 12, 26, 14, cedar[5])

    # Nostril slits on snout
    cv.put(22, 20, darkwood[0])
    cv.put(25, 20, darkwood[0])

    # Jagged ivory wyvern fangs hanging from upper jaw (y=22..26)
    for fx, flen in ((19, 3), (21, 2), (23, 2), (24, 2), (26, 2), (28, 3)):
        for fy in range(22, 22 + flen):
            cv.put(fx, fy, white[6] if fx <= 23 else cream[4])
        cv.put(fx, 22 + flen, darkwood[0])

    return cv


# =============================================================================
# 3. hg-f18-in-vip-contract-table (3x2 = 48x32, low_furniture)
# =============================================================================


def build_vip_contract_table(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32)
    darkwood = pal["darkwood"]
    maple = pal["maple"]
    cha = pal["cha"]
    orange = pal["orange"]
    kuro = pal["kuro"]
    navy = pal["navy"]
    cream = pal["cream"]
    white = pal["white"]
    red = pal["red"]
    glass = pal["glass"]
    steel = pal["steel"]

    # Ground shadow
    draw_ground_shadow(cv, 4, 26, 44, 30, pal)

    # 3/4 Top Desk Plane: x=4..43, y=5..17 (13px deep = 45% of desk height)
    cv.stroke_rect(3, 4, 44, 17, darkwood[0])
    for y in range(5, 17):
        for x in range(4, 44):
            g = hnoise(x // 3, y, 42)
            # Top-left warm mahogany sheen fading slightly right-down
            if x + y < 28:
                c = maple[3] if g > 140 else maple[2]
            elif x + y < 44:
                c = maple[2] if g > 120 else darkwood[3]
            else:
                c = darkwood[3] if g > 150 else darkwood[2]
            cv.put(x, y, c)

    # Brushed-gold inlay border recessed 1px inside desktop perimeter
    cv.hline(5, 42, 5, orange[4])
    cv.hline(5, 42, 16, cha[5])
    cv.vline(5, 5, 16, orange[4])
    cv.vline(42, 5, 16, cha[4])
    # Bullnose desk edge thickness at y=18
    cv.hline(3, 44, 18, cha[5])
    cv.hline(4, 26, 18, orange[4])
    cv.put(3, 18, darkwood[0])
    cv.put(44, 18, darkwood[0])

    # Front Executive Pedestals & Modesty Panel (y=19..28)
    cv.fill_rect(4, 19, 43, 28, darkwood[1])
    cv.vline(4, 19, 28, darkwood[0])
    cv.vline(43, 19, 28, darkwood[0])
    cv.hline(4, 43, 28, darkwood[0])

    # Left & Right Pedestal Drawers (x=5..14 and x=33..42)
    for px0, px1 in ((5, 14), (33, 42)):
        cv.fill_rect(px0, 19, px1, 27, darkwood[2])
        # Brushed-gold corner pilasters
        cv.vline(px0, 19, 27, cha[5] if px0 < 20 else cha[4])
        cv.vline(px1, 19, 27, cha[4])
        # Upper & lower drawer faces
        for dy0, dy1 in ((20, 22), (24, 26)):
            cv.stroke_rect(px0 + 1, dy0, px1 - 1, dy1, darkwood[3])
            # Gold drawer pull
            mx = (px0 + px1) // 2
            cv.hline(mx - 1, mx + 1, dy0 + 1, orange[4])
        # Brass plinth feet
        cv.hline(px0, px0 + 2, 28, cha[5])
        cv.hline(px1 - 2, px1, 28, cha[4])

    # Recessed Center VIP Modesty Panel (x=15..32, y=19..26) with geometric golden crest diamond
    cv.fill_rect(15, 19, 32, 26, darkwood[1])
    cv.hline(15, 32, 19, darkwood[0])
    cv.hline(15, 32, 26, cha[4])
    cv.stroke_rect(17, 20, 30, 25, darkwood[2])
    # Golden diamond relief at center (23..24, 22..23)
    cv.fill_rect(22, 22, 25, 23, cha[5])
    cv.fill_rect(23, 21, 24, 24, orange[4])
    cv.put(23, 22, orange[5])

    # --- Desktop Props ---
    # 1) Stitched Dark-Navy Leather Blotter (x=15..33, y=7..15)
    cv.fill_rect(15, 7, 33, 15, navy[1])
    cv.stroke_rect(15, 7, 33, 15, kuro[0])
    for x in range(16, 33, 2):
        cv.put(x, 8, cha[4])
        cv.put(x, 14, cha[3])

    # 2) VIP Scout Contract Parchment Folio (x=18..28, y=8..14) + Wax Seal (ZERO text!)
    cv.fill_rect(18, 8, 28, 14, cream[5])
    cv.vline(23, 8, 14, cream[3])  # center fold
    cv.hline(18, 22, 8, white[6])
    # Faint broken ink ruled lines (strictly 2px dash + 1px dot, NO glyph shapes)
    for ry in (10, 12):
        cv.hline(19, 21, ry, kuro[3])
        cv.hline(25, 27, ry, kuro[3])
    # Crimson Wax Seal & ribbon on right page bottom
    cv.fill_rect(25, 12, 26, 13, red[3])
    cv.put(25, 12, red[4])
    cv.put(25, 14, red[2])
    cv.put(26, 15, red[2])

    # 3) Rolled Sealed Scroll on right side of desk (x=35..40, y=9..12)
    cv.hline(35, 40, 9, cream[6])
    cv.hline(35, 40, 10, cream[4])
    cv.hline(35, 40, 11, cha[5])
    cv.put(34, 10, cha[6])
    cv.put(41, 10, darkwood[1])
    cv.vline(37, 9, 11, red[3])  # crimson ribbon tie

    # 4) Brushed-Gold Fountain Pen Stand (x=30..33, y=7..12)
    cv.fill_rect(30, 11, 32, 12, orange[4])
    cv.put(31, 11, orange[5])
    # Angled black-and-gold fountain pen rising up-right
    cv.line(31, 10, 34, 5, kuro[1])
    cv.put(31, 10, steel[6])  # nib glint
    cv.put(33, 6, orange[5])  # gold pen band

    # 5) Glowing Cyan Mana Crystal Paperweight on left (x=8..13, y=5..13)
    # Soft cyan glow reflection on polished mahogany
    for gx, gy in ((8, 13), (9, 14), (10, 14), (11, 14), (12, 13), (7, 12), (13, 12)):
        cv.put(gx, gy, glass[3])
    # Brass hexagonal cradle base
    cv.hline(8, 12, 12, orange[4])
    cv.hline(9, 11, 13, cha[5])
    # Twin faceted crystal shards rising in 3/4
    # Tall primary shard (x=9..11, y=4..11)
    cv.vline(9, 6, 11, glass[5])
    cv.vline(10, 4, 11, glass[6])
    cv.vline(11, 6, 11, glass[3])
    cv.put(10, 4, white[6])
    cv.put(9, 5, white[6])
    # Secondary side shard (x=7..8, y=8..11) & right shard (x=12, y=8..11)
    cv.vline(8, 7, 11, glass[5])
    cv.vline(7, 9, 11, glass[4])
    cv.vline(12, 8, 11, glass[4])
    # Dark crystal contour only at outer silhouette above desk
    for ox, oy in ((9, 3), (10, 3), (11, 5), (8, 6)):
        cv.put_under(ox, oy, glass[1])

    return cv


# =============================================================================
# 4. hg-f18-in-executive-bookshelf (3x3 = 48x48, tall_furniture)
# =============================================================================


def build_executive_bookshelf(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48)
    darkwood = pal["darkwood"]
    kuro = pal["kuro"]
    cha = pal["cha"]
    orange = pal["orange"]
    red = pal["red"]
    navy = pal["navy"]
    foliage = pal["foliage"]
    glass = pal["glass"]
    pink = pal["pink"]
    white = pal["white"]
    steel = pal["steel"]

    draw_ground_shadow(cv, 3, 43, 45, 47, pal)

    # 3/4 Stepped Ebony & Brass Crown Top Plane (x=3..44, y=2..10 -> 9px deep)
    cv.fill_rect(4, 3, 43, 9, darkwood[3])
    cv.stroke_rect(3, 2, 44, 10, darkwood[0])
    for y in range(3, 9):
        for x in range(4, 44):
            g = hnoise(x // 3, y, 55)
            if y <= 5 and x < 34:
                cv.put(x, y, darkwood[4] if g > 140 else darkwood[3])
            else:
                cv.put(x, y, darkwood[3] if g > 160 else darkwood[2])
    # Stepped brass crown molding on front cornice (y=9..11)
    cv.hline(3, 44, 9, orange[4])
    cv.hline(3, 44, 10, cha[5])
    cv.hline(4, 43, 11, darkwood[0])
    # Decorative brass finial crest at center cornice top (x=21..26, y=1..3)
    cv.hline(21, 26, 2, orange[4])
    cv.hline(22, 25, 1, orange[5])
    cv.put(23, 1, white[5])

    # Main Ebony Cabinet Body (x=4..43, y=12..44)
    cv.fill_rect(4, 12, 43, 44, darkwood[1])
    cv.vline(4, 12, 44, darkwood[0])
    cv.vline(43, 12, 44, darkwood[0])

    # 4 Fluted Ebony & Brass Pilasters at x=4..5, 17..18, 29..30, 42..43
    pilasters = [4, 17, 29, 42]
    for px in pilasters:
        cv.vline(px, 12, 44, darkwood[3] if px < 30 else darkwood[2])
        cv.vline(px + 1, 12, 44, darkwood[1])
        # Brass capital & mid-blocks
        for py in (12, 22, 33, 43):
            cv.put(px, py, orange[4])
            cv.put(px + 1, py, cha[4])

    # Horizontal Shelf Dividers (with brass front inlay strips)
    for sy in (21, 22, 33, 34):
        cv.hline(5, 42, sy, cha[5] if sy in (22, 34) else darkwood[3])

    # --- TIER 1: Upper Raid Codices & Guild Ledger Shelves (y=13..20) ---
    bays = [(6, 16), (19, 28), (31, 41)]
    # Bay 1 books (crimson, navy, emerald, bronze tall codices)
    books_b1 = [
        (6, 7, 14, red[2], red[3], orange[4]),
        (8, 9, 13, navy[2], navy[3], orange[5]),
        (10, 10, 15, cha[4], cha[5], cream_c := pal["cream"][4]),
        (11, 12, 13, foliage[2], foliage[3], orange[4]),
        (13, 14, 14, red[1], red[2], cha[5]),
        (15, 16, 15, steel[2], steel[3], orange[4]),
    ]
    for bx0, bx1, by0, c_dark, c_lit, band in books_b1:
        cv.fill_rect(bx0, by0, bx1, 20, c_dark)
        cv.vline(bx0, by0, 20, c_lit)
        cv.hline(bx0, bx1, by0 + 2, band)
        cv.hline(bx0, bx1, 19, band)

    # Bay 2: Golden Astrolabe / Raid Chalice flanked by leaning grimoires
    for bx0, bx1, by0, col in ((19, 20, 14, navy[3]), (27, 28, 14, red[3])):
        cv.fill_rect(bx0, by0, bx1, 20, col)
        cv.hline(bx0, bx1, by0 + 1, orange[4])
    # Astrolabe ring at (23..24, 14..20)
    cv.fill_ellipse(23.5, 16.5, 2.6, 2.6, orange[4])
    cv.fill_ellipse(23.5, 16.5, 1.4, 1.4, darkwood[1])
    cv.put(23, 16, glass[5])
    cv.hline(22, 25, 20, orange[5])
    cv.vline(23, 18, 20, cha[5])

    # Bay 3 books
    books_b3 = [
        (31, 32, 13, navy[2], navy[3], orange[4]),
        (33, 34, 14, cha[3], cha[4], orange[5]),
        (35, 36, 13, red[2], red[3], orange[4]),
        (37, 37, 15, steel[3], steel[4], white[4]),
        (38, 39, 14, foliage[1], foliage[3], orange[4]),
        (40, 41, 15, navy[1], navy[2], cha[5]),
    ]
    for bx0, bx1, by0, c_dark, c_lit, band in books_b3:
        cv.fill_rect(bx0, by0, bx1, 20, c_dark)
        cv.vline(bx0, by0, 20, c_lit)
        cv.hline(bx0, bx1, by0 + 2, band)

    # --- TIER 2: Illuminated Blue-Glass Monster Core Relic Cubbies (y=23..32) ---
    core_specs = [
        # (x0, x1, core_cols)
        (6, 16, [red[2], red[3], red[4], orange[5]]),       # S-Rank Magma Dragon Core
        (19, 28, [glass[3], glass[5], glass[6], white[6]]), # S-Rank Sovereign Cyan Core
        (31, 41, [pink[1], pink[3], pink[4], white[5]]),    # S-Rank Chaos Amethyst Core
    ]
    for bx0, bx1, ccols in core_specs:
        # Illuminated sapphire/cyan glass interior backdrop
        for y in range(23, 33):
            for x in range(bx0, bx1 + 1):
                if y == 23:
                    cv.put(x, y, glass[4])  # downlight strip
                elif y <= 26:
                    cv.put(x, y, glass[2])
                else:
                    cv.put(x, y, glass[1])
        # Overhead LED pinpoint
        mx = (bx0 + bx1) // 2
        cv.hline(mx - 1, mx + 1, 23, glass[6])
        # Brass relic pedestal at bottom (y=31..32)
        cv.hline(mx - 2, mx + 2, 32, cha[5])
        cv.hline(mx - 1, mx + 1, 31, orange[4])
        # Floating faceted Monster Core orb/crystal (y=26..30)
        cv.fill_rect(mx - 2, 27, mx + 2, 29, ccols[1])
        cv.fill_rect(mx - 1, 26, mx + 1, 30, ccols[2])
        cv.put(mx - 1, 27, ccols[3])
        cv.put(mx, 27, ccols[3])
        cv.put(mx + 2, 29, ccols[0])
        # Diagonal glass pane reflection streak on top-left corner of cubby
        cv.line(bx0 + 1, 25, bx0 + 3, 23, glass[5])
        cv.line(bx0 + 1, 28, bx0 + 4, 25, glass[3])

    # --- TIER 3: Lower Ebony & Brass Vaulted Cabinet Doors (y=35..43) ---
    for bx0, bx1 in bays:
        cv.fill_rect(bx0, 35, bx1, 43, darkwood[2])
        cv.stroke_rect(bx0, 35, bx1, 43, darkwood[0])
        cv.stroke_rect(bx0 + 1, 36, bx1 - 1, 42, cha[4])
        mx = (bx0 + bx1) // 2
        cv.vline(mx, 36, 42, darkwood[0])  # double-door split
        cv.vline(mx - 1, 38, 40, orange[4])  # brass handles
        cv.vline(mx + 1, 38, 40, orange[5])

    # Heavy plinth base & brass corner feet (y=44..45)
    cv.hline(4, 43, 44, darkwood[0])
    for fx0, fx1 in ((4, 7), (17, 19), (28, 30), (40, 43)):
        cv.hline(fx0, fx1, 45, cha[5])

    return cv


# =============================================================================
# 5. hg-f18-in-espresso-wet-bar (3x2 = 48x32, low_furniture)
# =============================================================================


def build_espresso_wet_bar(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32)
    kuro = pal["kuro"]
    asphalt = pal["asphalt"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    orange = pal["orange"]
    cha = pal["cha"]
    darkwood = pal["darkwood"]
    red = pal["red"]
    glass = pal["glass"]
    foliage = pal["foliage"]

    # Ground shadow + subtle warm amber bounce at front base
    draw_ground_shadow(cv, 3, 27, 45, 30, pal)
    for x in range(7, 41, 2):
        cv.put(x, 29, darkwood[2])

    # 3/4 Dark Nero-Marquina Marble Countertop (x=3..44, y=8..16 -> 9px deep)
    cv.stroke_rect(3, 7, 44, 16, kuro[0])
    for y in range(8, 16):
        for x in range(4, 44):
            # Subtle dark marble grain + silver-white diagonal vein streaks
            vein = ((x + y * 2) % 17 == 0) or ((x - y * 3) % 23 == 0 and hnoise(x, y, 9) > 100)
            if vein:
                cv.put(x, y, steel[4] if (x + y) % 2 == 0 else kuro[4])
            else:
                cv.put(x, y, kuro[2] if (x + y < 34) else kuro[1])
    # Polished platinum-grey front bullnose edge (y=16)
    cv.hline(4, 43, 16, steel[3])
    cv.hline(4, 24, 16, steel[4])

    # Warm Amber Under-Counter LED Strip (y=17..18) + Ribbed Wood/Brass Front Fascia (y=19..27)
    cv.fill_rect(4, 17, 43, 27, darkwood[1])
    cv.vline(4, 17, 27, kuro[0])
    cv.vline(43, 17, 27, kuro[0])
    # Glowing amber strip tucked directly under marble lip!
    for x in range(5, 43):
        cv.put(x, 17, orange[5] if (x % 3 != 0) else orange[4])
        cv.put(x, 18, orange[3] if (x % 2 == 0) else cha[5])

    # Vertical architectural slats bathed in top-down warm amber light gradient
    for x in range(5, 43):
        is_slat = (x % 2 == 1)
        for y in range(19, 27):
            if is_slat:
                if y == 19:
                    c = cha[5]
                elif y == 20:
                    c = cha[4]
                elif y <= 22:
                    c = cha[3]
                elif y <= 24:
                    c = darkwood[3]
                else:
                    c = darkwood[2]
            else:
                c = cha[2] if y <= 20 else darkwood[1]
            cv.put(x, y, c)

    # Brushed steel kickplate at bottom (y=27..28)
    cv.hline(4, 43, 27, steel[2])
    cv.hline(4, 43, 28, kuro[0])

    # --- Countertop Props ---
    # 1) Chrome Dual-Group Espresso Machine (x=6..20, y=3..14)
    # Machine body shadow on marble
    cv.fill_rect(6, 13, 21, 14, kuro[0])
    # Chrome upper cup-warmer deck (x=6..20, y=4..6)
    cv.fill_rect(6, 4, 20, 6, steel[5])
    cv.stroke_rect(6, 4, 20, 13, steel[0])
    cv.hline(7, 19, 5, white[5])
    # Tiny white porcelain espresso demitasse cups stacked on warmer rail (y=2..4)
    for cx in (8, 11, 16):
        cv.fill_rect(cx, 2, cx + 1, 4, white[6])
        cv.put(cx + 1, 3, coolwhite[3])
    # Brushed stainless front brew head fascia (y=7..10)
    cv.fill_rect(7, 7, 19, 10, steel[4])
    cv.hline(7, 19, 7, white[6])
    # Pilot indicator LEDs (green power + amber pressure gauge)
    cv.put(8, 8, foliage[5])
    cv.put(13, 8, orange[4])
    cv.put(18, 8, orange[5])
    # Brew recess & dual portafilter group heads + handles
    cv.fill_rect(8, 9, 18, 12, kuro[1])
    for gx in (10, 15):
        cv.fill_rect(gx, 9, gx + 1, 10, steel[5])
        # Black portafilter handle jutting forward-down
        cv.put(gx, 11, kuro[0])
        cv.put(gx - 1, 12, kuro[2])
        # White espresso cups sitting on drip tray
        cv.fill_rect(gx, 11, gx + 1, 12, white[5])
    # Chrome steam wand on right (x=19, y=9..12)
    cv.vline(19, 8, 12, steel[5])
    # Stainless perforated drip tray (y=13)
    for x in range(7, 20):
        cv.put(x, 13, steel[5] if x % 2 == 0 else steel[2])

    # 2) Inset Bar Prep Sink & Gooseneck Chrome Faucet (x=23..29, y=5..14)
    cv.fill_rect(23, 10, 29, 14, steel[1])
    cv.stroke_rect(23, 10, 29, 14, steel[4])
    cv.fill_rect(24, 11, 28, 13, glass[2])
    cv.put(25, 12, glass[5])  # water glint
    # Gooseneck faucet curving from (26, 9) up to (26, 5) -> (25, 6)
    cv.vline(26, 5, 9, steel[5])
    cv.put(25, 5, white[6])
    cv.put(24, 6, steel[5])
    cv.put(24, 7, glass[6])  # tiny water droplet

    # 3) Brass Serving Tray with Crystal Decanters & Rocks Glasses (x=31..42, y=3..14)
    cv.fill_rect(31, 10, 42, 14, cha[3])
    cv.stroke_rect(31, 10, 42, 14, orange[4])
    # Amber Whiskey Crystal Decanter (x=32..35, y=3..12)
    cv.fill_rect(32, 7, 35, 12, orange[3])
    cv.vline(32, 7, 12, glass[6])
    cv.vline(33, 7, 11, orange[4])
    cv.put(33, 8, white[6])
    cv.fill_rect(33, 5, 34, 6, glass[5])  # neck
    cv.fill_rect(33, 3, 34, 4, white[6])  # faceted crystal stopper
    # Crimson Elixir Crystal Decanter (x=37..40, y=4..12)
    cv.fill_rect(37, 8, 40, 12, red[2])
    cv.vline(37, 8, 12, glass[6])
    cv.vline(38, 8, 11, red[3])
    cv.put(38, 9, white[6])
    cv.fill_rect(38, 6, 39, 7, glass[5])
    cv.put(38, 5, white[6])
    # Crystal rocks glass at (40..41, 11..13)
    cv.fill_rect(40, 11, 41, 13, glass[5])
    cv.put(40, 12, orange[4])

    return cv


# =============================================================================
# 6. hg-f18-in-armored-vault-door (3x3 = 48x48, structure)
# =============================================================================


def build_armored_vault_door(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48)
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    white = pal["white"]
    orange = pal["orange"]
    cha = pal["cha"]
    glass = pal["glass"]
    navy = pal["navy"]

    draw_ground_shadow(cv, 2, 43, 45, 47, pal)

    # 3/4 Top Armored Bulkhead Lintel Plane (x=4..43, y=2..9 -> 8px deep)
    cv.fill_rect(4, 2, 43, 9, ibushi[4])
    cv.stroke_rect(3, 2, 44, 9, steel[0])
    for y in range(3, 9):
        for x in range(4, 44):
            c = ibushi[6] if (y <= 4 and x < 34) else (ibushi[5] if y <= 6 else ibushi[4])
            if x in (11, 23, 35):  # structural top reinforcement ribs
                c = steel[2] if y > 3 else steel[5]
            cv.put(x, y, c)
    # Front header bevel & rivet strip (y=9..11)
    cv.hline(3, 44, 9, white[5])
    cv.hline(3, 44, 10, steel[3])
    for rx in range(6, 43, 5):
        cv.put(rx, 10, steel[6])

    # Main Armored Steel Portal Jambs (x=3..44, y=11..43)
    cv.fill_rect(3, 11, 44, 43, steel[2])
    cv.vline(3, 11, 43, steel[0])
    cv.vline(44, 11, 43, steel[0])
    # Left & Right beveled jamb piers (x=4..8 and x=39..43)
    for y in range(11, 43):
        cv.put(4, y, steel[4])
        cv.put(5, y, steel[3])
        cv.put(42, y, steel[2])
        cv.put(43, y, steel[1])
        if y % 6 == 2:
            cv.put(5, y, steel[5])
            cv.put(42, y, steel[4])

    # Recessed dark blast-frame pocket (x=8..39, y=11..42)
    cv.fill_rect(8, 11, 39, 42, kuro[1])
    cv.stroke_rect(8, 11, 39, 42, kuro[0])

    # Biometric Cyan Mana Scanner Panel on left jamb (x=4..8, y=23..29)
    cv.fill_rect(4, 23, 8, 29, kuro[0])
    cv.fill_rect(5, 24, 7, 28, glass[3])
    cv.fill_rect(5, 25, 7, 26, glass[6])
    cv.put(6, 25, white[6])

    # Massive Circular Brushed-Titanium Vault Door (cx=22.5, cy=26.5, r=14.2)
    cx, cy = 22.5, 26.5
    for y in range(11, 42):
        for x in range(8, 38):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > 14.3:
                continue
            # Outer dark vault seam
            if dist > 13.3:
                cv.put(x, y, kuro[0] if (dx > 0 or dy > 0) else steel[1])
            # Stepped outer titanium bevel ring
            elif dist > 11.4:
                ang_lit = (dx + dy)
                if ang_lit < -8:
                    cv.put(x, y, white[5])
                elif ang_lit < 2:
                    cv.put(x, y, ibushi[6])
                elif ang_lit < 10:
                    cv.put(x, y, ibushi[4])
                else:
                    cv.put(x, y, ibushi[2])
            # Deep locking bolt channel groove
            elif dist > 10.2:
                cv.put(x, y, kuro[1] if (dx + dy > 0) else steel[2])
            # Inner thick brushed platinum-steel core disc
            else:
                # Diagonal top-left to bottom-right metallic anisotropic sheen
                band = dx * 0.7 + dy * 0.7
                if -3.5 <= band <= -1.2:
                    cv.put(x, y, white[5])
                elif -6.5 <= band <= 1.5:
                    cv.put(x, y, steel[5])
                elif band < -6.5:
                    cv.put(x, y, steel[6])
                elif band < 6.0:
                    cv.put(x, y, steel[4])
                else:
                    cv.put(x, y, steel[3])

    # 8 Heavy Radial Steel Locking Piston Bolts bridging across the groove (r=10..13)
    for deg in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(deg)
        for rr in (10.2, 11.2, 12.2):
            bx = int(round(cx + math.cos(rad) * rr))
            by = int(round(cy + math.sin(rad) * rr))
            cv.put(bx, by, steel[6] if deg in (180, 225, 270) else steel[4])
            cv.put(bx, by + 1, kuro[1])

    # Massive Articulated Twin Barrel Hinges on Right Side (x=34..42, y=15..38)
    cv.fill_rect(37, 15, 41, 38, steel[1])
    for hy0, hy1 in ((15, 22), (31, 38)):
        cv.fill_rect(36, hy0, 41, hy1, steel[3])
        cv.stroke_rect(36, hy0, 41, hy1, kuro[0])
        cv.vline(37, hy0 + 1, hy1 - 1, white[5])
        cv.vline(38, hy0 + 1, hy1 - 1, steel[5])
        # Brass thrust-bearing bushing collars
        cv.hline(36, 41, hy0 + 1, orange[4])
        cv.hline(36, 41, hy1 - 1, cha[5])
        # Horizontal hinge arm bolting onto the circular door face
        cv.fill_rect(30, hy0 + 2, 36, hy1 - 2, steel[4])
        cv.hline(30, 36, hy0 + 2, steel[6])
        cv.hline(30, 36, hy1 - 2, kuro[1])
        cv.put(31, hy0 + 3, orange[4])

    # Glowing Cyan Biometric Seal Ring around the Central Wheel Hub (r=5.2)
    for y in range(20, 34):
        for x in range(16, 30):
            dist = math.hypot(x - cx, y - cy)
            if 4.6 <= dist <= 5.6:
                cv.put(x, y, glass[6] if (x + y < 49) else glass[4])

    # 6-Spoke Chrome & Brass Captain's Locking Wheel (cx=22.5, cy=26.5, r=4.2)
    # Cast shadow of raised wheel onto door (+1, +1)
    for deg in range(0, 360, 60):
        rad = math.radians(deg)
        for rr in (1.5, 2.5, 3.8):
            sx = int(round(cx + 1 + math.cos(rad) * rr))
            sy = int(round(cy + 1 + math.sin(rad) * rr))
            cv.put(sx, sy, kuro[1])
    # Wheel rim & spokes
    for y in range(22, 32):
        for x in range(18, 28):
            dist = math.hypot(x - cx, y - cy)
            if 3.3 <= dist <= 4.3:
                cv.put(x, y, white[6] if (x + y < 48) else steel[5])
    for deg in range(0, 360, 60):
        rad = math.radians(deg)
        for rr in (1.2, 2.2, 3.2):
            wx = int(round(cx + math.cos(rad) * rr))
            wy = int(round(cy + math.sin(rad) * rr))
            cv.put(wx, wy, orange[4] if rr < 2.0 else white[5])
    # Brass & cyan center cap
    cv.fill_rect(22, 26, 23, 27, orange[5])
    cv.put(22, 26, white[6])

    # Heavy Armored Steel Threshold Ramp at Base (x=4..43, y=42..46)
    cv.fill_rect(4, 42, 43, 45, steel[3])
    cv.hline(4, 43, 42, steel[5])
    cv.hline(3, 44, 46, kuro[0])
    # Subtle brass/gunmetal industrial tread grooves (no garish black/yellow stripes)
    for x in range(7, 41, 3):
        cv.vline(x, 43, 45, kuro[2])
        cv.put(x + 1, 43, cha[5])

    return cv


# =============================================================================
# 7. hg-f18-in-world-gate-wallmap (4x2 = 64x32, wall_mounted, hang=True)
# =============================================================================


def build_world_gate_wallmap(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 32)
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    navy = pal["navy"]
    teal = pal["teal"]
    tile = pal["tile"]
    glass = pal["glass"]
    red = pal["red"]
    orange = pal["orange"]
    white = pal["white"]
    foliage = pal["foliage"]

    # Wall cast shadow down-right (wall_mounted, hang=True)
    cv.fill_rect(4, 29, 62, 30, ink[0])
    cv.vline(62, 4, 30, ink[0])

    # 3/4 Panoramic Brushed-Titanium Bezel Frame (x=2..61, y=2..28)
    # Visible 3px top frame thickness (y=2..4)
    cv.fill_rect(2, 2, 61, 4, ibushi[5])
    cv.hline(3, 60, 2, steel[6])
    cv.fill_rect(2, 5, 61, 28, steel[2])
    cv.stroke_rect(2, 2, 61, 28, kuro[0])
    cv.hline(3, 60, 5, steel[5])
    cv.vline(3, 5, 27, steel[4])
    cv.vline(60, 5, 27, steel[1])
    cv.hline(3, 60, 27, steel[3])

    # Top mounting brackets & status beacons
    for bx in (8, 31, 54):
        cv.fill_rect(bx, 1, bx + 2, 2, steel[4])
        cv.put(bx + 1, 1, red[4] if bx == 31 else glass[5])

    # Dark Tactical Obsidian-Navy Display Screen (x=5..58, y=6..26)
    cv.fill_rect(5, 6, 58, 26, ink[0])
    # Subtle radar grid lines (every 9px horizontally, 5px vertically)
    for gx in range(13, 58, 9):
        for y in range(6, 24):
            cv.put(gx, y, ink[1])
    for gy in (11, 16, 21):
        for x in range(5, 59):
            cv.put(x, gy, navy[1] if gy == 16 else ink[1])

    # Stylized World Continent Silhouettes (pure geographical polygons, ZERO text!)
    continents = [
        # North America (x=8..18, y=8..15)
        (9, 8, 15, 10), (8, 9, 17, 12), (10, 12, 16, 14), (12, 14, 15, 15),
        # South America (x=15..20, y=16..22)
        (15, 16, 19, 18), (16, 18, 20, 20), (16, 20, 18, 22),
        # Greenland
        (19, 7, 22, 9),
        # Europe (x=26..33, y=8..13)
        (27, 8, 32, 10), (26, 10, 33, 12), (28, 12, 32, 13),
        # Africa (x=26..34, y=14..21)
        (26, 14, 33, 16), (27, 16, 34, 18), (29, 18, 33, 20), (30, 20, 32, 21),
        # Eurasia & East Asia (x=33..52, y=8..17)
        (33, 8, 49, 11), (34, 11, 51, 14), (36, 14, 48, 16), (40, 16, 43, 18),
        # Korean Peninsula & Japanese Archipelago hotspot (x=48..53, y=12..16)
        (49, 12, 50, 14), (52, 12, 53, 15),
        # SE Asia & Australia (x=46..54, y=18..22)
        (45, 18, 48, 19), (48, 19, 54, 22),
    ]
    for x0, y0, x1, y1 in continents:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                cv.put(x, y, teal[1] if (x + y) % 2 == 0 else tile[2])

    # Crisp tactical coastal edge highlight on continents
    for y in range(7, 23):
        for x in range(7, 56):
            if cv.get(x, y) in (teal[1], tile[2]):
                if cv.get(x, y - 1) in (ink[0], ink[1], navy[1]):
                    cv.put(x, y, teal[2])

    # Curved tactical trajectory link arcs connecting gate outbreaks
    for t in range(20):
        u = t / 19.0
        ax = int(round(29 + (49 - 29) * u))
        ay = int(round(12 + (13 - 12) * u - math.sin(u * math.pi) * 3.2))
        if t % 2 == 0:
            cv.put(ax, ay, glass[3])
    for t in range(18):
        u = t / 17.0
        ax = int(round(14 + (29 - 14) * u))
        ay = int(round(11 + (12 - 11) * u - math.sin(u * math.pi) * 2.5))
        if t % 2 == 0:
            cv.put(ax, ay, orange[3])

    # Helper for glowing concentric Gate Outbreak Rings
    def draw_outbreak(ox: int, oy: int, r_outer: int, ring_c: RGBA, mid_c: RGBA, core_c: RGBA) -> None:
        for dy in range(-r_outer, r_outer + 1):
            for dx in range(-r_outer, r_outer + 1):
                d = math.hypot(dx, dy)
                if r_outer - 0.65 <= d <= r_outer + 0.45:
                    if (dx + dy) % 2 == 0 or r_outer <= 3:
                        cv.put(ox + dx, oy + dy, ring_c)
                elif 1.2 <= d <= 2.0 and r_outer >= 4:
                    cv.put(ox + dx, oy + dy, mid_c)
        cv.put(ox, oy, core_c)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if r_outer >= 3:
                cv.put(ox + dx, oy + dy, mid_c)

    # 1) S-Rank Crimson Outbreak Ring over East Asia (x=49, y=13)
    draw_outbreak(49, 13, 4, red[3], red[4], white[6])
    # 2) Gold National-Level Gate Ring over Europe (x=29, y=12)
    draw_outbreak(29, 12, 3, orange[4], orange[5], white[6])
    # 3) Cyan Active Gate Rings over North America, South America & Indian Ocean
    draw_outbreak(14, 11, 3, glass[4], glass[5], white[6])
    draw_outbreak(18, 19, 2, glass[4], glass[5], glass[6])
    draw_outbreak(41, 16, 2, teal[4], glass[5], white[6])

    # Bottom Graphical Mana-Spectrum Equalizer Bar Strip (y=24..26, ZERO text/numbers!)
    cv.hline(5, 58, 23, tile[1])
    heights = [1, 2, 1, 2, 3, 2, 1, 2, 3, 1, 2, 1, 3, 2, 3, 2, 1, 2]
    for idx, bh in enumerate(heights):
        bx = 7 + idx * 3
        if bx > 56:
            break
        col = red[4] if idx in (12, 14) else (orange[4] if bh == 3 else (glass[5] if idx % 2 == 0 else foliage[5]))
        for by in range(26 - bh + 1, 27):
            cv.put(bx, by, col)
            cv.put(bx + 1, by, col)

    # Diagonal dark-glass reflection sheen at top-left of screen
    cv.line(6, 10, 10, 6, tile[3])
    cv.line(6, 13, 13, 6, tile[2])

    return cv


# =============================================================================
# 8. hg-f18-in-tactical-briefing-rows (4x2 = 64x32, low_furniture)
# =============================================================================


def build_tactical_briefing_rows(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 32)
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    navy = pal["navy"]
    glass = pal["glass"]
    blue = pal["blue"]
    orange = pal["orange"]
    red = pal["red"]
    white = pal["white"]

    draw_ground_shadow(cv, 3, 26, 60, 30, pal)

    # Four Ergonomic Dark Tactical Chairs tucked behind the curved console (y=2..13)
    chair_xs = [8, 21, 34, 47]
    for idx, cx0 in enumerate(chair_xs):
        # Slight amphitheater arc: outer chairs 1px higher (y_off=0), inner chairs y_off=1
        yo = 1 if idx in (1, 2) else 0
        # Headrest (cx0+2 .. cx0+6)
        cv.fill_rect(cx0 + 2, 2 + yo, cx0 + 6, 4 + yo, kuro[2])
        cv.stroke_rect(cx0 + 2, 2 + yo, cx0 + 6, 4 + yo, kuro[0])
        cv.hline(cx0 + 3, cx0 + 5, 2 + yo, steel[4])  # brushed steel headrest trim
        # Contoured shoulder bolsters & navy lumbar cushion (y=5..11)
        cv.fill_rect(cx0 + 1, 5 + yo, cx0 + 7, 11 + yo, navy[2])
        cv.stroke_rect(cx0, 5 + yo, cx0 + 8, 11 + yo, kuro[0])
        cv.vline(cx0 + 1, 6 + yo, 10 + yo, kuro[3])
        cv.vline(cx0 + 7, 6 + yo, 10 + yo, kuro[2])
        cv.hline(cx0 + 2, cx0 + 6, 6 + yo, navy[3])
        # Armrest tops flanking chair
        cv.hline(cx0 - 1, cx0, 9 + yo, steel[3])
        cv.hline(cx0 + 8, cx0 + 9, 9 + yo, steel[3])

    # Continuous Curved 3/4 Tactical Briefing Desk Row (x=3..60)
    # Gentle amphitheater curve: center dips +2px forward compared to outer wings
    def curve_y(x: int) -> int:
        norm = (x - 31.5) / 28.5
        return int(round(2.0 * (1.0 - norm * norm)))

    # Draw 3/4 Top Console Surface (depth 9px) + Front Armored Skirt (height 9px)
    for x in range(3, 61):
        cy_off = curve_y(x)
        top_y = 9 + cy_off
        lip_y = 17 + cy_off
        bot_y = 26 + cy_off

        # Outer vertical borders
        if x in (3, 60):
            cv.vline(x, top_y, bot_y, kuro[0])
            continue

        # Back rim of desk
        cv.put(x, top_y, kuro[0])
        cv.put(x, top_y + 1, steel[4])

        # 3/4 Slate-Steel Top Surface
        for y in range(top_y + 2, lip_y):
            c = kuro[3] if (x + y < 52) else kuro[2]
            if x in (17, 31, 45):  # subtle modular station seam
                c = kuro[1]
            cv.put(x, y, c)

        # Brushed-platinum bullnose front lip + glowing cyan accent strip
        cv.put(x, lip_y, steel[5] if x < 42 else steel[4])
        cv.put(x, lip_y + 1, glass[5] if (x % 14 not in (0, 1)) else steel[2])

        # Front Armored Modesty Fascia (navy recessed panels + steel ribs)
        is_rib = x in (4, 5, 17, 18, 31, 32, 45, 46, 58, 59)
        for y in range(lip_y + 2, bot_y):
            if is_rib:
                cv.put(x, y, steel[3] if y < lip_y + 5 else steel[2])
            else:
                cv.put(x, y, navy[1] if y < lip_y + 5 else navy[0])
        # Steel base rail
        cv.put(x, bot_y - 1, steel[2])
        cv.put(x, bot_y, kuro[0])

    # Four Individual Angled Hunter Tablet Consoles & Blue Status Pads on Desktop
    stations = [7, 20, 34, 47]
    for s_idx, sx in enumerate(stations):
        cy_off = curve_y(sx + 4)
        ty = 10 + cy_off

        # Angled tablet screen (width 7px, height 5px)
        cv.fill_rect(sx, ty, sx + 6, ty + 4, kuro[0])
        cv.hline(sx, sx + 6, ty, steel[4])  # top tablet bezel
        cv.fill_rect(sx + 1, ty + 1, sx + 5, ty + 3, blue[2])
        # Tactical hologram mini-graphs (unique per station, ZERO text!)
        if s_idx == 0:
            cv.hline(sx + 1, sx + 3, ty + 2, glass[5])
            cv.put(sx + 4, ty + 1, red[4])
            cv.put(sx + 2, ty + 1, glass[6])
        elif s_idx == 1:
            cv.put(sx + 3, ty + 2, orange[5])
            cv.put(sx + 2, ty + 2, glass[5])
            cv.put(sx + 4, ty + 2, glass[5])
            cv.put(sx + 3, ty + 1, white[6])
        elif s_idx == 2:
            cv.line(sx + 1, ty + 3, sx + 5, ty + 1, glass[6])
            cv.put(sx + 4, ty + 3, orange[4])
        else:
            cv.fill_rect(sx + 2, ty + 1, sx + 4, ty + 2, glass[5])
            cv.put(sx + 3, ty + 2, white[6])

        # Glowing Blue Palm/Status Touchpad in front of tablet
        cv.hline(sx + 1, sx + 5, ty + 5, glass[4])
        cv.put(sx + 2, ty + 5, glass[6])

        # Side station accessory (insulated hunter mug or tactical stylus dock)
        if s_idx in (0, 2):
            # Sleek steel tumbler at sx+8
            cv.fill_rect(sx + 8, ty + 2, sx + 9, ty + 4, steel[5])
            cv.put(sx + 8, ty + 2, white[5])
        else:
            # Dual LED comm indicator + stylus
            cv.put(sx + 8, ty + 3, orange[5] if s_idx == 1 else glass[6])
            cv.put(sx + 8, ty + 4, steel[4])

    return cv


# =============================================================================
# 9. hg-f18-in-squad-gear-lockers (3x3 = 48x48, tall_furniture)
# =============================================================================


def build_squad_gear_lockers(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48)
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    navy = pal["navy"]
    orange = pal["orange"]
    cha = pal["cha"]
    red = pal["red"]
    glass = pal["glass"]
    foliage = pal["foliage"]
    white = pal["white"]

    draw_ground_shadow(cv, 3, 43, 45, 47, pal)

    # 3/4 Top Steel Locker Roof Plane (x=4..43, y=4..10 -> 7px deep)
    cv.fill_rect(4, 4, 43, 10, steel[3])
    cv.stroke_rect(3, 3, 44, 10, kuro[0])
    for y in range(4, 10):
        for x in range(4, 44):
            c = steel[5] if (y <= 5 and x < 34) else (steel[4] if y <= 7 else steel[3])
            if x in (17, 30):
                c = steel[2]
            cv.put(x, y, c)
    # Tactical hardcase / ammo crate stored atop left locker bay (x=6..15, y=1..6)
    cv.fill_rect(6, 2, 15, 6, kuro[2])
    cv.stroke_rect(6, 1, 15, 6, kuro[0])
    cv.hline(7, 14, 2, kuro[4])
    cv.put(8, 4, orange[4])  # brass latch
    cv.put(13, 4, orange[4])
    # Rolled dark-navy bedroll/mat atop right bay (x=33..41, y=2..6)
    cv.fill_rect(33, 2, 41, 5, navy[2])
    cv.hline(33, 41, 2, navy[4])
    cv.vline(35, 2, 5, cha[5])  # leather strap
    cv.vline(39, 2, 5, cha[5])

    # Front header rail (y=10..11)
    cv.hline(3, 44, 10, steel[5])
    cv.hline(3, 44, 11, kuro[1])

    # 3-Bay Steel Locker Body (x=4..43, y=12..44)
    cv.fill_rect(4, 12, 43, 44, kuro[1])
    cv.stroke_rect(4, 12, 43, 44, kuro[0])
    # Vertical steel frame dividers at x=4..5, 17..18, 30..31, 42..43
    for px in (4, 17, 30, 42):
        cv.vline(px, 12, 44, steel[4] if px < 32 else steel[3])
        cv.vline(px + 1, 12, 44, steel[2])

    # Upper helmet cubby shelf (y=18) & lower boot bench shelf (y=37)
    for bx0, bx1 in ((6, 16), (19, 29), (32, 41)):
        cv.fill_rect(bx0, 12, bx1, 17, kuro[1])
        cv.hline(bx0, bx1, 18, steel[3])
        cv.fill_rect(bx0, 19, bx1, 36, kuro[0] if bx0 != 19 else kuro[1])
        # Perforated backwall pegboard dots
        for py in range(20, 36, 3):
            for px in range(bx0 + 1, bx1, 3):
                cv.put(px, py, kuro[2])
        cv.hline(bx0, bx1, 37, steel[3])
        cv.fill_rect(bx0, 38, bx1, 42, kuro[1])

    # --- BAY 1 (x=6..16, OPEN): Tactical Helmet, Combat Armor Vest & Boots ---
    # Upper shelf: Visored Hunter Tactical Helmet (x=9..13, y=13..17)
    cv.fill_rect(9, 13, 13, 17, steel[4])
    cv.hline(10, 12, 13, white[5])
    cv.hline(9, 13, 15, glass[5])  # glowing cyan visor slit
    # Hanging Combat Armor Vest (x=7..15, y=20..32)
    cv.put(11, 19, steel[4])  # coat hook
    cv.fill_rect(8, 21, 14, 31, navy[2])
    # Shoulder pauldrons
    cv.fill_rect(7, 21, 9, 24, steel[4])
    cv.fill_rect(13, 21, 15, 24, steel[3])
    # Segmented titanium chest plate + glowing cyan mana core on sternum
    cv.fill_rect(9, 23, 13, 28, steel[4])
    cv.hline(9, 13, 23, steel[5])
    cv.fill_rect(10, 25, 12, 26, glass[5])
    cv.put(11, 25, white[6])
    # Tactical belt pouches (y=29..31)
    for ux in (8, 11, 13):
        cv.fill_rect(ux, 29, ux + 1, 31, cha[4])
    # Bottom cubby: Pair of armored combat boots (x=8..14, y=38..42)
    for btx in (8, 12):
        cv.fill_rect(btx, 38, btx + 1, 42, kuro[3])
        cv.put(btx + 2, 41, kuro[2])
        cv.hline(btx, btx + 2, 42, steel[2])

    # --- BAY 2 (x=19..29, OPEN): Mana-Shield Buckler & Scabbarded Blades ---
    # Upper shelf: Rolled medkit & glowing mana flask
    cv.fill_rect(20, 14, 23, 17, red[3])
    cv.put(21, 15, white[6])  # cross dot
    cv.fill_rect(26, 13, 27, 17, glass[5])
    cv.put(26, 13, orange[4])  # cork

    # Two Scabbarded Hunter Swords leaning diagonally (y=20..36)
    cv.line(20, 21, 23, 35, red[2])      # crimson katana scabbard
    cv.line(21, 21, 24, 35, red[3])
    cv.put(20, 20, orange[5])            # gold tsuba/hilt
    cv.put(19, 19, kuro[3])

    cv.line(28, 21, 25, 35, navy[3])     # sapphire broadsword scabbard
    cv.line(27, 21, 24, 35, steel[4])
    cv.put(28, 20, orange[5])
    cv.put(29, 19, orange[4])

    # Mounted Round/Kite Mana-Shield Buckler in center (cx=24, cy=28, r=4.2)
    for y in range(24, 33):
        for x in range(20, 29):
            d = math.hypot(x - 24, y - 28)
            if 3.3 <= d <= 4.3:
                cv.put(x, y, orange[4] if (x + y < 52) else cha[4])
            elif d < 3.3:
                cv.put(x, y, steel[5] if (x + y < 51) else steel[3])
    # Glowing sapphire-cyan rune boss at shield center
    cv.fill_rect(23, 27, 25, 29, glass[4])
    cv.put(24, 28, white[6])
    cv.put(23, 27, glass[6])

    # Bottom cubby: Armored greaves
    cv.fill_rect(21, 38, 23, 42, steel[4])
    cv.fill_rect(25, 38, 27, 42, steel[3])

    # --- BAY 3 (x=32..41, SEMI-OPEN AJAR LOCKER DOOR): ---
    # Glimpsed interior on left strip (x=32..35): crimson S-rank hunter cloak + cyan vial
    cv.vline(33, 20, 35, red[3])
    cv.vline(34, 20, 35, red[2])
    cv.vline(33, 14, 17, glass[5])
    # Angled semi-open steel louvered locker door (x=35..41, y=12..42)
    cv.fill_rect(35, 12, 41, 42, steel[3])
    cv.vline(35, 12, 42, steel[5])  # lit ajar door edge!
    cv.vline(41, 12, 42, steel[1])
    # Louver ventilation slits (ZERO text!)
    for ly in (14, 16, 18, 34, 36, 38):
        cv.hline(37, 40, ly, kuro[1])
        cv.hline(37, 40, ly + 1, steel[4])
    # Recessed biometric lock handle + green ready LED
    cv.fill_rect(36, 24, 38, 28, kuro[1])
    cv.put(37, 25, foliage[5])
    cv.put(37, 27, steel[5])

    # Locker Base Plinth & Vent Slots (y=43..45)
    cv.hline(4, 43, 43, steel[2])
    cv.hline(4, 43, 44, kuro[0])
    for fx in (5, 17, 30, 41):
        cv.hline(fx, fx + 1, 45, steel[3])

    return cv


# =============================================================================
# 10. hg-f18-in-server-mainframe-rack (3x3 = 48x48, tall_furniture)
# =============================================================================


def build_server_mainframe_rack(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48)
    kuro = pal["kuro"]
    steel = pal["steel"]
    glass = pal["glass"]
    tile = pal["tile"]
    foliage = pal["foliage"]
    teal = pal["teal"]
    orange = pal["orange"]
    red = pal["red"]
    white = pal["white"]
    ink = pal["ink"]

    draw_ground_shadow(cv, 3, 43, 45, 47, pal)

    # Overhead Industrial Cable Tray (x=2..45, y=2..6) + Bundled Fiber Conduits
    cv.hline(2, 45, 2, steel[4])
    cv.hline(2, 45, 5, steel[3])
    for rx in range(3, 45, 4):
        cv.vline(rx, 2, 6, steel[2])
    # Glowing cyan fiber-optic & amber power trunk cables lying in the tray
    cv.hline(3, 44, 3, glass[5])
    cv.hline(3, 44, 4, orange[4])
    for drop_x in (10, 24, 38):
        cv.vline(drop_x, 4, 9, glass[4])
        cv.vline(drop_x + 1, 4, 9, kuro[2])

    # 3/4 Top Roof Planes of Triple High-Density Server Cabinets (y=6..11)
    racks = [(4, 16), (18, 30), (32, 44)]
    for rx0, rx1 in racks:
        cv.fill_rect(rx0, 6, rx1, 11, kuro[3])
        cv.stroke_rect(rx0, 6, rx1, 11, kuro[0])
        cv.hline(rx0 + 1, rx1 - 1, 7, steel[3])
        # Exhaust fan grill circle on roof
        mx = (rx0 + rx1) // 2
        cv.fill_rect(mx - 2, 8, mx + 2, 9, kuro[1])
        cv.put(mx, 8, glass[3])
        # Cable grommet collar
        cv.fill_rect(mx, 6, mx + 1, 7, steel[4])

    # Triple Mainframe Server Enclosures (y=12..44)
    for r_idx, (rx0, rx1) in enumerate(racks):
        # Outer dark-steel chassis
        cv.fill_rect(rx0, 12, rx1, 44, kuro[2])
        cv.stroke_rect(rx0, 12, rx1, 44, kuro[0])
        cv.vline(rx0 + 1, 12, 43, steel[3] if r_idx == 0 else steel[2])
        cv.vline(rx1 - 1, 12, 43, kuro[1])

        # Smoked Dark-Blue Tempered Glass Front Door (rx0+2 .. rx1-2, y=13..40)
        cv.fill_rect(rx0 + 2, 13, rx1 - 2, 40, ink[0])

        # Internal 1U/2U High-Density Blade Servers + Blinking Cyan/Emerald LED Columns
        for by in range(14, 40, 2):
            # Server blade faceplate
            cv.hline(rx0 + 3, rx1 - 3, by, kuro[1])
            # Left vertical LED column (cyan mana telemetry)
            n1 = hnoise(r_idx * 7, by, 101)
            if n1 > 60:
                cv.put(rx0 + 3, by, glass[6] if n1 > 190 else glass[4])
            # Right vertical LED column (emerald compute status + occasional amber spike)
            n2 = hnoise(r_idx * 13, by, 202)
            if n2 > 220:
                cv.put(rx1 - 3, by, orange[5])
            elif n2 > 65:
                cv.put(rx1 - 3, by, foliage[6] if n2 > 175 else foliage[4])
            # Drive bay activity micro-ticks in middle
            if by % 4 == 0:
                cv.put(rx0 + 5, by, teal[4])
                cv.put(rx0 + 7, by, glass[3])

        # Rack-specific centerpiece detail for non-repetitive handcrafted richness:
        if r_idx == 1:
            # Center Mainframe: Recessed Gate-Wave Oscilloscope Display (y=20..26)
            cv.fill_rect(rx0 + 3, 20, rx1 - 3, 26, ink[0])
            cv.stroke_rect(rx0 + 3, 20, rx1 - 3, 26, tile[2])
            wave_ys = [23, 21, 22, 25, 23, 21, 24]
            for wi, wy in enumerate(wave_ys):
                wx = rx0 + 4 + wi
                if wx <= rx1 - 4:
                    cv.put(wx, wy, white[6] if wy == 21 else glass[5])
        elif r_idx == 2:
            # Right Mainframe: Vertical liquid-mana cooling tubes glowing teal/cyan
            cv.vline(rx0 + 5, 15, 38, teal[4])
            cv.vline(rx0 + 7, 15, 38, glass[4])
            for py in (18, 25, 32):
                cv.put(rx0 + 5, py, white[5])
                cv.put(rx0 + 7, py + 2, glass[6])

        # Diagonal Smoked-Glass Door Specular Reflection Streak + Latch Handle
        cv.line(rx0 + 2, 18, rx0 + 6, 14, tile[3])
        cv.line(rx0 + 2, 29, rx0 + 8, 23, glass[2])
        cv.vline(rx1 - 2, 25, 28, steel[4])  # swing-handle latch

        # Bottom perforated intake grill & heavy leveling feet (y=41..45)
        for gx in range(rx0 + 2, rx1 - 1, 2):
            cv.put(gx, 42, kuro[0])
            cv.put(gx + 1, 42, steel[3])
        cv.hline(rx0 + 1, rx0 + 2, 45, steel[3])
        cv.hline(rx1 - 2, rx1 - 1, 45, steel[3])

    # Subtle cyan LED floor reflection dots at base
    for fx in (8, 24, 39):
        cv.put(fx, 45, glass[2])

    return cv


# =============================================================================
# 11. hg-f18-in-drone-feed-monitors (3x2 = 48x32, tall_furniture)
# =============================================================================


def build_drone_feed_monitors(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32)
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    glass = pal["glass"]
    foliage = pal["foliage"]
    teal = pal["teal"]
    navy = pal["navy"]
    blue = pal["blue"]
    red = pal["red"]
    orange = pal["orange"]
    pink = pal["pink"]
    white = pal["white"]

    draw_ground_shadow(cv, 6, 27, 42, 31, pal)

    # Wheeled H-Frame Mobile Steel Base (x=7..40, y=24..30)
    # Rear cross-bar & twin side outrigger legs
    cv.hline(10, 37, 25, steel[3])
    cv.hline(10, 37, 26, kuro[1])
    # Left & Right angled outrigger bars (3/4 depth)
    cv.line(11, 25, 8, 28, steel[4])
    cv.line(12, 25, 9, 28, steel[2])
    cv.line(36, 25, 39, 28, steel[4])
    cv.line(35, 25, 38, 28, steel[2])
    # 4 Locking Heavy Caster Wheels (front two at x=8..9, 38..39 y=28..30; rear two at x=12, 35 y=26..27)
    for wx, wy in ((8, 28), (38, 28)):
        cv.fill_rect(wx, wy, wx + 2, wy + 2, kuro[0])
        cv.put(wx + 1, wy, steel[4])
        cv.put(wx, wy + 1, orange[4])  # brake tab
    for wx, wy in ((12, 26), (34, 26)):
        cv.fill_rect(wx, wy, wx + 1, wy + 1, kuro[1])

    # Twin Vertical Steel Uprights (x=15..16 and x=31..32, y=20..26)
    for ux in (15, 31):
        cv.vline(ux, 20, 26, steel[4])
        cv.vline(ux + 1, 20, 26, kuro[1])

    # Lower Telemetry Receiver Box on Shelf (x=18..29, y=22..26)
    cv.fill_rect(18, 22, 29, 25, kuro[2])
    cv.stroke_rect(18, 22, 29, 25, kuro[0])
    cv.hline(19, 28, 22, steel[4])
    cv.put(20, 24, foliage[5])  # drone link LED
    cv.put(22, 24, glass[5])
    cv.put(27, 24, orange[4])

    # Top Drone-Link Dual Antennas & Sensor Pod atop Monitor Rig (y=0..2)
    cv.fill_rect(21, 1, 26, 2, steel[3])
    cv.put(23, 1, glass[6])
    cv.vline(19, 0, 2, steel[4])
    cv.vline(28, 0, 2, steel[4])

    # 3/4 Top Monitor Array Housing Thickness (x=5..42, y=2..4)
    cv.fill_rect(5, 2, 42, 4, steel[4])
    cv.hline(6, 41, 2, steel[5])
    cv.stroke_rect(5, 2, 42, 20, kuro[0])

    # 2x2 Array of Tactical Monitor Bezels (x=5..42, y=4..20)
    cv.fill_rect(6, 4, 41, 19, kuro[1])
    # Center vertical & horizontal steel mullion crossbars
    cv.vline(23, 3, 20, kuro[0])
    cv.vline(24, 3, 20, steel[2])
    cv.hline(5, 42, 11, kuro[0])
    cv.hline(5, 42, 12, steel[3])

    # Screen 1 (Top-Left: x=7..22, y=5..10) — Night-Vision Emerald Dungeon Cavern Silhouette
    cv.fill_rect(7, 5, 22, 10, foliage[0])
    # Stalactites hanging from cavern ceiling + cavern floor arch
    stalactites = [3, 1, 2, 4, 1, 0, 1, 3, 2, 1, 2, 1, 3, 2, 4, 2]
    for i, sh in enumerate(stalactites):
        sx = 7 + i
        cv.fill_rect(sx, 5 + sh, sx, 9, foliage[3] if 11 <= sx <= 17 else foliage[2])
        if sh > 0:
            cv.vline(sx, 5, 4 + sh, ink[0])
    # Glowing cavern path & drone reticle dot
    cv.hline(11, 17, 9, foliage[5])
    cv.put(14, 7, white[6])

    # Screen 2 (Top-Right: x=25..40, y=5..10) — Mana Thermal Heatmap (Boss Hotspot!)
    cv.fill_rect(25, 5, 40, 10, navy[1])
    for y in range(5, 11):
        for x in range(25, 41):
            d = math.hypot((x - 33) * 0.85, (y - 7.5) * 1.25)
            if d < 1.3:
                cv.put(x, y, white[6])
            elif d < 2.4:
                cv.put(x, y, orange[5])
            elif d < 3.6:
                cv.put(x, y, red[3])
            elif d < 5.0:
                cv.put(x, y, blue[3])
            else:
                cv.put(x, y, navy[2] if (x + y) % 2 == 0 else navy[1])

    # Screen 3 (Bottom-Left: x=7..22, y=13..18) — Cyan Wireframe Tunnel & Target Reticle
    cv.fill_rect(7, 13, 22, 18, ink[0])
    cv.stroke_rect(9, 14, 20, 17, glass[2])
    cv.stroke_rect(12, 15, 17, 16, glass[4])
    cv.line(7, 13, 12, 15, glass[3])
    cv.line(22, 13, 17, 15, glass[3])
    cv.line(7, 18, 12, 16, glass[3])
    cv.line(22, 18, 17, 16, glass[3])
    cv.put(14, 15, orange[5])  # lock-on pip
    cv.put(15, 16, orange[4])

    # Screen 4 (Bottom-Right: x=25..40, y=13..18) — Rift Energy Radar & Purple-Cyan Waveform
    cv.fill_rect(25, 13, 40, 18, ink[0])
    # Circular mini-radar on left of screen 4 (cx=29, cy=15.5)
    cv.stroke_rect(26, 14, 31, 17, teal[2])
    cv.put(28, 15, foliage[5])
    cv.put(29, 16, red[4])
    # High-energy rift spike graph on right (x=33..39)
    spikes = [17, 16, 14, 17, 13, 16, 15]
    for i, sy in enumerate(spikes):
        cv.vline(33 + i, sy, 17, pink[4] if sy <= 14 else glass[4])
        cv.put(33 + i, sy, white[6] if sy == 13 else pink[5])

    # Tiny bezel power LEDs under each monitor
    for lx in (21, 39):
        cv.put(lx, 11, glass[5])
        cv.put(lx, 19, foliage[5])

    return cv


# =============================================================================
# 12. hg-f18-in-command-podium (2x2 = 32x32, low_furniture)
# =============================================================================


def build_command_podium(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 32)
    navy = pal["navy"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    orange = pal["orange"]
    cha = pal["cha"]
    glass = pal["glass"]
    white = pal["white"]

    draw_ground_shadow(cv, 4, 26, 27, 30, pal)

    # Stepped Armored Navy & Brushed-Gold Plinth Base (x=5..26, y=25..29)
    cv.fill_rect(5, 26, 26, 28, navy[1])
    cv.stroke_rect(5, 26, 26, 29, kuro[0])
    cv.hline(6, 25, 26, cha[5])
    cv.hline(7, 24, 25, orange[4])
    cv.hline(6, 25, 28, steel[2])

    # Tapered 3/4 Dark-Navy & Gold-Trimmed Lectern Column (x=7..24, y=14..25)
    cv.fill_rect(8, 14, 23, 25, navy[1])
    for y in range(14, 25):
        cv.put(7, y, kuro[0])
        cv.put(24, y, kuro[0])
        # Brushed-gold chamfered side pilasters
        cv.put(8, y, orange[4] if y < 20 else cha[5])
        cv.put(9, y, cha[4])
        cv.put(22, y, cha[4])
        cv.put(23, y, cha[3])
        # Subtle royal-navy front panel gradient
        for x in range(10, 22):
            cv.put(x, y, navy[2] if (x + y < 34) else navy[1])

    # Guild Crest Emblem on Front Face of Podium (cx=15.5, y=16..23 — ZERO letters!)
    # Winged golden shield with cyan center gem
    cv.hline(11, 20, 17, orange[4])  # upper wing bar
    cv.hline(12, 19, 18, cha[6])
    # Shield body (x=13..18, y=16..23)
    cv.fill_rect(13, 16, 18, 20, orange[4])
    cv.fill_rect(14, 21, 17, 22, cha[5])
    cv.fill_rect(15, 23, 16, 23, cha[4])
    cv.put(13, 16, orange[5])
    cv.put(14, 16, white[5])
    # Cyan guild mana gem inside crest
    cv.fill_rect(15, 18, 16, 19, glass[5])
    cv.put(15, 18, white[6])
    # Vertical golden sword spine bisecting crest
    cv.vline(15, 15, 22, orange[5])

    # 3/4 Slanted Lectern Top Console Deck (x=4..27, y=7..14)
    cv.fill_rect(5, 7, 26, 13, navy[2])
    cv.stroke_rect(4, 7, 27, 13, kuro[0])
    # Brushed-gold & platinum side rails on slanted lectern top
    cv.hline(5, 26, 7, steel[5])
    cv.vline(5, 8, 12, orange[4])
    cv.vline(26, 8, 12, cha[4])
    # Front lip ledge with glowing cyan accent strip (y=13..14)
    cv.hline(4, 27, 13, orange[4])
    cv.hline(6, 25, 14, glass[5])
    cv.put(5, 14, kuro[0])
    cv.put(26, 14, kuro[0])

    # Console Touch Surface + Mini Holographic Projector Emitter (x=12..19, y=9..12)
    cv.fill_rect(8, 9, 23, 12, kuro[1])
    cv.fill_rect(13, 9, 18, 11, glass[4])
    cv.hline(14, 17, 10, white[6])  # projector lens core

    # Floating Cyan Mini-Hologram Beam & 3D Gate Diamond above Podium (x=12..19, y=1..9)
    # Upward light cone rays (binary alpha 255 crisp pixel beam!)
    for hx, hy, hc in (
        (13, 8, glass[3]), (18, 8, glass[3]),
        (12, 6, glass[3]), (19, 6, glass[3]),
        (14, 7, glass[4]), (17, 7, glass[4]),
        # Floating 3D tactical diamond/portal wireframe at y=2..6
        (15, 2, white[6]), (16, 2, glass[6]),
        (14, 3, glass[6]), (17, 3, glass[5]),
        (13, 4, glass[5]), (15, 4, white[6]), (16, 4, glass[6]), (18, 4, glass[4]),
        (14, 5, glass[5]), (17, 5, glass[4]),
        (15, 6, glass[6]), (16, 6, glass[5]),
    ):
        cv.put(hx, hy, hc)

    # Dual Curved Chrome Gooseneck Microphones (left x=7..9, right x=22..24, y=3..9)
    # Left mic
    cv.vline(7, 5, 9, steel[4])
    cv.put(8, 4, steel[5])
    cv.fill_rect(9, 3, 10, 4, kuro[1])  # foam windscreen
    cv.put(9, 3, orange[5])             # live mic tally ring
    # Right mic
    cv.vline(24, 5, 9, steel[4])
    cv.put(23, 4, steel[5])
    cv.fill_rect(21, 3, 22, 4, kuro[1])
    cv.put(22, 3, orange[5])

    return cv


# =============================================================================
# Sprite Registry & Atomic Staging Main
# =============================================================================

SpriteSpec = Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], Dict[str, object]]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "hg-f18-in-guild-emblem-carpet",
        (64, 48),
        build_guild_emblem_carpet,
        {
            "id": "hg-f18-in-guild-emblem-carpet",
            "name": "길드 마스터 황금 문장 카펫",
            "type": "ground_deco",
            "place": "ground",
            "w": 4,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "carpet",
                "rug",
                "crest",
                "ground",
            ],
            "description": "로열 네이비와 크림슨 직조 바탕 중앙에 황금 방패·교차 검 길드 문장(무문자)과 금빛 술 장식 테두리를 수놓은 대형 길드 마스터 카펫.",
        },
    ),
    (
        "hg-f18-in-trophy-monster-head",
        (48, 32),
        build_trophy_monster_head,
        {
            "id": "hg-f18-in-trophy-monster-head",
            "name": "S급 마수 박제 트로피 현판",
            "type": "wall_mounted",
            "hang": True,
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "trophy",
                "wyvern",
                "wall-mounted",
                "hanging",
            ],
            "description": "교차한 의장용 창과 광택 다크우드 방패 현판 위에 호박빛 안광이 타오르는 뿔 달린 S급 와이번·드레이크 두개골 트로피를 장식한 벽걸이 현판.",
        },
    ),
    (
        "hg-f18-in-vip-contract-table",
        (48, 32),
        build_vip_contract_table,
        {
            "id": "hg-f18-in-vip-contract-table",
            "name": "길드 스카우트 계약 테이블",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "desk",
                "table",
                "contract",
                "vip",
            ],
            "description": "다크 마호가니와 브러시드 골드 마감 3/4 중역 테이블 위에 가죽 데스크 매트, 봉인된 스카우트 계약서·두루마리, 만년필 스탠드, 시안 마정석 문진을 갖춘 VIP 계약 테이블.",
        },
    ),
    (
        "hg-f18-in-executive-bookshelf",
        (48, 48),
        build_executive_bookshelf,
        {
            "id": "hg-f18-in-executive-bookshelf",
            "name": "길드장 흑단 서가·성유물장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "bookshelf",
                "cabinet",
                "relic",
                "monster-core",
            ],
            "description": "상단 레이드 고문서 양장본 서가와 중단 블루 글래스 조명 아래 S급 마정석 코어 3종을 진열한 흑단·황동 길드장 전용 성유물 서가장.",
        },
    ),
    (
        "hg-f18-in-espresso-wet-bar",
        (48, 32),
        build_espresso_wet_bar,
        {
            "id": "hg-f18-in-espresso-wet-bar",
            "name": "길드 VIP 라운지 에스프레소 바",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "wet-bar",
                "espresso",
                "lounge",
                "counter",
            ],
            "description": "다크 마블 상판 위에 크롬 듀얼그룹 에스프레소 머신과 크리스탈 디캔터 세트를 갖추고 하단 앰버 간접조명이 은은하게 비치는 VIP 라운지 웨트 바.",
        },
    ),
    (
        "hg-f18-in-armored-vault-door",
        (48, 48),
        build_armored_vault_door,
        {
            "id": "hg-f18-in-armored-vault-door",
            "name": "길드 금고 티타늄 원형 방폭문",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "guild-hq",
                "vault",
                "door",
                "titanium",
                "security",
            ],
            "description": "중장갑 스틸 격벽 프레임 안에 다중 스포크 잠금 핸들과 대형 경첩, 시안 생체·마력 인증 씰 조명을 갖춘 원형 브러시드 티타늄 길드 금고 방폭문.",
        },
    ),
    (
        "hg-f18-in-world-gate-wallmap",
        (64, 32),
        build_world_gate_wallmap,
        {
            "id": "hg-f18-in-world-gate-wallmap",
            "name": "전세계 게이트 변이 상황판",
            "type": "wall_mounted",
            "hang": True,
            "w": 4,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "wallmap",
                "screen",
                "wall-mounted",
                "hanging",
            ],
            "description": "레이더 격자선과 대륙 실루엣 위로 크림슨·골드·시안 게이트 발생 동심원 파장을 실시간 표시하는 무문자 파노라마 전술 상황판.",
        },
    ),
    (
        "hg-f18-in-tactical-briefing-rows",
        (64, 32),
        build_tactical_briefing_rows,
        {
            "id": "hg-f18-in-tactical-briefing-rows",
            "name": "공격대 전술 브리핑 데스크열",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "desk",
                "console",
                "tactical",
                "raid",
            ],
            "description": "완만한 곡선형 3/4 전술 브리핑 콘솔 데스크 위에 4기의 헌터 태블릿 단말기와 블루 상태 패드를 배치하고 등받이 전술 체어를 밀어 넣은 브리핑 좌석열.",
        },
    ),
    (
        "hg-f18-in-squad-gear-lockers",
        (48, 48),
        build_squad_gear_lockers,
        {
            "id": "hg-f18-in-squad-gear-lockers",
            "name": "공격대 전술 장비 락커장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "locker",
                "armor",
                "weapons",
                "raid",
            ],
            "description": "전술 방탄 아머 베스트와 마력 방패 버클러, 검집에 꽂힌 도검 및 전투화를 수납한 오픈·반개방 3열 스틸 공격대 전술 장비 락커장.",
        },
    ),
    (
        "hg-f18-in-server-mainframe-rack",
        (48, 48),
        build_server_mainframe_rack,
        {
            "id": "hg-f18-in-server-mainframe-rack",
            "name": "게이트 파장 연산 서버랙",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "server",
                "mainframe",
                "rack",
                "tech",
            ],
            "description": "상부 광케이블 트레이와 스모크 강화유리 도어 너머로 시안·에메랄드 연산 LED 열과 파장 오실로스코프가 점멸하는 3연장 고밀도 메인프레임 서버랙.",
        },
    ),
    (
        "hg-f18-in-drone-feed-monitors",
        (48, 32),
        build_drone_feed_monitors,
        {
            "id": "hg-f18-in-drone-feed-monitors",
            "name": "정찰 드론 멀티 모니터 스탠드",
            "type": "tall_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "monitor",
                "drone",
                "stand",
                "heatmap",
            ],
            "description": "이동식 캐스터 스틸 스탠드 위에 던전 동굴 야간투시 실루엣과 마력 열화상 히트맵·와이어프레임을 비추는 2x2 멀티 모니터 스탠드.",
        },
    ),
    (
        "hg-f18-in-command-podium",
        (32, 32),
        build_command_podium,
        {
            "id": "hg-f18-in-command-podium",
            "name": "공격대장 작전 지휘 연단",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "briefing-room",
                "podium",
                "lectern",
                "hologram",
                "command",
            ],
            "description": "다크 네이비·브러시드 골드 마감 전면 길드 문장 연단 위에 듀얼 구즈넥 마이크와 시안 미니 홀로그램 프로젝터 빔을 갖춘 공격대장 지휘 연단.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V28 hunter-gate Guild HQ & Raid Briefing Room Interior sprites (12 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []

    # Stage inside parent directory so os.replace is guaranteed same-filesystem atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v28_", dir=str(args.out_dir.parent)
    ) as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged_pngs: List[Tuple[str, Path]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )
            staged_pngs.append((sprite_id, stage_png))
            meta_entries.append(dict(meta_dict))

        stage_meta = stage_dir / "meta_v28.json"
        stage_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic os.replace into final pieces/ and meta_v28.json
        for sprite_id, stage_png in staged_pngs:
            dest_png = args.out_dir / f"{sprite_id}.png"
            os.replace(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-replace verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

        os.replace(stage_meta, args.meta_out)
        print(f"[OK] Atomically wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
