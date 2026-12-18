"""True 2-Layer RPG-Maker Style Combinatorial Building Generator (v3 — Post Carbon VQA).

Upgrades from Carbon Adversarial VQA Round 1:
1. 21-Window Modular Catalog (tc / sl / ruin / tower / common) with Split-Post Twin Windows
   (`tc_win_twin_post_*`) preserving 2F half-timber structural posts, 1px wall drop shadows,
   zero neon cyan, and class-matched noble limestone (`sl_win_*`) vs timber (`tc_win_*`) sets.
2. True 3/4 Top-Down Animated Doors (fixed hinge height, rising free bottom, 0px top closed gap,
   widened 18-22px cavities for 24x32 hero, weathered ruin doors, detached wall lantern addon).
3. Dedicated Watchtower Bases: `tc_tower_base_cavity_4x3` / `tc_tower_base_slit_4x3` (square)
   vs `sl_tower_base_cylinder_cavity_4x3` / `sl_tower_base_cylinder_slit_4x3` (50px curved
   limestone cylinder), framed main-wall joints, and 2px AO cast shadow on forward projection.
4. Symmetric `even_2w` window layout (zero right-edge dead gap), level `tc_skybridge_level_4x6`
   connecting 2F-to-2F on a unified ground baseline, and `prop_addon` checked by
   `C_NO_OPENING_OVERLAP`.
"""
from __future__ import annotations

import dataclasses
import hashlib
import itertools
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .assemble import _expand_macro
from .palette import TILE_SIZE


@dataclasses.dataclass(frozen=True)
class DoorEventSpec:
    x: int
    y: int
    w: int
    h: int
    cavity_part: str
    door_strip: str
    door_closed_part: str
    frames: int = 4


@dataclasses.dataclass(frozen=True)
class BuildingRecipe:
    id: str
    name: str
    style: str
    archetype: str
    mood: str
    width: int
    height: int
    stamps: tuple[dict[str, Any], ...]
    door_events: tuple[DoorEventSpec, ...]
    door: dict[str, int]
    tags: tuple[str, ...]
    params: dict[str, Any]


@dataclasses.dataclass
class CompiledLayeredBuilding:
    recipe: BuildingRecipe
    rows: list[dict[str, list[int]]]
    lower_only_cells: int
    upper_only_cells: int
    dual_layer_cells: int
    fallback_composite_cells: int
    cavity_image: Image.Image
    closed_door_image: Image.Image
    lower_image: Image.Image
    upper_image: Image.Image
    pixel_diff_vs_flat: int


class LayeredTileAtlas:
    """Deduplicating 16x16 tile interner preserving lower/upper layer separation."""

    def __init__(self) -> None:
        self._index: dict[tuple[bytes, str], int] = {}
        self.tiles: list[Image.Image] = []
        self.layers: list[str] = []
        self.sources: list[str] = []
        self.composite_count: int = 0

    def intern(self, cell_im: Image.Image, layer: str, source_tag: str, is_composite: bool = False) -> int:
        raw = cell_im.convert("RGBA").tobytes()
        key = (raw, layer)
        existing = self._index.get(key)
        if existing is not None:
            return existing
        tid = len(self.tiles)
        self._index[key] = tid
        self.tiles.append(cell_im.convert("RGBA"))
        self.layers.append(layer)
        self.sources.append(source_tag)
        if is_composite:
            self.composite_count += 1
        return tid

    @property
    def total_tiles(self) -> int:
        return len(self.tiles)


OVERLAY_ONLY_ROLES = frozenset({
    "window",
    "door_cavity",
    "crown",
    "chimney_topdown",
    "skybridge",
    "porch_column",
    "prop_addon",
    "ao_shadow",
})

# All v3 modular parts in tiledata/beodeul-city/bgen-v1/parts_v2/
V2_EXTRA_PARTS: dict[str, dict[str, Any]] = {
    # 21 Modular Windows
    "tc_win_casement_lit_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_casement_lit_2w.png"},
    "tc_win_flowerbox_lit_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_flowerbox_lit_2w.png"},
    "tc_win_flowerbox_day_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_flowerbox_day_2w.png"},
    "tc_win_twin_post_lit_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_twin_post_lit_2w.png"},
    "tc_win_twin_post_day_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_twin_post_day_2w.png"},
    "tc_win_ajar_laundry_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_ajar_laundry_2w.png"},
    "tc_win_shutter_louver_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_shutter_louver_2w.png"},
    "tc_win_oriel_bay_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_oriel_bay_2w.png"},
    "tc_win_shop_awning_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_shop_awning_2w.png"},
    "tc_win_leaded_tavern_2w": {"role": "window", "w": 2, "h": 2, "file": "tc_win_leaded_tavern_2w.png"},
    "tc_win_casement_day_1w": {"role": "window", "w": 1, "h": 2, "file": "tc_win_casement_day_1w.png"},
    "tc_win_casement_lit_1w": {"role": "window", "w": 1, "h": 2, "file": "tc_win_casement_lit_1w.png"},
    "sl_win_ashlar_day_2w": {"role": "window", "w": 2, "h": 2, "file": "sl_win_ashlar_day_2w.png"},
    "sl_win_ashlar_lit_2w": {"role": "window", "w": 2, "h": 2, "file": "sl_win_ashlar_lit_2w.png"},
    "sl_win_lancet_pair_2w": {"role": "window", "w": 2, "h": 2, "file": "sl_win_lancet_pair_2w.png"},
    "sl_win_balustrade_1w": {"role": "window", "w": 1, "h": 2, "file": "sl_win_balustrade_1w.png"},
    "ruin_win_cracked_2w": {"role": "window", "w": 2, "h": 2, "file": "ruin_win_cracked_2w.png"},
    "ruin_win_boarded_2w": {"role": "window", "w": 2, "h": 2, "file": "ruin_win_boarded_2w.png"},
    "ruin_win_cracked_1w": {"role": "window", "w": 1, "h": 2, "file": "ruin_win_cracked_1w.png"},
    "tw_win_arrow_slit_1w": {"role": "window", "w": 1, "h": 2, "file": "tw_win_arrow_slit_1w.png"},
    "common_win_oculus_1w": {"role": "window", "w": 1, "h": 2, "file": "common_win_oculus_1w.png"},
    # Doorway Cavities + Separate Door Frame 0 Sprites + Lantern Addons
    "cavity_single_1x2": {"role": "door_cavity", "w": 1, "h": 2, "file": "cavity_single_1x2.png"},
    "cavity_arch_2x2": {"role": "door_cavity", "w": 2, "h": 2, "file": "cavity_arch_2x2.png"},
    "cavity_double_2x2": {"role": "door_cavity", "w": 2, "h": 2, "file": "cavity_double_2x2.png"},
    "door_oak_single_f0": {"role": "door_sprite", "w": 1, "h": 2, "file": "door_oak_single_f0.png"},
    "door_arch_iron_f0": {"role": "door_sprite", "w": 2, "h": 2, "file": "door_arch_iron_f0.png"},
    "door_tavern_double_f0": {"role": "door_sprite", "w": 2, "h": 2, "file": "door_tavern_double_f0.png"},
    "door_arch_weathered_f0": {"role": "door_sprite", "w": 2, "h": 2, "file": "door_arch_weathered_f0.png"},
    "addon_lantern_lit": {"role": "prop_addon", "w": 1, "h": 2, "file": "addon_lantern_lit.png"},
    "addon_lantern_off": {"role": "prop_addon", "w": 1, "h": 2, "file": "addon_lantern_off.png"},
    # Dedicated Watchtower Bases + Level Skybridge + AO Seams
    "tc_tower_base_cavity_4x3": {"role": "tower_base", "w": 4, "h": 3, "file": "tc_tower_base_cavity_4x3.png"},
    "tc_tower_base_slit_4x3": {"role": "tower_base", "w": 4, "h": 3, "file": "tc_tower_base_slit_4x3.png"},
    "sl_tower_base_cylinder_cavity_4x3": {"role": "tower_base", "w": 4, "h": 3, "file": "sl_tower_base_cylinder_cavity_4x3.png"},
    "sl_tower_base_cylinder_slit_4x3": {"role": "tower_base", "w": 4, "h": 3, "file": "sl_tower_base_cylinder_slit_4x3.png"},
    "tc_skybridge_level_4x6": {"role": "skybridge", "w": 4, "h": 6, "file": "tc_skybridge_level_4x6.png"},
    "ao_seam_left_1x6": {"role": "ao_shadow", "w": 1, "h": 6, "file": "ao_seam_left_1x6.png"},
    "ao_seam_right_1x6": {"role": "ao_shadow", "w": 1, "h": 6, "file": "ao_seam_right_1x6.png"},
}


