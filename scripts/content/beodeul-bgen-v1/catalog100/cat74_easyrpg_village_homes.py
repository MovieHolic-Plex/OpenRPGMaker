#!/usr/bin/env python3
"""Category 74 (`cat74_easyrpg_village_homes` — EasyRPG 90%+ 시각 문법 클래식 마을 민가·상점·대장간·예배당·모험가길드 10종) Builder.

Complements `cat73_easyrpg_harbor_houses` (10 harbor/town houses) with 10 inland village & town archetypes
spanning all 3 `beodeulVillage.ts` width classes (`small` 4x5 x4, `medium` 5x5..6x5 x4, `large` 7x7..9x7 x2),
strictly locked to `harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0, #000000=0px).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
import cat73_easyrpg_harbor_houses as c73  # noqa: E402
from cat73_easyrpg_harbor_houses import (  # noqa: E402
    BK0,
    BK1,
    BK2,
    BK3,
    BK4,
    FLW_R,
    GLD0,
    GLD1,
    GLD2,
    GLD3,
    GLS_DK,
    GLS_HI,
    GLS_LT,
    GLS_MD,
    GRN0,
    GRN1,
    GRN2,
    GRN3,
    GridCanvas,
    PL0,
    PL1,
    PL2,
    PL3,
    PL4,
    PL5,
    PL6,
    RT0,
    RT1,
    RT2,
    RT3,
    RT4,
    RT5,
    RT6,
    SL0,
    SL1,
    SL2,
    SL3,
    SL4,
    SL5,
    SL6,
    ST0,
    ST1,
    ST2,
    ST3,
    ST4,
    ST5,
    ST6,
    ST7,
    TEAL_HI,
    W0,
    W1,
    W2,
    W3,
    W4,
    W5,
    W6,
    W7,
    WIN_S,
    WIN_W,
    arch_iron_door,
    single_oak_door,
    tavern_double_door,
)

PACK_SLUG = "cat74_easyrpg_village_homes"
PACK_TITLE = "버들항 새 집 유형 · 클래식 RPG 마을 소형민가·상점·예배당·길드 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"
C73_PARTS_DIR = BGEN_ROOT / "catalog100" / "cat73_easyrpg_harbor_houses" / "parts"

BLU_LT = pal_color("#3fa2ae")
BLU_DK = pal_color("#5650b5")


def _paint_compact_gable_2x2(
    name: str,
    roof_ramp: list[tuple[int, int, int, int]],
    ridge_hi: tuple[int, int, int, int],
    *,
    stone_face: bool = False,
    plank_wings: bool = False,
) -> Path:
    """Compact 2x2 (`32x32`) front gable for `4x5` small cottages (`x=1..2, y=1`, zero hip collision!)."""
    cv = GridCanvas(2, 2)
    W, H = cv.w, cv.h
    mid = (W - 1) * 0.5
    y_apex = 3
    slope_k = 0.52
    for y in range(y_apex, H):
        for x in range(1, W - 1):
            dx = x - mid
            adx = abs(dx)
            y_roof_outer = y_apex + adx * slope_k
            skirt_h = 6.2
            y_barge_top = y_roof_outer + skirt_h
            y_ped_top = y_barge_top + 3.5
            if y < y_roof_outer - 0.3:
                continue
            if y < y_barge_top:
                dy_r = y - y_roof_outer
                if adx < 1.0:
                    col = ridge_hi if 1.0 <= dy_r < skirt_h - 1.0 else roof_ramp[1]
                elif dy_r < 1.1:
                    col = W0 if plank_wings else roof_ramp[0]
                elif dy_r < 2.3:
                    col = W7 if (plank_wings and dx < 0) else (ridge_hi if dx < 0 else roof_ramp[5])
                else:
                    in_gc = (y - y_apex) % 5
                    if dx < 0:
                        col = ridge_hi if in_gc == 0 else (roof_ramp[5] if in_gc <= 2 else (roof_ramp[3] if in_gc == 3 else roof_ramp[1]))
                    else:
                        col = roof_ramp[5] if in_gc == 0 else (roof_ramp[4] if in_gc <= 2 else (roof_ramp[2] if in_gc == 3 else roof_ramp[1]))
                cv.px(x, y, col)
            elif y < y_ped_top:
                dy_b = y - y_barge_top
                col = W0 if (dy_b < 0.9 or dy_b >= 2.7) else ((W7 if dx < 0 else W4) if dy_b < 1.9 else (W5 if dx < 0 else W2))
                cv.px(x, y, col)
            else:
                if x < 3 or x >= W - 3:
                    continue
                if x in (3, 4, W - 5, W - 4):
                    col = W0 if x in (3, W - 4) else (W6 if x == 4 else W3)
                    cv.px(x, y, col)
                    continue
                if y >= H - 2:
                    cv.px(x, y, W5 if y == H - 2 else W0)
                    continue
                if stone_face:
                    col = c73._pillowed_stone_tone(x, y, c_mort=ST1, c_shd=ST3, c_mid=ST5, c_lit=ST6)
                else:
                    col = c73._erpg_cream_plaster_tone(x, y, int(y_ped_top), H - 3)
                cv.px(x, y, col)

    # Crisp centered 4x5 EasyRPG attic vent/window
    cx = W // 2
    cy = H - 7
    cv.rect(cx - 3, cy - 2, cx + 2, cy + 2, W0)
    cv.rect(cx - 2, cy - 1, cx + 1, cy + 1, GLS_LT)
    cv.px(cx - 2, cy - 1, GLS_DK)
    cv.vline(cx - 1, cy - 1, cy + 1, WIN_W)
    cv.hline(cx - 2, cx + 1, cy, WIN_W)
    cv.hline(cx - 3, cx + 2, cy + 2, WIN_S)
    return save_verified_part(cv.image(), PARTS_DIR / f"{name}.png", check_dark0=True)


def _paint_chapel_belfry_4x3() -> Path:
    """4x3 (`64x48`) Slate Chapel Belfry Gable with arched bell-alcove, golden bell & trefoil emblem."""
    slate_ramp = [SL0, SL1, SL2, SL3, SL4, SL5]
    # Start from the verified 4x3 slate gable geometry by painting directly onto GridCanvas(4, 3)
    cv = GridCanvas(4, 3)
    W, H = cv.w, cv.h
    mid = (W - 1) * 0.5
    y_apex = 6
    slope_k = 0.58
    for y in range(y_apex, H):
        for x in range(W):
            dx = x - mid
            adx = abs(dx)
            y_roof_outer = y_apex + adx * slope_k
            skirt_h = 10.5
            y_barge_top = y_roof_outer + skirt_h
            y_ped_top = y_barge_top + 4.0
            if y < y_roof_outer - 0.35:
                continue
            if y < y_barge_top:
                dy_r = y - y_roof_outer
                gc_idx = (y - y_apex) // 6
                in_gc = (y - y_apex) % 6
                u6 = (int(abs(dx)) + (gc_idx % 2) * 3) % 6
                if adx < 1.1:
                    col = SL6 if 1.0 <= dy_r < skirt_h - 1.0 else SL1
                elif dy_r < 1.15:
                    col = SL0
                elif dy_r < 2.55:
                    col = SL6 if dx < 0 else SL5
                elif dx < 0:
                    col = SL6 if (in_gc == 0 and u6 != 0) else (SL5 if in_gc <= 1 else (SL4 if in_gc in (2, 3) else (SL5 if (in_gc == 4 and u6 in (2, 3, 4)) else SL2)))
                else:
                    col = SL5 if (in_gc == 0 and u6 != 0) else (SL4 if in_gc <= 1 else (SL3 if in_gc in (2, 3) else SL1))
                cv.px(x, y, col)
            elif y < y_ped_top:
                dy_b = y - y_barge_top
                col = ST0 if (dy_b < 0.95 or dy_b >= 3.1) else ((ST7 if dx < 0 else ST5) if dy_b < 2.1 else (ST5 if dx < 0 else ST3))
                cv.px(x, y, col)
            else:
                if x < 2 or x >= W - 2:
                    continue
                if x in (2, 3, 4, W - 5, W - 4, W - 3):
                    col = ST0 if x in (2, W - 3) else (ST6 if x == 3 else ST3)
                    cv.px(x, y, col)
                    continue
                if y >= H - 3:
                    cv.px(x, y, [ST6, ST4, ST0][y - (H - 3)])
                    continue
                col = c73._pillowed_stone_tone(x, y, c_mort=ST1, c_shd=ST3, c_mid=ST5, c_lit=ST6)
                cv.px(x, y, col)

    # Golden finial ornament at apex + arched belfry alcove with bronze bell (`cx = 32`)
    cx = W // 2
    cv.vline(cx, 2, 6, GLD2)
    cv.hline(cx - 2, cx + 2, 4, GLD3)
    cv.px(cx, 2, GLD3)

    # Dark arched bell opening (`y = 26..40`) + gleaming golden bell
    for py in range(26, 41):
        for px in range(cx - 5, cx + 6):
            if py < 30 and (px - cx) ** 2 + (py - 30) ** 2 > 26:
                continue
            if px in (cx - 5, cx + 5) or py == 26:
                cv.px(px, py, ST7 if px < cx else ST2)
            else:
                cv.px(px, py, ST0)
    # Bronze bell silhouette inside alcove
    cv.hline(cx - 1, cx + 1, 29, GLD1)
    cv.rect(cx - 2, 30, cx + 2, 34, GLD2)
    cv.vline(cx - 1, 30, 34, GLD3)
    cv.hline(cx - 3, cx + 3, 35, GLD2)
    cv.px(cx - 2, 35, GLD3)
    cv.px(cx, 37, GLD3)
    cv.hline(cx - 6, cx + 6, 41, ST6)
    return save_verified_part(cv.image(), PARTS_DIR / "c74_gable_slate_belfry_4x3.png", check_dark0=True)


def _paint_c74_signs_windows_and_addons() -> list[Path]:
    saved: list[Path] = []

    def _sign_board_base() -> GridCanvas:
        cv = GridCanvas(1, 1)
        # Hanging iron bracket + warm oak/parchment 12x10 plaque
        cv.hline(1, 14, 2, ST0)
        cv.hline(2, 13, 3, ST5)
        cv.px(4, 4, ST1)
        cv.px(11, 4, ST1)
        cv.rect(2, 5, 13, 14, W0)
        cv.rect(3, 6, 12, 13, PL5)
        cv.hline(3, 12, 6, PL6)
        cv.hline(3, 12, 13, PL2)
        return cv

    # 1. Weapon & Armor Shop Sign (`c74_sign_weapon_1x1`: gleaming sword + red crest shield)
    cv_w = _sign_board_base()
    cv_w.rect(6, 7, 10, 11, BK3)
    cv_w.rect(7, 8, 9, 10, FLW_R)
    cv_w.px(8, 12, BK2)
    for d in range(5):
        cv_w.px(4 + d, 11 - d, WIN_W)
        cv_w.px(5 + d, 11 - d, ST4)
    cv_w.px(4, 12, GLD2)
    cv_w.px(5, 10, GLD2)
    saved.append(save_verified_part(cv_w.image(), PARTS_DIR / "c74_sign_weapon_1x1.png", check_dark0=True))

    # 2. General / Potion Goods Sign (`c74_sign_potion_1x1`: sapphire potion flask + cork)
    cv_p = _sign_board_base()
    cv_p.hline(7, 8, 7, W4)
    cv_p.hline(6, 9, 8, WIN_W)
    cv_p.rect(5, 9, 10, 12, BLU_DK)
    cv_p.rect(6, 9, 9, 11, BLU_LT)
    cv_p.px(6, 10, WIN_W)
    saved.append(save_verified_part(cv_p.image(), PARTS_DIR / "c74_sign_potion_1x1.png", check_dark0=True))

    # 3. Blacksmith Forge Sign (`c74_sign_anvil_1x1`: dark steel anvil + golden spark)
    cv_a = _sign_board_base()
    cv_a.hline(4, 11, 8, ST2)
    cv_a.hline(5, 11, 9, ST5)
    cv_a.rect(6, 10, 9, 11, ST1)
    cv_a.hline(5, 10, 12, ST0)
    cv_a.px(8, 7, GLD2)
    cv_a.px(10, 7, FLW_R)
    saved.append(save_verified_part(cv_a.image(), PARTS_DIR / "c74_sign_anvil_1x1.png", check_dark0=True))

    # 4. Adventurer's Guild Sign (`c74_sign_adventurer_1x1`: golden winged compass crest)
    cv_g = _sign_board_base()
    cv_g.rect(3, 6, 12, 13, BLU_DK)
    cv_g.hline(4, 11, 9, GLD3)
    cv_g.hline(5, 10, 10, GLD2)
    cv_g.vline(7, 7, 12, GLD3)
    cv_g.vline(8, 7, 12, GLD1)
    cv_g.px(4, 8, WIN_W)
    cv_g.px(11, 8, WIN_W)
    saved.append(save_verified_part(cv_g.image(), PARTS_DIR / "c74_sign_adventurer_1x1.png", check_dark0=True))

    # 5. Twin-Flue Brick Forge Chimney (`c74_chimney_forge_1x2`: mounted ON roof slope with flashing collar!)
    cv_fc = GridCanvas(1, 2)
    cv_fc.rect(1, 5, 14, 24, BK0)
    for y in range(6, 24):
        for x in range(2, 14):
            cv_fc.px(x, y, c73._pillowed_stone_tone(x, y, c_mort=BK1, c_shd=BK2, c_mid=BK3, c_lit=BK4))
    cv_fc.rect(0, 4, 15, 6, ST0)
    cv_fc.hline(1, 14, 4, ST6)
    cv_fc.hline(1, 14, 5, ST4)
    cv_fc.rect(2, 2, 6, 4, ST0)
    cv_fc.rect(3, 3, 5, 4, FLW_R)
    cv_fc.rect(9, 2, 13, 4, ST0)
    cv_fc.rect(10, 3, 12, 4, GLD1)
    # Crisp lead/stone roof-flashing collar at base (`y=23..25`)
    cv_fc.hline(0, 15, 23, ST5)
    cv_fc.hline(1, 14, 24, ST2)
    cv_fc.hline(2, 13, 25, ST0)
    saved.append(save_verified_part(cv_fc.image(), PARTS_DIR / "c74_chimney_forge_1x2.png", check_dark0=True))

    # 6. Chapel Stained-Glass Lancet Pair (`c74_win_stained_2w`: 2x2 upper window)
    cv_st = GridCanvas(2, 2)
    for ox in (3, 18):
        cv_st.rect(ox, 5, ox + 10, 25, ST0)
        cv_st.hline(ox + 2, ox + 8, 4, ST0)
        for py in range(6, 25):
            for px in range(ox + 1, ox + 10):
                if py == 6 and px in (ox + 1, ox + 9):
                    cv_st.px(px, py, ST5)
                    continue
                band = (px + py) % 5
                col = GLD2 if band == 0 else (BLU_LT if band in (1, 2) else (FLW_R if band == 3 else TEAL_HI))
                if px == ox + 5 or py in (13, 19):
                    col = ST1
                cv_st.px(px, py, col)
        cv_st.hline(ox - 1, ox + 11, 25, ST6)
        cv_st.hline(ox - 1, ox + 11, 26, ST2)
    saved.append(save_verified_part(cv_st.image(), PARTS_DIR / "c74_win_stained_2w.png", check_dark0=True))

    # 7. Outdoor Smithy Anvil & Quench Barrel Addon (`c74_addon_anvil_2x1`: 2x1 grounded at wall base)
    cv_av = GridCanvas(2, 1)
    # Left: oak water quench tub (`x=2..12`)
    cv_av.rect(2, 4, 12, 14, W0)
    cv_av.rect(3, 5, 11, 7, BLU_LT)
    cv_av.hline(4, 9, 5, WIN_W)
    cv_av.rect(3, 8, 11, 13, W4)
    cv_av.vline(4, 8, 13, W6)
    cv_av.hline(3, 11, 10, ST4)
    cv_av.hline(2, 12, 15, ST0)
    # Right: heavy iron anvil on oak stump (`x=16..29`)
    cv_av.rect(19, 10, 26, 14, W2)
    cv_av.vline(20, 10, 14, W5)
    cv_av.hline(15, 29, 6, ST0)
    cv_av.hline(16, 28, 7, ST6)
    cv_av.rect(18, 8, 27, 9, ST3)
    cv_av.hline(18, 27, 15, ST0)
    saved.append(save_verified_part(cv_av.image(), PARTS_DIR / "c74_addon_anvil_2x1.png", check_dark0=True))

    # 8. Farmhouse Potted Flowers & Milk Churn Addon (`c74_addon_garden_2x1`: 2x1 grounded at wall base)
    cv_gd = GridCanvas(2, 1)
    # Silver-tin milk churn (`x=3..10`)
    cv_gd.rect(4, 3, 9, 5, ST5)
    cv_gd.hline(5, 8, 3, ST7)
    cv_gd.rect(3, 6, 10, 14, ST3)
    cv_gd.vline(4, 6, 13, ST6)
    cv_gd.vline(5, 6, 13, WIN_W)
    cv_gd.hline(3, 10, 14, ST0)
    # Terracotta flower planter (`x=14..29`)
    cv_gd.rect(15, 9, 28, 14, RT1)
    cv_gd.rect(16, 10, 27, 13, RT4)
    cv_gd.hline(15, 28, 9, RT5)
    for fx in range(15, 29):
        cv_gd.px(fx, 7, GRN2 if fx % 2 == 0 else GRN1)
        cv_gd.px(fx, 8, GRN1 if fx % 3 != 0 else GRN0)
    for fx, fc in ((17, FLW_R), (20, GLD2), (23, WIN_W), (26, FLW_R)):
        cv_gd.px(fx, 6, fc)
        cv_gd.px(fx + 1, 7, fc)
    cv_gd.hline(15, 28, 15, ST0)
    saved.append(save_verified_part(cv_gd.image(), PARTS_DIR / "c74_addon_garden_2x1.png", check_dark0=True))

    # 9. Compact Stone Ridge Chimney (`c74_chimney_ridge_1x1`: 1x1 on inner ridge tile y=0, zero hip overhang!)
    cv_rc = GridCanvas(1, 1)
    cv_rc.rect(3, 3, 12, 14, ST0)
    for y in range(4, 14):
        for x in range(4, 12):
            cv_rc.px(x, y, c73._pillowed_stone_tone(x, y, c_mort=ST1, c_shd=ST3, c_mid=ST4, c_lit=ST6))
    cv_rc.rect(2, 2, 13, 4, ST0)
    cv_rc.hline(3, 12, 2, ST6)
    cv_rc.hline(3, 12, 3, ST4)
    cv_rc.rect(5, 1, 10, 2, ST0)
    cv_rc.hline(6, 9, 1, BK2)
    cv_rc.hline(2, 13, 14, ST5)
    cv_rc.hline(3, 12, 15, ST0)
    saved.append(save_verified_part(cv_rc.image(), PARTS_DIR / "c74_chimney_ridge_1x1.png", check_dark0=True))

    # 10. Compact 1x1 Upper Sash Window (`c74_win_upper_1x1`: 1x1 for row y=3 above 2x1 ground addons at y=4!)
    cv_uw = GridCanvas(1, 1)
    cv_uw.rect(3, 3, 12, 14, W0)
    cv_uw.rect(4, 4, 11, 13, WIN_W)
    cv_uw.vline(11, 4, 13, WIN_S)
    cv_uw.hline(4, 11, 13, WIN_S)
    for py in range(5, 13):
        for px in range(5, 11):
            if px in (7, 8) or py == 9:
                cv_uw.px(px, py, WIN_S if px == 8 else WIN_W)
            else:
                d = (px - 5) + (py - 5)
                cv_uw.px(px, py, WIN_W if d == 3 else (BLU_LT if d in (2, 4) else ST3))
    cv_uw.hline(2, 13, 14, WIN_W)
    cv_uw.hline(2, 13, 15, ST2)
    saved.append(save_verified_part(cv_uw.image(), PARTS_DIR / "c74_win_upper_1x1.png", check_dark0=True))

    return saved


def author_all_c74_parts() -> list[Path]:
    # Ensure c73 shared parts exist first
    if not (C73_PARTS_DIR / "c73_red_roof3_l.png").is_file():
        c73.author_all_c73_parts()
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    red_ramp = [RT0, RT1, RT2, RT3, RT4, RT5]
    slate_ramp = [SL0, SL1, SL2, SL3, SL4, SL5]
    wood_ramp = [W0, W1, W2, W4, W5, W6]
    parts: list[Path] = [
        _paint_compact_gable_2x2("c74_gable_red_plaster_2x2", red_ramp, RT6, stone_face=False),
        _paint_compact_gable_2x2("c74_gable_slate_stone_2x2", slate_ramp, SL6, stone_face=True),
        _paint_compact_gable_2x2("c74_gable_wood_plaster_2x2", wood_ramp, W7, plank_wings=True),
        _paint_chapel_belfry_4x3(),
    ]
    parts += _paint_c74_signs_windows_and_addons()
    return parts


def build_10_classic_village_buildings() -> list[dict[str, Any]]:
    b: list[dict[str, Any]] = []

    # 1. c74_erpg_red_gable_cottage (4x5 SMALL: compact red pantile cottage w/ 2x2 front gable)
    b.append({
        "id": "c74_erpg_red_gable_cottage",
        "name": "클래식 가옥 · 소형 적기와 박공집",
        "enName": "Compact Red-Tile Gable Cottage",
        "description": "4×5 아담한 체급에 가로 물결 단 적갈색 골기와 지붕과 2칸 다락 박공창, 귀잡이 반목조 크림 회벽을 갖춘 클래식 RPG 소형 민가.",
        "cat": "town",
        "interior": ["house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "소형민가", "민가", "작은집", "적기와", "박공집", "집", "easyrpg", "cottage", "small", "house"],
        "width": 4, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 4, "left": "c73_red_roof3_l", "mids": [], "right": "c73_red_roof3_r"},
            {"part": "c74_chimney_ridge_1x1", "x": 2, "y": 0},
            {"part": "c74_gable_red_plaster_2x2", "x": 1, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "c73_wall_plaster1f_l", "mids": ["c73_wall_plaster1f_mA", "c73_wall_plaster1f_mB"], "right": "c73_wall_plaster1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 2, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 2. c74_erpg_slate_stone_cottage (4x5 SMALL: compact teal-slate ashlar stone cottage)
    b.append({
        "id": "c74_erpg_slate_stone_cottage",
        "name": "클래식 가옥 · 소형 청기와 석조집",
        "enName": "Compact Slate-Roof Stone Cottage",
        "description": "청회색 비늘 골기와 지붕과 다듬은 마름돌 박공·외벽, 주간 흰 격자 유리창이 단정하게 어우러진 4×5 클래식 RPG 소형 석조 민가.",
        "cat": "town",
        "interior": ["house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "소형민가", "석조집", "돌집", "청기와", "민가", "집", "easyrpg", "cottage", "slate", "stone", "house"],
        "width": 4, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 4, "left": "c73_slate_roof3_l", "mids": [], "right": "c73_slate_roof3_r"},
            {"part": "c74_chimney_ridge_1x1", "x": 1, "y": 0},
            {"part": "c74_gable_slate_stone_2x2", "x": 1, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "cavity_single_1x2", "x": 2, "y": 3},
        ],
        "doorEvents": [single_oak_door(2, 3)],
    })

    # 3. c74_erpg_log_woodsman_hut (4x5 SMALL: compact cedar-shake notched-log cabin)
    b.append({
        "id": "c74_erpg_log_woodsman_hut",
        "name": "클래식 가옥 · 소형 통나무 산골집",
        "enName": "Compact Woodsman Log Cabin",
        "description": "원형 나이테(●) 통나무 귀틀벽과 삼나무 너와 판자지붕, 돌 굴뚝을 갖춘 4×5 아담한 클래식 RPG 숲속·산골 통나무 오두막.",
        "cat": "town",
        "interior": ["house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "소형민가", "통나무집", "산골집", "오두막", "나무꾼", "민가", "집", "easyrpg", "log", "cabin", "hut"],
        "width": 4, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 4, "left": "c73_wood_roof3_l", "mids": [], "right": "c73_wood_roof3_r"},
            {"part": "c74_chimney_ridge_1x1", "x": 2, "y": 0},
            {"part": "c74_gable_wood_plaster_2x2", "x": 1, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "c73_wall_log1f_l", "mids": ["c73_wall_log1f_mA", "c73_wall_log1f_mB"], "right": "c73_wall_log1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 2, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 4. c74_erpg_timber_weaver_home (4x5 SMALL: warm brick & red-pantile cottage)
    b.append({
        "id": "c74_erpg_timber_weaver_home",
        "name": "클래식 가옥 · 소형 적벽돌 민가",
        "enName": "Compact Warm-Brick Village Home",
        "description": "따뜻한 적벽돌 1층 담벽과 적갈색 골기와 지붕, 참나무 문과 단창이 조화를 이루는 4×5 클래식 RPG 소형 마을 살림집.",
        "cat": "town",
        "interior": ["house"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "소형민가", "적벽돌", "민가", "살림집", "작은집", "집", "easyrpg", "brick", "cottage", "house"],
        "width": 4, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 4, "left": "c73_red_roof3_l", "mids": [], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "c73_wall_brick1f_l", "mids": ["c73_wall_brick1f_mA", "c73_wall_brick1f_mB"], "right": "c73_wall_brick1f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "cavity_single_1x2", "x": 2, "y": 3},
        ],
        "doorEvents": [single_oak_door(2, 3)],
    })

    # 5. c74_erpg_weapon_armor_shop (5x5 MEDIUM: classic JRPG Weapon & Armor Shop)
    b.append({
        "id": "c74_erpg_weapon_armor_shop",
        "name": "클래식 가옥 · 검과 방패 무구점",
        "enName": "Classic RPG Weapon & Armor Shop",
        "description": "검과 붉은 방패 문장 간판과 다듬은 마름돌 외벽, 적갈색 골기와 지붕과 주간 흰 창틀 격자창을 갖춘 정통 JRPG 무기·방어구 상점.",
        "cat": "town",
        "interior": ["weapon_shop", "shop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "무기점", "방어구점", "무구점", "장비점", "상점", "가게", "집", "easyrpg", "weapon", "armor", "shop"],
        "width": 5, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 3, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB", "c73_wall_stone1f_mA"], "right": "c73_wall_stone1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c74_sign_weapon_1x1", "x": 2, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 3, "y": 3},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 6. c74_erpg_general_goods_store (5x5 MEDIUM: classic JRPG Item / Potion General Store)
    b.append({
        "id": "c74_erpg_general_goods_store",
        "name": "클래식 가옥 · 물약 잡화상점",
        "enName": "Classic RPG Item & Potion Shop",
        "description": "푸른 물약병 간판과 청회색 비늘 골기와 지붕, 반목조 크림 회벽과 격자 유리창이 반기는 정통 JRPG 도구·잡화 상점.",
        "cat": "town",
        "interior": ["general_store", "shop"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "도구점", "잡화점", "상점", "물약점", "가게", "집", "easyrpg", "item", "general_store", "shop"],
        "width": 5, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "c73_slate_roof3_l", "mids": ["c73_slate_roof3_mA"], "right": "c73_slate_roof3_r"},
            {"part": "c74_gable_slate_stone_2x2", "x": 1, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "c73_wall_plaster1f_l", "mids": ["c73_wall_plaster1f_mA", "c73_wall_plaster1f_mB", "c73_wall_plaster1f_mA"], "right": "c73_wall_plaster1f_r"},
            {"part": "c73_win_single_lit_1w", "x": 1, "y": 3},
            {"part": "cavity_single_1x2", "x": 2, "y": 3},
            {"part": "c74_sign_potion_1x1", "x": 3, "y": 3},
        ],
        "doorEvents": [single_oak_door(2, 3)],
    })

    # 7. c74_erpg_blacksmith_forge (6x5 MEDIUM: classic JRPG Blacksmith Forge w/ twin-flue furnace & outdoor anvil)
    b.append({
        "id": "c74_erpg_blacksmith_forge",
        "name": "클래식 가옥 · 화덕 모루 대장간",
        "enName": "Classic Brick-Furnace Blacksmith",
        "description": "쌍화구 벽돌 화덕 굴뚝과 모루 간판, 앞마당 강철 모루·담금질 물통과 적벽돌 작업장을 갖춘 클래식 RPG 마을 대장간.",
        "cat": "town",
        "interior": ["forge", "smithy"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "대장간", "공방", "야장", "모루", "화덕", "집", "easyrpg", "blacksmith", "forge", "smithy"],
        "width": 6, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "c73_slate_roof3_l", "mids": ["c73_slate_roof3_mA", "c73_slate_roof3_mB"], "right": "c73_slate_roof3_r"},
            {"part": "c74_chimney_forge_1x2", "x": 4, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "c73_wall_brick1f_l", "mids": ["c73_wall_brick1f_mA", "c73_wall_brick1f_mB"], "right": "c73_wall_brick1f_r"},
            {"part": "cavity_arch_2x2", "x": 1, "y": 3},
            {"part": "c74_sign_anvil_1x1", "x": 3, "y": 3},
            {"part": "c74_win_upper_1x1", "x": 4, "y": 3},
            {"part": "c74_addon_anvil_2x1", "x": 3, "y": 4},
        ],
        "doorEvents": [arch_iron_door(1, 3)],
    })

    # 8. c74_erpg_country_farmhouse (6x5 MEDIUM: cedar-shake country farmhouse w/ milk churn & flower planter)
    b.append({
        "id": "c74_erpg_country_farmhouse",
        "name": "클래식 가옥 · 너와지붕 시골 농가",
        "enName": "Cedar-Gable Country Farmhouse",
        "description": "삼나무 너와 판자지붕과 정면 박공창, 따뜻한 크림 회벽과 우유통·화분 마당 소품이 어우러진 클래식 RPG 농촌 살림집.",
        "cat": "town",
        "interior": ["house", "farmhouse"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "농가", "시골집", "민가", "너와집", "목장집", "집", "easyrpg", "farmhouse", "country", "cottage"],
        "width": 6, "height": 5,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "c73_wood_roof3_l", "mids": ["c73_wood_roof3_mA", "c73_wood_roof3_mB"], "right": "c73_wood_roof3_r"},
            {"part": "c74_gable_wood_plaster_2x2", "x": 2, "y": 1},
            {"part": "c73_chimney_stone_1x2", "x": 4, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "c73_wall_plaster1f_l", "mids": ["c73_wall_plaster1f_mA", "c73_wall_plaster1f_mB"], "right": "c73_wall_plaster1f_r"},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c73_win_single_lit_1w", "x": 2, "y": 3},
            {"part": "c74_win_upper_1x1", "x": 4, "y": 3},
            {"part": "c74_addon_garden_2x1", "x": 3, "y": 4},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # 9. c74_erpg_village_chapel (8x7 LARGE LANDMARK: symmetrical slate belfry chapel w/ stained glass)
    b.append({
        "id": "c74_erpg_village_chapel",
        "name": "클래식 가옥 · 청기와 종탑 예배당",
        "enName": "Classic Slate-Belfry Village Chapel",
        "description": "황금 종이 걸린 청회색 종루 중앙 박공과 스테인드글라스 아치 채광창, 다듬은 마름돌 성벽과 철장식 양문을 갖춘 클래식 RPG 마을 예배당·성당.",
        "cat": "civic",
        "interior": ["chapel"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "예배당", "교회", "성당", "신전", "종탑", "성소", "easyrpg", "chapel", "church", "sanctuary"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_slate_roof3_l", "mids": ["c73_slate_roof3_mA", "c73_slate_roof3_mB"], "right": "c73_slate_roof3_r"},
            {"part": "c74_gable_slate_belfry_4x3", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c74_win_stained_2w", "x": 1, "y": 3},
            {"part": "c74_win_stained_2w", "x": 5, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_stone1f_l", "mids": ["c73_wall_stone1f_mA", "c73_wall_stone1f_mB"], "right": "c73_wall_stone1f_r"},
            {"part": "c73_win_arch_civic_2w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c73_win_arch_civic_2w", "x": 5, "y": 5},
        ],
        "doorEvents": [arch_iron_door(3, 5)],
    })

    # 10. c74_erpg_adventurer_guild (8x7 LARGE ANCHOR: symmetrical grand 2F Adventurer's Guild Hall)
    b.append({
        "id": "c74_erpg_adventurer_guild",
        "name": "클래식 가옥 · 2층 모험가 길드관",
        "enName": "Classic Grand Adventurer Guildhall",
        "description": "적갈색 골기와 2층 대지붕과 정면 중앙 박공, 황금 날개 문장 간판과 참나무 차양 양문·적벽돌 1층을 갖춘 클래식 RPG 모험가 길드 본관.",
        "cat": "civic",
        "interior": ["great_hall", "guild", "study"],
        "tags": ["클래식가옥", "새집유형", "classic-rpg-house", "모험가길드", "길드", "길드회관", "회관", "본관", "촌장집", "easyrpg", "guild", "adventurer", "hall"],
        "width": 8, "height": 7,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "c73_red_roof3_l", "mids": ["c73_red_roof3_mA", "c73_red_roof3_mB"], "right": "c73_red_roof3_r"},
            {"part": "c73_chimney_stone_1x2", "x": 1, "y": 0},
            {"part": "c73_gable_red_plaster_4x3", "x": 2, "y": 0},
            {"part": "c73_chimney_stone_1x2", "x": 6, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "c73_wall_plaster2f_l", "mids": ["c73_wall_plaster2f_mA", "c73_wall_plaster2f_mB"], "right": "c73_wall_plaster2f_r"},
            {"part": "c73_win_shutter_lit_2w", "x": 1, "y": 3},
            {"part": "c73_win_arch_civic_2w", "x": 3, "y": 3},
            {"part": "c73_win_shutter_lit_2w", "x": 5, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "c73_wall_brick1f_l", "mids": ["c73_wall_brick1f_mA", "c73_wall_brick1f_mB"], "right": "c73_wall_brick1f_r"},
            {"part": "c73_win_flower_lit_2w", "x": 1, "y": 5},
            {"part": "c73_hood_timber_2w", "x": 3, "y": 4},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c74_sign_adventurer_1x1", "x": 5, "y": 5},
            {"part": "c73_win_single_lit_1w", "x": 6, "y": 5},
        ],
        "doorEvents": [tavern_double_door(3, 5)],
    })

    return b


def main() -> None:
    new_parts = author_all_c74_parts()
    lib = UnifiedPartLibrary([PARTS_DIR, C73_PARTS_DIR])
    buildings = build_10_classic_village_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=9,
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
