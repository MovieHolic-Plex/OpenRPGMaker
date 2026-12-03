#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F32) — Snow-North Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/snow-north.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
crisp pure snowdrifts & cold Nordic spruce/granite (ZERO yellow snow!), rich 3/4 roof
planes (42-58% of building height) with north-receding gable ridges, warm hearthlight &
aurora-cyan lancets, centered south entrances, 2-tone ground contact shadows, and strict
Mode-1 (`방식 1`) Nordic/Frost Pictogram Shields & Plaques (ZERO text/letters).

Generates 4 Hero Buildings:
  1. sn-f18-bld-jarl-mead-great-hall.png (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  2. sn-f18-bld-frost-rune-cathedral.png (7x8 tiles = 112x128px, signSlot: dx=2, dy=5, w=3, h=1)
  3. sn-f18-bld-dwarven-snow-forge.png   (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. sn-f18-bld-arctic-hunter-guild.png  (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "meta_f32.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_fjord_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone cold Nordic contact shadow anchored beneath granite/timber plinths."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge_dist = min(x - x0, x1 - x, y1 - y)
            if x in (x0, x1) and y in (y0, y1):
                continue
            if (x - x0 + y - y0 < 2) or (x1 - x + y1 - y < 2):
                continue
            tone = 0 if (y <= y0 + 2 and edge_dist >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_pure_snow_cushion(
    cv: Canvas, x0: int, x1: int, y_base: int, height: int, seed: int = 0
) -> None:
    """Crisp pure-white & glacial-blue snowbank (ZERO yellow tones)."""
    mid = 0.5 * (x0 + x1)
    half = max(1.0, 0.5 * (x1 - x0))
    for x in range(x0, x1 + 1):
        nd = abs(x - mid) / half
        dome = max(1, int(round(height * (1.0 - 0.72 * (nd ** 1.8)))))
        wobble = (_hnoise(x // 3, y_base, seed) % 2) - 1
        top_y = y_base - max(1, dome + wobble) + 1
        for y in range(top_y, y_base + 1):
            if y == top_y:
                cv.p(x, y, C("white", 6 if x <= mid + 3 else 5))
            elif y == y_base:
                cv.p(x, y, C("coolwhite", 2))
            elif y == y_base - 1:
                cv.p(x, y, C("coolwhite", 3 if x > mid else 4))
            else:
                cv.p(x, y, C("white", 5 if x < mid else 4))


def draw_icicle_fringe(
    cv: Canvas, x0: int, x1: int, y_eave: int, seed: int = 11, max_len: int = 6
) -> None:
    """Sparkling glacial blue-white icicles dripping beneath snowy eaves."""
    x = x0 + 2
    while x <= x1 - 2:
        h = _hnoise(x, y_eave, seed)
        length = 2 + (h % max_len)
        for dy in range(length):
            if dy == 0:
                cv.p(x, y_eave + dy, C("white", 6))
                if length >= 4 and x + 1 <= x1 - 1:
                    cv.p(x + 1, y_eave + dy, C("coolwhite", 4))
            elif dy == length - 1:
                cv.p(x, y_eave + dy, C("glass", 5))
            elif dy == 1:
                cv.p(x, y_eave + dy, C("coolwhite", 5))
            else:
                cv.p(x, y_eave + dy, C("glass", 6 if dy == 2 else 4))
        x += 3 + (h % 4)


def draw_viking_round_shield(
    cv: Canvas, cx: int, cy: int, r: int = 5, variant: int = 0
) -> None:
    """Painted wooden Viking round shield with forged steel rim and boss."""
    r2_outer = (r + 0.35) ** 2
    r2_rim = (r - 0.85) ** 2
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 > r2_outer:
                continue
            if d2 >= r2_rim:
                # Steel rim with top-left cold highlight
                cv.p(x, y, C("steel", 1 if (dx + dy > r) else (5 if (dx + dy < -1) else 3)))
            elif d2 <= 2.2:
                # Central steel shield boss (umbo)
                cv.p(x, y, C("white", 6) if (dx <= 0 and dy <= 0 and d2 <= 1) else C("steel", 4))
            else:
                # Pinwheel quarters: crimson/amber or cobalt/glacial-white
                q = (1 if dx >= 0 else 0) ^ (1 if dy >= 0 else 0)
                shade = 1 if (dx + dy < 0) else 0
                if variant % 2 == 0:
                    c = C("red", 3 + shade) if q == 0 else C("orange", 4 + shade)
                else:
                    c = C("blue", 3 + shade) if q == 0 else C("white", 4 + shade)
                cv.p(x, y, c)


def draw_nordic_wall_brazier(cv: Canvas, bx: int, by: int, aurora: bool = False) -> None:
    """Wrought-iron wall sconce / brazier casting warm amber or cold aurora flame."""
    # Iron bracket & cage
    cv.hline(bx - 1, bx + 1, by + 5, C("steel", 1))
    cv.vline(bx, by + 3, by + 6, C("steel", 1))
    cv.rect(bx - 2, by + 1, bx + 2, by + 3, C("steel", 0))
    cv.p(bx - 2, by + 1, C("steel", 4))
    cv.p(bx + 2, by + 1, C("steel", 3))
    if aurora:
        cv.hline(bx - 1, bx + 1, by + 2, C("teal", 3))
        cv.hline(bx - 1, bx + 1, by + 1, C("foliage", 5))
        cv.p(bx, by + 1, C("white", 6))
        cv.hline(bx - 1, bx + 1, by, C("glass", 5))
        cv.p(bx, by - 1, C("foliage", 6))
        cv.p(bx, by - 2, C("teal", 4))
    else:
        cv.hline(bx - 1, bx + 1, by + 2, C("red", 4))
        cv.hline(bx - 1, bx + 1, by + 1, C("orange", 5))
        cv.p(bx, by + 1, C("white", 6))
        cv.hline(bx - 1, bx + 1, by, C("orange", 4))
        cv.p(bx, by - 1, C("orange", 5))
        cv.p(bx - 1, by - 1, C("red", 4))
        cv.p(bx, by - 2, C("orange", 3))


# ==============================================================================
# 1. VIKING JARL'S STAVE GREAT MEAD-HALL (8x7 tiles = 128x112px)
#    signSlot: {"dx": 2, "dy": 4, "w": 4, "h": 1} -> x=32..95, y=64..79
# ==============================================================================
def build_jarl_mead_great_hall() -> Canvas:
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Cold Fjord Shadow & Coursed Granite Plinth + Snowbanks (y=96..110)
    # ------------------------------------------------------------------
    draw_fjord_shadow(cv, 4, 102, 123, 110)

    for y in range(96, 107):
        inset = 2 if y >= 105 else 0
        x0, x1 = 6 + inset, 121 - inset
        course = (y - 96) // 4
        ry = (y - 96) % 4
        stagger = 6 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 106:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 12
            is_mortar = ry == 0 or bx == 0
            if is_mortar:
                cv.p(x, y, C("stone", 1))
            else:
                light = 1 if (ry == 1 and bx <= 8 and x < 88) else 0
                shade = -1 if x > 98 else 0
                tone = max(2, min(6, 3 + light + shade + (_hnoise(x // 4, course, 3) % 2)))
                cv.p(x, y, C("stone", tone))

    # Central stepped fjord-granite portal threshold (x=45..82, y=102..109)
    for step_i, sy in enumerate((102, 105, 108)):
        sx0 = 47 - step_i * 2
        sx1 = 80 + step_i * 2
        cv.rect(sx0, sy, sx1, sy + 2, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5 - (step_i // 2)))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", 3))
        for jx in range(sx0 + 8, sx1 - 4, 9):
            cv.vline(jx, sy, sy + 1, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Carved Nordic Spruce Stave & Log Hall Walls (y=57..96)
    # ------------------------------------------------------------------
    for y in range(57, 97):
        x0, x1 = 8, 119
        log_row = (y - 57) % 5
        log_idx = (y - 57) // 5
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.p(x, y, C("darkwood", 0))
                continue
            # Under-eave shadow band (y=57..60)
            if y <= 60:
                cv.p(x, y, C("darkwood", 1 if y <= 58 else 2))
                continue
            # Horizontal seasoned Nordic spruce logs
            grain = (_hnoise(x // 6, log_idx, 19) % 2)
            if log_row == 0:
                cv.p(x, y, C("darkwood", 1))
            elif log_row == 1:
                cv.p(x, y, C("cha", 5 + grain if x < 84 else 4))
            elif log_row == 2:
                cv.p(x, y, C("cha", 4 + grain if x < 92 else 3))
            elif log_row == 3:
                cv.p(x, y, C("wood", 3 if x < 90 else 2))
            else:
                cv.p(x, y, C("darkwood", 2))

    # Massive vertical tarred stave corner pillars & portal stave columns with knotwork
    for px0 in (8, 30, 94, 114):
        px1 = px0 + 4 if px0 in (8, 114) else px0 + 3
        for y in range(57, 97):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    cv.p(x, y, C("darkwood", 0))
                elif (y - 60) % 4 == 0 and x == px0 + 2:
                    # Carved bronze-gilded Viking Urnes knotwork stud
                    cv.p(x, y, C("orange", 4 if y % 8 == 0 else 3))
                else:
                    cv.p(x, y, C("darkwood", 3 if x == px0 + 1 else 2))
        # Forged frost-iron stave collar bands
        for by in (63, 79, 93):
            cv.hline(px0, px1, by, C("steel", 1))
            cv.hline(px0 + 1, px1 - 1, by - 1, C("steel", 4))

    # Protruding saddle-notched log ends at left (x=5..8) and right (x=119..122)
    for ly in range(62, 95, 5):
        for lx0, lx1 in ((5, 8), (119, 122)):
            cv.rect(lx0, ly, lx1, ly + 3, C("darkwood", 0))
            cv.rect(lx0 + 1, ly + 1, lx1 - 1, ly + 2, C("cha", 6 if lx0 < 50 else 4))
            cv.p(lx0 + 1, ly + 1, C("cha", 7 if lx0 < 50 else 5))

    # ------------------------------------------------------------------
    # C. Steep 3/4 Snow-Mantled Dark Spruce Shingle Roof + Gable Front (y=1..58)
    # ------------------------------------------------------------------
    # Main broad 3/4 pitched dark-tarred spruce dragon-scale shingle roof (y=13..57)
    for y in range(13, 58):
        t = (y - 13) / 44.0
        spread = int(round(t * 7.0))
        rx0 = 10 - spread
        rx1 = 117 + spread
        shingle_course = (y - 13) // 4
        sy = (y - 13) % 4
        stagger = 3 if shingle_course % 2 == 1 else 0

        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (13, 57):
                cv.p(x, y, C("kuro", 0))
                continue
            sx = (x + stagger) % 6
            # Base dark-tarred spruce dragon-scale shingle texture
            if sy == 3 or (sy == 2 and sx in (0, 5)):
                base_c = C("darkwood", 0 if x > 82 else 1)
            elif sy == 0:
                base_c = C("kuro", 3 if x < 76 else 2)
            else:
                base_c = C("darkwood", 3 if (x < 78 and sx in (2, 3)) else 2)
            cv.p(x, y, base_c)

    # Lush sculpted pure-white snowdrifts draped across the main 3/4 roof (ZERO yellow!)
    for y in range(15, 56):
        t = (y - 13) / 44.0
        spread = int(round(t * 7.0))
        rx0 = 12 - spread
        rx1 = 115 + spread
        for x in range(rx0, rx1 + 1):
            # Leave organic patches of dark tarred spruce shingles peeking through
            patch_wave = math.sin(x * 0.14 + y * 0.09) + 0.55 * math.cos(x * 0.27 - y * 0.18)
            is_ridge_snow = y <= 21
            is_eave_drift = y >= 47
            if not is_ridge_snow and not is_eave_drift and patch_wave > 0.68:
                continue
            pillow = (_hnoise(x // 5, y // 4, 41) % 3)
            if y <= 17 or (is_eave_drift and y <= 50 and x < 88):
                cv.p(x, y, C("white", 6))
            elif y >= 54:
                cv.p(x, y, C("coolwhite", 2 if x > 70 else 3))
            elif x > 92:
                cv.p(x, y, C("coolwhite", 3 + min(2, pillow)))
            else:
                cv.p(x, y, C("white", 4 + min(2, pillow)))

    # Carved dark-spruce & bronze roof ridge crest beam + central smoke louver (y=10..15)
    cv.rect(9, 11, 118, 14, C("darkwood", 0))
    cv.hline(10, 117, 12, C("cha", 4))
    cv.hline(10, 117, 13, C("darkwood", 2))
    for rx in range(16, 113, 8):
        cv.p(rx, 11, C("orange", 4))
        cv.p(rx, 12, C("orange", 5))

    # Flanking roof smoke-hole dormers with warm amber hearth glow (x=24..34 and x=93..103, y=26..38)
    for dx0 in (23, 93):
        dx1 = dx0 + 11
        cv.rect(dx0, 27, dx1, 38, C("darkwood", 0))
        cv.rect(dx0 + 1, 26, dx1 - 1, 30, C("white", 6 if dx0 < 60 else 5))
        cv.hline(dx0 + 1, dx1 - 1, 30, C("coolwhite", 3))
        cv.rect(dx0 + 2, 31, dx1 - 2, 37, C("darkwood", 2))
        # Warm glowing louver slits
        cv.rect(dx0 + 3, 32, dx0 + 5, 36, C("orange", 4))
        cv.rect(dx0 + 6, 32, dx0 + 8, 36, C("orange", 5))
        cv.p(dx0 + 4, 33, C("white", 6))
        cv.p(dx0 + 7, 33, C("white", 6))

    # Central North-South Gable-Front Projection (`requireGableFront` — north-receding ridge!)
    # Ridge runs vertically at x=63..64 from y=11 down to gable apex, bargeboards splay to x=36..91 at y=57
    for y in range(13, 58):
        if y < 20:
            # Dark-tarred spruce & bronze north-receding ridge spine connecting gable to main ridge
            for x in range(60, 68):
                if x in (60, 67):
                    cv.p(x, y, C("darkwood", 0))
                elif x in (63, 64):
                    cv.p(x, y, C("orange", 5 if y % 2 == 0 else 4))
                else:
                    cv.p(x, y, C("cha", 5 if x < 64 else 3))
        else:
            half_w = 4 + int(round((y - 20) * 24.0 / 37.0))
            gx0, gx1 = 63 - half_w, 64 + half_w
            for x in range(gx0, gx1 + 1):
                dist_edge = min(x - gx0, gx1 - x)
                if dist_edge == 0:
                    cv.p(x, y, C("darkwood", 0))
                elif dist_edge <= 2:
                    # Heavy carved gilded-trim bargeboard (`박공 풍판`) with pure snow cap
                    cv.p(x, y, C("white", 6) if dist_edge == 1 and y < 52 else C("cha", 5 if x < 64 else 3))
                elif dist_edge == 3:
                    cv.p(x, y, C("darkwood", 1))
                else:
                    # Recessed carved stave gable tympanum with vertical boarding & golden ridge post
                    if x in (63, 64) and y <= 35:
                        cv.p(x, y, C("orange", 5 if y % 3 != 0 else 4))
                    elif (x - 40) % 4 == 0:
                        cv.p(x, y, C("darkwood", 1))
                    else:
                        cv.p(x, y, C("wood", 3 if x < 64 else 2))

    # Carved golden solar rose & twin shields inside the upper gable tympanum (y=36..55)
    cv.disc(63.5, 44.0, 5.2, C("darkwood", 0))
    cv.disc(63.5, 44.0, 4.0, C("orange", 3))
    cv.disc(63.5, 44.0, 2.4, C("orange", 5))
    cv.p(63, 44, C("white", 6))
    cv.p(64, 44, C("white", 6))
    draw_viking_round_shield(cv, 50, 50, r=4, variant=0)
    draw_viking_round_shield(cv, 77, 50, r=4, variant=1)

    # 3 Iconic Carved Dragon-Head Gable Finials (`용머리 박공` — Left Ridge, Right Ridge, Center Apex!)
    dragon_side_offsets = [
        (0, 0, "neck_d"), (-1, 0, "neck_m"), (-2, -1, "neck_m"), (-3, -2, "neck_l"),
        (-1, -1, "neck_l"), (-2, -2, "gold"), (-3, -3, "neck_l"), (-4, -4, "neck_l"),
        (-4, -3, "neck_m"), (-5, -5, "neck_l"), (-5, -4, "gold"), (-6, -6, "neck_l"),
        (-6, -5, "neck_m"), (-7, -7, "head_l"), (-7, -6, "eye"), (-8, -7, "head_l"),
        (-8, -8, "horn"), (-7, -9, "horn"), (-6, -10, "horn_tip"),
        (-9, -7, "snout"), (-10, -8, "snout"), (-11, -8, "snout_tip"),
        (-9, -5, "jaw"), (-10, -5, "jaw"), (-11, -6, "tongue"), (-12, -6, "tongue"),
        (-5, -7, "crest"), (-4, -6, "crest"), (-3, -5, "crest"),
    ]
    for side in (-1, 1):
        rx_root = 13 if side == -1 else 114
        ry_root = 13
        pts: list[tuple[int, int, str]] = []
        for dx, dy, kind in dragon_side_offsets:
            px = rx_root + (dx if side == -1 else -dx)
            py = ry_root + dy
            pts.append((px, py, kind))
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.p_under(px + ox, py + oy, C("darkwood", 0))
        for px, py, kind in pts:
            if kind == "eye":
                cv.p(px, py, C("orange", 5))
            elif kind == "tongue":
                cv.p(px, py, C("red", 4))
            elif kind in ("gold", "horn", "crest"):
                cv.p(px, py, C("orange", 4 if side == -1 else 3))
            elif kind == "horn_tip":
                cv.p(px, py, C("orange", 5))
            elif kind in ("neck_l", "head_l", "snout", "snout_tip"):
                cv.p(px, py, C("cha", 6 if side == -1 else 5))
            else:
                cv.p(px, py, C("cha", 4 if side == -1 else 3))

    # Central Gable Apex Twin-Horned Dragon Finial (`x=56..71, y=1..14`) with full darkwood[0] contour
    cv.rect(61, 4, 66, 14, C("darkwood", 0))
    cv.rect(62, 5, 65, 13, C("cha", 5))
    cv.vline(63, 5, 12, C("orange", 5))
    for h_step in range(1, 6):
        lx_h, rx_h, hy_h = 62 - h_step, 65 + h_step, 7 - h_step
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.p_under(lx_h + ox, hy_h + oy, C("darkwood", 0))
            cv.p_under(rx_h + ox, hy_h + oy, C("darkwood", 0))
        cv.p(lx_h, hy_h, C("orange", 5 if h_step < 5 else 4))
        cv.p(rx_h, hy_h, C("orange", 4 if h_step < 5 else 3))
    cv.p(62, 6, C("red", 4))
    cv.p(65, 6, C("red", 4))

    # Sparkling icicles & Round Painted Wooden Shields along the main eaves (`y=56..63`)
    draw_icicle_fringe(cv, 5, 36, 57, seed=7, max_len=5)
    draw_icicle_fringe(cv, 91, 122, 57, seed=13, max_len=5)
    for idx_s, sx in enumerate((15, 26, 101, 112)):
        draw_viking_round_shield(cv, sx, 59, r=4, variant=idx_s)

    # ------------------------------------------------------------------
    # D. SIGN SLOT (`dx=2, dy=4, w=4, h=1` -> x=32..95, y=64..79)
    #    Golden Drinking-Horn & Crossed Bearded Axes Pictogram Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(33, 64, 94, 79, C("darkwood", 0))
    cv.rect(34, 65, 93, 78, C("cha", 5))
    cv.hline(34, 93, 65, C("orange", 4))
    cv.hline(34, 93, 78, C("cha", 2))
    # Pure snow dusting along top lip of plaque
    cv.hline(35, 92, 64, C("white", 5))
    cv.hline(38, 66, 64, C("white", 6))
    # Recessed midnight-slate heraldic field (x=36..91, y=66..77)
    cv.rect(36, 66, 91, 77, C("kuro", 0))
    cv.rect(37, 67, 90, 76, C("kuro", 1))
    # Forged steel corner shield rivets
    for rx_r, ry_r in ((35, 66), (92, 66), (35, 77), (92, 77)):
        cv.p(rx_r, ry_r, C("steel", 6))

    # LEFT PICTOGRAM (`x=39..60, y=67..76`): Curved Golden Mead Drinking-Horn + Frothy Foam!
    # Frothy white mead head overflowing wide horn rim at top-left (x=40..48, y=67..69)
    cv.hline(41, 47, 67, C("white", 6))
    cv.hline(40, 48, 68, C("white", 5))
    cv.p(42, 69, C("coolwhite", 4))
    cv.p(49, 68, C("white", 6))
    # Gilded horn mouth rim (y=69..70)
    cv.hline(40, 48, 69, C("orange", 5))
    cv.hline(41, 48, 70, C("orange", 4))
    # Curved golden horn body sweeping down-right to pointed tip at (59, 71)
    horn_rows = [
        (71, 41, 48, 5),
        (72, 42, 50, 5),
        (73, 43, 53, 4),
        (74, 45, 56, 4),
        (75, 47, 58, 3),
        (76, 50, 56, 3),
    ]
    for hy, hx0, hx1, htone in horn_rows:
        cv.hline(hx0, hx1, hy, C("orange", htone))
    # Horn upturned tip & decorative bronze bands
    cv.p(58, 74, C("orange", 5))
    cv.p(59, 73, C("orange", 5))
    cv.p(59, 72, C("white", 6))
    cv.vline(46, 71, 74, C("white", 6))
    cv.vline(51, 73, 75, C("cha", 7))

    # CENTER DIVIDER (`x=63..64, y=70..73`): Nordic Sun-Diamond Stud
    cv.rect(63, 71, 64, 72, C("orange", 5))
    cv.p(63, 70, C("orange", 4))
    cv.p(64, 73, C("orange", 4))

    # RIGHT PICTOGRAM (`x=67..88, y=67..76`): Crossed Steel Bearded Battle-Axes!
    # Diagonal ash-wood axe hafts crossing at (77..78, 72)
    cv.line(69, 76, 85, 67, C("cha", 6))
    cv.line(70, 76, 86, 68, C("cha", 4))
    cv.line(86, 76, 70, 67, C("cha", 6))
    cv.line(85, 76, 69, 68, C("cha", 4))
    # Left bearded crescent steel blade (around x=68..73, y=67..72)
    for by_ax, bx0_ax, bx1_ax in ((67, 69, 72), (68, 68, 72), (69, 67, 71), (70, 67, 71), (71, 68, 71), (72, 69, 70)):
        cv.hline(bx0_ax, bx1_ax, by_ax, C("steel", 5))
        cv.p(bx0_ax, by_ax, C("white", 6))
    # Right bearded crescent steel blade (around x=82..88, y=67..72)
    for by_ax, bx0_ax, bx1_ax in ((67, 83, 86), (68, 83, 87), (69, 84, 88), (70, 84, 88), (71, 84, 87), (72, 85, 86)):
        cv.hline(bx0_ax, bx1_ax, by_ax, C("steel", 5))
        cv.p(bx1_ax, by_ax, C("white", 6))
    # Golden cross-binding rivet at center of X
    cv.rect(77, 71, 78, 72, C("orange", 5))

    # ------------------------------------------------------------------
    # E. Warm Golden Hearthlight Windows, Grand Portal & Mead Barrels (y=68..106)
    # ------------------------------------------------------------------
    # Twin Arched Mullioned Hearthlight Windows on Left (x=14..28) & Right (x=99..113), y=69..89
    for wx0 in (14, 99):
        wx1 = wx0 + 14
        wmid = (wx0 + wx1) // 2
        # Carved stave window surround & arched head
        cv.rect(wx0, 71, wx1, 88, C("darkwood", 0))
        cv.hline(wx0 + 2, wx1 - 2, 69, C("darkwood", 0))
        cv.hline(wx0 + 1, wx1 - 1, 70, C("darkwood", 0))
        cv.hline(wx0 + 2, wx1 - 2, 70, C("cha", 5))
        cv.rect(wx0 + 1, 71, wx1 - 1, 87, C("cha", 4))
        # Glowing golden mead-hall hearthlight panes (x=wx0+2 .. wx1-2, y=72..86)
        for wy in range(72, 87):
            for wx in range(wx0 + 2, wx1 - 1):
                dist_c = math.hypot((wx - wmid) / 5.5, (wy - 80.0) / 8.0)
                if dist_c < 0.38:
                    cv.p(wx, wy, C("white", 6))
                elif dist_c < 0.68:
                    cv.p(wx, wy, C("orange", 5))
                elif dist_c < 0.95:
                    cv.p(wx, wy, C("orange", 4))
                else:
                    cv.p(wx, wy, C("red", 3))
        # Dark-wood diamond & cross mullions
        cv.vline(wmid, 71, 86, C("darkwood", 1))
        cv.hline(wx0 + 2, wx1 - 2, 78, C("darkwood", 1))
        cv.hline(wx0 + 2, wx1 - 2, 83, C("darkwood", 1))
        # Snow-topped wooden window sill (y=88..90)
        cv.rect(wx0 - 1, 88, wx1 + 1, 90, C("darkwood", 0))
        cv.hline(wx0, wx1, 88, C("white", 6 if wx0 < 60 else 5))
        cv.hline(wx0, wx1, 89, C("coolwhite", 3))

    # Grand South Jarl Double Portal Centered at `dx=3..4` (`x=48..79, y=80..103`)
    cv.rect(48, 80, 79, 102, C("darkwood", 0))
    # Carved runic interlace architrave frame
    cv.rect(49, 81, 78, 102, C("cha", 4))
    for kx in range(51, 77, 4):
        cv.p(kx, 81, C("orange", 5))
    for ky in range(83, 101, 4):
        cv.p(50, ky, C("orange", 4))
        cv.p(77, ky, C("orange", 4))
    # Crimson-stained oak double door leaves (x=52..75, y=83..102)
    for dy in range(83, 102):
        for dx in range(52, 76):
            if dx in (63, 64):
                cv.p(dx, dy, C("darkwood", 0))
            elif (dx - 52) % 3 == 0:
                cv.p(dx, dy, C("red", 1))
            else:
                cv.p(dx, dy, C("red", 3 if (dx < 64 and dy < 95) else 2))
    # Heavy forged frost-iron strap hinges & gilded ring knockers
    for hy in (86, 97):
        cv.hline(52, 61, hy, C("steel", 4))
        cv.hline(52, 61, hy + 1, C("steel", 1))
        cv.hline(66, 75, hy, C("steel", 4))
        cv.hline(66, 75, hy + 1, C("steel", 1))
    # Twin golden dragon-ring knockers
    for kcx in (60, 67):
        cv.rect(kcx - 1, 91, kcx + 1, 93, C("orange", 5))
        cv.p(kcx, 92, C("red", 2))

    # Flanking roaring Nordic iron wall braziers (`x=41` & `x=86`, y=83..90)
    draw_nordic_wall_brazier(cv, 41, 84, aurora=False)
    draw_nordic_wall_brazier(cv, 86, 84, aurora=False)

    # Oak mead casks & pure snowbanks resting against front plinth
    for bx0 in (16, 103):
        cv.rect(bx0, 93, bx0 + 8, 103, C("darkwood", 0))
        for by in range(94, 103):
            for bx in range(bx0 + 1, bx0 + 8):
                if by in (96, 100):
                    cv.p(bx, by, C("steel", 4 if bx < bx0 + 5 else 2))
                else:
                    cv.p(bx, by, C("cha", 5 if bx <= bx0 + 4 else 3))
        cv.hline(bx0 + 1, bx0 + 7, 93, C("white", 6))

    draw_pure_snow_cushion(cv, 6, 26, 106, height=4, seed=21)
    draw_pure_snow_cushion(cv, 98, 121, 106, height=4, seed=29)

    return cv


# ==============================================================================
# 2. NORTHERN STAVE & GLACIAL-GRANITE CATHEDRAL (7x8 tiles = 112x128px)
#    signSlot: {"dx": 2, "dy": 5, "w": 3, "h": 1} -> x=32..79, y=80..95
# ==============================================================================
def build_frost_rune_cathedral() -> Canvas:
    cv = Canvas(112, 128)

    # ------------------------------------------------------------------
    # A. Cold Contact Shadow & Stepped Glacial-Granite Foundation (y=112..126)
    # ------------------------------------------------------------------
    draw_fjord_shadow(cv, 4, 118, 107, 126)

    for y in range(111, 122):
        inset = 2 if y >= 120 else 0
        x0, x1 = 6 + inset, 105 - inset
        course = (y - 111) // 4
        ry = (y - 111) % 4
        stagger = 5 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 121:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 10
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 1))
            else:
                tone = 4 + (1 if (ry == 1 and x < 72) else 0) - (1 if x > 82 else 0)
                cv.p(x, y, C("concrete", max(2, min(6, tone))))

    # Broad 3-step sanctuary entrance stair (`x=35..76, y=117..125`)
    for si, sy in enumerate((117, 120, 123)):
        sx0 = 38 - si * 2
        sx1 = 73 + si * 2
        cv.rect(sx0, sy, sx1, sy + 2, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("concrete", 6 - (si // 2)))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", 3))
        for jx in range(sx0 + 7, sx1 - 4, 8):
            cv.vline(jx, sy, sy + 1, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Glacial-Granite Nave Walls, Buttresses & Aurora-Cyan Lancets (y=76..112)
    # ------------------------------------------------------------------
    for y in range(76, 112):
        for x in range(8, 104):
            if x in (8, 103):
                cv.p(x, y, C("stone", 0))
                continue
            if y <= 78:
                cv.p(x, y, C("stone", 1))
                continue
            course = (y - 79) // 5
            ry = (y - 79) % 5
            stagger = 6 if course % 2 == 1 else 0
            bx = (x + stagger) % 12
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 2 if x < 78 else 1))
            else:
                base_t = 4 if x < 74 else 3
                if ry == 1 and bx <= 8 and x < 68:
                    base_t = 5
                cv.p(x, y, C("stone", base_t))

    # Side stepped glacial-granite buttresses & dark stave pilasters (`x=6..12`, `x=99..105`, `x=30..33`, `x=78..81`)
    for bx0, bx1 in ((6, 11), (99, 104)):
        for y in range(77, 114):
            widen = 1 if y >= 96 else 0
            xa = bx0 - (widen if bx0 < 50 else 0)
            xb = bx1 + (widen if bx0 > 50 else 0)
            for x in range(xa, xb + 1):
                if x in (xa, xb) or y == 113:
                    cv.p(x, y, C("stone", 0))
                elif y in (78, 95):
                    cv.p(x, y, C("white", 6 if bx0 < 50 else 5))
                else:
                    cv.p(x, y, C("concrete", 5 if x <= (xa + xb) // 2 and bx0 < 50 else 3))

    for px0 in (29, 80):
        for y in range(76, 112):
            cv.vline(px0, y, y, C("darkwood", 0))
            cv.vline(px0 + 1, y, y, C("darkwood", 3))
            cv.vline(px0 + 2, y, y, C("darkwood", 1))

    # Tall Pointed Aurora-Cyan Stained-Glass Lancets (Left `x=14..26`, Right `x=85..97`, y=81..108)
    for lx0 in (14, 85):
        lx1 = lx0 + 12
        lmid = (lx0 + lx1) // 2
        for y in range(81, 108):
            # Pointed Gothic/Nordic arch profile above y=88
            if y < 88:
                arch_hw = max(1, 6 - (88 - y))
            else:
                arch_hw = 6
            xa, xb = lmid - arch_hw, lmid + arch_hw
            for x in range(xa, xb + 1):
                dist_edge = min(x - xa, xb - x)
                if dist_edge == 0 or y == 81:
                    cv.p(x, y, C("stone", 0))
                elif dist_edge == 1:
                    # Pale granite tracery voussoirs
                    cv.p(x, y, C("concrete", 5 if x <= lmid else 3))
                elif x == lmid or y in (92, 99):
                    # Silver-lead stained-glass mullions
                    cv.p(x, y, C("steel", 2))
                else:
                    # Luminous Aurora Borealis cyan-emerald-sapphire ribbon gradient!
                    aurora_wave = math.sin((y - 82) * 0.34 + (x - lx0) * 0.45)
                    if (x - lmid in (-2, 2)) and y in (87, 95):
                        cv.p(x, y, C("white", 6))
                    elif aurora_wave > 0.42:
                        cv.p(x, y, C("foliage", 6 if y < 96 else 5))
                    elif aurora_wave > -0.15:
                        cv.p(x, y, C("glass", 6 if y < 92 else 5))
                    elif aurora_wave > -0.60:
                        cv.p(x, y, C("teal", 4))
                    else:
                        cv.p(x, y, C("blue", 4))
        # Snow-laden granite lancet sill (y=108..110)
        cv.rect(lx0 - 1, 108, lx1 + 1, 110, C("stone", 0))
        cv.hline(lx0, lx1, 108, C("white", 6 if lx0 < 50 else 5))
        cv.hline(lx0, lx1, 109, C("coolwhite", 3))

    # ------------------------------------------------------------------
    # C. Multi-Tiered Snow-Dusted Dark Stave Spire & Nave Roofs (y=1..77)
    # ------------------------------------------------------------------
    # TIER 1: Broad Main Nave 3/4 Stave-and-Slate Roof (`x=4..107, y=52..76`)
    for y in range(52, 77):
        t = (y - 52) / 24.0
        spread = int(round(t * 5.0))
        rx0, rx1 = 9 - spread, 102 + spread
        course = (y - 52) // 4
        sy = (y - 52) % 4
        stagger = 3 if course % 2 == 1 else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (52, 76):
                cv.p(x, y, C("kuro", 0))
                continue
            sx = (x + stagger) % 6
            # Dark stave slate shingle base
            if sy == 3:
                cv.p(x, y, C("rooftile", 0))
            else:
                cv.p(x, y, C("rooftile", 3 if (sx in (2, 3) and x < 72) else 1))
            # Sculpted pure snowdrifts with exposed dark stave shingle bands
            snow_band = math.sin(x * 0.16 + y * 0.14)
            if y <= 55 or y >= 71 or snow_band > -0.05:
                if y <= 54 or (y >= 71 and y <= 73 and x < 76):
                    cv.p(x, y, C("white", 6))
                elif y >= 74:
                    cv.p(x, y, C("coolwhite", 3))
                else:
                    cv.p(x, y, C("white", 5 if x < 68 else 4))

    draw_icicle_fringe(cv, 6, 33, 76, seed=31, max_len=5)
    draw_icicle_fringe(cv, 78, 105, 76, seed=37, max_len=5)

    # Central Nave Gable-Front Projection over Sanctuary Portal (`x=34..77, y=46..76`)
    for y in range(46, 77):
        half_w = 4 + int(round((y - 46) * 17.0 / 30.0))
        gx0, gx1 = 55 - half_w, 56 + half_w
        for x in range(gx0, gx1 + 1):
            d_edge = min(x - gx0, gx1 - x)
            if d_edge == 0:
                cv.p(x, y, C("kuro", 0))
            elif d_edge == 1:
                cv.p(x, y, C("white", 6 if x < 56 else 5))
            elif d_edge == 2:
                cv.p(x, y, C("steel", 4 if x < 56 else 2))
            else:
                cv.p(x, y, C("stone", 3 if x < 56 else 2))
    # Radiant Aurora Rose Window inside the Tier-1 Gable (`cx=55.5, cy=65, r=6.5`)
    cv.disc(55.5, 65.0, 6.8, C("stone", 0))
    cv.disc(55.5, 65.0, 5.6, C("concrete", 5))
    cv.disc(55.5, 65.0, 4.4, C("blue", 3))
    for ry_r in range(61, 70):
        for rx_r in range(51, 61):
            if (rx_r - 55.5) ** 2 + (ry_r - 65.0) ** 2 <= 18.5:
                if rx_r in (55, 56) or ry_r == 65:
                    cv.p(rx_r, ry_r, C("steel", 3))
                elif abs(rx_r - 55.5) + abs(ry_r - 65.0) <= 3.0:
                    cv.p(rx_r, ry_r, C("white", 6))
                else:
                    cv.p(rx_r, ry_r, C("foliage", 6) if (rx_r + ry_r) % 2 == 0 else C("glass", 6))

    # TIER 2: Upper Clerestory Dark Stave Wall (`y=43..53`) & Snow-Dusted Roof (`y=27..44`, `x=22..89`)
    cv.rect(26, 43, 85, 52, C("darkwood", 0))
    for y in range(44, 52):
        for x in range(27, 85):
            cv.p(x, y, C("darkwood", 3 if (x % 4 in (1, 2) and x < 68) else 1))
    # Triple miniature aurora clerestory lancets (`x=36..41`, `53..58`, `70..75`)
    for cx0 in (35, 70):
        cv.rect(cx0, 45, cx0 + 5, 50, C("kuro", 0))
        cv.rect(cx0 + 1, 46, cx0 + 4, 49, C("glass", 6))
        cv.p(cx0 + 2, 47, C("foliage", 6))

    for y in range(27, 45):
        t = (y - 27) / 17.0
        spread = int(round(t * 6.0))
        rx0, rx1 = 27 - spread, 84 + spread
        course = (y - 27) // 3
        sy = (y - 27) % 3
        stagger = 2 if course % 2 == 1 else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (27, 44):
                cv.p(x, y, C("kuro", 0))
                continue
            sx = (x + stagger) % 5
            # Natural wind-swept stave shingle band peeking on right/left mid-slope
            shingle_peek = (33 <= y <= 38) and ((30 <= x <= 42) or (70 <= x <= 82))
            if shingle_peek:
                cv.p(x, y, C("rooftile", 0 if sy == 2 else (3 if sx in (1, 2) else 1)))
            elif y <= 30 or (y >= 41 and y <= 42 and x < 64):
                cv.p(x, y, C("white", 6))
            elif y == 43:
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("white", 5 if x < 62 else 4))

    # Carved stave dragon-scroll wing finials anchored directly to Tier-2 ridge corners (`x=27` & `x=84`, y=24..29)
    for side_x, dir_s in ((27, -1), (84, 1)):
        for s_i in range(7):
            px = side_x + dir_s * s_i
            py = 28 - (s_i // 2)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.p_under(px + ox, py + oy, C("darkwood", 0))
            cv.p(px, py, C("cha", 5) if s_i < 4 else C("orange", 4))

    # TIER 3: Soaring Stave Belfry Turret & Pyramidal Spire + Silver Sun-Cross (`x=41..70, y=1..28`)
    # Belfry timber housing (`x=44..67, y=18..28`)
    cv.rect(44, 18, 67, 28, C("darkwood", 0))
    for y in range(19, 28):
        for x in range(45, 67):
            cv.p(x, y, C("darkwood", 3 if x < 58 else 2))
    # Open arched belfry window revealing gleaming golden sanctuary bell (`x=50..61, y=20..27`)
    cv.rect(50, 20, 61, 27, C("kuro", 0))
    cv.hline(53, 58, 21, C("orange", 4))
    cv.rect(52, 22, 59, 25, C("orange", 5))
    cv.hline(51, 60, 25, C("orange", 4))
    cv.p(54, 23, C("white", 6))
    cv.p(55, 26, C("orange", 3))

    # Steep pyramidal stave spire (`y=9..19`) with north-south ridge spine
    for y in range(9, 20):
        half_w = 1 + int(round((y - 9) * 13.0 / 10.0))
        sx0, sx1 = 55 - half_w, 56 + half_w
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y == 19:
                cv.p(x, y, C("kuro", 0))
            elif x in (55, 56):
                cv.p(x, y, C("steel", 5))
            elif y >= 16 or (x + y) % 3 != 0:
                cv.p(x, y, C("white", 6 if x < 56 else 4))
            else:
                cv.p(x, y, C("rooftile", 2))

    # Crowning Silver-Frost Ringed Cross Finial (`x=51..60, y=1..9`) with crisp steel[0] contour
    cross_pts = (
        [(55, cy_p) for cy_p in range(1, 9)]
        + [(56, cy_p) for cy_p in range(1, 9)]
        + [(cx_p, 4) for cx_p in range(52, 60)]
    )
    for cx_p, cy_p in cross_pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.p_under(cx_p + ox, cy_p + oy, C("steel", 0))
    for cx_p, cy_p in cross_pts:
        cv.p(cx_p, cy_p, C("white", 6) if cx_p <= 55 else C("glass", 6))
    for rx_c, ry_c in ((53, 2), (58, 2), (53, 6), (58, 6)):
        cv.p(rx_c, ry_c, C("foliage", 5))

    # ------------------------------------------------------------------
    # D. SIGN SLOT (`dx=2, dy=5, w=3, h=1` -> x=32..79, y=80..95)
    #    Snowflake-Star & Nordic Sun-Cross Pictogram Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(33, 80, 78, 95, C("stone", 0))
    cv.rect(34, 81, 77, 94, C("concrete", 5))
    cv.hline(34, 77, 81, C("white", 6))
    cv.hline(34, 77, 94, C("stone", 2))
    # Deep midnight-sapphire sanctuary field (`x=36..75, y=82..93`)
    cv.rect(36, 82, 75, 93, C("navy", 0))
    cv.rect(37, 83, 74, 92, C("glass", 1))
    for rx_r, ry_r in ((35, 82), (76, 82), (35, 93), (76, 93)):
        cv.p(rx_r, ry_r, C("steel", 6))

    # LEFT PICTOGRAM (`cx=45, cy=87` -> x=39..51, y=82..93): Crystalline 8-Ray Snowflake-Star!
    scx, scy = 45, 87
    cv.vline(scx, 82, 92, C("white", 6))
    cv.hline(40, 50, scy, C("white", 6))
    cv.line(41, 83, 49, 91, C("glass", 6))
    cv.line(41, 91, 49, 83, C("glass", 6))
    # Branched crystalline frost chevrons on cardinal tips
    for ox, oy in ((-1, -4), (1, -4), (-1, 4), (1, 4), (-4, -1), (-4, 1), (4, -1), (4, 1)):
        cv.p(scx + ox, scy + oy, C("foliage", 6))
    cv.rect(scx - 1, scy - 1, scx + 1, scy + 1, C("white", 6))

    # CENTER DIVIDER (`x=55..56, y=86..89`): Aurora Diamond Gem
    cv.rect(55, 87, 56, 88, C("foliage", 6))
    cv.p(55, 86, C("glass", 5))
    cv.p(56, 89, C("glass", 5))

    # RIGHT PICTOGRAM (`cx=66, cy=87` -> x=60..72, y=82..93): Golden Nordic Ringed Sun-Cross!
    ccx, ccy = 66, 87
    for y in range(ccy - 5, ccy + 6):
        for x in range(ccx - 5, ccx + 6):
            d = math.hypot(x - ccx, y - ccy)
            if 3.3 <= d <= 4.5:
                cv.p(x, y, C("orange", 5 if (x + y < ccx + ccy) else 4))
    # Equal-armed solar cross extending 1px past ring
    cv.vline(ccx, ccy - 5, ccy + 5, C("orange", 5))
    cv.hline(ccx - 5, ccx + 5, ccy, C("orange", 5))
    cv.p(ccx, ccy, C("white", 6))
    cv.p(ccx - 1, ccy, C("orange", 5))
    cv.p(ccx, ccy - 1, C("orange", 5))

    # ------------------------------------------------------------------
    # E. Arched Iron-Studded Double Doors & Sanctuary Lanterns (y=96..118)
    # ------------------------------------------------------------------
    # Grand pointed granite voussoir arch (`x=41..70, y=96..117`, centered at x=55..56)
    for y in range(96, 118):
        arch_hw = 14 if y >= 103 else max(6, 14 - (103 - y))
        xa, xb = 55 - arch_hw, 56 + arch_hw
        for x in range(xa, xb + 1):
            d_edge = min(x - xa, xb - x)
            if d_edge == 0:
                cv.p(x, y, C("stone", 0))
            elif d_edge <= 2 or y <= 98:
                # Alternating light/mid granite arch voussoirs
                voussoir = ((x + y) // 3) % 2
                cv.p(x, y, C("concrete", 6 if (voussoir == 0 and x < 56) else 4))
            elif d_edge == 3:
                cv.p(x, y, C("darkwood", 0))
            else:
                # Iron-studded dark-spruce sanctuary double doors
                if x in (55, 56):
                    cv.p(x, y, C("darkwood", 0))
                elif (x - 45) % 4 == 0 and (y - 100) % 4 == 0:
                    cv.p(x, y, C("steel", 6))
                elif (x - 45) % 3 == 0:
                    cv.p(x, y, C("darkwood", 1))
                else:
                    cv.p(x, y, C("darkwood", 3 if x < 56 else 2))

    # Scrolled silver-steel sanctuary strap hinges & ring pulls
    for hy in (103, 112):
        cv.hline(45, 53, hy, C("steel", 5))
        cv.hline(58, 66, hy, C("steel", 4))
    cv.rect(52, 107, 53, 109, C("orange", 5))
    cv.rect(58, 107, 59, 109, C("orange", 5))

    # Flanking Aurora-Flame Sanctuary Sconces (`x=35` & `x=76`, y=99..106)
    draw_nordic_wall_brazier(cv, 35, 100, aurora=True)
    draw_nordic_wall_brazier(cv, 76, 100, aurora=True)

    # Pure snow cushions & frost-crystal bollards flanking the steps
    draw_pure_snow_cushion(cv, 6, 33, 121, height=4, seed=61)
    draw_pure_snow_cushion(cv, 78, 105, 121, height=4, seed=67)

    return cv


# ==============================================================================
# 3. MOUNTAIN FROST-IRON DWARVEN SNOW FORGE (6x6 tiles = 96x96px)
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_dwarven_snow_forge() -> Canvas:
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Cold Contact Shadow & Cyclopean Mountain-Granite Plinth (y=82..94)
    # ------------------------------------------------------------------
    draw_fjord_shadow(cv, 3, 87, 92, 94)

    for y in range(81, 91):
        inset = 2 if y >= 89 else 0
        x0, x1 = 5 + inset, 90 - inset
        course = (y - 81) // 4
        ry = (y - 81) % 4
        stagger = 6 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 90:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 11
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 1))
            else:
                # Warm forge glow faintly warming flagstones on right (x=58..84)
                if 58 <= x <= 84 and y <= 87 and ry == 1:
                    cv.p(x, y, C("stone", 4))
                else:
                    cv.p(x, y, C("flagstone", 4 if x < 54 else 3))

    # Central dwarven iron-trimmed entrance step (`x=31..56, y=86..92`)
    cv.rect(31, 86, 56, 92, C("stone", 0))
    cv.hline(32, 55, 87, C("stone", 5))
    cv.hline(32, 55, 88, C("stone", 3))
    cv.hline(32, 55, 90, C("stone", 4))
    cv.hline(32, 55, 91, C("stone", 2))

    # ------------------------------------------------------------------
    # B. Heavy Fjord-Granite Walls & Iron Clamp Buttresses (y=46..82)
    # ------------------------------------------------------------------
    for y in range(46, 82):
        for x in range(6, 90):
            if x in (6, 89):
                cv.p(x, y, C("stone", 0))
                continue
            if y <= 48:
                cv.p(x, y, C("stone", 1))
                continue
            course = (y - 49) // 5
            ry = (y - 49) % 5
            stagger = 5 if course % 2 == 1 else 0
            bx = (x + stagger) % 10
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 1))
            else:
                tone = 4 if (ry == 1 and x < 56) else (3 if x < 68 else 2)
                cv.p(x, y, C("stone", tone))

    # Heavy riveted frost-iron corner piers (`x=6..10` and `x=85..89`)
    for px0 in (6, 85):
        for y in range(46, 82):
            cv.vline(px0, y, y, C("steel", 0))
            cv.vline(px0 + 4, y, y, C("steel", 0))
            for ix in range(px0 + 1, px0 + 4):
                cv.p(ix, y, C("steel", 4 if ix == px0 + 1 else 2))
            if (y - 50) % 6 == 0:
                cv.p(px0 + 2, y, C("steel", 6))

    # ------------------------------------------------------------------
    # C. 3/4 Slate Roof with Snow-Melted Warm Zone & Roaring Chimney (y=1..47)
    # ------------------------------------------------------------------
    # Heat center around the roaring stone furnace chimney at (cx=74, cy=22)
    for y in range(12, 47):
        t = (y - 12) / 34.0
        spread = int(round(t * 5.0))
        rx0, rx1 = 9 - spread, 86 + spread
        course = (y - 12) // 4
        sy = (y - 12) % 4
        stagger = 3 if course % 2 == 1 else 0

        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (12, 46):
                cv.p(x, y, C("kuro", 0))
                continue
            sx = (x + stagger) % 6
            # Heavy mountain-slate shingle courses (snow-melted zone around chimney!)
            if sy == 3 or (sy == 2 and sx in (0, 5)):
                slate_c = C("rooftile", 0)
            elif sy == 0:
                slate_c = C("rooftile", 4 if x < 62 else 3)
            else:
                slate_c = C("ibushi", 3 if sx in (2, 3) else 2)
            cv.p(x, y, slate_c)

            # Radial heat-melt zone around chimney `(74, 24)`: bare slate inside r < 23,
            # scalloped wet snow-melt rim at 23..26, thick pure snowdrifts on cold left!
            melt_d = math.hypot((x - 74.0) * 0.95, (y - 24.0) * 1.15)
            wobble = (_hnoise(x // 3, y // 3, 73) % 4) - 1.5
            eff_d = melt_d + wobble
            if eff_d < 21.5:
                # Bare warm slate with subtle wet glistening highlights
                if sy == 1 and sx == 2 and (x + y) % 5 == 0:
                    cv.p(x, y, C("rooftile", 5))
            elif eff_d < 24.2:
                # Scalloped receding icy snow-melt border (cool blue-white, ZERO yellow!)
                cv.p(x, y, C("coolwhite", 3 if eff_d < 22.8 else 5))
            else:
                # Thick pure Arctic snow blanket on the cold left & center roof!
                if y <= 15 or (y >= 41 and y <= 43 and x < 54):
                    cv.p(x, y, C("white", 6))
                elif y >= 44:
                    cv.p(x, y, C("coolwhite", 3))
                else:
                    pillow = _hnoise(x // 4, y // 4, 79) % 2
                    cv.p(x, y, C("white", 5 + pillow if x < 48 else 4 + pillow))

    # Iron-strapped roof ridge beam (`x=8..62, y=10..13`) + Left-Center Dwarven Gable (`x=20..52, y=14..46`)
    cv.rect(8, 10, 62, 13, C("steel", 0))
    cv.hline(9, 61, 11, C("white", 6))
    cv.hline(9, 61, 12, C("steel", 3))

    # North-receding dwarven dormer gable on left-center (`x=22..50, y=16..45`)
    for y in range(16, 46):
        half_w = 2 + int(round((y - 16) * 12.0 / 29.0))
        gx0, gx1 = 36 - half_w, 37 + half_w
        for x in range(gx0, gx1 + 1):
            d_edge = min(x - gx0, gx1 - x)
            if d_edge == 0:
                cv.p(x, y, C("steel", 0))
            elif d_edge == 1:
                cv.p(x, y, C("white", 6 if y < 40 else 5))
            elif d_edge == 2:
                cv.p(x, y, C("steel", 4))
            elif y >= 27:
                # Round iron louver vent inside gable
                if (x - 36.5) ** 2 + (y - 36.0) ** 2 <= 14.0:
                    cv.p(x, y, C("orange", 4) if y % 2 == 0 else C("steel", 1))
                else:
                    cv.p(x, y, C("stone", 3 if x < 37 else 2))
            else:
                cv.p(x, y, C("steel", 5) if x in (36, 37) else C("white", 5))

    # Icicles ONLY on the cold snowy left eave (`x=6..52`), melted dry on right!
    draw_icicle_fringe(cv, 6, 50, 46, seed=83, max_len=5)

    # Massive Roaring Dwarven Granite & Iron Chimney Tower (`x=61..86, y=3..37`)
    for y in range(6, 38):
        widen = 1 if y >= 24 else 0
        cx0, cx1 = 62 - widen, 85 + widen
        course = (y - 6) // 4
        ry = (y - 6) % 4
        stagger = 4 if course % 2 == 1 else 0
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1) or y in (6, 37):
                cv.p(x, y, C("stone", 0))
            elif y in (9, 22, 34):
                # Forged steel chimney reinforcement bands
                cv.p(x, y, C("steel", 5 if x < 74 else 3))
            elif ry == 0 or (x + stagger) % 8 == 0:
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("stone", 4 if x < 73 else 2))

    # Chimney crown ember grate & roaring upward furnace glow + sparks (`y=1..18`)
    cv.rect(60, 5, 87, 8, C("steel", 0))
    cv.hline(61, 86, 6, C("steel", 5))
    cv.hline(63, 84, 5, C("orange", 4))
    cv.hline(66, 81, 4, C("orange", 5))
    cv.hline(69, 78, 3, C("white", 6))
    for spx, spy, spc in ((67, 2, 4), (72, 1, 5), (76, 2, 5), (80, 1, 3), (70, 0, 4)):
        cv.p(spx, spy, C("orange", spc))
    # Glowing arched furnace flue vent on chimney front (`x=68..79, y=12..20`)
    cv.rect(68, 12, 79, 20, C("kuro", 0))
    for fy in range(13, 20):
        for fx in range(69, 79):
            if (fx - 73) in (-2, 0, 2):
                cv.p(fx, fy, C("steel", 1))
            elif fy >= 16 and 71 <= fx <= 76:
                cv.p(fx, fy, C("white", 6) if fy == 18 else C("orange", 5))
            else:
                cv.p(fx, fy, C("red", 4 if fy >= 15 else 3))

    # ------------------------------------------------------------------
    # D. SIGN SLOT (`dx=1, dy=3, w=4, h=1` -> x=16..79, y=48..63)
    #    Dwarven Horned Anvil & Warhammer Shield Pictogram Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(17, 48, 78, 63, C("steel", 0))
    cv.rect(18, 49, 77, 62, C("steel", 4))
    cv.hline(18, 77, 49, C("steel", 6))
    cv.hline(18, 77, 62, C("steel", 2))
    # Recessed dark forged-iron shield field (`x=20..75, y=50..61`)
    cv.rect(20, 50, 75, 61, C("kuro", 0))
    cv.rect(21, 51, 74, 60, C("kuro", 1))
    # Bronze dwarven corner bolts
    for rx_r, ry_r in ((19, 50), (76, 50), (19, 61), (76, 61)):
        cv.p(rx_r, ry_r, C("orange", 5))

    # LEFT PICTOGRAM (`x=23..48, y=51..60`): Gleaming Frost-Steel Horned Anvil + Sparks!
    # Flying orange forge sparks above anvil face
    for spx, spy in ((29, 51), (34, 51), (32, 52), (38, 51)):
        cv.p(spx, spy, C("orange", 5))
    # Pointed left horn (x=23..28, y=54..55) + flat hardened steel top face (x=28..45, y=53..55)
    cv.hline(28, 45, 53, C("white", 6))
    cv.hline(25, 46, 54, C("steel", 5))
    cv.hline(23, 27, 55, C("steel", 4))
    cv.hline(28, 44, 55, C("steel", 4))
    # Curved anvil waist (x=31..41, y=56..57) & broad splayed iron base (x=28..44, y=58..60)
    cv.hline(31, 41, 56, C("steel", 3))
    cv.hline(32, 40, 57, C("steel", 2))
    cv.hline(29, 43, 58, C("steel", 4))
    cv.hline(28, 44, 59, C("steel", 3))
    cv.hline(28, 44, 60, C("cha", 5))

    # CENTER DIVIDER (`x=50..51, y=54..57`): Glowing Forge-Rune Diamond
    cv.rect(50, 55, 51, 56, C("orange", 5))

    # RIGHT PICTOGRAM (`x=54..72, y=51..60`): T-Shaped Dwarven Double-Headed Warhammer!
    # Diagonal stout ash handle from bottom-left (55, 60) through hammer eye (65, 54)
    cv.line(55, 60, 66, 53, C("cha", 6))
    cv.line(56, 60, 67, 54, C("cha", 4))
    # Heavy beveled double-faced warhammer head PERPENDICULAR to diagonal shaft around (65, 54)
    for hy_h in range(50, 60):
        for hx_h in range(60, 72):
            # u = along shaft (+x, -y), v = perpendicular across hammer faces (+x, +y)
            u = (hx_h - 65.5) * 0.707 - (hy_h - 54.5) * 0.707
            v = (hx_h - 65.5) * 0.707 + (hy_h - 54.5) * 0.707
            if abs(u) <= 2.15 and abs(v) <= 4.35:
                if abs(u) <= 0.8 and abs(v) <= 1.2:
                    cv.p(hx_h, hy_h, C("orange", 5))
                elif u > 1.0 or v < -2.4:
                    cv.p(hx_h, hy_h, C("white", 6))
                else:
                    cv.p(hx_h, hy_h, C("steel", 5 if v <= 1.0 else 3))

    # ------------------------------------------------------------------
    # E. Dwarven Iron Portal, Open Roaring Forge Alcove, Quench Barrel & Ingots (y=64..91)
    # ------------------------------------------------------------------
    # Centered Dwarven Iron-Bound Entrance (`x=34..53, y=64..86`, spanning dx=2..3)
    cv.rect(34, 64, 53, 86, C("stone", 0))
    cv.rect(35, 65, 52, 67, C("stone", 5))
    cv.rect(36, 67, 51, 86, C("steel", 0))
    for dy in range(68, 86):
        for dx in range(37, 51):
            if dx in (43, 44):
                cv.p(dx, dy, C("steel", 0))
            elif (dx + dy) % 6 == 0 and dy in (71, 79):
                cv.p(dx, dy, C("steel", 6))
            else:
                cv.p(dx, dy, C("wood", 3 if dx < 44 else 2))
    # Geometric dwarven bronze diamond lockplate
    cv.rect(42, 74, 45, 77, C("orange", 5))
    cv.rect(43, 75, 44, 76, C("orange", 3))

    # Right Open Smithy Forge Hearth Alcove (`x=57..83, y=65..84`)
    cv.rect(57, 65, 83, 84, C("stone", 0))
    # Iron forge hood (`y=66..70`)
    cv.rect(58, 66, 82, 70, C("steel", 2))
    cv.hline(58, 82, 66, C("steel", 5))
    cv.hline(58, 82, 70, C("steel", 0))
    # Dark soot stone interior + hanging steel tongs (`x=60..64`) + roaring coal hearth (`x=66..81`)
    cv.rect(58, 71, 82, 83, C("kuro", 0))
    cv.vline(61, 72, 79, C("steel", 5))
    cv.vline(63, 72, 79, C("steel", 4))
    cv.p(62, 75, C("orange", 4))
    # Brick-and-granite coal bed (`x=66..81, y=79..83`) with roaring white-hot forge fire (`y=72..79`)
    cv.rect(66, 79, 81, 83, C("stone", 2))
    cv.hline(67, 80, 79, C("red", 4))
    for fy in range(72, 79):
        for fx in range(68, 80):
            dist_f = math.hypot((fx - 73.5) / 5.5, (fy - 77.5) / 5.5)
            if dist_f < 0.42:
                cv.p(fx, fy, C("white", 6))
            elif dist_f < 0.72:
                cv.p(fx, fy, C("orange", 5))
            elif dist_f < 1.0:
                cv.p(fx, fy, C("red", 4))

    # Outdoor Left Stack of Frost-Iron & Bronze Ingots (`x=7..19, y=74..88`)
    cv.rect(7, 85, 19, 88, C("darkwood", 0))
    cv.hline(8, 18, 86, C("cha", 5))
    ingot_boxes = [
        # Bottom row (3 ingots), middle row (2 ingots), top frost-iron ingot (1 ingot)
        (8, 82, 11, 84, "steel"), (12, 82, 15, 84, "steel"), (16, 82, 19, 84, "steel"),
        (9, 79, 13, 81, "orange"), (14, 79, 18, 81, "steel"),
        (11, 76, 16, 78, "glass"),
    ]
    for ix0, iy0, ix1, iy1, iramp in ingot_boxes:
        cv.rect(ix0, iy0, ix1, iy1, C(iramp, 1))
        cv.hline(ix0 + 1, ix1 - 1, iy0, C("white", 6) if iramp != "orange" else C("orange", 5))
        cv.hline(ix0 + 1, ix1 - 1, iy0 + 1, C(iramp, 5 if iramp != "orange" else 4))

    # Outdoor Iron-Hooped Oak Quench Barrel (`x=21..31, y=73..88`) with icy water & hot blade!
    cv.rect(21, 74, 31, 88, C("darkwood", 0))
    for by in range(76, 88):
        for bx in range(22, 31):
            if by in (78, 84):
                cv.p(bx, by, C("steel", 5 if bx < 27 else 2))
            else:
                cv.p(bx, by, C("cha", 5 if bx <= 26 else 3))
    # Cold blue quench water surface at top (`y=74..76`) + hot glowing sword tang sticking up!
    cv.hline(22, 30, 75, C("glass", 6))
    cv.hline(22, 30, 76, C("glass", 4))
    cv.line(26, 75, 29, 70, C("orange", 5))
    cv.hline(27, 30, 71, C("steel", 5))

    draw_pure_snow_cushion(cv, 4, 21, 90, height=3, seed=91)

    return cv


# ==============================================================================
# 4. ARCTIC SNOW-STALKER & TRAPPER HUNTER GUILD LODGE (7x6 tiles = 112x96px)
#    signSlot: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_arctic_hunter_guild() -> Canvas:
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Cold Contact Shadow, River-Boulder Plinth & Timber Porch (y=80..94)
    # ------------------------------------------------------------------
    draw_fjord_shadow(cv, 4, 87, 107, 94)

    # River-boulder plinth (`y=82..90`)
    for y in range(82, 91):
        inset = 2 if y >= 89 else 0
        x0, x1 = 6 + inset, 105 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 90:
                cv.p(x, y, C("stone", 0))
            elif (x + (y // 3) * 5) % 9 == 0 or y == 85:
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("stone", 4 if x < 72 else 3))

    # Timber trapper porch deck (`x=8..103, y=80..84`) & central snow-dusted steps (`x=42..69, y=85..92`)
    cv.rect(8, 80, 103, 84, C("darkwood", 0))
    for x in range(9, 103):
        plank_sep = (x % 5 == 0)
        cv.p(x, 81, C("darkwood", 2) if plank_sep else C("cha", 6 if x < 74 else 4))
        cv.p(x, 82, C("darkwood", 1) if plank_sep else C("cha", 4 if x < 74 else 3))
        cv.p(x, 83, C("wood", 2))

    for si, sy in enumerate((85, 88, 91)):
        sx0 = 44 - si * 2
        sx1 = 67 + si * 2
        cv.rect(sx0, sy, sx1, sy + 2, C("darkwood", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("cha", 6 - si))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("wood", 3))

    # ------------------------------------------------------------------
    # B. Saddle-Notched Pine & Spruce Log Cabin Walls (y=45..80)
    # ------------------------------------------------------------------
    for y in range(45, 81):
        log_row = (y - 45) % 5
        log_idx = (y - 45) // 5
        for x in range(9, 103):
            if x in (9, 102):
                cv.p(x, y, C("darkwood", 0))
                continue
            if y <= 47:
                cv.p(x, y, C("darkwood", 1))
                continue
            grain = _hnoise(x // 6, log_idx, 107) % 2
            if log_row == 0:
                cv.p(x, y, C("darkwood", 1))
            elif log_row == 1:
                # Chinking moss/frost mortar line + sunlit upper log round
                cv.p(x, y, C("cha", 6 + grain if x < 76 else 5))
            elif log_row == 2:
                cv.p(x, y, C("cha", 5 if x < 80 else 4))
            elif log_row == 3:
                cv.p(x, y, C("cha", 3 if x < 80 else 2))
            else:
                cv.p(x, y, C("kinari", 3) if (x % 7 != 0) else C("kinari", 2))

    # Classic alternating round saddle-notched log ends at left (`x=5..11`) and right (`x=100..106`)
    for ly in range(48, 79, 5):
        for lx0, lx1 in ((5, 10), (101, 106)):
            cv.rect(lx0, ly, lx1, ly + 4, C("darkwood", 0))
            cv.rect(lx0 + 1, ly + 1, lx1 - 1, ly + 3, C("cha", 5))
            cv.p((lx0 + lx1) // 2, ly + 2, C("cha", 7))

    # Sturdy porch support log posts (`x=31..33` and `x=78..80`, y=46..80)
    for px0 in (30, 79):
        for y in range(46, 81):
            cv.p(px0, y, C("darkwood", 0))
            cv.p(px0 + 1, y, C("cha", 5))
            cv.p(px0 + 2, y, C("darkwood", 1))

    # ------------------------------------------------------------------
    # C. Log-Cabin 3/4 Gable Roof Piled with Deep Snowdrifts, Chimney & Stag Antlers (y=2..47)
    # ------------------------------------------------------------------
    # Fieldstone hearth chimney on upper-left roof (`x=15..27, y=2..24`)
    for y in range(4, 25):
        for x in range(15, 28):
            if x in (15, 27) or y == 4:
                cv.p(x, y, C("stone", 0))
            elif (y % 4 == 0) or ((x + (y // 4) * 3) % 6 == 0):
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("stone", 5 if x < 21 else 3))
    # Pure snow cap on chimney rim + wisp of pale frost smoke (`y=1..5`)
    cv.hline(15, 27, 4, C("white", 6))
    cv.hline(16, 26, 5, C("coolwhite", 4))
    for sx_s, sy_s in ((21, 3), (22, 2), (24, 1), (20, 1)):
        cv.p(sx_s, sy_s, C("coolwhite", 4 if sy_s == 1 else 5))

    # Broad 3/4 pitched log-and-split-shake cabin roof (`x=4..107, y=11..46`)
    for y in range(11, 47):
        t = (y - 11) / 35.0
        spread = int(round(t * 6.0))
        rx0, rx1 = 9 - spread, 102 + spread
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (11, 46):
                cv.p(x, y, C("darkwood", 0))
                continue
            # Leave chimney upper body visible
            if 15 <= x <= 27 and y <= 21:
                continue
            # Deep sculpted Arctic snowdrifts with natural split-spruce shake patches peeking
            shake_course = (y - 11) // 4
            sy_sh = (y - 11) % 4
            peek_left = (24 <= y <= 35) and (14 <= x <= 26)
            peek_right = (21 <= y <= 33) and (84 <= x <= 97)
            if peek_left or peek_right:
                cv.p(
                    x,
                    y,
                    C("darkwood", 1)
                    if sy_sh == 3 or (x + shake_course * 3) % 5 == 0
                    else C("wood", 3 if x < 60 else 2),
                )
            elif y <= 14 or (y >= 40 and y <= 43 and x < 78):
                cv.p(x, y, C("white", 6))
            elif y >= 44:
                cv.p(x, y, C("coolwhite", 3))
            else:
                pillow = _hnoise(x // 5, y // 4, 113) % 2
                cv.p(x, y, C("white", 5 + pillow if x < 68 else 4 + pillow))

    # Central North-South Trapper Gable Peak Above Porch (`x=32..79, y=8..46`)
    for y in range(8, 47):
        if y < 15:
            # North-receding ridge log connecting gable peak to main roof ridge!
            for x in range(52, 60):
                if x in (52, 59) or y == 8:
                    cv.p(x, y, C("darkwood", 0))
                else:
                    cv.p(x, y, C("white", 6 if x < 56 else 4))
        else:
            half_w = 4 + int(round((y - 15) * 19.0 / 31.0))
            gx0, gx1 = 55 - half_w, 56 + half_w
            for x in range(gx0, gx1 + 1):
                d_edge = min(x - gx0, gx1 - x)
                if d_edge == 0:
                    cv.p(x, y, C("darkwood", 0))
                elif d_edge <= 2:
                    # Heavy snow-capped log rafters (`박공 서까래`)
                    cv.p(x, y, C("white", 6) if d_edge == 1 and y < 42 else C("cha", 5 if x < 56 else 3))
                elif d_edge == 3:
                    cv.p(x, y, C("darkwood", 1))
                else:
                    cv.p(x, y, C("wood", 3 if ((y - 15) % 4 != 0 and x < 56) else 2))

    # GRAND TROPHY STAG ANTLERS Mounted Inside Dark Gable Tympanum (`x=42..69, y=27..44`)
    # Crimson-and-spruce oval trophy plaque (`cx=55.5, cy=39`)
    cv.disc(55.5, 39.0, 4.8, C("darkwood", 0))
    cv.disc(55.5, 39.0, 3.6, C("red", 3))
    # Bleached Nordic stag skull (`x=53..58, y=36..43`)
    cv.rect(53, 36, 58, 40, C("white", 6))
    cv.rect(54, 40, 57, 43, C("kinari", 4))
    cv.p(53, 38, C("darkwood", 0))
    cv.p(58, 38, C("darkwood", 0))
    # Connected 10-point branched stag antlers framed purely inside the dark brown gable!
    antler_Main_and_tines = [
        # Main sweeping beam
        (3, 37), (4, 37), (5, 36), (6, 36), (7, 35), (8, 34), (9, 33), (10, 31), (10, 29),
        # Inner brow tine
        (4, 35), (4, 33), (3, 31),
        # Mid royal tine
        (7, 33), (7, 31), (6, 29),
        # Outer crown fork
        (11, 33), (12, 32),
    ]
    for adx, ay in antler_Main_and_tines:
        for sgn in (-1, 1):
            ax = (55 if sgn == -1 else 56) + sgn * adx
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if cv.get(ax + ox, ay + oy) in (C("wood", 3), C("wood", 2)):
                    cv.p(ax + ox, ay + oy, C("darkwood", 0))
    for adx, ay in antler_Main_and_tines:
        for sgn in (-1, 1):
            ax = (55 if sgn == -1 else 56) + sgn * adx
            cv.p(ax, ay, C("white", 6 if sgn == -1 else 5))

    # Sparkling icicles along left & right snowy log eaves (`y=46..51`)
    draw_icicle_fringe(cv, 5, 32, 46, seed=127, max_len=5)
    draw_icicle_fringe(cv, 80, 106, 46, seed=131, max_len=5)

    # ------------------------------------------------------------------
    # D. SIGN SLOT (`dx=2, dy=3, w=3, h=1` -> x=32..79, y=48..63)
    #    Stag-Antler & Recurve Bow-Arrow Pictogram Plaque (ZERO TEXT!)
    # ------------------------------------------------------------------
    cv.rect(33, 48, 78, 63, C("darkwood", 0))
    cv.rect(34, 49, 77, 62, C("cha", 5))
    cv.hline(34, 77, 49, C("cha", 7))
    cv.hline(34, 77, 62, C("cha", 2))
    # Deep Nordic hunter-spruce recessed signboard field (`x=36..75, y=50..61`)
    cv.rect(36, 50, 75, 61, C("foliage", 0))
    cv.rect(37, 51, 74, 60, C("foliage", 1))
    for rx_r, ry_r in ((35, 50), (76, 50), (35, 61), (76, 61)):
        cv.p(rx_r, ry_r, C("orange", 5))

    # LEFT PICTOGRAM (`x=38..53, y=51..60`): Connected Crowned Stag-Antler Crest!
    cv.rect(45, 56, 46, 60, C("white", 6))
    cv.hline(44, 47, 57, C("kinari", 5))
    for adx, ay in (
        (1, 56), (2, 56), (3, 55), (4, 55), (5, 54), (6, 53), (6, 51), (6, 52),
        (3, 54), (3, 53), (3, 52), (5, 55), (7, 54),
    ):
        cv.p(45 - adx, ay, C("white", 6))
        cv.p(46 + adx, ay, C("white", 5))
    cv.rect(45, 52, 46, 53, C("orange", 5))

    # CENTER DIVIDER (`x=55..56, y=55..56`): Emerald Hunter Diamond
    cv.rect(55, 55, 56, 56, C("foliage", 6))

    # RIGHT PICTOGRAM (`x=58..73, y=51..60`): Drawn Recurve Bow & Fletched Arrow!
    # Curved recurve bow limbs (`x=60..69, y=51..60`)
    bow_pts = [
        (61, 51), (63, 51), (65, 52), (67, 53), (68, 55),
        (68, 56), (67, 58), (65, 59), (63, 60), (61, 60),
    ]
    # Vertical taut bowstring on left (`x=61, y=52..59`)
    cv.vline(61, 52, 59, C("coolwhite", 4))
    for bx_b, by_b in bow_pts:
        cv.p(bx_b, by_b, C("cha", 6))
        cv.p(bx_b + 1, by_b, C("cha", 5))
    # Nocked arrow horizontally/slightly-up across bow (`x=59..73, y=55..56`) with steel broadhead & red fletching!
    cv.hline(59, 71, 55, C("white", 6))
    cv.hline(59, 60, 54, C("red", 4))
    cv.hline(59, 60, 56, C("red", 4))
    # Steel broadhead arrowhead at right (`x=71..73, y=54..56`)
    cv.p(71, 54, C("steel", 5))
    cv.p(71, 56, C("steel", 5))
    cv.p(72, 55, C("white", 6))
    cv.p(73, 55, C("steel", 6))

    # ------------------------------------------------------------------
    # E. Warm Lodge Windows, Centered Trapper Door, Snowshoes & Fur Pelts (y=52..88)
    # ------------------------------------------------------------------
    # Warm Amber Lodge Windows on Left (`x=14..27`) and Right (`x=84..97`), y=52..67
    for wx0 in (14, 84):
        wx1 = wx0 + 13
        wmid = (wx0 + wx1) // 2
        cv.rect(wx0, 52, wx1, 66, C("darkwood", 0))
        cv.rect(wx0 + 1, 53, wx1 - 1, 65, C("cha", 5))
        for wy in range(54, 65):
            for wx in range(wx0 + 2, wx1 - 1):
                d = math.hypot((wx - wmid) / 5.0, (wy - 60.0) / 6.0)
                cv.p(wx, wy, C("white", 6) if d < 0.35 else (C("orange", 5) if d < 0.75 else C("orange", 3)))
        cv.vline(wmid, 54, 64, C("darkwood", 1))
        cv.hline(wx0 + 2, wx1 - 2, 59, C("darkwood", 1))
        # Snow-topped sill
        cv.rect(wx0 - 1, 66, wx1 + 1, 68, C("darkwood", 0))
        cv.hline(wx0, wx1, 66, C("white", 6 if wx0 < 50 else 5))
        cv.hline(wx0, wx1, 67, C("coolwhite", 3))

    # Centered Braced Pine Guild Double Door (`x=43..68, y=64..84`, spanning dx=2..4)
    cv.rect(43, 64, 68, 84, C("darkwood", 0))
    cv.rect(44, 65, 67, 83, C("cha", 5))
    for dy in range(66, 83):
        for dx in range(46, 66):
            if dx in (55, 56):
                cv.p(dx, dy, C("darkwood", 0))
            elif abs((dx - 46) - (dy - 66) * 0.5) < 1.1 or abs((65 - dx) - (dy - 66) * 0.5) < 1.1:
                # Diagonal timber Z-bracing across door leaves
                cv.p(dx, dy, C("cha", 6))
            elif (dx - 46) % 3 == 0:
                cv.p(dx, dy, C("wood", 2))
            else:
                cv.p(dx, dy, C("cha", 4 if dx < 56 else 3))
    cv.rect(53, 74, 54, 76, C("steel", 5))
    cv.rect(57, 74, 58, 76, C("steel", 5))

    # Flanking Warm Brass Trapper Lanterns (`x=37` & `x=74`, y=67..74)
    draw_nordic_wall_brazier(cv, 37, 68, aurora=False)
    draw_nordic_wall_brazier(cv, 74, 68, aurora=False)

    # LEFT PORCH PROPS (`x=11..28, y=69..82`): Pair of Woven Ash-and-Rawhide Snowshoes!
    for s_idx, sx_c in enumerate((16, 24)):
        # Teardrop bent-ash snowshoe frame (`y=70..81`) + tail (`y=82`)
        for sy_s in range(70, 82):
            hw = 3 if 72 <= sy_s <= 78 else (2 if sy_s in (71, 79, 80) else 1)
            for sx_s in range(sx_c - hw, sx_c + hw + 1):
                if sx_s in (sx_c - hw, sx_c + hw) or sy_s in (70, 81):
                    cv.p(sx_s, sy_s, C("cha", 6 if s_idx == 0 else 5))
                elif (sx_s + sy_s) % 2 == 0:
                    cv.p(sx_s, sy_s, C("kinari", 5))
                else:
                    cv.p(sx_s, sy_s, C("wood", 2))
            # Leather boot-binding strap across middle
            if sy_s == 75:
                cv.hline(sx_c - 2, sx_c + 2, sy_s, C("red", 3))
        cv.vline(sx_c, 81, 83, C("cha", 5))

    # RIGHT PORCH PROPS (`x=82..100, y=68..83`): Timber Rack with Silver-Wolf & Fox Fur Pelts!
    cv.hline(82, 100, 69, C("darkwood", 0))
    cv.hline(83, 99, 70, C("cha", 5))
    cv.vline(83, 69, 82, C("darkwood", 1))
    cv.vline(99, 69, 82, C("darkwood", 1))
    # Left pelt: Silver-white Arctic wolf pelt (`x=85..91, y=70..82`)
    for py in range(70, 83):
        hw = 3 if py <= 79 else (2 if py <= 81 else 1)
        for px in range(88 - hw, 88 + hw + 1):
            if px in (88 - hw, 88 + hw):
                cv.p(px, py, C("stone", 2))
            elif px == 88 and py <= 78:
                cv.p(px, py, C("stone", 4))
            else:
                cv.p(px, py, C("white", 5 if px <= 88 else 4))
    # Right pelt: Russet-brown mountain fox/bear pelt (`x=92..98, y=70..81`)
    for py in range(70, 82):
        hw = 3 if py <= 78 else (2 if py <= 80 else 1)
        for px in range(95 - hw, 95 + hw + 1):
            if px in (95 - hw, 95 + hw):
                cv.p(px, py, C("darkwood", 1))
            elif py >= 80:
                # White-tipped fox tail!
                cv.p(px, py, C("white", 6))
            else:
                cv.p(px, py, C("cha", 5 if px <= 95 else 4))

    draw_pure_snow_cushion(cv, 6, 38, 90, height=3, seed=139)
    draw_pure_snow_cushion(cv, 73, 105, 90, height=3, seed=149)

    return cv


METADATA_F32 = [
    {
        "id": "sn-f18-bld-jarl-mead-great-hall",
        "name": "바이킹 야를 용머리 대회당",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "snow-north",
            "building",
            "viking",
            "jarl",
            "mead-hall",
            "stave",
            "dragon-gable",
        ],
        "description": "순백의 눈더미가 덮인 어두운 가문비나무 비늘 지붕과 조각된 용머리 박공 장식, 처마 원형 방패 열, 따뜻한 화덕 불빛 창문과 황금 뿔잔·쌍도끼 픽토그램 현판을 갖춘 바이킹 야를 대회당",
    },
    {
        "id": "sn-f18-bld-frost-rune-cathedral",
        "name": "북방 빙하 룬 목탑 대성당",
        "type": "building",
        "w": 7,
        "h": 8,
        "signSlot": {"dx": 2, "dy": 5, "w": 3, "h": 1},
        "tags": [
            "snow-north",
            "building",
            "cathedral",
            "sanctuary",
            "stave-church",
            "aurora",
            "frost-rune",
        ],
        "description": "눈 덮인 다층 다크 가문비 목탑 첨탑과 피오르 화강암 벽체, 오로라 청록빛 스테인드글라스 첨두창과 눈꽃별·태양십자 픽토그램 석판 및 철제 징 박힌 아치 쌍문을 갖춘 북방 성소",
    },
    {
        "id": "sn-f18-bld-dwarven-snow-forge",
        "name": "설산 서리강철 드워프 대장간",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "snow-north",
            "building",
            "smithy",
            "forge",
            "dwarven",
            "frost-iron",
            "granite",
        ],
        "description": "중후한 피오르 화강암 벽체와 불타는 석조 용광로 굴뚝 열기로 눈이 녹아내린 슬레이트 지붕, 야외 담금질 물통과 서리강철 주괴 더미 및 모루·전투망치 방패 픽토그램 현판이 달린 설산 대장간",
    },
    {
        "id": "sn-f18-bld-arctic-hunter-guild",
        "name": "설원 사냥꾼·덫사냥 길드 산장",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "snow-north",
            "building",
            "hunter",
            "guild",
            "trapper",
            "log-cabin",
            "antler",
        ],
        "description": "두터운 설원 눈더미와 고드름이 드리운 귀틀 통나무 박공지붕과 현관 위 대형 수사슴 뿔 장식, 설피·은빛 모피 건조대와 사슴뿔·만곡궁 화살 픽토그램 현판을 갖춘 북극 사냥꾼 길드 산장",
    },
]

BUILDERS = [
    ("sn-f18-bld-jarl-mead-great-hall.png", build_jarl_mead_great_hall, (128, 112)),
    ("sn-f18-bld-frost-rune-cathedral.png", build_frost_rune_cathedral, (112, 128)),
    ("sn-f18-bld-dwarven-snow-forge.png", build_dwarven_snow_forge, (96, 96)),
    ("sn-f18-bld-arctic-hunter-guild.png", build_arctic_hunter_guild, (112, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_f32.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f32_sn_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F32, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F32)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
