"""Compile district-based, 16px modular buildings for the four city tilesets."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, TypedDict

from PIL import Image

from .combinator import LayeredTileAtlas
from .modern2000_lib import (
    REPO,
    ModernPartLibrary,
    compute_kit_tier,
    render_pack_sheet,
    verify_modern_part,
)


class CityConfig(TypedDict):
    tileset: Path
    sheet: Path
    chipset: Path
    root: Path
    kit_prefix: str
    pin_file: Path
    waiver_id: str
    default_tags: list[str]
    districts: tuple[str, ...]


CITY_CONFIGS: dict[str, CityConfig] = {
    "cyberpunk_city": {
        "tileset": Path("src/assets/cyberpunkCityTileset.json"),
        "sheet": Path("src/assets/cyberpunkCitySheet.json"),
        "chipset": Path("public/assets/cyberpunk-city/cyberpunk-city-chipset.png"),
        "root": Path("tiledata/cyberpunk-city/bgen1000"),
        "kit_prefix": "cp-bgen-1k",
        "pin_file": Path("tiledata/cyberpunk-city/bgen-pins/pins-bgen1000.json"),
        "waiver_id": "owner-bgen1000-cyberpunk-2026-12-08",
        "default_tags": ["cyberpunk", "사이버펑크", "네온", "건물", "모듈집"],
        "districts": ("megacorp", "kowloon", "neon_arcade", "neojapan", "canal_industrial", "transit_hub"),
    },
    "steampunk_city": {
        "tileset": Path("src/assets/steampunkCityTileset.json"),
        "sheet": Path("src/assets/steampunkCitySheet.json"),
        "chipset": Path("public/assets/steampunk-city/steampunk-city-chipset.png"),
        "root": Path("tiledata/steampunk-city/bgen1000"),
        "kit_prefix": "sp-bgen-1k",
        "pin_file": Path("tiledata/steampunk-city/bgen-pins/pins-bgen1000.json"),
        "waiver_id": "owner-bgen1000-steampunk-2026-12-08",
        "default_tags": ["steampunk", "스팀펑크", "빅토리아", "건물", "모듈집"],
        "districts": ("victorian_town", "boiler_industrial", "airship_dock", "clockwork_guild", "greenhouse_estate", "rail_foundry"),
    },
    "jp_city": {
        "tileset": Path("src/assets/jpCityTileset.json"),
        "sheet": Path("src/assets/jpCitySheet.json"),
        "chipset": Path("public/assets/jp-city/jp-city-chipset.png"),
        "root": Path("tiledata/jp-city/bgen1000"),
        "kit_prefix": "jp-bgen-1k",
        "pin_file": Path("tiledata/jp-city/bgen-pins/pins-bgen1000.json"),
        "waiver_id": "owner-bgen1000-jp-2026-12-08",
        "default_tags": ["jp", "일본", "일본도시", "건물", "모듈집"],
        "districts": ("shotengai_showa", "kyoto_machiya", "tokyo_zakkyo", "station_commercial", "shrine_temple", "harbor_factory"),
    },
    "beodeul_city": {
        "tileset": Path("src/assets/beodeulCityTileset.json"),
        "sheet": Path("src/assets/beodeulCitySheet.json"),
        "chipset": Path("public/assets/beodeul-city/beodeul-city-chipset.png"),
        "root": Path("tiledata/beodeul-city/bgen400"),
        "kit_prefix": "bd-bgen-400",
        "pin_file": Path("tiledata/beodeul-city/bgen-pins/pins-bgen400.json"),
        "waiver_id": "owner-bgen400-beodeul-2026-12-08",
        "default_tags": ["fantasy", "판타지", "버들항", "건물", "모듈집"],
        "districts": ("arcane_academy", "harbor_shipyard", "noble_manor", "mountain_forge"),
    },
}


def city_config(city: str) -> CityConfig:
    if city not in CITY_CONFIGS:
        raise ValueError(f"Unknown city {city!r}; choose from {', '.join(CITY_CONFIGS)}")
    return CITY_CONFIGS[city]


def validate_district(city: str, district: str) -> None:
    if district not in city_config(city)["districts"]:
        raise ValueError(f"{city}: unknown district {district!r}")


def validate_slug(value: str) -> None:
    if not re.fullmatch(r"[a-zA-Z0-9]+(?:[-_][a-zA-Z0-9]+)*", value):
        raise ValueError(f"Invalid pack/building identifier: {value!r}")


class CityPartLibrary(ModernPartLibrary):
    """Load district and pack parts, using declared roles before name inference.

    Pack directories may be passed as a pack root or its parts directory.
    All cities use the reference compiler and the locked fable-city palette.
    """

    def __init__(
        self,
        city: str,
        districts: list[str] | None = None,
        pack_dirs: list[Path] | None = None,
        load_all_packs: bool = False,
    ) -> None:
        config = city_config(city)
        self.part_paths = {}
        self.part_images = {}
        self.part_roles = {}
        self.part_cells = {}
        root = REPO / config["root"]
        district_names = config["districts"] if districts is None else districts
        search_dirs = []
        for district in district_names:
            validate_district(city, district)
            search_dirs.append(root / "shared_parts" / district)
        if load_all_packs:
            search_dirs.extend(sorted((root / "packs").glob("*/parts")))
        for path in pack_dirs or []:
            search_dirs.append(path if path.name == "parts" or not (path / "parts").is_dir() else path / "parts")
        for directory in dict.fromkeys(search_dirs):
            self._load_directory(directory)

    def _load_directory(self, directory: Path) -> None:
        index = directory / "parts_index.json"
        indexed_files = set()
        if index.is_file():
            doc = json.loads(index.read_text(encoding="utf-8"))
            entries = doc["parts"] if isinstance(doc, dict) else doc
            for part in entries:
                filename = part.get("file") or f"{part['id']}.png"
                if Path(filename).name != filename or not filename.endswith(".png"):
                    raise ValueError(f"{index}: invalid PNG filename {filename!r}")
                if filename.endswith("_strip.png"):
                    continue
                path = directory / filename
                self.register_file(str(part.get("id") or path.stem), path, part.get("role"))
                indexed_files.add(path)
        for path in sorted(directory.glob("*.png")):
            if path not in indexed_files and not path.stem.endswith("_strip"):
                self.register_file(path.stem, path)

    def register_file(self, pid: str, fp: Path, role: str | None = None) -> None:
        if pid in self.part_paths:
            previous = self.part_paths[pid]
            if previous == fp and self.part_roles[pid] == (role or self._infer_role(pid)):
                return
            raise ValueError(f"Duplicate part ID {pid!r}: {previous} and {fp}")
        with Image.open(fp) as image:
            verify_modern_part(image, str(fp))
        super().register_file(pid, fp, role)

    def compile_building(
        self,
        spec: dict[str, Any],
        atlas: LayeredTileAtlas,
        *,
        render_images: bool = True,
        check_grounding: bool = True,
    ) -> dict[str, Any]:
        for door in spec.get("doorEvents") or []:
            if int(door["y"]) < 0 or int(door.get("w", 1)) < 1 or int(door.get("h", 1)) < 1:
                raise ValueError(f"{spec['id']}: doorEvents require positive dimensions and nonnegative y")
        return super().compile_building(spec, atlas, render_images=render_images, check_grounding=check_grounding)


def building_tags(
    city: str, pack_id: str, district: str, tier: str, spec: dict[str, Any],
) -> list[str]:
    return list(dict.fromkeys([
        city, "building-gen", "layered-2l", "building",
        f"tier:{tier}", tier, f"cat:{spec.get('category', 'commercial')}",
        f"interior:{spec.get('interior', 'shop')}", f"district:{district}", district,
        pack_id, f"pack:{pack_id}",
        *(["landmark"] if tier in ("large", "xlarge") else []),
        *city_config(city)["default_tags"], *(spec.get("tags") or []),
    ]))


def build_city_pack(
    city: str,
    pack_id: str,
    pack_code: str,
    district: str,
    pack_title: str,
    buildings: list[dict[str, Any]],
    *,
    contact_sheet: bool = True,
) -> dict[str, Any]:
    """Compile and verify a 20-building pack before writing its artifacts."""
    validate_district(city, district)
    validate_slug(pack_id)
    validate_slug(pack_code)
    if len(buildings) != 20:
        raise ValueError(f"{pack_id}: expected 20 buildings, got {len(buildings)}")

    pack_dir = REPO / city_config(city)["root"] / "packs" / pack_id
    library = CityPartLibrary(city, [district], [pack_dir / "parts"])
    atlas = LayeredTileAtlas()
    entries: list[dict[str, Any]] = []
    images: list[tuple[str, str, Image.Image]] = []
    seen: set[str] = set()
    for spec in buildings:
        bid = str(spec["id"])
        validate_slug(bid)
        normalized = bid.lower().replace("_", "-")
        if normalized in seen:
            raise ValueError(f"{pack_id}: duplicate building ID {bid!r}")
        seen.add(normalized)
        compiled = library.compile_building(spec, atlas)
        image = compiled["image"]
        w, h = int(spec["width"]), int(spec["height"])
        tier = compute_kit_tier(w, h, len(spec["doorEvents"]))
        images.append((bid, spec["nameKo"], image))
        entries.append({
            **spec,
            "id": bid, "packId": pack_id, "packCode": pack_code, "city": city, "district": district,
            "nameEn": spec.get("nameEn") or bid, "category": spec.get("category", "commercial"),
            "interior": spec.get("interior", "shop"), "style": spec.get("style", district),
            "width": w, "height": h, "tier": tier,
            "tags": building_tags(city, pack_id, district, tier, spec),
            "dualCells": compiled["dualCells"], "pixelDiff": compiled["pixelDiff"],
            "assembledPng": str((pack_dir / "assembled" / f"{bid}.png").relative_to(REPO)),
        })

    (pack_dir / "assembled").mkdir(parents=True, exist_ok=True)
    for bid, _, image in images:
        image.save(pack_dir / "assembled" / f"{bid}.png")
    if contact_sheet:
        render_pack_sheet(images, pack_dir / "contact_sheet.png", cols=5, scale=2)
    manifest = {
        "city": city, "district": district, "packId": pack_id, "packCode": pack_code,
        "title": pack_title, "count": len(entries), "uniqueTilesInPack": len(atlas.tiles),
        "buildings": entries,
    }
    (pack_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest
