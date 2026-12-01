#!/usr/bin/env python3
"""
Select ~304 highest-impact S-tier static animation targets across 8 disjoint worker buckets
(split into wave1 + wave2 per worker), crop exact 1x Frame-0 PNGs, extract palettes & tile grids,
and write manifests into tiledata/ambient-anim/w1..w8/.

Zero 4f! All targets are 8f (standard) or 12f (fire, large fountains, lighthouses, waterwheels).
"""
import argparse, json, os, re, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT_BASE = ROOT / "tiledata/ambient-anim"

# Sheet registry: sheet_id -> (tileset_json, sheet_json_or_None, png_path)
SHEETS = {
    "beodeul_city": ("src/assets/beodeulCityTileset.json", "src/assets/beodeulCitySheet.json", "public/assets/beodeul-city/beodeul-city-chipset.png"),
    "atlas_biome_interior": ("src/assets/atlasBiomeInteriorTileset.json", "src/assets/atlasBiomeInteriorSheet.json", "public/assets/atlas-interior/interior-chipset.png"),
    "joseon_baram": ("src/assets/joseonBaramTileset.json", "src/assets/joseonBaramSheet.json", "public/assets/joseon-baram/joseon-baram-chipset.png"),
    "desert_east": ("src/assets/desertEastTileset.json", "src/assets/desertEastSheet.json", "public/assets/desert-east/desert-east-chipset.png"),
    "snow_north": ("src/assets/snowNorthTileset.json", "src/assets/snowNorthSheet.json", "public/assets/snow-north/snow-north-chipset.png"),
    "pirate_isles": ("src/assets/pirateIslesTileset.json", "src/assets/pirateIslesSheet.json", "public/assets/pirate-isles/pirate-isles-chipset.png"),
    "sengoku_edo": ("src/assets/sengokuEdoTileset.json", "src/assets/sengokuEdoSheet.json", "public/assets/sengoku-edo/sengoku-edo-chipset.png"),
    "murim_wuxia": ("src/assets/murimWuxiaTileset.json", "src/assets/murimWuxiaSheet.json", "public/assets/murim-wuxia/murim-wuxia-chipset.png"),
    "gothic_manor": ("src/assets/gothicManorTileset.json", "src/assets/gothicManorSheet.json", "public/assets/gothic-manor/gothic-manor-chipset.png"),
    "prehistoric": ("src/assets/prehistoricTileset.json", "src/assets/prehistoricSheet.json", "public/assets/prehistoric/prehistoric-chipset.png"),
    "modern_city": ("src/assets/modernCityTileset.json", "src/assets/modernCitySheet.json", "public/assets/modern-city/modern-city-chipset.png"),
    "modern_campus": ("src/assets/modernCampusTileset.json", "src/assets/modernCampusSheet.json", "public/assets/modern-campus/modern-campus-chipset.png"),
    "jp_city": ("src/assets/jpCityTileset.json", "src/assets/jpCitySheet.json", "public/assets/jp-city/jp-city-chipset.png"),
    "cyberpunk_city": ("src/assets/cyberpunkCityTileset.json", "src/assets/cyberpunkCitySheet.json", "public/assets/cyberpunk-city/cyberpunk-city-chipset.png"),
    "sf_station": ("src/assets/sfStationTileset.json", "src/assets/sfStationSheet.json", "public/assets/sf-station/sf-station-chipset.png"),
    "wasteland_ruins": ("src/assets/wastelandRuinsTileset.json", "src/assets/wastelandRuinsSheet.json", "public/assets/wasteland-ruins/wasteland-ruins-chipset.png"),
    "steampunk_city": ("src/assets/steampunkCityTileset.json", "src/assets/steampunkCitySheet.json", "public/assets/steampunk-city/steampunk-city-chipset.png"),
    "wizarding_world": ("src/assets/wizardingWorldTileset.json", "src/assets/wizardingWorldSheet.json", "public/assets/wizarding-world/wizarding-world-chipset.png"),
    "sky_island": ("src/assets/skyIslandTileset.json", "src/assets/skyIslandSheet.json", "public/assets/sky-island/sky-island-chipset.png"),
    "monster_climate": ("src/assets/monsterKit/monster-climate.json", None, "public/assets/monster-kit/monster-climate.png"),
    "monster_coast": ("src/assets/monsterKit/monster-coast.json", None, "public/assets/monster-kit/monster-coast.png"),
    "monster_dungeon": ("src/assets/monsterKit/monster-dungeon.json", None, "public/assets/monster-kit/monster-dungeon.png"),
    "monster_gyms": ("src/assets/monsterKit/monster-gyms.json", None, "public/assets/monster-kit/monster-gyms.png"),
    "monster_overworld": ("src/assets/monsterKit/monster-overworld.json", None, "public/assets/monster-kit/monster-overworld.png"),
    "monster_rooms": ("src/assets/monsterKit/monster-rooms.json", None, "public/assets/monster-kit/monster-rooms.png"),
    "monster_wild": ("src/assets/monsterKit/monster-wild.json", None, "public/assets/monster-kit/monster-wild.png"),
}

