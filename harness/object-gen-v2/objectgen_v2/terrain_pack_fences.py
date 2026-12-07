"""Pack B — 12 Fence, Barricade & Wall 4-Way 16-Mask Autotiles (`object-gen-v2 terrain`).

Generates 12 upper-layer transparent-background (`alpha 0|255`) 4-way (`N=1, E=2, S=4, W=8`,
`m_00..m_15`) fences, military barricades, walls, hedges, and barriers locked to `fable-city.json`
(`pv=0, av=0, #000000=0px`), with crisp 3/4 thickness and material-tinted outlines.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import (
    MASKS_16,
    T,
    TerrainPackDef,
    fill_px,
    h2,
    rc,
    set_px,
)

FENCE_PACK_SPECS: list[dict[str, Any]] = [
    {
        "slug": "chainlink",
        "id": "mc-at-fence-chainlink",
        "groupId": "mc:at-fence-chainlink",
        "name": "체인링크 철조망 펜스 (4방 오토타일)",
        "en": "Chainlink Wire Fence",
        "tags": ["modern-city", "fence", "철조망", "체인링크", "펜스", "울타리", "chainlink", "wire-fence"],
        "keywords": ["철조망", "체인링크", "철망", "chainlink", "wire-fence", "security-fence"],
    },
    {
        "slug": "sandbag-barricade",
        "id": "mc-at-fence-sandbag",
        "groupId": "mc:at-fence-sandbag",
        "name": "군용 모래주머니·바리케이드 (4방 오토타일)",
        "en": "Military Sandbag Barricade",
        "tags": ["modern-city", "fence", "바리케이드", "모래주머니", "봉쇄선", "좀비", "아포칼립스", "sandbag", "barricade"],
        "keywords": ["바리케이드", "모래주머니", "봉쇄선", "검문소", "sandbag", "barricade", "checkpoint"],
    },
    {
        "slug": "jersey-barrier",
        "id": "mc-at-fence-jersey",
        "groupId": "mc:at-fence-jersey",
        "name": "콘크리트 도로 방호벽 (4방 오토타일)",
        "en": "Concrete Jersey Barrier",
        "tags": ["modern-city", "fence", "방호벽", "공사장", "도로차단", "콘크리트벽", "jersey", "barrier"],
        "keywords": ["방호벽", "콘크리트방호벽", "도로차단벽", "공사장벽", "jersey-barrier", "roadblock"],
    },
    {
        "slug": "iron-park-fence",
        "id": "mc-at-fence-iron",
        "groupId": "mc:at-fence-iron",
        "name": "공원 철제 펜스 (4방 오토타일)",
        "en": "Wrought-Iron Park Fence",
        "tags": ["modern-city", "fence", "철제펜스", "공원울타리", "난간", "iron-fence", "park-fence"],
        "keywords": ["철제펜스", "철제울타리", "공원펜스", "iron-fence", "wrought-iron"],
    },
    {
        "slug": "brick-wall",
        "id": "mc-at-fence-brick",
        "groupId": "mc:at-fence-brick",
        "name": "붉은 벽돌 담장 (4방 오토타일)",
        "en": "Red Brick Courtyard Wall",
        "tags": ["modern-city", "fence", "wall", "벽돌담", "담장", "주택담", "brick-wall"],
        "keywords": ["벽돌담", "벽돌담장", "담장", "brick-wall", "courtyard-wall"],
    },
    {
        "slug": "hanok-wall",
        "id": "mc-at-fence-hanok",
        "groupId": "mc:at-fence-hanok",
        "name": "한옥·기와 돌담 (4방 오토타일)",
        "en": "Korean Hanok Tiled Stone Wall",
        "tags": ["modern-city", "fence", "wall", "한옥담", "돌담", "기와담", "조선", "hanok-wall", "stone-wall"],
        "keywords": ["한옥담", "기와담", "돌담", "궁궐담", "hanok-wall", "joseon-wall"],
    },
    {
        "slug": "castle-wall",
        "id": "mc-at-fence-castle",
        "groupId": "mc:at-fence-castle",
        "name": "중세 석조 성벽 (4방 오토타일)",
        "en": "Medieval Stone Castle Wall",
        "tags": ["modern-city", "fence", "wall", "성벽", "중세", "석벽", "castle-wall", "fortress"],
        "keywords": ["성벽", "중세성벽", "석조성벽", "성곽", "castle-wall", "battlement"],
    },
    {
        "slug": "wood-ranch",
        "id": "mc-at-fence-wood",
        "groupId": "mc:at-fence-wood",
        "name": "목재 농장 울타리 (4방 오토타일)",
        "en": "Wooden Ranch Rail Fence",
        "tags": ["modern-city", "fence", "목재울타리", "나무울타리", "농장울타리", "wood-fence", "ranch"],
        "keywords": ["나무울타리", "목재울타리", "농장울타리", "목책", "wood-fence", "ranch-fence"],
    },
    {
        "slug": "hedge-row",
        "id": "mc-at-fence-hedge",
        "groupId": "mc:at-fence-hedge",
        "name": "생울타리·정원 관목 (4방 오토타일)",
        "en": "Trimmed Garden Hedge Row",
        "tags": ["modern-city", "fence", "생울타리", "관목", "정원울타리", "덤불", "hedge", "shrub"],
        "keywords": ["생울타리", "정원관목", "나무울타리", "관목줄", "hedge", "bush-fence"],
    },
    {
        "slug": "bamboo-fence",
        "id": "mc-at-fence-bamboo",
        "groupId": "mc:at-fence-bamboo",
        "name": "대나무 울타리 (4방 오토타일)",
        "en": "East Asian Bamboo Fence",
        "tags": ["modern-city", "fence", "대나무울타리", "죽책", "동양", "무림", "bamboo-fence"],
        "keywords": ["대나무울타리", "대나무담", "죽책", "bamboo-fence", "oriental-fence"],
    },
    {
        "slug": "cyber-laser",
        "id": "mc-at-fence-cyber",
        "groupId": "mc:at-fence-cyber",
        "name": "SF·사이버 에너지 방벽 (4방 오토타일)",
        "en": "Sci-Fi Energy Laser Barrier",
        "tags": ["modern-city", "fence", "사이버", "레이저방벽", "에너지벽", "SF", "laser", "energy-barrier"],
        "keywords": ["레이저방벽", "에너지방벽", "사이버방벽", "SF울타리", "laser-fence", "energy-barrier"],
    },
    {
        "slug": "guardrail",
        "id": "mc-at-fence-guardrail",
        "groupId": "mc:at-fence-guardrail",
        "name": "도로·다리 안전 가드레일 (4방 오토타일)",
        "en": "Steel Highway Guardrail",
        "tags": ["modern-city", "fence", "가드레일", "안전난간", "도로난간", "guardrail", "railing"],
        "keywords": ["가드레일", "안전난간", "도로난간", "방호난간", "guardrail", "highway-rail"],
    },
]


def _draw_fence_tile(slug: str, mask: int) -> np.ndarray:
    """Draw a single transparent 16x16 3/4 fence/wall tile for 4-bit mask (N=1, E=2, S=4, W=8)."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    if slug == "chainlink":
        post_d, post_m, post_h = rc("steel", 1), rc("steel", 3), rc("steel", 5)
        wire_m, wire_h = rc("steel", 2), rc("steel", 4)
        # Horizontal mesh bands (E/W)
        x0 = 0 if w else 6
        x1 = 16 if e else 10
        if w or e:
            fill_px(arr, x0, 3, x1, 4, post_h)
            fill_px(arr, x0, 4, x1, 5, post_m)
            fill_px(arr, x0, 12, x1, 13, post_m)
            for y in range(5, 12):
                for x in range(x0, x1):
                    if (x + y) % 3 == 0:
                        set_px(arr, x, y, wire_h)
                    elif (x - y) % 3 == 0:
                        set_px(arr, x, y, wire_m)
        # Vertical posts / N-S connectors
        y0 = 0 if n else 3
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 6, y0, 10, y1, wire_m)
            fill_px(arr, 7, y0, 9, y1, post_m)
            for y in range(y0, y1, 2):
                set_px(arr, 7, y, post_h)
        # Central post
        fill_px(arr, 6, 2, 10, 14, post_d)
        fill_px(arr, 7, 2, 9, 13, post_m)
        set_px(arr, 7, 2, post_h)
        set_px(arr, 8, 2, post_h)
        return arr

    if slug == "sandbag-barricade":
        bag_d, bag_m, bag_h, bag_o = rc("earth", 1), rc("earth", 2), rc("straw", 3), rc("soil", 1)
        wire = rc("steel", 4)
        x0 = 0 if w else 3
        x1 = 16 if e else 13
        y0 = 0 if n else 4
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 4, y0, 12, y1, bag_o)
            fill_px(arr, 5, y0, 11, y1, bag_m)
            for by in range(y0, y1, 4):
                fill_px(arr, 5, by, 11, min(y1, by + 1), bag_d)
                fill_px(arr, 6, min(y1 - 1, by + 1), 10, min(y1, by + 2), bag_h)
        if w or e or not (n or s):
            # Stacked 2-row sandbag wall in front
            fill_px(arr, x0, 5, x1, 14, bag_o)
            fill_px(arr, x0, 6, x1, 13, bag_d)
            for bx in range(x0, x1, 5):
                fill_px(arr, bx, 6, min(x1, bx + 4), 9, bag_m)
                fill_px(arr, bx + 1, 6, min(x1, bx + 3), 7, bag_h)
                fill_px(arr, bx + 1, 10, min(x1, bx + 5), 13, bag_m)
                fill_px(arr, bx + 2, 10, min(x1, bx + 4), 11, bag_h)
            if not n:
                # Subtle barbed wire coil glints on top when not joined north
                for x in range(x0 + 1, x1 - 1, 3):
                    set_px(arr, x, 4, wire)
                    set_px(arr, x + 1, 5, rc("steel", 2))
            if s:
                fill_px(arr, 5, 12, 11, 16, bag_m)
                fill_px(arr, 6, 13, 10, 14, bag_h)
        return arr

    if slug == "jersey-barrier":
        c_o, c_d, c_m, c_h = rc("stone", 1), rc("concrete", 2), rc("concrete", 3), rc("concrete", 5)
        yel = rc("yellow", 3)
        x0 = 0 if w else 3
        x1 = 16 if e else 13
        y0 = 0 if n else 4
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 5, y0, 11, y1, c_o)
            fill_px(arr, 6, y0, 10, y1, c_m)
            fill_px(arr, 6, y0, 8, y1, c_h)
        if w or e or not (n or s):
            fill_px(arr, x0, 4, x1, 14, c_o)
            fill_px(arr, x0, 5, x1, 7, c_h)
            fill_px(arr, x0, 7, x1, 10, c_m)
            fill_px(arr, x0, 10, x1, 13, c_d)
            # Muted hazard stripe band
            for x in range(x0 + 1, x1 - 1):
                if (x // 2) % 2 == 0:
                    set_px(arr, x, 8, yel)
            if s:
                fill_px(arr, 6, 12, 10, 16, c_m)
                fill_px(arr, 6, 12, 8, 16, c_h)
        return arr

    if slug == "iron-park-fence":
        ir_d, ir_m, ir_h = rc("kuro", 1), rc("tarmac", 2), rc("steel", 4)
        x0 = 0 if w else 6
        x1 = 16 if e else 10
        y0 = 0 if n else 3
        y1 = 16 if s else 14
        if w or e:
            fill_px(arr, x0, 5, x1, 6, ir_h)
            fill_px(arr, x0, 6, x1, 7, ir_d)
            fill_px(arr, x0, 12, x1, 13, ir_m)
            for x in range(x0, x1, 3):
                fill_px(arr, x, 4, x + 1, 14, ir_d)
                set_px(arr, x, 3, ir_h)
        if n or s:
            fill_px(arr, 7, y0, 9, y1, ir_d)
            fill_px(arr, 7, y0, 8, y1, ir_m)
        fill_px(arr, 6, 3, 10, 14, ir_d)
        fill_px(arr, 7, 3, 9, 13, ir_m)
        set_px(arr, 7, 2, ir_h)
        set_px(arr, 8, 2, ir_h)
        return arr

    if slug == "brick-wall":
        br_o, br_d, br_m, br_h, cap_h, cap_m = rc("soil", 1), rc("aka", 2), rc("aka", 3), rc("aka", 4), rc("concrete", 4), rc("concrete", 3)
        x0 = 0 if w else 3
        x1 = 16 if e else 13
        y0 = 0 if n else 3
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 4, y0, 12, y1, br_o)
            fill_px(arr, 5, y0, 11, y1, cap_m)
            fill_px(arr, 5, y0, 9, y1, cap_h)
        if w or e or not (n or s):
            fill_px(arr, x0, 3, x1, 14, br_o)
            fill_px(arr, x0, 4, x1, 6, cap_h)
            fill_px(arr, x0, 6, x1, 7, cap_m)
            for y in range(7, 13):
                off = 3 if ((y - 7) // 2) % 2 else 0
                for x in range(x0, x1):
                    if (y - 7) % 2 == 0 and (x + off) % 4 == 0:
                        set_px(arr, x, y, br_d)
                    else:
                        set_px(arr, x, y, br_h if (y - 7) % 2 == 0 else br_m)
            if n:
                fill_px(arr, 5, 0, 11, 5, cap_m)
                fill_px(arr, 5, 0, 9, 5, cap_h)
            if s:
                fill_px(arr, 5, 11, 11, 16, cap_m)
                fill_px(arr, 5, 11, 9, 16, cap_h)
        return arr

    if slug == "hanok-wall":
        roof_d, roof_m, roof_h = rc("kuro", 1), rc("tarmac", 2), rc("steel", 3)
        st_d, st_m, st_h = rc("stone", 2), rc("stone", 3), rc("concrete", 4)
        x0 = 0 if w else 2
        x1 = 16 if e else 14
        y0 = 0 if n else 2
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 4, y0, 12, y1, roof_d)
            fill_px(arr, 5, y0, 11, y1, roof_m)
            for y in range(y0, y1, 3):
                fill_px(arr, 5, y, 11, y + 1, roof_h)
        if w or e or not (n or s):
            # Giwa tiled roof coping + light plaster/stone base
            fill_px(arr, x0, 2, x1, 14, roof_d)
            fill_px(arr, x0, 3, x1, 7, roof_m)
            for x in range(x0, x1, 3):
                fill_px(arr, x, 3, x + 1, 7, roof_h)
            fill_px(arr, x0, 7, x1, 10, st_h)
            fill_px(arr, x0, 10, x1, 13, st_m)
            for x in range(x0, x1, 4):
                fill_px(arr, x, 10, x + 1, 13, st_d)
            if n:
                fill_px(arr, 5, 0, 11, 5, roof_m)
                for y in range(0, 5, 3):
                    fill_px(arr, 5, y, 11, y + 1, roof_h)
            if s:
                fill_px(arr, 5, 11, 11, 16, roof_m)
                fill_px(arr, 5, 13, 11, 14, roof_h)
        return arr

    if slug == "castle-wall":
        st_o, st_d, st_m, st_h = rc("stone", 1), rc("flagstone", 2), rc("stone", 3), rc("concrete", 4)
        x0 = 0 if w else 2
        x1 = 16 if e else 14
        y0 = 0 if n else 2
        y1 = 16 if s else 14
        if n or s:
            fill_px(arr, 4, y0, 12, y1, st_o)
            fill_px(arr, 5, y0, 11, y1, st_m)
            fill_px(arr, 5, y0, 8, y1, st_h)
        if w or e or not (n or s):
            fill_px(arr, x0, 3, x1, 14, st_o)
            if not n:
                for x in range(x0, x1, 4):
                    fill_px(arr, x, 2, min(x1, x + 2), 4, st_h)
            fill_px(arr, x0, 4, x1, 7, st_h)
            fill_px(arr, x0, 7, x1, 13, st_m)
            for y in (7, 10):
                fill_px(arr, x0, y, x1, y + 1, st_d)
            for x in range(x0, x1, 5):
                fill_px(arr, x, 7, x + 1, 10, st_d)
                fill_px(arr, (x + 2) % T, 10, min(x1, (x + 2) % T + 1), 13, st_d)
            if s:
                fill_px(arr, 5, 11, 11, 16, st_m)
                fill_px(arr, 5, 11, 8, 16, st_h)
        return arr

    if slug == "wood-ranch":
        wd_o, wd_d, wd_m, wd_h = rc("wood", 2), rc("wood", 3), rc("cedar", 3), rc("earth", 4)
        x0 = 0 if w else 5
        x1 = 16 if e else 11
        y0 = 0 if n else 4
        y1 = 16 if s else 14
        if w or e:
            fill_px(arr, x0, 5, x1, 8, wd_o)
            fill_px(arr, x0, 6, x1, 7, wd_h)
            fill_px(arr, x0, 10, x1, 13, wd_o)
            fill_px(arr, x0, 11, x1, 12, wd_m)
        if n or s:
            fill_px(arr, 6, y0, 10, y1, wd_o)
            fill_px(arr, 7, y0, 9, y1, wd_m)
        fill_px(arr, 6, 3, 10, 14, wd_o)
        fill_px(arr, 7, 4, 9, 13, wd_m)
        set_px(arr, 7, 4, wd_h)
        set_px(arr, 8, 4, wd_h)
        return arr

    if slug == "hedge-row":
        f_o, f_d, f_m, f_h = rc("foliage", 1), rc("foliage", 2), rc("lawn", 2), rc("lawn", 4)
        x0 = 0 if w else 3
        x1 = 16 if e else 13
        y0 = 0 if n else 3
        y1 = 16 if s else 14
        if w or e or not (n or s):
            fill_px(arr, x0, 3, x1, 14, f_o)
            fill_px(arr, x0, 4, x1, 12, f_d)
            for y in range(4, 12):
                for x in range(x0, x1):
                    hv = h2(x, y, 53)
                    if y < 8 and hv > 95:
                        set_px(arr, x, y, f_h if hv > 195 else f_m)
                    elif hv > 140:
                        set_px(arr, x, y, f_m)
        if n or s:
            fill_px(arr, 4, y0, 12, y1, f_o)
            fill_px(arr, 5, y0, 11, y1, f_m)
            for y in range(y0, y1):
                for x in range(5, 11):
                    if h2(x, y, 71) > 175:
                        set_px(arr, x, y, f_h)
        return arr

    if slug == "bamboo-fence":
        bm_o, bm_d, bm_m, bm_h, tie = rc("moss", 1), rc("moss", 2), rc("moss", 3), rc("straw", 3), rc("wood", 2)
        x0 = 0 if w else 3
        x1 = 16 if e else 13
        y0 = 0 if n else 3
        y1 = 16 if s else 14
        if w or e or not (n or s):
            for x in range(x0, x1):
                col = bm_o if x % 3 == 0 else (bm_h if x % 3 == 1 else bm_m)
                fill_px(arr, x, 3, x + 1, 14, col)
            fill_px(arr, x0, 6, x1, 7, tie)
            fill_px(arr, x0, 11, x1, 12, tie)
        if n or s:
            fill_px(arr, 5, y0, 11, y1, bm_o)
            fill_px(arr, 6, y0, 10, y1, bm_m)
            fill_px(arr, 7, y0, 9, y1, bm_h)
            for y in range(y0, y1, 5):
                fill_px(arr, 5, y, 11, y + 1, tie)
        return arr

    if slug == "cyber-laser":
        mt_o, mt_m, mt_h = rc("kuro", 1), rc("steel", 2), rc("steel", 4)
        beam_d, beam_h = rc("teal", 2), rc("teal", 4)
        x0 = 0 if w else 6
        x1 = 16 if e else 10
        y0 = 0 if n else 4
        y1 = 16 if s else 14
        if w or e:
            fill_px(arr, x0, 6, x1, 7, beam_d)
            fill_px(arr, x0, 7, x1, 8, beam_h)
            fill_px(arr, x0, 10, x1, 11, beam_d)
        if n or s:
            fill_px(arr, 7, y0, 9, y1, beam_d)
            fill_px(arr, 7, y0, 8, y1, beam_h)
        fill_px(arr, 6, 4, 10, 14, mt_o)
        fill_px(arr, 7, 5, 9, 13, mt_m)
        set_px(arr, 7, 5, mt_h)
        set_px(arr, 8, 7, beam_h)
        return arr

    # guardrail: Steel corrugated highway rail
    st_o, st_d, st_m, st_h = rc("tarmac", 1), rc("steel", 3), rc("concrete", 4), rc("coolwhite", 4)
    x0 = 0 if w else 5
    x1 = 16 if e else 11
    y0 = 0 if n else 5
    y1 = 16 if s else 14
    if w or e:
        fill_px(arr, x0, 6, x1, 11, st_o)
        fill_px(arr, x0, 7, x1, 8, st_h)
        fill_px(arr, x0, 8, x1, 9, st_m)
        fill_px(arr, x0, 9, x1, 10, st_d)
    if n or s:
        fill_px(arr, 6, y0, 10, y1, st_o)
        fill_px(arr, 7, y0, 9, y1, st_m)
    fill_px(arr, 6, 6, 10, 14, st_o)
    fill_px(arr, 7, 7, 9, 13, st_d)
    set_px(arr, 7, 7, st_h)
    return arr


def write_fence_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    for m in MASKS_16:
        arr = _draw_fence_tile(spec["slug"], m)
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:02d}.png")
    return rdir


PACK_B_FENCES = TerrainPackDef(
    pack_id="pack-b-fences",
    title="Pack B — 12 Fence, Barricade & Wall 4-Way 16-Mask Autotiles",
    kind="fence",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_b_fences",
    specs=lambda: FENCE_PACK_SPECS,
    builder=write_fence_autotile_folder,
)
