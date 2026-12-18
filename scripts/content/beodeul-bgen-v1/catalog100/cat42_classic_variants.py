#!/usr/bin/env python3
"""Category 42 (`cat42_classic_variants`) — 9 Owner-Selected Classic Alternate Variants (409 Total!).

Preserves the 9 distinct pre-revision architectural silhouettes the owner liked alongside
their revised counterparts so both BEFORE and AFTER designs coexist in `beodeul_city`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import UnifiedPartLibrary, emit_pack_outputs

PACK_SLUG = "cat42_classic_variants"
PACK_TITLE = "클래식 별관·원형돔·원통탑 변주 9종 (Before 공존)"
OUT_DIR = ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG

BUILDINGS = json.loads(r"""[
  {
    "id": "c42_classic_balcony_grand_tavern",
    "name": "클래식 2층 발코니 대여관",
    "enName": "Classic Grand Balcony Tavern",
    "description": "붉은 길드 배너와 좌우 2층 보행 발코니 테라스, 전정 야외 맥주석과 본관·별관 복수 출입문을 갖춘 초대형 대여관·연회장.",
    "cat": "town",
    "interior": [
      "tavern"
    ],
    "tags": [
      "building-gen",
      "cat03_inns_taverns",
      "여관",
      "주점",
      "선술집",
      "숙소",
      "호텔",
      "tavern",
      "inn",
      "pub",
      "lodging",
      "대여관",
      "발코니여관",
      "길드주점",
      "연회장",
      "grand-tavern",
      "balcony-inn",
      "guild-tavern",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 16,
    "height": 12,
    "stamps": [
      {
        "macro": "ridge_span",
        "x": 1,
        "y": 0,
        "w": 14,
        "left": "tc2_roof_main_l",
        "mids": [
          "tc2_roof_main_mA",
          "tc2_roof_main_mB",
          "tc2_roof_main_mA",
          "tc2_roof_main_mB",
          "tc2_roof_main_mA",
          "tc2_roof_main_mB",
          "tc2_roof_main_mA",
          "tc2_roof_main_mB",
          "tc2_roof_main_mA",
          "tc2_roof_main_mB"
        ],
        "right": "tc2_roof_main_r"
      },
      {
        "part": "tc2_roof_hatch_2w",
        "x": 4,
        "y": 1
      },
      {
        "part": "tc2_roof_fern_2w",
        "x": 11,
        "y": 0
      },
      {
        "macro": "band_span",
        "x": 1,
        "y": 3,
        "w": 14,
        "left": "tc2_frieze_plaster_l",
        "mids": [
          "tc2_frieze_plaster_mA",
          "tc2_frieze_plaster_mB"
        ],
        "right": "tc2_frieze_plaster_r"
      },
      {
        "macro": "wall_span",
        "x": 1,
        "y": 4,
        "w": 14,
        "left": "tc2_wall_plaster2f_l",
        "mids": [
          "tc2_wall_plaster2f_mA",
          "tc2_wall_plaster2f_mB"
        ],
        "right": "tc2_wall_plaster2f_r"
      },
      {
        "part": "cavity_double_2x2",
        "x": 1,
        "y": 4
      },
      {
        "part": "door_tavern_double_f0",
        "x": 1,
        "y": 4
      },
      {
        "part": "tc_win_flowerbox_lit_2w",
        "x": 3,
        "y": 4
      },
      {
        "part": "tc2_banner_guild_1x2",
        "x": 5,
        "y": 3
      },
      {
        "part": "c03_win_warm_hearth_2w",
        "x": 6,
        "y": 4
      },
      {
        "part": "c03_win_warm_hearth_2w",
        "x": 8,
        "y": 4
      },
      {
        "part": "tc2_banner_guild_1x2",
        "x": 10,
        "y": 3
      },
      {
        "part": "tc_win_flowerbox_lit_2w",
        "x": 11,
        "y": 4
      },
      {
        "part": "cavity_double_2x2",
        "x": 13,
        "y": 4
      },
      {
        "part": "door_tavern_double_f0",
        "x": 13,
        "y": 4
      },
      {
        "part": "tc2_wing_outer_l",
        "x": 0,
        "y": 4
      },
      {
        "part": "tc2_wing_outer_r",
        "x": 15,
        "y": 4
      },
      {
        "part": "tc2_deck_floor_l",
        "x": 1,
        "y": 6
      },
      {
        "part": "tc2_deck_floor_m",
        "x": 2,
        "y": 6
      },
      {
        "part": "tc2_deck_floor_r",
        "x": 3,
        "y": 6
      },
      {
        "part": "tc2_terrace_rail_3x2",
        "x": 1,
        "y": 6
      },
      {
        "part": "tc2_deck_floor_l",
        "x": 12,
        "y": 6
      },
      {
        "part": "tc2_deck_floor_m",
        "x": 13,
        "y": 6
      },
      {
        "part": "tc2_deck_floor_r",
        "x": 14,
        "y": 6
      },
      {
        "part": "tc2_terrace_rail_3x2",
        "x": 12,
        "y": 6
      },
      {
        "part": "tc2_valley_hip_l",
        "x": 4,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mA",
        "x": 5,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mB",
        "x": 6,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mA",
        "x": 7,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mB",
        "x": 8,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mA",
        "x": 9,
        "y": 6
      },
      {
        "part": "tc2_portico_roof_mB",
        "x": 10,
        "y": 6
      },
      {
        "part": "tc2_valley_hip_r",
        "x": 11,
        "y": 6
      },
      {
        "part": "tc2_wing_eave_dormer",
        "x": 1,
        "y": 8
      },
      {
        "part": "tc2_wing_eave_m",
        "x": 2,
        "y": 8
      },
      {
        "part": "tc2_wing_eave_dormer",
        "x": 3,
        "y": 8
      },
      {
        "part": "tc2_wing_eave_dormer",
        "x": 12,
        "y": 8
      },
      {
        "part": "tc2_wing_eave_m",
        "x": 13,
        "y": 8
      },
      {
        "part": "tc2_wing_eave_dormer",
        "x": 14,
        "y": 8
      },
      {
        "macro": "band_span",
        "x": 5,
        "y": 7,
        "w": 6,
        "left": "tc2_frieze_brick_l",
        "mids": [
          "tc2_frieze_brick_mA",
          "tc2_frieze_brick_mB"
        ],
        "right": "tc2_frieze_brick_r"
      },
      {
        "macro": "wall_span",
        "x": 5,
        "y": 8,
        "w": 6,
        "left": "tc2_wall_brick1f_l",
        "mids": [
          "tc2_wall_brick1f_mA",
          "tc2_wall_brick1f_mB"
        ],
        "right": "tc2_wall_brick1f_r"
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 5,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 6,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 7,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 8,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 9,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 10,
        "y": 10
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 5,
        "y": 11
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 6,
        "y": 11
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 7,
        "y": 11
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 8,
        "y": 11
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 9,
        "y": 11
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 10,
        "y": 11
      },
      {
        "part": "tc2_banner_crest_alt_1x2",
        "x": 5,
        "y": 7
      },
      {
        "part": "tc2_portico_pier_1x2",
        "x": 5,
        "y": 9
      },
      {
        "part": "c03_sign_wine_cask_1x1",
        "x": 6,
        "y": 8
      },
      {
        "part": "cavity_double_2x2",
        "x": 7,
        "y": 8
      },
      {
        "part": "c03_sign_mug_1x1",
        "x": 9,
        "y": 8
      },
      {
        "part": "tc2_banner_crest_alt_1x2",
        "x": 10,
        "y": 7
      },
      {
        "part": "tc2_portico_pier_1x2",
        "x": 10,
        "y": 9
      },
      {
        "part": "c03_addon_tavern_table_2x1",
        "x": 5,
        "y": 11
      },
      {
        "macro": "band_span",
        "x": 0,
        "y": 9,
        "w": 5,
        "left": "tc2_frieze_brick_l",
        "mids": [
          "tc2_frieze_brick_mA",
          "tc2_frieze_brick_mB",
          "tc2_frieze_brick_mA"
        ],
        "right": "tc2_frieze_brick_r"
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 10,
        "w": 5,
        "left": "tc2_wall_brick1f_l",
        "mids": [
          "tc2_wall_brick1f_mA",
          "tc2_wall_brick1f_mB",
          "tc2_wall_brick1f_mA"
        ],
        "right": "tc2_wall_brick1f_r"
      },
      {
        "part": "c03_addon_lantern_post_1x2",
        "x": 0,
        "y": 10
      },
      {
        "part": "cavity_double_2x2",
        "x": 1,
        "y": 10
      },
      {
        "part": "door_tavern_double_f0",
        "x": 1,
        "y": 10
      },
      {
        "part": "tc2_win_guild_arch_1w",
        "x": 3,
        "y": 10
      },
      {
        "part": "c03_sign_inn_bed_1x1",
        "x": 4,
        "y": 10
      },
      {
        "macro": "band_span",
        "x": 11,
        "y": 9,
        "w": 5,
        "left": "tc2_frieze_brick_l",
        "mids": [
          "tc2_frieze_brick_mA",
          "tc2_frieze_brick_mB",
          "tc2_frieze_brick_mA"
        ],
        "right": "tc2_frieze_brick_r"
      },
      {
        "macro": "wall_span",
        "x": 11,
        "y": 10,
        "w": 5,
        "left": "tc2_wall_brick1f_l",
        "mids": [
          "tc2_wall_brick1f_mA",
          "tc2_wall_brick1f_mB",
          "tc2_wall_brick1f_mA"
        ],
        "right": "tc2_wall_brick1f_r"
      },
      {
        "part": "tc2_vine_climb_1x2",
        "x": 11,
        "y": 10
      },
      {
        "part": "tc_win_leaded_tavern_2w",
        "x": 12,
        "y": 10
      },
      {
        "part": "ci_addon_twin_lamp_1w",
        "x": 14,
        "y": 10
      },
      {
        "part": "c03_addon_keg_rack_2x1",
        "x": 14,
        "y": 11
      }
    ],
    "doorEvents": [
      {
        "x": 7,
        "y": 8,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip"
      }
    ]
  },
  {
    "id": "c42_classic_rotunda_marble_library",
    "name": "원형 돔 백대리석 도서관",
    "enName": "Classic Rotunda Marble Library",
    "description": "청석 로툰다 돔과 좌우 백대리석 열람동 앞으로 고전 페디먼트 지붕과 열주 현관이 1칸 돌출되어 깊은 공간감을 이루는 시립 중앙 도서관.",
    "cat": "town",
    "interior": [
      "study",
      "great_hall"
    ],
    "tags": [
      "도서관",
      "시립도서관",
      "백대리석",
      "서고",
      "열람실",
      "학술",
      "library",
      "archive",
      "rotunda",
      "marble",
      "scholar",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 12,
    "height": 10,
    "stamps": [
      {
        "macro": "ridge_span",
        "x": 0,
        "y": 1,
        "w": 12,
        "left": "rm_roof_l",
        "mids": [
          "rm_roof_mA"
        ],
        "right": "rm_roof_r"
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 4,
        "w": 12,
        "left": "rm_wall_marble2f_l",
        "mids": [
          "rm_wall_marble2f_mA",
          "rm_wall_marble2f_mB"
        ],
        "right": "rm_wall_marble2f_r"
      },
      {
        "part": "rm_win_pediment_day_2w",
        "x": 1,
        "y": 4
      },
      {
        "part": "rm_win_pediment_day_2w",
        "x": 9,
        "y": 4
      },
      {
        "macro": "band_span",
        "x": 0,
        "y": 6,
        "w": 12,
        "left": "rm_band_l",
        "mids": [
          "rm_band_m"
        ],
        "right": "rm_band_r"
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 7,
        "w": 12,
        "left": "rm_wall_rustic1f_l",
        "mids": [
          "rm_wall_rustic1f_mA",
          "rm_wall_rustic1f_mB"
        ],
        "right": "rm_wall_rustic1f_r"
      },
      {
        "part": "rm_win_juliette_lit_2w",
        "x": 1,
        "y": 7
      },
      {
        "part": "rm_win_juliette_lit_2w",
        "x": 9,
        "y": 7
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 9,
        "y": 7
      },
      {
        "part": "cg_rotunda_library_dome_6w",
        "x": 3,
        "y": 0
      },
      {
        "part": "cg_gable_valley_6w",
        "x": 3,
        "y": 3
      },
      {
        "part": "cg_gable_pediment_6w",
        "x": 3,
        "y": 5
      },
      {
        "macro": "wall_span",
        "x": 3,
        "y": 7,
        "w": 6,
        "left": "rm_wall_marble2f_l",
        "mids": [
          "rm_wall_marble2f_mA",
          "rm_wall_marble2f_mB"
        ],
        "right": "rm_wall_marble2f_r"
      },
      {
        "macro": "wall_span",
        "x": 3,
        "y": 8,
        "w": 6,
        "left": "rm_wall_rustic1f_l",
        "mids": [
          "rm_wall_rustic1f_mA",
          "rm_wall_rustic1f_mB"
        ],
        "right": "rm_wall_rustic1f_r"
      },
      {
        "part": "rs_col_paladin_pier",
        "x": 3,
        "y": 7
      },
      {
        "part": "rs_col_paladin_pier",
        "x": 4,
        "y": 7
      },
      {
        "part": "cavity_arch_2x2",
        "x": 5,
        "y": 8
      },
      {
        "part": "rs_col_paladin_pier",
        "x": 7,
        "y": 7
      },
      {
        "part": "rs_col_paladin_pier",
        "x": 8,
        "y": 7
      }
    ],
    "doorEvents": [
      {
        "x": 5,
        "y": 8,
        "w": 2,
        "h": 2,
        "cavityPart": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  },
  {
    "id": "c42_classic_tshape_town_hall",
    "name": "클래식 T자 구 시청사",
    "enName": "Classic T-Shape Old Town Hall",
    "description": "전진 돌출한 2층 중앙 집정관 홀 양옆으로 처마 관통 다락 도머와 포고령 게시판이 놓인 단차 날개동이 펼쳐진 T자형 시청사·관청.",
    "cat": "town",
    "interior": [
      "great_hall",
      "waiting_room"
    ],
    "tags": [
      "시청",
      "시청사",
      "관청",
      "행정관",
      "촌장집",
      "집정관실",
      "공고판",
      "town_hall",
      "city_hall",
      "civic",
      "government",
      "dormer",
      "town",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 14,
    "height": 9,
    "stamps": [
      {
        "part": "dw_roof_verge_l",
        "x": 0,
        "y": 3
      },
      {
        "part": "dw_roof_mid_a",
        "x": 1,
        "y": 3
      },
      {
        "part": "dw_roof_mid_b",
        "x": 2,
        "y": 3
      },
      {
        "part": "dw_roof_mid_a",
        "x": 3,
        "y": 3
      },
      {
        "part": "dw_roof_wing_join_r",
        "x": 4,
        "y": 3
      },
      {
        "part": "dw_wall_dormer_3w",
        "x": 1,
        "y": 4
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 6,
        "w": 5,
        "left": "dw_wall_plaster1f_l",
        "mids": [
          "dw_wall_plaster1f_mA",
          "dw_wall_plaster1f_mB",
          "dw_wall_plaster1f_mA"
        ],
        "right": "dw_wall_plaster1f_mB"
      },
      {
        "part": "dw_win_dormer_arch_lit_1w",
        "x": 2,
        "y": 5
      },
      {
        "part": "c07_addon_notice_board_2x1",
        "x": 1,
        "y": 7
      },
      {
        "part": "tc_win_casement_lit_1w",
        "x": 3,
        "y": 6
      },
      {
        "part": "dw_roof_wing_join_l",
        "x": 9,
        "y": 3
      },
      {
        "part": "dw_roof_mid_b",
        "x": 10,
        "y": 3
      },
      {
        "part": "dw_roof_mid_a",
        "x": 11,
        "y": 3
      },
      {
        "part": "dw_roof_mid_b",
        "x": 12,
        "y": 3
      },
      {
        "part": "dw_roof_verge_r",
        "x": 13,
        "y": 3
      },
      {
        "part": "dw_wall_dormer_3w",
        "x": 10,
        "y": 4
      },
      {
        "part": "dw_wall_vestibule_shadow_l",
        "x": 9,
        "y": 6
      },
      {
        "part": "dw_wall_plaster1f_mA",
        "x": 10,
        "y": 6
      },
      {
        "part": "dw_wall_plaster1f_mB",
        "x": 11,
        "y": 6
      },
      {
        "part": "dw_wall_plaster1f_mA",
        "x": 12,
        "y": 6
      },
      {
        "part": "dw_wall_plaster1f_r",
        "x": 13,
        "y": 6
      },
      {
        "part": "tc_win_casement_lit_1w",
        "x": 10,
        "y": 6
      },
      {
        "part": "dw_win_dormer_arch_lit_1w",
        "x": 11,
        "y": 5
      },
      {
        "part": "c07_addon_notice_board_2x1",
        "x": 11,
        "y": 7
      },
      {
        "part": "dw_roof_verge_l",
        "x": 5,
        "y": 1
      },
      {
        "part": "dw_roof_mid_a",
        "x": 6,
        "y": 1
      },
      {
        "part": "dw_roof_mid_b",
        "x": 7,
        "y": 1
      },
      {
        "part": "dw_roof_verge_r",
        "x": 8,
        "y": 1
      },
      {
        "part": "ci_crown_weathervane_2x2",
        "x": 6,
        "y": 0
      },
      {
        "part": "dw_wall_step_center_l",
        "x": 5,
        "y": 4
      },
      {
        "part": "dw_wall_step_center_r",
        "x": 8,
        "y": 4
      },
      {
        "part": "dw_wall_plaster_eave_mA",
        "x": 6,
        "y": 4
      },
      {
        "part": "dw_wall_plaster_eave_mA",
        "x": 7,
        "y": 4
      },
      {
        "part": "dw_wall_plaster_flush_mB",
        "x": 6,
        "y": 5
      },
      {
        "part": "dw_wall_plaster_flush_mB",
        "x": 7,
        "y": 5
      },
      {
        "part": "dw_band_stone_m",
        "x": 6,
        "y": 6
      },
      {
        "part": "dw_band_stone_m",
        "x": 7,
        "y": 6
      },
      {
        "part": "dw_wall_plaster1f_mA",
        "x": 6,
        "y": 7
      },
      {
        "part": "dw_wall_plaster1f_mB",
        "x": 7,
        "y": 7
      },
      {
        "part": "dw_wall_plaster_foot_l",
        "x": 5,
        "y": 8
      },
      {
        "part": "dw_wall_plaster_foot_r",
        "x": 8,
        "y": 8
      },
      {
        "part": "cg_win_civic_council_2w",
        "x": 6,
        "y": 4
      },
      {
        "part": "c07_addon_marble_urns_1x2",
        "x": 5,
        "y": 7
      },
      {
        "part": "cavity_double_2x2",
        "x": 6,
        "y": 7
      },
      {
        "part": "c07_addon_marble_urns_1x2",
        "x": 8,
        "y": 7
      }
    ],
    "doorEvents": [
      {
        "x": 6,
        "y": 7,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip"
      }
    ]
  },
  {
    "id": "c42_classic_lshape_stone_terrace",
    "name": "클래식 L자 석조 옥상테라스 저택",
    "enName": "Classic L-Shape Stone Terrace Manor",
    "description": "좌측 조약돌 옥상 데크와 대리석 난간 화단, 우측 2층 박공 다락동이 L자 단차로 맞물린 애슐러 석조 저택.",
    "cat": "town",
    "interior": [
      "house",
      "study"
    ],
    "tags": [
      "저택",
      "대저택",
      "귀족",
      "별장",
      "영주관",
      "장원",
      "mansion",
      "manor",
      "estate",
      "villa",
      "noble",
      "aristocratic",
      "L자저택",
      "옥상데크",
      "조약돌테라스",
      "석조난간",
      "l-shape",
      "rooftop-deck",
      "balustrade",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 11,
    "height": 10,
    "stamps": [
      {
        "part": "rd_deck_west_hip_1x5",
        "x": 0,
        "y": 3
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 1,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 2,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 3
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 5,
        "y": 3
      },
      {
        "part": "rd_cobble_deck_mA",
        "x": 1,
        "y": 4
      },
      {
        "part": "rd_cobble_deck_mC",
        "x": 2,
        "y": 4
      },
      {
        "part": "rd_cobble_deck_mB",
        "x": 3,
        "y": 4
      },
      {
        "part": "rd_cobble_deck_mD",
        "x": 4,
        "y": 4
      },
      {
        "part": "rd_cobble_deck_mA",
        "x": 5,
        "y": 4
      },
      {
        "part": "rd_cobble_deck_mD",
        "x": 1,
        "y": 5
      },
      {
        "part": "rd_cobble_deck_mB",
        "x": 2,
        "y": 5
      },
      {
        "part": "rd_cobble_deck_mA",
        "x": 3,
        "y": 5
      },
      {
        "part": "rd_cobble_deck_mC",
        "x": 4,
        "y": 5
      },
      {
        "part": "rd_cobble_deck_mD",
        "x": 5,
        "y": 5
      },
      {
        "part": "rd_cobble_deck_mB",
        "x": 1,
        "y": 6
      },
      {
        "part": "rd_cobble_deck_mA",
        "x": 2,
        "y": 6
      },
      {
        "part": "rd_cobble_deck_mC",
        "x": 3,
        "y": 6
      },
      {
        "part": "rd_cobble_deck_mB",
        "x": 4,
        "y": 6
      },
      {
        "part": "rd_cobble_deck_mA",
        "x": 5,
        "y": 6
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 1,
        "y": 4
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 1,
        "y": 5
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 5,
        "y": 4
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 5,
        "y": 5
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 1,
        "y": 6
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 2,
        "y": 6
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 6
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 6
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 5,
        "y": 6
      },
      {
        "part": "c08_addon_marble_balustrade_2x1",
        "x": 2,
        "y": 6
      },
      {
        "part": "c08_addon_topiary_urn_1x2",
        "x": 4,
        "y": 3
      },
      {
        "part": "rd_skirt_eave_mA",
        "x": 1,
        "y": 7
      },
      {
        "part": "rd_skirt_eave_mB",
        "x": 2,
        "y": 7
      },
      {
        "part": "rd_skirt_eave_mA",
        "x": 3,
        "y": 7
      },
      {
        "part": "rd_skirt_eave_mB",
        "x": 4,
        "y": 7
      },
      {
        "part": "rd_skirt_eave_mA",
        "x": 5,
        "y": 7
      },
      {
        "part": "rd_skirt_eave_r",
        "x": 6,
        "y": 7
      },
      {
        "part": "c08_crest_pediment_2x1",
        "x": 3,
        "y": 7
      },
      {
        "part": "c08_chimney_noble_pair_2x2",
        "x": 7,
        "y": 0
      },
      {
        "part": "rd_gable_cap_4x2",
        "x": 6,
        "y": 1
      },
      {
        "part": "rd_penthouse_back_l_1x1",
        "x": 6,
        "y": 4
      },
      {
        "part": "rd_penthouse_back_r_1x1",
        "x": 9,
        "y": 4
      },
      {
        "part": "tc_gable_front_4w",
        "x": 6,
        "y": 3
      },
      {
        "part": "rd_penthouse_wall_4x1",
        "x": 6,
        "y": 5
      },
      {
        "part": "rd_wing_east_hip_1x4",
        "x": 10,
        "y": 3
      },
      {
        "part": "rd_l_valley_step_1x1",
        "x": 6,
        "y": 6
      },
      {
        "part": "rd_skirt_eave_mA",
        "x": 7,
        "y": 6
      },
      {
        "part": "rd_skirt_eave_mB",
        "x": 8,
        "y": 6
      },
      {
        "part": "rd_skirt_eave_mA",
        "x": 9,
        "y": 6
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 8,
        "w": 7,
        "left": "ge_wall_plinth_l",
        "mids": [
          "ge_wall_plinth_m"
        ],
        "right": "ge_wall_plinth_r"
      },
      {
        "part": "c08_win_french_balcony_2w",
        "x": 1,
        "y": 8
      },
      {
        "part": "cavity_arch_2x2",
        "x": 3,
        "y": 8
      },
      {
        "part": "addon_lantern_lit",
        "x": 5,
        "y": 8
      },
      {
        "part": "c08_addon_topiary_urn_1x2",
        "x": 6,
        "y": 8
      },
      {
        "macro": "wall_span",
        "x": 7,
        "y": 7,
        "w": 4,
        "left": "ge_wall_plinth_m",
        "mids": [
          "ge_wall_plinth_m"
        ],
        "right": "ge_wall_plinth_r"
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 7,
        "y": 7
      },
      {
        "part": "sl_win_ashlar_lit_2w",
        "x": 8,
        "y": 7
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 7,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 8,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 9,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 10,
        "y": 9
      },
      {
        "part": "c08_addon_marble_balustrade_2x1",
        "x": 8,
        "y": 9
      }
    ],
    "doorEvents": [
      {
        "x": 3,
        "y": 8,
        "w": 2,
        "h": 2,
        "cavityPart": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  },
  {
    "id": "c42_classic_tiered_philosopher_tower",
    "name": "3단 계단 현자의 옛 관측각",
    "enName": "Classic Tiered Philosopher Tower",
    "description": "넓은 석조 기단에서 중간 서고, 최상단 성소까지 3단 계단식 평지붕이 지구라트처럼 솟아오르고 꼭대기 황금 혼천의가 빛나는 현자의 철학·천문 관측각.",
    "cat": "town",
    "interior": [
      "study",
      "library"
    ],
    "tags": [
      "평지붕",
      "단차",
      "flatroof",
      "flat-roof",
      "학술",
      "마법",
      "버들항",
      "파라펫",
      "stepped-roof",
      "scholar",
      "arcane",
      "현자의탑",
      "관측각",
      "3단평지붕",
      "지구라트",
      "철학관",
      "마법탑",
      "혼천의",
      "philosopher-tower",
      "ziggurat",
      "stepped-tower",
      "sage-sanctum",
      "orrery",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 10,
    "height": 11,
    "stamps": [
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 0,
        "y": 5
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 1,
        "y": 5
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 2,
        "y": 5
      },
      {
        "part": "c11_slab_stone_a",
        "x": 0,
        "y": 6
      },
      {
        "part": "c11_slab_stone_b",
        "x": 1,
        "y": 6
      },
      {
        "part": "c11_slab_stone_a",
        "x": 2,
        "y": 6
      },
      {
        "part": "c11_slab_stone_b",
        "x": 0,
        "y": 7
      },
      {
        "part": "c11_slab_stone_a",
        "x": 1,
        "y": 7
      },
      {
        "part": "c11_slab_stone_b",
        "x": 2,
        "y": 7
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 0,
        "y": 6
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 0,
        "y": 7
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 1,
        "y": 7
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 2,
        "y": 7
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 7,
        "y": 5
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 8,
        "y": 5
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 9,
        "y": 5
      },
      {
        "part": "c11_slab_stone_b",
        "x": 7,
        "y": 6
      },
      {
        "part": "c11_slab_stone_a",
        "x": 8,
        "y": 6
      },
      {
        "part": "c11_slab_stone_b",
        "x": 9,
        "y": 6
      },
      {
        "part": "c11_slab_stone_a",
        "x": 7,
        "y": 7
      },
      {
        "part": "c11_slab_stone_b",
        "x": 8,
        "y": 7
      },
      {
        "part": "c11_slab_stone_a",
        "x": 9,
        "y": 7
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 9,
        "y": 6
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 7,
        "y": 7
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 8,
        "y": 7
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 9,
        "y": 7
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 8,
        "w": 10,
        "left": "ge_wall_plinth_l",
        "mids": [
          "ge_wall_plinth_m"
        ],
        "right": "ge_wall_plinth_r"
      },
      {
        "part": "tw_win_arrow_slit_1w",
        "x": 0,
        "y": 8
      },
      {
        "part": "tw_win_arrow_slit_1w",
        "x": 9,
        "y": 8
      },
      {
        "part": "c12_ao_seam_left_1x3",
        "x": 1,
        "y": 7
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 8,
        "y": 6
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 8,
        "y": 8
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 2,
        "y": 4
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 4
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 4
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 4
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 6,
        "y": 4
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 7,
        "y": 4
      },
      {
        "part": "c11_slab_stone_b",
        "x": 2,
        "y": 5
      },
      {
        "part": "c11_slab_stone_a",
        "x": 3,
        "y": 5
      },
      {
        "part": "c11_slab_stone_b",
        "x": 4,
        "y": 5
      },
      {
        "part": "c11_slab_stone_a",
        "x": 5,
        "y": 5
      },
      {
        "part": "c11_slab_stone_b",
        "x": 6,
        "y": 5
      },
      {
        "part": "c11_slab_stone_a",
        "x": 7,
        "y": 5
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 2,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 5,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 6,
        "y": 5
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 7,
        "y": 5
      },
      {
        "macro": "wall_span",
        "x": 2,
        "y": 6,
        "w": 6,
        "left": "ge_wall_stone_l",
        "mids": [
          "ge_wall_stone_mA",
          "ge_wall_stone_mB"
        ],
        "right": "ge_wall_stone_r"
      },
      {
        "part": "rs_win_stained_lancet",
        "x": 3,
        "y": 6
      },
      {
        "part": "rs_win_stained_lancet",
        "x": 5,
        "y": 6
      },
      {
        "macro": "band_span",
        "x": 2,
        "y": 8,
        "w": 6,
        "left": "ge_band_stone_l",
        "mids": [
          "ge_band_stone_m"
        ],
        "right": "ge_band_stone_r"
      },
      {
        "macro": "wall_span",
        "x": 2,
        "y": 9,
        "w": 6,
        "left": "ge_wall_plinth_l",
        "mids": [
          "ge_wall_plinth_m"
        ],
        "right": "ge_wall_plinth_r"
      },
      {
        "part": "sl_win_balustrade_1w",
        "x": 2,
        "y": 9
      },
      {
        "part": "addon_lantern_lit",
        "x": 3,
        "y": 9
      },
      {
        "part": "cavity_arch_2x2",
        "x": 4,
        "y": 9
      },
      {
        "part": "c17_sign_owl_book_1x1",
        "x": 6,
        "y": 9
      },
      {
        "part": "sl_win_balustrade_1w",
        "x": 7,
        "y": 9
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 3,
        "y": 1
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 1
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 1
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 6,
        "y": 1
      },
      {
        "part": "c11_slab_stone_b",
        "x": 3,
        "y": 2
      },
      {
        "part": "c11_slab_stone_a",
        "x": 4,
        "y": 2
      },
      {
        "part": "c11_slab_stone_b",
        "x": 5,
        "y": 2
      },
      {
        "part": "c11_slab_stone_a",
        "x": 6,
        "y": 2
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 3,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 5,
        "y": 2
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 6,
        "y": 2
      },
      {
        "part": "c17_roof_orrery_globe_2x2",
        "x": 4,
        "y": 0
      },
      {
        "macro": "wall_span",
        "x": 3,
        "y": 3,
        "w": 4,
        "left": "ge_wall_stone_l",
        "mids": [
          "ge_wall_stone_mA"
        ],
        "right": "ge_wall_stone_r"
      },
      {
        "part": "c05_win_arcane_stained_2w",
        "x": 4,
        "y": 3
      },
      {
        "macro": "band_span",
        "x": 3,
        "y": 5,
        "w": 4,
        "left": "ge_band_stone_l",
        "mids": [
          "ge_band_stone_m"
        ],
        "right": "ge_band_stone_r"
      }
    ],
    "doorEvents": [
      {
        "x": 4,
        "y": 9,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  },
  {
    "id": "c42_classic_round_ruin_observatory",
    "name": "원통탑 덩굴 폐허 관측소",
    "enName": "Classic Round-Turret Ruin Observatory",
    "description": "양치식물과 이끼가 뒤덮인 천창 평지붕 연구동 폐허 뒤편으로, 한 칸 북쪽에 비켜 선 원형 석조 관측탑 유적이 담쟁이덩굴에 감싸인 채 솟아 있는 고대 관측소 유적.",
    "cat": "town",
    "interior": [
      "cellar",
      "study"
    ],
    "tags": [
      "버들항",
      "평지붕",
      "단차",
      "파라펫",
      "공간감",
      "beodeul",
      "flatroof",
      "flat-roof",
      "stepped-roof",
      "유적",
      "폐허",
      "관측소",
      "천문대유적",
      "덩굴폐허",
      "원형탑",
      "연구실",
      "observatory",
      "ruin",
      "overgrown",
      "ivy-ruin",
      "tower-ruin",
      "study",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 11,
    "height": 9,
    "stamps": [
      {
        "part": "sl_tower_open_battlement",
        "x": 7,
        "y": 0
      },
      {
        "part": "tc2_roof_fern_2w",
        "x": 8,
        "y": 0
      },
      {
        "part": "sl_wall_cylinder_lancet_4w",
        "x": 7,
        "y": 4
      },
      {
        "part": "sl_base_cylinder_4w",
        "x": 7,
        "y": 6
      },
      {
        "part": "mc_addon_ivy_wall_1x2",
        "x": 9,
        "y": 4
      },
      {
        "part": "tc2_vine_climb_2x2",
        "x": 8,
        "y": 6
      },
      {
        "part": "c10_addon_rubble_pile_2x1",
        "x": 8,
        "y": 8
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 0,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 1,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 2,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 3
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 6,
        "y": 3
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 7,
        "y": 3
      },
      {
        "part": "c22_slab_turf_green_a",
        "x": 0,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 1,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_a",
        "x": 2,
        "y": 4
      },
      {
        "part": "c22_slab_turf_green_a",
        "x": 3,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 4,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_a",
        "x": 5,
        "y": 4
      },
      {
        "part": "c22_slab_turf_green_a",
        "x": 6,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 7,
        "y": 4
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 0,
        "y": 5
      },
      {
        "part": "c22_slab_cracked_ruin_a",
        "x": 1,
        "y": 5
      },
      {
        "part": "c22_slab_turf_green_a",
        "x": 2,
        "y": 5
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 3,
        "y": 5
      },
      {
        "part": "c22_slab_cracked_ruin_a",
        "x": 4,
        "y": 5
      },
      {
        "part": "c22_slab_turf_green_a",
        "x": 5,
        "y": 5
      },
      {
        "part": "c22_slab_cracked_ruin_b",
        "x": 6,
        "y": 5
      },
      {
        "part": "c22_slab_cracked_ruin_a",
        "x": 7,
        "y": 5
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 0,
        "y": 4
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 7,
        "y": 4
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 0,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 1,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 2,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 5
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 5
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 7,
        "y": 5
      },
      {
        "part": "tc2_roof_fern_2w",
        "x": 1,
        "y": 4
      },
      {
        "part": "c11_roof_skylight_2x1",
        "x": 3,
        "y": 4
      },
      {
        "part": "c22_roof_parapet_gap_2x1",
        "x": 5,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 0,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 1,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 2,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 3,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 4,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 5,
        "y": 6
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 6,
        "y": 6
      },
      {
        "part": "c11_slate_eave_r",
        "x": 7,
        "y": 6
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 7,
        "w": 8,
        "left": "mc_wall_field1f_l",
        "mids": [
          "mc_wall_field1f_mA",
          "mc_wall_field1f_mB"
        ],
        "right": "ge_wall_plinth_r"
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 8,
        "y": 4
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 8,
        "y": 6
      },
      {
        "part": "tc2_vine_climb_1x2",
        "x": 0,
        "y": 7
      },
      {
        "part": "ruin_win_cracked_2w",
        "x": 1,
        "y": 7
      },
      {
        "part": "cavity_arch_2x2",
        "x": 3,
        "y": 7
      },
      {
        "part": "mc_addon_ivy_wall_1x2",
        "x": 5,
        "y": 7
      },
      {
        "part": "ruin_win_cracked_1w",
        "x": 6,
        "y": 7
      },
      {
        "part": "addon_lantern_off",
        "x": 7,
        "y": 7
      }
    ],
    "doorEvents": [
      {
        "x": 3,
        "y": 7,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_weathered_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  },
  {
    "id": "c42_classic_gable_canal_tollhouse",
    "name": "박공 운하 교각 통행세 징수소",
    "enName": "Classic Gable Canal Bridge Tollhouse",
    "description": "쌍둥이 석조 수문 아치 위로 신호기 마스트와 청석 평지붕 교량 회랑이 운하를 가로지르고, 우측 전방에 1칸 돌출된 청석 박공 감시탑과 저울 문장 현판이 통행세를 거두는 교각 징수소.",
    "cat": "harbour",
    "interior": [
      "waiting_room",
      "guard_room"
    ],
    "tags": [
      "버들항",
      "운하",
      "수변",
      "평지붕",
      "단차",
      "파라펫",
      "항구",
      "부두",
      "beodeul",
      "canal",
      "waterfront",
      "harbour",
      "flatroof",
      "flat-roof",
      "stepped-roof",
      "quayside",
      "통행세징수소",
      "교각",
      "운하교각",
      "수상검문소",
      "관문",
      "징수소",
      "아치교",
      "경비초소",
      "tollhouse",
      "canal-bridge",
      "bridge-house",
      "checkpoint",
      "toll-gate",
      "guardhouse",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 12,
    "height": 9,
    "stamps": [
      {
        "part": "bg_wall_slate1f_mA",
        "x": 8,
        "y": 5
      },
      {
        "part": "bg_wall_slate1f_mA",
        "x": 8,
        "y": 6
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 0,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 1,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 2,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 6,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 7,
        "y": 2
      },
      {
        "part": "c11_slab_slate_b",
        "x": 0,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 1,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 2,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 3,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 4,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 5,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 6,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 7,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 0,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 1,
        "y": 4
      },
      {
        "part": "c11_slab_slate_a",
        "x": 2,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 3,
        "y": 4
      },
      {
        "part": "c11_slab_slate_a",
        "x": 4,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 5,
        "y": 4
      },
      {
        "part": "c11_slab_slate_a",
        "x": 6,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 7,
        "y": 4
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 0,
        "y": 3
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 0,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 1,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 2,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 5,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 6,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 7,
        "y": 4
      },
      {
        "part": "c18_roof_signal_mast_2x2",
        "x": 2,
        "y": 1
      },
      {
        "part": "c11_roof_hatch_1x1",
        "x": 5,
        "y": 3
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 0,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 1,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 2,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 3,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 4,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 5,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 6,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 7,
        "y": 5
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 6,
        "w": 8,
        "left": "sl_wall_plinth_l",
        "mids": [
          "sl_wall_plinth_m"
        ],
        "right": "sl_wall_plinth_m"
      },
      {
        "part": "c23_canal_arch_plinth_2x2",
        "x": 1,
        "y": 6
      },
      {
        "part": "c23_canal_arch_plinth_2x2",
        "x": 4,
        "y": 6
      },
      {
        "part": "c23_quay_pier_wall_2x1",
        "x": 6,
        "y": 7
      },
      {
        "part": "tw_win_arrow_slit_1w",
        "x": 0,
        "y": 6
      },
      {
        "part": "addon_lantern_lit",
        "x": 3,
        "y": 6
      },
      {
        "part": "c23_addon_mooring_posts_2x1",
        "x": 6,
        "y": 8
      },
      {
        "part": "c12_ao_seam_left_1x3",
        "x": 7,
        "y": 3
      },
      {
        "part": "c12_ao_seam_left_1x3",
        "x": 7,
        "y": 5
      },
      {
        "part": "nr_gable_cap_slate_4w",
        "x": 8,
        "y": 0
      },
      {
        "part": "nr_gable_front_slate_4w",
        "x": 8,
        "y": 2
      },
      {
        "macro": "wall_span",
        "x": 8,
        "y": 5,
        "w": 4,
        "left": "sl_wall_ashlar_l",
        "mids": [
          "sl_wall_ashlar_mA",
          "sl_wall_ashlar_mB"
        ],
        "right": "sl_wall_ashlar_r"
      },
      {
        "part": "sl_win_lancet_pair_2w",
        "x": 9,
        "y": 5
      },
      {
        "macro": "wall_span",
        "x": 8,
        "y": 7,
        "w": 4,
        "left": "sl_wall_plinth_l",
        "mids": [
          "sl_wall_plinth_m"
        ],
        "right": "sl_wall_plinth_r"
      },
      {
        "part": "c23_sign_toll_scale_1x1",
        "x": 8,
        "y": 7
      },
      {
        "part": "cavity_arch_2x2",
        "x": 9,
        "y": 7
      },
      {
        "part": "c09_banner_shield_1x2",
        "x": 11,
        "y": 7
      }
    ],
    "doorEvents": [
      {
        "x": 9,
        "y": 7,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  },
  {
    "id": "c42_classic_stepped_twin_canal_houses",
    "name": "단차 쌍둥이 운하 협소 주택",
    "enName": "Classic Stepped Twin Canal Rowhouses",
    "description": "붉은 벽돌 평지붕과 화물 도르래·발코니를 갖춘 좌측 3층 주택과, 청석 평지붕·파란 덧창을 얹고 1칸 뒤로 단차지게 맞물린 우측 2층 회벽 주택이 나란히 두 현관을 여는 쌍둥이 운하 연립가.",
    "cat": "harbour",
    "interior": [
      "house",
      "living"
    ],
    "tags": [
      "버들항",
      "운하",
      "수변",
      "평지붕",
      "단차",
      "파라펫",
      "항구",
      "부두",
      "beodeul",
      "canal",
      "waterfront",
      "harbour",
      "flatroof",
      "flat-roof",
      "stepped-roof",
      "quayside",
      "쌍둥이주택",
      "연립주택",
      "운하연립",
      "협소주택",
      "로우하우스",
      "듀플렉스",
      "민가",
      "twin-rowhouses",
      "rowhouses",
      "duplex",
      "canal-homes",
      "townhouses",
      "house",
      "living",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 10,
    "height": 10,
    "stamps": [
      {
        "part": "bg_wall_slate1f_mA",
        "x": 4,
        "y": 5
      },
      {
        "part": "bg_wall_slate1f_mA",
        "x": 4,
        "y": 7
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 6,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 7,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 8,
        "y": 2
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 9,
        "y": 2
      },
      {
        "part": "c11_slab_slate_a",
        "x": 5,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 6,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 7,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 8,
        "y": 3
      },
      {
        "part": "c11_slab_slate_a",
        "x": 9,
        "y": 3
      },
      {
        "part": "c11_slab_slate_b",
        "x": 5,
        "y": 4
      },
      {
        "part": "c11_slab_slate_a",
        "x": 6,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 7,
        "y": 4
      },
      {
        "part": "c11_slab_slate_a",
        "x": 8,
        "y": 4
      },
      {
        "part": "c11_slab_slate_b",
        "x": 9,
        "y": 4
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 9,
        "y": 3
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 5,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 6,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 7,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 8,
        "y": 4
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 9,
        "y": 4
      },
      {
        "part": "c11_roof_skylight_2x1",
        "x": 6,
        "y": 3
      },
      {
        "part": "c11_roof_chimney_flat_1x2",
        "x": 8,
        "y": 1
      },
      {
        "macro": "wall_span",
        "x": 5,
        "y": 5,
        "w": 5,
        "left": "nr_wall_plank2f_party_r",
        "mids": [
          "ci_wall_plaster2f_mA",
          "ci_wall_plaster2f_mB"
        ],
        "right": "ci_wall_plaster2f_r"
      },
      {
        "part": "c18_win_blue_shutter_2w",
        "x": 6,
        "y": 5
      },
      {
        "part": "ci_win_green_1w",
        "x": 8,
        "y": 5
      },
      {
        "macro": "wall_span",
        "x": 5,
        "y": 7,
        "w": 5,
        "left": "nr_wall_stone1f_party_r",
        "mids": [
          "nr_wall_stone1f_mA",
          "nr_wall_stone1f_mB"
        ],
        "right": "nr_wall_stone1f_r"
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 5,
        "y": 5
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 5,
        "y": 7
      },
      {
        "part": "addon_lantern_lit",
        "x": 6,
        "y": 7
      },
      {
        "part": "cavity_single_1x2",
        "x": 7,
        "y": 7
      },
      {
        "part": "nr_win_narrow_shop_1w",
        "x": 8,
        "y": 7
      },
      {
        "part": "c01_addon_flowerbed_2x1",
        "x": 8,
        "y": 9
      },
      {
        "part": "rd_parapet_north_nw_1x1",
        "x": 0,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 1,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 2,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 0
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 4,
        "y": 0
      },
      {
        "part": "c23_slab_flemish_brick_b",
        "x": 0,
        "y": 1
      },
      {
        "part": "c23_slab_flemish_brick_a",
        "x": 1,
        "y": 1
      },
      {
        "part": "c23_slab_flemish_brick_b",
        "x": 2,
        "y": 1
      },
      {
        "part": "c23_slab_flemish_brick_a",
        "x": 3,
        "y": 1
      },
      {
        "part": "c23_slab_flemish_brick_b",
        "x": 4,
        "y": 1
      },
      {
        "part": "c23_slab_flemish_brick_a",
        "x": 0,
        "y": 2
      },
      {
        "part": "c23_slab_flemish_brick_b",
        "x": 1,
        "y": 2
      },
      {
        "part": "c23_slab_flemish_brick_a",
        "x": 2,
        "y": 2
      },
      {
        "part": "c23_slab_flemish_brick_b",
        "x": 3,
        "y": 2
      },
      {
        "part": "c23_slab_flemish_brick_a",
        "x": 4,
        "y": 2
      },
      {
        "part": "rd_parapet_west_1x1",
        "x": 0,
        "y": 1
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 4,
        "y": 1
      },
      {
        "part": "rd_parapet_south_sw_1x1",
        "x": 0,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 1,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 2,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 2
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 4,
        "y": 2
      },
      {
        "part": "c01_chimney_brick_cottage_1x2",
        "x": 0,
        "y": 0
      },
      {
        "part": "c23_roof_gondola_hoist_2x1",
        "x": 2,
        "y": 2
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 3,
        "w": 5,
        "left": "bg_wall_brick2f_l",
        "mids": [
          "bg_wall_brick2f_mA",
          "bg_wall_brick2f_mB"
        ],
        "right": "bg_wall_brick2f_r"
      },
      {
        "part": "bg_win_arch_lit_2w",
        "x": 1,
        "y": 3
      },
      {
        "part": "bg_win_merchant_1w",
        "x": 3,
        "y": 3
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 5,
        "w": 5,
        "left": "bg_wall_brick2f_l",
        "mids": [
          "bg_wall_brick2f_mA",
          "bg_wall_brick2f_mB"
        ],
        "right": "bg_wall_brick2f_r"
      },
      {
        "part": "c23_win_canal_balcony_2w",
        "x": 1,
        "y": 5
      },
      {
        "part": "bg_win_merchant_1w",
        "x": 3,
        "y": 5
      },
      {
        "macro": "band_span",
        "x": 0,
        "y": 7,
        "w": 5,
        "left": "bg_band_l",
        "mids": [
          "bg_band_m"
        ],
        "right": "bg_band_r"
      },
      {
        "macro": "wall_span",
        "x": 0,
        "y": 8,
        "w": 5,
        "left": "bg_wall_slate1f_l",
        "mids": [
          "bg_wall_slate1f_mA",
          "bg_wall_slate1f_mB"
        ],
        "right": "bg_wall_slate1f_r"
      },
      {
        "part": "addon_lantern_lit",
        "x": 0,
        "y": 8
      },
      {
        "part": "cavity_single_1x2",
        "x": 1,
        "y": 8
      },
      {
        "part": "c01_win_curtain_cottage_2w",
        "x": 2,
        "y": 8
      }
    ],
    "doorEvents": [
      {
        "x": 1,
        "y": 8,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip"
      },
      {
        "x": 7,
        "y": 7,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip"
      }
    ]
  },
  {
    "id": "c42_classic_roundkeep_royal_guard",
    "name": "원통망루 왕실 근위대 청사",
    "enName": "Classic Round-Keep Royal Guard Chancery",
    "description": "전방으로 1칸 돌출된 원통형 왕실 파수 망루와 2단 단차 석회암 병영·무기고 날개가 맞물리고, 금장 진홍 배너와 근위대 창검 거치대·화로가 도열한 왕실 근위대 청사.",
    "cat": "castle",
    "interior": [
      "barracks",
      "guard_room"
    ],
    "tags": [
      "버들항",
      "왕궁",
      "궁전",
      "황실",
      "왕실",
      "별궁",
      "귀족",
      "대리석",
      "평지붕",
      "단차",
      "beodeul",
      "palace",
      "royal",
      "imperial",
      "wing",
      "crown",
      "marble",
      "flatroof",
      "flat-roof",
      "stepped-roof",
      "근위대",
      "왕실근위대",
      "근위청",
      "수비대",
      "병영",
      "망루",
      "무기고",
      "royal-guard",
      "chancery",
      "barracks",
      "sentry-keep",
      "garrison",
      "armory",
      "클래식",
      "별관",
      "classic-variant"
    ],
    "width": 13,
    "height": 10,
    "stamps": [
      {
        "part": "bg_wall_slate1f_mA",
        "x": 8,
        "y": 3
      },
      {
        "part": "bg_wall_slate1f_mA",
        "x": 8,
        "y": 5
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 9,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 10,
        "y": 2
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 11,
        "y": 2
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 12,
        "y": 2
      },
      {
        "part": "c11_slab_stone_a",
        "x": 9,
        "y": 3
      },
      {
        "part": "c11_slab_stone_b",
        "x": 10,
        "y": 3
      },
      {
        "part": "c11_slab_stone_a",
        "x": 11,
        "y": 3
      },
      {
        "part": "c11_slab_stone_b",
        "x": 12,
        "y": 3
      },
      {
        "part": "c11_slab_stone_b",
        "x": 9,
        "y": 4
      },
      {
        "part": "c11_slab_stone_a",
        "x": 10,
        "y": 4
      },
      {
        "part": "c11_slab_stone_b",
        "x": 11,
        "y": 4
      },
      {
        "part": "c11_slab_stone_a",
        "x": 12,
        "y": 4
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 12,
        "y": 3
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 9,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 10,
        "y": 4
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 11,
        "y": 4
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 12,
        "y": 4
      },
      {
        "part": "c21_roof_watch_brazier_1x1",
        "x": 11,
        "y": 2
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 9,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 10,
        "y": 5
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 11,
        "y": 5
      },
      {
        "part": "c11_slate_eave_r",
        "x": 12,
        "y": 5
      },
      {
        "macro": "band_span",
        "x": 9,
        "y": 6,
        "w": 4,
        "left": "sl_band_cornice_m",
        "mids": [
          "sl_band_cornice_m"
        ],
        "right": "sl_band_cornice_r"
      },
      {
        "macro": "wall_span",
        "x": 9,
        "y": 7,
        "w": 4,
        "left": "sl_wall_plinth_m",
        "mids": [
          "sl_wall_plinth_m"
        ],
        "right": "sl_wall_plinth_r"
      },
      {
        "part": "c09_banner_shield_1x2",
        "x": 9,
        "y": 6
      },
      {
        "part": "sl_win_ashlar_lit_2w",
        "x": 10,
        "y": 7
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 3,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 4,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 5,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 6,
        "y": 0
      },
      {
        "part": "rd_parapet_north_m_1x1",
        "x": 7,
        "y": 0
      },
      {
        "part": "rd_parapet_north_ne_1x1",
        "x": 8,
        "y": 0
      },
      {
        "part": "c11_slab_slate_a",
        "x": 3,
        "y": 1
      },
      {
        "part": "c11_slab_slate_b",
        "x": 4,
        "y": 1
      },
      {
        "part": "c11_slab_slate_a",
        "x": 5,
        "y": 1
      },
      {
        "part": "c11_slab_slate_b",
        "x": 6,
        "y": 1
      },
      {
        "part": "c11_slab_slate_a",
        "x": 7,
        "y": 1
      },
      {
        "part": "c11_slab_slate_b",
        "x": 8,
        "y": 1
      },
      {
        "part": "c11_slab_slate_b",
        "x": 3,
        "y": 2
      },
      {
        "part": "c11_slab_slate_a",
        "x": 4,
        "y": 2
      },
      {
        "part": "c11_slab_slate_b",
        "x": 5,
        "y": 2
      },
      {
        "part": "c11_slab_slate_a",
        "x": 6,
        "y": 2
      },
      {
        "part": "c11_slab_slate_b",
        "x": 7,
        "y": 2
      },
      {
        "part": "c11_slab_slate_a",
        "x": 8,
        "y": 2
      },
      {
        "part": "rd_parapet_east_1x1",
        "x": 8,
        "y": 1
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 3,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 4,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 5,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 6,
        "y": 2
      },
      {
        "part": "rd_parapet_south_m_1x1",
        "x": 7,
        "y": 2
      },
      {
        "part": "rd_parapet_south_se_1x1",
        "x": 8,
        "y": 2
      },
      {
        "part": "c21_roof_flagpole_1x2",
        "x": 5,
        "y": 0
      },
      {
        "part": "c11_roof_skylight_2x1",
        "x": 6,
        "y": 1
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 3,
        "y": 3
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 4,
        "y": 3
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 5,
        "y": 3
      },
      {
        "part": "c11_slate_eave_mB",
        "x": 6,
        "y": 3
      },
      {
        "part": "c11_slate_eave_mA",
        "x": 7,
        "y": 3
      },
      {
        "part": "c11_slate_eave_r",
        "x": 8,
        "y": 3
      },
      {
        "macro": "wall_span",
        "x": 3,
        "y": 4,
        "w": 6,
        "left": "sl_wall_ashlar_mA",
        "mids": [
          "sl_wall_ashlar_mB",
          "sl_wall_ashlar_mA"
        ],
        "right": "sl_wall_ashlar_r"
      },
      {
        "part": "c33_banner_velvet_gold_1x2",
        "x": 4,
        "y": 4
      },
      {
        "part": "tg_win_guard_lancet_2x2",
        "x": 5,
        "y": 4
      },
      {
        "part": "c33_banner_velvet_gold_1x2",
        "x": 7,
        "y": 4
      },
      {
        "macro": "band_span",
        "x": 3,
        "y": 6,
        "w": 6,
        "left": "sl_band_cornice_m",
        "mids": [
          "sl_band_cornice_m"
        ],
        "right": "sl_band_cornice_r"
      },
      {
        "part": "c33_crest_crown_2x1",
        "x": 6,
        "y": 6
      },
      {
        "macro": "wall_span",
        "x": 3,
        "y": 7,
        "w": 6,
        "left": "sl_wall_plinth_m",
        "mids": [
          "sl_wall_plinth_m"
        ],
        "right": "sl_wall_plinth_r"
      },
      {
        "part": "c09_sign_guard_crest_1x1",
        "x": 4,
        "y": 7
      },
      {
        "part": "addon_lantern_lit",
        "x": 5,
        "y": 7
      },
      {
        "part": "cavity_arch_2x2",
        "x": 6,
        "y": 7
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 9,
        "y": 5
      },
      {
        "part": "rd_ao_seam_right_1x2",
        "x": 9,
        "y": 7
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 4,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 5,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 6,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 7,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 8,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 9,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 10,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mA",
        "x": 11,
        "y": 9
      },
      {
        "part": "tc2_courtyard_floor_mB",
        "x": 12,
        "y": 9
      },
      {
        "part": "c09_addon_brazier_2x1",
        "x": 4,
        "y": 9
      },
      {
        "part": "c33_addon_griffin_statue_1x2",
        "x": 8,
        "y": 8
      },
      {
        "part": "c09_addon_weapon_rack_2x1",
        "x": 10,
        "y": 9
      },
      {
        "part": "ao_seam_right_1x6",
        "x": 3,
        "y": 2
      },
      {
        "part": "ao_seam_right_1x6",
        "x": 3,
        "y": 3
      },
      {
        "part": "sl_tower_base_cylinder_slit_4x3",
        "x": 0,
        "y": 7
      },
      {
        "part": "sl_wall_cylinder_shutter_4w",
        "x": 0,
        "y": 5
      },
      {
        "part": "sl_wall_cylinder_lancet_4w",
        "x": 0,
        "y": 3
      },
      {
        "part": "sl_tower_open_battlement",
        "x": 0,
        "y": 0
      }
    ],
    "doorEvents": [
      {
        "x": 6,
        "y": 7,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip"
      }
    ]
  }
]""")


def main() -> None:
    lib = UnifiedPartLibrary()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        BUILDINGS,
        lib,
        featured_gif_index=0,
    )
    print(
        f"[{PACK_SLUG}] OK: types={pack_doc['typesCount']}, "
        f"unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )


if __name__ == "__main__":
    main()
