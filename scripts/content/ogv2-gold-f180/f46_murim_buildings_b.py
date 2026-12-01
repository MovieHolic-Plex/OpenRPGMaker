#!/usr/bin/env python3
"""Gold Standard F46 generator for murim-wuxia Hero Buildings B (ogv2-f180).

Produces ONLY these 3 handcrafted 3/4 pixel-art Wuxia hero buildings locked 100%
to `harness/object-gen-v2/palettes/murim-wuxia.json` (`pv=0, av=0, #000000=0`):

  1. mu-f18-bld-unorthodox-venom-hall.png (7x7 tiles = 112x112 px)
     Tang-Clan / Five-Venom Sect Hall (`만독전/당문 기관각`) — dark slate-indigo
     upturned flying eaves with bronze scorpion/serpent ridge finials, emerald-cyan
     alchemy cauldron vents, and a Coiled Jade-Viper & Centipede/Spider Medallion
     Plaque (`signSlot: dx=2, dy=4, w=3, h=1`).

  2. mu-f18-bld-silk-brocade-atelier.png  (6x6 tiles =  96x96  px)
     Jiangnan Embroidered Silk & Hanfu Boutique (`운금비단방`) — crisp Huizhou
     whitewash (`강남 백회벽`, zero yellow cast!) & stepped horse-head gables,
     carved darkwood 2-story gable roof, colorful crimson/celeste/pink/jade silk
     rolls displayed on outdoor racks & 2F balcony, and a Silk-Spool & Golden
     Phoenix-Feather Plaque Pictogram (`signSlot: dx=1, dy=3, w=4, h=1`).

  3. mu-f18-bld-escort-horse-stables.png  (7x5 tiles = 112x80  px)
     Armed Escort Bureau Warhorse Stables (`표국 마구간`) — celadon-indigo tiled
     gable roof with central hayloft hoist dormer, open timbered stalls with
     golden hay mangers, cool shimmering water trough, hung leather warhorse
     saddles & horsewhip rack, and a Horseshoe & Winged Hoof/Whip Plaque
     Pictogram (`signSlot: dx=2, dy=2, w=3, h=1`).

CRITICAL SIGNBOARD RULE (방식 1):
  - ZERO Hanja / Hangul / English letters or text strokes anywhere!
  - Crisp, high-contrast Carved Wuxia Pictogram Plaques aligned cleanly inside
    each building's `signSlot` tile coordinates.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

DEFAULT_PALETTE = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Locked ramp lookup backed 100% by palettes/murim-wuxia.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha RGBA canvas with 3/4 Jiangnan/Wuxia helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def p(self, x: int, y: int, col: Color | None) -> None:
        if col is not None and 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def p_under(self, x: int, y: int, col: Color | None) -> None:
        if col is not None and 0 <= x < self.w and 0 <= y < self.h:
            if self.px_access[x, y][3] == 0:
                self.px_access[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.px_access[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px_access[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None and 0 <= ox + dx < self.w:
                    self.px_access[ox + dx, y] = col

    def ground_shadow_band(
        self, x0: int, x1: int, y_base: int, depth: int = 3
    ) -> None:
        """Opaque 2-tone SE contact shadow (`pavement[0..1]`, zero semi-alpha)."""
        for dy in range(depth):
            y = y_base + dy
            col = self.c("pavement", 0 if dy == 0 else 1)
            lx = x0 + (1 if dy == 0 else 3)
            rx = x1 + (2 if dy < depth - 1 else 1)
            for x in range(lx, rx + 1):
                self.p_under(x, y, col)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# Shared Wuxia Architectural Primitives (Locked to murim-wuxia.json)
# ==============================================================================
def draw_flying_eave_roof(
    cv: PixelCanvas,
    *,
    rx0: int,
    rx1: int,
    ry0: int,
    ry1: int,
    flare_px: int,
    wing_upturn: int = 3,
    tile_ramp: str = "kawara",
    hip_ramp: str | None = None,
    drip_ramp: str | None = None,
    finial_ramp: str = "orange",
    draw_ridge: bool = True,
    seed: int = 101,
) -> dict[int, int]:
    """Sculpt a 3/4 Chinese flying-eave (`飛簷`) barrel-tile roof (`청기와`)."""
    c = cv.c
    h_span = max(1, ry1 - ry0)
    hr = hip_ramp or tile_ramp
    dr = drip_ramp or tile_ramp
    max_t = len(cv.pal.ramps[tile_ramp]) - 1
    max_h = len(cv.pal.ramps[hr]) - 1
    max_d = len(cv.pal.ramps[dr]) - 1

    full_x0 = rx0 - flare_px
    full_x1 = rx1 + flare_px
    cx = 0.5 * (rx0 + rx1)
    half_full = max(1.0, 0.5 * (full_x1 - full_x0))

    eave_y_map: dict[int, int] = {}
    for x in range(full_x0, full_x1 + 1):
        norm_dx = abs(x - cx) / half_full
        if norm_dx > 0.70 and wing_upturn > 0:
            u = (norm_dx - 0.70) / 0.30
            lift = int(round(wing_upturn * (u ** 1.65)))
        else:
            lift = 0
        eave_y_map[x] = ry1 - lift

    for y in range(ry0, ry1 + 2):
        t = min(1.0, max(0.0, (y - ry0) / h_span))
        cur_flare = int(round(flare_px * (0.60 * t + 0.40 * (t ** 1.85))))
        lx = rx0 - cur_flare
        rx = rx1 + cur_flare
        course_idx = (y - ry0) // 4
        course_sub = (y - ry0) % 4

        for x in range(lx, rx + 1):
            ey = eave_y_map.get(x, ry1)
            if y > ey:
                continue
            if x == lx or x == rx:
                cv.p(x, y, c(hr, 0))
                continue

            on_l_hip = lx + 1 <= x <= lx + 2
            on_r_hip = rx - 2 <= x <= rx - 1
            if on_l_hip or on_r_hip:
                hi = (5 if x == lx + 1 else 3) if on_l_hip else (4 if x == rx - 2 else 2)
                if (y - ry0) % 3 == 0:
                    hi += 1
                cv.p(x, y, c(hr, min(max_h, hi)))
                continue

            if y == ey:
                rib_mod = (x - int(cx)) % 4
                cv.p(x, y, c(tile_ramp if rib_mod in (1, 2) else hr, 0))
                continue
            if y == ey - 1:
                rib_mod = (x - int(cx)) % 4
                if rib_mod == 1:
                    cv.p(x, y, c(dr, min(max_d, 6 if dr == tile_ramp else 5)))
                elif rib_mod == 2:
                    cv.p(x, y, c(dr, min(max_d, 5 if dr == tile_ramp else 4)))
                else:
                    cv.p(x, y, c(tile_ramp, 1))
                continue

            rib_mod = x % 4
            n = _hnoise(x // 4, course_idx, seed)
            sun_bias = 1 if (x < cx - 6 and t < 0.58) else (0 if x < cx + 18 else -1)
            weather = 1 if n > 232 else (-1 if n < 24 else 0)

            if rib_mod == 1:
                idx = 5 + sun_bias + weather
                if course_sub == 3:
                    idx = max(2, idx - 2)
            elif rib_mod == 2:
                idx = 4 + sun_bias + weather
                if course_sub == 0:
                    idx = min(max_t - 1, idx + 1)
                elif course_sub == 3:
                    idx = max(1, idx - 2)
            elif rib_mod == 3:
                idx = 1 + max(0, sun_bias)
                if course_sub == 3:
                    idx = 0
            else:
                idx = 2 + sun_bias + (1 if course_sub == 1 else 0)
                if course_sub == 3:
                    idx = max(1, idx - 1)

            cv.p(x, y, c(tile_ramp, max(0, min(max_t - 1, idx))))

    for side in (-1, 1):
        tip_x = full_x0 + 1 if side < 0 else full_x1 - 1
        tip_y = eave_y_map[tip_x]
        for b_idx in range(3):
            bx = tip_x - side * (2 + b_idx * 3)
            by = tip_y - 2 - (2 - b_idx) // 2
            cv.p(bx, by - 1, c(finial_ramp, 5 if b_idx == 0 else 4))
            cv.p(bx, by, c(finial_ramp, 2))

    if draw_ridge:
        cv.hline(rx0, rx1, ry0 - 2, c(tile_ramp, 0))
        for x in range(rx0 + 1, rx1):
            seg = (x - rx0) % 5
            cv.p(x, ry0 - 1, c(tile_ramp, min(max_t, 6 if seg in (1, 2) else 4)))
            cv.p(x, ry0, c(tile_ramp, 3 if seg != 0 else 1))
            cv.p(x, ry0 + 1, c(tile_ramp, 1))
        for side, fx in ((-1, rx0), (1, rx1)):
            cv.p(fx, ry0, c(finial_ramp, 0))
            cv.p(fx, ry0 - 1, c(finial_ramp, 2))
            cv.p(fx, ry0 - 2, c(finial_ramp, 4))
            cv.p(fx, ry0 - 3, c(finial_ramp, 5))
            cv.p(fx - side, ry0 - 4, c(finial_ramp, 5))
            cv.p(fx - side * 2, ry0 - 4, c(finial_ramp, 3))
            cv.p(fx - side, ry0 - 3, c(finial_ramp, 4))
            cv.p(fx - side, ry0 - 2, c(finial_ramp, 3))

    return eave_y_map


def draw_front_baosha_gable(
    cv: PixelCanvas,
    cx: int,
    apex_y: int,
    base_y: int,
    half_w: int,
    *,
    trim_ramp: str = "yellow",
    roof_ramp: str = "kawara",
    fill_ramp: str = "cedar",
    core_ramp: str = "red",
) -> None:
    """Sculpt a 3/4 central decorative `抱廈` front gable (`박공`)."""
    c = cv.c
    h = max(1, base_y - apex_y)
    for y in range(apex_y, base_y + 1):
        t = (y - apex_y) / h
        hw = int(round(half_w * t))
        lx, rx = cx - hw, cx + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, c(roof_ramp, 0))
            elif x in (lx + 1, rx - 1):
                cv.p(x, y, c(trim_ramp, 5 if x < cx else 3))
            elif x in (lx + 2, rx - 2):
                cv.p(x, y, c(roof_ramp, 5 if x < cx else 3))
            else:
                even = (y - apex_y) % 2 == 0
                cv.p(x, y, c(fill_ramp, (4 if x <= cx else 3) if even else (2 if x <= cx else 1)))
    cv.p(cx, apex_y - 1, c("orange", 5))
    cv.p(cx, apex_y, c("orange", 4))
    if h >= 8:
        cv.p(cx, apex_y + 4, c("orange", 5))
        cv.p(cx - 1, apex_y + 5, c(core_ramp, 5))
        cv.p(cx, apex_y + 5, c(core_ramp, 5))
        cv.p(cx + 1, apex_y + 5, c(core_ramp, 3))
        cv.p(cx, apex_y + 6, c("orange", 4))
    cv.hline(cx - half_w + 1, cx + half_w - 1, base_y, c(roof_ramp, 0))


def draw_dougong_frieze(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    *,
    bracket_ramp: str = "red",
    beam_ramp: str = "teal",
    spacing: int = 7,
) -> None:
    """Paint polychrome `斗栱` corbel brackets + 2px eave under-shadow."""
    c = cv.c
    cv.hline(x0, x1, y0, c("darkwood", 0))
    for x in range(x0 + 1, x1):
        pat = (x - x0) % spacing
        if pat in (0, 1, 2):
            cv.p(x, y0, c(bracket_ramp, 2 if pat != 1 else 4))
            cv.p(x, y0 + 1, c(bracket_ramp, 3 if pat == 1 else 1))
            cv.p(x, y0 + 2, c("orange", 4) if pat == 1 else c(bracket_ramp, 0))
        else:
            cv.p(x, y0 + 1, c(beam_ramp, 3 if pat in (4, 5) else 1))
            cv.p(x, y0 + 2, c(beam_ramp, 0))


def draw_huizhou_whitewash(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    eave_shadow_rows: int = 3,
    seed: int = 307,
) -> None:
    """Paint crisp cool Jiangnan Huizhou whitewash (`백회벽`, ZERO yellow cast!)."""
    c = cv.c
    mid_x = (x0 + x1) // 2
    for y in range(y0, y1 + 1):
        dy = y - y0
        sh = -2 if dy == 0 else (-1 if dy < eave_shadow_rows else 0)
        for x in range(x0, x1 + 1):
            n = _hnoise(x, y, seed)
            base_idx = 5 if x <= mid_x + 4 else 4
            if n > 215 and dy >= eave_shadow_rows:
                base_idx += 1
            elif n < 36:
                base_idx -= 1
            rname = "white" if (n % 3 != 0) else "coolwhite"
            max_i = len(cv.pal.ramps[rname]) - 1
            cv.p(x, y, c(rname, max(1, min(max_i, base_idx + sh))))


def draw_ashlar_plinth(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    ramp: str = "stone",
    alt_ramp: str = "pavement",
    seed: int = 409,
) -> None:
    """Sculpt coursed blue-grey granite ashlar masonry plinth (`청회 화강석 기단`)."""
    c = cv.c
    cv.hline(x0, x1, y0, c(ramp, 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c(ramp, 6))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, c(ramp, 4))

    course_h = 3
    cy = y0 + 3
    row_i = 0
    cx = (x0 + x1) // 2
    while cy <= y1 - 1:
        cy_end = min(y1 - 1, cy + course_h - 1)
        x = x0 + 1
        stagger = (row_i % 2) * 5
        first_w = 5 + stagger
        blk = 0
        while x <= x1 - 1:
            bw = first_w if blk == 0 else (8 + (_hnoise(x, cy, seed) % 4))
            bx1 = min(x1 - 1, x + bw - 1)
            br = alt_ramp if (_hnoise(x, cy, seed + 19) % 4 == 0) else ramp
            max_i = len(cv.pal.ramps[br]) - 1
            shade = 0 if x < cx + 8 else -1
            for sy in range(cy, cy_end + 1):
                for sx in range(x, bx1 + 1):
                    if sy == cy_end or sx == bx1:
                        col = c(ramp, max(1, 2 + shade))
                    elif sy == cy:
                        col = c(br, max(2, min(max_i, 5 + shade)))
                    elif sx == x:
                        col = c(br, max(2, min(max_i, 4 + shade)))
                    else:
                        v = 4 if _hnoise(sx, sy, seed + 3) < 150 else 3
                        col = c(br, max(1, min(max_i, v + shade)))
                    cv.p(sx, sy, col)
            x = bx1 + 1
            blk += 1
        cy = cy_end + 1
        row_i += 1

    cv.vline(x0, y0, y1, c(ramp, 0))
    cv.vline(x1, y0, y1, c(ramp, 0))
    cv.hline(x0, x1, y1, c(ramp, 0))


def draw_stone_stairs(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    *,
    steps: int = 3,
    step_h: int = 3,
    ramp: str = "stone",
) -> None:
    """Sculpt 3D stone approach stairs (`踏道`) flanked by cheek-wall curbs."""
    c = cv.c
    y1 = y0 + steps * step_h - 1
    for y in range(y0, y1 + 1):
        for lx in (x0, x0 + 1, x0 + 2):
            cv.p(lx, y, c(ramp, 0 if lx == x0 else (6 if lx == x0 + 1 else 4)))
        for rx in (x1 - 2, x1 - 1, x1):
            cv.p(rx, y, c(ramp, 0 if rx == x1 else (5 if rx == x1 - 2 else 3)))
    cv.hline(x0, x1, y1, c(ramp, 0))
    for s in range(steps):
        sy = y0 + s * step_h
        cv.hline(x0 + 3, x1 - 3, sy, c(ramp, 6 if s == 0 else 5))
        if step_h >= 2:
            cv.hline(x0 + 3, x1 - 3, sy + 1, c(ramp, 4))
        if step_h >= 3:
            cv.hline(x0 + 3, x1 - 3, sy + 2, c(ramp, 1 if s < steps - 1 else 0))
        for jx in range(x0 + 9, x1 - 5, 8):
            cv.p(jx, sy, c(ramp, 4))


def draw_lacquer_pillar(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    ramp: str = "red",
    with_stone_base: bool = True,
) -> None:
    """Sculpt cylindrical rosewood/vermilion Wuxia pillar + stone drum base (`柱礎`)."""
    c = cv.c
    by1 = y1 - 3 if with_stone_base else y1
    w = x1 - x0 + 1
    for y in range(y0, by1 + 1):
        eave_shade = -1 if y < y0 + 3 else 0
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1:
                col = c(ramp, 0)
            elif dx == 1:
                col = c(ramp, max(1, 4 + eave_shade))
            elif dx == 2 and w >= 4:
                col = c(ramp, max(1, 3 + eave_shade))
            else:
                col = c(ramp, max(1, 2 + eave_shade))
            cv.p(x, y, col)
    if with_stone_base:
        cv.hline(x0 - 1, x1 + 1, y1 - 2, c("stone", 0))
        cv.hline(x0, x1, y1 - 2, c("stone", 5))
        cv.hline(x0 - 1, x1 + 1, y1 - 1, c("stone", 4))
        cv.p(x0 - 1, y1 - 1, c("stone", 0))
        cv.p(x1 + 1, y1 - 1, c("stone", 0))
        cv.hline(x0 - 1, x1 + 1, y1, c("stone", 0))


def draw_palace_lantern(
    cv: PixelCanvas,
    cx: int,
    top_y: int,
    *,
    body_ramp: str = "red",
    glow_ramp: str = "orange",
    cap_ramp: str = "darkwood",
    tassel_ramp: str = "red",
) -> None:
    """Sculpt a glowing 7x11 Wuxia silk palace lantern with brass caps & tassel."""
    c = cv.c
    cv.p(cx, top_y, c(cap_ramp, 1))
    cv.hline(cx - 1, cx + 1, top_y + 1, c("orange", 4))
    cv.hline(cx - 2, cx + 2, top_y + 2, c(cap_ramp, 0))
    rows = [
        (2, [1, 3, 5, 3, 1]),
        (3, [0, 2, 4, 5, 4, 2, 0]),
        (3, [0, 3, 5, 6, 5, 2, 0]),
        (3, [0, 2, 4, 5, 3, 1, 0]),
        (2, [1, 2, 4, 2, 1]),
    ]
    for ry, (hw, tones) in enumerate(rows):
        y = top_y + 3 + ry
        for i, tone in enumerate(tones):
            x = cx - hw + i
            if tone == 0:
                cv.p(x, y, c(body_ramp, 0))
            elif tone == 6:
                cv.p(x, y, c("white", 6))
            elif tone == 5:
                cv.p(x, y, c(glow_ramp, 5))
            elif tone == 4:
                cv.p(x, y, c(glow_ramp, 4))
            else:
                cv.p(x, y, c(body_ramp, tone))
    cv.hline(cx - 2, cx + 2, top_y + 8, c(cap_ramp, 0))
    cv.p(cx, top_y + 8, c("orange", 4))
    cv.p(cx, top_y + 9, c(tassel_ramp, 4))
    cv.p(cx, top_y + 10, c(tassel_ramp, 3))
    cv.p(cx, top_y + 11, c(tassel_ramp, 2))


def draw_plaque_frame(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_ramp: str = "red",
    trim_hi: Color,
    trim_lo: Color,
    bg_a: Color,
    bg_b: Color,
) -> None:
    """Sculpt a carved Jianghu `현판` signboard frame with gilded corner bosses."""
    c = cv.c
    cv.rect(x0, y0, x1, y1, c(frame_ramp, 0))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, c(frame_ramp, 3))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, trim_hi)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, trim_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, trim_lo)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, trim_lo)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            cv.p(x, y, bg_a if (x + y) % 5 != 0 else bg_b)
    for sx in (x0 + 1, x1 - 1):
        for sy in (y0 + 1, y1 - 1):
            cv.p(sx, sy, trim_hi)


# ==============================================================================
# 1. mu-f18-bld-unorthodox-venom-hall.png (7x7 = 112x112px)
#    Tang-Clan / Five-Venom Sect Hall (`만독전/당문 기관각`)
#    signSlot: {"dx": 2, "dy": 4, "w": 3, "h": 1} -> x = 32..79, y = 64..79
# ==============================================================================
def _draw_scorpion_serpent_finial(
    cv: PixelCanvas, fx: int, ry0: int, side: int
) -> None:
    """Bronze Scorpion Stinger & Serpent Jaws ridge finial (`청동 전갈·독사 치미`)."""
    c = cv.c
    # side = -1 for left ridge end, +1 for right ridge end (curls inward & up)
    inw = -side
    # Open bronze serpent jaws gripping the ridge beam
    cv.p(fx, ry0, c("cha", 1))
    cv.p(fx, ry0 - 1, c("cha", 5))
    cv.p(fx + inw, ry0 - 1, c("orange", 4))
    cv.p(fx + inw * 2, ry0 - 1, c("red", 4))  # Serpent eye
    # Segmented arched bronze scorpion tail rising & curving over the ridge
    tail_pts = [
        (fx, ry0 - 2, "cha", 5),
        (fx - inw, ry0 - 3, "orange", 4),
        (fx - inw, ry0 - 4, "orange", 5),
        (fx, ry0 - 5, "orange", 5),
        (fx + inw, ry0 - 6, "orange", 4),
        (fx + inw * 2, ry0 - 6, "cha", 6),
        (fx + inw * 3, ry0 - 5, "foliage", 6),  # Glowing jade-venom stinger barb!
        (fx + inw * 3, ry0 - 4, "teal", 5),
    ]
    for px, py, rname, idx in tail_pts:
        cv.p(px, py, c(rname, idx))
        cv.p_under(px, py + 1, c("darkwood", 0))
    # Twin bronze scorpion pincers flaring outward at the eave shoulder
    cv.p(fx - inw * 2, ry0 - 2, c("cha", 6))
    cv.p(fx - inw * 3, ry0 - 3, c("orange", 5))
    cv.p(fx - inw * 3, ry0 - 1, c("cha", 4))


def _draw_alchemy_roof_vent(cv: PixelCanvas, cx: int, base_y: int, seed: int) -> None:
    """Octagonal dark-iron & bronze cauldron flue stack emitting emerald-cyan vapor."""
    c = cv.c
    # Base collar flashing set into dark slate roof tiles (`y = base_y-2 .. base_y`)
    cv.rect(cx - 4, base_y - 2, cx + 4, base_y, c("steel", 0))
    cv.hline(cx - 3, cx + 3, base_y - 2, c("cha", 5))
    cv.hline(cx - 3, cx + 3, base_y - 1, c("steel", 2))

    # Octagonal flue tower (`y = base_y-10 .. base_y-3`) with glowing emerald louvers
    cv.rect(cx - 3, base_y - 10, cx + 3, base_y - 3, c("steel", 0))
    for y in range(base_y - 9, base_y - 2):
        cv.p(cx - 2, y, c("steel", 4))
        cv.p(cx + 2, y, c("steel", 1))
        if y in (base_y - 8, base_y - 6, base_y - 4):
            # Luminous emerald-cyan cauldron vapor glowing inside iron vent louvers
            cv.p(cx - 1, y, c("foliage", 6))
            cv.p(cx, y, c("teal", 5))
            cv.p(cx + 1, y, c("foliage", 4))
        else:
            cv.hline(cx - 1, cx + 1, y, c("steel", 2))

    # Pagoda bronze hood cap (`y = base_y-13 .. base_y-11`)
    cv.hline(cx - 5, cx + 5, base_y - 11, c("darkwood", 0))
    cv.hline(cx - 4, cx + 4, base_y - 12, c("cha", 5))
    cv.hline(cx - 2, cx + 2, base_y - 13, c("orange", 5))
    cv.p(cx, base_y - 14, c("foliage", 5))

    # Crisp pixel puffs of rising emerald-cyan alchemy vapor (100% binary alpha!)
    d = -1 if (seed % 2 == 0) else 1
    puffs = [
        (cx + d, base_y - 15, "foliage", 5),
        (cx + d * 2, base_y - 16, "teal", 5),
        (cx + d, base_y - 16, "foliage", 6),
        (cx + d * 3, base_y - 18, "glass", 5),
        (cx + d * 2, base_y - 18, "teal", 4),
        (cx + d * 4, base_y - 20, "glass", 6),
    ]
    for px, py, rname, idx in puffs:
        cv.p(px, py, c(rname, idx))


def _draw_venom_viper_spider_plaque(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Coiled Jade-Viper & Centipede/Spider Medallion Plaque (ZERO text!)."""
    c = cv.c
    draw_plaque_frame(
        cv,
        x0,
        y0,
        x1,
        y1,
        frame_ramp="darkwood",
        trim_hi=c("orange", 5),
        trim_lo=c("cha", 4),
        bg_a=c("ink", 0),
        bg_b=c("navy", 0),
    )
    # Bronze ornamental divider stud at plaque center
    mid_x = (x0 + x1) // 2
    cv.p(mid_x, y0 + 1, c("foliage", 6))
    cv.p(mid_x, y1 - 1, c("foliage", 5))

    # Left Pictogram (16x12): Coiled Hooded Jade-Viper (`벽옥독사`) with Crimson Tongue & Fangs
    viper_rows = [
        "...tEEEt........",
        "..tJEEEJtt......",
        ".tJWRJEJWJrr....",
        "..tJEEEEt..r....",
        "....dJJt........",
        "..tEEEEEtt......",
        ".tJEEddEEJt.....",
        ".tEJd..dEJt.tJ..",
        "..tEEJJEEt.tEJ..",
        "...ddEEJJttJJd..",
        "..tJJEEEEEEJd...",
        "...ddddttddd....",
    ]
    v_map = {
        "J": c("foliage", 6),
        "E": c("foliage", 5),
        "t": c("teal", 4),
        "d": c("foliage", 2),
        "W": c("white", 6),
        "R": c("red", 4),
        "r": c("red", 3),
    }
    cv.stamp(x0 + 3, y0 + 2, viper_rows, v_map)

    # Right Pictogram (16x12): Gilded Centipede-Rim & Crimson-Hourglass Venom Spider Medallion
    medallion_rows = [
        "...cGGGGGGc.....",
        "..cGcc..ccGc....",
        ".cGc.t..t.cGd...",
        ".Gc.t.kk.t.Gd...",
        "cGc..tRRt..cGd..",
        "Gc..tkRRkt..Gd..",
        "Gc..t.kk.t..Gd..",
        "cGc.t.kk.t.cGd..",
        ".Gc..t..t..Gd...",
        ".cGc.c..c.cGd...",
        "..dGGGGGGGGd....",
        "...dddddddd.....",
    ]
    m_map = {
        "G": c("orange", 5),
        "c": c("orange", 4),
        "d": c("cha", 3),
        "k": c("maple", 1),
        "R": c("red", 4),
        "t": c("teal", 5),
    }
    cv.stamp(x0 + 22, y0 + 2, medallion_rows, m_map)


