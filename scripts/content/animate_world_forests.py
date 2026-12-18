#!/usr/bin/env python3
"""Universal Multi-World 5-Archetype 4-Frame Pixel-Art Animation Generator for
OpenRPGMaker Worldview Forest Ecosystems (`tiledata/world-objects/<world_id>/<cat_slug>/`).

Supports all 18 `object-gen-v2` palette-locked worlds (`murim_wuxia`, `snow_north`, `farm_valley`,
`sengoku_edo`, `wild_frontier`, `hunter_gate`, `occult_zombie`, `wasteland_ruins`, etc.):
  1. `water`      — vertical waterfall/bamboo-spout cascade + horizontal stream/hotspring/pool ripple (5.5~6.5 fps)
  2. `fire`       — campfire, stone lantern, shrine candle, brazier, forge ember flicker (6.8~7.4 fps)
  3. `glow`       — mana crystal, aurora rune, talisman, bioluminescent/spore fungi & fireflies (2.4~3.2 fps)
  4. `micro_life` — orbiting 2x1px golden honeybees, spiderweb/icicle dew glints, spirit motes (4.2~4.8 fps)
  5. `breeze`     — asynchronous hold-weighted canopy rustle & willow/bamboo/plum/snow-bough sway (2.1~3.9 fps)

Invariants enforced on every generated frame:
  - Stationary trunks, roots, stones, ground shadows
  - Occupied 16x16 cell mask locked to Frame 0 (`fitsWhereBaseFits`)
  - Binary alpha (`av=0`), zero pure black (`#000000` = 0px), strict world palette lock (`pv=0`)

Usage:
  python3 scripts/content/animate_world_forests.py <world_id> [cat_code ...]
  python3 scripts/content/animate_world_forests.py --all-forests
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORLD_OBJ_ROOT = ROOT / "tiledata" / "world-objects"
T = 16

BREEZE_FPS_CHOICES = (2.1, 2.4, 2.7, 3.1, 3.5, 3.9)
WATER_FPS_CHOICES = (5.5, 6.0, 6.5)
GLOW_FPS_CHOICES = (2.4, 2.8, 3.2)
FIRE_FPS_CHOICES = (6.8, 7.4)
MICRO_FPS_CHOICES = (4.2, 4.8)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.lstrip("#").lower()
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def stable_hash(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "little")


def occupied_cell_mask(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    th, tw = h // T, w // T
    occ = np.zeros((th, tw), dtype=bool)
    for ry in range(th):
        for rx in range(tw):
            if arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max() > 0:
                occ[ry, rx] = True
    return occ


def enforce_cell_mask(arr: np.ndarray, occ: np.ndarray) -> None:
    th, tw = occ.shape
    for ry in range(th):
        for rx in range(tw):
            if not occ[ry, rx]:
                arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, :] = 0


def load_palette_context(pal_path: Path) -> dict:
    doc = json.loads(pal_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for k, vals in (doc.get("ramps") or {}).items():
        ramps[k] = [hex_to_rgb(c) for c in vals if hex_to_rgb(c) != (0, 0, 0)]
    allowed = {c for cols in ramps.values() for c in cols}
    for c in doc.get("colors") or []:
        rgb = hex_to_rgb(c)
        if rgb != (0, 0, 0):
            allowed.add(rgb)

    water_ramps = [ramps[k] for k in ("blue", "teal", "glass") if k in ramps]
    water_map: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
    for wr in water_ramps:
        for idx, col in enumerate(wr):
            water_map.setdefault(col, (wr, idx))

    fire_ramps = [ramps[k] for k in ("orange", "yellow", "red", "aka") if k in ramps]
    fire_bright_map: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
    for fr in fire_ramps:
        for idx in range(max(2, len(fr) // 2), len(fr)):
            fire_bright_map.setdefault(fr[idx], (fr, idx))

    glow_ramps = [ramps[k] for k in ("teal", "blue", "pink", "yellow", "green", "orange") if k in ramps]
    glow_map: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
    for gr in glow_ramps:
        for idx in range(max(1, len(gr) // 3), len(gr)):
            glow_map.setdefault(gr[idx], (gr, idx))

    foliage_names = (
        "foliage", "green", "moss", "midori", "lawn",
        "teal", "pink", "maple", "yellow", "orange", "red", "aka",
        "coolwhite", "white",
    )
    foliage_map: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
    for fn in foliage_names:
        if fn in ramps:
            rmp = ramps[fn]
            for idx, col in enumerate(rmp):
                foliage_map.setdefault(col, (rmp, idx))

    cloth_names = ("blue", "navy", "cream", "kinari")
    cloth_map = dict(foliage_map)
    for cn in cloth_names:
        if cn in ramps:
            rmp = ramps[cn]
            for idx, col in enumerate(rmp):
                cloth_map.setdefault(col, (rmp, idx))

    return {
        "ramps": ramps,
        "allowed": allowed,
        "water_map": water_map,
        "fire_bright_map": fire_bright_map,
        "glow_map": glow_map,
        "foliage_map": foliage_map,
        "cloth_map": cloth_map,
    }


def classify_world_item(iid: str, decal: bool) -> list[str]:
    base_id = iid[:-3] if iid.endswith(("-v2", "-v3")) else iid
    low = base_id.lower()
    modes: list[str] = []

    if any(tok in low for tok in (
        "water", "waterfall", "cascade", "brook", "stream", "spring", "pool", "pond",
        "puddle", "hotspring", "onsen", "fountain", "well", "shishiodoshi", "bamboo-spout",
        "oasis", "marsh", "lotus", "sludge", "geyser", "ford",
        "sampan", "skiff", "dinghy", "rowboat", "buoy", "trough", "tidepool", "tsukubai", "canal",
    )):
        modes.append("water")

    if any(tok in low for tok in (
        "campfire", "bonfire", "fire", "flame", "lantern", "torch", "brazier", "candle",
        "hearth", "kiln", "forge", "kettle", "incense", "altar-flame", "burn",
        "oven", "censer", "chochin",
    )) and "cold" not in low and "scorched" not in low:
        modes.append("fire")

    if any(tok in low for tok in (
        "glow", "mana", "rift", "prism", "crystal", "rune", "aurora", "spirit", "fairy",
        "spore", "rad-", "mutant", "blood-shroom", "talisman", "moonlight", "firefly", "wisp",
        "neon",
    )):
        modes.append("glow")

    if any(tok in low for tok in (
        "apiary", "beehive", "hive", "honey", "spiderweb", "cocoon", "icicle", "dew", "butterfly",
        "-bee-", "bee-",
    )):
        modes.append("micro_life")

    dead_bare = any(tok in low for tok in ("deadwood", "crow-snag", "redgate-snag", "bone-snag", "skeleton"))
    if not decal and not dead_bare:
        if any(tok in low for tok in (
            "-tree-", "-grove-", "-elder-", "-arch-", "-copse-", "-thicket-", "-windbreak-",
            "-bush-", "-shrub-", "-fern-", "-bramble-", "bamboo", "reed", "orchid", "sunflower",
            "flower-clump", "azalea", "hydrangea", "camellia", "forsythia", "plum", "sakura",
            "banner", "-flag-", "nobori", "pennant", "noren", "clothesline", "laundry", "awning",
            "wind-pump", "windpump", "windmill", "flowerbox", "bonsai",
            "persimmon-rack", "net-rack", "drying-rack",
        )):
            modes.append("breeze")

    return modes


def pick_fps(iid: str, modes: list[str]) -> float:
    h = stable_hash(iid)
    if "fire" in modes and modes[0] == "fire":
        return FIRE_FPS_CHOICES[h % len(FIRE_FPS_CHOICES)]
    if "water" in modes and modes[0] == "water":
        return WATER_FPS_CHOICES[h % len(WATER_FPS_CHOICES)]
    if "micro_life" in modes and "breeze" not in modes:
        return MICRO_FPS_CHOICES[h % len(MICRO_FPS_CHOICES)]
    if "glow" in modes and "breeze" not in modes:
        return GLOW_FPS_CHOICES[h % len(GLOW_FPS_CHOICES)]
    return BREEZE_FPS_CHOICES[h % len(BREEZE_FPS_CHOICES)]


def apply_water_pass(base: np.ndarray, out: np.ndarray, frame: int, seed: int, ctx: dict) -> None:
    h, w, _ = base.shape
    wmap = ctx["water_map"]
    is_w = np.zeros((h, w), dtype=bool)
    cell_info: dict[tuple[int, int], tuple[list[tuple[int, int, int]], int]] = {}
    for y in range(h):
        for x in range(w):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                hit = wmap.get(rgb)
                if hit is not None:
                    is_w[y, x] = True
                    cell_info[(x, y)] = hit
    if not is_w.any():
        return

    vert_fall = np.zeros((h, w), dtype=bool)
    for x in range(w):
        y = 0
        while y < h:
            if not is_w[y, x]:
                y += 1
                continue
            y0 = y
            while y < h and is_w[y, x]:
                y += 1
            if (y - y0) >= 6:
                mid_y = (y0 + y) // 2
                hx0, hx1 = x, x
                while hx0 > 0 and is_w[mid_y, hx0 - 1]:
                    hx0 -= 1
                while hx1 + 1 < w and is_w[mid_y, hx1 + 1]:
                    hx1 += 1
                if (y - y0) >= (hx1 - hx0 + 1) * 0.65:
                    vert_fall[y0:y, x] = True

    wave_offsets = (0, 1, 0, -1)
    for (x, y), (rmp, idx) in cell_info.items():
        if idx == 0:
            continue
        if vert_fall[y, x]:
            band = (y - frame * 2 + (x // 2)) % 4
            delta = 1 if band == 0 else (-1 if band == 2 else 0)
            new_idx = max(1, min(len(rmp) - 1, idx + delta))
        else:
            phase = ((x // 3) + y * 2 - frame + (seed & 3)) % 4
            delta = wave_offsets[phase]
            if idx <= 2 and delta < 0:
                delta = 0
            new_idx = max(1, min(len(rmp) - 1, idx + delta))
        out[y, x, :3] = rmp[new_idx]


def apply_fire_pass(base: np.ndarray, out: np.ndarray, frame: int, ctx: dict) -> None:
    h, w, _ = base.shape
    fmap = ctx["fire_bright_map"]
    flame_pts: list[tuple[int, int, list[tuple[int, int, int]], int]] = []
    for y in range(h):
        for x in range(w):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                hit = fmap.get(rgb)
                if hit is not None:
                    flame_pts.append((x, y, hit[0], hit[1]))
    if not flame_pts:
        return

    shift_dx = (-1, 0, 1)[frame - 1]
    pulse_dt = (1, -1, 1)[frame - 1]
    pt_set = {(x, y) for x, y, _, _ in flame_pts}
    for x, y, rmp, idx in flame_pts:
        local_dt = pulse_dt if ((x + y + frame) % 2 == 0) else -pulse_dt
        n_idx = max(2, min(len(rmp) - 1, idx + local_dt))
        out[y, x, :3] = rmp[n_idx]
        if (x, y - 1) not in pt_set and idx >= len(rmp) - 2:
            nx = x + shift_dx
            ny = y - (1 if frame == 2 else 0)
            if 0 <= nx < w and 0 <= ny < h and base[ny, nx, 3] == 0:
                out[ny, nx] = (*rmp[max(2, idx - 1)], 255)


def apply_glow_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str, ctx: dict) -> None:
    h, w, _ = base.shape
    gmap = ctx["glow_map"]
    for y in range(h):
        for x in range(w):
            if base[y, x, 3] != 255:
                continue
            rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
            hit = gmap.get(rgb)
            if hit is not None:
                rmp, gidx = hit
                # Only pulse vivid upper-half ramp pixels so dark shadows stay anchored
                if gidx < len(rmp) // 2:
                    continue
                if frame == 2:
                    n_idx = min(len(rmp) - 1, gidx + 1)
                elif frame == 1:
                    n_idx = min(len(rmp) - 1, gidx + (1 if ((x // 2 + y // 2) % 2 == 0) else 0))
                else:
                    n_idx = min(len(rmp) - 1, gidx + (1 if ((x // 2 + y // 2) % 2 == 1) else 0))
                out[y, x, :3] = rmp[n_idx]

    if "firefly" in iid or "wisp" in iid or "fairy" in iid:
        yel = ctx["ramps"].get("yellow") or ctx["ramps"].get("teal")
        if yel and len(yel) >= 4:
            bright = set(yel[-3:])
            off = ((0, -1), (1, -1), (1, 0))[frame - 1]
            for y in range(1, h - 1):
                for x in range(1, w - 1):
                    if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in bright:
                        nx, ny = x + off[0], y + off[1]
                        if 0 <= nx < w and 0 <= ny < h and base[ny, nx, 3] == 0:
                            out[ny, nx] = (*yel[-1], 255)


def apply_micro_life_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str, ctx: dict) -> None:
    h, w, _ = base.shape
    ramps = ctx["ramps"]
    gold = ramps.get("yellow") or ramps.get("orange")
    white = ramps.get("coolwhite") or ramps.get("white")
    if ("spiderweb" in iid or "icicle" in iid or "dew" in iid) and white:
        pts = [
            (x, y)
            for y in range(2, h - 3)
            for x in range(2, w - 2)
            if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in set(white[-3:])
        ]
        if pts:
            pick = pts[(frame * len(pts) // 4) % len(pts)]
            glint = (ramps.get("teal") or white)[-1]
            out[pick[1], pick[0], :3] = glint
        return

    if not gold or len(gold) < 4:
        return
    hive_pts = [
        (x, y)
        for y in range(4, h - 5)
        for x in range(4, w - 4)
        if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in set(gold[-4:])
    ]
    if not hive_pts:
        return
    anchors = [hive_pts[len(hive_pts) // 4], hive_pts[(3 * len(hive_pts)) // 4]]
    orbit = ((-2, -1), (0, -2), (2, -1), (0, 0))
    wing_col = (white or gold)[-1]
    for bi, (ax, ay) in enumerate(anchors):
        ox, oy = orbit[(frame + bi * 2) % 4]
        bx, by = ax + ox, ay + oy
        if 1 <= bx < w - 2 and 1 <= by < h - 2:
            out[by, bx] = (*gold[-2], 255)
            out[by, bx + 1] = (*wing_col, 255)


def apply_breeze_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str, occ: np.ndarray, ctx: dict) -> None:
    h, w, _ = base.shape
    low = iid.lower()
    is_cloth_or_vane = any(tok in low for tok in (
        "banner", "-flag-", "nobori", "pennant", "noren", "clothesline", "laundry",
        "awning", "wind-pump", "windpump", "windmill", "persimmon-rack", "net-rack", "drying-rack",
    ))
    is_hanging = is_cloth_or_vane or any(tok in low for tok in ("willow", "wisteria", "weeping", "bamboo", "vine", "pagoda"))
    y_cutoff = int(h * (0.82 if is_hanging else (0.68 if any(t in low for t in ("-bush-", "-shrub-", "-fern-", "-bramble-")) else 0.72)))
    fmap = ctx["cloth_map"] if is_cloth_or_vane else ctx["foliage_map"]

    is_fol = np.zeros((h, w), dtype=bool)
    for y in range(0, y_cutoff):
        for x in range(w):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                if rgb in fmap:
                    is_fol[y, x] = True
    if not is_fol.any():
        return

    seed = stable_hash(iid)
    if frame == 1:
        for y in range(0, y_cutoff):
            for x in range(w):
                if not is_fol[y, x]:
                    continue
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                rmp, idx = fmap[rgb]
                if idx >= len(rmp) - 2 and ((x // 3 + y // 2 + seed) % 5 == 0):
                    n_idx = idx - 1 if idx == len(rmp) - 1 else idx + 1
                    out[y, x, :3] = rmp[n_idx]
        return

    y_top_band = int(h * 0.42)
    snapshot = out.copy()
    for y in range(0, y_cutoff):
        if frame == 3:
            active_row = (y >= y_top_band) if is_hanging else (y < int(h * 0.30) and ((y // 3 + seed) % 2 == 0))
        else:
            active_row = (y < y_top_band) or (((y // 4 + seed) % 2) == 0)
        if not active_row:
            continue

        for x in range(w - 2, 0, -1):
            if not is_fol[y, x]:
                continue
            nx = x + 1
            if not occ[y // T, nx // T]:
                continue
            dst_is_air = snapshot[y, nx, 3] == 0
            if dst_is_air or is_fol[y, nx]:
                out[y, nx] = snapshot[y, x]
                if snapshot[y, x - 1, 3] == 0:
                    run_w = 1
                    while x + run_w < w and is_fol[y, x + run_w]:
                        run_w += 1
                    if run_w >= 4:
                        out[y, x] = (0, 0, 0, 0)


def animate_category(world_id: str, cat_dir: Path) -> dict:
    cat_json = cat_dir / "catalog.json"
    meta = json.loads(cat_json.read_text(encoding="utf-8"))
    pal_path = ROOT / meta["palette"]
    ctx = load_palette_context(pal_path)
    allowed_rgb = ctx["allowed"]
    water_set = set(ctx["water_map"].keys())
    fire_set = set(ctx["fire_bright_map"].keys())
    glow_set = set(ctx["glow_map"].keys())

    anim_dir = cat_dir / "animations"
    anim_dir.mkdir(parents=True, exist_ok=True)

    manifest_entries: dict[str, dict] = {}
    counts_by_mode: dict[str, int] = {}
    total_animated_kits = 0
    total_changing_cells = 0

    for bname, bmeta in sorted(meta["batches"].items()):
        for it in bmeta["items"]:
            iid = it["id"]
            png_path = cat_dir / bname / "pieces" / f"{iid}.png"
            if not png_path.is_file():
                continue
            decal = bool(it.get("decal")) or it.get("formClass") == "C"
            modes = classify_world_item(iid, decal)
            if not modes:
                continue

            im0 = Image.open(png_path).convert("RGBA")
            arr0 = np.asarray(im0)
            occ = occupied_cell_mask(arr0)
            seed = stable_hash(iid)
            base_mask = arr0[:, :, 3] > 0
            sprite_allowed = allowed_rgb | (set(map(tuple, arr0[base_mask][:, :3].tolist())) if base_mask.any() else set())

            frames: list[np.ndarray] = []
            for f in (1, 2, 3):
                cur = arr0.copy()
                if "breeze" in modes:
                    apply_breeze_pass(arr0, cur, f, iid, occ, ctx)
                if "water" in modes:
                    apply_water_pass(arr0, cur, f, seed, ctx)
                if "fire" in modes:
                    apply_fire_pass(arr0, cur, f, ctx)
                if "glow" in modes:
                    apply_glow_pass(arr0, cur, f, iid, ctx)
                if "micro_life" in modes:
                    apply_micro_life_pass(arr0, cur, f, iid, ctx)

                enforce_cell_mask(cur, occ)
                assert int(((cur[:, :, 3] > 0) & (cur[:, :, 3] < 255)).sum()) == 0, f"{iid} f{f}: semi-transparent alpha"
                om = cur[:, :, 3] == 255
                assert int((om & (cur[:, :, 0] == 0) & (cur[:, :, 1] == 0) & (cur[:, :, 2] == 0)).sum()) == 0, f"{iid} f{f}: pure black"
                used_cols = set(map(tuple, cur[om][:, :3].tolist())) if om.any() else set()
                assert not (used_cols - sprite_allowed), f"{iid} f{f}: off-palette {used_cols - sprite_allowed}"
                frames.append(cur)

            th, tw = occ.shape
            kit_breeze_fps = BREEZE_FPS_CHOICES[seed % len(BREEZE_FPS_CHOICES)]
            kit_water_fps = WATER_FPS_CHOICES[seed % len(WATER_FPS_CHOICES)]
            kit_fire_fps = FIRE_FPS_CHOICES[seed % len(FIRE_FPS_CHOICES)]
            kit_glow_fps = GLOW_FPS_CHOICES[seed % len(GLOW_FPS_CHOICES)]
            kit_micro_fps = MICRO_FPS_CHOICES[seed % len(MICRO_FPS_CHOICES)]

            changing_cells: list[list[int]] = []
            cell_fps_map: dict[str, float] = {}
            for ry in range(th):
                for rx in range(tw):
                    if not occ[ry, rx]:
                        continue
                    c0 = arr0[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]
                    if any(not np.array_equal(c0, fr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]) for fr in frames):
                        changing_cells.append([rx, ry])
                        om_c = c0[:, :, 3] == 255
                        rgbs_c = set(map(tuple, c0[om_c][:, :3].tolist())) if om_c.any() else set()
                        if "water" in modes and (rgbs_c & water_set):
                            cfps = kit_water_fps
                        elif "fire" in modes and (rgbs_c & fire_set) and ("breeze" not in modes or ry >= th // 3):
                            cfps = kit_fire_fps
                        elif "glow" in modes and (rgbs_c & glow_set) and ("breeze" not in modes or ry >= th // 2):
                            cfps = kit_glow_fps
                        elif "micro_life" in modes and ("breeze" not in modes or ry >= th // 2):
                            cfps = kit_micro_fps
                        else:
                            cfps = kit_breeze_fps
                        cell_fps_map[f"{rx},{ry}"] = cfps

            if not changing_cells:
                continue

            kdir = anim_dir / iid
            kdir.mkdir(parents=True, exist_ok=True)
            rel_frames = []
            for fi, fr in enumerate(frames, start=1):
                fp = kdir / f"f{fi}.png"
                Image.fromarray(fr, "RGBA").save(fp)
                rel_frames.append(str(fp.relative_to(cat_dir)))

            fps = pick_fps(iid, modes)
            for m in modes:
                counts_by_mode[m] = counts_by_mode.get(m, 0) + 1
            total_animated_kits += 1
            total_changing_cells += len(changing_cells)
            manifest_entries[iid] = {
                "modes": modes,
                "fps": fps,
                "frames": 4,
                "tailFrames": rel_frames,
                "changingCells": changing_cells,
                "cellFps": cell_fps_map,
            }

    summary = {
        "schema": "oprn-world-forest-animations/1",
        "world": world_id,
        "category": meta["slug"],
        "animatedKits": total_animated_kits,
        "changingCells": total_changing_cells,
        "tailTilesNeeded": total_changing_cells * 3,
        "countsByArchetype": counts_by_mode,
        "entries": manifest_entries,
    }
    (anim_dir / "manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"[ANIM OK] {world_id}/{meta['code']}: animated_kits={total_animated_kits}, "
        f"changing_cells={total_changing_cells}, tail_tiles={total_changing_cells * 3}, archetypes={counts_by_mode}"
    )
    return summary


def _is_living_or_forest_category(cdir: Path, meta: dict) -> bool:
    if (cdir / "animations" / "manifest.json").is_file():
        return True
    if meta.get("animated") is True:
        return True
    low = cdir.name.lower()
    return (
        low.endswith(("_ecosystem", "_forest", "_life"))
        or any(tok in low for tok in (
            "forest_ecosystem", "town_life", "street_life", "city_life",
            "village_life", "harbor_life", "station_life", "campus_life",
            "outpost_life", "manor_life", "academy_life", "living_",
        ))
    )


def _animate_world(world_id: str, codes: set[str] | None = None) -> None:
    wdir = WORLD_OBJ_ROOT / world_id
    assert wdir.is_dir(), f"Missing world dir: {wdir}"
    for cdir in sorted(wdir.iterdir()):
        if not cdir.is_dir() or not (cdir / "catalog.json").is_file():
            continue
        meta = json.loads((cdir / "catalog.json").read_text(encoding="utf-8"))
        if codes:
            if meta["code"].lower() in codes:
                animate_category(world_id, cdir)
        elif _is_living_or_forest_category(cdir, meta):
            animate_category(world_id, cdir)


def main() -> None:
    args = sys.argv[1:]
    if not args or "--all-forests" in args or "--all-living" in args:
        only_forests = "--all-forests" in args
        for wdir in sorted(WORLD_OBJ_ROOT.iterdir()):
            if not wdir.is_dir():
                continue
            for cdir in sorted(wdir.iterdir()):
                if not cdir.is_dir() or not (cdir / "catalog.json").is_file():
                    continue
                meta = json.loads((cdir / "catalog.json").read_text(encoding="utf-8"))
                if only_forests:
                    if cdir.name.lower().endswith(("_ecosystem", "_forest")) or "forest_ecosystem" in cdir.name.lower():
                        animate_category(wdir.name, cdir)
                elif _is_living_or_forest_category(cdir, meta):
                    animate_category(wdir.name, cdir)
        return

    if "--worlds" in args:
        worlds: list[str] = []
        codes: set[str] = set()
        mode = "args"
        for tok in args:
            if tok == "--worlds":
                mode = "worlds"
            elif tok == "--codes":
                mode = "codes"
            elif tok.startswith("--"):
                mode = "args"
            elif mode == "worlds":
                worlds.append(tok)
            elif mode == "codes":
                codes.add(tok.lower())
        assert worlds, "--worlds requires at least one world_id"
        for wid in worlds:
            _animate_world(wid, codes or None)
        return

    world_id = args[0]
    codes = {c.lower() for c in args[1:] if not c.startswith("--")}
    _animate_world(world_id, codes or None)


if __name__ == "__main__":
    main()
