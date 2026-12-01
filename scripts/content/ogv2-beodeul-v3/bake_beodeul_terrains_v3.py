#!/usr/bin/env python3
"""Bake Beodeul City v3 Core Waters (4 animated x 8f @ 8fps), Grasses (7), & Grounds (10)
47-blob + 4x4 autotiles into `public/assets/beodeul-city/beodeul-city-chipset.png`
and `src/assets/beodeulCityTileset.json`.

- Allocates deterministically inside `[56704 .. 59775]` (3,072 slots; v3 uses 3,038 slots `56704..59741`),
  keeping `sheet.count = 61,824` (`7728px <= 8192px` WebGL limit) unchanged and shifting ZERO existing `tileGrafts`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))

import object_gate as OG  # noqa: E402
import rtp_check  # noqa: E402
import autotile_engine as AT  # noqa: E402

T = 16
COLS = 128
BASE = 56704
RESERVED = 3072
END = BASE + RESERVED  # 59776 (right before ogv2-beodeul-v2 BASE=59776)
WATER_FRAMES = 8
WATER_FPS = 8

WAIVER_ID = "owner-ogv2-beodeul-v3-terrains-2026-11-30"
GATE_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v3"
PIECES_DIR = BUNDLE_DIR / "pieces"
AUTOTILE_DIR = BUNDLE_DIR / "autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"
PINS_PATH = BUNDLE_DIR / "pins.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"

OPEN_PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID_PASS = {"up": False, "down": False, "left": False, "right": False}

WATER_TARGETS: list[tuple[str, str, str, str, str, list[str]]] = [
    (
        "water-clear-brook",
        "beodeul_water_clear_brook",
        "beodeul:water_clear_brook",
        "버들항 맑은 여울물",
        "바닥 자갈과 동심원 파문·물비늘이 비치는 얕은 청록 여울·개울물(8프레임 @ 8fps, 4×4 속칸 + 47-블롭 물가).",
        ["water", "여울", "개울", "시냇물", "얕은물", "brook", "stream"],
    ),
    (
        "water-deep-sea",
        "beodeul_water_deep_sea",
        "beodeul:water_deep_sea",
        "버들항 깊은 바닷물",
        "짙은 코발트·사파이어 빛으로 너울거리는 항구·북해 깊은 바닷물(8프레임 @ 8fps, 4×4 속칸 + 47-블롭 해안 물가).",
        ["water", "바다", "바닷물", "해수", "심해", "북해군도", "sea", "ocean"],
    ),
    (
        "water-jade-pond",
        "beodeul_water_jade_pond",
        "beodeul:water_jade_pond",
        "버들항 비취 연못물",
        "잔잔한 동심원 물결이 퍼지는 비취·에메랄드 빛 숲속 샘·연못물(8프레임 @ 8fps, 4×4 속칸 + 47-블롭 이끼 물가).",
        ["water", "비취", "연못", "샘물", "호수", "성소물", "pond", "spring", "jade"],
    ),
    (
        "water-marsh-bog",
        "beodeul_water_marsh_bog",
        "beodeul:water_marsh_bog",
        "버들항 늪·습지 물",
        "개구리밥과 늪 기포가 느리게 피어오르는 안개늪지풍 올리브 이탄 습지 탁수(8프레임 @ 8fps, 4×4 속칸 + 47-블롭 진흙 물가).",
        ["water", "늪", "습지", "늪지물", "탁수", "안개늪지", "괴물사냥꾼", "marsh", "swamp", "bog"],
    ),
]

LAND_TARGETS: list[tuple[str, str, str, str, str, bool, list[str]]] = [
    # --- 7 Grass & Flower-Meadow Varieties ---
    (
        "grass-clover",
        "beodeul_grass_clover",
        "beodeul:grass_clover",
        "버들항 토끼풀·들꽃 풀밭",
        "싱그러운 토끼풀 잎과 자잘한 크림·노랑·분홍 들꽃이 어우러진 풀밭(4×4 심리스 + 47-블롭 풀잎 전환).",
        True,
        ["grass", "풀", "풀밭", "토끼풀", "들꽃", "꽃밭", "clover", "meadow"],
    ),
    (
        "grass-tall",
        "beodeul_grass_tall",
        "beodeul:grass_tall",
        "버들항 우거진 키 큰 풀",
        "무릎 높이로 겹겹이 우거진 짙은 수풀·키 큰 풀밭(4×4 심리스 + 47-블롭 풀잎 전환).",
        True,
        ["grass", "풀", "수풀", "키큰풀", "우거진풀", "풀숲", "tall_grass", "thicket"],
    ),
    (
        "grass-moss",
        "beodeul_grass_moss",
        "beodeul:grass_moss",
        "버들항 그늘 이끼 풀밭",
        "숲 그늘과 고대 유적가에 깔리는 촉촉한 청록빛 이끼 풀밭(4×4 심리스 + 47-블롭 풀잎 전환).",
        True,
        ["grass", "풀", "이끼", "이끼풀", "숲풀", "그늘풀", "moss"],
    ),
    (
        "grass-dry",
        "beodeul_grass_dry",
        "beodeul:grass_dry",
        "버들항 마른 황금 풀밭",
        "가을 들녘과 안개늪지 황야의 마른 황금빛·올리브빛 억새·건초 풀밭(4×4 심리스 + 47-블롭 풀잎 전환).",
        True,
        ["grass", "풀", "마른풀", "가을풀", "억새", "황금풀", "안개늪지", "괴물사냥꾼", "dry_grass", "steppe"],
    ),
    (
        "grass-heath",
        "beodeul_grass_heath",
        "beodeul:grass_heath",
        "버들항 고원 들풀밭",
        "북해 절벽과 고원 언덕에 자라는 세이지·헤더 들풀밭(4×4 심리스 + 47-블롭 풀잎 전환).",
        True,
        ["grass", "풀", "들풀", "고원풀", "헤더", "북해군도", "heath", "heather"],
    ),
    (
        "grass-blue-moonflower",
        "beodeul_grass_blue_moonflower",
        "beodeul:grass_blue_moonflower",
        "버들항 푸른 달맞이꽃 푸른 꽃밭",
        "용사의 고향과 고대 탑 주위에 피어나는 맑은 하늘빛 푸른 달맞이꽃 꽃밭(천년 마법사 여정 풍, 4×4 심리스 + 47-블롭 전환).",
        True,
        ["grass", "풀", "꽃밭", "푸른 달맞이꽃", "푸른꽃", "파란꽃밭", "천년여정", "옛 용사", "moonflower", "elven_journey"],
    ),
    (
        "grass-white-flower",
        "beodeul_grass_white_flower",
        "beodeul:grass_white_flower",
        "버들항 하얀 꽃밭(꽃밭 마법)",
        "스승의 무덤가와 평원에 가득 피어난 순백색 들꽃 초원(꽃밭을 내는 마법 풍, 4×4 심리스 + 47-블롭 전환).",
        True,
        ["grass", "풀", "꽃밭", "하얀꽃밭", "흰꽃밭", "고대 대마법사", "천년여정", "꽃밭마법", "white_flower", "elven_journey"],
    ),
    # --- 10 Natural & Fantasy Ground Varieties ---
    (
        "ground-red-ochre",
        "beodeul_ground_red_ochre",
        "beodeul:ground_red_ochre",
        "버들항 붉은 황토 땅",
        "해안 구릉과 포도원 언덕의 따뜻한 테라코타·적토 맨땅(4×4 심리스 + 47-블롭 자연 흙 전환).",
        True,
        ["ground", "dirt", "soil", "땅", "흙", "황토", "적토", "붉은땅", "ochre", "terracotta"],
    ),
    (
        "ground-wet-mud",
        "beodeul_ground_wet_mud",
        "beodeul:ground_wet_mud",
        "버들항 젖은 진흙·개펄",
        "안개늪지 가도와 비 온 뒤 습지에 패인 짙은 갈색 젖은 진흙 땅(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "dirt", "mud", "땅", "흙", "진흙", "개펄", "진창", "안개늪지", "괴물사냥꾼"],
    ),
    (
        "ground-beach-sand",
        "beodeul_ground_beach_sand",
        "beodeul:ground_beach_sand",
        "버들항 고운 해변 백사장",
        "바람 물결과 조개껍질 결이 살아 있는 밝고 고운 해변 모래사장(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "sand", "beach", "땅", "모래", "해변", "백사장", "모래사장", "모래밭"],
    ),
    (
        "ground-river-gravel",
        "beodeul_ground_river_gravel",
        "beodeul:ground_river_gravel",
        "버들항 강변 자갈·돌밭",
        "강가 여울목과 북방 고성 산길에 자연스럽게 깔린 둥근 강자갈·돌밭 땅(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "gravel", "pebble", "rock", "땅", "자갈밭", "돌밭", "강변자갈", "자갈땅"],
    ),
    (
        "ground-forest-humus",
        "beodeul_ground_forest_humus",
        "beodeul:ground_forest_humus",
        "버들항 숲 부엽토·낙엽 땅",
        "고대 숲 나무 아래 낙엽과 부엽토가 쌓인 부드러운 숲 흙바닥(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "soil", "forest", "땅", "흙", "낙엽", "부엽토", "숲바닥", "humus"],
    ),
    (
        "ground-limestone",
        "beodeul_ground_limestone",
        "beodeul:ground_limestone",
        "버들항 자연 석회암 바위땅",
        "해안 절벽 위와 고대 유적 터에 드러난 밝은 자연 석회암 암반 땅(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "rock", "stone", "bedrock", "땅", "바위땅", "암반", "석회암", "돌땅", "limestone"],
    ),
    (
        "ground-elven-marble",
        "beodeul_ground_elven_marble",
        "beodeul:ground_elven_marble",
        "버들항 엘프 성소 백대리석",
        "신화 시대 엘프 유적과 영혼성소 성소에 깔린 금빛 세공·이끼 줄눈 백대리석 바닥(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "stone", "marble", "땅", "대리석", "백대리석", "엘프유적", "영혼성소", "성소바닥", "천년여정", "elven_journey"],
    ),
    (
        "ground-scorched-battle",
        "beodeul_ground_scorched_battle",
        "beodeul:ground_scorched_battle",
        "버들항 불탄 전장·잿더미 땅",
        "전쟁터와 마법 폭격 자리에 그을린 잿더미·숯불티·검은 진흙 전장 바닥(괴물사냥꾼·천년여정 전장풍, 4×4 + 47-블롭).",
        True,
        ["ground", "ash", "scorched", "땅", "전장", "불탄땅", "잿더미", "폐허땅", "안개늪지", "괴물사냥꾼", "monster_hunter"],
    ),
    (
        "ground-northern-snow",
        "beodeul_ground_northern_snow",
        "beodeul:ground_northern_snow",
        "버들항 북부 고원 만년설",
        "북부 고원 여정과 북해군도 설산의 바람 결이 살아 있는 만년설 눈밭(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "snow", "땅", "눈", "눈밭", "설원", "만년설", "북부고원", "천년여정", "북해군도", "괴물사냥꾼"],
    ),
    (
        "ground-corrupt-miasma",
        "beodeul_ground_corrupt_miasma",
        "beodeul:ground_corrupt_miasma",
        "버들항 마족 독기·저주 땅",
        "마왕성 영지와 저주받은 유적의 보랏빛 마력 실핏줄이 박힌 흑요암 오염 지면(4×4 심리스 + 47-블롭 전환).",
        True,
        ["ground", "corrupt", "miasma", "땅", "독기땅", "마족땅", "저주땅", "오염땅", "마왕성", "천년여정", "괴물사냥꾼"],
    ),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--reset-pins", action="store_true")
    args = ap.parse_args()

    for png in sorted(PIECES_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v3/pieces/{png.stem}")
    for png in sorted(ASSEMBLED_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v3/assembled/{png.stem}")

    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    foreign = [
        n for n in range(BASE, END)
        if ts["tileMeta"][n].get("label")
        and ts["tileMeta"][n].get("label") not in ("", "빈 칸")
        and not str(ts["tileMeta"][n].get("label")).startswith("버들항 v3 지형")
    ]
    if foreign:
        raise RuntimeError(f"Reserved block {BASE}..{END-1} contains foreign tile {foreign[0]}: {ts['tileMeta'][foreign[0]]}")

    if args.reset_pins and PINS_PATH.is_file():
        PINS_PATH.unlink()

    pins: dict[str, int] = json.loads(PINS_PATH.read_text(encoding="utf-8"))["cells"] if PINS_PATH.is_file() else {}
    nxt = max(pins.values(), default=BASE - 1) + 1

    writes: dict[int, Image.Image] = {}
    meta_writes: dict[int, tuple[dict, bool]] = {}
    anim_strips: list[dict] = []

    def alloc_single(key: str, im: Image.Image, label: str, desc: str, tags: list[str], role: str, solid: bool) -> int:
        nonlocal nxt
        if key in pins:
            tid = pins[key]
        else:
            tid = nxt
            pins[key] = tid
            nxt += 1
        if tid >= END:
            raise RuntimeError(f"Exceeded reserved slice {BASE}..{END-1} at {key}")
        writes[tid] = im
        meta_writes[tid] = (
            {
                "label": f"버들항 v3 지형 · {label}",
                "description": f"{desc} ({GATE_NOTE})",
                "role": role,
                "passage": "solid" if solid else "passable",
                "defaultLayer": "lower",
                "tags": ["버들항", *tags],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "auto",
            },
            solid,
        )
        return tid

    def alloc_strip8(key: str, frames_im: list[Image.Image], label: str, desc: str, tags: list[str]) -> int:
        nonlocal nxt
        base_key = f"{key}:f0"
        if base_key in pins:
            base_tid = pins[base_key]
        else:
            if (nxt % COLS) + WATER_FRAMES > COLS:
                nxt = ((nxt // COLS) + 1) * COLS
            base_tid = nxt
            for f in range(WATER_FRAMES):
                pins[f"{key}:f{f}"] = base_tid + f
            nxt += WATER_FRAMES
        if base_tid + WATER_FRAMES > END:
            raise RuntimeError(f"Exceeded reserved slice {BASE}..{END-1} at {key}")
        if (base_tid % COLS) + WATER_FRAMES > COLS:
            raise RuntimeError(f"Animation strip crosses row boundary at {base_tid}")
        for f, im in enumerate(frames_im):
            tid = base_tid + f
            sfx = "" if f == 0 else f" · 장면 {f + 1}"
            writes[tid] = im
            meta_writes[tid] = (
                {
                    "label": f"버들항 v3 지형 · {label}{sfx}",
                    "description": f"{desc} ({GATE_NOTE})",
                    "role": "water",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["버들항", *tags],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
                True,
            )
        anim_strips.append({"baseTile": base_tid, "frames": WATER_FRAMES, "fps": WATER_FPS})
        return base_tid

    built_autotiles: dict[str, dict] = {}
    built_tile_groups: dict[str, dict] = {}

    all_new_water_members: set[int] = set()
    for slug, aid, tgid, ko_name, desc, extra_tags in WATER_TARGETS:
        at_dir = AUTOTILE_DIR / slug
        bodies_tids: list[int] = []
        for b_idx in range(16):
            f_imgs = [Image.open(at_dir / f"b{b_idx:02d}_f{f}.png").convert("RGBA") for f in range(WATER_FRAMES)]
            tid = alloc_strip8(
                f"bdv3:wat:{slug}:b{b_idx:02d}",
                f_imgs,
                f"{ko_name} 속칸 ({b_idx % 4 + 1},{b_idx // 4 + 1})",
                desc,
                ["오토타일", *extra_tags],
            )
            bodies_tids.append(tid)

        tmap: dict[int, int] = {}
        for m in AT.CANON:
            if m == 255:
                tmap[255] = bodies_tids[0]
                continue
            f_imgs = [Image.open(at_dir / f"m{m:03d}_f{f}.png").convert("RGBA") for f in range(WATER_FRAMES)]
            tid = alloc_strip8(
                f"bdv3:wat:{slug}:m{m:03d}",
                f_imgs,
                f"{ko_name} (모양 {m})",
                desc,
                ["오토타일", *extra_tags],
            )
            tmap[m] = tid

        members = sorted(set(bodies_tids) | set(tmap.values()))
        all_new_water_members.update(members)
        built_autotiles[aid] = {
            "id": aid,
            "name": ko_name,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": list(members),
            "variantMap": {str(m): tmap[AT.canon(m)] for m in range(256)},
            "interiorVariants": [bodies_tids],
            "phaseVariants": {
                "w": 4,
                "h": 4,
                "maps": [{"255": bodies_tids[p]} for p in range(16)],
            },
            "layer": "lower",
            "edgeConnects": True,
            "outsideConnects": True,
        }
        ordered_tg = bodies_tids + [tmap[m] for m in AT.CANON if m != 255]
        built_tile_groups[tgid] = {
            "id": tgid,
            "name": ko_name,
            "description": f"{desc} 대표 몸통 {bodies_tids[0]}. ({GATE_NOTE})",
            "placementRules": "지나갈 수 없다. 수역 면. fill_region 으로 채우면 가장자리 물가와 8프레임 물결이 자동으로 맞으며, 다른 야외 물과 맞닿은 경계에는 둑이 안 생긴다.",
            "role": "water",
            "source": "bundled-default",
            "confidence": "high",
            "defaultLayer": "lower",
            "tileIds": ordered_tg,
            "tags": ["버들항", "오토타일", *extra_tags],
        }

    for slug, aid, tgid, ko_name, desc, edge_conn, extra_tags in LAND_TARGETS:
        at_dir = AUTOTILE_DIR / slug
        bodies_tids = []
        for b_idx in range(16):
            im = Image.open(at_dir / f"b{b_idx:02d}.png").convert("RGBA")
            tid = alloc_single(
                f"bdv3:lnd:{slug}:b{b_idx:02d}",
                im,
                f"{ko_name} 속칸 ({b_idx % 4 + 1},{b_idx // 4 + 1})",
                desc,
                ["오토타일", *extra_tags, "바닥"],
                role="ground",
                solid=False,
            )
            bodies_tids.append(tid)

        tmap = {}
        for m in AT.CANON:
            if m == 255:
                tmap[255] = bodies_tids[0]
                continue
            im = Image.open(at_dir / f"m{m:03d}.png").convert("RGBA")
            tid = alloc_single(
                f"bdv3:lnd:{slug}:m{m:03d}",
                im,
                f"{ko_name} (모양 {m})",
                desc,
                ["오토타일", *extra_tags, "바닥"],
                role="ground",
                solid=False,
            )
            tmap[m] = tid

        members = sorted(set(bodies_tids) | set(tmap.values()))
        built_autotiles[aid] = {
            "id": aid,
            "name": ko_name,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": list(members),
            "variantMap": {str(m): tmap[AT.canon(m)] for m in range(256)},
            "interiorVariants": [bodies_tids],
            "phaseVariants": {
                "w": 4,
                "h": 4,
                "maps": [{"255": bodies_tids[p]} for p in range(16)],
            },
            "layer": "lower",
            **({"edgeConnects": True} if edge_conn else {}),
        }
        ordered_tg = bodies_tids + [tmap[m] for m in AT.CANON if m != 255]
        built_tile_groups[tgid] = {
            "id": tgid,
            "name": ko_name,
            "description": f"{desc} 대표 몸통 {bodies_tids[0]}. ({GATE_NOTE})",
            "placementRules": "지나갈 수 있는 자연·세계관 바닥 오토타일. fill_region 또는 lay_path 로 칠하면 4×4 속칸과 47-블롭 가장자리가 자동으로 맞는다.",
            "role": "ground",
            "source": "bundled-default",
            "confidence": "high",
            "defaultLayer": "lower",
            "tileIds": ordered_tg,
            "tags": ["버들항", "오토타일", *extra_tags, "바닥"],
        }

    existing_at_by_id = {g["id"]: g for g in ts.get("autotileGroups", [])}
    outdoor_water_ids = [
        "beodeul_canal_lake_47",
        "beodeul_lakeshore_grass",
        "beodeul_lakeshore_sand",
        *[aid for _s, aid, *_ in WATER_TARGETS],
    ]
    shared_water_pool: set[int] = set(all_new_water_members)
    for wid in ("beodeul_canal_lake_47", "beodeul_lakeshore_grass", "beodeul_lakeshore_sand"):
        if wid in existing_at_by_id:
            shared_water_pool.update(existing_at_by_id[wid].get("memberTileIds") or [])
    for wid in outdoor_water_ids:
        target_g = built_autotiles.get(wid) or existing_at_by_id.get(wid)
        if target_g:
            target_g["connectTileIds"] = sorted(set(target_g.get("connectTileIds") or []) | shared_water_pool)

    sand_at = existing_at_by_id.get("beodeul_sand_autotile")
    beach_at = built_autotiles["beodeul_ground_beach_sand"]
    if sand_at:
        beach_and_sand = sorted(set(beach_at["memberTileIds"]) | set(sand_at.get("memberTileIds") or []))
        beach_at["connectTileIds"] = sorted(set(beach_at["connectTileIds"]) | set(beach_and_sand))

    print(f"Allocated {nxt - BASE}/{RESERVED} slots ({BASE}..{nxt - 1}); cell writes={len(writes)}; animStrips={len(anim_strips)}")
    if args.dry:
        return

    sheet_im = Image.open(SHEET_PNG).convert("RGBA")
    # Clear the entire [BASE .. END) range first so leftover 4f cells from drafts are zeroed cleanly
    blank_tile = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for tid in range(BASE, END):
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(blank_tile, (rx * T, ry * T))
        ts["passability"][tid] = dict(OPEN_PASS)
        ts["priority"][tid] = "lower"
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = {"label": "빈 칸", "description": "", "role": "empty", "passage": "passable", "defaultLayer": "lower", "tags": []}

    for tid, cim in writes.items():
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(cim, (rx * T, ry * T))

    for tid, (mobj, solid) in meta_writes.items():
        ts["passability"][tid] = dict(SOLID_PASS if solid else OPEN_PASS)
        ts["priority"][tid] = "lower"
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    kept_strips = [s for s in ts.get("animationStrips", []) if not (BASE <= s["baseTile"] < END)]
    ts["animationStrips"] = kept_strips + anim_strips

    v3_order = [aid for _s, aid, *_ in WATER_TARGETS] + [aid for _s, aid, *_ in LAND_TARGETS]
    next_ats: list[dict] = []
    inserted = False
    for g in ts.get("autotileGroups", []):
        gid = g["id"]
        if gid in built_autotiles:
            continue
        next_ats.append(g)
        if gid == "beodeul_sand_autotile" and not inserted:
            for v3_id in v3_order:
                next_ats.append(built_autotiles[v3_id])
            inserted = True
    if not inserted:
        for v3_id in v3_order:
            next_ats.append(built_autotiles[v3_id])
    ts["autotileGroups"] = next_ats

    v3_tg_order = [tgid for _s, _a, tgid, *_ in WATER_TARGETS] + [tgid for _s, _a, tgid, *_ in LAND_TARGETS]
    next_tgs = [g for g in ts.get("tileGroups", []) if g["id"] not in built_tile_groups]
    for tgid in v3_tg_order:
        next_tgs.append(built_tile_groups[tgid])
    ts["tileGroups"] = next_tgs

    orig_sheet_bytes = SHEET_PNG.read_bytes()
    try:
        sheet_im.save(SHEET_PNG, optimize=True)
        rtp_check.require_credit(SHEET_PNG)
    except Exception:
        SHEET_PNG.write_bytes(orig_sheet_bytes)
        raise

    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PINS_PATH.write_text(
        json.dumps({"version": 2, "base": BASE, "reserved": RESERVED, "cells": dict(sorted(pins.items(), key=lambda kv: kv[1]))}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"BAKED 21 Beodeul v3 terrains ({BASE}..{nxt - 1}) -> {SHEET_PNG.relative_to(ROOT)} ({GATE_NOTE})")


if __name__ == "__main__":
    main()
