"""Transparent Alpha-Edge 47-Blob Autotile Synthesizers & Verifiers (O(N) multi-terrain blending).

Generates 53-file 16x16 RGBA terrain packs (`m_000..m_255`, `v_0..v_4`, `outer.png`) from a single
seamless 64x64 (4x4 sub-cell) master texture so ANY terrain pack composites cleanly over ANY
1st-layer base floor via `GameMap.lowerOverlayTiles` (layer 2, `AutotileGroup.layer = "lowerOverlay"`).

Four official edge presets:
  - `organic`: smooth rounded natural boundary (grass, snow, sand, dirt, moss, flowers, volcanic ash)
  - `basin`:   3/4-perspective recessed water/lava/void embankment with north bank wall & drop shadow
  - `curb`:    crisp flush stone/brick/pavement/asphalt curb with subtle 8px joints & bevel
  - `trim`:    ornate indoor carpet/tatami/mosaic trim border + optional woven pixel fringe
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

from .palette import load_palette, verify_sprite
from .terrain import CANON_47, DIRS, _h32

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]


def load_palette_rgbs(palette_path: Path) -> list[RGB]:
    """Load non-pure-black RGB tuples using the official objectgen_v2 palette loader."""
    out = sorted(rgb for rgb in load_palette(palette_path) if rgb != (0, 0, 0))
    if not out:
        raise ValueError(f"Empty palette: {palette_path}")
    return out


def _cie_dist2(a: RGB, b: RGB) -> float:
    rmean = (a[0] + b[0]) * 0.5
    dr = a[0] - b[0]
    dg = a[1] - b[1]
    db = a[2] - b[2]
    return (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db


class PaletteSnapper:
    """Fast cached perceptual palette snapper (never emits pure black)."""

    def __init__(self, palette: list[RGB]) -> None:
        self.palette = [rgb for rgb in palette if rgb != (0, 0, 0)]
        self._cache: dict[RGB, Color] = {}

    def snap(self, rgb: RGB) -> Color:
        hit = self._cache.get(rgb)
        if hit is not None:
            return hit
        best = min(self.palette, key=lambda c: _cie_dist2(rgb, c))
        col = (best[0], best[1], best[2], 255)
        self._cache[rgb] = col
        return col

    def scale(self, col: Color, factor: float) -> Color:
        if col[3] == 0:
            return (0, 0, 0, 0)
        rgb = (
            max(1, min(255, int(round(col[0] * factor)))),
            max(1, min(255, int(round(col[1] * factor)))),
            max(1, min(255, int(round(col[2] * factor)))),
        )
        return self.snap(rgb)


def _split_master_64(master_64: Image.Image, snapper: PaletteSnapper) -> list[Image.Image]:
    im = master_64.convert("RGBA")
    if im.size != (64, 64):
        raise ValueError(f"master_64 must be 64x64, got {im.size}")
    # Snap entire master cleanly to allowed palette (opaque, zero pure black)
    px = im.load()
    assert px is not None
    snapped = Image.new("RGBA", (64, 64))
    spx = snapped.load()
    assert spx is not None
    for y in range(64):
        for x in range(64):
            r, g, b, _a = px[x, y]
            spx[x, y] = snapper.snap((r, g, b))
    return [
        snapped.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]


def _pick_auto_rim_colors(b00: Image.Image, snapper: PaletteSnapper) -> tuple[Color, Color, Color]:
    """Derive harmonious (dark, mid, light) rim colors from the master's median luminance."""
    px = list(b00.getdata())
    n = len(px)
    ar = sum(c[0] for c in px) / n
    ag = sum(c[1] for c in px) / n
    ab = sum(c[2] for c in px) / n
    dark = snapper.snap((max(8, int(ar * 0.52)), max(8, int(ag * 0.52)), max(8, int(ab * 0.55))))
    mid = snapper.snap((max(12, int(ar * 0.78)), max(12, int(ag * 0.78)), max(12, int(ab * 0.80))))
    light = snapper.snap((min(250, int(ar * 1.15)), min(250, int(ag * 1.15)), min(250, int(ab * 1.15))))
    return dark, mid, light


