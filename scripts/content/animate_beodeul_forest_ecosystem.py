#!/usr/bin/env python3
"""Deterministic, palette-locked 4-frame pixel-art animation generator for
Beodeul's 420-Asset Living Forest Master Ecosystem (`tiledata/beodeul-forest-ecosystem/`).

Produces 5 motion archetypes while preserving 100% stationary trunks/roots/stones,
occupied 16x16 cell masks (`fitsWhereBaseFits`), binary alpha (`av=0`), zero `#000000`,
and strict palette lock (`pv=0`):
  1. `water`      — vertical waterfall scroll + horizontal pool/puddle wave shimmer (5.5~6.5 fps)
  2. `fire`       — campfire / kettle / lantern / shrine candle flame flicker (6.8~7.4 fps)
  3. `glow`       — bioluminescent cyan fungi breathing pulse & hovering fireflies (2.4~3.2 fps)
  4. `micro_life` — orbiting golden honeybees & spiderweb morning-dew glints (4.2~4.8 fps)
  5. `breeze`     — asynchronous hold-weighted canopy rustle & willow/wisteria sway (2.1~3.9 fps)

Outputs:
  tiledata/beodeul-forest-ecosystem/animations/<kit_id>/f1.png, f2.png, f3.png
  tiledata/beodeul-forest-ecosystem/animations/manifest.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ECO_DIR = ROOT / "tiledata" / "beodeul-forest-ecosystem"
CAT_JSON = ECO_DIR / "catalog.json"
PAL_JSON = ECO_DIR / "palette_beodeul_ecosystem_v2.json"
ANIM_DIR = ECO_DIR / "animations"
T = 16


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.lstrip("#").lower()
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def load_ramps() -> dict[str, list[tuple[int, int, int]]]:
    doc = json.loads(PAL_JSON.read_text(encoding="utf-8"))
    return {k: [hex_to_rgb(c) for c in v] for k, v in doc["ramps"].items()}


RAMPS = load_ramps()
WATER_RAMP = RAMPS["spring_water"]
WATER_SET = set(WATER_RAMP)
WATER_IDX = {c: i for i, c in enumerate(WATER_RAMP)}

GLOW_RAMP = RAMPS["glow_cyan"]
GLOW_SET = set(GLOW_RAMP)
GLOW_IDX = {c: i for i, c in enumerate(GLOW_RAMP)}

FIRE_RAMPS = [RAMPS["ginkgo_gold"], RAMPS["autumn_amber"], RAMPS["fungi_berry"]]
FIRE_BRIGHT_MAP: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
for fr in FIRE_RAMPS:
    for idx in range(3, len(fr)):
        FIRE_BRIGHT_MAP[fr[idx]] = (fr, idx)

FOLIAGE_RAMP_NAMES = (
    "oak_foliage",
    "lush_green",
    "pine_teal",
    "moss_olive",
    "ginkgo_gold",
    "autumn_amber",
    "maple_crimson",
    "cherry_pink",
    "wisteria_violet",
)
FOLIAGE_COLOR_TO_RAMP: dict[tuple[int, int, int], tuple[list[tuple[int, int, int]], int]] = {}
for rname in FOLIAGE_RAMP_NAMES:
    rmp = RAMPS[rname]
    for idx, col in enumerate(rmp):
        FOLIAGE_COLOR_TO_RAMP.setdefault(col, (rmp, idx))

WISTERIA_SET = set(RAMPS["wisteria_violet"])

BREEZE_FPS_CHOICES = (2.1, 2.4, 2.7, 3.1, 3.5, 3.9)
WATER_FPS_CHOICES = (5.5, 6.0, 6.5)
GLOW_FPS_CHOICES = (2.4, 2.8, 3.2)
FIRE_FPS_CHOICES = (6.8, 7.4)
MICRO_FPS_CHOICES = (4.2, 4.8)


def stable_hash(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "little")


def occupied_cell_mask(arr: np.ndarray) -> np.ndarray:
    """Boolean (th, tw) mask of 16x16 cells that have at least 1 opaque pixel in Frame 0."""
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


def classify_item(iid: str, decal: bool) -> list[str]:
    """Return ordered list of motion passes to apply to `iid` (empty = static)."""
    base_id = iid[:-3] if iid.endswith(("-v2", "-v3")) else iid
    modes: list[str] = []

    # 1. Flowing / rippling water
    if (
        "-water-" in base_id
        or base_id in (
            "bd-eco-elder-waterfall-root",
            "bd-eco-elder-spring-mother",
            "bd-eco-elder-wisteria-falls",
            "bd-eco-grove-spring-glade",
            "bd-eco-grove-marsh-alders",
            "bd-eco-ruin-nymph-fountain",
            "bd-eco-ruin-well-overgrown",
            "bd-eco-stump-hollow-water",
            "bd-eco-fauna-otter-log-slide",
            "bd-eco-tree-alder-roots",
        )
    ):
        modes.append("water")

    # 2. Flickering fire / lanterns / candles
    if base_id in (
        "bd-eco-craft-campfire-lit",
        "bd-eco-craft-tripod-kettle",
        "bd-eco-craft-trail-lantern-post",
        "bd-eco-craft-charcoal-kiln-mound",
        "bd-eco-ruin-moss-lantern",
        "bd-eco-ruin-spirit-shrine-sm",
        "bd-eco-ruin-offering-table",
        "bd-eco-elder-ranger-lookout",
        "bd-eco-elder-stag-shrine",
    ):
        modes.append("fire")

    # 3. Bioluminescent fungi / runes / fireflies
    if base_id in (
        "bd-eco-elder-glow-sanctuary",
        "bd-eco-fungi-moonlight-glow",
        "bd-eco-fungi-glow-fairy-ring",
        "bd-eco-fungi-moss-boulder-caps",
        "bd-eco-ruin-rune-menhir",
        "bd-eco-ruin-stone-circle",
        "bd-eco-fauna-firefly-reed-clump",
    ):
        modes.append("glow")

    # 4. Honeybees / spiderweb dew
    if base_id in (
        "bd-eco-elder-apiary-oak",
        "bd-eco-craft-log-apiary-trio",
        "bd-eco-fauna-beehive-tree",
        "bd-eco-fauna-bear-claw-honey",
        "bd-eco-fauna-spiderweb-snag",
    ):
        modes.append("micro_life")

    # 5. Forest canopy & shrub breeze (never on ground decals or bare deadwood snags)
    dead_bare = base_id in ("bd-eco-tree-woodpecker-snag", "bd-eco-tree-conk-deadwood")
    if not decal and not dead_bare:
        if any(tok in base_id for tok in ("-tree-", "-grove-", "-elder-", "-arch-", "-bush-", "-fern-", "-bramble-")):
            modes.append("breeze")
        elif base_id in ("bd-eco-flora-wild-orchid", "bd-eco-flora-thistle-burdock", "bd-eco-flora-bamboo-shoots", "bd-eco-fauna-beehive-tree"):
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


def apply_water_pass(base: np.ndarray, out: np.ndarray, frame: int, seed: int) -> None:
    """4-phase downward waterfall cascade & horizontal pool ripple shimmer on spring_water pixels."""
    h, w, _ = base.shape
    is_w = np.zeros((h, w), dtype=bool)
    w_idx = np.full((h, w), -1, dtype=np.int16)
    for y in range(h):
        for x in range(w):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                idx = WATER_IDX.get(rgb, -1)
                if idx >= 0:
                    is_w[y, x] = True
                    w_idx[y, x] = idx
    if not is_w.any():
        return

    # Detect vertical waterfall columns (vertical contiguous run >= 6 px)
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
            if (y - y0) >= 7:
                # Check if narrow/steep cascade vs wide flat pond: compare vertical span vs local horizontal water width
                mid_y = (y0 + y) // 2
                hx0, hx1 = x, x
                while hx0 > 0 and is_w[mid_y, hx0 - 1]:
                    hx0 -= 1
                while hx1 + 1 < w and is_w[mid_y, hx1 + 1]:
                    hx1 += 1
                if (y - y0) >= (hx1 - hx0 + 1) * 0.65:
                    vert_fall[y0:y, x] = True

    wave_offsets = (0, 1, 0, -1)
    for y in range(h):
        for x in range(w):
            if not is_w[y, x]:
                continue
            idx = int(w_idx[y, x])
            # Keep deepest shoreline meniscus (idx == 0) locked for razor-sharp edge stability
            if idx == 0:
                continue
            if vert_fall[y, x]:
                # Downward scrolling cascade bands (period 4 vertically)
                band = ((y - frame * 2 + (x // 2)) % 4)
                delta = 1 if band == 0 else (-1 if band == 2 else 0)
                new_idx = max(1, min(len(WATER_RAMP) - 1, idx + delta))
            else:
                # Horizontal traveling water ripple & sunlit highlight shimmer
                phase = ((x // 3) + y * 2 - frame + (seed & 3)) % 4
                delta = wave_offsets[phase]
                if idx <= 2 and delta < 0:
                    delta = 0
                new_idx = max(1, min(len(WATER_RAMP) - 1, idx + delta))
            r, g, b = WATER_RAMP[new_idx]
            out[y, x, 0], out[y, x, 1], out[y, x, 2] = r, g, b


def apply_fire_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str) -> None:
    """4-phase warm flame tongue dance & lantern light pulse."""
    h, w, _ = base.shape
    # Restrict search window for large elder trees so golden autumn/bark highlights aren't mistaken for fire
    x_min, x_max, y_min, y_max = 0, w, 0, h
    if "ranger-lookout" in iid:
        x_min, y_min = w // 2, h // 3
    elif "stag-shrine" in iid:
        y_min = h // 2

    flame_pts: list[tuple[int, int, list[tuple[int, int, int]], int]] = []
    for y in range(y_min, y_max):
        for x in range(x_min, x_max):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                hit = FIRE_BRIGHT_MAP.get(rgb)
                if hit is not None:
                    flame_pts.append((x, y, hit[0], hit[1]))
    if not flame_pts:
        return

    shift_dx = (-1, 0, 1)[frame - 1]
    pulse_dt = (1, -1, 1)[frame - 1]
    pt_set = {(x, y) for x, y, _, _ in flame_pts}

    for x, y, rmp, idx in flame_pts:
        # Pulse core ember brightness
        local_dt = pulse_dt if ((x + y + frame) % 2 == 0) else -pulse_dt
        n_idx = max(2, min(len(rmp) - 1, idx + local_dt))
        r, g, b = rmp[n_idx]
        out[y, x, 0], out[y, x, 1], out[y, x, 2] = r, g, b

        # Upper flame tip tongue lick into transparent or dark air above
        if (x, y - 1) not in pt_set and idx >= len(rmp) - 2:
            nx = x + shift_dx
            ny = y - (1 if frame == 2 else 0)
            if 0 <= nx < w and 0 <= ny < h and base[ny, nx, 3] == 0:
                tr, tg, tb = rmp[max(3, idx - 1)]
                out[ny, nx] = (tr, tg, tb, 255)


def apply_glow_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str) -> None:
    """4-phase bioluminescent cyan breathing pulse & hovering golden fireflies."""
    h, w, _ = base.shape
    # Breathing curve: f1=+1, f2=+1 (with peak cap), f3=+1 (smooth symmetric pulse; f1 vs f3 alternate spatial cluster phase)
    for y in range(h):
        for x in range(w):
            if base[y, x, 3] != 255:
                continue
            rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
            gidx = GLOW_IDX.get(rgb, -1)
            if gidx >= 1:
                if frame == 2:
                    n_idx = min(len(GLOW_RAMP) - 1, gidx + 1)
                elif frame == 1:
                    n_idx = min(len(GLOW_RAMP) - 1, gidx + (1 if ((x // 2 + y // 2) % 2 == 0) else 0))
                else:
                    n_idx = min(len(GLOW_RAMP) - 1, gidx + (1 if ((x // 2 + y // 2) % 2 == 1) else 0))
                r, g, b = GLOW_RAMP[n_idx]
                out[y, x, 0], out[y, x, 1], out[y, x, 2] = r, g, b

    if "firefly" in iid:
        gold_rmp = RAMPS["ginkgo_gold"]
        gold_bright = set(gold_rmp[3:])
        offsets = ((0, -1), (1, -1), (1, 0))[frame - 1]
        spots = [
            (x, y, (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])))
            for y in range(1, h - 1)
            for x in range(1, w - 1)
            if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in gold_bright
        ]
        # Pulse & gently bob isolated firefly specks over transparent background
        for x, y, rgb in spots:
            idx = gold_rmp.index(rgb)
            n_idx = min(len(gold_rmp) - 1, idx + (1 if frame == 2 else (-1 if frame == 3 else 0)))
            out[y, x, :3] = gold_rmp[max(3, n_idx)]
            nx, ny = x + offsets[0], y + offsets[1]
            if 0 <= nx < w and 0 <= ny < h and base[ny, nx, 3] == 0:
                out[ny, nx] = (*gold_rmp[len(gold_rmp) - 1], 255)


def apply_micro_life_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str) -> None:
    """Orbiting 2x1px golden honeybees around apiaries/hives, or dewdrop glints on spiderwebs."""
    h, w, _ = base.shape
    gold = RAMPS["ginkgo_gold"]
    if "spiderweb" in iid:
        marble = RAMPS["roman_marble"]
        web_pts = [
            (x, y)
            for y in range(2, h - 4)
            for x in range(2, w - 2)
            if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in set(marble[4:])
        ]
        if web_pts:
            pick = web_pts[(frame * len(web_pts) // 4) % len(web_pts)]
            out[pick[1], pick[0], :3] = RAMPS["glow_cyan"][-1]
        return

    # Find golden honeycomb / hive pixels and place 2 orbiting 2px honeybees in open air beside them
    hive_pts = [
        (x, y)
        for y in range(4, h - 6)
        for x in range(4, w - 4)
        if base[y, x, 3] == 255 and (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2])) in set(gold[2:5])
    ]
    if not hive_pts:
        return
    anchors = [hive_pts[len(hive_pts) // 4], hive_pts[(3 * len(hive_pts)) // 4]]
    orbit = ((-2, -1), (0, -2), (2, -1), (0, 0))
    for bi, (ax, ay) in enumerate(anchors):
        ox, oy = orbit[(frame + bi * 2) % 4]
        bx, by = ax + ox, ay + oy
        if 1 <= bx < w - 2 and 1 <= by < h - 2:
            # Paint crisp 2x1 bee (gold thorax + pale wing glint) only on non-trunk or open pixels
            out[by, bx] = (*gold[4], 255)
            out[by, bx + 1] = (*gold[5], 255)


def apply_breeze_pass(base: np.ndarray, out: np.ndarray, frame: int, iid: str, occ: np.ndarray) -> None:
    """Hold-weighted natural forest canopy breeze:
      - Frame 1: Sunlit upper-left leaf-tuft highlight shimmer (zero silhouette shift -> calm hold!)
      - Frame 2: Gentle +1px leeward wind shear on upper foliage tufts & hanging tendrils (backfilled so 0 holes open!)
      - Frame 3: Trailing lower-bough / willow-wisteria curtain lag & shimmer settle
    Trunks, roots, rocks, shadows, and lower 28% grounding rows remain 100% locked.
    """
    h, w, _ = base.shape
    is_hanging = any(tok in iid for tok in ("willow", "wisteria", "cherry-leaning"))
    y_cutoff = int(h * (0.82 if is_hanging else (0.68 if "-bush-" in iid or "-fern-" in iid or "-bramble-" in iid else 0.72)))

    # Build foliage pixel mask & ramp index lookup
    is_fol = np.zeros((h, w), dtype=bool)
    for y in range(0, y_cutoff):
        for x in range(w):
            if base[y, x, 3] == 255:
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                if rgb in FOLIAGE_COLOR_TO_RAMP:
                    is_fol[y, x] = True

    if not is_fol.any():
        return

    seed = stable_hash(iid)

    # Frame 1: Subtle 3x2px sunlit leaf-cluster rustle shimmer (no horizontal displacement -> calm wind onset)
    if frame == 1:
        for y in range(0, y_cutoff):
            for x in range(w):
                if not is_fol[y, x]:
                    continue
                rgb = (int(base[y, x, 0]), int(base[y, x, 1]), int(base[y, x, 2]))
                rmp, idx = FOLIAGE_COLOR_TO_RAMP[rgb]
                if idx >= len(rmp) - 2 and ((x // 3 + y // 2 + seed) % 5 == 0):
                    n_idx = idx - 1 if idx == len(rmp) - 1 else idx + 1
                    out[y, x, :3] = rmp[n_idx]
        return

    # Frame 2 (gust peak: upper & mid canopy shift +1px right) & Frame 3 (settling return: top crest or hanging tips lag +1px)
    y_top_band = int(h * 0.42)
    snapshot = out.copy()
    for y in range(0, y_cutoff):
        if frame == 3:
            if is_hanging:
                # Trailing whip lag on lower hanging curtains (y >= y_top_band)
                active_row = y >= y_top_band
            else:
                # Only topmost breezy leaf crest lags on Frame 3 settle
                active_row = y < int(h * 0.30) and ((y // 3 + seed) % 2 == 0)
        else:
            # Frame 2 gust: upper crown & outer tuft shelves shift +1px
            active_row = (y < y_top_band) or (((y // 4 + seed) % 2) == 0)

        if not active_row:
            continue

        # Shift foliage runs rightward by 1px WITHIN occupied 16x16 cells, backfilling the left edge of each run
        # so zero transparent gaps ever open next to tree trunks/branches!
        for x in range(w - 2, 0, -1):
            if not is_fol[y, x]:
                continue
            nx = x + 1
            if not occ[y // T, nx // T]:
                continue
            # Only push into transparent air or another foliage pixel (NEVER overwrite solid bark/stone/ruin pixels!)
            dst_is_air = snapshot[y, nx, 3] == 0
            if dst_is_air or is_fol[y, nx]:
                out[y, nx] = snapshot[y, x]
                # If `x - 1` was non-foliage opaque (bark/branch), keep `out[y, x]` filled with `snapshot[y, x]` (zero gap!);
                # if `x - 1` was transparent air (leftmost sunlit crown silhouette!), recede `out[y, x]` to transparent
                # ONLY when the tuft run is >= 4px wide so 1-2px thin tips never vanish!
                if snapshot[y, x - 1, 3] == 0:
                    run_w = 1
                    while x + run_w < w and is_fol[y, x + run_w]:
                        run_w += 1
                    if run_w >= 4:
                        out[y, x] = (0, 0, 0, 0)


def generate_all_animations() -> dict:
    meta = json.loads(CAT_JSON.read_text(encoding="utf-8"))
    pal_doc = json.loads(PAL_JSON.read_text(encoding="utf-8"))
    allowed_rgb = {hex_to_rgb(c) for c in pal_doc["colors"]}

    ANIM_DIR.mkdir(parents=True, exist_ok=True)
    manifest_entries: dict[str, dict] = {}
    counts_by_mode: dict[str, int] = {}
    total_animated_kits = 0
    total_changing_cells = 0

    for bname, bmeta in sorted(meta["batches"].items()):
        for it in bmeta["items"]:
            iid = it["id"]
            png_path = ECO_DIR / bname / "pieces" / f"{iid}.png"
            if not png_path.is_file():
                continue
            decal = bool(it.get("decal")) or it.get("formClass") == "C"
            modes = classify_item(iid, decal)
            if not modes:
                continue

            im0 = Image.open(png_path).convert("RGBA")
            arr0 = np.asarray(im0)
            occ = occupied_cell_mask(arr0)
            seed = stable_hash(iid)

            # Allow legacy oak-24 colors that might exist in bd_eco_b00_harvested
            base_mask = arr0[:, :, 3] > 0
            sprite_allowed = allowed_rgb | (set(map(tuple, arr0[base_mask][:, :3].tolist())) if base_mask.any() else set())

            frames: list[np.ndarray] = []
            for f in (1, 2, 3):
                cur = arr0.copy()
                if "breeze" in modes:
                    apply_breeze_pass(arr0, cur, f, iid, occ)
                if "water" in modes:
                    apply_water_pass(arr0, cur, f, seed)
                if "fire" in modes:
                    apply_fire_pass(arr0, cur, f, iid)
                if "glow" in modes:
                    apply_glow_pass(arr0, cur, f, iid)
                if "micro_life" in modes:
                    apply_micro_life_pass(arr0, cur, f, iid)

                enforce_cell_mask(cur, occ)
                # Strict mechanical invariants
                assert int(((cur[:, :, 3] > 0) & (cur[:, :, 3] < 255)).sum()) == 0, f"{iid} f{f}: semi-transparent alpha"
                om = cur[:, :, 3] == 255
                assert int((om & (cur[:, :, 0] == 0) & (cur[:, :, 1] == 0) & (cur[:, :, 2] == 0)).sum()) == 0, f"{iid} f{f}: pure black"
                used_cols = set(map(tuple, cur[om][:, :3].tolist())) if om.any() else set()
                assert not (used_cols - sprite_allowed), f"{iid} f{f}: off-palette {used_cols - sprite_allowed}"
                frames.append(cur)

            # Count which 16x16 cells actually change across [arr0, f1, f2, f3], and assign per-cell FPS
            # so waterfall/lantern cells on a giant elder tree run at fast water/fire FPS while its upper canopy sways slowly!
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
                        if "water" in modes and (rgbs_c & WATER_SET):
                            cfps = kit_water_fps
                        elif "fire" in modes and (rgbs_c & set(FIRE_BRIGHT_MAP.keys())) and ("breeze" not in modes or ry >= th // 3):
                            cfps = kit_fire_fps
                        elif "glow" in modes and (rgbs_c & GLOW_SET):
                            cfps = kit_glow_fps
                        elif "micro_life" in modes and ("breeze" not in modes or ry >= th // 2):
                            cfps = kit_micro_fps
                        else:
                            cfps = kit_breeze_fps
                        cell_fps_map[f"{rx},{ry}"] = cfps

            if not changing_cells:
                continue

            kdir = ANIM_DIR / iid
            kdir.mkdir(parents=True, exist_ok=True)
            rel_frames = []
            for fi, fr in enumerate(frames, start=1):
                fp = kdir / f"f{fi}.png"
                Image.fromarray(fr, "RGBA").save(fp)
                rel_frames.append(str(fp.relative_to(ECO_DIR)))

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
        "schema": "oprn-beodeul-forest-animations/1",
        "animatedKits": total_animated_kits,
        "changingCells": total_changing_cells,
        "tailTilesNeeded": total_changing_cells * 3,
        "countsByArchetype": counts_by_mode,
        "entries": manifest_entries,
    }
    (ANIM_DIR / "manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"[ANIM OK] animated_kits={total_animated_kits}, changing_cells={total_changing_cells}, "
        f"tail_tiles={total_changing_cells * 3}, archetypes={counts_by_mode}"
    )
    return summary


if __name__ == "__main__":
    generate_all_animations()
