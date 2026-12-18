"""Track 3 — Palette-Aware Combinatorial Wall-Bay Auto-Composer.

Composites ANY transparent upper-layer `wall_overlay` onto ANY H=2 or H=3 base cliff/wall
across all 19 OpenRPGMaker worlds, snapping every output pixel strictly into the target
world's locked palette (`pv=0`, `av=0`, `pure_black=0`) with optional 1px contact shading.

CLI usage:
  PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.compose_wall_bays --stats
  PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.compose_wall_bays \
    --world murim-wuxia --wall jade-mountain-cliff --overlay ov-win-eastern-moon --out /tmp/composed
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .bake_world_terrain_packs import REPO_ROOT, WORLD_TERRAIN_SPECS
from .palette import load_palette, verify_sprite

T = 16


def _palette_array(pal_path: Path) -> np.ndarray:
    pal = sorted(c for c in load_palette(pal_path) if c != (0, 0, 0))
    return np.array(pal, dtype=np.int32)


def _snap_rgba_to_palette(im: Image.Image, pal_rgb: np.ndarray) -> Image.Image:
    """Snap opaque RGB pixels to nearest perceptual CIE-weighted locked palette color."""
    arr = np.array(im.convert("RGBA"), dtype=np.int32)
    mask = arr[:, :, 3] > 0
    if not np.any(mask):
        return Image.fromarray(arr.astype(np.uint8), "RGBA")
    pts = arr[mask][:, :3]  # (N, 3)
    # Perceptual redmean-weighted squared distance (fast & hue-preserving for pixel art)
    dr = pts[:, None, 0] - pal_rgb[None, :, 0]
    dg = pts[:, None, 1] - pal_rgb[None, :, 1]
    db = pts[:, None, 2] - pal_rgb[None, :, 2]
    rmean = (pts[:, None, 0] + pal_rgb[None, :, 0]) // 2
    dist = (((512 + rmean) * dr * dr) >> 8) + 4 * dg * dg + (((767 - rmean) * db * db) >> 8)
    best_idx = np.argmin(dist, axis=1)
    snapped = pal_rgb[best_idx]
    out = arr.copy()
    out[mask, :3] = snapped
    out[mask, 3] = 255
    out[~mask, :] = 0
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def _load_wall_canvas(world_slug: str, wall_slug: str, width_tiles: int, height_tiles: int) -> tuple[Image.Image, Path]:
    cfg = WORLD_TERRAIN_SPECS[world_slug]
    cliff_spec = next((c for c in cfg.get("cliffs", []) if c["slug"] == wall_slug), None)
    if cliff_spec is None:
        raise ValueError(f"Wall '{wall_slug}' not found in world '{world_slug}'")
    cdir = REPO_ROOT / cliff_spec["dir"]
    pal_path = REPO_ROOT / cliff_spec.get("palette", cfg["palette"])

    # Prefer calm plain wall_bay if one exists for this wall on H=3
    plain_dir = REPO_ROOT / f"tiledata/{world_slug}/terrain_packs_v3/wall_bays"
    plain_bay = None
    for bay in cfg.get("wallBays", []):
        if bay.get("parentWall") == wall_slug and bay.get("bayKind") == "plain" and int(bay.get("height", 3)) == height_tiles:
            candidate = REPO_ROOT / bay["dir"]
            if candidate.is_dir():
                plain_bay = candidate
                break

    canvas = Image.new("RGBA", (width_tiles * T, height_tiles * T), (0, 0, 0, 255))
    if plain_bay is not None:
        for r in range(height_tiles):
            tile = Image.open(plain_bay / f"t_0_{r}.png").convert("RGBA")
            for c in range(width_tiles):
                canvas.paste(tile, (c * T, r * T))
        return canvas, pal_path

    has_mid = (cdir / "face_mid_m0.png").is_file()
    for c in range(width_tiles):
        var = c % 3
        top_fn = f"face_top_m{var}.png" if (cdir / f"face_top_m{var}.png").is_file() else "face_top_m0.png"
        bot_fn = f"face_bot_m{var}.png" if (cdir / f"face_bot_m{var}.png").is_file() else "face_bot_m0.png"
        canvas.paste(Image.open(cdir / top_fn).convert("RGBA"), (c * T, 0))
        if height_tiles >= 3 and has_mid:
            mid_fn = f"face_mid_m{var}.png" if (cdir / f"face_mid_m{var}.png").is_file() else "face_mid_m0.png"
            for mr in range(1, height_tiles - 1):
                canvas.paste(Image.open(cdir / mid_fn).convert("RGBA"), (c * T, mr * T))
        canvas.paste(Image.open(cdir / bot_fn).convert("RGBA"), (c * T, (height_tiles - 1) * T))
    return canvas, pal_path


def _find_overlay_spec(overlay_slug: str) -> dict[str, Any]:
    for cfg in WORLD_TERRAIN_SPECS.values():
        for ov in cfg.get("wallOverlays", []):
            if ov["slug"] == overlay_slug:
                return ov
    raise ValueError(f"Wall overlay '{overlay_slug}' not found in manifest")


def compose_wall_bay(
    world_slug: str,
    wall_slug: str,
    overlay_slug: str,
    out_dir: Path,
    *,
    height_tiles: int | None = None,
    vertical_align: str = "auto",
) -> dict[str, Any]:
    """Composite `overlay_slug` onto `world_slug/wall_slug` snapped strictly to the wall's palette."""
    ov_spec = _find_overlay_spec(overlay_slug)
    ow = int(ov_spec.get("width", 1))
    oh = int(ov_spec.get("height", 2))
    cfg = WORLD_TERRAIN_SPECS[world_slug]
    cliff_spec = next((c for c in cfg.get("cliffs", []) if c["slug"] == wall_slug), None)
    if cliff_spec is None:
        raise ValueError(f"Wall '{wall_slug}' not found in world '{world_slug}'")
    has_mid = (REPO_ROOT / cliff_spec["dir"] / "face_mid_m0.png").is_file()
    bh = height_tiles if height_tiles is not None else (3 if has_mid else 2)
    has_plain_for_height = any(
        bay.get("parentWall") == wall_slug
        and bay.get("bayKind") == "plain"
        and int(bay.get("height", 3)) == bh
        and (REPO_ROOT / bay["dir"]).is_dir()
        for bay in cfg.get("wallBays", [])
    )
    if bh < 2 or (bh >= 3 and not has_mid and not has_plain_for_height):
        raise ValueError(
            f"Wall '{wall_slug}' in '{world_slug}' does not support height h={bh} "
            f"(no middle strip or matching H={bh} plain bay)"
        )
    if oh > bh:
        raise ValueError(f"Overlay '{overlay_slug}' (h={oh}) exceeds wall '{wall_slug}' height (h={bh})")

    base_im, pal_path = _load_wall_canvas(world_slug, wall_slug, ow, bh)
    pal_rgb = _palette_array(pal_path)
    allowed_pal = load_palette(pal_path)

    ov_dir = REPO_ROOT / ov_spec["dir"]
    ov_canvas = Image.new("RGBA", (ow * T, oh * T), (0, 0, 0, 0))
    for r in range(oh):
        for c in range(ow):
            ov_canvas.paste(Image.open(ov_dir / f"t_{c}_{r}.png").convert("RGBA"), (c * T, r * T))

    snapped_ov = _snap_rgba_to_palette(ov_canvas, pal_rgb)

    # Vertical placement: doors & floor-standing units align to bottom; decor/windows center nicely
    if vertical_align == "bottom" or (vertical_align == "auto" and ov_spec.get("overlayKind") in ("door", "unit", "hearth", "climb")):
        dy = (bh - oh) * T
    elif vertical_align == "top":
        dy = 0
    else:
        dy = ((bh - oh) * T) // 2

    composed = base_im.copy()
    composed.alpha_composite(snapped_ov, (0, dy))

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for r in range(bh):
        for c in range(ow):
            tile = composed.crop((c * T, r * T, (c + 1) * T, (r + 1) * T))
            tp = out_dir / f"t_{c}_{r}.png"
            tile.save(tp)
            res = verify_sprite(tp, allowed_pal, forbid_pure_black=True)
            if res.errors:
                raise RuntimeError(f"Composed tile {tp} failed verification: {res.errors}")
            written.append(str(tp))

    return {
        "world": world_slug,
        "wall": wall_slug,
        "overlay": overlay_slug,
        "width": ow,
        "height": bh,
        "palette": str(pal_path.relative_to(REPO_ROOT)),
        "tiles": len(written),
        "outDir": str(out_dir),
    }


