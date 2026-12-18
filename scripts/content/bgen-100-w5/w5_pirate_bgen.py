#!/usr/bin/env python3
"""Wave-5 Pirate Isles Modular Building Kit (`pirate-isles-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 Caribbean pirate & colonial-fortress architectural parts
strictly locked to `harness/building-gen/palettes/pirate-isles.json` (`pv=0, av=0, pb=0`)
and assembles 5 L/XL landmarks across 5 distinct topologies:
  1. `pi-bgen-colonial-governor-bastion` (`terrace_acropolis`, XL 16x11)
  2. `pi-bgen-buccaneer-tavern-arcade` (`arcade_hall`, L 14x9)
  3. `pi-bgen-shipyard-rigging-skybridge` (`skybridge_twin`, L 14x10)
  4. `pi-bgen-admirals-lighthouse-keep` (`asymmetric_tower_l`, L 12x10)
  5. `pi-bgen-smuggler-trade-courtyard` (`courtyard_u`, L 14x9)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import load_and_assemble_kit
from building_gen.pack import build_modular_store_pack
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette
from building_gen.sheet import render_qa_sheets

PALETTE_REL = "../../../harness/building-gen/palettes/pirate-isles.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "pirate-isles.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "pirate-isles" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
KIT_JSON = OUT_ROOT / "kit.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `pirate-isles.json`."""

    def __init__(self, tw: int, th: int, pal: LoadedPalette) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * TILE_SIZE
        self.h = th * TILE_SIZE
        self.pal = pal
        self.r = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def disc(self, cx: float, cy: float, rx: float, ry: float, rgb: RGB) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Surface Shaders (Spanish Terracotta, Ship-Hull Teak, Coral Limestone)
# ---------------------------------------------------------------------------


