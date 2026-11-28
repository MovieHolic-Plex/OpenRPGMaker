#!/usr/bin/env python3
"""저밀도 테마 번들 8종에 object-gen-v2 Carbon Medium 핵심 기물 덧붙이기 굽기 (append-only).

대상 번들 (총 18종 기물 편입):
  - sf_station         (+3): sf-ogv2-stasis-pod, sf-ogv2-holo-console, sf-ogv2-reactor-core
  - wasteland_ruins    (+1): wl-ogv2-scrap-generator
  - sky_island         (+1): si-ogv2-aether-waystone
  - prehistoric        (+1): ph-ogv2-mammoth-totem-fire
  - steampunk_city     (+1): sp-ogv2-brass-boiler-engine
  - gothic_manor       (+4): gm-ogv2-pipe-organ-altar, gm-ogv2-gallery-triptych, gm-ogv2-gallery-vitrine, gm-ogv2-gallery-statue-ropes
  - pirate_isles       (+1): pi-ogv2-captain-chart-chest
  - atlas_biome_interior (+6): hand-interior:ogv2:shipping-bin, artisan-kegs, cheese-butter-churn, seed-potting-bench, chicken-coop, hay-trough

사용법:
  python3 scripts/content/bake_ogv2_genre_bundles.py manifest
  python3 scripts/content/bake_ogv2_genre_bundles.py gate
  python3 scripts/content/bake_ogv2_genre_bundles.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

GENRE_DIR = ROOT / "tiledata" / "genre-boost-ogv2"
MANIFEST_PATH = GENRE_DIR / "waiver-manifest.json"
OWN_PATH = GENRE_DIR / "baked.json"
REPORT_PATH = GENRE_DIR / "bake-report.json"

WAIVER_BATCH_ID = "owner-ogv2-genres18-2026-11-28"
T = 16

BUNDLES = {
    "sf_station": ("sfStation", "public/assets/sf-station/sf-station-chipset.png", "SF 정거장"),
    "wasteland_ruins": ("wastelandRuins", "public/assets/wasteland-ruins/wasteland-ruins-chipset.png", "폐허·황무지"),
    "sky_island": ("skyIsland", "public/assets/sky-island/sky-island-chipset.png", "하늘섬"),
    "prehistoric": ("prehistoric", "public/assets/prehistoric/prehistoric-chipset.png", "선사시대"),
    "steampunk_city": ("steampunkCity", "public/assets/steampunk-city/steampunk-city-chipset.png", "스팀펑크 도시"),
    "gothic_manor": ("gothicManor", "public/assets/gothic-manor/gothic-manor-chipset.png", "고딕 저택"),
    "pirate_isles": ("pirateIsles", "public/assets/pirate-isles/pirate-isles-chipset.png", "해적 군도"),
    "atlas_biome_interior": ("atlasBiomeInterior", "public/assets/atlas-interior/interior-chipset.png", "판타지·농장 실내"),
}

# (bundle_id, kit_id, png_rel, gate_kind, w, h, hang_mode, ko, desc, tags)
ITEMS = [
    # sf_station (+3)
    ("sf_station", "sf-ogv2-stasis-pod", "tiledata/special-ogv2/pieces/sp-ogv2-sf-stasis-pod.png",
     "tall_furniture", 2, 3, False, "우주정거장 생체 배양 크라이오 포드", "청록 생체 배양액과 바이탈 모니터를 갖춘 크라이오 포드.", ["sf", "연구소", "배양포드", "크라이오"]),
    ("sf_station", "sf-ogv2-holo-console", "tiledata/special-ogv2/pieces/sp-ogv2-sf-holo-console.png",
     "low_furniture", 3, 2, False, "우주정거장 홀로그램 작전 콘솔", "성계 궤도 홀로그램이 투사되는 함교 지휘 콘솔.", ["sf", "함교", "홀로그램", "콘솔", "제어반"]),
    ("sf_station", "sf-ogv2-reactor-core", "tiledata/special-ogv2/pieces/sp-ogv2-sf-reactor-core.png",
     "structure", 3, 3, False, "우주정거장 플라즈마 발전 코어", "안전 난간과 고에너지 코어를 갖춘 플라즈마 반응로.", ["sf", "발전기", "플라즈마", "코어", "기관실"]),
    # wasteland_ruins (+1)
    ("wasteland_ruins", "wl-ogv2-scrap-generator", "tiledata/genre-boost-ogv2/pieces/wr-ogv2-scrap-generator.png",
     "low_furniture", 3, 3, False, "폐허 수제 디젤 발전기 & 드럼통", "녹슨 배기관과 연료 드럼통이 연결된 황무지 비상 발전기.", ["wasteland", "폐허", "발전기", "드럼통"]),
    # sky_island (+1)
    ("sky_island", "si-ogv2-aether-waystone", "tiledata/genre-boost-ogv2/pieces/sk-ogv2-aether-waystone.png",
     "structure", 3, 3, False, "하늘섬 에테르 부유 제단석", "백대리석 룬 좌대 위 부유하는 청록 에테르 크리스탈 성소.", ["sky-island", "하늘섬", "크리스탈", "제단", "워프석"]),
    # prehistoric (+1)
    ("prehistoric", "ph-ogv2-mammoth-totem-fire", "tiledata/genre-boost-ogv2/pieces/pr-ogv2-mammoth-totem-fire.png",
     "structure", 3, 3, False, "선사 매머드 상아 화덕 & 토템", "거대 매머드 상아와 부족 토템이 감싼 모닥불 바비큐 화덕.", ["prehistoric", "선사", "화덕", "토템", "모닥불"]),
    # steampunk_city (+1)
    ("steampunk_city", "sp-ogv2-brass-boiler-engine", "tiledata/genre-boost-ogv2/pieces/sp-ogv2-brass-boiler-engine.png",
     "structure", 3, 3, False, "스팀펑크 황동 증기 보일러 기관", "리벳 동판 압력 보일러와 압력계·주철 플라이휠 증기 기관.", ["steampunk", "스팀펑크", "보일러", "증기기관", "기계"]),
    # gothic_manor (+4)
    ("gothic_manor", "gm-ogv2-pipe-organ-altar", "tiledata/genre-boost-ogv2/pieces/gm-ogv2-pipe-organ-altar.png",
     "tall_furniture", 3, 3, False, "고딕 저택 대성당 파이프 오르간", "첨탑 마호가니 케이스와 은빛 파이프·촛대가 늘어선 고딕 파이프 오르간.", ["gothic", "고딕", "저택", "파이프오르간", "악기"]),
    ("gothic_manor", "gm-ogv2-gallery-triptych", "tiledata/special-ogv2/pieces/sp-ogv2-gallery-triptych.png",
     "wall_mounted", 3, 2, True, "고딕 미술관 금장 3연작 초상화", "금장 바로크 액자에 담긴 초상화와 풍경 3연작.", ["gothic", "저택", "미술관", "액자", "초상화"]),
    ("gothic_manor", "gm-ogv2-gallery-vitrine", "tiledata/special-ogv2/pieces/sp-ogv2-gallery-vitrine.png",
     "tall_furniture", 2, 3, False, "고딕 수집실 유리 유물 진열장", "고대 가면과 성유물이 전시된 유리 진열장.", ["gothic", "저택", "진열장", "유물"]),
    ("gothic_manor", "gm-ogv2-gallery-statue-ropes", "tiledata/special-ogv2/pieces/sp-ogv2-gallery-statue-ropes.png",
     "tall_furniture", 3, 3, False, "대리석 천사 조각상 & 벨벳 차단봉", "대리석 날개 조각상과 붉은 벨벳 로프 차단봉.", ["gothic", "저택", "미술관", "조각상"]),
    # pirate_isles (+1)
    ("pirate_isles", "pi-ogv2-captain-chart-chest", "tiledata/genre-boost-ogv2/pieces/pi-ogv2-captain-chart-chest.png",
     "low_furniture", 3, 2, False, "해적 선장 해도 작전탁 & 보물상자", "단검으로 고정한 보물지도 작전 테이블과 금화가 넘치는 보물상자.", ["pirate", "해적", "선장실", "해도", "보물상자"]),
    # atlas_biome_interior (+6 farm-ogv2)
    ("atlas_biome_interior", "hand-interior:ogv2:shipping-bin", "tiledata/farm-ogv2/pieces/fm-ogv2-shipping-bin.png",
     "container", 3, 2, False, "농장 작물 출하 상자", "철제 띠 원목 상자 안에 수확 작물이 가득 담긴 농장 출하함.", ["농장", "목장", "출하상자", "상자"]),
    ("atlas_biome_interior", "hand-interior:ogv2:artisan-kegs", "tiledata/farm-ogv2/pieces/fm-ogv2-artisan-kegs.png",
     "low_furniture", 3, 2, False, "오크 발효통 & 잼·절임 가공기", "오크 숙성 배럴 2통과 수제 잼·피클 병조림 가공 선반.", ["농장", "양조", "발효통", "오크통"]),
    ("atlas_biome_interior", "hand-interior:ogv2:cheese-butter-churn", "tiledata/farm-ogv2/pieces/fm-ogv2-cheese-butter-churn.png",
     "low_furniture", 2, 2, False, "치즈 압착기 & 버터 교반기", "황금 치즈 휠 스크류 압착기와 원목 버터 교반통.", ["농장", "목장", "치즈", "버터"]),
    ("atlas_biome_interior", "hand-interior:ogv2:seed-potting-bench", "tiledata/farm-ogv2/pieces/fm-ogv2-seed-potting-bench.png",
     "low_furniture", 3, 2, False, "온실 모종·원예 작업대", "원예 도구 타공판과 테라코타 화분·모종 트레이·물뿌리개 작업대.", ["농장", "온실", "모종", "작업대"]),
    ("atlas_biome_interior", "hand-interior:ogv2:chicken-coop", "tiledata/farm-ogv2/pieces/fm-ogv2-chicken-coop.png",
     "structure", 3, 3, False, "농장 아담한 원목 닭장", "붉은 기와지붕과 산란함 달걀·사료통이 있는 원목 닭장.", ["농장", "목장", "닭장", "가축"]),
    ("atlas_biome_interior", "hand-interior:ogv2:hay-trough", "tiledata/farm-ogv2/pieces/fm-ogv2-hay-trough.png",
     "low_furniture", 3, 2, False, "외양간 건초 여물통", "황금 건초가 수북한 목재 여물통과 양동이 세트.", ["농장", "외양간", "마구간", "건초", "여물통"]),
]


def write_manifest() -> None:
    seen = set()
    m_items = []
    for bundle_id, kit_id, png_rel, gk, w, h, *_r in ITEMS:
        p = ROOT / png_rel
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{kit_id}: {im.size} != {(w * T, h * T)}"
        arr = np.asarray(im)
        cnt = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
        assert cnt == 0, f"{kit_id}: {cnt} pure black px"
        if png_rel not in seen:
            seen.add(png_rel)
            m_items.append({"png": png_rel, "kind": gk, "label": f"{bundle_id}/{kit_id}"})
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (15 unique PNGs across 8 genre bundles).",
        "items": m_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(m_items)} unique PNGs -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for bundle_id, kit_id, png_rel, gk, *_r in ITEMS:
        im = Image.open(ROOT / png_rel).convert("RGBA")
        why = OG.refusal(im, kind=gk, context="bundle")
        if why is None:
            opened.append(f"{bundle_id}/{kit_id}")
        else:
            blocked.append((f"{bundle_id}/{kit_id}", why))
    return opened, blocked


def bake(dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked))

    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "bundles": {}}
    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    by_bundle: dict[str, list[tuple]] = {}
    for it in ITEMS:
        by_bundle.setdefault(it[0], []).append(it)

    summary = {}
    for bundle_id, b_items in by_bundle.items():
        stem, png_rel, theme_ko = BUNDLES[bundle_id]
        png_path = ROOT / png_rel
        ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"

        sheet = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = ts["tilesPerRow"]
        assert cols == 48, (bundle_id, cols)
        count0 = ts["count"]
        b_own: dict[str, int] = own["bundles"].setdefault(bundle_id, {})
        count = max([count0] + [v + 1 for v in b_own.values()])

        mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
        new_kits = []

        for _bid, kit_id, item_png, _gk, w, h, hang_mode, ko, desc, tags in b_items:
            im = Image.open(ROOT / item_png).convert("RGBA")
            krows = []
            for ry in range(h):
                ups = []
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                    if not cell.getbbox():
                        ups.append(-1)
                        continue
                    is_walk = hang_mode or (ry == 0)
                    solid = not is_walk
                    pkey = f"{kit_id}:{rx},{ry}"
                    if pkey in b_own:
                        tid = b_own[pkey]
                    else:
                        tid = count
                        count += 1
                        b_own[pkey] = tid
                    mine[tid] = (
                        cell,
                        SOLID if solid else PASS,
                        "upper",
                        {
                            "label": f"{ko} ({rx},{ry})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                            "role": "prop",
                            "passage": "solid" if solid else "passable",
                            "defaultLayer": "upper",
                            "tags": [bundle_id, *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    ups.append(tid)
                krows.append({"tiles": [-1] * w, "upperTiles": ups})

            new_kits.append({
                "id": kit_id,
                "kind": "section",
                "name": ko,
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                    "placementRules": "벽면 위층에 찍는다." if hang_mode else "바닥 위에 키트로 찍는다(맨 윗줄 ★, 아래 막힘).",
                    "tags": [bundle_id, "object-gen-v2", *tags],
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": [theme_ko],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": 0 if hang_mode else h - 1},
                },
            })

        rows_n = math.ceil(count / cols)
        out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
        out_sheet.paste(sheet, (0, 0))
        for tid, (cell_im, *_r) in mine.items():
            px_x, px_y = (tid % cols) * T, (tid // cols) * T
            out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
            out_sheet.paste(cell_im, (px_x, px_y))

        a0 = np.asarray(sheet)
        a1 = np.asarray(out_sheet)[: sheet.height]
        changed = [
            t for t in range(min(count0, (sheet.height // T) * cols))
            if t not in mine and not np.array_equal(
                a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
                a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            )
        ]
        assert not changed, f"{bundle_id}: mutated existing tiles {changed[:5]}"

        while len(ts["passability"]) < count:
            ts["passability"].append(PASS)
        while len(ts["priority"]) < count:
            ts["priority"].append("lower")
        while len(ts["terrain"]) < count:
            ts["terrain"].append(0)
        while len(ts["tileMeta"]) < count:
            ts["tileMeta"].append(None)

        for tid, (_im, p_obj, prio, m_obj) in mine.items():
            ts["passability"][tid] = p_obj
            ts["priority"][tid] = prio
            ts["terrain"][tid] = 0
            ts["tileMeta"][tid] = m_obj

        ts["count"] = count
        new_ids = {k["id"] for k in new_kits}
        ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids] + new_kits

        summary[bundle_id] = {"before": count0, "after": count, "kits_added": len(new_kits)}
        if not dry:
            out_sheet.save(png_path, optimize=True)
            ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            sh_path.write_text(f'{{"count": {count}, "tilesPerRow": {cols}}}\n', encoding="utf-8")

    if not dry:
        OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps({"waiver": WAIVER_BATCH_ID, "bundles": summary}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(("DRY OK:" if dry else "BAKED GENRE BUNDLES OK:"), json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        o, b = check_gate()
        print(f"open={len(o)} blocked={len(b)}")
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
