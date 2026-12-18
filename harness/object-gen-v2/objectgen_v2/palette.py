"""Locked palette loading and strict pixel/alpha validation."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

TILE_SIZE = 16

# Canonical 16px-grid urban vehicle & street-tree footprints anchored to:
#   - 1-ton cargo truck `mc-prop-kr-porter-blue-r` (5x2 side, 2x3 nose)
#   - Boulevard zelkova tree `mc-c-city-tree-keyaki` (3x4 boulevard, 2x3 sidewalk)
URBAN_SCALE_CLASSES: dict[str, tuple[tuple[int, int], ...]] = {
    "bike-side": ((2, 2),),
    "bike-nose": ((1, 2),),
    "car-side": ((4, 2),),
    "car-nose": ((2, 3),),
    "truck-side": ((5, 2),),
    "truck-nose": ((2, 3),),
    "bus-side": ((6, 2), (7, 3)),
    "bus-nose": ((2, 4),),
    "tree-sidewalk": ((2, 3),),
    "tree-boulevard": ((3, 4),),
}


def _parse_hex(value: str) -> tuple[int, int, int] | None:
    s = value.strip()
    if len(s) == 7 and s.startswith("#"):
        try:
            return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
        except ValueError:
            return None
    return None


def load_palette(path: str | Path) -> set[tuple[int, int, int]]:
    """Load allowed RGB triples from a JSON ramp palette or a .pal hex file."""
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    colors: set[tuple[int, int, int]] = set()
    if p.suffix.lower() == ".json":
        data = json.loads(text)

        def walk(obj: Any) -> None:
            if isinstance(obj, str):
                rgb = _parse_hex(obj)
                if rgb is not None:
                    colors.add(rgb)
            elif isinstance(obj, dict):
                for v in obj.values():
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)

        walk(data)
    else:
        for line in text.splitlines():
            for token in line.split():
                rgb = _parse_hex(token)
                if rgb is not None:
                    colors.add(rgb)
    if not colors:
        raise ValueError(f"No RGB hex colors found in palette: {p}")
    return colors


def pixel_sha256(path: str | Path) -> str:
    """Compute canonical normalized WxH:RGBA SHA-256 matching OpenRPGMaker object-gate."""
    rgba = Image.open(path).convert("RGBA")
    alpha = rgba.getchannel("A")
    box = alpha.getbbox()
    if box is None:
        norm = Image.new("RGBA", (0, 0))
    else:
        cropped = rgba.crop(box)
        clear = Image.new("RGBA", cropped.size, (0, 0, 0, 0))
        mask = cropped.getchannel("A").point(lambda a: 255 if a > 0 else 0)
        norm = Image.composite(cropped, clear, mask)
    h = hashlib.sha256()
    h.update(f"{norm.width}x{norm.height}:".encode("ascii"))
    h.update(norm.tobytes())
    return h.hexdigest()


CRAFT_SPINES = ("oprn-beodeul", "gba-pokemon")


@dataclass(frozen=True)
class SpriteReport:
    path: Path
    width: int
    height: int
    opaque_pixels: int
    unique_colors: int
    palette_violations: int
    alpha_violations: int
    pure_black_pixels: int
    oklab_dl_span: float
    adj_oklab_dl: float
    pixel_sha256: str
    errors: tuple[str, ...]
    dark_outline_ratio: float = 0.0
    flat_rect_ratio: float = 0.0
    high_key_ratio: float = 0.0
    dark_crevice_ratio: float = 0.0

    @property
    def ok(self) -> bool:
        return not self.errors


def _rgb_to_oklab_l100(r: int, g: int, b: int) -> float:
    def _lin(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rl, gl, bl = _lin(r), _lin(g), _lin(b)
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0


def _largest_solid_rect_area(rgb_grid: list[tuple[int, int, int] | None], w: int, h: int) -> int:
    """Compute the largest axis-aligned solid single-color rectangle area in opaque pixels."""
    if w <= 0 or h <= 0:
        return 0
    heights = [0] * w
    prev_row: list[tuple[int, int, int] | None] = [None] * w
    max_area = 0
    for y in range(h):
        row = rgb_grid[y * w : (y + 1) * w]
        for x in range(w):
            c = row[x]
            if c is None:
                heights[x] = 0
            elif c == prev_row[x]:
                heights[x] += 1
            else:
                heights[x] = 1
        # Maximal rectangle per contiguous same-color horizontal run
        x = 0
        while x < w:
            c = row[x]
            if c is None:
                x += 1
                continue
            run_start = x
            while x < w and row[x] == c:
                x += 1
            # Histogram largest rectangle over [run_start, x)
            stack: list[tuple[int, int]] = []
            for i in range(run_start, x + 1):
                cur_h = heights[i] if i < x else 0
                start_idx = i
                while stack and stack[-1][1] > cur_h:
                    idx, sh = stack.pop()
                    area = sh * (i - idx)
                    if area > max_area:
                        max_area = area
                    start_idx = idx
                stack.append((start_idx, cur_h))
        prev_row = row
    return max_area


def verify_sprite(
    path: str | Path,
    allowed_rgb: set[tuple[int, int, int]] | None = None,
    *,
    tile_size: int = TILE_SIZE,
    forbid_pure_black: bool = False,
    max_oklab_dl: float | None = None,
    max_adj_dl: float | None = None,
    urban_class: str | None = None,
    check_craft: bool = False,
    forbid_building_footprint: bool = False,
    craft_spine: str = "oprn-beodeul",
) -> SpriteReport:
    p = Path(path)
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    data = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    opaque = 0
    alpha_viol = 0
    pal_viol = 0
    pure_black = 0
    colors: set[tuple[int, int, int]] = set()
    l_cache: dict[tuple[int, int, int], float] = {}
    l_grid: list[float | None] = [None] * (w * h)
    rgb_grid: list[tuple[int, int, int] | None] = [None] * (w * h)
    max_opaque_y = -1

    for idx, (r, g, b, a) in enumerate(data):
        if a not in (0, 255):
            alpha_viol += 1
        elif a == 255:
            opaque += 1
            rgb = (r, g, b)
            colors.add(rgb)
            rgb_grid[idx] = rgb
            py = idx // w
            if py > max_opaque_y:
                max_opaque_y = py
            lv = l_cache.get(rgb)
            if lv is None:
                lv = _rgb_to_oklab_l100(r, g, b)
                l_cache[rgb] = lv
            l_grid[idx] = lv
            if rgb == (0, 0, 0):
                pure_black += 1
            if allowed_rgb is not None and rgb not in allowed_rgb:
                pal_viol += 1

    if l_cache:
        dl_span = max(l_cache.values()) - min(l_cache.values())
    else:
        dl_span = 0.0

    adj_sum = 0.0
    adj_cnt = 0
    perim_total = 0
    perim_dark = 0
    interior_total = 0
    interior_dark = 0
    high_key_cnt = 0
    for y in range(h):
        row_off = y * w
        for x in range(w):
            lv = l_grid[row_off + x]
            if lv is None:
                continue
            if lv >= 54.0:
                high_key_cnt += 1
            if x + 1 < w:
                rv = l_grid[row_off + x + 1]
                if rv is not None:
                    adj_sum += abs(lv - rv)
                    adj_cnt += 1
            if y + 1 < h:
                bv = l_grid[row_off + w + x]
                if bv is not None:
                    adj_sum += abs(lv - bv)
                    adj_cnt += 1
            is_edge = (
                x == 0
                or y == 0
                or x == w - 1
                or y == h - 1
                or l_grid[row_off + x - 1] is None
                or l_grid[row_off + x + 1] is None
                or l_grid[row_off - w + x] is None
                or l_grid[row_off + w + x] is None
            )
            if is_edge:
                perim_total += 1
                if lv < 15.0:
                    perim_dark += 1
            else:
                interior_total += 1
                if lv < 38.0:
                    interior_dark += 1
    adj_dl = (adj_sum / adj_cnt) if adj_cnt > 0 else 0.0
    dark_outline_ratio = (perim_dark / perim_total) if perim_total > 0 else 0.0
    high_key_ratio = (high_key_cnt / opaque) if opaque > 0 else 0.0
    dark_crevice_ratio = (interior_dark / interior_total) if interior_total > 0 else 0.0
    max_flat_area = _largest_solid_rect_area(rgb_grid, w, h) if opaque > 0 else 0
    flat_rect_ratio = (max_flat_area / opaque) if opaque > 0 else 0.0

    errors: list[str] = []
    if w <= 0 or h <= 0 or w % tile_size != 0 or h % tile_size != 0:
        errors.append(f"dimensions {w}x{h} not multiples of {tile_size}")
    if opaque == 0:
        errors.append("empty sprite (0 opaque pixels)")
    if alpha_viol > 0:
        errors.append(f"alpha_violations={alpha_viol} (must be strictly 0 or 255)")
    if pal_viol > 0:
        errors.append(f"palette_violations={pal_viol}")
    if forbid_pure_black and pure_black > 0:
        errors.append(f"pure_black_pixels={pure_black}")
    if max_oklab_dl is not None and dl_span > max_oklab_dl:
        errors.append(f"oklab_dl_span={dl_span:.2f} exceeds max_oklab_dl={max_oklab_dl:.2f}")
    if max_adj_dl is not None and adj_dl > max_adj_dl:
        errors.append(f"adj_oklab_dl={adj_dl:.2f} exceeds max_adj_dl={max_adj_dl:.2f}")
    if check_craft:
        if perim_total >= 16 and dark_outline_ratio > 0.85:
            errors.append(
                f"craft_dark_outline_ratio={dark_outline_ratio:.2f} (>0.85; use material-tinted sel-out, not uniform pitch-dark border)"
            )
        max_flat = 0.55 if craft_spine == "gba-pokemon" else 0.45
        if opaque >= 64 and flat_rect_ratio > max_flat:
            errors.append(
                f"craft_flat_rect_ratio={flat_rect_ratio:.2f} (>{max_flat:.2f}; break up flat fillRect surfaces with 2-4px clusters)"
            )
        if craft_spine == "gba-pokemon":
            if interior_total >= 48 and dark_crevice_ratio > 0.10:
                errors.append(
                    f"pokemon_dark_crevice_ratio={dark_crevice_ratio:.2f} (>0.10; avoid heavy dark medieval grout/crevices — use clean high-key 3-tone cel shading)"
                )
            if opaque >= 64 and high_key_ratio < 0.58:
                errors.append(
                    f"pokemon_high_key_ratio={high_key_ratio:.2f} (<0.58; keep >=58% of opaque pixels in bright sunny OKLab L>=54 GBA mid/highlight tones)"
                )
    if forbid_building_footprint and urban_class is None and w >= 64 and h >= 80:
        errors.append(
            f"building_footprint_guard={w}x{h} (>=4x5 tiles; buildings/shops/kiosks must use building-gen, or pass --allow-large-prop)"
        )
    if urban_class is not None:
        allowed_dims = URBAN_SCALE_CLASSES.get(urban_class)
        if allowed_dims is None:
            errors.append(f"unknown urban_class={urban_class!r}")
        elif w % tile_size == 0 and h % tile_size == 0:
            tw, th = w // tile_size, h // tile_size
            if (tw, th) not in allowed_dims:
                fmt = " or ".join(f"{aw}x{ah}" for aw, ah in allowed_dims)
                errors.append(f"urban_class={urban_class} requires {fmt} tiles, got {tw}x{th}")

    return SpriteReport(
        path=p,
        width=w,
        height=h,
        opaque_pixels=opaque,
        unique_colors=len(colors),
        palette_violations=pal_viol,
        alpha_violations=alpha_viol,
        pure_black_pixels=pure_black,
        oklab_dl_span=dl_span,
        adj_oklab_dl=adj_dl,
        pixel_sha256=pixel_sha256(p),
        errors=tuple(errors),
        dark_outline_ratio=dark_outline_ratio,
        flat_rect_ratio=flat_rect_ratio,
        high_key_ratio=high_key_ratio,
        dark_crevice_ratio=dark_crevice_ratio,
    )
