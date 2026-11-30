#!/usr/bin/env python3
"""Compile tiledata/wizarding-ogv2-v5/spec.json -> dist-pack (oprn-store-pack/1),
register wizarding-ogv2-v5 in harness-data/object-gen-v2/seed.json, and rebuild ledger.json.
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

BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v5"
PIECES_DIR = BUNDLE_DIR / "pieces"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"
PALETTE_ABS = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

# (id, ko_name, spec_type, gate_kind, place, tags, desc)
ITEMS_META = [
    # Track 1: 6 Modular Exterior Walls, Jetty Band & Conservatory Wall
    ("wz-v5-wall-gothic-ashlar", "고딕 석회암 성채 조립식 외벽 시트", "structure", "structure", None, ["외벽", "석회암", "고딕", "모듈집"], "64×48 9-슬라이스 및 부벽 기둥을 포함한 스코틀랜드 석회암 외벽 모듈."),
    ("wz-v5-wall-tudor-cream", "튜더 크림 반목조 조립식 외벽 시트", "structure", "structure", None, ["외벽", "반목조", "회벽", "모듈집"], "따뜻한 크림 회벽과 어두운 참나무 골조·돌 기단으로 구성된 튜더 상점 외벽 모듈."),
    ("wz-v5-wall-dark-brick", "마법 상점가 적벽돌 조립식 외벽 시트", "structure", "structure", None, ["외벽", "벽돌", "상점가", "모듈집"], "깊은 적갈색 벽돌과 모서리 석재 코인 블록으로 마감한 마법 골목 외벽 모듈."),
    ("wz-v5-wall-slate-tower", "고원 청회색 점판암 탑 조립식 외벽 시트", "structure", "structure", None, ["외벽", "점판암", "성탑", "모듈집"], "묵직한 청회색 점판암 석재와 부벽 기둥을 갖춘 성채·기숙사 외벽 모듈."),
    ("wz-v5-band-jetty-beams", "튜더 2층 돌출 목조 코벨 띠장", "structure", "structure", None, ["외벽", "돌출보", "목조", "모듈집"], "상층이 앞으로 돌출되는 튜더식 조각 코벨 받침과 그림자 띠장 모듈."),
    ("wz-v5-wall-glass-conservatory", "연철 격자 유리온실 조립식 외벽 시트", "structure", "structure", None, ["외벽", "온실", "유리벽", "모듈집"], "어두운 연철 기둥과 빛나는 식물원 유리창·벽돌 기단으로 구성된 온실 외벽 모듈."),
    # Track 2: 8 Modular Roofs, Front Gables, Wing Valleys & Snow Variants
    ("wz-v5-roof-slate", "고원 청석 슬레이트 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "슬레이트", "박공", "모듈집"], "표준 9패치 경사 지붕, 정면 삼각 박공, L·T·ㄷ 날개 골이음을 담은 청석 슬레이트 지붕 모듈."),
    ("wz-v5-roof-amethyst", "자수정 보라 기와 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "보라기와", "박공", "모듈집"], "표준 9패치 경사 지붕, 정면 삼각 박공, 날개 골이음을 담은 자수정 보라 기와 지붕 모듈."),
    ("wz-v5-roof-verdigris", "청록 동판 파티나 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "청록동판", "박공", "모듈집"], "산화된 청록 동판 기와와 정면 삼각 박공·날개 골이음을 담은 지붕 모듈."),
    ("wz-v5-roof-crimson", "진홍 테라코타 기와 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "붉은기와", "박공", "모듈집"], "따뜻한 진홍 기와와 크림 반목조 박공·날개 골이음을 담은 지붕 모듈."),
    ("wz-v5-roof-mint", "세이지 민트 상점 기와 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "민트기와", "박공", "모듈집"], "마법 과자점·찻집에 어울리는 세이지 민트 기와와 정면 박공·골이음 지붕 모듈."),
    ("wz-v5-roof-snow-slate", "설원 눈 덮인 슬레이트 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "설원지붕", "슬레이트", "모듈집"], "소복한 눈더미가 용마루와 처마·박공에 쌓인 겨울 마을 슬레이트 지붕 모듈."),
    ("wz-v5-roof-snow-timber", "설원 눈 덮인 목재 기와 지붕·박공·골이음 시트", "structure", "structure", None, ["지붕", "설원지붕", "목재기와", "모듈집"], "따뜻한 삼나무 기와 위에 두툼한 겨울 눈이 내려앉은 상점가 지붕 모듈."),
    ("wz-v5-roof-glass-arch", "연철 아치형 유리온실 지붕 9패치 시트", "structure", "structure", None, ["지붕", "온실지붕", "유리", "모듈집"], "연철 용마루 장식과 곡선 유리 볼트 리브로 구성된 약초 온실 지붕 모듈."),
    # Track 3: 18 Swappable Façade & Roof Addons
    ("wz-v5-win-gothic-lancet", "고딕 첨두 스테인드글라스 외벽 창문", "prop", "front_prop", None, ["창문", "고딕창", "스테인드글라스", "모듈집"], "어떤 외벽 위에도 겹쳐 찍는 뾰족 석조 아치 스테인드글라스 창문."),
    ("wz-v5-win-gothic-rose", "고딕 원형 장미 트레이서리 창문", "prop", "front_prop", None, ["창문", "장미창", "고딕", "모듈집"], "박공 아래나 성채 정면에 배치하는 보석빛 원형 석조 장미창."),
    ("wz-v5-win-tudor-lattice", "튜더 마름모 납유리 격자 창문", "prop", "front_prop", None, ["창문", "격자창", "튜더", "모듈집"], "따뜻한 촛불 빛이 비치는 참나무 틀 마름모 격자 창문과 창턱 화분."),
    ("wz-v5-win-arched-stone", "소형 석조 아치 상층 창문", "prop", "front_prop", None, ["창문", "소형창", "아치창", "모듈집"], "다락층이나 좁은 벽 칸에 배치하는 1×1 석조 아치 창문."),
    ("wz-v5-bay-tomes", "마도서·두루마리 돌출 쇼윈도", "structure", "structure", None, ["쇼윈도", "마도서점", "상점창", "모듈집"], "동판 차양 아래 고서적과 양피지 두루마리가 진열된 3/4 돌출 상점 쇼윈도."),
    ("wz-v5-bay-potions", "연금술 발광 물약병 돌출 쇼윈도", "structure", "structure", None, ["쇼윈도", "연금술점", "상점창", "모듈집"], "에메랄드·자수정·황금빛 시약 플라스크가 빛나는 3/4 돌출 약방 쇼윈도."),
    ("wz-v5-bay-sweets", "마법 과자·사탕 병 돌출 쇼윈도", "structure", "structure", None, ["쇼윈도", "과자점", "상점창", "모듈집"], "파스텔 사탕 유리병과 리본 상자·층층 케이크가 진열된 3/4 돌출 과자점 쇼윈도."),
    ("wz-v5-bay-artifacts", "혼천의·수정구 마도구 돌출 쇼윈도", "structure", "structure", None, ["쇼윈도", "마도구점", "상점창", "모듈집"], "황동 혼천의와 푸른 수정구·지팡이 거치대가 진열된 3/4 돌출 마도구 쇼윈도."),
    ("wz-v5-door-gothic-double", "고딕 석조 첨두 아치 참나무 쌍여닫이 정문", "structure", "structure", None, ["문", "성채문", "고딕문", "모듈집"], "조각된 석조 첨두 아치와 철제 장식 참나무 쌍문·돌 계단으로 구성된 대형 정문."),
    ("wz-v5-door-castle-single", "석조 아치 단여닫이 참나무 출입문", "structure", "structure", None, ["문", "석조문", "출입문", "모듈집"], "연철 경첩과 반원 채광창·돌 디딤단을 갖춘 1×2 석조 아치 출입문."),
    ("wz-v5-door-shop-wood", "마법 상점 유리창 목조 출입문", "structure", "structure", None, ["문", "상점문", "목조문", "모듈집"], "따뜻한 상단 유리창과 황동 손잡이·돌 문턱이 달린 1×2 상점 출입문."),
    ("wz-v5-door-conservatory", "연철 아치 유리온실 쌍여닫이 출입문", "structure", "structure", None, ["문", "온실문", "유리문", "모듈집"], "섬세한 연철 장식과 아치 유리창으로 제작된 2×2 온실 정문."),
    ("wz-v5-roof-dormer", "경사 지붕 뾰족 박공 도머 다락창", "structure", "structure", None, ["지붕장식", "도머창", "다락창", "모듈집"], "지붕 경사면 위에 얹는 소형 슬레이트 박공 도머 다락창."),
    ("wz-v5-roof-chimney-stone", "스코틀랜드 석조 쌍연통 굴뚝", "structure", "structure", None, ["지붕장식", "굴뚝", "석조", "모듈집"], "3/4 입체 양감의 다듬은 석조 몸통과 테라코타 쌍연통이 달린 지붕 굴뚝."),
    ("wz-v5-roof-chimney-brick", "마법 골목 적벽돌 코벨 굴뚝", "structure", "structure", None, ["지붕장식", "굴뚝", "벽돌", "모듈집"], "계단식 코벨 머리장식과 도기 연통을 올린 3/4 적벽돌 지붕 굴뚝."),
    ("wz-v5-turret-cone-slate", "슬레이트 고깔 지붕 모서리 원형 포탑", "structure", "structure", None, ["포탑", "고깔지붕", "성탑", "모듈집"], "황동 풍향계 첨탑과 푸른 슬레이트 고깔 지붕·석조 원통 몸체로 이루어진 3×4 모서리 포탑."),
    ("wz-v5-parapet-crenel", "성채 3/4 석조 총안 흉벽 난간", "structure", "structure", None, ["흉벽", "성곽", "난간", "모듈집"], "윗면 석재 두께가 보이는 3/4 탑뷰 성채 총안(메를론) 옥상 흉벽 모듈."),
    ("wz-v5-sign-hanging-iron", "연철 브래킷 무문자 가마솥 문장 걸이 간판", "prop", "front_prop", None, ["간판", "연철", "상점장식", "모듈집"], "글자 없이 황금 가마솥과 별 문양만 새긴 연철 걸이형 상점 간판."),
]


def _write_atomic(path: Path, data: bytes) -> None:
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def main() -> None:
    if len(ITEMS_META) != 32:
        raise RuntimeError(f"Expected 32 items, got {len(ITEMS_META)}")
    items = []
    for pid, ko_name, stype, gkind, place, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        if not png.is_file():
            raise RuntimeError(f"Missing {png}")
        OG.require_pass(str(png), kind=gkind, context="bundle", label=f"wizarding_world/v5/{pid}")
        im = Image.open(png).convert("RGBA")
        w, h = im.width // 16, im.height // 16
        block = [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]
        if pid.startswith(("wz-v5-win-", "wz-v5-sign-")):
            block = []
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
        items.append(entry)

    spec_doc = {
        "packId": "wizarding-ogv2-v5",
        "title": "마법 아카데미·상점가 v5 타일 조립형 건물 키트 32종 팩",
        "summary": "Modular 16px exterior walls (6), pitched/gable/valley/snow/glass roofs (8), and swappable windows/bay shopfronts/doors/chimneys/turrets/parapets (18) for assembling dozens of distinct houses & castle wings.",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": str(Path(os.path.relpath(PALETTE_ABS, BUNDLE_DIR))),
        "piecesDir": "pieces",
        "items": items,
    }
    spec_bytes = (json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    prev_seed_bytes = SEED_PATH.read_bytes() if SEED_PATH.is_file() else None
    seed = json.loads(prev_seed_bytes.decode("utf-8")) if prev_seed_bytes is not None else {"batches": []}
    seed["batches"] = [b for b in seed["batches"] if b["id"] != "wizarding-ogv2-v5"]
    seed["batches"].append({
        "id": "wizarding-ogv2-v5",
        "spec": "tiledata/wizarding-ogv2-v5/spec.json",
        "piecesDir": "tiledata/wizarding-ogv2-v5/pieces",
        "packDir": "tiledata/wizarding-ogv2-v5/dist-pack",
        "count": 32,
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

    print("Packed wizarding-ogv2-v5 (32 items) and updated seed.json + ledger.json")


if __name__ == "__main__":
    main()
