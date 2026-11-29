"""Reusable 47-blob 8-direction autotile synthesizer for OGv2 Wizarding v3.

Modeled on ``scripts/content/snow-north/art/autotile.py`` with zero side effects
on import and strict ``fable-city.json`` palette / alpha / pure-black validation.
"""
from __future__ import annotations

import json
import math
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

_PALETTE_CACHE: tuple[set[RGB], dict[str, list[Color]]] | None = None


def canon(m: int) -> int:
    """Collapse an 8-neighbor bitmask (0..255) to one of the 47 canonical blob masks."""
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


def h32(x: int, y: int, s: int = 0) -> int:
    """Deterministic 32-bit integer hash matching snow-north px.h32."""
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def bump(s: int, seed: int, amp: int) -> int:
    """Edge-safe organic bank wobble: strictly 0 at s in 0..2 and 13..15 so all cell seams align."""
    if amp <= 0 or s < 3 or s > 12:
        return 0
    k = h32(seed, 0, 17) % 4
    shapes = (
        [0, 0, 0, 1, 2, 3, 3, 3, 2, 1, 1, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 0],
        [0, 0, 1, 2, 3, 3, 2, 1, 0, 0, 0, 1, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 1, 2, 3, 3, 3, 2, 1, 0, 0, 0, 0],
    )
    return min(int(amp), shapes[k][s])


def sample_mask() -> list[list[bool]]:
    """Hand-crafted 18x13 boolean grid hitting all 47 canonical shapes + interior 255 cells."""
    rows = [
        "..................",
        ".###.#...#..#.....",
        ".#.####.#...#.#.#.",
        "..##.######..###..",
        ".###.####.#.#..##.",
        "..#.#####.#######.",
        ".#####.##########.",
        "..#.###.#.#######.",
        ".#.#####..##.#..#.",
        ".#...##.#########.",
        ".###.####..##.#.#.",
        ".#.###.####.#.##..",
        "..................",
    ]
    return [[ch == "#" for ch in r] for r in rows]


def mask_at(g: list[list[bool]], x: int, y: int) -> int:
    """Compute canonical 8-neighbor mask at cell (x, y) of boolean grid g."""
    h, w = len(g), len(g[0])

    def inn(i: int, j: int) -> bool:
        return 0 <= i < w and 0 <= j < h and g[j][i]

    m = 0
    offsets = {
        "N": (0, -1),
        "E": (1, 0),
        "S": (0, 1),
        "W": (-1, 0),
        "NE": (1, -1),
        "SE": (1, 1),
        "SW": (-1, 1),
        "NW": (-1, -1),
    }
    for name, (dx, dy) in offsets.items():
        if inn(x + dx, y + dy):
            m |= DIRS[name]
    return canon(m)


def variant_map(local_of: Any = None) -> dict[str, Any]:
    """Build 0..255 string-keyed variant map using optional canonical-to-tile mapper."""
    if local_of is None:
        return {str(m): canon(m) for m in range(256)}
    return {str(m): local_of(canon(m)) for m in range(256)}


def cell_set(img_or_path: Image.Image | str | Path) -> set[bytes]:
    """Slice an image on the 16x16 grid and return exact RGBA cell byte strings."""
    im = (
        img_or_path.convert("RGBA")
        if isinstance(img_or_path, Image.Image)
        else Image.open(img_or_path).convert("RGBA")
    )
    if im.width % TILE_SIZE != 0 or im.height % TILE_SIZE != 0:
        raise ValueError(
            f"cell_set image dimensions {im.width}x{im.height} not multiples of {TILE_SIZE}"
        )
    out: set[bytes] = set()
    for y in range(0, im.height, TILE_SIZE):
        for x in range(0, im.width, TILE_SIZE):
            out.add(im.crop((x, y, x + TILE_SIZE, y + TILE_SIZE)).tobytes())
    return out


class AutotileSet(dict):  # type: ignore[type-arg]
    """Dict result supporting both key lookup (res['cells']) and attribute access (res.cells)."""

    def __getattr__(self, name: str) -> Any:
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc


