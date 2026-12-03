"""Shared-Tile Deduplicating oprn-store-pack/1 Compiler for building-gen.

Packs BOTH individual modular architectural parts (`mod-*`) AND assembled multi-topology
`L`/`XL` compounds into a single `oprn-store-pack/1` bundle while deduplicating identical
`(16x16_rgba_sha256, passability_mode, priority_layer)` cells across the entire kit.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from . import __version__
from .assemble import AssembledCompound, load_and_assemble_kit
from .palette import TILE_SIZE

STORE_PACK_SCHEMA = "oprn-store-pack/1"
SOLID = {"up": False, "down": False, "left": False, "right": False}
PASS = {"up": True, "down": True, "left": True, "right": True}


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def build_modular_store_pack(
    kit_spec_path: str | Path,
    out_dir: str | Path,
    *,
    tiles_per_row: int = 16,
    palette_override: str | Path | None = None,
    include_modular_parts: bool = True,
) -> dict[str, Any]:
    spec, part_images, compounds, errors, _warnings = load_and_assemble_kit(
        kit_spec_path,
        palette_override=palette_override,
        write_assembled=True,
    )
    if errors:
        raise ValueError("Cannot pack kit with gate errors:\n  - " + "\n  - ".join(errors))

    tpr = max(1, int(tiles_per_row))
    dedup_index: dict[tuple[bytes, bool, str], int] = {}
    unique_cells: list[Image.Image] = []
    passability: list[dict[str, bool]] = []
    priority: list[str] = []
    terrain: list[int] = []
    tile_meta: list[dict[str, Any]] = []
    structure_kits: list[dict[str, Any]] = []

    raw_nonempty_cells = 0

    def intern_cell(
        cell_im: Image.Image,
        is_passable: bool,
        prio: str,
        label: str,
        desc: str,
        role_str: str,
        tags: list[str],
    ) -> int:
        nonlocal raw_nonempty_cells
        raw_nonempty_cells += 1
        key = (cell_im.tobytes(), is_passable, prio)
        existing = dedup_index.get(key)
        if existing is not None:
            return existing
        tid = len(unique_cells)
        dedup_index[key] = tid
        unique_cells.append(cell_im)
        passability.append(dict(PASS if is_passable else SOLID))
        priority.append(prio)
        terrain.append(0)
        tile_meta.append({
            "label": label,
            "description": desc,
            "role": role_str,
            "passage": "walkable" if (is_passable and prio == "lower") else ("overhead" if is_passable else "blocked"),
            "defaultLayer": prio,
            "tags": tags,
            "source": "authored",
            "confidence": "high",
        })
        return tid

    # 1. Register assembled L/XL multi-topology compounds first
    for comp in compounds:
        arr = np.asarray(comp.image)
        kit_rows: list[dict[str, list[int]]] = []
        has_lo = False
        has_up = False
        for ry in range(comp.height):
            lo = [-1] * comp.width
            up = [-1] * comp.width
            for rx in range(comp.width):
                sub = arr[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE]
                if not sub[:, :, 3].any():
                    continue
                cell_im = comp.image.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                fully_opaque = bool((sub[:, :, 3] == 255).all())
                wcode = comp.walk_grid[ry][rx]
                is_pass = wcode in (".", "B", "O")
                put_lower = fully_opaque and wcode != "O"
                prio = "lower" if put_lower else "upper"
                tid = intern_cell(
                    cell_im,
                    is_pass,
                    prio,
                    f"{comp.name} ({rx + 1},{ry + 1})",
                    comp.description,
                    "building",
                    comp.tags,
                )
                if put_lower:
                    lo[rx] = tid
                    has_lo = True
                else:
                    up[rx] = tid
                    has_up = True
            kit_rows.append({"tiles": lo, "upperTiles": up})

        parts_arr: list[dict[str, Any]] = [
            {
                "id": "door",
                "kind": "entrance",
                "dx": comp.door["dx"],
                "dy": comp.door["dy"],
                "w": comp.door["w"],
                "h": comp.door["h"],
                "note": "대형 정문 출입구",
            }
        ]
        if comp.sign_slot:
            parts_arr.append({
                "id": "sign",
                "kind": "sign",
                "dx": int(comp.sign_slot["dx"]),
                "dy": int(comp.sign_slot["dy"]),
                "w": int(comp.sign_slot["w"]),
                "h": int(comp.sign_slot.get("h", 1)),
                "note": "다국어 간판 오버레이 슬롯 (기본 픽토그램 내장)",
            })

        structure_kits.append({
            "id": comp.id,
            "kind": "section",
            "name": comp.name,
            "width": comp.width,
            "height": comp.height,
            "tileSize": TILE_SIZE,
            "rows": kit_rows,
            "parts": parts_arr,
            "learnedFrom": "pack-preset",
            "ai": {
                "description": comp.description,
                "placementRules": "조립형 복합 랜드마크 — 남향 대문 접근칸과 중정·통로를 길과 연결한다.",
                "tags": comp.tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper"),
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": comp.door["dx"], "dy": comp.height - 1},
                "access": comp.access,
            },
        })

    # 2. Optionally expose modular building parts (`mod-*`) for freeform editor/composer assembly
    if include_modular_parts:
        for pdef in spec.get("parts") or []:
            pid = str(pdef["id"])
            prole = str(pdef.get("role", "prop_addon"))
            pname = str(pdef.get("name", pid))
            pim = part_images[pid]
            pw, ph = pim.width // TILE_SIZE, pim.height // TILE_SIZE
            parr = np.asarray(pim)
            kit_rows = []
            has_lo = False
            has_up = False
            ptags = ["building-gen", "modular-part", f"part-role:{prole}", *(pdef.get("tags") or [])]

            for ry in range(ph):
                lo = [-1] * pw
                up = [-1] * pw
                for rx in range(pw):
                    sub = parr[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE]
                    if not sub[:, :, 3].any():
                        continue
                    cell_im = pim.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    fully_opaque = bool((sub[:, :, 3] == 255).all())
                    is_pass = (prole == "skybridge" and ry < ph - 1) or (ry == 0 and not fully_opaque and prole.startswith("roof"))
                    put_lower = fully_opaque and prole not in ("window", "gable_valley", "skybridge", "crown")
                    prio = "lower" if put_lower else "upper"
                    tid = intern_cell(cell_im, is_pass, prio, f"{pname} ({rx+1},{ry+1})", f"Modular part {pid} ({prole})", "building", ptags)
                    if put_lower:
                        lo[rx] = tid
                        has_lo = True
                    else:
                        up[rx] = tid
                        has_up = True
                kit_rows.append({"tiles": lo, "upperTiles": up})

            kit_id = pid if pid.startswith("mod-") else f"mod-{pid}"
            structure_kits.append({
                "id": kit_id,
                "kind": "section",
                "name": f"[부품] {pname}",
                "width": pw,
                "height": ph,
                "tileSize": TILE_SIZE,
                "rows": kit_rows,
                "learnedFrom": "pack-preset",
                "ai": {
                    "description": f"{pname} — building-gen 조립 부품 ({prole}).",
                    "placementRules": "조립형 L·XL 건물 시공 부품.",
                    "tags": ptags,
                    "role": "building",
                    "repeatability": "repeat" if prole.endswith("_mid") else "fixed",
                    "layerHome": "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper"),
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": ph - 1},
                },
            })

    total_unique = max(1, len(unique_cells))
    actual_rows = max(1, math.ceil(total_unique / tpr))
    sheet = Image.new("RGBA", (tpr * TILE_SIZE, actual_rows * TILE_SIZE), (0, 0, 0, 0))
    for tid, cim in enumerate(unique_cells):
        sheet.paste(cim, ((tid % tpr) * TILE_SIZE, (tid // tpr) * TILE_SIZE))

    out = Path(out_dir)
    blobs_dir = out / "blobs"
    blobs_dir.mkdir(parents=True, exist_ok=True)

    sheet_tmp = out / "_sheet.png"
    sheet.save(sheet_tmp, format="PNG", optimize=True)
    sheet_bytes = sheet_tmp.read_bytes()
    sheet_tmp.unlink()
    sheet_sha = _sha256_bytes(sheet_bytes)
    (blobs_dir / f"{sheet_sha}.png").write_bytes(sheet_bytes)

    prev_im = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    prev_tmp = out / "_preview.png"
    prev_im.save(prev_tmp, format="PNG", optimize=True)
    prev_bytes = prev_tmp.read_bytes()
    prev_tmp.unlink()
    prev_sha = _sha256_bytes(prev_bytes)
    (blobs_dir / f"{prev_sha}.png").write_bytes(prev_bytes)

    pack_id = str(spec.get("kitId") or Path(kit_spec_path).resolve().parent.name)
    asset_id = f"tex_{pack_id}"
    tileset_id = f"ts_{pack_id}"
    model_name = str(spec.get("model") or "gemini-4-carbon (thought_level: medium)")
    savings = (1.0 - (len(unique_cells) / max(1, raw_nonempty_cells))) * 100.0

    blobs_list = [{"sha256": sheet_sha, "mime": "image/png", "bytes": len(sheet_bytes)}]
    if prev_sha != sheet_sha:
        blobs_list.append({"sha256": prev_sha, "mime": "image/png", "bytes": len(prev_bytes)})

    manifest = {
        "schema": STORE_PACK_SCHEMA,
        "title": str(spec.get("title") or pack_id)[:80],
        "summary": str(spec.get("summary") or f"Modular 3/4 building kit ({len(compounds)} L/XL compounds, {len(unique_cells)} deduped tiles)")[:160],
        "description": str(spec.get("description") or f"Generated with building-gen {__version__} ({model_name}).")[:8000],
        "tags": [str(t)[:24] for t in (spec.get("tags") or ["buildings", "modular", "3/4", "building-gen"])[:12]],
        "kind": "tileset",
        "license": spec.get("license", "CC0"),
        "aiGenerated": True,
        "credits": f"building-gen {__version__} ({model_name})",
        "content": {
            "assets": {
                asset_id: {
                    "id": asset_id,
                    "name": f"{pack_id}.png",
                    "kind": "tileset",
                    "blob": sheet_sha,
                    "mime": "image/png",
                    "meta": {
                        "width": sheet.width,
                        "height": sheet.height,
                        "tileSize": TILE_SIZE,
                        "tilesPerRow": tpr,
                        "frameCount": len(unique_cells),
                    },
                    "generation": {
                        "method": "generative-model",
                        "engine": f"building-gen {__version__}",
                        "model": model_name,
                    },
                }
            },
            "tilesets": {
                tileset_id: {
                    "id": tileset_id,
                    "name": str(spec.get("title") or pack_id),
                    "image": {"type": "uploaded", "id": asset_id},
                    "kind": "custom",
                    "tileSize": TILE_SIZE,
                    "tilesPerRow": tpr,
                    "count": len(unique_cells),
                    "passability": passability,
                    "priority": priority,
                    "terrain": terrain,
                    "tileMeta": tile_meta,
                    "tileGroups": [],
                    "autotileGroups": [],
                    "structureKits": structure_kits,
                }
            },
        },
        "previews": [prev_sha],
        "blobs": blobs_list,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "packId": pack_id,
        "outDir": str(out),
        "sheetBlob": sheet_sha,
        "compounds": len(compounds),
        "structureKits": len(structure_kits),
        "rawCells": raw_nonempty_cells,
        "uniqueTiles": len(unique_cells),
        "dedupSavingsPct": round(savings, 1),
    }
