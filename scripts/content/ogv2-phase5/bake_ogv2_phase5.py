#!/usr/bin/env python3
"""object-gen-v2 Phase 5 (60 East Asian & Silk Road Sprites) pack & bundle baker.

Includes:
  - historical-ogv2-phase5 (48 sprites):
      * 36 sengoku_edo sprites (6 Edo buildings, 18 indoor castle/ninja/forge/chaya/onsen objects
        added to BOTH sengokuEdoRoomSpec.json AND sengokuEdoTileset.json, 12 outdoor & war-camp props)
      * 12 desert_east sprites (6 Silk Road / oasis buildings + 6 bazaar / camel / palace props)
  - murim-ogv2-p5 (12 sprites):
      * Compiled strictly as oprn-store-pack/1 (tiledata/murim-ogv2-p5/dist-pack/) without touching
        murim_wuxia bundle per AGENTS.md human-selection boundary.

Usage:
  python3 scripts/content/ogv2-phase5/bake_ogv2_phase5.py pack
  python3 scripts/content/ogv2-phase5/bake_ogv2_phase5.py manifest
  python3 scripts/content/ogv2-phase5/bake_ogv2_phase5.py bake [--dry]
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

HIST_DIR = ROOT / "tiledata" / "historical-ogv2-phase5"
HIST_PIECES = HIST_DIR / "pieces"
HIST_SPEC = HIST_DIR / "spec.json"
HIST_DIST = HIST_DIR / "dist-pack"
MANIFEST_PATH = HIST_DIR / "waiver-manifest.json"
OWN_SE_PATH = HIST_DIR / "baked-sengoku.json"
OWN_DE_PATH = HIST_DIR / "baked-desert.json"
REPORT_PATH = HIST_DIR / "bake-report.json"

MURIM_DIR = ROOT / "tiledata" / "murim-ogv2-p5"
MURIM_PIECES = MURIM_DIR / "pieces"
MURIM_SPEC = MURIM_DIR / "spec.json"
MURIM_DIST = MURIM_DIR / "dist-pack"

SE_PNG = ROOT / "public" / "assets" / "sengoku-edo" / "sengoku-edo-chipset.png"
SE_TS = ROOT / "src" / "assets" / "sengokuEdoTileset.json"
SE_RS = ROOT / "src" / "assets" / "sengokuEdoRoomSpec.json"
SE_SH = ROOT / "src" / "assets" / "sengokuEdoSheet.json"

DE_PNG = ROOT / "public" / "assets" / "desert-east" / "desert-east-chipset.png"
DE_TS = ROOT / "src" / "assets" / "desertEastTileset.json"
DE_SH = ROOT / "src" / "assets" / "desertEastSheet.json"

WAIVER_BATCH_ID = "owner-ogv2-hist48-2026-11-28"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")
DE_FORBIDDEN_WORDS = (
    "봉인 제단", "제단", "봉인", "화단", "샘", "물이 솟는 돌 샘",
    "기록부", "장부", "쪽지", "두루마리", "표식", "돌무더기",
    "빛나는 파편", "샘의 심장", "비문 돌", "비문",
)

# 1) 6 Sengoku/Edo Exterior Buildings: (id, w, h, door_dx, door_w, gmode, ko, desc, tags)
SE_BUILDINGS = [
    ("se-ogv2-bld-kabuki-za", 7, 7, 3, 1, "bld", "에도 가부키 시바이고야 극장",
     "옥상 북 망루 야구라와 오색 배우 깃발, 붉은 제등·노렌이 걸린 에도 가부키 극장.",
     ["에도", "극장", "가부키", "상점가"]),
    ("se-ogv2-bld-bugyosho", 7, 6, 3, 1, "bld", "에도 부교쇼 관아 대문채",
     "카라하후 곡선 박공과 해삼벽 나마코카베 기단, 금문장 현판을 갖춘 봉행소 관아.",
     ["에도", "관아", "봉행소", "무가"]),
    ("se-ogv2-bld-watchtower-hikeshi", 3, 7, 1, 1, "bld", "에도 히노미야구라 화재 감시 망루",
     "네 기둥 목조 격자 사다리 꼭대기에 경보 반종이 매달린 에도 소방 감시탑.",
     ["에도", "망루", "화재감시"]),
    ("se-ogv2-bld-ryotei-river", 6, 6, 2, 2, "bld", "에도 강변 2층 고급 요정 료테이",
     "은은한 2층 장지문 불빛과 1층 세살 격자창·쪽빛 노렌·대나무 울타리가 어우러진 요정.",
     ["에도", "요정", "연회장", "여관"]),
    ("se-ogv2-bld-kusuri-tonya", 5, 6, 2, 1, "bld", "에도 우다츠 방화벽 약종상 마치야",
     "양옆 방화벽 우다츠와 조롱박 약방 간판, 약재 서랍장이 들여다보이는 약종 도매상.",
     ["에도", "약방", "마치야", "가게"]),
    ("se-ogv2-bld-arched-drum-bridge", 6, 3, 0, 6, "arch", "에도 주홍 칠 보주난간 무지개 북다리",
     "돌기단 위로 둥글게 솟은 주홍 칠 목조 난간과 황동 의보주 장식의 타이코바시 다리.",
     ["에도", "다리", "타이코바시"]),
]

# 2) 18 Sengoku/Edo Indoor Objects -> sengokuEdoRoomSpec.json + sengokuEdoTileset.json
# (id, kind, gate_kind, w, h_foot, up_px, ko, desc, tags, use, cat, cat_ko)
SE_INTERIORS = [
    ("se-ogv2-gold-byobu-tiger", "wall", "tall_furniture", 4, 1, 32, "성 알현실 육곡 금박 송호도 병풍",
     "금박 바탕 위 노송과 호랑이가 그려진 여섯 폭 지그재그 대광간 병풍.",
     ["성", "알현실", "병풍", "무가"], ["read"], "sengoku-castle", "성·무가"),
    ("se-ogv2-war-camp-map-table", "floor", "low_furniture", 3, 1, 16, "다이묘 군의 작전 지도상 & 군배",
     "검은 옻칠 작전 탁자 위 펼친 영지 지도와 군배 부채·지휘채가 놓인 군의상.",
     ["성", "무가", "작전탁", "군의"], ["read"], "sengoku-castle", "성·무가"),
    ("se-ogv2-tanegashima-gun-rack", "wall", "tall_furniture", 3, 1, 32, "전국 무기고 조총 다섯 자루 거치대 & 탄약궤",
     "화승총 다섯 자루를 세운 목제 총걸이와 화약통·납탄 궤짝 세트.",
     ["성", "무가", "조총", "무기고"], ["search"], "sengoku-castle", "성·무가"),
    ("se-ogv2-yumi-ya-stand", "floor", "tall_furniture", 2, 1, 32, "무가 의식용 화궁 & 전통 화살통 거치대",
     "비대칭 일본 장궁 두 활과 깃털 화살이 꽂힌 옻칠 화살통 받침.",
     ["성", "무가", "도장", "활"], ["search"], "sengoku-castle", "성·무가"),
    ("se-ogv2-chigaidana-shelf", "wall", "tall_furniture", 3, 1, 32, "쇼인즈쿠리 어긋난 장식선반 치가이다나",
     "상단 천대 미닫이장과 분재·향로·도자기가 놓인 서원조 비대칭 단차 선반.",
     ["무가", "방", "다실", "선반"], ["search"], "sengoku-wa", "방·민가"),
    ("se-ogv2-shokudai-pair", "floor", "front_prop", 2, 1, 16, "성안 단조 무쇠·황동 촛대 한 쌍",
     "세 발 무쇠 받침대 위 굵은 밀랍초 불꽃이 타오르는 실내 조명 촛대 두 기.",
     ["성", "무가", "방", "촛대"], ["light"], "sengoku-castle", "성·무가"),
    ("se-ogv2-karakuri-revolving-wall", "wall", "wall_structure", 3, 1, 32, "닌자 저택 돈덴가에시 비밀 회전벽",
     "가운데 축으로 반쯤 돌아간 회벽 패널 뒤로 수리검과 비밀 통로가 드러나는 장치벽.",
     ["닌자", "비밀통로", "회전벽", "무가"], ["open"], "sengoku-castle", "성·무가"),
    ("se-ogv2-hidden-floor-trapdoor", "floor", "low_furniture", 2, 2, 0, "닌자 방 아게다타미 비밀 바닥 은닉고",
     "들어 올린 다다미 한 장 아래 비밀 궤짝과 무구함이 숨겨진 마루 밑 은닉처.",
     ["닌자", "비밀창고", "다다미", "방"], ["open", "search"], "sengoku-wa", "방·민가"),
    ("se-ogv2-katana-forge-bellows", "floor", "low_furniture", 4, 2, 16, "도공 대장간 흙화덕 & 상자 풀무 하코후이고",
     "금줄 시메나와가 걸린 붉은 숯불 화덕과 목제 피스톤 상자 풀무가 연결된 도검 단조로.",
     ["대장간", "도검", "풀무", "화덕"], ["open"], "sengoku-shop", "가게"),
    ("se-ogv2-sword-anvil-quench", "floor", "low_furniture", 3, 1, 16, "도공 모루대 & 담금질 물배 수조",
     "통나무 받침 무쇠 모루·메망치·집게와 달군 칼날을 식히는 긴 나무 물배.",
     ["대장간", "도검", "모루"], ["open"], "sengoku-shop", "가게"),
    ("se-ogv2-katana-polishing-bench", "floor", "low_furniture", 3, 1, 16, "도검 연마 장인 숫돌 작업대",
     "단계별 천연 숫돌과 물통, 붉은 칼집·하얀 칼날이 가지런히 놓인 도검 연마대.",
     ["대장간", "도검", "연마대", "가게"], ["search"], "sengoku-shop", "가게"),
    ("se-ogv2-kaidan-tansu", "wall", "tall_furniture", 3, 1, 32, "에도 느티나무 계단식 서랍장 카이단탄스",
     "2층 다락으로 오르는 계단 아래 크고 작은 서랍과 미닫이 수납칸을 짜 넣은 계단장.",
     ["방", "민가", "여관", "계단장"], ["search"], "sengoku-wa", "방·민가"),
    ("se-ogv2-chaya-red-bench", "floor", "seat", 3, 1, 32, "찻집 주홍 양산 & 붉은 모전 평상 쇼기",
     "커다란 주홍 노다테 우산 아래 삼색 경단 쟁반과 차주전자가 놓인 붉은 모전 평상.",
     ["다실", "찻집", "평상", "경단"], ["sit"], "sengoku-cha", "다실"),
    ("se-ogv2-komodaru-stack", "wall", "container", 3, 1, 32, "양조장 짚단 청주 술통 코모다루 더미",
     "파도와 산 문양 짚 거적을 두른 청주 술통 다섯 독과 나무 되 마스잔 더미.",
     ["가게", "주류", "술통", "양조장"], ["search"], "sengoku-shop", "가게"),
    ("se-ogv2-apothecary-hyakumi", "wall", "tall_furniture", 3, 1, 32, "약방 백미단스 약재서랍장 & 약연 분쇄대",
     "황동 고리 손잡이 서랍 서른여섯 칸 약재장과 청동 약연·도자기 약단지가 놓인 조제대.",
     ["약방", "가게", "약재장"], ["search"], "sengoku-shop", "가게"),
    ("se-ogv2-sobaya-noodle-boiler", "floor", "low_furniture", 3, 1, 16, "소바집 메밀국수 가마솥 & 대나무 세이로 탑",
     "김이 모락모락 오르는 메밀 삶기 무쇠솥과 붉은 옻칠 찜판 세이로가 쌓인 조리대.",
     ["부엌", "식당", "소바", "가마솥"], ["open"], "sengoku-kitchen", "부엌"),
    ("se-ogv2-rotenburo-rock-bath", "floor", "structure", 4, 2, 16, "료칸 이끼 바위 노천온천탕",
     "이끼 낀 정원 자연석 둘레 안 유백색 온천수가 고이고 대나무 물받이와 술쟁반이 떠 있는 노천탕.",
     ["목욕", "온천", "노천탕", "여관"], ["heal"], "sengoku-bath", "목욕"),
    ("se-ogv2-shamisen-koto-corner", "floor", "low_furniture", 3, 1, 16, "연회실 오동나무 거문고 코토 & 샤미센 세트",
     "열세 개 기러기발 현주 위 현이 뻗은 오동나무 코토와 세워 둔 샤미센·발 채.",
     ["방", "연회장", "악기", "여관"], ["sit"], "sengoku-wa", "방·민가"),
]

# 3) 12 Sengoku/Edo Outdoor & Battlefield Props
SE_OUTDOOR_PROPS = [
    ("se-ogv2-kago-palanquin", "structure", 3, 2, "에도 가마꾼 목제 교자 카고",
     "굵은 어깨 장대에 매달려 나무 받침 위에 놓인 대나무 발·비단 방석 가마.",
     ["에도", "가마", "가도"]),
    ("se-ogv2-yatai-sushi-soba", "structure", 3, 3, "에도 밤거리 스시·소바 포장마차 야타이",
     "억새 지붕 아래 쪽빛 노렌과 주홍 초롱, 손님 나무 의자 둘이 놓인 길거리 포장마차.",
     ["에도", "야타이", "포장마차", "상점가"]),
    ("se-ogv2-kosatsu-noticeboard", "structure", 3, 3, "막부 기와지붕 고찰장 방시판",
     "돌기단과 검은 목책 안 기와지붕 아래 나무 포고문 패 네 장이 걸린 고찰장.",
     ["에도", "고찰장", "관아", "광장"]),
    ("se-ogv2-sekisho-barrier", "wall_structure", 4, 2, "가도 세키쇼 검문소 목책 & 삼도구 걸이",
     "검은 통나무 방어 목책 옆에 소매걸이·차걸이 세 자루 포박 무구가 세워진 관문 바리케이드.",
     ["에도", "관문", "검문소", "목책"]),
    ("se-ogv2-fire-water-tubs", "container", 2, 2, "에도 동네 방화수 큰 물통 & 마토이 깃대",
     "빗물을 받아 둔 큰 나무 방화수 통과 피라미드형 물양동이 더미·소방 마토이.",
     ["에도", "방화수", "골목"]),
    ("se-ogv2-matsuri-yagura-drum", "structure", 4, 4, "여름 마츠리 홍백막 북 망루 야구라",
     "홍백 휘장과 초롱을 두른 사각 목조 망루 위 큰 북 오다이코가 설치된 축제 무대.",
     ["에도", "마츠리", "축제", "야구라"]),
    ("se-ogv2-jinmaku-curtain", "wall_structure", 4, 2, "전국 본진 가문 문장 진막 휘장",
     "기둥에 팽팽히 친 남백 줄무늬 군영 천막 가리개와 세 기하학 가문 문장.",
     ["전국", "진영", "진막", "전장"]),
    ("se-ogv2-nobori-banner-row", "front_prop", 3, 3, "전국 군영 삼색 노보리 군기 세 폭 거치대",
     "주홍·남색·황금 바탕에 가문 표장을 수놓은 세로 군기 세 폭이 나부끼는 거치대.",
     ["전국", "진영", "군기", "전장"]),
    ("se-ogv2-kagaribi-brazier", "front_prop", 2, 2, "전국 야간 진영 삼각 무쇠 화톳불 카가리비",
     "세 발 무쇠 화로 바구니 안 장작더미가 붉은 불꽃과 불티를 피워 올리는 야경 화로.",
     ["전국", "진영", "화톳불", "조명"]),
    ("se-ogv2-bamboo-taba-shield", "wall_structure", 3, 2, "전국 철포 방어 대나무 다발 타케타바 & 방패벽",
     "조총 탄환을 막아내는 굵은 청죽 다발 둘과 옻칠 목제 세움 방패 진지.",
     ["전국", "진영", "방어벽", "전장"]),
    ("se-ogv2-horse-tether-trough", "low_furniture", 3, 2, "전국 군마 매기 말뚝 & 구유 물통·짚단",
     "전투마를 매어 두는 가로 나무 기둥과 맑은 물 구유통·건초 짚단.",
     ["전국", "진영", "마구간", "구유"]),
    ("se-ogv2-camp-war-gong", "front_prop", 2, 3, "전국 본진 청동 진종 징 & 진북 가교",
     "교차 보강 목조 틀에 청동 징과 전장 북·채가 함께 걸린 출진 신호대.",
     ["전국", "진영", "징", "북"]),
]

# 4) 12 Silk Road & Oasis Desert Items -> desert_east (ZERO words from desert-east/objects/ask.json!)
DE_BUILDINGS = [
    ("de-ogv2-bld-turquoise-madrasa", 7, 7, 3, 1, "bld", "사마르칸트 청록 돔 마드라사 학당",
     "청록 유약 양파형 대돔과 기하학 타일 아치 정문 피슈타크·쌍첨탑을 갖춘 오아시스 학당.",
     ["사막", "실크로드", "오아시스", "학당"]),
    ("de-ogv2-bld-caravanserai-inn", 7, 6, 3, 1, "bld", "실크로드 대상 숙소 2층 카라반사라이",
     "모래빛 사암 성벽과 2층 목조 격자 창 마슈라비야, 차양 상점이 늘어선 대상 여관.",
     ["사막", "실크로드", "대상숙소", "여관"]),
    ("de-ogv2-bld-hammam-bath", 6, 5, 2, 2, "bld", "오아시스 별채광 돔 공중목욕탕 함맘",
     "별 모양 채광창이 뚫린 회반죽 둥근 돔 지붕과 수증기 굴뚝·푸른 타일 입구의 목욕탕.",
     ["사막", "오아시스", "목욕탕", "함맘"]),
    ("de-ogv2-bld-astrologer-tower", 4, 7, 1, 2, "bld", "사막 황동 혼천의 천문 관측탑",
     "청금석 별자리 띠 벽면과 옥상 대형 황동 혼천의·망원경이 설치된 사암 관측탑.",
     ["사막", "천문탑", "관측탑"]),
    ("de-ogv2-bld-bazaar-vault-hall", 6, 5, 2, 2, "bld", "실크로드 붉은 벽돌 궁륭 대상점가 바자르",
     "채광 돔 지붕 아래 황동 램프와 양탄자·도자기 가게가 이어진 아케이드 시장동.",
     ["사막", "실크로드", "바자르", "시장"]),
    ("de-ogv2-bld-qanat-waterhouse", 4, 5, 1, 2, "bld", "오아시스 쌍바람탑 바드기르 수로각",
     "사막 바람을 끌어들이는 두 개의 풍탑 아래 에메랄드빛 수조가 흐르는 지하수로 정자.",
     ["사막", "오아시스", "바람탑", "수로각"]),
]

DE_PROPS = [
    ("de-ogv2-camel-resting-pack", "figure", 3, 2, "실크로드 융단 짐 꾸러미 휴식 단봉낙타",
     "기하학 무늬 안장 융단과 교역 보따리·황동 방울을 얹고 무릎 꿇어 쉬는 대상 낙타.",
     ["사막", "실크로드", "낙타", "대상"]),
    ("de-ogv2-spice-sacks-scales", "container", 3, 2, "바자르 오색 향신료 마대 & 황동 천칭저울",
     "사프란·강황·쪽빛 안료가 수북한 삼베 자루 다섯 개와 황동 양팔 저울 매대.",
     ["사막", "바자르", "향신료", "저울"]),
    ("de-ogv2-brass-tea-divan", "seat", 4, 3, "오아시스 궁전 킬림 쿠션 평상 & 황동 차주전자",
     "비단 베개와 킬림 양탄자를 깐 삼나무 평상 한가운데 황동 다기 쟁반이 놓인 다석.",
     ["사막", "오아시스", "궁전", "평상"]),
    ("de-ogv2-carpet-loom-vertical", "tall_furniture", 3, 3, "페르시아 수직 양탄자 베틀 & 오색 양모 바구니",
     "세로 날실 위에 붉고 푸른 메달리온 문양 양탄자를 짜 올리는 목제 직조 틀.",
     ["사막", "공방", "양탄자", "베틀"]),
    ("de-ogv2-oasis-noria-wheel", "structure", 3, 3, "오아시스 항아리 수차 노리아 & 사암 수로",
     "물살로 회전하며 토기 물항아리들이 높은 석조 수로로 물을 길어 올리는 목제 대형 수차.",
     ["사막", "오아시스", "수차", "수로"]),
    ("de-ogv2-sultan-canopy-throne", "seat", 3, 3, "오아시스 궁전 황금 양파돔 닫집 술탄 어좌",
     "이단 타일 단상과 네 기둥 위 황금 양파돔 닫집·에메랄드 휘장을 두른 군주 보좌.",
     ["사막", "궁전", "어좌", "왕좌"]),
]

# 5) 12 Murim Wuxia Items -> oprn-store-pack/1 ONLY (tiledata/murim-ogv2-p5/dist-pack/)
MURIM_ITEMS = [
    ("mu-ogv2-bld-sect-main-hall", "building", "무림 정파 청기와 중층 대웅보전 본당",
     "청록 유리기와 겹처마와 주홍 기둥, 정파 금자 현판과 백옥 계단을 갖춘 문파 본전.",
     ["무림", "문파", "대웅전", "본당"]),
    ("mu-ogv2-bld-inn-keshe", "building", "강호 교차로 2층 객잔 주막",
     "2층 나무 난간과 주홍 술 깃발 주렴, 1층 술독과 탁자가 보이는 강호 객잔.",
     ["무림", "강호", "객잔", "주막"]),
    ("mu-ogv2-bld-pavilion-sword", "building", "절벽 봉우리 육각 청기와 논검정",
     "백옥 난간 기단 위 여섯 붉은 기둥과 청기와 지붕 아래 돌바둑판이 놓인 검선 정자.",
     ["무림", "정자", "논검정", "산문"]),
    ("mu-ogv2-bld-scripture-tower", "building", "문파 삼층 팔각 장경각 비급탑",
     "처마 끝 풍경이 매달린 3층 팔각 흑기와 탑으로 무공 비급을 수장한 장경각.",
     ["무림", "장경각", "비급탑", "문파"]),
    ("mu-ogv2-bld-biaoju-gate", "building", "강호 무장 호송 표국 돌사자 대문채",
     "회벽 담장과 주홍 대문 좌우 돌사자상, 검은 표국 깃발이 높이 솟은 표국 정문.",
     ["무림", "표국", "대문", "강호"]),
    ("mu-ogv2-bld-elixir-hall", "building", "문파 청기와 단약방 연단각",
     "지붕 위 청동 호리병 꼭지와 연기 굴뚝, 둥근 달창과 약초 건조대를 갖춘 연단각.",
     ["무림", "단약방", "연단각", "약방"]),
    ("mu-ogv2-alchemy-pill-furnace", "prop", "삼족 쌍용귀 청동 연단로 팔괘 화덕",
     "팔괘 석단 위 청록 영기 불꽃으로 영약을 달이는 세 발 청동 연단 향로.",
     ["무림", "연단로", "단약", "화로"]),
    ("mu-ogv2-ancient-sword-stele", "prop", "고대 검총 석비 & 꽂힌 명검 제단",
     "이끼 낀 바위 언덕 위 고대 검비와 붉은 천이 감긴 보검 네 자루가 꽂힌 검총.",
     ["무림", "검총", "석비", "명검"]),
    ("mu-ogv2-eighteen-weapons-rack", "prop", "연무장 십팔반병기 종합 무구걸이",
     "언월도·창·극·쌍검·곤봉 등 십팔반 무기가 빼곡히 거치된 연무장 병기대.",
     ["무림", "도장", "연무장", "병기걸이"]),
    ("mu-ogv2-inn-wine-jars-counter", "prop", "객잔 붉은 봉인 진흙 술독 탑 & 주모 계산대",
     "붉은 천으로 입구를 봉한 소흥주 항아리 더미와 청화백자 주전자·주판이 놓인 객잔 매대.",
     ["무림", "객잔", "술독", "계산대"]),
    ("mu-ogv2-plum-blossom-poles", "prop", "경공 수련 매화장 통나무 말뚝 진",
     "낮고 높은 아홉 개 통나무 기둥 위를 뛰어넘으며 보법과 경공을 단련하는 매화장.",
     ["무림", "도장", "연무장", "매화장"]),
    ("mu-ogv2-wooden-dummy-trio", "prop", "연무장 삼인 목인장 권법 수련대",
     "가로 활주 틀에 설치된 세 기의 팔다리 목인장과 청석 모래주머니 수련구.",
     ["무림", "도장", "연무장", "목인장"]),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def pack_all() -> None:
    # 1) Pack historical-ogv2-phase5 (48 items)
    hist_items = []
    for bid, w, h, *_r, ko, desc, tags in SE_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        hist_items.append({
            "id": bid, "name": ko, "type": "building", "w": w, "h": h,
            "block": [] if bid == "se-ogv2-bld-arched-drum-bridge" else [[x, y] for y in range(1, h) for x in range(w)],
            "tags": ["sengoku-edo", *tags], "words": [ko, bid], "description": desc,
        })
    for oid, kind, _gk, w, h, up, ko, desc, tags, *_r in SE_INTERIORS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        eh = h + up // T
        hist_items.append({
            "id": oid, "name": ko, "type": "prop", "w": w, "h": eh,
            "tags": ["sengoku-edo", "실내", *tags], "words": [ko, oid], "description": desc,
        })
    for pid, _gk, w, h, ko, desc, tags in SE_OUTDOOR_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        hist_items.append({
            "id": pid, "name": ko, "type": "prop", "w": w, "h": h,
            "tags": ["sengoku-edo", "야외", *tags], "words": [ko, pid], "description": desc,
        })
    for bid, w, h, *_r, ko, desc, tags in DE_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        for fw in DE_FORBIDDEN_WORDS:
            assert fw not in ko and fw not in desc and fw not in tags, f"{bid} hits forbidden word {fw}"
        hist_items.append({
            "id": bid, "name": ko, "type": "building", "w": w, "h": h,
            "block": [[x, y] for y in range(1, h) for x in range(w)],
            "tags": ["desert-east", *tags], "words": [ko, bid], "description": desc,
        })
    for pid, _gk, w, h, ko, desc, tags in DE_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        for fw in DE_FORBIDDEN_WORDS:
            assert fw not in ko and fw not in desc and fw not in tags, f"{pid} hits forbidden word {fw}"
        hist_items.append({
            "id": pid, "name": ko, "type": "prop", "w": w, "h": h,
            "tags": ["desert-east", *tags], "words": [ko, pid], "description": desc,
        })
    assert len(hist_items) == 48
    HIST_SPEC.write_text(json.dumps({
        "packId": "historical-ogv2-phase5",
        "title": "전국·에도 & 실크로드 사막 시대극 48종 확장 팩",
        "summary": "Carbon Medium 1-pass 3/4 Edo buildings, castle/ninja/forge/onsen interiors, war camp & Silk Road oasis buildings/props (48 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": hist_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(HIST_SPEC), "--out", str(HIST_DIST), "--tiles-per-row", "24"],
        cwd=ROOT, check=True,
    )

    # 2) Pack murim-ogv2-p5 (12 items -> oprn-store-pack/1 ONLY)
    murim_spec_items = []
    for mid, typ, ko, desc, tags in MURIM_ITEMS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        im = Image.open(MURIM_PIECES / f"{mid}.png").convert("RGBA")
        assert_no_pure_black(im, mid)
        w, h = im.width // T, im.height // T
        entry: dict = {
            "id": mid, "name": ko, "type": typ, "w": w, "h": h,
            "tags": ["murim-wuxia", *tags], "words": [ko, mid], "description": desc,
        }
        if typ == "building":
            entry["block"] = [[x, y] for y in range(1, h) for x in range(w)]
        murim_spec_items.append(entry)
    assert len(murim_spec_items) == 12
    MURIM_SPEC.write_text(json.dumps({
        "packId": "murim-ogv2-p5",
        "title": "무림 강호 문파·객잔·장경각·연단로 12종 스토어 팩",
        "summary": "Carbon Medium 1-pass 3/4 Wuxia sect buildings, jianghu inn, scripture pagoda, pill furnace & martial training props (12 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": murim_spec_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(MURIM_SPEC), "--out", str(MURIM_DIST), "--tiles-per-row", "16"],
        cwd=ROOT, check=True,
    )


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for bid, w, h, *_r in SE_BUILDINGS:
        p = HIST_PIECES / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"sengoku_edo/ogv2_p5/{bid}"))
    for oid, _kind, gk, w, h, up, *_r in SE_INTERIORS:
        p = HIST_PIECES / f"{oid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T + up), f"{oid}: {im.size} != {(w * T, h * T + up)}"
        assert_no_pure_black(im, oid)
        out.append((p, gk, f"sengoku_edo/ogv2_p5/{oid}"))
    for pid, gk, w, h, *_r in SE_OUTDOOR_PROPS:
        p = HIST_PIECES / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"sengoku_edo/ogv2_p5/{pid}"))
    for bid, w, h, *_r in DE_BUILDINGS:
        p = HIST_PIECES / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"desert_east/ogv2_p5/{bid}"))
    for pid, gk, w, h, *_r in DE_PROPS:
        p = HIST_PIECES / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"desert_east/ogv2_p5/{pid}"))
    assert len(out) == 48
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Phase 5 sengoku_edo 36 + desert_east 12 = 48 sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake_sengoku(dry: bool) -> dict:
    sheet = Image.open(SE_PNG).convert("RGBA")
    ts = json.loads(SE_TS.read_text(encoding="utf-8"))
    rs = json.loads(SE_RS.read_text(encoding="utf-8"))
    own = json.loads(OWN_SE_PATH.read_text(encoding="utf-8")) if OWN_SE_PATH.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {"wall": "북쪽 벽면 앞 첫 바닥 줄", "floor": "다다미·마루 실내 배치"}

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

    for bid, w, h, door_dx, door_w, gmode, ko, desc, tags in SE_BUILDINGS:
        im = Image.open(HIST_PIECES / f"{bid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                is_walk = (gmode == "arch" and ry > 0 and ry < h - 1)
                tid = alloc_slot(
                    f"ogv2p5:se:bld:{bid}:{rx},{ry}",
                    cell,
                    PASS if is_walk else SOLID,
                    "lower" if is_walk else "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_walk else "solid",
                        "defaultLayer": "upper",
                        "tags": ["sengoku-edo", "building", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        kit_obj: dict = {
            "id": bid, "kind": "section", "name": ko, "width": w, "height": h, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "에도·전국 시대 마을 위층 배치.",
                "tags": ["sengoku-edo", "building", *tags, ko],
                "role": "building", "repeatability": "fixed", "layerHome": "upper",
                "themes": ["전국·에도"], "origin": "ai", "confidence": "high",
                "access": [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)],
            },
        }
        if gmode != "arch":
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": door_dx, "dy": h - 1, "w": door_w, "h": 1, "note": "출입구"}]
        new_kits.append(kit_obj)

    for oid, kind, _gk, w, h, up, ko, desc, tags, use, cat, cat_ko in SE_INTERIORS:
        im = Image.open(HIST_PIECES / f"{oid}.png").convert("RGBA")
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
                    f"ogv2p5:se:int:{oid}:{rx},{ry}",
                    cell,
                    PASS if is_walk else SOLID,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "passable" if is_walk else "solid",
                        "defaultLayer": "upper",
                        "tags": ["sengoku-edo", "실내", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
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
            "id": f"se-in-{oid}", "kind": "section", "name": ko, "width": w, "height": rows_px, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": ["sengoku-edo", "실내", *tags, ko],
                "role": "prop", "repeatability": "fixed", "layerHome": "upper",
                "themes": ["전국·에도"], "origin": "ai", "confidence": "high",
                "snap": "wall" if kind == "wall" else "floor",
                "anchor": {"dx": 0, "dy": max(0, rows_px - 1)},
            },
        })

    for pid, _gk, w, h, ko, desc, tags in SE_OUTDOOR_PROPS:
        im = Image.open(HIST_PIECES / f"{pid}.png").convert("RGBA")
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
                    f"ogv2p5:se:prop:{pid}:{rx},{ry}",
                    cell,
                    SOLID if is_solid else PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if is_solid else "passable",
                        "defaultLayer": "upper",
                        "tags": ["sengoku-edo", "prop", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})
        new_kits.append({
            "id": pid, "kind": "section", "name": ko, "width": w, "height": h, "tileSize": 16,
            "rows": krows, "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "에도 거리·전국 본진 야외 위층 배치.",
                "tags": ["sengoku-edo", "prop", *tags, ko],
                "role": "prop", "repeatability": "fixed", "layerHome": "upper",
                "themes": ["전국·에도"], "origin": "ai", "confidence": "high",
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
        assert nm not in existing_names, f"Name collision in sengoku_edo: {nm}"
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
        "kits_added": len(new_kits), "room_objects_total": len(rs["objects"]),
        "sheet_size": list(out_sheet.size),
    }
    if not dry:
        out_sheet.save(SE_PNG, optimize=True)
        SE_TS.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        SE_RS.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        SE_SH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        OWN_SE_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return res


def bake_desert(dry: bool) -> dict:
    sheet = Image.open(DE_PNG).convert("RGBA")
    ts = json.loads(DE_TS.read_text(encoding="utf-8"))
    own = json.loads(OWN_DE_PATH.read_text(encoding="utf-8")) if OWN_DE_PATH.exists() else {"version": 1, "cells": {}}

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

    for bid, w, h, door_dx, door_w, _gmode, ko, desc, tags in DE_BUILDINGS:
        im = Image.open(HIST_PIECES / f"{bid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2p5:de:bld:{bid}:{rx},{ry}",
                    cell, SOLID, "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building", "passage": "solid", "defaultLayer": "upper",
                        "tags": ["desert-east", "building", *tags, ko],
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
                "placementRules": "사막·실크로드 오아시스 도시 위층 배치.",
                "tags": ["desert-east", "building", *tags, ko],
                "role": "building", "repeatability": "fixed", "layerHome": "upper",
                "themes": ["사막·실크로드"], "origin": "ai", "confidence": "high",
                "access": [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)],
            },
        })

    for pid, _gk, w, h, ko, desc, tags in DE_PROPS:
        im = Image.open(HIST_PIECES / f"{pid}.png").convert("RGBA")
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
                    f"ogv2p5:de:prop:{pid}:{rx},{ry}",
                    cell, SOLID if is_solid else PASS, "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop", "passage": "solid" if is_solid else "passable",
                        "defaultLayer": "upper", "tags": ["desert-east", "prop", *tags, ko],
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
                "placementRules": "사막 바자르·오아시스 위층 배치.",
                "tags": ["desert-east", "prop", *tags, ko],
                "role": "prop", "repeatability": "fixed", "layerHome": "upper",
                "themes": ["사막·실크로드"], "origin": "ai", "confidence": "high",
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
        assert nm not in existing_names, f"Name collision in desert_east: {nm}"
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
        "kits_added": len(new_kits), "sheet_size": list(out_sheet.size),
    }
    if not dry:
        out_sheet.save(DE_PNG, optimize=True)
        DE_TS.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        DE_SH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        OWN_DE_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return res


def bake(dry: bool = False) -> None:
    for p, gk, lbl in all_manifest_entries():
        why = OG.refusal(Image.open(p).convert("RGBA"), kind=gk, context="bundle")
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘: {lbl}: {why}")

    se_res = bake_sengoku(dry)
    de_res = bake_desert(dry)
    report = {
        "batch": WAIVER_BATCH_ID,
        "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
        "sengoku_edo": se_res,
        "desert_east": de_res,
        "murim_store_pack": str(MURIM_DIST.relative_to(ROOT)),
    }
    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED PHASE 5 OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if c == "pack":
        pack_all()
    elif c == "manifest":
        write_manifest()
    elif c == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown: {c}")