WORKERS = {
    "w1": {
        "title": "버들항 · 아틀라스 실내",
        "sheets": ["beodeul_city", "atlas_biome_interior"],
        "target_count": 38,
        "must_ids": [
            "bd-obj-tiered-fountain", "bd-obj-ruin-fountain", "bd-dgn-sunken-fountain",
            "bd-pick-riverside-mill-waterwheel", "bd-pick-headland-lighthouse-lighthouse",
            "bd-pick-fishing-port-lighthouse", "bd-obj-signal-beacon", "bd-obj-cauldron-hearth",
            "bd-capital-banner-pole", "bd-obj-torch-post", "bd-obj-weather-vane",
            "bd-capital-canal-lock", "bd-capital-watergate-n", "bd-house-mill1",
            "hand-interior:indoor fountain", "hand-interior:holy water font",
            "hand-interior:great brazier lit", "hand-interior:lava brazier",
            "hand-interior:hourglass", "hand-interior:alchemy table", "hand-interior:alembic",
        ],
    },
    "w2": {
        "title": "조선 · 사막 · 설원",
        "sheets": ["joseon_baram", "desert_east", "snow_north"],
        "target_count": 38,
        "must_ids": [
            "jb-waterwheel", "jb-dilbang", "jb-cav_torch_a", "jb-cav_torch_b",
            "de-fountain", "de-fountain-indoor", "de-ogv2-oasis-noria-wheel",
            "de-brazier", "de-torch-stand", "de-save-crystal", "de-shard",
            "sn-ogv2-hot-spring-snow-tub", "sn-spring", "sn-banner-aurora",
            "sn-banner-aurora-b", "sn-ogv2-aurora-runestone-shrine", "sn-cauldron", "sn-mill",
        ],
    },
    "w3": {
        "title": "해적 · 전국 · 무림 · 고딕 · 선사",
        "sheets": ["pirate_isles", "sengoku_edo", "murim_wuxia", "gothic_manor", "prehistoric"],
        "target_count": 40,
        "must_ids": [
            "pi-lighthouse", "pi-tiki-torch", "pi-torch-stand", "pi-fireplace", "pi-flagpole",
            "pi-fishing-boat", "pi-bamboo-raft",
            "se-ogv2-kagaribi-brazier", "se-ogv2-nobori-banner-row", "se-ogv2-rotenburo-rock-bath",
            "se-onsen", "se-in-kamado", "se-in-se-ogv2-sobaya-noodle-boiler", "se-in-lantern-hang",
            "se-in-irori", "se-in-door-noren", "se-in-se-ogv2-katana-forge-bellows",
            "mu-alchemy-pill-furnace", "mu-prop-sect-banners", "mu-prop-bronze-ding",
            "mu-in-dojo-censer", "mu-terrain-lotus-water", "mu-in-wok-hearth",
            "gm-bld-fountain", "gm-ogv2-gargoyle-fireplace", "gm-ogv2-occult-orrery-desk",
            "gm-clock", "gm-dead-tree-crows",
            "ph-ogv2-dino-egg-nest", "ph-stone-circle",
        ],
    },
    "w4": {
        "title": "현대 도시 · 캠퍼스",
        "sheets": ["modern_city", "modern_campus"],
        "target_count": 38,
        "must_ids": [
            "mc-prop-fountain-a", "mc-in-r13-jumbo-dept-fountain", "mc-prop-signal-a",
            "mc-prop-kr-floor-signal", "mc-prop-kr-carwash-tunnel", "mc-in-opus-sento-bath",
            "mc-in-ogv2-kr-bbq-table-4", "mc-prop-kr-lantern-string", "mc-in-opus-izakaya-noren",
            "mc-in-pcb3-pcb3-b2b-red-1", "mc-in-r13-jumbo-hosp-mri",
            "mc-prop-kr-patrol-car-r", "mc-prop-kr-firetruck-r",
            "mc-fountain", "mc-ogv2-shuttle-stop-totem", "mc-ogv2-welcome-arch-banner",
        ],
    },
    "w5": {
        "title": "일본 도시 (0% 공백 시트)",
        "sheets": ["jp_city"],
        "target_count": 38,
        "must_ids": [
            "jp-lot-fountain", "jp-prop-chozuya", "jp-prop-kaminarimon",
            "jp-prop-signal", "jp-prop-signal-overhead", "jp-prop-nobori-aka",
            "jp-door-noren", "jp-prop-string-lanterns4", "jp-prop-akiba-neon-r",
            "jp-prop-akiba-neon-b", "jp-st-ac-stack--alley", "jp-st-barber--alley",
            "jp-st-gacha--alley", "jp-st-tap--alley", "jp-tram-ped-signal",
            "jp-road-signal-car", "jp-road-signal-ped",
        ],
    },
    "w6": {
        "title": "사이버펑크 · SF · 폐허",
        "sheets": ["cyberpunk_city", "sf_station", "wasteland_ruins"],
        "target_count": 40,
        "must_ids": [
            "cp-v1-prop-holo-koi-fountain", "cp-v1-prop-holo-ad-totem-cyan",
            "cp-v1-prop-holo-ad-totem-pink", "cp-v1-prop-crosswalk-signal",
            "cp-v1-prop-vending-trio", "cp-v1-bld-holo-obelisk-tower",
            "cp-v1-prop-steam-manhole", "cp-v1-prop-yatai-ramen-stall",
            "cp-v1-nat-neon-sakura-tree", "cp-v1-prop-spinner-police-r",
            "cp-v1-prop-maglev-car", "cp-v1-prop-delivery-drone-pad", "cp-v1-in-cryo-med-pod",
            "sf-neon-sign-tower", "sf-server-rack", "sf-vending", "sf-reactor",
            "sf-ogv2-stasis-pod", "sf-pod-car", "sf-airlock", "sf-alarm",
            "wl-ogv2-rad-decon-arch", "wl-ogv2-mutant-specimen-vat",
            "wl-ogv2-drum-stove-camp", "wl-ogv2-solar-wind-rig", "wl-wash-line",
        ],
    },
    "w7": {
        "title": "스팀펑크 · 마법학교 · 하늘섬",
        "sheets": ["steampunk_city", "wizarding_world", "sky_island"],
        "target_count": 40,
        "must_ids": [
            "sp-v2-prop-gear-fountain", "sp-fountain", "sp-clock-tower",
            "sp-v2-in-steam-turbine-dynamo", "sp-v2-in-gear-lathe-machine",
            "sp-v2-prop-gantry-steam-crane", "sp-airship-docked",
            "sp-v2-in-departure-flap-board", "sp-v2-in-boiler-furnace-core",
            "sp-v2-in-voltaic-coil-rack", "sp-v2-in-alchemical-glass-distiller",
            "sp-rail-signal", "sp-alarm", "sp-v4-rail-semaphore",
            "wz-v2-prop-courtyard-fountain", "wz-clock-tower", "wz-clock-gear-l",
            "wz-ogv2-house-hourglass-pedestal", "wz-v2-in-chalkboard-orrery",
            "wz-pot-cauldron-bench-violet", "wz-ogv2-floating-candelabra-hearth",
            "wz-v2-in-wizard-chess", "wz-v2-in-mirror-erised", "wz-v4-in-portrait-cluster",
            "si-ogv2-floating-crystal-fountain", "si-ogv2-aether-waystone",
            "si-ogv2-sunstone-astrolabe", "si-crystal-pylon", "si-airship",
            "si-wind-turbine", "si-lighthouse", "si-windsock",
        ],
    },
    "w8": {
        "title": "몬스터 수집 (에메랄드 자동 미러링)",
        "sheets": [
            "monster_coast", "monster_climate", "monster_dungeon",
            "monster_gyms", "monster_overworld", "monster_rooms", "monster_wild",
        ],
        "target_count": 36,
        "must_ids": [
            "mk-monster-coast-fountain", "mk-monster-coast-lighthouse", "mk-monster-coast-sea_whirl",
            "mk-monster-climate-steam_vent",
            "mk-monster-dungeon-gh_censer", "mk-monster-dungeon-lv_vent",
            "mk-monster-dungeon-pw_coil", "mk-monster-dungeon-pw_gen", "mk-monster-dungeon-pw_console",
            "mk-monster-gyms-gyp_brazier", "mk-monster-gyms-gyp_crystal", "mk-monster-gyms-gyp_orb",
            "mk-monster-gyms-g_pylon", "mk-monster-gyms-gyp_lamp", "mk-monster-gyms-gyp_quiz",
            "mk-monster-overworld-c_healer", "mk-monster-overworld-c_pc", "mk-monster-overworld-c_screen",
            "mk-monster-overworld-c_escalator", "mk-monster-overworld-h_tv", "mk-monster-overworld-h_clock",
            "mk-monster-rooms-lab_machine", "mk-monster-rooms-lab_bigmachine", "mk-monster-rooms-lab_server",
            "mk-monster-rooms-mu_tank", "mk-monster-rooms-dp_escalator", "mk-monster-rooms-lg_lamp",
            "mk-monster-wild-berry_bloom", "mk-monster-wild-berry_red", "mk-monster-wild-berry_blue",
            "mk-monster-coast-buoy", "mk-monster-coast-sailboat",
        ],
    },
}

