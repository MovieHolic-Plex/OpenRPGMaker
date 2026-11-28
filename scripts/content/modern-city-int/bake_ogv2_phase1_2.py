#!/usr/bin/env python3
"""object-gen-v2 Phase 1 + Phase 2 (120 Korean Modern City Sprites) pack & bundle baker.

Includes:
  - Phase 1 (60 Korean residential, commercial, market, civic & landmark buildings)
  - Phase 2 (6 final Korean landmarks -> 59/59 100% Korean building types! +
             4 mc-roof-kr-* h=1 rooftop props +
             1 tree-grate lower tile +
             12 putDecal road/alley/sidewalk decals +
             3 overhead canopies/banners/lanterns +
             34 Korean street/alley/playground/recycle/parked-vehicle props = 60)

Usage:
  python3 scripts/content/modern-city-int/bake_ogv2_phase1_2.py pack_p2
  python3 scripts/content/modern-city-int/bake_ogv2_phase1_2.py manifest
  python3 scripts/content/modern-city-int/bake_ogv2_phase1_2.py gate
  python3 scripts/content/modern-city-int/bake_ogv2_phase1_2.py bake [--dry]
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
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-phase1"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402
from pack_phase1 import PHASE1_BUILDINGS  # noqa: E402

P1_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"
P2_BATCH = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete"
P2_DIR = P2_BATCH / "pieces"
P2_SPEC_PATH = P2_BATCH / "spec.json"
P2_DIST_DIR = P2_BATCH / "dist-pack"
MANIFEST_PATH = P2_BATCH / "waiver-manifest.json"
OWN_PATH = P2_BATCH / "baked.json"
REPORT_PATH = P2_BATCH / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-kr120-2026-11-28"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# Phase 2A: Final 6 Korean Buildings -> 59/59 (100%)
# (id, w, h, tier, program_or_none, door_dx, door_w, roof_empty, ko, desc)
PHASE2_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    ("mc-bld-kr-clocktower", 3, 7, "medium", None, 1, 1, False, "한국 캠퍼스·광장 적벽돌 시계탑",
     "청동 피라미드 지붕과 4면 조명 원형 시계, 화강석 기단을 갖춘 기념 시계탑."),
    ("mc-bld-kr-palacegate", 7, 7, "xlarge", None, 3, 1, False, "한국 전통 2층 우진각지붕 성문",
     "잡상 마루와 단청 처마 2층 문루, 중앙 홍예문 석축을 갖춘 전통 도성 대문."),
    ("mc-bld-kr-bridgepylon", 4, 8, "large", None, 1, 2, False, "한국 한강 사장교 주탑 조형물",
     "항공장애등 상부 가로보와 은빛 사장교 케이블이 부채꼴로 뻗은 대교 콘크리트 주탑."),
    ("mc-bld-kr-ballpark", 8, 8, "xlarge", "mc_auditorium", 3, 2, False, "한국 프로야구 야구장 정문 스타디움",
     "대형 캔틸레버 지붕과 조명탑 2기, 야구공 엠블럼 야구장 현판·회전식 중앙 게이트를 갖춘 구장."),
    ("mc-bld-kr-broadcast", 7, 10, "xlarge", "mc_tv_studio", 3, 1, False, "한국 송신철탑 종합방송국 본관",
     "옥상 적백 송신탑·위성 안테나 2기와 초대형 미디어 전광판, 방송국 현판을 갖춘 방송센터."),
    ("mc-bld-kr-convention", 8, 8, "xlarge", "mc_auditorium", 3, 2, False, "한국 물결유리 전시컨벤션센터",
     "은빛 스페이스프레임 곡면 천창 지붕과 다이아몬드 유리 커튼월, 전시장 현판을 갖춘 컨벤션홀."),
]

# Phase 2B: 4 Rooftop props (mc-roof-kr-*, strictly h=1!)
# (id, gate_kind, w, h, ko, desc)
PHASE2_ROOF_PROPS = [
    ("mc-roof-kr-garden", "organic", 2, 1, "한국 옥상 텃밭 상자화단",
     "목재 플랜터와 스티로폼 상자에 고추·상추·토마토를 기르는 옥상 텃밭 세트."),
    ("mc-roof-kr-jangdok", "low_furniture", 2, 1, "한국 옥상 옹기 장독대",
     "화강석 받침돌 위에 윤기 나는 갈색 전통 옹기 장독 3개가 나란히 놓인 장독대."),
    ("mc-roof-kr-laundry-line", "low_furniture", 3, 1, "한국 옥상 접이식 빨래건조대",
     "흰 셔츠와 하늘색·분홍 수건이 널린 스테인리스 접이식 옥상 빨래건조대."),
    ("mc-roof-kr-solar-rack", "low_furniture", 2, 1, "한국 옥상 주택용 태양광 발전판",
     "은색 알루미늄 거치대 위 남청색 태양광 셀 모듈 2매가 설치된 옥상 발전 설비."),
]

# Phase 2C: 50 Korean Street Props, Decals, Overheads & Parked Vehicles
# mode:
#   "lower_tile" -> rows[0].tiles[0] (mc-prop-kr-tree-grate)
#   "decal"      -> upperTiles with PASS + priority="lower" (putDecal road/walk overlays)
#   "overhead"   -> upperTiles with PASS + priority="upper" on ALL rows (market-awning, hang banners/lanterns)
#   "arch3x3"    -> row 0..1 PASS "upper", row 2 SOLID "upper" where non-empty (market-gate transparent middle (1,2)!)
#   "solid_all"  -> SOLID "upper" on all non-empty cells (underpass, parked vehicles)
#   "prop"       -> bottom row SOLID "upper", upper rows PASS "upper"
# (id, gate_kind, mode, w, h, extra_tags, ko, desc)
PHASE2_PROPS: list[tuple[str, str, str, int, int, list[str], str, str]] = [
    # Gates, Totems, Railings & Poles
    ("mc-prop-kr-market-gate", "structure", "arch3x3", 3, 3, ["max:2"],
     "한국 전통시장 기와 아치 입구간판", "기둥 사이로 걸어 지나가는 전통시장 현판과 청사초롱 아치 입구문."),
    ("mc-prop-kr-underpass", "structure", "solid_all", 3, 3, ["max:2"],
     "한국 대로변 유리캐노피 지하보도 입구", "곡면 유리 지붕과 지하보도 현판, 남쪽 내리막 계단을 갖춘 지하보도 입구."),
    ("mc-prop-kr-exit-1", "tall_furniture", "prop", 1, 2, ["max:1"],
     "한국 지하철 1번 출구 안내기둥", "노란 숫자 1 배지와 노선 엠블럼이 새겨진 지하철 1번 출구 폴사인."),
    ("mc-prop-kr-exit-2", "tall_furniture", "prop", 1, 2, ["max:1"],
     "한국 지하철 2번 출구 안내기둥", "노란 숫자 2 배지와 노선 엠블럼이 새겨진 지하철 2번 출구 폴사인."),
    ("mc-prop-kr-exit-3", "tall_furniture", "prop", 1, 2, ["max:1"],
     "한국 지하철 3번 출구 안내기둥", "노란 숫자 3 배지와 노선 엠블럼이 새겨진 지하철 3번 출구 폴사인."),
    ("mc-prop-kr-exit-4", "tall_furniture", "prop", 1, 2, ["max:1"],
     "한국 지하철 4번 출구 안내기둥", "노란 숫자 4 배지와 노선 엠블럼이 새겨진 지하철 4번 출구 폴사인."),
    ("mc-prop-kr-guardrail", "low_furniture", "prop", 1, 1, ["max:99"],
     "한국 차도변 무단횡단 방지 안전난간", "반사띠와 사선 철재 격자를 갖춘 한국형 보도 안전 가드레일."),
    ("mc-prop-kr-river-rail", "low_furniture", "prop", 1, 1, ["max:99"],
     "한국 천변 산책로 원목·와이어 난간", "따뜻한 원목 상부 손잡이와 와이어 케이블로 이어지는 천변 데크 난간."),
    ("mc-prop-kr-lamp-flags", "tall_furniture", "prop", 1, 3, ["max:12"],
     "한국 대로변 축제 배너기 가로등", "쌍등 헤드 아래 붉고 푸른 문화축제 세로 배너기가 걸린 가로등."),
    ("mc-prop-kr-sign-cafe", "low_furniture", "prop", 1, 2, ["max:4"],
     "한국 보도 원목 커피메뉴 입간판", "아이스 커피 일러스트와 메뉴가 적힌 원목 입간판."),
    ("mc-prop-kr-sign-conv", "low_furniture", "prop", 1, 2, ["max:4"],
     "한국 편의점 원플러스원 행사 입간판", "물통 받침 위에 세워진 편의점 행사 라이트박스 입간판."),
    ("mc-prop-kr-sign-pharm", "low_furniture", "prop", 1, 2, ["max:4"],
     "한국 약국 녹십자 조명 입간판", "초록 십자가와 약 글자가 밝게 켜진 약국 세로 입간판."),
    ("mc-prop-kr-sign-food", "low_furniture", "prop", 1, 2, ["max:4"],
     "한국 식당 뚝배기 메뉴 조명 입간판", "김 나는 국밥 그릇 그림이 들어간 붉은 식당 라이트박스 입간판."),
    ("mc-prop-kr-pole-trans", "tall_furniture", "prop", 1, 4, ["slot:pole", "set:common", "max:8"],
     "한국 주상변압기 콘크리트 전신주", "원통형 주상변압기와 통신 단자함, 노란 흑황 안전띠를 갖춘 한국 전봇대."),

    # Lower tile + 12 putDecal overlays
    ("mc-prop-kr-tree-grate", "flat", "lower_tile", 1, 1, ["max:99"],
     "한국 보도 주철 가로수 보호판", "화강석 보도블록 테두리 안 방사형 주철 격자가 깔린 가로수 뿌리 보호판."),
    ("mc-prop-kr-speed-bump", "flat", "decal", 2, 2, ["max:16"],
     "한국 이면도로 황백 사선 과속방지턱", "노란색과 흰색 사선 도색이 교차하는 고무·아스팔트 과속방지턱."),
    ("mc-prop-kr-road-slow", "flat", "decal", 2, 2, ["max:16"],
     "한국 도로 마름모 30 서행 노면표시", "이면도로 차선에 칠해진 마름모 예고 표지와 30 속도제한 노면표시."),
    ("mc-prop-kr-road-school", "flat", "decal", 3, 2, ["max:6"],
     "한국 어린이보호구역 적색 미끄럼방지 노면표시", "붉은 미끄럼방지 포장 위 30 원형 표지와 보호 문구가 칠해진 스쿨존 노면."),
    ("mc-prop-kr-bus-bay", "flat", "decal", 3, 1, ["max:8"],
     "한국 대로변 적백 버스정차구역 노면표시", "적황색 테두리와 흰색 버스 글자가 도색된 시내버스 정차 노면표시."),
    ("mc-prop-kr-fire-lane", "flat", "decal", 3, 1, ["max:6"],
     "한국 골목길 소방차전용 주정차금지 노면표시", "적황색 복선 테두리 안에 소방차 문구가 선명한 소방통로 확보 노면표시."),
    ("mc-prop-kr-floor-signal", "flat", "decal", 2, 1, ["max:16"],
     "한국 횡단보도 연석 바닥형 녹색 보행신호등", "점자블록 가장자리에 매립된 에메랄드 발광 바닥형 보행신호등."),
    ("mc-prop-kr-drain-grate", "flat", "decal", 1, 1, ["max:32"],
     "한국 도로변 아연도금 빗물받이 그레이팅", "연석 가장자리에 설치된 강철 격자형 우수 빗물받이 덮개."),
    ("mc-prop-kr-manhole-kr", "flat", "decal", 1, 1, ["max:32"],
     "한국 원형 주철 상하수도 맨홀 뚜껑", "동심원 요철 무늬와 중앙 태극 문양이 주조된 원형 맨홀 뚜껑."),
    ("mc-prop-kr-stain-oil", "flat", "decal", 1, 1, ["max:24"],
     "한국 아스팔트 노면 생활 기름얼룩", "골목과 주차장 바닥에 자연스럽게 스며든 짙은 아스팔트 유막 흔적."),
    ("mc-prop-kr-crack-patch", "flat", "decal", 1, 1, ["max:24"],
     "한국 아스팔트 타르 보수 균열자국", "갈라진 도로 틈을 검은 아스팔트 실란트로 메운 노면 보수 흔적."),
    ("mc-prop-kr-leaf-litter", "flat", "decal", 1, 1, ["max:24"],
     "한국 보도 노란 은행잎 낙엽 더미", "보도와 골목 귀퉁이에 바람에 모여 쌓인 노란 은행잎과 단풍잎."),
    ("mc-prop-kr-bay-side", "flat", "decal", 1, 2, ["max:24"],
     "한국 이면도로 노상주차 흰색 구획선", "길가 평행주차 칸 사이를 나누는 흰색 티자형 주차 구획선."),

    # Overhead Canopies & Alley Hangings + Market Stalls
    ("mc-prop-kr-market-awning", "structure", "overhead", 3, 1, ["slot:awning", "set:market", "max:16"],
     "한국 재래시장 청백 줄무늬 점포 차양막", "시장 가게 처마 앞으로 뻗어 비와 햇볕을 가리는 줄무늬 천막 차양."),
    ("mc-prop-kr-banner-hang", "wall_mounted", "overhead", 4, 1, ["slot:hang", "set:sangga", "max:4"],
     "한국 골목 가로지르는 시장축제 현수막", "양쪽 건물 사이에 줄로 매달린 전통시장 축제 홍보 현수막."),
    ("mc-prop-kr-lantern-string", "wall_mounted", "overhead", 3, 1, ["slot:hang", "set:market", "max:6"],
     "한국 골목 머리위 청사초롱·전구 줄장식", "붉고 푸른 청사초롱과 노란 알전구가 골목 위를 수놓는 줄등."),
    ("mc-prop-kr-pojangmacha-tent", "low_furniture", "prop", 3, 2, ["slot:stall", "set:sangga", "max:2"],
     "한국 밤거리 주황 천막 포장마차", "주황 타포린 천막과 투명 비닐창 너머 우동·떡볶이 조리대와 빨간 스툴이 놓인 포장마차."),
    ("mc-prop-kr-fruit-truck-stall", "low_furniture", "prop", 3, 2, ["slot:stall", "set:market", "max:3"],
     "한국 전통시장 파라솔 청과물 평대 매대", "수박·감귤·사과·배 상자가 풍성하게 쌓인 시장 과일 목재 평대."),

    # 6 Parked Korean Vehicles (sets chosen so apt-complex seed 7 PRNG stays 100% invariant!)
    ("mc-prop-kr-porter-blue-r", "structure", "solid_all", 5, 2, ["slot:parked", "set:sangga", "max:3"],
     "한국 1톤 파란 용달 화물트럭(오른쪽 향함)", "녹색 방수 갑바와 택배 박스를 적재한 한국형 1톤 파란 소형 화물트럭."),
    ("mc-prop-kr-hagwon-van-r", "structure", "solid_all", 5, 2, ["slot:parked", "set:campus", "max:3"],
     "한국 노란 어린이 학원 통학승합차(오른쪽 향함)", "지붕 경광등과 미래 한글 로고가 칠해진 노란 학원 셔틀 승합차."),
    ("mc-prop-kr-maeul-bus-r", "structure", "solid_all", 5, 2, ["slot:parked", "set:station", "max:2"],
     "한국 초록 동네 마을버스(오른쪽 향함)", "초록·흰색 도색과 천장 에어컨, 행선지 전광판을 갖춘 한국 마을버스."),
    ("mc-prop-kr-parcel-truck-l", "structure", "solid_all", 5, 2, ["slot:parked", "set:office", "max:3"],
     "한국 택배 고상형 탑차(왼쪽 향함)", "흰색·남색·주황 물류 사선 도색과 후면 셔터를 갖춘 택배 전용 탑차."),
    ("mc-prop-kr-porter-nose", "structure", "solid_all", 2, 3, ["slot:parkedNose", "set:market", "max:3"],
     "한국 주차된 1톤 파란 화물트럭(정면)", "녹색 적재함 방수포와 흰 번호판이 보이는 전면 주차 1톤 파란 트럭."),
    ("mc-prop-kr-suv-white-nose", "structure", "solid_all", 2, 3, ["slot:parkedNose", "set:sangga", "max:4"],
     "한국 주차된 흰색 패밀리 승합차(정면)", "파노라마 선루프와 루프랙, 주간주행등이 선명한 흰색 중형 스포츠유틸리티차."),

    # Playground, Recycling, Construction & Alley/Campus/River Flavor Props
    ("mc-prop-kr-play-jungle-slide", "structure", "prop", 3, 3, ["slot:kr-play", "set:common", "max:2"],
     "한국 단지 어린이 놀이터 조합놀이대", "주황 지붕 오두막과 노란 미끄럼틀, 등반 사다리가 결합된 어린이 조합놀이대."),
    ("mc-prop-kr-play-seesaw", "low_furniture", "prop", 2, 2, ["slot:kr-play", "set:common", "max:2"],
     "한국 놀이터 시소 & 오리 흔들말", "원색 스프링 시소와 노란 오리 흔들놀이기구 세트."),
    ("mc-prop-kr-play-gym-equipment", "low_furniture", "prop", 2, 2, ["slot:kr-play", "set:common", "max:2"],
     "한국 동네 공원 하늘걷기·허리돌리기 운동기구", "파란색과 노란색 철제 프레임의 한국형 야외 생활체육 운동기구."),
    ("mc-prop-kr-recycle-shed", "structure", "prop", 3, 2, ["slot:kr-recycle", "set:common", "max:2"],
     "한국 아파트 지붕형 4구 분리수거장 부스", "초록 폴리카보네이트 차양 아래 캔·플라스틱·유리·비닐 마대가 나란히 선 분리수거대."),
    ("mc-prop-kr-foodwaste-machine", "low_furniture", "prop", 1, 2, ["slot:kr-recycle", "set:common", "max:4"],
     "한국 카드인식 음식물쓰레기 종량기", "교통카드 단말기와 노란 투입구 뚜껑을 갖춘 스마트 음식물쓰레기 수거함."),
    ("mc-prop-kr-site-pipes-cement", "low_furniture", "prop", 2, 2, ["slot:kr-site", "set:common", "max:3"],
     "한국 공사장 파란천막 시멘트·배수관 자재", "파란 방수포를 덮은 시멘트 포대 파렛트와 주황·검정 주름 배수관 더미."),
    ("mc-prop-kr-kickboard-row", "low_furniture", "prop", 2, 2, ["slot:curb", "set:campus", "max:3"],
     "한국 보도 공유 전동킥보드 4대 거치열", "민트색과 노란색 공유 전동킥보드 4대가 나란히 세워진 보도 거치열."),
    ("mc-prop-kr-pocha-table-set", "low_furniture", "prop", 2, 2, ["slot:front", "set:sangga", "max:3"],
     "한국 상가 골목 원형 스텐 야장 테이블석", "초록 병과 안주 접시가 놓인 스테인리스 원형 탁자와 빨강·파랑 플라스틱 스툴 4개."),
    ("mc-prop-kr-ac-stack-wall", "tall_furniture", "prop", 1, 2, ["slot:kr-gap", "set:sangga", "max:6"],
     "한국 상가 뒷골목 2단 에어컨 실외기 앵글", "아연도금 철제 앵글에 위아래 2단으로 거치된 에어컨 실외기와 냉매 배관."),
    ("mc-prop-kr-lpg-twin-cage", "low_furniture", "prop", 1, 2, ["slot:alleyS", "set:sangga", "max:6"],
     "한국 식당 뒷골목 회색 프로판 가스통 2연속", "주황 압력조정기와 가스 계량기, 안전 사슬로 묶인 식당용 가스통 한 쌍."),
    ("mc-prop-kr-campus-banner-stand", "low_furniture", "prop", 2, 2, ["slot:plaza", "set:campus", "max:3"],
     "한국 대학가 동아리 대자보 게시판 & 이젤", "형형색색 동아리 포스터가 붙은 원목 게시판과 축제 홍보 이젤."),
    ("mc-prop-kr-river-pergola-bench", "structure", "prop", 3, 2, ["slot:river", "set:river", "max:3"],
     "한국 천변 산책로 원목 파고라 그늘벤치", "격자형 원목 해가림 파고라 지붕 아래 넓은 벤치가 놓인 천변 쉼터."),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def pack_phase2() -> None:
    assert len(PHASE2_BUILDINGS) + len(PHASE2_ROOF_PROPS) + len(PHASE2_PROPS) == 60
    items = []
    for bid, w, h, tier, prog, *_r, ko, desc in PHASE2_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), ko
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
    for rid, _gk, w, h, ko, desc in PHASE2_ROOF_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        items.append({
            "id": rid,
            "name": ko,
            "type": "prop",
            "place": "roof",
            "w": w,
            "h": h,
            "tags": ["country:kr", "옥상", "한국"],
            "words": [ko, rid],
            "description": desc,
        })
    for pid, _gk, mode, w, h, xtags, ko, desc in PHASE2_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        place = "decal" if mode in ("decal", "lower_tile") else ("roof" if mode == "overhead" else "prop")
        items.append({
            "id": pid,
            "name": ko,
            "type": "prop",
            "place": place,
            "w": w,
            "h": h,
            "tags": ["country:kr", "한국", *xtags],
            "words": [ko, pid],
            "description": desc,
        })
    spec = {
        "packId": "ogv2-phase2-kr-complete",
        "title": "한국 도시 완결 2차 60종 (랜드마크·옥상·노면표시·거리기물·한국차량)",
        "summary": "Carbon Medium 1-pass 3/4 Korean landmarks, rooftop props, road decals, subway totems & vehicles (60 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    P2_SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(P2_SPEC_PATH), "--out", str(P2_DIST_DIR), "--tiles-per-row", "20"],
        cwd=ROOT,
        check=True,
    )


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for bid, w, h, *_r in PHASE1_BUILDINGS:
        p = P1_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_city/ogv2_p1_blds/{bid}"))
    for bid, w, h, *_r in PHASE2_BUILDINGS:
        p = P2_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_city/ogv2_p2_blds/{bid}"))
    for rid, gk, w, h, *_r in PHASE2_ROOF_PROPS:
        p = P2_DIR / f"{rid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{rid}: {im.size}"
        assert_no_pure_black(im, rid)
        out.append((p, gk, f"modern_city/ogv2_p2_roofs/{rid}"))
    for pid, gk, _mode, w, h, *_r in PHASE2_PROPS:
        p = P2_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_p2_props/{pid}"))
    assert len(out) == 120, len(out)
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Phase 1+2 Korean City 120 sprites).",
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
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked[:15]))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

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

    # 1) All 66 Korean Buildings (60 Phase 1 + 6 Phase 2)
    all_blds = [(P1_DIR, *b) for b in PHASE1_BUILDINGS] + [(P2_DIR, *b) for b in PHASE2_BUILDINGS]
    for sdir, bid, w, h, tier, prog, door_dx, door_w, roof_empty, ko, desc in all_blds:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = Image.open(sdir / f"{bid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2kr:bld:{bid}:{rx},{ry}",
                    cell,
                    SOLID,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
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
            "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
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

    # 2) 4 Rooftop Props (mc-roof-kr-*, h=1)
    for rid, _gk, w, h, ko, desc in PHASE2_ROOF_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        assert h == 1, f"{rid}: h={h} != 1"
        im = Image.open(P2_DIR / f"{rid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2kr:roof:{rid}:{rx},{ry}",
                    cell,
                    PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "passable",
                        "defaultLayer": "upper",
                        "tags": ["modern-city", "prop", "country:kr", "옥상", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})
        new_kits.append({
            "id": rid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "빈 옥상 면(roofFace) 위 넷째 층.",
                "tags": ["modern-city", "prop", "country:kr", "옥상", ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
            },
        })

    # 3) 50 Korean Street Props, Decals, Overheads & Vehicles
    for pid, _gk, mode, w, h, xtags, ko, desc in PHASE2_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = Image.open(P2_DIR / f"{pid}.png").convert("RGBA")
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
                if mode == "lower_tile":
                    p_obj, prio, layer_home = PASS, "lower", "lower"
                elif mode == "decal":
                    p_obj, prio, layer_home = PASS, "lower", "upper"
                elif mode == "overhead":
                    p_obj, prio, layer_home = PASS, "upper", "upper"
                elif mode == "arch3x3":
                    is_solid = ry == h - 1
                    p_obj, prio, layer_home = (SOLID if is_solid else PASS), "upper", "upper"
                elif mode == "solid_all":
                    p_obj, prio, layer_home = SOLID, "upper", "upper"
                else:  # "prop"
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
                if mode == "lower_tile":
                    lows.append(tid)
                    ups.append(-1)
                else:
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
                "placementRules": "바닥 표시(위층 걸음 칸)" if mode == "decal" else "보도·골목·차도 위 배치.",
                "tags": ["modern-city", "prop", "country:kr", *xtags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower" if mode == "lower_tile" else "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    new_kit_ids = {k["id"] for k in new_kits}
    kept_kits = [k for k in ts.get("structureKits", []) if k.get("id") not in new_kit_ids]
    existing_names = {k.get("name") for k in kept_kits}
    seen_new_names = set()
    for k in new_kits:
        nm = k["name"]
        assert nm not in existing_names, f"Collides with existing modern_city kit name: {nm}"
        assert nm not in seen_new_names, f"Duplicate new kit name: {nm}"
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
    ts["structureKits"] = kept_kits + new_kits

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
        "kr_buildings_added": len(all_blds),
        "kr_roof_props_added": len(PHASE2_ROOF_PROPS),
        "kr_street_props_added": len(PHASE2_PROPS),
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
    print("BAKED KR 120 OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "pack_p2":
        pack_phase2()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        o, b = check_gate()
        print(f"open={len(o)} blocked={len(b)}")
        if b:
            raise SystemExit(1)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
