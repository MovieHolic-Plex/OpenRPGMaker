#!/usr/bin/env python3
"""Apply Beodeul Ground v1 (ogv2-ground-v1) to bundled Beodeul sheets via exact solid() mask swap.

Idempotent:
- Stores original 16x16 reference tiles (#737, #3221, #1509, #23175) and original sheet masks on first run
  or computes from original references in `tiledata/beodeul-city/ogv2-ground-v1/orig-refs.json`.
- Replaces `ground` (#737), `road` (#3221), `plaza` (#1509), `track` (#23175) across
  `tex_beodeul_city`, `tex_beodeul_nature`, and `tex_beodeul_ground` while preserving 100% of building,
  roof, tree, prop, water, and character pixels.
- Also updates baked shadow-ground / shadow-road pixels (`floor(orig_ref * K)`) and softens the cold-grey
  2px road curbs in `tex_beodeul_city` to warm Roman limestone so street curbs match the new road body.
- Verifies that `solid((sheet == new_ref).all(-1))` preserves the exact `ground_targets` & `paved_targets`
  invariants required by `scripts/content/beodeul-looks/bake.py` and `rtp_check.py`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))
from rtp_check import require_credit  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "beodeul-city" / "ogv2-ground-v1"
PIECES_DIR = BATCH_DIR / "pieces"
ORIG_REFS_JSON = BATCH_DIR / "orig-refs.json"

SOURCES = {
    "tex_beodeul_city": (ROOT / "public/assets/beodeul-city/beodeul-city-chipset.png", 128),
    "tex_beodeul_nature": (ROOT / "public/assets/beodeul-nature/chipset.png", 16),
    "tex_beodeul_ground": (ROOT / "public/assets/beodeul-ground/chipset.png", 8),
}
GROUND_ATLAS_4X = ROOT / "public/assets/beodeul-ground/atlas.png"

REF_TILES = {"ground": 737, "road": 3221, "plaza": 1509, "track": 23175}
NEW_PIECE_FOR = {
    "ground": "bd-g-meadow-base.png",
    "road": "bd-g-paving-roman.png",
    "plaza": "bd-g-plaza-ashlar.png",
    "track": "bd-g-track-earth.png",
}
T = 16
SHADOW_K_OLD = np.array([0.52, 0.58, 0.74])
SHADOW_K_NEW = np.array([0.58, 0.62, 0.72])


def load_tiles(path: Path, cols: int) -> tuple[np.ndarray, tuple[int, int]]:
    arr = np.array(Image.open(path).convert("RGBA"))
    rows = arr.shape[0] // T
    assert arr.shape[1] == cols * T, (path, arr.shape)
    tiles = arr[: rows * T].reshape(rows, T, cols, T, 4).swapaxes(1, 2).reshape(-1, T, T, 4).copy()
    return tiles, (rows, cols)


def save_tiles(tiles: np.ndarray, shape_rc: tuple[int, int], path: Path) -> None:
    rows, cols = shape_rc
    arr = tiles.reshape(rows, cols, T, T, 4).swapaxes(1, 2).reshape(rows * T, cols * T, 4)
    Image.fromarray(arr, "RGBA").save(path, optimize=True)


def solid(eq: np.ndarray) -> np.ndarray:
    """Exact same contiguous pixel-run detector as scripts/content/beodeul-looks/bake.py."""
    keep = np.zeros_like(eq)
    b = eq[:, :-1, :-1] & eq[:, 1:, :-1] & eq[:, :-1, 1:] & eq[:, 1:, 1:]
    keep[:, :-1, :-1] |= b
    keep[:, 1:, :-1] |= b
    keep[:, :-1, 1:] |= b
    keep[:, 1:, 1:] |= b
    for axis in (1, 2):
        e = eq if axis == 2 else eq.swapaxes(1, 2)
        run = e[:, :, :-3] & e[:, :, 1:-2] & e[:, :, 2:-1] & e[:, :, 3:]
        k = np.zeros_like(e)
        for d in range(4):
            k[:, :, d : d + run.shape[2]] |= run
        keep |= k if axis == 2 else k.swapaxes(1, 2)
    keep &= eq
    keep[keep.sum((1, 2)) < 4] = False
    return keep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    sheets = {}
    shapes = {}
    for key, (path, cols) in SOURCES.items():
        sheets[key], shapes[key] = load_tiles(path, cols)

    new_refs = {
        part: np.array(Image.open(PIECES_DIR / fname).convert("RGBA"))
        for part, fname in NEW_PIECE_FOR.items()
    }
    for part, arr in new_refs.items():
        assert arr.shape == (T, T, 4) and (arr[:, :, 3] == 255).all(), part

    if ORIG_REFS_JSON.exists():
        saved = json.loads(ORIG_REFS_JSON.read_text(encoding="utf-8"))
        orig_refs = {k: np.array(v, dtype=np.uint8) for k, v in saved["refs"].items()}
    else:
        orig_refs = {part: sheets["tex_beodeul_city"][tid].copy() for part, tid in REF_TILES.items()}
        if not args.dry:
            ORIG_REFS_JSON.write_text(
                json.dumps(
                    {
                        "note": "Original beodeul_city 16x16 ground/road/plaza/track reference cells before ogv2-ground-v1.",
                        "refs": {k: v.tolist() for k, v in orig_refs.items()},
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )

    # Detect masks against EITHER orig_refs (first run) OR already-applied new_refs (idempotent re-run)
    masks = {}
    for key, tl in sheets.items():
        masks[key] = {}
        for part in REF_TILES:
            m_orig = solid((tl == orig_refs[part][None]).all(-1))
            m_curr = solid((tl == new_refs[part][None]).all(-1))
            masks[key][part] = m_orig | m_curr

    # Also detect baked city6 shadow masks on tex_beodeul_city (floor(orig_ref * SHADOW_K_OLD))
    city_tl = sheets["tex_beodeul_city"]
    sh_masks = {}
    for part in ("ground", "road", "plaza"):
        sh_old = np.floor(orig_refs[part][:, :, :3].astype(float) * SHADOW_K_OLD).astype(np.uint8)
        sh_new_rgb = np.floor(new_refs[part][:, :, :3].astype(float) * SHADOW_K_NEW).astype(np.uint8)
        sh_new = np.dstack([sh_new_rgb, np.full((T, T), 255, dtype=np.uint8)])
        eq_sh = ((city_tl[:, :, :, :3] == sh_old[None]).all(-1) | (city_tl[:, :, :, :3] == sh_new_rgb[None]).all(-1)) & (
            city_tl[:, :, :, 3] == 255
        )
        sh_masks[part] = (solid(eq_sh), sh_new)

    # Apply replacements
    out_sheets = {k: v.copy() for k, v in sheets.items()}
    for key, tl in out_sheets.items():
        for part in REF_TILES:
            m = masks[key][part]
            tl[m] = np.broadcast_to(new_refs[part][None], tl.shape)[m]

    # Apply shadow replacements + warm curb softening on tex_beodeul_city
    city_out = out_sheets["tex_beodeul_city"]
    for part, (sm, sh_new) in sh_masks.items():
        # Never overwrite unshaded primary masks
        sm_clean = sm & ~masks["tex_beodeul_city"][part]
        city_out[sm_clean] = np.broadcast_to(sh_new[None], city_out.shape)[sm_clean]

    # Warm-soften glaring cold-grey 2px curbs ONLY inside the explicit road-adjacent curb footprint
    def near4(mask2d: np.ndarray) -> np.ndarray:
        p = np.pad(mask2d, 1)
        return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]

    def near_curb(mask2d: np.ndarray) -> np.ndarray:
        n1 = near4(mask2d)
        return n1 | near4(n1)

    ts_data = json.loads((ROOT / "src/assets/beodeulCityTileset.json").read_text(encoding="utf-8"))
    road_group = next(g for g in ts_data["autotileGroups"] if g["id"] == "beodeul_road_autotile")
    road_auto_tids = {t for k, t in road_group["variantMap"].items() if k.isdigit() and int(k) < 16 and t < 35200}
    has_road_any = masks["tex_beodeul_city"]["road"].any((1, 2)) | sh_masks["road"][0].any((1, 2))
    for tid in road_auto_tids:
        if tid < len(has_road_any):
            has_road_any[tid] = True

    all_body_city = (
        masks["tex_beodeul_city"]["road"]
        | masks["tex_beodeul_city"]["ground"]
        | masks["tex_beodeul_city"]["plaza"]
        | masks["tex_beodeul_city"]["track"]
    )
    all_shadow_city = sh_masks["ground"][0] | sh_masks["road"][0] | sh_masks["plaza"][0]
    curb_footprint = np.zeros_like(all_body_city)

    curb_tiles = np.nonzero(has_road_any)[0]
    curb_softened = 0
    for tid in curb_tiles:
        c = city_out[tid]
        road_here = masks["tex_beodeul_city"]["road"][tid] | sh_masks["road"][0][tid]
        # Explicit curb footprint: within 2px 4-connected distance of road pixels (or border-only road autotile cell),
        # strictly excluding all ground/road/plaza/track/shadow masks, and matching neutral stone curb luminance/chroma.
        adj_zone = near_curb(road_here) if road_here.any() else np.ones((T, T), dtype=bool)
        not_body_or_shadow = ~(all_body_city[tid] | all_shadow_city[tid])
        rgb = c[:, :, :3].astype(int)
        lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
        neutral = (np.abs(rgb[:, :, 0] - rgb[:, :, 1]) <= 12) & (np.abs(rgb[:, :, 1] - rgb[:, :, 2]) <= 18) & (c[:, :, 3] == 255)
        hi_curb = adj_zone & not_body_or_shadow & neutral & (lum >= 165)
        mid_curb = adj_zone & not_body_or_shadow & neutral & (lum >= 135) & (lum < 165)
        curb_footprint[tid] = hi_curb | mid_curb
        if hi_curb.any():
            c[hi_curb] = np.array([181, 172, 154, 255], dtype=np.uint8)  # warm limestone curb top (disjoint from plaza_ashlar)
            curb_softened += int(hi_curb.sum())
        if mid_curb.any():
            c[mid_curb] = np.array([155, 146, 130, 255], dtype=np.uint8)  # warm curb bevel (disjoint from plaza_ashlar)
            curb_softened += int(mid_curb.sum())

    # INVARIANT CHECK 1: Re-detecting solid((out == new_refs[part]).all(-1)) MUST match masks[key][part] 100%!
    for key, tl in out_sheets.items():
        for part in REF_TILES:
            re_m = solid((tl == new_refs[part][None]).all(-1))
            diff_tiles = np.nonzero((re_m != masks[key][part]).any((1, 2)))[0]
            assert len(diff_tiles) == 0, f"Mask drift on {key}/{part} at tiles {diff_tiles[:10]}"

    # INVARIANT CHECK 2: Pixel-level preservation across ALL tiles (including road-bearing tiles outside curb_footprint)!
    allowed_city_change = all_body_city | all_shadow_city | curb_footprint
    changed_city = (out_sheets["tex_beodeul_city"] != sheets["tex_beodeul_city"]).any(-1)
    illegal_px = changed_city & ~allowed_city_change
    assert not illegal_px.any(), f"Unexpected pixel mutation outside allowed masks on tiles: {np.nonzero(illegal_px.any((1, 2)))[0][:10]}"

    summary = {
        key: {part: int(masks[key][part].any((1, 2)).sum()) for part in REF_TILES}
        for key in SOURCES
    }
    summary["curb_pixels_warmed"] = curb_softened
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.dry:
        print("DRY RUN OK — invariants verified, no files written.")
        return

    target_paths = [path for path, _cols in SOURCES.values()] + [GROUND_ATLAS_4X]
    originals = {p: (p.read_bytes() if p.exists() else None) for p in target_paths}
    try:
        for key, (path, _cols) in SOURCES.items():
            save_tiles(out_sheets[key], shapes[key], path)

        # Refresh 4x preview atlas for beodeul-ground
        g_im = Image.open(SOURCES["tex_beodeul_ground"][0]).convert("RGBA")
        g_im.resize((g_im.width * 4, g_im.height * 4), Image.Resampling.NEAREST).save(GROUND_ATLAS_4X)

        # RTP attribution check on modified bundled sheets
        require_credit(SOURCES["tex_beodeul_city"][0])
        require_credit(SOURCES["tex_beodeul_ground"][0])
    except Exception:
        for p, raw_bytes in originals.items():
            if raw_bytes is not None:
                p.write_bytes(raw_bytes)
        raise
    print("Applied ogv2-ground-v1 to tex_beodeul_city, tex_beodeul_nature, and tex_beodeul_ground.")


if __name__ == "__main__":
    main()