class LayeredBuildingCompiler:
    """Compiles stamp recipes into 2-layer structureKit rows + separate door events."""

    def __init__(self, kit_path: Path) -> None:
        self.kit_path = kit_path
        self.spec = json.loads(kit_path.read_text(encoding="utf-8"))
        self.parts_dir = kit_path.parent / self.spec.get("partsDir", "parts")
        self.parts_v2_dir = kit_path.parent / "parts_v2"
        self.part_defs: dict[str, dict[str, Any]] = {}
        self.part_images: dict[str, Image.Image] = {}
        self.part_cells: dict[str, list[list[tuple[Image.Image, bool] | None]]] = {}

        for p in self.spec.get("parts", []):
            self._register_part(str(p["id"]), p, self.parts_dir / p["file"])

        if self.parts_v2_dir.is_dir():
            for pid, pdef in V2_EXTRA_PARTS.items():
                fp = self.parts_v2_dir / pdef["file"]
                if fp.is_file():
                    self._register_part(pid, {"id": pid, **pdef}, fp)

    def _register_part(self, pid: str, pdef: dict[str, Any], fp: Path) -> None:
        if not fp.is_file():
            return
        im = Image.open(fp).convert("RGBA")
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        self.part_defs[pid] = pdef
        self.part_images[pid] = im
        arr = np.asarray(im)
        grid: list[list[tuple[Image.Image, bool] | None]] = []
        for ry in range(h):
            row: list[tuple[Image.Image, bool] | None] = []
            for rx in range(w):
                sub = arr[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE]
                if not sub[:, :, 3].any():
                    row.append(None)
                else:
                    opaque = bool((sub[:, :, 3] == 255).all())
                    cell_im = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    row.append((cell_im, opaque))
            grid.append(row)
        self.part_cells[pid] = grid

    def load_door_strip(self, strip_name: str) -> Image.Image:
        return Image.open(self.parts_v2_dir / f"{strip_name}.png").convert("RGBA")

    def verify_no_opening_overlap(self, recipe: BuildingRecipe) -> list[str]:
        """Hard gate C_NO_OPENING_OVERLAP: windows, doorway cavities, arcades, and props must never overlap."""
        expanded: list[dict[str, Any]] = []
        for op in recipe.stamps:
            expanded.extend(_expand_macro(op))

        opening_roles = {"window", "door_cavity", "arcade_bay", "piloti_bay", "prop_addon"}
        boxes: list[tuple[str, str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            pdef = self.part_defs.get(pid)
            if not pdef:
                continue
            role = str(pdef.get("role", ""))
            if role in opening_roles:
                sx, sy = int(st["x"]), int(st["y"])
                pw, ph = int(pdef.get("w", 1)), int(pdef.get("h", 1))
                boxes.append((pid, role, sx, sy, sx + pw, sy + ph))

        errs: list[str] = []
        for i in range(len(boxes)):
            pid1, _r1, x1a, y1a, x1b, y1b = boxes[i]
            for j in range(i + 1, len(boxes)):
                pid2, _r2, x2a, y2a, x2b, y2b = boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    errs.append(f"{recipe.id}: overlap {pid1}({x1a},{y1a}-{x1b},{y1b}) vs {pid2}({x2a},{y2a}-{x2b},{y2b})")
        return errs

    def compile_recipe(
        self,
        recipe: BuildingRecipe,
        atlas: LayeredTileAtlas,
        *,
        render_images: bool = False,
        check_openings: bool = True,
    ) -> CompiledLayeredBuilding:
        if check_openings:
            errs = self.verify_no_opening_overlap(recipe)
            if errs:
                raise ValueError("; ".join(errs))

        tw, th = recipe.width, recipe.height
        stacks: list[list[list[tuple[str, str, Image.Image, bool]]]] = [
            [[] for _ in range(tw)] for _ in range(th)
        ]

        expanded: list[dict[str, Any]] = []
        for op in recipe.stamps:
            expanded.extend(_expand_macro(op))

        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            cells = self.part_cells.get(pid)
            if cells is None:
                raise KeyError(f"Unknown part '{pid}' in recipe '{recipe.id}'")
            role = str(self.part_defs[pid].get("role", "prop_addon"))
            ph = len(cells)
            pw = len(cells[0]) if ph else 0
            for dy in range(ph):
                gy = sy + dy
                if not (0 <= gy < th):
                    continue
                for dx in range(pw):
                    gx = sx + dx
                    if not (0 <= gx < tw):
                        continue
                    cell_entry = cells[dy][dx]
                    if cell_entry is not None:
                        cell_im, opaque = cell_entry
                        stacks[gy][gx].append((pid, role, cell_im, opaque))

        rows: list[dict[str, list[int]]] = []
        lower_only = 0
        upper_only = 0
        dual_layer = 0
        fallback_comp = 0

        lower_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))
        upper_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))
        flat_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))

        for gy in range(th):
            lo_row = [-1] * tw
            up_row = [-1] * tw
            for gx in range(tw):
                stack = stacks[gy][gx]
                if not stack:
                    continue

                if render_images:
                    fcell = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                    for _pid, _role, cim, _op in stack:
                        fcell.alpha_composite(cim)
                    flat_im.paste(fcell, (gx * TILE_SIZE, gy * TILE_SIZE))

                top_opaque_idx = -1
                for idx, (_pid, _role, _cim, is_op) in enumerate(stack):
                    if is_op:
                        top_opaque_idx = idx

                if top_opaque_idx >= 0:
                    base_pid, base_role, base_im, _ = stack[top_opaque_idx]
                    above = stack[top_opaque_idx + 1 :]
                    if not above:
                        if base_role in OVERLAY_ONLY_ROLES:
                            up_tid = atlas.intern(base_im, "upper", base_pid)
                            up_row[gx] = up_tid
                            upper_only += 1
                            if render_images:
                                upper_im.paste(base_im, (gx * TILE_SIZE, gy * TILE_SIZE))
                        else:
                            lo_tid = atlas.intern(base_im, "lower", base_pid)
                            lo_row[gx] = lo_tid
                            lower_only += 1
                            if render_images:
                                lower_im.paste(base_im, (gx * TILE_SIZE, gy * TILE_SIZE))
                    else:
                        lo_tid = atlas.intern(base_im, "lower", base_pid)
                        lo_row[gx] = lo_tid
                        if len(above) == 1:
                            ov_pid, _ov_role, ov_im, _ = above[0]
                            up_tid = atlas.intern(ov_im, "upper", ov_pid)
                            up_row[gx] = up_tid
                            dual_layer += 1
                            if render_images:
                                lower_im.paste(base_im, (gx * TILE_SIZE, gy * TILE_SIZE))
                                upper_im.paste(ov_im, (gx * TILE_SIZE, gy * TILE_SIZE))
                        else:
                            comp_ov = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                            names = []
                            for ov_pid, _ov_role, ov_im, _ in above:
                                comp_ov.alpha_composite(ov_im)
                                names.append(ov_pid)
                            up_tid = atlas.intern(comp_ov, "upper", "+".join(names), is_composite=True)
                            up_row[gx] = up_tid
                            dual_layer += 1
                            fallback_comp += 1
                            if render_images:
                                lower_im.paste(base_im, (gx * TILE_SIZE, gy * TILE_SIZE))
                                upper_im.paste(comp_ov, (gx * TILE_SIZE, gy * TILE_SIZE))
                else:
                    if len(stack) == 1:
                        pid, _role, cim, _ = stack[0]
                        up_tid = atlas.intern(cim, "upper", pid)
                        up_row[gx] = up_tid
                        upper_only += 1
                        if render_images:
                            upper_im.paste(cim, (gx * TILE_SIZE, gy * TILE_SIZE))
                    else:
                        comp = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                        names = []
                        for pid, _role, cim, _ in stack:
                            comp.alpha_composite(cim)
                            names.append(pid)
                        up_tid = atlas.intern(comp, "upper", "+".join(names), is_composite=True)
                        up_row[gx] = up_tid
                        upper_only += 1
                        fallback_comp += 1
                        if render_images:
                            upper_im.paste(comp, (gx * TILE_SIZE, gy * TILE_SIZE))

            rows.append({"tiles": lo_row, "upperTiles": up_row})

        cavity_im = Image.new("RGBA", (1, 1))
        closed_im = Image.new("RGBA", (1, 1))
        pixel_diff = 0
        if render_images:
            cavity_im = lower_im.copy()
            cavity_im.alpha_composite(upper_im)
            diff = np.abs(np.asarray(cavity_im, dtype=np.int16) - np.asarray(flat_im, dtype=np.int16))
            pixel_diff = int((diff.sum(axis=2) > 0).sum())

            closed_im = cavity_im.copy()
            for dev in recipe.door_events:
                d_im = self.part_images.get(dev.door_closed_part)
                if d_im is not None:
                    closed_im.alpha_composite(d_im, (dev.x * TILE_SIZE, dev.y * TILE_SIZE))

        return CompiledLayeredBuilding(
            recipe=recipe,
            rows=rows,
            lower_only_cells=lower_only,
            upper_only_cells=upper_only,
            dual_layer_cells=dual_layer,
            fallback_composite_cells=fallback_comp,
            cavity_image=cavity_im,
            closed_door_image=closed_im,
            lower_image=lower_im,
            upper_image=upper_im,
            pixel_diff_vs_flat=pixel_diff,
        )