def build_unorthodox_venom_hall(pal: PaletteBank) -> PixelCanvas:
    """1. mu-f18-bld-unorthodox-venom-hall.png (7x7 = 112x112px)."""
    cv = PixelCanvas(112, 112, pal)
    c = cv.c

    # A. Opaque 2-Tone SE Ground Contact Shadow (`y = 109..111`)
    cv.ground_shadow_band(6, 105, 109, depth=3)

    # B. 2F Tang-Clan Mechanism & Alchemy Gallery (`x = 10..101`, `y = 40..63`)
    cv.rect(10, 40, 101, 63, c("darkwood", 0))
    for bx0, bx1 in ((14, 35), (76, 97)):
        draw_huizhou_whitewash(cv, bx0, 41, bx1, 56, eave_shadow_rows=3, seed=701)
        # Octagonal Spiderweb Lattice Window backlit by eerie emerald alchemy glow
        wcx, wcy = (bx0 + bx1) // 2, 49
        for y in range(wcy - 5, wcy + 6):
            for x in range(wcx - 6, wcx + 7):
                ax, ay = abs(x - wcx), abs(y - wcy)
                if ax <= 6 and ay <= 5 and (ax + ay) <= 9:
                    if ax == 6 or ay == 5 or (ax + ay) == 9:
                        cv.p(x, y, c("darkwood", 0))
                    elif ax == 0 or ay == 0 or ax == ay:
                        cv.p(x, y, c("wood", 2))  # Spiderweb radial muntins
                    elif ax + ay == 5:
                        cv.p(x, y, c("cha", 5))  # Bronze web ring
                    else:
                        cv.p(x, y, c("foliage", 5 if (ax + ay) < 4 else 3))
        # Bronze hidden-crossbow murder slits (`기관 암기구`) flanking window
        for sx in (bx0 + 2, bx1 - 2):
            cv.rect(sx - 1, 47, sx + 1, 51, c("darkwood", 0))
            cv.p(sx, 48, c("cha", 5))
            cv.p(sx, 49, c("steel", 6))  # Gleaming crossbow bolt point!
            cv.p(sx, 50, c("steel", 3))

    # Center 2F Alchemy Retort Gallery (`x = 40..71`, `y = 41..56`)
    cv.rect(40, 41, 71, 56, c("ink", 0))
    for lx in (41, 42, 43, 68, 69, 70):
        for ly in range(42, 56):
            cv.p(lx, ly, c("wood", 3 if (lx + ly) % 2 == 0 else 1))
    # Glowing bronze & jade poison distillation gourd-alembic inside 2F gallery
    cv.disc(55.5, 51.0, 4.5, 4.0, c("cha", 4))
    cv.disc(55.5, 50.5, 3.0, 2.5, c("foliage", 5))
    cv.p(55, 50, c("foliage", 6))
    cv.p(56, 49, c("white", 6))
    cv.rect(54, 44, 57, 47, c("cha", 5))
    cv.line(57, 45, 63, 49, c("teal", 5))  # Condenser coil tube
    cv.rect(62, 50, 65, 55, c("teal", 4))

    # 2F Heavy Rosewood Pillars (`x = 10..13, 36..39, 72..75, 98..101`)
    for px0 in (10, 36, 72, 98):
        draw_lacquer_pillar(cv, px0, px0 + 3, 40, 56, ramp="darkwood", with_stone_base=False)

    # 2F Carved Darkwood, Bronze & Jade Spider-Lattice Balustrade (`y = 56..63`)
    cv.hline(9, 102, 56, c("darkwood", 0))
    cv.hline(9, 102, 57, c("wood", 4))
    for x in range(10, 102):
        mod = (x - 10) % 6
        if mod == 0:
            cv.vline(x, 57, 62, c("wood", 3))
            cv.p(x, 56, c("orange", 4))
        elif mod == 3:
            cv.p(x, 58, c("teal", 4))
            cv.p(x, 59, c("foliage", 5))
            cv.p(x, 60, c("maple", 4))
            cv.p(x, 61, c("teal", 3))
        elif mod in (2, 4):
            cv.p(x, 58, c("wood", 2))
            cv.p(x, 59, c("teal", 3))
            cv.p(x, 60, c("teal", 2))
            cv.p(x, 61, c("wood", 2))
        else:
            cv.vline(x, 58, 61, c("ink", 0))
    cv.hline(9, 102, 62, c("wood", 3))
    cv.hline(9, 102, 63, c("darkwood", 0))

    # C. Upper Dark Slate-Indigo Flying-Eave Roof (`y = 5..38`) + Vents + Scorpion Finials
    draw_flying_eave_roof(
        cv,
        rx0=16,
        rx1=95,
        ry0=8,
        ry1=38,
        flare_px=12,
        wing_upturn=4,
        tile_ramp="tile",
        hip_ramp="ibushi",
        drip_ramp="teal",
        finial_ramp="orange",
        draw_ridge=False,
        seed=709,
    )
    # Dark iron-indigo ridge beam (`x = 16..95`, `y = 6..9`)
    cv.hline(16, 95, 6, c("ink", 0))
    for x in range(17, 95):
        seg = (x - 16) % 5
        cv.p(x, 7, c("ibushi", 6 if seg in (1, 2) else 4))
        cv.p(x, 8, c("cha", 5 if seg == 2 else 3))
        cv.p(x, 9, c("tile", 1))

    # Twin Bronze Scorpion & Serpent Ridge Finials + Central Five-Venom Spire
    _draw_scorpion_serpent_finial(cv, fx=16, ry0=8, side=-1)
    _draw_scorpion_serpent_finial(cv, fx=95, ry0=8, side=1)
    # Central Tang-Clan Bronze Mechanism & Jade Venom Pearl Spire (`x = 51..60, y = 1..6`)
    cv.hline(52, 59, 6, c("cha", 4))
    cv.hline(53, 58, 5, c("orange", 4))
    cv.rect(54, 3, 57, 4, c("foliage", 5))
    cv.p(55, 3, c("white", 6))
    cv.p(56, 3, c("foliage", 6))
    cv.p(53, 4, c("orange", 5))
    cv.p(58, 4, c("orange", 5))
    cv.hline(55, 56, 1, c("orange", 5))
    cv.hline(54, 57, 2, c("cha", 6))

    # Twin Emerald-Cyan Alchemy Cauldron Vents on Upper Roof Slopes
    _draw_alchemy_roof_vent(cv, cx=28, base_y=25, seed=2)
    _draw_alchemy_roof_vent(cv, cx=83, base_y=25, seed=3)

    # Ornate Dark-Slate & Bronze Front `抱廈` Gable (`cx = 55`, `y = 22..38`)
    draw_front_baosha_gable(
        cv,
        cx=55,
        apex_y=22,
        base_y=38,
        half_w=14,
        trim_ramp="orange",
        roof_ramp="tile",
        fill_ramp="darkwood",
        core_ramp="foliage",
    )
    draw_dougong_frieze(cv, 10, 101, 39, bracket_ramp="maple", beam_ramp="teal", spacing=7)

    # 4 Eerie Jade-Venom Silk Lanterns hung on 2F eaves (`y = 40..51`, clear of signSlot!)
    for lx in (8, 37, 74, 103):
        draw_palace_lantern(
            cv, lx, 40, body_ramp="foliage", glow_ramp="teal", cap_ramp="darkwood", tassel_ramp="maple"
        )

    # D. 1F Fortress Hall Facade (`x = 8..103`, `y = 77..102`) & Centered Entrance (`dx=2..3`)
    cv.rect(8, 77, 103, 102, c("darkwood", 0))
    for wx0, wx1 in ((12, 34), (77, 99)):
        draw_huizhou_whitewash(cv, wx0, 77, wx1, 93, eave_shadow_rows=3, seed=733)
        draw_ashlar_plinth(cv, wx0, wx1, 93, 102, ramp="stone", alt_ramp="pavement", seed=739)
        # Iron-barred Tang-Clan poison-vault window (`x = wx0+5..wx1-5`, `y = 81..90`)
        vx0, vx1 = wx0 + 5, wx1 - 5
        cv.rect(vx0, 81, vx1, 90, c("ink", 0))
        cv.frame(vx0, 81, vx1, 90, c("stone", 2))
        # Faintly glowing potion vials behind iron bars
        cv.rect(vx0 + 2, 86, vx0 + 4, 88, c("teal", 4))
        cv.rect(vx1 - 4, 86, vx1 - 2, 88, c("maple", 4))
        for bx in range(vx0 + 2, vx1, 3):
            cv.vline(bx, 82, 89, c("steel", 4 if bx < 56 else 3))
        cv.hline(vx0 + 1, vx1 - 1, 85, c("steel", 2))

    # 4 Heavy Iron-Bound Rosewood & Plum-Lacquer 1F Pillars (`x = 8..11, 35..38, 73..76, 100..103`)
    for px0 in (8, 35, 73, 100):
        draw_lacquer_pillar(cv, px0, px0 + 3, 77, 102, ramp="maple", with_stone_base=True)
        for by in (82, 91):
            cv.hline(px0, px0 + 3, by, c("steel", 3))
            cv.p(px0 + 1, by, c("orange", 4))

    # Centered Grand Five-Venom Double Doors (`x = 39..72`, `y = 79..102`, spans dx=2..3)
    cv.rect(39, 79, 72, 102, c("darkwood", 0))
    cv.frame(40, 80, 71, 101, c("stone", 4))
    for leaf_x0, leaf_x1 in ((42, 55), (56, 69)):
        for y in range(81, 102):
            for x in range(leaf_x0, leaf_x1 + 1):
                if x in (leaf_x0, leaf_x1):
                    cv.p(x, y, c("darkwood", 0))
                else:
                    plank = (x - leaf_x0) % 4 == 0
                    cv.p(x, y, c("darkwood", 1) if plank else c("maple", 2 if x < 56 else 1))
        for sy in (83, 86, 96, 99):
            for sx in range(leaf_x0 + 2, leaf_x1 - 1, 3):
                cv.p(sx, sy, c("orange", 4))
    # Twin gilded bronze serpent-ring door knockers (`x = 51..53` & `x = 58..60`)
    for kx in (52, 59):
        cv.rect(kx - 1, 89, kx + 1, 91, c("cha", 5))
        cv.p(kx, 89, c("foliage", 6))  # Jade serpent eyes
        cv.frame(kx - 1, 91, kx + 1, 93, c("orange", 5))

    # E. 1F Dark Slate-Indigo Pent Eave (`y = 64..76`) & Pictogram Plaque (`signSlot: dx=2, dy=4, w=3, h=1`)
    draw_flying_eave_roof(
        cv,
        rx0=9,
        rx1=102,
        ry0=64,
        ry1=76,
        flare_px=6,
        wing_upturn=3,
        tile_ramp="tile",
        hip_ramp="ibushi",
        drip_ramp="teal",
        finial_ramp="orange",
        draw_ridge=False,
        seed=751,
    )
    # Plaque strictly inside signSlot (x = 32..79, y = 64..79): x = 35..76, y = 64..79 (42x16)
    _draw_venom_viper_spider_plaque(cv, 35, 64, 76, 79)

    # F. Stepped Granite Podium (`y = 102..109`) + Ceremonial Stairs + Sect Props
    draw_ashlar_plinth(cv, 6, 36, 102, 109, ramp="stone", alt_ramp="pavement", seed=761)
    draw_ashlar_plinth(cv, 75, 105, 102, 109, ramp="stone", alt_ramp="pavement", seed=769)
    draw_stone_stairs(cv, 36, 75, 101, steps=3, step_h=3, ramp="stone")

    # Left Foreground (`x = 12..29`, `y = 88..107`): Bubbling Emerald-Cyan Five-Venom Cauldron (`독정`)
    # Glowing violet-amber brazier coals under tripod legs
    cv.rect(17, 104, 24, 106, c("maple", 3))
    cv.hline(19, 22, 105, c("orange", 5))
    # Iron tripod legs
    for lx in (15, 20, 26):
        cv.vline(lx, 102, 107, c("steel", 0))
        cv.vline(lx + 1, 102, 107, c("steel", 2))
    # Plump cast-iron & bronze cauldron belly (`y = 92..103`)
    cv.disc(20.5, 97.5, 7.2, 5.2, c("steel", 0))
    cv.disc(20.5, 97.5, 6.2, 4.2, c("steel", 2))
    cv.disc(19.0, 96.8, 3.2, 2.5, c("steel", 4))
    # Bronze handles (`x = 12..13` & `x = 28..29`) + bronze rim
    cv.frame(12, 93, 14, 97, c("cha", 5))
    cv.frame(27, 93, 29, 97, c("cha", 4))
    cv.hline(14, 27, 92, c("orange", 4))
    # Luminous bubbling emerald-cyan 3/4 liquid top plane (`y = 93..96`)
    cv.disc(20.5, 94.2, 5.5, 1.8, c("teal", 4))
    cv.disc(20.5, 94.2, 4.2, 1.2, c("foliage", 6))
    cv.p(19, 94, c("white", 6))  # Popping poison bubble specular
    cv.p(22, 93, c("glass", 6))
    cv.p(20, 90, c("foliage", 5))  # Rising venom wisp
    cv.p(22, 88, c("teal", 5))

    # Right Foreground (`x = 80..101`, `y = 89..107`): Tang-Clan Multi-Bolt Crossbow & Sealed Venom Jars
    # Wooden tripod turret stand (`x = 81..91`, `y = 92..107`)
    cv.line(86, 97, 82, 106, c("wood", 2))
    cv.line(86, 97, 90, 106, c("wood", 1))
    cv.vline(86, 96, 106, c("darkwood", 0))
    # Bronze repeating crossbow box (`당문 연노`, `x = 81..91, y = 91..96`) + steel bow prod & bolts
    cv.rect(82, 92, 90, 96, c("wood", 3))
    cv.frame(82, 92, 90, 96, c("darkwood", 0))
    cv.hline(83, 89, 93, c("orange", 4))
    cv.hline(80, 92, 95, c("steel", 5))  # Curved steel bow prod
    for bx in (84, 86, 88):
        cv.p(bx, 90, c("steel", 6))  # Cocked poison-tipped bolts pointing N/NW!
        cv.p(bx, 91, c("foliage", 5))
    # Two purple-cloth-sealed ceramic poison jars (`독항아리`, `x = 92..101, y = 97..107`)
    for jx, jy in ((93, 98), (97, 100)):
        cv.disc(jx + 1.5, jy + 4.0, 2.8, 3.2, c("pavement", 0))
        cv.disc(jx + 1.5, jy + 4.0, 2.0, 2.4, c("pavement", 3))
        cv.p(jx + 1, jy + 3, c("pavement", 5))
        cv.hline(jx, jx + 3, jy + 1, c("maple", 4))  # Purple-crimson cloth seal
        cv.hline(jx - 1, jx + 4, jy + 2, c("maple", 2))

    return cv


