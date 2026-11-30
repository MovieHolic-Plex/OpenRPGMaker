#!/usr/bin/env python3
"""modern_city 한국 다차선 차도 키트 4종(`mc-prop-kr-road-6lane`·`4lane`·`2lane-ew`·`2lane-ns`) 공용 참고문서 생성기.

계약 `tiledata/AI-REFERENCE-CONTRACT.md` 8항목 준수:
  1. 정확한 사전: tilesetId, 시트/SHA256, 0기준 원본 열·행 및 픽셀 좌표, 16px, 폭·높이, 하위/상위 전체 배열, 홈·통행·우선순위
  2. 실행 순서: 키트별 원점·반복식(x+=2 / y+=2), 연석·횡단보도·교차로 끝 마감, 최소 크기와 금지 조건
  3. 완전한 조립 예제(12×12 왕복 4차선 가로 간선도로 × 왕복 2차선 세로 이면도로 사거리)
  4. 입력 → 전체 lowerTiles/upperTiles 정답 배열 → 원본 해상도 nearest-neighbor 완성 그림(`kr-road-example.png`)
  5. 반복 가능한 차도 단면 키트와 고정 조각(교차로 중심·횡단보도·연석 모서리) 분리
  6. 정상/오류 나란한 그림(`kr-road-errors.png`) — 실제 변조(`E_LANE_ROW_TRUNCATED`·`E_ROAD_IN_UPPER_LAYER`·`E_CROSSWALK_OVERWRITTEN`) 및 좌표·화소 검출 기록
  7. 자동 검사 범위(구조·층·통행 확인 범위 명시)
  8. 엔진 판정(`passabilityOf`·`tileLayerPolicy`·`mapUpperTileDepth`) 전/후 대조

실행:
  python3 scripts/content/ogv2-kr-regional-w1/refs_kr_roads.py
(`src/harnesses/modern-chipset/bake_refs.py` 와 `bake_kr_regional_w1.py bake` 에서도 함께 호출되어 재생성 시 손실되지 않는다.)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
T = 16

KR_ROAD_KITS = [
    "mc-prop-kr-road-6lane",
    "mc-prop-kr-road-4lane",
    "mc-prop-kr-road-2lane-ew",
    "mc-prop-kr-road-2lane-ns",
]

START_MARK = "<!-- kr-road-kits:start -->"
END_MARK = "<!-- kr-road-kits:end -->"
LEGACY_LIMIT_LINE = "- 도로 폭은 6칸 고정, 2차선(차선 하나 = 칸 2개 + 중앙선 2칸). 4차선·1차선·T자·곡선·로터리 키트는 없다. 필요하면 그림부터 새로 굽는다."
UPDATED_LIMIT_LINE = "- 도쿄 기본 거리 단면 키트는 도로 폭 6칸 고정(2차선)이다. 한국형 왕복 6차선·4차선·2차선 도색 차도 단면은 아래 「한국 다차선 도색 차도 키트 4종」의 `mc-prop-kr-road-6lane`·`mc-prop-kr-road-4lane`·`mc-prop-kr-road-2lane-ew`·`mc-prop-kr-road-2lane-ns` 를 쓴다(1차선·곡선·로터리 키트는 없다)."

IMG_REL_DIR = "public/assets/modern-city-kr-road-references"
IMG_URL_PREFIX = "/assets/modern-city-kr-road-references"
STORE_REL_DIR = "tiledata/modern-city/ogv2-kr-regional-w1/refs"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _cell(sheet: Image.Image, tid: int, tpr: int) -> Image.Image:
    cx, cy = (tid % tpr) * T, (tid // tpr) * T
    return sheet.crop((cx, cy, cx + T, cy + T))


def _render_map(sheet: Image.Image, tpr: int, lower: list[int], upper: list[int], w: int, h: int) -> Image.Image:
    im = Image.new("RGBA", (w * T, h * T), (18, 20, 28, 255))
    draw = ImageDraw.Draw(im)
    for i, tid in enumerate(lower):
        px, py = (i % w) * T, (i // w) * T
        if tid >= 0:
            im.alpha_composite(_cell(sheet, tid, tpr), (px, py))
        else:
            # Visualize missing lowerTiles (-1) void clearly underneath upperTiles
            draw.rectangle([px, py, px + T - 1, py + T - 1], fill=(92, 22, 54, 255))
    for i, tid in enumerate(upper):
        if tid >= 0:
            px, py = (i % w) * T, (i // w) * T
            if lower[i] < 0:
                # Half-crop upper tile when base is missing so E_ROAD_IN_UPPER_LAYER defect is unmistakable
                half = _cell(sheet, tid, tpr).crop((0, 0, T, T // 2))
                im.alpha_composite(half, (px, py))
            else:
                im.alpha_composite(_cell(sheet, tid, tpr), (px, py))
    return im


def _quant(im: Image.Image) -> Image.Image:
    return im.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def _find_label(ts: dict, label: str) -> int:
    for idx, meta in enumerate(ts["tileMeta"]):
        if meta.get("label") == label:
            return idx
    raise KeyError(label)


def build_section(root: Path = ROOT) -> tuple[str, list[dict], dict]:
    ts_path = root / "src/assets/modernCityTileset.json"
    sheet_path = root / "public/assets/modern-city/modern-city-chipset.png"
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    sheet = Image.open(sheet_path).convert("RGBA")
    tpr = int(ts["tilesPerRow"])
    count = int(ts["count"])
    kits = {k["id"]: k for k in ts["structureKits"]}

    for kid in KR_ROAD_KITS:
        if kid not in kits:
            raise SystemExit(f"Missing Korean road kit in modernCityTileset.json: {kid}")

    # 1. Exact tile dictionary + kit arrays directly from modernCityTileset.json
    dict_rows = []
    kit_records = []
    seen_tids: list[int] = []
    for kid in KR_ROAD_KITS:
        k = kits[kid]
        lower_mat = [[int(t) for t in r["tiles"]] for r in k["rows"]]
        upper_mat = [[int(t) for t in r["upperTiles"]] for r in k["rows"]]
        kit_records.append({
            "kit": kid,
            "name": k["name"],
            "width": int(k["width"]),
            "height": int(k["height"]),
            "growthAxis": (k.get("ai") or {}).get("growthAxis", "horizontal"),
            "tiles": lower_mat,
            "upperTiles": upper_mat,
        })
        for row in lower_mat:
            for tid in row:
                if tid >= 0 and tid not in seen_tids:
                    seen_tids.append(tid)

    layer_mismatches = 0
    for tid in seen_tids:
        assert 0 <= tid < count, tid
        meta = ts["tileMeta"][tid]
        pas = ts["passability"][tid]
        prio = ts["priority"][tid]
        walk_all = bool(pas["up"] and pas["down"] and pas["left"] and pas["right"])
        if meta.get("defaultLayer") != "lower" or prio != "lower" or not walk_all:
            layer_mismatches += 1
        col, row = tid % tpr, tid // tpr
        dict_rows.append({
            "id": tid,
            "label": meta["label"],
            "sourceTile": [col, row],
            "sourcePixel": [col * T, row * T],
            "home": meta.get("defaultLayer"),
            "priority": prio,
            "passability": pas,
        })
    assert layer_mismatches == 0, f"Engine layer/passability mismatch on road tiles: {layer_mismatches}"

    # 2. Complete 12x12 placement example: 4-lane EW road (y=4..7) crossing 2-lane NS road (x=5..6)
    W, H = 12, 12
    t_side = _find_label(ts, "보도 포석")
    t_asph = _find_label(ts, "아스팔트")
    t_cx_h = _find_label(ts, "횡단보도(가로 도로 위, 줄 가로)")
    t_cx_v = _find_label(ts, "횡단보도(세로 도로 위, 줄 세로)")
    t_curb_n = _find_label(ts, "연석(남쪽이 도로)")
    t_curb_s = _find_label(ts, "연석(북쪽이 도로)")
    t_curb_w = _find_label(ts, "연석(동쪽이 도로)")
    t_curb_e = _find_label(ts, "연석(서쪽이 도로)")
    t_cor_nw = _find_label(ts, "연석 모서리(남동쪽이 도로)")
    t_cor_ne = _find_label(ts, "연석 모서리(남서쪽이 도로)")
    t_cor_sw = _find_label(ts, "연석 모서리(북동쪽이 도로)")
    t_cor_se = _find_label(ts, "연석 모서리(북서쪽이 도로)")

    lower = [t_side] * (W * H)
    upper = [-1] * (W * H)

    def stamp_lower_kit(kid: str, ox: int, oy: int) -> None:
        k = kits[kid]
        for dy, r in enumerate(k["rows"]):
            for dx, tid in enumerate(r["tiles"]):
                if tid >= 0 and 0 <= ox + dx < W and 0 <= oy + dy < H:
                    lower[(oy + dy) * W + (ox + dx)] = int(tid)

    # Repeat 4-lane EW segments outside junction & crosswalks: x = 0..1, 2..3 (west) and x = 8..9, 10..11 (east)
    # Stop before crosswalk x=4 and x=7! So stamp x=0, 2 and x=8, 10:
    for ox in (0, 2, 8, 10):
        stamp_lower_kit("mc-prop-kr-road-4lane", ox, 4)
    # Repeat 2-lane NS segments outside junction & crosswalks: y=0 and y=10 (with crosswalk at y=3 and y=8, asphalt at y=2,9):
    for oy in (0, 10):
        stamp_lower_kit("mc-prop-kr-road-2lane-ns", 5, oy)
    for x in (5, 6):
        for y in (2, 9):
            lower[y * W + x] = t_asph
    # Fixed junction box (x=5..6, y=4..7) = plain asphalt (no lane markings inside junction center)
    for y in range(4, 8):
        for x in (5, 6):
            lower[y * W + x] = t_asph
    # Fixed crosswalks around junction
    for y in range(4, 8):
        lower[y * W + 4] = t_cx_h
        lower[y * W + 7] = t_cx_h
    for x in (5, 6):
        lower[3 * W + x] = t_cx_v
        lower[8 * W + x] = t_cx_v
    # Curbs & 4 corner pieces
    for x in range(W):
        if x not in (4, 5, 6, 7):
            lower[3 * W + x] = t_curb_n
            lower[8 * W + x] = t_curb_s
    for y in range(H):
        if y not in (3, 4, 5, 6, 7, 8):
            lower[y * W + 4] = t_curb_w
            lower[y * W + 7] = t_curb_e
    lower[3 * W + 4] = t_cor_nw
    lower[3 * W + 7] = t_cor_ne
    lower[8 * W + 4] = t_cor_sw
    lower[8 * W + 7] = t_cor_se

    # 3. Validate normal assembly vs tampered assembly
    def check_road_scene(lo: list[int], up: list[int]) -> list[dict]:
        errs: list[dict] = []
        k4 = kits["mc-prop-kr-road-4lane"]
        k4_rows = [[int(t) for t in r["tiles"]] for r in k4["rows"]]
        road_tids = set(seen_tids)
        # Check E_ROAD_IN_UPPER_LAYER / base void
        for idx, (lt, ut) in enumerate(zip(lo, up)):
            x, y = idx % W, idx // W
            if ut in road_tids or lt < 0:
                errs.append({"code": "E_ROAD_IN_UPPER_LAYER", "x": x, "y": y, "lower": lt, "upper": ut})
        # Check E_LANE_ROW_TRUNCATED on 4-lane EW spans (x=0,2,8,10 at y=4..7)
        for ox in (0, 2, 8, 10):
            for dy in range(4):
                for dx in range(2):
                    got = lo[(4 + dy) * W + (ox + dx)]
                    exp = k4_rows[dy][dx]
                    if got != exp:
                        errs.append({"code": "E_LANE_ROW_TRUNCATED", "x": ox + dx, "y": 4 + dy, "got": got, "expected": exp})
        # Check E_CROSSWALK_OVERWRITTEN on crosswalk cells
        for y in range(4, 8):
            for cx in (4, 7):
                if lo[y * W + cx] != t_cx_h:
                    errs.append({"code": "E_CROSSWALK_OVERWRITTEN", "x": cx, "y": y, "got": lo[y * W + cx], "expected": t_cx_h})
        return errs

    normal_errs = check_road_scene(lower, upper)
    assert normal_errs == [], normal_errs

    bad_lo = list(lower)
    bad_up = list(upper)
    # Tamper 1: E_LANE_ROW_TRUNCATED — overwrite yellow center-line rows y=5..6 at x=0..1 with sidewalk
    for dy in (1, 2):
        for dx in (0, 1):
            bad_lo[(4 + dy) * W + dx] = t_side
    # Tamper 2: E_ROAD_IN_UPPER_LAYER — move NS 2-lane road at x=5..6, y=0..1 into upperTiles with lowerTiles = -1
    for dy in (0, 1):
        for dx in (0, 1):
            idx = dy * W + (5 + dx)
            bad_up[idx] = bad_lo[idx]
            bad_lo[idx] = -1
    # Tamper 3: E_CROSSWALK_OVERWRITTEN — overwrite west crosswalk x=4, y=4..7 with 4-lane road column
    for dy in range(4):
        bad_lo[(4 + dy) * W + 4] = kits["mc-prop-kr-road-4lane"]["rows"][dy]["tiles"][0]

    tamper_errs = check_road_scene(bad_lo, bad_up)
    detected_codes = sorted({e["code"] for e in tamper_errs})
    assert detected_codes == ["E_CROSSWALK_OVERWRITTEN", "E_LANE_ROW_TRUNCATED", "E_ROAD_IN_UPPER_LAYER"], detected_codes

    im_ok = _render_map(sheet, tpr, lower, upper, W, H)
    im_bad = _render_map(sheet, tpr, bad_lo, bad_up, W, H)
    diff_px = int((np.asarray(im_ok) != np.asarray(im_bad)).any(axis=2).sum())
    assert diff_px > 0

    img_dir = root / IMG_REL_DIR
    img_dir.mkdir(parents=True, exist_ok=True)

    # Save 1x native + 2x nearest-neighbor example image (<= 820px, <= 128 colors)
    ex_zoom = im_ok.resize((im_ok.width * 2, im_ok.height * 2), Image.NEAREST)
    _quant(ex_zoom).save(img_dir / "kr-road-example.png", optimize=True)

    # Save side-by-side Normal vs Error image (2x nearest-neighbor each: 384x384 * 2 + gap <= 800px)
    font = ImageFont.load_default(size=10)
    bad_zoom = im_bad.resize((im_bad.width * 2, im_bad.height * 2), Image.NEAREST)
    bz_draw = ImageDraw.Draw(bad_zoom)
    for (x0, y0, x1, y1, tag) in (
        (0, 5, 2, 7, "E_LANE_ROW_TRUNCATED"),
        (5, 0, 7, 2, "E_ROAD_IN_UPPER"),
        (4, 4, 5, 8, "E_XWALK"),
    ):
        bz_draw.rectangle([x0 * 32, y0 * 32, x1 * 32 - 1, y1 * 32 - 1], outline=(255, 70, 70, 255), width=2)
        bz_draw.text((x0 * 32 + 2, max(0, y0 * 32 - 11)), tag, fill=(255, 190, 190, 255), font=font)
    comp = Image.new("RGBA", (ex_zoom.width * 2 + 16, ex_zoom.height + 24), (34, 36, 44, 255))
    draw = ImageDraw.Draw(comp)
    draw.text((4, 4), "OK: 4-lane EW + 2-lane NS (0 errors)", fill=(140, 245, 170, 255), font=font)
    draw.text((ex_zoom.width + 20, 4), "ERR: TRUNCATED + UPPER + XWALK", fill=(255, 130, 130, 255), font=font)
    comp.alpha_composite(ex_zoom, (0, 20))
    comp.alpha_composite(bad_zoom, (ex_zoom.width + 16, 20))
    assert max(comp.size) <= 820, comp.size
    _quant(comp).save(img_dir / "kr-road-errors.png", optimize=True)

    images = [
        {
            "id": "mc-img-kr-road-example",
            "name": "kr-road-example.png",
            "caption": "한국 왕복 4차선 가로 간선(`mc-prop-kr-road-4lane`) × 왕복 2차선 세로 이면도로(`mc-prop-kr-road-2lane-ns`) 12×12 사거리 정답 그림(16px 원본을 2배 nearest 확대).",
            "dataUrl": f"{IMG_URL_PREFIX}/kr-road-example.png",
        },
        {
            "id": "mc-img-kr-road-errors",
            "name": "kr-road-errors.png",
            "caption": f"좌: 정상 12×12 사거리(오류 0건). 우: 중앙선 행 절단(`E_LANE_ROW_TRUNCATED`)·상위층 오배치(`E_ROAD_IN_UPPER_LAYER`)·횡단보도 덮어쓰기(`E_CROSSWALK_OVERWRITTEN`) 변조 검출({len(tamper_errs)}칸, {diff_px}px 불일치).",
            "dataUrl": f"{IMG_URL_PREFIX}/kr-road-errors.png",
        },
    ]

    lower_rows_2d = [lower[y * W : (y + 1) * W] for y in range(H)]
    upper_rows_2d = [upper[y * W : (y + 1) * W] for y in range(H)]
    sheet_sha = _sha256(sheet_path)

    kit_summary_table = "\n".join([
        "| 키트 ID | 이름 | 크기(칸) | 층·통행 | 반복 방향·보폭 | 최소 크기 |",
        "|---|---|---|---|---|---|",
        "| `mc-prop-kr-road-6lane` | 한국 왕복 6차선 아스팔트 대로 차도 단면 | 2×6 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 6칸 고정, 가로 ≥2칸 |",
        "| `mc-prop-kr-road-4lane` | 한국 왕복 4차선 아스팔트 차도 단면 | 2×4 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 4칸 고정, 가로 ≥2칸 |",
        "| `mc-prop-kr-road-2lane-ew` | 한국 동서향 2차선 아스팔트 차도 단면 | 2×2 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 2칸 고정, 가로 ≥2칸 |",
        "| `mc-prop-kr-road-2lane-ns` | 한국 남북향 2차선 아스팔트 차도 단면 | 2×2 | 1층(`lowerTiles`)·네 방향 걸음 | 세로 `y += 2` (원점 `(roadLeft, y)`) | 가로 2칸 고정, 세로 ≥2칸 |",
    ])

    kit_fences = "\n\n".join(
        f"**`{rec['kit']}`** ({rec['width']}×{rec['height']}칸, `{rec['name']}`)\n```json\n"
        + json.dumps({"kit": rec["kit"], "tiles": rec["tiles"], "upperTiles": rec["upperTiles"]}, ensure_ascii=False, separators=(",", ":"))
        + "\n```"
        for rec in kit_records
    )

    section_md = f"""{START_MARK}
