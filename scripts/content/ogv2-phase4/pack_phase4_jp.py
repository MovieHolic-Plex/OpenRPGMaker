#!/usr/bin/env python3
"""Pack Phase 4 (60 Japanese City Kana-Storefronts, Shrine, Poles/Wires & Street Furniture) into oprn-store-pack/1."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"

# (id, type_str, place_str, ko, desc, tags)
ITEMS = [
    # P4-01: Kana Dining (6)
    ("jp-ogv2-bld-ramen", "building", "prop", "일본 동네 라멘집 (가나 간판)", "붉은 노렌과 식권발매기, 가타카나 라멘 간판을 갖춘 2층 라멘 가게.", ["일본", "상점가", "라멘"]),
    ("jp-ogv2-bld-sushi", "building", "prop", "일본 동네 스시집 (가나 간판)", "편백 격자문과 쪽빛 물결 노렌, 히라가나 스시 나무 간판 가게.", ["일본", "상점가", "초밥"]),
    ("jp-ogv2-bld-teishoku", "building", "prop", "일본 백반 정식당 (가나 간판)", "모형 음식 진열창과 히라가나 메시 간판이 달린 동네 정식집.", ["일본", "상점가", "식당"]),
    ("jp-ogv2-bld-izakaya-tanuki", "building", "prop", "일본 골목 이자카야 타누키", "탄화 삼나무 외벽과 아카초친 제등 2개, 너구리 도자기상이 놓인 선술집.", ["일본", "요코초", "이자카야"]),
    ("jp-ogv2-bld-kissaten-luna", "building", "prop", "일본 쇼와 레트로 킷사텐 루나", "초록 줄무늬 차양과 파르페 모형, 가타카나 루나 간판의 옛 다방.", ["일본", "상점가", "다방"]),
    ("jp-ogv2-bld-wagashi", "building", "prop", "일본 전통 화과자점 카시와야", "기와 처마와 경단·모찌 진열장, 히라가나 현판을 갖춘 화과자 가게.", ["일본", "상점가", "화과자"]),
    # P4-02: Kana Fresh & Dagashi (6)
    ("jp-ogv2-bld-yaoya", "building", "prop", "일본 상점가 채소가게 야오야", "초록 줄무늬 차양 아래 무·양배추·귤 상자가 쌓인 청과점.", ["일본", "상점가", "채소가게"]),
    ("jp-ogv2-bld-sakana", "building", "prop", "일본 상점가 생선가게 사카나", "파란 노렌과 얼음 매대 위 고등어·도미·문어가 진열된 생선가게.", ["일본", "상점가", "생선가게"]),
    ("jp-ogv2-bld-oniku", "building", "prop", "일본 상점가 정육·고로케점 오니쿠", "정육 쇼케이스와 갓 튀긴 고로케 보온창이 나란히 있는 정육점.", ["일본", "상점가", "정육점"]),
    ("jp-ogv2-bld-pan-bakery", "building", "prop", "일본 동네 빵집 (가타카나 간판)", "멜론빵 트레이와 바게트 바구니, 가타카나 빵 간판의 동네 베이커리.", ["일본", "상점가", "빵집"]),
    ("jp-ogv2-bld-dagashi", "building", "prop", "일본 골목 모퉁이 막과자점 다가시야", "양철 지붕 아래 캡슐 뽑기와 10엔 메달 게임기, 유리병 과자가 놓인 막과자점.", ["일본", "주택가", "막과자"]),
    ("jp-ogv2-bld-sake-liquor", "building", "prop", "일본 동네 주류점 사카야", "삼나무 스기다마 공과 맥주 플라스틱 상자, 자판기가 놓인 술가게.", ["일본", "상점가", "주류점"]),
    # P4-03: Kana Retail & Services (6)
    ("jp-ogv2-bld-kusuri", "building", "prop", "일본 동네 약국·드럭스토어 쿠스리", "노랑·빨강 히라가나 쿠스리 간판과 노보리 깃발, 화장지 매대가 놓인 약국.", ["일본", "상점가", "약국"]),
    ("jp-ogv2-bld-honya", "building", "prop", "일본 동네 서점 혼야", "이동식 잡지·만화 회전 진열대와 히라가나 혼야 간판 서점.", ["일본", "상점가", "서점"]),
    ("jp-ogv2-bld-furawaa", "building", "prop", "일본 동네 꽃집 플라워", "계단식 생화 양동이 진열대와 가타카나 간판 꽃집.", ["일본", "상점가", "꽃집"]),
    ("jp-ogv2-bld-heasaron", "building", "prop", "일본 모던 미용실 헤어살롱", "화이트 사이딩과 원목 포인트벽, 통유리 거울창의 헤어살롱.", ["일본", "상점가", "미용실"]),
    ("jp-ogv2-bld-saikuru", "building", "prop", "일본 동네 자전거점 사이클", "바구니 달린 마마차리 자전거 2대와 공기주입기가 놓인 자전거 가게.", ["일본", "상점가", "자전거점"]),
    ("jp-ogv2-bld-hausu-realty", "building", "prop", "일본 역앞 임대 부동산 하우스", "유리창 가득 방 도면 매물표가 붙은 역세권 부동산 중개소.", ["일본", "역앞", "부동산"]),
    # P4-04: Shuttered, Zakkyo & Modern Homes (6)
    ("jp-ogv2-bld-shutter-sign", "building", "prop", "일본 셔터 내린 옛 담배가게", "바랜 타바코 간판은 남고 회색 철제 셔터가 굳게 내려진 점포.", ["일본", "상점가", "셔터가게"]),
    ("jp-ogv2-bld-shutter-tenanto", "building", "prop", "일본 임대모집 셔터 빈점포", "내려진 철제 셔터 한가운데 노란 테난트 모집 안내문이 붙은 빈 가게.", ["일본", "상점가", "빈점포"]),
    ("jp-ogv2-bld-zakkyo-5f", "building", "prop", "일본 역앞 5층 잡거빌딩", "오른쪽 모서리를 따라 층별 세로 돌출간판 5개가 줄지은 5층 상가빌딩.", ["일본", "역앞", "잡거빌딩"]),
    ("jp-ogv2-bld-house-katanagare-a", "building", "prop", "일본 신축 금속 외쪽지붕 단독주택", "태양광 패널 갈바륨 외쪽지붕과 투톤 사이딩, 빨간 사각 우편함의 신축 주택.", ["일본", "주택가", "단독주택"]),
    ("jp-ogv2-bld-house-box-siding-b", "building", "prop", "일본 모던 박스형 사이딩 단독주택", "차콜·베이지 입체 박스형 사이딩과 기능문주를 갖춘 현대 일본 주택.", ["일본", "주택가", "단독주택"]),
    ("jp-ogv2-bld-kyosho-3f", "building", "prop", "일본 도심 3층 빌트인차고 협소주택", "1층 필로티 차고에 경차가 주차된 도쿄식 3층 좁은 협소주택.", ["일본", "주택가", "협소주택"]),
    # P4-05: Shrine, Jizo, School & Machi-Kouba (6)
    ("jp-ogv2-shrine-torii", "prop", "prop", "일본 동네 신사 주홍 토리이", "금줄 시메나와가 걸리고 가운데로 걸어 지나가는 주홍빛 신사 토리이.", ["일본", "신사", "토리이"]),
    ("jp-ogv2-shrine-haiden", "building", "prop", "일본 동네 신사 배전 본당", "곧은 동판 지붕과 방울 줄 스즈오, 나무 새전함을 갖춘 동네 신사 배전.", ["일본", "신사", "배전"]),
    ("jp-ogv2-shrine-chozuya", "prop", "prop", "일본 신사 데미즈야 손물터", "네 기둥 지붕 아래 화강석 수반과 대나무 국자가 놓인 정화수 정자.", ["일본", "신사", "데미즈야"]),
    ("jp-ogv2-jizo-hokora", "prop", "prop", "일본 길가 붉은 턱받이 지장보살 사당", "작은 나무 지붕 사당 안 붉은 턱받이를 두른 돌 지장보살상.", ["일본", "주택가", "지장보살"]),
    ("jp-ogv2-bld-shogakko", "building", "prop", "일본 공립 3층 소학교 교사동", "옥상 안전 철망과 둥근 시계, 현관 신발장 포치·벚나무가 어우러진 소학교.", ["일본", "학교", "소학교"]),
    ("jp-ogv2-bld-machi-kouba", "building", "prop", "일본 시타마치 2층 가내 마치코바", "1층 반쯤 열린 선반 기계 작업장 셔터와 2층 살림집 빨래 베란다의 동네 공장.", ["일본", "시타마치", "마치코바"]),
    # P4-06: Station, Coin Laundry, Gas & Parking (6)
    ("jp-ogv2-bld-eki-local", "building", "prop", "일본 사철 소형 지상역사", "청록 금속 지붕 시계와 교통카드 개찰구·발매기가 보이는 동네 지상역.", ["일본", "역", "지상역사"]),
    ("jp-ogv2-bld-coin-laundry", "building", "prop", "일본 24시 코인세탁소 점포", "하늘색·노란 가타카나 간판과 드럼 세탁기 3대가 들여다보이는 코인세탁소.", ["일본", "주택가", "코인세탁소"]),
    ("jp-ogv2-bld-gas-stand", "building", "prop", "일본 도심 천장현수식 주유소", "주황 캐노피 천장에서 주유 호스가 내려오는 일본 특유의 현수식 주유소.", ["일본", "도로", "주유소"]),
    ("jp-ogv2-tsukigime-sign-fence", "prop", "prop", "일본 월극주차장 번호판 파이프 울타리", "1·2·3 번호판 단관 파이프 펜스와 콘크리트 주차 스토퍼 블록.", ["일본", "주차장", "월극주차"]),
    ("jp-ogv2-coin-parking-gate", "prop", "prop", "일본 노란 코인파킹 요금판 & 플랩판", "녹색 빈자리 등이 켜진 노란 요금 안내판과 정산기·바닥 잠금 플랩.", ["일본", "주차장", "코인파킹"]),
    ("jp-ogv2-ekimae-rotary-shelter", "prop", "prop", "일본 역앞 로터리 버스·택시 승강장", "곡면 지붕 쉘터와 둥근 파란 버스정류장 표지봉 세트.", ["일본", "역앞", "버스정류장"]),
    # P4-07: Poles, Overhead Wires & Orange Mirror (6)
    ("jp-ogv2-pole-concrete-trans", "prop", "prop", "일본 주상변압기·노란지선커버 전봇대", "원통 변압기와 노란 대각선 지선 보호 커버가 달린 10미터 비례 콘크리트 전주.", ["일본", "전봇대", "전선"]),
    ("jp-ogv2-pole-streetlight", "prop", "prop", "일본 주택가 방범등·가구표시판 전주", "하얀 방범 가로등과 파란 세로 번지 표시판이 붙은 생활도로 전봇대.", ["일본", "전봇대", "가로등"]),
    ("jp-ogv2-wire-ew-sag", "prop", "roof", "일본 머리위 수평 처진 3선 전선 오버레이", "전봇대 사이를 가로로 자연스럽게 처지며 잇는 3가닥 공중 전선.", ["일본", "전선", "오버레이"]),
    ("jp-ogv2-wire-ns-span", "prop", "roof", "일본 머리위 세로 3선 전선 오버레이", "남북 방향으로 이어지는 3가닥 공중 전선 오버레이.", ["일본", "전선", "오버레이"]),
    ("jp-ogv2-wire-diag-drop", "prop", "roof", "일본 전주-주택 대각선 인입선 오버레이", "전봇대에서 집 처마로 비스듬히 내려오는 대각선 전기 인입선.", ["일본", "전선", "오버레이"]),
    ("jp-ogv2-curve-mirror-orange", "prop", "prop", "일본 주택가 주황 기둥·테두리 커브미러", "기둥과 원형 테두리가 모두 선명한 주황색인 일본 골목 안전 반사경.", ["일본", "생활도로", "커브미러"]),
    # P4-08: Walls, Gatepost & Carport (6)
    ("jp-ogv2-block-wall-sukashi", "prop", "prop", "일본 투각 구멍 무늬 콘크리트 블록담", "마름모·물결 모양 구멍이 뚫린 투각 블록이 섞인 6단 회색 블록 담장.", ["일본", "주택가", "블록담"]),
    ("jp-ogv2-block-wall-fence", "prop", "prop", "일본 콘크리트 블록 + 알루미늄 가림펜스 담", "낮은 블록 기단 위에 짙은 가로 루버 펜스를 얹은 신축 주택 경계담.", ["일본", "주택가", "펜스"]),
    ("jp-ogv2-monchu-gatepost", "prop", "prop", "일본 단독주택 표찰·인터폰 기능문주", "문패·인터폰·조명·빨간 우편함이 하나로 모인 현관 기능문주와 화분.", ["일본", "주택가", "문기둥"]),
    ("jp-ogv2-carport-single", "prop", "prop", "일본 교외 외쪽기둥 폴리카보네이트 카포트", "한쪽 알루미늄 기둥으로 반투명 청색 지붕을 받치는 주택 앞 주차 지붕.", ["일본", "주택가", "카포트"]),
    ("jp-ogv2-bicycle-roof-port", "prop", "prop", "일본 지붕형 마마차리 자전거 보관소", "비 가림 지붕 아래 바구니 달린 통근 자전거 3대가 세워진 주륜장.", ["일본", "역앞", "자전거"]),
    ("jp-ogv2-park-animal-spring", "prop", "prop", "일본 동네 가구공원 판다 스프링 놀이기구", "귀여운 판다 스프링 놀이기구와 공원 입구 차도메 진입방지봉.", ["일본", "공원", "놀이기구"]),
    # P4-09: Road Markings & Gutters (6)
    ("jp-ogv2-road-rosokutai-h", "prop", "decal", "일본 생활도로 흰 노측대 실선 & 측구 뚜껑(가로)", "보도 없는 일본 주택가 길가의 콘크리트 측구 덮개와 흰 실선 노측대.", ["일본", "노면표시", "노측대"]),
    ("jp-ogv2-road-rosokutai-v", "prop", "decal", "일본 생활도로 흰 노측대 실선 & 측구 뚜껑(세로)", "세로 방향 콘크리트 도랑 뚜껑 줄과 흰 실선 노측대.", ["일본", "노면표시", "노측대"]),
    ("jp-ogv2-sokkou-grate-strip", "prop", "decal", "일본 도로 측구 철제 그레이팅 배수구", "콘크리트 도랑 뚜껑 사이 끼워진 아연도금 철제 배수 그레이팅.", ["일본", "노면표시", "배수구"]),
    ("jp-ogv2-road-30-orange", "prop", "decal", "일본 생활도로 세로로 긴 주황 30 노면표시", "운전자 시점에 맞춰 세로로 길쭉하게 도색된 주황색 30 속도제한 표시.", ["일본", "노면표시", "속도제한"]),
    ("jp-ogv2-road-tomare-tate", "prop", "decal", "일본 골목 교차로 흰 정지선 & 토마레 노면표시", "굵은 흰 정지선 아래 히라가나 토마레 글자가 칠해진 일시정지 표시.", ["일본", "노면표시", "정지선"]),
    ("jp-ogv2-manhole-sakura", "prop", "decal", "일본 지자체 벚꽃 채색 디자인 맨홀", "분홍 벚꽃 다섯 꽃잎이 정교하게 채색된 일본식 원형 디자인 맨홀.", ["일본", "노면표시", "맨홀"]),
    # P4-10: Everyday Shitamachi Props (6)
    ("jp-ogv2-propane-pair", "prop", "prop", "일본 주택 외벽 회색 프로판 봄베 2본 세트", "가스 마이컴 계량기 아래 사슬로 고정된 키 큰 회색 프로판 가스통 2개.", ["일본", "주택가", "프로판가스"]),
    ("jp-ogv2-shitamachi-pots", "prop", "prop", "일본 시타마치 집앞 나팔꽃·분재 화분 줄", "2단 나무 받침대 위 나팔꽃 시렁과 소나무 분재·수국 화분이 늘어선 골목 화단.", ["일본", "시타마치", "화분"]),
    ("jp-ogv2-monohoshi-pole", "prop", "prop", "일본 마당 하늘색 캡 빨래장대 & 이불건조", "콘크리트 받침 장대에 무늬 이불과 흰 셔츠가 널린 마당 빨래대.", ["일본", "주택가", "빨래장대"]),
    ("jp-ogv2-chonaikai-board", "prop", "prop", "일본 동판지붕 초나이카이 동네 게시판", "유리 미닫이문 안에 축제·방재·분리수거 전단이 붙은 동네 자치회 게시판.", ["일본", "주택가", "게시판"]),
    ("jp-ogv2-gomi-net-cage", "prop", "prop", "일본 아침 까마귀 방지 노란 그물 쓰레기 집적소", "반투명 흰 쓰레기봉투 더미 위로 노란 까마귀 방지 그물이 덮인 수거함.", ["일본", "주택가", "쓰레기망"]),
    ("jp-ogv2-shokaki-hydrant-sign", "prop", "prop", "일본 골목 빨간 소화기함 & 소화전 표지주", "길모퉁이 빨간 철제 소화기 보관함과 원형 소화전 안내 폴대.", ["일본", "주택가", "소화기"]),
]


def main() -> None:
    assert len(ITEMS) == 60
    spec_items = []
    for pid, typ, plc, ko, desc, tags in ITEMS:
        im = Image.open(PIECES_DIR / f"{pid}.png")
        w, h = im.width // 16, im.height // 16
        entry: dict = {
            "id": pid, "name": ko, "type": typ, "place": plc, "w": w, "h": h,
            "tags": tags, "words": [ko, pid], "description": desc,
        }
        if pid == "jp-ogv2-shrine-torii":
            entry["block"] = [[0, 3], [2, 3]]
        elif typ == "building":
            entry["block"] = [[x, y] for y in range(1, h) for x in range(w)]
        spec_items.append(entry)

    spec = {
        "packId": "ogv2-phase4-jp",
        "title": "일본 도시 가나간판·신사·전봇대전선·생활도로 60종 팩",
        "summary": "Carbon Medium 1-pass 3/4 Japanese Kana shopfronts, shuttered stores, shrine, utility poles/wires & road markings (60 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": spec_items,
    }
    SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "20"],
        cwd=ROOT,
        check=True,
    )


if __name__ == "__main__":
    main()