# =============================================================================
# CLASS-MATCHED WINDOW MOODS (21 Modular Windows — Timber Split-Post + Noble Ashlar!)
# =============================================================================

# For tc / sl_tc (half-timber 2F -> split-post twin windows keep 2F structural post intact!)
TC_WINDOW_MOODS: dict[str, dict[str, str]] = {
    "cozy_lit":         {"label": "불 켜진 온기",   "w2_2f": "tc_win_twin_post_lit_2w",  "w2_1f": "tc_win_flowerbox_lit_2w", "w1": "tc_win_casement_lit_1w"},
    "oriel_guild":      {"label": "상인 돌출퇴창",  "w2_2f": "tc_win_oriel_bay_2w",      "w2_1f": "tc_win_shop_awning_2w",   "w1": "tc_win_casement_lit_1w"},
    "tavern_warm":      {"label": "주점 납유리창",  "w2_2f": "tc_win_casement_lit_2w",   "w2_1f": "tc_win_leaded_tavern_2w", "w1": "tc_win_casement_lit_1w"},
    "daytime_dark":     {"label": "불 꺼진 낮·빈집","w2_2f": "tc_win_twin_post_day_2w",  "w2_1f": "tc_win_casement_day_1w",  "w1": "tc_win_casement_day_1w"},
    "harbour_ajar":     {"label": "항구 반열림창",  "w2_2f": "tc_win_ajar_laundry_2w",   "w2_1f": "tc_win_flowerbox_day_2w", "w1": "tc_win_casement_day_1w"},
    "shuttered":        {"label": "덧창 완폐",      "w2_2f": "tc_win_shutter_louver_2w", "w2_1f": "tc_win_shutter_louver_2w","w1": "tc_win_casement_day_1w"},
    "abandoned_broken": {"label": "유리 깨진 폐가", "w2_2f": "ruin_win_cracked_2w",      "w2_1f": "ruin_win_cracked_2w",     "w1": "ruin_win_cracked_1w"},
    "boarded_ruin":     {"label": "판자 못질 폐가", "w2_2f": "ruin_win_boarded_2w",      "w2_1f": "ruin_win_boarded_2w",     "w1": "ruin_win_cracked_1w"},
}

