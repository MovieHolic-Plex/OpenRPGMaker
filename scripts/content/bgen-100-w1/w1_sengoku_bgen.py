#!/usr/bin/env python3
"""Wave-1 Sengoku & Edo (`sengoku_edo`) Modular Building-Gen Kit (`se_*`) + 6 Compounds.

Strictly locked 100% to `harness/building-gen/palettes/sengoku-edo.json` (`pv=0, av=0, pb=0`).
Authors:
  - 30 crisp modular architectural parts in `tiledata/sengoku-edo/bgen-v1/parts/`
  - 6 genuinely diverse L/XL compounds across 6 distinct canonical topologies in `tiledata/sengoku-edo/bgen-v1/kit.json`:
      1. `se-bgen-tenshukaku-castle-keep` (`asymmetric_tower_l`, XL 15x12)
      2. `se-bgen-daimyo-goten-courtyard` (`courtyard_u`,        L  14x10)
      3. `se-bgen-machiya-noren-arcade`   (`arcade_hall`,        L  12x9)
      4. `se-bgen-kabuki-ryokan-skybridge` (`skybridge_twin`,    L  14x10)
      5. `se-bgen-shrine-romon-terrace`   (`terrace_acropolis`,  L  14x10)
      6. `se-bgen-samurai-dojo-cloister`  (`cloister_quad`,      L  12x10)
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

from building_gen.assemble import assemble_compound
from building_gen.gates import verify_parts_collection
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "sengoku-edo.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "sengoku-edo" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
KIT_JSON_PATH = OUT_ROOT / "kit.json"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `sengoku-edo.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Shared Sengoku-Edo Surface Shaders (Zero interior dark0 ink grid!)
# ---------------------------------------------------------------------------


def ibushi_kawara_px(cv: Canvas, x: int, y: int, y0: int, y1: int, *, seed: int = 1, shade_bias: int = 0) -> RGB:
    """Smoked silver-slate `이부시 기와 (ibushi-gawara)` 4px-fluted roof tiles (seamless mod 16)."""
    ib = cv.ramps["ibushi"]
    kaw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]

    ry = y - y0
    span = max(1, y1 - y0)
    v_frac = ry / span
    course = ry // 6
    cy = ry % 6
    fx = x % 4
    h = _hash2(x // 4, course, seed)

    if fx == 0:
        idx = 6 if v_frac < 0.30 else (5 if v_frac < 0.72 else 4)
    elif fx == 1:
        idx = 4 if v_frac < 0.50 else 3
    elif fx == 2:
        idx = 2 if v_frac < 0.65 else 1
    else:
        idx = 3 if v_frac < 0.45 else 2

    idx += shade_bias
    if cy == 5:
        idx += 1 if fx in (0, 1) else -1
    elif cy == 0 and fx in (2, 3):
        idx -= 1
    if cy in (1, 2) and fx == 0 and (h % 6 == 0):
        idx += 1

    # Keep strictly in ibushi[1..7] (never ibushi[0]!)
    idx = max(1, min(7, idx))
    if (h % 5 == 0) and 1 <= idx <= 6:
        return kaw[idx]
    if (h % 9 == 0) and 2 <= idx <= 6:
        return rt[min(6, idx)]
    return ib[idx]


def paint_ibushi_ridge_and_eave(cv: Canvas, x0: int, x1: int, *, ridge_y: int = 5, eave_y: int = 43) -> None:
    """Stacked silver-grey main ridge (`大棟`) with white shikkui mortar bands + hinoki/tomoe eaves."""
    ib = cv.ramps["ibushi"]
    rt = cv.ramps["rooftile"]
    wh = cv.ramps["white"]
    ced = cv.ramps["cedar"]
    cha = cv.ramps["cha"]
    st = cv.ramps["stone"]

    for x in range(x0, x1 + 1):
        m4 = x % 4
        # Stacked Japanese castle/goten main ridge laced with white shikkui mortar (`漆喰`)
        cv.px(x, ridge_y, ib[6] if m4 != 0 else ib[3])
        cv.px(x, ridge_y + 1, wh[5] if (x % 4 in (1, 2)) else ib[5])
        cv.px(x, ridge_y + 2, ib[4] if m4 != 0 else ib[2])
        cv.px(x, ridge_y + 3, wh[4] if (x % 8 in (2, 3)) else ib[2])

        # Eaves (`eave_y .. eave_y+4`, 100% opaque down to y=47!)
        cv.px(x, eave_y, ib[6] if m4 in (0, 1) else ib[3])
        # Round silver/white tomoe-gawara (`軒丸瓦`) eave end-caps
        cv.px(x, eave_y + 1, wh[5] if m4 == 0 else (ib[5] if m4 == 1 else ib[2]))
        # Unpainted hinoki rafter tips (`垂木`) over dark timber fascia
        cv.px(x, eave_y + 2, cha[7] if m4 == 0 else (ced[5] if m4 == 1 else ced[2]))
        cv.px(x, eave_y + 3, ced[3] if (x % 2 == 0) else ced[1])
        # Deep soffit shadow (`rt[0]` L=38.6 >= 24!)
        cv.px(x, eave_y + 4, rt[0] if m4 in (2, 3) else st[0])


def paint_gold_shachihoko(cv: Canvas, cx: int, y_base: int, facing_right: bool) -> None:
    """Gleaming gold-leaf `금샤치호코 (Kinshachi)` castle fish-tiger finial."""
    org = cv.ramps["orange"]
    yl = cv.ramps["yellow"]
    d = 1 if facing_right else -1
    pts = [
        (-d, -6, org[5]),
        (0, -6, yl[5]),
        (-d, -5, org[4]),
        (0, -5, org[5]),
        (0, -4, org[5]),
        (d, -4, yl[4]),
        (-d, -3, org[3]),
        (0, -3, org[5]),
        (d, -3, org[4]),
        (0, -2, org[4]),
        (d, -2, org[5]),
        (-d, -1, yl[3]),
        (0, -1, org[4]),
        (d, -1, org[3]),
        (0, 0, cv.ramps["ibushi"][5]),
    ]
    for dx, dy, col in pts:
        cv.px(cx + dx, y_base + dy, col)


def _gable_diag_ibushi_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal-course ibushi-gawara for `4w` (`64px`) cross-gables."""
    ib = cv.ramps["ibushi"]
    kaw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]
    wh = cv.ramps["white"]

    if x == 0:
        return ib[4]
    if x == 1:
        return ib[7] if (y % 4 != 0) else wh[5]
    if x == 62:
        return ib[3] if (y % 4 != 0) else rt[1]
    if x == 63:
        return rt[0]

    r_joint = (y % 4) == 0
    if x == 30:
        return ib[5] if r_joint else wh[6]
    if x == 31:
        return ib[4] if r_joint else ib[7]
    if x == 32:
        return ib[2] if r_joint else ib[4]
    if x == 33:
        return rt[0] if (y % 4 in (0, 3)) else ib[1]

    dx = int(round(abs(x - 31.5)))
    shift = int(round(dx * 0.75))
    d = y - shift
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` silver-slate slope (mean L ~ 166)
        if c_mod == 0:
            return ib[4] if sx == 0 else ib[5]
        if c_mod == 3:
            return ib[7] if sx in (1, 2) else ib[6]
        if sx == 0:
            return kaw[5]
        return ib[7] if (c_mod == 1 and sx in (1, 2)) else ib[6]
    else:
        # Shaded East `╲` slope (mean L ~ 84 -> delta > +80!)
        if c_mod == 0:
            return rt[0] if sx == 0 else ib[1]
        if c_mod == 3:
            return ib[3] if sx in (1, 2) else ib[2]
        if sx == 0:
            return ib[1]
        return ib[3] if (c_mod == 2 and sx == 1 and course == 0) else ib[2]


def shikkui_plaster_px(cv: Canvas, x: int, y: int, *, shade: int = 0, seed: int = 13) -> RGB:
    """Pure dazzling white Japanese `백회벽 (Shikkui)` lime plaster."""
    wh = cv.ramps["white"]
    cw = cv.ramps["coolwhite"]
    crm = cv.ramps["cream"]
    h = _hash2(x // 3, y // 3, seed)
    base = max(2, min(6, 6 + shade))
    if y in (0, 1):
        return wh[max(1, base - 3)]
    if y == 2:
        return cw[max(1, min(5, base - 2))]
    if (h % 8 == 0):
        return crm[min(6, base)]
    if (h % 5 == 0):
        return cw[min(5, base - 1)]
    return wh[base]


def ishigaki_stone_px(cv: Canvas, x: int, y: int, *, seed: int = 31) -> RGB:
    """16px-wrapping polygonal `이시가키 (Ishigaki)` castle granite boulder courses (zero dark0 ink!)."""
    st = cv.ramps["stone"]
    fl = cv.ramps["flagstone"]
    ib = cv.ramps["ibushi"]

    course = y // 5
    cy = y % 5
    splits = ((1, 9), (5, 13), (2, 11), (6, 14), (0, 8))
    j0, j1 = splits[(course + seed) % len(splits)]
    lx = (x + (1 if cy >= 3 else 0)) % 16  # subtle polygonal diagonal batter!
    is_joint = (cy == 4) or (lx in (j0, j1))
    b_id = 0 if (j0 <= lx < j1) else 1
    h = _hash2(b_id + (x // 16) * 5, course, seed)

    if is_joint:
        return st[1] if cy == 4 else ib[2]
    if cy == 0:
        return st[5] if (h % 2 == 0) else fl[5]
    if (h % 3 == 0):
        return fl[3] if (lx + cy) % 2 == 0 else st[3]
    return st[4] if (lx + cy) % 3 != 0 else fl[4]


def paint_dark_ishigaki_plinth(cv: Canvas, x0: int, x1: int, y_bot: int) -> None:
    """Grounded dark granite foundation (`y_bot-3 .. y_bot`, `P8` mean L ~ 50 <= 95, safe L >= 39!)."""
    st = cv.ramps["stone"]
    fl = cv.ramps["flagstone"]
    for x in range(x0, x1 + 1):
        joint = (x % 7 == 0) and (x0 < x < x1)
        cv.px(x, y_bot - 3, st[4] if not joint else st[2])
        cv.px(x, y_bot - 2, fl[2] if not joint else st[1])
        cv.px(x, y_bot - 1, st[1] if not joint else st[0])
        cv.px(x, y_bot, st[0])


def paint_hinoki_post_v(cv: Canvas, x0: int, y0: int, y1: int, width: int = 4, *, vermilion: bool = False) -> None:
    """3D chamfered Hinoki (`노송나무`) or Shrine Vermilion (`주칠`) structural post."""
    if vermilion:
        mp = cv.ramps["maple"]
        aka = cv.ramps["aka"]
        prof4 = [aka[5], mp[4], mp[3], mp[1]]
        prof6 = [aka[5], mp[5], mp[4], mp[3], mp[2], mp[1]]
    else:
        cha = cv.ramps["cha"]
        ced = cv.ramps["cedar"]
        prof4 = [cha[6], cha[5], ced[3], ced[1]]
        prof6 = [cha[7], cha[6], cha[5], ced[4], ced[3], ced[1]]
    prof = prof6 if width >= 6 else prof4
    for y in range(y0, y1 + 1):
        for dx in range(min(width, len(prof))):
            cv.px(x0 + dx, y, prof[dx])


def paint_chochin_lantern(cv: Canvas, cx: int, y_top: int) -> None:
    """Glowing red-and-amber Edo `초롱 (Chochin)` paper lantern."""
    org = cv.ramps["orange"]
    mp = cv.ramps["maple"]
    ku = cv.ramps["kuro"]
    cv.hline(cx - 1, cx + 1, y_top, ku[2])
    for dy, hw in ((1, 2), (2, 2), (3, 2), (4, 2)):
        for dx in range(-hw, hw + 1):
            col = org[5] if (abs(dx) == 0 and dy in (2, 3)) else (org[4] if dy in (2, 3) and abs(dx) <= 1 else mp[4])
            cv.px(cx + dx, y_top + dy, col)
    cv.hline(cx - 1, cx + 1, y_top + 5, ku[2])


def paint_edo_wooden_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Textless keyaki/hinoki wooden signboard plaque with gold-mon emblem (`signSlot`)."""
    cha = cv.ramps["cha"]
    org = cv.ramps["orange"]
    ku = cv.ramps["kuro"]
    cv.rect(x0, y0, x1, y1, ku[2])
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, cha[5])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, cha[6])
    mcx, mcy = (x0 + x1) // 2, (y0 + y1) // 2
    cv.rect(mcx - 1, mcy - 1, mcx + 1, mcy + 1, org[5])
    cv.px(mcx - 4, mcy, ku[2])
    cv.px(mcx + 4, mcy, ku[2])


# ---------------------------------------------------------------------------
# 1. Roof & Chidori-Hafu Gable Parts (7 parts)
# ---------------------------------------------------------------------------


def make_roof_and_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    ib = pal.ramps["ibushi"]
    rt = pal.ramps["rooftile"]
    wh = pal.ramps["white"]
    org = pal.ramps["orange"]
    cha = pal.ramps["cha"]
    ced = pal.ramps["cedar"]
    ku = pal.ramps["kuro"]

    # 1. se_roof_ibushi_l (2x3 = 32x48, hip_34, 27px West side eave + gold Kinshachi!)
    cv_l = Canvas(2, 3, pal)
    for y in range(9, 43):
        for x in range(32):
            cv_l.px(x, y, ibushi_kawara_px(cv_l, x, y, 9, 42, seed=201))
    paint_ibushi_ridge_and_eave(cv_l, 0, 31, ridge_y=5, eave_y=43)

    for y in range(0, 43):
        if y < 5:
            cv_l.hline(0, 31, y, None)
            continue
        if y < 21:
            t_up = (y - 5) / 16.0
            outer_edge = int(round(((1.0 - t_up) ** 1.12) * 24))
            if outer_edge > 0:
                cv_l.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # 27px straight vertical side eave y=21..47!

        t_rib = (y - 5) / 37.0
        hip_rib = int(round(25 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                # White shikkui hip ridge lacing (`隅棟`)
                cv_l.px(x, y, wh[6] if (y % 3 != 0) else ib[6])
            elif x == hip_rib + 1:
                cv_l.px(x, y, ib[6] if (y % 4 != 0) else ib[4])
            elif x == hip_rib + 2 and y >= 8:
                cv_l.px(x, y, ib[3])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_l.px(x, y, wh[5] if y in (21, 22) else ib[7])
                else:
                    hb = (y - 5) % 3
                    vt = ((x + (y // 3) * 2) % 4) == 0
                    if hb == 2:
                        cv_l.px(x, y, ib[4] if not vt else ib[3])
                    elif hb == 0:
                        cv_l.px(x, y, ib[7] if not vt else ib[6])
                    else:
                        cv_l.px(x, y, ib[6] if not vt else ib[5])
    paint_gold_shachihoko(cv_l, 24, 5, facing_right=False)
    cv_l.vline(0, 43, 47, ib[4])
    out.append((
        {
            "id": "se_roof_ibushi_l",
            "name": "전국·에도 이부시 기와·금샤치호코 지붕 좌측",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_l.to_image(),
    ))

    # 2. se_roof_ibushi_mA (1x3 = 16x48)
    cv_ma = Canvas(1, 3, pal)
    for y in range(9, 43):
        for x in range(16):
            cv_ma.px(x, y, ibushi_kawara_px(cv_ma, x, y, 9, 42, seed=203))
    paint_ibushi_ridge_and_eave(cv_ma, 0, 15, ridge_y=5, eave_y=43)
    out.append((
        {"id": "se_roof_ibushi_mA", "name": "전국·에도 이부시 기와 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. se_roof_ibushi_mB (1x3 = 16x48 — mini Chidori-hafu `치도리하후` triangular dormer!)
    cv_mb = Canvas(1, 3, pal)
    for y in range(9, 43):
        for x in range(16):
            cv_mb.px(x, y, ibushi_kawara_px(cv_mb, x, y, 9, 42, seed=293))
    paint_ibushi_ridge_and_eave(cv_mb, 0, 15, ridge_y=5, eave_y=43)
    # Sculpted small triangular white-shikkui chidori-hafu dormer (`x=2..13, y=24..38`)
    for dy in range(0, 13):
        hw = min(6, 1 + dy // 2)
        yy = 25 + dy
        for xx in range(8 - hw, 8 + hw):
            if abs(xx - 7.5) >= hw - 1.2:
                cv_mb.px(xx, yy, wh[6] if xx < 8 else wh[4])
            elif dy <= 2:
                cv_mb.px(xx, yy, org[5])
            elif yy >= 35:
                cv_mb.px(xx, yy, ced[2])
            else:
                cv_mb.px(xx, yy, wh[5] if xx % 2 == 0 else ku[3])
    out.append((
        {"id": "se_roof_ibushi_mB", "name": "전국·에도 이부시 기와 지붕 중앙 B (소박공)", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. se_roof_ibushi_r (2x3 = 32x48, hip_34, 27px East side eave + gold Kinshachi!)
    cv_r = Canvas(2, 3, pal)
    for y in range(9, 43):
        for x in range(32):
            cv_r.px(x, y, ibushi_kawara_px(cv_r, x, y, 9, 42, seed=207))
    paint_ibushi_ridge_and_eave(cv_r, 0, 31, ridge_y=5, eave_y=43)

    for y in range(0, 43):
        if y < 5:
            cv_r.hline(0, 31, y, None)
            continue
        if y < 21:
            t_up = (y - 5) / 16.0
            outer_inset = int(round(((1.0 - t_up) ** 1.12) * 24))
            x_end = 31 - outer_inset
            if x_end < 31:
                cv_r.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31

        t_rib = (y - 5) / 37.0
        rib_r = 31 - int(round(25 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_r.px(x, y, ib[5] if (y % 3 != 0) else ib[3])
            elif x == rib_r:
                cv_r.px(x, y, rt[1])
            elif x > rib_r:
                if x == x_end:
                    cv_r.px(x, y, rt[0])
                else:
                    hb = (y - 5) % 3
                    vt = ((x + (y // 3) * 2) % 4) == 0
                    if hb == 2:
                        cv_r.px(x, y, rt[0] if not vt else ib[1])
                    elif hb == 0:
                        cv_r.px(x, y, ib[3] if not vt else ib[2])
                    else:
                        cv_r.px(x, y, ib[2] if not vt else rt[1])
    paint_gold_shachihoko(cv_r, 7, 5, facing_right=True)
    cv_r.vline(31, 43, 47, rt[0])
    out.append((
        {
            "id": "se_roof_ibushi_r",
            "name": "전국·에도 이부시 기와·금샤치호코 지붕 우측",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_r.to_image(),
    ))

    # 5. se_gable_valley_4w (4x2 = 64x32, `^` valley join)
    cv_gv = Canvas(4, 2, pal)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yt = int(round(dx * 0.88))
        for y in range(yt, 32):
            if y == yt:
                cv_gv.px(x, y, ib[3] if x < 32 else rt[0])
            elif y == yt + 1 and x not in (30, 31, 32, 33):
                cv_gv.px(x, y, wh[5] if x < 30 else ib[2])
            else:
                cv_gv.px(x, y, _gable_diag_ibushi_px(cv_gv, x, y))
    out.append((
        {"id": "se_gable_valley_4w", "name": "전국·에도 4칸 치도리 박공 골(^) 결합", "role": "gable_valley", "w": 4, "h": 2},
        cv_gv.to_image(),
    ))

    # 6. se_gable_slope_4w (4x1 = 64x16)
    cv_gs = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv_gs.px(x, y, _gable_diag_ibushi_px(cv_gs, x, y))
    out.append((
        {"id": "se_gable_slope_4w", "name": "전국·에도 4칸 사선 이부시 기와 사면", "role": "gable_slope", "w": 4, "h": 1},
        cv_gs.to_image(),
    ))

    # 7. se_gable_front_4w (4x2 = 64x32, Chidori-hafu / Irimoya Pediment + Gegyo Gold Pendant + Renji Lattice!)
    cv_gf = Canvas(4, 2, pal)
    for y in range(5, 29):
        for x in range(2, 62):
            cv_gf.px(x, y, shikkui_plaster_px(cv_gf, x, y, shade=0, seed=219))

    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))
        is_left = x < 32
        for y in range(32):
            if y < barge_y:
                cv_gf.px(x, y, _gable_diag_ibushi_px(cv_gf, x, y))
            elif y == barge_y:
                cv_gf.px(x, y, ib[2] if is_left else rt[0])
            elif y in (barge_y + 1, barge_y + 2):
                # Crisp white shikkui bargeboard (`白漆喰破風板`)
                cv_gf.px(x, y, wh[6] if is_left else wh[5])
            elif y == barge_y + 3:
                cv_gf.px(x, y, ced[3] if is_left else ced[2])
            elif y == barge_y + 4 and 2 <= x <= 61 and y <= 27:
                cv_gf.px(x, y, wh[3])
            elif x < 2 or x > 61:
                cv_gf.px(x, y, None)

    # Hinoki tie-beam & white shikkui frieze at bottom (`y=28..31`, `x=2..61`, 100% opaque for C5!)
    for x in range(2, 62):
        cv_gf.px(x, 28, cha[6] if x < 48 else cha[5])
        cv_gf.px(x, 29, ced[3] if (x % 8 != 4) else org[4])  # kugikakushi gold nail-covers!
        cv_gf.px(x, 30, ced[2])
        cv_gf.px(x, 31, ku[2])

    paint_hinoki_post_v(cv_gf, 2, 25, 31, width=3)
    paint_hinoki_post_v(cv_gf, 59, 25, 31, width=3)
    # Central castle/goten vertical renji-mado (`連子窓`) lattice (`x=24..39, y=15..26`)
    cv_gf.rect(23, 14, 40, 26, ced[3])
    for y in range(15, 26):
        for x in range(24, 40):
            cv_gf.px(x, y, cha[6] if (x % 2 == 0) else ku[2])
    # Golden Gegyo (`懸魚`) apex pendant (`x=29..34, y=5..10`) + Oni-gawara ridge cap (`y=0..2`)
    for dx_g, dy_g, col in [
        (31, 0, ib[6]), (32, 0, ib[5]), (30, 1, org[5]), (31, 1, org[5]), (32, 1, org[4]), (33, 1, org[4]),
        (31, 6, org[5]), (32, 6, org[5]), (30, 7, org[5]), (31, 7, org[4]), (32, 7, org[4]), (33, 7, org[3]),
        (31, 8, org[5]), (32, 8, org[4]),
    ]:
        cv_gf.px(dx_g, dy_g, col)

    out.append((
        {"id": "se_gable_front_4w", "name": "전국·에도 4칸 치도리하후 백회·현어 박공 정면", "role": "gable_front", "w": 4, "h": 2},
        cv_gf.to_image(),
    ))
    return out


# ---------------------------------------------------------------------------
# 2. Shikkui Walls, Ishigaki / Namako Plinths, Hisashi Bands & Hinoki Pillar (12 parts)
# ---------------------------------------------------------------------------


def make_wall_band_and_column_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    wh = pal.ramps["white"]
    cha = pal.ramps["cha"]
    ced = pal.ramps["cedar"]
    ku = pal.ramps["kuro"]
    st = pal.ramps["stone"]
    ib = pal.ramps["ibushi"]
    rt = pal.ramps["rooftile"]
    org = pal.ramps["orange"]

    def _paint_shikkui_2f(cv: Canvas, x0: int, x1: int, seed: int, with_sama: bool = False) -> None:
        for y in range(32):
            for x in range(x0, x1 + 1):
                if y in (25, 26):
                    cv.px(x, y, ced[4] if y == 25 else ced[2])
                elif y >= 27:
                    # Subtle charred-cedar yakisugi skirt trim
                    cv.px(x, y, ku[3] if (x % 3 == 0) else ku[2])
                else:
                    cv.px(x, y, shikkui_plaster_px(cv, x, y, shade=0, seed=seed))
        if with_sama:
            # Subtle castle rectangular/square `狭間 (sama)` loophole framed in raised shikkui & stone sill
            cv.rect(5, 11, 10, 15, wh[6])
            cv.rect(6, 12, 9, 14, st[1])
            cv.rect(7, 12, 8, 14, ku[2])
            cv.hline(5, 10, 16, st[3])

    # 8..11. se_wall_shikkui_l / mA / mB / r (1x2 = 16x32)
    cv_sl = Canvas(1, 2, pal)
    _paint_shikkui_2f(cv_sl, 2, 15, seed=21)
    paint_hinoki_post_v(cv_sl, 2, 0, 31, width=3)
    out.append(({"id": "se_wall_shikkui_l", "name": "전국·에도 순백 백회벽(漆喰) 상층 좌측", "role": "wall_left", "w": 1, "h": 2}, cv_sl.to_image()))

    cv_sma = Canvas(1, 2, pal)
    _paint_shikkui_2f(cv_sma, 0, 15, seed=27, with_sama=False)
    out.append(({"id": "se_wall_shikkui_mA", "name": "전국·에도 순백 백회벽 상층 중앙 A", "role": "wall_mid", "w": 1, "h": 2}, cv_sma.to_image()))

    cv_smb = Canvas(1, 2, pal)
    _paint_shikkui_2f(cv_smb, 0, 15, seed=43, with_sama=True)
    out.append(({"id": "se_wall_shikkui_mB", "name": "전국·에도 백회벽 총안구(사마) 상층 중앙 B", "role": "wall_mid", "w": 1, "h": 2}, cv_smb.to_image()))

    cv_sr = Canvas(1, 2, pal)
    _paint_shikkui_2f(cv_sr, 0, 13, seed=33)
    paint_hinoki_post_v(cv_sr, 11, 0, 31, width=3)
    out.append(({"id": "se_wall_shikkui_r", "name": "전국·에도 순백 백회벽(漆喰) 상층 우측", "role": "wall_right", "w": 1, "h": 2}, cv_sr.to_image()))

    # 12, 13, 15. se_wall_ishigaki_l / mA / r (1x2 = 16x32, grounded=True — full-height battered polygonal ishigaki + sangizumi quoins!)
    for suffix, role_s, label_ko, x0, x1 in [
        ("l", "wall_left", "좌측", 2, 15),
        ("mA", "wall_mid", "중앙 A", 0, 15),
        ("r", "wall_right", "우측", 0, 13),
    ]:
        cv_ig = Canvas(1, 2, pal)
        for y in range(28):
            for x in range(x0, x1 + 1):
                if y == 0:
                    cv_ig.px(x, y, st[6])
                elif y == 1:
                    cv_ig.px(x, y, st[4])
                else:
                    cv_ig.px(x, y, ishigaki_stone_px(cv_ig, x, y - 2, seed=77))
        # Sangizumi (`算木積み`) alternating long-and-short dressed corner granite blocks on l/r
        if suffix == "l":
            for ci, qy0 in enumerate((2, 7, 12, 17, 22)):
                qw = 7 if ci % 2 == 0 else 4
                cv_ig.rect(2, qy0, 2 + qw, min(27, qy0 + 4), st[5] if ci % 2 == 0 else st[4])
                cv_ig.hline(2, 2 + qw, min(27, qy0 + 4), st[2])
        elif suffix == "r":
            for ci, qy0 in enumerate((2, 7, 12, 17, 22)):
                qw = 7 if ci % 2 == 0 else 4
                cv_ig.rect(13 - qw, qy0, 13, min(27, qy0 + 4), st[3] if ci % 2 == 0 else st[2])
                cv_ig.hline(13 - qw, 13, min(27, qy0 + 4), st[1])
        paint_dark_ishigaki_plinth(cv_ig, x0, x1, 31)
        out.append((
            {
                "id": f"se_wall_ishigaki_{suffix}",
                "name": f"전국·에도 이시가키 석축·산기즈미 1층 {label_ko}",
                "role": role_s,
                "w": 1,
                "h": 2,
                "grounded": True,
            },
            cv_ig.to_image(),
        ))

    # 14. se_wall_namako_mB (1x2 = 16x32, wall_mid, grounded=True — Edo namako-kabe diamond plaster wainscot!)
    cv_nm = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            if y < 12:
                cv_nm.px(x, y, shikkui_plaster_px(cv_nm, x, y, seed=89))
            elif y == 12:
                cv_nm.px(x, y, cha[5])
            else:
                # Iconic Namako-kabe (`海鼠壁` diagonal white plaster ridges on charcoal slate tiles!)
                diag = ((x + (y - 13)) % 6 == 0) or (((x - (y - 13)) % 6) == 0)
                cv_nm.px(x, y, wh[5] if diag else (ku[3] if (x + y) % 2 == 0 else ku[2]))
    paint_dark_ishigaki_plinth(cv_nm, 0, 15, 31)
    out.append((
        {
            "id": "se_wall_namako_mB",
            "name": "전국·에도 나마코벽(해삼벽)·백회 1층 중앙 B",
            "role": "wall_mid",
            "w": 1,
            "h": 2,
            "grounded": True,
        },
        cv_nm.to_image(),
    ))

    # 16..18. se_band_hisashi_l / m / r (1x1 = 16x16, silver kawara koshi-yane skirt roof)
    for suffix, role_s, label_ko, bx0, bx1, wx0, wx1 in [
        ("l", "band_left", "좌측", 1, 15, 2, 15),
        ("m", "band_mid", "중앙", 0, 15, 0, 15),
        ("r", "band_right", "우측", 0, 14, 0, 13),
    ]:
        cv_bh = Canvas(1, 1, pal)
        for x in range(wx0, wx1 + 1):
            cv_bh.px(x, 0, wh[5])
            cv_bh.px(x, 1, ced[3])
        for y in range(2, 10):
            for x in range(bx0, bx1 + 1):
                cv_bh.px(x, y, ibushi_kawara_px(cv_bh, x, y, 2, 9, seed=97))
        for x in range(bx0, bx1 + 1):
            m4 = x % 4
            cv_bh.px(x, 10, wh[5] if m4 == 0 else (ib[5] if m4 == 1 else rt[1]))
            cv_bh.px(x, 11, cha[6] if m4 == 0 else ced[3])
            cv_bh.px(x, 12, ced[1])
        for x in range(wx0, wx1 + 1):
            cv_bh.px(x, 13, st[2])
            cv_bh.px(x, 14, st[3])
            cv_bh.px(x, 15, st[4])
        out.append((
            {"id": f"se_band_hisashi_{suffix}", "name": f"전국·에도 이부시 눈썹처마(히사시) 띠 {label_ko}", "role": role_s, "w": 1, "h": 1},
            cv_bh.to_image(),
        ))

    # 19. se_col_hinoki_3h (1x3 = 16x48, porch_column, minShaftPx=42 — P10 + C5!)
    cv_col = Canvas(1, 3, pal)
    # `┬` Stepped Hinoki Masugumi (`斗栱`) bracket block (`y=0..4`, `x=3..12`)
    for x in range(3, 13):
        cv_col.px(x, 0, cha[7] if x <= 7 else cha[5])
        cv_col.px(x, 1, cha[6] if x <= 7 else ced[4])
    for x in range(4, 12):
        cv_col.px(x, 2, ced[4] if x <= 7 else ced[2])
        cv_col.px(x, 3, org[4] if x in (6, 7) else ku[2])  # gold-and-iron necking band
        cv_col.px(x, 4, cha[5])
    # Unbroken 3D chamfered Hinoki shaft (`y=5..41`, `x=5..10`) + soft shadow `x=11`
    h_prof = [cha[7], cha[6], cha[5], ced[4], ced[3], ced[1]]
    iron_prof = [ku[5], org[4], ku[3], org[4], ku[2], ku[1]]
    for y in range(5, 42):
        prof = iron_prof if y == 22 else h_prof
        for dx in range(6):
            cv_col.px(5 + dx, y, prof[dx])
        cv_col.px(11, y, st[2])
    # `┴` Dark granite Soishizue (`礎石`) foundation block (`y=42..46`, `y=47` transparent onto plinth!)
    for x in range(4, 12):
        cv_col.px(x, 42, cu := (ku[4] if x <= 7 else ku[2]))  # bronze shoe collar (`根巻金具`)
    for x in range(3, 13):
        cv_col.px(x, 43, st[5] if x <= 6 else (st[4] if x <= 9 else st[2]))
        cv_col.px(x, 44, st[4] if x <= 6 else (st[3] if x <= 9 else st[1]))
        cv_col.px(x, 45, st[2] if x <= 7 else st[1])
        cv_col.px(x, 46, st[0])
    out.append((
        {
            "id": "se_col_hinoki_3h",
            "name": "전국·에도 노송나무(히노키) 통기둥·두공·초석 3h",
            "role": "porch_column",
            "w": 1,
            "h": 3,
            "minShaftPx": 42,
        },
        cv_col.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 3. Windows, Karahafu/Romon Portals, Noren/Engawa, Skybridge, Terraces & Tenshu (11 parts)
# ---------------------------------------------------------------------------


def make_portal_arcade_and_special_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    ib = pal.ramps["ibushi"]
    rt = pal.ramps["rooftile"]
    wh = pal.ramps["white"]
    cha = pal.ramps["cha"]
    ced = pal.ramps["cedar"]
    ku = pal.ramps["kuro"]
    st = pal.ramps["stone"]
    org = pal.ramps["orange"]
    yl = pal.ramps["yellow"]
    mp = pal.ramps["maple"]
    aka = pal.ramps["aka"]
    nv = pal.ramps["navy"]
    bl = pal.ramps["blue"]
    flw = pal.ramps["floorwood"]

    # 20. se_win_renji_koshi (2x2 = 32x32, Edo renji-goshi lattice window with glowing shoji paper)
    cv_wk = Canvas(2, 2, pal)
    cv_wk.hline(3, 28, 3, ib[5])
    cv_wk.hline(3, 28, 4, wh[6])
    cv_wk.rect(4, 5, 27, 26, wh[5])
    cv_wk.rect(6, 7, 25, 24, ced[2])
    for y in range(8, 24):
        for x in range(7, 25):
            if x % 3 == 1 or y == 15:
                cv_wk.px(x, y, cha[5] if x < 16 else ced[3])
            else:
                cv_wk.px(x, y, yl[5] if (y < 15 and x < 18) else org[5])
    cv_wk.hline(4, 27, 27, cha[5])
    cv_wk.hline(5, 26, 28, st[2])
    out.append(({"id": "se_win_renji_koshi", "name": "전국·에도 렌지고시(연자격자)·장지창 2x2", "role": "window", "w": 2, "h": 2}, cv_wk.to_image()))

    # 21. se_portal_karahafu_goten (6x3 = 96x48, grand_portal, grounded=True — Curved Karahafu Daimyo/Castle Gate!)
    #     Transparent above the curved bell-arch eaves so the Karahafu silhouette stands in true 3D relief!
    cv_kg = Canvas(6, 3, pal)
    for x in range(0, 96):
        u = abs(x - 47.5) / 42.0
        arch_top = int(round(3 + (math.sin(min(1.0, u) * math.pi * 0.5) ** 1.55) * 11))
        r_start = max(0, arch_top - 4) if 5 <= x <= 90 else 14
        for y in range(r_start, 48):
            if 5 <= x <= 90 and y < arch_top:
                cv_kg.px(x, y, ibushi_kawara_px(cv_kg, x, y, 0, 13, seed=215))
            elif 5 <= x <= 90 and y == arch_top:
                cv_kg.px(x, y, org[5] if abs(x - 47.5) < 3.5 or u > 0.88 else wh[6])
            elif 5 <= x <= 90 and y == arch_top + 1:
                cv_kg.px(x, y, cha[6] if x < 48 else cha[5])
            elif 5 <= x <= 90 and y == arch_top + 2:
                cv_kg.px(x, y, ced[2])
            elif y < 22:
                if 20 <= x <= 75 and y <= 16:
                    cv_kg.px(x, y, ced[3] if y < 15 else cha[5])
                else:
                    cv_kg.px(x, y, shikkui_plaster_px(cv_kg, x, y, seed=211))
            else:
                cv_kg.px(x, y, ishigaki_stone_px(cv_kg, x, y - 22, seed=213))
    # Golden chrysanthemum crest at karahafu apex (`cx=47.5, cy=9.5`) + wooden signboard below (`y=15..20`)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9:
                cv_kg.px(47 + dx, 9 + dy, org[5] if (dx * dx + dy * dy <= 2) else yl[4])
    paint_edo_wooden_plaque(cv_kg, 35, 15, 60, 20)

    # Grand Hinoki-and-Iron Double Gate (`x=30..65, y=22..44`) + 4 Hinoki Pillars (`x=14, 24, 66, 76`)
    cv_kg.rect(29, 21, 66, 44, ced[2])
    for y in range(22, 45):
        for x in range(30, 66):
            if x in (47, 48):
                col = ku[2]
            elif y in (26, 33, 40) and (x % 4 == 0):
                col = org[4]  # gilt-bronze castle gate studs (`乳金具`)
            elif y in (25, 32, 39):
                col = ku[2]   # horizontal iron strap bands
            else:
                col = cha[5] if ((x // 3) % 2 == 0 and x < 48) else cha[4]
            cv_kg.px(x, y, col)
    for px0 in (14, 24, 66, 76):
        paint_hinoki_post_v(cv_kg, px0, 14, 42, width=5)
        cv_kg.rect(px0 - 1, 43, px0 + 5, 45, st[4])
    paint_chochin_lantern(cv_kg, 20, 22)
    paint_chochin_lantern(cv_kg, 74, 22)

    # Grounding plinth (`P8` outer dark ishigaki + `C6` Stair-Overbite bright granite threshold at `x=32..63`!)
    paint_dark_ishigaki_plinth(cv_kg, 0, 31, 47)
    paint_dark_ishigaki_plinth(cv_kg, 64, 95, 47)
    for x in range(32, 64):
        cv_kg.px(x, 44, st[6])
        cv_kg.px(x, 45, st[5])
        cv_kg.px(x, 46, st[4])
        cv_kg.px(x, 47, st[3])
    out.append((
        {
            "id": "se_portal_karahafu_goten",
            "name": "전국·에도 카라하후(당박공)·국화문 어전·성문 6x3",
            "role": "grand_portal",
            "w": 6,
            "h": 3,
            "grounded": True,
        },
        cv_kg.to_image(),
    ))

    # 22. se_portal_shrine_romon (6x3 = 96x48, grand_portal, grounded=True — Vermilion Shrine Romon + Shimenawa!)
    cv_rm = Canvas(6, 3, pal)
    # Warm cypress-bark `히와다부키 (Hiwadabuki)` upper eave (`y=0..8`) + vermilion bracket frieze (`y=9..13`)
    for y in range(0, 8):
        for x in range(96):
            course_b = y // 2
            cv_rm.px(x, y, cha[5] if (y == 0 or (x + course_b) % 5 == 0) else (cha[4] if y < 5 else ced[3]))
    cv_rm.hline(0, 95, 8, org[4])
    for y in range(9, 45):
        for x in range(96):
            if y < 14:
                cv_rm.px(x, y, mp[4] if (x % 4 in (0, 1)) else aka[4])
            elif 30 <= x <= 65:
                # Open sacred central shrine gateway with deep recessed sanctuary glow
                cv_rm.px(x, y, ced[1] if y < 24 else st[1])
            else:
                # Flanking vermilion Romon guardian lattice bays (`随身門`)
                in_niche = (10 <= x <= 23 or 72 <= x <= 85) and (19 <= y <= 36)
                if in_niche:
                    cv_rm.px(x, y, yl[4] if (x % 2 == 0 and y % 2 == 0) else ku[2])
                else:
                    cv_rm.px(x, y, mp[4] if y < 37 else wh[5])

    # Sacred twisted straw `시메나와 (Shimenawa)` rope (`x=28..67, y=16..20`) + white zig-zag `시데 (Shide)` + brass bell (`鈴`)!
    for x in range(28, 68):
        sag = int(round((1.0 - ((x - 47.5) / 20.0) ** 2) * 2.5))
        ry_s = 16 + sag
        cv_rm.px(x, ry_s, yl[5] if (x % 3 != 0) else yl[3])
        cv_rm.px(x, ry_s + 1, yl[4] if (x % 3 != 1) else cha[4])
    for sx_s in (34, 42, 53, 61):
        cv_rm.px(sx_s, 20, wh[6])
        cv_rm.px(sx_s + 1, 21, wh[6])
        cv_rm.px(sx_s, 22, wh[5])
        cv_rm.px(sx_s + 1, 23, wh[6])
    # Central golden shrine bell (`스즈`, `x=46..49, y=19..23`) + red/white bell rope (`y=24..40`)
    cv_rm.rect(46, 19, 49, 22, org[5])
    for y in range(23, 40):
        cv_rm.px(47, y, mp[4] if (y // 2) % 2 == 0 else wh[6])
        cv_rm.px(48, y, wh[5] if (y // 2) % 2 == 0 else mp[3])
    paint_edo_wooden_plaque(cv_rm, 37, 9, 58, 14)

    # 4 Vermilion Shrine Pillars (`x=3, 25, 66, 87`)
    for px0 in (3, 25, 66, 87):
        paint_hinoki_post_v(cv_rm, px0, 9, 42, width=5, vermilion=True)
        cv_rm.rect(px0 - 1, 43, px0 + 5, 45, st[4])

    paint_dark_ishigaki_plinth(cv_rm, 0, 31, 47)
    paint_dark_ishigaki_plinth(cv_rm, 64, 95, 47)
    for x in range(32, 64):
        cv_rm.px(x, 44, st[6])
        cv_rm.px(x, 45, st[5])
        cv_rm.px(x, 46, st[4])
        cv_rm.px(x, 47, st[3])
    out.append((
        {
            "id": "se_portal_shrine_romon",
            "name": "전국·에도 주칠 신사 누문(로몬)·금줄·방울 6x3",
            "role": "grand_portal",
            "w": 6,
            "h": 3,
            "grounded": True,
        },
        cv_rm.to_image(),
    ))

    # 23. se_arcade_machiya_noren (4x2 = 64x32, arcade_bay, grounded=True, inset=2!)
    #     1F Open Edo Machiya Storefront: 4-panel Indigo Noren Curtains + Hinoki Koshi + Sake Barrels!
    cv_mn = Canvas(4, 2, pal)
    for y in range(0, 28):
        for x in range(2, 62):
            cv_mn.px(x, y, flw[1] if y < 19 else (flw[3] if (x // 5 + y // 3) % 2 == 0 else flw[2]))
    # Warm lit shop interior doorway (`x=24..39, y=12..27`)
    cv_mn.rect(24, 12, 39, 27, yl[4])
    cv_mn.vline(31, 12, 27, cha[4])
    # 4-Panel Deep Indigo `노렌 (Noren)` Curtains hanging across `x=8..55, y=4..15` with white circular mon crests!
    for p_idx, nx0 in enumerate((8, 20, 33, 45)):
        nx1 = nx0 + 9
        for y in range(4, 15):
            for x in range(nx0, nx1 + 1):
                d_mon = math.hypot(x - (nx0 + 4.5), y - 9.5)
                if 1.8 <= d_mon <= 2.9:
                    col = wh[6]  # crisp non-text circular white family/shop mon!
                else:
                    col = nv[4] if (y < 8 and x < nx0 + 7) else (nv[3] if x < nx1 else nv[2])
                cv_mn.px(x, y, col)
    # Left hinoki display counter + ceramic tea/soy jars (`x=7..22, y=18..26`)
    cv_mn.rect(7, 18, 22, 20, cha[6])
    cv_mn.rect(7, 21, 22, 26, ced[3])
    # Right straw-wrapped Edo `코모다루 (Komodaru)` sake barrels (`x=42..55, y=17..26`)
    for bx0 in (42, 49):
        cv_mn.rect(bx0, 17, bx0 + 5, 18, yl[5])  # 3/4 straw lid
        for by in range(19, 26):
            for bx in range(bx0, bx0 + 6):
                cv_mn.px(bx, by, ku[2] if ((bx + by) % 3 == 0) else yl[4])
    # Hinoki beam + outer corner posts + Stair-Overbite central stone step
    cv_mn.rect(2, 0, 61, 3, cha[5])
    cv_mn.hline(2, 61, 0, cha[7])
    paint_hinoki_post_v(cv_mn, 2, 0, 27, width=5)
    paint_hinoki_post_v(cv_mn, 57, 0, 27, width=5)
    paint_dark_ishigaki_plinth(cv_mn, 2, 23, 31)
    paint_dark_ishigaki_plinth(cv_mn, 40, 61, 31)
    for x in range(24, 40):
        cv_mn.px(x, 28, st[6])
        cv_mn.px(x, 29, st[4])
        cv_mn.px(x, 30, st[2])
        cv_mn.px(x, 31, st[1])
    out.append((
        {
            "id": "se_arcade_machiya_noren",
            "name": "전국·에도 마치야 남색 노렌·히노키 상점 회랑 4x2",
            "role": "arcade_bay",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_mn.to_image(),
    ))

    # 24. se_piloti_engawa_dojo (4x2 = 64x32, piloti_bay, grounded=True — 46px bottom transparent!)
    cv_ed = Canvas(4, 2, pal)
    for y in range(0, 8):
        for x in range(64):
            cv_ed.px(x, y, ibushi_kawara_px(cv_ed, x, y, 0, 7, seed=233))
    for x in range(64):
        m4 = x % 4
        cv_ed.px(x, 8, wh[5] if m4 == 0 else (ib[5] if m4 == 1 else rt[1]))
        cv_ed.px(x, 9, cha[6] if m4 == 0 else ced[3])
        cv_ed.px(x, 10, cha[5])
        cv_ed.px(x, 11, ced[2])
    paint_edo_wooden_plaque(cv_ed, 22, 8, 41, 13)
    # 4 Hinoki Cloister Piers (`x=0..3`, `17..21`, `42..46`, `60..63`) -> `46px >= 16px` transparent ground openings!
    for px0, pw in [(0, 4), (17, 5), (42, 5), (60, 4)]:
        paint_hinoki_post_v(cv_ed, px0, 11, 28, width=pw)
        cv_ed.rect(px0, 29, px0 + pw - 1, 29, st[5])
        cv_ed.rect(px0, 30, px0 + pw - 1, 30, st[1])
        cv_ed.rect(px0, 31, px0 + pw - 1, 31, st[0])
    # Diagonal hinoki knee-braces (`方杖`) under veranda beam
    for ox0, ox1 in [(4, 16), (22, 41), (47, 59)]:
        for d_i in range(3):
            cv_ed.px(ox0 + d_i, 12 + (2 - d_i), cha[5])
            cv_ed.px(ox1 - d_i, 12 + (2 - d_i), cha[4])
    out.append((
        {
            "id": "se_piloti_engawa_dojo",
            "name": "전국·에도 번교 도장 개방 히노키 연무 회랑 4x2",
            "role": "piloti_bay",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_ed.to_image(),
    ))

    # 25. se_skybridge_ryokan_2f (4x3 = 64x48, skybridge — Scarlet Giboshi-Railed Taiko Bridge + Chochin!)
    cv_sb = Canvas(4, 3, pal)
    cv_sb.hline(0, 63, 2, ib[6])
    cv_sb.hline(0, 63, 3, wh[5])
    for y in range(4, 12):
        for x in range(64):
            cv_sb.px(x, y, ibushi_kawara_px(cv_sb, x, y, 4, 11, seed=241))
    for x in range(64):
        cv_sb.px(x, 12, wh[5] if x % 4 == 0 else ib[3])
        cv_sb.px(x, 13, cha[6] if x % 2 == 0 else ced[3])
    cv_sb.rect(0, 14, 63, 22, flw[2])
    for px0 in (2, 19, 41, 58):
        paint_hinoki_post_v(cv_sb, px0, 14, 22, width=4, vermilion=True)
    paint_chochin_lantern(cv_sb, 12, 15)
    paint_chochin_lantern(cv_sb, 32, 15)
    paint_chochin_lantern(cv_sb, 51, 15)
    # Iconic Scarlet Giboshi-Railed Bridge Deck (`擬宝珠朱塗欄干`, `y=22..28`)
    for gx_fin in (3, 19, 32, 44, 60):
        cv_sb.px(gx_fin, 21, org[5])
        cv_sb.px(gx_fin, 22, org[4])
    for x in range(64):
        cv_sb.px(x, 23, aka[5])
        cv_sb.px(x, 24, mp[4])
        bal = (x % 4) in (1, 2)
        cv_sb.px(x, 25, mp[4] if bal else ku[2])
        cv_sb.px(x, 26, mp[3] if bal else rt[0])
        cv_sb.px(x, 27, aka[5])
        cv_sb.px(x, 28, cha[4])
    # Arched timber bridge ribs & side piers (`x=0..9` & `x=54..63` -> `44px >= 24px` clear ground breezeway!)
    for y in range(29, 48):
        for x in range(64):
            if x <= 9 or x >= 54:
                if y >= 44:
                    cv_sb.px(x, y, st[4] if y == 44 else (st[2] if y == 45 else (st[1] if y == 46 else st[0])))
                else:
                    cv_sb.px(x, y, mp[3] if x in (2, 3, 56, 57) else ced[2])
            else:
                arch_y = 30 + int(round(((abs(x - 31.5) / 22.0) ** 2) * 8.0))
                if y <= arch_y:
                    cv_sb.px(x, y, mp[4] if y == arch_y - 1 else cha[3])
    out.append((
        {"id": "se_skybridge_ryokan_2f", "name": "전국·에도 료칸 2층 주칠 의보주 난간 운교각 4x3", "role": "skybridge", "w": 4, "h": 3},
        cv_sb.to_image(),
    ))

    # 26. se_terrace_ishigaki_wall (2x2 = 32x32, wall_fence, grounded=True — Ishigaki + Shikkui Parapet + Stone Toro!)
    cv_tw = Canvas(2, 2, pal)
    # Kawara-coped white shikkui castle/shrine parapet (`築地塀`, `y=0..8`) + battered ishigaki (`y=9..27`)
    cv_tw.hline(0, 31, 0, ib[6])
    cv_tw.hline(0, 31, 1, ib[3])
    for y in range(2, 8):
        for x in range(32):
            cv_tw.px(x, y, wh[6] if y < 6 else wh[4])
    cv_tw.hline(0, 31, 8, st[4])
    for y in range(9, 28):
        for x in range(32):
            cv_tw.px(x, y, ishigaki_stone_px(cv_tw, x, y - 9, seed=251))
    paint_dark_ishigaki_plinth(cv_tw, 0, 31, 31)
    # Sculpted stone `석등 (Ishidoro)` lantern standing at center (`x=12..19, y=0..10`)
    cv_tw.hline(12, 19, 1, st[6])
    cv_tw.hline(11, 20, 2, st[5])
    cv_tw.rect(13, 3, 18, 5, org[5])  # warm glowing fire-box (`火袋`)
    cv_tw.vline(15, 3, 5, st[4])
    cv_tw.hline(12, 19, 6, st[5])
    cv_tw.rect(14, 7, 17, 10, st[4])
    out.append((
        {
            "id": "se_terrace_ishigaki_wall",
            "name": "전국·에도 이시가키 축대·백회담장·석등 2x2",
            "role": "wall_fence",
            "w": 2,
            "h": 2,
            "grounded": True,
        },
        cv_tw.to_image(),
    ))

    # 27. se_terrace_ishigaki_stair (6x2 = 96x32, terrace_stair, grounded=True — Stair Overbite C6 PASS!)
    cv_st = Canvas(6, 2, pal)
    for sx0, sx1 in [(0, 15), (80, 95)]:
        cv_st.hline(sx0, sx1, 0, ib[6])
        cv_st.hline(sx0, sx1, 1, ib[3])
        cv_st.rect(sx0, 2, sx1, 7, wh[5])
        cv_st.hline(sx0, sx1, 8, st[4])
        for y in range(9, 28):
            for x in range(sx0, sx1 + 1):
                cv_st.px(x, y, ishigaki_stone_px(cv_st, x, y - 9, seed=257))
        paint_dark_ishigaki_plinth(cv_st, sx0, sx1, 31)

    for y in range(32):
        step_i = y // 4
        ry = y % 4
        for x in range(16, 80):
            if x <= 20 or x >= 75:
                if y >= 29:
                    col = st[1] if y == 29 else st[0]
                elif ry == 0:
                    col = wh[6]
                else:
                    col = st[5] if x < 48 else st[4]
                cv_st.px(x, y, col)
            else:
                if y == 31:
                    col = st[0]
                elif y == 30:
                    col = st[2]
                elif ry == 0:
                    col = wh[6]  # bright sunlit granite tread nose (`C6` Stair Overbite!)
                elif ry in (1, 2):
                    col = st[5] if (x + step_i) % 8 != 0 else st[6]
                else:
                    col = st[3]  # soft riser (L = 136 >> 24 -> zero dark shadow cut!)
                cv_st.px(x, y, col)
    out.append((
        {
            "id": "se_terrace_ishigaki_stair",
            "name": "전국·에도 이시가키 축대 광폭 화강석 계단 6x2",
            "role": "terrace_stair",
            "w": 6,
            "h": 2,
            "grounded": True,
        },
        cv_st.to_image(),
    ))

    # 28. se_tower_tenshu_top (4x4 = 64x64, tower_top, projection="pavilion_34", minSideEavePx=14)
    #     62px overhanging Tenshukaku irimoya/pavilion roof + Twin Golden Kinshachi + 46px Shikkui & Koran Gallery!
    cv_tt = Canvas(4, 4, pal)
    # Flared koshi-yane base collar (`x=4..59, y=52..63`, seating seamlessly onto 2F skirt roof below!)
    for y in range(52, 64):
        spread = int(round(((y - 52) / 11.0) * 5.0))
        xl_c, xr_c = 9 - spread, 54 + spread
        for x in range(xl_c, xr_c + 1):
            if y == 63:
                col = rt[0] if (x % 4 in (2, 3)) else st[0]
            elif y == 62:
                col = ced[3] if (x % 2 == 0) else ced[1]
            elif y == 61:
                col = cha[6] if (x % 4 == 0) else ced[2]
            elif y == 60:
                col = wh[5] if (x % 4 == 0) else ib[4]
            elif x <= xl_c + 1:
                col = ib[6]
            elif x >= xr_c - 1:
                col = rt[0]
            else:
                col = ibushi_kawara_px(cv_tt, x, y, 52, 59, seed=271)
            cv_tt.px(x, y, col)

    # Top-floor Tenshu white shikkui watch-chamber + black-and-gold `高欄 (Koran)` balcony (`x=10..53, y=33..51`)
    for y in range(33, 48):
        for x in range(11, 53):
            cv_tt.px(x, y, shikkui_plaster_px(cv_tt, x, y - 33, shade=(-1 if y <= 35 else 0), seed=273))
    # Central castle cusped `화두창 (Katou-mado)` window (`x=24..39, y=36..46`)
    for y in range(36, 47):
        arch_inset = 2 if y == 36 else (1 if y == 37 else 0)
        for x in range(24 + arch_inset, 40 - arch_inset):
            if x in (24 + arch_inset, 39 - arch_inset) or y == 36:
                cv_tt.px(x, y, ku[2])
            elif x % 3 == 0:
                cv_tt.px(x, y, cha[5])
            else:
                cv_tt.px(x, y, yl[5] if (y < 41 and x < 33) else org[5])
    for px0 in (11, 21, 41, 50):
        paint_hinoki_post_v(cv_tt, px0, 33, 47, width=2)
    # Black-lacquer & gold-giboshi lookout balustrade (`x=9..54, y=47..51`)
    for gx_f in (10, 24, 39, 53):
        cv_tt.px(gx_f, 46, org[5])
    for x in range(9, 55):
        cv_tt.px(x, 47, ku[4])
        cv_tt.px(x, 48, ku[2])
        cv_tt.px(x, 49, org[4] if x % 4 == 1 else wh[5])
        cv_tt.px(x, 50, ku[2])
        cv_tt.px(x, 51, cha[5])

    # Overhanging 3/4 Silver Ibushi Irimoya Tenshukaku Roof (`x=1..62, y=6..32`, 18px vertical side eaves `y=15..32`!)
    cv_tt.hline(19, 44, 6, wh[6])
    cv_tt.hline(18, 45, 7, ib[6])
    cv_tt.hline(18, 45, 8, wh[5])
    paint_gold_shachihoko(cv_tt, 19, 6, facing_right=False)
    paint_gold_shachihoko(cv_tt, 44, 6, facing_right=True)
    for y in range(9, 33):
        if y < 16:
            hw = 14.0 + ((y - 9) / 7.0) * 16.5
        else:
            hw = 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        fh_hw = 13.5 + ((y - 9) / 23.0) * 16.5
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            m4 = x % 4
            if y == 32:
                col = cha[6] if m4 == 0 else (ced[4] if m4 == 1 else ced[2])
            elif y == 31:
                col = wh[5] if m4 == 0 else (ib[5] if m4 == 1 else ib[2])
            elif y == 30:
                col = ib[6] if m4 in (0, 1) else ib[3]
            elif abs(x - f_lx) <= 0.75:
                col = wh[5] if (y % 2 == 0) else ib[6]
            elif abs(x - f_rx) <= 0.75:
                col = ib[4] if (y % 2 == 0) else rt[1]
            elif x < f_lx:
                # Sunlit West side hip facet (clean angled courses + crisp outer edge)
                if x == xa:
                    col = ib[7]
                else:
                    hb = (y - 9) % 4
                    col = ib[7] if hb == 0 else (ib[6] if (x + y) % 3 != 0 else ib[5])
            elif x > f_rx:
                # Shaded East side hip facet
                if x == xb:
                    col = rt[0]
                else:
                    hb = (y - 9) % 4
                    col = ib[3] if hb == 0 else (ib[2] if (x + y) % 3 != 0 else rt[1])
            else:
                col = ibushi_kawara_px(cv_tt, x, y, 9, 29, seed=277)
            cv_tt.px(x, y, col)
    # Subtle central irimoya mini-gablet ornament (`치도리 소박공`) on main Tenshu roof (`x=25..38, y=20..29`)
    for dy_d in range(0, 9):
        hw_d = min(6, 1 + (dy_d * 5) // 7)
        yy_d = 21 + dy_d
        for xx_d in range(32 - hw_d, 32 + hw_d):
            if abs(xx_d - 31.5) >= hw_d - 1.1:
                cv_tt.px(xx_d, yy_d, wh[6] if xx_d < 32 else ib[4])
            elif dy_d <= 1:
                cv_tt.px(xx_d, yy_d, org[5])
            elif yy_d >= 28:
                cv_tt.px(xx_d, yy_d, ced[3])
            else:
                cv_tt.px(xx_d, yy_d, wh[5] if xx_d % 2 == 0 else ku[3])
    out.append((
        {
            "id": "se_tower_tenshu_top",
            "name": "전국·에도 천수각 최상층 금샤치호코·고란 망루 4x4",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 14,
        },
        cv_tt.to_image(),
    ))

    # 28b. se_roof_tenshu_skirt_4w (4x3 = 64x48, crown, projection="pavilion_34", minSideEavePx=18, requireOverhang=False)
    #      3F Shikkui Neck (`y=0..5`, tucked seamlessly under 3F koshi-yane!) + 2F Hipped Skirt Roof & Chidori-hafu Dormer!
    cv_ts = Canvas(4, 3, pal)
    for y in range(0, 6):
        for x in range(0, 60):
            if x < 6:
                # Shaded inner valley tucking flush against the main curtain roof (`x=11` left shoulder — zero white slit!)
                col = rt[0] if y == 0 else (ib[2] if (x + y) % 2 == 0 else ib[3])
            elif x >= 58:
                col = rt[0]
            elif y == 0:
                col = st[1]  # soffit cast shadow directly under 3F koshi-yane eaves
            elif y == 1:
                col = wh[3]
            elif x in (6, 7, 22, 41, 56, 57):
                col = cha[5] if x < 32 else ced[3]
            else:
                col = shikkui_plaster_px(cv_ts, x, y, seed=281)
            cv_ts.px(x, y, col)

    for y in range(6, 43):
        if y < 13:
            t_up = (y - 6) / 7.0
            r_inset = int(round(((1.0 - t_up) ** 1.1) * 10))
            x_beg, x_end = 0, 63 - r_inset
        else:
            x_beg, x_end = 0, 63  # 30px vertical side eaves (`y=13..42`) + eave band `y=43..47`!
        t_rib = (y - 6) / 36.0
        rib_r = 62 - int(round(14 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(x_beg, x_end + 1):
            if y == 6:
                col = wh[5] if (x % 4 in (1, 2)) else ib[5]
            elif y == 7:
                col = ib[4] if (x % 4 != 0) else ib[2]
            elif x == rib_r - 1:
                col = ib[5] if (y % 3 != 0) else ib[3]
            elif x == rib_r:
                col = rt[1]
            elif x > rib_r:
                if x == x_end:
                    col = rt[0]
                else:
                    hb = (y - 6) % 4
                    col = ib[3] if hb == 0 else (ib[2] if (x + y) % 3 != 0 else rt[1])
            else:
                col = ibushi_kawara_px(cv_ts, x, y, 8, 42, seed=283)
            cv_ts.px(x, y, col)
    paint_ibushi_ridge_and_eave(cv_ts, 0, 63, ridge_y=5, eave_y=43)
    for y in range(5, 13):
        t_up = max(0.0, (y - 6) / 7.0)
        r_inset = int(round(((1.0 - t_up) ** 1.1) * 10))
        x_end = 63 - r_inset if y >= 6 else 59
        if x_end < 63:
            cv_ts.hline(x_end + 1, 63, y, None)
    cv_ts.vline(63, 43, 47, rt[0])

    # Integrated Chidori-hafu (`千鳥破風`) triangular dormer rising smoothly INSIDE the 2F skirt roof (`x=8..55, y=10..43`)
    for x in range(8, 56):
        dx = abs(x - 31.5)
        apex_y = 10 + int(round(dx * 0.82))  # rises to apex at (31.5, 10) well below ridge y=3!
        is_left = x < 32
        # Diagonal roof cap of dormer (`4px` thick above bargeboard, blending into main roof)
        roof_top = max(6, apex_y - 5)
        for y in range(roof_top, min(43, apex_y)):
            if y == roof_top:
                cv_ts.px(x, y, ib[4] if is_left else rt[0])
            else:
                cv_ts.px(x, y, ib[6] if is_left and (x + y) % 2 == 0 else (ib[5] if is_left else ib[2]))
        for y in range(apex_y, 43):
            if y == apex_y:
                cv_ts.px(x, y, ib[2] if is_left else rt[0])
            elif y in (apex_y + 1, apex_y + 2):
                cv_ts.px(x, y, wh[6] if is_left else wh[4])
            elif y == apex_y + 3:
                cv_ts.px(x, y, ced[4] if is_left else ced[2])
            elif y >= 40:
                cv_ts.px(x, y, cha[6] if y == 40 else (ced[3] if y == 41 else ku[2]))
            else:
                cv_ts.px(x, y, shikkui_plaster_px(cv_ts, x, y, seed=289))
    # Dormer side hinoki posts & central vertical `renji-mado` lattice (`x=24..39, y=25..39`)
    paint_hinoki_post_v(cv_ts, 10, 32, 42, width=2)
    paint_hinoki_post_v(cv_ts, 52, 32, 42, width=2)
    cv_ts.rect(23, 24, 40, 39, ced[3])
    for y in range(25, 39):
        for x in range(24, 40):
            cv_ts.px(x, y, cha[6] if (x % 2 == 0) else ku[2])
    # Golden Oni-gawara ridge finial + Gegyo (`懸魚`) apex pendant (`x=30..33, y=8..16`)
    for gx_o, gy_o, col_o in [
        (31, 8, ib[6]), (32, 8, ib[5]),
        (30, 9, org[5]), (31, 9, yl[5]), (32, 9, org[5]), (33, 9, org[4]),
        (31, 14, org[5]), (32, 14, org[5]),
        (30, 15, org[5]), (31, 15, yl[4]), (32, 15, org[4]), (33, 15, org[3]),
        (31, 16, org[4]), (32, 16, org[3]),
    ]:
        cv_ts.px(gx_o, gy_o, col_o)
    out.append((
        {
            "id": "se_roof_tenshu_skirt_4w",
            "name": "전국·에도 천수각 중층 치도리하후·이부시 초중지붕 4x3",
            "role": "crown",
            "w": 4,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 18,
            "requireOverhang": False,
        },
        cv_ts.to_image(),
    ))

    # 29. se_crown_hiwadabuki_4w (4x3 = 64x48, crown, projection="pavilion_34", minSideEavePx=10)
    #     Sacred Shrine `히와다부키 (Hiwadabuki)` Cypress-Bark Roof + Golden Crossed `千木 (Chigi)` & `鰹木 (Katsuogi)`!
    cv_hw = Canvas(4, 3, pal)
    # Narrower vermilion-and-shikkui Honden sanctuary collar (`x=10..53` = 44px wide at `y=31..41` + flared tile saddle `y=42..46`!)
    for y in range(31, 47):
        if y >= 42:
            sp = y - 41
            for x in range(10 - sp, 54 + sp):
                cv_hw.px(x, y, ib[4] if y == 42 else (ib[2] if y < 45 else rt[0]))
            continue
        for x in range(10, 54):
            if y >= 39:
                cv_hw.px(x, y, mp[4] if y == 39 else cha[3])
            elif x in (10, 11, 24, 39, 52, 53):
                cv_hw.px(x, y, mp[4])
            else:
                cv_hw.px(x, y, wh[6] if y > 33 else mp[2])
    # Golden Katsuogi (`가쓰오기` horizontal log billets along ridge `y=5..7`) + Crossed Chigi (`치기` horns `y=0..7`)!
    for kx in (22, 28, 35, 41):
        cv_hw.rect(kx, 5, kx + 2, 7, org[5])
    for i in range(7):
        cv_hw.px(16 - i // 2, 6 - i, org[5])
        cv_hw.px(17 + i // 2, 6 - i, yl[4])
        cv_hw.px(46 - i // 2, 6 - i, yl[4])
        cv_hw.px(47 + i // 2, 6 - i, org[5])
    cv_hw.hline(15, 48, 7, cha[6])
    # 60px (`x=2..61`) 3/4 Cypress-Bark `히와다부키` Pavilion Roof (`y=8..30`, 15px vertical side eaves `y=16..30`!)
    for y in range(8, 31):
        hw = 14.0 + ((y - 8) / 8.0) * 15.5 if y < 16 else 29.5
        xa, xb = max(2, int(round(31.5 - hw))), min(61, int(round(31.5 + hw)))
        fh_hw = 14.0 + ((y - 8) / 22.0) * 15.5
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            if y in (29, 30):
                # Thick layered cypress-bark eave edge!
                col = yl[4] if y == 29 and x < 46 else cha[3]
            elif abs(x - f_lx) <= 1.0:
                col = cha[6]
            elif abs(x - f_rx) <= 1.0:
                col = ced[2]
            elif x < f_lx:
                col = cha[6] if (y % 3 == 0) else cha[5]
            elif x > f_rx:
                col = ced[2] if (y % 3 == 0) else ced[1]
            else:
                course_h = (y - 8) % 4
                col = cha[5] if course_h == 0 else (cha[4] if (x + y) % 3 != 0 else ced[3])
            cv_hw.px(x, y, col)
    out.append((
        {
            "id": "se_crown_hiwadabuki_4w",
            "name": "전국·에도 신사 히와다부키(노송수피)·치기·가쓰오기 본전 지붕 4x3",
            "role": "crown",
            "w": 4,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        cv_hw.to_image(),
    ))

    # 30. se_chimney_onsen_2x2 (2x2 = 32x32, chimney_topdown — P9 Official Gate!)
    cv_ch = Canvas(2, 2, pal)
    for x0, y_top, y_bot in [(4, 1, 28), (18, 3, 30)]:
        cap_l, cap_r = x0 - 1, x0 + 9
        cv_ch.hline(cap_l + 1, cap_r - 1, y_top, wh[5])
        for fy in (y_top + 1, y_top + 2):
            cv_ch.px(cap_l, fy, wh[5])
            cv_ch.px(cap_l + 1, fy, wh[6])
            cv_ch.hline(cap_l + 2, cap_r - 3, fy, ku[0])  # dark soot flue well `■` (minL <= 18 <= 50!)
            cv_ch.px(cap_r - 2, fy, st[4])
            cv_ch.px(cap_r - 1, fy, st[3])
            cv_ch.px(cap_r, fy, st[1])
        cv_ch.hline(cap_l, cap_r, y_top + 3, wh[6])  # sunlit 3/4 rim `□` (maxL >= 240 >= 95!)
        cv_ch.px(cap_r, y_top + 3, st[3])
        cv_ch.hline(cap_l, cap_r, y_top + 4, st[4])
        cv_ch.hline(x0, x0 + 8, y_top + 5, st[2])
        for sy in range(y_top + 6, y_bot):
            for sx in range(x0, x0 + 9):
                cv_ch.px(sx, sy, st[2] if sx >= x0 + 6 else shikkui_plaster_px(cv_ch, sx, sy, seed=281))
        cv_ch.hline(x0 - 1, x0 + 9, y_bot, ib[5])
        if y_bot + 1 < 32:
            cv_ch.hline(x0 - 1, x0 + 9, y_bot + 1, rt[1])
    out.append((
        {"id": "se_chimney_onsen_2x2", "name": "전국·에도 온천·양조장 3/4 백회 쌍둥이 연통 2x2", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    # 31. se_portal_machiya_3x2 (3x2 = 48x32, role="portal", grounded=True — Edo Machiya & Nagaya Koshido Entrance)
    cv_pm = Canvas(3, 2, pal)
    for y in range(6, 28):
        for x in range(0, 48):
            if y < 14:
                cv_pm.px(x, y, shikkui_plaster_px(cv_pm, x, y, seed=291))
            else:
                diag = ((x + (y - 14)) % 6 == 0) or (((x - (y - 14)) % 6) == 0)
                cv_pm.px(x, y, wh[5] if diag else (ku[3] if (x + y) % 2 == 0 else ku[2]))
    for y in range(0, 4):
        for x in range(0, 48):
            cv_pm.px(x, y, ibushi_kawara_px(cv_pm, x, y, 0, 3, seed=293))
    for x in range(0, 48):
        m4 = x % 4
        cv_pm.px(x, 4, wh[5] if m4 == 0 else (ib[5] if m4 == 1 else rt[1]))
        cv_pm.px(x, 5, cha[6] if m4 == 0 else ced[3])
    paint_edo_wooden_plaque(cv_pm, 13, 6, 34, 11)
    # Hinoki sliding lattice `코시도 (Koshido)` double door (`x=14..33, y=12..28`) + short indigo noren valance
    cv_pm.rect(13, 12, 34, 28, ced[3])
    for y in range(13, 28):
        for x in range(14, 34):
            if y <= 17 and x not in (20, 27):
                cv_pm.px(x, y, wh[6] if (x in (17, 24, 30) and y in (15, 16)) else nv[4 if y < 15 else 3])
            elif x in (23, 24):
                cv_pm.px(x, y, ku[2])
            elif (x % 2 == 0) or (y == 22):
                cv_pm.px(x, y, cha[5])
            else:
                cv_pm.px(x, y, yl[5] if y < 23 else org[5])
    paint_hinoki_post_v(cv_pm, 9, 6, 27, width=4)
    paint_hinoki_post_v(cv_pm, 35, 6, 27, width=4)
    paint_chochin_lantern(cv_pm, 4, 9)
    paint_chochin_lantern(cv_pm, 43, 9)
    paint_dark_ishigaki_plinth(cv_pm, 0, 13, 31)
    paint_dark_ishigaki_plinth(cv_pm, 34, 47, 31)
    for x in range(14, 34):
        cv_pm.px(x, 28, st[6])
        cv_pm.px(x, 29, st[4])
        cv_pm.px(x, 30, st[2])
        cv_pm.px(x, 31, st[1])
    out.append((
        {"id": "se_portal_machiya_3x2", "name": "전국·에도 성하마을 마치야·나가야 격자문 3x2", "role": "portal", "w": 3, "h": 2, "grounded": True},
        cv_pm.to_image(),
    ))

    # 32. se_arcade_kajiya_4w (4x2 = 64x32, role="arcade_bay", grounded=True — Katana Swordsmith Forge & Blade Rack)
    cv_kj = Canvas(4, 2, pal)
    for y in range(0, 28):
        for x in range(2, 62):
            cv_kj.px(x, y, st[1] if y < 19 else (st[3] if (x // 6 + y // 3) % 2 == 0 else st[2]))
    # Sacred white shide paper zig-zags under swordsmith lintel (`y=4..7`)
    for sx_sd in (15, 27, 39, 50):
        cv_kj.px(sx_sd, 5, wh[6])
        cv_kj.px(sx_sd + 1, 6, wh[6])
        cv_kj.px(sx_sd, 7, wh[5])
    # Clay-walled Japanese charcoal forge hearth (`호도`, `x=8..23, y=10..25`) + wooden box bellows (`후이고`)
    cv_kj.rect(8, 13, 12, 24, cha[5])
    cv_kj.hline(8, 12, 13, cha[7])
    cv_kj.rect(13, 10, 24, 25, ib[3])
    cv_kj.hline(13, 24, 10, st[5])
    for y in range(15, 23):
        for x in range(15, 23):
            d_f = math.hypot(x - 18.5, y - 19.0)
            if d_f <= 2.2:
                cv_kj.px(x, y, yl[5])
            elif d_f <= 4.0:
                cv_kj.px(x, y, org[5] if (x + y) % 2 == 0 else mp[4])
    # Rectangular Japanese swordsmith anvil (`카나시키`) + water trough (`x=28..38, y=18..26`)
    cv_kj.rect(28, 21, 32, 26, cha[3])
    cv_kj.rect(28, 17, 32, 20, pal.ramps["steel"][5])
    cv_kj.hline(28, 32, 17, wh[6])
    cv_kj.rect(34, 20, 39, 26, ced[3])
    cv_kj.hline(35, 38, 21, bl[4])
    # Katana & Tachi sword rack (`카타나카케`, `x=42..55, y=10..25`) with gleaming curved blades
    cv_kj.rect(42, 22, 55, 25, ku[2])
    cv_kj.vline(44, 11, 24, cha[4])
    cv_kj.vline(53, 11, 24, cha[4])
    for ky_b in (13, 17, 21):
        for kx_b in range(43, 55):
            curve = 1 if (46 <= kx_b <= 51) else 0
            cv_kj.px(kx_b, ky_b + curve, pal.ramps["steel"][6] if kx_b < 52 else org[5])
    cv_kj.rect(2, 0, 61, 3, cha[5])
    cv_kj.hline(2, 61, 0, cha[7])
    paint_hinoki_post_v(cv_kj, 2, 0, 27, width=5)
    paint_hinoki_post_v(cv_kj, 57, 0, 27, width=5)
    paint_dark_ishigaki_plinth(cv_kj, 2, 61, 31)
    out.append((
        {"id": "se_arcade_kajiya_4w", "name": "전국·에도 도검 대장간 카지야 화로·풀무·도검가 4x2", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_kj.to_image(),
    ))

    # 33. se_arcade_ochaya_3w (3x2 = 48x32, role="arcade_bay", grounded=True — Red-Cloth Matcha Bench & Noren Tea Veranda)
    cv_oc = Canvas(3, 2, pal)
    for y in range(0, 28):
        for x in range(2, 46):
            cv_oc.px(x, y, flw[2] if y < 18 else (flw[4] if (x // 4 + y // 3) % 2 == 0 else flw[3]))
    # Warm lit shoji screen backdrop (`x=10..37, y=9..21`)
    cv_oc.rect(10, 9, 37, 21, cha[4])
    for sy_s in range(10, 21):
        for sx_s in range(11, 37):
            cv_oc.px(sx_s, sy_s, cha[4] if (sx_s % 5 == 0 or sy_s == 15) else yl[5])
    # Split crimson/vermilion Ochaya noren curtains (`x=8..39, y=4..12`)
    for nx0 in (8, 19, 30):
        for ny_n in range(4, 13):
            for nx_n in range(nx0, nx0 + 9):
                is_crest = (nx0 + 3 <= nx_n <= nx0 + 5) and (7 <= ny_n <= 9)
                cv_oc.px(nx_n, ny_n, wh[6] if is_crest else mp[4 if ny_n < 9 else 3])
    # Iconic Scarlet-Felt Outdoor Tea Bench (`쇼기`, `x=8..28, y=20..26`) + Green Uji Matcha Bowls & Dango Tray
    cv_oc.rect(8, 20, 28, 22, mp[4])
    cv_oc.hline(8, 28, 20, aka[5])
    cv_oc.rect(9, 23, 27, 26, ku[2])
    cv_oc.rect(13, 18, 15, 19, pal.ramps["foliage"][5])  # matcha chawan bowl 1
    cv_oc.rect(18, 18, 20, 19, pal.ramps["foliage"][5])  # matcha chawan bowl 2
    cv_oc.rect(23, 18, 26, 19, yl[5])  # dango sweet plate
    # Cast-iron Chagama tea kettle on charcoal brazier (`x=33..39, y=18..26`)
    cv_oc.rect(33, 22, 39, 26, cha[4])
    cv_oc.rect(34, 18, 38, 21, ku[3])
    cv_oc.px(36, 17, wh[6])
    cv_oc.rect(2, 0, 45, 3, cha[5])
    cv_oc.hline(2, 45, 0, cha[7])
    paint_hinoki_post_v(cv_oc, 2, 0, 27, width=4)
    paint_hinoki_post_v(cv_oc, 42, 0, 27, width=4)
    paint_chochin_lantern(cv_oc, 38, 9)
    paint_dark_ishigaki_plinth(cv_oc, 2, 45, 31)
    out.append((
        {"id": "se_arcade_ochaya_3w", "name": "전국·에도 오차야 주칠 모전 다석·말차 노렌 찻집 3x2", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True},
        cv_oc.to_image(),
    ))

    # 34. se_arcade_gofuku_3w (3x2 = 48x32, role="arcade_bay", grounded=True — Edo Gofukuya Kimono & Silk Drapery Bay)
    cv_gf2 = Canvas(3, 2, pal)
    for y in range(0, 28):
        for x in range(2, 46):
            cv_gf2.px(x, y, flw[1] if y < 18 else flw[3])
    # Deep indigo Gofukuya noren curtain across top (`x=7..40, y=4..11`)
    for nx0 in (7, 18, 29):
        for ny_g in range(4, 12):
            for nx_g in range(nx0, nx0 + 10):
                mon = abs(nx_g - (nx0 + 4.5)) <= 1.5 and abs(ny_g - 7.5) <= 1.5
                cv_gf2.px(nx_g, ny_g, wh[6] if mon else nv[4 if ny_g < 8 else 3])
    # Raised tatami kimono fabric stage (`x=7..40, y=21..26`) + upright colorful silk kimono bolts!
    cv_gf2.rect(7, 21, 40, 23, pal.ramps["midori"][5])
    cv_gf2.rect(7, 24, 40, 26, cha[4])
    bolt_ramps = [pal.ramps["pink"], mp, bl, org]
    for idx_b, bx0 in enumerate((9, 17, 25, 33)):
        br = bolt_ramps[idx_b]
        for by_r in range(13, 21):
            for bx_r in range(bx0, bx0 + 6):
                cv_gf2.px(bx_r, by_r, wh[6] if by_r == 17 else (br[5] if bx_r < bx0 + 3 else br[3]))
    cv_gf2.rect(2, 0, 45, 3, cha[5])
    cv_gf2.hline(2, 45, 0, cha[7])
    paint_hinoki_post_v(cv_gf2, 2, 0, 27, width=4)
    paint_hinoki_post_v(cv_gf2, 42, 0, 27, width=4)
    paint_dark_ishigaki_plinth(cv_gf2, 2, 45, 31)
    out.append((
        {"id": "se_arcade_gofuku_3w", "name": "전국·에도 포목점 고후쿠야 기모노 비단 진열 회랑 3x2", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True},
        cv_gf2.to_image(),
    ))

    # 35. se_portal_kura_4x3 (4x3 = 64x48, role="canopy_portal", grounded=True — White-Walled Sake Brewery Kura + Sugidama!)
    cv_kr = Canvas(4, 3, pal)
    for y in range(13, 45):
        for x in range(2, 62):
            if y < 27:
                cv_kr.px(x, y, shikkui_plaster_px(cv_kr, x, y - 13, seed=297))
            elif y == 27:
                cv_kr.px(x, y, cha[5])
            else:
                diag = ((x + (y - 28)) % 6 == 0) or (((x - (y - 28)) % 6) == 0)
                cv_kr.px(x, y, wh[5] if diag else (ku[3] if (x + y) % 2 == 0 else ku[2]))
    # Overhanging 3/4 Ibushi-kawara Brewery Canopy Roof (`x=0..63, y=1..13`)
    for y in range(1, 10):
        ins_k = max(0, int(round((9 - y) * 0.5)))
        for x in range(ins_k, 64 - ins_k):
            cv_kr.px(x, y, wh[6] if y == 1 else ibushi_kawara_px(cv_kr, x, y, 2, 9, seed=299))
    paint_ibushi_ridge_and_eave(cv_kr, 0, 63, ridge_y=1, eave_y=9)
    paint_edo_wooden_plaque(cv_kr, 19, 13, 44, 18)
    # Thick Fireproof Black-Plaster `도조 (Dozo)` Sake Storehouse Double Doors (`x=20..43, y=22..44`)
    cv_kr.rect(18, 20, 45, 44, wh[6])
    cv_kr.rect(19, 21, 44, 44, st[3])
    for y in range(22, 45):
        for x in range(20, 44):
            if x in (31, 32):
                col = ku[1]
            elif abs(x - 27) <= 1 and 31 <= y <= 34:
                col = org[5]
            elif abs(x - 36) <= 1 and 31 <= y <= 34:
                col = org[5]
            else:
                col = ku[3] if ((x < 31 and x < 26) or (x > 32 and x < 38)) else ku[2]
            cv_kr.px(x, y, col)
    # Iconic Green Cedar-Needle Ball (`스기다마 Sugidama`, hanging at `cx=31.5, cy=21.5, r=4.2`)!
    fol = pal.ramps["foliage"]
    for y in range(17, 27):
        for x in range(27, 37):
            d_sg = math.hypot(x - 31.5, y - 21.5)
            if d_sg <= 4.3:
                cv_kr.px(x, y, fol[5] if (x < 32 and y < 22) else (fol[4] if d_sg < 3.2 else fol[2]))
    # Stacked Straw-Wrapped `코모다루 (Komodaru)` Sake Barrels flanking the brewery gate (`x=4..15` & `48..59`)
    for side_x in (4, 48):
        for bx0, by0 in [(side_x, 36), (side_x + 6, 36), (side_x + 3, 28)]:
            cv_kr.rect(bx0, by0, bx0 + 5, by0 + 1, yl[5])
            for by in range(by0 + 2, by0 + 8):
                for bx in range(bx0, bx0 + 6):
                    cv_kr.px(bx, by, ku[2] if ((bx + by) % 3 == 0) else (wh[6] if (by == by0 + 4 and bx in (bx0 + 2, bx0 + 3)) else yl[4]))
    paint_dark_ishigaki_plinth(cv_kr, 2, 19, 47)
    paint_dark_ishigaki_plinth(cv_kr, 44, 61, 47)
    for x in range(20, 44):
        cv_kr.px(x, 45, st[6])
        cv_kr.px(x, 46, st[4])
        cv_kr.px(x, 47, st[2])
    out.append((
        {"id": "se_portal_kura_4x3", "name": "전국·에도 백벽 토장 양조장 쿠라·스기다마·코모다루 대문 4x3", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True},
        cv_kr.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# Part 2 — 6 Diverse Multi-Topology Compounds
# ---------------------------------------------------------------------------


def _wall_stamps(
    x0: int,
    y0: int,
    w: int,
    *,
    kind_1f: str | None = None,
    left_outer: bool = True,
    right_outer: bool = True,
    castle_sama: bool = False,
) -> list[dict[str, Any]]:
    if kind_1f == "ishigaki":
        lp = "se_wall_ishigaki_l" if left_outer else "se_wall_ishigaki_mA"
        mids = ["se_wall_ishigaki_mA"]
        rp = "se_wall_ishigaki_r" if right_outer else "se_wall_ishigaki_mA"
    elif kind_1f == "namako":
        lp = "se_wall_ishigaki_l" if left_outer else "se_wall_namako_mB"
        mids = ["se_wall_namako_mB"]
        rp = "se_wall_ishigaki_r" if right_outer else "se_wall_namako_mB"
    else:
        lp = "se_wall_shikkui_l" if left_outer else "se_wall_shikkui_mA"
        mids = ["se_wall_shikkui_mA", "se_wall_shikkui_mB"] if castle_sama else ["se_wall_shikkui_mA"]
        rp = "se_wall_shikkui_r" if right_outer else ("se_wall_shikkui_mB" if castle_sama else "se_wall_shikkui_mA")
    st: list[dict[str, Any]] = [{"part": lp, "x": x0, "y": y0}]
    for idx, cx in enumerate(range(x0 + 1, x0 + w - 1)):
        st.append({"part": mids[idx % len(mids)], "x": cx, "y": y0})
    if w > 1:
        st.append({"part": rp, "x": x0 + w - 1, "y": y0})
    return st


def _band_stamps(x0: int, y0: int, w: int, *, left_outer: bool = True, right_outer: bool = True) -> list[dict[str, Any]]:
    lp = "se_band_hisashi_l" if left_outer else "se_band_hisashi_m"
    rp = "se_band_hisashi_r" if right_outer else "se_band_hisashi_m"
    st: list[dict[str, Any]] = [{"part": lp, "x": x0, "y": y0}]
    for cx in range(x0 + 1, x0 + w - 1):
        st.append({"part": "se_band_hisashi_m", "x": cx, "y": y0})
    if w > 1:
        st.append({"part": rp, "x": x0 + w - 1, "y": y0})
    return st


def build_compound_specs() -> list[dict[str, Any]]:
    r_mids = ["se_roof_ibushi_mA", "se_roof_ibushi_mB"]

    # 1. se-bgen-tenshukaku-castle-keep (asymmetric_tower_l, XL 15x12 = 180)
    c1: list[dict[str, Any]] = [
        # Main Tamon-Yagura Curtain Keep (`x=0..11, y=2..9`)
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 12, "left": "se_roof_ibushi_l", "mids": r_mids, "right": "se_roof_ibushi_r"},
        *_wall_stamps(4, 5, 7, left_outer=False, right_outer=False, castle_sama=False),
        {"part": "se_win_renji_koshi", "x": 5, "y": 5},
        {"part": "se_win_renji_koshi", "x": 8, "y": 5},
        *_band_stamps(4, 7, 7, left_outer=False, right_outer=False),
        *_wall_stamps(4, 8, 7, kind_1f="ishigaki", left_outer=False, right_outer=False),
        {"part": "se_portal_karahafu_goten", "x": 4, "y": 7},
        # Forward-stepping Left 4w Chidori-Hafu Turret Wing (`x=0..3, y=3..11`)
        {"macro": "gable_wing", "x": 0, "y": 3, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 1, "front": "se_gable_front_4w"},
        *_wall_stamps(0, 8, 4, left_outer=True, right_outer=False, castle_sama=False),
        {"part": "se_win_renji_koshi", "x": 1, "y": 8},
        *_wall_stamps(0, 10, 4, kind_1f="ishigaki", left_outer=True, right_outer=False),
        # Right Forward-Protruding 4-Tier Tenshukaku Main Donjon (`삼중 천수각 고층탑`, `x=11..14, y=1..11`)
        *_wall_stamps(11, 10, 4, kind_1f="ishigaki", left_outer=False, right_outer=True),
        *_wall_stamps(11, 8, 4, left_outer=False, right_outer=True, castle_sama=False),
        {"part": "se_win_renji_koshi", "x": 12, "y": 8},
        {"part": "se_roof_tenshu_skirt_4w", "x": 11, "y": 5},
        {"part": "se_tower_tenshu_top", "x": 11, "y": 1},
    ]

    # 2. se-bgen-daimyo-goten-courtyard (courtyard_u, L 14x10 = 140)
    c2: list[dict[str, Any]] = [
        # North Shoin-zukuri Main Audience Hall (`x=0..13, y=0..6`)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 14, "left": "se_roof_ibushi_l", "mids": r_mids, "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 3, 14),
        *_wall_stamps(0, 5, 14, kind_1f="namako"),
        {"part": "se_portal_karahafu_goten", "x": 4, "y": 4},
        # Left (`x=0..3`) & Right (`x=10..13`) Tatami Veranda Wings (`y=1..9`, enclosing `6x3` gravel courtyard!)
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 1, "front": "se_gable_front_4w"},
        *_wall_stamps(0, 6, 4, left_outer=True, right_outer=False),
        {"part": "se_win_renji_koshi", "x": 1, "y": 6},
        *_wall_stamps(0, 8, 4, kind_1f="namako", left_outer=True, right_outer=False),
        {"part": "se_col_hinoki_3h", "x": 3, "y": 6},
        {"macro": "gable_wing", "x": 10, "y": 1, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 1, "front": "se_gable_front_4w"},
        *_wall_stamps(10, 6, 4, left_outer=False, right_outer=True),
        {"part": "se_win_renji_koshi", "x": 11, "y": 6},
        *_wall_stamps(10, 8, 4, kind_1f="namako", left_outer=False, right_outer=True),
        {"part": "se_col_hinoki_3h", "x": 10, "y": 6},
    ]

    # 3. se-bgen-machiya-noren-arcade (arcade_hall, L 12x9 = 108)
    c3: list[dict[str, Any]] = [
        {"part": "se_chimney_onsen_2x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 12),
        {"part": "se_win_renji_koshi", "x": 1, "y": 4},
        {"part": "se_win_renji_koshi", "x": 9, "y": 4},
        *_wall_stamps(0, 6, 12, kind_1f="namako"),
        {"part": "se_arcade_machiya_noren", "x": 0, "y": 6},
        {"part": "se_arcade_machiya_noren", "x": 8, "y": 6},
        # Central Forward-Stepping 2F O-Dana Merchant Gable Storefront (`x=4..7, y=2..8`)
        {"macro": "gable_wing", "x": 4, "y": 2, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 0, "front": "se_gable_front_4w"},
        *_band_stamps(4, 6, 4),
        *_wall_stamps(4, 7, 4, kind_1f="namako"),
        {"part": "se_arcade_machiya_noren", "x": 4, "y": 7},
    ]

    # 4. se-bgen-kabuki-ryokan-skybridge (skybridge_twin, L 14x10 = 140)
    c4: list[dict[str, Any]] = [
        # Left 3F Main Kabuki-Onsen Ryokan (`x=0..5, y=0..8`)
        {"part": "se_chimney_onsen_2x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 6),
        {"part": "se_win_renji_koshi", "x": 2, "y": 4},
        *_wall_stamps(0, 7, 6, kind_1f="namako", right_outer=False),
        {"part": "se_portal_karahafu_goten", "x": 0, "y": 6},
        # 2F Scarlet Giboshi-Railed Taiko Skybridge (`x=6..9, y=5..7`)
        {"part": "se_skybridge_ryokan_2f", "x": 6, "y": 5},
        # Right 2F Wooden Bathhouse Annex stepped +1 tile south (`x=10..13, y=3..9`)
        {"macro": "ridge_span", "x": 10, "y": 3, "w": 4, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(10, 6, 4),
        {"part": "se_win_renji_koshi", "x": 11, "y": 6},
        *_wall_stamps(10, 8, 4, kind_1f="namako"),
        {"part": "se_arcade_machiya_noren", "x": 10, "y": 8},
    ]

    # 5. se-bgen-shrine-romon-terrace (terrace_acropolis, L 14x10 = 140)
    c5: list[dict[str, Any]] = [
        # Upper Shrine Haiden + Sacred Hiwadabuki Honden Crown (`히와다부키 본전`, `x=1..12, y=0..7`)
        {"macro": "ridge_span", "x": 1, "y": 2, "w": 12, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        {"part": "se_crown_hiwadabuki_4w", "x": 5, "y": 0},
        *_wall_stamps(1, 5, 12),
        *_wall_stamps(1, 6, 12, kind_1f="ishigaki"),
        {"part": "se_win_renji_koshi", "x": 2, "y": 5},
        {"part": "se_win_renji_koshi", "x": 10, "y": 5},
        {"part": "se_portal_shrine_romon", "x": 4, "y": 5},
        {"part": "se_col_hinoki_3h", "x": 3, "y": 5},
        {"part": "se_col_hinoki_3h", "x": 10, "y": 5},
        # Ishigaki Stone Terrace + Toro Lanterns + Wide Granite Shrine Steps (`x=0..13, y=8..9`)
        {"part": "se_terrace_ishigaki_wall", "x": 0, "y": 8},
        {"part": "se_terrace_ishigaki_wall", "x": 2, "y": 8},
        {"part": "se_terrace_ishigaki_wall", "x": 10, "y": 8},
        {"part": "se_terrace_ishigaki_wall", "x": 12, "y": 8},
        {"part": "se_terrace_ishigaki_stair", "x": 4, "y": 8},
    ]

    # 6. se-bgen-samurai-dojo-cloister (cloister_quad, L 12x10 = 120)
    c6: list[dict[str, Any]] = [
        # North Shihan Main Kendo Hall (`x=0..11, y=0..4` — warm lit shoji screens behind open engawa!)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 12, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 3, 12),
        {"part": "se_win_renji_koshi", "x": 4, "y": 3},
        {"part": "se_win_renji_koshi", "x": 6, "y": 3},
        {"part": "se_piloti_engawa_dojo", "x": 4, "y": 3},
        # West (`x=0..3`) & East (`x=8..11`) Dojo Training Wings (`y=1..9`, enclosing `4x3` central yard `x=4..7, y=5..7`!)
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 1, "front": "se_gable_front_4w"},
        *_wall_stamps(0, 6, 4, left_outer=True, right_outer=False),
        {"part": "se_win_renji_koshi", "x": 1, "y": 6},
        *_wall_stamps(0, 8, 4, kind_1f="namako", left_outer=True, right_outer=False),
        {"part": "se_win_renji_koshi", "x": 1, "y": 8},
        {"part": "se_col_hinoki_3h", "x": 3, "y": 6},
        {"macro": "gable_wing", "x": 8, "y": 1, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 1, "front": "se_gable_front_4w"},
        *_wall_stamps(8, 6, 4, left_outer=False, right_outer=True),
        {"part": "se_win_renji_koshi", "x": 9, "y": 6},
        *_wall_stamps(8, 8, 4, kind_1f="namako", left_outer=False, right_outer=True),
        {"part": "se_win_renji_koshi", "x": 9, "y": 8},
        {"part": "se_col_hinoki_3h", "x": 8, "y": 6},
        # South Engawa Veranda Gate Screen (`x=4..7, y=8..9`)
        {"part": "se_piloti_engawa_dojo", "x": 4, "y": 8},
    ]

    # 7. se-bgen-katana-kajiya-smithy (arcade_hall, M 9x7 = 63)
    c7: list[dict[str, Any]] = [
        {"part": "se_chimney_onsen_2x2", "x": 0, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "se_roof_ibushi_l", "mids": r_mids, "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 6, kind_1f="namako", right_outer=False),
        {"part": "se_arcade_kajiya_4w", "x": 0, "y": 4},
        # Forward-stepping Swordsmith Office & Entrance (`x=3..5, y=5..6`) + Stepped Right Steel-Vault Wing (`x=6..8, y=2..6`)
        {"part": "se_roof_ibushi_mA", "x": 6, "y": 2},
        {"part": "se_roof_ibushi_r", "x": 7, "y": 2},
        *_wall_stamps(3, 5, 3, kind_1f="namako", left_outer=True, right_outer=False),
        *_wall_stamps(6, 5, 3, kind_1f="ishigaki", left_outer=False, right_outer=True),
        {"part": "se_portal_machiya_3x2", "x": 3, "y": 5},
    ]

    # 8. se-bgen-noren-tea-ochaya (canopy_annex, M 8x7 = 56)
    c8: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mB"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 3, 5, right_outer=False),
        {"part": "se_win_renji_koshi", "x": 1, "y": 3},
        *_band_stamps(0, 4, 5, right_outer=False),
        *_wall_stamps(0, 5, 5, kind_1f="namako", right_outer=False),
        {"part": "se_portal_machiya_3x2", "x": 2, "y": 5},
        # Stepped Right Outdoor Red-Felt Matcha Bench Canopy Annex (`x=5..7, y=1..5`)
        {"part": "se_roof_ibushi_mA", "x": 5, "y": 1},
        {"part": "se_roof_ibushi_r", "x": 6, "y": 1},
        *_wall_stamps(5, 4, 3, kind_1f="namako", left_outer=False, right_outer=True),
        {"part": "se_arcade_ochaya_3w", "x": 5, "y": 4},
    ]

    # 9. se-bgen-gofuku-silk-merchant (cruciform_portico, M 8x7 = 56)
    c9: list[dict[str, Any]] = [
        {"part": "se_chimney_onsen_2x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 8, kind_1f="namako"),
        {"part": "se_arcade_gofuku_3w", "x": 0, "y": 4},
        {"part": "se_arcade_gofuku_3w", "x": 5, "y": 4},
        # Central Forward-Projecting 4w Chidori-Hafu Kimono Portico (`x=2..5, y=1..6`)
        {"macro": "gable_wing", "x": 2, "y": 1, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 0, "front": "se_gable_front_4w"},
        *_wall_stamps(2, 5, 4, kind_1f="namako"),
        {"part": "se_arcade_machiya_noren", "x": 2, "y": 5},
    ]

    # 10. se-bgen-samurai-nagaya-quarters (courtyard_u, L 10x8 = 80)
    c10: list[dict[str, Any]] = [
        {"part": "se_chimney_onsen_2x2", "x": 4, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "se_roof_ibushi_l", "mids": r_mids, "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 10, kind_1f="namako"),
        {"part": "se_win_renji_koshi", "x": 4, "y": 4},
        # West & East Samurai Nagaya Courtyard Wings (`x=0..3` & `x=6..9`, `y=2..7`, enclosing `2x2` courtyard `x=4..5, y=6..7`)
        {"macro": "gable_wing", "x": 0, "y": 2, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 0, "front": "se_gable_front_4w"},
        *_wall_stamps(0, 6, 4, kind_1f="namako"),
        {"part": "se_win_renji_koshi", "x": 1, "y": 6},
        {"macro": "gable_wing", "x": 6, "y": 2, "valley": "se_gable_valley_4w", "slope": "se_gable_slope_4w", "slopeRows": 0, "front": "se_gable_front_4w"},
        *_wall_stamps(6, 6, 4, kind_1f="namako"),
        {"part": "se_portal_machiya_3x2", "x": 6, "y": 6},
    ]

    # 11. se-bgen-watchtower-yagura-gate (asymmetric_tower_l, M 9x7 = 63)
    c11: list[dict[str, Any]] = [
        # Left 6w Tamon Karahafu Castle Gatehouse (`x=0..5, y=1..5`)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 6, kind_1f="ishigaki", right_outer=False),
        {"part": "se_portal_karahafu_goten", "x": 0, "y": 3},
        # Right Forward-Protruding 3-Storey Sumi-Yagura Corner Watchtower (`x=5..8, y=0..6`)
        *_wall_stamps(5, 5, 4, kind_1f="ishigaki", left_outer=False, right_outer=True),
        *_wall_stamps(5, 3, 4, left_outer=False, right_outer=True, castle_sama=True),
        {"part": "se_win_renji_koshi", "x": 6, "y": 5},
        {"part": "se_tower_tenshu_top", "x": 5, "y": 0},
    ]

    # 12. se-bgen-sake-brewery-kura (canopy_annex, L 10x8 = 80)
    c12: list[dict[str, Any]] = [
        {"part": "se_chimney_onsen_2x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 7, "left": "se_roof_ibushi_l", "mids": ["se_roof_ibushi_mA"], "right": "se_roof_ibushi_r"},
        *_wall_stamps(0, 4, 7, right_outer=False, castle_sama=True),
        *_band_stamps(0, 5, 7, right_outer=False),
        *_wall_stamps(0, 6, 7, kind_1f="namako", right_outer=False),
        {"part": "se_portal_kura_4x3", "x": 2, "y": 5},
        # Stepped Right Sake-Tasting & Cedar-Vat Annex (`x=7..9, y=2..6`)
        {"part": "se_roof_ibushi_mA", "x": 7, "y": 2},
        {"part": "se_roof_ibushi_r", "x": 8, "y": 2},
        *_wall_stamps(7, 5, 3, kind_1f="namako", left_outer=False, right_outer=True),
        {"part": "se_arcade_ochaya_3w", "x": 7, "y": 5},
    ]

    return [
        {
            "id": "se-bgen-tenshukaku-castle-keep",
            "name": "백회벽 삼중 천수각·이시가키 망루 성채",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 6, "dy": 9, "w": 2, "h": 1},
            "tags": ["sengoku", "castle", "tenshukaku", "ishigaki", "fortress"],
            "description": "산기즈미 이시가키 석축 위에 카라하후 성문과 좌측 치도리하후 망루, 우측 금샤치호코 삼중 고층 천수각이 비대칭으로 솟은 전국 성채.",
            "stamps": c1,
        },
        {
            "id": "se-bgen-daimyo-goten-courtyard",
            "name": "다이묘 어전 카라하후·쇼인즈쿠리 ㄷ자 저택",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "번주 어전 본관", "en": "DAIMYO GOTEN", "ja": "大名御殿", "zh": "大名御殿"},
            "tags": ["sengoku", "edo", "goten", "daimyo", "courtyard"],
            "description": "황금 국화문 카라하후 현관을 갖춘 북측 쇼인즈쿠리 어전과 좌·우 나마코벽 다다미 익랑이 백사 중정을 감싸는 다이묘 저택.",
            "stamps": c2,
        },
        {
            "id": "se-bgen-machiya-noren-arcade",
            "name": "성하마을 마치야 남색노렌·회반죽 창고 상점가",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "성하마을 상점가", "en": "MACHIYA SHOP", "ja": "城下町商家", "zh": "城下町商铺"},
            "tags": ["edo", "machiya", "merchant", "noren", "arcade"],
            "description": "2층 백회벽 방화 창고층 아래 1층 남색 노렌과 술통·히노키 격자 회랑이 열리고 중앙 박공 대점포가 남향 돌출된 성하마을 상점가.",
            "stamps": c3,
        },
        {
            "id": "se-bgen-kabuki-ryokan-skybridge",
            "name": "가부키 온천 료칸 주칠 의보주 난간 운교각",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 2, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "홍매 온천 료칸", "en": "KABUKI RYOKAN", "ja": "紅梅温泉旅館", "zh": "红梅温泉旅馆"},
            "passableCells": [[7, 7], [8, 7], [6, 8], [7, 8], [8, 8], [9, 8], [6, 9], [7, 9], [8, 9], [9, 9]],
            "tags": ["edo", "ryokan", "onsen", "kabuki", "skybridge"],
            "description": "백회 쌍둥이 온천 연통이 솟은 3층 카라하후 본관과 우측 목조 욕장 별관을 2층 주칠 의보주 난간 구름다리로 연결한 온천 료칸.",
            "stamps": c4,
        },
        {
            "id": "se-bgen-shrine-romon-terrace",
            "name": "주칠 신사 누문·히와다부키 본전 석단",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "대사 주칠 누문", "en": "SHRINE ROMON", "ja": "大社朱塗楼門", "zh": "大社朱漆楼门"},
            "tags": ["sengoku", "edo", "shrine", "romon", "terrace"],
            "description": "석등이 늘어선 이시가키 석조 축대 대계단 위에 시메나와 금줄이 걸린 주칠 누문과 황금 치기·가쓰오기 히와다부키 본전이 솟은 신사.",
            "stamps": c5,
        },
        {
            "id": "se-bgen-samurai-dojo-cloister",
            "name": "번교 검술 도장 ㅁ자 히노키 연무 회랑관",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "labels": {"ko": "번교 검술 도장", "en": "SAMURAI DOJO", "ja": "藩校剣術道場", "zh": "藩校剑术道场"},
            "passableCells": [[gx, gy] for gy in range(5, 8) for gx in range(4, 8)],
            "tags": ["sengoku", "edo", "dojo", "samurai", "cloister"],
            "description": "북측 사범 연무 본전과 좌·우 무기고·기숙 익랑, 남측 개방 히노키 마루 회랑이 중앙 연무장을 ㅁ자로 감싸는 번교 검술 도장.",
            "stamps": c6,
        },
        {
            "id": "se-bgen-katana-kajiya-smithy",
            "name": "성하마을 도검 대장간 카지야·화로 공방",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "명검 대장간 카지야", "en": "KATANA SMITHY", "ja": "刀鍛冶屋", "zh": "名刀锻冶屋"},
            "tags": ["sengoku", "edo", "smithy", "katana", "kajiya", "arcade"],
            "description": "시데 금줄 아래 후이고 상자풀무와 타오르는 숯 화로·담금질 수조·일본도 진열대가 열린 성하마을 도검 대장간 카지야.",
            "stamps": c7,
        },
        {
            "id": "se-bgen-noren-tea-ochaya",
            "name": "주칠 노렌·모전 다석 말차 찻집 오차야",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "노렌 찻집 오차야", "en": "TEA OCHAYA", "ja": "暖簾茶屋", "zh": "暖帘抹茶屋"},
            "tags": ["edo", "teahouse", "ochaya", "noren", "matcha", "shop"],
            "description": "2층 렌지고시 다실 옆으로 붉은 노렌과 주칠 모전 야외 다석, 말차 다완과 무쇠 찻주전자가 놓인 캐노피 별채가 붙은 오차야.",
            "stamps": c8,
        },
        {
            "id": "se-bgen-gofuku-silk-merchant",
            "name": "성하마을 기모노·비단 포목점 고후쿠야",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "비단 포목점 고후쿠", "en": "SILK GOFUKUYA", "ja": "呉服商越後屋", "zh": "江户绸缎吴服店"},
            "tags": ["edo", "silk", "kimono", "gofukuya", "merchant", "portico"],
            "description": "좌·우 다다미 단상에 벚꽃빛·주홍·쪽빛 기모노 비단 두루마리를 진열하고 중앙 치도리하후 박공과 남색 노렌 점포가 돌출된 포목점.",
            "stamps": c9,
        },
        {
            "id": "se-bgen-samurai-nagaya-quarters",
            "name": "무가 번사 나마코벽 나가야 ㄷ자 관사",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "무가 나가야 관사", "en": "SAMURAI NAGAYA", "ja": "武家長屋屋敷", "zh": "武家长屋官舍"},
            "passableCells": [[4, 6], [5, 6], [4, 7], [5, 7]],
            "tags": ["sengoku", "edo", "samurai", "nagaya", "quarters", "courtyard"],
            "description": "나마코 해삼벽과 백회 방화벽을 두른 북측 본채와 좌·우 박공 문번소 익랑이 정갈한 자갈 중정을 ㄷ자로 감싸는 무가 나가야 관사.",
            "stamps": c10,
        },
        {
            "id": "se-bgen-watchtower-yagura-gate",
            "name": "성문 타몬 카라하후·스미야구라 망루",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 2, "h": 1},
            "labels": {"ko": "성문 망루 야구라", "en": "YAGURA GATE", "ja": "城門隅櫓", "zh": "城门角橹"},
            "passableCells": [[0, 6], [1, 6], [2, 6], [3, 6], [4, 6]],
            "tags": ["sengoku", "castle", "yagura", "watchtower", "gate"],
            "description": "이시가키 석축 위 황금 국화문 카라하후 성문채 우측 앞으로 총안구(사마)와 금샤치호코 3층 망루 야구라가 돌출된 성하마을 관문.",
            "stamps": c11,
        },
        {
            "id": "se-bgen-sake-brewery-kura",
            "name": "백벽 토장 스기다마·코모다루 양조장 쿠라",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "백벽 양조장 쿠라", "en": "SAKE BREWERY", "ja": "白壁酒蔵", "zh": "白壁清酒藏"},
            "tags": ["edo", "sake", "brewery", "kura", "storehouse", "sugidama"],
            "description": "푸른 삼나무 공 스기다마와 짚으로 감싼 코모다루 술통이 쌓인 두꺼운 방화 백회·나마코벽 토장 본채 옆에 시음 다실이 붙은 양조장 쿠라.",
            "stamps": c12,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_roof_and_gable_parts(pal))
    authored.extend(make_wall_band_and_column_parts(pal))
    authored.extend(make_portal_arcade_and_special_parts(pal))

    parts_meta: list[dict[str, Any]] = []
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}

    print(f"=== Authoring {len(authored)} Sengoku-Edo `se_*` Modular Parts ===")
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        pdef["file"] = fname
        png_path = PARTS_DIR / fname
        im.save(png_path, format="PNG", optimize=True)
        rep = verify_part_image(png_path, pal)
        assert rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0, (
            f"{pid} failed verify_part_image: {rep}"
        )
        parts_meta.append(pdef)
        part_defs[pid] = pdef
        part_images[pid] = im
        print(
            f"  [PASS] {pid:32s} ({pdef['role']:15s}) {im.width:2d}x{im.height:2d}px "
            f"cols={rep.unique_colors:2d} dark0={rep.interior_dark0_ratio:.3f}"
        )

    p_errs, p_warns = verify_parts_collection(parts_meta, PARTS_DIR, pal)
    for w in p_warns:
        print(f"  [WARN] {w}")
    assert not p_errs, f"Part gate errors: {p_errs}"

    comp_specs = build_compound_specs()
    print(f"\n=== Assembling & Verifying {len(comp_specs)} Sengoku-Edo L/XL Compounds ===")
    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        assert not cerrs, f"{cspec['id']} failed compound gates: {cerrs}"
        out_png = ASSEMBLED_DIR / f"{comp.id}.png"
        comp.image.save(out_png, format="PNG", optimize=True)
        crep = verify_part_image(out_png, pal)
        assert crep.ok, f"Assembled compound {comp.id} failed image check: {crep}"
        print(
            f"  [PASS] {comp.id:34s} {comp.tier.upper():6s} {comp.width:2d}x{comp.height:<2d} "
            f"topology={comp.topology:18s} open={comp.open_cell_ratio*100:4.1f}%"
        )

    kit_doc = {
        "kitId": "sengoku-edo-bgen-v1",
        "title": "전국·에도(sengoku_edo) 조립형 중·대형(M·L·XL) 12종 시공 건축 키트 v1",
        "summary": f"전국·에도 잠금 팔레트(pv=0·av=0·#000000=0) {len(parts_meta)}종 소형 조립 부품 + 8대 표준 토폴로지 전수 구현 M·L·XL 12동",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/sengoku-edo.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["sengoku", "edo", "japanese", "modular", "3/4", "building-gen"],
        "parts": parts_meta,
        "compounds": comp_specs,
    }
    KIT_JSON_PATH.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {KIT_JSON_PATH.relative_to(REPO_ROOT)} ({len(parts_meta)} parts, {len(comp_specs)} compounds)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
