#!/usr/bin/env python3
"""Compile verified building-gen combine builds into an OpenRPGMaker `oprn-store-pack/1` folder.

Output layout matches `object-gen-v2` / OPRN Editor Workshop import contract:
  <out>/
    manifest.json         # schema: "oprn-store-pack/1", kind: "tileset", structureKits + tileMeta
    blobs/<sheet_sha>.png # 16-col 1x tileset sheet
    blobs/<prev_sha>.png  # 2x nearest preview PNG
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

import combine

STORE_PACK_SCHEMA = "oprn-store-pack/1"
TILE_SIZE = 16
SOLID = {"up": False, "down": False, "left": False, "right": False}
PASS = {"up": True, "down": True, "left": True, "right": True}


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _cell_walk_kind(walk_grid: list[str] | None, x: int, y: int, h: int) -> str:
    """Classify (x, y) tile from assemble.py walkGrid: 'blocked', 'door', or 'overhead'."""
    if walk_grid and 0 <= y < len(walk_grid) and 0 <= x < len(walk_grid[y]):
        ch = walk_grid[y][x]
        if ch == "o":
            return "door"
        if ch == "X":
            return "blocked"
        return "overhead"
    return "blocked" if y >= h - 2 else "overhead"


def compile_store_pack(
    build_dir: str | Path,
    out_dir: str | Path,
    *,
    pack_id: str | None = None,
    title: str | None = None,
    theme_filter: str | None = None,
    group_filter: str | None = None,
    limit: int | None = None,
    tiles_per_row: int = 16,
) -> dict[str, Any]:
    """Compile verified 1x building PNGs + report.json into an oprn-store-pack/1 folder."""
    bdir = Path(build_dir).resolve()
    rep_path = bdir / "report.json"
    if not rep_path.exists():
        raise FileNotFoundError(f"report.json not found in {bdir}")

    rows: list[dict[str, Any]] = json.loads(rep_path.read_text(encoding="utf-8"))
    if theme_filter:
        rows = [r for r in rows if r.get("theme") == theme_filter]
    if group_filter:
        rows = [r for r in rows if str(r.get("group", "")).upper() == group_filter.upper()]
    if limit is not None:
        rows = rows[: max(1, int(limit))]
    if not rows:
        raise ValueError("No buildings match the pack filter")

    # Verify pixel invariants before packing
    loaded: list[tuple[dict[str, Any], Image.Image]] = []
    pal_cache: dict[str, dict[str, Any]] = {}
    total_cells = 0

    for row in rows:
        bid = row["id"]
        if not row.get("ok"):
            raise ValueError(f"Building {bid} is not OK in report.json (refusing to pack failed build)")
        theme = row["theme"]
        if theme not in pal_cache:
            pal_cache[theme] = combine.dot.palette(theme)
        p1x = combine._resolve_build_file(bdir, row.get("png1x"), f"{bid}_1x.png")
        if not p1x.exists():
            raise FileNotFoundError(f"Missing 1x sprite for {bid}: {p1x}")
        im = Image.open(p1x).convert("RGBA")
        if im.width % TILE_SIZE != 0 or im.height % TILE_SIZE != 0:
            raise ValueError(f"{bid}: non-16px size {im.width}x{im.height}")
        semi, blk, off_pal, holes = combine.build_64.check_pixels(im, pal_cache[theme])
        if semi or blk or off_pal or holes:
            raise ValueError(f"{bid}: pixel gate failed (semi={semi} blk={blk} off={off_pal} holes={holes})")
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        loaded.append((row, im))
        total_cells += w * h

    tpr = max(1, int(tiles_per_row))
    rows_n = max(1, math.ceil(total_cells / tpr))
    sheet = Image.new("RGBA", (tpr * TILE_SIZE, rows_n * TILE_SIZE), (0, 0, 0, 0))

    passability: list[dict[str, bool]] = []
    priority: list[str] = []
    terrain: list[int] = []
    tile_meta: list[dict[str, Any]] = []
    structure_kits: list[dict[str, Any]] = []

    next_tid = 0
    for row, im in loaded:
        bid = row["id"]
        name = row.get("title") or bid
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        walk_grid = row.get("walkGrid")
        door = row.get("door")
        kit_rows: list[dict[str, list[int]]] = []
        tags = list(dict.fromkeys([
            "building",
            "building-gen",
            str(row.get("theme", "")),
            str(row.get("group", "")).lower(),
            str(row.get("archetype", "")),
        ]))
        tags = [t for t in tags if t]

        for y in range(h):
            row_lower: list[int] = []
            row_upper: list[int] = []
            for x in range(w):
                cell = im.crop((x * TILE_SIZE, y * TILE_SIZE, (x + 1) * TILE_SIZE, (y + 1) * TILE_SIZE))
                if not np.asarray(cell)[:, :, 3].any():
                    row_lower.append(-1)
                    row_upper.append(-1)
                    continue
                tid = next_tid
                next_tid += 1
                sx, sy = (tid % tpr) * TILE_SIZE, (tid // tpr) * TILE_SIZE
                sheet.paste(cell, (sx, sy))

                kind = _cell_walk_kind(walk_grid, x, y, h)
                if kind == "door":
                    prio, pass_flag, passage, home = "lower", PASS, "walkable", "upper"
                    cell_tags = tags + ["door"]
                elif kind == "blocked":
                    prio, pass_flag, passage, home = "lower", SOLID, "blocked", "upper"
                    cell_tags = tags
                else:
                    prio, pass_flag, passage, home = "upper", PASS, "overhead", "upper"
                    cell_tags = tags

                passability.append(dict(pass_flag))
                priority.append(prio)
                terrain.append(0)
                tile_meta.append({
                    "label": f"{name} ({x + 1},{y + 1})",
                    "description": f"Part of building kit {bid}. Stamp as a whole kit.",
                    "role": "building",
                    "passage": passage,
                    "defaultLayer": home,
                    "tags": cell_tags[:12],
                    "source": "authored",
                    "confidence": "high",
                })
                row_lower.append(-1)
                row_upper.append(tid)
            kit_rows.append({"tiles": row_lower, "upperTiles": row_upper})

        anchor_dx = int(door[0]) if isinstance(door, (list, tuple)) and len(door) >= 2 else (w // 2)
        anchor_dy = int(door[1]) if isinstance(door, (list, tuple)) and len(door) >= 2 else (h - 1)
        structure_kits.append({
            "id": f"bg-{bid}",
            "kind": "section",
            "name": name,
            "width": w,
            "height": h,
            "tileSize": TILE_SIZE,
            "rows": kit_rows,
            "learnedFrom": "pack-preset",
            "ai": {
                "description": f"{name} — {row.get('tag', '')}".strip(" —"),
                "placementRules": "Place on flat outdoor ground with walkable tile directly south of the entrance door.",
                "tags": tags[:12],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": anchor_dx, "dy": anchor_dy},
            },
        })

    actual_rows = max(1, math.ceil(next_tid / tpr))
    sheet = sheet.crop((0, 0, tpr * TILE_SIZE, actual_rows * TILE_SIZE))

    out = Path(out_dir).resolve()
    blobs_dir = out / "blobs"
    blobs_dir.mkdir(parents=True, exist_ok=True)

    sheet_tmp = out / "_sheet.png"
    sheet.save(sheet_tmp, format="PNG")
    sheet_bytes = sheet_tmp.read_bytes()
    sheet_tmp.unlink()
    sheet_sha = _sha256_bytes(sheet_bytes)
    (blobs_dir / f"{sheet_sha}.png").write_bytes(sheet_bytes)

    # Preview: build a compact contact sheet preview (capped at 16 buildings so preview stays crisp and lightweight)
    preview_items = [
        (dict(r, num=r.get("num") or i), combine.build_64.mount_backdrop(im, kind=r.get("backdrop", "grass"), pad=6))
        for i, (r, im) in enumerate(loaded[:16], start=1)
    ]
    prev_tmp = out / "_preview.png"
    combine.build_64.save_grid_sheet(preview_items, cols=min(4, max(1, len(preview_items))), out_path=prev_tmp, scale=2)
    prev_bytes = prev_tmp.read_bytes()
    prev_tmp.unlink()
    prev_sha = _sha256_bytes(prev_bytes)
    (blobs_dir / f"{prev_sha}.png").write_bytes(prev_bytes)

    eff_id = (pack_id or out.name or "building-gen-pack").replace(" ", "-").lower()
    eff_title = (title or f"building-gen ({len(loaded)} buildings)")[:80]
    asset_id = f"tex_{eff_id}"
    tileset_id = f"ts_{eff_id}"
    themes_present = sorted({r["theme"] for r, _ in loaded})
    groups_present = sorted({str(r["group"]).lower() for r, _ in loaded})

    blobs_list = [{"sha256": sheet_sha, "mime": "image/png", "bytes": len(sheet_bytes)}]
    if prev_sha != sheet_sha:
        blobs_list.append({"sha256": prev_sha, "mime": "image/png", "bytes": len(prev_bytes)})

    manifest: dict[str, Any] = {
        "schema": STORE_PACK_SCHEMA,
        "title": eff_title,
        "summary": f"{len(loaded)} modular 3/4 buildings assembled via building-gen ({', '.join(themes_present)})"[:160],
        "description": (
            f"Compiled from {len(loaded)} verified building-gen blueprints "
            f"across themes ({', '.join(themes_present)}) and groups ({', '.join(groups_present)}). "
            f"All sprites pass 16px grid, binary alpha, palette lock, zero #000000, and assemble.py gates A1-A16."
        )[:8000],
        "tags": (["building-gen", "buildings", "3/4", "oprn-atlas"] + themes_present + groups_present)[:12],
        "kind": "tileset",
        "license": "CC0",
        "aiGenerated": True,
        "credits": "OpenRPGMaker building-gen (locked palette modular kit assembler)",
        "content": {
            "assets": {
                asset_id: {
                    "id": asset_id,
                    "name": f"{eff_id}.png",
                    "kind": "tileset",
                    "blob": sheet_sha,
                    "mime": "image/png",
                    "meta": {
                        "width": sheet.width,
                        "height": sheet.height,
                        "tileSize": TILE_SIZE,
                        "tilesPerRow": tpr,
                        "frameCount": next_tid,
                    },
                    "generation": {
                        "method": "modular-kit-assembly",
                        "engine": "building-gen/1",
                        "themes": themes_present,
                    },
                }
            },
            "tilesets": {
                tileset_id: {
                    "id": tileset_id,
                    "name": eff_title,
                    "image": {"type": "uploaded", "id": asset_id},
                    "kind": "custom",
                    "tileSize": TILE_SIZE,
                    "tilesPerRow": tpr,
                    "count": next_tid,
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

    manifest_path = out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "outDir": str(out),
        "manifestPath": str(manifest_path),
        "packId": eff_id,
        "buildings": len(loaded),
        "tiles": next_tid,
        "sheetSize": [sheet.width, sheet.height],
        "sheetSha256": sheet_sha,
        "previewSha256": prev_sha,
    }