## 한국 다차선 도색 차도 키트 4종 (`mc-prop-kr-road-6lane` · `4lane` · `2lane-ew` · `2lane-ns`)

tilesetId `modern_city` · 이미지 `public/assets/modern-city/modern-city-chipset.png`(판본 SHA256 `{sheet_sha[:16]}…`, 16px 칸, 한 줄 `{tpr}`칸, 0기준). 한국 도시 거리 구성기(`compose_modern_city_street` / `modernCityKoreanGround.ts`)와 수동 배치가 공용으로 쓰는 **1층(`lowerTiles`) 전용 도색 차도 단면 키트**다. 백색 점선 차선 분리선과 황색 복선 중앙선이 아스팔트에 직접 구워져 있다.

{kit_summary_table}

### 1. 반복 원점·실행 순서·고정/반복 분리 (`AI-REFERENCE-CONTRACT` 2·5항)
1. **반복 조각(직선 차도 단면)**:
   - 왕복 6차선 가로 대로: `mc-prop-kr-road-6lane`(2×6)을 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다(행 0~2 상행 3차로·백색 점선, 행 2·3 경계 황색 복선 중앙선, 행 3~5 하행 3차로). 홀수 잔여 1칸만 남았을 때는 열 0(`dx=0`) 한 줄만 마감한다.
   - 왕복 4차선 가로 간선: `mc-prop-kr-road-4lane`(2×4)을 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다(행 0·1 상행 2차로, 가운데 황색 복선 중앙선, 행 2·3 하행 2차로).
   - 동서향 2차선 이면도로: `mc-prop-kr-road-2lane-ew`(2×2)를 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다.
   - 남북향 2차선 이면도로: `mc-prop-kr-road-2lane-ns`(2×2)를 원점 `(roadLeft, y)`에 두고 `y`를 **2씩** 올리며 찍는다.
