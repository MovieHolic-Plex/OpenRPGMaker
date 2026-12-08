"""Pack B — 12 Fence, Barricade & Wall 4-Way 16-Mask Autotiles (`object-gen-v2 terrain`).

Stores the 12 upper-layer transparent-background (`alpha 0|255`) 4-way (`N=1, E=2, S=4, W=8`,
`m_00..m_15`) fences, military barricades, walls, hedges, and barriers crafted via
`object-gen-v2` Carbon 4 Medium (`scripts/content/terrain-packs/ogv2_pack_b_b{1,2}.py`)
locked to `fable-city.json` (`pv=0, av=0, #000000=0px`).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import MASKS_16, TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_B_ROOT = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_b_fences"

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



def write_fence_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Copy the canonical Carbon 4 Medium 16-mask fence tiles into `out_root/<slug>/`."""
    slug = spec["slug"]
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    src_dir = CANONICAL_PACK_B_ROOT / slug
    for m in MASKS_16:
        fname = f"m_{m:02d}.png"
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(
                f"Missing canonical Carbon Medium Pack B tile {src}. "
                "Re-run scripts/content/terrain-packs/ogv2_pack_b_b{1,2}.py to regenerate."
            )
        dst = rdir / fname
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    return rdir


PACK_B_FENCES = TerrainPackDef(
    pack_id="pack-b-fences",
    title="Pack B — 12 Fence, Barricade & Wall 4-Way 16-Mask Autotiles",
    kind="fence",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_b_fences",
    specs=lambda: FENCE_PACK_SPECS,
    builder=write_fence_autotile_folder,
)
