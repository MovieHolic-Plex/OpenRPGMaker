"""Locked-palette loading, pixel SHA-256, and material-contour inspection for building-gen."""
from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

TILE_SIZE = 16


@dataclasses.dataclass(frozen=True)
class LoadedPalette:
    name: str
    path: Path
    allowed_rgb: frozenset[tuple[int, int, int]]
    darkest_rgb: frozenset[tuple[int, int, int]]
    ramps: dict[str, tuple[tuple[int, int, int], ...]]


@dataclasses.dataclass(frozen=True)
class PartVerifyReport:
    path: Path
    ok: bool
    width: int
    height: int
    opaque_pixels: int
    unique_colors: int
    palette_violations: int
    alpha_violations: int
    pure_black_pixels: int
    interior_dark0_ratio: float
    errors: tuple[str, ...]


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def load_palette(path: str | Path) -> LoadedPalette:
    p = Path(path).resolve()
    raw = json.loads(p.read_text(encoding="utf-8"))
    ramps_raw = raw.get("ramps") or {}
    ramps: dict[str, tuple[tuple[int, int, int], ...]] = {}
    allowed: set[tuple[int, int, int]] = set()
    darkest: set[tuple[int, int, int]] = set()

    for rname, hex_list in ramps_raw.items():
        cols = tuple(_hex_to_rgb(h) for h in hex_list)
        ramps[rname] = cols
        allowed.update(cols)
        if cols:
            c0 = cols[0]
            lum0 = 0.2126 * c0[0] + 0.7152 * c0[1] + 0.0722 * c0[2]
            if rname in ("ink", "kuro") or lum0 < 24.0:
                darkest.add(c0)

    return LoadedPalette(
        name=str(raw.get("id") or p.stem),
        path=p,
        allowed_rgb=frozenset(allowed),
        darkest_rgb=frozenset(darkest),
        ramps=ramps,
    )


def pixel_sha256(im: Image.Image) -> str:
    rgba = im.convert("RGBA")
    header = f"{rgba.width}x{rgba.height}:".encode("ascii")
    return hashlib.sha256(header + rgba.tobytes()).hexdigest()


def luminance_map(arr: np.ndarray) -> np.ndarray:
    return 0.2126 * arr[:, :, 0].astype(np.float32) + 0.7152 * arr[:, :, 1].astype(np.float32) + 0.0722 * arr[:, :, 2].astype(np.float32)


def verify_part_image(
    png_path: str | Path,
    palette: LoadedPalette,
    *,
    max_interior_dark0_ratio: float = 0.28,
) -> PartVerifyReport:
    p = Path(png_path)
    im = Image.open(p).convert("RGBA")
    arr = np.asarray(im)
    h, w, _ = arr.shape
    errors: list[str] = []

    if w == 0 or h == 0 or w % TILE_SIZE != 0 or h % TILE_SIZE != 0:
        errors.append(f"dimensions {w}x{h} not positive multiples of {TILE_SIZE}")

    alpha = arr[:, :, 3]
    av = int(((alpha != 0) & (alpha != 255)).sum())
    if av > 0:
        errors.append(f"alpha_violations={av} (must be binary 0 or 255)")

    opaque_mask = alpha == 255
    opaque_count = int(opaque_mask.sum())
    if opaque_count == 0:
        errors.append("sprite is completely transparent")

    rgb_opaque = arr[:, :, :3][opaque_mask]
    pb = int(((rgb_opaque[:, 0] == 0) & (rgb_opaque[:, 1] == 0) & (rgb_opaque[:, 2] == 0)).sum()) if opaque_count else 0
    if pb > 0:
        errors.append(f"pure_black_pixels={pb} (#000000 forbidden)")

    pv = 0
    unique_cols: set[tuple[int, int, int]] = set()
    if opaque_count:
        uniq_arr, counts = np.unique(rgb_opaque, axis=0, return_counts=True)
        for col_row, cnt in zip(uniq_arr.tolist(), counts.tolist()):
            tup = (int(col_row[0]), int(col_row[1]), int(col_row[2]))
            unique_cols.add(tup)
            if tup not in palette.allowed_rgb:
                pv += int(cnt)
    if pv > 0:
        errors.append(f"palette_violations={pv} against {palette.name}")

    # Interior dark-ink wallpaper check (exclude 2px outer border of opaque silhouette)
    dark0_ratio = 0.0
    if h > 4 and w > 4 and opaque_count > 32 and palette.darkest_rgb:
        eroded = (
            opaque_mask[2:-2, 2:-2]
            & opaque_mask[1:-3, 2:-2]
            & opaque_mask[3:-1, 2:-2]
            & opaque_mask[2:-2, 1:-3]
            & opaque_mask[2:-2, 3:-1]
        )
        n_int = int(eroded.sum())
        if n_int > 16:
            int_rgb = arr[2:-2, 2:-2, :3][eroded]
            dark_hits = sum(
                int(((int_rgb[:, 0] == dr[0]) & (int_rgb[:, 1] == dr[1]) & (int_rgb[:, 2] == dr[2])).sum())
                for dr in palette.darkest_rgb
            )
            dark0_ratio = dark_hits / n_int
            if dark0_ratio > max_interior_dark0_ratio:
                errors.append(
                    f"interior_dark0_ratio={dark0_ratio:.2f} > {max_interior_dark0_ratio:.2f} (cartoon black ink grid lines inside part)"
                )

    return PartVerifyReport(
        path=p,
        ok=len(errors) == 0,
        width=w,
        height=h,
        opaque_pixels=opaque_count,
        unique_colors=len(unique_cols),
        palette_violations=pv,
        alpha_violations=av,
        pure_black_pixels=pb,
        interior_dark0_ratio=dark0_ratio,
        errors=tuple(errors),
    )
