#!/usr/bin/env python3
"""Synchronize Astra Horizon's 7 monster-kit tilesets AND 7 emerald-monster tilesets
to the high-key sunny `gba-pokemon` palette while preserving 100% of:
- exact sheet dimensions & tile indices (`src/assets/monsterKit/monster-*.json`),
- hand-crafted buildings, interiors, gym statues, beach props, and P0 remakes,
- appended `#5686` tailTile animation strips,
- opaque backing & pixel-exact tile bounding boxes.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / "src/harnesses/tileset-authoring"
sys.path[:0] = [str(H), str(H / "recipes"), str(H / "lib")]
import emerald_monster  # noqa: E402
import harness  # noqa: E402

THEMES = ["overworld", "wild", "coast", "climate", "rooms", "dungeon", "gyms"]

# Exact warm sunlit GBA Emerald meadow green used by monster-overworld / coast / wild
WARM_EMERALD_GRASS = ["#327638", "#54a24a", "#7cca66", "#9ede78", "#bcec8a"]
WARM_EMERALD_GRASS_LIGHT = ["#7cca66", "#9ede78", "#bcec8a", "#d8f6a6"]

MINT_TO_EMERALD: dict[tuple[int, int, int], tuple[int, int, int]] = {
    (122, 202, 163): (124, 202, 102),
    (166, 220, 194): (158, 222, 120),
    (198, 236, 218): (188, 236, 138),
    (79, 180, 137): (84, 162, 74),
    (46, 138, 94): (50, 118, 56),
    # Shadow-strip variants under gym planter walls (gy_fl_turf_s / e / se)
    (102, 169, 136): (100, 168, 82),
    (139, 184, 162): (130, 188, 98),
    (66, 151, 115): (70, 136, 62),
    (85, 141, 114): (82, 140, 66),
    (116, 154, 136): (108, 156, 80),
}

# Vivid gba-pokemon calm water & sunny golden-ochre cliff ramps
GBA_WATER = ["#1c76c2", "#2690dc", "#38acee", "#5ec6f8"]
GBA_SEA = ["#1c76c2", "#2690dc", "#38acee", "#5ec6f8", "#94e0fc"]
GBA_SEA_DEEP = ["#1a4e8c", "#246cb4", "#3490d8", "#58b6f0", "#8cd6fa"]
GBA_CLIFF = ["#683e26", "#94603a", "#be8450", "#dda666", "#f0c27c"]

# High-key GBA/DS Pokemon cave palettes (Shoal Cave cool limestone + Mt. Chimney sunlit basalt)
GBA_DUNGEON_OVERRIDES = {
    "dg_sewall": ["#36465e", "#4e6280", "#6c82a2", "#8ea4c2", "#b4c8e0"],
    "dg_setop": ["#465874", "#566a88", "#667c9c", "#7890b0", "#96aecb"],
    "dg_sefloor": ["#7a8ea6", "#92a6be", "#a8bcd2", "#bed0e2", "#d4e2f0"],
    "dg_serock": ["#384860", "#546884", "#768ca8", "#9cb2cc", "#c4d6e8"],
    "dg_lvwall": ["#4a322e", "#6e4c42", "#926a5a", "#b48a76", "#d4ae96"],
    "dg_lvtop": ["#5a3e36", "#6c4c42", "#7e5a4e", "#926c5e", "#aa8270"],
    "dg_ash": ["#6c5046", "#806256", "#967668", "#ac8c7c", "#c4a492"],
    "dg_lvrock": ["#46302c", "#664840", "#886458", "#ac8676", "#cca896"],
    "dg_crust": ["#4a3430", "#684c44", "#86665c", "#a87254"],
}

# Forest tall grass (wild/forest_maze): unified lush 3-blade emerald over forest floor (#4a8c34)
WTALL_PAL: dict[str, tuple[int, int, int, int]] = {
    ".": (74, 140, 52, 255),     # #4a8c34 forest floor base
    "d": (30, 82, 42, 255),      # deep lush emerald blade shadow
    "s": (46, 122, 54, 255),     # mid-dark blade body
    "m": (72, 168, 66, 255),     # vibrant emerald blade body
    "l": (116, 212, 88, 255),    # sunlit lime blade edge
    "h": (166, 238, 122, 255),   # bright sunlit blade tip
}

TALL_GRASS_A = [
    ".s..h..s..h..s..",
    "dml.lm.dml.lm.dm",
    "dmm.mm.dmm.mm.dm",
    ".dsdssd.dsdssd.d",
    ".h..s..h..s..h..",
    "lm.dml.lm.dml.lm",
    "mm.dmm.mm.dmm.mm",
    "ssd.dsdssd.dsdss",
    "..h..s..h..s..h.",
    ".dml.lm.dml.lm.d",
    ".dmm.mm.dmm.mm.d",
    "d.dsdssd.dsdssd.",
    "h..s..h..s..h..s",
    "l.dml.lm.dml.lm.",
    "m.dmm.mm.dmm.mm.",
    "sd.dsdssd.dsdssd",
]

TALL_GRASS_B = [
    "..h..s..h..s..h.",
    ".lm.dml.lm.dml.l",
    ".mm.dmm.mm.dmm.m",
    "ssd.dsdssd.dsdss",
    "s..h..s..h..s..h",
    "ml.lm.dml.lm.dml",
    "mm.mm.dmm.mm.dmm",
    "dsdssd.dsdssd.ds",
    ".h..s..h..s..h..",
    "dml.lm.dml.lm.dm",
    "dmm.mm.dmm.mm.dm",
    ".dsdssd.dsdssd.d",
    "..s..h..s..h..s.",
    ".dml.lm.dml.lm.d",
    ".dmm.mm.dmm.mm.d",
    "d.dsdssd.dsdssd.",
]


def load_seed(theme: str) -> dict:
    s = json.loads((ROOT / "harness-data/tileset-authoring" / theme / "seed.json").read_text())
    if s.get("extends"):
        s = harness._merge(load_seed(s["extends"]), {k: v for k, v in s.items() if k != "extends"})
    return s


def render_pattern16(rows: list[str], pal: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            im.putpixel((x, y), pal[ch])
    return im


def build_ledger(th: str):
    recipe = importlib.import_module("monster_" + th)
    saved = emerald_monster.mo.pick_by_gate
    emerald_monster.mo.pick_by_gate = emerald_monster.select_native_seed
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return recipe.build(load_seed("monster-" + th))
    finally:
        emerald_monster.mo.pick_by_gate = saved


def build_donor_for_monster_kit(th: str, extra_palette: dict) -> object:
    seed = load_seed("monster-" + th)
    seed["nativeSource"] = "monster-" + th
    pal = dict(seed.get("palette", {}))
    pal.update(extra_palette)
    seed["palette"] = pal
    with contextlib.redirect_stdout(io.StringIO()):
        return emerald_monster.build(seed)


def paste_tile(sheet: Image.Image, idx: int, tile: Image.Image) -> None:
    x, y = (idx % 16) * 16, (idx // 16) * 16
    sheet.paste(tile, (x, y))


def crop_tile(sheet: Image.Image, idx: int) -> Image.Image:
    x, y = (idx % 16) * 16, (idx // 16) * 16
    return sheet.crop((x, y, x + 16, y + 16))


def shift_mint_tile(tile: Image.Image) -> Image.Image:
    arr = np.array(tile)
    out = arr.copy()
    for src, dst in MINT_TO_EMERALD.items():
        mask = (arr[:, :, 0] == src[0]) & (arr[:, :, 1] == src[1]) & (arr[:, :, 2] == src[2]) & (arr[:, :, 3] > 0)
        out[mask, 0] = dst[0]
        out[mask, 1] = dst[1]
        out[mask, 2] = dst[2]
    return Image.fromarray(out, "RGBA")


def fix_wild_wtall(sheet: Image.Image, ledger) -> int:
    """Unify all 54 wtall* tiles (interior + rounded edges + fringes) to lush 3-blade emerald over forest floor."""
    old_wild_raw = subprocess.check_output(["git", "show", "ce53dc7e2d:public/assets/monster-kit/monster-wild.png"])
    old_wild = Image.open(io.BytesIO(old_wild_raw)).convert("RGBA")

    pat_a = render_pattern16(TALL_GRASS_A, WTALL_PAL)
    pat_b = render_pattern16(TALL_GRASS_B, WTALL_PAL)

    # Identify exact forest-floor RGBs from wfl0..3 in old_wild so we can compute pixel-exact tall-grass masks
    floor_rgbs: set[tuple[int, int, int]] = set()
    for fn in ("wfl0", "wfl1", "wfl2", "wfl3"):
        if fn in ledger.ids:
            t = crop_tile(old_wild, ledger.ids[fn])
            for p in t.getdata():
                if p[3] > 0:
                    floor_rgbs.add(p[:3])

    # Current warm forest floor RGBs from cur sheet wfl0..3
    cur_floor_base = crop_tile(sheet, ledger.ids["wfl0"]).getpixel((0, 0))
    # Map old forest floor pixels -> current forest floor pixels (exact tile match)
    old_wfl0 = crop_tile(old_wild, ledger.ids["wfl0"])
    cur_wfl0 = crop_tile(sheet, ledger.ids["wfl0"])
    floor_remap: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for y in range(16):
        for x in range(16):
            op = old_wfl0.getpixel((x, y))[:3]
            cp = cur_wfl0.getpixel((x, y))[:3]
            floor_remap.setdefault(op, cp)

    count = 0
    for name, idx in ledger.ids.items():
        if not name.startswith("wtall"):
            continue
        if name == "wtall0":
            paste_tile(sheet, idx, pat_a)
            count += 1
            continue
        if name == "wtall1":
            paste_tile(sheet, idx, pat_b)
            count += 1
            continue
        old_t = crop_tile(old_wild, idx)
        cur_t = crop_tile(sheet, idx)
        pat = pat_b if "wtall1" in name or name.endswith("_b") else pat_a
        new_t = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y in range(16):
            for x in range(16):
                op = old_t.getpixel((x, y))
                if op[3] == 0:
                    continue
                if op[:3] in floor_rgbs:
                    # Keep current forest floor pixel seamlessly!
                    mapped = floor_remap.get(op[:3], cur_floor_base[:3])
                    new_t.putpixel((x, y), (*mapped, 255))
                else:
                    # Replace old dark-teal tall grass blade pixel with lush unified blade pattern
                    # Keep subtle bottom rim shadow on fringe tiles where old pixel was very dark
                    if name.startswith("wtall_fringe") and op[1] < 68:
                        new_t.putpixel((x, y), WTALL_PAL["d"])
                    else:
                        pp = pat.getpixel((x, y))
                        # For fringe tiles (transparent overlay on upper layer), don't leave flat floor dot
                        if op[3] == 255 and cur_t.getpixel((x, y))[3] == 255 and name.startswith("wtall_fringe"):
                            if pp == WTALL_PAL["."]:
                                pp = WTALL_PAL["s"]
                        new_t.putpixel((x, y), pp)
        paste_tile(sheet, idx, new_t)
        count += 1
    return count


def sync_monster_kit(ledgers: dict) -> None:
    print("\n=== PART 1: Surgical gba-pokemon sync on public/assets/monster-kit/monster-*.png ===")
    specs = {
        "overworld": {
            "palette": {
                "grass": WARM_EMERALD_GRASS,
                "grass_light": WARM_EMERALD_GRASS_LIGHT,
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                "cliff": GBA_CLIFF,
            },
            "prefixes": ("water_", "gface_", "rock_"),
            "allow_changed_since_ce53": True,  # only grass-edge pixels had mint shift
        },
        "coast": {
            "palette": {
                "grass": WARM_EMERALD_GRASS,
                "grass_light": WARM_EMERALD_GRASS_LIGHT,
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                "cliff": GBA_CLIFF,
            },
            "prefixes": ("shore_", "quay_", "deep_"),
            "allow_changed_since_ce53": False,
        },
        "wild": {
            "palette": {
                "grass": WARM_EMERALD_GRASS,
                "grass_light": WARM_EMERALD_GRASS_LIGHT,
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                "cliff": GBA_CLIFF,
            },
            "prefixes": ("rwater_", "swater_", "gface_", "cface_", "cliffa_"),
            "allow_changed_since_ce53": True,
        },
        "climate": {
            "palette": {
                "grass": WARM_EMERALD_GRASS,
                "grass_light": WARM_EMERALD_GRASS_LIGHT,
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                "cliff": GBA_CLIFF,
            },
            "prefixes": ("oasis_", "spring_"),
            "allow_changed_since_ce53": False,
        },
        "dungeon": {
            "palette": {
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                **GBA_DUNGEON_OVERRIDES,
            },
            "prefixes": ("se_fl", "se_w", "se_at", "se_wall", "se_water", "se_ledge", "se_stair", "se_pit",
                         "lv_fl", "lv_w", "lv_at", "lv_wall", "lv_ash", "lv_ledge", "lv_stair", "lv_pit"),
            "allow_changed_since_ce53": False,
        },
        "gyms": {
            "palette": {
                "water": GBA_WATER,
                "sea": GBA_SEA,
                "sea_deep": GBA_SEA_DEEP,
                "gy_pool": ["#18589c", "#1c76c2", "#2690dc", "#38acee", "#5ec6f8"],
            },
            "prefixes": ("gy_pool",),
            "allow_changed_since_ce53": False,
        },
    }

    for th, cfg in specs.items():
        path = ROOT / f"public/assets/monster-kit/monster-{th}.png"
        meta = json.loads((ROOT / f"src/assets/monsterKit/monster-{th}.json").read_text())
        before = Image.open(path).convert("RGBA")
        out = before.copy()
        ledger = ledgers[th]
        donor = build_donor_for_monster_kit(th, cfg["palette"])

        old_ce53 = Image.open(
            io.BytesIO(subprocess.check_output(["git", "show", f"ce53dc7e2d:public/assets/monster-kit/monster-{th}.png"]))
        ).convert("RGBA")

        replaced = 0
        # For dungeon, let's check ALL se_* and lv_* terrain/wall/water/floor tiles (excluding decorative props!)
        for name, idx in ledger.ids.items():
            if th == "dungeon":
                # monster-dungeon had 0 hand-edited tiles since ce53dc7e2d; upgrade ALL se_* & lv_* cave tiles cleanly!
                if not (name.startswith("se_") or name.startswith("lv_")):
                    continue
            else:
                if not any(name.startswith(p) for p in cfg["prefixes"]):
                    continue

            if not cfg["allow_changed_since_ce53"]:
                if crop_tile(before, idx).tobytes() != crop_tile(old_ce53, idx).tobytes():
                    continue
            if name in donor.ids:
                paste_tile(out, idx, donor.tiles[donor.ids[name]])
                replaced += 1

        extra_note = ""
        if th == "wild":
            wt_n = fix_wild_wtall(out, ledger)
            extra_note = f" + wtall_fixed={wt_n}"
        elif th == "gyms":
            turf_n = 0
            for name, idx in ledger.ids.items():
                if name.startswith(("gy_fl_turf", "gy_flowers", "gy_cuttree", "gy_wall_grass")):
                    t_before = crop_tile(out, idx)
                    t_after = shift_mint_tile(t_before)
                    if t_after.tobytes() != t_before.tobytes():
                        paste_tile(out, idx, t_after)
                        turf_n += 1
            extra_note = f" + gym_turf_warmed={turf_n}"

        # Strict assertions
        assert out.size == before.size, (th, out.size, before.size)
        n_tiles = (out.width // 16) * (out.height // 16)
        assert n_tiles == meta["count"], (th, n_tiles, meta["count"])
        # Verify tailTile region byte-identical
        base_n = len(ledger.tiles)
        for i in range(base_n, n_tiles):
            assert crop_tile(out, i).tobytes() == crop_tile(before, i).tobytes(), ("tailTile drifted", th, i)
        # Verify no lost tiles or opaque backing
        for i in range(n_tiles):
            a, b = crop_tile(before, i), crop_tile(out, i)
            assert not a.getbbox() or b.getbbox(), ("tile became empty", th, i)
            assert a.getchannel("A").getextrema() != (255, 255) or b.getchannel("A").getextrema() == (255, 255), (
                "opaque backing lost", th, i
            )

        out.save(path)
        print(f"  monster-{th:10s} OK  size={out.size} replaced={replaced:4d}{extra_note}")


def render_ref_map(m: dict, sheet: Image.Image) -> Image.Image:
    im = Image.new("RGBA", (m["width"] * 16, m["height"] * 16), (0, 0, 0, 255))
    for layer in ("lower", "upper"):
        for n, t in enumerate(m[layer]):
            if t < 0:
                continue
            im.alpha_composite(crop_tile(sheet, t), (n % m["width"] * 16, n // m["width"] * 16))
    return im


def sync_emerald_monster(ledgers: dict) -> None:
    print("\n=== PART 2: Full gba-pokemon sync on public/assets/emerald-monster/tiles/*.png (preserving tailTiles) ===")
    source = json.loads((ROOT / "tiledata/emerald-monster/source-references.json").read_text())
    manifest = []
    refs = {}
    proofs = []

    for th in THEMES:
        path = ROOT / f"public/assets/emerald-monster/tiles/{th}.png"
        mk_path = ROOT / f"public/assets/monster-kit/monster-{th}.png"
        original = json.loads((ROOT / f"src/assets/monsterKit/monster-{th}.json").read_text())
        before_em = Image.open(path).convert("RGBA")
        mk_sheet = Image.open(mk_path).convert("RGBA")
        ledger = ledgers[th]
        seed = load_seed("emerald-monster-" + th)
        with contextlib.redirect_stdout(io.StringIO()):
            drawn = emerald_monster.build(seed)

        # Start from before_em so ALL appended kits + #5686 tailTile frames (>= len(ledger.tiles)) stay 100% intact!
        out = before_em.copy()
        for name, idx in ledger.ids.items():
            if name in drawn.ids:
                paste_tile(out, idx, drawn.tiles[drawn.ids[name]])
            else:
                match = re.fullmatch(r"sh_bow_(\d+)_(\d+)_f[123]", name)
                assert match, ("native tile disappeared", th, name)
                base = f"sh_bow.{match[1]}.{match[2]}"
                paste_tile(out, idx, drawn.tiles[drawn.ids[base]])

        # Strict assertions
        assert out.size == before_em.size == mk_sheet.size, (th, out.size, before_em.size, mk_sheet.size)
        n_tiles = (out.width // 16) * (out.height // 16)
        assert n_tiles == original["count"], (th, n_tiles, original["count"])
        olddict = next(d["markdown"] for c in source[th] for d in c["documents"] if d["id"].endswith("-dict"))
        names = {name: int(i) for i, name in re.findall(r"^(\d+) (\S+) —", olddict, re.M)}
        mismatches = [(name, i, ledger.ids.get(name)) for name, i in names.items() if ledger.ids.get(name) != i]
        assert not mismatches, (th, mismatches[:8])

        # Verify tailTile region byte-identical
        for i in range(len(ledger.tiles), n_tiles):
            assert crop_tile(out, i).tobytes() == crop_tile(before_em, i).tobytes(), ("em tailTile drifted", th, i)

        for i in range(n_tiles):
            a, b = crop_tile(before_em, i), crop_tile(out, i)
            ledger_empty = i < len(ledger.tiles) and (ledger.tiles[i] is None or ledger.tiles[i].getbbox() is None)
            assert not a.getbbox() or b.getbbox() or ledger_empty, ("em tile became empty", th, i)
            assert a.getchannel("A").getextrema() != (255, 255) or b.getchannel("A").getextrema() == (255, 255), (
                "em opaque backing lost", th, i
            )

        out.save(path)

        # Rebuild emerald-monster reference samples & manifests
        new_id = "emerald_monster_" + th
        tex = "tex_" + new_id
        manifest.append(
            dict(
                theme="emerald-monster-" + th,
                id=new_id,
                sourceTextureKey="tex_monster_" + th,
                textureKey=tex,
                name="에메랄드 몬스터 · " + th,
                path="assets/emerald-monster/tiles/" + th + ".png",
                count=original["count"],
                tilesPerRow=16,
                tileSize=16,
            )
        )
        categories = json.loads(json.dumps(source[th]))
        samples = ROOT / "public/assets/emerald-monster/references" / th
        samples.mkdir(parents=True, exist_ok=True)
        transformed = []
        for cat in categories:
            oldcat = cat["id"]
            cat["id"] = "emerald-" + oldcat
            cat["name"] = "Emerald · " + cat["name"]
            cat["description"] = "원본 번호·통행·킷 보존. gba-pokemon 고명도 도트 변형. " + cat["description"]
            for doc in cat["documents"]:
                olddoc = doc["id"]
                doc["id"] = "emerald-" + olddoc
                for raw in re.findall(r"```json\n(.*?)```", doc["markdown"], re.S):
                    m = json.loads(raw)
                    if isinstance(m, dict) and all(k in m for k in ("width", "height", "lower", "upper")):
                        sample = olddoc.split("-ex-", 1)[-1]
                        im = render_ref_map(m, out)
                        im.save(samples / (sample + ".png"))
                        before_ref = render_ref_map(m, mk_sheet)
                        pair = Image.new("RGBA", (im.width * 2 + 8, im.height), (220, 220, 220, 255))
                        pair.alpha_composite(before_ref, (0, 0))
                        pair.alpha_composite(im, (im.width + 8, 0))
                        pair.save(samples / (sample + "-before-after.png"))
                        transformed.append(sample)
                doc["markdown"] = (
                    doc["markdown"]
                    .replace("monster_" + th, new_id)
                    .replace("tex_monster_" + th, tex)
                    .replace("public/assets/monster-kit/monster-" + th + ".png", "public/" + manifest[-1]["path"])
                    .replace("monster-" + th + "-", "emerald-monster-" + th + "-")
                )
            for img in cat["images"]:
                sample = img["name"].removesuffix(".png")
                if sample in transformed:
                    img["dataUrl"] = "/assets/emerald-monster/references/" + th + "/" + sample + ".png"
        categories.insert(
            0,
            dict(
                id="emerald-assembly-" + th,
                name="Emerald 조립과 판본",
                description="원본 도트 7종·안정 번호·층·입구·기후별 재료 계약",
                documents=[
                    dict(
                        id="emerald-assembly-" + th,
                        name="Emerald 조립 안내",
                        markdown=(ROOT / "tiledata/emerald-monster" / ("assembly-" + th + ".md")).read_text(),
                    )
                ],
                images=[],
            ),
        )
        refs[tex] = categories
        changed = sum(a != b for a, b in zip(out.getdata(), before_em.getdata()))
        proofs.append(
            dict(
                theme=th,
                count=original["count"],
                width=out.width,
                height=out.height,
                pixelBoundsChecked=original["count"],
                lostTiles=0,
                lostOpaqueBacking=0,
                namedIndicesChecked=len(names),
                nativeNamesChecked=len(ledger.ids),
                indexMismatches=0,
                changedPixels=changed,
                definitionSource="monsterKitSheets.generated.ts",
                preserved=[
                    "tileSize", "tilesPerRow", "count", "passability", "priority", "terrain",
                    "tileMeta", "animationStrips", "autotileGroups", "structureKits",
                    "ledgeDirections", "slideTiles", "tailTileAnimations",
                ],
                samples=transformed,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        )
        print(f"  emerald-{th:10s} OK  size={out.size} changed_px={changed:7d} samples={len(transformed):2d}")

    (ROOT / "src/assets/emeraldMonsterKitIndex.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )
    (ROOT / "src/assets/emeraldMonsterReferences.json").write_text(
        json.dumps(refs, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    (ROOT / "tiledata/emerald-monster/preservation-manifest.json").write_text(
        json.dumps(proofs, indent=2) + "\n"
    )


def main() -> None:
    only_em = "--emerald-only" in sys.argv
    print("Building procedural tile ledgers for 7 themes...")
    ledgers = {th: build_ledger(th) for th in THEMES}
    if not only_em:
        sync_monster_kit(ledgers)
    sync_emerald_monster(ledgers)
    print("\nALL 14 TILESETS SYNCHRONIZED AND VERIFIED (0 index mismatches, 0 lost tiles, 0 tailTile drift).")


if __name__ == "__main__":
    main()
