#!/usr/bin/env python3
"""Generate tiledata/wizarding-ogv2-v2/spec.json, compile oprn-store-pack/1, update seed.json, and rebuild ledger.json.

Note: Owner waivers for bundled/shared gating live separately under harness-data/object-gate/waivers/ and are tied to explicit owner decisions; this script does not write or renew waivers.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2"
PIECES_DIR = BUNDLE_DIR / "pieces"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"

ITEMS_META = [
    # WZ-W1: Castle Architecture & Cloisters (8)
    ("wz-v2-bld-great-hall", "마법학교 고딕 첨탑 대연회장 본관", "building", ["마법학교", "대연회장", "성채", "본관"], "높은 슬레이트 박공지붕과 스테인드글라스 장미창, 쌍아치 참나무 정문을 갖춘 마법학교 대연회장 외관."),
    ("wz-v2-bld-clocktower", "마법학교 황금 문자판 고딕 시계탑", "building", ["마법학교", "시계탑", "성채", "탑"], "거대한 황금 룬 시계판과 가고일 부벽, 아치 출입문이 우뚝 솟은 성채 시계탑."),
    ("wz-v2-bld-astronomy-tower", "마법학교 구리 천구의 고딕 천문탑", "building", ["마법학교", "천문탑", "관측소", "탑"], "청록색 구리 돔과 황동 천체망원경 관측 난간을 머리에 인 마법학교 최고층 천문탑."),
    ("wz-v2-bld-greenhouse", "마법학교 연철 유리 지붕 약초학 온실동", "building", ["마법학교", "온실", "약초학", "식물원"], "연철 격자 유리 지붕 너머로 푸른 마법 식물과 약초 화분이 비치는 약초학 온실 건물."),
    ("wz-v2-wall-cloister-h", "마법학교 고딕 회랑 아치 담장 가로채", "structure", ["마법학교", "회랑", "담장", "성벽"], "트레이서리 아치 창과 슬레이트 지붕을 얹은 석회암 성채 가로 회랑 담장."),
    ("wz-v2-wall-cloister-v", "마법학교 고딕 회랑 아치 담장 세로채", "structure", ["마법학교", "회랑", "담장", "성벽"], "남북으로 이어지는 슬레이트 용마루와 석회암 부벽 성채 세로 회랑 담장."),
    ("wz-v2-gate-boar-arch", "마법학교 날개 달린 멧돼지 석상 정문 아치", "building", ["마법학교", "교문", "정문", "아치"], "양쪽 석주 위에 날개 달린 청동 멧돼지 수호상을 올리고 연철 문짝을 활짝 연 교문 아치."),
    ("wz-v2-prop-viaduct-bridge", "마법학교 고딕 석조 구름다리 보도교", "structure", ["마법학교", "다리", "석교", "수로"], "이끼 낀 아치 교각과 석조 난간 사이로 판석 길이 이어지는 호수·해자 석교."),

    # WZ-W2: Hogsmeade Village & Forest Buildings (8)
    ("wz-v2-bld-honeydukes", "호그스미드 박하 지붕 마법 과자점 허니듀크", "building", ["마법학교", "호그스미드", "과자점", "상점"], "민트색 지붕과 분홍 줄무늬 차양 아래 형형색색 사탕 병이 가득 진열된 마법 과자점."),
    ("wz-v2-bld-three-broomsticks", "호그스미드 눈 덮인 박공 스리브룸스틱스 주점", "building", ["마법학교", "호그스미드", "주점", "여관"], "소복이 눈 쌓인 급경사 지붕과 세 자루 빗자루 간판, 따뜻한 호박빛 창문이 반기는 마을 여관 주점."),
    ("wz-v2-bld-tome-scroll-shop", "호그스미드 고서적 양피지 마법 서점", "building", ["마법학교", "호그스미드", "서점", "상점"], "깃펜 간판과 가죽 장정 마도서·두루마리가 쇼윈도에 쌓인 마법 서적 상점."),
    ("wz-v2-bld-joke-shop", "마법사가 보라·주황 장난감 폭죽 상점", "building", ["마법학교", "호그스미드", "장난감점", "상점"], "화려한 보라·주황 외벽과 별빛 폭죽 쇼윈도가 시선을 끄는 마법 장난감 가게."),
    ("wz-v2-bld-hagrid-hut", "금지된 숲 가장자리 호박밭 숲지기 돌오두막", "building", ["마법학교", "오두막", "숲지기", "금지된숲"], "연기 피어오르는 굴뚝과 둥근 거친 돌담, 큼지막한 호박이 놓인 숲지기 오두막."),
    ("wz-v2-bld-boathouse", "검은 호수 고딕 수문 나룻배 선착장 창고", "building", ["마법학교", "보트창고", "선착장", "검은호수"], "호수 수면 위로 고딕 석조 수문 아치와 등불 계류장이 열린 성채 보트 선착장."),
    ("wz-v2-prop-magic-boat", "검은 호수 뱃머리 등불 마법 나룻배", "prop", ["마법학교", "나룻배", "보트", "검은호수"], "뱃머리 연철 등불이 은은히 빛나는 신입생 도하용 참나무 마법 나룻배."),
    ("wz-v2-prop-thestral-carriage", "마법학교 황동 초롱 검은 무인 마차", "prop", ["마법학교", "마차", "승차장", "탈것"], "진홍 벨벳 좌석과 금테 큰 바퀴, 따뜻한 황동 초롱을 단 고풍스러운 검은 마차."),

    # WZ-W3: Quidditch Pitch & Courtyard Props (8)
    ("wz-v2-qd-tower-crimson", "퀴디치 경기장 진홍·황금 사자 응원 관람탑", "structure", ["마법학교", "퀴디치", "관람탑", "진홍"], "진홍과 황금 줄무늬 천막을 두른 높은 퀴디치 경기장 목조·석조 응원 관람탑."),
    ("wz-v2-qd-tower-emerald", "퀴디치 경기장 에메랄드·은빛 뱀 응원 관람탑", "structure", ["마법학교", "퀴디치", "관람탑", "에메랄드"], "에메랄드와 은빛 휘장을 두른 퀴디치 경기장 기숙사 응원 관람탑."),
    ("wz-v2-qd-tower-cobalt", "퀴디치 경기장 코발트·청동 독수리 응원 관람탑", "structure", ["마법학교", "퀴디치", "관람탑", "코발트"], "푸른 코발트와 청동 깃발이 펄럭이는 퀴디치 경기장 기숙사 응원 관람탑."),
    ("wz-v2-qd-tower-amber", "퀴디치 경기장 황금·흑갈 오소리 응원 관람탑", "structure", ["마법학교", "퀴디치", "관람탑", "황금"], "따뜻한 황금빛과 흑갈색 배너로 치장한 퀴디치 경기장 기숙사 응원 관람탑."),
    ("wz-v2-qd-goal-hoops", "퀴디치 경기장 황금 삼연속 득점 골대", "prop", ["마법학교", "퀴디치", "골대", "경기장"], "석조 받침대 위로 높이가 다른 세 개의 황금 원형 링이 솟은 퀴디치 득점 골대."),
    ("wz-v2-qd-trunk-rack", "퀴디치 시합 공 궤짝과 비행 빗자루 거치대", "low_furniture", ["마법학교", "퀴디치", "빗자루", "상자"], "가죽 벨트로 묶인 퀴디치 공 궤짝과 윤기 나는 비행 빗자루 네 자루 거치대."),
    ("wz-v2-prop-courtyard-fountain", "성채 안뜰 독수리·가고일 팔각 석조 분수대", "structure", ["마법학교", "분수대", "안뜰", "광장"], "팔각 석회암 수반 한가운데 날개 편 석상에서 맑은 물줄기가 솟는 성채 안뜰 분수."),
    ("wz-v2-prop-magic-streetlamp", "호그스미드 부엉이 이정표 연철 마법 가로등", "prop", ["마법학교", "가로등", "이정표", "호그스미드"], "따뜻한 황금 등불과 나무 방향 표지판 위에 흰 부엉이가 앉아 있는 연철 가로등."),

    # WZ-W4: Scottish Terrains, Black Lake & Magical Nature (8)
    ("wz-v2-ter-highland-grass", "스코틀랜드 고원 이끼 잔디 들판 바닥", "terrain", ["마법학교", "잔디", "풀밭", "바닥"], "고원 이끼와 잔풀, 작은 야생화가 자연스럽게 섞인 성채 바깥 초원 바닥."),
    ("wz-v2-ter-castle-courtyard", "마법학교 안뜰 고풍 석회암 판석 바닥", "terrain", ["마법학교", "포석", "돌길", "안뜰", "바닥"], "모서리에 살짝 이끼가 낀 따뜻한 황백색 석회암 안뜰 판석 길 바닥."),
    ("wz-v2-ter-snow-cobble", "호그스미드 눈 내린 조약돌 상점가 길", "terrain", ["마법학교", "눈길", "골목", "포석", "호그스미드"], "틈새마다 하얀 눈이 소복하게 내려앉은 호그스미드 마을 조약돌 포석 길."),
    ("wz-v2-ter-quidditch-turf", "퀴디치 경기장 줄무늬 백선 잔디 구장 바닥", "terrain", ["마법학교", "퀴디치", "잔디", "구장", "바닥"], "선명하게 깎은 초록 경기장 잔디 위로 흰 석회 경기선이 그어진 구장 바닥."),
    ("wz-v2-ter-black-lake", "검은 호수 심연 물결 수면", "terrain", ["마법학교", "검은호수", "물", "호수"], "깊고 푸른 심연 위로 은은한 청록빛 잔물결이 일렁이는 검은 호수 수면."),
    ("wz-v2-nat-whomping-willow", "교정 옹이 진 거대 커다란 버드나무", "organic", ["마법학교", "버드나무", "나무", "자연"], "굵고 옹이 진 고목 줄기와 묵직하게 늘어진 가지가 위압감을 주는 마법 버드나무."),
    ("wz-v2-nat-forbidden-pine", "금지된 숲 안개 낀 고대 전나무", "organic", ["마법학교", "전나무", "소나무", "금지된숲"], "짙푸른 침엽 층과 이끼 낀 뿌리 옆 발광 버섯이 자라는 금지된 숲 거목."),
    ("wz-v2-nat-pumpkin-patch", "숲지기 텃밭 대왕 호박 더미와 덩굴", "prop", ["마법학교", "호박밭", "호박", "텃밭"], "탐스럽게 익은 주황색 대왕 호박들과 푸른 덩굴 잎이 어우러진 텃밭 소품."),

    # WZ-W5: 6 Indoor Floors & 2 Castle Walls (8)
    ("wz-v2-in-floor-limestone", "마법학교 대연회장 밝은 석회암 실내 판석", "terrain", ["마법학교", "실내", "석회암", "바닥"], "대연회장과 성채 복도를 밝히는 따뜻한 크림빛 석회암 마름모·직교 판석 바닥."),
    ("wz-v2-in-floor-oak", "마법도서관·지팡이점 헤링본 참나무 마루", "terrain", ["마법학교", "실내", "마루", "나무바닥"], "윤기 나는 황갈색 참나무 쪽널을 엇갈려 깐 도서관·상점·주점 실내 마루."),
    ("wz-v2-in-floor-dungeon", "지하 마법약 교실 이끼 낀 슬레이트 돌바닥", "terrain", ["마법학교", "실내", "지하", "돌바닥"], "차갑고 묵직한 청회색 암석 틈새로 에메랄드 이끼 기운이 감도는 지하 교실 바닥."),
    ("wz-v2-in-floor-terracotta", "약초학 온실 적갈색 테라코타 벽돌 바닥", "terrain", ["마법학교", "실내", "온실", "벽돌바닥"], "흙기운과 풀잎 조각이 자연스럽게 어우러진 온실 전용 구운 점토 벽돌 바닥."),
    ("wz-v2-in-floor-candy-check", "허니듀크 과자점 분홍·크림 체크 타일 바닥", "terrain", ["마법학교", "실내", "과자점", "타일바닥"], "사탕 가게 분위기를 살려 주는 산뜻한 파스텔 분홍과 크림색 대리석 체크 바닥."),
    ("wz-v2-in-floor-carpet-crimson", "기숙사 휴게실 금사 문양 진홍 양탄자 바닥", "terrain", ["마법학교", "실내", "카펫", "양탄자"], "황금 마름모 문양을 촘촘히 수놓은 포근한 기숙사 휴게실·침실 진홍 융단."),
    ("wz-v2-in-wall-castle-arch", "마법학교 고딕 첨두창 석회암 실내 벽면", "structure", ["마법학교", "실내", "벽면", "성채"], "푸른 밤하늘이 비치는 고딕 스테인드글라스 창과 조각 석회암 성채 실내 벽면."),
    ("wz-v2-in-wall-portrait", "마법학교 움직이는 초상화 참나무 웨인스코팅 벽면", "structure", ["마법학교", "실내", "벽면", "초상화"], "참나무 허리판 위로 금테 액자 속 마법사 초상화가 걸린 기숙사·도서관 벽면."),

    # WZ-W6: 3 Indoor Walls, Gothic Door & Hall Props (8)
    ("wz-v2-in-wall-greenhouse", "약초학 온실 덩굴 유리창 벽돌 실내 벽면", "structure", ["마법학교", "실내", "벽면", "온실"], "붉은 벽돌 하단 위로 연철 유리창 너머 푸른 덩굴이 우거진 온실 실내 벽면."),
    ("wz-v2-in-wall-sweetshop", "허니듀크 민트·분홍 줄무늬 상점 실내 벽면", "structure", ["마법학교", "실내", "벽면", "과자점"], "민트색 세로 줄무늬 벽지와 분홍·금테 몰딩으로 꾸민 화사한 마법 과자점 벽면."),
    ("wz-v2-in-wall-dungeon", "지하 마법약 교실 초록 횃불 암석 실내 벽면", "structure", ["마법학교", "실내", "벽면", "지하"], "거친 어두운 석벽에 에메랄드빛 마법 불꽃 촛대가 걸린 지하 교실 벽면."),
    ("wz-v2-in-door-gothic", "마법학교 황동 징 박힌 고딕 아치 열린 통로문", "structure", ["마법학교", "실내", "문", "고딕문"], "석조 첨두 아치 문틀 안쪽으로 참나무 문짝이 열려 방과 방을 잇는 고딕 실내 문."),
    ("wz-v2-in-banners-four", "대연회장 사대 기숙사 문장 실크 걸개 휘장", "prop", ["마법학교", "실내", "휘장", "기숙사"], "사자·뱀·독수리·오소리 네 기숙사 금실 문장이 나란히 걸린 대연회장 벽면 휘장."),
    ("wz-v2-in-knight-armor", "성채 복도 미늘창 든 마법 판금 기사 갑옷", "tall_furniture", ["마법학교", "실내", "갑옷", "복도"], "석조 받침대 위 진홍 깃털 투구와 미늘창을 쥔 채 복도를 지키는 은빛 판금 갑주."),
    ("wz-v2-in-talking-gargoyle", "교장실 입구 날개 편 석조 수호 가고일 석상", "tall_furniture", ["마법학교", "실내", "가고일", "석상"], "암호를 말하면 길을 비켜 주는 날개 편 회백색 고딕 수호 가고일 석상."),
    ("wz-v2-in-trophy-case", "마법학교 황금 우승컵·방패 유리 트로피 진열장", "tall_furniture", ["마법학교", "실내", "트로피", "진열장"], "역대 퀴디치 우승컵과 기숙사 상패, 메달이 반짝이는 참나무 유리 진열장."),

    # WZ-W7: Classroom, Library & Hospital Wing Furniture (8)
    ("wz-v2-in-student-desk", "마법 교실 양피지·깃펜·잉크병 2인용 학생 책상", "low_furniture", ["마법학교", "실내", "책상", "교실"], "펼친 양피지 두루마리와 흰 깃펜, 주문서가 놓인 2인용 참나무 수업 책상과 벤치."),
    ("wz-v2-in-chalkboard-orrery", "마법 교실 천체 룬 칠판과 황동 혼천의 세트", "tall_furniture", ["마법학교", "실내", "칠판", "혼천의"], "별자리 룬 도형이 그려진 대형 흑칠판과 회전하는 황동 행성 모형 혼천의."),
    ("wz-v2-in-divination-table", "점술 교실 수정구슬과 찻잔 벨벳 원형 탁자", "low_furniture", ["마법학교", "실내", "수정구슬", "점술"], "금술 달린 진홍 벨벳 덮개 위로 푸른 빛 수정구슬과 찻잎 점 찻잔이 놓인 원탁."),
    ("wz-v2-in-boggart-wardrobe", "방어술 교실 거울 문짝 고풍 마호가니 옷장", "tall_furniture", ["마법학교", "실내", "옷장", "교실"], "깎은 빗면 거울과 황동 열쇠 구멍이 달린 묵직한 고풍 보가트 실습 옷장."),
    ("wz-v2-in-library-reading", "마법도서관 녹색 갓 램프와 마도서 열람 책상", "low_furniture", ["마법학교", "실내", "열람대", "도서관"], "에메랄드 유리 갓 스탠드 불빛 아래 두꺼운 마법서와 책더미가 놓인 도서관 열람상."),
    ("wz-v2-in-infirmary-bed", "성채 병동 흰 연철 프레임 새하얀 입원 침대", "low_furniture", ["마법학교", "실내", "병동", "침대"], "황동 구슬 장식 흰 철제 프레임에 빳빳한 흰 시트와 담요를 정돈한 병동 침대."),
    ("wz-v2-in-folding-screen", "성채 병동 금빛 별문양 삼폭 가림막 병풍", "tall_furniture", ["마법학교", "실내", "병풍", "병동"], "환자 침상을 아늑하게 가려 주는 크림색 천과 참나무 틀의 3폭 접이식 가림막."),
    ("wz-v2-in-herb-planter", "약초학 온실 발광 약초와 덩굴 긴 재배 화단", "low_furniture", ["마법학교", "실내", "온실", "화단"], "붉은 벽돌과 나무 틀 안에 푸른 약초와 빛나는 황금 열매 덩굴이 자라는 긴 화단."),

    # WZ-W8: Common Room, Dorm, Honeydukes & Tavern Furniture (8)
    ("wz-v2-in-plush-sofa", "기숙사 휴게실 단추 누빔 진홍 벨벳 쿠션 소파", "low_furniture", ["마법학교", "실내", "소파", "휴게실"], "벽난로 앞에 놓기 좋은 황금 쿠션과 진홍 단추 누빔 벨벳 3인용 푹신한 소파."),
    ("wz-v2-in-wizard-chess", "기숙사 휴게실 움직이는 석상 마법사 체스 탁자", "low_furniture", ["마법학교", "실내", "체스", "휴게실"], "대리석 체스판 위에서 홍·백 기사 말들이 살아 움직이는 호두나무 게임 탁자."),
    ("wz-v2-in-steamer-trunk", "기숙사 황동 장식 마법 학기 트렁크와 부엉이 새장", "low_furniture", ["마법학교", "실내", "트렁크", "기숙사"], "기숙사 목도리와 책이 삐져나온 가죽 학기 트렁크 위에 흰 올빼미 황동 새장을 얹은 짐."),
    ("wz-v2-in-mirror-erised", "소망을 비추는 황금 박공 조각 전신 거울", "tall_furniture", ["마법학교", "실내", "거울", "소망의거울"], "고대 명문이 새겨진 화려한 황금 첨탑 테두리와 발톱 받침을 갖춘 신비한 전신 거울."),
    ("wz-v2-in-candy-shelves", "허니듀크 색색 유리병 사탕·초콜릿 진열 선반", "tall_furniture", ["마법학교", "실내", "과자점", "진열장"], "민트색 목조 장식장 가득 온갖 맛 강낭콩 젤리 병과 개구리 초콜릿 상자가 진열된 선반."),
    ("wz-v2-in-candy-table", "허니듀크 줄무늬 식탁보 사탕 바구니 시식 매대", "low_furniture", ["마법학교", "실내", "과자점", "진열대"], "분홍·크림 줄무늬 식탁보 위에 막대사탕 병과 케이크 상자를 풍성히 올린 중앙 매대."),
    ("wz-v2-in-butterbeer-bar", "스리브룸스틱스 오크통 거품 버터맥주 바 카운터", "tall_furniture", ["마법학교", "실내", "주점", "카운터"], "참나무 맥주통 탭과 거품 넘치는 버터맥주 잔들이 늘어선 호그스미드 주점 바 카운터."),
    ("wz-v2-in-tavern-booth", "스리브룸스틱스 황동 등불과 버터맥주 목조 부스석", "low_furniture", ["마법학교", "실내", "주점", "식탁"], "등받이 긴 나무 벤치 사이 참나무 식탁 위 거품 가득한 버터맥주 잔이 놓인 주점 좌석."),
]

WALKABLE_GROUND_IDS = {
    "wz-v2-ter-highland-grass",
    "wz-v2-ter-castle-courtyard",
    "wz-v2-ter-snow-cobble",
    "wz-v2-ter-quidditch-turf",
    "wz-v2-in-floor-limestone",
    "wz-v2-in-floor-oak",
    "wz-v2-in-floor-dungeon",
    "wz-v2-in-floor-terracotta",
    "wz-v2-in-floor-candy-check",
    "wz-v2-in-floor-carpet-crimson",
}


def compute_placement(pid: str, kind: str, w: int, h: int) -> tuple[str | None, list[list[int]]]:
    if pid in WALKABLE_GROUND_IDS:
        return "ground", []
    if kind == "terrain":
        # Black lake water blocks every cell
        return None, [[x, y] for y in range(h) for x in range(w)]
    if pid == "wz-v2-prop-viaduct-bridge":
        # North/south stone parapets block; center deck row (y=1) is walkable across water
        return None, [[x, y] for y in (0, h - 1) for x in range(w)]
    if pid == "wz-v2-gate-boar-arch":
        # Outer winged-boar stone piers block; central archway (x=2..3) is walkable
        return None, [[x, y] for y in range(h - 2, h) for x in (0, 1, 4, 5)]
    if pid in ("wz-v2-in-door-gothic", "wz-v2-in-banners-four"):
        # Partition doorway and high wall-hanging banners do not block floor movement
        return None, []
    return None, [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]


GATE_KIND_MAP = {
    "building": "structure",
    "structure": "structure",
    "terrain": "terrain",
    "organic": "organic",
    "prop": "front_prop",
    "low_furniture": "low_furniture",
    "tall_furniture": "tall_furniture",
}


def main() -> None:
    if len(ITEMS_META) != 64:
        raise RuntimeError(f"Expected 64 items, got {len(ITEMS_META)}")
    items = []
    for pid, ko_name, kind, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        if not png.is_file():
            raise RuntimeError(f"Missing {png}")
        OG.require_pass(str(png), kind=GATE_KIND_MAP[kind], context="bundle", label=f"wizarding_world/v2/{pid}")
        im = Image.open(png).convert("RGBA")
        w, h = im.width // 16, im.height // 16
        place, block = compute_placement(pid, kind, w, h)
        entry = {
            "id": pid,
            "name": ko_name,
            "type": kind,
            "w": w,
            "h": h,
            "tags": tags,
            "words": [ko_name, pid],
            "description": desc,
            "block": block,
        }
        if place:
            entry["place"] = place
        items.append(entry)

    spec_doc = {
        "packId": "wizarding-ogv2-v2",
        "title": "마법학교·호그스미드 v2 전면 리뉴얼 64종 스토어 팩",
        "summary": "Carbon Medium 1-pass 3/4 Gothic castle exteriors, Hogsmeade shops, Quidditch towers/pitch, Highland/Black Lake terrains, 6 distinct indoor floors, 5 indoor walls, and 20 academy/shop furnishings (64 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {SPEC_PATH} ({len(items)} items)")

    dist_dir = BUNDLE_DIR / "dist-pack"
    with tempfile.TemporaryDirectory(prefix="dist-pack-stage-", dir=str(BUNDLE_DIR)) as tmp_str:
        stage_out = Path(tmp_str) / "dist-pack"
        subprocess.run(
            ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH.relative_to(ROOT)), "--out", str(stage_out.relative_to(ROOT))],
            cwd=ROOT,
            check=True,
        )
        if not (stage_out / "manifest.json").is_file():
            raise RuntimeError("Pack failed to produce manifest.json in staging directory")
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        shutil.move(str(stage_out), str(dist_dir))

    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    seed["batches"] = [b for b in seed["batches"] if b["id"] != "wizarding-ogv2-v2"]
    seed["batches"].append({
        "id": "wizarding-ogv2-v2",
        "spec": "tiledata/wizarding-ogv2-v2/spec.json",
        "piecesDir": "tiledata/wizarding-ogv2-v2/pieces",
        "packDir": "tiledata/wizarding-ogv2-v2/dist-pack",
        "count": 64,
    })
    SEED_PATH.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Updated harness-data/object-gen-v2/seed.json (+wizarding-ogv2-v2)")

    subprocess.run(["npm", "run", "-s", "harness", "--", "object-gen-v2", "ledger"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