def _get_fable_palette() -> tuple[set[RGB], dict[str, list[Color]]]:
    global _PALETTE_CACHE
    if _PALETTE_CACHE is None:
        raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
        allowed: set[RGB] = set()
        ramps: dict[str, list[Color]] = {}
        for name, hexes in raw.items():
            cols: list[Color] = []
            for h in hexes:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                allowed.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            ramps[name] = cols
        _PALETTE_CACHE = (allowed, ramps)
    return _PALETTE_CACHE


def _luma(c: Color | RGB) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _parse_color(spec: Any, ramps: dict[str, list[Color]]) -> Color:
    """Parse hex '#rrggbb', RGB/RGBA tuple, or ('ramp', index) into opaque RGBA."""
    if isinstance(spec, str):
        s = spec.strip()
        if len(s) != 7 or not s.startswith("#"):
            raise ValueError(f"Invalid hex color spec: {spec!r}")
        return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
    if isinstance(spec, (tuple, list)):
        if len(spec) == 2 and isinstance(spec[0], str) and isinstance(spec[1], int):
            arr = ramps.get(spec[0])
            if not arr:
                raise ValueError(f"Unknown ramp {spec[0]!r} in border_cfg")
            idx = max(0, min(len(arr) - 1, spec[1]))
            return arr[idx]
        if len(spec) == 3 and all(isinstance(v, int) for v in spec):
            return (int(spec[0]), int(spec[1]), int(spec[2]), 255)
        if len(spec) == 4 and all(isinstance(v, int) for v in spec):
            if int(spec[3]) != 255:
                raise ValueError(f"Border color must be fully opaque (alpha=255), got {spec!r}")
            return (int(spec[0]), int(spec[1]), int(spec[2]), 255)
    raise ValueError(f"Unsupported color specification: {spec!r}")


def _validate_rgba_image(
    im: Image.Image,
    label: str,
    allowed_rgb: set[RGB],
    expected_size: tuple[int, int] | None = None,
) -> None:
    if im.mode != "RGBA":
        raise ValueError(f"{label}: expected RGBA mode, got {im.mode}")
    if expected_size is not None and im.size != expected_size:
        raise ValueError(f"{label}: expected size {expected_size}, got {im.size}")
    data = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for r, g, b, a in data:
        if a not in (0, 255):
            av += 1
        elif a == 255:
            opaque += 1
            rgb = (r, g, b)
            if rgb == (0, 0, 0):
                pure_black += 1
            if rgb not in allowed_rgb:
                pv += 1
    if opaque != im.width * im.height:
        raise ValueError(
            f"{label}: expected fully opaque ({im.width * im.height} px), got opaque={opaque}"
        )
    if av != 0:
        raise ValueError(f"{label}: alpha violations av={av} (must be 0)")
    if pv != 0:
        raise ValueError(f"{label}: palette violations pv={pv} against fable-city.json")
    if pure_black != 0:
        raise ValueError(f"{label}: pure_black={pure_black} (#000000 forbidden)")


def _extract_palette_ramp(im: Image.Image) -> list[Color]:
    data = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    uniq = {(r, g, b, 255) for r, g, b, a in data if a == 255}
    return sorted(uniq, key=lambda c: (_luma(c), c[0], c[1], c[2]))


def _snap_color(target_rgb: tuple[float, float, float], palette: list[Color]) -> Color:
    tr, tg, tb = target_rgb
    tl = 0.299 * tr + 0.587 * tg + 0.114 * tb
    best = palette[0]
    best_d = 1e18
    for c in palette:
        cl = _luma(c)
        d = (
            (c[0] - tr) ** 2
            + (c[1] - tg) ** 2
            + (c[2] - tb) ** 2
            + 2.2 * (cl - tl) ** 2
        )
        if d < best_d:
            best_d = d
            best = c
    return best


def _blend_snap(c0: Color, c1: Color, w1: float, palette: list[Color]) -> Color:
    w0 = 1.0 - w1
    return _snap_color(
        (c0[0] * w0 + c1[0] * w1, c0[1] * w0 + c1[1] * w1, c0[2] * w0 + c1[2] * w1),
        palette,
    )


