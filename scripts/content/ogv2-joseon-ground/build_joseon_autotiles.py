#!/usr/bin/env python3
"""Synthesize 47-blob 8-direction autotile sets & 288x240 showcase sheets from the
12 Carbon Medium object-gen-v2 Joseon remastered 64x64 seamless terrains.

Reads:
  - tiledata/joseon-ogv2/terrains-nature/pieces/js-trn-*.png
  - tiledata/joseon-ogv2/terrains-village/pieces/js-trn-*.png
Writes:
  - tiledata/joseon-ogv2/terrains-autotile/autotile/<slug>/mask_NNN.png & inner_NN.png
  - tiledata/joseon-ogv2/terrains-autotile/assembled/<slug>.png (288x240 47-blob showcase)
  - tiledata/joseon-ogv2/terrains-autotile/preview-before-after.png (live Joseon village comparison)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v3"))

import autotile_engine as AT  # noqa: E402


def _joseon_inner_16(
    src_64: Image.Image,
    palette: list[AT.Color],
    ramps: dict[str, list[AT.Color]],
    mode: str = "calm",
    seed: int = 0,
) -> Image.Image:
    """Preserve the real Carbon Medium 64x64 surface texture inside 47-blob border cells!
    - `crop`: keeps exact flagstone bricks, water ripples, rice shoots & plowed furrows right to the edge.
    - `grain`: histogram-matched 16x16 organic weave with zero flat-color patches.
    """
    if mode == "water_h":
        # 16-periodic horizontal water streaks matching src_64's exact color histogram (zero 16px seams!)
        flat = list(src_64.get_flattened_data() if hasattr(src_64, "get_flattened_data") else src_64.getdata())
        counts: dict[AT.Color, int] = {}
        for px in flat:
            counts[px] = counts.get(px, 0) + 1
        ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
        total = sum(v for _, v in ordered)
        raw = [[(AT.h32(x, y, seed + 419) / 2147483647.5) - 1.0 for x in range(16)] for y in range(16)]
        field: list[tuple[float, int]] = []
        for y in range(16):
            for x in range(16):
                acc = sum(raw[y][(x + dx) % 16] * (5 - abs(dx)) for dx in range(-4, 5)) / 25.0
                v = 0.78 * acc + 0.14 * raw[(y - 1) % 16][x] * 0.2 + 0.22 * math.sin(2.0 * math.pi * (y * 2 + 0.4 * math.sin(2.0 * math.pi * x / 16.0)) / 16.0)
                field.append((v, y * 16 + x))
        field.sort(key=lambda it: it[0])
        buf: list[AT.Color] = [ordered[0][0]] * 256
        cum, ci = 0, 0
        cut = round(ordered[0][1] * 256 / total)
        for ri, (_v, pi) in enumerate(field):
            while ci + 1 < len(ordered) and ri >= cut:
                cum += ordered[ci][1]
                ci += 1
                cut = round((cum + ordered[ci][1]) * 256 / total)
            buf[pi] = ordered[ci][0]
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out
    if mode == "crop":
        return src_64.crop((0, 0, 16, 16)).copy()
    # Organic grain or periodic horizontal water wave preserving src_64's exact color histogram
    flat = list(src_64.get_flattened_data() if hasattr(src_64, "get_flattened_data") else src_64.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
    total = sum(v for _, v in ordered)
    raw = [[(AT.h32(x, y, seed + 613) / 2147483647.5) - 1.0 for x in range(16)] for y in range(16)]
    horiz = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            horiz[y][x] = (raw[y][(x - 2) % 16] + 2 * raw[y][(x - 1) % 16] + 3 * raw[y][x] + 2 * raw[y][(x + 1) % 16] + raw[y][(x + 2) % 16]) / 9.0
    field: list[tuple[float, int]] = []
    tau = 2.0 * math.pi
    for y in range(16):
        for x in range(16):
            v = (horiz[(y - 1) % 16][x] + 2 * horiz[y][x] + horiz[(y + 1) % 16][x]) / 4.0
            if mode == "water":
                swell = 0.18 * math.sin(tau * y / 16.0 + 0.55 * math.sin(tau * x / 16.0)) + 0.82 * v
                field.append((swell, y * 16 + x))
            else:
                field.append((v + ((AT.h32(x, y, seed + 977) % 17) - 8) * 0.008, y * 16 + x))
    field.sort(key=lambda it: it[0])
    buf: list[AT.Color] = [ordered[0][0]] * 256
    cum, ci = 0, 0
    cut = round(ordered[0][1] * 256 / total)
    for ri, (_v, pi) in enumerate(field):
        while ci + 1 < len(ordered) and ri >= cut:
            cum += ordered[ci][1]
            ci += 1
            cut = round((cum + ordered[ci][1]) * 256 / total)
        buf[pi] = ordered[ci][0]
    out = Image.new("RGBA", (16, 16))
    out.putdata(buf)
    return out


AT._make_inner_16 = _joseon_inner_16

NATURE_DIR = ROOT / "tiledata" / "joseon-ogv2" / "terrains-nature" / "pieces"
VILLAGE_DIR = ROOT / "tiledata" / "joseon-ogv2" / "terrains-village" / "pieces"
BIOMES_DIR = ROOT / "tiledata" / "joseon-ogv2" / "terrains-biomes" / "pieces"
OUT_ROOT = ROOT / "tiledata" / "joseon-ogv2" / "terrains-autotile"
AUTOTILE_DIR = OUT_ROOT / "autotile"
ASSEMBLED_DIR = OUT_ROOT / "assembled"


def find_piece(name: str) -> Path:
    for d in (NATURE_DIR, VILLAGE_DIR, BIOMES_DIR):
        p = d / f"{name}.png"
        if p.exists():
            return p
    raise FileNotFoundError(f"Missing terrain piece: {name}.png")


def build_all() -> dict[str, dict]:
    AUTOTILE_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    grass = find_piece("js-trn-grass")
    forest = find_piece("js-trn-forest-leaf")
    snow = find_piece("js-trn-snow-field")
    haunted = find_piece("js-trn-haunted-soil")
    mtn_rock = find_piece("js-trn-mountain-rock")
    river = find_piece("js-trn-river-water")

    specs = [
        # (slug, inside_piece, outside_piece, mode, cfg)
        (
            "dirt-road",
            "js-trn-dirt-road",
            grass,
            "ground",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 101,
                "in_mode": "grain",
                "north_face_cols": [("earth", 2), ("straw", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("earth", 2),
            },
        ),
        (
            "courtyard",
            "js-trn-courtyard",
            grass,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 1,
                "R": 3.5,
                "seed": 102,
                "in_mode": "crop",
                "north_face_cols": [("earth", 2), ("straw", 3)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("earth", 2),
            },
        ),
        (
            "stone-avenue",
            "js-trn-stone-avenue",
            grass,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.2,
                "seed": 103,
                "in_mode": "crop",
                "north_face_cols": [("flagstone", 2), ("stone", 3)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("flagstone", 2),
            },
        ),
        (
            "stone-avenue-forest",
            "js-trn-stone-avenue",
            forest,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.2,
                "seed": 104,
                "in_mode": "crop",
                "north_face_cols": [("flagstone", 2), ("stone", 3)],
                "rim_light_col": ("foliage", 2),
                "rim_dark_col": ("foliage", 1),
                "inner_shadow_col": ("flagstone", 2),
            },
        ),
        (
            "palace-court",
            "js-trn-palace-court",
            grass,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.0,
                "seed": 105,
                "in_mode": "crop",
                "north_face_cols": [("flagstone", 3), ("concrete", 3)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("flagstone", 2),
            },
        ),
        (
            "river-water",
            "js-trn-river-water",
            grass,
            "water",
            {
                "inset": {"N": 4, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 201,
                "in_mode": "water_h",
                "north_face_cols": [("earth", 1), ("stone", 2), ("flagstone", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("earth", 1),
                "inner_shadow_col": ("teal", 1),
            },
        ),
        (
            "river-water-forest",
            "js-trn-river-water",
            forest,
            "water",
            {
                "inset": {"N": 4, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 202,
                "in_mode": "water_h",
                "north_face_cols": [("earth", 1), ("stone", 2), ("flagstone", 2)],
                "rim_light_col": ("foliage", 2),
                "rim_dark_col": ("foliage", 1),
                "inner_shadow_col": ("teal", 1),
            },
        ),
        (
            "moat-water",
            "js-trn-moat-water",
            grass,
            "water",
            {
                "inset": {"N": 4, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.4,
                "seed": 203,
                "in_mode": "water_h",
                "north_face_cols": [("stone", 2), ("flagstone", 2), ("stone", 3)],
                "rim_light_col": ("flagstone", 3),
                "rim_dark_col": ("stone", 1),
                "inner_shadow_col": ("blue", 1),
            },
        ),
        (
            "forest-leaf",
            "js-trn-forest-leaf",
            grass,
            "feathered",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.5,
                "seed": 301,
                "in_mode": "grain",
                "north_face_cols": [("foliage", 2), ("moss", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("foliage", 1),
            },
        ),
        (
            "tall-reed",
            "js-trn-tall-reed",
            grass,
            "feathered",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.5,
                "seed": 302,
                "in_mode": "crop",
                "north_face_cols": [("moss", 2), ("straw", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("moss", 2),
                "inner_shadow_col": ("moss", 1),
            },
        ),
        (
            "mountain-rock",
            "js-trn-mountain-rock",
            grass,
            "ground",
            {
                "inset": {"N": 4, "E": 3, "S": 2, "W": 3},
                "amp": 1,
                "R": 3.5,
                "seed": 401,
                "in_mode": "crop",
                "north_face_cols": [("stone", 1), ("flagstone", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("stone", 1),
                "inner_shadow_col": ("stone", 1),
            },
        ),
        (
            "rice-paddy",
            "js-trn-rice-paddy",
            grass,
            "ground",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.0,
                "seed": 501,
                "in_mode": "crop",
                "north_face_cols": [("soil", 2), ("earth", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("soil", 1),
                "inner_shadow_col": ("soil", 1),
            },
        ),
        (
            "crop-field",
            "js-trn-crop-field",
            grass,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.0,
                "seed": 502,
                "in_mode": "crop",
                "north_face_cols": [("soil", 1), ("soil", 2)],
                "rim_light_col": ("moss", 3),
                "rim_dark_col": ("soil", 1),
                "inner_shadow_col": ("soil", 1),
            },
        ),
        # --- 6 Baram Expanded Biome Grounds ---
        (
            "snow-field",
            "js-trn-snow-field",
            grass,
            "feathered",
            {
                "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
                "amp": 2,
                "R": 4.5,
                "seed": 601,
                "in_mode": "grain",
                "north_face_cols": [("coolwhite", 2), ("coolwhite", 3)],
                "rim_light_col": ("white", 5),
                "rim_dark_col": ("coolwhite", 1),
                "inner_shadow_col": ("coolwhite", 2),
            },
        ),
        (
            "frozen-ice",
            "js-trn-frozen-ice",
            snow,
            "ground",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 602,
                "in_mode": "grain",
                "north_face_cols": [("coolwhite", 2), ("glass", 4)],
                "rim_light_col": ("white", 5),
                "rim_dark_col": ("glass", 3),
                "inner_shadow_col": ("glass", 2),
            },
        ),
        (
            "coral-seabed",
            "js-trn-coral-seabed",
            river,
            "ground",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 603,
                "in_mode": "grain",
                "north_face_cols": [("teal", 2), ("glass", 3)],
                "rim_light_col": ("glass", 4),
                "rim_dark_col": ("teal", 1),
                "inner_shadow_col": ("teal", 1),
            },
        ),
        (
            "haunted-soil",
            "js-trn-haunted-soil",
            grass,
            "feathered",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 2,
                "R": 4.2,
                "seed": 604,
                "in_mode": "grain",
                "north_face_cols": [("pavement", 1), ("stone", 1)],
                "rim_light_col": ("moss", 2),
                "rim_dark_col": ("ink", 1),
                "inner_shadow_col": ("ink", 1),
            },
        ),
        (
            "dungeon-flagstone",
            "js-trn-dungeon-flagstone",
            haunted,
            "ground",
            {
                "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
                "amp": 0,
                "R": 2.2,
                "seed": 605,
                "in_mode": "crop",
                "north_face_cols": [("stone", 1), ("flagstone", 2)],
                "rim_light_col": ("flagstone", 2),
                "rim_dark_col": ("ink", 1),
                "inner_shadow_col": ("stone", 1),
            },
        ),
        (
            "lava-basalt",
            "js-trn-lava-basalt",
            mtn_rock,
            "ground",
            {
                "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
                "amp": 1,
                "R": 3.5,
                "seed": 606,
                "in_mode": "grain",
                "north_face_cols": [("asphalt", 1), ("aka", 2)],
                "rim_light_col": ("cha", 3),
                "rim_dark_col": ("ink", 0),
                "inner_shadow_col": ("asphalt", 1),
            },
        ),
    ]

    summary: dict[str, dict] = {}
    for slug, inside_name, outside_path, mode, cfg in specs:
        in_path = find_piece(inside_name)
        tdir = AUTOTILE_DIR / slug
        tdir.mkdir(parents=True, exist_ok=True)
        aset = AT.synthesize_autotile_set(
            f"js_ogv2_{slug}",
            in_path,
            outside_path,
            cfg,
        )
        cells = aset.cells
        inner_4x4 = aset.bodies_16
        sample_sheet = aset.sample_sheet

        for mask, cell_img in cells.items():
            cell_img.save(tdir / f"mask_{mask:03d}.png")
        for idx, cell_img in enumerate(inner_4x4):
            cell_img.save(tdir / f"inner_{idx:02d}.png")
        sample_sheet.save(ASSEMBLED_DIR / f"{slug}.png")
        summary[slug] = {
            "inside": inside_name,
            "outside": outside_path.stem,
            "mode": mode,
            "masks": len(cells),
            "innerVariants": len(inner_4x4),
            "sheet": str((ASSEMBLED_DIR / f"{slug}.png").relative_to(ROOT)),
        }
        print(f"[OK] {slug:22s} ({mode:9s}) -> {len(cells)} masks + {len(inner_4x4)} inner variants")

    (OUT_ROOT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def render_demo_comparison() -> Path:
    """Render a side-by-side 24x18 Joseon village vignette:
    Left = OLD joseon_baram ground (16-mask, noisy grass, green halo)
    Right = NEW object-gen-v2 remastered 47-blob ground (calm low-contrast + zero halo!)
    with the EXACT same Joseon buildings, bridge, pavilion & trees overlaid on top!
    """
    ts = json.loads((ROOT / "src" / "assets" / "joseonBaramTileset.json").read_text(encoding="utf-8"))
    sheet = Image.open(ROOT / "public" / "assets" / "joseon-baram" / "joseon-baram-chipset.png").convert("RGBA")
    cols = ts["tilesPerRow"]
    kits = {k["id"]: k for k in ts["structureKits"]}

    def get_old_tile(tid: int) -> Image.Image:
        r, c = divmod(tid, cols)
        return sheet.crop((c * 16, r * 16, (c + 1) * 16, (r + 1) * 16))

    def stamp_kit(canvas: Image.Image, kit_id: str, gx: int, gy: int) -> None:
        k = kits[kit_id]
        for dy, row in enumerate(k["rows"]):
            up = row.get("upperTiles") or []
            for dx, tid in enumerate(up):
                if tid >= 0:
                    tile = get_old_tile(tid)
                    canvas.alpha_composite(tile, ((gx + dx) * 16, (gy + dy) * 16))

    W, H = 24, 18
    # Layout grid: G=grass, F=forest, R=dirt road, S=stone avenue, W=water, P=rice paddy
    grid = [["G"] * W for _ in range(H)]
    # Dark forest in top-left & left
    for y in range(0, 10):
        for x in range(0, 10):
            if (x - 4) ** 2 + (y - 4) ** 2 <= 30:
                grid[y][x] = "F"
    # Curved river on the right
    for y in range(H):
        cx = 17 + (1 if 5 <= y <= 11 else 0)
        for dx in range(-1, 2):
            grid[y][cx + dx] = "W"
    # Pond bulge in bottom-left
    for y in range(12, 17):
        for x in range(2, 8):
            if (x - 5) ** 2 + (y - 14) ** 2 <= 7:
                grid[y][x] = "W"
    # Winding dirt road E-W across bridge + N-S branch
    for x in range(0, W):
        grid[9][x] = "R"
        grid[10][x] = "R"
    for y in range(3, 18):
        grid[y][10] = "R"
        grid[y][11] = "R"
    # Stone avenue curving through the dark forest
    for x in range(2, 11):
        grid[6][x] = "S"
        grid[7][x] = "S"
    # Rice paddy bottom-right
    for y in range(13, 17):
        for x in range(12, 16):
            grid[y][x] = "P"

    # Compute 8-bit neighbor mask for a predicate
    def nmask(x: int, y: int, pred) -> int:
        offs = [(1, 0, -1), (2, 1, 0), (4, 0, 1), (8, -1, 0), (16, 1, -1), (32, 1, 1), (64, -1, 1), (128, -1, -1)]
        m = 0
        for bit, dx, dy in offs:
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx >= W or ny >= H or pred(grid[ny][nx]):
                m |= bit
        return AT.canon(m)

    # --- Render OLD ground ---
    old_groups = {g["id"]: g for g in ts["autotileGroups"]}
    old_img = Image.new("RGBA", (W * 16, H * 16))
    for y in range(H):
        for x in range(W):
            ch = grid[y][x]
            if ch == "G":
                tid = (x + y * 3) % 4
            elif ch == "F":
                m = nmask(x, y, lambda c: c in ("F", "S"))
                tid = old_groups["jb_fld_forest32_autotile"]["variantMap"][str(m)]
            elif ch == "R":
                m = nmask(x, y, lambda c: c in ("R", "S"))
                tid = old_groups["jb_road64_autotile"]["variantMap"][str(m)]
            elif ch == "S":
                m = nmask(x, y, lambda c: c in ("S", "R"))
                tid = old_groups["jb_slab_edge16_autotile"]["variantMap"][str(m)]
            elif ch == "W":
                m = nmask(x, y, lambda c: c == "W")
                tid = old_groups["jb_water47_autotile"]["variantMap"][str(m)]
            else:
                m = nmask(x, y, lambda c: c == "P")
                tid = old_groups["jb_rice16_autotile"]["variantMap"][str(m)]
            old_img.paste(get_old_tile(tid), (x * 16, y * 16))

    # --- Render NEW remastered 47-blob ground ---
    grass_64 = Image.open(find_piece("js-trn-grass")).convert("RGBA")
    cache: dict[tuple[str, int], Image.Image] = {}

    def new_cell(slug: str, mask: int, x: int, y: int) -> Image.Image:
        if mask == 255:
            idx = (y % 4) * 4 + (x % 4)
            key = (f"{slug}:in", idx)
            if key not in cache:
                cache[key] = Image.open(AUTOTILE_DIR / slug / f"inner_{idx:02d}.png").convert("RGBA")
            return cache[key]
        key = (slug, mask)
        if key not in cache:
            cache[key] = Image.open(AUTOTILE_DIR / slug / f"mask_{mask:03d}.png").convert("RGBA")
        return cache[key]

    new_img = Image.new("RGBA", (W * 16, H * 16))
    for y in range(H):
        for x in range(W):
            ch = grid[y][x]
            if ch == "G":
                cx, cy = (x % 4) * 16, (y % 4) * 16
                tile = grass_64.crop((cx, cy, cx + 16, cy + 16))
            elif ch == "F":
                m = nmask(x, y, lambda c: c in ("F", "S"))
                tile = new_cell("forest-leaf", m, x, y)
            elif ch == "R":
                m = nmask(x, y, lambda c: c in ("R", "S"))
                tile = new_cell("dirt-road", m, x, y)
            elif ch == "S":
                in_forest = any(
                    0 <= x + dx < W and 0 <= y + dy < H and grid[y + dy][x + dx] == "F"
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                )
                m = nmask(x, y, lambda c: c in ("S", "R"))
                tile = new_cell("stone-avenue-forest" if in_forest else "stone-avenue", m, x, y)
            elif ch == "W":
                m = nmask(x, y, lambda c: c == "W")
                tile = new_cell("river-water", m, x, y)
            else:
                m = nmask(x, y, lambda c: c == "P")
                tile = new_cell("rice-paddy", m, x, y)
            new_img.paste(tile, (x * 16, y * 16))

    # Overlay identical Joseon structures & props onto BOTH canvases
    overlays = [
        ("jb-bridge", 16, 8),
        ("jb-giwa_house_5", 2, 0),
        ("jb-thatch_jumak", 12, 2),
        ("jb-pavilion_5", 19, 11),
        ("jb-zelkova_a", 12, 11),
        ("jb-pine_a", 0, 6),
        ("jb-willow", 14, 12),
        ("jb-well", 8, 11),
        ("jb-lantern", 15, 8),
    ]
    for kit_id, gx, gy in overlays:
        stamp_kit(old_img, kit_id, gx, gy)
        stamp_kit(new_img, kit_id, gx, gy)

    old_img.save(OUT_ROOT / "preview-old.png")
    new_img.save(OUT_ROOT / "preview-new.png")
    # Also save side-by-side combined PNG
    gap = 12
    combo = Image.new("RGBA", (W * 16 * 2 + gap, H * 16), (24, 24, 28, 255))
    combo.paste(old_img, (0, 0))
    combo.paste(new_img, (W * 16 + gap, 0))
    out_path = OUT_ROOT / "preview-before-after.png"
    combo.save(out_path)
    print("Saved comparison ->", out_path)
    return out_path


if __name__ == "__main__":
    build_all()
    render_demo_comparison()
