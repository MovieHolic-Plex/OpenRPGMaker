#!/usr/bin/env python3
"""Merge B1 (Harbour/Civic), B2 (Royal/Citadel), & B3 (Civic/Guilds) Beodeul modular kits into kit.json, verify, assemble, sheet, and pack."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BDIR = ROOT / "tiledata" / "beodeul-city" / "bgen-v1"


def main() -> None:
    ap = argparse.ArgumentParser(description="Merge Beodeul B1+B2+B3 modular building kits and run verify/assemble/sheet/pack.")
    ap.add_argument("--update-seed", action="store_true", help="Also update harness-data/building-gen/seed.json and ledger.json")
    args = ap.parse_args()

    m1 = json.loads((BDIR / "meta_b1.json").read_text(encoding="utf-8"))
    m2 = json.loads((BDIR / "meta_b2.json").read_text(encoding="utf-8"))
    m3_path = BDIR / "meta_b3.json"
    m3 = json.loads(m3_path.read_text(encoding="utf-8")) if m3_path.is_file() else {"parts": [], "compounds": []}
    m4_path = BDIR / "meta_b4.json"
    m4 = json.loads(m4_path.read_text(encoding="utf-8")) if m4_path.is_file() else {"parts": [], "compounds": []}
    m5_path = BDIR / "meta_b5.json"
    m5 = json.loads(m5_path.read_text(encoding="utf-8")) if m5_path.is_file() else {"parts": [], "compounds": []}
    m6_path = BDIR / "meta_b6.json"
    m6 = json.loads(m6_path.read_text(encoding="utf-8")) if m6_path.is_file() else {"parts": [], "compounds": []}

    parts = list(m1["parts"]) + list(m2["parts"]) + list(m3["parts"]) + list(m4["parts"]) + list(m5["parts"]) + list(m6["parts"])
    compounds = list(m1["compounds"]) + list(m2["compounds"]) + list(m3["compounds"]) + list(m4["compounds"]) + list(m5["compounds"]) + list(m6["compounds"])

    kit_doc = {
        "kitId": "beodeul-city-bgen-v1",
        "title": f"버들항(beodeul_city) 조립형 중·대형(L·XL) {len(compounds)}동 시공 건축 키트 v1",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/beodeul-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "parts": parts,
        "compounds": compounds,
    }
    kit_path = BDIR / "kit.json"
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Merged {len(parts)} parts & {len(compounds)} compounds -> {kit_path}")

    if args.update_seed:
        seed_path = ROOT / "harness-data" / "building-gen" / "seed.json"
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        entry = {
            "id": "beodeul-city-bgen-v1",
            "tilesetId": "beodeul_city",
            "kitSpec": "tiledata/beodeul-city/bgen-v1/kit.json",
            "palette": "harness/building-gen/palettes/beodeul-city.json",
            "generatorScript": "scripts/content/beodeul-bgen-v1/{b1_beodeul_harbour_civic,b2_beodeul_noble_citadel,b3_beodeul_civic_guilds,b4_beodeul_royal_sanctuary,b5_beodeul_castle_fortresses,b6_beodeul_european_styles}.py",
            "summary": f"버들항 실화소 100색 잠금 · {len(parts)}종 조립 부품(테라코타·반목조 + 청석·백회석 + 성당·비전탑·대길드·수도원 + 화강암·현무암·황토사암·적벽돌 4대 성곽 + 베네치아·한자플랑드르·네오바로크·안달루시아·비잔틴·노르딕 6대 유럽 양식) + 8종 표준 토폴로지 전수 구현 L·XL {len(compounds)}동",
        }
        seed["kits"] = [entry] + [k for k in seed.get("kits", []) if k.get("id") != "beodeul-city-bgen-v1"]
        seed_path.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    env = {"PYTHONPATH": str(ROOT / "harness" / "building-gen")}
    for verb in ("verify", "assemble", "sheet", "pack"):
        subprocess.run(
            [sys.executable, "-m", "building_gen.cli", verb, str(kit_path)],
            cwd=ROOT,
            env={**os.environ, **env},
            check=True,
        )
    if args.update_seed:
        subprocess.run(["npm", "run", "harness", "--", "building-gen", "ledger"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
