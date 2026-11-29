#!/usr/bin/env python3
"""Generate tiledata/murim-ogv2-bundle/spec.json, compile oprn-store-pack/1, update seed.json, and rebuild ledger.json.

Note: Owner waivers for bundled/shared gating live separately under harness-data/object-gate/waivers/ and are tied to explicit owner decisions; this script does not write or renew waivers.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

BUNDLE_DIR = ROOT / "tiledata" / "murim-ogv2-bundle"
PIECES_DIR = BUNDLE_DIR / "pieces"
SPEC_PATH = BUNDLE_DIR / "spec.json"
SEED_PATH = ROOT / "harness-data" / "object-gen-v2" / "seed.json"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / "owner-ogv2-murim-bundle-2026-11-29.json"

ITEMS_META = [
    # MU-01 Terrain & Bridge
    ("mu-terrain-grass-lush", "강호 취록 산야 풀밭", "terrain", ["무림", "풀밭", "바닥"], "푸른 강호 산야의 클로버와 풀포기가 어우러진 잔디 바닥."),
    ("mu-terrain-dirt-path", "강호 다진 황토 산길", "terrain", ["무림", "흙길", "산길"], "잔자갈과 수레 자국이 배어 있는 다진 황토 길."),
    ("mu-terrain-bluestone-court", "정파 연무장 청석 박석 바닥", "terrain", ["무림", "청석", "연무장", "돌길"], "반듯하게 맞물린 문파 연무장 청석 판석 바닥."),
    ("mu-terrain-cliff-rock", "무림 기암 절벽 바위턱", "terrain", ["무림", "절벽", "암벽"], "윗면 바위턱과 수직 단층 결이 드러난 산악 절벽."),
    ("mu-terrain-lotus-water", "강호 비취 연못과 연꽃", "terrain", ["무림", "연못", "물", "연꽃"], "비취빛 물결 위로 연잎과 분홍 연꽃이 떠 있는 석조 연못."),
    ("mu-prop-arch-bridge", "강호 주홍 난간 백옥 무지개다리", "structure", ["무림", "다리", "석교"], "백옥 아치 석축 위에 주홍 목조 난간을 올린 강호 무지개다리."),
    # MU-02 Walls & Gates
    ("mu-bld-shanmen-pailou", "명문정파 삼간 산문 패루", "building", ["무림", "산문", "패루", "문파"], "겹처마 청기와와 주홍 기둥으로 세운 문파 입구 대산문 패루."),
    ("mu-wall-courtyard-h", "강호 백회 기와담 가로채", "structure", ["무림", "담장", "기와담"], "청기와 지붕을 얹은 백회 회벽과 투창 격자 가로 담장."),
    ("mu-wall-courtyard-v", "강호 백회 기와담 세로채", "structure", ["무림", "담장", "기와담"], "남북으로 이어지는 청기와 용마루 백회 세로 담장."),
    ("mu-wall-bamboo-fence", "죽림 청죽 엮음 울타리", "structure", ["무림", "대나무", "울타리"], "푸른 대나무 줄기를 엮어 묶은 은거지 대나무 울타리."),
    ("mu-prop-cliff-stairs", "문파 산문 백석 돌계단", "structure", ["무림", "계단", "석계단"], "백석 난간 기둥을 양옆에 둔 문파 산문 오름 돌계단."),
    ("mu-prop-sect-monolith", "문파 금제 주홍 각인 경계석비", "prop", ["무림", "비석", "경계석"], "붉은 부적 천이 묶인 자연석 문파 경계 비석."),
    # MU-03 Sect Buildings
    ("mu-bld-martial-dojo", "무림 정파 대연무관 무관", "building", ["무림", "무관", "연무관", "도장"], "넓은 청기와 지붕과 격자창, 홍등을 갖춘 무림 연무관 본채."),
    ("mu-bld-zhangmen-hall", "문파 장문인 거처 정심원", "building", ["무림", "장문인", "전각", "문파"], "비취 유리기와 지붕과 둥근 달창이 돋보이는 장문인 거처."),
    ("mu-bld-sword-forge", "주검방 명검 화로 대장간", "building", ["무림", "대장간", "주검방", "화로"], "붉게 달아오른 야철 화로와 모루가 놓인 명검 주조 대장간."),
    ("mu-bld-medicine-hall", "약왕곡 약초 건조 의관", "building", ["무림", "약방", "의관", "약초"], "처마 밑 약초 다발과 호리병 표식이 걸린 강호 의관 약방."),
    ("mu-bld-demon-hall", "마교 흑요 주홍 혈마전", "building", ["무림", "마교", "혈마전", "사파"], "검붉은 겹처마와 화염 화로가 늘어선 마교 총단 대전."),
    ("mu-bld-teahouse", "강호 길목 죽림 다관", "building", ["무림", "다관", "찻집", "강호"], "푸른 차 깃발과 다기 진열대가 반기는 강호 길목 다관."),
    # MU-04 Town Buildings
    ("mu-bld-weapon-shop", "신병각 도검 병기 상점", "building", ["무림", "병기점", "무기상", "마두벽"], "마두벽 회벽 아래 도검과 창을 진열한 강호 병기 상점."),
    ("mu-bld-qianzhuang", "강호 은자 환전 전장", "building", ["무림", "전장", "전당포", "상점"], "엽전 표식과 철창 격자 창구를 갖춘 강호 전장 전당포."),
    ("mu-bld-silk-shop", "강남 금수 비단 포목점", "building", ["무림", "포목점", "비단", "의상방"], "난간마다 오색 비단 필을 걸어 둔 강남 포목 의상방."),
    ("mu-bld-scholar-home", "강남 마두벽 백벽 사합원", "building", ["무림", "민가", "사합원", "백벽"], "계단식 마두벽과 대나무 화분이 어우러진 강남 백벽 민가."),
    ("mu-bld-beggar-hut", "강호 볏짚 초가 오두막", "building", ["무림", "초가", "오두막", "개방"], "호리병과 대나무 지팡이가 기대어진 소박한 강호 초가집."),
    ("mu-bld-river-tavern", "취선루 강변 이층 주루", "building", ["무림", "주루", "객잔", "술집"], "이층 난간과 술 깃발, 봉인 술독이 늘어선 강변 주루."),
    # MU-05 Dojo Props
    ("mu-dojo-sandbag-frame", "무관 철사장 모래주머니 수련틀", "prop", ["무림", "수련", "사주대", "무관"], "굵은 나무 틀에 매단 모래주머니 한 쌍과 철사 화로."),
    ("mu-dojo-stone-locks", "무관 역사 수련 석쇄 묶음", "prop", ["무림", "수련", "석쇄", "무관"], "손잡이가 파인 대소 수련용 돌자물쇠 석쇄와 청동 추."),
    ("mu-dojo-archery-targets", "강호 궁술 암기 짚단 과녁판", "prop", ["무림", "과녁", "궁술", "암기"], "화살과 비도가 꽂힌 짚단 동심원 과녁판 한 쌍."),
    ("mu-dojo-stone-lions", "문파 산문 수호 석사자 한쌍", "prop", ["무림", "석사자", "수호상", "산문"], "여의주를 밟고 앉은 문파 정문 수호 돌사자 한 쌍."),
    ("mu-dojo-meditation-dais", "문파 단전호흡 좌선 포단", "low_furniture", ["무림", "좌선", "포단", "수련"], "낮은 목조 단 위에 둥근 짚 방석과 소형 향로를 둔 좌선석."),
    ("mu-dojo-drum-rack", "연무장 용틀 주홍 대고", "prop", ["무림", "대고", "북", "연무장"], "용머리 나무 틀에 매단 주홍 칠 연무장 큰북."),
    # MU-06 Nature
    ("mu-nat-bamboo-grove", "취죽림 푸른 대나무 군락", "organic", ["무림", "대나무", "죽림", "나무"], "마디가 선명한 푸른 대줄기와 댓잎이 우거진 대나무 군락."),
    ("mu-nat-cliff-pine", "무림 절벽 기암 노송", "organic", ["무림", "소나무", "노송", "나무"], "구름처럼 층진 솔잎과 뒤틀린 줄기의 산악 기암 노송."),
    ("mu-nat-peach-tree", "도화림 만개한 복숭아나무", "organic", ["무림", "도화", "복숭아나무", "나무"], "분홍 꽃구름이 만개하고 꽃잎이 흩날리는 도화림 나무."),
    ("mu-nat-taihu-rock", "문파 후원 구멍 뚫린 태호석", "prop", ["무림", "태호석", "괴석", "정원"], "바람과 물에 깎인 구멍과 이끼가 멋스러운 정원 태호석."),
    ("mu-nat-stone-lantern", "강호 후원 육각 석등", "prop", ["무림", "석등", "등불", "정원"], "따스한 등불이 비치는 육각 지붕 화강암 석등."),
    ("mu-nat-bixi-stele", "문파 고전 귀부 거북 비석", "prop", ["무림", "귀부", "비석", "문파"], "돌거북 귀부 위에 운룡 머릿돌을 얹은 고대 문파 비석."),
    # MU-07 Street & Stage
    ("mu-prop-leitai-stage", "강호 태극 문양 비무대 뇌대", "structure", ["무림", "비무대", "뇌대", "연무장"], "태극 문양 청석 상판과 주홍 기둥 계단을 갖춘 무림 비무대."),
    ("mu-prop-baozi-stall", "강호 김 모락 만두 국수 노점", "prop", ["무림", "노점", "만두", "국수"], "대나무 찜통에서 김이 피어오르는 강호 길거리 만두 국수 가판."),
    ("mu-prop-sect-banners", "문파 운문 대장기 쌍깃대", "prop", ["무림", "깃발", "대장기", "문파"], "붉고 푸른 톱니 문파 대장기가 펄럭이는 쌍깃대."),
    ("mu-prop-bronze-ding", "대전 앞마당 청동 삼족 대향로", "prop", ["무림", "향로", "청동정", "문파"], "연기가 피어오르는 문파 대전 앞마당 세 발 청동 정 향로."),
    ("mu-prop-escort-cart", "강호 표국 표기 보물 운송 마차", "prop", ["무림", "표국", "마차", "상자"], "철테 보물 궤짝과 표국 삼각 깃발을 실은 호송 수레."),
    ("mu-prop-courtyard-well", "강호 기와지붕 팔각 돌우물", "prop", ["무림", "우물", "마당"], "작은 청기와 지붕과 두레박 물레를 얹은 팔각 돌우물."),
    # MU-08 Indoor Surfaces
    ("mu-in-floor-wood", "무림 객잔 광택 널마루 바닥", "terrain", ["무림", "실내", "마루", "바닥"], "따뜻한 나뭇결이 살아 있는 객잔·무관 실내 널마루."),
    ("mu-in-floor-stone", "문파 대전 연마 청석 실내바닥", "terrain", ["무림", "실내", "청석", "바닥"], "매끄럽게 다듬은 문파 대전·장경각 청석 타일 바닥."),
    ("mu-in-floor-carpet", "대전 금문 운문 진홍 융단", "terrain", ["무림", "실내", "융단", "카펫"], "금빛 구름 뇌문 테두리를 수놓은 진홍색 실내 융단."),
    ("mu-in-wall-inn", "객잔 전통 격자창 백회 실내벽", "structure", ["무림", "실내", "벽면", "객잔"], "나무 격자창과 목조 허리판이 있는 객잔 백회 실내 벽면."),
    ("mu-in-wall-sect", "문파 대전 주칠 기둥 비단 실내벽", "structure", ["무림", "실내", "벽면", "문파"], "주홍 칠 원기둥과 금테 비단 벽판으로 꾸민 문파 대전 실내 벽면."),
    ("mu-in-screen-dragon", "산수 운룡 육폭 접이 병풍", "tall_furniture", ["무림", "실내", "병풍", "가구"], "청록 산수와 금빛 구름용을 그린 여섯 폭 흑단 병풍."),
    # MU-09 Indoor Sect Furniture
    ("mu-in-sect-throne", "장문인 호피 태사의 진홍 단상", "tall_furniture", ["무림", "실내", "태사의", "단상"], "호랑이 가죽을 걸친 흑단 태사의와 향로를 올린 장문인 단상."),
    ("mu-in-scroll-shelf", "장경각 무공 비급 두루마리 서가", "tall_furniture", ["무림", "실내", "서가", "비급"], "선장본 비급책과 비단 두루마리가 가득 꽂힌 장경각 서가."),
    ("mu-in-sword-altar", "문파 조사 패위 보검 봉안 제단", "tall_furniture", ["무림", "실내", "제단", "보검"], "조사 위패와 전승 보검, 붉은 촛대를 모신 문파 제단."),
    ("mu-in-herb-cabinet", "약왕곡 백초 서랍 약재장", "tall_furniture", ["무림", "실내", "약장", "의관"], "수십 칸 약재 서랍과 백자 약단지, 약절구를 얹은 한약장."),
    ("mu-in-guqin-table", "은거 고수 칠현금 향로 탁자", "low_furniture", ["무림", "실내", "거문고", "칠현금"], "일곱 줄 칠현금과 청자 향로를 올려 둔 고풍스러운 금탁."),
    ("mu-in-scholar-desk", "문파 군사 문방사우 서안 책상", "low_furniture", ["무림", "실내", "서안", "책상"], "펼친 화선지 두루마리와 벼루, 붓걸이를 갖춘 문방사우 서안."),
    # MU-10 Indoor Inn Furniture
    ("mu-in-canopy-bed", "강호 객잔 주홍 휘장 조각 침상", "tall_furniture", ["무림", "실내", "침대", "침상"], "붉은 비단 휘장과 자수 이불을 갖춘 전통 조각 가자상 침대."),
    ("mu-in-inn-counter", "객잔 장궤 주판 술독 계산대", "tall_furniture", ["무림", "실내", "카운터", "객잔"], "붉은 봉인 소흥주 술독 선반과 황동 주판이 놓인 객잔 장궤."),
    ("mu-in-eight-immortals-table", "객잔 청화백자 주안상 팔선탁", "low_furniture", ["무림", "실내", "식탁", "팔선탁"], "청화백자 술병과 안주 접시, 걸상이 놓인 사각 팔선탁."),
    ("mu-in-wok-hearth", "객잔 주방 무쇠솥 대나무찜통 화덕", "low_furniture", ["무림", "실내", "부엌", "화덕"], "장작불 아궁이 위로 무쇠 중식 솥과 대나무 찜통이 오른 화덕."),
    ("mu-in-treasure-chest", "무림 금장 주홍 칠 비급 보물궤", "low_furniture", ["무림", "실내", "보물상자", "궤짝"], "황동 구름 자물쇠와 모서리 장식을 단 주홍 칠 보물상자."),
    ("mu-in-palace-lantern", "실내 흑단 육각 홍등 스탠드", "tall_furniture", ["무림", "실내", "홍등", "조명"], "붉은 술이 달린 육각 비단 궁등을 매단 실내 흑단 등가."),
]


WALKABLE_GROUND_IDS = {
    "mu-terrain-grass-lush",
    "mu-terrain-dirt-path",
    "mu-terrain-bluestone-court",
    "mu-in-floor-wood",
    "mu-in-floor-stone",
    "mu-in-floor-carpet",
}


def compute_placement(pid: str, kind: str, w: int, h: int) -> tuple[str | None, list[list[int]]]:
    if pid in WALKABLE_GROUND_IDS:
        return "ground", []
    if kind == "terrain":
        # Water & cliff rock block movement across every cell
        return None, [[x, y] for y in range(h) for x in range(w)]
    if pid == "mu-prop-arch-bridge":
        # Top/bottom parapet rails block; center deck rows (y=1..h-2) are passable
        return None, [[x, y] for y in (0, h - 1) for x in range(w)]
    if pid == "mu-prop-cliff-stairs":
        # Outer stone balusters (x=0, x=w-1) block; center stair treads are passable
        return None, [[x, y] for y in range(1, h) for x in (0, w - 1)]
    if pid == "mu-bld-shanmen-pailou":
        # Pailou arch pillars on outer columns block; central archway (x=2..3) is passable
        return None, [[x, y] for y in range(h - 2, h) for x in (0, 1, 4, 5)]
    return None, [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]


def main() -> None:
    items = []
    for pid, ko_name, kind, tags, desc in ITEMS_META:
        png = PIECES_DIR / f"{pid}.png"
        assert png.is_file(), f"Missing {png}"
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
        "packId": "murim-ogv2-bundle",
        "title": "무림 강호 정식 번들 칩셋 전용 60종 스토어 팩",
        "summary": "Carbon Medium 1-pass 3/4 Wuxia terrain, walls, mountain gates, sect/town buildings, dojo/bamboo/street props, and RoomSpec interiors (60 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {SPEC_PATH} ({len(items)} items)")

    blobs_dir = BUNDLE_DIR / "dist-pack" / "blobs"
    if blobs_dir.is_dir():
        for old_blob in blobs_dir.glob("*.png"):
            old_blob.unlink()

    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH.relative_to(ROOT)), "--out", "tiledata/murim-ogv2-bundle/dist-pack"],
        cwd=ROOT,
        check=True,
    )

    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    seed["batches"] = [b for b in seed["batches"] if b["id"] != "murim-ogv2-bundle"]
    seed["batches"].append({
        "id": "murim-ogv2-bundle",
        "spec": "tiledata/murim-ogv2-bundle/spec.json",
        "piecesDir": "tiledata/murim-ogv2-bundle/pieces",
        "packDir": "tiledata/murim-ogv2-bundle/dist-pack",
        "count": 60,
    })
    SEED_PATH.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Updated harness-data/object-gen-v2/seed.json (+murim-ogv2-bundle)")

    subprocess.run(["npm", "run", "-s", "harness", "--", "object-gen-v2", "ledger"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
