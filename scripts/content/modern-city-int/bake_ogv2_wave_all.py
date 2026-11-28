#!/usr/bin/env python3
"""object-gen-v2 Mega Wave (42종: 한국 생활밀착 실내 24종 + modern_city 핵심 리메이크 18종) 번들 굽기 (append-only).

사용법:
  python3 scripts/content/modern-city-int/bake_ogv2_wave_all.py manifest     # waiver-manifest.json 작성
  python3 scripts/content/modern-city-int/bake_ogv2_wave_all.py gate         # object-gate 출구(bundle) 상태 확인
  python3 scripts/content/modern-city-int/bake_ogv2_wave_all.py bake [--dry] # 관문 확인 후 modern-city-chipset.png · JSON · pins 덧붙이기

규칙:
  - 순수 #000000 0px 강제 검증.
  - 앞 타일 번호(< count0) 화소 100% 불변 검증.
  - object_gate.refusal(im, kind, context='bundle') 이 None 인 조각만 굽는다(우회 금지, 오너 면제 묶음 기록 선행).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave-all"
PIECES_DIR = OUT_DIR / "pieces"
MANIFEST_PATH = OUT_DIR / "waiver-manifest.json"
OWN_PATH = OUT_DIR / "baked.json"
REPORT_PATH = OUT_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
RS_PATH = ROOT / "src" / "assets" / "modernCityRoomSpec.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-mega42-2026-11-28"
T = 16


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


# (id, kind, gate_kind, w, h, up, walk_rows, ko, desc, tags, use, facing, category, category_ko)
OBJ_SPECS = [
    # ── Agent 1: K-BBQ & Pocha (6) ──
    ("kr-bbq-table-4", "floor", "low_furniture", 3, 2, 16, [], "드럼통 숯불 삼겹살 4인석",
     "중앙 숯불 석쇠에서 삼겹살이 익어가고 네 방향 원통 스툴이 둘러싼 한국 고깃집 4인 테이블.",
     ["고깃집", "삼겹살집", "식탁", "숯불", "음식점"], ["sit"], None, "dining", "식음·고깃집"),
    ("kr-bbq-hood", "hang", "wall_mounted", 1, 0, 0, [], "고깃집 자바라 배기 후드",
     "천장에서 내려오는 구리·스테인리스 주름관 고깃집 연기 흡입 배기 후드.",
     ["고깃집", "삼겹살집", "환풍기", "배기후드"], None, None, "dining", "식음·고깃집"),
    ("kr-bbq-meat-fridge", "wall", "tall_furniture", 3, 1, 16, [], "숙성육 쇼케이스 & 쌈채소 셀프바",
     "마블링 숙성육 유리 냉장 쇼케이스와 상추·마늘·쌈장 리필 셀프바 일체형 카운터.",
     ["고깃집", "삼겹살집", "냉장고", "셀프바"], ["search"], "S", "dining", "식음·고깃집"),
    ("kr-pocha-table-set", "floor", "low_furniture", 3, 1, 16, [], "실내포차 원형 테이블 세트",
     "붉은 전골냄비와 초록 소주병·맥주병이 놓인 포장마차 원형 식탁과 플라스틱 의자 세트.",
     ["포차", "실내포차", "호프집", "술집", "식탁"], ["sit"], None, "dining", "식음·포차"),
    ("kr-chicken-draft-bar", "floor", "low_furniture", 3, 1, 16, [], "치킨호프 생맥주 타워 카운터",
     "3구 황동 생맥주 디스펜서 타워와 순살·후라이드 치킨 바스켓이 놓인 호프집 바 카운터.",
     ["치킨집", "호프집", "포차", "생맥주", "카운터"], ["counter"], "S", "dining", "식음·포차"),
    ("kr-soju-fridge-dual", "wall", "tall_furniture", 2, 1, 16, [], "업소용 소주·맥주 2도어 냉장고",
     "초록색 소주병과 갈색 병맥주·생맥주 잔이 단별로 가득 찬 한국 식당 전용 주류 냉장고.",
     ["고깃집", "포차", "소주", "맥주", "냉장고"], ["search"], "S", "dining", "식음·주류"),

    # ── Agent 2: Bunsik & Coin Karaoke (6) ──
    ("kr-bunsik-counter", "floor", "low_furniture", 3, 1, 16, [], "떡볶이·어묵·튀김 오픈 조리대",
     "매콤한 떡볶이 철판과 어묵꼬치 육수통, 바삭한 모둠튀김 트레이가 놓인 분식집 전면 조리대.",
     ["분식집", "떡볶이", "어묵", "튀김", "카운터"], ["counter"], "S", "dining", "식음·분식"),
    ("kr-kimbap-self-bar", "wall", "tall_furniture", 3, 1, 16, [], "김밥 조리대 & 셀프 장국·단무지 바",
     "김밥 말이 도마·속재료 트레이와 우동장국 보온통·단무지·정수기가 갖춰진 분식 셀프바.",
     ["분식집", "김밥집", "국밥집", "셀프바", "정수기"], ["heal"], "S", "dining", "식음·분식"),
    ("kr-gukbap-table", "floor", "low_furniture", 2, 1, 16, [], "뚝배기 국밥 2인 식탁",
     "보글보글 끓는 검은 뚝배기 2개와 깍두기·수저통이 놓인 원목 2인 국밥 식탁.",
     ["국밥집", "분식집", "식탁", "뚝배기"], ["sit"], None, "dining", "식음·국밥"),
    ("kr-cono-booth", "floor", "tall_furniture", 2, 2, 16, [], "코인노래방 2인 미니 부스",
     "가사 모니터·노래방 반주기·무선 마이크·탬버린과 빨간 벨벳 소파가 들어간 유리 방음 코노 부스.",
     ["코인노래방", "코노", "노래방", "부스"], ["sit"], "S", "leisure", "오락·코노"),
    ("kr-billiard-table", "floor", "low_furniture", 3, 1, 16, [], "당구장 파란 당구대(4구·3쿠션)",
     "로열블루 라사지 쿠션 위 빨강·노랑·하양 당구공이 놓인 한국식 중대/대대 당구대.",
     ["당구장", "당구대", "오락"], ["use"], None, "leisure", "오락·당구장"),
    ("kr-billiard-rack-score", "wall", "tall_furniture", 2, 1, 16, [], "당구 큐대 거치대 & 전자점수판",
     "원목 큐대 5자루·초크 선반과 이닝·에버리지 터치 전자점수판 세트.",
     ["당구장", "큐대", "점수판"], ["read"], "S", "leisure", "오락·당구장"),

    # ── Agent 3: Study Cafe & Gym (6) ──
    ("kr-study-carrel-row", "floor", "low_furniture", 4, 1, 16, [], "스터디카페 1인 집중석 2연석",
     "어두운 방음 칸막이와 주백색 LED 스탠드, 인체공학 메쉬 의자가 결합된 프리미엄 스터디카페 2연석.",
     ["스터디카페", "독서실", "책상", "의자"], ["sit"], "N", "education", "교육·스터디카페"),
    ("kr-study-kiosk-coffee", "wall", "tall_furniture", 3, 1, 16, [], "무인 좌석키오스크 & 커피·프린터 존",
     "무인 시간권 발권 키오스크와 무료 원두커피 머신, 스터디 출력용 복합기 바.",
     ["스터디카페", "독서실", "키오스크", "커피", "복합기"], ["counter"], "S", "education", "교육·스터디카페"),
    ("kr-study-group-board", "hang", "wall_mounted", 2, 0, 0, [], "스터디룸 유리 칠판 & 포스트잇 보드",
     "다이어그램 필기와 컬러 포스트잇이 붙은 스터디룸 강화유리 화이트보드.",
     ["스터디카페", "회의실", "화이트보드", "칠판"], ["read"], None, "education", "교육·스터디카페"),
    ("kr-gym-power-rack", "floor", "tall_furniture", 3, 2, 16, [], "헬스장 파워랙 & 벤치프레스",
     "올림픽 바벨·컬러 원판이 거치된 중량 스쿼트 파워랙 케이지와 조절식 벤치.",
     ["헬스장", "피트니스", "파워랙", "벤치프레스"], ["use"], "S", "leisure", "운동·헬스장"),
    ("kr-gym-treadmill-pair", "floor", "low_furniture", 3, 1, 16, [], "헬스장 런닝머신 2연속",
     "대형 유산소 터치 모니터와 러닝 벨트를 갖춘 상업용 트레드밀 2대.",
     ["헬스장", "피트니스", "런닝머신", "유산소"], ["use"], "N", "leisure", "운동·헬스장"),
    ("kr-gym-dumbbell-inbody", "wall", "low_furniture", 3, 1, 16, [], "덤벨 랙 & 인바디 측정기",
     "중량별 육각 덤벨 2단 거치대와 손잡이 전극형 인바디 체성분 분석기.",
     ["헬스장", "피트니스", "덤벨", "인바디"], ["use"], "S", "leisure", "운동·헬스장"),

    # ── Agent 4: Jjimjilbang Sauna (6) ──
    ("kr-jjimjil-kiln-dome", "wall", "structure", 4, 1, 32, [], "황토 불가마 돔 화구",
     "붉은 황토 벽돌과 화강암으로 쌓아 올리고 안쪽 참나무 불꽃이 일렁이는 대형 불가마 돔 입구.",
     ["찜질방", "불가마", "한증막", "사우나"], ["heal"], "S", "leisure", "휴양·찜질방"),
    ("kr-jjimjil-ice-room", "wall", "structure", 3, 1, 32, [], "찜질방 얼음방·냉방 부스 입구",
     "서리와 고드름 결정이 맺힌 유리창 너머 얼음 기둥이 빛나는 아이스방 입구.",
     ["찜질방", "얼음방", "사우나"], ["heal"], "S", "leisure", "휴양·찜질방"),
    ("kr-jjimjil-mats", "flat", "flat", 3, 2, 0, [0, 1], "찜질방 수면 매트 3장 & 목베개",
     "찜질방 마루바닥에 나란히 깔린 수면 매트 3장과 사각 나무 목베개·양머리 수건.",
     ["찜질방", "매트", "수면실"], ["sleep"], None, "leisure", "휴양·찜질방"),
    ("kr-jjimjil-snack-bar", "floor", "low_furniture", 3, 1, 16, [], "식혜·맥반석 계란 매점 카운터",
     "살얼음 동동 뜬 식혜 디스펜서 2통과 구운 맥반석 계란 바구니가 놓인 찜질방 매점.",
     ["찜질방", "매점", "식혜", "계란", "카운터"], ["counter"], "S", "leisure", "휴양·찜질방"),
    ("kr-jjimjil-shoe-lockers", "wall", "tall_furniture", 3, 1, 16, [], "찜질방 번호키 신발장·옷장",
     "전자 번호키 손목밴드 태그가 달린 원목 다칸 사우나 신발장·옷장.",
     ["찜질방", "사우나", "신발장", "락커"], ["search"], "S", "leisure", "휴양·찜질방"),
    ("kr-jjimjil-massage-chair", "floor", "low_furniture", 2, 1, 16, [], "전신 캡슐 안마의자",
     "곡면 투톤 쉘과 퀼팅 가죽 시트·종아리 에어백을 갖춘 코인 전신 안마의자.",
     ["찜질방", "휴게실", "안마의자"], ["sit"], "S", "leisure", "휴양·찜질방"),

    # ── Agent 5: Oneroom & Home Remake (6) ──
    ("mc-ogv2-bed-single", "floor", "low_furniture", 2, 2, 16, [], "자취방 원목 슈퍼싱글 침대",
     "따뜻한 오크 헤드보드·독서등과 포근한 침구·담요 주름이 살아있는 1인 자취방 침대.",
     ["원룸", "자취방", "침대", "주거"], ["sleep"], "S", "residential", "주거·원룸"),
    ("mc-ogv2-kitchen-compact", "wall", "low_furniture", 3, 1, 16, [], "오피스텔 일체형 싱크대·인덕션",
     "상부 레인지후드·양념 선반과 스테인리스 싱크볼·2구 인덕션·빌트인 전자레인지 주방.",
     ["원룸", "오피스텔", "싱크대", "주방"], ["use"], "S", "residential", "주거·원룸"),
    ("mc-ogv2-fridge-home", "wall", "tall_furniture", 2, 1, 32, [], "자취방 비스포크 냉장고 & 드럼세탁기",
     "투톤 비스포크 2도어 냉장고와 원형 유리 도어 드럼세탁기·세제 바구니 세트.",
     ["원룸", "오피스텔", "냉장고", "세탁기"], ["search"], "S", "residential", "주거·원룸"),
    ("mc-ogv2-wardrobe-mirror", "wall", "tall_furniture", 2, 1, 32, [], "전신거울 슬라이딩 옷장",
     "대각 반사광 전신거울 도어와 원목 루버 슬라이딩 도어를 갖춘 2폭 옷장.",
     ["원룸", "아파트", "옷장", "거울"], ["search"], "S", "residential", "주거·원룸"),
    ("mc-ogv2-desk-home", "wall", "low_furniture", 2, 1, 16, [], "원룸 노트북·모니터 책상",
     "상단 책꽂이·다육화분과 모니터·열린 노트북·머그컵이 놓인 홈오피스 책상.",
     ["원룸", "자취방", "책상", "컴퓨터"], ["use"], "S", "residential", "주거·원룸"),
    ("mc-ogv2-tv-console", "wall", "low_furniture", 3, 1, 16, [], "와이드 스마트 텔레비전 거실장",
     "55인치 슬림 베젤 스마트TV와 사운드바·게임 콘솔이 놓인 월넛 거실장.",
     ["원룸", "아파트", "TV", "거실장"], ["use"], "S", "residential", "주거·거실"),

    # ── Agent 6: Konbini, Cafe & Arcade Remake (6) ──
    ("mc-ogv2-konbini-open-chill", "wall", "tall_furniture", 3, 1, 16, [], "편의점 도시락·삼각김밥 오픈 쇼케이스",
     "삼각김밥·혜자 도시락·샌드위치·유제품이 단별로 진열된 편의점 오픈 냉장 매대.",
     ["편의점", "도시락", "삼각김밥", "냉장고", "쇼케이스"], ["search"], "S", "commercial", "상업·편의점"),
    ("mc-ogv2-konbini-hot-oden", "floor", "low_furniture", 2, 1, 16, [], "편의점 어묵·호빵 온장고",
     "김이 모락모락 나는 6칸 어묵 육수통과 찐빵·호빵 3단 유리 온장고 카운터.",
     ["편의점", "어묵", "호빵", "온장고"], ["heal"], "S", "commercial", "상업·편의점"),
    ("mc-ogv2-konbini-gondola", "floor", "tall_furniture", 3, 1, 16, [], "편의점 1+1 행사 진열 곤돌라",
     "컬러풀한 스낵·컵라면과 노란 1+1 행사 프라이스 카드가 꽂힌 편의점 중앙 진열대.",
     ["편의점", "마트", "진열대", "곤돌라"], ["search"], None, "commercial", "상업·편의점"),
    ("mc-ogv2-cafe-espresso-bar", "floor", "low_furniture", 3, 1, 16, [], "카페 에스프레소 머신 & 케이크 쇼케이스",
     "2그룹 크롬 에스프레소 머신·원두 그라인더와 딸기케이크 곡면 유리 쇼케이스 바.",
     ["카페", "베이커리", "에스프레소", "케이크", "카운터"], ["counter"], "S", "commercial", "상업·카페"),
    ("mc-ogv2-arcade-claw-pair", "floor", "tall_furniture", 2, 2, 16, [], "인형뽑기 크레인 게임기 2연속",
     "핑크·민트 네온 캐노피 아래 봉제인형과 3발 집게 크레인이 들어있는 인형뽑기 기계 2대.",
     ["오락실", "길거리", "인형뽑기", "크레인", "게임기"], ["use"], "S", "leisure", "오락·인형뽑기"),
    ("mc-ogv2-vending-duo", "wall", "tall_furniture", 2, 1, 32, [], "음료·스낵 자판기 2연속",
     "조명 음료 캔 샘플창 자판기와 나선형 스낵·과자 자판기 2연속 세트.",
     ["자판기", "음료", "편의시설", "역"], ["use"], "S", "commercial", "상업·자판기"),

    # ── Agent 7: Hospital & Subway Remake (6) ──
    ("mc-ogv2-hosp-bed-iv", "floor", "low_furniture", 2, 2, 16, [], "병원 전동 입원 병상 & 수액 폴대",
     "접이식 안전 난간·바이탈 차트와 링거 수액백 폴대가 세워진 병원 입원실 침대.",
     ["병원", "병동", "의원", "병상", "침대"], ["sleep"], "S", "medical", "의료·병원"),
    ("mc-ogv2-hosp-exam-desk", "floor", "low_furniture", 3, 1, 16, [], "의사 진료 데스크 & 엑스선 판독기",
     "듀얼 전자의무기록 모니터와 흉부 엑스레이 라이트박스·환자 회전 스툴을 갖춘 진료 책상.",
     ["병원", "의원", "진료실", "책상"], ["counter"], "S", "medical", "의료·병원"),
    ("mc-ogv2-pharm-counter", "wall", "low_furniture", 3, 1, 16, [], "약국 조제·복약지도 카운터",
     "초록 십자가 사인과 유리 복약지도 창구, 약봉투 프린터·의약품 선반이 결합된 약국 카운터.",
     ["약국", "병원", "카운터", "조제실"], ["counter"], "S", "medical", "의료·약국"),
    ("mc-ogv2-hosp-ct-scanner", "floor", "tall_furniture", 3, 2, 16, [], "단층·자기공명 영상진단 스캐너",
     "원형 갠트리 링 보어와 전동 슬라이딩 환자 베드로 구성된 대형 영상의학 CT·MRI 장비.",
     ["병원", "검진센터", "CT", "MRI"], ["use"], "S", "medical", "의료·영상진단"),
    ("mc-ogv2-subway-gates", "floor", "low_furniture", 3, 1, 16, [], "지하철 교통카드 자동 개찰구(3통로)",
     "교통카드 단말기·녹색 통과 화살표와 빨간 플랩 도어를 갖춘 한국 지하철 3통로 개찰구.",
     ["지하철", "역", "대합실", "개찰구"], ["use"], None, "transit", "교통·지하철"),
    ("mc-ogv2-subway-kiosk-map", "hang", "wall_mounted", 3, 0, 0, [], "지하철 노선도 라이트박스 & 행선안내기",
     "백라이트 수도권 다노선 지하철 노선도와 열차 도착 LED 전광판 세트.",
     ["지하철", "역", "노선도", "전광판"], ["read"], None, "transit", "교통·지하철"),
]


def write_manifest_from_pieces() -> None:
    manifest_items = []
    for pid, _kind, gkind, w, h, up, *_rest in OBJ_SPECS:
        out_p = PIECES_DIR / f"{pid}.png"
        assert out_p.exists(), f"Missing {out_p}"
        im = Image.open(out_p).convert("RGBA")
        exp_h = 32 if _kind == "hang" else (h * T + up)
        assert im.size == (w * T, exp_h), f"{pid}: size {im.size} != expected {(w * T, exp_h)}"
        assert_no_pure_black(im, pid)
        manifest_items.append({
            "png": str(out_p.relative_to(ROOT)),
            "kind": gkind,
            "label": f"modern_city/ogv2_wave_all/{pid}",
        })
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (object-gen-v2 Carbon Medium 1-pass, fable-city.json pv=0 av=0).",
        "items": manifest_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest ({len(manifest_items)} items) -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for pid, _kind, gk, *_rest in OBJ_SPECS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        why = OG.refusal(im, kind=gk, context="bundle")
        lbl = f"modern_city/ogv2_wave_all/{pid}"
        if why is None:
            opened.append(lbl)
        else:
            blocked.append((lbl, why))
    return opened, blocked


def bake(dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}
    for k, v in pins.get("cells", {}).items():
        if k.startswith("ogv2w1:"):
            if k in own["cells"] and own["cells"][k] != v:
                raise SystemExit(f"Pin mismatch for {k}: own={own['cells'][k]} vs pins={v}")
            own["cells"][k] = v

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {
        "wall": "북쪽 벽면 앞 첫 바닥 줄",
        "floor": "실내 배치",
        "hang": "벽면 윗줄",
        "flat": "바닥에 깔기",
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
            pins["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    for pid, kind, _gk, w, h, up, walk_rows, ko, desc, tags, use, facing, cat, cat_ko in OBJ_SPECS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        rows_px = im.height // T
        assert im.width == w * T, (pid, im.size, w)
        up_rows = up // T
        top = 0 if kind in ("hang", "flat") else -up_rows
        is_flat = kind == "flat"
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
                is_walk = is_flat or (ry < up_rows) or (ry in walk_rows) or (kind == "hang")
                solid = not is_walk
                prio = "lower" if is_flat else "upper"
                layer_num = 2 if is_flat else 3
                tid = alloc_slot(
                    f"ogv2w1:obj:{pid}:{rx},{ry}",
                    cell,
                    SOLID if solid else PASS,
                    prio,
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": "lower" if is_flat else "upper",
                        "tags": ["modern-city", "실내", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                cells.append([rx, dy, tid, layer_num])
                ups.append(tid)
            if is_flat:
                krows.append({"tiles": ups, "upperTiles": [-1] * w})
            else:
                krows.append({"tiles": [-1] * w, "upperTiles": ups})

        kid = f"mc-in-ogv2-{pid}"
        new_kits.append({
            "id": kid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": rows_px,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "modern-city-interior",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": PLACE[kind],
                "tags": ["modern-city", "실내", *tags],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower" if is_flat else "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": -top},
            },
        })
        rs["objects"][pid] = {
            "ko": ko,
            "kind": kind,
            "desc": desc,
            "tags": tags,
            "place": PLACE[kind],
            "category": cat,
            "category_ko": cat_ko,
            "cells": cells,
            "w": w,
            "h": h,
            "up": up,
            **({"use": use} if use else {}),
            **({"facing": facing} if facing else {}),
        }

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))
        assert np.array_equal(np.asarray(out_sheet.crop((px_x, px_y, px_x + T, px_y + T))), np.asarray(cell_im)), tid

    # Verify zero mutation on existing tiles < count0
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
    new_kit_ids = {k["id"] for k in new_kits}
    ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in new_kit_ids] + new_kits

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
        "objects": len(OBJ_SPECS),
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    RS_PATH.write_text(json.dumps(rs, ensure_ascii=True, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest_from_pieces()
    elif cmd == "gate":
        o, b = check_gate()
        print(f"open={len(o)} blocked={len(b)}")
        for lbl, why in b:
            print("  BLOCKED:", lbl, "->", why)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
