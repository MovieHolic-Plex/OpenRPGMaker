#!/usr/bin/env python3
"""
Bake all verified N-frame strips from tiledata/ambient-anim/w1..w8 into their respective
bundled tileset PNG tails + *Sheet.json + *Tileset.json using non-contiguous tailTile strips!
Also mirrors monster_* animations onto emerald_monster_* automatically via palette/pixel transfer
if emerald_monster PNGs exist.

Idempotent: stores original pre-bake sheet tile counts in tiledata/ambient-anim/bake_baseline.json
so re-running cleanly replaces previously appended ambient-anim tail slots without growing forever.
"""
import json, math, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "tiledata/ambient-anim"

# Import SHEETS & strip validator
sys.path.insert(0, str(ROOT / "scripts/content/ambient-anim"))
from prepare_workpacks import SHEETS
from verify_strips import normalized_rgba_bytes, resolve_path, validate_strip_item

EMERALD_MIRROR = {
    "monster_climate": "public/assets/emerald-monster/tiles/climate.png",
    "monster_coast": "public/assets/emerald-monster/tiles/coast.png",
    "monster_dungeon": "public/assets/emerald-monster/tiles/dungeon.png",
    "monster_gyms": "public/assets/emerald-monster/tiles/gyms.png",
    "monster_overworld": "public/assets/emerald-monster/tiles/overworld.png",
    "monster_rooms": "public/assets/emerald-monster/tiles/rooms.png",
    "monster_wild": "public/assets/emerald-monster/tiles/wild.png",
}

def remap_tile_for_emerald(base_m: Image.Image, base_e: Image.Image, frame_m: Image.Image) -> Image.Image:
    """Transfer palette from monster-kit tile to emerald-monster tile using per-pixel exact correspondence."""
    bm = base_m.load()
    be = base_e.load()
    fm = frame_m.load()
    w, h = frame_m.size
    # Build majority RGB mapping from base_m -> base_e
    votes = {}
    for y in range(h):
        for x in range(w):
            rm, gm, bm_c, am = bm[x, y]
            re_, ge, be_c, ae = be[x, y]
            if am > 0 and ae > 0:
                k = (rm, gm, bm_c)
                v = (re_, ge, be_c)
                d = votes.setdefault(k, {})
                d[v] = d.get(v, 0) + 1
    rgb_map = {k: max(vs.items(), key=lambda kv: kv[1])[0] for k, vs in votes.items()}
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = fm[x, y]
            if a == 0:
                continue
            if (r, g, b) == bm[x, y][:3] and be[x, y][3] > 0:
                op[x, y] = be[x, y]
            elif (r, g, b) in rgb_map:
                nr, ng, nb = rgb_map[(r, g, b)]
                op[x, y] = (nr, ng, nb, a)
            else:
                op[x, y] = (r, g, b, a)
    return out

def expand_array(arr, new_len, default_fn):
    out = list(arr[:new_len])
    while len(out) < new_len:
        out.append(default_fn())
    return out

