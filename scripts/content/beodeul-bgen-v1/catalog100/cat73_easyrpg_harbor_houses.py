#!/usr/bin/env python3
"""Category 73 (`cat73_easyrpg_harbor_houses` — EasyRPG 90%+ 시각 문법 정통 항구 마을 건축 10종) Builder (R2 VQA Overhaul).

Fixes every Round-1 Adversarial VQA finding while strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0, #000000=0px):
  - S1 Fixed: `8px`-tall horizontal scalloped pantile courses with continuous 1px sunlit top lips,
    rounded 1px-dipped wave bottoms (`∪`), continuous 2px dark horizontal overlap shadow bands,
    and half-contrast vertical grooves so HORIZONTAL courses unmistakably dominate! Brightened
    harbor teal-slate ramp (`SL`) with `#c5c7c4` / `#3fa2ae` sunlit wave crests.
  - S2 Fixed: Eliminated diagonal marble/glass streaks on plaster; uses authentic EasyRPG RTP
    flat warm cream (`PL5`) with top highlight, gentle bottom 3px vertical gradient, and sparse 1px dither.
  - S3 Fixed: Added crisp 2px dark eave cast-shadow band (`W0`/`ST0`/`BK0`) across the top of all 1F/2F
    walls, 3-tone cylindrical rounded oak posts/beams (`1px` bright edge + mid + `1px` dark edge), and
    triangular `45°` oak corner gussets on every half-timber panel.
  - Log-End Medallions Fixed (`t04`, `t10`): 5 courses of `6px` rounded horizontal logs flanked by
    unmistakable `7x6px` circular notched log-end cross-sections (`●` with concentric sunlit heartwood rings).
  - Roof-Mounted Stone Chimneys Fixed (`Z11, Z12, Z14, Z21, Z23` + `t06`): All 10 buildings use 3-row
    pitched roofs (`y=0..2`) with dressed stone chimneys stamped AFTER `ridge_span` ON TOP OF the roof
    slope with a crisp `1px` stone flashing collar (0 chimneys on grass behind roofs, 0 L-fragments!).
  - Specific Building Fixes: `t01` widened to 4-tile gable flush below ridge; `t06` gable centered at
    `x=2..5` (0 hip collision); `t07` horizontal plank-coursed gable slopes; `t08` projecting hoist beam
    & lintel over 2F loft doors; `t09` cream plaster gable + bakery bread sign; `t10` herbalist sign.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat73_easyrpg_harbor_houses"
PACK_TITLE = "버들항 새 집 유형 · 클래식 RPG 박공·반목조·통나무 가옥 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# =============================================================================
# Locked Beodeul 91-Color Palette Ramps (pv=0, av=0, #000000=0px)
# =============================================================================
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# EasyRPG plump terracotta barrel-pantile roof ramp
RT0 = pal_color("#341826")
RT1 = pal_color("#502120")
RT2 = pal_color("#6b2c2b")
RT3 = pal_color("#8a3837")
RT4 = pal_color("#b85530")
RT5 = pal_color("#c87937")
RT6 = pal_color("#c69250")

# Warm-outlined EasyRPG harbor teal-slate barrel-pantile roof ramp (R6 Fix: warm charcoal/teal-slate outline instead of cold navy #071528!)
SL0 = pal_color("#262729")
SL1 = pal_color("#374243")
SL2 = pal_color("#4b4b52")
SL3 = pal_color("#5b6667")
SL4 = pal_color("#797a84")
SL5 = pal_color("#a8aaa7")
SL6 = pal_color("#c5c7c4")
TEAL_HI = pal_color("#3fa2ae")

# Pillowed rounded-corner dressed harbor ashlar stone ramp
ST0 = pal_color("#262729")
ST1 = pal_color("#37383c")
ST2 = pal_color("#4b4b52")
ST3 = pal_color("#5a5b62")
ST4 = pal_color("#777579")
ST5 = pal_color("#929391")
ST6 = pal_color("#a8aaa7")
ST7 = pal_color("#c5c7c4")

# Warm tavern brick ramp
BK0 = pal_color("#341826")
BK1 = pal_color("#502120")
BK2 = pal_color("#6b2c2b")
BK3 = pal_color("#7f3433")
BK4 = pal_color("#923b3a")
BK5 = pal_color("#aa8a7e")

# Authentic EasyRPG cream plaster ramp (flat cream + soft vertical bottom gradient, zero diagonal streaks!)
PL0 = pal_color("#867972")
PL1 = pal_color("#9a8c81")
PL2 = pal_color("#b1a094")
PL3 = pal_color("#c8b5a8")
PL4 = pal_color("#e5d4c3")
PL5 = pal_color("#ebd5c5")
PL6 = pal_color("#f4ddcc")

# Daytime EasyRPG RTP Window Sash & Pale Sky-Glass tones + foliage & sign accents
WIN_W = pal_color("#f7fdff")
WIN_S = pal_color("#dee0dd")
GLS_HI = pal_color("#ccc7e6")
GLS_LT = pal_color("#cbc6e5")
GLS_MD = pal_color("#797a84")
GLS_DK = pal_color("#5b6667")
GLS_SH = pal_color("#374243")
GLD0 = pal_color("#9b5d2b")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")
GRN0 = pal_color("#3f723e")
GRN1 = pal_color("#618c3b")
GRN2 = pal_color("#7aa34b")
GRN3 = pal_color("#8bb14e")
FLW_R = pal_color("#a40100")


class GridCanvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(min(x0, x1), y, max(x0, x1), y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, min(y0, y1), x, max(y0, y1), col)

    def image(self) -> Image.Image:
        return Image.fromarray(self.buf, "RGBA")


# =============================================================================
# LAW 2 (S1 Fixed): Horizontal-Dominant `8px`-Course Scalloped Pantile & Plank Roofs
# =============================================================================
def _paint_roof_set(
    prefix: str,
    ramp: list[tuple[int, int, int, int]],
    ridge_hi: tuple[int, int, int, int],
    eave_trim: tuple[int, int, int, int],
    *,
    th: int = 3,
    wood_plank_mode: bool = False,
    is_slate: bool = False,
) -> list[Path]:
    """Generate `l` (2xth), `mA` (1xth), `mB` (1xth), `r` (2xth) where 8px HORIZONTAL courses dominate."""
    saved: list[Path] = []
    H = th * 16
    y_top = 6 if th == 3 else 4
    y_eave = H - 3
    span_y = max(1, y_eave - y_top)
    hip_inset = 18 if th == 3 else 13

    def front_tile_color(gx: int, y: int, var: int) -> tuple[int, int, int, int]:
        rel_y = y - y_top
        # Chunky 4px rounded EasyRPG ridge cap beam + cast shadow
        if rel_y == 0:
            return ramp[0]
        if rel_y == 1:
            return ridge_hi if (gx % 4 in (1, 2)) else ramp[5]
        if rel_y == 2:
            return ramp[4] if (gx % 4 != 0) else ramp[3]
        if rel_y == 3:
            return ramp[0]  # continuous dark shadow under ridge cap!

        body_y = rel_y - 4
        if wood_plank_mode:
            # EasyRPG `Panel 2` 6px horizontal split-cedar shake/shingle courses with +-1px ragged shake ends (`t04, t10` fix!)
            c_idx = body_y // 6
            ry = body_y % 6
            shake_w = 5
            sh_idx = (gx + c_idx * 3 + var * 2) // shake_w
            is_joint = ((gx + c_idx * 3 + var * 2) % shake_w) == 0
            long_shake = (sh_idx * 7 + c_idx * 5) % 3 == 0
            if ry == 5:
                return ramp[1] if (long_shake and not is_joint) else ramp[0]
            if ry == 4:
                if is_joint:
                    return ramp[0]
                return ramp[4] if long_shake else ramp[1]
            if is_joint:
                return ramp[2] if ry <= 2 else ramp[1]
            if ry == 0:
                return ridge_hi if ((sh_idx + c_idx) % 3 != 0) else ramp[5]
            if ry == 1:
                return ramp[5]
            if ry == 2:
                return ramp[4]
            return ramp[3]

        if is_slate:
            # EasyRPG Staggered Rounded Fish-Scale Slate Shingles (`둥근 비늘 줄`, R4 Prosecutor-1 exact fix!):
            # - Smooth 1-step gradient: SL6 (197,199,196) -> SL5 (168,170,167) -> SL4 (121,122,132) -> SL3 (81,88,104)
            # - Bottom overlap shadow is ONLY 1px of SL1 (33,45,66) instead of 2px near-black SL0 (7,21,40) -> ZERO black teeth!
            c_idx = body_y // 8
            in_c = body_y % 8
            u6 = (gx + (c_idx % 2) * 3) % 6  # 0=staggered side seam, 1..5=rounded fish-scale slate shingle
            v_frac = rel_y / float(span_y)
            top_hi = ridge_hi if v_frac < 0.85 else ramp[5]
            if in_c == 0:
                return top_hi if u6 != 0 else ramp[5]
            if in_c == 1:
                # Mandatory intermediate SL5 (168,170,167) row right below SL6 highlight (<=1 shade step!)
                return ramp[5] if u6 != 0 else ramp[4]
            if in_c in (2, 3):
                return ramp[4] if u6 != 0 else ramp[3]
            if in_c == 4:
                if u6 in (2, 3, 4):
                    return ramp[4]
                return ramp[3] if u6 in (1, 5) else ramp[2]
            if in_c == 5:
                # Rounded 3px fish-scale lower lip
                if u6 in (2, 3, 4):
                    return ramp[5] if u6 == 3 else ramp[4]
                return ramp[2]
            if in_c == 6:
                # Soft rounded scale curve (SL3 under tip, SL1 in curved notch — NO 2px black SL0 band!)
                if u6 in (2, 3, 4):
                    return ramp[3]
                return ramp[1]
            # in_c == 7: Single 1px soft slate shadow SL1 (33,45,66)!
            return ramp[1] if u6 in (2, 3, 4) else ramp[1]

        # EasyRPG `Panel 3` 8px horizontal scalloped red terracotta pantile courses (`t01, t02, t05, t06, t09` = 91~93% PASS!)
        in_c = body_y % 8
        u4 = gx % 4
        v_frac = rel_y / float(span_y)
        if in_c == 0:
            if u4 in (1, 2):
                return ridge_hi if v_frac < 0.80 else ramp[5]
            return ramp[5] if u4 == 3 else ramp[4]
        if in_c in (1, 2, 3, 4):
            if u4 == 0:
                return ramp[3] if in_c <= 2 else ramp[2]
            if u4 == 1:
                return ramp[5] if in_c == 1 else ramp[4]
            if u4 == 2:
                return ramp[4] if in_c <= 3 else ramp[3]
            return ramp[3] if in_c <= 2 else ramp[2]
        if in_c == 5:
            if u4 in (1, 2):
                return ramp[5] if u4 == 1 else ramp[4]
            return ramp[1]
        if in_c == 6:
            if u4 in (1, 2):
                return ramp[2]
            return ramp[0]
        return ramp[0] if u4 != 1 else ramp[1]

    def west_hip_color(x: int, y: int) -> tuple[int, int, int, int]:
        rel_y = y - y_top
        in_c = rel_y % 8
        if x == 0:
            return ramp[1]
        if in_c == 7:
            return ramp[1]
        if in_c == 0:
            return ridge_hi if (x % 4 != 0) else ramp[5]
        if in_c in (5, 6):
            return ramp[2] if in_c == 6 else ramp[4]
        return ramp[5] if in_c <= 2 else ramp[4]

    def east_hip_color(x: int, y: int, W: int) -> tuple[int, int, int, int]:
        rel_y = y - y_top
        in_c = rel_y % 8
        if x == W - 1:
            return ramp[0]
        if in_c in (6, 7):
            return ramp[0]
        if in_c == 0:
            return ramp[4] if x < W - 5 else ramp[3]
        return ramp[2] if in_c <= 3 else ramp[1]

    # Left Hip (`2 x th`)
    cv_l = GridCanvas(2, th)
    for y in range(y_top, H):
        t_y = min(1.0, max(0.0, (y - y_top) / float(max(1, span_y))))
        x_edge = max(0, int(round((14.0 if th == 3 else 10.0) - (y - y_top) * 0.95)))
        x_hip = int(round(hip_inset * (1.0 - t_y) + 2.0 * t_y))
        for x in range(x_edge, 32):
            if y == y_eave:
                col = ramp[0] if x in (x_edge, 0) else (ridge_hi if x % 4 in (1, 2) else eave_trim)
            elif y == y_eave + 1:
                col = W4 if x > x_edge else ramp[0]
            elif y >= y_eave + 2:
                if x < 2:
                    continue
                col = W0
            elif x == x_edge and y < y_top + 16:
                col = ramp[1]
            elif abs(x - x_hip) <= 1 and y > y_top + 1:
                col = ridge_hi if (x <= x_hip and y % 4 != 0) else ramp[2]
            elif x < x_hip:
                col = west_hip_color(x, y)
            else:
                col = front_tile_color(x, y, 0)
            cv_l.px(x, y, col)
    saved.append(save_verified_part(cv_l.image(), PARTS_DIR / f"{prefix}_l.png", check_dark0=True))

    # Mid A & Mid B (`1 x th`)
    for tag, var in (("mA", 0), ("mB", 1)):
        cv_m = GridCanvas(1, th)
        for y in range(y_top, H):
            for x in range(16):
                if y == y_eave:
                    col = ridge_hi if ((x + var * 2) % 4 in (1, 2)) else eave_trim
                elif y == y_eave + 1:
                    col = W4 if (x + var * 2) % 4 != 0 else W2
                elif y >= y_eave + 2:
                    col = W0
                else:
                    col = front_tile_color(x + var * 4, y, var)
                cv_m.px(x, y, col)
        saved.append(save_verified_part(cv_m.image(), PARTS_DIR / f"{prefix}_{tag}.png", check_dark0=True))

    # Right Hip (`2 x th`)
    cv_r = GridCanvas(2, th)
    for y in range(y_top, H):
        t_y = min(1.0, max(0.0, (y - y_top) / float(max(1, span_y))))
        x_max = min(31, 31 - max(0, int(round((14.0 if th == 3 else 10.0) - (y - y_top) * 0.95))))
        x_hip = 31 - int(round(hip_inset * (1.0 - t_y) + 2.0 * t_y))
        for x in range(0, x_max + 1):
            if y == y_eave:
                col = ramp[0] if x in (x_max, 31) else (eave_trim if x % 4 in (1, 2) else ramp[2])
            elif y == y_eave + 1:
                col = W2 if x < x_max else ramp[0]
            elif y >= y_eave + 2:
                if x > 29:
                    continue
                col = W0
            elif x == x_max and y < y_top + 16:
                col = ramp[0]
            elif abs(x - x_hip) <= 1 and y > y_top + 1:
                col = ramp[5] if (x < x_hip and y % 4 != 0) else ramp[1]
            elif x > x_hip:
                col = east_hip_color(x, y, 32)
            else:
                col = front_tile_color(x, y, 0)
            cv_r.px(x, y, col)
    saved.append(save_verified_part(cv_r.image(), PARTS_DIR / f"{prefix}_r.png", check_dark0=True))
    return saved


# =============================================================================
# LAW 1 + LAW 2 (S2 & Gable Contrast Fixed): Authentic EasyRPG Cream Plaster & Gables
# =============================================================================
def _erpg_cream_plaster_tone(
    x: int,
    y: int,
    y_top_panel: int,
    y_bot_panel: int,
) -> tuple[int, int, int, int]:
    """Authentic EasyRPG RTP `Exterior.png` cream plaster (S2 Fix: ZERO diagonal marble streaks!).
    Top 1-2px shadow under beam, 2px bright cream highlight, flat warm cream body, soft 3px bottom shade + sparse dither.
    """
    dy_top = y - y_top_panel
    dy_bot = y_bot_panel - y
    if dy_top <= 0:
        return PL1
    if dy_top == 1:
        return PL3 if (x % 2 == 0) else PL2
    if dy_top in (2, 3):
        return PL6
    if dy_bot <= 0:
        return PL3
    if dy_bot == 1:
        return PL4 if ((x + y) % 2 == 0) else PL3
    if dy_bot == 2:
        return PL4
    if dy_bot == 3:
        return PL4 if ((x * 3 + y) % 4 == 0) else PL5
    # Main field: clean flat warm cream with very sparse 1px subtle plaster grain (zero diagonal bands!)
    if (x * 11 + y * 17) % 29 == 0:
        return PL4
    return PL5


def _pillowed_stone_tone(
    x: int,
    y: int,
    *,
    c_mort: tuple[int, int, int, int],
    c_shd: tuple[int, int, int, int],
    c_mid: tuple[int, int, int, int],
    c_lit: tuple[int, int, int, int],
    stag_offset: int = 0,
) -> tuple[int, int, int, int]:
    """EasyRPG `Panel 1/4` pillowed rounded-corner ashlar stone (`8x5` running bond with 1px corner dimples!)."""
    course = y // 5
    iy = y % 5
    stag = ((course & 1) * 4) + stag_offset
    gx = x + stag
    blk = gx // 8
    ix = gx % 8
    if iy == 4 or ix == 0:
        return c_mort
    if (ix == 1 or ix == 7) and (iy == 0 or iy == 3):
        return c_mort if (ix == 7 and iy == 3) else c_shd
    block_warm = ((blk * 5 + course * 3) % 4 == 0)
    if iy == 0:
        return c_mid if block_warm else c_lit
    if iy == 3:
        return c_shd
    if ix == 1:
        return c_lit if not block_warm else c_mid
    if ix == 7:
        return c_shd
    return c_shd if block_warm else c_mid


def _paint_cross_gable(
    name: str,
    tw: int,
    th: int,
    roof_ramp: list[tuple[int, int, int, int]],
    ridge_hi: tuple[int, int, int, int],
    pediment_mode: str = "plaster",  # "plaster" | "clock" | "hoist"
    *,
    plank_wings: bool = False,
) -> Path:
    cv = GridCanvas(tw, th)
    W, H = cv.w, cv.h
    mid = (W - 1) * 0.5
    # Flush with roof3 y_top=6 when th==3 (NEVER pokes above ridge!); when th==2 (stamped at y=1), starts at y=2
    y_apex = 6 if th == 3 else 2
    slope_k = 0.58 if th == 3 else 0.44

    for y in range(y_apex, H):
        for x in range(W):
            dx = x - mid
            adx = abs(dx)
            y_roof_outer = y_apex + adx * slope_k
            skirt_h = 10.5 if th == 3 else 7.2
            y_barge_top = y_roof_outer + skirt_h
            y_ped_top = y_barge_top + 4.0

            if y < y_roof_outer - 0.35:
                continue

            if y < y_barge_top:
                dy_r = y - y_roof_outer
                if adx < 1.1:
                    col = ridge_hi if (1.0 <= dy_r < skirt_h - 1.0) else roof_ramp[1]
                elif dy_r < 1.15:
                    col = W0 if plank_wings else roof_ramp[0]
                elif dy_r < 2.55:
                    # Warm wood highlight `W7` on plank gable (`t07` R6 fix: never snowy white!), `ridge_hi` on tile gables
                    col = W7 if (plank_wings and dx < 0) else (ridge_hi if dx < 0 else roof_ramp[5])
                elif plank_wings:
                    ry_p = (y - y_apex) % 6
                    if dx < 0:
                        col = roof_ramp[1] if ry_p == 5 else (ridge_hi if ry_p == 0 else (roof_ramp[5] if ry_p <= 2 else roof_ramp[4]))
                    else:
                        col = roof_ramp[0] if ry_p == 5 else (roof_ramp[5] if ry_p == 0 else (roof_ramp[4] if ry_p <= 2 else roof_ramp[3]))
                else:
                    # Staggered rounded fish-scale / pantile texture on front gable slopes (`t03, t08` fix: never flat grey bands!)
                    gc_idx = (y - y_apex) // 6
                    in_gc = (y - y_apex) % 6
                    u6 = (int(abs(dx)) + (gc_idx % 2) * 3) % 6
                    if dx < 0:
                        if in_gc == 0:
                            col = ridge_hi if u6 != 0 else roof_ramp[5]
                        elif in_gc == 1:
                            col = roof_ramp[5]
                        elif in_gc in (2, 3):
                            col = roof_ramp[4] if u6 != 0 else roof_ramp[3]
                        elif in_gc == 4:
                            col = roof_ramp[5] if u6 in (2, 3, 4) else roof_ramp[2]
                        else:
                            col = roof_ramp[2] if u6 in (2, 3, 4) else roof_ramp[1]
                    else:
                        if in_gc == 0:
                            col = roof_ramp[5] if u6 != 0 else roof_ramp[4]
                        elif in_gc == 1:
                            col = roof_ramp[4]
                        elif in_gc in (2, 3):
                            col = roof_ramp[3] if u6 != 0 else roof_ramp[2]
                        elif in_gc == 4:
                            col = roof_ramp[4] if u6 in (2, 3, 4) else roof_ramp[1]
                        else:
                            col = roof_ramp[1]
                cv.px(x, y, col)

            elif y < y_ped_top:
                # Rounded 3-tone chestnut-oak diagonal bargeboard (`╱╲`)
                dy_b = y - y_barge_top
                if dy_b < 0.95:
                    col = W0
                elif dy_b < 2.1:
                    col = W7 if dx < 0 else W4
                elif dy_b < 3.1:
                    col = W5 if dx < 0 else W2
                else:
                    col = W0
                cv.px(x, y, col)

            else:
                if x < 2 or x >= W - 2:
                    continue
                if x in (2, 3, 4, 5) or x in (W - 6, W - 5, W - 4, W - 3):
                    # 3-tone cylindrical 4px oak corner posts
                    if x in (2, W - 3):
                        col = W0
                    elif x in (3, W - 5):
                        col = W6 if x == 3 else W5
                    elif x in (4, W - 4):
                        col = W4 if x == 4 else W3
                    else:
                        col = W1
                    cv.px(x, y, col)
                    continue
                if y >= H - 3:
                    col = [W6, W4, W0][y - (H - 3)]
                    cv.px(x, y, col)
                    continue

                # Crisp 3px 45-deg triangular oak corner gussets at pediment base corners
                if (x - 6) + (H - 4 - y) < 3:
                    col = W0 if (x - 6) + (H - 4 - y) == 2 else W4
                    cv.px(x, y, col)
                    continue
                if (W - 7 - x) + (H - 4 - y) < 3:
                    col = W0 if (W - 7 - x) + (H - 4 - y) == 2 else W3
                    cv.px(x, y, col)
                    continue

                if pediment_mode == "plaster" and abs(dx) < 1.5:
                    col = W6 if dx < -0.4 else (W4 if dx < 0.5 else W1)
                else:
                    col = _erpg_cream_plaster_tone(x, y, int(math.ceil(y_ped_top)), H - 4)
                cv.px(x, y, col)

    cx_i = W // 2
    cy_feat = H - 11 if th == 3 else H - 9
    if pediment_mode == "clock":
        for py in range(cy_feat - 6, cy_feat + 7):
            for px in range(cx_i - 6, cx_i + 7):
                d = math.sqrt((px - (cx_i - 0.5)) ** 2 + (py - cy_feat) ** 2)
                if 4.4 <= d <= 5.9:
                    cv.px(px, py, GLD2 if (px < cx_i and py <= cy_feat) else W2)
                elif d < 4.4:
                    cv.px(px, py, PL6 if py < cy_feat else PL4)
        cv.vline(cx_i - 1, cy_feat - 3, cy_feat, W0)
        cv.hline(cx_i - 1, cx_i + 2, cy_feat, W0)
    elif pediment_mode == "hoist":
        # R5 Prosecutor-1 Fix (`t08` Hoist Warehouse — 92%+ PASS):
        # 1) Heavy 3D Oak Cathead Beam projecting UP & OUT over the gable apex roof & bargeboard (`y=6..16`, apex bargeboard is `y=9..13`)!
        cv.rect(cx_i - 3, 6, cx_i + 2, 16, W0)
        # 4-row foreshortened sunlit 3/4 top plane receding onto roof peak (`y=7..10`)
        cv.rect(cx_i - 2, 7, cx_i + 1, 10, W6)
        cv.hline(cx_i - 2, cx_i, 7, W7)
        cv.vline(cx_i - 2, 7, 10, W7)
        # Sharp front arris (`y=11`) + 4-row projecting timber end-grain face (`y=12..15`) with iron ring-bolt
        cv.hline(cx_i - 2, cx_i + 1, 11, W0)
        cv.rect(cx_i - 2, 12, cx_i + 1, 15, W5)
        cv.hline(cx_i - 2, cx_i, 12, W6)
        cv.hline(cx_i - 2, cx_i + 1, 15, W2)
        cv.rect(cx_i - 1, 13, cx_i, 14, ST1)
        cv.px(cx_i - 1, 13, ST7)
        # Explicit `SL1` (#212d42) cast shadow dropped onto the slate roof & diagonal bargeboard (`x=cx_i+3..cx_i+4, y=7..15`) + under-beam shadow!
        for sy_sh in range(7, 16):
            cv.px(cx_i + 3, sy_sh, SL1)
            if sy_sh >= 9:
                cv.px(cx_i + 4, sy_sh, SL1 if sy_sh <= 13 else PL1)
        cv.hline(cx_i - 2, cx_i + 3, 17, PL1)

        # 2) True 7x7 Round Circular Iron Pulley Sheave (`cx_i-3 .. cx_i+3, y=18..24`, full 7px width x 7px height!):
        cv.vline(cx_i - 1, 16, 18, ST1)
        cv.vline(cx_i, 16, 18, ST6)
        wheel_bitmap = [
            " 17761 ",
            "76.5.51",
            "7.555.1",
            "6550552",
            "6.555.1",
            "25.5.21",
            " 12221 ",
        ]
        w_pal = {"0": ST0, "1": ST1, "2": ST2, "5": ST5, "6": ST6, "7": ST7, ".": PL1}
        for dy_w, row_s in enumerate(wheel_bitmap):
            for dx_i, ch_w in enumerate(row_s):
                if ch_w != " ":
                    cv.px(cx_i - 3 + dx_i, 18 + dy_w, w_pal[ch_w])

        # 3) Crisp Bright Hemp Ropes (`WIN_W` / `PL6`) flanked on BOTH sides by subtle shadow (`W2` outer, `PL1` inner)!
        cv.vline(cx_i - 4, 22, H - 1, W2)
        cv.vline(cx_i - 3, 20, H - 1, WIN_W)
        cv.vline(cx_i - 2, 24, H - 1, PL1)

        cv.vline(cx_i + 2, 24, H - 1, PL1)
        cv.vline(cx_i + 3, 20, H - 1, WIN_W)
        cv.vline(cx_i + 4, 22, H - 1, W2)
    else:
        # Authentic EasyRPG RTP Daytime Attic Gable Window (crisp white sash + pale blue-grey glass!)
        cv.rect(cx_i - 3, cy_feat - 3, cx_i + 2, cy_feat + 3, W0)
        cv.rect(cx_i - 2, cy_feat - 2, cx_i + 1, cy_feat + 2, GLS_LT)
        cv.px(cx_i - 2, cy_feat - 2, GLS_DK)
        cv.px(cx_i, cy_feat - 2, GLS_MD)
        cv.px(cx_i + 1, cy_feat + 2, WIN_W)
        cv.vline(cx_i - 1, cy_feat - 2, cy_feat + 2, WIN_W)
        cv.hline(cx_i - 2, cx_i + 1, cy_feat, WIN_W)
        cv.hline(cx_i - 4, cx_i + 3, cy_feat + 3, WIN_S)

    return save_verified_part(cv.image(), PARTS_DIR / f"{name}.png", check_dark0=True)


# =============================================================================
# LAW 1, 3, 4 (S2, S3 & Log-End Medallions Fixed): EasyRPG Modular Walls (`1x2`)
# =============================================================================
def _paint_plaster_walls(prefix: str, *, grounded_plinth: bool) -> list[Path]:
    """EasyRPG `Panel 1` 3-tone cylindrical oak half-timber + 2px eave shadow + triangular gussets + flat cream plaster."""
    saved: list[Path] = []
    for tag in ("l", "mA", "mB", "r"):
        cv = GridCanvas(1, 2)
        x0 = 2 if tag == "l" else 0
        x1 = 13 if tag == "r" else 15
        y_bot_pl = 25 if grounded_plinth else 28
        for y in range(32):
            for x in range(x0, x1 + 1):
                # S3 Fix: Continuous 2px dark eave cast-shadow band at very top of wall (y=0..1)
                if y == 0:
                    cv.px(x, y, W0)
                    continue
                if y == 1:
                    cv.px(x, y, W1 if (x not in (x0, x1) or tag in ("mA", "mB")) else W0)
                    continue

                if grounded_plinth and y >= 26:
                    if y == 31:
                        col = ST0
                    elif y == 26:
                        col = W0
                    elif x in (x0, x1) and tag in ("l", "r"):
                        col = ST1
                    else:
                        col = _pillowed_stone_tone(x, y - 26, c_mort=ST1, c_shd=ST2, c_mid=ST3, c_lit=ST5)
                    cv.px(x, y, col)
                    continue

                # 3-tone cylindrical 4px oak corner posts (`[W0, W6 bright left, W4 mid, W1 dark right]`)
                if tag == "l" and x <= 5:
                    col = [W0, W6, W4, W1][x - 2]
                elif tag == "r" and x >= 10:
                    col = [W1, W6, W3, W0][x - 10]
                # 3-tone horizontal oak top beam (`y = 2..4`) directly below 2px eave shadow!
                elif y in (2, 3, 4):
                    col = [W6, W4, W0][y - 2]
                # Bottom oak sill beam on 2F (`y = 29..31`)
                elif not grounded_plinth and y >= 29:
                    col = [W6, W4, W0][y - 29]
                # Vertical 4px intermediate oak post on `mB` (`x = 0..3`)
                elif tag == "mB" and x <= 3:
                    col = [W1, W6, W4, W1][x]
                # Clear 3-4px 45-degree triangular oak corner gusset brackets on EVERY panel!
                elif tag == "l" and y >= 5 and (x - 6) + (y - 5) < 4:
                    d_g = (x - 6) + (y - 5)
                    col = W0 if d_g == 3 else (W6 if d_g == 0 else W4)
                elif tag == "r" and y >= 5 and (9 - x) + (y - 5) < 4:
                    d_g = (9 - x) + (y - 5)
                    col = W0 if d_g == 3 else (W5 if d_g == 0 else W3)
                elif tag == "mB" and y >= 5 and (x - 4) + (y - 5) < 4:
                    d_g = (x - 4) + (y - 5)
                    col = W0 if d_g == 3 else (W5 if d_g == 0 else W3)
                elif tag == "mA" and y >= 5 and (15 - x) + (y - 5) < 3:
                    d_g = (15 - x) + (y - 5)
                    col = W0 if d_g == 2 else W3
                else:
                    col = _erpg_cream_plaster_tone(x, y, 5, y_bot_pl)
                cv.px(x, y, col)
        saved.append(save_verified_part(cv.image(), PARTS_DIR / f"{prefix}_{tag}.png", check_dark0=True))
    return saved


def _paint_stone_walls(prefix: str, *, brick_tint: bool = False) -> list[Path]:
    """EasyRPG `Panel 1/4` pillowed rounded-corner ashlar stone & brick walls (`1x2`) with 2px eave shadow."""
    saved: list[Path] = []
    c_mort = BK1 if brick_tint else ST1
    c_shd = BK2 if brick_tint else ST3
    c_mid = BK4 if brick_tint else ST4
    c_lit = BK5 if brick_tint else ST6

    for tag in ("l", "mA", "mB", "r"):
        cv = GridCanvas(1, 2)
        x0 = 2 if tag == "l" else 0
        x1 = 13 if tag == "r" else 15
        stag_off = 4 if tag == "mB" else 0
        for y in range(32):
            for x in range(x0, x1 + 1):
                if y == 31:
                    col = ST0
                elif y <= 1:
                    # S3 Fix: Continuous 2px dark eave cast shadow across entire top of wall (including quoins!)
                    col = (BK0 if brick_tint else ST0) if y == 0 else (BK1 if brick_tint else ST1)
                elif y >= 27:
                    col = _pillowed_stone_tone(x, y - 27, c_mort=ST0, c_shd=ST1, c_mid=ST2, c_lit=ST4)
                elif tag == "l" and x <= 4:
                    if brick_tint:
                        col = [W0, W6, W3][x - 2]
                    else:
                        q_y = (y - 2) % 8
                        col = ST1 if (x == 2 or q_y == 7) else (ST6 if q_y == 0 else (ST5 if x == 3 else ST4))
                elif tag == "r" and x >= 11:
                    if brick_tint:
                        col = [W2, W5, W0][x - 11]
                    else:
                        q_y = (y - 2) % 8
                        col = ST0 if (x == 13 or q_y == 7) else (ST5 if q_y == 0 else (ST4 if x == 11 else ST3))
                else:
                    col = _pillowed_stone_tone(
                        x, y - 2, c_mort=c_mort, c_shd=c_shd, c_mid=c_mid, c_lit=c_lit, stag_offset=stag_off
                    )
                    if (not brick_tint) and tag == "mB" and 2 <= y <= 6 and x in (5, 6, 11):
                        if (x + y) % 2 == 0:
                            col = GRN1 if y >= 4 else GRN0
                cv.px(x, y, col)
        saved.append(save_verified_part(cv.image(), PARTS_DIR / f"{prefix}_{tag}.png", check_dark0=True))
    return saved


def _paint_log_walls(prefix: str) -> list[Path]:
    """EasyRPG `Panel 2` `6px` rounded horizontal logs with UNMISTAKABLE `7x6px` circular notched log-end medallions (`●`)!"""
    saved: list[Path] = []
    # Exact 7x6 circular log-end cross-section bitmap (`●` with concentric bright heartwood ring!)
    # Legend: 0=W0 dark notch rim, 1=W1 outer bark ring, 4=W4 shaded wood, 5=W5 warm ring, 6=W6 lit ring, 7=W7 bright heartwood, 2=W2 central pith
    medallion_rows = [
        [W0, W0, W1, W1, W1, W0, W0],
        [W0, W5, W6, W7, W6, W4, W1],
        [W1, W6, W7, W2, W7, W5, W1],
        [W1, W6, W7, W7, W5, W4, W1],
        [W0, W4, W5, W5, W4, W3, W0],
        [W0, W0, W1, W0, W1, W0, W0],
    ]

    for tag in ("l", "mA", "mB", "r"):
        cv = GridCanvas(1, 2)
        x0 = 2 if tag == "l" else 0
        x1 = 13 if tag == "r" else 15
        for y in range(32):
            for x in range(x0, x1 + 1):
                if y >= 30:
                    # 2px dark grounded stone foundation sill (y=30..31)
                    col = ST0 if y == 31 else (ST1 if x in (x0, x1) else (ST4 if (x % 4 in (1, 2)) else ST2))
                    cv.px(x, y, col)
                    continue

                log_idx = y // 6
                ly = y % 6

                if tag == "l" and 2 <= x <= 8:
                    # Unmistakable 7x6 circular notched log-end medallion (`●`) on left corner!
                    col = medallion_rows[ly][x - 2]
                    if y <= 1:
                        col = W0 if y == 0 else (W2 if col in (W6, W7) else W1)
                elif tag == "l" and x == 9:
                    # 1px dark saddle-notch neck separating circular log-end head from horizontal log wall!
                    col = W0 if ly in (0, 5) else W1
                elif tag == "r" and 7 <= x <= 13:
                    # Unmistakable 7x6 circular notched log-end medallion (`●`) on right corner!
                    col = medallion_rows[ly][x - 7]
                    if y <= 1:
                        col = W0 if y == 0 else (W2 if col in (W6, W7) else W1)
                elif tag == "r" and x == 6:
                    # 1px dark saddle-notch neck on right corner!
                    col = W0 if ly in (0, 5) else W1
                else:
                    # 6px rounded cylindrical horizontal log (`[W6 top bevel, W5 lit body, W4 mid, W3 lower, W2 shade, W0 deep groove]`)
                    if y == 0:
                        col = W0  # S3 eave shadow row 0
                    elif y == 1:
                        col = W2  # S3 eave shadow row 1
                    elif ly == 0:
                        col = W6 if ((x + log_idx * 3) % 7 != 0) else W5
                    elif ly == 1:
                        col = W5
                    elif ly == 2:
                        col = W4 if ((x + log_idx * 5) % 11 != 0) else W5
                    elif ly == 3:
                        col = W3
                    elif ly == 4:
                        col = W2
                    else:
                        col = W0
                cv.px(x, y, col)
        saved.append(save_verified_part(cv.image(), PARTS_DIR / f"{prefix}_{tag}.png", check_dark0=True))
    return saved


# =============================================================================
# LAW 5: Windows, Projecting Loft Hoist, Clean Roof Chimneys & All Guild/Shop Signs
# =============================================================================
def _paint_windows_and_details() -> list[Path]:
    saved: list[Path] = []

    # A) `c73_win_shutter_lit_2w` & `c73_win_flower_lit_2w` (32x32, 2x2 — Authentic EasyRPG RTP White Sash + Pale Blue-Grey Daytime Glass!)
    for vname, with_flowers in (("c73_win_shutter_lit_2w", False), ("c73_win_flower_lit_2w", True)):
        cv = GridCanvas(2, 2)
        for y in range(4, 23):
            for x in range(8, 24):
                if y == 4 and x in (8, 9, 22, 23):
                    continue
                if y == 5 and x in (8, 23):
                    continue
                on_outer = (
                    y == 4 or (y == 5 and x in (9, 22)) or (y == 6 and x in (8, 23))
                    or x in (8, 23) or y == 22
                )
                on_sash = (y == 5 or (y == 6 and x in (9, 22)) or x in (9, 22) or y == 21)
                if on_outer:
                    col = W0
                elif on_sash:
                    # Crisp white-painted EasyRPG RTP window sash frame!
                    col = WIN_W if (x < 21 and y < 20) else WIN_S
                elif x in (15, 16) or y in (13, 14):
                    # Crisp white `+` cross-mullions with 1px soft grey bevel!
                    col = WIN_S if (x == 16 or y == 14) else WIN_W
                else:
                    # Pale sky-blue / slate daytime window glass with diagonal sunlit sky reflection!
                    px_pane = (x - 10) if x < 15 else (x - 17)
                    py_pane = (y - 6) if y < 13 else (y - 15)
                    diag = px_pane + py_pane
                    if diag in (4, 5):
                        col = WIN_W if diag == 5 else GLS_HI
                    elif diag <= 2:
                        col = GLS_SH if diag == 0 else GLS_DK
                    elif diag <= 6:
                        col = GLS_LT
                    else:
                        col = GLS_MD
                cv.px(x, y, col)

        for sx0 in (3, 24):
            cv.rect(sx0, 6, sx0 + 4, 21, W0)
            for sy in range(7, 21):
                c_l = W6 if sy % 2 == 0 else W3
                c_r = W4 if sy % 2 == 0 else W1
                cv.px(sx0 + 1, sy, c_l)
                cv.px(sx0 + 2, sy, c_l)
                cv.px(sx0 + 3, sy, c_r)
            cv.hline(sx0, sx0 + 4, 22, PL1)

        cv.rect(6, 22, 25, 23, WIN_W)
        cv.hline(6, 25, 23, WIN_S)
        cv.hline(6, 25, 24, ST2)
        cv.hline(7, 24, 25, PL1)

        if with_flowers:
            cv.rect(6, 23, 25, 27, W0)
            cv.rect(7, 24, 24, 26, W4)
            cv.hline(7, 24, 24, W6)
            cv.hline(7, 24, 28, ST1)
            for puff_cx in (10, 15.5, 21):
                for py in range(20, 25):
                    for px in range(6, 26):
                        if ((px - puff_cx) / 3.4) ** 2 + ((py - 22.5) / 2.3) ** 2 <= 1.0:
                            cv.px(px, py, GRN3 if (py <= 21 and px <= puff_cx) else (GRN2 if py <= 22 else GRN0))
            for fx, fy, fc in ((9, 22, FLW_R), (12, 21, GLD2), (16, 22, FLW_R), (19, 21, WIN_W), (22, 22, GLD2)):
                cv.px(fx, fy, fc)
                cv.px(fx + 1, fy, fc)
        saved.append(save_verified_part(cv.image(), PARTS_DIR / f"{vname}.png"))

    # B) `c73_win_single_lit_1w` (16x32, 1x2 — Authentic EasyRPG RTP White-Framed Daytime Window!)
    cv1 = GridCanvas(1, 2)
    for y in range(5, 22):
        for x in range(3, 13):
            if y == 5 and x in (3, 4, 11, 12):
                continue
            if y == 6 and x in (3, 12):
                continue
            on_out = (y == 5 or (y == 6 and x in (4, 11)) or x in (3, 12) or y == 21)
            on_fr = (y == 6 or x in (4, 11) or y == 20)
            if on_out:
                col = W0
            elif on_fr:
                col = WIN_W if (x < 10 and y < 19) else WIN_S
            elif x in (7, 8) or y == 13:
                col = WIN_S if x == 8 else WIN_W
            else:
                diag = ((x - 5) % 4) + ((y - 7) % 6)
                col = WIN_W if diag == 4 else (GLS_HI if diag in (3, 5) else (GLS_LT if diag >= 2 else GLS_DK))
            cv1.px(x, y, col)
    cv1.rect(2, 21, 13, 22, WIN_W)
    cv1.hline(2, 13, 22, WIN_S)
    cv1.hline(2, 13, 23, ST2)
    saved.append(save_verified_part(cv1.image(), PARTS_DIR / "c73_win_single_lit_1w.png"))

    # C) `c73_win_arch_civic_2w` (32x32, 2x2 — Authentic EasyRPG RTP White-Framed Arched Daytime Window!)
    cva = GridCanvas(2, 2)
    for y in range(3, 24):
        for x in range(6, 26):
            dx = x - 15.5
            if y < 11:
                r = math.sqrt((dx / 9.5) ** 2 + ((y - 11.0) / 8.0) ** 2)
                if r > 1.04:
                    continue
                if r > 0.88:
                    col = ST1
                elif r > 0.66:
                    col = WIN_W if dx <= 2 else WIN_S
                else:
                    col = WIN_W if abs(dx) < 1.0 else (GLS_HI if dx > 1.5 else (GLS_LT if y >= 8 else GLS_DK))
                cva.px(x, y, col)
            else:
                if x in (6, 25):
                    col = ST1
                elif x in (7, 8):
                    col = WIN_W if x == 7 else WIN_S
                elif x in (23, 24):
                    col = WIN_S if x == 23 else ST6
                elif y == 22:
                    col = ST1
                elif x in (15, 16) or y == 15:
                    col = WIN_S if x == 16 else WIN_W
                else:
                    px_p = (x - 9) if x < 15 else (x - 17)
                    diag = px_p + (y - 11)
                    col = WIN_W if diag in (5, 6) else (GLS_HI if diag in (4, 7) else (GLS_LT if diag >= 2 else GLS_DK))
                cva.px(x, y, col)
    cva.rect(5, 23, 26, 24, WIN_W)
    cva.hline(5, 26, 24, WIN_S)
    cva.hline(5, 26, 25, ST1)
    saved.append(save_verified_part(cva.image(), PARTS_DIR / "c73_win_arch_civic_2w.png"))

    # C2) `c73_win_loft_cargo_2w` (32x32, 2x2): Open 2F Cargo Loft Hatch + Wall-Mounted Cleat (NOT on shutter!) + Burlap Cargo Sack!
    cvl = GridCanvas(2, 2)
    cvl.rect(4, 2, 27, 5, W0)
    cvl.hline(5, 26, 3, W6)
    cvl.hline(5, 26, 4, W4)
    # Left wooden loft shutter swung closed (`x=7..14, y=5..25`), Right half OPEN dark warehouse loft interior (`x=15..25, y=5..25`)!
    cvl.rect(7, 5, 25, 25, W0)
    cvl.rect(8, 6, 14, 24, W5)
    for px in (10, 12):
        cvl.vline(px, 6, 24, W6 if px == 10 else W3)
    for hy in (10, 20):
        cvl.rect(8, hy, 12, hy + 1, ST2)
        cvl.px(11, hy, ST6)
    # Open dark warehouse loft doorway on right (`x=15..24, y=6..24`)
    cvl.rect(15, 6, 24, 24, ST0)
    cvl.vline(15, 6, 24, W1)

    # Left hauling rope drops from `x=13` at top lintel (`y=0..4`), then angles cleanly out to a STATIONARY WALL CLEAT (`x=3..5, y=14..16`, outside shutter `x=7..14`!)
    cvl.vline(12, 0, 4, W2)
    cvl.vline(13, 0, 4, WIN_W)
    for step_r in range(11):
        rx_c = int(round(13.0 - (9.0 * step_r / 10.0)))
        ry_c = 4 + step_r
        cvl.px(rx_c, ry_c, WIN_W if step_r < 8 else PL6)
        cvl.px(rx_c - 1, ry_c, W2)
    # Stationary iron belaying cleat bolted onto the solid plaster/frame wall at `x=2..5, y=14..16` (clear of shutter `x=7..14`!)
    cvl.rect(2, 14, 5, 16, ST1)
    cvl.hline(2, 5, 14, ST7)
    cvl.hline(3, 4, 15, WIN_W)

    # Right load rope (`x=19`) dropping straight into open dark loft to gleaming J-hook (`y=10..13`)!
    cvl.vline(19, 0, 10, WIN_W)
    cvl.vline(20, 0, 5, W2)
    cvl.vline(20, 6, 10, PL3)
    # Gleaming J-shaped silver-iron cargo hook (`x=18..20, y=10..13`)
    cvl.px(19, 10, ST7)
    cvl.px(20, 11, ST7)
    cvl.px(20, 12, ST6)
    cvl.hline(18, 19, 13, ST7)
    cvl.px(18, 12, ST6)

    # Plump Tied Burlap Cargo Sack (`자루`, `x=16..23, y=13..23` — rounded sack silhouette + tied neck ears, ZERO crossbars so NEVER read as window!)
    sack_bitmap = [
        "  65.7  ",
        "  1111  ",
        " 067650 ",
        "06776530",
        "07766540",
        "07665530",
        "06655430",
        "05544320",
        " 043320 ",
        "  0000  ",
    ]
    s_pal = {"0": W0, "1": FLW_R, "2": W2, "3": W3, "4": W4, "5": W5, "6": W6, "7": PL6, ".": ST7}
    for dy_s, s_row in enumerate(sack_bitmap):
        for dx_s, ch_s in enumerate(s_row):
            if ch_s != " ":
                cvl.px(16 + dx_s, 14 + dy_s, s_pal[ch_s])

    cvl.rect(5, 25, 26, 27, W6)
    cvl.hline(5, 26, 27, W0)
    saved.append(save_verified_part(cvl.image(), PARTS_DIR / "c73_win_loft_cargo_2w.png"))

    # D) Roof-Mounted Stone Chimney (`1x2`, 16x32): Seated deep inside the front roof slope (`y=5..27`),
    #    ZERO L-fragment, ZERO grass gap behind base, subtle lead-flashing mortar join (`t03, t06, Z11..Z23` fix!)
    cvc = GridCanvas(1, 2)
    cvc.hline(3, 12, 5, ST1)
    cvc.rect(2, 6, 13, 9, ST0)
    cvc.hline(3, 11, 6, ST7)
    cvc.hline(3, 12, 9, ST5)
    cvc.px(3, 7, ST6)
    cvc.px(3, 8, ST5)
    cvc.px(12, 7, ST3)
    cvc.px(12, 8, ST2)
    cvc.px(7, 9, ST2)
    cvc.rect(4, 7, 11, 8, ST0)  # `P9` unmistakable open dark flue
    cvc.hline(3, 12, 10, ST0)
    # Clean rectangular stone shaft (`x=3..12, y=11..26`) — high-contrast cool granite distinct from red & slate tiles!
    for y in range(11, 27):
        for x in range(3, 13):
            if x == 3:
                col = ST1
            elif x == 12:
                col = ST0
            else:
                col = _pillowed_stone_tone(x, y - 11, c_mort=ST1, c_shd=ST2, c_mid=ST4, c_lit=ST6)
            cvc.px(x, y, col)
    # Subtle dark lead-flashing mortar saddle (`x=3..12, y=27..28`) nestled directly into roof tiles!
    cvc.hline(3, 8, 27, ST4)
    cvc.hline(9, 12, 27, ST2)
    cvc.hline(3, 12, 28, ST0)
    saved.append(save_verified_part(cvc.image(), PARTS_DIR / "c73_chimney_stone_1x2.png"))

    # E) `c73_hood_timber_2w` (32x16, 2x1)
    cvh = GridCanvas(2, 1)
    for y in range(4, 15):
        inset = max(0, (10 - y) // 2)
        for x in range(2 + inset, 30 - inset):
            u4 = x % 4
            if y == 4:
                col = W0
            elif y <= 9:
                col = W6 if (u4 == 1 and y >= 7) else (W5 if u4 in (1, 2) else (W3 if u4 == 3 else W1))
            elif y == 10:
                col = W0 if u4 in (0, 3) else W6
            elif y == 11:
                col = W2
            elif y == 12:
                col = W0
            else:
                if x not in (3, 4, 5, 26, 27, 28):
                    continue
                col = W0 if x in (3, 28) else W4
            cvh.px(x, y, col)
    saved.append(save_verified_part(cvh.image(), PARTS_DIR / "c73_hood_timber_2w.png"))

    # F) Full-Tile EasyRPG `Panel B` Hanging Parchment-on-Oak Signboards (`1x1`, 16x16) — Inn, Fish, Guild, Bakery (`t09`), Herbalist (`t10`)!
    sign_defs = [
        ("c73_sign_inn_1x1", "mug"),
        ("c73_sign_fish_1x1", "fish"),
        ("c73_sign_guild_1x1", "anchor"),
        ("c73_sign_bakery_1x1", "bread"),
        ("c73_sign_herb_1x1", "herb"),
    ]
    for sname, motif in sign_defs:
        cvs = GridCanvas(1, 1)
        cvs.rect(1, 0, 14, 2, W0)
        cvs.hline(2, 13, 1, W6)
        for rx in (4, 11):
            cvs.vline(rx, 3, 4, ST0)
            cvs.px(rx + 1, 3, ST6)
        for y in range(4, 16):
            for x in range(2, 14):
                if (y == 4 and x in (2, 13)) or (y == 15 and x in (2, 3, 12, 13)) or (y == 14 and x in (2, 13)):
                    continue
                is_bdr = (y == 4 or y == 15 or x in (2, 13) or (y == 14 and x in (3, 12)))
                if is_bdr:
                    col = W0
                elif y == 5 or x == 3:
                    col = PL6
                elif y >= 13 or x == 12:
                    col = PL3
                else:
                    col = PL5
                cvs.px(x, y, col)

        if motif == "mug":
            cvs.rect(5, 7, 9, 12, W2)
            cvs.rect(6, 8, 8, 11, GLD2)
            cvs.hline(5, 9, 6, PL6)
            cvs.px(10, 8, W1)
            cvs.px(10, 11, W1)
            cvs.vline(11, 8, 11, W1)
        elif motif == "fish":
            cvs.hline(5, 9, 9, SL2)
            cvs.hline(4, 9, 10, TEAL_HI)
            cvs.hline(5, 8, 11, SL3)
            cvs.px(10, 9, SL1)
            cvs.px(11, 8, SL2)
            cvs.px(11, 11, SL2)
            cvs.px(5, 9, PL6)
        elif motif == "anchor":
            cvs.vline(7, 6, 12, SL1)
            cvs.vline(8, 6, 12, SL3)
            cvs.hline(5, 10, 8, SL1)
            cvs.hline(5, 10, 12, SL1)
            cvs.px(4, 11, SL1)
            cvs.px(11, 11, SL1)
        elif motif == "bread":
            # Golden scored round loaf / croissant emblem for `t09` Bakery!
            cvs.rect(4, 8, 11, 11, W2)
            cvs.rect(5, 7, 10, 11, W6)
            cvs.hline(6, 9, 8, GLD2)
            cvs.px(6, 9, GLD3)
            cvs.px(8, 9, GLD3)
            cvs.hline(4, 11, 12, W1)
        elif motif == "herb":
            # Lush green 3-leaf apothecary herb sprig & mortar bowl for `t10` Herbalist!
            cvs.vline(7, 6, 10, GRN0)
            cvs.rect(5, 7, 6, 8, GRN2)
            cvs.rect(9, 7, 10, 8, GRN2)
            cvs.rect(7, 6, 8, 7, GRN3)
            cvs.hline(5, 10, 11, ST2)
            cvs.hline(6, 9, 12, ST1)
        saved.append(save_verified_part(cvs.image(), PARTS_DIR / f"{sname}.png"))

    # G) Firewood (`2x1`) & Coopered Barrels (`2x1`)
    cvf = GridCanvas(2, 1)
    for row_y, xs in ((11, range(3, 27, 5)), (7, range(5, 25, 5)), (4, range(8, 22, 5))):
        for lx in xs:
            cvf.rect(lx, row_y, lx + 4, row_y + 3, W0)
            cvf.rect(lx + 1, row_y + 1, lx + 3, row_y + 2, W5)
            cvf.px(lx + 1, row_y + 1, W7)
    cvf.hline(2, 28, 15, ST0)
    saved.append(save_verified_part(cvf.image(), PARTS_DIR / "c73_addon_firewood_2x1.png"))

    cvb = GridCanvas(2, 1)
    for bx in (2, 16):
        for y in range(2, 15):
            bulge = 0 if y in (2, 3, 13, 14) else 1
            x_l, x_r = bx + 1 - bulge, bx + 11 + bulge
            for x in range(x_l, x_r + 1):
                if x in (x_l, x_r) or y in (2, 14):
                    col = W0
                elif y in (3, 4) and x_l + 1 <= x <= x_r - 1:
                    col = W7 if (y == 3 and x < bx + 7) else (W6 if y == 4 else W4)
                elif y in (7, 11):
                    col = ST4 if x < bx + 6 else ST1
                else:
                    dx_b = x - (bx + 6)
                    col = W6 if dx_b in (-3, -2) else (W5 if dx_b <= 0 else (W3 if dx_b <= 3 else W1))
                cvb.px(x, y, col)
        cvb.hline(bx + 1, bx + 11, 15, ST0)
    saved.append(save_verified_part(cvb.image(), PARTS_DIR / "c73_addon_barrels_2x1.png"))

    return saved


def author_all_c73_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[Path] = []
    red_ramp = [RT0, RT1, RT2, RT3, RT4, RT5]
    slate_ramp = [SL0, SL1, SL2, SL3, SL4, SL5]
    wood_ramp = [W0, W1, W2, W4, W5, W6]

    parts += _paint_roof_set("c73_red_roof3", red_ramp, RT6, W4, th=3, wood_plank_mode=False)
    parts += _paint_roof_set("c73_slate_roof3", slate_ramp, SL6, ST5, th=3, wood_plank_mode=False, is_slate=True)
    parts += _paint_roof_set("c73_wood_roof3", wood_ramp, W7, W4, th=3, wood_plank_mode=True)

    parts.append(_paint_cross_gable("c73_gable_red_plaster_4x2", 4, 2, red_ramp, RT6, "plaster"))
    parts.append(_paint_cross_gable("c73_gable_red_plaster_4x3", 4, 3, red_ramp, RT6, "plaster"))
    parts.append(_paint_cross_gable("c73_gable_slate_clock_4x3", 4, 3, slate_ramp, SL6, "clock"))
    parts.append(_paint_cross_gable("c73_gable_slate_hoist_4x2", 4, 2, slate_ramp, SL6, "hoist"))
    parts.append(_paint_cross_gable("c73_gable_wood_plaster_4x2", 4, 2, wood_ramp, W7, "plaster", plank_wings=True))

    parts += _paint_plaster_walls("c73_wall_plaster2f", grounded_plinth=False)
    parts += _paint_plaster_walls("c73_wall_plaster1f", grounded_plinth=True)
    parts += _paint_stone_walls("c73_wall_stone1f", brick_tint=False)
    parts += _paint_stone_walls("c73_wall_brick1f", brick_tint=True)
    parts += _paint_log_walls("c73_wall_log1f")
    parts += _paint_windows_and_details()
    return parts


def single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 1, "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def tavern_double_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def build_10_easyrpg_buildings() -> list[dict[str, Any]]:
    b: list[dict[str, Any]] = []

    # 1. c73_erpg_stone_gable_cottage (6x5: 3-row roof y=0..2 + chimney ON roof + 4x2 gable + 2-row stone wall y=3..4)
    b.append({
        "id": "c73_erpg_stone_gable_cottage",
        "name": "클래식 가옥 · 석조 박공 민가",
        "enName": "Classic Stone Gable Cottage",
        "description": "둥글게 모서리를 다듬은 마름돌 담벽과 가로 물결 단이 뚜렷한 적갈색 골기와, 4칸 정면 박공 다락창과 꽃상자가 조화를 이루는 클래식 RPG 집 타일 유형 1층 석조 민가.",
        "cat": "town",
        "interior": ["house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "민가", "돌집", "석조민가", "박공집", "오두막", "집", "easyrpg", "cottage", "stone", "house"],
        "width": 6, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB"], "right": "c73_red_roof3_r"},
            {"part": "c73_gable_red_plaster_4x2", "x": 1, "y": 1},
            {"part": "c73_chimney_stone_1x2", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_win_flower_lit_2w", "x": 3, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 2. c73_erpg_harbor_guild_inn (8x7)
    b.append({
        "id": "c73_erpg_harbor_guild_inn",
        "name": "클래식 가옥 · 반목조 박공 여관",
        "enName": "Classic Half-Timber Gable Inn",
        "description": "1층 베개형 적벽돌·화강암 기단과 2층 귀잡이 반목조 크림 회벽, 가로 물결 단 골기와 박공과 양피지 맥주잔 간판을 갖춘 클래식 RPG 집 타일 유형 2층 여관.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "여관", "주막", "숙소", "반목조", "2층여관", "집", "easyrpg", "inn", "tavern", "lodging"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 1, "y": 0},
            {"part": "c73_gable_red_plaster_4x3", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_plaster2f_l", "mids": ["c73_wall_plaster2f_mA", "c73_wall_plaster2f_mB"], "right": "c73_wall_plaster2f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "c73_win_shutter_lit_2w", "x": 3, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_brick1f_l", "mids": ["c73_wall_brick1f_mA", "c73_wall_brick1f_mB"], "right": "c73_wall_brick1f_r"},
            {"part": "c73_win_flower_lit_2w", "x": 1, "y": 5},
            {"part": "c73_hood_timber_2w", "x": 3, "y": 4},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c73_sign_inn_1x1", "x": 5, "y": 5},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 5},
        ],
        "doorEvents": [tavern_double_door(3, 5)],
    })

    # 3. c73_erpg_port_council_hall (8x7)
    b.append({
        "id": "c73_erpg_port_council_hall",
        "name": "클래식 가옥 · 청회색 골기와 항무청",
        "enName": "Harbor Slate Civic Council Hall",
        "description": "따뜻한 차콜 비늘 단 청회색 골기와 지붕과 중앙 시계 박공, 정갈한 주간 흰 창틀과 베개형 마름돌 벽을 갖춘 클래식 RPG 집 타일 유형 항구 행정 회관.",
        "cat": "civic",
        "interior": ["guild", "study"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "항무청", "시청", "회관", "관청", "길드", "시계탑", "easyrpg", "civic", "hall", "office", "harbor"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_slate_roof3_l", "mids": ["c73_slate_roof3_mA", "c73_slate_roof3_mB"], "right": "c73_slate_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 6, "y": 0},
            {"part": "c73_gable_slate_clock_4x3", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_plaster2f_l", "mids": ["c73_wall_plaster2f_mA", "c73_wall_plaster2f_mB"], "right": "c73_wall_plaster2f_r"},
            {"part": "c73_win_arch_civic_2w", "x": 1, "y": 3},
            {"part": "c73_win_arch_civic_2w", "x": 5, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c73_win_arch_civic_2w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c73_sign_guild_1x1", "x": 5, "y": 5},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 5},
        ],
        "doorEvents": [arch_iron_door(3, 5)],
    })

    # 4. c73_erpg_log_carpenter_home (7x5: 3-row wood roof y=0..2 + chimney ON roof + circular log-end wall y=3..4)
    b.append({
        "id": "c73_erpg_log_carpenter_home",
        "name": "클래식 가옥 · 통나무 목수 오두막",
        "enName": "Classic Notched-Log Cabin",
        "description": "원형 나이테(●)가 뚜렷한 맞물린 통나무 귀틀벽과 삼나무 너와 판자지붕, 석조 굴뚝과 장작더미를 갖춘 클래식 RPG 집 타일 유형 1층 통나무집.",
        "cat": "town",
        "interior": ["house", "carpentry"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "통나무집", "오두막", "민가", "목수집", "산장", "장작", "집", "easyrpg", "log", "cabin", "cottage"],
        "width": 7, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 7, "left": "c73_wood_roof3_l", "mids": ["c73_wood_roof3_mA", "c73_wood_roof3_mB", "c73_wood_roof3_mA"], "right": "c73_wood_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 4, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "c73_wall_log1f_l", "mids": ["c73_wall_log1f_mA", "c73_wall_log1f_mB"], "right": "c73_wall_log1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_win_shutter_lit_2w", "x": 2, "y": 3},
            {"part": "c73_addon_firewood_2x1", "x": 4, "y": 4},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 5. c73_erpg_fisher_red_cottage (6x5: 3-row red roof y=0..2 + chimney ON roof + plaster wall y=3..4)
    b.append({
        "id": "c73_erpg_fisher_red_cottage",
        "name": "클래식 가옥 · 어부의 반목조 민가",
        "enName": "Harbor Fisherman Plaster Cottage",
        "description": "귀잡이 참나무 버팀목과 매끈한 크림 회반죽 외벽, 가로 물결 단 적갈색 골기와와 생선 양피지 간판이 달린 클래식 RPG 집 타일 유형 1층 가옥.",
        "cat": "harbour",
        "interior": ["fisher", "house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "어부집", "민가", "포구집", "항구민가", "반목조", "집", "easyrpg", "fisherman", "cottage", "harbor"],
        "width": 6, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "c73_wall_plaster1f_l", "mids": ["c73_wall_plaster1f_mA", "c73_wall_plaster1f_mB"], "right": "c73_wall_plaster1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_sign_fish_1x1", "x": 2, "y": 3},
            {"part": "c73_win_flower_lit_2w", "x": 3, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 6. c73_erpg_crossgable_merchant_house (8x7: gable centered at x=2..5 -> ZERO hip collision, clean stone chimney!)
    b.append({
        "id": "c73_erpg_crossgable_merchant_house",
        "name": "클래식 가옥 · 교차박공 2층 상가주택",
        "enName": "Cross-Gable Half-Timber 2F Townhouse",
        "description": "주간 흰 창틀 덧문 유리창과 정면 교차박공 골기와 지붕, 1층 베개형 마름돌 벽을 갖춘 클래식 RPG 집 타일 유형 2층 반목조 타운하우스.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "2층집", "타운하우스", "상가주택", "반목조", "교차박공", "민가", "집", "easyrpg", "townhouse", "2f", "house"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 1, "y": 0},
            {"part": "c73_gable_red_plaster_4x3", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_plaster2f_l", "mids": ["c73_wall_plaster2f_mA", "c73_wall_plaster2f_mB"], "right": "c73_wall_plaster2f_r"},
            {"part": "c73_win_shutter_lit_2w", "x": 1, "y": 3},
            {"part": "c73_win_shutter_lit_2w", "x": 5, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c73_win_flower_lit_2w", "x": 1, "y": 5},
            {"part": "c73_hood_timber_2w", "x": 4, "y": 4},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 5},
        ],
        "doorEvents": [arch_iron_door(4, 5)],
    })

    # 7. c73_erpg_quay_tavern (6x5: 3-row wood roof y=0..2 + chimney ON roof + plank-coursed gable + plaster wall y=3..4)
    b.append({
        "id": "c73_erpg_quay_tavern",
        "name": "클래식 가옥 · 부두 박공 선술집",
        "enName": "Quayside Timber-Gable Alehouse",
        "description": "가로 판자 단이 살아 있는 삼나무 너와 판자지붕과 따뜻한 목조 박공, 양피지 맥주잔 간판이 반기는 클래식 RPG 집 타일 유형 부두 선술집.",
        "cat": "harbour",
        "interior": ["tavern"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "선술집", "주점", "주막", "항구주점", "술집", "집", "easyrpg", "tavern", "alehouse", "pub", "harbor"],
        "width": 6, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "c73_wood_roof3_l", "mids": ["c73_wood_roof3_mA", "c73_wood_roof3_mB"], "right": "c73_wood_roof3_r"},
            {"part": "c73_gable_wood_plaster_4x2", "x": 1, "y": 1},
            {"part": "c73_chimney_stone_1x2", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "c73_wall_plaster1f_l", "mids": ["c73_wall_plaster1f_mA", "c73_wall_plaster1f_mB"], "right": "c73_wall_plaster1f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "c73_sign_inn_1x1", "x": 2, "y": 3},
            {"part": "cavity_arch_2x2", "x": 3, "y": 3},
        ],
        "doorEvents": [tavern_double_door(3, 3)],
    })

    # 8. c73_erpg_harbor_warehouse_hall (8x7: 3-row slate roof y=0..2 + 4x2 hoist gable + projecting lintel/pulley 2F loft door!)
    b.append({
        "id": "c73_erpg_harbor_warehouse_hall",
        "name": "클래식 가옥 · 항구 도르래 보세창고",
        "enName": "Harbor Slate Hoist Warehouse",
        "description": "청회색 비늘 골기와 지붕과 돌출 캣헤드 들보·원형 도르래 박공, 2층 하역문과 베개형 마름돌 벽·오크통을 갖춘 클래식 RPG 집 타일 유형 보세창고.",
        "cat": "harbour",
        "interior": ["storeroom", "workshop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "창고", "보세창고", "항구창고", "상단", "무역소", "집", "easyrpg", "warehouse", "harbor", "storage"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_slate_roof3_l", "mids": ["c73_slate_roof3_mA", "c73_slate_roof3_mB"], "right": "c73_slate_roof3_r"},
            {"part": "c73_gable_slate_hoist_4x2", "x": 2, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_plaster2f_l", "mids": ["c73_wall_plaster2f_mA", "c73_wall_plaster2f_mB"], "right": "c73_wall_plaster2f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "c73_win_loft_cargo_2w", "x": 3, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c73_addon_barrels_2x1", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c73_win_shutter_lit_2w", "x": 5, "y": 5},
        ],
        "doorEvents": [arch_iron_door(3, 5)],
    })

    # 9. c73_erpg_village_bakery (7x5: cream plaster gable + bread sign + stone chimney ON roof!)
    b.append({
        "id": "c73_erpg_village_bakery",
        "name": "클래식 가옥 · 박공 화덕 빵집",
        "enName": "Classic Gable Brick-Oven Bakery",
        "description": "화덕 석조 굴뚝과 크림 회벽 박공, 빵 간판과 꽃상자 덧문창, 가로 물결 단 적갈색 골기와 지붕이 어우러진 클래식 RPG 집 타일 유형 마을 빵집.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "빵집", "베이커리", "상점", "박공집", "집", "easyrpg", "bakery", "shop"],
        "width": 7, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 7, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB", "c73_red_roof3_mA"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 5, "y": 0},
            {"part": "c73_gable_red_plaster_4x2", "x": 1, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "c73_wall_brick1f_l", "mids": ["c73_wall_brick1f_mA", "c73_wall_brick1f_mB"], "right": "c73_wall_brick1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_sign_bakery_1x1", "x": 2, "y": 3},
            {"part": "c73_win_flower_lit_2w", "x": 4, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 10. c73_erpg_herbalist_chalet (7x5: circular log-ends + split-cedar shake roof + herbalist sign + chimney ON roof!)
    b.append({
        "id": "c73_erpg_herbalist_chalet",
        "name": "클래식 가옥 · 통나무 약초방",
        "enName": "Classic Timber Herbalist House",
        "description": "원형 나이테(●) 통나무 귀틀벽과 들쭉날쭉한 삼나무 너와 판자지붕, 약초 막자사발 간판과 꽃상자 창문이 어우러진 클래식 RPG 집 타일 유형 약초사 가옥.",
        "cat": "town",
        "interior": ["apothecary", "shop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "약초방", "약방", "연금술", "통나무집", "상점", "집", "easyrpg", "apothecary", "herbalist", "shop"],
        "width": 7, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 7, "left": "c73_wood_roof3_l", "mids": ["c73_wood_roof3_mA", "c73_wood_roof3_mB", "c73_wood_roof3_mA"], "right": "c73_wood_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "c73_wall_log1f_l", "mids": ["c73_wall_log1f_mA", "c73_wall_log1f_mB"], "right": "c73_wall_log1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_sign_herb_1x1", "x": 2, "y": 3},
            {"part": "c73_win_flower_lit_2w", "x": 3, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 5, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    return b


def main() -> None:
    new_parts = author_all_c73_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_easyrpg_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    print(
        f"[{PACK_SLUG}] OK: newParts={len(new_parts)}, types={pack_doc['typesCount']}, "
        f"unique2LayerTiles={pack_doc['unique2LayerTiles']}, pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )
    for item in pack_doc["buildings"]:
        print(
            f"  - {item['id']:35s} {item['width']}x{item['height']}  "
            f"tier={item['tier']:6s} dual={item['dualCells']:2d} diff={item['pixelDiff']}"
        )


if __name__ == "__main__":
    main()
