#!/usr/bin/env python3
"""Master generator & strict mechanical verifier for `tiledata/beodeul-town-life/`:
  - 36 base kits across `btl_b01..btl_b05` (12 trio v1 anchors + 24 standalone town/harbor living props)
  - 24 sibling `-v2`/`-v3` (`variantScope: "site"`) kits across `btl_v01..btl_v03`
  - 4-frame (`Frame 0` + `f1..f3`) ambient animations under `tiledata/beodeul-town-life/animations/`
  - Strict verification: `pv=0, av=0, #000000=0px` against `harness/building-gen/palettes/beodeul-city.json`,
    craft check (`dk<=0.85, fl<=0.45`), and 100% `fitsWhereBaseFits` 16x16 cell-mask lock!
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts" / "content") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts" / "content"))
if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import verify_sprite  # noqa: E402

from beodeul_town_life.common import ALLOWED_RGB, PALETTE_PATH, clip_to_cells, occupied_cells  # noqa: E402
from beodeul_town_life import standalones_a as SA  # noqa: E402
from beodeul_town_life import standalones_b as SB  # noqa: E402
from beodeul_town_life import standalones_c as SC  # noqa: E402
from beodeul_town_life import trios_a as TA  # noqa: E402
from beodeul_town_life import trios_b as TB  # noqa: E402

OUT_DIR = ROOT / "tiledata" / "beodeul-town-life"
ANIM_DIR = OUT_DIR / "animations"
QA_DIR = OUT_DIR / "qa"
T = 16

# 12 [v1·v2·v3] Trios -> 36 kits (12 base in btl_b01, 24 variants in btl_v01..btl_v03)
TRIO_SPECS: list[dict] = [
    {
        "id": "bd-life-forge-hearth-coal",
        "nameKo": "버들 대장간 풀무 석조화로",
        "w": 2,
        "h": 2,
        "fps": 5.0,
        "modes": ["fire"],
        "fn": TA.draw_forge_hearth_coal,
        "brief": "3/4 ashlar blacksmith forge hearth with side leather-and-oak bellows, iron tongs, and glowing red-gold coal fire.",
    },
    {
        "id": "bd-life-laundry-breeze-line",
        "nameKo": "버들 뒷골목 바람 빨랫줄",
        "w": 3,
        "h": 2,
        "fps": 3.0,
        "modes": ["breeze_cloth"],
        "fn": TA.draw_laundry_breeze_line,
        "brief": "3/4 back-alley timber clothes-posts strung with fluttering linen sheets, tunics, and wash basket below.",
    },
    {
        "id": "bd-life-brazier-iron-fire",
        "nameKo": "버들 성문 무쇠 화톳불화로",
        "w": 1,
        "h": 2,
        "fps": 5.0,
        "modes": ["fire"],
        "fn": TA.draw_brazier_iron_fire,
        "brief": "3/4 wrought-iron gate & plaza fire brazier on stone plinth cradling roaring golden flames and rising sparks.",
    },
    {
        "id": "bd-life-harbor-beacon-post",
        "nameKo": "버들 부두 석조 등불기둥",
        "w": 1,
        "h": 3,
        "fps": 3.0,
        "modes": ["lantern_glow"],
        "fn": TA.draw_harbor_beacon_post,
        "brief": "3/4 harbor limestone & timber pier beacon pillar suspending a warm glowing brass lantern.",
    },
    {
        "id": "bd-life-harbor-mooring-buoy",
        "nameKo": "버들 항구 물결 계류부표",
        "w": 2,
        "h": 2,
        "fps": 3.0,
        "modes": ["water_bob"],
        "fn": TA.draw_harbor_mooring_buoy,
        "brief": "3/4 harbor mooring buoy bobbing gently inside concentric teal-and-foam water ripples.",
    },
    {
        "id": "bd-life-guild-banner-pole",
        "nameKo": "버들 왕도 길드 문장깃대",
        "w": 1,
        "h": 3,
        "fps": 4.0,
        "modes": ["banner_wave"],
        "fn": TA.draw_guild_banner_pole,
        "brief": "3/4 brass-finial guild banner pole on carved stone plinth flying an embroidered swallowtail pennant.",
    },
    {
        "id": "bd-life-planter-flowerbox",
        "nameKo": "버들 석조 거리 꽃화단상자",
        "w": 2,
        "h": 1,
        "fps": 2.0,
        "modes": ["micro_life"],
        "fn": TB.draw_planter_flowerbox,
        "brief": "3/4 street planter flowerbox bursting with layered blossoms and a fluttering golden-cream butterfly.",
    },
    {
        "id": "bd-life-cargo-crate-cluster",
        "nameKo": "버들 상단 낙인 화물상자묶음",
        "w": 2,
        "h": 2,
        "fps": None,
        "modes": [],
        "fn": TB.draw_cargo_crate_cluster,
        "brief": "3/4 harbor merchant cargo cluster of iron-cornered wooden crates with wax guild brands, tied burlap sacks, and rope.",
    },
    {
        "id": "bd-life-oak-barrel-trio",
        "nameKo": "버들 양조장 참나무 오크통묶음",
        "w": 2,
        "h": 2,
        "fps": None,
        "modes": [],
        "fn": TB.draw_oak_barrel_trio,
        "brief": "3/4 tavern & brewery grouping of iron-hooped oak casks and wax-sealed glazed wine amphora.",
    },
    {
        "id": "bd-life-stall-market-produce",
        "nameKo": "버들 줄무늬차양 청과장터좌판",
        "w": 3,
        "h": 2,
        "fps": 3.0,
        "modes": ["awning_breeze"],
        "fn": TB.draw_stall_market_produce,
        "brief": "3/4 open market produce & bakery counter under a striped sunshade with breezy scalloped valance fringe.",
    },
    {
        "id": "bd-life-stall-harbor-fish",
        "nameKo": "버들 어시장 생선얼음좌판",
        "w": 3,
        "h": 2,
        "fps": 3.0,
        "modes": ["awning_ice"],
        "fn": TB.draw_stall_harbor_fish,
        "brief": "3/4 harbor fishmonger counter with fresh catch on glinting crushed ice, salt barrel, and striped sunshade.",
    },
    {
        "id": "bd-life-fence-garden-post",
        "nameKo": "버들 덩굴꽃 마을목책돌담",
        "w": 2,
        "h": 1,
        "fps": None,
        "modes": [],
        "fn": TB.draw_fence_garden_post,
        "brief": "3/4 flowering ivy-draped village timber rail & carved limestone boundary post.",
    },
]

# 24 Standalone Living Town/Harbor Focal Props -> btl_b02..btl_b05 (6 per batch)
STANDALONE_SPECS: list[dict] = [
    {
        "id": "bd-life-bakery-brick-oven",
        "nameKo": "버들 빵집 벽돌화덕굴뚝",
        "w": 2,
        "h": 3,
        "fps": 4.0,
        "modes": ["fire", "smoke"],
        "fn": SA.draw_bakery_brick_oven,
        "brief": "3/4 domed terracotta-brick outdoor baker's oven with smoking chimney, glowing firebox, and wooden bread peel.",
    },
    {
        "id": "bd-life-mill-waterwheel",
        "nameKo": "버들 방앗간 목조물레방아",
        "w": 3,
        "h": 3,
        "fps": 4.0,
        "modes": ["wheel_water"],
        "fn": SA.draw_mill_waterwheel,
        "brief": "3/4 turning oak mill waterwheel in a carved stone flume with upper aqueduct stream and churning splash foam.",
    },
    {
        "id": "bd-life-harbor-skiff-bob",
        "nameKo": "버들 항구 계류나룻배",
        "w": 3,
        "h": 2,
        "fps": 3.0,
        "modes": ["water_bob"],
        "fn": SA.draw_harbor_skiff_bob,
        "brief": "3/4 moored clinker-planked oak rowing skiff with stowed oars and bow lantern gently rocking in harbor ripples.",
    },
    {
        "id": "bd-life-plaza-lion-fountain",
        "nameKo": "버들 광장 사자상석조분수",
        "w": 3,
        "h": 3,
        "fps": 4.0,
        "modes": ["water"],
        "fn": SA.draw_plaza_lion_fountain,
        "brief": "3/4 tiered limestone town plaza fountain with central lion-head spout, arcing water jets, and shimmering basin.",
    },
    {
        "id": "bd-life-town-wash-trough",
        "nameKo": "버들 마을 석조샘물빨래터",
        "w": 2,
        "h": 2,
        "fps": 3.0,
        "modes": ["water"],
        "fn": SA.draw_town_wash_trough,
        "brief": "3/4 carved limestone spring wash-trough fed by a bronze spout with rippling water and wooden washboard.",
    },
    {
        "id": "bd-life-sign-tavern-ale",
        "nameKo": "버들 여관 맥주잔철제간판",
        "w": 1,
        "h": 2,
        "fps": 3.0,
        "modes": ["sign_sway"],
        "fn": SA.draw_sign_tavern_ale,
        "brief": "3/4 wrought-iron & oak signpost suspending a swaying frothy golden ale-mug tavern plaque.",
    },
    {
        "id": "bd-life-sign-potion-alch",
        "nameKo": "버들 연금술 물약병철제간판",
        "w": 1,
        "h": 2,
        "fps": 3.0,
        "modes": ["sign_sway", "glow"],
        "fn": SA.draw_sign_potion_alch,
        "brief": "3/4 wrought-iron signpost suspending a swaying, softly glowing cyan potion-flask apothecary emblem.",
    },
    {
        "id": "bd-life-sign-smithy-anvil",
        "nameKo": "버들 대장간 모루검철제간판",
        "w": 1,
        "h": 2,
        "fps": 3.0,
        "modes": ["sign_sway"],
        "fn": SA.draw_sign_smithy_anvil,
        "brief": "3/4 iron-banded timber signpost suspending a swaying crossed-sword & horn-anvil smithy emblem.",
    },
    {
        "id": "bd-life-apothecary-herb-rack",
        "nameKo": "버들 약초방 라벤더건조대",
        "w": 2,
        "h": 2,
        "fps": 2.0,
        "modes": ["breeze"],
        "fn": SB.draw_apothecary_herb_rack,
        "brief": "3/4 oak drying frame hung with gently swaying bundles of lavender, sage, and golden chamomile.",
    },
    {
        "id": "bd-life-fisherman-net-rack",
        "nameKo": "버들 어부 그물건조걸이",
        "w": 3,
        "h": 2,
        "fps": 2.0,
        "modes": ["breeze"],
        "fn": SB.draw_fisherman_net_rack,
        "brief": "3/4 harbor timber drying rack draped with swaying knotted hemp fishing nets, cork floats, and rope coils.",
    },
    {
        "id": "bd-life-potter-kiln-smoke",
        "nameKo": "버들 도공 테라코타가마",
        "w": 2,
        "h": 2,
        "fps": 4.0,
        "modes": ["fire", "smoke"],
        "fn": SB.draw_potter_kiln_smoke,
        "brief": "3/4 domed terracotta pottery kiln with glowing lower firebox vent, rising flue smoke wisps, and clay amphorae.",
    },
    {
        "id": "bd-life-apiary-bee-skep",
        "nameKo": "버들 밀짚 양봉벌집선반",
        "w": 2,
        "h": 2,
        "fps": 4.0,
        "modes": ["micro_life"],
        "fn": SB.draw_apiary_bee_skep,
        "brief": "3/4 coiled golden-straw beehive skeps on an oak stand with orbiting honeybees.",
    },
    {
        "id": "bd-life-pigeon-crumb-flock",
        "nameKo": "버들 광장 모이쪼는비둘기떼",
        "w": 2,
        "h": 2,
        "decal": True,
        "fps": 3.0,
        "modes": ["micro_life"],
        "fn": SB.draw_pigeon_crumb_flock,
        "brief": "Walkable 3/4 plaza cobble decal with scattered bread crumbs and three plump town pigeons bobbing to peck.",
    },
    {
        "id": "bd-life-cobble-rain-puddle",
        "nameKo": "버들 포석길 빗물웅덩이",
        "w": 2,
        "h": 2,
        "decal": True,
        "fps": 2.0,
        "modes": ["water"],
        "fn": SB.draw_cobble_rain_puddle,
        "brief": "Walkable 3/4 shallow rainwater puddle nestled among damp town cobbles with subtle sky-teal ripple shimmer.",
    },
    {
        "id": "bd-life-petal-wind-drift",
        "nameKo": "버들 돌길 바람꽃잎무더기",
        "w": 2,
        "h": 2,
        "decal": True,
        "fps": 2.0,
        "modes": ["breeze"],
        "fn": SB.draw_petal_wind_drift,
        "brief": "Walkable 3/4 town flagstone decal of pink-and-cream blossom petals drifting in a gentle breeze.",
    },
    {
        "id": "bd-life-campfire-traveler-pot",
        "nameKo": "버들 행상인 모닥불스튜솥",
        "w": 2,
        "h": 2,
        "fps": 5.0,
        "modes": ["fire", "smoke"],
        "fn": SB.draw_campfire_traveler_pot,
        "brief": "3/4 iron tripod suspending a bubbling cast-iron stew cauldron over a crackling stone-ring campfire.",
    },
    {
        "id": "bd-life-windmill-sail-post",
        "nameKo": "버들 농가 소형풍차기둥",
        "w": 2,
        "h": 3,
        "fps": 4.0,
        "modes": ["vane_spin"],
        "fn": SC.draw_windmill_sail_post,
        "brief": "3/4 compact farmstead timber-and-stone grain wind-pump post with four rotating canvas lattice sails.",
    },
    {
        "id": "bd-life-harbor-crane-pulley",
        "nameKo": "버들 부두 목조하역기중기",
        "w": 2,
        "h": 3,
        "fps": 2.0,
        "modes": ["hook_sway"],
        "fn": SC.draw_harbor_crane_pulley,
        "brief": "3/4 dockside heavy oak cargo hoist crane on masonry pier plinth with winch drum and swaying iron hook.",
    },
    {
        "id": "bd-life-bell-chapel-frame",
        "nameKo": "버들 마을 목조종루틀",
        "w": 2,
        "h": 3,
        "fps": 2.0,
        "modes": ["bell_glint"],
        "fn": SC.draw_bell_chapel_frame,
        "brief": "3/4 pitched-hood oak village bell-frame on stepped limestone plinth with glinting cast-bronze bell and pull-rope.",
    },
    {
        "id": "bd-life-alchemist-alembic-table",
        "nameKo": "버들 중정 구리증류실험대",
        "w": 2,
        "h": 2,
        "fps": 4.0,
        "modes": ["glow", "fire"],
        "fn": SC.draw_alchemist_alembic_table,
        "brief": "3/4 courtyard oak workbench topped with a copper gooseneck alembic retort bubbling cyan and gold.",
    },
    {
        "id": "bd-life-horse-water-hitch",
        "nameKo": "버들 마구간 말매기물구유",
        "w": 3,
        "h": 2,
        "fps": 3.0,
        "modes": ["water"],
        "fn": SC.draw_horse_water_hitch,
        "brief": "3/4 mortised oak horse hitching rail with swaying lead rope paired with a rippling stone water trough.",
    },
    {
        "id": "bd-life-street-musician-stand",
        "nameKo": "버들 거리악사 류트보면대",
        "w": 2,
        "h": 2,
        "fps": 3.0,
        "modes": ["breeze"],
        "fn": SC.draw_street_musician_stand,
        "brief": "3/4 wooden sheet-music stand with fluttering crimson ribbon, resting pear-bodied lute on stool, and coin hat.",
    },
    {
        "id": "bd-life-cart-flower-vendor",
        "nameKo": "버들 꽃장수 목조손수레",
        "w": 3,
        "h": 2,
        "fps": 2.0,
        "modes": ["breeze"],
        "fn": SC.draw_cart_flower_vendor,
        "brief": "3/4 two-wheeled spoked wooden handcart overflowing with colorful flower bouquets and swaying vendor ribbon.",
    },
    {
        "id": "bd-life-harbor-lobster-pots",
        "nameKo": "버들 항구 가재통발밧줄더미",
        "w": 2,
        "h": 2,
        "fps": None,
        "modes": [],
        "fn": SC.draw_harbor_lobster_pots,
        "brief": "3/4 dockside stack of woven wicker crab & lobster traps with funnel mouths, painted cork float, and coiled hawser.",
    },
]


def _render_contact_sheet(entries: list[tuple[str, Image.Image]], out_path: Path, scale: int = 4, cols: int = 6) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cell_w = 56 * scale
    cell_h = 56 * scale + 20
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (30, 32, 38, 255))
    dr = ImageDraw.Draw(sheet)
    for idx, (label, im) in enumerate(entries):
        gx, gy = idx % cols, idx // cols
        x0 = 8 + gx * cell_w
        y0 = 8 + gy * cell_h
        dr.rectangle([x0 + 2, y0 + 2, x0 + cell_w - 4, y0 + cell_h - 4], fill=(44, 47, 56, 255), outline=(76, 82, 96, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 6 + (48 * scale - up.height) // 2
        # 16px tile grid lines behind sprite
        for tx in range(0, up.width + 1, 16 * scale):
            dr.line([(px + tx, py), (px + tx, py + up.height)], fill=(58, 62, 74, 255))
        for ty in range(0, up.height + 1, 16 * scale):
            dr.line([(px, py + ty), (px + up.width, py + ty)], fill=(58, 62, 74, 255))
        sheet.alpha_composite(up, (px, py))
        dr.text((x0 + 6, y0 + cell_h - 16), label[-26:], fill=(220, 224, 232, 255))
    sheet.save(out_path)


def build_all() -> dict:
    assert len(TRIO_SPECS) == 12, f"Expected 12 trios, got {len(TRIO_SPECS)}"
    assert len(STANDALONE_SPECS) == 24, f"Expected 24 standalones, got {len(STANDALONE_SPECS)}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ANIM_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # Batch allocation:
    #   btl_b01: 12 trio base props (v1)
    #   btl_b02..btl_b05: 24 standalone focal props (6 per batch)
    #   btl_v01..btl_v03: 24 sibling variants (-v2, -v3 for the 12 trios, 8 per batch)
    batches: dict[str, dict] = {
        "btl_b01": {"title": "버들항 마을·항구 반복 생활소품 트리오 기준본 v1 (12종)", "items": []},
        "btl_b02": {"title": "버들항 화덕·물레방아·나룻배·분수·간판 생활기물 1 (6종)", "items": []},
        "btl_b03": {"title": "버들항 공방간판·약초·어망·가마·양봉 생활기물 2 (6종)", "items": []},
        "btl_b04": {"title": "버들항 광장데칼·행상모닥불·풍차·부두기중기 3 (6종)", "items": []},
        "btl_b05": {"title": "버들항 종루·연금실험대·마구간·악사·꽃수레·통발 4 (6종)", "items": []},
        "btl_v01": {"title": "버들항 생활소품 트리오 개체 변형 v2·v3 묶음 1 (8종)", "items": []},
        "btl_v02": {"title": "버들항 생활소품 트리오 개체 변형 v2·v3 묶음 2 (8종)", "items": []},
        "btl_v03": {"title": "버들항 생활소품 트리오 개체 변형 v2·v3 묶음 3 (8종)", "items": []},
    }

    anim_entries: dict[str, dict] = {}
    counts_by_mode: dict[str, int] = {}
    total_changing_cells = 0
    base_sheet_entries: list[tuple[str, Image.Image]] = []
    variant_sheet_entries: list[tuple[str, Image.Image]] = []
    anim_sheet_entries: list[tuple[str, Image.Image]] = []
    verified_png_count = 0

    def save_and_verify_kit(
        *,
        batch_name: str,
        iid: str,
        name_ko: str,
        w: int,
        h: int,
        brief: str,
        fps: float | None,
        modes: list[str],
        render_fn: Callable[[int], Image.Image],
        decal: bool = False,
        variant_of: str | None = None,
        base_png_rel: str | None = None,
        required_occ: set[tuple[int, int]] | None = None,
    ) -> set[tuple[int, int]]:
        nonlocal total_changing_cells, verified_png_count
        pdir = OUT_DIR / batch_name / "pieces"
        pdir.mkdir(parents=True, exist_ok=True)
        im0 = render_fn(0)
        if required_occ is not None:
            im0 = clip_to_cells(im0, required_occ)
        occ0 = occupied_cells(im0)
        expected_full = {(rx, ry) for ry in range(h) for rx in range(w)}
        assert occ0 == expected_full, f"{iid}: expected all {w}x{h} cells occupied, got {sorted(occ0)}"
        if required_occ is not None:
            assert occ0.issubset(required_occ), f"{iid}: violates fitsWhereBaseFits vs {variant_of}"

        png0 = pdir / f"{iid}.png"
        im0.save(png0)
        rep0 = verify_sprite(png0, ALLOWED_RGB, forbid_pure_black=True, check_craft=True)
        assert rep0.ok, f"{iid} failed verify_sprite: {rep0.errors}"
        verified_png_count += 1

        meta_entry: dict = {
            "id": iid,
            "nameKo": name_ko,
            "w": w,
            "h": h,
            "formClass": "C" if decal else "A",
            "brief": brief,
        }
        if decal:
            meta_entry["decal"] = True
        if variant_of:
            meta_entry["variantOf"] = variant_of
            meta_entry["variantScope"] = "site"
            if base_png_rel:
                meta_entry["basePng"] = base_png_rel
            variant_sheet_entries.append((iid, im0))
        else:
            base_sheet_entries.append((iid, im0))
        batches[batch_name]["items"].append(meta_entry)

        # Generate 4-frame animation (f1.png, f2.png, f3.png) when fps is specified
        if fps is not None and modes:
            arr0 = np.asarray(im0)
            frame_arrs: list[np.ndarray] = []
            kdir = ANIM_DIR / iid
            kdir.mkdir(parents=True, exist_ok=True)
            rel_frames: list[str] = []
            strip_im = Image.new("RGBA", (im0.width * 4 + 6, im0.height), (0, 0, 0, 0))
            strip_im.paste(im0, (0, 0))

            for fi in (1, 2, 3):
                im_f = clip_to_cells(render_fn(fi), occ0)
                occ_f = occupied_cells(im_f)
                assert occ_f.issubset(occ0), f"{iid} f{fi}: cell mask leaked outside base Frame 0!"
                fp = kdir / f"f{fi}.png"
                im_f.save(fp)
                rep_f = verify_sprite(fp, ALLOWED_RGB, forbid_pure_black=True, check_craft=True)
                assert rep_f.ok, f"{iid} f{fi} failed verify_sprite: {rep_f.errors}"
                verified_png_count += 1
                frame_arrs.append(np.asarray(im_f))
                rel_frames.append(str(fp.relative_to(OUT_DIR)))
                strip_im.paste(im_f, (fi * (im0.width + 2), 0))

            changing_cells: list[list[int]] = []
            cell_fps_map: dict[str, float] = {}
            for ry in range(h):
                for rx in range(w):
                    if (rx, ry) not in occ0:
                        continue
                    c0 = arr0[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]
                    if any(not np.array_equal(c0, fa[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]) for fa in frame_arrs):
                        changing_cells.append([rx, ry])
                        cell_fps_map[f"{rx},{ry}"] = float(fps)
            assert changing_cells, f"{iid}: declared animated ({fps}fps) but 0 cells changed across f1..f3!"
            total_changing_cells += len(changing_cells)
            for m in modes:
                counts_by_mode[m] = counts_by_mode.get(m, 0) + 1
            anim_entries[iid] = {
                "modes": modes,
                "fps": float(fps),
                "frames": 4,
                "tailFrames": rel_frames,
                "changingCells": changing_cells,
                "cellFps": cell_fps_map,
            }
            if not variant_of:
                anim_sheet_entries.append((f"{iid} ({fps:g}fps)", strip_im))
        return occ0

    # 1. Build 12 Trios: v1 into btl_b01, -v2/-v3 into btl_v01..btl_v03 (4 trios = 8 variants per v-batch)
    for t_idx, spec in enumerate(TRIO_SPECS):
        fn = spec["fn"]
        base_id = spec["id"]
        occ_base = save_and_verify_kit(
            batch_name="btl_b01",
            iid=base_id,
            name_ko=spec["nameKo"],
            w=spec["w"],
            h=spec["h"],
            brief=spec["brief"],
            fps=spec["fps"],
            modes=spec["modes"],
            render_fn=lambda f, _fn=fn: _fn(1, f),
        )
        v_batch = f"btl_v0{(t_idx // 4) + 1}"
        base_rel = f"btl_b01/pieces/{base_id}.png"
        for v_num, v_letter in ((2, "B"), (3, "C")):
            vid = f"{base_id}-v{v_num}"
            save_and_verify_kit(
                batch_name=v_batch,
                iid=vid,
                name_ko=f"{spec['nameKo']} (변형 {v_letter})",
                w=spec["w"],
                h=spec["h"],
                brief=(
                    f"Sibling individual variant {v_letter} of `{base_id}` ({spec['nameKo']}): "
                    f"DISTINCT town/harbor craft arrangement while preserving exact 3/4 scale, "
                    f"Beodeul material ramps, and occupied 16x16 cell mask of `{base_id}`. Base ref: {spec['brief']}"
                ),
                fps=spec["fps"],
                modes=spec["modes"],
                render_fn=lambda f, _fn=fn, _vn=v_num: _fn(_vn, f),
                variant_of=base_id,
                base_png_rel=base_rel,
                required_occ=occ_base,
            )

    # 2. Build 24 Standalones across btl_b02..btl_b05 (6 per batch)
    for s_idx, spec in enumerate(STANDALONE_SPECS):
        b_name = f"btl_b0{(s_idx // 6) + 2}"
        fn = spec["fn"]
        save_and_verify_kit(
            batch_name=b_name,
            iid=spec["id"],
            name_ko=spec["nameKo"],
            w=spec["w"],
            h=spec["h"],
            brief=spec["brief"],
            fps=spec["fps"],
            modes=spec["modes"],
            render_fn=lambda f, _fn=fn: _fn(f),
            decal=bool(spec.get("decal")),
        )

    total_kits = sum(len(b["items"]) for b in batches.values())
    assert total_kits == 60, f"Expected 60 total kits, got {total_kits}"

    catalog_doc = {
        "code": "BD_TOWN_LIFE",
        "slug": "beodeul_town_life",
        "nameKo": "버들항 중세 마을·항구 살아있는 생활소품 & 환경모션 팩 (60종 — 본체 36종 + 개체 변형 24종 + 4프레임 모션)",
        "count": total_kits,
        "palette": str(PALETTE_PATH.relative_to(ROOT)),
        "batches": batches,
    }
    (OUT_DIR / "catalog.json").write_text(json.dumps(catalog_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    anim_doc = {
        "schema": "oprn-beodeul-town-life-animations/1",
        "animatedKits": len(anim_entries),
        "changingCells": total_changing_cells,
        "tailTilesNeeded": total_changing_cells * 3,
        "countsByArchetype": counts_by_mode,
        "entries": anim_entries,
    }
    (ANIM_DIR / "manifest.json").write_text(json.dumps(anim_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Render QA contact sheets for visual inspection
    _render_contact_sheet(base_sheet_entries, QA_DIR / "sheet_base_4x.png", scale=4, cols=6)
    _render_contact_sheet(variant_sheet_entries, QA_DIR / "sheet_variants_4x.png", scale=4, cols=6)
    _render_contact_sheet(anim_sheet_entries[:18], QA_DIR / "sheet_anim_strips_2x.png", scale=2, cols=3)

    summary = {
        "totalKits": total_kits,
        "baseKits": 36,
        "variantKits": 24,
        "animatedKits": len(anim_entries),
        "tailFramePngs": len(anim_entries) * 3,
        "verifiedPngsTotal": verified_png_count,
        "changingCells": total_changing_cells,
        "tailTilesNeeded": total_changing_cells * 3,
    }
    print("[GENERATE OK]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_all()
