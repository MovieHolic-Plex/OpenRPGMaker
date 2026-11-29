"""Reusable Beodeul-standard low-contrast 47-blob 8-direction autotile synthesizer.

Outer pixels beyond the 3D stone curb / wavy snowbank / scalloped shoreline use the exact
16x16-periodic base ground weave (`grass_weave_16` / `snow_weave_16`), eliminating any
rectangular border halo on `lowerTiles` while maintaining `av=0` (`opaque=256`).
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from PIL import Image

TILE_SIZE = 16
SHEET_COLS = 18
MASK_ROWS = 13
EXTRA_ROWS = 2
SHEET_ROWS = MASK_ROWS + EXTRA_ROWS  # 15 -> 288x240

DIRS: dict[str, int] = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8,
    "NE": 16,
    "SE": 32,
    "SW": 64,
    "NW": 128,
}

_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = _ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]

BD_GRASS_16: tuple[str, ...] = (
    "0011111121111111",
    "1112111111111111",
    "1111111101001211",
    "0110131110001111",
    "1010120111011010",
    "1011100111001010",
    "1000101111100010",
    "0111100111111110",
    "1010111111112121",
    "1111011112112112",
    "2221111111223112",
    "1111112111122111",
    "1111211111210111",
    "1111112121221111",
    "1111111122111111",
    "1111111111111111",
)

SHAPES: tuple[list[int], ...] = (
    [0, 0, 0, 1, 2, 2, 2, 1, 1, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 0],
    [0, 0, 1, 2, 2, 1, 1, 0, 1, 2, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 2, 2, 2, 1, 1, 2, 1, 0, 0, 0, 0],
)


def hx(hex_str: str) -> Color:
    s = hex_str.strip()
    if len(s) != 7 or not s.startswith("#"):
        raise ValueError(f"Invalid hex color: {hex_str!r}")
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


G0, G1, G2, G3 = hx("#3d7b39"), hx("#4b8c3c"), hx("#768644"), hx("#5c9c3d")
G_PAL = {"0": G0, "1": G1, "2": G2, "3": G3}
SN_DIP, SN_BASE, SN_SPARK = hx("#d0ccd4"), hx("#dde2e8"), hx("#eef2f2")


def grass_weave_16(lx: int, ly: int) -> Color:
    return G_PAL[BD_GRASS_16[ly % 16][lx % 16]]


def snow_weave_16(lx: int, ly: int) -> Color:
    x, y = lx % 16, ly % 16
    if (x, y) in ((3, 4), (4, 4), (11, 12), (12, 12)):
        return SN_SPARK
    if (x, y) in ((3, 5), (4, 5), (11, 13)):
        return SN_DIP
    return SN_BASE


def canon(m: int) -> int:
    n, e, s, w = m & 1, m & 2, m & 4, m & 8
    out = m & 15
    if n and e:
        out |= m & 16
    if s and e:
        out |= m & 32
    if s and w:
        out |= m & 64
    if n and w:
        out |= m & 128
    return out


CANON: list[int] = sorted({canon(m) for m in range(256)})
if len(CANON) != 47:
    raise ValueError(f"Expected 47 canonical autotile masks, got {len(CANON)}")


def variant_map() -> dict[str, int]:
    return {str(m): canon(m) for m in range(256)}


def sample_mask() -> list[list[bool]]:
    rows = [
        "..................",
        ".###.#...#..#.....",
        ".###.###.###.###..",
        ".###..#..###.###..",
        "......#...#..#.#..",
        ".#####....#..###..",
        ".#####..####......",
        ".##.##..####.###..",
        ".#####..#..#.###..",
        "..###...####.#.#..",
        "...#.....##..###..",
        ".#...###..........",
        "..................",
    ]
    return [[ch == "#" for ch in r] for r in rows]


def mask_at(g: list[list[bool]], x: int, y: int) -> int:
    h, w = len(g), len(g[0])

    def on(nx: int, ny: int) -> bool:
        return 0 <= nx < w and 0 <= ny < h and g[ny][nx]

    m = 0
    if on(x, y - 1):
        m |= 1
    if on(x + 1, y):
        m |= 2
    if on(x, y + 1):
        m |= 4
    if on(x - 1, y):
        m |= 8
    if on(x + 1, y - 1):
        m |= 16
    if on(x + 1, y + 1):
        m |= 32
    if on(x - 1, y + 1):
        m |= 64
    if on(x - 1, y - 1):
        m |= 128
    return canon(m)


def cell_set(sheet: Image.Image | str | Path) -> set[bytes]:
    im = sheet.convert("RGBA") if isinstance(sheet, Image.Image) else Image.open(sheet).convert("RGBA")
    cols, rows = im.width // TILE_SIZE, im.height // TILE_SIZE
    return {
        im.crop((cx * TILE_SIZE, cy * TILE_SIZE, (cx + 1) * TILE_SIZE, (cy + 1) * TILE_SIZE)).tobytes()
        for cy in range(rows)
        for cx in range(cols)
    }


def _load_allowed_rgb() -> set[RGB]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {hx(c)[:3] for cs in raw.values() for c in cs}


def _validate_rgba_image(im: Image.Image, label: str, allowed_rgb: set[RGB], expected_size: tuple[int, int]) -> None:
    if im.size != expected_size:
        raise ValueError(f"{label}: expected {expected_size}, got {im.size}")
    px = im.load()
    if px is None:
        raise ValueError(f"{label}: pixel load failed")
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a != 255:
                raise ValueError(f"{label}: non-opaque alpha={a} at ({x},{y})")
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"{label}: pure #000000 forbidden at ({x},{y})")
            if (r, g, b) not in allowed_rgb:
                raise ValueError(f"{label}: off-palette {(r,g,b)} at ({x},{y})")


def _mask_depth(
    m: int,
    lx: int,
    ly: int,
    inset_n: int = 3,
    inset_e: int = 3,
    inset_s: int = 2,
    inset_w: int = 3,
    amp: int = 2,
    radius: float = 4.0,
    seed: int = 7,
) -> tuple[float, str | None]:
    out = {k for k, bit in DIRS.items() if not (m & bit)}
    ins = {"N": inset_n, "E": inset_e, "S": inset_s, "W": inset_w}
    best_d = 99.0
    best_eff: str | None = None
    cx, cy = lx + 0.5, ly + 0.5
    for side in ("N", "E", "S", "W"):
        if side not in out:
            continue
        if side == "N":
            sv, along = cy, lx
        elif side == "S":
            sv, along = 16.0 - cy, lx
        elif side == "W":
            sv, along = cx, ly
        else:
            sv, along = 16.0 - cx, ly
        bmp = min(amp, SHAPES[("NESW".index(side) + seed) % 4][along]) if amp > 0 else 0
        d = sv - (ins[side] + bmp)
        if d < best_d:
            best_d, best_eff = d, side
    for a, b in (("N", "W"), ("N", "E"), ("S", "W"), ("S", "E")):
        if a in out and b in out:
            ccx = ins["W"] + radius if b == "W" else 16.0 - ins["E"] - radius
            ccy = ins["N"] + radius if a == "N" else 16.0 - ins["S"] - radius
            if (cx < ccx if b == "W" else cx > ccx) and (cy < ccy if a == "N" else cy > ccy):
                d = radius - math.hypot(cx - ccx, cy - ccy)
                if d < best_d:
                    best_d = d
                    best_eff = a if abs(cy - ccy) >= abs(cx - ccx) else b
    for diag in ("NE", "NW", "SE", "SW"):
        v, h = diag[0], diag[1]
        if diag not in out or v in out or h in out:
            continue
        qx = 16.0 - ins["E"] if h == "E" else float(ins["W"])
        qy = float(ins["N"]) if v == "N" else 16.0 - ins["S"]
        dx = (qx - cx) if h == "E" else (cx - qx)
        dy = (cy - qy) if v == "N" else (qy - cy)
        if dx > 0 and dy > 0:
            d = math.hypot(dx, dy) - 1.2
            eff = v if dy < dx else h
        elif dx > 0:
            d, eff = dx, h
        elif dy > 0:
            d, eff = dy, v
        else:
            d = -min(-dx, -dy)
            eff = v if -dy < -dx else h
        if d < best_d:
            best_d, best_eff = d, eff
    return best_d, best_eff


@dataclass(frozen=True)
class AutotileSet:
    gid: str
    cells: dict[int, Image.Image]
    bodies_16: list[Image.Image]
    sample_sheet: Image.Image
    out_cell: Image.Image
    variant_map: dict[str, int]


def synthesize_autotile_set(
    gid: str,
    inside_64: Image.Image | str | Path,
    outside_64: Image.Image | str | Path,
    border_cfg: dict[str, Any] | None = None,
) -> AutotileSet:
    if not isinstance(gid, str) or not gid.strip():
        raise ValueError(f"gid must be a non-empty string, got {gid!r}")
    allowed_rgb = _load_allowed_rgb()
    in_img = inside_64.convert("RGBA") if isinstance(inside_64, Image.Image) else Image.open(inside_64).convert("RGBA")
    out_img = outside_64.convert("RGBA") if isinstance(outside_64, Image.Image) else Image.open(outside_64).convert("RGBA")
    _validate_rgba_image(in_img, f"{gid}:inside_64", allowed_rgb, (64, 64))
    _validate_rgba_image(out_img, f"{gid}:outside_64", allowed_rgb, (64, 64))

    cfg = dict(border_cfg or {})
    mode = str(cfg.get("mode", gid))

    out_cell = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
    oc_px = out_cell.load()
    if oc_px is None:
        raise RuntimeError("pixel access failed")
    for ly in range(TILE_SIZE):
        for lx in range(TILE_SIZE):
            oc_px[lx, ly] = snow_weave_16(lx, ly) if mode == "snow-cobble" else grass_weave_16(lx, ly)

    cells: dict[int, Image.Image] = {}
    for m in CANON:
        im = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
        px = im.load()
        if px is None:
            raise RuntimeError("pixel access failed")
        for ly in range(TILE_SIZE):
            for lx in range(TILE_SIZE):
                if mode == "flagstone-road":
                    d, eff = _mask_depth(m, lx, ly, 3, 3, 3, 3, amp=0, radius=2.0, seed=3)
                    c_hi, c_top, c_sh = hx("#a09ba1"), hx("#8d8894"), hx("#6f6a7c")
                    if eff is None or d >= 1.0:
                        px[lx, ly] = c_sh if (eff == "N" and d < 2.0) else in_img.getpixel((lx, ly))
                    elif d >= 0.0:
                        px[lx, ly] = c_sh
                    elif d >= -2.0:
                        joint = ((lx % 8 == 0) and eff in ("N", "S")) or ((ly % 8 == 0) and eff in ("E", "W"))
                        px[lx, ly] = c_sh if joint else (c_hi if (d < -1.0 and eff in ("N", "W")) else c_top)
                    elif d >= -3.0:
                        px[lx, ly] = G0
                    else:
                        px[lx, ly] = grass_weave_16(lx, ly)
                elif mode == "snow-cobble":
                    d, eff = _mask_depth(m, lx, ly, 4, 3, 2, 3, amp=2, radius=4.0, seed=19)
                    if eff is None or d >= 1.5:
                        px[lx, ly] = in_img.getpixel((lx, ly))
                    elif d >= 0.0:
                        px[lx, ly] = hx("#b4b0be") if eff == "N" else in_img.getpixel((lx, ly))
                    else:
                        e = -d
                        if eff == "N":
                            px[lx, ly] = (
                                hx("#b4b0be")
                                if e <= 1.5
                                else (SN_DIP if e <= 2.6 else (SN_SPARK if e <= 3.4 else snow_weave_16(lx, ly)))
                            )
                        elif eff == "W":
                            px[lx, ly] = SN_DIP if e <= 1.8 else snow_weave_16(lx, ly)
                        else:
                            px[lx, ly] = SN_SPARK if e <= 1.5 else snow_weave_16(lx, ly)
                elif mode == "forest-dirt":
                    d, eff = _mask_depth(m, lx, ly, 3, 2, 2, 2, amp=2, radius=4.0, seed=29)
                    if eff is None or d >= 1.2:
                        px[lx, ly] = in_img.getpixel((lx, ly))
                    elif d >= 0.0:
                        px[lx, ly] = hx("#7e5c44") if eff in ("N", "W") else in_img.getpixel((lx, ly))
                    else:
                        e = -d
                        px[lx, ly] = (G0 if eff in ("N", "W") else G2) if e <= 1.4 else grass_weave_16(lx, ly)
                elif mode == "black-lake":
                    d, eff = _mask_depth(m, lx, ly, 3, 2, 2, 2, amp=2, radius=5.0, seed=41)
                    if eff is None or d >= 2.2:
                        px[lx, ly] = in_img.getpixel((lx, ly))
                    elif d >= 1.0:
                        px[lx, ly] = hx("#224868")
                    elif d >= 0.0:
                        px[lx, ly] = hx("#163428") if eff == "N" else hx("#144a50")
                    else:
                        e = -d
                        if eff == "N":
                            px[lx, ly] = hx("#2f6a36") if e <= 1.5 else (G0 if e <= 2.6 else grass_weave_16(lx, ly))
                        else:
                            px[lx, ly] = G0 if e <= 1.3 else grass_weave_16(lx, ly)
                else:  # quidditch-turf
                    d, eff = _mask_depth(m, lx, ly, 2, 2, 2, 2, amp=0, radius=3.0, seed=11)
                    if eff is None or d >= 1.0:
                        px[lx, ly] = in_img.getpixel((lx, ly))
                    elif d >= -1.0:
                        px[lx, ly] = hx("#cdbd92") if d < 0 else hx("#98a85e")
                    else:
                        px[lx, ly] = grass_weave_16(lx, ly)
        cells[m] = im

    bodies_16 = [in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16)) for ty in range(4) for tx in range(4)]
    out_bodies_16 = [out_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16)) for ty in range(4) for tx in range(4)]

    sheet = Image.new("RGBA", (SHEET_COLS * TILE_SIZE, SHEET_ROWS * TILE_SIZE))
    g = sample_mask()
    for y in range(MASK_ROWS):
        for x in range(SHEET_COLS):
            if g[y][x]:
                mk = mask_at(g, x, y)
                tile_im = bodies_16[(y % 4) * 4 + (x % 4)] if mk == 255 else cells[mk]
            else:
                tile_im = out_bodies_16[(y % 4) * 4 + (x % 4)]
            sheet.paste(tile_im, (x * TILE_SIZE, y * TILE_SIZE))

    placed_so_far = cell_set(sheet.crop((0, 0, SHEET_COLS * TILE_SIZE, MASK_ROWS * TILE_SIZE)))
    explicit_queue: list[Image.Image] = []
    for m in CANON:
        if cells[m].tobytes() not in placed_so_far:
            explicit_queue.append(cells[m])
    if cells[255].tobytes() not in {im.tobytes() for im in explicit_queue}:
        explicit_queue.append(cells[255])
    explicit_queue.extend(bodies_16)
    explicit_queue.append(out_cell)

    extra_slots = [(x, MASK_ROWS + dy) for dy in range(EXTRA_ROWS) for x in range(SHEET_COLS)]
    if len(explicit_queue) > len(extra_slots):
        raise ValueError(f"{gid}: explicit_queue ({len(explicit_queue)}) exceeds extra_slots ({len(extra_slots)})")
    for idx, (sx, sy) in enumerate(extra_slots):
        tile_im = explicit_queue[idx] if idx < len(explicit_queue) else bodies_16[(idx - len(explicit_queue)) % 16]
        sheet.paste(tile_im, (sx * TILE_SIZE, sy * TILE_SIZE))

    _validate_rgba_image(out_cell, f"{gid}:out_cell", allowed_rgb, (16, 16))
    for m in CANON:
        _validate_rgba_image(cells[m], f"{gid}:cells[{m}]", allowed_rgb, (16, 16))
    for idx, bim in enumerate(bodies_16):
        _validate_rgba_image(bim, f"{gid}:bodies_16[{idx}]", allowed_rgb, (16, 16))
    _validate_rgba_image(sheet, f"{gid}:sample_sheet", allowed_rgb, (SHEET_COLS * TILE_SIZE, SHEET_ROWS * TILE_SIZE))

    sheet_bytes = cell_set(sheet)
    for m in CANON:
        if cells[m].tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: cells[{m}] missing from sample_sheet")
    for idx, bim in enumerate(bodies_16):
        if bim.tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: bodies_16[{idx}] missing from sample_sheet")

    return AutotileSet(
        gid=gid,
        cells=cells,
        bodies_16=bodies_16,
        sample_sheet=sheet,
        out_cell=out_cell,
        variant_map=variant_map(),
    )
