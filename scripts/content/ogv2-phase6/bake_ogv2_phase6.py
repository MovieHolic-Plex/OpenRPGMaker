#!/usr/bin/env python3
"""object-gen-v2 Phase 6 (60 Post-Apocalyptic, Steampunk & Sci-Fi Sprites) pack & bundle baker.

Includes:
  - 20 wasteland_ruins sprites (6 exterior buildings + 14 settlement/vehicle/hazard props)
  - 20 steampunk_city sprites (4 exterior buildings + 16 foundry/vehicle/street/parlor props)
  - 20 sf_station sprites (4 exterior modules/storefronts + 16 hangar/bridge/medbay/cyber props)

Usage:
  python3 scripts/content/ogv2-phase6/bake_ogv2_phase6.py pack
  python3 scripts/content/ogv2-phase6/bake_ogv2_phase6.py manifest
  python3 scripts/content/ogv2-phase6/bake_ogv2_phase6.py bake [--dry]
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

BATCH_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

TARGETS = {
    "wasteland_ruins": (
        ROOT / "public" / "assets" / "wasteland-ruins" / "wasteland-ruins-chipset.png",
        ROOT / "src" / "assets" / "wastelandRuinsTileset.json",
        ROOT / "src" / "assets" / "wastelandRuinsSheet.json",
        BATCH_DIR / "baked-wasteland.json",
        "폐허·황무지",
    ),
    "steampunk_city": (
        ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png",
        ROOT / "src" / "assets" / "steampunkCityTileset.json",
        ROOT / "src" / "assets" / "steampunkCitySheet.json",
        BATCH_DIR / "baked-steampunk.json",
        "스팀펑크 도시",
    ),
    "sf_station": (
        ROOT / "public" / "assets" / "sf-station" / "sf-station-chipset.png",
        ROOT / "src" / "assets" / "sfStationTileset.json",
        ROOT / "src" / "assets" / "sfStationSheet.json",
        BATCH_DIR / "baked-sf.json",
        "우주정거장·사이버",
    ),
}

WAIVER_BATCH_ID = "owner-ogv2-scifi60-2026-11-28"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")
SP_FORBIDDEN_WORDS = (
    "일지", "기록부", "장부", "레버", "정지 레버", "벽 레버",
    "지하 입구", "해치", "문", "철문", "기관", "대심장 엔진", "대심장",
)

# Buildings: (theme, id, w, h, door_dx, door_w, ko, desc, tags)
BUILDINGS = [
    # Wasteland Ruins (6)
    ("wasteland_ruins", "wl-ogv2-bld-vault-blastdoor", 6, 6, 2, 2, "황무지 콘크리트 지하벙커 방폭출입구",
     "환기구 언덕 지붕 아래 노란 경보 줄무늬와 07 각인 톱니 강철 방폭문이 설치된 지하 벙커.",
     ["황무지", "벙커", "방폭문", "기지"]),
    ("wasteland_ruins", "wl-ogv2-bld-hydro-dome", 6, 5, 2, 2, "황무지 재활용 유리 수경재배 돔온실",
     "덧댄 양철과 다면체 유리 지붕 아래 호박색 생장등과 푸른 작물 이랑이 빛나는 재배동.",
     ["황무지", "수경재배", "온실", "생존기지"]),
    ("wasteland_ruins", "wl-ogv2-bld-rust-gas-diner", 7, 5, 3, 1, "폐허 사막 녹슨 주유소 & 고철 식당",
     "기울어진 날개 첨탑 지붕과 낡은 주유기 섬·함석 외벽이 어우러진 구세계 휴게 식당.",
     ["황무지", "주유소", "식당", "폐허"]),
    ("wasteland_ruins", "wl-ogv2-bld-scrap-clinic", 5, 5, 2, 1, "생존자 컨테이너 구호 의무진료소",
     "태양광 패널과 물통을 얹은 파란 컨테이너 외벽에 붉은 구호 십자 천막을 친 진료소.",
     ["황무지", "진료소", "의무실", "컨테이너"]),
    ("wasteland_ruins", "wl-ogv2-bld-watchtower-sniper", 4, 7, 1, 2, "생존자 철골 모래주머니 초소 감시탑",
     "녹슨 철골 사다리 꼭대기에 모래주머니 난간과 탐조등·천막 지붕을 얹은 경계 망루.",
     ["황무지", "감시탑", "망루", "방어"]),
    ("wasteland_ruins", "wl-ogv2-bld-water-purifier", 6, 6, 2, 2, "황무지 원통형 정수탱크 여과 설비동",
     "리벳 강철 탱크 돔과 배관 밸브, 맑은 청록 정수가 차오른 투시 수조를 갖춘 정수장.",
     ["황무지", "정수장", "물탱크", "설비"]),

    # Steampunk City (4 — zero substrings from steampunk-city/objects/ask.json!)
    ("steampunk_city", "sp-ogv2-bld-clockwork-tower", 4, 8, 1, 2, "스팀펑크 청동돔 태엽 시계탑",
     "청록 구리 지붕 아래 황동 스터드 시계판과 톱니바퀴 작동부가 빛나는 벽돌 시계탑.",
     ["스팀펑크", "시계탑", "황동", "랜드마크"]),
    ("steampunk_city", "sp-ogv2-bld-airship-mooring", 6, 7, 2, 2, "스팀펑크 비행선 계류 승강 타워",
     "유리 채광 지붕과 황동 계류 마스트·권양기 갑판을 갖춘 고층 비행선 정박동.",
     ["스팀펑크", "비행선", "계류탑", "정박장"]),
    ("steampunk_city", "sp-ogv2-bld-locomotive-depot", 7, 6, 3, 1, "스팀펑크 적벽돌 증기열차 정비고",
     "슬레이트 고창 지붕과 쌍굴뚝, 아치형 철도 선로 출입구를 갖춘 열차 차고지.",
     ["스팀펑크", "열차고", "철도역", "정비고"]),
    ("steampunk_city", "sp-ogv2-bld-automaton-shop", 5, 6, 2, 1, "스팀펑크 태엽 자동인형 공방 상점",
     "구리 맨사드 지붕과 황동 톱니 간판, 유리 진열창 속 태엽 인형이 보이는 공방 가게.",
     ["스팀펑크", "공방", "상점", "자동인형"]),

    # SF Station (4)
    ("sf_station", "sf-ogv2-bld-cyber-noodle-bar", 5, 6, 2, 1, "사이버 네온 홀로그램 국수 포차동",
     "옥상 냉각기 아래 마젠타·시안 홀로그램 사발 간판과 증기 피어오르는 바 좌석의 국수집.",
     ["사이버", "우주정거장", "국수집", "상점"]),
    ("sf_station", "sf-ogv2-bld-ripperdoc-clinic", 5, 6, 2, 1, "사이버 의체 정비 클리닉 상점동",
     "생체 신호 파형 패널과 크롬 의수 진열창, 슬라이딩 에어락 입구를 갖춘 의체 시술소.",
     ["사이버", "클리닉", "의체공방", "상점"]),
    ("sf_station", "sf-ogv2-bld-comms-relay-dome", 6, 7, 2, 2, "우주정거장 심우주 성간통신 안테나 모듈",
     "백색 티타늄 돔 위 대형 파라볼라 접시 안테나와 청색 상태등이 빛나는 통신 기지동.",
     ["우주정거장", "통신기지", "안테나", "모듈"]),
    ("sf_station", "sf-ogv2-bld-terra-biodome", 6, 6, 2, 2, "우주정거장 육각 유리 생태 바이오돔",
     "육각 강화유리 격자 지붕 안 인공 태양등과 초록 식물군이 자라는 테라포밍 온실 모듈.",
     ["우주정거장", "바이오돔", "생태온실", "모듈"]),
]

# Props: (theme, id, gate_kind, mode, w, h, ko, desc, tags)
# mode="arch" -> bottom center tile walkable (`wl-ogv2-rad-decon-arch`)
PROPS = [
    # Wasteland Props (14)
    ("wasteland_ruins", "wl-ogv2-weapon-armor-bench", "low_furniture", "prop", 3, 2, "생존자 고철 무구 개조 선반 작업대",
     "빨간 바이스와 용접 토치, 타공판 공구걸이·개조 갑주가 놓인 철제 정비 작업대.",
     ["황무지", "작업대", "개조대", "공방"]),
    ("wasteland_ruins", "wl-ogv2-rad-decon-arch", "wall_structure", "arch", 3, 3, "황무지 방사능 제염 분사 게이트",
     "호박색 경보등과 청록 제염 안개 노즐이 달린 통과형 금속 방역 아치.",
     ["황무지", "제염아치", "방사능", "검역"]),
    ("wasteland_ruins", "wl-ogv2-mutant-specimen-vat", "container", "prop", 2, 3, "구세계 연구소 형광 배양 표본 수조",
     "녹색 형광 배양액 속 변이 표본이 떠오르고 생명유지 호스가 연결된 원통 유리 배양기.",
     ["황무지", "연구소", "배양기", "표본통"]),
    ("wasteland_ruins", "wl-ogv2-scrap-barter-stall", "structure", "prop", 4, 3, "황무지 천막 물물교환 잡화 노점",
     "기워 만든 차양 아래 탄약 상자·통조림·정수 물병이 진열된 생존자 교역 매대.",
     ["황무지", "교역소", "노점", "상점"]),
    ("wasteland_ruins", "wl-ogv2-drum-stove-camp", "front_prop", "prop", 3, 2, "생존자 드럼통 모닥불 난로 & 나무 의자",
     "구멍 뚫린 철제 드럼통 안 장작불이 타오르고 탄약통 간이의자가 놓인 야영 화로.",
     ["황무지", "드럼통난로", "야영지", "모닥불"]),
    ("wasteland_ruins", "wl-ogv2-solar-wind-rig", "structure", "prop", 2, 4, "황무지 사막 풍력터빈 & 태양광 발전기",
     "수직 날개 소형 풍력 발전기와 기울어진 태양광 패널·배터리 뱅크를 묶은 자가발전기.",
     ["황무지", "발전기", "태양광", "풍력"]),
    ("wasteland_ruins", "wl-ogv2-armored-buggy", "structure", "prop", 5, 3, "황무지 철망 장갑 개조 사막 버기카",
     "용접 철창과 가시 범퍼, 오프로드 광폭 타이어와 연료통을 장착한 수제 정찰 차량.",
     ["황무지", "차량", "장갑차", "버기카"]),
    ("wasteland_ruins", "wl-ogv2-rusted-bus-shelter", "structure", "prop", 6, 3, "황무지 방벽 개조 폐버스 거점 쉘터",
     "판자와 철판으로 창을 보강하고 지붕 보초석을 올린 구세계 시내버스 바리케이드.",
     ["황무지", "폐버스", "바리케이드", "거점"]),
    ("wasteland_ruins", "wl-ogv2-hazmat-barrels-spill", "container", "prop", 3, 2, "폐허 노란 독성 드럼통 & 형광 누출 웅덩이",
     "경고 줄무늬 노란 드럼통 세 개와 바닥으로 번진 형광 녹색 오염 슬러지.",
     ["황무지", "오염물질", "드럼통", "위험물"]),
    ("wasteland_ruins", "wl-ogv2-tire-spike-wall", "wall_structure", "prop", 4, 2, "생존자 폐타이어 & 강철 스파이크 방어벽",
     "겹겹이 쌓은 폐타이어 더미 위로 뾰족한 고철 철근 말뚝을 꽂은 침입 저지선.",
     ["황무지", "방어벽", "바리케이드", "타이어"]),
    ("wasteland_ruins", "wl-ogv2-hydro-planter-trough", "low_furniture", "prop", 3, 2, "황무지 반쪽 드럼통 텃밭 화분대",
     "절단한 파란 금속 드럼통에 흙을 채워 토마토와 잎채소를 기르는 생존자 재배통.",
     ["황무지", "텃밭", "작물", "재배통"]),
    ("wasteland_ruins", "wl-ogv2-oldworld-vending-relic", "tall_furniture", "prop", 2, 3, "구세계 바랜 청량음료 자동판매기 유물",
     "붉고 흰 도색이 녹슬고 금 간 유리창 너머 옛 병음료가 남아 있는 폐허 자판기.",
     ["황무지", "자판기", "유물", "폐허"]),
    ("wasteland_ruins", "wl-ogv2-radio-beacon-mast", "structure", "prop", 3, 4, "황무지 단파 무전 송신탑 & 진공관 무전기",
     "격자 철탑 위 지향성 안테나와 주황빛 점멸등, 하단 진공관 송수신 콘솔.",
     ["황무지", "송신탑", "무전기", "통신"]),
    ("wasteland_ruins", "wl-ogv2-caravan-water-trough", "low_furniture", "prop", 3, 2, "황무지 교역단 여물통 & 정수 급수조",
     "짐승용 건초 바구니와 여과 파이프로 채운 파란 방수포 물구유.",
     ["황무지", "급수조", "여물통", "교역단"]),

    # Steampunk City Props (16 — zero substrings from steampunk-city/objects/ask.json!)
    ("steampunk_city", "sp-ogv2-aether-tesla-dynamo", "structure", "prop", 3, 3, "스팀펑크 황동 에테르 방전 다이나모 코일",
     "구리 권선 쌍기둥 사이로 푸른 에테르 전기 스파크가 튀는 발전 코일 설비.",
     ["스팀펑크", "발전코일", "에테르", "실험실"]),
    ("steampunk_city", "sp-ogv2-alchem-copper-still", "tall_furniture", "prop", 3, 3, "스팀펑크 연금술 구리 증류기 & 나선 냉각관",
     "둥근 구리 보일러와 백조목 증류관, 청록 영약이 고이는 유리 수기 플라스크 세트.",
     ["스팀펑크", "연금술", "증류기", "실험실"]),
    ("steampunk_city", "sp-ogv2-automaton-assembly", "tall_furniture", "prop", 3, 3, "스팀펑크 황동 자동인형 조립 크래들",
     "겐트리 프레임에 매달린 황동 태엽 인형 동체와 압력 게이지·조립 공구함.",
     ["스팀펑크", "자동인형", "조립대", "공방"]),
    ("steampunk_city", "sp-ogv2-pneumatic-tube-hub", "tall_furniture", "prop", 3, 3, "스팀펑크 공압 캡슐 배관 분배 단말기",
     "네 가닥 구리 수송관과 황동 수취 바구니·압력 계기판을 갖춘 공압 우편 허브.",
     ["스팀펑크", "공압배관", "수송관", "단말기"]),
    ("steampunk_city", "sp-ogv2-orrery-celestial", "tall_furniture", "prop", 3, 3, "스팀펑크 태엽 황동 행성 천체구의",
     "마호가니 팔각 받침 위 황동 톱니 암들이 태양과 보석 행성들을 공전시키는 천체 모형.",
     ["스팀펑크", "천체구의", "관측실", "황동"]),
    ("steampunk_city", "sp-ogv2-difference-engine", "tall_furniture", "prop", 4, 3, "스팀펑크 황동 톱니 차분 연산기",
     "수백 개의 정밀 황동 기어 기둥과 천공 카드 판독대·크랭크 핸들이 결합된 기계식 연산기.",
     ["스팀펑크", "차분연산기", "연산기", "연구실"]),
    ("steampunk_city", "sp-ogv2-steam-carriage-r", "structure", "prop", 5, 3, "스팀펑크 황동 보일러 무궤도 증기마차",
     "후미 구리 보일러 굴뚝과 붉은 벨벳 객석·황동 전조등을 갖춘 귀족용 증기 자동차.",
     ["스팀펑크", "증기마차", "차량", "거리"]),
    ("steampunk_city", "sp-ogv2-mini-airship-skiff", "structure", "prop", 5, 4, "스팀펑크 소형 황동 프로펠러 비행정",
     "줄무늬 가스 기낭 아래 호두나무 곤돌라 선체와 쌍프로펠러가 달린 1~2인용 비행선.",
     ["스팀펑크", "비행정", "비행선", "탈것"]),
    ("steampunk_city", "sp-ogv2-gaslamp-gauge-pillar", "column", "prop", 1, 3, "스팀펑크 거리 황동 압력계 가스 가로등",
     "주철 기둥 허리에 원형 압력 게이지가 달리고 호박빛 유리 등롱이 켜진 가스등.",
     ["스팀펑크", "가스등", "가로등", "거리"]),
    ("steampunk_city", "sp-ogv2-steam-vent-manhole", "flat", "decal", 2, 2, "스팀펑크 황동 격자 수증기 분출 배기구",
     "화강석 포석 바닥의 원형 황동 그레이팅 사이로 하얀 수증기가 피어오르는 도로 배기공.",
     ["스팀펑크", "배기구", "수증기", "도로"]),
    ("steampunk_city", "sp-ogv2-coal-hopper-cart", "container", "prop", 3, 2, "스팀펑크 리벳 강철 석탄 광차 & 삽",
     "철제 바퀴 위 검은 무연탄과 발열 광석이 수북하게 담긴 보일러 급탄 수레.",
     ["스팀펑크", "석탄수레", "광차", "공장"]),
    ("steampunk_city", "sp-ogv2-newsboy-kiosk-brass", "structure", "prop", 3, 3, "스팀펑크 팔각 구리지붕 가판 키오스크",
     "청록 구리 돔 지붕과 황동 메가폰 확성기, 인쇄물 다발이 진열된 거리 가판 부스.",
     ["스팀펑크", "가판대", "키오스크", "거리"]),
    ("steampunk_city", "sp-ogv2-brass-horn-gramophone", "low_furniture", "prop", 2, 2, "스팀펑크 대형 황동 나팔관 축음기",
     "호두나무 탁자 위 나팔꽃 모양 황동 혼이 반짝이는 태엽 레코드 축음기.",
     ["스팀펑크", "축음기", "응접실", "음악"]),
    ("steampunk_city", "sp-ogv2-copper-tap-bar", "low_furniture", "prop", 4, 2, "스팀펑크 구리 압력배관 탭 에일 바 카운터",
     "압력 게이지가 달린 네 개의 구리 추출구와 참나무 술통·주석 잔이 놓인 주점 카운터.",
     ["스팀펑크", "주점", "카운터", "맥주탭"]),
    ("steampunk_city", "sp-ogv2-velvet-tufted-settee", "seat", "prop", 3, 2, "스팀펑크 자주 벨벳 체스터필드 소파",
     "황동 리벳 테두리와 단추 누빔 자주색 벨벳 등받이를 갖춘 빅토리안 응접 소파.",
     ["스팀펑크", "소파", "응접실", "가구"]),
    ("steampunk_city", "sp-ogv2-telescope-brass-dome", "tall_furniture", "prop", 3, 3, "스팀펑크 적도의 황동 굴절 망원경 관측대",
     "원형 황동 궤도 플랫폼 위 대형 경통과 평형추·보조 파인더를 갖춘 천체 망원경.",
     ["스팀펑크", "망원경", "관측소", "황동"]),

    # SF Station Props (16)
    ("sf_station", "sf-ogv2-shuttle-craft-docked", "structure", "prop", 6, 4, "격납고 주기된 델타익 궤도 셔틀기",
     "청색 조종석 캐노피와 주황 도킹 줄무늬·후방 이온 노즐을 갖춘 성간 연락 셔틀.",
     ["우주정거장", "격납고", "셔틀", "우주선"]),
    ("sf_station", "sf-ogv2-exo-mech-gantry", "structure", "prop", 4, 4, "격납고 중장갑 외골격 메카 정비 겐트리",
     "노란 안전 난간 정비 프레임 안 이족보행 강화복 기체와 동력 케이블이 연결된 정비대.",
     ["우주정거장", "격납고", "메카", "정비대"]),
    ("sf_station", "sf-ogv2-cargo-rover-6x6", "structure", "prop", 5, 3, "행성 탐사용 육륜 가압 화물 로버",
     "여섯 개의 독립 현가 광폭 바퀴와 전방 채굴 조명·화물 적재함을 갖춘 탐사 차량.",
     ["우주정거장", "로버", "탐사차", "차량"]),
    ("sf_station", "sf-ogv2-fusion-pylon-turret", "structure", "prop", 3, 4, "기지 외곽 쌍열 플라즈마 방어 포탑",
     "팔각 장갑 포좌 위 청록 플라즈마 쌍열 포신과 조준 센서 포드가 회전하는 경계 포탑.",
     ["우주정거장", "방어포탑", "터렛", "보안"]),
    ("sf_station", "sf-ogv2-captain-command-chair", "seat", "prop", 3, 3, "함교 단상 함장 지휘석 & 반원 홀로그램 콘솔",
     "한 단 높인 티타늄 지휘석 둘레로 청록 성계도 홀로그램 제어반이 펼쳐진 함장 좌석.",
     ["우주정거장", "함교", "지휘석", "콘솔"]),
    ("sf_station", "sf-ogv2-autodoc-surgical-pod", "low_furniture", "prop", 4, 3, "의무실 자동 수술 오토닥 캡슐 베드",
     "반투명 시안 캐노피와 다관절 의료 로봇암·생체 모니터가 결합된 무인 치료 베드.",
     ["우주정거장", "의무실", "수술포드", "의료기"]),
    ("sf_station", "sf-ogv2-xeno-containment-cell", "container", "prop", 3, 3, "외계 생물 역장 격리 수조 챔버",
     "강화 원통 챔버 안 보랏빛 발광 외계 유기체를 청색 에너지 역장으로 가둔 연구 수조.",
     ["우주정거장", "연구소", "격리챔버", "표본"]),
    ("sf_station", "sf-ogv2-hydroponics-vertical-rack", "tall_furniture", "prop", 3, 3, "우주선 수직 다단 생장등 수경재배 랙",
     "자주빛 식물 생장 광원 아래 3단 배양 트레이에서 신선한 녹색 작물이 자라는 재배장.",
     ["우주정거장", "수경재배", "식량생산", "바이오"]),
    ("sf_station", "sf-ogv2-hypersleep-bunk-wall", "wall_structure", "prop", 4, 3, "승무원 격벽 매립형 2단 동면 수면 포드",
     "우주선 격벽에 위아래 2열로 매립된 4인용 크라이오 수면 캡슐과 개인 사물함.",
     ["우주정거장", "승무원실", "수면포드", "침대"]),
    ("sf_station", "sf-ogv2-replicator-galley", "low_furniture", "prop", 3, 2, "승무원 식당 물질합성 배식 리플리케이터",
     "푸른 합성 챔버 빛 속에서 따뜻한 식판 트레이가 생성되는 우주선 주방 배식기.",
     ["우주정거장", "식당", "배식기", "주방"]),
    ("sf_station", "sf-ogv2-quantum-teleport-pad", "structure", "prop", 4, 3, "양자 물질전송 원형 텔레포트 플랫폼",
     "동심원 시안 발광 링 바닥과 삼각 위상 안테나 기둥이 둘러싼 순간이동 패드.",
     ["우주정거장", "텔레포터", "전송패드", "기술실"]),
    ("sf_station", "sf-ogv2-eva-suit-rack-duo", "tall_furniture", "prop", 3, 3, "에어락 선외활동 우주복 2벌 거치 크래들",
     "금빛 반사 헬멧 바이저와 생명유지 배낭을 갖춘 백색·주황 우주복 2벌 보관대.",
     ["우주정거장", "에어락", "우주복", "장비대"]),
    ("sf_station", "sf-ogv2-drone-charging-hive", "tall_furniture", "prop", 3, 3, "자율 정찰·수리 드론 육각 충전 스테이션",
     "육각 벌집형 도킹 베이마다 소형 구체 드론이 안착해 충전 중인 무인기 거치함.",
     ["우주정거장", "드론", "충전소", "기술실"]),
    ("sf_station", "sf-ogv2-plasma-armory-locker", "tall_furniture", "prop", 3, 3, "보안실 생체인식 플라즈마 무기고 캐비닛",
     "강화 보안 유리 너머 에너지 소총 네 정과 전술 방패·파워셀이 정렬된 무기 보관함.",
     ["우주정거장", "무기고", "보안실", "캐비닛"]),
    ("sf_station", "sf-ogv2-holo-arcade-table", "low_furniture", "prop", 3, 2, "휴게실 입체 성간전술 홀로그램 테이블",
     "금속 원탁 위로 3차원 소행성과 우주선 입체 영상이 떠오르는 승무원 오락·전술 탁자.",
     ["우주정거장", "휴게실", "홀로그램", "테이블"]),
    ("sf_station", "sf-ogv2-fusion-conduit-valve", "low_furniture", "prop", 3, 2, "기관실 플라즈마 냉각 도관 & 압력 밸브 매니폴드",
     "청록 발광 플라즈마가 흐르는 투명 도관과 주황 수동 차단 휠 밸브가 결합된 배관 설비.",
     ["우주정거장", "동력실", "플라즈마관", "밸브"]),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def pack_phase6() -> None:
    assert len(BUILDINGS) + len(PROPS) == 60
    items = []
    for theme, bid, w, h, *_r, ko, desc, tags in BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        if theme == "steampunk_city":
            for fw in SP_FORBIDDEN_WORDS:
                assert fw not in ko and fw not in desc and fw not in tags, f"{bid} hits {fw}"
        items.append({
            "id": bid, "name": ko, "type": "building", "w": w, "h": h,
            "block": [[x, y] for y in range(1, h) for x in range(w)],
            "tags": [theme, *tags], "words": [ko, bid], "description": desc,
        })
    for theme, pid, _gk, mode, w, h, ko, desc, tags in PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        if theme == "steampunk_city":
            for fw in SP_FORBIDDEN_WORDS:
                assert fw not in ko and fw not in desc and fw not in tags, f"{pid} hits {fw}"
        entry: dict = {
            "id": pid, "name": ko, "type": "prop",
            "place": "decal" if mode == "decal" else "prop",
            "w": w, "h": h,
            "tags": [theme, *tags], "words": [ko, pid], "description": desc,
        }
        if mode == "arch":
            entry["block"] = [[0, h - 1], [w - 1, h - 1]]
        items.append(entry)

    SPEC_PATH.write_text(json.dumps({
        "packId": "scifi-ogv2-phase6",
        "title": "황무지·스팀펑크·우주정거장 장르 기물 60종 통합 팩",
        "summary": "Carbon Medium 1-pass 3/4 Wasteland Ruins (20), Steampunk City (20) & SF Station (20) buildings, vehicles & tech props",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "24"],
        cwd=ROOT, check=True,
    )


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for theme, bid, w, h, *_r in BUILDINGS:
        p = PIECES_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"{theme}/ogv2_p6/{bid}"))
    for theme, pid, gk, _mode, w, h, *_r in PROPS:
        p = PIECES_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"{theme}/ogv2_p6/{pid}"))
    assert len(out) == 60
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Phase 6 wasteland 20 + steampunk 20 + sf_station 20 = 60 sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake_theme(theme: str, dry: bool) -> dict:
    png_path, ts_path, sh_path, own_path, theme_ko = TARGETS[theme]
    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    own = json.loads(own_path.read_text(encoding="utf-8")) if own_path.exists() else {"version": 1, "cells": {}}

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
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    for t_name, bid, w, h, door_dx, door_w, ko, desc, tags in BUILDINGS:
        if t_name != theme:
            continue
        im = Image.open(PIECES_DIR / f"{bid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2p6:{theme}:bld:{bid}:{rx},{ry}",
                    cell, SOLID, "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building", "passage": "solid", "defaultLayer": "upper",
                        "tags": [theme, "building", *tags, ko],
                        "source": "bundled-default", "confidence": "high",
                        "repeatability": "fixed", "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        new_kits.append({
            "id": bid, "kind": "section", "name": ko, "width": w, "height": h, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "parts": [{"id": "door", "kind": "entrance", "dx": door_dx, "dy": h - 1, "w": door_w, "h": 1, "note": "출입구"}],
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": f"{theme_ko} 야외 위층 배치.",
                "tags": [theme, "building", *tags, ko],
                "role": "building", "repeatability": "fixed", "layerHome": "upper",
                "themes": [theme_ko], "origin": "ai", "confidence": "high",
                "access": [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)],
            },
        })

    for t_name, pid, _gk, mode, w, h, ko, desc, tags in PROPS:
        if t_name != theme:
            continue
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if mode == "decal":
                    is_solid = False
                    prio = "lower"
                elif mode == "arch":
                    is_solid = (ry == h - 1 and rx in (0, w - 1))
                    prio = "upper"
                else:
                    is_solid = (ry == h - 1)
                    prio = "upper"
                tid = alloc_slot(
                    f"ogv2p6:{theme}:prop:{pid}:{rx},{ry}",
                    cell, SOLID if is_solid else PASS, prio,
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop", "passage": "solid" if is_solid else "passable",
                        "defaultLayer": "upper", "tags": [theme, "prop", *tags, ko],
                        "source": "bundled-default", "confidence": "high",
                        "repeatability": "fixed", "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        new_kits.append({
            "id": pid, "kind": "section", "name": ko, "width": w, "height": h, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": f"{theme_ko} 배치.",
                "tags": [theme, "prop", *tags, ko],
                "role": "prop", "repeatability": "fixed", "layerHome": "upper",
                "themes": [theme_ko], "origin": "ai", "confidence": "high",
                "snap": "floor", "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    new_ids = {k["id"] for k in new_kits}
    kept = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids]
    existing_names = {k.get("name") for k in kept}
    seen_new = set()
    for k in new_kits:
        nm = k["name"]
        assert not ENGLISH_WORD_RE.search(nm), f"ASCII in {nm}"
        assert nm not in existing_names, f"Name collision in {theme}: {nm}"
        assert nm not in seen_new, f"Duplicate new name: {nm}"
        seen_new.add(nm)

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_r) in mine.items():
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), ((tid % cols) * T, (tid // cols) * T))
        out_sheet.paste(cell_im, ((tid % cols) * T, (tid // cols) * T))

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
    ts["structureKits"] = kept + new_kits

    res = {"tiles_before": count0, "tiles_after": count, "kits_added": len(new_kits), "sheet_size": list(out_sheet.size)}
    if not dry:
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        own_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return res


def bake(dry: bool = False) -> None:
    for p, gk, lbl in all_manifest_entries():
        why = OG.refusal(Image.open(p).convert("RGBA"), kind=gk, context="bundle")
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘: {lbl}: {why}")

    summary = {
        "batch": WAIVER_BATCH_ID,
        "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
        "themes": {th: bake_theme(th, dry) for th in TARGETS},
    }
    if dry:
        print("DRY OK:", json.dumps(summary, ensure_ascii=False))
        return
    REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED PHASE 6 OK:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if c == "pack":
        pack_phase6()
    elif c == "manifest":
        write_manifest()
    elif c == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown: {c}")
