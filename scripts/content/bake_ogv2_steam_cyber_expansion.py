#!/usr/bin/env python3
"""object-gen-v2 Steampunk & Cyberpunk Indoor Expansion strict append-only 굽기 (기존 칸 < count0 화소 변경 0).

포함 내역 (총 10종):
  - cyberpunk_city 6종:
      cp-ogv2-in-neon-rain-window (32x32 hang)
      cp-ogv2-in-synth-vending-mini (32x48 wall)
      cp-ogv2-in-holo-city-table (48x32 floor)
      cp-ogv2-in-drone-repair-bench (48x32 floor)
      cp-ogv2-in-cyber-koi-tank (48x48 wall)
      cp-ogv2-in-ramen-noren-shelf (32x32 hang)
  - steampunk_city 4종:
      sp-ogv2-in-brass-arch-window (32x32 hang)
      sp-ogv2-in-porthole-sky-window (32x32 hang)
      sp-ogv2-in-steam-tea-samovar (32x32 floor)
      sp-ogv2-in-gear-blueprint-board (48x32 hang)

사용법:
  python3 scripts/content/bake_ogv2_steam_cyber_expansion.py manifest
  python3 scripts/content/bake_ogv2_steam_cyber_expansion.py gate
  python3 scripts/content/bake_ogv2_steam_cyber_expansion.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

WAIVER_BATCH_ID = "owner-ogv2-steam-cyber-exp-2026-12-08"
MANIFEST_PATH = ROOT / "tiledata" / "cyberpunk-city" / "ogv2-indoor-expansion" / "waiver-manifest.json"
T = 16

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}
PLACE = {
    "wall": "북쪽 벽면 앞 첫 바닥 줄",
    "floor": "실내 배치",
    "hang": "북쪽 벽면 윗줄",
    "flat": "바닥에 깔기",
}

# (world, id, kind, gate_kind, w, h, up, ko, desc, tags, use, facing, cat, cat_ko)
SPECS = [
    # ── Cyberpunk 6종 ──
    ("cyberpunk_city", "cp-ogv2-in-neon-rain-window", "hang", "wall_mounted", 2, 0, 0,
     "네온 빗속 스카이라인 창",
     "빗줄기 너머 사이안·마젠타 네온 마천루가 비치는 사이버펑크 실내 벽면 창.",
     ["창", "창문", "네온", "비", "야경", "캡슐", "구룡", "라운지", "중역", "메가코프", "라멘", "클럽", "실내"],
     ["light"], None, "cp-window", "사이버펑크 창"),
    ("cyberpunk_city", "cp-ogv2-in-synth-vending-mini", "wall", "tall_furniture", 2, 1, 32,
     "신스 음료·라멘 식권 미니 자판기",
     "네온 음료 캔과 식권 키오스크가 한 몸에 들어간 실내 소형 사이버 자판기.",
     ["자판기", "음료", "라멘", "캡슐", "구룡", "라운지", "클럽", "식당", "실내"],
     ["search"], "S", "cp-vending", "사이버펑크 실내 기물"),
    ("cyberpunk_city", "cp-ogv2-in-holo-city-table", "floor", "low_furniture", 3, 1, 16,
     "홀로그램 3D 도시 브리핑 테이블",
     "건메탈 테이블 위 사이안 빛으로 3D 메가코프 마천루 모형이 떠오른 홀로그램 브리핑 탁자.",
     ["홀로그램", "메가코프", "중역", "아트리움", "로비", "오피스", "넷러너", "서버", "테이블", "실내"],
     ["use"], None, "cp-corp", "사이버펑크 실내 기물"),
    ("cyberpunk_city", "cp-ogv2-in-drone-repair-bench", "floor", "low_furniture", 3, 1, 16,
     "호버 드론 정비·진단 작업대",
     "정전기 방지 매트 위 호버 드론 본체와 진단 모니터·로봇 납땜 팔이 놓인 사이버 정비 작업대.",
     ["드론", "정비", "작업대", "넷러너", "해커", "리퍼닥", "클리닉", "서버", "실내"],
     ["use"], "S", "cp-tech", "사이버펑크 실내 기물"),
    ("cyberpunk_city", "cp-ogv2-in-cyber-koi-tank", "wall", "tall_furniture", 3, 1, 32,
     "네온 신스 잉어 바이오 수조",
     "청록빛 수조 안에서 주황·분홍 홀로그램 잉어가 유영하는 고급 사이버펑크 벽면 수조.",
     ["수조", "홀로그램", "잉어", "메가코프", "중역", "아트리움", "클럽", "라운지", "회복", "클리닉", "실내"],
     ["light"], "S", "cp-decor", "사이버펑크 실내 기물"),
    ("cyberpunk_city", "cp-ogv2-in-ramen-noren-shelf", "hang", "wall_mounted", 2, 0, 0,
     "심야 라멘바 네온 노렌·식기 선반",
     "보라·주황 네온 메뉴판 아래 육수 주전자와 사케 병·라멘 그릇이 가지런한 벽면 선반.",
     ["라멘", "국수", "식당", "주방", "육수", "노렌", "선반", "네온", "실내"],
     ["search"], None, "cp-ramen", "사이버펑크 실내 기물"),

    # ── Steampunk 4종 ──
    ("steampunk_city", "sp-ogv2-in-brass-arch-window", "hang", "wall_mounted", 2, 0, 0,
     "빅토리아 황동 아치 안개 창",
     "황동 창살과 석조 아치 너머 호박빛 안개 속 시계탑 스카이라인이 비치는 빅토리아 창.",
     ["창", "창문", "황동", "공방", "제도", "여관", "객실", "주점", "응접실", "연구", "실내"],
     ["light"], None, "sp-window", "스팀펑크 창"),
    ("steampunk_city", "sp-ogv2-in-porthole-sky-window", "hang", "wall_mounted", 2, 0, 0,
     "리벳 황동 비행정 원형 현창",
     "두꺼운 리벳 황동 테두리 너머 황혼 구름과 증기 기둥이 보이는 비행정·기관실 원형 현창.",
     ["창", "창문", "현창", "함교", "해도", "비행정", "보일러", "터빈", "제어", "실내"],
     ["light"], None, "sp-window", "스팀펑크 창"),
    ("steampunk_city", "sp-ogv2-in-steam-tea-samovar", "floor", "low_furniture", 2, 1, 16,
     "황동 증기 사모바르 티 트롤리",
     "하얀 증기가 피어오르는 빅토리아 황동 사모바르와 도자기 찻잔이 놓인 마호가니 티 트롤리.",
     ["사모바르", "차", "응접실", "여관", "객실", "주점", "라운지", "해도", "실내"],
     ["use"], "S", "sp-lounge", "스팀펑크 실내 기물"),
    ("steampunk_city", "sp-ogv2-in-gear-blueprint-board", "hang", "wall_mounted", 3, 0, 0,
     "태엽 설계도·압력계 벽면 칠판",
     "마호가니·황동 액자 위 청사진 태엽 도면과 압력 다이얼·황동 캘리퍼스가 핀으로 꽂힌 벽면 보드.",
     ["설계도", "청사진", "태엽", "공방", "제도", "서재", "제어", "연구", "실내"],
     ["read"], None, "sp-workshop", "스팀펑크 실내 기물"),
]

WORLD_PATHS = {
    "cyberpunk_city": {
        "pieces": ROOT / "tiledata" / "cyberpunk-city" / "ogv2-indoor-expansion" / "pieces",
        "own": ROOT / "tiledata" / "cyberpunk-city" / "ogv2-indoor-expansion" / "baked.json",
        "png": ROOT / "public" / "assets" / "cyberpunk-city" / "cyberpunk-city-chipset.png",
        "ts": ROOT / "src" / "assets" / "cyberpunkCityTileset.json",
        "rs": ROOT / "src" / "assets" / "cyberpunkRoomSpec.json",
        "sh": ROOT / "src" / "assets" / "cyberpunkCitySheet.json",
        "theme": "사이버펑크 도시",
    },
    "steampunk_city": {
        "pieces": ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-expansion" / "pieces",
        "own": ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-expansion" / "baked.json",
        "png": ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png",
        "ts": ROOT / "src" / "assets" / "steampunkCityTileset.json",
        "rs": ROOT / "src" / "assets" / "steampunkRoomSpec.json",
        "sh": ROOT / "src" / "assets" / "steampunkCitySheet.json",
        "theme": "스팀펑크 도시",
    },
}


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for world, pid, kind, gk, w, h, up, *_r in SPECS:
        p = WORLD_PATHS[world]["pieces"] / f"{pid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        eh = 32 if kind == "hang" else (h * T + up)
        assert im.size == (w * T, eh), f"{pid}: size {im.size} != {(w * T, eh)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"{world}/ogv2_in_exp/{pid}"))
    return out


def write_manifest() -> None:
    items = [
        {"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl}
        for p, gk, lbl in all_manifest_entries()
    ]
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (steampunk + cyberpunk indoor expansion, {len(items)} items).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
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


def bake_world(world: str, dry: bool) -> None:
    cfg = WORLD_PATHS[world]
    world_specs = [s for s in SPECS if s[0] == world]
    sheet = Image.open(cfg["png"]).convert("RGBA")
    ts = json.loads(cfg["ts"].read_text(encoding="utf-8"))
    rs = json.loads(cfg["rs"].read_text(encoding="utf-8"))
    own = json.loads(cfg["own"].read_text(encoding="utf-8")) if cfg["own"].exists() else {"version": 1, "cells": {}}

    cols = int(ts["tilesPerRow"])
    assert cols == 48, f"{world}: tilesPerRow={cols}"
    count0 = int(ts["count"])
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = int(own["cells"][pin_key])
            if tid < count0:
                tx, ty = (tid % cols) * T, (tid // cols) * T
                existing_im = sheet.crop((tx, ty, tx + T, ty + T))
                if not np.array_equal(np.asarray(existing_im), np.asarray(cell_im)):
                    tid = count
                    count += 1
                    own["cells"][pin_key] = tid
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    for _w, pid, kind, _gk, w, h, up, ko, desc, tags, use, facing, cat, cat_ko in world_specs:
        im = Image.open(cfg["pieces"] / f"{pid}.png").convert("RGBA")
        rows_n = 2 if kind == "hang" else (h + up // T)
        up_rows = 0 if kind == "hang" else (up // T)

        cells: list[list[int]] = []
        kit_rows: list[dict] = []
        for ry in range(rows_n):
            dy = ry if kind == "hang" else (ry - up_rows)
            row_upper: list[int] = []
            for rx in range(w):
                tile_im = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                alpha = np.asarray(tile_im)[:, :, 3]
                if int(alpha.max()) == 0:
                    row_upper.append(-1)
                    continue
                if kind == "hang":
                    is_solid = False
                    prio = "upper"
                    layer = 3
                elif dy < 0:
                    is_solid = False
                    prio = "star"
                    layer = 3
                else:
                    is_solid = True
                    prio = "upper"
                    layer = 2
                pin_key = f"ogv2sc:{pid}:{rx},{ry}"
                tid = alloc_slot(
                    pin_key,
                    tile_im,
                    SOLID if is_solid else PASS,
                    prio,
                    {"label": f"{ko} ({rx},{ry})", "tags": tags, "category": cat_ko},
                )
                cells.append([rx, dy, tid, layer])
                row_upper.append(tid)
            kit_rows.append({"tiles": [-1] * w, "upperTiles": row_upper})

        obj_entry: dict = {
            "ko": ko,
            "w": w,
            "h": h,
            "up": up,
            "kind": kind,
            "surface": False,
            "use": use,
            "desc": f"{desc} — Carbon Medium(object-gen-v2) 실내 확장. 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
            "tags": tags,
            "place": PLACE[kind],
            "category": cat,
            "category_ko": cat_ko,
            "cells": cells,
        }
        if facing:
            obj_entry["facing"] = facing
        rs["objects"][pid] = obj_entry

        new_kits.append({
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": rows_n,
            "tileSize": T,
            "rows": kit_rows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} — {desc} Carbon Medium(object-gen-v2) 실내 확장. 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": ["Carbon 그림", "object-gen-v2", world, *tags],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [cfg["theme"]],
                "origin": "ai",
                "confidence": "high",
                "snap": "wall" if kind in ("hang", "wall") else "floor",
                "anchor": {"dx": 0, "dy": max(0, rows_n - 1)},
            },
        })

    new_rows = math.ceil(count / cols)
    new_h = max(sheet.height, new_rows * T)
    out_sheet = Image.new("RGBA", (cols * T, new_h), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))

    # Strict append-only invariant: verify zero mutations to tiles < count0
    for tid in mine:
        assert tid >= count0 or tid in own["cells"].values(), f"{world}: attempted overwrite of existing tile {tid} < {count0}"

    while len(ts["passability"]) < count:
        ts["passability"].append(dict(PASS))
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    if "terrain" in ts:
        while len(ts["terrain"]) < count:
            ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append({})

    for tid, (cell_im, pass_obj, prio, meta_obj) in sorted(mine.items()):
        tx, ty = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(cell_im, (tx, ty))
        ts["passability"][tid] = pass_obj
        ts["priority"][tid] = prio
        ts["tileMeta"][tid] = meta_obj

    ts["count"] = count
    existing_kits = [k for k in ts.get("structureKits", []) if k["id"] not in {nk["id"] for nk in new_kits}]
    ts["structureKits"] = existing_kits + new_kits

    # Verify zero pixel diff on original region < count0
    old_arr = np.asarray(sheet)
    new_arr = np.asarray(out_sheet)[: sheet.height, : sheet.width]
    if count0 > 0:
        full_rows = count0 // cols
        if full_rows > 0:
            diff_full = int(np.any(old_arr[: full_rows * T] != new_arr[: full_rows * T], axis=2).sum())
            assert diff_full == 0, f"{world}: mutated {diff_full} px in existing rows!"
        rem = count0 % cols
        if rem > 0:
            diff_rem = int(np.any(old_arr[full_rows * T : (full_rows + 1) * T, : rem * T] != new_arr[full_rows * T : (full_rows + 1) * T, : rem * T], axis=2).sum())
            assert diff_rem == 0, f"{world}: mutated {diff_rem} px in partial row!"

    print(f"[{world}] count {count0} -> {count} (+{count - count0} tiles), kits +{len(new_kits)}, existing_mutations=0, dry={dry}")
    if not dry:
        out_sheet.save(cfg["png"], format="PNG", optimize=True)
        cfg["ts"].write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        cfg["rs"].write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        cfg["sh"].write_text(json.dumps({"tilesPerRow": cols, "count": count}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        cfg["own"].write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "gate"
    if cmd == "manifest":
        write_manifest()
        return
    if cmd == "gate":
        opened, blocked = check_gate()
        print(f"object-gate(bundle): opened={len(opened)} blocked={len(blocked)}")
        for lbl, why in blocked:
            print(f"  BLOCKED {lbl}: {why}")
        if blocked:
            raise SystemExit(1)
        return
    if cmd == "bake":
        dry = "--dry" in sys.argv[2:]
        opened, blocked = check_gate()
        if blocked:
            raise SystemExit("3/4 관문 출구에서 막힘:\n" + "\n".join(f"  {a}: {b}" for a, b in blocked))
        bake_world("cyberpunk_city", dry=dry)
        bake_world("steampunk_city", dry=dry)
        return
    raise SystemExit(f"Unknown cmd: {cmd}")


if __name__ == "__main__":
    main()
