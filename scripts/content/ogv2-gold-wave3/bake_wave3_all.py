#!/usr/bin/env python3
"""Wave-3 Floor-180 Gold Bundle Baker + HandInterior RoomSpec & RoomTemplates Generator.

Expands the final 3 sub-180 Genre Worlds (`farm_valley`, `hunter_gate`, `occult_zombie`)
to >= 180 Gold-Standard Carbon Medium kits, preserves 100% of existing tile IDs (`pin_diffs = 0`),
compiles `oprn-store-pack/1` + 4x QA sheets + owner waiver, and emits:
  - `src/assets/{farmValley,hunterGate,occultZombie}RoomSpec.json`
  - `src/assets/{farmValley,hunterGate,occultZombie}RoomTemplates.json`
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

T = 16
COLS = 48
WAIVER_ID = "owner-ogv2-gold-wave3-2026-12-01"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

OG_KIND_MAP = {
    "terrain": "terrain",
    "ground_deco": "terrain",
    "building": "structure",
    "structure": "structure",
    "landmark": "structure",
    "vehicle": "structure",
    "prop": "front_prop",
    "small_prop": "front_prop",
    "furniture": "tall_furniture",
    "tall_furniture": "tall_furniture",
    "low_furniture": "low_furniture",
    "wall_mounted": "wall_mounted",
    "sign_overlay": "wall_mounted",
    "organic": "organic",
    "container": "container",
}

TRACKS = {
    "farm_valley": {
        "tileset_id": "farm_valley",
        "camel": "farmValley",
        "slug": "farm-valley",
        "pfx": "fm",
        "themes_ko": ["농장", "목장", "시골 마을"],
        "pack_title": "농장·목장 계곡 Floor-180 골드 증설 팩",
        "w12_floors": ["fm-ter-pine-floor", "fm-ter-cobble-yard"],
        "w12_walls": [
            ("fm-in-wall-cottage", "농가 실내 크림 회벽 내벽"),
            ("fm-in-wall-barn", "외양간 실내 삼나무 내벽"),
        ],
        "edges": [
            ("fm-edge-oak", "wood", "cedar", "참나무 몰딩 벽 윗면"),
            ("fm-edge-stone", "stone", "flagstone", "시골 화강석 벽 윗면"),
            ("fm-edge-cream", "cream", "wood", "크림 회벽·목재 벽 윗면"),
        ],
        "door_ramps": ("wood", "cedar", "yellow"),
    },
    "hunter_gate": {
        "tileset_id": "hunter_gate",
        "camel": "hunterGate",
        "slug": "hunter-gate",
        "pfx": "hg",
        "themes_ko": ["헌터", "게이트", "현대 판타지"],
        "pack_title": "헌터·던전 게이트 Floor-180 골드 증설 팩",
        "w12_floors": ["hg-ter-guild-marble", "hg-ter-abyss-slate"],
        "w12_walls": [
            ("hg-in-wall-guild", "헌터 협회 대리석 내벽"),
            ("hg-in-wall-dungeon", "마나 광맥 흑요암 내벽"),
        ],
        "edges": [
            ("hg-edge-steel", "teal", "steel", "마나 시안·브러시드 스틸 벽 윗면"),
            ("hg-edge-gold", "yellow", "navy", "길드 골드·네이비 벽 윗면"),
            ("hg-edge-obsidian", "blue", "stone", "던전 흑요석·마력 벽 윗면"),
        ],
        "door_ramps": ("steel", "navy", "teal"),
    },
    "occult_zombie": {
        "tileset_id": "occult_zombie",
        "camel": "occultZombie",
        "slug": "occult-zombie",
        "pfx": "oz",
        "themes_ko": ["오컬트", "좀비", "아포칼립스"],
        "pack_title": "K-오컬트·도심 격리 Floor-180 골드 증설 팩",
        "w12_floors": ["oz-ter-ward-tile", "oz-ter-shrine-wood"],
        "w12_walls": [
            ("oz-in-wall-hospital", "폐병원 리놀륨·타일 내벽"),
            ("oz-in-wall-shrine", "천지신당 고목·한지 내벽"),
        ],
        "edges": [
            ("oz-edge-concrete", "concrete", "asphalt", "격리 콘크리트 벽 윗면"),
            ("oz-edge-shrine", "red", "darkwood", "신당 주칠·고목 벽 윗면"),
            ("oz-edge-ward", "teal", "tile", "폐병원 청회 타일 벽 윗면"),
        ],
        "door_ramps": ("steel", "darkwood", "green"),
    },
}


ROOM_TEMPLATES_SPEC: dict[str, dict] = {
    "farm_valley": {
        "source": "scripts/content/ogv2-gold-wave3/bake_wave3_all.py — 농장·목장 계곡 Carbon 골드 방 견본",
        "programs": {
            "fv_farmhouse": [
                {
                    "map": "fv-farmhouse",
                    "kinds": ["farm_kitchen_parlor", "cottage_bedroom"],
                    "rooms": [
                        {
                            "kind": "farm_kitchen_parlor",
                            "w": 13,
                            "h": 9,
                            "floor": "fm-ter-pine-floor",
                            "wall": "fm-in-wall-cottage",
                            "items": [
                                {"t": "o", "id": "fm-in-hearth-kitchen", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-in-brick-fireplace", "x": 8, "y": 2},
                                {"t": "o", "id": "fm-f18-in-pie-pantry-hutch", "x": 6, "y": 2},
                                {"t": "o", "id": "fm-in-harvest-dining-table", "x": 2, "y": 5},
                                {"t": "o", "id": "fm-f18-in-floral-settee-sofa", "x": 8, "y": 5},
                                {"t": "o", "id": "fm-in-rocking-chair-yarn", "x": 10, "y": 6},
                            ],
                        },
                        {
                            "kind": "cottage_bedroom",
                            "w": 11,
                            "h": 8,
                            "floor": "fm-f18-ter-oak-plank-floor",
                            "wall": "fm-in-wall-cottage",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-canopy-patchwork-bed", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-pine-wardrobe", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-almanac-bookshelf", "x": 7, "y": 2},
                                {"t": "o", "id": "fm-f18-in-sunburst-oval-rug", "x": 4, "y": 4},
                                {"t": "o", "id": "fm-f18-in-washstand-pitcher", "x": 1, "y": 5},
                                {"t": "o", "id": "fm-in-farm-ledger-desk", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "fv_general_store": [
                {
                    "map": "fv-general-store",
                    "kinds": ["seed_general_hall", "grange_backroom"],
                    "rooms": [
                        {
                            "kind": "seed_general_hall",
                            "w": 12,
                            "h": 8,
                            "floor": "fm-f18-ter-oak-plank-floor",
                            "wall": "fm-f18-in-wall-store",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-seed-packet-rack", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-in-seed-apron-cupboard", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-farm-tool-wall", "x": 8, "y": 1},
                                {"t": "o", "id": "fm-f18-in-bulk-grain-bins", "x": 1, "y": 5},
                                {"t": "o", "id": "fm-f18-in-general-cash-counter", "x": 6, "y": 5},
                            ],
                        },
                        {
                            "kind": "grange_backroom",
                            "w": 10,
                            "h": 8,
                            "floor": "fm-ter-pine-floor",
                            "wall": "fm-f18-in-wall-store",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-harvest-trophy-case", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-grange-rostrum-desk", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-bonsai-orchid-table", "x": 1, "y": 5},
                                {"t": "o", "id": "fm-f18-in-seedling-heat-lamp", "x": 6, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "fv_winery": [
                {
                    "map": "fv-winery-cellar",
                    "kinds": ["oak_cask_cellar", "tasting_parlor"],
                    "rooms": [
                        {
                            "kind": "oak_cask_cellar",
                            "w": 13,
                            "h": 8,
                            "floor": "fm-f18-ter-cellar-brick-floor",
                            "wall": "fm-f18-in-wall-winery",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-giant-oak-cask", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-wine-bottle-wall", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-copper-alembic-still", "x": 9, "y": 2},
                                {"t": "o", "id": "fm-f18-in-grape-crusher-vat", "x": 2, "y": 5},
                                {"t": "o", "id": "fm-f18-in-cellar-crate-stack", "x": 9, "y": 5},
                            ],
                        },
                        {
                            "kind": "tasting_parlor",
                            "w": 11,
                            "h": 8,
                            "floor": "fm-f18-ter-oak-plank-floor",
                            "wall": "fm-f18-in-wall-tavern",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-tasting-bar-counter", "x": 2, "y": 2},
                                {"t": "o", "id": "fm-f18-in-upright-country-piano", "x": 7, "y": 2},
                                {"t": "o", "id": "fm-f18-in-woven-runner-rug", "x": 3, "y": 4},
                                {"t": "o", "id": "fm-f18-in-checkered-tea-table", "x": 2, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "fv_cider_tavern": [
                {
                    "map": "fv-cider-tavern",
                    "kinds": ["cider_taproom", "hearth_bakery"],
                    "rooms": [
                        {
                            "kind": "cider_taproom",
                            "w": 13,
                            "h": 9,
                            "floor": "fm-f18-ter-oak-plank-floor",
                            "wall": "fm-f18-in-wall-tavern",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-tavern-tap-bar", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-hearth-stew-cauldron", "x": 8, "y": 2},
                                {"t": "o", "id": "fm-f18-in-country-booth-table", "x": 1, "y": 5},
                                {"t": "o", "id": "fm-f18-in-community-banquet-row", "x": 6, "y": 5},
                            ],
                        },
                        {
                            "kind": "hearth_bakery",
                            "w": 11,
                            "h": 8,
                            "floor": "fm-f18-ter-cellar-brick-floor",
                            "wall": "fm-in-wall-cottage",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-cast-iron-cookstove", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-bread-cooling-rack", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-farmhouse-sink-pump", "x": 7, "y": 2},
                                {"t": "o", "id": "fm-f18-in-bakery-glass-case", "x": 2, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "fv_dairy_barn": [
                {
                    "map": "fv-dairy-barn",
                    "kinds": ["dairy_creamery", "tack_vet_barn"],
                    "rooms": [
                        {
                            "kind": "dairy_creamery",
                            "w": 12,
                            "h": 8,
                            "floor": "fm-f18-ter-flagstone-patio",
                            "wall": "fm-f18-in-wall-creamery",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-cheese-aging-shelf", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-stainless-milk-vat", "x": 5, "y": 2},
                                {"t": "o", "id": "fm-f18-in-incubator-brooder", "x": 9, "y": 2},
                                {"t": "o", "id": "fm-f18-in-butter-packing-table", "x": 4, "y": 5},
                            ],
                        },
                        {
                            "kind": "tack_vet_barn",
                            "w": 11,
                            "h": 8,
                            "floor": "fm-ter-pine-floor",
                            "wall": "fm-in-wall-barn",
                            "items": [
                                {"t": "o", "id": "fm-in-barn-stall-partition", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-saddle-tack-rack", "x": 7, "y": 2},
                                {"t": "o", "id": "fm-f18-in-vet-exam-table", "x": 5, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "fv_country_smithy": [
                {
                    "map": "fv-country-smithy",
                    "kinds": ["plowshare_forge", "carpentry_shop"],
                    "rooms": [
                        {
                            "kind": "plowshare_forge",
                            "w": 12,
                            "h": 8,
                            "floor": "fm-ter-cobble-yard",
                            "wall": "fm-f18-in-wall-smithy",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-coal-bellows-forge", "x": 1, "y": 2},
                                {"t": "o", "id": "fm-f18-in-horseshoe-wall-board", "x": 5, "y": 1},
                                {"t": "o", "id": "fm-f18-in-plowshare-rack", "x": 8, "y": 2},
                                {"t": "o", "id": "fm-f18-in-anvil-stump-quench", "x": 3, "y": 5},
                                {"t": "o", "id": "fm-f18-in-iron-ingot-crate", "x": 8, "y": 5},
                            ],
                        },
                        {
                            "kind": "carpentry_shop",
                            "w": 10,
                            "h": 8,
                            "floor": "fm-ter-pine-floor",
                            "wall": "fm-in-wall-barn",
                            "items": [
                                {"t": "o", "id": "fm-f18-in-carpentry-sawbench", "x": 2, "y": 3},
                                {"t": "o", "id": "fm-f18-in-counter-divider", "x": 5, "y": 5},
                            ],
                        },
                    ],
                }
            ],
        },
    },
    "hunter_gate": {
        "source": "scripts/content/ogv2-gold-wave3/bake_wave3_all.py — 헌터·던전 게이트 Carbon 골드 방 견본",
        "programs": {
            "hg_awakening": [
                {
                    "map": "hg-awakening-center",
                    "kinds": ["awakening_test_chamber", "license_lobby"],
                    "rooms": [
                        {
                            "kind": "awakening_test_chamber",
                            "w": 13,
                            "h": 9,
                            "floor": "hg-f18-ter-sterile-lab-floor",
                            "wall": "hg-f18-in-wall-lab",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-awakening-capsule-row", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-mana-output-screen", "x": 6, "y": 1},
                                {"t": "o", "id": "hg-f18-in-rank-reader-monolith", "x": 10, "y": 2},
                                {"t": "o", "id": "hg-in-mana-orb-chamber", "x": 3, "y": 4},
                                {"t": "o", "id": "hg-f18-in-observer-control-console", "x": 8, "y": 6},
                            ],
                        },
                        {
                            "kind": "license_lobby",
                            "w": 11,
                            "h": 8,
                            "floor": "hg-ter-guild-marble",
                            "wall": "hg-in-wall-guild",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-license-issue-desk", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-security-scanner-gate", "x": 6, "y": 2},
                                {"t": "o", "id": "hg-f18-in-waiting-bench-row", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-f18-in-glass-partition", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "hg_guild_lobby": [
                {
                    "map": "hg-guild-lobby",
                    "kinds": ["guild_atrium", "guildmaster_office"],
                    "rooms": [
                        {
                            "kind": "guild_atrium",
                            "w": 14,
                            "h": 9,
                            "floor": "hg-ter-guild-marble",
                            "wall": "hg-in-wall-guild",
                            "items": [
                                {"t": "o", "id": "hg-in-reception-counter", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-in-quest-board", "x": 8, "y": 2},
                                {"t": "o", "id": "hg-f18-in-guild-emblem-carpet", "x": 4, "y": 4},
                                {"t": "o", "id": "hg-f18-in-neon-pub-bar", "x": 1, "y": 6},
                                {"t": "o", "id": "hg-in-lounge-sofa-set", "x": 9, "y": 6},
                            ],
                        },
                        {
                            "kind": "guildmaster_office",
                            "w": 12,
                            "h": 8,
                            "floor": "hg-f18-ter-guild-parquet-floor",
                            "wall": "hg-f18-in-wall-auction",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-executive-bookshelf", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-trophy-monster-head", "x": 5, "y": 1},
                                {"t": "o", "id": "hg-f18-in-espresso-wet-bar", "x": 8, "y": 2},
                                {"t": "o", "id": "hg-in-guildmaster-desk", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-f18-in-vip-contract-table", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "hg_raid_briefing": [
                {
                    "map": "hg-raid-briefing",
                    "kinds": ["gate_command_room", "squad_locker_gym"],
                    "rooms": [
                        {
                            "kind": "gate_command_room",
                            "w": 13,
                            "h": 9,
                            "floor": "hg-f18-ter-containment-tarmac",
                            "wall": "hg-f18-in-wall-armory",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-server-mainframe-rack", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-world-gate-wallmap", "x": 5, "y": 1},
                                {"t": "o", "id": "hg-f18-in-drone-feed-monitors", "x": 9, "y": 2},
                                {"t": "o", "id": "hg-in-raid-holo-table", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-f18-in-tactical-briefing-rows", "x": 7, "y": 6},
                            ],
                        },
                        {
                            "kind": "squad_locker_gym",
                            "w": 12,
                            "h": 8,
                            "floor": "hg-f18-ter-sterile-lab-floor",
                            "wall": "hg-f18-in-wall-armory",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-squad-gear-lockers", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-hunter-bunk-pod", "x": 5, "y": 2},
                                {"t": "o", "id": "hg-f18-in-gravity-chamber-pod", "x": 9, "y": 2},
                                {"t": "o", "id": "hg-f18-in-heavy-weight-rack", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-in-training-dps-dummy", "x": 8, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "hg_rune_armory": [
                {
                    "map": "hg-rune-armory",
                    "kinds": ["rune_forge_hall", "weapon_showcase"],
                    "rooms": [
                        {
                            "kind": "rune_forge_hall",
                            "w": 13,
                            "h": 8,
                            "floor": "hg-ter-abyss-slate",
                            "wall": "hg-f18-in-wall-armory",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-mana-furnace-core", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-weapon-wall-display", "x": 5, "y": 1},
                                {"t": "o", "id": "hg-in-mana-refiner", "x": 9, "y": 2},
                                {"t": "o", "id": "hg-f18-in-rune-engraving-bench", "x": 4, "y": 5},
                            ],
                        },
                        {
                            "kind": "weapon_showcase",
                            "w": 12,
                            "h": 8,
                            "floor": "hg-f18-ter-guild-parquet-floor",
                            "wall": "hg-f18-in-wall-armory",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-armor-mannequin-trio", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-in-artifact-glass-case", "x": 5, "y": 2},
                                {"t": "o", "id": "hg-f18-in-gun-relic-cabinet", "x": 9, "y": 2},
                                {"t": "o", "id": "hg-f18-in-legendary-sword-stand", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-f18-in-smuggler-crate-table", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "hg_relic_exchange": [
                {
                    "map": "hg-relic-exchange",
                    "kinds": ["relic_auction_hall", "crystal_teller_vault"],
                    "rooms": [
                        {
                            "kind": "relic_auction_hall",
                            "w": 13,
                            "h": 9,
                            "floor": "hg-f18-ter-guild-parquet-floor",
                            "wall": "hg-f18-in-wall-auction",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-auction-rostrum-stage", "x": 4, "y": 2},
                                {"t": "o", "id": "hg-f18-in-sealed-relic-pedestal", "x": 1, "y": 3},
                                {"t": "o", "id": "hg-f18-in-command-podium", "x": 10, "y": 3},
                                {"t": "o", "id": "hg-f18-in-velvet-bidding-seats", "x": 2, "y": 6},
                                {"t": "o", "id": "hg-f18-in-leather-booth-set", "x": 8, "y": 6},
                            ],
                        },
                        {
                            "kind": "crystal_teller_vault",
                            "w": 12,
                            "h": 8,
                            "floor": "hg-ter-guild-marble",
                            "wall": "hg-f18-in-wall-auction",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-armored-vault-door", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-crystal-ticker-board", "x": 4, "y": 1},
                                {"t": "o", "id": "hg-f18-in-bullion-safe-rack", "x": 8, "y": 2},
                                {"t": "o", "id": "hg-f18-in-teller-glass-booth", "x": 1, "y": 5},
                                {"t": "o", "id": "hg-f18-in-appraisal-counter", "x": 6, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "hg_hunter_ward": [
                {
                    "map": "hg-hunter-ward",
                    "kinds": ["mana_trauma_ward", "elixir_alchemy_lab"],
                    "rooms": [
                        {
                            "kind": "mana_trauma_ward",
                            "w": 12,
                            "h": 8,
                            "floor": "hg-f18-ter-sterile-lab-floor",
                            "wall": "hg-f18-in-wall-clinic",
                            "items": [
                                {"t": "o", "id": "hg-in-healing-pod", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-mana-iv-ward-bed", "x": 5, "y": 2},
                                {"t": "o", "id": "hg-f18-in-bio-scan-gantry", "x": 8, "y": 2},
                                {"t": "o", "id": "hg-f18-in-nurse-triage-desk", "x": 2, "y": 5},
                                {"t": "o", "id": "hg-f18-in-privacy-curtain-screen", "x": 7, "y": 5},
                            ],
                        },
                        {
                            "kind": "elixir_alchemy_lab",
                            "w": 11,
                            "h": 8,
                            "floor": "hg-f18-ter-sterile-lab-floor",
                            "wall": "hg-f18-in-wall-lab",
                            "items": [
                                {"t": "o", "id": "hg-f18-in-elixir-storage-fridge", "x": 1, "y": 2},
                                {"t": "o", "id": "hg-f18-in-bounty-poster-wall", "x": 4, "y": 1},
                                {"t": "o", "id": "hg-f18-in-centrifuge-potion-bench", "x": 6, "y": 4},
                                {"t": "o", "id": "hg-f18-in-slate-runner-rug", "x": 2, "y": 5},
                            ],
                        },
                    ],
                }
            ],
        },
    },
    "occult_zombie": {
        "source": "scripts/content/ogv2-gold-wave3/bake_wave3_all.py — K-오컬트·도심 격리 Carbon 골드 방 견본",
        "programs": {
            "oz_hospital": [
                {
                    "map": "oz-hospital-ward",
                    "kinds": ["quarantine_icu_ward", "autopsy_morgue"],
                    "rooms": [
                        {
                            "kind": "quarantine_icu_ward",
                            "w": 13,
                            "h": 9,
                            "floor": "oz-ter-ward-tile",
                            "wall": "oz-in-wall-hospital",
                            "items": [
                                {"t": "o", "id": "oz-in-broken-med-cabinet", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-icu-curtain-bed", "x": 5, "y": 2},
                                {"t": "o", "id": "oz-f18-in-xray-lightboard", "x": 9, "y": 1},
                                {"t": "o", "id": "oz-in-operating-table-light", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-in-gurney-iv-stand", "x": 8, "y": 5},
                            ],
                        },
                        {
                            "kind": "autopsy_morgue",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-ter-ward-tile",
                            "wall": "oz-in-wall-hospital",
                            "items": [
                                {"t": "o", "id": "oz-in-morgue-coolers", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-vaccine-centrifuge-bench", "x": 6, "y": 2},
                                {"t": "o", "id": "oz-f18-in-biohazard-autoclave", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-surgical-tray-cart", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "oz_shaman": [
                {
                    "map": "oz-shaman-sanctum",
                    "kinds": ["spirit_gut_hall", "talisman_archive"],
                    "rooms": [
                        {
                            "kind": "spirit_gut_hall",
                            "w": 12,
                            "h": 8,
                            "floor": "oz-ter-shrine-wood",
                            "wall": "oz-in-wall-shrine",
                            "items": [
                                {"t": "o", "id": "oz-in-shaman-main-altar", "x": 3, "y": 2},
                                {"t": "o", "id": "oz-f18-in-spirit-bell-sword-rack", "x": 9, "y": 2},
                                {"t": "o", "id": "oz-f18-in-gut-ritual-straw-mat", "x": 4, "y": 4},
                                {"t": "o", "id": "oz-f18-in-brass-candle-stand-pair", "x": 1, "y": 4},
                                {"t": "o", "id": "oz-f18-in-memorial-incense-table", "x": 7, "y": 5},
                            ],
                        },
                        {
                            "kind": "talisman_archive",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-ter-shrine-wood",
                            "wall": "oz-in-wall-shrine",
                            "items": [
                                {"t": "o", "id": "oz-in-cursed-jar-cabinet", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-folding-curse-screen", "x": 5, "y": 2},
                                {"t": "o", "id": "oz-in-talisman-desk", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-divination-coin-cushion", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "oz_subway": [
                {
                    "map": "oz-subway-shelter",
                    "kinds": ["metro_survivor_camp", "villa_safe_room"],
                    "rooms": [
                        {
                            "kind": "metro_survivor_camp",
                            "w": 14,
                            "h": 9,
                            "floor": "oz-f18-ter-subway-concourse-tile",
                            "wall": "oz-f18-in-wall-subway",
                            "items": [
                                {"t": "o", "id": "oz-in-shelter-pop-tent", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-subway-route-wallmap", "x": 5, "y": 1},
                                {"t": "o", "id": "oz-f18-in-ticket-booth-shutter", "x": 9, "y": 2},
                                {"t": "o", "id": "oz-in-survivor-radio-map", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-camp-stove-pot-set", "x": 7, "y": 5},
                                {"t": "o", "id": "oz-in-supply-water-stack", "x": 10, "y": 6},
                            ],
                        },
                        {
                            "kind": "villa_safe_room",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-f18-ter-school-wood-floor",
                            "wall": "oz-f18-in-wall-school",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-boarded-window-wall", "x": 2, "y": 1},
                                {"t": "o", "id": "oz-f18-in-kimchi-fridge-pair", "x": 7, "y": 2},
                                {"t": "o", "id": "oz-f18-in-survivor-sleeping-mats", "x": 1, "y": 4},
                                {"t": "o", "id": "oz-f18-in-craft-weapon-workbench", "x": 6, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "oz_classroom": [
                {
                    "map": "oz-cursed-classroom",
                    "kinds": ["barricaded_classroom", "school_science_room"],
                    "rooms": [
                        {
                            "kind": "barricaded_classroom",
                            "w": 13,
                            "h": 9,
                            "floor": "oz-f18-ter-school-wood-floor",
                            "wall": "oz-f18-in-wall-school",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-chalkboard-podium", "x": 2, "y": 2},
                                {"t": "o", "id": "oz-f18-in-school-steel-lockers", "x": 8, "y": 2},
                                {"t": "o", "id": "oz-f18-in-student-desk-cluster", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-desk-chair-barricade", "x": 7, "y": 5},
                            ],
                        },
                        {
                            "kind": "school_science_room",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-f18-ter-school-wood-floor",
                            "wall": "oz-f18-in-wall-school",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-anatomy-model-cabinet", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-pa-broadcast-console", "x": 6, "y": 2},
                                {"t": "o", "id": "oz-f18-in-occult-circle-rug", "x": 3, "y": 4},
                                {"t": "o", "id": "oz-f18-in-infirmary-cot-screen", "x": 7, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "oz_looted_mart": [
                {
                    "map": "oz-looted-mart-in",
                    "kinds": ["ransacked_mart_aisle", "pharmacy_backroom"],
                    "rooms": [
                        {
                            "kind": "ransacked_mart_aisle",
                            "w": 13,
                            "h": 8,
                            "floor": "oz-f18-ter-subway-concourse-tile",
                            "wall": "oz-f18-in-wall-mart",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-dairy-beverage-cooler", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-ransacked-gondola-shelf", "x": 6, "y": 2},
                                {"t": "o", "id": "oz-f18-in-toppled-shopping-carts", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-mart-checkout-lane", "x": 7, "y": 5},
                            ],
                        },
                        {
                            "kind": "pharmacy_backroom",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-ter-ward-tile",
                            "wall": "oz-f18-in-wall-mart",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-pharmacy-pill-counter", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-convenience-cup-noodle-bar", "x": 6, "y": 2},
                                {"t": "o", "id": "oz-f18-in-cardboard-box-pallet", "x": 3, "y": 5},
                            ],
                        },
                    ],
                }
            ],
            "oz_police_outpost": [
                {
                    "map": "oz-police-outpost",
                    "kinds": ["police_dispatch_armory", "holding_cell_block"],
                    "rooms": [
                        {
                            "kind": "police_dispatch_armory",
                            "w": 12,
                            "h": 8,
                            "floor": "oz-ter-ward-tile",
                            "wall": "oz-f18-in-wall-police",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-gun-riot-gear-cage", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-quarantine-map-whiteboard", "x": 5, "y": 1},
                                {"t": "o", "id": "oz-f18-in-cctv-monitor-rack", "x": 8, "y": 2},
                                {"t": "o", "id": "oz-f18-in-police-dispatch-desk", "x": 2, "y": 5},
                                {"t": "o", "id": "oz-f18-in-evidence-steel-cabinet", "x": 8, "y": 5},
                            ],
                        },
                        {
                            "kind": "holding_cell_block",
                            "w": 11,
                            "h": 8,
                            "floor": "oz-f18-ter-subway-concourse-tile",
                            "wall": "oz-f18-in-wall-police",
                            "items": [
                                {"t": "o", "id": "oz-f18-in-holding-cell-bars", "x": 1, "y": 2},
                                {"t": "o", "id": "oz-f18-in-fire-turnout-gear-rack", "x": 7, "y": 2},
                                {"t": "o", "id": "oz-f18-in-interrogation-table", "x": 4, "y": 5},
                            ],
                        },
                    ],
                }
            ],
        },
    },
}


def load_palette(slug: str) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    p = ROOT / "harness" / "object-gen-v2" / "palettes" / f"{slug}.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for rname, hexes in doc["ramps"].items():
        lst = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            allowed.add(rgb)
            lst.append((*rgb, 255))
        ramps[rname] = lst
    return ramps, allowed


def _oklab_l(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    def _lin(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rl, gl, bl = _lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2])
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (
        (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0,
        (1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_) * 0.45 + 0.0,
        (0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_) * 100.0,
    )


def make_soft_shader(allowed_rgb: set[tuple[int, int, int]]):
    lab_by_rgb = {rgb: _oklab_l(rgb) for rgb in sorted(allowed_rgb)}
    soft_dark_map: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for rgb, lab in lab_by_rgb.items():
        best = (999.0, rgb)
        for rgb2, lab2 in lab_by_rgb.items():
            dl = lab[0] - lab2[0]
            if 2.0 <= dl <= 7.5:
                sc = abs(dl - 4.0) + math.hypot(lab[1] - lab2[1], lab[2] - lab2[2]) * 0.8
                if sc < best[0]:
                    best = (sc, rgb2)
        soft_dark_map[rgb] = best[1]

    def _soft_shade(arr: np.ndarray, *, rows: int = 0, cols: int = 0) -> np.ndarray:
        out = arr.copy()
        for y in range(out.shape[0]):
            for x in range(out.shape[1]):
                if out[y, x, 3] and ((rows and y < rows) or (cols and x < cols)):
                    rgb_k = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                    out[y, x, :3] = soft_dark_map.get(rgb_k, rgb_k)
        return out

    return _soft_shade


def ensure_partition_doors(slug: str, pfx: str, ramps: dict, door_ramps: tuple[str, str, str]) -> tuple[Path, Path]:
    doors_dir = ROOT / "tiledata" / slug / "ogv2-f180" / "doors"
    doors_dir.mkdir(parents=True, exist_ok=True)
    for dname in (f"{pfx}-f18-in-door.png", f"{pfx}-f18-in-sidedoor.png"):
        stale = ROOT / "tiledata" / slug / "ogv2-f180" / "pieces" / dname
        if stale.is_file():
            stale.unlink()
    d_h = doors_dir / f"{pfx}-f18-in-door.png"
    d_v = doors_dir / f"{pfx}-f18-in-sidedoor.png"
    r_main, r_trim, r_acc = door_ramps
    c_out = ramps["kuro"][0]
    c_hi = ramps[r_main][min(4, len(ramps[r_main]) - 1)]
    c_mid = ramps[r_main][min(2, len(ramps[r_main]) - 1)]
    c_sill1 = ramps[r_trim][min(3, len(ramps[r_trim]) - 1)]
    c_sill2 = ramps[r_trim][min(1, len(ramps[r_trim]) - 1)]
    c_acc = ramps[r_acc][min(4, len(ramps[r_acc]) - 1)]

    im_h = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    px = im_h.load()
    assert px is not None
    for y in range(6, 16):
        for x in range(16):
            if y in (6, 15) or x in (0, 15):
                px[x, y] = c_out
            elif y == 10 and 4 <= x <= 11:
                px[x, y] = c_acc
            else:
                px[x, y] = c_hi if y < 11 else c_mid
    for y in range(16, 48):
        for x in (0, 1, 2, 13, 14, 15):
            if x in (0, 15) or y == 47:
                px[x, y] = c_out
            elif x in (2, 13) and 20 <= y <= 42:
                px[x, y] = c_acc if y % 4 != 0 else c_out
            else:
                px[x, y] = c_hi if x < 8 else c_mid
    for x in range(3, 13):
        px[x, 45] = c_sill1
        px[x, 46] = c_sill2
        px[x, 47] = c_out
    im_h.save(d_h)

    im_v = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    pxv = im_v.load()
    assert pxv is not None
    for y in range(4, 32):
        for x in range(4, 12):
            if x in (4, 11) or y in (4, 31):
                pxv[x, y] = c_out
            elif y == 14 and 6 <= x <= 9:
                pxv[x, y] = c_acc
            else:
                pxv[x, y] = c_hi if x < 8 else c_mid
    for y in range(32, 48):
        for x in range(5, 11):
            pxv[x, y] = c_sill1 if (x + y) % 2 == 0 else c_sill2
    im_v.save(d_v)
    return d_h, d_v


def make_procedural_edge_sheet(ramps: dict, ramp_hi: str, ramp_mid: str) -> Image.Image:
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = im.load()
    assert px is not None
    c_out = ramps["kuro"][0]
    c_hi = ramps[ramp_hi][min(5, len(ramps[ramp_hi]) - 1)]
    c_mid = ramps[ramp_mid][min(3, len(ramps[ramp_mid]) - 1)]
    c_sh = ramps[ramp_mid][min(1, len(ramps[ramp_mid]) - 1)]
    for y in range(8, 40):
        for x in range(8, 40):
            if 16 <= x < 32 and 16 <= y < 32:
                continue
            d_out = min(x - 8, 39 - x, y - 8, 39 - y)
            d_in = min(
                abs(x - 16) if x < 16 else (abs(x - 31) if x >= 32 else 99),
                abs(y - 16) if y < 16 else (abs(y - 31) if y >= 32 else 99),
            )
            if d_out == 0 or d_in == 0:
                px[x, y] = c_out
            elif d_out == 1 or d_in == 1:
                px[x, y] = c_hi if (x < 32 and y < 32) else c_sh
            else:
                px[x, y] = c_mid if ((x + y) % 4 != 0) else c_sh
    return im


def beodeul_edge_cell(e: Image.Image, b: int, d: int, void_rgba: tuple[int, int, int, int]) -> Image.Image:
    out = Image.new("RGBA", (T, T), void_rgba)
    top, bot = e.crop((16, 8, 32, 16)), e.crop((16, 32, 32, 40))
    left, right = e.crop((8, 16, 16, 32)), e.crop((32, 16, 40, 32))
    post = {
        "nw": e.crop((8, 8, 16, 16)),
        "ne": e.crop((32, 8, 40, 16)),
        "sw": e.crop((8, 32, 16, 40)),
        "se": e.crop((32, 32, 40, 40)),
    }
    S, N, W, E = b & 1, b & 2, b & 4, b & 8
    if S:
        out.paste(top, (0, 8), top)
    if N:
        out.paste(bot, (0, 0), bot)
    if E:
        out.paste(left, (8, 0), left)
    if W:
        out.paste(right, (0, 0), right)
    for q, (ox, oy), on in (
        ("nw", (8, 8), (S and E) or (d & 2)),
        ("ne", (0, 8), (S and W) or (d & 1)),
        ("sw", (8, 0), (N and E) or (d & 8)),
        ("se", (0, 0), (N and W) or (d & 4)),
    ):
        if on:
            out.paste(post[q], (ox, oy), post[q])
    return out


def beodeul_corner_keys() -> list[tuple[int, int]]:
    keys = []
    for b in range(32):
        S, N, W, E = b & 1, b & 2, b & 4, b & 8
        ok = [bit for bit, (p, q) in ((1, (S, W)), (2, (S, E)), (4, (N, W)), (8, (N, E))) if not p and not q]
        for d in range(1, 16):
            if d and all((d & bit) == 0 or bit in ok for bit in (1, 2, 4, 8)):
                keys.append((b, d))
    return keys


def norm_rgba(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    arr[arr[:, :, 3] == 0] = [0, 0, 0, 0]
    return Image.fromarray(arr, "RGBA")


def load_f180_items(slug: str) -> list[dict]:
    base = ROOT / "tiledata" / slug / "ogv2-f180"
    pieces_dir = base / "pieces"
    merged: list[dict] = []
    seen: set[str] = set()
    for mp in sorted(base.glob("meta_v*.json")):
        raw = json.loads(mp.read_text(encoding="utf-8"))
        entries = raw["items"] if isinstance(raw, dict) and "items" in raw else raw
        for entry in entries:
            pid = entry["id"]
            if pid in seen:
                continue
            seen.add(pid)
            png = pieces_dir / f"{pid}.png"
            assert png.is_file(), f"Missing {png} (referenced in {mp.name})"
            e = dict(entry)
            e.setdefault("type", e.get("kind", "prop"))
            if e["type"] in ("terrain", "ground_deco"):
                e.setdefault("place", "ground")
            e.setdefault("description", e.get("summary") or e.get("name", pid))
            e["_png"] = png
            merged.append(e)
    return merged


def compile_ogv2_pack(slug: str, title: str, items: list[dict]) -> None:
    base = ROOT / "tiledata" / slug / "ogv2-f180"
    pack_type_map = {
        "terrain": "terrain",
        "ground_deco": "prop",
        "building": "building",
        "structure": "structure",
        "landmark": "structure",
        "vehicle": "vehicle",
        "prop": "prop",
        "small_prop": "prop",
        "furniture": "prop",
        "tall_furniture": "tall_furniture",
        "low_furniture": "low_furniture",
        "wall_mounted": "wall_mounted",
        "organic": "organic",
        "container": "container",
    }
    spec_items = []
    for it in items:
        w, h = int(it["w"]), int(it["h"])
        is_ground = it.get("place") == "ground"
        is_blocked = it.get("passage") == "blocked"
        hang = bool(it.get("hang"))
        if is_ground and not is_blocked:
            place, block = "ground", []
        elif is_ground and is_blocked:
            place, block = "ground", [[x, y] for y in range(h) for x in range(w)]
        elif hang:
            place, block = None, []
        else:
            place, block = None, [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]
        d: dict = {
            "id": it["id"],
            "name": it["name"],
            "type": pack_type_map.get(it["type"], "prop"),
            "w": w,
            "h": h,
            "tags": it.get("tags", [slug]),
            "words": [it["name"], it["id"]],
            "description": it["description"],
            "block": block,
        }
        if place:
            d["place"] = place
        if is_blocked:
            d["passage"] = "blocked"
        spec_items.append(d)

    spec_doc = {
        "packId": f"{slug}-ogv2-f180",
        "title": title,
        "summary": f"Carbon Medium Gold-Standard 3/4 {slug} Floor-180 pack ({len(spec_items)} sprites, {slug}.json)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": f"../../../harness/object-gen-v2/palettes/{slug}.json",
        "piecesDir": "pieces",
        "items": spec_items,
    }
    spec_path = base / "spec.json"
    spec_path.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Clean stale blobs before packing so git tracks exact active blobs
    blobs_dir = base / "dist-pack" / "blobs"
    if blobs_dir.is_dir():
        for old_b in blobs_dir.glob("*.png"):
            old_b.unlink()

    env = {**os.environ, "PYTHONPATH": str(ROOT / "harness" / "object-gen-v2")}
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "sheet", str(base / "pieces"), "--out", str(base / "qa")],
        cwd=ROOT,
        env=env,
        check=True,
    )
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "pack", str(spec_path), "--out", str(base / "dist-pack")],
        cwd=ROOT,
        env=env,
        check=True,
    )


def update_waiver(selected_tracks: list[str]) -> tuple[int, int]:
    existing_items: dict[str, dict] = {}
    if WAIVER_PATH.is_file():
        old_doc = json.loads(WAIVER_PATH.read_text(encoding="utf-8"))
        for x in old_doc.get("items", []):
            existing_items[x["label"]] = x

    for tid in selected_tracks:
        cfg = TRACKS[tid]
        slug = cfg["slug"]
        pfx = cfg["pfx"]
        ramps, allowed = load_palette(slug)
        d_h, d_v = ensure_partition_doors(slug, pfx, ramps, cfg["door_ramps"])
        items = load_f180_items(slug)
        for it in items:
            p = it["_png"]
            im = Image.open(p).convert("RGBA")
            arr = np.asarray(im)
            semi = int(((arr[:, :, 3] > 0) & (arr[:, :, 3] < 255)).sum())
            assert semi == 0, f"{p}: semi={semi}"
            vis = arr[:, :, 3] == 255
            pb = int(((arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0) & vis).sum())
            assert pb == 0, f"{p}: pure_black={pb}"
            off = {tuple(int(v) for v in c) for c in arr[vis][:, :3].tolist()} - allowed
            assert not off, f"{p}: off_palette={off}"
            lbl = f"{tid}/ogv2-f180/{it['id']}"
            existing_items[lbl] = {
                "pixelSha256": OG.pixel_sha256(str(p)),
                "kind": OG_KIND_MAP.get(it["type"], "front_prop"),
                "label": lbl,
                "width": im.width,
                "height": im.height,
            }
        for dp in (d_h, d_v):
            im = Image.open(dp).convert("RGBA")
            lbl = f"{tid}/ogv2-f180/{dp.stem}"
            existing_items[lbl] = {
                "pixelSha256": OG.pixel_sha256(str(dp)),
                "kind": "wall_structure",
                "label": lbl,
                "width": im.width,
                "height": im.height,
            }

    WAIVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    waiver_doc = {
        "schema": "oprn-object-gate-owner-waiver/1",
        "id": WAIVER_ID,
        "owner": "다음 테마 및 다국어간판 전부 진행해 (2026-12-01)",
        "decidedAt": "2026-12-01",
        "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 직접 지시 (2026-12-01)",
        "contexts": ["bundle", "shared"],
        "note": "Floor-180 Wave-3 골드 증설 3종(farm_valley, hunter_gate, occult_zombie) Carbon Medium 피스·실내 문틀 일괄 (pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
        "items": [existing_items[k] for k in sorted(existing_items.keys())],
    }
    WAIVER_PATH.write_text(json.dumps(waiver_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    waived_cnt = passed_cnt = 0
    for tid in selected_tracks:
        slug = TRACKS[tid]["slug"]
        for it in load_f180_items(slug):
            p = str(it["_png"])
            gk = OG_KIND_MAP.get(it["type"], "front_prop")
            why = OG.refusal(p, kind=gk, context="bundle")
            assert why is None, f"Blocked in object_gate: {p} -> {why}"
            sha = OG.pixel_sha256(p)
            if OG.read_owner_waiver(sha):
                waived_cnt += 1
            else:
                passed_cnt += 1
    return passed_cnt, waived_cnt


def is_lower_wall_like(pid: str, item_type: str) -> bool:
    if item_type == "building":
        return True
    tokens = ("-wall-", "-fence-", "-gate", "-bridge", "-stair", "-arch", "-barricade", "-hongsalmun")
    return any(tok in pid for tok in tokens)


def build_kit_and_slots(it: dict, pfx: str, themes_ko: list[str], alloc_slot) -> tuple[dict, list[int], str]:
    pid = it["id"]
    ko = it["name"]
    desc = it["description"]
    w, h = int(it["w"]), int(it["h"])
    itype = it["type"]
    is_ground = it.get("place") == "ground"
    is_blocked = it.get("passage") == "blocked"
    hang = bool(it.get("hang"))
    im = Image.open(it["_png"]).convert("RGBA")
    assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"

    if is_ground:
        gtids: list[int] = []
        krows = []
        for ry in range(h):
            los = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not cell.getbbox():
                    los.append(-1)
                    continue
                tid = alloc_slot(
                    f"{pfx}:f18:ter:{pid}:{ry}_{rx}",
                    cell,
                    SOLID if is_blocked else PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "water" if is_blocked else ("terrain" if itype == "terrain" else "prop"),
                        "passage": "solid" if is_blocked else "passable",
                        "defaultLayer": "lower",
                        "tags": [pfx, "바닥", *it.get("tags", []), ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if itype == "terrain" else "fixed",
                    },
                )
                gtids.append(tid)
                los.append(tid)
            krows.append({"tiles": los, "upperTiles": [-1] * w})

        kit_obj = {
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "바탕 지형 또는 바닥 장식(lower)으로 배치한다.",
                "tags": [pfx, "object-gen-v2", "바닥", *it.get("tags", [])],
                "role": "water" if is_blocked else ("terrain" if itype == "terrain" else "prop"),
                "repeatability": "repeat" if itype == "terrain" else "fixed",
                "layerHome": "lower",
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
            },
        }
        return kit_obj, gtids, "ground"

    split_lower = is_lower_wall_like(pid, itype)
    is_bridge = "bridge" in pid
    is_arch_gantry = any(x in pid for x in ("arch", "hongsalmun", "containment", "scanner-gate"))
    arr_full = np.asarray(im)

    # Detect open archway columns where bottom 2 rows are transparent so overhead beams never block passage!
    open_lane_cols: set[int] = set()
    if is_arch_gantry and h >= 3:
        for rx in range(w):
            bot_alpha = arr_full[(h - 2) * T : h * T, rx * T : (rx + 1) * T, 3]
            if not bot_alpha.any():
                open_lane_cols.add(rx)

    used_tids: list[int] = []
    has_lo = False
    has_up = False
    krows = []

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())

            if hang:
                is_pass = True
            elif rx in open_lane_cols:
                is_pass = True
            elif is_bridge:
                is_pass = (0 < ry < h - 1 if h >= 3 else True) if w >= h else (0 < rx < w - 1 if w >= 3 else True)
            elif is_arch_gantry and ry >= h - 2 and (w // 2 - 1 <= rx <= w // 2):
                is_pass = True
            elif itype == "building":
                is_pass = ry == 0 and not fully_opaque
            else:
                is_pass = ry == 0 and h >= 2 and not fully_opaque

            put_lower = split_lower and fully_opaque and not hang and (rx not in open_lane_cols)
            layer_str = "lower" if put_lower else "upper"
            role_str = "building" if itype == "building" else ("wall" if "-wall-" in pid else "prop")
            meta_obj: dict = {
                "label": f"{ko} ({rx+1},{ry+1})",
                "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": role_str,
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [pfx, role_str, *it.get("tags", []), ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if "-wall-" in pid else "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            tid = alloc_slot(
                f"{pfx}:f18:kit:{pid}:{ry}_{rx}",
                cell,
                PASS if is_pass else SOLID,
                "upper" if (layer_str == "upper" and is_pass) else "lower",
                meta_obj,
            )
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    parts: list[dict] = []
    ai_block: dict = {
        "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
        "placementRules": "위층 오브젝트 또는 건물 키트로 스탬프 배치한다.",
        "tags": [pfx, "object-gen-v2", *it.get("tags", [])],
        "role": "building" if itype == "building" else "prop",
        "repeatability": "repeat" if "-wall-" in pid else "fixed",
        "layerHome": "mixed" if (has_lo and has_up) else ("lower" if has_lo else "upper"),
        "themes": themes_ko,
        "origin": "ai",
        "confidence": "high",
    }

    if itype == "building":
        door_info = it.get("doorway") or it.get("door")
        ddx = int(door_info["dx"]) if isinstance(door_info, dict) and "dx" in door_info else w // 2
        ddy = int(door_info["dy"]) if isinstance(door_info, dict) and "dy" in door_info else h - 1
        dw = int(door_info.get("w", 1)) if isinstance(door_info, dict) else 1
        parts.append({"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "정문 출입구"})
        ai_block["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]

    sign_slot = it.get("signSlot")
    if isinstance(sign_slot, dict):
        parts.append({
            "id": "sign",
            "kind": "sign",
            "dx": int(sign_slot["dx"]),
            "dy": int(sign_slot["dy"]),
            "w": int(sign_slot["w"]),
            "h": int(sign_slot["h"]),
            "note": "다국어 간판 오버레이 슬롯",
        })

    kit_obj = {
        "id": pid,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": ai_block,
    }
    if parts:
        kit_obj["parts"] = parts

    return kit_obj, used_tids, ai_block["layerHome"]


def build_roomspec_and_templates(
    cfg: dict,
    f180_items: list[dict],
    alloc_slot,
) -> tuple[dict, dict]:
    tid_name = cfg["tileset_id"]
    slug = cfg["slug"]
    pfx = cfg["pfx"]
    ramps, allowed_rgb = load_palette(slug)
    soft_shade = make_soft_shader(allowed_rgb)

    w12_base = ROOT / "tiledata" / slug / "ogv2-w12"
    w12_spec = json.loads((w12_base / "spec.json").read_text(encoding="utf-8"))["items"]
    w12_by_id = {it["id"]: it for it in w12_spec}
    f180_by_id = {it["id"]: it for it in f180_items}

    # 1. Indoor Floors (w12 indoor floors + f180 4x4 terrains)
    rs_floors: collections.OrderedDict[str, dict] = collections.OrderedDict()
    floor_sources: list[tuple[str, str, Path]] = []
    for fid in cfg["w12_floors"]:
        it = w12_by_id[fid]
        floor_sources.append((fid, it["name"], w12_base / "pieces" / f"{fid}.png"))
    for it in f180_items:
        if it["type"] == "terrain" and int(it["w"]) == 4 and int(it["h"]) == 4 and it.get("passage") != "blocked":
            floor_sources.append((it["id"], it["name"], it["_png"]))

    for fid, ko_name, png_path in floor_sources:
        src = np.array(Image.open(png_path).convert("RGBA"))
        cols, rows = src.shape[1] // T, src.shape[0] // T
        ftiles = []
        for cy in range(rows):
            for cx in range(cols):
                base = src[cy * T : (cy + 1) * T, cx * T : (cx + 1) * T]
                v0 = base
                v1 = soft_shade(base, rows=2)
                v2 = soft_shade(base, cols=2)
                v3 = soft_shade(v1, cols=2)
                for sh_i, varr in enumerate((v0, v1, v2, v3)):
                    slot = alloc_slot(
                        f"{pfx}:rs:flr:{fid}:{cy}_{cx}_{sh_i}",
                        Image.fromarray(varr, "RGBA"),
                        PASS,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{cy+1}, 그림자 {sh_i})",
                            "description": f"{tid_name} 방 짓기 4×4 실내 바닥 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": [pfx, "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    ftiles.append(slot)
        rs_floors[fid] = {"ko": ko_name, "cols": cols, "rows": rows, "tiles": ftiles}

    # 2. Indoor Walls (w12 walls cropped to 48x32 + f180 3x2 in-wall-* items)
    rs_walls: collections.OrderedDict[str, dict] = collections.OrderedDict()
    wall_sources: list[tuple[str, str, Image.Image]] = []
    for wid, wko in cfg["w12_walls"]:
        wp = w12_base / "pieces" / f"{wid}.png"
        wim = Image.open(wp).convert("RGBA")
        # Take clean 48x32 upper+lower wall face (top 32px or bottom 32px if height=48: rows 1..2 are facade face)
        y0 = 16 if wim.height >= 48 else 0
        wall_sources.append((wid, wko, wim.crop((0, y0, 48, y0 + 32))))
    for it in f180_items:
        if "-in-wall-" in it["id"] and int(it["w"]) == 3 and int(it["h"]) == 2:
            wall_sources.append((it["id"], it["name"], Image.open(it["_png"]).convert("RGBA")))

    for wid, ko_name, wim in wall_sources:
        src = np.array(wim)
        # Ensure 100% opaque wall face (fill any transparent pixels with kuro[0])
        c_void = ramps["kuro"][0]
        mask0 = src[:, :, 3] == 0
        if mask0.any():
            src[mask0] = list(c_void)
        src_shaded = soft_shade(src, rows=2)
        wtiles = []
        for ry in range(2):
            for cx in range(3):
                cell = src_shaded[ry * T : (ry + 1) * T, cx * T : (cx + 1) * T]
                for west in (0, 1):
                    varr = soft_shade(cell, cols=2) if west else cell
                    slot = alloc_slot(
                        f"{pfx}:rs:wall:{wid}:{ry}_{cx}_{west}",
                        Image.fromarray(varr, "RGBA"),
                        SOLID,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{ry+1}{' 서쪽' if west else ''})",
                            "description": f"{tid_name} 방 짓기 3열 실내 벽면 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "wall",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": [pfx, "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    wtiles.append(slot)
        rs_walls[wid] = {"ko": ko_name, "cols": 3, "tiles": wtiles}

    # 3. Void & Ceiling Edges
    void_rgba = ramps["kuro"][0]
    void_tid = alloc_slot(
        f"{pfx}:rs:void",
        Image.new("RGBA", (T, T), void_rgba),
        SOLID,
        "lower",
        {
            "label": f"{tid_name} 실내 바깥 어둠(void)",
            "description": "방 밖 공허를 채우는 단색 어둠 칸.",
            "role": "wall",
            "passage": "solid",
            "defaultLayer": "lower",
            "tags": [pfx, "room-kit", "실내"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        },
    )

    rs_ceilings: collections.OrderedDict[str, list[int]] = collections.OrderedDict()
    rs_corners: collections.OrderedDict[str, dict[str, int]] = collections.OrderedDict()
    ckeys = beodeul_corner_keys()
    first_edge_id = cfg["edges"][0][0]
    for eid, r_hi, r_mid, ko_edge in cfg["edges"]:
        e_im = make_procedural_edge_sheet(ramps, r_hi, r_mid)
        rs_ceilings[eid] = [
            alloc_slot(
                f"{pfx}:rs:edge:{eid}:{b}",
                beodeul_edge_cell(e_im, b, 0, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} ({b})",
                    "description": f"방 둘레 8px 벽 윗면 테두리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": [pfx, "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b in range(32)
        ]
        rs_corners[eid] = {
            f"{b}:{d}": alloc_slot(
                f"{pfx}:rs:edge:{eid}:{b}:{d}",
                beodeul_edge_cell(e_im, b, d, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} 모서리 ({b}:{d})",
                    "description": f"방 둘레 8px 벽 윗면 모서리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": [pfx, "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b, d in ckeys
        }
    rs_ceilings = collections.OrderedDict([("default", rs_ceilings[first_edge_id]), *rs_ceilings.items()])
    rs_corners = collections.OrderedDict([("default", rs_corners[first_edge_id]), *rs_corners.items()])

    # 4. Partition Doors (`door` & `sidedoor`) + All Indoor Furniture (`w12` + `f180`)
    rs_objs: collections.OrderedDict[str, dict] = collections.OrderedDict()
    d_h_path, d_v_path = ensure_partition_doors(slug, pfx, ramps, cfg["door_ramps"])
    for did, dpath, dkind, dko in (
        (f"{pfx}-f18-in-door", d_h_path, "door", f"{tid_name} 실내 칸막이 열린 통로문"),
        (f"{pfx}-f18-in-sidedoor", d_v_path, "sidedoor", f"{tid_name} 실내 측면 열린 통로문"),
    ):
        dim = Image.open(dpath).convert("RGBA")
        dcells = []
        for ry in range(3):
            dy = ry if dkind == "door" else (ry - 2)
            sill = ry == 2
            slot = alloc_slot(
                f"{pfx}:rs:{dkind}:{did}:{ry}",
                dim.crop((0, ry * T, T, (ry + 1) * T)),
                PASS,
                "lower" if sill else "upper",
                {
                    "label": f"{dko} ({ry+1}/3)",
                    "description": f"{dko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "prop",
                    "passage": "passable",
                    "defaultLayer": "upper",
                    **({"locked": True} if sill else {}),
                    "layerBacking": "none",
                    "tags": [pfx, "실내", "문", dko],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            dcells.append([0, dy, slot, 2 if sill else 3])
        rs_objs[did] = {
            "ko": dko,
            "w": 1,
            "h": 0,
            "up": 0,
            "kind": dkind,
            "surface": False,
            "use": ["walk"],
            "desc": f"{dko} — 실내 칸막이 통로문.",
            "tags": ["문", "실내"],
            "place": "가로 칸막이 1칸 틈." if dkind == "door" else "세로 칸막이 3줄 틈의 통로 칸.",
            "category": f"{pfx}-door",
            "category_ko": "문",
            "cells": dcells,
        }

    indoor_sources: list[tuple[str, str, str, bool, bool, list[str], Path]] = []
    for it in w12_spec:
        oid = it["id"]
        if "-in-" in oid and "-in-wall-" not in oid:
            is_flat = "rug" in oid or it.get("place") == "ground"
            is_hang = it.get("type") == "wall_mounted"
            indoor_sources.append((oid, it["name"], it.get("description", it["name"]), is_flat, is_hang, it.get("tags", []), w12_base / "pieces" / f"{oid}.png"))
    for it in f180_items:
        oid = it["id"]
        if "-in-" in oid and "-in-wall-" not in oid:
            is_flat = it.get("place") == "ground" or "rug" in oid or "mat" in oid and it.get("type") == "ground_deco"
            is_hang = bool(it.get("hang")) or it.get("type") == "wall_mounted"
            indoor_sources.append((oid, it["name"], it.get("description", it["name"]), is_flat, is_hang, it.get("tags", []), it["_png"]))

    for oid, ko, desc, is_flat, is_hang, tags, png_path in indoor_sources:
        im = Image.open(png_path).convert("RGBA")
        w_px = im.width // T
        rows_px = im.height // T
        okind = "flat" if is_flat else ("hang" if is_hang else "floor")
        if okind in ("flat", "hang"):
            w, h, up = w_px, rows_px, 0
        else:
            up = T if rows_px >= 2 else 0
            w, h = w_px, max(1, rows_px - (up // T))
        top_dy = 0 if okind in ("hang", "flat") else -(up // T)
        cells = []
        for ry in range(rows_px):
            dy = top_dy + ry
            for rx in range(w_px):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                if okind == "flat":
                    slot = alloc_slot(
                        f"{pfx}:rs:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": [pfx, "실내", *tags, ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    cells.append([rx, dy, slot, 2])
                else:
                    is_walk = (okind == "hang") or (dy < 0)
                    layer = 3 if is_walk else 2
                    slot = alloc_slot(
                        f"{pfx}:rs:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS if is_walk else SOLID,
                        "upper",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable" if is_walk else "solid",
                            "defaultLayer": "upper",
                            "tags": [pfx, "실내", *tags, ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    cells.append([rx, dy, slot, layer])

        rs_objs[oid] = {
            "ko": ko,
            "w": w,
            "h": h,
            "up": up,
            "kind": okind,
            "surface": False,
            "use": ["walk"] if okind == "flat" else (["sleep"] if "bed" in oid or "bunk" in oid else ["search"]),
            "desc": desc,
            "tags": [tid_name, "indoor", *tags],
            "place": "실내 바닥 깔개(밟고 지나감)." if okind == "flat" else ("북쪽 벽면 걸이(y=1)." if okind == "hang" else "실내 바닥 배치."),
            "category": f"{pfx}-indoor",
            "category_ko": f"{tid_name} 실내 기물",
            "cells": cells,
        }

    # 5. Build & Validate RoomTemplates + RoomSpec.rooms & looks
    tpl_spec = ROOM_TEMPLATES_SPEC[tid_name]
    templates_list: list[dict] = []
    programs_out: dict[str, list[dict]] = {}
    rooms_kinds: dict[str, dict] = {}
    rooms_buildings: dict[str, str] = {}
    rooms_examples: list[list] = []

    for bldg_key, prog_list in tpl_spec["programs"].items():
        programs_out[bldg_key] = []
        rooms_buildings[bldg_key] = bldg_key
        for prog in prog_list:
            map_id = prog["map"]
            programs_out[bldg_key].append({"map": map_id, "kinds": prog["kinds"]})
            for rm in prog["rooms"]:
                rkind = rm["kind"]
                rw, rh = int(rm["w"]), int(rm["h"])
                rfloor = rm["floor"]
                rwall = rm["wall"]
                assert rfloor in rs_floors, f"{tid_name} template {map_id}:{rkind} missing floor {rfloor}"
                assert rwall in rs_walls, f"{tid_name} template {map_id}:{rkind} missing wall {rwall}"

                occupied_solid: set[tuple[int, int]] = set()
                counts: collections.Counter[str] = collections.Counter()
                for item in rm["items"]:
                    iid = item["id"]
                    ix, iy = int(item["x"]), int(item["y"])
                    assert iid in rs_objs, f"{tid_name} template {map_id}:{rkind} missing object {iid}"
                    obj_def = rs_objs[iid]
                    ow, oh, okind = int(obj_def["w"]), int(obj_def["h"]), obj_def["kind"]
                    assert 1 <= ix and ix + ow <= rw - 1, f"{map_id}:{rkind} {iid} x={ix} w={ow} out of rw={rw}"
                    if okind == "hang":
                        assert 1 <= iy and iy + oh <= 3, f"{map_id}:{rkind} hang {iid} y={iy} h={oh} invalid"
                    else:
                        assert 2 <= iy and iy + oh <= rh - 1, f"{map_id}:{rkind} {iid} y={iy} h={oh} out of rh={rh}"
                        if okind != "flat":
                            for cy in range(iy, iy + oh):
                                for cx in range(ix, ix + ow):
                                    assert (cx, cy) not in occupied_solid, (
                                        f"Overlap in {map_id}:{rkind} at ({cx},{cy}) for {iid}"
                                    )
                                    occupied_solid.add((cx, cy))
                    counts[iid] += 1

                tpl_id = f"{map_id}:{rkind}#0"
                templates_list.append({
                    "id": tpl_id,
                    "map": map_id,
                    "building": bldg_key,
                    "kind": rkind,
                    "w": rw,
                    "h": rh,
                    "floor": rfloor,
                    "wall": rwall,
                    "items": rm["items"],
                })
                rooms_kinds[rkind] = {"ko": rkind.replace("_", " "), "alias": [rkind, map_id]}
                rooms_examples.append([map_id, bldg_key, rkind, [[k, v] for k, v in counts.items()]])

    edge_keys = [e[0] for e in cfg["edges"]]
    looks_edge = {wid: edge_keys[i % len(edge_keys)] for i, wid in enumerate(rs_walls.keys())}
    default_wall = next(iter(rs_walls.keys()))
    looks_style = {"default": {default_wall: default_wall}}

    roomspec_doc = collections.OrderedDict([
        ("blank", -1),
        ("void", void_tid),
        ("floors", rs_floors),
        ("walls", rs_walls),
        ("ceilings", rs_ceilings),
        ("ceilingCorners", rs_corners),
        ("objects", rs_objs),
        ("tables", {}),
        ("lines", {}),
        ("daises", {}),
        ("goods", {}),
        ("looks", {"edge": looks_edge, "style": looks_style}),
        ("rooms", {"kinds": rooms_kinds, "buildings": rooms_buildings, "examples": rooms_examples}),
    ])
    templates_doc = {
        "version": 1,
        "source": tpl_spec["source"],
        "templates": {tid_name: templates_list},
        "programs": {tid_name: programs_out},
    }
    return roomspec_doc, templates_doc


def bake_one(tid_name: str) -> dict:
    cfg = TRACKS[tid_name]
    camel = cfg["camel"]
    slug = cfg["slug"]
    pfx = cfg["pfx"]
    themes_ko = cfg["themes_ko"]

    f180_items = load_f180_items(slug)
    compile_ogv2_pack(slug, cfg["pack_title"], f180_items)

    png_path = ROOT / "public" / "assets" / slug / f"{slug}-chipset.png"
    ts_path = ROOT / "src" / "assets" / f"{camel}Tileset.json"
    sh_path = ROOT / "src" / "assets" / f"{camel}Sheet.json"
    rs_path = ROOT / "src" / "assets" / f"{camel}RoomSpec.json"
    rt_path = ROOT / "src" / "assets" / f"{camel}RoomTemplates.json"
    pins_path = ROOT / "tiledata" / slug / "ogv2-f180" / "pins-append.json"

    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    old_sheet = Image.open(png_path).convert("RGBA")
    assert ts["tilesPerRow"] == COLS

    f180_ids = {it["id"] for it in f180_items}
    pins_doc = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {"version": 1, "baseCount": None, "cells": {}}
    if pins_doc.get("baseCount") is not None:
        base_count = int(pins_doc["baseCount"])
    else:
        base_count = int(ts["count"])
        pins_doc["baseCount"] = base_count

    own_cells: dict[str, int] = {k: int(v) for k, v in pins_doc.get("cells", {}).items() if int(v) >= base_count}
    next_tid = max([base_count] + [v + 1 for v in own_cells.values()])

    appended: dict[int, tuple[Image.Image, dict, str, dict]] = {}

    def alloc_slot(pin_key: str, cell_im: Image.Image, pobj: dict, prio: str, mobj: dict) -> int:
        nonlocal next_tid
        normed = norm_rgba(cell_im)
        if pin_key in own_cells:
            tid = own_cells[pin_key]
        else:
            tid = next_tid
            own_cells[pin_key] = tid
            next_tid += 1
        appended[tid] = (normed, pobj, prio, mobj)
        return tid

    # 1. Allocate all f180 kits
    new_kits: list[dict] = []
    grp_ter: list[int] = []
    grp_lo: list[int] = []
    grp_up: list[int] = []
    for it in f180_items:
        kit_obj, utids, lhome = build_kit_and_slots(it, pfx, themes_ko, alloc_slot)
        new_kits.append(kit_obj)
        if lhome == "ground":
            grp_ter.extend(utids)
        elif lhome == "lower":
            grp_lo.extend(utids)
        else:
            grp_up.extend(utids)

    # 2. Allocate RoomSpec & RoomTemplates
    roomspec_doc, templates_doc = build_roomspec_and_templates(cfg, f180_items, alloc_slot)

    # 3. Assemble final sheet & verify pin_diffs = 0 across 0..base_count-1
    final_count = next_tid
    final_rows = math.ceil(final_count / COLS)
    out_sheet = Image.new("RGBA", (COLS * T, final_rows * T), (0, 0, 0, 0))
    crop_h = min(old_sheet.height, math.ceil(base_count / COLS) * T)
    out_sheet.paste(old_sheet.crop((0, 0, COLS * T, crop_h)), (0, 0))

    passability = list(ts["passability"][:base_count]) + [dict(SOLID) for _ in range(final_count - base_count)]
    priority = list(ts["priority"][:base_count]) + ["lower" for _ in range(final_count - base_count)]
    terrain = list(ts["terrain"][:base_count]) + [0 for _ in range(final_count - base_count)]
    tile_meta = list(ts["tileMeta"][:base_count]) + [
        {"label": f"빈 칸 #{i}", "role": "void", "passage": "solid", "defaultLayer": "lower", "source": "bundled-default", "confidence": "high"}
        for i in range(base_count, final_count)
    ]

    for tid, (cim, pobj, prio, mobj) in appended.items():
        assert tid >= base_count
        cx, cy = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(cim, (cx, cy))
        passability[tid] = pobj
        priority[tid] = prio
        tile_meta[tid] = mobj

    pin_diffs = 0
    for tid in range(base_count):
        cx, cy = (tid % COLS) * T, (tid // COLS) * T
        if cy + T <= old_sheet.height:
            c_old = norm_rgba(old_sheet.crop((cx, cy, cx + T, cy + T)))
            c_new = norm_rgba(out_sheet.crop((cx, cy, cx + T, cy + T)))
            if c_old.tobytes() != c_new.tobytes():
                pin_diffs += 1
    assert pin_diffs == 0, f"{tid_name}: {pin_diffs} pin diffs in 0..{base_count-1}!"

    kept_kits = [k for k in ts.get("structureKits", []) if k["id"] not in f180_ids]
    final_kits = kept_kits + new_kits

    f180_grp_prefix = f"{pfx}:ogv2-f180-"
    kept_groups = [g for g in ts.get("tileGroups", []) if not g["id"].startswith(f180_grp_prefix)]
    if grp_ter:
        kept_groups.append({
            "id": f"{f180_grp_prefix}terrains",
            "name": f"{cfg['pack_title']} · 지형·바닥",
            "role": "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(grp_ter)),
            "description": "Floor-180 신규 4×4 심리스 지형·바닥 칸.",
            "placementRules": "아래층 바닥으로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if grp_lo:
        kept_groups.append({
            "id": f"{f180_grp_prefix}lower",
            "name": f"{cfg['pack_title']} · 하부 구조",
            "role": "wall",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(grp_lo)),
            "description": "Floor-180 건물·담장 불투명 하부 칸.",
            "placementRules": "아래층 벽·건물 몸체로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if grp_up:
        kept_groups.append({
            "id": f"{f180_grp_prefix}props",
            "name": f"{cfg['pack_title']} · 건물·오브젝트·실내 기물",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "perCell",
            "tileIds": sorted(set(grp_up)),
            "description": "Floor-180 신규 3/4 건물·오브젝트·실내 기물 칸.",
            "placementRules": "위층 오브젝트 또는 키트로 스탬프 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    ts["count"] = final_count
    ts["passability"] = passability
    ts["priority"] = priority
    ts["terrain"] = terrain
    ts["tileMeta"] = tile_meta
    ts["tileGroups"] = kept_groups
    ts["structureKits"] = final_kits
    ts["roomKit"] = {"builtin": tid_name}

    out_sheet.save(png_path, "PNG")
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    sh_doc = json.loads(sh_path.read_text(encoding="utf-8"))
    sh_doc["count"] = final_count
    sh_doc["tilesPerRow"] = COLS
    sh_path.write_text(json.dumps(sh_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rs_path.write_text(json.dumps(roomspec_doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    rt_path.write_text(json.dumps(templates_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pins_path.write_text(
        json.dumps({"version": 1, "baseCount": base_count, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return {
        "tileset": tid_name,
        "base_count": base_count,
        "final_count": final_count,
        "f180_kits": len(new_kits),
        "total_kits": len(final_kits),
        "roomspec_floors": len(roomspec_doc["floors"]),
        "roomspec_walls": len(roomspec_doc["walls"]),
        "roomspec_objects": len(roomspec_doc["objects"]),
        "room_templates": len(templates_doc["templates"][tid_name]),
        "pin_diffs": pin_diffs,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=list(TRACKS.keys()), help="Bake only one track")
    args = ap.parse_args()
    selected = [args.only] if args.only else list(TRACKS.keys())
    passed_cnt, waived_cnt = update_waiver(selected)
    print(f"[waiver] verified {selected}: passed={passed_cnt}, waived={waived_cnt} ({WAIVER_PATH.name})")
    for tid in selected:
        res = bake_one(tid)
        print(f"[baked] {json.dumps(res, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
