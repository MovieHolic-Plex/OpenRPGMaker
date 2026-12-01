#!/usr/bin/env python3
"""Synthesize Beodeul City v3 47-blob + 4x4 (16-body) autotiles:
- 4 Animated Core Water autotiles (8 frames @ 8fps: stationary 3/4 natural bank + 1px flow & ripples)
- 7 Feathered Natural/elven_journey Grass autotiles (organic blade/flower transition onto meadow grass)
- 10 Natural/elven_journey/monster_hunter Ground autotiles (3/4 bevel/natural edge transition onto grass)

Outputs individual 16x16 cells into `tiledata/beodeul-ogv2-v3/autotile/<slug>/` and
288x240 assembled showcase sheets into `tiledata/beodeul-ogv2-v3/assembled/`.
"""
from __future__ import annotations

import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))

import autotile_engine as AT  # noqa: E402

V2_PIECES_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2" / "pieces"
BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v3"
PIECES_DIR = BUNDLE_DIR / "pieces"
AUTOTILE_DIR = BUNDLE_DIR / "autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"

TAU = 2.0 * math.pi
WATER_FRAMES = 8


def _histogram_periodic_16(in_img: Image.Image, seed: int, rx: int = 1, ry: int = 1) -> Image.Image:
    flat = list(in_img.get_flattened_data() if hasattr(in_img, "get_flattened_data") else in_img.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
    total = sum(v for _, v in ordered)

    raw = [[(AT.h32(x, y, seed + 613) / 2147483647.5) - 1.0 for x in range(16)] for y in range(16)]
    horiz = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % 16]
                wsum += wt
            horiz[y][x] = acc / wsum
    field: list[tuple[float, int]] = []
    for y in range(16):
        for x in range(16):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % 16][x]
                wsum += wt
            tiny = ((AT.h32(x, y, seed + 977) % 17) - 8) * 0.008
            field.append(((acc / wsum) + tiny, y * 16 + x))
    field.sort(key=lambda item: item[0])

    buf: list[AT.Color] = [ordered[0][0]] * 256
    cum = 0
    color_idx = 0
    cut = round(ordered[0][1] * 256 / total)
    for rank_i, (_val, pix_idx) in enumerate(field):
        while color_idx + 1 < len(ordered) and rank_i >= cut:
            cum += ordered[color_idx][1]
            color_idx += 1
            cut = round((cum + ordered[color_idx][1]) * 256 / total)
        buf[pix_idx] = ordered[color_idx][0]

    out = Image.new("RGBA", (16, 16))
    out.putdata(buf)
    return out


def _v3_inner_16(
    src_64: Image.Image,
    palette: list[AT.Color],
    ramps: dict[str, list[AT.Color]],
    mode: str = "calm",
    seed: int = 0,
) -> Image.Image:
    return _histogram_periodic_16(src_64, seed=seed, rx=2, ry=1)


AT._make_inner_16 = _v3_inner_16


def _water_inner_16(in_img: Image.Image, frame: int, n_frames: int, seed: int) -> Image.Image:
    """16-periodic horizontal water wave cell matching `in_img`'s exact color histogram."""
    flat = list(in_img.get_flattened_data() if hasattr(in_img, "get_flattened_data") else in_img.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (AT._luma(kv[0]), kv[0][0], kv[0][1], kv[0][2]))
    total = sum(v for _, v in ordered)

    phi = TAU * (frame / float(n_frames))
    shift_x = frame % 16  # 1px/frame smooth shoreline drift!
    raw = [[(AT.h32((x - shift_x) % 16, y % 16, seed + 311) / 2147483647.5) - 1.0 for x in range(16)] for y in range(16)]
    horiz_w = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            horiz_w[y][x] = (
                raw[y][(x - 2) % 16] * 1.0
                + raw[y][(x - 1) % 16] * 2.0
                + raw[y][x] * 3.0
                + raw[y][(x + 1) % 16] * 2.0
                + raw[y][(x + 2) % 16] * 1.0
            ) / 9.0
    field: list[tuple[float, int]] = []
    for y in range(16):
        for x in range(16):
            g_acc = (horiz_w[(y - 1) % 16][x] + 2.0 * horiz_w[y][x] + horiz_w[(y + 1) % 16][x]) / 4.0
            swell = 0.14 * math.sin(TAU * y / 16.0 + 0.5 * math.sin(TAU * x / 16.0 + phi) + phi) + 0.86 * g_acc
            field.append((swell, y * 16 + x))
    field.sort(key=lambda item: item[0])

    buf: list[AT.Color] = [ordered[0][0]] * 256
    cum = 0
    color_idx = 0
    cut = round(ordered[0][1] * 256 / total)
    for rank_i, (_val, pix_idx) in enumerate(field):
        while color_idx + 1 < len(ordered) and rank_i >= cut:
            cum += ordered[color_idx][1]
            color_idx += 1
            cut = round((cum + ordered[color_idx][1]) * 256 / total)
        buf[pix_idx] = ordered[color_idx][0]

    out = Image.new("RGBA", (16, 16))
    out.putdata(buf)
    return out


