#!/usr/bin/env python3
"""object-gen-v2 Wave 2 modern_city 통합 굽기 (append-only, 기존 칸 < count0 화소 변경 0).

포함 내역 (총 57종):
  A) mci-* 초고빈도 공용 기본 기물 24종 리메이크 (새 칸 끝에 할당 후 modernCityRoomSpec·structureKits 포인터 교체 → 90개 전체 실내 즉시 업그레이드 + 기존 타일 불변)
  B) 한국 생활밀착 실내 2차 기물 18종 (올리브영/다이소 · 입시/미술/피아노학원 · 보드게임/방탈출카페 · 미용실/네일샵 · 예식장 · 군부대/PX) + 미술관 3종
  C) 한국 야외 거리 건물 6종(mc-bld-kr-*) + 한국 골목/거리 기물 6종(mc-prop-kr-*)

사용법:
  python3 scripts/content/modern-city-int/bake_ogv2_wave2.py manifest     # waiver-manifest.json 작성
  python3 scripts/content/modern-city-int/bake_ogv2_wave2.py gate         # object-gate 출구(bundle) 확인
  python3 scripts/content/modern-city-int/bake_ogv2_wave2.py bake [--dry] # 관문 확인 후 modern_city 덧붙이기 굽기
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

MCI_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave2-mci" / "pieces"
VEN_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave2-venues" / "pieces"
STR_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-kr-street" / "pieces"
SPC_DIR = ROOT / "tiledata" / "special-ogv2" / "pieces"

OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave2-venues"
MANIFEST_PATH = OUT_DIR / "waiver-manifest.json"
OWN_PATH = OUT_DIR / "baked.json"
REPORT_PATH = OUT_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
RS_PATH = ROOT / "src" / "assets" / "modernCityRoomSpec.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-wave2-2026-11-28"
T = 16


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


# A) 24 mci-* remakes: (id, gate_kind, expected_w_px, expected_h_px)
MCI_REMAKES = [
    ("mci-wall-clock", "wall_mounted", 16, 32),
    ("mci-art-frame", "wall_mounted", 32, 32),
    ("mci-menu-board", "wall_mounted", 32, 32),
    ("mci-notice-board", "wall_mounted", 16, 32),
    ("mci-tv-wall", "wall_mounted", 32, 32),
    ("mci-plant-tall", "organic", 16, 32),
    ("mci-window-curtain", "wall_mounted", 32, 32),
    ("mci-window-city", "wall_mounted", 32, 32),
    ("mci-window-blind", "wall_mounted", 32, 32),
    ("mci-wait-bench", "low_furniture", 48, 32),
    ("mci-bench-metal", "low_furniture", 32, 16),
    ("mci-coffee-table", "low_furniture", 32, 16),
    ("mci-shelf-office", "tall_furniture", 32, 32),
    ("mci-filing", "low_furniture", 32, 32),
    ("mci-coffee-station", "low_furniture", 32, 32),
    ("mci-desk-pc", "low_furniture", 32, 32),
    ("mci-elevator", "wall_mounted", 32, 32),
    ("mci-reception", "low_furniture", 48, 32),
    ("mci-counter-register", "low_furniture", 48, 32),
    ("lounge-sofa-cream", "low_furniture", 32, 32),
    ("mci-fridge", "tall_furniture", 16, 32),
    ("mci-cooler", "tall_furniture", 32, 32),
    ("mci-rack", "tall_furniture", 48, 32),
    ("sento-shoe-locker", "tall_furniture", 32, 32),
]

# B) 18 Korean Venue-2 props + 3 Museum Gallery props
# (src_dir, id, kind, gate_kind, w, h, up, ko, desc, tags, use, facing, cat, cat_ko)
NEW_INTERIOR_SPECS = [
    (VEN_DIR, "kr2-olive-island", "floor", "low_furniture", 3, 1, 16, "올리브영 색조·향수 테스트 매대",
     "조명 거울 스트립과 립틴트·쿠션·향수 테스터가 진열된 K-뷰티 드럭스토어 아일랜드 매대.",
     ["올리브영", "드럭스토어", "화장품", "매대"], ["search"], None, "commercial", "상업·드럭스토어"),
    (VEN_DIR, "kr2-daiso-peg-rack", "wall", "tall_furniture", 3, 1, 16, "다이소 균일가 타공판 다단 매대",
     "빨간 균일가 헤더 아래 생활용품·문구 블리스터 팩과 수납 바구니가 가득 걸린 다단 진열대.",
     ["다이소", "생활용품", "문구점", "진열대"], ["search"], "S", "commercial", "상업·생활용품"),
    (VEN_DIR, "kr2-self-checkout-duo", "floor", "tall_furniture", 2, 1, 16, "셀프 바코드 결제대 2연속",
     "터치스크린과 적색 바코드 스캐너·장바구니 선반을 갖춘 무인 셀프 계산기 2대.",
     ["올리브영", "다이소", "마트", "셀프계산대", "키오스크"], ["counter"], "S", "commercial", "상업·셀프결제"),
    (VEN_DIR, "kr2-hagwon-podium-board", "wall", "wall_mounted", 4, 1, 16, "입시학원 대형 칠판 & 강단 교탁",
     "함수 그래프와 판서가 적힌 대형 칠판과 마이크·타이머가 놓인 학원 강사 교탁.",
     ["학원", "입시학원", "칠판", "교탁"], ["read"], "S", "education", "교육·학원"),
    (VEN_DIR, "kr2-art-easel-bust", "floor", "tall_furniture", 3, 2, 16, "미술학원 석고상 & 데생 이젤 세트",
     "중앙 아그리파 석고상 좌대와 목탄 데생 화판이 거치된 원목 이젤 2기 세트.",
     ["미술학원", "학원", "석고상", "이젤"], ["use"], None, "education", "교육·미술학원"),
    (VEN_DIR, "kr2-piano-booth", "floor", "tall_furniture", 2, 2, 16, "피아노학원 방음 연습부스",
     "방음 유리창 너머 업라이트 피아노 88건반과 악보·피아노 의자가 놓인 1인 음악 연습실 부스.",
     ["피아노학원", "음악학원", "피아노", "방음부스"], ["use"], "S", "education", "교육·음악학원"),
    (VEN_DIR, "kr2-boardgame-shelf", "wall", "tall_furniture", 3, 1, 16, "보드게임 박스 진열 책장",
     "전략·파티 보드게임 정사각 패키지 박스가 빼곡히 꽂힌 보드게임카페 전면 책장.",
     ["보드게임카페", "보드게임", "책장"], ["search"], "S", "leisure", "오락·보드게임"),
    (VEN_DIR, "kr2-boardgame-table", "floor", "low_furniture", 3, 1, 16, "보드게임 전용 펠트 매트 테이블",
     "그린 펠트 상판 위 육각 타일 보드판·미플·주사위 트레이·호출벨이 놓인 4인 보드게임석.",
     ["보드게임카페", "보드게임", "테이블", "식탁"], ["sit"], None, "leisure", "오락·보드게임"),
    (VEN_DIR, "kr2-escape-puzzle-wall", "wall", "structure", 3, 1, 32, "방탈출 암호 금고·기어 장치벽",
     "황동 톱니바퀴 기믹과 4자리 발광 다이얼 패드, 주물 금고문이 결합된 방탈출 테마 퍼즐벽.",
     ["방탈출카페", "방탈출", "금고", "퍼즐"], ["use"], "S", "leisure", "오락·방탈출"),
    (VEN_DIR, "kr2-salon-mirror-station", "floor", "tall_furniture", 3, 2, 16, "미용실 아치형 발광 경대 & 시술의자",
     "웜화이트 후광 아치 거울과 대리석 드라이기 선반, 코냑 가죽 유압식 미용 의자·트롤리 세트.",
     ["미용실", "헤어살롱", "거울", "의자", "LED"], ["sit"], "S", "commercial", "서비스·미용실"),
    (VEN_DIR, "kr2-salon-shampoo-bed", "floor", "low_furniture", 2, 2, 16, "미용실 샴푸실 워시 베드",
     "도자기 넥 샴푸볼·수전과 풀 리클라이닝 블랙 퀼팅 샴푸 마사지 베드.",
     ["미용실", "헤어살롱", "샴푸대"], ["sleep"], "S", "commercial", "서비스·미용실"),
    (VEN_DIR, "kr2-nail-bar-station", "floor", "low_furniture", 3, 1, 16, "네일샵 젤네일 시술 테이블",
     "핑크 UV 젤 램프·암레스트 시술 책상과 파스텔 젤네일 폴리쉬 병 진열 랙.",
     ["네일샵", "미용실", "테이블"], ["sit"], None, "commercial", "서비스·네일샵"),
    (VEN_DIR, "kr2-wedding-arch-stage", "wall", "structure", 4, 1, 32, "예식장 생화 아치 & 주례 단상",
     "화이트·블러쉬 로즈 생화 아치와 크리스탈 주례 단상, 촛대가 세워진 대리석 웨딩홀 무대.",
     ["예식장", "결혼식장", "웨딩홀", "단상"], ["use"], "S", "commercial", "행사·예식장"),
    (VEN_DIR, "kr2-banquet-round-8", "floor", "low_furniture", 3, 2, 16, "예식 연회장 화이트 원탁석",
     "아이보리 주름 테이블보와 플라워 센터피스·와인잔이 세팅된 6인 웨딩 연회 원탁.",
     ["예식장", "연회장", "호텔", "원탁", "식탁"], ["sit"], None, "dining", "행사·연회장"),
    (VEN_DIR, "kr2-gift-reception-desk", "floor", "low_furniture", 3, 1, 16, "축의금·방명록 접수대",
     "네이비·화이트 테이블보 위 원목 축의함과 방명록·서명펜·동양란 화분이 놓인 예식 접수대.",
     ["예식장", "장례식장", "축의금", "방명록", "접수대"], ["counter"], "S", "commercial", "행사·접수대"),
    (VEN_DIR, "kr2-barracks-bunk-locker", "wall", "tall_furniture", 3, 1, 32, "군부대 생활관 침대 & 관물대",
     "칼각으로 접힌 전투복·전투모가 수납된 철제 관물대와 국방색 모포 단층 생활관 침대.",
     ["군부대", "생활관", "내무반", "관물대", "침대"], ["sleep"], "S", "residential", "공공·군부대"),
    (VEN_DIR, "kr2-barracks-armory-rack", "wall", "tall_furniture", 3, 1, 16, "총기보관함 & 당직 현황판",
     "잠금장치 철망 보안 총기보관함과 당직근무 편성표 화이트보드.",
     ["군부대", "행정반", "총기함"], ["read"], "S", "public", "공공·군부대"),
    (VEN_DIR, "kr2-px-freezer-counter", "floor", "low_furniture", 3, 1, 16, "군마트 충성 냉동식품·화장품 매대",
     "슬라이딩 유리 냉동만두·아이스크림 쇼케이스와 달팽이크림 선물세트·계산기가 놓인 충성마트 매대.",
     ["군부대", "PX", "군마트", "냉동고", "카운터"], ["counter"], "S", "commercial", "상업·PX"),
    # Track 3 Museum Gallery props -> modern_city interior as well!
    (SPC_DIR, "sp-ogv2-gallery-triptych", "hang", "wall_mounted", 3, 0, 0, "미술관 금장 3연작 명화 액자",
     "황동 픽처라이트 아래 바로크 금장 프레임으로 장식된 미술관 3연작 유화.",
     ["미술관", "박물관", "갤러리", "액자", "명화"], ["read"], None, "culture", "문화·미술관"),
    (SPC_DIR, "sp-ogv2-gallery-vitrine", "floor", "tall_furniture", 2, 2, 16, "박물관 유리 유물 진열장",
     "스포트라이트 아래 고대 황금 가면과 청동 유물이 전시된 4면 강화유리 박물관 쇼케이스.",
     ["미술관", "박물관", "진열장", "유물"], ["read"], "S", "culture", "문화·박물관"),
    (SPC_DIR, "sp-ogv2-gallery-statue-ropes", "floor", "tall_furniture", 3, 2, 16, "미술관 대리석 조각상 & 벨벳 차단봉",
     "대리석 좌대 위 날개 달린 조각상과 황동 포스트·레드 벨벳 관람 차단 로프.",
     ["미술관", "박물관", "조각상", "차단봉"], ["read"], None, "culture", "문화·미술관"),
]

# C-1) 6 Korean Street Sangga Buildings (mc-bld-kr-*)
# (id, w, h, tier, program, door_dx, door_w, ko, desc)
KR_BUILDINGS = [
    ("mc-bld-kr-bunsik", 4, 6, "small", "mc_bunsik", 1, 2, "한국 2층 분식집·원룸 상가",
     "녹색 우레탄 방수 옥상·파란 물탱크와 2층 적벽돌 원룸, 1층 주황 어닝 분식집 간판·유리문 상가."),
    ("mc-bld-kr-chicken", 4, 6, "small", "mc_pocha", 1, 2, "한국 2층 치킨호프·당구장 상가",
     "옥상 스파이럴 배기 덕트와 2층 당구장 사인, 1층 생맥주·치킨호프 간판 상가 건물."),
    ("mc-bld-kr-pharmacy", 4, 6, "small", "mc_clinic", 1, 2, "한국 2층 약국·내과의원 상가",
     "화강암 파라펫 옥상과 2층 내과의원 창문, 1층 녹십자 약국 간판·자동문 상가 건물."),
    ("mc-bld-kr-salon", 4, 6, "small", "mc_kr_salon", 1, 2, "한국 2층 미용실·네일샵 상가",
     "크림 스터코 옥상 화단과 2층 아치창 네일샵, 1층 회전 사인폴 헤어살롱 상가 건물."),
    ("mc-bld-kr-pcnorae", 5, 8, "medium", "mc_pcbang", 2, 1, "한국 4층 피시방·코노 복합상가",
     "우레탄 방수 옥상·실외기와 4층 코인노래방·3층 24시 PC방·2층 카페 돌출간판이 층층이 걸린 한국 복합상가."),
    ("mc-bld-kr-hagwon", 5, 8, "medium", "mc_hagwon", 2, 1, "한국 4층 입시학원·스터디카페 빌딩",
     "노란 물탱크 옥상과 2~4층 수학·영어 입시학원·스터디카페 간판이 정렬된 한국 학원가 상가빌딩."),
]

# C-2) 6 Korean Street / Alley Props (mc-prop-kr-*)
# (id, gate_kind, w, h, slot, kr_set, max_n, ko, desc)
KR_STREET_PROPS = [
    ("mc-prop-kr-bungeoppang-cart", "low_furniture", 3, 2, "stall", "market", 2, "붕어빵·어묵 포장마차 수레",
     "적황색 천막 아래 붕어빵 주물틀과 어묵 육수통·LPG 가스통을 갖춘 겨울 길거리 포장마차."),
    ("mc-prop-kr-parcel-lockers", "tall_furniture", 2, 2, "yard", "sangga", 2, "무인택배함 & 동네 의류수거함",
     "주황·차콜 터치식 무인택배 보관함과 초록색 동네 의류수거함 세트."),
    ("mc-prop-kr-pyeongsang", "low_furniture", 3, 2, "yard", "sangga", 2, "동네 골목 원목 평상 & 고추화분",
     "수박 쟁반·돗자리가 놓인 골목 나무 평상과 스티로폼·화분 고추 모종."),
    ("mc-prop-kr-scooter-delivery", "low_furniture", 2, 2, "alleyS", "sangga", 3, "배달 오토바이 & 보온통",
     "민트색 배달 보온통을 뒷좌석에 장착한 한국형 125cc 배달 스쿠터."),
    ("mc-prop-kr-bike-share", "low_furniture", 3, 2, "plaza", "sangga", 2, "공공자전거 따릉이 거치대",
     "태양광 대여 단말기와 초록·화이트 공공자전거 3대가 거치된 보도 스테이션."),
    ("mc-prop-kr-air-banner-pair", "tall_furniture", 2, 3, "front", "sangga", 3, "상가 에어간판 풍선기둥 & 입간판",
     "송풍기 받침 위 발광 원통형 한국 상가 에어간판과 원목 A형 입간판."),
]


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for oid, gk, ew, eh in MCI_REMAKES:
        p = MCI_DIR / f"{oid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (ew, eh), f"{oid}: size {im.size} != {(ew, eh)}"
        assert_no_pure_black(im, oid)
        out.append((p, gk, f"modern_city/ogv2_wave2_mci/{oid}"))
    for sdir, pid, kind, gk, w, h, up, *_r in NEW_INTERIOR_SPECS:
        p = sdir / f"{pid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        eh = 32 if kind == "hang" else (h * T + up)
        assert im.size == (w * T, eh), f"{pid}: size {im.size} != {(w * T, eh)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_wave2_venues/{pid}"))
    for bid, w, h, *_r in KR_BUILDINGS:
        p = STR_DIR / f"{bid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: size {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, bid)
        out.append((p, "structure", f"modern_city/ogv2_kr_street/{bid}"))
    for pid, gk, w, h, *_r in KR_STREET_PROPS:
        p = STR_DIR / f"{pid}.png"
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: size {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"modern_city/ogv2_kr_street/{pid}"))
    return out


def write_manifest_from_pieces() -> None:
    items = [
        {"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl}
        for p, gk, lbl in all_manifest_entries()
    ]
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (object-gen-v2 Wave 2, 57 items).",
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
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}
    for k, v in pins.get("cells", {}).items():
        if k.startswith("ogv2w2:"):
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

    # ── A) 24 mci-* remakes (append new tiles, repoint rs["objects"][oid]["cells"] & mc-in-<oid> kit!) ──
    for oid, _gk, ew, eh in MCI_REMAKES:
        im = Image.open(MCI_DIR / f"{oid}.png").convert("RGBA")
        orig = rs["objects"][oid]
        kind = orig["kind"]
        w = orig["w"]
        rows_px = eh // T
        ys = [c[1] for c in orig["cells"]]
        top = min(ys)
        ko = orig["ko"]
        desc = orig.get("desc", ko)
        tags = orig.get("tags", [])

        # Preserve exact per-(rx, dy) layer & passability semantics of original mci-* object!
        orig_cell_map = {(c[0], c[1]): (c[2], c[3]) for c in orig["cells"]}
        new_cells = []
        krows = []
        for ry in range(rows_px):
            dy = top + ry
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                old_tid, layer_num = orig_cell_map.get((rx, dy), (-1, 3))
                if old_tid >= 0 and old_tid < len(ts["passability"]):
                    p_obj = ts["passability"][old_tid]
                    prio = ts["priority"][old_tid]
                else:
                    is_walk = (kind == "hang") or (dy < 0)
                    p_obj = PASS if is_walk else SOLID
                    prio = "upper"
                solid = not all(p_obj.values())
                tid = alloc_slot(
                    f"ogv2w2:mci:{oid}:{rx},{ry}",
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (object-gen-v2 리메이크 · 3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": prio,
                        "tags": ["modern-city", "실내", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                new_cells.append([rx, dy, tid, layer_num])
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        rs["objects"][oid]["cells"] = new_cells
        kid = f"mc-in-{oid}"
        existing_kit = next((k for k in ts.get("structureKits", []) if k.get("id") == kid), None)
        distinct_ko = {
            "lounge-sofa-cream": "크림 가죽 2인 라운지 소파",
            "sento-shoe-locker": "편백 다칸 신발장",
        }.get(oid, ko)
        if existing_kit:
            updated = dict(existing_kit)
            updated["name"] = distinct_ko
            updated["rows"] = krows
            new_kits.append(updated)
        else:
            new_kits.append({
                "id": kid,
                "kind": "section",
                "name": distinct_ko,
                "width": w,
                "height": rows_px,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "modern-city-interior",
                "ai": {
                    "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                    "placementRules": PLACE.get(kind, "실내 배치"),
                    "tags": ["modern-city", "실내", *tags],
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": ["현대 도시"],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": -top},
                },
            })

    # ── B) 21 New Interior Venue-2 + Gallery Props ──
    for sdir, pid, kind, _gk, w, h, up, ko, desc, tags, use, facing, cat, cat_ko in NEW_INTERIOR_SPECS:
        im = Image.open(sdir / f"{pid}.png").convert("RGBA")
        rows_px = im.height // T
        up_rows = up // T
        top = 0 if kind == "hang" else -up_rows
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
                is_walk = (ry < up_rows) or (kind == "hang")
                solid = not is_walk
                tid = alloc_slot(
                    f"ogv2w2:ven:{pid}:{rx},{ry}",
                    cell,
                    SOLID if solid else PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": "upper",
                        "tags": ["modern-city", "실내", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                cells.append([rx, dy, tid, 3])
                ups.append(tid)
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
                "layerHome": "upper",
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

    # ── C-1) 6 Korean Street Sangga Buildings (mc-bld-kr-*) ──
    for bid, w, h, tier, prog, door_dx, door_w, ko, desc in KR_BUILDINGS:
        im = Image.open(STR_DIR / f"{bid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2w2:bld:{bid}:{rx},{ry}",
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

        access = [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)]
        new_kits.append({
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
                "placementRules": "땅(보도) 위 위층. 키트 아래 한 줄이 문 앞 접근 칸(보도)이어야 한다.",
                "tags": ["modern-city", "building", "country:kr", f"tier:{tier}", f"program:{prog}", ko],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["현대 도시"],
                "origin": "ai",
                "confidence": "high",
                "access": access,
            },
            "parts": [
                {
                    "id": "door",
                    "kind": "entrance",
                    "dx": door_dx,
                    "dy": h - 1,
                    "w": door_w,
                    "h": 1,
                    "note": "문 칸(그림) — 문 칸 자체는 막힘, 바로 아래 보도 칸이 문 앞 접근 칸",
                }
            ],
        })

    # ── C-2) 6 Korean Street / Alley Props (mc-prop-kr-*) ──
    for pid, _gk, w, h, slot, kr_set, max_n, ko, desc in KR_STREET_PROPS:
        im = Image.open(STR_DIR / f"{pid}.png").convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            is_base = ry == h - 1
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    f"ogv2w2:strprop:{pid}:{rx},{ry}",
                    cell,
                    SOLID if is_base else PASS,
                    "upper",
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if is_base else "passable",
                        "defaultLayer": "upper",
                        "tags": ["modern-city", "prop", "country:kr", ko],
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
                "placementRules": "보도·골목·마당 위 위층. 맨 아랫줄 막힘, 윗줄 ★.",
                "tags": ["modern-city", "prop", "country:kr", f"slot:{slot}", f"set:{kr_set}", f"max:{max_n}", ko],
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

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))
        assert np.array_equal(np.asarray(out_sheet.crop((px_x, px_y, px_x + T, px_y + T))), np.asarray(cell_im)), tid

    # Verify ZERO mutation on pre-existing tiles < count0!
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
        "mci_remakes": len(MCI_REMAKES),
        "new_interiors": len(NEW_INTERIOR_SPECS),
        "kr_buildings": len(KR_BUILDINGS),
        "kr_street_props": len(KR_STREET_PROPS),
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
