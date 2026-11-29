#!/usr/bin/env python3
"""Compile tiledata/wizarding-ogv2-v4/spec.json -> dist-pack (oprn-store-pack/1),
register wizarding-ogv2-v4 in harness-data/object-gen-v2/seed.json, and rebuild ledger.json.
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

BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v4"
PIECES_DIR = BUNDLE_DIR / "pieces"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"
PALETTE_ABS = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

# (id, ko_name, spec_type, gate_kind, place, tags, desc)
ITEMS_META = [
    # 6 Beodeul-Standard 48x32 Calm Indoor Walls
    ("wall-castle-stone", "마법학교 다듬은 석회암 성벽", "terrain", "terrain", "ground", ["실내", "성벽", "석회암"], "48×32 3열 주기의 고요한 스코틀랜드 석회암 성채 실내 벽면."),
    ("wall-oak-wainscot", "마법학교 회벽과 참나무 웨인스코팅 벽면", "terrain", "terrain", "ground", ["실내", "웨인스코팅", "참나무"], "따뜻한 회벽 상단과 참나무 패널 허리판이 조화를 이루는 기숙사·도서관 벽면."),
    ("wall-greenhouse-brick", "약초학 온실 연철 유리창과 벽돌 벽면", "terrain", "terrain", "ground", ["실내", "온실", "벽돌"], "차분한 연철 격자 유리창과 적갈색 벽돌 하단으로 구성된 온실 실내 벽면."),
    ("wall-shop-plaster", "호그스미드 상점 따뜻한 회벽·목재 징두리 벽면", "terrain", "terrain", "ground", ["실내", "상점", "호그스미드"], "부드러운 크림 회벽과 차분한 목재 허리판으로 마감한 마법 상점 벽면."),
    ("wall-dungeon-slate", "지하 마법약 교실 청회색 점판암 석벽", "terrain", "terrain", "ground", ["실내", "지하", "점판암"], "은은한 이끼 줄눈이 흐르는 청회색 지하 연금술 연구실 석벽."),
    ("wall-infirmary-lime", "성채 병동 밝은 회백 석회암 벽면", "terrain", "terrain", "ground", ["실내", "병동", "석회암"], "단정하고 차분한 회백색 회벽과 다듬은 석재 하단 병동 벽면."),
    # 3 Beodeul-Standard 48x48 8px Wall-Top Edges
    ("edge-stone", "마법학교 석조 벽 윗면 8px 테두리", "terrain", "terrain", "ground", ["실내", "테두리", "석조"], "방 둘레 위에서 본 8px 두께의 다듬은 성채 돌벽 윗면 테두리 9조각."),
    ("edge-oak", "마법학교 참나무 벽 윗면 8px 테두리", "terrain", "terrain", "ground", ["실내", "테두리", "참나무"], "방 둘레 위에서 본 8px 두께의 참나무 들보 벽 윗면 테두리 9조각."),
    ("edge-dungeon", "마법학교 지하 점판암 벽 윗면 8px 테두리", "terrain", "terrain", "ground", ["실내", "테두리", "지하"], "방 둘레 위에서 본 8px 두께의 어두운 점판암 벽 윗면 테두리 9조각."),
    # 4 Partition Doors & Open 3/4 Sidedoors
    ("door-gothic-arch", "마법학교 석조 고딕 아치 실내 통로문", "structure", "structure", None, ["실내", "문", "고딕문"], "위·아래 방 사이 가로 칸막이에 다는 3칸 높이 석조 고딕 첨두 아치 통로문."),
    ("door-oak-frame", "마법학교 참나무 문틀 실내 통로문", "structure", "structure", None, ["실내", "문", "참나무"], "위·아래 방 사이 가로 칸막이에 다는 3칸 높이 참나무 문틀 통로문."),
    ("sidedoor-stone", "마법학교 석조 옆 칸막이 트인 문목", "structure", "structure", None, ["실내", "옆문", "문목"], "왼·오른 방 사이 세로 칸막이 3줄 틈에 다는 석조 벽 끝머리와 돌 문지방."),
    ("sidedoor-oak", "마법학교 참나무 옆 칸막이 트인 문목", "structure", "structure", None, ["실내", "옆문", "문목"], "왼·오른 방 사이 세로 칸막이 3줄 틈에 다는 참나무 벽 끝머리와 나무 문지방."),
    # 3 Selective Wall Hangings
    ("wz-v4-in-gothic-window", "마법학교 고딕 첨두 스테인드글라스 창", "prop", "front_prop", None, ["실내", "창문", "고딕"], "북쪽 석벽에 선택적으로 거는 밤하늘 빛 고딕 첨두 스테인드글라스 창문."),
    ("wz-v4-in-portrait-cluster", "마법학교 비대칭 마법사 초상화 액자 묶음", "prop", "front_prop", None, ["실내", "초상화", "액자"], "크기와 구도가 다른 세 점의 금테 마법사 초상화·풍경화 벽걸이 묶음."),
    ("wz-v4-in-wall-sconce-pair", "마법학교 연철 쌍횃불 벽걸이 촛대", "prop", "front_prop", None, ["실내", "횃불", "조명"], "북쪽 석벽에 거는 따뜻한 불꽃의 연철 벽걸이 쌍횃불."),
    # 4 Grounded 3/4 Stairs
    ("wz-v4-stair-stone-up", "마법학교 성채 석조 오르막 계단", "structure", "structure", None, ["계단", "석조", "성채"], "조각 석조 난간과 디딤돌이 북쪽으로 오르는 3/4 성채 돌계단."),
    ("wz-v4-stair-stone-down", "마법학교 성채 석조 내리막 계단", "structure", "structure", None, ["계단", "석조", "지하"], "석조 난간 턱 안쪽으로 지하 층계참이 내려가는 3/4 성채 내리막 돌계단."),
    ("wz-v4-stair-oak-up", "호그스미드·기숙사 참나무 오르막 계단", "structure", "structure", None, ["계단", "참나무", "실내"], "깎은 기둥 난간과 따뜻한 참나무 디딤판으로 위층에 오르는 3/4 나무 계단."),
    ("wz-v4-stair-oak-down", "호그스미드·기숙사 참나무 내리막 계단", "structure", "structure", None, ["계단", "참나무", "지하"], "참나무 난간 턱 너머 아래층으로 내려가는 3/4 나무 내리막 계단."),
    # 5 Seasonal & Highland Outdoor Nature Sprites
    ("wz-v4-nat-snow-pine", "호그스미드 눈 덮인 고대 전나무", "organic", "organic", None, ["호그스미드", "눈소나무", "나무", "설원"], "소복한 흰 눈더미가 짙푸른 침엽 가지 위에 얹혀 설원에 자연스럽게 녹아드는 전나무."),
    ("wz-v4-nat-snow-pine-small", "호그스미드 작은 눈 덮인 가문비나무", "organic", "organic", None, ["호그스미드", "눈소나무", "나무", "설원"], "상점가 골목과 눈밭 가장자리를 채우는 아담한 눈 덮인 가문비나무."),
    ("wz-v4-nat-highland-oak", "스코틀랜드 고원 거대 참나무", "organic", "organic", None, ["마법학교", "참나무", "나무", "숲"], "풍성한 3/4 다층 수관과 묵직한 뿌리 밑동을 갖춘 고원 활엽 거목."),
    ("wz-v4-nat-courtyard-hedge", "성채 안뜰 석조 연석 회양목 생울타리", "structure", "structure", None, ["마법학교", "생울타리", "정원", "안뜰"], "다듬은 석회암 화단 연석 위에 단정히 깎은 3/4 회양목 생울타리."),
    ("wz-v4-nat-lake-reeds-rock", "검은 호수 물가 갈대와 이끼 바위", "organic", "organic", None, ["검은호수", "바위", "갈대", "자연"], "이끼 낀 고원 암석과 물가 부들·갈대 수풀이 어우러진 호숫가 자연물."),
    # 3 Re-authored Calm Beodeul-Standard Phase-7 Indoor Props
    ("wz-ogv2-house-hourglass-pedestal", "마법학교 사대 기숙사 보석 점수 모래시계대", "tall_furniture", "tall_furniture", None, ["실내", "대연회장", "모래시계"], "조각 석회암 기단과 고풍 청동 기둥 안에 루비·에메랄드·사파이어·호박 보석 모래가 담긴 점수대."),
    ("wz-ogv2-floating-candelabra-hearth", "기숙사 휴게실 마법 불꽃 석조 벽난로", "tall_furniture", "tall_furniture", None, ["실내", "기숙사", "벽난로", "조명"], "문장 부조가 새겨진 깊은 석조 벽난로와 에메랄드·호박빛 마법 불꽃 및 황동 촛대."),
    ("wz-ogv2-sorting-lectern-owl", "마법학교 청동 부엉이 교장 연단", "tall_furniture", "tall_furniture", None, ["실내", "대연회장", "연단"], "버건디 양탄자가 깔린 석조 단상 위에 고풍 청동 부엉이 독서대와 마법서를 올린 연단."),
]


def _validate_staged_manifest(manifest_path: Path) -> None:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    tilesets = (doc.get("content") or {}).get("tilesets") or {}
    if not tilesets:
        raise RuntimeError("No tilesets in staged manifest.json")
    for ts in tilesets.values():
        pass_arr = ts.get("passability") or []
        meta_arr = ts.get("tileMeta") or []
        for kit in ts.get("structureKits") or []:
            kid = kit.get("id") or ""
            if kid.startswith(("wall-", "edge-")):
                for row in kit.get("rows") or []:
                    for tid in row.get("tiles") or []:
                        if tid < 0:
                            continue
                        p = pass_arr[tid]
                        m = meta_arr[tid]
                        if any(p.values()) or m.get("passage") != "blocked":
                            raise RuntimeError(
                                f"Kit {kid} tile {tid} must be blocked, got passability={p} passage={m.get('passage')}"
                            )


def _write_atomic(path: Path, data: bytes) -> None:
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def main() -> None:
    if len(ITEMS_META) != 28:
        raise RuntimeError(f"Expected 28 items, got {len(ITEMS_META)}")
    items = []
    for pid, ko_name, stype, gkind, place, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        if not png.is_file():
            raise RuntimeError(f"Missing {png}")
        OG.require_pass(str(png), kind=gkind, context="bundle", label=f"wizarding_world/v4/{pid}")
        im = Image.open(png).convert("RGBA")
        w, h = im.width // 16, im.height // 16
        passage: str | None = None
        if pid.startswith(("wall-", "edge-")):
            block = [[x, y] for y in range(h) for x in range(w)]
            passage = "blocked"
        elif place == "ground":
            block = []
        elif pid.startswith(("door-", "sidedoor-", "wz-v4-in-")):
            block = []
        elif pid.startswith("wz-v4-stair-"):
            block = []
        else:
            block = [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]
        entry: dict[str, object] = {
            "id": pid,
            "name": ko_name,
            "type": stype,
            "w": w,
            "h": h,
            "tags": tags,
            "words": [ko_name, pid],
            "description": desc,
            "block": block,
        }
        if place:
            entry["place"] = place
        if passage:
            entry["passage"] = passage
        items.append(entry)

    spec_doc = {
        "packId": "wizarding-ogv2-v4",
        "title": "마법학교·호그스미드 v4 버들항 표준 실내 건축·계단·설원 자연물 28종 팩",
        "summary": "Beodeul-standard 3x2 calm indoor walls (6), 8px wall-top edges (3), doors & open sidedoors (4), wall hangings (3), 3/4 stone/oak stairs (4), winter snow pines & highland flora (5), and calm Great Hall/hearth props (3)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": str(Path(os.path.relpath(PALETTE_ABS, BUNDLE_DIR))),
        "piecesDir": "pieces",
        "items": items,
    }
    spec_bytes = (json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    prev_seed_bytes = SEED_PATH.read_bytes() if SEED_PATH.is_file() else None
    seed = json.loads(prev_seed_bytes.decode("utf-8")) if prev_seed_bytes is not None else {"batches": []}
    seed["batches"] = [b for b in seed["batches"] if b["id"] != "wizarding-ogv2-v4"]
    seed["batches"].append({
        "id": "wizarding-ogv2-v4",
        "spec": "tiledata/wizarding-ogv2-v4/spec.json",
        "piecesDir": "tiledata/wizarding-ogv2-v4/pieces",
        "packDir": "tiledata/wizarding-ogv2-v4/dist-pack",
        "count": 28,
    })
    next_seed_bytes = (json.dumps(seed, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    dist_dir = BUNDLE_DIR / "dist-pack"
    prev_spec_bytes = SPEC_PATH.read_bytes() if SPEC_PATH.is_file() else None

    with tempfile.TemporaryDirectory(prefix="dist-pack-stage-", dir=str(BUNDLE_DIR)) as tmp_str:
        tmp = Path(tmp_str)
        os.symlink(PIECES_DIR, tmp / "pieces")
        staged_spec_doc = dict(spec_doc, palette=str(PALETTE_ABS))
        spec_tmp = tmp / "spec.json"
        spec_tmp.write_bytes((json.dumps(staged_spec_doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

        stage_out = tmp / "dist-pack"
        subprocess.run(
            [
                "npm", "run", "-s", "harness", "--", "object-gen-v2", "pack",
                str(spec_tmp.relative_to(ROOT)), "--out", str(stage_out.relative_to(ROOT)),
            ],
            cwd=ROOT,
            check=True,
        )
        manifest_file = stage_out / "manifest.json"
        if not manifest_file.is_file():
            raise RuntimeError("Pack failed to produce manifest.json in staging directory")
        _validate_staged_manifest(manifest_file)

        dist_backup = tmp / "prev-dist-pack"
        had_prev_dist = dist_dir.exists()
        new_pack_installed = False
        try:
            if had_prev_dist:
                os.replace(dist_dir, dist_backup)
            os.replace(stage_out, dist_dir)
            new_pack_installed = True
            _write_atomic(SPEC_PATH, spec_bytes)
            _write_atomic(SEED_PATH, next_seed_bytes)
            subprocess.run(["npm", "run", "-s", "harness", "--", "object-gen-v2", "ledger"], cwd=ROOT, check=True)
        except Exception:
            if new_pack_installed and dist_dir.exists():
                shutil.rmtree(dist_dir, ignore_errors=True)
            if had_prev_dist and dist_backup.exists():
                os.replace(dist_backup, dist_dir)
            if prev_spec_bytes is not None:
                _write_atomic(SPEC_PATH, prev_spec_bytes)
            elif SPEC_PATH.exists():
                SPEC_PATH.unlink()
            if prev_seed_bytes is not None:
                _write_atomic(SEED_PATH, prev_seed_bytes)
            raise

    print("Packed wizarding-ogv2-v4 (28 items) and updated seed.json + ledger.json")


if __name__ == "__main__":
    main()
