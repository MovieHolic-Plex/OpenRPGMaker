#!/usr/bin/env python3
"""
Master Builder — Reference-Grade 3/4 Modular Architecture Kit (`ref34-modular-kit` v2)
=====================================================================================
Integrates 57 hand-sculpted modular 16px-grid parts from:
  - `parts_mansard_manor.py` (33 parts: zinc/lead flat roof deck 9-slice, scalloped slate
    mansard skirts, 3/4 square turret, `╱╲` slate gable wing, Flemish-bond brick & segmental
    arched keystone windows, seamless 4w classical portal, 2F balustrade side stair, brick flue)
  - `parts_porch_lodge.py`   (21 parts + 3 river-cobble log foundation plinths: burgundy-mahogany
    cedar shakes + rafter tails, `╱╲` cedar cross-gable + pegged king-post truss, cylindrical
    saddle-notched `◎` log walls, golden-glow wrought-iron lanterns, pegged honey-cedar porch
    planks, river-cobble flue & foundation)

Assembles 4 multi-topology L-tier compounds purely via `building_gen` JSON stamps (`pv=0, av=0, pb=0`).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from parts_mansard_manor import generate_mansard_parts
from parts_porch_lodge import generate_lodge_parts

KIT_DIR = ROOT / "tiledata/ref34-modular-kit"
PARTS_DIR = KIT_DIR / "parts"
PAL_PATH = ROOT / "harness/building-gen/palettes/fable-city.json"


def generate_lodge_cobble_plinths(parts_dir: Path) -> list[dict]:
    """3 river-cobblestone foundation plinths (`1x1t`, grounded=True) matching the log lodge."""
    raw = json.loads(PAL_PATH.read_text(encoding="utf-8"))["ramps"]
    R = {k: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in v] for k, v in raw.items()}
    defs = []
    for pid, role, mode in [
        ("l_plinth_l", "band_left", "left"),
        ("l_plinth_m", "band_mid", "mid"),
        ("l_plinth_r", "band_right", "right"),
    ]:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = im.load()
        for y in range(16):
            for x in range(16):
                if (mode == "left" and x == 0) or (mode == "right" and x == 15):
                    px[x, y] = R["darkwood"][1] if y < 5 else R["pavement"][0]
                elif y == 0:
                    px[x, y] = R["darkwood"][1]
                elif y in (1, 2, 3):
                    # Bottom sill log beam
                    px[x, y] = R["cedar"][4 if y == 1 else 3] if y < 3 else R["darkwood"][2]
                elif y == 4:
                    px[x, y] = R["coolwhite"][3]  # sunlit stone water-table bevel
                elif y >= 14:
                    px[x, y] = R["kuro"][1 if y == 14 else 0]
                else:
                    # Staggered mossy river cobblestones
                    row_c = (y - 5) // 3
                    ry_c = (y - 5) % 3
                    stag = 3 if (row_c % 2 == 1) else 0
                    rx_c = (x + stag) % 5
                    if ry_c == 2 or rx_c == 4:
                        px[x, y] = R["moss"][1] if (x + y) % 7 == 0 else R["pavement"][1]
                    else:
                        px[x, y] = R["steel"][3 if (ry_c == 0 and rx_c in (1, 2)) else 2]
        im.save(parts_dir / f"{pid}.png")
        defs.append({"id": pid, "file": f"{pid}.png", "role": role, "w": 1, "h": 1, "grounded": True})
    return defs


def build_spec(parts: list[dict]) -> dict:
    mansion_deck = {
        "nw": "m_deck_nw",
        "n": ["m_deck_n_a", "m_deck_n_b"],
        "ne": "m_deck_ne",
        "w_edge": ["m_deck_w"],
        "center": ["m_deck_c_a", "m_deck_c_b"],
        "e_edge": ["m_deck_e"],
        "sw": "m_deck_sw",
        "s": ["m_deck_s"],
        "se": "m_deck_se",
    }

    compounds = [
        # 1. Ref 2 Mansard Mansion (11x10t, asymmetric_tower_l)
        {
            "id": "mansion-grand-l",
            "name": "평옥상 맨사드 대저택 (ㄱ자 조립)",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 11,
            "h": 10,
            "door": {"dx": 0, "dy": 7, "w": 2, "h": 1},
            "stamps": [
                # Rear-left square 3/4 mansard turret
                {"part": "m_turret_top", "x": 2, "y": 0},
                # Right 6x3 zinc-lead flat roof deck + scalloped mansard skirt + Flemish brick + cellar plinth
                {"macro": "deck_9slice", "x": 5, "y": 1, "w": 6, "h": 3, **mansion_deck},
                {"macro": "wall_span", "x": 5, "y": 4, "w": 6, "left": "m_skirt_l", "mids": ["m_skirt_m_a", "m_skirt_m_b", "m_skirt_m_a"], "right": "m_skirt_r"},
                {"macro": "wall_span", "x": 5, "y": 6, "w": 6, "left": "m_wall_win_m_a", "mids": ["m_wall_brick_m_a", "m_wall_win_m_b", "m_wall_brick_m_b", "m_wall_win_m_a"], "right": "m_wall_quoin_r"},
                {"macro": "band_span", "x": 5, "y": 8, "w": 6, "left": "m_plinth_m_a", "mids": ["m_plinth_m_b", "m_plinth_grille", "m_plinth_m_a", "m_plinth_m_b"], "right": "m_plinth_r"},
                # Top-down brick chimneys ■ seated on the receding East mansard skirt!
                {"part": "addon_chimney_brick", "x": 10, "y": 1},
                {"part": "addon_chimney_brick", "x": 10, "y": 3},
                # Left side 2F stone balustrade terrace + 8-step limestone entrance stair
                {"part": "m_side_stair", "x": 0, "y": 4},
                # Forward-projecting 3-tile ╱╲ Scalloped Slate Gable Wing (y=1..5 + 2F/1F walls y=6..8 + plinth y=9 -> full oculus visible!)
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "m_gable_cap", "slope": "m_gable_slope", "slopeRows": 1, "front": "m_gable_front"},
                {"part": "addon_chimney_brick", "x": 2, "y": 2},
                {"macro": "wall_span", "x": 2, "y": 5, "w": 3, "left": "m_wall_quoin_l", "mids": ["m_wall_win_m_a"], "right": "m_wall_quoin_r"},
                {"macro": "wall_span", "x": 2, "y": 7, "w": 3, "left": "m_wall_quoin_l", "mids": ["m_wall_win_m_b"], "right": "m_wall_quoin_r"},
                {"macro": "band_span", "x": 2, "y": 9, "w": 3, "left": "m_plinth_l", "mids": ["m_plinth_grille"], "right": "m_plinth_r"},
                # Re-stamp m_gable_front on top of 2F wall header so the full bullseye oculus & raking cornice sit cleanly!
                {"part": "m_gable_front", "x": 2, "y": 3},
            ],
        },
        # 2. Twin-Gable U-Courtyard Townhouse (10x9t, courtyard_u) — Seamless 4w Portal + Grounded Courtyard Steps!
        {
            "id": "townhouse-twin-u",
            "name": "쌍박공 중정 맨사드 연립관 (ㄷ자 조립)",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 9,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "passableCells": [[3, 8], [4, 8], [5, 8], [6, 8]],
            "stamps": [
                {"macro": "deck_9slice", "x": 3, "y": 1, "w": 4, "h": 2, **mansion_deck},
                {"macro": "wall_span", "x": 3, "y": 3, "w": 4, "left": "m_skirt_l", "mids": ["m_skirt_m_a", "m_skirt_m_b"], "right": "m_skirt_r"},
                {"macro": "band_span", "x": 3, "y": 7, "w": 4, "left": "m_plinth_m_a", "mids": ["m_plinth_m_b", "m_plinth_m_a"], "right": "m_plinth_r"},
                {"part": "m_door_portal_4w", "x": 3, "y": 5},
                {"part": "m_portal_stair_2w", "x": 4, "y": 7},
                # Left Forward 3-tile ╱╲ Gable Wing
                {"macro": "gable_wing", "x": 0, "y": 1, "valley": "m_gable_cap", "slope": "m_gable_slope", "slopeRows": 1, "front": "m_gable_front"},
                {"part": "addon_chimney_brick", "x": 0, "y": 2},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "m_wall_quoin_l", "mids": ["m_wall_win_m_b"], "right": "m_wall_quoin_r"},
                {"macro": "band_span", "x": 0, "y": 8, "w": 3, "left": "m_plinth_l", "mids": ["m_plinth_grille"], "right": "m_plinth_r"},
                # Right Forward 3-tile ╱╲ Gable Wing
                {"macro": "gable_wing", "x": 7, "y": 1, "valley": "m_gable_cap", "slope": "m_gable_slope", "slopeRows": 1, "front": "m_gable_front"},
                {"part": "addon_chimney_brick", "x": 9, "y": 2},
                {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "m_wall_quoin_l", "mids": ["m_wall_win_m_a"], "right": "m_wall_quoin_r"},
                {"macro": "band_span", "x": 7, "y": 8, "w": 3, "left": "m_plinth_l", "mids": ["m_plinth_grille"], "right": "m_plinth_r"},
            ],
        },
        # 3. Ref 1 Cross-Gable Deep-Porch Lodge (12x9t, cruciform_portico) — Unbroken 45px Portico Timber Columns!
        {
            "id": "lodge-porch-cruciform",
            "name": "교차박공 깊은 베란다 산장 (ㅜ자 조립)",
            "topology": "cruciform_portico",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "stamps": [
                {"part": "addon_chimney_stone", "x": 9, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "l_roof_l", "mids": ["l_roof_m_a", "l_roof_m_b"], "right": "l_roof_r"},
                {"part": "addon_dormer_34", "x": 2, "y": 2},
                {"part": "addon_dormer_34", "x": 8, "y": 2},
                {"part": "l_wall_l", "x": 0, "y": 4},
                {"part": "l_wall_win_m", "x": 1, "y": 4},
                {"part": "l_wall_win_m", "x": 2, "y": 4},
                {"part": "l_wall_lantern_m", "x": 3, "y": 4},
                {"part": "l_door_portal", "x": 4, "y": 4},
                {"part": "l_wall_lantern_m", "x": 8, "y": 4},
                {"part": "l_wall_win_m", "x": 9, "y": 4},
                {"part": "l_wall_win_m", "x": 10, "y": 4},
                {"part": "l_wall_r", "x": 11, "y": 4},
                {
                    "macro": "porch_span",
                    "x": 0, "y": 6, "w": 12,
                    "left": "l_porch_l",
                    "mids": [
                        "l_porch_m_a", "l_porch_m_b", "l_porch_m_a",
                        "l_porch_m_b", "l_porch_shaded_b", "l_porch_shaded_a", "l_porch_shaded_b",
                        "l_porch_m_b", "l_porch_m_a", "l_porch_m_b",
                    ],
                    "right": "l_porch_r",
                    "stairPart": "l_porch_stair", "stairDx": 4, "stairDy": 1,
                },
                {"macro": "gable_wing", "x": 4, "y": 1, "valley": "l_gable_valley", "slope": "l_gable_slope", "slopeRows": 0, "front": "l_gable_truss"},
                # Full-height foreground portico columns connecting `l_gable_truss` tie-beam (`y=73`) unbroken down to front deck (`y=118`)!
                {"part": "l_portico_col_l", "x": 4, "y": 4},
                {"part": "l_portico_col_r", "x": 7, "y": 4},
            ],
        },
        # 4. Asymmetric L-Wing Mountain Porch Inn (10x9t, canopy_annex) — Symmetric 6w Veranda + Overbite Porch Stair!
        {
            "id": "inn-corner-annex",
            "name": "길목 ㄱ자 베란다 여관 (ㄱ자 조립)",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 10,
            "h": 9,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "stamps": [
                {"part": "addon_chimney_stone", "x": 3, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "l_roof_l", "mids": ["l_roof_m_a", "l_roof_m_b"], "right": "l_roof_r"},
                {"part": "addon_dormer_34", "x": 2, "y": 2},
                {"part": "l_wall_l", "x": 0, "y": 4},
                {"part": "l_door_portal", "x": 1, "y": 4},
                {"part": "l_wall_log_m", "x": 5, "y": 4},
                {
                    "macro": "porch_span",
                    "x": 0, "y": 6, "w": 6,
                    "left": "l_porch_l",
                    "mids": ["l_porch_shaded_a", "l_porch_shaded_b", "l_porch_shaded_a", "l_porch_shaded_b"],
                    "right": "l_porch_shaded_r",
                    "stairPart": "l_porch_stair", "stairDx": 1, "stairDy": 1,
                },
                # Reference-1 Covered Veranda horizontal eave beam + knee-braced full-height corner timber columns!
                {"part": "l_veranda_col_l", "x": 0, "y": 4},
                {"part": "l_veranda_beam_m", "x": 1, "y": 4},
                {"part": "l_veranda_beam_m", "x": 2, "y": 4},
                {"part": "l_veranda_beam_m", "x": 3, "y": 4},
                {"part": "l_veranda_beam_m", "x": 4, "y": 4},
                {"part": "l_veranda_col_r", "x": 5, "y": 4},
                # Forward-projecting right solid cabin gable wing (`x=6..9`, flush notched logs + river-cobble plinth)
                {"part": "l_wall_l", "x": 6, "y": 5},
                {"part": "l_wall_log_m", "x": 7, "y": 5},
                {"part": "l_wall_log_m", "x": 8, "y": 5},
                {"part": "l_wall_r", "x": 9, "y": 5},
                {"part": "l_wall_l", "x": 6, "y": 6},
                {"part": "l_wall_win_m", "x": 7, "y": 6},
                {"part": "l_wall_lantern_m", "x": 8, "y": 6},
                {"part": "l_wall_r", "x": 9, "y": 6},
                {"macro": "band_span", "x": 6, "y": 8, "w": 4, "left": "l_plinth_l", "mids": ["l_plinth_m"], "right": "l_plinth_r"},
                {"macro": "gable_wing", "x": 6, "y": 1, "valley": "l_gable_valley", "slope": "l_gable_slope", "slopeRows": 1, "front": "l_gable_truss"},
            ],
        },
    ]

    return {
        "schema": "oprn-building-gen-kit/1",
        "kitId": "ref34-modular-kit",
        "title": "3/4 평옥상 맨사드 & ╱╲ 교차박공·베란다 고밀도 모듈형 빌딩 킷 (v2)",
        "palette": "../../harness/building-gen/palettes/fable-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "parts": parts,
        "compounds": compounds,
    }


def main() -> None:
    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    parts = []
    parts.extend(generate_mansard_parts(PARTS_DIR))
    parts.extend(generate_lodge_parts(PARTS_DIR))
    parts.extend(generate_lodge_cobble_plinths(PARTS_DIR))

    spec = build_spec(parts)
    spec_path = KIT_DIR / "kit.spec.json"
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(parts)} high-craft modular parts & {len(spec['compounds'])} compounds -> {spec_path}")


if __name__ == "__main__":
    main()
