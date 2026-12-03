#!/usr/bin/env python3
"""Deterministic orchestrator for all 10 `object-gen-v2` Carbon Medium 1-Pass workers (`beodeul-ogv2-v5`, 50 kits)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKERS_DIR = HERE / "workers"

WORKER_SCRIPTS = [
    "w01_buildings_witch_guild.py",
    "w02_buildings_tower_keep.py",
    "w03_biome_trees.py",
    "w04_caves_bridges_piers.py",
    "w05_witch_mercenary_combat.py",
    "w06_witch_mercenary_frontier.py",
    "w07_guild_modular_ruins.py",
    "w08_enclosures_sanctum_deep.py",
    "w09_journey_hunter_props.py",
    "w10_markets_feast_forge.py",
]


def main() -> None:
    for wname in WORKER_SCRIPTS:
        wpath = WORKERS_DIR / wname
        if not wpath.is_file():
            raise FileNotFoundError(f"Missing worker script: {wpath}")
        subprocess.run([sys.executable, str(wpath)], check=True)
    print(f"[beodeul-ogv2-v5] Rebuilt all {len(WORKER_SCRIPTS)} worker slices (50 kits).")


if __name__ == "__main__":
    main()