# ==============================================================================
# 2. mu-f18-bld-silk-brocade-atelier.png (6x6 = 96x96px)
#    Jiangnan Embroidered Silk & Hanfu Boutique (`운금비단방`)
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x = 16..79, y = 48..63
# ==============================================================================
def _draw_huizhou_horse_head_gable(
    cv: PixelCanvas, side: str
) -> None:
    """Sculpt authentic Jiangnan Huizhou stepped whitewash `馬頭牆` fire-gables."""
    c = cv.c
    # 3 stepped tiers descending from roof crown (y=6) to 2F eave (y=32)
    tiers = [
        (6, 14, 7, 11),
        (14, 23, 5, 9),
        (23, 32, 3, 7),
    ]
    for ty0, ty1, lx0, lx1 in tiers:
        if side == "left":
            x0, x1 = lx0, lx1
            wall_hi, wall_lo = c("white", 6), c("coolwhite", 4)
            upturn_x = x0 - 1
        else:
            x0, x1 = 95 - lx1, 95 - lx0
            wall_hi, wall_lo = c("coolwhite", 4), c("coolwhite", 2)
            upturn_x = x1 + 1

        # Crisp cool whitewash masonry cheek (ZERO yellow cast!)
        cv.rect(x0, ty0 + 2, x1, ty1, c("coolwhite", 0))
        for y in range(ty0 + 2, ty1 + 1):
            for x in range(x0 + 1, x1):
                cv.p(x, y, wall_hi if x <= (x0 + x1) // 2 else wall_lo)

        # Overhanging celadon-indigo `청기와` coping cap + upturned `마두` horn tip
        cv.hline(x0 - 1, x1 + 1, ty0, c("kawara", 5 if side == "left" else 4))
        cv.hline(x0 - 1, x1 + 1, ty0 + 1, c("kawara", 0))
        cv.p(upturn_x, ty0 - 1, c("kawara", 6))
        cv.p(upturn_x, ty0, c("kawara", 2))


def _draw_silk_spool_phoenix_plaque(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Silk-Spool & Golden Phoenix-Feather Plaque Pictogram (ZERO text!)."""
    c = cv.c
    draw_plaque_frame(
        cv,
        x0,
        y0,
        x1,
        y1,
        frame_ramp="red",
        trim_hi=c("orange", 5),
        trim_lo=c("cha", 4),
        bg_a=c("navy", 0),
        bg_b=c("kuro", 0),
    )

    # Left Pictogram (16x12): Carved Wooden Silk-Spool (`비단 실패`) wound with Crimson & Celeste Silk
    spool_rows = [
        "..hGGGGGGGGh....",
        "...dggggggd.....",
        "...pPPWWPPd.....",
        "...rRRRRRRd.....",
        "...cCCWWCCcc....",
        "...cCCCCCCd.cc..",
        "...pPPWWPPd...c.",
        "...rRRRRRRd..p..",
        "...pPPPPPPd.p...",
        "...dggggggd.....",
        "..hGGGGGGGGh....",
        "...dddddddd.....",
    ]
    s_map = {
        "h": c("orange", 5),
        "G": c("orange", 4),
        "g": c("cha", 5),
        "d": c("cha", 2),
        "W": c("white", 6),
        "P": c("pink", 5),
        "p": c("pink", 3),
        "R": c("red", 4),
        "r": c("red", 2),
        "C": c("glass", 6),
        "c": c("glass", 4),
    }
    cv.stamp(x0 + 3, y0 + 2, spool_rows, s_map)

    # Right Pictogram (17x12): Sweeping Golden Phoenix-Feather (`금봉황 깃털`) with Jade-Celeste Eye
    feather_rows = [
        "........hGGGGh...",
        "......hhGGCCGGh..",
        ".....hGGCTWWTCGh.",
        "....hGGCTRRRRTCGd",
        "...hGGg.hCTTCGgd.",
        "..hWGGg..ggggd...",
        "..hGGGghGGgd.....",
        ".hWGGGGGGd.......",
        ".gGGGGgd.........",
        ".gGGgd...........",
        "hGGd.............",
        "gd...............",
    ]
    f_map = {
        "W": c("white", 6),
        "h": c("orange", 5),
        "G": c("orange", 4),
        "g": c("cha", 6),
        "d": c("cha", 3),
        "C": c("glass", 6),
        "T": c("teal", 5),
        "R": c("red", 4),
    }
    cv.stamp(x0 + 21, y0 + 2, feather_rows, f_map)


def _draw_silk_swag(
    cv: PixelCanvas, x0: int, x1: int, y_rail: int, ramp: str, trim_col: Color
) -> None:
    """Drape a lustrous pleated silk cloth bolt airing over the 2F balcony rail."""
    c = cv.c
    w = x1 - x0 + 1
    for x in range(x0, x1 + 1):
        u = (x - x0) / max(1, w - 1)
        droop = int(round(2.0 * math.sin(u * math.pi)))
        by = y_rail + 3 + droop
        pleat = (x - x0) % 3
        for y in range(y_rail, by + 1):
            if y == by:
                cv.p(x, y, trim_col)
            elif x in (x0, x1):
                cv.p(x, y, c(ramp, 1))
            elif y == y_rail:
                cv.p(x, y, c(ramp, 5))
            else:
                cv.p(x, y, c(ramp, 5 if pleat == 1 else (4 if pleat == 0 else 3)))


def build_silk_brocade_atelier(pal: PaletteBank) -> PixelCanvas:
    """2. mu-f18-bld-silk-brocade-atelier.png (6x6 = 96x96px)."""
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # A. Opaque 2-Tone SE Ground Contact Shadow (`y = 93..95`)
    cv.ground_shadow_band(5, 90, 93, depth=3)

    # B. 2F Huizhou Embroidery Loft & Silk-Draped Balcony (`x = 7..88`, `y = 33..49`)
    cv.rect(7, 33, 88, 49, c("darkwood", 0))
    draw_huizhou_whitewash(cv, 11, 34, 30, 44, eave_shadow_rows=2, seed=809)
    draw_huizhou_whitewash(cv, 65, 34, 84, 44, eave_shadow_rows=2, seed=811)

    # Left & Right 2F Carved Rosewood Lattice Windows (`꽃살창`, `y = 36..43`)
    for wx0, wx1 in ((14, 27), (68, 81)):
        cv.rect(wx0, 36, wx1, 43, c("aka", 0))
        for y in range(37, 43):
            for x in range(wx0 + 1, wx1):
                if (x - wx0) % 3 == 0 or (y - 36) % 3 == 0:
                    cv.p(x, y, c("aka", 3))
                else:
                    cv.p(x, y, c("white", 6 if x < 48 else 5))

    # Center 2F Open Silk-Weaving Gallery (`x = 34..61`, `y = 34..43`)
    cv.rect(34, 34, 61, 43, c("wood", 1))
    cv.rect(38, 35, 57, 42, c("white", 5))
    # Silk embroidery frame stretched with pink/celeste brocade inside 2F gallery
    cv.frame(41, 36, 54, 42, c("aka", 3))
    cv.rect(42, 37, 53, 41, c("glass", 5))
    cv.disc(47.5, 39.0, 2.5, 1.5, c("pink", 4))
    cv.p(47, 39, c("orange", 5))

    # 4 Carved 2F Rosewood Pillars (`x = 7..10, 31..33, 62..64, 85..88`)
    for px0, px1 in ((7, 10), (31, 33), (62, 64), (85, 88)):
        draw_lacquer_pillar(cv, px0, px1, 34, 43, ramp="aka", with_stone_base=False)

    # 2F Carved Darkwood `美人靠` Balcony Rail (`y = 43..48`)
    cv.hline(7, 88, 43, c("darkwood", 0))
    cv.hline(7, 88, 44, c("aka", 5))
    for x in range(8, 88):
        mod = (x - 8) % 5
        if mod == 0:
            cv.vline(x, 44, 47, c("aka", 3))
        elif mod == 2:
            cv.p(x, 45, c("teal", 4))
            cv.p(x, 46, c("white", 5))
        else:
            cv.vline(x, 45, 46, c("darkwood", 0))
    cv.hline(7, 88, 47, c("aka", 4))
    cv.hline(7, 88, 48, c("darkwood", 0))

    # Colorful Silk Bolts Draped over 2F Balcony (kept strictly above y=48 in center!)
    _draw_silk_swag(cv, 12, 25, 43, "red", c("orange", 5))
    _draw_silk_swag(cv, 69, 82, 43, "glass", c("orange", 5))
    # Short folded silk cushions on center balcony rail (`y = 43..47` — zero overlap with y=48!)
    cv.rect(36, 43, 43, 46, c("pink", 4))
    cv.hline(36, 43, 43, c("pink", 5))
    cv.hline(36, 43, 46, c("orange", 4))
    cv.rect(52, 43, 59, 46, c("teal", 4))
    cv.hline(52, 59, 43, c("teal", 5))
    cv.hline(52, 59, 46, c("orange", 4))

    # C. 2-Story Celadon-Indigo `청기와` Gable Roof (`y = 4..31`) + Huizhou `馬頭牆` Gables
    draw_flying_eave_roof(
        cv,
        rx0=12,
        rx1=83,
        ry0=6,
        ry1=31,
        flare_px=5,
        wing_upturn=3,
        tile_ramp="kawara",
        hip_ramp="tile",
        drip_ramp="kawara",
        finial_ramp="orange",
        draw_ridge=True,
        seed=823,
    )
    # Iconic Huizhou Stepped Whitewash Horse-Head Fire-Gables (`마두장`) at Left & Right
    _draw_huizhou_horse_head_gable(cv, "left")
    _draw_huizhou_horse_head_gable(cv, "right")
    # Central Glazed-Celadon & Rosewood `抱廈` Gable (`cx = 47`, `y = 18..31`)
    draw_front_baosha_gable(
        cv,
        cx=47,
        apex_y=18,
        base_y=31,
        half_w=12,
        trim_ramp="orange",
        roof_ramp="kawara",
        fill_ramp="aka",
        core_ramp="pink",
    )
    draw_dougong_frieze(cv, 8, 87, 32, bracket_ramp="red", beam_ramp="teal", spacing=6)

    # Flanking Pink Lotus Silk Lanterns at outer 2F eaves (`x = 4` & `x = 91`, outside signSlot!)
    draw_palace_lantern(cv, 4, 33, body_ramp="pink", glow_ramp="orange", cap_ramp="aka", tassel_ramp="red")
    draw_palace_lantern(cv, 91, 33, body_ramp="pink", glow_ramp="orange", cap_ramp="aka", tassel_ramp="red")

    # D. 1F Boutique Facade (`x = 7..88`, `y = 61..87`), Hanfu Foyer & Silk Display Racks
    cv.rect(7, 61, 88, 87, c("darkwood", 0))
    draw_huizhou_whitewash(cv, 11, 62, 30, 81, eave_shadow_rows=3, seed=829)
    draw_huizhou_whitewash(cv, 65, 62, 84, 81, eave_shadow_rows=3, seed=839)
    draw_ashlar_plinth(cv, 11, 30, 81, 87, ramp="stone", alt_ramp="pavement", seed=853)
    draw_ashlar_plinth(cv, 65, 84, 81, 87, ramp="stone", alt_ramp="pavement", seed=857)

    # Left 1F Boutique Display Window (`x = 13..28, y = 64..74`) with folded silk stacks
    cv.rect(13, 64, 28, 74, c("aka", 0))
    cv.frame(14, 65, 27, 73, c("aka", 3))
    cv.rect(15, 66, 26, 72, c("ink", 1))
    cv.rect(16, 70, 20, 72, c("red", 4))
    cv.rect(16, 68, 20, 69, c("pink", 5))
    cv.rect(21, 69, 25, 72, c("glass", 5))
    cv.p(16, 66, c("white", 6))

    # Right 1F Carved Octagonal Blossom Window (`해당화창`, `cx = 74, cy = 68`)
    for y in range(63, 74):
        for x in range(69, 80):
            ax, ay = abs(x - 74), abs(y - 68)
            if ax <= 5 and ay <= 5 and (ax + ay) <= 7:
                if ax == 5 or ay == 5 or (ax + ay) == 7:
                    cv.p(x, y, c("aka", 0))
                elif x == 74 or y == 68:
                    cv.p(x, y, c("aka", 3))
                else:
                    cv.p(x, y, c("coolwhite", 5))

    # 4 Carved 1F Vermilion & Rosewood Pillars (`x = 7..10, 31..34, 61..64, 85..88`)
    for px0 in (7, 31, 61, 85):
        draw_lacquer_pillar(cv, px0, px0 + 3, 62, 87, ramp="red", with_stone_base=True)

    # Centered Open Hanfu Boutique Entrance (`x = 35..60`, `y = 64..87`, spans dx=2..3 = 32..63)
    cv.rect(35, 64, 60, 87, c("darkwood", 0))
    # Open lattice rosewood door leaves (`x = 35..39` & `x = 56..60`)
    for lx0, lx1 in ((35, 39), (56, 60)):
        cv.rect(lx0, 65, lx1, 86, c("aka", 2))
        for ly in range(67, 85, 3):
            cv.hline(lx0 + 1, lx1 - 1, ly, c("pink", 4))
    # Warm sunlit boutique interior + Crimson silk carpet + Celeste-and-Crimson Hanfu on T-stand!
    for y in range(65, 87):
        for x in range(40, 56):
            if y >= 81 and 43 <= x <= 52:
                cv.p(x, y, c("red", 3 if y < 85 else 4))
            elif y >= 81:
                cv.p(x, y, c("floorwood", 4))
            else:
                cv.p(x, y, c("white", 5 if 43 <= x <= 52 else 3))
    # Pleated blossom-pink silk doorway valance (`y = 65..68`)
    for x in range(40, 56):
        cv.p(x, 65, c("pink", 5))
        cv.p(x, 66, c("pink", 4 if x % 2 == 0 else 3))
        if x % 3 != 1:
            cv.p(x, 67, c("red", 4))
    # Embroidered Celeste & Crimson Hanfu Robe (`운금 한푸`) displayed on T-stand (`cx = 47..48, y = 70..83`)
    cv.hline(43, 52, 71, c("wood", 2))  # T-bar sleeves
    cv.vline(47, 70, 83, c("wood", 1))
    # Wide flowing celeste sleeves & skirt (`glass[4..6]`) + crossed crimson collar & sash (`red[4]`)
    cv.rect(43, 72, 52, 76, c("glass", 5))
    cv.rect(45, 76, 50, 82, c("glass", 4))
    cv.vline(46, 76, 82, c("glass", 6))
    cv.line(46, 72, 48, 75, c("red", 4))  # Crossed Hanfu `교령` collar
    cv.line(49, 72, 47, 75, c("white", 6))
    cv.hline(45, 50, 76, c("red", 4))    # Crimson waist sash + gold buckle
    cv.p(47, 76, c("orange", 5))

    # E. 1F `청기와` Pent Eave (`y = 49..60`) & Pictogram Plaque (`signSlot: dx=1, dy=3, w=4, h=1`)
    draw_flying_eave_roof(
        cv,
        rx0=8,
        rx1=87,
        ry0=49,
        ry1=60,
        flare_px=4,
        wing_upturn=2,
        tile_ramp="kawara",
        hip_ramp="tile",
        drip_ramp="kawara",
        finial_ramp="orange",
        draw_ridge=False,
        seed=863,
    )
    # Plaque centered at x = 27..68, y = 48..63 (42x16, 100% inside [16..79] x [48..63]!)
    _draw_silk_spool_phoenix_plaque(cv, 27, 48, 68, 63)

    # F. Stepped Granite Plinth (`y = 87..93`), Stairs & Outdoor Silk Roll Display Racks
    draw_ashlar_plinth(cv, 5, 33, 87, 93, ramp="stone", alt_ramp="pavement", seed=877)
    draw_ashlar_plinth(cv, 62, 90, 87, 93, ramp="stone", alt_ramp="pavement", seed=881)
    draw_stone_stairs(cv, 33, 62, 87, steps=3, step_h=2, ramp="stone")

    # Left Foreground (`x = 8..31`, `y = 74..91`): Carved Rosewood Rack of 5 Colorful Silk Rolls!
    cv.rect(8, 84, 31, 90, c("darkwood", 0))
    cv.hline(9, 30, 85, c("wood", 4))
    cv.hline(9, 30, 89, c("wood", 2))
    rolls = [
        (10, "red"),
        (14, "glass"),
        (18, "pink"),
        (22, "blue"),
        (26, "teal"),
    ]
    for rx, rramp in rolls:
        # 3/4 cylindrical upright silk bolt (`4px` wide, `y = 74..88`)
        cv.rect(rx, 75, rx + 3, 88, c(rramp, 0))
        cv.vline(rx + 1, 76, 87, c(rramp, 5))
        cv.vline(rx + 2, 76, 87, c(rramp, 3))
        # Crisp white spiral paper/silk roll top end-cap (`y = 74..75`)
        cv.hline(rx + 1, rx + 2, 74, c("white", 6))
        cv.p(rx + 1, 75, c("white", 5))
        cv.p(rx + 2, 75, c(rramp, 4))
        # Gilded brocade paper belly band (`y = 81..82`)
        cv.hline(rx + 1, rx + 2, 81, c("orange", 5))
        cv.hline(rx + 1, rx + 2, 82, c("cha", 5))
    # Front wooden retaining bar across silk rolls (`y = 84`)
    cv.hline(8, 31, 84, c("aka", 4))

    # Right Foreground (`x = 65..88`, `y = 73..91`): Rosewood T-Stand Draping Embroidered Silk Fabrics
    cv.vline(67, 74, 90, c("darkwood", 0))
    cv.vline(86, 74, 90, c("darkwood", 0))
    cv.hline(66, 87, 74, c("aka", 4))
    cv.hline(66, 87, 75, c("darkwood", 0))
    # Left hung fabric sheet (`x = 69..76, y = 75..88`): Crimson-and-Gold Cloud Brocade
    for y in range(75, 89):
        for x in range(69, 77):
            if x in (69, 76) or y == 88:
                cv.p(x, y, c("red", 1 if y < 88 else 0))
            elif y == 87:
                cv.p(x, y, c("orange", 5))
            elif (x + y) % 4 == 0:
                cv.p(x, y, c("orange", 4))
            else:
                cv.p(x, y, c("red", 4 if x < 73 else 3))
    # Right hung fabric sheet (`x = 78..85, y = 75..87`): Celeste-Sky & Blossom-Pink Silk
    for y in range(75, 88):
        for x in range(78, 86):
            if x in (78, 85) or y == 87:
                cv.p(x, y, c("glass", 2))
            elif y == 86:
                cv.p(x, y, c("pink", 5))
            else:
                cv.p(x, y, c("glass", 6 if x < 82 else 4))

    return cv


# ==============================================================================
# 3. mu-f18-bld-escort-horse-stables.png (7x5 = 112x80px)
#    Armed Escort Bureau Warhorse Stables (`표국 마구간`)
#    signSlot: {"dx": 2, "dy": 2, "w": 3, "h": 1} -> x = 32..79, y = 32..47
# ==============================================================================
def _draw_horseshoe_whip_plaque(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Forged Horseshoe & Winged Warhorse Hoof/Whip Plaque (ZERO text!)."""
    c = cv.c
    draw_plaque_frame(
        cv,
        x0,
        y0,
        x1,
        y1,
        frame_ramp="wood",
        trim_hi=c("orange", 5),
        trim_lo=c("cha", 4),
        bg_a=c("kuro", 0),
        bg_b=c("ink", 0),
    )

    # Left Pictogram (14x12): Forged Silver-Steel U-Horseshoe (`편자`) with Nail Holes
    shoe_rows = [
        "..WSSs..sSSs..",
        "..WSds..sSSd..",
        ".WSks....sSSd.",
        ".WSs......sSd.",
        ".WSk......kSd.",
        ".WSs......sSd.",
        "..WSk....kSd..",
        "..sWSs..sSSd..",
        "...sWSSSSSd...",
        "....sSSSSd....",
        ".....dddd.....",
    ]
    sh_map = {
        "W": c("white", 6),
        "S": c("steel", 5),
        "s": c("steel", 4),
        "d": c("steel", 2),
        "k": c("ink", 0),
    }
    cv.stamp(x0 + 3, y0 + 2, shoe_rows, sh_map)

    # Right Pictogram (19x12): Golden Winged Hoof & Crossed Braided Crimson-Tassel Horsewhip!
    wing_whip_rows = [
        "...hWWWWWh.....RR..",
        "..hWWGGGGWh...RRRR.",
        ".hWWGGGhh....kchRR.",
        "..hWWGGWh...kc.....",
        "...dhGGGg..kc......",
        "....dGGGg.kc.......",
        "...hGGGGgkc........",
        "..hGGGGdkc.........",
        "..kSSSSdc.cc.......",
        ".kWSSSSdk..cc......",
        ".ddddddd....rr.....",
    ]
    ww_map = {
        "W": c("white", 6),
        "h": c("orange", 5),
        "G": c("orange", 4),
        "g": c("cha", 5),
        "d": c("cha", 2),
        "c": c("cha", 6),
        "S": c("steel", 5),
        "k": c("ink", 0),
        "R": c("red", 4),
        "r": c("red", 3),
    }
    cv.stamp(x0 + 18, y0 + 2, wing_whip_rows, ww_map)


def build_escort_horse_stables(pal: PaletteBank) -> PixelCanvas:
    """3. mu-f18-bld-escort-horse-stables.png (7x5 = 112x80px)."""
    cv = PixelCanvas(112, 80, pal)
    c = cv.c

    # A. Opaque 2-Tone SE Ground Contact Shadow (`y = 77..79`)
    cv.ground_shadow_band(5, 106, 77, depth=3)

    # B. Broad 3/4 Celadon-Indigo Tiled Gable Roof (`y = 3..30`) + Central Hayloft Dormer
    draw_flying_eave_roof(
        cv,
        rx0=11,
        rx1=100,
        ry0=5,
        ry1=30,
        flare_px=7,
        wing_upturn=3,
        tile_ramp="kawara",
        hip_ramp="rooftile",
        drip_ramp="kawara",
        finial_ramp="orange",
        draw_ridge=True,
        seed=907,
    )
    # Central Forged-Iron Escort Spear Weather-Finial on Ridge (`cx = 55..56`, `y = 0..4`)
    cv.vline(55, 0, 4, c("steel", 5))
    cv.p(55, 0, c("white", 6))
    cv.hline(54, 56, 2, c("orange", 5))
    cv.hline(56, 59, 2, c("red", 4))  # Small red wind pennant on roof finial
    cv.hline(56, 58, 3, c("red", 3))

    # Central 3/4 Hayloft Hoist Dormer Gable (`건초 다락창`, `x = 42..69`, `y = 12..30`)
    draw_front_baosha_gable(
        cv,
        cx=55,
        apex_y=12,
        base_y=30,
        half_w=13,
        trim_ramp="cedar",
        roof_ramp="kawara",
        fill_ramp="wood",
        core_ramp="orange",
    )
    # Open hayloft window (`x = 49..61`, `y = 20..29`) stacked with golden straw bales
    cv.rect(49, 20, 61, 29, c("darkwood", 0))
    cv.frame(49, 20, 61, 29, c("cedar", 4))
    cv.rect(51, 24, 59, 28, c("cha", 6))
    cv.hline(51, 59, 24, c("cha", 7))
    cv.hline(52, 58, 26, c("orange", 4))
    # Protruding timber hoist beam + iron pulley wheel (`x = 54..57`, `y = 16..22`)
    cv.rect(54, 17, 56, 19, c("cedar", 5))
    cv.p(55, 20, c("steel", 5))
    cv.p(55, 21, c("steel", 6))

    # Heavy Timber Eave Beam & Corbels (`y = 31`, clear of signSlot at y=32..47)
    cv.hline(7, 104, 31, c("darkwood", 0))

    # C. Open Timbered Stable Structure (`x = 7..104`, `y = 32..73`)
    cv.rect(7, 32, 104, 73, c("darkwood", 0))

    # Left Stall Interior (`x = 11..35`, `y = 33..72`): Cool Whitewash Back Wall + Hay Manger
    draw_huizhou_whitewash(cv, 11, 33, 35, 52, eave_shadow_rows=3, seed=919)
    # Slatted upper ventilation grill (`x = 14..32`, `y = 35..41`)
    cv.rect(14, 35, 32, 41, c("darkwood", 0))
    for vx in range(15, 32, 2):
        cv.vline(vx, 36, 40, c("cedar", 4))
    # Wall-Mounted Slatted Timber Hay Manger (`건초 여물통`, `x = 12..34`, `y = 43..54`)
    # Overflowing golden straw crown (`y = 42..46`)
    for x in range(13, 34):
        n = _hnoise(x, 43, 929)
        top_y = 42 if n > 140 else 43
        for y in range(top_y, 47):
            cv.p(x, y, c("cha", 7 if (x + y) % 3 == 0 else (6 if y < 45 else 5)))
        if n > 200:
            cv.p(x, 44, c("orange", 4))
    # Slanted wooden manger crib bars (`y = 46..53`)
    cv.hline(12, 34, 46, c("wood", 4))
    cv.hline(12, 34, 53, c("darkwood", 0))
    for x in range(12, 35):
        if (x - 12) % 3 == 0:
            cv.vline(x, 47, 52, c("cedar", 4))
        else:
            cv.vline(x, 47, 52, c("cha", 5 if x % 2 == 0 else 4))
    # Straw-bedded stall floor & half-height timber stall partition gate (`y = 54..66`)
    cv.rect(11, 54, 35, 65, c("wood", 1))
    cv.hline(11, 35, 55, c("cedar", 5))
    cv.hline(11, 35, 56, c("wood", 3))
    for x in range(12, 35):
        cv.vline(x, 57, 63, c("wood", 3 if (x % 3 != 0) else 1))
    # Forged iron stall gate drop-latch
    cv.rect(31, 57, 34, 60, c("steel", 4))
    cv.p(32, 58, c("steel", 6))

    # Right Stall & Escort Tack Bay (`x = 76..100`, `y = 33..72`): Saddles & Horsewhip Rack!
    draw_huizhou_whitewash(cv, 76, 33, 100, 56, eave_shadow_rows=3, seed=937)
    # Lower timber wainscot (`y = 56..71`)
    for y in range(56, 72):
        for x in range(76, 101):
            cv.p(x, y, c("wood", 3 if (x % 4 != 0) else 1))
    cv.hline(76, 100, 56, c("cedar", 4))

    # Two Hung Tooled-Leather Warhorse Saddles (`가죽 안장`, `x = 77..90`, `y = 43..59`)
    for sx in (78, 85):
        # Projecting wooden saddle peg
        cv.hline(sx, sx + 4, 44, c("darkwood", 0))
        # Crimson quilted escort saddlecloth (`주칠 언치`)
        cv.rect(sx - 1, 46, sx + 5, 54, c("red", 3))
        cv.frame(sx - 1, 46, sx + 5, 54, c("red", 0))
        cv.hline(sx, sx + 4, 53, c("orange", 4))  # Gold fringe
        # Sculpted brown saddle-leather seat, cantle & brass pommel (`y = 44..52`)
        cv.rect(sx, 45, sx + 4, 51, c("brick", 3))
        cv.vline(sx + 1, 45, 50, c("brick", 5))
        cv.p(sx + 2, 44, c("orange", 5))  # Brass pommel boss
        cv.p(sx + 2, 51, c("cha", 6))
        # Hanging leather stirrup strap + gleaming steel stirrup iron (`등자`, `y = 54..59`)
        cv.vline(sx + 2, 54, 56, c("darkwood", 1))
        cv.frame(sx + 1, 57, sx + 3, 59, c("steel", 5))
        cv.p(sx + 2, 58, c("ink", 0))

    # Wall-Mounted Horsewhip & Bridle Rack (`마채찍·고삐 걸이`, `x = 91..99`, `y = 38..58`)
    cv.rect(91, 39, 99, 41, c("darkwood", 1))
    cv.hline(91, 99, 39, c("cedar", 4))
    for px in (92, 95, 98):
        cv.p(px, 40, c("orange", 5))
    # Two hanging braided leather horsewhips (`x = 92..93` & `x = 95..96`) with crimson silk tassels!
    for wx, wlen in ((92, 55), (95, 53)):
        cv.vline(wx, 41, 44, c("wood", 2))       # Wrapped grip
        cv.p(wx + 1, 42, c("red", 4))            # Crimson wrist tassel!
        cv.p(wx + 1, 43, c("red", 3))
        for wy in range(45, wlen):
            sway = 1 if wy > 50 else 0
            cv.p(wx + sway, wy, c("cha", 5 if wy % 2 == 0 else 3))
    # Spare iron horseshoe & brass bridle bit hung on right peg (`x = 97..99`, `y = 42..48`)
    cv.frame(97, 42, 99, 45, c("steel", 5))
    cv.p(98, 45, c("ink", 0))
    cv.frame(97, 47, 99, 49, c("orange", 4))

    # Central Open Escort Stable Breezeway (`x = 40..71`, `y = 48..72`, spans dx=2..3)
    cv.rect(40, 48, 71, 72, c("ink", 0))
    # Heavy arched cedar lintel beam (`y = 48..50`) directly beneath signSlot
    cv.rect(40, 48, 71, 50, c("wood", 2))
    cv.hline(40, 71, 48, c("cedar", 4))
    cv.hline(40, 71, 50, c("darkwood", 0))
    # Open swung-back double stable half-doors (`x = 40..45` & `x = 66..71`, `y = 51..71`)
    for gx0, gx1 in ((40, 45), (66, 71)):
        cv.rect(gx0, 51, gx1, 71, c("wood", 3))
        cv.frame(gx0, 51, gx1, 71, c("darkwood", 0))
        cv.vline(gx0 + 2, 52, 70, c("wood", 1))
        for hy in (54, 67):
            cv.hline(gx0 + 1, gx1 - 1, hy, c("steel", 4))
    # Receding flagstone stable aisle + warm interior tack lantern + rear tether bar
    for y in range(62, 72):
        for x in range(46, 66):
            joint = ((x + (y % 2) * 3) % 5 == 0) or (y % 3 == 0)
            cv.p(x, y, c("pavement", 1 if joint else 3))
    # Warm glowing brass lantern hanging deep inside central aisle (`cx = 55`, `y = 52..58`)
    cv.vline(55, 51, 53, c("steel", 3))
    cv.rect(54, 54, 56, 57, c("orange", 4))
    cv.p(55, 55, c("white", 6))
    cv.p(55, 56, c("orange", 5))
    cv.hline(49, 62, 60, c("wood", 3))  # Rear wooden hitching rail

    # 4 Heavy Rosewood Structural Timber Posts (`x = 7..10, 36..39, 72..75, 101..104`)
    for px0 in (7, 36, 72, 101):
        draw_lacquer_pillar(cv, px0, px0 + 3, 32, 72, ramp="wood", with_stone_base=True)
    # Outer eaves escort lanterns (`x = 5` & `x = 106`, strictly outside signSlot!)
    draw_palace_lantern(cv, 5, 33, body_ramp="red", glow_ramp="orange", cap_ramp="darkwood", tassel_ramp="red")
    draw_palace_lantern(cv, 106, 33, body_ramp="red", glow_ramp="orange", cap_ramp="darkwood", tassel_ramp="red")

    # D. Central Pictogram Plaque (`signSlot: dx=2, dy=2, w=3, h=1` -> x = 32..79, y = 32..47)
    # Centered 40x16 plaque spanning pillar-to-pillar (x = 36..75, y = 32..47), 100% inside signSlot!
    _draw_horseshoe_whip_plaque(cv, 36, 32, 75, 47)

    # E. Stone Foundation Curbs (`y = 72..77`), Cobble Horse-Ramp & Foreground Stable Props
    draw_ashlar_plinth(cv, 5, 36, 72, 77, ramp="stone", alt_ramp="pavement", seed=947)
    draw_ashlar_plinth(cv, 75, 106, 72, 77, ramp="stone", alt_ramp="pavement", seed=953)
    # Sloped flagstone warhorse ramp across central entrance (`x = 36..75`, `y = 72..77`)
    cv.rect(36, 72, 75, 77, c("stone", 0))
    for y in range(72, 77):
        tone = 5 if y == 72 else (4 if y < 75 else 3)
        for x in range(38, 74):
            joint = (x - 38) % 6 == 0
            cv.p(x, y, c("stone", tone - 1 if joint else tone))
        cv.p(37, y, c("stone", 6))
        cv.p(74, y, c("stone", 4))

    # Left Foreground (`x = 8..33`, `y = 63..75`): 3/4 Granite & Timber Water Trough (`물구유`)!
    cv.rect(8, 63, 33, 75, c("stone", 0))
    # Carved stone rim surrounding 3/4 top water surface (`y = 64..68`)
    cv.frame(9, 64, 32, 68, c("stone", 5))
    for y in range(65, 68):
        for x in range(10, 32):
            ripple = (x + y * 2) % 7
            if ripple == 0:
                cv.p(x, y, c("white", 6))
            elif ripple in (1, 2):
                cv.p(x, y, c("glass", 6))
            else:
                cv.p(x, y, c("glass", 4 if y == 65 else 5))
    # Chiseled stone front face (`y = 69..74`) + iron drain plug
    for y in range(69, 75):
        for x in range(9, 33):
            joint = (x in (16, 24)) or (y == 72)
            cv.p(x, y, c("stone", 2 if joint else (4 if y < 72 else 3)))
    cv.p(29, 72, c("steel", 4))

    # Right Foreground (`x = 78..104`, `y = 62..75`): Corded Golden Hay Bale & Iron-Hooped Oat Tub!
    # Tied golden fodder bale (`x = 78..91`, `y = 64..74`)
    cv.rect(78, 64, 91, 74, c("cha", 1))
    for y in range(65, 74):
        for x in range(79, 91):
            if x in (82, 87):
                cv.p(x, y, c("red", 3))  # Scarlet hemp binding cords
            elif y <= 66:
                cv.p(x, y, c("cha", 7 if (x + y) % 2 == 0 else 6))
            else:
                cv.p(x, y, c("cha", 5 if (x + y) % 3 != 0 else 4))
    # Iron-hooped wooden oat grain bucket (`x = 93..103`, `y = 63..74`)
    cv.disc(98.0, 65.0, 4.8, 2.0, c("darkwood", 0))
    cv.disc(98.0, 65.0, 3.8, 1.3, c("cha", 7))  # Golden oats heaped inside top
    cv.p(97, 65, c("orange", 5))
    for y in range(66, 75):
        for x in range(93, 104):
            if x in (93, 103) or y == 74:
                cv.p(x, y, c("darkwood", 0))
            elif y in (68, 72):
                cv.p(x, y, c("steel", 5 if x < 99 else 3))  # Iron barrel hoops
            else:
                cv.p(x, y, c("wood", 4 if x < 98 else 2))

    return cv


# ==============================================================================
# Staging, Strict Palette/Alpha Verification & Installation
# ==============================================================================
SPRITE_BUILDERS = [
    ("mu-f18-bld-unorthodox-venom-hall.png", (112, 112), build_unorthodox_venom_hall),
    ("mu-f18-bld-silk-brocade-atelier.png", (96, 96), build_silk_brocade_atelier),
    ("mu-f18-bld-escort-horse-stables.png", (112, 80), build_escort_horse_stables),
]


def verify_canvas_image(
    img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank
) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    colors: set[tuple[int, int, int]] = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                colors.add((r, g, b))
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "unique_colors": len(colors),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate F46 Murim-Wuxia Hero Buildings B (3 sprites)"
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Locked murim-wuxia.json palette path",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination pieces directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST visual QA previews",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    ogv2_allowed = load_palette(args.palette)

    summary = []
    with tempfile.TemporaryDirectory(prefix="ogv2_f46_murim_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[tuple[Path, tuple[int, int]]] = []

        for fname, expected_sz, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            stats = verify_canvas_image(canvas.img, expected_sz, pal)
            if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
                raise RuntimeError(f"In-memory validation failed for {fname}: {stats}")

            staged_path = stage_dir / fname
            canvas.save(staged_path)

            rep = verify_sprite(staged_path, ogv2_allowed, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(f"objectgen_v2 verify_sprite failed for {fname}: {rep.errors}")

            staged_files.append((staged_path, expected_sz))
            summary.append({"file": fname, **stats})

        args.out_dir.mkdir(parents=True, exist_ok=True)
        if args.preview_dir is not None:
            args.preview_dir.mkdir(parents=True, exist_ok=True)

        for staged_path, expected_sz in staged_files:
            shutil.copy2(staged_path, args.out_dir / staged_path.name)
            if args.preview_dir is not None:
                im = Image.open(staged_path).convert("RGBA")
                up = im.resize(
                    (expected_sz[0] * 4, expected_sz[1] * 4),
                    Image.Resampling.NEAREST,
                )
                up.save(args.preview_dir / staged_path.name, format="PNG")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