def main():
    baseline_path = BASE / "bake_baseline.json"
    baseline = json.load(open(baseline_path)) if baseline_path.exists() else {}

    # Gather ALL expected manifest items grouped by sheet so incomplete sheets are rejected cleanly.
    by_sheet = {}
    total_baked_props = 0
    for wdir in sorted(BASE.glob("w*")):
        am = wdir / "all_manifest.json"
        if not am.exists():
            continue
        items = json.load(open(am, encoding="utf-8"))["items"]
        for it in items:
            by_sheet.setdefault(it["sheet"], []).append(it)

    baked_stats = {}
    skipped_sheets = {}

    for sid, items in sorted(by_sheet.items()):
        # Verify every required strip for this sheet is present and passes full verify_strips checks
        # before modifying the sheet's PNG/JSON so partial regenerations never wipe sibling animations.
        sheet_errors = []
        for it in items:
            ok, reason = validate_strip_item(it, ROOT, write_gif=False)
            if not ok:
                sheet_errors.append((it["slug"], reason))
        if sheet_errors:
            skipped_sheets[sid] = sheet_errors
            print(f"SKIP SHEET {sid}: {len(sheet_errors)}/{len(items)} strips missing or failed verification (leaving sheet unchanged):")
            for slug, reason in sheet_errors[:5]:
                print(f"  - {slug}: {reason}")
            continue

        jpath, spath, ppath = SHEETS[sid]
        full_j = ROOT / jpath
        full_p = ROOT / ppath
        ts = json.load(open(full_j, encoding="utf-8"))
        img = Image.open(full_p).convert("RGBA")
        tsize = ts.get("tileSize", 16)
        tpr = ts.get("tilesPerRow") or (img.width // tsize)

        # Record baseline pre-bake count & strip count once
        if sid not in baseline:
            baseline[sid] = {
                "count": ts["count"],
                "stripCount": len(ts.get("animationStrips") or []),
            }
        base_count = baseline[sid]["count"]
        base_strip_count = baseline[sid]["stripCount"]

        # Trim back to baseline cleanly so baking is 100% idempotent
        existing_strips = list((ts.get("animationStrips") or [])[:base_strip_count])
        already_animated = set()
        for st in existing_strips:
            already_animated.add(st["baseTile"])

        # Collect new tail tiles & strips
        tail_tiles_imgs = []  # list of (16x16 Image)
        tail_source_tids = []  # parallel list of base tid for emerald palette transfer
        new_strips = []
        baked_here = 0

        for it in items:
            orig = Image.open(resolve_path(it["origPng"], ROOT)).convert("RGBA")
            strip = Image.open(resolve_path(it["stripPng"], ROOT)).convert("RGBA")
            W, H = orig.size
            N = it["frames"]
            fps = it["fps"]
            if strip.size != (W * N, H):
                print(f"SKIP {it['slug']}: bad size {strip.size}")
                continue
            if strip.crop((0, 0, W, H)).tobytes() != orig.tobytes():
                print(f"SKIP {it['slug']}: frame 0 mismatch")
                continue

            w, h = it["w"], it["h"]
            tiles = it["tiles"]
            prop_changed_tiles = 0

            for idx, tid in enumerate(tiles):
                if tid <= 0 or tid >= base_count or tid in already_animated:
                    continue
                tx, ty = (idx % w) * tsize, (idx // w) * tsize
                t0 = strip.crop((tx, ty, tx + tsize, ty + tsize))
                t0_bytes = normalized_rgba_bytes(t0)
                frame_crops = []
                differs = False
                for fi in range(1, N):
                    tf = strip.crop((fi * W + tx, ty, fi * W + tx + tsize, ty + tsize))
                    if normalized_rgba_bytes(tf) != t0_bytes:
                        differs = True
                    frame_crops.append(tf)
                if not differs:
                    continue

                tail_start = base_count + len(tail_tiles_imgs)
                tail_tiles_imgs.extend(frame_crops)
                tail_source_tids.extend([tid] * len(frame_crops))
                new_strips.append({
                    "baseTile": tid,
                    "tailTile": tail_start,
                    "frames": N,
                    "fps": fps,
                })
                already_animated.add(tid)
                prop_changed_tiles += 1

            if prop_changed_tiles > 0:
                baked_here += 1
                total_baked_props += 1

        if not new_strips:
            print(f"{sid}: 0 new strips")
            continue

        new_count = base_count + len(tail_tiles_imgs)
        if sid in EMERALD_MIRROR:
            new_count = math.ceil(new_count / tpr) * tpr
        new_rows = math.ceil(new_count / tpr)
        new_h = new_rows * tsize
        old_rows = math.ceil(base_count / tpr)
        out_img = Image.new("RGBA", (tpr * tsize, new_h), (0, 0, 0, 0))
        # Copy original baseline region
        crop_h = min(img.height, old_rows * tsize)
        out_img.paste(img.crop((0, 0, tpr * tsize, crop_h)), (0, 0))
        # Clear any slots >= base_count in the last baseline row before pasting new tail
        for slot in range(base_count, old_rows * tpr):
            dx, dy = (slot % tpr) * tsize, (slot // tpr) * tsize
            out_img.paste((0, 0, 0, 0), (dx, dy, dx + tsize, dy + tsize))
        # Paste tail tiles
        for i, tile_im in enumerate(tail_tiles_imgs):
            slot = base_count + i
            dx, dy = (slot % tpr) * tsize, (slot // tpr) * tsize
            out_img.paste(tile_im, (dx, dy))
        out_img.save(full_p)

        # Mirror monster_* tail onto emerald_monster_* PNG & indices
        if sid in EMERALD_MIRROR:
            em_png_path = ROOT / EMERALD_MIRROR[sid]
            if em_png_path.exists():
                em_img = Image.open(em_png_path).convert("RGBA")
                em_out = Image.new("RGBA", (tpr * tsize, new_h), (0, 0, 0, 0))
                em_crop_h = min(em_img.height, old_rows * tsize)
                em_out.paste(em_img.crop((0, 0, tpr * tsize, em_crop_h)), (0, 0))
                for slot in range(base_count, old_rows * tpr):
                    dx, dy = (slot % tpr) * tsize, (slot // tpr) * tsize
                    em_out.paste((0, 0, 0, 0), (dx, dy, dx + tsize, dy + tsize))
                for i, tile_im in enumerate(tail_tiles_imgs):
                    src_tid = tail_source_tids[i]
                    sx, sy = (src_tid % tpr) * tsize, (src_tid // tpr) * tsize
                    base_m = img.crop((sx, sy, sx + tsize, sy + tsize))
                    base_e = em_img.crop((sx, sy, sx + tsize, sy + tsize))
                    remapped = remap_tile_for_emerald(base_m, base_e, tile_im)
                    slot = base_count + i
                    dx, dy = (slot % tpr) * tsize, (slot // tpr) * tsize
                    em_out.paste(remapped, (dx, dy))
                em_out.save(em_png_path)
            # Update monsterKit/index.json and emeraldMonsterKitIndex.json
            for idx_rel, match_id in [
                ("src/assets/monsterKit/index.json", sid),
                ("src/assets/emeraldMonsterKitIndex.json", f"emerald_{sid}"),
            ]:
                idx_p = ROOT / idx_rel
                if idx_p.exists():
                    arr = json.load(open(idx_p, encoding="utf-8"))
                    for entry in arr:
                        if entry.get("id") == match_id:
                            entry["count"] = new_count
                    idx_p.write_text(json.dumps(arr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        # Update Tileset JSON arrays cleanly
        ts["count"] = new_count
        if "passability" in ts and isinstance(ts["passability"], list):
            ts["passability"] = expand_array(ts["passability"][:base_count], new_count, lambda: {"up": True, "down": True, "left": True, "right": True})
        if "priority" in ts and isinstance(ts["priority"], list):
            ts["priority"] = expand_array(ts["priority"][:base_count], new_count, lambda: "upper")
        if "terrain" in ts and isinstance(ts["terrain"], list):
            ts["terrain"] = expand_array(ts["terrain"][:base_count], new_count, lambda: 0)
        if "tileMeta" in ts and isinstance(ts["tileMeta"], list):
            ts["tileMeta"] = expand_array(ts["tileMeta"][:base_count], new_count, lambda: {"label": "anim tail", "description": ""})
        ts["animationStrips"] = existing_strips + new_strips
        full_j.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        # Update *Sheet.json if present
        if spath:
            full_s = ROOT / spath
            if full_s.exists():
                sh = json.load(open(full_s, encoding="utf-8"))
                sh["count"] = new_count
                full_s.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        baked_stats[sid] = {
            "props": baked_here,
            "strips": len(new_strips),
            "tailTiles": len(tail_tiles_imgs),
            "count": f"{base_count}->{new_count}",
        }
        print(f"BAKED {sid}: {baked_here} props, +{len(new_strips)} strips, +{len(tail_tiles_imgs)} tail tiles ({base_count}->{new_count})")

    baseline_path.write_text(json.dumps(baseline, ensure_ascii=False, indent=2), encoding="utf-8")
    (BASE / "baked_stats.json").write_text(json.dumps({
        "totalProps": total_baked_props,
        "sheets": baked_stats,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nTOTAL BAKED PROPS: {total_baked_props}")

if __name__ == "__main__":
    main()
