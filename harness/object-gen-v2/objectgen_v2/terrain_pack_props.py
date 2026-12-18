"""Pack F — 40 Multi-Tile 3/4 Condition Streetscape Prop Kits (`object-gen-v2` Carbon Medium).

All 40 multi-tile props across 5 themes (`apocalypse`, `badlands`, `snow`, `wet-neon`, `medieval`)
are authored by 1-Pass `gemini-4-carbon` (`thought_level: medium`) parallel batches in:
  `scripts/content/terrain-packs/ogv2_pack_f_b1.py` .. `ogv2_pack_f_b8.py`

Canonical PNGs live at `tiledata/modern-city/global2000/terrain_packs/pack_f_props/<slug>/<slug>.png`
and are strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`), with 20–63 colors per
sprite, 3/4 top+front projection, and grounded opaque cast shadows.
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_F_ROOT = REPO_ROOT / "tiledata/modern-city/global2000/terrain_packs/pack_f_props"

PROP_PACK_SPECS: list[dict[str, Any]] = [
    # ── Apocalypse / Zombieland (12) ──
    {"slug": "wreck-sedan-ew", "w": 4, "h": 2, "theme": "apocalypse", "ko": "불탄 폐차 세단 (가로 4×2)", "en": "Burned Wrecked Sedan (EW)", "solidRows": 2, "tags": ["apocalypse", "zombieland", "폐차", "차량잔해", "wreck"]},
    {"slug": "wreck-sedan-ns", "w": 2, "h": 3, "theme": "apocalypse", "ko": "방치된 폐차 세단 (세로 2×3)", "en": "Abandoned Wrecked Sedan (NS)", "solidRows": 2, "tags": ["apocalypse", "zombieland", "폐차", "차량잔해", "wreck"]},
    {"slug": "sandbag-checkpoint", "w": 3, "h": 2, "theme": "apocalypse", "ko": "군용 모래주머니 검문소 (3×2)", "en": "Military Sandbag Checkpoint", "solidRows": 1, "tags": ["apocalypse", "zombieland", "검문소", "바리케이드", "checkpoint"]},
    {"slug": "quarantine-tent", "w": 3, "h": 3, "theme": "apocalypse", "ko": "격리·구호 야전 텐트 (3×3)", "en": "Quarantine Relief Tent", "solidRows": 2, "tags": ["apocalypse", "zombieland", "격리텐트", "구호소", "tent"]},
    {"slug": "burn-barrel", "w": 1, "h": 2, "theme": "apocalypse", "ko": "타오르는 드럼통 화로 (1×2)", "en": "Burning Oil Drum Barrel", "solidRows": 1, "tags": ["apocalypse", "zombieland", "드럼통", "화로", "burn-barrel"]},
    {"slug": "rubble-pile-sm", "w": 2, "h": 1, "theme": "apocalypse", "ko": "무너진 콘크리트 잔해 소형 (2×1)", "en": "Small Concrete Rubble Pile", "solidRows": 1, "tags": ["apocalypse", "zombieland", "잔해", "폐허", "rubble"]},
    {"slug": "rubble-pile-lg", "w": 2, "h": 2, "theme": "apocalypse", "ko": "붕괴된 벽돌·콘크리트 더미 (2×2)", "en": "Large Collapsed Rubble Mound", "solidRows": 1, "tags": ["apocalypse", "zombieland", "잔해", "폐허", "rubble"]},
    {"slug": "toppled-barrier", "w": 2, "h": 1, "theme": "apocalypse", "ko": "쓰러진 콘크리트 방호벽 (2×1)", "en": "Toppled Jersey Roadblock", "solidRows": 1, "tags": ["apocalypse", "zombieland", "방호벽", "바리케이드", "barrier"]},
    {"slug": "biohazard-sign", "w": 1, "h": 2, "theme": "apocalypse", "ko": "감염 통제 경고 표지판 (1×2)", "en": "Quarantine Biohazard Sign", "solidRows": 1, "tags": ["apocalypse", "zombieland", "경고판", "감염표지", "biohazard"]},
    {"slug": "supply-crates", "w": 2, "h": 2, "theme": "apocalypse", "ko": "군용 보급 상자 더미 (2×2)", "en": "Military Supply Crates", "solidRows": 1, "tags": ["apocalypse", "zombieland", "보급상자", "군용상자", "crates"]},
    {"slug": "bent-streetlamp", "w": 1, "h": 3, "theme": "apocalypse", "ko": "휘어진 파손 가로등 (1×3)", "en": "Bent Broken Streetlamp", "solidRows": 1, "tags": ["apocalypse", "zombieland", "파손가로등", "가로등", "streetlamp"]},
    {"slug": "rebar-debris", "w": 2, "h": 1, "theme": "apocalypse", "ko": "휘어진 철근·아스팔트 파편 (2×1)", "en": "Twisted Rebar & Asphalt Debris", "solidRows": 1, "tags": ["apocalypse", "zombieland", "철근", "파편", "debris"]},

    # ── Badlands (8) ──
    {"slug": "rusted-container", "w": 4, "h": 2, "theme": "badlands", "ko": "녹슨 화물 컨테이너 (4×2)", "en": "Rusted Shipping Container", "solidRows": 2, "tags": ["badlands", "컨테이너", "황무지", "container"]},
    {"slug": "scrap-signpost", "w": 1, "h": 3, "theme": "badlands", "ko": "황무지 고철 이정표 (1×3)", "en": "Wasteland Scrap Signpost", "solidRows": 1, "tags": ["badlands", "이정표", "고철", "signpost"]},
    {"slug": "saguaro-cactus", "w": 1, "h": 2, "theme": "badlands", "ko": "사막 대형 선인장 (1×2)", "en": "Desert Saguaro Cactus", "solidRows": 1, "tags": ["badlands", "선인장", "사막", "cactus"]},
    {"slug": "desert-rocks", "w": 2, "h": 1, "theme": "badlands", "ko": "황무지 적토 바위 무더기 (2×1)", "en": "Badlands Red Sandstone Rocks", "solidRows": 1, "tags": ["badlands", "바위", "사막바위", "rocks"]},
    {"slug": "rusty-water-tank", "w": 2, "h": 3, "theme": "badlands", "ko": "녹슨 철제 물탱크 타워 (2×3)", "en": "Rusty Sheet-Metal Water Tank", "solidRows": 1, "tags": ["badlands", "물탱크", "급수탑", "water-tank"]},
    {"slug": "tire-stack", "w": 2, "h": 2, "theme": "badlands", "ko": "폐타이어·고철 더미 (2×2)", "en": "Wasteland Tire Stack", "solidRows": 1, "tags": ["badlands", "폐타이어", "고철더미", "tires"]},
    {"slug": "scrap-leanto", "w": 3, "h": 2, "theme": "badlands", "ko": "양철 그늘막 간이 천막 (3×2)", "en": "Corrugated Scrap Lean-To", "solidRows": 1, "tags": ["badlands", "천막", "그늘막", "leanto"]},
    {"slug": "oil-drums", "w": 2, "h": 1, "theme": "badlands", "ko": "녹슨 연료 드럼통 한 쌍 (2×1)", "en": "Rusted Fuel Oil Drums", "solidRows": 1, "tags": ["badlands", "드럼통", "연료통", "oil-drums"]},

    # ── Snow (6) ──
    {"slug": "snowbank-sm", "w": 2, "h": 1, "theme": "snow", "ko": "길가 제설 눈더미 소형 (2×1)", "en": "Roadside Plowed Snowbank (S)", "solidRows": 1, "tags": ["snow", "눈더미", "제설", "snowbank"]},
    {"slug": "snowbank-lg", "w": 3, "h": 1, "theme": "snow", "ko": "보도 대형 눈더미 (3×1)", "en": "Wide Sidewalk Snowbank (L)", "solidRows": 1, "tags": ["snow", "눈더미", "제설", "snowbank"]},
    {"slug": "snowman", "w": 1, "h": 2, "theme": "snow", "ko": "빨간 목도리 눈사람 (1×2)", "en": "Cozy Winter Snowman", "solidRows": 1, "tags": ["snow", "눈사람", "겨울", "snowman"]},
    {"slug": "frosted-pine", "w": 2, "h": 3, "theme": "snow", "ko": "눈 쌓인 겨울 소나무 (2×3)", "en": "Snow-Laden Frosted Pine", "solidRows": 1, "tags": ["snow", "눈나무", "소나무", "pine"]},
    {"slug": "salt-grit-bin", "w": 2, "h": 1, "theme": "snow", "ko": "노란 제설함·모래함 (2×1)", "en": "Winter Road-Salt Grit Bin", "solidRows": 1, "tags": ["snow", "제설함", "염화칼슘", "grit-bin"]},
    {"slug": "icicle-lamp", "w": 1, "h": 3, "theme": "snow", "ko": "고드름 달린 겨울 가로등 (1×3)", "en": "Frosted Icicle Streetlamp", "solidRows": 1, "tags": ["snow", "겨울가로등", "가로등", "lamp"]},

    # ── Wet-Neon (6) ──
    {"slug": "neon-sign-cyan", "w": 1, "h": 3, "theme": "wet-neon", "ko": "시안 네온 세로 간판 (1×3)", "en": "Vertical Cyan Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "사이버", "neon-cyan"]},
    {"slug": "neon-sign-magenta", "w": 1, "h": 3, "theme": "wet-neon", "ko": "레드·마젠타 네온 간판 (1×3)", "en": "Vertical Crimson Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "사이버", "neon-red"]},
    {"slug": "neon-sign-amber", "w": 1, "h": 3, "theme": "wet-neon", "ko": "앰버 이자카야 네온 간판 (1×3)", "en": "Vertical Amber Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "야간", "neon-amber"]},
    {"slug": "steam-vent", "w": 1, "h": 1, "theme": "wet-neon", "ko": "증기 뿜는 지하철 환풍구 (1×1)", "en": "Steaming Subway Sidewalk Vent", "solidRows": 0, "tags": ["wet-neon", "환풍구", "증기", "steam-vent"]},
    {"slug": "neon-vending", "w": 2, "h": 2, "theme": "wet-neon", "ko": "야간 발광 자판기 키오스크 (2×2)", "en": "Glowing Night Vending Kiosk", "solidRows": 1, "tags": ["wet-neon", "자판기", "네온자판기", "vending"]},
    {"slug": "neon-lantern-stand", "w": 2, "h": 2, "theme": "wet-neon", "ko": "야간 네온 라멘 포장마차 (2×2)", "en": "Neon Ramen Lantern Stall", "solidRows": 1, "tags": ["wet-neon", "포장마차", "라멘가판", "lantern-stall"]},

    # ── Medieval / Ancient (8) ──
    {"slug": "merchant-cart", "w": 3, "h": 2, "theme": "medieval", "ko": "중세 목재 상인 수레 (3×2)", "en": "Medieval Wooden Merchant Cart", "solidRows": 1, "tags": ["medieval", "ancient", "수레", "마차", "cart"]},
    {"slug": "stone-well", "w": 2, "h": 2, "theme": "medieval", "ko": "이끼 낀 마을 석조 우물 (2×2)", "en": "Mossy Stone Town Well", "solidRows": 1, "tags": ["medieval", "ancient", "우물", "석조우물", "well"]},
    {"slug": "iron-brazier", "w": 1, "h": 2, "theme": "medieval", "ko": "중세 철제 횃불 화로 (1×2)", "en": "Wrought-Iron Fire Brazier", "solidRows": 1, "tags": ["medieval", "ancient", "화로", "횃불", "brazier"]},
    {"slug": "barrel-crate-set", "w": 2, "h": 2, "theme": "medieval", "ko": "오크통·나무상자 묶음 (2×2)", "en": "Oak Barrels & Crates Cluster", "solidRows": 1, "tags": ["medieval", "ancient", "오크통", "나무상자", "barrels"]},
    {"slug": "market-stall", "w": 3, "h": 2, "theme": "medieval", "ko": "중세 줄무늬 천막 노점 (3×2)", "en": "Striped Canvas Market Stall", "solidRows": 1, "tags": ["medieval", "ancient", "노점", "시장천막", "market-stall"]},
    {"slug": "mossy-obelisk", "w": 1, "h": 3, "theme": "medieval", "ko": "고대 이끼 룬 오벨리스크 (1×3)", "en": "Mossy Ancient Rune Obelisk", "solidRows": 1, "tags": ["medieval", "ancient", "오벨리스크", "유적비석", "obelisk"]},
    {"slug": "ruined-pillar", "w": 1, "h": 2, "theme": "medieval", "ko": "부러진 고대 석조 기둥 (1×2)", "en": "Broken Ancient Stone Pillar", "solidRows": 1, "tags": ["medieval", "ancient", "폐허기둥", "석주", "pillar"]},
    {"slug": "wood-signpost", "w": 1, "h": 2, "theme": "medieval", "ko": "중세 목재 갈림길 이정표 (1×2)", "en": "Carved Wooden Crossroads Sign", "solidRows": 1, "tags": ["medieval", "ancient", "목재이정표", "표지판", "signpost"]},
]


def write_prop_kit_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Materialize a Carbon Medium Pack F prop into `out_root/<slug>/` without regressing artwork."""
    slug = spec["slug"]
    src = CANONICAL_PACK_F_ROOT / slug / f"{slug}.png"
    if not src.is_file():
        raise RuntimeError(
            f"Missing Carbon Medium Pack F sprite {src}. "
            "Regenerate via scripts/content/terrain-packs/ogv2_pack_f_b*.py."
        )
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    dst = rdir / f"{slug}.png"
    if src.resolve() != dst.resolve():
        shutil.copy2(src, dst)
    return rdir


PACK_F_PROPS = TerrainPackDef(
    pack_id="pack-f-props",
    title="Pack F — 40 Multi-Tile 3/4 Condition Streetscape Prop Kits (Carbon Medium)",
    kind="prop",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_f_props",
    specs=lambda: PROP_PACK_SPECS,
    builder=write_prop_kit_folder,
)