def synthesize_alpha_organic_47(
    master_64: Image.Image,
    palette_rgbs: list[RGB],
    *,
    seed: int = 11,
    rim_darken: float = 0.78,
    inset: float = 2.0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Smooth rounded JRPG organic alpha-edge 47-blob (no spiky teeth, outer alpha=0)."""
    snapper = PaletteSnapper(palette_rgbs)
    bodies = _split_master_64(master_64, snapper)
    b00 = bodies[0]
    bpx = b00.load()
    assert bpx is not None

    wave_a = (0.0, 0.2, 0.6, 1.0, 1.1, 0.8, 0.4, 0.1, 0.2, 0.6, 1.0, 1.1, 0.8, 0.4, 0.1, 0.0)
    wave_b = (0.0, 0.1, 0.4, 0.9, 1.0, 0.7, 0.2, 0.0, 0.3, 0.8, 1.1, 0.9, 0.5, 0.2, 0.0, 0.0)
    r_c = 5.0
    r_in = 3.2

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        inside = [[False] * 16 for _ in range(16)]
        for y in range(16):
            for x in range(16):
                pn = inset + wave_a[x]
                ps = inset + wave_b[x]
                pw = inset + wave_b[y]
                pe = inset + wave_a[y]
                dn = (y - pn) if not has_n else 99.0
                ds = ((15 - y) - ps) if not has_s else 99.0
                dw = (x - pw) if not has_w else 99.0
                de = ((15 - x) - pe) if not has_e else 99.0
                d = min(dn, ds, dw, de)
                if not has_n and not has_w and x < inset + r_c and y < inset + r_c:
                    dx, dy = (inset + r_c) - x, (inset + r_c) - y
                    d = min(d, r_c - math.hypot(dx, dy))
                if not has_n and not has_e and (15 - x) < inset + r_c and y < inset + r_c:
                    dx, dy = (inset + r_c) - (15 - x), (inset + r_c) - y
                    d = min(d, r_c - math.hypot(dx, dy))
                if not has_s and not has_w and x < inset + r_c and (15 - y) < inset + r_c:
                    dx, dy = (inset + r_c) - x, (inset + r_c) - (15 - y)
                    d = min(d, r_c - math.hypot(dx, dy))
                if not has_s and not has_e and (15 - x) < inset + r_c and (15 - y) < inset + r_c:
                    dx, dy = (inset + r_c) - (15 - x), (inset + r_c) - (15 - y)
                    d = min(d, r_c - math.hypot(dx, dy))
                if has_n and has_w and not has_nw:
                    d = min(d, math.hypot(x, y) - r_in)
                if has_n and has_e and not has_ne:
                    d = min(d, math.hypot(15 - x, y) - r_in)
                if has_s and has_w and not has_sw:
                    d = min(d, math.hypot(x, 15 - y) - r_in)
                if has_s and has_e and not has_se:
                    d = min(d, math.hypot(15 - x, 15 - y) - r_in)
                if d >= 0.35:
                    inside[y][x] = True
                elif d >= -0.35:
                    inside[y][x] = (_h32(x, y, seed + 17) % 3 != 0)

        cell = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = cell.load()
        assert px is not None
        for y in range(16):
            for x in range(16):
                if not inside[y][x]:
                    continue
                col = bpx[x, y]
                exp_s = y < 15 and not inside[y + 1][x]
                exp_e = x < 15 and not inside[y][x + 1]
                exp_n = y > 0 and not inside[y - 1][x]
                exp_w = x > 0 and not inside[y][x - 1]
                if exp_s or exp_e:
                    px[x, y] = snapper.scale(col, rim_darken)
                elif exp_n or exp_w:
                    px[x, y] = snapper.scale(col, 1.06)
                else:
                    px[x, y] = col
        cells[m] = cell
    return cells, bodies


def synthesize_alpha_basin_47(
    master_64: Image.Image,
    palette_rgbs: list[RGB],
    *,
    bank_dark: RGB | None = None,
    bank_wall: RGB | None = None,
    bank_lip: RGB | None = None,
    foam_col: RGB | None = None,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """3/4-perspective rounded water/lava/void basin with carved north bank wall & outer alpha=0."""
    snapper = PaletteSnapper(palette_rgbs)
    bodies = _split_master_64(master_64, snapper)
    b00 = bodies[0]
    bpx = b00.load()
    assert bpx is not None

    c_dark = snapper.snap(bank_dark or (42, 54, 62))
    c_wall = snapper.snap(bank_wall or (96, 106, 104))
    c_lip = snapper.snap(bank_lip or (156, 166, 156))
    c_foam = snapper.snap(foam_col or (214, 238, 236))

    inset = 2.0
    r_c = 5.5
    r_in = 3.5

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        cell = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = cell.load()
        assert px is not None
        for y in range(16):
            for x in range(16):
                dn = (y - inset) if not has_n else 99.0
                ds = ((15 - y) - inset) if not has_s else 99.0
                dw = (x - inset) if not has_w else 99.0
                de = ((15 - x) - inset) if not has_e else 99.0
                d = min(dn, ds, dw, de)
                if not has_n and not has_w and x < inset + r_c and y < inset + r_c:
                    d = min(d, r_c - math.hypot((inset + r_c) - x, (inset + r_c) - y))
                if not has_n and not has_e and (15 - x) < inset + r_c and y < inset + r_c:
                    d = min(d, r_c - math.hypot((inset + r_c) - (15 - x), (inset + r_c) - y))
                if not has_s and not has_w and x < inset + r_c and (15 - y) < inset + r_c:
                    d = min(d, r_c - math.hypot((inset + r_c) - x, (inset + r_c) - (15 - y)))
                if not has_s and not has_e and (15 - x) < inset + r_c and (15 - y) < inset + r_c:
                    d = min(d, r_c - math.hypot((inset + r_c) - (15 - x), (inset + r_c) - (15 - y)))
                if has_n and has_w and not has_nw:
                    d = min(d, math.hypot(x, y) - r_in)
                if has_n and has_e and not has_ne:
                    d = min(d, math.hypot(15 - x, y) - r_in)
                if has_s and has_w and not has_sw:
                    d = min(d, math.hypot(x, 15 - y) - r_in)
                if has_s and has_e and not has_se:
                    d = min(d, math.hypot(15 - x, 15 - y) - r_in)

                if d < 0.0:
                    continue
                if d < 1.0:
                    px[x, y] = c_dark
                elif d < 2.2:
                    px[x, y] = c_wall if (not has_n and y < 7) else c_lip
                elif not has_n and d < 3.6 and y < 8:
                    px[x, y] = c_wall if d < 3.0 else c_dark
                elif not has_n and d < 4.5 and y < 9:
                    px[x, y] = c_foam if ((x + y) % 3 == 0) else snapper.scale(bpx[x, y], 0.74)
                else:
                    px[x, y] = bpx[x, y]
        cells[m] = cell
    return cells, bodies


def synthesize_alpha_curb_47(
    master_64: Image.Image,
    palette_rgbs: list[RGB],
    *,
    lip_dark: RGB | None = None,
    lip_mid: RGB | None = None,
    lip_light: RGB | None = None,
    seed: int = 0,
    inset: int = 1,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Crisp stone/brick/pavement/asphalt curb with 1px outer transparent margin & beveled edge."""
    snapper = PaletteSnapper(palette_rgbs)
    bodies = _split_master_64(master_64, snapper)
    b00 = bodies[0]
    bpx = b00.load()
    assert bpx is not None

    auto_dark, auto_mid, auto_light = _pick_auto_rim_colors(b00, snapper)
    c_dark = snapper.snap(lip_dark) if lip_dark else auto_dark
    c_mid = snapper.snap(lip_mid) if lip_mid else auto_mid
    c_light = snapper.snap(lip_light) if lip_light else auto_light

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        cell = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = cell.load()
        assert px is not None
        for y in range(16):
            for x in range(16):
                dn = (y - inset) if not has_n else 99
                ds = ((15 - y) - inset) if not has_s else 99
                dw = (x - inset) if not has_w else 99
                de = ((15 - x) - inset) if not has_e else 99
                md = min(dn, ds, dw, de)

                # Slight 1px chamfer on outer convex corners
                chamfer = (
                    (not has_n and not has_w and x == inset and y == inset)
                    or (not has_n and not has_e and x == 15 - inset and y == inset)
                    or (not has_s and not has_w and x == inset and y == 15 - inset)
                    or (not has_s and not has_e and x == 15 - inset and y == 15 - inset)
                )
                # Concave inner corner cutout
                in_empty = (
                    (has_n and has_w and not has_nw and x < inset and y < inset)
                    or (has_n and has_e and not has_ne and x > 15 - inset and y < inset)
                    or (has_s and has_w and not has_sw and x < inset and y > 15 - inset)
                    or (has_s and has_e and not has_se and x > 15 - inset and y > 15 - inset)
                )
                in_bevel = (
                    (has_n and has_w and not has_nw and x <= inset and y <= inset)
                    or (has_n and has_e and not has_ne and x >= 15 - inset and y <= inset)
                    or (has_s and has_w and not has_sw and x <= inset and y >= 15 - inset)
                    or (has_s and has_e and not has_se and x >= 15 - inset and y >= 15 - inset)
                )
                if md < 0 or chamfer or in_empty:
                    continue
                joint_h = (x + seed) % 8 == 0
                joint_v = (y + seed) % 8 == 0
                if in_bevel:
                    px[x, y] = c_dark
                elif md == 0:
                    if ds == 0 or de == 0:
                        px[x, y] = c_dark
                    else:
                        px[x, y] = c_dark if (joint_h if dn == 0 else joint_v) else c_mid
                elif md == 1:
                    if dn == 1 or dw == 1:
                        px[x, y] = c_mid if (joint_h if dn == 1 else joint_v) else c_light
                    else:
                        px[x, y] = c_mid
                else:
                    px[x, y] = bpx[x, y]
        cells[m] = cell
    return cells, bodies


def synthesize_alpha_trim_47(
    master_64: Image.Image,
    palette_rgbs: list[RGB],
    *,
    trim_dark: RGB | None = None,
    trim_accent: RGB | None = None,
    fringe: bool = True,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Ornate indoor carpet/tatami/mosaic trim border + optional woven pixel fringe, outer alpha=0."""
    snapper = PaletteSnapper(palette_rgbs)
    bodies = _split_master_64(master_64, snapper)
    b00 = bodies[0]
    bpx = b00.load()
    assert bpx is not None

    auto_dark, _mid, auto_light = _pick_auto_rim_colors(b00, snapper)
    c_dark = snapper.snap(trim_dark) if trim_dark else auto_dark
    c_accent = snapper.snap(trim_accent) if trim_accent else auto_light

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        cell = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = cell.load()
        assert px is not None
        inset = 2 if fringe else 1
        for y in range(16):
            for x in range(16):
                dn = (y - inset) if not has_n else 99
                ds = ((15 - y) - inset) if not has_s else 99
                dw = (x - inset) if not has_w else 99
                de = ((15 - x) - inset) if not has_e else 99
                md = min(dn, ds, dw, de)

                in_c = (
                    (has_n and has_w and not has_nw and x < inset + 1 and y < inset + 1)
                    or (has_n and has_e and not has_ne and x > 14 - inset and y < inset + 1)
                    or (has_s and has_w and not has_sw and x < inset + 1 and y > 14 - inset)
                    or (has_s and has_e and not has_se and x > 14 - inset and y > 14 - inset)
                )
                in_empty = (
                    (has_n and has_w and not has_nw and x < inset and y < inset)
                    or (has_n and has_e and not has_ne and x > 15 - inset and y < inset)
                    or (has_s and has_w and not has_sw and x < inset and y > 15 - inset)
                    or (has_s and has_e and not has_se and x > 15 - inset and y > 15 - inset)
                )
                if in_empty:
                    continue
                if in_c:
                    px[x, y] = c_accent
                elif md < 0:
                    if fringe and md == -1 and ((x + y) % 2 == 0):
                        # Avoid fringe floating diagonally outside outer corners
                        outer_corner = (
                            (not has_n and not has_w and x < inset and y < inset)
                            or (not has_n and not has_e and x > 15 - inset and y < inset)
                            or (not has_s and not has_w and x < inset and y > 15 - inset)
                            or (not has_s and not has_e and x > 15 - inset and y > 15 - inset)
                        )
                        if not outer_corner:
                            px[x, y] = c_accent
                elif md == 0:
                    px[x, y] = c_dark
                elif md == 1:
                    px[x, y] = c_accent
                else:
                    px[x, y] = bpx[x, y]
        cells[m] = cell
    return cells, bodies


def build_and_verify_alpha_47_pack(
    master_64: Image.Image,
    out_dir: Path,
    palette_path: Path,
    *,
    edge_style: str = "organic",
    seed: int = 11,
    **kwargs: Any,
) -> dict[str, Any]:
    """Synthesize & strictly verify a 53-file transparent alpha-edge 47-blob pack.

    Outputs:
      - `m_000.png .. m_255.png` (47 canonical masks; edges have alpha=0 outer, `m_255` opaque)
      - `v_0.png .. v_4.png` (5 distinct opaque interior sub-cells from the 4x4 master)
      - `outer.png` (opaque 16x16 base fill = `m_255.png`, for optional 1st-layer base filling)
    """
    pal_rgbs = load_palette_rgbs(palette_path)
    pal_set = set(pal_rgbs)

    if edge_style == "organic":
        cells, bodies = synthesize_alpha_organic_47(master_64, pal_rgbs, seed=seed, **kwargs)
    elif edge_style == "basin":
        cells, bodies = synthesize_alpha_basin_47(master_64, pal_rgbs, **kwargs)
    elif edge_style == "curb":
        cells, bodies = synthesize_alpha_curb_47(master_64, pal_rgbs, seed=seed, **kwargs)
    elif edge_style == "trim":
        cells, bodies = synthesize_alpha_trim_47(master_64, pal_rgbs, **kwargs)
    else:
        raise ValueError(f"Unknown edge_style: {edge_style}")

    # Pick 5 distinct interior variations from bodies[1..15]
    seen_bytes = {bodies[0].tobytes()}
    variants: list[Image.Image] = []
    for idx in (5, 10, 15, 3, 12, 1, 2, 4, 6, 7, 8, 9, 11, 13, 14):
        b = bodies[idx]
        raw = b.tobytes()
        if raw not in seen_bytes:
            seen_bytes.add(raw)
            variants.append(b)
            if len(variants) == 5:
                break
    while len(variants) < 5:
        variants.append(bodies[(len(variants) + 1) % 16])

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for m in CANON_47:
        p = out_dir / f"m_{m:03d}.png"
        cells[m].save(p)
        written.append(p)
    for vi, vim in enumerate(variants):
        p = out_dir / f"v_{vi}.png"
        vim.save(p)
        written.append(p)
    outer_p = out_dir / "outer.png"
    cells[255].save(outer_p)
    written.append(outer_p)

    # Strict verification: every single tile must pass verify_sprite (pv=0, av=0, pure_black=0)
    errors: list[str] = []
    for p in written:
        res = verify_sprite(p, pal_set, forbid_pure_black=True)
        if res.errors:
            errors.append(f"{p.name}: {'; '.join(res.errors)}")
    # Verify m_000 has genuine transparent outer pixels (alpha-edge contract)
    m0_alphas = [a for _r, _g, _b, a in cells[0].getdata()]
    if 0 not in m0_alphas:
        errors.append("m_000.png has zero transparent pixels (not alpha-edge!)")
    if 255 not in m0_alphas:
        errors.append("m_000.png is completely transparent!")
    if errors:
        raise AssertionError(f"Alpha-edge pack verification failed for {out_dir}:\n" + "\n".join(errors[:10]))

    return {
        "outDir": str(out_dir),
        "edgeStyle": edge_style,
        "files": len(written),
        "uniqueSubcells": len({b.tobytes() for b in bodies}),
        "transparentPxInM000": m0_alphas.count(0),
    }


def render_alpha_47_qa_sheet(
    pack_dirs: list[tuple[str, Path]],
    out_png: Path,
    repo_root: Path,
    *,
    scale: int = 2,
) -> Path:
    """Render a multi-ground visual QA sheet compositing each alpha-edge pack onto 4 contrasting floors."""
    base_paths = [
        repo_root / "tiledata/beodeul-city/terrain_packs_v3/biomes/wild-flower-meadow/m_255.png",
        repo_root / "tiledata/desert-east/terrain_packs_v3/biomes/wild-desert-scrub/m_255.png",
        repo_root / "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/cave-ice-floor/m_255.png",
        repo_root / "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/dungeon-stone-floor/m_255.png",
    ]
    bases = [Image.open(p).convert("RGBA") for p in base_paths]

    w_cells, h_cells = 5, 4
    grid = [
        [False, False, False, False, False],
        [False, True, True, True, False],
        [False, True, True, False, False],
        [False, False, False, False, False],
    ]

    def mask_at(x: int, y: int) -> int:
        def has(nx: int, ny: int) -> bool:
            return 0 <= nx < w_cells and 0 <= ny < h_cells and grid[ny][nx]
        n, e, s, w_ = has(x, y - 1), has(x + 1, y), has(x, y + 1), has(x - 1, y)
        m = 0
        if n: m |= DIRS["N"]
        if e: m |= DIRS["E"]
        if s: m |= DIRS["S"]
        if w_: m |= DIRS["W"]
        if n and e and has(x + 1, y - 1): m |= DIRS["NE"]
        if s and e and has(x + 1, y + 1): m |= DIRS["SE"]
        if s and w_ and has(x - 1, y + 1): m |= DIRS["SW"]
        if n and w_ and has(x - 1, y - 1): m |= DIRS["NW"]
        return m

    pw, ph = w_cells * 16, h_cells * 16
    gap = 4
    row_w = pw * 4 + gap * 3
    total_h = len(pack_dirs) * (ph + gap) - gap
    canvas = Image.new("RGBA", (row_w, max(1, total_h)), (18, 22, 30, 255))

    for idx, (_label, pdir) in enumerate(pack_dirs):
        cells = {m: Image.open(pdir / f"m_{m:03d}.png").convert("RGBA") for m in CANON_47}
        vars5 = [Image.open(pdir / f"v_{i}.png").convert("RGBA") for i in range(5)]
        ry = idx * (ph + gap)
        for bi, base in enumerate(bases):
            patch = Image.new("RGBA", (pw, ph))
            for y in range(h_cells):
                for x in range(w_cells):
                    patch.paste(base, (x * 16, y * 16))
                    if grid[y][x]:
                        m = mask_at(x, y)
                        tile = vars5[(x * 3 + y * 5) % 5] if m == 255 else cells[m]
                        patch.alpha_composite(tile, (x * 16, y * 16))
            canvas.paste(patch, (bi * (pw + gap), ry))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.resize((canvas.width * scale, canvas.height * scale), Image.NEAREST).save(out_png)
    return out_png