def _make_calm_16(src_64: Image.Image, palette: list[Color], seed: int = 0) -> Image.Image:
    """Build a calm, 16-periodic 2-tone micro-grain cell from the dominant median tones of src_64.

    Used ONLY for border transition rims (m != 255) so neither exterior grass/snow rims nor
    narrow 1-tile road/water runs stamp repeating 16px blobs.
    """
    data = list(src_64.get_flattened_data() if hasattr(src_64, "get_flattened_data") else src_64.getdata())
    counts: dict[Color, int] = {}
    for r, g, b, a in data:
        c = (r, g, b, a)
        counts[c] = counts.get(c, 0) + 1
    # Sort palette tones by frequency in src_64
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], _luma(kv[0])))
    c_dom = ranked[0][0]
    c_sec = ranked[1][0] if len(ranked) > 1 else c_dom
    # Ensure secondary tone is within gentle luma distance; otherwise blend-snap 1 step
    if abs(_luma(c_dom) - _luma(c_sec)) > 16.0:
        c_sec = _blend_snap(c_dom, c_sec, 0.45, palette)

    buf: list[Color] = []
    for y in range(TILE_SIZE):
        for x in range(TILE_SIZE):
            # Edge-safe subtle micro-grain (periodic mod 16 with zero big clumps)
            h = h32(x % 16, y % 16, seed + 911) % 11
            h2 = h32((x - 1) % 16, y % 16, seed + 911) % 11
            if h == 0 or (h == 1 and h2 == 0):
                buf.append(c_sec)
            else:
                buf.append(c_dom)
    out = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
    out.putdata(buf)
    return out


