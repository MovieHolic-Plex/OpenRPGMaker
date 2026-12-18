#!/usr/bin/env python3
"""All-Worlds Canonical Type C Orthographic 3/4 Vehicle Baker & Retirement Tool.

Bakes ALL 86 verified Type C Orthographic 3/4 vehicle variants across ALL 19 worlds
(+ modern_city's 191 already remade in PR #5951 = 20/20 vehicle-bearing worlds 100% Type C!),
applies object-gate owner-waive (`bundle,shared` only), retires the 9 remaining unretired
Tier-1 perspective-broken vehicles, and preserves `prior_tiles_changed == 0`.

Usage:
  python3 scripts/content/bake_all_type_c_vehicles.py verify
  python3 scripts/content/bake_all_type_c_vehicles.py manifest
  python3 scripts/content/bake_all_type_c_vehicles.py bake
  python3 scripts/content/bake_all_type_c_vehicles.py retire
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

import object_gate as OG  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

T = 16
VEH_DIR = ROOT / "tiledata" / "vehicles-type-c"
MANIFEST_PATH = VEH_DIR / "waiver-manifest.json"
WAIVER_BATCH_ID = "owner-vehicles-type-c-all-worlds-2026-12-14"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

# world -> (stem, png_rel, short, themes_ko)
WORLD_META: dict[str, tuple[str, str, str, list[str]]] = {
    "beodeul_city": ("beodeulCity", "public/assets/beodeul-city/beodeul-city-chipset.png", "bd", ["버들항", "중세 장터", "마차"]),
    "cyberpunk_city": ("cyberpunkCity", "public/assets/cyberpunk-city/cyberpunk-city-chipset.png", "cp", ["사이버펑크", "네온 거리", "차량"]),
    "desert_east": ("desertEast", "public/assets/desert-east/desert-east-chipset.png", "de", ["사막·동양", "실크로드", "대상 마차"]),
    "farm_valley": ("farmValley", "public/assets/farm-valley/farm-valley-chipset.png", "fm", ["농장·목장", "시골길", "농기계"]),
    "gothic_manor": ("gothicManor", "public/assets/gothic-manor/gothic-manor-chipset.png", "gm", ["고딕 저택", "빅토리아", "마차"]),
    "hunter_gate": ("hunterGate", "public/assets/hunter-gate/hunter-gate-chipset.png", "hg", ["헌터 게이트", "레이드", "전술 차량"]),
    "jp_city": ("jpCity", "public/assets/jp-city/jp-city-chipset.png", "jp", ["일본 도시", "도쿄 거리", "차량"]),
    "modern_campus": ("modernCampus", "public/assets/modern-campus/modern-campus-chipset.png", "mc", ["현대 캠퍼스", "대학가", "셔틀"]),
    "murim_wuxia": ("murimWuxia", "public/assets/murim-wuxia/murim-wuxia-chipset.png", "mu", ["무림 강호", "표국", "마차·가마"]),
    "occult_zombie": ("occultZombie", "public/assets/occult-zombie/occult-zombie-chipset.png", "oz", ["K-오컬트", "격리 구역", "차량"]),
    "pirate_isles": ("pirateIsles", "public/assets/pirate-isles/pirate-isles-chipset.png", "pi", ["해적 군도", "항구", "보트·수레"]),
    "prehistoric": ("prehistoric", "public/assets/prehistoric/prehistoric-chipset.png", "ph", ["선사 시대", "부족", "썰매·카누"]),
    "sengoku_edo": ("sengokuEdo", "public/assets/sengoku-edo/sengoku-edo-chipset.png", "se", ["전국·에도", "성하마을", "수레·가마"]),
    "sf_station": ("sfStation", "public/assets/sf-station/sf-station-chipset.png", "sf", ["SF 정거장", "우주 기지", "로버·셔틀"]),
    "sky_island": ("skyIsland", "public/assets/sky-island/sky-island-chipset.png", "si", ["하늘섬", "부유 항구", "비공정·스키프"]),
    "snow_north": ("snowNorth", "public/assets/snow-north/snow-north-chipset.png", "sn", ["북방 설원", "탐험대", "썰매"]),
    "steampunk_city": ("steampunkCity", "public/assets/steampunk-city/steampunk-city-chipset.png", "sp", ["스팀펑크", "증기 도시", "증기 마차·트램"]),
    "wasteland_ruins": ("wastelandRuins", "public/assets/wasteland-ruins/wasteland-ruins-chipset.png", "wl", ["폐허·황무지", "컨보이", "장갑 차량"]),
    "wizarding_world": ("wizardingWorld", "public/assets/wizarding-world/wizarding-world-chipset.png", "wz", ["마법 학교", "마법 거리", "마법 마차"]),
}

# Descriptive Korean labels & extra tags per vehicle ID
VEHICLE_LABELS: dict[str, tuple[str, list[str]]] = {
    # beodeul_city (3)
    "bd-veh-market-wagon-a": ("버들항 목조 건초·화물 짐마차 A(3/4 Type C)", ["wagon", "cart", "medieval", "cargo"]),
    "bd-veh-market-wagon-b": ("버들항 천막 덮개 상인 마차 B(3/4 Type C)", ["wagon", "merchant", "canopy", "medieval"]),
    "bd-veh-market-wagon-c": ("버들항 오크통·작물 장터 짐수레 C(3/4 Type C)", ["wagon", "barrel", "market", "medieval"]),
    # cyberpunk_city (5)
    "cp-veh-cyber-taxi-a": ("사이버펑크 네온 옐로 캡 택시 A(3/4 Type C)", ["taxi", "cyberpunk", "car", "neon"]),
    "cp-veh-cyber-taxi-b": ("사이버펑크 시안·마젠타 심야 택시 B(3/4 Type C)", ["taxi", "cyberpunk", "car", "neon"]),
    "cp-veh-cyber-taxi-c": ("사이버펑크 메가코프 블랙 캡 택시 C(3/4 Type C)", ["taxi", "cyberpunk", "car", "corp"]),
    "cp-veh-corp-apc-a": ("사이버펑크 메가코프 전술 장갑차 APC A(3/4 Type C)", ["apc", "armored", "cyberpunk", "tactical"]),
    "cp-veh-corp-apc-b": ("사이버펑크 트라우마 응급 장갑 밴 B(3/4 Type C)", ["apc", "ambulance", "trauma", "cyberpunk"]),
    # desert_east (4)
    "de-veh-caravan-wagon-a": ("사막 실크로드 진홍 비단 천막 대상 마차(3/4 Type C)", ["caravan", "wagon", "desert", "silk"]),
    "de-veh-caravan-wagon-b": ("사막 오아시스 청록 왕실 보물 마차(3/4 Type C)", ["caravan", "wagon", "royal", "desert"]),
    "de-veh-spice-cart-a": ("사막 바자르 오색 향신료 목조 손수레(3/4 Type C)", ["cart", "spice", "bazaar", "desert"]),
    "de-veh-spice-cart-b": ("사막 오아시스 도자기 물항아리 운반 수레(3/4 Type C)", ["cart", "amphora", "water", "desert"]),
    # farm_valley (5)
    "fm-veh-tractor-a": ("농장 레드 디젤 트랙터(3/4 Type C)", ["tractor", "farm", "agriculture"]),
    "fm-veh-tractor-b": ("농장 포레스트 그린 목장 트랙터(3/4 Type C)", ["tractor", "farm", "green"]),
    "fm-veh-hay-wagon-a": ("농장 황금 건초 더미 목조 마차(3/4 Type C)", ["wagon", "hay", "farm"]),
    "fm-veh-hay-wagon-b": ("농장 캔버스 덮개 농산물 수송 마차(3/4 Type C)", ["wagon", "canopy", "farm"]),
    "fm-veh-hay-wagon-c": ("농장 사과·우유통 수확 짐수레(3/4 Type C)", ["wagon", "harvest", "farm"]),
    # gothic_manor (4)
    "gm-veh-black-hearse-a": ("고딕 빅토리아 흑요석 유리 영구 마차(3/4 Type C)", ["hearse", "carriage", "gothic", "victorian"]),
    "gm-veh-black-hearse-b": ("고딕 은세공 장막 미드나잇 영구 마차(3/4 Type C)", ["hearse", "carriage", "silver", "gothic"]),
    "gm-veh-noble-coach-a": ("고딕 진홍 귀족 브루엄 마차(3/4 Type C)", ["coach", "carriage", "crimson", "gothic"]),
    "gm-veh-noble-coach-b": ("고딕 슬레이트 저택 가문 마차(3/4 Type C)", ["coach", "carriage", "estate", "gothic"]),
    # hunter_gate (4)
    "hg-veh-guild-supercar-a": ("헌터 길드 마나 터보 슈퍼카 A(3/4 Type C)", ["supercar", "car", "hunter", "guild"]),
    "hg-veh-guild-supercar-b": ("헌터 협회 실버 전술 요격 쿠페 B(3/4 Type C)", ["supercar", "car", "hunter", "association"]),
    "hg-veh-raid-truck-a": ("헌터 게이트 레이드 장비 수송 트럭 A(3/4 Type C)", ["truck", "raid", "hunter", "tactical"]),
    "hg-veh-raid-truck-b": ("헌터 게이트 마나 응급 구급 트럭 B(3/4 Type C)", ["truck", "ambulance", "hunter", "medical"]),
    # jp_city (17)
    "jp-veh-keitora-a": ("일본 화이트 케이토라 경트럭 화물 적재(3/4 Type C)", ["keitora", "truck", "japan", "cargo"]),
    "jp-veh-keitora-b": ("일본 케이토라 파란 방수포 화물 경트럭(3/4 Type C)", ["keitora", "truck", "japan", "tarp"]),
    "jp-veh-keitora-c": ("일본 케이토라 농산물 채소 상자 경트럭(3/4 Type C)", ["keitora", "truck", "japan", "farm"]),
    "jp-veh-taxi-jp-a": ("도쿄 옐로 크라운 컴포트 택시(3/4 Type C)", ["taxi", "sedan", "tokyo", "japan"]),
    "jp-veh-taxi-jp-b": ("도쿄 에메랄드 그린 개인 택시(3/4 Type C)", ["taxi", "sedan", "tokyo", "japan"]),
    "jp-veh-taxi-jp-c": ("도쿄 블랙 크라운 쿠로타쿠 모범 택시(3/4 Type C)", ["taxi", "sedan", "black", "japan"]),
    "jp-veh-police-jp-a": ("일본 경시청 흑백 파토카 순찰차(3/4 Type C)", ["police", "patrol", "car", "japan"]),
    "jp-veh-police-jp-b": ("일본 경시청 경광등 승강형 순찰차(3/4 Type C)", ["police", "patrol", "car", "japan"]),
    "jp-veh-bus-jp-a": ("일본 도에이 시내버스 그린·화이트(3/4 Type C)", ["bus", "transit", "tokyo", "japan"]),
    "jp-veh-bus-jp-b": ("일본 쇼와 레트로 크림·레드 노선버스(3/4 Type C)", ["bus", "retro", "transit", "japan"]),
    "jp-veh-bus-jp-c": ("일본 지방 미니 순환버스 블루·화이트(3/4 Type C)", ["bus", "transit", "japan"]),
    "jp-veh-train-jp-g": ("도쿄 야마노테선 연두 띠 통근 전동차(3/4 Type C)", ["train", "rail", "yamanote", "japan"]),
    "jp-veh-train-jp-y": ("도쿄 주오·소부선 옐로 띠 통근 전동차(3/4 Type C)", ["train", "rail", "sobu", "japan"]),
    "jp-veh-train-jp-b": ("도쿄 게이힌도호쿠선 스카이블루 전동차(3/4 Type C)", ["train", "rail", "keihin", "japan"]),
    "jp-veh-mamachari-jp-sora": ("일본 하늘색 앞바구니 마마차리 자전거(3/4 Type C)", ["bicycle", "mamachari", "japan"]),
    "jp-veh-mamachari-jp-midori": ("일본 민트그린 마마차리 자전거(3/4 Type C)", ["bicycle", "mamachari", "japan"]),
    "jp-veh-mamachari-jp-aka": ("일본 레드 마마차리 생활 자전거(3/4 Type C)", ["bicycle", "mamachari", "japan"]),
    # modern_campus (4)
    "mc-veh-campus-bus-a": ("대학교 네이비·골드 전기 캠퍼스 셔틀버스(3/4 Type C)", ["bus", "shuttle", "campus", "university"]),
    "mc-veh-campus-bus-b": ("대학교 크림슨 축제·운동부 전세버스(3/4 Type C)", ["bus", "festival", "campus", "university"]),
    "mc-veh-patrol-cart-a": ("캠퍼스 보안대 전기 순찰 카트(3/4 Type C)", ["cart", "patrol", "security", "campus"]),
    "mc-veh-patrol-cart-b": ("캠퍼스 시설관리 녹색 전기 작업 카트(3/4 Type C)", ["cart", "maintenance", "campus"]),
    # murim_wuxia (4)
    "mu-veh-escort-wagon-a": ("무림 표국 표기 꽂힌 철갑 호송 마차(3/4 Type C)", ["wagon", "escort", "murim", "wuxia"]),
    "mu-veh-escort-wagon-b": ("무림 강호 소흥주 술독·병기 보급 수레(3/4 Type C)", ["wagon", "wine", "cargo", "murim"]),
    "mu-veh-sect-carriage-a": ("무림 문파 청옥 기와 지붕 귀족 마차(3/4 Type C)", ["carriage", "sect", "noble", "murim"]),
    "mu-veh-sect-carriage-b": ("무림 비취 비단 장식 귀족 가마(3/4 Type C)", ["palanquin", "sedan-chair", "murim"]),
    # occult_zombie (4)
    "oz-veh-burned-taxi-a": ("격리 구역 그을린 폐허 택시 잔해(3/4 Type C)", ["taxi", "wreck", "occult", "zombie"]),
    "oz-veh-burned-taxi-b": ("격리 구역 방치된 순찰차 잔해(3/4 Type C)", ["police", "wreck", "occult", "zombie"]),
    "oz-veh-decon-truck-a": ("격리 구역 군용 제독·방역 트럭(3/4 Type C)", ["truck", "military", "decon", "occult"]),
    "oz-veh-decon-truck-b": ("격리 구역 비상 의료 구급 밴(3/4 Type C)", ["ambulance", "van", "medical", "occult"]),
    # pirate_isles (4)
    "pi-veh-corsair-boat-a": ("해적 항구 정박 진홍 띠 코르세어 보트(3/4 Type C)", ["boat", "sloop", "pirate", "dock"]),
    "pi-veh-corsair-boat-b": ("해적 밀수 보물상자·럼주통 롱보트(3/4 Type C)", ["boat", "longboat", "smuggler", "pirate"]),
    "pi-veh-rum-dray-a": ("포트 로열 오크 럼주통 부두 화물 수레(3/4 Type C)", ["cart", "dray", "rum", "pirate"]),
    "pi-veh-rum-dray-b": ("해적 병참 황동 대포·포탄 약탈 수레(3/4 Type C)", ["cart", "cannon", "treasure", "pirate"]),
    # prehistoric (2)
    "ph-veh-bone-travois-a": ("선사 시대 매머드 뼈·가죽 사냥 트라부아 썰매(3/4 Type C)", ["travois", "sled", "prehistoric", "bone"]),
    "ph-veh-bone-travois-b": ("선사 시대 통나무 조각 카누·물고기 통발(3/4 Type C)", ["canoe", "raft", "prehistoric", "boat"]),
    # sengoku_edo (4)
    "se-veh-daimyo-coach-a": ("에도 귀족 옻칠 금박 우차 고쇼구루마(3/4 Type C)", ["oxcart", "coach", "edo", "sengoku"]),
    "se-veh-daimyo-coach-b": ("전국 다이묘 가문 문장 옻칠 노리모노 가마(3/4 Type C)", ["palanquin", "norimono", "edo", "sengoku"]),
    "se-veh-daihachi-cart-a": ("에도 사케통·쌀가마니 적재 다이하치구루마 수레(3/4 Type C)", ["cart", "daihachi", "sake", "edo"]),
    "se-veh-daihachi-cart-b": ("에도 운하 목재·어물 적재 다카세부네 화물선(3/4 Type C)", ["boat", "skiff", "canal", "edo"]),
    # sf_station (4)
    "sf-veh-shuttle-pod-a": ("SF 우주정거장 경량 물류 포드 트럭(3/4 Type C)", ["pod", "truck", "sf", "cargo"]),
    "sf-veh-shuttle-pod-b": ("SF 우주정거장 승무원 이동 셔틀 포드(3/4 Type C)", ["shuttle", "pod", "sf", "transit"]),
    "sf-veh-cargo-rover-a": ("SF 6륜 궤도 탐사·화물 로버 A(3/4 Type C)", ["rover", "cargo", "sf", "6x6"]),
    "sf-veh-cargo-rover-b": ("SF 중장비 채굴·보급 로버 B(3/4 Type C)", ["rover", "heavy", "sf", "mining"]),
    # sky_island (4)
    "si-veh-cloud-skiff-a": ("하늘섬 에테르 코어 구름 스키프 쾌속정(3/4 Type C)", ["skiff", "airship", "sky-island", "aether"]),
    "si-veh-cloud-skiff-b": ("하늘섬 보급 화물선 쿠리어 스키프(3/4 Type C)", ["skiff", "cargo", "sky-island"]),
    "si-veh-sky-dirigible-a": ("하늘섬 아이보리·아주르 여객 비행선(3/4 Type C)", ["dirigible", "airship", "balloon", "sky-island"]),
    "si-veh-sky-dirigible-b": ("하늘섬 진홍·황동 원정 코르벳 비행선(3/4 Type C)", ["dirigible", "corvette", "airship", "sky-island"]),
    # snow_north (4)
    "sn-veh-dog-sled-a": ("북방 설원 탐험대 모피 보급 개썰매(3/4 Type C)", ["sled", "dog-sled", "snow", "nordic"]),
    "sn-veh-dog-sled-b": ("북방 빙원 방수포 정찰 개썰매(3/4 Type C)", ["sled", "scout", "snow", "nordic"]),
    "sn-veh-reindeer-sleigh-a": ("북방 귀족 진홍·금박 순록 썰매(3/4 Type C)", ["sleigh", "reindeer", "snow", "nordic"]),
    "sn-veh-reindeer-sleigh-b": ("바이킹 룬 문자 오크통 상인 빙상 썰매(3/4 Type C)", ["sledge", "viking", "cargo", "snow"]),
    # steampunk_city (4)
    "sp-veh-steam-carriage-a": ("스팀펑크 황동 보일러 증기 마차 A(3/4 Type C)", ["steam-carriage", "carriage", "steampunk", "brass"]),
    "sp-veh-steam-carriage-b": ("스팀펑크 빅토리아 귀족 증기 캡 B(3/4 Type C)", ["steam-carriage", "cab", "steampunk"]),
    "sp-veh-steam-tram-a": ("스팀펑크 황동·진홍 시내 증기 트램 A(3/4 Type C)", ["tram", "steam-tram", "steampunk", "transit"]),
    "sp-veh-steam-tram-b": ("스팀펑크 2층형 증기 옴니버스 트램 B(3/4 Type C)", ["tram", "omnibus", "steampunk", "transit"]),
    # wasteland_ruins (4)
    "wl-veh-armored-buggy-a": ("황무지 철망 장갑 개조 사막 버기카(3/4 Type C)", ["buggy", "armored", "wasteland"]),
    "wl-veh-armored-buggy-b": ("황무지 스크랩 레이더 전투 인터셉터(3/4 Type C)", ["buggy", "interceptor", "wasteland"]),
    "wl-veh-fuel-tanker-a": ("황무지 컨보이 장갑 연료 탱커 리그(3/4 Type C)", ["tanker", "truck", "rig", "wasteland"]),
    "wl-veh-fuel-tanker-b": ("황무지 중장갑 화물 수송 리그 트럭(3/4 Type C)", ["truck", "rig", "armored", "wasteland"]),
    # wizarding_world (2)
    "wz-veh-magic-coach-a": ("마법학교 미드나잇 별·초승달 마법 마차(3/4 Type C)", ["carriage", "magic", "wizarding", "coach"]),
    "wz-veh-magic-coach-b": ("마법세계 진홍·금박 부엉이 특급 마차(3/4 Type C)", ["carriage", "express", "wizarding", "coach"]),
}

# Remaining 9 unretired Tier-1 perspective-broken vehicle IDs across all worlds
RETIRE_MAP: dict[str, dict[str, str]] = {
    "beodeul_city": {
        "bd-pick-walled-market-wagon": "bd-veh-market-wagon-a",
    },
    "gothic_manor": {
        "gm-w12-hearse-carriage": "gm-veh-black-hearse-a",
    },
    "jp_city": {
        "jp-c-car-black": "jp-veh-taxi-jp-c",
        "jp-c-car-silver": "jp-veh-keitora-a",
        "jp-c-car-white": "jp-veh-keitora-b",
    },
    "wasteland_ruins": {
        "wl-ogv2-armored-buggy": "wl-veh-armored-buggy-a",
        "wl-w12-armored-rig-truck": "wl-veh-fuel-tanker-b",
        "wl-w12-wrecked-sedan": "wl-veh-armored-buggy-b",
    },
    "wizarding_world": {
        "wz-v2-prop-thestral-carriage": "wz-veh-magic-coach-a",
    },
}


def load_entries() -> list[dict[str, Any]]:
    raw = json.loads((VEH_DIR / "manifest.json").read_text(encoding="utf-8"))
    out = []
    for it in raw:
        w = it["world"]
        oid = it["id"]
        fp = VEH_DIR / w / f"{oid}.png"
        out.append({**it, "png": fp})
    return out


def verify_all() -> None:
    entries = load_entries()
    pal_cache: dict[str, Any] = {}
    fails = []
    for it in entries:
        pname = it["palette"]
        if pname not in pal_cache:
            pal_cache[pname] = load_palette(ROOT / "harness" / "object-gen-v2" / "palettes" / pname)
        fp: Path = it["png"]
        assert fp.is_file(), f"Missing PNG: {fp}"
        im = Image.open(fp)
        rep = verify_sprite(fp, pal_cache[pname], forbid_pure_black=True)
        if not rep.ok or im.width % T != 0 or im.height % T != 0:
            fails.append((it["world"], it["id"], rep.errors, im.size))
    assert not fails, f"Verification failed on {len(fails)} sprites: {fails[:10]}"
    print(f"VERIFIED ALL {len(entries)} Type C vehicles across {len({e['world'] for e in entries})} worlds: pv=0, av=0, blk=0")


def write_manifest() -> None:
    entries = load_entries()
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for it in entries:
        fp: Path = it["png"]
        im = Image.open(fp).convert("RGBA")
        sha = OG.pixel_sha256(im)
        if sha in seen:
            continue
        seen.add(sha)
        items.append({
            "png": str(fp.relative_to(ROOT)),
            "kind": "other",
            "id": it["id"],
            "label": f"{it['world']}/{it['id']}",
            "chipset": it["world"],
        })
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (All 19 worlds Type C Orthographic 3/4 vehicles: {len(entries)} variants).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote vehicle waiver manifest ({len(items)} unique PNGs) -> {MANIFEST_PATH}")


def bake_all() -> None:
    entries = load_entries()
    # 1. Verify object-gate opens every single vehicle PNG
    blocked: list[tuple[str, str]] = []
    for it in entries:
        why = OG.refusal(str(it["png"]), kind="other", context="bundle")
        if why is not None:
            blocked.append((f"{it['world']}/{it['id']}", why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n"
            + "\n".join(f"  {a}: {b}" for a, b in blocked[:15])
        )

    # Group by world
    by_world: dict[str, list[dict[str, Any]]] = {}
    for it in entries:
        by_world.setdefault(it["world"], []).append(it)

    for world in sorted(by_world.keys()):
        stem, png_rel, short, themes_ko = WORLD_META[world]
        png_path = ROOT / png_rel
        ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"
        pins_path = VEH_DIR / f"{world}-pins.json"

        sheet0 = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])
        before_arr = np.asarray(sheet0)

        prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
        own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
        count = max([count0] + [t + 1 for t in own_cells.values()])
        mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}

        def alloc_dedup(cell_im: Image.Image, is_pass: bool, prio: str, meta: dict[str, Any]) -> int:
            nonlocal count
            csha = hashlib.sha256(np.asarray(cell_im).tobytes()).hexdigest()[:24]
            key = f"{short}:vehC:{prio}:{'P' if is_pass else 'S'}:{csha}"
            if key in own_cells:
                tid = own_cells[key]
                if tid not in mine:
                    mine[tid] = (cell_im, PASS if is_pass else SOLID, prio, meta)
                return tid
            tid = count
            own_cells[key] = tid
            count += 1
            mine[tid] = (cell_im, PASS if is_pass else SOLID, prio, meta)
            return tid

        new_kits: list[dict[str, Any]] = []
        for it in by_world[world]:
            oid = it["id"]
            im = Image.open(it["png"]).convert("RGBA")
            assert (im.width, im.height) == (it["w"] * T, it["h"] * T), (
                f"[{world}/{oid}] PNG size {im.size} != expected {(it['w'] * T, it['h'] * T)}"
            )
            w, h = im.width // T, im.height // T
            name_ko, extra_tags = VEHICLE_LABELS[oid]
            tags = list(dict.fromkeys([
                short, "vehicle", "type-c", "ortho-34", "prop", "object-gen-v2", *extra_tags,
            ]))
            rows = []
            for ry in range(h):
                lo_r = [-1] * w
                up_r = [-1] * w
                is_top_overhang = (h >= 2 and ry == 0)
                is_pass = is_top_overhang
                prio = "upper" if is_top_overhang else "lower"
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    if not cell.getbbox():
                        continue
                    meta: dict[str, Any] = {
                        "label": f"{name_ko} ({rx + 1},{ry + 1})",
                        "description": f"Type C 정투영 3/4 차량 기물 (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [*tags, name_ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    up_r[rx] = alloc_dedup(cell, is_pass, prio, meta)
                rows.append({"tiles": lo_r, "upperTiles": up_r})
            new_kits.append({
                "id": oid,
                "kind": "section",
                "name": name_ko,
                "width": w,
                "height": h,
                "tileSize": T,
                "rows": rows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{name_ko} — 100% 0° 수평선·상단 평면 노출 Type C 정투영 3/4 차량 — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                    "placementRules": "도로·광장·부두·정거장 바닥 위에 배치하는 Type C 3/4 차량 기물이다. 상단 지붕 행은 보행 뒤겹침(walk-behind) 통과, 하단 차체·바퀴 행은 충돌 막힘이다.",
                    "tags": tags,
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": themes_ko,
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": h - 1},
                },
            })

        need_rows = math.ceil(count / cols)
        need_h = need_rows * T
        assert need_h <= 16384, f"[{world}] Sheet height {need_h} exceeds 16384px WebGL2 limit!"
        out_sheet = Image.new("RGBA", (cols * T, max(sheet0.height, need_h)), (0, 0, 0, 0))
        out_sheet.paste(sheet0, (0, 0))

        for tid, (cell_im, _p, _pr, _m) in mine.items():
            tx, ty = (tid % cols) * T, (tid // cols) * T
            out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (tx, ty))
            out_sheet.paste(cell_im, (tx, ty), cell_im)

        after_arr = np.asarray(out_sheet)
        changed_prior = 0
        for tid in range(count0):
            if tid in mine:
                continue
            tx, ty = (tid % cols) * T, (tid // cols) * T
            if not np.array_equal(before_arr[ty : ty + T, tx : tx + T], after_arr[ty : ty + T, tx : tx + T]):
                changed_prior += 1
        assert changed_prior == 0, f"[{world}] prior_tiles_changed={changed_prior} != 0!"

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

        new_ids = {k["id"] for k in new_kits}
        ts["structureKits"] = [k for k in ts["structureKits"] if k["id"] not in new_ids] + new_kits
        ts["count"] = count
        if ts.get("libraryEnd") is not None:
            ts["libraryEnd"] = count

        sh = json.loads(sh_path.read_text(encoding="utf-8"))
        sh["count"] = count
        sh["rows"] = need_rows

        pins_path.write_text(
            json.dumps({"version": 1, "waiverBatch": WAIVER_BATCH_ID, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"BAKED {world:16s}: +{len(new_kits):2d} vehicles | "
            f"tiles {count0:5d}->{count:5d} (+{count - count0:3d}) | prior_changed={changed_prior} | sheet={out_sheet.size}"
        )


def retire_legacy() -> None:
    rpath = ROOT / "src" / "assets" / "retiredObjects.json"
    data = json.loads(rpath.read_text(encoding="utf-8"))
    objs = data["objects"]
    added = 0
    for world, mapping in RETIRE_MAP.items():
        wmap = objs.setdefault(world, {})
        for old_id, rep_id in mapping.items():
            if old_id in wmap:
                continue
            wmap[old_id] = {
                "reason": f"전 월드 Type C 정투영 3/4 차량 전면 리메이크(Tier-1 시점 불량 구형 차량 퇴역) → {rep_id} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID}, 2026-12-14)",
                "replacedBy": rep_id,
            }
            added += 1
    rpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Retired {added} remaining Tier-1 legacy broken vehicles across {len(RETIRE_MAP)} worlds -> {rpath}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "verify":
        verify_all()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake_all()
    elif cmd == "retire":
        retire_legacy()
    else:
        raise SystemExit(f"Unknown command: {cmd}")
