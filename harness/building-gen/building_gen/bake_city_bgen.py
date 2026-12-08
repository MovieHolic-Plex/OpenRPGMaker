"""Bake verified two-layer city packs into a pinned, append-only chipset.

The first write of a waiver batch requires CITY_BGEN_WAIVER_OWNER containing
the owner's original waiver instruction. Dry runs never write a receipt or assets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Callable

from PIL import Image

from . import city_bgen_lib as city_lib
from .city_bgen_lib import (
    CITY_CONFIGS,
    CityPartLibrary,
    building_tags,
    city_config,
    validate_district,
    validate_slug,
)
from .combinator import LayeredTileAtlas
from .modern2000_lib import REPO as HARNESS_REPO, compute_kit_tier
from .palette import TILE_SIZE

PASS = dict.fromkeys(("up", "down", "left", "right"), True)
SOLID = dict.fromkeys(PASS, False)
MAX_SHEET_HEIGHT_PX = 16384
WAIVER_NOTE = "3/4 관문 미통과 — 오너 면제"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _kit_id(prefix: str, code: str, building: str) -> str:
    validate_slug(code)
    validate_slug(building)
    code, building = (value.lower().replace("_", "-") for value in (code, building))
    return f"{prefix}-{building}" if building.startswith(f"{code}-") else f"{prefix}-{code}-{building}"


def _cell_box(index: int, cols: int) -> tuple[int, int, int, int]:
    y, x = divmod(index, cols)
    x *= TILE_SIZE
    y *= TILE_SIZE
    return x, y, x + TILE_SIZE, y + TILE_SIZE


def _pixel_hash(image: Image.Image) -> str:
    return hashlib.sha256(image.tobytes()).hexdigest()


class _PinnedTiles:
    """Keep tile IDs distinct by pixel hash, layer, passage and entrance use."""

    def __init__(self, original: Image.Image, cols: int, count: int, path: Path, prefix: str):
        self.original = original
        self.cols = cols
        self.original_count = self.count = count
        self.prefix = prefix
        self.added: dict[int, tuple[Image.Image, str, bool, bool]] = {}
        doc = _read_json(path) if path.is_file() else {"version": 1, "baseCount": count, "cells": {}}
        self.base_count = int(doc["baseCount"])
        self.cells: dict[str, int] = dict(doc["cells"])
        if doc["version"] != 1 or not 0 <= self.base_count <= count:
            raise ValueError(f"{path}: invalid pin version or baseCount")
        if len(set(self.cells.values())) != len(self.cells):
            raise ValueError(f"{path}: duplicate pinned tile IDs")
        for key, index in self.cells.items():
            if type(index) is not int or not self.base_count <= index < count:
                raise ValueError(f"{path}: pin {key!r} is outside the baked range")
            if not key.startswith(f"{prefix}:") or not key.endswith(f":{_pixel_hash(original.crop(_cell_box(index, cols)))}"):
                raise ValueError(f"{path}: pin {key!r} does not match the pixels at tile {index}")

    def intern(self, image: Image.Image, layer: str, *, entrance: bool = False, passable: bool = False) -> int:
        usage = "door" if entrance else "body"
        passage = "passable" if passable else "solid"
        key = f"{self.prefix}:{usage}:{layer}:{passage}:{_pixel_hash(image)}"
        index = self.cells.get(key)
        if index is None:
            index = self.cells[key] = self.count
            self.added[index] = image, layer, passable, entrance
            self.count += 1
        else:
            pinned = self.added[index][0] if index in self.added else self.original.crop(_cell_box(index, self.cols))
            if pinned.tobytes() != image.tobytes():
                raise ValueError(f"Pinned tile {index} has different RGBA bytes")
        return index

    def expanded_image(self, height: int) -> Image.Image:
        sheet = Image.new("RGBA", (self.original.width, height))
        sheet.paste(self.original)
        for index, (image, *_metadata) in self.added.items():
            assert index >= self.original_count
            sheet.paste(image, _cell_box(index, self.cols)[:2])

        full_rows, tail = divmod(self.original_count, self.cols)
        end_y = full_rows * TILE_SIZE
        boxes = [(0, y, self.original.width, y + TILE_SIZE) for y in range(0, end_y, TILE_SIZE)]
        if tail:
            boxes.append((0, end_y, tail * TILE_SIZE, end_y + TILE_SIZE))
        for box in boxes:
            if self.original.crop(box).tobytes() != sheet.crop(box).tobytes():
                raise AssertionError(f"Original chipset pixels changed in {box}; pin_diffs != 0")
        return sheet


def _bake_kit(
    city: str, manifest: dict[str, Any], spec: dict[str, Any], kit_id: str,
    compiled: dict[str, Any], atlas: LayeredTileAtlas, pinned: _PinnedTiles,
) -> tuple[dict[str, Any], dict[str, Any], int]:
    w, h = int(spec["width"]), int(spec["height"])
    image = compiled["image"]
    entrances = [
        {"kind": "entrance", "dx": int(door["x"]), "dy": h - 1, "w": int(door.get("w", 1)), "h": 1}
        for door in spec["doorEvents"]
    ]
    entrance_columns = {x for door in entrances for x in range(door["dx"], door["dx"] + door["w"])}
    rows = []
    used_tiles: set[int] = set()
    layers: set[str] = set()
    flattened_cells = 0
    for y, row in enumerate(compiled["rows"]):
        lower, upper = [-1] * w, [-1] * w
        for x, (lo, up) in enumerate(zip(row["tiles"], row["upperTiles"])):
            if max(lo, up) < 0:
                continue
            flattened_cells += 1
            if y == h - 1 and x in entrance_columns:
                cell = image.crop(_cell_box(y * w + x, w))
                layer = "lower" if cell.getchannel("A").getextrema() == (255, 255) else "upper"
                line = lower if layer == "lower" else upper
                line[x] = pinned.intern(cell, layer, entrance=True)
                layers.add(layer)
                used_tiles.add(line[x])
                continue

            if lo >= 0:
                lower[x] = pinned.intern(atlas.tiles[lo], "lower")
                layers.add("lower")
                used_tiles.add(lower[x])
            if up >= 0:
                upper[x] = pinned.intern(atlas.tiles[up], "upper", passable=y == 0 and lo < 0)
                layers.add("upper")
                used_tiles.add(upper[x])
        rows.append({"tiles": lower, "upperTiles": upper})

    pack_id, district = manifest["packId"], manifest["district"]
    name_ko, name_en = spec["nameKo"], spec.get("nameEn") or kit_id
    category = spec.get("category", "commercial")
    tier = compute_kit_tier(w, h, len(entrances))
    config = city_config(city)
    kit = {
        "id": kit_id, "kind": "section", "name": f"{name_ko} {w}×{h}",
        "width": w, "height": h, "tileSize": TILE_SIZE, "rows": rows, "parts": entrances,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{name_ko} ({name_en}) — {manifest.get('title', pack_id)} · {district}, "
                           f"{WAIVER_NOTE}({config['waiver_id']}).",
            "placementRules": "남향 출입구 바로 아래 접근칸을 보도·도로에 맞대어 배치한다.",
            "tags": building_tags(city, pack_id, district, tier, spec),
            "role": "building", "repeatability": "fixed",
            "layerHome": "perCell" if len(layers) == 2 else next(iter(layers)),
            "themes": [*config["default_tags"][:2], district],
            "origin": "ai", "confidence": "high", "snap": "floor",
            "anchor": {"dx": 0, "dy": h - 1},
            "access": [{"dx": x, "dy": h} for x in sorted(entrance_columns)],
        },
    }
    summary = {
        "kitId": kit_id, "packId": pack_id, "district": district,
        "nameKo": name_ko, "nameEn": name_en, "width": w, "height": h,
        "tier": tier, "category": category, "uniqueTilesUsed": len(used_tiles),
    }
    return kit, summary, flattened_cells


def _update_tileset(tileset: dict[str, Any], pinned: _PinnedTiles, city: str) -> None:
    config = city_config(city)
    for key, default in (("passability", PASS), ("priority", "lower"), ("terrain", 0), ("tileMeta", None)):
        values = tileset.get(key, [])
        if not isinstance(values, list):
            raise ValueError(f"{city}: {key} must be an array")
        preserved = values[:pinned.original_count]
        tileset[key] = preserved + [default] * (pinned.count - len(preserved))

    for index, (image, layer, passable, entrance) in pinned.added.items():
        label = "출입구" if entrance else ("벽/지붕" if layer == "lower" else "창/장식")
        metadata = {
            "label": f"{city} 모듈러 건물 {label} ({_pixel_hash(image)[:6]})",
            "description": f"2-Layer 모듈러 건물 {label} ({WAIVER_NOTE} {config['waiver_id']})",
            "role": "building", "passage": "passable" if passable else "solid",
            "defaultLayer": layer, "source": "bundled-default", "confidence": "high",
            "repeatability": "fixed",
            "tags": [city, "building-gen", "layered-2l", "building", *config["default_tags"]],
        }
        if layer == "upper":
            metadata["layerBacking"] = "none"
        if entrance:
            metadata["tags"].append("entrance")
        tileset["passability"][index] = PASS if passable else SOLID
        tileset["priority"][index] = layer
        tileset["tileMeta"][index] = metadata
    tileset["count"] = pinned.count


def _stage_waiver(
    city: str, pictures: dict[str, Image.Image], temp: Path,
) -> tuple[Path, Path | None, Callable[[], None]]:
    core = str(HARNESS_REPO / "src/harnesses/_core")
    if core not in sys.path:
        sys.path.insert(0, core)
    import object_gate as gate

    gate_data = gate.GATE_DATA.resolve()
    waiver_id = city_config(city)["waiver_id"]
    target = gate_data / "waivers" / f"{waiver_id}.json"
    previous = _read_json(target) if target.exists() else {}
    unique_pictures: dict[str, tuple[str, Image.Image]] = {}
    for kit_id, image in pictures.items():
        unique_pictures.setdefault(gate.pixel_sha256(image), (kit_id, image))
    existing_hashes = {item["pixelSha256"] for item in previous.get("items", []) if item.get("kind") == "structure"}

    def check_exit() -> None:
        for kit_id, image in unique_pictures.values():
            gate.require_pass(image, kind="structure", context="bundle", label=f"{city}/{kit_id}")

    if (previous.get("contexts") == ["bundle", "shared"] and not previous.get("extensions")
            and unique_pictures.keys() <= existing_hashes):
        return target, None, check_exit

    owner = os.environ.get("CITY_BGEN_WAIVER_OWNER", "").strip()
    if not owner:
        raise ValueError("Set CITY_BGEN_WAIVER_OWNER to the original owner instruction for this waiver batch.")

    staged_gate = temp / "gate"
    staged_gate.mkdir()
    for name in ("approvals", "final", "final-profiles"):
        source = gate_data / name
        if source.exists():
            (staged_gate / name).symlink_to(source, target_is_directory=True)

    items = []
    for kit_id, image in unique_pictures.values():
        png = temp / f"{kit_id}.png"
        image.save(png)
        items.append({"png": str(png), "kind": "structure", "label": f"{city}/{kit_id}"})
    manifest = temp / "waiver-manifest.json"
    _write_json(manifest, {"items": items})
    subprocess.run([
        "npm", "run", "-s", "harness", "--", "object-gate", "owner-waive",
        "--manifest", str(manifest), "--batch", waiver_id, "--owner", owner,
        "--decided-at", waiver_id[-10:], "--recorded-by", "city_bgen baker (owner instruction supplied at bake)",
        "--contexts", "bundle,shared", "--note", WAIVER_NOTE,
    ], cwd=HARNESS_REPO, env={
        **os.environ,
        "OBJECT_GATE_DATA": str(staged_gate),
        "E2E_FREEZE_DEV_SERVER": "1",  # Keep Vite's repository watcher off for this one-shot CLI.
    }, check=True)
    return target, staged_gate / "waivers" / target.name, check_exit


def _publish(outputs: dict[Path, Callable[[Path], None]], after_replace: Callable[[Path], None]) -> None:
    """Stage every write beside its destination and restore files on a failed publish."""
    with ExitStack() as stack:
        files = []
        for path, write in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = Path(stack.enter_context(TemporaryDirectory(prefix=".city-bgen-", dir=path.parent)))
            staged, backup = tmp / path.name, tmp / "previous"
            write(staged)
            if path.exists():
                os.link(path, backup)
                staged.chmod(path.stat().st_mode & 0o777)
            files.append((path, staged, backup))

        replaced = []
        try:
            for path, staged, backup in files:
                os.replace(staged, path)
                replaced.append((path, backup))
                after_replace(path)
        except BaseException:
            for path, backup in reversed(replaced):
                if backup.exists():
                    os.replace(backup, path)
                else:
                    path.unlink()
            raise


def _bake(city: str, expected_count: int, dry: bool) -> dict[str, Any]:
    config = city_config(city)
    repo = city_lib.REPO
    root = repo / config["root"]
    manifests = [_read_json(path) for path in sorted((root / "packs").glob("*/manifest.json"))]
    total = sum(len(manifest["buildings"]) for manifest in manifests)
    if not total or (expected_count and total != expected_count):
        raise ValueError(f"{city}: found {total} buildings in {len(manifests)} packs (expected {expected_count or 'at least one'})")

    png_path = repo / config["chipset"]
    tileset_path, sheet_path = repo / config["tileset"], repo / config["sheet"]
    pin_path = repo / config["pin_file"]
    tileset, sheet = _read_json(tileset_path), _read_json(sheet_path)
    with Image.open(png_path) as png:
        original = png.convert("RGBA")
    cols, count = int(tileset["tilesPerRow"]), int(tileset["count"])
    if (cols <= 0 or count < 0 or original.width != cols * TILE_SIZE
            or original.height % TILE_SIZE or count > cols * (original.height // TILE_SIZE)):
        raise ValueError(f"{city}: chipset dimensions cannot hold the original tile range")

    pinned = _PinnedTiles(original, cols, count, pin_path, config["kit_prefix"])
    library = CityPartLibrary(city, load_all_packs=True)
    atlas = LayeredTileAtlas()
    kits: dict[str, dict[str, Any]] = {}
    pictures: dict[str, Image.Image] = {}
    items = []
    naive_cells = 0
    for manifest in manifests:
        if manifest.get("city", city) != city:
            raise ValueError(f"{city}: pack {manifest['packId']} belongs to {manifest['city']}")
        validate_district(city, manifest["district"])
        for spec in manifest["buildings"]:
            kit_id = _kit_id(config["kit_prefix"], manifest["packCode"], spec["id"])
            if kit_id in kits:
                raise ValueError(f"Duplicate kit ID: {kit_id}")
            compiled = library.compile_building(spec, atlas)
            kit, summary, flattened_cells = _bake_kit(city, manifest, spec, kit_id, compiled, atlas, pinned)
            kits[kit_id] = kit
            pictures[kit_id] = compiled["image"]
            items.append(summary)
            naive_cells += flattened_cells

    height = max(original.height, (pinned.count + cols - 1) // cols * TILE_SIZE)
    if height > MAX_SHEET_HEIGHT_PX:
        raise ValueError(f"{city}: sheet height {height}px exceeds {MAX_SHEET_HEIGHT_PX}px")
    expanded = pinned.expanded_image(height)
    old_kits = tileset.get("structureKits", [])
    old_ids = [kit["id"] for kit in old_kits]
    if len(old_ids) != len(set(old_ids)):
        raise ValueError(f"{city}: duplicate structure kit IDs in existing tileset")
    tileset["structureKits"] = [kit for kit in old_kits if kit["id"] not in kits] + list(kits.values())
    _update_tileset(tileset, pinned, city)
    sheet.update(count=pinned.count, tilesPerRow=cols)
    report = {
        "city": city, "waiverId": config["waiver_id"],
        "buildings": len(kits), "packs": len(manifests), "baseCount": pinned.base_count,
        "newCount": pinned.count, "addedUniqueTiles": len(pinned.cells), "appendedTiles": len(pinned.added),
        "compressionRatio": round(naive_cells / max(1, len(pinned.cells)), 2),
        "sheetWidthPx": expanded.width, "sheetHeightPx": expanded.height,
        "pinDiffs": 0, "items": items,
    }
    if dry:
        return {**report, "dry": True}

    with TemporaryDirectory(prefix="city-bgen-waiver-") as temp:
        target, waiver, check_exit = _stage_waiver(city, pictures, Path(temp))
        outputs: dict[Path, Callable[[Path], None]] = {}
        if waiver is not None:
            outputs[target] = lambda path: path.write_bytes(waiver.read_bytes())
        else:
            check_exit()
        outputs.update({
            png_path: lambda path: expanded.save(path, optimize=True),
            tileset_path: lambda path: path.write_text(json.dumps(tileset, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"),
            sheet_path: lambda path: _write_json(path, sheet),
            pin_path: lambda path: _write_json(path, {"version": 1, "baseCount": pinned.base_count, "cells": pinned.cells}),
            root / "bgen_manifest.json": lambda path: _write_json(path, report),
        })

        def verify_receipt(path: Path) -> None:
            if path == target:
                check_exit()

        _publish(outputs, verify_receipt)
    return report


def bake_city_bgen(city: str, *, expected_count: int = 0, dry: bool = False) -> dict[str, Any]:
    """Verify a city bake and publish it unless dry=True."""
    config = city_config(city)
    if expected_count < 0:
        raise ValueError("expected_count must be nonnegative")
    if dry:
        return _bake(city, expected_count, dry=True)

    # Hold a per-chipset-directory advisory lock without creating a lock file.
    import fcntl

    lock_fd = os.open((city_lib.REPO / config["chipset"]).parent, os.O_RDONLY)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        return _bake(city, expected_count, dry=False)
    finally:
        os.close(lock_fd)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--city", required=True, choices=CITY_CONFIGS)
    parser.add_argument("--expected", type=int, default=0, help="require this many buildings across all packs")
    parser.add_argument("--dry", action="store_true", help="validate the bake without writing files")
    args = parser.parse_args()
    result = bake_city_bgen(args.city, expected_count=args.expected, dry=args.dry)
    print(json.dumps({key: value for key, value in result.items() if key != "items"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
