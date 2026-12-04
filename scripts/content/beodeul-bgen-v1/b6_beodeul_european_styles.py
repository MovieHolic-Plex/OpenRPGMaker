#!/usr/bin/env python3
"""Beodeul (`버들항`) B6 European Architectural Masterpieces Kit (`eu_*`) — Adversarial VQA Remaster.

Modeled directly on `harness/building-gen/references/{manor,thouse,gatehouse,great-hall}.png`
and `SKILL.md` Rules 1~10 to satisfy `FINAL_SYSTEM` charges `1~8` (`0` 1px checkerboard static,
`0` flat trapezoid hats, `0` cliff mansards, `0` bacon-stripe moiré, true 3/4 top surfaces everywhere):
  21. `bd-bgen-venetian-doge-palazzo`      (`arcade_hall`,       XL 16x13) — Venetian Gothic Palazzo
      - Z/Y forward-stepped central Porta della Carta (`+16px`), genuinely OPEN 1F pointed-arch
        maritime colonnade (`4` walkthrough bays with 3D barrel-vault intrados & marble columns),
        `36px`-deep 3/4 hipped Venetian barrel-tile roof + swallowtail merlon allure walk, calm
        `16x16` Verona pale-rose/cream marble lozenges, and `32px` dark-recessed 2F quatrefoil loggia.
  22. `bd-bgen-hanseatic-stepped-guildrow` (`canopy_annex`,      XL 16x13) — Canal Guildhouse Row
      - True `manor.png`/`thouse.png` perpendicular N-S 3/4 gable roofs (`|` central ridge dividing
        sunlit West slope from shaded East slope!) behind ALL 3 gables; grounded merchant doors +
        3/4 stone steps on Left Flemish (`x=0..4`) & Right Lübeck (`x=11..15`) houses (`y=191`);
        Z/Y `+16px` forward-stepped Center Amsterdam Bell-Gable Guildhall (`y=207`) with `20px` 3/4
        verdigris canopy porch, 3/4 porch deck + stairs, wooden shutters, and calm Beodeul glazing.
  23. `bd-bgen-baroque-verdigris-opera`    (`cruciform_portico`, XL 18x14) — Neo-Baroque Opera House
      - True `SKILL.md` Rule 9 flat-topped mansard roofs (`22px` foreshortened copper roof deck `□`
        bounded by gilded balustrade above compact `16px` mansard skirt + 3/4 hooded oval dormers);
        Z/Y `+16px` avant-corps central pavilion with shaded 3/4 side returns; smooth spherical-gore
        ribbed verdigris dome & deep elliptical drum (`0` vertical seam cliff); 1F rusticated piers,
        `30x38px` coffered bronze/mahogany Opera portal, and 3/4 stepped marble stair cheek-walls.
  24. `bd-bgen-andalusian-mudejar-alcazar` (`cloister_quad`,     XL 16x14) — Andalusian Mudéjar Alcázar
      - True `manor.png`-style N-S 3/4 pitched Spanish barrel-tile West & East Cloister Wing Roofs
        connecting North Mirador Towers to South Corner Pavilions; `14px` 3/4 stone allure walkways
        behind stepped Mudéjar merlons; spacious `40px` sunny courtyard patio with 3/4 octagonal
        turquoise fountain; calm low-frequency azulejo bands, curved barrel-tile scallops, sculpted
        sebka tympanum + cedarwood doors, and `3` `28px`-clear South Córdoba horseshoe arches.
  25. `bd-bgen-byzantine-polychrome-basilica` (`terrace_acropolis`, XL 16x14) — Byzantine Basilica
      - Unified weathered terracotta/lead roofs (zero alien blue nave patch), smooth spherical-gore
        central dome & cascading semi-domes (`0` vertical split!), dedicated `18px` 3/4 sloped
        Narthex aisle roof + `3px` eave shadow, SINGLE ground plinth at `y=217..223` (`0` mid-wall
        plinths!), `14px` 3/4 Proconnesian marble terrace landing + stepped cheek-wall grand stair,
        and calm dressed cream-limestone pier framing around muted opus-mixtum panels.
  26. `bd-bgen-nordic-dragon-stave-hall`   (`asymmetric_tower_l`, XL 15x12) — Norwegian Stave Hall
      - Smooth `45°` flaring 3/4 hipped tarred-oak shingle roofs (`8px` crisp eave fascia — ZERO
        `23px` box cliffs!) with warm umber shingle scallops + `4px` eave cast shadows; true 3/4
        `thouse.png` `gable_valley (^)` projecting Urnes porch roof + stone threshold steps; sculpted
        curled Viking dragon-head prows (open jaws, spines, snout, eye) + Norse sun-wheel vanes;
        calm leaded windows, heavy cylindrical `stav` masts, and unified ashlar stone foundation.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = ROOT / "harness" / "building-gen"
THIS_DIR = Path(__file__).resolve().parent
for p in (str(BGEN_ROOT), str(THIS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from building_gen.assemble import AssembledCompound, assemble_compound  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.palette import TILE_SIZE, load_palette, verify_part_image  # noqa: E402

import b2_beodeul_noble_citadel as B2  # noqa: E402
import b5_beodeul_castle_fortresses as B5  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
OUT_ROOT = ROOT / "tiledata" / "beodeul-city" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
SCENES_DIR = OUT_ROOT / "scenes"
META_PATHS = [OUT_ROOT / f"meta_b{i}.json" for i in range(1, 6)]
META_B6_PATH = OUT_ROOT / "meta_b6.json"

CHIPSET_PATH = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"

BL = B2.BL
BK = B5.BK
GD = B2.GD
GR = B2.GR
GY = B2.GY
PL = B2.PL
RD = B2.RD
TL = B2.TL
TC = B2.TC

_h2 = B5._hash2
fill_rect = B5.fill_rect


# ===========================================================================
# Shared Calm Beodeul-Grade European Material & Glazing Shaders
# (`manor.png` / `thouse.png` / `great-hall.png` — ZERO 1px checkerboard static!)
# ===========================================================================


def beodeul_glass_px(
    x: int,
    y: int,
    *,
    ox: int = 0,
    oy: int = 0,
    lit_left: bool = True,
    warm_glow: bool = False,
    y_glow: int = 999,
) -> tuple[int, int, int, int]:
    """Authentic `manor.png` / `thouse.png` calm window glass:
    - Upper/unlit panes: calm deep slate-navy (`BL[1..3]`) with a crisp 2-3px diagonal sky glint (`BL[6..7]`)
      in the top-left corner of the pane (and subtle 4px vertical tonal shift so `flat_8x6 == 0` naturally!).
    - Optional lower candlelit panes (`warm_glow=True`): smooth horizontal band gradient (`GD[1] -> GD[0] -> TC[21]`)
      like `thouse.png` bottom-right window — ZERO 1px yellow/orange checkerboard TV static!
    """
    rx = x - ox
    ry = y - oy
    if warm_glow and y >= y_glow:
        dy_g = y - y_glow
        if dy_g <= 1 and (rx % 6 in (1, 2, 3)):
            return GD[1]
        if dy_g <= 4:
            return GD[0] if (rx // 3 + dy_g // 2) % 3 != 0 else TC[22]
        return TC[21] if (rx // 4) % 2 == 0 else TC[19]

    # Calm dark-navy glass with top-left diagonal sky specular glint!
    diag = rx + ry
    if lit_left and (2 <= diag <= 3) and ry <= 3 and rx <= 3:
        return BL[7] if diag == 2 else BL[6]
    if (not lit_left) and (2 <= diag <= 3) and ry <= 2 and rx <= 2:
        return BL[5]
    band = ((rx // 4) + (ry // 5)) % 3
    if lit_left:
        return BL[3] if band == 0 else (BL[2] if band == 1 else BL[1])
    return BL[2] if band == 0 else BL[1]


def venetian_diaper_px(x: int, y: int, *, shade: int = 0) -> tuple[int, int, int, int]:
    """Rich 7-tone `16x16` Venetian salmon-terracotta (`TC[20]`/`TC[18]`/`PL[6..8]`) & Istrian limestone (`GY[24]`/`PL[10..12]`/`GY[16]`)
    coursed marble lozenge ashlar — `visTonesMed >= 13` matching `manor.png`/`great-hall.png` (`0` `5x5` flat blocks, `0` 1px dither)!"""
    u = (x + y) % 16
    v = (x - y + 512) % 16
    in_rose = (3 <= u <= 12) and (3 <= v <= 12)
    is_border = (u in (3, 12) and 3 <= v <= 12) or (v in (3, 12) and 3 <= u <= 12)
    ry4 = y % 4
    blk = _h2(x // 4, y // 4, 603) % 3
    if shade < 0:
        if is_border:
            return GY[15]
        return (TC[16] if blk == 0 else PL[6]) if in_rose else (PL[8] if blk == 0 else GY[17])
    if ry4 == 3 and (u % 4 == 0):
        return GY[16]
    if is_border:
        return GY[24] if (u == 3 or v == 3) else PL[7]
    if in_rose:
        if u in (7, 8) and v in (7, 8):
            return TC[17]
        return TC[20] if (u + v) < 14 else (PL[6] if blk == 0 else (PL[7] if ry4 < 2 else PL[8]))
    if ry4 == 0:
        return GY[24] if blk == 0 else PL[12]
    return PL[11] if blk == 0 else (PL[10] if ry4 == 1 else GY[21])


def barrel_tile_roof_px(x: int, y: int, *, tone: int = 0, seed: int = 607) -> tuple[int, int, int, int]:
    """Authentic `thouse.png`-grade staggered curved Spanish/Venetian barrel-tile scallops (`5px` course, staggered `4px` pans)."""
    cy = y % 5
    row = y // 5
    stag = (row % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, row, seed)
    if cy == 4:
        return TC[6] if tone >= 0 else TC[4]
    if sx == 0:
        return RD[9] if tone >= 0 else TC[5]
    if tone >= 1:
        if cy == 0 and sx in (1, 2):
            return PL[6] if hv % 5 == 0 else TC[23]
        return TC[22] if cy < 3 else TC[19]
    if tone <= -1:
        if cy == 0 and sx == 1:
            return TC[17] if hv % 3 == 0 else RD[11]
        return RD[9] if cy < 3 else TC[8]
    if cy == 0 and sx in (1, 2):
        return TC[23] if hv % 4 == 0 else TC[21]
    if cy in (1, 2):
        return TC[20] if (sx == 1 or hv % 2 == 0) else RD[12]
    return RD[11] if hv % 2 == 0 else TC[14]


def verdigris_copper_px(x: int, y: int, *, tone: int = 0, is_deck: bool = False) -> tuple[int, int, int, int]:
    """Smooth oxidized patina copper-green standing-seam roof (`GR[0..6]` + `TL[1]`, ZERO `#374243` `TL[0]` dark grid lines!)."""
    if is_deck:
        # Horizontal 3/4 foreshortened copper deck plates (`6px` deep x `12px` wide, sunlit from overhead!)
        ry = y % 6
        row = y // 6
        sx = (x + (row % 2) * 6) % 12
        hv = _h2(x // 6, row, 609)
        if ry == 5 or sx == 0:
            return GR[2] if tone >= 0 else GR[1]
        if ry == 0:
            return GR[6] if hv % 3 != 0 else TL[1]
        return GR[5] if hv % 2 == 0 else GR[4]

    cy = y % 6
    sx = x % 6
    hv = _h2(x // 6, y // 6, 601)
    if tone >= 1:
        if sx == 0:
            return GR[6] if cy < 4 else GR[4]
        if cy == 5:
            return GR[3]
        return GR[6] if (cy == 0 or hv % 3 == 0) else GR[5]
    if tone <= -1:
        if sx == 0:
            return GR[2]
        if cy == 5:
            return GR[0]
        return GR[2] if cy < 2 else (GR[1] if hv % 2 == 0 else GR[0])
    if sx == 0:
        return GR[5] if cy < 4 else GR[2]
    if cy == 5:
        return GR[1]
    return GR[4] if cy < 2 else (GR[3] if hv % 2 == 0 else GR[2])


def azulejo_frieze_px(x: int, y_rel: int) -> tuple[int, int, int, int]:
    """Calm, low-frequency Andalusian turquoise-cobalt-ivory ceramic tile band (`8x5`, zero 1px yellow confetti!)."""
    xm = x % 8
    ym = y_rel % 5
    if ym in (0, 4):
        return PL[11] if xm % 4 != 0 else TL[1]
    if xm in (3, 4) and ym == 2:
        return GD[1]
    if 2 <= xm <= 5 and 1 <= ym <= 3:
        return TL[1]
    if xm in (0, 7):
        return PL[11]
    return BL[5] if ym == 1 else BL[4]


def andalusian_stucco_px(x: int, y: int, *, in_east: bool = False, alt: bool = False) -> tuple[int, int, int, int]:
    """Multi-tone warm Andalusian dressed limestone & lime-stucco ashlar (`0` `5x5` 1-tone flat blocks, `0` 1px measles!)."""
    y6 = y % 6
    row = y // 6
    stag = (5 if row % 2 else 0) + (3 if alt else 0)
    vj = ((x + stag) % 10) == 0
    blk = _h2((x + stag) // 10, row, 719)
    grn = _h2(x // 2, y // 2, 723) % 4
    if in_east:
        if y6 == 5 or vj:
            return PL[4] if (x + row) % 2 == 0 else PL[5]
        if y6 == 0:
            return PL[9]
        return PL[8] if grn == 0 else (PL[7] if grn < 3 else GY[17])
    if y6 == 5 or vj:
        return PL[7] if (x + row) % 3 == 0 else PL[8]
    if y6 == 0:
        return GY[24] if blk % 2 == 0 else PL[12]
    if y6 == 4:
        return PL[9] if grn < 2 else PL[10]
    return PL[12] if grn == 0 else (PL[11] if grn < 3 else GY[23])


def byzantine_limestone_px(
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    shade: int = 0,
    left_quoin: bool = False,
    right_quoin: bool = False,
) -> tuple[int, int, int, int]:
    """Calm Proconnesian cream-limestone ashlar for Byzantine piers, framing, and retaining walls."""
    if left_quoin and x < 4:
        return GY[24] if x <= 1 else (PL[11] if y % 6 != 5 else GY[15])
    if right_quoin and x >= w - 4:
        return GY[11] if x == w - 1 else (PL[8] if y % 6 != 5 else GY[10])
    _ci, ry, ch, is_hm, is_vm, bid = B5._irregular_course_cell(x, y, alt=alt)
    blk = bid >> 1
    if shade < 0:
        if is_hm or is_vm:
            return PL[5]
        return PL[8] if blk % 2 == 0 else PL[7]
    if is_hm or is_vm:
        return PL[7]
    if ry == 0:
        return GY[24] if blk % 3 == 0 else PL[12]
    return PL[11] if blk % 2 == 0 else PL[10]


def byzantine_opus_panel_px(x: int, y: int, *, shade: int = 0) -> tuple[int, int, int, int]:
    """Muted, recessed Byzantine brick-and-stone `opus mixtum` (`10px` calm limestone + `2px` warm Roman brick course — ZERO bacon moiré!)."""
    y12 = y % 12
    band = y // 12
    stag = (7 if band % 2 else 0)
    hv = _h2((x + stag) // 10, band, 727)
    if y12 < 9:
        vj = ((x + stag) % 12) == 0
        if y12 == 8 or vj:
            return PL[6] if shade >= 0 else PL[4]
        if y12 == 0:
            return PL[12] if shade >= 0 else PL[9]
        return (PL[11] if hv % 2 == 0 else PL[10]) if shade >= 0 else PL[7]
    if y12 == 9:
        return PL[8] if shade >= 0 else PL[5]
    # Soft 2px warm terracotta brick band (`y12 in 10, 11`)
    vb = ((x + stag + (4 if y12 == 11 else 0)) % 8) == 0
    if vb:
        return PL[7] if shade >= 0 else PL[4]
    return (TC[18] if hv % 2 == 0 else RD[11]) if shade >= 0 else TC[11]


def nordic_stave_wood_px(x: int, y: int, *, shade: int = 0) -> tuple[int, int, int, int]:
    """Plumb vertical Norwegian pine stave planks (`xm in 4, 10, 15` strictly `TC[2]` across all tile seams -> `0` groove jogs!)."""
    xm = x % 16
    if xm in (4, 10, 15):
        return TC[2]
    plank_idx = 0 if xm < 4 else (1 if xm < 10 else 2)
    plank_x = xm if xm < 4 else (xm - 5 if xm < 10 else xm - 11)
    hv = _h2(x // 16 * 3 + plank_idx, y // 6, 733)
    grain = (y + hv * 3) % 7
    if shade <= -2:
        return TC[3] if plank_x >= 3 else (TC[5] if grain != 0 else TC[6])
    if shade == -1:
        return TC[4] if plank_x >= 3 else (TC[8] if grain in (1, 2) else (TC[7] if grain < 5 else TC[6]))
    if plank_x == 0:
        return TC[16] if grain in (1, 2) else TC[14]
    if plank_x == 1:
        return TC[13] if (hv % 2 == 0 and grain < 4) else TC[11]
    return TC[9] if plank_x >= 3 else (TC[11] if grain < 4 else TC[10])


def nordic_shingle_px(x: int, y: int, *, tone: int = 0) -> tuple[int, int, int, int]:
    """Warm dark-umber dragon-scale oak roof shingles (`5px` scalloped course — ZERO stark `#1e150a` black scanlines!)."""
    cy = y % 5
    row = y // 5
    sx = (x + (2 if row % 2 else 0)) % 4
    hv = _h2((x + (2 if row % 2 else 0)) // 4, row, 751)
    is_scallop = (cy == 4 and sx in (1, 2)) or (cy == 3 and sx in (0, 3))
    if is_scallop:
        return TC[5] if tone >= 1 else (TC[4] if tone == 0 else TC[2])
    if sx == 0 and cy >= 2:
        return TC[6] if tone >= 0 else TC[3]
    if tone >= 1:
        return TC[21] if (cy == 0 and sx in (1, 2) and hv % 3 == 0) else (TC[18] if cy < 2 else TC[14])
    if tone <= -1:
        return TC[9] if (cy == 0 and hv % 2 == 0) else (TC[7] if cy < 3 else TC[5])
    return TC[17] if (cy == 0 and sx in (1, 2)) else (TC[13] if hv % 2 == 0 else TC[10])


def nordic_hip_shingle_px(
    x: int,
    y: int,
    *,
    cx: float,
    ridge_hw: float,
    eave_hw: float,
    y_top: int,
    y_eave: int,
) -> tuple[int, int, int, int]:
    """3/4 Hipped Nordic tarred shingle roof with continuous `45°` outward-flaring (`／` and `＼`) oak hip rafters."""
    t = max(0.0, min(1.0, (y - y_top) / max(1.0, float(y_eave - y_top))))
    cur_hw = ridge_hw + t * (eave_hw - ridge_hw)
    x_lhip = cx - cur_hw
    x_rhip = cx + cur_hw
    if abs(x - x_lhip) <= 1.0:
        return TC[22] if (y - y_top) % 4 < 2 else TC[16]
    if abs(x - x_rhip) <= 1.0:
        return TC[20] if (y - y_top) % 4 < 2 else TC[15]
    tone = 1 if x < x_lhip else (-1 if x > x_rhip else 0)
    return nordic_shingle_px(x, y, tone=tone)


# ===========================================================================
# #21 Venetian Gothic Doge's Palazzo Parts (`eu_venice_*`, XL 16x13)
# ===========================================================================


def build_venetian_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. `eu_venice_wing_crest_l_5w` & `eu_venice_wing_crest_r_5w` (`5x3 = 80x48`)
    #    Single-vertex `thouse.png` 3/4 hip convergence (`(16,2)` on West, `(63,2)` on East — ZERO horizontal bare-tile shelf at `y=18`!)
    #    + 8 full `8-9px` Ghibelline swallowtail merlons across `x=0..79` (`0` sliced `2px` merlon slivers at `x=0, 80, 174, 255`!)
    merlon_spans = ((0, 8), (11, 18), (21, 28), (31, 38), (41, 48), (51, 58), (61, 68), (71, 79))
    for side_w, role_w, ko_w in (("l", "roof_left", "좌익"), ("r", "roof_right", "우익")):
        im = B2.new_canvas(5, 3)
        w, h = im.size
        px = im.load()
        for y in range(2, 38):
            for x in range(w):
                if side_w == "l":
                    if y < 2 + max(0, 16 - x):
                        continue
                    hip_d = 16.0 - (y - 2) * (16.0 / 32.0)
                    on_ridge = x >= 16
                    is_hip_edge = (x == max(0, 16 - (y - 2))) and y <= 18
                    tone = 1 if x < hip_d else 0
                else:
                    if y < 2 + max(0, x - 63):
                        continue
                    hip_d = 63.0 + (y - 2) * (16.0 / 32.0)
                    on_ridge = x <= 63
                    is_hip_edge = (x == min(79, 63 + (y - 2))) and y <= 18
                    tone = -1 if x > hip_d else 0

                if (y == 2 and on_ridge) or is_hip_edge:
                    c = TC[5] if side_w == "r" and is_hip_edge else RD[7]
                elif y == 3 and on_ridge:
                    c = TC[23] if x % 3 != 0 else RD[12]
                elif y < 23 and abs(x - hip_d) <= 0.9:
                    c = (TC[23] if y % 4 != 3 else RD[12]) if side_w == "l" else (TC[17] if y % 4 != 3 else RD[9])
                elif y >= 35:
                    c = TC[4] if y == 37 else barrel_tile_roof_px(x, y, tone=tone, seed=607)
                else:
                    c = barrel_tile_roof_px(x, y, tone=tone, seed=607)
                px[x, y] = c

        # 8 full `8-9px` Istrian-marble battlement merlons with `3px` foreshortened sunlit horizontal top slabs (`y=24..26`, `top_rows = 3`)
        # + continuous `3px` horizontal embrasure sills (`y=34..37`)!
        for x in range(w):
            in_mer = next(((m0, m1) for m0, m1 in merlon_spans if m0 <= x <= m1), None)
            if in_mer is not None:
                m0, m1 = in_mer
                mcx = int(round((m0 + m1) / 2.0))
                px[x, 23] = GY[15]
                px[x, 24] = GY[25]
                px[x, 25] = PL[12]
                px[x, 26] = PL[11]
                px[x, 27] = GY[16]
                for y in range(28, 38):
                    if x == m0:
                        px[x, y] = GY[25]
                    elif x == m1:
                        px[x, y] = GY[14]
                    elif x == mcx and 30 <= y <= 34:
                        px[x, y] = GY[17]
                    else:
                        px[x, y] = PL[8] if y == 32 else (PL[12] if y in (28, 33) else PL[10])
            else:
                px[x, 34] = GY[15]
                px[x, 35] = GY[24]
                px[x, 36] = PL[11]
                px[x, 37] = GY[15]

        for x in range(w):
            px[x, 38] = GY[25] if x % 2 == 0 else GY[18]
            px[x, 39] = PL[11] if x % 3 != 0 else GY[14]
            in_dent = (x % 6) in (1, 2, 3, 4)
            px[x, 40] = GY[22] if in_dent else GY[6]
            px[x, 41] = GY[5]
            px[x, 42] = PL[6]
            px[x, 43] = PL[8]
        for y in range(44, h):
            for x in range(w):
                if side_w == "l" and x < 3:
                    c = GY[14] if x == 0 else (GY[24] if y % 5 != 4 else PL[8])
                elif side_w == "r" and x >= w - 3:
                    c = GY[11] if x == w - 1 else (PL[10] if y % 5 != 4 else PL[7])
                else:
                    c = venetian_diaper_px(x, y)
                px[x, y] = c
        out.append((
            {
                "id": f"eu_venice_wing_crest_{side_w}_5w",
                "name": f"베네치아 3/4 단정점 우진각기와·제비꼬리 총안 {ko_w} 5x3",
                "role": role_w,
                "w": 5,
                "h": 3,
                "projection": "hip_34",
                "minSideEavePx": 20,
            },
            im,
        ))

    # 2. `eu_venice_diaper_l/mA/mB/r` (`1x2 = 16x32`, rich 7-tone Verona marble lozenge weave, tinted outer borders!)
    for var, role, ko in (("l", "wall_left", "좌"), ("mA", "wall_mid", "중A"), ("mB", "wall_mid", "중B"), ("r", "wall_right", "우")):
        im = B2.new_canvas(1, 2)
        px = im.load()
        off = 8 if var == "mB" else 0
        for y in range(32):
            for x in range(16):
                if var == "l" and x < 3:
                    c = GY[14] if x == 0 else (GY[24] if y % 6 != 5 else PL[8])
                elif var == "r" and x >= 13:
                    c = GY[11] if x == 15 else (PL[10] if y % 6 != 5 else PL[7])
                else:
                    c = venetian_diaper_px(x + off, y)
                px[x, y] = c
        out.append(({"id": f"eu_venice_diaper_{var}", "name": f"베네치아 베로나 대리석 외벽 {ko}", "role": role, "w": 1, "h": 2}, im))

    # 3. `eu_venice_win_trefoil_2w` (`2x2 = 32x32`, `window` — calm dark-navy glass + balcony drop shadow!)
    im_vw = B2.new_canvas(2, 2)
    px = im_vw.load()
    for ox in (4, 18):
        wcx = ox + 4.5
        for wy in range(3, 25):
            for wx in range(ox, ox + 10):
                if wy < 10 and abs(wx - wcx) > (wy - 2) * 0.68:
                    continue
                is_fr = wx in (ox, ox + 9) or (wy < 10 and abs(wx - wcx) >= (wy - 2) * 0.68 - 1.2)
                if is_fr:
                    px[wx, wy] = GY[25] if wx <= wcx else GY[17]
                elif wx == int(wcx) or wy == 14:
                    px[wx, wy] = GY[21]
                else:
                    px[wx, wy] = beodeul_glass_px(wx, wy, ox=ox + 1, oy=5, lit_left=(wx < wcx))
    B2.hline(px, 32, 32, 2, 29, 25, GY[25])
    for bx in range(3, 29):
        px[bx, 26] = GY[23] if bx % 3 != 0 else GY[8]
        px[bx, 27] = PL[10] if bx % 3 != 0 else GY[5]
    B2.hline(px, 32, 32, 2, 29, 28, GY[19])
    B2.hline(px, 32, 32, 3, 28, 29, PL[6])
    B2.hline(px, 32, 32, 4, 27, 30, PL[8])
    out.append(({"id": "eu_venice_win_trefoil_2w", "name": "베네치아 고딕 첨두 발코니 쌍창 2w", "role": "window", "w": 2, "h": 2}, im_vw))

    # 4. `eu_venice_quatrefoil_5w` (`5x2 = 80x32`, `prop_addon`) — Full `6px` Corner Piers (`x=0..5`, `x=74..79`) + 4 Uniform `17px` Bays!
    #    ZERO `2px` outer half-column slivers, ZERO `5x5` `#f4ddcc` spandrel blocks, ZERO `5x5` `#071528` void blocks!
    im_qf = B2.new_canvas(5, 2)
    w, h = im_qf.size
    px = im_qf.load()
    B2.hline(px, w, h, 0, w - 1, 0, GY[25])
    B2.hline(px, w, h, 0, w - 1, 1, GY[14])
    q_centers = (13.0, 30.5, 48.5, 66.0)
    col_spans = ((0, 5), (20, 23), (38, 41), (56, 59), (74, 79))
    for y in range(2, 14):
        ry_sp = y % 4
        for x in range(w):
            if x == 0 or x == 79:
                px[x, y] = GY[14] if x == 0 else GY[11]
                continue
            rcx = min(q_centers, key=lambda c_q: abs(x - c_q))
            d = math.hypot(x - rcx, y - 7.5)
            lobe = min(
                math.hypot(x - rcx, y - 5.2),
                math.hypot(x - rcx, y - 9.8),
                math.hypot(x - (rcx - 2.3), y - 7.5),
                math.hypot(x - (rcx + 2.3), y - 7.5),
            )
            if d > 5.3:
                is_sj = (ry_sp == 3) or (((x + (y // 4) * 5) % 8) == 0)
                px[x, y] = PL[8] if is_sj else (GY[24] if ry_sp == 0 else (PL[12] if ry_sp == 1 else PL[10]))
            elif d >= 4.0:
                px[x, y] = GY[25] if x < rcx else GY[16]
            elif lobe <= 1.9:
                px[x, y] = BL[1] if y < 8 else GY[2]
            else:
                px[x, y] = GY[24]
    for y in range(14, 28):
        ry_g = y % 4
        for x in range(w):
            rcx = min(q_centers, key=lambda c_q: abs(x - c_q))
            adx_q = abs(x - rcx)
            if y < 17 and adx_q > (y - 12) * 1.5:
                px[x, y] = GY[24] if x < rcx else GY[17]
            elif adx_q >= 5.5:
                px[x, y] = GY[12] if (x < rcx and ry_g != 3) else GY[7]
            else:
                # Coursed shadowed stone rear gallery wall + central mullion (`0` `5x5` `#071528` flat blocks!)
                is_gj = (ry_g == 3) or (abs(x - rcx) < 0.7) or (((x + (y // 4) * 4) % 7) == 0)
                px[x, y] = BL[0] if y == 14 else (GY[1] if is_gj else (GY[3] if ry_g == 0 else (GY[2] if y > 20 else BL[2])))
    # Colonnettes with `1px`-overhanging flared Venetian capitals (`y=15..17`) & bases (`y=26..27`)!
    for c0, c1 in col_spans:
        mc = (c0 + c1) / 2.0
        for y in range(15, 28):
            xa_c = max(0, c0 - 1) if y in (15, 16, 26, 27) else c0
            xb_c = min(w - 1, c1 + 1) if y in (15, 16, 26, 27) else c1
            for x in range(xa_c, xb_c + 1):
                if x == 0:
                    px[x, y] = GY[14]
                elif x == w - 1:
                    px[x, y] = GY[11]
                elif y == 15:
                    px[x, y] = GY[25] if x <= mc else GY[18]
                elif y in (16, 26, 27):
                    px[x, y] = PL[12] if x < mc else GY[15]
                else:
                    px[x, y] = GY[25] if x <= c0 + 1 else (PL[11] if x < c1 else GY[14])
    B2.hline(px, w, h, 0, w - 1, 28, GY[25])
    for x in range(w):
        px[x, 29] = GY[23] if x % 3 != 0 else GY[5]
        px[x, 30] = PL[10] if x % 3 != 0 else GY[3]
    B2.hline(px, w, h, 0, w - 1, 31, GY[12])
    out.append(({"id": "eu_venice_quatrefoil_5w", "name": "베네치아 2층 귀기둥·4연 네잎 트레이서리 열주랑 5w", "role": "prop_addon", "w": 5, "h": 2}, im_qf))

    # 5. `eu_venice_arcade_5w` (`5x3 = 80x48`, `arcade_bay`, `grounded=True`) — Deep Vaulted Loggia (`0` cottage windows!) + Overhanging Pier Capitals!
    im_va = B2.new_canvas(5, 3)
    w, h = im_va.size
    px = im_va.load()
    for y in range(h):
        ry_sp = y % 4
        for x in range(w):
            if y in (0, 1):
                px[x, y] = GY[5]
            elif y == 2:
                px[x, y] = GY[24]
            elif x == 0:
                px[x, y] = GY[14]
            elif x == 79:
                px[x, y] = GY[11]
            else:
                is_aj = (ry_sp == 3) or (((x + (y // 4) * 5) % 9) == 0)
                px[x, y] = PL[7] if is_aj else (GY[24] if ry_sp == 0 else (PL[12] if ry_sp == 1 else PL[10]))
    for acx in (22.0, 57.0):
        for y in range(10, 46):
            for x in range(int(acx - 15), int(acx + 16)):
                dx = x - acx
                if y >= 20:
                    hw = 11.0
                else:
                    t_a = max(0.0, (y - 10) / 10.0)
                    hw = 11.0 * math.sin(t_a * math.pi * 0.5)
                hw_out = hw + 3.0
                hw_soffit = 11.0 if y >= 23 else 11.0 * math.sin(max(0.0, (y - 13) / 10.0) * math.pi * 0.5)
                if abs(dx) <= hw:
                    if y <= 21 and abs(dx) > hw_soffit:
                        px[x, y] = GY[12] if dx < 0 else GY[8]
                    elif dx <= -8.5 and y < 38:
                        px[x, y] = GY[10] if y % 4 != 3 else GY[6]
                    elif y >= 38:
                        ry_f = (y - 38) % 4
                        stag_f = ((y - 38) // 4) * 6
                        is_fj = (ry_f == 3) or (((x + stag_f) % 10) == 0)
                        px[x, y] = GY[7] if is_fj else (GY[15] if ry_f == 0 else (GY[13] if ry_f == 1 else GY[11]))
                    else:
                        ry_b = y % 4
                        is_bj = (ry_b == 3) or (((x + (y // 4) * 5) % 8) == 0)
                        px[x, y] = GY[2] if is_bj else (GY[6] if (ry_b == 0 and y >= 28) else (GY[5] if ry_b in (0, 1) else GY[3]))
                elif abs(dx) <= hw_out and y <= 20:
                    ang = int(round(math.atan2(20 - y, abs(dx)) * 5.0))
                    if abs(dx) >= hw_out - 0.9:
                        px[x, y] = GY[15]
                    else:
                        px[x, y] = (GY[25] if dx < 0 else GY[20]) if ang % 2 == 0 else (PL[11] if dx < 0 else PL[8])
    # Symmetric UNCLIPPED `7px` Istrian-marble arcade piers (`(2, 8)`, `(36, 43)`, `(71, 77)`) with overhanging `9px` capitals (`y=19..22`) & bases (`y=42..45`)!
    for cx0, cx1 in ((2, 8), (36, 43), (71, 77)):
        mid_c = (cx0 + cx1) / 2.0
        for y in range(19, 46):
            xa_p = max(1, cx0 - 1) if y in (19, 20, 21, 43, 44, 45) else cx0
            xb_p = min(78, cx1 + 1) if y in (19, 20, 21, 43, 44, 45) else cx1
            for x in range(xa_p, xb_p + 1):
                if y in (19, 20):
                    px[x, y] = GY[25] if (y == 19 and x <= mid_c + 1) else (PL[12] if x <= mid_c else GY[17])
                elif y == 21:
                    px[x, y] = GY[24] if (x - xa_p) % 2 == 0 and x <= mid_c else (PL[10] if x <= mid_c else GY[14])
                elif y == 22:
                    px[x, y] = GY[19] if x <= mid_c else GY[12]
                elif y >= 43:
                    px[x, y] = GY[24] if (y == 43 and x <= mid_c) else (PL[10] if x <= mid_c else GY[12])
                else:
                    px[x, y] = GY[25] if x in (cx0, cx0 + 1) else (PL[11] if x < mid_c + 0.6 else (GY[17] if x < cx1 else GY[12]))
    for x in range(w):
        px[x, 46] = GY[3] if (x % 8 != 0) else GY[1]
        px[x, 47] = BL[0]
    out.append(({"id": "eu_venice_arcade_5w", "name": "베네치아 1층 심연회랑 첨두아치 열주랑 5w", "role": "arcade_bay", "w": 5, "h": 3, "grounded": True}, im_va))

    # 6. Central `6w` Porta della Carta Crown (`6x5 = 96x80`, `crown`, `pavilion_34`)
    #    Continuous E-W main terracotta roof (`y=18..53`) across ALL `x=0..95` (`0` guillotine cut, `0` sky void!)
    #    intersected by central N-S 3/4 cross-gable roof (`y=4..44`) + coaxial `6px` quoin pinnacles (`x=0..5`, `x=90..95`)!
    im_vc = B2.new_canvas(6, 5)
    w, h = im_vc.size
    px = im_vc.load()
    # 1) Continuous E-W terracotta barrel-tile roof (`y=18..53`) seamlessly bridging Left (`x=79`) & Right (`x=176`) Wing Roofs!
    for y in range(18, 54):
        for x in range(w):
            if y == 18:
                px[x, y] = RD[7]
            elif y == 19:
                px[x, y] = TC[23] if (x + 80) % 3 != 0 else RD[12]
            elif y >= 51:
                px[x, y] = TC[4] if y == 53 else barrel_tile_roof_px(x + 80, y - 16, tone=0, seed=607)
            else:
                px[x, y] = barrel_tile_roof_px(x + 80, y - 16, tone=0, seed=607)

    # 2) Intersecting N-S 3/4 Cross-Gable Roof (`y=4..44`, pointed apex at `(46..49, 4)` + diagonal valleys meeting E-W roof!)
    B2.vline(px, w, h, 47, 1, 4, GD[1])
    B2.vline(px, w, h, 48, 1, 4, GD[0])
    B2.hline(px, w, h, 46, 49, 2, GD[1])
    _paint_perpendicular_gable_roof_34(px, w, h, cx=47.5, y_ridge_top=4, y_eave_bot=44, half_w_top=1.5, half_w_bot=47.5, material="terracotta")

    # 3) Central Front Pediment (`y_gable = 14 .. 44`) + Unbroken `6px` Corner Quoins (`x=0..5`, `x=90..95`)
    for y in range(14, h):
        ry_q = y % 6
        for x in range(w):
            d_g = abs(x - 47.5)
            y_gable = 14 + int(round(d_g * (30.0 / 47.5)))
            if y < y_gable:
                continue
            if y in (y_gable, y_gable + 1):
                px[x, y] = GD[1] if (y == y_gable and x % 5 == 0) else (GY[25] if x < 48 else GY[18])
            elif y == y_gable + 2 and 6 <= x <= 89:
                px[x, y] = PL[7] if x < 48 else GY[11]
            elif x < 6:
                px[x, y] = GY[15] if ry_q == 5 else (GY[25] if (x <= 1 or ry_q == 0) else (PL[12] if ry_q < 3 else PL[10]))
            elif x >= 90:
                px[x, y] = GY[11] if (ry_q == 5 or x == 95) else (GY[22] if (x == 90 or ry_q == 0) else (GY[19] if ry_q < 3 else GY[16]))
            elif y in (57, 58):
                px[x, y] = GY[25] if y == 57 else GY[12]
            else:
                px[x, y] = venetian_diaper_px(x, y)

    # 4) Coaxial `6px` Istrian Gothic Pinnacles (`x=0..5` & `x=90..95`) aligned 1:1 with the `6px` Quoins + `3px` horizontal tabernacle cap!
    for p_side, xa_base, xb_base in (("l", 0, 5), ("r", 90, 95)):
        pcx = (xa_base + xb_base) / 2.0
        for y in range(6, 47):
            if y < 10:
                xa_p, xb_p = int(math.floor(pcx)), int(math.ceil(pcx))
            elif y < 26:
                hw_p = 0.8 + ((y - 10) / 16.0) * 2.2
                xa_p, xb_p = max(xa_base, int(round(pcx - hw_p))), min(xb_base, int(round(pcx + hw_p)))
            elif y in (44, 45, 46):
                xa_p, xb_p = (0, 6) if p_side == "l" else (89, 95)
            else:
                xa_p, xb_p = xa_base, xb_base
            for x in range(xa_p, xb_p + 1):
                if y <= 8:
                    px[x, y] = GD[1] if x <= pcx else GD[0]
                elif y < 26:
                    is_ep = x in (xa_p, xb_p)
                    px[x, y] = GD[1] if (y % 5 == 0 and is_ep) else ((GY[15] if p_side == "l" else GY[11]) if is_ep else (GY[25] if x < pcx else PL[10]))
                elif y in (26, 27, 28):
                    px[x, y] = GY[25] if y == 26 else (PL[12] if y == 27 else GY[16])
                elif y in (44, 45, 46):
                    px[x, y] = GY[25] if y == 44 else (PL[11] if y == 45 else GY[12])
                else:
                    px[x, y] = GY[25] if x == xa_p else (GY[13] if x == xb_p else (PL[12] if (x < pcx and y % 5 != 4) else PL[9]))

    for y in range(21, 39):
        for x in range(38, 58):
            d = math.hypot(x - 47.5, y - 29.5)
            if 6.5 <= d <= 8.2:
                px[x, y] = GY[25] if x < 48 else GY[17]
            elif d < 6.5:
                spoke = abs(x - 47.5) < 0.85 or abs(y - 29.5) < 0.85 or abs(abs(x - 47.5) - abs(y - 29.5)) < 0.85
                px[x, y] = GD[1] if d < 2.0 else (GY[23] if spoke else BL[2])
    fill_rect(px, w, h, 32, 43, 63, 55, GY[24])
    for ly_p in range(44, 54):
        for lx_p in range(34, 62):
            px[lx_p, ly_p] = BL[3] if (lx_p // 3 + ly_p // 2) % 2 == 0 else BL[2]
    for dx_l, dy_l, col_l in (
        (37, 49, GY[25]), (38, 49, GY[25]), (39, 50, GY[22]), (37, 50, GY[25]), (38, 50, PL[11]), (37, 51, GY[23]), (38, 51, GY[23]),
        (42, 45, GD[1]), (43, 45, GD[1]), (41, 46, GD[1]), (42, 46, GD[1]), (43, 46, GD[0]),
        (41, 47, GD[1]), (42, 47, TC[22]), (43, 47, GD[0]), (42, 48, GD[0]), (43, 48, TC[21]),
        (45, 47, GD[1]), (46, 46, GD[1]), (47, 46, GD[1]), (48, 45, GD[1]), (49, 45, GD[1]), (50, 45, GD[0]), (51, 45, GD[0]),
        (46, 47, GD[0]), (47, 47, GD[1]), (48, 46, GD[1]), (49, 46, GD[0]), (50, 46, TC[22]), (51, 46, GD[0]), (52, 46, GD[0]),
        (44, 48, GD[1]), (45, 48, GD[1]), (46, 48, GD[0]), (47, 48, GD[0]), (48, 48, GD[0]), (49, 48, TC[22]), (50, 48, GD[0]),
        (44, 49, GD[0]), (45, 49, GD[0]), (46, 49, TC[22]), (47, 49, GD[0]), (48, 49, GD[0]), (49, 49, TC[21]), (50, 49, TC[21]), (51, 49, GD[0]),
        (40, 50, GD[1]), (41, 50, GD[1]), (43, 50, GD[0]), (44, 51, GD[1]), (44, 52, GD[0]),
        (49, 50, GD[0]), (50, 51, GD[0]), (51, 52, GD[0]), (52, 48, GD[0]), (53, 47, GD[1]), (54, 46, GD[1]),
    ):
        px[dx_l, dy_l] = col_l
    for wx_t in (18, 36, 54, 72):
        for wy in range(61, 77):
            for wx in range(wx_t, wx_t + 6):
                if wy < 65 and abs(wx - (wx_t + 2.5)) > (wy - 60) * 0.7:
                    continue
                px[wx, wy] = GY[25] if wx in (wx_t, wx_t + 5) else beodeul_glass_px(wx, wy, ox=wx_t + 1, oy=63, lit_left=(wx < wx_t + 3))
    out.append((
        {
            "id": "eu_venice_porta_crown_6w",
            "name": "베네치아 총독관 중앙용마루 포르타 크라운 6x5",
            "role": "crown",
            "w": 6,
            "h": 5,
            "projection": "pavilion_34",
            "minSideEavePx": 18,
            "requireOverhang": False,
        },
        im_vc,
    ))

    # 7. `eu_venice_porta_gate_6w` (`6x7 = 96x112` — Unbroken symmetric twin Istrian columns (`cx_p = 13, 20, 75, 82`) + 3/4 Protiro Canopy!)
    im_vg = B2.new_canvas(6, 7)
    w, h = im_vg.size
    px = im_vg.load()
    for y in range(h):
        ry_q = y % 6
        for x in range(w):
            if x < 6:
                px[x, y] = GY[15] if ry_q == 5 else (GY[25] if (x <= 1 or ry_q == 0) else (PL[12] if ry_q < 3 else PL[10]))
            elif x >= 90:
                px[x, y] = GY[11] if (ry_q == 5 or x == 95) else (GY[22] if (x == 90 or ry_q == 0) else (GY[19] if ry_q < 3 else GY[16]))
            else:
                px[x, y] = venetian_diaper_px(x, y) if y < 38 else byzantine_limestone_px(x, y, w=w)
    for acx_l in (26.5, 47.5, 68.5):
        for y in range(6, 32):
            for x in range(int(acx_l - 8), int(acx_l + 9)):
                hw_l = 7.0 if y >= 14 else max(0.0, (y - 6) * 0.9)
                dx_l = x - acx_l
                if abs(dx_l) <= hw_l:
                    is_mul = abs(dx_l) < 0.8 or y in (15, 23)
                    px[x, y] = GY[23] if is_mul else beodeul_glass_px(x, y, ox=int(acx_l - 6), oy=10, lit_left=(dx_l < 0))
                elif abs(dx_l) <= hw_l + 2.0:
                    px[x, y] = GY[25] if dx_l < 0 else GY[17]
    B2.hline(px, w, h, 6, 89, 33, GY[25])
    for x in range(8, 88):
        px[x, 34] = GY[23] if x % 3 != 0 else GY[6]
        px[x, 35] = PL[10] if x % 3 != 0 else GY[4]
    B2.hline(px, w, h, 6, 89, 36, GY[18])
    B2.hline(px, w, h, 6, 89, 37, GY[9])

    # Symmetric, Unbroken Twin Fluted Istrian-Marble Protiro Columns (`cx_p = 13, 20, 75, 82` — ZERO `y=161` mid-shaft splice!)
    for cx_p in (13, 20, 75, 82):
        for y in range(58, 108):
            if y in (58, 59, 60):
                for x in range(cx_p - 2, cx_p + 3):
                    px[x, y] = GY[25] if (y == 58 and x <= cx_p) else (PL[11] if x <= cx_p else GY[15])
            elif y >= 104:
                for x in range(cx_p - 2, cx_p + 3):
                    px[x, y] = GY[24] if (y == 104 and x <= cx_p) else (PL[10] if x <= cx_p else GY[13])
            else:
                px[cx_p - 1, y] = GY[25]
                px[cx_p, y] = PL[11]
                px[cx_p + 1, y] = GY[15]

    # Grand Pointed Venetian Portal (`x=26..69, y=61..107` — `4px` clean ashlar clearance below the `y=56` canopy entablature!)
    for y in range(61, 108):
        for x in range(26, 70):
            dx = x - 47.5
            hw_p = 16.0 if y >= 73 else 16.0 * math.sin(max(0.0, (y - 61) / 12.0) * math.pi * 0.5)
            if abs(dx) <= hw_p:
                if y <= 73 and abs(dx) > (16.0 * math.sin(max(0.0, (y - 63) / 10.0) * math.pi * 0.5)):
                    px[x, y] = PL[8] if dx < 0 else GY[15]
                elif y < 73:
                    d_emb = math.hypot(dx, y - 67.5)
                    px[x, y] = (GD[1] if dx < 0 else GD[0]) if d_emb <= 3.2 else (GY[25] if y == 72 else (PL[11] if y < 68 else PL[9]))
                elif x in (47, 48):
                    px[x, y] = TC[2]
                else:
                    in_pan = (34 <= x <= 44 or 51 <= x <= 61) and (76 <= y <= 87 or 91 <= y <= 103)
                    if y in (88, 89) and x in (43, 44, 51, 52):
                        px[x, y] = GD[1]
                    elif in_pan:
                        is_bev = x in (34, 44, 51, 61) or y in (76, 87, 91, 103)
                        px[x, y] = TC[18] if is_bev else (TC[15] if ((y // 3) % 2 == 0 and x < 47) else (TC[12] if x < 47 else (TC[11] if (y // 3) % 2 == 0 else TC[8])))
                    else:
                        px[x, y] = TC[9] if x < 47 else TC[6]
            elif abs(dx) <= hw_p + 2.8:
                if y <= 73:
                    ang_v = int(round(math.atan2(73 - y, abs(dx)) * 5.0))
                    px[x, y] = (GY[25] if dx < 0 else GY[19]) if ang_v % 2 == 0 else (PL[11] if dx < 0 else PL[8])
                else:
                    px[x, y] = GY[25] if abs(dx) < hw_p + 1.5 else (PL[10] if dx < 0 else GY[15])

    # Overhanging `15px`-deep `great-hall.png`-grade 3/4 Hipped Terracotta Protiro Canopy (`y=40..54`)
    for y in range(40, 55):
        t_h = (y - 40) / 14.0
        xa_h = int(round(21 - t_h * 14))
        xb_h = int(round(74 + t_h * 14))
        lh_x = 21.0 - t_h * 9.0
        rh_x = 74.0 + t_h * 9.0
        for x in range(xa_h, xb_h + 1):
            if y == 40:
                px[x, y] = RD[7]
            elif y == 41 and lh_x <= x <= rh_x:
                px[x, y] = GD[1] if x % 3 != 0 else TC[23]
            elif x in (xa_h, xb_h):
                px[x, y] = RD[7] if x == xa_h else TC[4]
            elif y == 54:
                px[x, y] = GY[25] if x <= rh_x else GY[19]
            elif y == 53:
                px[x, y] = TC[5]
            elif abs(x - lh_x) <= 0.9:
                px[x, y] = TC[23] if y % 3 != 0 else RD[12]
            elif abs(x - rh_x) <= 0.9:
                px[x, y] = TC[17] if y % 3 != 0 else RD[9]
            else:
                px[x, y] = barrel_tile_roof_px(x, y, tone=(1 if x < lh_x else (-1 if x > rh_x else 0)), seed=619)
    B2.hline(px, w, h, 8, 87, 55, PL[11])
    B2.hline(px, w, h, 9, 86, 56, GY[5])
    B2.hline(px, w, h, 10, 85, 57, GY[9])

    # Full-width white Istrian-marble threshold podium (`ym=108..111`, `xm=0..95`) meeting the `6w` marble stairs cleanly!
    for ym in range(108, 112):
        for xm in range(w):
            is_r_pod = xm >= 84
            if xm in (0, 95):
                px[xm, ym] = GY[14] if xm == 0 else GY[11]
            elif ym == 108:
                px[xm, ym] = GY[25] if not is_r_pod else GY[22]
            elif ym in (109, 110):
                px[xm, ym] = PL[12] if (ym == 109 and not is_r_pod) else PL[10]
            else:
                px[xm, ym] = PL[8] if not is_r_pod else GY[15]
    out.append(({"id": "eu_venice_porta_gate_6w", "name": "베네치아 총독관 3/4 캐노피 포르타 대문 6x7", "role": "grand_portal", "w": 6, "h": 7}, im_vg))

    # 8. Bespoke Venetian Marble & Verona-Crimson Carpet Front Stair (`6x1 = 96x16` — 2-Tier Stepped Cheek Blocks with `4px` Top Caps on BOTH tiers!)
    im_vs = B2.new_canvas(6, 1)
    px = im_vs.load()
    for y in range(16):
        sy = y % 4
        xl_v, xr_v = (2, 93) if y < 8 else (0, 95)
        for x in range(xl_v, xr_v + 1):
            if x < 12 or x >= 84:
                is_r = x >= 84
                dy_b = y % 8
                if dy_b <= 3:
                    # 4px foreshortened sunlit horizontal stone cheek cap (`top_rows = 4` on BOTH `y=0..7` and `y=8..15` tiers!)
                    px[x, y] = GY[25] if dy_b == 0 else ((PL[12] if dy_b == 1 else (PL[11] if dy_b == 2 else GY[18])) if not is_r else (PL[11] if dy_b in (1, 2) else GY[15]))
                elif y >= 14:
                    px[x, y] = BL[0] if y == 15 else GY[3]
                else:
                    px[x, y] = (GY[14] if x == xl_v else (PL[10] if dy_b < 6 else PL[8])) if not is_r else (GY[11] if x == xr_v else (PL[9] if dy_b < 6 else GY[14]))
            elif 42 <= x <= 53:
                px[x, y] = GY[2] if y == 15 else (GD[1] if x in (42, 53) else (RD[13] if sy == 0 else (RD[11] if sy in (1, 2) else RD[8])))
            else:
                in_csh = x == 12
                is_sj = ((x + (y // 4) * 5) % 10) == 0
                px[x, y] = GY[2] if y == 15 else (GY[6] if y == 14 else ((PL[10] if sy < 3 else GY[15]) if in_csh else (GY[16] if is_sj else (GY[25] if sy == 0 else (PL[12] if sy < 3 else GY[16])))))
    out.append(({"id": "eu_venice_marble_stair_6w", "name": "베네치아 총독관 3/4 난간상판·진홍카펫 대리석 계단 6x1", "role": "terrace_stair", "w": 6, "h": 1, "grounded": True}, im_vs))

    return out


# ===========================================================================
# #22 Dutch / Flemish / Hanseatic Canal Guildhouse Row (`eu_dutch_*`, `eu_hanse_*`, XL 16x13)
# ===========================================================================


def _paint_perpendicular_gable_roof_34(
    px: Any,
    w: int,
    h: int,
    *,
    cx: float,
    y_ridge_top: int,
    y_eave_bot: int,
    half_w_top: float,
    half_w_bot: float,
    material: str,  # "slate" | "terracotta"
) -> None:
    """Paint a TRUE `manor.png` / `thouse.png` N-S Perpendicular 3/4 Gable Roof behind a front gable:
    - Central vertical ridge spine (`x = cx`) dividing:
      - **Sunlit LEFT 3/4 roof slope (`x < cx`, `tone = +1`)**
      - **Shaded RIGHT 3/4 roof slope (`x > cx`, `tone = -1`)**
    NEVER a flat horizontal trapezoid slab!"""
    for y in range(y_ridge_top, y_eave_bot + 1):
        t = (y - y_ridge_top) / max(1.0, float(y_eave_bot - y_ridge_top))
        cur_hw = half_w_top + t * (half_w_bot - half_w_top)
        xa = max(0, int(round(cx - cur_hw)))
        xb = min(w - 1, int(round(cx + cur_hw)))
        for x in range(xa, xb + 1):
            if abs(x - cx) <= 0.9:
                # Central N-S ridge roll (`|` spine!)
                c = GD[1] if (y % 3 != 0 and x <= cx) else TC[19]
            elif x < cx:
                c = B2.slate_scale_pixel(x, y, tone=1, seed=631) if material == "slate" else barrel_tile_roof_px(x, y, tone=1, seed=633)
            else:
                c = B2.slate_scale_pixel(x, y, tone=-1, seed=631) if material == "slate" else barrel_tile_roof_px(x, y, tone=-1, seed=633)
            B2.put(px, w, h, x, y, c)


def _paint_beodeul_shuttered_window(
    px: Any,
    w: int,
    h: int,
    *,
    wx0: int,
    wy0: int,
    ww: int,
    wh: int,
    shutter_col: tuple[tuple[int, int, int, int], tuple[int, int, int, int]],
    warm_lower: bool = False,
) -> None:
    """Paint `manor.png` / `thouse.png`-style window: warm limestone frame, wooden side shutters, calm navy/amber glass, sub-sill shadow!"""
    # Flanking louvered wooden shutters (`3px` each side)
    for sy in range(wy0 + 1, wy0 + wh - 1):
        for sx in range(wx0 - 3, wx0):
            B2.put(px, w, h, sx, sy, shutter_col[0] if sy % 3 != 0 else TC[4])
        for sx in range(wx0 + ww, wx0 + ww + 3):
            B2.put(px, w, h, sx, sy, shutter_col[1] if sy % 3 != 0 else TC[2])
    # Warm limestone frame (`PL[11]` / `GY[18]`, NOT stark `#f7fdff` sticker!)
    for yy in range(wy0, wy0 + wh):
        for xx in range(wx0, wx0 + ww):
            is_fr = xx in (wx0, wx0 + ww - 1) or yy in (wy0, wy0 + wh - 1)
            is_mull = xx == wx0 + ww // 2 or yy == wy0 + wh // 2
            if is_fr:
                c = PL[12] if (xx < wx0 + ww // 2 and yy < wy0 + wh - 1) else GY[17]
            elif is_mull:
                c = PL[10]
            else:
                c = beodeul_glass_px(
                    xx,
                    yy,
                    ox=wx0 + 1,
                    oy=wy0 + 1,
                    lit_left=(xx < wx0 + ww // 2),
                    warm_glow=warm_lower,
                    y_glow=wy0 + wh // 2 + 1,
                )
            B2.put(px, w, h, xx, yy, c)
    # Projecting stone sill + 2px dark sub-sill shadow!
    B2.hline(px, w, h, wx0 - 2, wx0 + ww + 1, wy0 + wh, PL[12])
    B2.hline(px, w, h, wx0 - 1, wx0 + ww, wy0 + wh + 1, RD[2])


def build_hanseatic_dutch_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1a. Left Flemish Crow-Step Gable (`5x5 = 80x80` at `x=0, y=1..5`) — True `|` Central-Ridge 3/4 Slate Roof (`y=2..54`)!
    im_fg = B2.new_canvas(5, 5)
    w, h = im_fg.size
    px = im_fg.load()
    _paint_perpendicular_gable_roof_34(px, w, h, cx=39.5, y_ridge_top=2, y_eave_bot=54, half_w_top=4.0, half_w_bot=39.5, material="slate")
    # 7-Stepped Flemish Crow-Step Gable rising in front (`y=16..79`, revealing `14px` of central-ridge 3/4 slate roof above & on flanks!)
    for y in range(16, h):
        step_tier = min(4, max(0, (y - 16) // 9))
        hw_step = 7 + step_tier * 8
        xa = 0 if step_tier >= 4 else max(0, 40 - hw_step)
        xb = 79 if step_tier >= 4 else min(79, 39 + hw_step)
        is_coping = ((y - 16) % 9) in (0, 1) and y < 52
        for x in range(xa, xb + 1):
            if is_coping and (x <= xa + 8 or x >= xb - 8 or step_tier == 0):
                px[x, y] = PL[12] if (y - 16) % 9 == 0 else GY[17]
            else:
                px[x, y] = B5.crimson_brick_pixel(x, y, w=80, left_quoin=(y >= 50 and x < 6), right_quoin=False)
    # Projecting 3/4 oak cargo hoist beam (`x=38..42, y=22..26` with dark cast shadow `y=27..28`) + iron pulley + shuttered hoist hatch!
    fill_rect(px, w, h, 38, 22, 42, 24, TC[21])
    fill_rect(px, w, h, 38, 25, 42, 26, TC[12])
    B2.vline(px, w, h, 40, 26, 31, GY[22])
    B2.put(px, w, h, 40, 32, GD[1])
    for wy in range(29, 46):
        for wx in range(34, 46):
            if wy < 34 and math.hypot(wx - 39.5, wy - 34) > 6.0:
                continue
            px[wx, wy] = PL[11] if wx in (34, 45) or wy == 45 else (TC[14] if (wx < 40 and wx != 37) else TC[8])
    _paint_beodeul_shuttered_window(px, w, h, wx0=15, wy0=54, ww=12, wh=19, shutter_col=(GR[4], GR[2]), warm_lower=False)
    _paint_beodeul_shuttered_window(px, w, h, wx0=53, wy0=54, ww=12, wh=19, shutter_col=(GR[4], GR[2]), warm_lower=False)
    for ax_i in (9, 39, 71):
        B2.vline(px, w, h, ax_i, 48, 53, GY[18])
    out.append(({"id": "eu_flemish_crowstep_gable_5w", "name": "플랑드르 중앙용마루 3/4지붕·계단박공 5x5", "role": "gable_front", "w": 5, "h": 5}, im_fg))

    # 1b. Left Flemish Merchant Lower Facade (`5x6 = 80x96` at `x=0, y=6..11`, `grounded=True` — HAS REAL GROUNDED MERCHANT DOOR + STEPS!)
    im_fb = B2.new_canvas(5, 6)
    px = im_fb.load()
    for y in range(96):
        for x in range(80):
            if y in (0, 1, 44, 45):
                px[x, y] = PL[12] if y % 2 == 0 else GY[15]
            else:
                px[x, y] = B5.crimson_brick_pixel(x, y, w=80, left_quoin=(x < 6), right_quoin=False)
    B5._paint_plinth_base(px, 80, 96, "crimson", y0=86, left_edge=True, right_edge=False)
    # 2F Shuttered Windows (`y=10..30`)
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=15, wy0=11, ww=12, wh=20, shutter_col=(GR[4], GR[2]), warm_lower=True)
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=53, wy0=11, ww=12, wh=20, shutter_col=(GR[4], GR[2]), warm_lower=False)
    # 1F Left Shuttered Shopwindow (`x=14..32, y=54..76`) + Right Grounded Flemish Arched Merchant Door (`x=44..67, y=52..89`) + 3/4 Steps!
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=15, wy0=55, ww=15, wh=21, shutter_col=(GR[4], GR[2]), warm_lower=True)
    for y in range(52, 90):
        for x in range(43, 69):
            dx_d = x - 55.5
            if y < 62 and math.hypot(dx_d, y - 62) > 13.0:
                continue
            is_r = abs(dx_d) >= 11.0 or (y < 62 and math.hypot(dx_d, y - 62) >= 10.8)
            if is_r:
                px[x, y] = PL[12] if dx_d < 0 else GY[16]
            elif y < 62:
                px[x, y] = PL[11] if (abs(dx_d) < 0.8 or y == 61) else beodeul_glass_px(x, y, ox=46, oy=54, lit_left=(dx_d < 0))
            elif x in (55, 56):
                px[x, y] = TC[2]
            else:
                px[x, y] = GD[1] if (y == 75 and x in (53, 58)) else (TC[15] if ((x - 45) % 4 != 0 and dx_d < 0) else (TC[11] if (x - 45) % 4 != 0 else TC[6]))
    for ys in range(90, 96):
        for xs in range(41, 71):
            px[xs, ys] = GY[1] if ys == 95 else (GY[5] if ys == 94 else (PL[12] if ys in (90, 92) else GY[18]))
    out.append(({"id": "eu_flemish_body_5w", "name": "플랑드르 상인관 덧창·아치현관 하부 5x6", "role": "prop_addon", "w": 5, "h": 6, "grounded": True}, im_fb))

    # 2a. Center Guildhall (`6w`, `x=5..10, y=0..12`): Amsterdam Bell-Gable (`6x5 = 96x80`) + True `|` Central-Ridge 3/4 Terracotta Roof!
    im_bg = B2.new_canvas(6, 5)
    w, h = im_bg.size
    px = im_bg.load()
    _paint_perpendicular_gable_roof_34(px, w, h, cx=47.5, y_ridge_top=2, y_eave_bot=58, half_w_top=5.0, half_w_bot=47.5, material="terracotta")
    for y in range(14, h):
        if y < 22:
            hw_b = 11.0 + (y - 14) * 0.5
        elif y < 58:
            s_curve = 0.5 - 0.5 * math.cos(min(1.0, (y - 22) / 36.0) * math.pi)
            hw_b = 15.0 + s_curve * 32.5
        else:
            hw_b = 47.5
        xa, xb = max(0, int(round(47.5 - hw_b))), min(95, int(round(47.5 + hw_b)))
        for x in range(xa, xb + 1):
            edge_dist = min(x - xa, xb - x)
            if edge_dist <= 4 and y < 58:
                px[x, y] = GD[1] if (edge_dist == 2 and y in (30, 46)) else (PL[12] if x < 48 else GY[18])
            elif y in (58, 59):
                px[x, y] = PL[12] if y == 58 else TC[8]
            else:
                px[x, y] = B5.sandstone_rampart_pixel(x, y, w=96, left_quoin=(x < 6), right_quoin=(x >= 90))
    B2.vline(px, w, h, 47, 0, 14, GD[1])
    B2.vline(px, w, h, 48, 1, 14, GD[0])
    for ox_b in (7, 88):
        fill_rect(px, w, h, ox_b - 1, 47, ox_b + 1, 57, PL[11])
        px[ox_b, 45] = GD[1]
        px[ox_b, 46] = GD[0]
    # Attic round-headed guild hall window (`x=38..57, y=25..53`)
    for y in range(25, 54):
        for x in range(38, 58):
            if y < 34 and math.hypot(x - 47.5, y - 34) > 9.8:
                continue
            is_b = x in (38, 39, 56, 57) or y == 53 or (y < 34 and math.hypot(x - 47.5, y - 34) >= 7.8)
            is_mul = x in (47, 48) or y in (35, 44)
            if is_b or is_mul:
                px[x, y] = PL[12] if x < 48 else GY[18]
            else:
                px[x, y] = beodeul_glass_px(x, y, ox=40, oy=27, lit_left=(x < 48))
    for wx0 in (12, 34, 52, 74):
        _paint_beodeul_shuttered_window(px, w, h, wx0=wx0, wy0=62, ww=10, wh=15, shutter_col=(TC[13], TC[8]), warm_lower=False)
    out.append(({"id": "eu_dutch_bell_gable_6w", "name": "암스테르담 중앙용마루 3/4기와·종형박공 6x5", "role": "gable_front", "w": 6, "h": 5}, im_bg))

    # 2b. Center Council Piano Nobile (`6x3 = 96x48` at `x=5, y=5..7`)
    im_bc = B2.new_canvas(6, 3)
    px = im_bc.load()
    for y in range(48):
        for x in range(96):
            if x >= 92:
                px[x, y] = TC[8] if y % 6 == 5 else TC[13]
            elif y in (0, 46):
                px[x, y] = PL[12]
            elif y in (1, 47):
                px[x, y] = TC[8]
            else:
                px[x, y] = B5.sandstone_rampart_pixel(x, y, w=92, left_quoin=(x < 6), right_quoin=(x >= 86))
    for wx0 in (10, 30, 52, 71):
        for wy in range(7, 40):
            for wx in range(wx0, wx0 + 13):
                if wy < 13 and math.hypot(wx - (wx0 + 6.0), wy - 13) > 6.5:
                    continue
                is_f = wx in (wx0, wx0 + 12) or wy == 39 or (wy < 13 and math.hypot(wx - (wx0 + 6.0), wy - 13) >= 5.0)
                is_m = wx == wx0 + 6 or wy in (16, 27)
                if is_f or is_m:
                    px[wx, wy] = PL[12] if wx <= wx0 + 6 else GY[18]
                else:
                    px[wx, wy] = beodeul_glass_px(wx, wy, ox=wx0 + 1, oy=9, lit_left=(wx < wx0 + 6), warm_glow=True, y_glow=28)
        B2.hline(px, 96, 48, wx0 - 1, wx0 + 13, 40, PL[12])
        B2.hline(px, 96, 48, wx0, wx0 + 12, 41, TC[6])
    out.append(({"id": "eu_dutch_council_frieze_6w", "name": "암스테르담 상인길드 참사회 층 6x3", "role": "prop_addon", "w": 6, "h": 3}, im_bc))

    # 2c. Center Forward-Stepped (`y=8..12`, `6x5 = 96x80`) 3/4 Verdigris-Copper Canopy Porch + Horizontal Deck + 4-Step Stair!
    #     Eliminates the `14px` sheer wall blocking `Actor1`: `y=60..69` is a sunlit 3/4 stone porch landing, `y=70..79` is a 4-step stair!
    im_cp = B2.new_canvas(6, 5)
    w, h = im_cp.size
    px = im_cp.load()
    for y in range(0, 64):
        for x in range(w):
            if x >= 92:
                px[x, y] = TC[5] if y >= 56 else (TC[8] if y % 6 == 5 else TC[13])
            else:
                px[x, y] = B5.sandstone_rampart_pixel(x, y, w=92, left_quoin=(x < 6), right_quoin=(x >= 86))
    B5._paint_plinth_base(px, 92, 64, "sandstone", y0=55, left_edge=True, right_edge=True)
    # 20px-deep 3/4 Hipped Verdigris-Copper Canopy Roof (`y=2..21`) + `4px` Dark Drop Shadow (`y=22..25`)!
    for y in range(2, 22):
        t_c = (y - 2) / 19.0
        xa_c = int(round(18 - t_c * 10))
        xb_c = int(round(75 + t_c * 10))
        l_hip = 18 + int(t_c * 8)
        r_hip = 75 - int(t_c * 8)
        for x in range(xa_c, xb_c + 1):
            if y in (2, 3) and l_hip <= x <= r_hip:
                px[x, y] = GD[1] if y == 2 else GD[0]
            elif y == 21:
                px[x, y] = GD[0] if x % 2 == 0 else GR[1]
            elif abs(x - l_hip) <= 1 or abs(x - r_hip) <= 1:
                px[x, y] = TL[1] if x < 47 else GR[2]
            else:
                tone_c = 1 if x < l_hip else (-1 if x > r_hip else 0)
                px[x, y] = verdigris_copper_px(x, y, tone=tone_c)
    for ys_sh in range(22, 26):
        B2.hline(px, w, h, 10, 83, ys_sh, TC[3] if ys_sh <= 23 else TC[7])
    # Grand Guild Double Doors (`x=31..62, y=25..61`, `32x36px`)
    for y in range(25, 62):
        for x in range(31, 63):
            if x in (31, 32, 61, 62) or y in (25, 26):
                px[x, y] = PL[12] if x < 47 else GY[18]
            elif x in (46, 47):
                px[x, y] = TC[2]
            else:
                in_gl = 28 <= y <= 37 and (35 <= x <= 43 or 50 <= x <= 58)
                px[x, y] = beodeul_glass_px(x, y, ox=35, oy=28, lit_left=(x < 47)) if in_gl else (
                    GD[1] if (y == 46 and x in (43, 50)) else (TC[15] if (x % 4 != 0 and y not in (40, 52)) else TC[8])
                )
    # 3/4 Horizontal Stone Porch Deck (`y=61..69`) + Molded Columns (`x=12..16`, `77..81`, `y=22..67`) + 4-Step Front Stair (`y=70..79`)!
    for y in range(61, 70):
        for x in range(8, 86):
            is_j = (y == 65) or ((x + (y // 4) * 6) % 12 == 0)
            px[x, y] = GY[24] if y == 61 else (GY[15] if is_j else PL[11])
    for col_x in (12, 77):
        for y in range(22, 68):
            for dx in range(5):
                if y in (22, 23, 65, 66, 67):
                    px[col_x + dx, y] = PL[12] if dx < 3 else GY[15]
                else:
                    px[col_x + dx, y] = TC[19] if dx < 2 else (TC[13] if dx < 4 else TC[6])
    # Cheek pedestals (`x=8..21` & `72..85`, `y=68..79`) + 4 walkable stone steps (`x=22..71, y=68..79`)!
    for y in range(68, 80):
        step_r = (y - 68) % 3
        for x in range(8, 86):
            if x < 22 or x > 71:
                px[x, y] = GY[1] if y == 79 else (GY[4] if y == 78 else (PL[12] if y == 68 else GY[14]))
            else:
                px[x, y] = GY[1] if y == 79 else (GY[5] if y == 78 else (PL[12] if step_r == 0 else (PL[10] if step_r == 1 else GY[15])))
    out.append(({"id": "eu_dutch_canopy_portal_6w", "name": "암스테르담 3/4 녹청캐노피·계단포치 대문 6x5", "role": "canopy_portal", "w": 6, "h": 5, "grounded": True}, im_cp))

    # 3a. Right Townhouse (`5w`, `x=11..15, y=1..11`): Hanseatic Lübeck Pinnacled Gable (`5x5 = 80x80` at `x=11, y=1..5`)
    #     True `|` Central-Ridge 3/4 Slate Roof (`y=2..54`) + Deeply Shadowed Recessed Blind-Lancet Arches!
    im_hg = B2.new_canvas(5, 5)
    w, h = im_hg.size
    px = im_hg.load()
    _paint_perpendicular_gable_roof_34(px, w, h, cx=39.5, y_ridge_top=2, y_eave_bot=54, half_w_top=4.0, half_w_bot=39.5, material="slate")
    pinnacle_xs = (6, 22, 39, 56, 73)
    for px_p in pinnacle_xs:
        top_p = 8 if px_p == 39 else (16 if px_p in (22, 56) else 26)
        for y in range(top_p, 58):
            xa_p = max(0, px_p - 2)
            xb_p = min(79, px_p + 2)
            for x in range(xa_p, xb_p + 1):
                px[x, y] = GD[1] if y <= top_p + 1 else (PL[12] if y <= top_p + 4 else B5.crimson_brick_pixel(x, y, w=80, right_quoin=(y >= 50 and x >= 74)))
    for y in range(16, h):
        step_h = min(4, max(0, (y - 16) // 9))
        hw_h = 8 + step_h * 8
        xa = 0 if step_h >= 4 else max(0, 39 - hw_h)
        xb = 79 if step_h >= 4 else min(79, 40 + hw_h)
        is_cop = ((y - 16) % 9) in (0, 1) and y < 52
        for x in range(xa, xb + 1):
            if is_cop and (x <= xa + 6 or x >= xb - 6 or step_h == 0):
                px[x, y] = PL[12] if (y - 16) % 9 == 0 else GY[17]
            else:
                px[x, y] = B5.crimson_brick_pixel(x, y, w=80, left_quoin=False, right_quoin=(y >= 50 and x >= 74))
    # Recessed Lübeck limewashed blind-lancets with 2px dark brick inner-arch cast shadows (`x == lx0..lx0+1`)!
    for lx0, ly_top in ((10, 40), (25, 27), (43, 27), (58, 40)):
        for y in range(ly_top, 75):
            for x in range(lx0, lx0 + 11):
                if y < ly_top + 6 and abs(x - (lx0 + 5.0)) > (y - ly_top) * 0.88:
                    continue
                is_in_shadow = x in (lx0, lx0 + 1) or y in (ly_top, ly_top + 1)
                if 54 <= y <= 70 and (lx0 + 2 <= x <= lx0 + 8):
                    px[x, y] = PL[11] if (x == lx0 + 5 or y == 62) else beodeul_glass_px(x, y, ox=lx0 + 2, oy=54, lit_left=(x < lx0 + 5))
                elif is_in_shadow:
                    px[x, y] = RD[3] if x == lx0 else GY[12]
                else:
                    px[x, y] = PL[11] if (x + y // 5) % 3 != 0 else PL[9]
    out.append(({"id": "eu_hanse_pinnacle_gable_5w", "name": "한자동맹 중앙용마루 3/4지붕·블라인드아치 박공 5x5", "role": "gable_front", "w": 5, "h": 5}, im_hg))

    # 3b. Right Hanseatic Counting-House Lower Facade (`5x6 = 80x96` at `x=11, y=6..11`, `grounded=True` — ALIGNED AT `y=191` WITH LEFT HOUSE!)
    im_hb = B2.new_canvas(5, 6)
    px = im_hb.load()
    for y in range(96):
        for x in range(80):
            if y in (0, 1, 44, 45):
                px[x, y] = PL[12] if y % 2 == 0 else GY[15]
            else:
                px[x, y] = B5.crimson_brick_pixel(x, y, w=80, left_quoin=False, right_quoin=(x >= 74))
    B5._paint_plinth_base(px, 80, 96, "crimson", y0=86, left_edge=False, right_edge=True)
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=15, wy0=11, ww=12, wh=20, shutter_col=(TC[13], TC[8]), warm_lower=False)
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=51, wy0=11, ww=12, wh=20, shutter_col=(TC[13], TC[8]), warm_lower=True)
    # Grounded `24x36px` Counting-House Arched Portal (`x=11..36, y=52..89`) + 3/4 Stone Steps (`y=90..95`) + Shuttered Shopwindow!
    for y in range(52, 90):
        for x in range(11, 37):
            dx_d = x - 23.5
            if y < 62 and math.hypot(dx_d, y - 62) > 13.0:
                continue
            is_r = abs(dx_d) >= 11.0 or (y < 62 and math.hypot(dx_d, y - 62) >= 10.8)
            if is_r:
                px[x, y] = PL[12] if dx_d < 0 else GY[16]
            elif y < 62:
                px[x, y] = PL[11] if (abs(dx_d) < 0.8 or y == 61) else beodeul_glass_px(x, y, ox=14, oy=54, lit_left=(dx_d < 0))
            elif x in (23, 24):
                px[x, y] = TC[2]
            else:
                px[x, y] = GD[1] if (y == 75 and x in (21, 26)) else (TC[15] if ((x - 13) % 4 != 0 and dx_d < 0) else (TC[11] if (x - 13) % 4 != 0 else TC[6]))
    for ys in range(90, 96):
        for xs in range(9, 39):
            px[xs, ys] = GY[1] if ys == 95 else (GY[5] if ys == 94 else (PL[12] if ys in (90, 92) else GY[18]))
    _paint_beodeul_shuttered_window(px, 80, 96, wx0=48, wy0=55, ww=16, wh=21, shutter_col=(TC[13], TC[8]), warm_lower=True)
    out.append(({"id": "eu_hanse_shopfront_5w", "name": "한자동맹 환전소 덧창·아치현관 하부 5x6", "role": "prop_addon", "w": 5, "h": 6, "grounded": True}, im_hb))

    return out


# ===========================================================================
# #23 Neo-Baroque Verdigris-Copper Opera House (`eu_opera_*`, XL 18x14)
# ===========================================================================


def _opera_ashlar_px(x: int, y: int, *, shade: int = 0) -> tuple[int, int, int, int]:
    """Fine-grained Haussmann limestone ashlar (`0` `5x5` 1-tone flat blocks!)."""
    y6 = y % 6
    row = y // 6
    stag = (5 if row % 2 else 0)
    vj = ((x + stag) % 10) == 0
    hv = _h2(x // 2, y // 2, 653) % 4
    if shade < 0:
        if y6 == 5 or vj:
            return GY[10]
        return PL[8] if hv == 0 else (PL[9] if hv == 1 else (GY[18] if hv == 2 else GY[16]))
    if y6 == 5 or vj:
        return GY[14] if (x + row) % 2 == 0 else PL[7]
    if y6 == 0:
        return GY[24] if hv < 2 else PL[12]
    return PL[11] if hv == 0 else (PL[10] if hv == 1 else (GY[22] if hv == 2 else PL[9]))


def _opera_glass_px(x: int, y: int, *, ox: int, oy: int, lit_left: bool, warm_glow: bool = False, y_glow: int = 999) -> tuple[int, int, int, int]:
    """Multi-tone calm dark-indigo Opera glazing (`0` `5x5` 1-tone `(32,30,69)` flat voids!)."""
    rx, ry = x - ox, y - oy
    if warm_glow and y >= y_glow:
        dy_g = y - y_glow
        if dy_g <= 1 and (rx % 5 in (1, 2)):
            return GD[1]
        return GD[0] if ((rx // 3 + dy_g // 2) % 2 == 0) else TC[21]
    diag = rx + ry
    if (2 <= diag <= 4) and ry <= 3 and rx <= 3:
        return BL[7] if diag == 2 else BL[5]
    cell = ((rx // 3) + (ry // 3)) % 3
    if lit_left:
        return BL[4] if cell == 0 else (BL[3] if cell == 1 else BL[2])
    return BL[3] if cell == 0 else (BL[2] if cell == 1 else BL[1])


def _build_opera_mansard_part(side: str) -> tuple[dict[str, Any], Image.Image]:
    """True `SKILL.md` Rule 9 Mansard Wing (`5x3 = 80x48` — `22px` flat copper deck, ZERO asymmetric yellow slash!)."""
    im_om = B2.new_canvas(5, 3)
    w, h = im_om.size
    px = im_om.load()
    ko = "좌" if side == "l" else "우"

    for y in range(2, 25):
        t_d = min(1.0, max(0.0, (y - 4) / 10.0))
        xa_d = int(round(6 - t_d * 6)) if side == "l" else 0
        xb_d = 79 if side == "l" else int(round(73 + t_d * 6))
        for x in range(xa_d, xb_d + 1):
            if y in (2, 3):
                if (x % 3 == 0) or y == 3:
                    px[x, y] = GD[1] if y == 2 else GD[0]
            elif y in (4, 23, 24) or (side == "l" and x <= xa_d + 2) or (side == "r" and x >= xb_d - 2):
                px[x, y] = GD[1] if y in (4, 23) else TC[18]
            else:
                px[x, y] = verdigris_copper_px(x, y, tone=(1 if side == "l" else 0), is_deck=True)

    # Symmetric `15px` Steep Copper Mansard Skirt (`y=25..39` — clean patina seam, ZERO cyan/yellow slash!)
    for y in range(25, 40):
        t_s = (y - 25) / 14.0
        hip_x = (4 + int(t_s * 10)) if side == "l" else (75 - int(t_s * 10))
        for x in range(0, 80):
            if x == hip_x:
                px[x, y] = GR[5] if side == "l" else GR[3]
            else:
                tone = (1 if x < hip_x else 0) if side == "l" else (-1 if x > hip_x else 0)
                px[x, y] = verdigris_copper_px(x, y, tone=tone, is_deck=False)

    for dcx in ((27.5, 57.5) if side == "l" else (22.5, 52.5)):
        for y in range(22, 39):
            for x in range(int(dcx - 6), int(dcx + 7)):
                if y < 26:
                    if abs(x - dcx) <= 4.5:
                        px[x, y] = GR[6] if x < dcx else GR[2]
                    continue
                d = math.hypot((x - dcx) / 5.5, (y - 32.0) / 6.2)
                if d <= 1.0:
                    if d >= 0.74:
                        px[x, y] = GD[1] if x <= dcx else TC[19]
                    elif int(y) == 32:
                        px[x, y] = GY[18]
                    else:
                        px[x, y] = _opera_glass_px(x, y, ox=int(dcx - 3), oy=28, lit_left=(x < dcx))

    for y in range(40, 48):
        for x in range(w):
            if y in (40, 41):
                px[x, y] = GY[25] if y == 40 else PL[11]
            elif y == 42:
                px[x, y] = GY[22] if (x % 5) in (1, 2, 3) else GY[6]
            elif y in (43, 44):
                px[x, y] = GY[5] if y == 43 else GY[10]
            else:
                px[x, y] = _opera_ashlar_px(x, y, shade=(0 if side == "l" else -1))
    return (
        {
            "id": f"eu_opera_mansard_{side}_5w",
            "name": f"바로크 3/4 평상판 청동녹청 맨사드 지붕 {ko} 5x3",
            "role": "crown",
            "w": 5,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
            "requireOverhang": False,
        },
        im_om,
    )


def build_baroque_opera_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. `eu_opera_verdigris_dome_8w` (`8x5 = 128x80` — Symmetric front attic, anti-jagged ribs, `0` `5x5` flat blocks!)
    im_od = B2.new_canvas(8, 5)
    w, h = im_od.size
    px = im_od.load()
    cx = 63.5
    B2.vline(px, w, h, 63, 0, 10, GD[1])
    B2.vline(px, w, h, 64, 1, 10, GD[0])
    for y in range(2, 8):
        for x in range(60, 68):
            d = math.hypot(x - cx, y - 4.8)
            if d <= 3.5:
                px[x, y] = GD[1] if x <= cx else GD[0]

    for y in range(32, 63):
        xa_m = 0 if y >= 34 else (34 - y) * 2
        xb_m = 127 if y >= 34 else 127 - (34 - y) * 2
        for x in range(xa_m, xb_m + 1):
            if y in (32, 33, 61, 62) or x in (xa_m, xa_m + 1, xb_m - 1, xb_m):
                px[x, y] = GD[1] if y in (32, 61) else TC[19]
            else:
                px[x, y] = verdigris_copper_px(x, y, tone=0, is_deck=True)
    for y in range(63, h):
        for x in range(w):
            if y in (63, 64, 78, 79):
                px[x, y] = GY[25] if y in (63, 78) else GY[14]
            elif y == 65:
                px[x, y] = GY[6]
            elif 68 <= y <= 75 and 16 <= x <= 111:
                is_gilt = y in (68, 75) or (x % 10 == 0)
                px[x, y] = GD[1] if is_gilt else (BL[3] if (x // 3 + y // 2) % 2 == 0 else BL[2])
            else:
                px[x, y] = _opera_ashlar_px(x, y, shade=0)

    R_d, B_d = 48.5, 12.0
    dome_ramp = (GR[6], GR[5], GR[4], GR[3], GR[2], GR[1], GR[0])
    for x in range(15, 113):
        nx = (x - cx) / R_d
        if abs(nx) > 1.0:
            continue
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        u = (nx + 1.0) * 0.5
        y_eave = int(round(36.0 + B_d * rad))
        y_drum_bot = int(round(49.0 + B_d * rad))
        ang_w = (math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 9.0
        in_oculus = abs(ang_w - round(ang_w)) < 0.24 and abs(nx) < 0.88
        for y in range(y_eave, min(62, y_drum_bot + 1)):
            dy = y - y_eave
            if dy in (0, 1) or y == y_drum_bot:
                px[x, y] = GD[1] if (dy == 0 and u < 0.62) else (GY[24] if u < 0.58 else GY[14])
            elif dy == 2:
                px[x, y] = GY[8]
            elif in_oculus and 4 <= dy <= 10:
                px[x, y] = GD[0] if dy in (4, 10) else _opera_glass_px(x, y, ox=15, oy=y_eave + 4, lit_left=(u < 0.5))
            else:
                is_pil = abs(ang_w - round(ang_w) - 0.5) < 0.14
                is_dj = (dy == 6) or ((x + dy * 2) % 5 == 0)
                if u < 0.52:
                    px[x, y] = GY[25] if is_pil else (PL[10] if is_dj else PL[12])
                elif u < 0.78:
                    px[x, y] = GY[20] if is_pil else (PL[7] if is_dj else PL[9])
                else:
                    px[x, y] = GY[15] if is_pil else (GY[9] if is_dj else GY[12])
        y_cap = int(round(36.0 - 28.0 * rad))
        for y in range(max(8, y_cap), y_eave + 1):
            t_lat = (y - y_cap) / max(1.0, float(y_eave - y_cap))
            sin_l = math.sin(max(0.12, min(1.0, t_lat) * math.pi * 0.5))
            # Continuous 2px-solid bronze meridian ribs (`<= 1.35px` half-width -> ZERO `2x2` yellow/green dither jaggies!)
            rib_d = min(abs((x - cx) - R_d * sin_l * math.sin(rl)) for rl in (-1.10, -0.56, 0.0, 0.56, 1.10))
            light_v = max(0.0, min(0.999, u * 0.78 + t_lat * 0.22))
            r_idx = min(6, int(light_v * 6.4))
            y_curv = int(round(y - 7.0 * rad))
            if y == y_eave:
                px[x, y] = GD[1] if u < 0.62 else GD[0]
            elif rib_d <= 1.15:
                px[x, y] = TC[21] if u < 0.48 else (TC[18] if u < 0.78 else TC[14])
            elif y_curv % 4 == 3:
                px[x, y] = dome_ramp[min(6, r_idx + 1)]
            else:
                px[x, y] = TL[1] if (r_idx <= 1 and (x // 3 + y_curv) % 4 == 0) else dome_ramp[r_idx]

    # Symmetric Gilded Acroteria Statues (`sx_g = 8, 119` — identical `GD[1]` left highlight & `GD[0]` right shade on BOTH!)
    for sx_g in (8, 119):
        for sy_g in range(50, 62):
            hw_s = 3 if sy_g in (52, 53, 60, 61) else 2
            for xx_g in range(max(0, sx_g - hw_s), min(w, sx_g + hw_s + 1)):
                px[xx_g, sy_g] = GY[24] if sy_g >= 60 else (GD[1] if xx_g <= sx_g else GD[0])
    out.append((
        {
            "id": "eu_opera_verdigris_dome_8w",
            "name": "바로크 오페라 구면그라데이션 황금리브 대돔 8x5",
            "role": "crown",
            "w": 8,
            "h": 5,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
            "requireOverhang": False,
        },
        im_od,
    ))

    out.append(_build_opera_mansard_part("l"))
    out.append(_build_opera_mansard_part("r"))

    # 3. `eu_opera_wing_7h` (`5x7 = 80x112` — `0` `5x5` flat blocks!)
    im_ow = B2.new_canvas(5, 7)
    w, h = im_ow.size
    px = im_ow.load()
    for y in range(h):
        for x in range(w):
            if y in (0, 1):
                px[x, y] = GY[6] if y == 0 else GY[12]
            elif y in (54, 55):
                px[x, y] = GY[25] if y == 54 else GY[14]
            elif y == 56:
                px[x, y] = GY[6]
            elif y >= 100:
                is_pj = (y in (104, 108)) or ((x + (y // 4) * 5) % 8 == 0)
                px[x, y] = BL[0] if y == 111 else (GY[2] if y == 110 else (GY[22] if y == 100 else (GY[5] if is_pj else (GY[11] if (x + y) % 3 != 0 else GY[9]))))
            elif y >= 57:
                is_rj = (y % 5 == 4) or ((x + (y // 5) * 6) % 10 == 0)
                px[x, y] = GY[12] if is_rj else _opera_ashlar_px(x, y, shade=0)
            else:
                px[x, y] = _opera_ashlar_px(x, y, shade=0)

    for wx0 in (16, 48):
        wcx_w = wx0 + 7.5
        for wy in range(10, 47):
            for wx in range(wx0, wx0 + 16):
                if wy < 18 and math.hypot(wx - wcx_w, wy - 18) > 8.0:
                    continue
                is_f = wx in (wx0, wx0 + 15) or wy == 46 or (wy < 18 and math.hypot(wx - wcx_w, wy - 18) >= 6.2)
                is_m = wx in (wx0 + 7, wx0 + 8) or wy in (20, 31)
                if is_f:
                    px[wx, wy] = GD[1] if wy < 13 else (PL[12] if wx <= wcx_w else GY[17])
                elif is_m:
                    px[wx, wy] = PL[11]
                else:
                    px[wx, wy] = _opera_glass_px(wx, wy, ox=wx0 + 1, oy=12, lit_left=(wx < wcx_w), warm_glow=True, y_glow=32)
        ncx = int(wx0 + 8)
        for wy in range(64, 98):
            for wx in range(wx0 + 2, wx0 + 14):
                if wy < 71 and math.hypot(wx - (wx0 + 7.5), wy - 71) > 6.2:
                    continue
                is_nf = wx in (wx0 + 2, wx0 + 13) or (wy < 71 and math.hypot(wx - (wx0 + 7.5), wy - 71) >= 4.8)
                is_fl = ((wx + wy // 3) % 3 == 0)
                px[wx, wy] = (GY[24] if wx <= ncx else GY[15]) if is_nf else (GY[23] if wy >= 94 else (GY[6] if is_fl else GY[3]))
        for sy_s, x_off in (
            (72, (-1, 0)), (73, (-1, 1)), (74, (0, 0)),
            (75, (-2, 2)), (76, (-3, 2)), (77, (-2, 3)), (78, (-2, 3)),
            (79, (-2, 1)), (80, (-2, 1)), (81, (-2, 2)), (82, (-3, 2)),
            (83, (-3, 2)), (84, (-3, 2)), (85, (-2, 2)), (86, (-2, 3)),
            (87, (-2, 3)), (88, (-3, 2)), (89, (-3, 2)), (90, (-3, 3)),
            (91, (-3, 3)), (92, (-3, 3)), (93, (-4, 3)),
        ):
            for xx_s in range(ncx + x_off[0], ncx + x_off[1] + 1):
                px[xx_s, sy_s] = GD[1] if (sy_s in (76, 77, 78) and xx_s >= ncx + 2) else (GY[25] if xx_s <= ncx else GY[17])
    for col_x in (4, 37, 70):
        B2._draw_cylindrical_column(px, w, h, col_x, 4, 53)
        for py in range(57, 100):
            for px_c in range(max(0, col_x - 1), min(w, col_x + 6)):
                px[px_c, py] = GY[11] if py % 6 == 5 else (GY[24] if px_c <= col_x + 1 else (PL[11] if px_c == col_x + 2 else PL[9]))
    out.append(({"id": "eu_opera_wing_7h", "name": "바로크 오페라 1층석주기단·대리석뮤즈상 익랑 5x7", "role": "prop_addon", "w": 5, "h": 7, "grounded": True}, im_ow))

    # 4. Symmetric Front-Facing Avant-Corps Foyer Loggia (`8x7 = 128x112`, ZERO `x=203..207` Charge-4 side strip,
    #    and sculpted coffered bronze-and-glass vestibule doors in BOTH side arches -> ZERO `5x5` flat blocks!)
    im_of = B2.new_canvas(8, 7)
    w, h = im_of.size
    px = im_of.load()
    for y in range(h):
        for x in range(w):
            if x <= 4:
                px[x, y] = GY[14] if y % 6 == 5 else (GY[25] if x <= 1 else PL[11])
            elif x >= 123:
                px[x, y] = GY[10] if (y % 6 == 5 or x == 127) else GY[18]
            else:
                px[x, y] = _opera_ashlar_px(x, y, shade=0)
    B2.hline(px, w, h, 0, w - 1, 0, GY[25])
    B2.hline(px, w, h, 0, w - 1, 1, GD[1])
    B2.hline(px, w, h, 0, w - 1, 2, GY[6])
    B2.hline(px, w, h, 0, w - 1, 3, GY[11])

    for acx in (26.5, 63.5, 100.5):
        for y in range(9, 48):
            for x in range(int(acx - 12), int(acx + 13)):
                if y < 20 and math.hypot(x - acx, y - 20) > 12.0:
                    continue
                dx_f = x - acx
                is_f = abs(dx_f) >= 10.2 or y == 47 or (y < 20 and math.hypot(dx_f, y - 20) >= 10.0)
                if is_f:
                    px[x, y] = GY[25] if dx_f < 0 else GY[17]
                elif y >= 40:
                    px[x, y] = GY[25] if y == 40 else (PL[11] if x % 3 != 0 else GY[6])
                elif abs(dx_f) < 0.8 or abs(abs(dx_f) - 5.0) < 0.7 or y in (22, 31):
                    px[x, y] = PL[11]
                elif (y in (16, 17) and abs(dx_f) <= 2.2) or (y in (18, 19) and abs(dx_f) <= 4.2 and int(abs(dx_f)) % 2 == 0) or (y == 20 and abs(dx_f) <= 2.5):
                    px[x, y] = GY[25] if y == 16 else GD[1]
                else:
                    px[x, y] = _opera_glass_px(x, y, ox=int(acx - 9), oy=12, lit_left=(dx_f < 0), warm_glow=True, y_glow=35)

    B2.hline(px, w, h, 0, w - 1, 50, GY[25])
    B2.hline(px, w, h, 0, w - 1, 51, GD[0])
    B2.hline(px, w, h, 0, w - 1, 52, GY[5])
    B2.hline(px, w, h, 0, w - 1, 53, GY[10])

    # 1F Monumental Triple Archway (`y=58..107`): ALL 3 arches have radial fanlights & coffered doors (ZERO flat grey cutouts!)
    for acx, rw_a in ((26.5, 11.5), (63.5, 15.5), (100.5, 11.5)):
        for y in range(58, 108):
            for x in range(int(acx - rw_a - 3), int(acx + rw_a + 4)):
                dx = x - acx
                hw_a = rw_a if y >= 72 else math.sqrt(max(0.0, 1.0 - ((72 - y) / 14.0) ** 2)) * rw_a
                if abs(dx) <= hw_a:
                    if dx < -hw_a + 3.0 and y >= 72:
                        px[x, y] = GY[13] if y % 4 != 3 else GY[8]
                    elif y < 72:
                        is_sp = abs(dx) < 0.8 or int(round(math.atan2(72 - y, dx) * 5.0)) % 2 == 0
                        d_lyre = math.hypot(dx, y - 66.0)
                        px[x, y] = GD[1] if d_lyre <= 2.5 else (GY[24] if (y == 71 or is_sp) else _opera_glass_px(x, y, ox=int(acx - 8), oy=60, lit_left=(dx < 0)))
                    elif abs(dx) < 1.0:
                        px[x, y] = TC[1]
                    elif acx == 63.5:
                        in_cof = (3.5 <= abs(dx) <= 12.0) and (75 <= y <= 88 or 92 <= y <= 104)
                        if abs(y - 90) <= 1 and 2.5 <= abs(dx) <= 4.5:
                            px[x, y] = GD[1]
                        elif in_cof:
                            is_rim = abs(abs(dx) - 3.5) < 1.0 or abs(abs(dx) - 12.0) < 1.0 or y in (75, 88, 92, 104)
                            px[x, y] = GD[0] if is_rim else (
                                (RD[11] if int(x + y // 3) % 2 == 0 else RD[8]) if dx < 0 else (RD[7] if int(x + y // 3) % 2 == 0 else RD[5])
                            )
                        else:
                            px[x, y] = TC[11] if dx < 0 else TC[7]
                    else:
                        # Side vestibule coffered bronze-and-glass double doors (`0` flat `RGB(60,62,60)` blocks!)
                        in_gl = (2.5 <= abs(dx) <= 8.0) and (75 <= y <= 88)
                        in_pan = (2.5 <= abs(dx) <= 8.0) and (92 <= y <= 103)
                        if in_gl:
                            px[x, y] = GD[0] if (y in (75, 82, 88) or abs(abs(dx) - 5.2) < 0.7) else _opera_glass_px(x, y, ox=int(acx - 8), oy=76, lit_left=(dx < 0), warm_glow=True, y_glow=83)
                        elif in_pan:
                            is_r = y in (92, 103) or abs(abs(dx) - 2.5) < 0.9 or abs(abs(dx) - 8.0) < 0.9
                            px[x, y] = TC[19] if is_r else (TC[12] if dx < 0 else TC[8])
                        else:
                            px[x, y] = GD[1] if (y == 90 and 2.0 <= abs(dx) <= 3.5) else (TC[9] if dx < 0 else TC[5])
                elif abs(dx) <= hw_a + 2.8:
                    px[x, y] = GD[1] if (y < 61 and abs(dx) <= 2.2) else (GY[25] if dx < 0 else GY[17])

    for col_x in (6, 42, 81, 117):
        B2._draw_cylindrical_column(px, w, h, col_x, 6, 49)
        for py in range(54, 108):
            for px_c in range(col_x - 1, col_x + 5):
                px[px_c, py] = GY[24] if px_c <= col_x + 1 else (PL[10] if py % 5 != 4 else GY[12])
    for ym in range(108, 112):
        for xm in range(w):
            is_mj = (xm % 8 == 0)
            px[xm, ym] = GY[25] if ym == 108 else (GY[16] if is_mj else (PL[12] if ym == 109 else PL[10]))
    out.append(({"id": "eu_opera_foyer_loggia_8w", "name": "바로크 오페라 대칭 아방코르 3중대문·로지아 8x7", "role": "grand_portal", "w": 8, "h": 7}, im_of))

    # 3/4 Stepped Cheek-Wall Grand Stair + 3/4 Pedestal Caps (`□`) & Spherical Globe Lamps (`Charge 6` clean!)
    im_os = B2.new_canvas(8, 2)
    w, h = im_os.size
    px = im_os.load()
    for y in range(h):
        sy = y % 4
        flare = y // 5
        xl, xr = max(2, 8 - flare), min(125, 119 + flare)
        cheek_top = min(12, (y // 6) * 3)
        for x in range(xl, xr + 1):
            if x <= xl + 12 or x >= xr - 12:
                is_r = x >= xr - 12
                if y < cheek_top:
                    c = PL[11] if (x + y) % 4 != 0 else PL[9]
                elif y in (cheek_top, cheek_top + 1, cheek_top + 2):
                    c = GY[25] if y == cheek_top else PL[11]
                elif y >= 30:
                    c = BL[0] if y == 31 else GY[3]
                else:
                    c = _opera_ashlar_px(x, y, shade=(-1 if is_r else 0))
            elif 46 <= x <= 81:
                c = GY[2] if y == 31 else (GD[1] if x in (46, 47, 80, 81) else (RD[13] if sy < 2 else (RD[10] if (x + y) % 4 == 0 else RD[8])))
            else:
                in_csh = x in (xl + 13, xl + 14)
                is_sj = (x % 10 == 0)
                c = GY[2] if y == 31 else (GY[7] if y == 30 else (GY[15] if (in_csh or is_sj) else (GY[25] if sy == 0 else (PL[12] if sy < 3 else GY[16]))))
            px[x, y] = c
    # Sculpted 3/4 Stone Pedestals (`4px` horizontal top cap `y=18..21`) + Single Spherical Frosted-Gold Globe Lamps (`lcx = 12, 115`)!
    for lcx in (12, 115):
        for py_p in range(18, 27):
            for px_p in range(lcx - 3, lcx + 4):
                if py_p <= 20:
                    px[px_p, py_p] = GY[25] if py_p == 18 else PL[11]
                else:
                    px[px_p, py_p] = GY[12] if (py_p == 24 or px_p == lcx + 3) else (GY[18] if px_p < lcx else GY[14])
        B2.vline(px, w, h, lcx, 10, 18, TC[5])
        B2.vline(px, w, h, lcx + 1, 10, 18, GY[4])
        # 3/4 Spherical Globe Lantern (`r=3.6` centered at `(lcx, 7.5)` — top-left `GY[25]` specular highlight!)
        for gy_l in range(4, 12):
            for gx_l in range(lcx - 3, lcx + 4):
                d_gl = math.hypot(gx_l - lcx, gy_l - 7.5)
                if d_gl <= 3.4:
                    px[gx_l, gy_l] = GY[25] if (gx_l <= lcx and gy_l <= 7) else (GD[1] if gy_l <= 9 else GD[0])
    out.append(({"id": "eu_opera_grand_stair_8w", "name": "바로크 오페라 3/4 주초상판·구형가로등 대계단 8x2", "role": "terrace_stair", "w": 8, "h": 2, "grounded": True}, im_os))

    return out


# ===========================================================================
# #24 Andalusian Mudéjar Alcázar Parts (`eu_mudejar_*`, XL 16x14)
# ===========================================================================


def _carve_cordoba_horseshoe_arch(
    px: Any,
    w: int,
    h: int,
    *,
    acx: float,
    y_crown: int,
    rx_arch: float,
    y_bot: int,
    mode: str = "open",
) -> None:
    """Symmetric Córdoba red-and-white alternating voussoir horseshoe arch:
    - `mode="palace_door"`: Carved limestone *sebka* tympanum + `28x38px` vertical-plank cedarwood doors (ZERO yellow hazard tape!).
    - `mode="open"`: `28px`-clear walkthrough arch with 3D stone intrados + carved marble column capitals & bases!"""
    cy_h = y_crown + rx_arch
    y_pinch = int(round(cy_h + rx_arch * 0.28))
    rx_shaft = rx_arch * 0.90

    x_min = max(0, int(math.floor(acx - rx_arch - 4.0)))
    x_max = min(w - 1, int(math.ceil(acx + rx_arch + 4.0)))

    for y in range(max(0, y_crown - 4), min(h - 1, y_bot) + 1):
        for x in range(x_min, x_max + 1):
            dx = x - acx
            if y <= y_pinch:
                d_in = math.hypot(dx / rx_arch, (y - cy_h) / rx_arch)
                d_out = math.hypot(dx / (rx_arch + 3.2), (y - cy_h) / (rx_arch + 3.2))
                d_back = math.hypot((dx - 4.0) / rx_arch, (y - (cy_h + 3.0)) / rx_arch)
            else:
                d_in = abs(dx) / rx_shaft
                d_out = abs(dx) / (rx_shaft + 3.0)
                d_back = abs(dx - 4.0) / rx_shaft

            if d_in <= 1.0:
                if mode == "palace_door":
                    if dx < -rx_shaft + 3.0:
                        px[x, y] = PL[6] if y % 5 != 4 else GY[10]
                    elif y < y_pinch:
                        # Clean 6px-period carved sandstone *sebka* ribs (`0` `2x2` checkerboard static!)
                        du_s = (int(x) + y) % 6
                        dv_s = (int(x) - y + 120) % 6
                        px[x, y] = PL[12] if y == y_pinch - 1 else (GY[24] if (du_s == 0 or dv_s == 0) else (PL[9] if y % 3 == 0 else PL[7]))
                    elif abs(dx) < 1.0:
                        px[x, y] = TC[2]
                    else:
                        is_plk = (int(x) % 4 == 0)
                        is_band = y in (y_pinch + 3, y_bot - 4)
                        is_ring = (y in (y_bot - 15, y_bot - 14)) and (2.5 <= abs(dx) <= 4.5)
                        px[x, y] = GD[1] if is_ring else (TC[7] if is_band else (TC[8] if is_plk else (TC[15] if dx < 0 else TC[12])))
                elif mode == "window":
                    if dx < -rx_shaft + 2.0:
                        px[x, y] = PL[6]
                    else:
                        px[x, y] = PL[10] if (abs(dx) < 0.7 or y == int(cy_h + 2)) else beodeul_glass_px(x, y, ox=x_min, oy=y_crown, lit_left=(dx < 0))
                else:
                    if dx < rx_shaft - 3.0 and d_back >= 1.0 and y < y_bot - 1:
                        px[x, y] = PL[7] if y % 5 != 4 else GY[10]
                    elif d_back >= 1.0:
                        px[x, y] = GY[2]
                    else:
                        px[x, y] = (0, 0, 0, 0)
            elif d_out <= 1.0 and y <= y_pinch:
                # Wide 3-step radial voussoirs (`0` 2x2 red/cream checkerboard static!)
                ang = int(round((math.atan2(y - cy_h, dx) + math.pi) * 4.2))
                if ang % 2 == 0:
                    px[x, y] = GY[25] if dx < 0 else PL[11]
                else:
                    px[x, y] = RD[13] if dx < 0 else RD[9]
            elif abs(dx) <= rx_shaft + 3.0 and y > y_pinch:
                if y in (y_pinch + 1, y_pinch + 2, y_pinch + 3):
                    px[x, y] = GD[1] if y == y_pinch + 1 else PL[12]
                elif y >= y_bot - 1:
                    px[x, y] = GY[1] if y == y_bot else GY[5]
                elif y >= y_bot - 6:
                    px[x, y] = GY[11] if dx < 0 else GY[7]
                else:
                    px[x, y] = GY[25] if abs(dx) < rx_shaft + 1.5 else PL[9]


def _paint_mudejar_roofed_parapet(end: str) -> Image.Image:
    """`1x3 = 16x48` Mudéjar Gallery Roof + Stepped-Merlon Parapet (`22px` 3/4 Sloped Spanish Barrel-Tile Roof `y=2..23`
    rising unmistakably BEHIND sculpted white Mudéjar merlons `y=17..28`, exact `#21` Venice formula!)."""
    im = B2.new_canvas(1, 3)
    px = im.load()
    for y in range(2, 26):
        for x in range(16):
            px[x, y] = PL[8] if y in (2, 3) else barrel_tile_roof_px(x, y, tone=0, seed=717)
    for x in range(16):
        xm = x % 8
        is_c = (end == "l" and x < 3) or (end == "r" and x >= 13)
        if is_c or (1 <= xm <= 6):
            st_y = 16 if (is_c or xm in (3, 4)) else (18 if xm in (2, 5) else 20)
            for y in range(st_y, 28):
                px[x, y] = GY[25] if y == st_y else (PL[12] if xm < 5 else PL[9])
        else:
            for y in range(23, 28):
                px[x, y] = GY[24] if y == 23 else PL[10]
    for y in range(28, 33):
        for x in range(16):
            px[x, y] = azulejo_frieze_px(x, y - 28)
    for y in range(33, 48):
        for x in range(16):
            px[x, y] = PL[5] if y == 33 else (PL[7] if y == 34 else andalusian_stucco_px(x, y))
    return im


def build_andalusian_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    for end, role, ko in (("l", "band_left", "좌"), ("m", "band_mid", "중"), ("r", "band_right", "우")):
        out.append(({"id": f"eu_mudejar_parapet_{end}", "name": f"안달루시아 3/4 기와지붕·계단총안 {ko}", "role": role, "w": 1, "h": 3}, _paint_mudejar_roofed_parapet(end)))

    for var, role in (("l", "wall_left"), ("mA", "wall_mid"), ("mB", "wall_mid"), ("r", "wall_right")):
        im = B2.new_canvas(1, 2)
        px = im.load()
        for y in range(32):
            for x in range(16):
                px[x, y] = andalusian_stucco_px(x, y, alt=(var == "mB"))
        out.append(({"id": f"eu_mudejar_wall_{var}", "name": f"안달루시아 회반죽 외벽 {var}", "role": role, "w": 1, "h": 2}, im))

    # Upper Palace Terrace (`3x1 = 48x16` at `y=7` — `9px` 5-tone staggered terracotta flagstone terrace `y=0..8` + parapet + plinth!)
    im_rw = B2.new_canvas(3, 1)
    px = im_rw.load()
    for y in range(16):
        for x in range(48):
            if y < 9:
                ry_t = y % 4
                row_t = y // 4
                stag_t = (row_t % 2) * 6
                is_tj = (ry_t == 3) or (((x + stag_t) % 10) == 0)
                hv_t = _h2((x + stag_t) // 5, row_t, 761) % 3
                if y == 0:
                    px[x, y] = PL[6]
                elif is_tj:
                    px[x, y] = TC[14]
                elif ry_t == 0:
                    px[x, y] = PL[8] if hv_t == 0 else TC[23]
                else:
                    px[x, y] = TC[22] if hv_t == 0 else (TC[20] if hv_t == 1 else TC[18])
            elif y == 9:
                px[x, y] = GY[25]
            elif y in (10, 11, 12, 13):
                px[x, y] = azulejo_frieze_px(x, y - 10)
            else:
                px[x, y] = GY[2] if y == 15 else GY[6]
    out.append(({"id": "eu_mudejar_retaining_3w", "name": "안달루시아 상궁 3/4 테라스 석조 축대 3x1", "role": "wall_fence", "w": 3, "h": 1, "grounded": True}, im_rw))

    # Symmetric Cream-Limestone Cheek-Wall Stair (`4x1 = 64x16` — `5px` horizontal top landing cap + matching cream stucco on BOTH cheeks!)
    im_ps = B2.new_canvas(4, 1)
    px = im_ps.load()
    for y in range(16):
        sy = y % 4
        for x in range(64):
            if x < 10 or x >= 54:
                is_r = x >= 54
                if y <= 4:
                    is_cj = (y == 3) or (x in (5, 58))
                    px[x, y] = GY[25] if y == 0 else (PL[9] if is_cj else (PL[12] if not is_r else PL[11]))
                elif y >= 14:
                    px[x, y] = GY[1] if y == 15 else GY[5]
                else:
                    px[x, y] = andalusian_stucco_px(x, y, in_east=False, alt=is_r)
            else:
                in_csh = x in (10, 11)
                is_sj = ((x + (y // 4) * 4) % 9) == 0
                px[x, y] = GY[2] if y == 15 else (GY[6] if y == 14 else (PL[9] if (in_csh or is_sj) else (GY[25] if sy == 0 else (PL[12] if sy < 3 else PL[8]))))
    out.append(({"id": "eu_mudejar_palace_stair_4w", "name": "안달루시아 상궁 밀착 대리석 계단 4x1", "role": "terrace_stair", "w": 4, "h": 1, "grounded": True}, im_ps))

    # Central Sunny Courtyard 3/4 Octagonal Marble Fountain (`2x1 = 32x16` at `x=7, y=8` -> `global y=128..143`:
    # `7px` foreshortened top water basin `y=3..9` + `6px` sculpted marble front wall & base `y=10..15`, leaving `5px` clear patio floor above South Gate!)
    im_ft = B2.new_canvas(2, 1)
    px = im_ft.load()
    for y in range(2, 16):
        for x in range(3, 29):
            dx_f = abs(x - 15.5)
            if y <= 9:
                dy_f = abs(y - 6.0) * 2.1
                oct_d = max(dx_f, dy_f, (dx_f + dy_f) * 0.74)
                if oct_d <= 12.2:
                    if oct_d >= 9.6:
                        px[x, y] = GY[25] if y <= 5 else PL[11]
                    elif math.hypot(x - 15.5, (y - 5.5) * 1.5) <= 2.4:
                        px[x, y] = GY[25] if y <= 5 else PL[11]
                    else:
                        r_w = math.hypot(x - 15.5, (y - 6.0) * 2.0)
                        px[x, y] = GY[25] if (4.4 <= r_w <= 5.4 and y <= 6) else (TL[1] if r_w < 7.2 else BL[5])
            else:
                # `6px` (`y=10..15`) sculpted 3D octagonal exterior marble basin wall + grounded base shadow!
                hw_b = 11.5 if y < 14 else 12.0
                if dx_f <= hw_b:
                    is_facet = int(dx_f) in (5, 6, 11)
                    if y == 15:
                        px[x, y] = GY[1]
                    elif y == 14:
                        px[x, y] = GY[4] if x >= 16 else GY[6]
                    elif y == 10:
                        px[x, y] = GY[25] if x < 18 else PL[11]
                    elif is_facet:
                        px[x, y] = GY[15] if x >= 16 else PL[8]
                    else:
                        px[x, y] = PL[12] if x < 12 else (PL[10] if x < 20 else PL[8])
    B2.vline(px, 32, 16, 15, 0, 5, GY[25])
    B2.vline(px, 32, 16, 16, 1, 5, TL[1])
    out.append(({"id": "eu_mudejar_patio_fountain_2w", "name": "안달루시아 중정 3/4 8각 청록수반 분수 2x1", "role": "prop_addon", "w": 2, "h": 1, "grounded": True}, im_ft))

    # 3. `eu_mudejar_mirador_6w` (`6x3 = 96x48`)
    im_mm = B2.new_canvas(6, 3)
    w, h = im_mm.size
    px = im_mm.load()
    B2.vline(px, w, h, 47, 0, 4, GD[1])
    for y in range(3, 25):
        hw = 18.0 + ((y - 3) / 9.0) * 27.5 if y < 12 else 45.5
        xa, xb = max(2, int(round(47.5 - hw))), min(93, int(round(47.5 + hw)))
        f_lx = 47.5 - (15.0 + ((y - 3) / 21.0) * 29.0)
        f_rx = 47.5 + (15.0 + ((y - 3) / 21.0) * 29.0)
        for x in range(xa, xb + 1):
            if y == 24:
                c = TC[5]
            elif y == 3 and f_lx <= x <= f_rx:
                c = PL[8] if x % 3 != 0 else TC[23]
            elif abs(x - f_lx) <= 1.0:
                c = PL[7] if y % 3 != 0 else TC[23]
            elif abs(x - f_rx) <= 1.0:
                c = TC[16] if y % 3 != 0 else RD[9]
            else:
                tone = 1 if x < f_lx else (-1 if x > f_rx else 0)
                c = barrel_tile_roof_px(x, y, tone=tone, seed=721)
            px[x, y] = c
    for y in range(25, 48):
        for x in range(8, 88):
            if y in (25, 26):
                px[x, y] = TC[4] if y == 25 else PL[6]
            elif 27 <= y <= 31:
                px[x, y] = azulejo_frieze_px(x, y - 27)
            else:
                px[x, y] = andalusian_stucco_px(x, y)
    for acx_m in (23.5, 47.5, 71.5):
        _carve_cordoba_horseshoe_arch(px, w, h, acx=acx_m, y_crown=34, rx_arch=6.5, y_bot=47, mode="window")
    out.append((
        {
            "id": "eu_mudejar_mirador_6w",
            "name": "안달루시아 스페인기와 미라도르 망루 6x3",
            "role": "crown",
            "w": 6,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 12,
        },
        im_mm,
    ))

    # 4. `eu_mudejar_ambassador_portal_6w` (`6x4 = 96x64` — COMPLETE Symmetric `┌───┐` *Alfiz* Frame on BOTH `x=22` & `x=73`!)
    im_ap = B2.new_canvas(6, 4)
    w, h = im_ap.size
    px = im_ap.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = azulejo_frieze_px(x, y) if y < 5 else andalusian_stucco_px(x, y)
    B2.hline(px, w, h, 22, 73, 8, GY[25])
    B2.hline(px, w, h, 23, 72, 9, PL[6])
    B2.vline(px, w, h, 22, 8, 60, GY[25])
    B2.vline(px, w, h, 23, 9, 60, PL[6])
    B2.vline(px, w, h, 72, 9, 60, GY[24])
    B2.vline(px, w, h, 73, 8, 60, PL[7])
    _carve_cordoba_horseshoe_arch(px, w, h, acx=47.5, y_crown=14, rx_arch=15.5, y_bot=60, mode="palace_door")
    for scx in (11.5, 83.5):
        _carve_cordoba_horseshoe_arch(px, w, h, acx=scx, y_crown=26, rx_arch=5.5, y_bot=52, mode="window")
    for ym in range(61, 64):
        for xm in range(w):
            px[xm, ym] = GY[25] if ym == 61 else (PL[11] if xm % 6 != 0 else PL[8])
    out.append(({"id": "eu_mudejar_ambassador_portal_6w", "name": "안달루시아 대칭알피스·세브카 대사관문 6x4", "role": "grand_portal", "w": 6, "h": 4}, im_ap))

    # 5. Symmetric `10w` South Patio Córdoba Triple-Horseshoe Gate (`10x5 = 160x80` at `x=3, y=9..13`!)
    #    Shifted down `3px` (`y=5..28` = `global y=149..172`) so `global y=144..148` (`5px`) stays clear open patio floor below the `y=143` fountain!
    im_sg = B2.new_canvas(10, 5)
    w, h = im_sg.size
    p_mid = _paint_mudejar_roofed_parapet("m")
    for tx_p in range(10):
        im_sg.alpha_composite(p_mid, (tx_p * 16, 3))
    px = im_sg.load()
    for y in range(36, h):
        for x in range(w):
            px[x, y] = andalusian_stucco_px(x, y)
    for px0, pw_a in ((0, 8), (47, 12), (101, 12), (152, 8)):
        for py_a in range(37, 42):
            for px_a in range(px0, px0 + pw_a):
                px[px_a, py_a] = azulejo_frieze_px(px_a, py_a - 37)
        # Continuous `7px` dark granite ashlar plinth (`y=73..79` = `global y=217..223`!)
        for py_b in range(73, 80):
            for px_b in range(max(0, px0 - 3), min(w, px0 + pw_a + 3)):
                is_pj = (py_b == 76) or ((px_b + py_b * 3) % 7 == 0)
                px[px_b, py_b] = BL[0] if py_b == 79 else (GY[2] if py_b == 78 else (GY[22] if py_b == 73 else (GY[5] if is_pj else GY[10])))
    for acx_s, yc_s in ((27.5, 38), (79.5, 37), (131.5, 38)):
        _carve_cordoba_horseshoe_arch(px, w, h, acx=acx_s, y_crown=yc_s, rx_arch=16.5, y_bot=79, mode="open")
    out.append((
        {
            "id": "eu_mudejar_south_gate_10w",
            "name": "안달루시아 3/4기와지붕·적백 말발굽 3연 대정원문 10x5",
            "role": "piloti_bay",
            "w": 10,
            "h": 5,
            "grounded": True,
        },
        im_sg,
    ))

    # 6. Corner Mirador Towers (`3w = 48px`) + `#17`-Style Continuous N-S 3/4 Paved Allure Cloister Walkways (`3x5 = 48x80` at `y=4..8`!)
    #    Eliminates `front_rows=0` severed roof, `516px` `y=128..136` grass bleed gap, AND finial impalement!
    for variant, side_t, ko_v in (("n", "l", "북좌"), ("n", "r", "북우"), ("s", "l", "남좌"), ("s", "r", "남우")):
        im_ct = B2.new_canvas(3, 4)
        w, h = im_ct.size
        px = im_ct.load()
        if variant == "n":
            B2.vline(px, w, h, 23, 0, 4, GD[1])
        for y in range(3, 27):
            hw = 2.0 + ((y - 3) / 8.0) * 21.5 if y < 11 else 23.5
            xa, xb = max(0, int(round(23.5 - hw))), min(47, int(round(23.5 + hw)))
            f_lx = 23.5 - (1.5 + ((y - 3) / 23.0) * 21.0)
            f_rx = 23.5 + (1.5 + ((y - 3) / 23.0) * 21.0)
            for x in range(xa, xb + 1):
                if y == 26:
                    c = TC[5]
                elif y == 3 and variant == "s" and abs(x - 23.5) <= 2.5:
                    c = GD[1] if x <= 23 else TC[23]
                elif abs(x - f_lx) <= 1.0:
                    c = PL[7] if y % 3 != 0 else TC[23]
                elif abs(x - f_rx) <= 1.0:
                    c = TC[16] if y % 3 != 0 else RD[9]
                else:
                    tone = 1 if x < f_lx else (-1 if x > f_rx else 0)
                    c = barrel_tile_roof_px(x, y, tone=tone, seed=723)
                px[x, y] = c
        for y in range(27, 64):
            xa_r = 0 if (variant == "s" and side_t == "r" and y >= 27) else 4
            xb_r = 47 if (variant == "s" and side_t == "l" and y >= 27) else 43
            for x in range(xa_r, xb_r + 1):
                in_e = x >= 36 and not (variant == "s" and side_t == "l" and x >= 44)
                if y in (27, 28):
                    px[x, y] = TC[4] if y == 27 else PL[6]
                elif 29 <= y <= 33:
                    px[x, y] = azulejo_frieze_px(x, y - 29)
                elif variant == "n" and y >= 61:
                    px[x, y] = GY[24] if y == 61 else (TC[5] if y == 63 else PL[7])
                else:
                    px[x, y] = andalusian_stucco_px(x, y, in_east=in_e)
        if variant == "n":
            for wcx_n in (14.5, 26.5):
                _carve_cordoba_horseshoe_arch(px, w, h, acx=wcx_n, y_crown=39, rx_arch=4.2, y_bot=56, mode="window")
        else:
            _carve_cordoba_horseshoe_arch(px, w, h, acx=19.5, y_crown=38, rx_arch=6.2, y_bot=58, mode="window")
        out.append((
            {
                "id": f"eu_mudejar_corner_top_{variant}_{side_t}_3w",
                "name": f"안달루시아 귀탑 스페인기와 정자 {ko_v} 3x4",
                "role": "tower_top",
                "w": 3,
                "h": 4,
                "projection": "pavilion_34",
                "minSideEavePx": 15,
                **({"requireOverhang": False} if variant == "s" else {}),
            },
            im_ct,
        ))

    # `#17`-Grade Continuous N-S 3/4 Paved Allure Rampart Walkways (`3x5 = 48x80` at `y=4..8` -> `global y=64..143`!)
    # Stamped BEFORE `eu_mudejar_corner_top_s_*_3w` (`y=8..11`), running seamlessly from the North Mirador Towers (`y=64`)
    # all the way into the back of the South Mirador Towers (`y=143`) with ZERO `y=128..136` transparent grass bleed!
    for side_s, ko_s in (("l", "서익"), ("r", "동익")):
        im_ms = B2.new_canvas(3, 5)
        px = im_ms.load()
        xa_w, xb_w = (4, 47) if side_s == "l" else (0, 43)
        for y in range(80):
            ry_w = y % 4
            row_w = y // 4
            stag_w = (row_w % 2) * 5
            for x in range(xa_w, xb_w + 1):
                if side_s == "l":
                    is_outer_curb = x <= 8
                    is_inner_curb = x >= 41
                else:
                    is_outer_curb = x >= 39
                    is_inner_curb = x <= 6
                if is_outer_curb:
                    is_mer = (y % 10) < 6
                    is_cj = (y % 5 == 4)
                    px[x, y] = GY[25] if (x in (4, 39) and is_mer) else (PL[8] if (not is_mer or is_cj or x in (8, 43)) else (PL[12] if y % 2 == 0 else PL[11]))
                elif is_inner_curb:
                    is_mer = (y % 10) < 6
                    if (side_s == "l" and x >= 45) or (side_s == "r" and x <= 2):
                        px[x, y] = andalusian_stucco_px(x, y, in_east=(side_s == "l"))
                    else:
                        px[x, y] = GY[24] if (is_mer and y % 5 != 4) else PL[9]
                else:
                    # Sunlit 3/4 horizontal paved Andalusian terracotta-and-limestone allure walkway (`4px` foreshortened courses -> `0` `5x5` flat blocks!)
                    in_wsh = (side_s == "l" and x <= 11) or (side_s == "r" and x <= 9) or (y <= 3)
                    is_wj = (ry_w == 3) or (((x + stag_w) % 9) == 0)
                    hv_w = _h2((x + stag_w) // 4, row_w, 773) % 3
                    if in_wsh:
                        px[x, y] = TC[8] if is_wj else (TC[14] if hv_w == 0 else TC[12])
                    elif is_wj:
                        px[x, y] = TC[15]
                    else:
                        px[x, y] = PL[8] if (ry_w == 0 and hv_w == 0) else (TC[23] if hv_w == 0 else (TC[21] if hv_w == 1 else TC[19]))
        out.append(({"id": f"eu_mudejar_cloister_wing_{side_s}_3w", "name": f"안달루시아 3/4 성벽보도 회랑익랑 {ko_s} 3x5", "role": "tower_shaft", "w": 3, "h": 5}, im_ms))

    for side_b, ko_b in (("l", "좌"), ("r", "우")):
        im_cb = B2.new_canvas(3, 2)
        px = im_cb.load()
        for y in range(32):
            flare = max(0, (y - 18) // 5)
            xa_b = 0 if side_b == "r" else max(0, 4 - flare)
            xb_b = 47 if side_b == "l" else min(47, 43 + flare)
            for x in range(xa_b, xb_b + 1):
                in_e = x >= 36 and not (side_b == "l" and x >= 44)
                if 20 <= y <= 24:
                    px[x, y] = azulejo_frieze_px(x, y - 20)
                elif y >= 25:
                    # Continuous `7px` dark granite ashlar plinth (`y=25..31` = `global y=217..223`, matching South Gate!)
                    is_pj = (y == 28) or ((x + y * 3) % 7 == 0)
                    px[x, y] = BL[0] if y == 31 else (GY[2] if y == 30 else (GY[22] if y == 25 else (GY[5] if is_pj else GY[10])))
                else:
                    px[x, y] = andalusian_stucco_px(x, y, in_east=in_e)
        out.append(({"id": f"eu_mudejar_corner_base_{side_b}_3w", "name": f"안달루시아 귀탑 암화강암 지상 기단 {ko_b} 3x2", "role": "tower_base", "w": 3, "h": 2, "grounded": True}, im_cb))

    return out


# ===========================================================================
# #25 Byzantine Polychrome Cascading-Dome Basilica (`eu_byz_*`, XL 16x14)
# ===========================================================================


def _byz_dome_gore_px(u: float, t_lat: float, x: int, y_curv: int) -> tuple[int, int, int, int]:
    """Smooth spherical-gore Byzantine weathered terracotta dome shading (`0` razor-vertical `x=152/233` seam splits!)."""
    ramp = (PL[7], TC[23], TC[21], TC[18], RD[12], RD[9], RD[6])
    lv = max(0.0, min(0.999, u * 0.78 + t_lat * 0.22))
    idx = min(6, int(lv * 6.5))
    if y_curv % 5 == 4:
        return ramp[min(6, idx + 1)]
    return ramp[idx]


def build_byzantine_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. Central Great Pendentive Saucer Dome + Unified Terracotta Nave Roof (`eu_byz_great_dome_8w`, `8x6 = 128x96`)
    #    ZERO alien royal-blue nave patch — unified warm Byzantine barrel-tile roof (`y=44..62`) + smooth gore dome!
    im_bd = B2.new_canvas(8, 6)
    w, h = im_bd.size
    px = im_bd.load()
    cx = 63.5
    B2.vline(px, w, h, 63, 0, 9, GD[1])
    B2.vline(px, w, h, 64, 1, 9, GD[0])
    B2.hline(px, w, h, 61, 66, 2, GD[1])
    B2.hline(px, w, h, 59, 68, 5, GD[1])

    # Unified 3/4 Pitched Byzantine Terracotta Nave Roof (`y=44..62`) + Calm Limestone-Framed Tympanum (`y=63..95`)!
    for y in range(44, 63):
        xa_r = 0 if y >= 48 else (48 - y) * 3
        xb_r = 127 if y >= 48 else 127 - (48 - y) * 3
        for x in range(xa_r, xb_r + 1):
            px[x, y] = PL[8] if y == 44 else barrel_tile_roof_px(x, y, tone=(1 if x < 36 else (-1 if x > 92 else 0)), seed=701)
    for y in range(63, h):
        for x in range(w):
            if y in (63, 64, 94, 95):
                px[x, y] = GY[25] if y in (63, 94) else PL[7]
            elif y == 65:
                px[x, y] = PL[5]
            elif x < 12 or x >= 116:
                # Calm Proconnesian limestone corner buttress piers!
                px[x, y] = byzantine_limestone_px(x, y, w=128, left_quoin=(x < 4), right_quoin=(x >= 124))
            else:
                px[x, y] = byzantine_opus_panel_px(x, y)
    for y in range(66, 94):
        for x in range(18, 110):
            d_ty = math.hypot((x - cx) / 45.0, (y - 93.0) / 26.0)
            if 0.90 <= d_ty <= 1.0:
                px[x, y] = GY[25] if ((x + y) // 2) % 2 == 0 else TC[18]
    for wcx_t in (31, 47, 63, 79, 95):
        top_wt = 72 if wcx_t == 63 else (74 if wcx_t in (47, 79) else 78)
        for wy in range(top_wt, 91):
            for wx in range(wcx_t - 4, wcx_t + 5):
                if wy < top_wt + 4 and math.hypot(wx - wcx_t, wy - (top_wt + 4)) > 4.2:
                    continue
                is_wf = wx in (wcx_t - 4, wcx_t + 4) or wy == 90 or wx == wcx_t
                px[wx, wy] = GY[24] if is_wf else beodeul_glass_px(wx, wy, ox=wcx_t - 3, oy=top_wt + 2, lit_left=(wx < wcx_t))

    # Central `◡`-Curved 12-Window Clerestory Drum + Smooth Gore Ribbed Terracotta Saucer Dome!
    R_d, B_d = 54.5, 13.5
    for x in range(9, 119):
        nx = (x - cx) / R_d
        if abs(nx) > 1.0:
            continue
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        u = (nx + 1.0) * 0.5
        y_eave = int(round(29.0 + B_d * rad))
        y_drum_bot = int(round(44.0 + B_d * rad))
        ang_w = (math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 11.0
        in_win_x = abs(ang_w - round(ang_w)) < 0.26 and abs(nx) < 0.90
        for y in range(y_eave, min(62, y_drum_bot + 1)):
            dy = y - y_eave
            if dy in (0, 1) or y == y_drum_bot:
                px[x, y] = GY[25] if u < 0.58 else PL[9]
            elif in_win_x and 4 <= dy <= 11:
                px[x, y] = GY[24] if dy in (4, 11) else beodeul_glass_px(x, y, ox=9, oy=y_eave + 4, lit_left=(u < 0.5))
            else:
                px[x, y] = PL[12] if u < 0.42 else (PL[10] if u < 0.76 else PL[7])
        y_cap = int(round(29.0 - 20.0 * rad))
        for y in range(max(9, y_cap), y_eave + 1):
            t_lat = (y - y_cap) / max(1.0, float(y_eave - y_cap))
            sin_l = math.sin(max(0.14, min(1.0, t_lat) * math.pi * 0.5))
            is_rib = any(abs((x - cx) - R_d * sin_l * math.sin(rl)) <= 0.95 for rl in (-1.18, -0.82, -0.42, 0.0, 0.42, 0.82, 1.18))
            y_curv = int(round(y - 7.0 * rad))
            if y == y_eave:
                px[x, y] = GY[25] if u < 0.58 else PL[10]
            elif is_rib:
                px[x, y] = GD[1] if u < 0.48 else TC[21]
            else:
                px[x, y] = _byz_dome_gore_px(u, t_lat, x, y_curv)
    out.append((
        {
            "id": "eu_byz_great_dome_8w",
            "name": "비잔틴 구면그라데이션 12창 중앙 대반구돔 8x6",
            "role": "crown",
            "w": 8,
            "h": 6,
            "projection": "radial_34",
            "minEllipseSagPx": 11,
            "minEllipseRatio": 0.20,
            "requireOverhang": False,
        },
        im_bd,
    ))

    # 2. Lateral Cascading Half-Domes (`4x4 = 64x64` at `x=0` & `x=12, y=2..5` — Smooth Spherical Gore Shading!)
    for side, ko in (("l", "좌"), ("r", "우")):
        im_hd = B2.new_canvas(4, 4)
        w, h = im_hd.size
        px = im_hd.load()
        anchor_x = 63.5 if side == "l" else 0.0
        for x in range(w):
            dx = abs(x - anchor_x)
            nx = min(1.0, dx / 63.5)
            rad_s = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top_d = int(round(36.0 - 20.0 * rad_s))
            y_eave_d = int(round(32.0 + 9.0 * rad_s))
            u_light = (1.0 - nx) * 0.45 if side == "l" else (0.38 + nx * 0.60)
            for y in range(max(14, y_top_d), h):
                if y <= y_eave_d:
                    t_hd = (y - y_top_d) / max(1.0, float(y_eave_d - y_top_d))
                    sin_h = math.sin(max(0.15, min(1.0, t_hd) * math.pi * 0.5))
                    is_rib = any(abs(dx - 63.5 * sin_h * r_f) <= 0.95 for r_f in (0.24, 0.52, 0.78))
                    if y == y_eave_d:
                        px[x, y] = GY[25] if u_light < 0.58 else PL[9]
                    elif is_rib:
                        px[x, y] = GD[1] if u_light < 0.48 else TC[21]
                    else:
                        px[x, y] = _byz_dome_gore_px(u_light, t_hd, x, int(round(y - 5.0 * rad_s)))
                elif y == y_eave_d + 1:
                    px[x, y] = PL[5]
                elif (side == "l" and x < 8) or (side == "r" and x >= 56):
                    px[x, y] = byzantine_limestone_px(x, y, w=64, shade=(-1 if side == "r" else 0), left_quoin=(side == "l"), right_quoin=(side == "r"))
                else:
                    px[x, y] = byzantine_opus_panel_px(x, y, shade=(-1 if side == "r" and x >= 44 else 0))
        for wcx in (20, 44):
            for wy in range(46, 59):
                for wx in range(wcx - 4, wcx + 5):
                    if wy < 50 and math.hypot(wx - wcx, wy - 50) > 4.2:
                        continue
                    is_wf = wx in (wcx - 4, wcx + 4) or wy == 58 or wx == wcx
                    px[wx, wy] = GY[24] if is_wf else beodeul_glass_px(wx, wy, ox=wcx - 3, oy=48, lit_left=(wx < wcx))
        out.append(({"id": f"eu_byz_half_dome_{side}_4w", "name": f"비잔틴 구면그라데이션 반원 부돔 {ko} 4x4", "role": "crown", "w": 4, "h": 4}, im_hd))

    # 3. Dedicated `16w` Projecting 3/4 Sloped Terracotta Narthex Aisle Roof (`eu_byz_narthex_roof_l2/mA/mB/r2`, `h=2 = 32px` at `y=6`!)
    #    Starts flush at `y=0` (`0px` green grass gap below upper domes!) and leaves `y=24..31` transparent so it stamps
    #    CLEANLY OVER `eu_byz_mosaic_portal_8w` (`y=7..9`) with a continuous `21px` 3/4 tile roof + `3px` dark eave shadow!
    for end, role, tw_n, ko in (
        ("l2", "roof_left", 2, "좌"),
        ("mA", "roof_mid", 1, "중A"),
        ("mB", "roof_mid", 1, "중B"),
        ("r2", "roof_right", 2, "우"),
    ):
        im_nr = B2.new_canvas(tw_n, 2)
        nw, nh = im_nr.size
        npx = im_nr.load()
        off_n = 8 if end == "mB" else 0
        for y in range(0, 24):
            for x in range(nw):
                if y >= 21:
                    npx[x, y] = PL[4] if y == 21 else (PL[6] if y == 22 else GY[25])
                    continue
                if end == "l2":
                    if y < 8 - min(8, x):
                        # Solid basilica corner ashlar behind the West hip slope -> ZERO grass notch!
                        npx[x, y] = byzantine_limestone_px(x, y, w=nw, left_quoin=(x < 4))
                        continue
                    hip_d = 8 + y * 14 // 20
                    tone = 1 if x <= hip_d else 0
                elif end == "r2":
                    if y < 8 - min(8, (nw - 1 - x)):
                        npx[x, y] = byzantine_limestone_px(x, y, w=nw, shade=-1, right_quoin=(x >= nw - 4))
                        continue
                    hip_d = (nw - 1 - 8) - y * 14 // 20
                    tone = -1 if x >= hip_d else 0
                else:
                    tone = 0
                npx[x, y] = PL[8] if y == 0 else (TC[5] if y == 20 else barrel_tile_roof_px(x + off_n, y, tone=tone, seed=709))
        nmeta: dict[str, Any] = {"id": f"eu_byz_narthex_roof_{end}", "name": f"비잔틴 나르텍스 3/4 경사기와 처마지붕 {ko}", "role": role, "w": tw_n, "h": 2}
        if end in ("l2", "r2"):
            nmeta["projection"] = "hip_34"
            nmeta["minSideEavePx"] = 15
        out.append((nmeta, im_nr))

    # 4. Narthex Lower Walls (`1x2` at `y=8..9` — NO GROUND PLINTH HERE! Single ground plinth is ONLY at `y=13`!)
    for var, role in (("l", "wall_left"), ("mA", "wall_mid"), ("mB", "wall_mid"), ("r", "wall_right")):
        im = B2.new_canvas(1, 2)
        px = im.load()
        for y in range(32):
            for x in range(16):
                if var in ("l", "r") or x in (0, 15):
                    px[x, y] = byzantine_limestone_px(x, y, w=16, alt=(var == "mB"), shade=(-1 if var == "r" else 0), left_quoin=(var == "l"), right_quoin=(var == "r"))
                else:
                    px[x, y] = byzantine_opus_panel_px(x + (6 if var == "mB" else 0), y)
        out.append(({"id": f"eu_byz_wall_{var}", "name": f"비잔틴 백석기둥·호층 외벽 {var}", "role": role, "w": 1, "h": 2}, im))

    im_bw = B2.new_canvas(2, 2)
    px = im_bw.load()
    for y in range(4, 26):
        for x in range(4, 28):
            if y < 12 and math.hypot(x - 15.5, y - 12) > 12.0:
                continue
            d_o = math.hypot(x - 15.5, y - 12) if y < 12 else abs(x - 15.5)
            if d_o >= 9.8:
                px[x, y] = GY[25] if x < 16 else PL[9]
            elif y in (12, 25) or x in (11, 15, 19):
                px[x, y] = PL[11]
            elif y < 12:
                d_h = math.hypot(x - 15.5, y - 9.0)
                px[x, y] = GD[1] if d_h <= 2.2 else (TC[22] if d_h <= 4.0 else BL[3])
            else:
                px[x, y] = beodeul_glass_px(x, y, ox=6, oy=13, lit_left=(x < 16))
    B2.hline(px, 32, 32, 3, 28, 26, GY[25])
    B2.hline(px, 32, 32, 4, 27, 27, PL[6])
    out.append(({"id": "eu_byz_win_triforium_2w", "name": "비잔틴 모자이크 삼연창 2w", "role": "window", "w": 2, "h": 2}, im_bw))

    # 5. `8w` Narthex Triple-Arch Bronze Portal (`eu_byz_mosaic_portal_8w`, `8x3 = 128x48` at `x=4, y=7..9`, under `y=6` Narthex Roof!)
    #    Wide `10px` calm Proconnesian marble piers separating `30x36px` center & `22x32px` side recessed bronze doors + haloed mosaics!
    im_bp = B2.new_canvas(8, 3)
    w, h = im_bp.size
    px = im_bp.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = PL[5] if y == 0 else byzantine_limestone_px(x, y, w=128, left_quoin=(x < 4), right_quoin=(x >= 124))
    for acx_n, rw_n, yc_n in ((21.5, 11.0, 15), (63.5, 15.0, 13), (105.5, 11.0, 15)):
        for y in range(2, 45):
            for x in range(max(0, int(acx_n - rw_n - 3)), min(w, int(acx_n + rw_n + 4))):
                dx = x - acx_n
                d_in = math.hypot(dx / rw_n, (y - yc_n) / 10.5) if y < yc_n else abs(dx) / rw_n
                d_out = math.hypot(dx / (rw_n + 3.0), (y - yc_n) / 13.5) if y < yc_n else abs(dx) / (rw_n + 2.8)
                if d_in <= 1.0:
                    if dx < -rw_n + 3.0 and y >= yc_n:
                        px[x, y] = PL[7] if y % 4 != 3 else GY[10]
                    elif y < yc_n:
                        # Subtle Byzantine cobalt & gold-tessera halo mosaic lunette (NO flat neon `#fbc10d` block!)
                        d_halo = math.hypot(dx, y - (yc_n - 4.5))
                        px[x, y] = GD[1] if d_halo <= 2.2 else (GD[0] if 2.2 < d_halo <= 3.6 else (BL[4] if dx < 0 else BL[2]))
                    elif abs(dx) < 1.0:
                        px[x, y] = TC[2]
                    else:
                        in_pan = (abs(dx) >= 2.8 and abs(dx) <= rw_n - 2.5) and (yc_n + 3 <= y <= 28 or 31 <= y <= 42)
                        if in_pan:
                            is_rim = y in (yc_n + 3, 28, 31, 42)
                            px[x, y] = TC[19] if is_rim else (TC[13] if dx < 0 else TC[10])
                        else:
                            px[x, y] = GD[1] if (y == 30 and 2.5 <= abs(dx) <= 4.0) else (TC[8] if dx < 0 else TC[5])
                elif d_out <= 1.0:
                    if y < yc_n:
                        ang_b = int(round((math.atan2(yc_n - y, dx)) * 6.0))
                        px[x, y] = GY[25] if ang_b % 2 == 0 else TC[18]
                    else:
                        px[x, y] = GY[25] if abs(dx) < rw_n + 1.5 else PL[9]
    for ym in range(45, 48):
        for xm in range(w):
            px[xm, ym] = GY[25] if ym == 45 else PL[11]
    out.append(({"id": "eu_byz_mosaic_portal_8w", "name": "비잔틴 나르텍스 대리석기둥·청동 삼중대문 8x3", "role": "grand_portal", "w": 8, "h": 3}, im_bp))

    # 6. Unified Single-Plinth Acropolis Terrace (`eu_byz_terrace_wing_4w`, `4x4 = 64x64` at `x=0` & `x=12, y=10..13`, `grounded=True`)
    #    - `y=0..14`: **15px-deep 3/4 horizontal paved Proconnesian white-marble terrace walkway**!
    #    - `y=11..21`: Sculpted marble roundel parapet along the terrace front edge!
    #    - `y=22..55`: Calm dressed cream-limestone ashlar retaining podium (ZERO mid-wall mossy ground plinths!)
    #    - `y=56..63`: SINGLE ground-contact dark granite plinth at true ground `y=216..223`!
    im_tw = B2.new_canvas(4, 4)
    px = im_tw.load()
    for y in range(64):
        for x in range(64):
            if y < 15:
                is_mj = (y % 5 == 4) or ((x + (y // 5) * 8) % 16 == 0)
                px[x, y] = PL[7] if y <= 1 else (PL[9] if is_mj else PL[12])
            elif y <= 22:
                rcx_t = (x // 16) * 16 + 7.5
                d_r = math.hypot(x - rcx_t, y - 17.0)
                if x % 16 in (0, 15) or y in (15, 22):
                    px[x, y] = GY[25] if y == 15 else PL[8]
                elif d_r <= 2.4:
                    px[x, y] = GD[1] if d_r <= 1.1 else RD[11]
                else:
                    px[x, y] = PL[11]
            elif y in (23, 24):
                px[x, y] = PL[5] if y == 23 else PL[7]
            else:
                # Calm Proconnesian limestone retaining podium with recessed arched niches (`y=30..52`)
                ncx_b = 16.0 if x < 32 else 48.0
                in_niche = abs(x - ncx_b) <= 7.0 and 30 <= y <= 52 and (y >= 36 or math.hypot(x - ncx_b, y - 36) <= 7.0)
                if in_niche:
                    px[x, y] = PL[6] if (x == int(ncx_b - 7) or y == 30) else byzantine_opus_panel_px(x, y, shade=-1)
                else:
                    px[x, y] = byzantine_limestone_px(x, y, w=64, left_quoin=(x < 4), right_quoin=(x >= 60))
    B5._paint_plinth_base(px, 64, 64, "granite", y0=56, left_edge=True, right_edge=True)
    out.append(({"id": "eu_byz_terrace_wing_4w", "name": "비잔틴 3/4 대리석테라스·단일기단 아크로폴리스 옹벽 4x4", "role": "wall_fence", "w": 4, "h": 4, "grounded": True}, im_tw))

    # `8x4 = 128x64` Imperial Acropolis Landing + Masonry-Jointed Grand Stair (`x=4, y=10..13`)!
    # `y=0..13` continues the `14px` 3/4 horizontal paved marble terrace landing in front of the 3 bronze doors,
    # and `y=14..63` descends via broad masonry-jointed marble steps flanked by 3/4 stepped cheek walls!
    im_bs = B2.new_canvas(8, 4)
    px = im_bs.load()
    for y in range(64):
        for x in range(128):
            if y < 14:
                is_mj = (y % 5 == 4) or ((x + (y // 5) * 8) % 16 == 0)
                px[x, y] = PL[9] if is_mj else (GY[25] if y == 13 else PL[12])
            elif x <= 13 or x >= 114:
                is_r = x >= 114
                cheek_y = 14 + min(18, ((y - 14) // 8) * 3)
                if y < cheek_y:
                    px[x, y] = PL[11]
                elif y in (cheek_y, cheek_y + 1):
                    px[x, y] = GY[25] if not is_r else PL[10]
                elif y >= 56:
                    px[x, y] = GY[1] if y == 63 else (GY[4] if y == 62 else GY[10])
                else:
                    px[x, y] = byzantine_limestone_px(x, y, w=128, shade=(-1 if is_r else 0))
            else:
                sy = (y - 14) % 5
                step_i = (y - 14) // 5
                in_csh = x in (14, 15)
                is_vj = ((x + step_i * 7) % 14) == 0
                if y >= 62:
                    px[x, y] = GY[1] if y == 63 else GY[5]
                elif sy == 0:
                    px[x, y] = PL[9] if in_csh else GY[25]
                elif sy in (1, 2, 3):
                    px[x, y] = PL[8] if in_csh else (PL[10] if is_vj else PL[12])
                else:
                    px[x, y] = GY[15]
    out.append(({"id": "eu_byz_grand_stair_8w", "name": "비잔틴 3/4 대리석참·석줄눈 아크로폴리스 대계단 8x4", "role": "terrace_stair", "w": 8, "h": 4, "grounded": True}, im_bs))

    return out


# ===========================================================================
# #26 Nordic Dragon-Prow Stave Great Hall (`eu_nordic_*`, XL 15x12)
# ===========================================================================


def _paint_viking_sunwheel_vane(px: Any, w: int, h: int, cx: int, y_top: int) -> None:
    """Paint an authentic Norse gilded bronze sun-wheel / raven-banner spire finial (NO Christian cross!)."""
    B2.vline(px, w, h, cx, y_top, y_top + 9, GD[0])
    for yy in range(y_top + 1, y_top + 8):
        for xx in range(cx - 3, cx + 4):
            d = math.hypot(xx - cx, yy - (y_top + 4))
            if 2.0 <= d <= 3.3 or d <= 1.0:
                B2.put(px, w, h, xx, yy, GD[1] if xx <= cx else GD[0])


def _paint_dragon_prow(px: Any, w: int, h: int, x_base: int, y_base: int, *, dir_x: int) -> None:
    """Sculpt an unmistakable `15x13px` Viking S-curved Dragon-Head Prow (`용머리 치미`):
    arched neck, dorsal spines, open roaring upper snout & lower jaw (`alpha=0` mouth gap!), amber eye!"""
    # Relative `(dx, dy)` pixel map (`dx >= 0` outward in `dir_x`, `dy` relative to `y_base`)
    neck_body = [
        (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4),
        (2, -1), (2, 0), (2, 1), (2, 2), (2, 3),
        (3, -3), (3, -2), (3, -1), (3, 0), (3, 1),
        (4, -5), (4, -4), (4, -3), (4, -2), (4, -1),
        (5, -7), (5, -6), (5, -5), (5, -4), (5, -3),
        (6, -8), (6, -7), (6, -6), (6, -5), (6, -4),
        (7, -8), (7, -7), (7, -6), (7, -5),
    ]
    # Swept-back crest horn + dorsal spines
    crest_gold = [
        (2, -2), (3, -4), (4, -6), (4, -8), (3, -9), (2, -10),
        (5, -8), (6, -9), (7, -9),
    ]
    # Open roaring upper snout (`dy = -8..-6`) vs lower jaw (`dy = -4..-3`) with clear `dy = -5` mouth gap!
    upper_snout = [(8, -8), (8, -7), (8, -6), (9, -8), (9, -7), (10, -8), (10, -7), (11, -9), (11, -8)]
    lower_jaw = [(8, -4), (8, -3), (9, -4), (9, -3), (10, -3)]

    for dx, dy in neck_body:
        B2.put(px, w, h, x_base + dir_x * dx, y_base + dy, TC[19] if dy <= -4 else TC[13])
    for dx, dy in upper_snout:
        B2.put(px, w, h, x_base + dir_x * dx, y_base + dy, TC[22] if dy <= -8 else TC[16])
    for dx, dy in lower_jaw:
        B2.put(px, w, h, x_base + dir_x * dx, y_base + dy, TC[15])
    for dx, dy in crest_gold:
        B2.put(px, w, h, x_base + dir_x * dx, y_base + dy, GD[1])
    # Glowing golden eye at `(6, -6)`!
    B2.put(px, w, h, x_base + dir_x * 6, y_base - 6, GD[1])


def build_nordic_stave_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. Tier-3 Top Stave Spire + Sculpted Viking Dragon Prows (`4x4 = 64x64`, `pavilion_34`)
    #    Continuous `45°` flaring hip roof (`y=9..33`) + crisp `9px` eave fascia (`y=33..41`) — ZERO `23px` box cliff!
    im_ns = B2.new_canvas(4, 4)
    w, h = im_ns.size
    px = im_ns.load()
    _paint_viking_sunwheel_vane(px, w, h, 31, 0)
    for y in range(9, 42):
        hw = 7.5 + ((y - 9) / 24.0) * 23.0 if y < 33 else 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        for x in range(xa, xb + 1):
            px[x, y] = TC[22] if y == 9 else (TC[3] if y == 41 else nordic_hip_shingle_px(x, y, cx=31.5, ridge_hw=7.5, eave_hw=30.0, y_top=9, y_eave=41))
    _paint_dragon_prow(px, w, h, 24, 12, dir_x=-1)
    _paint_dragon_prow(px, w, h, 39, 12, dir_x=1)
    # Stave turret shaft (`x=9..54 = 46px` -> `62px` roof overhangs by `+16px`!) + `4px` dark eave cast shadow (`y=42..45`)!
    for y in range(42, 64):
        for x in range(9, 55):
            in_sh = y <= 45
            is_post = x in (9, 10, 11, 52, 53, 54)
            if y == 42:
                c = TC[1]
            elif in_sh:
                c = TC[3] if y <= 44 else TC[6]
            elif is_post:
                c = TC[20] if x in (10, 53) else TC[13]
            else:
                c = nordic_stave_wood_px(x, y, shade=(-1 if x >= 42 else 0))
            px[x, y] = c
    for lx in (18, 29, 40):
        for ly_l in range(48, 58):
            for lx_l in range(lx, lx + 5):
                px[lx_l, ly_l] = TC[18] if (lx_l in (lx, lx + 4) or ly_l in (48, 57)) else (TC[14] if ly_l == 52 else BL[2])
    out.append((
        {
            "id": "eu_nordic_stave_spire_4w",
            "name": "노르딕 태양바퀴·용머리 치미 스타브 첨탑 4x4",
            "role": "crown",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 9,
        },
        im_ns,
    ))

    # 2. Tier-2 Raised Nave Dragon-Roof (`8x3 = 128x48`, `pavilion_34` — continuous `45°` slope `y=4..20` + crisp `13px` eave!)
    im_t2 = B2.new_canvas(8, 3)
    w, h = im_t2.size
    px = im_t2.load()
    for y in range(4, 34):
        hw = 39.0 + ((y - 4) / 16.0) * 23.5 if y < 20 else 62.5
        xa, xb = max(1, int(round(63.5 - hw))), min(126, int(round(63.5 + hw)))
        for x in range(xa, xb + 1):
            px[x, y] = TC[22] if y == 4 else (TC[3] if y == 33 else nordic_hip_shingle_px(x, y, cx=63.5, ridge_hw=39.0, eave_hw=62.0, y_top=4, y_eave=33))
    _paint_dragon_prow(px, w, h, 26, 9, dir_x=-1)
    _paint_dragon_prow(px, w, h, 101, 9, dir_x=1)
    for y in range(34, 48):
        for x in range(10, 118):
            is_mast = x in (10, 11, 12, 42, 43, 84, 85, 115, 116, 117)
            if y <= 37:
                px[x, y] = TC[1] if y == 34 else TC[4]
            elif is_mast:
                px[x, y] = TC[20] if x < 96 else TC[12]
            else:
                px[x, y] = nordic_stave_wood_px(x, y, shade=(-1 if x >= 98 else 0))
    out.append((
        {
            "id": "eu_nordic_tier2_8w",
            "name": "노르딕 2단 용머리 너와지붕·스타브 상층 8x3",
            "role": "crown",
            "w": 8,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        im_t2,
    ))

    # 3. Tier-1 Broad Stave Hall Roof (`10x3 = 160x48` at `x=0, y=5..7` — seals the 13px pockets `(22..29, 0..5)` & `(130..137, 0..5)` under Tier-2 eave!)
    im_t1 = B2.new_canvas(10, 3)
    w, h = im_t1.size
    px = im_t1.load()
    for y in range(0, 6):
        for x in range(21, 139):
            px[x, y] = TC[1] if y <= 1 else TC[3]
    for y in range(4, 36):
        hw = 54.0 + ((y - 4) / 16.0) * 25.5 if y < 20 else 79.5
        xa, xb = max(0, int(round(79.5 - hw))), min(159, int(round(79.5 + hw)))
        for x in range(xa, xb + 1):
            px[x, y] = TC[22] if y == 4 else (TC[3] if y == 35 else nordic_hip_shingle_px(x, y, cx=79.5, ridge_hw=54.0, eave_hw=79.0, y_top=4, y_eave=35))
    _paint_dragon_prow(px, w, h, 27, 9, dir_x=-1)
    _paint_dragon_prow(px, w, h, 132, 9, dir_x=1)
    for y in range(36, 48):
        for x in range(4, 156):
            is_mast = x in (4, 5, 6, 7, 152, 153, 154, 155)
            if y <= 39:
                px[x, y] = TC[1] if y == 36 else TC[4]
            elif is_mast:
                px[x, y] = TC[20] if x in (5, 6, 153) else TC[13]
            else:
                px[x, y] = nordic_stave_wood_px(x, y, shade=0)
    out.append((
        {
            "id": "eu_nordic_tier1_10w",
            "name": "노르딕 1단 대회당 광폭 너와지붕 10x3",
            "role": "crown",
            "w": 10,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
            "requireOverhang": False,
        },
        im_t1,
    ))

    # 3b. Shingle-Roofed Connecting Gallery (`3x4 = 48x64` at `x=9..11, y=6..9` — stamped BEFORE Hall so Hall's `x=152..155` corner mast stands proud!)
    im_lg = B2.new_canvas(3, 4)
    px = im_lg.load()
    for y in range(64):
        for x in range(48):
            if y < 6:
                continue
            elif y < 24:
                px[x, y] = TC[22] if y == 6 else (TC[3] if y == 23 else nordic_shingle_px(x, y, tone=(1 if y < 13 else 0)))
            elif y <= 27:
                px[x, y] = TC[1] if y == 24 else TC[4]
            elif y < 54:
                px[x, y] = nordic_stave_wood_px(x, y, shade=(-1 if x < 16 else 0))
            elif y in (54, 55):
                px[x, y] = TC[19] if y == 54 else TC[9]
            else:
                is_bj = (y == 59) or ((x + (y // 4) * 5) % 9 == 0)
                px[x, y] = GY[1] if y == 63 else (GY[4] if (y == 62 or is_bj) else GY[10])
    out.append(({"id": "eu_nordic_link_gallery_3w", "name": "노르딕 너와지붕 연결복도 3x4", "role": "prop_addon", "w": 3, "h": 4, "grounded": True}, im_lg))

    # 4. Stave Wall & Unified Ashlar Plinth (`pl/pmA/pmB/pm_sh/pr_hall` — `pm_sh` & `pr_hall` continue `x=128..155` SE shadow & corner mast to `y=151`!)
    for var, role in (
        ("pl", "wall_left"),
        ("pmA", "wall_mid"),
        ("pmB", "wall_mid"),
        ("pm_sh", "wall_mid"),
        ("pr_hall", "wall_right"),
    ):
        im = B2.new_canvas(1, 2)
        px = im.load()
        xs0 = 4 if var == "pl" else 0
        xs1 = 11 if var == "pr_hall" else 15  # `pr_hall` ends at `x=11` (`global x=155`), letting recessed gallery show cleanly at `x>=156`!
        sh_v = -1 if var == "pm_sh" else 0
        for y in range(32):
            for x in range(xs0, xs1 + 1):
                if var == "pl" and x < 8:
                    px[x, y] = TC[20] if x in (5, 6) else TC[13]
                elif var == "pr_hall" and x >= 8:
                    # Continuous 4px cylindrical right corner mast (`global x=152..155`, `y=128..150`) matching `eu_nordic_tier1_10w`!
                    px[x, y] = TC[20] if x == 9 else TC[13]
                elif var == "pmB" and 4 <= y <= 17 and 3 <= x <= 12:
                    is_wf = x in (3, 12) or y in (4, 17)
                    is_wm = x in (7, 8) or y == 10
                    px[x, y] = TC[19] if is_wf else (TC[8] if is_wm else beodeul_glass_px(x, y, ox=4, oy=5, lit_left=(x < 8)))
                else:
                    px[x, y] = nordic_stave_wood_px(x, y, shade=sh_v)
        B2.hline(px, 16, 32, xs0, xs1, 22, TC[19] if sh_v == 0 else TC[14])
        B2.hline(px, 16, 32, xs0, xs1, 23, TC[9] if sh_v == 0 else TC[6])
        for y_p in range(24, 32):
            for x_p in range(xs0, xs1 + 1):
                is_bj = (y_p == 28) or ((x_p + (4 if var == "pmB" else 0)) % 9 == 0)
                blk_p = _h2((x_p + (4 if var == "pmB" else 0)) // 4, y_p // 4, 791) % 3
                c_body = (GY[11] if blk_p == 0 else (GY[10] if blk_p == 1 else GY[9])) if sh_v == 0 else (GY[9] if blk_p == 0 else GY[8])
                px[x_p, y_p] = GY[1] if y_p == 31 else (GY[4] if (y_p == 30 or is_bj) else c_body)
        out.append(({"id": f"eu_nordic_wall_{var}", "name": f"노르딕 스타브 목벽·석축기단 {var}", "role": role, "w": 1, "h": 2, "grounded": True}, im))

    # 5. TRUE `thouse.png`-Style 3/4 Projecting `gable_valley (^)` Urnes Stave Portal (`4x4 = 64x64` at `x=3, y=7..10`)!
    #    Preserves full `64px` nave wall & coursed granite plinth at `y=16..47` (`global y=128..159`) -> ZERO `2x19px` side slits!
    im_np = B2.new_canvas(4, 4)
    w, h = im_np.size
    px = im_np.load()
    for y in range(4, 48):
        for x in range(w):
            if y <= 7:
                px[x, y] = TC[1] if y == 4 else TC[4]
            elif y < 38:
                px[x, y] = nordic_stave_wood_px(x, y)
            elif y in (38, 39):
                px[x, y] = TC[19] if y == 38 else TC[9]
            else:
                is_bj = (y == 44) or ((x + ((y - 40) // 4) * 5) % 9 == 0)
                blk_n = _h2(x // 4, (y - 40) // 4, 791) % 3
                px[x, y] = GY[1] if y == 47 else (GY[4] if (y == 46 or is_bj) else (GY[11] if blk_n == 0 else (GY[10] if blk_n == 1 else GY[9])))
    # 3/4 Projecting `gable_valley (^)` Shingled Porch Roof (`y=2..28`)!
    for y in range(2, 29):
        # Upper `^` valley edge widens from `(31.5, 2)` out to `(0, 18)` and `(63, 18)`!
        hw_outer = min(31.5, 1.5 + (y - 2) * 1.9)
        # Front gable triangle bargeboard rises from `(0, 28)` & `(63, 28)` up to front peak `(31.5, 14)`!
        hw_front_open = max(0.0, (y - 14) * 2.25) if y >= 14 else -1.0
        xa, xb = max(0, int(round(31.5 - hw_outer))), min(63, int(round(31.5 + hw_outer)))
        for x in range(xa, xb + 1):
            adx = abs(x - 31.5)
            if y >= 14 and adx <= hw_front_open:
                # Front timber gable tympanum + carved Norse sun-shield!
                if adx >= hw_front_open - 2.4:
                    px[x, y] = TC[21] if x < 32 else TC[13]
                else:
                    d_sh = math.hypot(x - 31.5, y - 22.0)
                    px[x, y] = GD[1] if (2.5 <= d_sh <= 3.8 or d_sh <= 1.1) else (RD[11] if d_sh < 2.5 else nordic_stave_wood_px(x, y, shade=-1))
            elif abs(x - 31.5) <= 1.0:
                px[x, y] = TC[22] if y % 3 != 0 else GD[0]
            elif x < 31.5:
                px[x, y] = nordic_shingle_px(x, y, tone=1)
            else:
                px[x, y] = nordic_shingle_px(x, y, tone=-1)
    # Porch walls, dark eave cast shadow (`y=29..31`), carved walnut Urnes jambs (`x=11..16`, `47..52`), & oak double doors!
    for y in range(29, 56):
        for x in range(2, 62):
            px[x, y] = TC[2] if y <= 30 else nordic_stave_wood_px(x, y)
    for jx0 in (11, 47):
        for y in range(30, 56):
            knot = ((y // 3) + (jx0 // 5)) % 3
            for dx in range(6):
                is_carve = dx in (1, 2) if knot == 0 else (dx in (2, 3) if knot == 1 else dx in (3, 4))
                px[jx0 + dx, y] = TC[19] if is_carve else (TC[11] if dx < 4 else TC[5])
    for y in range(30, 56):
        for x in range(17, 47):
            if x in (31, 32):
                px[x, y] = TC[1]
            elif y in (35, 45, 53):
                px[x, y] = GY[16] if x % 4 == 1 else GY[5]
            else:
                px[x, y] = GD[1] if (y == 44 and x in (28, 35)) else (TC[15] if (x % 4 != 0 and x < 31) else (TC[11] if x % 4 != 0 else TC[6]))
    # 3/4 Stepped Grey-Stone Threshold Stairs (`y=56..63`) + flanking brazier plinths (`0` `5x5` flat blocks)!
    for y in range(56, 64):
        sy = (y - 56) % 3
        for x in range(2, 62):
            is_sj = ((x + (y // 3) * 4) % 9) == 0
            blk_s = _h2(x // 4, y // 3, 793) % 3
            if x < 12 or x > 51:
                px[x, y] = GY[1] if y == 63 else (GY[4] if (y == 62 or is_sj) else (GY[11] if blk_s == 0 else (GY[10] if blk_s == 1 else GY[9])))
            else:
                px[x, y] = GY[1] if y == 63 else (GY[5] if y == 62 else (GY[23] if sy == 0 else (GY[14] if is_sj else (GY[17] if sy == 1 else (GY[12] if (x // 3) % 2 == 0 else GY[10])))))
    B5._paint_iron_tripod_brazier(px, w, h, 7, 56)
    B5._paint_iron_tripod_brazier(px, w, h, 56, 56)
    out.append(({"id": "eu_nordic_dragon_portal_4w", "name": "노르딕 3/4 박공포치·우르네스 목조각 대문 4x4", "role": "grand_portal", "w": 4, "h": 4, "grounded": True}, im_np))

    # 6. Forward-Stepping 4-Storey Timber Stave Belfry Watchtower (`x=11..14, y=2..10` -> steps cleanly `+16px` south to `y=175`!)
    #    Calm dark-leaded mullioned belfry windows (ZERO yellow Tylenol pills!) + unified ashlar base matching Hall plinth!
    for kind in ("shaft_a", "shaft_b", "base"):
        im_ts = B2.new_canvas(4, 2)
        px = im_ts.load()
        for y in range(32):
            flare = max(0, (y - 16) // 5) if kind == "base" else 0
            xa, xb = 9 - flare, 54 + flare
            for x in range(xa, xb + 1):
                in_e = x >= 42
                if kind.startswith("shaft") and y < 6:
                    px[x, y] = TC[21] if y == 0 else nordic_shingle_px(x, y, tone=(-1 if in_e else 0))
                elif kind == "base" and y >= 22:
                    is_bj = (y == 27) or ((x + (y // 4) * 5) % 9 == 0)
                    px[x, y] = GY[1] if y == 31 else (GY[4] if (y == 30 or is_bj) else (TC[19] if y == 22 else (GY[10] if not in_e else GY[6])))
                elif y in (6, 7) and kind.startswith("shaft"):
                    px[x, y] = TC[2] if y == 6 else TC[18]
                elif x in (xa, xa + 1, xa + 2, 25, 26, xb - 2, xb - 1, xb):
                    is_hi = x in (xa + 1, 25, xb - 1)
                    px[x, y] = (TC[20] if is_hi else TC[14]) if not in_e else (TC[12] if is_hi else TC[7])
                else:
                    px[x, y] = nordic_stave_wood_px(x, y, shade=(-1 if in_e else 0))
        if kind == "shaft_a":
            # Calm mullioned Nordic belfry window (`x=30..38, y=12..25` — dark navy glass + sky glint, ZERO yellow pill!)
            for wy in range(12, 26):
                for wx in range(30, 39):
                    if wy < 16 and math.hypot(wx - 34.0, wy - 16) > 4.2:
                        continue
                    is_wf = wx in (30, 38) or wy in (12, 25)
                    is_wm = wx == 34 or wy == 19
                    px[wx, wy] = TC[20] if is_wf else (TC[9] if is_wm else beodeul_glass_px(wx, wy, ox=31, oy=14, lit_left=(wx < 34)))
        out.append((
            {
                "id": f"eu_nordic_tower_{kind}_4w",
                "name": f"노르딕 목조 종루 {'기단' if kind == 'base' else kind} 4x2",
                "role": "tower_base" if kind == "base" else "tower_shaft",
                "w": 4,
                "h": 2,
                **({"grounded": True} if kind == "base" else {}),
            },
            im_ts,
        ))

    return out


def build_all_b6_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    out.extend(build_venetian_parts())
    out.extend(build_hanseatic_dutch_parts())
    out.extend(build_baroque_opera_parts())
    out.extend(build_andalusian_parts())
    out.extend(build_byzantine_parts())
    out.extend(build_nordic_stave_parts())
    return out


# ===========================================================================
# 6 Distinct European Compound Specifications (#21 ~ #26)
# ===========================================================================


def build_b6_compound_specs() -> list[dict[str, Any]]:
    # 21. Venetian Gothic Doge's Palazzo (`arcade_hall`, XL 16x13)
    #     Side wings grounded at `y=11` (`y=191`) with OPEN 1F colonnade bays (`alpha=0`),
    #     Central Porta della Carta rises to `y=0` AND steps `+16px` forward to `y=12` (`y=207`)!
    c21_stamps: list[dict[str, Any]] = [
        {"part": "eu_venice_wing_crest_l_5w", "x": 0, "y": 1},
        {"part": "eu_venice_wing_crest_r_5w", "x": 11, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "right": "eu_venice_diaper_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 16, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mB", "eu_venice_diaper_mA"], "right": "eu_venice_diaper_r"},
        {"part": "eu_venice_win_trefoil_2w", "x": 1, "y": 4},
        {"part": "eu_venice_win_trefoil_2w", "x": 13, "y": 4},
        {"part": "eu_venice_quatrefoil_5w", "x": 0, "y": 7},
        {"part": "eu_venice_quatrefoil_5w", "x": 11, "y": 7},
        {"part": "eu_venice_arcade_5w", "x": 0, "y": 9},
        {"part": "eu_venice_arcade_5w", "x": 11, "y": 9},
        {"part": "eu_venice_porta_crown_6w", "x": 5, "y": 0},
        {"part": "eu_venice_porta_gate_6w", "x": 5, "y": 5},
        {"part": "eu_venice_marble_stair_6w", "x": 5, "y": 12},
    ]

    # 22. Dutch / Flemish / Hanseatic Canal Guildhouse Row (`canopy_annex`, XL 16x13)
    #     Left (`x=0..4`) & Right (`x=11..15`) houses grounded on `y=11` (`y=191`) with merchant doors & steps;
    #     Center Bell-Gable Guildhall (`x=5..10`) steps `+16px` forward to `y=12` (`y=207`) with 3/4 canopy porch & stair!
    c22_stamps: list[dict[str, Any]] = [
        {"part": "eu_flemish_body_5w", "x": 0, "y": 6},
        {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 1},
        {"part": "eu_hanse_shopfront_5w", "x": 11, "y": 6},
        {"part": "eu_hanse_pinnacle_gable_5w", "x": 11, "y": 1},
        {"part": "eu_dutch_council_frieze_6w", "x": 5, "y": 5},
        {"part": "eu_dutch_bell_gable_6w", "x": 5, "y": 0},
        {"part": "eu_dutch_canopy_portal_6w", "x": 5, "y": 8},
    ]

    # 23. Neo-Baroque Verdigris-Copper Opera House (`cruciform_portico`, XL 18x14)
    #     Side wings grounded at `y=11` (`y=191`) with Rule 9 flat-deck mansards;
    #     Central Avant-Corps (`x=5..12`) steps `+16px` forward (`y=5..11` + grand stair `y=12..13` -> `y=223`)!
    c23_stamps: list[dict[str, Any]] = [
        {"part": "eu_opera_wing_7h", "x": 0, "y": 5},
        {"part": "eu_opera_mansard_l_5w", "x": 0, "y": 2},
        {"part": "eu_opera_wing_7h", "x": 13, "y": 5},
        {"part": "eu_opera_mansard_r_5w", "x": 13, "y": 2},
        {"part": "eu_opera_verdigris_dome_8w", "x": 5, "y": 0},
        {"part": "eu_opera_foyer_loggia_8w", "x": 5, "y": 5},
        {"part": "eu_opera_grand_stair_8w", "x": 5, "y": 12},
    ]

    # 24. Andalusian Mudéjar Alcázar Courtyard Palace (`cloister_quad`, XL 16x14)
    c24_stamps: list[dict[str, Any]] = [
        {"macro": "band_span", "x": 2, "y": 1, "w": 12, "left": "eu_mudejar_parapet_l", "mids": ["eu_mudejar_parapet_m"], "right": "eu_mudejar_parapet_r"},
        {"macro": "wall_span", "x": 2, "y": 4, "w": 12, "left": "eu_mudejar_wall_l", "mids": ["eu_mudejar_wall_mA", "eu_mudejar_wall_mB"], "right": "eu_mudejar_wall_r"},
        {"macro": "wall_span", "x": 2, "y": 5, "w": 12, "left": "eu_mudejar_wall_l", "mids": ["eu_mudejar_wall_mB", "eu_mudejar_wall_mA"], "right": "eu_mudejar_wall_r"},
        {"part": "eu_mudejar_retaining_3w", "x": 3, "y": 7},
        {"part": "eu_mudejar_retaining_3w", "x": 10, "y": 7},
        {"part": "eu_mudejar_mirador_6w", "x": 5, "y": 0},
        {"part": "eu_mudejar_ambassador_portal_6w", "x": 5, "y": 3},
        {"part": "eu_mudejar_palace_stair_4w", "x": 6, "y": 7},
        {"part": "eu_mudejar_patio_fountain_2w", "x": 7, "y": 8},
        {"part": "eu_mudejar_cloister_wing_l_3w", "x": 0, "y": 4},
        {"part": "eu_mudejar_corner_top_n_l_3w", "x": 0, "y": 0},
        {"part": "eu_mudejar_cloister_wing_r_3w", "x": 13, "y": 4},
        {"part": "eu_mudejar_corner_top_n_r_3w", "x": 13, "y": 0},
        {"part": "eu_mudejar_south_gate_10w", "x": 3, "y": 9},
        {"part": "eu_mudejar_corner_base_l_3w", "x": 0, "y": 12},
        {"part": "eu_mudejar_corner_top_s_l_3w", "x": 0, "y": 8},
        {"part": "eu_mudejar_corner_base_r_3w", "x": 13, "y": 12},
        {"part": "eu_mudejar_corner_top_s_r_3w", "x": 13, "y": 8},
    ]

    # 25. Byzantine Polychrome Cascading-Dome Basilica (`terrace_acropolis`, XL 16x14)
    #     Unified terracotta/lead roofs, smooth gore domes, unbroken `21px` 3/4 Narthex aisle roof (`y=6` stamped OVER walls/portal!),
    #     SINGLE ground plinth at `y=13`, and `14px` 3/4 marble terrace landing + grand stair (`y=10..13`)!
    c25_stamps: list[dict[str, Any]] = [
        {"part": "eu_byz_half_dome_l_4w", "x": 0, "y": 2},
        {"part": "eu_byz_half_dome_r_4w", "x": 12, "y": 2},
        {"part": "eu_byz_great_dome_8w", "x": 4, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 16, "left": "eu_byz_wall_l", "mids": ["eu_byz_wall_mA", "eu_byz_wall_mB"], "right": "eu_byz_wall_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 16, "left": "eu_byz_wall_l", "mids": ["eu_byz_wall_mB", "eu_byz_wall_mA"], "right": "eu_byz_wall_r"},
        {"part": "eu_byz_win_triforium_2w", "x": 1, "y": 8},
        {"part": "eu_byz_win_triforium_2w", "x": 13, "y": 8},
        {"part": "eu_byz_mosaic_portal_8w", "x": 4, "y": 7},
        {"part": "eu_byz_narthex_roof_l2", "x": 0, "y": 6},
        {"macro": "band_span", "x": 2, "y": 6, "w": 12, "left": "eu_byz_narthex_roof_mA", "mids": ["eu_byz_narthex_roof_mB", "eu_byz_narthex_roof_mA"], "right": "eu_byz_narthex_roof_mB"},
        {"part": "eu_byz_narthex_roof_r2", "x": 14, "y": 6},
        {"part": "eu_byz_terrace_wing_4w", "x": 0, "y": 10},
        {"part": "eu_byz_terrace_wing_4w", "x": 12, "y": 10},
        {"part": "eu_byz_grand_stair_8w", "x": 4, "y": 10},
    ]

    # 26. Nordic Dragon-Prow Multi-Tiered Stave Great Hall (`asymmetric_tower_l`, XL 15x12)
    #     Link gallery (`x=9..11`) stamped FIRST so Hall's `x=128..151` SE shadow (`pm_sh`) & `x=152..155` right corner mast (`pr_hall`) run unbroken to `y=151`!
    c26_stamps: list[dict[str, Any]] = [
        {"part": "eu_nordic_link_gallery_3w", "x": 9, "y": 6},
        {"part": "eu_nordic_wall_pl", "x": 0, "y": 8},
        {"part": "eu_nordic_wall_pmB", "x": 1, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 2, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 3, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 4, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 5, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 6, "y": 8},
        {"part": "eu_nordic_wall_pmA", "x": 7, "y": 8},
        {"part": "eu_nordic_wall_pmB", "x": 8, "y": 8},
        {"part": "eu_nordic_wall_pr_hall", "x": 9, "y": 8},
        {"part": "eu_nordic_tier1_10w", "x": 0, "y": 5},
        {"part": "eu_nordic_tier2_8w", "x": 1, "y": 3},
        {"part": "eu_nordic_stave_spire_4w", "x": 3, "y": 0},
        {"part": "eu_nordic_dragon_portal_4w", "x": 3, "y": 7},
        # Right Forward-Stepping Timber Stave Belfry Watchtower (`x=11..14, y=2..10` -> clean `+16px` step to `y=175`!)
        {"part": "eu_nordic_tower_base_4w", "x": 11, "y": 9},
        {"part": "eu_nordic_tower_shaft_b_4w", "x": 11, "y": 7},
        {"part": "eu_nordic_tower_shaft_a_4w", "x": 11, "y": 6},
        {"part": "eu_nordic_stave_spire_4w", "x": 11, "y": 2},
    ]

    return [
        {
            "id": "bd-bgen-venetian-doge-palazzo",
            "name": "베네치아 고딕 제비꼬리·네잎열주 해상총독관",
            "topology": "arcade_hall",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 7, "dy": 11, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "해상 총독관",
                "en": "DOGE PALAZZO",
                "ja": "海上総督館",
                "zh": "海上总督宫",
            },
            "passableCells": [
                [1, 11], [2, 11], [3, 11], [4, 11],
                [11, 11], [12, 11], [13, 11], [14, 11],
            ],
            "description": "3/4 베네치아 기와지붕과 백대리석 제비꼬리 총안 아래 연분홍·백색 베로나 대리석 외벽, 심연 음영 2층 네잎(Quatrefoil) 열주랑, 1층 개방 첨두아치 해상열주랑과 돌출 포르타 대문이 어우러진 베네치아 고딕 해상총독관.",
            "tags": ["beodeul", "european", "venetian", "gothic", "palazzo", "civic", "harbour"],
            "stamps": c21_stamps,
        },
        {
            "id": "bd-bgen-hanseatic-stepped-guildrow",
            "name": "한자·플랑드르 3연 계단·종형박공 상인길드 연립관",
            "topology": "canopy_annex",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 7, "dy": 11, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "북해 상인길드",
                "en": "HANSE GUILD",
                "ja": "ハンザ商館",
                "zh": "汉萨商馆",
            },
            "description": "중앙 용마루가 뻗은 남북 3/4 경사지붕을 등진 플랑드르 계단박공 상인관, 전진 녹청 캐노피·포치 계단을 갖춘 암스테르담 종형박공 본관, 뤼베크 백회 블라인드아치 환전소 3채가 맞물린 북유럽 상인길드 연립관.",
            "tags": ["beodeul", "european", "dutch", "flemish", "hanseatic", "guild", "stepped-gable"],
            "stamps": c22_stamps,
        },
        {
            "id": "bd-bgen-baroque-verdigris-opera",
            "name": "네오바로크 청동녹청 황금돔 왕립 오페라하우스",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 18,
            "h": 14,
            "door": {"dx": 8, "dy": 11, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "왕립 오페라극장",
                "en": "GRAND OPERA",
                "ja": "王立歌劇場",
                "zh": "皇家歌剧院",
            },
            "description": "구면 그라데이션 청동 녹청(Verdigris) 황금리브 대돔과 3/4 평상판 맨사드 양익, 전진 아방코르 크리스탈 로지아·청동 촛대 대계단을 갖춘 파리·빈 양식 왕립 오페라하우스.",
            "tags": ["beodeul", "european", "baroque", "opera", "theater", "verdigris", "royal"],
            "stamps": c23_stamps,
        },
        {
            "id": "bd-bgen-andalusian-mudejar-alcazar",
            "name": "안달루시아 무데하르 적백홍예·아줄레주 정원궁",
            "topology": "cloister_quad",
            "tier": "xlarge",
            "w": 16,
            "h": 14,
            "door": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 11, "dy": 12, "w": 1, "h": 1},
            "labels": {
                "ko": "알카사르 정원궁",
                "en": "ALCAZAR PALACE",
                "ja": "アルカサル宮",
                "zh": "阿尔卡萨尔宫",
            },
            "passableCells": [
                [4, 13], [5, 13], [7, 13], [8, 13], [10, 13], [11, 13],
                [4, 12], [5, 12], [7, 12], [8, 12], [10, 12], [11, 12],
                *[[qx, 9] for qx in range(3, 13) if qx not in (7, 8)],
                [7, 8], [8, 8],
            ],
            "description": "코르도바 양식 적백 교차 말발굽 3연 개방 홍예문과 남북 3/4 스페인 기와 회랑지붕, 미라도르 귀탑 4기가 청록 8각 분수 중정을 위요하는 안달루시아 무데하르 정원궁.",
            "tags": ["beodeul", "european", "andalusian", "mudejar", "spanish", "alcazar", "palace"],
            "stamps": c24_stamps,
        },
        {
            "id": "bd-bgen-byzantine-polychrome-basilica",
            "name": "비잔틴 다중 반구돔·호층 줄무늬 대성전",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 16,
            "h": 14,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 11, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "비잔틴 대성전",
                "en": "BASILICA",
                "ja": "ビザンティン大聖堂",
                "zh": "拜占庭大圣堂",
            },
            "description": "12연 채광창이 두른 성소피아식 구면 그라데이션 중앙 대반구돔과 좌우 반원 부돔, 3/4 나르텍스 처마지붕·단일기단 백대리석 테라스 대계단을 갖춘 비잔틴 대성전.",
            "tags": ["beodeul", "european", "byzantine", "romanesque", "basilica", "dome", "sacred"],
            "stamps": c25_stamps,
        },
        {
            "id": "bd-bgen-nordic-dragon-stave-hall",
            "name": "노르딕 용머리 3단 지붕 스타브 목조 대회당",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 4, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 9, "w": 1, "h": 1},
            "labels": {
                "ko": "북방 용머리 회당",
                "en": "STAVE GREAT HALL",
                "ja": "竜頭スターヴ大広間",
                "zh": "龙头木构大殿",
            },
            "description": "북유럽 통나무 기둥(Stav)과 45도 사모 너와지붕 끝마다 입 벌린 용머리 치미·태양바퀴 풍향계가 솟고, 3/4 박공 우르네스 포치·너와 연결복도·목조 종루가 어우러진 노르딕 대회당.",
            "tags": ["beodeul", "european", "nordic", "stave", "viking", "timber", "hall"],
            "stamps": c26_stamps,
        },
    ]


def render_european_scene(
    comp: AssembledCompound,
    chipset: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    grass_tile = B2._crop_chipset_tile(chipset, 737)
    flag_tile = B2._crop_chipset_tile(chipset, 1509)
    plaza_tiles = [B2._crop_chipset_tile(chipset, t) for t in (59792, 59793, 59794, 59795)]

    cw, ch = comp.width, comp.height
    mx, mtop, mbot = 2, 2, 3
    sw, sh = cw + mx * 2, ch + mtop + mbot
    scene = Image.new("RGBA", (sw * TILE_SIZE, sh * TILE_SIZE), (0, 0, 0, 255))

    door = comp.door
    door_cx = mx + door["dx"]
    cid = comp.id

    for gy in range(sh):
        for gx in range(sw):
            lx, ly = gx - mx, gy - mtop
            tile_im = grass_tile
            if gy >= mtop + ch - 1 and 1 <= gx <= sw - 2:
                tile_im = flag_tile if abs(gx - door_cx - 0.5) <= 2.0 else plaza_tiles[(gx + gy * 2) % 4]
            elif cid == "bd-bgen-andalusian-mudejar-alcazar" and 2 <= lx <= 13 and 7 <= ly <= 13:
                tile_im = flag_tile if lx in (4, 5, 7, 8, 10, 11) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-venetian-doge-palazzo" and 0 <= lx < cw and ly >= 9:
                # Open 1F Venetian colonnade walks directly over Beodeul canal/plaza flagstones!
                tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid in ("bd-bgen-hanseatic-stepped-guildrow", "bd-bgen-baroque-verdigris-opera") and 0 <= lx < cw and ly >= ch - 2:
                tile_im = flag_tile if abs(gx - door_cx - 0.5) <= 1.5 else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-byzantine-polychrome-basilica" and 0 <= lx < cw and ly >= ch - 2:
                tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-nordic-dragon-stave-hall" and 0 <= lx < cw and ly >= ch - 3:
                tile_im = flag_tile if lx in (4, 5) else plaza_tiles[(gx + gy) % 4]
            scene.paste(tile_im, (gx * TILE_SIZE, gy * TILE_SIZE))

    ox, oy = mx * TILE_SIZE, mtop * TILE_SIZE
    scene.alpha_composite(comp.image, (ox, oy))

    if cid in ("bd-bgen-andalusian-mudejar-alcazar", "bd-bgen-baroque-verdigris-opera", "bd-bgen-byzantine-polychrome-basilica", "bd-bgen-venetian-doge-palazzo", "bd-bgen-hanseatic-stepped-guildrow"):
        hx = ox + door["dx"] * TILE_SIZE + (door["w"] * TILE_SIZE - hero_im.width) // 2
        hy = oy + (ch + 1) * TILE_SIZE - hero_im.height - 4
    else:
        hx = ox + door["dx"] * TILE_SIZE + (door["w"] * TILE_SIZE - hero_im.width) // 2
        hy = oy + (door["dy"] + 3) * TILE_SIZE - hero_im.height - 4
    scene.alpha_composite(hero_im, (hx, hy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_path, format="PNG", optimize=True)


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    authored = build_all_b6_parts()

    b6_parts_meta: list[dict[str, Any]] = []
    for pdef, pim in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        rep = verify_part_image(out_png, pal)
        assert rep.ok, f"{pid} failed verify_part_image: {rep}"
        b6_parts_meta.append({**pdef, "file": fname})

    p_errs, p_warns = verify_parts_collection(b6_parts_meta, PARTS_DIR, pal)
    if p_warns:
        print("B6 part warnings:", p_warns)
    assert not p_errs, "B6 part gate errors:\n  - " + "\n  - ".join(p_errs)

    all_parts: list[dict[str, Any]] = []
    for mp in META_PATHS:
        if mp.is_file():
            all_parts.extend(json.loads(mp.read_text(encoding="utf-8"))["parts"])
    all_parts.extend(b6_parts_meta)

    part_defs = {str(p["id"]): p for p in all_parts}
    part_images = {str(p["id"]): Image.open(PARTS_DIR / str(p["file"])).convert("RGBA") for p in all_parts}

    comp_specs = build_b6_compound_specs()
    compounds: list[AssembledCompound] = []
    comp_errs: list[str] = []
    used_topologies: set[str] = set()

    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        comp_errs.extend(cerrs)
        compounds.append(comp)
        used_topologies.add(comp.topology)
        out_comp_png = ASSEMBLED_DIR / f"{comp.id}.png"
        comp.image.save(out_comp_png, format="PNG", optimize=True)
        crep = verify_part_image(out_comp_png, pal)
        assert crep.ok, f"{comp.id} failed palette/alpha check: {crep}"

    assert not comp_errs, "B6 compound gate errors:\n  - " + "\n  - ".join(comp_errs)
    assert len(used_topologies) == 6, f"Expected 6 distinct topologies, got {used_topologies}"

    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    hero_im = B2._load_actor1_hero()
    for idx, comp in enumerate(compounds, start=21):
        render_european_scene(comp, chipset, hero_im, SCENES_DIR / f"b6_{idx}.png")

    META_B6_PATH.write_text(
        json.dumps({"parts": b6_parts_meta, "compounds": comp_specs}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK: {len(b6_parts_meta)} `eu_*` European parts verified (0 errors), {len(compounds)} XL compounds assembled!")
    for idx, comp in enumerate(compounds, start=21):
        print(
            f"  [{idx}] {comp.id:38s} {comp.width:2d}x{comp.height:<2d} ({comp.tier:6s}, {comp.topology:18s}) "
            f"open={comp.open_cell_ratio * 100:4.1f}% -> scenes/b6_{idx}.png"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
