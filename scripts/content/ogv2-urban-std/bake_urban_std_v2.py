#!/usr/bin/env python3
"""object-gen-v2 Urban Standard v2.1 Pack & Bundle Baker (30 Carbon Medium Sprites + 6 Phase 1 Restorations).

Includes:
  - Restores the 6 Phase 1 Korean buildings (sangga3-A, officetel-A, laundry, guardhouse, toilet, lotto)
    to their crisp bold-sign Phase 1 originals in-place.
  - 4 Bold-sign New Korean urban buildings (mc-bld-kr-olive, vet, bookcafe, firestation)
  - 12 Carbon Medium replacement urban buildings replacing flat signless legacy boxes
    (conv-A, conv-B, cafe-A, shop-A, office-A, low3-A, bank-A, mid4-C, hospital-A, apt-balcony-A, hotel-A, office-wide-C)
    allocated on dedicated pinned tile IDs so legacy raw tile IDs (629..2917) remain untouched.
  - 8 Standardized Korean city vehicles (car-side 4x2, truck-side 5x2, bus-side 6x2, car-nose 2x3)
  - 6 Clustered Keyaki-standard Korean street trees (tree-boulevard 3x4, tree-sidewalk 2x3)

Usage:
  python3 scripts/content/ogv2-urban-std/bake_urban_std_v2.py pack
  python3 scripts/content/ogv2-urban-std/bake_urban_std_v2.py manifest
  python3 scripts/content/ogv2-urban-std/bake_urban_std_v2.py gate
  python3 scripts/content/ogv2-urban-std/bake_urban_std_v2.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-urban-std-v2"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

P1_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"
P2_OWN_PATH = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "baked.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-urban-std-v2-2026-11-30"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# 0) 6 Restored Phase 1 Korean Buildings (restored from P1_DIR originals!)
RESTORE_PHASE1_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    ("mc-bld-kr-sangga3-A", 5, 8, "medium", "mc_restaurant", 2, 1, False, "한국 3층 태권도·한의원·백반 상가",
     "파란 물탱크 옥상과 3층 태권도·2층 한의원·1층 백반식당 가로·돌출간판이 걸린 근린상가."),
    ("mc-bld-kr-officetel-A", 5, 9, "large", "mc_officetel", 2, 1, False, "한국 유리 커튼월 오피스텔 1호",
     "냉각탑·옥탑 기계실과 청회색 복층유리 커튼월, 1층 화강석 로비를 갖춘 6층 오피스텔."),
    ("mc-bld-kr-laundry", 4, 6, "small", "mc_laundry", 1, 2, True, "한국 2층 동네 세탁·수선 상가",
     "옥상 기물을 얹을 수 있는 평탄한 녹색 방수 옥상과 1층 다림질 옷걸이 창·세탁수선 간판 상가."),
    ("mc-bld-kr-guardhouse", 3, 4, "small", None, 1, 1, False, "한국 아파트 단지 경비실",
     "슬래브 지붕 실외기와 3면 유리창·택배 상자 더미·라바콘이 놓인 단지 경비초소."),
    ("mc-bld-kr-toilet", 4, 4, "small", None, 1, 2, False, "한국 공원 목재루버 공중화장실",
     "징크 평지붕 채광창과 적벽돌 남녀 안내 표지, 중앙 원목 루버 가림벽을 갖춘 현대식 공중화장실."),
    ("mc-bld-kr-lotto", 4, 5, "small", "mc_konbini", 1, 2, False, "한국 단층 명당 복권방 상가",
     "네잎클로버 로고와 1등 당첨 안내문, 남색·황금색 명당복권방 간판이 달린 단층 복권 판매점."),
]

# 1) 4 Brand-New Korean Urban Buildings (with bold 9x10 Hangul fascia signs)
NEW_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    ("mc-bld-kr-olive", 4, 6, "small", "mc_olive_daiso", 1, 2, False, "한국 2층 초록뷰티 드러그스토어 상가",
     "차콜·민트그린 파사드와 또렷한 초록뷰티 한글 간판, 화장품 진열대가 비치는 1층 쇼윈도를 갖춘 상가."),
    ("mc-bld-kr-vet", 4, 6, "small", "mc_clinic", 1, 2, False, "한국 2층 우리동물병원 상가",
     "포세린 쿨화이트·민트틸 외벽과 선명한 백색 동물병원 한글 간판, 밝은 1층 진료 대기실 창을 갖춘 동물병원."),
    ("mc-bld-kr-bookcafe", 5, 7, "medium", "mc_library", 2, 1, False, "한국 3층 별숲서점 독립북카페 빌딩",
     "슬레이트 루프탑 테라스와 청회색 석재·차콜 철골 외벽, 네이비·백색 별숲서점 간판과 서가 창을 갖춘 3층 서점."),
    ("mc-bld-kr-firestation", 6, 7, "medium", "mc_fire_station", 4, 1, False, "한국 버들소방서 119 안전센터 청사",
     "옥상 사이렌 철탑과 진홍색 2연속 소방차 차고 셔터, 선명한 버들소방서 간판과 민원 현관을 갖춘 소방청사."),
]

# 2) 12 Carbon Medium Replacements for Flat Signless Legacy Buildings
# (id, w, h, door_dx, door_w, pack_ko, desc)
LEGACY_REPLACE_BUILDINGS: list[tuple[str, int, int, int, int, str, str]] = [
    ("mc-bld-conv-A", 5, 5, 2, 1, "현대 도심 24시 편의점 상가 1호",
     "3/4 파라펫 실외기 옥상과 청색·실버 편의점 한글 간판, 음료 쇼케이스가 밝은 단층 편의점."),
    ("mc-bld-conv-B", 5, 5, 2, 1, "현대 동네 우리마트 편의점 상가 2호",
     "녹색 우레탄 방수 옥상과 은백색 타일·진녹색 우리마트 한글 간판, 청과·스낵 진열창을 갖춘 단층 마트."),
    ("mc-bld-cafe-A", 5, 6, 2, 1, "현대 2층 슬레이트 커피공방 카페",
     "스테인리스 로스터 연통 옥상과 2층 아치 라운지창, 차콜·백색 커피공방 간판과 네이비 줄무늬 어닝 2층 카페."),
    ("mc-bld-shop-A", 5, 7, 2, 1, "현대 2층 화강석 의류잡화 편집숍 상가",
     "채광창 석재 옥상과 백색 화강석·차콜 외벽, 네이비·백색 의류잡화 간판과 마네킹 쇼윈도를 갖춘 2층 상점."),
    ("mc-bld-office-A", 6, 7, 2, 2, "현대 3층 화강석 세무회계 오피스",
     "옥탑 공조기 옥상과 멀리언 커튼월 창, 남색 세무회계 간판과 석재 로비 현관을 갖춘 3층 사무빌딩."),
    ("mc-bld-low3-A", 6, 8, 2, 2, "현대 3층 동네빵집 화강석 상가주택",
     "파란 물탱크 방수 옥상과 은백색 화강석 살림집 창, 남색·백색 동네빵집 간판과 베이커리 진열창 상가주택."),
    ("mc-bld-bank-A", 7, 8, 2, 3, "현대 3층 화강석 열주 중앙은행 지점",
     "채광창 석재 옥상과 수직 열주 외벽, 코발트색 중앙은행 간판과 자동화코너를 갖춘 은행 빌딩."),
    ("mc-bld-mid4-C", 6, 9, 2, 2, "현대 4층 청록 스팬드럴 제일약국 빌딩",
     "스테인리스 물탱크 옥상과 4층 커튼월 창, 청록색 제일약국 간판과 밝은 조제실 진열창 복합빌딩."),
    ("mc-bld-hospital-A", 7, 10, 2, 3, "현대 5층 팔각 헬리패드 시민병원 본관",
     "노란 안전링 팔각 헬리패드 옥상과 청결한 병동 창, 청록 시민병원 간판과 응급 캐노피 종합병원."),
    ("mc-bld-apt-balcony-A", 6, 11, 2, 2, "현대 7층 쿨화이트 발코니 주거 아파트",
     "태양광·엘리베이터 옥탑 지붕과 쿨화이트 외벽·청회색 계단실 코어, 105동 명패와 화강석 필로티 현관 아파트."),
    ("mc-bld-hotel-A", 7, 11, 2, 3, "현대 7층 화강석 서울호텔 본관",
     "슬레이트 루프탑 라운지와 은백색 화강석 플루팅 열주 외벽, 미드나잇 네이비·실버 서울호텔 본관 빌딩."),
    ("mc-bld-office-wide-C", 8, 11, 3, 2, "현대 7층 커튼월 대한빌딩 대형 오피스",
     "쌍둥이 냉각탑 옥상과 화강석 수직 피어 4분할 복층유리 커튼월, 차콜·크롬 대한빌딩 콜로네이드 본사 사옥."),
]

# 3) 8 Standardized City Vehicles + 6 Keyaki-Standard Street Trees
URBAN_PROPS: list[tuple[str, str, str, str, int, int, list[str], str, str]] = [
    ("mc-prop-kr-sedan-white-r", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:sangga", "max:4"],
     "한국 흰색 중형 승용차(오른쪽 향함)", "파노라마 선루프와 알로이 휠을 갖춘 4×2 표준 규격 흰색 중형 세단."),
    ("mc-prop-kr-sedan-black-l", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:office", "max:4"],
     "한국 흑진주 고급 승용차(왼쪽 향함)", "크롬 윈도우 몰딩과 은은한 차체 광택이 살아있는 4×2 표준 규격 흑진주 세단."),
    ("mc-prop-kr-taxi-orange-r", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:station", "max:4"],
     "한국 서울 주황 법인택시(오른쪽 향함)", "지붕 택시 표시등과 서울 주황 도색을 갖춘 4×2 표준 규격 법인택시."),
    ("mc-prop-kr-suv-navy-l", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:campus", "max:4"],
     "한국 남색 패밀리 승합형 다목적차(왼쪽 향함)", "은색 루프랙과 틴팅 글라스를 갖춘 4×2 표준 규격 남색 패밀리 다목적차."),
    ("mc-prop-kr-bongo-white-l", "structure", "solid_all", "truck-side", 5, 2, ["slot:parked", "set:market", "max:3"],
     "한국 흰색 1톤 냉동탑차(왼쪽 향함)", "전면 냉동기 유닛과 보냉 적재함을 갖춘 5×2 포터급 표준 규격 1톤 냉동탑차."),
    ("mc-prop-kr-city-bus-r", "structure", "solid_all", "bus-side", 6, 2, ["slot:parked", "set:station", "max:2"],
     "한국 파란 간선 시내버스(오른쪽 향함)", "천장 냉방 유닛 2기와 발광 노선안내판, 파노라마 창을 갖춘 6×2 간선 시내버스."),
    ("mc-prop-kr-sedan-gray-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:office", "max:4"],
     "한국 주차된 은회색 중형 승용차(정면)", "주차 구획 안에 단정히 들어가는 2×3 표준 규격 은회색 중형 승용차 전면."),
    ("mc-prop-kr-taxi-orange-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:station", "max:4"],
     "한국 주차된 주황 법인택시(정면)", "지붕 택시 표시등과 노란 영업용 번호판이 선명한 2×3 표준 규격 주황 택시 전면."),
    ("mc-prop-kr-zelkova-a", "organic", "prop", "tree-boulevard", 3, 4, ["slot:tree", "set:sangga", "max:16"],
     "한국 대로변 느티나무 가로수(보호판형)", "다층 잎사귀 군집 수관과 화강석 테두리 주철 보호판을 갖춘 3×4 대로변 느티나무."),
    ("mc-prop-kr-ginkgo-autumn", "organic", "prop", "tree-boulevard", 3, 4, ["slot:tree", "set:office", "max:16"],
     "한국 가을 황금 은행나무 가로수(대로형)", "풍성한 황금빛 은행잎 군집 수관과 낙엽 내려앉은 보호판을 갖춘 3×4 은행나무."),
    ("mc-prop-kr-cherry-spring", "organic", "prop", "tree-boulevard", 3, 4, ["slot:tree", "set:campus", "max:16"],
     "한국 봄 왕벚나무 가로수(대로형)", "겹겹이 피어난 연분홍 꽃구름 군집 수관과 화강석 화단을 갖춘 3×4 왕벚나무."),
    ("mc-prop-kr-street-zelkova-s", "organic", "prop", "tree-sidewalk", 2, 3, ["slot:yardTree", "set:sangga", "max:16"],
     "한국 골목 보도 느티나무 가로수(소형 화단형)", "좁은 보도에도 어울리는 다층 군집 잎사귀와 화강석 연석 화단의 2×3 느티나무."),
    ("mc-prop-kr-street-ginkgo-s", "organic", "prop", "tree-sidewalk", 2, 3, ["slot:yardTree", "set:office", "max:16"],
     "한국 보도 노란 은행나무 가로수(소형 보호판형)", "단정한 노란 은행잎 군집 수관과 주철 보호판을 갖춘 2×3 보도 은행나무."),
    ("mc-prop-kr-street-pine", "organic", "prop", "tree-sidewalk", 2, 3, ["slot:yardTree", "set:river", "max:12"],
     "한국 도심 조경 적송 소나무(화강석 화단형)", "붉은 수피 곡선 줄기와 층층 솔잎 수관 패드가 살아있는 2×3 도심 조경 소나무."),
]

# 4) 8 Korean Urban Cool-Granite & Permeable Block Ground Patterns (replacing legacy yellow plaza/tactile fallbacks)
KR_GROUND_TILES: list[tuple[str, int, int, str, str]] = [
    ("mc-prop-kr-pave-check", 2, 2, "한국 도심 투톤 회색 투수 보도블록",
     "은백색·청회색 화강석 블록이 격자로 맞물린 2×2 한국 도심 투수 보도블록 바닥."),
    ("mc-prop-kr-pave-grey", 2, 2, "한국 회색 콘크리트 보도블록",
     "엇갈려 깔린 담회색 직사각 콘크리트 보도블록 2×2 바닥."),
    ("mc-prop-kr-pave-granite", 2, 2, "한국 포천석 은백색 화강암 판석",
     "버너구이 마감 은백색 포천석 화강암 장방형 판석 2×2 보도 바닥."),
    ("mc-prop-kr-pave-red", 2, 2, "한국 고벽돌·화강암 경계 보도블록",
     "차분한 고벽돌과 은회색 화강암 띠를 교차 배치한 2×2 투수 보도블록 바닥."),
    ("mc-prop-kr-plaza-stone", 2, 2, "한국 광장 청회색·은백색 화강암 판석",
     "은백색·청회색 화강암 테두리 모듈을 맞춘 2×2 광장·보행전용거리 판석 바닥."),
    ("mc-prop-kr-market-floor", 2, 2, "한국 전통시장 배수 트렌치 석재 바닥",
     "중앙 스테인리스 배수 트렌치와 진회색 미끄럼방지 석재를 갖춘 2×2 시장 통로 바닥."),
    ("mc-prop-kr-tactile-strip", 2, 1, "한국 화강암 보도 점자 유도블록",
     "은백색 화강암 보도블록 중앙에 4px 선형 점자 유도선을 매립한 2×1 보도블록."),
    ("mc-prop-kr-play-floor", 2, 2, "한국 어린이놀이터 청록 탄성 안전매트",
     "청록색·코발트색 투톤 충격흡수 고무 매트를 격자로 시공한 2×2 놀이터 바닥."),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def pack_batch() -> None:
    items = []
    for bid, w, h, tier, prog, *_r, ko, desc in NEW_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        tags = ["country:kr", f"tier:{tier}", "한국", "건물"]
        if prog:
            tags.append(f"program:{prog}")
        items.append({
            "id": bid,
            "name": ko,
            "type": "building",
            "w": w,
            "h": h,
            "block": [[x, y] for y in range(1, h) for x in range(w)],
            "tags": tags,
            "words": [ko, bid],
            "description": desc,
        })
    for bid, w, h, _dx, _dw, ko, desc in LEGACY_REPLACE_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        items.append({
            "id": bid,
            "name": ko,
            "type": "building",
            "w": w,
            "h": h,
            "block": [[x, y] for y in range(1, h) for x in range(w)],
            "tags": ["modern-city", "건물"],
            "words": [ko, bid],
            "description": desc,
        })
    for pid, _gk, mode, ucls, w, h, xtags, ko, desc in URBAN_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        if mode == "solid_all":
            block = [
                [x, y]
                for y in range(h)
                for x in range(w)
                if im.crop((x * T, y * T, (x + 1) * T, (y + 1) * T)).getbbox()
            ]
        else:
            block = [
                [x, h - 1]
                for x in range(w)
                if im.crop((x * T, (h - 1) * T, (x + 1) * T, h * T)).getbbox()
            ]
        items.append({
            "id": pid,
            "name": ko,
            "type": "prop",
            "place": "prop",
            "urbanClass": ucls,
            "w": w,
            "h": h,
            "block": block,
            "tags": ["country:kr", "한국", *xtags],
            "words": [ko, pid],
            "description": desc,
        })
    for gid, w, h, ko, desc in KR_GROUND_TILES:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        items.append({
            "id": gid,
            "name": ko,
            "type": "terrain",
            "place": "ground",
            "repeatability": "repeat",
            "w": w,
            "h": h,
            "block": [],
            "tags": ["country:kr", "한국", "ground"],
            "words": [ko, gid],
            "description": desc,
        })
    assert len(items) == 38, len(items)
    spec = {
        "packId": "ogv2-urban-std-v2",
        "title": "한국·현대 도시 스탠다드 38종 (구형 평면 건물 교체 12·신규 건물 4·표준 차량 8·군집 가로수 6·화강암 보도 바닥 8)",
        "summary": "Carbon Medium 1-pass 3/4 cool-granite urban buildings, bold Korean signage, standardized vehicles, street trees & Korean paving (38 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "20"],
        cwd=ROOT,
        check=True,
    )
    mf_txt = (DIST_DIR / "manifest.json").read_text(encoding="utf-8")
    for blob in (DIST_DIR / "blobs").glob("*.png"):
        if blob.stem not in mf_txt:
            blob.unlink()


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for bid, w, h, *_r in NEW_BUILDINGS:
        p = PIECES_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_city/ogv2_urban_std_blds/{bid}"))
    for bid, w, h, *_r in LEGACY_REPLACE_BUILDINGS:
        p = PIECES_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_city/ogv2_urban_std_legacy_replace/{bid}"))
    for pid, gk, _mode, _ucls, w, h, *_r in URBAN_PROPS:
        p = PIECES_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_urban_std_props/{pid}"))
    for gid, w, h, *_r in KR_GROUND_TILES:
        p = PIECES_DIR / f"{gid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{gid}: {im.size}"
        assert_no_pure_black(im, gid)
        out.append((p, "terrain", f"modern_city/ogv2_urban_std_ground/{gid}"))
    assert len(out) == 38, len(out)
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Urban Standard 38 sprites: 12 legacy replacements + 4 new KR buildings + 8 vehicles + 6 trees + 8 KR cool-stone ground tiles).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[str], list[tuple[str, str]], dict[Path, Image.Image]]:
    opened_urban: list[str] = []
    opened_phase1: list[str] = []
    blocked: list[tuple[str, str]] = []
    gated_images: dict[Path, Image.Image] = {}
    for p, gk, lbl in all_manifest_entries():
        im = Image.open(p).convert("RGBA")
        im.load()
        why = OG.refusal(im, kind=gk, context="bundle")
        if why is None:
            opened_urban.append(lbl)
            gated_images[p] = im
        else:
            blocked.append((lbl, why))
    # Also verify the 6 restored Phase 1 originals open cleanly under Phase 1 waiver (owner-ogv2-kr120-2026-11-28)
    for bid, w, h, *_r in RESTORE_PHASE1_BUILDINGS:
        p = P1_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        im.load()
        assert im.size == (w * T, h * T), f"phase1 {bid}: {im.size}"
        why = OG.refusal(im, kind="structure", context="bundle")
        if why is None:
            opened_phase1.append(f"phase1/{bid}")
            gated_images[p] = im
        else:
            blocked.append((f"phase1/{bid}", why))
    return opened_urban, opened_phase1, blocked, gated_images


def bake(dry: bool = False) -> None:
    opened_urban, opened_phase1, blocked, gated_images = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked[:15]))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    p2_own = json.loads(P2_OWN_PATH.read_text(encoding="utf-8")) if P2_OWN_PATH.exists() else {"version": 1, "cells": {}}
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    # Drop obsolete ogv2kr:bld:mc-bld-kr-{sangga3-A,officetel-A,laundry,guardhouse,toilet,lotto} duplicates from own
    # if they matched p2_own, while keeping them valid across maps.
    tid_owner: dict[int, str] = {}
    key_tid: dict[str, int] = {}
    for map_label, cell_map in (("own", own.get("cells", {})), ("p2_own", p2_own.get("cells", {})), ("pins", pins.get("cells", {}))):
        for pk, tid_val in cell_map.items():
            tid_i = int(tid_val)
            prev_tid = key_tid.get(pk)
            if prev_tid is not None and prev_tid != tid_i:
                raise SystemExit(f"Conflicting tile ID for key {pk!r} in {map_label}: {tid_i} != {prev_tid}")
            key_tid[pk] = tid_i
            prev_key = tid_owner.get(tid_i)
            if prev_key is not None and prev_key != pk:
                raise SystemExit(f"Tile ID {tid_i} is owned by multiple keys ({prev_key!r} vs {pk!r} in {map_label})")
            tid_owner[tid_i] = pk

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max(
        [count0]
        + [v + 1 for v in own["cells"].values()]
        + [v + 1 for v in p2_own["cells"].values()]
        + [v + 1 for v in pins["cells"].values()]
    )

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    mine: dict[int, tuple[Image.Image, dict, str, dict | None]] = {}
    new_kits: list[dict] = []
    existing_kits_by_id = {k["id"]: k for k in ts.get("structureKits", [])}

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
        elif pin_key in p2_own["cells"]:
            tid = p2_own["cells"][pin_key]
            own["cells"][pin_key] = tid
        elif pin_key in pins["cells"]:
            tid = pins["cells"][pin_key]
            own["cells"][pin_key] = tid
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
            pins["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    # 0) Restore 6 Phase 1 Korean Buildings + Bake 4 New Korean Buildings
    for src_dir, bld_list, batch_tag in (
        (P1_DIR, RESTORE_PHASE1_BUILDINGS, "owner-ogv2-kr120-2026-11-28"),
        (PIECES_DIR, NEW_BUILDINGS, WAIVER_BATCH_ID),
    ):
        for bid, w, h, tier, prog, door_dx, door_w, roof_empty, ko, desc in bld_list:
            assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
            im = gated_images[src_dir / f"{bid}.png"]
            krows = []
            for ry in range(h):
                ups = []
                for rx in range(w):
                    pin_key = f"ogv2kr:bld:{bid}:{rx},{ry}"
                    cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                    if not cell.getbbox():
                        old_tid = p2_own["cells"].get(pin_key) or own["cells"].get(pin_key)
                        if old_tid is not None:
                            mine[old_tid] = (Image.new("RGBA", (T, T), (0, 0, 0, 0)), PASS, "lower", None)
                        ups.append(-1)
                        continue
                    tid = alloc_slot(
                        pin_key,
                        cell,
                        SOLID,
                        "upper",
                        {
                            "label": f"{ko} ({rx},{ry})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {batch_tag})",
                            "role": "building",
                            "passage": "solid",
                            "defaultLayer": "upper",
                            "tags": ["modern-city", "building", "country:kr", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    ups.append(tid)
                krows.append({"tiles": [-1] * w, "upperTiles": ups})

            tags = ["modern-city", "building", "country:kr", f"tier:{tier}", ko]
            if prog:
                tags.append(f"program:{prog}")
            if roof_empty:
                tags.append("roof:empty")

            ai_obj: dict = {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({batch_tag}).",
                "placementRules": "땅(보도) 위 위층. 키트 아래 한 줄이 문 앞 접근 칸(보도)이어야 한다.",
                "tags": tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
            }
            parts = []
            if prog:
                ai_obj["access"] = [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)]
                parts.append({
                    "id": "door",
                    "kind": "entrance",
                    "dx": door_dx,
                    "dy": h - 1,
                    "w": door_w,
                    "h": 1,
                    "note": "문 칸(그림) — 문 칸 자체는 막힘, 바로 아래 보도 칸이 문 앞 접근 칸",
                })
            if roof_empty:
                ai_obj["roofFace"] = {"dx": 0, "dy": 1, "w": w, "h": 1, "empty": True}

            kit_obj: dict = {
                "id": bid,
                "kind": "section",
                "name": ko,
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": ai_obj,
            }
            if parts:
                kit_obj["parts"] = parts
            new_kits.append(kit_obj)

    # 1.5) 12 Carbon Medium Replacements for Flat Signless Legacy Buildings
    # Allocate fresh `ogv2kr:legacybld:<bid>:<rx>,<ry>` tile slots so existing shared tiles (629..2917) stay untouched!
    for bid, w, h, door_dx, door_w, pack_ko, desc in LEGACY_REPLACE_BUILDINGS:
        orig_kit = existing_kits_by_id[bid]
        orig_name = orig_kit["name"]
        im = gated_images[PIECES_DIR / f"{bid}.png"]
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                pin_key = f"ogv2kr:legacybld:{bid}:{rx},{ry}"
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    old_tid = own["cells"].get(pin_key)
                    if old_tid is not None:
                        mine[old_tid] = (Image.new("RGBA", (T, T), (0, 0, 0, 0)), PASS, "lower", None)
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    pin_key,
                    cell,
                    SOLID,
                    "upper",
                    {
                        "label": f"{orig_name} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "solid",
                        "defaultLayer": "upper",
                        "tags": ["modern-city", "building", pack_ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        orig_ai = dict(orig_kit.get("ai") or {})
        orig_ai["description"] = f"{pack_ko} ({orig_name}) {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID})."
        orig_ai["access"] = [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)]
        updated_legacy = dict(orig_kit)
        updated_legacy["rows"] = krows
        updated_legacy["ai"] = orig_ai
        updated_legacy["parts"] = [{
            "id": "door",
            "kind": "entrance",
            "dx": door_dx,
            "dy": h - 1,
            "w": door_w,
            "h": 1,
            "note": "문 칸(그림) — 문 칸 자체는 막힘, 바로 아래(키트 바깥 한 줄 아래) 보도 칸이 문 앞 접근 칸",
        }]
        new_kits.append(updated_legacy)

    # 2) 8 Standardized Vehicles + 6 Keyaki-Standard Street Trees
    for pid, _gk, mode, _ucls, w, h, xtags, ko, desc in URBAN_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = gated_images[PIECES_DIR / f"{pid}.png"]
        krows = []
        for ry in range(h):
            lows = []
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    lows.append(-1)
                    ups.append(-1)
                    continue
                if mode == "solid_all":
                    p_obj, prio, layer_home = SOLID, "upper", "upper"
                else:
                    is_solid = ry == h - 1
                    p_obj, prio, layer_home = (SOLID if is_solid else PASS), "upper", "upper"

                solid_flag = not all(p_obj.values())
                tid = alloc_slot(
                    f"ogv2kr:prop:{pid}:{rx},{ry}",
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid_flag else "passable",
                        "defaultLayer": layer_home,
                        "tags": ["modern-city", "prop", "country:kr", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                lows.append(-1)
                ups.append(tid)
            krows.append({"tiles": lows, "upperTiles": ups})

        new_kits.append({
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "보도·골목·차도 위 배치.",
                "tags": ["modern-city", "prop", "country:kr", *xtags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    # 3) 8 Korean Urban Cool-Granite & Block Ground Tiles (lower-layer repeatable patterns)
    for gid, w, h, ko, desc in KR_GROUND_TILES:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = gated_images[PIECES_DIR / f"{gid}.png"]
        krows = []
        for ry in range(h):
            lows = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                assert cell.getbbox(), f"{gid} ({rx},{ry}): empty ground cell"
                tid = alloc_slot(
                    f"ogv2kr:ground:{gid}:{rx},{ry}",
                    cell,
                    PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "terrain",
                        "passage": "passable",
                        "defaultLayer": "lower",
                        "tags": ["modern-city", "ground", "walk", "country:kr", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                        "layerBacking": "none",
                    },
                )
                lows.append(tid)
            krows.append({"tiles": lows, "upperTiles": [-1] * w})

        new_kits.append({
            "id": gid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 아래층 반복 바닥 칸, 걷는다(차선 아님). 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "보도·광장·시장 통로 아래층에 가로·세로 반복 배치.",
                "tags": ["modern-city", "terrain", "ground", "country:kr", ko],
                "role": "terrain",
                "repeatability": "repeat",
                "layerHome": "lower",
                "themes": ["현대 도시", "한국 도시"],
                "origin": "ai",
                "confidence": "high",
            },
        })

    by_new = {k["id"]: k for k in new_kits}
    updated_kits: list[dict] = []
    seen_ids: set[str] = set()
    for k in ts.get("structureKits", []):
        kid = k.get("id")
        if kid in by_new:
            updated_kits.append(by_new[kid])
            seen_ids.add(kid)
        else:
            updated_kits.append(k)
    for k in new_kits:
        if k["id"] not in seen_ids:
            updated_kits.append(k)
            seen_ids.add(k["id"])

    existing_names = {k.get("name") for k in ts.get("structureKits", []) if k.get("id") not in by_new}
    seen_new_names: set[str] = set()
    for k in new_kits:
        nm = k.get("name", "")
        assert nm not in existing_names, f"Collides with existing modern_city kit name: {nm} ({k.get('id')})"
        assert nm not in seen_new_names, f"Duplicate new kit name: {nm} ({k.get('id')})"
        seen_new_names.add(nm)

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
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
    assert not changed, f"Unowned existing tiles mutated: {changed[:10]}"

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
    ts["structureKits"] = updated_kits

    report = {
        "gate": {
            "bundle_open": len(opened_urban) + len(opened_phase1),
            "phase1_restored_open": len(opened_phase1),
            "owner_waiver": {
                "batch": WAIVER_BATCH_ID,
                "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
                "count": len(opened_urban),
            },
        },
        "tiles_before": count0,
        "tiles_after": count,
        "tiles_added_or_updated": len(mine),
        "sheet_size": list(out_sheet.size),
        "phase1_kr_buildings_restored": len(RESTORE_PHASE1_BUILDINGS),
        "legacy_flat_buildings_replaced": len(LEGACY_REPLACE_BUILDINGS),
        "kr_buildings_added": len(NEW_BUILDINGS),
        "kr_vehicles_and_trees_added": len(URBAN_PROPS),
        "kr_ground_tiles_added": len(KR_GROUND_TILES),
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED URBAN STD 38 OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "pack":
        pack_batch()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        ou, op1, b, _ims = check_gate()
        print(f"open={len(ou) + len(op1)} (urban={len(ou)}, phase1={len(op1)}) blocked={len(b)}")
        if b:
            raise SystemExit(1)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
