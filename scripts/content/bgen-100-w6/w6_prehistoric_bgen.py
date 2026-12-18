#!/usr/bin/env python3
"""Wave-6 Prehistoric Modular Building Kit (`prehistoric-bgen-v1`).

Authors 28 primal 16px-grid 3/4 megalithic, mammoth-ivory & volcanic obsidian parts
strictly locked to `harness/building-gen/palettes/prehistoric.json` (`pv=0, av=0, pb=0`)
and assembles 5 multi-topology L/XL prehistoric landmarks in `tiledata/prehistoric/bgen-v1/`:
  1. `pr-bgen-mammoth-chieftain-greathall` (`cruciform_portico`, XL 16x11)
  2. `pr-bgen-obsidian-ziggurat-altar` (`terrace_acropolis`, L 14x10)
  3. `pr-bgen-cliff-ropebridge-lodge` (`skybridge_twin`, L 14x10)
  4. `pr-bgen-volcano-flint-courtyard` (`courtyard_u`, L 14x10)
  5. `pr-bgen-totem-shaman-watchtower` (`asymmetric_tower_l`, L 12x10)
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

from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_REL = "../../../harness/building-gen/palettes/prehistoric.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "prehistoric.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "prehistoric" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked to `prehistoric.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.tw = w_tiles
        self.th = h_tiles
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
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

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            xx = int(round(x0 + (x1 - x0) * i / steps))
            yy = int(round(y0 + (y1 - y0) * i / steps))
            self.px(xx, yy, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Primal Reed-Thatch, Mammoth Ivory, Hewn Log & Volcanic Basalt Helpers
# ---------------------------------------------------------------------------


def paint_thatch_hide_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
) -> None:
    """Paint thick layered reed-thatch bundles bound with rawhide lashing (16px horizontal seamless)."""
    yl = cv.ramps["yellow"]
    sw = cv.ramps["straw"]
    fw = cv.ramps["floorwood"]
    ch = cv.ramps["cha"]

    for y in range(y0, y1 + 1):
        ry = y - y0
        tier = ry // 6   # 6px thick stepped reed-thatch tiers!
        ty = ry % 6
        stag = (tier % 2) * 2
        for x in range(x0, x1 + 1):
            gx = (x + stag) % 16
            strand = gx % 4
            h = _hash2(gx // 4, tier, seed)
            warm = (h % 3) == 0

            if ty == 5:
                # Deep stepped thatch butt shadow
                col = yl[1] if strand != 0 else fw[1]
            elif ty == 0:
                # Rawhide horizontal lashing cord & sunlit reed crown
                col = ch[5] if (gx % 8 in (2, 3)) else (yl[5] if warm else sw[4])
            elif strand == 0:
                col = yl[2] if ty >= 3 else sw[2]
            elif ty in (1, 2):
                col = yl[4] if warm else (sw[4] if strand == 1 else yl[3])
            else:
                col = fw[4] if (warm and strand == 2) else (yl[3] if strand == 1 else sw[3])
            cv.px(x, y, col)


def paint_ivory_rib_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 4, eave_y: int = 43) -> None:
    """Paint colossal bleached mammoth-vertebrae & rib-arch ridge spine + shaggy thatch/log eaves."""
    cr = cv.ramps["cream"]
    fw = cv.ramps["floorwood"]
    wd = cv.ramps["wood"]
    yl = cv.ramps["yellow"]

    # Mammoth ivory spine with periodic rib tips jutting upward (`x % 8 in (2, 3)`)
    for x in range(x0, x1 + 1):
        rib_tip = (x % 8) in (2, 3)
        lash = (x % 8) == 5
        if rib_tip and ridge_y >= 1:
            cv.px(x, ridge_y - 1, cr[6] if (x % 8 == 2) else cr[4])
            cv.px(x, ridge_y, cr[6] if (x % 8 == 2) else cr[5])
        else:
            cv.px(x, ridge_y, fw[2] if lash else cr[4])
        cv.px(x, ridge_y + 1, fw[3] if lash else cr[6])
        cv.px(x, ridge_y + 2, fw[1] if lash else cr[3])
        cv.px(x, ridge_y + 3, cr[2] if rib_tip else yl[2])

    # Thick shaggy overhanging reed-thatch fringe + bark log rafter tails (`eave_y..eave_y+4`)
    for x in range(x0, x1 + 1):
        rafter = (x % 4) in (1, 2)
        cv.px(x, eave_y, yl[4] if (x % 2 == 0) else yl[2])
        cv.px(x, eave_y + 1, yl[3] if rafter else yl[1])
        cv.px(x, eave_y + 2, fw[4] if rafter else wd[2])
        cv.px(x, eave_y + 3, fw[2] if rafter else wd[1])
        if eave_y + 4 < cv.h:
            cv.px(x, eave_y + 4, wd[1] if (x % 4 == 0) else wd[2])


def paint_primal_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 11,
    log_notches_left: bool = False,
    log_notches_right: bool = False,
    grounded_basalt: bool = True,
    beam_bottom: bool = False,
    style: str = "hewn_log",  # "hewn_log" | "basalt_megalith" | "ochre_mural"
) -> None:
    """Paint saddle-notched logs, cyclopean volcanic basalt, or red-ochre mural clay walls."""
    wd = cv.ramps["wood"]
    cd = cv.ramps["cedar"]
    fw = cv.ramps["floorwood"]
    st = cv.ramps["stone"]
    pv = cv.ramps["pavement"]
    asph = cv.ramps["asphalt"]
    rd = cv.ramps["red"]
    og = cv.ramps["orange"]
    cr = cv.ramps["cream"]

    bot_h = 5 if grounded_basalt else (4 if beam_bottom else 0)
    by1 = y1 - bot_h

    for y in range(y0, by1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            if y == y0:
                col = wd[1]
            elif style == "hewn_log":
                log_i = ry // 6
                ly = ry % 6
                h = _hash2(x // 6, log_i, seed)
                if ly == 5:
                    col = wd[1]
                elif ly == 0:
                    col = fw[4] if (h % 3 == 0) else cd[4]
                elif ly in (1, 2):
                    col = fw[3] if (log_i % 2 == 0) else cd[3]
                else:
                    col = wd[3] if (h % 2 == 0) else wd[2]
            elif style == "basalt_megalith":
                c_i = ry // 7
                cy_r = ry % 7
                stag = (c_i % 2) * 8
                vj = ((x + stag) % 16) == 0
                if cy_r == 6 or vj:
                    col = asph[1]
                elif cy_r == 0:
                    col = st[3]
                else:
                    col = pv[2] if ((x + y + seed) % 5 != 0) else st[2]
            else:
                # Warm red-ochre adobe/clay wall prepared for cave paintings
                col = rd[3] if ((x * 3 + y + seed) % 7 == 0) else (og[3] if ry % 6 < 3 else rd[4])
            cv.px(x, y, col)

    # Saddle-notched protruding log ends on outer corners!
    if log_notches_left:
        for ry_c in range(1, max(2, by1 - y0 - 1), 6):
            yy = y0 + ry_c
            cv.rect(x0, yy, x0 + 4, min(by1, yy + 3), cd[4])
            cv.rect(x0 + 1, yy + 1, x0 + 3, min(by1, yy + 2), cr[4])
            cv.hline(x0, x0 + 4, min(by1, yy + 4), wd[1])

    if log_notches_right:
        for ry_c in range(1, max(2, by1 - y0 - 1), 6):
            yy = y0 + ry_c
            cv.rect(x1 - 4, yy, x1, min(by1, yy + 3), cd[3])
            cv.rect(x1 - 3, yy + 1, x1 - 1, min(by1, yy + 2), cr[3])
            cv.hline(x1 - 4, x1, min(by1, yy + 4), wd[1])

    if grounded_basalt:
        py0 = y1 - 4
        for x in range(x0, x1 + 1):
            jnt = ((x + 4) % 8) == 0
            cv.px(x, py0, st[3] if not jnt else pv[1])
            cv.px(x, py0 + 1, pv[2] if not jnt else st[1])
            cv.px(x, py0 + 2, st[1] if not jnt else asph[1])
            cv.px(x, py0 + 3, pv[0] if not jnt else asph[0])
            cv.px(x, py0 + 4, asph[1] if ((x + seed) % 2 == 0) else st[0])
    elif beam_bottom:
        py0 = y1 - 3
        for x in range(x0, x1 + 1):
            lash = (x % 8) in (2, 3)
            cv.px(x, py0, cr[5] if lash else fw[4])
            cv.px(x, py0 + 1, cr[3] if lash else fw[3])
            cv.px(x, py0 + 2, wd[2])
            cv.px(x, py0 + 3, wd[1])


def _gable_diag_thatch_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal reed-thatch & ivory-spine courses for 4w (`64px`) gable."""
    yl = cv.ramps["yellow"]
    sw = cv.ramps["straw"]
    fw = cv.ramps["floorwood"]
    cr = cv.ramps["cream"]
    wd = cv.ramps["wood"]

    if x in (0, 1):
        return cr[5] if x == 1 else fw[3]
    if x in (62, 63):
        return fw[2] if x == 62 else wd[1]

    # Central 4px bleached mammoth-ivory spine (x=30..33)
    rj = (y % 4) == 0
    if x == 30:
        return fw[3] if rj else cr[6]
    if x == 31:
        return cr[5]
    if x == 32:
        return cr[3]
    if x == 33:
        return wd[2]

    dx = int(round(abs(x - 31.5)))
    d = y - int(round(dx * 0.72))
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` reed-thatch slope (high luminance golden straw)
        if c_mod == 0:
            return yl[2] if sx == 0 else yl[3]
        if c_mod == 3:
            return yl[5] if sx in (1, 2) else sw[5]
        return yl[4] if c_mod == 1 else sw[4]
    else:
        # Shaded East `╲` slope (deep weathered earth-thatch so L_left > L_right + 35)
        if c_mod == 0:
            return wd[1]
        if c_mod == 3:
            return yl[2] if sx in (1, 2) else sw[1]
        return sw[1] if c_mod == 1 else yl[1]


# ---------------------------------------------------------------------------
# 28 Modular Part Builders
# ---------------------------------------------------------------------------


def build_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    cr = pal.ramps["cream"]
    yl = pal.ramps["yellow"]
    sw = pal.ramps["straw"]
    fw = pal.ramps["floorwood"]
    wd = pal.ramps["wood"]
    cd = pal.ramps["cedar"]
    st = pal.ramps["stone"]
    pv = pal.ramps["pavement"]
    asph = pal.ramps["asphalt"]
    gl = pal.ramps["glass"]
    rd = pal.ramps["red"]
    og = pal.ramps["orange"]
    fl = pal.ramps["foliage"]

    # 1. pr_roof_thatch_l (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_thatch_hide_field(cv, 0, 8, 31, 42, seed=201)
    paint_ivory_rib_ridge_and_eaves(cv, 0, 31, ridge_y=4, eave_y=43)
    for y in range(4, 43):
        xa = max(0, int(round(22 - (y - 4) * (22.0 / 15.0)))) if y < 19 else 0
        hip_x = int(round(22 - (y - 4) * (20.0 / 39.0)))
        cy = (y - 4) % 5
        for x in range(xa, min(32, hip_x + 2)):
            if x < hip_x:
                if x == xa:
                    col = fw[3]
                elif x == xa + 1:
                    col = yl[5]
                else:
                    col = yl[5] if cy == 0 else (yl[4] if cy in (1, 2) else sw[3])
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                # Curved mammoth rib hip rafter!
                cv.px(x, y, cr[6] if x == hip_x else cr[3])
    for y in range(3, 19):
        xa = max(0, int(round(22 - (y - 4) * (22.0 / 15.0))))
        for x in range(0, xa):
            cv.px(x, y, None)
    out.append((
        {"id": "pr_roof_thatch_l", "name": "선사 억새이엉·갈비뼈 3/4 우진각지붕 좌측", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 2. pr_roof_thatch_mA (1x3 = 16x48, roof_mid)
    cv = Canvas(1, 3, pal)
    paint_thatch_hide_field(cv, 0, 8, 15, 42, seed=207)
    paint_ivory_rib_ridge_and_eaves(cv, 0, 15, ridge_y=4, eave_y=43)
    out.append(({"id": "pr_roof_thatch_mA", "name": "선사 억새이엉·갈비뼈 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 3. pr_roof_thatch_mB (1x3 = 16x48, roof_mid with sewn red-ochre mammoth hide pelt & rib strap)
    cv = Canvas(1, 3, pal)
    paint_thatch_hide_field(cv, 0, 8, 15, 42, seed=211)
    paint_ivory_rib_ridge_and_eaves(cv, 0, 15, ridge_y=4, eave_y=43)
    # Sewn cured hide pelt stretched over roof + bone rib strap (x=2..13, y=15..33)
    cv.rect(2, 15, 13, 33, fw[2])
    cv.rect(3, 16, 12, 32, fw[3])
    cv.hline(4, 11, 16, fw[4])
    # Red-ochre tribal sun-mark painted on hide + vertical bone rib!
    cv.rect(5, 21, 10, 26, rd[3])
    cv.rect(6, 22, 9, 25, og[4])
    cv.vline(7, 8, 41, cr[5])
    cv.vline(8, 8, 41, cr[3])
    out.append(({"id": "pr_roof_thatch_mB", "name": "선사 가죽패치·매머드늑골 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 4. pr_roof_thatch_r (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_thatch_hide_field(cv, 0, 8, 31, 42, seed=219)
    paint_ivory_rib_ridge_and_eaves(cv, 0, 31, ridge_y=4, eave_y=43)
    for y in range(4, 43):
        xb = min(31, int(round(9 + (y - 4) * (22.0 / 15.0)))) if y < 19 else 31
        hip_x = int(round(9 + (y - 4) * (20.0 / 39.0)))
        cy = (y - 4) % 5
        for x in range(max(0, hip_x - 1), xb + 1):
            if x > hip_x:
                if x == xb:
                    col = wd[1]
                elif x == xb - 1:
                    col = yl[2]
                else:
                    col = yl[3] if cy == 0 else (sw[2] if cy in (1, 2) else yl[1])
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, cr[5] if x == hip_x else cr[2])
    for y in range(3, 19):
        xb = min(31, int(round(9 + (y - 4) * (22.0 / 15.0))))
        for x in range(xb + 1, 32):
            cv.px(x, y, None)
    out.append((
        {"id": "pr_roof_thatch_r", "name": "선사 억새이엉·갈비뼈 3/4 우진각지붕 우측", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 5. pr_gable_valley_4w (4x2 = 64x32, gable_valley)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        half_span = int(round(4 + (y / 31.0) * 30.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 28:
                cv.px(x, y, cr[5] if x == xl + 1 else fw[3])
            elif x in (xr - 1, xr) and y < 28:
                cv.px(x, y, cr[3] if x == xr - 1 else wd[1])
            else:
                cv.px(x, y, _gable_diag_thatch_px(cv, x, y))
    out.append(({"id": "pr_gable_valley_4w", "name": "선사 4칸 이엉 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 2}, cv.to_image()))

    # 6. pr_gable_slope_4w (4x1 = 64x16, gable_slope)
    cv = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv.px(x, y, _gable_diag_thatch_px(cv, x, y))
    out.append(({"id": "pr_gable_slope_4w", "name": "선사 4칸 이엉 사선 박공 사면", "role": "gable_slope", "w": 4, "h": 1}, cv.to_image()))

    # 7. pr_gable_front_4w (4x2 = 64x32, gable_front: Mammoth-Skull & Red-Ochre Timber Truss Pediment)
    cv = Canvas(4, 2, pal)
    for y in range(25):
        for x in range(64):
            cv.px(x, y, _gable_diag_thatch_px(cv, x, y))
    for y in range(3, 25):
        hw = int(round(((y - 3) / 21.0) * 29.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            d_e = min(x - xl, xr - x)
            if d_e <= 1:
                col = cr[6] if x < 32 else cr[4]  # Mammoth rib bargeboards!
            else:
                col = rd[3] if ((x + y) % 5 != 0) else og[3]
            cv.px(x, y, col)
    # Giant bleached Mammoth Skull + Sweeping Curved Ivory Tusks mounted on pediment!
    cv.rect(27, 9, 36, 18, cr[5])
    cv.rect(28, 10, 35, 16, cr[6])
    cv.rect(28, 13, 29, 15, wd[1])  # left eye socket
    cv.rect(34, 13, 35, 15, wd[1])  # right eye socket
    cv.rect(30, 17, 33, 22, cr[4])  # nasal bone
    # Sweeping curved ivory tusks (left x=16..27, right x=36..47)
    for dx_t in range(1, 12):
        ty = int(round(17 + 4.0 * math.sin(dx_t / 11.0 * math.pi)))
        cv.rect(27 - dx_t, ty - 1, 27 - dx_t, ty, cr[6])
        cv.rect(36 + dx_t, ty - 1, 36 + dx_t, ty, cr[5])
    # Full-width lashed cedar tie-beam across y=25..31 (100% opaque across x=0..63 so totem porch_column C5 connects!)
    for x in range(64):
        lash = (x % 8) in (2, 3)
        cv.px(x, 25, cr[5] if lash else fw[4])
        cv.px(x, 26, cr[4] if lash else fw[3])
        cv.px(x, 27, rd[3] if (x % 4 < 2) else fw[2])
        cv.px(x, 28, fw[4] if not lash else cr[5])
        cv.px(x, 29, fw[3])
        cv.px(x, 30, wd[3])
        cv.px(x, 31, wd[2])
    out.append(({"id": "pr_gable_front_4w", "name": "선사 매머드 두개골·상아 박공 정면", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    # 8-11. 1F Grounded Log & Volcanic Basalt Walls (1x2 = 16x32, grounded=True)
    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=223, log_notches_left=True, grounded_basalt=True, style="hewn_log")
    out.append(({"id": "pr_wall_log1f_l", "name": "선사 1층 귀틀 통나무·현무암 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=227, grounded_basalt=True, style="hewn_log")
    out.append(({"id": "pr_wall_log1f_mA", "name": "선사 1층 통나무·현무암 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=229, grounded_basalt=True, style="basalt_megalith")
    # Hanging bone fetish & cycad vine accent
    cv.vline(7, 4, 15, cr[5])
    cv.hline(5, 9, 8, cr[6])
    cv.hline(6, 8, 12, rd[4])
    out.append(({"id": "pr_wall_log1f_mB", "name": "선사 1층 거석 현무암·뼈주술 외벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=233, log_notches_right=True, grounded_basalt=True, style="hewn_log")
    out.append(({"id": "pr_wall_log1f_r", "name": "선사 1층 귀틀 통나무·현무암 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 12-15. 2F Red-Ochre Cave-Mural & Hide Upper Walls (1x2 = 16x32)
    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=239, log_notches_left=True, grounded_basalt=False, beam_bottom=True, style="ochre_mural")
    out.append(({"id": "pr_wall_ochre2f_l", "name": "선사 2층 적토 벽화 외벽 좌측", "role": "wall_left", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=241, grounded_basalt=False, beam_bottom=True, style="ochre_mural")
    # White-ivory & yellow-ochre tribal sun-spiral mural!
    for yy in range(8, 18):
        for xx in range(3, 13):
            r = math.hypot(xx - 7.5, yy - 12.5)
            if 2.8 <= r <= 4.3 or r <= 1.3:
                cv.px(xx, yy, cr[5] if (xx + yy) % 2 == 0 else yl[5])
    out.append(({"id": "pr_wall_ochre2f_mA", "name": "선사 2층 태양나선 적토 벽화 중앙 A", "role": "wall_mid", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=251, grounded_basalt=False, beam_bottom=True, style="hewn_log")
    # Stretched tan hide banner with red handprint/spear motif
    cv.rect(3, 5, 12, 22, yl[4])
    cv.rect(5, 9, 10, 17, rd[3])
    cv.vline(7, 7, 19, cr[6])
    out.append(({"id": "pr_wall_ochre2f_mB", "name": "선사 2층 무두질 가죽휘장 통나무 중앙 B", "role": "wall_mid", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_primal_wall(cv, 0, 0, 15, 31, seed=257, log_notches_right=True, grounded_basalt=False, beam_bottom=True, style="ochre_mural")
    out.append(({"id": "pr_wall_ochre2f_r", "name": "선사 2층 적토 벽화 외벽 우측", "role": "wall_right", "w": 1, "h": 2}, cv.to_image()))

    # 16. pr_win_bone_totem (1x2 = 16x32, window: Bone-Lashed Torchlit Lodge Window)
    cv = Canvas(1, 2, pal)
    cv.rect(2, 5, 13, 24, wd[2])
    cv.rect(4, 7, 11, 22, og[3])
    cv.rect(5, 9, 10, 20, og[5])
    # Crossed ivory bone bars + skull lintel
    cv.hline(1, 14, 5, cr[6])
    cv.hline(2, 13, 6, cr[4])
    cv.vline(7, 7, 22, cr[5])
    cv.hline(4, 11, 14, cr[4])
    cv.rect(2, 23, 13, 25, fw[4])
    out.append(({"id": "pr_win_bone_totem", "name": "선사 상아뼈 격자 횃불 창문", "role": "window", "w": 1, "h": 2}, cv.to_image()))

    # 17. pr_portal_mammoth_4w (4x3 = 64x48, grand_portal, grounded=True: Crossed Mammoth-Tusk Chieftain Portal)
    cv = Canvas(4, 3, pal)
    paint_primal_wall(cv, 0, 0, 63, 47, seed=263, log_notches_left=True, log_notches_right=True, grounded_basalt=True, style="hewn_log")
    # Carved wood & bone totem signboard plaque (x=17..46, y=3..10 -> signSlot)
    cv.rect(17, 3, 46, 10, fw[3])
    cv.rect(18, 4, 45, 9, wd[1])
    cv.hline(17, 46, 3, cr[5])
    cv.hline(25, 38, 6, og[4])
    # Giant Crossed Mammoth Ivory Tusks framing the 2-storey Chieftain Great-Hall doorway!
    for y in range(11, 45):
        t = (44 - y) / 33.0
        lx_t = int(round(11 + t * 17.0))
        rx_t = int(round(52 - t * 17.0))
        cv.rect(lx_t, y, lx_t + 3, y, cr[6] if y % 5 != 0 else fw[3])
        cv.rect(rx_t - 3, y, rx_t, y, cr[5] if y % 5 != 0 else fw[3])
    # Warm firelit hide-curtain entrance inside tusk arch (x=17..46, y=18..44)
    for y in range(18, 45):
        for x in range(17, 47):
            if math.hypot(x - 31.5, max(0, 28 - y) * 1.3) > 15.0:
                continue
            if x in (31, 32):
                cv.px(x, y, og[5] if y > 28 else rd[4])  # glowing hearth slit between parted hides!
            else:
                fold = abs(x - 31) % 5 == 0
                cv.px(x, y, rd[3] if y < 25 else (fw[3] if not fold else fw[1]))
    # Twin blazing bone-torch braziers flanking entrance (x=8..12, x=51..55)
    for tx0 in (8, 51):
        cv.rect(tx0 + 1, 28, tx0 + 3, 42, cr[4])
        cv.rect(tx0, 23, tx0 + 4, 27, og[4])
        cv.rect(tx0 + 1, 21, tx0 + 3, 25, og[5])
    # C6-safe dressed stone threshold across center (x=17..46) + dark basalt outer plinths
    for x in range(0, 17):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(47, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(17, 47):
        cv.px(x, 44, cr[5])
        cv.px(x, 45, yl[4])
        cv.px(x, 46, st[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "pr_portal_mammoth_4w", "name": "선사 거대 매머드 상아 아치 대문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 18. pr_portal_obsidian_altar_4w (4x3 = 64x48, canopy_portal, grounded=True: Obsidian Trilithon & Fire-Altar Gate)
    cv = Canvas(4, 3, pal)
    paint_primal_wall(cv, 0, 0, 63, 47, seed=269, grounded_basalt=True, style="basalt_megalith")
    # Obsidian sun-tablet signboard (x=17..46, y=3..10)
    cv.rect(17, 3, 46, 10, gl[1])
    cv.hline(17, 46, 3, og[4])
    cv.hline(25, 38, 6, og[5])
    # Massive overhanging glossy black-blue Obsidian Trilithon Lintel (`x=6..57, y=12..21`) with glowing magma runes!
    for y in range(12, 22):
        for x in range(6, 58):
            facet = ((x + y * 2) // 7) % 3
            if y in (12, 13):
                col = gl[4] if facet == 0 else st[4]
            elif y == 17 and (x % 6 in (2, 3)):
                col = og[5]  # glowing volcanic sun-rune inlay!
            else:
                col = gl[2] if facet == 0 else (gl[1] if facet == 1 else asph[1])
            cv.px(x, y, col)
    # Twin obsidian megalithic jamb pillars (x=10..17, x=46..53) + blazing sacred sanctuary doorway (x=18..45)
    for px0 in (10, 46):
        for y in range(22, 45):
            for x in range(px0, px0 + 8):
                cv.px(x, y, gl[3] if x == px0 + 1 else (gl[1] if x < px0 + 5 else asph[1]))
    for y in range(22, 45):
        for x in range(18, 46):
            r_fire = math.hypot(x - 31.5, y - 38.0)
            if r_fire <= 7.0:
                cv.px(x, y, og[5] if r_fire <= 3.5 else (og[4] if r_fire <= 5.5 else rd[3]))
            else:
                cv.px(x, y, rd[2] if (x + y) % 4 == 0 else asph[1])
    for x in range(0, 18):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(46, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(18, 46):
        cv.px(x, 44, og[4])
        cv.px(x, 45, st[4])
        cv.px(x, 46, st[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "pr_portal_obsidian_altar_4w", "name": "선사 흑요석 거석 삼석탑·성화 제단문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 19. pr_skybridge_rope_4w (4x3 = 64x48, skybridge: 2F Lashed-Log, Vine & Bone Canyon Rope-Bridge)
    cv = Canvas(4, 3, pal)
    for x in range(64):
        sag = int(round(5.0 * math.sin((x / 63.0) * math.pi)))
        # Upper handrail rope + vertical rawhide hangers + log plank deck
        y_rail = 10 + sag
        y_deck = 22 + sag
        cv.px(x, y_rail, yl[4])
        cv.px(x, y_rail + 1, fw[3])
        if x % 5 == 0:
            cv.vline(x, y_rail + 2, y_deck - 1, yl[3])
        # Thick cross-lashed round log planks
        plank = (x % 4) in (1, 2)
        cv.px(x, y_deck, fw[5] if plank else fw[3])
        cv.px(x, y_deck + 1, fw[4] if plank else wd[2])
        cv.px(x, y_deck + 2, fw[2])
        cv.px(x, y_deck + 3, wd[1])
        # Hanging vine & bone talismans (leaving bottom row y=47 >= 44px clear!)
        if x in (14, 26, 38, 50):
            cv.vline(x, y_deck + 4, y_deck + 9, fl[4])
            cv.px(x, y_deck + 10, cr[6])
    # Cliff-edge timber anchor cribbing at x=0..7 and x=56..63 (leaving 48px >= 24px clear at y=47!)
    for bx0, bx1 in ((0, 7), (56, 63)):
        cv.rect(bx0, 6, bx1, 47, wd[2])
        for ry_l in range(8, 46, 6):
            cv.rect(bx0, ry_l, bx1, ry_l + 3, fw[3])
            cv.hline(bx0, bx1, ry_l, fw[4])
    out.append(({"id": "pr_skybridge_rope_4w", "name": "선사 절벽 통나무·덩굴 출렁 구름다리", "role": "skybridge", "w": 4, "h": 3}, cv.to_image()))

    # 20. pr_piloti_log_3w (3x2 = 48x32, piloti_bay, grounded=True: Lashed-Log & Mammoth-Bone Open Veranda)
    cv = Canvas(3, 2, pal)
    paint_primal_wall(cv, 0, 0, 47, 10, seed=271, grounded_basalt=False, beam_bottom=True, style="hewn_log")
    # Three stout carved cedar posts at x=0..5, x=21..26, x=42..47 -> 30px >= 16px transparent opening at y=31!
    for px0 in (0, 21, 42):
        for y in range(11, 32):
            if y >= 28:
                col = asph[1] if y == 31 else (pv[0] if y == 30 else st[2])
            elif y in (13, 14):
                col = cr[5]  # rawhide & bone lashing collar
            else:
                col = fw[4] if (y % 4 == 0) else fw[3]
            cv.hline(px0, px0 + 5, y, col)
            if y < 28:
                cv.px(px0 + 1, y, fw[5])
        # Diagonal bone knee-braces under beam
        if px0 < 40:
            cv.line(px0 + 5, 16, px0 + 10, 11, cr[5])
        if px0 > 10:
            cv.line(px0, 16, px0 - 5, 11, cr[4])
    out.append(({"id": "pr_piloti_log_3w", "name": "선사 통나무·뼈결속 개방 회랑", "role": "piloti_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 21. pr_porch_col_totem_3h (1x3 = 16x48, porch_column, minShaftPx=48)
    cv = Canvas(1, 3, pal)
    # Full-height unbroken carved Red-Ochre, Cedar & Ivory Totem Pillar spanning y=0..47 along x=4..11!
    cv.rect(3, 0, 12, 3, cr[6])
    cv.hline(3, 12, 3, fw[3])
    for y in range(4, 43):
        face_band = y % 12
        cv.px(4, y, fw[4])
        cv.px(11, y, wd[2])
        for x in range(5, 11):
            if face_band in (0, 1):
                col = cr[5]  # bone ring divider
            elif face_band in (4, 5) and x in (6, 9):
                col = cr[6]  # carved totem eyes!
            elif face_band in (7, 8) and 6 <= x <= 9:
                col = rd[4]  # red-ochre totem mouth!
            else:
                col = fw[3] if x < 8 else cd[3]
            cv.px(x, y, col)
    # Basalt boulder socket base (y=43..47)
    cv.rect(3, 43, 12, 45, st[3])
    cv.rect(2, 46, 13, 47, st[2])
    out.append(({"id": "pr_porch_col_totem_3h", "name": "선사 전고 주술 토템 기둥", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 48}, cv.to_image()))

    # 22. pr_terrace_megalith_stair_6w (6x2 = 96x32, terrace_stair, grounded=True)
    cv = Canvas(6, 2, pal)
    # Flanking cyclopean volcanic basalt & mammoth-tusk cheek walls (x=0..15 and x=80..95)
    for bx0, bx1 in ((0, 15), (80, 95)):
        # Blazing obsidian fire-brazier on top of cheek pier (y=0..8)
        cv.rect(bx0 + 3, 4, bx0 + 12, 8, gl[1])
        cv.rect(bx0 + 5, 0, bx0 + 10, 4, og[4])
        cv.rect(bx0 + 6, 1, bx0 + 9, 3, og[5])
        for y in range(8, 32):
            for x in range(bx0, bx1 + 1):
                if y >= 29:
                    col = asph[1] if y == 31 else pv[0]
                elif y in (8, 9):
                    col = cr[5] if y == 8 else rd[3]
                else:
                    col = st[3] if ((x + y) % 6 == 0) else (pv[2] if (y % 6 != 0) else st[1])
                cv.px(x, y, col)
    # Central 4-tile wide (`x=16..79`) dressed volcanic-limestone steps + red-ochre sacred runner (C6-safe: L >= 80!)
    for y in range(32):
        sy = y % 4
        for x in range(16, 80):
            in_run = 42 <= x <= 53
            if x in (16, 17, 78, 79):
                col = cr[5] if x < 48 else cr[3]
            elif y >= 30:
                col = pv[1] if y == 30 else asph[1]
            elif in_run:
                col = yl[5] if x in (42, 53) else (rd[4] if sy < 2 else rd[3])
            else:
                col = cr[4] if sy == 0 else (st[4] if sy in (1, 2) else st[3])
            cv.px(x, y, col)
    out.append(({"id": "pr_terrace_megalith_stair_6w", "name": "선사 현무암 거석 축대·적토 제단 대계단", "role": "terrace_stair", "w": 6, "h": 2, "grounded": True}, cv.to_image()))

    # 23. pr_terrace_basalt_wall_2w (2x2 = 32x32, wall_fence, grounded=True: Megalithic Basalt & Obsidian Retaining Wall)
    cv = Canvas(2, 2, pal)
    # Standing menhir parapet + glowing magma/obsidian inlay
    for mx in (2, 12, 22):
        cv.rect(mx, 0, mx + 7, 8, st[3])
        cv.hline(mx + 1, mx + 6, 0, cr[4])
    for y in range(8, 32):
        for x in range(32):
            if y == 8:
                col = rd[4] if (x % 4 < 2) else cr[5]
            elif y >= 29:
                col = asph[1] if y == 31 else pv[0]
            else:
                c_r = (y - 9) // 6
                cy_r = (y - 9) % 6
                vj = ((x + c_r * 8) % 16) == 0
                if cy_r == 5 or vj:
                    col = asph[1]
                elif cy_r == 0:
                    col = st[3]
                else:
                    col = pv[2] if ((x + y) % 5 != 0) else gl[2]
            cv.px(x, y, col)
    out.append(({"id": "pr_terrace_basalt_wall_2w", "name": "선사 현무암·흑요석 거석 축대 벽", "role": "wall_fence", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    # 24. pr_chimney_kiln_2w (2x2 = 32x32, chimney_topdown — P9 Gate: bright bone/stone rim maxL>=95 + dark flue minL<=50!)
    cv = Canvas(2, 2, pal)
    for x0, y_top, y_bot in ((4, 1, 28), (18, 3, 30)):
        # Sun-bleached limestone & bone kiln rim `□` (`cr[6]` L=243 >= 95!) + deep soot smoke hole `■` (`asph[0]` L=27 <= 50!)
        cv.hline(x0, x0 + 9, y_top, cr[5])
        for fy in (y_top + 1, y_top + 2):
            cv.px(x0 - 1, fy, cr[5])
            cv.px(x0, fy, cr[6])
            cv.hline(x0 + 1, x0 + 7, fy, asph[0])
            cv.px(x0 + 8, fy, cr[3])
            cv.px(x0 + 9, fy, st[2])
        cv.hline(x0 - 1, x0 + 9, y_top + 3, cr[6])
        cv.hline(x0, x0 + 8, y_top + 4, rd[4])
        # Conical stacked volcanic cobble kiln chimney
        for sy in range(y_top + 5, y_bot):
            for sx in range(x0, x0 + 9):
                u = sx - x0
                if (sy % 4) == 0:
                    col = st[1]
                else:
                    col = st[3] if u < 4 else (pv[2] if u < 7 else st[1])
                cv.px(sx, sy, col)
        cv.rect(x0 - 1, y_bot, x0 + 9, min(31, y_bot + 1), yl[3])
    out.append(({"id": "pr_chimney_kiln_2w", "name": "선사 화산석 화덕 연기구멍 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2}, cv.to_image()))

    # 25. pr_tower_shaman_thatch_4w (4x4 = 64x64, tower_top, projection="pavilion_34", minSideEavePx=14)
    #     62px (`x=1..62`) 3/4 Shamanic Reed-Thatch Pavilion Roof + Lashed-Log Balcony overhanging 48px (`x=8..55`) Red-Ochre Shaft!
    cv = Canvas(4, 4, pal)
    # A. Lower 48px-wide (`x=8..55`) Red-Ochre Mural & Megalithic Tower Neck (`y=46..63`, checked at shaft_y=49 -> w_shaft=48px!)
    paint_primal_wall(cv, 8, 46, 55, 63, seed=277, grounded_basalt=False, style="ochre_mural")
    cv.hline(8, 55, 46, wd[1])
    cv.hline(8, 55, 47, rd[2])
    # B. Cantilevered Lashed-Log & Bone-Totem Shaman Balcony (`x=5..58`, `y=34..45`)
    cv.rect(6, 34, 57, 44, wd[1])
    for px_p in (6, 18, 31, 44, 55):
        cv.rect(px_p, 34, px_p + 2, 45, fw[4])
    cv.hline(5, 58, 39, cr[5])
    cv.hline(5, 58, 44, fw[4])
    cv.hline(5, 58, 45, fw[2])
    # Blazing shamanic ritual fire-brazier in center of balcony
    cv.rect(28, 36, 35, 39, og[5])
    # C. True 3/4 4-Slope Reed-Thatch & Mammoth-Horn Pavilion Roof (`x=1..62` = 62px wide, `y=2..34`, side eaves y=14..33 = 20px >= 14px!)
    for y in range(2, 34):
        hw = 2.0 + ((y - 2) / 12.0) * 28.5 if y < 14 else 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        f_lx = 31.5 - (1.5 + ((y - 2) / 31.0) * 29.0)
        f_rx = 31.5 + (1.5 + ((y - 2) / 31.0) * 29.0)
        cy = (y - 2) % 5
        for x in range(xa, xb + 1):
            if y >= 32:
                col = yl[4] if (x % 3 != 0 and x < 46) else fw[2]
            elif abs(x - f_lx) <= 1.0:
                col = cr[6]  # mammoth-rib hip spine!
            elif abs(x - f_rx) <= 1.0:
                col = cr[4]
            elif x < f_lx:
                col = yl[5] if cy == 0 else (yl[4] if cy in (1, 2) else sw[3])
            elif x > f_rx:
                col = yl[2] if cy == 0 else (sw[1] if cy in (1, 2) else wd[2])
            else:
                u = (x - f_lx) / max(1.0, f_rx - f_lx)
                if cy == 4:
                    col = yl[1] if u < 0.65 else wd[2]
                elif cy == 0:
                    col = yl[5] if u < 0.60 else yl[3]
                else:
                    col = (yl[4] if (x + y) % 3 != 0 else sw[4]) if u < 0.62 else sw[2]
            cv.px(x, y, col)
    # Mammoth horn finial on roof apex (y=0..3)
    cv.line(27, 0, 31, 3, cr[6])
    cv.line(36, 0, 32, 3, cr[5])
    out.append((
        {
            "id": "pr_tower_shaman_thatch_4w",
            "name": "선사 3/4 원추·사모 이엉 주술 감시탑 상부",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 14,
        },
        cv.to_image(),
    ))

    # 26. pr_tower_shaft_ochre_4w (4x2 = 64x32, tower_shaft: 48px-wide Red-Ochre Mural & Megalithic Shaft)
    cv = Canvas(4, 2, pal)
    paint_primal_wall(cv, 8, 0, 55, 31, seed=281, log_notches_left=True, log_notches_right=True, grounded_basalt=False, beam_bottom=True, style="ochre_mural")
    # Giant ivory & yellow-ochre shamanic sun-beast mural on tower shaft
    for yy in range(6, 22):
        for xx in range(22, 42):
            r = math.hypot(xx - 31.5, yy - 14.0)
            if 5.5 <= r <= 7.2 or r <= 2.2:
                cv.px(xx, yy, cr[6] if xx < 32 else yl[5])
    out.append(({"id": "pr_tower_shaft_ochre_4w", "name": "선사 적토 벽화·귀틀 주술탑 몸체", "role": "tower_shaft", "w": 4, "h": 2}, cv.to_image()))

    # 27. pr_tower_base_megalith_4w (4x2 = 64x32, tower_base, grounded=True: Standing-Stone Menhir & Basalt Base)
    cv = Canvas(4, 2, pal)
    paint_primal_wall(cv, 6, 0, 57, 31, seed=283, grounded_basalt=True, style="basalt_megalith")
    # Flared standing menhir orthostats at corners and center
    for mx in (5, 28, 51):
        cv.rect(mx, 6, mx + 7, 29, st[3])
        cv.vline(mx + 1, 6, 28, st[4])
        cv.rect(mx, 30, mx + 7, 31, asph[1])
    out.append(({"id": "pr_tower_base_megalith_4w", "name": "선사 선돌 거석 현무암 탑 기단", "role": "tower_base", "w": 4, "h": 2, "grounded": True}, cv.to_image()))

    # 28. pr_crown_mammoth_tusks_4w (4x2 = 64x32, crown: Giant Crossed Mammoth Tusks & Blazing Sun-Totem)
    cv = Canvas(4, 2, pal)
    # Lashed log ridge saddle (x=18..45, y=25..31)
    cv.rect(18, 25, 45, 31, fw[3])
    cv.hline(18, 45, 25, cr[5])
    cv.hline(18, 45, 31, wd[2])
    # Sweeping crossed colossal mammoth tusks (`x=6..57, y=2..26`)
    for i in range(24):
        ty = 25 - i
        lx = int(round(26 - i * 0.8 + 4.0 * math.sin(i / 23.0 * math.pi)))
        rx = 63 - lx
        cv.rect(lx, ty, lx + 3, min(31, ty + 1), cr[6])
        cv.rect(rx - 3, ty, rx, min(31, ty + 1), cr[5])
    # Central blazing volcanic sun-disc totem between tusks
    for yy in range(8, 22):
        for xx in range(25, 39):
            r = math.hypot(xx - 31.5, yy - 15.0)
            if r <= 6.0:
                cv.px(xx, yy, og[5] if r <= 3.0 else (rd[4] if r <= 4.8 else cr[6]))
    out.append(({"id": "pr_crown_mammoth_tusks_4w", "name": "선사 거대 교차 매머드 상아·태양토템 크라운", "role": "crown", "w": 4, "h": 2}, cv.to_image()))

    # 29. pr_gable_valley_1h_4w (4x1 = 64x16, gable_valley: Compact 1-Row Reed-Thatch Gable Valley)
    cv = Canvas(4, 1, pal)
    for y in range(16):
        half_span = int(round(4 + (y / 15.0) * 29.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 14:
                cv.px(x, y, cr[5] if x == xl + 1 else fw[3])
            elif x in (xr - 1, xr) and y < 14:
                cv.px(x, y, cr[3] if x == xr - 1 else wd[1])
            else:
                cv.px(x, y, _gable_diag_thatch_px(cv, x, y))
    out.append(({"id": "pr_gable_valley_1h_4w", "name": "선사 4칸 단층 이엉 박공 골지붕", "role": "gable_valley", "w": 4, "h": 1}, cv.to_image()))

    # 30. pr_stair_megalith_4w (4x1 = 64x16, terrace_stair, grounded=True: Compact 4w Megalithic Steps)
    cv = Canvas(4, 1, pal)
    for bx0, bx1 in ((0, 15), (48, 63)):
        cv.rect(bx0 + 4, 0, bx0 + 11, 3, og[5])
        cv.rect(bx0 + 3, 3, bx0 + 12, 5, gl[1])
        for y in range(5, 16):
            for x in range(bx0, bx1 + 1):
                col = asph[1] if y == 15 else (pv[0] if y == 14 else (cr[5] if y == 5 else st[2]))
                cv.px(x, y, col)
    for y in range(16):
        sy = y % 4
        for x in range(16, 48):
            in_run = 27 <= x <= 36
            if x in (16, 47):
                col = cr[5] if x == 16 else cr[3]
            elif y >= 14:
                col = pv[1] if y == 14 else asph[1]
            elif in_run:
                col = yl[5] if x in (27, 36) else (rd[4] if sy < 2 else rd[3])
            else:
                col = cr[4] if sy == 0 else (st[4] if sy in (1, 2) else st[3])
            cv.px(x, y, col)
    out.append(({"id": "pr_stair_megalith_4w", "name": "선사 4칸 거석 제단 돌계단", "role": "terrace_stair", "w": 4, "h": 1, "grounded": True}, cv.to_image()))

    # 31. pr_arcade_knapper_2w (2x2 = 32x32, arcade_bay, grounded=True: Open Obsidian Knapping Workbay)
    cv = Canvas(2, 2, pal)
    paint_primal_wall(cv, 0, 0, 31, 8, seed=289, grounded_basalt=False, beam_bottom=True, style="hewn_log")
    cv.rect(3, 9, 28, 29, asph[1])
    for px0 in (0, 28):
        cv.rect(px0, 9, px0 + 3, 30, fw[3])
        cv.vline(px0 + 1, 9, 29, fw[4])
    # Spearhead rack on back wall (x=6..25, y=11..17) + glossy black-blue obsidian anvil core (`y=19..28`)
    cv.hline(6, 25, 12, fw[4])
    for sx_p in (8, 13, 18, 23):
        cv.vline(sx_p, 13, 17, cr[5])
        cv.rect(sx_p, 10, sx_p + 1, 12, gl[5])
    # 3/4 Stone knapping table + obsidian boulder
    cv.rect(6, 22, 25, 24, st[4])
    cv.rect(6, 25, 25, 29, st[2])
    cv.rect(11, 18, 19, 22, gl[2])
    cv.hline(12, 17, 18, gl[5])
    cv.rect(0, 30, 31, 30, pv[0])
    cv.rect(0, 31, 31, 31, asph[1])
    out.append(({"id": "pr_arcade_knapper_2w", "name": "선사 흑요석 창촉 제작 개방 공방칸", "role": "arcade_bay", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    # 32. pr_canopy_tannery_4w (4x3 = 64x48, canopy_portal, grounded=True: Mammoth-Hide Tannery Frame Canopy)
    cv = Canvas(4, 3, pal)
    paint_primal_wall(cv, 0, 0, 63, 47, seed=293, log_notches_left=True, log_notches_right=True, grounded_basalt=True, style="hewn_log")
    # Lashed hide signboard plaque (x=17..46, y=2..9)
    cv.rect(17, 2, 46, 9, fw[3])
    cv.rect(18, 3, 45, 8, wd[1])
    cv.hline(24, 39, 5, yl[5])
    # Projecting stretched mammoth-hide pelt canopy laced to cedar log frame (x=3..60, y=11..21)
    cv.rect(3, 11, 60, 21, wd[2])
    for hx0, hcol, hhi in ((6, fw[3], fw[5]), (24, og[3], og[5]), (42, fw[4], yl[4])):
        cv.rect(hx0, 12, hx0 + 15, 20, hcol)
        cv.hline(hx0 + 1, hx0 + 14, 12, hhi)
        cv.px(hx0, 12, cr[6])
        cv.px(hx0 + 15, 12, cr[6])
    # Stretched tanning rack on left (x=5..15, y=24..41) & scraping vat on right (x=48..58, y=28..41)
    cv.rect(5, 24, 15, 41, fw[3])
    cv.rect(7, 26, 13, 39, yl[4])
    cv.rect(48, 29, 58, 41, wd[2])
    cv.rect(49, 28, 57, 31, og[4])
    # Central curing lodge entrance with parted leather curtains (x=18..45, y=22..44)
    cv.rect(18, 22, 45, 44, fw[3])
    cv.rect(20, 24, 43, 44, wd[1])
    for x in range(20, 44):
        if x not in (31, 32):
            cv.vline(x, 24, 43, rd[3] if (x % 5 == 0) else fw[2])
    cv.vline(31, 26, 44, og[5])
    cv.vline(32, 26, 44, og[4])
    for x in range(0, 18):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(46, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(18, 46):
        cv.px(x, 44, cr[5])
        cv.px(x, 45, yl[4])
        cv.px(x, 46, st[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "pr_canopy_tannery_4w", "name": "선사 매머드 가죽 건조틀 캐노피 공방문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 33. pr_canopy_amber_4w (4x3 = 64x48, canopy_portal, grounded=True: Amber Medicine & Fern Healer Canopy)
    cv = Canvas(4, 3, pal)
    paint_primal_wall(cv, 0, 0, 63, 47, seed=307, log_notches_left=True, log_notches_right=True, grounded_basalt=True, style="ochre_mural")
    # Carved bone & glowing amber signboard (x=17..46, y=2..9)
    cv.rect(17, 2, 46, 9, cr[5])
    cv.rect(18, 3, 45, 8, wd[1])
    cv.rect(29, 4, 34, 7, og[5])
    # Projecting cycad-fern & golden fossil-amber medicine awning (x=4..59, y=11..21)
    for y in range(11, 22):
        for x in range(4, 60):
            if y == 11:
                col = cr[6]
            elif y >= 20:
                col = og[5] if (x % 6 in (2, 3)) else fl[5]
            else:
                col = fl[5] if ((x + y) % 4 == 0) else (fl[4] if y < 16 else fl[3])
            cv.px(x, y, col)
    # Hanging amber crystal lanterns (x=9..13, x=50..54) + Herbal Steam Healer Doorway (x=18..45, y=22..44)
    for ax0 in (9, 50):
        cv.vline(ax0 + 2, 22, 25, cr[5])
        cv.rect(ax0, 25, ax0 + 4, 31, og[4])
        cv.rect(ax0 + 1, 26, ax0 + 3, 29, og[5])
    cv.rect(18, 22, 45, 44, cr[5])
    cv.rect(20, 24, 43, 44, wd[1])
    for hx_b in range(22, 42, 5):
        cv.vline(hx_b, 24, 32, fl[5])
        cv.px(hx_b, 33, og[5])
    cv.rect(28, 33, 35, 44, og[4])
    cv.rect(30, 35, 33, 43, og[5])
    for x in range(0, 18):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(46, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(18, 46):
        cv.px(x, 44, cr[5])
        cv.px(x, 45, st[4])
        cv.px(x, 46, st[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "pr_canopy_amber_4w", "name": "선사 호박석·약초 덩굴 치유사 캐노피 문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 34. pr_addon_dino_rib_2w (2x2 = 32x32, prop_addon, grounded=True: Dinosaur Trophy Skull & Spear Rack)
    cv = Canvas(2, 2, pal)
    cv.rect(4, 28, 27, 29, st[2])
    cv.rect(3, 30, 28, 30, pv[0])
    cv.rect(4, 31, 27, 31, asph[1])
    # Lashed cedar trophy posts
    cv.rect(6, 8, 8, 28, fw[3])
    cv.rect(23, 8, 25, 28, fw[3])
    cv.hline(5, 26, 11, fw[4])
    # Horned dinosaur skull trophy mounted in center (`x=10..21, y=6..19`)
    cv.rect(10, 9, 21, 17, cr[5])
    cv.rect(11, 10, 20, 15, cr[6])
    cv.line(10, 9, 5, 4, cr[6])
    cv.line(21, 9, 26, 4, cr[5])
    cv.rect(12, 12, 13, 14, asph[1])
    cv.rect(18, 12, 19, 14, asph[1])
    for tx_f in range(12, 20, 2):
        cv.vline(tx_f, 18, 20, cr[6])
    out.append(({"id": "pr_addon_dino_rib_2w", "name": "선사 뿔공룡 두개골 전리품 걸이대", "role": "prop_addon", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    return out


# ---------------------------------------------------------------------------
# 5 Multi-Topology Prehistoric Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. pr-bgen-mammoth-chieftain-greathall (cruciform_portico, XL 16x11 = 176 cells)
        {
            "id": "pr-bgen-mammoth-chieftain-greathall",
            "name": "매머드 갈비뼈 대족장 연회장",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "대족장 연회장",
                "en": "MAMMOTH GREATHALL",
                "ja": "大族長マンモス館",
                "zh": "猛犸大酋长厅",
            },
            "passableCells": [
                [0, 8], [1, 8], [2, 8], [3, 8], [4, 8], [11, 8], [12, 8], [13, 8], [14, 8], [15, 8],
                [0, 9], [1, 9], [2, 9], [3, 9], [4, 9], [11, 9], [12, 9], [13, 9], [14, 9], [15, 9],
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10], [11, 10], [12, 10], [13, 10], [14, 10], [15, 10],
            ],
            "tags": ["prehistoric", "mammoth", "chieftain", "greathall", "tribal"],
            "description": "거대 매머드 상아·갈비뼈 지붕 용마루와 두꺼운 억새 이엉 사면 아래 주술 토템 기둥 대현관과 거석 계단이 돌출된 대족장 연회장",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA", "pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"part": "pr_crown_mammoth_tusks_4w", "x": 6, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 2, "y": 4},
                {"part": "pr_win_bone_totem", "x": 4, "y": 4},
                {"part": "pr_win_bone_totem", "x": 11, "y": 4},
                {"part": "pr_win_bone_totem", "x": 13, "y": 4},
                # 1F Log & Basalt Nave + Flanking Open Log-Bone Piloti Verandas
                {"part": "pr_piloti_log_3w", "x": 0, "y": 6},
                {"part": "pr_wall_log1f_mA", "x": 3, "y": 6},
                {"part": "pr_wall_log1f_mB", "x": 4, "y": 6},
                {"part": "pr_wall_log1f_mA", "x": 5, "y": 6},
                {"part": "pr_wall_log1f_mA", "x": 10, "y": 6},
                {"part": "pr_wall_log1f_mB", "x": 11, "y": 6},
                {"part": "pr_wall_log1f_mA", "x": 12, "y": 6},
                {"part": "pr_piloti_log_3w", "x": 13, "y": 6},
                # Projecting Mammoth-Skull Portico + Unbroken Totem Columns + Megalithic Steps
                {"macro": "gable_wing", "x": 6, "y": 2, "valley": "pr_gable_valley_4w", "slope": "pr_gable_slope_4w", "slopeRows": 0, "front": "pr_gable_front_4w"},
                {"part": "pr_portal_mammoth_4w", "x": 6, "y": 6},
                {"part": "pr_terrace_megalith_stair_6w", "x": 5, "y": 9},
                {"part": "pr_porch_col_totem_3h", "x": 6, "y": 6},
                {"part": "pr_porch_col_totem_3h", "x": 9, "y": 6},
            ],
        },
        # 2. pr-bgen-obsidian-ziggurat-altar (terrace_acropolis, L 14x10 = 140 cells)
        {
            "id": "pr-bgen-obsidian-ziggurat-altar",
            "name": "흑요석 태양 화산 제단",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "흑요석 태양제단",
                "en": "OBSIDIAN SUN ALTAR",
                "ja": "黒曜石太陽祭壇",
                "zh": "黑曜石太阳祭坛",
            },
            "passableCells": [
                [0, 0], [0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [0, 6], [0, 7],
                [13, 0], [13, 1], [13, 2], [13, 3], [13, 4], [13, 5], [13, 6], [13, 7],
                [5, 8], [6, 8], [7, 8], [8, 8], [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["prehistoric", "obsidian", "ziggurat", "altar", "volcano"],
            "description": "현무암·흑요석 거석 축대와 광폭 제단 돌계단 위로 화톳불 삼석탑 성소문과 교차 상아 태양토템이 솟은 화산 제단",
            "stamps": [
                {"macro": "ridge_span", "x": 1, "y": 1, "w": 12, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"part": "pr_crown_mammoth_tusks_4w", "x": 5, "y": 0},
                {"macro": "wall_span", "x": 1, "y": 4, "w": 12, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 3, "y": 4},
                {"part": "pr_win_bone_totem", "x": 10, "y": 4},
                {"macro": "wall_span", "x": 1, "y": 6, "w": 12, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                {"part": "pr_portal_obsidian_altar_4w", "x": 5, "y": 5},
                # 2-tier Megalithic Basalt & Obsidian Acropolis + Wide Central Altar Stair
                {"part": "pr_terrace_basalt_wall_2w", "x": 0, "y": 8},
                {"part": "pr_terrace_basalt_wall_2w", "x": 2, "y": 8},
                {"part": "pr_terrace_megalith_stair_6w", "x": 4, "y": 8},
                {"part": "pr_terrace_basalt_wall_2w", "x": 10, "y": 8},
                {"part": "pr_terrace_basalt_wall_2w", "x": 12, "y": 8},
            ],
        },
        # 3. pr-bgen-cliff-ropebridge-lodge (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "pr-bgen-cliff-ropebridge-lodge",
            "name": "절벽 공룡조련사 쌍둥이 움집",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 10, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 7, "w": 2, "h": 1},
            "labels": {
                "ko": "공룡조련사 움집",
                "en": "RAPTOR CLIFF LODGE",
                "ja": "恐竜調教師の双子館",
                "zh": "驯龙师悬崖双屋",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["prehistoric", "dinosaur", "tamer", "ropebridge", "lodge"],
            "description": "1층 공룡 협곡 통로가 열리고 2층 통나무·덩굴 출렁다리가 동·서 조련사 움집 타워를 연결하는 절벽 거점",
            "stamps": [
                # West Cliff Lodge (x=0..4)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_chimney_kiln_2w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB", "pr_wall_ochre2f_mA"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 2, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mB", "pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 6},
                {"part": "pr_win_bone_totem", "x": 3, "y": 6},
                {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                # East Cliff Lodge (x=9..13)
                {"macro": "ridge_span", "x": 9, "y": 1, "w": 5, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_crown_mammoth_tusks_4w", "x": 9, "y": 0},
                {"macro": "wall_span", "x": 9, "y": 4, "w": 5, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB", "pr_wall_ochre2f_mA"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 11, "y": 4},
                {"macro": "wall_span", "x": 9, "y": 6, "w": 5, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mB", "pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_wall_log1f_r", "x": 13, "y": 8},
                {"part": "pr_portal_mammoth_4w", "x": 9, "y": 7},
                # 2F Canyon Log & Vine Rope-Bridge (x=5..8, y=4..6)
                {"part": "pr_skybridge_rope_4w", "x": 5, "y": 4},
            ],
        },
        # 4. pr-bgen-volcano-flint-courtyard (courtyard_u, L 14x10 = 140 cells)
        {
            "id": "pr-bgen-volcano-flint-courtyard",
            "name": "화산석 부싯돌 공방 부락",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "부싯돌 공방부락",
                "en": "FLINT FORGE COMPOUND",
                "ja": "火打石工房集落",
                "zh": "火山燧石工坊寨",
            },
            "passableCells": [
                [4, 8], [9, 8],
                [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "tags": ["prehistoric", "flint", "craft", "courtyard", "village"],
            "description": "화산석 화덕 연기구멍 굴뚝이 솟은 북측 대장채와 좌·우 통나무 석조 작업채가 ㄷ자 마당을 감싸는 부싯돌 공방 부락",
            "stamps": [
                # North Flint-Kiln Hall (x=0..13, y=1..7) + P9 Stone Kiln Smoke-Holes (y=0..1)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA", "pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_chimney_kiln_2w", "x": 2, "y": 0},
                {"part": "pr_chimney_kiln_2w", "x": 10, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mB", "pr_wall_ochre2f_mA"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 4, "y": 4},
                {"part": "pr_win_bone_totem", "x": 9, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
                {"part": "pr_portal_mammoth_4w", "x": 5, "y": 5},
                {"part": "pr_terrace_megalith_stair_6w", "x": 4, "y": 8},
                # Projecting West & East Knapping Workshop Wings (x=0..3 and x=10..13, y=3..9)
                {"macro": "ridge_span", "x": 0, "y": 3, "w": 4, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA"], "right": "pr_wall_ochre2f_mB"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 6},
                {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                {"macro": "ridge_span", "x": 10, "y": 3, "w": 4, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 10, "y": 6, "w": 4, "left": "pr_wall_ochre2f_mB", "mids": ["pr_wall_ochre2f_mA"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 12, "y": 6},
                {"macro": "wall_span", "x": 10, "y": 8, "w": 4, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
            ],
        },
        # 5. pr-bgen-totem-shaman-watchtower (asymmetric_tower_l, L 12x10 = 120 cells)
        {
            "id": "pr-bgen-totem-shaman-watchtower",
            "name": "고대 거석 토템 무당 신전",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "거석 토템 신전",
                "en": "TOTEM SHAMAN TEMPLE",
                "ja": "巨石トーテム神殿",
                "zh": "巨石图腾祭司殿",
            },
            "passableCells": [
                [0, 8], [0, 9], [7, 8], [7, 9],
                [2, 8], [3, 8], [4, 8], [5, 8],
                [2, 9], [3, 9], [4, 9], [5, 9],
            ],
            "tags": ["prehistoric", "shaman", "totem", "temple", "watchtower"],
            "description": "3/4 이엉 사모지붕 주술 감시탑이 선돌 거석 기단 위에 솟고 좌측으로 적토 동굴벽화 본당과 제단 계단이 이어지는 무당 신전",
            "stamps": [
                # West Red-Ochre Mural Sanctuary Hall (x=0..8, y=1..7)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 4},
                {"part": "pr_win_bone_totem", "x": 6, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 9, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_mB"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "pr_gable_valley_4w", "slope": "pr_gable_slope_4w", "slopeRows": 0, "front": "pr_gable_front_4w"},
                {"part": "pr_portal_obsidian_altar_4w", "x": 2, "y": 5},
                {"part": "pr_terrace_megalith_stair_6w", "x": 1, "y": 8},
                # Forward-Projecting Pavilion-3/4 Shaman Watchtower (x=8..11, y=0..9)
                {"part": "pr_tower_base_megalith_4w", "x": 8, "y": 8},
                {"part": "pr_tower_shaft_ochre_4w", "x": 8, "y": 6},
                {"part": "pr_tower_shaft_ochre_4w", "x": 8, "y": 4},
                {"part": "pr_tower_shaman_thatch_4w", "x": 8, "y": 0},
            ],
        },
        # 6. ph-bgen-obsidian-knapper-hut (arcade_hall, M 8x7 = 56 cells)
        {
            "id": "ph-bgen-obsidian-knapper-hut",
            "name": "흑요석 석기·창촉 제작 움집",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {
                "ko": "흑요석 석기움집",
                "en": "OBSIDIAN KNAPPER",
                "ja": "黒曜石槍先工房",
                "zh": "黑曜石矛头工坊",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [5, 0], [6, 0], [7, 0],
                [1, 6], [6, 6],
            ],
            "tags": ["prehistoric", "obsidian", "knapper", "weapons", "arcade"],
            "description": "1층 좌·우 개방 작업칸에 흑요석 원석 모루와 창촉 거치대가 놓이고 중앙 삼석탑 화로문이 타오르는 석기 제작 움집",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA", "pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_chimney_kiln_2w", "x": 3, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 4},
                {"part": "pr_win_bone_totem", "x": 6, "y": 4},
                {"part": "pr_arcade_knapper_2w", "x": 0, "y": 5},
                {"part": "pr_portal_obsidian_altar_4w", "x": 2, "y": 4},
                {"part": "pr_arcade_knapper_2w", "x": 6, "y": 5},
            ],
        },
        # 7. ph-bgen-shaman-totem-sanctuary (asymmetric_tower_l, M 9x7 = 63 cells)
        {
            "id": "ph-bgen-shaman-totem-sanctuary",
            "name": "주술사 토템 성화 신당",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "토템 성화신당",
                "en": "SHAMAN FIRE SHRINE",
                "ja": "呪術師聖火祠堂",
                "zh": "萨满图腾圣火堂",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [3, 0], [4, 0],
                [0, 6], [2, 6], [3, 6],
            ],
            "tags": ["prehistoric", "shaman", "totem", "sanctuary", "fire"],
            "description": "우측 3/4 이엉 주술 감시탑과 좌측 흑요석 성화 제단 본당이 비대칭 ㄱ자로 맞물린 부족 주술사 성화 신당",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 0, "y": 4},
                {"part": "pr_portal_obsidian_altar_4w", "x": 1, "y": 3},
                {"part": "pr_stair_megalith_4w", "x": 1, "y": 6},
                # Forward-Projecting Shaman Totem Tower (x=5..8, y=0..6)
                {"part": "pr_tower_base_megalith_4w", "x": 5, "y": 5},
                {"part": "pr_tower_shaft_ochre_4w", "x": 5, "y": 3},
                {"part": "pr_tower_shaman_thatch_4w", "x": 5, "y": 0},
            ],
        },
        # 8. ph-bgen-mammoth-hide-tannery (canopy_annex, M 9x7 = 63 cells)
        {
            "id": "ph-bgen-mammoth-hide-tannery",
            "name": "매머드 가죽 건조·무두질 공방",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "매머드가죽 공방",
                "en": "MAMMOTH TANNERY",
                "ja": "マンモス革なめし処",
                "zh": "猛犸皮革鞣制坊",
            },
            "passableCells": [
                [0, 0], [3, 0], [4, 0], [5, 0], [6, 0], [7, 0], [8, 0],
                [0, 6], [3, 6], [8, 6], [5, 6], [6, 6],
            ],
            "tags": ["prehistoric", "tannery", "mammoth", "leather", "craft", "canopy"],
            "description": "팽팽하게 펼친 매머드 모피 건조틀 캐노피와 훈연 화덕 굴뚝, 뿔공룡 전리품 걸이대가 어우러진 무두질 공방",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA", "pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_chimney_kiln_2w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 4},
                {"part": "pr_win_bone_totem", "x": 2, "y": 4},
                {"part": "pr_addon_dino_rib_2w", "x": 1, "y": 5},
                {"part": "pr_canopy_tannery_4w", "x": 4, "y": 3},
                {"part": "pr_stair_megalith_4w", "x": 4, "y": 6},
            ],
        },
        # 9. ph-bgen-hearth-pit-cookhouse (cruciform_portico, M 8x7 = 56 cells)
        {
            "id": "ph-bgen-hearth-pit-cookhouse",
            "name": "부족 화덕 바비큐 공동 취사장",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "부족 화덕취사장",
                "en": "HEARTH COOKHOUSE",
                "ja": "部族火床炊事場",
                "zh": "部落火塘炊事屋",
            },
            "passableCells": [
                [0, 6], [1, 6], [6, 6], [7, 6],
                [3, 6], [4, 6],
            ],
            "tags": ["prehistoric", "cookhouse", "hearth", "feast", "portico"],
            "description": "매머드 두개골 박공과 전고 주술 토템 기둥 포티코 아래 장작 화덕 불빛이 새어 나오는 부족 공동 바비큐 취사장",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "pr_wall_ochre2f_l", "mids": ["pr_wall_ochre2f_mA", "pr_wall_ochre2f_mB"], "right": "pr_wall_ochre2f_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 4},
                {"part": "pr_win_bone_totem", "x": 6, "y": 4},
                {"macro": "gable_wing", "x": 2, "y": 0, "valley": "pr_gable_valley_1h_4w", "valleyH": 1, "slopeRows": 0, "front": "pr_gable_front_4w"},
                {"part": "pr_portal_mammoth_4w", "x": 2, "y": 3},
                {"part": "pr_stair_megalith_4w", "x": 2, "y": 6},
                {"part": "pr_porch_col_totem_3h", "x": 2, "y": 3},
                {"part": "pr_porch_col_totem_3h", "x": 5, "y": 3},
            ],
        },
        # 10. ph-bgen-hunter-trophy-lodge (courtyard_u, L 10x8 = 80 cells)
        {
            "id": "ph-bgen-hunter-trophy-lodge",
            "name": "공룡 뼈 장식 사냥꾼 합숙소",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "사냥꾼 합숙소",
                "en": "HUNTER TROPHY LODGE",
                "ja": "竜骨狩人の合宿所",
                "zh": "龙骨猎人宿营寨",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [7, 0], [8, 0], [9, 0],
                [4, 6], [5, 6], [4, 7], [5, 7],
            ],
            "tags": ["prehistoric", "hunter", "trophy", "dinosaur", "lodge", "courtyard"],
            "description": "거대 교차 상아 태양토템이 솟은 본채와 양측 통나무 침상 날개동이 ㄷ자 사냥 출정 마당을 이루는 사냥꾼 합숙소",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mB", "pr_roof_thatch_mA"], "right": "pr_roof_thatch_r"},
                {"part": "pr_crown_mammoth_tusks_4w", "x": 3, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
                {"part": "pr_portal_mammoth_4w", "x": 3, "y": 3},
                # West & East Hunter Bunk Wings (x=0..3 and x=6..9, y=3..7 -> open ㄷ courtyard at x=4..5, y=6..7)
                {"macro": "ridge_span", "x": 0, "y": 3, "w": 4, "left": "pr_roof_thatch_l", "mids": [], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mA", "pr_wall_log1f_mB"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 6},
                {"part": "pr_win_bone_totem", "x": 2, "y": 6},
                {"macro": "ridge_span", "x": 6, "y": 3, "w": 4, "left": "pr_roof_thatch_l", "mids": [], "right": "pr_roof_thatch_r"},
                {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 7, "y": 6},
                {"part": "pr_win_bone_totem", "x": 8, "y": 6},
            ],
        },
        # 11. ph-bgen-amber-medicine-hut (canopy_annex, M 8x7 = 56 cells)
        {
            "id": "ph-bgen-amber-medicine-hut",
            "name": "호박석 약초 치유사 움막",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "호박석 치유움막",
                "en": "AMBER MEDICINE HUT",
                "ja": "琥珀薬草癒し小屋",
                "zh": "琥珀草药医者庐",
            },
            "passableCells": [
                [0, 0], [3, 0], [4, 0], [5, 0], [6, 0], [7, 0],
                [0, 6], [1, 6], [2, 6], [7, 6], [4, 6], [5, 6],
            ],
            "tags": ["prehistoric", "amber", "medicine", "healer", "herb", "canopy"],
            "description": "황금빛 화석 호박석 등불과 양치 약초 덩굴 캐노피, 약탕 연기 화덕 굴뚝이 어우러진 부족 치유사 움막",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "pr_roof_thatch_l", "mids": ["pr_roof_thatch_mA", "pr_roof_thatch_mB"], "right": "pr_roof_thatch_r"},
                {"part": "pr_chimney_kiln_2w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "pr_wall_log1f_l", "mids": ["pr_wall_log1f_mB", "pr_wall_log1f_mA"], "right": "pr_wall_log1f_r"},
                {"part": "pr_win_bone_totem", "x": 1, "y": 4},
                {"part": "pr_win_bone_totem", "x": 2, "y": 4},
                {"part": "pr_canopy_amber_4w", "x": 3, "y": 3},
                {"part": "pr_stair_megalith_4w", "x": 3, "y": 6},
            ],
        },
    ]


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    built = build_parts(pal)
    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in built:
        pid = str(pdef["id"])
        png_path = PARTS_DIR / f"{pid}.png"
        im.save(png_path, format="PNG", optimize=True)
        rep = verify_part_image(png_path, pal)
        if not rep.ok:
            raise RuntimeError(f"Part {pid} failed palette/contour verification: {rep.errors}")
        entry = dict(pdef)
        entry["file"] = f"{pid}.png"
        parts_manifest.append(entry)

    kit_doc = {
        "kitId": "prehistoric-bgen-v1",
        "title": "선사 원시부족(prehistoric) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "매머드 상아·갈비뼈·억새이엉·흑요석 거석·적토 벽화 모듈 34종 + 11대 선사 부족 성소·공방 건축물",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["prehistoric", "primal", "mammoth", "obsidian", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    kit_path = OUT_ROOT / "kit.json"
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w6_prehistoric_bgen] generated {len(parts_manifest)} parts & {len(kit_doc['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