# Motif scoring rules for auto-filling remaining quota with high-impact static props
MOTIF_RULES = [
    ("water_fountain", 100, 12, 8, r"fountain|분수|오미즈야|chozuya|수반|분출"),
    ("lighthouse_beacon", 98, 12, 6, r"lighthouse|등대|봉화|beacon|signal-beacon"),
    ("waterwheel_mill", 96, 12, 8, r"waterwheel|물레방아|noria|노리아|dilbang|디딜방아|windmill|풍차|turbine|터빈"),
    ("fire_flame", 92, 12, 8, r"campfire|모닥불|brazier|화로|화톳불|kagaribi|torch|횃불|fireplace|벽난로|hearth|화덕|furnace|연단로|보일러|boiler|forge|대장간|bbq|숯불|drum-stove"),
    ("neon_holo_signal", 90, 8, 8, r"holo|홀로|neon|네온|signal|신호|billboard|전광판|display|screen|monitor|모니터|arcade|오락|server|서버|vending|자판기|kiosk|키오스크|gacha|가챠|cctv|radar|scanner|flap-board|totem|표시등|barber|경광|alarm|경보"),
    ("magic_energy", 88, 8, 8, r"crystal|수정|orrery|혼천의|astrolabe|아스트롤|cauldron|가마솥|솥|alchemy|연금|rune|룬|waystone|제단|altar|shrine|reactor|반응로|coil|코일|pylon|파일론|orb|오브|stasis|cryo|specimen|배양|hourglass|모래시계|portal|차원|magic|마법|healer|회복"),
    ("steam_smoke_bath", 84, 8, 6, r"steam|증기|onsen|온천|bath|목욕|sento|탕|hot-spring|spring|샘|kamado|부뚜막|ramen|라멘|noodle|sobaya|소바|censer|향로|ding|대향로|chimney|굴뚝|vent|분출|decon|제염|carwash|세차"),
    ("wind_cloth_banner", 82, 8, 6, r"banner|깃발|군기|대장기|flag|깃대|nobori|노보리|noren|노렌|lantern|초롱|등롱|제등|windsock|바람자루|wash-line|빨래|curtain|휘장|kaminarimon|가미나리몬|arch-banner"),
    ("mechanical_kinetic", 80, 8, 8, r"clock|시계|gear|톱니|lathe|선반|crane|크레인|escalator|에스컬레이터|airship|비행선|비공정|maglev|모노레일|spinner|스피너|drone|드론|pod-car|호버|ac-stack|실외기|fan|환풍|lock|갑문|watergate|수문|chess|체스|mirror|거울|portrait|초상화|mri|patrol|순찰|firetruck|소방"),
    ("water_vessel_nature", 72, 8, 6, r"boat|어선|raft|뗏목|buoy|부표|whirl|소용돌이|tank|수조|aquarium|pond|연못|lotus|연꽃|well|우물|tap|수도|sakura|사쿠라|벚꽃|berry|열매|crow|까마귀|egg-nest|공룡알|lamp|가로등|등불|candle|촛대|candelabra|chandelier|샹들리에"),
]

