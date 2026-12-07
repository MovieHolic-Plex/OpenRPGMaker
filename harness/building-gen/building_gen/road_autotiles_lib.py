"""Backward-compatible shim — canonical implementation lives in `objectgen_v2.terrain_packs`."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_OGV2_ROOT = Path(__file__).resolve().parents[2] / "object-gen-v2"
if str(_OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(_OGV2_ROOT))

from objectgen_v2.terrain_packs import (  # noqa: E402, F401
    CANON_MASKS,
    INTERIOR_4X4_PATTERN,
    ROAD_AUTOTILE_SPECS,
    build_road_autotile_tiles,
    build_terrain_pack,
    canon_mask,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
    write_road_autotile_folder as _write_road_autotile_folder,
)

from .modern2000_lib import GLOBAL2000_ROOT  # noqa: E402

ROAD_AUTOTILES_ROOT = GLOBAL2000_ROOT / "road_autotiles"


def write_road_autotile_folder(spec: dict[str, Any], out_root: Path | None = None) -> Path:
    return _write_road_autotile_folder(spec, out_root or ROAD_AUTOTILES_ROOT)


def render_autotile_vqa_sheet(slug: str, out_png: Path, src_root: Path | None = None) -> Path:
    return render_terrain_qa_sheet((src_root or ROAD_AUTOTILES_ROOT) / slug, out_png, topology="47-blob")


def build_all_road_autotiles(vqa_dir: Path | None = None) -> dict[str, Any]:
    return build_terrain_pack("roads", out_root=ROAD_AUTOTILES_ROOT, vqa_dir=vqa_dir)
