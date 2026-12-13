"""Per-chipset Style-Sheet & Palette Extractor (v5 · IMG 3 of 3).

Supports the two-phase v5 workflow:
  - Phase 0 (Free-Color Seed): Author 4-6 gold non-building anchors for a new
    chipset using OPRN global craft (IMG 1 + IMG 2) without a pre-existing
    palette lock. Once approved, run `extract_chipset_palette` +
    `build_chipset_style_sheet` to freeze `chipsets/<id>/palette.json` and
    `chipsets/<id>/style-sheet.png`.
  - Phase 1+ (Mass Production): Every Carbon worker receives the exact 3-image
    Reference Pack (IMG 1 view34-pairs + IMG 2 house-craft-sheet + IMG 3
    chipsets/<id>/style-sheet.png) so dozens of parallel workers draw in one
    unified chipset atmosphere while keeping full genre color freedom.
"""
from __future__ import annotations

import colorsys
import json
import shutil
from collections import Counter
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw

from .craft_sheet import _checker_bg, load_font
from .palette import load_palette, pixel_sha256
from .primitives import RGB, rgb_to_hex


def _rgb_hsl(rgb: RGB) -> tuple[float, float, float]:
    h, l, s = colorsys.rgb_to_hls(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    return h, s, l


def _bucket_name(rgb: RGB) -> str:
    h, s, l = _rgb_hsl(rgb)
    if l < 0.14:
        return "ink"
    if s < 0.14:
        return "neutral"
    deg = h * 360.0
    if deg < 22 or deg >= 340:
        return "red"
    if deg < 48:
        return "amber"
    if deg < 75:
        return "gold"
    if deg < 155:
        return "green"
    if deg < 200:
        return "cyan"
    if deg < 255:
        return "blue"
    if deg < 295:
        return "purple"
    return "magenta"


def collect_anchor_colors(sprite_paths: Sequence[Path]) -> tuple[Counter[RGB], dict[str, list[RGB]]]:
    """Collect non-black opaque colors across anchor sprites and bucket them into sorted ramps."""
    counts: Counter[RGB] = Counter()
    for sp in sprite_paths:
        im = Image.open(sp).convert("RGBA")
        data = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
        for r, g, b, a in data:
            if a == 255 and (r, g, b) != (0, 0, 0):
                counts[(r, g, b)] += 1
    buckets: dict[str, list[RGB]] = {}
    for rgb in counts:
        b = _bucket_name(rgb)
        buckets.setdefault(b, []).append(rgb)
    for b in buckets:
        buckets[b].sort(key=lambda c: _rgb_hsl(c)[2])  # dark -> light
    return counts, buckets


def extract_chipset_palette(
    sprite_paths: Sequence[Path],
    out_palette_path: str | Path,
    *,
    chipset_id: str,
    base_palette_path: str | Path | None = None,
) -> Path:
    """Extract a chipset-owned palette JSON from approved Phase 0 seed sprites.

    Optionally merges with a base genre palette if `base_palette_path` is given,
    preserving full color expressiveness while forbidding pure #000000.
    """
    _, buckets = collect_anchor_colors(sprite_paths)
    if base_palette_path is not None and Path(base_palette_path).is_file():
        base_cols = load_palette(base_palette_path)
        for rgb in base_cols:
            if rgb != (0, 0, 0):
                b = _bucket_name(rgb)
                if rgb not in buckets.get(b, []):
                    buckets.setdefault(b, []).append(rgb)
        for b in buckets:
            buckets[b].sort(key=lambda c: _rgb_hsl(c)[2])

    ramp_order = ("ink", "neutral", "red", "amber", "gold", "green", "cyan", "blue", "purple", "magenta")
    ramps: dict[str, list[str]] = {}
    for key in ramp_order:
        if buckets.get(key):
            ramps[key] = [rgb_to_hex(c) for c in buckets[key]]

    total = sum(len(v) for v in ramps.values())
    doc = {
        "_doc": f"Chipset palette for '{chipset_id}' extracted from {len(sprite_paths)} approved gold anchor(s) ({total} non-black colors).",
        "schema": "oprn-chipset-palette/1",
        "chipset": chipset_id,
        "ramps": ramps,
    }
    out = Path(out_palette_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def build_chipset_style_sheet(
    chipset_id: str,
    sprite_paths: Sequence[str | Path],
    out_dir: str | Path,
    *,
    title: str | None = None,
    palette_path: str | Path | None = None,
    extract_palette: bool = False,
    copy_anchors: bool = True,
    hero_sprite: str | Path | None = None,
) -> dict[str, Path]:
    """Render `chipsets/<id>/style-sheet.png` (IMG 3/3) + `chipset.json` (+ optional `palette.json`)."""
    paths = [Path(p) for p in sprite_paths]
    if not paths:
        raise ValueError("build_chipset_style_sheet requires at least 1 anchor sprite")
    for p in paths:
        if not p.is_file():
            raise FileNotFoundError(f"Anchor sprite not found: {p}")

    odir = Path(out_dir)
    odir.mkdir(parents=True, exist_ok=True)

    # Optionally copy anchor PNGs into chipsets/<id>/anchors/ so the chipset folder is self-contained
    stored_anchors: list[Path] = []
    if copy_anchors:
        seen_names: set[str] = set()
        for p in paths:
            if p.name in seen_names:
                raise ValueError(f"Duplicate anchor filename {p.name!r} in chipset-sheet inputs")
            seen_names.add(p.name)
        adir = odir / "anchors"
        adir.mkdir(parents=True, exist_ok=True)
        for p in paths:
            dst = adir / p.name
            if p.resolve() != dst.resolve():
                shutil.copy2(p, dst)
            stored_anchors.append(dst)
    else:
        stored_anchors = list(paths)

    counts, buckets = collect_anchor_colors(stored_anchors)

    # Palette resolution / extraction
    resolved_palette: Path | None = None
    if extract_palette:
        resolved_palette = extract_chipset_palette(
            stored_anchors,
            odir / "palette.json",
            chipset_id=chipset_id,
            base_palette_path=palette_path,
        )
    elif palette_path is not None:
        resolved_palette = Path(palette_path)

    # Render style-sheet.png (IMG 3/3)
    f_title = load_font(15, bold=True)
    f_sub = load_font(11, bold=False)
    f_card = load_font(11, bold=True)
    f_tiny = load_font(10, bold=False)

    anchors_to_show = stored_anchors[:6]
    cols = 3 if len(anchors_to_show) >= 3 else max(1, len(anchors_to_show))
    rows = (len(anchors_to_show) + cols - 1) // cols

    W = 960
    header_h = 52
    cell_w = (W - 18 * 2 - 12 * (cols - 1)) // cols
    cell_h = 196
    grid_h = rows * cell_h + (rows - 1) * 12
    swatch_h = 92
    footer_h = 28
    H = header_h + 16 + grid_h + 16 + swatch_h + 16 + footer_h

    canvas = Image.new("RGBA", (W, H), (22, 26, 35, 255))
    draw = ImageDraw.Draw(canvas)

    # Header
    draw.rectangle([0, 0, W, header_h], fill=(30, 36, 49, 255))
    draw.line([(0, header_h), (W, header_h)], fill=(66, 78, 104, 255), width=2)
    heading = title or f"CHIPSET STYLE SHEET (v5 · IMG 3/3) — {chipset_id}"
    draw.text((18, 9), heading, fill=(238, 243, 252, 255), font=f_title)
    draw.text(
        (18, 30),
        f"Match this chipset's color mood, material finishes & silhouette density ({len(anchors_to_show)} gold anchors · {len(counts)} unique anchor colors)",
        fill=(152, 168, 196, 255),
        font=f_sub,
    )

    # Optional 24x32 hero scale badge in top-right of header if provided
    hero_p = Path(hero_sprite) if hero_sprite else None
    if hero_p is not None and hero_p.is_file():
        him = Image.open(hero_p).convert("RGBA")
        canvas.alpha_composite(him, (W - 42, 10))
        draw.text((W - 118, 18), "Hero 24×32", fill=(168, 184, 212, 255), font=f_tiny)

    # Anchor Grid
    y0 = header_h + 16
    for idx, sp in enumerate(anchors_to_show):
        c, r = idx % cols, idx // cols
        cx = 18 + c * (cell_w + 12)
        cy = y0 + r * (cell_h + 12)
        draw.rounded_rectangle([cx, cy, cx + cell_w, cy + cell_h], radius=8, fill=(31, 36, 48, 255), outline=(62, 72, 94, 255))
        im = Image.open(sp).convert("RGBA")
        # Determine largest integer scale <= 4 that fits cleanly
        st_x, st_y = cx + 8, cy + 26
        st_w, st_h = cell_w - 16, cell_h - 34
        bg = _checker_bg(st_w, st_h)
        canvas.alpha_composite(bg, (st_x, st_y))
        draw.rectangle([st_x, st_y, st_x + st_w - 1, st_y + st_h - 1], outline=(76, 88, 114, 255))

        max_w, max_h = st_w - 16, st_h - 16
        scale = 4
        while scale > 1 and (im.width * scale > max_w or im.height * scale > max_h):
            scale -= 1
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)

        can_inset = scale >= 2 and im.width <= st_w - 16 and im.height <= st_h - 16
        sc_x = st_x + (10 if can_inset and sc.width + im.width + 22 <= st_w else (st_w - sc.width) // 2)
        sc_y = st_y + (st_h - sc.height) // 2
        if can_inset and (sc_x + sc.width > st_x + st_w - im.width - 10) and (sc_y + sc.height > st_y + st_h - im.height - 10):
            if st_y + 6 + sc.height + im.height + 10 <= st_y + st_h:
                sc_y = st_y + 6
            else:
                can_inset = False
        canvas.alpha_composite(sc, (sc_x, sc_y))
        if can_inset:
            ix = st_x + st_w - im.width - 6
            iy = st_y + st_h - im.height - 6
            draw.rectangle([ix - 2, iy - 2, ix + im.width + 1, iy + im.height + 1], fill=(28, 32, 42, 255), outline=(104, 120, 152, 255))
            canvas.alpha_composite(im, (ix, iy))

        draw.text((cx + 10, cy + 7), f"{sp.stem} ({im.width}×{im.height} · {scale}×)", fill=(224, 232, 246, 255), font=f_card)

    # Swatch bar: hue-grouped dominant colors used in these anchors
    sw_y = y0 + grid_h + 16
    draw.rounded_rectangle([18, sw_y, W - 18, sw_y + swatch_h], radius=8, fill=(31, 36, 48, 255), outline=(62, 72, 94, 255))
    draw.text(
        (28, sw_y + 8),
        "CHIPSET COLOR ATMOSPHERE — HUE-GROUPED ANCHOR SWATCHES (FULL EXPRESSIVE RANGE, NO #000000)",
        fill=(138, 198, 255, 255),
        font=f_card,
    )

    ramp_order = ("ink", "neutral", "red", "amber", "gold", "green", "cyan", "blue", "purple", "magenta")
    ordered_swatches: list[RGB] = []
    # Pick up to 48 representative colors distributed across active hue buckets
    active_buckets = [b for b in ramp_order if buckets.get(b)]
    if active_buckets:
        quota = max(2, 48 // len(active_buckets))
        for b in active_buckets:
            cols_b = buckets[b]
            if len(cols_b) <= quota:
                ordered_swatches.extend(cols_b)
            else:
                for k in range(quota):
                    idx_pick = int(round(k * (len(cols_b) - 1) / max(1, quota - 1)))
                    c = cols_b[idx_pick]
                    if c not in ordered_swatches:
                        ordered_swatches.append(c)
    ordered_swatches = ordered_swatches[:48]

    if ordered_swatches:
        bar_x0 = 28
        bar_w = W - 56
        tile_w = max(10, bar_w // len(ordered_swatches))
        for i, rgb in enumerate(ordered_swatches):
            sx = bar_x0 + i * tile_w
            draw.rectangle([sx, sw_y + 30, sx + tile_w - 2, sw_y + 62], fill=(rgb[0], rgb[1], rgb[2], 255), outline=(22, 26, 35, 255))
        bucket_summary = " · ".join(f"{b}({len(buckets[b])})" for b in active_buckets)
        draw.text((28, sw_y + 69), f"Active hue families: {bucket_summary}", fill=(168, 180, 202, 255), font=f_tiny)

    # Footer
    draw.rectangle([0, H - footer_h, W, H], fill=(28, 33, 45, 255))
    draw.line([(0, H - footer_h), (W, H - footer_h)], fill=(54, 64, 86, 255))
    pal_label = resolved_palette.name if resolved_palette else "free-palette (Phase 0)"
    draw.text(
        (18, H - 20),
        f"Chipset: {chipset_id} · Palette: {pal_label} · Non-building objects ONLY (buildings -> building-gen)",
        fill=(146, 162, 192, 255),
        font=f_tiny,
    )

    sheet_path = odir / "style-sheet.png"
    canvas.save(sheet_path)

    # Write chipset.json metadata
    anchors_meta = []
    for p in stored_anchors:
        with Image.open(p) as im_m:
            aw, ah = im_m.size
        anchors_meta.append(
            {
                "id": p.stem,
                "file": str(p.relative_to(odir)) if p.is_relative_to(odir) else str(p),
                "width": aw,
                "height": ah,
                "pixelSha256": pixel_sha256(p),
            }
        )
    meta = {
        "schema": "oprn-object-gen-chipset/1",
        "chipset": chipset_id,
        "title": heading,
        "nonBuildingOnly": True,
        "styleSheet": sheet_path.name,
        "palette": str(resolved_palette.relative_to(odir)) if (resolved_palette and resolved_palette.is_relative_to(odir)) else (str(resolved_palette) if resolved_palette else None),
        "uniqueAnchorColors": len(counts),
        "anchors": anchors_meta,
    }
    meta_path = odir / "chipset.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    result = {"sheet": sheet_path, "meta": meta_path}
    if resolved_palette is not None:
        result["palette"] = resolved_palette
    return result
