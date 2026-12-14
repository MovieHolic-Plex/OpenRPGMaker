#!/usr/bin/env python3
"""Wave-1 Murim Wuxia (`murim_wuxia`) Modular Building-Gen Kit (`mu_*`) + 8 Compounds.

Strictly locked 100% to `harness/building-gen/palettes/murim-wuxia.json` (`pv=0, av=0, pb=0`).
Authors:
  - 30 crisp modular architectural parts in `tiledata/murim-wuxia/bgen-v1/parts/`
  - 8 genuinely diverse L/XL compounds across ALL 8 canonical topologies in `tiledata/murim-wuxia/bgen-v1/kit.json`:
      1. `mu-bgen-orthodox-sect-palace`  (`courtyard_u`,        XL 16x12)
      2. `mu-bgen-cloud-bridge-inn`      (`skybridge_twin`,     L  14x10)
      3. `mu-bgen-bell-scripture-pavilion` (`asymmetric_tower_l`, L  13x10)
      4. `mu-bgen-sword-forge-arcade`    (`arcade_hall`,        L  12x9)
      5. `mu-bgen-biaoju-carriage-compound` (`canopy_annex`,    L  13x9)
      6. `mu-bgen-bamboo-tea-cloister`   (`cloister_quad`,      L  12x10)
      7. `mu-bgen-demon-cult-terrace-altar` (`terrace_acropolis`, XL 16x11)
      8. `mu-bgen-martial-arena-portico` (`cruciform_portico`,  L  12x9)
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
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, luminance_map, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "murim-wuxia.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "murim-wuxia" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
KIT_JSON_PATH = OUT_ROOT / "kit.json"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `murim-wuxia.json` ramps."""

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
# Shared Murim Architectural Surface Shaders (Zero interior dark0 ink lines!)
# ---------------------------------------------------------------------------


def giwa_field_px(
    cv: Canvas,
    x: int,
    y: int,
    y0: int,
    y1: int,
    *,
    seed: int = 1,
    shade_bias: int = 0,
    celadon_glint: bool = False,
) -> RGB:
    """4px-fluted blue-grey Jianghu giwa (`청기와 수키와·암키와`), wrapping mod 16 seamlessly."""
    kaw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]
    tl = cv.ramps["tile"]

    ry = y - y0
    span = max(1, y1 - y0)
    v_frac = ry / span
    course = ry // 6
    cy = ry % 6
    fx = x % 4  # 0,1 = convex roll (수키와); 2,3 = concave pan (암키와)
    h = _hash2(x // 4, course, seed)

    if fx == 0:
        idx = 5 if v_frac < 0.35 else (4 if v_frac < 0.75 else 3)
    elif fx == 1:
        idx = 4 if v_frac < 0.45 else 3
    elif fx == 2:
        idx = 2 if v_frac < 0.60 else 1
    else:
        idx = 3 if v_frac < 0.40 else 2

    idx += shade_bias

    # Subtle horizontal overlap lip on each 6px giwa course (never kawara[0]!)
    if cy == 5:
        idx += 1 if fx in (0, 1) else -1
    elif cy == 0 and fx in (2, 3):
        idx -= 1

    if cy in (1, 2) and fx == 0 and (h % 6 == 0):
        idx += 1
    elif cy == 3 and fx == 2 and (h % 9 == 0):
        idx -= 1

    idx = max(1, min(7, idx))
    if celadon_glint and (h % 4 == 0) and 2 <= idx <= 6:
        return tl[min(6, idx)]
    if (h % 5 == 0) and 1 <= idx <= 6:
        return rt[min(6, idx)]
    return kaw[idx]


def paint_giwa_ridge_and_dancheong_eave(
    cv: Canvas,
    x0: int,
    x1: int,
    *,
    ridge_y: int = 5,
    eave_y: int = 43,
    gold_boss: bool = False,
) -> None:
    """Sculpted blue-grey stacked giwa main ridge (`용마루`) + lotus maksae & dancheong eave (`처마·공포`)."""
    kaw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]
    org = cv.ramps["orange"]
    aka = cv.ramps["aka"]
    brk = cv.ramps["brick"]
    teal = cv.ramps["teal"]
    crm = cv.ramps["cream"]

    for x in range(x0, x1 + 1):
        m4 = x % 4
        # Stacked ornamental main ridge (`ridge_y .. ridge_y+3`)
        cv.px(x, ridge_y, kaw[6] if m4 != 0 else kaw[3])
        cv.px(x, ridge_y + 1, org[4] if (gold_boss and x % 8 in (3, 4)) else (kaw[7] if m4 in (1, 2) else kaw[5]))
        cv.px(x, ridge_y + 2, kaw[2] if m4 == 0 else kaw[4])
        cv.px(x, ridge_y + 3, rt[1] if m4 in (0, 3) else rt[2])

        # Eave assembly (`eave_y .. eave_y+4`, landing at y=47 100% opaque!)
        # Row 0: convex/concave lip
        cv.px(x, eave_y, kaw[6] if m4 in (0, 1) else kaw[3])
        # Row 1: round lotus maksae (`수막새`) with golden-amber pearl center
        if m4 == 0:
            cv.px(x, eave_y + 1, org[4])
        elif m4 == 1:
            cv.px(x, eave_y + 1, kaw[5])
        else:
            cv.px(x, eave_y + 1, rt[1])
        # Row 2: white-tipped flying rafter ends (`부연/서까래 마구리`) on vermilion fascia
        if m4 == 0:
            cv.px(x, eave_y + 2, crm[5])
        elif m4 == 1:
            cv.px(x, eave_y + 2, aka[5])
        elif m4 == 2:
            cv.px(x, eave_y + 2, brk[2])
        else:
            cv.px(x, eave_y + 2, teal[3])
        # Row 3: jade-and-crimson dancheong architrave band
        b8 = x % 8
        cv.px(x, eave_y + 3, org[3] if b8 == 4 else (teal[2] if b8 in (1, 2, 6, 7) else brk[3]))
        # Row 4 (y=47): deep soffit shadow (`rt[0]` L=37.9, NOT dark0!)
        cv.px(x, eave_y + 4, rt[0] if m4 in (2, 3) else brk[1])


def paint_golden_chimi(cv: Canvas, cx: int, y_base: int, facing_right: bool) -> None:
    """Sculpted golden dragon-tail `치미 (Chimi)` finial crowning ridge ends."""
    org = cv.ramps["orange"]
    cha = cv.ramps["cha"]
    d = 1 if facing_right else -1
    pts = [
        (0, -5, org[5]),
        (-d, -5, org[4]),
        (0, -4, org[5]),
        (-d, -4, org[3]),
        (d, -3, org[4]),
        (0, -3, org[5]),
        (-d, -3, cha[5]),
        (d, -2, org[5]),
        (0, -2, org[4]),
        (-d, -2, cha[4]),
        (0, -1, org[4]),
        (d, -1, org[3]),
        (-d, -1, cha[3]),
        (0, 0, org[3]),
        (d, 0, cha[5]),
    ]
    for dx, dy, col in pts:
        cv.px(cx + dx, y_base + dy, col)


def _gable_diag_giwa_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal-course blue-grey giwa for `4w` (`64px`) cross-gables.

    Strict mod-4 / mod-8 Y periodicity guarantees ZERO horizontal seam across
    `mu_gable_valley_4w -> mu_gable_slope_4w * N -> mu_gable_front_4w`, while keeping
    sunlit West slope (`x < 30`, mean L ~ 158) >> shaded East slope (`x > 33`, mean L ~ 82).
    """
    kaw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]
    tl = cv.ramps["tile"]
    org = cv.ramps["orange"]

    # Upturned outer eave trim (material-colored, zero black ink)
    if x == 0:
        return kaw[4]
    if x == 1:
        return kaw[7] if (y % 4 != 0) else tl[5]
    if x == 62:
        return kaw[3] if (y % 4 != 0) else rt[1]
    if x == 63:
        return rt[0]

    # Central 4px sculpted 3D giwa ridge roll with periodic golden bosses (x=30..33)
    r_joint = (y % 4) == 0
    if x == 30:
        return kaw[5] if r_joint else kaw[7]
    if x == 31:
        return kaw[4] if r_joint else (org[4] if (y % 8 == 2) else kaw[6])
    if x == 32:
        return kaw[2] if r_joint else kaw[4]
    if x == 33:
        return rt[0] if (y % 4 in (0, 3)) else rt[1]

    dx = int(round(abs(x - 31.5)))
    shift = int(round(dx * 0.75))
    d = y - shift
    course = (d // 4) % 2  # 8px vertical period divides both 16 and 32!
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` slope (kawara[4..7] + tile[4..6])
        if c_mod == 0:
            return kaw[4] if sx == 0 else kaw[5]
        if c_mod == 3:
            if sx == 1:
                return kaw[7]
            return tl[6] if sx == 2 else kaw[6]
        if sx == 0:
            return kaw[5]
        if c_mod == 1:
            return kaw[7] if sx in (1, 2) else tl[5]
        return kaw[6] if sx in (1, 2) else kaw[5]
    else:
        # Shaded East `╲` slope (kawara[1..3] + rooftile[0..2])
        if c_mod == 0:
            return rt[0] if sx == 0 else kaw[1]
        if c_mod == 3:
            return kaw[3] if sx in (1, 2) else kaw[2]
        if sx == 0:
            return rt[1]
        if c_mod == 1:
            return kaw[2] if course == 1 else rt[1]
        return kaw[3] if (sx == 1 and course == 0) else kaw[2]


def plaster_wall_px(cv: Canvas, x: int, y: int, *, shade: int = 0, seed: int = 11) -> RGB:
    """Calm Jiangnan white lime-plaster (`강남 백회벽`) with subtle hand-troweled variation."""
    wh = cv.ramps["white"]
    crm = cv.ramps["cream"]
    kin = cv.ramps["kinari"]
    h = _hash2(x // 3, y // 3, seed)
    base = 5 + shade
    base = max(2, min(6, base))
    if y in (0, 1):
        return wh[max(1, base - 3)]  # soft eave overhang cast shadow
    if y == 2:
        return crm[max(2, base - 2)]
    if (h % 9 == 0):
        return kin[min(5, max(2, base - 1))]
    if (h % 5 == 0):
        return crm[min(6, base)]
    return wh[base]


def bluestone_ashlar_px(cv: Canvas, x: int, y: int, *, dark_basalt: bool = False, seed: int = 23) -> RGB:
    """16px-horizontally-wrapping staggered bluestone / obsidian-basalt masonry (zero dark0 ink grid!)."""
    st = cv.ramps["stone"]
    ib = cv.ramps["ibushi"]
    ku = cv.ramps["kuro"]

    course = y // 5
    cy = y % 5
    splits = ((0, 8), (4, 12), (2, 10), (6, 14))
    j0, j1 = splits[(course + seed) % len(splits)]
    lx = x % 16
    is_v_joint = lx in (j0, j1)
    b_id = 0 if (j0 <= lx < j1) else 1
    h = _hash2(b_id + (x // 16) * 3, course, seed)

    if dark_basalt:
        if cy == 4 or is_v_joint:
            return ku[1] if cy == 4 else ku[2]
        if cy == 0:
            return ib[4] if (h % 2 == 0) else ku[4]
        return ib[2] if (h % 3 == 0) else (ku[3] if (lx + cy) % 2 == 0 else ib[3])
    else:
        if cy == 4 or is_v_joint:
            return st[1] if cy == 4 else st[2]
        if cy == 0:
            return st[5] if (h % 2 == 0) else st[4]
        return st[3] if (h % 3 == 0) else (st[4] if (lx + cy) % 3 != 0 else ib[4])


def paint_dark_bluestone_plinth(cv: Canvas, x0: int, x1: int, y_bot: int) -> None:
    """Grounded dark bluestone plinth (`y_bot-3 .. y_bot`, `P8` mean L ~ 50 <= 95, safe L >= 39 for C6!)."""
    st = cv.ramps["stone"]
    ib = cv.ramps["ibushi"]
    for x in range(x0, x1 + 1):
        joint = (x % 8 == 0) and (x0 < x < x1)
        cv.px(x, y_bot - 3, st[4] if not joint else st[2])
        cv.px(x, y_bot - 2, ib[2] if not joint else st[1])
        cv.px(x, y_bot - 1, st[1] if not joint else st[0])
        cv.px(x, y_bot, st[0])  # #202832 -> L = 39.0 (>= 24 so never triggers C6/dark0, <= 95 for P8!)


def paint_crimson_post_v(cv: Canvas, x0: int, y0: int, y1: int, width: int = 4) -> None:
    """3D cylindrical vermilion-lacquer (`주칠`) structural post."""
    aka = cv.ramps["aka"]
    brk = cv.ramps["brick"]
    prof4 = [aka[5], brk[4], brk[3], brk[1]]
    prof6 = [aka[5], aka[4], brk[4], brk[3], brk[2], brk[1]]
    prof = prof6 if width >= 6 else prof4
    for y in range(y0, y1 + 1):
        for dx in range(min(width, len(prof))):
            cv.px(x0 + dx, y, prof[dx])


def paint_palace_lantern(cv: Canvas, cx: int, y_top: int) -> None:
    """Glowing crimson-and-amber silk palace lantern (`홍등`)."""
    org = cv.ramps["orange"]
    red = cv.ramps["red"]
    aka = cv.ramps["aka"]
    cv.px(cx, y_top, aka[3])
    cv.hline(cx - 1, cx + 1, y_top + 1, aka[1])
    for dy, hw in ((2, 2), (3, 3), (4, 3), (5, 2)):
        for dx in range(-hw, hw + 1):
            dist = abs(dx)
            col = org[5] if (dist == 0 and dy in (3, 4)) else (org[4] if dist <= 1 else (red[3] if dx < 0 else red[2]))
            cv.px(cx + dx, y_top + dy, col)
    cv.hline(cx - 1, cx + 1, y_top + 6, org[3])
    cv.px(cx, y_top + 7, red[3])
    cv.px(cx, y_top + 8, org[4])


def paint_textless_emblem_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Textless black-lacquer & gilt-bronze horizontal plaque (`무문자 현판` for `signSlot`)."""
    org = cv.ramps["orange"]
    ku = cv.ramps["kuro"]
    cha = cv.ramps["cha"]
    cv.rect(x0, y0, x1, y1, org[3])
    cv.hline(x0, x1, y0, org[5])
    cv.vline(x0, y0, y1, org[4])
    cv.hline(x0, x1, y1, cha[2])
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, ku[1])
    # Centered symmetrical golden cloud/emblem motif (strictly non-text!)
    mcx = (x0 + x1) // 2
    mcy = (y0 + y1) // 2
    cv.hline(mcx - 3, mcx + 3, mcy, org[4])
    cv.px(mcx, mcy, org[5])
    cv.px(mcx - 5, mcy, cha[5])
    cv.px(mcx + 5, mcy, cha[5])


