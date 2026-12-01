#!/usr/bin/env python3
"""Deterministic orchestrator for all 10 `object-gen-v2` Carbon Medium 1-Pass workers (`beodeul-ogv2-v6`, 60 journey-arc kits)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKERS_DIR = HERE / "workers"

WORKER_SCRIPTS = [
    "w01_prologue_triumph_meteor.py",
    "w02_master_legacy_training.py",
    "w03_northern_fort_siege.py",
    "w04_winter_cabin_sacred_blade.py",
    "w05_mage_exam_stage1_hq.py",
    "w06_mage_exam_labyrinth_throne.py",
    "w07_golden_land_arc.py",
    "w08_goddess_monument_illusion.py",
    "w09_imperial_capital_arc.py",
    "w10_soul_sanctuary_finale.py",
]


def main() -> None:
    for wname in WORKER_SCRIPTS:
        wpath = WORKERS_DIR / wname
        if not wpath.is_file():
            raise FileNotFoundError(f"Missing worker script: {wpath}")
        subprocess.run([sys.executable, str(wpath)], check=True)
    print(f"[beodeul-ogv2-v6] Rebuilt all {len(WORKER_SCRIPTS)} worker slices (60 kits).")


if __name__ == "__main__":
    main()