EXCLUDE_RE = re.compile(r"(shadow|foundation|그림자|기초|floor|바닥|wall-plain|blank|empty|road-straight|pavement|sidewalk|asphalt|curb|fence-plain|hedge-plain|roof-tile)", re.I)

def classify(kit_id: str, name: str, w: int, h: int):
    hay = f"{kit_id} {name}".lower()
    for motif, score, frames, fps, pat in MOTIF_RULES:
        if re.search(pat, hay, re.I):
            # Upgrade large 3x3+ water/fire/magic landmarks to 12f
            f = frames
            if f == 8 and (w * h >= 9) and motif in ("water_fountain", "fire_flame", "magic_energy", "waterwheel_mill"):
                f = 12
            return motif, score, f, fps
    return None, 0, 8, 8

def animated_tile_set(ts_data):
    s = set()
    for st in ts_data.get("animationStrips") or []:
        base = st["baseTile"]
        n = st["frames"]
        tail = st.get("tailTile")
        s.add(base)
        if tail is not None:
            for i in range(1, n): s.add(tail + i - 1)
        else:
            for i in range(n): s.add(base + i)
    return s

def extract_kit_grid(kit):
    """Return (w, h, layer_name, flat_tiles) from either structureKit or sharedPrefab item."""
    if isinstance(kit, dict):
        w, h = kit.get("width", 0), kit.get("height", 0)
        rows = kit.get("rows", [])
        if not w or not h or not rows:
            return None
        upper, lower = [], []
        for r in rows:
            if isinstance(r, dict):
                upper.extend(r.get("upperTiles", r.get("upper", [-1]*w)))
                lower.extend(r.get("tiles", r.get("lower", [-1]*w)))
            elif isinstance(r, list):
                upper.extend(r)
                lower.extend([-1]*len(r))
        # Use upper if it has meaningful non-negative tiles; combine lower+upper visually for rendering,
        # but track which layer owns each cell for baking!
        has_u = any(isinstance(t, int) and t > 0 for t in upper)
        has_l = any(isinstance(t, int) and t > 0 for t in lower)
        if not has_u and not has_l:
            return None
        return w, h, lower, upper
    return None

