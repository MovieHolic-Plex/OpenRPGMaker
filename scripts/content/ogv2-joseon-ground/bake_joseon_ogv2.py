#!/usr/bin/env python3
"""Bake all object-gen-v2 Joseon/Baram assets into `public/assets/joseon-baram/joseon-baram-chipset.png`
and `src/assets/joseonBaramTileset.json` (idempotent, deterministic slot layout starting at OGV2_BASE=16780):

1. Remasters base grass (tiles 0..3) in-place with calm Carbon Medium 64x64 grass crops.
2. Upgrades 11 existing Joseon outdoor autotile groups in-place to full 47-blob + 4x4 phaseVariants
   (river-water & moat-water get 4-frame @ 5fps gentle ripple animationStrips!).
3. Appends 9 brand-new 47-blob autotile groups (stone-on-forest, river-on-forest, crop-field,
   snow-field, frozen-ice, coral-seabed, haunted-soil, dungeon-flagstone, lava-basalt).
4. Appends all 36 Carbon Medium `object-gen-v2` structures/landmarks across 6 packs
   (port-harbor, mountain-village, temple-sanctuary, capital-street, sinsu-guilds, biomes-props)
   as first-class `structureKits` with 3/4 RPG passability & overhead roof priority.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))
import autotile_engine as AT  # noqa: E402

T = 16
COLS = 72
OGV2_BASE = 17100
WATER_FRAMES = 4
WATER_FPS = 5

CHIPSET_PNG = ROOT / "public" / "assets" / "joseon-baram" / "joseon-baram-chipset.png"
TILESET_JSON = ROOT / "src" / "assets" / "joseonBaramTileset.json"
SHEET_JSON = ROOT / "src" / "assets" / "joseonBaramSheet.json"
AT_ROOT = ROOT / "tiledata" / "joseon-ogv2" / "terrains-autotile" / "autotile"
GRASS_64 = ROOT / "tiledata" / "joseon-ogv2" / "terrains-nature" / "pieces" / "js-trn-grass.png"

OBJECT_PACKS = [
    ("port-harbor", "항구·나루터", [
        ("js-ogv2-port-sailship", "조선 범선·판옥선", "landmark", ["항구", "배", "범선", "판옥선"]),
        ("js-ogv2-port-pier", "나루터 목조 선착장", "prop", ["항구", "나루터", "선착장", "다리"]),
        ("js-ogv2-port-fish-stall", "어시장 생선 좌판", "prop", ["항구", "시장", "좌판", "상점"]),
        ("js-ogv2-port-fish-rack", "생선 건조대", "prop", ["항구", "건조대", "소품"]),
        ("js-ogv2-port-beacon-tower", "해안 봉수대·등대", "landmark", ["항구", "봉수대", "등대", "탑"]),
        ("js-ogv2-port-net-stand", "어망 건조대", "prop", ["항구", "어망", "소품"]),
    ]),
    ("mountain-village", "산촌·화전마을", [
        ("js-ogv2-mtn-shingle-hut", "너와집·산촌 민가", "building", ["산촌", "민가", "너와집", "건물"]),
        ("js-ogv2-mtn-charcoal-kiln", "산골 숯가마", "prop", ["산촌", "숯가마", "생산", "소품"]),
        ("js-ogv2-mtn-herb-rack", "약초·곶감 건조대", "prop", ["산촌", "약초", "건조대", "소품"]),
        ("js-ogv2-mtn-oxcart", "조선 달구지·우마차", "prop", ["산촌", "수레", "달구지", "소품"]),
        ("js-ogv2-mtn-post-stable", "역참 마구간", "building", ["산촌", "역참", "마구간", "건물"]),
        ("js-ogv2-mtn-rope-bridge", "계곡 출렁다리", "prop", ["산촌", "다리", "계곡"]),
    ]),
    ("temple-sanctuary", "산사·사찰·성소", [
        ("js-ogv2-tpl-buddha-shrine", "산사 대웅전", "building", ["사찰", "절", "대웅전", "건물", "단청"]),
        ("js-ogv2-tpl-iljumun", "사찰 일주문", "landmark", ["사찰", "일주문", "문", "랜드마크"]),
        ("js-ogv2-tpl-bell-pavilion", "범종각", "building", ["사찰", "범종각", "종루", "건물"]),
        ("js-ogv2-tpl-pagoda5", "오층 석탑", "landmark", ["사찰", "석탑", "탑", "랜드마크"]),
        ("js-ogv2-tpl-lotus-lantern", "연등 석등", "prop", ["사찰", "연등", "등롱", "소품"]),
        ("js-ogv2-tpl-sacred-tree", "사찰 당산나무", "landmark", ["사찰", "당산나무", "신목", "나무"]),
    ]),
    ("capital-street", "도성·육의전·관아", [
        ("js-ogv2-cap-apothecary", "도성 한약방", "building", ["도성", "상점", "약방", "건물"]),
        ("js-ogv2-cap-lantern-arch", "도성 청사초롱 아치", "landmark", ["도성", "아치", "청사초롱", "랜드마크"]),
        ("js-ogv2-cap-mask-stage", "탈춤·남사당 마당무대", "landmark", ["도성", "무대", "광장", "랜드마크"]),
        ("js-ogv2-cap-palanquin", "양반 가마", "prop", ["도성", "가마", "탈것", "소품"]),
        ("js-ogv2-cap-side-giwa", "측면 기와집 행랑", "building", ["도성", "기와집", "측면", "건물"]),
        ("js-ogv2-cap-side-thatch", "측면 초가집", "building", ["도성", "초가집", "측면", "건물"]),
    ]),
    ("sinsu-guilds", "4신수 신전·직업 도장", [
        ("js-ogv2-shrine-cheongryong", "청룡 신전", "landmark", ["신전", "청룡", "4신수", "동쪽", "랜드마크"]),
        ("js-ogv2-shrine-baekho", "백호 신전", "landmark", ["신전", "백호", "4신수", "서쪽", "랜드마크"]),
        ("js-ogv2-shrine-jujak", "주작 신전", "landmark", ["신전", "주작", "4신수", "남쪽", "랜드마크"]),
        ("js-ogv2-shrine-hyeonmu", "현무 신전", "landmark", ["신전", "현무", "4신수", "북쪽", "랜드마크"]),
        ("js-ogv2-guild-martial", "무관 도장 (전사·도적)", "building", ["길드", "도장", "전사", "도적", "건물"]),
        ("js-ogv2-guild-arcane", "선관 도장 (주술사·도사)", "building", ["길드", "도장", "주술사", "도사", "건물"]),
    ]),
    ("biomes-props", "사냥굴·흉가·극지방·용궁", [
        ("js-ogv2-biome-haunted-house", "조선 흉가 폐가", "building", ["흉가", "폐가", "유령굴", "건물", "던전"]),
        ("js-ogv2-biome-bone-altar", "해골굴 보스 제단", "landmark", ["해골굴", "보스", "제단", "던전"]),
        ("js-ogv2-biome-ice-igloo", "극지방 얼음 움막", "building", ["극지방", "설원", "얼음", "건물"]),
        ("js-ogv2-biome-dragon-gate", "용궁 산호 패루", "landmark", ["용궁", "해저", "산호", "문", "랜드마크"]),
        ("js-ogv2-biome-dungeon-stairs", "사냥굴 1~10굴 계단 입구", "prop", ["사냥굴", "동굴", "계단", "입구", "던전"]),
        ("js-ogv2-biome-seonang-tree", "대형 성황당 부활 신목", "landmark", ["성황당", "부활", "신목", "랜드마크"]),
    ]),
]

PASS_ALL = {"up": True, "down": True, "left": True, "right": True}
PASS_NONE = {"up": False, "down": False, "left": False, "right": False}


def make_water_frames(img: Image.Image, n_frames: int = WATER_FRAMES, is_border: bool = False) -> list[Image.Image]:
    """Generate subtle 4-frame horizontal water ripple drift while keeping non-water banks stationary!"""
    if not is_border:
        # Pure water inner tile: toroidal horizontal shift by 1px per frame (smooth gentle current)
        frames = []
        w, h = img.size
        for f in range(n_frames):
            shift = (f * 2) % w
            fr = Image.new("RGBA", (w, h))
            fr.paste(img.crop((0, 0, w - shift, h)), (shift, 0))
            if shift > 0:
                fr.paste(img.crop((w - shift, 0, w, h)), (0, 0))
            frames.append(fr)
        return frames
    # Border tile: only shift blue/teal water pixels horizontally inside the water mask!
    w, h = img.size
    src = img.load()
    water_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            # Blue/teal water pixels have noticeably higher blue than red
            if a == 255 and b > r + 10:
                water_mask[y][x] = True
    frames = [img.copy()]
    for f in range(1, n_frames):
        fr = img.copy()
        dst = fr.load()
        shift = f
        for y in range(h):
            # Collect contiguous water pixel spans on row y and cycle them gently
            x = 0
            while x < w:
                if not water_mask[y][x]:
                    x += 1
                    continue
                x0 = x
                while x < w and water_mask[y][x]:
                    x += 1
                span = x - x0
                if span >= 4:
                    row_px = [src[x0 + i, y] for i in range(span)]
                    for i in range(span):
                        dst[x0 + i, y] = row_px[(i - shift) % span]
        frames.append(fr)
    return frames


def main() -> None:
    jb = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    old_sheet = Image.open(CHIPSET_PNG).convert("RGBA")

    # Truncate any previous ogv2 bake cleanly so script is 100% idempotent
    base_n = min(OGV2_BASE, jb["count"])
    passability = jb["passability"][:base_n]
    priority = jb["priority"][:base_n]
    terrain = jb["terrain"][:base_n]
    tile_meta = jb["tileMeta"][:base_n]
    animation_strips = [s for s in (jb.get("animationStrips") or []) if s["baseTile"] < base_n]
    structure_kits = [k for k in jb["structureKits"] if not k["id"].startswith("jb-ogv2-")]
    tile_groups = [g for g in (jb.get("tileGroups") or []) if not g["id"].startswith("jb:ogv2_")]
    autotile_groups = [g for g in jb["autotileGroups"] if not g["id"].startswith("jb_ogv2_")]

    # Buffer of new 16x16 tiles appended starting at tile ID `base_n`
    new_tiles: list[Image.Image] = []

    def alloc_tile(im: Image.Image, label: str, desc: str, tags: list[str], *, solid: bool, prio: str = "lower", layer: str = "lower", passage: str | None = None, terr: int = 0) -> int:
        assert prio in ("lower", "upper"), f"Invalid priority: {prio}"
        tid = base_n + len(new_tiles)
        new_tiles.append(im)
        passability.append(dict(PASS_NONE if solid else PASS_ALL))
        priority.append(prio)
        terrain.append(terr)
        eff_passage = passage if passage is not None else ("solid" if solid else ("star" if prio == "upper" else "passable"))
        tile_meta.append({
            "label": label,
            "description": desc,
            "tags": tags,
            "defaultLayer": layer,
            "passage": eff_passage,
            "source": "bundled-default",
        })
        return tid

    def alloc_anim4(frames: list[Image.Image], label: str, desc: str, tags: list[str], *, solid: bool) -> int:
        first_tid = -1
        for fi, fr in enumerate(frames):
            tid = alloc_tile(fr, f"{label} f{fi}", desc, tags, solid=solid, prio="lower", layer="lower")
            if fi == 0:
                first_tid = tid
        animation_strips.append({"baseTile": first_tid, "frames": len(frames), "fps": WATER_FPS})
        return first_tid

    # 1. Bake all 19 47-blob autotile sets (allocating 16 inner bodies + 46 border masks each)
    # Water slugs get 4-frame animation strips!
    WATER_SLUGS = {"river-water", "river-water-forest", "moat-water"}
    SOLID_SLUGS = {"river-water", "river-water-forest", "moat-water", "mountain-rock"}

    AUTOTILE_SPECS = [
        # (slug, ko_name, desc, tags, upgrade_existing_ids, new_group_id)
        ("dirt-road", "조선 황토 흙길 (리마스터 47-Blob)", "차분한 저대비 황토 흙길(47-블롭 + 4×4 심리스).", ["조선", "흙길", "도로", "오토타일"], ["jb_road16_autotile", "jb_road64_autotile"], None),
        ("courtyard", "조선 마당 다짐흙 (리마스터 47-Blob)", "한옥 안마당 다짐흙 바닥(47-블롭 + 4×4 심리스).", ["조선", "마당", "다짐흙", "오토타일"], ["jb_yard16_autotile", "jb_yard64_autotile"], None),
        ("stone-avenue", "국내성 화강암 박석길 (리마스터 47-Blob)", "화강암 박석 대로(47-블롭 + 4×4 심리스).", ["조선", "돌길", "석판", "국내성", "오토타일"], ["jb_slab_edge16_autotile"], None),
        ("palace-court", "궁궐 어도·박석마당 (리마스터 47-Blob)", "궁궐 정전 어도와 박석 마당(47-블롭 + 4×4 심리스).", ["조선", "궁궐", "어도", "오토타일"], ["jb_palace_court16_autotile"], None),
        ("river-water", "조선 강·연못 (리마스터 47-Blob·애니)", "3/4 자연 강둑과 4프레임 잔물결 조선 강물.", ["조선", "강", "연못", "물", "오토타일"], ["jb_water47_autotile"], None),
        ("moat-water", "국내성 성곽 해자 (리마스터 47-Blob·애니)", "석축 제방과 4프레임 잔물결 성곽 해자물.", ["조선", "해자", "성곽", "물", "오토타일"], ["jb_water47g_autotile"], None),
        ("rice-paddy", "조선 모내기 논 (리마스터 47-Blob)", "논두렁과 모내기 수면(47-블롭 + 4×4 심리스).", ["조선", "논", "농경", "오토타일"], ["jb_rice16_autotile"], None),
        ("crop-field", "조선 이랑 밭 (리마스터 47-Blob)", "고랑이 패인 조선 밭 바닥(47-블롭 + 4×4 심리스).", ["조선", "밭", "농경", "오토타일"], ["jb_paddy16_autotile"], "jb_ogv2_crop47_autotile"),
        ("forest-leaf", "사냥터 숲 낙엽바닥 (리마스터 47-Blob)", "짙은 숲속 낙엽과 이끼 바닥(47-블롭 + 4×4 심리스).", ["조선", "숲", "낙엽", "사냥터", "오토타일"], ["jb_fld_forest32_autotile"], None),
        ("tall-reed", "사냥터 갈대·억새 (리마스터 47-Blob)", "야외 사냥터 억새·갈대 수풀 바닥(47-블롭 + 4×4 심리스).", ["조선", "갈대", "억새", "사냥터", "오토타일"], ["jb_fld_tall32_autotile"], None),
        ("mountain-rock", "산악 암반 절벽 (리마스터 47-Blob)", "산악 사냥터 회색 암반 윗면(47-블롭 + 4×4 심리스).", ["조선", "바위", "암반", "산악", "오토타일"], ["jb_fld_rock32_autotile"], None),
        # Brand-new 47-blob biome groups
        ("stone-avenue-forest", "숲속 화강암 돌길 (47-Blob)", "어두운 숲 바닥 위에 초록 테두리 없이 자연스럽게 깔리는 화강암 돌길.", ["조선", "돌길", "숲", "오토타일"], [], "jb_ogv2_stone_forest47_autotile"),
        ("river-water-forest", "숲속 계곡 강물 (47-Blob·애니)", "숲 낙엽 바닥과 자연스럽게 어우러지는 4프레임 계곡 강물.", ["조선", "강", "계곡", "숲", "물", "오토타일"], [], "jb_ogv2_river_forest47_autotile"),
        ("snow-field", "극지방 설원 눈밭 (47-Blob)", "바람의 나라 극지방·북방 설원 눈밭(47-블롭 + 4×4 심리스).", ["조선", "바람", "극지방", "설원", "눈", "오토타일"], [], "jb_ogv2_snow47_autotile"),
        ("frozen-ice", "극지방 빙판 (47-Blob)", "극지방 얼어붙은 호수·빙판 바닥(47-블롭 + 4×4 심리스).", ["조선", "바람", "극지방", "빙판", "얼음", "오토타일"], [], "jb_ogv2_ice47_autotile"),
        ("coral-seabed", "용궁 해저 모래바닥 (47-Blob)", "용궁 수중 모래와 물결 빛 바닥(47-블롭 + 4×4 심리스).", ["조선", "바람", "용궁", "해저", "모래", "오토타일"], [], "jb_ogv2_coral47_autotile"),
        ("haunted-soil", "흉가·유령굴 저주받은 흙 (47-Blob)", "흉가와 유령굴 주변의 어두운 저주 토양(47-블롭 + 4×4 심리스).", ["조선", "바람", "흉가", "유령굴", "던전", "오토타일"], [], "jb_ogv2_haunted47_autotile"),
        ("dungeon-flagstone", "해골굴·지하묘지 석판 (47-Blob)", "이끼 낀 고대 해골굴·지하묘지 석판 바닥(47-블롭 + 4×4 심리스).", ["조선", "바람", "해골굴", "던전", "석판", "오토타일"], [], "jb_ogv2_dungflag47_autotile"),
        ("lava-basalt", "화산·지옥굴 현무암 (47-Blob)", "열기 틈새가 은은한 화산·지옥굴 현무암 바닥(47-블롭 + 4×4 심리스).", ["조선", "바람", "화산", "지옥굴", "현무암", "오토타일"], [], "jb_ogv2_lava47_autotile"),
    ]

    at_by_id = {g["id"]: g for g in autotile_groups}
    upgraded_count = 0
    added_at_count = 0

    for slug, ko_name, desc, tags, upgrade_ids, new_gid in AUTOTILE_SPECS:
        sdir = AT_ROOT / slug
        is_water = slug in WATER_SLUGS
        is_solid = slug in SOLID_SLUGS

        bodies_tids: list[int] = []
        for idx in range(16):
            im = Image.open(sdir / f"inner_{idx:02d}.png").convert("RGBA")
            if is_water:
                tid = alloc_anim4(make_water_frames(im, WATER_FRAMES, is_border=False), f"{ko_name} 속칸{idx}", desc, tags, solid=is_solid)
            else:
                tid = alloc_tile(im, f"{ko_name} 속칸{idx}", desc, tags, solid=is_solid)
            bodies_tids.append(tid)

        tmap: dict[int, int] = {255: bodies_tids[0]}
        for m in AT.CANON:
            if m == 255:
                continue
            im = Image.open(sdir / f"mask_{m:03d}.png").convert("RGBA")
            if is_water:
                tid = alloc_anim4(make_water_frames(im, WATER_FRAMES, is_border=True), f"{ko_name} m{m}", desc, tags, solid=is_solid)
            else:
                tid = alloc_tile(im, f"{ko_name} m{m}", desc, tags, solid=is_solid)
            tmap[m] = tid

        members = sorted(set(bodies_tids) | set(tmap.values()))
        variant_map = {str(m): tmap[AT.canon(m)] for m in range(256)}
        phase_variants = {
            "w": 4,
            "h": 4,
            "maps": [{"255": bodies_tids[p]} for p in range(16)],
        }

        for uid in upgrade_ids:
            if uid in at_by_id:
                old_g = at_by_id[uid]
                old_members = set(old_g.get("memberTileIds") or [])
                old_connects = set(old_g.get("connectTileIds") or [])
                # Keep original old_g["name"] so existing material lookups remain 100% compatible!
                old_g["neighborhood"] = 8
                old_g["memberTileIds"] = members
                old_g["connectTileIds"] = sorted(old_members | old_connects | set(members))
                old_g["variantMap"] = variant_map
                old_g["interiorVariants"] = [bodies_tids]
                old_g["phaseVariants"] = phase_variants
                old_g["layer"] = "lower"
                old_g["edgeConnects"] = True
                old_g["outsideConnects"] = True
                # Also update matching existing tileGroups whose tileIds pointed to old_members so fill_region uses new 47-blob tiles!
                ordered_new = bodies_tids + [tmap[m] for m in AT.CANON if m != 255]
                for tg in tile_groups:
                    tg_tids = tg.get("tileIds") or []
                    if tg_tids and any(t in old_members for t in tg_tids):
                        tg["tileIds"] = ordered_new
                upgraded_count += 1

        if new_gid:
            autotile_groups.append({
                "id": new_gid,
                "name": ko_name,
                "neighborhood": 8,
                "memberTileIds": members,
                "connectTileIds": list(members),
                "variantMap": variant_map,
                "interiorVariants": [bodies_tids],
                "phaseVariants": phase_variants,
                "layer": "lower",
                "edgeConnects": True,
                "outsideConnects": True,
            })
            tile_groups.append({
                "id": f"jb:ogv2_{slug.replace('-', '_')}",
                "name": ko_name,
                "role": "water" if is_water else "terrain",
                "source": "bundled-default",
                "tileIds": bodies_tids + [tmap[m] for m in AT.CANON if m != 255],
                "defaultLayer": "lower",
                "confidence": "high",
                "description": f"{desc} 대표 속칸 {bodies_tids[0]}.",
                "placementRules": "지나갈 수 없는 수역." if is_water else "아래층 지형 채우기.",
                "tags": tags,
            })
            added_at_count += 1

    # 2. Bake all 36 object-gen-v2 structures/landmarks as multi-tile structureKits
    baked_kits = 0
    for pack_dir, pack_ko, items in OBJECT_PACKS:
        pdir = ROOT / "tiledata" / "joseon-ogv2" / pack_dir / "pieces"
        for stem, ko_name, role, tags in items:
            png = pdir / f"{stem}.png"
            im = Image.open(png).convert("RGBA")
            w_px, h_px = im.size
            assert w_px % T == 0 and h_px % T == 0, f"{stem} not 16px grid: {im.size}"
            gw, gh = w_px // T, h_px // T

            # Determine 3/4 RPG overhead canopy rows (top ~40% of tall buildings/trees/gates are walkable overhead!)
            is_bridge = "bridge" in stem or "pier" in stem
            is_stairs = "stairs" in stem
            overhead_rows = 0 if (is_bridge or is_stairs) else (2 if gh >= 5 else (1 if gh >= 3 else 0))

            rows = []
            grid_chars = []
            for gy in range(gh):
                up_row = []
                row_chars = []
                for gx in range(gw):
                    cell = im.crop((gx * T, gy * T, (gx + 1) * T, (gy + 1) * T))
                    alpha_ext = cell.getchannel("A").getextrema()
                    if alpha_ext == (0, 0):
                        up_row.append(-1)
                        row_chars.append(".")
                        continue
                    is_overhead = gy < overhead_rows and not is_bridge and not is_stairs
                    is_walkable = is_bridge or is_stairs or is_overhead
                    # Matches build-joseon-tileset.py: F (walkable floor/bridge/stairs) -> lower/passable,
                    # C (overhead canopy ★) -> upper/star, X (solid object body) -> upper/solid.
                    prio = "lower" if (is_bridge or is_stairs) else "upper"
                    passage = "star" if is_overhead else ("passable" if is_walkable else "solid")
                    tid = alloc_tile(
                        cell,
                        f"{ko_name} ({gx},{gy})",
                        f"조선·바람 {pack_ko} · {ko_name} ({gw}×{gh})",
                        ["조선", "바람", pack_ko, role, *tags],
                        solid=not is_walkable,
                        prio=prio,
                        layer="upper",
                        passage=passage,
                    )
                    up_row.append(tid)
                    row_chars.append("C" if is_overhead else ("F" if is_walkable else "X"))
                rows.append({"tiles": [-1] * gw, "upperTiles": up_row})
                grid_chars.append("".join(row_chars))

            kit_id = "jb-" + stem.removeprefix("js-")
            structure_kits.append({
                "id": kit_id,
                "kind": "section",
                "name": f"{ko_name} {gw}×{gh}",
                "width": gw,
                "height": gh,
                "tileSize": T,
                "rows": rows,
                "learnedFrom": "ogv2-carbon-medium",
                "ai": {
                    "description": f"조선(바람의나라풍) {pack_ko} · {ko_name} ({gw}×{gh}). 칸 통행 격자(위→아래, X 막힘/C 처마★/F 걸음/. 비움): {'/'.join(grid_chars)}.",
                    "placementRules": "땅 위에 윗층으로 찍는다. 아래층 바닥은 그대로 유지된다.",
                    "tags": ["조선", "바람", pack_ko, role, *tags],
                    "role": role,
                },
            })
            baked_kits += 1

    # 3. Compose updated chipset PNG (in-place remaster grass tiles 0..3 + append new tiles)
    total_tiles = base_n + len(new_tiles)
    total_rows = (total_tiles + COLS - 1) // COLS
    new_h = total_rows * T
    assert new_h <= 8192, f"Sheet height {new_h}px exceeds WebGL 8192px limit!"

    out_sheet = Image.new("RGBA", (COLS * T, new_h), (0, 0, 0, 0))
    # Copy existing base tiles 0..base_n-1
    old_rows = (base_n + COLS - 1) // COLS
    out_sheet.paste(old_sheet.crop((0, 0, COLS * T, min(old_sheet.height, old_rows * T))), (0, 0))

    # In-place remaster base grass tiles 0..3 with calm Carbon Medium 64x64 grass
    grass_img = Image.open(GRASS_64).convert("RGBA")
    grass_crops = [
        grass_img.crop((0, 0, 16, 16)),
        grass_img.crop((16, 0, 32, 16)),
        grass_img.crop((0, 16, 16, 32)),
        grass_img.crop((16, 16, 32, 32)),
    ]
    for gi, gc in enumerate(grass_crops):
        out_sheet.paste(gc, (gi * T, 0))

    # Paste appended tiles starting at base_n
    for offset, tim in enumerate(new_tiles):
        tid = base_n + offset
        r, c = divmod(tid, COLS)
        out_sheet.paste(tim, (c * T, r * T))

    out_sheet.save(CHIPSET_PNG, optimize=True)

    # 4. Write updated joseonBaramTileset.json
    jb["count"] = total_tiles
    jb["passability"] = passability
    jb["priority"] = priority
    jb["terrain"] = terrain
    jb["tileMeta"] = tile_meta
    jb["animationStrips"] = animation_strips
    jb["structureKits"] = structure_kits
    jb["tileGroups"] = tile_groups
    jb["autotileGroups"] = autotile_groups

    TILESET_JSON.write_text(json.dumps(jb, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SHEET_JSON.write_text(json.dumps({"count": total_tiles, "tilesPerRow": COLS}, separators=(",", ":")) + "\n", encoding="utf-8")

    print(f"BAKED OK!")
    print(f"  Chipset PNG   : {out_sheet.size} ({total_rows} rows <= 512 WebGL max)")
    print(f"  Total tiles   : {total_tiles} (base={base_n} + new={len(new_tiles)})")
    print(f"  Autotiles     : {len(autotile_groups)} total (upgraded={upgraded_count}, new={added_at_count})")
    print(f"  Anim strips   : {len(animation_strips)} (4f @ {WATER_FPS}fps water ripples)")
    print(f"  StructureKits : {len(structure_kits)} total (new ogv2={baked_kits})")


if __name__ == "__main__":
    main()
