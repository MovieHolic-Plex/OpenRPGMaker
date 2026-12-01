#!/usr/bin/env python3
"""object-gen-v2 Wave 1 Korean Regional Cities Pack & Bundle Baker (30 Cool-Palette Sprites).

Includes:
  - 7 Provincial Town (읍내 · 군청 소재지) buildings + 4 props/bus + 1 cool cement sidewalk tile (12)
  - 7 Busan Harbor & Hillside (부산 항구 · 산복도로) buildings + 8 boats/harbor/hillside props + 3 quay/sea/wall tiles (18)

Usage:
  python3 scripts/content/ogv2-kr-regional-w1/bake_kr_regional_w1.py generate
  python3 scripts/content/ogv2-kr-regional-w1/bake_kr_regional_w1.py pack
  python3 scripts/content/ogv2-kr-regional-w1/bake_kr_regional_w1.py manifest
  python3 scripts/content/ogv2-kr-regional-w1/bake_kr_regional_w1.py gate
  python3 scripts/content/ogv2-kr-regional-w1/bake_kr_regional_w1.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-kr-regional-w1"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-kr-regional-w1-2026-11-30"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# (id, w, h, tier, program, door_dx, door_w, roof_empty, ko_name, desc)
NEW_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    # Provincial Town (읍내) 7 — 전용 한국 지역 실내 7종 연결
    ("mc-bld-kr-nonghyup", 6, 7, "medium", "mc_kr_nonghyup", 2, 2, False, "한국 읍내 한솔농협 하나로마트",
     "은백색 화강석 외벽과 청록·딥그린 한솔농협 간판, 청과 진열창과 파란 자동화코너를 갖춘 읍내 농협."),
    ("mc-bld-kr-seedshop", 4, 5, "small", "mc_kr_seedshop", 1, 2, False, "한국 읍내 풍년 종묘·농약사",
     "옥상 모종 선반과 청록 줄무늬 어닝, 비료 포대와 모종 상자가 놓인 단층 종묘농약 상가."),
    ("mc-bld-kr-dabang", 4, 6, "small", "mc_kr_dabang", 1, 2, False, "한국 읍내 2층 청솔다방 상가",
     "파란 물탱크 옥상과 차분한 슬레이트 벽돌 외벽, 남색 청솔다방 간판과 커튼 창을 갖춘 2층 다방."),
    ("mc-bld-kr-gukbap", 4, 5, "small", "mc_kr_gukbap", 1, 2, False, "한국 터미널 앞 장터국밥 식당",
     "청회색 기와 지붕과 스테인리스 환기구, 가마솥 김이 비치는 창과 장터국밥 간판 단층 식당."),
    ("mc-bld-kr-yeogwan", 5, 7, "medium", "mc_kr_yeogwan", 2, 1, False, "한국 역전 3층 대성여관",
     "파란 물탱크 옥상과 담청색 모자이크 타일 외벽, 세로 돌출 사인과 코발트색 대성여관 간판 숙박건물."),
    ("mc-bld-kr-guncheong", 7, 8, "large", "mc_kr_guncheong", 2, 3, False, "한국 지방 버들군청 본관 청사",
     "태양광 패널·태극기 게양대 옥상과 은백색 포천석 열주 외벽, 남색 버들군청 간판을 갖춘 군청 청사."),
    ("mc-bld-kr-barber", 4, 5, "small", "mc_kr_barber", 1, 2, False, "한국 읍내 현대이발관 상가",
     "백색·담청색 타일 외벽과 코발트 현대이발 간판, 좌우 삼색 원통 회전등이 도는 읍내 이용원."),
    # Busan Harbor & Hillside (부산 항구 · 산복도로) 7 — 전용 한국 지역 실내 6종 연결
    ("mc-bld-kr-fishmarket", 7, 7, "large", "mc_kr_fishmarket", 2, 3, False, "한국 항구 갈매기지붕 남항수산시장",
     "갈매기 물결형 파란 금속 지붕과 대형 코발트 수산시장 간판, 푸른 활어 수조가 늘어선 항구 수산시장."),
    ("mc-bld-kr-hoehouse", 5, 7, "medium", "mc_kr_hoehouse", 2, 1, False, "한국 해안 3층 부산활어횟집",
     "쿨화이트 타일 외벽과 오션뷰 통유리 홀, 1층 대형 파란 활어 수족관과 활어횟집 간판을 갖춘 횟집."),
    ("mc-bld-kr-driedfish", 4, 5, "small", "mc_kr_driedfish", 1, 2, False, "한국 부두 남포건어물·어구 상회",
     "옥상 오징어 건조망과 남색 건어물점 간판, 마른 오징어 다발과 멸치 상자가 진열된 부두 상점."),
    ("mc-bld-kr-oceancafe", 5, 6, "small", "mc_kr_oceancafe", 2, 1, False, "한국 해변 루프탑 바다카페",
     "파란 파라솔 루프탑 테라스와 마린블루·화이트 외벽, 통유리 오션뷰 창과 바다카페 간판 2층 카페."),
    ("mc-bld-kr-ferryterm", 7, 8, "xlarge", "mc_kr_ferryterm", 2, 3, False, "한국 항구 연안부두 여객터미널",
     "레이더 관제탑 옥상과 청회색 복층유리 커튼월, 남색 연안부두 간판과 대합실 출입구를 갖춘 해운 터미널."),
    ("mc-bld-kr-hillhouse-A", 4, 5, "small", "mc_kr_hillhouse", 1, 2, True, "한국 산복도로 하늘색 슬래브 단독주택",
     "파란 물탱크 방수 옥상과 파스텔 하늘색 외벽, 화강석 축대 기단과 파란 철제 대문을 갖춘 해안 언덕 주택."),
    ("mc-bld-kr-hillhouse-B", 4, 6, "small", "mc_kr_hillhouse", 1, 2, True, "한국 산복도로 민트 2층 외벽계단 주택",
     "외벽 철제 계단과 쿨화이트·민트 투톤 외벽, 화강석 기단을 갖춘 산복도로 2층 다세대 주택."),
]

# Special Compound Expansion Building (kept separate so pack_batch() emits existing 45 items at local tiles 0..652 first)
COMPOUND_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    ("mc-bld-kr-drivingschool", 6, 6, "medium", "mc_kr_drivingschool", 2, 2, False, "한국 한솔자동차운전전문학원 본관",
     "옥상 기능검정 관제 테라스와 남색 운전학원 간판, 시뮬레이터 실습창과 원서접수 출입문을 갖춘 2층 자동차운전전문학원."),
]

BASE_BUILDINGS = NEW_BUILDINGS
NEW_BUILDINGS = [*BASE_BUILDINGS, *COMPOUND_BUILDINGS]

# (id, gate_kind, mode, urban_class, w, h, extra_tags, ko_name, desc)
REGIONAL_PROPS: list[tuple[str, str, str, str | None, int, int, list[str], str, str]] = [
    ("mc-prop-kr-intercity-bus-r", "structure", "solid_all", "bus-side", 6, 2, ["slot:parked", "set:common", "max:2"],
     "한국 은색·코발트 시외직행 우등버스(오른쪽 향함)", "천장 냉방기 2기와 화물칸, 코발트·자주 띠 도색을 갖춘 6×2 시외직행 우등버스."),
    ("mc-prop-kr-oiljang-tent-a", "structure", "prop", None, 3, 2, ["slot:stall", "set:eupnae", "max:8"],
     "한국 읍내 오일장 파란 천막 채소 좌판", "파란·하얀 줄무늬 캐노피 천막 아래 배추·무·고무대야 매대가 놓인 3×2 오일장 좌판."),
    ("mc-prop-kr-oiljang-tent-b", "structure", "prop", None, 3, 2, ["slot:stall", "set:eupnae", "max:8"],
     "한국 읍내 오일장 청록 파라솔 수산·잡화 매대", "청록·남색 팔각 파라솔과 스테인리스 매대·보냉 아이스박스를 갖춘 3×2 장터 좌판."),
    ("mc-prop-kr-fertilizer-pallet", "structure", "solid_all", None, 2, 2, ["slot:front", "set:eupnae", "max:6"],
     "한국 농협 파란 비료·사료 포대 팔레트", "파란 플라스틱 팔레트 위에 청색·백색·민트 비료 포대를 3단 적재한 2×2 농자재 기물."),
    ("mc-prop-kr-fishing-boat-r", "structure", "solid_all", None, 5, 2, ["slot:harborBoat", "set:harbor", "max:6"],
     "한국 항구 정박 연안 소형 어선(오른쪽 향함)", "백색·코발트 선체와 조타실, 집어등 프레임과 구명부환을 갖춘 5×2 정박 소형 어선."),
    ("mc-prop-kr-trawler-l", "structure", "solid_all", None, 6, 2, ["slot:harborBoat", "set:harbor", "max:4"],
     "한국 항구 정박 중형 채낚기 어선(왼쪽 향함)", "남색·은백색 강선 선체와 레이더 브리지, 후미 크레인과 어상자를 실은 6×2 중형 어선."),
    ("mc-prop-kr-tetrapod-pair", "structure", "solid_all", None, 3, 2, ["slot:harborQuay", "set:harbor", "max:10"],
     "한국 해안 방파제 콘크리트 테트라포드 묶음", "파도를 막는 4발 원뿔형 콘크리트 소파블록 두 기가 맞물린 3×2 해안 방파제 기물."),
    ("mc-prop-kr-mooring-bitt", "structure", "solid_all", None, 2, 1, ["slot:harborQuay", "set:harbor", "max:12"],
     "한국 부두 주철 쌍기둥 계선주와 밧줄", "부두 안벽 가장자리에 박힌 검푸른 주철 쌍기둥 계선주와 파란 계류 밧줄 2×1 기물."),
    ("mc-prop-kr-fish-tank-blue", "structure", "solid_all", None, 2, 2, ["slot:front", "set:harbor", "max:8"],
     "한국 수산시장 파란 외부 활어 수족관", "산소 기포기가 달린 2단 파란 수조 안에 활어가 헤엄치는 2×2 횟집·수산시장 기물."),
    ("mc-prop-kr-icebox-stack", "structure", "solid_all", None, 2, 2, ["slot:alleyS", "set:harbor", "max:10"],
     "한국 수산시장 백색 스티로폼 어상자 더미", "파란 보냉 테이프로 밀봉한 흰색 스티로폼 수산물 아이스박스 3단 더미 2×2 기물."),
    ("mc-prop-kr-lighthouse-red", "structure", "prop", None, 2, 4, ["slot:harborQuay", "set:harbor", "max:1"],
     "한국 항구 방파제 빨간 원통 등대", "팔각 콘크리트 기단 위에 진홍색 원통 탑신과 백색 등롱실을 갖춘 2×4 방파제 등대."),
    ("mc-prop-kr-hill-railing", "structure", "solid_all", None, 2, 1, ["slot:hillEdge", "set:hillside", "max:40"],
     "한국 산복도로 청백색 강관 안전난간", "언덕 석축 옹벽 위를 따라 이어지는 파란·하얀 2단 철제 안전난간 2×1 기물."),
]

# VQA Fleet Expansion: 5 Side-Parked Korean Vehicles + 5 Nose/Rear Parked Korean Vehicles + 1 Overhead Utility Wire Span
# Kept separate from BASE_REGIONAL_PROPS so pack_batch() emits the original 30 items first (preserving local tile indices 0..542).
VQA_PROPS: list[tuple[str, str, str, str | None, int, int, list[str], str, str]] = [
    ("mc-prop-kr-ev-silver-r", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:common", "max:3"],
     "한국 은색 크로스오버 전기자동차(오른쪽 향함)", "파노라마 글라스 루프와 사선 캐릭터 라인, 픽셀 램프와 하늘색 전기차 번호판을 갖춘 4×2 차량."),
    ("mc-prop-kr-sedan-silver-l", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:common", "max:3"],
     "한국 은회색 중형 패스트백 승용차(왼쪽 향함)", "크롬 창틀 몰딩과 완만한 쿠페형 트렁크 라인, 터빈 알로이 휠을 갖춘 4×2 중형 세단."),
    ("mc-prop-kr-hatch-cobalt-r", "structure", "solid_all", "car-side", 4, 2, ["slot:parked", "set:common", "max:3"],
     "한국 코발트 투톤 경형 해치백(오른쪽 향함)", "쿨화이트 투톤 루프랙과 원형 주간주행등, 단정한 박스형 차체를 갖춘 4×2 한국형 경차."),
    ("mc-prop-kr-suv-white-r", "structure", "solid_all", "truck-side", 5, 2, ["slot:parked", "set:common", "max:3"],
     "한국 진주백색 대형 3열 승합차(오른쪽 향함)", "루프레일·파노라마 선루프와 각진 휠아치 클래딩, 수직형 주간주행등을 갖춘 5×2 대형 레저 차량."),
    ("mc-prop-kr-van-silver-l", "structure", "solid_all", "truck-side", 5, 2, ["slot:parked", "set:common", "max:2"],
     "한국 은색 모노볼륨 다목적 승합밴(왼쪽 향함)", "통유리 파노라마 창과 슬라이딩 도어 레일, 수평형 전면 램프와 수직 테일램프를 갖춘 5×2 승합밴."),
    ("mc-prop-kr-sedan-black-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:common", "max:3"],
     "한국 주차된 흑요석 대형 세단(정면)", "수평형 주간주행등과 오각 매트릭스 그릴, 선루프가 달린 2×3 정면 주차 대형 승용차."),
    ("mc-prop-kr-suv-navy-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:common", "max:3"],
     "한국 주차된 남색 중형 레저용 승합차(정면)", "은색 루프레일과 파노라마 선루프, 부메랑 주간주행등과 스키드 플레이트를 갖춘 2×3 정면 주차 차량."),
    ("mc-prop-kr-ev-silver-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:common", "max:3"],
     "한국 주차된 은색 전기 크로스오버(정면)", "픽셀 라이트 바와 하늘색 전기차 번호판, 클램셸 후드와 글라스 루프를 갖춘 2×3 정면 주차 전기차."),
    ("mc-prop-kr-hatch-mint-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:common", "max:3"],
     "한국 주차된 민트 투톤 경차(정면)", "흰색 루프 크로스바와 원형 링 헤드램프, 아담한 차체를 갖춘 2×3 정면 주차 경차."),
    ("mc-prop-kr-sedan-white-back", "structure", "solid_all", "car-nose", 2, 3, ["slot:parkedNose", "set:common", "max:3"],
     "한국 전면주차된 백색 중형 승용차(후면)", "열선 뒷유리와 수평형 적색 테일램프 바, 샤크핀 안테나와 듀얼 머플러가 보이는 2×3 전면주차 후면 차량."),
    ("mc-prop-kr-wire-span", "structure", "overhead", None, 4, 2, ["slot:wire", "set:common", "max:40"],
     "한국 전신주 가공 배전선·광케이블 연결 경간", "전신주 사이를 포물선으로 잇는 3상 고압 배전선과 광접속함·여장 코일 통신선 4×2 공중 가선(밑으로 통행)."),
]

# Special Compound Expansion Props (17 sprites: school campus 6 + terminal/academy/emergency vehicles 9 + platform/carwash 2)
COMPOUND_PROPS: list[tuple[str, str, str, str | None, int, int, list[str], str, str]] = [
    ("mc-prop-kr-school-gate", "structure", "prop", None, 4, 2, ["slot:school", "set:campus", "max:4"],
     "한국 학교 화강석 교문 기둥과 명패", "좌우 화강석 기둥과 학교 명패·등기구를 갖추고 가운데 2칸이 통행으로 열린 4×2 한국 학교 교문."),
    ("mc-prop-kr-school-wall", "structure", "prop", None, 2, 2, ["slot:school", "set:campus", "max:40"],
     "한국 학교 화강석 기단 투시형 주철 담장", "화강석 기단 위에 검푸른 주철 창살을 세워 교정 안쪽 운동장이 비치는 2×2 학교 담장."),
    ("mc-prop-kr-soccer-goal-l", "structure", "prop", None, 2, 3, ["slot:school", "set:campus", "max:4"],
     "한국 학교 운동장 백색 축구 골대(오른쪽 향함)", "운동장 서편에 놓여 오른쪽 필드를 바라보는 백색 강관 프레임·그물망 2×3 축구 골대."),
    ("mc-prop-kr-soccer-goal-r", "structure", "prop", None, 2, 3, ["slot:school", "set:campus", "max:4"],
     "한국 학교 운동장 백색 축구 골대(왼쪽 향함)", "운동장 동편에 놓여 왼쪽 필드를 바라보는 백색 강관 프레임·그물망 2×3 축구 골대."),
    ("mc-prop-kr-assembly-podium", "structure", "solid_all", None, 3, 2, ["slot:school", "set:campus", "max:3"],
     "한국 학교 화강석 구령대와 국기게양대", "3단 화강석 조회 단상과 연단, 우측 은색 국기게양대 태극기를 갖춘 3×2 학교 구령대."),
    ("mc-prop-kr-horizontal-bars", "structure", "prop", None, 3, 2, ["slot:school", "set:campus", "max:6"],
     "한국 학교 운동장 3단 높이별 철봉 체육기구", "청색 강관 지주 4개에 높낮이가 다른 3단 스테인리스 철봉을 건 3×2 운동장 체육시설."),
    ("mc-prop-kr-express-bus-l", "structure", "veh_3h", None, 6, 3, ["slot:terminalBus", "set:common", "max:4"],
     "한국 우등 고속버스(서향 3/4)", "넓은 3/4 루프 냉방기 2기·해치와 은백·진홍·남색 사선 도색을 갖춘 6×3 서향 우등 고속버스."),
    ("mc-prop-kr-city-bus-blue-r", "structure", "veh_3h", None, 5, 3, ["slot:terminalBus", "set:common", "max:4"],
     "한국 파란 간선 저상 시내버스(동향 3/4)", "3/4 루프 배터리 페어링과 코발트블루 저상 차체, 전·중 슬라이딩 도어를 갖춘 5×3 간선 시내버스."),
    ("mc-prop-kr-bus-nose-a", "structure", "solid_all", None, 3, 5, ["slot:terminalBusNose", "set:common", "max:6"],
     "한국 터미널 승강장 대기 우등고속버스(남향 정면)", "측면 6×3 버스와 통일된 3/4 루프·냉방기 2기·측면 창 비침과 전면 전광판을 갖춘 3×5 남향 정면 고속버스."),
    ("mc-prop-kr-bus-nose-b", "structure", "solid_all", None, 3, 5, ["slot:terminalBusNose", "set:common", "max:6"],
     "한국 터미널 승강장 대기 시외직행버스(남향 정면)", "측면 6×3 버스와 통일된 3/4 청록·코발트 루프와 냉방기 2기·행선 전광판을 갖춘 3×5 남향 정면 시외버스."),
    ("mc-prop-kr-edu-car-r", "structure", "solid_all", "car-side", 4, 2, ["slot:drivingCourse", "set:common", "max:6"],
     "한국 운전전문학원 기능교육 교습차(오른쪽 향함)", "쿨화이트·코발트 투톤 학원 도색과 지붕 노란 교육 표지등을 장착한 4×2 측면 기능교육 승용차."),
    ("mc-prop-kr-edu-car-nose", "structure", "solid_all", "car-nose", 2, 3, ["slot:drivingCourse", "set:common", "max:6"],
     "한국 운전전문학원 기능교육 교습차(정면)", "지붕 노란 교육 표지등과 전면 센서 범퍼를 갖춘 2×3 정면 기능교육 승용차."),
    ("mc-prop-kr-firetruck-r", "structure", "solid_all", "bus-side", 6, 2, ["slot:fireStation", "set:common", "max:2"],
     "한국 119 소방펌프차(오른쪽 향함)", "진홍 차체와 백색 119 마킹, 상부 복식사다리·방수포와 롤셔터 장비함을 갖춘 6×2 소방펌프차."),
    ("mc-prop-kr-ambulance-119-l", "structure", "solid_all", "truck-side", 5, 2, ["slot:fireStation", "set:common", "max:2"],
     "한국 119 특수구급차(왼쪽 향함)", "순백 하이루프 차체에 적·청 응급 반사띠와 경광등 바를 갖춘 5×2 119 구급차."),
    ("mc-prop-kr-patrol-car-r", "structure", "solid_all", "car-side", 4, 2, ["slot:policeStation", "set:common", "max:3"],
     "한국 경찰 112 순찰차(오른쪽 향함)", "백색·코발트블루 대각 경찰 리버리와 지붕 적·청 경광등 바를 갖춘 4×2 순찰차."),
    ("mc-prop-kr-bus-platform-canopy", "structure", "prop", None, 4, 2, ["slot:terminalBus", "set:common", "max:4"],
     "한국 버스터미널 승강장 캐노피와 홈 안내판", "청회색 철골 유리 지붕 아래 승강장 홈 번호판과 대기 벤치가 놓인 4×2 승강장 캐노피."),
    ("mc-prop-kr-carwash-tunnel", "structure", "solid_all", None, 4, 3, ["slot:gasStation", "set:common", "max:2"],
     "한국 주유소 자동 세차기 터널 부스", "코발트·백색 외장 게이트 안쪽에 파란 회전 세차 브러시 롤러가 보이는 4×3 자동세차 부스."),
    ("mc-prop-kr-express-bus-r", "structure", "veh_3h", None, 6, 3, ["slot:terminalBus", "set:common", "max:4"],
     "한국 우등 고속버스(동향 3/4)", "넓은 3/4 루프 냉방기 2기·해치와 은백·진홍·남색 사선 도색을 갖춘 6×3 동향 우등 고속버스."),
    ("mc-prop-kr-bus-back-a", "structure", "solid_all", None, 3, 5, ["slot:terminalBusNose", "set:common", "max:6"],
     "한국 터미널 승강장 대기 우등고속버스(북향 후면)", "통일된 3/4 루프와 후면 엔진 방열 루버·수직 제동등·복륜 타이어를 갖춘 3×5 북향 후면 고속버스."),
    ("mc-prop-kr-intercity-bus-3d-r", "structure", "veh_3h", None, 6, 3, ["slot:terminalBus", "set:common", "max:4"],
     "한국 시외직행버스(동향 3/4)", "넓은 3/4 청록·코발트 루프 냉방기 2기와 투톤 도색을 갖춘 6×3 동향 시외직행버스."),
    ("mc-prop-kr-intercity-bus-3d-l", "structure", "veh_3h", None, 6, 3, ["slot:terminalBus", "set:common", "max:4"],
     "한국 시외직행버스(서향 3/4)", "넓은 3/4 청록·코발트 루프 냉방기 2기와 투톤 도색을 갖춘 6×3 서향 시외직행버스."),
    ("mc-prop-kr-bus-back-b", "structure", "solid_all", None, 3, 5, ["slot:terminalBusNose", "set:common", "max:6"],
     "한국 터미널 승강장 대기 시외직행버스(북향 후면)", "통일된 3/4 청록·코발트 루프와 후면 방열 루버·수직 테일램프를 갖춘 3×5 북향 후면 시외버스."),
]

BASE_REGIONAL_PROPS = REGIONAL_PROPS
REGIONAL_PROPS = [*BASE_REGIONAL_PROPS, *VQA_PROPS, *COMPOUND_PROPS]

# (id, w, h, blocked, is_road, ko_name, desc)
BASE_REGIONAL_GROUND_TILES: list[tuple[str, int, int, bool, bool, str, str]] = [
    ("mc-prop-kr-pave-eupnae", 2, 2, False, False, "한국 읍내 담회색 줄눈 시멘트 보도블록",
     "담회색 장방형 시멘트 판석을 엇갈려 시공한 저대비 2×2 읍내 거리 보도 바닥."),
    ("mc-prop-kr-quay-stone", 2, 2, False, False, "한국 항구 부두 화강석·콘크리트 안벽 바닥",
     "염분에 강한 청회색 화강석·콘크리트 슬래브를 깐 저대비 2×2 항구 부두 바닥."),
    ("mc-prop-kr-sea-water", 2, 2, True, False, "한국 남항 짙은 코발트 바닷물 지형",
     "잔잔한 청색 물결이 일렁이는 저대비 2×2 항구 깊은 바닷물 아래층 지형(통행 막힘)."),
    ("mc-prop-kr-hill-wall", 2, 2, True, False, "한국 산복도로 화강석 메쌓기 옹벽 지형",
     "청회색 화강암 마름돌을 단정히 쌓아 올린 저대비 2×2 산복도로 단차 옹벽(통행 막힘)."),
]

VQA_ROAD_TILES: list[tuple[str, int, int, bool, bool, str, str]] = [
    ("mc-prop-kr-road-4lane", 2, 4, False, True, "한국 왕복 4차선 아스팔트 차도 단면",
     "백색 점선 차선 분리선과 황색 복선 중앙선이 도색된 왕복 4차선 아스팔트 간선 차도(2×4 반복)."),
    ("mc-prop-kr-road-6lane", 2, 6, False, True, "한국 왕복 6차선 아스팔트 대로 차도 단면",
     "편도 3차로 백색 점선 차선과 황색 복선 중앙선이 도색된 왕복 6차선 아스팔트 대로 차도(2×6 반복)."),
    ("mc-prop-kr-road-2lane-ew", 2, 2, False, True, "한국 동서향 2차선 아스팔트 차도 단면",
     "백색 점선 중앙 차선이 도색된 동서향 왕복 2차선 아스팔트 이면 차도(2×2 반복)."),
    ("mc-prop-kr-road-2lane-ns", 2, 2, False, True, "한국 남북향 2차선 아스팔트 차도 단면",
     "백색 점선 중앙 차선이 도색된 남북향 왕복 2차선 아스팔트 이면 차도(2×2 반복)."),
]

COMPOUND_GROUND_TILES: list[tuple[str, int, int, bool, bool, str, str]] = [
    ("mc-prop-kr-compound-asphalt", 2, 2, False, False, "한국 터미널·운전학원 구내 포장 마당 바닥",
     "차선이 없는 어두운 슬레이트 구내 포장면으로 버스터미널 박차장과 운전학원 코스에 까는 저대비 2×2 바닥."),
    ("mc-prop-kr-schoolyard-sand", 2, 2, False, False, "한국 학교 다져진 마사토 운동장 바닥",
     "화강풍화토 마사토를 평탄하게 다진 저대비 2×2 한국 학교 운동장 흙바닥."),
    ("mc-prop-kr-course-tpark", 6, 5, False, False, "한국 운전학원 장내기능 직각주차 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭을 보장한 백색 경계선과 연석·검정 감지선이 시공된 6×5 장내기능 직각주차 코스 바닥."),
    ("mc-prop-kr-course-scurve", 6, 4, False, False, "한국 운전학원 장내기능 굴절·곡선 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭을 보장한 곡선 유도 백색 라인과 연석 감지선이 시공된 6×4 장내기능 코스 바닥."),
    ("mc-prop-kr-course-corner-nw", 3, 3, False, False, "한국 운전학원 장내기능 북서 코너 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭으로 동쪽과 남쪽 코스를 매끄럽게 잇는 3×3 장내기능 북서 코너 바닥."),
    ("mc-prop-kr-course-corner-ne", 3, 3, False, False, "한국 운전학원 장내기능 북동 코너 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭으로 서쪽과 남쪽 코스를 매끄럽게 잇는 3×3 장내기능 북동 코너 바닥."),
    ("mc-prop-kr-course-corner-sw", 3, 3, False, False, "한국 운전학원 장내기능 남서 코너 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭으로 동쪽과 북쪽 코스를 매끄럽게 잇는 3×3 장내기능 남서 코너 바닥."),
    ("mc-prop-kr-course-corner-se", 3, 3, False, False, "한국 운전학원 장내기능 남동 코너 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭으로 서쪽과 북쪽 코스를 매끄럽게 잇는 3×3 장내기능 남동 코너 바닥."),
    ("mc-prop-kr-course-straight-h", 1, 3, False, False, "한국 운전학원 장내기능 가로 직선 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭과 백색 경계선·연석 감지선을 좌우로 연장하는 1×3 가로 직선 코스 바닥."),
    ("mc-prop-kr-course-straight-v", 3, 1, False, False, "한국 운전학원 장내기능 세로 직선 검정선 코스 바닥",
     "차선당 2칸(32화소) 폭과 백색 경계선·연석 감지선을 상하로 연장하는 3×1 세로 직선 코스 바닥."),
    ("mc-prop-kr-course-start-v", 3, 2, False, False, "한국 운전학원 장내기능 출발·종료 정지선 코스 바닥",
     "차선당 2칸(32화소) 폭 세로 차로에 출발·종료 정지선, 진행 화살표, 전자 채점 감지기를 갖춘 3×2 코스 바닥."),
]

REGIONAL_GROUND_TILES = [*BASE_REGIONAL_GROUND_TILES, *VQA_ROAD_TILES, *COMPOUND_GROUND_TILES]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def building_solid_cells(im: Image.Image, w: int, h: int) -> list[list[int]]:
    """Shared solid-cell footprint used identically by both pack_batch() and bake()."""
    return [
        [x, y]
        for y in range(h)
        for x in range(w)
        if im.crop((x * T, y * T, (x + 1) * T, (y + 1) * T)).getbbox()
    ]


def _prop_pack_entry(row: tuple[str, str, str, str | None, int, int, list[str], str, str]) -> dict:
    pid, _gk, mode, ucls, w, h, xtags, ko, desc = row
    assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
    im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
    if mode == "overhead":
        block = []
    elif mode == "veh_3h":
        block = [
            [x, y]
            for y in range(1, h)
            for x in range(w)
            if im.crop((x * T, y * T, (x + 1) * T, (y + 1) * T)).getbbox()
        ]
    elif mode == "solid_all":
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
    entry: dict = {
        "id": pid,
        "name": ko,
        "type": "prop",
        "place": "prop",
        "w": w,
        "h": h,
        "block": block,
        "tags": ["country:kr", "한국", *xtags],
        "words": [ko, pid],
        "description": desc,
    }
    if ucls:
        entry["urbanClass"] = ucls
    return entry


def _ground_pack_entry(row: tuple[str, int, int, bool, bool, str, str]) -> dict:
    gid, w, h, blocked, is_road, ko, desc = row
    assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
    g_tags = ["country:kr", "한국", "ground"] + (["road", "차도", "아스팔트"] if is_road else [])
    g_entry: dict = {
        "id": gid,
        "name": ko,
        "type": "terrain",
        "place": "ground",
        "repeatability": "repeat",
        "w": w,
        "h": h,
        "block": [[x, y] for y in range(h) for x in range(w)] if blocked else [],
        "tags": g_tags,
        "words": [ko, gid],
        "description": desc,
    }
    if blocked:
        g_entry["passage"] = "blocked"
    return g_entry


def _building_pack_entry(row: tuple[str, int, int, str, str | None, int, int, bool, str, str]) -> dict:
    bid, w, h, tier, prog, *_r, ko, desc = row
    assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
    im = Image.open(PIECES_DIR / f"{bid}.png").convert("RGBA")
    tags = ["country:kr", f"tier:{tier}", "한국", "건물"]
    if prog:
        tags.append(f"program:{prog}")
    return {
        "id": bid,
        "name": ko,
        "type": "building",
        "w": w,
        "h": h,
        "block": building_solid_cells(im, w, h),
        "tags": tags,
        "words": [ko, bid],
        "description": desc,
    }


def pack_batch() -> None:
    items = []
    # 1) Original 30 items (local tile indices 0..542)
    items.extend(_building_pack_entry(row) for row in BASE_BUILDINGS)
    items.extend(_prop_pack_entry(row) for row in BASE_REGIONAL_PROPS)
    items.extend(_ground_pack_entry(row) for row in BASE_REGIONAL_GROUND_TILES)
    # 2) VQA 15 items (local tile indices 543..652)
    items.extend(_prop_pack_entry(row) for row in VQA_PROPS)
    items.extend(_ground_pack_entry(row) for row in VQA_ROAD_TILES)
    # 3) Special Compound 34 items (appended at local tile indices >= 653 so 0..652 never shift)
    items.extend(_building_pack_entry(row) for row in COMPOUND_BUILDINGS)
    items.extend(_prop_pack_entry(row) for row in COMPOUND_PROPS)
    items.extend(_ground_pack_entry(row) for row in COMPOUND_GROUND_TILES)
    assert len(items) == 79, len(items)
    spec = {
        "packId": "ogv2-kr-regional-w1",
        "title": "한국 지역 도시·특수 복합 부지·4방향 버스 79종 (건물 15 · 4방향 버스·교습차·긴급차·학교·기물 45 · 2칸폭 순환 장내코스·차선·운동장 지형 19)",
        "summary": "Carbon Medium 1-pass cool-palette Korean regional buildings, unified 4-direction 3/4 bus fleet, school campus, connected 2-tile-lane driving academy circuit & roads (79 sprites)",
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
        out.append((p, "structure", f"modern_city/ogv2_kr_regional_w1_blds/{bid}"))
    for pid, gk, _mode, _ucls, w, h, *_r in REGIONAL_PROPS:
        p = PIECES_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_kr_regional_w1_props/{pid}"))
    for gid, w, h, *_r in REGIONAL_GROUND_TILES:
        p = PIECES_DIR / f"{gid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{gid}: {im.size}"
        assert_no_pure_black(im, gid)
        out.append((p, "terrain", f"modern_city/ogv2_kr_regional_w1_ground/{gid}"))
    assert len(out) == 79, len(out)
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Korean Regional Wave 1 + Adversarial VQA + Special Compounds + 4-Dir 3/4 Buses + Connected Driving Circuit: 79 cool-palette sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]], dict[Path, Image.Image]]:
    opened: list[str] = []
    blocked: list[tuple[str, str]] = []
    gated_images: dict[Path, Image.Image] = {}
    for p, gk, lbl in all_manifest_entries():
        im = Image.open(p).convert("RGBA")
        im.load()
        try:
            OG.require_pass(im, kind=gk, context="bundle", label=lbl)
        except OG.ObjectGateRefused as exc:
            blocked.append((lbl, str(exc)))
        else:
            opened.append(lbl)
            gated_images[p] = im
    return opened, blocked, gated_images


def bake(dry: bool = False) -> None:
    opened, blocked, gated_images = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked[:15]))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    tid_owner: dict[int, str] = {}
    key_tid: dict[str, int] = {}
    for map_label, cell_map in (("own", own.get("cells", {})), ("pins", pins.get("cells", {}))):
        for pk, tid_val in cell_map.items():
            tid_i = int(tid_val)
            prev_tid = key_tid.get(pk)
            if prev_tid is not None and prev_tid != tid_i:
                raise SystemExit(f"Conflicting tile ID for key {pk!r} in {map_label}: {tid_i} != {prev_tid}")
            key_tid[pk] = tid_i
            prev_key = tid_owner.get(tid_i)
            if prev_key is not None and prev_key != pk:
                if pk.startswith("ogv2krw1:") or prev_key.startswith("ogv2krw1:"):
                    raise SystemExit(f"Tile ID {tid_i} is owned by multiple keys ({prev_key!r} vs {pk!r})")
                continue
            tid_owner[tid_i] = pk

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()] + [v + 1 for v in pins["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    mine: dict[int, tuple[Image.Image, dict, str, dict | None]] = {}
    new_kits: list[dict] = []

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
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

    # 1) 14 Regional Korean Buildings
    for bid, w, h, tier, prog, door_dx, door_w, roof_empty, ko, desc in NEW_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = gated_images[PIECES_DIR / f"{bid}.png"]
        solid_set = {(cx, cy) for cx, cy in building_solid_cells(im, w, h)}
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                pin_key = f"ogv2krw1:bld:{bid}:{rx},{ry}"
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if (rx, ry) not in solid_set:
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
            "themes": ["현대 도시", "한국 도시"],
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

    # 2) 12 Regional Props, Boats, Bus & Stalls
    for pid, _gk, mode, _ucls, w, h, xtags, ko, desc in REGIONAL_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = gated_images[PIECES_DIR / f"{pid}.png"]
        krows = []
        for ry in range(h):
            lows = []
            ups = []
            for rx in range(w):
                pin_key = f"ogv2krw1:prop:{pid}:{rx},{ry}"
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    old_tid = own["cells"].get(pin_key)
                    if old_tid is not None:
                        mine[old_tid] = (Image.new("RGBA", (T, T), (0, 0, 0, 0)), PASS, "lower", None)
                    lows.append(-1)
                    ups.append(-1)
                    continue
                if mode == "overhead":
                    p_obj, prio, layer_home = PASS, "upper", "upper"
                elif mode == "veh_3h":
                    p_obj, prio, layer_home = (PASS if ry == 0 else SOLID), "upper", "upper"
                elif mode == "solid_all":
                    p_obj, prio, layer_home = SOLID, "upper", "upper"
                else:
                    is_solid = ry == h - 1
                    p_obj, prio, layer_home = (SOLID if is_solid else PASS), "upper", "upper"
                solid_flag = not all(p_obj.values())
                tid = alloc_slot(
                    pin_key,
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
                "placementRules": "보도·골목·부두·수면 위 배치.",
                "tags": ["modern-city", "prop", "country:kr", *xtags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시", "한국 도시"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    # 3) 8 Regional Ground, Multi-Lane Road, Sea Water & Retaining Wall Tiles
    for gid, w, h, blocked_flag, is_road, ko, desc in REGIONAL_GROUND_TILES:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII word in {ko}"
        im = gated_images[PIECES_DIR / f"{gid}.png"]
        krows = []
        cell_pass = SOLID if blocked_flag else PASS
        if is_road:
            tile_tags = ["modern-city", "ground", "road", "차도", "아스팔트", "country:kr", ko]
            kit_tags = ["modern-city", "terrain", "ground", "road", "차도", "country:kr", ko]
        elif blocked_flag:
            tile_tags = ["modern-city", "ground", "country:kr", ko]
            kit_tags = ["modern-city", "terrain", "ground", "country:kr", ko]
        else:
            tile_tags = ["modern-city", "ground", "walk", "country:kr", ko]
            kit_tags = ["modern-city", "terrain", "ground", "country:kr", ko]
        for ry in range(h):
            lows = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                assert cell.getbbox(), f"{gid} ({rx},{ry}): empty ground cell"
                tid = alloc_slot(
                    f"ogv2krw1:ground:{gid}:{rx},{ry}",
                    cell,
                    cell_pass,
                    "lower",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "terrain",
                        "passage": "solid" if blocked_flag else "passable",
                        "defaultLayer": "lower",
                        "tags": tile_tags,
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
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "아래층 반복 지형 칸 배치.",
                "tags": kit_tags,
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
        "kr_regional_buildings_added": len(NEW_BUILDINGS),
        "kr_regional_props_added": len(REGIONAL_PROPS),
        "kr_regional_ground_tiles_added": len(REGIONAL_GROUND_TILES),
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    out_sheet.save(PNG_PATH, optimize=True)
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    import refs_kr_roads  # noqa: PLC0415
    refs_kr_roads.main()
    print("BAKED KR REGIONAL W1 30 OK:", json.dumps(report, ensure_ascii=False))


def run_generators() -> None:
    for script_name in (
        "wa_vehicles_boats.py",
        "wb_market_harbor_props.py",
        "wc_eupnae_blds_1.py",
        "wd_eupnae_blds_2.py",
        "we_harbor_blds.py",
        "wf_regional_terrain.py",
        "wg_vqa_vehicles_side.py",
        "wh_vqa_vehicles_nose.py",
        "wi_vqa_roads_wires.py",
        "wj_school_drivingschool.py",
        "wk_compound_vehicles.py",
        "wl_compound_grounds_props.py",
        "wm_unified_buses_4dir.py",
    ):
        subprocess.run([sys.executable, str(HERE / script_name)], cwd=ROOT, check=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "generate":
        run_generators()
    elif cmd == "pack":
        pack_batch()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        ou, b, _ims = check_gate()
        print(f"open={len(ou)} blocked={len(b)}")
        if b:
            raise SystemExit(1)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
