#!/usr/bin/env python3
"""object-gen-v2 Interior Expansion modern_city append-only 굽기 (기존 칸 < count0 화소 변경 0).

포함 내역 (총 10종):
  A) 창밖 풍경 다양화 5종 (mci-window-rain-night · mci-window-sunset · mci-window-day-park · mci-window-sakura · mci-window-snow-night)
  B) 블라인드 VQA 카탈로그 천장 돌파 5종 (mci-gondola-snacks · mci-gondola-bento · mci-whiskey-bar-counter · mci-jazz-turntable-rack · mci-bedroom-bench)

사용법:
  python3 scripts/content/modern-city-int/bake_ogv2_interior_expansion.py manifest
  python3 scripts/content/modern-city-int/bake_ogv2_interior_expansion.py gate
  python3 scripts/content/modern-city-int/bake_ogv2_interior_expansion.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

EXP_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-interior-expansion"
PIECES_DIR = EXP_DIR / "pieces"
MANIFEST_PATH = EXP_DIR / "waiver-manifest.json"
OWN_PATH = EXP_DIR / "baked.json"
REPORT_PATH = EXP_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
RS_PATH = ROOT / "src" / "assets" / "modernCityRoomSpec.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-int-exp-2026-12-08"
T = 16


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


# (id, kind, gate_kind, w, h, up, ko, desc, tags, use, facing, cat, cat_ko)
NEW_SPECS = [
    # 5 Varied Exterior Window Views (2x2 hang, matching mci-window-city geometry!)
    ("mci-window-rain-night", "hang", "wall_mounted", 2, 0, 0, "비 오는 밤 네온 골목 창",
     "빗줄기가 사선으로 흐르는 유리 너머 젖은 네온 골목과 불 켜진 지붕이 보이는 야경 창.",
     ["창", "창문", "비", "야경", "밤", "네온", "아파트", "카페", "바"], ["light"], None, "window", "창"),
    ("mci-window-sunset", "hang", "wall_mounted", 2, 0, 0, "노을 지는 도시 스카이라인 창",
     "따뜻한 주황·살구빛 황혼 하늘과 실루엣 빌딩에 첫 불빛이 켜지는 저녁 노을 창.",
     ["창", "창문", "노을", "석양", "저녁", "카페", "아파트", "라운지"], ["light"], None, "window", "창"),
    ("mci-window-day-park", "hang", "wall_mounted", 2, 0, 0, "맑은 낮 공원·가로수 거리 창",
     "맑은 푸른 낮 하늘과 햇살 받은 푸른 가로수·공원 풍경이 시원하게 보이는 주간 창.",
     ["창", "창문", "낮", "공원", "가로수", "사무실", "카페", "아파트"], ["light"], None, "window", "창"),
    ("mci-window-sakura", "hang", "wall_mounted", 2, 0, 0, "봄 벚꽃길 파노라마 창",
     "연분홍 벚꽃 가지와 흩날리는 꽃잎 너머 봄 햇살 거리가 보이는 원목 프레임 창.",
     ["창", "창문", "봄", "벚꽃", "낮", "카페", "아파트"], ["light"], None, "window", "창"),
    ("mci-window-snow-night", "hang", "wall_mounted", 2, 0, 0, "눈 내리는 겨울 밤 가로등 창",
     "함박눈이 흩날리는 겨울 밤 눈 덮인 처마와 따뜻한 호박빛 가로등이 비치는 창.",
     ["창", "창문", "눈", "겨울", "밤", "가로등", "아파트", "카페", "바"], ["light"], None, "window", "창"),

    # 5 Catalog-Ceiling Breaker Venue Props
    ("mci-gondola-snacks", "floor", "tall_furniture", 2, 1, 16, "편의점 과자·봉지라면 진열대",
     "빨강·노랑·초록 봉지과자와 컵라면·비스킷 상자가 가격표 띠와 함께 빼곡한 편의점 전용 진열대.",
     ["편의점", "매장", "과자", "라면", "진열대", "곤돌라"], ["search"], None, "store", "편의점·상점"),
    ("mci-gondola-bento", "floor", "tall_furniture", 2, 1, 16, "편의점 삼각김밥·도시락 냉장 오픈쇼케이스",
     "LED 조명이 켜진 오픈형 냉장 선반에 삼각김밥·도시락·샌드위치·샐러드가 진열된 편의점 쇼케이스.",
     ["편의점", "매장", "도시락", "삼각김밥", "냉장", "쇼케이스"], ["search"], "S", "store", "편의점·상점"),
    ("mci-whiskey-bar-counter", "floor", "low_furniture", 3, 1, 16, "재즈·위스키 바 월넛 원목 카운터",
     "짙은 월넛 원목과 황동 풋레일 위 호박빛 위스키 잔·황동 셰이커·얼음통·미니 바램프가 놓인 바 카운터.",
     ["바", "재즈바", "위스키", "칵테일", "카운터", "라운지"], ["counter"], "S", "dining", "바·라운지"),
    ("mci-jazz-turntable-rack", "wall", "tall_furniture", 2, 1, 16, "LP 턴테이블 & 하이파이 스피커 콘솔",
     "미드센추리 원목 장식장 위 LP 턴테이블·빈티지 앰프·북셸프 스피커와 하단 바이닐 레코드 수납장.",
     ["재즈바", "바", "LP", "턴테이블", "스피커", "음악", "라운지"], ["use"], "S", "dining", "바·라운지"),
    ("mci-bedroom-bench", "floor", "low_furniture", 2, 1, 0, "원목 패브릭 침대 발치 벤치",
     "따뜻한 오크 프레임과 퀼팅 쿠션 위에 니트 담요가 단정히 걸쳐진 침실 발치 수납 벤치.",
     ["집", "아파트", "침실", "벤치", "가구"], ["sit"], None, "home", "집·아파트"),
]


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for pid, kind, gk, w, h, up, *_r in NEW_SPECS:
        p = PIECES_DIR / f"{pid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        eh = 32 if kind == "hang" else (h * T + up)
        assert im.size == (w * T, eh), f"{pid}: size {im.size} != {(w * T, eh)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_int_exp/{pid}"))
    return out


def write_manifest_from_pieces() -> None:
    items = [
        {"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl}
        for p, gk, lbl in all_manifest_entries()
    ]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (object-gen-v2 interior expansion, {len(items)} items).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for p, gk, lbl in all_manifest_entries():
        im = Image.open(p).convert("RGBA")
        why = OG.refusal(im, kind=gk, context="bundle")
        if why is None:
            opened.append(lbl)
        else:
            blocked.append((lbl, why))
    return opened, blocked


def bake(dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}
    for k, v in pins.get("cells", {}).items():
        if k.startswith("ogv2ie:"):
            if k in own["cells"] and own["cells"][k] != v:
                raise SystemExit(f"Pin mismatch for {k}: own={own['cells'][k]} vs pins={v}")
            own["cells"][k] = v

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {
        "wall": "북쪽 벽면 앞 첫 바닥 줄",
        "floor": "실내 배치",
        "hang": "북쪽 벽면 윗줄, 두 칸",
        "flat": "바닥에 깔기",
    }

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
            pins["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    for pid, kind, _gk, w, h, up, ko, desc, tags, use, facing, cat, cat_ko in NEW_SPECS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        rows_px = im.height // T
        up_rows = up // T
        top = 0 if kind == "hang" else -up_rows
        cells = []
        krows = []
        for ry in range(rows_px):
            dy = top + ry
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                is_walk = (ry < up_rows) or (kind == "hang")
                solid = not is_walk
                tid = alloc_slot(
                    f"ogv2ie:{pid}:{rx},{ry}",
                    cell,
                    SOLID if solid else PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": "upper",
                        "tags": ["modern-city", "실내", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                cells.append([rx, dy, tid, 3])
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        kid = f"mc-in-ogv2-{pid}"
        new_kits.append({
            "id": kid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": rows_px,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "modern-city-interior",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": ["modern-city", "실내", *tags],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": -top},
            },
        })
        rs["objects"][pid] = {
            "ko": ko,
            "kind": kind,
            "desc": desc,
            "tags": tags,
            "place": PLACE[kind],
            "category": cat,
            "category_ko": cat_ko,
            "cells": cells,
            "w": w,
            "h": h,
            "up": up,
            **({"use": use} if use else {}),
            **({"facing": facing} if facing else {}),
        }

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))
        assert np.array_equal(np.asarray(out_sheet.crop((px_x, px_y, px_x + T, px_y + T))), np.asarray(cell_im)), tid

    # Verify ZERO mutation on pre-existing tiles < count0!
    a0 = np.asarray(sheet)
    a1 = np.asarray(out_sheet)[: sheet.height]
    changed = [
        t for t in range(min(count0, (sheet.height // T) * cols))
        if t not in mine and not np.array_equal(
            a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
        )
    ]
    assert not changed, f"Existing tiles mutated: {changed[:10]}"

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
    new_kit_ids = {k["id"] for k in new_kits}
    ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in new_kit_ids] + new_kits

    report = {
        "gate": {
            "bundle_open": len(opened),
            "owner_waiver": {
                "batch": WAIVER_BATCH_ID,
                "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
                "count": len(opened),
            },
        },
        "tiles_before": count0,
        "tiles_after": count,
        "tiles_added_or_updated": len(mine),
        "sheet_size": list(out_sheet.size),
        "new_items": len(NEW_SPECS),
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    RS_PATH.write_text(json.dumps(rs, ensure_ascii=True, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest_from_pieces()
    elif cmd == "gate":
        o, b = check_gate()
        print(f"open={len(o)} blocked={len(b)}")
        for lbl, why in b:
            print("  BLOCKED:", lbl, "->", why)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
