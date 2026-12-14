#!/usr/bin/env python3
"""Track 3: Bake 4 New Orthographic 3/4 Bus Shelters & Retire All Final Legacy Buildings/Bus Stops.

Completes the Waves 1-3 Audit Manifest (`ready_to_retire_manifest.json`) to 100%:
  1. Stages & bakes 4 brand-new Carbon Medium Orthographic 3/4 bus shelters (`kind: structure`,
     owner standing waiver `owner-track3-bus-shelters-2026-12-14`, `contexts: bundle,shared`):
       - `farm_valley`     : `fm-bus2-shelter` (64x48 = 4x3)
       - `hunter_gate`     : `hg-bus2-shelter` (64x48 = 4x3)
       - `occult_zombie`   : `oz-bus2-shelter` (64x48 = 4x3)
       - `wasteland_ruins` : `wl-bus2-shelter` (96x48 = 6x3)
  2. Retires all 113 remaining Track 3 legacy objects across 15 tileset buckets in
     `src/assets/retiredObjects.json`:
       - 6 monolithic bus shelters -> 4 new `*-bus2-shelter` kits
       - 107 legacy monolithic buildings -> active `bgen` / `jp-recipe-*` / `bd-bgen-m100-*` / clean kits
     (Keeps `bd-obj-awning-booth` active for `test/beodeulPfx24.test.ts`.)

Usage:
  python3 scripts/content/bake_and_retire_track3.py manifest
  python3 scripts/content/bake_and_retire_track3.py bake
  python3 scripts/content/bake_and_retire_track3.py retire
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

import object_gate as OG  # noqa: E402
from building_gen.palette import load_palette, verify_part_image  # noqa: E402

T = 16
BUS_DIR = ROOT / "tiledata" / "track3-bus-shelters"
MANIFEST_PATH = BUS_DIR / "track3-bus-waiver-manifest.json"
WAIVER_BATCH_ID = "owner-track3-bus-shelters-2026-12-14"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

BUS_SHELTERS: list[dict[str, Any]] = [
    {
        "world": "farm_valley",
        "stem": "farmValley",
        "png": "public/assets/farm-valley/farm-valley-chipset.png",
        "palette": "harness/building-gen/palettes/farm-valley.json",
        "kit_id": "fm-bus2-shelter",
        "src": "fm_bus2/fm-bus2-shelter.png",
        "w": 4,
        "h": 3,
        "name": "시골 마을 목조 버스 정류장(신형 4×3)",
        "desc": "Carbon Medium 3/4 정투영 시골 목조 지붕·벤치·표지판 버스 정류장",
        "themes": ["농장 계곡", "시골길", "버스 정류장", "교통"],
        "tags": ["farm_valley", "rural", "bus_stop", "shelter", "transport", "carbon"],
    },
    {
        "world": "hunter_gate",
        "stem": "hunterGate",
        "png": "public/assets/hunter-gate/hunter-gate-chipset.png",
        "palette": "harness/building-gen/palettes/hunter-gate.json",
        "kit_id": "hg-bus2-shelter",
        "src": "hg_bus2/hg-bus2-shelter.png",
        "w": 4,
        "h": 3,
        "name": "도심 헌터 구역 버스 정류장(신형 4×3)",
        "desc": "Carbon Medium 3/4 정투영 강철 유리 캐노피·LED 안내판·게이트 경보 버스 정류장",
        "themes": ["헌터 게이트", "현대 서울", "버스 정류장", "교통"],
        "tags": ["hunter_gate", "modern", "bus_stop", "shelter", "transport", "carbon"],
    },
    {
        "world": "occult_zombie",
        "stem": "occultZombie",
        "png": "public/assets/occult-zombie/occult-zombie-chipset.png",
        "palette": "harness/building-gen/palettes/occult-zombie.json",
        "kit_id": "oz-bus2-shelter",
        "src": "oz_bus2/oz-bus2-shelter.png",
        "w": 4,
        "h": 3,
        "name": "격리 구역 야간 버스 정류장(신형 4×3)",
        "desc": "Carbon Medium 3/4 정투영 금 간 유리·부적·깜빡이는 전등 격리 구역 버스 정류장",
        "themes": ["오컬트 좀비", "격리 구역", "버스 정류장", "야간 도로"],
        "tags": ["occult_zombie", "quarantine", "bus_stop", "shelter", "transport", "carbon"],
    },
    {
        "world": "wasteland_ruins",
        "stem": "wastelandRuins",
        "png": "public/assets/wasteland-ruins/wasteland-ruins-chipset.png",
        "palette": "harness/building-gen/palettes/wasteland-ruins.json",
        "kit_id": "wl-bus2-shelter",
        "src": "wl_bus2/wl-bus2-shelter.png",
        "w": 6,
        "h": 3,
        "name": "황무지 고철 쉼터 버스 정류장(신형 6×3)",
        "desc": "Carbon Medium 3/4 정투영 녹슨 골함석 지붕·모래주머니·표지판 황무지 버스 정류장",
        "themes": ["황무지", "폐허 도로", "버스 정류장", "교역 쉼터"],
        "tags": ["wasteland", "scrap", "bus_stop", "shelter", "transport", "carbon"],
    },
]

TRACK3_RETIREMENTS: dict[str, dict[str, tuple[str, str]]] = {
    "beodeul_city": {
        "bd-facility-cafe": ("bd-bgen-m100-pergola-rooftop-cafe", "Track 3: legacy facility monolith retired in favor of modular bgen-m100 cafe"),
        "bd-facility-smithy": ("bd-bgen-m100-village-smithy", "Track 3: legacy facility monolith retired in favor of modular bgen-m100 smithy"),
        "bd-facility-tavern": ("bd-bgen-m100-balcony-grand-tavern", "Track 3: legacy facility monolith retired in favor of modular bgen-m100 tavern"),
        "bd-facility-village-hall": ("bd-bgen-m100-tshape-town-hall", "Track 3: legacy facility monolith retired in favor of modular bgen-m100 town hall"),
    },
    "beodeul_forms": {
        "bd-house-form-long": ("bd-bgen-m100-lshape-farmhouse", "Track 3: legacy long-form monolith retired in favor of modular bgen-m100 farmhouse"),
    },
    "beodeul_massing": {
        "bd-house-mk-cross-house": ("bd-bgen-m100-country-squire-manor", "Track 3: legacy massing house retired in favor of modular bgen-m100 manor"),
        "bd-house-mk-longhouse": ("bd-bgen-m100-lshape-farmhouse", "Track 3: legacy massing longhouse retired in favor of modular bgen-m100 farmhouse"),
        "bd-house-mk-thouse": ("bd-bgen-m100-tshape-town-hall", "Track 3: legacy massing T-house retired in favor of modular bgen-m100 hall"),
        "bd-house-mk-tithe-barn": ("bd-bgen-m100-horse-stable-barn", "Track 3: legacy massing tithe barn retired in favor of modular bgen-m100 barn"),
        "bd-house-mk-tower-house": ("bd-bgen-m100-timber-watchtower", "Track 3: legacy massing tower house retired in favor of modular bgen-m100 watchtower"),
    },
    "beodeul_reviewed": {
        "bd-house-rv-r3-01": ("bd-bgen-m100-thatch-cottage-1f", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 cottage"),
        "bd-house-rv-r3-06": ("bd-bgen-m100-narrow-thatch-gable", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 gable"),
        "bd-house-rv-r3-10": ("bd-bgen-m100-timber-2f-townhouse", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 townhouse"),
        "bd-house-rv-r6-02": ("bd-bgen-m100-veranda-gable-home", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 home"),
        "bd-house-rv-r6-06": ("bd-bgen-m100-leanto-barrel-home", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 home"),
        "bd-house-rv-r7-09": ("bd-bgen-m100-storybook-country-inn", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 inn"),
        "bd-house-rv-r8-02": ("bd-bgen-m100-brick-awning-inn", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 inn"),
        "bd-house-rv-r9-05": ("bd-bgen-m100-coaching-courtyard-inn", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 inn"),
        "bd-house-rv-r9-08": ("bd-bgen-m100-riverside-twin-gable-inn", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 inn"),
        "bd-house-rv-r9-13": ("bd-bgen-m100-arcade-market-hall", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 market hall"),
        "bd-house-rv-r9-14": ("bd-bgen-m100-clocktower-council-hall", "Track 3: legacy reviewed monolith retired in favor of modular bgen-m100 council hall"),
    },
    "cyberpunk_city": {
        **{
            f"cp-v1-bld-{n}": (
                [
                    "cp-bgen-megacorp-arcology-spire",
                    "cp-bgen-kowloon-skybridge-hab",
                    "cp-bgen-nightmarket-tech-arcade",
                    "cp-bgen-trauma-ripperdoc-clinic",
                    "cp-bgen-syndicate-club-courtyard",
                ][idx % 5],
                "Track 3: legacy cyberpunk v1 monolith building retired in favor of modular cp-bgen building",
            )
            for idx, n in enumerate(list(range(11, 35)) + [36, 37, 42])
        }
    },
    "farm_valley": {
        "fm-w02-trn-bus": ("fm-bus2-shelter", "Track 3: legacy bus shelter replaced by Carbon Medium orthographic 3/4 fm-bus2-shelter"),
    },
    "gothic_manor": {
        "gm-w04-veh-trp": ("gm-veh-black-hearse-a", "Track 3: legacy gothic carriage trap retired in favor of Type C orthographic 3/4 gm-veh-black-hearse-a"),
        "gm-w12-manor-main-wing": ("gm-bgen-vampire-rose-manor", "Track 3: legacy gothic manor wing retired in favor of modular gm-bgen-vampire-rose-manor"),
    },
    "hunter_gate": {
        "hg-bld-hunter-assoc-hq": ("hg-bgen-awakener-association-hq", "Track 3: legacy hunter HQ monolith retired in favor of modular hg-bgen-awakener-association-hq"),
        "hg-bld-top-guild-tower": ("hg-bgen-raid-guild-canopy-hall", "Track 3: legacy guild tower monolith retired in favor of modular hg-bgen-raid-guild-canopy-hall"),
        "hg-w02-brk-bus": ("hg-bus2-shelter", "Track 3: legacy bus stop replaced by Carbon Medium orthographic 3/4 hg-bus2-shelter"),
    },
    "joseon_baram": {
        "jb-fort_gate": ("jb-gungnae_gate_small_6", "Track 3: legacy fort gate monolith retired in favor of clean jb-gungnae_gate_small_6"),
        "jb-gn_g2_inn_6": ("jb-giwa_house_6", "Track 3: legacy multi-story inn monolith retired in favor of clean jb-giwa_house_6"),
        "jb-gn_g3_inn_7": ("jb-giwa_haengnang_7", "Track 3: legacy multi-story inn monolith retired in favor of clean jb-giwa_haengnang_7"),
        "jb-gnf_palace_hall_wide_14": ("jb-gwanah_7", "Track 3: legacy wide palace hall monolith retired in favor of clean jb-gwanah_7"),
        "jb-palace_hall_5": ("jb-gwanah_5", "Track 3: legacy palace hall monolith retired in favor of clean jb-gwanah_5"),
        "jb-palace_hall_5g": ("jb-gwanah_5b", "Track 3: legacy palace hall monolith retired in favor of clean jb-gwanah_5b"),
        "jb-palace_hall_7": ("jb-gwanah_7", "Track 3: legacy palace hall monolith retired in favor of clean jb-gwanah_7"),
        "jb-palace_hall_wide_8": ("jb-gwanah_7", "Track 3: legacy wide palace hall monolith retired in favor of clean jb-gwanah_7"),
        "jb-tower_sulsa_5": ("jb-gungnae_tower_corner_4", "Track 3: legacy tower monolith retired in favor of clean jb-gungnae_tower_corner_4"),
        "jb-tower_yesik_7": ("jb-giwa_seowon", "Track 3: legacy tower hall monolith retired in favor of clean jb-giwa_seowon"),
    },
    "jp_city": {
        "jp-bldg-f-byoin": ("jp-recipe-shutter-office", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-danchi": ("jp-recipe-garage-flats", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-depato": ("jp-recipe-wide-konbini", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-eki": ("jp-recipe-big-setback", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-ekimae": ("jp-recipe-konbini-block", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-hotel": ("jp-recipe-izakaya-tower", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-mansion": ("jp-recipe-garage-tall", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-office": ("jp-recipe-shutter-office", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-osento": ("jp-recipe-izakaya-alt", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-shiyakusho": ("jp-recipe-big-setback", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-bldg-f-tower": ("jp-recipe-izakaya-tower", "Track 3: legacy monolithic jp_city building retired in favor of modular jp-recipe building"),
        "jp-ogv2-bldg-supermarket": ("jp-recipe-wide-konbini", "Track 3: legacy ogv2 monolithic supermarket retired in favor of modular jp-recipe-wide-konbini"),
        "jp-ogv2-recipe-office-shutter": ("jp-recipe-narrow-shutter", "Track 3: legacy ogv2 recipe building retired in favor of modular jp-recipe-narrow-shutter"),
        "jp-ogv2-recipe-setback-shop": ("jp-recipe-setback-shop", "Track 3: legacy ogv2 recipe building retired in favor of modular jp-recipe-setback-shop"),
        "jp-ogv2-recipe-shutter-office": ("jp-recipe-shutter-office", "Track 3: legacy ogv2 recipe building retired in favor of modular jp-recipe-shutter-office"),
    },
    "occult_zombie": {
        "oz-bld-abandoned-hospital": ("oz-bgen-quarantine-trauma-hospital", "Track 3: legacy hospital monolith retired in favor of modular oz-bgen-quarantine-trauma-hospital"),
        "oz-w03-rd-bus": ("oz-bus2-shelter", "Track 3: legacy bus stop replaced by Carbon Medium orthographic 3/4 oz-bus2-shelter"),
    },
    "steampunk_city": {
        "sp-ogv2-bld-airship-mooring": ("sp-bgen-airship-gantry-skybridge", "Track 3: legacy airship mooring retired in favor of modular sp-bgen-airship-gantry-skybridge"),
        "sp-ogv2-bld-locomotive-depot": ("sp-bgen-steam-station-arcade", "Track 3: legacy locomotive depot retired in favor of modular sp-bgen-steam-station-arcade"),
        "sp-v4-airship-mooring-pylon": ("sp-bgen-airship-gantry-skybridge", "Track 3: legacy airship pylon retired in favor of modular sp-bgen-airship-gantry-skybridge"),
        "sp-v4-ind-gatehouse-10w": ("sp-bgen-boiler-foundry-courtyard", "Track 3: legacy gatehouse monolith retired in favor of modular sp-bgen-boiler-foundry-courtyard"),
        "sp-v4-verdigris-tank-rig": ("sp-v4-sub-boiler-shed", "Track 3: legacy tank rig monolith retired in favor of sp-v4-sub-boiler-shed"),
        "sp-v4-viaduct-arch-depot": ("sp-bgen-steam-station-arcade", "Track 3: legacy viaduct depot retired in favor of modular sp-bgen-steam-station-arcade"),
        "sp-v4-viaduct-arch-workshop": ("sp-bgen-clockwork-workshop", "Track 3: legacy viaduct workshop retired in favor of modular sp-bgen-clockwork-workshop"),
        **{
            f"sp-v2-house-{n}": (
                [
                    "sp-bgen-town-rowhouse",
                    "sp-bgen-terrace-cottage",
                    "sp-bgen-brass-gear-shop",
                    "sp-bgen-steam-bakery",
                    "sp-bgen-royal-apothecary",
                    "sp-bgen-clockwork-workshop",
                    "sp-bgen-canal-warehouse",
                    "sp-bgen-gaslamp-tavern",
                ][idx % 8],
                "Track 3: legacy steampunk v2 house monolith retired in favor of modular sp-bgen building",
            )
            for idx, n in enumerate([12, 13, 15, 16, 20, 21, 23, 24, 25, 26, 27, 30, 31, 32, 33, 34, 40])
        },
    },
    "wasteland_ruins": {
        "wl-ogv2-rusted-bus-shelter": ("wl-bus2-shelter", "Track 3: legacy rusted bus shelter replaced by Carbon Medium orthographic 3/4 wl-bus2-shelter"),
        "wl-w03-stm-bus": ("wl-bus2-shelter", "Track 3: legacy storm bus stop replaced by Carbon Medium orthographic 3/4 wl-bus2-shelter"),
        "wl-w12-rusted-bus-shelter": ("wl-bus2-shelter", "Track 3: legacy w12 bus shelter replaced by Carbon Medium orthographic 3/4 wl-bus2-shelter"),
    },
    "wild_frontier": {
        "wf-hyrule-castle-sanctum": ("wf-zora-palace-sanctum", "Track 3: legacy castle sanctum monolith retired in favor of clean wf-zora-palace-sanctum"),
        "wf-temple-of-time-cathedral": ("wf-kakariko-impa-manor", "Track 3: legacy temple monolith retired in favor of clean wf-kakariko-impa-manor"),
    },
    "wizarding_world": {
        "inn-corner-annex": ("wz-bgen-diagon-spellbook-arcade", "Track 3: legacy ref34 monolith retired in favor of modular wz-bgen-diagon-spellbook-arcade"),
        "lodge-porch-cruciform": ("wz-bgen-astronomy-great-hall", "Track 3: legacy ref34 monolith retired in favor of modular wz-bgen-astronomy-great-hall"),
        "townhouse-twin-u": ("wz-bgen-owlery-dorm-skybridge", "Track 3: legacy ref34 monolith retired in favor of modular wz-bgen-owlery-dorm-skybridge"),
    },
}


def write_manifest() -> None:
    items: list[dict[str, Any]] = []
    for cfg in BUS_SHELTERS:
        fp = BUS_DIR / cfg["src"]
        if not fp.is_file():
            raise FileNotFoundError(f"Missing bus shelter PNG: {fp}")
        pal = load_palette(ROOT / cfg["palette"])
        rep = verify_part_image(fp, pal)
        if not rep.ok:
            raise ValueError(f"[{cfg['world']}/{cfg['kit_id']}] failed verify_part_image: {rep.errors}")
        im = Image.open(fp).convert("RGBA")
        if im.size != (cfg["w"] * T, cfg["h"] * T):
            raise ValueError(f"[{cfg['kit_id']}] size {im.size} != {(cfg['w'] * T, cfg['h'] * T)}")
        items.append({
            "png": str(fp.relative_to(ROOT)),
            "kind": "structure",
            "id": cfg["kit_id"],
            "label": f"{cfg['world']}/{cfg['kit_id']}",
            "chipset": cfg["world"],
        })
        print(f"VERIFIED {cfg['world']:15s} {cfg['kit_id']:16s} {im.size[0]}x{im.size[1]} PASS (pv=0, av=0, blk=0)")

    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Track 3: 4 orthographic 3/4 bus shelters).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote Track 3 bus shelter waiver manifest ({len(items)} PNGs) -> {MANIFEST_PATH}")


def bake_all() -> None:
    blocked: list[tuple[str, str]] = []
    for cfg in BUS_SHELTERS:
        fp = BUS_DIR / cfg["src"]
        why = OG.refusal(str(fp), kind="structure", context="bundle")
        if why is not None:
            blocked.append((f"{cfg['world']}/{cfg['kit_id']}", why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n"
            + "\n".join(f"  {a}: {b}" for a, b in blocked)
        )

    for cfg in BUS_SHELTERS:
        world = cfg["world"]
        kit_id = cfg["kit_id"]
        fp = BUS_DIR / cfg["src"]
        png_path = ROOT / cfg["png"]
        ts_path = ROOT / "src" / "assets" / f"{cfg['stem']}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{cfg['stem']}Sheet.json"
        pins_path = BUS_DIR / f"{world}-bus2-pins.json"

        im = Image.open(fp).convert("RGBA")
        w, h = cfg["w"], cfg["h"]
        if im.size != (w * T, h * T):
            raise ValueError(f"[{kit_id}] size {im.size} != {(w * T, h * T)}")

        sheet0 = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])
        before_arr = np.asarray(sheet0)

        prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
        own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
        count = max([count0] + [t + 1 for t in own_cells.values()])

        rows_data: list[dict[str, Any]] = []
        placements: list[tuple[int, int, int, Image.Image, bool]] = []
        for gy in range(h):
            upper_row: list[int] = []
            is_overhang = gy == 0
            for gx in range(w):
                cell = im.crop((gx * T, gy * T, (gx + 1) * T, (gy + 1) * T))
                if not cell.getbbox():
                    upper_row.append(-1)
                    continue
                key = f"{kit_id}:{gx},{gy}"
                if key in own_cells:
                    tid = own_cells[key]
                else:
                    tid = count
                    own_cells[key] = tid
                    count += 1
                upper_row.append(tid)
                placements.append((tid, gx, gy, cell, is_overhang))
            rows_data.append({"tiles": [-1] * w, "upperTiles": upper_row})

        # Persist pin allocation BEFORE publishing sheet & tileset JSONs
        pins_path.write_text(
            json.dumps({"world": world, "kitId": kit_id, "cells": own_cells}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

        # Resize sheet append-only and verify prior_changed == 0
        rows_needed = math.ceil(count / cols)
        new_h = max(sheet0.height, rows_needed * T)
        sheet = Image.new("RGBA", (sheet0.width, new_h), (0, 0, 0, 0))
        sheet.paste(sheet0, (0, 0))

        while len(ts["passability"]) < count:
            ts["passability"].append(dict(PASS))
        while len(ts["priority"]) < count:
            ts["priority"].append("lower")
        if isinstance(ts.get("terrain"), list):
            while len(ts["terrain"]) < count:
                ts["terrain"].append(0)
        if isinstance(ts.get("tileMeta"), list):
            while len(ts["tileMeta"]) < count:
                ts["tileMeta"].append(None)

        for tid, gx, gy, cell, is_overhang in placements:
            tx = (tid % cols) * T
            ty = (tid // cols) * T
            sheet.paste(cell, (tx, ty))
            ts["passability"][tid] = dict(PASS if is_overhang else SOLID)
            ts["priority"][tid] = "upper" if is_overhang else "lower"
            if isinstance(ts.get("terrain"), list):
                ts["terrain"][tid] = 0
            if isinstance(ts.get("tileMeta"), list):
                ts["tileMeta"][tid] = {
                    "label": f"{cfg['name']} ({gx},{gy})",
                    "description": f"{cfg['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                    "role": "prop",
                    "passage": "passable" if is_overhang else "solid",
                    "defaultLayer": "upper",
                    "layerBacking": "none",
                    "tags": [*cfg["tags"], cfg["name"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                }

        after_arr = np.asarray(sheet)
        prior_changed = 0
        for tid in range(count0):
            if tid in own_cells.values():
                continue
            tx = (tid % cols) * T
            ty = (tid // cols) * T
            if not np.array_equal(before_arr[ty : ty + T, tx : tx + T], after_arr[ty : ty + T, tx : tx + T]):
                prior_changed += 1
        if prior_changed != 0:
            raise RuntimeError(f"[{world}] prior_changed={prior_changed} != 0!")

        ts["count"] = count
        kit_obj = {
            "id": kit_id,
            "name": cfg["name"],
            "kind": "section",
            "learnedFrom": "track3-bus-shelter",
            "tileSize": T,
            "width": w,
            "height": h,
            "rows": rows_data,
            "ai": {
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": cfg["themes"],
                "tags": cfg["tags"],
                "description": cfg["desc"],
                "placementRules": "도로변 보도 위 평지에 배치. 상단 지붕 1줄은 보행 가능(upper overhang), 하단 2줄은 고체.",
            },
        }
        kits = [k for k in ts.get("structureKits", []) if k.get("id") != kit_id]
        kits.append(kit_obj)
        ts["structureKits"] = kits

        sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

        if sh_path.is_file():
            sh = json.loads(sh_path.read_text(encoding="utf-8"))
            sh["count"] = count
            if "rows" in sh:
                sh["rows"] = rows_needed
            if "height" in sh:
                sh["height"] = sheet.height
            sh_path.write_text(json.dumps(sh, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

        print(
            f"BAKED {world:15s} ({kit_id:16s}): tiles {count0}->{count} (+{count - count0}) "
            f"| prior_changed={prior_changed} | sheet={sheet.size}"
        )


def retire_all() -> None:
    ret_path = ROOT / "src" / "assets" / "retiredObjects.json"
    data = json.loads(ret_path.read_text(encoding="utf-8"))
    objs = data["objects"]
    added = 0
    for world, mapping in TRACK3_RETIREMENTS.items():
        bucket = objs.setdefault(world, {})
        for legacy_id, (replacement, reason) in mapping.items():
            if legacy_id not in bucket:
                added += 1
            bucket[legacy_id] = {
                "replacedBy": replacement,
                "reason": reason,
            }
    ret_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(v) for v in TRACK3_RETIREMENTS.values())
    print(f"Retired {total} Track 3 legacy objects ({added} newly added) across {len(TRACK3_RETIREMENTS)} buckets -> {ret_path}")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("manifest", "bake", "retire"):
        raise SystemExit("Usage: bake_and_retire_track3.py manifest|bake|retire")
    cmd = sys.argv[1]
    if cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake_all()
    else:
        retire_all()


if __name__ == "__main__":
    main()
