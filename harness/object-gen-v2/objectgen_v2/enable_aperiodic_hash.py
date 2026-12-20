"""
Track C: Promote edge-verified standalone interior autotile pools (`2 <= unique <= 6`)
across all bundled world tilesets from strict 4×4 periodic `grid` mode to aperiodic
`interiorMode: "hash"` (`cellHash(x, y) % int0.length`).

Safety rule:
- Phase-locked 16-unique 64×64 murals (`unique > 6`) are NEVER changed (stay `"grid"`).
- Every `2 <= unique <= 6` pool is checked directly against its chipset PNG for pairwise
  L-R and T-B border continuity (`cross_diff - self_diff <= 14.0`). Only edge-verified
  pools receive `"interiorMode": "hash"`.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

from . import bake_world_terrain_packs as bwtp

REPO_ROOT = Path(__file__).resolve().parents[3]
MAX_EDGE_DELTA = 14.0


def collect_world_tilesets() -> list[tuple[str, Path, Path]]:
    worlds = next(v for v in vars(bwtp).values() if isinstance(v, dict) and "atlas-biome-interior" in v)
    pairs: list[tuple[str, Path, Path]] = []
    seen: set[str] = set()
    for slug, spec in worlds.items():
        tj = spec["tilesetJson"]
        if tj in seen:
            continue
        seen.add(tj)
        pairs.append((slug, REPO_ROOT / tj, REPO_ROOT / spec["sheetPng"]))
    for slug, tj, png in [
        ("modern-city", "src/assets/modernCityTileset.json", "public/assets/modern-city/modern-city-chipset.png"),
        ("jp-city", "src/assets/jpCityTileset.json", "public/assets/jp-city/jp-city-chipset.png"),
    ]:
        if tj not in seen:
            seen.add(tj)
            pairs.append((slug, REPO_ROOT / tj, REPO_ROOT / png))
    return pairs


def tile_edges(px, tid: int, cols: int, iw: int, ih: int):
    tx = (tid % cols) * 16
    ty = (tid // cols) * 16
    if tx + 16 > iw or ty + 16 > ih:
        return None
    return (
        [px[tx + i, ty][:3] for i in range(16)],
        [px[tx + i, ty + 15][:3] for i in range(16)],
        [px[tx, ty + i][:3] for i in range(16)],
        [px[tx + 15, ty + i][:3] for i in range(16)],
    )


def avg_diff(a, b) -> float:
    return sum(abs(a[i][c] - b[i][c]) for i in range(16) for c in range(3)) / (16 * 3)


def run() -> dict:
    summary: dict[str, dict] = {}
    total_promoted = 0
    total_skipped = 0

    for slug, ts_path, png_path in collect_world_tilesets():
        if not ts_path.is_file() or not png_path.is_file():
            continue
        raw = ts_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        im = Image.open(png_path).convert("RGBA")
        px = im.load()
        iw, ih = im.size
        cols = int(data["tilesPerRow"])

        promoted = 0
        skipped: list[str] = []
        changed = False

        for g in data.get("autotileGroups", []):
            iv = g.get("interiorVariants")
            if not iv or not iv[0]:
                continue
            uniq = sorted(set(iv[0]))
            if not (2 <= len(uniq) <= 6):
                continue
            edges = [tile_edges(px, t, cols, iw, ih) for t in uniq]
            if any(e is None for e in edges):
                skipped.append(g["id"])
                continue
            self_lr = max(avg_diff(e[3], e[2]) for e in edges)
            cross_lr = max(avg_diff(edges[i][3], edges[j][2]) for i in range(len(edges)) for j in range(len(edges)))
            self_tb = max(avg_diff(e[1], e[0]) for e in edges)
            cross_tb = max(avg_diff(edges[i][1], edges[j][0]) for i in range(len(edges)) for j in range(len(edges)))
            delta = max(cross_lr - self_lr, cross_tb - self_tb)
            if delta <= MAX_EDGE_DELTA:
                if g.get("interiorMode") != "hash":
                    g["interiorMode"] = "hash"
                    changed = True
                promoted += 1
            else:
                skipped.append(f"{g['id']}(delta={delta:.1f})")

        if changed:
            # Preserve compact formatting if original file was single-line minified JSON
            if "\n" not in raw.strip():
                ts_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            else:
                ts_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        summary[slug] = {"promoted": promoted, "skipped": skipped}
        total_promoted += promoted
        total_skipped += len(skipped)

    return {"worlds": len(summary), "totalPromoted": total_promoted, "totalSkipped": total_skipped, "perWorld": summary}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