def _build_sample_sheet(
    gid: str,
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    out_img: Image.Image,
    allowed_rgb: set[AT.RGB],
) -> Image.Image:
    out_cell = out_img.crop((0, 0, 16, 16))
    out_bodies_16 = [
        out_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    sheet = Image.new("RGBA", (AT.SHEET_COLS * 16, AT.SHEET_ROWS * 16))
    g = AT.sample_mask()
    for y in range(AT.MASK_ROWS):
        for x in range(AT.SHEET_COLS):
            if g[y][x]:
                m = AT.mask_at(g, x, y)
                tile_im = bodies_16[(y % 4) * 4 + (x % 4)] if m == 255 else cells[m]
            else:
                tile_im = out_bodies_16[(y % 4) * 4 + (x % 4)]
            sheet.paste(tile_im, (x * 16, y * 16))

    placed_so_far = AT.cell_set(sheet.crop((0, 0, AT.SHEET_COLS * 16, AT.MASK_ROWS * 16)))
    explicit_queue: list[Image.Image] = []
    for m in AT.CANON:
        if cells[m].tobytes() not in placed_so_far:
            explicit_queue.append(cells[m])
    if cells[255].tobytes() not in {im.tobytes() for im in explicit_queue}:
        explicit_queue.append(cells[255])
    for bim in bodies_16:
        explicit_queue.append(bim)
    explicit_queue.append(out_cell)

    extra_slots = [(x, AT.MASK_ROWS + dy) for dy in range(AT.EXTRA_ROWS) for x in range(AT.SHEET_COLS)]
    if len(explicit_queue) > len(extra_slots):
        raise ValueError(f"{gid}: explicit_queue ({len(explicit_queue)}) > extra_slots ({len(extra_slots)})")
    for idx, (sx, sy) in enumerate(extra_slots):
        tile_im = explicit_queue[idx] if idx < len(explicit_queue) else bodies_16[(idx - len(explicit_queue)) % 16]
        sheet.paste(tile_im, (sx * 16, sy * 16))

    for m in AT.CANON:
        AT._validate_rgba_image(cells[m], f"{gid}:cells[{m}]", allowed_rgb, expected_size=(16, 16))
    for idx, bim in enumerate(bodies_16):
        AT._validate_rgba_image(bim, f"{gid}:bodies_16[{idx}]", allowed_rgb, expected_size=(16, 16))
    AT._validate_rgba_image(sheet, f"{gid}:sample_sheet", allowed_rgb, expected_size=(288, 240))

    sheet_bytes = AT.cell_set(sheet)
    for m in AT.CANON:
        if cells[m].tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: cells[{m}] missing from sample_sheet")
    for idx, bim in enumerate(bodies_16):
        if bim.tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: bodies_16[{idx}] missing from sample_sheet")
    return sheet


def synthesize_animated_water(
    slug: str,
    piece_dir: Path,
    piece_stem: str,
    out_img: Image.Image,
    cfg: dict[str, object],
    n_frames: int = WATER_FRAMES,
) -> list[tuple[dict[int, Image.Image], list[Image.Image], Image.Image]]:
    """Synthesize N-frame animated 47-blob + 16-body liquid autotile with stationary 3/4 natural bank."""
    allowed_rgb, ramps = AT._get_fable_palette()
    inset = dict(cfg["inset"])  # type: ignore[arg-type]
    amp = int(cfg["amp"])  # type: ignore[arg-type]
    radius = float(cfg["R"])  # type: ignore[arg-type]
    seed = int(cfg["seed"])  # type: ignore[arg-type]

    bank_top_col = AT._parse_color(cfg["bank_top_col"], ramps)
    bank_face_cols = [AT._parse_color(col, ramps) for col in cfg["bank_face_cols"]]  # type: ignore[union-attr]
    wet_rim_col = AT._parse_color(cfg["wet_rim_col"], ramps)
    shallow_col = AT._parse_color(cfg["shallow_col"], ramps)
    foam_col = AT._parse_color(cfg["foam_col"], ramps)

    out_cell = out_img.crop((0, 0, 16, 16))
    out_px = out_cell.load()

    frames_out: list[tuple[dict[int, Image.Image], list[Image.Image], Image.Image]] = []
    for f in range(n_frames):
        in_img = Image.open(piece_dir / f"{piece_stem}-f{f}.png").convert("RGBA")
        AT._validate_rgba_image(in_img, f"{slug}-f{f}:in_img", allowed_rgb, expected_size=(64, 64))
        in_base_16 = _water_inner_16(in_img, frame=f, n_frames=n_frames, seed=seed)
        in_px = in_base_16.load()

        def paint_water_px(m: int, x: int, y: int) -> AT.Color:
            if m == 255:
                return in_px[x, y]
            d, eff = AT._depth_and_side(m, x, y, inset, amp, radius, seed)
            base_in: AT.Color = in_px[x, y]
            base_out: AT.Color = out_px[x, y]
            if eff is None or d >= 2.2:
                return base_in
            if d >= 0.0:
                shimmer = ((x + y + f + (AT.h32(x, y, seed + 71) % 4)) % n_frames in (0, 1))
                if eff == "N":
                    if d < 0.95:
                        return wet_rim_col
                    return foam_col if shimmer else shallow_col
                if d < 0.95:
                    return foam_col if shimmer else shallow_col
                return base_in

            e = -d
            if eff == "N":
                if e <= 1.0:
                    return bank_face_cols[min(len(bank_face_cols) - 1, 1)]
                if e <= 2.0:
                    return bank_face_cols[0]
                if e <= 3.0:
                    return bank_top_col
                return base_out
            if eff == "S":
                if e <= 1.0:
                    return wet_rim_col
                if e <= 2.0:
                    return bank_top_col
                return base_out
            if e <= 1.0:
                return bank_face_cols[0]
            if e <= 2.0:
                return bank_top_col
            return base_out

        cells: dict[int, Image.Image] = {}
        for m in AT.CANON:
            if m == 255:
                cells[m] = in_base_16.copy()
            else:
                im = Image.new("RGBA", (16, 16))
                im.putdata([paint_water_px(m, x, y) for y in range(16) for x in range(16)])
                cells[m] = im

        bodies_16 = [
            in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
            for ty in range(4)
            for tx in range(4)
        ]
        sheet = _build_sample_sheet(f"{slug}-f{f}", cells, bodies_16, out_img, allowed_rgb)
        frames_out.append((cells, bodies_16, sheet))
    return frames_out


def synthesize_feathered_grass(
    slug: str,
    piece_stem: str,
    out_img: Image.Image,
    cfg: dict[str, object],
) -> tuple[dict[int, Image.Image], list[Image.Image], Image.Image]:
    allowed_rgb, ramps = AT._get_fable_palette()
    in_img = Image.open(PIECES_DIR / f"{piece_stem}.png").convert("RGBA")
    AT._validate_rgba_image(in_img, f"{slug}:in_img", allowed_rgb, expected_size=(64, 64))
    inset = dict(cfg["inset"])  # type: ignore[arg-type]
    amp = int(cfg["amp"])  # type: ignore[arg-type]
    radius = float(cfg["R"])  # type: ignore[arg-type]
    seed = int(cfg["seed"])  # type: ignore[arg-type]
    tuft_shadow = AT._parse_color(cfg["tuft_shadow"], ramps)
    tuft_tip = AT._parse_color(cfg["tuft_tip"], ramps)

    in_base_16 = _histogram_periodic_16(in_img, seed=seed + 19, rx=2, ry=1)
    if slug == "grass-blue-moonflower":
        bp = in_base_16.load()
        b_hi, b_mid = AT._parse_color(("glass", 5), ramps), AT._parse_color(("blue", 4), ramps)
        for fx, fy in ((4, 5), (11, 11)):
            bp[fx, fy] = b_hi
            bp[fx - 1, fy] = b_mid
            bp[fx + 1, fy] = b_mid
            bp[fx, fy - 1] = b_mid
    elif slug == "grass-white-flower":
        bp = in_base_16.load()
        w_hi, y_mid = AT._parse_color(("coolwhite", 3), ramps), AT._parse_color(("straw", 4), ramps)
        for fx, fy in ((4, 5), (11, 11)):
            bp[fx, fy] = y_mid
            bp[fx - 1, fy] = w_hi
            bp[fx + 1, fy] = w_hi
            bp[fx, fy - 1] = w_hi
    out_cell = out_img.crop((0, 0, 16, 16))
    out_px = out_cell.load()
    in_px = in_base_16.load()

    def paint_turf_px(m: int, x: int, y: int) -> AT.Color:
        if m == 255:
            return in_px[x, y]
        d, eff = AT._depth_and_side(m, x, y, inset, amp, radius, seed)
        base_in: AT.Color = in_px[x, y]
        base_out: AT.Color = out_px[x, y]
        if eff is None or d >= 1.8:
            return base_in
        edge_safe = 2 <= x <= 13 and 2 <= y <= 13
        jitter = ((AT.h32(x // 2, y // 2, seed + 97) % 5) - 2) * 0.55 if edge_safe else 0.0
        dj = d + jitter
        if dj >= 0.45:
            return base_in
        if dj >= -0.45:
            if eff in ("N", "W"):
                return tuft_tip if (x + y) % 2 == 0 else base_in
            return tuft_shadow if (x + y) % 3 == 0 else base_in
        if dj >= -1.25 and edge_safe and (AT.h32(x // 2, y, seed + 131) % 3 == 0):
            return tuft_tip if eff == "N" else base_in
        return base_out

    cells: dict[int, Image.Image] = {}
    for m in AT.CANON:
        if m == 255:
            cells[m] = in_base_16.copy()
        else:
            im = Image.new("RGBA", (16, 16))
            im.putdata([paint_turf_px(m, x, y) for y in range(16) for x in range(16)])
            cells[m] = im

    bodies_16 = [
        in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    sheet = _build_sample_sheet(slug, cells, bodies_16, out_img, allowed_rgb)
    return cells, bodies_16, sheet


WATER_SPECS: list[tuple[str, str, dict[str, object]]] = [
    (
        "water-clear-brook",
        "bd-v3-wat-clear-brook",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 3101,
            "bank_top_col": ("lawn", 2),
            "bank_face_cols": [("stone", 2), ("flagstone", 2)],
            "wet_rim_col": ("glass", 3),
            "shallow_col": ("teal", 3),
            "foam_col": ("glass", 5),
        },
    ),
    (
        "water-deep-sea",
        "bd-v3-wat-deep-sea",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 3203,
            "bank_top_col": ("lawn", 2),
            "bank_face_cols": [("earth", 1), ("stone", 2)],
            "wet_rim_col": ("blue", 1),
            "shallow_col": ("blue", 2),
            "foam_col": ("glass", 4),
        },
    ),
    (
        "water-jade-pond",
        "bd-v3-wat-jade-pond",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.5,
            "seed": 3307,
            "bank_top_col": ("moss", 2),
            "bank_face_cols": [("foliage", 2), ("midori", 1)],
            "wet_rim_col": ("teal", 1),
            "shallow_col": ("teal", 2),
            "foam_col": ("teal", 4),
        },
    ),
    (
        "water-marsh-bog",
        "bd-v3-wat-marsh-bog",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.5,
            "seed": 3409,
            "bank_top_col": ("moss", 2),
            "bank_face_cols": [("soil", 1), ("moss", 1)],
            "wet_rim_col": ("moss", 0),
            "shallow_col": ("moss", 1),
            "foam_col": ("moss", 3),
        },
    ),
]

GRASS_SPECS: list[tuple[str, str, dict[str, object]]] = [
    (
        "grass-clover",
        "bd-v3-grs-clover",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4101,
            "tuft_shadow": ("lawn", 2),
            "tuft_tip": ("lawn", 4),
        },
    ),
    (
        "grass-tall",
        "bd-v3-grs-tall",
        {
            "inset": {"N": 2, "E": 2, "S": 3, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 4203,
            "tuft_shadow": ("lawn", 1),
            "tuft_tip": ("lawn", 4),
        },
    ),
    (
        "grass-moss",
        "bd-v3-grs-moss",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4307,
            "tuft_shadow": ("midori", 2),
            "tuft_tip": ("midori", 4),
        },
    ),
    (
        "grass-dry",
        "bd-v3-grs-dry",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4409,
            "tuft_shadow": ("straw", 2),
            "tuft_tip": ("straw", 3),
        },
    ),
    (
        "grass-heath",
        "bd-v3-grs-heath",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4507,
            "tuft_shadow": ("moss", 2),
            "tuft_tip": ("pink", 3),
        },
    ),
    (
        "grass-blue-moonflower",
        "bd-v3-grs-blue-moonflower",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4603,
            "tuft_shadow": ("lawn", 2),
            "tuft_tip": ("blue", 4),
        },
    ),
    (
        "grass-white-flower",
        "bd-v3-grs-white-flower",
        {
            "inset": {"N": 3, "E": 3, "S": 3, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 4709,
            "tuft_shadow": ("lawn", 3),
            "tuft_tip": ("cream", 4),
        },
    ),
]