def colonial_terracotta_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 13) -> RGB:
    """Spanish colonial barrel-clay roof tiles (`rooftile`, `brick`, `aka` — zero dark0 wallpaper)."""
    rt = cv.r["rooftile"]
    br = cv.r["brick"]
    ak = cv.r["aka"]
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 2
    sx = (x + stag) % 4
    h = _h2((x + stag) // 4, row, seed)

    if tone > 0:  # Sunlit West slope
        if cy == 3 or sx == 3:
            return rt[3] if cy < 3 else br[3]
        if cy == 0 and sx in (0, 1):
            return rt[6] if h % 4 == 0 else rt[5]
        return rt[5] if sx in (0, 1) else rt[4]
    if tone < 0:  # Shaded East slope
        if cy == 3 or sx == 3:
            return br[1]
        return br[4] if (cy == 0 and sx == 0) else (br[3] if sx in (0, 1) else br[2])

    # Front slope — curved Spanish barrel channels every 4px
    if sx == 3:
        return br[2] if cy < 3 else br[1]
    if cy == 3:
        return rt[3] if sx == 1 else br[2]
    sun = (h % 5 == 0)
    weathered = (h % 7 == 0)
    if sx in (0, 1):
        if cy == 0:
            return rt[6] if sun else (ak[5] if weathered else rt[5])
        return rt[5] if not weathered else ak[4]
    return rt[4] if cy == 0 else br[4]


def ship_teak_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 29) -> RGB:
    """Weathered carvel-built ship-hull teak & pitched driftwood planks."""
    ch = cv.r["cha"]
    wd = cv.r["wood"]
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 4
    bx = (x + stag) % 8
    h = _h2((x + stag) // 8, row, seed)
    if cy == 3 or bx == 7:
        return ch[2] if tone >= 0 else ch[1]
    if tone > 0:
        return ch[6] if cy == 0 else (ch[5] if h % 2 == 0 else wd[6])
    if tone < 0:
        return ch[3] if cy == 0 else ch[2]
    return ch[5] if cy == 0 else (ch[4] if h % 3 else wd[4])


def coral_stucco_px(cv: Canvas, x: int, y: int, seed: int = 41) -> RGB:
    """Sun-bleached Caribbean limewash plaster with subtle coral-stone peek-through."""
    cr = cv.r["cream"]
    yl = cv.r["yellow"]
    kn = cv.r["kinari"]
    h = _h2(x // 3, y // 3, seed)
    if h % 19 == 0:
        return yl[3] if (x + y) % 2 == 0 else yl[4]  # exposed warm coral patch
    if h % 7 == 0:
        return kn[4]
    return cr[5] if y < 14 else (cr[4] if (x + y) % 5 else kn[3])


def coral_ashlar_px(cv: Canvas, x: int, y: int, seed: int = 47) -> RGB:
    """Dressed golden-buff coral limestone ashlar masonry."""
    yl = cv.r["yellow"]
    cr = cv.r["cream"]
    ms = cv.r["moss"]
    row = y // 5
    cy = y % 5
    stag = (row % 2) * 4
    bx = (x + stag) % 8
    h = _h2((x + stag) // 8, row, seed)
    if cy == 4 or bx == 7:
        return yl[1] if y < 18 else ms[1]
    if cy == 0:
        return cr[5] if h % 3 == 0 else yl[4]
    if y >= 18 and h % 6 == 0:
        return ms[2]  # subtle sea-moss tide kiss near lower course
    return yl[3] if h % 2 == 0 else cr[3]


def paint_wet_tide_plinth(cv: Canvas, x0: int, x1: int, h: int) -> None:
    """Dark wet sea-basalt & tide-line barnacle plinth (`botLum ~ 44 <= 95` for P8)."""
    st = cv.r["stone"]
    ms = cv.r["moss"]
    as_r = cv.r["asphalt"]
    cv.hline(x0, x1, h - 6, cv.r["yellow"][2])
    cv.hline(x0, x1, h - 5, st[2])
    for y in range(h - 4, h - 1):
        for x in range(x0, x1 + 1):
            joint = ((x + (y % 2) * 4) % 7 == 0)
            if joint:
                col = st[0]
            elif y == h - 4 and x % 5 == 2:
                col = ms[2]  # sea-moss fleck
            else:
                col = st[2] if y == h - 4 else st[1]
            cv.px(x, y, col)
    cv.hline(x0, x1, h - 1, as_r[0])


# ---------------------------------------------------------------------------
# Part Builders (30 Parts)
# ---------------------------------------------------------------------------


def make_roof_and_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    rt, br, ch, wd, st = (
        pal.ramps["rooftile"],
        pal.ramps["brick"],
        pal.ramps["cha"],
        pal.ramps["wood"],
        pal.ramps["stone"],
    )

    # 1. pi_roof_terra_l (2x3 = 32x48, hip_34 >= 26px side eave)
    cv_l = Canvas(2, 3, pal)
    for y in range(4, 48):
        x_left = max(0, 12 - y)
        hip_x = min(30, 8 + (y - 4) // 2)
        for x in range(x_left, 32):
            if x < hip_x:
                col = colonial_terracotta_px(cv_l, x, y, tone=1, seed=11)
            elif x == hip_x:
                col = rt[6] if y % 3 else rt[5]
            elif x == hip_x + 1:
                col = br[2]
            else:
                col = colonial_terracotta_px(cv_l, x, y, tone=0, seed=11)
            if x == x_left:
                col = br[1]
            cv_l.px(x, y, col)
    cv_l.hline(9, 31, 4, rt[6])
    cv_l.hline(9, 31, 5, rt[4])
    cv_l.hline(0, 31, 45, ch[4])
    cv_l.hline(0, 31, 46, ch[2])
    cv_l.hline(0, 31, 47, wd[1])
    out.append(({
        "id": "pi_roof_terra_l",
        "name": "카리브 스페인풍 테라코타 우진각지붕 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_l.to_image()))

    # 2 & 3. pi_roof_terra_mA & pi_roof_terra_mB (driftwood-patched buccaneer variant)
    for var in ("A", "B"):
        cv_m = Canvas(1, 3, pal)
        for y in range(4, 48):
            for x in range(16):
                cv_m.px(x, y, colonial_terracotta_px(cv_m, x, y, tone=0, seed=17 if var == "A" else 31))
        cv_m.hline(0, 15, 4, rt[6])
        cv_m.hline(0, 15, 5, rt[4])
        if var == "B":
            # Driftwood ship-plank roof dormer / attic hatch (`x=3..12, y=18..34`)
            for py in range(20, 34):
                for px in range(3, 13):
                    cv_m.px(px, py, ship_teak_px(cv_m, px, py, tone=0))
            cv_m.rect(2, 18, 13, 20, ch[5])
            cv_m.rect(5, 23, 10, 30, pal.ramps["orange"][4])
            cv_m.vline(7, 23, 30, wd[1])
            cv_m.hline(5, 10, 26, wd[1])
        cv_m.hline(0, 15, 45, ch[4])
        cv_m.hline(0, 15, 46, ch[2])
        cv_m.hline(0, 15, 47, wd[1])
        out.append(({
            "id": f"pi_roof_terra_m{var}",
            "name": f"카리브 테라코타 지붕 중앙 {var}",
            "role": "roof_mid",
            "w": 1,
            "h": 3,
        }, cv_m.to_image()))

    # 4. pi_roof_terra_r (2x3 = 32x48, hip_34 >= 26px side eave)
    cv_r = Canvas(2, 3, pal)
    for y in range(4, 48):
        x_right = min(31, 19 + y)
        hip_x = max(1, 23 - (y - 4) // 2)
        for x in range(0, x_right + 1):
            if x > hip_x:
                col = colonial_terracotta_px(cv_r, x, y, tone=-1, seed=19)
            elif x == hip_x:
                col = rt[4]
            elif x == hip_x - 1:
                col = br[2]
            else:
                col = colonial_terracotta_px(cv_r, x, y, tone=0, seed=19)
            if x == x_right:
                col = br[1]
            cv_r.px(x, y, col)
    cv_r.hline(0, 22, 4, rt[6])
    cv_r.hline(0, 22, 5, rt[4])
    cv_r.hline(0, 31, 45, ch[4])
    cv_r.hline(0, 31, 46, ch[2])
    cv_r.hline(0, 31, 47, wd[1])
    out.append(({
        "id": "pi_roof_terra_r",
        "name": "카리브 스페인풍 테라코타 우진각지붕 우측",
        "role": "roof_right",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_r.to_image()))

    # 5. pi_gable_valley_4w (4x2 = 64x32): Ship-keel & terracotta '^' valley join (P4 top-left sunlit)
    cv_v = Canvas(4, 2, pal)
    for y in range(32):
        half_span = min(30, 3 + int(y * 1.6))
        xl = max(2, 32 - half_span)
        xr = min(61, 31 + half_span)
        for x in range(xl, xr + 1):
            if x in (31, 32):
                col = ch[6] if x == 31 else ch[4]
            elif x in (xl, xr):
                col = ch[5] if x == xl else ch[2]
            elif x < 31:
                col = ship_teak_px(cv_v, x + y // 2, y, tone=1, seed=53)
            else:
                col = ship_teak_px(cv_v, x - y // 2, y, tone=-1, seed=53)
            cv_v.px(x, y, col)
    out.append(({
        "id": "pi_gable_valley_4w",
        "name": "해적 선체목재 4칸 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 4,
        "h": 2,
    }, cv_v.to_image()))

    # 6. pi_gable_slope_4w (4x1 = 64x16): P3b 0 vertical mismatch, P4 top-left sunlit
    cv_s = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(2, 62):
            if x in (31, 32):
                col = ch[6] if x == 31 else ch[4]
            elif x in (2, 3):
                col = wd[1] if x == 2 else ch[5]
            elif x in (60, 61):
                col = ch[2] if x == 60 else wd[1]
            elif x < 31:
                col = ship_teak_px(cv_s, x + y // 2, y, tone=1, seed=57)
            else:
                col = ship_teak_px(cv_s, x - y // 2, y, tone=-1, seed=57)
            cv_s.px(x, y, col)
    out.append(({
        "id": "pi_gable_slope_4w",
        "name": "해적 선체목재 4칸 박공 사면",
        "role": "gable_slope",
        "w": 4,
        "h": 1,
    }, cv_s.to_image()))

    # 7. pi_gable_hull_4w (4x2 = 64x32): Inverted ship-prow timber gable with helm wheel & crimson bunting
    cv_f = Canvas(4, 2, pal)
    rd = pal.ramps["red"]
    yl = pal.ramps["yellow"]
    for y in range(32):
        ridge_half = min(30, 4 + int(y * 1.15))
        for x in range(2, 62):
            dist = abs(x - 31.5)
            if dist <= ridge_half - 4:
                col = ship_teak_px(cv_f, x, y, tone=0, seed=61)
            elif dist <= ridge_half:
                col = ch[6] if x < 32 else ch[3]
            else:
                col = colonial_terracotta_px(cv_f, x, y, tone=1 if x < 32 else -1, seed=61)
            if x in (2, 61):
                col = wd[1]
            cv_f.px(x, y, col)
    # Teak tie-beam + crimson canvas scallops along bottom of gable
    cv_f.rect(2, 27, 61, 31, ch[3])
    cv_f.hline(3, 60, 27, ch[6])
    for x in range(4, 60):
        if (x % 6) in (1, 2, 3, 4):
            cv_f.px(x, 30, rd[3] if x % 2 == 0 else rd[4])
    cv_f.hline(2, 61, 31, wd[1])
    # Ship's Wooden Helm Wheel & Brass Hub in center tympanum (cx=31.5, cy=17, r=7.5)
    cv_f.disc(31.5, 17, 7.5, 7.5, ch[5])
    cv_f.disc(31.5, 17, 5.2, 5.2, wd[1])
    cv_f.vline(31, 9, 25, ch[6])
    cv_f.hline(23, 40, 17, ch[6])
    for d in range(-5, 6):
        cv_f.px(31 + d, 17 + d, ch[5])
        cv_f.px(31 + d, 17 - d, ch[5])
    cv_f.disc(31.5, 17, 2.2, 2.2, yl[4])
    # Bowsprit figurehead spike at apex
    cv_f.rect(30, 0, 33, 5, ch[6])
    cv_f.vline(31, 0, 4, yl[4])
    out.append(({
        "id": "pi_gable_hull_4w",
        "name": "해적 선체목재·조타륜 4칸 박공 정면",
        "role": "gable_front",
        "w": 4,
        "h": 2,
    }, cv_f.to_image()))

    # 7b. pi_gable_valley_3w (3x2 = 48x32): Compact 3-tile ship-teak '^' valley join
    cv_v3 = Canvas(3, 2, pal)
    for y in range(32):
        half_span = min(22, 2 + int(y * 1.25))
        xl = max(2, 24 - half_span)
        xr = min(45, 23 + half_span)
        for x in range(xl, xr + 1):
            if x in (23, 24):
                col = ch[6] if x == 23 else ch[4]
            elif x in (xl, xr):
                col = ch[5] if x == xl else ch[2]
            elif x < 23:
                col = ship_teak_px(cv_v3, x + y // 2, y, tone=1, seed=63)
            else:
                col = ship_teak_px(cv_v3, x - y // 2, y, tone=-1, seed=63)
            cv_v3.px(x, y, col)
    out.append(({
        "id": "pi_gable_valley_3w",
        "name": "해적 선체목재 3칸 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 3,
        "h": 2,
    }, cv_v3.to_image()))

    # 7c. pi_gable_prow_3w (3x2 = 48x32): Compact 3-tile inverted ship-prow timber & compass-star gable
    cv_f3 = Canvas(3, 2, pal)
    for y in range(32):
        ridge_half = min(22, 3 + int(y * 0.9))
        for x in range(2, 46):
            dist = abs(x - 23.5)
            if dist <= ridge_half - 4:
                col = ship_teak_px(cv_f3, x, y, tone=0, seed=65)
            elif dist <= ridge_half:
                col = ch[6] if x < 24 else ch[3]
            else:
                col = colonial_terracotta_px(cv_f3, x, y, tone=1 if x < 24 else -1, seed=65)
            if x in (2, 45):
                col = wd[1]
            cv_f3.px(x, y, col)
    cv_f3.rect(2, 27, 45, 31, ch[3])
    cv_f3.hline(3, 44, 27, ch[6])
    cv_f3.hline(2, 45, 31, wd[1])
    cv_f3.disc(23.5, 17, 5.5, 5.5, ch[5])
    cv_f3.disc(23.5, 17, 3.6, 3.6, yl[4])
    cv_f3.vline(23, 12, 22, ch[6])
    cv_f3.hline(18, 29, 17, ch[6])
    cv_f3.vline(23, 0, 4, yl[4])
    out.append(({
        "id": "pi_gable_prow_3w",
        "name": "해적 선체목재·나침반 3칸 박공 정면",
        "role": "gable_front",
        "w": 3,
        "h": 2,
    }, cv_f3.to_image()))

    return out


def make_wall_and_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl, ch, wd, st = pal.ramps["yellow"], pal.ramps["cha"], pal.ramps["wood"], pal.ramps["stone"]

    # 8-11. 2F Stucco & Teak-Timber Walls: l, mA, mB (ship-plank bay), r
    for tag, role, x0, x1 in (
        ("l", "wall_left", 2, 15),
        ("mA", "wall_mid", 0, 15),
        ("mB", "wall_mid", 0, 15),
        ("r", "wall_right", 0, 13),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(32):
            for x in range(x0, x1 + 1):
                if tag == "mB":
                    cv.px(x, y, ship_teak_px(cv, x, y, tone=0, seed=67))
                else:
                    cv.px(x, y, coral_stucco_px(cv, x, y, seed=63 + len(tag)))
        if tag == "l":
            # Coral-limestone corner quoins
            for y in range(32):
                q_w = 5 if (y // 6) % 2 == 0 else 3
                cv.hline(2, 2 + q_w, y, yl[4] if y % 6 == 0 else yl[3])
                cv.px(2, y, wd[1])
        elif tag == "r":
            for y in range(32):
                q_w = 5 if (y // 6) % 2 == 0 else 3
                cv.hline(13 - q_w, 13, y, yl[3] if y % 6 != 5 else yl[1])
                cv.px(13, y, wd[1])
        elif tag == "mB":
            # Coiled hemp rope & brass porthole on ship-plank bay
            cv.vline(0, 0, 31, ch[2])
            cv.vline(15, 0, 31, ch[2])
            cv.disc(7.5, 14.5, 4.5, 4.5, yl[4])
            cv.disc(7.5, 14.5, 2.8, 2.8, pal.ramps["glass"][4])
        out.append(({
            "id": f"pi_wall_stucco_{tag}",
            "name": f"카리브 회반죽·티크 2층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
        }, cv.to_image()))

    # 12-14. 1F Coral-Limestone Grounded Plinth Walls: l, mA, r (grounded: True)
    for tag, role, x0, x1 in (
        ("l", "wall_left", 2, 15),
        ("mA", "wall_mid", 0, 15),
        ("r", "wall_right", 0, 13),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 26):
            for x in range(x0, x1 + 1):
                cv.px(x, y, coral_ashlar_px(cv, x, y, seed=73))
        if tag == "l":
            cv.vline(2, 0, 25, st[1])
        elif tag == "r":
            cv.vline(13, 0, 25, st[1])
        paint_wet_tide_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"pi_wall_coral1f_{tag}",
            "name": f"산호 석회암·해조류 암석기단 1층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 15-17. Rope-Lashed Teak & Iron Spike Cornice Band: l, m, r (1x1)
    st_r = pal.ramps["straw"]
    for tag, role, x0, x1 in (
        ("l", "band_left", 2, 15),
        ("m", "band_mid", 0, 15),
        ("r", "band_right", 0, 13),
    ):
        cv = Canvas(1, 1, pal)
        for x in range(x0, x1 + 1):
            cv.px(x, 0, yl[4])
            cv.px(x, 1, yl[2])
            cv.px(x, 2, ch[6])
            for y in range(3, 10):
                cv.px(x, y, ch[4] if y < 7 else ch[3])
            # Lashed hemp rope bindings every 6px
            if x % 6 in (2, 3):
                cv.vline(x, 2, 10, st_r[4] if x % 2 == 0 else st_r[3])
            cv.px(x, 10, ch[1])
            cv.px(x, 11, wd[1])
            for y in range(12, 16):
                cv.px(x, y, coral_ashlar_px(cv, x, y, seed=79))
        if tag == "l":
            cv.vline(2, 0, 15, wd[1])
        elif tag == "r":
            cv.vline(13, 0, 15, wd[1])
        out.append(({
            "id": f"pi_band_teak_{tag}",
            "name": f"해적 밧줄결속 티크 대들보 띠 ({tag})",
            "role": role,
            "w": 1,
            "h": 1,
        }, cv.to_image()))

    return out


def make_openings_bastion_skybridge(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tl = pal.ramps["teal"]
    yl = pal.ramps["yellow"]
    cr = pal.ramps["cream"]
    ch = pal.ramps["cha"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]
    fw = pal.ramps["floorwood"]
    st = pal.ramps["stone"]
    steel = pal.ramps["steel"]
    og = pal.ramps["orange"]
    rd = pal.ramps["red"]
    straw = pal.ramps["straw"]

    # 18. pi_win_turquoise_shutter (2x2 = 32x32): Arched colonial window + Caribbean turquoise louvers
    cv_w = Canvas(2, 2, pal)
    # Central arched window (x=9..22, y=4..25) + flanking open turquoise louvered shutters (x=3..8, x=23..28)
    cv_w.disc(15.5, 9, 7.5, 5.5, yl[4])
    cv_w.rect(8, 9, 23, 25, yl[4])
    cv_w.disc(15.5, 9.5, 5.5, 4.0, dw[1])
    cv_w.rect(10, 9, 21, 24, dw[1])
    for py in range(8, 24):
        for px in range(10, 22):
            if py < 10 and ((px - 15.5) / 5.2) ** 2 + ((py - 9.5) / 3.8) ** 2 > 1.0:
                continue
            cv_w.px(px, py, og[4] if py > 13 else og[5])
    cv_w.vline(15, 6, 24, ch[4])
    cv_w.hline(10, 21, 15, ch[4])
    for sx0 in (3, 22):
        cv_w.rect(sx0, 8, sx0 + 5, 24, tl[3])
        for ly in range(10, 24, 2):
            cv_w.hline(sx0 + 1, sx0 + 4, ly, tl[4])
            cv_w.hline(sx0 + 1, sx0 + 4, ly + 1, tl[1])
    # Coral sill + tropical planter ledge
    cv_w.rect(2, 25, 29, 27, cr[5])
    cv_w.hline(2, 29, 28, yl[2])
    out.append(({
        "id": "pi_win_turquoise_shutter",
        "name": "카리브 청록 루버덧창 아치 창문",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_w.to_image()))

    # 19. pi_portal_anchor_arch (4x3 = 64x48, grand_portal, grounded: True, 2px outer margin safe)
    cv_gp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(2, 62):
            cv_gp.px(x, y, coral_ashlar_px(cv_gp, x, y, seed=83))
    # Spanish Baroque / Buccaneer rusticated coral arch surround
    cv_gp.rect(5, 3, 58, 7, cr[5])
    cv_gp.hline(5, 58, 7, yl[2])
    cv_gp.disc(31.5, 22, 17.5, 14.0, cr[5])
    cv_gp.disc(31.5, 22, 14.5, 11.5, ch[3])
    cv_gp.disc(31.5, 22, 12.5, 9.8, dw[1])
    cv_gp.rect(19, 22, 44, 44, dw[1])
    # Sunburst fanlight + heavy iron-studded ship-timber double doors
    for rx_off in (-8, -4, 0, 4, 8):
        cv_gp.vline(31 + rx_off, 14, 22, og[4])
    cv_gp.hline(18, 45, 22, ch[5])
    cv_gp.rect(20, 23, 43, 44, ch[4])
    cv_gp.vline(31, 23, 44, dw[0])
    cv_gp.vline(32, 23, 44, ch[6])
    for sy_stud in range(26, 42, 4):
        for sx_stud in (23, 28, 35, 40):
            cv_gp.px(sx_stud, sy_stud, steel[5])
    # Hanging brass ship lanterns + NON-TEXT IRON ANCHOR PICTOGRAM SIGNBOARD (`x=46..60, y=8..20`)!
    cv_gp.rect(9, 17, 13, 23, og[5])
    cv_gp.hline(8, 14, 16, steel[1])
    # Driftwood signboard plaque with crisp Anchor silhouette (`⚓`) at dx=3 (`x=47..60, y=8..19`)
    cv_gp.rect(47, 8, 60, 19, ch[2])
    cv_gp.rect(48, 9, 59, 18, yl[4])
    # Anchor icon: top ring (53..54, 10), vertical shank (53..54, 11..16), cross stock (51..56, 12), curved flukes (50..57, 15..17)
    cv_gp.rect(53, 10, 54, 16, steel[0])
    cv_gp.hline(51, 56, 12, steel[0])
    cv_gp.hline(51, 56, 16, steel[0])
    cv_gp.px(50, 15, steel[0])
    cv_gp.px(57, 15, steel[0])
    # Grounded wet-tide side plinths + sunlit coral threshold sill (C6 safe!)
    paint_wet_tide_plinth(cv_gp, 2, 18, 48)
    paint_wet_tide_plinth(cv_gp, 45, 61, 48)
    cv_gp.rect(19, 44, 44, 45, cr[5])
    cv_gp.rect(19, 46, 44, 47, yl[2])
    out.append(({
        "id": "pi_portal_anchor_arch",
        "name": "해적 닻 픽토그램 현판·산호석 대아치 정문",
        "role": "grand_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_gp.to_image()))

    # 20. pi_arcade_rum_hammock (4x2 = 64x32, arcade_bay, grounded: True, 2px outer margin safe)
    cv_ac = Canvas(4, 2, pal)
    cv_ac.rect(2, 0, 61, 26, dw[1])
    # Receding 3/4 teak veranda floorboards (y=19..26)
    for y in range(19, 27):
        for x in range(2, 62):
            cv_ac.px(x, y, fw[3] if (x + y) % 5 != 0 else fw[1])
    # Left bay (`x=8..27`): Two 3/4 Oak Rum Barrels exposing elliptical top lids + iron hoops!
    for bx in (10, 19):
        cv_ac.rect(bx, 15, bx + 6, 23, ch[4])
        cv_ac.hline(bx, bx + 6, 17, steel[2])
        cv_ac.hline(bx, bx + 6, 21, steel[2])
        cv_ac.disc(bx + 3, 15, 3.2, 1.8, ch[6])  # 3/4 top lid!
    # Right bay (`x=36..55`): Slung canvas sailor hammock (`◡` curve) + warm hanging lantern
    cv_ac.rect(44, 6, 46, 9, og[5])
    for hx in range(36, 56):
        sag = int(3.5 * math.sin(math.pi * (hx - 36) / 19.0))
        cv_ac.px(hx, 13 + sag, straw[5])
        cv_ac.px(hx, 14 + sag, rd[4] if (hx // 3) % 2 == 0 else straw[4])
    # Heavy chamfered teak veranda posts + diagonal knee-braces
    cv_ac.rect(2, 0, 61, 4, ch[4])
    cv_ac.hline(2, 61, 0, ch[6])
    for px0, px1 in ((2, 7), (29, 34), (56, 61)):
        cv_ac.rect(px0, 4, px1, 25, ch[3])
        cv_ac.vline(px0 + 1, 4, 25, ch[5])
        for k in range(1, 5):
            if px1 + k <= 61:
                cv_ac.px(px1 + k, 4 + k, ch[4])
            if px0 - k >= 2:
                cv_ac.px(px0 - k, 4 + k, ch[4])
    paint_wet_tide_plinth(cv_ac, 2, 61, 32)
    out.append(({
        "id": "pi_arcade_rum_hammock",
        "name": "해적 1층 오크통·해먹 개방 목조 아케이드",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_ac.to_image()))

    # 21. pi_skybridge_rigging_4w (4x3 = 64x48, skybridge: bottom row >= 44px clear!)
    cv_sb = Canvas(4, 3, pal)
    # Timber A-frame hoist gallows on bridge rail (`x=19..44, y=0..5`) + overhead pulley block & cargo hook
    cv_sb.rect(18, 0, 45, 2, ch[5])
    cv_sb.hline(18, 45, 0, ch[6])
    cv_sb.rect(19, 2, 21, 5, ch[4])
    cv_sb.rect(42, 2, 44, 5, ch[4])
    cv_sb.disc(31.5, 5, 2.5, 2.5, steel[4])
    cv_sb.vline(31, 2, 10, straw[4])
    # 3/4 Teak plank deck (y=10..15) + hemp-rope X-netting guardrail (y=4..12)
    cv_sb.hline(0, 63, 4, ch[6])
    for x in range(0, 64):
        rx = x % 8
        cv_sb.px(x, 5 + rx // 2, straw[4])
        cv_sb.px(x, 9 - rx // 2, straw[3])
        if rx == 0:
            cv_sb.vline(x, 4, 13, ch[4])
    for y in range(10, 16):
        for x in range(0, 64):
            cv_sb.px(x, y, fw[4] if y < 13 else ch[3])
    cv_sb.rect(0, 16, 63, 19, ch[2])
    # Hanging pulley rope & iron shipwright hook below deck center (`x=30..33, y=20..27`)
    cv_sb.vline(31, 20, 24, straw[4])
    cv_sb.rect(30, 24, 33, 26, steel[4])
    cv_sb.px(30, 27, steel[5])
    cv_sb.px(31, 27, steel[4])
    # Diagonal timber knee-struts at outer ends x=0..7 & x=56..63 -> center 48px 100% open slipway!
    for y in range(20, 48):
        w_p = max(5, 15 - (y - 20) // 2)
        cv_sb.hline(0, w_p - 1, y, ch[3])
        cv_sb.px(w_p - 1, y, ch[5])
        cv_sb.hline(64 - w_p, 63, y, ch[2])
    out.append(({
        "id": "pi_skybridge_rigging_4w",
        "name": "조선소 도르래·밧줄 목재 구름다리",
        "role": "skybridge",
        "w": 4,
        "h": 3,
    }, cv_sb.to_image()))

    # 22. pi_bastion_cannon_2w (2x2 = 32x32, wall_fence, grounded: True)
    cv_bs = Canvas(2, 2, pal)
    # 3/4 Crenellated coral-limestone parapet with cannon embrasure notch (`x=11..20, y=0..8`)
    for y in range(0, 26):
        for x in range(0, 32):
            if y < 6 and 11 <= x <= 20:
                cv_bs.px(x, y, st[1])  # embrasure recess
            else:
                cv_bs.px(x, y, coral_ashlar_px(cv_bs, x, y, seed=89))
    cv_bs.hline(0, 10, 0, cr[5])
    cv_bs.hline(21, 31, 0, cr[5])
    # Protruding black cast-iron naval cannon barrel & red gun-carriage cheeks in embrasure!
    cv_bs.rect(12, 3, 19, 7, rd[2])
    cv_bs.rect(13, 2, 18, 12, steel[1])
    cv_bs.vline(14, 2, 12, steel[4])
    cv_bs.disc(15.5, 12, 3.0, 2.0, steel[0])  # cannon muzzle opening!
    paint_wet_tide_plinth(cv_bs, 0, 31, 32)
    out.append(({
        "id": "pi_bastion_cannon_2w",
        "name": "포안 함포가 배치된 산호석 요새 성벽 축대 2w",
        "role": "wall_fence",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_bs.to_image()))

    # 23 & 24. Fortress Grand Stair (4x2) & Overbite Coral Step (2x2) — C6 safe + P8 grounded
    for wid, pid, nm in (
        (4, "pi_stair_fortress_4w", "산호석 총독부 광폭 대계단 4w"),
        (2, "pi_stair_coral_2w", "산호석 오버바이트 현관 계단 2w"),
    ):
        cv_st = Canvas(wid, 2, pal)
        w_px = wid * 16
        y_start = 0 if wid == 4 else 8
        steps = 6 if wid == 4 else 4
        step_h = (30 - y_start) // steps
        for si in range(steps):
            sy0 = y_start + si * step_h
            sy1 = sy0 + step_h - 1
            cv_st.rect(4, sy0, w_px - 5, sy0 + max(1, step_h - 2), cr[5] if si < 2 else yl[4])
            cv_st.rect(4, sy1, w_px - 5, sy1, yl[2] if si < steps - 1 else st[2])
        # Flanking battered coral-stone balustrades
        for y in range(y_start, 32):
            cv_st.rect(0, y, 4, y, cr[4] if y < 14 else yl[3])
            cv_st.rect(w_px - 5, y, w_px - 1, y, yl[3] if y < 14 else yl[2])
        cv_st.hline(0, w_px - 1, 30, st[2])
        cv_st.hline(0, w_px - 1, 31, st[1])
        out.append(({
            "id": pid,
            "name": nm,
            "role": "terrace_stair",
            "w": wid,
            "h": 2,
            "grounded": True,
        }, cv_st.to_image()))

    # 24b. pi_canopy_rum_veranda (4x3 = 64x48, canopy_portal, grounded: True): Sailcloth & teak rum distillery canopy
    cv_cp = Canvas(4, 3, pal)
    for y in range(0, 15):
        inset = max(0, (12 - y) // 3)
        for x in range(inset, 64 - inset):
            stripe = (x // 6) % 2
            col = (rd[4] if y < 9 else rd[3]) if stripe == 0 else (cr[5] if y < 9 else straw[4])
            if x in (inset, 63 - inset) or x % 12 == 0:
                col = ch[5]
            cv_cp.px(x, y, col)
    cv_cp.hline(0, 63, 15, ch[5])
    for x in range(0, 64):
        if (x % 6) in (1, 2, 3, 4):
            cv_cp.px(x, 16, rd[3] if (x // 6) % 2 == 0 else straw[4])
            cv_cp.px(x, 17, yl[4])
    for y in range(18, 42):
        for x in range(2, 62):
            cv_cp.px(x, y, coral_ashlar_px(cv_cp, x, y, seed=91))
    # Copper rum alembic pot-still showcase on left (`x=7..16, y=24..39`) & heavy teak tavern door (`x=22..41, y=22..42`)
    cv_cp.disc(11.5, 33, 4.2, 4.5, og[4])
    cv_cp.rect(10, 25, 13, 30, og[5])
    cv_cp.hline(12, 16, 26, yl[4])
    cv_cp.rect(22, 22, 41, 42, ch[4])
    cv_cp.vline(31, 22, 42, dw[0])
    cv_cp.vline(32, 22, 42, ch[6])
    cv_cp.rect(25, 25, 29, 32, og[4])
    cv_cp.rect(34, 25, 38, 32, og[4])
    # Non-text driftwood rum-jug emblem signboard at dx=3 (`x=47..60, y=19..26`)
    cv_cp.rect(47, 19, 60, 26, ch[2])
    cv_cp.rect(48, 20, 59, 25, yl[4])
    cv_cp.disc(53.5, 23, 2.5, 2.0, rd[3])
    # Walkable teak veranda deck (`y=41..44`) + C6-safe sunlit coral threshold (`x=20..43, y=45..47`)
    for y in range(41, 45):
        for x in range(2, 62):
            cv_cp.px(x, y, fw[4] if x % 4 else fw[2])
    paint_wet_tide_plinth(cv_cp, 2, 19, 48)
    paint_wet_tide_plinth(cv_cp, 44, 61, 48)
    cv_cp.rect(20, 45, 43, 45, yl[3])
    cv_cp.rect(20, 46, 43, 47, yl[2])
    out.append(({
        "id": "pi_canopy_rum_veranda",
        "name": "해적 범포 차양·구리 증류기 베란다 현관",
        "role": "canopy_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_cp.to_image()))

    # 24c. pi_col_teak_3h (1x3 = 16x48, porch_column — P10 unbroken >=42px, C5 y=0..43!)
    cv_col = Canvas(1, 3, pal)
    cv_col.hline(3, 12, 0, ch[6])
    cv_col.rect(4, 1, 11, 4, straw[4])
    for y in range(5, 39):
        cv_col.px(5, y, wd[1])
        cv_col.px(6, y, ch[6])
        cv_col.px(7, y, ch[5])
        cv_col.px(8, y, ch[4])
        cv_col.px(9, y, ch[3])
        cv_col.px(10, y, wd[1])
        if y in (14, 27):
            cv_col.hline(5, 10, y, straw[4])
    cv_col.rect(4, 39, 11, 40, yl[4])
    cv_col.rect(3, 41, 12, 43, cr[4])
    cv_col.hline(3, 12, 43, st[2])
    out.append(({
        "id": "pi_col_teak_3h",
        "name": "밧줄결속 선박 마스트 티크 통기둥 3h",
        "role": "porch_column",
        "w": 1,
        "h": 3,
        "minShaftPx": 42,
    }, cv_col.to_image()))

    # 24d. pi_arcade_wharf_market (4x2 = 64x32, arcade_bay, grounded: True): Wharf fish-market & cannon-forge bay
    cv_wm = Canvas(4, 2, pal)
    cv_wm.rect(2, 0, 61, 26, dw[1])
    for y in range(19, 27):
        for x in range(2, 62):
            cv_wm.px(x, y, fw[3] if (x + y) % 4 else fw[1])
    # Left bay (`x=9..26`): 3/4 Wharf Fish/Cargo Display Table with turquoise catch & brass scales
    cv_wm.rect(9, 15, 25, 18, cr[5])
    cv_wm.rect(11, 16, 16, 17, tl[4])
    cv_wm.rect(18, 16, 23, 17, tl[3])
    cv_wm.rect(10, 19, 24, 23, ch[3])
    # Right bay (`x=36..54`): 3/4 Gunsmith Iron Anvil, glowing forge coal & stacked iron cannonballs
    cv_wm.rect(37, 16, 44, 22, steel[2])
    cv_wm.hline(36, 45, 16, steel[5])
    cv_wm.rect(47, 17, 53, 23, st[2])
    cv_wm.rect(48, 15, 52, 17, og[5])
    # Heavy teak beams & knee-braces
    cv_wm.rect(2, 0, 61, 4, ch[4])
    cv_wm.hline(2, 61, 0, ch[6])
    for px0, px1 in ((2, 7), (29, 34), (56, 61)):
        cv_wm.rect(px0, 4, px1, 25, ch[3])
        cv_wm.vline(px0 + 1, 4, 25, ch[5])
        for k in range(1, 5):
            if px1 + k <= 61:
                cv_wm.px(px1 + k, 4 + k, ch[4])
            if px0 - k >= 2:
                cv_wm.px(px0 - k, 4 + k, ch[4])
    paint_wet_tide_plinth(cv_wm, 2, 61, 32)
    out.append(({
        "id": "pi_arcade_wharf_market",
        "name": "해적 부두 어시장·대장간 개방 목조 아케이드",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_wm.to_image()))

    return out


def make_lighthouse_belfry_props(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    rd = pal.ramps["red"]
    cr = pal.ramps["cream"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    tl = pal.ramps["teal"]
    steel = pal.ramps["steel"]
    st = pal.ramps["stone"]
    ch = pal.ramps["cha"]
    wd = pal.ramps["wood"]
    fol = pal.ramps["foliage"]

    # 25. pi_tower_lighthouse_top (4x4 = 64x64, tower_top, projection="radial_34")
    #     Overhanging gallery xl=4..xr=59 (w_crown=56px) at y=28..34 over striped cylinder x=10..53 (w_shaft=44px, sag=29px!)
    cv_lt = Canvas(4, 4, pal)
    # Verdigris-copper weathervane + 3/4 elliptical cupola dome (y=1..17)
    cv_lt.vline(31, 0, 5, yl[5])
    cv_lt.hline(28, 35, 2, yl[4])
    for x in range(14, 50):
        nx = (x - 31.5) / 18.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        yt = int(round(15 - 10.0 * ell))
        yb = int(round(14 + 4.0 * ell))
        for y in range(yt, yb + 1):
            cv_lt.px(x, y, tl[4] if nx < -0.1 else (tl[3] if nx < 0.35 else tl[1]))
    # Blazing Fresnel Glass Beacon Lantern (`x=15..48, y=15..29`)
    for y in range(15, 30):
        for x in range(15, 49):
            dist = abs(x - 31.5)
            if x in (15, 23, 31, 40, 48):
                col = steel[2]
            elif dist < 6 and 18 <= y <= 26:
                col = cr[6]
            elif dist < 11:
                col = og[5] if (x + y) % 3 else yl[5]
            else:
                col = og[4]
            cv_lt.px(x, y, col)
    # Overhanging 360-deg Railed Iron Watch-Gallery (`xl=4..xr=59`, curving down to y=38 at center!)
    for x in range(4, 60):
        nx = (x - 31.5) / 28.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rail = int(round(25 + 6.0 * ell))
        y_deck = int(round(29 + 7.0 * ell))
        if x % 3 == 0 or x in (4, 59):
            cv_lt.vline(x, y_rail, y_deck, steel[3] if nx < 0.2 else steel[1])
        cv_lt.px(x, y_rail, steel[5] if nx < 0.1 else steel[3])
        cv_lt.vline(x, y_deck, y_deck + 3, st[4] if nx < 0 else st[2])
        cv_lt.px(x, y_deck + 4, st[1])
    # Narrower Red-and-White Striped Cylindrical Drum below gallery (`x=10..53, y=35..63`)
    for x in range(10, 54):
        nx = (x - 31.5) / 22.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_start = int(round(34 + 7.0 * ell))
        for y in range(y_start, 64):
            band_y = y - int(round(4.5 * ell))
            is_red = ((band_y // 9) % 2 == 0)
            if x in (10, 53):
                col = st[1]
            elif is_red:
                col = rd[4] if nx < -0.2 else (rd[3] if nx < 0.3 else rd[1])
            else:
                col = cr[6] if nx < -0.2 else (cr[4] if nx < 0.3 else cr[2])
            cv_lt.px(x, y, col)
    out.append(({
        "id": "pi_tower_lighthouse_top",
        "name": "해군 암초 등대 3/4 화로·붉은줄무늬 상부탑",
        "role": "tower_top",
        "w": 4,
        "h": 4,
        "projection": "radial_34",
    }, cv_lt.to_image()))

    # 26. pi_shaft_lighthouse_4w (4x2 = 64x32, tower_shaft: x=10..53 striped cylinder)
    cv_ls = Canvas(4, 2, pal)
    for x in range(10, 54):
        nx = (x - 31.5) / 22.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        for y in range(32):
            band_y = y - int(round(4.5 * ell))
            is_red = ((band_y // 10) % 2 == 1)
            if x in (10, 53):
                col = st[1]
            elif is_red:
                col = rd[4] if nx < -0.2 else (rd[3] if nx < 0.3 else rd[1])
            else:
                col = cr[6] if nx < -0.2 else (cr[4] if nx < 0.3 else cr[2])
            cv_ls.px(x, y, col)
    # Curved brass porthole window on cylinder front (`cx=31.5, cy=16`)
    cv_ls.disc(31.5, 17, 5.2, 5.5, yl[4])
    cv_ls.disc(31.5, 17, 3.5, 3.8, og[5])
    cv_ls.vline(31, 13, 21, ch[2])
    out.append(({
        "id": "pi_shaft_lighthouse_4w",
        "name": "등대 붉은·흰 줄무늬 3/4 원통 탑신 4w",
        "role": "tower_shaft",
        "w": 4,
        "h": 2,
    }, cv_ls.to_image()))

    # 27. pi_base_lighthouse_4w (4x2 = 64x32, tower_base, radial_34, grounded: True)
    cv_lb = Canvas(4, 2, pal)
    for x in range(6, 58):
        nx_wide = (x - 31.5) / 26.0
        ell_w = math.sqrt(max(0.0, 1.0 - nx_wide * nx_wide))
        y_bot = int(round(21 + 10.5 * ell_w))  # y_bot=21 at x=6,57 -> y_bot=31 at center (sag=10px!)
        y_top = 0 if (10 <= x <= 53) else int(round(12 * (abs(x - 31.5) - 21.5) / 4.5))
        for y in range(max(0, y_top), min(32, y_bot + 1)):
            cy_curv = y - int(round(4.0 * ell_w))
            joint = (cy_curv % 5 == 0) or (((x + (cy_curv // 5) * 4) % 8) == 0)
            if y >= y_bot - 3:
                col = st[1] if y < y_bot else pal.ramps["asphalt"][0]
            elif nx_wide > 0.25:
                col = st[1] if joint else (yl[1] if nx_wide > 0.55 else yl[2])
            else:
                col = yl[1] if joint else (cr[4] if nx_wide < -0.2 else yl[3])
            if x in (6, 57):
                col = st[1]
            cv_lb.px(x, y, col)
    out.append(({
        "id": "pi_base_lighthouse_4w",
        "name": "등대 암초 산호석 3/4 타원(◡) 기단 4w",
        "role": "tower_base",
        "w": 4,
        "h": 2,
        "projection": "radial_34",
        "minEllipseSagPx": 8,
        "minEllipseRatio": 0.30,
        "grounded": True,
    }, cv_lb.to_image()))

    # 28. pi_crown_governor_belfry (4x3 = 64x48, crown, pavilion_34, minSideEavePx=10)
    cv_bf = Canvas(4, 3, pal)
    cv_bf.vline(31, 0, 5, yl[5])
    cv_bf.hline(29, 34, 2, yl[4])
    for y in range(5, 28):
        half_w = 6 + int((y - 5) * 18 / 10) if y < 15 else 24  # uxl=8..uxr=55 (48px), 13px vertical side eave!
        xl, xr = 32 - half_w, 31 + half_w
        hip_l = max(xl + 2, 24 - (y - 5) // 2)
        hip_r = min(xr - 2, 39 + (y - 5) // 2)
        for x in range(xl, xr + 1):
            if x < hip_l:
                col = colonial_terracotta_px(cv_bf, x, y, tone=1, seed=101)
            elif x > hip_r:
                col = colonial_terracotta_px(cv_bf, x, y, tone=-1, seed=101)
            else:
                col = colonial_terracotta_px(cv_bf, x, y, tone=0, seed=101)
            cv_bf.px(x, y, col)
    cv_bf.hline(8, 55, 27, ch[3])
    # Narrower whitewashed arched belfry lantern (`x=14..49`, w_shaft=36px -> 48-36=12px >= 8px overhang!)
    cv_bf.rect(14, 28, 49, 45, cr[5])
    cv_bf.rect(14, 43, 49, 46, yl[3])
    for ax0 in (20, 34):
        cv_bf.rect(ax0, 31, ax0 + 9, 42, wd[1])
        # Golden bronze mission bell inside arch
        cv_bf.disc(ax0 + 4.5, 36, 3.0, 3.5, og[4])
        cv_bf.hline(ax0 + 2, ax0 + 7, 38, yl[5])
    out.append(({
        "id": "pi_crown_governor_belfry",
        "name": "스페인 총독관 테라코타 사모 종루 큐폴라",
        "role": "crown",
        "w": 4,
        "h": 3,
        "projection": "pavilion_34",
        "minSideEavePx": 10,
    }, cv_bf.to_image()))

    # 29. pi_chimney_coral_pot (2x2 = 32x32, chimney_topdown — P9 maxL>=95 & minL<=50 in upper 12px)
    cv_ch = Canvas(2, 2, pal)
    for sx0 in (4, 17):
        cv_ch.rect(sx0, 2, sx0 + 10, 9, cr[6])        # bright coral rim L > 220 >= 95
        cv_ch.rect(sx0 + 1, 3, sx0 + 9, 8, pal.ramps["rooftile"][5])
        cv_ch.rect(sx0 + 3, 4, sx0 + 7, 7, wd[0])     # dark soot flue L ~ 24 <= 50
        for y in range(10, 32):
            for x in range(sx0 + 1, sx0 + 10):
                cv_ch.px(x, y, coral_ashlar_px(cv_ch, x, y, seed=107))
    out.append(({
        "id": "pi_chimney_coral_pot",
        "name": "카리브 산호석 쌍둥이 화덕 굴뚝",
        "role": "chimney_topdown",
        "w": 2,
        "h": 2,
    }, cv_ch.to_image()))

    # 30. pi_addon_palm_chest (2x2 = 32x32, prop_addon, grounded: True — Palm Tree + Open Gold Treasure Chest!)
    cv_pc = Canvas(2, 2, pal)
    # Curved coconut palm trunk (`x=8..13, y=10..28`) + radiating tropical emerald fronds (`y=1..14`)
    for y in range(10, 29):
        tx = 9 + int(2.0 * math.sin((y - 10) * 0.22))
        cv_pc.rect(tx, y, tx + 3, y, ch[5] if y % 3 else ch[3])
    for ang_deg, length in ((-155, 10), (-125, 11), (-75, 9), (-35, 12), (5, 11), (35, 9)):
        rad = math.radians(ang_deg)
        for step in range(1, length + 1):
            fx = int(round(11 + math.cos(rad) * step))
            fy = int(round(9 + math.sin(rad) * step * 0.75 + (step * step) * 0.04))
            cv_pc.rect(fx, fy, fx + 1, fy + 1, fol[5] if step < 6 else fol[3])
    # Coconuts under crown
    cv_pc.disc(10.5, 10.5, 2.0, 1.8, ch[2])
    # Open Pirate Treasure Chest (`x=15..29, y=17..29`) brimming with gleaming gold doubloons!
    cv_pc.rect(15, 17, 29, 20, ch[3])                 # raised 3/4 chest lid
    cv_pc.hline(15, 29, 17, yl[4])
    cv_pc.rect(16, 20, 28, 22, og[5])                 # sparkling gold coins!
    cv_pc.hline(17, 27, 20, cr[6])
    cv_pc.rect(15, 22, 29, 29, ch[4])                 # chest body + iron straps
    for ix in (16, 22, 28):
        cv_pc.vline(ix, 22, 29, yl[4])
    paint_wet_tide_plinth(cv_pc, 5, 30, 32)
    out.append(({
        "id": "pi_addon_palm_chest",
        "name": "야자수·황금 보물상자 중정 조경",
        "role": "prop_addon",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_pc.to_image()))

    return out


# ---------------------------------------------------------------------------
# 5 Pirate Isles Multi-Topology Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    terra_mids = ["pi_roof_terra_mA", "pi_roof_terra_mB"]
    stucco_mids = ["pi_wall_stucco_mA", "pi_wall_stucco_mB"]

    # 1. pi-bgen-colonial-governor-bastion (terrace_acropolis, xlarge, 16x11 = 176)
    c1_stamps: list[dict[str, Any]] = [
        # Governor's Mansion Terracotta Roof (x=1..14, y=1..3) + Spanish Bell-Cupola (x=6, y=0)
        {"macro": "ridge_span", "x": 1, "y": 1, "w": 14, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"part": "pi_crown_governor_belfry", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 14, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mA"], "right": "pi_wall_stucco_r"},
        {"part": "pi_win_turquoise_shutter", "x": 2, "y": 4},
        {"part": "pi_win_turquoise_shutter", "x": 12, "y": 4},
        {"macro": "band_span", "x": 1, "y": 6, "w": 14, "left": "pi_band_teak_l", "mids": ["pi_band_teak_m"], "right": "pi_band_teak_r"},
        {"macro": "wall_span", "x": 1, "y": 7, "w": 14, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_arcade_rum_hammock", "x": 1, "y": 7},
        {"part": "pi_arcade_rum_hammock", "x": 11, "y": 7},
        {"part": "pi_portal_anchor_arch", "x": 6, "y": 6},
        # Full 16w Crenellated Cannon-Embrasure Sea-Bastion Rampart (y=9..10) + 4w Grand Fortress Stair (x=6..9)
        {"part": "pi_bastion_cannon_2w", "x": 0, "y": 9},
        {"part": "pi_bastion_cannon_2w", "x": 2, "y": 9},
        {"part": "pi_bastion_cannon_2w", "x": 4, "y": 9},
        {"part": "pi_bastion_cannon_2w", "x": 10, "y": 9},
        {"part": "pi_bastion_cannon_2w", "x": 12, "y": 9},
        {"part": "pi_bastion_cannon_2w", "x": 14, "y": 9},
        {"part": "pi_stair_fortress_4w", "x": 6, "y": 9},
    ]

    # 2. pi-bgen-buccaneer-tavern-arcade (arcade_hall, large, 14x9 = 126)
    c2_stamps: list[dict[str, Any]] = [
        {"part": "pi_chimney_coral_pot", "x": 2, "y": 0},
        {"part": "pi_chimney_coral_pot", "x": 10, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "pi_wall_stucco_l", "mids": stucco_mids, "right": "pi_wall_stucco_r"},
        {"part": "pi_win_turquoise_shutter", "x": 1, "y": 4},
        {"part": "pi_win_turquoise_shutter", "x": 11, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 14, "left": "pi_band_teak_l", "mids": ["pi_band_teak_m"], "right": "pi_band_teak_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        # 1F Open Rum-Barrel & Sailor-Hammock Wooden Veranda Arcades
        {"part": "pi_arcade_rum_hammock", "x": 0, "y": 6},
        {"part": "pi_arcade_rum_hammock", "x": 10, "y": 6},
        # Central Forward-Stepping Ship-Hull Timber Gable + Anchor Signboard Portal (`凸` to y=8)
        {"macro": "gable_wing", "x": 5, "y": 2, "valley": "pi_gable_valley_4w", "slope": "pi_gable_slope_4w", "slopeRows": 0, "front": "pi_gable_hull_4w"},
        {"part": "pi_portal_anchor_arch", "x": 5, "y": 6},
    ]

    # 3. pi-bgen-shipyard-rigging-skybridge (skybridge_twin, large, 14x10 = 140)
    c3_stamps: list[dict[str, Any]] = [
        # Left 4w Sail-Loft & Shipwright Workshop (x=0..3, y=0..9 — 100% centered portal!)
        {"part": "pi_chimney_coral_pot", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 4, "left": "pi_roof_terra_l", "mids": ["pi_roof_terra_mB"], "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 4, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mB"], "right": "pi_wall_stucco_r"},
        {"part": "pi_win_turquoise_shutter", "x": 1, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "pi_band_teak_l", "mids": ["pi_band_teak_m"], "right": "pi_band_teak_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_portal_anchor_arch", "x": 0, "y": 7},
        # 2F Pulley-Hoist & Rope-Netting Shipyard Skybridge over 4-tile slipway (x=4..7)
        {"part": "pi_skybridge_rigging_4w", "x": 4, "y": 4},
        # Right 6w Mast-Rigging & Careening Dockhouse (x=8..13, y=2..9)
        {"macro": "ridge_span", "x": 8, "y": 2, "w": 6, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 8, "y": 5, "w": 6, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mB"], "right": "pi_wall_stucco_r"},
        {"part": "pi_win_turquoise_shutter", "x": 10, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 6, "left": "pi_band_teak_l", "mids": ["pi_band_teak_m"], "right": "pi_band_teak_r"},
        {"macro": "wall_span", "x": 8, "y": 8, "w": 6, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_arcade_rum_hammock", "x": 9, "y": 8},
    ]

    # 4. pi-bgen-admirals-lighthouse-keep (asymmetric_tower_l, large, 12x10 = 120)
    c4_stamps: list[dict[str, Any]] = [
        # Coral-Stone Naval Chart-House Keep (x=0..8, y=1..8 — extends behind rounded lighthouse left edge at x=8!)
        {"part": "pi_chimney_coral_pot", "x": 1, "y": 1},
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 9, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 9, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mA"], "right": "pi_wall_stucco_mA"},
        {"part": "pi_win_turquoise_shutter", "x": 1, "y": 5},
        {"part": "pi_win_turquoise_shutter", "x": 6, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 9, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_mA"},
        {"part": "pi_portal_anchor_arch", "x": 2, "y": 6},
        {"part": "pi_stair_coral_2w", "x": 3, "y": 8},
        # Right 5-Storey Crimson-and-White Striped Cylindrical Lighthouse Beacon Tower (x=8..11, y=0..9)
        {"part": "pi_base_lighthouse_4w", "x": 8, "y": 8},
        {"part": "pi_shaft_lighthouse_4w", "x": 8, "y": 6},
        {"part": "pi_shaft_lighthouse_4w", "x": 8, "y": 4},
        {"part": "pi_tower_lighthouse_top", "x": 8, "y": 0},
    ]

    # 5. pi-bgen-smuggler-trade-courtyard (courtyard_u, large, 14x10 = 140 — deep 6x3 open courtyard >=14%!)
    c5_stamps: list[dict[str, Any]] = [
        # North Stucco Counting-House Main Wing (x=0..13, y=0..6)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 14, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 14, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mA"], "right": "pi_wall_stucco_r"},
        {"part": "pi_win_turquoise_shutter", "x": 4, "y": 3},
        {"part": "pi_win_turquoise_shutter", "x": 8, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 14, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_portal_anchor_arch", "x": 5, "y": 4},
        {"part": "pi_stair_coral_2w", "x": 6, "y": 6},
        # West & East 4w Contraband Gable Wings projecting to y=9 (x=0..3 & x=10..13, y=1..9)
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "pi_gable_valley_4w", "slope": "pi_gable_slope_4w", "slopeRows": 3, "front": "pi_gable_hull_4w"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_arcade_rum_hammock", "x": 0, "y": 8},
        {"macro": "gable_wing", "x": 10, "y": 1, "valley": "pi_gable_valley_4w", "slope": "pi_gable_slope_4w", "slopeRows": 3, "front": "pi_gable_hull_4w"},
        {"macro": "wall_span", "x": 10, "y": 8, "w": 4, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_win_turquoise_shutter", "x": 11, "y": 8},
        # Courtyard Coconut Palm & Open Gold Treasure Chest (`x=4..5, y=8..9`)!
        {"part": "pi_addon_palm_chest", "x": 4, "y": 8},
    ]

    # 6. pi-bgen-cannon-gunsmith-foundry (arcade_hall, medium, 9x7 = 63)
    c6_stamps: list[dict[str, Any]] = [
        {"part": "pi_chimney_coral_pot", "x": 6, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        # Right 1F Open Gunsmith Forge & Anvil Timber Arcade (x=5..8, y=4..5)
        {"part": "pi_arcade_wharf_market", "x": 5, "y": 4},
        # Left Forward-Stepping Ship-Hull Timber Gable + Anchor Portal (`凸` stepping +1 tile south to y=6)
        {"part": "pi_gable_valley_4w", "x": 1, "y": 1},
        {"part": "pi_gable_hull_4w", "x": 1, "y": 2},
        {"part": "pi_portal_anchor_arch", "x": 1, "y": 4},
    ]

    # 7. pi-bgen-cartographer-compass-shop (asymmetric_tower_l, medium, 8x7 = 56)
    c7_stamps: list[dict[str, Any]] = [
        # Left 5w Coral-Stucco Chart & Sextant Shop (x=0..4, y=1..5 — extends behind rounded beacon left margin at x=4)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "pi_roof_terra_l", "mids": ["pi_roof_terra_mB"], "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_mA"},
        {"part": "pi_portal_anchor_arch", "x": 0, "y": 3},
        {"part": "pi_stair_coral_2w", "x": 1, "y": 5},
        # Right 4w Navigation Beacon & Compass Observatory Tower stepping +1 tile south (x=4..7, y=0..6)
        {"part": "pi_base_lighthouse_4w", "x": 4, "y": 5},
        {"part": "pi_shaft_lighthouse_4w", "x": 4, "y": 3},
        {"part": "pi_tower_lighthouse_top", "x": 4, "y": 0},
    ]

    # 8. pi-bgen-rum-distillery-cellar (canopy_annex, medium, 9x7 = 63)
    c8_stamps: list[dict[str, Any]] = [
        # Left 6w 2-Storey Sugarcane Rum Distillery Main Block (x=0..5, y=0..5)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "pi_wall_stucco_l", "mids": stucco_mids, "right": "pi_wall_stucco_mA"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_mA"},
        # Projecting Sailcloth Canopy + Full-Height Teak Mast Columns (P10+C5) + Coral Stair (C6)
        {"part": "pi_canopy_rum_veranda", "x": 1, "y": 3},
        {"part": "pi_col_teak_3h", "x": 1, "y": 3},
        {"part": "pi_col_teak_3h", "x": 4, "y": 3},
        {"part": "pi_stair_coral_2w", "x": 2, "y": 5},
        # Stepped-down Right Oak-Barrel Aging Veranda Cellar Annex (x=6..8, y=1..5)
        {"part": "pi_roof_terra_mB", "x": 6, "y": 1},
        {"part": "pi_roof_terra_r", "x": 7, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 4, "w": 4, "left": "pi_wall_coral1f_mA", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_arcade_rum_hammock", "x": 5, "y": 4},
    ]

    # 9. pi-bgen-sailmaker-rigging-loft (cruciform_portico, medium, 8x7 = 56)
    c9_stamps: list[dict[str, Any]] = [
        {"part": "pi_chimney_coral_pot", "x": 3, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_win_turquoise_shutter", "x": 0, "y": 4},
        {"part": "pi_win_turquoise_shutter", "x": 6, "y": 4},
        # Central South-Projecting Ship-Hull Rigging Loft Portico (`凸` stepping +1 tile south to y=6)
        {"part": "pi_gable_valley_4w", "x": 2, "y": 1},
        {"part": "pi_gable_hull_4w", "x": 2, "y": 2},
        {"part": "pi_portal_anchor_arch", "x": 2, "y": 4},
    ]

    # 10. pi-bgen-harbor-fishmarket-wharf (arcade_hall, large, 10x8 = 80)
    c10_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"part": "pi_crown_governor_belfry", "x": 1, "y": 0},
        {"macro": "band_span", "x": 0, "y": 4, "w": 10, "left": "pi_band_teak_l", "mids": ["pi_band_teak_m"], "right": "pi_band_teak_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 10, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        # Left 1F Open Tropical Catch & Wharf Market Arcade (x=1..4, y=5..6)
        {"part": "pi_arcade_wharf_market", "x": 1, "y": 5},
        # Right Forward-Stepping Harbor Auction Hall Entrance (x=5..8, stepping +1 tile south to y=7)
        {"macro": "gable_wing", "x": 5, "y": 1, "valley": "pi_gable_valley_4w", "slope": "pi_gable_slope_4w", "slopeRows": 0, "front": "pi_gable_hull_4w"},
        {"part": "pi_portal_anchor_arch", "x": 5, "y": 5},
    ]

    # 11. pi-bgen-buccaneer-boarding-inn (courtyard_u, large, 10x8 = 80)
    c11_stamps: list[dict[str, Any]] = [
        # North Stucco Sailor Boarding-House Main Block (x=0..9, y=0..5)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 10, "left": "pi_roof_terra_l", "mids": terra_mids, "right": "pi_roof_terra_r"},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 10, "left": "pi_wall_stucco_l", "mids": stucco_mids, "right": "pi_wall_stucco_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_portal_anchor_arch", "x": 3, "y": 3},
        {"part": "pi_stair_coral_2w", "x": 4, "y": 5},
        # West 3w Cabin Wing projecting to y=7 (x=0..2, y=1..7)
        {"part": "pi_gable_valley_3w", "x": 0, "y": 1},
        {"part": "pi_gable_prow_3w", "x": 0, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 3, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mB"], "right": "pi_wall_stucco_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_win_turquoise_shutter", "x": 0, "y": 6},
        # East 3w Cabin Wing projecting to y=7 (x=7..9, y=1..7)
        {"part": "pi_gable_valley_3w", "x": 7, "y": 1},
        {"part": "pi_gable_prow_3w", "x": 7, "y": 3},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 3, "left": "pi_wall_stucco_l", "mids": ["pi_wall_stucco_mB"], "right": "pi_wall_stucco_r"},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "pi_wall_coral1f_l", "mids": ["pi_wall_coral1f_mA"], "right": "pi_wall_coral1f_r"},
        {"part": "pi_win_turquoise_shutter", "x": 7, "y": 6},
    ]

    return [
        {
            "id": "pi-bgen-colonial-governor-bastion",
            "name": "총독부 산호석 해안 요새",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "해안 총독부",
                "en": "GOVERNOR FORT",
                "ja": "海岸総督砦",
                "zh": "海岸总督堡",
            },
            "tags": ["pirate-isles", "colonial", "bastion", "fortress", "governor"],
            "description": "함포 포안이 뚫린 산호 석회암 요새 성벽 축대와 중앙 광폭 대계단 위에 스페인풍 테라코타 지붕·사모 종루 총독관을 얹은 카리브 해안 요새.",
            "stamps": c1_stamps,
        },
        {
            "id": "pi-bgen-buccaneer-tavern-arcade",
            "name": "해적 선술집·럼주 창고 베란다",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 14,
            "h": 9,
            "door": {"dx": 6, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "해적 선술집",
                "en": "BUCCANEER INN",
                "ja": "海賊酒場",
                "zh": "海盗酒馆",
            },
            "tags": ["pirate-isles", "tavern", "rum", "arcade", "buccaneer"],
            "description": "1층 오크 럼주통과 선원 해먹이 걸린 개방 목조 베란다 아케이드 중앙으로 조타륜 선체목재 박공과 닻 픽토그램 현판 대문이 돌출된 해적 선술집.",
            "stamps": c2_stamps,
        },
        {
            "id": "pi-bgen-shipyard-rigging-skybridge",
            "name": "조선소 도르래 크레인 쌍둥이 독",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "해적 조선소",
                "en": "SHIPYARD DOCK",
                "ja": "海賊造船所",
                "zh": "海盗造船厂",
            },
            "passableCells": [
                [4, 6], [5, 6], [6, 6], [7, 6],
                [4, 7], [5, 7], [6, 7], [7, 7],
                [4, 8], [5, 8], [6, 8], [7, 8],
                [4, 9], [5, 9], [6, 9], [7, 9],
            ],
            "tags": ["pirate-isles", "shipyard", "dock", "skybridge", "rigging"],
            "description": "좌측 범포·선체 공방과 우측 삭구 창고 사이 선박 진수로 위를 도르래 크레인과 밧줄 그물 난간 목재 구름다리로 연결한 쌍둥이 조선소.",
            "stamps": c3_stamps,
        },
        {
            "id": "pi-bgen-admirals-lighthouse-keep",
            "name": "등대지기의 암초 해군 관측소",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 3, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "암초 등대관측소",
                "en": "LIGHTHOUSE KEEP",
                "ja": "暗礁灯台観測所",
                "zh": "暗礁灯塔观测所",
            },
            "tags": ["pirate-isles", "lighthouse", "admiral", "observatory", "tower"],
            "description": "산호석 해군 해도실 본채 우측에 3/4 타원 암초 기단과 붉은·흰 줄무늬 원통 탑신, 프레넬 화로 전망대를 갖춘 5층 등대탑을 결합한 관측소.",
            "stamps": c4_stamps,
        },
        {
            "id": "pi-bgen-smuggler-trade-courtyard",
            "name": "자유항 밀수상 상관 중정",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "자유항 밀수상관",
                "en": "SMUGGLER POST",
                "ja": "自由港密輸商館",
                "zh": "自由港走私商馆",
            },
            "passableCells": [
                [4, 7], [5, 7], [8, 7], [9, 7],
                [6, 8], [7, 8], [8, 8], [9, 8],
                [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "tags": ["pirate-isles", "smuggler", "trading-post", "courtyard", "treasure"],
            "description": "회반죽 아치 북측 본관과 좌·우 선체목재 박공 회랑이 야자수와 황금 보물상자가 놓인 자유항 거래 중정을 ㄷ자로 감싸는 밀수상 상관.",
            "stamps": c5_stamps,
        },
        {
            "id": "pi-bgen-cannon-gunsmith-foundry",
            "name": "해적 화포·머스킷 대장간",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "화포 대장간",
                "en": "GUNSMITH",
                "ja": "海賊砲鍛冶",
                "zh": "火炮铁匠铺",
            },
            "tags": ["pirate-isles", "gunsmith", "cannon", "foundry", "blacksmith"],
            "description": "산호석 쌍둥이 화덕 굴뚝과 1층 모루·포탄 개방 주조 아케이드 좌측으로 조타륜 선체목재 박공 현관이 남향 돌출된 해적 화포·머스킷 대장간.",
            "stamps": c6_stamps,
        },
        {
            "id": "pi-bgen-cartographer-compass-shop",
            "name": "해도·나침반 항해술 상점",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "항해 해도상",
                "en": "CHART SHOP",
                "ja": "海図羅針盤店",
                "zh": "海图罗盘铺",
            },
            "tags": ["pirate-isles", "cartographer", "compass", "shop", "navigation"],
            "description": "산호석 해도 상점 본채 우측에 3/4 타원 암초 기단과 붉은·흰 줄무늬 원통 등대 관측탑이 남향 돌출 결합된 항해술·나침반 상점.",
            "stamps": c7_stamps,
        },
        {
            "id": "pi-bgen-rum-distillery-cellar",
            "name": "사탕수수 럼주 증류 양조장",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "럼주 양조장",
                "en": "RUM CELLAR",
                "ja": "ラム蒸留所",
                "zh": "朗姆酿酒坊",
            },
            "tags": ["pirate-isles", "rum", "distillery", "cellar", "brewery"],
            "description": "붉은 줄무늬 범포 차양과 구리 증류기 현관, 밧줄 결속 선박 마스트 통기둥 본관 우측에 오크통 숙성 베란다 별관을 덧붙인 럼주 양조장.",
            "stamps": c8_stamps,
        },
        {
            "id": "pi-bgen-sailmaker-rigging-loft",
            "name": "돛천·밧줄 선구 공방",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "범포 선구점",
                "en": "SAILMAKER",
                "ja": "帆布船具工房",
                "zh": "帆布船具坊",
            },
            "tags": ["pirate-isles", "sailmaker", "rigging", "chandlery", "workshop"],
            "description": "청록 루버 덧창 테라코타 본채 중앙으로 조타륜 선체목재 박공과 닻 현판 석조 대문이 凸자로 돌출된 항구 돛천·밧줄 선구 공방.",
            "stamps": c9_stamps,
        },
        {
            "id": "pi-bgen-harbor-fishmarket-wharf",
            "name": "열대 항구 어시장 경매장",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "항구 어시장",
                "en": "FISH MARKET",
                "ja": "港湾魚市場",
                "zh": "海港鱼市场",
            },
            "tags": ["pirate-isles", "fishmarket", "wharf", "market", "harbor"],
            "description": "경매 종루 큐폴라가 얹힌 좌측 개방 목조 어획물 매대 아케이드와 우측 남향 돌출 경매장 선체 박공 대문을 결합한 열대 항구 어시장.",
            "stamps": c10_stamps,
        },
        {
            "id": "pi-bgen-buccaneer-boarding-inn",
            "name": "산호석 항해사 하숙 여관",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "항해사 여관",
                "en": "SAILOR INN",
                "ja": "航海士宿屋",
                "zh": "航海士客栈",
            },
            "passableCells": [
                [3, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "tags": ["pirate-isles", "inn", "boarding-house", "sailor", "courtyard"],
            "description": "산호 석회암·회반죽 본관과 좌·우 3칸 나침반 선체 박공 객실동이 청록 덧창과 현관 계단 앞 마당을 ㄷ자로 감싸는 항해사 하숙 여관.",
            "stamps": c11_stamps,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_roof_and_gable_parts(pal))
    authored.extend(make_wall_and_band_parts(pal))
    authored.extend(make_openings_bastion_skybridge(pal))
    authored.extend(make_lighthouse_belfry_props(pal))

    assert 24 <= len(authored) <= 36, f"Expected 24..36 parts, got {len(authored)}"

    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        im.save(PARTS_DIR / fname, format="PNG", optimize=True)
        parts_manifest.append({**pdef, "file": fname})

    kit_doc = {
        "kitId": "pirate-isles-bgen-v1",
        "title": "대항해 해적 군도(pirate_isles) 조립형 중·대형(M·L·XL) 11종 시공 건축 키트 v1",
        "summary": "산호 석회암 요새·스페인풍 테라코타·선체 티크·붉은줄무늬 등대 조립 부품 35종 및 랜드마크·항구 상점 11종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["pirate-isles", "caribbean", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    KIT_JSON.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(KIT_JSON, write_assembled=True)
    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    render_qa_sheets(spec, part_images, compounds, OUT_ROOT / "qa")
    stats = build_modular_store_pack(KIT_JSON, OUT_ROOT / "dist-pack")
    print(
        f"[OK] pirate-isles-bgen-v1: {len(part_images)} parts, {len(compounds)} compounds, "
        f"dedup saved {stats['dedupSavingsPct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
