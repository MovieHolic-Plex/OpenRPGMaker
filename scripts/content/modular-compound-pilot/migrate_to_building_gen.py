#!/usr/bin/env python3
"""Migrate Murim & Occult modular pilot kits into canonical building-gen kit.json bundles."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")


def infer_role(pid: str) -> str:
    if "valley" in pid:
        return "gable_valley"
    if "gable_slope" in pid or "slate_slope" in pid:
        return "gable_slope"
    if "gable_front" in pid:
        return "gable_front"
    if pid.startswith("roof_"):
        if pid.endswith("_l"):
            return "roof_left"
        if pid.endswith("_r"):
            return "roof_right"
        if "_m" in pid:
            return "roof_mid"
        return "crown"
    if pid.startswith("wall_"):
        if pid.endswith("_l"):
            return "wall_left"
        if pid.endswith("_r"):
            return "wall_right"
        if "_m" in pid:
            return "wall_mid"
        return "wall_fence"
    if pid.startswith("band_"):
        if pid.endswith("_l"):
            return "band_left"
        if pid.endswith("_r"):
            return "band_right"
        return "band_mid"
    if pid.startswith("win_"):
        return "window"
    if "canopy" in pid:
        return "canopy_portal"
    if "triple_gate" in pid or "atrium" in pid or "blast_gate" in pid:
        return "grand_portal"
    if "open_arcade" in pid:
        return "arcade_bay"
    if "piloti" in pid:
        return "piloti_bay"
    if pid.startswith("portal_"):
        return "portal"
    if pid.startswith("skybridge"):
        return "skybridge"
    if pid.startswith("terrace_"):
        return "terrace_stair"
    if pid.startswith("tower_"):
        return "tower_top"
    if pid.startswith("crown_"):
        return "crown"
    return "prop_addon"


def convert_kit(
    src_dir: Path,
    meta_name: str,
    dst_dir: Path,
    kit_id: str,
    title: str,
    palette_rel: str,
    comp_overrides: dict[str, dict],
) -> None:
    src_parts = src_dir / "parts"
    dst_parts = dst_dir / "parts"
    dst_parts.mkdir(parents=True, exist_ok=True)

    meta = json.loads((src_dir / meta_name).read_text(encoding="utf-8"))
    parts_out = []
    part_dims: dict[str, tuple[int, int]] = {}

    for p in sorted(src_parts.glob("*.png")):
        pid = p.stem
        shutil.copy2(p, dst_parts / p.name)
        im = Image.open(p)
        tw, th = im.width // 16, im.height // 16
        part_dims[pid] = (tw, th)
        part_entry = {
            "id": pid,
            "name": pid.replace("_", " "),
            "file": p.name,
            "role": infer_role(pid),
            "w": tw,
            "h": th,
        }
        # Enforce P7 (3/4 projection) & P8 (grounded dark plinth `botLum <= 95`) directly in kit.json!
        if pid in ("roof_ridge_l", "roof_ridge_r"):
            part_entry["projection"] = "hip_34"
            part_entry["minSideEavePx"] = 22
        elif pid in ("crown_golden_chimi", "tower_pagoda_top_4w", "crown_school_clock_gable"):
            part_entry["projection"] = "pavilion_34"
            part_entry["minSideEavePx"] = 8 if pid == "crown_golden_chimi" else 10
        if (
            pid.startswith("wall_stone_1f_")
            or pid.startswith("wall_concrete_1f_")
            or pid.startswith("wall_redbrick_1f_")
            or pid in (
                "win_curtain_1f",
                "win_classroom_1f",
                "portal_imperial_triple_gate",
                "portal_inn_open_arcade",
                "portal_sect_double_gate",
                "skybridge_covered_2f",
                "terrace_jade_grand_stair",
                "portal_atrium_revolving",
                "portal_er_drive_canopy",
                "portal_bunker_blast_gate",
                "portal_school_portico",
                "piloti_open_colonnade",
                "terrace_granite_grand_stair",
            )
        ):
            part_entry["grounded"] = True
        parts_out.append(part_entry)

    compounds_out = []
    for c in meta["compounds"]:
        raw_id = c["id"]
        ov = comp_overrides[raw_id]
        raw_stamps = c["stamps"]
        norm = []
        for st in raw_stamps:
            if "part" not in st:
                continue
            pname = Path(str(st["part"])).stem
            norm.append((pname, int(st["tx"]), int(st["ty"])))

        min_x = min(tx for _, tx, _ in norm)
        min_y = min(ty for _, _, ty in norm)
        max_x = max(tx + part_dims[p][0] for p, tx, _ in norm)
        max_y = max(ty + part_dims[p][1] for p, _, ty in norm)
        cw, ch = max_x - min_x, max_y - min_y

        stamps_shifted = [{"part": p, "x": tx - min_x, "y": ty - min_y} for p, tx, ty in norm]
        area = cw * ch
        tier = "xlarge" if area >= 150 else "large"

        # Auto-locate primary portal stamp for exact door coordinates unless overridden
        door = ov.get("door")
        if not door:
            portal_hits = [
                (p, sx, sy)
                for p, sx, sy in ((s["part"], s["x"], s["y"]) for s in stamps_shifted)
                if infer_role(p) in ("grand_portal", "canopy_portal", "portal", "arcade_bay")
            ]
            if portal_hits:
                pp, px0, py0 = portal_hits[0]
                pw, ph = part_dims[pp]
                door = {"dx": px0 + (pw - 2) // 2, "dy": py0 + ph - 1, "w": 2, "h": 1}
            else:
                door = {"dx": cw // 2 - 1, "dy": ch - 1, "w": 2, "h": 1}

        compounds_out.append({
            "id": ov["id"],
            "name": ov["name"],
            "topology": ov["topology"],
            "tier": tier,
            "w": cw,
            "h": ch,
            "door": door,
            **({"signSlot": ov["signSlot"], "labels": ov["labels"]} if "signSlot" in ov else {}),
            "tags": ov["tags"],
            "description": ov["description"],
            "stamps": stamps_shifted,
        })

    kit_doc = {
        "kitId": kit_id,
        "title": title,
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": palette_rel,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "parts": parts_out,
        "compounds": compounds_out,
    }
    (dst_dir / "kit.json").write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {dst_dir / 'kit.json'}: {len(parts_out)} parts, {len(compounds_out)} compounds -> {[ (x['id'], x['w'], x['h'], x['tier'], x['topology']) for x in compounds_out ]}")


def main() -> None:
    convert_kit(
        ROOT / "tiledata" / "modular-compound-pilot" / "murim",
        "meta_murim_pilot.json",
        ROOT / "tiledata" / "murim-wuxia" / "bgen-pilot",
        "murim-wuxia-bgen-v1",
        "무림·강호 조립형 중·대형(L·XL) 건축 키트 v1",
        "../../../harness/building-gen/palettes/murim-wuxia.json",
        {
            "mu_comp_1_imperial_courtyard": {
                "id": "mu-bgen-imperial-courtyard-palace",
                "name": "주칠 삼문·백옥 월대 ㄷ자 무림맹 대궁궐",
                "topology": "courtyard_u",
                "tags": ["murim-wuxia", "palace", "courtyard", "triple-gate"],
                "description": "6×3 주칠 삼문 대문과 백옥 운룡 답도 월대, 좌·우 골(^) 결합 돌출 배전과 열린 연무장 중정을 갖춘 조립형 대궁궐",
            },
            "mu_comp_2_skybridge_twin_inn": {
                "id": "mu-bgen-skybridge-twin-inn",
                "name": "운교(2층 구름다리)·개방 주막 쌍둥이 대객잔",
                "topology": "skybridge_twin",
                "tags": ["murim-wuxia", "inn", "skybridge", "arcade"],
                "description": "1층 개방 주막 카운터 회랑과 보행 관통 골목 위로 2층 지붕 구름다리(운교)가 연결된 쌍둥이 객잔",
            },
            "mu_comp_3_asymmetric_pagoda_hall": {
                "id": "mu-bgen-asymmetric-pagoda-scripture",
                "name": "비대칭 4층 범종루·돌출 서고 장경각 복합관",
                "topology": "asymmetric_tower_l",
                "tags": ["murim-wuxia", "scripture", "pagoda", "bell-tower"],
                "description": "좌측 돌출 박공 서고와 우측 4층 눈썹처마 팔각 범종루 탑이 결합된 비대칭 ㄱ자 장경각 복합관",
            },
        },
    )

    convert_kit(
        ROOT / "tiledata" / "modular-compound-pilot" / "occult",
        "meta_occult_pilot.json",
        ROOT / "tiledata" / "occult-zombie" / "bgen-pilot",
        "occult-zombie-bgen-v1",
        "K-오컬트·현대 도시 조립형 중·대형(L·XL) 건축 키트 v1",
        "../../../harness/building-gen/palettes/occult-zombie.json",
        {
            "oz_comp_1_hospital_skybridge_er": {
                "id": "oz-bgen-hospital-skybridge-er",
                "name": "유리 스카이브리지·돌출 ER 캐노피 봉쇄 종합병원",
                "topology": "canopy_annex",
                "tags": ["occult-zombie", "hospital", "skybridge", "er-canopy"],
                "description": "4층 본관 2층고 통유리 회전문 로비, 차도 위 유리 스카이브리지, 5×3 돌출 응급실 구급차 캐노피를 조립한 종합병원",
            },
            "oz_comp_2_piloti_clock_school": {
                "id": "oz-bgen-piloti-clock-highschool",
                "name": "시계탑 돌출 대현관·1층 필로티 봉쇄 고등학교",
                "topology": "cruciform_portico",
                "tags": ["occult-zombie", "school", "piloti", "clocktower"],
                "description": "중앙 시계탑 슬레이트 박공 돌출 대현관(골 ^ 결합)과 우측 1층 기둥 개방 필로티 통로를 갖춘 적벽돌 고등학교",
            },
            "oz_comp_3_terrace_bunker_hq": {
                "id": "oz-bgen-terrace-bunker-shelter",
                "name": "화강암 축대 대계단·방폭 벙커 게이트 방재청사",
                "topology": "terrace_acropolis",
                "tags": ["occult-zombie", "bunker", "terrace", "shelter"],
                "description": "화강암 축대 옹벽과 4칸 광폭 대계단 테라스 위에 4×3 대형 방폭 셔터 게이트와 돌출 별동을 얹은 고저차 방재청사",
            },
        },
    )

    seed_doc = {
        "harness": "building-gen",
        "note": "조립형 3/4 중·대형(L·XL) 건축 부품 타일셋 & 다중 시공 토폴로지 정본 시드. S·M(<=8x8) 단품은 object-gen-v2 가 담당한다.",
        "kits": [
            {
                "id": "beodeul-city-bgen-v1",
                "tilesetId": "beodeul_city",
                "kitSpec": "tiledata/beodeul-city/bgen-v1/kit.json",
                "palette": "harness/building-gen/palettes/beodeul-city.json",
                "generatorScript": "scripts/content/beodeul-bgen-v1/{b1_beodeul_harbour_civic,b2_beodeul_noble_citadel}.py",
                "summary": "버들항 실화소 100색 잠금 · 64종 조립 부품(테라코타·반목조 + 청석·백회석) + 8종 표준 토폴로지 전수 구현 L·XL 8동",
            },
            {
                "id": "murim-wuxia-bgen-v1",
                "tilesetId": "murim_wuxia",
                "kitSpec": "tiledata/murim-wuxia/bgen-pilot/kit.json",
                "palette": "harness/building-gen/palettes/murim-wuxia.json",
                "generatorScript": "scripts/content/modular-compound-pilot/m1_murim_modular_pilot.py",
                "summary": "무림·강호 26종 조립 부품(P7 3/4 우진각·사모 + P8 화강암 주초석) + 3종 이질 시공(ㄷ자 삼문 대궁궐 · 운교 쌍둥이 객잔 · 4층 전진 범종루 장경각)",
            },
            {
                "id": "occult-zombie-bgen-v1",
                "tilesetId": "occult_zombie",
                "kitSpec": "tiledata/occult-zombie/bgen-pilot/kit.json",
                "palette": "harness/building-gen/palettes/occult-zombie.json",
                "generatorScript": "scripts/content/modular-compound-pilot/m2_occult_modular_pilot.py",
                "summary": "K-오컬트·현대 도시 39종 조립 부품(1층 화강암 걸레받이 분리 + 3/4 사모 시계탑·옥상) + 3종 이질 시공(종합병원 · 필로티 고등학교 · 방재청사 벙커)",
            },
        ],
    }
    (ROOT / "harness-data" / "building-gen" / "seed.json").write_text(
        json.dumps(seed_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("Wrote harness-data/building-gen/seed.json")


if __name__ == "__main__":
    main()
