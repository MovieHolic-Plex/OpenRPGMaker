"""Locked palette loading and strict pixel/alpha validation."""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

TILE_SIZE = 16


def _luma_bt709(r: int, g: int, b: int) -> float:
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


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
    """Compute canonical WxH + RGBA bytes SHA-256 matching OpenRPGMaker object-gate."""
    im = Image.open(path).convert("RGBA")
    h = hashlib.sha256()
    h.update(f"{im.width}x{im.height}\n".encode("ascii"))
    h.update(im.tobytes())
    return h.hexdigest()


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
    pixel_sha256: str
    errors: tuple[str, ...]
    luma_mean: float = 0.0
    luma_std: float = 0.0
    luma_span: float = 0.0
    adj_grad: float = 0.0
    seam_ratio: float = 0.0

    @property
    def ok(self) -> bool:
        return not self.errors


def verify_sprite(
    path: str | Path,
    allowed_rgb: set[tuple[int, int, int]] | None = None,
    *,
    tile_size: int = TILE_SIZE,
    forbid_pure_black: bool = False,
    terrain_mode: bool = False,
    max_luma_span: float = 42.0,
    min_luma_std: float = 4.5,
    max_luma_std: float = 22.0,
    max_adj_grad: float = 14.0,
    max_seam_ratio: float = 1.08,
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
    lumas: list[float] = []

    for r, g, b, a in data:
        if a not in (0, 255):
            alpha_viol += 1
        elif a == 255:
            opaque += 1
            rgb = (r, g, b)
            colors.add(rgb)
            lumas.append(_luma_bt709(r, g, b))
            if rgb == (0, 0, 0):
                pure_black += 1
            if allowed_rgb is not None and rgb not in allowed_rgb:
                pal_viol += 1

    luma_mean = sum(lumas) / len(lumas) if lumas else 0.0
    luma_std = (
        math.sqrt(sum((lv - luma_mean) ** 2 for lv in lumas) / len(lumas))
        if lumas
        else 0.0
    )
    luma_span = (max(lumas) - min(lumas)) if lumas else 0.0

    adj_grad = 0.0
    seam_ratio = 0.0
    if w > 1 and h > 1 and opaque == w * h:
        grid = [[_luma_bt709(data[y * w + x][0], data[y * w + x][1], data[y * w + x][2]) for x in range(w)] for y in range(h)]
        dx_sum = sum(abs(grid[y][x + 1] - grid[y][x]) for y in range(h) for x in range(w - 1))
        dy_sum = sum(abs(grid[y + 1][x] - grid[y][x]) for y in range(h - 1) for x in range(w))
        dx_mean = dx_sum / (h * (w - 1))
        dy_mean = dy_sum / ((h - 1) * w)
        adj_grad = 0.5 * (dx_mean + dy_mean)

        wrap_x = sum(abs(grid[y][0] - grid[y][w - 1]) for y in range(h)) / h
        wrap_y = sum(abs(grid[0][x] - grid[h - 1][x]) for x in range(w)) / w
        wrap_mean = 0.5 * (wrap_x + wrap_y)
        seam_ratio = wrap_mean / max(adj_grad, 0.5)

    errors: list[str] = []
    if w <= 0 or h <= 0 or w % tile_size != 0 or h % tile_size != 0:
        errors.append(f"dimensions {w}x{h} not multiples of {tile_size}")
    if opaque == 0:
        errors.append("empty sprite (0 opaque pixels)")
    if alpha_viol > 0:
        errors.append(f"alpha_violations={alpha_viol} (must be strictly 0 or 255)")
    if pal_viol > 0:
        errors.append(f"palette_violations={pal_viol}")
    if (forbid_pure_black or terrain_mode) and pure_black > 0:
        errors.append(f"pure_black_pixels={pure_black}")

    if terrain_mode:
        if opaque != w * h:
            errors.append(f"terrain requires 100% full-bleed opaque pixels ({opaque}/{w * h})")
        if luma_span > max_luma_span:
            errors.append(f"luma_span={luma_span:.1f} > max_luma_span={max_luma_span:.1f}")
        if luma_std < min_luma_std:
            errors.append(f"luma_std={luma_std:.1f} < min_luma_std={min_luma_std:.1f} (too flat)")
        if luma_std > max_luma_std:
            errors.append(f"luma_std={luma_std:.1f} > max_luma_std={max_luma_std:.1f} (too noisy)")
        if adj_grad > max_adj_grad:
            errors.append(f"adj_grad={adj_grad:.2f} > max_adj_grad={max_adj_grad:.2f}")
        if seam_ratio > max_seam_ratio:
            errors.append(f"seam_ratio={seam_ratio:.2f} > max_seam_ratio={max_seam_ratio:.2f}")

    return SpriteReport(
        path=p,
        width=w,
        height=h,
        opaque_pixels=opaque,
        unique_colors=len(colors),
        palette_violations=pal_viol,
        alpha_violations=alpha_viol,
        pure_black_pixels=pure_black,
        pixel_sha256=pixel_sha256(p),
        errors=tuple(errors),
        luma_mean=luma_mean,
        luma_std=luma_std,
        luma_span=luma_span,
        adj_grad=adj_grad,
        seam_ratio=seam_ratio,
    )
