#!/usr/bin/env python3
"""Bake Beodeul v7 Fantasy Master Suite:
1) Into `public/assets/beodeul-city/beodeul-city-chipset.png` (`2048x8192`, `65,536` slots = exact WebGL 8192px ceiling)
   + `src/assets/beodeulCitySheet.json` + `src/assets/beodeulCityTileset.json` + `src/assets/beodeulModularHouseParts.json`:
   - 18 Fantasy Terrain & 8f Liquid Autotiles (`2,852` slots)
   - 64 Tile-Modular Building Sheets (`632` slots: 10 walls, 6 bands/parapets/arcades, 10 roofs w/ gables & valleys, 6 caps, 32 stamps)
   - 24 Multi-Frame Fantasy Indoor Furniture Kits (`340` slots, `bd-v7-in-*`)
   Total in `beodeul-city-chipset.png` = `3,824` / `4,515` v7-owned slots!
2) Into companion bundled sheet `public/assets/beodeul-fantasy/chipset.png` (`2048x352`, `128` cols x `22` rows = `2,816` slots)
   + `src/assets/beodeulFantasySheet.json` + `src/assets/beodeulFantasyCatalog.json`:
   - 66 Multi-Frame Outdoor/Dungeon World Kits (`bd-v7-kit-*`, `2,733` / `2,816` slots, 100% 128-col row-aligned strips!).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))

import object_gate as OG  # noqa: E402
import rtp_check  # noqa: E402
import autotile_engine as AT  # noqa: E402

T = 16
COLS = 128
NEW_CITY_COUNT = 65536  # 512 rows x 128 cols = 2048 x 8192px (exact WebGL 8192px ceiling)

OWNED_RANGES: list[tuple[int, int]] = [
    (37888, 38272),  #   384 row-aligned slots
    (60416, 60800),  #   384 row-aligned slots
    (61824, 65536),  # 3,712 row-aligned slots
]
INITIAL_SPARE_SINGLES: list[int] = list(range(37853, 37888))

WAIVER_ID = "owner-ogv2-beodeul-v7-fantasy-2026-12-01"
GATE_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

V7_DIR = ROOT / "tiledata" / "beodeul-ogv2-v7"
MOD_CONTRACT_PATH = ROOT / "scripts" / "content" / "ogv2-beodeul-v7" / "modular_contract.json"

CITY_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
CITY_SHEET_JSON = ROOT / "src" / "assets" / "beodeulCitySheet.json"
CITY_TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"
MOD_PARTS_JSON = ROOT / "src" / "assets" / "beodeulModularHouseParts.json"

FANTASY_DIR = ROOT / "public" / "assets" / "beodeul-fantasy"
FANTASY_PNG = FANTASY_DIR / "chipset.png"
FANTASY_SHEET_JSON = ROOT / "src" / "assets" / "beodeulFantasySheet.json"
FANTASY_CAT_JSON = ROOT / "src" / "assets" / "beodeulFantasyCatalog.json"

OPEN_PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID_PASS = {"up": False, "down": False, "left": False, "right": False}


class RowAlignedAllocator:
    def __init__(self, ranges: list[tuple[int, int]], initial_singles: list[int]) -> None:
        self.ranges = [[lo, hi] for lo, hi in ranges]
        self.r_idx = 0
        self.spare_singles = list(initial_singles)
        self.written = 0

    def alloc_strip(self, n_frames: int) -> int:
        while self.r_idx < len(self.ranges):
            cur, hi = self.ranges[self.r_idx]
            rem = COLS - (cur % COLS)
            if rem < n_frames:
                while cur % COLS != 0 and cur < hi:
                    self.spare_singles.append(cur)
                    cur += 1
                self.ranges[self.r_idx][0] = cur
            cur, hi = self.ranges[self.r_idx]
            if cur + n_frames <= hi:
                slot = cur
                self.ranges[self.r_idx][0] = cur + n_frames
                self.written += n_frames
                return slot
            while cur < hi:
                self.spare_singles.append(cur)
                cur += 1
            self.ranges[self.r_idx][0] = hi
            self.r_idx += 1
        raise RuntimeError(f"Out of row-aligned slots for strip({n_frames})")

    def alloc_single(self) -> int:
        if self.spare_singles:
            self.written += 1
            return self.spare_singles.pop(0)
        return self.alloc_strip(1)


def verify_all_waivers() -> None:
    for png in sorted((V7_DIR / "modular/frames").glob("*.png")):
        OG.require_pass(str(png), kind="structure", context="bundle", label=f"beodeul_city/v7/modular/{png.stem}")
    for png in sorted((V7_DIR / "terrains/pieces").glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v7/terrains/pieces/{png.stem}")
    for png in sorted((V7_DIR / "terrains/assembled").glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v7/terrains/assembled/{png.stem}")
    for png in sorted((V7_DIR / "kits/frames").glob("*.png")):
        OG.require_pass(str(png), kind="other", context="bundle", label=f"beodeul_city/v7/kits/{png.stem}")
    for png in sorted((V7_DIR / "interiors/frames").glob("*.png")):
        OG.require_pass(str(png), kind="other", context="bundle", label=f"beodeul_city/v7/interiors/{png.stem}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    verify_all_waivers()
    print("[bake-v7] All 845 PNG frames verified against object-gate bundle waiver!")

    ts = json.loads(CITY_TS_JSON.read_text(encoding="utf-8"))
    old_sheet = Image.open(CITY_PNG).convert("RGBA")
    new_h = (NEW_CITY_COUNT // COLS) * T
    assert new_h == 8192, f"Expected 8192px height, got {new_h}"

    sheet = Image.new("RGBA", (COLS * T, new_h), (0, 0, 0, 0))
    sheet.paste(old_sheet, (0, 0))

    # Extend ts arrays to 65,536
    while len(ts["passability"]) < NEW_CITY_COUNT:
        ts["passability"].append(dict(OPEN_PASS))
    while len(ts["priority"]) < NEW_CITY_COUNT:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < NEW_CITY_COUNT:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < NEW_CITY_COUNT:
        ts["tileMeta"].append({"label": "", "description": ""})
    ts["count"] = NEW_CITY_COUNT

    owned_set = set(INITIAL_SPARE_SINGLES)
    for lo, hi in OWNED_RANGES:
        owned_set.update(range(lo, hi))

    foreign = [
        n for n in sorted(owned_set)
        if ts["tileMeta"][n].get("label")
        and ts["tileMeta"][n].get("label") not in ("", "빈 칸")
        and not str(ts["tileMeta"][n].get("label")).startswith(("버들항 v7", "버들항 v6", "버들항 v5"))
    ]
    if foreign:
        raise RuntimeError(f"v7 owned slot {foreign[0]} has foreign meta: {ts['tileMeta'][foreign[0]]}")

    # Clear owned slots cleanly before writing
    blank = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for slot in owned_set:
        rx, ry = slot % COLS, slot // COLS
        sheet.paste(blank, (rx * T, ry * T))
        ts["passability"][slot] = dict(OPEN_PASS)
        ts["priority"][slot] = "lower"
        ts["terrain"][slot] = 0
        ts["tileMeta"][slot] = {"label": "", "description": ""}

    alloc = RowAlignedAllocator(OWNED_RANGES, INITIAL_SPARE_SINGLES)
    new_city_strips: list[dict] = []

    def put_city_cell(slot: int, im: Image.Image, *, prio: str, solid: bool, label: str, desc: str, tags: list[str] | None = None) -> None:
        rx, ry = slot % COLS, slot // COLS
        sheet.paste(im, (rx * T, ry * T))
        ts["passability"][slot] = dict(SOLID_PASS if solid else OPEN_PASS)
        ts["priority"][slot] = prio
        ts["terrain"][slot] = 0
        meta: dict = {"label": label, "description": desc}
        if tags:
            meta["tags"] = list(tags)
        ts["tileMeta"][slot] = meta

    # =========================================================================
    # 1) Bake 18 Fantasy Terrains & 8f Liquids into `beodeul_city`
    # =========================================================================
    ter_manifest = json.loads((V7_DIR / "terrains/w04_terrains_manifest.json").read_text(encoding="utf-8"))["terrains"]
    canal_group = next(g for g in ts["autotileGroups"] if g["id"] == "beodeul_canal_lake_47")
    canal_body = int(canal_group["variantMap"]["255"])

    v7_autotile_ids: set[str] = set()
    v7_group_ids: set[str] = set()
    built_autotiles: list[dict] = []
    built_tilegroups: list[dict] = []

    for ter in ter_manifest:
        tid = ter["id"]  # e.g. bd-v7-ter-starlight-plaza
        at_id = ter["autotileId"]
        tg_id = ter["groupId"]
        ko_name = ter["ko"]
        desc = f"{ter['description']} {GATE_NOTE}"
        is_liq = bool(ter["isLiquid"])
        nf = int(ter["frames"])
        fps = int(ter.get("fps", 8))
        tags = list(ter.get("tags", []))

        v7_autotile_ids.add(at_id)
        v7_group_ids.add(tg_id)

        at_dir = V7_DIR / "terrains" / "autotile" / tid
        body_slots: list[int] = []
        mask_to_slot: dict[int, int] = {}

        for bi in range(16):
            if is_liq:
                s0 = alloc.alloc_strip(nf)
                for f in range(nf):
                    cim = Image.open(at_dir / f"f{f}" / f"b{bi:02d}.png").convert("RGBA")
                    put_city_cell(s0 + f, cim, prio="lower", solid=True, label=f"버들항 v7 지형 · {ko_name} 속칸{bi} f{f}", desc=desc, tags=["water"])
                new_city_strips.append({"baseTile": s0, "frames": nf, "fps": fps})
            else:
                s0 = alloc.alloc_single()
                cim = Image.open(at_dir / f"b{bi:02d}.png").convert("RGBA")
                put_city_cell(s0, cim, prio="lower", solid=False, label=f"버들항 v7 지형 · {ko_name} 속칸{bi}", desc=desc)
            body_slots.append(s0)
        mask_to_slot[255] = body_slots[0]

        for mask in AT.CANON:
            if mask == 255:
                continue
            if is_liq:
                s0 = alloc.alloc_strip(nf)
                for f in range(nf):
                    cim = Image.open(at_dir / f"f{f}" / f"m{mask:03d}.png").convert("RGBA")
                    put_city_cell(s0 + f, cim, prio="lower", solid=True, label=f"버들항 v7 지형 · {ko_name} m{mask:03d} f{f}", desc=desc, tags=["water"])
                new_city_strips.append({"baseTile": s0, "frames": nf, "fps": fps})
            else:
                s0 = alloc.alloc_single()
                cim = Image.open(at_dir / f"m{mask:03d}.png").convert("RGBA")
                put_city_cell(s0, cim, prio="lower", solid=False, label=f"버들항 v7 지형 · {ko_name} m{mask:03d}", desc=desc)
            mask_to_slot[mask] = s0

        variant_map = {str(m): mask_to_slot[AT.canon(m)] for m in range(256)}
        member_ids = body_slots + [mask_to_slot[m] for m in AT.CANON if m != 255]
        assert len(member_ids) == 62
        connect_ids = list(member_ids)
        if tid in ("bd-v7-liquid-dungeon-canal", "bd-v7-liquid-moonlit-mirror"):
            connect_ids.append(canal_body)

        built_autotiles.append({
            "id": at_id,
            "name": ko_name,
            "neighborhood": 8,
            "edgeConnects": True,
            "layer": "lower",
            "memberTileIds": member_ids,
            "connectTileIds": connect_ids,
            "variantMap": variant_map,
            "interiorVariants": [body_slots],
            "phaseVariants": {"w": 4, "h": 4, "maps": [{"255": s} for s in body_slots]},
        })
        built_tilegroups.append({
            "id": tg_id,
            "name": ko_name,
            "description": desc,
            "placementRules": (
                "지나갈 수 없다. 수역·액체 면. fill_region 으로 채우면 가장자리 물가와 8프레임 물결이 자동으로 맞는다."
                if is_liq
                else "지나갈 수 있는 자연·세계관 바닥 오토타일. fill_region 또는 lay_path 로 칠하면 4×4 속칸과 47-블롭 가장자리가 자동으로 맞는다."
            ),
            "role": "water" if is_liq else "ground",
            "source": "bundled-default",
            "confidence": "high",
            "defaultLayer": "lower",
            "tileIds": member_ids,
            "tags": ["버들항", "오토타일", "v7", *tags],
        })

    # =========================================================================
    # 2) Bake 64 Modular Building Sheets & Populate `beodeulModularHouseParts.json`
    # =========================================================================
    mod_contract = json.loads(MOD_CONTRACT_PATH.read_text(encoding="utf-8"))
    mod_fdir = V7_DIR / "modular" / "frames"

    def bake_piece_grid(
        pid: str,
        w: int,
        h: int,
        nf: int,
        *,
        row_prio_solid: callable,
        label_ko: str,
        fps: int = 8,
        keep_transparent: bool = False,
    ) -> list[list[int]]:
        grid: list[list[int]] = [[-1] * w for _ in range(h)]
        fims = (
            [Image.open(mod_fdir / f"{pid}.png").convert("RGBA")]
            if nf == 1
            else [Image.open(mod_fdir / f"{pid}-f{f}.png").convert("RGBA") for f in range(nf)]
        )
        for ty in range(h):
            for tx in range(w):
                crops = [im.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T)) for im in fims]
                if not keep_transparent and all(c.getbbox() is None for c in crops):
                    grid[ty][tx] = -1
                    continue
                prio, solid = row_prio_solid(tx, ty)
                b0 = crops[0].tobytes()
                is_static = nf == 1 or all(c.tobytes() == b0 for c in crops[1:])
                if is_static:
                    s0 = alloc.alloc_single()
                    put_city_cell(s0, crops[0], prio=prio, solid=solid, label=f"버들항 v7 건물모듈 · {label_ko} ({tx},{ty})", desc=f"{label_ko}. {GATE_NOTE}")
                else:
                    s0 = alloc.alloc_strip(nf)
                    for f in range(nf):
                        put_city_cell(s0 + f, crops[f], prio=prio, solid=solid, label=f"버들항 v7 건물모듈 · {label_ko} ({tx},{ty}) f{f}", desc=f"{label_ko}. {GATE_NOTE}")
                    new_city_strips.append({"baseTile": s0, "frames": nf, "fps": fps})
                grid[ty][tx] = s0
        return grid

    parts_doc: dict = {
        "version": 1,
        "tilesetId": "beodeul_city",
        "walls": {},
        "bands": {},
        "roofs": {},
        "caps": {},
        "stamps": {},
        "houses": [],
    }

    for w_item in mod_contract["walls"]:
        wid = w_item["id"]
        parts_doc["walls"][wid] = bake_piece_grid(
            f"bd-v7-wall-{wid}", w_item["w"], w_item["h"], 1,
            row_prio_solid=lambda _x, _y: ("lower", True),
            label_ko=w_item["ko"],
            keep_transparent=True,
        )

    for b_item in mod_contract["bands"]:
        bid = b_item["id"]
        is_parapet = bid.startswith("parapet-")
        parts_doc["bands"][bid] = bake_piece_grid(
            f"bd-v7-{bid}", b_item["w"], b_item["h"], 1,
            row_prio_solid=lambda _x, _y, ip=is_parapet: ("upper", False) if ip else ("lower", True),
            label_ko=b_item["ko"],
            keep_transparent=True,
        )

    for r_item in mod_contract["roofs"]:
        rid = r_item["id"]
        parts_doc["roofs"][rid] = bake_piece_grid(
            f"bd-v7-roof-{rid}", r_item["w"], r_item["h"], 1,
            row_prio_solid=lambda _x, y: ("upper", False) if y == 0 else ("lower", True),
            label_ko=r_item["ko"],
            keep_transparent=True,
        )

    for c_item in mod_contract["caps"]:
        cid = c_item["id"]
        parts_doc["caps"][cid] = bake_piece_grid(
            f"bd-v7-{cid}", c_item["w"], c_item["h"], int(c_item["frames"]),
            row_prio_solid=lambda _x, _y: ("upper", False),
            label_ko=c_item["ko"],
        )

    for s_item in mod_contract["stamps"]:
        sid = s_item["id"]
        parts_doc["stamps"][sid] = bake_piece_grid(
            f"bd-v7-stamp-{sid}", s_item["w"], s_item["h"], int(s_item["frames"]),
            row_prio_solid=lambda _x, _y: ("upper", False),
            label_ko=s_item["ko"],
        )

    # =========================================================================
    # 3) Bake 24 Multi-Frame Indoor Furniture Kits (`bd-v7-in-*`) into `beodeul_city`
    # =========================================================================
    in_items = json.loads((V7_DIR / "interiors/w03_interiors_manifest.json").read_text(encoding="utf-8"))["items"]
    in_fdir = V7_DIR / "interiors/frames"
    built_in_kits: list[dict] = []

    for it in in_items:
        iid = it["id"]
        w, h, nf = int(it["width"]), int(it["height"]), int(it["frames"])
        fps = int(it.get("fps", 8))
        walkable = bool(it.get("passable", False))
        fims = (
            [Image.open(in_fdir / f"{iid}.png").convert("RGBA")]
            if nf == 1
            else [Image.open(in_fdir / f"{iid}-f{f}.png").convert("RGBA") for f in range(nf)]
        )
        rows_out = []
        for ty in range(h):
            lt_row = [-1] * w
            ut_row = [-1] * w
            for tx in range(w):
                crops = [im.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T)) for im in fims]
                if all(c.getbbox() is None for c in crops):
                    continue
                b0 = crops[0].tobytes()
                is_static = nf == 1 or all(c.tobytes() == b0 for c in crops[1:])
                is_top_overhang = (not walkable) and h >= 2 and ty == 0
                prio = "lower" if walkable else "upper"
                solid = (not walkable) and (not is_top_overhang)
                if is_static:
                    s0 = alloc.alloc_single()
                    put_city_cell(s0, crops[0], prio=prio, solid=solid, label=f"버들항 v7 실내 · {it['name']} ({tx},{ty})", desc=f"{it['description']} {GATE_NOTE}")
                else:
                    s0 = alloc.alloc_strip(nf)
                    for f in range(nf):
                        put_city_cell(s0 + f, crops[f], prio=prio, solid=solid, label=f"버들항 v7 실내 · {it['name']} ({tx},{ty}) f{f}", desc=f"{it['description']} {GATE_NOTE}")
                    new_city_strips.append({"baseTile": s0, "frames": nf, "fps": fps})
                if walkable and crops[0].getchannel("A").getextrema()[0] == 255:
                    lt_row[tx] = s0
                else:
                    ut_row[tx] = s0
            rows_out.append({"tiles": lt_row, "upperTiles": ut_row})

        built_in_kits.append({
            "id": iid,
            "name": f"버들항 실내 · {it['name']}",
            "kind": "section",
            "width": w,
            "height": h,
            "tileSize": 16,
            "learnedFrom": "pack-preset",
            "rows": rows_out,
            "ai": {
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower" if walkable else "upper",
                "tags": ["버들항", "v7", "실내", *it.get("tags", [])],
                "themes": ["fantasy", "interior"],
                "description": f"{it['description']} {GATE_NOTE}",
                "placementRules": "실내 방 바닥 위에 배치.",
            },
        })

    print(f"[bake-v7] beodeul_city written slots = {alloc.written} / {len(owned_set)}; new strips = {len(new_city_strips)}")

    # Merge autotiles, tileGroups, animationStrips, and indoor kits into `ts`
    kept_at = [g for g in ts.get("autotileGroups", []) if g["id"] not in v7_autotile_ids]
    ts["autotileGroups"] = kept_at + built_autotiles
    kept_tg = [g for g in ts.get("tileGroups", []) if g["id"] not in v7_group_ids]
    ts["tileGroups"] = kept_tg + built_tilegroups
    kept_strips = [s for s in ts.get("animationStrips", []) if int(s["baseTile"]) not in owned_set]
    ts["animationStrips"] = sorted(kept_strips + new_city_strips, key=lambda x: int(x["baseTile"]))
    kept_kits = [k for k in ts.get("structureKits", []) if not k["id"].startswith(("bd-v7-in-", "bd-v7-mod-"))]
    ts["structureKits"] = kept_kits + built_in_kits

    # =========================================================================
    # 4) Bake 66 Outdoor/Dungeon Kits (`bd-v7-kit-*`) into Companion `beodeul-fantasy`
    # =========================================================================
    all_kits_meta: list[dict] = []
    for mf in ["w05_manifest.json", "w06_manifest.json", "w07_manifest.json"]:
        all_kits_meta.extend(json.loads((V7_DIR / "kits" / mf).read_text(encoding="utf-8"))["kits"])

    FAN_ROWS = 23  # 23 * 128 = 2,944 slots (2048 x 368px)
    FAN_COUNT = FAN_ROWS * COLS
    fan_sheet = Image.new("RGBA", (COLS * T, FAN_ROWS * T), (0, 0, 0, 0))
    fan_alloc = RowAlignedAllocator([(0, FAN_COUNT)], [])
    fan_pass = [dict(OPEN_PASS) for _ in range(FAN_COUNT)]
    fan_prio = ["lower" for _ in range(FAN_COUNT)]
    fan_meta = [{"label": "", "description": ""} for _ in range(FAN_COUNT)]
    fan_strips: list[dict] = []
    fan_kits_out: list[dict] = []
    kits_fdir = V7_DIR / "kits" / "frames"

    for km in all_kits_meta:
        kid = km.get("kit_id") or km["id"]
        kname = str(km.get("name") or km.get("short_label") or km.get("ko_name") or kid)
        kdesc = f"{km['description']} {GATE_NOTE}"
        w, h, nf = int(km["width"]), int(km["height"]), int(km["frames"])
        fps = int(km.get("fps", 8))
        full_pass = bool(km.get("passable", False))
        pass_rows = set(km.get("passable_rows", []))
        pass_cells = {tuple(p) for p in km.get("passable_cells", [])}
        star_cells = {tuple(p) for p in km.get("star_cells", [])}
        lower_cells = {tuple(p) for p in km.get("lower_cells", [])}
        bridge_dir = km.get("bridge") or ("ew" if km.get("surface") == "bridge" and w >= h else ("ns" if km.get("surface") == "bridge" else None))
        if bridge_dir == "ew" and not lower_cells:
            for tx in range(w):
                lower_cells.add((tx, h - 1 if h == 2 else h // 2))
                pass_cells.add((tx, h - 1 if h == 2 else h // 2))
        elif bridge_dir == "ns" and not lower_cells:
            for ty in range(h):
                lower_cells.add((w // 2, ty))
                pass_cells.add((w // 2, ty))

        fims = (
            [Image.open(kits_fdir / f"{kid}.png").convert("RGBA")]
            if nf == 1
            else [Image.open(kits_fdir / f"{kid}-f{f}.png").convert("RGBA") for f in range(nf)]
        )
        rows_out = []
        for ty in range(h):
            lt_row = [-1] * w
            ut_row = [-1] * w
            for tx in range(w):
                crops = [im.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T)) for im in fims]
                if all(c.getbbox() is None for c in crops):
                    continue
                is_lower = (tx, ty) in lower_cells or (full_pass and crops[0].getchannel("A").getextrema()[0] == 255)
                is_walk = (
                    full_pass
                    or is_lower
                    or (ty in pass_rows)
                    or ((tx, ty) in pass_cells)
                    or ((tx, ty) in star_cells)
                    or (h >= 3 and ty == 0)
                )
                prio = "lower" if is_lower else "upper"
                solid = not is_walk
                b0 = crops[0].tobytes()
                is_static = nf == 1 or all(c.tobytes() == b0 for c in crops[1:])
                if is_static:
                    s0 = fan_alloc.alloc_single()
                    rx, ry = s0 % COLS, s0 // COLS
                    fan_sheet.paste(crops[0], (rx * T, ry * T))
                    fan_pass[s0] = dict(SOLID_PASS if solid else OPEN_PASS)
                    fan_prio[s0] = prio
                    fan_meta[s0] = {"label": f"버들항 판타지 · {kname} ({tx},{ty})", "description": kdesc}
                else:
                    s0 = fan_alloc.alloc_strip(nf)
                    for f in range(nf):
                        rx, ry = (s0 + f) % COLS, (s0 + f) // COLS
                        fan_sheet.paste(crops[f], (rx * T, ry * T))
                        fan_pass[s0 + f] = dict(SOLID_PASS if solid else OPEN_PASS)
                        fan_prio[s0 + f] = prio
                        fan_meta[s0 + f] = {"label": f"버들항 판타지 · {kname} ({tx},{ty}) f{f}", "description": kdesc}
                    fan_strips.append({"baseTile": s0, "frames": nf, "fps": fps})
                if is_lower:
                    lt_row[tx] = s0
                else:
                    ut_row[tx] = s0
            rows_out.append({"tiles": lt_row, "upperTiles": ut_row})

        fan_kits_out.append({
            "id": kid,
            "name": kname if kname.startswith("버들항") else f"버들항 · {kname}",
            "description": kdesc,
            "width": w,
            "height": h,
            "bridge": bridge_dir,
            "tags": ["버들항", "v7", *km.get("tags", [])],
            "themes": km.get("themes", ["fantasy", "field"]),
            "rows": rows_out,
        })

    print(f"[bake-v7] beodeul_fantasy written slots = {fan_alloc.written} / {FAN_COUNT}; strips = {len(fan_strips)}; kits = {len(fan_kits_out)}")

    if args.dry:
        return

    FANTASY_DIR.mkdir(parents=True, exist_ok=True)
    sheet.save(CITY_PNG, format="PNG")
    fan_sheet.save(FANTASY_PNG, format="PNG")

    rtp_check.require_credit(CITY_PNG)
    rtp_check.require_credit(FANTASY_PNG)

    CITY_SHEET_JSON.write_text(json.dumps({"count": NEW_CITY_COUNT, "tilesPerRow": COLS}) + "\n", encoding="utf-8")
    CITY_TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    MOD_PARTS_JSON.write_text(json.dumps(parts_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    FANTASY_SHEET_JSON.write_text(json.dumps({"count": FAN_COUNT, "tilesPerRow": COLS}) + "\n", encoding="utf-8")
    FANTASY_CAT_JSON.write_text(
        json.dumps(
            {
                "id": "beodeul_fantasy",
                "texture": "tex_beodeul_fantasy",
                "tileSize": 16,
                "tilesPerRow": COLS,
                "count": FAN_COUNT,
                "passability": fan_pass,
                "priority": fan_prio,
                "tileMeta": fan_meta,
                "animationStrips": sorted(fan_strips, key=lambda x: int(x["baseTile"])),
                "kits": fan_kits_out,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[bake-v7] COMPLETE ({GATE_NOTE})")


if __name__ == "__main__":
    main()