# ---------------------------------------------------------------------------
# 1. Roof & Cross-Gable Parts (7 parts)
# ---------------------------------------------------------------------------


def make_roof_and_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    kaw = pal.ramps["kawara"]
    rt = pal.ramps["rooftile"]
    org = pal.ramps["orange"]
    aka = pal.ramps["aka"]
    teal = pal.ramps["teal"]
    wh = pal.ramps["white"]
    crm = pal.ramps["cream"]
    cha = pal.ramps["cha"]
    brk = pal.ramps["brick"]

    # 1. mu_roof_hip_l (2x3 = 32x48, hip_34, 27px West vertical side eave + upturned corner + golden chimi)
    cv_l = Canvas(2, 3, pal)
    for y in range(9, 43):
        for x in range(0, 32):
            cv_l.px(x, y, giwa_field_px(cv_l, x, y, 9, 42, seed=101))
    paint_giwa_ridge_and_dancheong_eave(cv_l, 0, 31, ridge_y=5, eave_y=43)

    for y in range(0, 43):
        if y < 5:
            cv_l.hline(0, 31, y, None)
            continue
        if y < 21:
            # Upturned concave Eastern sweep on outer hip contour
            t_up = (y - 5) / 16.0
            outer_edge = int(round(((1.0 - t_up) ** 1.15) * 24))
            if outer_edge > 0:
                cv_l.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # Straight 3/4 vertical West side eave y=21..47 (27px >= 22px!)

        t_rib = (y - 5) / 37.0
        hip_rib = int(round(25 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                cv_l.px(x, y, org[4] if (y >= 36 and y % 2 == 0) else kaw[7])
            elif x == hip_rib + 1:
                cv_l.px(x, y, kaw[6] if (y % 4 != 0) else kaw[4])
            elif x == hip_rib + 2 and y >= 8:
                cv_l.px(x, y, kaw[3])
            elif x < hip_rib:
                # Sunlit West 3/4 hip facet — horizontal foreshortened giwa courses
                if x == outer_edge:
                    cv_l.px(x, y, org[4] if y in (21, 22) else kaw[7])
                else:
                    hb = (y - 5) % 3
                    vt = ((x + (y // 3) * 2) % 4) == 0
                    if hb == 2:
                        cv_l.px(x, y, kaw[4] if not vt else kaw[3])
                    elif hb == 0:
                        cv_l.px(x, y, kaw[7] if not vt else kaw[6])
                    else:
                        cv_l.px(x, y, kaw[6] if not vt else kaw[5])
    # Upturned corner horn finial at (0..2, 20..22) + golden dragon-tail chimi at (24, 5)
    cv_l.px(0, 20, org[5])
    cv_l.px(1, 20, org[4])
    paint_golden_chimi(cv_l, 24, 5, facing_right=False)
    cv_l.vline(0, 43, 47, kaw[4])
    out.append((
        {
            "id": "mu_roof_hip_l",
            "name": "무림 청기와 팔작·우진각 지붕 좌측 (황금치미)",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_l.to_image(),
    ))

    # 2. mu_roof_hip_mA (1x3 = 16x48)
    cv_ma = Canvas(1, 3, pal)
    for y in range(9, 43):
        for x in range(16):
            cv_ma.px(x, y, giwa_field_px(cv_ma, x, y, 9, 42, seed=103))
    paint_giwa_ridge_and_dancheong_eave(cv_ma, 0, 15, ridge_y=5, eave_y=43, gold_boss=False)
    out.append((
        {"id": "mu_roof_hip_mA", "name": "무림 청기와 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. mu_roof_hip_mB (1x3 = 16x48 — distinct celadon-glazed sheen + golden ridge boss)
    cv_mb = Canvas(1, 3, pal)
    for y in range(9, 43):
        for x in range(16):
            cv_mb.px(x, y, giwa_field_px(cv_mb, x, y, 9, 42, seed=211, celadon_glint=True))
    paint_giwa_ridge_and_dancheong_eave(cv_mb, 0, 15, ridge_y=5, eave_y=43, gold_boss=True)
    out.append((
        {"id": "mu_roof_hip_mB", "name": "무림 청기와 지붕 중앙 B (유약광)", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. mu_roof_hip_r (2x3 = 32x48, hip_34, 27px East vertical side eave + golden chimi)
    cv_r = Canvas(2, 3, pal)
    for y in range(9, 43):
        for x in range(32):
            cv_r.px(x, y, giwa_field_px(cv_r, x, y, 9, 42, seed=107))
    paint_giwa_ridge_and_dancheong_eave(cv_r, 0, 31, ridge_y=5, eave_y=43)

    for y in range(0, 43):
        if y < 5:
            cv_r.hline(0, 31, y, None)
            continue
        if y < 21:
            t_up = (y - 5) / 16.0
            outer_inset = int(round(((1.0 - t_up) ** 1.15) * 24))
            x_end = 31 - outer_inset
            if x_end < 31:
                cv_r.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31  # Straight vertical side eave y=21..47 (27px >= 22px!)

        t_rib = (y - 5) / 37.0
        rib_r = 31 - int(round(25 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_r.px(x, y, kaw[5] if (y % 4 != 0) else kaw[3])
            elif x == rib_r:
                cv_r.px(x, y, org[3] if (y >= 36 and y % 2 == 0) else rt[1])
            elif x > rib_r:
                # Shaded East 3/4 hip facet
                if x == x_end:
                    cv_r.px(x, y, org[3] if y in (21, 22) else rt[0])
                else:
                    hb = (y - 5) % 3
                    vt = ((x + (y // 3) * 2) % 4) == 0
                    if hb == 2:
                        cv_r.px(x, y, rt[0] if not vt else kaw[1])
                    elif hb == 0:
                        cv_r.px(x, y, kaw[3] if not vt else kaw[2])
                    else:
                        cv_r.px(x, y, kaw[2] if not vt else rt[1])
    cv_r.px(31, 20, org[4])
    cv_r.px(30, 20, org[3])
    paint_golden_chimi(cv_r, 7, 5, facing_right=True)
    cv_r.vline(31, 43, 47, rt[0])
    out.append((
        {
            "id": "mu_roof_hip_r",
            "name": "무림 청기와 팔작·우진각 지붕 우측 (황금치미)",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_r.to_image(),
    ))

    # 5. mu_gable_valley_4w (4x2 = 64x32, `^` valley join, tl/tr = 1.00 transparent)
    cv_gv = Canvas(4, 2, pal)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yt = int(round(dx * 0.88))  # yt(31)=0, yt(0)=28 -> y=28..31 100% opaque!
        for y in range(yt, 32):
            if y == yt:
                cv_gv.px(x, y, kaw[3] if x < 32 else rt[0])
            elif y == yt + 1 and x not in (30, 31, 32, 33):
                cv_gv.px(x, y, kaw[6] if x < 30 else kaw[2])
            else:
                cv_gv.px(x, y, _gable_diag_giwa_px(cv_gv, x, y))
    out.append((
        {"id": "mu_gable_valley_4w", "name": "무림 4칸 박공 골(^) 결합 지붕", "role": "gable_valley", "w": 4, "h": 2},
        cv_gv.to_image(),
    ))

    # 6. mu_gable_slope_4w (4x1 = 64x16, 8px Y-periodic diagonal giwa)
    cv_gs = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv_gs.px(x, y, _gable_diag_giwa_px(cv_gs, x, y))
    out.append((
        {"id": "mu_gable_slope_4w", "name": "무림 4칸 박공 사선 청기와 사면", "role": "gable_slope", "w": 4, "h": 1},
        cv_gs.to_image(),
    ))

    # 7. mu_gable_front_4w (4x2 = 64x32, palatial cross-gable pediment + dancheong bargeboard + lattice roundel)
    cv_gf = Canvas(4, 2, pal)
    for y in range(5, 29):
        for x in range(2, 62):
            cv_gf.px(x, y, plaster_wall_px(cv_gf, x, y, shade=(1 if x < 32 else 0), seed=53))

    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))  # 2 at apex -> 25 at outer eaves
        is_left = x < 32
        for y in range(32):
            if y < barge_y:
                cv_gf.px(x, y, _gable_diag_giwa_px(cv_gf, x, y))
            elif y == barge_y:
                cv_gf.px(x, y, kaw[7] if is_left else kaw[4])
            elif y == barge_y + 1:
                cv_gf.px(x, y, aka[5] if is_left else aka[3])
            elif y == barge_y + 2:
                cv_gf.px(x, y, teal[3] if (x % 3 != 0) else org[4])
            elif y == barge_y + 3:
                cv_gf.px(x, y, brk[1])
            elif y == barge_y + 4 and 2 <= x <= 61 and y <= 27:
                cv_gf.px(x, y, crm[2])
            elif x < 2 or x > 61:
                cv_gf.px(x, y, None)

    # Bottom entablature tie-beam (`y=28..31`, `x=2..61`, 100% opaque across `x=2..61` for C5 column contact!)
    for x in range(2, 62):
        b6 = x % 6
        cv_gf.px(x, 28, aka[4] if x < 48 else aka[3])
        cv_gf.px(x, 29, org[4] if b6 == 3 else (teal[3] if b6 in (1, 5) else brk[3]))
        cv_gf.px(x, 30, brk[2])
        cv_gf.px(x, 31, brk[1])

    # Crimson corner posts + central carved golden cloud-moon lattice roundel (`cx=31.5, cy=18.5`)
    paint_crimson_post_v(cv_gf, 2, 25, 31, width=3)
    paint_crimson_post_v(cv_gf, 59, 25, 31, width=3)
    for y in range(12, 26):
        for x in range(25, 39):
            dist = math.hypot(x - 31.5, y - 18.5)
            if 4.8 <= dist <= 6.0:
                cv_gf.px(x, y, brk[3] if x < 32 else brk[1])
            elif dist < 4.8:
                if abs(x - 31.5) < 0.8 or abs(y - 18.5) < 0.8:
                    cv_gf.px(x, y, cha[4])
                else:
                    cv_gf.px(x, y, org[5] if dist < 2.2 else org[4])
    # Gilded apex finial & hyeon-eo (`현어`) pendant
    for dx_f, dy_f, col in [(31, 0, org[5]), (32, 0, org[4]), (30, 1, org[4]), (31, 1, org[5]), (32, 1, org[4]), (33, 1, cha[5]), (31, 6, org[5]), (32, 6, org[4]), (31, 7, teal[4]), (32, 7, teal[3])]:
        cv_gf.px(dx_f, dy_f, col)

    out.append((
        {"id": "mu_gable_front_4w", "name": "무림 4칸 팔작 단청·원형창 박공 정면", "role": "gable_front", "w": 4, "h": 2},
        cv_gf.to_image(),
    ))
    return out


# ---------------------------------------------------------------------------
# 2. Walls, Grounded Plinths, Waist-Eave Bands & Full-Height Pillar (11 parts)
# ---------------------------------------------------------------------------


def make_wall_band_and_column_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    aka = pal.ramps["aka"]
    brk = pal.ramps["brick"]
    cha = pal.ramps["cha"]
    ced = pal.ramps["cedar"]
    teal = pal.ramps["teal"]
    org = pal.ramps["orange"]
    kaw = pal.ramps["kawara"]
    rt = pal.ramps["rooftile"]
    st = pal.ramps["stone"]
    ib = pal.ramps["ibushi"]

    def _paint_2f_wall_body(cv: Canvas, x0: int, x1: int, seed: int, celadon_tile: bool = False) -> None:
        for y in range(32):
            for x in range(x0, x1 + 1):
                if y in (26, 27):
                    # Carved cedar waist rail
                    cv.px(x, y, ced[4] if y == 26 else ced[2])
                elif y >= 28:
                    # Subtle grey-stone dado trim at bottom of 2F
                    cv.px(x, y, st[4] if y == 28 else (st[3] if (x + y) % 3 != 0 else st[2]))
                else:
                    cv.px(x, y, plaster_wall_px(cv, x, y, shade=0, seed=seed))
        if celadon_tile:
            # Small carved Jiangnan celadon diamond vent motif centered at (7..8, 12..15)
            for dy, hw in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
                for dx in range(-hw, hw + 1):
                    cv.px(8 + dx, 13 + dy, teal[4] if abs(dx) + abs(dy) == hw else teal[1])

    # 8. mu_wall_plaster_l (1x2 = 16x32, inset=2 left corner + crimson corner pillar)
    cv_wl = Canvas(1, 2, pal)
    _paint_2f_wall_body(cv_wl, 2, 15, seed=11)
    paint_crimson_post_v(cv_wl, 2, 0, 31, width=4)
    out.append(({"id": "mu_wall_plaster_l", "name": "무림 강남 백회벽·주칠기둥 상층 좌측", "role": "wall_left", "w": 1, "h": 2}, cv_wl.to_image()))

    # 9. mu_wall_plaster_mA (1x2 = 16x32, calm Jiangnan white plaster A)
    cv_wma = Canvas(1, 2, pal)
    _paint_2f_wall_body(cv_wma, 0, 15, seed=17, celadon_tile=False)
    out.append(({"id": "mu_wall_plaster_mA", "name": "무림 강남 백회벽 상층 중앙 A", "role": "wall_mid", "w": 1, "h": 2}, cv_wma.to_image()))

    # 10. mu_wall_plaster_mB (1x2 = 16x32, Jiangnan white plaster B with celadon vent)
    cv_wmb = Canvas(1, 2, pal)
    _paint_2f_wall_body(cv_wmb, 0, 15, seed=39, celadon_tile=True)
    out.append(({"id": "mu_wall_plaster_mB", "name": "무림 강남 백회벽 상층 중앙 B (청자창)", "role": "wall_mid", "w": 1, "h": 2}, cv_wmb.to_image()))

    # 11. mu_wall_plaster_r (1x2 = 16x32, inset=2 right corner + crimson corner pillar)
    cv_wr = Canvas(1, 2, pal)
    _paint_2f_wall_body(cv_wr, 0, 13, seed=21)
    paint_crimson_post_v(cv_wr, 10, 0, 31, width=4)
    out.append(({"id": "mu_wall_plaster_r", "name": "무림 강남 백회벽·주칠기둥 상층 우측", "role": "wall_right", "w": 1, "h": 2}, cv_wr.to_image()))

    def _paint_1f_plinth_wall(cv: Canvas, x0: int, x1: int, kind: str) -> None:
        for y in range(28):
            for x in range(x0, x1 + 1):
                if y < 16:
                    cv.px(x, y, plaster_wall_px(cv, x, y, shade=0, seed=61))
                elif y == 16:
                    cv.px(x, y, ced[3])
                else:
                    # Lower staggered bluestone dado (`y=17..27`)
                    cv.px(x, y, bluestone_ashlar_px(cv, x, y - 17, dark_basalt=False, seed=71))
        if kind == "l":
            paint_crimson_post_v(cv, 2, 0, 27, width=4)
        elif kind == "r":
            paint_crimson_post_v(cv, 10, 0, 27, width=4)
        paint_dark_bluestone_plinth(cv, x0, x1, 31)

    # 12..14. mu_wall_plinth_l / m / r (1x2 = 16x32, grounded=True)
    for suffix, role_s, label_ko, x0, x1 in [
        ("l", "wall_left", "좌측", 2, 15),
        ("m", "wall_mid", "중앙", 0, 15),
        ("r", "wall_right", "우측", 0, 13),
    ]:
        cv_p = Canvas(1, 2, pal)
        _paint_1f_plinth_wall(cv_p, x0, x1, suffix)
        out.append((
            {
                "id": f"mu_wall_plinth_{suffix}",
                "name": f"무림 청회석 하부벽·암색 주초석 1층 {label_ko}",
                "role": role_s,
                "w": 1,
                "h": 2,
                "grounded": True,
            },
            cv_p.to_image(),
        ))

    # 15..17. mu_band_eave_l / m / r (1x1 = 16x16, flying waist-eave + crimson balustrade + dancheong)
    for suffix, role_s, label_ko, bx0, bx1, wx0, wx1 in [
        ("l", "band_left", "좌측", 1, 15, 2, 15),
        ("m", "band_mid", "중앙", 0, 15, 0, 15),
        ("r", "band_right", "우측", 0, 14, 0, 13),
    ]:
        cv_b = Canvas(1, 1, pal)
        # Upper carved crimson wooden balustrade (`y=0..4`)
        for x in range(wx0, wx1 + 1):
            cv_b.px(x, 0, aka[5])
            cv_b.px(x, 1, brk[3])
            bal = (x % 4) in (1, 2)
            cv_b.px(x, 2, aka[4] if bal else st[1])
            cv_b.px(x, 3, brk[2] if bal else st[0])
            cv_b.px(x, 4, cha[4])
        # Projecting blue-grey giwa waist-eave (`눈썹처마`, `y=5..12`)
        for y in range(5, 11):
            for x in range(bx0, bx1 + 1):
                cv_b.px(x, y, giwa_field_px(cv_b, x, y, 5, 10, seed=83))
        for x in range(bx0, bx1 + 1):
            m4 = x % 4
            cv_b.px(x, 11, org[4] if m4 == 0 else (kaw[5] if m4 == 1 else rt[1]))
            cv_b.px(x, 12, aka[4] if m4 in (0, 1) else teal[2])
        # Lower shadow onto wall (`y=13..15` across `wx0..wx1` — clean warm soffit, zero bright stripe)
        for x in range(wx0, wx1 + 1):
            cv_b.px(x, 13, brk[2])
            cv_b.px(x, 14, brk[1])
            cv_b.px(x, 15, st[2])
        out.append((
            {"id": f"mu_band_eave_{suffix}", "name": f"무림 주칠난간·청기와 눈썹처마 띠 {label_ko}", "role": role_s, "w": 1, "h": 1},
            cv_b.to_image(),
        ))

    # 18. mu_col_crimson_3h (1x3 = 16x48, role="porch_column", minShaftPx=42 — P10 + C5!)
    #     Unbroken 47px (`y=0..46`) 3D cylindrical vermilion pillar + dougong capital + carved stone drum base!
    cv_col = Canvas(1, 3, pal)
    # `┬` Emerald-and-gold dancheong dougong bracket capital (`y=0..4`, `x=3..12`)
    for x in range(3, 13):
        cv_col.px(x, 0, org[4] if x in (5, 6, 9, 10) else aka[4])
        cv_col.px(x, 1, teal[4] if x <= 7 else teal[2])
    for x in range(4, 12):
        cv_col.px(x, 2, aka[5] if x <= 7 else brk[3])
        cv_col.px(x, 3, org[3] if x in (6, 7) else teal[2])
        cv_col.px(x, 4, brk[1])
    # Unbroken cylindrical vermilion shaft (`y=5..41`, `x=5..10` = 6px wide + 1px soft shadow `x=11`)
    shaft_prof = [aka[6], aka[5], brk[4], brk[3], brk[2], brk[1]]
    ring_prof = [org[5], org[4], cha[5], cha[4], cha[3], brk[2]]
    for y in range(5, 42):
        prof = ring_prof if y == 6 else shaft_prof
        for dx in range(6):
            cv_col.px(5 + dx, y, prof[dx])
        cv_col.px(11, y, st[2])
    # `┴` Carved bluestone drum pedestal (`주초석 고막이`, `y=42..46`, `x=3..12`; `y=47` transparent onto plinth!)
    for x in range(4, 12):
        cv_col.px(x, 42, st[6] if x <= 6 else (st[4] if x <= 9 else st[2]))
    for x in range(3, 13):
        cv_col.px(x, 43, st[5] if x <= 6 else (st[3] if x <= 9 else ib[2]))
        cv_col.px(x, 44, st[4] if x <= 6 else (ib[3] if x <= 9 else st[1]))
        cv_col.px(x, 45, ib[2] if x <= 7 else st[1])
        cv_col.px(x, 46, st[0])
    out.append((
        {
            "id": "mu_col_crimson_3h",
            "name": "무림 주칠 원통 통기둥·단청두공·주초석 3h",
            "role": "porch_column",
            "w": 1,
            "h": 3,
            "minShaftPx": 42,
        },
        cv_col.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 3. Windows, Monumental Portals, Arcades, Skybridge, Terraces & Towers (12 parts)
# ---------------------------------------------------------------------------


def make_portal_arcade_and_special_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    kaw = pal.ramps["kawara"]
    rt = pal.ramps["rooftile"]
    aka = pal.ramps["aka"]
    brk = pal.ramps["brick"]
    cha = pal.ramps["cha"]
    ced = pal.ramps["cedar"]
    org = pal.ramps["orange"]
    red = pal.ramps["red"]
    teal = pal.ramps["teal"]
    st = pal.ramps["stone"]
    ib = pal.ramps["ibushi"]
    ku = pal.ramps["kuro"]
    wh = pal.ramps["white"]
    flw = pal.ramps["floorwood"]
    stl = pal.ramps["steel"]

    # 19. mu_win_moon_lattice (2x2 = 32x32, circular Jianghu moon-lattice window with glowing paper)
    cv_wm = Canvas(2, 2, pal)
    cx, cy = 15.5, 15.5
    for y in range(3, 29):
        for x in range(3, 29):
            d = math.hypot(x - cx, y - cy)
            if 9.8 <= d <= 11.8:
                cv_wm.px(x, y, aka[4] if (x + y < 31) else brk[2])
            elif 8.6 <= d < 9.8:
                cv_wm.px(x, y, cha[5] if x < cx else cha[3])
            elif d < 8.6:
                is_fret = (abs(x - cx) in (0.5, 4.5)) or (abs(y - cy) in (0.5, 4.5))
                if is_fret:
                    cv_wm.px(x, y, brk[3] if x < cx else brk[1])
                else:
                    cv_wm.px(x, y, org[5] if d < 4.2 else (org[4] if y < cy else cha[6]))
    out.append(({"id": "mu_win_moon_lattice", "name": "무림 화선지 등불 원형 월문 격자창", "role": "window", "w": 2, "h": 2}, cv_wm.to_image()))

    # 20. mu_win_wooden_shutter (1x2 = 16x32, carved narrow cedar lattice window)
    cv_ws = Canvas(1, 2, pal)
    cv_ws.hline(2, 13, 3, kaw[5])
    cv_ws.hline(2, 13, 4, aka[4])
    cv_ws.rect(3, 5, 12, 25, brk[2])
    for y in range(6, 25):
        for x in range(4, 12):
            if x in (7, 8) or y in (10, 15, 20):
                cv_ws.px(x, y, cha[4] if x <= 7 else brk[3])
            else:
                cv_ws.px(x, y, org[5] if (y < 15 and x in (5, 9)) else org[4])
    cv_ws.hline(2, 13, 26, st[5])
    cv_ws.hline(3, 12, 27, st[2])
    out.append(({"id": "mu_win_wooden_shutter", "name": "무림 세로 목조 꽃살 격자창", "role": "window", "w": 1, "h": 2}, cv_ws.to_image()))

    # 21. mu_portal_orthodox_triple_gate (6x3 = 96x48, grand_portal, grounded=True, Stair-Overbite threshold!)
    cv_pg = Canvas(6, 3, pal)
    # Backing plaster & stone dado across x=0..95, y=0..47
    for y in range(48):
        for x in range(96):
            if y < 24:
                cv_pg.px(x, y, plaster_wall_px(cv_pg, x, y, shade=0, seed=91))
            else:
                cv_pg.px(x, y, bluestone_ashlar_px(cv_pg, x, y - 24, seed=93))
    # Upper overhanging giwa gate-lintel eave + dancheong frieze (`y=0..10`)
    for y in range(0, 6):
        for x in range(0, 96):
            cv_pg.px(x, y, giwa_field_px(cv_pg, x, y, 0, 5, seed=95, celadon_glint=True))
    for x in range(96):
        m4 = x % 4
        cv_pg.px(x, 6, org[4] if m4 == 0 else (kaw[5] if m4 == 1 else rt[1]))
        cv_pg.px(x, 7, aka[5] if m4 in (0, 1) else teal[3])
        cv_pg.px(x, 8, org[3] if (x % 8 == 4) else (teal[2] if x % 2 == 0 else brk[3]))
        cv_pg.px(x, 9, brk[2])
        cv_pg.px(x, 10, brk[1])

    # Textless black-and-gold sect plaque (`x=34..61, y=8..14`)
    paint_textless_emblem_plaque(cv_pg, 34, 8, 61, 14)

    # 3 Vermilion Portal Bays: left side gate `x=11..25`, grand center gate `x=34..61`, right side gate `x=70..84`
    for gx0, gx1, y_arch in [(11, 25, 19), (34, 61, 16), (70, 84, 19)]:
        gcx = (gx0 + gx1) / 2.0
        cv_pg.rect(gx0 - 1, y_arch - 1, gx1 + 1, 43, brk[2])
        for y in range(y_arch, 44):
            for x in range(gx0, gx1 + 1):
                if abs(x - gcx) < 1.0:
                    col = brk[1]  # center door seam (safe L > 24!)
                elif y in (y_arch + 4, y_arch + 11, y_arch + 18) and (x - gx0) % 3 == 1:
                    col = org[5]  # gilded brass door studs (`문정`)
                elif abs(x - gcx) in (3.5, 4.5) and y in (y_arch + 13, y_arch + 14):
                    col = org[4]  # golden beast-ring knockers
                else:
                    plank = (x - gx0) % 4
                    col = brk[4] if plank in (1, 2) and x < gcx else (brk[3] if plank != 0 else brk[2])
                cv_pg.px(x, y, col)

    # 4 Monumental Cylindrical Vermilion Pillars (`x=3..8, 27..32, 63..68, 87..92`) + stone drums
    for px0 in (3, 27, 63, 87):
        paint_crimson_post_v(cv_pg, px0, 10, 41, width=6)
        cv_pg.rect(px0 - 1, 42, px0 + 6, 44, st[5])
        cv_pg.hline(px0 - 1, px0 + 6, 45, st[2])

    # Hanging glowing red palace lanterns flanking center gate
    paint_palace_lantern(cv_pg, 22, 13)
    paint_palace_lantern(cv_pg, 73, 13)

    # Grounding plinth (`y=44..47`): dark bluestone on outer flanks (`x=0..31` & `64..95`, L~50 -> P8 PASS!),
    # and sunlit carved marble/bluestone Stair-Overbite threshold sill in center (`x=32..63`, L~165 -> C6 PASS!)
    paint_dark_bluestone_plinth(cv_pg, 0, 31, 47)
    paint_dark_bluestone_plinth(cv_pg, 64, 95, 47)
    for x in range(32, 64):
        cv_pg.px(x, 44, st[6])
        cv_pg.px(x, 45, st[5])
        cv_pg.px(x, 46, st[4] if x % 8 != 0 else st[3])
        cv_pg.px(x, 47, st[3] if x % 8 != 0 else st[2])
    out.append((
        {
            "id": "mu_portal_orthodox_triple_gate",
            "name": "무림 주칠 삼문·황금문정·홍등 대문 6x3",
            "role": "grand_portal",
            "w": 6,
            "h": 3,
            "grounded": True,
        },
        cv_pg.to_image(),
    ))

    # 22. mu_portal_biaoju_canopy (4x3 = 64x48, canopy_portal, grounded=True — projecting carriage/arena canopy!)
    cv_cp = Canvas(4, 3, pal)
    # Inset=2 (`x=2..61`) wall backing on y=14..47 + overhanging 3/4 giwa canopy roof across full `x=0..63, y=0..15`!
    for y in range(14, 48):
        for x in range(2, 62):
            cv_cp.px(x, y, bluestone_ashlar_px(cv_cp, x, y - 14, seed=111))
    # Overhanging 3/4 hipped giwa canopy roof (`y=1..14`, upturned corners at `x=0..3` & `60..63`)
    for y in range(1, 12):
        inset_c = max(0, int(round((11 - y) * 0.55)))
        for x in range(inset_c, 64 - inset_c):
            if y in (1, 2):
                cv_cp.px(x, y, org[4] if x in (inset_c, 63 - inset_c, 31, 32) else kaw[6])
            else:
                cv_cp.px(x, y, giwa_field_px(cv_cp, x, y, 3, 11, seed=113, celadon_glint=True))
    paint_giwa_ridge_and_dancheong_eave(cv_cp, 0, 63, ridge_y=1, eave_y=11, gold_boss=True)
    paint_textless_emblem_plaque(cv_cp, 19, 14, 44, 20)

    # Wide carriage/arena double portal (`x=16..47, y=22..44`) + stout foreground canopy columns (`x=4..9`, `x=54..59`)
    cv_cp.rect(15, 21, 48, 44, cha[3])
    for y in range(22, 45):
        for x in range(16, 48):
            if x in (31, 32):
                col = brk[1]
            elif y in (26, 33, 40) and (x % 3 == 0):
                col = org[5]
            else:
                col = brk[4] if ((x // 3) % 2 == 0 and x < 32) else brk[3]
            cv_cp.px(x, y, col)
    for px0 in (4, 54):
        paint_crimson_post_v(cv_cp, px0, 15, 42, width=6)
        cv_cp.rect(px0 - 1, 43, px0 + 6, 45, st[5])
    paint_palace_lantern(cv_cp, 13, 18)
    paint_palace_lantern(cv_cp, 50, 18)
    paint_dark_bluestone_plinth(cv_cp, 2, 15, 47)
    paint_dark_bluestone_plinth(cv_cp, 48, 61, 47)
    for x in range(16, 48):
        cv_cp.px(x, 45, st[6])
        cv_cp.px(x, 46, st[4])
        cv_cp.px(x, 47, st[2])
    out.append((
        {
            "id": "mu_portal_biaoju_canopy",
            "name": "무림 표국·비무전 돌출 청기와 캐노피 대문 4x3",
            "role": "canopy_portal",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_cp.to_image(),
    ))

    # 23. mu_arcade_forge_bay (4x2 = 64x32, arcade_bay, grounded=True, inset=2 -> x=2..61 seamless!)
    #     1F Open Martial Smithy & Armory Arcade: glowing coal furnace + 3/4 iron anvil + gleaming sword rack!
    cv_fg = Canvas(4, 2, pal)
    # Recessed stone interior floor & shaded back wall (`x=2..61, y=0..27`)
    for y in range(0, 28):
        for x in range(2, 62):
            if y < 20:
                cv_fg.px(x, y, st[1] if (x + y) % 5 != 0 else ib[1])
            else:
                # 3/4 flagstone workshop floor receding inward
                cv_fg.px(x, y, st[3] if ((x // 6 + y // 3) % 2 == 0) else st[2])
    # Glowing brick sword-forge hearth (`화로`, `x=9..24, y=8..25`)
    cv_fg.rect(9, 8, 24, 25, ib[3])
    cv_fg.hline(9, 24, 8, st[5])  # 3/4 top rim of forge hood
    cv_fg.hline(10, 23, 9, st[4])
    for y in range(14, 23):
        for x in range(12, 22):
            d_fire = math.hypot(x - 16.5, y - 19.0)
            if d_fire <= 2.4:
                cv_fg.px(x, y, org[5])
            elif d_fire <= 4.2:
                cv_fg.px(x, y, org[4] if (x + y) % 2 == 0 else red[3])
            elif d_fire <= 5.2:
                cv_fg.px(x, y, brk[3])
    # 3/4 Iron Anvil (`모루` on oak stump, `x=28..37, y=17..26` — bright 3/4 top face `stl[5]`!)
    cv_fg.rect(30, 22, 35, 26, cha[3])
    cv_fg.rect(28, 17, 37, 19, stl[5])  # 3/4 sunlit top face of anvil
    cv_fg.hline(27, 38, 18, stl[6])
    cv_fg.rect(29, 20, 36, 21, stl[2])
    # Weapon rack with upright gleaming steel broadswords (`검보 진열대`, `x=41..55, y=9..25`)
    cv_fg.rect(41, 22, 55, 25, cha[4])
    cv_fg.hline(41, 55, 14, cha[3])
    for sx_b in (43, 47, 51, 54):
        cv_fg.vline(sx_b, 9, 21, stl[6])
        cv_fg.vline(sx_b + 1, 10, 21, stl[4])
        cv_fg.hline(sx_b - 1, sx_b + 1, 18, org[4])  # brass sword crossguard
    # Overhead crimson beam (`y=0..4`), diagonal knee-braces, side & center crimson pillars (`x=2..6, 30..33? no, open span! 57..61`)
    cv_fg.rect(2, 0, 61, 3, brk[3])
    cv_fg.hline(2, 61, 0, aka[5])
    cv_fg.hline(2, 61, 4, teal[2])
    paint_crimson_post_v(cv_fg, 2, 0, 27, width=5)
    paint_crimson_post_v(cv_fg, 57, 0, 27, width=5)
    for i in range(5):
        cv_fg.px(7 + i, 8 - i, aka[4])
        cv_fg.px(56 - i, 8 - i, aka[3])
    paint_dark_bluestone_plinth(cv_fg, 2, 61, 31)
    out.append((
        {"id": "mu_arcade_forge_bay", "name": "무림 1층 개방 대장간 화로·모루·검가 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_fg.to_image(),
    ))

    # 24. mu_arcade_inn_bay (4x2 = 64x32, arcade_bay, grounded=True, inset=2)
    #     1F Open Jianghu Tavern & Tea Pavilion Arcade: wooden counter + bamboo steamers + celadon wine jars!
    cv_in = Canvas(4, 2, pal)
    for y in range(0, 28):
        for x in range(2, 62):
            cv_in.px(x, y, flw[1] if y < 19 else (flw[3] if (x // 5 + y // 3) % 2 == 0 else flw[2]))
    # Warm lit tavern back lattice & doorway (`x=25..38, y=6..27`)
    cv_in.rect(25, 6, 38, 27, cha[3])
    cv_in.rect(27, 8, 36, 27, org[4])
    cv_in.vline(31, 8, 27, cha[2])
    # 3/4 Wooden tavern counter (`x=7..23, y=17..26`) with bright top board (`cha[6]`) + bamboo bun steamers (`시루`)
    cv_in.rect(7, 17, 23, 19, cha[6])
    cv_in.rect(7, 20, 23, 26, cha[3])
    cv_in.rect(10, 13, 15, 17, org[5])
    cv_in.hline(10, 15, 15, cha[4])
    # Celadon-glazed Jianghu wine jars (`술독`, `x=42..54, y=17..26`) with red cloth seals!
    for jx in (42, 49):
        cv_in.rect(jx + 1, 17, jx + 4, 18, red[3])  # red cloth lid
        cv_in.rect(jx, 19, jx + 5, 25, teal[3])
        cv_in.vline(jx + 1, 19, 24, teal[5])
        cv_in.vline(jx + 5, 19, 25, teal[1])
    # Crimson lintel beam + hanging lantern + corner pillars + Stair-Overbite center stone step
    cv_in.rect(2, 0, 61, 3, brk[3])
    cv_in.hline(2, 61, 0, aka[5])
    cv_in.hline(2, 61, 4, org[3])
    paint_crimson_post_v(cv_in, 2, 0, 27, width=5)
    paint_crimson_post_v(cv_in, 57, 0, 27, width=5)
    paint_palace_lantern(cv_in, 41, 6)
    paint_dark_bluestone_plinth(cv_in, 2, 23, 31)
    paint_dark_bluestone_plinth(cv_in, 40, 61, 31)
    for x in range(24, 40):
        cv_in.px(x, 28, st[6])
        cv_in.px(x, 29, st[4])
        cv_in.px(x, 30, st[2])
        cv_in.px(x, 31, st[1])
    out.append((
        {"id": "mu_arcade_inn_bay", "name": "무림 1층 개방 주막·다원 시루·술독 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_in.to_image(),
    ))

    # 25. mu_piloti_cloister_walk (4x2 = 64x32, piloti_bay, grounded=True — >=44px bottom transparent!)
    cv_cl = Canvas(4, 2, pal)
    for y in range(0, 8):
        for x in range(64):
            cv_cl.px(x, y, giwa_field_px(cv_cl, x, y, 0, 7, seed=131, celadon_glint=True))
    for x in range(64):
        m4 = x % 4
        cv_cl.px(x, 8, org[4] if m4 == 0 else (kaw[5] if m4 == 1 else rt[1]))
        cv_cl.px(x, 9, aka[5] if m4 in (0, 1) else teal[3])
        cv_cl.px(x, 10, brk[3])
        cv_cl.px(x, 11, cha[4] if (x % 6 in (0, 5)) else brk[2])
    # Textless emblem plaque above central moon-archway (`x=22..41, y=8..13`)
    paint_textless_emblem_plaque(cv_cl, 22, 8, 41, 13)
    # 4 Crimson Cloister Piers (`x=0..3`, `17..21`, `42..46`, `60..63`) leaving `46px >= 16px` transparent ground openings!
    for px0, pw in [(0, 4), (17, 5), (42, 5), (60, 4)]:
        paint_crimson_post_v(cv_cl, px0, 11, 28, width=pw)
        cv_cl.rect(px0, 29, px0 + pw - 1, 29, st[5])
        cv_cl.rect(px0, 30, px0 + pw - 1, 30, st[1])
        cv_cl.rect(px0, 31, px0 + pw - 1, 31, st[0])
    # Delicate carved wooden fretwork valance (`낙양각`) at top of openings (`y=12..15`)
    for ox0, ox1 in [(4, 16), (22, 41), (47, 59)]:
        for x in range(ox0, ox1 + 1):
            dist_edge = min(x - ox0, ox1 - x)
            drop = 4 if dist_edge == 0 else (3 if dist_edge == 1 else (2 if dist_edge <= 3 else 1))
            for dy in range(drop):
                cv_cl.px(x, 12 + dy, aka[4] if dy == 0 else teal[3])
    out.append((
        {
            "id": "mu_piloti_cloister_walk",
            "name": "무림 강남 다원·비무장 개방 주칠 열주 회랑 4x2",
            "role": "piloti_bay",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_cl.to_image(),
    ))

    # 26. mu_skybridge_cloud_2f (4x3 = 64x48, skybridge — 44px transparent ground breezeway at y=47!)
    cv_sb = Canvas(4, 3, pal)
    # Upper 3/4 giwa gallery roof (`y=2..13`)
    cv_sb.hline(0, 63, 2, kaw[6])
    cv_sb.hline(0, 63, 3, org[4])
    for y in range(4, 12):
        for x in range(64):
            cv_sb.px(x, y, giwa_field_px(cv_sb, x, y, 4, 11, seed=141))
    for x in range(64):
        cv_sb.px(x, 12, kaw[5] if x % 2 == 0 else rt[1])
        cv_sb.px(x, 13, aka[5] if x % 4 in (0, 1) else teal[3])
    # Open air gallery columns & glowing corridor (`y=14..22`) + carved crimson balustrade (`y=23..28`)
    cv_sb.rect(0, 14, 63, 22, flw[2])
    for px0 in (2, 19, 41, 58):
        paint_crimson_post_v(cv_sb, px0, 14, 22, width=4)
    paint_palace_lantern(cv_sb, 12, 14)
    paint_palace_lantern(cv_sb, 32, 14)
    paint_palace_lantern(cv_sb, 51, 14)
    for x in range(64):
        cv_sb.px(x, 23, aka[6])
        cv_sb.px(x, 24, brk[4])
        bal = (x % 4) in (1, 2)
        cv_sb.px(x, 25, org[4] if bal else brk[1])
        cv_sb.px(x, 26, aka[4] if bal else rt[0])
        cv_sb.px(x, 27, cha[5])
        cv_sb.px(x, 28, brk[2])
    # Arched timber bridge deck & side piers (`x=0..9` and `x=54..63` down to `y=47` -> `44px >= 24px` clear breezeway!)
    for y in range(29, 48):
        for x in range(64):
            if x <= 9 or x >= 54:
                if y >= 44:
                    cv_sb.px(x, y, st[4] if y == 44 else (st[2] if y == 45 else (st[1] if y == 46 else st[0])))
                else:
                    cv_sb.px(x, y, brk[3] if x in (2, 3, 56, 57) else cha[2])
            else:
                # Curved wooden arch rib above y=36
                arch_y = 30 + int(round(((abs(x - 31.5) / 22.0) ** 2) * 8.0))
                if y <= arch_y:
                    cv_sb.px(x, y, cha[4] if y == arch_y - 1 else brk[2])
    out.append((
        {"id": "mu_skybridge_cloud_2f", "name": "무림 2층 주칠 운교(구름다리)·홍등 회랑 4x3", "role": "skybridge", "w": 4, "h": 3},
        cv_sb.to_image(),
    ))

    # 27. mu_terrace_brazier_wall (2x2 = 32x32, wall_fence, grounded=True — basalt retaining wall + balustrade + fire brazier!)
    cv_tw = Canvas(2, 2, pal)
    # Stone balustrade (`y=0..8`) + dark basalt retaining wall (`y=9..27`) + grounded plinth (`y=28..31`)
    cv_tw.hline(0, 31, 0, st[6])
    cv_tw.hline(0, 31, 1, st[4])
    for y in range(2, 7):
        for x in range(32):
            m4 = x % 4
            cv_tw.px(x, y, st[5] if m4 == 1 else (st[3] if m4 == 2 else ib[1]))
    cv_tw.hline(0, 31, 7, st[5])
    cv_tw.hline(0, 31, 8, ib[2])
    for y in range(9, 28):
        for x in range(32):
            cv_tw.px(x, y, bluestone_ashlar_px(cv_tw, x, y - 9, dark_basalt=True, seed=151))
    paint_dark_bluestone_plinth(cv_tw, 0, 31, 31)
    # Sculpted bronze fire brazier (`화로 보루`, centered at `x=11..20, y=0..11`)
    cv_tw.rect(12, 5, 19, 9, cha[3])
    cv_tw.hline(11, 20, 5, org[4])
    for dy, hw, col in [(4, 3, red[3]), (3, 3, org[4]), (2, 2, org[5]), (1, 1, org[5]), (0, 0, org[4])]:
        cv_tw.hline(15 - hw, 16 + hw, dy, col)
    out.append((
        {"id": "mu_terrace_brazier_wall", "name": "무림 현무암 석축 난간·청동 화로 보루 2x2", "role": "wall_fence", "w": 2, "h": 2, "grounded": True},
        cv_tw.to_image(),
    ))

    # 28. mu_terrace_grand_stair (6x2 = 96x32, terrace_stair, grounded=True — Stair Overbite C6 PASS!)
    cv_st = Canvas(6, 2, pal)
    # Flanking basalt retaining walls (`x=0..15` and `x=80..95`)
    for sx0, sx1 in [(0, 15), (80, 95)]:
        cv_st.hline(sx0, sx1, 0, st[6])
        cv_st.hline(sx0, sx1, 1, st[4])
        for y in range(2, 7):
            for x in range(sx0, sx1 + 1):
                cv_st.px(x, y, st[5] if (x % 4 == 1) else (st[3] if x % 4 == 2 else ib[1]))
        cv_st.hline(sx0, sx1, 7, st[5])
        cv_st.hline(sx0, sx1, 8, ib[2])
        for y in range(9, 28):
            for x in range(sx0, sx1 + 1):
                cv_st.px(x, y, bluestone_ashlar_px(cv_st, x, y - 9, dark_basalt=True, seed=157))
        paint_dark_bluestone_plinth(cv_st, sx0, sx1, 31)

    # Central 4-tile (`x=16..79`) Grand Stone Steps with carved cheek rails (`x=16..20`, `75..79`) & Stair Overbite (`y=0..2` bright!)
    for y in range(32):
        step_i = y // 4
        ry = y % 4
        for x in range(16, 80):
            if x <= 20 or x >= 75:
                # Stepped stone `소매돌` cheek balustrades
                if y >= 29:
                    col = st[1] if y == 29 else st[0]
                elif ry == 0:
                    col = wh[5]
                else:
                    col = st[5] if x < 48 else st[4]
                cv_st.px(x, y, col)
            elif 43 <= x <= 52 and y < 30:
                # Central carved cloud-dragon imperial spirit-way slab (`어계 답도`)
                if ry == 0:
                    col = st[6]
                elif (x + y) % 3 == 0:
                    col = wh[5]
                else:
                    col = st[4] if ry < 3 else st[3]
                cv_st.px(x, y, col)
            else:
                if y == 31:
                    col = st[0]
                elif y == 30:
                    col = st[2]
                elif ry == 0:
                    col = wh[5]  # sunlit step tread nose (L ~ 236 -> C6 Overbite!)
                elif ry in (1, 2):
                    col = st[5] if (x + step_i) % 7 != 0 else st[6]
                else:
                    col = st[3]  # gentle step riser shadow (L = 136 >> 24 -> ZERO dark trench!)
                cv_st.px(x, y, col)
    out.append((
        {
            "id": "mu_terrace_grand_stair",
            "name": "무림 돌월대·천마단 광폭 운룡 답도 대계단 6x2",
            "role": "terrace_stair",
            "w": 6,
            "h": 2,
            "grounded": True,
        },
        cv_st.to_image(),
    ))

    # 29. mu_tower_pagoda_top (4x4 = 64x64, tower_top, projection="pavilion_34", minSideEavePx=14)
    #     62px overhanging 3/4 4-slope pavilion giwa roof (`x=1..62`, 20px vertical side eaves!)
    #     over 46px (`x=9..54`, 16px >= 8px overhang!) open crimson belfry with golden bronze bell (`범종`)!
    cv_tp = Canvas(4, 4, pal)
    # Lower transition collar & crimson balcony (`x=9..54`, `y=34..63`, width=46px!)
    for y in range(52, 64):
        for x in range(9, 55):
            cv_tp.px(x, y, giwa_field_px(cv_tp, x, y, 52, 61, seed=171) if y < 60 else (aka[4] if y == 61 else rt[1]))
    # Open belfry chamber (`x=11..52, y=34..51`) + golden bronze temple bell (`범종`, `x=26..37, y=36..47`)
    cv_tp.rect(11, 34, 52, 51, st[0])
    for px0 in (9, 18, 43, 52):
        paint_crimson_post_v(cv_tp, px0, 34, 51, width=3)
    # Sculpted 3D golden bronze temple bell (`범종`) + wooden striker beam (`당목`)
    cv_tp.rect(30, 35, 33, 36, org[4])
    for by in range(37, 47):
        bhw = 4 if by < 44 else 5
        for bx in range(32 - bhw, 32 + bhw):
            dist_l = bx - (32 - bhw)
            col = org[5] if dist_l in (1, 2) else (org[4] if dist_l <= 4 else (org[3] if by != 42 else cha[4]))
            cv_tp.px(bx, by, col)
    cv_tp.hline(39, 49, 42, cha[5])  # wooden striker log
    # Carved crimson belfry railing (`y=47..51`, `x=9..54`)
    for x in range(9, 55):
        cv_tp.px(x, 47, aka[6])
        cv_tp.px(x, 48, brk[3])
        cv_tp.px(x, 49, org[4] if x % 3 == 1 else brk[1])
        cv_tp.px(x, 50, aka[4])
        cv_tp.px(x, 51, cha[4])

    # True 3/4 4-Slope Pavilion Giwa Roof (`x=1..62`, `y=3..33`, 21px vertical side eaves `y=13..33`!)
    # Golden lotus spire finial (`보주 상륜부`, `x=29..34, y=0..4`)
    cv_tp.vline(31, 0, 4, org[5])
    cv_tp.vline(32, 0, 4, org[4])
    cv_tp.hline(29, 34, 3, org[4])
    for y in range(4, 34):
        hw = 2.0 + ((y - 4) / 9.0) * 28.5 if y < 13 else 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        fh_hw = 1.0 + ((y - 4) / 29.0) * 29.5
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            if y == 33:
                col = aka[5] if x % 4 in (0, 1) else teal[3]
            elif y == 32:
                col = org[4] if x % 4 == 0 else kaw[5]
            elif abs(x - f_lx) <= 1.1:
                col = org[4] if y >= 28 else kaw[7]
            elif abs(x - f_rx) <= 1.1:
                col = org[3] if y >= 28 else rt[1]
            elif x < f_lx:
                # Sunlit West 3/4 pavilion roof facet
                col = kaw[7] if (y % 3 == 0) else (kaw[6] if (x + y) % 2 == 0 else kaw[5])
            elif x > f_rx:
                # Shaded East 3/4 pavilion roof facet
                col = rt[0] if x == xb else (kaw[3] if y % 3 == 0 else kaw[2])
            else:
                col = giwa_field_px(cv_tp, x, y, 4, 31, seed=173, celadon_glint=True)
            cv_tp.px(x, y, col)
    out.append((
        {
            "id": "mu_tower_pagoda_top",
            "name": "무림 3/4 사모지붕 황금범종 누각 상부 4x4",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 14,
        },
        cv_tp.to_image(),
    ))

    # 30. mu_chimney_forge_2x2 (2x2 = 32x32, role="chimney_topdown" — P9 Official Gate!)
    #     Bright 3/4 stone cap rim `□` (`wh[5]` L=236 >= 95) + dark soot flue well `■` (`ku[0]` L=18.5 <= 50)!
    cv_ch = Canvas(2, 2, pal)
    for x0, y_top, y_bot in [(4, 1, 28), (18, 3, 30)]:
        cap_l, cap_r = x0 - 1, x0 + 9
        cv_ch.hline(cap_l + 1, cap_r - 1, y_top, st[5])
        for fy in (y_top + 1, y_top + 2):
            cv_ch.px(cap_l, fy, st[5])
            cv_ch.px(cap_l + 1, fy, wh[5])
            cv_ch.hline(cap_l + 2, cap_r - 3, fy, ku[0])  # deep soot flue hole `■` (minL=18.5 <= 50!)
            cv_ch.px(cap_r - 2, fy, st[4])
            cv_ch.px(cap_r - 1, fy, st[3])
            cv_ch.px(cap_r, fy, st[1])
        cv_ch.hline(cap_l, cap_r, y_top + 3, wh[5])  # sunlit 3/4 front rim `□` (maxL=236 >= 95!)
        cv_ch.px(cap_r, y_top + 3, st[3])
        cv_ch.hline(cap_l, cap_r, y_top + 4, st[4])
        cv_ch.hline(x0, x0 + 8, y_top + 5, st[1])
        for sy in range(y_top + 6, y_bot):
            for sx in range(x0, x0 + 9):
                if sx >= x0 + 6:
                    cv_ch.px(sx, sy, st[1] if (sy % 4 == 3) else st[2])
                else:
                    cv_ch.px(sx, sy, bluestone_ashlar_px(cv_ch, sx, sy, seed=181))
        cv_ch.hline(x0 - 1, x0 + 9, y_bot, kaw[5])
        if y_bot + 1 < 32:
            cv_ch.hline(x0 - 1, x0 + 9, y_bot + 1, rt[1])
    out.append((
        {"id": "mu_chimney_forge_2x2", "name": "무림 화덕·주방 3/4 연통 쌍둥이 청석 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    # 31. mu_portal_shop_3x2 (3x2 = 48x32, role="portal", grounded=True — Everyday Jianghu Town Shop & Clinic Portal)
    cv_ps = Canvas(3, 2, pal)
    for y in range(6, 28):
        for x in range(0, 48):
            if y < 16:
                cv_ps.px(x, y, plaster_wall_px(cv_ps, x, y, shade=0, seed=191))
            else:
                cv_ps.px(x, y, bluestone_ashlar_px(cv_ps, x, y - 16, seed=193))
    for y in range(0, 4):
        for x in range(0, 48):
            cv_ps.px(x, y, giwa_field_px(cv_ps, x, y, 0, 3, seed=195, celadon_glint=True))
    for x in range(0, 48):
        m4 = x % 4
        cv_ps.px(x, 4, org[4] if m4 == 0 else (kaw[5] if m4 == 1 else rt[1]))
        cv_ps.px(x, 5, aka[5] if m4 in (0, 1) else teal[3])
    paint_textless_emblem_plaque(cv_ps, 12, 6, 35, 11)
    cv_ps.rect(13, 12, 34, 28, cha[3])
    for y in range(13, 28):
        for x in range(14, 34):
            if x in (23, 24):
                col = brk[1]
            elif y in (17, 22) or x in (18, 29):
                col = cha[4]
            else:
                col = org[5] if (y < 21 and x in (16, 17, 26, 27)) else org[4]
            cv_ps.px(x, y, col)
    paint_crimson_post_v(cv_ps, 8, 6, 27, width=4)
    paint_crimson_post_v(cv_ps, 36, 6, 27, width=4)
    paint_palace_lantern(cv_ps, 4, 8)
    paint_palace_lantern(cv_ps, 43, 8)
    paint_dark_bluestone_plinth(cv_ps, 0, 13, 31)
    paint_dark_bluestone_plinth(cv_ps, 34, 47, 31)
    for x in range(14, 34):
        cv_ps.px(x, 28, st[5])
        cv_ps.px(x, 29, st[4])
        cv_ps.px(x, 30, st[2])
        cv_ps.px(x, 31, st[1])
    out.append((
        {"id": "mu_portal_shop_3x2", "name": "무림 저잣거리 상점·의관 청기와 현판 출입문 3x2", "role": "portal", "w": 3, "h": 2, "grounded": True},
        cv_ps.to_image(),
    ))

    # 32. mu_portal_vault_3x2 (3x2 = 48x32, role="portal", grounded=True — Fortified Jianghu Money-House & Vault Gate)
    cv_pv = Canvas(3, 2, pal)
    for y in range(5, 28):
        for x in range(0, 48):
            cv_pv.px(x, y, bluestone_ashlar_px(cv_pv, x, y - 5, dark_basalt=(y >= 15), seed=197))
    for y in range(0, 4):
        for x in range(0, 48):
            cv_pv.px(x, y, giwa_field_px(cv_pv, x, y, 0, 3, seed=199))
    cv_pv.hline(0, 47, 4, org[4])
    cv_pv.hline(0, 47, 5, teal[2])
    # Gilded bronze coin-emblem plaque (round coin + square center hole, strictly non-text)
    paint_textless_emblem_plaque(cv_pv, 12, 6, 35, 11)
    cv_pv.rect(22, 7, 25, 10, org[5])
    cv_pv.rect(23, 8, 24, 9, ku[1])
    # Heavy iron-studded basalt vault double doors (`x=14..33, y=12..28`)
    cv_pv.rect(13, 12, 34, 28, stl[2])
    for y in range(13, 28):
        for x in range(14, 34):
            if x in (23, 24):
                col = ku[1]
            elif y in (16, 21, 25) and (x % 3 == 0):
                col = org[5]
            elif y in (15, 20, 24):
                col = stl[4]
            else:
                col = stl[3] if ((x // 2) % 2 == 0 and x < 24) else stl[2]
            cv_pv.px(x, y, col)
    # Flanking carved stone Pixiu/guardian lion pedestals (`x=4..9`, `38..43`)
    for lx0 in (4, 38):
        cv_pv.rect(lx0, 18, lx0 + 4, 23, st[5])
        cv_pv.rect(lx0 + 1, 15, lx0 + 3, 17, org[4])
        cv_pv.rect(lx0 - 1, 24, lx0 + 5, 27, st[3])
    paint_dark_bluestone_plinth(cv_pv, 0, 47, 31)
    for x in range(16, 32):
        cv_pv.px(x, 28, st[5])
        cv_pv.px(x, 29, st[3])
    out.append((
        {"id": "mu_portal_vault_3x2", "name": "무림 강호 전장·표국 철갑 금고문 3x2", "role": "portal", "w": 3, "h": 2, "grounded": True},
        cv_pv.to_image(),
    ))

    # 33. mu_arcade_apothecary_4w (4x2 = 64x32, role="arcade_bay", grounded=True — Apothecary Herb Cabinets & Pill Gourd Furnace)
    cv_ap = Canvas(4, 2, pal)
    for y in range(0, 28):
        for x in range(2, 62):
            cv_ap.px(x, y, flw[1] if y < 19 else (flw[3] if (x // 5 + y // 3) % 2 == 0 else flw[2]))
    # Hundred-herb wooden drawer cabinet (`백미장 약장`, `x=8..27, y=6..25`) with brass pulls
    cv_ap.rect(8, 6, 27, 25, cha[3])
    cv_ap.hline(8, 27, 6, cha[5])
    for gy_d in range(8, 24, 4):
        for gx_d in range(9, 26, 4):
            cv_ap.rect(gx_d, gy_d, gx_d + 2, gy_d + 2, cha[5])
            cv_ap.px(gx_d + 1, gy_d + 1, org[5])
    # Physician counter & celadon medicine gourds (`x=29..40, y=17..26`)
    cv_ap.rect(29, 18, 40, 20, cha[6])
    cv_ap.rect(29, 21, 40, 26, cha[3])
    for gx_g in (31, 36):
        cv_ap.rect(gx_g, 15, gx_g + 2, 17, teal[4])
        cv_ap.px(gx_g + 1, 14, teal[5])
        cv_ap.px(gx_g + 1, 13, red[3])
    # Glowing bronze alchemical pill cauldron (`단약로`, `x=44..55, y=10..26`) + jade herb bundles
    cv_ap.rect(45, 22, 54, 26, ib[2])
    for py_f in range(12, 23):
        hw_f = 4 if py_f in (12, 22) else (6 if 15 <= py_f <= 19 else 5)
        for px_f in range(50 - hw_f, 50 + hw_f):
            if 48 <= px_f <= 51 and 16 <= py_f <= 19:
                cv_ap.px(px_f, py_f, org[5] if (px_f + py_f) % 2 == 0 else red[3])
            else:
                cv_ap.px(px_f, py_f, org[4] if px_f < 50 else cha[4])
    cv_ap.rect(48, 9, 51, 11, org[5])
    for hx_b in (13, 21, 34):
        cv_ap.rect(hx_b, 5, hx_b + 2, 8, pal.ramps["midori"][5])
    cv_ap.rect(2, 0, 61, 3, brk[3])
    cv_ap.hline(2, 61, 0, aka[5])
    cv_ap.hline(2, 61, 4, teal[3])
    paint_crimson_post_v(cv_ap, 2, 0, 27, width=5)
    paint_crimson_post_v(cv_ap, 57, 0, 27, width=5)
    paint_dark_bluestone_plinth(cv_ap, 2, 61, 31)
    out.append((
        {"id": "mu_arcade_apothecary_4w", "name": "무림 약왕곡 백미장 약장·청동 단약로 의관 아케이드 4x2", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_ap.to_image(),
    ))

    # 34. mu_arcade_silk_3w (3x2 = 48x32, role="arcade_bay", grounded=True — Jiangnan Silk & Brocade Bolt Display Arcade)
    cv_sk = Canvas(3, 2, pal)
    for y in range(0, 28):
        for x in range(2, 46):
            cv_sk.px(x, y, flw[1] if y < 18 else (flw[3] if (x // 4 + y // 3) % 2 == 0 else flw[2]))
    # Hanging silk canopy drapes (`y=4..8`) + tiered brocade fabric bolt racks (`x=8..39, y=9..26`)
    silk_ramps = [pal.ramps["pink"], teal, pal.ramps["blue"], org]
    for idx_s, sx0 in enumerate((8, 16, 24, 32)):
        sr = silk_ramps[idx_s]
        # Hanging banner swatch
        for sy_b in range(5, 11):
            for sx_b in range(sx0, sx0 + 6):
                cv_sk.px(sx_b, sy_b, sr[5] if sx_b < sx0 + 3 else sr[3])
        # Rolled 3/4 upright & stacked silk bolts on wooden table
        cv_sk.rect(sx0 - 1, 21, sx0 + 6, 26, cha[4])
        cv_sk.hline(sx0 - 1, sx0 + 6, 21, cha[6])
        for sy_r in range(13, 21):
            for sx_r in range(sx0, sx0 + 6):
                cv_sk.px(sx_r, sy_r, org[5] if sy_r == 17 else (sr[5] if sx_r in (sx0 + 1, sx0 + 2) else sr[3]))
    cv_sk.rect(2, 0, 45, 3, brk[3])
    cv_sk.hline(2, 45, 0, aka[5])
    cv_sk.hline(2, 45, 4, org[4])
    paint_crimson_post_v(cv_sk, 2, 0, 27, width=4)
    paint_crimson_post_v(cv_sk, 42, 0, 27, width=4)
    paint_dark_bluestone_plinth(cv_sk, 2, 45, 31)
    out.append((
        {"id": "mu_arcade_silk_3w", "name": "무림 강남 비단·금수 포목 진열 아케이드 3x2", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True},
        cv_sk.to_image(),
    ))

    # 35. mu_arcade_scholar_2w (2x2 = 32x32, role="arcade_bay", grounded=True — Jiangnan Siheyuan Moon-Gate & Study Door)
    cv_sc = Canvas(2, 2, pal)
    for y in range(0, 28):
        for x in range(0, 32):
            cv_sc.px(x, y, plaster_wall_px(cv_sc, x, y, shade=0, seed=205))
    cv_sc.hline(0, 31, 0, kaw[5])
    cv_sc.hline(0, 31, 1, teal[3])
    paint_textless_emblem_plaque(cv_sc, 6, 3, 25, 8)
    # Circular Jiangnan Moon-Gate arch (`월문`, `cx=15.5, cy=19.5, r=10.5`) framing warm lit cedar lattice double doors
    for y in range(9, 28):
        for x in range(4, 28):
            d_m = math.hypot(x - 15.5, y - 19.5)
            if d_m <= 10.8:
                if d_m >= 9.2:
                    cv_sc.px(x, y, st[3] if x > 16 else st[5])
                elif x in (15, 16):
                    cv_sc.px(x, y, cha[2])
                elif (x % 3 == 0) or (y % 4 == 0):
                    cv_sc.px(x, y, cha[4])
                else:
                    cv_sc.px(x, y, org[5] if y < 19 else org[4])
    paint_dark_bluestone_plinth(cv_sc, 0, 7, 31)
    paint_dark_bluestone_plinth(cv_sc, 24, 31, 31)
    for x in range(8, 24):
        cv_sc.px(x, 28, st[5])
        cv_sc.px(x, 29, st[4])
        cv_sc.px(x, 30, st[2])
        cv_sc.px(x, 31, st[1])
    out.append((
        {"id": "mu_arcade_scholar_2w", "name": "무림 강남 백벽 사합원 원형 월문·서재문 2x2", "role": "arcade_bay", "w": 2, "h": 2, "grounded": True},
        cv_sc.to_image(),
    ))

    # 36. mu_crown_gourd_2w (2x2 = 32x32, role="crown", projection="pavilion_34", minSideEavePx=10)
    #     3/4 Giwa Cupola (`x=2..29`, w_roof=28, side eaves y=8..19 = 12px >= 10px) + Golden Gourd Finial + 16px Neck (`x=8..23`)!
    cv_cg = Canvas(2, 2, pal)
    # Golden alchemical gourd finial (`y=0..5`)
    cv_cg.rect(15, 0, 16, 1, org[5])
    cv_cg.rect(14, 2, 17, 3, org[4])
    cv_cg.rect(13, 4, 18, 5, org[5])
    for y in range(6, 20):
        inset_g = max(0, (8 - y) * 3) if y < 8 else 0
        xl_g, xr_g = 2 + inset_g, 29 - inset_g
        for x in range(xl_g, xr_g + 1):
            if y == 19:
                cv_cg.px(x, y, aka[5] if x % 2 == 0 else teal[3])
            elif y == 18:
                cv_cg.px(x, y, org[4] if x % 4 == 0 else kaw[5])
            elif x <= xl_g + 1:
                cv_cg.px(x, y, org[4] if y in (8, 18) else kaw[7])
            elif x >= xr_g - 1:
                cv_cg.px(x, y, rt[0])
            else:
                cv_cg.px(x, y, giwa_field_px(cv_cg, x, y, 6, 17, seed=209, celadon_glint=True))
    # Narrower crimson lattice cupola lantern neck (`x=8..23`, w_shaft=16 -> 28-16=12px >= 8px overhang!)
    for y in range(20, 31):
        for x in range(8, 24):
            if y >= 29:
                cv_cg.px(x, y, kaw[5] if y == 29 else rt[1])
            elif x in (8, 9, 22, 23):
                cv_cg.px(x, y, aka[5] if x < 16 else brk[2])
            else:
                cv_cg.px(x, y, cha[4] if (x % 3 == 0 or y == 24) else org[5])
    out.append((
        {
            "id": "mu_crown_gourd_2w",
            "name": "무림 황금호리병 보주 청기와 소누각 옥탑 2x2",
            "role": "crown",
            "w": 2,
            "h": 2,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        cv_cg.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# Part 2 — 8 Diverse Multi-Topology Compounds (Covering ALL 8 Topologies!)
# ---------------------------------------------------------------------------


def _wall_stamps(
    x0: int,
    y0: int,
    w: int,
    *,
    grounded: bool = False,
    left_outer: bool = True,
    right_outer: bool = True,
) -> list[dict[str, Any]]:
    if grounded:
        lp = "mu_wall_plinth_l" if left_outer else "mu_wall_plinth_m"
        mids = ["mu_wall_plinth_m"]
        rp = "mu_wall_plinth_r" if right_outer else "mu_wall_plinth_m"
    else:
        lp = "mu_wall_plaster_l" if left_outer else "mu_wall_plaster_mA"
        mids = ["mu_wall_plaster_mA", "mu_wall_plaster_mB"]
        rp = "mu_wall_plaster_r" if right_outer else "mu_wall_plaster_mB"
    st: list[dict[str, Any]] = [{"part": lp, "x": x0, "y": y0}]
    for idx, cx in enumerate(range(x0 + 1, x0 + w - 1)):
        st.append({"part": mids[idx % len(mids)], "x": cx, "y": y0})
    if w > 1:
        st.append({"part": rp, "x": x0 + w - 1, "y": y0})
    return st


def _band_stamps(x0: int, y0: int, w: int, *, left_outer: bool = True, right_outer: bool = True) -> list[dict[str, Any]]:
    lp = "mu_band_eave_l" if left_outer else "mu_band_eave_m"
    rp = "mu_band_eave_r" if right_outer else "mu_band_eave_m"
    st: list[dict[str, Any]] = [{"part": lp, "x": x0, "y": y0}]
    for cx in range(x0 + 1, x0 + w - 1):
        st.append({"part": "mu_band_eave_m", "x": cx, "y": y0})
    if w > 1:
        st.append({"part": rp, "x": x0 + w - 1, "y": y0})
    return st


def build_compound_specs() -> list[dict[str, Any]]:
    r_mids = ["mu_roof_hip_mA", "mu_roof_hip_mB"]

    # 1. mu-bgen-orthodox-sect-palace (courtyard_u, XL 16x12 = 192)
    c1: list[dict[str, Any]] = [
        # Lower 16w Main Hall Roof (y=2..4) + Upper 8w Clerestory Double-Tier Roof (`청기와 중층 본전`, x=4..11, y=0..4)
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 16, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        {"macro": "ridge_span", "x": 4, "y": 0, "w": 8, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(4, 3, 8, grounded=False),
        {"part": "mu_win_moon_lattice", "x": 7, "y": 3},
        {"part": "mu_win_wooden_shutter", "x": 5, "y": 3},
        {"part": "mu_win_wooden_shutter", "x": 10, "y": 3},
        *_band_stamps(0, 5, 16),
        *_wall_stamps(0, 6, 16, grounded=True),
        {"part": "mu_portal_orthodox_triple_gate", "x": 5, "y": 5},
        # Unbroken 3h Crimson Pillars (`P10`+`C5`: top y=5 touches roof y=4, foot y=7 lands on plinth y=7!)
        {"part": "mu_col_crimson_3h", "x": 4, "y": 5},
        {"part": "mu_col_crimson_3h", "x": 11, "y": 5},
        # Stone Terrace Braziers + Grand Stair (`돌월대 대계단`, x=4..11, y=8..9)
        {"part": "mu_terrace_brazier_wall", "x": 4, "y": 8},
        {"part": "mu_terrace_brazier_wall", "x": 10, "y": 8},
        {"part": "mu_terrace_grand_stair", "x": 5, "y": 8},
        # Projecting Left (`x=0..3`) & Right (`x=12..15`) Side Pavilions (`좌우 익각`, y=3..11)
        {"macro": "gable_wing", "x": 0, "y": 3, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 1, "front": "mu_gable_front_4w"},
        *_wall_stamps(0, 8, 4, grounded=False, left_outer=True, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 8},
        *_wall_stamps(0, 10, 4, grounded=True, left_outer=True, right_outer=False),
        {"part": "mu_win_wooden_shutter", "x": 1, "y": 10},
        {"part": "mu_win_wooden_shutter", "x": 2, "y": 10},
        {"macro": "gable_wing", "x": 12, "y": 3, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 1, "front": "mu_gable_front_4w"},
        *_wall_stamps(12, 8, 4, grounded=False, left_outer=False, right_outer=True),
        {"part": "mu_win_moon_lattice", "x": 13, "y": 8},
        *_wall_stamps(12, 10, 4, grounded=True, left_outer=False, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 13, "y": 10},
        {"part": "mu_win_wooden_shutter", "x": 14, "y": 10},
    ]

    # 2. mu-bgen-cloud-bridge-inn (skybridge_twin, L 14x10 = 140)
    c2: list[dict[str, Any]] = [
        # Left 3F Tavern Main Tower (`x=0..5, y=0..8`)
        {"part": "mu_chimney_forge_2x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 6, grounded=False),
        {"part": "mu_win_moon_lattice", "x": 2, "y": 4},
        {"part": "mu_win_wooden_shutter", "x": 1, "y": 4},
        {"part": "mu_win_wooden_shutter", "x": 4, "y": 4},
        *_band_stamps(0, 6, 6, right_outer=False),
        *_wall_stamps(0, 7, 6, grounded=True, right_outer=False),
        {"part": "mu_arcade_inn_bay", "x": 1, "y": 7},
        {"part": "mu_col_crimson_3h", "x": 5, "y": 4},
        # 2F Vermilion Cloud Skybridge (`x=6..9, y=5..7`) over 4-tile walkable tavern street
        {"part": "mu_skybridge_cloud_2f", "x": 6, "y": 5},
        # Right 2F Lantern Guest Wing stepped +1 tile south (`x=10..13, y=3..9`)
        {"macro": "ridge_span", "x": 10, "y": 3, "w": 4, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(10, 6, 4, grounded=False, left_outer=True, right_outer=True),
        {"part": "mu_win_moon_lattice", "x": 11, "y": 6},
        *_wall_stamps(10, 8, 4, grounded=True, left_outer=True, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 11, "y": 8},
        {"part": "mu_win_wooden_shutter", "x": 12, "y": 8},
    ]

    # 3. mu-bgen-bell-scripture-pavilion (asymmetric_tower_l, L 13x10 = 130)
    c3: list[dict[str, Any]] = [
        # Left/Main 2F Sutra Repository Hall (`장경각 본관`, x=0..9, y=1..8)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 9, grounded=False, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 2, "y": 4},
        {"part": "mu_win_moon_lattice", "x": 6, "y": 4},
        *_band_stamps(0, 6, 9, right_outer=False),
        *_wall_stamps(0, 7, 9, grounded=True, right_outer=False),
        {"part": "mu_portal_orthodox_triple_gate", "x": 2, "y": 6},
        {"part": "mu_col_crimson_3h", "x": 1, "y": 6},
        # Right Forward-Protruding 4-Storey Pavilion Bell Pagoda (`사층 사모지붕 범종루`, x=9..12, y=0..9)
        *_wall_stamps(9, 8, 4, grounded=True, left_outer=False),
        {"part": "mu_win_wooden_shutter", "x": 10, "y": 8},
        {"part": "mu_win_wooden_shutter", "x": 11, "y": 8},
        *_band_stamps(9, 7, 4, left_outer=False),
        *_wall_stamps(9, 5, 4, grounded=False, left_outer=False),
        {"part": "mu_win_moon_lattice", "x": 10, "y": 5},
        *_band_stamps(9, 4, 4, left_outer=False),
        {"part": "mu_tower_pagoda_top", "x": 9, "y": 0},
    ]

    # 4. mu-bgen-sword-forge-arcade (arcade_hall, L 12x9 = 108)
    c4: list[dict[str, Any]] = [
        {"part": "mu_chimney_forge_2x2", "x": 1, "y": 0},
        {"part": "mu_chimney_forge_2x2", "x": 9, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 12, grounded=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 4},
        {"part": "mu_win_moon_lattice", "x": 9, "y": 4},
        *_wall_stamps(0, 6, 12, grounded=True),
        {"part": "mu_arcade_forge_bay", "x": 0, "y": 6},
        {"part": "mu_arcade_forge_bay", "x": 8, "y": 6},
        # Central Forward-Stepping 2F Sword Vault Pavilion (`x=4..7, y=2..8`)
        {"macro": "gable_wing", "x": 4, "y": 2, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 0, "front": "mu_gable_front_4w"},
        {"part": "mu_portal_biaoju_canopy", "x": 4, "y": 6},
    ]

    # 5. mu-bgen-biaoju-carriage-compound (canopy_annex, L 13x9 = 117)
    c5: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 9, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 9, grounded=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 3},
        {"part": "mu_win_moon_lattice", "x": 6, "y": 3},
        *_band_stamps(0, 5, 9, right_outer=False),
        *_wall_stamps(0, 6, 9, grounded=True, right_outer=False),
        {"part": "mu_win_wooden_shutter", "x": 1, "y": 6},
        {"part": "mu_col_crimson_3h", "x": 2, "y": 5},
        {"part": "mu_col_crimson_3h", "x": 7, "y": 5},
        # South-Projecting Carriage Canopy Gate (`x=3..6, y=6..8`)
        {"part": "mu_portal_biaoju_canopy", "x": 3, "y": 6},
        # Tucked Right 4w Wagon & Smithy Annex (`x=9..12, y=2..7`)
        {"part": "mu_chimney_forge_2x2", "x": 10, "y": 2},
        {"part": "mu_roof_hip_mA", "x": 9, "y": 3},
        {"part": "mu_roof_hip_mB", "x": 10, "y": 3},
        {"part": "mu_roof_hip_r", "x": 11, "y": 3},
        *_wall_stamps(9, 6, 4, grounded=True, left_outer=False),
        {"part": "mu_arcade_forge_bay", "x": 9, "y": 6},
    ]

    # 6. mu-bgen-bamboo-tea-cloister (cloister_quad, L 12x10 = 120)
    c6: list[dict[str, Any]] = [
        # North Tea Pavilion Main Hall (`x=0..11, y=0..4`)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 12, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 12, grounded=True),
        {"part": "mu_arcade_inn_bay", "x": 4, "y": 3},
        # West (`x=0..3`) & East (`x=8..11`) Cloister Wings (`y=1..9`)
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 1, "front": "mu_gable_front_4w"},
        *_wall_stamps(0, 6, 4, grounded=False, left_outer=True, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 6},
        *_wall_stamps(0, 8, 4, grounded=True, left_outer=True, right_outer=False),
        {"part": "mu_win_wooden_shutter", "x": 1, "y": 8},
        {"part": "mu_win_wooden_shutter", "x": 2, "y": 8},
        {"part": "mu_col_crimson_3h", "x": 3, "y": 6},
        {"macro": "gable_wing", "x": 8, "y": 1, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 1, "front": "mu_gable_front_4w"},
        *_wall_stamps(8, 6, 4, grounded=False, left_outer=False, right_outer=True),
        {"part": "mu_win_moon_lattice", "x": 9, "y": 6},
        *_wall_stamps(8, 8, 4, grounded=True, left_outer=False, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 9, "y": 8},
        {"part": "mu_win_wooden_shutter", "x": 10, "y": 8},
        {"part": "mu_col_crimson_3h", "x": 8, "y": 6},
        # South Cloister Veranda Screen (`x=4..7, y=8..9`) enclosing open 4x3 bamboo courtyard (`x=4..7, y=5..7`)
        {"part": "mu_piloti_cloister_walk", "x": 4, "y": 8},
    ]

    # 7. mu-bgen-demon-cult-terrace-altar (terrace_acropolis, XL 16x11 = 176)
    c7: list[dict[str, Any]] = [
        # Upper 2-Tier Heavenly Demon Sanctum (`x=2..13, y=0..6` — double-tiered chimi sanctum roof!)
        {"macro": "ridge_span", "x": 2, "y": 1, "w": 12, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        {"macro": "ridge_span", "x": 5, "y": 0, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(2, 4, 12, grounded=False),
        *_wall_stamps(2, 5, 12, grounded=True),
        {"part": "mu_win_moon_lattice", "x": 3, "y": 4},
        {"part": "mu_win_moon_lattice", "x": 11, "y": 4},
        {"part": "mu_portal_orthodox_triple_gate", "x": 5, "y": 4},
        {"part": "mu_col_crimson_3h", "x": 4, "y": 4},
        {"part": "mu_col_crimson_3h", "x": 11, "y": 4},
        # Tier-1 Black-Basalt Brazier Bastions + Upper Altar Grand Stair (`x=1..14, y=7..8`)
        {"part": "mu_terrace_brazier_wall", "x": 1, "y": 7},
        {"part": "mu_terrace_brazier_wall", "x": 3, "y": 7},
        {"part": "mu_terrace_brazier_wall", "x": 11, "y": 7},
        {"part": "mu_terrace_brazier_wall", "x": 13, "y": 7},
        {"part": "mu_terrace_grand_stair", "x": 5, "y": 7},
        # Tier-2 Lower Black-Basalt Retaining Wall + Wide Ceremonial Altar Stair (`x=0..15, y=9..10`)
        {"part": "mu_terrace_brazier_wall", "x": 0, "y": 9},
        {"part": "mu_terrace_brazier_wall", "x": 2, "y": 9},
        {"part": "mu_terrace_brazier_wall", "x": 4, "y": 9},
        {"part": "mu_terrace_brazier_wall", "x": 10, "y": 9},
        {"part": "mu_terrace_brazier_wall", "x": 12, "y": 9},
        {"part": "mu_terrace_brazier_wall", "x": 14, "y": 9},
        {"part": "mu_terrace_grand_stair", "x": 5, "y": 9},
    ]

    # 8. mu-bgen-martial-arena-portico (cruciform_portico, L 12x9 = 108)
    c8: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 12, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 12, grounded=False),
        {"part": "mu_wall_plaster_mA", "x": 4, "y": 4},
        {"part": "mu_wall_plaster_mB", "x": 7, "y": 4},
        {"part": "mu_win_moon_lattice", "x": 1, "y": 3},
        {"part": "mu_win_moon_lattice", "x": 9, "y": 3},
        # Flanking 1F Open Viewing Galleries (`좌우 관람 회랑`, x=0..3 & x=8..11, y=5..6)
        {"part": "mu_piloti_cloister_walk", "x": 0, "y": 5},
        {"part": "mu_piloti_cloister_walk", "x": 8, "y": 5},
        # Central Forward-Projecting Palatial Portico (`중앙 돌출 팔작 대현관`, x=4..7, y=1..8)
        {"macro": "gable_wing", "x": 4, "y": 1, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 1, "front": "mu_gable_front_4w"},
        *_wall_stamps(4, 6, 4, grounded=True),
        {"part": "mu_portal_biaoju_canopy", "x": 4, "y": 6},
    ]

    # 9. mu-bgen-elixir-apothecary-hall (canopy_annex, M 9x7 = 63)
    c9: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 6, grounded=False, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 3},
        {"part": "mu_win_wooden_shutter", "x": 4, "y": 3},
        *_wall_stamps(0, 4, 6, grounded=True, right_outer=False),
        {"part": "mu_arcade_apothecary_4w", "x": 0, "y": 4},
        # Projecting South Apothecary Canopy Entrance (`x=2..5, y=4..6`)
        {"part": "mu_portal_biaoju_canopy", "x": 2, "y": 4},
        # Stepped Right Alchemical Pill-Furnace Annex (`x=6..8, y=1..5`)
        {"part": "mu_roof_hip_mB", "x": 6, "y": 1},
        {"part": "mu_roof_hip_r", "x": 7, "y": 1},
        *_wall_stamps(6, 4, 3, grounded=True, left_outer=False, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 7, "y": 4},
    ]

    # 10. mu-bgen-silk-brocade-shop (arcade_hall, M 8x7 = 56)
    c10: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 6, grounded=False, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 3},
        {"part": "mu_win_wooden_shutter", "x": 4, "y": 3},
        *_wall_stamps(0, 4, 6, grounded=True, right_outer=False),
        {"part": "mu_arcade_silk_3w", "x": 0, "y": 4},
        # Stepped Right Silk-Loom Wing (`x=6..7, y=2..6`) + Forward Shopfront (`x=2..7, y=5..6`)
        {"part": "mu_roof_hip_r", "x": 6, "y": 2},
        *_band_stamps(2, 4, 4, left_outer=True, right_outer=False),
        *_wall_stamps(2, 5, 6, grounded=True, left_outer=True, right_outer=True),
        {"part": "mu_arcade_silk_3w", "x": 5, "y": 5},
        {"part": "mu_portal_shop_3x2", "x": 2, "y": 5},
    ]

    # 11. mu-bgen-jianghu-money-house (asymmetric_tower_l, M 9x7 = 63)
    c11: list[dict[str, Any]] = [
        # Left 2F Abacus Counting Hall (`x=0..5, y=1..5`) + Forward Iron Vault Gate (`x=2..5, y=5..6`)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 6, grounded=True, right_outer=False),
        {"part": "mu_win_wooden_shutter", "x": 1, "y": 4},
        *_wall_stamps(2, 5, 4, grounded=True, left_outer=True, right_outer=False),
        {"part": "mu_portal_vault_3x2", "x": 2, "y": 5},
        # Right 3-Storey Bullion Watch-Pagoda (`x=5..8, y=0..6`)
        *_wall_stamps(5, 5, 4, grounded=True, left_outer=False, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 6, "y": 5},
        {"part": "mu_win_wooden_shutter", "x": 7, "y": 5},
        *_band_stamps(5, 4, 4, left_outer=False, right_outer=True),
        {"part": "mu_tower_pagoda_top", "x": 5, "y": 0},
    ]

    # 12. mu-bgen-scholar-courtyard-home (courtyard_u, L 10x8 = 80)
    c12: list[dict[str, Any]] = [
        {"part": "mu_crown_gourd_2w", "x": 4, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 10, grounded=True),
        {"part": "mu_arcade_scholar_2w", "x": 4, "y": 4},
        # West & East Siheyuan Courtyard Wings (`x=0..3` & `x=6..9`, `y=2..7`, enclosing `2x2` open courtyard `x=4..5, y=6..7`)
        {"macro": "gable_wing", "x": 0, "y": 2, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 0, "front": "mu_gable_front_4w"},
        *_wall_stamps(0, 6, 4, grounded=True, left_outer=True, right_outer=True),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 6},
        {"macro": "gable_wing", "x": 6, "y": 2, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 0, "front": "mu_gable_front_4w"},
        *_wall_stamps(6, 6, 4, grounded=True, left_outer=True, right_outer=True),
        {"part": "mu_win_moon_lattice", "x": 7, "y": 6},
    ]

    # 13. mu-bgen-river-wine-tavern (canopy_annex, M 9x7 = 63)
    c13: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 3, 6, grounded=False, right_outer=False),
        {"part": "mu_win_moon_lattice", "x": 1, "y": 3},
        {"part": "mu_win_moon_lattice", "x": 3, "y": 3},
        *_band_stamps(0, 4, 6, right_outer=False),
        *_wall_stamps(0, 5, 6, grounded=True, right_outer=False),
        {"part": "mu_arcade_inn_bay", "x": 0, "y": 5},
        {"part": "mu_portal_shop_3x2", "x": 3, "y": 5},
        # Stepped Right Wine-Jar Kitchen Annex (`x=6..8, y=1..5`)
        {"part": "mu_roof_hip_mA", "x": 6, "y": 1},
        {"part": "mu_roof_hip_r", "x": 7, "y": 1},
        *_wall_stamps(6, 4, 3, grounded=True, left_outer=False, right_outer=True),
        {"part": "mu_win_wooden_shutter", "x": 7, "y": 4},
    ]

    # 14. mu-bgen-weapon-armory-shop (cruciform_portico, M 8x7 = 56)
    c14: list[dict[str, Any]] = [
        {"part": "mu_crown_gourd_2w", "x": 3, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "mu_roof_hip_l", "mids": r_mids, "right": "mu_roof_hip_r"},
        *_wall_stamps(0, 4, 8, grounded=True),
        {"part": "mu_arcade_forge_bay", "x": 0, "y": 4},
        {"part": "mu_win_wooden_shutter", "x": 6, "y": 4},
        # Central Forward-Projecting 4w Cross-Gable Armory Portico (`x=2..5, y=1..6`)
        {"macro": "gable_wing", "x": 2, "y": 1, "valley": "mu_gable_valley_4w", "slope": "mu_gable_slope_4w", "slopeRows": 0, "front": "mu_gable_front_4w"},
        {"part": "mu_portal_biaoju_canopy", "x": 2, "y": 4},
    ]

    return [
        {
            "id": "mu-bgen-orthodox-sect-palace",
            "name": "정파 총본산 삼문·청기와 중층 대웅전 단지",
            "topology": "courtyard_u",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "태화정종 대웅전", "en": "ORTHODOX SECT", "ja": "正派総本山", "zh": "正派总坛"},
            "tags": ["murim", "sect", "palace", "courtyard", "orthodox"],
            "description": "주칠 삼문과 황금 치미가 솟은 청기와 중층 대웅전 본전, 청동 화로가 놓인 돌월대 대계단과 좌우 익각이 ㄷ자 중정을 이루는 정파 총본산.",
            "stamps": c1,
        },
        {
            "id": "mu-bgen-cloud-bridge-inn",
            "name": "강호 운교(구름다리)·홍등 쌍둥이 대객잔",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 2, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 7, "w": 1, "h": 1},
            "labels": {"ko": "취운루 대객잔", "en": "CLOUD INN", "ja": "酔雲楼客桟", "zh": "醉云楼客栈"},
            "passableCells": [[7, 7], [8, 7], [6, 8], [7, 8], [8, 8], [9, 8], [6, 9], [7, 9], [8, 9], [9, 9]],
            "tags": ["murim", "inn", "tavern", "skybridge", "lantern"],
            "description": "1층 개방 시루·술독 주막과 관통 저잣거리 골목 위로 2층 주칠 구름다리 운교와 홍등 회랑이 쌍둥이 누각을 잇는 강호 대객잔.",
            "stamps": c2,
        },
        {
            "id": "mu-bgen-bell-scripture-pavilion",
            "name": "사층 황금범종루·장경각 비대칭 전각",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 4, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "장경각·범종루", "en": "SUTRA PAVILION", "ja": "蔵経閣・鐘楼", "zh": "藏经阁钟楼"},
            "tags": ["murim", "temple", "pagoda", "bell-tower", "scripture"],
            "description": "경전을 봉안한 2층 장경각 본관 우측 앞으로 황금 범종이 매달린 4층 3/4 사모지붕 종루가 비대칭 돌출된 무림 사찰 전각.",
            "stamps": c3,
        },
        {
            "id": "mu-bgen-sword-forge-arcade",
            "name": "명검 대장간 화로·무기보 개방 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "신검산장 대장간", "en": "SWORD FORGE", "ja": "名剣鍛冶場", "zh": "神剑铁匠铺"},
            "tags": ["murim", "forge", "smithy", "weapons", "arcade"],
            "description": "쌍둥이 청석 연통 아래 1층 개방 화로·모루·명검 진열 아케이드와 남향 돌출 2층 검보각이 결합된 강호 무기보 대장간.",
            "stamps": c4,
        },
        {
            "id": "mu-bgen-biaoju-carriage-compound",
            "name": "천하표국 마차 하역 돌출캐노피 대문채",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 4, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "천하표국 총국", "en": "BIAOJU ESCORT", "ja": "天下鏢局", "zh": "天下镖局"},
            "tags": ["murim", "biaoju", "escort", "canopy", "carriage"],
            "description": "주칠 통기둥이 받치는 2층 표국 본채 앞으로 마차 하역용 청기와 캐노피 대문이 돌출하고 우측에 호송 마차 정비고가 붙은 표국 본산.",
            "stamps": c5,
        },
        {
            "id": "mu-bgen-bamboo-tea-cloister",
            "name": "강남 죽림 다원 ㅁ자 열주 회랑 사합원",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "labels": {"ko": "죽림다원 사합원", "en": "BAMBOO TEAHOUSE", "ja": "竹林茶苑", "zh": "竹林茶苑"},
            "passableCells": [[gx, gy] for gy in range(5, 8) for gx in range(4, 8)],
            "tags": ["murim", "teahouse", "cloister", "bamboo", "courtyard"],
            "description": "북측 정자 다실과 동·서 객실 익랑, 남측 낙양각 주칠 회랑이 열린 사합원 중정을 ㅁ자로 감싸는 강남 죽림 다원.",
            "stamps": c6,
        },
        {
            "id": "mu-bgen-demon-cult-terrace-altar",
            "name": "마교 흑현무암 2단 화로보루·천마단 제단",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "천마신교 천마단", "en": "DEMON ALTAR", "ja": "天魔壇", "zh": "天魔祭坛"},
            "tags": ["murim", "demon-cult", "altar", "terrace", "basalt"],
            "description": "타오르는 청동 화로 보루가 늘어선 2단 흑현무암 축대 옹벽과 광폭 운룡 답도 대계단 위에 주칠 삼문과 사모 첨탑 성전이 솟은 마교 천마단.",
            "stamps": c7,
        },
        {
            "id": "mu-bgen-martial-arena-portico",
            "name": "무림맹 비무대회 돌출 팔작 대현관 정전",
            "topology": "cruciform_portico",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "무림맹 비무전", "en": "MARTIAL ARENA", "ja": "武林盟演武殿", "zh": "武林盟比武殿"},
            "tags": ["murim", "alliance", "arena", "portico", "martial"],
            "description": "좌우 1층 개방 관람 열주 회랑 사이로 중앙 4칸 팔작 박공 대현관과 주칠 캐노피가 2칸 남향 돌출된 무림맹 비무대회 정전.",
            "stamps": c8,
        },
        {
            "id": "mu-bgen-elixir-apothecary-hall",
            "name": "약왕곡 백미장·청동단로 단약방·의관",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "약왕곡 단약방", "en": "ELIXIR HALL", "ja": "薬王谷丹薬房", "zh": "药王谷丹药房"},
            "tags": ["murim", "apothecary", "clinic", "elixir", "herb", "shop"],
            "description": "백미장 한약재 서랍장과 타오르는 청동 단약로 아케이드 옆으로 청기와 돌출 캐노피 출입문과 제환 별채가 결합된 강호 단약방·의관.",
            "stamps": c9,
        },
        {
            "id": "mu-bgen-silk-brocade-shop",
            "name": "강남 금수 비단·포목점 개방 아케이드",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "강남 비단포목점", "en": "SILK BROCADE", "ja": "江南錦織呉服", "zh": "江南锦缎绸庄"},
            "tags": ["murim", "silk", "brocade", "merchant", "shop", "arcade"],
            "description": "비취·연분홍·쪽빛·황금 비단 두루마리가 걸린 2단 진열 아케이드와 남향 돌출 저잣거리 현판 출입문을 갖춘 강남 비단·포목점.",
            "stamps": c10,
        },
        {
            "id": "mu-bgen-jianghu-money-house",
            "name": "강호 전장·표국 철갑 금고 망루각",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "천하전장 금고", "en": "MONEY HOUSE", "ja": "江湖銭荘金庫", "zh": "江湖钱庄银号"},
            "tags": ["murim", "bank", "vault", "money-house", "tower", "town"],
            "description": "동전 문양 현판과 석수 좌대가 지키는 철갑 금고문 옆으로 3층 사모지붕 경비 누각이 비대칭으로 솟은 강호 전장·은호.",
            "stamps": c11,
        },
        {
            "id": "mu-bgen-scholar-courtyard-home",
            "name": "강남 백벽 원형월문 사합원 서생 민가",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "강남 백벽사합원", "en": "SCHOLAR HOME", "ja": "江南白壁四合院", "zh": "江南白壁四合院"},
            "passableCells": [[4, 6], [5, 6], [4, 7], [5, 7]],
            "tags": ["murim", "house", "scholar", "courtyard", "siheyuan", "residential"],
            "description": "황금 호리병 소누각이 얹힌 북측 서재 본채의 원형 월문과 동·서 박공 사랑채 익랑이 아담한 백벽 중정을 ㄷ자로 감싸는 강남 민가.",
            "stamps": c12,
        },
        {
            "id": "mu-bgen-river-wine-tavern",
            "name": "취선루 강변 주루·청자술독 다락 주막",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "취선루 강변주루", "en": "WINE TAVERN", "ja": "酔仙楼川辺酒楼", "zh": "醉仙楼江畔酒楼"},
            "tags": ["murim", "tavern", "wine", "inn", "river", "town"],
            "description": "주칠 난간 눈썹처마 아래 김 나는 만두 시루와 붉은 봉인 청자 술독이 놓인 개방 주막과 우측 주방 양조 별채가 이어진 강변 주루.",
            "stamps": c13,
        },
        {
            "id": "mu-bgen-weapon-armory-shop",
            "name": "신병각 병기점·도검 진열 십자박공 무기고",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "신병각 병기점", "en": "WEAPON ARMORY", "ja": "神兵閣武器店", "zh": "神兵阁兵器铺"},
            "tags": ["murim", "weapon", "armory", "shop", "portico", "blades"],
            "description": "1층 화로·명검 진열대 위로 황금 호리병 옥탑과 중앙 4칸 팔작 박공·청기와 캐노피 정문이 십자형으로 돌출된 강호 병기점.",
            "stamps": c14,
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

    print(f"=== Authoring {len(authored)} Murim `mu_*` Modular Parts ===")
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
    print(f"\n=== Assembling & Verifying {len(comp_specs)} Murim L/XL Compounds ===")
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
        "kitId": "murim-wuxia-bgen-v1",
        "title": "무림·강호(murim_wuxia) 조립형 중·대형(M·L·XL) 14종 시공 건축 키트 v1",
        "summary": f"무림 잠금 팔레트(pv=0·av=0·#000000=0) {len(parts_meta)}종 소형 조립 부품 + 8대 표준 토폴로지 전수 구현 M·L·XL 14동",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/murim-wuxia.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["murim", "wuxia", "eastern", "modular", "3/4", "building-gen"],
        "parts": parts_meta,
        "compounds": comp_specs,
    }
    KIT_JSON_PATH.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {KIT_JSON_PATH.relative_to(REPO_ROOT)} ({len(parts_meta)} parts, {len(comp_specs)} compounds)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