GROUND_SPECS: list[tuple[str, str, dict[str, object]]] = [
    (
        "ground-red-ochre",
        "bd-v3-gnd-red-ochre",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.0,
            "seed": 5101,
            "in_mode": "calm",
            "north_face_cols": [("aka", 3), ("cha", 4)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("aka", 3),
        },
    ),
    (
        "ground-wet-mud",
        "bd-v3-gnd-wet-mud",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 5203,
            "in_mode": "calm",
            "north_face_cols": [("soil", 1), ("darkwood", 3)],
            "rim_light_col": ("moss", 2),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("soil", 1),
        },
    ),
    (
        "ground-beach-sand",
        "bd-v3-gnd-beach-sand",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4.2,
            "seed": 5309,
            "in_mode": "calm",
            "north_face_cols": [("cream", 2), ("straw", 4)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("straw", 4),
        },
    ),
    (
        "ground-river-gravel",
        "bd-v3-gnd-river-gravel",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 3.8,
            "seed": 5407,
            "in_mode": "calm",
            "north_face_cols": [("flagstone", 2), ("stone", 2)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("flagstone", 2),
        },
    ),
    (
        "ground-forest-humus",
        "bd-v3-gnd-forest-humus",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 5501,
            "in_mode": "calm",
            "north_face_cols": [("soil", 2), ("cedar", 2)],
            "rim_light_col": ("moss", 2),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("soil", 2),
        },
    ),
    (
        "ground-limestone",
        "bd-v3-gnd-limestone",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.5,
            "seed": 5609,
            "in_mode": "calm",
            "north_face_cols": [("flagstone", 3), ("concrete", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("flagstone", 3),
        },
    ),
    (
        "ground-elven-marble",
        "bd-v3-gnd-elven-marble",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.2,
            "seed": 5711,
            "in_mode": "calm",
            "north_face_cols": [("coolwhite", 2), ("white", 3)],
            "rim_light_col": ("moss", 4),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("coolwhite", 2),
        },
    ),
    (
        "ground-scorched-battle",
        "bd-v3-gnd-scorched-battle",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 5813,
            "in_mode": "calm",
            "north_face_cols": [("asphalt", 1), ("tarmac", 2)],
            "rim_light_col": ("straw", 2),
            "rim_dark_col": ("soil", 1),
            "inner_shadow_col": ("asphalt", 1),
        },
    ),
    (
        "ground-northern-snow",
        "bd-v3-gnd-northern-snow",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4.5,
            "seed": 5903,
            "in_mode": "calm",
            "north_face_cols": [("coolwhite", 2), ("coolwhite", 3)],
            "rim_light_col": ("white", 5),
            "rim_dark_col": ("coolwhite", 1),
            "inner_shadow_col": ("coolwhite", 2),
        },
    ),
    (
        "ground-corrupt-miasma",
        "bd-v3-gnd-corrupt-miasma",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 5957,
            "in_mode": "calm",
            "north_face_cols": [("ink", 1), ("pavement", 1)],
            "rim_light_col": ("pink", 2),
            "rim_dark_col": ("stone", 0),
            "inner_shadow_col": ("ink", 1),
        },
    ),
]