2. **고정 조각(연석·횡단보도·교차로 중심 — 반복 금지)**:
   - 차도 단면 반복은 **횡단보도 바깥 칸에서 멈춘다**. 교차로 중심 직사각형(`roadLeft..roadRight × roadTop..roadBottom`)은 차선 도색이 겹치지 않도록 무지 아스팔트(`{t_asph}`)로 채우고, 네 변 바깥 한 줄에 고정 횡단보도(`{t_cx_h}` 세로줄 / `{t_cx_v}` 가로줄)를 둔다.
   - 차도 바깥 경계 1줄은 연석(북 `{t_curb_n}`·남 `{t_curb_s}`·서 `{t_curb_w}`·동 `{t_curb_e}`)과 네 모서리(`{t_cor_nw}`·`{t_cor_ne}`·`{t_cor_sw}`·`{t_cor_se}`)로 마감한다. 차도 키트에는 건물 문·문 앞 접근칸·전이 이벤트가 없으며, 건물 문 앞 접근칸은 반드시 연석 바깥 보도(`{t_side}`) 위에 있어야 한다.
3. **최소 크기와 금지 조건**:
   - `mc-prop-kr-road-6lane`은 세로 6칸 미만, `mc-prop-kr-road-4lane`은 세로 4칸 미만, `2lane`은 폭 2칸 미만으로 행/열을 잘라 쓰지 않는다(`E_LANE_ROW_TRUNCATED` — 중앙선 비대칭·절단 발생).
   - 네 키트 모두 1층(`lowerTiles`) 전용이다. 3층(`upperTiles`)에 찍거나 1층을 `-1`로 비우면 안 된다(`E_ROAD_IN_UPPER_LAYER`).
   - 교차로 중심이나 횡단보도 칸 위에 차도 단면 키트를 덮어 찍어 황색 중앙선이 횡단보도를 관통하게 두지 않는다(`E_CROSSWALK_OVERWRITTEN`).

