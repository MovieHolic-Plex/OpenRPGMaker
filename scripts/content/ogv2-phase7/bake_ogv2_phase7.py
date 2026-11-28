#!/usr/bin/env python3
"""object-gen-v2 Phase 7 (60 Fantasy & Adventure Biome Sprites) pack & bundle baker.

Includes:
  - 15 wizarding_world sprites (3 exterior buildings + 12 indoor academy/shop objects -> populates wizardingRoomSpec.json!)
  - 15 gothic_manor sprites (3 exterior buildings + 12 indoor manor/crypt objects -> populates gothicManorRoomSpec.json!)
  - 8 sky_island sprites (3 exterior buildings + 5 skyship/aether props)
  - 7 prehistoric sprites (2 lodges/caves + 5 dino/megalith/craft props)
  - 8 snow_north sprites (3 Nordic/igloo/sauna buildings + 5 sled/fishing/runestone/hotspring props)
  - 7 pirate_isles sprites (3 tavern/fort/shipwright buildings + 4 cannon/rum/kraken/treasure props)

Usage:
  python3 scripts/content/ogv2-phase7/bake_ogv2_phase7.py pack
  python3 scripts/content/ogv2-phase7/bake_ogv2_phase7.py manifest
  python3 scripts/content/ogv2-phase7/bake_ogv2_phase7.py bake [--dry]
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

BATCH_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

TARGETS = {
    "wizarding_world": (
        ROOT / "public" / "assets" / "wizarding-world" / "wizarding-world-chipset.png",
        ROOT / "src" / "assets" / "wizardingWorldTileset.json",
        ROOT / "src" / "assets" / "wizardingWorldSheet.json",
        ROOT / "src" / "assets" / "wizardingRoomSpec.json",
        BATCH_DIR / "baked-wizarding.json",
        "마법학교·마법사가",
    ),
    "gothic_manor": (
        ROOT / "public" / "assets" / "gothic-manor" / "gothic-manor-chipset.png",
        ROOT / "src" / "assets" / "gothicManorTileset.json",
        ROOT / "src" / "assets" / "gothicManorSheet.json",
        ROOT / "src" / "assets" / "gothicManorRoomSpec.json",
        BATCH_DIR / "baked-gothic.json",
        "고딕 저택",
    ),
    "sky_island": (
        ROOT / "public" / "assets" / "sky-island" / "sky-island-chipset.png",
        ROOT / "src" / "assets" / "skyIslandTileset.json",
        ROOT / "src" / "assets" / "skyIslandSheet.json",
        None,
        BATCH_DIR / "baked-sky.json",
        "하늘섬·부유군도",
    ),
    "prehistoric": (
        ROOT / "public" / "assets" / "prehistoric" / "prehistoric-chipset.png",
        ROOT / "src" / "assets" / "prehistoricTileset.json",
        ROOT / "src" / "assets" / "prehistoricSheet.json",
        None,
        BATCH_DIR / "baked-prehistoric.json",
        "선사시대·원시대륙",
    ),
    "snow_north": (
        ROOT / "public" / "assets" / "snow-north" / "snow-north-chipset.png",
        ROOT / "src" / "assets" / "snowNorthTileset.json",
        ROOT / "src" / "assets" / "snowNorthSheet.json",
        None,
        BATCH_DIR / "baked-snow.json",
        "설원·북방왕국",
    ),
    "pirate_isles": (
        ROOT / "public" / "assets" / "pirate-isles" / "pirate-isles-chipset.png",
        ROOT / "src" / "assets" / "pirateIslesTileset.json",
        ROOT / "src" / "assets" / "pirateIslesSheet.json",
        None,
        BATCH_DIR / "baked-pirate.json",
        "해적군도·항구",
    ),
}

WAIVER_BATCH_ID = "owner-ogv2-fantasy60-2026-11-28"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

THEME_FORBIDDEN = {
    "sky_island": ("봉인 제단", "봉인", "제단"),
    "prehistoric": ("표식", "뼈 표식", "샘"),
    "pirate_isles": ("보물 지도", "쪽지", "항해일지", "항해 일지", "기록부"),
}

# 1) 18 Exterior Buildings: (theme, id, w, h, door_dx, door_w, gmode, ko, desc, tags)
BUILDINGS = [
    # Wizarding World (3)
    ("wizarding_world", "wz-ogv2-bld-wand-shop", 5, 7, 2, 1, "bld", "마법사가 비뚤어진 지팡이 장인 상점",
     "둥근 돌출 격자 진열창 가득 지팡이 상자가 쌓이고 황금 지팡이 간판이 걸린 마법 상점.",
     ["마법학교", "마법상점가", "지팡이점", "상점"]),
    ("wizarding_world", "wz-ogv2-bld-apothecary-magic", 5, 7, 2, 1, "bld", "마법사가 청록 첨탑 마법약재 상점",
     "구리 뾰족지붕과 보랏빛 기와 아래 발광 물약 플라스크·약초 다발이 걸린 연금 약방.",
     ["마법학교", "마법상점가", "마법약방", "약재점"]),
    ("wizarding_world", "wz-ogv2-bld-owl-post-tower", 4, 8, 1, 2, "bld", "마법사가 부엉이 우편국 석조 종탑",
     "원추형 슬레이트 지붕 아래 흰올빼미·수리부엉이가 앉은 아치 횃대와 황동 우편 투입구를 갖춘 탑.",
     ["마법학교", "우편탑", "부엉이탑"]),

    # Gothic Manor (3)
    ("gothic_manor", "gm-ogv2-bld-mausoleum-crypt", 5, 6, 2, 1, "bld", "고딕 묘지 가고일 석조 납골묘당",
     "날개 달린 가고일 석상과 이끼 낀 박공 돌지붕, 쇠창살 지하묘 입구를 갖춘 가문 영묘.",
     ["고딕저택", "영묘", "납골당", "묘지"]),
    ("gothic_manor", "gm-ogv2-bld-gargoyle-chapel", 7, 8, 3, 1, "bld", "고딕 저택 장미창 첨탑 예배당",
     "진홍빛 장미 스테인드글라스 창과 부벽·가고일 처마를 갖춘 어두운 고딕 예배당.",
     ["고딕저택", "예배당", "성당"]),
    ("gothic_manor", "gm-ogv2-bld-wrought-gatehouse", 6, 6, 2, 2, "arch", "고딕 저택 연철 아치 정문 수위실",
     "돌까마귀 기둥과 가시 등불이 켜지고 가운데 아치 통로로 걸어 통과하는 저택 정문채.",
     ["고딕저택", "수위실", "아치게이트"]),

    # Sky Island (3 — zero words from sky-island/objects/ask.json)
    ("sky_island", "si-ogv2-bld-wind-windmill", 5, 8, 2, 1, "bld", "하늘섬 백대리석 바람날개 풍차탑",
     "금빛 테두리 네 장의 흰 돛날개와 시안 에테르 코어가 회전하는 부유섬 풍력탑.",
     ["하늘섬", "풍차탑", "에테르"]),
    ("sky_island", "si-ogv2-bld-celestial-sanctum", 7, 7, 3, 1, "bld", "하늘섬 황금날개 천공 성전",
     "푸른 황금 돔 지붕과 날개 부조 열주·백대리석 계단이 빛나는 고대 천상 신전.",
     ["하늘섬", "신전", "성전"]),
    ("sky_island", "si-ogv2-bld-skyship-dock", 6, 6, 2, 2, "bld", "하늘섬 비공정 계류 승강 정박소",
     "황동 풍향계 마스트와 권양기 로프·탑승 아치를 갖춘 하늘 항구 계류동.",
     ["하늘섬", "비공정", "정박소", "항구"]),

    # Prehistoric (2 — zero words from prehistoric/objects/ask.json)
    ("prehistoric", "ph-ogv2-bld-mammoth-rib-chieftain", 6, 6, 2, 2, "bld", "선사 거대 매머드 상아·갈비뼈 족장 막사",
     "거대한 흰 매머드 엄니와 늑골 아치 위로 두꺼운 가죽 지붕을 엮어 올린 부족장 움집.",
     ["선사시대", "족장집", "매머드막사", "부족마을"]),
    ("prehistoric", "ph-ogv2-bld-shaman-cave-shrine", 6, 5, 2, 2, "bld", "선사 황토 동굴벽화 주술사 바위굴",
     "이끼 낀 거암 입구에 황토 짐승 벽화와 뼈 풍경을 매단 모닥불 동굴 거처.",
     ["선사시대", "바위굴", "벽화동굴", "주술사"]),

    # Snow North (3)
    ("snow_north", "sn-ogv2-bld-viking-meadhall", 8, 7, 3, 2, "bld", "북방 설원 용머리 박공 바이킹 연회관",
     "눈 덮인 목조 대지붕 끝 교차 용머리 장식과 원형 방패 처마·화톳불 대문을 갖춘 롱하우스.",
     ["설원", "북방", "연회관", "롱하우스"]),
    ("snow_north", "sn-ogv2-bld-igloo-ice-dome", 5, 4, 2, 1, "bld", "북방 나선 설벽 이글루 얼음집",
     "차곡차곡 쌓은 나선형 눈벽돌 돔 안 호박빛 기름등 온기가 새어 나오는 설원 거처.",
     ["설원", "북방", "이글루", "얼음집"]),
    ("snow_north", "sn-ogv2-bld-nordic-sauna", 5, 5, 2, 1, "bld", "북방 눈덮인 통나무 증기 사우나 오두막",
     "김이 피어오르는 돌굴뚝과 자작나무 다발이 걸린 설원 소나무 통나무 한증막.",
     ["설원", "북방", "사우나", "통나무집"]),

    # Pirate Isles (3 — zero words from pirate-isles/objects/ask.json)
    ("pirate_isles", "pi-ogv2-bld-smuggler-tavern", 7, 6, 3, 1, "bld", "해적군도 뒤집힌 선체지붕 밀수꾼 주점",
     "난파선 선체를 뒤집어 얹은 지붕과 조타륜 간판·럼주 오크통이 늘어선 해적 선술집.",
     ["해적군도", "주점", "선술집", "항구"]),
    ("pirate_isles", "pi-ogv2-bld-governor-fort", 7, 7, 3, 1, "bld", "해적군도 산호석회암 총독 해안요새",
     "옥상 대포 흉벽과 종탑 큐폴라·푸른 해군 깃발이 나부끼는 석조 방어 성채.",
     ["해적군도", "해안요새", "총독부", "성채"]),
    ("pirate_isles", "pi-ogv2-bld-shipwright-slipway", 7, 6, 3, 1, "bld", "해적군도 열대 목조 선박건조 조선소",
     "경사 진수대 위 건조 중인 목선 늑골 선체와 밧줄 타래·닻이 놓인 해안 조선 공방.",
     ["해적군도", "조선소", "선박공방", "항구"]),
]

# 2) 24 Indoor RoomSpec Objects (12 wizarding_world + 12 gothic_manor):
# (theme, id, kind, gate_kind, w, h_foot, up_px, ko, desc, tags, use, cat, cat_ko)
INTERIORS = [
    # Wizarding World (12 -> wizardingRoomSpec.json + wizardingWorldTileset.json)
    ("wizarding_world", "wz-ogv2-great-hall-feast-table", "floor", "low_furniture", 4, 1, 16, "마법학교 대연회장 황금 성배 만찬 긴식탁",
     "참나무 긴 연회 식탁과 벤치 위로 황금 잔·구이 요리 접시·촛대가 풍성히 차려진 만찬석.",
     ["대연회장", "식탁", "만찬대", "마법학교"], ["sit"], "wz-hall", "대연회장·기숙사"),
    ("wizarding_world", "wz-ogv2-house-hourglass-pedestal", "wall", "tall_furniture", 3, 1, 32, "마법학교 사대 기숙사 보석 점수 모래시계대",
     "루비·에메랄드·사파이어·토파즈 보석 알갱이가 쌓이는 네 기둥 황동 기숙사 점수 모래시계.",
     ["대연회장", "모래시계", "기숙사점수", "마법학교"], ["read"], "wz-hall", "대연회장·기숙사"),
    ("wizarding_world", "wz-ogv2-sorting-lectern-owl", "floor", "tall_furniture", 3, 1, 32, "마법학교 황금 부엉이 날개 교장 연단",
     "보랏빛 카펫 단상 위 날개를 편 황금 부엉이 독서대와 마법서·공중 부유 촛불.",
     ["대연회장", "연단", "교장석", "마법학교"], ["read"], "wz-hall", "대연회장·기숙사"),
    ("wizarding_world", "wz-ogv2-cauldron-brewing-bench", "floor", "low_furniture", 3, 1, 16, "마법약 교실 에메랄드 약솥 조제 실험대",
     "보글거리는 에메랄드빛 주석 가마솥과 황동 버너·유리 약병·약절구가 놓인 마법약 실습대.",
     ["마법약교실", "가마솥", "조제대", "교실"], ["open"], "wz-class", "교실·도서관"),
    ("wizarding_world", "wz-ogv2-potion-vial-cabinet", "wall", "tall_furniture", 3, 1, 32, "마법약 교실 발광 물약병·재료 진열장",
     "어두운 참나무 선반마다 루비·청록·호박빛 비약 병과 희귀 약재 단지가 가득한 시약장.",
     ["마법약교실", "약장", "진열장", "마법약방"], ["search"], "wz-class", "교실·도서관"),
    ("wizarding_world", "wz-ogv2-mandrake-potting-table", "floor", "low_furniture", 3, 1, 16, "약초학 온실 맨드레이크 분갈이 귀마개 작업대",
     "토분 속 푸른 맨드레이크 잎사귀와 안전 귀마개·구리 물뿌리개가 놓인 온실 실습대.",
     ["약초학온실", "온실", "맨드레이크", "작업대"], ["open"], "wz-class", "교실·도서관"),
    ("wizarding_world", "wz-ogv2-wand-boxes-counter", "wall", "tall_furniture", 3, 1, 32, "지팡이 상점 천장 높이 지팡이 상자 선반 & 매대",
     "색색 리본 지팡이 상자가 빼곡한 다칸 선반과 벨벳 쿠션 위 빛나는 지팡이가 놓인 카운터.",
     ["지팡이점", "상점", "선반", "계산대"], ["search"], "wz-shop", "마법상점"),
    ("wizarding_world", "wz-ogv2-chained-grimoire-shelves", "wall", "tall_furniture", 3, 1, 32, "마법도서관 금서구역 쇠사슬 자물쇠 마도서 서가",
     "묵직한 참나무 책장 앞을 무쇠 사슬과 황동 자물쇠로 가로막은 고대 금서 서가.",
     ["도서관", "금서서가", "책장", "마도서"], ["read", "search"], "wz-class", "교실·도서관"),
    ("wizarding_world", "wz-ogv2-pensieve-basin-stand", "floor", "low_furniture", 2, 1, 16, "교장실 룬 석조 은빛 기억 대야 펜시브",
     "고대 룬 문양 돌기둥 대야 안에 은청색 기억 실타래가 소용돌이치는 명상 수반.",
     ["교장실", "기억대야", "수반", "마법기물"], ["read"], "wz-class", "교실·도서관"),
    ("wizarding_world", "wz-ogv2-fourposter-magic-bed", "floor", "low_furniture", 2, 2, 16, "마법기숙사 진홍 벨벳 사주 캐노피 침대",
     "네 기둥 참나무 천개와 진홍·금빛 커튼, 발치에 황동 장식 트렁크가 놓인 기숙사 침대.",
     ["기숙사", "침실", "침대", "캐노피침대"], ["sleep"], "wz-hall", "대연회장·기숙사"),
    ("wizarding_world", "wz-ogv2-owl-perch-roost", "floor", "tall_furniture", 3, 1, 32, "부엉이탑 흰올빼미 횃대 & 두루마리 우편함",
     "가지형 목제 횃대 위 흰올빼미·갈색 부엉이가 쉬고 양피지 서신 통이 놓인 우편 횃대.",
     ["부엉이탑", "우체국", "횃대", "올빼미"], ["search"], "wz-shop", "마법상점"),
    ("wizarding_world", "wz-ogv2-floating-candelabra-hearth", "wall", "wall_structure", 3, 1, 32, "기숙사 휴게실 초록 불꽃 벽난로 & 부유 촛대",
     "에메랄드빛 이동 마법 불꽃이 타오르는 조각 석조 벽난로와 공중에 뜬 황동 촛불.",
     ["기숙사", "휴게실", "벽난로", "조명"], ["light"], "wz-hall", "대연회장·기숙사"),

    # Gothic Manor (12 -> gothicManorRoomSpec.json + gothicManorTileset.json)
    ("gothic_manor", "gm-ogv2-vampire-banquet-table", "floor", "low_furniture", 4, 1, 16, "고딕 저택 진홍 러너 은촛대 만찬 식탁",
     "검붉은 벨벳 러너 위 은제 촛대와 루비 성배 잔이 늘어선 흑호두나무 귀족 만찬상.",
     ["고딕저택", "식당", "만찬식탁", "연회실"], ["sit"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-canopy-coffin-bed", "floor", "tall_furniture", 3, 2, 16, "고딕 저택 박쥐문장 진홍 다마스크 캐노피 침대",
     "금박 박쥐 장식 흑단 사주 틀에 짙은 다마스크 휘장을 드리운 귀족 침대.",
     ["고딕저택", "침실", "캐노피침대", "침대"], ["sleep"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-gargoyle-fireplace", "wall", "wall_structure", 3, 1, 32, "고딕 저택 가고일 흑대리석 초상화 벽난로",
     "가고일 부조 기둥과 상단 고풍 초상화 액자 아래 붉은 장작불이 타오르는 대벽난로.",
     ["고딕저택", "응접실", "벽난로", "초상화"], ["light"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-grandfather-pendulum-clock", "wall", "tall_furniture", 2, 1, 32, "고딕 저택 월상 황동추 괘종시계",
     "달의 위상 원판과 황동 점 눈금 문자판·긴 황동 시계추가 흔들리는 흑단 괘종시계.",
     ["고딕저택", "복도", "응접실", "괘종시계"], ["read"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-cursed-armor-halberd", "wall", "figure", 2, 1, 32, "고딕 저택 미늘창 든 붉은안광 판금갑옷",
     "석조 받침 위 진홍 망토와 강철 할버드를 쥐고 투구 틈으로 붉은 안광이 도는 고성 갑주.",
     ["고딕저택", "복도", "갑옷", "홀"], ["search"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-harpsichord-candelabra", "floor", "tall_furniture", 3, 1, 32, "고딕 저택 황동 파이프 건반 하프시코드",
     "상아 건반과 황동 파이프 열·촛불 세 갈래 촛대가 놓인 고딕 음악실 건반악기.",
     ["고딕저택", "음악실", "연회장", "하프시코드"], ["sit"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-marble-sarcophagus", "floor", "low_furniture", 3, 1, 16, "고딕 지하묘 기사 부조 백대리석 석관",
     "계단식 석단 위 기사 전신 부조 뚜껑과 붉은 장미 송이가 놓인 가문 지하 석관.",
     ["고딕저택", "지하묘", "석관", "예배당"], ["open", "search"], "gm-crypt", "지하묘·서재"),
    ("gothic_manor", "gm-ogv2-occult-orrery-desk", "floor", "low_furniture", 3, 1, 16, "고딕 서재 혼천의·해골·녹색램프 집무책상",
     "마호가니 책상 위 황동 천구의와 해골·깃펜 봉랍·녹색 갓 램프가 놓인 영주의 서재상.",
     ["고딕저택", "서재", "집무책상", "책상"], ["read", "search"], "gm-crypt", "지하묘·서재"),
    ("gothic_manor", "gm-ogv2-iron-maiden-reliquary", "wall", "tall_furniture", 2, 1, 32, "고딕 지하실 보랏빛 영기 주철 성유물함",
     "리벳 박힌 검은 주철 문틈으로 보랏빛 신비한 빛이 새어 나오고 사슬이 감긴 철제 보관함.",
     ["고딕저택", "지하묘", "철제함", "유물함"], ["open"], "gm-crypt", "지하묘·서재"),
    ("gothic_manor", "gm-ogv2-stained-rose-altar", "wall", "tall_furniture", 3, 1, 32, "고딕 예배당 스테인드글라스 진홍 성단",
     "보석빛 첨두 스테인드글라스 배경 앞 진홍 벨벳 덮개와 쌍촛대가 놓인 예배 성단.",
     ["고딕저택", "예배당", "성단", "스테인드글라스"], ["read"], "gm-crypt", "지하묘·서재"),
    ("gothic_manor", "gm-ogv2-velvet-chaise-portrait", "floor", "seat", 3, 1, 16, "고딕 응접실 금장 진홍 벨벳 귀부인 긴의자",
     "황금 소용돌이 조각과 단추 누빔 진홍 벨벳 쿠션·원형 찻상이 짝지어진 카우치 소파.",
     ["고딕저택", "응접실", "침실", "벨벳소파"], ["sit"], "gm-hall", "저택 홀·침실"),
    ("gothic_manor", "gm-ogv2-blood-chalice-sideboard", "wall", "low_furniture", 3, 1, 16, "고딕 식당 루비 디캔터·은거울 장식장",
     "은테 거울이 달린 호두나무 사이드보드 위 루비 결정 유리병과 은잔 세트가 놓인 진열대.",
     ["고딕저택", "식당", "장식장", "사이드보드"], ["search"], "gm-hall", "저택 홀·침실"),
]

# 3) 18 Outdoor Adventure Biome Props: (theme, id, gate_kind, w, h, ko, desc, tags)
OUTDOOR_PROPS = [
    # Sky Island (5 — zero words from sky-island/objects/ask.json)
    ("sky_island", "si-ogv2-cloud-skiff-vessel", "structure", 5, 3, "하늘섬 백금 날개깃 구름 쾌속선",
     "접이식 흰 날개 지느러미와 시안 부유 수정 코어·황동 조타륜을 갖춘 소형 하늘 배.",
     ["하늘섬", "구름배", "비공정", "탈것"]),
    ("sky_island", "si-ogv2-sunstone-astrolabe", "structure", 3, 3, "하늘섬 공중부유 태양석 아스트롤라베",
     "팔각 백석 받침대 위에서 황금 고리들과 시안 별 핵이 회전하는 천공 관측기.",
     ["하늘섬", "태양석", "천문기", "유적"]),
    ("sky_island", "si-ogv2-floating-crystal-fountain", "structure", 3, 3, "하늘섬 부유 프리즘 수정 폭포 분수대",
     "백대리석 팔각 수반 위로 공중 부유하는 시안 수정에서 맑은 물줄기가 쏟아지는 분수.",
     ["하늘섬", "수정분수", "광장", "분수대"]),
    ("sky_island", "si-ogv2-harpy-feather-totem", "column", 2, 3, "하늘섬 황금·창공 날개깃 풍경 돌기둥",
     "거대한 황금빛·하늘빛 날개 깃털과 황동 풍경 종이 매달린 백대리석 바람 기둥.",
     ["하늘섬", "바람기둥", "깃털탑"]),
    ("sky_island", "si-ogv2-aether-bridge-arch", "structure", 4, 2, "하늘섬 에테르 룬 발광 백대리석 난간다리",
     "금빛 장식 난간 사이 시안 빛 고대 룬이 새겨진 하늘섬 연결 석조 보도교.",
     ["하늘섬", "돌다리", "에테르다리"]),

    # Prehistoric (5 — zero words from prehistoric/objects/ask.json)
    ("prehistoric", "ph-ogv2-dino-egg-nest", "organic", 3, 2, "선사 양치식물 둥지 얼룩 공룡알 네 개",
     "따뜻한 화산 자갈과 고사리 잎 둥지 안에 반점 무늬 큰 공룡알 네 개가 놓인 부화터.",
     ["선사시대", "공룡알", "둥지", "밀림"]),
    ("prehistoric", "ph-ogv2-obsidian-knapping-pit", "low_furniture", 3, 2, "선사 흑요석 타제석기·창촉 제작터",
     "짐승 가죽 깔개 위 광택 나는 흑요석 원석과 사슴뿔 망치·완성된 돌창촉 작업장.",
     ["선사시대", "흑요석", "석기제작", "공방"]),
    ("prehistoric", "ph-ogv2-megalith-dolmen-gate", "structure", 4, 3, "선사 이끼 덮인 나선문양 거석 고인돌",
     "태양 소용돌이 조각이 새겨진 거대한 화강암 덮개돌과 불씨 토기가 놓인 고인돌 유적.",
     ["선사시대", "고인돌", "거석유적"]),
    ("prehistoric", "ph-ogv2-hide-tanning-rack", "tall_furniture", 3, 2, "선사 맹수 호피 가죽 무두질 건조틀",
     "통나무 삼각 틀에 힘줄 끈으로 팽팽히 펴 매단 점박이 맹수 모피와 뼈 긁개.",
     ["선사시대", "가죽건조대", "모피", "부족마을"]),
    ("prehistoric", "ph-ogv2-amber-tar-seep", "terrain", 3, 2, "선사 황금 호박수지 & 검은 타르 웅덩이",
     "고대 양치식물과 뼈 화석 테두리 안 검은 역청과 황금빛 호박 수지가 괴어 있는 지형.",
     ["선사시대", "호박수지", "타르웅덩이", "화석"]),

    # Snow North (5)
    ("snow_north", "sn-ogv2-husky-dogsled", "structure", 4, 2, "설원 북방 모피침낭·얼음도끼 탐험 개썰매",
     "휘어진 물푸레나무 썰매 날 위 두꺼운 털가죽 짐과 황동 랜턴·피켈을 실은 설원 썰매.",
     ["설원", "북방", "개썰매", "탐험"]),
    ("snow_north", "sn-ogv2-ice-fishing-hole-tent", "structure", 3, 2, "설원 둥근 얼음낚시 구멍 & 바람막이 쉼터",
     "푸른 빙판 구멍 옆 가죽 방풍막과 낚싯대·은빛 빙어가 담긴 양동이가 놓인 얼음낚시터.",
     ["설원", "북방", "얼음낚시", "빙판"]),
    ("snow_north", "sn-ogv2-aurora-runestone-shrine", "column", 3, 3, "설원 오로라 청록 발광 고대 룬석비",
     "눈 쌓인 화강암 바위에 시안·에메랄드 오로라 빛으로 빛나는 북방 고대 룬 비석.",
     ["설원", "북방", "룬비석", "유적"]),
    ("snow_north", "sn-ogv2-hot-spring-snow-tub", "structure", 4, 3, "설원 눈덮인 바위 삼나무 노천온천 욕조",
     "하얀 눈이 소복한 바위 테두리 안 삼나무 욕조에서 유백색 온천 김이 피어오르는 노천탕.",
     ["설원", "북방", "노천온천", "욕조"]),
    ("snow_north", "sn-ogv2-mammoth-fur-drying-rack", "tall_furniture", 3, 2, "설원 사냥꾼 두꺼운 겨울모피·훈제연어 건조대",
     "통나무 건조틀에 북방 털가죽 두 장과 붉은 훈제 연어가 나란히 걸린 사냥 야영 기물.",
     ["설원", "북방", "모피건조대", "훈제연어"]),

    # Pirate Isles (4 — zero words from pirate-isles/objects/ask.json)
    ("pirate_isles", "pi-ogv2-cannon-broadside-battery", "structure", 4, 2, "해적군도 붉은 포차 쌍열 청동 함포 포대",
     "붉은 참나무 바퀴 포차에 얹힌 중형 함포 두 문과 피라미드 포탄 더미·화약통.",
     ["해적군도", "함포", "대포", "요새"]),
    ("pirate_isles", "pi-ogv2-rum-barrel-bar", "low_furniture", 4, 2, "해적군도 오크 럼주통 판자 야외 바 카운터",
     "참나무 럼주 술통 두 개 위에 두꺼운 널빤지를 얹고 주석 맥주잔·초록 술병을 진열한 바.",
     ["해적군도", "럼주바", "선술집", "카운터"]),
    ("pirate_isles", "pi-ogv2-kraken-figurehead-altar", "structure", 3, 3, "해적군도 황금 뱃머리상 & 크라켄 촉수 성소",
     "청록빛 크라켄 다리가 감싼 황금 선박 선수상과 대왕조개 진주·촛불이 놓인 바다 성소.",
     ["해적군도", "크라켄", "뱃머리상", "성소"]),
    ("pirate_isles", "pi-ogv2-jolly-treasure-hoard", "container", 3, 2, "해적군도 금화·루비성배 가득 열린 보물상자",
     "무쇠 테 참나무 궤짝 밖으로 금화 산더미와 왕관·에메랄드 목걸이·황동 망원경이 쏟아진 보물더미.",
     ["해적군도", "보물상자", "금화더미", "약탈품"]),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def check_forbidden(theme: str, item_id: str, ko: str, desc: str, tags: list[str]) -> None:
    assert not ENGLISH_WORD_RE.search(ko), f"{item_id}: ASCII in {ko}"
    for fw in THEME_FORBIDDEN.get(theme, ()):
        assert fw not in ko and fw not in desc and fw not in tags, f"{item_id} ({theme}) hits forbidden word {fw}"


def pack_phase7() -> None:
    assert len(BUILDINGS) + len(INTERIORS) + len(OUTDOOR_PROPS) == 60
    items = []
    for theme, bid, w, h, *_r, gmode, ko, desc, tags in BUILDINGS:
        check_forbidden(theme, bid, ko, desc, tags)
        block = (
            [[x, y] for y in range(1, h) for x in range(w) if not (y == h - 1 and x in (2, 3))]
            if gmode == "arch"
            else [[x, y] for y in range(1, h) for x in range(w)]
        )
        items.append({
            "id": bid, "name": ko, "type": "building", "w": w, "h": h, "block": block,
            "tags": [theme, *tags], "words": [ko, bid], "description": desc,
        })
    for theme, oid, _kind, _gk, w, h, up, ko, desc, tags, *_r in INTERIORS:
        check_forbidden(theme, oid, ko, desc, tags)
        eh = h + up // T
        items.append({
            "id": oid, "name": ko, "type": "prop", "w": w, "h": eh,
            "tags": [theme, "실내", *tags], "words": [ko, oid], "description": desc,
        })
    for theme, pid, _gk, w, h, ko, desc, tags in OUTDOOR_PROPS:
        check_forbidden(theme, pid, ko, desc, tags)
        items.append({
            "id": pid, "name": ko, "type": "prop", "w": w, "h": h,
            "tags": [theme, "야외", *tags], "words": [ko, pid], "description": desc,
        })

    SPEC_PATH.write_text(json.dumps({
        "packId": "fantasy-ogv2-phase7",
        "title": "마법학교·고딕저택·하늘섬·선사·설원·해적 6개 바이옴 60종 통합 팩",
        "summary": "Carbon Medium 1-pass 3/4 Wizarding World (15), Gothic Manor (15), Sky Island (8), Prehistoric (7), Snow North (8) & Pirate Isles (7) sprites",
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
        out.append((p, "structure", f"{theme}/ogv2_p7/{bid}"))
    for theme, oid, _kind, gk, w, h, up, *_r in INTERIORS:
        p = PIECES_DIR / f"{oid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T + up), f"{oid}: {im.size} != {(w * T, h * T + up)}"
        assert_no_pure_black(im, oid)
        out.append((p, gk, f"{theme}/ogv2_p7/{oid}"))
    for theme, pid, gk, w, h, *_r in OUTDOOR_PROPS:
        p = PIECES_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"{theme}/ogv2_p7/{pid}"))
    assert len(out) == 60
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Phase 7 fantasy & adventure 60 sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake_theme(theme: str, dry: bool) -> dict:
    png_path, ts_path, sh_path, rs_path, own_path, theme_ko = TARGETS[theme]
    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    rs = json.loads(rs_path.read_text(encoding="utf-8")) if rs_path else None
    own = json.loads(own_path.read_text(encoding="utf-8")) if own_path.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {"wall": "북쪽 벽면 앞 첫 바닥 줄", "floor": "실내 바닥 배치"}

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

    for t_name, bid, w, h, door_dx, door_w, gmode, ko, desc, tags in BUILDINGS:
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
                is_overhead = (gmode == "arch" and ry < h - 1)
                tid = alloc_slot(
                    f"ogv2p7:{theme}:bld:{bid}:{rx},{ry}",
                    cell, PASS if is_overhead else SOLID, "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building", "passage": "passable" if is_overhead else "solid",
                        "defaultLayer": "upper", "tags": [theme, "building", *tags, ko],
                        "source": "bundled-default", "confidence": "high",
                        "repeatability": "fixed", "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        kit_obj: dict = {
            "id": bid, "kind": "section", "name": ko, "width": w, "height": h, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": f"{theme_ko} 야외 위층 배치.",
                "tags": [theme, "building", *tags, ko],
                "role": "building", "repeatability": "fixed", "layerHome": "upper",
                "themes": [theme_ko], "origin": "ai", "confidence": "high",
                "access": [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)],
            },
        }
        if gmode != "arch":
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": door_dx, "dy": h - 1, "w": door_w, "h": 1, "note": "출입구"}]
        new_kits.append(kit_obj)

    for t_name, oid, kind, _gk, w, h, up, ko, desc, tags, use, cat, cat_ko in INTERIORS:
        if t_name != theme:
            continue
        assert rs is not None
        im = Image.open(PIECES_DIR / f"{oid}.png").convert("RGBA")
        rows_px = im.height // T
        top = -(up // T)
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
                is_walk = dy < 0
                tid = alloc_slot(
                    f"ogv2p7:{theme}:int:{oid}:{rx},{ry}",
                    cell, PASS if is_walk else SOLID, "upper",
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop", "passage": "passable" if is_walk else "solid",
                        "defaultLayer": "upper", "tags": [theme, "실내", *tags, ko],
                        "source": "bundled-default", "confidence": "high",
                        "repeatability": "fixed", "layerBacking": "none",
                    },
                )
                cells.append([rx, dy, tid, 3])
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        rs["objects"][oid] = {
            "ko": ko, "w": w, "h": h, "up": up, "kind": kind, "surface": False,
            "use": use, "desc": desc, "tags": tags, "place": PLACE[kind],
            "category": cat, "category_ko": cat_ko, "cells": cells,
        }
        new_kits.append({
            "id": oid, "kind": "section", "name": ko, "width": w, "height": rows_px, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": [theme, "실내", *tags, ko],
                "role": "prop", "repeatability": "fixed", "layerHome": "upper",
                "themes": [theme_ko], "origin": "ai", "confidence": "high",
                "snap": "wall" if kind == "wall" else "floor",
                "anchor": {"dx": 0, "dy": max(0, rows_px - 1)},
            },
        })

    for t_name, pid, _gk, w, h, ko, desc, tags in OUTDOOR_PROPS:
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
                is_solid = ry == h - 1
                tid = alloc_slot(
                    f"ogv2p7:{theme}:prop:{pid}:{rx},{ry}",
                    cell, SOLID if is_solid else PASS, "upper",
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
                "placementRules": f"{theme_ko} 야외 위층 배치.",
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

    res = {
        "tiles_before": count0, "tiles_after": count,
        "kits_added": len(new_kits),
        "room_objects_total": len(rs["objects"]) if rs else None,
        "sheet_size": list(out_sheet.size),
    }
    if not dry:
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        if rs_path and rs is not None:
            rs_path.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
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
    print("BAKED PHASE 7 OK:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if c == "pack":
        pack_phase7()
    elif c == "manifest":
        write_manifest()
    elif c == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown: {c}")