def main() -> None:
    out_grass = Image.open(V2_PIECES_DIR / "bd-v2-ter-meadow-grass.png").convert("RGBA")

    with tempfile.TemporaryDirectory(prefix="ogv2_bd_v3_at_") as tmp_s:
        tmp = Path(tmp_s)
        tmp_at = tmp / "autotile"
        tmp_asm = tmp / "assembled"
        tmp_at.mkdir(parents=True)
        tmp_asm.mkdir(parents=True)

        for slug, stem, cfg in WATER_SPECS:
            frames_res = synthesize_animated_water(slug, PIECES_DIR, stem, out_grass, cfg, n_frames=WATER_FRAMES)
            cell_dir = tmp_at / slug
            cell_dir.mkdir(parents=True)
            for f, (cells, bodies_16, sheet) in enumerate(frames_res):
                for m in AT.CANON:
                    cells[m].save(cell_dir / f"m{m:03d}_f{f}.png", optimize=True)
                for idx, bim in enumerate(bodies_16):
                    bim.save(cell_dir / f"b{idx:02d}_f{f}.png", optimize=True)
                sheet.save(tmp_asm / f"bd-v3-at-{slug}-f{f}.png", optimize=True)
            print(f"PASS water8f {slug:24s} -> 47x8 canon + 16x8 bodies + 8x 288x240 sheets")

        for slug, stem, cfg in GRASS_SPECS:
            cells, bodies_16, sheet = synthesize_feathered_grass(slug, stem, out_grass, cfg)
            cell_dir = tmp_at / slug
            cell_dir.mkdir(parents=True)
            for m in AT.CANON:
                cells[m].save(cell_dir / f"m{m:03d}.png", optimize=True)
            for idx, bim in enumerate(bodies_16):
                bim.save(cell_dir / f"b{idx:02d}.png", optimize=True)
            sheet.save(tmp_asm / f"bd-v3-at-{slug}.png", optimize=True)
            print(f"PASS grass   {slug:24s} -> 47 canon + 16 bodies + 288x240 sheet")

        for slug, stem, cfg in GROUND_SPECS:
            res = AT.synthesize_autotile_set(
                f"bd-v3-at-{slug}",
                PIECES_DIR / f"{stem}.png",
                out_grass,
                cfg,
            )
            cell_dir = tmp_at / slug
            cell_dir.mkdir(parents=True)
            for m in AT.CANON:
                res.cells[m].save(cell_dir / f"m{m:03d}.png", optimize=True)
            for idx, bim in enumerate(res.bodies_16):
                bim.save(cell_dir / f"b{idx:02d}.png", optimize=True)
            res.sample_sheet.save(tmp_asm / f"bd-v3-at-{slug}.png", optimize=True)
            print(f"PASS ground  {slug:24s} -> 47 canon + 16 bodies + 288x240 sheet")

        if AUTOTILE_DIR.exists():
            shutil.rmtree(AUTOTILE_DIR)
        if ASSEMBLED_DIR.exists():
            shutil.rmtree(ASSEMBLED_DIR)
        shutil.copytree(tmp_at, AUTOTILE_DIR)
        shutil.copytree(tmp_asm, ASSEMBLED_DIR)

    print(f"Synthesized 21 v3 terrain autotiles into {AUTOTILE_DIR.relative_to(ROOT)} & {ASSEMBLED_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