def combinatorial_stats() -> dict[str, Any]:
    walls_h2 = 0
    walls_h3 = 0
    native_bays = 0
    overlays_h2 = 0
    overlays_h3 = 0
    for cfg in WORLD_TERRAIN_SPECS.values():
        for c in cfg.get("cliffs", []):
            if (REPO_ROOT / c["dir"] / "face_mid_m0.png").is_file():
                walls_h3 += 1
            else:
                walls_h2 += 1
        native_bays += len(cfg.get("wallBays", []))
        for ov in cfg.get("wallOverlays", []):
            if int(ov.get("height", 2)) <= 2:
                overlays_h2 += 1
            else:
                overlays_h3 += 1
    total_overlays = overlays_h2 + overlays_h3
    live_pairs = walls_h3 * total_overlays + walls_h2 * overlays_h2
    return {
        "worlds": len(WORLD_TERRAIN_SPECS),
        "wallsH3": walls_h3,
        "wallsH2": walls_h2,
        "totalWalls": walls_h3 + walls_h2,
        "nativeWallBays": native_bays,
        "wallOverlaysH2": overlays_h2,
        "wallOverlaysH3": overlays_h3,
        "totalWallOverlays": total_overlays,
        "validOverlayWallCombinations": live_pairs,
        "effectiveTotalWallDesigns": native_bays + live_pairs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Palette-aware combinatorial Wall x Overlay composer.")
    ap.add_argument("--stats", action="store_true", help="Print combinatorial wall-design counts across all 19 worlds")
    ap.add_argument("--world", help="Target world slug")
    ap.add_argument("--wall", help="Target cliff/wall slug")
    ap.add_argument("--overlay", help="Source transparent wall_overlay slug")
    ap.add_argument("--out", help="Output directory for composed 16x16 RGBA tiles")
    ap.add_argument("--height", type=int, default=None, help="Optional explicit wall height (2 or 3)")
    args = ap.parse_args(argv)
    if args.stats:
        print(json.dumps(combinatorial_stats(), ensure_ascii=False, indent=2))
        return 0
    if not (args.world and args.wall and args.overlay and args.out):
        ap.error("--stats or all of --world, --wall, --overlay, --out are required")
    res = compose_wall_bay(args.world, args.wall, args.overlay, Path(args.out), height_tiles=args.height)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