# For sl / tc_sl (cream limestone ashlar -> noble stone-molded windows!)
SL_WINDOW_MOODS: dict[str, dict[str, str]] = {
    "cozy_lit":         {"label": "귀족 점등관",    "w2_2f": "sl_win_ashlar_lit_2w",     "w2_1f": "sl_win_ashlar_lit_2w",    "w1": "sl_win_balustrade_1w"},
    "daytime_dark":     {"label": "귀족 주간석조",  "w2_2f": "sl_win_ashlar_day_2w",     "w2_1f": "sl_win_ashlar_day_2w",    "w1": "sl_win_balustrade_1w"},
    "gothic_lancet":    {"label": "고딕 랜싯창",    "w2_2f": "sl_win_lancet_pair_2w",    "w2_1f": "sl_win_ashlar_day_2w",    "w1": "sl_win_balustrade_1w"},
    "shuttered":        {"label": "귀족 덧창닫힘",  "w2_2f": "tc_win_shutter_louver_2w", "w2_1f": "sl_win_ashlar_day_2w",    "w1": "sl_win_balustrade_1w"},
    "abandoned_broken": {"label": "폐허 석조관",    "w2_2f": "ruin_win_cracked_2w",      "w2_1f": "ruin_win_cracked_2w",     "w1": "ruin_win_cracked_1w"},
    "boarded_ruin":     {"label": "봉쇄 석조관",    "w2_2f": "ruin_win_boarded_2w",      "w2_1f": "ruin_win_boarded_2w",     "w1": "ruin_win_cracked_1w"},
}

REALISTIC_DOORS: list[tuple[str, str, str, str, int]] = [
    ("oak_1x2", "cavity_single_1x2", "door_oak_single_strip", "door_oak_single_f0", 1),
    ("arch_2x2", "cavity_arch_2x2", "door_arch_iron_strip", "door_arch_iron_f0", 2),
    ("tavern_2x2", "cavity_double_2x2", "door_tavern_double_strip", "door_tavern_double_f0", 2),
]