### 2. 키트별 전체 배열과 0기준 원본 칸 사전 (`AI-REFERENCE-CONTRACT` 1항)
{kit_fences}

원본 시트 0기준 칸·픽셀 좌표 및 엔진 층·통행 사전(총 {len(dict_rows)}칸):
```json
{json.dumps(dict_rows, ensure_ascii=False, separators=(",", ":"))}
```

### 3. 완전한 조립 예제 — 12×12 왕복 4차선 × 2차선 사거리 (`AI-REFERENCE-CONTRACT` 3·4항)
입력 조건: 맵 `12×12`(16px), 가로 왕복 4차선 간선도로(`y = 4..7`, 서쪽 구간 `x = 0..3`, 동쪽 구간 `x = 8..11`), 세로 왕복 2차선 도로(`x = 5..6`, 북쪽 `y = 0..2`, 남쪽 `y = 9..11`), 횡단보도(`x = 4, 7` 및 `y = 3, 8`), 연석과 보도(`{t_side}`). 완성 그림은 `mc-img-kr-road-example`(`{IMG_URL_PREFIX}/kr-road-example.png`)이다.

전체 정답 배열(`lowerTiles` 12×12 행 배열, `upperTiles`는 전 칸 `-1`):
```json
{json.dumps({"width": W, "height": H, "lowerTiles": lower_rows_2d, "upperTiles": upper_rows_2d}, ensure_ascii=False, separators=(",", ":"))}
```

