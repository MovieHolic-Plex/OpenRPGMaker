"""Pack D — 6 Rail, Drain & Conduit 4-Way 16-Mask Autotiles (`object-gen-v2 terrain`).

Stores the 6 walkable transparent-background (`alpha 0|255`) 4-way (`N=1, E=2, S=4, W=8`,
`m_00..m_15`) railway tracks, storm drains, cyber conduits, and wooden flumes crafted via
`object-gen-v2` Carbon 4 Medium (`scripts/content/terrain-packs/ogv2_pack_d_b{1,2}.py`)
locked to `fable-city.json` (`pv=0, av=0, #000000=0px`).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import MASKS_16, TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_D_ROOT = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_d_tracks"

TRACK_PACK_SPECS: list[dict[str, Any]] = [
    {
        "slug": "rail-modern",
        "id": "mc-at-track-rail-modern",
        "groupId": "mc:at-track-rail-modern",
        "name": "현대 기차·트램 선로 (4방 오토타일)",
        "en": "Modern Railway & Tram Track",
        "tags": ["modern-city", "track", "rail", "선로", "철로", "기차길", "트램", "railway", "tram"],
        "keywords": ["선로", "철로", "기차길", "트램선로", "railway", "rail", "tram-track"],
    },
    {
        "slug": "rail-rusted",
        "id": "mc-at-track-rail-rusted",
        "groupId": "mc:at-track-rail-rusted",
        "name": "녹슨 폐선로 (아포칼립스·배드랜드 4방 오토타일)",
        "en": "Rusted Abandoned Railway",
        "tags": ["modern-city", "track", "rail", "폐선로", "녹슨선로", "아포칼립스", "배드랜드", "rusted-rail"],
        "keywords": ["폐선로", "녹슨선로", "폐철로", "rusted-rail", "abandoned-track"],
    },
    {
        "slug": "rail-mine",
        "id": "mc-at-track-rail-mine",
        "groupId": "mc:at-track-rail-mine",
        "name": "광산 탄차 레일 (4방 오토타일)",
        "en": "Minecart Timber Rail",
        "tags": ["modern-city", "track", "rail", "광산레일", "탄차길", "던전레일", "minecart", "mine-rail"],
        "keywords": ["광산레일", "탄차레일", "탄차길", "mine-rail", "minecart-track"],
    },
    {
        "slug": "drain-grate",
        "id": "mc-at-track-drain",
        "groupId": "mc:at-track-drain",
        "name": "도시 우수 배수로 그레이팅 (4방 오토타일)",
        "en": "Urban Storm Drain Grating",
        "tags": ["modern-city", "track", "배수로", "그레이팅", "우수관", "하수구", "drain", "grate"],
        "keywords": ["배수로", "그레이팅", "빗물받이", "drain-grate", "storm-drain"],
    },
    {
        "slug": "cyber-conduit",
        "id": "mc-at-track-conduit",
        "groupId": "mc:at-track-conduit",
        "name": "SF·사이버 바닥 배관·케이블 (4방 오토타일)",
        "en": "Sci-Fi Floor Conduit & Power Cable",
        "tags": ["modern-city", "track", "배관", "케이블", "사이버", "SF", "conduit", "pipe", "cable"],
        "keywords": ["바닥배관", "전력케이블", "사이버배관", "conduit", "power-cable", "tech-pipe"],
    },
    {
        "slug": "wood-flume",
        "id": "mc-at-track-flume",
        "groupId": "mc:at-track-flume",
        "name": "농촌 목재 관개 수로 (4방 오토타일)",
        "en": "Rural Wooden Irrigation Flume",
        "tags": ["modern-city", "track", "수로", "관개수로", "물길", "농촌", "flume", "irrigation"],
        "keywords": ["관개수로", "목재수로", "농수로", "물도랑", "wood-flume", "irrigation"],
    },
]



def write_track_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Copy the canonical Carbon 4 Medium 16-mask track tiles into `out_root/<slug>/`."""
    slug = spec["slug"]
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    src_dir = CANONICAL_PACK_D_ROOT / slug
    for m in MASKS_16:
        fname = f"m_{m:02d}.png"
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(
                f"Missing canonical Carbon Medium Pack D tile {src}. "
                "Re-run scripts/content/terrain-packs/ogv2_pack_d_b{1,2}.py to regenerate."
            )
        dst = rdir / fname
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    return rdir


PACK_D_TRACKS = TerrainPackDef(
    pack_id="pack-d-tracks",
    title="Pack D — 6 Rail, Drain & Conduit 4-Way 16-Mask Autotiles",
    kind="track",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_d_tracks",
    specs=lambda: TRACK_PACK_SPECS,
    builder=write_track_autotile_folder,
)
