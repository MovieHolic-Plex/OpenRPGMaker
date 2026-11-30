#!/usr/bin/env python3
"""Generate tiledata/wizarding-ogv2-v3/spec.json, compile oprn-store-pack/1, update seed.json, and rebuild ledger.json.

Provenance: The 15 64x64 pieces in tiledata/wizarding-ogv2-v3/pieces/ are produced deterministically
by procedural Python scripts (scripts/content/ogv2-wizarding-v3/f01..f04_*.py) locked to fable-city.json.
Accordingly, the compiled manifest records method="procedural" (aiGenerated=False, no generative model field).
All 15 terrain/floor structure kits are placed on the lower layer (place="ground", defaultLayer="lower",
layerHome="lower"), with Black Lake preserving blocked passability on its lower-layer tiles.

Note: Owner waivers for bundled/shared gating live separately under harness-data/object-gate/waivers/
and are tied to explicit owner decisions; this script does not write or renew waivers.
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

BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3"
PIECES_DIR = BUNDLE_DIR / "pieces"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"

SOLID = {"up": False, "down": False, "left": False, "right": False}
PROCEDURAL_ENGINE = "scripts/content/ogv2-wizarding-v3 (f01..f04_*.py)"

ITEMS_META = [
    # Outdoor 4x4 Seamless Low-Contrast Terrains (7)
    ("wz-v3-ter-highland-grass", "스코틀랜드 고원 잔잔한 이끼 잔디", "terrain", ["마법학교", "잔디", "풀밭", "바닥"], "4×4(64px) 주기로 부드럽게 이어지는 저대비 스코틀랜드 고원 잔디 바탕."),
    ("wz-v3-ter-snowfield", "호그스미드 겨울 소복한 설원 바탕", "terrain", ["호그스미드", "눈밭", "설원", "바닥"], "눈 덮인 상점 지붕과 조화롭게 어우러지는 4×4(64px) 차분한 겨울 눈밭 바탕."),
    ("wz-v3-ter-black-lake", "검은 호수 잔잔한 심연 수면", "terrain", ["검은호수", "물", "호수", "바닥"], "고딕 보트하우스와 나룻배 등불이 선명히 비치는 4×4(64px) 깊은 남색 호수 수면."),
    ("wz-v3-ter-forest-dirt", "금지된 숲 이끼 낀 오솔길 흙바닥", "terrain", ["금지된숲", "흙길", "오솔길", "바닥"], "전나무 숲 가장자리로 이어지는 4×4(64px) 촉촉한 갈색 산길 흙바닥."),
    ("wz-v3-ter-flagstone-road", "마법학교 안뜰 넓은 석회암 판석 길", "terrain", ["마법학교", "포석", "안뜰", "돌길", "바닥"], "16px 격자를 가로질러 넓게 엇갈린 저대비 고성 석회암 판석 포장."),
    ("wz-v3-ter-snow-cobble", "호그스미드 눈 쓸어낸 둥근 조약돌 길", "terrain", ["호그스미드", "조약돌", "눈길", "골목", "바닥"], "서리 낀 틈새와 따뜻한 회갈색 조약돌이 4×4(64px) 주기로 맞물린 마을 거리."),
    ("wz-v3-ter-quidditch-turf", "퀴디치 경기장 줄깎기 잔디 구장 바닥", "terrain", ["퀴디치", "잔디", "구장", "바닥"], "넓은 2칸 폭 줄깎기 명암으로 정돈된 차분한 야외 퀴디치 구장 잔디."),
    # Indoor 4x4 Seamless Calm Low-Contrast Floors (8)
    ("wz-v3-in-floor-flagstone", "대연회장·회랑 넓은 석회암 슬래브 바닥", "terrain", ["실내", "대연회장", "석회암", "바닥"], "가구를 해치지 않는 은은한 줄눈의 4×4(64px) 엇갈림 회백색 석회암 바닥."),
    ("wz-v3-in-floor-oak-wide", "교실·도서관·주점 긴 참나무 널마루", "terrain", ["실내", "마루", "도서관", "주점", "바닥"], "검은 테두리 없이 따뜻한 꿀빛 나무결이 길게 흐르는 4×4(64px) 참나무 마루."),
    ("wz-v3-in-floor-carpet-burgundy", "기숙사·휴게실 톤온톤 버건디 능직 양탄자", "terrain", ["실내", "기숙사", "양탄자", "카펫", "바닥"], "은은한 능직 마름모 결과 깊은 버건디 색감으로 침대·소파를 살려주는 양탄자."),
    ("wz-v3-in-floor-dungeon-slate", "지하 마법약 교실 청회색 점판암 바닥", "terrain", ["실내", "지하", "마법약교실", "돌바닥"], "차분한 청록·남회색 석판이 넓게 맞물린 지하 연금술 연구실 점판암 바닥."),
    ("wz-v3-in-floor-sweet-terrazzo", "허니듀크 크림·로즈 파스텔 테라조 타일", "terrain", ["실내", "허니듀크", "과자점", "타일", "바닥"], "부드러운 크림과 연분홍 대각선 타일이 잔잔하게 이어지는 과자점 바닥."),
    ("wz-v3-in-floor-greenhouse-loam", "약초학 온실 다진 흙과 테라코타 디딤돌", "terrain", ["실내", "온실", "약초학", "흙바닥"], "다진 온실 흙 위로 둥근 테라코타 디딤돌과 이끼가 자연스럽게 놓인 바닥."),
    ("wz-v3-in-floor-infirmary-marble", "성채 병동 연마 회백색 대리석 바닥", "terrain", ["실내", "병동", "대리석", "바닥"], "은은한 광물 결이 흐르는 청결하고 차분한 병동 연마 대리석 슬래브 바닥."),
    ("wz-v3-in-floor-walnut-herringbone", "지팡이점·천문실 다크 월넛 헤링본 마루", "terrain", ["실내", "지팡이점", "천문실", "헤링본", "바닥"], "황동 기구와 마도서가 돋보이는 중후한 짙은 호두나무 헤링본 마루."),
]


def _postprocess_manifest(manifest_path: Path) -> None:
    """Enforce lower-layer blocked passability on Black Lake and accurate procedural provenance."""
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    doc["aiGenerated"] = False
    doc["credits"] = PROCEDURAL_ENGINE
    doc["description"] = f"Procedurally generated 4x4 seamless terrains & floors ({PROCEDURAL_ENGINE}, locked to fable-city.json)."
    for asset in (doc.get("content", {}).get("assets") or {}).values():
        asset["generation"] = {
            "method": "procedural",
            "engine": PROCEDURAL_ENGINE,
        }

    for ts in (doc.get("content", {}).get("tilesets") or {}).values():
        kits = ts.get("structureKits") or []
        pass_arr = ts.get("passability") or []
        meta_arr = ts.get("tileMeta") or []
        for kit in kits:
            # Verify all 15 ground kits sit on the lower layer (upperTiles all -1)
            if kit.get("ai", {}).get("layerHome") != "lower":
                raise RuntimeError(f"Kit {kit.get('id')} must have layerHome='lower'")
            for row in kit.get("rows") or []:
                if any(t != -1 for t in (row.get("upperTiles") or [])):
                    raise RuntimeError(f"Ground kit {kit.get('id')} has non-empty upperTiles: {row}")
                if kit.get("id") == "wz-v3-ter-black-lake":
                    for tid in row.get("tiles") or []:
                        if tid >= 0:
                            pass_arr[tid] = dict(SOLID)
                            meta_arr[tid]["passage"] = "blocked"
                            meta_arr[tid]["defaultLayer"] = "lower"
                            meta_arr[tid]["role"] = "water"
                else:
                    for tid in row.get("tiles") or []:
                        if tid >= 0:
                            meta_arr[tid]["defaultLayer"] = "lower"
                            meta_arr[tid]["role"] = "terrain"

    manifest_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if len(ITEMS_META) != 15:
        raise RuntimeError(f"Expected 15 items, got {len(ITEMS_META)}")

    items = []
    for pid, ko_name, kind, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        if not png.is_file():
            raise RuntimeError(f"Missing {png}")
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"wizarding_world/v3/{pid}")
        im = Image.open(png).convert("RGBA")
        w, h = im.width // 16, im.height // 16
        blocked = [[x, y] for y in range(h) for x in range(w)] if pid == "wz-v3-ter-black-lake" else []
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
            "block": blocked,
        })

    spec_doc = {
        "packId": "wizarding-ogv2-v3",
        "title": "마법학교·호그스미드 v3 바닥·오토타일 전면 재작화 15종 팩",
        "summary": "4x4(64px) 토로이달 심리스 저대비 절차적 픽셀 야외 지형 7종(블롭 오토타일 원천) 및 실내 바닥 8종",
        "method": "procedural",
        "engine": PROCEDURAL_ENGINE,
        "credits": PROCEDURAL_ENGINE,
        "license": "CC0",
        "palette": str(
            Path(os.path.relpath(ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json", BUNDLE_DIR))
        ),
        "piecesDir": "pieces",
        "items": items,
    }
    spec_text = json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n"

    dist_dir = BUNDLE_DIR / "dist-pack"
    with tempfile.TemporaryDirectory(prefix="dist-pack-stage-", dir=str(BUNDLE_DIR)) as tmp_str:
        tmp = Path(tmp_str)
        # Stage spec.json inside tmp with symlinked pieces + absolute palette so live SPEC_PATH
        # is untouched until pack + lower-layer postprocessing succeed!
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
        if not manifest_file.is_file():
            raise RuntimeError("Pack failed to produce manifest.json in staging directory")
        _postprocess_manifest(manifest_file)

        # Atomically replace live spec.json and dist-pack only after staged pack succeeded
        spec_replace_tmp = BUNDLE_DIR / ".spec.json.tmp"
        spec_replace_tmp.write_text(spec_text, encoding="utf-8")
        os.replace(spec_replace_tmp, SPEC_PATH)

        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        shutil.move(str(stage_out), str(dist_dir))

    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    seed["batches"] = [b for b in seed["batches"] if b["id"] != "wizarding-ogv2-v3"]
    seed["batches"].append({
        "id": "wizarding-ogv2-v3",
        "spec": "tiledata/wizarding-ogv2-v3/spec.json",
        "piecesDir": "tiledata/wizarding-ogv2-v3/pieces",
        "packDir": "tiledata/wizarding-ogv2-v3/dist-pack",
        "count": 15,
    })
    SEED_PATH.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Updated harness-data/object-gen-v2/seed.json (+wizarding-ogv2-v3)")

    subprocess.run(["npm", "run", "-s", "harness", "--", "object-gen-v2", "ledger"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
