#!/usr/bin/env python3
"""object-gen-v2 Phase 3 (60 Modern Campus Sprites) pack & bundle baker.

Includes:
  - 12 Korean high-school & university exterior buildings (mc-ogv2-bld-kr-*)
  - 36 Specialty classroom, science/IT lab, art/music/broadcast, cafeteria/maejeom,
       library/study/staff/infirmary, gym/stage/dorm, and lecture/goods interior objects
       (added to BOTH modernCampusRoomSpec.json AND modernCampusTileset.json!)
  - 12 Outdoor campus festival (대동제), graduation photo zone, sports field,
       weather station (백엽상), greenhouse & shuttle stop props

Usage:
  python3 scripts/content/ogv2-phase3/bake_ogv2_phase3_campus.py pack
  python3 scripts/content/ogv2-phase3/bake_ogv2_phase3_campus.py manifest
  python3 scripts/content/ogv2-phase3/bake_ogv2_phase3_campus.py bake [--dry]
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

BATCH_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-campus" / "modern-campus-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCampusTileset.json"
RS_PATH = ROOT / "src" / "assets" / "modernCampusRoomSpec.json"
SH_PATH = ROOT / "src" / "assets" / "modernCampusSheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-campus" / "bake-pins.json"

WAIVER_BATCH_ID = "owner-ogv2-campus60-2026-11-28"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# 1) 12 Campus Buildings: (id, w, h, door_dx, door_w, gate_mode, ko, desc, tags)
# gate_mode="arch" -> bottom row transparent middle tiles stay walkable!
CAMPUS_BUILDINGS = [
    ("mc-ogv2-bld-kr-highschool", 10, 9, 4, 2, "bld", "한국 인문계 버들고등학교 본관",
     "녹색 우레탄 방수 옥상·노란 물탱크와 원형 시계 박공, 성실·창의 교훈 현판과 태극기가 걸린 4층 고등학교 본관.",
     ["학교", "고등학교", "본관", "교사동"]),
    ("mc-ogv2-bld-kr-science-wing", 7, 8, 3, 1, "bld", "한국 천문돔 과학실험관 별관",
     "은빛 반구형 천문대 관측 돔과 태양광 발전판이 얹힌 3층 과학실험관 별관.",
     ["학교", "대학교", "과학관", "천문대"]),
    ("mc-ogv2-bld-kr-art-music-hall", 7, 8, 3, 1, "bld", "한국 북창채광 예체능 실기관",
     "톱니형 북창 천창과 다채로운 타일 벽화, 아치형 실기실 창을 갖춘 예체능관.",
     ["학교", "대학교", "예체능관", "미술관", "음악관"]),
    ("mc-ogv2-bld-kr-maejeom-pavilion", 5, 5, 2, 1, "bld", "한국 학교 매점·쉼터 파빌리온",
     "초록 골강판 지붕과 줄무늬 어닝, 아이스크림 냉동고와 매점 간판을 갖춘 학내 매점동.",
     ["학교", "매점", "파빌리온"]),
    ("mc-ogv2-bld-kr-amphitheater-stage", 8, 5, 3, 2, "bld", "한국 대학 청춘대동제 노천극장 무대",
     "백색 막구조 대지붕과 조명 트러스, 청춘대동제 현수막이 걸린 야외 노천극장 무대.",
     ["대학교", "노천극장", "야외무대", "축제"]),
    ("mc-ogv2-bld-kr-univ-gate", 8, 6, 3, 2, "arch", "한국 버들대학교 화강석 상징 정문",
     "가운데 통로로 걸어 드나드는 화강석 조형 상징 정문과 경비초소·교명 현판.",
     ["대학교", "정문", "교문"]),
    ("mc-ogv2-bld-kr-engineering", 9, 9, 4, 1, "bld", "한국 공과대학 첨단연구관",
     "클린룸 배기 설비 옥상과 알루미늄 수직 루버·유리 커튼월 외벽을 갖춘 4층 공학관.",
     ["대학교", "공학관", "연구동"]),
    ("mc-ogv2-bld-kr-law-humanities", 9, 9, 4, 1, "bld", "한국 담쟁이 고딕 인문사회관",
     "슬레이트 박공 도머 지붕과 담쟁이 덩굴이 감싼 화강석 아치창 인문관.",
     ["대학교", "인문관", "법학관"]),
    ("mc-ogv2-bld-kr-student-plaza", 8, 8, 3, 2, "bld", "한국 테라스형 대학 학생회관",
     "목재 파라솔 옥상 테라스와 대형 유리 아트리움, 동아리 세로 현수막이 걸린 학생회관.",
     ["대학교", "학생회관", "복지관"]),
    ("mc-ogv2-bld-kr-central-lib", 10, 9, 4, 2, "bld", "한국 피라미드 천창 대학 중앙도서관",
     "푸른 유리 피라미드 채광창 옥상과 수직 석재 차양 핀·대계단을 갖춘 대학 중앙도서관.",
     ["대학교", "중앙도서관", "도서관"]),
    ("mc-ogv2-bld-kr-indoor-arena", 9, 7, 4, 1, "bld", "한국 아치형 대학 실내체육관",
     "은빛 원통 아치 지붕과 고창 채광띠, 체육 엠블럼 현판을 갖춘 실내체육관.",
     ["대학교", "학교", "체육관", "실내체육관"]),
    ("mc-ogv2-bld-kr-dorm-tower", 7, 10, 3, 1, "bld", "한국 대학 신축 생활관 기숙사",
     "태양열 집열판·빨래 건조 옥상과 무인택배함 로비를 갖춘 6층 대학 기숙사 생활관.",
     ["대학교", "기숙사", "생활관"]),
]

# 2) 36 Campus Interior Objects:
# (id, kind, gate_kind, w_tiles, h_foot, up_px, ko, desc, tags, use, cat, cat_ko)
CAMPUS_INTERIORS = [
    # Science & IT Labs (6)
    ("mc-ogv2-chem-fume-hood", "wall", "tall_furniture", 3, 1, 32, "화학실험실 배기 흄후드 시약대",
     "안전유리 셔터 안 삼각플라스크·증류 기구와 하단 시약 보관함을 갖춘 실험실 배기 후드.",
     ["과학실", "이과실", "화학실", "실험대"], ["use"], "campus-lab", "과학·전산실"),
    ("mc-ogv2-sci-lab-island", "floor", "low_furniture", 3, 1, 16, "과학실 흑석 실험 아일랜드 테이블",
     "쌍구 수전과 현미경·알코올램프·색색 시약 플라스크가 놓인 과학실 중앙 실험대.",
     ["과학실", "이과실", "실험대", "책상"], ["use"], "campus-lab", "과학·전산실"),
    ("mc-ogv2-bio-skeleton-case", "wall", "tall_furniture", 2, 1, 32, "생물실 인체골격 모형 & 표본 진열장",
     "이동식 스탠드 인체골격 모형과 유리병 생물 표본·현미경이 진열된 원목 과학장.",
     ["과학실", "생물실", "표본장"], ["read"], "campus-lab", "과학·전산실"),
    ("mc-ogv2-coding-desk-row", "floor", "low_furniture", 3, 1, 16, "컴퓨터실 와이드 모니터 코딩 책상열",
     "어두운 코드 편집 화면이 켜진 모니터 3대와 파란 메쉬 의자가 정렬된 전산 실습석.",
     ["컴퓨터실", "전산실", "강의실", "책상"], ["sit", "use"], "campus-lab", "과학·전산실"),
    ("mc-ogv2-maker-3dprinter-bench", "wall", "low_furniture", 3, 1, 16, "메이커실 삼차원프린터·로봇 작업대",
     "챔버형 삼차원프린터와 인두기·소형 바퀴 로봇·타공판 공구걸이가 갖춰진 제작 실습대.",
     ["메이커실", "공학관", "실습실", "작업대"], ["use"], "campus-lab", "과학·전산실"),
    ("mc-ogv2-campus-server-rack", "wall", "tall_furniture", 2, 1, 32, "전산실 유리도어 서버·연산랙 캐비닛",
     "녹색·청록 상태 표시등이 점멸하는 고밀도 서버 블레이드 랙 캐비닛 2연속.",
     ["전산실", "공학관", "서버랙"], ["use"], "campus-lab", "과학·전산실"),

    # Art, Pottery, Music & Broadcast (6)
    ("mc-ogv2-art-sink-canvas-rack", "wall", "low_furniture", 3, 1, 16, "미술실 붓세척 싱크대 & 화판 건조대",
     "물감 묻은 팔레트와 2조 스테인리스 개수대, 캔버스 화판이 꽂힌 원목 건조 선반.",
     ["미술실", "예체능관", "싱크대", "화판"], ["use"], "campus-arts", "예체능·방송실"),
    ("mc-ogv2-pottery-wheel-kiln", "floor", "low_furniture", 3, 1, 16, "도예실 전동물레 & 팔각 전기가마",
     "점토 도자기를 빚는 전동물레·의자와 디지털 온도조절 팔각 상부개폐 전기가마.",
     ["미술실", "도예실", "물레", "가마"], ["use"], "campus-arts", "예체능·방송실"),
    ("mc-ogv2-grand-piano-stage", "floor", "low_furniture", 3, 2, 16, "음악실 콘서트 그랜드피아노 & 양단자",
     "붉은 테두리 카펫 위 황금 현 프레임이 드러난 그랜드피아노와 2인 피아노 의자.",
     ["음악실", "강당", "피아노", "악기"], ["use"], "campus-arts", "예체능·방송실"),
    ("mc-ogv2-band-drum-amps", "floor", "tall_furniture", 3, 2, 16, "밴드부 5기통 드럼세트 & 기타앰프 스택",
     "심벌즈 5기통 드럼세트와 대형 진공관 기타 앰프 스택·일렉트릭 기타 거치대.",
     ["동아리방", "음악실", "드럼", "앰프"], ["use"], "campus-arts", "예체능·방송실"),
    ("mc-ogv2-broadcast-mixer-desk", "floor", "low_furniture", 3, 1, 16, "방송실 다채널 음향·영상 믹서 콘솔",
     "다채널 페이더 믹서와 프리뷰 모니터 2대, 콘덴서 붐 마이크가 설치된 교내 방송 데스크.",
     ["방송실", "스튜디오", "콘솔", "책상"], ["use"], "campus-arts", "예체능·방송실"),
    ("mc-ogv2-broadcast-onair-wall", "hang", "wall_mounted", 2, 0, 0, "방송실 방음 조망창 & 방송중 표시등",
     "붉은 방송중 조명 사인 아래 흡음재 프레임으로 마감된 이중 방음 스튜디오 유리창.",
     ["방송실", "복도", "방음창"], ["read"], "campus-arts", "예체능·방송실"),

    # Cafeteria & Maejeom (6)
    ("mc-ogv2-geupsik-bain-marie", "floor", "low_furniture", 4, 1, 16, "급식실 스테인리스 5찬 보온 배식대",
     "유리 위생 가림막과 식판 레일, 흰밥·떡볶이·돈가스·나물·국 바트가 담긴 학교 배식대.",
     ["급식실", "학생식당", "배식대"], ["counter"], "campus-cafeteria", "급식실·매점"),
    ("mc-ogv2-geupsik-sterilizer", "wall", "tall_furniture", 2, 1, 32, "급식실 자외선 수저·식판 소독기 & 국통",
     "보랏빛 자외선 살균등이 켜진 대용량 스텐 식판·컵 소독기와 보온 육수통.",
     ["급식실", "학생식당", "소독기"], ["open"], "campus-cafeteria", "급식실·매점"),
    ("mc-ogv2-geupsik-tray-return", "wall", "low_furniture", 3, 1, 16, "급식실 잔반통·식판 퇴식구 컨베이어",
     "파란 잔반 투입구와 수저통, 스테인리스 식판이 실려 이동하는 롤러 퇴식 창구.",
     ["급식실", "학생식당", "퇴식구"], ["use"], "campus-cafeteria", "급식실·매점"),
    ("mc-ogv2-maejeom-bread-shelf", "wall", "tall_furniture", 3, 1, 16, "학교 매점 단팥빵·과자·컵라면 진열대",
     "피자빵·크림빵·봉지과자·컵라면과 노란 가격표가 빼곡히 진열된 교내 매점 선반.",
     ["매점", "학교", "진열대"], ["search"], "campus-cafeteria", "급식실·매점"),
    ("mc-ogv2-maejeom-drink-micro", "wall", "tall_furniture", 3, 1, 32, "학교 매점 음료냉장고 & 전자레인지 2단대",
     "바나나우유·주스가 가득 찬 유리문 냉장고와 전자레인지 2대·컵라면 온수기 카운터.",
     ["매점", "기숙사", "냉장고", "전자레인지"], ["search", "use"], "campus-cafeteria", "급식실·매점"),
    ("mc-ogv2-student-kiosk-bar", "floor", "low_furniture", 3, 1, 16, "학생식당 무인 식권발매기 & 커피 픽업바",
     "터치식 식권발매 키오스크와 에스프레소 머신·테이크아웃 음료가 놓인 학내 카페 바.",
     ["학생식당", "학생회관", "키오스크", "카페"], ["counter"], "campus-cafeteria", "급식실·매점"),

    # Library, Night Study, Staff Room & Infirmary (6)
    ("mc-ogv2-lib-rfid-gates", "floor", "low_furniture", 3, 1, 16, "도서관 도난방지 보안게이트 & 자동대출기",
     "투명 아크릴 센서 보안게이트 한 쌍과 터치스크린 도서 무인 대출반납기.",
     ["도서관", "중앙도서관", "게이트", "대출기"], ["use"], "campus-library", "도서관·자습실"),
    ("mc-ogv2-lib-compact-stacks", "floor", "tall_furniture", 3, 2, 16, "도서관 핸들식 이동형 모빌랙 보존서가",
     "바닥 레일 위 회전 핸들이 달린 고밀도 이동식 철제·원목 보존서고 책장.",
     ["도서관", "중앙도서관", "책장", "모빌랙"], ["read", "search"], "campus-library", "도서관·자습실"),
    ("mc-ogv2-yaja-carrel-row", "wall", "tall_furniture", 3, 1, 16, "자율학습실 3연속 칸막이 정독실 책상",
     "높은 원목 측판 칸막이와 개별 독서등·문제집 더미를 갖춘 야간자율학습 정독실 책상.",
     ["정독실", "도서관", "자습실", "책상"], ["sit", "read"], "campus-library", "도서관·자습실"),
    ("mc-ogv2-staff-island-4", "floor", "low_furniture", 4, 2, 16, "교무실 4인 대면 교사 파티션 책상조",
     "메모지 파티션과 모니터 4대, 채점 시험지·출석부 더미가 쌓인 교무실 교사 책상 섬.",
     ["교무실", "행정실", "책상"], ["sit", "read"], "campus-staff", "교무실·보건·상담"),
    ("mc-ogv2-infirmary-curtain-beds", "wall", "low_furniture", 4, 2, 16, "보건실 민트 커튼 칸막이 안정침상 2연속",
     "천장 레일 민트색 가림 커튼과 체온계 협탁이 갖춰진 보건실 2인 침상.",
     ["보건실", "침대", "커튼"], ["sleep"], "campus-staff", "교무실·보건·상담"),
    ("mc-ogv2-counseling-tea-set", "floor", "low_furniture", 3, 1, 16, "진로상담실 원목 찻상 & 패브릭 안락의자",
     "따뜻한 러그 위 찻잔 트레이 원목 원탁과 세이지그린 1인 안락의자 한 쌍.",
     ["상담실", "교무실", "학생회관", "소파"], ["sit"], "campus-staff", "교무실·보건·상담"),

    # Gym, Stage, Club & Dorm (6)
    ("mc-ogv2-gym-vault-ballcage", "floor", "low_furniture", 3, 1, 16, "체육관 6단 목재 뜀틀 & 농구공 보관카트",
     "파란 착지 매트 위 6단 원목 뜀틀과 농구공·배구공이 가득 담긴 철망 바퀴 카트.",
     ["체육관", "강당", "뜀틀", "농구공"], ["use"], "campus-gym", "체육관·강당·기숙사"),
    ("mc-ogv2-gym-wall-pads-hoop", "wall", "tall_furniture", 3, 1, 32, "체육관 강화유리 벽부착 농구골대 & 안전매트",
     "파란 벽면 보호 패드 3폭 위로 돌출된 강화유리 백보드 농구 링.",
     ["체육관", "농구골대", "안전매트"], ["use"], "campus-gym", "체육관·강당·기숙사"),
    ("mc-ogv2-stage-podium-flag", "wall", "tall_furniture", 4, 1, 32, "강당 벨벳 무대막·태극기·교장 훈화 연단",
     "주홍 주름 벨벳 커튼과 액자형 태극기, 축하 화환과 원목 연단이 갖춰진 강당 무대 중앙.",
     ["강당", "체육관", "연단", "태극기"], ["read"], "campus-gym", "체육관·강당·기숙사"),
    ("mc-ogv2-clubroom-clutter-set", "wall", "low_furniture", 3, 1, 16, "동아리방 가죽소파·통기타·트로피 선반",
     "쿠션 가죽 소파와 스탠드 통기타, 전기포트·트로피·박스가 얹힌 철제 랙 세트.",
     ["동아리방", "학생회관", "소파", "기타"], ["sit", "search"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-dorm-washer-tower", "wall", "tall_furniture", 2, 1, 32, "기숙사 공용 코인 드럼세탁·건조기 2열 타워",
     "동전·카드 결제기가 달린 상하 2단 대용량 드럼세탁기·건조기 타워 2연속.",
     ["기숙사", "생활관", "세탁기"], ["use"], "campus-gym", "체육관·강당·기숙사"),
    ("mc-ogv2-dorm-lobby-gate-locker", "floor", "low_furniture", 3, 1, 16, "기숙사 로비 출입 스피드게이트 & 무인택배함",
     "생체인식 유리 날개 출입 게이트와 주황·회색 전자식 무인택배 보관함.",
     ["기숙사", "생활관", "로비", "택배함"], ["open"], "campus-gym", "체육관·강당·기숙사"),

    # Lecture, Seminar, Goods & Admin (6)
    ("mc-ogv2-tiered-lecture-arc", "floor", "low_furniture", 4, 1, 16, "대학 대강의실 계단식 곡면 강의책상 4인석",
     "노트북·전공서가 놓인 곡면 원목 테이블과 접이식 남색 강의실 의자 4석.",
     ["대강의실", "강의실", "대학교", "책상"], ["sit", "read"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-smart-e-podium", "floor", "low_furniture", 3, 1, 16, "대학 대형 전자칠판 & 스마트 전자교탁",
     "원형·막대 차트가 띄워진 대형 스마트 칠판과 터치 모니터 내장 전자교탁.",
     ["대강의실", "강의실", "전자칠판", "교탁"], ["read", "use"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-seminar-u-table", "floor", "low_furniture", 4, 2, 16, "대학원 세미나·학생회 원목 대회의탁자",
     "노트북·물병·명패가 정돈된 월넛 대회의 테이블과 회전 의자 6석.",
     ["세미나실", "학생회관", "회의실", "탁자"], ["sit"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-campus-goods-display", "wall", "tall_furniture", 3, 1, 32, "대학 기념품샵 과잠바·마스코트 진열장",
     "남백·적백 배색 대학 야구점퍼 과잠 2벌과 마스코트 인형·노트가 전시된 굿즈 매대.",
     ["학생회관", "기념품점", "과잠", "진열장"], ["search"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-cert-kiosk-duo", "wall", "tall_furniture", 2, 1, 16, "학사지원팀 무인 재학·성적증명서 발급기 2연속",
     "대학 엠블럼과 증명서 출력구를 갖춘 무인 민원·성적증명 발급 키오스크 2대.",
     ["행정실", "학생회관", "도서관", "키오스크"], ["use"], "campus-club", "동아리·강의·학사"),
    ("mc-ogv2-grad-gown-rack", "floor", "low_furniture", 3, 1, 16, "학위수여식 학사복 행거 & 학사모·꽃다발 선반",
     "남색·금색 학위 가운이 걸린 이동식 행거와 학사모·졸업 꽃다발이 놓인 선반.",
     ["강당", "학생회관", "졸업식", "학사모"], ["search"], "campus-club", "동아리·강의·학사"),
]

# 3) 12 Outdoor Campus Props: (id, gate_kind, mode, w, h, ko, desc, tags)
CAMPUS_OUTDOOR_PROPS = [
    ("mc-ogv2-fest-tent-booth", "structure", "prop", 3, 3, "대학 대동제 하얀 몽골텐트 동아리 부스",
     "만국기와 축제 현수막이 걸린 흰 몽골텐트 아래 홍보물 테이블·아이스박스가 놓인 축제 부스.",
     ["대학교", "축제", "동아리", "부스", "천막"]),
    ("mc-ogv2-fest-snack-cart", "low_furniture", "prop", 3, 2, "대학 축제 파라솔 닭꼬치·솜사탕 먹거리 매대",
     "노랑·주홍 줄무늬 파라솔 아래 닭꼬치·회오리감자 철판과 파스텔 솜사탕 기계가 놓인 먹거리 수레.",
     ["대학교", "축제", "간식", "매대"]),
    ("mc-ogv2-grad-photo-wall", "structure", "prop", 3, 3, "졸업식 축하 풍선아치 야외 포토존 단상",
     "풍선 아치와 졸업축하 배경판, 학사모 곰 마스코트 등신대와 꽃다발 레드카펫 포토존.",
     ["대학교", "학교", "졸업식", "포토존"]),
    ("mc-ogv2-welcome-arch-banner", "structure", "arch4x3", 4, 3, "캠퍼스 신입생 환영·대동제 대형 트러스 아치",
     "기둥 사이로 학생들이 지나다니는 남색·금색 환영 현수막 트러스 아치문.",
     ["대학교", "환영", "축제", "아치"]),
    ("mc-ogv2-amphitheater-step-bench", "low_furniture", "prop", 3, 2, "노천극장 2단 화강석·원목 계단 관람석",
     "백팩과 전공책·테이크아웃 커피컵이 놓인 노천극장 2단 원목 스탠드 벤치.",
     ["대학교", "노천극장", "벤치", "스탠드"]),
    ("mc-ogv2-campus-mobility-dock", "low_furniture", "prop", 3, 2, "캠퍼스 태양광 공유자전거·전동킥보드 거치소",
     "태양광 대여 단말기와 공유자전거 2대·전동킥보드 2대가 거치된 교내 모빌리티 스테이션.",
     ["대학교", "자전거", "킥보드", "거치대"]),
    ("mc-ogv2-track-hurdles-pair", "low_furniture", "prop", 2, 2, "학교 운동장 육상 트랙 허들 & 라바콘 세트",
     "청백 스트라이프 육상 허들 2기와 주황 트랙 안전콘.",
     ["운동장", "체육", "허들"]),
    ("mc-ogv2-baseball-backstop", "structure", "prop", 3, 3, "학교 운동장 철망 야구 백네트 & 배트 거치대",
     "곡면 철망 백네트 케이지와 홈플레이트, 알루미늄 야구배트·헬멧 거치대.",
     ["운동장", "야구", "백네트"]),
    ("mc-ogv2-tennis-net-umpire", "low_furniture", "prop", 4, 2, "캠퍼스 테니스·배드민턴 코트 네트 & 심판석",
     "흰 상단 테이프 코트 네트와 초록 그늘막이 달린 높은 심판 의자.",
     ["운동장", "테니스", "배드민턴", "네트"]),
    ("mc-ogv2-weather-stevenson-box", "low_furniture", "prop", 2, 2, "학교 과학동산 흰색 루버 백엽상 & 우량계",
     "계단 받침 위 하얀 백엽상 기상관측함과 풍속계·원통형 우량계.",
     ["학교", "과학동산", "백엽상"]),
    ("mc-ogv2-botany-greenhouse-pod", "structure", "prop", 3, 3, "캠퍼스 생물실습 소형 유리온실 파빌리온",
     "양치식물과 서양란 화분이 자라는 세이지그린 알루미늄 프레임 유리온실 부스.",
     ["학교", "대학교", "온실", "식물"]),
    ("mc-ogv2-shuttle-stop-totem", "structure", "prop", 3, 2, "학내 순환셔틀 정류장 쉘터 & 도착안내기",
     "순환 전광판 폴사인과 유리 지붕 온열 벤치를 갖춘 학내 셔틀버스 정류소.",
     ["대학교", "셔틀버스", "정류장"]),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def pack_phase3() -> None:
    assert len(CAMPUS_BUILDINGS) + len(CAMPUS_INTERIORS) + len(CAMPUS_OUTDOOR_PROPS) == 60
    items = []
    for bid, w, h, *_r, ko, desc, tags in CAMPUS_BUILDINGS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        items.append({
            "id": bid, "name": ko, "type": "building", "w": w, "h": h,
            "block": [[x, y] for y in range(1, h) for x in range(w)],
            "tags": ["modern-campus", *tags], "words": [ko, bid], "description": desc,
        })
    for oid, kind, _gk, w, h, up, ko, desc, tags, *_r in CAMPUS_INTERIORS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        eh = 2 if kind == "hang" else (h + up // T)
        items.append({
            "id": oid, "name": ko, "type": "prop", "w": w, "h": eh,
            "tags": ["modern-campus", "실내", *tags], "words": [ko, oid], "description": desc,
        })
    for pid, _gk, _mode, w, h, ko, desc, tags in CAMPUS_OUTDOOR_PROPS:
        assert not ENGLISH_WORD_RE.search(ko), ko
        items.append({
            "id": pid, "name": ko, "type": "prop", "w": w, "h": h,
            "tags": ["modern-campus", "야외", *tags], "words": [ko, pid], "description": desc,
        })
    spec = {
        "packId": "ogv2-phase3-campus",
        "title": "현대 캠퍼스·학교 확장 60종 (교사동·대학본관·특별실·급식매점·대동제)",
        "summary": "Carbon Medium 1-pass 3/4 Korean school & university buildings, specialty rooms, cafeteria/maejeom & festival props (60 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "24"],
        cwd=ROOT,
        check=True,
    )


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for bid, w, h, *_r in CAMPUS_BUILDINGS:
        p = PIECES_DIR / f"{bid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_campus/ogv2_p3/{bid}"))
    for oid, kind, gk, w, h, up, *_r in CAMPUS_INTERIORS:
        p = PIECES_DIR / f"{oid}.png"
        im = Image.open(p).convert("RGBA")
        eh = 32 if kind == "hang" else (h * T + up)
        assert im.size == (w * T, eh), f"{oid}: {im.size} != {(w * T, eh)}"
        assert_no_pure_black(im, oid)
        out.append((p, gk, f"modern_campus/ogv2_p3/{oid}"))
    for pid, gk, _m, w, h, *_r in CAMPUS_OUTDOOR_PROPS:
        p = PIECES_DIR / f"{pid}.png"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_campus/ogv2_p3/{pid}"))
    assert len(out) == 60
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Phase 3 modern_campus 60 sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake(dry: bool = False) -> None:
    for p, gk, lbl in all_manifest_entries():
        why = OG.refusal(Image.open(p).convert("RGBA"), kind=gk, context="bundle")
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘: {lbl}: {why}")

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {
        "wall": "북쪽 벽면 앞 첫 바닥 줄",
        "floor": "실내 바닥 배치",
        "hang": "벽면 윗줄",
    }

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

    # 1) 12 Campus Buildings
    for bid, w, h, door_dx, door_w, gmode, ko, desc, tags in CAMPUS_BUILDINGS:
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
                p_obj = PASS if is_overhead else SOLID
                tid = alloc_slot(
                    f"ogv2p3:bld:{bid}:{rx},{ry}",
                    cell,
                    p_obj,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_overhead else "solid",
                        "defaultLayer": "upper",
                        "tags": ["modern-campus", "building", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        access = [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)]
        kit_obj: dict = {
            "id": bid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "캠퍼스 교정 위층 배치.",
                "tags": ["modern-campus", "building", *tags, ko],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["학교·캠퍼스"],
                "origin": "ai",
                "confidence": "high",
                "access": access,
            },
        }
        if gmode != "arch":
            kit_obj["parts"] = [{
                "id": "door", "kind": "entrance", "dx": door_dx, "dy": h - 1, "w": door_w, "h": 1,
                "note": "출입구",
            }]
        new_kits.append(kit_obj)

    # 2) 36 Campus Interior Objects -> modernCampusRoomSpec.json + modernCampusTileset.json
    for oid, kind, _gk, w, h, up, ko, desc, tags, use, cat, cat_ko in CAMPUS_INTERIORS:
        im = Image.open(PIECES_DIR / f"{oid}.png").convert("RGBA")
        rows_px = im.height // T
        top = 0 if kind == "hang" else -(up // T)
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
                is_walk = (kind == "hang") or (dy < 0)
                p_obj = PASS if is_walk else SOLID
                tid = alloc_slot(
                    f"ogv2p3:int:{oid}:{rx},{ry}",
                    cell,
                    p_obj,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "passable" if is_walk else "solid",
                        "defaultLayer": "upper",
                        "tags": ["modern-campus", "실내", *tags, ko],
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
            "id": f"mc-in-{oid}",
            "kind": "section",
            "name": ko,
            "width": w,
            "height": rows_px,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": ["modern-campus", "실내", *tags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["학교·캠퍼스"],
                "origin": "ai",
                "confidence": "high",
                "snap": "wall" if kind in ("wall", "hang") else "floor",
                "anchor": {"dx": 0, "dy": max(0, rows_px - 1)},
            },
        })

    # 3) 12 Outdoor Campus Props
    for pid, _gk, mode, w, h, ko, desc, tags in CAMPUS_OUTDOOR_PROPS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                is_solid = (ry == h - 1)
                tid = alloc_slot(
                    f"ogv2p3:prop:{pid}:{rx},{ry}",
                    cell,
                    SOLID if is_solid else PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if is_solid else "passable",
                        "defaultLayer": "upper",
                        "tags": ["modern-campus", "prop", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})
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
                "placementRules": "캠퍼스 야외 교정·운동장 위층 배치.",
                "tags": ["modern-campus", "prop", *tags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["학교·캠퍼스"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    new_ids = {k["id"] for k in new_kits}
    kept = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids]
    existing_names = {k.get("name") for k in kept}
    seen_new = set()
    for k in new_kits:
        nm = k["name"]
        assert not ENGLISH_WORD_RE.search(nm), f"ASCII in {nm}"
        assert nm not in existing_names, f"Name collision in modern_campus: {nm}"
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

    report = {
        "batch": WAIVER_BATCH_ID,
        "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
        "tiles_before": count0,
        "tiles_after": count,
        "kits_added": len(new_kits),
        "room_objects_total": len(rs["objects"]),
        "sheet_size": list(out_sheet.size),
    }
    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    RS_PATH.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED CAMPUS 60 OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if c == "pack":
        pack_phase3()
    elif c == "manifest":
        write_manifest()
    elif c == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown: {c}")
