#!/usr/bin/env python3
"""Generate tiledata/beodeul-ogv2-v2/spec.json, compile oprn-store-pack/1, update seed.json, and rebuild ledger.json.

Provenance: The 17 pieces in tiledata/beodeul-ogv2-v2/pieces/ are produced deterministically
by scripts/content/ogv2-beodeul-v2/generate_floors_v2.py locked to fable-city.json (OKLab dL <= 15).
Accordingly, the compiled manifest records method="procedural" (aiGenerated=False).
All 17 terrain/floor structure kits sit on the lower layer (place="ground", defaultLayer="lower", layerHome="lower").

Note: Owner waivers live separately under harness-data/object-gate/waivers/ tied to explicit owner decisions;
this script verifies OG.require_pass(..., context="bundle") and never writes waivers.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2"
PIECES_DIR = BUNDLE_DIR / "pieces"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"

PROCEDURAL_ENGINE = "scripts/content/ogv2-beodeul-v2 (generate_floors_v2.py + build_autotiles_v2.py)"

ITEMS_META = [
    # Outdoor 4x4 Seamless Low-Contrast Terrains (10)
    ("bd-v2-ter-meadow-grass", "버들항 잔잔한 햇빛 풀밭 바탕", "terrain", ["버들항", "풀밭", "잔디", "바닥"], "4×4(64px) 주기로 심리스 연결되는 저대비 버들항 풀밭 바탕."),
    ("bd-v2-ter-paving-road", "버들항 로마풍 마름돌 포석길", "terrain", ["버들항", "포석길", "돌길", "바닥"], "16px 격자를 가로질러 엇갈린 저대비 로마풍 거리 포석."),
    ("bd-v2-ter-plaza-flagstone", "버들항 트래버틴 광장 큰 판석", "terrain", ["버들항", "광장", "판석", "바닥"], "따뜻한 황백색 트래버틴 슬래브가 4×4(64px)로 이어지는 광장 바닥."),
    ("bd-v2-ter-sand-path", "버들항 성밖 해안 모래길", "terrain", ["버들항", "모래길", "모랫길", "바닥"], "부드러운 모래결이 4×4(64px)로 흐르는 저대비 모래길."),
    ("bd-v2-ter-farm-lane", "버들항 농가 다진 흙길", "terrain", ["버들항", "농장", "흙길", "바닥"], "밭과 농가 사이를 잇는 반듯하고 차분한 다진 흙길."),
    ("bd-v2-ter-farmland-dry", "버들항 경작지 마른 밭이랑", "terrain", ["버들항", "경작지", "밭", "바닥"], "작물이 선명히 돋보이는 저대비 3/4 가로 이랑 마른 밭흙."),
    ("bd-v2-ter-farmland-wet", "버들항 경작지 물 대 밭이랑", "terrain", ["버들항", "경작지", "밭", "바닥"], "마른 밭보다 한 단 촉촉하고 차분한 물 준 경작지 밭흙."),
    ("bd-v2-ter-yard-cobble", "버들항 일터 마당 둥근 강자갈", "terrain", ["버들항", "마당", "자갈", "바닥"], "기물과 인물을 해치지 않는 저대비 둥근 강자갈 작업 마당."),
    ("bd-v2-ter-yard-dirt", "버들항 일터 마당 다진 황토흙", "terrain", ["버들항", "마당", "다진흙", "바닥"], "광산·포도원·농가 일터에 까는 차분한 황갈색 다진 마당 흙."),
    ("bd-v2-ter-yard-flag", "버들항 신전·뜰 석회암 판석 마당", "terrain", ["버들항", "마당", "판석", "바닥"], "은은한 풍화 결의 옅은 석회암 신전·폐허 앞뜰 판석."),
    # Indoor 4x4 / 8x4 Seamless Calm Low-Contrast Floors (7)
    ("bd-v2-in-floor-dplank", "버들항 실내 넓은 참나무 널마루", "terrain", ["버들항", "실내", "참나무", "마루", "바닥"], "못 자국과 검은 테두리 없이 따뜻한 결이 흐르는 넓은 참나무 마루."),
    ("bd-v2-in-floor-plank", "버들항 실내 밝은 가게 소나무 널", "terrain", ["버들항", "실내", "가게", "마루", "바닥"], "상점과 살림집을 밝히는 정갈한 햇빛 소나무 널마루."),
    ("bd-v2-in-floor-flag", "버들항 실내 회갈색 다듬은 판석", "terrain", ["버들항", "실내", "판석", "돌바닥", "바닥"], "참나무 마루 곁에서도 자연스럽게 어울리는 차분한 실내 돌판석."),
    ("bd-v2-in-floor-ovenf", "버들항 실내 화덕·빵집 헤링본 벽돌", "terrain", ["버들항", "실내", "벽돌", "헤링본", "바닥"], "직각으로 맞물린 따뜻한 테라코타 빵집·부엌 헤링본 벽돌 바닥."),
    ("bd-v2-in-floor-earth", "버들항 실내 다진 흙과 짚 바닥", "terrain", ["버들항", "실내", "흙바닥", "헛간", "바닥"], "차분한 다진 흙 위에 금빛 짚오라기가 드문드문 놓인 농가·창고 바닥."),
    ("bd-v2-in-floor-parquet", "버들항 실내 호두나무 바구니직 쪽마루", "terrain", ["버들항", "실내", "쪽마루", "저택", "바닥"], "저택·집무실 가구를 살려주는 중후한 호두나무 바구니직 쪽마루."),
    ("bd-v2-in-floor-grey", "버들항 실내 청회색 큰 마름돌 판석", "terrain", ["버들항", "실내", "회색판석", "홀", "바닥"], "검은 균열 없이 정돈된 회관·경비실 청회색 마름돌 슬래브 바닥."),
]


def _postprocess_manifest(manifest_path: Path) -> None:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    doc["aiGenerated"] = False
    doc["credits"] = PROCEDURAL_ENGINE
    doc["description"] = f"Procedurally generated 4x4/8x4 seamless Beodeul floors & terrains ({PROCEDURAL_ENGINE}, locked to fable-city.json)."
    for asset in (doc.get("content", {}).get("assets") or {}).values():
        asset["generation"] = {
            "method": "procedural",
            "engine": PROCEDURAL_ENGINE,
        }
    for ts in (doc.get("content", {}).get("tilesets") or {}).values():
        kits = ts.get("structureKits") or []
        meta_arr = ts.get("tileMeta") or []
        for kit in kits:
            if kit.get("ai", {}).get("layerHome") != "lower":
                raise RuntimeError(f"Kit {kit.get('id')} must have layerHome='lower'")
            for row in kit.get("rows") or []:
                if any(t != -1 for t in (row.get("upperTiles") or [])):
                    raise RuntimeError(f"Ground kit {kit.get('id')} has non-empty upperTiles: {row}")
                for tid in row.get("tiles") or []:
                    if tid >= 0:
                        meta_arr[tid]["defaultLayer"] = "lower"
                        meta_arr[tid]["role"] = "terrain"
    manifest_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    items = []
    for pid, ko_name, kind, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        if not png.is_file():
            raise RuntimeError(f"Missing {png}")
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v2/{pid}")
        im = Image.open(png).convert("RGBA")
        w, h = im.width // 16, im.height // 16
        items.append({
            "id": pid,
            "name": ko_name,
            "type": kind,
            "place": "ground",
            "w": w,
            "h": h,
            "tags": tags,
            "words": [ko_name, pid],
            "description": desc,
            "block": [],
        })

    for at_png in sorted(ASSEMBLED_DIR.glob("bd-v2-at-*.png")):
        OG.require_pass(str(at_png), kind="terrain", context="bundle", label=f"beodeul_city/v2/assembled/{at_png.stem}")

    spec_doc = {
        "packId": "beodeul-ogv2-v2",
        "title": "버들항(beodeul_city) v2 바닥·오토타일 전면 재작화 17종 팩",
        "summary": "4x4(64px)/8x4(128x64) 토로이달 심리스 저대비(OKLab dL<=15) 야외 지형 10종(47-블롭 오토타일 원천) 및 실내 바닥 7종",
        "method": "procedural",
        "engine": PROCEDURAL_ENGINE,
        "credits": PROCEDURAL_ENGINE,
        "license": "CC0",
        "palette": str(Path(os.path.relpath(ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json", BUNDLE_DIR))),
        "piecesDir": "pieces",
        "items": items,
    }
    spec_text = json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n"

    dist_dir = BUNDLE_DIR / "dist-pack"
    with tempfile.TemporaryDirectory(prefix="dist-pack-stage-", dir=str(BUNDLE_DIR)) as tmp_str:
        tmp = Path(tmp_str)
        os.symlink(PIECES_DIR, tmp / "pieces")
        staged_spec_doc = dict(spec_doc, palette=str(ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"))
        spec_tmp = tmp / "spec.json"
        spec_tmp.write_text(json.dumps(staged_spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        stage_out = tmp / "dist-pack"
        subprocess.run(
            ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(spec_tmp.relative_to(ROOT)), "--out", str(stage_out.relative_to(ROOT))],
            cwd=ROOT,
            check=True,
        )
        manifest_file = stage_out / "manifest.json"
        _postprocess_manifest(manifest_file)

        SPEC_PATH.write_text(spec_text, encoding="utf-8")
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        shutil.move(str(stage_out), str(dist_dir))

    seed_doc = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    batches = seed_doc.get("batches", [])
    entry = {
        "id": "beodeul-ogv2-v2",
        "spec": "tiledata/beodeul-ogv2-v2/spec.json",
        "piecesDir": "tiledata/beodeul-ogv2-v2/pieces",
        "packDir": "tiledata/beodeul-ogv2-v2/dist-pack",
        "count": 17,
    }
    batches = [b for b in batches if b.get("id") != "beodeul-ogv2-v2"] + [entry]
    seed_doc["batches"] = batches
    SEED_PATH.write_text(json.dumps(seed_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    subprocess.run(["npm", "run", "-s", "harness", "--", "object-gen-v2", "ledger"], cwd=ROOT, check=True)
    print("PACKED & VERIFIED beodeul-ogv2-v2 (17 pieces + 10 assembled 47-blob sheets)")


if __name__ == "__main__":
    main()