### 4. 정상/오류 변조 실험·검출 범위·엔진 층 대조 (`AI-REFERENCE-CONTRACT` 6·7·8항)
- **정상/오류 나란한 그림**: `mc-img-kr-road-errors`(`{IMG_URL_PREFIX}/kr-road-errors.png`). 실제 정답 배열에 3종 변조를 가해 자동 검사기로 검출한 결과 총 **{len(tamper_errs)}칸** 오류·**{diff_px}px** 화소 불일치를 확인했다:
  - `E_LANE_ROW_TRUNCATED`: `(0,5),(1,5),(0,6),(1,6)` 4칸을 보도 `{t_side}`로 잘라 황색 복선 중앙선 행이 소실됨.
  - `E_ROAD_IN_UPPER_LAYER`: `(5,0),(6,0),(5,1),(6,1)` 4칸을 `upperTiles`로 옮기고 `lowerTiles = -1`로 비워 1층 결손 발생.
  - `E_CROSSWALK_OVERWRITTEN`: 서쪽 횡단보도 `(4,4)..(4,7)` 4칸 위에 `mc-prop-kr-road-4lane` 열을 덮어 찍어 횡단보도가 끊김.
- **자동 검사 범위**: 구조(키트 행 온전성·교차로/횡단보도 분리)·층(`lowerTiles` 배치·`-1` 금지)·통행(전 칸 네 방향 걸음)만 기계 검증한다. 차량 이동 연출·신호등 이벤트·미적 구도는 구조 검사 통과로 대신 주장하지 않는다.
- **엔진 층 판정 전/후 대조**: `bake_kr_regional_w1.py`가 굽는 차도 칸 {len(dict_rows)}개 전부를 `tileMeta.defaultLayer = "lower"`, `priority = "lower"`, `passability = {{up:true,down:true,left:true,right:true}}`로 구웠고 `passabilityOf`·`tileLayerPolicy`·`mapUpperTileDepth` 기준 불일치 **0건**임을 검증했다(도쿄 2층 투명 오버레이 중앙선과 달리 아스팔트 불투명 1층 칸에 도색이 통합되어 있어 1층에 단독 배치한다).
{END_MARK}"""

    # Self-parse every JSON fence in section_md to guarantee zero drift
    for m in re.finditer(r"```json\n(.*?)\n```", section_md, re.S):
        parsed = json.loads(m.group(1))
        if isinstance(parsed, dict) and "kit" in parsed and "tiles" in parsed:
            kid = parsed["kit"]
            exp_tiles = [[int(t) for t in r["tiles"]] for r in kits[kid]["rows"]]
            assert parsed["tiles"] == exp_tiles, (kid, parsed["tiles"], exp_tiles)

    evidence = {
        "kits": KR_ROAD_KITS,
        "tileCount": len(dict_rows),
        "layerMismatches": layer_mismatches,
        "exampleSize": [W, H],
        "normalErrors": len(normal_errs),
        "tamperErrorCodes": detected_codes,
        "tamperErrorCount": len(tamper_errs),
        "tamperDiffPixels": diff_px,
    }
    store_dir = root / STORE_REL_DIR
    store_dir.mkdir(parents=True, exist_ok=True)
    (store_dir / "mc-kr-road-assembly.md").write_text(section_md + "\n", encoding="utf-8")
    (store_dir / "section.json").write_text(
        json.dumps({"markdown": section_md, "images": images}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (store_dir / "check-evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return section_md, images, evidence


def inject_markdown(md: str, section_md: str) -> str:
    md = md.replace(LEGACY_LIMIT_LINE, UPDATED_LIMIT_LINE)
    pattern = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.S)
    if pattern.search(md):
        return pattern.sub(lambda _m: section_md, md)
    return md.rstrip() + "\n\n" + section_md + "\n"


def apply_to_cats(cats: list[dict], root: Path = ROOT) -> bool:
    """Used by both standalone refs_kr_roads.py and bake_refs.py so regenerating mc-road-assembly keeps Korean road kits."""
    ts_path = root / "src/assets/modernCityTileset.json"
    if not ts_path.is_file():
        return False
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    kit_ids = {k["id"] for k in ts.get("structureKits", [])}
    if not all(kid in kit_ids for kid in KR_ROAD_KITS):
        return False
    section_md, images, _ev = build_section(root)
    for cat in cats:
        if cat.get("id") != "mc-assemble":
            continue
        for doc in cat.get("documents", []):
            if doc.get("id") == "mc-road-assembly":
                doc["markdown"] = inject_markdown(doc["markdown"], section_md)
        existing_imgs = [im for im in cat.get("images", []) if not str(im.get("id", "")).startswith("mc-img-kr-road-")]
        cat["images"] = existing_imgs + images
        return True
    return False


def main() -> None:
    refs_path = ROOT / "src/assets/modernCityReferences.json"
    cats = json.loads(refs_path.read_text(encoding="utf-8"))
    ok = apply_to_cats(cats, ROOT)
    if not ok:
        raise SystemExit("Failed to update mc-road-assembly in modernCityReferences.json")
    refs_path.write_text(json.dumps(cats, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    md_copy = ROOT / "tiledata/modern-city/refs/road-assembly.md"
    if md_copy.is_file():
        doc_md = next(
            d["markdown"]
            for c in cats if c["id"] == "mc-assemble"
            for d in c["documents"] if d["id"] == "mc-road-assembly"
        )
        md_copy.write_text(doc_md, encoding="utf-8")
    print("Updated mc-road-assembly with 4 Korean road kits:", KR_ROAD_KITS)


if __name__ == "__main__":
    main()
