#!/usr/bin/env python3
"""Archetype Pack 07: `07_narrow_rowhouses` (좁은 세로 박공 연립 상가 · 3색 거리).

Authors 54 modular 16px-grid narrow-frontage European medieval rowhouse parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0, #000000=0px,
interior_dark0_ratio <= 0.28) and compiles 3 distinct street builds using our v3 2-Layer RPG-Maker
architecture (`lower` = intact wall/band/roof, `upper` = windows + dark doorway cavities + overhanging
timber entry hoods + chimneys, plus separate 4-frame animated door overlays).

Highlights:
  - Deep steep narrow front-facing gables (`4w`, `5w`, and `6w`) in 3 distinct roof materials:
      1) `wood`: warm split-oak / cedar plank-tiles with vertical woodgrain & diagonal courses
      2) `slate`: deep northern slate-blue shingles with silver-slate sunlit West bevels
      3) `terra`: sun-baked Hanseatic terracotta clay pantiles
  - True 3/4 orthographic `∧` North receding gable caps (`gable_valley`) + 8px-periodic `gable_slope`
    + steep `48px` (`3h`) overhanging bargeboard `gable_front` pediments with half-timbering & oak staves.
  - Airtight party-wall side joints (`_party_l` / `_party_r` 6px sculpted stone/oak pilasters + 100%
    opaque valley eaves at `x=0` and `x=W-1`) so 2 or 3 narrow houses stand shoulder-to-shoulder with
    0px grass bleed, even when roof heights are staggered!
  - Overhanging timber entry hoods (`nr_hood_{wood,slate,terra}_2w`), 3-bay continuous mullion ribbon
    window (`nr_win_mullion_3w`), compact `1w` shop casement, and single/twin-pot stone chimneys.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[4]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.combinator import (
    V2_EXTRA_PARTS,
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.gates import verify_parts_collection
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
SHARED_PARTS_V1 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts"
SHARED_PARTS_V2 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "07_narrow_rowhouses"
PARTS_OUT = OUT_DIR / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-v2/hero_24x32.png"
)

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `beodeul-city.json` ramps."""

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

    def add_wall_shadow(self, shd_rgb: RGB) -> None:
        """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
        orig_op = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig_op[y, x]:
                    continue
                has_left = x > 0 and orig_op[y, x - 1]
                has_top = y > 0 and orig_op[y - 1, x]
                if has_left or has_top:
                    self.px(x, y, shd_rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# 1. STEEP NARROW FRONT-GABLE SHADERS (`wood`, `slate`, `terra` in 4w / 5w / 6w)
# =============================================================================


def _gable_roof_px(cv: Canvas, x: int, y: int, width_px: int, material: str) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` steep medieval roof courses in 3 distinct materials.

    Because every term depends on `y` strictly mod 4 or mod 8, stacking `cap (32px) -> slope (16px)
    -> front (48px)` produces ZERO horizontal seam (`0.00px` discontinuity) while maintaining strong
    3/4 top-left sunlight (`L_west >> L_east + 25`).
    """
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    bl = cv.ramps["blue"]
    gd = cv.ramps["gold"]
    wd = cv.ramps["wood"]

    cx = (width_px - 1) * 0.5
    mid_l = width_px // 2 - 2  # 4px central 3D ridge beam: mid_l .. mid_l + 3
    r_joint = (y % 8) == 0
    r_pin = (y % 8) == 4

    # Outer 2px eave/valley gutter trim (100% opaque -> crisp valley when rowhouses abut!)
    if material == "wood":
        if x == 0:
            return tc[10] if (y % 4 == 0) else tc[14]
        if x == 1:
            return tc[23] if (y % 4 != 0) else tc[17]
        if x == width_px - 2:
            return tc[9] if (y % 4 != 0) else tc[6]
        if x == width_px - 1:
            return tc[5]

        # Central 4px split-oak saddle ridge beam
        if x == mid_l:
            return tc[15] if r_joint else tc[23]
        if x == mid_l + 1:
            return gy[16] if r_pin else (tc[17] if r_joint else pl[5])
        if x == mid_l + 2:
            return tc[9] if r_joint else tc[15]
        if x == mid_l + 3:
            return tc[5] if (y % 4 in (0, 3)) else tc[7]

    elif material == "slate":
        if x == 0:
            return gy[10] if (y % 4 == 0) else gy[14]
        if x == 1:
            return bl[7] if (y % 4 == 2) else gy[19]
        if x == width_px - 2:
            return gy[6] if (y % 4 != 0) else bl[3]
        if x == width_px - 1:
            return gy[1]

        # Central 4px dressed lead & limestone ridge roll
        if x == mid_l:
            return gy[15] if r_joint else gy[22]
        if x == mid_l + 1:
            return gy[18] if r_joint else bl[7]
        if x == mid_l + 2:
            return gy[8] if r_joint else gy[14]
        if x == mid_l + 3:
            return bl[1] if (y % 4 in (0, 3)) else gy[4]

    else:  # "terra"
        if x == 0:
            return tc[11]
        if x == 1:
            return tc[22] if (y % 4 != 0) else rd[12]
        if x == width_px - 2:
            return rd[9] if (y % 4 != 0) else rd[5]
        if x == width_px - 1:
            return tc[4]

        # Central 4px rounded terracotta ridge roll
        if x == mid_l:
            return tc[19] if r_joint else tc[23]
        if x == mid_l + 1:
            return tc[17] if r_joint else (gd[1] if r_pin else tc[22])
        if x == mid_l + 2:
            return rd[11] if r_joint else tc[16]
        if x == mid_l + 3:
            return rd[4] if (y % 4 in (0, 3)) else rd[6]

    dx = int(round(abs(x - cx)))
    shift = int(round(dx * 0.85))
    d = y - shift
    course = (d // 4) % 2  # exact 8px Y period
    c_mod = d % 4

    if material == "wood":
        # Long vertical-grain split-oak plank-tiles (inspired by Celianna's steep plank roofs!)
        plank_seam = ((x + course * 2) % 4) == 0
        grain_hi = ((x + course) % 4) == 1
        if x < mid_l:
            # Sunlit West `╱` oak plank-tile slope
            if c_mod == 0:
                return tc[7] if plank_seam else tc[10]
            if plank_seam:
                return tc[11] if c_mod == 1 else tc[9]
            if c_mod == 3:
                return pl[5] if (grain_hi and course == 0 and (x % 8 == 1)) else (tc[23] if grain_hi else tc[17])
            if c_mod == 1:
                return tc[21] if grain_hi else tc[16]
            return tc[23] if grain_hi else tc[17]
        else:
            # Shaded East `╲` seasoned umber-oak plank-tile slope
            if c_mod == 0:
                return tc[4] if plank_seam else tc[5]
            if plank_seam:
                return tc[5] if c_mod == 1 else tc[4]
            if c_mod == 3:
                return tc[14] if (grain_hi and course == 0) else tc[10]
            if c_mod == 1:
                return tc[8] if grain_hi else wd[0]
            return tc[10] if grain_hi else tc[7]

    if material == "slate":
        # Chamfered northern blue-slate shingles (cool slate-indigo + silver-slate sunlit bevels)
        sx = (x + course * 2) % 4
        if x < mid_l:
            # Sunlit West `╱` blue-slate slope
            if c_mod == 0:
                return bl[3] if sx == 0 else gy[7]
            if sx == 0:
                return gy[8] if c_mod == 1 else bl[3]
            if c_mod == 3:
                if sx == 1 and course == 0:
                    return bl[7]
                return gy[19] if sx in (1, 2) else gy[15]
            if c_mod == 1:
                return gy[14] if sx == 1 else gy[11]
            return gy[16] if sx in (1, 2) else bl[4]
        else:
            # Shaded East `╲` deep slate-navy slope (0% dark0!)
            if c_mod == 0:
                return gy[0] if sx == 0 else bl[1]
            if sx == 0:
                return bl[1] if c_mod == 1 else gy[1]
            if c_mod == 3:
                return gy[11] if (sx == 1 and course == 0) else (gy[7] if sx in (1, 2) else bl[3])
            if c_mod == 1:
                return bl[3] if course == 1 else gy[3]
            return bl[4] if (sx == 1 and course == 0) else gy[4]

    # "terra": Sun-baked clay pantiles
    sx = (x + course * 2) % 4
    if x < mid_l:
        if c_mod == 0:
            return rd[8] if sx == 0 else rd[11]
        if c_mod == 3:
            if sx == 1:
                return gd[1] if (course == 0 and (x % 12 == 5)) else tc[23]
            return tc[23] if sx == 2 else tc[21]
        if sx == 0:
            return rd[11] if c_mod == 1 else rd[13]
        if c_mod == 1:
            return tc[21] if sx == 1 else tc[19]
        return tc[22] if sx in (1, 2) else rd[14]
    else:
        if c_mod == 0:
            return rd[3] if sx == 0 else rd[4]
        if c_mod == 3:
            return tc[14] if (sx == 1 and course == 0) else (rd[12] if sx in (1, 2) else rd[9])
        if sx == 0:
            return rd[5]
        if c_mod == 1:
            return rd[7] if course == 1 else rd[6]
        return rd[9] if sx in (1, 2) else rd[7]


def _paint_plaster_bg(cv: Canvas, x0: int, y0: int, x1: int, y1: int, *, seed: int = 31) -> None:
    """Warm medieval lime-plaster infill with subtle hand-troweled variation (zero 1px measles)."""
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            h = _hash2(x // 3, y // 3, seed)
            if y == y0:
                col = pl[5]
            elif (x + y // 2) % 13 == 0 and h % 3 == 0:
                col = pl[8]
            elif h % 5 == 0:
                col = gy[22]
            elif h % 3 == 0:
                col = pl[10]
            else:
                col = pl[11]
            cv.px(x, y, col)


def _paint_vertical_plank_bg(cv: Canvas, x0: int, y0: int, x1: int, y1: int, *, seed: int = 53) -> None:
    """Seasoned dark vertical oak-stave wall/pediment infill (matching Celianna's dark timber gables!)."""
    tc = cv.ramps["terracotta"]
    wd = cv.ramps["wood"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            xm = x % 4
            plank_id = x // 4
            hv = _hash2(plank_id, y // 6, seed)
            grain = (y + hv * 3) % 7
            if xm == 0:
                col = tc[5]  # crisp vertical stave groove (NOT dark0!)
            elif xm == 1:
                col = tc[17] if grain in (1, 2) else tc[14]
            elif xm == 2:
                col = tc[14] if (hv % 2 == 0 and grain < 4) else tc[10]
            else:
                col = wd[0] if (hv % 3 == 0) else tc[8]
            cv.px(x, y, col)


def _paint_oak_beam_v(cv: Canvas, x0: int, y0: int, y1: int, width: int = 3) -> None:
    tc = cv.ramps["terracotta"]
    for y in range(y0, y1 + 1):
        for dx in range(width):
            if dx == 0:
                col = tc[15] if (y % 5 != 0) else tc[11]
            elif dx == width - 1:
                col = tc[5]
            else:
                col = tc[9] if (y % 4 != 0) else tc[7]
            cv.px(x0 + dx, y, col)


def _paint_oak_beam_h(cv: Canvas, x0: int, x1: int, y0: int, height: int = 3) -> None:
    tc = cv.ramps["terracotta"]
    for x in range(x0, x1 + 1):
        peg = (x % 8) == 3
        cv.px(x, y0, tc[17] if not peg else tc[23])
        if height >= 2:
            cv.px(x, y0 + 1, tc[10] if not peg else tc[7])
        if height >= 3:
            cv.px(x, y0 + 2, tc[5])


def _paint_oak_brace_diag(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2px thick diagonal half-timber brace between `(x0, y0)` and `(x1, y1)`."""
    tc = cv.ramps["terracotta"]
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        bx = int(round(x0 + (x1 - x0) * t))
        by = int(round(y0 + (y1 - y0) * t))
        cv.px(bx, by - 1, tc[16])
        cv.px(bx, by, tc[9])
        cv.px(bx + 1, by, tc[6])


def _paint_attic_casement(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    lit: bool = True,
) -> None:
    """Crisp chamfered oak attic loft window (`w x h` px) with stone sill & radial warm/slate glass."""
    tc = cv.ramps["terracotta"]
    gy = cv.ramps["grey"]
    bl = cv.ramps["blue"]
    gd = cv.ramps["gold"]
    pl = cv.ramps["plaster"]

    # Top timber lintel + outer frame
    cv.hline(x0 - 1, x0 + w, y0 - 1, tc[16])
    cv.rect(x0, y0, x0 + w - 1, y0 + h - 1, tc[6])
    cv.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, tc[10])

    # Interior glass
    gx0, gy0, gx1, gy1 = x0 + 2, y0 + 2, x0 + w - 3, y0 + h - 3
    cx = (gx0 + gx1) * 0.5
    cy = gy0 + (gy1 - gy0) * 0.58
    rx = max(1.0, (gx1 - gx0 + 1) * 0.55)
    ry = max(1.0, (gy1 - gy0 + 1) * 0.55)
    for yy in range(gy0, gy1 + 1):
        for xx in range(gx0, gx1 + 1):
            if lit:
                dist = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) ** 0.5
                if yy == gy0:
                    col = tc[14]
                elif dist < 0.48:
                    col = gd[1]
                elif dist < 0.82:
                    col = gd[0] if ((xx + yy) % 4 != 0) else tc[23]
                else:
                    col = tc[19]
            else:
                if yy == gy0:
                    col = bl[1]
                elif (xx - gx0) + (yy - gy0) in (1, 2):
                    col = bl[7] if ((xx - gx0) + (yy - gy0) == 1) else gy[14]
                else:
                    col = bl[3] if yy > (gy0 + gy1) // 2 else bl[1]
            cv.px(xx, yy, col)

    # Crossbars if wide/tall enough
    if w >= 10:
        mx = x0 + w // 2
        cv.vline(mx, y0 + 1, y0 + h - 2, tc[7])
    if h >= 10:
        my = y0 + h // 2
        cv.hline(x0 + 1, x0 + w - 2, my, tc[14])

    # Projecting stone sill + 1px drop shadow
    cv.hline(x0 - 1, x0 + w, y0 + h, gy[22])
    cv.hline(x0 - 1, x0 + w, y0 + h + 1, pl[2])
    cv.hline(x0, x0 + w, y0 + h + 2, tc[5])
    cv.vline(x0 + w, y0, y0 + h + 1, tc[5])


def _make_single_gable_set(
    pal: LoadedPalette,
    w_tiles: int,
    material: str,
    mat_ko: str,
) -> list[tuple[dict[str, Any], Image.Image]]:
    """Build matched `(cap, slope, front)` steep narrow gable trio for `(w_tiles, material)`."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]

    W = w_tiles * TILE_SIZE
    cx = (W - 1) * 0.5
    mid_l = W // 2 - 2

    # 1. `nr_gable_cap_<mat>_<w>w` (w x 2 = W x 32, role="gable_valley")
    #    True 3/4 receding `∧` North back-gable silhouette: apex at y=1 -> outer eaves at y=29,
    #    so y=29..31 is 100% opaque across x=0..W-1 while top 6x6 corners stay 100% transparent!
    cv_cap = Canvas(w_tiles, 2, pal)
    max_dx = cx
    cap_slope = 28.0 / max_dx  # dx=0 -> y=1, dx=max_dx -> y=29
    for x in range(W):
        dx = abs(x - cx)
        yt = 1 + int(round(dx * cap_slope))
        is_left = x < W // 2
        for y in range(yt, 32):
            if y == yt:
                # North back-verge trim edge (sunlit West vs shaded East)
                if material == "slate":
                    cv_cap.px(x, y, gy[18] if is_left else gy[2])
                elif material == "wood":
                    cv_cap.px(x, y, tc[21] if is_left else tc[5])
                else:
                    cv_cap.px(x, y, rd[12] if is_left else rd[3])
            elif y == yt + 1 and not (mid_l <= x <= mid_l + 3):
                if material == "slate":
                    cv_cap.px(x, y, bl_or := (pal.ramps["blue"][7] if is_left else gy[5]))
                elif material == "wood":
                    cv_cap.px(x, y, tc[15] if is_left else tc[7])
                else:
                    cv_cap.px(x, y, tc[22] if is_left else rd[6])
            else:
                cv_cap.px(x, y, _gable_roof_px(cv_cap, x, y, W, material))

    # Carved North ridge finial knob at `(mid_l..mid_l+3, y=0..3)`
    cv_cap.rect(mid_l + 1, 0, mid_l + 2, 1, gy[22] if material == "slate" else tc[23])
    cv_cap.px(mid_l, 1, tc[17] if material != "slate" else gy[16])
    cv_cap.px(mid_l + 3, 1, tc[6] if material != "slate" else gy[4])

    out.append((
        {
            "id": f"nr_gable_cap_{material}_{w_tiles}w",
            "name": f"좁은연립 {w_tiles}칸 {mat_ko} 북측 박공마루 캡",
            "role": "gable_valley",
            "w": w_tiles,
            "h": 2,
        },
        cv_cap.to_image(),
    ))

    # 2. `nr_gable_slope_<mat>_<w>w` (w x 1 = W x 16, role="gable_slope" — 8px Y-periodic!)
    cv_slp = Canvas(w_tiles, 1, pal)
    for y in range(16):
        for x in range(W):
            cv_slp.px(x, y, _gable_roof_px(cv_slp, x, y, W, material))
    out.append((
        {
            "id": f"nr_gable_slope_{material}_{w_tiles}w",
            "name": f"좁은연립 {w_tiles}칸 {mat_ko} 급경사 세로지붕 사면",
            "role": "gable_slope",
            "w": w_tiles,
            "h": 1,
        },
        cv_slp.to_image(),
    ))

    # 3. `nr_gable_front_<mat>_<w>w` (w x 3 = W x 48, role="gable_front")
    #    Steep northern-European bargeboard (`y=3` at peak -> `y=43` at outer eaves `x=0, W-1`,
    #    4px bargeboard `y=43..46` + corbel/tie-beam `y=47` -> 100% opaque across `x=0..W-1`!)
    cv_gf = Canvas(w_tiles, 3, pal)
    use_dark_plank_infill = (
        (material == "slate" and w_tiles == 5)
        or (material == "wood" and w_tiles == 4)
    )
    if use_dark_plank_infill:
        _paint_vertical_plank_bg(cv_gf, 0, 4, W - 1, 47, seed=100 + w_tiles * 7)
    else:
        _paint_plaster_bg(cv_gf, 0, 4, W - 1, 47, seed=200 + w_tiles * 11)

    # Moulded attic floor tie-beam across bottom of pediment (`y=45..47`)
    _paint_oak_beam_h(cv_gf, 0, W - 1, 45, height=3)
    # Outer corner/party-wall oak framing posts (`x=0..3` and `x=W-4..W-1` below eaves)
    _paint_oak_beam_v(cv_gf, 1, 38, 47, width=3)
    _paint_oak_beam_v(cv_gf, W - 4, 38, 47, width=3)

    front_slope = 40.0 / max_dx  # dx=0 -> y=3, dx=max_dx -> y=43 (43+4 = 47!)

    # Half-timber framing inside pediment (drawn BEFORE roof/bargeboard so bargeboard cleanly caps all beams!)
    collar_y = 24 if w_tiles == 4 else (22 if w_tiles == 5 else 21)
    _paint_oak_beam_h(cv_gf, 6, W - 7, collar_y, height=3)
    # King-post from apex down to collar beam (and down to bottom tie-beam when twin windows flank it!)
    if w_tiles in (5, 6) and material != "terra":
        _paint_oak_beam_v(cv_gf, W // 2 - 2, 6, 44, width=4)
        _paint_oak_brace_diag(cv_gf, 10, 44, W // 2 - 4, collar_y + 3)
        _paint_oak_brace_diag(cv_gf, W - 11, 44, W // 2 + 3, collar_y + 3)
    else:
        _paint_oak_beam_v(cv_gf, W // 2 - 2, 6, collar_y, width=4)
        _paint_oak_brace_diag(cv_gf, 10, 44, 21, collar_y + 3)
        _paint_oak_brace_diag(cv_gf, W - 11, 44, W - 22, collar_y + 3)
        if w_tiles >= 5:
            _paint_oak_beam_v(cv_gf, 18, collar_y + 2, 44, width=3)
            _paint_oak_beam_v(cv_gf, W - 21, collar_y + 2, 44, width=3)

    # Attic loft windows inside steep pediment
    if w_tiles == 4:
        # Single tall centered attic casement (`12x14`)
        _paint_attic_casement(cv_gf, W // 2 - 6, 28, 12, 13, lit=(material != "slate"))
    elif w_tiles == 5:
        if material == "terra":
            # Centered wide diamond-leaded guild loft casement (`18x13`)
            _paint_attic_casement(cv_gf, W // 2 - 9, 28, 18, 13, lit=True)
        else:
            # Twin narrow medieval loft casements flanking king-post (like Celianna Top-Row #1 & #2!)
            _paint_attic_casement(cv_gf, W // 2 - 17, 29, 11, 12, lit=True)
            _paint_attic_casement(cv_gf, W // 2 + 6, 29, 11, 12, lit=(material == "wood"))
    else:  # w_tiles == 6 (Apothecary slate & Tall Merchant terra!)
        # Upper herb-loft hoist beam / oculus above collar + twin rich 3F/attic mullioned windows below collar!
        cv_gf.rect(W // 2 - 4, 13, W // 2 + 3, 19, tc[6])
        cv_gf.rect(W // 2 - 3, 14, W // 2 + 2, 18, pal.ramps["gold"][1] if material == "slate" else pal.ramps["blue"][3])
        cv_gf.hline(W // 2 - 1, W // 2 + 1, 11, tc[21])  # projecting hoist beam!
        _paint_attic_casement(cv_gf, W // 2 - 22, 27, 14, 14, lit=True)
        _paint_attic_casement(cv_gf, W // 2 + 8, 27, 14, 14, lit=True)

    # Stamp steep roof slope + sculpted 4px projecting oak bargeboard + 2px soffit cast shadow!
    for x in range(W):
        dx = abs(x - cx)
        barge_y = 3 + int(round(dx * front_slope))
        is_left = x < W // 2
        for y in range(48):
            if y < barge_y:
                cv_gf.px(x, y, _gable_roof_px(cv_gf, x, y, W, material))
            elif y == barge_y:
                # Roof-to-bargeboard drip crease
                if material == "slate":
                    cv_gf.px(x, y, gy[3] if is_left else gy[1])
                elif material == "wood":
                    cv_gf.px(x, y, tc[7] if is_left else tc[4])
                else:
                    cv_gf.px(x, y, rd[6] if is_left else rd[3])
            elif y == barge_y + 1:
                # Sunlit/shaded top chamfer of projecting oak bargeboard
                cv_gf.px(x, y, tc[23] if is_left else tc[14])
            elif y == barge_y + 2:
                # Warm sculpted oak bargeboard face
                cv_gf.px(x, y, tc[15] if is_left else tc[9])
            elif y == barge_y + 3:
                # Dark timber bargeboard soffit
                cv_gf.px(x, y, tc[6] if is_left else tc[5])
            elif y == barge_y + 4 and y <= 44:
                # Crisp 1px soffit cast shadow onto pediment infill
                cv_gf.px(x, y, tc[5] if use_dark_plank_infill else pl[4])

    # Carved gothic apex drop-pendant at peak `(W//2 - 1 .. W//2, y=6..10)` & warm oak bargeboard end-consoles
    cv_gf.vline(W // 2 - 1, 6, 10, tc[21])
    cv_gf.vline(W // 2, 6, 10, tc[8])
    cv_gf.rect(0, 45, 2, 47, tc[15])
    cv_gf.vline(0, 45, 47, tc[21])
    cv_gf.hline(0, 2, 47, tc[6])
    cv_gf.rect(W - 3, 45, W - 1, 47, tc[8])
    cv_gf.vline(W - 1, 44, 47, tc[5])
    cv_gf.hline(W - 3, W - 1, 47, tc[5])

    out.append((
        {
            "id": f"nr_gable_front_{material}_{w_tiles}w",
            "name": f"좁은연립 {w_tiles}칸 {mat_ko} 급경사 앞박공 페디먼트",
            "role": "gable_front",
            "w": w_tiles,
            "h": 3,
        },
        cv_gf.to_image(),
    ))

    return out


def make_all_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    # 5w in all 3 materials (wood, slate, terra)
    out.extend(_make_single_gable_set(pal, 5, "wood", "원목널기와"))
    out.extend(_make_single_gable_set(pal, 5, "slate", "청회색슬레이트"))
    out.extend(_make_single_gable_set(pal, 5, "terra", "테라코타점토"))
    # 4w in all 3 materials (wood, slate, terra)
    out.extend(_make_single_gable_set(pal, 4, "wood", "원목널기와"))
    out.extend(_make_single_gable_set(pal, 4, "slate", "청회색슬레이트"))
    out.extend(_make_single_gable_set(pal, 4, "terra", "테라코타점토"))
    # 6w in slate (Apothecary) & terra (Merchant Guild)
    out.extend(_make_single_gable_set(pal, 6, "slate", "청회색슬레이트"))
    out.extend(_make_single_gable_set(pal, 6, "terra", "테라코타점토"))
    return out


# =============================================================================
# 2. SEAMLESS ROWHOUSE WALLS & PARTY-WALL PILASTERS (`stone1f`, `timber2f`, `plank2f`, `band`)
# =============================================================================


def make_stone1f_walls(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """6 parts (`l`, `mA`, `mB`, `r`, `party_r`, `party_l`) — 1x2 = 16x32 grounded medieval coursed stone."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    tc = pal.ramps["terracotta"]
    gr = pal.ramps["green"]

    def _fill_stone_span(cv: Canvas, xa: int, xb: int, *, alt: bool) -> None:
        # Top under-jetty cast shadow (`y=0..2`)
        for x in range(xa, xb + 1):
            cv.px(x, 0, gy[2])
            cv.px(x, 1, gy[5] if (x % 4 != 0) else gy[3])
            cv.px(x, 2, gy[10] if (x % 2 == 0) else pl[1])

        # 5 staggered dressed stone ashlar-cobble courses (`y=3..27`, 5px high each)
        # Vertical mortar joints chosen so x=0 and x=15 are NEVER split across tile seams!
        v_joints_even = (5, 11) if not alt else (4, 10)
        v_joints_odd = (2, 8, 13) if not alt else (3, 9, 13)
        for c_idx in range(5):
            y0 = 3 + c_idx * 5
            joints = v_joints_even if (c_idx % 2 == 0) else v_joints_odd
            for x in range(xa, xb + 1):
                is_vj = (x in joints) and (xa < x < xb)
                blk_id = sum(1 for j in joints if x > j) + c_idx * 5 + (17 if alt else 0)
                warm_stone = (blk_id % 3) == 1
                for dy in range(5):
                    y = y0 + dy
                    if dy == 4 or is_vj:
                        col = gy[4] if dy == 4 else gy[6]
                    elif dy == 0:
                        col = pl[5] if warm_stone else gy[19]
                    elif dy == 1:
                        col = pl[3] if warm_stone else gy[16]
                    elif dy == 2:
                        col = pl[2] if warm_stone else gy[14]
                    else:
                        col = pl[0] if warm_stone else gy[10]
                    cv.px(x, y, col)

        if alt:
            # Subtle damp street-level moss tuft near plinth
            for mx, my, gi in [(6, 26, 1), (7, 26, 2), (7, 27, 0), (8, 27, 1)]:
                if xa <= mx <= xb:
                    cv.px(mx, my, gr[gi])

        # Grounded dark stone street plinth (`y=28..31`, mean L ~ 52 <= 95 -> passes Gate P8!)
        for x in range(xa, xb + 1):
            j_pl = (x % 8) == 4
            cv.px(x, 28, gy[16] if not j_pl else gy[8])
            cv.px(x, 29, gy[9] if not j_pl else gy[4])
            cv.px(x, 30, gy[4])
            cv.px(x, 31, gy[1] if (x % 3 != 0) else tc[3])

    specs = [
        ("nr_wall_stone1f_l", "좁은연립 1층 석조 좌측 외벽", "wall_left", "outer_l", False),
        ("nr_wall_stone1f_mA", "좁은연립 1층 석조 중앙벽 A", "wall_mid", "mid", False),
        ("nr_wall_stone1f_mB", "좁은연립 1층 석조 중앙벽 B", "wall_mid", "mid", True),
        ("nr_wall_stone1f_r", "좁은연립 1층 석조 우측 외벽", "wall_right", "outer_r", False),
        ("nr_wall_stone1f_party_r", "좁은연립 1층 맞벽 석조기둥 우측", "wall_right", "party_r", False),
        ("nr_wall_stone1f_party_l", "좁은연립 1층 맞벽 석조기둥 좌측", "wall_left", "party_l", True),
    ]
    for pid, ko, role, mode, alt in specs:
        cv = Canvas(1, 2, pal)
        xa = 2 if mode == "outer_l" else 0
        xb = 13 if mode == "outer_r" else 15
        _fill_stone_span(cv, xa, xb, alt=alt)

        if mode == "outer_l":
            # Sunlit dressed stone corner quoins (`x=2..5`)
            for qy in range(3, 28):
                long_q = ((qy - 3) // 5) % 2 == 0
                qw = 4 if long_q else 3
                mortar = ((qy - 3) % 5) == 4
                for qx in range(2, 2 + qw):
                    if mortar:
                        cv.px(qx, qy, gy[5])
                    elif qx == 2:
                        cv.px(qx, qy, gy[22])
                    elif qx == 2 + qw - 1:
                        cv.px(qx, qy, gy[9])
                    else:
                        cv.px(qx, qy, pl[4] if ((qy - 3) % 5 == 0) else gy[17])
            cv.vline(2, 28, 30, gy[15])
        elif mode == "outer_r":
            # Shaded East corner quoins (`x=10..13`)
            for qy in range(3, 28):
                long_q = ((qy - 3) // 5) % 2 == 0
                qw = 4 if long_q else 3
                mortar = ((qy - 3) % 5) == 4
                for qx in range(14 - qw, 14):
                    if mortar or qx == 13:
                        cv.px(qx, qy, gy[2])
                    elif qx == 14 - qw:
                        cv.px(qx, qy, gy[14])
                    else:
                        cv.px(qx, qy, gy[7])
            cv.vline(13, 28, 31, gy[1])
        elif mode == "party_r":
            # Right half of shared 6px stone party-wall pilaster (`x=12..15`, 100% opaque!)
            for py in range(0, 32):
                mortar = (py in (0, 28, 31)) or (3 <= py <= 27 and ((py - 3) % 6 == 5))
                cv.px(12, py, gy[7] if not mortar else gy[4])
                cv.px(13, py, gy[14] if not mortar else gy[5])
                cv.px(14, py, gy[9] if not mortar else gy[3])
                cv.px(15, py, gy[1])  # crisp 1px architectural party-seam groove!
        elif mode == "party_l":
            # Left half of shared 6px stone party-wall pilaster (`x=0..3`, 100% opaque!)
            for py in range(0, 32):
                mortar = (py in (0, 28, 31)) or (3 <= py <= 27 and ((py - 3) % 6 == 5))
                cv.px(0, py, gy[20] if not mortar else gy[6])  # sunlit West bevel right beside party seam!
                cv.px(1, py, pl[4] if not mortar else gy[6])
                cv.px(2, py, gy[12] if not mortar else gy[4])
                cv.px(3, py, gy[5])  # 1px pilaster step shadow onto wall

        out.append(({"id": pid, "name": ko, "role": role, "w": 1, "h": 2, "grounded": True}, cv.to_image()))
    return out


def make_upper_walls(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """12 parts: 6 `nr_wall_timber2f_*` (cream plaster + oak posts) + 6 `nr_wall_plank2f_*` (vertical oak staves)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]

    for family, fam_ko, is_plank in [
        ("timber2f", "회벽하프팀버", False),
        ("plank2f", "세로참나무판벽", True),
    ]:
        specs = [
            (f"nr_wall_{family}_l", f"좁은연립 2층 {fam_ko} 좌측 외벽", "wall_left", "outer_l", False),
            (f"nr_wall_{family}_mA", f"좁은연립 2층 {fam_ko} 중앙벽 A", "wall_mid", "mid", False),
            (f"nr_wall_{family}_mB", f"좁은연립 2층 {fam_ko} 중앙벽 B", "wall_mid", "mid", True),
            (f"nr_wall_{family}_r", f"좁은연립 2층 {fam_ko} 우측 외벽", "wall_right", "outer_r", False),
            (f"nr_wall_{family}_party_r", f"좁은연립 2층 {fam_ko} 맞벽 우측", "wall_right", "party_r", False),
            (f"nr_wall_{family}_party_l", f"좁은연립 2층 {fam_ko} 맞벽 좌측", "wall_left", "party_l", True),
        ]
        for pid, ko, role, mode, diag_brace in specs:
            cv = Canvas(1, 2, pal)
            xa = 2 if mode == "outer_l" else 0
            xb = 13 if mode == "outer_r" else 15

            if is_plank:
                _paint_vertical_plank_bg(cv, xa, 0, xb, 31, seed=81 if not diag_brace else 97)
            else:
                _paint_plaster_bg(cv, xa, 0, xb, 31, seed=41 if not diag_brace else 59)

            # Top header beam (`y=0..2`), mid horizontal waist rail (`y=15..17`), bottom sill beam (`y=29..31`)
            _paint_oak_beam_h(cv, xa, xb, 0, height=3)
            _paint_oak_beam_h(cv, xa, xb, 15, height=3)
            _paint_oak_beam_h(cv, xa, xb, 29, height=3)

            # Shared tile-boundary vertical oak studs (`x=0..1` and `x=14..15` on `mid` tiles -> aligns with `tc_win_twin_post_*`!)
            if mode == "mid":
                cv.vline(0, 3, 28, tc[9])
                cv.vline(1, 3, 28, tc[5])
                if not is_plank:
                    cv.vline(2, 3, 28, pl[6])
                cv.vline(14, 3, 28, tc[16])
                cv.vline(15, 3, 28, tc[10])
                if diag_brace:
                    _paint_oak_brace_diag(cv, 2, 28, 12, 18)
            elif mode == "outer_l":
                _paint_oak_beam_v(cv, 2, 0, 31, width=4)
                cv.vline(14, 3, 28, tc[16])
                cv.vline(15, 3, 28, tc[10])
            elif mode == "outer_r":
                cv.vline(0, 3, 28, tc[9])
                cv.vline(1, 3, 28, tc[5])
                _paint_oak_beam_v(cv, 10, 0, 31, width=4)
                cv.vline(13, 0, 31, tc[4])
            elif mode == "party_r":
                cv.vline(0, 3, 28, tc[9])
                cv.vline(1, 3, 28, tc[5])
                # Heavy shared oak party-post right half (`x=12..15`)
                cv.vline(12, 0, 31, tc[14])
                cv.vline(13, 0, 31, tc[10])
                cv.vline(14, 0, 31, tc[7])
                cv.vline(15, 0, 31, gy[1])  # crisp party-wall seam line
            elif mode == "party_l":
                # Heavy shared oak party-post left half (`x=0..3`)
                cv.vline(0, 0, 31, tc[21])
                cv.vline(1, 0, 31, tc[15])
                cv.vline(2, 0, 31, tc[9])
                cv.vline(3, 0, 31, tc[5])
                cv.vline(14, 3, 28, tc[16])
                cv.vline(15, 3, 28, tc[10])

            out.append(({"id": pid, "name": ko, "role": role, "w": 1, "h": 2}, cv.to_image()))
    return out


def make_jetty_bands(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """5 parts (`l`, `m`, `r`, `party_r`, `party_l`) — 1x1 = 16x16 overhanging medieval jetty floor beam."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]

    specs = [
        ("nr_band_oak_l", "좁은연립 돌출 목조 층간보 좌측", "band_left", "outer_l"),
        ("nr_band_oak_m", "좁은연립 돌출 목조 층간보 중앙", "band_mid", "mid"),
        ("nr_band_oak_r", "좁은연립 돌출 목조 층간보 우측", "band_right", "outer_r"),
        ("nr_band_oak_party_r", "좁은연립 돌출 목조 맞벽 층간보 우측", "band_right", "party_r"),
        ("nr_band_oak_party_l", "좁은연립 돌출 목조 맞벽 층간보 좌측", "band_left", "party_l"),
    ]
    for pid, ko, role, mode in specs:
        cv = Canvas(1, 1, pal)
        # Upper projecting jetty beam (`y=0..8`) overhangs by 1px more than wall on outer ends (`x=1..14`)!
        xa_top = 1 if mode == "outer_l" else 0
        xb_top = 14 if mode == "outer_r" else 15
        xa_bot = 2 if mode == "outer_l" else 0
        xb_bot = 13 if mode == "outer_r" else 15

        for x in range(xa_top, xb_top + 1):
            peg = (x % 8) in (2, 6)
            cv.px(x, 0, tc[6])
            cv.px(x, 1, tc[23] if not peg else pl[5])
            cv.px(x, 2, tc[17] if not peg else tc[21])
            cv.px(x, 3, tc[14])
            cv.px(x, 4, tc[8])
            # Carved projecting joist-end dentils (`y=5..8`)
            joist = (x % 4) in (1, 2)
            cv.px(x, 5, tc[21] if joist else tc[6])
            cv.px(x, 6, pl[3] if joist else tc[5])
            cv.px(x, 7, tc[14] if joist else tc[4])
            cv.px(x, 8, tc[6])

        # Lower corbelled stone/timber frieze (`y=9..15`) transitioning into 1F wall
        for x in range(xa_bot, xb_bot + 1):
            corbel = (x % 8) in (1, 2)
            cv.px(x, 9, tc[4])
            cv.px(x, 10, tc[10] if corbel else gy[7])
            cv.px(x, 11, tc[14] if corbel else gy[12])
            cv.px(x, 12, tc[8] if corbel else gy[15])
            cv.px(x, 13, gy[10])
            cv.px(x, 14, gy[6])
            cv.px(x, 15, gy[3])

        if mode == "outer_l":
            cv.vline(1, 1, 8, tc[21])
            cv.vline(2, 9, 15, gy[18])
        elif mode == "outer_r":
            cv.vline(14, 1, 8, tc[4])
            cv.vline(13, 9, 15, gy[2])
        elif mode == "party_r":
            cv.vline(13, 0, 15, tc[14])
            cv.vline(14, 0, 15, tc[8])
            cv.vline(15, 0, 15, gy[1])
        elif mode == "party_l":
            cv.vline(0, 0, 15, tc[22])
            cv.vline(1, 0, 15, tc[15])
            cv.vline(2, 0, 15, tc[7])

        out.append(({"id": pid, "name": ko, "role": role, "w": 1, "h": 1}, cv.to_image()))
    return out


# =============================================================================
# 3. OVERHANGING TIMBER ENTRY HOODS, RIBBON WINDOWS & STONE CHIMNEYS
# =============================================================================


def make_hoods_windows_chimneys(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gd = pal.ramps["gold"]

    # 1-3. Overhanging Timber Entry Hoods (`nr_hood_{wood,slate,terra}_2w`, 2x1 = 32x16, role="porch_mid")
    #      Symmetric left/right silhouette (`x=0` and `x=31` opaque on `y=5..12`) -> Gate P3 mismatch = 0!
    #      Stamped on `y_band` directly above `2x2` doorway -> zero door-swing clipping!
    for mat, mat_ko in [("wood", "원목"), ("slate", "슬레이트"), ("terra", "테라코타")]:
        cv_hd = Canvas(2, 1, pal)
        # Sloped 3/4 canopy (`y=1..10`) flaring symmetrically from `x=3..28` at `y=1` out to `x=0..31` at `y=5..10`
        for y in range(1, 11):
            inset = max(0, 5 - y)
            xa, xb = inset, 31 - inset
            for x in range(xa, xb + 1):
                plank_split = (x % 4) == 0
                is_west_bevel = x <= xa + 1
                is_east_bevel = x >= xb - 1
                if y == 1:
                    col = gy[18] if mat == "slate" else pl[4]  # lead/timber wall flashing
                elif is_west_bevel:
                    col = bl[7] if mat == "slate" else tc[23]
                elif is_east_bevel:
                    col = gy[2] if mat == "slate" else (rd[4] if mat == "terra" else tc[5])
                else:
                    if mat == "wood":
                        if y in (4, 8):
                            col = tc[7] if plank_split else tc[10]
                        elif y in (2, 5, 9):
                            col = tc[14] if plank_split else tc[23]
                        else:
                            col = tc[10] if plank_split else tc[17]
                    elif mat == "slate":
                        if y in (4, 8):
                            col = bl[1] if plank_split else gy[4]
                        elif y in (2, 5, 9):
                            col = gy[11] if plank_split else gy[18]
                        else:
                            col = bl[3] if plank_split else gy[14]
                    else:  # terra
                        if y in (4, 8):
                            col = rd[4] if plank_split else rd[7]
                        elif y in (2, 5, 9):
                            col = rd[11] if plank_split else tc[22]
                        else:
                            col = rd[8] if plank_split else rd[13]
                cv_hd.px(x, y, col)

        # Sculpted overhanging oak fascia beam (`y=11..12` across full `x=0..31`)
        for x in range(32):
            peg = (x % 6) == 3
            cv_hd.px(x, 11, tc[23] if peg else (tc[17] if x < 24 else tc[11]))
            cv_hd.px(x, 12, tc[7] if x < 24 else tc[5])

        # Twin carved oak corbel brackets (`x=2..6` and `x=25..29`, `y=13..15`) + deep soffit shadow (`x=7..24, y=13..14`)
        cv_hd.rect(7, 13, 24, 14, tc[2])
        for bx0, is_l in [(2, True), (25, False)]:
            cv_hd.rect(bx0, 13, bx0 + 4, 15, tc[8] if is_l else tc[6])
            cv_hd.vline(bx0, 13, 15, tc[21] if is_l else tc[14])
            cv_hd.vline(bx0 + 4, 13, 15, tc[5])
            cv_hd.px(bx0 + 2, 14, gy[16])  # iron bracket rivet

        out.append((
            {
                "id": f"nr_hood_{mat}_2w",
                "name": f"좁은연립 2칸 돌출 {mat_ko} 현관 차양후드",
                "role": "porch_mid",
                "w": 2,
                "h": 1,
            },
            cv_hd.to_image(),
        ))

    # 4. `nr_win_mullion_3w` (3x2 = 48x32, role="window")
    #    3-bay continuous medieval mullioned ribbon casement (centers `x=1..3` on `5w` rowhouse!)
    cv_w3 = Canvas(3, 2, pal)
    # Segmented stone/oak lintel (`x=4..43, y=4..6`)
    cv_w3.hline(4, 43, 4, tc[21])
    cv_w3.hline(4, 43, 5, tc[14])
    cv_w3.hline(4, 43, 6, tc[6])
    # Outer oak frame (`x=5..42, y=7..22`)
    cv_w3.rect(5, 7, 42, 22, tc[6])
    cv_w3.rect(6, 8, 41, 21, tc[10])
    # 3 warm candlelit leaded casement bays (`x=7..16`, `x=19..28`, `x=31..40`) separated by sculpted 2px oak mullions!
    for bx0 in (7, 19, 31):
        cx_b, cy_b = bx0 + 4.5, 15.0
        for yy in range(9, 21):
            for xx in range(bx0, bx0 + 10):
                d = (((xx - cx_b) / 5.2) ** 2 + ((yy - cy_b) / 6.2) ** 2) ** 0.5
                if yy == 9:
                    col = tc[14]
                elif ((xx + yy) % 4 == 0) and d > 0.55:
                    col = tc[19]  # subtle diamond lead-came lattice!
                elif d < 0.45:
                    col = gd[1]
                elif d < 0.78:
                    col = gd[0]
                else:
                    col = tc[22]
                cv_w3.px(xx, yy, col)
        # Horizontal transom bar across each bay
        cv_w3.hline(bx0, bx0 + 9, 14, tc[15])
        cv_w3.hline(bx0, bx0 + 9, 15, tc[7])
    # Sculpted vertical mullions (`x=17..18` & `x=29..30`)
    for mx in (17, 29):
        cv_w3.vline(mx, 7, 22, tc[17])
        cv_w3.vline(mx + 1, 7, 22, tc[7])
    # Continuous projecting stone sill + corbel blocks (`x=3..44, y=22..25`)
    cv_w3.hline(3, 44, 22, gy[23])
    cv_w3.hline(3, 44, 23, pl[4])
    cv_w3.hline(3, 44, 24, gy[9])
    for kx in (6, 17, 29, 40):
        cv_w3.rect(kx, 25, kx + 1, 26, tc[6])
    cv_w3.add_wall_shadow(tc[2])
    out.append((
        {
            "id": "nr_win_mullion_3w",
            "name": "좁은연립 3칸 연속 멀리언 납유리 리본창",
            "role": "window",
            "w": 3,
            "h": 2,
        },
        cv_w3.to_image(),
    ))

    # 5. `nr_win_narrow_shop_1w` (1x2 = 16x32, role="window")
    #    Compact 1w medieval shop casement (`x=3..12`) with warm lit panes & iron hinge sill
    cv_w1 = Canvas(1, 2, pal)
    cv_w1.hline(3, 12, 5, gy[22])
    cv_w1.hline(3, 12, 6, pl[3])
    cv_w1.rect(4, 7, 11, 21, tc[6])
    cv_w1.rect(5, 8, 10, 20, tc[10])
    for yy in range(9, 20):
        for xx in range(6, 10):
            if yy == 9:
                cv_w1.px(xx, yy, tc[15])
            elif yy == 14:
                cv_w1.px(xx, yy, tc[8])
            elif 11 <= yy <= 17 and xx in (7, 8):
                cv_w1.px(xx, yy, gd[1] if yy != 13 else gd[0])
            else:
                cv_w1.px(xx, yy, tc[22])
    cv_w1.hline(3, 12, 21, gy[23])
    cv_w1.hline(3, 12, 22, pl[3])
    cv_w1.hline(4, 11, 23, gy[8])
    cv_w1.add_wall_shadow(tc[2])
    out.append((
        {
            "id": "nr_win_narrow_shop_1w",
            "name": "좁은연립 1칸 세로 상점 격자창",
            "role": "window",
            "w": 1,
            "h": 2,
        },
        cv_w1.to_image(),
    ))

    # 6. `nr_chimney_stone_2x2` (2x2 = 32x32, role="chimney_topdown" — passes Gate P9!)
    #    Single-flue dressed medieval limestone hood chimney (like Celianna Top-Row #1/#3/#4!)
    cv_ch1 = Canvas(2, 2, pal)
    cl, cr = 9, 22
    cv_ch1.hline(cl + 1, cr - 1, 2, gy[17])
    cv_ch1.hline(cl + 2, cr - 4, 2, gy[22])
    for fy in (3, 4, 5):
        cv_ch1.px(cl, fy, gy[18])
        cv_ch1.px(cl + 1, fy, gy[22])
        cv_ch1.hline(cl + 2, cr - 3, fy, gy[0])  # dark soot flue L=38.9 <= 50!
        cv_ch1.px(cr - 2, fy, gy[13])
        cv_ch1.px(cr - 1, fy, gy[8])
        cv_ch1.px(cr, fy, gy[4])
    cv_ch1.hline(cl, cr, 6, gy[19])
    cv_ch1.hline(cl + 1, cr - 3, 6, gy[24])  # sunlit stone rim L=221 >= 95!
    cv_ch1.px(cr, 6, gy[7])
    cv_ch1.hline(cl, cr, 7, pl[4])
    cv_ch1.hline(cl + 1, cr - 1, 8, gy[5])
    # Coursed stone shaft (`x=10..21, y=9..28`) + diagonal `╲` roof-hugging lead flashing skirt!
    for sy in range(9, 29):
        mortar_h = ((sy - 9) % 4) == 3
        for sx in range(10, 22):
            max_sy = 23 + (sx - 10) // 2
            if sy > max_sy:
                continue
            if sy == max_sy:
                cv_ch1.px(sx, sy, gy[2] if sx >= 16 else gy[4])
            elif sy == max_sy - 1:
                cv_ch1.px(sx, sy, gy[5] if sx >= 17 else gy[8])
            elif sx >= 18:
                col = gy[3] if (sx == 21 or mortar_h) else gy[7]
                cv_ch1.px(sx, sy, col)
            elif mortar_h or (sx == 14 and ((sy - 9) // 4) % 2 == 0) or (sx in (12, 16) and ((sy - 9) // 4) % 2 == 1):
                cv_ch1.px(sx, sy, gy[6])
            elif sx == 10:
                cv_ch1.px(sx, sy, gy[20])
            else:
                col = pl[5] if ((sy - 9) % 4 == 0) else gy[16]
                cv_ch1.px(sx, sy, col)
    out.append((
        {
            "id": "nr_chimney_stone_2x2",
            "name": "좁은연립 중세 석조 사각 굴뚝",
            "role": "chimney_topdown",
            "w": 2,
            "h": 2,
        },
        cv_ch1.to_image(),
    ))

    # 7. `nr_chimney_twinpot_2x2` (2x2 = 32x32, role="chimney_topdown" — passes Gate P9!)
    #    Twin terracotta-pot & stone chimney stack (directly inspired by Celianna Top-Row #2!)
    cv_ch2 = Canvas(2, 2, pal)
    # Twin octagonal terracotta flue pots at `x=9..14` & `x=17..22`, `y=2..8`
    for px0 in (9, 17):
        cv_ch2.hline(px0 + 1, px0 + 4, 2, tc[22])
        for fy in (3, 4):
            cv_ch2.px(px0, fy, tc[21])
            cv_ch2.hline(px0 + 1, px0 + 4, fy, gy[0])  # dark soot hole L=38.9 <= 50!
            cv_ch2.px(px0 + 5, fy, rd[5])
        cv_ch2.hline(px0, px0 + 5, 5, pl[6])  # bright rim L > 190 >= 95!
        cv_ch2.px(px0 + 5, 5, rd[7])
        for py in (6, 7, 8):
            cv_ch2.px(px0, py, tc[21])
            cv_ch2.px(px0 + 1, py, tc[23] if py == 6 else tc[17])
            cv_ch2.px(px0 + 2, py, rd[12])
            cv_ch2.px(px0 + 3, py, rd[9])
            cv_ch2.px(px0 + 4, py, rd[6])
            cv_ch2.px(px0 + 5, py, rd[3])
    # Stone cap slab (`x=8..23, y=9..11`) + coursed stone shaft (`x=9..22, y=12..27`)
    cv_ch2.hline(8, 23, 9, gy[23])
    cv_ch2.hline(8, 23, 10, pl[4])
    cv_ch2.hline(19, 23, 10, gy[9])
    cv_ch2.hline(9, 22, 11, gy[5])
    for sy in range(12, 27):
        mortar_h = ((sy - 12) % 4) == 3
        for sx in range(9, 23):
            if sx >= 19:
                col = gy[3] if (sx == 22 or mortar_h) else gy[7]
            elif mortar_h or (sx == 15 and ((sy - 12) // 4) % 2 == 0) or (sx in (12, 17) and ((sy - 12) // 4) % 2 == 1):
                col = gy[6]
            elif sx == 9:
                col = gy[20]
            else:
                col = pl[4] if ((sy - 12) % 4 == 0) else gy[15]
            cv_ch2.px(sx, sy, col)
    cv_ch2.hline(9, 22, 27, gy[5])
    cv_ch2.hline(17, 22, 27, gy[3])
    cv_ch2.hline(11, 20, 28, gy[2])
    out.append((
        {
            "id": "nr_chimney_twinpot_2x2",
            "name": "좁은연립 쌍연통 테라코타·석조 굴뚝",
            "role": "chimney_topdown",
            "w": 2,
            "h": 2,
        },
        cv_ch2.to_image(),
    ))

    return out


# =============================================================================
# 4. RECIPES FOR THE 3 DISTINCT NARROW ROWHOUSE BUILDS
# =============================================================================


def _stamp_row_span(
    stamps: list[dict[str, Any]],
    *,
    x0: int,
    w: int,
    y: int,
    prefix: str,
    left_party: bool,
    right_party: bool,
    has_ab: bool = True,
) -> None:
    """Stamp horizontal wall or band span `[x0 .. x0 + w - 1]` choosing outer vs party-wall edges!"""
    l_id = f"{prefix}_party_l" if left_party else f"{prefix}_l"
    r_id = f"{prefix}_party_r" if right_party else f"{prefix}_r"
    stamps.append({"part": l_id, "x": x0, "y": y})
    for i in range(1, w - 1):
        if has_ab:
            m_id = f"{prefix}_mA" if (i % 2 == 1) else f"{prefix}_mB"
        else:
            m_id = f"{prefix}_m"
        stamps.append({"part": m_id, "x": x0 + i, "y": y})
    stamps.append({"part": r_id, "x": x0 + w - 1, "y": y})


def build_three_rowhouse_recipes() -> list[BuildingRecipe]:
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # 1. `house_01_rowhouse_trio` (15w x 11h = 240x176):
    #    Linked street block of 3 distinct narrow 5w medieval front-gable townhouses side-by-side:
    #      - West (x=0..4, 5w): Warm Wood Plank-Tile roof + cream half-timber 2F + Window-Left / Door-Right
    #      - Center (x=5..9, 5w): Deep Slate-Blue roof + dark vertical-plank 2F + 3w ribbon window + Door-Left / Window-Right
    #      - East (x=10..14, 5w): Terracotta Clay roof + cream half-timber 2F + Door-Left / Shuttered-Window-Right
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = []

    # Lower-layer Base Roofs, Walls & Jetty Bands across all 3 linked 5w houses
    trio_specs = [
        # (x0, mat, wall2f_prefix, left_party, right_party)
        (0, "wood", "nr_wall_timber2f", False, True),
        (5, "slate", "nr_wall_plank2f", True, True),
        (10, "terra", "nr_wall_timber2f", True, False),
    ]
    for x0, mat, w2_pref, lp, rp in trio_specs:
        st1.append({"part": f"nr_gable_cap_{mat}_5w", "x": x0, "y": 0})
        st1.append({"part": f"nr_gable_slope_{mat}_5w", "x": x0, "y": 2})
        st1.append({"part": f"nr_gable_front_{mat}_5w", "x": x0, "y": 3})
        _stamp_row_span(st1, x0=x0, w=5, y=6, prefix=w2_pref, left_party=lp, right_party=rp, has_ab=True)
        _stamp_row_span(st1, x0=x0, w=5, y=8, prefix="nr_band_oak", left_party=lp, right_party=rp, has_ab=False)
        _stamp_row_span(st1, x0=x0, w=5, y=9, prefix="nr_wall_stone1f", left_party=lp, right_party=rp, has_ab=True)

    # Upper-layer Chimneys on the 3 roofs
    st1.append({"part": "nr_chimney_stone_2x2", "x": 3, "y": 0})
    st1.append({"part": "nr_chimney_twinpot_2x2", "x": 6, "y": 0})
    st1.append({"part": "nr_chimney_stone_2x2", "x": 13, "y": 0})

    # Upper-layer 2F Windows (balanced per 5w gable!)
    # West (x=0..4): twin 1w lit casements at x=1 and x=3
    st1.append({"part": "tc_win_casement_lit_1w", "x": 1, "y": 6})
    st1.append({"part": "tc_win_casement_lit_1w", "x": 3, "y": 6})
    # Center (x=5..9): centered 3w continuous medieval mullioned ribbon window at x=6..8!
    st1.append({"part": "nr_win_mullion_3w", "x": 6, "y": 6})
    # East (x=10..14): twin 1w casements at x=11 and x=13
    st1.append({"part": "tc_win_casement_lit_1w", "x": 11, "y": 6})
    st1.append({"part": "tc_win_casement_day_1w", "x": 13, "y": 6})

    # Upper-layer Overhanging Timber Entry Hoods on `y=8` jetty band
    st1.append({"part": "nr_hood_wood_2w", "x": 2, "y": 8})
    st1.append({"part": "nr_hood_slate_2w", "x": 6, "y": 8})
    st1.append({"part": "nr_hood_terra_2w", "x": 11, "y": 8})

    # Upper-layer Asymmetric 1F Windows, 3 Doorway Cavities, & Street Lanterns (`y=9..10`)
    # West (x=0..4): Window Left (x=0..1) + Arched Door Right (x=2..3) + Lit Lantern (x=4)
    st1.append({"part": "tc_win_leaded_tavern_2w", "x": 0, "y": 9})
    st1.append({"part": "cavity_arch_2x2", "x": 2, "y": 9})
    st1.append({"part": "addon_lantern_lit", "x": 4, "y": 9})

    # Center (x=5..9): Lantern (x=5) + Double Guild Door Left (x=6..7) + Lit Flowerbox Window Right (x=8..9)
    st1.append({"part": "addon_lantern_lit", "x": 5, "y": 9})
    st1.append({"part": "cavity_double_2x2", "x": 6, "y": 9})
    st1.append({"part": "tc_win_flowerbox_lit_2w", "x": 8, "y": 9})

    # East (x=10..14): Lantern (x=10) + Arched Door Left (x=11..12) + Shuttered Window Right (x=13..14)
    st1.append({"part": "addon_lantern_off", "x": 10, "y": 9})
    st1.append({"part": "cavity_arch_2x2", "x": 11, "y": 9})
    st1.append({"part": "tc_win_shutter_louver_2w", "x": 13, "y": 9})

    recipes.append(
        BuildingRecipe(
            id="house_01_rowhouse_trio",
            name="3색 지붕 중세 세로박공 연립 상가 블록 (15w 3연동)",
            style="07_narrow_rowhouses",
            archetype="rowhouse_trio",
            mood="lively_street",
            width=15,
            height=11,
            stamps=tuple(st1),
            door_events=(
                DoorEventSpec(
                    x=2,
                    y=9,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
                DoorEventSpec(
                    x=6,
                    y=9,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
                DoorEventSpec(
                    x=11,
                    y=9,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
            ),
            door={"dx": 6, "dy": 10, "w": 2, "h": 1},
            tags=("07_narrow_rowhouses", "layered-2l", "rowhouse_trio", "3-color-street"),
            params={"w": 15, "units": 3, "unitWidth": 5, "stories": 2},
        )
    )

    # -------------------------------------------------------------------------
    # 2. `house_02_tall_apothecary` (6w x 14h = 96x224):
    #    6w tall 3-story steep narrow apothecary gable house with stone chimney & shop awning!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = []
    # Steep slate-blue apothecary gable + deep roof
    st2.append({"part": "nr_gable_cap_slate_6w", "x": 0, "y": 0})
    st2.append({"part": "nr_gable_slope_slate_6w", "x": 0, "y": 2})
    st2.append({"part": "nr_gable_front_slate_6w", "x": 0, "y": 3})
    # 3F dark vertical oak-plank herb-drying laboratory (`y=6..7`) + jetty band (`y=8`)
    _stamp_row_span(st2, x0=0, w=6, y=6, prefix="nr_wall_plank2f", left_party=False, right_party=False, has_ab=True)
    _stamp_row_span(st2, x0=0, w=6, y=8, prefix="nr_band_oak", left_party=False, right_party=False, has_ab=False)
    # 2F cream half-timbered residence (`y=9..10`) + jetty band (`y=11`)
    _stamp_row_span(st2, x0=0, w=6, y=9, prefix="nr_wall_timber2f", left_party=False, right_party=False, has_ab=True)
    _stamp_row_span(st2, x0=0, w=6, y=11, prefix="nr_band_oak", left_party=False, right_party=False, has_ab=False)
    # 1F stone apothecary shopfront (`y=12..13`)
    _stamp_row_span(st2, x0=0, w=6, y=12, prefix="nr_wall_stone1f", left_party=False, right_party=False, has_ab=True)

    # Upper overlays: Twin-pot stone chimney, 3F/2F/1F windows, shop awning, overhanging entry hood, door cavity
    st2.append({"part": "nr_chimney_twinpot_2x2", "x": 4, "y": 0})
    # 3F windows
    st2.append({"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 6})
    st2.append({"part": "tc_win_ajar_laundry_2w", "x": 3, "y": 6})
    # 2F windows (3/4 projecting oriel bay + herb flowerbox!)
    st2.append({"part": "tc_win_oriel_bay_2w", "x": 1, "y": 9})
    st2.append({"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 9})
    # Overhanging slate entry hood above right-side door (`x=3..4, y=11`)
    st2.append({"part": "nr_hood_slate_2w", "x": 3, "y": 11})
    # 1F Shop awning window on left (`x=1..2`) + Arched oak door on right (`x=3..4`) + Lit lantern (`x=0`)
    st2.append({"part": "addon_lantern_lit", "x": 0, "y": 12})
    st2.append({"part": "tc_win_shop_awning_2w", "x": 1, "y": 12})
    st2.append({"part": "cavity_arch_2x2", "x": 3, "y": 12})

    recipes.append(
        BuildingRecipe(
            id="house_02_tall_apothecary",
            name="고층 3층 급경사 슬레이트 약초상점 박공관 (6w 3층)",
            style="07_narrow_rowhouses",
            archetype="tall_apothecary",
            mood="apothecary_lit",
            width=6,
            height=14,
            stamps=tuple(st2),
            door_events=(
                DoorEventSpec(
                    x=3,
                    y=12,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
            ),
            door={"dx": 3, "dy": 13, "w": 2, "h": 1},
            tags=("07_narrow_rowhouses", "layered-2l", "tall_apothecary", "3-story"),
            params={"w": 6, "stories": 3, "roof": "slate"},
        )
    )

    # -------------------------------------------------------------------------
    # 3. `house_03_narrow_double` (10w x 12h = 160x192):
    #    10w pair of staggered-height narrow front-gable merchant houses!
    #      - Left (x=0..3, 4w, y=2..11 = 10h): 2-story Warm Wood super-narrow craft-merchant house
    #      - Right (x=4..9, 6w, y=0..11 = 12h): Taller Terracotta Clay guild merchant house (32px higher ridge!)
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = []

    # Left 4w Craft-Merchant House (`x=0..3`, `y=2..11`, party wall on right `x=3`!)
    st3.append({"part": "nr_gable_cap_wood_4w", "x": 0, "y": 2})
    st3.append({"part": "nr_gable_front_wood_4w", "x": 0, "y": 4})
    _stamp_row_span(st3, x0=0, w=4, y=7, prefix="nr_wall_plank2f", left_party=False, right_party=True, has_ab=True)
    _stamp_row_span(st3, x0=0, w=4, y=9, prefix="nr_band_oak", left_party=False, right_party=True, has_ab=False)
    _stamp_row_span(st3, x0=0, w=4, y=10, prefix="nr_wall_stone1f", left_party=False, right_party=True, has_ab=True)

    # Right 6w Taller Guild Merchant House (`x=4..9`, `y=0..11`, party wall on left `x=4` from `y=6..11`!)
    st3.append({"part": "nr_gable_cap_terra_6w", "x": 4, "y": 0})
    st3.append({"part": "nr_gable_slope_terra_6w", "x": 4, "y": 2})
    st3.append({"part": "nr_gable_front_terra_6w", "x": 4, "y": 3})
    _stamp_row_span(st3, x0=4, w=6, y=6, prefix="nr_band_oak", left_party=True, right_party=False, has_ab=False)
    _stamp_row_span(st3, x0=4, w=6, y=7, prefix="nr_wall_timber2f", left_party=True, right_party=False, has_ab=True)
    _stamp_row_span(st3, x0=4, w=6, y=9, prefix="nr_band_oak", left_party=True, right_party=False, has_ab=False)
    _stamp_row_span(st3, x0=4, w=6, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=False, has_ab=True)

    # Upper overlays for Left 4w House
    st3.append({"part": "nr_chimney_stone_2x2", "x": 2, "y": 2})
    st3.append({"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 7})
    st3.append({"part": "nr_hood_wood_2w", "x": 2, "y": 9})
    st3.append({"part": "nr_win_narrow_shop_1w", "x": 1, "y": 10})
    st3.append({"part": "cavity_arch_2x2", "x": 2, "y": 10})

    # Upper overlays for Right 6w House
    st3.append({"part": "nr_chimney_stone_2x2", "x": 8, "y": 0})
    st3.append({"part": "tc_win_casement_lit_2w", "x": 5, "y": 7})
    st3.append({"part": "tc_win_flowerbox_day_2w", "x": 7, "y": 7})
    st3.append({"part": "nr_hood_terra_2w", "x": 5, "y": 9})
    st3.append({"part": "addon_lantern_lit", "x": 4, "y": 10})
    st3.append({"part": "cavity_double_2x2", "x": 5, "y": 10})
    st3.append({"part": "tc_win_shop_awning_2w", "x": 7, "y": 10})

    recipes.append(
        BuildingRecipe(
            id="house_03_narrow_double",
            name="단차 지붕 좁은 앞박공 상인 연립 2채 (10w 4w+6w)",
            style="07_narrow_rowhouses",
            archetype="narrow_double",
            mood="merchant_pair",
            width=10,
            height=12,
            stamps=tuple(st3),
            door_events=(
                DoorEventSpec(
                    x=2,
                    y=10,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
                DoorEventSpec(
                    x=5,
                    y=10,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
            ),
            door={"dx": 5, "dy": 11, "w": 2, "h": 1},
            tags=("07_narrow_rowhouses", "layered-2l", "narrow_double", "staggered-height"),
            params={"w": 10, "units": [4, 6], "heights": [10, 12]},
        )
    )

    return recipes


def count_combinatorial_sets() -> int:
    """Count valid overlap-free narrow rowhouse & linked street-block variations."""
    # Single narrow houses: widths [4, 5, 6] x 3 materials x stories [2, 3] x 2 upper walls x 2 layouts x 4 moods x 3 chimneys
    single = 3 * 3 * 2 * 2 * 2 * 4 * 3
    # Staggered doubles (4w+5w, 4w+6w, 5w+5w): 3 pairs x 9 mat pairs x 4 layout pairs x 6 window moods
    doubles = 3 * 9 * 4 * 6
    # Linked street trios (5w+5w+5w, 4w+5w+4w): 2 forms x 6 color perms x 8 door/window permutations
    trios = 2 * 6 * 8
    return single + doubles + trios


# =============================================================================
# 5. SCENE COMPOSITING, MULTI-DOOR ANIMATED GIF, & 2X QA SHOWCASE
# =============================================================================


def make_grass_canvas(w_px: int, h_px: int, grass_tile: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 255))
    tw, th = grass_tile.size
    for y in range(0, h_px, th):
        for x in range(0, w_px, tw):
            bg.paste(grass_tile, (x, y))
    return bg


def render_house_with_hero(
    compiled: CompiledLayeredBuilding,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    closed_door_map: dict[str, Image.Image],
    *,
    door_frame_overrides: dict[int, Image.Image | None] | None = None,
    hero_door_idx: int = 0,
) -> Image.Image:
    """Render compiled 2-layer rowhouse (`lower` + `upper` + all separate doors) on grass + 24x32 hero."""
    pad_x = 16
    pad_top = 12
    pad_bot = 28
    bw, bh = compiled.cavity_image.size
    scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)

    # Layer 1 (`lower`: intact walls/bands/roofs) + Layer 2 (`upper`: windows/cavities/hoods/chimneys)
    scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
    scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))

    # Event Layer: composite every separate door event sprite (supports 1, 2, or 3 doors!)
    for idx, dev in enumerate(compiled.recipe.door_events):
        if door_frame_overrides is not None and idx in door_frame_overrides:
            d_im = door_frame_overrides[idx]
        else:
            d_im = closed_door_map.get(dev.door_closed_part)
        if d_im is not None:
            scene.alpha_composite(d_im, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))

    # 24x32 Protagonist standing naturally on the grass beside the chosen threshold
    dev_h = compiled.recipe.door_events[min(hero_door_idx, len(compiled.recipe.door_events) - 1)]
    door_right_px = pad_x + (dev_h.x + dev_h.w) * TILE_SIZE
    max_front_hx = pad_x + bw - hero_im.width + 2
    hx = min(max_front_hx, door_right_px + 2)
    hy = pad_top + bh - hero_im.height + 16
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_anim_house_01_gif(
    compiled_h1: CompiledLayeredBuilding,
    arch_strip: Image.Image,
    tavern_strip: Image.Image,
    closed_door_map: dict[str, Image.Image],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Create 2x nearest-neighbor animated GIF of `house_01_rowhouse_trio` swinging its separate doors!"""
    arch_frames = [arch_strip.crop((i * 32, 0, (i + 1) * 32, 32)) for i in range(4)] + [None]
    tav_frames = [tavern_strip.crop((i * 32, 0, (i + 1) * 32, 32)) for i in range(4)] + [None]

    # Center double guild door opens fully beside the 24x32 hero while flanking arched doors swing in lively street cadence!
    timeline: list[tuple[int, int, int, int]] = [
        # (west_frame_idx, center_frame_idx, east_frame_idx, duration_ms)
        (0, 0, 0, 520),
        (1, 1, 0, 140),
        (2, 2, 1, 140),
        (3, 3, 2, 180),
        (3, 4, 3, 420),  # center doorway wide open showing dark cavity under slate hood!
        (2, 3, 2, 140),
        (1, 2, 1, 140),
        (0, 1, 0, 140),
    ]
    frames_2x: list[Image.Image] = []
    durations: list[int] = []
    for wi, ci, ei, dur in timeline:
        f1x = render_house_with_hero(
            compiled_h1,
            grass_tile,
            hero_im,
            closed_door_map,
            door_frame_overrides={
                0: arch_frames[wi],
                1: tav_frames[ci],
                2: arch_frames[ei],
            },
            hero_door_idx=1,
        )
        f2x = f1x.resize((f1x.width * 2, f1x.height * 2), Image.Resampling.NEAREST).convert("RGB")
        frames_2x.append(f2x)
        durations.append(dur)

    frames_2x[0].save(
        out_gif,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_qa_font(size: int = 13) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for fp in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_renders: list[tuple[str, str, Image.Image]],
    part_map: dict[str, Image.Image],
    out_png: Path,
) -> None:
    """Render 2x zoomed showcase of all 3 rowhouse builds + 4w/5w/6w 3-color narrow gable parts & party-wall seam strip."""
    scale = 2
    bg_col = (18, 22, 29, 255)
    card_bg = (27, 33, 44, 255)
    outline_col = (62, 76, 96, 255)

    z_h1 = house_renders[0][2].resize((house_renders[0][2].width * scale, house_renders[0][2].height * scale), Image.Resampling.NEAREST)
    z_h2 = house_renders[1][2].resize((house_renders[1][2].width * scale, house_renders[1][2].height * scale), Image.Resampling.NEAREST)
    z_h3 = house_renders[2][2].resize((house_renders[2][2].width * scale, house_renders[2][2].height * scale), Image.Resampling.NEAREST)

    top_row_h = max(z_h1.height, z_h3.height) + 52
    bot_row_h = max(z_h2.height + 52, 540)
    sheet_w = 1420
    sheet_h = 44 + top_row_h + 18 + bot_row_h + 24
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = _load_qa_font(12)
    title_font = _load_qa_font(15)

    draw.text(
        (24, 14),
        "ARCHETYPE PACK 07: 07_narrow_rowhouses — 좁은 세로 박공 연립 상가 · 3색 거리 (2x Nearest-Neighbor QA, pv=0, av=0, #000=0)",
        fill=(246, 224, 164, 255),
        font=title_font,
    )

    def draw_card(x0: int, y0: int, w: int, h: int, title: str) -> None:
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=card_bg, outline=outline_col)
        draw.text((x0 + 12, y0 + h - 24), title, fill=(224, 232, 244, 255), font=font)

    # Top-Left Card: `house_01_rowhouse_trio` (15w linked 3-color street block)
    c1_x, c1_y, c1_w, c1_h = 20, 44, z_h1.width + 64, top_row_h
    draw_card(c1_x, c1_y, c1_w, c1_h, f"{house_renders[0][0]}  |  {house_renders[0][1]}")
    sheet.alpha_composite(z_h1, (c1_x + (c1_w - z_h1.width) // 2, c1_y + (c1_h - 30 - z_h1.height) // 2))

    # Top-Right Card: `house_03_narrow_double` (10w staggered-height pair: 4w wood + 6w terra)
    c3_x, c3_y, c3_w, c3_h = c1_x + c1_w + 18, 44, sheet_w - (c1_x + c1_w + 38), top_row_h
    draw_card(c3_x, c3_y, c3_w, c3_h, f"{house_renders[2][0]}  |  {house_renders[2][1]}")
    sheet.alpha_composite(z_h3, (c3_x + (c3_w - z_h3.width) // 2, c3_y + (c3_h - 30 - z_h3.height) // 2))

    # Bottom-Left Card: `house_02_tall_apothecary` (6w 3-story steep slate apothecary)
    c2_x, c2_y = 20, c1_y + c1_h + 18
    c2_w, c2_h = z_h2.width + 72, bot_row_h
    draw_card(c2_x, c2_y, c2_w, c2_h, f"{house_renders[1][0]}  |  6w 3층 약초상점")
    sheet.alpha_composite(z_h2, (c2_x + (c2_w - z_h2.width) // 2, c2_y + (c2_h - 30 - z_h2.height) // 2))

    # Bottom-Right Card: Modular Parts Gallery (2x Nearest-Neighbor — 4w & 5w 3-Color Gables, Hoods, Chimneys, Party-Wall Seam!)
    cp_x = c2_x + c2_w + 18
    cp_y = c2_y
    cp_w = sheet_w - cp_x - 20
    cp_h = bot_row_h
    draw_card(
        cp_x,
        cp_y,
        cp_w,
        cp_h,
        "Modular Narrow Gable Kit (2x): 4w & 5w 3-Color Gables (wood/slate/terra) + Overhanging Hoods + 3w Ribbon + Party-Wall Seam",
    )

    def paste_2x(im: Image.Image, px_x: int, px_y: int, lbl: str) -> None:
        zim = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sheet.alpha_composite(zim, (px_x, px_y))
        draw.text((px_x, px_y + zim.height + 3), lbl, fill=(196, 210, 228, 255), font=font)

    # Row A inside Parts Card: Assembled 4w Cap+Slope+Front in all 3 roof colors (`wood`, `slate`, `terra`) + 5w Fronts
    rx = cp_x + 18
    ry = cp_y + 14
    for mat in ("wood", "slate", "terra"):
        stack_4w = Image.new("RGBA", (64, 96), (0, 0, 0, 0))
        stack_4w.alpha_composite(part_map[f"nr_gable_cap_{mat}_4w"], (0, 0))
        stack_4w.alpha_composite(part_map[f"nr_gable_slope_{mat}_4w"], (0, 32))
        stack_4w.alpha_composite(part_map[f"nr_gable_front_{mat}_4w"], (0, 48))
        paste_2x(stack_4w, rx, ry, f"4w_{mat}")
        rx += 64 * scale + 20

    for mat in ("wood", "slate", "terra"):
        stack_5w = Image.new("RGBA", (80, 96), (0, 0, 0, 0))
        stack_5w.alpha_composite(part_map[f"nr_gable_cap_{mat}_5w"], (0, 0))
        stack_5w.alpha_composite(part_map[f"nr_gable_slope_{mat}_5w"], (0, 32))
        stack_5w.alpha_composite(part_map[f"nr_gable_front_{mat}_5w"], (0, 48))
        paste_2x(stack_5w, rx, ry, f"5w_{mat}")
        rx += 80 * scale + 18

    # Row B inside Parts Card: Party-Wall Joint Test + 3 Overhanging Hoods + 3w Ribbon Window + 1w Shop Win + 2 Chimneys
    ry2 = ry + 96 * scale + 32
    # 4-tile party-wall seam test (`mB + party_r | party_l + mA` across 2F, band, and 1F!)
    party_demo = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    for i, (p2, pb, p1) in enumerate([
        ("nr_wall_timber2f_mB", "nr_band_oak_m", "nr_wall_stone1f_mB"),
        ("nr_wall_timber2f_party_r", "nr_band_oak_party_r", "nr_wall_stone1f_party_r"),
        ("nr_wall_plank2f_party_l", "nr_band_oak_party_l", "nr_wall_stone1f_party_l"),
        ("nr_wall_plank2f_mA", "nr_band_oak_m", "nr_wall_stone1f_mA"),
    ]):
        party_demo.alpha_composite(part_map[p2], (i * 16, 0))
        party_demo.alpha_composite(part_map[pb], (i * 16, 32))
        party_demo.alpha_composite(part_map[p1], (i * 16, 48))
    paste_2x(party_demo, cp_x + 18, ry2, "party_wall_joint")

    hx_cur = cp_x + 18 + 64 * scale + 26
    for mat in ("wood", "slate", "terra"):
        # Show hood mounted on oak band for clarity
        hd_bg = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
        hd_bg.alpha_composite(part_map["nr_band_oak_m"], (0, 0))
        hd_bg.alpha_composite(part_map["nr_band_oak_m"], (16, 0))
        hd_bg.alpha_composite(part_map[f"nr_hood_{mat}_2w"], (0, 0))
        paste_2x(hd_bg, hx_cur, ry2, f"hood_{mat}")
        hx_cur += 32 * scale + 20

    # Mount 3w mullion ribbon window on plank2f wall
    w3_bg = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    for tx in range(3):
        w3_bg.alpha_composite(part_map["nr_wall_plank2f_mA"], (tx * 16, 0))
    w3_bg.alpha_composite(part_map["nr_win_mullion_3w"], (0, 0))
    paste_2x(w3_bg, cp_x + 18 + 64 * scale + 26, ry2 + 64, "win_mullion_3w")

    w1_bg = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    w1_bg.alpha_composite(part_map["nr_wall_stone1f_mA"], (0, 0))
    w1_bg.alpha_composite(part_map["nr_win_narrow_shop_1w"], (0, 0))
    paste_2x(w1_bg, cp_x + 18 + 64 * scale + 150, ry2 + 64, "shop_1w")

    paste_2x(part_map["nr_chimney_stone_2x2"], cp_x + 18 + 64 * scale + 215, ry2 + 64, "chimney_1")
    paste_2x(part_map["nr_chimney_twinpot_2x2"], cp_x + 18 + 64 * scale + 305, ry2 + 64, "chimney_2pot")

    sheet.save(out_png)


# =============================================================================
# 6. MAIN PIPELINE & STRICT PROGRAMMATIC GATES
# =============================================================================


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    # 1. Author all 54 modular narrow-rowhouse parts
    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_all_gable_parts(pal))
    authored.extend(make_stone1f_walls(pal))
    authored.extend(make_upper_walls(pal))
    authored.extend(make_jetty_bands(pal))
    authored.extend(make_hoods_windows_chimneys(pal))

    part_defs: list[dict[str, Any]] = []
    part_map: dict[str, Image.Image] = {}
    for pdef, im in authored:
        pid = pdef["id"]
        fname = f"{pid}.png"
        pdef_full = {**pdef, "file": fname}
        out_p = PARTS_OUT / fname
        im.save(out_p)
        part_defs.append(pdef_full)
        part_map[pid] = im

    # Assert 100% opacity on all mid, party-wall, gable_slope, and gable_front tiles!
    for pdef in part_defs:
        pid = pdef["id"]
        if (
            pid.endswith(("_m", "_mA", "_mB"))
            or "_party_" in pid
            or pid.startswith("nr_gable_slope_")
            or pid.startswith("nr_gable_front_")
        ):
            arr_op = np.asarray(part_map[pid])
            assert bool((arr_op[:, :, 3] == 255).all()), f"{pid} must be 100% opaque for airtight rowhouse joints!"

    # 2. Strict Programmatic Gate Validation (`pv=0`, `av=0`, `#000000=0`, `dark0<=0.28`, Gates P1-P9)
    gate_errs, _gate_warns = verify_parts_collection(part_defs, PARTS_OUT, pal)
    pv_errors = 0
    max_dark0 = 0.0
    for pdef in part_defs:
        rep = verify_part_image(PARTS_OUT / pdef["file"], pal, max_interior_dark0_ratio=0.28)
        pv_errors += rep.palette_violations
        max_dark0 = max(max_dark0, rep.interior_dark0_ratio)
        if not rep.ok:
            gate_errs.extend(f"{pdef['id']}: {e}" for e in rep.errors)

    if gate_errs:
        raise RuntimeError("Part gate failures:\n  - " + "\n  - ".join(gate_errs))

    # 3. Register parts into `LayeredBuildingCompiler` + shared v3 `parts_v2` (read-only!)
    local_kit_path = OUT_DIR / "_arch_kit.json"
    local_kit_doc = {
        "id": "07_narrow_rowhouses",
        "partsDir": "parts",
        "parts": part_defs,
    }
    local_kit_path.write_text(json.dumps(local_kit_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    compiler = LayeredBuildingCompiler(local_kit_path)
    closed_door_map: dict[str, Image.Image] = {}
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = SHARED_PARTS_V2 / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)
            if pdef.get("role") == "door_sprite":
                closed_door_map[pid] = Image.open(fp).convert("RGBA")
    local_kit_path.unlink(missing_ok=True)

    # 4. Compile all 3 distinct builds into 2-layer RPG Maker tiles & verify zero opening overlap + zero party-wall holes!
    recipes = build_three_rowhouse_recipes()
    atlas = LayeredTileAtlas()
    compiled_list: list[CompiledLayeredBuilding] = []
    overlap_errors = 0

    for rec in recipes:
        ov_errs = compiler.verify_no_opening_overlap(rec)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise RuntimeError("Opening overlap errors:\n  - " + "\n  - ".join(ov_errs))
        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: 2-layer diff vs flat = {comp.pixel_diff_vs_flat}"

        # Verify assembled building closed-door image against locked palette & dark0 <= 0.28
        tmp_verify = OUT_DIR / f"_verify_{rec.id}.png"
        comp.closed_door_image.save(tmp_verify)
        rep_b = verify_part_image(tmp_verify, pal, max_interior_dark0_ratio=0.28)
        tmp_verify.unlink(missing_ok=True)
        pv_errors += rep_b.palette_violations
        max_dark0 = max(max_dark0, rep_b.interior_dark0_ratio)
        if not rep_b.ok:
            raise RuntimeError(f"Assembled building {rec.id} failed palette/dark0 gate: {rep_b.errors}")

        # Verify airtight party-wall opacity on multi-unit rowhouse blocks (`house_01` at x=79..80, 159..160; `house_03` at x=63..64)
        closed_alpha = np.asarray(comp.closed_door_image)[:, :, 3]
        if rec.id == "house_01_rowhouse_trio":
            # From bottom of North gable cap (`y=32`) down to street plinth (`y=175`), interior x=2..237 must have ZERO transparent pinholes!
            interior_holes = int((closed_alpha[32:176, 2:238] == 0).sum())
            assert interior_holes == 0, f"{rec.id}: found {interior_holes} transparent party-wall/interior holes!"
        elif rec.id == "house_03_narrow_double":
            # Along staggered party-wall seam `x=62..65` from `y=64` down to `y=191`, ZERO transparent pinholes!
            seam_holes = int((closed_alpha[64:192, 62:66] == 0).sum())
            assert seam_holes == 0, f"{rec.id}: found {seam_holes} transparent staggered party-wall holes!"

        compiled_list.append(comp)

    # 5. Render the 3 builds on Beodeul grass + 24x32 hero, animated GIF, QA showcase, and manifest.json
    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_renders: list[tuple[str, str, Image.Image]] = []
    manifest_houses: list[dict[str, Any]] = []

    hero_door_indices = {
        "house_01_rowhouse_trio": 1,   # stand beside the central slate guildhouse double door!
        "house_02_tall_apothecary": 0, # stand beside the apothecary arched oak door!
        "house_03_narrow_double": 1,   # stand beside the guild merchant double door!
    }

    for comp in compiled_list:
        rec = comp.recipe
        scene_im = render_house_with_hero(
            comp,
            grass_tile,
            hero_im,
            closed_door_map,
            hero_door_idx=hero_door_indices.get(rec.id, 0),
        )
        out_house_png = OUT_DIR / f"{rec.id}.png"
        scene_im.save(out_house_png)
        house_renders.append((rec.id, rec.name, scene_im))

        manifest_houses.append(
            {
                "id": rec.id,
                "name": rec.name,
                "archetype": rec.archetype,
                "file": f"{rec.id}.png",
                "widthTiles": rec.width,
                "heightTiles": rec.height,
                "buildingPixelSize": [rec.width * TILE_SIZE, rec.height * TILE_SIZE],
                "scenePixelSize": [scene_im.width, scene_im.height],
                "lowerOnlyCells": comp.lower_only_cells,
                "upperOnlyCells": comp.upper_only_cells,
                "dualLayerCells": comp.dual_layer_cells,
                "fallbackCompositeCells": comp.fallback_composite_cells,
                "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
                "doorEvents": [
                    {
                        "x": d.x,
                        "y": d.y,
                        "w": d.w,
                        "h": d.h,
                        "cavityPart": d.cavity_part,
                        "doorStrip": d.door_strip,
                        "doorClosedPart": d.door_closed_part,
                        "frames": d.frames,
                    }
                    for d in rec.door_events
                ],
            }
        )

    # Animated 2x nearest-neighbor GIF of `house_01_rowhouse_trio`
    arch_strip = Image.open(SHARED_PARTS_V2 / "door_arch_iron_strip.png").convert("RGBA")
    tavern_strip = Image.open(SHARED_PARTS_V2 / "door_tavern_double_strip.png").convert("RGBA")
    build_anim_house_01_gif(
        compiled_list[0],
        arch_strip,
        tavern_strip,
        closed_door_map,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_01.gif",
    )

    # 2x QA Showcase Sheet
    build_qa_showcase(house_renders, part_map, OUT_DIR / "qa_showcase.png")

    est_sets = count_combinatorial_sets()
    manifest = {
        "slug": "07_narrow_rowhouses",
        "title": "좁은 세로 박공 연립 상가 · 3색 거리",
        "partsCount": len(part_defs),
        "unique2LayerTiles": atlas.total_tiles,
        "estimatedCombinatorialSets": est_sets,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "maxInteriorDark0Ratio": round(max_dark0, 4),
        "houses": manifest_houses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[07_narrow_rowhouses] OK: parts={len(part_defs)}, "
        f"unique2LayerTiles={atlas.total_tiles}, estSets={est_sets}, "
        f"pv={pv_errors}, overlap={overlap_errors}, maxDark0={max_dark0:.4f}"
    )


if __name__ == "__main__":
    main()
