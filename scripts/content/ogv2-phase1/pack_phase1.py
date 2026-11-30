#!/usr/bin/env python3
"""Build spec.json and oprn-store-pack/1 for Phase 1 (60 Korean buildings)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
PALETTE_REL = "../../../harness/object-gen-v2/palettes/fable-city.json"

# (id, w, h, tier, program_or_none, door_dx, door_w, roof_empty, ko, desc)
# CRITICAL: ko MUST contain ZERO 2+ ASCII letter sequences (/[A-Za-z]{2,}/u) and be 100% unique!
PHASE1_BUILDINGS: list[tuple[str, int, int, str, str | None, int, int, bool, str, str]] = [
    # W01: Villas, Dasedae & Guardhouse (6)
    ("mc-bld-kr-villa-A", 4, 7, "medium", "mc_villa", 2, 1, False, "한국 화강석 필로티 빌라 1호",
     "녹색 우레탄 방수 옥상·파란 물탱크와 1층 필로티 주차장·공동현관 유리문을 갖춘 4층 화강석 빌라."),
    ("mc-bld-kr-villa-B", 4, 7, "medium", "mc_villa", 2, 1, False, "한국 적벽돌 필로티 빌라 2호",
     "회색 평지붕 실외기와 도시가스 배관, 1층 필로티 주차·공동현관을 갖춘 4층 적벽돌 빌라."),
    ("mc-bld-kr-villa-C", 5, 7, "medium", "mc_villa", 2, 1, False, "한국 신축 투톤 도시형 빌라 3호",
     "태양광 패널 옥상과 화이트·차콜 투톤 외벽, 무인택배함·공동현관을 갖춘 신축 도시형 생활주택."),
    ("mc-bld-kr-dasedae-A", 4, 6, "small", "mc_house", 1, 1, False, "한국 적벽돌 반지하 다세대주택 1호",
     "노란 물탱크·장독대 옥상과 반지하 방범창·청록 철대문을 갖춘 2층 적벽돌 다세대주택."),
    ("mc-bld-kr-dasedae-B", 4, 6, "small", "mc_house", 2, 1, False, "한국 황토타일 다세대주택 2호",
     "옥상 이불 빨래건조대와 외벽 실외기 앵글, 스테인리스 대문을 갖춘 2층 타일 다세대주택."),
    ("mc-bld-kr-guardhouse", 3, 4, "small", None, 1, 1, False, "한국 아파트 단지 경비실",
     "슬래브 지붕 실외기와 3면 유리창·택배 상자 더미·라바콘이 놓인 단지 경비초소."),

    # W02: Oneroom, Officetel & Convenience Stores (6)
    ("mc-bld-kr-gosiwon-A", 4, 7, "medium", "mc_boarding_house", 1, 2, False, "한국 대학가 원룸텔·복사집 상가",
     "녹색 우레탄 옥상·파란 물탱크와 3~4층 원룸텔, 2층 복사·제본소 간판이 걸린 4층 건물."),
    ("mc-bld-kr-gosiwon-B", 4, 7, "medium", "mc_boarding_house", 2, 1, False, "한국 역세권 고시텔 상가빌딩",
     "옥탑 계단실 옥상과 노란 고시텔 전면·돌출간판이 걸린 4층 화강석 고시원 빌딩."),
    ("mc-bld-kr-officetel-A", 5, 9, "large", "mc_officetel", 2, 1, False, "한국 유리 커튼월 오피스텔 1호",
     "냉각탑·옥탑 기계실과 청회색 복층유리 커튼월, 1층 화강석 로비를 갖춘 6층 오피스텔."),
    ("mc-bld-kr-officetel-B", 5, 9, "large", "mc_officetel", 2, 1, False, "한국 주상복합 오피스텔 2호",
     "옥상 조경 화단·실외기실과 브론즈 루버 투톤 외벽, 1층 상가 어닝을 갖춘 6층 주상복합 오피스텔."),
    ("mc-bld-kr-conv-A", 4, 5, "small", "mc_konbini", 1, 2, False, "한국 동네 2층 편의점 상가 1호",
     "녹색 우레탄 옥상과 2층 살림집, 청록·주황 별빛편의 간판과 진열창이 밝은 1층 편의점 건물."),
    ("mc-bld-kr-conv-B", 5, 5, "small", "mc_konbini", 2, 1, False, "한국 코너형 24시 편의점 상가 2호",
     "회색 파라펫 옥상과 남색·노란 하루편의 간판, 행사 포스터·아이스크림 냉동고가 놓인 편의점 건물."),

    # W03: Korean Apartments 101~203동 (6)
    ("mc-bld-kr-apt-corridor-A", 6, 10, "large", "mc_old_apartment", 2, 2, False, "한국 복도식 판상형 아파트 101동",
     "녹색 방수 평지붕·옥탑과 민트색 외벽 101동 표기, 복도 난간·1층 경사로 현관을 갖춘 판상형 아파트."),
    ("mc-bld-kr-apt-corridor-B", 6, 10, "large", "mc_old_apartment", 2, 2, False, "한국 베란다 판상형 아파트 102동",
     "크림·테라코타 투톤 외벽 102동 표기와 새시 베란다 창·화분, 아치형 공동현관을 갖춘 판상형 아파트."),
    ("mc-bld-kr-apt-corridor-C", 6, 10, "large", "mc_old_apartment", 2, 2, False, "한국 태양광 판상형 아파트 103동",
     "옥상 태양광 발전판과 남청색 세로 띠 103동 표기, 캐노피 공동현관을 갖춘 판상형 아파트."),
    ("mc-bld-kr-apt-tower-A", 6, 12, "large", "mc_mansion", 2, 2, False, "한국 브랜드 타워형 아파트 201동",
     "옥상 경관 프레임과 차콜·실버블루 커튼월 201동 표기, 화강석 필로티 로비를 갖춘 고층 아파트."),
    ("mc-bld-kr-apt-tower-B", 6, 12, "large", "mc_mansion", 2, 2, False, "한국 옥상정원 타워형 아파트 202동",
     "목재 파고라 옥상정원과 청록 유리 수직 루버 202동 표기, 대리석 포치 현관을 갖춘 고층 아파트."),
    ("mc-bld-kr-apt-tower-C", 6, 12, "large", "mc_mansion", 2, 2, False, "한국 주동 타워형 아파트 203동",
     "태양광 조형 옥상과 아이보리·적갈색 포인트 203동 표기, 석재 열주 현관을 갖춘 고층 아파트."),

    # W04: 3F/5F Multi-Tenant Sangga & Rooftop Cafe (6)
    ("mc-bld-kr-sangga3-A", 5, 8, "medium", "mc_restaurant", 2, 1, False, "한국 3층 태권도·한의원·백반 상가",
     "파란 물탱크 옥상과 3층 태권도·2층 한의원·1층 백반식당 가로·돌출간판이 걸린 근린상가."),
    ("mc-bld-kr-sangga3-B", 5, 8, "medium", "mc_bunsik", 2, 1, False, "한국 3층 옥탑방·피아노·국수 상가주택",
     "고추 말리는 옥탑방 옥상과 3층 살림집·2층 피아노교습소·1층 반찬국수집이 어우러진 적벽돌 상가주택."),
    ("mc-bld-kr-sangga3-C", 5, 8, "medium", "mc_kbbq", 2, 1, False, "한국 3층 당구장·치과·숯불갈비 상가",
     "원형 함석 배기덕트가 솟은 화강석 외벽에 3층 당구장·2층 치과·1층 숯불갈비 간판이 달린 상가."),
    ("mc-bld-kr-sangga5-A", 6, 10, "large", "mc_clinic", 2, 2, False, "한국 5층 헬스·독서실·내과·약국 빌딩",
     "옥상 냉각탑·통신주와 헬스장·독서실·내과의원·손칼국수·약국 간판이 층층이 걸린 5층 복합상가."),
    ("mc-bld-kr-sangga5-B", 6, 10, "large", "mc_bakery_cafe", 2, 2, False, "한국 5층 코노·학원·피부과·제과점 빌딩",
     "쌍둥이 파란 물탱크 옥상과 코인노래방·수학학원·피부과·한우갈비·제과점 간판이 걸린 5층 상가빌딩."),
    ("mc-bld-kr-cafe", 4, 6, "small", "mc_cafe_lounge", 1, 2, False, "한국 루프탑 테라스 로스터리 카페",
     "파라솔·전구줄 목재 루프탑 테라스와 2층 아치창, 1층 봄날커피 어닝·원목 유리문 카페 건물."),

    # W05: Hanok Cafe, Dry Cleaner (roof:empty!) & Neighborhood Shops (6)
    ("mc-bld-kr-hanokcafe", 5, 6, "small", "mc_tea_room", 2, 1, False, "한국 개량 한옥 기와 디저트 다방",
     "전통 일자 기와지붕·서까래와 창살 정자창, 달빛다방 현판과 원목 미닫이문을 갖춘 개량 한옥 카페."),
    ("mc-bld-kr-laundry", 4, 6, "small", "mc_laundry", 1, 2, True, "한국 2층 동네 세탁·수선 상가",
     "옥상 기물을 얹을 수 있는 평탄한 녹색 방수 옥상과 1층 다림질 옷걸이 창·세탁수선 간판 상가."),
    ("mc-bld-kr-realty", 4, 6, "small", "mc_realty", 1, 2, False, "한국 2층 공인중개사·세무사 상가",
     "노란 물탱크 옥상과 2층 세무사, 1층 노란 공인중개사 간판과 매물 시세표가 붙은 부동산 상가."),
    ("mc-bld-kr-lotto", 4, 5, "small", "mc_konbini", 1, 2, False, "한국 단층 명당 복권방 상가",
     "네잎클로버 로고와 1등 당첨 안내문, 남색·황금색 명당복권방 간판이 달린 단층 복권 판매점."),
    ("mc-bld-kr-stationery", 4, 6, "small", "mc_stationery", 1, 2, False, "한국 학교앞 2층 문구·완구점 상가",
     "녹색 우레탄 옥상과 주황·노란 새싹문구 간판, 캡슐 뽑기 기계·미니 오락기가 놓인 학교 앞 문구점."),
    ("mc-bld-kr-florist", 4, 6, "small", "mc_florist", 1, 2, False, "한국 2층 온실 화원·꽃집 상가",
     "옥상 유리 온실과 2층 아치 화분창, 세이지그린 향기화원 어닝과 생화 화분 진열대 꽃집."),

    # W06: Traditional Market & Specialty Shops (6)
    ("mc-bld-kr-fruit", 4, 5, "small", "mc_supermarket", 2, 1, False, "한국 동네 청과물·과일 가게",
     "초록 줄무늬 차양과 싱싱청과 간판 아래 사과·귤·수박 경사 진열대가 펼쳐진 과일 가게."),
    ("mc-bld-kr-butcher", 4, 5, "small", "mc_supermarket", 1, 1, False, "한국 정육점·식육식당 상가",
     "옥상 냉동 실외기와 진홍색 한우정육점 간판, 한우 부위별 냉장 쇼케이스를 갖춘 정육점."),
    ("mc-bld-kr-ricecake", 4, 5, "small", "mc_bakery_cafe", 2, 1, False, "한국 전통 시루 방앗간·떡집",
     "증기 연통 옥상과 복담은떡집 나무 간판, 김 오르는 찜시루·오색 떡 진열창을 갖춘 동네 떡집."),
    ("mc-bld-kr-hardware", 4, 6, "small", "mc_clothing", 1, 2, False, "한국 2층 만물 철물·건재상",
     "옥상 파란 물탱크·배관 자재와 코발트색 만물철물 간판, 호스·페인트통·사다리가 진열된 철물점."),
    ("mc-bld-kr-market", 6, 7, "medium", "mc_supermarket", 2, 2, False, "한국 아케이드 인정전통시장 입구동",
     "반원형 폴리카보네이트 아케이드 지붕과 인정전통시장 현판, 건어물·반찬 노점이 마주 선 시장 입구동."),
    ("mc-bld-kr-cobbler", 3, 4, "small", None, 1, 1, False, "한국 보도 구두수선·열쇠 가판부스",
     "골강판 지붕과 구두수선 간판, 열쇠고리·구두약 진열창과 손님 스툴이 놓인 거리 수선 부스."),

    # W07: Bank, Clinic, Jumin Center, Post Office, Police Box & Restroom (6)
    ("mc-bld-kr-bank", 6, 8, "medium", "mc_bank_hall", 2, 2, False, "한국 시중 한솔은행 지점 빌딩",
     "옥상 채광창·공조기와 청색 한솔은행 간판, 1층 현금자동입출금기 코너·자동문을 갖춘 3층 은행 지점."),
    ("mc-bld-kr-clinic", 5, 7, "medium", "mc_clinic", 2, 1, False, "한국 3층 소아과·내과의원 빌딩",
     "녹색 방수 옥상과 녹십자 소아과·내과의원 간판, 화단과 유리 자동문을 갖춘 동네 의원 빌딩."),
    ("mc-bld-kr-jumin", 6, 8, "medium", "mc_ward_office", 2, 2, False, "한국 동 행정복지센터 청사",
     "태양광 패널·태극기 게양대 옥상과 행정복지센터 간판, 주황 무인민원발급기·점자블록 현관을 갖춘 청사."),
    ("mc-bld-kr-post", 5, 7, "medium", "mc_post_office", 2, 1, False, "한국 버들우체국 청사",
     "통신 철탑 옥상과 제비 마크 주홍색 버들우체국 간판, 빨간 우체통이 서 있는 3층 우체국 건물."),
    ("mc-bld-kr-policebox", 5, 6, "small", "mc_police", 2, 1, False, "한국 경찰 버들지구대 청사",
     "적청 경광등·무선 안테나 옥상과 참수리 마크 남색·노란 띠 버들지구대 간판이 걸린 2층 치안센터."),
    ("mc-bld-kr-toilet", 4, 4, "small", None, 1, 2, False, "한국 공원 목재루버 공중화장실",
     "징크 평지붕 채광창과 적벽돌 남녀 안내 표지, 중앙 원목 루버 가림벽을 갖춘 현대식 공중화장실."),

    # W08: Church, Bathhouse, Gas Station, Library, Gucheong & Ticket Booth (6)
    ("mc-bld-kr-church", 5, 9, "large", "mc_auditorium", 2, 1, False, "한국 적벽돌 첨탑 늘푸른교회",
     "붉은 십자가 철골 첨탑과 스테인드글라스 아치창, 석재 계단과 참나무 양개문을 갖춘 적벽돌 교회."),
    ("mc-bld-kr-bathhouse", 5, 8, "medium", "mc_jjimjilbang", 2, 1, False, "한국 온천 굴뚝 대중목욕탕",
     "붉은 벽돌 원통 목욕탕 굴뚝과 파란 물탱크 옥상, 유리블록 창과 대중목욕탕 간판이 달린 목욕탕 건물."),
    ("mc-bld-kr-gas", 6, 6, "medium", "mc_gas_station", 2, 2, False, "한국 셀프 알뜰주유소 캐노피동",
     "남색·노란 대형 주유 캐노피 아래 복식 주유기 2기 아일랜드와 뒤편 사무실·세차동을 갖춘 주유소."),
    ("mc-bld-kr-library", 6, 8, "large", "mc_library", 2, 2, False, "한국 구립도서관 문화청사",
     "옥상 아트리움 천창·정원과 테라코타 벽돌 열람실 통창, 도서반납함·구립도서관 현판을 갖춘 도서관."),
    ("mc-bld-kr-gucheong", 7, 9, "large", "mc_city_hall", 3, 1, False, "한국 버들구청 종합행정청사",
     "태양광 패널·국기 게양대 옥상과 화강석·청색 유리 커튼월 5층 외벽, 중앙 현관 포치를 갖춘 구청 청사."),
    ("mc-bld-kr-ticket", 3, 4, "small", "mc_station", 1, 1, False, "한국 시외버스·관광 매표소 부스",
     "곡면 금속 지붕과 노란 매표소 간판, 시간표 안내판·창구 선반을 갖춘 매표 부스."),

    # W09: General/Univ Hospital, Hypermarket, Cinema, Elementary School & Factory (6)
    ("mc-bld-kr-hospital", 6, 10, "large", "mc_hospital", 2, 2, False, "한국 헬리패드 버들종합병원",
     "노란 원형 응급 헬리패드 옥상과 민트·화이트 6층 병동 외벽, 1층 응급실 캐노피 현관을 갖춘 종합병원."),
    ("mc-bld-kr-univhospital", 7, 10, "xlarge", "mc_hospital", 3, 1, False, "한국 치유정원 대한대학병원 본관",
     "계단식 옥상 치유정원·공조실과 중앙 유리 아트리움·석재 열주 로비를 갖춘 대형 대학병원 본관."),
    ("mc-bld-kr-mart", 7, 8, "large", "mc_supermarket", 3, 1, False, "한국 옥상주차장 한아름 대형마트",
     "차량 3대가 주차된 옥상 자주식 주차장과 특가·신선·세일 세로 현수막, 쇼핑카트 보관소를 갖춘 대형마트."),
    ("mc-bld-kr-cinema", 6, 9, "large", "mc_cinema", 2, 2, False, "한국 멀티플렉스 별빛시네마 극장",
     "영사실 공조 옥상과 대형 영화 포스터 라이트박스 3면, 전구 마키 간판·팝콘 매점을 갖춘 영화관."),
    ("mc-bld-kr-elementary", 7, 7, "large", "mc_elementary", 3, 1, False, "한국 시계탑 버들초등학교 교사동",
     "노란 물탱크·녹색 방수 옥상과 원형 시계 박공, 적벽돌·크림색 4층 교실 창·태극기 현관을 갖춘 초등학교."),
    ("mc-bld-kr-factory", 6, 6, "medium", "mc_factory", 3, 1, False, "한국 도심형 성실정밀 제조공장",
     "무동력 흡출기 3기가 도는 청회색 골강판 지붕과 2층 사무창, 1층 대형 셔터·출입문을 갖춘 공장동."),

    # W10: Subway Concourse, Bus Terminal, Dept Store, High-Speed Rail, University & Skyscraper (6)
    ("mc-bld-kr-subway", 6, 7, "large", "mc_station", 2, 2, False, "한국 광역전철 버들역 지상역사",
     "곡면 유리 트러스 지붕과 남색 버들역 현판·노선도 안내판, 중앙 광장 출입문을 갖춘 전철 지상역사."),
    ("mc-bld-kr-terminal", 7, 7, "large", "mc_bus_terminal", 3, 1, False, "한국 종합 고속·시외버스터미널",
     "수평 알루미늄 루버 대형 캐노피와 남색·황색 버스터미널 간판, 출발 전광판 대합실 현관을 갖춘 터미널."),
    ("mc-bld-kr-dept", 7, 10, "xlarge", "mc_department_store", 3, 1, False, "한국 명품관 한빛백화점 본점",
     "구리 돔·옥상정원과 고전주의 시계 박공, 황금빛 차양·대리석 쇼윈도 중앙 회전문을 갖춘 백화점 본점."),
    ("mc-bld-kr-ktx", 8, 8, "xlarge", "mc_station", 3, 2, False, "한국 고속철도역 선상역사",
     "유선형 은빛 스페이스프레임 유리 아치 대지붕과 고속열차 엠블럼 고속철도역 현판을 갖춘 대형 철도역사."),
    ("mc-bld-kr-univ", 7, 9, "xlarge", "mc_university", 3, 1, False, "한국 화강석 시계탑 한울대학교 본관",
     "고딕 흉벽 중앙 시계탑과 담쟁이 덩굴이 오른 화강석 아치창, 참나무 대문을 갖춘 대학교 본관."),
    ("mc-bld-kr-tower", 6, 13, "landmark", "mc_office", 2, 2, False, "한국 헬리패드 마천루 한강타워",
     "다이아그리드 크라운·헬리패드와 항공장애등 첨탑, 스카이로비 정원층을 갖춘 초고층 랜드마크 오피스 타워."),
]


def main() -> None:
    assert len(PHASE1_BUILDINGS) == 60, len(PHASE1_BUILDINGS)
    seen_ids = set()
    seen_names = set()
    items = []
    redrawn_provenance: dict[str, tuple[str, str]] = {
        "mc-bld-kr-sangga3-A": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "적벽돌·화강석 멀리언 외벽과 절제된 3층 태권도·2층 한의원·1층 백반식당 간판, 따뜻한 1층 식당 진열창을 갖춘 근린상가.",
        ),
        "mc-bld-kr-officetel-A": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "은은한 하늘 반사광 복층유리 커튼월과 알루미늄 멀리언, 옥상 공조 설비·1층 화강석 로비를 갖춘 오피스텔.",
        ),
        "mc-bld-kr-laundry": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "평탄한 방수 파라펫 옥상과 적벽돌 2층 살림집, 청색 어닝 세탁·수선 간판과 셔츠 진열창이 밝은 상가.",
        ),
        "mc-bld-kr-guardhouse": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "슬레이트 처마 지붕과 코너 유리초소 창, 단정한 경비 명패와 택배 상자·안전고깔이 놓인 단지 경비실.",
        ),
        "mc-bld-kr-toilet": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "징크 채광 지붕과 따뜻한 삼나무 수직 루버 가림벽, 중앙 세면대와 절제된 남녀 픽토그램을 갖춘 공원 화장실.",
        ),
        "mc-bld-kr-lotto": (
            "scripts/content/ogv2-urban-std/w01_redraw_blds.py",
            "파라펫 평지붕 실외기와 네잎클로버 남색·금색 복권 간판, 밝은 추첨 안내 진열창을 갖춘 단층 복권 판매점.",
        ),
    }

    for bid, w, h, tier, prog, ddx, dw, roof_empty, ko, desc in PHASE1_BUILDINGS:
        assert bid not in seen_ids, f"dup id {bid}"
        assert ko not in seen_names, f"dup ko {ko}"
        seen_ids.add(bid)
        seen_names.add(ko)
        raw_type = bid[len("mc-bld-kr-"):]
        if raw_type.endswith(("-A", "-B", "-C")):
            raw_type = raw_type[:-2]
        tags = ["country:kr", f"tier:{tier}", f"kr-{raw_type}", "한국", "건물"]
        if prog:
            tags.append(f"program:{prog}")
        if roof_empty:
            tags.append("roof:empty")
        block = [[x, y] for y in range(1, h) for x in range(w)]
        override = redrawn_provenance.get(bid)
        eff_desc = override[1] if override else desc
        item_entry = {
            "id": bid,
            "name": ko,
            "type": "building",
            "w": w,
            "h": h,
            "block": block,
            "tags": tags,
            "words": [ko, f"kr-{raw_type}"],
            "description": eff_desc,
            "rule": "도로·골목 북쪽 변에 배치(남쪽 출입구)",
        }
        if override:
            item_entry["generatorScript"] = override[0]
        items.append(item_entry)

    spec = {
        "packId": "ogv2-phase1-kr-blds",
        "title": "한국 도시 건물 1차 60종 (주거·상가·공공·랜드마크)",
        "summary": "Carbon Medium 1-pass 3/4 Korean residential, sangga, market, civic & landmark buildings (60 sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {SPEC_PATH} ({len(items)} items)")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "24"],
        cwd=ROOT,
        check=True,
    )


if __name__ == "__main__":
    main()