BEODEUL_STYLES: dict[str, dict[str, Any]] = {
    "tc": {
        "label": "테라코타 반목조",
        "moods": TC_WINDOW_MOODS,
        "roof": ("tc_roof_hip_l", ["tc_roof_hip_mA", "tc_roof_hip_mB"], "tc_roof_hip_r"),
        "gable": ("tc_gable_valley_4w", "tc_gable_slope_4w", "tc_gable_front_4w"),
        "wall2f": ("tc_wall_timber2f_l", ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "tc_wall_timber2f_r"),
        "wall1f": ("tc_wall_stone1f_l", ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "tc_wall_stone1f_r"),
        "band": ("tc_band_oak_l", ["tc_band_oak_m"], "tc_band_oak_r"),
        "arcades": [
            ("marketA", "tc_arcade_market_bayA", 4, 2),
            ("marketB", "tc_arcade_market_bayB", 4, 2),
            ("forge", "tc_arcade_forge_bay", 4, 2),
        ],
        "crown": ("tc_crown_belfry_cupola", 4, 3, -2),
        "chimney": ("tc_addon_chimney_pair", 2, 2, -1),
        "towers": [
            # (name, top, w, h_top, shaft_or_None, base_door, base_slit, h_base)
            ("pavilion", "tc_tower_pavilion_balcony", 4, 4, None, "tc_tower_base_cavity_4x3", "tc_tower_base_slit_4x3", 3),
        ],
        "skybridge": ("tc_skybridge_level_4x6", 4, 6),
        "addon": ("crane", "tc_addon_harbour_crane", 3, 3),
    },
    "sl": {
        "label": "청석·백회석 귀족",
        "moods": SL_WINDOW_MOODS,
        "roof": ("sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        "gable": ("sl_gable_valley_4w", "sl_gable_slope_4w", "sl_gable_front_4w"),
        "wall2f": ("sl_wall_ashlar_l", ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "sl_wall_ashlar_r"),
        "wall1f": ("sl_wall_plinth_l", ["sl_wall_plinth_m"], "sl_wall_plinth_r"),
        "band": ("sl_band_cornice_l", ["sl_band_cornice_m"], "sl_band_cornice_r"),
        "arcades": [],
        "crown": ("sl_crown_royal_dome", 4, 3, -1),
        "chimney": ("tc_addon_chimney_pair", 2, 2, -1),
        "towers": [
            # True 50px curved limestone cylinder bases + Gothic lancet limestone shaft (NO wooden shutters!)
            ("spire", "sl_tower_conical_spire", 4, 4, "sl_wall_cylinder_lancet_4w", "sl_tower_base_cylinder_cavity_4x3", "sl_tower_base_cylinder_slit_4x3", 3),
            ("battlement", "sl_tower_open_battlement", 4, 4, "sl_wall_cylinder_lancet_4w", "sl_tower_base_cylinder_cavity_4x3", "sl_tower_base_cylinder_slit_4x3", 3),
        ],
        "skybridge": None,
        "addon": None,
    },
    "tc_sl": {
        "label": "테라코타·석회암 하이브리드",
        "moods": SL_WINDOW_MOODS,
        "roof": ("tc_roof_hip_l", ["tc_roof_hip_mA", "tc_roof_hip_mB"], "tc_roof_hip_r"),
        "gable": ("tc_gable_valley_4w", "tc_gable_slope_4w", "tc_gable_front_4w"),
        "wall2f": ("sl_wall_ashlar_l", ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "sl_wall_ashlar_r"),
        "wall1f": ("tc_wall_stone1f_l", ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "tc_wall_stone1f_r"),
        "band": ("tc_band_oak_l", ["tc_band_oak_m"], "tc_band_oak_r"),
        "arcades": [
            ("marketA", "tc_arcade_market_bayA", 4, 2),
            ("marketB", "tc_arcade_market_bayB", 4, 2),
        ],
        "crown": ("tc_crown_belfry_cupola", 4, 3, -2),
        "chimney": ("tc_addon_chimney_pair", 2, 2, -1),
        "towers": [
            ("pavilion", "tc_tower_pavilion_balcony", 4, 4, None, "tc_tower_base_cavity_4x3", "tc_tower_base_slit_4x3", 3),
        ],
        "skybridge": ("tc_skybridge_level_4x6", 4, 6),
        "addon": None,
    },
    "sl_tc": {
        "label": "청기와·반목조 하이브리드",
        "moods": TC_WINDOW_MOODS,
        "roof": ("sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        "gable": ("sl_gable_valley_4w", "sl_gable_slope_4w", "sl_gable_front_4w"),
        "wall2f": ("tc_wall_timber2f_l", ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "tc_wall_timber2f_r"),
        "wall1f": ("sl_wall_plinth_l", ["sl_wall_plinth_m"], "sl_wall_plinth_r"),
        "band": ("sl_band_cornice_l", ["sl_band_cornice_m"], "sl_band_cornice_r"),
        "arcades": [
            ("marketA", "tc_arcade_market_bayA", 4, 2),
            ("forge", "tc_arcade_forge_bay", 4, 2),
        ],
        "crown": ("sl_crown_royal_dome", 4, 3, -1),
        "chimney": ("tc_addon_chimney_pair", 2, 2, -1),
        "towers": [
            ("spire", "sl_tower_conical_spire", 4, 4, "sl_wall_cylinder_shutter_4w", "sl_tower_base_cylinder_cavity_4x3", "sl_tower_base_cylinder_slit_4x3", 3),
        ],
        "skybridge": ("tc_skybridge_level_4x6", 4, 6),
        "addon": None,
    },
}


def _part_width(part_id: str) -> int:
    return int(V2_EXTRA_PARTS.get(part_id, {}).get("w", 2))


def _place_windows_symmetric(
    stamps: list[dict[str, Any]],
    x_start: int,
    width: int,
    y: int,
    w_primary: str,
    w_single: str,
    pattern: str,
    *,
    avoid_ranges: list[tuple[int, int]] | None = None,
) -> None:
    """Strictly symmetric window placement (ZERO right-edge dead gap on w=6, 8, 10, 12!)."""
    inner_l = x_start + 1
    inner_r = x_start + width - 1
    pw = _part_width(w_primary)

    def overlaps_any(wx: int, ww: int) -> bool:
        for a0, a1 in (avoid_ranges or ()):
            if not (wx + ww <= a0 or wx >= a1):
                return True
        return False

    avail = inner_r - inner_l
    if avail <= 0:
        return

    if pattern == "flank":
        # Symmetric outer pair (uses 2w if both fit cleanly, else 1w)
        if pw == 2 and avail >= 4 and not overlaps_any(inner_l, 2) and not overlaps_any(inner_r - 2, 2):
            stamps.append({"part": w_primary, "x": inner_l, "y": y})
            stamps.append({"part": w_primary, "x": inner_r - 2, "y": y})
        elif avail >= 2 and not overlaps_any(inner_l, 1) and not overlaps_any(inner_r - 1, 1):
            stamps.append({"part": w_single, "x": inner_l, "y": y})
            stamps.append({"part": w_single, "x": inner_r - 1, "y": y})
    elif pattern == "sym_2w":
        # Symmetric 2w distribution centered cleanly across ANY width (6, 8, 10, 12, 14)!
        if pw == 1:
            # Primary itself is 1w (e.g. daytime 1F): place symmetric flanking or evenly centered 1w
            _place_windows_symmetric(stamps, x_start, width, y, w_primary, w_single, "flank", avoid_ranges=avoid_ranges)
            return
        if avail < 2:
            return
        if avail <= 4:
            # w=6 (avail=4): center ONE 2w window at x_start + 2! (Zero asymmetric side gap!)
            cx = x_start + (width - 2) // 2
            if not overlaps_any(cx, 2):
                stamps.append({"part": w_primary, "x": cx, "y": y})
        elif avail == 6:
            # w=8 (avail=6): symmetric outer pair x=1..2 and x=5..6! (Exact vertical alignment over 1F!)
            for cx in (inner_l, inner_r - 2):
                if not overlaps_any(cx, 2):
                    stamps.append({"part": w_primary, "x": cx, "y": y})
        elif avail == 8:
            # w=10 (avail=8): symmetric triple x=1..2, x=4..5, x=7..8!
            for cx in (inner_l, x_start + (width - 2) // 2, inner_r - 2):
                if not overlaps_any(cx, 2):
                    stamps.append({"part": w_primary, "x": cx, "y": y})
        else:
            # w >= 12: place balanced count symmetrically centered inside [inner_l..inner_r]
            n = max(2, (avail + 1) // 3)
            span = n * 2 + (n - 1)
            if span > avail:
                n -= 1
                span = n * 2 + (n - 1)
            start_x = inner_l + (avail - span) // 2
            for k in range(n):
                cx = start_x + k * 3
                if not overlaps_any(cx, 2):
                    stamps.append({"part": w_primary, "x": cx, "y": y})
    elif pattern == "mixed":
        # Outer 2w pair + centered 1w (classic RPG Maker rhythm!)
        if pw == 2 and avail >= 6 and not overlaps_any(inner_l, 2) and not overlaps_any(inner_r - 2, 2):
            stamps.append({"part": w_primary, "x": inner_l, "y": y})
            stamps.append({"part": w_primary, "x": inner_r - 2, "y": y})
            mid = x_start + width // 2
            if avail % 2 == 0:
                if not overlaps_any(mid - 1, 1) and mid - 1 >= inner_l + 2:
                    stamps.append({"part": w_single, "x": mid - 1, "y": y})
                if not overlaps_any(mid, 1) and mid + 1 <= inner_r - 2:
                    stamps.append({"part": w_single, "x": mid, "y": y})
            elif not overlaps_any(mid, 1):
                stamps.append({"part": w_single, "x": mid, "y": y})
        else:
            _place_windows_symmetric(stamps, x_start, width, y, w_primary, w_single, "sym_2w", avoid_ranges=avoid_ranges)


def _door_closed_for_mood(door_spec: tuple[str, str, str, str, int], mood_id: str) -> str:
    d_id, _cav, _strip, d_f0, _dw = door_spec
    if mood_id in ("abandoned_broken", "boarded_ruin") and d_id == "arch_2x2":
        return "door_arch_weathered_f0"
    return d_f0


def _make_recipe_id(prefix: str, params: dict[str, Any]) -> str:
    raw = json.dumps(params, sort_keys=True, ensure_ascii=False)
    h = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:6]
    return f"{prefix}-{h}"


def generate_beodeul_recipes_v3(limit: int | None = None) -> list[BuildingRecipe]:
    """Enumerate v3 RPG-Maker modular buildings (all Carbon VQA Round 1 fixes applied)."""
    recipes: list[BuildingRecipe] = []

    for style_id, S in BEODEUL_STYLES.items():
        rl, rm, rr = S["roof"]
        w2l, w2m, w2r = S["wall2f"]
        w1l, w1m, w1r = S["wall1f"]
        bl, bm, br = S["band"]
        gv, gs, gf = S["gable"]
        arcades = S["arcades"]
        moods = S["moods"]

        # -----------------------------------------------------------------
        # ARCHETYPE 0: STANDALONE WATCHTOWER (독립 조립 망루 — Door or Arrow Slit!)
        # -----------------------------------------------------------------
        for tower_spec, has_door in itertools.product(S["towers"], [True, False]):
            t_name, t_top, tw_t, th_t, t_shaft, tb_door, tb_slit, th_b = tower_spec
            tb_part = tb_door if has_door else tb_slit
            total_h = th_t + (2 if t_shaft else 0) + th_b
            stamps: list[dict[str, Any]] = []
            if t_shaft:
                stamps.append({"part": tb_part, "x": 0, "y": th_t + 2})
                stamps.append({"part": t_shaft, "x": 0, "y": th_t})
                door_y = th_t + 3
            else:
                stamps.append({"part": tb_part, "x": 0, "y": th_t})
                door_y = th_t + 1
            stamps.append({"part": t_top, "x": 0, "y": 0})

            devs = (DoorEventSpec(x=1, y=door_y, w=2, h=2, cavity_part="cavity_arch_2x2", door_strip="door_arch_iron_strip", door_closed_part="door_arch_iron_f0"),) if has_door else ()
            params = {"style": style_id, "arch": "standalone_tower", "tower": t_name, "has_door": has_door}
            recipes.append(BuildingRecipe(
                id=_make_recipe_id(f"v3-{style_id}-tw", params),
                name=f"{S['label']} 독립 망루 ({tw_t}×{total_h} · {t_name})",
                style=style_id,
                archetype="standalone_tower",
                mood="daytime_dark",
                width=tw_t,
                height=total_h,
                stamps=tuple(stamps),
                door_events=devs,
                door={"dx": 1, "dy": total_h - 1, "w": 2, "h": 1},
                tags=("building-gen-v3", "layered-2l", "standalone-tower", style_id),
                params=params,
            ))

        # -----------------------------------------------------------------
        # ARCHETYPE 1: TOWNHOUSE (단독 민가·상가, w=6..12, 대칭 창문 + 2F 기둥보존!)
        # -----------------------------------------------------------------
        for w, stories, use_band, door_spec, mood_id, wpat, roof_top in itertools.product(
            [6, 8, 10, 12],
            [1, 2],
            [False, True],
            REALISTIC_DOORS,
            moods.keys(),
            ["sym_2w", "mixed", "flank"],
            ["none", "chimney_l", "chimney_r", "chimney_pair", "crown"],
        ):
            if stories == 1 and use_band:
                continue
            if roof_top in ("crown", "chimney_pair") and w < 8:
                continue
            d_id, cav_p, d_strip, _df0, dw = door_spec
            if (w - dw) % 2 != 0:
                continue
            M = moods[mood_id]

            top_pad = 2 if roof_top == "crown" and S["crown"][3] == -2 else (1 if roof_top != "none" else 0)
            y_roof = top_pad
            y_cur = y_roof + 3

            stamps = []
            if roof_top == "chimney_l":
                stamps.append({"part": S["chimney"][0], "x": 1, "y": y_roof - 1})
            elif roof_top == "chimney_r":
                stamps.append({"part": S["chimney"][0], "x": w - 3, "y": y_roof - 1})
            elif roof_top == "chimney_pair":
                stamps.append({"part": S["chimney"][0], "x": 1, "y": y_roof - 1})
                stamps.append({"part": S["chimney"][0], "x": w - 3, "y": y_roof - 1})

            stamps.append({"macro": "ridge_span", "x": 0, "y": y_roof, "w": w, "left": rl, "mids": rm, "right": rr})
            if roof_top == "crown":
                cp, cw, _ch, cdy = S["crown"]
                stamps.append({"part": cp, "x": (w - cw) // 2, "y": max(0, y_roof + cdy)})

            if stories == 2:
                y_2f = y_cur
                stamps.append({"macro": "wall_span", "x": 0, "y": y_2f, "w": w, "left": w2l, "mids": w2m, "right": w2r})
                _place_windows_symmetric(stamps, 0, w, y_2f, M["w2_2f"], M["w1"], wpat)
                y_cur += 2
                if use_band:
                    stamps.append({"macro": "band_span", "x": 0, "y": y_cur, "w": w, "left": bl, "mids": bm, "right": br})
                    y_cur += 1

            y_1f = y_cur
            stamps.append({"macro": "wall_span", "x": 0, "y": y_1f, "w": w, "left": w1l, "mids": w1m, "right": w1r})
            dx = (w - dw) // 2
            stamps.append({"part": cav_p, "x": dx, "y": y_1f})
            _place_windows_symmetric(stamps, 0, w, y_1f, M["w2_1f"], M["w1"], "flank", avoid_ranges=[(dx, dx + dw)])

            total_h = y_1f + 2
            dev = DoorEventSpec(x=dx, y=y_1f, w=dw, h=2, cavity_part=cav_p, door_strip=d_strip, door_closed_part=_door_closed_for_mood(door_spec, mood_id))
            params = {
                "style": style_id, "arch": "townhouse", "w": w, "stories": stories,
                "band": use_band, "door": d_id, "mood": mood_id, "wpat": wpat, "top": roof_top,
            }
            recipes.append(BuildingRecipe(
                id=_make_recipe_id(f"v3-{style_id}-th", params),
                name=f"{S['label']} {stories}층 {M['label']} ({w}×{total_h})",
                style=style_id,
                archetype="townhouse",
                mood=mood_id,
                width=w,
                height=total_h,
                stamps=tuple(stamps),
                door_events=(dev,),
                door={"dx": dx, "dy": total_h - 1, "w": dw, "h": 1},
                tags=("building-gen-v3", "layered-2l", style_id, "townhouse", mood_id),
                params=params,
            ))

        # -----------------------------------------------------------------
        # ARCHETYPE 2: PROJECTING TOWER KEEP (전방 +2칸 돌출 망루 · 마감 끝벽 + AO 그림자 · 총안창/문 선택!)
        # -----------------------------------------------------------------
        for main_w, tower_side, project_south, tower_spec, tower_ground, door_spec, mood_id, has_chimney in itertools.product(
            [8, 10],
            ["left", "right"],
            [1, 2],
            S["towers"],
            ["slit", "door"],  # Carbon fix: arrow-slit tower base avoids redundant double front doors!
            REALISTIC_DOORS,
            moods.keys(),
            [False, True],
        ):
            t_name, t_top, tw_t, th_t, t_shaft, tb_door, tb_slit, th_b = tower_spec
            d_id, cav_p, d_strip, _df0, dw = door_spec
            if dw != 2:
                continue  # keep main hall door centered cleanly on vis_w=8 (even!)
            M = moods[mood_id]

            # Overlap = 1 tile WITH framed end wall (`w2r`/`w1r` or `w2l`/`w1l`) kept intact so
            # the tower's 6-10px transparent side margin NEVER exposes raw cut-off masonry!
            overlap = 1
            total_w = main_w + tw_t - overlap
            t_total_h = th_t + (2 if t_shaft else 0) + th_b
            main_h = 8  # roof(3) + 2F(2) + band(1) + 1F(2)

            y_main_bot = max(main_h, t_total_h - project_south)
            y_main_top = y_main_bot - main_h
            y_tower_bot = y_main_bot + project_south
            y_tower_top = y_tower_bot - t_total_h
            total_h = y_tower_bot

            mx = tw_t - overlap if tower_side == "left" else 0
            tx = 0 if tower_side == "left" else main_w - overlap

            stamps = []
            if has_chimney and y_main_top >= 1:
                cx = mx + main_w - 3 if tower_side == "left" else mx + 1
                stamps.append({"part": S["chimney"][0], "x": cx, "y": y_main_top - 1})

            # 1) Main hall (FRAMED end walls preserved — zero unframed cut!)
            stamps.append({"macro": "ridge_span", "x": mx, "y": y_main_top, "w": main_w, "left": rl, "mids": rm, "right": rr})
            y_2f = y_main_top + 3
            stamps.append({"macro": "wall_span", "x": mx, "y": y_2f, "w": main_w, "left": w2l, "mids": w2m, "right": w2r})

            # Visible main facade span (excluding the 1 overlapped tile covered by projecting tower)
            vis_x0 = mx + (1 if tower_side == "left" else 0)
            vis_w = main_w - 1
            # For symmetric alignment over door on vis_w (7 or 9), center 2w door + symmetric flanking windows
            dx = vis_x0 + (vis_w - dw) // 2
            _place_windows_symmetric(stamps, vis_x0, vis_w, y_2f, M["w2_2f"], M["w1"], "flank")

            y_band = y_2f + 2
            stamps.append({"macro": "band_span", "x": mx, "y": y_band, "w": main_w, "left": bl, "mids": bm, "right": br})
            y_1f = y_band + 1
            stamps.append({"macro": "wall_span", "x": mx, "y": y_1f, "w": main_w, "left": w1l, "mids": w1m, "right": w1r})
            stamps.append({"part": cav_p, "x": dx, "y": y_1f})
            _place_windows_symmetric(stamps, vis_x0, vis_w, y_1f, M["w1"], M["w1"], "flank", avoid_ranges=[(dx, dx + dw)])

            # 2) Crisp 2px AO cast shadow hugging the exact tower wall contour inside the overlap column!
            if tower_side == "left":
                stamps.append({"part": "ao_seam_right_1x6", "x": tx + tw_t - 1, "y": y_main_top + 2})
            else:
                stamps.append({"part": "ao_seam_left_1x6", "x": tx, "y": y_main_top + 2})

            # 3) Forward-projecting Watchtower (drawn AFTER main hall -> true 3/4 painter's order!)
            tb_part = tb_door if tower_ground == "door" else tb_slit
            if t_shaft:
                stamps.append({"part": tb_part, "x": tx, "y": y_tower_top + th_t + 2})
                stamps.append({"part": t_shaft, "x": tx, "y": y_tower_top + th_t})
                t_door_y = y_tower_top + th_t + 3
            else:
                stamps.append({"part": tb_part, "x": tx, "y": y_tower_top + th_t})
                t_door_y = y_tower_top + th_t + 1
            stamps.append({"part": t_top, "x": tx, "y": y_tower_top})

            dev_main = DoorEventSpec(x=dx, y=y_1f, w=dw, h=2, cavity_part=cav_p, door_strip=d_strip, door_closed_part=_door_closed_for_mood(door_spec, mood_id))
            devs = (dev_main,)
            if tower_ground == "door":
                dev_t = DoorEventSpec(x=tx + 1, y=t_door_y, w=2, h=2, cavity_part="cavity_arch_2x2", door_strip="door_arch_iron_strip", door_closed_part="door_arch_iron_f0")
                devs = (dev_main, dev_t)

            params = {
                "style": style_id, "arch": "projecting_tower_keep", "mw": main_w, "tside": tower_side,
                "proj": project_south, "tower": t_name, "tg": tower_ground, "door": d_id, "mood": mood_id, "chim": has_chimney,
            }
            recipes.append(BuildingRecipe(
                id=_make_recipe_id(f"v3-{style_id}-ptk", params),
                name=f"{S['label']} 전방돌출 망루관 (+{project_south}칸 · {M['label']})",
                style=style_id,
                archetype="projecting_tower_keep",
                mood=mood_id,
                width=total_w,
                height=total_h,
                stamps=tuple(stamps),
                door_events=devs,
                door={"dx": dx, "dy": y_main_bot - 1, "w": dw, "h": 1},
                tags=("building-gen-v3", "layered-2l", style_id, "projecting_tower_keep", mood_id),
                params=params,
            ))

        # -----------------------------------------------------------------
        # ARCHETYPE 3: LEVEL TWIN SKYBRIDGE (동일 기단 접지 · 2F↔2F 직결 구름다리 · 크레인 충돌 0!)
        # -----------------------------------------------------------------
        if S["skybridge"] and arcades:
            sb_part, sb_w, _sb_h = S["skybridge"]
            for wl, wr, door_spec, arc_spec, mood_id, has_crane in itertools.product(
                [8],
                [8],  # wr=8 guarantees 4w arcade + 3w crane fit with 0px overlap!
                REALISTIC_DOORS,
                arcades,
                moods.keys(),
                [False, True],
            ):
                d_id, cav_p, d_strip, _df0, dw = door_spec
                a_name, a_part, aw, ah = arc_spec
                if (wl - dw) % 2 != 0 or ah != 2:
                    continue
                if has_crane and not S["addon"]:
                    continue
                M = moods[mood_id]
                total_w = wl + sb_w + wr  # 8 + 4 + 8 = 20
                total_h = 10              # rows 0..9, BOTH wings & BOTH bridge piers land cleanly on row 9!

                # Exact architectural alignment:
                # Left & Right wings: chimney y=0, roof y=1..3, 2F wall y=4..5, band y=6, 1F wall y=7..8?
                # Wait: level skybridge is 4x6 (rows 0..5):
                #   local y=0 (bridge roof)     -> global y=4
                #   local y=1 (2F corridor win) -> global y=5  <-- aligns directly to BOTH wings' 2F wall (y=4..5)!!
                #   local y=2..5 (stone arch)   -> global y=6..9 <-- lands cleanly on global row 9!!
                # So BOTH wings have: roof y=1..3, 2F wall y=4..5, band y=6, 1F wall y=7..8? Wait: 1F must end on row 9!
                # -> roof y=2..4, 2F wall y=5..6 (bridge at y=4 -> corridor at y=5 connects RIGHT INTO y=5..6!!),
                #    band y=7, 1F wall y=8..9 (ends on row 9 — EXACT match with bridge piers at row 9!!)!
                stamps = [
                    {"part": S["chimney"][0], "x": 1, "y": 1},
                    # Left wing (x=0..7, ground=row 9) — opaque mid on bridge-facing right edge -> ZERO 2px grass slit!
                    {"macro": "ridge_span", "x": 0, "y": 2, "w": wl, "left": rl, "mids": rm, "right": rr},
                    {"macro": "wall_span", "x": 0, "y": 5, "w": wl, "left": w2l, "mids": w2m, "right": w2m[-1]},
                ]
                _place_windows_symmetric(stamps, 0, wl, 5, M["w2_2f"], M["w1"], "sym_2w")
                stamps.append({"macro": "band_span", "x": 0, "y": 7, "w": wl, "left": bl, "mids": bm, "right": bm[-1]})
                stamps.append({"macro": "wall_span", "x": 0, "y": 8, "w": wl, "left": w1l, "mids": w1m, "right": w1m[-1]})
                dx = (wl - dw) // 2
                stamps.append({"part": cav_p, "x": dx, "y": 8})
                _place_windows_symmetric(stamps, 0, wl, 8, M["w2_1f"], M["w1"], "flank", avoid_ranges=[(dx, dx + dw)])

                # Level Skybridge (x=8..11, y=4..9 -> corridor y=5 joins Left 2F y=5..6 & Right 2F y=5..6!)
                stamps.append({"part": sb_part, "x": wl, "y": 4})

                # Right wing (x=12..19, ground=row 9) — opaque mid on bridge-facing left edge -> ZERO 2px grass slit!
                rx0 = wl + sb_w
                stamps.append({"macro": "ridge_span", "x": rx0, "y": 2, "w": wr, "left": rl, "mids": rm, "right": rr})
                stamps.append({"macro": "wall_span", "x": rx0, "y": 5, "w": wr, "left": w2m[0], "mids": w2m, "right": w2r})
                _place_windows_symmetric(stamps, rx0, wr, 5, M["w2_2f"], M["w1"], "sym_2w")
                stamps.append({"macro": "band_span", "x": rx0, "y": 7, "w": wr, "left": bm[0], "mids": bm, "right": br})
                stamps.append({"macro": "wall_span", "x": rx0, "y": 8, "w": wr, "left": w1m[0], "mids": w1m, "right": w1r})
                # Arcade at rx0+0..rx0+3 (y=8..9) + Crane at rx0+4..rx0+6 (y=7..9) -> ZERO OVERLAP!
                stamps.append({"part": a_part, "x": rx0, "y": 8})
                if has_crane and S["addon"]:
                    stamps.append({"part": S["addon"][1], "x": rx0 + 4, "y": 7})
                else:
                    _place_windows_symmetric(stamps, rx0 + 4, wr - 4, 8, M["w2_1f"], M["w1"], "sym_2w")

                dev = DoorEventSpec(x=dx, y=8, w=dw, h=2, cavity_part=cav_p, door_strip=d_strip, door_closed_part=_door_closed_for_mood(door_spec, mood_id))
                params = {
                    "style": style_id, "arch": "twin_skybridge", "wl": wl, "wr": wr,
                    "door": d_id, "arc": a_name, "mood": mood_id, "crane": has_crane,
                }
                recipes.append(BuildingRecipe(
                    id=_make_recipe_id(f"v3-{style_id}-sb", params),
                    name=f"{S['label']} 수평 쌍둥이 구름다리 ({total_w}×{total_h} · {M['label']})",
                    style=style_id,
                    archetype="twin_skybridge",
                    mood=mood_id,
                    width=total_w,
                    height=total_h,
                    stamps=tuple(stamps),
                    door_events=(dev,),
                    door={"dx": dx, "dy": 9, "w": dw, "h": 1},
                    tags=("building-gen-v3", "layered-2l", style_id, "twin_skybridge", mood_id),
                    params=params,
                ))

        # -----------------------------------------------------------------
        # ARCHETYPE 4: GABLE MANOR (돌출 박공 저택, 대칭 2F + 오큘러스/다양한 창문!)
        # -----------------------------------------------------------------
        for w, gpos, srows, door_spec, mood_id, roof_top in itertools.product(
            [10, 12, 14],
            ["left", "center", "right"],
            [0, 1],
            REALISTIC_DOORS,
            moods.keys(),
            ["none", "chimney", "crown"],
        ):
            d_id, cav_p, d_strip, _df0, dw = door_spec
            if gpos == "center" and dw != 2:
                continue
            M = moods[mood_id]
            gx = 0 if gpos == "left" else (w - 4 if gpos == "right" else (w - 4) // 2)
            top_pad = 2 if roof_top == "crown" and S["crown"][3] == -2 else (1 if roof_top != "none" else 0)
            y_roof = top_pad
            y_2f = y_roof + 3
            y_band = y_2f + 2
            y_1f = y_band + 1

            stamps = []
            if roof_top == "chimney":
                cx = w - 3 if gpos == "left" else 1
                stamps.append({"part": S["chimney"][0], "x": cx, "y": y_roof - 1})

            stamps.append({"macro": "ridge_span", "x": 0, "y": y_roof, "w": w, "left": rl, "mids": rm, "right": rr})
            stamps.append({"macro": "wall_span", "x": 0, "y": y_2f, "w": w, "left": w2l, "mids": w2m, "right": w2r})
            _place_windows_symmetric(stamps, 0, w, y_2f, M["w2_2f"], M["w1"], "sym_2w", avoid_ranges=[(gx, gx + 4)])
            stamps.append({"macro": "band_span", "x": 0, "y": y_band, "w": w, "left": bl, "mids": bm, "right": br})
            stamps.append({"macro": "wall_span", "x": 0, "y": y_1f, "w": w, "left": w1l, "mids": w1m, "right": w1r})

            y_gv = y_roof + 1
            stamps.append({"macro": "gable_wing", "x": gx, "y": y_gv, "valley": gv, "slope": gs, "slopeRows": srows, "front": gf})
            y_g_2f = y_gv + 2 + srows + 2
            stamps.append({"macro": "wall_span", "x": gx, "y": y_g_2f, "w": 4, "left": w2l, "mids": w2m, "right": w2r})
            stamps.append({"part": M["w2_2f"], "x": gx + 1, "y": y_g_2f})
            y_g_1f = y_g_2f + 2
            stamps.append({"macro": "wall_span", "x": gx, "y": y_g_1f, "w": 4, "left": w1l, "mids": w1m, "right": w1r})

            if gpos == "center":
                dx, dy_d = gx + 1, y_g_1f
                stamps.append({"part": cav_p, "x": dx, "y": dy_d})
                _place_windows_symmetric(stamps, 0, w, y_1f, M["w2_1f"], M["w1"], "flank", avoid_ranges=[(gx, gx + 4)])
            else:
                main_x0 = 4 if gpos == "left" else 0
                main_w = w - 4
                dx, dy_d = main_x0 + (main_w - dw) // 2, y_1f
                stamps.append({"part": cav_p, "x": dx, "y": dy_d})
                _place_windows_symmetric(stamps, main_x0, main_w, y_1f, M["w2_1f"], M["w1"], "flank", avoid_ranges=[(dx, dx + dw)])
                stamps.append({"part": M["w2_1f"], "x": gx + 1, "y": y_g_1f})

            if roof_top == "crown":
                cp, cw, _ch, cdy = S["crown"]
                cx = gx if gpos == "center" else (w - cw) // 2
                stamps.append({"part": cp, "x": cx, "y": max(0, y_roof + cdy)})

            total_h = max(y_1f + 2, y_g_1f + 2)
            dev = DoorEventSpec(x=dx, y=dy_d, w=dw, h=2, cavity_part=cav_p, door_strip=d_strip, door_closed_part=_door_closed_for_mood(door_spec, mood_id))
            params = {
                "style": style_id, "arch": "gable_manor", "w": w, "gpos": gpos,
                "srows": srows, "door": d_id, "mood": mood_id, "top": roof_top,
            }
            recipes.append(BuildingRecipe(
                id=_make_recipe_id(f"v3-{style_id}-gm", params),
                name=f"{S['label']} 박공 저택 ({w}×{total_h} · {M['label']})",
                style=style_id,
                archetype="gable_manor",
                mood=mood_id,
                width=w,
                height=total_h,
                stamps=tuple(stamps),
                door_events=(dev,),
                door={"dx": dx, "dy": dy_d + 1, "w": dw, "h": 1},
                tags=("building-gen-v3", "layered-2l", style_id, "gable_manor", mood_id),
                params=params,
            ))

    if limit is not None:
        return recipes[:limit]
    return recipes