def _make_inner_16(
    src_64: Image.Image,
    palette: list[Color],
    ramps: dict[str, list[Color]],
    mode: str = "calm",
    seed: int = 0,
) -> Image.Image:
    """Build a 16x16 periodic inner texture for border cells (m != 255) matching inside_64's material."""
    if mode == "cobble":
        # Two 8px courses of rounded worn cobbles (staggered by 4px mod 16)
        c_mortar = ramps["pavement"][2]
        c_stone_d = ramps["stone"][2]
        c_stone_m = ramps["pavement"][3]
        c_stone_l = ramps["stone"][3]
        c_frost = ramps["lane"][3]
        buf: list[Color] = []
        for y in range(16):
            row = y // 8
            ry = y % 8
            ox = (row * 4) % 16
            for x in range(16):
                rx = (x + ox) % 8
                if ry == 0 or rx == 0 or (ry in (1, 7) and rx in (1, 7)):
                    buf.append(c_frost if (x + y + seed) % 5 == 0 else c_mortar)
                elif ry in (1, 2) and 2 <= rx <= 5:
                    buf.append(c_stone_l)
                elif ry == 6:
                    buf.append(c_stone_d)
                else:
                    buf.append(c_stone_m if (row + (x + ox) // 8) % 2 == 0 else c_stone_l)
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    if mode == "flagstone":
        # Two 8px courses of weathered ashlar limestone slabs wrapping mod 16
        c_j = ramps["lane"][0]
        c_1 = ramps["lane"][1]
        c_2 = ramps["lane"][2]
        c_3 = ramps["lane"][3]
        buf = []
        for y in range(16):
            row = y // 8
            ry = y % 8
            jx = 5 if row == 0 else 13
            for x in range(16):
                if ry == 0 or x == jx:
                    buf.append(c_j if (x + y) % 3 else c_1)
                elif ry == 1:
                    buf.append(c_3)
                elif ry == 7:
                    buf.append(c_1)
                else:
                    buf.append(c_2 if (x * 3 + y * 5 + seed) % 7 != 0 else c_3)
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    if mode == "ripple":
        c0 = ramps["navy"][0]
        c1 = ramps["navy"][1]
        c2 = ramps["glass"][1]
        c3 = ramps["navy"][2]
        buf = []
        for y in range(16):
            for x in range(16):
                v = math.sin((x / 16.0) * 2.0 * math.pi + (y / 16.0) * 2.0 * math.pi)
                if v < -0.45:
                    buf.append(c0)
                elif v < 0.15:
                    buf.append(c1)
                elif v < 0.65:
                    buf.append(c2)
                else:
                    buf.append(c3)
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    return _make_calm_16(src_64, palette, seed=seed)


def _depth_and_side(
    m: int,
    x: int,
    y: int,
    inset: dict[str, int],
    amp: int,
    radius: float,
    seed: int,
) -> tuple[float, str | None]:
    """Signed inner distance D (<0 exterior, >=0 interior) and dominant border side ('N'/'E'/'S'/'W')."""
    out = {name for name, bit in DIRS.items() if not (m & bit)}
    best_d = 99.0
    best_eff: str | None = None
    cx, cy = x + 0.5, y + 0.5

    for side in ("N", "E", "S", "W"):
        if side not in out:
            continue
        if side == "N":
            sv, along = cy, x
        elif side == "S":
            sv, along = 16.0 - cy, x
        elif side == "W":
            sv, along = cx, y
        else:
            sv, along = 16.0 - cx, y
        side_seed = (("NESW".index(side) * 1013) + seed) & 0xFFFF
        w = inset[side] + bump(along, side_seed, amp)
        d = sv - w
        if d < best_d:
            best_d = d
            best_eff = side

    for a, b in (("N", "W"), ("N", "E"), ("S", "W"), ("S", "E")):
        if a in out and b in out:
            ccx = inset["W"] + radius if b == "W" else 16.0 - inset["E"] - radius
            ccy = inset["N"] + radius if a == "N" else 16.0 - inset["S"] - radius
            inx = cx < ccx if b == "W" else cx > ccx
            iny = cy < ccy if a == "N" else cy > ccy
            if inx and iny:
                d = radius - math.hypot(cx - ccx, cy - ccy)
                if d < best_d:
                    best_d = d
                    best_eff = a if abs(cy - ccy) >= abs(cx - ccx) else b

    for diag in ("NE", "NW", "SE", "SW"):
        v, h = diag[0], diag[1]
        if diag not in out or v in out or h in out:
            continue
        qx = 16.0 - inset["E"] if h == "E" else float(inset["W"])
        qy = float(inset["N"]) if v == "N" else 16.0 - inset["S"]
        dx = (qx - cx) if h == "E" else (cx - qx)
        dy = (cy - qy) if v == "N" else (qy - cy)
        if dx > 0 and dy > 0:
            d = math.hypot(dx, dy) - 1.2
            eff = v if dy < dx else h
        elif dx > 0:
            d = dx
            eff = h
        elif dy > 0:
            d = dy
            eff = v
        else:
            d = -min(-dx, -dy)
            eff = v if -dy < -dx else h
        if d < best_d:
            best_d = d
            best_eff = eff

    return best_d, best_eff


def synthesize_autotile_set(
    gid: str,
    inside_64: Image.Image | str | Path,
    outside_64: Image.Image | str | Path,
    border_cfg: dict[str, Any] | None = None,
) -> AutotileSet:
    """Synthesize 47 canonical border/interior cells + 16 4x4 body variants + 288x240 sample sheet."""
    if not isinstance(gid, str) or not gid.strip():
        raise ValueError(f"gid must be a non-empty string, got {gid!r}")

    allowed_rgb, ramps = _get_fable_palette()

    in_img = (
        inside_64.convert("RGBA")
        if isinstance(inside_64, Image.Image)
        else Image.open(inside_64).convert("RGBA")
    )
    out_img = (
        outside_64.convert("RGBA")
        if isinstance(outside_64, Image.Image)
        else Image.open(outside_64).convert("RGBA")
    )

    _validate_rgba_image(in_img, f"{gid}:inside_64", allowed_rgb, expected_size=(64, 64))
    _validate_rgba_image(out_img, f"{gid}:outside_64", allowed_rgb, expected_size=(64, 64))

    cfg = dict(border_cfg or {})
    raw_inset = cfg.get("inset") or {"N": 4, "E": 3, "S": 2, "W": 3}
    inset = {
        "N": int(raw_inset.get("N", 4)),
        "E": int(raw_inset.get("E", 3)),
        "S": int(raw_inset.get("S", 2)),
        "W": int(raw_inset.get("W", 3)),
    }
    for k, v in inset.items():
        if v < 1 or v > 7:
            raise ValueError(f"{gid}: inset[{k!r}]={v} outside valid range 1..7")

    amp = int(cfg.get("amp", 1))
    if amp < 0 or amp > 3:
        raise ValueError(f"{gid}: amp={amp} outside valid range 0..3")
    radius = float(cfg.get("R", 4))
    if radius <= 0.5 or radius > 8.0:
        raise ValueError(f"{gid}: R={radius} outside valid range (0.5, 8.0]")
    seed = int(cfg.get("seed", 0))

    in_pal = _extract_palette_ramp(in_img)
    out_pal = _extract_palette_ramp(out_img)

    raw_nface = cfg.get("north_face_cols")
    if raw_nface:
        north_face_cols = [_parse_color(c, ramps) for c in raw_nface]
    else:
        north_face_cols = [out_pal[0], out_pal[min(len(out_pal) - 1, max(0, len(out_pal) // 2))]]

    rim_light_col = (
        _parse_color(cfg["rim_light_col"], ramps)
        if cfg.get("rim_light_col") is not None
        else out_pal[-1]
    )
    rim_dark_col = (
        _parse_color(cfg["rim_dark_col"], ramps)
        if cfg.get("rim_dark_col") is not None
        else out_pal[0]
    )
    inner_shadow_col = (
        _parse_color(cfg["inner_shadow_col"], ramps)
        if cfg.get("inner_shadow_col") is not None
        else in_pal[0]
    )

    for cname, col in [
        *[("north_face_cols", c) for c in north_face_cols],
        ("rim_light_col", rim_light_col),
        ("rim_dark_col", rim_dark_col),
        ("inner_shadow_col", inner_shadow_col),
    ]:
        if col[:3] == (0, 0, 0) or col[:3] not in allowed_rgb:
            raise ValueError(f"{gid}: {cname} color {col} is not in fable-city.json")

    in_mode = str(cfg.get("in_mode", "calm"))
    out_cell = _make_calm_16(out_img, out_pal, seed=seed + 13)
    in_base_16 = _make_inner_16(in_img, in_pal, ramps, mode=in_mode, seed=seed + 29)

    out_px = out_cell.load()
    in_base_px = in_base_16.load()
    if out_px is None or in_base_px is None:
        raise ValueError(f"{gid}: failed to access 16x16 base cell pixel buffers")

    in_shadow_pal = sorted(set(in_pal) | {inner_shadow_col}, key=lambda c: (_luma(c), c[0], c[1], c[2]))
    n_face_len = len(north_face_cols)
    mid_face_col = north_face_cols[-1]

    def paint_pixel(m: int, x: int, y: int) -> Color:
        if m == 255:
            r, g, b, a = in_base_px[x, y]
            return (r, g, b, a)
        d, eff = _depth_and_side(m, x, y, inset, amp, radius, seed)
        base_in: Color = in_base_px[x, y]
        base_out: Color = out_px[x, y]

        if eff is None or d >= 1.6:
            return base_in
        if d >= 0.0:
            if eff == "N":
                if d < 0.85:
                    return _blend_snap(base_in, inner_shadow_col, 0.80, in_shadow_pal)
                return _blend_snap(base_in, inner_shadow_col, 0.42, in_shadow_pal)
            if eff in ("W", "S") and d < 0.85:
                return _blend_snap(base_in, inner_shadow_col, 0.55, in_shadow_pal)
            return base_in

        e = -d
        if eff == "N":
            if e <= n_face_len:
                idx = min(n_face_len - 1, max(0, int(e)))
                if 2 <= x <= 13 and h32(x, 0, seed + 5) % 5 == 0 and idx > 0:
                    idx -= 1
                return north_face_cols[idx]
            if e <= n_face_len + 1.0:
                return rim_light_col
            return base_out
        if eff == "S":
            if e <= 1.0:
                return rim_dark_col
            if e <= 2.0:
                return rim_light_col
            return base_out
        if eff == "W":
            if e <= 1.0:
                return rim_dark_col
            if e <= 2.0:
                return mid_face_col
            return base_out
        # eff == "E" (west-facing lit curb wall)
        if e <= 1.0:
            return mid_face_col
        if e <= 2.0:
            return rim_light_col
        return base_out

    cells: dict[int, Image.Image] = {}
    for m in CANON:
        if m == 255:
            cells[m] = in_base_16.copy()
            continue
        im = Image.new("RGBA", (TILE_SIZE, TILE_SIZE))
        im.putdata([paint_pixel(m, x, y) for y in range(TILE_SIZE) for x in range(TILE_SIZE)])
        cells[m] = im

    # Pure 16 (4x4) sub-cells of inside_64 (no artificial 1px cell framing!)
    bodies_16: list[Image.Image] = [
        in_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    out_bodies_16: list[Image.Image] = [
        out_img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]

    # Render 288x240 (18 x 15 tiles) sample_sheet:
    # - Rows 0..12: sample_mask() island showcase in true (x % 4, y % 4) world phase!
    # - Rows 13..14: explicit placement of all 16 bodies_16 + cells[255] + out_cell
    sheet = Image.new("RGBA", (SHEET_COLS * TILE_SIZE, SHEET_ROWS * TILE_SIZE))
    g = sample_mask()
    if len(g) != MASK_ROWS or any(len(r) != SHEET_COLS for r in g):
        raise ValueError(f"{gid}: sample_mask must be {SHEET_COLS}x{MASK_ROWS}")

    for y in range(MASK_ROWS):
        for x in range(SHEET_COLS):
            if g[y][x]:
                m = mask_at(g, x, y)
                if m == 255:
                    tile_im = bodies_16[(y % 4) * 4 + (x % 4)]
                else:
                    tile_im = cells[m]
            else:
                tile_im = out_bodies_16[(y % 4) * 4 + (x % 4)]
            sheet.paste(tile_im, (x * TILE_SIZE, y * TILE_SIZE))

    # Rows 13..14 (36 slots): explicitly guarantee all 16 bodies_16, cells[255], out_cell,
    # and any canonical cell not yet present in rows 0..12.
    placed_so_far = cell_set(sheet.crop((0, 0, SHEET_COLS * TILE_SIZE, MASK_ROWS * TILE_SIZE)))
    explicit_queue: list[Image.Image] = []
    for m in CANON:
        if cells[m].tobytes() not in placed_so_far:
            explicit_queue.append(cells[m])
    if cells[255].tobytes() not in {im.tobytes() for im in explicit_queue}:
        explicit_queue.append(cells[255])
    for bim in bodies_16:
        explicit_queue.append(bim)
    explicit_queue.append(out_cell)

    extra_slots = [(x, MASK_ROWS + dy) for dy in range(EXTRA_ROWS) for x in range(SHEET_COLS)]
    if len(explicit_queue) > len(extra_slots):
        raise ValueError(
            f"{gid}: explicit_queue ({len(explicit_queue)}) exceeds extra_slots ({len(extra_slots)})"
        )
    for idx, (sx, sy) in enumerate(extra_slots):
        if idx < len(explicit_queue):
            tile_im = explicit_queue[idx]
        else:
            tile_im = bodies_16[(idx - len(explicit_queue)) % len(bodies_16)]
        sheet.paste(tile_im, (sx * TILE_SIZE, sy * TILE_SIZE))

    # Strict validation (never assert!)
    if len(cells) != 47:
        raise ValueError(f"{gid}: expected 47 canonical cells, got {len(cells)}")
    if len(bodies_16) != 16:
        raise ValueError(f"{gid}: expected 16 body sub-cells, got {len(bodies_16)}")
    _validate_rgba_image(out_cell, f"{gid}:out_cell", allowed_rgb, expected_size=(16, 16))
    for m in CANON:
        _validate_rgba_image(cells[m], f"{gid}:cells[{m}]", allowed_rgb, expected_size=(16, 16))
    for idx, bim in enumerate(bodies_16):
        _validate_rgba_image(bim, f"{gid}:bodies_16[{idx}]", allowed_rgb, expected_size=(16, 16))
    _validate_rgba_image(
        sheet,
        f"{gid}:sample_sheet",
        allowed_rgb,
        expected_size=(SHEET_COLS * TILE_SIZE, SHEET_ROWS * TILE_SIZE),
    )

    sheet_bytes = cell_set(sheet)
    for m in CANON:
        if cells[m].tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: cells[{m}] bytes missing from sample_sheet")
    for idx, bim in enumerate(bodies_16):
        if bim.tobytes() not in sheet_bytes:
            raise ValueError(f"{gid}: bodies_16[{idx}] bytes missing from sample_sheet")
    if out_cell.tobytes() not in sheet_bytes:
        raise ValueError(f"{gid}: out_cell bytes missing from sample_sheet")

    return AutotileSet(
        gid=gid,
        cells=cells,
        bodies_16=bodies_16,
        sample_sheet=sheet,
        out_cell=out_cell,
        variant_map=variant_map(),
    )
