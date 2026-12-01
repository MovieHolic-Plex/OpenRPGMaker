#!/usr/bin/env python3
"""Deterministic orchestrator for all 14 `object-gen-v2` Carbon Medium 1-Pass workers (`beodeul-ogv2-v4`, 80 kits)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKERS_DIR = HERE / "workers"

WORKER_SCRIPTS = [
    "w01_torches_braziers.py",
    "w02_hearths_cauldron.py",
    "w03_crystals_obelisk.py",
    "w04_veins_hoard_mimic.py",
    "w05_swaying_flora.py",
    "w06_spores_ambient_motes.py",
    "w07_town_mechanisms.py",
    "w08_arcane_circles_traps.py",
    "w09_sanctuary_monuments.py",
    "w10_archmage_journey.py",
    "w11_ancient_ruins_cafe.py",
    "w12_hunter_camp_power.py",
    "w13_mireland_swamp_totems.py",
    "w14_battlefield_norse_ship.py",
]


def main() -> None:
    for wname in WORKER_SCRIPTS:
        wpath = WORKERS_DIR / wname
        if not wpath.is_file():
            raise FileNotFoundError(f"Missing worker script: {wpath}")
        subprocess.run([sys.executable, str(wpath)], check=True)
    print(f"[beodeul-ogv2-v4] Rebuilt all {len(WORKER_SCRIPTS)} worker slices (80 kits).")


if __name__ == "__main__":
    main()