def main():
    parser = argparse.ArgumentParser(
        description="Refresh ambient animation orig PNGs from committed manifests, or reselect targets with --reselect."
    )
    parser.add_argument(
        "--reselect",
        action="store_true",
        help="Rebuild target selection and overwrite manifest files (preserves tracked gen_wave*.py scripts).",
    )
    args = parser.parse_args()
    reselect = args.reselect

    spc = json.load(open(ROOT / "src/assets/sharedPrefabCatalog.json"))
    spc_by_sheet = {}
    for it in spc["items"]:
        sid = spc["sheets"][it[0]]["id"]
        spc_by_sheet.setdefault(sid, {})[it[1]] = {
            "id": it[1],
            "name": it[2],
            "width": it[4],
            "height": it[5],
            "lower": it[7],
            "upper": it[8],
            "tags": it[9] if len(it) > 9 else "",
        }

    # Cache tilesets & PNGs
    ts_data_map = {}
    img_map = {}
    anim_sets = {}
    for sid, (jpath, spath, ppath) in SHEETS.items():
        full_j = ROOT / jpath
        full_p = ROOT / ppath
        if not full_j.exists() or not full_p.exists():
            print("WARN missing:", sid, jpath, ppath)
            continue
        ts_data_map[sid] = json.load(open(full_j))
        img_map[sid] = Image.open(full_p).convert("RGBA")
        anim_sets[sid] = animated_tile_set(ts_data_map[sid])

    OUT_BASE.mkdir(parents=True, exist_ok=True)

    # Default mode: if committed all_manifest.json files already exist (and --reselect is not passed),
    # refresh orig/*.png in place without deleting tracked gen_wave*.py scripts or re-selecting targets.
    existing_manifests = sorted(OUT_BASE.glob("w*/all_manifest.json"))
    if existing_manifests and not reselect:
        refreshed = 0
        for am in existing_manifests:
            data = json.load(open(am, encoding="utf-8"))
            for it in data["items"]:
                sid = it["sheet"]
                if sid not in ts_data_map:
                    continue
                ts = ts_data_map[sid]
                img = img_map[sid]
                tsize = it.get("tileSize", ts.get("tileSize", 16))
                tpr = ts.get("tilesPerRow") or (img.width // tsize)
                w, h = it["w"], it["h"]
                canvas = Image.new("RGBA", (w * tsize, h * tsize), (0, 0, 0, 0))
                for idx, tid in enumerate(it["tiles"]):
                    if tid <= 0:
                        continue
                    cx, cy = (idx % w) * tsize, (idx // w) * tsize
                    sx, sy = (tid % tpr) * tsize, (tid // tpr) * tsize
                    if sx + tsize <= img.width and sy + tsize <= img.height:
                        canvas.alpha_composite(img.crop((sx, sy, sx + tsize, sy + tsize)), (cx, cy))
                op = ROOT / it["origPng"]
                op.parent.mkdir(parents=True, exist_ok=True)
                canvas.save(op)
                refreshed += 1
        print(f"REFRESHED {refreshed} orig PNGs from committed manifests (pass --reselect to rebuild target lists).")
        return

    summary = {"total": 0, "workers": {}}
    global_used_tiles = {}  # sheet_id -> set of claimed tile IDs

    for wid, wcfg in WORKERS.items():
        wdir = OUT_BASE / wid
        (wdir / "orig").mkdir(parents=True, exist_ok=True)
        (wdir / "strips").mkdir(parents=True, exist_ok=True)
        (wdir / "gifs").mkdir(parents=True, exist_ok=True)

        candidates = []
        seen_ids = set()

        for sid in wcfg["sheets"]:
            if sid not in ts_data_map:
                continue
            ts = ts_data_map[sid]
            anim_tiles = anim_sets[sid]
            # Collect from structureKits first, then sharedPrefabCatalog
            pool = []
            for sk in ts.get("structureKits") or []:
                kid = sk.get("id")
                if not kid or (sid, kid) in seen_ids:
                    continue
                g = extract_kit_grid(sk)
                if not g:
                    continue
                w, h, lower, upper = g
                pool.append((kid, sk.get("name", kid), w, h, lower, upper))
                seen_ids.add((sid, kid))
            for kid, it in spc_by_sheet.get(sid, {}).items():
                if (sid, kid) in seen_ids:
                    continue
                pool.append((kid, it["name"], it["width"], it["height"], it["lower"], it["upper"]))
                seen_ids.add((sid, kid))

            for kid, name, w, h, lower, upper in pool:
                if w <= 0 or h <= 0 or w * h > 64:
                    # Cap mega-buildings > 64 tiles (e.g. 14x19 lighthouse handled specially if must_id)
                    if kid not in wcfg["must_ids"]:
                        continue
                if EXCLUDE_RE.search(f"{kid} {name}") and kid not in wcfg["must_ids"]:
                    continue
                # Determine primary animated layer tiles: prefer upper if >0 tiles exist, else lower
                u_tiles = [t if isinstance(t, int) and t > 0 else -1 for t in (upper or [-1]*(w*h))]
                l_tiles = [t if isinstance(t, int) and t > 0 else -1 for t in (lower or [-1]*(w*h))]
                # For multi-layer kits, track per-cell effective top tile (upper if >0 else lower)
                # Wait: only animate tiles on ONE clean layer per cell!
                # If upper has tiles, prefer upper cells; if an entire prop is on lower (like monster_kit or joseon), use lower!
                u_count = sum(1 for t in u_tiles if t > 0)
                l_count = sum(1 for t in l_tiles if t > 0)
                if u_count >= max(1, (w * h) // 4):
                    primary = u_tiles
                    layer_kind = "upper"
                elif l_count > 0:
                    primary = l_tiles
                    layer_kind = "lower"
                else:
                    continue

                non_empty = [t for t in primary if t > 0]
                if not non_empty:
                    continue
                # Skip if already animated in tileset
                if any(t in anim_tiles for t in non_empty):
                    continue

                is_must = kid in wcfg["must_ids"]
                motif, score, frames, fps = classify(kid, name, w, h)
                if not motif and not is_must:
                    continue
                if not motif:
                    motif, score, frames, fps = "landmark_misc", 85, 8, 8
                # Deduplicate jp-st-*--<ground> variants by preferring --alley or first seen base
                base_dedup = re.sub(r"--[a-z0-9_-]+$", "", kid)
                # Slight bonus for must_ids and clean prop sizes (1x2..4x4)
                final_score = score + (500 if is_must else 0) + (8 if 2 <= w*h <= 16 else 0)
                candidates.append({
                    "sheet": sid,
                    "id": kid,
                    "base_dedup": base_dedup,
                    "name": name,
                    "w": w,
                    "h": h,
                    "layer": layer_kind,
                    "primary_tiles": primary,
                    "lower_tiles": l_tiles,
                    "upper_tiles": u_tiles,
                    "motif": motif,
                    "frames": frames,
                    "fps": fps,
                    "score": final_score,
                    "must": is_must,
                })

        # Sort by score desc, then sheet diversity
        candidates.sort(key=lambda c: (-c["score"], c["sheet"], c["id"]))

        selected = []
        used_dedup = set()
        sheet_quota = {}
        max_per_sheet = max(14, wcfg["target_count"] // max(1, len(wcfg["sheets"])) + 8)

        # Pass 1: must_ids first, Pass 2: high-scoring diverse fill
        for pass_idx in (0, 1):
            for c in candidates:
                if len(selected) >= wcfg["target_count"]:
                    break
                if pass_idx == 0 and not c["must"]:
                    continue
                if pass_idx == 1 and c["must"]:
                    continue
                if (c["sheet"], c["base_dedup"]) in used_dedup:
                    continue
                if pass_idx == 1 and len(wcfg["sheets"]) > 1 and sheet_quota.get(c["sheet"], 0) >= max_per_sheet:
                    continue

                # Check tile collision & verify tile uniqueness inside own grid (no shared solid ground tile in primary)
                sid = c["sheet"]
                claimed = global_used_tiles.setdefault(sid, set())
                non_empty = [t for t in c["primary_tiles"] if t > 0]
                # Require at least 1 unique un-claimed tile (skip if ALL non-empty tiles are already claimed or duplicated everywhere)
                unique_own = set(non_empty)
                if any(t in claimed for t in unique_own):
                    # Allow partial overlap only if >= 70% tiles are fresh; otherwise skip to avoid corrupting another prop
                    fresh = [t for t in unique_own if t not in claimed]
                    if len(fresh) < max(1, int(len(unique_own) * 0.7)):
                        continue
                    # Mask out already-claimed tiles from primary so we never touch them
                    c["primary_tiles"] = [t if (t > 0 and t not in claimed) else -1 for t in c["primary_tiles"]]
                    unique_own = set(fresh)

                # Verify actual rendered pixels are non-empty
                ts = ts_data_map[sid]
                img = img_map[sid]
                tsize = ts.get("tileSize", 16)
                tpr = ts.get("tilesPerRow") or (img.width // tsize)
                w, h = c["w"], c["h"]
                canvas = Image.new("RGBA", (w * tsize, h * tsize), (0, 0, 0, 0))
                # Render primary_tiles only so Frame 0 matches exact tiles we will animate!
                for idx, tid in enumerate(c["primary_tiles"]):
                    if tid <= 0:
                        continue
                    cx, cy = (idx % w) * tsize, (idx // w) * tsize
                    sx, sy = (tid % tpr) * tsize, (tid // tpr) * tsize
                    if sx + tsize <= img.width and sy + tsize <= img.height:
                        canvas.alpha_composite(img.crop((sx, sy, sx + tsize, sy + tsize)), (cx, cy))
                if not canvas.getbbox():
                    continue

                # Extract exact RGB palette present in sprite (excluding transparent)
                px = canvas.load()
                colors = {}
                for yy in range(canvas.height):
                    for xx in range(canvas.width):
                        r, g, b, a = px[xx, yy]
                        if a > 0:
                            hx = f"#{r:02x}{g:02x}{b:02x}"
                            colors[hx] = colors.get(hx, 0) + 1
                top_palette = [k for k, _ in sorted(colors.items(), key=lambda kv: -kv[1])[:24]]

                slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", f"{sid}__{c['id']}")
                orig_path = wdir / "orig" / f"{slug}.png"
                canvas.save(orig_path)

                claimed.update(unique_own)
                used_dedup.add((sid, c["base_dedup"]))
                sheet_quota[sid] = sheet_quota.get(sid, 0) + 1

                selected.append({
                    "slug": slug,
                    "sheet": sid,
                    "id": c["id"],
                    "name": c["name"],
                    "motif": c["motif"],
                    "w": w,
                    "h": h,
                    "tileSize": tsize,
                    "frames": c["frames"],
                    "fps": c["fps"],
                    "layer": c["layer"],
                    "tiles": c["primary_tiles"],
                    "origPng": str(orig_path.relative_to(ROOT)),
                    "stripPng": str((wdir / "strips" / f"{slug}.png").relative_to(ROOT)),
                    "gifPath": str((wdir / "gifs" / f"{slug}.gif").relative_to(ROOT)),
                    "palette": top_palette,
                })

        # Split cleanly into wave1 (top half, highest priority landmarks) and wave2 (second half)
        mid = (len(selected) + 1) // 2
        w1_items = selected[:mid]
        w2_items = selected[mid:]

        (wdir / "wave1_manifest.json").write_text(json.dumps({
            "worker": wid, "wave": 1, "title": wcfg["title"],
            "count": len(w1_items), "items": w1_items,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        (wdir / "wave2_manifest.json").write_text(json.dumps({
            "worker": wid, "wave": 2, "title": wcfg["title"],
            "count": len(w2_items), "items": w2_items,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        (wdir / "all_manifest.json").write_text(json.dumps({
            "worker": wid, "title": wcfg["title"],
            "count": len(selected), "items": selected,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        f12 = sum(1 for x in selected if x["frames"] == 12)
        f8 = sum(1 for x in selected if x["frames"] == 8)
        summary["total"] += len(selected)
        summary["workers"][wid] = {
            "title": wcfg["title"],
            "total": len(selected),
            "wave1": len(w1_items),
            "wave2": len(w2_items),
            "f12": f12,
            "f8": f8,
            "by_sheet": sheet_quota,
        }
        print(f"{wid} ({wcfg['title']}): total={len(selected)} (W1={len(w1_items)}, W2={len(w2_items)}) [12f={f12}, 8f={f8}] {sheet_quota}")

    (OUT_BASE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGRAND TOTAL: {summary['total']} targets prepared across 8 workers!")

if __name__ == "__main__":
    main()
